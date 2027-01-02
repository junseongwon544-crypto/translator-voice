/* =====================================================================
   v361 🆔 BeeChat 내 ID(@handle) 발급 + 🔍 친구 검색 (modules/v361-beechat-id.js)
     · 대화명(여행꿀벌-6772)은 그대로, 별도의 고유 ID(@jun_kr)를 프로필 편집에서 정한다
         규칙: 영문 소문자·숫자·밑줄(_) 4~12자 · 중복 확인 버튼(확인)
         저장: POST {apiBase}/profile/handle 시도 → 미배포/404/오프라인이면 localStorage(jb361_handle_v1) 저장
               + "서버 반영 대기 · 기기에 저장됨" 안내 (graceful fallback)
     · 친구 탭 맨 위 검색창: @id 또는 닉네임으로 검색 → 아바타·국기·대화명·@id 카드 + [친구 신청]
         GET {apiBase}/users/search?q=... 시도 → 미배포/404/로컬(mock)이면 기존 친구·추천·샘플 목록에서 폴백 검색
         POST {apiBase}/friends/request 시도 → 실패 시 기기에 신청 저장(jb361_friend_req_v1)
     · 내 프로필·명함(친구 탭 내 명함 바)·친구 목록·프로필 카드에 @handle 표시 (미발급 시 "ID 만들기")
     · 연락처 자동 매칭 없음(준 님 제외 확정) · 7개 국어 · 라이트/다크 · 360/390
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var LS_HANDLE = 'jb361_handle_v1';
  var LS_REQ = 'jb361_friend_req_v1';
  var LS_HMAP = 'jb361_handle_map_v1';
  var ASSET_BASE = 'modules/ch3-avatars/';
  var CHARS = ['baseball', 'coffee', 'surfing', 'camera', 'camping', 'cycling', 'music'];

  function lang(){
    var l = 'ko';
    try{ l = String((typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function L(row){ return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  var T = {
    searchPh:{ko:'@ID 또는 닉네임으로 검색', en:'Search by @ID or nickname', ja:'@ID またはニックネームで検索', zh:'按 @ID 或昵称搜索', th:'ค้นหาด้วย @ID หรือชื่อเล่น', vi:'Tìm theo @ID hoặc biệt danh', es:'Buscar por @ID o apodo', ru:'Поиск по @ID или нику'},
    searchBtn:{ko:'검색', en:'Search', ja:'検索', zh:'搜索', th:'ค้นหา', vi:'Tìm', es:'Buscar', ru:'Поиск'},
    searchAria:{ko:'친구 검색', en:'Search friends', ja:'友だちを検索', zh:'搜索好友', th:'ค้นหาเพื่อน', vi:'Tìm bạn bè', es:'Buscar amigos', ru:'Поиск друзей'},
    myId:{ko:'내 ID', en:'My ID', ja:'マイID', zh:'我的ID', th:'ID ของฉัน', vi:'ID của tôi', es:'Mi ID', ru:'Мой идентификатор'},
    makeId:{ko:'ID 만들기', en:'Create ID', ja:'IDを作る', zh:'创建ID', th:'สร้าง ID', vi:'Tạo ID', es:'Crear ID', ru:'Создать идентификатор'},
    handleLabel:{ko:'🆔 ID (@handle)', en:'🆔 ID (@handle)', ja:'🆔 ID (@handle)', zh:'🆔 ID (@handle)', th:'🆔 ID (@handle)', vi:'🆔 ID (@handle)', es:'🆔 ID (@handle)', ru:'🆔 ID (@handle)'},
    handleRule:{ko:'4~12자', en:'4–12 characters', ja:'4〜12文字', zh:'4~12位', th:'4–12 ตัวอักษร', vi:'4–12 ký tự', es:'4–12 caracteres', ru:'4–12 символов'},
    handlePh:{ko:'예: jun_kr', en:'e.g. jun_kr', ja:'例: jun_kr', zh:'例：jun_kr', th:'เช่น jun_kr', vi:'VD: jun_kr', es:'Ej.: jun_kr', ru:'например jun_kr'},
    checkBtn:{ko:'확인', en:'Check', ja:'確認', zh:'确认', th:'ตรวจสอบ', vi:'Kiểm tra', es:'Comprobar', ru:'Проверять'},
    stInvalid:{ko:'영문 소문자·숫자·밑줄(_) 4~12자로 만들어 주세요', en:'Use lowercase letters, digits and _ (4–12 chars)', ja:'英小文字・数字・_ で4〜12文字にしてください', zh:'请使用小写字母、数字和下划线，4~12位', th:'ใช้ตัวพิมพ์เล็ก ตัวเลข และ _ ความยาว 4–12 ตัว', vi:'Dùng chữ thường, số và dấu _ từ 4–12 ký tự', es:'Usa minúsculas, números y _ (4–12 caracteres)', ru:'Используйте строчные буквы, цифры и _ (4–12 символов).'},
    stNeedCheck:{ko:'중복 확인을 눌러 주세요', en:'Tap Check to see if it is available', ja:'確認を押してください', zh:'请点击确认检查是否可用', th:'กดตรวจสอบเพื่อดูว่าใช้ได้หรือไม่', vi:'Nhấn Kiểm tra để xem có dùng được không', es:'Pulsa Comprobar para ver si está libre', ru:'Нажмите «Проверить», чтобы узнать, доступно ли оно.'},
    stAvail:{ko:'사용할 수 있는 ID예요', en:'This ID is available', ja:'このIDは使えます', zh:'可以使用这个ID', th:'ID นี้ใช้งานได้', vi:'ID này có thể dùng', es:'Este ID está disponible', ru:'Этот идентификатор доступен'},
    stTaken:{ko:'이미 사용 중인 ID예요', en:'This ID is already taken', ja:'このIDはすでに使われています', zh:'这个ID已被使用', th:'ID นี้ถูกใช้แล้ว', vi:'ID này đã có người dùng', es:'Este ID ya está en uso', ru:'Этот идентификатор уже занят'},
    stMine:{ko:'현재 내 ID예요', en:'This is your current ID', ja:'現在のあなたのIDです', zh:'这是你当前的ID', th:'นี่คือ ID ปัจจุบันของคุณ', vi:'Đây là ID hiện tại của bạn', es:'Este es tu ID actual', ru:'Это ваш текущий идентификатор'},
    savePending:{ko:'서버 반영 대기 · 기기에 저장됨', en:'Waiting for server sync · saved on device', ja:'サーバー反映待ち · 端末に保存済み', zh:'等待服务器同步 · 已保存到设备', th:'รอซิงก์เซิร์ฟเวอร์ · บันทึกในเครื่องแล้ว', vi:'Chờ đồng bộ máy chủ · đã lưu trên thiết bị', es:'Pendiente de sincronizar · guardado en el dispositivo', ru:'Ожидание синхронизации с сервером · сохранено на устройстве'},
    saveDone:{ko:'ID를 저장했어요', en:'ID saved', ja:'IDを保存しました', zh:'已保存ID', th:'บันทึก ID แล้ว', vi:'Đã lưu ID', es:'ID guardado', ru:'Идентификатор сохранен'},
    resultNone:{ko:'검색 결과가 없어요', en:'No results found', ja:'検索結果がありません', zh:'没有搜索结果', th:'ไม่พบผลลัพธ์', vi:'Không tìm thấy kết quả', es:'Sin resultados', ru:'Результаты не найдены'},
    searchLocalNote:{ko:'서버 검색 준비 중 · 기기 목록에서 찾았어요', en:'Server search is not ready · searched the device list', ja:'サーバー検索は準備中 · 端末のリストから探しました', zh:'服务器搜索准备中 · 已从设备列表查找', th:'การค้นหาบนเซิร์ฟเวอร์ยังไม่พร้อม · ค้นจากรายการในเครื่อง', vi:'Máy chủ tìm kiếm chưa sẵn sàng · đã tìm trong danh sách trên thiết bị', es:'La búsqueda en servidor aún no está lista · se buscó en la lista del dispositivo', ru:'Поиск сервера не готов · поиск по списку устройств'},
    addFriend:{ko:'친구 신청', en:'Add friend', ja:'友だち申請', zh:'加好友', th:'เพิ่มเพื่อน', vi:'Kết bạn', es:'Añadir amigo', ru:'Добавить друга'},
    requested:{ko:'신청함', en:'Requested', ja:'申請済み', zh:'已申请', th:'ส่งคำขอแล้ว', vi:'Đã gửi', es:'Solicitado', ru:'Запрошено'},
    isFriend:{ko:'친구', en:'Friend', ja:'友だち', zh:'好友', th:'เพื่อน', vi:'Bạn bè', es:'Amigo', ru:'Друг'},
    friendReqSent:{ko:'친구 신청을 보냈어요', en:'Friend request sent', ja:'友だち申請を送りました', zh:'已发送好友申请', th:'ส่งคำขอเป็นเพื่อนแล้ว', vi:'Đã gửi lời mời kết bạn', es:'Solicitud de amistad enviada', ru:'Запрос на добавление в друзья отправлен'},
    friendReqPending:{ko:'친구 신청을 기기에 저장했어요 · 서버 반영 대기', en:'Friend request saved on device · waiting for server sync', ja:'友だち申請を端末に保存しました · サーバー反映待ち', zh:'好友申请已保存到设备 · 等待服务器同步', th:'บันทึกคำขอเป็นเพื่อนในเครื่องแล้ว · รอซิงก์เซิร์ฟเวอร์', vi:'Đã lưu lời mời kết bạn trên thiết bị · chờ đồng bộ máy chủ', es:'Solicitud guardada en el dispositivo · pendiente de sincronizar', ru:'Запрос на добавление в друзья сохранен на устройстве · ожидание синхронизации с сервером'},
    noHandleYet:{ko:'아직 ID가 없어요', en:'No ID yet', ja:'まだIDがありません', zh:'还没有ID', th:'ยังไม่มี ID', vi:'Chưa có ID', es:'Aún no tienes ID', ru:'Еще нет удостоверения личности'},
    daysLeft:{ko:'{n}일 남음', en:'{n} days left', ja:'残り{n}日', zh:'还剩 {n} 天', th:'เหลือ {n} วัน', vi:'còn {n} ngày', es:'quedan {n} días', ru:'{n} дней осталось'},
    reservedPrev:{ko:'최근에 바꾼 ID라 예약 기간 중이에요', en:'That ID was recently changed and is reserved for now', ja:'最近変更されたIDのため予約期間中です', zh:'该 ID 最近刚被更改，目前处于保留期', th:'ID นี้เพิ่งถูกเปลี่ยน จึงอยู่ในช่วงสงวน', vi:'ID này vừa được đổi nên đang trong thời gian giữ chỗ', es:'Ese ID se cambió hace poco y está reservado por ahora', ru:'Этот идентификатор был недавно изменен и пока зарезервирован.'},
    stLockedDays:{ko:'{n}일 뒤에 변경할 수 있어요', en:'You can change it in {n} days', ja:'{n}日後に変更できます', zh:'{n} 天后可以更改', th:'เปลี่ยนได้ในอีก {n} วัน', vi:'Có thể đổi sau {n} ngày', es:'Podrás cambiarlo en {n} días', ru:'Вы можете изменить его через {n} дней.'},
    stLocked:{ko:'ID는 한 번만 바꿀 수 있어요', en:'You can change your ID only once', ja:'IDは一度だけ変更できます', zh:'ID只能更改一次', th:'เปลี่ยน ID ได้เพียงครั้งเดียว', vi:'Bạn chỉ có thể đổi ID một lần', es:'Solo puedes cambiar tu ID una vez', ru:'Вы можете изменить свой идентификатор только один раз.'},
    /* v368: 실서버 친구 검색·신청 실패 안내 (로컬 저장으로 삼키지 않는다) */
    searchFail:{ko:'서버에 연결하지 못했어요 · 다시 시도해 주세요', en:'Couldn\'t reach the server · please try again', ja:'サーバーに接続できませんでした · もう一度お試しください', zh:'无法连接服务器 · 请重试', th:'เชื่อมต่อเซิร์ฟเวอร์ไม่ได้ · กรุณาลองอีกครั้ง', vi:'Không kết nối được máy chủ · vui lòng thử lại', es:'No se pudo conectar con el servidor · inténtalo de nuevo', ru:'Не удалось связаться с сервером · попробуйте еще раз'},
    searchRetry:{ko:'다시 시도', en:'Try again', ja:'再試行', zh:'重试', th:'ลองอีกครั้ง', vi:'Thử lại', es:'Reintentar', ru:'Попробуйте еще раз'},
    searchTooShort:{ko:'2자 이상 입력해 주세요', en:'Enter at least 2 characters', ja:'2文字以上入力してください', zh:'请输入至少2个字符', th:'พิมพ์อย่างน้อย 2 ตัวอักษร', vi:'Nhập ít nhất 2 ký tự', es:'Escribe al menos 2 caracteres', ru:'Введите хотя бы 2 символа'},
    reqAlreadySent:{ko:'이미 친구 신청을 보낸 상태예요', en:'You\'ve already sent a friend request', ja:'すでに友だち申請を送っています', zh:'已经发送过好友申请', th:'ส่งคำขอเป็นเพื่อนไปแล้ว', vi:'Bạn đã gửi lời mời kết bạn rồi', es:'Ya enviaste una solicitud de amistad', ru:'Вы уже отправили запрос на добавление в друзья'},
    reqAlreadyFriends:{ko:'이미 친구예요', en:'You\'re already friends', ja:'すでに友だちです', zh:'已经是好友了', th:'เป็นเพื่อนกันอยู่แล้ว', vi:'Đã là bạn bè rồi', es:'Ya son amigos', ru:'Вы уже друзья'},
    reqIncoming:{ko:'상대가 먼저 보낸 요청이 있어요 · 친구 탭에서 수락해 주세요', en:'They already sent you a request · accept it in the Friends tab', ja:'相手から申請が届いています · 友だちタブで承認してください', zh:'对方已向你发送申请 · 请在好友页接受', th:'อีกฝ่ายส่งคำขอมาแล้ว · กรุณารับในแท็บเพื่อน', vi:'Họ đã gửi lời mời trước · hãy chấp nhận ở tab Bạn bè', es:'Ya te enviaron una solicitud · acéptala en la pestaña Amigos', ru:'Вам уже отправили запрос · примите его во вкладке «Друзья»'},
    reqDeclined:{ko:'이전에 거절한 요청이에요', en:'This request was declined before', ja:'以前に拒否された申請です', zh:'之前已拒绝过该申请', th:'คำขอนี้ถูกปฏิเสธไปก่อนหน้าแล้ว', vi:'Lời mời này đã bị từ chối trước đó', es:'Esta solicitud se rechazó antes', ru:'Этот запрос был отклонен ранее'},
    reqNotFound:{ko:'계정을 찾을 수 없어요', en:'Account not found', ja:'アカウントが見つかりません', zh:'找不到该账号', th:'ไม่พบบัญชีนี้', vi:'Không tìm thấy tài khoản', es:'No se encontró la cuenta', ru:'Аккаунт не найден'},
    reqUnauthorized:{ko:'로그인이 만료됐어요 · 다시 로그인해 주세요', en:'Session expired · please sign in again', ja:'ログインの有効期限が切れました · 再度ログインしてください', zh:'登录已过期 · 请重新登录', th:'เซสชันหมดอายุแล้ว · กรุณาเข้าสู่ระบบอีกครั้ง', vi:'Phiên đã hết hạn · hãy đăng nhập lại', es:'La sesión expiró · inicia sesión de nuevo', ru:'Сессия истекла · пожалуйста, войдите снова'},
    reqBlocked:{ko:'친구 신청을 보낼 수 없는 상태예요', en:'Can\'t send a friend request to this account', ja:'このアカウントには友だち申請を送れません', zh:'无法向该账号发送好友申请', th:'ไม่สามารถส่งคำขอเป็นเพื่อนไปยังบัญชีนี้ได้', vi:'Không thể gửi lời mời kết bạn tới tài khoản này', es:'No se puede enviar una solicitud a esta cuenta', ru:'Не могу отправить запрос на добавление в друзья этому аккаунту'},
    reqNetwork:{ko:'서버에 연결하지 못했어요 · 다시 시도해 주세요', en:'Couldn\'t reach the server · please try again', ja:'サーバーに接続できませんでした · もう一度お試しください', zh:'无法连接服务器 · 请重试', th:'เชื่อมต่อเซิร์ฟเวอร์ไม่ได้ · กรุณาลองอีกครั้ง', vi:'Không kết nối được máy chủ · vui lòng thử lại', es:'No se pudo conectar con el servidor · inténtalo de nuevo', ru:'Не удалось связаться с сервером · попробуйте еще раз'},
    reqFail:{ko:'친구 신청을 보내지 못했어요', en:'Could not send the friend request', ja:'友だち申請を送れませんでした', zh:'好友申请发送失败', th:'ส่งคำขอเป็นเพื่อนไม่สำเร็จ', vi:'Không gửi được lời mời kết bạn', es:'No se pudo enviar la solicitud', ru:'Не удалось отправить запрос на добавление в друзья'}
  };
  function tr(k, vars){
    var s = L(T[k] || {}) || k;
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function qs(s){ try{ return document.querySelector(s); }catch(e){ return null; } }
  function lsGet(k){ try{ return String(localStorage.getItem(k) || ''); }catch(e){ return ''; } }
  function lsSet(k, v){ try{ localStorage.setItem(k, String(v)); }catch(e){} }
  function jparse(s){ try{ return s ? JSON.parse(s) : null; }catch(e){ return null; } }
  function ch3state(){ try{ return (window.JB_CH3_MESSENGER && window.JB_CH3_MESSENGER.getState) ? window.JB_CH3_MESSENGER.getState() : null; }catch(e){ return null; } }
  function ch3Toast(msg){
    try{ var te = el('ch3Toast'); if(te){ te.textContent = String(msg); te.classList.add('show'); try{ clearTimeout(window.__v361ToastT); }catch(e0){} window.__v361ToastT = setTimeout(function(){ try{ te.classList.remove('show'); }catch(e1){} }, 2400); return; } }catch(e2){}
    try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(msg); return; } }catch(e3){}
    try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(msg); return; } }catch(e4){}
    try{ if(typeof window.toast === 'function'){ window.toast(msg); return; } }catch(e5){}
  }
  /* v365 (#18): 세션 키 통일(jb_ch3_session) · 세션이 있을 때만 실제 워커로 (로그인 전에는 기기 저장 폴백) */
  function apiToken(){ try{ return String(window.JB_CH3_SESSION || localStorage.getItem('jb_ch3_session') || localStorage.getItem('jb_ch3_session_v1') || ''); }catch(e){ return ''; } }
  function apiBase(){ try{ var b = String(window.JB_CH3_API_BASE || '').replace(/\/+$/, ''); if(!b) return ''; return (window.JB_CH3_SESSION || localStorage.getItem('jb_ch3_session') || localStorage.getItem('jb_ch3_session_v1') || '') ? b : ''; }catch(e){ return ''; } }
  function apiHeaders(){
    var h = { 'Content-Type':'application/json', 'Accept':'application/json' };
    var tk = apiToken(); if(tk) h['Authorization'] = 'Bearer ' + tk;
    try{ if(window.JB_APP_TOKEN) h['X-JB-App-Token'] = window.JB_APP_TOKEN; }catch(e){}
    return h;
  }
  function flagOf(cc){
    var c = String(cc || '').trim().toUpperCase();
    if(!/^[A-Z]{2}$/.test(c)) return '🌏';
    try{ return String.fromCodePoint(0x1F1E6 + c.charCodeAt(0) - 65, 0x1F1E6 + c.charCodeAt(1) - 65); }catch(e){ return '🌏'; }
  }

  /* ---------- 내 ID 저장 ---------- */
  var HANDLE_RE = /^[a-z0-9_]{4,12}$/;
  function normHandle(v){ return String(v == null ? '' : v).trim().replace(/^@+/, '').toLowerCase(); }
  function validHandle(h){ return HANDLE_RE.test(String(h || '')); }
  function handleStore(){ var o = jparse(lsGet(LS_HANDLE)); return (o && typeof o === 'object') ? o : null; }
  function getMyHandleObj(){ var o = handleStore(); return (o && o.handle) ? o : null; }
  function getMyHandle(){ var o = getMyHandleObj(); return o ? String(o.handle) : ''; }
  /* v362: BeeChat ID(@handle) 변경 제한 — v369: 서버가 "변경 후 30일 뒤 다시 가능"(nextChangeAt·canChange 등)을 주면 그 시각까지 잠금,
     필드가 없으면 기존처럼 1회 변경 사용(changedCount>=1) 시 잠금 폴백. 서버 값이 변경 시각·잔여 일수·변경 가능 여부를 우선한다. */
  var CHANGE_COOLDOWN_MS = 30 * 24 * 3600 * 1000;   /* 30일 쿨다운 + 이전 @ID 예약(14~30일) — 서버 nextChangeAt 이 우선 */
  function toEpochMs(v){
    if(v == null || v === '') return 0;
    if(typeof v === 'number' || /^\d+(\.\d+)?$/.test(String(v))){ var n = Number(v); if(!isFinite(n) || n <= 0) return 0; return n < 1000000000000 ? n * 1000 : n; }
    var d = Date.parse(String(v)); return isFinite(d) ? d : 0;
  }
  function serverNextChangeAt(j){
    if(!j || typeof j !== 'object') return 0;
    var cands = [j, j.profile, j.handle, j.data, j.result, j.me, j.limits];
    var ks = ['nextChangeAt', 'nextAllowedAt', 'changeAvailableAt', 'handleChangeAt', 'nextAllowedChangeAt', 'changeAt', 'next_change_at'];
    for(var i = 0; i < cands.length; i++){
      var o = cands[i]; if(!o || typeof o !== 'object') continue;
      for(var k = 0; k < ks.length; k++){ if(o[ks[k]] != null && o[ks[k]] !== ''){ var ms = toEpochMs(o[ks[k]]); if(ms) return ms; } }
    }
    return 0;
  }
  function serverCanChange(j){
    if(!j || typeof j !== 'object') return null;
    var cands = [j, j.profile, j.handle, j.data, j.result, j.me];
    for(var i = 0; i < cands.length; i++){
      var o = cands[i]; if(!o || typeof o !== 'object') continue;
      if(typeof o.canChange === 'boolean') return o.canChange;
      if(typeof o.canChangeId === 'boolean') return o.canChangeId;
      if(typeof o.canChangeHandle === 'boolean') return o.canChangeHandle;
    }
    return null;
  }
  function getChangedCount(){ var o = handleStore(); return o ? Math.max(0, Math.floor(Number(o.changedCount) || 0)) : 0; }
  function isIdLocked(){
    var o = handleStore(); if(!o) return false;
    if(o.canChange === true) return false;
    var nx = Number(o.nextChangeAt || 0);
    if(nx > 0) return Date.now() < nx;   /* 30일 뒤 다시 가능 — 시간이 지나면 풀린다 */
    return getChangedCount() >= 1;
  }
  function lockText(){
    /* v369: 큰 카운트다운 없이 작은 한 줄 안내만 — nextChangeAt 기준 남은 일수 (18:07 확정). 만료되면 isIdLocked()=false 로 변경 가능 */
    var o = handleStore() || {}; var nx = Number(o.nextChangeAt || 0);
    if(nx > Date.now()){ var days = Math.max(1, Math.ceil((nx - Date.now()) / 86400000)); return tr('stLockedDays', { n: days }); }
    return tr('stLocked');
  }
  function serverIdChangeCount(j){
    if(!j || typeof j !== 'object') return null;
    var cands = [j, j.profile, j.handle, j.data, j.result, j.me];
    for(var i = 0; i < cands.length; i++){
      var o = cands[i]; if(!o || typeof o !== 'object') continue;
      var ks = ['idChangeCount', 'changedCount', 'handleChangeCount', 'id_changes'];
      for(var k = 0; k < ks.length; k++){
        var vv = o[ks[k]];
        if(vv !== undefined && vv !== null && vv !== '' && !isNaN(Number(vv))) return Math.max(0, Math.floor(Number(vv)));
      }
      if(o.canChange === false || o.canChangeId === false || o.canChangeHandle === false) return 1;
    }
    return null;
  }
  function applyServerIdState(j){
    var n = serverIdChangeCount(j);
    var ms = serverNextChangeAt(j);
    var can = serverCanChange(j);
    var o = handleStore();
    if(!o){
      if(ms || can === false || n != null){
        var init = { handle:'', synced:false, ts:Date.now(), changedCount: Math.max(0, n == null ? (can === false ? 1 : 0) : n), everIssued:false };
        if(ms) init.nextChangeAt = ms;
        if(can === true) init.canChange = true;
        lsSet(LS_HANDLE, JSON.stringify(init));
      }
      return n;
    }
    var changed = false;
    if(n != null && Math.floor(Number(o.changedCount) || 0) !== n){ o.changedCount = n; changed = true; }
    if(can === true){ if(o.canChange !== true){ o.canChange = true; changed = true; } if(o.nextChangeAt){ delete o.nextChangeAt; changed = true; } }
    else if(can === false){ if(o.canChange){ delete o.canChange; changed = true; } if(!ms && !(Number(o.changedCount) || 0)){ o.changedCount = 1; changed = true; } }
    if(ms){ if(Number(o.nextChangeAt || 0) !== ms){ o.nextChangeAt = ms; changed = true; } }
    if(changed) lsSet(LS_HANDLE, JSON.stringify(o));
    return n;
  }
  function setMyHandle(h, synced){
    var prev = handleStore() || {};
    var prevHandle = String(prev.handle || '');
    var cc = Math.max(0, Math.floor(Number(prev.changedCount) || 0));
    var ever = !!prevHandle || !!prev.everIssued;
    if(!h){
      if(ever) lsSet(LS_HANDLE, JSON.stringify({ handle:'', synced:false, ts:Date.now(), changedCount:cc, everIssued:true }));
      else { try{ localStorage.removeItem(LS_HANDLE); }catch(e0){} }
      var st0 = ch3state(); if(st0 && st0.profile){ try{ delete st0.profile.handle; }catch(e1){} }
      return;
    }
    var nh = String(h);
    /* 최초 발급이 아닌 변경(다른 ID로 바꾸기·삭제 뒤 재발급)이면 변경 1회 사용 */
    if(ever && nh !== prevHandle) cc = Math.max(cc, 1);
    var out = { handle:nh, synced:!!synced, ts:Date.now(), changedCount:cc, everIssued:true };
    if(ever && nh === prevHandle){ if(prev.nextChangeAt) out.nextChangeAt = prev.nextChangeAt; if(prev.canChange === true) out.canChange = true; }
    lsSet(LS_HANDLE, JSON.stringify(out));
    var st = ch3state(); if(st && st.profile){ try{ st.profile.handle = nh; }catch(e2){} }
  }
  /* v369: 앱 재설치·업데이트로 로컬(jb361_handle_v1)이 비어도 서버 프로필(state.profile.handle · idChangeCount)에서 @ID 를 되살린다.
     (재발급은 handle_change_limit 로 막히는데 화면이 「ID 만들기」로 보이는 것 방지 — 모든 모드의 칩·QR 카드·@handle 표시에 반영) */
  var HANDLE_RESTORED = '';
  function restoreHandleFromProfile(){
    try{
      var st = ch3state(); if(!st || !st.open) return false;
      var p = st.profile; if(!p) return false;
      var sh = normHandle(p.handle || '');
      if(!sh || !validHandle(sh)) return false;
      if(getMyHandle()){ try{ applyServerIdState(p); }catch(eS){} return false; }
      if(HANDLE_RESTORED === sh) return false;
      HANDLE_RESTORED = sh;
      setMyHandle(sh, true);
      try{ applyServerIdState(p); }catch(eS2){}
      try{ var chip = el('v361MyIdChip'), val = el('v361MyIdVal'); if(chip && val){ if(chip.classList) chip.classList.remove('v361none'); val.textContent = '@' + sh; } }catch(e3){}
      try{ injectMyCardBar(); }catch(e4){}
      return true;
    }catch(e){ return false; }
  }
  /* v369: GET /ch3/profile/handle 응답의 handle 로도 로컬 복원 (프로필 응답에 handle 이 없을 때) */
  var HANDLE_FETCHED = false;
  function fetchServerHandle(){
    try{
      if(HANDLE_FETCHED || getMyHandle()) return false;
      var base = apiBase(); if(!base || typeof fetch !== 'function' || !apiToken()) return false;
      HANDLE_FETCHED = true;
      fetch(base + '/profile/handle', { method:'GET', headers:apiHeaders() }).then(function(r){ return r.text().then(function(tx){ var j = null; try{ j = tx ? JSON.parse(tx) : null; }catch(e0){} return { ok:r.ok, j:j }; }); }).then(function(res){
        var j = res && res.j; if(!j || j.ok === false) return;
        try{ applyServerIdState(j); }catch(e1){}
        var sh = normHandle(j.handle || '');
        if(sh && validHandle(sh) && !getMyHandle()){ setMyHandle(sh, true); try{ applyServerIdState(j); }catch(e2){} try{ injectMyCardBar(); }catch(e3){} }
      }).catch(function(){ HANDLE_FETCHED = false; });
      return true;
    }catch(e){ return false; }
  }
  function handleMapGet(){ var o = jparse(lsGet(LS_HMAP)); return (o && typeof o === 'object') ? o : {}; }
  function handleMapSet(uid, h){ if(!uid || !h) return; try{ var o = handleMapGet(); o[uid] = String(h); lsSet(LS_HMAP, JSON.stringify(o)); }catch(e){} }

  /* v387 55번: 예시(샘플) 디렉터리를 검색 폴백에서 제거 — 실제 데이터(친구·요청·캐시)만 검색된다 */
  var SAMPLE_DIR = [];
  function knownProfiles(){
    var st = ch3state(); var out = []; var seen = {};
    function add(p){
      if(!p || !p.userId) return;
      if(String(p.userId) === 'me') return;
      if(seen[p.userId]) return; seen[p.userId] = 1; out.push(p);
    }
    if(st){
      var arrs = [st.friends || [], st.recommended || [], st.requests || []];
      for(var a = 0; a < arrs.length; a++){
        for(var i = 0; i < arrs[a].length; i++){
          var it = arrs[a][i]; if(!it) continue;
          if(it.profile) add(it.profile); else add(it);
        }
      }
      if(st.profileCache){ for(var k in st.profileCache){ if(Object.prototype.hasOwnProperty.call(st.profileCache, k)) add(st.profileCache[k]); } }
    }
    return out;
  }
  function allDirectory(){
    var out = [], seen = {};
    var km = handleMapGet();
    var src = knownProfiles().concat(SAMPLE_DIR);
    for(var i = 0; i < src.length; i++){
      var p = src[i] || {}; if(!p.userId || String(p.userId) === 'me' || seen[p.userId]) continue; seen[p.userId] = 1;
      var h = String(p.handle || km[p.userId] || '');
      if(!h){
        for(var s = 0; s < SAMPLE_DIR.length; s++){ if(SAMPLE_DIR[s].userId === p.userId){ h = SAMPLE_DIR[s].handle; break; } }
      }
      out.push({ userId:String(p.userId), nickname:String(p.nickname || ''), country:String(p.country || ''), avatar:p.avatar || null, handle:h });
    }
    for(var j = 0; j < SAMPLE_DIR.length; j++){
      var sd = SAMPLE_DIR[j]; if(seen[sd.userId]) continue; seen[sd.userId] = 1; out.push(sd);
    }
    return out;
  }
  function localHandleTaken(h){
    h = normHandle(h);
    var mine = getMyHandle();
    if(h && h === mine) return false;
    var dir = allDirectory();
    for(var i = 0; i < dir.length; i++){ if(String(dir[i].handle || '').toLowerCase() === h) return true; }
    return false;
  }
  function localSearch(qRaw){
    var q = normHandle(qRaw);
    var dir = allDirectory();
    var out = [];
    for(var i = 0; i < dir.length; i++){
      var p = dir[i]; var h = String(p.handle || '').toLowerCase(); var nick = String(p.nickname || '').toLowerCase();
      var hit = (h && h.indexOf(q) >= 0) || (nick && nick.indexOf(q) >= 0);
      if(hit) out.push(p);
    }
    out.sort(function(a, b){
      var ah = String(a.handle || '').toLowerCase(), bh = String(b.handle || '').toLowerCase();
      var ae = (ah === q) ? 0 : (ah.indexOf(q) === 0 ? 1 : 2), be = (bh === q) ? 0 : (bh.indexOf(q) === 0 ? 1 : 2);
      return (ae - be) || String(a.nickname || '').localeCompare(String(b.nickname || ''));
    });
    return out.slice(0, 20);
  }
  function reqLocalGet(){ var o = jparse(lsGet(LS_REQ)); return (o && typeof o === 'object') ? o : {}; }
  function reqLocalSet(uid){ try{ var o = reqLocalGet(); o[String(uid)] = Date.now(); lsSet(LS_REQ, JSON.stringify(o)); }catch(e){} }
  function isFriendUid(uid){
    var st = ch3state(); if(!st) return false;
    for(var i = 0; i < (st.friends || []).length; i++){ if(st.friends[i] && st.friends[i].userId === uid) return true; }
    return false;
  }
  function isRequestedUid(uid){
    var st = ch3state();
    if(st && st.requested && st.requested[uid]) return true;
    /* v368: 세션이 있으면 서버가 기준 — 로그인 전 실패로 기기에 남은 옛 신청 기록(jb361_friend_req_v1)은 무시 */
    if(apiToken()) return false;
    var o = reqLocalGet(); return !!o[String(uid)];
  }
  function markRequested(uid){
    if(!uid) return;
    var st = ch3state();
    if(st){ if(!st.requested) st.requested = {}; try{ st.requested[uid] = true; }catch(e0){} }
  }

  /* ---------- 검색 상태 ---------- */
  var SEARCH = { q:'', items:[], src:'', done:false, note:'' };
  var CHECK = { h:'', ok:false, busy:false };
  var ALLOW_SAVE = false;
  var SAVE_TRIED = '';

  function doSearch(qRaw){
    var q = String(qRaw == null ? '' : qRaw).trim();
    SEARCH.q = q;
    var qn = normHandle(q);
    if(!qn){ SEARCH.items = []; SEARCH.done = false; SEARCH.src = ''; SEARCH.note = ''; paintResults(); return; }
    var base = apiBase();
    var hadSession = !!apiToken();   /* v368: 401 감시가 세션을 지우기 전에 잡아 둔다 */
    function useLocal(){
      SEARCH.items = localSearch(q);
      SEARCH.src = 'local'; SEARCH.done = true;
      SEARCH.note = tr('searchLocalNote');
      paintResults();
    }
    /* v368: 세션(실서버) 모드에서는 실패해도 샘플(SAMPLE_DIR)로 절대 폴백하지 않는다 — 오류 안내 + [다시 시도] */
    function useError(){
      SEARCH.items = []; SEARCH.src = 'error'; SEARCH.done = true;
      SEARCH.note = tr('searchFail');
      paintResults();
    }
    function useTooShort(){
      SEARCH.items = []; SEARCH.src = 'server'; SEARCH.done = true;
      SEARCH.note = tr('searchTooShort');
      paintResults();
    }
    function fail(){ if(hadSession) useError(); else useLocal(); }
    /* 워커 규칙: @ 제거·소문자 정규화 뒤 2자 미만이면 tooShort */
    if(hadSession && qn.length < 2){ useTooShort(); return; }
    if(base && typeof fetch === 'function'){
      SEARCH.src = 'loading';
      paintResults();
      var url = base + '/users/search?q=' + encodeURIComponent(q);
      var guard = setTimeout(function(){ try{ if(SEARCH.src === 'loading') fail(); }catch(e0){} }, 8000);
      try{
        fetch(url, { method:'GET', headers:apiHeaders() }).then(function(r){
          return r.text().then(function(tx){ var j = null; try{ j = tx ? JSON.parse(tx) : null; }catch(e1){} return { ok:r.ok, status:r.status, j:j }; });
        }).then(function(res){
          try{ clearTimeout(guard); }catch(e2){}
          if(SEARCH.src !== 'loading') return;
          var j = res && res.j;
          if(res && res.ok && j && j.ok !== false){
            if(j.tooShort === true){ useTooShort(); return; }
            if(j.users || j.items){
              var arr = j.users || j.items || [];
              var out = [];
              for(var i = 0; i < arr.length; i++){
                var u = arr[i] || {};
                var h = String(u.handle || '');
                if(h){ handleMapSet(u.userId, h); }
                out.push({ userId:String(u.userId || u.id || ''), nickname:String(u.nickname || u.name || ''), country:String(u.country || ''), avatar:u.avatar || null, handle:h });
              }
              SEARCH.items = out; SEARCH.src = 'server'; SEARCH.done = true; SEARCH.note = '';
              paintResults();
              return;
            }
          }
          fail();
        }).catch(function(){ try{ clearTimeout(guard); }catch(e3){} if(SEARCH.src === 'loading') fail(); });
      }catch(e4){ try{ clearTimeout(guard); }catch(e5){} fail(); }
    } else fail();
  }
  /* v368: 409 detail · 404 · 401 · 403 · 네트워크를 하나의 이유 코드로 */
  function reqReason(status, err, detail){
    if(err === 'conflict' || status === 409){
      if(detail === 'already_requested') return 'already_requested';
      if(detail === 'already_friends') return 'already_friends';
      if(detail === 'incoming_request_exists') return 'incoming_request_exists';
      if(detail === 'declined_before') return 'declined_before';
      return 'conflict';
    }
    if(status === 404 || err === 'not_found') return 'not_found';
    if(status === 401 || err === 'unauthorized') return 'unauthorized';
    if(status === 403 || err === 'blocked') return 'blocked';
    if(status === 400 || err === 'bad_fields' || err === 'bad_json' || err === 'self_request') return 'bad_fields';
    return 'network';
  }
  function reqReasonText(reason){
    switch(reason){
      case 'already_requested': return tr('reqAlreadySent');
      case 'already_friends': return tr('reqAlreadyFriends');
      case 'incoming_request_exists': return tr('reqIncoming');
      case 'declined_before': return tr('reqDeclined');
      case 'not_found': return tr('reqNotFound');
      case 'unauthorized': return tr('reqUnauthorized');
      case 'blocked': return tr('reqBlocked');
      case 'network': return tr('reqNetwork');
      default: return tr('reqFail');
    }
  }
  var REQ_BUSY = {};
  /* v368: 친구 신청 공용 구현 — 세션이 있으면 서버 응답만 믿는다(실패를 기기 저장으로 삼키지 않음)
     cb(ok, reason, local) · ok=false 여도 reason==='already_requested'|'already_friends'는 이미 신청/친구 상태 */
  function requestFriend(uid, cb){
    uid = String(uid || '');
    function done(ok, reason, local){ try{ if(typeof cb === 'function') cb(!!ok, reason || '', !!local); }catch(e0){} }
    if(!uid){ done(false, 'not_found'); return; }
    if(REQ_BUSY[uid]) return;
    if(isFriendUid(uid)){ ch3Toast(reqReasonText('already_friends')); done(false, 'already_friends'); return; }
    if(isRequestedUid(uid)){ ch3Toast(reqReasonText('already_requested')); done(false, 'already_requested'); return; }
    var base = apiBase();
    var hasSession = !!apiToken();
    function localSave(){
      /* 로그인 전(mock)일 때만 기기 저장 폴백 */
      reqLocalSet(uid); markRequested(uid);
      ch3Toast(tr('friendReqPending'));
      paintResults(); paintRows();
      done(true, 'local', true);
    }
    if(!hasSession){ localSave(); return; }
    if(!(base && typeof fetch === 'function')){ ch3Toast(tr('reqNetwork')); done(false, 'network'); return; }
    REQ_BUSY[uid] = true;
    function finish(ok, reason){
      try{ delete REQ_BUSY[uid]; }catch(eD){}
      if(ok){
        markRequested(uid);
        ch3Toast(tr('friendReqSent'));
        paintResults(); paintRows();
      } else if(reason === 'already_requested'){
        /* 이미 보낸 요청 — 서버 기준으로 '신청함' 상태를 맞춘다 */
        markRequested(uid);
        ch3Toast(reqReasonText(reason));
        paintResults(); paintRows();
      } else {
        ch3Toast(reqReasonText(reason));
        paintResults();
      }
      done(ok, reason, false);
    }
    try{
      fetch(base + '/friends/request', { method:'POST', headers:apiHeaders(), body:JSON.stringify({ userId:uid }) })
        .then(function(r){ return r.text().then(function(tx){ var j = null; try{ j = tx ? JSON.parse(tx) : null; }catch(e1){} return { ok:r.ok, status:r.status, j:j }; }); })
        .then(function(res){
          var j = res && res.j;
          if(res && res.ok && j && j.ok !== false){ finish(true, ''); return; }
          var err = (j && (j.error || j.code)) || '';
          var detail = (j && j.detail) || '';
          finish(false, reqReason(res ? res.status : 0, err, detail));
        })
        .catch(function(){ finish(false, 'network'); });
    }catch(e2){ try{ delete REQ_BUSY[uid]; }catch(eD2){} ch3Toast(tr('reqNetwork')); done(false, 'network'); }
  }
  function doRequest(uid){
    uid = String(uid || '');
    if(!uid) return;
    requestFriend(uid, null);
  }

  /* ---------- CSS ---------- */
  function injectCss(){
    try{
      if(el('v361Ch3Css')) return;
      var st = document.createElement('style'); st.id = 'v361Ch3Css';
      st.textContent =
        '#v361SearchBox{margin:0 0 10px;padding:9px 10px;border-radius:16px;border:1.5px solid var(--v-line,#E1E4EA);background:var(--v-surface,#fff);color:var(--v-text,#111318)}' +
        '#v361SearchBox .v361sbTop{display:flex;align-items:center;gap:6px;margin-bottom:7px}' +
        '#v361MyIdChip{display:inline-flex;align-items:center;gap:5px;max-width:100%;min-height:28px;padding:3px 10px;border-radius:999px;border:1.5px solid var(--v-line2,#CFD3DB);background:var(--v-chip,#ECEFF3);color:var(--v-text,#111318);font-family:inherit;font-size:11px;font-weight:800;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '#v361MyIdChip b{font-size:12px;font-weight:900;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '#v361MyIdChip.v361none{border-style:dashed}' +
        '#v361SearchBox .v361sbRow{display:flex;align-items:center;gap:6px}' +
        '#v361SearchInput{flex:1 1 auto;min-width:0;height:40px;border-radius:12px;border:1.5px solid var(--v-line2,#CFD3DB);padding:0 11px;font-family:inherit;font-size:13px;font-weight:700;background:var(--v-bg,#F2F3F5);color:var(--v-text,#111318);outline:none}' +
        '#v361SearchInput::placeholder{color:var(--v-mute,#6E7686);font-weight:700}' +
        '#v361SearchBtn{flex:0 0 auto;min-width:58px;height:40px;padding:0 12px;border-radius:12px;border:1.5px solid #2B2110;background:#FFD43B;color:#171200;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        'html[data-theme="dark"] #v361SearchBtn{border-color:#C9A300;background:#FFD43B;color:#171200}' +
        '#v361SearchNote{margin:6px 2px 0;font-size:10.5px;font-weight:700;line-height:1.35;color:var(--v-sub,#474E5C)}' +
        '#v361SearchResults{display:flex;flex-direction:column;gap:6px;margin-top:7px}' +
        '#v361SearchResults:empty{margin-top:0}' +
        '.v361srCard{display:flex;align-items:center;gap:8px;padding:8px 9px;border-radius:13px;border:1.5px solid var(--v-line,#E1E4EA);background:var(--v-surface2,#F6F7F9)}' +
        '.v361srAv{flex:0 0 auto;width:40px;height:40px;border-radius:50%;overflow:hidden;display:flex;align-items:center;justify-content:center;background:var(--v-chip,#ECEFF3);font-size:15px;font-weight:900;color:var(--v-text,#111318)}' +
        '.v361srAv img{width:100%;height:100%;object-fit:cover;display:block}' +
        '.v361srMid{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:2px}' +
        '.v361srNick{font-size:13px;font-weight:900;line-height:1.2;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '.v361srSub{display:flex;align-items:center;gap:4px;min-width:0;font-size:11px;font-weight:800;color:var(--v-sub,#474E5C)}' +
        '.v361srHandle{font-family:ui-monospace,Menlo,Consolas,monospace;font-weight:800;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '.v361srAdd{flex:0 0 auto;min-height:34px;padding:5px 11px;border-radius:999px;border:1.5px solid #2B2110;background:#FFD43B;color:#171200;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '.v361srAdd[disabled]{background:var(--v-chip,#ECEFF3);border-color:var(--v-line2,#CFD3DB);color:var(--v-sub,#474E5C);cursor:default}' +
        '.v361srEmpty{padding:8px 2px;font-size:11.5px;font-weight:700;color:var(--v-sub,#474E5C);text-align:center}' +
        '.v361srRetry{display:block;margin:7px auto 0;min-height:38px;padding:8px 16px;border-radius:999px;border:1.5px solid #2B2110;background:#FFD43B;color:#171200;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        /* 내 ID 표시 칩 */
        '.v361idTag{display:inline-block;margin-left:5px;padding:1px 7px;border-radius:999px;border:1px solid var(--v-line2,#CFD3DB);background:var(--v-chip,#ECEFF3);font-family:ui-monospace,Menlo,Consolas,monospace;font-size:10.5px;font-weight:800;font-style:normal;color:var(--v-sub,#474E5C);vertical-align:middle;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '.v361idTag.big{font-size:12px;padding:3px 10px;margin:4px 0 0}' +
        '.ch3-myinfo .v361idTag{display:inline-block}' +
        '#v361MyCardId{flex:0 0 auto;min-height:34px;padding:6px 10px;border-radius:999px;border:1.5px solid rgba(233,207,130,.85);background:rgba(233,207,130,.14);color:#f2dc9f;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:11.5px;font-weight:900;cursor:pointer;-webkit-tap-highlight-color:transparent;max-width:46%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '#v361MyCardId.v361none{font-family:inherit;border-style:dashed}' +
        /* v358 명함 바는 클래스(.v358MyCardBar)로 그려지고 CSS 는 #v358MyCardBar — 둘 다 맞춰 둔다 */
        '.v358MyCardBar,#v358MyCardBar{display:flex;align-items:center;gap:8px;padding:8px 10px;background:linear-gradient(135deg,#22232a,#191a1f);border-top:1px solid rgba(214,174,80,.28)}' +
        '.v358MyCardBar #v358MyCardLab,#v358MyCardBar #v358MyCardLab{flex:1 1 auto;min-width:0;font-size:12.5px;font-weight:900;color:#f2dc9f;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        /* 프로필 편집 — ID 칸 */
        '#v361HandleField{margin-bottom:10px}' +
        '#v361HandleField .v361hfRow{display:flex;align-items:center;gap:6px}' +
        '#v361HandleField .v361hfRow input{flex:1 1 auto;min-width:0;height:40px;border-radius:12px;border:1.5px solid var(--v-line2,#CFD3DB);padding:0 11px;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:13.5px;font-weight:700;background:var(--v-surface,#fff);color:var(--v-text,#111318);outline:none;text-transform:lowercase}' +
        '#v361HandleCheck{flex:0 0 auto;min-width:58px;height:40px;padding:0 12px;border-radius:12px;border:1.5px solid #2B2110;background:#FFD43B;color:#171200;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        '#v361HandleStatus{min-height:15px;margin:5px 2px 0;font-size:10.5px;font-weight:800;line-height:1.35;color:var(--v-sub,#474E5C)}' +
        '#v361HandleStatus.ok{color:#15803d}' +
        'html[data-theme="dark"] #v361HandleStatus.ok{color:#4ADE80}' +
        '#v361HandleStatus.err{color:#b91c1c}' +
        'html[data-theme="dark"] #v361HandleStatus.err{color:#FF7066}' +
        '#v361HandleStatus.lock{color:#b45309}' +
        'html[data-theme="dark"] #v361HandleStatus.lock{color:#FBBF24}' +
        '#v361HandleField .v361hfRow input:disabled{opacity:.6}' +
        '#v361HandleCheck:disabled{opacity:.45;cursor:default}' +
        '#v361HandleField .v361hfRule{margin:2px 2px 0;font-size:10px;font-weight:700;line-height:1.35;color:var(--v-mute,#6E7686)}' +
        '@media (max-width:360px){#v361SearchBox{padding:8px}#v361SearchInput{font-size:12.5px}.v361srAdd{padding:5px 9px;font-size:11px}}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* ---------- DOM 그리기 ---------- */
  function avatarInner(p){
    var av = p && p.avatar;
    if(av && av.type === 'photo' && av.fileId){
      return '<span class="v361srAv">' + esc(String(p.nickname || '?').slice(0, 1).toUpperCase()) + '</span>';
    }
    var ch = (av && av.character) || 'baseball';
    if(CHARS.indexOf(ch) < 0) ch = 'baseball';
    return '<span class="v361srAv"><img src="' + esc(ASSET_BASE + 'avatar-' + ch + '.webp') + '" alt="" loading="lazy"></span>';
  }
  function resultCardsHtml(){
    if(!SEARCH.done && !SEARCH.q) return '';
    if(SEARCH.src === 'loading') return '<div class="v361srEmpty">…</div>';
    if(SEARCH.src === 'error') return '<div class="v361srEmpty" data-v361-err="1">' + esc(tr('searchFail')) + '</div><button type="button" class="v361srRetry" data-v361-retry="1">' + esc(tr('searchRetry')) + '</button>';
    if(!SEARCH.items || !SEARCH.items.length) return SEARCH.done ? '<div class="v361srEmpty">' + esc((SEARCH.src === 'server' && SEARCH.note) ? SEARCH.note : tr('resultNone')) + '</div>' : '';
    var h = '';
    for(var i = 0; i < SEARCH.items.length; i++){
      var p = SEARCH.items[i];
      var fr = isFriendUid(p.userId), rq = isRequestedUid(p.userId);
      var label = fr ? tr('isFriend') : (rq ? tr('requested') : tr('addFriend'));
      var dis = (fr || rq) ? ' disabled' : '';
      h += '<div class="v361srCard" data-v361-uid="' + esc(p.userId) + '" data-v361-handle="' + esc(p.handle || '') + '">' + avatarInner(p) +
        '<span class="v361srMid"><b class="v361srNick">' + esc(p.nickname || '') + '</b>' +
        '<span class="v361srSub"><span class="v361srFlag">' + flagOf(p.country) + '</span>' + (p.country ? '<span>' + esc(String(p.country).toUpperCase()) + '</span>' : '') +
        (p.handle ? '<span class="v361srHandle">@' + esc(p.handle) + '</span>' : '') + '</span></span>' +
        '<button type="button" class="v361srAdd" data-v361-add="' + esc(p.userId) + '"' + dis + '>' + esc(label) + '</button></div>';
    }
    return h;
  }
  function paintResults(){
    var box = el('v361SearchResults'); if(!box) return false;
    box.innerHTML = resultCardsHtml();
    var note = el('v361SearchNote');
    if(note){
      var nt = (SEARCH.done && SEARCH.src === 'local') ? SEARCH.note : '';
      if(note.textContent !== nt) note.textContent = nt;
      note.hidden = !nt;
    }
    return true;
  }

  function searchBoxHtml(){
    var h = getMyHandle();
    var chip = h
      ? '<button type="button" id="v361MyIdChip" class="v361idchip"><span>' + esc(tr('myId')) + '</span><b id="v361MyIdVal">@' + esc(h) + '</b></button>'
      : '<button type="button" id="v361MyIdChip" class="v361idchip v361none"><b id="v361MyIdVal">' + esc(tr('makeId')) + '</b></button>';
    return '<div id="v361SearchBox" data-v361-search="1">' +
      '<div class="v361sbTop">' + chip + '</div>' +
      '<div class="v361sbRow">' +
        '<input id="v361SearchInput" type="search" inputmode="search" autocomplete="off" autocapitalize="off" spellcheck="false" maxlength="24" placeholder="' + esc(tr('searchPh')) + '" aria-label="' + esc(tr('searchAria')) + '">' +
        '<button type="button" id="v361SearchBtn">' + esc(tr('searchBtn')) + '</button>' +
      '</div>' +
      '<div id="v361SearchNote" hidden></div>' +
      '<div id="v361SearchResults"></div>' +
    '</div>';
  }
  function openMyProfileEdit(app){
    try{
      var mc = app ? app.querySelector('.ch3-mycard') : qs('#ch3App .ch3-mycard');
      if(mc && mc.click){ mc.click(); return true; }
    }catch(e0){}
    try{ var st = ch3state(); if(st){ st.sheet = { type: 'profileEdit' }; } }catch(e1){}
    return false;
  }
  function bindSearchBox(){
    var inp = el('v361SearchInput'), btn = el('v361SearchBtn'), chip = el('v361MyIdChip'), box = el('v361SearchResults');
    if(inp && !inp.__v361b){
      inp.__v361b = true;
      try{ if(document.activeElement !== inp) inp.value = SEARCH.q || ''; }catch(e0){}
      inp.addEventListener('input', function(){ SEARCH.q = inp.value; });
      inp.addEventListener('keydown', function(ev){ if(ev && (ev.key === 'Enter' || ev.keyCode === 13)){ try{ ev.preventDefault(); }catch(e1){} doSearch(inp.value); } });
    }
    if(btn && !btn.__v361b){ btn.__v361b = true; btn.addEventListener('click', function(ev){ try{ ev.preventDefault(); }catch(e0){} var i = el('v361SearchInput'); doSearch(i ? i.value : ''); }); }
    if(chip && !chip.__v361b){ chip.__v361b = true; chip.addEventListener('click', function(ev){ try{ ev.preventDefault(); }catch(e0){} openMyProfileEdit(el('ch3App')); }); }
    if(box && !box.__v361b){
      box.__v361b = true;
      box.addEventListener('click', function(ev){
        try{
          var rt = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v361-retry]') : null;
          if(rt){ ev.preventDefault(); doSearch(SEARCH.q); return; }
          var b = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v361-add]') : null;
          if(b && !b.disabled){ ev.preventDefault(); doRequest(b.getAttribute('data-v361-add') || ''); }
        }catch(e0){}
      });
    }
    paintResults();
  }
  function injectFriendsSearch(app, st){
    try{
      var main = app.querySelector('.ch3-main'); if(!main) return false;
      var box = el('v361SearchBox');
      if(!box){
        box = document.createElement('div');
        box.innerHTML = searchBoxHtml();
        box = box.firstChild;
        var first = main.firstChild;
        if(first) main.insertBefore(box, first); else main.appendChild(box);
      } else if(box.parentNode !== main){
        main.insertBefore(box, main.firstChild);
      }
      /* 미발급/변경 반영 */
      var h = getMyHandle(); var chip = el('v361MyIdChip'), val = el('v361MyIdVal');
      if(chip && val){
        if(h){ if(chip.classList) chip.classList.remove('v361none'); val.textContent = '@' + h; }
        else { if(chip.classList) chip.classList.add('v361none'); val.textContent = tr('makeId'); }
      }
      bindSearchBox();
      return true;
    }catch(e){ return false; }
  }

  function handleForUid(uid){
    if(!uid) return '';
    var km = handleMapGet();
    if(km[uid]) return String(km[uid]);
    var dir = allDirectory();
    for(var i = 0; i < dir.length; i++){ if(dir[i].userId === uid) return String(dir[i].handle || ''); }
    return '';
  }
  function injectHandleTags(app, st){
    try{
      var myH = getMyHandle();
      /* 내 프로필 카드(.ch3-mycard) */
      var myInfo = app.querySelector('.ch3-mycard .ch3-myinfo');
      if(myInfo && myH){
        var old = myInfo.querySelector('.v361idTag');
        if(!old){
          var b = myInfo.querySelector('b');
          var tag = document.createElement('i'); tag.className = 'v361idTag'; tag.textContent = '@' + myH;
          if(b && b.parentNode === myInfo) myInfo.insertBefore(tag, b.nextSibling); else myInfo.appendChild(tag);
        } else if(old.textContent !== '@' + myH) old.textContent = '@' + myH;
      }
      /* 친구·추천 행 */
      try{
        var rows = app.querySelectorAll('.ch3-row[data-uid], .ch3-reccard[data-uid]');
        for(var i = 0; i < rows.length; i++){
          var r = rows[i]; var uid = r.getAttribute('data-uid');
          var h = handleForUid(uid); if(!h) continue;
          if(r.querySelector('.v361idTag')) continue;
          var b2 = r.querySelector('.ch3-rowmid b') || r.querySelector('b');
          var t2 = document.createElement('i'); t2.className = 'v361idTag'; t2.textContent = '@' + h;
          if(b2 && b2.parentNode) b2.parentNode.insertBefore(t2, b2.nextSibling); else r.appendChild(t2);
        }
      }catch(e1){}
      return true;
    }catch(e){ return false; }
  }
  function injectProfileCardTag(app, st){
    try{
      if(!st.sheet || st.sheet.type !== 'profileCard') return false;
      var uid = (st.sheetData && st.sheetData.uid) || '';
      var card = app.querySelector('.ch3-profilecard'); if(!card) return false;
      if(card.querySelector('.v361idTag')) return true;
      var h = handleForUid(uid);
      if(!h){
        var pr = null; var dir = allDirectory();
        for(var i = 0; i < dir.length; i++){ if(dir[i].userId === uid){ pr = dir[i]; break; } }
        if(pr && pr.handle) h = pr.handle;
      }
      if(!h) return false;
      var b = card.querySelector('b');
      var tag = document.createElement('i'); tag.className = 'v361idTag big'; tag.textContent = '@' + h;
      if(b && b.parentNode) b.parentNode.insertBefore(tag, b.nextSibling); else card.appendChild(tag);
      return true;
    }catch(e){ return false; }
  }
  function injectMyCardBar(){
    try{
      var bar = qs('#v358MyCardBar') || qs('.v358MyCardBar'); if(!bar) return false;
      var h = getMyHandle();
      var b = el('v361MyCardId');
      if(!b){
        b = document.createElement('button'); b.type = 'button'; b.id = 'v361MyCardId';
        var lab = el('v358MyCardLab');
        if(lab && lab.parentNode === bar) bar.insertBefore(b, lab); else bar.appendChild(b);
        b.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} openMyProfileEdit(el('ch3App')); });
      } else if(b.parentNode !== bar) bar.insertBefore(b, bar.firstChild);
      if(h){ b.textContent = '@' + h; if(b.classList) b.classList.remove('v361none'); }
      else { b.textContent = tr('makeId'); if(b.classList) b.classList.add('v361none'); }
      return true;
    }catch(e){ return false; }
  }

  /* ---------- 프로필 편집 — ID 칸 ---------- */
  function handleStatus(kind, text){
    var s = el('v361HandleStatus'); if(!s) return;
    s.className = 'v361hfSt' + (kind ? (' ' + kind) : '');
    s.textContent = text || '';
  }
  /* v362: 잠김(1회 변경 사용) — 입력칸·확인 버튼을 막고 현재 ID 를 그대로 유지 */
  function refreshLockUi(){
    var inp = el('v361HandleInput'), ck = el('v361HandleCheck');
    var locked = isIdLocked();
    if(inp){
      if(!!inp.disabled !== locked) inp.disabled = locked;
      if(locked){ var mh = getMyHandle(); if(mh && String(inp.value || '') !== mh) inp.value = mh; }
    }
    if(ck && !!ck.disabled !== locked) ck.disabled = locked;
    return locked;
  }
  function refreshCheckUi(){
    var inp = el('v361HandleInput'); if(!inp) return;
    if(isIdLocked()){ refreshLockUi(); handleStatus('lock', lockText()); return; }
    refreshLockUi();
    var v = normHandle(inp.value);
    var mine = getMyHandle();
    if(!v){ handleStatus('', ''); return; }
    if(!validHandle(v)){ handleStatus('err', tr('stInvalid')); return; }
    if(v === mine){ handleStatus('ok', tr('stMine')); return; }
    if(CHECK.ok && CHECK.h === v) handleStatus('ok', tr('stAvail'));
    else handleStatus('', tr('stNeedCheck'));
  }
  function checkHandle(cb){
    var inp = el('v361HandleInput'); if(!inp) return false;
    if(isIdLocked()){ refreshLockUi(); handleStatus('lock', lockText()); if(cb) cb(false); return false; }
    var v = normHandle(inp.value);
    if(v !== inp.value) inp.value = v;
    if(!validHandle(v)){ handleStatus('err', tr('stInvalid')); if(cb) cb(false); return false; }
    var mine = getMyHandle();
    if(v === mine){ CHECK = { h:v, ok:true, busy:false }; handleStatus('ok', tr('stMine')); if(cb) cb(true); return true; }
    if(CHECK.busy) return false;
    CHECK.busy = true; CHECK.h = v; CHECK.ok = false;
    var base = apiBase();
    function done(avail, src, reason){
      CHECK = { h:v, ok:!!avail, busy:false };
      /* v370: GET ?check=1 의 reason 이 reserved_prev(최근에 바꾼 내 @ID 예약)면 일반 「이미 사용 중」 대신 예약 문구 */
      var failTxt = (reason === 'reserved_prev') ? tr('reservedPrev') : tr('stTaken');
      handleStatus(avail ? 'ok' : 'err', avail ? tr('stAvail') : failTxt);
      if(cb) cb(!!avail);
    }
    function localCheck(){ done(!localHandleTaken(v), 'local'); }
    if(base && typeof fetch === 'function'){
      var url = base + '/profile/handle?check=1&handle=' + encodeURIComponent(v);
      var guard = setTimeout(function(){ try{ CHECK.busy = false; }catch(e0){} localCheck(); }, 7000);
      try{
        fetch(url, { method:'GET', headers:apiHeaders() }).then(function(r){
          return r.text().then(function(tx){ var j = null; try{ j = tx ? JSON.parse(tx) : null; }catch(e1){} return { ok:r.ok, j:j }; });
        }).then(function(res){
          try{ clearTimeout(guard); }catch(e2){}
          if(CHECK.busy && CHECK.h === v){
            var j = res && res.j;
            if(res && res.ok && j){
              applyServerIdState(j);
              if(isIdLocked()){ CHECK.busy = false; refreshLockUi(); handleStatus('lock', lockText()); if(cb) cb(false); return; }
            }
            if(res && res.ok && j && j.ok !== false && (j.available === true || j.available === false)) done(j.available !== false, 'server', String(j.reason || ''));
            else { CHECK.busy = false; localCheck(); }
          }
        }).catch(function(){ try{ clearTimeout(guard); }catch(e3){} if(CHECK.busy){ CHECK.busy = false; localCheck(); } });
      }catch(e4){ try{ clearTimeout(guard); }catch(e5){} CHECK.busy = false; localCheck(); }
    } else localCheck();
    return true;
  }
  function persistHandle(h, cb){
    var base = apiBase();
    function localStore(){
      setMyHandle(h, false);
      try{ setTimeout(function(){ try{ ch3Toast(tr('savePending')); }catch(eT){} }, 520); }catch(e0){ ch3Toast(tr('savePending')); }
      if(cb) cb(false);
    }
    if(base && typeof fetch === 'function'){
      try{
        fetch(base + '/profile/handle', { method:'POST', headers:apiHeaders(), body:JSON.stringify({ handle:h }) }).then(function(r){
          return r.text().then(function(tx){ var j = null; try{ j = tx ? JSON.parse(tx) : null; }catch(e0){} return { ok:r.ok, status:r.status, j:j }; });
        }).then(function(res){
          /* v365 (#18): 403 handle_change_limit — 서버가 1회 변경 제한을 거절하면 idChangeCount/canChange 로 잠금을 반영한다 (기기에 저장하지 않음) */
          var jj = res && res.j;
          var isLimit = !!(res && (res.status === 403 || jj && (jj.error === 'handle_change_limit' || jj.error === 'handle_cooldown')) && jj && (jj.error === 'handle_change_limit' || jj.error === 'handle_cooldown' || jj.code === 'handle_change_limit'));
          /* v369: 30일 쿨다운(403 handle_cooldown) · 예약된 이전 ID(409 handle_reserved) */
          var isReserved = !!(res && res.status === 409 && jj && (jj.error === 'handle_reserved' || jj.detail === 'reserved_prev'));
          if(isReserved){ try{ ch3Toast(tr('reservedPrev')); }catch(eR0){} if(cb) cb(false); return; }
          if(isLimit){
            var n = serverIdChangeCount(jj);
            var o = handleStore() || { handle: getMyHandle() || '', everIssued: true };
            o.changedCount = Math.max(1, n == null ? 1 : n);
            lsSet(LS_HANDLE, JSON.stringify(o));
            try{ applyServerIdState(jj); }catch(eS1){}
            try{ refreshLockUi(); handleStatus('lock', lockText()); }catch(eL1){}
            if(cb) cb(false);
            return;
          }
          if(res && res.ok && res.j && res.j.ok !== false){
            setMyHandle(h, true);
            try{ applyServerIdState(res.j); }catch(eS){}
            try{ refreshLockUi(); }catch(eL){}
            try{ setTimeout(function(){ try{ ch3Toast(tr('saveDone')); }catch(eT){} }, 420); }catch(e0){ ch3Toast(tr('saveDone')); }
            if(cb) cb(true);
          } else localStore();
        }).catch(function(){ localStore(); });
      }catch(e1){ localStore(); }
    } else localStore();
  }
  var SAVE_HANDLER = null;
  function injectProfileEdit(app, st){
    try{
      var sheet = app.querySelector('.ch3-sheet'); if(!sheet) return false;
      try{ if(st && st.profile) applyServerIdState(st.profile); }catch(eS0){}
      var saveBtn = sheet.querySelector('[data-act="profileSave"]');
      if(!el('v361HandleField')){
        var field = document.createElement('div');
        field.className = 'ch3-field';
        field.id = 'v361HandleField';
        var myH = getMyHandle();
        field.innerHTML = '<label for="v361HandleInput">' + esc(tr('handleLabel')) + '</label>' +
          '<div class="v361hfRow"><input id="v361HandleInput" type="text" maxlength="13" autocomplete="off" autocapitalize="none" spellcheck="false" placeholder="' + esc(tr('handlePh')) + '"><button type="button" id="v361HandleCheck">' + esc(tr('checkBtn')) + '</button></div>' +
          '<div id="v361HandleStatus"></div>' +
          '<div class="v361hfRule">' + esc(tr('handleRule')) + '</div>';
        if(saveBtn && saveBtn.parentNode === sheet) sheet.insertBefore(field, saveBtn); else sheet.appendChild(field);
        var inp = el('v361HandleInput');
        if(inp){
          inp.value = myH || '';
          inp.addEventListener('input', function(){
            var v = normHandle(inp.value);
            if(inp.value !== v) inp.value = v;
            if(CHECK.h && CHECK.h !== v) CHECK.ok = false;
            refreshCheckUi();
          });
          inp.addEventListener('keydown', function(ev){ if(ev && (ev.key === 'Enter' || ev.keyCode === 13)){ try{ ev.preventDefault(); }catch(e0){} checkHandle(); } });
        }
        var ck = el('v361HandleCheck'); if(ck) ck.addEventListener('click', function(ev){ try{ ev.preventDefault(); }catch(e0){} checkHandle(); });
        CHECK = { h:myH || '', ok:!!myH, busy:false };
        refreshCheckUi();
      }
      if(saveBtn && !saveBtn.__v361bound){
        saveBtn.__v361bound = true;
        SAVE_HANDLER = function(ev){
          try{
            if(ALLOW_SAVE){ ALLOW_SAVE = false; return; }
            var inp2 = el('v361HandleInput'); if(!inp2) return;
            var v = normHandle(inp2.value);
            if(inp2.value !== v) inp2.value = v;
            var mineLock = getMyHandle();
            if(isIdLocked()){
              /* v362: 1회 변경을 마쳤으면 새 ID 저장을 막는다(다른 프로필 항목 저장은 그대로 통과) */
              if(v !== mineLock){
                try{ ev.preventDefault(); ev.stopPropagation(); }catch(eL0){}
                refreshLockUi(); handleStatus('lock', lockText());
                return;
              }
              return;
            }
            if(!v){
              /* 빈 칸 = ID 없음(지우기) — 비우고 저장 진행 */
              if(getMyHandle()) setMyHandle('', false);
              return;
            }
            if(!validHandle(v)){
              handleStatus('err', tr('stInvalid'));
              try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){}
              return;
            }
            var mine = getMyHandle();
            if(v === mine) return;
            if(!(CHECK.ok && CHECK.h === v)){
              try{ ev.preventDefault(); ev.stopPropagation(); }catch(e1){}
              checkHandle(function(ok){
                if(!ok) return;
                persistHandle(v, function(){
                  /* 같은 버튼의 click() 는 진행 중이면 무시되므로(HTML click-in-progress) 다음 틱에 다시 누른다 */
                  setTimeout(function(){
                    ALLOW_SAVE = true;
                    try{ saveBtn.click(); }catch(e2){ ALLOW_SAVE = false; }
                  }, 0);
                });
              });
              return;
            }
            /* 이미 확인된 새 ID → 저장 진행(핸들 먼저 기록) */
            persistHandle(v, null);
          }catch(e){ }
        };
        saveBtn.addEventListener('click', SAVE_HANDLER, true);
      }
      try{ if(refreshLockUi()) handleStatus('lock', lockText()); }catch(eLk){}
      return true;
    }catch(e){ return false; }
  }

  /* ---------- 주입 진입점 ---------- */
  function paintResultsSafe(){ try{ paintResults(); }catch(e){} }
  function paintRows(){
    try{ var app = el('ch3App'); var st = ch3state(); if(app && st){ injectHandleTags(app, st); injectProfileEdit(app, st); } }catch(e){}
  }
  function injectAll(){
    try{
      var st = ch3state(); if(!st || !st.open) return false;
      var app = el('ch3App'); if(!app || app.hidden) return false;
      injectCss();
      /* v369: 로컬에 @ID 가 없으면 서버 프로필 handle 로 복원 */
      try{ restoreHandleFromProfile(); }catch(eRes){}
      try{ if(!getMyHandle()) fetchServerHandle(); }catch(eRes2){}
      /* v369: 친구 탭 메인 검색 박스(#v361SearchBox) 제거 — 친구 검색은 「친구 추가」 모달의 Bee ID 탭(v363 자체 검색 UI)에만 있다.
         남아 있는 옛 박스가 있으면 치운다 (검색 함수 doSearch·requestFriend 등은 v363 Bee ID 탭이 그대로 쓴다). */
      if(st.view !== 'room' && st.tab === 'friends'){
        try{ var oldBox = el('v361SearchBox'); if(oldBox && oldBox.parentNode && !(oldBox.closest && oldBox.closest('#v363PaneId'))) oldBox.parentNode.removeChild(oldBox); }catch(e0){}
      }
      try{ injectHandleTags(app, st); }catch(e1){}
      if(st.sheet){
        if(st.sheet.type === 'profileEdit'){ try{ injectProfileEdit(app, st); }catch(e2){} }
        else if(st.sheet.type === 'profileCard'){ try{ injectProfileCardTag(app, st); }catch(e3){} }
      }
      try{ injectMyCardBar(); }catch(e4){}
      return true;
    }catch(e){ return false; }
  }
  function hookAfterRender(){
    try{
      var j = window.jb347Ch3;
      if(j && typeof j.afterRender === 'function' && !j.afterRender.__v361wrap){
        var orig = j.afterRender;
        var w = function(){ var r = orig.apply(this, arguments); try{ injectAll(); }catch(e){} return r; };
        w.__v361wrap = true;
        j.afterRender = w;
        return true;
      }
    }catch(e){}
    return false;
  }

  function init(){
    try{ injectCss(); }catch(e0){}
    try{ hookAfterRender(); }catch(e1){}
    try{ setTimeout(function(){ try{ hookAfterRender(); injectAll(); }catch(e){} }, 600); }catch(e2){}
    try{
      setInterval(function(){
        try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v361Ch3')) return; }catch(eP){}
        try{ hookAfterRender(); }catch(e0){}
        try{ var app = el('ch3App'); if(app && !app.hidden) injectAll(); }catch(e1){}
      }, 500);
    }catch(e3){}
    try{
      document.addEventListener('change', function(ev){
        try{ if(ev && ev.target && ev.target.id === 'uiLangSel'){ setTimeout(function(){ try{ injectAll(); }catch(e){} }, 420); } }catch(e0){}
      }, true);
    }catch(e4){}
  }

  try{
    if(typeof window !== 'undefined'){
      window.jb361Ch3 = {
        version: VERSION, T: T, t: tr, _norm: normHandle, _valid: validHandle,
        getMyHandle: getMyHandle, getMyHandleObj: getMyHandleObj, setMyHandle: setMyHandle,
        isIdLocked: isIdLocked, getChangedCount: getChangedCount,
        checkHandleLocal: localHandleTaken, searchLocal: localSearch, doSearch: doSearch, doRequest: doRequest,
        restoreHandleFromProfile: restoreHandleFromProfile,
        requestFriend: requestFriend, reqReason: reqReason, reqReasonText: reqReasonText, markRequested: markRequested, isRequestedUid: isRequestedUid,
        inject: injectAll, _search: function(){ return SEARCH; }, _check: function(){ return CHECK; },
        LS: { HANDLE: LS_HANDLE, REQ: LS_REQ, HMAP: LS_HMAP }, SAMPLE_DIR: SAMPLE_DIR,
        handleForUid: handleForUid, handleMap: handleMapGet
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
