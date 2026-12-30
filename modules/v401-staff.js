/* =====================================================================
   v401 June bee (1.0.201 / 401) — 106번 직원 다중 사용 · 56번 직원별 권한 ON/OFF
   ---------------------------------------------------------------------
   · 오너 모드(role === 'owner')에만 「직원 관리」 입구가 생긴다 (직원 계정·일반 유저에는 없음)
     - 등록: BeeChat ID(@아이디 · @ 없이도 가능) 또는 구글 이메일(대소문자 무관) · 가게당 최대 10명
       POST /owner/shops/:shopId/staff { identifier } · GET /owner/shops/:shopId/staff
     - 1탭 삭제(확인 한 번): DELETE /owner/shops/:shopId/staff/:acctId → 즉시 권한 회수
     - 직원별 권한 4종 토글(기본값 bookings:on · schedule:on · info:off · menu:off)
       PATCH /owner/shops/:shopId/staff/:acctId { perms: { <바뀐 키 하나만>: true|false } }
   · 직원 계정(shop.role === 'staff') 화면:
     - 상단 「직원으로 참여 중」 배지 · 켜진 권한만 편집(예약 응대 / 시간표 / 기본 정보 / 섹션·품목)
     - 꺼진 탭은 「권한이 꺼져 있어요」 잠금 패널 · 사장님 전용(가게 추가·공개 상태·삭제·직원 관리·PIN) 숨김
     - 직원 저장은 반드시 PATCH /owner/shop (그룹 1개씩만 · PUT /owner/shop 은 403 owner_required)
   · 403 permission_denied → "권한이 꺼져 있어요" · 403 owner_required → "사장님만 할 수 있어요"
   · index.html 무증가 — v347-gems v401-loader 가 불러온다 (ES5)
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb401Staff) return;
  var VERSION = 401;
  var API_BASE = 'https://june-bee-ai.junseongwon544.workers.dev';
  var MAX_STAFF = 10;
  var PERM_KEYS = ['bookings', 'schedule', 'info', 'menu'];
  var DEFAULT_PERMS = { bookings: true, schedule: true, info: false, menu: false };
  var PERM_LABEL_KEY = { bookings: 'permBookings', schedule: 'permSchedule', info: 'permInfo', menu: 'permMenu' };
  /* 워커 v88 계약 1-4: 직원 info 그룹으로 PATCH /owner/shop 할 수 있는 필드만 (status·ownerUid·staff·createNew·bizStatus·closedDates·allDayUnlimited·sections 제외) */
  var INFO_FIELDS = ['name', 'description', 'region', 'address', 'localAddress', 'landmark', 'lat', 'lng', 'mapUrl', 'cancelPolicy', 'cancelCutoffHours', 'cancelNoRefund', 'noShowNotice', 'avgReplyMinutes', 'category', 'categoryLabel', 'couponText', 'hours', 'promoBenefitText', 'introBlocks', 'includedList', 'excludedList', 'preCheck', 'termsInfo', 'howToUse', 'promoVideo', 'promoVideoLink', 'promoVideoKind', 'heroEffect', 'heroSpeed', 'photos', 'cover', 'tz'];

  /* ------------------------------------------------------------------ *
   *  7개 국어 문구 (ko · en · ja · zh · th · vi · es)
   * ------------------------------------------------------------------ */
  var K = [
    ['entry', '직원 관리', 'Staff', 'スタッフ管理', '员工管理', 'จัดการพนักงาน', 'Quản lý nhân viên', 'Empleados'],
    ['title', '직원 관리', 'Staff management', 'スタッフ管理', '员工管理', 'จัดการพนักงาน', 'Quản lý nhân viên', 'Gestión de empleados'],
    ['sub', 'BeeChat ID(@아이디) 또는 구글 이메일로 직원을 등록해요 · 가게당 최대 10명', 'Add staff by BeeChat ID (@handle) or Google email · up to 10 per shop', 'BeeChat ID（@ID）またはGoogleメールでスタッフを登録します · 1店舗最大10名', '用 BeeChat ID（@账号）或 Google 邮箱登记员工 · 每家店最多 10 名', 'ลงทะเบียนพนักงานด้วย BeeChat ID (@) หรืออีเมล Google · สูงสุด 10 คนต่อร้าน', 'Đăng ký nhân viên bằng BeeChat ID (@) hoặc email Google · tối đa 10 người mỗi cửa hàng', 'Registra empleados con BeeChat ID (@) o correo de Google · hasta 10 por tienda'],
    ['inputPh', '@BeeChat ID 또는 이메일', '@BeeChat ID or email', '@BeeChat ID またはメール', '@BeeChat ID 或邮箱', '@BeeChat ID หรืออีเมล', '@BeeChat ID hoặc email', '@BeeChat ID o correo'],
    ['addBtn', '등록', 'Add', '追加', '添加', 'เพิ่ม', 'Thêm', 'Añadir'],
    ['adding', '등록 중…', 'Adding…', '追加中…', '添加中…', 'กำลังเพิ่ม…', 'Đang thêm…', 'Añadiendo…'],
    ['countFmt', '등록된 직원 {a} / {b}', 'Staff {a} / {b}', '登録スタッフ {a} / {b}', '已登记员工 {a} / {b}', 'พนักงาน {a} / {b}', 'Nhân viên {a} / {b}', 'Empleados {a} / {b}'],
    ['loading', '불러오는 중…', 'Loading…', '読み込み中…', '加载中…', 'กำลังโหลด…', 'Đang tải…', 'Cargando…'],
    ['empty', '아직 등록된 직원이 없어요', 'No staff yet', 'まだ登録されたスタッフがいません', '还没有登记的员工', 'ยังไม่มีพนักงานที่ลงทะเบียน', 'Chưa có nhân viên nào', 'Aún no hay empleados'],
    ['limitNote', '직원은 최대 10명까지 등록할 수 있어요', 'Up to 10 staff can be added', 'スタッフは最大10名まで登録できます', '最多可登记 10 名员工', 'ลงทะเบียนพนักงานได้สูงสุด 10 คน', 'Có thể thêm tối đa 10 nhân viên', 'Se pueden añadir hasta 10 empleados'],
    ['permBookings', '예약 응대', 'Bookings', '予約対応', '预约接待', 'รับการจอง', 'Tiếp nhận đặt chỗ', 'Reservas'],
    ['permSchedule', '시간표', 'Schedule', '時間割', '时间表', 'ตารางเวลา', 'Lịch làm việc', 'Horario'],
    ['permInfo', '기본 정보', 'Basic info', '基本情報', '基本信息', 'ข้อมูลพื้นฐาน', 'Thông tin cơ bản', 'Información básica'],
    ['permMenu', '섹션·품목', 'Sections & items', 'セクション・品目', '分区·项目', 'ส่วน·รายการ', 'Mục·hạng mục', 'Secciones·artículos'],
    ['permAria', '직원 권한', 'Staff permissions', 'スタッフ権限', '员工权限', 'สิทธิ์พนักงาน', 'Quyền nhân viên', 'Permisos de empleado'],
    ['delBtn', '삭제', 'Remove', '削除', '删除', 'ลบ', 'Xóa', 'Eliminar'],
    ['delAsk', '정말 삭제할까요? 삭제하면 바로 권한이 회수돼요', 'Remove this staff? Access is revoked right away', '本当に削除しますか？削除するとすぐ権限が取り消されます', '确定删除吗？删除后权限会立即收回', 'ลบจริงหรือไม่? ลบแล้วสิทธิ์จะถูกเพิกถอนทันที', 'Xóa thật không? Xóa xong quyền bị thu hồi ngay', '¿Eliminar? El acceso se revoca de inmediato'],
    ['delYes', '삭제', 'Remove', '削除', '删除', 'ลบ', 'Xóa', 'Eliminar'],
    ['delNo', '취소', 'Cancel', 'キャンセル', '取消', 'ยกเลิก', 'Hủy', 'Cancelar'],
    ['added', '직원을 등록했어요', 'Staff added', 'スタッフを登録しました', '已登记员工', 'ลงทะเบียนพนักงานแล้ว', 'Đã thêm nhân viên', 'Empleado añadido'],
    ['removed', '직원을 삭제했어요 · 권한을 바로 회수했어요', 'Staff removed · access revoked', 'スタッフを削除しました · 権限を取り消しました', '已删除员工 · 权限已收回', 'ลบพนักงานแล้ว · เพิกถอนสิทธิ์แล้ว', 'Đã xóa nhân viên · đã thu hồi quyền', 'Empleado eliminado · acceso revocado'],
    ['permSavedOn', '권한을 켰어요', 'Permission turned on', '権限をオンにしました', '已开启权限', 'เปิดสิทธิ์แล้ว', 'Đã bật quyền', 'Permiso activado'],
    ['permSavedOff', '권한을 껐어요', 'Permission turned off', '権限をオフにしました', '已关闭权限', 'ปิดสิทธิ์แล้ว', 'Đã tắt quyền', 'Permiso desactivado'],
    ['staffBadge', '직원으로 참여 중', 'Working as staff', 'スタッフとして参加中', '以员工身份参与中', 'เข้าร่วมในฐานะพนักงาน', 'Đang tham gia với tư cách nhân viên', 'Participando como empleado'],
    ['staffNoteFmt', '직원 권한 · {a} 편집이 켜져 있어요', 'Staff permission · {a} editing is on', 'スタッフ権限 · {a} 編集がオンです', '员工权限 · {a} 编辑已开启', 'สิทธิ์พนักงาน · แก้ไข{a}เปิดอยู่', 'Quyền nhân viên · đang bật sửa {a}', 'Permiso de empleado · edición de {a} activada'],
    ['lockTitle', '권한이 꺼져 있어요', 'Permission is off', '権限がオフです', '权限已关闭', 'สิทธิ์ถูกปิดอยู่', 'Quyền đang tắt', 'El permiso está desactivado'],
    ['lockBody', '사장님이 직원 권한에서 켜면 사용할 수 있어요', 'The owner can turn it on in staff permissions', 'オーナーがスタッフ権限でオンにすると使えます', '店主在员工权限中开启后即可使用', 'เจ้าของร้านเปิดในสิทธิ์พนักงานแล้วจะใช้ได้', 'Chủ cửa hàng bật trong quyền nhân viên là dùng được', 'El propietario puede activarlo en los permisos de empleado'],
    ['tabLockedTag', '권한 꺼짐', 'Off', '権限オフ', '权限关闭', 'ปิดสิทธิ์', 'Tắt quyền', 'Sin permiso'],
    ['hwLocked', '예약 응대 권한이 꺼져 있어요', 'Bookings permission is off', '予約対応の権限がオフです', '预约接待权限已关闭', 'สิทธิ์รับการจองถูกปิดอยู่', 'Quyền tiếp nhận đặt chỗ đang tắt', 'El permiso de reservas está desactivado'],
    ['errAccountNotFound', '등록된 계정을 찾을 수 없어요 (BeeChat ID 또는 구글 이메일 확인)', 'Account not found (check BeeChat ID or Google email)', '登録されたアカウントが見つかりません（BeeChat IDまたはGoogleメールを確認）', '找不到已注册的账号（请确认 BeeChat ID 或 Google 邮箱）', 'ไม่พบบัญชีที่ลงทะเบียน (ตรวจสอบ BeeChat ID หรืออีเมล Google)', 'Không tìm thấy tài khoản (kiểm tra BeeChat ID hoặc email Google)', 'Cuenta no encontrada (revisa BeeChat ID o correo de Google)'],
    ['errCannotAddOwner', '사장님 본인은 추가할 수 없어요', 'You cannot add yourself as staff', 'オーナー本人は追加できません', '不能添加店主本人', 'เพิ่มเจ้าของร้านเองไม่ได้', 'Không thể thêm chính chủ cửa hàng', 'No puedes añadirte a ti mismo'],
    ['errAlreadyStaff', '이미 등록된 직원이에요', 'This account is already staff', 'すでに登録されているスタッフです', '该账号已是登记员工', 'บัญชีนี้เป็นพนักงานอยู่แล้ว', 'Tài khoản này đã là nhân viên', 'Esta cuenta ya es empleado'],
    ['errStaffLimit', '직원은 최대 10명까지 등록할 수 있어요', 'Up to 10 staff can be added', 'スタッフは最大10名まで登録できます', '最多可登记 10 名员工', 'ลงทะเบียนพนักงานได้สูงสุด 10 คน', 'Có thể thêm tối đa 10 nhân viên', 'Se pueden añadir hasta 10 empleados'],
    ['errBadFields', '입력값을 확인해 주세요 · BeeChat ID 또는 이메일', 'Check the input · BeeChat ID or email', '入力内容を確認してください · BeeChat ID またはメール', '请检查输入 · BeeChat ID 或邮箱', 'ตรวจสอบข้อมูลที่กรอก · BeeChat ID หรืออีเมล', 'Kiểm tra lại thông tin · BeeChat ID hoặc email', 'Revisa lo ingresado · BeeChat ID o correo'],
    ['errRateLimited', '잠시 후 다시 시도해 주세요', 'Please try again shortly', 'しばらくしてからもう一度お試しください', '请稍后再试', 'กรุณาลองใหม่อีกครั้งภายหลัง', 'Vui lòng thử lại sau ít phút', 'Inténtalo de nuevo en unos momentos'],
    ['errPermissionDenied', '권한이 꺼져 있어요', 'Permission is off', '権限がオフです', '权限已关闭', 'สิทธิ์ถูกปิดอยู่', 'Quyền đang tắt', 'El permiso está desactivado'],
    ['errOwnerRequired', '사장님만 할 수 있어요', 'Only the owner can do this', 'オーナーだけができます', '只有店主可以做', 'เฉพาะเจ้าของร้านเท่านั้น', 'Chỉ chủ cửa hàng mới làm được', 'Solo el propietario puede hacerlo'],
    ['errUnauthorized', 'BeeChat 로그인이 필요해요', 'Please sign in to BeeChat', 'BeeChatのログインが必要です', '需要登录 BeeChat', 'กรุณาเข้าสู่ระบบ BeeChat', 'Cần đăng nhập BeeChat', 'Inicia sesión en BeeChat'],
    ['errStaffNotFound', '직원 정보를 찾을 수 없어요 · 목록을 새로 불러와 주세요', 'Staff not found · refresh the list', 'スタッフ情報が見つかりません · 一覧を読み込み直してください', '找不到员工信息 · 请重新加载列表', 'ไม่พบข้อมูลพนักงาน · โหลดรายการใหม่', 'Không tìm thấy nhân viên · hãy tải lại danh sách', 'Empleado no encontrado · recarga la lista'],
    ['errNotFound', '가게를 찾을 수 없어요', 'Shop not found', '店舗が見つかりません', '找不到店铺', 'ไม่พบร้าน', 'Không tìm thấy cửa hàng', 'Tienda no encontrada'],
    ['errNetwork', '인터넷 연결을 확인해 주세요', 'Check your internet connection', 'インターネット接続を確認してください', '请检查网络连接', 'ตรวจสอบการเชื่อมต่ออินเทอร์เน็ต', 'Kiểm tra kết nối mạng', 'Revisa tu conexión a internet'],
    ['errGeneric', '처리하지 못했어요 · 잠시 후 다시 시도해 주세요', 'Could not complete · please try again shortly', '処理できませんでした · しばらくしてからもう一度お試しください', '处理失败 · 请稍后再试', 'ดำเนินการไม่สำเร็จ · กรุณาลองใหม่อีกครั้ง', 'Không xử lý được · vui lòng thử lại sau', 'No se pudo completar · inténtalo de nuevo']
  ];
  var T = {};
  (function () { for (var i = 0; i < K.length; i++) { var r = K[i]; T[r[0]] = { ko: r[1], en: r[2], ja: r[3], zh: r[4], th: r[5], vi: r[6], es: r[7] }; } })();
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  function lang() {
    var l = 'ko';
    try { l = String((typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); } catch (e) { }
    if (l.indexOf('zh') === 0) l = 'zh';
    if (LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function t(k) { var row = T[k]; if (!row) return String(k); return String(row[lang()] || row.en || row.ko || k); }
  function tf(k, a, b) {
    var s = t(k);
    if (a !== undefined) s = s.replace('{a}', String(a));
    if (b !== undefined) s = s.replace('{b}', String(b));
    return s;
  }

  /* ------------------------------------------------------------------ *
   *  기본 유틸
   * ------------------------------------------------------------------ */
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function enc(x) { return encodeURIComponent(String(x == null ? '' : x)); }
  function toast(m) {
    try { if (typeof window.jb397Toast === 'function') { window.jb397Toast(m); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e2) { }
    try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e3) { }
  }
  function J381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function OState() { try { var j = J381(); return (j && j.owner && j.owner.state) ? j.owner.state() : null; } catch (e) { return null; } }
  function docEl() { try { return document.documentElement; } catch (e) { return null; } }
  function hasCls(e, c) { try { return !!(e && e.classList && e.classList.contains(c)); } catch (e0) { return false; } }
  function addCls(e, c) { try { if (e && e.classList && !e.classList.contains(c)) e.classList.add(c); } catch (e0) { } }
  function remCls(e, c) { try { if (e && e.classList && e.classList.contains(c)) e.classList.remove(c); } catch (e0) { } }

  /* ------------------------------------------------------------------ *
   *  역할 · 권한 (v381 · v389 · v401 공용)
   * ------------------------------------------------------------------ */
  function currentShop() {
    var O = OState();
    if (!O) return null;
    if (O.shop) return O.shop;
    if (O.shops && O.shops.length) return O.shops[0];
    return null;
  }
  function isServerStaff() { var s = currentShop(); return !!(s && String(s.role || '') === 'staff'); }
  function permOf(key, shop) {
    shop = shop || currentShop();
    if (!shop || String(shop.role || '') !== 'staff') return true;
    var p = shop.perms || {};
    if (typeof p[key] === 'boolean') return p[key];
    return !!DEFAULT_PERMS[key];
  }
  function blocked(key) { return isServerStaff() && !permOf(key); }
  function tabPermKey(tab) { return tab === 'sections' ? 'menu' : (tab === 'schedule' ? 'schedule' : (tab === 'inbox' ? 'bookings' : 'info')); }
  function permLabel(key) { return t(PERM_LABEL_KEY[key] || 'permInfo'); }

  /* 잠금 패널 / 직원 안내 (v381 renderOwner 가 사용) */
  function lockPanelHtml(tab) {
    var key = tabPermKey(tab);
    return '<div class="v401LockPanel" id="v401LockPanel" data-perm="' + esc(key) + '" role="status">' +
      '<b>' + esc(t('lockTitle')) + '</b>' +
      '<span>' + esc(t('lockBody')) + ' · ' + esc(permLabel(key)) + '</span>' +
      '</div>';
  }
  function staffNoteHtml(tab) {
    var key = tabPermKey(tab);
    return '<div class="v401StaffNote" id="v401StaffNote">' + esc(tf('staffNoteFmt', permLabel(key))) + '</div>';
  }

  /* ------------------------------------------------------------------ *
   *  API — 직원 관리 4종 (v88 계약) + 403 중앙 매핑
   * ------------------------------------------------------------------ */
  function apiBase() {
    try { var j = J381(); if (j && j.API_BASE) return String(j.API_BASE).replace(/\/+$/, ''); } catch (e0) { }
    return API_BASE;
  }
  function sessionToken() {
    try { if (window.JB_CH3_SESSION) return String(window.JB_CH3_SESSION); } catch (e0) { }
    try { return String(localStorage.getItem('jb_ch3_session') || localStorage.getItem('jb_ch3_session_v1') || ''); } catch (e1) { return ''; }
  }
  function appToken() {
    try { if (window.JB_APP_TOKEN) return String(window.JB_APP_TOKEN); } catch (e0) { }
    try { if (window.AndroidBridge && typeof window.AndroidBridge.appToken === 'function') return String(window.AndroidBridge.appToken() || ''); } catch (e1) { }
    return '';
  }
  function apiFetch(method, path, body) {
    if (typeof fetch !== 'function') return Promise.resolve({ ok: false, status: 0, error: 'network' });
    var tk = sessionToken();
    if (!tk) return Promise.resolve({ ok: false, status: 401, error: 'unauthorized' });
    var headers = { 'Accept': 'application/json' };
    if (body !== undefined) headers['Content-Type'] = 'application/json';
    headers['Authorization'] = 'Bearer ' + tk;
    var at = appToken(); if (at) headers['X-JB-App-Token'] = at;
    try {
      return fetch(apiBase() + path, { method: method, headers: headers, body: body === undefined ? undefined : JSON.stringify(body) }).then(function (res) {
        var st = (res && res.status) || 0;
        return res.text().then(function (tx) {
          var j = null; try { j = tx ? JSON.parse(tx) : null; } catch (e0) { j = null; }
          if (st >= 200 && st < 300 && (!j || j.ok !== false)) return { ok: true, status: st, data: j || {} };
          return {
            ok: false, status: st, error: (j && j.error) || ('http_' + st),
            field: (j && j.field) || '', permission: (j && j.permission) || '',
            limit: (j && j.limit) || 0, message: (j && j.message) || '', data: j || null
          };
        }, function () { return { ok: false, status: st, error: 'http_' + st }; });
      }, function () { return { ok: false, status: 0, error: 'network' }; });
    } catch (e1) { return Promise.resolve({ ok: false, status: 0, error: 'network' }); }
  }
  var API = {
    list: function (shopId) { return apiFetch('GET', '/owner/shops/' + enc(shopId) + '/staff'); },
    add: function (shopId, identifier) { return apiFetch('POST', '/owner/shops/' + enc(shopId) + '/staff', { identifier: String(identifier == null ? '' : identifier).trim() }); },
    patchPerms: function (shopId, acctId, perms) { return apiFetch('PATCH', '/owner/shops/' + enc(shopId) + '/staff/' + enc(acctId), { perms: perms }); },
    remove: function (shopId, acctId) { return apiFetch('DELETE', '/owner/shops/' + enc(shopId) + '/staff/' + enc(acctId)); }
  };
  /* 403 · 404 · 400 · 409 · 429 중앙 매핑 */
  function errMsg(r) {
    if (!r) return t('errNetwork');
    var e = String(r.error || '');
    if (e === 'account_not_found') return t('errAccountNotFound');
    if (e === 'cannot_add_owner') return t('errCannotAddOwner');
    if (e === 'already_staff') return t('errAlreadyStaff');
    if (e === 'staff_limit_reached') return t('errStaffLimit');
    if (e === 'bad_fields') return t('errBadFields');
    if (e === 'rate_limited') return t('errRateLimited');
    if (e === 'permission_denied') return t('errPermissionDenied');
    if (e === 'owner_required') return t('errOwnerRequired');
    if (e === 'staff_not_found') return t('errStaffNotFound');
    if (e === 'not_found') return t('errNotFound');
    if (e === 'unauthorized' || r.status === 401) return t('errUnauthorized');
    if (e === 'network' || r.status === 0) return t('errNetwork');
    return t('errGeneric');
  }

  /* ------------------------------------------------------------------ *
   *  상태
   * ------------------------------------------------------------------ */
  var S = {
    open: false, shopId: '', loading: false, busy: false, addBusy: false,
    count: 0, limit: MAX_STAFF, staff: [], loadedOnce: false,
    err: '', msg: '', msgKind: 'ok', delAsk: '', permBusy: '',
    tabUserPick: false, lastShopKey: '', started: false, autoClick: false
  };

  /* ------------------------------------------------------------------ *
   *  CSS
   * ------------------------------------------------------------------ */
  function injectCss() {
    try {
      if (el('v401StaffCss')) return;
      var st = document.createElement('style'); st.id = 'v401StaffCss';
      st.textContent =
        /* 오너 모드 입구 · 직원 배지 · 잠금 패널 */
        '#v381OwnerModal .v381OwnerBar.v401BarWrap{flex-wrap:wrap}' +
        '.v401StaffEntry{margin-top:0!important;display:inline-flex;align-items:center;gap:4px;border-color:#B45309!important;background:#FFF7DB;color:#7C4A03!important}' +
        'html[data-theme="dark"] .v401StaffEntry{background:#3B2A05;color:#FDE68A!important;border-color:#FBBF24!important}' +
        '.v401StaffEntry .v401EntryCnt{font-weight:900;opacity:.85}' +
        '.v401StaffBadge{flex:none;display:inline-flex;align-items:center;height:24px;padding:0 8px;border-radius:999px;border:1.5px solid #2563EB;background:#DBEAFE;color:#1D4ED8;font-size:11px;font-weight:900;white-space:nowrap}' +
        'html[data-theme="dark"] .v401StaffBadge{background:#1E3A8A;color:#BFDBFE;border-color:#60A5FA}' +
        '.v401StaffNote{margin:0 0 8px;padding:8px 11px;border-radius:12px;border:1.5px solid #2563EB;background:rgba(37,99,235,.08);color:#1D4ED8;font-size:12.5px;font-weight:800;line-height:1.45;word-break:keep-all}' +
        'html[data-theme="dark"] .v401StaffNote{background:#172554;color:#BFDBFE}' +
        '.v401LockPanel{margin:0 0 10px;padding:22px 14px;border-radius:16px;border:1.5px dashed #9CA3AF;background:rgba(128,128,128,.06);display:flex;flex-direction:column;align-items:center;gap:6px;text-align:center}' +
        '.v401LockPanel b{font-size:15px;font-weight:900;color:#111318}' +
        'html[data-theme="dark"] .v401LockPanel b{color:#F2F4F8}' +
        '.v401LockPanel span{font-size:12.5px;font-weight:700;line-height:1.5;color:#5B6472;word-break:keep-all}' +
        'html[data-theme="dark"] .v401LockPanel span{color:#B7BFCC}' +
        '.v381Tab.v401TabLocked{opacity:.62}' +
        '.v381Tab .v401TabTag{display:inline-block;margin-left:4px;padding:1px 5px;border-radius:999px;background:#E5E7EB;color:#4B5563;font-style:normal;font-size:9.5px;font-weight:900;line-height:1.4;vertical-align:1px}' +
        'html[data-theme="dark"] .v381Tab .v401TabTag{background:#374151;color:#D1D5DB}' +
        /* 직원 관리 시트 */
        '.v401Ov{position:fixed;inset:0;z-index:100080;background:rgba(12,14,18,.55);display:flex;align-items:flex-end;justify-content:center;padding:0;box-sizing:border-box;font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        '.v401Ov[hidden]{display:none!important}' +
        '.v401Card{width:100%;max-width:480px;max-height:88dvh;overflow-y:auto;background:#fff;color:#111318;border-radius:20px 20px 0 0;padding:14px 14px calc(18px + env(safe-area-inset-bottom,0px));box-sizing:border-box;display:flex;flex-direction:column;gap:8px;box-shadow:0 -8px 30px rgba(0,0,0,.28)}' +
        'html[data-theme="dark"] .v401Card{background:#1C2028;color:#F2F4F8}' +
        '.v401Card *{box-sizing:border-box}' +
        '.v401Head{display:flex;align-items:center;justify-content:space-between;gap:8px}' +
        '.v401Head b{font-size:17px;font-weight:900}' +
        '.v401X{width:36px;height:36px;min-width:36px;border:0;border-radius:10px;background:rgba(128,128,128,.14);color:inherit;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
        '.v401Sub{margin:0;font-size:12.5px;font-weight:700;line-height:1.5;color:#5B6472;word-break:keep-all}' +
        'html[data-theme="dark"] .v401Sub{color:#B7BFCC}' +
        '.v401Count{font-size:13px;font-weight:900;color:#B45309}' +
        'html[data-theme="dark"] .v401Count{color:#FCD34D}' +
        '.v401AddRow{display:flex;gap:6px}' +
        '.v401AddRow input{flex:1 1 auto;min-width:0;min-height:44px;padding:0 12px;border-radius:12px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:14px;font-weight:700}' +
        '.v401AddRow input:disabled{opacity:.5}' +
        '.v401AddBtn{flex:none;min-height:44px;padding:0 16px;border-radius:12px;border:0;background:linear-gradient(135deg,#FFD43B,#F59E0B);color:#2B1D00;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        '.v401AddBtn:disabled{opacity:.45;cursor:not-allowed}' +
        '.v401LimitNote{font-size:12px;font-weight:800;color:#B91C1C}' +
        'html[data-theme="dark"] .v401LimitNote{color:#FCA5A5}' +
        '.v401Err{padding:8px 10px;border-radius:10px;background:#FEE2E2;color:#991B1B;font-size:12.5px;font-weight:800;line-height:1.45;word-break:keep-all}' +
        'html[data-theme="dark"] .v401Err{background:#450a0a;color:#FCA5A5}' +
        '.v401Msg{padding:8px 10px;border-radius:10px;background:#DCFCE7;color:#166534;font-size:12.5px;font-weight:800;line-height:1.45;word-break:keep-all}' +
        'html[data-theme="dark"] .v401Msg{background:#14532d;color:#BBF7D0}' +
        '.v401List{display:flex;flex-direction:column;gap:8px}' +
        '.v401Empty{padding:16px 8px;text-align:center;font-size:12.5px;font-weight:800;color:#6B7280}' +
        'html[data-theme="dark"] .v401Empty{color:#94a3b8}' +
        '.v401StaffRow{border:1.5px solid rgba(128,128,128,.3);border-radius:14px;padding:10px 11px;background:rgba(128,128,128,.05);display:flex;flex-direction:column;gap:7px}' +
        '.v401StaffTop{display:flex;flex-direction:column;gap:1px;min-width:0}' +
        '.v401StaffName{font-size:14px;font-weight:900;line-height:1.3;word-break:break-all}' +
        '.v401StaffWho{font-size:11.5px;font-weight:700;color:#5B6472;line-height:1.4;word-break:break-all}' +
        'html[data-theme="dark"] .v401StaffWho{color:#B7BFCC}' +
        '.v401PermGrid{display:grid;grid-template-columns:1fr 1fr;gap:5px}' +
        '.v401PermToggle{display:flex;align-items:center;gap:6px;min-height:38px;padding:0 9px;border-radius:11px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;text-align:left;white-space:nowrap}' +
        '.v401PermToggle .v401PermDot{flex:none;width:12px;height:12px;border-radius:50%;background:#9CA3AF;box-shadow:inset 0 0 0 2px rgba(255,255,255,.55)}' +
        '.v401PermToggle.on{border-color:#16A34A;background:rgba(22,163,74,.1);color:#166534}' +
        'html[data-theme="dark"] .v401PermToggle.on{color:#86EFAC}' +
        '.v401PermToggle.on .v401PermDot{background:#16A34A}' +
        '.v401PermToggle.busy{opacity:.55}' +
        '.v401PermTxt{min-width:0;overflow:hidden;text-overflow:ellipsis}' +
        '.v401RowFoot{display:flex;justify-content:flex-end}' +
        '.v401DelBtn{min-height:32px;padding:0 10px;border-radius:9px;border:1.5px solid #DC2626;background:transparent;color:#DC2626;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] .v401DelBtn{color:#FCA5A5;border-color:#F87171}' +
        '.v401DelConfirm{display:flex;flex-direction:column;gap:6px;padding:9px 10px;border-radius:11px;border:1.5px solid #FCA5A5;background:#FEF2F2;color:#991B1B;font-size:12px;font-weight:800;line-height:1.45;word-break:keep-all}' +
        'html[data-theme="dark"] .v401DelConfirm{background:#2A0F0F;color:#FCA5A5;border-color:#7F1D1D}' +
        '.v401DelBtns{display:flex;gap:6px}' +
        '.v401DelBtns button{flex:1 1 0;min-height:36px;border-radius:10px;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        '.v401DelNo{border:1.5px solid rgba(128,128,128,.45);background:transparent;color:inherit}' +
        '.v401DelYes{border:0;background:#DC2626;color:#fff}' +
        /* 직원 계정 — 예약 응대 권한 꺼짐: 예약 현황·예약 대화 입구 숨김 */
        'html.v401NoBookings #v389OpenWinBtn,html.v401NoBookings #v389Win,html.v401NoBookings #v389Pill,html.v401NoBookings #v400HwReserveBtn,html.v401NoBookings #v400HwChatBtn,html.v401NoBookings #v400HwList,html.v401NoBookings #v400HwSum,html.v401NoBookings .v400HwEmpty{display:none!important}' +
        '.v401HwLockNote{margin:4px 0 2px;padding:8px 9px;border-radius:10px;border:1.5px dashed #9CA3AF;background:rgba(128,128,128,.08);font-size:11.5px;font-weight:800;line-height:1.45;color:#5B6472;word-break:keep-all}' +
        'html[data-theme="dark"] .v401HwLockNote{color:#B7BFCC}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* ------------------------------------------------------------------ *
   *  직원 관리 시트 (오너 전용)
   * ------------------------------------------------------------------ */
  function ensureModal() {
    var m = el('v401StaffModal');
    if (m) return m;
    m = document.createElement('div');
    m.id = 'v401StaffModal'; m.className = 'v401Ov'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true'); m.setAttribute('aria-label', t('title'));
    m.innerHTML = '<div class="v401Card" id="v401StaffCard" role="document">' +
      '<div class="v401Head"><b id="v401StaffTitle">' + esc(t('title')) + '</b><button type="button" class="v401X" id="v401StaffClose" data-v401-act="staffClose" aria-label="닫기">✕</button></div>' +
      '<p class="v401Sub" id="v401StaffSub">' + esc(t('sub')) + '</p>' +
      '<div class="v401Count" id="v401StaffCount"></div>' +
      '<div class="v401AddRow">' +
      '<input type="text" id="v401StaffInput" maxlength="120" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="' + esc(t('inputPh')) + '" aria-label="' + esc(t('inputPh')) + '">' +
      '<button type="button" class="v401AddBtn" id="v401StaffAddBtn" data-v401-act="staffAdd">' + esc(t('addBtn')) + '</button>' +
      '</div>' +
      '<div class="v401LimitNote" id="v401StaffLimitNote" hidden>' + esc(t('limitNote')) + '</div>' +
      '<div class="v401Err" id="v401StaffErr" role="alert" hidden></div>' +
      '<div class="v401Msg" id="v401StaffMsg" role="status" hidden></div>' +
      '<div class="v401List" id="v401StaffList"></div>' +
      '</div>';
    (document.body || document.documentElement).appendChild(m);
    try {
      m.addEventListener('click', function (ev) { try { if (ev && ev.target === m) closeStaff(); } catch (e0) { } }, false);
      var inp = el('v401StaffInput');
      if (inp) inp.addEventListener('keydown', function (ev) { try { if (ev && ev.key === 'Enter') { ev.preventDefault(); addStaff(); } } catch (e1) { } }, false);
    } catch (e2) { }
    return m;
  }
  function permsOfMember(m) {
    var p = (m && m.perms) || {}; var o = {};
    for (var i = 0; i < PERM_KEYS.length; i++) { var k = PERM_KEYS[i]; o[k] = (typeof p[k] === 'boolean') ? p[k] : !!DEFAULT_PERMS[k]; }
    return o;
  }
  function memberName(m) {
    var n = String((m && (m.name || '')) || '').trim();
    if (n) return n;
    if (m && m.handle) return '@' + String(m.handle);
    if (m && m.email) return String(m.email);
    return String((m && m.acctId) || '직원');
  }
  function memberSub(m) {
    var a = [];
    if (m && m.handle) a.push('@' + String(m.handle));
    if (m && m.email) a.push(String(m.email));
    if (!a.length && m && m.acctId) a.push(String(m.acctId));
    return a.join(' · ');
  }
  function rowHtml(m, idx) {
    var acctRaw = String((m && m.acctId) || '');
    var acct = esc(acctRaw);
    var pm = permsOfMember(m);
    var h = '<div class="v401StaffRow" data-acct="' + acct + '" data-idx="' + idx + '">';
    h += '<div class="v401StaffTop"><b class="v401StaffName">' + esc(memberName(m)) + '</b><span class="v401StaffWho">' + esc(memberSub(m)) + '</span></div>';
    h += '<div class="v401PermGrid" role="group" aria-label="' + esc(t('permAria')) + '">';
    for (var i = 0; i < PERM_KEYS.length; i++) {
      var k = PERM_KEYS[i]; var on = !!pm[k];
      var busy = (S.permBusy === acctRaw + '|' + k);
      h += '<button type="button" class="v401PermToggle' + (on ? ' on' : '') + (busy ? ' busy' : '') + '" role="switch" aria-checked="' + (on ? 'true' : 'false') + '" data-v401-act="permToggle" data-acct="' + acct + '" data-perm="' + k + '"' + (S.busy || busy ? ' disabled' : '') + '>' +
        '<span class="v401PermDot" aria-hidden="true"></span><span class="v401PermTxt">' + esc(permLabel(k)) + '</span></button>';
    }
    h += '</div>';
    h += '<div class="v401RowFoot"><button type="button" class="v401DelBtn" data-v401-act="staffDelAsk" data-acct="' + acct + '">' + esc(t('delBtn')) + '</button></div>';
    if (S.delAsk && S.delAsk === acctRaw) {
      h += '<div class="v401DelConfirm" data-acct="' + acct + '"><span>' + esc(t('delAsk')) + '</span>' +
        '<div class="v401DelBtns">' +
        '<button type="button" class="v401DelNo" data-v401-act="staffDelCancel">' + esc(t('delNo')) + '</button>' +
        '<button type="button" class="v401DelYes" data-v401-act="staffDelGo" data-acct="' + acct + '">' + esc(t('delYes')) + '</button>' +
        '</div></div>';
    }
    h += '</div>';
    return h;
  }
  function renderModal() {
    var m = el('v401StaffModal'); if (!m) return;
    var ttl = el('v401StaffTitle'); if (ttl) ttl.textContent = t('title');
    var sub = el('v401StaffSub'); if (sub) sub.textContent = t('sub');
    var cnt = el('v401StaffCount'); if (cnt) cnt.textContent = tf('countFmt', S.count, S.limit);
    var inp = el('v401StaffInput'); if (inp) { inp.placeholder = t('inputPh'); inp.disabled = (S.count >= S.limit) || S.addBusy; }
    var addB = el('v401StaffAddBtn');
    if (addB) { addB.textContent = S.addBusy ? t('adding') : t('addBtn'); addB.disabled = (S.count >= S.limit) || S.addBusy; }
    var ln = el('v401StaffLimitNote'); if (ln) { ln.textContent = t('limitNote'); ln.hidden = !(S.count >= S.limit); }
    var er = el('v401StaffErr'); if (er) { er.textContent = S.err || ''; er.hidden = !S.err; }
    var ms = el('v401StaffMsg'); if (ms) { ms.textContent = S.msg || ''; ms.hidden = !S.msg; }
    var list = el('v401StaffList'); if (!list) return;
    if (S.loading) { list.innerHTML = '<div class="v401Empty" id="v401StaffLoading">' + esc(t('loading')) + '</div>'; return; }
    if (!S.staff.length) { list.innerHTML = '<div class="v401Empty" id="v401StaffEmpty">' + esc(t('empty')) + '</div>'; return; }
    var h = '';
    for (var i = 0; i < S.staff.length; i++) h += rowHtml(S.staff[i], i);
    list.innerHTML = h;
  }
  function updateEntryCount() {
    try {
      var c = el('v401StaffEntryCnt'); if (!c) return;
      var O = OState(); var shop = O && O.shop;
      var n = -1;
      if (shop && String(shop.shopId) === String(S.shopId) && S.loadedOnce) n = S.count;
      else if (shop && typeof shop.staffCount === 'number') n = shop.staffCount;
      c.textContent = (n >= 0) ? (' ' + n + '/' + MAX_STAFF) : '';
    } catch (e) { }
  }
  function applyListData(d) {
    d = d || {};
    if (Array.isArray(d.staff)) S.staff = d.staff.slice();
    else if (d.member && d.member.acctId) {
      var rep = false;
      for (var i = 0; i < S.staff.length; i++) if (String(S.staff[i].acctId) === String(d.member.acctId)) { S.staff[i] = d.member; rep = true; }
      if (!rep) S.staff.push(d.member);
    }
    if (d.removedAcctId) {
      var out = [];
      for (var j = 0; j < S.staff.length; j++) if (String(S.staff[j].acctId) !== String(d.removedAcctId)) out.push(S.staff[j]);
      S.staff = out;
    } else if (!Array.isArray(d.staff) && d.count === undefined) {
      /* 목록이 안 왔으면 member 만으로 길이 맞춤 */
    }
    if (typeof d.count === 'number') S.count = d.count; else S.count = S.staff.length;
    if (typeof d.limit === 'number' && d.limit > 0) S.limit = d.limit;
    S.loadedOnce = true;
    try {
      var O = OState();
      if (O && O.shop && String(O.shop.shopId) === String(S.shopId)) {
        O.shop.staffCount = S.count;
        var arr = O.shops || [];
        for (var s = 0; s < arr.length; s++) if (arr[s] && String(arr[s].shopId) === String(S.shopId)) arr[s].staffCount = S.count;
      }
    } catch (e0) { }
    updateEntryCount();
  }
  function reloadStaff(silent) {
    var sid = S.shopId; if (!sid) return;
    S.loading = !silent;
    if (!silent) renderModal();
    API.list(sid).then(function (r) {
      if (sid !== S.shopId) return;
      S.loading = false;
      if (r && r.ok && r.data) {
        applyListData(r.data);
        S.err = '';
      } else {
        if (!r || r.status !== 401) S.err = errMsg(r);
      }
      renderModal();
    }, function () { S.loading = false; S.err = errMsg(null); renderModal(); });
  }
  function openStaff() {
    var shop = currentShop();
    if (!shop || String(shop.role || '') === 'staff' || String((OState() || {}).role || 'owner') === 'staff') { toast(t('errOwnerRequired')); return false; }
    S.shopId = String(shop.shopId || '');
    S.open = true; S.loading = true; S.busy = false; S.addBusy = false; S.delAsk = ''; S.err = ''; S.msg = ''; S.msgKind = 'ok';
    S.staff = []; S.count = (typeof shop.staffCount === 'number') ? shop.staffCount : 0; S.limit = MAX_STAFF; S.loadedOnce = false;
    var m = ensureModal(); m.hidden = false;
    renderModal();
    reloadStaff(false);
    return true;
  }
  function closeStaff() {
    S.open = false; S.delAsk = ''; S.busy = false; S.addBusy = false; S.permBusy = '';
    var m = el('v401StaffModal'); if (m) m.hidden = true;
    return true;
  }
  function addStaff() {
    if (!S.open || S.addBusy) return false;
    var inp = el('v401StaffInput');
    var idt = inp ? String(inp.value || '').trim() : '';
    if (!idt) { S.err = t('errBadFields'); S.msg = ''; renderModal(); return false; }
    if (S.count >= S.limit) { S.err = t('errStaffLimit'); S.msg = ''; renderModal(); return false; }
    S.addBusy = true; S.err = ''; S.msg = ''; renderModal();
    var sid = S.shopId;
    API.add(sid, idt).then(function (r) {
      S.addBusy = false;
      if (sid !== S.shopId) return;
      if (r && r.ok && r.data) {
        applyListData(r.data);
        S.err = '';
        var mem = r.data.member || {};
        S.msg = t('added') + (mem.name || mem.handle || mem.email ? (' · ' + memberName(mem)) : '');
        S.msgKind = 'ok';
        renderModal();
        toast(t('added'));
        var i2 = el('v401StaffInput'); if (i2) i2.value = '';
      } else {
        S.msg = '';
        S.err = errMsg(r);
        renderModal();
        toast(S.err);
      }
    }, function () {
      S.addBusy = false; S.msg = ''; S.err = errMsg(null); renderModal(); toast(S.err);
    });
    return true;
  }
  function togglePerm(acctId, key) {
    acctId = String(acctId || '');
    if (!acctId || PERM_KEYS.indexOf(key) < 0 || S.busy || S.permBusy) return false;
    var mem = null;
    for (var i = 0; i < S.staff.length; i++) if (String(S.staff[i].acctId) === acctId) mem = S.staff[i];
    if (!mem) return false;
    var cur = permsOfMember(mem);
    var next = !cur[key];
    S.permBusy = acctId + '|' + key; S.err = ''; S.msg = '';
    renderModal();
    var sid = S.shopId;
    var patch = {}; patch[key] = next;
    API.patchPerms(sid, acctId, patch).then(function (r) {
      S.permBusy = '';
      if (sid !== S.shopId) return;
      if (r && r.ok && r.data) {
        applyListData(r.data);
        S.err = '';
        S.msg = next ? t('permSavedOn') : t('permSavedOff');
        S.msgKind = 'ok';
        renderModal();
        toast(S.msg);
      } else {
        S.msg = '';
        S.err = errMsg(r);
        renderModal();
        toast(S.err);
      }
    }, function () { S.permBusy = ''; S.msg = ''; S.err = errMsg(null); renderModal(); toast(S.err); });
    return true;
  }
  function askDel(acctId) {
    S.delAsk = String(acctId || ''); S.err = ''; S.msg = '';
    renderModal(); return true;
  }
  function cancelDel() { S.delAsk = ''; renderModal(); return true; }
  function delStaff(acctId) {
    acctId = String(acctId || '');
    if (!acctId || S.busy) return false;
    S.busy = true; S.delAsk = ''; S.err = ''; S.msg = ''; renderModal();
    var sid = S.shopId;
    API.remove(sid, acctId).then(function (r) {
      S.busy = false;
      if (sid !== S.shopId) return;
      if (r && r.ok && r.data) {
        applyListData(r.data);
        S.err = ''; S.msg = t('removed'); S.msgKind = 'ok';
        renderModal(); toast(t('removed'));
      } else {
        S.msg = ''; S.err = errMsg(r); renderModal(); toast(S.err);
      }
    }, function () { S.busy = false; S.msg = ''; S.err = errMsg(null); renderModal(); toast(S.err); });
    return true;
  }

  /* ------------------------------------------------------------------ *
   *  직원 계정 저장 — 반드시 PATCH /owner/shop (그룹 1개씩 · PUT 금지)
   * ------------------------------------------------------------------ */
  function staffSave(body) {
    body = body || {};
    var O = OState(); var shop = (O && O.shop) || null;
    var sid = String(body.shopId || (shop && shop.shopId) || '');
    if (!sid) return Promise.resolve({ ok: false, status: 400, error: 'bad_fields', field: 'shopId' });
    var tab = String((O && O.tab) || 'basic');
    var grp = tab === 'sections' ? 'menu' : (tab === 'schedule' ? 'schedule' : 'info');
    if (!permOf(grp, shop)) {
      var m0 = t('errPermissionDenied');
      try { toast(m0); } catch (e0) { }
      return Promise.resolve({ ok: false, status: 403, error: 'permission_denied', permission: grp, message: m0 });
    }
    var payload = { shopId: sid };
    if (grp === 'menu') {
      payload.sections = body.sections || [];
    } else if (grp === 'schedule') {
      if (body.closedDates !== undefined) payload.closedDates = body.closedDates || [];
      if (body.allDayUnlimited !== undefined) payload.allDayUnlimited = body.allDayUnlimited === true;
    } else {
      for (var i = 0; i < INFO_FIELDS.length; i++) { var k = INFO_FIELDS[i]; if (body[k] !== undefined) payload[k] = body[k]; }
    }
    return apiFetch('PATCH', '/owner/shop', payload).then(function (r) {
      if (r && r.ok) {
        var d = r.data || {};
        var sh = (d.shop && typeof d.shop === 'object') ? d.shop : {};
        if (!sh.shopId) sh.shopId = sid;
        if (!sh.role && shop && shop.role) sh.role = shop.role;
        if (!sh.perms && shop && shop.perms) sh.perms = shop.perms;
        if (sh.closedDates === undefined && d.closedDates !== undefined) sh.closedDates = d.closedDates;
        if (sh.cover === undefined && d.cover !== undefined) sh.cover = d.cover;
        if (sh.status === undefined && d.status !== undefined) sh.status = d.status;
        return { ok: true, shop: sh, status: r.status, live: true };
      }
      var msg = errMsg(r);
      try { toast(msg); } catch (e1) { }
      return {
        ok: false, status: (r && r.status) || 0, error: (r && r.error) || 'network',
        permission: (r && r.permission) || grp, field: (r && r.field) || '', message: msg, detail: msg
      };
    }, function () {
      var msg2 = t('errNetwork');
      try { toast(msg2); } catch (e2) { }
      return { ok: false, status: 0, error: 'network', permission: grp, message: msg2, detail: msg2 };
    });
  }

  /* ------------------------------------------------------------------ *
   *  오너 모드 렌더 직후(v381 renderOwner) — 입구 추가 / 직원 화면 꾸미기
   * ------------------------------------------------------------------ */
  function ensureStaffEntry(O) {
    try {
      var bar = qs('#v381OwnerModal .v381OwnerBar'); if (!bar) return;
      var b = el('v401StaffEntry');
      if (!b) {
        b = document.createElement('button');
        b.type = 'button'; b.id = 'v401StaffEntry'; b.className = 'v381BtnSm v401StaffEntry';
        b.setAttribute('data-v401-act', 'staffOpen');
        b.innerHTML = '<span>' + esc(t('entry')) + '</span><span class="v401EntryCnt" id="v401StaffEntryCnt"></span>';
        bar.appendChild(b);
        addCls(bar, 'v401BarWrap');
      }
      var shop = O.shop || {};
      if (String(S.shopId) !== String(shop.shopId || '')) { S.shopId = String(shop.shopId || ''); S.loadedOnce = false; S.count = (typeof shop.staffCount === 'number') ? shop.staffCount : 0; }
      updateEntryCount();
    } catch (e) { }
  }
  function clearStaffClasses() {
    var de = docEl(); if (de) { remCls(de, 'v401StaffMode'); remCls(de, 'v401NoBookings'); }
    var b = el('v401StaffEntry'); if (b && b.parentNode && String((OState() || {}).shop && (OState().shop.role || '')) === 'staff') b.parentNode.removeChild(b);
  }
  function applyStaffView(O, shop) {
    var de = docEl();
    if (de) { addCls(de, 'v401StaffMode'); if (permOf('bookings', shop)) remCls(de, 'v401NoBookings'); else addCls(de, 'v401NoBookings'); }
    /* 탭 잠금 표시 */
    var tabs = qsa('#v393OwnerTabs .v381Tab');
    for (var i = 0; i < tabs.length; i++) {
      var tb = tabs[i]; var key = String(tb.getAttribute('data-tab') || 'basic');
      var locked = (key === 'basic') ? !permOf('info', shop) : ((key === 'sections') ? !permOf('menu', shop) : ((key === 'schedule') ? !permOf('schedule', shop) : false));
      if (locked) {
        addCls(tb, 'v401TabLocked'); tb.setAttribute('aria-disabled', 'true');
        if (!qs('.v401TabTag', tb)) { var em = document.createElement('em'); em.className = 'v401TabTag'; em.textContent = t('tabLockedTag'); tb.appendChild(em); }
      } else {
        remCls(tb, 'v401TabLocked'); tb.removeAttribute('aria-disabled');
        var tg = qs('.v401TabTag', tb); if (tg && tg.parentNode) tg.parentNode.removeChild(tg);
      }
    }
    /* 처음 들어올 때(또는 가게가 바뀔 때) 잠긴 탭에 있으면 허용된 첫 탭으로 */
    var shopKey = String(shop.shopId || '') + '|' + String((O.form && O.form.shopId) || '');
    if (shopKey !== S.lastShopKey) { S.lastShopKey = shopKey; S.tabUserPick = false; }
    if (!S.tabUserPick) {
      var cur = String(O.tab || 'basic');
      var curLocked = (cur === 'basic') ? !permOf('info', shop) : ((cur === 'sections') ? !permOf('menu', shop) : ((cur === 'schedule') ? !permOf('schedule', shop) : false));
      if (curLocked) {
        var order = ['schedule', 'basic', 'sections'];
        var first = '';
        for (var j = 0; j < order.length; j++) {
          var k2 = order[j];
          var ok2 = (k2 === 'basic') ? permOf('info', shop) : ((k2 === 'sections') ? permOf('menu', shop) : permOf('schedule', shop));
          if (ok2) { first = k2; break; }
        }
        if (first && first !== cur) {
          /* 탭 버튼 클릭과 같은 경로(v381 ownerTabClick)로 옮겨 시간표 달력도 함께 불러오게 한다 */
          var btn = qs('#v393OwnerTabs .v381Tab[data-tab="' + first + '"]');
          if (btn) {
            S.autoClick = true;
            try { btn.click(); } catch (eC0) { }
            S.autoClick = false;
            return;
          }
          O.tab = first;
          try { var j381 = J381(); if (j381 && j381.owner && typeof j381.owner.render === 'function') j381.owner.render(); return; } catch (e0) { }
        }
      }
    }
    syncPipLock(shop);
  }
  function syncPipLock(shop) {
    try {
      shop = shop || currentShop();
      var blockedB = !!(shop && String(shop.role || '') === 'staff' && !permOf('bookings', shop));
      var body = el('v400HwBody');
      var note = el('v401HwLockNote');
      if (!blockedB) { if (note && note.parentNode) note.parentNode.removeChild(note); return; }
      if (!body) return;
      if (note && note.parentNode === body) return;
      if (!note) { note = document.createElement('div'); note.id = 'v401HwLockNote'; note.className = 'v401HwLockNote'; note.setAttribute('role', 'status'); }
      note.textContent = t('hwLocked');
      body.appendChild(note);
    } catch (e) { }
  }
  function afterOwnerRender() {
    try {
      var O = OState();
      if (!O) { clearStaffClasses(); return; }
      var shop = O.shop || (O.shops && O.shops[0]) || {};
      var staffRole = String(shop.role || '') === 'staff';
      if (O.step === 'preview') { if (staffRole) { var de0 = docEl(); if (de0) addCls(de0, 'v401StaffMode'); } return; }
      if (O.step !== 'home') { clearStaffClasses(); return; }
      if (staffRole) {
        var b = el('v401StaffEntry'); if (b && b.parentNode) { var bar0 = b.parentNode; bar0.removeChild(b); remCls(bar0, 'v401BarWrap'); }
        applyStaffView(O, shop);
      } else {
        clearStaffClasses();
        /* 오너(또는 로컬 PIN 직원 모드) — 「직원 관리」 입구는 role === 'owner' 일 때만 */
        if (!(O.role === 'staff' && String(O.shop && O.shop.role || '') !== 'staff')) ensureStaffEntry(O);
        else { var b2 = el('v401StaffEntry'); if (b2 && b2.parentNode) { var bar2 = b2.parentNode; bar2.removeChild(b2); remCls(bar2, 'v401BarWrap'); } }
        syncPipLock(null);
      }
    } catch (e) { }
  }

  /* ------------------------------------------------------------------ *
   *  기존 API 보강 — 직원이 사장님 전용 PATCH 를 부르거나(export 경유) 막힌 예약 대화를 열지 않게
   * ------------------------------------------------------------------ */
  function wrapApi() {
    try {
      var j = J381(); if (!j) return;
      if (j.api && !j.api.__v401wrap) {
        j.api.__v401wrap = true;
        var origPatch = j.api.ownerShopPatch;
        if (typeof origPatch === 'function') {
          j.api.ownerShopPatch = function (body) {
            body = body || {};
            if (isServerStaff()) {
              var bad = '';
              if (body.status !== undefined) bad = 'status';
              else if (body.ownerUid !== undefined) bad = 'ownerUid';
              else if (body.staff !== undefined) bad = 'staff';
              else if (body.createNew !== undefined) bad = 'createNew';
              else if (body.bizStatus !== undefined) bad = 'bizStatus';
              if (bad) {
                var mm = t('errOwnerRequired'); try { toast(mm); } catch (e0) { }
                return Promise.resolve({ ok: false, status: 403, error: 'owner_required', field: bad, message: mm });
              }
            }
            return origPatch.apply(this, arguments);
          };
        }
      }
      if (j.room && typeof j.room.open === 'function' && !j.room.__v401wrap) {
        j.room.__v401wrap = true;
        var origOpen = j.room.open;
        j.room.open = function (roomId) {
          if (blocked('bookings')) { toast(t('errPermissionDenied')); return false; }
          return origOpen.apply(this, arguments);
        };
      }
    } catch (e) { }
  }

  /* ------------------------------------------------------------------ *
   *  이벤트
   * ------------------------------------------------------------------ */
  function onDocClickCapture(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      /* 탭 직접 클릭 → 잠긴 탭을 눌러 「권한이 꺼져 있어요」 패널을 볼 수 있게 자동 전환을 멈춘다 (자동 전환 클릭은 제외) */
      if (!S.autoClick && tg.closest && tg.closest('#v393OwnerTabs .v381Tab')) { S.tabUserPick = true; }
      if (tg.closest('[data-v381-act="closeOwner"]') || tg.closest('#v381OwnerModal [data-v385-sector="user"]') || tg.closest('#v385SectorUser')) { if (S.open) closeStaff(); }
      var a = tg.closest('[data-v401-act]');
      if (!a) return;
      var act = String(a.getAttribute('data-v401-act') || '');
      try { ev.preventDefault(); } catch (e0) { }
      try { ev.stopPropagation(); } catch (e1) { }
      try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e2) { }
      if (act === 'staffOpen') { openStaff(); return; }
      if (act === 'staffClose') { closeStaff(); return; }
      if (act === 'staffAdd') { addStaff(); return; }
      if (act === 'permToggle') { togglePerm(a.getAttribute('data-acct') || '', a.getAttribute('data-perm') || ''); return; }
      if (act === 'staffDelAsk') { askDel(a.getAttribute('data-acct') || ''); return; }
      if (act === 'staffDelCancel') { cancelDel(); return; }
      if (act === 'staffDelGo') { delStaff(a.getAttribute('data-acct') || ''); return; }
    } catch (e) { }
  }
  function onDocKey(ev) {
    try {
      if (!ev || ev.key !== 'Escape') return;
      if (S.open) closeStaff();
    } catch (e) { }
  }
  function tick() {
    try { wrapApi(); } catch (e0) { }
    try {
      var O = OState();
      if (O && O.step === 'home' && String((O.shop || {}).role || '') === 'staff') syncPipLock(O.shop);
    } catch (e1) { }
  }
  function init() {
    if (S.started) return; S.started = true;
    try { injectCss(); } catch (e0) { }
    try { document.addEventListener('click', onDocClickCapture, true); } catch (e1) { }
    try { document.addEventListener('keydown', onDocKey, true); } catch (e2) { }
    try { wrapApi(); } catch (e3) { }
    try { setTimeout(wrapApi, 300); } catch (e4) { }
    try { setTimeout(wrapApi, 1200); } catch (e5) { }
    try { setInterval(tick, 800); } catch (e6) { }
  }

  window.jb401Staff = {
    version: VERSION,
    PERM_KEYS: PERM_KEYS, DEFAULT_PERMS: DEFAULT_PERMS, MAX_STAFF: MAX_STAFF, INFO_FIELDS: INFO_FIELDS,
    state: function () { return S; },
    isServerStaff: isServerStaff, permOf: permOf, blocked: blocked, currentShop: currentShop,
    errMsg: errMsg, lockPanelHtml: lockPanelHtml, staffNoteHtml: staffNoteHtml,
    afterOwnerRender: afterOwnerRender, staffSave: staffSave,
    openStaff: openStaff, closeStaff: closeStaff, reload: reloadStaff,
    addStaff: addStaff, togglePerm: togglePerm, askDel: askDel, cancelDel: cancelDel, delStaff: delStaff,
    tick: tick, api: API
  };

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
