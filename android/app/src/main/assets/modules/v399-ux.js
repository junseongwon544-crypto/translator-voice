/* =====================================================================
   v399 June bee (1.0.199 / 399) — 100~104번
   ---------------------------------------------------------------------
   · 100번 승인 대기 ? 도움말 팝업 + [승인 요청 메일 보내기](junbeesupport@gmail.com)
   · 101번 유저 [영업 중] 초록 배지 제거 + 오너 [게재 중] 통일(가장자리 CSS)
   · 102번 일반↔오너 모드 즉시 전환(optimistic) 보조 · 무거운 재렌더 방지
   · 103번 관리자 전용 [승인 대기 가게 관리] — GET /admin/me 인증 통과 시에만 메뉴·목록 DOM 생성
            · 관리자 API 호출은 ADMIN_API 한 곳에 격리(세션 Bearer 만 사용 · X-JB-Admin-Key 미사용)
            · v86 계약 확정 전: 404/오류면 조용히 "관리자 인증 후 사용할 수 있어요" 안내만
   · 104번 공개 운영·지원 이메일 junbeesupport@gmail.com (이 파일에서도 사용)
   · index.html 무증가 — v347-gems v399-loader 가 불러온다 (ES5)
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb399Ux) return;
  var VERSION = 399;
  var SUPPORT_MAIL = 'junbeesupport@gmail.com';
  var WORKER_ROOT = 'https://june-bee-ai.junseongwon544.workers.dev';

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function toast(m) {
    try { if (typeof window.jb397Toast === 'function') { window.jb397Toast(m); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e2) { }
    try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e3) { }
  }
  function J381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function OState() { try { var j = J381(); return (j && j.owner && j.owner.state) ? j.owner.state() : null; } catch (e) { return null; } }
  function apiBase() {
    try { var j = J381(); if (j && j.API_BASE) return String(j.API_BASE).replace(/\/+$/, ''); } catch (e0) { }
    return WORKER_ROOT;
  }
  function ch3State() { try { var m = window.JB_CH3_MESSENGER; return (m && m.getState) ? m.getState() : null; } catch (e) { return null; } }
  function profileName() {
    try { var s = ch3State(); var p = s && s.profile; if (p) return String(p.nickname || p.name || ''); } catch (e0) { }
    return '';
  }

  /* =====================================================================
     104번 · 공개 문의·승인 이메일
     ===================================================================== */
  function ownerForm() { var o = OState(); return (o && o.form) ? o.form : {}; }
  function ownerShop() { var o = OState(); return (o && o.shop) ? o.shop : {}; }
  function shopRegionAddress(f) {
    f = f || {};
    var a = [];
    if (f.region) a.push(String(f.region));
    if (f.address) a.push(String(f.address));
    if (!a.length && f.localAddress) a.push(String(f.localAddress));
    return a.join(' / ');
  }
  function representativeOf(f) {
    f = f || {};
    var r = f.ownerName || f.representativeName || f.representative || f.ownerRealName || f.ceoName || '';
    if (!r) r = profileName();
    return String(r || '');
  }
  function approvalMailto(form) {
    var f = form || ownerForm();
    var name = String(f.name || '');
    var sid = String(f.shopId || '');
    var addr = shopRegionAddress(f);
    var rep = representativeOf(f);
    var sub = '[June bee] 가게 승인 요청' + (name ? ' · ' + name : (sid ? ' · ' + sid : ''));
    var body = '안녕하세요, June bee 가게 승인을 요청합니다.\n\n'
      + '가게명: ' + name + '\n'
      + '가게 ID(shopId): ' + sid + '\n'
      + '지역/주소: ' + addr + '\n'
      + '대표자명: ' + rep + '\n\n'
      + '승인 부탁드립니다.';
    return 'mailto:' + SUPPORT_MAIL + '?subject=' + encodeURIComponent(sub) + '&body=' + encodeURIComponent(body);
  }
  function openExternal(url) {
    var s = String(url || ''); if (!s) return false;
    try { if (window.AndroidBridge && typeof window.AndroidBridge.openExternal === 'function') { window.AndroidBridge.openExternal(s); return true; } } catch (e0) { }
    try { if (window.AndroidNative && typeof window.AndroidNative.openExternalUrl === 'function') { window.AndroidNative.openExternalUrl(s); return true; } } catch (e1) { }
    try { window.open(s, '_blank'); return true; } catch (e2) { }
    try { window.location.href = s; return true; } catch (e3) { }
    return false;
  }
  function pendingMailClick() {
    var f = ownerForm();
    var url = approvalMailto(f);
    openExternal(url);
    toast('메일 앱에 승인 요청 내용을 채웠어요 · 그대로 보내면 돼요');
    return url;
  }
  /* v86 103번-4: 반려된 가게 재신청 — PATCH /owner/shop { shopId, status: 'pending' } */
  var REAPPLY = { busy: false };
  function reapplyClick() {
    var o = OState(); var f = (o && o.form) || {}; var sid = String(f.shopId || '');
    if (!sid) { toast('가게 정보를 불러오는 중이에요'); return false; }
    if (REAPPLY.busy) return false;
    var j = J381(); if (!j || !j.api || typeof j.api.ownerShopPatch !== 'function') { toast('잠시 후 다시 시도해 주세요'); return false; }
    REAPPLY.busy = true;
    var btn = el('v399ReapplyBtn'); if (btn) { btn.disabled = true; btn.textContent = '재신청 중…'; }
    j.api.ownerShopPatch({ shopId: sid, status: 'pending' }).then(function (r) {
      REAPPLY.busy = false;
      if (r && r.ok) {
        f.status = 'pending'; if (o.shop) o.shop.status = 'pending';
        try { delete f.reviewReason; } catch (e0) { f.reviewReason = ''; }
        toast('재신청했어요 · 운영팀 확인 후 게재 중으로 승인돼요');
        try { if (j.owner && typeof j.owner.render === 'function') j.owner.render(); } catch (e1) { }
      } else {
        if (btn) { btn.disabled = false; btn.textContent = '재신청'; }
        var er = (r && r.error) || '';
        var msg = (r && (r.status === 403 || er === 'approval_required')) ? '재신청은 pending 상태로만 요청할 수 있어요'
          : (r && (r.status === 401 || er === 'unauthorized')) ? 'BeeChat 로그인이 필요해요'
          : ('재신청하지 못했어요' + (er ? ' · ' + er : ''));
        toast(msg);
      }
    }, function () {
      REAPPLY.busy = false;
      if (btn) { btn.disabled = false; btn.textContent = '재신청'; }
      toast('재신청하지 못했어요 · 인터넷 연결을 확인해 주세요');
    });
    return true;
  }

  /* =====================================================================
     100번 · 승인 대기 ? 도움말 팝업
     ===================================================================== */
  function ensureHelpModal() {
    var m = el('v399PendingHelp');
    if (m) return m;
    try {
      m = document.createElement('div');
      m.id = 'v399PendingHelp'; m.className = 'v399Ov'; m.hidden = true;
      m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true'); m.setAttribute('aria-label', '승인 대기 도움말');
      m.innerHTML = '<div class="v399HelpCard" id="v399PendingHelpCard" role="document">'
        + '<div class="v399HelpHead"><b>승인 대기란?</b><button type="button" class="v399CloseX" id="v399PendingHelpX" data-v399-act="pendingHelpClose" aria-label="닫기">✕</button></div>'
        + '<p class="v399HelpLead">가게가 유저 HoneyWay에 <b>게재 중</b>으로 공개되기 전 상태예요.</p>'
        + '<ol class="v399HelpList">'
        + '<li><b>1호점은 즉시 공개 · 2호점부터는 본인·실운영 확인 후 승인</b><span>첫 번째 가게(1호점)는 저장하면 바로 게재 중으로 공개돼요. 두 번째 가게(2호점)부터는 운영팀이 본인과 실제 운영 여부를 확인한 뒤 게재 중으로 승인해요.</span></li>'
        + '<li><b>승인 전에도 가게 정보 · 사진 · 메뉴 · 시간표를 미리 저장해 둘 수 있어요</b><span>승인되기 전에 미리 준비해 두고, 승인되면 유저 HoneyWay 목록과 상세에 바로 보여요.</span></li>'
        + '<li><b>반려되면 사유를 확인한 뒤 재신청할 수 있어요</b><span>반려 사유를 확인하고 내용을 고친 뒤 [재신청]을 누르면 다시 승인을 요청할 수 있어요.</span></li>'
        + '</ol>'
        + '<p class="v399HelpMail">승인 문의 · <b>' + esc(SUPPORT_MAIL) + '</b></p>'
        + '<button type="button" class="v399HelpOk" id="v399PendingHelpOk" data-v399-act="pendingHelpClose">확인</button>'
        + '</div>';
      (document.body || document.documentElement).appendChild(m);
      m.addEventListener('click', function (ev) { try { if (ev && ev.target === m) m.hidden = true; } catch (e0) { } }, false);
    } catch (e) { return null; }
    return m;
  }
  function openPendingHelp() {
    var m = ensureHelpModal(); if (!m) return false;
    m.hidden = false;
    return true;
  }
  function closePendingHelp() { var m = el('v399PendingHelp'); if (m) m.hidden = true; return true; }

  /* =====================================================================
     103번 · 관리자 전용 승인 대기 가게 관리 (v86 예정 계약)
     ---------------------------------------------------------------------
     관리자 API 호출 경로는 이 ADMIN_API 한 곳에만 둔다.
     · 인증: BeeChat Google 로그인 세션 Bearer 만 사용 (X-JB-Admin-Key 클라이언트 미사용)
     · GET  /admin/me                                  → 관리자 여부
     · GET  /admin/shops?status=pending                → 승인 대기 가게 목록
     · POST /admin/shops/:shopId/review {action, reason} → approve | hold | reject
     v86 계약이 확정되면 아래 ADMIN_API 의 경로·본문만 바꿔 끼우면 된다.
     ===================================================================== */
  function sessionToken() {
    try { if (window.JB_CH3_SESSION) return String(window.JB_CH3_SESSION); } catch (e0) { }
    try { return String(localStorage.getItem('jb_ch3_session') || localStorage.getItem('jb_ch3_session_v1') || ''); } catch (e1) { return ''; }
  }
  function adminFetch(method, path, body) {
    var tk = sessionToken();
    if (!tk || typeof fetch !== 'function') return Promise.resolve({ ok: false, status: 401, error: 'unauthorized', data: null });
    var headers = { 'Accept': 'application/json' };
    if (body !== undefined) headers['Content-Type'] = 'application/json';
    headers['Authorization'] = 'Bearer ' + tk;
    /* v86 계약: 기존과 동일한 헤더 — Authorization Bearer + X-JB-App-Token */
    try {
      if (window.JB_APP_TOKEN) headers['X-JB-App-Token'] = String(window.JB_APP_TOKEN);
      else if (window.AndroidBridge && typeof window.AndroidBridge.appToken === 'function') { var at = String(window.AndroidBridge.appToken() || ''); if (at) headers['X-JB-App-Token'] = at; }
    } catch (eAT) { }
    try {
      return fetch(apiBase() + path, { method: method, headers: headers, body: body === undefined ? undefined : JSON.stringify(body) }).then(function (res) {
        var st = (res && res.status) || 0;
        return res.text().then(function (tx) {
          var j = null; try { j = tx ? JSON.parse(tx) : null; } catch (e0) { j = null; }
          if (st >= 200 && st < 300 && (!j || j.ok !== false)) return { ok: true, status: st, data: j || {} };
          return { ok: false, status: st, error: (j && j.error) || ('http_' + st), data: j || null };
        }, function () { return { ok: false, status: st, error: 'http_' + st, data: null }; });
      }, function () { return { ok: false, status: 0, error: 'network', data: null }; });
    } catch (e1) { return Promise.resolve({ ok: false, status: 0, error: 'network', data: null }); }
  }
  var ADMIN_API = {
    me: function () { return adminFetch('GET', '/admin/me'); },
    list: function (status) { return adminFetch('GET', '/admin/shops?status=' + encodeURIComponent(String(status || 'pending'))); },
    review: function (shopId, action, reason) {
      var b = { action: String(action || '') };
      if (reason != null && String(reason) !== '') b.reason = String(reason).slice(0, 300);
      return adminFetch('POST', '/admin/shops/' + encodeURIComponent(String(shopId || '')) + '/review', b);
    },
    _fetch: adminFetch
  };
  var ADMIN = { checked: false, checking: false, admin: false, email: '', me: null, items: [], loading: false, loaded: false, busy: false, msg: '', msgKind: 'ok', rejectIdx: -1 };
  var ADMIN_CBS = [];
  function isAdminOn(r) {
    if (!r || !r.ok || !r.data) return false;
    var d = r.data;
    return !!(d.admin === true || d.isAdmin === true || d.is_admin === true || d.role === 'admin' || (d.admin && d.admin.email));
  }
  function applyAdminEntry() {
    try {
      var card = qs('#setModal .procard');
      var old = el('v399AdminEntryBox');
      if (!ADMIN.admin) { if (old && old.parentNode) old.parentNode.removeChild(old); }
      else if (card && !old) {
        var box = document.createElement('div'); box.id = 'v399AdminEntryBox'; box.className = 'v399AdminEntryBox';
        box.innerHTML = '<button type="button" class="v399AdminEntryBtn" id="v399AdminEntryBtn" data-v399-act="adminOpen">승인 대기 가게 관리 <span>관리자</span></button>';
        var ref = el('v397LegalBox') || el('v338TestPanel') || el('setCloseBtn');
        if (ref && ref.parentNode === card) card.insertBefore(box, ref); else card.appendChild(box);
      }
      /* 숨은 운영자 테스트 패널이 실제로 열려 있고 운영자 모드일 때만 두는 보조 진입점(일반 유저·일반 사장님에게는 DOM 자체가 없다) */
      var tp = el('v338TestPanel');
      var opOn = false; try { opOn = !!(window.jb347Op && window.jb347Op()); } catch (eOp) { }
      if (tp && !tp.hidden && opOn && !el('v399AdminTestBtn')) {
        var tb = document.createElement('button'); tb.type = 'button'; tb.id = 'v399AdminTestBtn'; tb.className = 'v338tpBtn'; tb.setAttribute('data-v399-act', 'adminOpen');
        tb.textContent = '승인 대기 가게 관리 (관리자)';
        var bc = el('v338TestClose'); if (bc && bc.parentNode === tp) tp.insertBefore(tb, bc); else tp.appendChild(tb);
      }
    } catch (e) { }
  }
  function checkAdmin(cb, force) {
    if (typeof cb === 'function') ADMIN_CBS.push(cb);
    if (ADMIN.checking) return;
    if (ADMIN.checked && !force && ADMIN._at && (Date.now() - ADMIN._at < 60000)) { flushAdminCbs(); return; }
    if (!sessionToken()) { ADMIN.checked = true; ADMIN.admin = false; ADMIN._at = Date.now(); applyAdminEntry(); flushAdminCbs(); return; }
    ADMIN.checking = true;
    ADMIN_API.me().then(function (r) {
      ADMIN.checking = false; ADMIN.checked = true; ADMIN._at = Date.now();
      var ok = isAdminOn(r);
      ADMIN.admin = ok; ADMIN.me = ok ? r.data : null; ADMIN.email = ok ? String((r.data && (r.data.email || (r.data.admin && r.data.admin.email))) || '') : '';
      if (!ok) { ADMIN.items = []; ADMIN.loaded = false; }
      applyAdminEntry();
      flushAdminCbs();
    }, function () {
      ADMIN.checking = false; ADMIN.checked = true; ADMIN._at = Date.now(); ADMIN.admin = false; ADMIN.me = null;
      applyAdminEntry(); flushAdminCbs();
    });
  }
  function flushAdminCbs() { var a = ADMIN_CBS; ADMIN_CBS = []; for (var i = 0; i < a.length; i++) { try { a[i](ADMIN.admin); } catch (e) { } } }

  function ensureAdminModal() {
    var m = el('v399AdminModal');
    if (m) return m;
    try {
      m = document.createElement('div');
      m.id = 'v399AdminModal'; m.className = 'v399Ov v399AdmOv'; m.hidden = true;
      m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true'); m.setAttribute('aria-label', '승인 대기 가게 관리');
      m.innerHTML = '<div class="v399AdmCard" id="v399AdminCard" role="document"></div>';
      (document.body || document.documentElement).appendChild(m);
      m.addEventListener('click', function (ev) { try { if (ev && ev.target === m) { m.hidden = true; } } catch (e0) { } }, false);
    } catch (e) { return null; }
    return m;
  }
  function adminRowHtml(s, idx) {
    s = s || {};
    var sid = String(s.shopId || s.id || '');
    var nm = String(s.name || '이름 없는 가게');
    var loc = shopRegionAddress(s);
    var owner = String(s.ownerName || s.representativeName || s.representative || s.ownerEmail || s.ownerUid || '');
    var created = s.createdAt ? (function () { try { var d = new Date(Number(s.createdAt)); return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate(); } catch (e0) { return ''; } })() : '';
    var h = '<div class="v399AdmRow" data-idx="' + idx + '" data-shopid="' + esc(sid) + '">';
    h += '<div class="v399AdmTop"><b>' + esc(nm) + '</b><span class="v399AdmBadge">승인 대기</span></div>';
    h += '<div class="v399AdmMeta">가게 ID · ' + esc(sid) + (loc ? ' · ' + esc(loc) : '') + '</div>';
    h += '<div class="v399AdmMeta">사장 · ' + esc(owner || '정보 없음') + (created ? ' · 신청 ' + esc(created) : '') + '</div>';
    h += '<div class="v399AdmBtns">'
      + '<button type="button" class="v399AdmBtn ok" data-v399-act="adminApprove" data-idx="' + idx + '">게재 중</button>'
      + '<button type="button" class="v399AdmBtn hold" data-v399-act="adminHold" data-idx="' + idx + '">보류</button>'
      + '<button type="button" class="v399AdmBtn rej" data-v399-act="adminRejectAsk" data-idx="' + idx + '">반려</button>'
      + '</div>';
    h += '<div class="v399AdmReason" id="v399AdmReason' + idx + '"' + (ADMIN.rejectIdx === idx ? '' : ' hidden') + '>'
      + '<input type="text" id="v399AdmReasonInput' + idx + '" maxlength="200" placeholder="반려 사유를 적어 주세요 (예: 본인 확인이 되지 않아요)">'
      + '<button type="button" class="v399AdmBtn rej" data-v399-act="adminRejectGo" data-idx="' + idx + '">반려 확정</button>'
      + '<button type="button" class="v399AdmBtn" data-v399-act="adminRejectCancel" data-idx="' + idx + '">취소</button>'
      + '</div>';
    h += '</div>';
    return h;
  }
  function renderAdmin() {
    var card = el('v399AdminCard'); if (!card) return false;
    var h = '<div class="v399AdmHead"><b>승인 대기 가게 관리</b><button type="button" class="v399CloseX" id="v399AdminCloseX" data-v399-act="adminClose" aria-label="닫기">✕</button></div>';
    if (!ADMIN.admin) {
      /* 인증 전에는 pending 목록 DOM 자체를 만들지 않는다 */
      h += '<p class="v399AdminNotice" id="v399AdminNotice">관리자 인증 후 사용할 수 있어요</p>';
      var hint = ADMIN.checking ? '관리자 인증을 확인하는 중이에요…' : '관리자 계정으로 로그인하면 승인 대기 가게가 여기에 보여요.';
      h += '<p class="v399AdmHint" id="v399AdminHint">' + esc(hint) + '</p>';
      h += '<div class="v399AdmFoot"><button type="button" class="v399AdmBtn" data-v399-act="adminRecheck">다시 확인</button><button type="button" class="v399AdmBtn" data-v399-act="adminClose">닫기</button></div>';
      card.innerHTML = h;
      return true;
    }
    h += '<div class="v399AdmMe" id="v399AdminMe">관리자' + (ADMIN.email ? ' · ' + esc(ADMIN.email) : '') + '</div>';
    if (ADMIN.msg) h += '<div class="v399AdmMsg' + (ADMIN.msgKind === 'err' ? ' err' : '') + '" id="v399AdminMsg" role="status">' + esc(ADMIN.msg) + '</div>';
    if (ADMIN.loading && !ADMIN.loaded) {
      h += '<p class="v399AdmEmpty" id="v399AdminLoading">승인 대기 가게를 불러오는 중이에요…</p>';
    } else if (!ADMIN.items.length) {
      h += '<p class="v399AdmEmpty" id="v399AdminEmpty">승인 대기 중인 가게가 없어요</p>';
    } else {
      h += '<div class="v399AdmList" id="v399AdminList">';
      for (var i = 0; i < ADMIN.items.length; i++) h += adminRowHtml(ADMIN.items[i], i);
      h += '</div>';
    }
    h += '<div class="v399AdmFoot"><button type="button" class="v399AdmBtn" data-v399-act="adminReload"' + (ADMIN.busy ? ' disabled' : '') + '>새로고침</button><button type="button" class="v399AdmBtn" data-v399-act="adminClose">닫기</button></div>';
    card.innerHTML = h;
    return true;
  }
  function loadAdminList(keepMsg) {
    if (!ADMIN.admin) return;
    ADMIN.loading = true; if (!keepMsg) { ADMIN.msg = ''; ADMIN.msgKind = 'ok'; } renderAdmin();
    ADMIN_API.list(ADMIN.status || 'pending').then(function (r) {
      ADMIN.loading = false;
      if (r && r.ok) {
        var d = r.data || {};
        var arr = d.shops || d.items || d.list || (Array.isArray(d) ? d : []);
        ADMIN.items = Array.isArray(arr) ? arr : []; ADMIN.loaded = true;
        if (keepMsg && !ADMIN.msg) ADMIN.msg = '';
        renderAdmin();
      } else if (r && (r.status === 401 || r.status === 403 || r.status === 404)) {
        ADMIN.admin = false; ADMIN.items = []; ADMIN.loaded = false; applyAdminEntry();
        ADMIN.msgKind = 'ok'; ADMIN.msg = '';
        renderAdmin();
      } else {
        ADMIN.msgKind = 'err'; ADMIN.msg = '승인 대기 목록을 불러오지 못했어요 · 잠시 후 다시 시도해 주세요';
        renderAdmin();
      }
    }, function () {
      ADMIN.loading = false; ADMIN.msgKind = 'err'; ADMIN.msg = '승인 대기 목록을 불러오지 못했어요 · 잠시 후 다시 시도해 주세요';
      renderAdmin();
    });
  }
  function adminOpenModal() {
    var m = ensureAdminModal(); if (!m) return false;
    ADMIN.rejectIdx = -1; ADMIN.msg = '';
    m.hidden = false;
    checkAdmin(function () { renderAdmin(); if (ADMIN.admin && !ADMIN.loading) loadAdminList(); });
    renderAdmin();
    return true;
  }

  /* =====================================================================
     CSS
     ===================================================================== */
  function injectCss() {
    try {
      if (el('v399UxCss')) return;
      var st = document.createElement('style'); st.id = 'v399UxCss';
      st.textContent =
        /* 100번 pending 배지 · ? 버튼 · 승인 요청 메일 버튼 */
        '.v399SumPending,.v399PendingBox .v392PubBadge.pending{display:inline-flex;align-items:center;justify-content:center;padding:2px 9px;border-radius:999px;font-size:11.5px;font-weight:900;line-height:1.4;border:1px solid #F59E0B;background:#FEF3C7;color:#92400E!important}' +
        'html[data-theme="dark"] .v399SumPending,html[data-theme="dark"] .v399PendingBox .v392PubBadge.pending{background:#451a03;color:#FDE68A!important;border-color:#F59E0B}' +
        '.v399PendRow{display:flex;align-items:center;gap:6px;flex-wrap:wrap}' +
        '.v399HelpQ{display:inline-flex;align-items:center;justify-content:center;width:24px;height:24px;min-width:24px;padding:0;margin:0;border-radius:50%;border:1.5px solid #F59E0B;background:#FFF7DB;color:#92400E;font-family:inherit;font-size:13px;font-weight:900;line-height:1;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        'html[data-theme="dark"] .v399HelpQ{background:#3B2A05;color:#FDE68A;border-color:#FBBF24}' +
        '.v399PendBtns{display:flex;gap:8px;margin-top:8px;flex-wrap:wrap}' +
        '.v399ApproveMailBtn{min-height:40px;padding:0 14px;border-radius:11px;border:1.5px solid #F59E0B;background:linear-gradient(135deg,#FFD43B,#F59E0B);color:#2B1D00!important;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        '.v399SumRejected,.v399RejectedBox .v392PubBadge{display:inline-flex;align-items:center;justify-content:center;padding:2px 9px;border-radius:999px;font-size:11.5px;font-weight:900;line-height:1.4;border:1px solid #DC2626;background:#FEE2E2;color:#991B1B!important}' +
        'html[data-theme="dark"] .v399SumRejected,html[data-theme="dark"] .v399RejectedBox .v392PubBadge{background:#450a0a;color:#FCA5A5!important;border-color:#F87171}' +
        '.v399RejectReason{margin:6px 0 2px;padding:9px 10px;border-radius:10px;background:#FEF2F2;border:1px solid #FCA5A5;color:#991B1B;font-size:12.5px;line-height:1.5;font-weight:700}' +
        'html[data-theme="dark"] .v399RejectReason{background:#2A0F0F;color:#FCA5A5;border-color:#7F1D1D}' +
        '.v399RejectMeta{font-size:11px;color:#6B7280;margin-top:4px}' +
        '.v399ReapplyBtn{min-height:40px;padding:0 14px;border-radius:11px;border:1.5px solid #2563EB;background:#2563EB;color:#fff;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        /* 공통 오버레이 */
        '.v399Ov{position:fixed;inset:0;z-index:100420;background:rgba(12,14,18,.5);display:flex;align-items:flex-end;justify-content:center;padding:0;box-sizing:border-box}' +
        '.v399Ov[hidden]{display:none!important}' +
        '.v399HelpCard,.v399AdmCard{width:100%;max-width:520px;max-height:86vh;overflow-y:auto;background:#fff;color:#1B1D22;border-radius:20px 20px 0 0;padding:18px 16px calc(18px + env(safe-area-inset-bottom,0px));box-sizing:border-box;font-family:inherit;box-shadow:0 -8px 30px rgba(0,0,0,.25)}' +
        'html[data-theme="dark"] .v399HelpCard,html[data-theme="dark"] .v399AdmCard{background:#1C1F26;color:#F2F4F8}' +
        '.v399HelpHead,.v399AdmHead{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px}' +
        '.v399HelpHead b,.v399AdmHead b{font-size:16.5px;font-weight:900}' +
        '.v399CloseX{width:36px;height:36px;min-width:36px;border:0;border-radius:10px;background:rgba(128,128,128,.14);color:inherit;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
        '.v399HelpLead{margin:0 0 10px;font-size:13px;line-height:1.55;color:#4B5563}' +
        'html[data-theme="dark"] .v399HelpLead{color:#C3CAD6}' +
        '.v399HelpList{margin:0 0 10px;padding-left:20px;display:flex;flex-direction:column;gap:10px}' +
        '.v399HelpList li{font-size:13px;line-height:1.5}' +
        '.v399HelpList li b{display:block;font-weight:900;margin-bottom:2px}' +
        '.v399HelpList li span{display:block;color:#5B6472;font-size:12.5px}' +
        'html[data-theme="dark"] .v399HelpList li span{color:#B7BFCC}' +
        '.v399HelpMail{margin:6px 0 12px;font-size:12px;color:#6B7280}' +
        'html[data-theme="dark"] .v399HelpMail{color:#B7BFCC}' +
        '.v399HelpOk{width:100%;min-height:46px;border:0;border-radius:12px;background:linear-gradient(135deg,#FFD43B,#F59E0B);color:#2B1D00;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
        /* 103번 관리자 */
        '.v399AdminEntryBox{margin:10px 0 4px}' +
        '.v399AdminEntryBtn{width:100%;min-height:44px;border-radius:12px;border:1.5px solid #7C3AED;background:rgba(124,58,237,.08);color:#5B21B6;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
        '.v399AdminEntryBtn span{font-size:10.5px;padding:2px 6px;border-radius:999px;background:#7C3AED;color:#fff;margin-left:4px}' +
        'html[data-theme="dark"] .v399AdminEntryBtn{color:#DDD6FE;border-color:#A78BFA}' +
        '.v399AdmCard{max-width:560px}' +
        '.v399AdmMe{font-size:11.5px;color:#6B7280;margin-bottom:8px}' +
        '.v399AdminNotice{margin:10px 0 4px;padding:14px 12px;border-radius:12px;border:1.5px dashed #9CA3AF;font-size:13.5px;font-weight:900;text-align:center}' +
        '.v399AdmHint{margin:0 0 12px;font-size:12px;color:#6B7280;text-align:center;line-height:1.5}' +
        'html[data-theme="dark"] .v399AdmHint,html[data-theme="dark"] .v399AdmMe{color:#AEB6C4}' +
        '.v399AdmEmpty{padding:18px 10px;text-align:center;font-size:13px;color:#6B7280}' +
        '.v399AdmMsg{padding:8px 10px;border-radius:10px;background:#FEF3C7;color:#92400E;font-size:12.5px;font-weight:800;margin-bottom:8px}' +
        '.v399AdmMsg.err{background:#FEE2E2;color:#991B1B}' +
        '.v399AdmList{display:flex;flex-direction:column;gap:10px}' +
        '.v399AdmRow{border:1px solid rgba(128,128,128,.28);border-radius:14px;padding:10px 11px;background:rgba(128,128,128,.05)}' +
        '.v399AdmTop{display:flex;align-items:center;justify-content:space-between;gap:8px}' +
        '.v399AdmTop b{font-size:14px;font-weight:900}' +
        '.v399AdmBadge{font-size:11px;font-weight:900;padding:2px 8px;border-radius:999px;border:1px solid #F59E0B;background:#FEF3C7;color:#92400E;white-space:nowrap}' +
        '.v399AdmMeta{font-size:11.5px;color:#5B6472;margin-top:3px;word-break:break-all}' +
        'html[data-theme="dark"] .v399AdmMeta{color:#B7BFCC}' +
        '.v399AdmBtns{display:flex;gap:6px;margin-top:8px;flex-wrap:wrap}' +
        '.v399AdmBtn{min-height:38px;padding:0 12px;border-radius:10px;border:1.5px solid rgba(128,128,128,.4);background:rgba(128,128,128,.08);color:inherit;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        '.v399AdmBtn.ok{background:#16A34A;border-color:#16A34A;color:#fff}' +
        '.v399AdmBtn.hold{background:#F59E0B;border-color:#F59E0B;color:#2B1D00}' +
        '.v399AdmBtn.rej{background:#fff;border-color:#DC2626;color:#DC2626}' +
        'html[data-theme="dark"] .v399AdmBtn.rej{background:transparent;color:#FCA5A5;border-color:#F87171}' +
        '.v399AdmReason{display:flex;gap:6px;margin-top:8px;flex-wrap:wrap}' +
        '.v399AdmReason[hidden]{display:none!important}' +
        '.v399AdmReason input{flex:1 1 150px;min-height:38px;border-radius:10px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:12.5px;padding:0 9px;box-sizing:border-box}' +
        '.v399AdmFoot{display:flex;gap:8px;margin-top:12px}' +
        '.v399AdmFoot .v399AdmBtn{flex:1 1 0}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     이벤트
     ===================================================================== */
  function onDocClickCapture(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var a = tg.closest('[data-v399-act]');
      if (a) {
        var act = String(a.getAttribute('data-v399-act') || '');
        if (act === 'pendingHelp') { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } openPendingHelp(); return; }
        if (act === 'pendingHelpClose') { try { ev.preventDefault(); ev.stopPropagation(); } catch (e1) { } closePendingHelp(); return; }
        if (act === 'pendingMail') { try { ev.preventDefault(); ev.stopPropagation(); } catch (e2) { } pendingMailClick(); return; }
        if (act === 'reapply') { try { ev.preventDefault(); ev.stopPropagation(); } catch (e2b) { } reapplyClick(); return; }
        if (act === 'adminOpen') { try { ev.preventDefault(); ev.stopPropagation(); } catch (e3) { } adminOpenModal(); return; }
        if (act === 'adminClose') { try { ev.preventDefault(); ev.stopPropagation(); } catch (e4) { } var am = el('v399AdminModal'); if (am) am.hidden = true; return; }
        if (act === 'adminRecheck') { try { ev.preventDefault(); ev.stopPropagation(); } catch (e5) { } ADMIN.msg = ''; checkAdmin(function () { renderAdmin(); if (ADMIN.admin) loadAdminList(); }, true); renderAdmin(); return; }
        if (act === 'adminReload') { try { ev.preventDefault(); ev.stopPropagation(); } catch (e6) { } if (!ADMIN.busy) { ADMIN.loaded = false; loadAdminList(); } return; }
        if (act === 'adminRejectAsk') { try { ev.preventDefault(); ev.stopPropagation(); } catch (e7) { } ADMIN.rejectIdx = Number(a.getAttribute('data-idx')); renderAdmin(); var ri = el('v399AdmReasonInput' + ADMIN.rejectIdx); if (ri) { try { ri.focus(); } catch (e8) { } } return; }
        if (act === 'adminRejectCancel') { try { ev.preventDefault(); ev.stopPropagation(); } catch (e9) { } ADMIN.rejectIdx = -1; renderAdmin(); return; }
        if (act === 'adminApprove' || act === 'adminHold' || act === 'adminRejectGo') {
          try { ev.preventDefault(); ev.stopPropagation(); } catch (e10) { }
          adminActionClick(act, Number(a.getAttribute('data-idx')));
          return;
        }
      }
      /* 설정 창이 열리면 관리자 메뉴 갱신 · 아직 확인 전이면 조용히 확인 */
      if (tg.closest('[data-open-set], #settingsBtn, #v385SetBtn, #ch3SetBtn, .procard')) {
        try { setTimeout(function () { try { applyAdminEntry(); if (!ADMIN.checked && !ADMIN.checking) checkAdmin(); } catch (e11) { } }, 60); } catch (e12) { }
      }
    } catch (e) { }
  }
  function adminActionClick(act, idx) {
    if (!ADMIN.admin) { ADMIN.msg = '관리자 인증 후 사용할 수 있어요'; ADMIN.msgKind = 'err'; renderAdmin(); return false; }
    if (ADMIN.busy) return false;
    var s = ADMIN.items[idx]; if (!s) return false;
    var sid = String(s.shopId || s.id || ''); if (!sid) return false;
    var action = act === 'adminApprove' ? 'approve' : (act === 'adminHold' ? 'hold' : 'reject');
    var reason = '';
    if (action === 'reject') {
      var inp = el('v399AdmReasonInput' + idx);
      reason = inp ? String(inp.value || '').trim() : '';
      if (!reason) {
        ADMIN.msg = '반려 사유를 적어 주세요'; ADMIN.msgKind = 'err';
        renderAdmin();
        try { var ri2 = el('v399AdmReasonInput' + idx); if (ri2) ri2.focus(); } catch (e0) { }
        return false;
      }
    }
    ADMIN.busy = true; ADMIN.msg = ''; ADMIN.msgKind = 'ok'; ADMIN.rejectIdx = -1;
    renderAdmin();
    ADMIN_API.review(sid, action, reason).then(function (r) {
      ADMIN.busy = false;
      if (r && r.ok) {
        var item = ADMIN.items[idx] || {};
        var nm = item.name || sid;
        /* 계약: 처리 후 목록 갱신 — 서버가 돌려준 status 확인 + pending 재조회 */
        ADMIN.msgKind = 'ok';
        ADMIN.msg = (action === 'approve' ? '게재 중으로 승인했어요 · ' : (action === 'hold' ? '보류로 표시했어요 · ' : '반려했어요 · ')) + nm;
        toast(ADMIN.msg);
        ADMIN.loaded = false;
        loadAdminList(true);
      } else {
        ADMIN.msgKind = 'err';
        var er = r && r.error ? String(r.error) : '';
        if (r && (r.status === 401 || er === 'unauthorized')) ADMIN.msg = '관리자 인증 후 사용할 수 있어요';
        else if (r && (r.status === 403 || er === 'admin_required')) ADMIN.msg = '관리자 권한이 없어요 · 관리자 인증 후 사용할 수 있어요';
        else if (r && (r.status === 404 || er === 'not_found')) ADMIN.msg = '가게를 찾을 수 없어요 · 목록을 새로고침해 주세요';
        else if (r && (r.status === 400)) ADMIN.msg = '잘못된 요청이에요' + (er ? ' · ' + er : '');
        else ADMIN.msg = '처리하지 못했어요' + (er ? ' · ' + er : '') + ' · 잠시 후 다시 시도해 주세요';
        renderAdmin();
      }
    }, function () {
      ADMIN.busy = false; ADMIN.msgKind = 'err'; ADMIN.msg = '처리하지 못했어요 · 잠시 후 다시 시도해 주세요';
      renderAdmin();
    });
    return true;
  }
  function onDocKeydown(ev) {
    try {
      if (!ev || ev.key !== 'Escape') return;
      var h = el('v399PendingHelp'); if (h && !h.hidden) h.hidden = true;
      var a = el('v399AdminModal'); if (a && !a.hidden) a.hidden = true;
    } catch (e) { }
  }

  function init() {
    try { injectCss(); } catch (e0) { }
    try { document.addEventListener('click', onDocClickCapture, true); } catch (e1) { }
    try { document.addEventListener('keydown', onDocKeydown, true); } catch (e2) { }
    /* 설정이 이미 열려 있을 때 관리자 메뉴 반영 */
    try {
      setTimeout(function () { try { applyAdminEntry(); if (!ADMIN.checked && !ADMIN.checking && sessionToken()) checkAdmin(); } catch (e3) { } }, 2200);
    } catch (e4) { }
  }

  window.jb399Ux = {
    version: VERSION, SUPPORT_MAIL: SUPPORT_MAIL,
    approvalMailto: approvalMailto, pendingMailClick: pendingMailClick, reapplyClick: reapplyClick,
    openPendingHelp: openPendingHelp, closePendingHelp: closePendingHelp,
    adminApi: ADMIN_API, adminState: function () { return ADMIN; },
    checkAdmin: checkAdmin, openAdmin: adminOpenModal, renderAdmin: renderAdmin, loadAdminList: loadAdminList, applyAdminEntry: applyAdminEntry,
    state: function () { return ADMIN; }
  };
  window.jb399Admin = { open: adminOpenModal, check: checkAdmin, state: function () { return ADMIN; }, api: ADMIN_API };

  try {
    if (typeof document !== 'undefined') {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
      else init();
    }
  } catch (eI) { }
})();
