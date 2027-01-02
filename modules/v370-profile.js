/* =====================================================================
   v370 🪪 프로필 사진 어댑터 + 📍 주변 친구 찾기 (/ch3/nearby/*)
   ---------------------------------------------------------------------
   워커 v371 배포 스펙 (Deployment d38fa6dc-f4d3-48a0-9316-294f9fdec06c · version 67)
   features: { permanentAvatars: true, nearby: true, communityOptionalAuth: true }
   공통 JSON · Authorization: Bearer sess_…

   A. 영구 프로필 사진 (R2 ch3/avatars/ 영구 · ch3/files/ 만 14일 삭제)
      · 업로드 POST /ch3/profile/avatar Bearer 필수 · body { data:"data:image/…;base64,…" }
             (또는 { data:"<맨 base64>", mime:"image/jpeg" }) · ≤5MB · 시간당 20회 · jpg/jpeg/png/webp/gif
             → 응답의 prof.avatar = { type:'photo', fileId:'av_…', permanent:true } · 이전 본인 아바타 자동 삭제
      · 조회 GET /ch3/avatars/<avId> 무인증 공개 → { ok, file, data:"<base64>" }  → 아바타 <img src> 에 이 주소 사용
      · 삭제 DELETE /ch3/avatars/<avId> Bearer(본인만)
      · POST /ch3/profile { photoFileId:"av_…" } 도 지원 (ch3-messenger saveProfile 이 함께 보낸다)
      · modules/ch3-messenger.js 프로필 편집 창이 window.jb370Avatar.upload() 를 먼저 부른다.

   B. 주변 친구 찾기 /ch3/nearby/*
      · 체크인 POST /ch3/nearby/checkin Bearer { lat, lng } → ~1km 격자 셀 · TTL 600초 (정확 좌표 저장·노출 없음)
      · 조회   GET  /ch3/nearby (?lat=&lng=&limit=) Bearer · 10분 내 체크인 없으면 400 checkin_required
              → items: [{ userId, nickname, handle, country, avatar, sameArea:true, cellDistance:'same'|'near', at }]
      · 숨기기 DELETE /ch3/nearby/checkin Bearer
      · 친구 검색 탭 「주변 친구 찾기」 자리(#v363SecNear)에 붙는다 — 사용자가 탭(동의) 했을 때만
        위치 권한 → 체크인 → 목록 표시 · 끄기/숨기기 버튼 · 정확 거리 대신 「같은 동네 / 가까운 동네」 · 7개 국어
   · index.html 무증가 — v347-gems.js 의 v370-loader 가 불러온다.
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb370Profile) return;
  var VERSION = 373;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];

  function normLang(v) {
    var l = String(v || '').toLowerCase().split(/[-_]/)[0];
    if (l === 'kr') l = 'ko';
    return LANGS.indexOf(l) >= 0 ? l : '';
  }
  function lang() {
    try { var a = normLang(window.JB_LANG); if (a) return a; } catch (e0) { }
    try { var d = document.documentElement && document.documentElement.lang; var b = normLang(d); if (b) return b; } catch (e1) { }
    try { var s = normLang(localStorage.getItem('ui_lang_v1') || localStorage.getItem('jb_lang')); if (s) return s; } catch (e2) { }
    return 'ko';
  }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function esc(v) { return String(v == null ? '' : v).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function ch3Base() {
    try { var b = String(window.JB_CH3_API_BASE || '').replace(/\/+$/, ''); if (b) return b; } catch (e0) { }
    return 'https://june-bee-ai.junseongwon544.workers.dev/ch3';
  }
  function session() {
    try { var t = String(window.JB_CH3_SESSION || ''); if (t) return t; } catch (e0) { }
    try { return String(localStorage.getItem('jb_ch3_session') || localStorage.getItem('jb_ch3_session_v1') || ''); } catch (e1) { return ''; }
  }
  function appToken() {
    try { if (typeof window.jb283AppToken === 'function') return String(window.jb283AppToken() || ''); } catch (e0) { }
    try { return String(window.JB_APP_TOKEN || ''); } catch (e1) { return ''; }
  }
  function headers(auth) {
    var h = { 'Content-Type': 'application/json', 'Accept': 'application/json' };
    if (auth) { var tk = session(); if (tk) h['Authorization'] = 'Bearer ' + tk; }
    var at = appToken(); if (at) h['X-JB-App-Token'] = at;
    return h;
  }
  function apiFetch(path, opts) {
    opts = opts || {};
    var url = ch3Base() + path;
    var init = { method: opts.method || 'GET', headers: headers(opts.auth !== false) };
    if (opts.body !== undefined) init.body = JSON.stringify(opts.body);
    /* v387 58-5: 서버 미용답 시 무한 대기 금지 — 9초 타임아웃 */
    var guard = null;
    var work = fetch(url, init).then(function (r) {
      return r.text().then(function (tx) { var j = null; try { j = tx ? JSON.parse(tx) : null; } catch (e) { j = null; } return { ok: r.ok, status: r.status, j: j }; });
    }).catch(function () { return { ok: false, status: 0, j: null, net: true }; });
    var to = new Promise(function (res) { guard = setTimeout(function () { res({ ok: false, status: 0, j: null, net: true, timeout: true }); }, 9000); });
    return Promise.race([work, to]).then(function (r) { try { clearTimeout(guard); } catch (e0) { } return r; }, function () { try { clearTimeout(guard); } catch (e1) { } return { ok: false, status: 0, j: null, net: true }; });
  }

  /* =====================================================================
     A. 프로필 사진 어댑터 — 영구 아바타 (POST /ch3/profile/avatar)
     ===================================================================== */
  var AVATAR_PATH = '/profile/avatar';        /* v371 스펙: POST /ch3/profile/avatar (별칭 /ch3/avatars) */
  var AVATAR_FETCH_PATH = '/avatars/';        /* 조회: GET /ch3/avatars/<avId> 무인증 공개 */
  function usePersistent() { return !!session() && !!AVATAR_PATH; }
  function avatarFileIds(j) {
    var out = [];
    function push(v) { if (v && typeof v === 'string' && out.indexOf(v) < 0) out.push(v); }
    if (!j || typeof j !== 'object') return out;
    if (j.avatar && j.avatar.fileId) push(String(j.avatar.fileId));
    if (j.profile && j.profile.avatar && j.profile.avatar.fileId) push(String(j.profile.avatar.fileId));
    if (j.prof && j.prof.avatar && j.prof.avatar.fileId) push(String(j.prof.avatar.fileId));
    push(j.photoFileId); push(j.fileId); push(j.avatarId);
    if (j.file && j.file.id) push(String(j.file.id));
    return out;
  }
  /* profileedit → 사진 고르기 → 256px JPEG data URL → POST /ch3/profile/avatar { data: dataUrl } */
  function upload(dataUrl, meta) {
    if (!usePersistent()) return null;       /* 로그인 전(목 모드) — ch3-messenger 가 기존 목/파일 업로드로 */
    try {
      var d = String(dataUrl || '');
      if (!/^data:image\//.test(d)) return null;
      var body = { data: d, mime: (meta && meta.mime) || 'image/jpeg' };
      return apiFetch(AVATAR_PATH, { method: 'POST', body: body }).then(function (res) {
        var j = res && res.j;
        if (res && res.ok && j && j.ok !== false) {
          var ids = avatarFileIds(j);
          var fid = ids[0] || '';
          var av = (j.avatar && j.avatar.fileId) ? j.avatar : ((j.profile && j.profile.avatar && j.profile.avatar.fileId) ? j.profile.avatar : null);
          if (!fid) return { ok: false, status: res.status, error: 'no_avatar_id' };
          return { ok: true, fileId: fid, photoFileId: fid, permanent: true, avatar: av || { type: 'photo', fileId: fid, permanent: true }, status: res.status };
        }
        var er = (j && j.error) || ('http_' + res.status);
        try { if (er === 'unauthorized' || res.status === 401) { /* 세션 만료 — ch3-messenger handleAvatarPicked 이 uploadFail 토스트 */ } } catch (eE) { }
        return { ok: false, status: res.status, error: er, payload: j };
      });
    } catch (e) { return null; }
  }
  /* 영구 아바타(av_…)는 공개 주소 GET /ch3/avatars/<avId> 를 <img src> 에 바로 쓴다 */
  /* v374: 워커 v376 — GET /ch3/avatars/:id · /ch3/files/av_… 는 기본(또는 ?raw=1)만 실제 이미지 바이너리를 준다.
     기존 폰 WebView 에 옛 JSON 응답이 24시간 캐시돼 깨진 이미지가 남지 않도록 항상 ?raw=1 을 붙인다. */
  function rawBust(u) {
    var s = String(u || '');
    if (!s) return '';
    try {
      if (/[?&]raw=/.test(s)) return s;
      if (/\/ch3\/(?:avatars|files)\/[^?#]+/i.test(s)) return s + (s.indexOf('?') >= 0 ? '&raw=1' : '?raw=1');
    } catch (eRb) { }
    return s;
  }
  function srcOf(av) {
    if (!av) return '';
    var fid = String(av.fileId || av.avatarId || '');
    if (fid && /^av_/i.test(fid)) return ch3Base() + AVATAR_FETCH_PATH + encodeURIComponent(fid) + '?raw=1';
    if (av.url && /^https?:\/\//i.test(String(av.url))) return rawBust(String(av.url));
    if (av.src && /^https?:\/\//i.test(String(av.src))) return rawBust(String(av.src));
    return '';
  }
  /* DELETE /ch3/avatars/<avId> Bearer (본인만) */
  function remove(fileId) {
    var fid = String(fileId || '');
    if (!fid || !session()) return Promise.resolve({ ok: false });
    return apiFetch(AVATAR_FETCH_PATH + encodeURIComponent(fid), { method: 'DELETE' }).then(function (res) {
      return { ok: !!(res && res.ok && res.j && res.j.ok !== false), status: res ? res.status : 0 };
    });
  }

  /* =====================================================================
     B. 주변 친구 찾기 — 친구 검색 탭 「주변 친구 찾기」 섹션(#v363SecNear)
     ===================================================================== */
  var NT = {
    nearIntro: { ko: '내 위치로 주변의 BeeChat 친구를 찾아봐요 · 같은 동네끼리만 보여요 · 위치는 약 1km 칸으로만 저장돼요', en: 'Find BeeChat friends around you · only same-area friends are shown · your location is stored only as a ~1 km cell', ja: '現在地で近くの BeeChat の友だちを探します · 同じエリアの人だけ表示 · 位置は約1kmのマスとしてだけ保存されます', zh: '用我的位置查找附近的 BeeChat 好友 · 只显示同一区域的伙伴 · 位置只以约1公里方格保存', th: 'ค้นหาเพื่อน BeeChat รอบตัวจากตำแหน่งของคุณ · แสดงเฉพาะคนในย่านเดียวกัน · ตำแหน่งถูกเก็บเป็นช่องประมาณ 1 กม. เท่านั้น', vi: 'Tìm bạn BeeChat quanh bạn bằng vị trí · chỉ hiện người cùng khu vực · vị trí chỉ được lưu theo ô khoảng 1 km', es: 'Encuentra amigos de BeeChat cerca de ti · solo se muestran de tu misma zona · la ubicación se guarda solo como una celda de ~1 km', ru:'Найдите друзей BeeChat вокруг вас · показаны только друзья из того же региона · ваше местоположение сохраняется только в виде ячейки размером ~ 1 км' },
    nearBtn: { ko: '📍 주변 친구 찾기', en: '📍 Find friends nearby', ja: '📍 近くの友だちを探す', zh: '📍 查找附近的好友', th: '📍 ค้นหาเพื่อนใกล้เคียง', vi: '📍 Tìm bạn bè gần đây', es: '📍 Buscar amigos cercanos', ru:'📍 Найдите друзей поблизости' },
    nearAgain: { ko: '🔄 다시 찾기', en: '🔄 Search again', ja: '🔄 もう一度探す', zh: '🔄 重新查找', th: '🔄 ค้นหาอีกครั้ง', vi: '🔄 Tìm lại', es: '🔄 Buscar de nuevo', ru:'🔄 Искать еще раз' },
    nearBusy: { ko: '위치를 확인하는 중…', en: 'Checking your location…', ja: '位置を確認しています…', zh: '正在确认位置…', th: 'กำลังตรวจสอบตำแหน่ง…', vi: 'Đang kiểm tra vị trí…', es: 'Comprobando tu ubicación…', ru:'Проверка вашего местоположения…' },
    near10min: { ko: '상대도 최근 10분 내 체크인해야 떠요', en: 'The other person also needs to check in within the last 10 minutes to appear', ja: '相手も最近10分以内にチェックインしないと表示されません', zh: '对方也需要在最近10分钟内签到才会显示', th: 'อีกฝ่ายต้องเช็กอินภายใน 10 นาทีล่าสุดจึงจะแสดง', vi: 'Người kia cũng cần check-in trong 10 phút gần đây mới hiện ra', es: 'La otra persona también debe hacer check-in en los últimos 10 minutos para aparecer', ru:'Чтобы появиться, другому человеку также необходимо зарегистрироваться в течение последних 10 минут.' },
    nearEmpty: { ko: '근처에 찾은 친구가 없어요 · 조금 있다 다시 찾아보세요', en: 'No friends found nearby · try again in a little while', ja: '近くに友だちが見つかりません · しばらくしてからもう一度', zh: '附近没有找到好友 · 请稍后再试', th: 'ไม่พบเพื่อนใกล้เคียง · ลองใหม่อีกครั้งภายหลัง', vi: 'Không tìm thấy bạn nào gần đây · hãy thử lại sau', es: 'No se encontraron amigos cerca · inténtalo de nuevo en un rato', ru:'Друзей поблизости не найдено · повторите попытку через некоторое время' },
    nearSame: { ko: '같은 동네', en: 'Same area', ja: '同じエリア', zh: '同一区域', th: 'ย่านเดียวกัน', vi: 'Cùng khu', es: 'Misma zona', ru:'Тот же район' },
    nearNear: { ko: '가까운 동네', en: 'Nearby area', ja: '近くのエリア', zh: '附近区域', th: 'ย่านใกล้เคียง', vi: 'Khu gần đó', es: 'Zona cercana', ru:'Район поблизости' },
    nearOff: { ko: '숨기기 (체크인 끄기)', en: 'Hide (turn off check-in)', ja: '隠す（チェックインを切る）', zh: '隐藏（关闭签到）', th: 'ซ่อน (ปิดเช็กอิน)', vi: 'Ẩn (tắt check-in)', es: 'Ocultar (apagar check-in)', ru:'Скрыть (отключить регистрацию)' },
    nearHidden: { ko: '주변 친구 찾기를 껐어요', en: 'Nearby friends turned off', ja: '近くの友だち探しをオフにしました', zh: '已关闭附近好友查找', th: 'ปิดการค้นหาเพื่อนใกล้เคียงแล้ว', vi: 'Đã tắt tìm bạn gần đây', es: 'Búsqueda de amigos cercanos desactivada', ru:'Друзья рядом отключены' },
    nearNeedLogin: { ko: 'BeeChat 로그인 후에 주변 친구를 찾을 수 있어요', en: 'Sign in to BeeChat to find friends nearby', ja: 'BeeChat にログインすると近くの友だちを探せます', zh: '登录 BeeChat 后可以查找附近的好友', th: 'เข้าสู่ระบบ BeeChat แล้วจึงค้นหาเพื่อนใกล้เคียงได้', vi: 'Hãy đăng nhập BeeChat để tìm bạn gần đây', es: 'Inicia sesión en BeeChat para buscar amigos cercanos', ru:'Войдите в BeeChat, чтобы найти друзей поблизости.' },
    nearNeedLoc: { ko: '위치 권한을 허용해 주세요', en: 'Please allow location permission', ja: '位置情報の権限を許可してください', zh: '请允许位置权限', th: 'โปรดอนุญาตสิทธิ์ตำแหน่งที่ตั้ง', vi: 'Hãy cho phép quyền vị trí', es: 'Permite el permiso de ubicación', ru:'Разрешите разрешение на определение местоположения' },
    nearFail: { ko: '주변 친구를 찾지 못했어요 · 잠시 후 다시 시도해 주세요', en: 'Could not find friends nearby · please try again shortly', ja: '近くの友だちを探せませんでした · しばらくしてから再試行してください', zh: '没能找到附近的好友 · 请稍后再试', th: 'ค้นหาเพื่อนใกล้เคียงไม่สำเร็จ · โปรดลองใหม่ภายหลัง', vi: 'Không tìm được bạn gần đây · hãy thử lại sau', es: 'No se pudieron encontrar amigos cercanos · inténtalo de nuevo en un momento', ru:'Не удалось найти друзей поблизости · повторите попытку позже.' },
    nearLoginExpired: { ko: '로그인이 만료됐어요 · 다시 로그인해 주세요', en: 'Session expired · please sign in again', ja: 'ログインの有効期限が切れました · 再度ログインしてください', zh: '登录已过期 · 请重新登录', th: 'เซสชันหมดอายุแล้ว · กรุณาเข้าสู่ระบบอีกครั้ง', vi: 'Phiên đã hết hạn · hãy đăng nhập lại', es: 'La sesión expiró · inicia sesión de nuevo', ru:'Сессия истекла · пожалуйста, войдите снова' },
    nearAdd: { ko: '친구 신청', en: 'Add friend', ja: '友だち申請', zh: '加好友', th: 'เพิ่มเพื่อน', vi: 'Kết bạn', es: 'Añadir amigo', ru:'Добавить друга' },
    nearRequested: { ko: '신청함', en: 'Requested', ja: '申請済み', zh: '已申请', th: 'ส่งคำขอแล้ว', vi: 'Đã gửi', es: 'Solicitado', ru:'Запрошено' },
    nearFriends: { ko: '친구', en: 'Friend', ja: '友だち', zh: '好友', th: 'เพื่อน', vi: 'Bạn bè', es: 'Amigo', ru:'Друг' },
    /* v389 66-14: 주변 친구 찾기 — 단계·에러 안내·재시도 버튼 */
    nearChecking: { ko: '위치 확인 → 10분 체크인 요청 → 약 1km 안의 친구 검색 중…', en: 'Checking location → checking in (10 min) → searching within ~1 km…', ja: '位置確認 → 10分チェックイン → 約1km以内の友だちを検索中…', zh: '确认位置 → 10分钟签到 → 查找约1公里内的好友…', th: 'ตรวจตำแหน่ง → เช็กอิน 10 นาที → ค้นหาเพื่อนในระยะ ~1 กม.…', vi: 'Kiểm tra vị trí → check-in 10 phút → tìm bạn trong ~1 km…', es: 'Comprobando ubicación → check-in (10 min) → buscando a ~1 km…', ru:'Проверка местоположения → регистрация (10 мин) → поиск в радиусе ~1 км…' },
    nearRetry: { ko: '↻ 다시 찾기', en: '↻ Try again', ja: '↻ もう一度探す', zh: '↻ 再试一次', th: '↻ ลองอีกครั้ง', vi: '↻ Thử lại', es: '↻ Reintentar', ru:'↻ Попробуйте еще раз' },
    nearChecked: { ko: '체크인 완료 · 최근 10분 내 체크인한 친구만 보여요 (약 1km · 같은 동네)', en: 'Checked in · only friends who checked in within 10 minutes appear (~1 km, same area)', ja: 'チェックイン完了 · 最近10分以内にチェックインした友だちだけ表示されます（約1km・同じエリア）', zh: '签到完成 · 只显示最近10分钟内签到的好友（约1公里 · 同一区域）', th: 'เช็กอินแล้ว · แสดงเฉพาะเพื่อนที่เช็กอินภายใน 10 นาทีล่าสุด (~1 กม. · ย่านเดียวกัน)', vi: 'Đã check-in · chỉ hiện bạn đã check-in trong 10 phút gần đây (~1 km · cùng khu)', es: 'Check-in hecho · solo aparecen amigos con check-in en los últimos 10 minutos (~1 km · misma zona)', ru:'Зарегистрировался · отображаются только те друзья, которые зарегистрировались в течение 10 минут (~1 км, тот же район)' },
    nearRate: { ko: '요청이 너무 많아요 · 잠시 후 다시 시도해 주세요', en: 'Too many requests · please try again shortly', ja: 'リクエストが多すぎます · しばらくしてから再度お試しください', zh: '请求过多 · 请稍后再试', th: 'คำขอมากเกินไป · โปรดลองใหม่อีกครั้งภายหลัง', vi: 'Quá nhiều yêu cầu · hãy thử lại sau', es: 'Demasiadas solicitudes · inténtalo de nuevo en un momento', ru:'Слишком много запросов · повторите попытку позже.' },
    nearBadLoc: { ko: '위치 정보를 읽지 못했어요 · 위치 권한을 확인해 주세요', en: 'Could not read your location · please check location permission', ja: '位置情報を取得できません · 位置情報の権限を確認してください', zh: '无法读取位置信息 · 请检查位置权限', th: 'อ่านตำแหน่งไม่สำเร็จ · โปรดตรวจสอบสิทธิ์ตำแหน่ง', vi: 'Không đọc được vị trí · hãy kiểm tra quyền vị trí', es: 'No se pudo leer la ubicación · revisa el permiso de ubicación', ru:'Не удалось прочитать ваше местоположение · проверьте разрешение на определение местоположения.' }
  };
  function nt(k) { var row = NT[k]; return row ? String(row[lang()] || row.en || row.ko || k) : k; }
  function nearToast(msg) {
    try { if (window.v215Toast) { window.v215Toast(msg); return; } } catch (e0) { }
    try { var mm = window.JB_CH3_MESSENGER; if (mm && mm.toast) { mm.toast(msg); return; } } catch (e1) { }
  }
  var N = { busy: false, on: false, items: [], note: '', ready: false, sent: {} };

  function flagOf(cc) {
    var c = String(cc || '').trim().toUpperCase();
    if (!/^[A-Z]{2}$/.test(c)) return '🌏';
    try { return String.fromCodePoint(0x1F1E6 + c.charCodeAt(0) - 65, 0x1F1E6 + c.charCodeAt(1) - 65); } catch (e) { return '🌏'; }
  }
  function nearAvatarHtml(av) {
    if (av && av.type === 'photo' && av.fileId) {
      return '<span class="v370nav"><img src="' + esc(srcOf(av)) + '" alt="" loading="lazy"></span>';
    }
    var ch = (av && av.character) || 'baseball';
    if (!/^[a-z]+$/i.test(ch)) ch = 'baseball';
    return '<span class="v370nav"><img src="modules/ch3-avatars/avatar-' + esc(ch.toLowerCase()) + '.webp" alt="" loading="lazy"></span>';
  }
  function paintNear() {
    try {
      var box = el('v370NearList'), note = el('v370NearNote'), btn = el('v370NearBtn'), off = el('v370NearOff');
      if (!box) return;
      if (note) note.textContent = N.note || '';
      if (btn) { btn.disabled = !!N.busy; btn.textContent = N.on ? nt('nearAgain') : nt('nearBtn'); }
      if (off) off.hidden = !N.on;
      if (N.busy) { box.innerHTML = '<div class="v363-idempty">' + esc(nt('nearBusy')) + '</div><div class="v363-idempty" id="v389NearStep">' + esc(nt('nearChecking')) + '</div>'; return; }
      if (!N.on) {
        /* v389 66-14: 실패·꺼짐 상태에서도 10분/1km 안내 + 재시도 버튼 */
        box.innerHTML = N.note ? ('<div class="v363-idempty">' + esc(nt('near10min')) + '</div><button type="button" class="v370nearbtn" id="v389NearRetry" data-v370-nearretry="1">' + esc(nt('nearRetry')) + '</button>') : '';
        return;
      }
      if (!N.items.length) { box.innerHTML = '<div class="v363-idempty">' + esc(nt('nearEmpty')) + '</div><div class="v363-idempty" id="v372Near10">' + esc(nt('near10min')) + '</div><div class="v363-idempty">' + esc(nt('nearChecked')) + '</div><button type="button" class="v370nearbtn" id="v389NearRetry" data-v370-nearretry="1">' + esc(nt('nearRetry')) + '</button>'; return; }
      var h = '';
      for (var i = 0; i < N.items.length; i++) {
        var p = N.items[i] || {};
        var dist = (p.cellDistance === 'same') ? nt('nearSame') : nt('nearNear');
        var handle = p.handle ? '@' + String(p.handle) : '';
        var uid = String(p.userId || '');
        h += '<div class="v363-idcard v370nearcard" data-v370-near="' + esc(uid) + '">' + nearAvatarHtml(p.avatar) +
          '<span class="v363-idmid"><b class="v363-idnick">' + esc(p.nickname || '') + '</b>' +
          '<span class="v363-idsub"><span>' + flagOf(p.country) + '</span>' + (p.country ? '<span>' + esc(String(p.country).toUpperCase()) + '</span>' : '') +
          (handle ? '<span class="v363-idhandle">' + esc(handle) + '</span>' : '') + '<span class="v370nodist">' + esc(dist) + '</span></span></span>' +
          '<button type="button" class="v363-idadd" data-v370-nearadd="' + esc(uid) + '">' + esc(nt('nearAdd')) + '</button></div>';
      }
      box.innerHTML = h;
    } catch (e) { }
  }
  function nearGeo(cb) {
    try {
      var g = (typeof navigator !== 'undefined') ? navigator.geolocation : null;
      if (!g || typeof g.getCurrentPosition !== 'function') { cb('nogeo', null); return; }
      var done = false;
      var tm = setTimeout(function () { if (!done) { done = true; cb('timeout', null); } }, 7000);
      g.getCurrentPosition(function (pos) {
        if (done) return; done = true; try { clearTimeout(tm); } catch (e0) { }
        var c = (pos && pos.coords) || {};
        cb('', { lat: Number(c.latitude), lng: Number(c.longitude) });
      }, function (err) {
        if (done) return; done = true; try { clearTimeout(tm); } catch (e1) { }
        cb((err && err.code === 1) ? 'denied' : 'fail', null);
      }, { enableHighAccuracy: false, timeout: 6000, maximumAge: 60000 });
    } catch (e) { cb('fail', null); }
  }
  /* v387 58-5: 안드로이드 위치 권한 상태·요청(AndroidBridge.v372Perm*) — 웹이면 null(알 수 없음) */
  function locPermState() {
    try { var B = window.AndroidBridge; if (B && typeof B.v372PermStatus === 'function') { var j = JSON.parse(B.v372PermStatus() || '{}'); if (j && typeof j.loc === 'boolean') return j.loc; } } catch (e0) { }
    return null;
  }
  function requestLocPerm() {
    try { var B = window.AndroidBridge; if (B && typeof B.v372PermRequest === 'function') return String(B.v372PermRequest('loc') || ''); } catch (e0) { }
    return '';
  }
  function nearErrorText(status, j) {
    var err = (j && j.error) || '';
    if (status === 401 || err === 'unauthorized' || err === 'session_expired') return nt('nearLoginExpired');
    if (err === 'checkin_required') return nt('near10min');
    if (err === 'rate_limited' || status === 429) return nt('nearRate');
    if (err === 'bad_fields' || err === 'bad_location' || err === 'invalid_lat' || err === 'invalid_lng') return nt('nearBadLoc');
    if (status === 404 || status === 405) return nt('nearFail');
    return nt('nearFail');
  }
  function nearFetchList(lat, lng, tries, done) {
    var q = '/nearby?limit=30' + (lat != null ? ('&lat=' + encodeURIComponent(lat) + '&lng=' + encodeURIComponent(lng)) : '');
    apiFetch(q, { method: 'GET' }).then(function (res) {
      var j = res && res.j;
      if (res && res.ok && j && j.ok !== false) {
        var arr = Array.isArray(j.items) ? j.items : [];
        clearNearWatch();
        N.items = arr; N.note = ''; N.on = true; N.busy = false; paintNear();
        if (done) done(true);
        return;
      }
      var err = (j && j.error) || '';
      if ((res && res.status === 400 && err === 'checkin_required') && tries > 0 && lat != null) {
        /* 10분 내 체크인 없음 → 다시 체크인하고 목록 */
        apiFetch('/nearby/checkin', { method: 'POST', body: { lat: lat, lng: lng } }).then(function (cr) {
          if (cr && cr.ok && cr.j && cr.j.ok !== false) nearFetchList(lat, lng, tries - 1, done);
          else { clearNearWatch(); N.busy = false; N.note = nearErrorText(cr ? cr.status : 0, cr ? cr.j : null); paintNear(); if (done) done(false); }
        });
        return;
      }
      clearNearWatch();
      N.busy = false; N.on = false; N.items = [];
      N.note = nearErrorText(res ? res.status : 0, j) || nt('nearFail');
      paintNear();
      if (done) done(false);
    });
  }
  /* v387 58-5: 전체 워치독(18초) — 어떤 단계에서 멈춰도 「위치를 확인하는 중…」에서 무한 대기하지 않는다 */
  var NEAR_WATCH = 0;
  function clearNearWatch() { try { if (NEAR_WATCH) { clearTimeout(NEAR_WATCH); NEAR_WATCH = 0; } } catch (e0) { } }
  function nearFailOut(msg) { clearNearWatch(); N.busy = false; N.on = false; N.note = msg || nt('nearFail'); paintNear(); nearToast(N.note); }
  /* 사용자가 버튼을 눌렀을 때(동의) — (권한 필요 시 요청) → 위치 권한 → 체크인 → 조회 */
  function nearbyStart() {
    if (N.busy) return false;
    if (!session()) { N.note = nt('nearNeedLogin'); paintNear(); nearToast(nt('nearNeedLogin')); return false; }
    N.busy = true; N.note = ''; paintNear();
    clearNearWatch();
    NEAR_WATCH = setTimeout(function () { try { if (N.busy) { N.busy = false; N.on = false; N.note = nt('nearFail'); paintNear(); nearToast(N.note); } } catch (eW) { } }, 18000);
    function goGeo() {
      nearGeo(function (err, pos) {
        if (err || !pos) { nearFailOut(err === 'denied' ? nt('nearNeedLoc') : nt('nearFail')); return; }
        N.last = { lat: pos.lat, lng: pos.lng };
        apiFetch('/nearby/checkin', { method: 'POST', body: { lat: pos.lat, lng: pos.lng } }).then(function (res) {
          var j = res && res.j;
          if (res && res.ok && j && j.ok !== false) {
            N.on = true; N.note = nt('nearChecked');
            nearFetchList(pos.lat, pos.lng, 1, null);
            return;
          }
          nearFailOut(nearErrorText(res ? res.status : 0, j) || nt('nearFail'));
        });
      });
    }
    /* 앱 삭제·재설치 직후처럼 위치 권한이 아직 없으면 먼저 권한을 묻고 → 허용되면 이어서 찾는다 */
    var lp = locPermState();
    if (lp === false) {
      var rq = requestLocPerm();
      if (rq === 'granted') { goGeo(); return true; }
      if (rq === 'requested') {
        var tries = 0;
        var pt = setInterval(function () {
          tries++;
          var cur = locPermState();
          if (cur === true) { try { clearInterval(pt); } catch (ePt) { } goGeo(); return; }
          if (tries >= 40) { try { clearInterval(pt); } catch (ePt3) { } nearFailOut(nt('nearNeedLoc')); }
        }, 300);
        return true;
      }
      nearFailOut(nt('nearNeedLoc'));
      return false;
    }
    goGeo();
    return true;
  }
  /* 끄기/숨기기 — DELETE /ch3/nearby/checkin */
  function nearbyStop() {
    if (!session()) { N.on = false; N.items = []; paintNear(); return Promise.resolve({ ok: true }); }
    return apiFetch('/nearby/checkin', { method: 'DELETE' }).then(function (res) {
      N.on = false; N.items = []; N.busy = false; N.note = '';
      paintNear(); nearToast(nt('nearHidden'));
      return { ok: !!(res && res.ok && res.j && res.j.ok !== false) };
    });
  }
  function nearbyAdd(uid) {
    if (!uid) return;
    try {
      if (window.jb361Ch3 && typeof window.jb361Ch3.doRequest === 'function') {
        N.sent[uid] = 1; paintNear();
        window.jb361Ch3.doRequest(uid, function (ok) { if (!ok) delete N.sent[uid]; paintNear(); });
        return;
      }
    } catch (e0) { }
    try { if (window.jb363Add && typeof window.jb363Add.doRequest === 'function') window.jb363Add.doRequest(uid); } catch (e1) { }
  }

  function nearCss() {
    try {
      if (el('v370NearCss')) return;
      var st = document.createElement('style'); st.id = 'v370NearCss';
      st.textContent =
        '.v370nearcard{margin-bottom:8px}' +
        '.v370nav{flex:none;width:42px;height:42px;border-radius:50%;overflow:hidden;display:inline-flex;align-items:center;justify-content:center;background:#FFF1B8;border:1px solid #EBD894}' +
        '.v370nav img{width:100%;height:100%;object-fit:cover;display:block}' +
        '.v370nodist{display:inline-block;margin-left:6px;padding:1px 6px;border-radius:999px;background:#FFF0AE;color:#6E5C2A;font-size:10.5px;font-weight:800}' +
        'html[data-theme="dark"] .v370nodist{background:#3B3413;color:#F2F4F8}' +
        '.v370nearbtn{width:100%;min-height:44px;border-radius:13px;border:1.5px solid #171200;background:#FFD43B;color:#171200;font-size:13.5px;font-weight:900;font-family:inherit;cursor:pointer;margin:6px 0 4px}' +
        '.v370nearbtn:disabled{opacity:.6}' +
        '.v370nearoff{width:100%;min-height:40px;border-radius:13px;border:1px solid #CFD3DB;background:transparent;color:inherit;font-size:12.5px;font-weight:800;font-family:inherit;cursor:pointer;margin-top:6px}' +
        '.v370nearnote{font-size:11.5px;font-weight:600;opacity:.8;line-height:1.45;margin:4px 0 6px;white-space:pre-line}' +
        '.v370nearlist{margin-top:6px}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }
  /* 친구 검색 탭 「주변 친구 찾기」 섹션(#v363SecNear)에 버튼·목록을 붙인다 (한 번만) */
  function injectNearby() {
    try {
      var sec = el('v363SecNear'); if (!sec) { N.ready = false; return false; }
      if (sec.getAttribute('data-v370near') === '1') { return true; }
      nearCss();
      sec.setAttribute('data-v370near', '1');
      var oldNote = el('v363NearNote'); if (oldNote) oldNote.hidden = true;
      var host = document.createElement('div'); host.id = 'v370NearWrap';
      host.innerHTML = '<p class="v370nearnote" id="v370NearIntro">' + esc(nt('nearIntro')) + '</p>' +
        '<button type="button" class="v370nearbtn" id="v370NearBtn">' + esc(nt('nearBtn')) + '</button>' +
        '<div class="v370nearnote" id="v370NearNote"></div>' +
        '<div class="v370nearlist" id="v370NearList"></div>' +
        '<button type="button" class="v370nearoff" id="v370NearOff" hidden>' + esc(nt('nearOff')) + '</button>';
      sec.appendChild(host);
      var b = el('v370NearBtn'); if (b) b.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } nearbyStart(); }, false);
      var off = el('v370NearOff'); if (off) off.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e1) { } nearbyStop(); }, false);
      var list = el('v370NearList');
      if (list) list.addEventListener('click', function (ev) {
        try {
          var a = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v370-nearadd]') : null;
          if (a) { ev.preventDefault(); nearbyAdd(a.getAttribute('data-v370-nearadd') || ''); return; }
          var rt = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v370-nearretry]') : null;
          if (rt) { ev.preventDefault(); ev.stopPropagation(); N.note = ''; nearbyStart(); }
        } catch (e2) { }
      }, false);
      paintNear();
      return true;
    } catch (e) { return false; }
  }

  function tick() {
    try { if (document.hidden) return; } catch (eH370) { }   /* v418 ⑥ 유휴 가드 */
    try { if (typeof window.v338PollSkip === 'function' && window.v338PollSkip('v370Nearby')) return; } catch (e0) { }
    try { var m = el('v363Add'); if (m && !m.hidden) injectNearby(); } catch (e1) { }
  }
  function init() {
    try { nearCss(); } catch (e0) { }
    try { setInterval(tick, 600); } catch (e1) { }
  }

  try {
    if (typeof window !== 'undefined') {
      window.jb370Avatar = {
        version: VERSION, usePersistent: usePersistent, upload: upload, srcOf: srcOf, remove: remove,
        avatarFileIds: avatarFileIds, fetchBase: function () { return ch3Base() + AVATAR_FETCH_PATH; },
        setAvatarPath: function (p) { AVATAR_PATH = String(p || ''); return AVATAR_PATH; }, avatarPath: function () { return AVATAR_PATH; }
      };
      window.jb370Profile = {
        version: VERSION, avatar: window.jb370Avatar, nearby: N, NT: NT, t: nt,
        injectNearby: injectNearby, nearbyStart: nearbyStart, nearbyStop: nearbyStop, nearbyAdd: nearbyAdd,
        nearbyRefresh: function () { if (N.on) nearFetchList(N.last ? N.last.lat : null, N.last ? N.last.lng : null, 1, null); },
        paintNear: paintNear, ch3Base: ch3Base, apiFetch: apiFetch
      };
    }
  } catch (eW) { }
  try {
    if (typeof document === 'undefined') { /* 단독 검사 */ }
    else if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, false);
    else init();
  } catch (eI) { }
})();
