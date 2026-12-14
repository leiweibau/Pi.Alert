<?php
require_once __DIR__ . '/logical_devices_lib.php';

// Keep in sync with back/device_mac.py. Never trim or extract parts of an ID.
function valid_device_id($value): bool {
    if (!is_string($value) || strlen($value) > 128) return false;
    return $value === 'Internet'
        || preg_match('/^Internet - [A-Za-z0-9_-]+$/D', $value) === 1
        || filter_var($value, FILTER_VALIDATE_MAC) !== false;
}

// Check each table independently, including history left after a device was removed.
const MAC_CLEANUP_COLUMNS = ['Devices' => 'dev_MAC', 'Events' => 'eve_MAC', 'Sessions' => 'ses_MAC'];

function mac_cleanup_preview(SQLite3 $database): array {
    if (!$database->createFunction('valid_device_id', 'valid_device_id', 1)) {
        throw new RuntimeException('MAC validation unavailable');
    }
    $counts = [];
    $digest = hash_init('sha256');
    foreach (MAC_CLEANUP_COLUMNS as $table => $column) {
        $counts[$table] = 0;
        $rows = logical_execute($database,
            "SELECT rowid, typeof($column), hex($column) FROM $table
             WHERE NOT valid_device_id($column) ORDER BY rowid");
        while ($row = $rows->fetchArray(SQLITE3_NUM)) {
            hash_update($digest, $table . '/' . implode('/', $row) . "\n");
            $counts[$table]++;
        }
    }
    return ['counts' => $counts, 'fingerprint' => hash_final($digest)];
}

// The caller holds the same BEGIN IMMEDIATE transaction for recheck, deletes and journal.
function mac_cleanup_delete(SQLite3 $database, $fingerprint): array {
    $preview = mac_cleanup_preview($database);
    if (!is_string($fingerprint) || !hash_equals($preview['fingerprint'], $fingerprint)) {
        throw new DomainException('stale_preview');
    }
    foreach (MAC_CLEANUP_COLUMNS as $table => $column) {
        if (!$preview['counts'][$table]) continue;
        logical_execute($database, "DELETE FROM $table WHERE NOT valid_device_id($column)");
        if ($database->changes() !== $preview['counts'][$table]) {
            throw new RuntimeException('MAC cleanup count mismatch');
        }
    }
    return $preview['counts'];
}
