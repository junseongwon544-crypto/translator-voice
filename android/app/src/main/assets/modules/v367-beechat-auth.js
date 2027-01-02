/* =====================================================================
   v367 🐝 C. BeeChat 실서버 로그인 — Google 로그인 → POST /ch3/auth/google → 세션(jb_ch3_session) → Bearer
     · 흐름: [Google로 로그인] → jb342.googleSignIn(clientId) → AndroidBridge.beechatGoogleSignIn(서버 client ID)
             → window.jb342AuthResult({kind:"google", ok, idToken, email, error})
             → POST https://june-bee-ai.junseongwon544.workers.dev/ch3/auth/google { idToken }
             → { ok:true, session:"sess_<64hex>" } → localStorage.jb_ch3_session (+ window.JB_CH3_SESSION · 시각 · 이메일)
             → 이후 모든 /ch3/* 호출이 apiHeaders()/apiBase() 로 Authorization: Bearer sess_… 를 붙여 실제 워커로 붙는다
               (v361-beechat-id 검색·내 ID · ch3-messenger realApi · v347-beechat 밀기·당기기 · v364-location)
     · 실패: 401 id_token_invalid → 「로그인 확인에 실패했어요」 · 세션 없음/만료(30일) → 로컬(mock) 폴백 그대로
     · 어디서: ① 친구 탭 맨 위 로그인 카드 ② ⚙️ BeeChat 설정 시트 「Google 로그인」 행
     · 로그아웃: 세션·시각·이메일 삭제 + jb342.signOut() + 화면 다시 그림(목 폴백)
     · 401 감시: fetch 를 감싸 /ch3/* 응답이 401 이면 세션을 지우고 「로그인이 만료됐어요」 안내 + 로그인 카드
     · client ID 는 코드에 하드코딩하지 않는다 — window.JB_CH3_GOOGLE_CLIENT_ID → AndroidBridge.beechatGoogleClientId()
       (google-services.json 의 default_web_client_id 또는 BuildConfig.CH3_GOOGLE_CLIENT_ID) → localStorage 순서, 빈 값이면 안내
     · 버전 1.0.167 / 367 · index.html 무증가 (v347-gems v367-loader 가 불러온다)
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
  var WORKER = 'https://june-bee-ai.junseongwon544.workers.dev';
  var AUTH_PATH = '/auth/google';
  var LS_SESSION = 'jb_ch3_session';
  var LS_OLD = 'jb_ch3_session_v1';
  var LS_AT = 'jb_ch3_session_at';
  var LS_EMAIL = 'jb_ch3_session_email';
  var LS_EXP = 'jb367_auth_expired';
  var TTL_MS = 30 * 24 * 3600 * 1000;   /* 서버 세션 TTL 30일 */
  var LANGS = ['ko','en','ja','zh','th','vi','es'];

  function lang(){
    var l = 'ko';
    try{ l = String(localStorage.getItem('ui_lang_v1') || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function L(row){ return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  var T = {
    loginBtn:{ko:'Google로 로그인', en:'Sign in with Google', ja:'Googleでログイン', zh:'使用 Google 登录', th:'เข้าสู่ระบบด้วย Google', vi:'Đăng nhập bằng Google', es:'Iniciar sesión con Google', ru:'Войти через Google'},
    logoutBtn:{ko:'로그아웃', en:'Sign out', ja:'ログアウト', zh:'退出登录', th:'ออกจากระบบ', vi:'Đăng xuất', es:'Cerrar sesión', ru:'выход'},
    cardTitle:{ko:'Google로 로그인', en:'Sign in with Google', ja:'Googleでログイン', zh:'使用 Google 登录', th:'เข้าสู่ระบบด้วย Google', vi:'Đăng nhập bằng Google', es:'Iniciar sesión con Google', ru:'Войти через Google'},
    cardDesc:{ko:'친구 검색 · 내 ID(@handle) · 밀기·당기기를 BeeChat 서버와 이어요', en:'Connect friend search, my ID (@handle) and push·pull to the BeeChat server', ja:'友だち検索・マイID(@handle)・押し引きをBeeChatサーバーにつなぎます', zh:'把好友搜索、我的 ID(@handle)、推拉名片连接到 BeeChat 服务器', th:'เชื่อมการค้นหาเพื่อน · ID ของฉัน (@handle) · ดัน·ดึง เข้ากับเซิร์ฟเวอร์ BeeChat', vi:'Kết nối tìm bạn, ID của tôi (@handle), đẩy·kéo với máy chủ BeeChat', es:'Conecta la búsqueda de amigos, mi ID (@handle) y empujar·tirar con el servidor de BeeChat', ru:'Подключите поиск друзей, мой идентификатор (@handle) и push-pull к серверу BeeChat'},
    cardExpired:{ko:'로그인이 만료됐어요 · Google로 다시 로그인해 주세요', en:'Your session expired · sign in with Google again', ja:'ログインの有効期限が切れました · Googleで再度ログインしてください', zh:'登录已过期 · 请再次使用 Google 登录', th:'เซสชันหมดอายุแล้ว · กรุณาเข้าสู่ระบบด้วย Google อีกครั้ง', vi:'Phiên đăng nhập đã hết hạn · hãy đăng nhập lại bằng Google', es:'Tu sesión expiró · inicia sesión con Google otra vez', ru:'Срок действия вашей сессии истек · войдите в систему Google еще раз'},
    settingsRow:{ko:'Google 로그인', en:'Google sign-in', ja:'Google ログイン', zh:'Google 登录', th:'เข้าสู่ระบบ Google', vi:'Đăng nhập Google', es:'Inicio de sesión con Google', ru:'вход в Google'},
    settingsOn:{ko:'{e} 계정으로 서버에 연결됐어요', en:'Connected to the server with {e}', ja:'{e} のアカウントでサーバーに接続済み', zh:'已用 {e} 账号连接到服务器', th:'เชื่อมต่อเซิร์ฟเวอร์ด้วยบัญชี {e} แล้ว', vi:'Đã kết nối máy chủ bằng tài khoản {e}', es:'Conectado al servidor con {e}', ru:'Подключился к серверу с помощью {e}'},
    settingsOff:{ko:'로그인하면 친구 검색 · 내 ID · 밀기·당기기가 서버로 연결돼요', en:'Sign in to connect friend search, my ID and push·pull to the server', ja:'ログインすると友だち検索・マイID・押し引きがサーバーにつながります', zh:'登录后好友搜索、我的 ID、推拉名片会连接到服务器', th:'เข้าสู่ระบบเพื่อเชื่อมการค้นหาเพื่อน · ID ของฉัน · ดัน·ดึง กับเซิร์ฟเวอร์', vi:'Đăng nhập để kết nối tìm bạn · ID của tôi · đẩy·kéo với máy chủ', es:'Inicia sesión para conectar la búsqueda de amigos, mi ID y empujar·tirar al servidor', ru:'Войдите, чтобы подключить поиск друзей, мой идентификатор и push-pull к серверу.'},
    settingsExpired:{ko:'로그인이 만료됐어요 · 다시 로그인해 주세요', en:'Session expired · sign in again', ja:'ログインの有効期限が切れました · 再度ログインしてください', zh:'登录已过期 · 请重新登录', th:'เซสชันหมดอายุแล้ว · กรุณาเข้าสู่ระบบอีกครั้ง', vi:'Phiên đã hết hạn · hãy đăng nhập lại', es:'Sesión expirada · inicia sesión de nuevo', ru:'Срок сеанса истек · войдите снова'},
    loggingIn:{ko:'Google 로그인 창을 여는 중…', en:'Opening Google sign-in…', ja:'Google ログイン画面を開いています…', zh:'正在打开 Google 登录窗口…', th:'กำลังเปิดหน้าต่างเข้าสู่ระบบ Google…', vi:'Đang mở cửa sổ đăng nhập Google…', es:'Abriendo el inicio de sesión de Google…', ru:'Открытие входа в Google…'},
    verifying:{ko:'로그인 확인 중…', en:'Verifying sign-in…', ja:'ログインを確認しています…', zh:'正在验证登录…', th:'กำลังตรวจสอบการเข้าสู่ระบบ…', vi:'Đang xác minh đăng nhập…', es:'Verificando el inicio de sesión…', ru:'Проверка входа…'},
    loginDone:{ko:'로그인했어요 · 친구 검색과 내 ID가 서버에 연결됐어요', en:'Signed in · friend search and my ID are now on the server', ja:'ログインしました · 友だち検索とマイIDがサーバーにつながりました', zh:'已登录 · 好友搜索和我的 ID 已连接到服务器', th:'เข้าสู่ระบบแล้ว · การค้นหาเพื่อนและ ID ของฉันเชื่อมต่อเซิร์ฟเวอร์แล้ว', vi:'Đã đăng nhập · tìm bạn và ID của tôi đã kết nối máy chủ', es:'Has iniciado sesión · la búsqueda de amigos y mi ID ya están en el servidor', ru:'Выполнен вход · поиск друзей и мой идентификатор теперь на сервере'},
    loginFail:{ko:'로그인하지 못했어요', en:'Could not sign in', ja:'ログインできませんでした', zh:'登录失败', th:'เข้าสู่ระบบไม่สำเร็จ', vi:'Không thể đăng nhập', es:'No se pudo iniciar sesión', ru:'Не удалось войти в систему'},
    invalidToken:{ko:'로그인 확인에 실패했어요 · 다시 시도해 주세요', en:'Sign-in check failed · please try again', ja:'ログイン確認に失敗しました · もう一度お試しください', zh:'登录验证失败 · 请重试', th:'ตรวจสอบการเข้าสู่ระบบไม่ผ่าน · กรุณาลองอีกครั้ง', vi:'Xác minh đăng nhập thất bại · vui lòng thử lại', es:'Falló la verificación · inténtalo de nuevo', ru:'Не удалось проверить вход · повторите попытку.'},
    needLogin:{ko:'로그인이 필요해요 · 다시 로그인해 주세요', en:'Sign-in required · please sign in again', ja:'ログインが必要です · 再度ログインしてください', zh:'需要登录 · 请重新登录', th:'ต้องเข้าสู่ระบบ · กรุณาเข้าสู่ระบบอีกครั้ง', vi:'Cần đăng nhập · hãy đăng nhập lại', es:'Se requiere iniciar sesión · vuelve a iniciar sesión', ru:'Требуется вход · пожалуйста, войдите еще раз'},
    expired:{ko:'로그인이 만료됐어요 · 다시 로그인해 주세요', en:'Your session expired · please sign in again', ja:'ログインの有効期限が切れました · 再度ログインしてください', zh:'登录已过期 · 请重新登录', th:'เซสชันหมดอายุแล้ว · กรุณาเข้าสู่ระบบอีกครั้ง', vi:'Phiên đăng nhập đã hết hạn · hãy đăng nhập lại', es:'Tu sesión expiró · inicia sesión de nuevo', ru:'Срок вашей сессии истек · пожалуйста, войдите снова'},
    noConfig:{ko:'Google 로그인 설정이 아직 없어요 · google-services.json(Web client ID)을 확인해 주세요', en:'Google sign-in is not configured yet · check google-services.json (Web client ID)', ja:'Google ログインの設定がまだありません · google-services.json（Web client ID）を確認してください', zh:'还没有 Google 登录配置 · 请检查 google-services.json（Web client ID）', th:'ยังไม่ได้ตั้งค่าการเข้าสู่ระบบ Google · กรุณาตรวจสอบ google-services.json (Web client ID)', vi:'Chưa cấu hình đăng nhập Google · hãy kiểm tra google-services.json (Web client ID)', es:'Aún no está configurado el inicio de sesión con Google · revisa google-services.json (Web client ID)', ru:'Вход в Google еще не настроен · проверьте google-services.json (идентификатор веб-клиента)'},
    needApp:{ko:'앱에서만 Google 로그인을 할 수 있어요', en:'Google sign-in works in the app only', ja:'Google ログインはアプリでのみ利用できます', zh:'Google 登录只能在应用中使用', th:'เข้าสู่ระบบ Google ได้เฉพาะในแอปเท่านั้น', vi:'Đăng nhập Google chỉ dùng được trong ứng dụng', es:'El inicio de sesión con Google solo funciona en la app', ru:'Вход в Google работает только в приложении'},
    logoutDone:{ko:'로그아웃했어요', en:'Signed out', ja:'ログアウトしました', zh:'已退出登录', th:'ออกจากระบบแล้ว', vi:'Đã đăng xuất', es:'Sesión cerrada', ru:'Вышел из системы'},
    busy:{ko:'로그인 중이에요…', en:'Signing in…', ja:'ログイン中です…', zh:'正在登录…', th:'กำลังเข้าสู่ระบบ…', vi:'Đang đăng nhập…', es:'Iniciando sesión…', ru:'Вход в систему…'},
    connected:{ko:'서버 연결됨', en:'Server connected', ja:'サーバー接続済み', zh:'已连接服务器', th:'เชื่อมต่อเซิร์ฟเวอร์แล้ว', vi:'Đã kết nối máy chủ', es:'Conectado al servidor', ru:'Сервер подключен'}
  };
  function tr(k, vars){
    var s = L(T[k] || {}) || k;
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/\"/g,'&quot;'); }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function lsGet(k){ try{ return String(localStorage.getItem(k) || ''); }catch(e){ return ''; } }
  function lsSet(k, v){ try{ localStorage.setItem(k, String(v)); return true; }catch(e){ return false; } }
  function lsDel(k){ try{ localStorage.removeItem(k); }catch(e){} }
  function toast(msg){
    try{ if(window.JB_CH3_MESSENGER && typeof JB_CH3_MESSENGER.toast === 'function'){ JB_CH3_MESSENGER.toast(msg); return; } }catch(e0){}
    try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(msg); return; } }catch(e1){}
    try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(msg); return; } }catch(e2){}
    try{ if(typeof window.toast === 'function'){ window.toast(msg); return; } }catch(e3){}
  }
  function ch3Base(){
    try{
      var b = String(window.JB_CH3_API_BASE || '').replace(/\/+$/, '');
      if(!b) b = WORKER + '/ch3';
      return b;
    }catch(e){ return WORKER + '/ch3'; }
  }
  function hasNative(name){
    try{ var b = window.AndroidBridge; return !!(b && typeof b[name] === 'function'); }catch(e){ return false; }
  }

  /* ---------- 세션 ---------- */
  var BUSY = false, busyTimer = 0, LAST_401 = '';
  function sessionToken(){
    var t = '';
    try{ t = String(window.JB_CH3_SESSION || ''); }catch(e){}
    if(!t) t = lsGet(LS_SESSION) || lsGet(LS_OLD);
    return t;
  }
  function sessionAt(){ var n = Number(lsGet(LS_AT)); return (isFinite(n) && n > 0) ? n : 0; }
  function sessionEmail(){ return lsGet(LS_EMAIL); }
  function isExpired(){
    var t = lsGet(LS_SESSION) || lsGet(LS_OLD);
    if(!t) return false;
    var at = sessionAt();
    return !!(at > 0 && (Date.now() - at) > TTL_MS);
  }
  function isLoggedIn(){
    var t = sessionToken();
    if(!t) return false;
    if(isExpired()) return false;
    return true;
  }
  function wasExpired(){ return lsGet(LS_EXP) === 'expired' || lsGet(LS_EXP) === '401'; }
  function saveSession(tok, email, at){
    tok = String(tok || '').trim();
    if(!tok) return false;
    lsSet(LS_SESSION, tok);
    try{ window.JB_CH3_SESSION = tok; }catch(e){}
    lsSet(LS_AT, String(at || Date.now()));
    if(email) lsSet(LS_EMAIL, email);
    lsDel(LS_EXP);
    LAST_401 = '';
    return true;
  }
  function clearSession(reason){
    try{ window.JB_CH3_SESSION = ''; }catch(e){}
    lsDel(LS_SESSION);
    lsDel(LS_AT);
    if(reason === 'logout' || reason === 'expired' || reason === '401') lsDel(LS_EMAIL);
    try{ localStorage.removeItem(LS_OLD); }catch(e){}
    if(reason) lsSet(LS_EXP, reason);
    return true;
  }
  /* 앱을 열 때 — 세션 시각이 없으면(예전 v365 값) 지금으로 잡고 · 30일이 지났으면 만료 처리 */
  (function startup(){
    var t = lsGet(LS_SESSION) || lsGet(LS_OLD);
    if(!t) return;
    if(!lsGet(LS_SESSION)) lsSet(LS_SESSION, t);
    var at = sessionAt();
    if(!at){ lsSet(LS_AT, String(Date.now())); try{ if(!window.JB_CH3_SESSION) window.JB_CH3_SESSION = t; }catch(e){} return; }
    if((Date.now() - at) > TTL_MS){ clearSession('expired'); }
    else { try{ if(!window.JB_CH3_SESSION) window.JB_CH3_SESSION = t; }catch(e){} }
  })();

  /* ---------- client ID (하드코딩 금지) ---------- */
  function clientId(){
    var v = '';
    try{ v = String(window.JB_CH3_GOOGLE_CLIENT_ID || '').trim(); }catch(e){}
    if(v) return v;
    try{ if(hasNative('beechatGoogleClientId')){ v = String(AndroidBridge.beechatGoogleClientId() || '').trim(); if(v) return v; } }catch(e){}
    try{ v = String(localStorage.getItem('jb_ch3_google_client_id') || '').trim(); }catch(e){}
    if(v) return v;
    try{ if(window.jb342 && typeof jb342.googleClientId === 'function'){ v = String(jb342.googleClientId() || '').trim(); if(v) return v; } }catch(e){}
    return '';
  }

  /* ---------- 로그인 흐름 ---------- */
  function login(){
    if(BUSY) return false;
    if(isLoggedIn()) return true;
    var cid = clientId();
    if(!cid){ toast(tr('noConfig')); return false; }
    if(!hasNative('beechatGoogleSignIn')){ toast(tr('needApp')); return false; }
    BUSY = true;
    paintAfterRender();
    toast(tr('loggingIn'));
    try{
      if(window.jb342 && typeof jb342.googleSignIn === 'function') jb342.googleSignIn(cid);
      else AndroidBridge.beechatGoogleSignIn(cid);
    }catch(e){ BUSY = false; toast(tr('loginFail')); return false; }
    try{
      clearTimeout(busyTimer);
      busyTimer = setTimeout(function(){ if(BUSY){ BUSY = false; paintAfterRender(); } }, 45000);
    }catch(e2){}
    return true;
  }
  function handleAuthResult(res){
    if(!res || res.kind !== 'google') return false;
    BUSY = false;
    try{ clearTimeout(busyTimer); }catch(e){}
    if(!res.ok || !res.idToken){
      paintAfterRender();
      toast(tr('loginFail') + (res.error ? ' (' + res.error + ')' : ''));
      return false;
    }
    /* v367: 같은 결과가 jb342 'auth' 이벤트와 jb342OnAuthHook 두 길로 와도 한 번만 교환한다 (토큰·4초 중복 무시) */
    var tk = String(res.idToken), now = Date.now();
    if(EXCH.token === tk && (now - EXCH.at) < 4000) return false;
    EXCH.token = tk; EXCH.at = now;
    exchange(tk, res.email || '');
    return true;
  }
  var EXCH = { token: '', at: 0 };
  function exchange(idToken, email){
    toast(tr('verifying'));
    var url = ch3Base() + AUTH_PATH;
    if(typeof fetch !== 'function'){ toast(tr('loginFail')); return; }
    try{
      fetch(url, { method:'POST', headers:{ 'Content-Type':'application/json', 'Accept':'application/json' }, body: JSON.stringify({ idToken: String(idToken) }) })
        .then(function(r){ return r.text().then(function(tx){ var j = null; try{ j = tx ? JSON.parse(tx) : null; }catch(e){} return { ok:r.ok, status:r.status, j:j }; }); })
        .then(function(res){
          var j = res && res.j;
          if(res && res.ok && j && j.ok !== false && j.session){
            var em = (j.email || (j.user && j.user.email) || email || '');
            onLoggedIn(String(j.session), em);
            return;
          }
          var code = '';
          try{ code = String((j && (j.detail || j.error)) || ('http_' + (res && res.status))); }catch(e0){}
          EXCH.at = 0;   /* v367: 실패하면 같은 토큰으로 바로 다시 시도할 수 있게 */
          toast((code.indexOf('id_token_invalid') >= 0 ? tr('invalidToken') : tr('loginFail')) + (code ? ' · ' + code : ''));
          paintAfterRender();
        }, function(){ EXCH.at = 0; toast(tr('loginFail') + ' · network'); paintAfterRender(); });
    }catch(e){ toast(tr('loginFail')); paintAfterRender(); }
  }
  function onLoggedIn(sess, email){
    saveSession(sess, email);
    toast(tr('loginDone'));
    try{ if(window.jb342 && typeof jb342.registerPush === 'function') jb342.registerPush(sess); }catch(e){}
    reloadUi();
    paintAfterRender();
  }
  function logout(){
    clearSession('logout');
    try{ if(window.jb342 && typeof jb342.signOut === 'function') jb342.signOut(); }catch(e){}
    toast(tr('logoutDone'));
    reloadUi();
    paintAfterRender();
    return true;
  }
  function reloadUi(){
    try{ if(window.JB_CH3_MESSENGER && typeof JB_CH3_MESSENGER.reload === 'function'){ JB_CH3_MESSENGER.reload(); return; } }catch(e){}
    try{ if(window.JB_CH3_MESSENGER && typeof JB_CH3_MESSENGER.render === 'function') JB_CH3_MESSENGER.render(); }catch(e){}
  }

  /* ---------- 401 감시 — fetch 를 감싸 /ch3/* 가 401 이면 세션 만료 처리 ---------- */
  function onUnauthorized(){
    var tok = sessionToken();
    if(!tok) return false;
    if(LAST_401 && LAST_401 === tok) return false;
    LAST_401 = tok;
    clearSession('401');
    toast(tr('expired'));
    try{ if(window.JB_CH3_MESSENGER && typeof JB_CH3_MESSENGER.render === 'function') JB_CH3_MESSENGER.render(); }catch(e){}
    paintAfterRender();
    return true;
  }
  function installFetchHook(){
    try{
      if(typeof window.fetch !== 'function') return false;
      if(window.fetch.__v367auth) return true;
      var orig = window.fetch;
      var wrapped = function(input, init){
        var url = '';
        try{ url = (typeof input === 'string') ? input : ((input && input.url) || ''); }catch(e){}
        var p = orig.apply(this, arguments);
        try{
          var base = ch3Base();
          if(url.indexOf(base + '/') === 0 && url.indexOf(AUTH_PATH) < 0){
            p.then(function(r){ try{ if(r && r.status === 401) onUnauthorized(); }catch(e0){} }, function(){});
          }
        }catch(e1){}
        return p;
      };
      wrapped.__v367auth = true;
      window.fetch = wrapped;
      return true;
    }catch(e){ return false; }
  }

  /* ---------- 화면 — 친구 탭 카드 · 설정 시트 행 (ch3-messenger render 뒤에 붙인다) ---------- */
  function ensureCss(){
    try{
      if(el('v367AuthCss')) return;
      var st = document.createElement('style'); st.id = 'v367AuthCss';
      st.textContent =
        '.v367authcard{margin:0 0 10px;padding:12px 13px;border-radius:16px;border:1.5px solid #E3CF92;background:linear-gradient(160deg,#FFF8D9 0%,#FFEEB0 100%);color:#2B2110;display:flex;flex-direction:column;gap:8px}' +
        'html[data-theme=\"dark\"] .v367authcard{background:#2A2212;border-color:#92610C;color:#FDE68A}' +
        '.v367authcard.v367exp{border-color:#D97706;background:#FFF1D6}' +
        'html[data-theme=\"dark\"] .v367authcard.v367exp{background:#3A2A12}' +
        '.v367authcard b{font-size:13.5px;font-weight:900;line-height:1.25}' +
        '.v367authcard small{font-size:11px;font-weight:700;line-height:1.4;opacity:.82;word-break:keep-all}' +
        '.v367authbtn{align-self:flex-start;min-height:38px;padding:8px 14px;border-radius:12px;border:1.5px solid #2B2110;background:#FFD43B;color:#2B2110;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        'html[data-theme=\"dark\"] .v367authbtn{border-color:#FFD43B}' +
        '.v367authbtn:disabled{opacity:.6}' +
        '.v367authbtn.ghost{background:transparent;color:inherit}' +
        '.v367authbtn.done{background:#22C55E;border-color:#15803D;color:#fff}' +
        '#v367AuthRow .v367authst{font-size:11px;font-weight:800;opacity:.8}' +
        '.v367authrow-in{display:flex;align-items:center;gap:8px;flex:1;min-width:0}' +
        '.v367authrow-tx{flex:1;min-width:0}' +
        '.v367authrow-tx b{display:block;font-size:12.5px;font-weight:900}' +
        '.v367authrow-tx small{display:block;font-size:10.5px;font-weight:700;opacity:.8;line-height:1.35;word-break:break-all}' +
        '.v367authrowbtn{flex:none;min-height:34px;padding:6px 11px;border-radius:11px;border:1.5px solid #2B2110;background:#FFD43B;color:#2B2110;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '.v367authrowbtn.ghost{background:transparent;color:inherit;border-color:currentColor;opacity:.75}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }
  function cardHtml(){
    var exp = wasExpired() && !isLoggedIn();
    var busy = BUSY;
    return '<b>' + esc(tr('cardTitle')) + '</b>' +
      '<small>' + esc(exp ? tr('cardExpired') : tr('cardDesc')) + '</small>' +
      '<button type=\"button\" class=\"v367authbtn\" data-v367-auth=\"login\"' + (busy ? ' disabled' : '') + '>' + esc(busy ? tr('busy') : tr('loginBtn')) + '</button>';
  }
  function settingsRowHtml(){
    var on = isLoggedIn();
    var exp = wasExpired() && !on;
    var em = sessionEmail();
    var desc = on ? tr('settingsOn', { e: em || 'Google' }) : (exp ? tr('settingsExpired') : tr('settingsOff'));
    return '<div class=\"v367authrow-in\"><div class=\"v367authrow-tx\"><b>' + esc(tr('settingsRow')) + '</b><small>' + esc(desc) + '</small></div>' +
      (on ? '<button type=\"button\" class=\"v367authrowbtn ghost\" data-v367-auth=\"logout\">' + esc(tr('logoutBtn')) + '</button>'
          : '<button type=\"button\" class=\"v367authrowbtn\" data-v367-auth=\"login\"' + (BUSY ? ' disabled' : '') + '>' + esc(BUSY ? tr('busy') : tr('loginBtn')) + '</button>') +
      '</div>';
  }
  function wire(root){
    try{
      if(!root || root.__v367wired) return;
      root.__v367wired = true;
      root.addEventListener('click', function(ev){
        var t = ev && ev.target;
        var b = (t && t.closest) ? t.closest('[data-v367-auth]') : null;
        if(!b) return;
        try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){}
        var act = b.getAttribute('data-v367-auth');
        if(act === 'login') login();
        else if(act === 'logout') logout();
      });
    }catch(e){}
  }
  function paintAfterRender(){
    try{
      var card = el('v367AuthCard');
      if(card) card.innerHTML = cardHtml();
      var row = el('v367AuthRow');
      if(row) row.innerHTML = settingsRowHtml();
    }catch(e){}
  }
  function afterRender(){
    try{
      ensureCss();
      var st = null;
      try{ st = (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.getState) ? JB_CH3_MESSENGER.getState() : null; }catch(e0){}
      var main = el('ch3Main');
      /* ① 친구 탭 맨 위 로그인 카드 — 로그인 전(또는 만료)일 때만 */
      var oldCard = el('v367AuthCard');
      if(oldCard && oldCard.parentNode) oldCard.parentNode.removeChild(oldCard);
      if(main && st && st.view === 'tabs' && st.tab === 'friends' && !isLoggedIn()){
        var card = document.createElement('div'); card.id = 'v367AuthCard';
        card.className = 'v367authcard' + ((wasExpired()) ? ' v367exp' : '');
        card.innerHTML = cardHtml();
        wire(card);
        if(main.firstChild) main.insertBefore(card, main.firstChild); else main.appendChild(card);
      }
      /* ② 설정 시트 — 「Google 로그인」 행 (닫기 버튼 앞) */
      var oldRow = el('v367AuthRow');
      if(oldRow && oldRow.parentNode) oldRow.parentNode.removeChild(oldRow);
      var sheet = null;
      try{ sheet = document.querySelector('#ch3App .ch3-sheet'); }catch(e1){}
      if(sheet && st && st.sheet && st.sheet.type === 'settings'){
        var row = document.createElement('div'); row.className = 'ch3-setrow'; row.id = 'v367AuthRow';
        row.innerHTML = settingsRowHtml();
        wire(row);
        var closeBtn = null;
        try{
          var btns = sheet.querySelectorAll('.ch3-sheetbtn');
          for(var i = 0; i < btns.length; i++){
            if(btns[i].classList.contains('ghost') && String(btns[i].getAttribute('data-act') || '') === 'sheetClose'){ closeBtn = btns[i]; break; }
          }
        }catch(e2){}
        if(closeBtn && closeBtn.parentNode) closeBtn.parentNode.insertBefore(row, closeBtn); else sheet.appendChild(row);
      }
    }catch(e){}
  }

  /* ---------- 연결: jb342 인증 결과 · afterRender · fetch 훅 ---------- */
  function hookAuth(){
    try{
      if(window.jb342 && typeof jb342.on === 'function' && !window.__v367AuthHooked){
        window.__v367AuthHooked = true;
        jb342.on('auth', function(res){ try{ handleAuthResult(res); }catch(e){} });
      }
    }catch(e){}
    try{
      var prev = window.jb342OnAuthHook;
      if(typeof prev !== 'function' || !prev.__v367wrap){
        var w = function(res){
          try{ if(typeof prev === 'function') prev(res); }catch(e0){}
          try{ handleAuthResult(res); }catch(e1){}
        };
        w.__v367wrap = true;
        window.jb342OnAuthHook = w;
      }
    }catch(e2){}
  }
  function init(){
    try{ ensureCss(); }catch(e0){}
    try{ hookAuth(); }catch(e1){}
    try{ installFetchHook(); }catch(e2){}
    try{ afterRender(); }catch(e3){}
  }
  window.jb367Auth = {
    version: VERSION, T: T, tr: tr,
    LS: { SESSION: LS_SESSION, AT: LS_AT, EMAIL: LS_EMAIL, EXP: LS_EXP }, TTL_MS: TTL_MS, AUTH_PATH: AUTH_PATH,
    clientId: clientId, ch3Base: ch3Base,
    session: sessionToken, sessionAt: sessionAt, sessionEmail: sessionEmail,
    isLoggedIn: isLoggedIn, isExpired: isExpired, wasExpired: wasExpired,
    login: login, logout: logout, exchange: exchange, handleAuthResult: handleAuthResult, onLoggedIn: onLoggedIn,
    saveSession: saveSession, clearSession: clearSession, onUnauthorized: onUnauthorized, installFetchHook: installFetchHook,
    afterRender: afterRender, paint: paintAfterRender, cardHtml: cardHtml, settingsRowHtml: settingsRowHtml
  };
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
