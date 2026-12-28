<?php

// Both commands are local constants. Never build shell commands from release notes
// or from names, tokens or version strings supplied by satellites.
function pialert_update_instructions(string $component = 'pialert'): array {
    if ($component === 'satellites') {
        return [
            'command' => 'sudo bash -c "$(wget -qLO - https://github.com/leiweibau/Pi.Alert-Satellite/raw/main/install/pialert_satellite_update.sh)"',
            'history' => 'https://leiweibau.net/archive/pialert-satellite/',
        ];
    }
    return [
        'command' => 'sudo bash -c "$(curl -fsSL https://github.com/leiweibau/Pi.Alert/raw/main/install/pialert_update.sh)" -s',
        'history' => 'https://leiweibau.net/archive/pialert/',
    ];
}
