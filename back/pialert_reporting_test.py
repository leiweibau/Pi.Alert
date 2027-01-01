#!/usr/bin/env python
#
#-------------------------------------------------------------------------------
#  Pi.Alert
#  Open Source Network Guard / WIFI & LAN intrusion detector and Web service monitor
#
#  pialert.py - Back module. Network scanner, Web service monitor
#-------------------------------------------------------------------------------
#  Puche 2021                                              GNU GPLv3
#  leiweibau 2023                                          GNU GPLv3
#-------------------------------------------------------------------------------

#===============================================================================
# IMPORTS
#===============================================================================
from __future__ import print_function
import contextlib
import html
import io
import json
import os
import pwd
import re
import sqlite3
import sys

from config_validation import ConfigValidationError, load_pialert_config, load_version_config
from notification_http import (send_pushsafer_notification, send_pushover_notification,
                               send_ntfy_notification, send_discord_notification)
from notification_delivery import (dispatch, save_report, send_mail, delivery_exit_code,
                                   SYSTEM_CATEGORIES)
from telegram_notification import send_telegram_message

#===============================================================================
# CONFIG CONSTANTS
#===============================================================================
PIALERT_BACK_PATH = os.path.dirname(os.path.abspath(__file__))
PIALERT_PATH = f"{PIALERT_BACK_PATH}/.."
PIALERT_WEBSERVICES_LOG = f"{PIALERT_PATH}/log/pialert.webservices.log"
STOPPIALERT = f"{PIALERT_PATH}/config/setting_stoppialert"
PIALERT_DB_FILE = f"{PIALERT_PATH}/db/pialert.db"
PIALERT_DBTOOLS_FILE = f"{PIALERT_PATH}/db/pialert_tools.db"
REPORTPATH_WEBGUI = f"{PIALERT_PATH}/front/reports/"

try:
  globals().update(load_version_config(f"{PIALERT_PATH}/config/version.conf"))
  globals().update(load_pialert_config(
      f"{PIALERT_PATH}/config/pialert.conf", PIALERT_PATH, check_targets=False))
except ConfigValidationError as exc:
  print("[Config] Invalid configuration: {}".format(exc), file=sys.stderr)
  raise SystemExit(1)

#===============================================================================
# MAIN
#===============================================================================
def main():
    if len(sys.argv) < 2:
        print('usage: pialert_reporting_test.py reporting_test [--json] | nmap_scan_complete <queue-id>')
        return 1
    cycle = sys.argv[1]
    if cycle == 'reporting_test' and sys.argv[2:] == ['--json']:
        # The authenticated web endpoint writes its own journal record with the
        # requesting address. Only send the structured result to that caller.
        report = {}
        with contextlib.redirect_stdout(io.StringIO()):
            code = sending_notifications_test('Test', report=report)
        print(json.dumps(report, separators=(',', ':')))
        return code

    print('\nPi.Alert v' + VERSION_DATE)
    print(f"Executing user: {get_username()}\n")
    if cycle == 'nmap_scan_complete' and len(sys.argv) == 3 and sys.argv[2].isdigit():
        notification = load_nmap_scan_notification(int(sys.argv[2]))
        if notification is None:
            print('Nmap queue entry not found.', file=sys.stderr)
            return 1
        return sending_notifications_test('Nmap', notification)

    modes = {'reporting_test': 'Test', 'update_notification': 'Update',
             'reporting_starttimer': 'noti_Timerstart', 'reporting_stoptimer': 'noti_Timerstop'}
    if cycle not in modes or len(sys.argv) != 2:
        print('Unsupported reporting mode or arguments.', file=sys.stderr)
        return 1
    report = {}
    code = sending_notifications_test(modes[cycle], report=report)
    if cycle == 'reporting_test':
        record_cli_test(code, report)
    return code


def record_cli_test(code, report):
    info = '\n'.join('{} = {}{}'.format(
        name, 'OK' if result == 'sent' else 'failed',
        ' ({})'.format(report['details'][name]) if name in report['details'] else '')
        for name, result in report['channels'].items())
    try:
        # Never create a database on a system where the main DB is missing.
        with contextlib.closing(sqlite3.connect('file:' + PIALERT_DB_FILE + '?mode=rw', uri=True)) as db:
            db.execute("""INSERT INTO pialert_journal
                       (Journal_DateTime, LogClass, Trigger, LogString, Hash, Additional_Info)
                       VALUES (datetime('now','localtime'), 'a_050', 'pialert-cli', ?, '', ?)""",
                       ('LogStr_052' + str(code), info))
            db.commit()
    except sqlite3.Error:
        print('Unable to write the notification test to the journal.', file=sys.stderr)

#===============================================================================
# Set Env (Userpermissions DB-file)
#===============================================================================
def get_username():
    return pwd.getpwuid(os.getuid())[0]

#===============================================================================
# Sending Notifications
#===============================================================================
def format_nmap_notification_timestamp(value):
    if value is None or str(value).strip() == '':
        return '-'
    return re.sub(r'(\d{2}:\d{2}:\d{2})\.\d+', r'\1', str(value).strip())


def load_nmap_scan_notification(queue_id):
    tools_connection = sqlite3.connect(PIALERT_DBTOOLS_FILE, timeout=5)
    tools_connection.row_factory = sqlite3.Row
    try:
        row = tools_connection.execute(
            """SELECT q.queue_id, q.device_mac, q.target_ip, q.status,
                      q.started_at, q.completed_at, q.last_error,
                      r.scan_result, r.reserve_a
               FROM Tools_Nmap_Queue q
               LEFT JOIN Tools_Nmap_ManScan r ON r.ID = q.result_id
               WHERE q.queue_id = ? LIMIT 1""",
            (queue_id,)
        ).fetchone()
    finally:
        tools_connection.close()
    if row is None:
        return None

    device_name = ''
    main_connection = sqlite3.connect(PIALERT_DB_FILE, timeout=5)
    try:
        device = main_connection.execute(
            'SELECT dev_Name FROM Devices WHERE dev_MAC = ? COLLATE NOCASE LIMIT 1',
            (row['device_mac'],)
        ).fetchone()
        if device is not None and device[0] is not None:
            device_name = str(device[0]).strip()
    finally:
        main_connection.close()

    tcp_count = 0
    udp_count = 0
    for line in str(row['scan_result'] or '').splitlines():
        fields = line.split('###', 3)
        if len(fields) < 2:
            continue
        if fields[1] == 'tcp':
            tcp_count += 1
        elif fields[1] == 'udp':
            udp_count += 1

    success = row['status'] == 'completed'
    lines = [
        'Detailed Nmap scan completed.' if success else 'Detailed Nmap scan failed.',
        '',
        'Name: {}'.format(device_name or row['device_mac']),
        '\tMAC: {}'.format(row['device_mac']),
        '\tIP: {}'.format(row['target_ip']),
        '\tStarted: {}'.format(format_nmap_notification_timestamp(row['started_at'])),
        '\tCompleted: {}'.format(format_nmap_notification_timestamp(row['completed_at'])),
    ]
    if success:
        lines.extend([
            '\tDuration: {} seconds'.format(row['reserve_a'] if row['reserve_a'] is not None else '-'),
            '\tTCP findings: {}'.format(tcp_count),
            '\tUDP findings: {}'.format(udp_count),
        ])
    else:
        lines.append('\tError: {}'.format(str(row['last_error'] or 'Unknown error')[:500]))
    return '\n'.join(lines)


def sending_notifications_test(_Mode, custom_message=None, report=None):
    messages = {'Test': 'Test-Notification',
                'Update': 'Update-Notification\n\nA new Version of Pi.Alert is available.',
                'noti_Timerstart': 'Pi.Alert is paused',
                'noti_Timerstop': 'Pi.Alert reactivated',
                'Nmap': custom_message}
    message = messages.get(_Mode)
    if not message:
        return 1
    actions = {
        'MAIL': lambda: send_email(message, html.escape(message).replace('\n', '<br>')),
        'PUSHSAFER': lambda: send_pushsafer_test(message),
        'PUSHOVER': lambda: send_pushover_test(message),
        'TELEGRAM': lambda: send_telegram_test(message),
        'NTFY': lambda: send_ntfy_test(message),
        'DISCORD': lambda: send_discord_test(message),
        'WEBGUI': lambda: send_webgui_test(message, SYSTEM_CATEGORIES[_Mode]),
    }
    details = {}
    results = dispatch(globals(), 'system', actions, details=details)
    code = delivery_exit_code(results, details)
    if report is not None:
        report['channels'] = {name: result for name, result in results.items() if result != 'skipped'}
        report['details'] = details
    print(('All enabled channels accepted the report.',
           'All enabled channels failed.',
           'Some deliveries failed.',
           'No reporting channel enabled.')[code])
    # Disabled notifications are not a failure of a background system job.
    return 0 if code == 3 and _Mode != 'Test' else code


def send_ntfy_test(_notiMessage):
    send_ntfy_notification(_notiMessage, globals())


def send_pushsafer_test(_notiMessage):
    return send_pushsafer_notification(
        _notiMessage, 'Pi.Alert Message', REPORT_DASHBOARD_URL,
        PUSHSAFER_TOKEN, PUSHSAFER_DEVICE, PUSHSAFER_PRIO, PUSHSAFER_SOUND)

#-------------------------------------------------------------------------------
def send_pushover_test(_notiMessage):
    return send_pushover_notification(
        _notiMessage, 'Pi.Alert Message', PUSHOVER_TOKEN, PUSHOVER_USER,
        PUSHOVER_PRIO, PUSHOVER_SOUND, PUSHOVER_RETRY, PUSHOVER_EXPIRE)
#-------------------------------------------------------------------------------
def send_discord_test(_notiMessage):
    payload = {"embeds": [{"title": 'Pi.Alert Message', "description": _notiMessage}]}
    send_discord_notification(payload, DISCORD_BOT_TOKEN_URL)


def send_telegram_test(_notiMessage):
  return send_telegram_message(
      TELEGRAM_BOT_TOKEN,
      TELEGRAM_CHAT_IDS,
      _notiMessage,
      title='Pi.Alert',
      legacy_url=TELEGRAM_BOT_TOKEN_URL,
  )

#-------------------------------------------------------------------------------
def send_webgui_test(_notiMessage, filename_tag='Test'):
    save_report(REPORTPATH_WEBGUI, filename_tag, _notiMessage)


def send_email(pText, pHTML):
    send_mail(globals(), pText, pHTML)

#===============================================================================
# BEGIN
#===============================================================================
if __name__ == '__main__':
    sys.exit(main())       
