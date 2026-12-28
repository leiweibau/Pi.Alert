<?php
error_reporting(E_ERROR | E_PARSE);
ini_set('display_errors', '0');
ini_set('log_errors', '1');

define('PIALERT_V4_PUBLIC_ENTRY', true);
require_once __DIR__ . '/php/bootstrap.php';
pialert_v4_start_session();
pialert_require_method('GET');
if (($_SESSION['login'] ?? 0) != 1) {
    header('Location: ' . pialert_v4_route('login'));
    exit;
}

pialert_v4_load_language();
require_once __DIR__ . '/php/shell.php';
require_once __DIR__ . '/php/update-view.php';

$data = pialert_update_overview(false);
pialert_v4_shell_start($pia_lang['Updatecheck_Title'], 'updatecheck', ['css/updatecheck.css'],
    static fn(): string => '<button type="button" class="btn btn-primary" id="uc-check" aria-controls="updatecheck_result">'
        . '<i class="bi bi-arrow-repeat" aria-hidden="true"></i><span>' . h($pia_lang['MT_Tools_Updatecheck']) . '</span></button>');
?>
<div id="updatecheck">
  <div id="uc-last" aria-live="polite"></div>
  <div id="uc-error" class="alert alert-danger" role="alert" hidden><?= h($pia_lang['V4_Update_Check_Failed']) ?></div>
  <div id="updatecheck_result" data-geodb-error-message="<?= h($pia_lang['V4_GeoDB_Update_Failed']) ?>">
    <?php pialert_update_view($data); ?>
  </div>
</div>
<?php pialert_v4_shell_end(['js/updatecheck.js']); ?>
