<?php
if (($_SERVER['REQUEST_METHOD'] ?? 'GET') !== 'POST') {
    header('Allow: POST');
    http_response_code(405);
    exit('Method Not Allowed');
}
require_once __DIR__ . '/../php/server/config_read.php';

// This endpoint has its own credentials, independent of the web session.
header('Cache-Control: no-store');
$configuredKey = pialert_config_api_key();
$providedKey = $_POST['api-key'] ?? null;
if ($configuredKey === null || !is_string($providedKey) || $providedKey === ''
        || !hash_equals($configuredKey, $providedKey)) {
    http_response_code(401);
    header('WWW-Authenticate: ApiKey realm="Pi.Alert"');
    header('Content-Type: application/json; charset=utf-8');
    exit(json_encode(['error' => 'Unauthorized']) . "\n");
}

require_once __DIR__ . '/../php/server/db.php';
$DBFILE = __DIR__ . '/../../db/pialert.db';

// Set maximum execution time to 30 seconds
ini_set('max_execution_time', '30');

// Secure and verify query
if (isset($_POST['mac'])) {
	$mac_address = str_replace('-', ':', strtolower($_POST['mac']));
	if (filter_var($mac_address, FILTER_VALIDATE_MAC) === False) {echo 'Invalid MAC Address.';exit;}
}

// Open DB
OpenDB();

// Action functions
if (isset($_POST['get']) && !empty($_POST['get'])) {
	$action = $_POST['get'];
	switch ($action) {
	case 'mac-status':getStatusofMAC($mac_address);
		break;
	case 'all-online':getAllOnline();
		break;
	case 'all-offline':getAllOffline();
		break;
	case 'system-status':getSystemStatus();
		break;
	case 'all-online-icmp':getAllOnline_ICMP();
		break;
	case 'all-offline-icmp':getAllOffline_ICMP();
		break;
	}
}

//example curl -k -X POST -F 'api-key=key' -F 'get=system-status' https://url/pialert/api/
function getSystemStatus() {
	require_once __DIR__ . '/../php/language-selection.php';
	$languageFile = __DIR__ . '/../php/language/' . pialert_selected_language() . '.php';
	if (is_readable($languageFile)) {
		require $languageFile;
	}

	// The global pause marker is shared with the web interface and pialert-cli.
	$paused = is_file(__DIR__ . '/../../config/setting_stoppialert');
	$temp_api_online_devices['Scanning'] = $paused
		? ($pia_lang['Gen_off'] ?? 'Off')
		: ($pia_lang['Gen_on'] ?? 'On');

	global $db;
	$results = $db->query('SELECT * FROM Online_History WHERE data_source="main_scan_local" ORDER BY Scan_Date DESC LIMIT 1');
	while ($row = $results->fetchArray()) {
		$time_raw = explode(' ', $row['Scan_Date']);
		$temp_api_online_devices['Last_Scan'] = $time_raw[1];
	}
	unset($results);
	$result = $db->query(
		'SELECT
        (SELECT COUNT(*) FROM Devices WHERE dev_Archived=0) as All_Devices,
        (SELECT COUNT(*) FROM Devices WHERE dev_Archived=0 AND dev_PresentLastScan=1) as Online_Devices,
        (SELECT COUNT(*) FROM Devices WHERE dev_Archived=0 AND dev_NewDevice=1) as New_Devices,
        (SELECT COUNT(*) FROM Devices WHERE dev_Archived=0 AND dev_AlertDeviceDown=1 AND dev_PresentLastScan=0) as Down_Devices,
        (SELECT COUNT(*) FROM Devices WHERE dev_Archived=0 AND dev_AlertDeviceDown=0 AND dev_PresentLastScan=0) as Offline_Devices,
        (SELECT COUNT(*) FROM Devices WHERE dev_Archived=1) as Archived_Devices
   ');
	$row = $result->fetchArray(SQLITE3_NUM);
	$temp_api_online_devices['All_Devices'] = $row[0];
	$temp_api_online_devices['Online_Devices'] = $row[1];
	$temp_api_online_devices['New_Devices'] = $row[2];
	$temp_api_online_devices['Down_Devices'] = $row[3];
	$temp_api_online_devices['Offline_Devices'] = $row[4];
	$temp_api_online_devices['Archived_Devices'] = $row[5];
	unset($results);

	$result = $db->query(
		"SELECT
        (SELECT COUNT(*) FROM Devices WHERE dev_ScanSource='local' AND dev_Archived=0) as All_Devices,
        (SELECT COUNT(*) FROM Devices WHERE dev_ScanSource='local' AND dev_Archived=0 AND dev_PresentLastScan=1) as Online_Devices,
        (SELECT COUNT(*) FROM Devices WHERE dev_ScanSource='local' AND dev_Archived=0 AND dev_NewDevice=1) as New_Devices,
        (SELECT COUNT(*) FROM Devices WHERE dev_ScanSource='local' AND dev_Archived=0 AND dev_AlertDeviceDown=1 AND dev_PresentLastScan=0) as Down_Devices,
        (SELECT COUNT(*) FROM Devices WHERE dev_ScanSource='local' AND dev_Archived=0 AND dev_AlertDeviceDown=0 AND dev_PresentLastScan=0) as Offline_Devices,
        (SELECT COUNT(*) FROM Devices WHERE dev_ScanSource='local' AND dev_Archived=1) as Archived_Devices
   ");
	$subrow = $result->fetchArray(SQLITE3_NUM);
	$temp_api_online_devices['local']['All_Devices'] = $subrow[0];
	$temp_api_online_devices['local']['Online_Devices'] = $subrow[1];
	$temp_api_online_devices['local']['New_Devices'] = $subrow[2];
	$temp_api_online_devices['local']['Down_Devices'] = $subrow[3];
	$temp_api_online_devices['local']['Offline_Devices'] = $subrow[4];
	$temp_api_online_devices['local']['Archived_Devices'] = $subrow[5];
	unset($result);
	$results = $db->query('SELECT * FROM Satellites');
	while ($row = $results->fetchArray()) {
		$sat_token = $row['sat_token'];
		$sat_name = $row['sat_name'];

		$result = db_execute_prepared($db, "SELECT (SELECT COUNT(*) FROM Devices WHERE dev_ScanSource = :token AND dev_Archived=0) AS All_Devices, (SELECT COUNT(*) FROM Devices WHERE dev_ScanSource = :token AND dev_Archived=0 AND dev_PresentLastScan=1) AS Online_Devices, (SELECT COUNT(*) FROM Devices WHERE dev_ScanSource = :token AND dev_Archived=0 AND dev_NewDevice=1) AS New_Devices, (SELECT COUNT(*) FROM Devices WHERE dev_ScanSource = :token AND dev_Archived=0 AND dev_AlertDeviceDown=1 AND dev_PresentLastScan=0) AS Down_Devices, (SELECT COUNT(*) FROM Devices WHERE dev_ScanSource = :token AND dev_Archived=0 AND dev_AlertDeviceDown=0 AND dev_PresentLastScan=0) AS Offline_Devices, (SELECT COUNT(*) FROM Devices WHERE dev_ScanSource = :token AND dev_Archived=1) AS Archived_Devices", array(':token' => $row['sat_token']));
		$subrow = $result->fetchArray(SQLITE3_NUM);
		$temp_api_online_devices[$sat_name]['All_Devices'] = $subrow[0];
		$temp_api_online_devices[$sat_name]['Online_Devices'] = $subrow[1];
		$temp_api_online_devices[$sat_name]['New_Devices'] = $subrow[2];
		$temp_api_online_devices[$sat_name]['Down_Devices'] = $subrow[3];
		$temp_api_online_devices[$sat_name]['Offline_Devices'] = $subrow[4];
		$temp_api_online_devices[$sat_name]['Archived_Devices'] = $subrow[5];
		unset($result);
	}
	unset($results);
	$results = $db->query('SELECT * FROM Online_History WHERE data_source="icmp_scan" ORDER BY Scan_Date DESC LIMIT 1');
	while ($row = $results->fetchArray()) {
		$temp_api_online_devices['All_Devices_ICMP'] = $row['All_Devices'];
		$temp_api_online_devices['Offline_Devices_ICMP'] = $row['Down_Devices'];
		$temp_api_online_devices['Online_Devices_ICMP'] = $row['Online_Devices'];
	}
	unset($results);
	$results = $db->query('SELECT * FROM Online_History WHERE data_source="icmp_scan" ORDER BY Scan_Date DESC LIMIT 1');
	while ($row = $results->fetchArray()) {
		$temp_api_online_devices['All_Devices_ICMP'] = $row['All_Devices'];
		$temp_api_online_devices['Offline_Devices_ICMP'] = $row['Down_Devices'];
		$temp_api_online_devices['Online_Devices_ICMP'] = $row['Online_Devices'];
	}
	unset($results);
	$result = $db->query('SELECT COUNT(*) as count FROM Services');
	$row = $result->fetchArray(SQLITE3_ASSOC);
	if ($row) {
		$temp_api_online_devices['All_Services'] = $row['count'];
	}
	$api_online_devices = $temp_api_online_devices;
	$json = json_encode($api_online_devices);
	echo $json;
	echo "\n";
}

//example curl -k -X POST -F 'api-key=key' -F 'get=mac-status' -F 'mac=dc:a6:32:23:06:d3' https://url/pialert/api/
function getStatusofMAC($query_mac) {
	global $db;
	$result = db_execute_prepared($db, 'SELECT * FROM Devices WHERE dev_MAC = :mac', array(':mac' => $query_mac));
	$row = $result ? $result->fetchArray(SQLITE3_ASSOC) : false;
	echo json_encode($row ?: null) . "\n";
}

//example curl -k -X POST -F 'api-key=key' -F 'get=all-online' https://url/pialert/api/
function getAllOnline() {
	global $db;
	$sql = 'SELECT * FROM Devices WHERE dev_PresentLastScan="1"';
	$api_online_devices = array();
	$results = $db->query($sql);
	$i = 0;
	while ($row = $results->fetchArray()) {
		$temp_api_online_devices['dev_MAC'] = $row['dev_MAC'];
		$temp_api_online_devices['dev_Name'] = $row['dev_Name'];
		$temp_api_online_devices['dev_Vendor'] = $row['dev_Vendor'];
		$temp_api_online_devices['dev_LastIP'] = $row['dev_LastIP'];
		$temp_api_online_devices['dev_Infrastructure'] = $row['dev_Infrastructure'];
		$temp_api_online_devices['dev_Infrastructure_port'] = $row['dev_Infrastructure_port'];
		$api_online_devices[$i] = $temp_api_online_devices;
		$i++;
	}
	$json = json_encode($api_online_devices);
	echo $json;
	echo "\n";
}

//example curl -k -X POST -F 'api-key=key' -F 'get=all-offline' https://url/pialert/api/
function getAllOffline() {
	global $db;
	$sql = 'SELECT * FROM Devices WHERE dev_PresentLastScan="0"';
	$api_online_devices = array();
	$results = $db->query($sql);
	$i = 0;
	while ($row = $results->fetchArray()) {
		$temp_api_online_devices['dev_MAC'] = $row['dev_MAC'];
		$temp_api_online_devices['dev_Name'] = $row['dev_Name'];
		$temp_api_online_devices['dev_Vendor'] = $row['dev_Vendor'];
		$temp_api_online_devices['dev_LastIP'] = $row['dev_LastIP'];
		$temp_api_online_devices['dev_Infrastructure'] = $row['dev_Infrastructure'];
		$temp_api_online_devices['dev_Infrastructure_port'] = $row['dev_Infrastructure_port'];
		$api_online_devices[$i] = $temp_api_online_devices;
		$i++;
	}
	$json = json_encode($api_online_devices);
	echo $json;
	echo "\n";
}

//example curl -k -X POST -F 'api-key=key' -F 'get=all-online-icmp' https://url/pialert/api/
function getAllOnline_ICMP() {
	global $db;
	$sql = 'SELECT * FROM ICMP_Mon WHERE icmp_PresentLastScan="1"';
	$api_online_devices = array();
	$results = $db->query($sql);
	$i = 0;
	while ($row = $results->fetchArray()) {
		$temp_api_online_devices['icmp_ip'] = $row['icmp_ip'];
		$temp_api_online_devices['icmp_hostname'] = $row['icmp_hostname'];
		$temp_api_online_devices['icmp_avgrtt'] = $row['icmp_avgrtt'];
		$api_online_devices[$i] = $temp_api_online_devices;
		$i++;
	}
	$json = json_encode($api_online_devices);
	echo $json;
	echo "\n";
}

//example curl -k -X POST -F 'api-key=key' -F 'get=all-offline-icmp' https://url/pialert/api/
function getAllOffline_ICMP() {
	global $db;
	$sql = 'SELECT * FROM ICMP_Mon WHERE icmp_PresentLastScan="0"';
	$api_online_devices = array();
	$results = $db->query($sql);
	$i = 0;
	while ($row = $results->fetchArray()) {
		$temp_api_online_devices['icmp_ip'] = $row['icmp_ip'];
		$temp_api_online_devices['icmp_hostname'] = $row['icmp_hostname'];
		$api_online_devices[$i] = $temp_api_online_devices;
		$i++;
	}
	$json = json_encode($api_online_devices);
	echo $json;
	echo "\n";
}
?>
