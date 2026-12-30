<?php
// Read the literal values used by the GUI from Python configuration data.
// Unrelated assignments (including multiline lists) must not affect a lookup.
// This reader never evaluates expressions; full validation belongs to Python.
function pialert_config_decode_string(string $literal, &$valid = null): string {
    $valid = true;
    $escapes = array('a' => "\x07", 'b' => "\x08", 'f' => "\x0c",
        'n' => "\n", 'r' => "\r", 't' => "\t", 'v' => "\x0b",
        '\\' => '\\', "'" => "'", '"' => '"');
    return preg_replace_callback('~\\\\(?:[0-7]{1,3}|x[0-9a-fA-F]{2}|u[0-9a-fA-F]{4}|U[0-9a-fA-F]{8}|.)~s',
        static function ($match) use ($escapes, &$valid) {
            $escape = substr($match[0], 1);
            if (isset($escapes[$escape])) return $escapes[$escape];
            if (preg_match('/^[0-7]{1,3}$/D', $escape)) {
                $codepoint = octdec($escape);
            } elseif (in_array($escape[0], array('x', 'u', 'U'), true) && strlen($escape) > 1) {
                $codepoint = hexdec(substr($escape, 1));
            } else {
                // Reject incomplete escapes for credentials. Named Unicode
                // escapes require a name database and are unsupported here.
                if (in_array($escape[0], ['x', 'u', 'U', 'N'], true)) $valid = false;
                return $match[0];
            }
            if ($codepoint > 0x10ffff || ($codepoint >= 0xd800 && $codepoint <= 0xdfff)) {
                $valid = false;
                return $match[0];
            }
            $unicode = $codepoint <= 0xffff
                ? sprintf('\\u%04x', $codepoint)
                : sprintf('\\u%04x\\u%04x', 0xd800 + (($codepoint - 0x10000) >> 10),
                    0xdc00 + (($codepoint - 0x10000) & 0x3ff));
            $decoded = json_decode('"' . $unicode . '"');
            return is_string($decoded) ? $decoded : $match[0];
        }, substr($literal, 1, -1));
}

function pialert_config_value_from_source(string $contents, string $name) {
    if (!preg_match('/^[A-Z][A-Z0-9_]*$/D', $name)) return false;
    $rawPasswords = array('SMTP_PASS', 'REPORT_MQTT_PASSWORD', 'NTFY_PASSWORD',
        'DDNS_PASSWORD', 'PIHOLE6_PASSWORD', 'FRITZBOX_PASS', 'MIKROTIK_PASS',
        'UNIFI_PASS', 'OPENWRT_PASS', 'ASUSWRT_PASS', 'ADGUARD_PASSWORD',
        'SATELLITE_HTTP_BASIC_AUTH_PASSWORD');
    if (in_array($name, $rawPasswords, true) &&
            pialert_config_value_from_source($contents, 'CONFIG_PASSWORDS_RAW') === true) {
        $pattern = '~^[\t ]*' . preg_quote($name, '~') . '[\t ]*=([^\r\n]*)\r?$~m';
        if (preg_match($pattern, $contents, $rawMatch) !== 1) return false;
        $value = $rawMatch[1];
        // Match the exact wrapper in config_validation.is_wrapped_password.
        if (strlen($value) >= 3 && str_starts_with($value, " '") && str_ends_with($value, "'")) {
            return substr($value, 2, -1);
        }
        return $value;
    }
    $quoted = <<<'REGEX'
(?:'(?:\\[^\r\n]|[^'\\\r\n])*'|"(?:\\[^\r\n]|[^"\\\r\n])*")
REGEX;
    $gap = '(?:\s|#[^\r\n]*)*';
    $list = '\[' . $gap . '(?:' . $quoted . $gap . '(?:,' . $gap . $quoted . $gap . ')*,?' . $gap . ')?\]';
    $pattern = '~^[\t ]*' . preg_quote($name, '~') . '[\t ]*=[\t ]*(' .
        $quoted . '|' . $list . '|true|false|-?[0-9]+)[\t ]*(?:#[^\r\n]*)?\r?$~mi';
    if (preg_match($pattern, $contents, $match) !== 1) return false;
    $literal = $match[1];
    if ($literal[0] === '[') {
        // Skip comments as tokens so quoted text in comments is not a list item.
        preg_match_all('~(' . $quoted . ')|#[^\r\n]*~', $literal, $items, PREG_SET_ORDER);
        $values = array();
        foreach ($items as $item) {
            if (isset($item[1]) && $item[1] !== '') $values[] = pialert_config_decode_string($item[1]);
        }
        return $values;
    }
    if ($literal[0] === "'" || $literal[0] === '"') {
        $value = pialert_config_decode_string($literal, $valid);
        if ($name !== 'PIALERT_APIKEY') return $value;
        if (!$valid) return false;
        // Match _recover_legacy_secret_value in back/config_validation.py.
        // Old manually entered keys can contain literal backslashes like \t.
        if (preg_match('/[\x00-\x1f]/', $value) && preg_match('/\S/u', $value)) {
            $value = str_replace('\\\\', '\\', substr($literal, 1, -1));
            $value = str_replace('\\' . $literal[0], $literal[0], $value);
        }
        return $value;
    }
    if (strcasecmp($literal, 'true') === 0) return true;
    if (strcasecmp($literal, 'false') === 0) return false;
    return (int) $literal;
}

function pialert_config_value(string $name, ?string $configfile = null) {
    $contents = @file_get_contents($configfile ?? __DIR__ . '/../../../config/pialert.conf');
    return is_string($contents) ? pialert_config_value_from_source($contents, $name) : false;
}

// The status page and the API must agree on exactly one usable key. Check
// uniqueness and decode from the same snapshot, including during key rotation.
function pialert_config_api_key(?string $configfile = null): ?string {
    $path = $configfile ?? __DIR__ . '/../../../config/pialert.conf';
    if (!@is_file($path)) return null;
    $maxBytes = 524288; // MAX_CONFIG_BYTES in back/config_validation.py
    $source = @file_get_contents($path, false, null, 0, $maxBytes + 1);
    if ($source === false || strlen($source) > $maxBytes) return null;

    // Count even malformed duplicates. Only the canonical name enables access.
    if (preg_match_all('/^[ \t]*PIALERT_APIKEY\b/im', $source, $matches) !== 1
            || trim($matches[0][0]) !== 'PIALERT_APIKEY') return null;

    $key = pialert_config_value_from_source($source, 'PIALERT_APIKEY');
    if (!is_string($key) || preg_match('/\S/u', $key) !== 1
            || preg_match('/\A[^\x00\r\n]{1,4096}\z/u', $key) !== 1) return null;
    return $key;
}
