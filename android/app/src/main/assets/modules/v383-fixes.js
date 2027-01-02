/* =====================================================================
   v383 ① 하단 도크 1번 칸 「사진 번역」 바로 열기 — modules/v383-fixes.js
     · 도크 1번 고정 칸(photoTr)을 누르면 사진 번역 시트(#v383PhotoModal)가 바로 열린다.
       [카메라로 찍기] → #camInput(카메라 촬영) · [앨범에서 고르기] → #imgInput(앨범)
       → 기존 v178 사진 번역(#photoBox) 그대로 동작 (새 번역 엔진 0 · 기존 v178PhotoPick 재사용)
     · v380 CSS가 숨긴 #v269CamBar 는 그대로 숨김 유지 — 도크 안 5칸(#v269QuickRow)과 충돌 없음
     · 도크 편집(바로가기 고르기)을 언제든 열 수 있게 window.jb383Fixes.openDockPicker() 제공
     · index.html 무증가 — v347-gems v383-loader 가 불러온다
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb383Fixes) return;
  var VERSION = 383;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var T = {
    sheetTitle: { ko: '사진 번역', en: 'Photo translate', ja: '写真翻訳', zh: '照片翻译', th: 'แปลจากรูป', vi: 'Dịch ảnh', es: 'Traducir foto', ru:'Фото перевести' },
    sheetSub: { ko: '사진을 찍거나 앨범에서 고르면 바로 번역해 드려요', en: 'Take a photo or pick one from your album to translate it right away', ja: '写真を撮るかアルバムから選ぶとすぐに翻訳します', zh: '拍照或从相册选择，马上为您翻译', th: 'ถ่ายรูปหรือเลือกรูปจากอัลบั้มแล้วแปลให้ทันที', vi: 'Chụp ảnh hoặc chọn từ thư viện để dịch ngay', es: 'Haz una foto o elige una de tu galería para traducirla al instante', ru:'Сделайте фотографию или выберите одну из своего альбома, чтобы сразу перевести ее.' },
    cam: { ko: '카메라로 찍기', en: 'Take a photo', ja: 'カメラで撮る', zh: '拍照翻译', th: 'ถ่ายรูปด้วยกล้อง', vi: 'Chụp bằng camera', es: 'Hacer una foto', ru:'Сфотографироваться' },
    camSub: { ko: '지금 화면을 찍어 바로 번역', en: 'Capture what is in front of you and translate', ja: '今の画面を撮ってすぐ翻訳', zh: '拍下眼前的画面立即翻译', th: 'ถ่ายภาพตรงหน้าแล้วแปลทันที', vi: 'Chụp những gì trước mắt và dịch ngay', es: 'Captura lo que tienes delante y traduce', ru:'Захватите то, что перед вами, и переведите' },
    album: { ko: '앨범에서 고르기', en: 'Choose from album', ja: 'アルバムから選ぶ', zh: '从相册选择', th: 'เลือกรูปจากอัลบั้ม', vi: 'Chọn từ thư viện ảnh', es: 'Elegir de la galería', ru:'Выбрать из альбома' },
    albumSub: { ko: '저장된 사진 · 스크린샷 번역', en: 'Saved photos and screenshots', ja: '保存した写真・スクリーンショットを翻訳', zh: '翻译已保存的照片、截图', th: 'แปลรูปที่บันทึกไว้และภาพหน้าจอ', vi: 'Ảnh đã lưu và ảnh chụp màn hình', es: 'Fotos guardadas y capturas de pantalla', ru:'Сохраненные фотографии и скриншоты' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    noPick: { ko: '사진 번역을 열 수 없어요 · 앱에서 다시 시도해 주세요', en: 'Could not open photo translate · please try again in the app', ja: '写真翻訳を開けません · アプリで再度お試しください', zh: '无法打开照片翻译 · 请在应用中重试', th: 'เปิดแปลรูปไม่ได้ · โปรดลองอีกครั้งในแอป', vi: 'Không mở được dịch ảnh · hãy thử lại trong ứng dụng', es: 'No se pudo abrir traducir foto · inténtalo de nuevo en la app', ru:'Не удалось открыть фотоперевод · повторите попытку в приложении.' }
  };
  function normLang(v) {
    var l = String(v || '').toLowerCase().split(/[-_]/)[0];
    if (l === 'kr') l = 'ko';
    return LANGS.indexOf(l) >= 0 ? l : '';
  }
  function lang() {
    try { var a = normLang(window.JB_LANG); if (a) return a; } catch (e0) { }
    try { var b = normLang(localStorage.getItem('ui_lang_v1') || localStorage.getItem('jb_lang')); if (b) return b; } catch (e1) { }
    try { var c = normLang(document.documentElement && document.documentElement.lang); if (c) return c; } catch (e2) { }
    return 'ko';
  }
  function t(k) { var row = T[k] || {}; return String(row[lang()] || row.en || row.ko || k); }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function toast(m) {
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e0) { }
    try { if (typeof window.v234Toast === 'function') { window.v234Toast(m); return; } } catch (e1) { }
    try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e2) { }
  }
  function glyph(name) {
    try { if (window.jb372Icons && typeof window.jb372Icons.svg === 'function') return String(window.jb372Icons.svg(name) || ''); } catch (e0) { }
    return '';
  }
  function haptic() { try { if (window.v234Haptic) window.v234Haptic(8); } catch (e) { } }

  function injectCss() {
    try {
      if (el('v383FixesCss')) return;
      var st = document.createElement('style'); st.id = 'v383FixesCss';
      st.textContent =
        '.v383PhotoOverlay{position:fixed;inset:0;z-index:100075;display:flex;align-items:flex-end;justify-content:center;background:rgba(10,12,16,.55);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        '.v383PhotoOverlay[hidden]{display:none !important}' +
        '.v383PhotoSheet{width:100%;max-width:460px;background:var(--card,#fff);color:var(--ink,#0f172a);border-radius:22px 22px 0 0;padding:12px 14px calc(14px + env(safe-area-inset-bottom,0px));box-sizing:border-box;box-shadow:0 -14px 44px rgba(0,0,0,.35)}' +
        '.v383PhotoHead{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:0 0 2px}' +
        '.v383PhotoHead b{font-size:17px;font-weight:900}' +
        '.v383PhotoX{width:34px;height:34px;border:0;border-radius:50%;background:rgba(100,116,139,.14);color:var(--sub,#475569);font-size:14px;font-weight:900;cursor:pointer}' +
        '.v383PhotoSub{margin:0 0 10px;font-size:12px;font-weight:800;color:var(--sub,#475569);line-height:1.4}' +
        '.v383PhotoBtns{display:flex;flex-direction:column;gap:8px}' +
        '.v383PhotoBtn{display:flex;align-items:center;gap:12px;width:100%;min-height:72px;padding:10px 12px;border-radius:16px;border:1.5px solid rgba(100,116,139,.28);background:var(--bg,#f8fafc);color:inherit;font-family:inherit;text-align:left;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '.v383PhotoBtn:active{filter:brightness(.96)}' +
        '.v383PhotoBtn.cam{border-color:#F59E0B;background:linear-gradient(160deg,#FFF7D6 0%,#FFE08A 100%);color:#3B2A00}' +
        'html[data-theme="dark"] .v383PhotoBtn.cam{background:linear-gradient(160deg,#3B3119 0%,#2B2413 100%);color:#fde68a;border-color:#B8860B}' +
        '.v383PhotoBtn .v383Pbi{flex:0 0 auto;width:52px;height:52px;border-radius:14px;overflow:hidden;display:inline-flex}' +
        '.v383PhotoBtn .v383Pbi .v372tile{width:52px !important;height:52px !important;border-radius:14px !important}' +
        '.v383PhotoBtn .v383Pbt{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:2px}' +
        '.v383PhotoBtn .v383Pbt b{font-size:15px;font-weight:900;line-height:1.3}' +
        '.v383PhotoBtn .v383Pbt small{font-size:11.5px;font-weight:800;opacity:.72;line-height:1.35}' +
        '.v383PhotoBtn .v383Pbchev{flex:0 0 auto;font-size:16px;font-weight:900;opacity:.5}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  function ensureModal() {
    var o = el('v383PhotoModal');
    if (o) return o;
    o = document.createElement('div');
    o.id = 'v383PhotoModal'; o.className = 'v383PhotoOverlay promodal'; o.hidden = true;
    o.setAttribute('role', 'dialog'); o.setAttribute('aria-modal', 'true'); o.setAttribute('aria-label', t('sheetTitle'));
    var camIco = glyph('camera'); var albIco = glyph('album');
    o.innerHTML = '<div class="v383PhotoSheet" data-v383-stop="1">' +
      '<div class="v383PhotoHead"><b id="v383PhotoTitle">' + esc(t('sheetTitle')) + '</b><button type="button" id="v383PhotoClose" class="v383PhotoX" aria-label="' + esc(t('close')) + '" title="' + esc(t('close')) + '">✕</button></div>' +
      '<p class="v383PhotoSub" id="v383PhotoSub">' + esc(t('sheetSub')) + '</p>' +
      '<div class="v383PhotoBtns">' +
      '<button type="button" class="v383PhotoBtn cam" id="v383PhotoCam"><span class="v383Pbi" aria-hidden="true">' + (camIco ? '<span class="v372tile">' + camIco + '</span>' : '📷') + '</span><span class="v383Pbt"><b>' + esc(t('cam')) + '</b><small>' + esc(t('camSub')) + '</small></span><span class="v383Pbchev" aria-hidden="true">›</span></button>' +
      '<button type="button" class="v383PhotoBtn album" id="v383PhotoAlbum"><span class="v383Pbi" aria-hidden="true">' + (albIco ? '<span class="v372tile">' + albIco + '</span>' : '🖼️') + '</span><span class="v383Pbt"><b>' + esc(t('album')) + '</b><small>' + esc(t('albumSub')) + '</small></span><span class="v383Pbchev" aria-hidden="true">›</span></button>' +
      '</div></div>';
    (document.body || document.documentElement).appendChild(o);
    if (o.addEventListener) {
      o.addEventListener('click', function (ev) {
        try {
          var tg = ev && ev.target;
          if (!tg || !tg.closest) return;
          if (tg.closest('#v383PhotoClose') || tg === o) { ev.preventDefault(); closePhoto(); return; }
          var b = tg.closest('.v383PhotoBtn');
          if (b) {
            try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
            haptic();
            photoPick(b.id === 'v383PhotoAlbum');
          }
        } catch (e1) { }
      }, false);
    }
    return o;
  }

  function openPhoto() {
    try {
      injectCss();
      var o = ensureModal();
      var tl = el('v383PhotoTitle'), sb = el('v383PhotoSub');
      if (tl) tl.textContent = t('sheetTitle');
      if (sb) sb.textContent = t('sheetSub');
      var cb = el('v383PhotoCam'), ab = el('v383PhotoAlbum');
      var camB = cb ? cb.querySelector('b') : null, albB = ab ? ab.querySelector('b') : null;
      if (camB) camB.textContent = t('cam');
      if (albB) albB.textContent = t('album');
      o.hidden = false;
      haptic();
      return true;
    } catch (e) { return false; }
  }
  function closePhoto() { var o = el('v383PhotoModal'); if (o) o.hidden = true; return true; }

  /* 카메라(album=false) · 앨범(album=true) — 기존 v178 사진 번역(#photoBox) 경로 그대로 */
  function photoPick(album) {
    var ok = false;
    try {
      if (window.jb178 && typeof window.jb178.photoPick === 'function') ok = !!window.jb178.photoPick(!!album);
    } catch (e0) { ok = false; }
    if (!ok) {
      try {
        var b = el(album ? 'v178AlbumBtn' : 'v178CamBtn');
        if (b && typeof b.click === 'function') { b.click(); ok = true; }
      } catch (e1) { ok = false; }
    }
    if (!ok) {
      try {
        var inp = el(album ? 'imgInput' : 'camInput');
        if (inp) { try { inp.value = ''; } catch (eV) { } inp.click(); ok = true; }
      } catch (e2) { ok = false; }
    }
    if (ok) closePhoto();
    else { try { toast(t('noPick')); } catch (e3) { } }
    return ok;
  }

  function openDockPicker() {
    try { if (window.v311 && typeof window.v311.dockPickerOpen === 'function') return !!window.v311.dockPickerOpen(); } catch (e0) { }
    try {
      var m = el('v269Picker'); if (!m) return false;
      var ttl = el('v269PickerTitle'); if (ttl) ttl.textContent = '바로가기 고르기';
      m.hidden = false; return true;
    } catch (e1) { return false; }
  }

  /* 밖(하드웨어 뒤로가기 · Esc)으로 사진 번역 시트 닫기 */
  try {
    document.addEventListener('keydown', function (ev) {
      try {
        if (!ev || ev.key !== 'Escape') return;
        var o = el('v383PhotoModal'); if (o && !o.hidden) { o.hidden = true; }
      } catch (e0) { }
    }, true);
  } catch (eW) { }

  try {
    window.jb383Fixes = {
      version: VERSION, T: T, t: t,
      openPhoto: openPhoto, closePhoto: closePhoto, photoPick: photoPick, openDockPicker: openDockPicker
    };
  } catch (eX) { }
})();
