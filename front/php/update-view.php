<?php

require_once __DIR__ . '/update-check.php';

function pialert_update_status(string $state, string $count = ''): void {
    global $pia_lang;
    [$tone, $icon, $label] = [
        'current' => ['ok', 'check-circle-fill', 'UC_current'],
        'ahead'   => ['muted', 'arrow-up-circle', 'UC_ahead'],
        'pending' => ['muted', 'question-circle', 'UC_pending'],
        'unknown' => ['muted', 'question-circle', 'UC_unknown'],
        'update'  => ['warn', 'arrow-up-circle-fill', 'UC_update'],
        'failed'  => ['bad', 'exclamation-circle-fill', 'UC_failed'],
        'missing' => ['muted', 'dash-circle', 'UC_missing'],
        'empty'   => ['muted', 'dash-circle', 'V4_No_Data'],
    ][$state];
    ?>
    <span class="uc-status uc-<?= h($tone) ?>"><i class="bi bi-<?= h($icon) ?>" aria-hidden="true"></i><span><?= h($pia_lang[$label]) ?><?= $count !== '' ? ' · ' . h($count) : '' ?></span></span>
    <?php
}

function pialert_update_notes(array $release): void {
    global $pia_lang;
    $notes = $release['notes'];
    ?>
    <div class="uc-releases">
      <div class="uc-row">
        <h3><i class="bi bi-card-list" aria-hidden="true"></i><?= h($pia_lang['UC_changes']) ?></h3>
        <span class="uc-sub"><?= h(isset($release['published']) ? pialert_update_time($release['published']) : $pia_lang['Auto_Updatecheck_RN']) ?></span>
      </div>
      <?php if (!$notes): ?><p class="uc-sub mt-3 mb-0"><?= h($pia_lang['V4_No_Data']) ?></p><?php endif ?>
      <ul class="uc-notes">
        <?php foreach ($notes as [$kind, $text]): ?>
          <li><span class="uc-type uc-<?= h($kind) ?>"><?= h($pia_lang['UC_' . $kind]) ?></span><span><?= h($text) ?></span></li>
        <?php endforeach ?>
      </ul>
      <?php if (count($notes) > 3): ?>
        <button type="button" class="uc-link uc-more" aria-expanded="false">
          <span><?= h($pia_lang['UC_all']) ?> (<?= count($notes) ?>)</span><span><?= h($pia_lang['UC_less']) ?></span><i class="bi bi-chevron-down" aria-hidden="true"></i>
        </button>
      <?php endif ?>
    </div>
    <?php
}

function pialert_update_detail(string $id, string $name, array $item): void {
    global $pia_lang;
    $sat = $id === 'satellites';
    $geo = $id === 'geo';
    $update = $item['state'] === 'update';
    $instructions = $geo ? null : pialert_update_instructions($id);
    ?>
    <section class="card uc-detail" id="uc-<?= h($id) ?>" aria-labelledby="uc-title-<?= h($id) ?>" tabindex="-1" hidden>
      <div class="uc-head">
        <h2 id="uc-title-<?= h($id) ?>"><?= h($sat ? 'Pi.Alert-Satellite' : $name) ?>
          <?php if ($item['available'] !== ''): ?><span class="uc-tag"><?= h($item['available']) ?></span><?php endif ?>
        </h2>
        <?php if ($geo): ?><span class="uc-sub">MaxMind</span>
        <?php else: ?>
          <a class="uc-link" href="<?= h($instructions['history']) ?>" target="_blank" rel="noopener noreferrer"><i class="bi bi-clock-history" aria-hidden="true"></i><?= h($pia_lang['V4_Version_History']) ?><i class="bi bi-box-arrow-up-right" aria-hidden="true"></i></a>
        <?php endif ?>
      </div>
      <?php if ($sat && $item['hosts']): ?>
        <ul class="uc-hosts">
          <?php foreach ($item['hosts'] as $host): ?>
            <li><strong><?= h($host['name']) ?></strong>
            <span><?= h(pialert_update_date($host['version']) ? $host['version'] : $pia_lang['UC_unknown']) ?></span>
            <?php pialert_update_status($host['state']); ?></li>
          <?php endforeach ?>
        </ul>
      <?php endif ?>
      <?php if ($update && !$geo): ?>
        <?php foreach ($item['release']['warnings'] as $warning): ?>
          <div class="uc-warning"><strong><?= h($pia_lang['UC_breaking']) ?></strong> <?= h($warning) ?></div>
        <?php endforeach ?>
        <div class="uc-columns">
          <?php pialert_update_notes($item['release']); ?>
          <div class="uc-terminal">
            <h3><i class="bi bi-terminal" aria-hidden="true"></i><?= h($pia_lang['UC_terminal']) ?></h3>
            <p><?= h($pia_lang[$sat ? 'UC_satellite' : 'UC_server']) ?></p>
            <?php if ($sat): ?>
              <ul class="uc-targets">
                <?php foreach ($item['hosts'] as $host): ?>
                  <?php if ($host['state'] === 'update'): ?><li><?= h($host['name']) ?></li><?php endif ?>
                <?php endforeach ?>
              </ul>
            <?php endif ?>
            <code class="uc-command" aria-label="<?= h($pia_lang['V4_Update_Command']) ?>"><?= h($instructions['command']) ?></code>
            <button type="button" class="btn btn-sm btn-outline-primary uc-copy"><i class="bi bi-copy" aria-hidden="true"></i><?= h($pia_lang['UC_copy']) ?></button>
          </div>
        </div>
      <?php elseif ($update): ?>
        <div class="uc-block">
          <h3><i class="bi bi-globe-europe-africa" aria-hidden="true"></i>GeoLite2 Country</h3>
          <?php if ($item['download'] > 0): ?>
            <div class="pialert-geodb-action mt-3">
              <span class="spinner-border text-primary" id="downloader" role="status" aria-label="<?= h($pia_lang['V4_Loading']) ?>" hidden></span>
              <button type="button" class="btn btn-primary" id="updateDB-button"><i class="bi bi-download me-2" aria-hidden="true"></i><?= h($pia_lang['GeoLiteDB_button_upd']) ?> (<?= h(pialert_update_size($item['download'])) ?>)</button>
            </div>
          <?php else: ?><p class="mt-2 mb-0"><?= h($pia_lang['V4_GeoDB_Update_Failed']) ?></p><?php endif ?>
        </div>
      <?php elseif (!$sat || !$item['hosts']): ?>
        <div class="uc-block"><?= h($pia_lang[[
            'current' => 'Updatecheck_U2D', 'ahead' => 'UC_ahead', 'failed' => 'V4_Update_Check_Failed',
            'unknown' => 'UC_unknown', 'pending' => 'UC_pending', 'missing' => 'GeoLiteDB_Installnotes', 'empty' => 'V4_No_Data',
        ][$item['state']]]) ?></div>
      <?php endif ?>
    </section>
    <?php
}

function pialert_update_time(string $value): string {
    if (str_starts_with($value, date('Y-m-d') . ' ')) return substr($value, 11);
    if (pialert_selected_language() === 'de_de') return date('d.m.Y, H:i', strtotime($value));
    return $value;
}

function pialert_update_size(int $bytes): string {
    static $decimal = null;
    $decimal ??= in_array(pialert_selected_language(), ['en_us', 'ie_ga', 'mt_mt'], true) ? '.' : ',';
    return number_format($bytes / 1048576, 2, $decimal, '') . ' MB';
}

function pialert_update_view(array $data): void {
    global $pia_lang;
    $components = $data['components'];
    $states = array_column($components, 'state');
    $updates = count(array_filter($states, static fn($s) => $s === 'update'));
    $names = ['pialert' => 'Pi.Alert', 'satellites' => $pia_lang['MT_Tool_satellites'], 'geo' => 'GeoLite2'];
    $icons = ['pialert' => 'bi bi-router', 'satellites' => 'fa-solid fa-satellite', 'geo' => 'bi bi-database'];
    $failed = in_array('failed', $states, true);
    $headline = $pia_lang['UC_pending'];
    $icon = 'question-circle';
    if ($updates) {
        $headline = $updates === 1 ? '1 ' . $pia_lang['UC_update'] : str_replace('{n}', (string)$updates, $pia_lang['UC_updates']);
        $icon = 'cloud-arrow-down';
    } elseif ($failed) {
        $headline = $pia_lang['V4_Update_Check_Failed'];
        $icon = 'exclamation-circle';
    } elseif (!array_diff($states, ['current', 'empty'])) {
        $headline = $pia_lang['Updatecheck_U2D'];
        $icon = 'check-circle';
    } elseif ($data['manual'] || $data['last']) {
        $headline = $pia_lang['UC_versions'];
        $icon = 'list-check';
    }
    $last = $data['last'] ? $pia_lang[$data['manual'] ? 'UC_last' : 'Auto_Updatecheck_RN'] . ' · ' . pialert_update_time($data['last']) : $pia_lang['UC_pending'];
    $schedule = $pia_lang['Auto_Updatecheck_RN'] . ' · ' . $pia_lang['V4_Disabled'];
    if ($data['automatic']) {
        $schedule = $data['paused'] ? $pia_lang['Auto_Updatecheck_RN'] . ' · ' . $pia_lang['UC_paused']
            : $pia_lang['UC_next'] . ' · ' . (isset($data['next']) ? pialert_update_time($data['next']) : $pia_lang['UC_unknown']);
    }
    ?>
    <section class="card uc-overview" aria-labelledby="uc-summary" data-last="<?= h($last) ?>">
      <div class="uc-head">
        <h2 id="uc-summary" role="status"><i class="bi bi-<?= h($icon) ?>" aria-hidden="true"></i><?= h($headline) ?></h2>
        <span class="uc-sub"><i class="bi bi-clock-history" aria-hidden="true"></i> <?= h($schedule) ?></span>
      </div>
      <?php if ($data['offline']): ?><div class="uc-info"><?= h($pia_lang['V4_Offline_Mode']) ?> · <?= h($pia_lang['UC_online']) ?></div><?php endif ?>
      <?php if ($failed): ?><div class="uc-warning" role="alert"><?= h($pia_lang['UC_error']) ?></div><?php endif ?>
      <div class="uc-grid uc-labels" aria-hidden="true">
        <span><?= h($pia_lang['UC_component']) ?></span><span><?= h($pia_lang['UC_installed']) ?></span><span><?= h($pia_lang['UC_available']) ?></span><span><?= h($pia_lang['V4_Status']) ?></span>
      </div>
      <?php foreach ($components as $id => $item):
          $sat = $id === 'satellites';
          $installed = $sat && $item['versions'] > 1 ? $pia_lang['UC_versions'] . ' · ' . $item['versions']
              : (pialert_update_date($item['installed']) ? $item['installed'] : $pia_lang[$item['state'] === 'missing' ? 'UC_missing' : 'UC_unknown']);
          $summary = $sat ? 'Pi.Alert-Satellite' : $pia_lang[$id === 'geo' ? 'UC_geo' : 'UC_main'];
          $count = $sat && $item['outdated'] > 0 ? $item['outdated'] . '/' . count($item['hosts']) : '';
          ?>
        <button type="button" class="uc-grid uc-item" data-component="<?= h($id) ?>" data-state="<?= h($item['state']) ?>" aria-controls="uc-<?= h($id) ?>" aria-pressed="false">
          <span class="uc-entity"><span class="uc-icon"><i class="<?= h($icons[$id]) ?>" aria-hidden="true"></i></span>
            <span><strong><?= h($names[$id]) ?><?php if ($sat): ?><span class="uc-host-count"> (<?= count($item['hosts']) ?>)</span><?php endif ?></strong><small><?= h($summary) ?></small></span>
          </span>
          <span class="uc-versions">
          <span class="uc-version"><span class="visually-hidden"><?= h($pia_lang['UC_installed']) ?> </span><?= h($installed) ?><?php if (!empty($item['size'])): ?><small><?= h(pialert_update_size($item['size'])) ?></small><?php endif ?></span>
          <span class="uc-version uc-latest"><i class="bi bi-arrow-right" aria-hidden="true"></i><span class="visually-hidden"><?= h($pia_lang['UC_available']) ?> </span><?= h($item['available'] ?: '—') ?><?php if (($item['download'] ?? 0) > 0): ?><small><?= h(pialert_update_size($item['download'])) ?></small><?php endif ?></span>
          </span>
          <?php pialert_update_status($item['state'], $count); ?>
          <i class="bi bi-chevron-right uc-drill" aria-hidden="true"></i>
        </button>
      <?php endforeach ?>
    </section>
    <?php foreach ($components as $id => $item) pialert_update_detail($id, $names[$id], $item); ?>
    <div class="uc-source"><i class="bi bi-github" aria-hidden="true"></i> <?= h($pia_lang['V4_Version_Source']) ?> · GitHub</div>
    <?php
}
