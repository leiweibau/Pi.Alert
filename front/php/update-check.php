<?php

require_once __DIR__ . '/update-command.php';

// Versions of all three components are calendar dates. Unknown or invalid
// versions must not trigger an install recommendation.
function pialert_update_date(string $value): ?string {
    if (!preg_match('/^(\d{4})[-.](\d{2})[-.](\d{2})$/D', trim($value), $m)
        || !checkdate((int)$m[2], (int)$m[3], (int)$m[1])) return null;
    return "$m[1]-$m[2]-$m[3]";
}

function pialert_update_state(string $installed, string $release): string {
    $local = pialert_update_date($installed);
    $latest = pialert_update_date($release);
    if (!$local || !$latest) return 'unknown';
    if ($local > $latest) return 'ahead';
    return $local === $latest ? 'current' : 'update';
}

function pialert_update_release(string $message, ?string $published = null): ?array {
    $lines = preg_split('/\r\n|\n|\r/', trim($message));
    $heading = array_shift($lines);
    if (!preg_match('/\b(\d{4}-\d{2}-\d{2})$/D', trim($heading), $m) || !pialert_update_date($m[1])) return null;
    $kind = 'note';
    $notes = [];
    $warnings = [];
    $hasBreaking = false;
    foreach ($lines as $line) {
        $text = trim($line);
        if ($text === '') continue;
        if (preg_match('/^(new|fixed|updated|changed|notes?|removed|breaking changes)(?:\s*:\s*(.*))?$/iD', $text, $match)) {
            $kind = strtolower($match[1]);
            if ($kind === 'notes') $kind = 'note';
            if ($kind === 'breaking changes') {
                $hasBreaking = true;
                $kind = 'breaking';
            }
            $text = $match[2] ?? '';
            if ($text === '') continue;
        }
        $text = preg_replace('/^[-*]\s+/', '', $text);
        if ($kind === 'breaking' || stripos($text, 'BREAKING CHANGES') !== false) {
            $warnings[] = $text;
        } else {
            $notes[] = [$kind, $text];
        }
    }
    // Keep a standalone warning even when the next line starts a new section.
    if ($hasBreaking && !$warnings) $warnings[] = '';
    return ['version' => $m[1], 'published' => $published, 'notes' => $notes, 'warnings' => $warnings];
}

// Match parse_cron_part() in back/pialert.py and the three-minute internet_IP
// job. Weekdays start at Monday (0). The backend uses the host's timezone.
function pialert_update_next(string $cron, DateTimeImmutable $now): ?DateTimeImmutable {
    $parts = preg_split('/\s+/', trim($cron));
    if (count($parts) !== 5) return null;
    $fields = [];
    foreach ([[0,59], [0,23], [1,31], [1,12], [0,6]] as $i => [$min, $max]) {
        $part = $parts[$i];
        if ($part === '*') {
            $values = range($min, $max);
        } elseif (preg_match('~^(?:\*|\d+)/([1-9]\d*)$~D', $part, $match)) {
            $step = (int)$match[1];
            $values = $step > $max - $min ? [$min] : range($min, $max, $step);
        } elseif (preg_match('/^(\d+)-(\d+)$/D', $part, $match)) {
            if ($match[1] < $min || $match[2] > $max || $match[1] > $match[2]) return null;
            $values = range((int)$match[1], (int)$match[2]);
        } elseif (preg_match('/^\d+(?:,\d+)*$/D', $part)) {
            $values = array_intersect(range($min, $max), array_map('intval', explode(',', $part)));
        } else {
            return null;
        }
        if ($i === 0) $values = array_intersect($values, range(0, 57, 3));
        if (!$values) return null;
        $fields[] = $values;
    }
    $day = $now->setTime(0, 0);
    for ($i = 0; $i < 366; $i++, $day = $day->modify('+1 day')) {
        if (!in_array((int)$day->format('j'), $fields[2], true)
            || !in_array((int)$day->format('n'), $fields[3], true)
            || !in_array((int)$day->format('N') - 1, $fields[4], true)) continue;
        foreach ($fields[1] as $hour) {
            foreach ($fields[0] as $minute) {
                $next = $day->setTime($hour, $minute);
                if ($next > $now && (int)$next->format('G') === $hour) return $next;
            }
        }
    }
    return null;
}

function pialert_update_local(bool $satellites, bool $automatic): array {
    $local = ['satellites' => [], 'journal' => [], 'zone' => new DateTimeZone(date_default_timezone_get())];
    $path = __DIR__ . '/../../db/pialert.db';
    if (!is_file($path) || !class_exists('SQLite3')) return $local;
    try {
        $db = new SQLite3($path, SQLITE3_OPEN_READONLY);
        $db->busyTimeout(1500);
        if ($satellites) {
            $result = @$db->query('SELECT sat_name, sat_remote_version FROM Satellites ORDER BY sat_name COLLATE NOCASE');
            if ($result) {
                while ($row = $result->fetchArray(SQLITE3_ASSOC)) {
                    $local['satellites'][] = ['name' => (string)$row['sat_name'], 'version' => trim((string)$row['sat_remote_version'])];
                }
                $result->finalize();
            }
        }
        if ($automatic) {
            $tz = @$db->querySingle("SELECT par_Value FROM Parameters WHERE par_ID = 'Local_System_TZ'");
            if (is_string($tz) && ValidateTimezone($tz)) $local['zone'] = new DateTimeZone($tz);
            $local['journal'] = @$db->querySingle("SELECT Journal_DateTime, LogString FROM pialert_journal
                WHERE LogClass = 'c_060' AND LogString IN ('LogStr_0061','LogStr_0066','LogStr_0067')
                ORDER BY journal_id DESC LIMIT 1", true) ?: [];
        }
        $db->close();
    } catch (Throwable $e) {
        // Missing historical data must not prevent a manual GitHub check.
        error_log('Update check: ' . $e->getMessage());
    }
    return $local;
}

function pialert_update_github(string $path): ?array {
    if (!function_exists('curl_init')) return null;
    $handle = curl_init();
    if (!$handle) return null;
    curl_setopt($handle, CURLOPT_URL, 'https://api.github.com/repos/' . $path);
    curl_setopt($handle, CURLOPT_CONNECTTIMEOUT, 2);
    curl_setopt($handle, CURLOPT_TIMEOUT, 6);
    curl_setopt($handle, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($handle, CURLOPT_FAILONERROR, true);
    curl_setopt($handle, CURLOPT_USERAGENT, 'Pi.Alert Update Check');
    $body = curl_exec($handle);
    $data = is_string($body) ? json_decode($body, true) : null;
    return is_array($data) ? $data : null;
}

function pialert_update_package(string $project, string $file): ?array {
    $json = pialert_update_github("leiweibau/$project/commits?path=tar%2F$file&page=1&per_page=1");
    $commit = $json[0]['commit'] ?? null;
    $date = $commit['author']['date'] ?? null;
    if (!is_string($date) || !is_string($commit['message'] ?? null)) return null;
    $time = strtotime($date);
    if ($time === false) return null;
    return pialert_update_release($commit['message'], date('Y-m-d H:i', $time));
}

function pialert_update_geo(bool $manual): array {
    $path = __DIR__ . '/../../db/GeoLite2-Country.mmdb';
    $present = is_file($path);
    $version = $present ? date('Y.m.d', filemtime($path)) : '';
    $component = ['installed' => $version, 'size' => $present ? filesize($path) : 0,
        'available' => '', 'download' => 0, 'state' => $present ? 'pending' : 'missing'];
    if (!$manual) return $component;
    $json = pialert_update_github('P3TERX/GeoLite.mmdb/releases/latest');
    $release = $json['name'] ?? null;
    if (!is_string($release) || !pialert_update_date($release)) {
        if ($present) $component['state'] = 'failed';
        return $component;
    }
    $component['available'] = $release;
    if (!$present) return $component;
    $component['state'] = pialert_update_state($version, $release);
    foreach (is_array($json['assets'] ?? null) ? $json['assets'] : [] as $asset) {
        if (($asset['name'] ?? '') === basename($path)) {
            $component['download'] = (int)($asset['size'] ?? 0);
            break;
        }
    }
    if ($component['state'] === 'update' && $component['download'] <= 0) {
        $fallback = pialert_update_github('P3TERX/GeoLite.mmdb/contents/GeoLite2-Country.mmdb?ref=download');
        if (($fallback['name'] ?? '') === basename($path)) $component['download'] = (int)($fallback['size'] ?? 0);
    }
    return $component;
}

function pialert_update_satellites(array $hosts, bool $manual): array {
    $release = $manual && $hosts ? pialert_update_package('Pi.Alert-Satellite', 'pialert_satellite_latest.tar') : null;
    $latest = $release['version'] ?? '';
    $states = [];
    foreach ($hosts as $i => $host) {
        $status = !$manual ? 'pending' : (!$release ? 'failed' : pialert_update_state($host['version'], $latest));
        $hosts[$i]['state'] = $status;
        $states[$status] = ($states[$status] ?? 0) + 1;
    }
    $state = 'empty';
    foreach (['update', 'failed', 'pending', 'unknown', 'ahead', 'current'] as $candidate) {
        if (isset($states[$candidate])) {
            $state = $candidate;
            break;
        }
    }
    $versions = array_values(array_unique(array_filter(array_map('pialert_update_date', array_column($hosts, 'version')))));
    return ['installed' => count($versions) === 1 ? $versions[0] : '', 'versions' => count($versions),
        'hosts' => $hosts, 'outdated' => $states['update'] ?? 0, 'state' => $state,
        'available' => $latest, 'release' => $release];
}

function pialert_update_overview(bool $manual): array {
    $root = dirname(__DIR__);
    $version = @parse_ini_file($root . '/../config/version.conf')['VERSION_DATE'] ?? '';
    $satellites = pialert_v4_config_enabled('SATELLITES_ACTIVE');
    $automatic = pialert_v4_config_enabled('AUTO_UPDATE_CHECK');
    $offline = pialert_v4_config_enabled('OFFLINE_MODE');
    $paused = $offline || is_file($root . '/../config/setting_stoppialert');
    $local = pialert_update_local($satellites, $automatic);
    $last = null;
    $pending = 'pending';
    $release = null;
    if ($manual) {
        $release = pialert_update_package('Pi.Alert', 'pialert_latest.tar');
        $pending = 'failed';
    } else {
        $cache = $root . '/auto_Update.info';
        $notes = @file_get_contents($cache);
        $journal = $local['journal'];
        if (is_string($notes) && trim($notes) !== '') {
            $release = pialert_update_release($notes);
            $last = @filemtime($cache) ?: null;
            $pending = 'failed';
        } elseif (!empty($journal['Journal_DateTime'])) {
            $checked = DateTimeImmutable::createFromFormat('Y-m-d H:i:s', $journal['Journal_DateTime'], $local['zone']);
            if ($checked) {
                $last = $checked->getTimestamp();
                if ($journal['LogString'] === 'LogStr_0067') $pending = 'current';
                if ($journal['LogString'] === 'LogStr_0066') $pending = 'failed';
            }
        }
    }

    $components = ['pialert' => [
        'installed' => (string)$version, 'available' => $release['version'] ?? '',
        'state' => $release ? pialert_update_state((string)$version, $release['version']) : $pending,
        'release' => $release,
    ]];
    if ($satellites) $components['satellites'] = pialert_update_satellites($local['satellites'], $manual);
    if (pialert_v4_config_enabled('SCAN_WEBSERVICES')) $components['geo'] = pialert_update_geo($manual);
    if ($manual) $last = time();
    $next = null;
    if ($automatic && !$paused) {
        $schedule = pialert_config_value('AUTO_UPDATE_CHECK_CRON');
        if (is_string($schedule)) {
            $date = pialert_update_next($schedule, new DateTimeImmutable('now', $local['zone']));
            if ($date) $next = date('Y-m-d H:i', $date->getTimestamp());
        }
    }
    return ['components' => $components, 'automatic' => $automatic, 'paused' => $paused, 'offline' => $offline,
        'last' => $last ? date('Y-m-d H:i', $last) : null, 'next' => $next, 'manual' => $manual];
}
