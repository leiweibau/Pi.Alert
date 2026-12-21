<?php
require_once __DIR__ . '/session.php';
require_once __DIR__ . '/csrf.php';
pialert_start_session();
header('Cache-Control: no-store');
header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
pialert_require_method('POST');
if (($_SESSION['login'] ?? 0) != 1) { http_response_code(403); exit; }
pialert_validate_csrf();
$state = pialert_login_state();
if (!$state['enabled'] || $state['active']) { http_response_code(403); exit; }

$action = $_POST['action'] ?? '';
if ($action === 'begin') {
    $secret = pialert_otp_secret();
    $id = bin2hex(random_bytes(16));
    $_SESSION['otp_setup'] = ['secret'=>$secret, 'id'=>$id, 'until'=>time()+300];
    $uri = 'otpauth://totp/Pi.Alert:' . rawurlencode(gethostname() ?: 'Pi.Alert')
        . '?secret=' . $secret . '&issuer=Pi.Alert&algorithm=SHA1&digits=6&period=30';
    echo json_encode(compact('id', 'uri', 'secret'));
    exit;
}
$pending = $_SESSION['otp_setup'] ?? null;
if (!$pending || $pending['id'] !== ($_POST['id'] ?? '') || $pending['until'] <= time()) {
    http_response_code(409);
    exit;
}
if ($action === 'cancel') {
    unset($_SESSION['otp_setup']);
    echo '{}';
    exit;
}
if ($action !== 'confirm') { http_response_code(400); exit; }

require_once __DIR__ . '/db.php';
require_once __DIR__ . '/auth.php';
require_once __DIR__ . '/journal.php';
require_once __DIR__ . '/config_file.php';
OpenDB();
$password = $_POST['password'] ?? null;
$code = $_POST['code'] ?? null;
$valid = is_string($password) && hash_equals($state['password'], hash('sha256', $password));
// Serialize enrollment with web edits, restores and the login toggle.
$lock = pialert_acquire_config_lock(__DIR__ . '/../../../config/pialert.conf');
try {
    $result = !hash_equals($state['stamp'], pialert_login_state(true)['stamp']) ? 'expired'
        : pialert_otp_verify($state['generation'], $valid && is_string($code) ? $code : '', $pending['secret']);
} finally {
    pialert_release_config_lock($lock);
}
if ($result === 'ok') {
    pialert_revoke_all_remember_tokens($db);
    pialert_logging('a_001', $_SERVER['REMOTE_ADDR'], 'LogStr_OTPActivated', '', '');
    $_SESSION = [];
    session_destroy();
} else {
    pialert_logging('a_001', $_SERVER['REMOTE_ADDR'], 'LogStr_OTPFailed', '', '');
}
echo json_encode(['result'=>$result]);
