(function () {
  'use strict';
  const modal = document.getElementById('otp-setup');
  const form = modal.querySelector('form');
  const submit = form.querySelector('[type=submit]');
  const key = document.getElementById('otp-key');
  const code = document.getElementById('otp-code');
  const password = document.getElementById('otp-password');
  const canvas = document.getElementById('otp-qr');
  const error = document.getElementById('otp-error');
  const post = data => window.pialertPost('php/server/otp_setup.php', data);
  let id, expiry, deadline, attempt = 0, confirming = false;

  function draw (uri) {
    const qr = new window.PiAlertQRCode(0, 0);
    qr.addData(uri);
    qr.make();
    const n = qr.getModuleCount();
    canvas.width = canvas.height = (n + 8) * 5;
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = '#fff';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = '#000';
    for (let y = 0; y < n; y++) {
      for (let x = 0; x < n; x++) {
        if (qr.isDark(y, x)) ctx.fillRect((x + 4) * 5, (y + 4) * 5, 5, 5);
      }
    }
  }

  function clear () {
    attempt++;
    clearTimeout(expiry);
    if (id) post({ action: 'cancel', id });
    id = null;
    submit.disabled = true;
    form.reset();
    key.value = code.value = password.value = '';
    canvas.width = canvas.height = 0;
    error.textContent = '';
  }
  function failed () {
    clear();
    error.textContent = window.pialertV4Text('V4_Request_Failed');
  }
  modal.addEventListener('hide.bs.modal', function (event) {
    if (confirming) event.preventDefault();
    else clear();
  });
  window.addEventListener('pagehide', clear);
  modal.addEventListener('show.bs.modal', function () {
    const current = ++attempt;
    post({ action: 'begin' }).done(function (data) {
      if (current !== attempt) return;
      if (!data.secret) return failed();
      id = data.id;
      key.value = data.secret;
      submit.disabled = false;
      deadline = Date.now() + 300000;
      expiry = setTimeout(failed, 300000);
      if (window.PiAlertQRCode) draw(data.uri);
    }).fail(function () { if (current === attempt) failed(); });
  });
  form.addEventListener('submit', function (event) {
    event.preventDefault();
    if (!id || submit.disabled) return;
    confirming = true;
    clearTimeout(expiry);
    submit.disabled = true;
    const current = attempt;
    post({ action: 'confirm', id, password: password.value, code: code.value }).done(function (data) {
      if (data.result === 'ok') {
        id = null;
        clear();
        window.location.reload();
        return;
      }
      if (current !== attempt) return;
      if (!['locked', 'invalid'].includes(data.result)) return failed();
      error.textContent = window.pialertV4Text(data.result === 'locked' ? 'V4_OTP_Locked' : 'V4_OTP_Invalid');
      code.value = '';
      code.focus();
      submit.disabled = data.result === 'locked';
    }).fail(failed).always(function () {
      confirming = false;
      if (id) expiry = setTimeout(failed, Math.max(0, deadline - Date.now()));
    });
  });
}());
