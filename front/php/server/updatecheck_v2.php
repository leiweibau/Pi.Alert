<?php
require_once __DIR__ . '/session.php';
require_once __DIR__ . '/csrf.php';
pialert_start_session();
pialert_require_method('POST');
if (($_SESSION['login'] ?? 0) != 1) {
    http_response_code(401);
    exit;
}
pialert_validate_csrf();
session_write_close();

require_once __DIR__ . '/timezone.php';
require_once __DIR__ . '/util.php';
require_once __DIR__ . '/language_switch.php';
require __DIR__ . '/../language/' . $pia_lang_selected . '.php';
require_once __DIR__ . '/../update-view.php';

header('Content-Type: text/html; charset=UTF-8');
header('Cache-Control: no-store');
pialert_update_view(pialert_update_overview(true));
