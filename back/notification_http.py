"""HTTP notification transports. Never put request URLs or response text in errors."""
from __future__ import print_function

from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import requests


REQUEST_TIMEOUT_SECONDS = 15


class NotificationDeliveryError(RuntimeError):
    """A notification endpoint rejected or did not complete a request."""

    def __init__(self, reason, retryable=False):
        super().__init__(reason)
        self.retryable = retryable


def _post(session, url, **kwargs):
    try:
        response = session.post(url, timeout=REQUEST_TIMEOUT_SECONDS,
                                allow_redirects=False, **kwargs)
    except requests.exceptions.SSLError:
        raise NotificationDeliveryError('TLS') from None
    except requests.Timeout:
        raise NotificationDeliveryError('Timeout', True) from None
    except requests.ConnectionError:
        raise NotificationDeliveryError('Connection', True) from None
    except Exception:
        raise NotificationDeliveryError('Request') from None
    status = response.status_code
    if not 200 <= status < 300:
        raise NotificationDeliveryError('HTTP {}'.format(status),
                                        status in (408, 429) or 500 <= status < 600)
    try:
        body = response.json()
    except ValueError:
        raise NotificationDeliveryError('Invalid response') from None
    if not isinstance(body, dict):
        raise NotificationDeliveryError('Invalid response')
    return body


def send_ntfy_notification(message, config, session=requests):
    headers = {'Title': 'Pi.Alert Notification', 'Priority': config['NTFY_PRIORITY'],
               'Tags': 'warning'}
    if config['NTFY_CLICKABLE'] and config['REPORT_DASHBOARD_URL']:
        headers['Click'] = config['REPORT_DASHBOARD_URL']
    options = {}
    if config['NTFY_PASSWORD']:
        # An empty username with an access token is also valid.
        options['auth'] = (config['NTFY_USER'].encode('utf-8'),
                           config['NTFY_PASSWORD'].encode('utf-8'))
    url = config['NTFY_HOST'].rstrip('/') + '/' + config['NTFY_TOPIC']
    body = _post(session, url, data=message.encode('utf-8'), headers=headers, **options)
    if not body.get('id'):
        raise NotificationDeliveryError('Invalid response')


def send_discord_notification(payload, webhook, session=requests):
    # Request a message object even when the configured URL says wait=false.
    url = urlsplit(webhook)
    query = [(key, value) for key, value in parse_qsl(url.query, keep_blank_values=True)
             if key != 'wait']
    query.append(('wait', 'true'))
    endpoint = urlunsplit(url._replace(query=urlencode(query)))
    body = _post(session, endpoint, json=payload)
    if not body.get('id'):
        raise NotificationDeliveryError('Invalid response')


def build_pushsafer_payload(message, title, dashboard_url, token, device,
                            priority, sound):
    return {
        't': title,
        'm': message,
        's': sound,
        'v': 3,
        'i': 148,
        'c': '#ef7f7f',
        'd': device,
        'u': dashboard_url,
        'ut': 'Open Pi.Alert',
        'k': token,
        'pr': priority,
    }


def build_pushover_payload(message, title, token, user, priority, sound,
                           retry, expire):
    payload = {
        'token': token,
        'user': user,
        'title': title,
        'message': message,
        'priority': priority,
        'sound': sound,
    }
    if priority == 2:
        payload['retry'] = retry
        payload['expire'] = expire
    return payload


def send_pushsafer_notification(message, title, dashboard_url, token, device,
                                priority, sound, session=requests):
    payload = build_pushsafer_payload(
        message, title, dashboard_url, token, device, priority, sound)
    body = _post(session, 'https://www.pushsafer.com/api', data=payload)
    if body.get('status') != 1:
        raise NotificationDeliveryError('Rejected')


def send_pushover_notification(message, title, token, user, priority, sound,
                               retry, expire, session=requests):
    payload = build_pushover_payload(
        message, title, token, user, priority, sound, retry, expire)
    body = _post(session, 'https://api.pushover.net/1/messages.json', data=payload)
    if body.get('status') != 1:
        raise NotificationDeliveryError('Rejected')
