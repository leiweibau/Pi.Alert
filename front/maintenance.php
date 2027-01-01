<?php
error_reporting(E_ERROR | E_PARSE);
ini_set('display_errors', '0');
ini_set('log_errors', '1');
define('PIALERT_V4_PUBLIC_ENTRY', true);
require_once __DIR__ . '/php/bootstrap.php';
pialert_v4_start_session();
if (($_SESSION['login'] ?? 0) != 1) { header('Location: ' . pialert_v4_route('login')); exit; }
if (($_SERVER['REQUEST_METHOD'] ?? 'GET') !== 'GET') { header('Allow: GET'); http_response_code(405); exit('Method Not Allowed'); }
pialert_v4_load_language();
require_once __DIR__ . '/php/header_func.php';
require_once __DIR__ . '/php/shell.php';

function v4_mt_label(string $key, string $fallback): string {
    global $pia_lang;
    return pialert_v4_ui_plain_label((string) ($pia_lang[$key] ?? $fallback));
}
function v4_mt_button(array $action, string $detail = '', string $detailTitle = ''): void {
    global $pia_lang;
    [$id, $label, $description, $url, $confirmTitle, $confirmText] = $action;
    $title = v4_mt_label($label, $id);
    ?>
    <div class="col-12 col-lg-6"><div class="border rounded p-3 h-100 d-flex flex-wrap gap-3 align-items-start<?= $id === 'delete-inactive' ? ' mt-inactive-action' : ''; ?>">
      <button type="button" class="btn btn-outline-primary" data-mt-action="<?= h($id); ?>" data-mt-url="<?= h($url); ?>" data-mt-title="<?= h(v4_mt_label($confirmTitle, $title)); ?>" data-mt-confirm="<?= h(v4_mt_label($confirmText, $title)); ?>"><?= h($title); ?></button>
      <?php if ($id === 'delete-inactive'): ?><button type="button" class="btn btn-outline-info" data-bs-toggle="modal" data-bs-target="#modal-mt-log" data-log="inactivehosts" aria-label="<?= h($title . ': ' . $pia_lang['V4_Info']); ?>"><i class="bi bi-info-circle me-1" aria-hidden="true"></i><?= h($pia_lang['V4_Info']); ?></button><?php endif; ?>
      <span class="small text-body-secondary flex-grow-1"><?= h(v4_mt_label($description, '')); ?><?php if ($detail !== ''): ?><span class="d-block mt-2 fw-semibold text-body-emphasis"<?= $detailTitle !== '' ? ' title="' . h($detailTitle) . '"' : ''; ?>><?= h($detail); ?></span><?php endif; ?></span>
    </div></div>
    <?php
}
function v4_mt_login_locked_notice(): void {
    global $pia_lang;
    ?>
    <?= h($pia_lang['OTP_LoginLocked']); ?>
    <a href="<?= h(pialert_v4_route('documentation')); ?>#otp/how-login-commands-affect-totp" target="_blank" rel="noopener noreferrer"><?= h($pia_lang['OTP_Documentation']); ?></a>
    <?php
}

function v4_mt_setting_action_row(array $action, bool $danger = false): void {
    [$id, $label, $description, $url, $confirmTitle, $confirmText] = $action;
    $title = v4_mt_label($label, $id);
    ?>
    <div class="mt-security-row">
      <div class="mt-security-control"><button type="button" class="btn <?= $danger ? 'btn-outline-danger' : 'btn-outline-primary'; ?>" data-mt-action="<?= h($id); ?>" data-mt-url="<?= h($url); ?>" data-mt-title="<?= h(v4_mt_label($confirmTitle, $title)); ?>" data-mt-confirm="<?= h(v4_mt_label($confirmText, $title)); ?>"><?= h($title); ?></button></div>
      <div class="mt-security-description<?= $danger ? ' text-danger' : ' text-body-secondary'; ?>">
        <?= h(v4_mt_label($description, '')); ?>
        <?php if ($id === 'test-notification'): ?>
          <div class="alert mt-2 mb-0" id="mt-notification-result" role="status" aria-live="polite" hidden></div>
        <?php endif; ?>
      </div>
    </div>
    <?php
}

$configPath = __DIR__ . '/../config/pialert.conf';
$dbPath = __DIR__ . '/../db/pialert.db';
$toolsPath = __DIR__ . '/../db/pialert_tools.db';
$configContents = (string) (@file_get_contents($configPath) ?: '');
$filters = $satellites = array();
if (is_file($dbPath)) {
    $db = new SQLite3($dbPath, SQLITE3_OPEN_READONLY);
    foreach (array('SELECT * FROM Devices_table_filter ORDER BY reserve_a ASC, filtername ASC'=>'filters', 'SELECT * FROM Satellites ORDER BY sat_name ASC'=>'satellites') as $sql=>$variable) {
        $result = @$db->query($sql);
        if ($result) while ($row = $result->fetchArray(SQLITE3_ASSOC)) ${$variable}[] = $row;
    }
    $db->close();
}
$backupFiles = glob(__DIR__ . '/../db/pialertdb_*.zip') ?: array();
$backupFiles = array_values(array_filter($backupFiles, static function ($file) {
    return preg_match('/^pialertdb_[0-9]{8}_[0-9]{6}\.zip$/D', basename($file)) === 1
        && is_file($file) && !is_link($file) && is_readable($file);
}));
natsort($backupFiles);
$latestBackup = $backupFiles ? end($backupFiles) : null;
$restoreBackups = array_reverse(array_values($backupFiles));
$tab = isset($_GET['tab']) && is_string($_GET['tab']) && in_array($_GET['tab'], array('1','2','3','4','5'), true) ? $_GET['tab'] : '1';
if ($tab === '5' && empty($_SESSION['SATELLITES_ACTIVE'])) $tab = '1';
$scanStatus = scanstatus();
$actionGroups = array(
    'tools'=>array(
        array('delete-devices','MT_Tool_del_alldev','MT_Tool_del_alldev_text','php/server/devices.php?action=deleteAllDevices','MT_Tool_del_alldev_noti','MT_Tool_del_alldev_noti_text'),
        array('delete-unknown','MT_Tool_del_unknowndev','MT_Tool_del_unknowndev_text','php/server/devices.php?action=deleteUnknownDevices','MT_Tool_del_unknowndev_noti','MT_Tool_del_unknowndev_noti_text'),
        array('delete-empty-mac','MT_Tool_del_empty_macs','MT_Tool_del_empty_macs_text','php/server/devices.php?action=deleteAllWithEmptyMACs','MT_Tool_del_empty_macs_noti','MT_Tool_del_empty_macs_noti_text'),
        array('delete-events','MT_Tool_del_allevents','MT_Tool_del_allevents_text','php/server/devices.php?action=deleteEvents','MT_Tool_del_allevents_noti','MT_Tool_del_allevents_noti_text'),
        array('reset-voided','MT_Tool_reset_voided','MT_Tool_reset_voided_text','php/server/devices.php?action=resetVoidedEvents','MT_Tool_reset_voided','MT_Tool_reset_voided_text'),
        array('delete-history','MT_Tool_del_ActHistory','MT_Tool_del_ActHistory_text','php/server/devices.php?action=deleteActHistory','MT_Tool_del_ActHistory_noti','MT_Tool_del_ActHistory_noti_text'),
        array('delete-speedtest','MT_Tool_del_speedtest','MT_Tool_del_speedtest_text','php/server/devices.php?action=DeleteSpeedtestResults','MT_Tool_del_speedtest','MT_Tool_del_speedtest_text'),
        array('delete-nmap','MT_Tool_del_nmapscans','MT_Tool_del_nmapscans_text','php/server/devices.php?action=DeleteNmapScansResults','MT_Tool_del_nmapscans','MT_Tool_del_nmapscans_text'),
        array('delete-inactive','MT_Tool_del_Inactive_Hosts','MT_Tool_del_Inactive_Hosts_text','php/server/devices.php?action=DeleteInactiveHosts','MT_Tool_del_Inactive_Hosts','MT_Tool_del_Inactive_Hosts_text'),
        array('delete-services','MT_Tool_del_allserv','MT_Tool_del_allserv_text','php/server/services.php?action=DeleteAllWebServices','MT_Tool_del_allserv_noti','MT_Tool_del_allserv_noti_text'),
    ),
    'backup'=>array(
        array('backup-db','MT_Tool_backup','MT_Tool_backup_text','php/server/files.php?action=BackupDBtoArchive','MT_Tool_backup_noti','MT_Tool_backup_noti_text'),
        array('restore-db','MT_Tool_restore','MT_Tool_restore_text','php/server/files.php?action=RestoreDBfromArchive','MT_Tool_restore_noti','MT_Tool_restore_noti_text'),
        array('purge-db','MT_Tool_purgebackup','MT_Tool_purgebackup_text','php/server/files.php?action=PurgeDBBackups','MT_Tool_purgebackup_noti','MT_Tool_purgebackup_noti_text'),
        array('backup-csv','MT_Tool_backupcsv','MT_Tool_backupcsv_text','php/server/files.php?action=BackupDBtoCSV','MT_Tool_backupcsv_noti','MT_Tool_backupcsv_noti_text'),
        array('backup-config','MT_Tool_ConfBackup','MT_Tool_ConfBackup_text','php/server/files.php?action=BackupConfigFile&reload=yes','MT_Tool_ConfBackup','MT_Tool_ConfBackup_text'),
    ),
);
$scanActions = array(
    array('main','MT_Tool_mainscan','ARPSCAN_ACTIVE','php/server/devices.php?action=EnableMainScan','MT_Tool_mainscan_noti','MT_Tool_mainscan_noti_text'),
    array('web','MT_Tool_webservicemon','SCAN_WEBSERVICES','php/server/services.php?action=EnableWebServiceMon','MT_Tool_webservicemon_noti','MT_Tool_webservicemon_noti_text'),
    array('icmp','MT_Tool_icmpmon','ICMPSCAN_ACTIVE','php/server/icmpmonitor.php?action=EnableICMPMon','MT_Tool_icmpmon_noti','MT_Tool_icmpmon_noti_text'),
    array('satellite','MT_Tool_satellites','SATELLITES_ACTIVE','php/server/devices.php?action=EnableSatelliteScan','MT_Tool_satellites_noti','MT_Tool_satellites_noti_text'),
    array('rogue','RogueDHCP','SCAN_ROGUE_DHCP','php/server/files.php?action=ToggleRogueDHCP','RogueDHCP','MT_Tools_RogueDHCP_a'),
);
$imports = array('FB'=>array('Fritz!Box','FRITZBOX_ACTIVE'),'MT'=>array('Mikrotik','MIKROTIK_ACTIVE'),'UF'=>array('UniFi','UNIFI_ACTIVE'),'OW'=>array('OpenWRT','OPENWRT_ACTIVE'),'AW'=>array('Asus Router','ASUSWRT_ACTIVE'),'PF'=>array('pfSense','PFSENSE_ACTIVE'),'OPN'=>array('OPNsense','OPNSENSE_ACTIVE'),'AG'=>array('AdGuard','ADGUARD_ACTIVE'),'PiN'=>array('Pi-hole Network','PIHOLE_ACTIVE'),'PiD'=>array('Pi-hole DHCP','DHCP_ACTIVE'));
$logs = array(
    'scan'=>array('MT_Tools_Logviewer_Scan','Scan'),
    'iplog'=>array('MT_Tools_Logviewer_IPLog','Internet Check / Scheduled tasks'),
    'vendor'=>array('MT_Tools_Logviewer_Vendor','Vendor Update'),
    'cleanup'=>array('MT_Tools_Logviewer_Cleanup','Cleanup'),
    'webservices'=>array('MT_Tools_Logviewer_WebServices','Web Services'),
    'speedtest'=>array('V4_Speedtest_Cron','Speedtest (Cron)'),
    'nmap'=>array('MT_Tools_Logviewer_Nmap','Nmap (Session)'),
);
$columns = array('Group'=>'getGroups','Owner'=>'getOwners','Type'=>'getDeviceTypes','Location'=>'getLocations','ConnectType'=>'getConnectionType','LinkSpeed'=>'getLinkSpeed');
$filterSearchColumns = array();
$deviceColumns = pialert_v4_device_columns();
foreach (array('Name', 'Owner', 'Group', 'Location', 'Type', 'LastIP', 'MACAddress', 'MACVendor', 'ConnectionType') as $columnId) {
    $index = array_search($columnId, array_keys($deviceColumns), true);
    $column = $deviceColumns[$columnId];
    $filterSearchColumns[$index] = v4_mt_label($column['label'] ?? '', $column['fallback']);
}
$apiKey = pialert_config_api_key() ?? '';
pialert_v4_shell_start(v4_mt_label('MT_Title','Settings'), 'maintenance', array('css/maintenance.css'));
?>
<section id="v4-maintenance-page" data-cancel="<?= h($pia_lang['Gen_Cancel'] ?? 'Cancel'); ?>" data-confirm="<?= h($pia_lang['Gen_Okay'] ?? 'OK'); ?>" data-done="<?= h($pia_lang['V4_Done']); ?>" data-request-error="<?= h($pia_lang['V4_Request_Failed']); ?>" data-loading="<?= h($pia_lang['V4_Loading']); ?>" data-loading-error="<?= h($pia_lang['V4_Loading_Failed']); ?>" data-config-error="<?= h($pia_lang['V4_Config_Load_Failed']); ?>" data-import-label="<?= h($pia_lang['V4_Import']); ?>" data-ignore-list="<?= h($pia_lang['MT_Tool_ignorelist']); ?>" data-delete-satellite="<?= h($pia_lang['V4_Delete_Satellite']); ?>" data-log-viewer="<?= h($pia_lang['V4_Log_Viewer']); ?>">
  <div class="card mb-3 mt-status-card"><div class="card-header d-flex align-items-center gap-2"><h2 class="card-title mb-0"><?= h($pia_lang['V4_Status']); ?></h2><a href="<?= h(pialert_v4_route('systeminfo')); ?>" aria-label="<?= h($pia_lang['V4_System_Info']); ?>"><i class="bi bi-info-circle"></i></a></div><div class="card-body"><dl class="row mb-0">
    <dt class="col-sm-4 mt-status-db-main"><?= h(v4_mt_label('MT_database_lastmod','Database')); ?></dt><dd class="col-sm-8 mt-status-db-main"><?= h(is_file($dbPath) ? date('d.m.Y, H:i:s',filemtime($dbPath)) . ' / ' . number_format(filesize($dbPath)/1000000,2,',','.') . ' MB (Main)' : '—'); ?><?= is_file(__DIR__ . '/../db/pialert_journal_buffer') ? ' *' : ''; ?></dd>
    <dt class="col-sm-4 d-none d-sm-block">&nbsp;</dt><dd class="col-sm-8"><?= h(is_file($toolsPath) ? date('d.m.Y, H:i:s',filemtime($toolsPath)) . ' / ' . number_format(filesize($toolsPath)/1000000,2,',','.') . ' MB (Tools)' : '—'); ?></dd>
    <dt class="col-sm-4"><?= h(v4_mt_label('MT_config_lastmod','Config')); ?></dt><dd class="col-sm-8"><?= h(is_file($configPath) ? date('d.m.Y, H:i:s',filemtime($configPath)) : '—'); ?></dd>
    <dt class="col-sm-4"><?= h(v4_mt_label('MT_arp_status','Scan status')); ?></dt><dd class="col-sm-8"><?php if ($scanStatus['sidebar_state'] === 'Active'): ?><span id="arpproccounter" data-no-scans="<?= h($pia_lang['MT_arpscancout_norun']); ?>"><?= is_file(__DIR__ . '/../back/.scanning') ? '' : h($pia_lang['MT_arpscancout_norun']); ?></span> <?php endif; ?><?= h(strip_tags($scanStatus['result_html'] . $scanStatus['timer_output'])); ?></dd>
    <dt class="col-sm-4" id="mt-api-key-label"><?= h($pia_lang['V4_API_Key']); ?></dt><dd class="col-sm-8"><input class="form-control form-control-sm" id="mt-api-key" type="text" value="<?= h($apiKey); ?>" placeholder="<?= h(v4_mt_label('MT_Tool_setapikey_false','Not configured')); ?>" aria-labelledby="mt-api-key-label" autocomplete="off" spellcheck="false" readonly></dd>
    <?php foreach (array(false,true) as $web): ?><dt class="col-sm-4"><?= h(v4_mt_label($web ? 'MT_notification_config_webmon' : 'MT_notification_config','Notifications')); ?></dt><dd class="col-sm-8"><?php foreach (array('WEBGUI','TELEGRAM','MAIL','PUSHSAFER','PUSHOVER','NTFY','DISCORD') as $name): $key = 'REPORT_' . $name . ($web ? '_WEBMON' : ''); if (!preg_match('/^\s*' . preg_quote($key,'/') . '\s*=\s*(true|false)\b/mi',$configContents,$match)) continue; ?><span class="badge <?= strcasecmp($match[1],'true') === 0 ? 'text-bg-success' : 'text-bg-secondary'; ?> me-1"><?= h($name); ?></span><?php endforeach; ?></dd><?php endforeach; ?>
  </dl><details class="mt-2"><summary><?= h($pia_lang['V4_Backups']); ?></summary><dl class="row mt-2"><dt class="col-sm-4"><?= h(v4_mt_label('MT_database_backup','Database backups')); ?></dt><dd class="col-sm-8"><span id="autobackupdbcount">—</span> / <span id="autobackupdbsize">—</span></dd><dt class="col-sm-4"><?= h(v4_mt_label('MT_config_backup','Config backups')); ?></dt><dd class="col-sm-8" id="autobackupconfcount">—</dd><dt class="col-sm-4"><?= h(v4_mt_label('MT_Stats_autobkp','Automatic backup')); ?></dt><dd class="col-sm-8"><?= !empty($_SESSION['AUTO_DB_BACKUP']) ? h($pia_lang['Gen_on'] ?? 'On') : h($pia_lang['Gen_off'] ?? 'Off'); ?> <span id="autobackupstatus"></span></dd></dl></details>
  <details><summary><?= h(v4_mt_label('MT_Tool_ignorelist','Ignore list')); ?></summary><dl class="row mt-2"><?php foreach (array('MAC_IGNORE_LIST'=>'MAC','IP_IGNORE_LIST'=>'IP','HOSTNAME_IGNORE_LIST'=>'Hostname') as $key=>$kind): ?><dt class="col-sm-4"><?= h($kind); ?></dt><dd class="col-sm-8"><?php $entries = get_config_parmeter($key); if (!is_array($entries)) $entries = array(); foreach ($entries as $entry): $entry=trim($entry); if ($entry === '') continue; if ($kind === 'Hostname'): ?><?= h($entry); ?> <?php else: ?><button type="button" class="btn btn-link btn-sm p-0 me-2" data-ignore-kind="<?= h($kind); ?>" data-ignore-value="<?= h($entry); ?>"><?= h($entry); ?> <i class="bi bi-x-circle" aria-hidden="true"></i></button><?php endif; endforeach; if (!$entries): ?><?= h(v4_mt_label('MT_Tool_ignorelist_false','None')); ?><?php endif; ?></dd><?php endforeach; ?></dl></details></div></div>
  <div class="card mb-3"><div class="card-header"><h2 class="card-title mb-0"><?= h($pia_lang['V4_Log_Viewer']); ?></h2></div><div class="card-body d-flex flex-wrap justify-content-center gap-2"><?php foreach ($logs as $id=>$label): ?><button type="button" class="btn btn-outline-primary" data-bs-toggle="modal" data-bs-target="#modal-mt-log" data-log="<?= h($id); ?>"><?= h($label[0] === null ? $label[1] : v4_mt_label($label[0], $label[1])); ?></button><?php endforeach; ?><button type="button" class="btn btn-outline-danger" data-mt-action="logging" data-mt-url="php/server/files.php?action=ToggleExtLogging" data-toggle-state="<?= (int) !empty($_SESSION['PRINT_LOG']); ?>" data-mt-title="<?= h(v4_mt_label('MT_Tools_Logviewer_ext_a','Extended logging')); ?>" data-mt-confirm="<?= h(v4_mt_label('MT_Tools_Logviewer_ext_b','Toggle logging?')); ?>"><?= h(v4_mt_label('MT_Tools_Logviewer_ext_a','Extended logging')); ?> (<?= !empty($_SESSION['PRINT_LOG']) ? h($pia_lang['Gen_on'] ?? 'On') : h($pia_lang['Gen_off'] ?? 'Off'); ?>)</button></div></div>
  <div class="card mb-3"><div class="card-header p-0"><ul class="nav nav-tabs card-header-tabs px-3 pt-2" role="tablist"><?php foreach (array('1'=>array('Settings','MT_Tools_Tab_Settings'),'4'=>array('GUI','MT_Tools_Tab_GUI'),'2'=>array('Tools','MT_Tools_Tab_Tools'),'3'=>array('Backup','MT_Tools_Tab_BackupRestore'),'5'=>array('Satellites','MT_Tool_satellites')) as $tabId=>$item): $id=(string)$tabId; if ($id === '5' && empty($_SESSION['SATELLITES_ACTIVE'])) continue; ?><li class="nav-item"><button type="button" class="nav-link<?= $tab === $id ? ' active' : ''; ?>" role="tab" id="mt-tab-<?= $id; ?>" data-bs-toggle="tab" data-bs-target="#mt-pane-<?= $id; ?>" data-tab="<?= $id; ?>" aria-controls="mt-pane-<?= $id; ?>" aria-selected="<?= $tab === $id ? 'true' : 'false'; ?>"><?= h(v4_mt_label($item[1],$item[0])); ?></button></li><?php endforeach; ?></ul></div><div class="card-body tab-content">
    <section class="tab-pane fade<?= $tab === '1' ? ' show active' : ''; ?>" id="mt-pane-1" role="tabpanel" aria-labelledby="mt-tab-1"><h3 class="h5"><?= h(v4_mt_label('MT_Tools_Tab_Subheadline_d','Scanning')); ?></h3><div class="row g-2 mb-4"><?php foreach ($scanActions as [$id,$label,$key,$url,$title,$message]): $enabled = get_config_parmeter($key) == 1; $displayLabel = $id === 'rogue' ? $pia_lang['V4_Rogue_DHCP'] : v4_mt_label($label,$id); ?><div class="col-6 col-md-4 col-xl"><button type="button" class="btn btn-outline-<?= $enabled ? 'success' : 'secondary'; ?> w-100 h-100" data-mt-action="<?= h($id); ?>" data-mt-url="<?= h($url); ?>" data-mt-title="<?= h(v4_mt_label($title,$displayLabel)); ?>" data-mt-confirm="<?= h(v4_mt_label($message,$id)); ?>"<?= $id === 'rogue' ? ' data-toggle-state="' . (int) $enabled . '"' : ''; ?>><span class="d-block"><?= h($displayLabel); ?></span><small><?= $enabled ? h($pia_lang['Gen_on'] ?? 'On') : h($pia_lang['Gen_off'] ?? 'Off'); ?></small></button></div><?php endforeach; ?></div>
      <h3 class="h5"><?= h(v4_mt_label('MT_Tools_Tab_Subheadline_g','Import sources')); ?></h3><p class="text-body-secondary"><?= h(v4_mt_label('MT_Tools_Tab_Subheadline_g_Intro','')); ?></p><div class="row g-2 mb-4"><?php foreach ($imports as $code=>[$name,$key]): $enabled = get_config_parmeter($key) == 1; ?><div class="col-6 col-md-4 col-xl-3"><button type="button" class="btn btn-outline-<?= $enabled ? 'success' : 'secondary'; ?> w-100" data-import="<?= h($code); ?>" data-toggle-state="<?= (int) $enabled; ?>"><?= h($name); ?> · <?= $enabled ? h($pia_lang['Gen_on'] ?? 'On') : h($pia_lang['Gen_off'] ?? 'Off'); ?></button></div><?php endforeach; ?></div>
      <h3 class="h5"><?= h(v4_mt_label('MT_Tools_Tab_Subheadline_c','Configuration')); ?></h3>
      <div class="mt-security-list mb-4">
        <?php foreach (array(array('api','MT_Tool_setapikey','MT_Tool_setapikey_text','php/server/files.php?action=SetAPIKey','MT_Tool_setapikey_noti','MT_Tool_setapikey_noti_text'),array('test-notification','MT_Tool_test_notification','MT_Tool_test_notification_text','php/server/devices.php?action=TestNotificationSystem','MT_Tool_test_notification_noti','MT_Tool_test_notification_noti_text')) as $action) v4_mt_setting_action_row($action); ?>
        <div class="mt-security-row">
          <div class="mt-security-control"><label class="visually-hidden" for="txtPiaArpTimer"><?= h(v4_mt_label('MT_Tool_arpscansw','Pause scan')); ?></label><select class="form-select" id="txtPiaArpTimer"><option value="" selected><?= h(v4_mt_label('MT_arpscantimer_empty','Choose duration')); ?></option><?php foreach (array(15=>'15 min',30=>'30 min',60=>'1 h',120=>'2 h',720=>'12 h',1440=>'24 h',999999=>$pia_lang['V4_Very_Long']) as $value=>$label): ?><option value="<?= $value; ?>"><?= h($label); ?></option><?php endforeach; ?></select><button type="button" class="btn btn-warning mt-2" id="save-arp-timer"><?= h(v4_mt_label('MT_Tool_arpscansw','Pause scan')); ?></button></div>
          <p class="mt-security-description text-danger"><?= h(v4_mt_label('MT_Tool_arpscansw_text','')); ?></p>
        </div>
        <?php $otp = pialert_login_state(); $canEnroll = $otp['enabled'] && !$otp['active']; ?>
        <?php if ($otp['active'] && $otp['enabled']): ?>
        <div class="mt-security-row">
          <div class="mt-security-control"><button type="button" class="btn btn-outline-danger" aria-describedby="mt-login-locked" disabled><?= h($pia_lang['MT_Tool_logindisable']); ?></button></div>
          <p class="mt-security-description text-body-secondary" id="mt-login-locked"><?php v4_mt_login_locked_notice(); ?></p>
        </div>
        <?php else: ?>
        <?php if (strtolower((string) ($_SESSION['WebProtection'] ?? '')) === 'true') v4_mt_setting_action_row(array('login-disable','MT_Tool_logindisable','MT_Tool_logindisable_text','php/server/files.php?action=LoginDisable','MT_Tool_logindisable_noti','MT_Tool_logindisable_noti_text'), true); else v4_mt_setting_action_row(array('login-enable','MT_Tool_loginenable','MT_Tool_loginenable_text','php/server/files.php?action=LoginEnable','MT_Tool_loginenable_noti','MT_Tool_loginenable_noti_text')); ?>
        <?php endif; ?>
        <div class="mt-security-row">
          <div class="mt-security-control">
            <?php if ($canEnroll): ?>
            <button type="button" class="btn btn-outline-primary" data-bs-toggle="modal" data-bs-target="#otp-setup"><?= h($pia_lang['OTP_Enable']); ?></button>
            <?php else: ?>
            <button type="button" class="btn btn-outline-<?= $otp['enabled'] ? 'success' : 'secondary'; ?>" disabled><?= h($otp['enabled'] ? $pia_lang['OTP_Active'] : ($otp['active'] ? 'TOTP · ' . $pia_lang['Gen_off'] : $pia_lang['OTP_Enable'])); ?></button>
            <?php endif; ?>
          </div>
          <p class="mt-security-description text-body-secondary"><?= h($pia_lang[!$otp['enabled'] ? 'OTP_RequiresLogin' : ($otp['active'] ? 'OTP_Reset' : 'OTP_Intro')]); ?></p>
        </div>
      </div>
      <h3 class="h5"><?= h($pia_lang['V4_Advanced']); ?></h3><div class="d-flex flex-wrap justify-content-center gap-2"><a class="btn btn-outline-secondary" href="./php/debugging/test_json_calls.php"><?= h($pia_lang['V4_Test_JSON_Calls']); ?></a><a class="btn btn-outline-secondary" href="./php/debugging/test_main_tables_rawcontent.php"><?= h($pia_lang['V4_Raw_Device_Tables']); ?></a><a class="btn btn-outline-secondary" href="./php/debugging/validate_languages.php"><?= h($pia_lang['V4_Compare_Languages']); ?></a></div>
    </section>
    <section class="tab-pane fade<?= $tab === '4' ? ' show active' : ''; ?>" id="mt-pane-4" role="tabpanel" aria-labelledby="mt-tab-4">
      <h3 class="h5"><?= h(v4_mt_label('MT_Tools_Tab_Subheadline_a','Appearance')); ?></h3>
      <p><?= h(v4_mt_label('MT_Tools_Tab_Settings_Intro','')); ?></p>
      <a class="btn btn-primary mb-4" href="<?= h(pialert_v4_route('ui_settings')); ?>"><?= h($pia_lang['NAV_UISettings'] ?? 'Sprache, Farben, Darkmode, Spalten und Header-Widgets einstellen'); ?></a>
      <h3 class="h5"><?= h(v4_mt_label('MT_Tools_Tab_Subheadline_f','Device filters')); ?></h3>
      <div class="row g-3">
      <?php foreach ($filters as $filter): $id=filter_var($filter['id'] ?? null,FILTER_VALIDATE_INT); if ($id === false || $id < 0) continue; ?>
        <div class="col-12"><div class="border rounded p-3 mt-filter" data-filter-id="<?= (int) $id; ?>"><div class="row g-2 align-items-end">
          <?php foreach (array('filtername'=>array('name','Device_del_table_filtername','Device_del_table_filtername_help'),'filterstring'=>array('string','Device_del_table_filterstring','Device_del_table_filterstring_help'),'filtercolumn'=>array('reserve_b','V4_Filter_Search_Area','V4_Filter_Search_Area_Tooltip'),'filterindex'=>array('reserve_a','Device_del_table_filterindex','Device_del_table_filterindex_help'),'filtergroup'=>array('reserve_c','Device_del_table_filtergroup','Device_del_table_filtergroup_help')) as $field=>[$source,$label,$help]): ?>
          <div class="<?= $field === 'filtercolumn' ? 'col-auto text-center' : ($field === 'filterindex' ? 'col-auto ms-3 mt-filter-index' : 'col-md'); ?>">
            <div class="form-label d-flex align-items-center gap-1<?= $field === 'filtercolumn' ? ' justify-content-center' : ''; ?>">
              <?php if ($field === 'filtercolumn'): ?><span><?= h(v4_mt_label($label,$field)); ?></span><?php else: ?><label class="mb-0" for="filter-<?= h($field); ?>-<?= (int) $id; ?>"><?= h(v4_mt_label($label,$field)); ?></label><?php endif; ?>
              <button type="button" class="mt-filter-help btn-outline-primary" data-bs-toggle="tooltip" title="<?= h($pia_lang[$help]); ?>" aria-label="<?= h(v4_mt_label($label,$field) . ': ' . $pia_lang[$help]); ?>"><i class="bi bi-info-circle" aria-hidden="true"></i></button>
            </div>
            <?php if ($field === 'filtercolumn'): ?>
            <input type="hidden" data-field="filtercolumn" value="<?= h($filter['reserve_b'] ?? $filter['filtercolumn'] ?? ''); ?>">
            <button type="button" class="btn btn-outline-primary" id="filter-columns-<?= (int) $id; ?>" data-bs-toggle="modal" data-bs-target="#modal-mt-filter-columns" aria-label="<?= h($pia_lang['V4_Filter_Search_Area'] . ': ' . ($filter['name'] ?? $filter['filtername'] ?? '')); ?>" title="<?= h($pia_lang['V4_Filter_Search_Area']); ?>"><i class="bi bi-pencil" aria-hidden="true"></i></button>
            <?php elseif ($field === 'filterindex'): ?>
            <input class="form-control" type="number" step="1" id="filter-filterindex-<?= (int) $id; ?>" data-field="filterindex" value="<?= h($filter[$source] ?? $filter[$field] ?? 0); ?>">
            <?php else: ?>
            <input class="form-control" id="filter-<?= h($field); ?>-<?= (int) $id; ?>" data-field="<?= h($field); ?>" value="<?= h($filter[$source] ?? $filter[$field] ?? ''); ?>">
            <?php endif; ?>
          </div>
          <?php endforeach; ?>
          <div class="col-auto"><button type="button" class="btn btn-outline-primary save-filter" aria-label="<?= h($pia_lang['Gen_Save'] ?? 'Save'); ?>" title="<?= h($pia_lang['Gen_Save'] ?? 'Save'); ?>"><i class="bi bi-floppy" aria-hidden="true"></i></button></div>
        </div><div class="invalid-feedback mt-2" id="filter-filterindex-<?= (int) $id; ?>-error" role="alert"></div></div></div>
      <?php endforeach; ?>
      </div>
    </section>
    <section class="tab-pane fade<?= $tab === '2' ? ' show active' : ''; ?>" id="mt-pane-2" role="tabpanel" aria-labelledby="mt-tab-2"><h3 class="h5"><?= h(v4_mt_label('MT_Tools_Tab_Subheadline_j','Database tools')); ?></h3><div class="row g-2 mb-4"><?php foreach ($actionGroups['tools'] as $action) v4_mt_button($action); ?></div><h3 class="h5"><?= h(v4_mt_label('MT_Tools_Tab_Subheadline_k','Edit column values')); ?></h3><p><?= h(v4_mt_label('MT_Tools_Tab_Subheadline_k_Intro','')); ?></p><div class="row g-3 align-items-end"><div class="col-md-3"><label class="form-label" for="txtMTTableColumn"><?= h(v4_mt_label('MT_ColumnEdit_a','Column')); ?></label><select class="form-select" id="txtMTTableColumn"><option value=""></option><?php foreach ($columns as $column=>$query): ?><option value="<?= h($column); ?>" data-query="<?= h($query); ?>"><?= h($pia_lang['V4_Column_' . $column] ?? $column); ?></option><?php endforeach; ?></select></div><div class="col-md-3"><label class="form-label" for="txtMTColumnContent"><?= h(v4_mt_label('MT_ColumnEdit_b','Current value')); ?></label><select class="form-select" id="txtMTColumnContent"><option value=""></option></select></div><div class="col-md-3"><label class="form-label" for="txtMTNewColumnContent"><?= h(v4_mt_label('MT_ColumnEdit_c','New value')); ?></label><input class="form-control" id="txtMTNewColumnContent"></div>
      <div class="col-md-3 d-flex flex-wrap gap-2">
        <button type="button" class="btn btn-outline-secondary" id="reset-column" aria-label="<?= h($pia_lang['V4_Reset']); ?>" title="<?= h($pia_lang['V4_Reset']); ?>"><i class="bi bi-arrow-counterclockwise" aria-hidden="true"></i></button>
        <button type="button" class="btn btn-outline-primary" id="update-column" aria-label="<?= h($pia_lang['Gen_Save'] ?? 'Save'); ?>" title="<?= h($pia_lang['Gen_Save'] ?? 'Save'); ?>"><i class="bi bi-floppy" aria-hidden="true"></i></button>
        <button type="button" class="btn btn-outline-danger" id="delete-column" aria-label="<?= h($pia_lang['Gen_Delete'] ?? 'Delete'); ?>" title="<?= h($pia_lang['Gen_Delete'] ?? 'Delete'); ?>"><i class="bi bi-trash" aria-hidden="true"></i></button>
      </div>
    </div></section>
    <section class="tab-pane fade<?= $tab === '3' ? ' show active' : ''; ?>" id="mt-pane-3" role="tabpanel" aria-labelledby="mt-tab-3"><h3 class="h5"><?= h(v4_mt_label('MT_Tools_Tab_Subheadline_j','Backup and restore')); ?></h3><div class="row g-2 mb-4"><?php foreach ($actionGroups['backup'] as $action): if ($action[0] === 'restore-db'): if (!$restoreBackups) continue; ?>
      <div class="col-12 col-lg-6"><div class="border rounded p-3 h-100 d-flex flex-column gap-2"><button type="button" class="btn btn-outline-primary align-self-start" data-mt-action="restore-db" data-mt-url="<?= h($action[3]); ?>" data-mt-title="<?= h(v4_mt_label($action[4], 'DB Restore')); ?>" data-mt-confirm="<?= h(v4_mt_label('V4_Backup_Restore_Confirm','Restore the selected database backup? Make sure no scan is running.')); ?>"><?= h(v4_mt_label($action[1], 'DB Restore')); ?></button><label class="form-label mb-0" for="mt-restore-archive"><?= h(v4_mt_label('V4_Backup_Select','Select database backup')); ?></label><select class="form-select" id="mt-restore-archive" autocomplete="off"><?php foreach ($restoreBackups as $file): ?><option value="<?= h(basename($file)); ?>"><?= h(basename($file)); ?></option><?php endforeach; ?></select><span class="small text-body-secondary"><?= h(v4_mt_label('V4_Backup_Restore_Description','The selected database backup will be restored.')); ?></span></div></div>
    <?php else: v4_mt_button($action); endif; endforeach; ?></div><h3 class="h5"><?= h($pia_lang['V4_Downloads']); ?></h3><div class="d-flex flex-wrap gap-2"><?php if ($latestBackup): ?><a class="btn btn-outline-secondary" href="./download/database.php"><?= h(v4_mt_label('MT_Tool_latestdb_download','Database')); ?></a><?php endif; ?><?php if (is_file(__DIR__ . '/../db/pialertcsv.zip')): ?><a class="btn btn-outline-secondary" href="./download/databasecsv.php"><?= h(v4_mt_label('MT_Tool_CSVExport_download','CSV')); ?></a><?php endif; ?><a class="btn btn-outline-secondary" href="./download/config.php"><?= h(v4_mt_label('MT_Tool_latestconf_download','Config')); ?></a><?php if (is_file(pialert_v4_ui_path()) || is_file(pialert_v4_ui_default_path())): ?><a class="btn btn-outline-secondary" href="./download/uisettings.php"><?= h(v4_mt_label('MT_Tool_uisettings_download','UI settings')); ?></a><?php endif; ?></div></section>
    <?php if (!empty($_SESSION['SATELLITES_ACTIVE'])): ?><section class="tab-pane fade<?= $tab === '5' ? ' show active' : ''; ?>" id="mt-pane-5" role="tabpanel" aria-labelledby="mt-tab-5"><h3 class="h5"><?= h(v4_mt_label('MT_SET_SatCreate_head','Create satellite')); ?></h3><div class="row g-2 align-items-end mb-4"><div class="col-md-5"><label class="form-label" for="txtNewSatelliteName"><?= h(v4_mt_label('MT_SET_SatCreate_FORM_Name','Name')); ?></label><input class="form-control" id="txtNewSatelliteName" maxlength="128" placeholder="<?= h(v4_mt_label('MT_SET_SatCreate_FORM_Name_PH','Name')); ?>"></div><div class="col-md-auto"><button type="button" class="btn btn-primary" id="create-satellite"><?= h($pia_lang['Gen_Save'] ?? 'Save'); ?></button></div><div class="col-md-auto"><a class="btn btn-warning" href="./download/proxymodeconfig.php" target="_blank" rel="noopener noreferrer"><?= h(v4_mt_label('MT_SET_SatExport_BTM','Proxy config')); ?></a></div></div><h3 class="h5"><?= h(v4_mt_label('MT_SET_SatEdit_head','Satellites')); ?></h3>
      <?php foreach ($satellites as $sat):
          $id = (int) $sat['sat_id'];
          $host = json_decode((string) ($sat['sat_host_data'] ?? ''), true);
      ?>
      <article class="card mb-3 mt-satellite" data-sat-id="<?= $id; ?>" data-sat-name="<?= h($sat['sat_name']); ?>">
        <div class="card-body">
          <div class="row g-2 align-items-end">
            <div class="col-md-5">
              <label class="form-label" for="sat-name-<?= $id; ?>"><?= h(v4_mt_label('MT_SET_SatCreate_FORM_Name','Name')); ?></label>
              <input class="form-control mt-sat-name" id="sat-name-<?= $id; ?>" value="<?= h($sat['sat_name']); ?>">
            </div>
            <div class="col-md small text-body-secondary">
              <?= h($pia_lang['V4_Version']); ?>: <?= h($sat['sat_remote_version'] ?? ''); ?>
              <?php if (($host['error_reporting'] ?? false) === true): ?>
                <span class="text-danger fw-bold" title="<?= h($pia_lang['MT_SET_SatEdit_Reporting']); ?>">(<span aria-hidden="true">R</span><span class="visually-hidden"><?= h($pia_lang['MT_SET_SatEdit_Reporting']); ?></span>)</span>
              <?php endif; ?>
              <br><?= h(v4_mt_label('MT_SET_SatEdit_FORM_LastUpd','Last update')); ?>: <?= h($sat['sat_lastupdate'] ?? ''); ?>
            </div>
            <div class="col-md-auto d-flex flex-wrap gap-2">
              <button type="button" class="btn btn-outline-primary" data-bs-toggle="modal" data-bs-target="#modal-mt-satellite" aria-label="<?= h($pia_lang['MT_SET_SatEdit_Setup']); ?>" title="<?= h($pia_lang['MT_SET_SatEdit_Setup']); ?>"><i class="bi bi-info-circle" aria-hidden="true"></i></button>
              <button type="button" class="btn btn-outline-primary mt-sat-action" data-action="save" aria-label="<?= h($pia_lang['Gen_Save']); ?>" title="<?= h($pia_lang['Gen_Save']); ?>"><i class="bi bi-floppy" aria-hidden="true"></i></button>
              <button type="button" class="btn btn-outline-danger mt-sat-action" data-action="delete" aria-label="<?= h($pia_lang['Gen_Delete']); ?>" title="<?= h($pia_lang['Gen_Delete']); ?>"><i class="bi bi-trash" aria-hidden="true"></i></button>
            </div>
          </div>
          <details class="mt-2"><summary><?= h($pia_lang['V4_Scan_Sources']); ?></summary><div class="d-flex flex-wrap gap-2 mt-2"><?php foreach (array('arp'=>'ARP','fritzbox'=>'Fritz!Box','mikrotik'=>'Mikrotik','unifi'=>'UniFi','openwrt'=>'OpenWRT','asuswrt'=>'AsusWRT','pihole_net'=>'Pi-hole','pihole_dhcp'=>'Pi-hole DHCP','pfsense'=>'pfSense','opnsense'=>'OPNsense','adguard'=>'AdGuard') as $field=>$name): ?><span class="badge <?= !empty($sat['sat_conf_scan_' . $field]) ? 'text-bg-success' : 'text-bg-secondary'; ?>"><?= h($name); ?></span><?php endforeach; ?></div></details>
        </div>
      </article>
      <?php endforeach; ?>
    </section>
    <?php endif; ?>
  </div></div>
  <div class="card mb-3"><div class="card-header"><h2 class="card-title mb-0"><?= h(v4_mt_label('MT_ConfEditor_Start','Config Editor')); ?></h2></div><div class="card-body"><button type="button" class="btn btn-danger w-100" data-bs-toggle="modal" data-bs-target="#modal-mt-config"><?= h(v4_mt_label('MT_ConfEditor_Start','Open Config Editor')); ?></button><details class="mt-3"><summary class="text-danger"><?= h(v4_mt_label('MT_ConfEditor_Hint','Help')); ?></summary><dl class="row mt-2 mb-0"><?php foreach (array('Restore','Backup','Save') as $action): ?><dt class="col-sm-3"><?= h(v4_mt_label($action === 'Save' ? 'Gen_Save' : 'MT_ConfEditor_' . $action,$action)); ?></dt><dd class="col-sm-9"><?= h(v4_mt_label('MT_ConfEditor_' . $action . '_info','')); ?></dd><?php endforeach; ?></dl></details></div></div>
</section>
<?php if (!empty($_SESSION['SATELLITES_ACTIVE'])): ?>
<div class="modal fade" id="modal-mt-satellite" tabindex="-1" aria-labelledby="mt-sat-title" aria-hidden="true">
  <div class="modal-dialog modal-lg modal-dialog-centered modal-dialog-scrollable"><div class="modal-content">
    <div class="modal-header">
      <h2 class="modal-title fs-5 text-break" id="mt-sat-title"><?= h($pia_lang['MT_SET_SatEdit_Setup']); ?> · <span id="mt-sat-title-name"></span></h2>
      <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="<?= h($pia_lang['Gen_Close']); ?>"></button>
    </div>
    <div class="modal-body">
      <div id="mt-sat-status" role="status"></div>
      <div id="mt-sat-setup" hidden>
        <?php foreach (['token'=>'MT_SET_SatEdit_FORM_Token', 'password'=>'MT_SET_SatEdit_FORM_Pass'] as $field=>$label): ?>
          <label class="form-label" for="mt-sat-<?= $field; ?>"><?= h($pia_lang[$label]); ?></label>
          <div class="input-group mb-3">
            <textarea id="mt-sat-<?= $field; ?>" rows="<?= $field === 'token' ? 1 : 2; ?>" class="form-control font-monospace" readonly autocomplete="off" spellcheck="false"></textarea>
            <button type="button" class="btn btn-outline-primary" data-copy-target="mt-sat-<?= $field; ?>" aria-label="<?= h($pia_lang['Gen_Copy'] . ' · ' . $pia_lang[$label]); ?>" title="<?= h($pia_lang['Gen_Copy']); ?>"><i class="bi bi-clipboard" aria-hidden="true"></i></button>
          </div>
        <?php endforeach; ?>
        <hr>
        <h3 class="h6"><?= h(v4_mt_label('MT_SET_SatEdit_Modal_head','Installation')); ?></h3>
        <p class="small text-body-secondary"><?= h(v4_mt_label('MT_SET_SatEdit_Modal_info','')); ?></p>
        <div class="form-check form-switch mb-2">
          <input type="checkbox" class="form-check-input" role="switch" id="mt-sat-proxy" autocomplete="off">
          <label class="form-check-label" for="mt-sat-proxy"><?= h($pia_lang['V4_Proxy_Mode']); ?></label>
        </div>
        <label class="form-label" for="mt-sat-url"><?= h($pia_lang['V4_API_URL']); ?></label>
        <input type="url" class="form-control" id="mt-sat-url" autocomplete="off" spellcheck="false" aria-describedby="mt-sat-url-error" required>
        <div class="invalid-feedback" id="mt-sat-url-error"><?= h($pia_lang['EntityActions_InvalidURL']); ?></div>
        <div class="input-group mt-3">
          <textarea id="mt-sat-command" rows="6" class="form-control font-monospace" aria-label="<?= h(v4_mt_label('MT_SET_SatEdit_Modal_head','Installation')); ?>" readonly autocomplete="off" spellcheck="false"></textarea>
          <button type="button" class="btn btn-outline-primary" data-copy-target="mt-sat-command" aria-label="<?= h($pia_lang['Gen_Copy'] . ' · ' . v4_mt_label('MT_SET_SatEdit_Modal_head','Installation')); ?>" title="<?= h($pia_lang['Gen_Copy']); ?>" disabled><i class="bi bi-clipboard" aria-hidden="true"></i></button>
        </div>
        <p class="small text-body-secondary mt-2 mb-0"><i class="bi bi-exclamation-triangle me-1" aria-hidden="true"></i><?= h($pia_lang['MT_SET_SatEdit_History']); ?></p>
      </div>
    </div>
    <div class="modal-footer"><button type="button" class="btn btn-secondary" data-bs-dismiss="modal"><?= h($pia_lang['Gen_Close']); ?></button></div>
  </div></div>
</div>
<?php endif; ?>
<div class="modal fade" id="modal-mt-filter-columns" tabindex="-1" aria-labelledby="mt-filter-columns-title" aria-describedby="mt-filter-columns-help" aria-hidden="true">
  <div class="modal-dialog modal-dialog-centered modal-dialog-scrollable modal-lg"><form class="modal-content" id="mt-filter-columns-form">
    <div class="modal-header"><h2 class="modal-title fs-5" id="mt-filter-columns-title"><?= h($pia_lang['V4_Filter_Search_Area']); ?></h2><button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="<?= h($pia_lang['Gen_Close']); ?>"></button></div>
    <div class="modal-body">
      <p class="fw-semibold" id="mt-filter-columns-name"></p>
      <p class="text-body-secondary" id="mt-filter-columns-help"><?= h($pia_lang['V4_Filter_Search_Area_Help']); ?></p>
      <div class="row g-3">
      <?php foreach ($filterSearchColumns as $index => $label): ?>
        <div class="col-12 col-sm-6"><div class="form-check form-switch"><input class="form-check-input" type="checkbox" role="switch" id="mt-filter-column-<?= (int) $index; ?>" data-search-column="<?= (int) $index; ?>"><label class="form-check-label" for="mt-filter-column-<?= (int) $index; ?>"><?= h($label); ?></label></div></div>
      <?php endforeach; ?>
      </div>
    </div>
    <div class="modal-footer"><button type="button" class="btn btn-secondary me-auto" data-bs-dismiss="modal"><?= h($pia_lang['Gen_Cancel']); ?></button><button type="submit" class="btn btn-primary"><?= h($pia_lang['MT_themeselector_apply']); ?></button></div>
  </form></div>
</div>
<div class="modal fade" id="modal-mt-log" tabindex="-1" aria-labelledby="mt-log-title" aria-hidden="true"><div class="modal-dialog modal-dialog-centered modal-xl"><div class="modal-content"><div class="modal-header"><h2 class="modal-title fs-5" id="mt-log-title"><?= h($pia_lang['V4_Log_Viewer']); ?></h2><button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="<?= h($pia_lang['Gen_Close']); ?>"></button></div><div class="modal-body"><pre id="mt-log-content" class="mt-log mb-0"></pre></div><div class="modal-footer"><button type="button" class="btn btn-secondary" data-bs-dismiss="modal"><?= h($pia_lang['Gen_Close'] ?? 'Close'); ?></button></div></div></div></div>
<div class="modal fade" id="modal-mt-config" tabindex="-1" aria-labelledby="mt-config-title" aria-hidden="true"><div class="modal-dialog modal-dialog-centered modal-xl"><div class="modal-content"><div class="modal-header"><h2 class="modal-title fs-5" id="mt-config-title"><?= h($pia_lang['V4_Config_Editor']); ?></h2><button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="<?= h($pia_lang['Gen_Close']); ?>"></button></div><div class="modal-body">
  <div id="config-login-locked" class="alert alert-warning py-2 mb-2" role="alert" hidden>
    <?php v4_mt_login_locked_notice(); ?>
  </div>
  <div class="input-group mb-2"><input type="search" class="form-control" id="config-search" placeholder="<?= h(v4_mt_label('Device_Searchbox','Search')); ?>"><button type="button" class="btn btn-outline-primary" id="config-search-next"><?= h($pia_lang['V4_Next']); ?></button></div><label class="visually-hidden" for="ConfigFileEditor"><?= h($pia_lang['V4_Config_File']); ?></label><textarea class="form-control mt-config-editor" id="ConfigFileEditor" spellcheck="false" wrap="off"></textarea></div><div class="modal-footer"><button type="button" class="btn btn-outline-danger" id="restore-config"><?= h(v4_mt_label('MT_ConfEditor_Restore','Restore')); ?></button><button type="button" class="btn btn-outline-success" id="backup-config"><?= h(v4_mt_label('MT_ConfEditor_Backup','Backup')); ?></button><button type="button" class="btn btn-danger" id="save-config"><?= h($pia_lang['Gen_Save'] ?? 'Save'); ?></button><button type="button" class="btn btn-secondary" data-bs-dismiss="modal"><?= h($pia_lang['Gen_Close'] ?? 'Close'); ?></button></div></div></div></div>
<?php
$scripts = ['js/maintenance.js'];
if ($canEnroll) {
    require __DIR__ . '/php/otp_modal.php';
    $scripts[] = 'lib/qrcode-terminal-0.12.0/qrcode.min.js';
    $scripts[] = 'js/otp-setup.js';
}
pialert_v4_shell_end($scripts); ?>
