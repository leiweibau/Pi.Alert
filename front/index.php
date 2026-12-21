<?php
error_reporting(E_ERROR | E_PARSE);
ini_set('display_errors', '0');
ini_set('log_errors', '1');

define('PIALERT_V4_PUBLIC_ENTRY', true);
require_once __DIR__ . '/php/bootstrap.php';
pialert_v4_start_session();

require_once PIALERT_V4_FRONT_ROOT . '/php/server/db.php';
require_once PIALERT_V4_FRONT_ROOT . '/php/server/auth.php';
require_once PIALERT_V4_FRONT_ROOT . '/php/server/journal.php';

$DBFILE = PIALERT_V4_FRONT_ROOT . '/../db/pialert.db';
OpenDB();

if (isset($_GET['action']) && $_GET['action'] === 'logout') {
    header('Allow: POST');
    http_response_code(405);
    echo 'Method Not Allowed';
    exit;
}
if (($_SERVER['REQUEST_METHOD'] ?? 'GET') === 'POST' && ($_POST['action'] ?? '') === 'logout') {
    pialert_validate_csrf();
    pialert_logging('a_001', $_SERVER['REMOTE_ADDR'], 'LogStr_9002', '', '');
    pialert_revoke_current_remember_token($db);
    $_SESSION = array();
    $sessionCookieName = session_name();
    session_destroy();
    pialert_delete_auth_cookie($sessionCookieName);
    header('Location: ' . pialert_v4_route('login'), true, 303);
    exit;
}

pialert_v4_load_language();
$state = pialert_login_state();
$Pia_WebProtection = $state['enabled'] ? 'true' : 'false';

if ($Pia_WebProtection !== 'true') {
    if (($_SESSION['login'] ?? 0) != 1) {
        pialert_csrf_rotate();
    }
    $_SESSION['login'] = 1;
    $_SESSION['WebProtection'] = $Pia_WebProtection;
    header('Location: ' . pialert_v4_route('home'));
    exit;
}

$Pia_Password = $state['password'];
$otpPending = isset($_SESSION['otp_login']);
$authenticated = false;
if (($_SERVER['REQUEST_METHOD'] ?? 'GET') === 'POST') {
    pialert_validate_csrf();
    if (isset($_POST['cancel'])) {
        unset($_SESSION['otp_login']);
        header('Location: ' . pialert_v4_route('login'), true, 303);
        exit;
    }
    if ($otpPending) {
        $code = $_POST['loginotp'] ?? '';
        $result = pialert_otp_verify($state['generation'], is_string($code) ? $code : '');
        $authenticated = $result === 'ok';
        $remember = $_SESSION['otp_login']['remember'];
    } else {
        $submittedPassword = $_POST['loginpassword'] ?? null;
        $authenticated = is_string($submittedPassword)
            && hash_equals($Pia_Password, hash('sha256', $submittedPassword));
        $remember = isset($_POST['PWRemember']);
        if ($authenticated && $state['active']) {
            session_regenerate_id(true);
            pialert_csrf_rotate();
            $_SESSION['otp_login'] = ['until'=>time()+300, 'remember'=>$remember];
            header('Location: ' . pialert_v4_route('login'), true, 303);
            exit;
        }
    }
    if (!$authenticated) {
        pialert_logging('a_001', $_SERVER['REMOTE_ADDR'], $otpPending ? 'LogStr_OTPFailed' : 'LogStr_9003', '', '');
        $failure = ($result ?? '') === 'locked' ? 'locked' : 'failed';
        header('Location: ' . pialert_v4_route('login') . '?login=' . $failure, true, 303);
        exit;
    }
}

if ($authenticated) {
    unset($_SESSION['otp_login']);
    session_regenerate_id(true);
    pialert_csrf_rotate();
    $_SESSION['login'] = 1;
    $_SESSION['WebProtection'] = $Pia_WebProtection;
    if ($remember) {
        pialert_issue_remember_token($db);
    } else {
        pialert_revoke_current_remember_token($db);
    }
    pialert_logging('a_001', $_SERVER['REMOTE_ADDR'], 'LogStr_9001', '', '');
    header('Location: ' . pialert_v4_route('home'), true, 303);
    exit;
}

if (($_SESSION['login'] ?? 0) == 1) {
    header('Location: ' . pialert_v4_route('home'));
    exit;
}

$appearance = pialert_v4_ui_read()['appearance'];
$darkMode = $appearance['dark_mode'];
$defaultPassword = $Pia_Password === '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92';
$loginFailed = in_array($_GET['login'] ?? '', ['failed','locked'], true);
$errorKey = !$otpPending ? 'Login_Failed' : (($_GET['login'] ?? '') === 'locked' ? 'V4_OTP_Locked' : 'V4_OTP_Invalid');
$assetVersion = rawurlencode(pialert_v4_asset_version() . '-login-remember-switch');
?>
<!doctype html>
<html lang="<?= h(str_replace('_', '-', pathinfo(pialert_v4_language_file(), PATHINFO_FILENAME))); ?>" data-bs-theme="<?= $darkMode ? 'dark' : 'light'; ?>" data-lte-color-mode="off">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="manifest" href="<?= h(pialert_v4_asset('manifest.php')); ?>">
  <meta name="mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-title" content="Pi.Alert">
  <meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
  <link rel="apple-touch-icon" href="<?= h(safe_web_url($appearance['favicon'], 'img/favicons/flat_blue_white.png')); ?>">
  <title>Pi.Alert | <?= h($pia_lang['Login_Submit']); ?></title>
  <link rel="stylesheet" href="<?= h(pialert_v4_asset('lib/adminlte-4.10.1/css/adminlte.min.css')); ?>">
  <link rel="stylesheet" href="<?= h(pialert_v4_asset('css/pialert-v4.css')); ?>?v=<?= $assetVersion; ?>">
</head>
<body class="login-page bg-body-secondary">
<div class="login-box">
  <div class="login-logo"><a href="<?= h(pialert_v4_route('login')); ?>">Pi.<strong>Alert</strong></a></div>
  <div class="card card-outline card-primary">
    <div class="card-body login-card-body">
      <p class="login-box-msg"><?= h($otpPending ? 'Pi.Alert · TOTP' : $pia_lang['Login_Box']); ?></p>
      <?php if ($loginFailed): ?><div class="alert alert-danger" role="alert"><?= h($pia_lang[$errorKey]); ?></div><?php endif; ?>
      <form action="<?= h(pialert_v4_route('login')); ?>" method="post">
        <input type="hidden" name="_csrf" value="<?= h(pialert_csrf_token()); ?>">
        <?php if ($otpPending): ?>
        <div class="mb-3"><label for="loginotp" class="form-label"><?= h($pia_lang['OTP_Code']); ?></label>
          <input id="loginotp" class="form-control" name="loginotp" inputmode="numeric" pattern="[0-9]{6}" maxlength="6" autocomplete="one-time-code" required autofocus></div>
        <?php else: ?>
        <div class="mb-3"><label for="loginpassword" class="form-label"><?= h($pia_lang['Login_Psw-box']); ?></label><input id="loginpassword" type="password" class="form-control" name="loginpassword" autocomplete="current-password" required autofocus></div>
        <div class="form-check form-switch pialert-login-remember mb-3"><input class="form-check-input" type="checkbox" role="switch" name="PWRemember" id="PWRememberBox"><label class="form-check-label" for="PWRememberBox"><?= h($pia_lang['Login_Remember']); ?> <small><?= h($pia_lang['Login_Remember_small']); ?></small></label></div>
        <?php endif; ?>
        <button type="submit" class="btn btn-primary w-100"><?= h($pia_lang['Login_Submit']); ?></button>
        <?php if ($otpPending): ?>
        <button type="submit" name="cancel" class="btn btn-link w-100" formnovalidate><?= h($pia_lang['Gen_Cancel']); ?></button>
        <small><?= h($pia_lang['OTP_Reset']); ?></small>
        <?php endif; ?>
      </form>
      <?php if (!$otpPending): ?>
      <button class="btn btn-link w-100 mt-2" type="button" data-pialert-toggle="password-info" aria-controls="password-info" aria-expanded="<?= $defaultPassword ? 'true' : 'false'; ?>"><?= h($pia_lang['Login_Toggle_Info']); ?></button>
      <?php endif; ?>
    </div>
  </div>
  <div id="password-info" class="alert alert-<?= $defaultPassword ? 'danger' : 'info'; ?> mt-4<?= $defaultPassword && !$otpPending ? '' : ' d-none'; ?>" role="status">
    <h2 class="h5"><?= h($defaultPassword ? $pia_lang['Login_Toggle_Alert_headline'] : $pia_lang['Login_Toggle_Info_headline']); ?></h2>
    <?php if ($defaultPassword): ?><p><?= h($pia_lang['Login_Default_Password_Active']); ?></p><?php endif; ?>
    <p><?= h($pia_lang['Login_Psw_run']); ?><br><code>./pialert-cli set_password <?= h($pia_lang['Login_Psw_new']); ?></code><br><?= h($pia_lang['Login_Psw_folder']); ?></p>
  </div>
</div>
<script src="<?= h(pialert_v4_asset('lib/bootstrap-5.3.8/js/bootstrap.bundle.min.js')); ?>"></script>
<script src="<?= h(pialert_v4_asset('lib/adminlte-4.10.1/js/adminlte.min.js')); ?>"></script>
<script src="<?= h(pialert_v4_asset('js/pialert-v4.js')); ?>?v=<?= $assetVersion; ?>"></script>
</body>
</html>
