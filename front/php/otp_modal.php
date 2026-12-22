<?php if (!defined('PIALERT_V4_PUBLIC_ENTRY')) exit; ?>
<div class="modal fade" id="otp-setup" tabindex="-1" aria-labelledby="otp-title" aria-hidden="true" data-bs-backdrop="static">
  <div class="modal-dialog modal-dialog-centered modal-dialog-scrollable">
    <form class="modal-content" method="post" autocomplete="off">
      <div class="modal-header">
        <h2 class="modal-title fs-5" id="otp-title"><?= h($pia_lang['OTP_Enable']); ?></h2>
        <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="<?= h($pia_lang['Gen_Close']); ?>"></button>
      </div>
      <div class="modal-body">
        <p><?= h($pia_lang['OTP_Setup']); ?></p>
        <canvas class="mx-auto d-block mw-100 h-auto" id="otp-qr" width="0" height="0" aria-label="<?= h($pia_lang['OTP_QR']); ?>"></canvas>
        <div class="input-group my-3">
          <input class="form-control font-monospace" id="otp-key" aria-label="<?= h($pia_lang['OTP_Key']); ?>" readonly>
          <button type="button" class="btn btn-outline-secondary" data-copy-target="otp-key" aria-label="<?= h($pia_lang['OTP_Copy']); ?>"><i class="bi bi-clipboard"></i></button>
        </div>
        <label class="form-label" for="otp-password"><?= h($pia_lang['Login_Psw-box']); ?></label>
        <input class="form-control mb-2" id="otp-password" type="password" autocomplete="current-password" required>
        <label class="form-label" for="otp-code"><?= h($pia_lang['OTP_Code']); ?></label>
        <input class="form-control" id="otp-code" inputmode="numeric" pattern="[0-9]{6}" maxlength="6" autocomplete="one-time-code" required>
        <p class="small text-body-secondary mt-2"><?= h($pia_lang['OTP_Reset']); ?></p>
        <div id="otp-error" role="alert" class="text-danger"></div>
      </div>
      <div class="modal-footer">
        <button class="btn btn-outline-secondary" type="button" data-bs-dismiss="modal"><?= h($pia_lang['Gen_Cancel']); ?></button>
        <button class="btn btn-primary" type="submit" disabled><?= h($pia_lang['OTP_Enable']); ?></button>
      </div>
    </form>
  </div>
</div>
