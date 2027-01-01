"""Shared delivery, routing, and sanitized results for Pi.Alert reports."""
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
import errno
import os
import smtplib
import socket
import ssl

import requests

from config_validation import ConfigValidationError, validate_notification_target
from notification_http import NotificationDeliveryError, REQUEST_TIMEOUT_SECONDS
from notification_mail import add_dashboard_link
from telegram_notification import TelegramError


CHANNELS = ('MAIL', 'PUSHSAFER', 'PUSHOVER', 'TELEGRAM', 'NTFY', 'DISCORD', 'WEBGUI')
SYSTEM_CATEGORIES = {
    'Test': 'Test', 'Update': 'Update', 'noti_Timerstart': 'Paused',
    'noti_Timerstop': 'Resumed', 'Nmap': 'Nmap',
}


def _smtp_context(config):
    context = ssl.create_default_context()
    if config.get('SMTP_CA_FILE'):
        try:
            context.load_verify_locations(cafile=config['SMTP_CA_FILE'])
        except OSError:
            raise ConfigValidationError('Check SMTP_CA_FILE') from None
    return context


def send_mail(config, text, html):
    text, html = add_dashboard_link(text, html, config['REPORT_DASHBOARD_URL'])
    message = MIMEMultipart('alternative')
    message['Subject'] = 'Pi.Alert Report'
    message['From'] = config['REPORT_FROM']
    message['To'] = config['REPORT_TO']
    message.attach(MIMEText(text, 'plain'))
    message.attach(MIMEText(html, 'html'))

    server, port = config['SMTP_SERVER'], config['SMTP_PORT']
    if config['SMTP_SSL']:
        smtp = smtplib.SMTP_SSL(server, port, timeout=REQUEST_TIMEOUT_SECONDS,
                                context=_smtp_context(config))
    else:
        smtp = smtplib.SMTP(server, port, timeout=REQUEST_TIMEOUT_SECONDS)
    try:
        smtp.ehlo()
        if not config['SMTP_SSL'] and not config['SMTP_SKIP_TLS']:
            smtp.starttls(context=_smtp_context(config))
            smtp.ehlo()
        if not config['SMTP_SKIP_LOGIN']:
            smtp.login(config['SMTP_USER'], config['SMTP_PASS'])
        refused = smtp.sendmail(config['REPORT_FROM'], config['REPORT_TO'], message.as_string())
        if refused:
            # smtplib raises SMTPRecipientsRefused for a total failure.
            # Never repeat a partially accepted message to every recipient.
            raise NotificationDeliveryError('Partial')
    finally:
        try:
            smtp.quit()
        except OSError:
            # A failed QUIT does not invalidate a prior DATA acknowledgement.
            smtp.close()


def save_report(directory, category, text):
    """Keep the original timestamp prefix and title for the report list and PDF."""
    directory = Path(directory)
    if not category or not category.replace(' ', '').replace('(', '').replace(')', '').isalnum():
        raise NotificationDeliveryError('Invalid category')
    stamp = datetime.now().strftime('%Y%m%d-%H%M%S%f')
    for counter in range(1000):
        filename = '{}{:03d}_{}.txt'.format(stamp, counter, category)
        if (directory / 'archived' / filename).exists():
            continue
        path = directory / filename
        try:
            descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            continue
        try:
            with os.fdopen(descriptor, 'w', encoding='utf-8') as handle:
                handle.write(text)
                handle.flush()
                # The installer assigns the report directory to the web group.
                # Directories already grant access for archive and delete.
                group = directory.stat().st_gid
                if os.fstat(descriptor).st_gid != group:
                    os.fchown(descriptor, -1, group)
                os.fchmod(descriptor, 0o640)
        except OSError:
            path.unlink()
            raise
        return
    raise NotificationDeliveryError('Report filename collision')


def _failure(error):
    """Return a retry decision and safe detail. Raw exceptions may contain credentials."""
    if isinstance(error, ConfigValidationError):
        return False, str(error)
    if isinstance(error, (NotificationDeliveryError, TelegramError)):
        if getattr(error, 'partial', False):
            return False, 'Partial'
        return getattr(error, 'retryable', False), str(error)
    if isinstance(error, (ssl.SSLError, requests.exceptions.SSLError)):
        return False, 'TLS'
    if isinstance(error, smtplib.SMTPResponseException):
        return 400 <= error.smtp_code < 500, 'SMTP {}'.format(error.smtp_code)
    if isinstance(error, smtplib.SMTPRecipientsRefused):
        return all(400 <= code < 500 for code, _ in error.recipients.values()), 'SMTP recipient'
    if isinstance(error, (TimeoutError, requests.Timeout)):
        return True, 'Timeout'
    if isinstance(error, (ConnectionError, smtplib.SMTPServerDisconnected, requests.ConnectionError)):
        return True, 'Connection'
    if isinstance(error, socket.gaierror):
        return error.errno == socket.EAI_AGAIN, 'DNS'
    if isinstance(error, OSError) and error.errno in (
            errno.EAGAIN, errno.EBUSY, errno.EHOSTUNREACH, errno.ENETUNREACH, errno.ENETDOWN):
        return True, type(error).__name__
    return False, type(error).__name__


def dispatch(config, kind, actions, only_channels=None, details=None):
    """Return all channel outcomes. 'sent' means accepted by the next hop.

    'retry' denotes a transient failure, 'failed' a permanent or partial
    failure, 'skipped' a disabled target or one outside this retry batch.
    """
    results = dict.fromkeys(CHANNELS, 'skipped')
    for name in CHANNELS:
        if only_channels is not None and name not in only_channels:
            continue
        key = 'REPORT_' + name
        if kind == 'webservice':
            enabled = config[key + '_WEBMON']
        elif kind == 'system':
            enabled = config[key] or config[key + '_WEBMON']
        elif kind in ('pialert', 'icmp_mon', 'rogue_dhcp'):
            enabled = config[key]
        else:
            raise ValueError('Unknown notification type')
        if not enabled:
            continue
        try:
            validate_notification_target(name, config)
            actions[name]()
        except Exception as error:
            retry, reason = _failure(error)
            results[name] = 'retry' if retry else 'failed'
            if details is not None:
                details[name] = reason
            print('    {} failed ({})'.format(name, reason))
        else:
            results[name] = 'sent'
            print('    {} {}'.format(name, 'saved' if name == 'WEBGUI' else 'accepted'))
    return results


def delivery_exit_code(results, details):
    """0 accepted, 1 failed, 2 partial, 3 no active target."""
    active = set(results.values()) - {'skipped'}
    if not active:
        return 3
    if active == {'sent'}:
        return 0
    if 'sent' in active or 'Partial' in details.values():
        return 2
    return 1
