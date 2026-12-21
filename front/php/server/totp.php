<?php
// The instance has one login. Keep its enrollment and replay counter outside
// the web root, pialert.conf, and both downloadable application databases.
const PIALERT_OTP_DIR = __DIR__ . '/../../../config/.auth';
const PIALERT_OTP_FILE = PIALERT_OTP_DIR . '/totp.sqlite';
const PIALERT_OTP_ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567';

// Keep a consistent snapshot throughout each request, including token issuance.
function pialert_login_state(bool $refresh = false): array {
    static $state;
    if (!$refresh && isset($state)) return $state;
    require_once __DIR__ . '/config_read.php';
    $config = file_get_contents(__DIR__ . '/../../../config/pialert.conf');
    if ($config === false) throw new RuntimeException('Cannot read login settings');
    // Missing, conflicting or malformed settings must never grant access.
    $enabled = preg_match_all('/^\h*PIALERT_WEB_PROTECTION\h*=/mi', $config) !== 1
        || !preg_match('/^\h*PIALERT_WEB_PROTECTION\h*=\h*False\h*(?:#.*)?\r?$/mi', $config);
    $password = (string) pialert_config_value_from_source($config, 'PIALERT_WEB_PASSWORD');
    $otp = pialert_otp_status();
    $stamp = hash('sha256', (int)$enabled . ':' . $password . ':' . (int)$otp['active'] . ':' . $otp['generation']);
    return $state = $otp + compact('enabled', 'password', 'stamp');
}

function pialert_otp_db(): SQLite3 {
    $mask = umask(0077);
    try {
        if (is_link(PIALERT_OTP_DIR) || is_link(PIALERT_OTP_FILE)) throw new RuntimeException('Invalid OTP path');
        if (!is_dir(PIALERT_OTP_DIR) && !@mkdir(PIALERT_OTP_DIR, 0700) && !is_dir(PIALERT_OTP_DIR)) {
            throw new RuntimeException('Cannot create private directory');
        }
        if (!chmod(PIALERT_OTP_DIR, 0700)) throw new RuntimeException('Cannot secure private directory');
        $db = new SQLite3(PIALERT_OTP_FILE);
        $db->enableExceptions(true);
        $db->busyTimeout(3000);
        if (!chmod(PIALERT_OTP_FILE, 0600)) throw new RuntimeException('Cannot secure OTP storage');
        $db->exec('PRAGMA secure_delete=ON');
        $db->exec('CREATE TABLE IF NOT EXISTS LoginFactor (
            id INTEGER PRIMARY KEY CHECK(id=1), seed TEXT, generation TEXT NOT NULL,
            last_step INTEGER DEFAULT -1, failures INTEGER DEFAULT 0, retry_after INTEGER DEFAULT 0)');
        $db->exec("INSERT OR IGNORE INTO LoginFactor(id,generation) VALUES(1,'')");
        return $db;
    } finally { umask($mask); }
}

function pialert_otp_status(): array {
    clearstatcache();
    if (!file_exists(PIALERT_OTP_DIR) && !is_link(PIALERT_OTP_DIR)) return ['active'=>false, 'generation'=>''];
    if (is_link(PIALERT_OTP_DIR) || is_link(PIALERT_OTP_FILE)) throw new RuntimeException('Invalid OTP path');
    $db = new SQLite3(PIALERT_OTP_FILE, SQLITE3_OPEN_READONLY);
    $db->enableExceptions(true);
    $db->busyTimeout(3000);
    $state = $db->querySingle('SELECT seed IS NOT NULL AS active, generation FROM LoginFactor WHERE id=1', true);
    if (!$state) throw new RuntimeException('Cannot read OTP status');
    return ['active'=>(bool)$state['active'], 'generation'=>$state['generation']];
}

// RFC 6238, SHA-1, 160-bit key, 30 second steps, six digits.
function pialert_otp_secret(): string {
    $secret = '';
    for ($i = 0; $i < 32; $i++) $secret .= PIALERT_OTP_ALPHABET[random_int(0, 31)];
    return $secret;
}

function pialert_otp_code(string $secret, int $step): string {
    if (!preg_match('/^[A-Z2-7]{32}$/D', $secret)) throw new RuntimeException('Invalid OTP key');
    $bits = '';
    foreach (str_split($secret) as $char) $bits .= sprintf('%05b', strpos(PIALERT_OTP_ALPHABET, $char));
    $key = '';
    foreach (str_split($bits, 8) as $byte) $key .= chr(bindec($byte));
    $digest = hash_hmac('sha1', pack('J', $step), $key, true);
    $offset = ord($digest[19]) & 15;
    $value = unpack('N', substr($digest, $offset, 4))[1] & 0x7fffffff;
    return sprintf('%06d', $value % 1000000);
}

// A single write lock serializes checks from all browsers. The caller passes
// the generation observed at password verification, never an ID from the client.
function pialert_otp_verify(string $generation, string $code, ?string $enroll = null): string {
    $db = pialert_otp_db();
    $db->exec('BEGIN IMMEDIATE');
    try {
        $state = $db->querySingle('SELECT * FROM LoginFactor WHERE id=1', true);
        $now = time();
        if (!$state || !hash_equals($state['generation'], $generation)
            || (($state['seed'] === null) !== ($enroll !== null))) {
            $db->exec('ROLLBACK');
            return 'expired';
        }
        if ($state['retry_after'] > $now) {
            $db->exec('ROLLBACK');
            return 'locked';
        }
        $secret = $enroll ?? $state['seed'];
        $step = intdiv($now, 30);
        $matched = null;
        if (preg_match('/^[0-9]{6}$/D', $code)) {
            foreach ([$step - 1, $step, $step + 1] as $counter) {
                if (hash_equals(pialert_otp_code($secret, $counter), $code) && $counter > $state['last_step']) {
                    $matched = $counter;
                }
            }
        }
        if ($matched === null) {
            $locked = $state['failures'] >= 4;
            $db->exec($locked
                ? 'UPDATE LoginFactor SET failures=0, retry_after=' . ($now + 300)
                : 'UPDATE LoginFactor SET failures=failures+1');
            $db->exec('COMMIT');
            return $locked ? 'locked' : 'invalid';
        }
        $stmt = $db->prepare('UPDATE LoginFactor SET seed=:key, generation=:generation,
            last_step=:step, failures=0, retry_after=0 WHERE id=1');
        $stmt->bindValue(':key', $secret, SQLITE3_TEXT);
        $stmt->bindValue(':generation', $enroll === null ? $generation : bin2hex(random_bytes(24)), SQLITE3_TEXT);
        $stmt->bindValue(':step', $matched, SQLITE3_INTEGER);
        $stmt->execute();
        $db->exec('COMMIT');
        return 'ok';
    } catch (Throwable $e) {
        $db->exec('ROLLBACK');
        throw $e;
    }
}
