/* =====================================================================
   v426 June bee (1.0.226 / 426) — 4대 카테고리별 오너 플랫폼 1차: 마사지·스파(massage) 전용 UX
   ---------------------------------------------------------------------
   · ① 업종별 쉬운 용어 치환 (massage 전용 · 7개 국어)
        · 섹션 → 룸 · 품목 → 코스 · 메뉴 등록 → 코스 등록 · 메뉴 추가 → 코스 추가 · 메뉴판 관리 → 코스 관리
        · 적용 범위: 간편 POS(#v417Pos) · 예약 현황(#v389Win) · 오너 모드(#v381OwnerModal)
   · ② 마사지·스파 코스 속성 & 등록/수정 UI
        · [메뉴 등록] → [코스 등록] 폼 안에 코스 속성 블록(#v426CourseAttr) 주입
        · 소요 시간 칩 30/45/60/90/120분 + 직접 입력(#v419MenuDur)
        · 강도 칩 약하게/보통/강하게 (기본 보통 · 단일 선택)
        · 팁 안내 프리셋 자유 팁/포함됨/권장 팁 + 직접 입력
        · 오일·한 줄 안내 메모
        · 속성 저장: durationMin 은 기존 허용 필드(item.durationMin) 그대로 PATCH,
          강도·팁 안내·오일 메모는 localStorage(jb426_course_meta_v1) 보조 저장 →
          알 수 없는 필드를 PATCH /owner/shop 에 싣지 않아 400 위험 없음
   · ③ 예약 현황 컴팩트 표시 — 예약 카드에 소요 시간 · 요청 강도 배지(약/보통/강) · 종료 예상 시각(10:00~11:00) 1줄
   · ④ 간편 POS 마사지·스파 UX + 버그 수정
        · [버그] 3분할 좁은 헤더에서 날짜 잘림(2027-0...) → 01-01 컴팩트 표기 · nowrap·flex:none
        · 코스 타일에 소요 시간(60분) + 가격 표시
        · [팁] 버튼 → 통화별 빠른 팁 프리셋 시트(THB 50/100/200 · KRW 3,000/5,000/10,000 · USD 3/5/10 · 기타 5/10/20 + 없음 + 직접 입력)
          누르는 즉시 결제 합계에 반영(jb417Ux.pos.tipSet)
        · 예약 손님의 강도·오일 요청 메모 → 장바구니 맨 위 1줄 요약(#v426CartReq)
   · ⑤ BeeChat [가게] 예약 카드 — 코스명 · 소요 시간 · 강도 1줄 요약 칩(.v426ShopChip)
   · 비마사지 업종(tour/hotel/food) 및 카테고리 미선택: 모든 변화 0 (isMassage() 가드)
   · ES5 · index.html 무증가 — v347-gems v426-loader 가 불러온다
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb426Massage) return;
  var VERSION = 426;
  var L7 = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var LS_META = 'jb426_course_meta_v1';
  var DUR_CHIPS = [30, 45, 60, 90, 120];
  var STR_CODES = ['light', 'medium', 'strong'];
  var TIP_CODES = ['free', 'included', 'recommend'];

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function U417() { try { return window.jb417Ux || null; } catch (e) { return null; } }
  function U420() { try { return window.jb420Ux || null; } catch (e) { return null; } }
  function U421() { try { return window.jb421Ux || null; } catch (e) { return null; } }
  function W389() { try { return window.jb389OwnerWin || null; } catch (e) { return null; } }
  function J381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function toast(m) {
    try { if (typeof window.jb397Toast === 'function') { window.jb397Toast(m); return; } } catch (e0) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e1) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e2) { }
    try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e3) { }
  }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function num(v) { var n = Number(v); return isFinite(n) ? n : 0; }
  function comma(n) { var v = Math.round(num(n)); var s = String(Math.abs(v)); var o = ''; while (s.length > 3) { o = ',' + s.slice(-3) + o; s = s.slice(0, -3); } return (v < 0 ? '-' : '') + s + o; }
  function trimStr(s) { return String(s == null ? '' : s).replace(/^\s+|\s+$/g, ''); }

  /* =====================================================================
     7개 국어 사전 — ko / en / ja / zh / th / vi / es
     ===================================================================== */
  var T = {
    room: { ko: '룸', en: 'Room', ja: 'ルーム', zh: '包间', th: 'ห้อง', vi: 'Phòng', es: 'Sala', ru:'Комната' },
    course: { ko: '코스', en: 'Course', ja: 'コース', zh: '疗程', th: 'คอร์ส', vi: 'Gói', es: 'Curso', ru:'Курс' },
    courseReg: { ko: '코스 등록', en: 'Courses', ja: 'コース登録', zh: '疗程登记', th: 'ลงทะเบียนคอร์ส', vi: 'Đăng ký gói', es: 'Cursos', ru:'Курсы' },
    courseMng: { ko: '코스 관리', en: 'Course editor', ja: 'コース管理', zh: '疗程管理', th: 'จัดการคอร์ส', vi: 'Quản lý gói', es: 'Editor de cursos', ru:'Редактор курса' },
    courseAdd: { ko: '코스 추가', en: 'Add course', ja: 'コース追加', zh: '添加疗程', th: 'เพิ่มคอร์ส', vi: 'Thêm gói', es: 'Añadir curso', ru:'Добавить курс' },
    courseSave: { ko: '코스 저장', en: 'Save course', ja: 'コース保存', zh: '保存疗程', th: 'บันทึกคอร์ส', vi: 'Lưu gói', es: 'Guardar curso', ru:'Сохранить курс' },
    courseName: { ko: '코스 이름', en: 'Course name', ja: 'コース名', zh: '疗程名称', th: 'ชื่อคอร์ส', vi: 'Tên gói', es: 'Nombre del curso', ru:'Название курса' },
    newRoom: { ko: '새 룸', en: 'New room', ja: '新しいルーム', zh: '新包间', th: 'ห้องใหม่', vi: 'Phòng mới', es: 'Nueva sala', ru:'Новая комната' },
    newRoomName: { ko: '새 룸 이름', en: 'New room name', ja: '新しいルーム名', zh: '新包间名称', th: 'ชื่อห้องใหม่', vi: 'Tên phòng mới', es: 'Nombre de la nueva sala', ru:'Новое название комнаты' },
    newRoomAdd: { ko: '새 룸 추가', en: 'Add a room', ja: '新しいルームを追加', zh: '添加新包间', th: 'เพิ่มห้องใหม่', vi: 'Thêm phòng mới', es: 'Añadir una sala', ru:'Добавить комнату' },
    roomAdd: { ko: '룸 추가', en: 'Add room', ja: 'ルーム追加', zh: '添加包间', th: 'เพิ่มห้อง', vi: 'Thêm phòng', es: 'Añadir sala', ru:'Добавить комнату' },
    duration: { ko: '소요 시간', en: 'Duration', ja: '所要時間', zh: '所需时间', th: 'ระยะเวลา', vi: 'Thời gian', es: 'Duración', ru:'Продолжительность' },
    durationPh: { ko: '직접 입력 (분)', en: 'Custom (min)', ja: '直接入力（分）', zh: '直接输入（分钟）', th: 'กรอกเอง (นาที)', vi: 'Tự nhập (phút)', es: 'Personalizado (min)', ru:'Пользовательский (мин)' },
    strength: { ko: '강도', en: 'Pressure', ja: '強さ', zh: '力度', th: 'แรงกด', vi: 'Lực', es: 'Intensidad', ru:'Давление' },
    sLight: { ko: '약하게', en: 'Gentle', ja: 'やさしめ', zh: '轻柔', th: 'เบา', vi: 'Nhẹ', es: 'Suave', ru:'Нежный' },
    sMedium: { ko: '보통', en: 'Medium', ja: '普通', zh: '适中', th: 'ปานกลาง', vi: 'Vừa', es: 'Medio', ru:'Середина' },
    sStrong: { ko: '강하게', en: 'Strong', ja: '強め', zh: '有力', th: 'แรง', vi: 'Mạnh', es: 'Fuerte', ru:'Сильный' },
    bLight: { ko: '약', en: 'Soft', ja: '弱', zh: '轻', th: 'เบา', vi: 'Nhẹ', es: 'Suave', ru:'Мягкий' },
    bMedium: { ko: '보통', en: 'Med', ja: '中', zh: '中', th: 'กลาง', vi: 'Vừa', es: 'Medio', ru:'Мед' },
    bStrong: { ko: '강', en: 'Strong', ja: '強', zh: '强', th: 'แรง', vi: 'Mạnh', es: 'Fuerte', ru:'Сильный' },
    tipGuide: { ko: '팁 안내', en: 'Tip guide', ja: 'チップ案内', zh: '小费说明', th: 'ข้อมูลทิป', vi: 'Hướng dẫn tip', es: 'Guía de propina', ru:'Руководство по советам' },
    tipFree: { ko: '자유 팁', en: 'Optional tip', ja: '任意チップ', zh: '随意小费', th: 'ทิปตามใจ', vi: 'Tip tùy ý', es: 'Propina libre', ru:'Дополнительный совет' },
    tipIncluded: { ko: '포함됨', en: 'Included', ja: '込み', zh: '已包含', th: 'รวมแล้ว', vi: 'Đã gồm', es: 'Incluida', ru:'Включено' },
    tipRecommend: { ko: '권장 팁', en: 'Suggested tip', ja: '推奨チップ', zh: '建议小费', th: 'ทิปแนะนำ', vi: 'Tip đề xuất', es: 'Propina sugerida', ru:'Рекомендуемый совет' },
    tipCustomPh: { ko: '직접 입력', en: 'Custom', ja: '直接入力', zh: '直接输入', th: 'กรอกเอง', vi: 'Tự nhập', es: 'Personalizado', ru:'Обычай' },
    oil: { ko: '오일·안내 메모', en: 'Oil / note', ja: 'オイル・メモ', zh: '精油·备注', th: 'น้ำมัน·บันทึก', vi: 'Tinh dầu · ghi chú', es: 'Aceite · nota', ru:'Масло / примечание' },
    oilPh: { ko: '한 줄 안내 (예: 아로마 오일 선택 가능)', en: 'One-line note (e.g. Aroma oil available)', ja: '一行メモ（例：アロマオイル選択可）', zh: '一行说明（例：可选精油）', th: 'บันทึกหนึ่งบรรทัด (เช่น เลือกน้ำมันอโรม่าได้)', vi: 'Ghi chú một dòng (vd: Có tinh dầu aromatherapy)', es: 'Nota en una línea (ej. Aceite aromático disponible)', ru:'Примечание в одну строку (например, доступно арома-масло)' },
    attrTitle: { ko: '코스 속성', en: 'Course details', ja: 'コース設定', zh: '疗程属性', th: 'รายละเอียดคอร์ส', vi: 'Thuộc tính gói', es: 'Detalles del curso', ru:'Детали курса' },
    tipSheet: { ko: '빠른 팁', en: 'Quick tip', ja: 'クイックチップ', zh: '快速小费', th: 'ทิปด่วน', vi: 'Tip nhanh', es: 'Propina rápida', ru:'Быстрый совет' },
    tipNone: { ko: '없음', en: 'None', ja: 'なし', zh: '无', th: 'ไม่ให้', vi: 'Không', es: 'Ninguna', ru:'Никто' },
    tipApply: { ko: '적용', en: 'Apply', ja: '適用', zh: '应用', th: 'ใช้', vi: 'Áp dụng', es: 'Aplicar', ru:'Применять' },
    tipDirectPh: { ko: '직접 입력', en: 'Custom amount', ja: '直接入力', zh: '直接输入', th: 'กรอกเอง', vi: 'Tự nhập', es: 'Importe', ru:'Пользовательская сумма' },
    tipNow: { ko: '현재 팁', en: 'Current tip', ja: '現在のチップ', zh: '当前小费', th: 'ทิปปัจจุบัน', vi: 'Tip hiện tại', es: 'Propina actual', ru:'Текущий совет' },
    total: { ko: '합계', en: 'Total', ja: '合計', zh: '合计', th: 'รวม', vi: 'Tổng', es: 'Total', ru:'Общий' },
    request: { ko: '요청', en: 'Request', ja: '希望', zh: '要求', th: 'คำขอ', vi: 'Yêu cầu', es: 'Petición', ru:'Запрос' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    tipNote: { ko: '누르면 결제 합계에 바로 반영돼요', en: 'Tap to add it to the total right away', ja: '押すと合計にすぐ反映されます', zh: '点击后立即计入合计', th: 'แตะเพื่อรวมในยอดทันที', vi: 'Chạm để cộng ngay vào tổng', es: 'Toca para sumarlo al total al instante', ru:'Нажмите, чтобы сразу добавить его к общей сумме' },
    backup: { ko: '안내', en: 'Note', ja: '案内', zh: '提示', th: 'แจ้ง', vi: 'Ghi chú', es: 'Aviso', ru:'Примечание' }
  };

  function lang426() {
    var l = 'ko';
    try { l = String(localStorage.getItem('ui_lang_v1') || 'ko').slice(0, 2).toLowerCase(); } catch (e0) { }
    return L7.indexOf(l) >= 0 ? l : 'ko';
  }
  function t426(k, l) {
    l = l || lang426();
    var e = T[k]; if (!e) return k;
    return e[l] || e.ko || k;
  }
  function durLabel(n, l) {
    n = Math.round(Number(n) || 0); if (!(n > 0)) return '';
    l = l || lang426();
    if (l === 'en' || l === 'es') return n + ' min';
    if (l === 'ja') return n + '分';
    if (l === 'zh') return n + '分钟';
    if (l === 'th') return n + ' นาที';
    if (l === 'vi') return n + ' phút';
    return n + '분';
  }
  function normStrength(v) {
    v = String(v == null ? '' : v).toLowerCase();
    if (v === 'light' || v === 'weak' || v === 'soft' || v === '약' || v === '약하게') return 'light';
    if (v === 'strong' || v === 'hard' || v === '강' || v === '강하게') return 'strong';
    if (v === 'medium' || v === 'mid' || v === 'normal' || v === '보통') return 'medium';
    return '';
  }
  function strengthFull(code, l) {
    code = normStrength(code) || 'medium';
    return code === 'light' ? t426('sLight', l) : code === 'strong' ? t426('sStrong', l) : t426('sMedium', l);
  }
  function strengthBadge(code, l) {
    code = normStrength(code) || 'medium';
    return code === 'light' ? t426('bLight', l) : code === 'strong' ? t426('bStrong', l) : t426('bMedium', l);
  }
  function tipGuideText(v, l) {
    v = String(v == null ? '' : v);
    if (!v || v === 'free') return t426('tipFree', l);
    if (v === 'included') return t426('tipIncluded', l);
    if (v === 'recommend') return t426('tipRecommend', l);
    if (v.indexOf('custom:') === 0) return v.slice(7);
    return v;
  }

  /* =====================================================================
     업종 판별 — massage 일 때만 동작 (그 외 0)
     ===================================================================== */
  function shopId426() {
    /* v438 P0: 모든 모듈과 같은 단일 현재 가게(shopId) 우선 — 새 초안은 초안 id, 선택된 지점은 그 shopId */
    try { if (typeof window.jb438CurrentShopId === 'function') { var cid = String(window.jb438CurrentShopId() || ''); if (cid) return cid; } } catch (eC) { }
    try { var j = window.jb381; var os = j && j.owner && j.owner.state ? j.owner.state() : null; if (os && os.shop) { if (os.shop.shopId) return String(os.shop.shopId); if (os.shop._draftId) return String(os.shop._draftId); } } catch (eD) { }
    try { var x = U420(); if (x && x.cat && typeof x.cat.shopId === 'function') { var s = String(x.cat.shopId() || ''); if (s) return s; } } catch (e0) { }
    try { var w = W389(); var st = w && w.state ? w.state() : null; if (st && st.shop && st.shop.shopId) return String(st.shop.shopId); } catch (e1) { }
    return 'myshop';
  }
  function catOf426() {
    try { var x = U420(); if (x && x.cat && typeof x.cat.get === 'function') { var g = x.cat.get(shopId426()); return String((g && g.cat) || ''); } } catch (e0) { }
    return '';
  }
  function isMassage() { return catOf426() === 'massage'; }

  /* =====================================================================
     코스 속성 보조 저장 (localStorage) — 서버 PATCH 에는 기존 허용 필드(durationMin)만
     ===================================================================== */
  function metaAll() {
    try { var o = JSON.parse(localStorage.getItem(LS_META) || '{}'); return (o && typeof o === 'object') ? o : {}; } catch (e) { return {}; }
  }
  function metaGet(shopId, itemId) {
    var a = metaAll(); var s = a[String(shopId || '')]; var m = s && s[String(itemId || '')];
    return (m && typeof m === 'object') ? m : {};
  }
  function metaSet(shopId, itemId, m) {
    var all = metaAll(); var sid = String(shopId || ''); var iid = String(itemId || '');
    if (!sid || !iid) return false;
    if (!all[sid] || typeof all[sid] !== 'object') all[sid] = {};
    all[sid][iid] = {
      durationMin: Math.max(0, Math.round(Number(m && m.durationMin) || 0)),
      strength: normStrength(m && m.strength) || 'medium',
      tipGuide: String((m && m.tipGuide) || 'free').slice(0, 80),
      oilNote: String((m && m.oilNote) || '').replace(/\s+/g, ' ').replace(/^\s+|\s+$/g, '').slice(0, 60)
    };
    try { localStorage.setItem(LS_META, JSON.stringify(all)); return true; } catch (e) { return false; }
  }
  function courseMeta(shopId, item) {
    if (!item) return { durationMin: 0, strength: '', tipGuide: '', oilNote: '' };
    var iid = String(item.id || item.name || '');
    var m = metaGet(shopId || shopId426(), iid);
    var d = Math.max(0, Math.round(Number(item.durationMin) || 0));
    if (!(d > 0)) d = Math.max(0, Math.round(Number(m.durationMin) || 0));
    return { durationMin: d, strength: normStrength(m.strength) || '', tipGuide: String(m.tipGuide || ''), oilNote: String(m.oilNote || '') };
  }

  /* =====================================================================
     조회 헬퍼 — 예약 · 코스
     ===================================================================== */
  function allBookings() {
    try { var w = W389(); var s = w && w.state ? w.state() : null; return (s && s.bookings) || []; } catch (e) { return []; }
  }
  function findBooking(bid) {
    bid = String(bid || ''); if (!bid) return null;
    var arr = allBookings();
    for (var i = 0; i < arr.length; i++) if (arr[i] && String(arr[i].bookingId) === bid) return arr[i];
    return null;
  }
  function findBookingByRoom(rid) {
    rid = String(rid || ''); if (!rid) return null;
    var arr = allBookings();
    for (var i = 0; i < arr.length; i++) if (arr[i] && String(arr[i].roomId || '') === rid) return arr[i];
    return null;
  }
  function allSections() {
    try { var u = U417(); if (u && u.pos && typeof u.pos.menuSections === 'function') return u.pos.menuSections() || []; } catch (e0) { }
    try { var u2 = U417(); if (u2 && u2.pos && typeof u2.pos.sections === 'function') return u2.pos.sections() || []; } catch (e1) { }
    return [];
  }
  function findCourse(sid, iid) {
    var secs = allSections();
    for (var i = 0; i < secs.length; i++) {
      if (String(secs[i].id || ('sec' + i)) !== String(sid)) continue;
      var its = secs[i].items || [];
      for (var k = 0; k < its.length; k++) if (its[k] && String(its[k].id || its[k].name) === String(iid)) return { sec: secs[i], item: its[k] };
    }
    return null;
  }
  function findCourseById(iid) {
    iid = String(iid || ''); if (!iid) return null;
    var secs = allSections();
    for (var i = 0; i < secs.length; i++) {
      var its = secs[i].items || [];
      for (var k = 0; k < its.length; k++) if (its[k] && String(its[k].id || its[k].name) === iid) return its[k];
    }
    return null;
  }

  /* =====================================================================
     요청 메모에서 강도·오일 요청 뽑기 (7개 국어 키워드)
     ===================================================================== */
  var RE_STRONG = /(강하게|강한|강도\s*강|세게|strong|hard|強め|强|แรงขึ้น|แรงๆ|mạnh|fuerte)/i;
  var RE_LIGHT = /(약하게|약한|약도|부드럽게|은은하게|gentle|soft|light|弱め|やさしめ|柔らか|轻柔|เบา|nhẹ|suave)/i;
  var RE_MEDIUM = /(보통|적당|중간|medium|normal|moderate|普通|适中|ปานกลาง|vừa|medio)/i;
  var RE_OIL = /(오일|아로마|oil|aroma|オイル|アロマ|精油|น้ำมัน|tinh dầu|aceite)/i;
  function parseRequest(memo) {
    var s = String(memo == null ? '' : memo); var out = { code: '', oil: '' };
    if (!s) return out;
    if (RE_STRONG.test(s)) out.code = 'strong';
    else if (RE_LIGHT.test(s)) out.code = 'light';
    else if (RE_MEDIUM.test(s)) out.code = 'medium';
    if (RE_OIL.test(s)) {
      var parts = s.split(/[·,.\/|;~!\n]+/);
      for (var i = 0; i < parts.length; i++) {
        if (RE_OIL.test(parts[i])) { out.oil = trimStr(parts[i]).slice(0, 40); break; }
      }
      if (!out.oil) out.oil = trimStr(s).slice(0, 40);
    }
    return out;
  }

  function hhmm(s) { var m = /^(\d{1,2}):(\d{2})$/.exec(String(s || '')); if (!m) return -1; return Number(m[1]) * 60 + Number(m[2]); }
  function endTimeOf(b, dur) {
    if (!b) return '';
    var t = String(b.time || ''); var tm = hhmm(t); if (tm < 0) return '';
    var em = b.endTime ? hhmm(b.endTime) : -1;
    var d = Math.round(Number(dur) || 0);
    if (em > tm) return String(b.endTime);
    if (!(d > 0)) return '';
    var mins = (tm + d) % 1440;
    return pad2(Math.floor(mins / 60)) + ':' + pad2(mins % 60);
  }
  function bkMetaInfo(b) {
    if (!b) return { sig: '', html: '' };
    var l = lang426();
    var sid = String(b.shopId || shopId426());
    var it = b.itemId ? findCourseById(b.itemId) : null;
    var mm = b.itemId ? metaGet(sid, b.itemId) : {};
    var dur = Number(b.durationMin) || Number(it && it.durationMin) || Number(mm.durationMin) || 0;
    var req = parseRequest(b.memo);
    var code = req.code || normStrength(mm.strength) || 'medium';
    var end = endTimeOf(b, dur);
    var h = '';
    if (dur > 0) h += '<span class="v426BkChip v426BkDur">' + esc(durLabel(dur, l)) + '</span>';
    h += '<span class="v426BkChip v426BkStr s-' + code + '">' + esc(strengthBadge(code, l)) + '</span>';
    if (end) h += '<span class="v426BkChip v426BkEnd">' + esc(String(b.time || '') + '~' + end) + '</span>';
    return { sig: [dur, code, end, String(b.time || ''), l].join('|'), html: h, dur: dur, code: code, end: end };
  }

  /* =====================================================================
     용어 치환 — massage 전용 · 7개 국어
     ===================================================================== */
  function termPairs(l) {
    l = l || lang426();
    var pairs = [];
    /* 한국어 원문 문구(문장 속 포함 치환) — 긴 것부터 */
    pairs.push(['새 섹션 추가', t426('newRoomAdd', l), 0]);
    pairs.push(['새 섹션 이름', t426('newRoomName', l), 0]);
    pairs.push(['섹션 추가', t426('roomAdd', l), 0]);
    pairs.push(['섹션', t426('room', l), 0]);
    pairs.push(['메뉴 등록', t426('courseReg', l), 0]);
    pairs.push(['메뉴판 관리', t426('courseMng', l), 0]);
    pairs.push(['메뉴 추가', t426('courseAdd', l), 0]);
    pairs.push(['메뉴 저장', t426('courseSave', l), 0]);
    pairs.push(['메뉴 이름', t426('courseName', l), 0]);
    pairs.push(['품목 이름', t426('courseName', l), 0]);
    pairs.push(['품목', t426('course', l), 0]);
    /* v421 사전으로 이미 번역된 라벨(정확 일치만) — 비한국어 */
    if (l !== 'ko') {
      try {
        var x = U421(); var d = x && x.i18n ? x.i18n.dict : null;
        if (d) {
          var map = { '메뉴 등록': 'courseReg', '메뉴판 관리': 'courseMng', '메뉴 추가': 'courseAdd', '품목': 'course' };
          for (var k in map) {
            if (!Object.prototype.hasOwnProperty.call(map, k)) continue;
            if (!d[k]) continue;
            var base = String(d[k][l] || d[k].en || '');
            var tgt = t426(map[k], l);
            if (base && base !== k && base !== tgt) pairs.push([base, tgt, 1]);
          }
        }
      } catch (e0) { }
    }
    return pairs;
  }
  function replaceStr(v, pairs) {
    var cur = String(v == null ? '' : v); if (!cur) return cur;
    for (var i = 0; i < pairs.length; i++) {
      var from = pairs[i][0], to = pairs[i][1], mode = pairs[i][2];
      if (!from || from === to) continue;
      if (mode === 1) { if (trimStr(cur) === from) { cur = cur.replace(from, to); } }
      else if (cur.indexOf(from) >= 0) { cur = cur.split(from).join(to); }
    }
    return cur;
  }
  var TERM_ATTR = ['placeholder', 'aria-label', 'title'];
  function applyTermsToRoot(root, pairs, l) {
    if (!root || !root.querySelectorAll) return;
    try {
      var tw = document.createTreeWalker(root, 4, null, false);
      var n = tw.nextNode();
      while (n) {
        var cur = String(n.nodeValue || '');
        if (cur) {
          var want = replaceStr(cur, pairs);
          if (want !== cur) { if (n.__jb426o === undefined) { try { n.__jb426o = cur; } catch (eO) { } } try { n.nodeValue = want; } catch (e0) { } }
        }
        n = tw.nextNode();
      }
    } catch (e1) { }
    try {
      var all = root.querySelectorAll('[placeholder],[aria-label],[title]');
      for (var i = 0; i < all.length; i++) {
        var e = all[i];
        for (var k = 0; k < TERM_ATTR.length; k++) {
          var an = TERM_ATTR[k]; var av = e.getAttribute(an);
          if (!av) continue;
          var aw = replaceStr(av, pairs);
          if (aw !== av) { try { if (!e.__jb426ao) e.__jb426ao = {}; if (e.__jb426ao[an] === undefined) e.__jb426ao[an] = av; } catch (eO2) { } try { e.setAttribute(an, aw); } catch (e2) { } }
        }
      }
    } catch (e3) { }
  }
  /* v436: 마사지 → 다른 플랫폼으로 바꿀 때 바꿔 둔 문구(룸·코스 등)를 원래대로 되돌린다 */
  function revertTermsToRoot(root) {
    if (!root || !root.querySelectorAll) return;
    try {
      var tw = document.createTreeWalker(root, 4, null, false);
      var n = tw.nextNode();
      while (n) {
        if (n.__jb426o !== undefined) { try { n.nodeValue = n.__jb426o; } catch (e0) { } try { n.__jb426o = undefined; } catch (e1) { } }
        n = tw.nextNode();
      }
    } catch (e2) { }
    try {
      var all = root.querySelectorAll('[placeholder],[aria-label],[title]');
      for (var i = 0; i < all.length; i++) {
        var e = all[i]; var o = e.__jb426ao; if (!o) continue;
        for (var k = 0; k < TERM_ATTR.length; k++) {
          var an = TERM_ATTR[k];
          if (o[an] !== undefined) { try { e.setAttribute(an, o[an]); } catch (e3) { } try { o[an] = undefined; } catch (e4) { } }
        }
      }
    } catch (e5) { }
  }

  /* =====================================================================
     CSS
     ===================================================================== */
  function cssText() {
    var s = '';
    /* ④-1 헤더 날짜 컴팩트 — 3분할 좁은 폭에서도 안 잘림 */
    s += '#v417Pos[data-v426-massage="1"] #v417PosDate{flex:0 0 auto !important;min-width:0 !important;overflow:visible !important;text-overflow:clip !important;white-space:nowrap !important;margin-left:auto;font-variant-numeric:tabular-nums}' +
         '#v417Pos[data-v426-massage="1"] #v417PosShop{flex:1 1 auto !important;min-width:0 !important}' +
         '#v417Pos[data-v426-massage="1"] .v417PosHead{gap:5px}' +
         '#v417Pos[data-v426-massage="1"] .v417PosHead b{flex:none}';
    /* ② 코스 속성 폼 */
    s += '#v426CourseAttr{display:flex;flex-direction:column;gap:6px;margin:2px 0 4px;padding:8px 8px 9px;border:1.5px solid #E3CF92;border-radius:11px;background:#FFFBE6}' +
         'html[data-theme="dark"] #v426CourseAttr{background:#2B2818;border-color:#7A6A2A}' +
         '.v426AttrRow{display:flex;flex-direction:column;gap:4px}' +
         '.v426AttrLab{font-size:10.5px;font-weight:900;color:#7A5C00;letter-spacing:-.2px}' +
         'html[data-theme="dark"] .v426AttrLab{color:#F5D67A}' +
         '.v426Chips{display:flex;flex-wrap:wrap;gap:4px}' +
         '.v426Chip{min-height:28px;padding:0 8px;border:1.5px solid #D9C27A;border-radius:999px;background:#FFFFFF;color:#2B2110;font-family:inherit;font-size:10.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
         'html[data-theme="dark"] .v426Chip{background:#1C2028;color:#F2F4F8;border-color:#5A5230}' +
         '.v426Chip.on{border-color:#2B2110;background:#FFD43B;color:#2B1D00}' +
         'html[data-theme="dark"] .v426Chip.on{background:#F5B301;color:#2B1D00;border-color:#F5B301}' +
         '.v426AttrInp{width:100%;min-height:32px;padding:0 8px;border:1.5px solid rgba(128,128,128,.35);border-radius:8px;background:#FFFFFF;color:inherit;font-family:inherit;font-size:11.5px;font-weight:700;box-sizing:border-box}' +
         'html[data-theme="dark"] .v426AttrInp{background:#11151C}' +
         '.v426AttrSub{display:flex;align-items:center;gap:4px;flex-wrap:wrap}' +
         '.v426AttrSub .v426AttrInp{flex:1 1 100px;min-width:0;width:auto}' +
         '.v426MngMeta426{display:block;margin-top:2px;font-size:9.5px;font-weight:800;color:#8A6A00;line-height:1.35;word-break:keep-all}' +
         'html[data-theme="dark"] .v426MngMeta426{color:#E8C766}';
    /* ④-2 코스 타일 소요 시간 */
    s += '.v419Tile .v426TileDur{display:inline-block;align-self:flex-start;margin-top:2px;padding:0 5px;border-radius:999px;background:rgba(43,29,0,.10);color:inherit;font-style:normal;font-size:9px;font-weight:900;line-height:14px;white-space:nowrap}' +
         '.v419Tile.v420Colored .v426TileDur{background:rgba(255,255,255,.24)}' +
         '.v419Tile.v420Colored.v420Light .v426TileDur{background:rgba(0,0,0,.10)}';
    /* ④-3 장바구니 요청 1줄 요약 */
    s += '#v426CartReq{display:block;margin:0 0 5px;padding:3px 7px;border-radius:8px;border:1px solid #BFDBFE;background:#EFF6FF;color:#1D4ED8;font-size:10px;font-weight:900;line-height:1.3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         'html[data-theme="dark"] #v426CartReq{background:#172033;border-color:#1E40AF;color:#BFDBFE}';
    /* ③ 예약 카드 컴팩트 메타 1줄 */
    s += '#v389BkList .v389Bk .v426BkMeta{display:flex !important;flex:0 0 auto !important;align-items:center;gap:3px;flex-wrap:nowrap;overflow:hidden;margin:2px 0 0;min-height:14px;height:auto !important;line-height:1.2}' +
         '#v389BkList .v389Bk .v426BkChip{display:inline-block;flex:none;padding:0 4px;border-radius:999px;background:#EEF2F7;color:#334155;font-size:9px;font-weight:900;line-height:14px;white-space:nowrap;letter-spacing:-.2px}' +
         'html[data-theme="dark"] #v389BkList .v389Bk .v426BkChip{background:#2A3240;color:#D7DEE8}' +
         '#v389BkList .v389Bk .v426BkChip.v426BkStr.s-light{background:#DCFCE7;color:#166534}' +
         '#v389BkList .v389Bk .v426BkChip.v426BkStr.s-medium{background:#FEF3C7;color:#92400E}' +
         '#v389BkList .v389Bk .v426BkChip.v426BkStr.s-strong{background:#FEE2E2;color:#B91C1C}' +
         'html[data-theme="dark"] #v389BkList .v389Bk .v426BkChip.v426BkStr.s-light{background:#14532D;color:#86EFAC}' +
         'html[data-theme="dark"] #v389BkList .v389Bk .v426BkChip.v426BkStr.s-medium{background:#4A3608;color:#FDE68A}' +
         'html[data-theme="dark"] #v389BkList .v389Bk .v426BkChip.v426BkStr.s-strong{background:#4C1D1D;color:#FCA5A5}' +
         '#v389BkList .v389Bk .v426BkChip.v426BkEnd{background:#EFF6FF;color:#1D4ED8;font-variant-numeric:tabular-nums}' +
         'html[data-theme="dark"] #v389BkList .v389Bk .v426BkChip.v426BkEnd{background:#172033;color:#BFDBFE}';
    /* ⑤ BeeChat 가게 예약 카드 1줄 요약 칩 */
    s += '#ch3App #v406ShopList .ch3-room .v426ShopChip{display:block;max-width:100%;margin-top:1px;padding:1px 4px;border-radius:6px;background:rgba(29,78,216,.08);color:#1D4ED8;font-size:9px;font-weight:900;line-height:1.25;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         'html[data-theme="dark"] #ch3App #v406ShopList .ch3-room .v426ShopChip{background:rgba(147,197,253,.14);color:#BFDBFE}';
    /* ④-4 빠른 팁 프리셋 시트 */
    s += '#v426TipSheet{position:fixed;left:0;right:0;top:0;bottom:0;z-index:100270;display:flex;align-items:flex-end;justify-content:center;background:rgba(15,23,42,.5);padding:12px;box-sizing:border-box}' +
         '#v426TipSheet[hidden]{display:none !important}' +
         '.v426TipCard{width:100%;max-width:420px;max-height:86dvh;overflow-y:auto;background:#FFFFFF;color:#111318;border-radius:20px;padding:14px 14px 16px;box-sizing:border-box;display:flex;flex-direction:column;gap:9px;font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif;box-shadow:0 18px 44px rgba(15,23,42,.3)}' +
         'html[data-theme="dark"] .v426TipCard{background:#161A22;color:#F2F4F8}' +
         '.v426TipHead{display:flex;align-items:center;gap:8px}' +
         '.v426TipHead b{flex:1;min-width:0;font-size:16px;font-weight:900}' +
         '.v426TipCur{flex:none;padding:2px 8px;border-radius:999px;background:#FFF4CC;color:#7A5C00;font-size:11px;font-weight:900}' +
         'html[data-theme="dark"] .v426TipCur{background:#3A2E10;color:#F5D67A}' +
         '.v426TipX{flex:none;width:30px;height:30px;border:0;border-radius:50%;background:rgba(128,128,128,.16);color:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
         '.v426TipGrid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px}' +
         '.v426TipBtn{min-height:46px;padding:0 4px;border:1.5px solid #D9C27A;border-radius:12px;background:#FFFBE6;color:#2B2110;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer;white-space:nowrap}' +
         'html[data-theme="dark"] .v426TipBtn{background:#262B36;color:#F2F4F8;border-color:#5A5230}' +
         '.v426TipBtn.on{border-color:#2B2110;background:#FFD43B;color:#2B1D00}' +
         'html[data-theme="dark"] .v426TipBtn.on{background:#F5B301;color:#2B1D00;border-color:#F5B301}' +
         '.v426TipBtn.v426TipNone{font-size:12px;background:#FFFFFF;border-color:rgba(128,128,128,.35)}' +
         'html[data-theme="dark"] .v426TipBtn.v426TipNone{background:#1C2028}' +
         '.v426TipRow{display:flex;align-items:center;gap:6px}' +
         '#v426TipInput{flex:1;min-width:0;min-height:40px;padding:0 10px;border:1.5px solid rgba(128,128,128,.35);border-radius:10px;background:#FFFFFF;color:inherit;font-family:inherit;font-size:14px;font-weight:800;box-sizing:border-box}' +
         'html[data-theme="dark"] #v426TipInput{background:#11151C}' +
         '.v426TipApply{flex:none;min-height:40px;padding:0 14px;border:1.5px solid #2B2110;border-radius:10px;background:#FFD43B;color:#2B1D00;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
         '.v426TipNow{padding:8px 10px;border-radius:11px;background:#F1F5F9;color:#0F172A;font-size:12.5px;font-weight:900;text-align:center}' +
         'html[data-theme="dark"] .v426TipNow{background:#202633;color:#F2F4F8}' +
         '.v426TipNote{font-size:10.5px;font-weight:700;color:#64748B;text-align:center;line-height:1.4}' +
         'html[data-theme="dark"] .v426TipNote{color:#AAB3C2}';
    /* ⑥ 코스 등록/수정 폼 체크박스 정렬 — .v419MenuAdd input(100%·min-height 38px) 덮어쓰기 (마사지 전용 스코프) */
    s += '#v417Pos[data-v426-massage="1"] .v419MenuAdd .v419MenuChk{display:flex !important;align-items:center !important;gap:6px !important;min-height:0 !important;margin:0;line-height:1.35;white-space:normal}' +
         '#v417Pos[data-v426-massage="1"] .v419MenuAdd .v419MenuChk input[type="checkbox"]{flex:0 0 18px !important;width:18px !important;height:18px !important;min-width:18px !important;min-height:0 !important;max-width:18px !important;padding:0 !important;margin:0 !important;border-radius:4px !important;box-sizing:border-box !important;accent-color:#3182F6}' +
         '#v417Pos[data-v426-massage="1"] .v419MenuAdd .v419MenuChk span{flex:1 1 auto;min-width:0;font-size:12px;font-weight:800;line-height:1.35;color:#4E5968;text-align:left;white-space:normal;word-break:keep-all;overflow-wrap:anywhere}' +
         'html[data-theme="dark"] #v417Pos[data-v426-massage="1"] .v419MenuAdd .v419MenuChk span{color:#B0B8C1}';
    return s;
  }
  function injectCss() {
    try {
      if (el('v426Css')) return;
      var st = document.createElement('style'); st.id = 'v426Css'; st.type = 'text/css';
      st.appendChild(document.createTextNode(cssText()));
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     코스 등록/수정 폼 — 마사지 전용 속성 블록
     ===================================================================== */
  var DRAFT = null;
  var PENDING = null;

  function durChipsHtml(cur) {
    var h = '';
    for (var i = 0; i < DUR_CHIPS.length; i++) {
      var n = DUR_CHIPS[i];
      h += '<button type="button" class="v426Chip v426DurChip' + (cur === n ? ' on' : '') + '" data-v426-dur="' + n + '" aria-pressed="' + (cur === n ? 'true' : 'false') + '">' + esc(durLabel(n)) + '</button>';
    }
    return h;
  }
  function strChipsHtml(cur) {
    var h = '';
    for (var i = 0; i < STR_CODES.length; i++) {
      var c = STR_CODES[i];
      h += '<button type="button" class="v426Chip v426StrChip' + (cur === c ? ' on' : '') + '" data-v426-str="' + c + '" aria-pressed="' + (cur === c ? 'true' : 'false') + '">' + esc(strengthFull(c)) + '</button>';
    }
    return h;
  }
  function tipChipsHtml(cur) {
    var h = '';
    for (var i = 0; i < TIP_CODES.length; i++) {
      var c = TIP_CODES[i];
      h += '<button type="button" class="v426Chip v426TipChip' + (cur === c ? ' on' : '') + '" data-v426-tipg="' + c + '" aria-pressed="' + (cur === c ? 'true' : 'false') + '">' + esc(tipGuideText(c)) + '</button>';
    }
    return h;
  }
  function repaintDraftChips() {
    var box = el('v426CourseAttr'); if (!box || !DRAFT) return;
    var sc = qsa('.v426StrChip', box);
    for (var i = 0; i < sc.length; i++) { var on = String(sc[i].getAttribute('data-v426-str')) === DRAFT.strength; if (on) sc[i].classList.add('on'); else sc[i].classList.remove('on'); sc[i].setAttribute('aria-pressed', on ? 'true' : 'false'); }
    var tc = qsa('.v426TipChip', box);
    for (var j = 0; j < tc.length; j++) { var on2 = !DRAFT.tipCustom && String(tc[j].getAttribute('data-v426-tipg')) === DRAFT.tipGuide; if (on2) tc[j].classList.add('on'); else tc[j].classList.remove('on'); tc[j].setAttribute('aria-pressed', on2 ? 'true' : 'false'); }
    syncDurChipClass();
  }
  function syncDurChipClass() {
    var box = el('v426CourseAttr'); if (!box) return;
    var inp = el('v419MenuDur'); var cur = inp ? Math.round(Number(inp.value) || 0) : 0;
    var dc = qsa('.v426DurChip', box);
    for (var i = 0; i < dc.length; i++) { var on = Number(dc[i].getAttribute('data-v426-dur')) === cur; if (on) dc[i].classList.add('on'); else dc[i].classList.remove('on'); dc[i].setAttribute('aria-pressed', on ? 'true' : 'false'); }
  }
  function enhanceCourseForm(pos) {
    var form = qs('#v419MenuAdd', pos) || qs('#v419MenuEdit', pos);
    if (!form) { DRAFT = null; return; }
    var isEdit = form.id === 'v419MenuEdit';
    var editKey = ''; try { editKey = String((U417().pos.C || {}).menuEdit || ''); } catch (e0) { }
    var itemId = '';
    if (isEdit && editKey) { var pv = editKey.split('|'); var f = findCourse(pv[0], pv[1]); if (f) itemId = String(f.item.id || f.item.name || ''); }
    var tag = isEdit ? ('e:' + itemId) : 'a';
    if (!DRAFT || form.getAttribute('data-v426-draft') !== tag) {
      form.setAttribute('data-v426-draft', tag);
      var mm = (isEdit && itemId) ? metaGet(shopId426(), itemId) : {};
      DRAFT = {
        isEdit: isEdit, itemId: itemId,
        strength: normStrength(mm.strength) || 'medium',
        tipGuide: mm.tipGuide ? String(mm.tipGuide) : 'free',
        oilNote: mm.oilNote ? String(mm.oilNote) : '',
        tipCustom: ''
      };
      if (DRAFT.tipGuide.indexOf('custom:') === 0) { DRAFT.tipCustom = DRAFT.tipGuide.slice(7); DRAFT.tipGuide = ''; }
    }
    var inpDur = el('v419MenuDur');
    var curDur = inpDur ? Math.round(Number(inpDur.value) || 0) : 0;
    if (inpDur) { try { inpDur.setAttribute('placeholder', t426('durationPh')); } catch (e1) { } }
    var sel = el('v419MenuSec'); if (sel) { try { sel.setAttribute('aria-label', t426('room')); } catch (e2) { } }
    var old = el('v426CourseAttr');
    if (old) {
      if (old.parentNode === form) { repaintDraftChips(); return; }
      if (old.parentNode) old.parentNode.removeChild(old);
    }
    var box = document.createElement('div'); box.id = 'v426CourseAttr'; box.className = 'v426Attr'; box.setAttribute('data-v426-attr', '1');
    var h = '<div class="v426AttrRow"><b class="v426AttrLab">' + esc(t426('duration')) + '</b><div class="v426Chips" role="group" aria-label="' + esc(t426('duration')) + '">' + durChipsHtml(curDur) + '</div></div>' +
      '<div class="v426AttrRow"><b class="v426AttrLab">' + esc(t426('strength')) + '</b><div class="v426Chips" role="group" aria-label="' + esc(t426('strength')) + '">' + strChipsHtml(DRAFT.strength) + '</div></div>' +
      '<div class="v426AttrRow"><b class="v426AttrLab">' + esc(t426('tipGuide')) + '</b><div class="v426Chips" role="group" aria-label="' + esc(t426('tipGuide')) + '">' + tipChipsHtml(DRAFT.tipGuide) + '</div>' +
      '<div class="v426AttrSub"><input type="text" class="v426AttrInp" id="v426TipGuideCustom" maxlength="30" placeholder="' + esc(t426('tipCustomPh')) + '" value="' + esc(DRAFT.tipCustom || '') + '" aria-label="' + esc(t426('tipGuide')) + ' ' + esc(t426('tipCustomPh')) + '"></div></div>' +
      '<div class="v426AttrRow"><b class="v426AttrLab">' + esc(t426('oil')) + '</b><input type="text" class="v426AttrInp" id="v426OilNote" maxlength="60" placeholder="' + esc(t426('oilPh')) + '" value="' + esc(DRAFT.oilNote || '') + '" aria-label="' + esc(t426('oil')) + '"></div>';
    box.innerHTML = h;
    var saveBtn = qs('.v419MenuAddSave', form);
    if (saveBtn && saveBtn.parentNode === form) form.insertBefore(box, saveBtn); else form.appendChild(box);
    repaintDraftChips();
  }

  /* =====================================================================
     코스 타일 소요 시간 · 메뉴판 관리 속성 요약
     ===================================================================== */
  function addTileDurations(pos) {
    var tiles = qsa('.v419Tile[data-v419-tile]', pos); var sid = shopId426();
    for (var i = 0; i < tiles.length; i++) {
      var t = tiles[i];
      var ssid = String(t.getAttribute('data-v419-sec') || ''); var iid = String(t.getAttribute('data-v419-tile') || '');
      var f = findCourse(ssid, iid); if (!f) continue;
      var m = courseMeta(sid, f.item);
      var old = qs('.v426TileDur', t);
      if (m.durationMin > 0) {
        var lab = durLabel(m.durationMin);
        if (!old) { old = document.createElement('em'); old.className = 'v426TileDur'; t.appendChild(old); }
        if (old.textContent !== lab) old.textContent = lab;
      } else if (old && old.parentNode) old.parentNode.removeChild(old);
    }
  }
  function enhanceMngMeta(pos) {
    var rows = qsa('.v419MngRow[data-v419-mng]', pos); var sid = shopId426();
    for (var i = 0; i < rows.length; i++) {
      var row = rows[i]; var pv = String(row.getAttribute('data-v419-mng') || '').split('|');
      var f = findCourse(pv[0], pv[1]); if (!f) continue;
      var m = courseMeta(sid, f.item);
      var parts = [];
      if (m.strength) parts.push(t426('strength') + ' ' + strengthBadge(m.strength));
      if (m.tipGuide) parts.push(t426('tipGuide') + ' ' + tipGuideText(m.tipGuide));
      if (m.oilNote) parts.push(m.oilNote);
      var old = qs('.v426MngMeta426', row);
      if (!parts.length) { if (old && old.parentNode) old.parentNode.removeChild(old); continue; }
      var txt = parts.join(' · ');
      if (!old) { old = document.createElement('small'); old.className = 'v426MngMeta426'; row.appendChild(old); }
      if (old.textContent !== txt) old.textContent = txt;
    }
  }

  /* =====================================================================
     ④-3 장바구니 상단 요청 1줄 요약
     ===================================================================== */
  function buildCartReq(c) {
    if (!c) return '';
    var b = c.bookingId ? findBooking(c.bookingId) : null;
    var memo = b ? String(b.memo || '') : '';
    if (!memo) return '';
    var req = parseRequest(memo);
    if (!req.code && !req.oil) return '';
    var parts = [t426('request')];
    if (req.code) parts.push(strengthFull(req.code));
    if (req.oil) parts.push(req.oil);
    return parts.join(' · ');
  }
  function addCartReq(pos) {
    var cart = el('v419PosCart', pos) || el('v419PosCart'); if (!cart) return;
    var old = el('v426CartReq');
    var c = null; try { c = U417().pos.cart(); } catch (e0) { }
    var txt = buildCartReq(c);
    if (!txt) { if (old && old.parentNode) old.parentNode.removeChild(old); return; }
    if (!old) { old = document.createElement('div'); old.id = 'v426CartReq'; old.className = 'v426CartReq'; old.setAttribute('role', 'note'); cart.insertBefore(old, cart.firstChild); }
    if (old.textContent !== txt) { old.textContent = txt; old.setAttribute('aria-label', txt); }
  }

  /* =====================================================================
     ④-4 빠른 팁 프리셋 시트
     ===================================================================== */
  var TIPOPEN = false;
  function curCurrency() {
    var c = '';
    try { var w = W389(); var sh = w && w.state ? (w.state().shop || null) : null; if (sh && sh.currency) c = String(sh.currency); } catch (e0) { }
    if (!c) {
      try {
        var secs = allSections();
        for (var i = 0; i < secs.length && !c; i++) { var its = secs[i].items || []; for (var k = 0; k < its.length && !c; k++) if (its[k] && its[k].currency) c = String(its[k].currency); }
      } catch (e1) { }
    }
    if (!c) { try { var arr = allBookings(); for (var b = 0; b < arr.length && !c; b++) if (arr[b] && arr[b].currency) c = String(arr[b].currency); } catch (e2) { } }
    return c || 'THB';
  }
  function tipPresets426(cur) {
    cur = String(cur || '').toUpperCase();
    if (cur === 'THB') return [50, 100, 200];
    if (cur === 'KRW') return [3000, 5000, 10000];
    if (cur === 'USD') return [3, 5, 10];
    return [5, 10, 20];
  }
  function moneyNum(n) { return comma(Math.max(0, Math.round(Number(n) || 0))); }
  function curTip() { try { return Math.max(0, Math.round(Number(U417().pos.tip()) || 0)); } catch (e) { return 0; } }
  function curTotal() { try { return Math.max(0, Math.round(Number(U417().pos.total()) || 0)); } catch (e) { return 0; } }
  function ensureTipDom() {
    var d = el('v426TipSheet'); if (d) return d;
    d = document.createElement('div'); d.id = 'v426TipSheet'; d.className = 'v426TipOv'; d.hidden = true;
    (document.body || document.documentElement).appendChild(d);
    return d;
  }
  function openTip() {
    if (!isMassage()) return false;
    var d = ensureTipDom(); TIPOPEN = true; renderTip(); d.hidden = false; return true;
  }
  function closeTip() { var d = el('v426TipSheet'); if (d) d.hidden = true; TIPOPEN = false; }
  function tipIsOpen() { var d = el('v426TipSheet'); return !!(d && !d.hidden); }
  function renderTip() {
    var d = el('v426TipSheet'); if (!d) return;
    var l = lang426(); var cur = curCurrency(); var pres = tipPresets426(cur); var tip = curTip(); var total = curTotal();
    var h = '<div class="v426TipCard" role="dialog" aria-modal="true" aria-label="' + esc(t426('tipSheet', l)) + '">' +
      '<div class="v426TipHead"><b>' + esc(t426('tipSheet', l)) + '</b><span class="v426TipCur">' + esc(cur) + '</span><button type="button" class="v426TipX" id="v426TipClose" aria-label="' + esc(t426('close', l)) + '">✕</button></div>' +
      '<div class="v426TipGrid" role="group" aria-label="' + esc(t426('tipSheet', l)) + '">';
    for (var i = 0; i < pres.length; i++) {
      var p = pres[i];
      h += '<button type="button" class="v426TipBtn' + (tip === p ? ' on' : '') + '" data-v426-tip="' + p + '">+' + esc(moneyNum(p)) + '</button>';
    }
    h += '<button type="button" class="v426TipBtn v426TipNone' + (tip === 0 ? ' on' : '') + '" data-v426-tip="0">' + esc(t426('tipNone', l)) + '</button>';
    h += '</div>' +
      '<div class="v426TipRow"><input type="number" id="v426TipInput" inputmode="numeric" min="0" step="1" placeholder="' + esc(t426('tipDirectPh', l)) + '" value="' + (tip > 0 ? String(tip) : '') + '" aria-label="' + esc(t426('tipDirectPh', l)) + '">' +
      '<button type="button" class="v426TipApply" id="v426TipApply" data-v426-tip-apply="1">' + esc(t426('tipApply', l)) + '</button></div>' +
      '<div class="v426TipNow" id="v426TipNow">' + esc(t426('tipNow', l)) + ' +' + esc(moneyNum(tip)) + ' ' + esc(cur) + ' · ' + esc(t426('total', l)) + ' ' + esc(moneyNum(total)) + ' ' + esc(cur) + '</div>' +
      '<div class="v426TipNote">' + esc(t426('tipNote', l)) + '</div></div>';
    d.innerHTML = h;
  }
  function applyTip(n) {
    n = Math.max(0, Math.round(Number(n) || 0));
    try { U417().pos.tipSet(n); } catch (e0) { }
    try { if (isMassage()) enhancePos(); } catch (e1) { }
    if (tipIsOpen()) renderTip();
    return curTip();
  }

  /* =====================================================================
     ③ 예약 카드 · ⑤ [가게] 카드
     ===================================================================== */
  function enhanceBk() {
    try {
      var list = el('v389BkList'); if (!list) return;
      var ms = isMassage();
      var cards = qsa('.v389Bk[data-v389-bk]', list);
      for (var i = 0; i < cards.length; i++) {
        var card = cards[i];
        var old = qs('.v426BkMeta', card);
        if (!ms) { if (old && old.parentNode) old.parentNode.removeChild(old); continue; }
        var bid = String(card.getAttribute('data-v389-bk') || '');
        var b = findBooking(bid); if (!b) continue;
        var info = bkMetaInfo(b); if (!info.html) continue;
        if (!old) {
          old = document.createElement('div'); old.className = 'v426BkMeta'; old.setAttribute('data-v426-bk', bid);
          var sum = qs('.v419BkSum', card);
          if (sum && sum.nextSibling) card.insertBefore(old, sum.nextSibling);
          else if (sum) card.appendChild(old);
          else card.insertBefore(old, card.firstChild);
        }
        if (old.getAttribute('data-v426-sig') !== info.sig) { old.innerHTML = info.html; old.setAttribute('data-v426-sig', info.sig); }
      }
    } catch (e) { }
  }
  function enhanceShop() {
    try {
      var list = el('v406ShopList'); if (!list) return;
      var ms = isMassage();
      var rows = qsa('.ch3-room', list);
      for (var i = 0; i < rows.length; i++) {
        var row = rows[i];
        var old = qs('.v426ShopChip', row);
        if (!ms) { if (old && old.parentNode) old.parentNode.removeChild(old); continue; }
        var rid = String(row.getAttribute('data-v393-bkroom') || '');
        var b = findBookingByRoom(rid); var txt = '';
        if (b) {
          var l = lang426();
          var sid = String(b.shopId || shopId426());
          var it = b.itemId ? findCourseById(b.itemId) : null;
          var mm = b.itemId ? metaGet(sid, b.itemId) : {};
          var dur = Number(b.durationMin) || Number(it && it.durationMin) || Number(mm.durationMin) || 0;
          var req = parseRequest(b.memo);
          var code = req.code || normStrength(mm.strength) || 'medium';
          var nm = trimStr(b.itemName || b.sectionName || '');
          var parts = [];
          if (nm) parts.push(nm);
          if (dur > 0) parts.push(durLabel(dur, l));
          parts.push(strengthBadge(code, l));
          txt = parts.join(' · ');
        }
        if (!txt) { if (old && old.parentNode) old.parentNode.removeChild(old); continue; }
        if (!old) { old = document.createElement('span'); old.className = 'v426ShopChip'; row.appendChild(old); }
        if (old.textContent !== txt) old.textContent = txt;
      }
    } catch (e) { }
  }

  /* v417 내부 renderPos() 호출(래퍼 우회)로 날짜가 원문으로 덮여도 즉시 다시 컴팩트 */
  var DATE_MO = null;
  function watchDate(de) {
    if (!de || DATE_MO || typeof window.MutationObserver === 'undefined') return;
    try {
      DATE_MO = new MutationObserver(function (muts) {
        try {
          var d = el('v417PosDate'); if (!d || !isMassage()) return;
          var cur = String(d.textContent || '');
          if (/^\d{4}-\d{2}-\d{2}$/.test(cur)) {
            d.setAttribute('data-v426-full', cur); d.setAttribute('title', cur); d.setAttribute('aria-label', cur);
            d.textContent = cur.slice(5);
          }
        } catch (e0) { }
      });
      DATE_MO.observe(de, { childList: true, characterData: true, subtree: true });
    } catch (e1) { }
  }

  /* =====================================================================
     ④ enhancePos — renderPos 직후 DOM 보강
     ===================================================================== */
  function enhancePos() {
    try {
      var pos = el('v417Pos'); if (!pos) return;
      var ms = isMassage();
      if (!ms) {
        try { if (pos.getAttribute('data-v426-massage')) pos.removeAttribute('data-v426-massage'); } catch (e0) { }
        try {
          var dr = el('v417PosDate');
          if (dr) {
            var fr = String(dr.getAttribute('data-v426-full') || '');
            var cr = String(dr.textContent || '');
            if (/^\d{4}-\d{2}-\d{2}$/.test(fr) && cr !== fr) { dr.textContent = fr; }
          }
        } catch (eR) { }
        closeTip(); return;
      }
      pos.setAttribute('data-v426-massage', '1');
      /* 날짜 컴팩트 표기: 2027-01-01 → 01-01 (잘림 방지) */
      var de = el('v417PosDate');
      if (de) {
        var cur = String(de.textContent || '');
        var full = String(de.getAttribute('data-v426-full') || '');
        if (/^\d{4}-\d{2}-\d{2}$/.test(cur)) { full = cur; de.setAttribute('data-v426-full', full); de.setAttribute('title', full); de.setAttribute('aria-label', full); de.textContent = cur.slice(5); }
        else if (full && /^\d{4}-\d{2}-\d{2}$/.test(full) && cur !== full.slice(5)) { de.textContent = full.slice(5); }
        watchDate(de);
      }
      var pairs = termPairs(lang426());
      applyTermsToRoot(pos, pairs, lang426());
      addTileDurations(pos);
      addCartReq(pos);
      enhanceCourseForm(pos);
      enhanceMngMeta(pos);
    } catch (e) { }
  }

  /* =====================================================================
     이벤트 — window 캡처 단계 (v417 document 캡처보다 먼저)
     ===================================================================== */
  function onWinClick426(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      /* 팁 시트 내부 */
      if (tg.closest('#v426TipSheet')) {
        var sheet = tg.closest('#v426TipSheet');
        if (tg.closest('#v426TipClose')) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } closeTip(); return; }
        var tb = tg.closest('[data-v426-tip]');
        if (tb) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e1) { } applyTip(Number(tb.getAttribute('data-v426-tip')) || 0); return; }
        if (tg.closest('[data-v426-tip-apply]')) {
          try { ev.preventDefault(); ev.stopPropagation(); } catch (e2) { }
          var ti = el('v426TipInput'); applyTip(ti ? Number(ti.value) || 0 : 0); return;
        }
        if (tg === sheet) { closeTip(); return; }
        try { ev.stopPropagation(); } catch (e3) { }
        return;
      }
      if (!isMassage()) return;
      /* [팁] 버튼 — v417 인라인 팁 패널 대신 통화별 프리셋 시트 */
      if (tg.closest('#v419ActTip')) {
        try { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e4) { }
        openTip(); return;
      }
      /* 코스 속성 칩 */
      var dchip = tg.closest('[data-v426-dur]');
      if (dchip) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e5) { }
        var dv = String(dchip.getAttribute('data-v426-dur') || ''); var di = el('v419MenuDur'); if (di) di.value = dv;
        syncDurChipClass(); return;
      }
      var schip = tg.closest('[data-v426-str]');
      if (schip) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e6) { }
        if (DRAFT) { DRAFT.strength = normStrength(schip.getAttribute('data-v426-str')) || 'medium'; repaintDraftChips(); }
        return;
      }
      var tchip = tg.closest('[data-v426-tipg]');
      if (tchip) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e7) { }
        if (DRAFT) { DRAFT.tipGuide = String(tchip.getAttribute('data-v426-tipg') || 'free'); DRAFT.tipCustom = ''; var ci = el('v426TipGuideCustom'); if (ci) ci.value = ''; repaintDraftChips(); }
        return;
      }
      /* 코스 저장 직전 캡처 — v417 저장은 그대로 진행시키고, 저장 성공 후 메타를 보조 저장 */
      var saveBtn = tg.closest('[data-v419-menu-save],[data-v419-menu-edit-save]');
      if (saveBtn) { prepareMenuSave(saveBtn); return; }
    } catch (e) { }
  }
  function onWinInput426(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.getAttribute) return;
      if (tg.id === 'v419MenuDur') { syncDurChipClass(); return; }
      if (tg.id === 'v426OilNote') { if (DRAFT) DRAFT.oilNote = String(tg.value || ''); return; }
      if (tg.id === 'v426TipGuideCustom') {
        if (DRAFT) { DRAFT.tipCustom = String(tg.value || ''); if (!trimStr(DRAFT.tipCustom)) { DRAFT.tipCustom = ''; DRAFT.tipGuide = 'free'; } repaintDraftChips(); }
        return;
      }
    } catch (e) { }
  }
  function prepareMenuSave(btn) {
    var form = btn.closest('#v419MenuAdd') || btn.closest('#v419MenuEdit') || el('v419MenuAdd') || el('v419MenuEdit');
    if (!form) return;
    var isEdit = form.id === 'v419MenuEdit';
    var before = {};
    var secs = allSections();
    for (var i = 0; i < secs.length; i++) { var its = secs[i].items || []; for (var k = 0; k < its.length; k++) if (its[k]) before[String(its[k].id || its[k].name)] = 1; }
    var editKey = ''; try { editKey = String((U417().pos.C || {}).menuEdit || ''); } catch (e0) { }
    var d = DRAFT || {};
    var custom = trimStr(d.tipCustom || '').replace(/\s+/g, ' ').slice(0, 60);
    var tipGuide = custom ? ('custom:' + custom) : String(d.tipGuide || 'free');
    var meta = { strength: normStrength(d.strength) || 'medium', tipGuide: tipGuide, oilNote: trimStr(d.oilNote || '').replace(/\s+/g, ' ').slice(0, 60) };
    PENDING = { isEdit: isEdit, editKey: editKey, before: before, meta: meta, shopId: shopId426() };
    try { setTimeout(finishMenuSave, 30); } catch (e1) { }
  }
  function finishMenuSave() {
    var p = PENDING; PENDING = null; if (!p) return;
    try {
      if (el('v419MenuAdd') || el('v419MenuEdit')) return; /* 검증 실패 — 폼이 열린 채 남아 있음 */
      var item = null;
      if (p.isEdit) { var pv = String(p.editKey).split('|'); var f = findCourse(pv[0], pv[1]); if (f) item = f.item; }
      else {
        var secs = allSections();
        for (var i = 0; i < secs.length && !item; i++) { var its = secs[i].items || []; for (var k = 0; k < its.length; k++) if (its[k] && !p.before[String(its[k].id || its[k].name)]) { item = its[k]; break; } }
      }
      if (!item) return;
      var iid = String(item.id || item.name);
      var meta = p.meta; meta.durationMin = Math.max(0, Math.round(Number(item.durationMin) || 0));
      metaSet(p.shopId, iid, meta);
      enhancePos();
    } catch (e) { }
  }

  /* =====================================================================
     래퍼 · 주기 동기화
     ===================================================================== */
  function wrapRenderPos() {
    try {
      var u = U417(); if (!u || typeof u.renderPos !== 'function' || u.renderPos.__v426w) return;
      var o = u.renderPos;
      var w = function () { var r = o.apply(this, arguments); try { enhancePos(); } catch (e0) { } return r; };
      w.__v426w = true; u.renderPos = w;
    } catch (e) { }
  }
  function wrapOwnerRender() {
    try {
      var w389 = W389(); if (!w389 || typeof w389._render !== 'function' || w389._render.__v426w) return;
      var o = w389._render;
      var f = function () { var r = o.apply(this, arguments); try { enhanceBk(); } catch (e0) { } return r; };
      f.__v426w = true; w389._render = f;
    } catch (e) { }
  }
  function wrapShopApply() {
    try {
      var x = U421(); if (!x || !x.shop || typeof x.shop.apply !== 'function' || x.shop.apply.__v426w) return;
      var o = x.shop.apply;
      var f = function () { var r = o.apply(this, arguments); try { enhanceShop(); } catch (e0) { } return r; };
      f.__v426w = true; x.shop.apply = f;
    } catch (e) { }
  }
  var LAST_LANG426 = '';
  function tick426() {
    try {
      wrapRenderPos(); wrapOwnerRender(); wrapShopApply();
      var l = lang426(); var langChanged = l !== LAST_LANG426; LAST_LANG426 = l;
      var ms = isMassage();
      if (ms) {
        enhancePos(); enhanceBk(); enhanceShop();
        var pairs = termPairs(l);
        applyTermsToRoot(el('v389Win'), pairs, l);
        applyTermsToRoot(el('v381OwnerModal'), pairs, l);
        if (TIPOPEN || tipIsOpen()) { if (!TIPOPEN) TIPOPEN = true; renderTip(); }
      } else {
        enhancePos(); enhanceBk(); enhanceShop(); closeTip();
        try { revertTermsToRoot(el('v417Pos')); revertTermsToRoot(el('v389Win')); revertTermsToRoot(el('v381OwnerModal')); } catch (eRv) { }
      }
    } catch (e) { }
  }

  /* =====================================================================
     초기화 · API
     ===================================================================== */
  function init426() {
    try { injectCss(); } catch (e0) { }
    try { window.addEventListener('click', onWinClick426, true); } catch (e1) { }
    try { window.addEventListener('input', onWinInput426, true); } catch (e2) { }
    try { window.addEventListener('change', onWinInput426, true); } catch (e3) { }
    try { wrapRenderPos(); wrapOwnerRender(); wrapShopApply(); } catch (e4) { }
    try { tick426(); } catch (e5) { }
    try { setInterval(tick426, 500); } catch (e6) { }
    try { setTimeout(tick426, 350); } catch (e7) { }
  }

  window.jb426Massage = {
    version: VERSION, L7: L7.slice(), T: T, LS: { META: LS_META },
    lang: lang426, t: function (k) { return t426(k); }, isMassage: isMassage, shopId: shopId426, cat: catOf426,
    durLabel: function (n) { return durLabel(n); }, strengthLabel: function (c) { return strengthFull(c); }, strengthBadge: function (c) { return strengthBadge(c); },
    normStrength: normStrength, tipGuideText: function (v) { return tipGuideText(v); },
    terms: { pairs: termPairs, apply: applyTermsToRoot, replace: replaceStr },
    meta: { all: metaAll, get: metaGet, set: metaSet, course: courseMeta },
    course: { sections: allSections, find: findCourse, findById: findCourseById, meta: courseMeta, saveMeta: metaSet },
    request: parseRequest,
    bk: { info: bkMetaInfo, endTime: endTimeOf },
    tip: {
      open: openTip, close: closeTip, presets: tipPresets426, apply: applyTip, isOpen: tipIsOpen, currency: curCurrency,
      current: curTip, total: curTotal
    },
    enhance: { pos: enhancePos, bk: enhanceBk, shop: enhanceShop, all: function () { enhancePos(); enhanceBk(); enhanceShop(); } },
    wrap: { renderPos: wrapRenderPos, ownerRender: wrapOwnerRender, shopApply: wrapShopApply },
    tick: tick426
  };

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init426);
    else init426();
  } catch (eI) { }
})();
