<?php
// Only service names, known outcomes, protocol codes and configuration keys
// may cross from the CLI into the web UI and journal.
function pialert_notification_result(int $exitCode, string $output, array $labels, array $journalLabels): array {
    $result = json_decode($output, true);
    $lines = array();
    $names = array('MAIL' => 'E-Mail', 'WEBGUI' => 'WebGUI', 'TELEGRAM' => 'Telegram',
                   'DISCORD' => 'Discord', 'PUSHOVER' => 'Pushover',
                   'PUSHSAFER' => 'Pushsafer', 'NTFY' => 'ntfy');
    $reasons = array('Invalid response' => 'Notification_InvalidResponse',
                     'Rejected' => 'Notification_Rejected', 'Timeout' => 'V4_Timeout',
                     'TLS' => 'WEBS_Note_TLSFailed', 'Connection' => 'WEBS_Note_ConnectionFailed');
    $accepted = false;
    $failed = false;
    $valid = is_array($result['channels'] ?? null) && is_array($result['details'] ?? null);
    if ($valid) {
        foreach ($result['channels'] as $name => $state) {
            if (!isset($names[$name]) || !in_array($state, array('sent', 'failed', 'retry'), true)) {
                $valid = false;
                break;
            }
            $detail = $result['details'][$name] ?? '';
            $partial = $state === 'failed' && $detail === 'Partial';
            $accepted = $accepted || $state === 'sent' || $partial;
            $failed = $failed || $state !== 'sent';
            $status = $partial ? $labels['LD_Partial'] : ($state === 'sent' ? 'OK' : $labels['V4_Failed']);
            if ($state !== 'sent' && is_string($detail)) {
                if ($name === 'TELEGRAM' && preg_match('/\bHTTP status ([1-5][0-9]{2})\b/', $detail, $match)) {
                    $status .= ' (HTTP ' . $match[1] . ')';
                } elseif (isset($reasons[$detail])) {
                    $status .= ' (' . $labels[$reasons[$detail]] . ')';
                } elseif (preg_match('/\A(?:HTTP [1-5][0-9]{2}|SMTP [0-9]{3}|DNS)\z/D', $detail)) {
                    $status .= ' (' . $detail . ')';
                } elseif ($detail === 'SMTP recipient') {
                    $status .= ' (REPORT_TO)';
                } elseif (preg_match('/\b(?:SMTP_(?:CA_FILE|SERVER|PASS|USER)|REPORT_(?:FROM|TO)|NTFY_(?:HOST|PASSWORD|TOPIC)|DISCORD_BOT_TOKEN_URL|PUSHSAFER_(?:DEVICE|TOKEN)|PUSHOVER_(?:TOKEN|USER)|TELEGRAM_(?:BOT_TOKEN(?:_URL)?|CHAT_IDS))\b/', $detail, $match)) {
                    $status .= ' (' . $match[0] . ')';
                }
            }
            $lines[] = $names[$name] . ' · ' . $status;
        }
    }
    $expected = $accepted ? ($failed ? 2 : 0) : ($failed ? 1 : 3);
    if (!$valid || $exitCode !== $expected) {
        $exitCode = 1;
        $lines = array($labels['V4_Request_Failed']);
    }
    $key = 'LogStr_052' . $exitCode;
    return array('code' => $exitCode, 'key' => $key, 'summary' => $journalLabels[$key], 'lines' => $lines);
}
