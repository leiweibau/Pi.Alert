(function () {
  'use strict';

  const results = document.getElementById('updatecheck_result');
  const check = document.getElementById('uc-check');
  const last = document.getElementById('uc-last');
  const error = document.getElementById('uc-error');
  let checking = false;
  let downloading = false;
  let selected = '';

  function select (row, interactive) {
    selected = row.dataset.component;
    const panel = document.getElementById(row.getAttribute('aria-controls'));
    for (const button of results.querySelectorAll('.uc-item')) {
      button.setAttribute('aria-pressed', String(row === button));
    }
    for (const detail of results.querySelectorAll('.uc-detail')) detail.hidden = detail !== panel;
    if (interactive && window.matchMedia('(max-width: 749px)').matches) {
      panel.focus({ preventScroll: true });
      panel.scrollIntoView({ block: 'start' });
    }
  }

  function showResult (preferred) {
    const rows = Array.from(results.querySelectorAll('.uc-item'));
    if (!rows.length) return;
    last.textContent = results.querySelector('.uc-overview').dataset.last;
    select(rows.find(row => row.dataset.component === preferred) ||
      rows.find(row => row.dataset.state === 'update') ||
      rows.find(row => row.dataset.state === 'failed') || rows[0], false);
  }

  function download (button) {
    if (downloading || checking) return;
    downloading = true;
    if (check) check.disabled = true;
    button.disabled = true;
    button.hidden = true;
    button.setAttribute('aria-busy', 'true');
    const spinner = results.querySelector('#downloader');
    spinner.hidden = false;
    function done () {
      downloading = false;
      if (check) check.disabled = false;
      button.disabled = false;
      button.hidden = false;
      button.removeAttribute('aria-busy');
      spinner.hidden = true;
    }
    window.pialertPost('php/server/services.php', { action: 'updateGeoDB' }, function () {
      done();
      window.check_github_for_updates(selected);
    }).fail(function () {
      done();
      window.showMessage(results.getAttribute('data-geodb-error-message'));
    });
  }

  results.addEventListener('click', function (event) {
    const geo = event.target.closest('#updateDB-button');
    if (geo && results.contains(geo)) {
      event.preventDefault();
      download(geo);
      return;
    }
    const button = event.target.closest('button');
    if (!button) return;
    if (button.matches('.uc-item')) select(button, true);
    if (button.matches('.uc-more')) {
      const expanded = button.getAttribute('aria-expanded') !== 'true';
      button.setAttribute('aria-expanded', String(expanded));
      button.closest('.uc-releases').classList.toggle('uc-expanded', expanded);
      button.scrollIntoView({ block: 'nearest' });
    }
    if (button.matches('.uc-copy')) {
      const text = button.closest('.uc-terminal').querySelector('.uc-command').textContent;
      window.pialertCopyText(text).then(function (copied) {
        window.showMessage(window.pialertV4Text(copied ? 'V4_Copy_Success' : 'V4_Copy_Failed'));
      });
    }
  });

  window.check_github_for_updates = async function (preferred) {
    if (checking || downloading) return;
    checking = true;
    check.disabled = true;
    check.setAttribute('aria-busy', 'true');
    error.hidden = true;
    results.setAttribute('aria-busy', 'true');
    const geo = results.querySelector('#updateDB-button');
    if (geo) geo.disabled = true;
    const oldTime = last.textContent;
    last.textContent = window.pialertV4Text('V4_Loading');
    try {
      const response = await fetch('php/server/updatecheck_v2.php', {
        method: 'POST',
        credentials: 'same-origin',
        cache: 'no-store',
        headers: {
          'X-Requested-With': 'XMLHttpRequest',
          'X-CSRF-Token': document.querySelector('meta[name="csrf-token"]').content
        }
      });
      if (!response.ok || response.redirected) throw new Error('Update check failed');
      const fragment = document.createElement('template');
      fragment.innerHTML = await response.text();
      if (!fragment.content.querySelector('.uc-overview .uc-item')) throw new Error('Unexpected response');
      results.replaceChildren(fragment.content);
      showResult(preferred);
    } catch (e) {
      last.textContent = oldTime;
      error.hidden = false;
    } finally {
      checking = false;
      check.disabled = false;
      check.removeAttribute('aria-busy');
      results.removeAttribute('aria-busy');
      if (geo) geo.disabled = false;
    }
  };

  if (check) {
    check.addEventListener('click', () => window.check_github_for_updates());
    showResult();
  }
}());
