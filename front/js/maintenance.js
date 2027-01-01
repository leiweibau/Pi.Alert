(function (window, document, $) {
  'use strict';

  var root = document.getElementById('v4-maintenance-page');
  if (!root || !$) return;

  function element(id) { return document.getElementById(id); }
  function cleanMessage(value) {
    var text = String(value == null ? '' : value).replace(/<meta\b[^>]*>/gi, '').trim();
    return text || root.dataset.done;
  }
  function post(url, data, refresh) {
    var request = window.pialertPost(url, data || {}, function (response) {
      window.showMessage(cleanMessage(response));
      if (refresh !== false && !/\berror\b/i.test(String(response))) {
        window.setTimeout(function () { window.location.reload(); }, 1300);
      }
    });
    request.fail(function (xhr) {
      if (xhr.getResponseHeader('X-PiAlert-Error') === 'totp-login-protected' && editorModal.classList.contains('show')) {
        loginLocked.hidden = false;
        return;
      }
      window.showMessage(cleanMessage(xhr.responseText || root.dataset.requestError));
    });
    return request;
  }
  function confirmAction(title, message, action) {
    window.showModalWarning(title, message, root.dataset.cancel, root.dataset.confirm, action);
  }
  function testNotifications(button) {
    var result = element('mt-notification-result');
    function show(kind, summary, lines) {
      result.className = 'alert mt-2 mb-0 alert-' + kind;
      var title = document.createElement('strong');
      title.textContent = summary;
      result.replaceChildren(title);
      lines.forEach(function (line) {
        var item = document.createElement('div');
        item.textContent = line;
        result.appendChild(item);
      });
      result.hidden = false;
    }
    button.disabled = true;
    show('secondary', root.dataset.loading, []);
    window.pialertPost(button.dataset.mtUrl, {}, function (response) {
      var kind = ['success', 'danger', 'warning', 'secondary'][response && response.code];
      if (!kind || typeof response.summary !== 'string' || !Array.isArray(response.lines)) {
        show('danger', root.dataset.requestError, []);
        return;
      }
      show(kind, response.summary, response.lines);
    }).fail(function () {
      show('danger', root.dataset.requestError, []);
    }).always(function () {
      button.disabled = false;
    });
  }
  function previewInvalidMACs(button) {
    button.disabled = true;
    $.getJSON('php/server/devices.php?action=previewInvalidMACs').done(function (preview) {
      if (!preview || !preview.counts || !preview.fingerprint || !preview.summary) {
        window.showMessage(root.dataset.requestError);
        return;
      }
      if (!preview.counts.Devices && !preview.counts.Events && !preview.counts.Sessions) {
        window.showMessage(preview.summary);
        return;
      }
      confirmAction(button.dataset.mtTitle, button.dataset.mtConfirm + '<br><strong>' + preview.summary + '</strong>', function () {
        post(button.dataset.mtUrl, { fingerprint: preview.fingerprint });
      });
    }).fail(function () {
      window.showMessage(root.dataset.requestError);
    }).always(function () { button.disabled = false; });
  }
  function toUrl(url, values) {
    var target = new URL(url, window.location.href);
    Object.keys(values).forEach(function (key) { target.searchParams.set(key, String(values[key])); });
    return target.pathname + target.search;
  }

  var filterHelpButtons = root.querySelectorAll('.mt-filter-help');
  filterHelpButtons.forEach(function (button) {
    window.bootstrap.Tooltip.getOrCreateInstance(button, { container: 'body', trigger: 'hover focus' });
  });
  root.addEventListener('keydown', function (event) {
    if (event.key === 'Escape') filterHelpButtons.forEach(function (button) {
      window.bootstrap.Tooltip.getInstance(button).hide();
    });
  });

  var filterColumnsModal = element('modal-mt-filter-columns');
  var filterColumnsField = null;
  var filterColumnSwitches = Array.from(filterColumnsModal.querySelectorAll('[data-search-column]'));
  var editableFilterColumns = new Set(filterColumnSwitches.map(function (input) { return input.dataset.searchColumn; }));
  function filterColumnTokens(value) {
    return String(value || '').split(',').map(function (token) { return token.trim(); }).filter(Boolean);
  }
  function normalizedFilterColumn(token) {
    return /^\d+$/.test(token) ? String(Number(token)) : token;
  }
  filterColumnsModal.addEventListener('show.bs.modal', function (event) {
    var row = event.relatedTarget ? event.relatedTarget.closest('.mt-filter') : null;
    filterColumnsField = row ? row.querySelector('[data-field="filtercolumn"]') : null;
    if (!filterColumnsField) { event.preventDefault(); return; }
    element('mt-filter-columns-name').textContent = row.querySelector('[data-field="filtername"]').value;
    var excluded = new Set(filterColumnTokens(filterColumnsField.value).map(normalizedFilterColumn));
    filterColumnSwitches.forEach(function (input) { input.checked = !excluded.has(input.dataset.searchColumn); });
  });
  filterColumnsModal.addEventListener('hidden.bs.modal', function () { filterColumnsField = null; });
  element('mt-filter-columns-form').addEventListener('submit', function (event) {
    event.preventDefault();
    if (!filterColumnsField) return;
    // Keep legacy or technical exclusions that are not editable in this dialog.
    var excluded = filterColumnTokens(filterColumnsField.value).filter(function (token) { return !editableFilterColumns.has(normalizedFilterColumn(token)); });
    filterColumnSwitches.forEach(function (input) { if (!input.checked) excluded.push(input.dataset.searchColumn); });
    filterColumnsField.value = excluded.join(',');
    filterColumnsField.dispatchEvent(new Event('change', { bubbles: true }));
    window.bootstrap.Modal.getOrCreateInstance(filterColumnsModal).hide();
  });

  root.querySelectorAll('[data-field="filterindex"]').forEach(function (input) {
    input.addEventListener('input', function () {
      if (!input.validity.valid) return;
      input.classList.remove('is-invalid');
      element(input.id + '-error').textContent = '';
    });
  });

  root.addEventListener('click', function (event) {
    var action = event.target.closest('[data-mt-action]');
    if (action && root.contains(action)) {
      if (action.dataset.mtAction === 'delete-empty-mac') {
        previewInvalidMACs(action);
        return;
      }
      var archive = action.dataset.mtAction === 'restore-db' ? element('mt-restore-archive') : null;
      var selectedArchive = archive ? archive.value : '';
      if (archive && !/^pialertdb_[0-9]{8}_[0-9]{6}\.zip$/.test(selectedArchive)) return;
      var confirmation = action.dataset.mtConfirm || '';
      if (selectedArchive) confirmation += '<br><strong>' + selectedArchive + '</strong>';
      confirmAction(action.dataset.mtTitle || action.textContent.trim(), confirmation, function () {
        if (action.dataset.mtAction === 'test-notification') {
          testNotifications(action);
          return;
        }
        var url = action.dataset.mtUrl;
        if (action.hasAttribute('data-toggle-state')) url = toUrl(url, { toggleState: action.dataset.toggleState });
        post(url, selectedArchive ? { archive: selectedArchive } : {});
      });
      return;
    }
    var source = event.target.closest('button[data-import]');
    if (source && root.contains(source)) {
      confirmAction(root.dataset.importLabel, source.textContent.trim(), function () {
        post(toUrl('php/server/files.php?action=ToggleImport', { deviceType: source.dataset.import, toggleState: source.dataset.toggleState }));
      });
      return;
    }
    var ignore = event.target.closest('[data-ignore-kind]');
    if (ignore && root.contains(ignore)) {
      confirmAction(root.dataset.ignoreList + ' ' + ignore.dataset.ignoreKind, ignore.dataset.ignoreValue, function () {
        var isMac = ignore.dataset.ignoreKind === 'MAC';
        post(toUrl('php/server/files.php?action=' + (isMac ? 'DeleteBlockDeviceMAC' : 'DeleteBlockDeviceIP'), isMac ? { mac: ignore.dataset.ignoreValue } : { ip: ignore.dataset.ignoreValue }));
      });
      return;
    }
    var filter = event.target.closest('.save-filter');
    if (filter && root.contains(filter)) {
      var row = filter.closest('.mt-filter');
      if (!row.querySelector('[data-field="filterindex"]').reportValidity()) return;
      var payload = { action: 'SaveFilterID', filterid: row.dataset.filterId };
      row.querySelectorAll('[data-field]').forEach(function (field) { payload[field.dataset.field] = field.value; });
      post('php/server/devices.php', payload);
      return;
    }
    var satellite = event.target.closest('.mt-sat-action');
    if (satellite && root.contains(satellite)) {
      var article = satellite.closest('.mt-satellite');
      var operation = satellite.dataset.action === 'delete' ? 'DeleteSatellite' : 'SaveSatellite';
      var data = {
        changed_satellite_name: article.querySelector('.mt-sat-name').value,
        satellite_name: article.dataset.satName,
        sat_id: article.dataset.satId
      };
      var execute = function () { post(toUrl('php/server/devices.php?action=' + operation, data)); };
      if (operation === 'DeleteSatellite') confirmAction(root.dataset.deleteSatellite, article.dataset.satName, execute);
      else execute();
    }
  });

  document.querySelectorAll('[data-bs-toggle="tab"][data-tab]').forEach(function (button) {
    button.addEventListener('shown.bs.tab', function () {
      var url = new URL(window.location.href);
      url.searchParams.set('tab', button.dataset.tab);
      window.history.replaceState(null, '', url.pathname + url.search + url.hash);
    });
  });

  function getStatus() {
    var scanStatus = element('arpproccounter');
    if (scanStatus) $.getJSON('php/server/files.php?action=GetARPStatus').done(function (values) {
      if (!Array.isArray(values)) return;
      var status = values[0];
      var count = status === '' ? NaN : Number(status);
      var active = status === '' || (Number.isFinite(count) && count > 0);
      scanStatus.textContent = active ? '' : scanStatus.dataset.noScans;
    });
    $.getJSON('php/server/files.php?action=GetAutoBackupStatus').done(function (values) {
      if (!Array.isArray(values)) return;
      ['autobackupstatus', 'autobackupdbcount', 'autobackupconfcount', 'autobackupdbsize'].forEach(function (id, index) {
        var target = element(id);
        if (target) target.textContent = String(values[index] == null ? '' : values[index]);
      });
    });
  }
  getStatus();
  var statusInterval = window.setInterval(getStatus, 15000);
  window.addEventListener('pagehide', function () { window.clearInterval(statusInterval); }, { once: true });

  var logNames = ['scan', 'iplog', 'vendor', 'cleanup', 'webservices', 'speedtest', 'nmap'];
  var logModal = element('modal-mt-log');
  logModal.addEventListener('show.bs.modal', function (event) {
    var source = event.relatedTarget;
    var id = source ? source.dataset.log : 'scan';
    element('mt-log-title').textContent = source ? (source.getAttribute('aria-label') || source.textContent.trim()) : root.dataset.logViewer;
    element('mt-log-content').textContent = root.dataset.loading;
    if (id === 'inactivehosts') {
      $.getJSON('php/server/devices.php?action=ListInactiveHosts').done(function (result) {
        element('mt-log-content').textContent = Array.isArray(result) ? String(result[0] || '') : '';
      }).fail(function () { element('mt-log-content').textContent = root.dataset.loadingError; });
    } else {
      $.getJSON('php/server/files.php?action=GetLogfiles').done(function (result) {
        element('mt-log-content').textContent = Array.isArray(result) ? String(result[logNames.indexOf(id)] || '') : '';
      }).fail(function () { element('mt-log-content').textContent = root.dataset.loadingError; });
    }
  });

  element('save-arp-timer').addEventListener('click', function () {
    var minutes = element('txtPiaArpTimer').value;
    if (!minutes) { element('txtPiaArpTimer').focus(); return; }
    post('php/server/files.php', { action: 'setArpTimer', ArpTimer: minutes });
  });
  var column = element('txtMTTableColumn');
  var oldValue = element('txtMTColumnContent');
  var newValue = element('txtMTNewColumnContent');
  column.addEventListener('change', function () {
    oldValue.replaceChildren(new Option('', ''));
    var selected = column.selectedOptions[0];
    if (!selected || !selected.dataset.query) return;
    $.getJSON('php/server/devices.php?action=' + encodeURIComponent(selected.dataset.query)).done(function (values) {
      if (!Array.isArray(values)) return;
      values.forEach(function (item) {
        oldValue.add(new Option(String(item.name == null ? '' : item.name), String(item.id == null || item.id === '' ? item.name || '' : item.id)));
      });
    });
  });
  element('reset-column').addEventListener('click', function () {
    column.value = '';
    oldValue.replaceChildren(new Option('', ''));
    newValue.value = '';
  });
  ['update', 'delete'].forEach(function (kind) {
    element(kind + '-column').addEventListener('click', function () {
      if (!column.value) { column.focus(); return; }
      var action = kind === 'update' ? 'MTUpdateColumnContent' : 'MTDeletColumnContent';
      confirmAction(window.pialertV4Text(kind === 'update' ? 'V4_Update_Column_Value' : 'V4_Delete_Column_Value'), oldValue.selectedOptions[0] ? oldValue.selectedOptions[0].text : column.value, function () {
        post(toUrl('php/server/devices.php?action=' + action, { column: column.value, ccontent: oldValue.value, nccontent: newValue.value }));
      });
    });
  });

  var createSatellite = element('create-satellite');
  if (createSatellite) createSatellite.addEventListener('click', function () {
    var name = element('txtNewSatelliteName').value.trim();
    if (!name) { element('txtNewSatelliteName').focus(); return; }
    confirmAction(window.pialertV4Text('V4_Create_Satellite'), name, function () {
      post(toUrl('php/server/devices.php?action=CreateNewSatellite', { new_satellite_name: name }));
    });
  });

  var satelliteModal = element('modal-mt-satellite');
  if (satelliteModal) initSatelliteSetup(satelliteModal);

  function initSatelliteSetup(modal) {
    var status = element('mt-sat-status');
    var setup = element('mt-sat-setup');
    var token = element('mt-sat-token');
    var password = element('mt-sat-password');
    var proxy = element('mt-sat-proxy');
    var url = element('mt-sat-url');
    var command = element('mt-sat-command');
    var copyCommand = modal.querySelector('[data-copy-target="mt-sat-command"]');
    var urls = {};
    var pending;

    function clearSetup() {
      if (pending) pending.abort();
      pending = null;
      setup.hidden = true;
      status.textContent = '';
      token.value = password.value = url.value = command.value = '';
      urls = {};
      proxy.checked = false;
      copyCommand.disabled = true;
    }

    function updateCommand() {
      var endpoint = url.value.trim();
      urls[proxy.checked] = url.value;
      var valid = false;
      try {
        var parsed = new URL(endpoint);
        // The installer writes single-quoted Python strings via sed with a "|" delimiter.
        valid = /^https?:\/\//i.test(endpoint) && !parsed.username && !parsed.password &&
          !/[\s'\\|&]/.test(endpoint);
      } catch (_error) { /* An incomplete URL cannot be used for installation. */ }
      url.classList.toggle('is-invalid', !valid);
      url.setAttribute('aria-invalid', String(!valid));
      command.value = '';
      copyCommand.disabled = true;
      if (!valid || !token.value || !password.value) return;
      command.value = 'bash -c "$(wget -qLO - https://github.com/leiweibau/Pi.Alert-Satellite/raw/main/install/pialert_satellite_install.sh)" -- ' +
        "'" + token.value + "' '" + password.value + "' " + (proxy.checked ? 'True' : 'False') + " '" + endpoint + "'";
      copyCommand.disabled = false;
    }
    proxy.addEventListener('change', function () {
      url.value = urls[proxy.checked] || '';
      updateCommand();
    });
    url.addEventListener('input', updateCommand);
    modal.addEventListener('hide.bs.modal', clearSetup);
    window.addEventListener('pagehide', clearSetup);
    modal.addEventListener('show.bs.modal', function (event) {
      var article = event.relatedTarget && event.relatedTarget.closest('.mt-satellite');
      if (!article) { event.preventDefault(); return; }
      clearSetup();
      element('mt-sat-title-name').textContent = article.dataset.satName;
      status.textContent = root.dataset.loading;
      pending = window.pialertPost('php/server/devices.php', {
        action: 'GetSatelliteSetup', sat_id: article.dataset.satId, satellite_name: article.dataset.satName
      });
      pending.done(function (data) {
        if (!data || !data.token || !data.password ||
            !/^[A-Za-z0-9_.:-]+$/.test(data.token) || !/^[A-Za-z0-9_.:-]+$/.test(data.password)) {
          status.textContent = root.dataset.loadingError;
          return;
        }
        token.value = data.token;
        password.value = data.password;
        proxy.checked = data.proxyMode;
        urls = { false: new URL('api/satellite.php', window.location.href).href, true: data.proxyUrl };
        url.value = urls[proxy.checked];
        updateCommand();
        status.textContent = '';
        setup.hidden = false;
      }).fail(function () {
        status.textContent = root.dataset.loadingError;
      }).always(function () { pending = null; });
    });
  }

  var editor = element('ConfigFileEditor');
  var editorModal = element('modal-mt-config');
  var loginLocked = element('config-login-locked');
  var searchInput = element('config-search');
  var searchOffset = 0;
  editorModal.addEventListener('show.bs.modal', function () {
    loginLocked.hidden = true;
    searchOffset = 0;
    editor.value = '';
    editor.disabled = true;
    $.get('php/server/files.php?action=GetConfigFile').done(function (text) {
      editor.value = String(text == null ? '' : text);
      editor.disabled = false;
      findConfigMatch(false);
    }).fail(function () {
      editor.disabled = true;
      window.showMessage(root.dataset.configError);
    });
  });

  function scrollToConfigMatch (offset) {
    var before = editor.value.slice(0, offset);
    var lineStart = before.lastIndexOf('\n') + 1;
    var line = before.split('\n').length - 1;
    var style = window.getComputedStyle(editor);
    var fontSize = parseFloat(style.fontSize) || 14;
    var lineHeight = parseFloat(style.lineHeight) || fontSize * 1.5;
    var top = (parseFloat(style.paddingTop) || 0) + line * lineHeight;
    editor.scrollTop = Math.max(0, top - (editor.clientHeight - lineHeight) / 2);
    var prefix = before.slice(lineStart).replace(/\t/g, '    ');
    var measure = document.createElement('canvas').getContext('2d');
    if (measure) {
      measure.font = style.font || fontSize + 'px ' + style.fontFamily;
      editor.scrollLeft = Math.max(0, measure.measureText(prefix).width - editor.clientWidth / 3);
    }
  }

  function showConfigMatch (offset, length, focusEditor) {
    if (focusEditor) editor.focus({ preventScroll: true });
    editor.setSelectionRange(offset, offset + length);
    scrollToConfigMatch(offset);
    window.requestAnimationFrame(function () { scrollToConfigMatch(offset); });
  }

  function configSearchPattern (query) {
    return new RegExp(query.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'gi');
  }

  function findConfigMatch (advance, focusEditor) {
    var query = searchInput.value.trim();
    if (editor.disabled) return;
    if (!query) {
      editor.setSelectionRange(editor.selectionEnd, editor.selectionEnd);
      return;
    }
    var pattern = configSearchPattern(query);
    pattern.lastIndex = advance ? searchOffset : 0;
    var match = pattern.exec(editor.value);
    if (!match && advance) {
      pattern.lastIndex = 0;
      match = pattern.exec(editor.value);
    }
    if (!match) {
      editor.setSelectionRange(editor.selectionEnd, editor.selectionEnd);
      return;
    }
    showConfigMatch(match.index, match[0].length, focusEditor);
    if (advance) searchOffset = match.index + match[0].length;
  }

  searchInput.addEventListener('input', function () {
    searchOffset = 0;
    findConfigMatch(false);
  });
  searchInput.addEventListener('keydown', function (event) {
    if (event.key !== 'Enter') return;
    event.preventDefault();
    findConfigMatch(true, true);
  });
  element('config-search-next').addEventListener('click', function () {
    findConfigMatch(true, true);
  });
  editor.addEventListener('keydown', function (event) {
    if (event.key !== 'Enter') return;
    var query = searchInput.value.trim();
    var selected = editor.value.slice(editor.selectionStart, editor.selectionEnd);
    if (!query || selected.length !== query.length || !configSearchPattern(query).test(selected)) return;
    event.preventDefault();
    findConfigMatch(true, true);
  });
  editor.addEventListener('input', function () {
    searchOffset = 0;
    loginLocked.hidden = true;
  });
  element('backup-config').addEventListener('click', function () { post('php/server/files.php?action=BackupConfigFile&reload=no', {}, false); });
  element('restore-config').addEventListener('click', function () {
    confirmAction(window.pialertV4Text('V4_Restore_Config'), window.pialertV4Text('V4_Restore_Config_Question'), function () {
      loginLocked.hidden = true;
      post('php/server/files.php?action=RestoreConfigFile');
    });
  });
  element('save-config').addEventListener('click', function () {
    if (editor.disabled) return;
    loginLocked.hidden = true;
    post('php/server/files.php', { action: 'SaveConfigFile', configfile: editor.value });
  });
})(window, document, window.jQuery);
