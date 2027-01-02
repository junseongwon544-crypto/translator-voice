/* =====================================================================
   v338 🧹 누수·타이머 정리 + UI 정리(정지 버튼 삭제 · 방금 모드 1탭 켜기 · 태극기 이동 · 중복 재개 숨김)
        + 비서·커뮤니티 등급 잠금 짧은 토스트 + 🧪 운영자/무료 유저 테스트 전환
     ① 누수·버벅임 안전 정리
        · v338PollSkip(name) — document.hidden 이면 true (상시 폴링 모듈들이 숨은 화면에서 쉬게)
        · 대화 중 TTS 완료 콜백이 오지 않아 speaking 이 고착됐을 때(25초 초과) 스스로 풀고 다시 듣기
          (Native.speak 가드 최대 20초 · speakStereo 가드 최대 22초보다 조금 길게)
        · 이 모듈의 tick 은 문서가 숨으면 DOM 을 건드리지 않는다
     ② ⏹ 번역 정지(#stopSpeakBtn) 삭제 — CSS 로 완전히 숨긴다 (DOM ID·핸들러는 호환용으로 유지)
     ③ 방금 모드 1탭 켜기(#v338QuickLastBtn) — #v337ModeBtn 바로 옆. 마지막에 쓰던 모드를 기억해
        대화 모드가 꺼져 있을 때 1번 누르면 폴더 없이 그대로 시작. 켜져 있으면 숨김
     ⑦ 태극기 차례 전환(#dialogSwitch)을 맨 위 언어 줄(.langbar) 마지막 버튼 옆으로 옮긴다
     ⑧ 중복 ▶ 재개(#v316PauseBtn) 숨김 — 화면 중앙 대기 배너(#v327PauseBanner)가 같은 역할
     ⑥ 🧪 운영자 모드 / 무료 유저 모드 (숨은 테스트 패널 — 버전 글씨 7회 연속 탭 또는 ?jbdebug=1)
        · 운영자 모드: 모든 기능·권한 허용 (jbGetTier → premium · 잠금·횟수 제한 우회)
        · 무료 유저 모드: 실제 무료 유저가 보는 화면·잠금·토스트 그대로 (jbGetTier → free)
        · 기본값은 항상 일반 정책 — localStorage jb338_test_mode 가 있을 때만 오버라이드
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var T = {
    quick: { ko:'방금 모드', en:'Last mode', ja:'直前モード', zh:'上次模式', th:'โหมดล่าสุด', vi:'Chế độ vừa dùng', es:'Último modo', ru:'Последний режим' },
    quickAria: { ko:'방금 모드 1탭 켜기 — 바로 시작', en:'Start last mode in one tap', ja:'前回のモードを1タップで開始', zh:'一键开始上次模式', th:'เริ่มโหมดล่าสุดใน 1 แตะ', vi:'Bật lại chế độ trước trong 1 chạm', es:'Iniciar el último modo en un toque', ru:'Запуск последнего режима в одно касание' },
    tpHead: { ko:'🧪 테스트 등급 전환', en:'🧪 Test tier switch', ja:'🧪 テスト区分切替', zh:'🧪 测试等级切换', th:'🧪 สลับระดับทดสอบ', vi:'🧪 Chuyển cấp thử nghiệm', es:'🧪 Cambio de nivel de prueba', ru:'🧪 Переключение тестового уровня' },
    tpHint: { ko:'일반 유저에게는 숨겨진 테스트용이에요 · 기본은 항상 일반 정책', en:'Hidden test tool · default is always the normal policy', ja:'一般ユーザーには非表示のテスト用 · 既定は常に通常ポリシー', zh:'对普通用户隐藏的测试工具 · 默认始终为普通策略', th:'เครื่องมือทดสอบที่ซ่อนจากผู้ใช้ทั่วไป · ค่าเริ่มต้นเป็นนโยบายปกติเสมอ', vi:'Công cụ thử ẩn với người dùng thường · mặc định luôn là chính sách thường', es:'Herramienta de prueba oculta · por defecto siempre la política normal', ru:'Скрытый инструмент тестирования · по умолчанию всегда является обычной политикой' },
    opBtn: { ko:'🛠 운영자 모드 — 전 권한(글쓰기·방 개설·삭제)', en:'🛠 Operator mode — full permissions (post, create rooms, delete)', ja:'🛠 運営者モード — 全権限（投稿・部屋作成・削除）', zh:'🛠 运营者模式 — 全部权限（发帖·建房·删除）', th:'🛠 โหมดผู้ดูแล — สิทธิ์เต็ม (โพสต์ · สร้างห้อง · ลบ)', vi:'🛠 Chế độ quản trị — toàn quyền (đăng bài · tạo phòng · xóa)', es:'🛠 Modo operador — permisos totales (publicar, crear salas, borrar)', ru:'🛠 Режим оператора — полные разрешения (публиковать, создавать комнаты, удалять)' },
    freeBtn: { ko:'👤 무료 유저 모드', en:'👤 Free user mode', ja:'👤 無料ユーザーモード', zh:'👤 免费用户模式', th:'👤 โหมดผู้ใช้ฟรี', vi:'👤 Chế độ người dùng miễn phí', es:'👤 Modo usuario gratis', ru:'👤 Бесплатный пользовательский режим' },
    offBtn: { ko:'↺ 일반(끄기)', en:'↺ Normal (off)', ja:'↺ 通常(オフ)', zh:'↺ 普通（关闭）', th:'↺ ปกติ (ปิด)', vi:'↺ Bình thường (tắt)', es:'↺ Normal (apagado)', ru:'↺ Нормальный (выкл.)' },
    opState: { ko:'지금: 운영자 모드 — 전 권한 허용 (글쓰기 · 방 개설 · 삭제 테스트)', en:'Now: Operator mode — full permissions (posting, creating rooms, delete tests)', ja:'今: 運営者モード — 全権限を許可（投稿・部屋作成・削除テスト）', zh:'当前：运营者模式 — 允许全部权限（发帖·建房·删除测试）', th:'ตอนนี้: โหมดผู้ดูแล — สิทธิ์เต็ม (โพสต์ · สร้างห้อง · ทดสอบลบ)', vi:'Hiện tại: Chế độ quản trị — toàn quyền (đăng bài · tạo phòng · thử xóa)', es:'Ahora: Modo operador — permisos totales (publicar, crear salas, pruebas de borrado)', ru:'Теперь: Режим оператора — полные права (публикация, создание комнат, удаление тестов)' },
    freeState: { ko:'지금: 무료 유저 모드 — 실제 무료 화면·잠금·토스트', en:'Now: Free user mode — real free screen, locks and toasts', ja:'今: 無料ユーザーモード — 実際の無料画面・ロック・トースト', zh:'当前：免费用户模式 — 真实的免费界面、锁定和提示', th:'ตอนนี้: โหมดผู้ใช้ฟรี — หน้าจอ ล็อก และทอสต์ของผู้ใช้ฟรีจริง', vi:'Hiện tại: Chế độ người dùng miễn phí — giao diện, khóa và thông báo thật', es:'Ahora: Modo usuario gratis — pantalla, bloqueos y avisos reales', ru:'Теперь: Бесплатный пользовательский режим — настоящий бесплатный экран, блокировки и всплывающие уведомления.' },
    normalState: { ko:'지금: 일반 정책', en:'Now: normal policy', ja:'今: 通常ポリシー', zh:'当前：普通策略', th:'ตอนนี้: นโยบายปกติ', vi:'Hiện tại: chính sách thường', es:'Ahora: política normal', ru:'Сейчас: нормальная политика' },
    opToast: { ko:'🛠 운영자 모드 켬 — 전 권한(글쓰기·방 개설·삭제 테스트) 허용', en:'🛠 Operator mode on — full permissions (post, create rooms, delete tests)', ja:'🛠 運営者モードON — 全権限（投稿・部屋作成・削除テスト）を許可', zh:'🛠 已开启运营者模式 — 允许全部权限（发帖·建房·删除测试）', th:'🛠 เปิดโหมดผู้ดูแลแล้ว — สิทธิ์เต็ม (โพสต์ · สร้างห้อง · ทดสอบลบ)', vi:'🛠 Đã bật chế độ quản trị — toàn quyền (đăng bài · tạo phòng · thử xóa)', es:'🛠 Modo operador activado — permisos totales (publicar, crear salas, pruebas de borrado)', ru:'🛠 Режим оператора включен — полные разрешения (публиковать, создавать комнаты, удалять тесты)' },
    freeToast: { ko:'👤 무료 유저 모드 켬 — 실제 무료 화면·잠금·토스트', en:'👤 Free user mode on — real free screen, locks, toasts', ja:'👤 無料ユーザーモードON — 実際の無料画面・ロック・トースト', zh:'👤 已开启免费用户模式 — 真实的免费界面、锁定和提示', th:'👤 เปิดโหมดผู้ใช้ฟรีแล้ว — หน้าจอ ล็อก และทอสต์จริง', vi:'👤 Đã bật chế độ người dùng miễn phí — giao diện, khóa, thông báo thật', es:'👤 Modo usuario gratis activado — pantalla, bloqueos y avisos reales', ru:'👤 Включен бесплатный режим пользователя — настоящий бесплатный экран, блокировки, тосты.' },
    offToast: { ko:'↺ 일반 정책으로 되돌렸어요', en:'↺ Back to normal policy', ja:'↺ 通常ポリシーに戻しました', zh:'↺ 已恢复普通策略', th:'↺ กลับเป็นนโยบายปกติแล้ว', vi:'↺ Đã quay về chính sách thường', es:'↺ Vuelta a la política normal', ru:'↺ Возврат к обычной политике' },
    panelOpen: { ko:'🧪 테스트 패널이 열렸어요 (⚙️ 설정 맨 아래)', en:'🧪 Test panel opened (bottom of ⚙️ Settings)', ja:'🧪 テストパネルを開きました（⚙️ 設定の最下部）', zh:'🧪 已打开测试面板（⚙️ 设置最下方）', th:'🧪 เปิดแผงทดสอบแล้ว (ด้านล่างสุดของ ⚙️ ตั้งค่า)', vi:'🧪 Đã mở bảng thử nghiệm (cuối ⚙️ Cài đặt)', es:'🧪 Panel de prueba abierto (abajo de ⚙️ Ajustes)', ru:'🧪 Открыта тестовая панель (внизу ⚙️ Настройки)' },
    tpClose: { ko:'✕ 테스트 패널 닫기', en:'✕ Close test panel', ja:'✕ テストパネルを閉じる', zh:'✕ 关闭测试面板', th:'✕ ปิดแผงทดสอบ', vi:'✕ Đóng bảng thử nghiệm', es:'✕ Cerrar panel de prueba', ru:'✕ Закрыть тестовую панель' }
  };
  var LS_LAST = 'jb338_last_mode';
  var LS_TEST_MODE = 'jb338_test_mode';
  var LS_TEST_PANEL = 'jb338_test_panel';
  var SPEAK_STUCK_MS = 25000;
  var TAP_N = 7, TAP_SPAN_MS = 5000;
  var lastCache = '';
  var speakOnAt = 0, speakStuckN = 0;
  var pollSkips = {};
  var tapCount = 0, tapFirstAt = 0;
  var lastTierToast = { kind:'', at:0 };

  function nowMs(){ try{ return Date.now(); }catch(e){ return 0; } }
  function el(id){ try{ return (typeof document !== 'undefined' && document && document.getElementById) ? document.getElementById(id) : null; }catch(e){ return null; } }
  function lsGet(k){ try{ return window.localStorage.getItem(k); }catch(e){ return null; } }
  function lsSet(k, v){ try{ window.localStorage.setItem(k, String(v)); }catch(e){} }
  function lsDel(k){ try{ window.localStorage.removeItem(k); }catch(e){} }
  /* v349 🔐 출시(release) 빌드 제한 — 테스트 모드(jb338_test_mode)는 개발/웹에선 localStorage 그대로,
     release 앱(BuildConfig.DEBUG=false)에선 sessionStorage(앱을 다시 열면 초기화)만 쓰고 옛 localStorage 값은 지운다.
     · AndroidBridge / AndroidNative.isDebugBuild 신호가 있으면 그것을 따르고,
       앱 다리는 있는데 신호가 없으면 release 기준(false), 웹(다리 없음)은 유지(true). */
  function isAppBridge(){
    try{ if(typeof window !== 'undefined' && (window.AndroidBridge || (window.AndroidNative && window.AndroidNative.ok))) return true; }catch(e0){}
    return false;
  }
  function devAllowed(){
    try{
      var b = (typeof window !== 'undefined') ? window.AndroidBridge : null;
      if(b && typeof b.isDebugBuild === 'function') return !!b.isDebugBuild();
      var n = (typeof window !== 'undefined') ? window.AndroidNative : null;
      if(n && typeof n.isDebugBuild === 'function') return !!n.isDebugBuild();
    }catch(e0){}
    return !isAppBridge();
  }
  function testStore(){
    try{ if(devAllowed()) return window.localStorage; }catch(e1){}
    try{ if(typeof window !== 'undefined' && window.sessionStorage) return window.sessionStorage; }catch(e2){}
    try{ return window.localStorage; }catch(e3){ return null; }
  }
  function tmGet(k){ try{ var st = testStore(); return st ? st.getItem(k) : null; }catch(e){ return null; } }
  function tmSet(k, v){ try{ var st = testStore(); if(st) st.setItem(k, String(v)); }catch(e){} }
  function tmDel(k){ try{ var st = testStore(); if(st) st.removeItem(k); }catch(e){} }
  function cleanupReleaseStore(){
    if(devAllowed()) return false;
    try{
      var ls = window.localStorage;
      if(ls){ ls.removeItem(LS_TEST_MODE); ls.removeItem(LS_TEST_PANEL); ls.removeItem('jb347_admin_key'); }
    }catch(e0){}
    return true;
  }
  function langNow(){
    var l = 'ko';
    try{ l = String(lsGet('ui_lang_v1') || 'ko'); }catch(e){}
    if(l === 'zh-TW' || l === 'zh-CN' || l === 'zh_CN') l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function tr(k){
    var e = T[k] || {};
    return e[langNow()] || e.ko || e.en || '';
  }
  function toast(msg){
    try{ if(window.jb318 && typeof window.jb318.toast === 'function'){ window.jb318.toast(msg); return true; } }catch(e0){}
    try{ if(typeof window.toast === 'function'){ window.toast(msg); return true; } }catch(e1){}
    try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(msg); return true; } }catch(e2){}
    return false;
  }
  function docHidden(){
    try{ return !!(typeof document !== 'undefined' && document && document.hidden); }catch(e){ return false; }
  }
  /* 상시 폴링 모듈들이 숨은 화면(document.hidden)에서 쉴 수 있게 — skip 횟수는 진단용 */
  function pollSkip(name){
    if(!docHidden()) return false;
    var k = String(name || 'poll');
    pollSkips[k] = (pollSkips[k] || 0) + 1;
    try{ if(typeof window.v313Hidden === 'function') window.v313Hidden(k); }catch(e){}
    return true;
  }

  /* ---------- ② ⏹ 번역 정지 삭제 · ⑧ ▶ 재개 중복 숨김 · ③ 방금 모드 버튼 · ⑦ 태극기 이동 · 배지 · 테스트 패널 CSS ---------- */
  function injectCss(){
    try{
      if(el('v338Style')) return true;
      if(typeof document === 'undefined' || !document || !document.createElement) return false;
      var st = document.createElement('style');
      st.id = 'v338Style';
      st.textContent =
        /* ② ⏹ 번역 정지 버튼 삭제 (DOM ID·핸들러는 호환용으로 유지) */
        '#stopSpeakBtn{display:none !important}' +
        /* ⑧ 중복 ▶ 재개 / ⏸ 버튼 숨김 — 화면 중앙 대기 배너(#v327PauseBanner)가 같은 역할 */
        '#v316PauseBtn{display:none !important}' +
        /* ③ 방금 모드 1탭 켜기 버튼 — 대화 모드 버튼 바로 옆 */
        '.v338quickbtn{flex:0 0 auto;display:inline-flex;align-items:center;justify-content:center;gap:4px;min-width:0;max-width:56%;box-sizing:border-box;border:1.5px solid var(--line);background:var(--fill);color:var(--ink);border-radius:14px;padding:11px 9px;font-family:inherit;font-size:12px;font-weight:900;line-height:1.2;white-space:nowrap;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '.v338quickbtn:active{transform:scale(.985)}' +
        '.v338quickbtn .v338qbIco{flex:0 0 auto;font-size:13px;line-height:1}' +
        '.v338quickbtn .v338qbTx{min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v338quickbtn.v338hide{display:none !important}' +
        /* ⑦ 태극기(#dialogSwitch) — 맨 위 언어 줄(.langbar) 맨 오른쪽 자리 */
        '.langbar>#dialogSwitch{flex:0 0 44px;width:44px;height:42px;margin:0;padding:0;display:inline-flex;align-items:center;justify-content:center;border-radius:14px;font-size:17px;line-height:1;box-sizing:border-box}' +
        '.langbar>#dialogSwitch[hidden]{display:none !important}' +
        '@media (max-width:360px){.langbar{gap:6px}.langbar>#dialogSwitch{flex-basis:40px;width:40px;height:40px;font-size:16px}.v338quickbtn{padding:10px 7px;font-size:11.5px}}' +
        /* ⑤ 3칸 모드 창 등급 배지 */
        '#v337Sheet .v337cttlRow{display:flex;align-items:center;gap:6px;min-width:0;flex-wrap:nowrap}' +
        '#v337Sheet .v337bdg{flex:0 0 auto;display:inline-flex;align-items:center;justify-content:center;padding:1px 6px;border-radius:999px;font-size:10px;font-weight:900;line-height:1.5;letter-spacing:.1px;white-space:nowrap}' +
        '#v337Sheet .v337bdg.bPro{background:#FFF1E0;color:#D84315;border:1px solid #FFB27A}' +
        '#v337Sheet .v337bdg.bPrem{background:linear-gradient(135deg,#FFE082,#FFB300);color:#4A2C00;border:1px solid #E6A200}' +
        'html[data-theme="dark"] #v337Sheet .v337bdg.bPro{background:#3a2415;color:#FFCC9A;border-color:#8a4b1d}' +
        'html[data-theme="dark"] #v337Sheet .v337bdg.bPrem{background:#4a3706;color:#FFE082;border-color:#B8860B}' +
        /* 🧪 테스트 패널 (숨은 진입 — 버전 글씨 7회 연속 탭 / ?jbdebug=1) */
        '#v338TestPanel{margin:10px 0 10px;padding:10px 11px;border-radius:14px;border:1.5px dashed #c084fc;background:var(--soft);color:var(--ink);font-family:inherit;line-height:1.4}' +
        '#v338TestPanel[hidden]{display:none !important}' +
        '#v338TestPanel .v338tpHead{font-size:13px;font-weight:900;margin:0 0 2px}' +
        '#v338TestPanel .v338tpHint{margin:0 0 8px;font-size:11px;font-weight:700;color:var(--sub)}' +
        '#v338TestPanel .v338tpBtn{display:block;width:100%;box-sizing:border-box;min-height:38px;margin:0 0 6px;padding:9px 10px;border-radius:11px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        '#v338TestPanel .v338tpBtn.on{border-color:#7c3aed;background:#7c3aed;color:#fff}' +
        '#v338TestPanel .v338tpState{margin:2px 0 0;font-size:11.5px;font-weight:900;color:#7c3aed;overflow-wrap:anywhere}' +
        '#v338TestPanel .v338tpClose{border-style:dashed;color:var(--sub);margin-top:2px}';
      (document.head || document.documentElement || document.body).appendChild(st);
      return true;
    }catch(e){ return false; }
  }

  /* ---------- ③ 방금 모드 1탭 켜기 ---------- */
  function validLast(m){ return m === 'dialog' || m === 'ear_phone' || m === 'ear_pocket'; }
  function getLastMode(){
    if(validLast(lastCache)) return lastCache;
    var v = '';
    try{ v = String(lsGet(LS_LAST) || ''); }catch(e){}
    if(!validLast(v)) v = 'dialog';
    lastCache = v;
    return v;
  }
  function setLastMode(m){
    if(!validLast(m)) return false;
    lastCache = m;
    lsSet(LS_LAST, m);
    return true;
  }
  function modeNow(){
    try{ if(window.jb337 && typeof window.jb337.modeNow === 'function') return String(window.jb337.modeNow() || ''); }catch(e){}
    return '';
  }
  function lastFromMode(m){
    if(m === 'face') return 'dialog';
    if(m === 'pocket') return 'ear_pocket';
    if(m === 'ear') return 'ear_phone';
    return '';
  }
  function lastLabel(m){
    var dict = null;
    try{ dict = window.jb337 && window.jb337.T; }catch(e){ dict = null; }
    var key = (m === 'ear_phone') ? 'earT' : ((m === 'ear_pocket') ? 'pocketT' : 'faceT');
    try{ var e = dict && dict[key]; if(e) return e[langNow()] || e.ko || e.en || ''; }catch(e2){}
    return (m === 'ear_phone') ? '핸즈프리 모드' : ((m === 'ear_pocket') ? '핸즈프리 이어폰 모드' : 'One by One');
  }
  function ensureQuickBtn(){
    try{
      if(el('v338QuickLastBtn')) return true;
      if(typeof document === 'undefined' || !document || !document.createElement) return false;
      var mb = el('v337ModeBtn') || el('dialogBtn');
      if(!mb || !mb.parentNode) return false;
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'dlg v338quickbtn'; b.id = 'v338QuickLastBtn';
      var ic = document.createElement('span'); ic.className = 'v338qbIco'; ic.setAttribute('aria-hidden', 'true'); ic.textContent = '⚡';
      var tx = document.createElement('span'); tx.className = 'v338qbTx'; tx.id = 'v338qbTx'; tx.textContent = tr('quick');
      b.appendChild(ic); b.appendChild(tx);
      b.addEventListener('click', function(ev){
        try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){}
        try{ if(ev && ev.stopPropagation) ev.stopPropagation(); }catch(e1){}
        quickTap();
      });
      if(mb.nextSibling) mb.parentNode.insertBefore(b, mb.nextSibling);
      else mb.parentNode.appendChild(b);
      return true;
    }catch(e){ return false; }
  }
  function paintQuickBtn(){
    var b = el('v338QuickLastBtn'); if(!b) return false;
    var active = !!modeNow();
    try{
      if(active){ if(!b.classList.contains('v338hide')) b.classList.add('v338hide'); }
      else if(b.classList.contains('v338hide')) b.classList.remove('v338hide');
    }catch(e0){}
    var lg = langNow(), lm = getLastMode();
    if(b.__lg !== lg || b.__lm !== lm){
      b.__lg = lg; b.__lm = lm;
      var tx = el('v338qbTx'); if(tx && tx.textContent !== tr('quick')) tx.textContent = tr('quick');
      var aria = tr('quickAria') + ' — ' + lastLabel(lm);
      try{ if(b.setAttribute){ b.setAttribute('aria-label', aria); b.title = aria; } }catch(e1){}
    }
    return true;
  }
  function quickTap(){
    if(modeNow()) return false;           /* 이미 켜져 있으면 버튼은 숨김 — 동작 없음 */
    var m = getLastMode();
    var j = window.jb337;
    if(!j) return false;
    try{
      if(m === 'ear_pocket' && typeof j.chooseEar === 'function') return !!j.chooseEar(true);
      if(m === 'ear_phone' && typeof j.chooseEar === 'function') return !!j.chooseEar(false);
      if(typeof j.chooseFace === 'function') return !!j.chooseFace();
    }catch(e){}
    return false;
  }

  /* 모드가 켜지고 꺼질 때 버튼 표시를 바로 맞춘다 (tick 을 기다리지 않게 jb337 함수를 얇게 감싼다) */
  function wrapModePaint(){
    try{
      var j = window.jb337; if(!j || j.__v338Wrapped) return false;
      j.__v338Wrapped = true;
      var keys = ['chooseFace', 'chooseEar', 'turnOff', 'onCardTap'];
      for(var i = 0; i < keys.length; i++){
        (function(k){
          var orig = j[k];
          if(typeof orig !== 'function') return;
          j[k] = function(){ var r = orig.apply(this, arguments); try{ paintQuickBtn(); }catch(e){} return r; };
        })(keys[i]);
      }
      return true;
    }catch(e){ return false; }
  }

  /* ---------- ⑦ 태극기 차례 전환 버튼 → 맨 위 언어 선택 줄(.langbar) ---------- */
  function moveFlagToLangbar(){
    try{
      var ds = el('dialogSwitch'); if(!ds || !ds.parentNode) return false;
      var tgt = el('tgtBtn'); if(!tgt || !tgt.parentNode) return false;
      var lb = tgt.parentNode;
      if(ds.parentNode === lb) return true;
      if(lb.className && String(lb.className).indexOf('langbar') < 0 && !tgt.parentNode.className) return false;
      if(tgt.nextSibling) lb.insertBefore(ds, tgt.nextSibling); else lb.appendChild(ds);
      return true;
    }catch(e){ return false; }
  }

  /* ---------- ① TTS speaking 고착 감시 (25초 초과 → 강제 정리 + 다시 듣기) ---------- */
  function stNow(){
    try{ if(window.jb318 && typeof window.jb318.st === 'function') return window.jb318.st() || null; }catch(e){}
    return null;
  }
  function watchSpeak(){
    var s = stNow();
    var sp = !!(s && s.speaking);
    if(!sp){ speakOnAt = 0; return false; }
    var now = nowMs();
    if(!speakOnAt){ speakOnAt = now; return false; }
    if((now - speakOnAt) < SPEAK_STUCK_MS) return false;
    speakOnAt = 0; speakStuckN++;
    try{ if(window.jb318 && typeof window.jb318.earBusyOff === 'function') window.jb318.earBusyOff(); }catch(e1){}
    try{
      if(s && s.dialogOn && window.jb318 && typeof window.jb318.dialogStart === 'function') window.jb318.dialogStart(true);
      else if(s && s.earOn && window.jb318 && typeof window.jb318.v221EarKick === 'function') window.jb318.v221EarKick(0);
    }catch(e2){}
    return true;
  }

  /* ---------- ⑥ 테스트 등급 오버라이드 (운영자 / 무료 유저) ----------
     · 화면·잠금·횟수 판정(jbGetTier)에만 관여한다 — 챕터 3 유료 통화 충전 잔액 같은 별도 저장 키(금액·결제)는 절대 읽거나 바꾸지 않는다.
     · 패널이 열려 있는지만 세션 저장(sessionStorage)으로 관리하고, 등급 값은 jb338_test_mode 하나뿐이다. ---------- */
  function testMode(){
    var m = '';
    try{ m = String(tmGet(LS_TEST_MODE) || ''); }catch(e){}
    if(m !== 'operator' && m !== 'free') m = '';
    return m;
  }
  /* v318 jbGetTier() 가 가장 먼저 참조 — '' 이면 일반 정책 그대로 */
  function tierOverride(){
    var m = testMode();
    if(m === 'operator') return 'premium';
    if(m === 'free') return 'free';
    return '';
  }
  function setTestMode(m){
    m = (m === 'operator' || m === 'free') ? m : '';
    if(m) tmSet(LS_TEST_MODE, m); else tmDel(LS_TEST_MODE);
    paintTestPanel();
    /* 등급이 바뀌면 화면·게이트를 바로 다시 판정 */
    try{ if(window.v318 && typeof window.v318.tick === 'function') window.v318.tick(); }catch(e0){}
    try{ if(window.jb337 && typeof window.jb337.tick === 'function') window.jb337.tick(); }catch(e1){}
    try{ toast(tr(m === 'operator' ? 'opToast' : (m === 'free' ? 'freeToast' : 'offToast'))); }catch(e2){}
    return m;
  }
  /* v340: 패널 열림 상태는 sessionStorage 우선 — 앱을 다시 열면 자동으로 닫혀 운영자/무료 모드가 영구 유지되지 않는다
     (sessionStorage 가 없는 환경·시험용 스텁에선 기존처럼 localStorage 로 폴백 · 운영자/무료 '모드' 값 자체는 별개 키(jb338_test_mode)라 그대로 유지) */
  function panelStore(){
    try{ if(typeof sessionStorage !== 'undefined' && sessionStorage && typeof sessionStorage.getItem === 'function') return sessionStorage; }catch(e0){}
    return null;
  }
  function panelOpenFlag(){
    try{ var __ss = panelStore(); if(__ss) return __ss.getItem(LS_TEST_PANEL) === '1'; }catch(e1){}
    try{ return lsGet(LS_TEST_PANEL) === '1'; }catch(e){ return false; }
  }
  function ensureTestPanel(){
    try{
      if(el('v338TestPanel')) return true;
      if(typeof document === 'undefined' || !document || !document.createElement) return false;
      var card = null;
      try{ var sm = el('setModal'); card = sm ? (sm.querySelector ? sm.querySelector('.procard') : null) : null; }catch(e0){ card = null; }
      if(!card) return false;
      var box = document.createElement('div');
      box.id = 'v338TestPanel';
      box.hidden = !panelOpenFlag();
      box.innerHTML =
        '<div class="v338tpHead" id="v338TpHead"></div>' +
        '<p class="v338tpHint" id="v338TpHint"></p>' +
        '<button type="button" class="v338tpBtn" id="v338TestOperator"></button>' +
        '<button type="button" class="v338tpBtn" id="v338TestFree"></button>' +
        '<button type="button" class="v338tpBtn" id="v338TestOff"></button>' +
        '<p class="v338tpState" id="v338TestState"></p>' +
        '<button type="button" class="v338tpBtn v338tpClose" id="v338TestClose"></button>';
      var close = el('setCloseBtn');
      if(close && close.parentNode === card) card.insertBefore(box, close);
      else card.appendChild(box);
      var bo = el('v338TestOperator'), bf = el('v338TestFree'), bx = el('v338TestOff');
      if(bo) bo.addEventListener('click', function(ev){ try{ ev && ev.stopPropagation && ev.stopPropagation(); }catch(e0){} setTestMode('operator'); });
      if(bf) bf.addEventListener('click', function(ev){ try{ ev && ev.stopPropagation && ev.stopPropagation(); }catch(e0){} setTestMode('free'); });
      if(bx) bx.addEventListener('click', function(ev){ try{ ev && ev.stopPropagation && ev.stopPropagation(); }catch(e0){} setTestMode(''); });
      var bc = el('v338TestClose');
      if(bc) bc.addEventListener('click', function(ev){ try{ ev && ev.stopPropagation && ev.stopPropagation(); }catch(e0){} hideTestPanel(); });
      paintTestPanel();
      return true;
    }catch(e){ return false; }
  }
  function paintTestPanel(){
    try{
      var box = el('v338TestPanel'); if(!box) return false;
      var m = testMode();
      var d = { head:tr('tpHead'), hint:tr('tpHint'), op:tr('opBtn'), fr:tr('freeBtn'), off:tr('offBtn') };
      var h = el('v338TpHead'); if(h && h.textContent !== d.head) h.textContent = d.head;
      var hn = el('v338TpHint'); if(hn && hn.textContent !== d.hint) hn.textContent = d.hint;
      var bo = el('v338TestOperator'); if(bo && bo.textContent !== d.op) bo.textContent = d.op;
      var bf = el('v338TestFree'); if(bf && bf.textContent !== d.fr) bf.textContent = d.fr;
      var bx = el('v338TestOff'); if(bx && bx.textContent !== d.off) bx.textContent = d.off;
      try{
        if(bo && bo.classList){ if(m === 'operator') bo.classList.add('on'); else bo.classList.remove('on'); }
        if(bf && bf.classList){ if(m === 'free') bf.classList.add('on'); else bf.classList.remove('on'); }
      }catch(e0){}
      var stl = el('v338TestState');
      var stTxt = tr(m === 'operator' ? 'opState' : (m === 'free' ? 'freeState' : 'normalState'));
      if(stl && stl.textContent !== stTxt) stl.textContent = stTxt;
      var bcl = el('v338TestClose'); if(bcl && bcl.textContent !== tr('tpClose')) bcl.textContent = tr('tpClose');
      return true;
    }catch(e){ return false; }
  }
  function showTestPanel(silent){
    var __ssS = panelStore();
    if(__ssS){ try{ __ssS.setItem(LS_TEST_PANEL, '1'); }catch(eS){} } else { lsSet(LS_TEST_PANEL, '1'); }
    ensureTestPanel();
    var box = el('v338TestPanel');
    if(box){ try{ box.hidden = false; }catch(e){} }
    paintTestPanel();
    /* v349: 설정 창 안에서 패널이 스크롤 아래에 있어도 바로 보이게 */
    try{ if(box && box.scrollIntoView) box.scrollIntoView({ block: 'nearest' }); }catch(eSc){}
    if(!silent) toast(tr('panelOpen'));
    return true;
  }
  function hideTestPanel(){
    try{ var __ssH = panelStore(); if(__ssH) __ssH.removeItem(LS_TEST_PANEL); }catch(e0){}
    try{ lsDel(LS_TEST_PANEL); }catch(e){}
    var box = el('v338TestPanel'); if(box){ try{ box.hidden = true; }catch(e2){} }
    return true;
  }
  /* 버전 글씨 7회 연속 탭 → 숨은 테스트 패널 열기 (일반 유저 오작동 방지: 5초 안 7번) */
  function versionTap(){
    var now = nowMs();
    if(!tapFirstAt || (now - tapFirstAt) > TAP_SPAN_MS){ tapFirstAt = now; tapCount = 1; }
    else tapCount++;
    if(tapCount >= TAP_N){
      tapCount = 0; tapFirstAt = 0;
      showTestPanel(false);
      return true;
    }
    return false;
  }
  function isVersionTarget(t){
    try{
      if(!t) return false;
      if(t.id === 'aiTripVer' || t.id === 'v287CommVer') return true;
      if(t.closest && t.closest('.footver')) return true;
      if(t.className && String(t.className).indexOf('footver') >= 0) return true;
    }catch(e){}
    return false;
  }
  function bindVersionTap(){
    try{
      if(typeof document === 'undefined' || !document || !document.addEventListener || document.__v338VerTap) return false;
      document.__v338VerTap = true;
      document.addEventListener('click', function(ev){
        try{ if(isVersionTarget(ev && ev.target)) versionTap(); }catch(e){}
      }, true);
      return true;
    }catch(e){ return false; }
  }

  /* ---------- tick ---------- */
  function tick(){
    try{ wrapModePaint(); }catch(eW0){}
    try{ moveFlagToLangbar(); }catch(e0){}
    try{ if(window.v338DebugParam && !panelOpenFlag()) showTestPanel(true); }catch(eDbg){}
    /* v340: speaking 고착 감시는 화면이 꺼져 있어도 계속 돌아야 한다 (pollSkip 보다 먼저 · 25초라 DOM 비용 0) */
    try{ watchSpeak(); }catch(eW0){}
    if(pollSkip('v338Tick')) return false;             /* 숨은 화면 — DOM 작업 없음 */
    try{ injectCss(); }catch(e1){}
    try{ ensureQuickBtn(); }catch(e2){}
    try{ paintQuickBtn(); }catch(e3){}
    try{ ensureTestPanel(); }catch(e4){}
    try{ var box = el('v338TestPanel'); if(box && panelOpenFlag() && box.hidden) box.hidden = false; }catch(e5){}
    try{ paintTestPanel(); }catch(e6){}
    var m = modeNow();
    var lm = lastFromMode(m);
    if(lm && lm !== getLastMode()) setLastMode(lm);    /* 실제로 쓴 모드를 기억 */
    return true;
  }
  var tickN = 0;
  function init(){
    try{
      var qs = '';
      try{ qs = String((typeof location !== 'undefined' && location && location.search) || ''); }catch(e0){ qs = ''; }
      window.v338DebugParam = (qs.indexOf('jbdebug=1') >= 0);
    }catch(e01){}
    try{ if(panelStore()){ lsDel(LS_TEST_PANEL); } }catch(eS0){}   /* v340: 옛 버전이 localStorage 에 남긴 패널 열림 플래그 정리 */
    try{ cleanupReleaseStore(); }catch(eCR){}   /* v349: release 빌드에선 localStorage 의 테스트 모드·관리자 키 제거 */
    try{ injectCss(); }catch(e1){}
    try{ bindVersionTap(); }catch(e2){}
    try{ wrapModePaint(); }catch(e2b){}
    try{ moveFlagToLangbar(); }catch(e3){}
    try{ ensureQuickBtn(); }catch(e4){}
    try{ ensureTestPanel(); }catch(e5){}
    if(panelOpenFlag() || window.v338DebugParam){ try{ showTestPanel(true); }catch(e6){} }
    try{ tick(); }catch(e7){}
    /* 600ms — 다른 모듈보다 가볍게, 숨으면 아무것도 안 한다 */
    try{ setInterval(function(){ tickN++; tick(); }, 1500); }catch(e8){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb338 = {
        version: 338,
        tick: tick, init: init,
        pollSkip: pollSkip,
        getLastMode: getLastMode, setLastMode: setLastMode, quickTap: quickTap, ensureQuickBtn: ensureQuickBtn, paintQuickBtn: paintQuickBtn,
        lastFromMode: lastFromMode,
        moveFlagToLangbar: moveFlagToLangbar,
        watchSpeak: watchSpeak,
        testMode: testMode, tierOverride: tierOverride, setTestMode: setTestMode,
        ensureTestPanel: ensureTestPanel, paintTestPanel: paintTestPanel,
        showTestPanel: showTestPanel, hideTestPanel: hideTestPanel, versionTap: versionTap,
        speakStuckN: function(){ return speakStuckN; },
        skips: function(){ return pollSkips; },
        T: T, LS_LAST: LS_LAST, LS_TEST_MODE: LS_TEST_MODE, LS_TEST_PANEL: LS_TEST_PANEL,
        devAllowed: devAllowed, testStore: testStore, cleanupReleaseStore: cleanupReleaseStore,
        SPEAK_STUCK_MS: SPEAK_STUCK_MS, TAP_N: TAP_N
      };
      window.v338TierOverride = tierOverride;
      /* v340 P1: 모듈들이 window.v338PollSkip(fn) 을 직접 확인한다 — jb338.pollSkip 만 있어서 전부 undefined 로 스킵되던 것 수정 */
      window.v338PollSkip = pollSkip;
      /* v349: 테스트 모드 저장소 판정 공유 (v347-admin · v348-meet · v281-hub) */
      window.jb349DevAllowed = devAllowed;
      window.jb349TestStore = testStore;
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eInit){}
})();
