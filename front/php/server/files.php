<?php
//------------------------------------------------------------------------------
//  Pi.Alert
//  Open Source Network Guard / WIFI & LAN intrusion detector
//
//  file.php - Back module. Server side. FileSystem Operations
//------------------------------------------------------------------------------
//  leiweibau  2023+        https://github.com/leiweibau     GNU GPLv3
//------------------------------------------------------------------------------

require_once __DIR__ . "/session.php";
pialert_start_session();
require_once __DIR__ . '/csrf.php';

if ($_SESSION["login"] != 1) {
	header('Location: ../../index.php');
	exit;
}

require 'timezone.php';
require 'db.php';
require_once 'auth.php';
require 'util.php';
require 'journal.php';
require_once __DIR__ . '/config_file.php';
require 'language_switch.php';
require '../language/' . $pia_lang_selected . '.php';

// Action selector
// Set maximum execution time to 15 seconds
ini_set('max_execution_time', '30');

// Open DB
OpenDB();

pialert_dispatch_action([
    'getReportTotals', 'GetLogfiles', 'GetServerTime', 'GetUpdateStatus',
    'GetARPStatus', 'GetAutoBackupStatus', 'GetConfigFile'
], [
    'RestoreDBfromArchive', 'PurgeDBBackups', 'EnableDarkmode',
    'EnableOnlineHistoryGraph', 'SetAPIKey', 'LoginEnable', 'LoginDisable',
    'deleteAllNotifications', 'deleteAllNotificationsArchive', 'setTheme',
    'setLanguage', 'setArpTimer', 'setDeviceListCol', 'setListHeaderConfig',
    'RestoreConfigFile', 'BackupConfigFile', 'BackupDBtoArchive',
    'BackupDBtoCSV', 'SaveConfigFile', 'setFavIconURL', 'setPiholeURL',
    'ToggleImport', 'ToggleExtLogging', 'ToggleRogueDHCP', 'BlockDeviceMAC',
    'DeleteBlockDeviceMAC', 'BlockDeviceIP', 'DeleteBlockDeviceIP'
]);
// Action functions
if (isset($GLOBALS["pialert_request"]['action']) && !empty($GLOBALS["pialert_request"]['action'])) {
	$action = $GLOBALS["pialert_request"]['action'];
	switch ($action) {
	case 'RestoreDBfromArchive':RestoreDBfromArchive();
		break;
	case 'PurgeDBBackups':PurgeDBBackups();
		break;
	case 'EnableDarkmode':EnableDarkmode();
		break;
	case 'EnableOnlineHistoryGraph':EnableOnlineHistoryGraph();
		break;
	case 'SetAPIKey':SetAPIKey();
		break;
	case 'LoginEnable':LoginEnable();
		break;
	case 'LoginDisable':LoginDisable();
		break;
	case 'deleteAllNotifications':deleteAllNotifications();
		break;
	case 'deleteAllNotificationsArchive':deleteAllNotificationsArchive();
		break;
	case 'setTheme':setTheme();
		break;
	case 'setLanguage':setLanguage();
		break;
	case 'setArpTimer':setArpTimer();
		break;
	case 'setDeviceListCol':setDeviceListCol();
		break;
	case 'setListHeaderConfig':setListHeaderConfig();
		break;
	case 'RestoreConfigFile':RestoreConfigFile();
		break;
	case 'BackupConfigFile':BackupConfigFile();
		break;
	case 'BackupDBtoArchive':BackupDBtoArchive();
		break;
	case 'BackupDBtoCSV':BackupDBtoCSV();
		break;
	case 'SaveConfigFile':SaveConfigFile();
		break;
	case 'getReportTotals':getReportTotals();
		break;
	case 'setFavIconURL':setFavIconURL();
		break;
	case 'setPiholeURL':setPiholeURL();
		break;
	case 'GetLogfiles':GetLogfiles();
		break;
	case 'GetServerTime':GetServerTime();
		break;
	case 'GetUpdateStatus':GetUpdateStatus();
		break;
	case 'GetARPStatus':GetARPStatus();
		break;
	case 'GetAutoBackupStatus':GetAutoBackupStatus();
		break;
	case 'ToggleImport':ToggleImport();
		break;
	case 'ToggleExtLogging':ToggleExtLogging();
		break;
	case 'ToggleRogueDHCP':ToggleRogueDHCP();
		break;
	case 'BlockDeviceMAC':BlockDeviceMAC();
		break;
	case 'DeleteBlockDeviceMAC':DeleteBlockDeviceMAC();
		break;
	case 'BlockDeviceIP':BlockDeviceIP();
		break;
	case 'DeleteBlockDeviceIP':DeleteBlockDeviceIP();
		break;
	case 'GetConfigFile':GetConfigFile();
		break;
	default:logServerConsole('Action: ' . $action);
		break;
	}
}

function GetConfigFile() {
    $configFile = __DIR__ . '/../../../config/pialert.conf';

    if (!file_exists($configFile) || !is_readable($configFile)) {
        http_response_code(500);
        echo 'ERROR: Config file not accessible';
        exit;
    }

    try {
        $content = pialert_mask_config_for_editor($configFile);
    } catch (Throwable $exception) {
        http_response_code(500);
        echo 'ERROR: Unable to read config file';
        exit;
    }

    header('Content-Type: text/plain; charset=utf-8');
    echo $content;
    exit;
}

function DeleteBlockDeviceIP() {
	global $pia_lang;
    $configfile = '../../../config/pialert.conf';

    if (!isset($GLOBALS["pialert_request"]['ip'])) {
        echo $pia_lang['BE_Dev_Ignore_a'];
        return;
    }

    $removeIP = trim($GLOBALS["pialert_request"]['ip']);

    if ($removeIP === '') {
        echo $pia_lang['BE_Dev_Ignore_b'];
        return;
    }

    if (!file_exists($configfile) || !is_readable($configfile)) {
        echo $pia_lang['BE_Dev_Ignore_c'];
        return;
    }

    $configContent = file_get_contents($configfile);

    if (!preg_match('/^(\s*IP_IGNORE_LIST)(\s*=\s*)\[(.*?)\]\s*$/m', $configContent, $matches)) {
        echo $pia_lang['BE_Dev_Ignore_d'];
        return;
    }

    $ipListRaw = $matches[3];
    $ipArray = array_filter(array_map(function($item) {
        return trim(str_replace("'", '', $item));
    }, explode(',', $ipListRaw)));

    $updatedArray = array_filter($ipArray, function($ip) use ($removeIP) {
        return $ip !== $removeIP;
    });

    $newListLine = $matches[1] . $matches[2] .
        (empty($updatedArray) ? '[]' : "['" . implode("','", $updatedArray) . "']");

    $newConfigContent = preg_replace(
        '/^\s*IP_IGNORE_LIST\s*=\s*\[.*?\]\s*$/m',
        $newListLine,
        $configContent
    );

    if (!is_writable($configfile)) {
        echo $pia_lang['BE_Dev_Ignore_e'];
        return;
    }

    validate_and_replace_pialert_config($configfile, $newConfigContent);
    echo $pia_lang['BE_Dev_Ignore_f'];
	// Logging
	pialert_logging('a_000', $_SERVER['REMOTE_ADDR'], 'LogStr_9999', '1', $removeIP.' '.$pia_lang['BE_Files_Ignore_a']);
	echo "<meta http-equiv='refresh' content='2; URL=./maintenance.php'>";
}

function BlockDeviceIP() {
	global $pia_lang;
    $configfile = '../../../config/pialert.conf';

    if (!isset($GLOBALS["pialert_request"]['ip'])) {
        echo $pia_lang['BE_Dev_Ignore_a'] ;
        return;
    }

    $newIP = trim($GLOBALS["pialert_request"]['ip']);

    if ($newIP === '') {
        echo $pia_lang['BE_Dev_Ignore_b'];
        return;
    }

    if (!file_exists($configfile) || !is_readable($configfile)) {
        echo $pia_lang['BE_Dev_Ignore_c'];
        return;
    }

    $configContent = file_get_contents($configfile);

    if (!preg_match('/^(\s*IP_IGNORE_LIST)(\s*=\s*)\[(.*?)\]\s*$/m', $configContent, $matches)) {
        echo $pia_lang['BE_Dev_Ignore_d'];
        return;
    }

    $ipListRaw = $matches[3];
    $ipArray = array_filter(array_map(function($item) {
        return trim(str_replace("'", '', $item));
    }, explode(',', $ipListRaw)));

    if (!in_array($newIP, $ipArray)) {
        $ipArray[] = $newIP;
    }

    $newListLine = $matches[1] . $matches[2] . "['" . implode("','", $ipArray) . "']";

    $newConfigContent = preg_replace(
        '/^\s*IP_IGNORE_LIST\s*=\s*\[.*?\]\s*$/m',
        $newListLine,
        $configContent
    );

    if (!is_writable($configfile)) {
        echo $pia_lang['BE_Dev_Ignore_e'];
        return;
    }

    validate_and_replace_pialert_config($configfile, $newConfigContent);
    echo $pia_lang['BE_Dev_Ignore_g'];
	// Logging
	pialert_logging('a_000', $_SERVER['REMOTE_ADDR'], 'LogStr_9999', '1', $newIP.' '.$pia_lang['BE_Files_Ignore_b']);
}

function DeleteBlockDeviceMAC() {
	global $pia_lang;
    $configfile = '../../../config/pialert.conf';

    if (!isset($GLOBALS["pialert_request"]['mac'])) {
        echo $pia_lang['BE_Dev_Ignore_h'];
        return;
    }

    $removeMac = strtolower(trim($GLOBALS["pialert_request"]['mac']));

    if (!file_exists($configfile) || !is_readable($configfile)) {
        echo $pia_lang['BE_Dev_Ignore_c'];
        return;
    }

    $configContent = file_get_contents($configfile);

    // Zeile mit MAC_IGNORE_LIST extrahieren
    if (!preg_match('/^(\s*MAC_IGNORE_LIST)(\s*=\s*)\[(.*?)\]\s*$/m', $configContent, $matches)) {
        echo $pia_lang['BE_Dev_Ignore_i'];
        return;
    }

    $macListRaw = $matches[3]; // Inhalt zwischen den Klammern

    // Liste bereinigen und als Array aufbereiten
    $macArray = array_filter(array_map(function($item) {
        return strtolower(trim(str_replace("'", '', $item)));
    }, explode(',', $macListRaw)));

    // MAC entfernen, wenn vorhanden
    $updatedArray = array_filter($macArray, function($mac) use ($removeMac) {
        return $mac !== $removeMac;
    });

    // Neue Zeile erzeugen
    $newListLine = $matches[1] . $matches[2] .
        (empty($updatedArray) ? '[]' : "['" . implode("','", $updatedArray) . "']");

    // Alte Zeile ersetzen
    $newConfigContent = preg_replace(
        '/^\s*MAC_IGNORE_LIST\s*=\s*\[.*?\]\s*$/m',
        $newListLine,
        $configContent
    );

    // Datei schreiben
    if (!is_writable($configfile)) {
        echo $pia_lang['BE_Dev_Ignore_e'];
        return;
    }

    validate_and_replace_pialert_config($configfile, $newConfigContent);
    echo $pia_lang['BE_Dev_Ignore_j'];

	// Logging
	pialert_logging('a_000', $_SERVER['REMOTE_ADDR'], 'LogStr_9999', '1', $removeMac.' '.$pia_lang['BE_Files_Ignore_a']);
	echo "<meta http-equiv='refresh' content='2; URL=./maintenance.php'>";
}

function BlockDeviceMAC() {
	global $pia_lang;
	$configfile = '../../../config/pialert.conf';

    if (!isset($GLOBALS["pialert_request"]['mac'])) {
        echo $pia_lang['BE_Dev_Ignore_h'];
        return;
    }

    $newMac = strtolower(trim($GLOBALS["pialert_request"]['mac']));

    if (!file_exists($configfile) || !is_readable($configfile)) {
        echo $pia_lang['BE_Dev_Ignore_c'];
        return;
    }

    $configContent = file_get_contents($configfile);

    // Original-Zeile parsen: Key, Gleichheitszeichen mit Leerzeichen, Inhalt
    if (!preg_match('/^(\s*MAC_IGNORE_LIST)(\s*=\s*)\[(.*?)\]\s*$/m', $configContent, $matches)) {
        echo $pia_lang['BE_Dev_Ignore_i'];
        return;
    }

    $macListRaw = $matches[3]; // Inhalt zwischen den Klammern

    // In Array umwandeln
    $macArray = array_filter(array_map(function($item) {
        return strtolower(trim(str_replace("'", '', $item)));
    }, explode(',', $macListRaw)));

    // Neuen MAC hinzufügen, falls nicht vorhanden
    if (!in_array($newMac, $macArray)) {
        $macArray[] = $newMac;
    }

    // Neue MAC_IGNORE_LIST-Zeile im ursprünglichen Format bauen
    $newListLine = $matches[1] . $matches[2] . "['" . implode("','", $macArray) . "']";

    // Ersetzen der alten Zeile im Dateitext
    $newConfigContent = preg_replace(
        '/^\s*MAC_IGNORE_LIST\s*=\s*\[.*?\]\s*$/m',
        $newListLine,
        $configContent
    );

    // Schreiben in Datei
    if (!is_writable($configfile)) {
        echo $pia_lang['BE_Dev_Ignore_e'];
        return;
    }

    validate_and_replace_pialert_config($configfile, $newConfigContent);
    echo $pia_lang['BE_Dev_Ignore_k'];

	// Logging
	pialert_logging('a_000', $_SERVER['REMOTE_ADDR'], 'LogStr_9999', '1', $newMac.' '.$pia_lang['BE_Files_Ignore_b']);
}

function GetAutoBackupStatus() {
	global $pia_lang;
	if (file_exists("../../../back/.backup")) {$result = array($pia_lang['BE_Files_autobkp_pending']);} else {$result = array($pia_lang['BE_Files_autobkp_pause']);}
	//Count db backups
	$backupdir = "../../../db";
	$backupfiles = glob($backupdir . "/pialertdb_20*.zip");
	$result[] = count($backupfiles);
	//Calc Backup size
	$backupfile_size = 0;
	foreach ($backupfiles as $file) {
		$backupfile_size = $backupfile_size + filesize($file);
	}
	//Count config backups
	$backupdir = "../../../config";
	$backupfiles = glob($backupdir . "/pialert-20*.bak");
	$result[] = count($backupfiles);

	$result[] = number_format(($backupfile_size / 1000000), 2, ",", ".") . ' MB';
	echo json_encode($result);
}

function GetARPStatus() {
	global $pia_lang;
	if (file_exists("../../../back/.scanning")) {$result = array('');} else {$result = array($pia_lang['MT_arpscancout_norun']);}
	echo json_encode($result);
}

function GetUpdateStatus() {
	$updatenotification = '../../auto_Update.info';
	if (file_exists($updatenotification)) {
		$answer[0] = "i";
		echo (json_encode($answer));
	} else {
		$answer[0] = "";
		echo (json_encode($answer));
	}
}

function GetServerTime() {
	echo date("Y,n,j,G,i,s");
}

// Read logfiles --------------------------------------------------------------
function GetLogfiles() {
	global $pia_lang;

	$logDirectory = dirname(__DIR__, 3) . '/log';
	$logfiles = array(
		$logDirectory . '/pialert.1.log',
		$logDirectory . '/pialert.IP.log',
		$logDirectory . '/pialert.vendors.log',
		$logDirectory . '/pialert.cleanup.log',
		$logDirectory . '/pialert.webservices.log',
		$logDirectory . '/pialert.speedtest.log',
		$logDirectory . '/pialert.nmap.log'
	);
	$logmessages = array(
		$pia_lang['MT_Tools_Logviewer_Scan_empty'],
		$pia_lang['MT_Tools_Logviewer_IPLog_empty'],
		'',
		$pia_lang['MT_Tools_Logviewer_Cleanup_empty'],
		$pia_lang['MT_Tools_Logviewer_WebServices_empty'],
		'',
		$pia_lang['MT_Tools_Logviewer_Nmap_empty']
	);

	$logs = array();
	foreach ($logfiles as $index => $logfile) {
		$file = file_get_contents($logfile, true);
		$logs[] = $file === false || $file === '' ? $logmessages[$index] : $file;
	}

	header('Content-Type: application/json; charset=UTF-8');
	echo json_encode($logs);
}



//  Save Config
function pialert_login_protected_response(): void {
    global $pia_lang;
    http_response_code(403);
    header('Content-Type: text/plain; charset=utf-8');
    header('X-PiAlert-Error: totp-login-protected');
    echo $pia_lang['OTP_LoginLocked'];
}

function SaveConfigFile() {
    global $pia_lang;
    global $db;

    $configfile = __DIR__ . '/../../../config/pialert.conf';
    $laststate = __DIR__ . '/../../../config/pialert-prev.bak';
    $content = isset($GLOBALS['pialert_request']['configfile'])
        ? $GLOBALS['pialert_request']['configfile'] : null;

    if (!is_string($content) || strlen($content) > PIALERT_CONFIG_MAX_BYTES) {
        http_response_code(400);
        pialert_logging('a_000', $_SERVER['REMOTE_ADDR'], 'LogStr_9998', '1', '');
        echo isset($pia_lang['BE_Dev_ConfEditor_Invalid'])
            ? $pia_lang['BE_Dev_ConfEditor_Invalid'] : 'Invalid configuration';
        return;
    }

    $lockHandle = null;
    try {
        $lockHandle = pialert_acquire_config_lock($configfile);
        pialert_create_verified_config_backup($configfile, $laststate);
    } catch (Throwable $exception) {
        pialert_release_config_lock($lockHandle);
        http_response_code(500);
        pialert_logging('a_000', $_SERVER['REMOTE_ADDR'], 'LogStr_9998', '1', '');
        echo $pia_lang['BE_Dev_ConfEditor_CopError'];
        return;
    }

    try {
        $prepared = pialert_prepare_editor_candidate(
            $content, $laststate, $configfile);
        validate_and_replace_pialert_config(
            $configfile, $prepared['content'], false, $lockHandle);

        if (!empty($prepared['metadata']['password_changed'])) {
            pialert_revoke_all_remember_tokens($db);
        }
    } catch (PiAlertLoginProtectedByTotp $exception) {
        pialert_logging('a_000', $_SERVER['REMOTE_ADDR'], 'LogStr_9998', '1', '');
        pialert_login_protected_response();
        return;
    } catch (InvalidArgumentException $exception) {
        http_response_code(400);
        pialert_logging('a_000', $_SERVER['REMOTE_ADDR'], 'LogStr_9998', '1', '');
        echo isset($pia_lang['BE_Dev_ConfEditor_Invalid'])
            ? $pia_lang['BE_Dev_ConfEditor_Invalid'] : 'Invalid configuration';
        return;
    } catch (Throwable $exception) {
        http_response_code(500);
        pialert_logging('a_000', $_SERVER['REMOTE_ADDR'], 'LogStr_9998', '1', '');
        echo isset($pia_lang['BE_Dev_ConfEditor_SaveError'])
            ? $pia_lang['BE_Dev_ConfEditor_SaveError'] : 'Unable to save configuration';
        return;
    } finally {
        pialert_release_config_lock($lockHandle);
    }

    echo $pia_lang['BE_Dev_ConfEditor_CopOkay'];
    pialert_logging('a_000', $_SERVER['REMOTE_ADDR'], 'LogStr_9999', '1', '');
    echo "<meta http-equiv='refresh' content='2; URL=./index.php'>";
}

// Create a manual ZIP from two SQLite snapshots, including committed WAL data.
function BackupDBtoArchive() {
	global $pia_lang;
	$directory = __DIR__ . '/../../../db';
	$lock = @fopen($directory . '/temp/restore.lock', 'c');
	if (!$lock || !flock($lock, LOCK_EX | LOCK_NB)) {
		if ($lock) fclose($lock);
		http_response_code(409);
		echo $pia_lang['BE_Dev_Backup_CopError'];
		return;
	}

	$stage = null;
	$errorKey = 'BE_Dev_Backup_CopError';
	try {
		// The scheduled backup also uses db/temp. Never reuse its files.
		$path = $directory . '/temp/backup-' . bin2hex(random_bytes(8));
		if (!mkdir($path, 0700)) throw new RuntimeException('Cannot create backup directory');
		$stage = $path;
		$archive = 'pialertdb_' . date('Ymd_His') . '.zip';
		foreach (array('pialert.db', 'pialert_tools.db') as $name) {
			$errorKey = 'BE_Dev_Backup_CopError';
			// A fixed relative destination also works when the installation path contains spaces.
			$command = 'cd ' . escapeshellarg($stage) . ' && /usr/bin/sqlite3 -readonly -bail -cmd ".timeout 5000" '
				. escapeshellarg($directory . '/' . $name) . ' ' . escapeshellarg('.backup ' . $name);
			$output = array();
			exec($command, $output, $status);
			if ($status !== 0 || !is_file($stage . '/' . $name) || !filesize($stage . '/' . $name)) {
				throw new RuntimeException('SQLite backup failed for ' . $name);
			}

			$errorKey = 'BE_Dev_Backup_IntegrityError';
			$copy = new SQLite3($stage . '/' . $name, SQLITE3_OPEN_READONLY);
			try {
				if ($copy->querySingle('PRAGMA quick_check') !== 'ok') {
					throw new RuntimeException('SQLite quick check failed for ' . $name);
				}
			} finally {
				$copy->close();
			}
		}

		$errorKey = 'BE_Dev_Backup_Failed';
		$zip = $stage . '/' . $archive;
		exec('cd ' . escapeshellarg($stage) . ' && /usr/bin/zip -q ' . escapeshellarg($archive)
			. ' pialert.db pialert_tools.db', $output, $status);
		// Publish only a complete ZIP, without replacing an archive from the same second.
		if ($status !== 0 || !is_file($zip) || !filesize($zip) || !@link($zip, $directory . '/' . $archive)) {
			throw new RuntimeException('Cannot publish database archive');
		}
	} catch (Throwable $error) {
		error_log('Pi.Alert database backup failed: ' . $error->getMessage());
		http_response_code(500);
		echo $pia_lang[$errorKey];
		return;
	} finally {
		if ($stage !== null) {
			foreach (glob($stage . '/*') as $file) @unlink($file);
			@rmdir($stage);
		}
		flock($lock, LOCK_UN);
		fclose($lock);
	}

	echo $pia_lang['BE_Dev_Backup_okay'] . ': (' . $archive . ')';
	echo "<meta http-equiv='refresh' content='2; URL=./maintenance.php?tab=3'>";
	pialert_logging('a_010', $_SERVER['REMOTE_ADDR'], 'LogStr_0011', '', '');
}

//  Backup DB to CSV
function BackupDBtoCSV() {
    global $pia_lang;
    $databasePath = realpath(__DIR__ . '/../../../db');
    $output = array(); $status = 1;
    exec('/usr/bin/python3 ' . escapeshellarg(__DIR__ . '/../../../install/export_device_csv.py')
        . ' ' . escapeshellarg($databasePath . '/pialert.db')
        . ' ' . escapeshellarg($databasePath . '/pialertcsv.zip') . ' 2>&1', $output, $status);
    if ($status !== 0) {
        error_log('Pi.Alert CSV export failed');
        http_response_code(500);
        echo $pia_lang['BE_Dev_BackupCSV_FailedExport'];
        return;
    }
    echo $pia_lang['BE_Dev_BackupCSV_okay'];
    pialert_logging('a_010', $_SERVER['REMOTE_ADDR'], 'LogStr_0036', '',
        'All MAC entries (all scan sources, including archived), logical_devices.csv, services, ICMP hosts');
}

// Restore the database archive selected on the maintenance page.
function RestoreDBfromArchive() {
	global $pia_lang, $db, $db_tools;

	$databasePath = realpath(__DIR__ . '/../../../db');
	$archiveName = $GLOBALS['pialert_request']['archive'] ?? null;
	if (!$databasePath || !is_string($archiveName) || preg_match('/^pialertdb_[0-9]{8}_[0-9]{6}\.zip$/D', $archiveName) !== 1) {
		http_response_code(400);
		echo $pia_lang['BE_Dev_Restore_Failed'];
		return;
	}
	$archive = $databasePath . '/' . $archiveName;
	if (!is_file($archive) || is_link($archive) || !is_readable($archive)) {
		http_response_code(404);
		echo $pia_lang['BE_Dev_Restore_Failed'];
		return;
	}

	$lock = @fopen($databasePath . '/temp/restore.lock', 'c');
	if (!$lock || !flock($lock, LOCK_EX | LOCK_NB)) {
		if ($lock) fclose($lock);
		http_response_code(409);
		echo $pia_lang['BE_Dev_Restore_Failed'];
		return;
	}

	$stage = null;
	$swapped = array();
	$names = array('pialert.db', 'pialert_tools.db');
	$validate = static function (string $path): void {
		if (!is_file($path) || is_link($path)) throw new RuntimeException('Missing or invalid database file');
		$connection = new SQLite3($path, SQLITE3_OPEN_READONLY);
		try {
			if ($connection->querySingle('PRAGMA integrity_check') !== 'ok') {
				throw new RuntimeException('SQLite integrity check failed');
			}
		} finally {
			$connection->close();
		}
	};

	try {
		$members = array();
		$status = 0;
		exec('/usr/bin/unzip -Z1 ' . escapeshellarg($archive), $members, $status);
		sort($members);
		if ($status !== 0 || $members !== $names) throw new RuntimeException('Invalid database archive');

		$stage = $databasePath . '/temp/restore-' . bin2hex(random_bytes(8));
		if (!mkdir($stage, 0700)) throw new RuntimeException('Cannot create restore staging directory');
		$output = array();
		exec('/usr/bin/unzip -qq -o ' . escapeshellarg($archive) . ' -d ' . escapeshellarg($stage), $output, $status);
		if ($status !== 0) throw new RuntimeException('Cannot extract database archive');

		$modes = array();
		foreach ($names as $name) {
			$validate($stage . '/' . $name);
			$current = $databasePath . '/' . $name;
			if (!is_file($current) || is_link($current)) throw new RuntimeException('Current database file missing');
			$modes[$name] = (fileperms($current) & 0777) | 0220;
			if (!chmod($stage . '/' . $name, $modes[$name])) throw new RuntimeException('Cannot set database permissions');
		}

        // Migrate the verified staging copy, before touching current databases.
        // Existing identities/timestamps are preserved, old backups gain NULL refs.
        $migrationOutput = array();
        exec('/usr/bin/python3 ' . escapeshellarg(__DIR__ . '/../../../install/migrate_logical_devices.py')
            . ' ' . escapeshellarg($stage . '/pialert.db') . ' 2>&1', $migrationOutput, $status);
        if ($status !== 0) throw new RuntimeException('Logical device migration failed');
        $validate($stage . '/pialert.db');

		// files.php opens the main database before dispatching actions. Release it
		// before checkpointing and replacing the files.
		if (isset($db) && $db instanceof SQLite3) { $db->close(); $db = null; }
		if (isset($db_tools) && $db_tools instanceof SQLite3) { $db_tools->close(); $db_tools = null; }
		foreach ($names as $name) {
			$current = $databasePath . '/' . $name;
			$connection = new SQLite3($current, SQLITE3_OPEN_READWRITE);
			try {
				$checkpoint = $connection->querySingle('PRAGMA wal_checkpoint(TRUNCATE)', true);
				if (!is_array($checkpoint) || (int) ($checkpoint['busy'] ?? 1) !== 0) {
					throw new RuntimeException('Database is busy');
				}
			} finally {
				$connection->close();
			}
			clearstatcache(true, $current . '-wal');
			if (is_file($current . '-wal') && filesize($current . '-wal') > 0) {
				throw new RuntimeException('Database has pending WAL data');
			}
		}

		$previous = $stage . '/previous';
		if (!mkdir($previous, 0700)) throw new RuntimeException('Cannot stage previous databases');
		foreach ($names as $name) {
			if (!copy($databasePath . '/' . $name, $previous . '/' . $name)) {
				throw new RuntimeException('Cannot save previous database');
			}
			chmod($previous . '/' . $name, $modes[$name]);
		}
		foreach ($names as $name) {
			if (!rename($stage . '/' . $name, $databasePath . '/' . $name)) {
				throw new RuntimeException('Cannot replace database');
			}
			$swapped[] = $name;
		}
		foreach ($names as $name) {
			$current = $databasePath . '/' . $name;
			$validate($current);
			if ((fileperms($current) & 0020) === 0) throw new RuntimeException('Database is not group writable');
			foreach (array('-wal', '-shm') as $suffix) {
				if (is_file($current . $suffix)) @chmod($current . $suffix, 0664);
			}
		}
		echo $pia_lang['BE_Dev_Restore_okay'] . ': ' . htmlspecialchars($archiveName, ENT_QUOTES, 'UTF-8');
		echo "<meta http-equiv='refresh' content='2; URL=./maintenance.php?tab=3'>";
	} catch (Throwable $error) {
		if ($stage !== null) {
			foreach ($swapped as $name) {
				$previousFile = $stage . '/previous/' . $name;
				if (is_file($previousFile)) @rename($previousFile, $databasePath . '/' . $name);
			}
		}
		error_log('Pi.Alert database restore failed: ' . $error->getMessage());
		http_response_code(500);
		echo $pia_lang['BE_Dev_Restore_Failed'];
	} finally {
		if ($stage !== null && is_dir($stage)) {
			$files = new RecursiveIteratorIterator(
				new RecursiveDirectoryIterator($stage, FilesystemIterator::SKIP_DOTS),
				RecursiveIteratorIterator::CHILD_FIRST
			);
			foreach ($files as $file) {
				if ($file->isDir() && !$file->isLink()) @rmdir($file->getPathname());
				else @unlink($file->getPathname());
			}
			@rmdir($stage);
		}
		flock($lock, LOCK_UN);
		fclose($lock);
	}
}

//  Enable Login
function LoginEnable() {
	global $pia_lang;
	global $db;

	pialert_revoke_all_remember_tokens($db);
	$sessionCookieName = session_name();
	$_SESSION = array();
	session_destroy();
	pialert_delete_auth_cookie($sessionCookieName);
	exec("../../../back/pialert-cli set_login", $output);
	pialert_logging("a_005", $_SERVER["REMOTE_ADDR"], "LogStr_0050", "", "");
	echo $pia_lang["BE_Dev_Login_enabled"];
	echo "<meta http-equiv='refresh' content='1; ./index.php'>";
}

//  Disable Login
function LoginDisable() {
	global $pia_lang;
	global $db;
	$lock = pialert_acquire_config_lock(__DIR__ . '/../../../config/pialert.conf');
	try {
		if (pialert_otp_status()['active']) {
			pialert_login_protected_response();
			return;
		}
		exec("../../../back/pialert-cli unset_login", $output);
	} finally {
		pialert_release_config_lock($lock);
	}

	pialert_logging("a_005", $_SERVER["REMOTE_ADDR"], "LogStr_0051", "", "");
	pialert_revoke_all_remember_tokens($db);
	$sessionCookieName = session_name();
	$_SESSION = array();
	session_destroy();
	pialert_delete_auth_cookie($sessionCookieName);
	echo $pia_lang["BE_Dev_Login_disabled"];
	echo "<meta http-equiv='refresh' content='1; ./index.php'>";
}

//  Set Device List Columns
function setDeviceListCol() {
	global $pia_lang;

	$param_map = [
	    'connectiontype' => 'Set_ConnectionType',
	    'favorite'       => 'Set_Favorites',
	    'group'          => 'Set_Group',
	    'owner'          => 'Set_Owner',
	    'type'           => 'Set_Type',
	    'firstsess'      => 'Set_First_Session',
	    'lastsess'       => 'Set_Last_Session',
	    'lastip'         => 'Set_LastIP',
	    'mactype'        => 'Set_MACType',
	    'macaddress'     => 'Set_MACAddress',
	    'macvendor'      => 'Set_MACVendor',
	    'location'       => 'Set_Location',
	    'wakeonlan'      => 'Set_WakeOnLAN'
	];

	foreach ($param_map as $request_key => $var_name) {
	    if (!isset($GLOBALS["pialert_request"][$request_key]) || !in_array($GLOBALS["pialert_request"][$request_key], ['0', '1'], true)) {
	        exit("Error. Wrong variable value for $request_key!");
	    }
	    $$var_name = $GLOBALS["pialert_request"][$request_key]; // dynamische Variable
	}

	$config_array = array('ConnectionType' => $Set_ConnectionType, 'Favorites' => $Set_Favorites, 'Group' => $Set_Group, 'Owner' => $Set_Owner, 'Type' => $Set_Type, 'FirstSession' => $Set_First_Session, 'LastSession' => $Set_Last_Session, 'LastIP' => $Set_LastIP, 'MACType' => $Set_MACType, 'MACAddress' => $Set_MACAddress, 'MACVendor' => $Set_MACVendor, 'Location' => $Set_Location, 'WakeOnLAN' => $Set_WakeOnLAN);
	if (!defined('PIALERT_V4_FRONT_ROOT')) define('PIALERT_V4_FRONT_ROOT', dirname(__DIR__, 2));
	require_once __DIR__ . '/../ui-settings.php';
	try {
		$columns = pialert_v4_ui_read()['devices']['columns'];
		foreach ($config_array as $name => $visible) if (array_key_exists($name, $columns)) $columns[$name] = (string) $visible === '1';
		pialert_v4_ui_update('devices.columns', $columns);
	} catch (Throwable $error) {
		error_log('Pi.Alert device columns: ' . $error->getMessage());
		throw $error;
	}
	echo $pia_lang['BE_Dev_DevListCol_noti_text'];
	echo "<meta http-equiv='refresh' content='2; URL=./maintenance.php?tab=4'>";
	// Logging
	pialert_logging('a_005', $_SERVER['REMOTE_ADDR'], 'LogStr_0052', '', '');
}

//  Set Device List Columns
function setListHeaderConfig() {
	global $pia_lang;

	$valid_keys = [
	    'devices' => ['hc_devall' => 'all', 'hc_devcon' => 'con', 'hc_devfav' => 'fav', 'hc_devdnw' => 'dnw', 'hc_devarc' => 'arc', 'hc_devnew' => 'new'],
	    'icmp' =>    ['hc_icmpall' => 'all', 'hc_icmpcon' => 'con', 'hc_icmpfav' => 'fav', 'hc_icmpdnw' => 'dnw', 'hc_icmparc' => 'arc'],
	    'presence' => ['hc_presall' => 'all', 'hc_prescon' => 'con', 'hc_presfav' => 'fav', 'hc_presdnw' => 'dnw', 'hc_presarc' => 'arc', 'hc_presnew' => 'new']
	];

	$list = [];
	foreach ($valid_keys as $category => $keys) {
	    foreach ($keys as $request_key => $subkey) {
	        if (!isset($GLOBALS["pialert_request"][$request_key]) || !in_array($GLOBALS["pialert_request"][$request_key], ['0', '1'], true)) {
	            exit("Error. Wrong variable value for $request_key!");
	        }
	        $list[$category][$subkey] = (int) $GLOBALS["pialert_request"][$request_key];
	    }
	}

	if (!defined('PIALERT_V4_FRONT_ROOT')) define('PIALERT_V4_FRONT_ROOT', dirname(__DIR__, 2));
	require_once __DIR__ . '/../ui-settings.php';
	try {
		$widgets = pialert_v4_ui_read()['appearance']['header_widgets'];
		foreach ($list as $group => $members) foreach ($members as $name => $visible) $widgets[$group][$name] = $visible === 1;
		pialert_v4_ui_update('appearance.header_widgets', $widgets);
	} catch (Throwable $error) {
		error_log('Pi.Alert header widgets: ' . $error->getMessage());
		throw $error;
	}
	echo $pia_lang['BE_Files_HeaderConfig_noti_text'];
	echo "<meta http-equiv='refresh' content='2; URL=./maintenance.php?tab=4'>";
	// Logging
	pialert_logging('a_005', $_SERVER['REMOTE_ADDR'], 'LogStr_0076', '', '');
}

//  Purge Backups
function PurgeDBBackups() {
	global $pia_lang;

	// Clean DB Backups
	$Pia_Archive_Path = '../../../db';
	$Pia_Backupfiles = array();
	$files = array_diff(scandir($Pia_Archive_Path, SCANDIR_SORT_DESCENDING), array('.', '..', 'pialert.db', 'temp', 'GeoLite2-Country.mmdb', 'pialert.db-shm', 'pialert.db-wal', 'pialertcsv.zip', 'user_vendors.txt', 'pialert_tools.db', 'pialert_tools.db-shm', 'pialert_tools.db-wal'));
    foreach ($files as &$item) {
        $item = $Pia_Archive_Path . '/' . $item;
        array_push($Pia_Backupfiles, $item);
    }
	if (sizeof($Pia_Backupfiles) > 3) {
		rsort($Pia_Backupfiles);
		unset($Pia_Backupfiles[0], $Pia_Backupfiles[1], $Pia_Backupfiles[2]);
		$Pia_Backupfiles_Purge = array_values($Pia_Backupfiles);
		for ($i = 0; $i < sizeof($Pia_Backupfiles_Purge); $i++) {
			unlink($Pia_Backupfiles_Purge[$i]);
		}
	}
	// Clean Config Backups
	unset($Pia_Backupfiles);
	$Pia_Archive_Path = '../../../config';
	// Only timestamped backups are purge candidates. Lock files, temporary
	// atomic-write files, examples, settings and active configurations are not.
	$Pia_Backupfiles = glob($Pia_Archive_Path . '/pialert-20*.bak') ?: array();
	if (sizeof($Pia_Backupfiles) > 3) {
		rsort($Pia_Backupfiles);
		unset($Pia_Backupfiles[0], $Pia_Backupfiles[1], $Pia_Backupfiles[2]);
		$Pia_Backupfiles_Purge = array_values($Pia_Backupfiles);
		for ($i = 0; $i < sizeof($Pia_Backupfiles_Purge); $i++) {
			unlink($Pia_Backupfiles_Purge[$i]);
		}
	}
	// Logging
	pialert_logging('a_010', $_SERVER['REMOTE_ADDR'], 'LogStr_0013', '', '');

	echo $pia_lang['BE_Dev_DBTools_Purge'];
	echo "<meta http-equiv='refresh' content='2; URL=./maintenance.php?tab=3'>";
}

//  Toggle Dark/Light Themes
function EnableDarkmode() {
	$file = '../../../config/setting_darkmode';
	global $pia_lang;

	if (file_exists($file)) {
		echo $pia_lang['BE_Dev_darkmode_disabled'];
		unlink($file);
		// Logging
		pialert_logging('a_005', $_SERVER['REMOTE_ADDR'], 'LogStr_0055', '', '');

		echo "<meta http-equiv='refresh' content='2; URL=./maintenance.php?tab=4'>";
	} else {
		echo $pia_lang['BE_Dev_darkmode_enabled'];
		$darkmode = fopen($file, 'w');
		// Logging
		pialert_logging('a_005', $_SERVER['REMOTE_ADDR'], 'LogStr_0056', '', '');
		echo "<meta http-equiv='refresh' content='2; URL=./maintenance.php?tab=4'>";
	}
}

//  Toggle the activity-history display in the v4 UI settings file.
function EnableOnlineHistoryGraph() {
	global $pia_lang;
	$enabled = $GLOBALS['pialert_request']['enabled'] ?? null;
	if (!in_array($enabled, array('0', '1'), true)) {
		http_response_code(400);
		echo 'Invalid activity history setting';
		return;
	}
	if (!defined('PIALERT_V4_FRONT_ROOT')) define('PIALERT_V4_FRONT_ROOT', dirname(__DIR__, 2));
	require_once __DIR__ . '/../ui-settings.php';
	pialert_v4_ui_update('appearance.activity_history', $enabled === '1');
	echo $enabled === '1' ? $pia_lang['BE_Dev_onlinehistorygraph_enabled'] : $pia_lang['BE_Dev_onlinehistorygraph_disabled'];
	pialert_logging('a_005', $_SERVER['REMOTE_ADDR'], $enabled === '1' ? 'LogStr_0058' : 'LogStr_0057', '', '');
}

//  Set API-Key
function SetAPIKey() {
	global $pia_lang;

	exec('../../../back/pialert-cli set_apikey', $output, $status);
	if ($status !== 0 || pialert_config_api_key() === null) {
		http_response_code(500);
		echo $pia_lang['V4_Request_Failed'];
		return;
	}
	// Logging
	pialert_logging('a_070', $_SERVER['REMOTE_ADDR'], 'LogStr_0700', '', '');
	echo $pia_lang['BE_Dev_setapikey'];
	echo "<meta http-equiv='refresh' content='2; URL=./maintenance.php?tab=1'>";
}

//  Set Theme
function setTheme() {
	global $pia_lang;

	$installed_skins = array('skin-black-light',
		'skin-black',
		'skin-blue-light',
		'skin-blue',
		'skin-green-light',
		'skin-green',
		'skin-purple-light',
		'skin-purple',
		'skin-red-light',
		'skin-red',
		'skin-yellow-light',
		'skin-yellow');

	if (isset($GLOBALS["pialert_request"]['SkinSelection'])) {
		$skin_set_dir = '../../../config/';
		// echo "Enter Level 1";
		$skin_selector = htmlspecialchars($GLOBALS["pialert_request"]['SkinSelection']);
		if (in_array($skin_selector, $installed_skins)) {
			// lösche alle vorherigen skins
			foreach ($installed_skins as $file) {
				unlink($skin_set_dir . 'setting_' . $file);
			}
			foreach ($installed_skins as $file) {
				if (file_exists($skin_set_dir . 'setting_' . $file)) {
					$skin_error = True;
					break;
				} else {
					$skin_error = False;
				}
			}
			if ($skin_error == False) {
				$testskin = fopen($skin_set_dir . 'setting_' . $skin_selector, 'w');
				echo $pia_lang['BE_Dev_Theme_set'] . ': ' . $GLOBALS["pialert_request"]['SkinSelection'];
				echo "<meta http-equiv='refresh' content='2; URL=./maintenance.php?tab=4'>";
			} else {
				echo $pia_lang['BE_Dev_Theme_notset'];
				echo "<meta http-equiv='refresh' content='2; URL=./maintenance.php?tab=4'>";
			}
		} else {echo $pia_lang['BE_Dev_Theme_invalid'];}
	}
	// Logging
	pialert_logging('a_005', $_SERVER['REMOTE_ADDR'], 'LogStr_0053', '', $skin_selector);
}

//  Set Language
function setLanguage() {
	global $pia_lang;

	if (isset($GLOBALS["pialert_request"]['LangSelection'])) {
		if (!defined('PIALERT_V4_FRONT_ROOT')) define('PIALERT_V4_FRONT_ROOT', dirname(__DIR__, 2));
		require_once __DIR__ . '/../ui-settings.php';
		$pia_lang_selector = $GLOBALS["pialert_request"]['LangSelection'];
		if (is_string($pia_lang_selector) && in_array($pia_lang_selector, pialert_v4_ui_language_options(), true)) {
			try {
				pialert_v4_ui_update('appearance.language', $pia_lang_selector);
				echo $pia_lang['BE_Dev_Language_set'] . ': ' . htmlspecialchars($pia_lang_selector, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
				echo "<meta http-equiv='refresh' content='2; URL=./maintenance.php?tab=4'>";
			} catch (Throwable $error) {
				error_log('Pi.Alert language setting: ' . $error->getMessage());
				echo $pia_lang['BE_Dev_Language_notset'];
			}
		} else {echo $pia_lang['BE_Dev_Language_invalid'];}
	}
	// Logging
	pialert_logging('a_005', $_SERVER['REMOTE_ADDR'], 'LogStr_0054', '', $pia_lang_selector);
}

//  Set Timer
function setArpTimer() {
	global $pia_lang;

	if (isset($GLOBALS["pialert_request"]['ArpTimer'])) {
		#$pia_lang_set_dir = '../../../config/';
		$file = '../../../config/setting_stoppialert';
		if (file_exists($file)) {
			echo $pia_lang['BE_Dev_Arpscan_enabled'];
			// Logging
			pialert_logging('a_002', $_SERVER['REMOTE_ADDR'], 'LogStr_0510', '', '');
			exec('../../../back/pialert-cli enable_scan', $output);
			echo "<meta http-equiv='refresh' content='2; URL=./maintenance.php'>";
		} else {
			if (is_numeric($GLOBALS["pialert_request"]['ArpTimer'])) {
				// Logging
				pialert_logging('a_002', $_SERVER['REMOTE_ADDR'], 'LogStr_0511', '', $GLOBALS["pialert_request"]['ArpTimer'] . ' min');
				exec('../../../back/pialert-cli disable_scan ' . $GLOBALS["pialert_request"]['ArpTimer'], $output);
			} else {
				// Logging
				pialert_logging('a_002', $_SERVER['REMOTE_ADDR'], 'LogStr_0512', '', '');
				exec('../../../back/pialert-cli disable_scan', $output);
			}
			echo $pia_lang['BE_Dev_Arpscan_disabled'];
			echo "<meta http-equiv='refresh' content='2; URL=./maintenance.php'>";
		}
	}
}

//  Restore Config File
function RestoreConfigFile() {
    global $pia_lang;

    $file = __DIR__ . '/../../../config/pialert.conf';
    $laststate = __DIR__ . '/../../../config/pialert-prev.bak';
    $lockHandle = null;

    try {
        $lockHandle = pialert_acquire_config_lock($file);
        $content = file_get_contents($laststate);
        if ($content === false) {
            throw new RuntimeException('Unable to read configuration backup');
        }
        validate_and_replace_pialert_config($file, $content, true, $lockHandle);
        echo $pia_lang['BE_Dev_ConfEditor_RestoreOkay'];
    } catch (PiAlertLoginProtectedByTotp $exception) {
        pialert_logging('a_000', $_SERVER['REMOTE_ADDR'], 'LogStr_9998', '1', '');
        pialert_login_protected_response();
        return;
    } catch (Throwable $exception) {
        http_response_code(500);
        echo $pia_lang['BE_Dev_ConfEditor_RestoreError'];
        return;
    } finally {
        pialert_release_config_lock($lockHandle);
    }

    pialert_logging('a_000', $_SERVER['REMOTE_ADDR'], 'LogStr_0006', '1', '');
    echo "<meta http-equiv='refresh' content='2; URL=./maintenance.php'>";
}

//  Backup Config File
function BackupConfigFile() {
    global $pia_lang;

    $file = __DIR__ . '/../../../config/pialert.conf';
    $newfile = __DIR__ . '/../../../config/pialert-' . date('Ymd_His') . '.bak';
    $laststate = __DIR__ . '/../../../config/pialert-prev.bak';
    $lockHandle = null;

    try {
        $lockHandle = pialert_acquire_config_lock($file);
        pialert_create_verified_config_backup($file, $newfile);
        pialert_create_verified_config_backup($file, $laststate);
        echo $pia_lang['BE_Dev_ConfEditor_CopOkay'];
    } catch (Throwable $exception) {
        http_response_code(500);
        echo $pia_lang['BE_Dev_ConfEditor_CopError'];
    } finally {
        pialert_release_config_lock($lockHandle);
    }

    pialert_logging('a_000', $_SERVER['REMOTE_ADDR'], 'LogStr_0007', '1', '');
    if ($GLOBALS['pialert_request']['reload'] == 'yes') {
        echo "<meta http-equiv='refresh' content='2; URL=./maintenance.php?tab=3'>";
    }
}

//  Delete All Notification in WebGUI
function deleteAllNotifications() {
	global $pia_lang;

	$regex = '/[0-9]+-[0-9]+_.*\\.txt/i';
	$reports_path = '../../reports/';
	$files = array_diff(scandir($reports_path, SCANDIR_SORT_DESCENDING), array('.', '..', 'archived'));
	$count_all_reports = sizeof($files);
	foreach ($files as &$item) {
		if (preg_match($regex, $item) == True) {
			unlink($reports_path . $item);
		}
	}
	echo $count_all_reports . ' ' . $pia_lang['BE_Dev_Report_Delete'];
	echo "<meta http-equiv='refresh' content='2; URL=./reports.php'>";
	// Logging
	pialert_logging('a_050', $_SERVER['REMOTE_ADDR'], 'LogStr_0504', '', '');
}

//  Delete All Notification in WebGUI
function deleteAllNotificationsArchive() {
	global $pia_lang;

	$regex = '/[0-9]+-[0-9]+_.*\\.txt/i';
	$reports_path = '../../reports/archived/';
	$files = array_diff(scandir($reports_path, SCANDIR_SORT_DESCENDING), array('.', '..', 'archived'));
	$count_all_reports = sizeof($files);
	foreach ($files as &$item) {
		if (preg_match($regex, $item) == True) {
			unlink($reports_path . $item);
		}
	}
	echo $count_all_reports . ' ' . $pia_lang['BE_Dev_Report_Delete'];
	echo "<meta http-equiv='refresh' content='2; URL=./reports.php?report_source=archive'>";
	// Logging
	pialert_logging('a_050', $_SERVER['REMOTE_ADDR'], 'LogStr_0506', '', '');
}

// Get Report Counter
function getReportTotals() {
	$files = array_diff(scandir('../../reports'), array('..', '.', 'archived'));
	$report_counter = count($files);
	$totals = array($report_counter);
	echo (json_encode($totals));
}

//  Set FavIcon
function setFavIconURL() {
	global $pia_lang;
	require_once __DIR__ . '/../ui-settings.php';
	if (!defined('PIALERT_V4_FRONT_ROOT')) define('PIALERT_V4_FRONT_ROOT', dirname(__DIR__, 2));
	$url = $GLOBALS["pialert_request"]['FavIconURL'] ?? null;
	if (!pialert_v4_ui_valid_favicon($url)) {
		http_response_code(422);
		echo $pia_lang['BE_Files_FavIcon_error'];
		return;
	}
	try {
		pialert_v4_ui_update('appearance.favicon', $url);
	} catch (Throwable $error) {
		http_response_code(500);
		echo $pia_lang['BE_Files_FavIcon_error'];
		return;
	}
	pialert_logging('a_005', $_SERVER['REMOTE_ADDR'] ?? '', 'LogStr_0059', '', $url);
	echo $pia_lang['BE_Files_FavIcon_okay'];
}


//  Set Pihole URL
function setPiholeURL() {
	global $pia_lang;

	if (isset($GLOBALS["pialert_request"]['PiholeURL'])) {
				$url = $GLOBALS["pialert_request"]['PiholeURL'];
		$temp_favicon_url = filter_var($url, FILTER_SANITIZE_URL);
		if (filter_var($temp_favicon_url, FILTER_VALIDATE_URL) && strtolower(substr($temp_favicon_url, 0, 4)) == "http") {
			$newfavicon_url = $temp_favicon_url;
			$file_path = '../../../config/setting_piholebutton';
			file_put_contents($file_path, $newfavicon_url);
			echo $pia_lang['BE_Files_PiholeURL_okay'] ;
			echo "<meta http-equiv='refresh' content='2; URL=./maintenance.php?tab=4'>";
		} elseif ($url == "") {
			$newfavicon_url = $temp_favicon_url;
			$file_path = '../../../config/setting_piholebutton';
			file_put_contents($file_path, $newfavicon_url);
			echo $pia_lang['BE_Files_PiholeURL_remove'];
			echo "<meta http-equiv='refresh' content='2; URL=./maintenance.php?tab=4'>";
		} else {
			echo $pia_lang['BE_Files_PiholeURL_error'];
		}
	}
	// Logging
	pialert_logging('a_005', $_SERVER['REMOTE_ADDR'], 'LogStr_0060', '', $GLOBALS["pialert_request"]['PiholeURL']);
}


function ToggleImport() {

    $file_path = '../../../config/pialert.conf';

    if (!isset($GLOBALS["pialert_request"]['deviceType']) || !isset($GLOBALS["pialert_request"]['toggleState'])) {
        echo "Missing Parameter";
        exit;
    }

    $deviceMap = [
        'FB' => 'FRITZBOX_ACTIVE',
        'MT' => 'MIKROTIK_ACTIVE',
        'UF' => 'UNIFI_ACTIVE',
        'OW' => 'OPENWRT_ACTIVE',
        'AW' => 'ASUSWRT_ACTIVE',
        'PF' => 'PFSENSE_ACTIVE',
        'OPN' => 'OPNSENSE_ACTIVE',
        'PiN' => 'PIHOLE_ACTIVE',
        'PiD' => 'DHCP_ACTIVE',
        'AG' => 'ADGUARD_ACTIVE',
    ];

    $deviceType = $GLOBALS["pialert_request"]['deviceType'];
    $toggleState = filter_var($GLOBALS["pialert_request"]['toggleState'], FILTER_VALIDATE_BOOLEAN);

    if (!array_key_exists($deviceType, $deviceMap)) {
        echo 'Invalid device type';
        exit;
    }

    $configKey = $deviceMap[$deviceType];
    $newValue = $toggleState ? 'False' : 'True';

    if (!file_exists($file_path)) {
        echo 'Configuration file not found';
        exit;
    }

    $fileContents = file_get_contents($file_path);
    if (strpos($fileContents, $configKey) === false) {
        echo "Key '{$configKey}' not found in configuration";
        exit;
    }

    $pattern = '/^(' . preg_quote($configKey, '/') . '\s*=\s*)(True|False)$/m';
    $replacement = '${1}' . $newValue;

    $newContents = preg_replace($pattern, $replacement, $fileContents);

    if ($newContents !== null) {
        validate_and_replace_pialert_config($file_path, $newContents);
        echo "{$configKey} set to {$newValue}";
    } else {
        echo 'Failed to update configuration';
    }
	// Logging
	pialert_logging('a_000', $_SERVER['REMOTE_ADDR'], 'LogStr_9999', '1', $configKey.' set to '.$newValue);
	echo "<meta http-equiv='refresh' content='2; URL=./maintenance.php?tab=1'>";
}

function ToggleExtLogging() {

    $file_path = '../../../config/pialert.conf';
	$toggleState = filter_var($GLOBALS["pialert_request"]['toggleState'], FILTER_VALIDATE_BOOLEAN);


    $configKey = 'PRINT_LOG';
    $newValue = $toggleState ? 'False' : 'True';

    if (!file_exists($file_path)) {
        echo 'Configuration file not found';
        exit;
    }

    $fileContents = file_get_contents($file_path);
    if (strpos($fileContents, $configKey) === false) {
        echo "Key '{$configKey}' not found in configuration";
        exit;
    }

    $pattern = '/^(' . preg_quote($configKey, '/') . '\s*=\s*)(True|False)$/m';
    $replacement = '${1}' . $newValue;

    $newContents = preg_replace($pattern, $replacement, $fileContents);

    if ($newContents !== null) {
        validate_and_replace_pialert_config($file_path, $newContents);
        echo "{$configKey} set to {$newValue}";
    } else {
        echo 'Failed to update configuration';
    }
	// Logging
	pialert_logging('a_000', $_SERVER['REMOTE_ADDR'], 'LogStr_9999', '1', $configKey.' set to '.$newValue);
	echo "<meta http-equiv='refresh' content='2; URL=./maintenance.php?tab=1'>";
}

function ToggleRogueDHCP() {

    $file_path = '../../../config/pialert.conf';
	$toggleState = filter_var($GLOBALS["pialert_request"]['toggleState'], FILTER_VALIDATE_BOOLEAN);


    $configKey = 'SCAN_ROGUE_DHCP';
    $newValue = $toggleState ? 'False' : 'True';

    if (!file_exists($file_path)) {
        echo 'Configuration file not found';
        exit;
    }

    $fileContents = file_get_contents($file_path);
    if (strpos($fileContents, $configKey) === false) {
        echo "Key '{$configKey}' not found in configuration";
        exit;
    }

    $pattern = '/^(' . preg_quote($configKey, '/') . '\s*=\s*)(True|False)$/m';
    $replacement = '${1}' . $newValue;

    $newContents = preg_replace($pattern, $replacement, $fileContents);

    if ($newContents !== null) {
        validate_and_replace_pialert_config($file_path, $newContents);
        echo "{$configKey} set to {$newValue}";
    } else {
        echo 'Failed to update configuration';
    }
	// Logging
	pialert_logging('a_000', $_SERVER['REMOTE_ADDR'], 'LogStr_9999', '1', $configKey.' set to '.$newValue);
	echo "<meta http-equiv='refresh' content='2; URL=./maintenance.php?tab=1'>";
}
?>
