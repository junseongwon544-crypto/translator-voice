/* =====================================================================
   v370 🤝 커뮤니티 「동행 · 번개」 2섹션 분리 · ⚡ 번개 48시간 제한(v379) · 🐝 커뮤니티 선택 로그인
   ---------------------------------------------------------------------
   · 커뮤니티 허브 🤝 타일(#v276IcoMeet) → 선택 창(#v370MeetChooser)
       ① 🤝 동행 — BeeChat 연동 없는 게시글 보드 (모듈 #v370MeetBoard)
            글 형식: 언제부터 · 며칠 · 언제까지 · 어디(지역/도시) · 한 줄 내용
            저장소: 기존 커뮤니티 글 저장소(/community/posts · kind:'meet')
                    워커가 kind:'meet' 를 아직 모르면(bad_kind) 이 기기(jb370_meet_posts_v1)에 저장
       ② ⚡ 번개 — BeeChat 번개방 (v348-meet / 단체방 탭의 「동행·번개방」)
   · ⚡ 번개 만들기 48시간 제한(v379) — v348-meet.js 의 submitCreate 가 이 모듈의
     window.jb370Meet.flashWindow(dateStr, timeStr, text) 로 판단한다(지금부터 48시간 안 · 시각이 있으면 그 시각까지).
     안내 문구 T.limitMsg 7개 국어.
   · 🐝 커뮤니티 선택 로그인 — 앱에 BeeChat 세션(jb_ch3_session · Bearer)이 있으면
     커뮤니티(/community) 요청에 Authorization: Bearer sess_… 를 함께 보낸다 (window.jb283WorkerHeaders 래핑).
     비로그인도 기존 기기 uid(ah)로 그대로 작성 가능(하위 호환).
   · index.html 무증가 — v347-gems.js 의 v370-loader 가 불러온다.
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb370Meet) return;
  var VERSION = 373;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var WORKER = 'https://june-bee-ai.junseongwon544.workers.dev';
  var COMM = WORKER + '/community';
  var MEET_KIND = 'meet';
  var LS_POSTS = 'jb370_meet_posts_v1';
  var LS_SESSION = 'jb_ch3_session';

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function esc(v) { return String(v == null ? '' : v).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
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
  var T = {
    chooserTitle: { ko: '동행 · 번개', en: 'Meetups · Flash', ja: '同行・フラッシュ', zh: '同行·闪约', th: 'เดินทางด้วยกัน · นัดด่วน', vi: 'Đồng hành · Gặp gấp', es: 'Compañeros · Quedada', ru:'Встречи · Флеш' },
    chooserLead: { ko: '어떤 모임을 찾으세요?', en: 'Which kind of meetup do you need?', ja: 'どちらの集まりを探しますか？', zh: '你想找哪种结伴？', th: 'คุณกำลังหาการ встречуแบบไหน?', vi: 'Bạn cần kiểu gặp gỡ nào?', es: '¿Qué tipo de encuentro buscas?', ru:'Какая встреча вам нужна?' },
    secMeetTtl: { ko: '🤝 동행', en: '🤝 Meetups', ja: '🤝 同行', zh: '🤝 同行', th: '🤝 เดินทางด้วยกัน', vi: '🤝 Đồng hành', es: '🤝 Compañeros', ru:'🤝Встречи' },
    secMeetDesc: { ko: '날짜·지역·한 줄 내용으로 여행 친구 구하는 게시글', en: 'Post board — dates, place and a one-line message to find travel companions', ja: '日付・地域・ひとことで旅の仲間を探す掲示板', zh: '用日期、地区和一句话找旅行伙伴的帖子板', th: 'กระดานโพสต์หาเพื่อนร่วมทางด้วยวันที่ พื้นที่ และข้อความสั้น', vi: 'Bảng bài đăng tìm bạn đồng hành bằng ngày, khu vực và một dòng nội dung', es: 'Tablón de publicaciones con fecha, zona y una línea para buscar compañeros de viaje', ru:'Почтовая доска — даты, место и однострочное сообщение для поиска попутчиков.' },
    secFlashTtl: { ko: '⚡ 번개', en: '⚡ Flash', ja: '⚡ フラッシュ', zh: '⚡ 闪约', th: '⚡ นัดด่วน', vi: '⚡ Gặp gấp', es: '⚡ Quedada', ru:'⚡ Флэш' },
    secFlashDesc: { ko: '지금부터 48시간 안에 만나는 BeeChat 번개방', en: 'BeeChat flash rooms meeting within the next 48 hours', ja: '今から48時間以内に会う BeeChat フラッシュルーム', zh: '接下来48小时内见面的 BeeChat 闪约房间', th: 'ห้อง BeeChat นัดด่วนสำหรับนัดพบภายใน 48 ชั่วโมงข้างหน้า', vi: 'Phòng BeeChat gặp gấp cho cuộc hẹn trong 48 giờ tới', es: 'Salas BeeChat para encuentros en las próximas 48 horas', ru:'Встреча в флеш-румах BeeChat в течение следующих 48 часов' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    boardTitle: { ko: '🤝 동행', en: '🤝 Meetups', ja: '🤝 同行', zh: '🤝 同行', th: '🤝 เดินทางด้วยกัน', vi: '🤝 Đồng hành', es: '🤝 Compañeros', ru:'🤝Встречи' },
    boardLead: { ko: '함께 여행할 사람을 구해 보세요 · 날짜와 지역을 적어 올려요', en: 'Find travel companions · write the dates and place', ja: '一緒に旅する人を探しましょう · 日付と地域を書いて投稿', zh: '找一起旅行的伙伴 · 写上日期和地区再发布', th: 'หาเพื่อนร่วมทริป · เขียนวันที่และพื้นที่แล้วโพสต์', vi: 'Tìm bạn đồng hành · ghi ngày và khu vực rồi đăng', es: 'Busca compañeros de viaje · escribe fechas y lugar y publica', ru:'Найдите попутчиков · напишите даты и место' },
    lblFrom: { ko: '언제부터', en: 'From', ja: '開始日', zh: '开始日期', th: 'ตั้งแต่วันที่', vi: 'Từ ngày', es: 'Desde', ru:'От' },
    lblDays: { ko: '며칠', en: 'Days', ja: '日数', zh: '天数', th: 'จำนวนวัน', vi: 'Số ngày', es: 'Días', ru:'Дни' },
    lblTo: { ko: '언제까지', en: 'Until', ja: '終了日', zh: '结束日期', th: 'ถึงวันที่', vi: 'Đến ngày', es: 'Hasta', ru:'До' },
    lblWhere: { ko: '어디 (지역·도시)', en: 'Where (region · city)', ja: 'どこ（地域・都市）', zh: '地点（地区·城市）', th: 'ที่ไหน (พื้นที่·เมือง)', vi: 'Ở đâu (khu vực · thành phố)', es: 'Dónde (región · ciudad)', ru:'Где (регион · город)' },
    lblText: { ko: '한 줄 내용', en: 'One-line message', ja: 'ひとこと内容', zh: '一句话内容', th: 'ข้อความหนึ่งบรรทัด', vi: 'Nội dung một dòng', es: 'Mensaje de una línea', ru:'Однострочное сообщение' },
    phWhere: { ko: '예: 파타야', en: 'e.g. Pattaya', ja: '例：パタヤ', zh: '例：芭提雅', th: 'เช่น พัทยา', vi: 'vd: Pattaya', es: 'ej. Pattaya', ru:'например Паттайя' },
    phText: { ko: '예: 같이 여행 가실 분 구해요', en: 'e.g. Looking for travel companions', ja: '例：一緒に旅行する人を探しています', zh: '例：找一起旅行的伙伴', th: 'เช่น หาเพื่อนไปเที่ยวด้วยกัน', vi: 'vd: Tìm bạn đi du lịch cùng', es: 'ej. Busco compañeros de viaje', ru:'например Ищу попутчиков' },
    daysUnit: { ko: '{n}일', en: '{n} days', ja: '{n}日', zh: '{n}天', th: '{n} วัน', vi: '{n} ngày', es: '{n} días', ru:'{n} дней' },
    dayUnit1: { ko: '1일', en: '1 day', ja: '1日', zh: '1天', th: '1 วัน', vi: '1 ngày', es: '1 día', ru:'1 день' },
    postBtn: { ko: '올리기', en: 'Post', ja: '投稿', zh: '发布', th: 'โพสต์', vi: 'Đăng', es: 'Publicar', ru:'Почта' },
    posted: { ko: '동행 글을 올렸어요', en: 'Meetup post published', ja: '同行の投稿をしました', zh: '已发布同行帖', th: 'โพสต์เดินทางด้วยกันแล้ว', vi: 'Đã đăng bài đồng hành', es: 'Publicación de compañeros publicada', ru:'Сообщение о встрече опубликовано' },
    postedLocal: { ko: '동행 글을 이 기기에 저장했어요 (서버 연결 준비 중)', en: 'Saved on this device (server not ready yet)', ja: 'この端末に保存しました（サーバー準備中）', zh: '已保存到本设备（服务器准备中）', th: 'บันทึกในเครื่องนี้แล้ว (เซิร์ฟเวอร์ยังไม่พร้อม)', vi: 'Đã lưu trên thiết bị này (máy chủ chưa sẵn sàng)', es: 'Guardado en este dispositivo (servidor aún no listo)', ru:'Сохранено на этом устройстве (сервер еще не готов)' },
    needText: { ko: '한 줄 내용을 적어 주세요', en: 'Please write a one-line message', ja: 'ひとこと内容を入力してください', zh: '请写一句话内容', th: 'กรุณาเขียนข้อความหนึ่งบรรทัด', vi: 'Hãy viết nội dung một dòng', es: 'Escribe un mensaje de una línea', ru:'Пожалуйста, напишите однострочное сообщение' },
    needWhere: { ko: '지역·도시를 적어 주세요', en: 'Please write the region or city', ja: '地域・都市を入力してください', zh: '请填写地区·城市', th: 'กรุณาใส่พื้นที่หรือเมือง', vi: 'Hãy nhập khu vực hoặc thành phố', es: 'Escribe la región o ciudad', ru:'Напишите пожалуйста регион или город' },
    needFrom: { ko: '시작 날짜를 골라 주세요', en: 'Please choose the start date', ja: '開始日を選んでください', zh: '请选择开始日期', th: 'กรุณาเลือกวันเริ่ม', vi: 'Hãy chọn ngày bắt đầu', es: 'Elige la fecha de inicio', ru:'Пожалуйста, выберите дату начала' },
    badDays: { ko: '며칠인지 1~60 사이로 적어 주세요', en: 'Enter days between 1 and 60', ja: '日数は1〜60で入力してください', zh: '天数请输入1~60', th: 'กรุณาใส่จำนวนวัน 1–60', vi: 'Nhập số ngày từ 1 đến 60', es: 'Escribe entre 1 y 60 días', ru:'Введите дни от 1 до 60' },
    emptyList: { ko: '아직 동행 글이 없어요 · 첫 글을 올려 보세요', en: 'No meetup posts yet · write the first one', ja: 'まだ同行の投稿がありません · 最初の投稿をしてみましょう', zh: '还没有同行帖 · 来发第一条吧', th: 'ยังไม่มีโพสต์เดินทางด้วยกัน · มาเป็นคนแรกกัน', vi: 'Chưa có bài đồng hành nào · hãy đăng bài đầu tiên', es: 'Aún no hay publicaciones · escribe la primera', ru:'Пока нет сообщений о встречах · напишите первое' },
    loading: { ko: '불러오는 중…', en: 'Loading…', ja: '読み込み中…', zh: '加载中…', th: 'กำลังโหลด…', vi: 'Đang tải…', es: 'Cargando…', ru:'Загрузка…' },
    errList: { ko: '동행 글을 불러오지 못했어요', en: 'Could not load meetup posts', ja: '同行の投稿を読み込めませんでした', zh: '无法加载同行帖', th: 'โหลดโพสต์เดินทางด้วยกันไม่ได้', vi: 'Không tải được bài đồng hành', es: 'No se pudieron cargar las publicaciones', ru:'Не удалось загрузить сообщения о встречах.' },
    localNote: { ko: '서버 연결 준비 중 · 이 기기에 저장된 글만 보여요', en: 'Server not ready · showing posts saved on this device', ja: 'サーバー準備中 · この端末に保存された投稿のみ表示', zh: '服务器准备中 · 只显示本设备保存的帖子', th: 'เซิร์ฟเวอร์ยังไม่พร้อม · แสดงเฉพาะโพสต์ในเครื่องนี้', vi: 'Máy chủ chưa sẵn sàng · chỉ hiện bài lưu trên thiết bị này', es: 'Servidor aún no listo · solo se muestran publicaciones de este dispositivo', ru:'Сервер не готов · показаны сообщения, сохраненные на этом устройстве' },
    limitMsg: { ko: '48시간 안에 만나는 번개만 열 수 있어요 · 먼 날짜는 동행 글로 올려 주세요', en: 'Flash rooms can only meet within the next 48 hours · post farther dates on the Meetups board', ja: '48時間以内に会うフラッシュだけ開けます · 先の日付は同行の投稿へ', zh: '只能开接下来48小时内见面的闪约 · 更远的日期请发同行帖', th: 'เปิดห้องนัดด่วนได้เฉพาะนัดภายใน 48 ชั่วโมงข้างหน้า · วันที่ไกลกว่านั้นโพสต์เป็นเดินทางด้วยกัน', vi: 'Chỉ mở gặp gấp cho cuộc hẹn trong 48 giờ tới · ngày xa hơn hãy đăng ở Đồng hành', es: 'Solo quedadas dentro de las próximas 48 horas · fechas más lejanas van al tablón Compañeros', ru:'Флеш-комнаты могут встретиться только в течение следующих 48 часов · опубликуйте дальнейшие даты на доске встреч.' },
    pastMsg: { ko: '이미 지난 날짜예요 · 지금부터 48시간 안에서 골라 주세요', en: 'That date has already passed · pick a time within the next 48 hours', ja: 'すでに過ぎた日付です · 今から48時間以内から選んでください', zh: '已经过去的日期 · 请从现在起48小时内选择', th: 'วันที่ผ่านมาแล้ว · โปรดเลือกภายใน 48 ชั่วโมงจากนี้', vi: 'Ngày đó đã qua · hãy chọn trong 48 giờ tới', es: 'Esa fecha ya pasó · elige dentro de las próximas 48 horas', ru:'Эта дата уже прошла · выберите время в течение следующих 48 часов.' },
    flashDateLbl: { ko: '날짜 (48시간 안)', en: 'Date (within 48 hours)', ja: '日付（48時間以内）', zh: '日期（48小时内）', th: 'วันที่ (ภายใน 48 ชั่วโมง)', vi: 'Ngày (trong 48 giờ)', es: 'Fecha (dentro de 48 horas)', ru:'Дата (в течение 48 часов)' },
    flashTimeLbl: { ko: '시간 (선택)', en: 'Time (optional)', ja: '時間（任意）', zh: '时间（可选）', th: 'เวลา (ไม่บังคับ)', vi: 'Giờ (không bắt buộc)', es: 'Hora (opcional)', ru:'Время (необязательно)' },
    goBoard: { ko: '동행 글로 올리기', en: 'Post on Meetups instead', ja: '同行の投稿にする', zh: '改为同行帖', th: 'โพสต์เป็นเดินทางด้วยกัน', es: 'Publicar en Compañeros', ru:'Вместо этого публикуйте сообщения на Meetups' },
    mineTag: { ko: '내 글', en: 'Mine', ja: '自分の投稿', zh: '我的帖子', th: 'ของฉัน', vi: 'Của tôi', es: 'Mía', ru:'Мой' },
    dailyLimit: { ko: '오늘은 3개까지 쓸 수 있어요 · 내일 다시 써 주세요', en: 'Up to 3 posts a day · please try again tomorrow', ja: '1日3件まで投稿できます · 明日またお試しください', zh: '每天最多可以发3条 · 请明天再试', th: 'โพสต์ได้สูงสุดวันละ 3 รายการ · โปรดลองอีกครั้งพรุ่งนี้', vi: 'Mỗi ngày tối đa 3 bài · vui lòng thử lại ngày mai', es: 'Hasta 3 publicaciones al día · inténtalo de nuevo mañana', ru:'До 3 публикаций в день · повторите попытку завтра' }
  };
  function t(k, vars) {
    var row = T[k], s = row ? String(row[lang()] || row.en || row.ko || k) : k;
    if (vars) { for (var x in vars) { if (Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function toast(msg) {
    try { if (window.v215Toast) { window.v215Toast(msg); return; } } catch (e0) { }
    try { var mm = window.JB_CH3_MESSENGER; if (mm && mm.toast) { mm.toast(msg); return; } } catch (e1) { }
    try { if (typeof window.toast === 'function') window.toast(msg); } catch (e2) { }
  }

  /* ---------------- 날짜 도우미 ---------------- */
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function ymd(d) { return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
  function todayStr() { return ymd(new Date()); }
  function addDaysStr(s, n) {
    var p = String(s || '').split('-'); if (p.length !== 3) return '';
    var d = new Date(Number(p[0]), Number(p[1]) - 1, Number(p[2]) + (Number(n) || 0));
    return ymd(d);
  }
  function daysBetween(a, b) {
    var pa = String(a || '').split('-'), pb = String(b || '').split('-');
    if (pa.length !== 3 || pb.length !== 3) return 0;
    var da = new Date(Number(pa[0]), Number(pa[1]) - 1, Number(pa[2]));
    var db = new Date(Number(pb[0]), Number(pb[1]) - 1, Number(pb[2]));
    return Math.round((db.getTime() - da.getTime()) / 86400000) + 1;
  }
  function shortDate(s) { var m = /^\d{4}-(\d{2})-(\d{2})$/.exec(String(s || '')); return m ? (m[1] + '-' + m[2]) : String(s || ''); }

  /* =====================================================================
     ⚡ 번개 48시간 제한 — v348-meet.js submitCreate 가 부른다 (v379)
       · 날짜·시각을 골랐으면: 지금부터 48시간 이내만 (지난 시각 X)
       · 날짜만 골랐으면: 그 날 0시가 지금부터 48시간 안이면 허용
       · 날짜를 안 고르고 글(meetAt)만 적었으면: 날짜 표현을 읽어 지금부터 48시간 안인지 판단
     반환 { ok:true } | { ok:false, msg }
     ===================================================================== */
  function flashWindow(dateStr, timeStr, text) {
    var now = new Date();
    var lim = now.getTime() + 48 * 3600 * 1000;
    var today0 = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime();
    var d0 = String(dateStr || '').trim(), t0 = String(timeStr || '').trim();
    if (/^\d{4}-\d{2}-\d{2}$/.test(d0)) {
      var p = d0.split('-'); var yy = +p[0], mo = +p[1], da = +p[2];
      var day0 = new Date(yy, mo - 1, da).getTime();
      if (day0 < today0) return { ok: false, msg: t('pastMsg') };
      if (/^\d{1,2}:\d{2}$/.test(t0)) {
        var tp = t0.split(':');
        var target = new Date(yy, mo - 1, da, +tp[0], +tp[1], 0, 0).getTime();
        if (target < now.getTime() - 1800000) return { ok: false, msg: t('pastMsg') };
        if (target > lim) return { ok: false, msg: t('limitMsg') };
        return { ok: true };
      }
      if (day0 > lim) return { ok: false, msg: t('limitMsg') };
      return { ok: true };
    }
    /* 글(meetAt)만 적은 경우 — 대표적인 표현으로 날짜를 읽는다 */
    var tx = String(text || '');
    if (!tx.trim()) return { ok: true };
    var dm = tx.match(/(\d{4})\s*[-./년]\s*(\d{1,2})\s*[-./월]\s*(\d{1,2})/);
    if (dm) {
      var td = new Date(+dm[1], +dm[2] - 1, +dm[3]).getTime();
      if (td < today0) return { ok: false, msg: t('pastMsg') };
      if (td > lim) return { ok: false, msg: t('limitMsg') };
    }
    var md = tx.match(/(?:^|[^\d])(\d{1,2})\s*[월/]\s*(\d{1,2})\s*일?/);
    if (md && !/\d{4}/.test(tx)) {
      var ny = now.getFullYear();
      var td2 = new Date(ny, +md[1] - 1, +md[2]).getTime();
      if (td2 < today0 - 180 * 86400000) td2 = new Date(ny + 1, +md[1] - 1, +md[2]).getTime();
      if (td2 > lim) return { ok: false, msg: t('limitMsg') };
    }
    var isToday = /(오늘|today|今日|今天|วันนี้|hôm nay|hoy)/i.test(tx);
    var isTmrw = /(내일|tomorrow|明日|明天|พรุ่งนี้|ngày mai|mañana)/i.test(tx);
    var isAfterTmrw = /(모레|글피|day\s+after\s+tomorrow|明後日|后天|あさって|วันมะรืน|ngày kia|pasado\s+mañana)/i.test(tx);
    var hh = null, mm = 0;
    var tm24 = tx.match(/(\d{1,2})\s*:\s*(\d{2})/);
    var tmKr = tx.match(/(오전|오후)?\s*(\d{1,2})\s*시(?:\s*(\d{1,2})\s*분)?/);
    if (tm24) { hh = +tm24[1]; mm = +tm24[2]; }
    else if (tmKr) { hh = +tmKr[2]; mm = +(tmKr[3] || 0); if (/오후/.test(tmKr[1] || '') && hh < 12) hh += 12; }
    if ((isTmrw || isAfterTmrw) && !isToday) {
      var addD = isAfterTmrw ? 2 : 1;
      var hUse = (hh != null && hh >= 0 && hh <= 23) ? hh : 0;
      var tgt = new Date(now.getFullYear(), now.getMonth(), now.getDate() + addD, hUse, mm, 0, 0).getTime();
      if (tgt > lim) return { ok: false, msg: t('limitMsg') };
    } else if (isAfterTmrw) {
      var tgt2 = new Date(now.getFullYear(), now.getMonth(), now.getDate() + 2, (hh != null && hh >= 0 && hh <= 23) ? hh : 0, mm, 0, 0).getTime();
      if (tgt2 > lim) return { ok: false, msg: t('limitMsg') };
    }
    return { ok: true };
  }

  /* =====================================================================
     🐝 커뮤니티 선택 로그인 — /community 요청에 BeeChat 세션 Bearer 자동 첨부
     ===================================================================== */
  function ch3Session() {
    try { var a = String(window.JB_CH3_SESSION || ''); if (a) return a; } catch (e0) { }
    try { return String(localStorage.getItem(LS_SESSION) || localStorage.getItem('jb_ch3_session_v1') || ''); } catch (e1) { return ''; }
  }
  function wrapWorkerHeaders() {
    try {
      var orig = window.jb283WorkerHeaders;
      if (typeof orig !== 'function' || orig.__v370wrap) return false;
      var w = function (url, headers) {
        var h = orig.apply(this, arguments) || {};
        try {
          var u = String(url || '');
          if (u.indexOf('/community') >= 0 && u.indexOf('june-bee-ai.') >= 0) {
            var tok = ch3Session();
            if (tok && !h['Authorization']) h['Authorization'] = 'Bearer ' + tok;
          }
        } catch (e1) { }
        return h;
      };
      w.__v370wrap = true; w.__v370orig = orig;
      window.jb283WorkerHeaders = w;
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     선택 창 (#v370MeetChooser) — 🤝 동행 / ⚡ 번개
     ===================================================================== */
  function injectCss() {
    try {
      if (el('v370MeetCss')) return;
      var st = document.createElement('style'); st.id = 'v370MeetCss';
      st.textContent =
        '#v370MeetChooser,#v370MeetBoard{position:fixed;inset:0;z-index:100060;background:rgba(8,10,14,.66);display:flex;align-items:flex-end;justify-content:center;padding:0;font-family:-apple-system,system-ui,"Noto Sans KR","Noto Sans CJK KR",Roboto,sans-serif}' +
        '#v370MeetChooser[hidden],#v370MeetBoard[hidden]{display:none !important}' +
        '#v370MeetChooser .v370mcard,#v370MeetBoard .v370mcard{width:100%;max-width:520px;max-height:92vh;overflow-y:auto;background:#16191F;color:#F2F4F8;border:1px solid #333A4A;border-radius:22px 22px 0 0;padding:16px 14px calc(16px + env(safe-area-inset-bottom,0px));box-sizing:border-box;-webkit-overflow-scrolling:touch}' +
        'html:not([data-theme="dark"]) #v370MeetChooser .v370mcard,html:not([data-theme="dark"]) #v370MeetBoard .v370mcard{background:#FFFFFF;color:#111318;border-color:#E1E4EA}' +
        '.v370mhead{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:0 2px 6px}' +
        '.v370mhead b{font-size:17px;font-weight:900;letter-spacing:-.3px}' +
        '.v370mx{flex:none;width:36px;height:36px;border-radius:12px;border:1px solid #3B4354;background:#242933;color:#F2F4F8;font-size:15px;font-weight:900;cursor:pointer}' +
        'html:not([data-theme="dark"]) .v370mx{background:#ECEFF3;border-color:#CFD3DB;color:#111318}' +
        '.v370mlead{font-size:12.5px;font-weight:700;color:#8C95A6;margin:0 2px 12px}' +
        '.v370msec{display:flex;flex-direction:column;align-items:flex-start;gap:4px;width:100%;text-align:left;padding:14px;border-radius:16px;border:1.5px solid #3B4354;background:#212632;color:#F2F4F8;font-family:inherit;cursor:pointer;margin-bottom:10px}' +
        'html:not([data-theme="dark"]) .v370msec{background:#FFFFFF;border-color:#CFD3DB;color:#111318}' +
        '.v370msec b{font-size:15.5px;font-weight:900}' +
        '.v370msec small{font-size:12px;font-weight:600;color:#8C95A6;line-height:1.45}' +
        '.v370msec.on{border-color:#FFD43B;background:#2A2612}' +
        'html:not([data-theme="dark"]) .v370msec.on{background:#FFF4C9;border-color:#C9A300}' +
        '.v370mbrow{display:flex;gap:8px;align-items:flex-end;margin-bottom:8px}' +
        '.v370mf{display:flex;flex-direction:column;gap:4px;min-width:0;flex:1 1 0}' +
        '.v370mf label{font-size:11.5px;font-weight:800;color:#8C95A6}' +
        '.v370mf input{width:100%;box-sizing:border-box;height:44px;padding:0 10px;border-radius:12px;border:1px solid #3B4354;background:#1C2028;color:#F2F4F8;font-size:14px;font-family:inherit;outline:none}' +
        'html:not([data-theme="dark"]) .v370mf input{background:#F6F7F9;border-color:#CFD3DB;color:#111318}' +
        '.v370mf input[readonly]{opacity:.85}' +
        '.v370mbnote{font-size:11.5px;font-weight:700;color:#8C95A6;margin:2px 2px 10px;line-height:1.45}' +
        '.v370mbpost{width:100%;height:46px;border-radius:14px;border:1.5px solid #171200;background:#FFD43B;color:#171200;font-size:14.5px;font-weight:900;font-family:inherit;cursor:pointer}' +
        '.v370mblist{margin-top:12px;display:flex;flex-direction:column;gap:8px}' +
        '.v370mbempty{font-size:12.5px;font-weight:700;color:#8C95A6;text-align:center;padding:18px 6px}' +
        '.v370mbitem{border:1px solid #333A4A;background:#212632;border-radius:14px;padding:11px 12px;display:flex;flex-direction:column;gap:3px}' +
        'html:not([data-theme="dark"]) .v370mbitem{background:#F6F7F9;border-color:#E1E4EA}' +
        '.v370mbdate{font-size:11.5px;font-weight:800;color:#FFD43B}' +
        'html:not([data-theme="dark"]) .v370mbdate{color:#8A6D00}' +
        '.v370mbcity{font-size:12.5px;font-weight:800;color:#BAC2CF}' +
        'html:not([data-theme="dark"]) .v370mbcity{color:#474E5C}' +
        '.v370mbtext{font-size:14.5px;font-weight:800;margin:2px 0;line-height:1.35;word-break:break-word}' +
        '.v370mbnick{font-size:11px;font-weight:600;color:#8C95A6}' +
        '.v370mbreadonly{display:flex;align-items:center;justify-content:center;height:44px;border-radius:12px;border:1px dashed #3B4354;font-size:14px;font-weight:800;color:#BAC2CF}' +
        'html:not([data-theme="dark"]) .v370mbreadonly{border-color:#CFD3DB;color:#474E5C}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  function closeChooser() { var c = el('v370MeetChooser'); if (c) c.hidden = true; }
  function ensureChooser() {
    injectCss();
    var c = el('v370MeetChooser'); if (c) return c;
    c = document.createElement('div'); c.id = 'v370MeetChooser'; c.hidden = true;
    c.setAttribute('role', 'dialog'); c.setAttribute('aria-modal', 'true'); c.setAttribute('aria-label', t('chooserTitle'));
    c.innerHTML = '<div class="v370mcard" role="document">' +
      '<div class="v370mhead"><b>' + esc(t('chooserTitle')) + '</b><button type="button" class="v370mx" id="v370McClose" aria-label="' + esc(t('close')) + '">✕</button></div>' +
      '<p class="v370mlead">' + esc(t('chooserLead')) + '</p>' +
      '<button type="button" class="v370msec" id="v370McMeet" data-v370="meet"><b>' + esc(t('secMeetTtl')) + '</b><small>' + esc(t('secMeetDesc')) + '</small></button>' +
      '<button type="button" class="v370msec" id="v370McFlash" data-v370="flash"><b>' + esc(t('secFlashTtl')) + '</b><small>' + esc(t('secFlashDesc')) + '</small></button>' +
      '</div>';
    document.body.appendChild(c);
    c.addEventListener('click', function (ev) {
      try {
        if (ev && ev.target === c) { closeChooser(); return; }
        var b = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v370],#v370McClose') : null;
        if (!b) return;
        ev.preventDefault(); ev.stopPropagation();
        if (b.id === 'v370McClose') { closeChooser(); return; }
        var kind = b.getAttribute('data-v370');
        closeChooser();
        if (kind === 'meet') { openBoard(); return; }
        if (kind === 'flash') { goFlash(); return; }
      } catch (e) { }
    }, false);
    return c;
  }
  function openChooser() {
    var c = ensureChooser();
    try { var mt = c.querySelector('#v370McMeet'), fl = c.querySelector('#v370McFlash'); if (mt) mt.querySelector('b').textContent = t('secMeetTtl'); } catch (e0) { }
    try {
      c.setAttribute('aria-label', t('chooserTitle'));
      c.querySelector('.v370mhead b').textContent = t('chooserTitle');
      c.querySelector('.v370mlead').textContent = t('chooserLead');
      var m = c.querySelector('#v370McMeet'), f = c.querySelector('#v370McFlash');
      if (m) m.innerHTML = '<b>' + esc(t('secMeetTtl')) + '</b><small>' + esc(t('secMeetDesc')) + '</small>';
      if (f) f.innerHTML = '<b>' + esc(t('secFlashTtl')) + '</b><small>' + esc(t('secFlashDesc')) + '</small>';
    } catch (e1) { }
    c.hidden = false;
    return true;
  }
  /* ⚡ 번개 — BeeChat 단체방 탭의 「동행·번개방」으로 */
  function goFlash() {
    var city = '';
    try { var o = JSON.parse(localStorage.getItem('jb310_meet_ticket_v1') || 'null'); if (o && o.city && Number(o.exp) > Date.now()) city = String(o.city); } catch (eT) { }
    try { localStorage.setItem('jb366_groups_tab_v1', 'meet'); } catch (e0) { }
    try {
      if (window.jb348Meet && typeof window.jb348Meet.openGroups === 'function') { window.jb348Meet.openGroups(city ? { city: city } : {}); return true; }
      if (typeof window.jbOpenMessenger === 'function') { window.jbOpenMessenger({ tab: 'groups' }); return true; }
    } catch (e1) { }
    try { if (window.jbOpenMessenger) window.jbOpenMessenger({ tab: 'groups' }); } catch (e2) { }
    return false;
  }

  /* =====================================================================
     🤝 동행 게시글 보드 (#v370MeetBoard)
     ===================================================================== */
  var S = { items: [], src: '', loading: false, note: '' };

  function localPosts() {
    try { var a = JSON.parse(localStorage.getItem(LS_POSTS) || '[]'); return Array.isArray(a) ? a : []; } catch (e) { return []; }
  }
  function saveLocalPosts(arr) { try { localStorage.setItem(LS_POSTS, JSON.stringify((arr || []).slice(0, 100))); } catch (e) { } }
  function uid16() {
    try {
      if (window.jb276 && typeof window.jb276.ensureUid === 'function') { var u = String(window.jb276.ensureUid() || ''); if (u) return u; }
    } catch (e0) { }
    var s = ''; try { s = String(localStorage.getItem('jb276_comm_uid_v1') || ''); } catch (e1) { }
    if (s) return s;
    var h = ''; for (var i = 0; i < 16; i++) h += Math.floor(Math.random() * 16).toString(16);
    try { localStorage.setItem('jb276_comm_uid_v1', h); } catch (e2) { }
    return h;
  }
  function nickNow() {
    try { if (window.jb276 && typeof window.jb276.nickLoad === 'function') { var n = String(window.jb276.nickLoad() || ''); if (n) return n; } } catch (e0) { }
    try { return String(localStorage.getItem('jb276_comm_nick_v1') || '') || '여행꿀벌'; } catch (e1) { return '여행꿀벌'; }
  }
  function commHeaders(url, extra) {
    var h = extra || { 'Accept': 'application/json' };
    try { if (typeof window.jb283WorkerHeaders === 'function') h = window.jb283WorkerHeaders(url, h); } catch (e) { }
    return h;
  }
  function normPost(it) {
    it = it || {};
    var from = String(it.from || ''), to = String(it.to || ''), days = Number(it.days || 0);
    var city = String(it.city || '').trim(), text = String(it.title || it.text || '').trim();
    if (!from && it.room) { var ds = String(it.room).match(/\d{4}-\d{2}-\d{2}/g); if (ds && ds.length) { from = ds[0]; to = ds[1] || ds[0]; } }
    if (from && !/^\d{4}-\d{2}-\d{2}$/.test(from)) from = '';
    if (from && !to) to = addDaysStr(from, Math.max(1, days || 1) - 1);
    if (from && to && (!days || days < 1)) days = Math.max(1, daysBetween(from, to));
    return { id: String(it.id || ''), from: from, to: to || from, days: days || 1, city: city, text: text, nick: String(it.nick || ''), at: Number(it.at) || Date.now(),
      ah: String(it.ah || ''), acctId: String(it.acctId || ''), authorHandle: String(it.authorHandle || it.handle || ''), authorAvatar: it.authorAvatar || it.avatar || null, verified: !!it.verified, authMode: String(it.authMode || '') };
  }
  function mergePosts(srv) {
    var loc = localPosts(), out = (srv || []).slice(), seen = {};
    for (var i = 0; i < out.length; i++) seen[out[i].id] = 1;
    for (var j = 0; j < loc.length; j++) { if (loc[j] && loc[j].id && !seen[loc[j].id]) out.push(loc[j]); }
    out.sort(function (a, b) { return (Number(b.at) || 0) - (Number(a.at) || 0); });
    return out;
  }
  function postItemHtml(p) {
    var dateTxt = p.from ? (p.from + (p.to && p.to !== p.from ? ' ~ ' + shortDate(p.to) : '')) : '';
    var dTxt = p.days > 1 ? t('daysUnit', { n: p.days }) : (p.from ? t('dayUnit1') : '');
    return '<div class="v370mbitem" data-id="' + esc(p.id) + '">' +
      (dateTxt ? '<span class="v370mbdate">📅 ' + esc(dateTxt) + (dTxt ? ' · ' + esc(dTxt) : '') + '</span>' : '') +
      (p.city ? '<span class="v370mbcity">📍 ' + esc(p.city) + '</span>' : '') +
      '<p class="v370mbtext">' + esc(p.text) + '</p>' +
      '<span class="v370mbnick">' + esc(p.nick || '') + (p.authorHandle ? ' · @' + esc(p.authorHandle) : '') + '</span></div>';
  }
  function paintList() {
    var box = el('v370MbList'); if (!box) return;
    var note = el('v370MbNote');
    if (note) note.textContent = S.note || '';
    if (S.loading && !S.items.length) { box.innerHTML = '<div class="v370mbempty">' + esc(t('loading')) + '</div>'; return; }
    if (!S.items.length) { box.innerHTML = '<div class="v370mbempty">' + esc(t('emptyList')) + '</div>'; return; }
    var h = ''; for (var i = 0; i < S.items.length; i++) h += postItemHtml(S.items[i]);
    box.innerHTML = h;
  }
  function loadPosts() {
    S.loading = true; paintList();
    var url = COMM + '/posts?kind=' + encodeURIComponent(MEET_KIND) + '&uid=' + encodeURIComponent(uid16());
    if (typeof fetch !== 'function') { S.items = mergePosts([]); S.src = 'local'; S.loading = false; paintList(); return; }
    fetch(url, { method: 'GET', headers: commHeaders(url) }).then(function (r) {
      return r.text().then(function (tx) { var j = null; try { j = tx ? JSON.parse(tx) : null; } catch (e) { j = null; } return { ok: r.ok, status: r.status, j: j }; });
    }).then(function (res) {
      S.loading = false;
      var arr = [];
      if (res && res.ok && res.j && res.j.ok && Array.isArray(res.j.items)) { arr = res.j.items.map(normPost); S.src = 'server'; S.note = ''; }
      else { S.src = 'local'; S.note = t('localNote'); }
      S.items = mergePosts(arr);
      paintList();
    }).catch(function () {
      S.loading = false; S.src = 'local'; S.note = t('localNote');
      S.items = mergePosts([]); paintList();
    });
  }
  function updateTo() {
    var from = el('v370MbFrom'), days = el('v370MbDays'), to = el('v370MbTo');
    var n = Math.max(1, Math.min(60, parseInt((days && days.value) || '1', 10) || 1));
    if (to) to.value = from && from.value ? addDaysStr(from.value, n - 1) : '';
  }
  function submitPost() {
    var from = el('v370MbFrom'), daysEl = el('v370MbDays'), to = el('v370MbTo'), cityEl = el('v370MbWhere'), textEl = el('v370MbText');
    var fromV = String((from && from.value) || '').trim();
    var daysN = parseInt((daysEl && daysEl.value) || '1', 10);
    var cityV = String((cityEl && cityEl.value) || '').replace(/\s+/g, ' ').trim();
    var textV = String((textEl && textEl.value) || '').replace(/\s+/g, ' ').trim();
    if (!fromV) { toast(t('needFrom')); return; }
    if (!(daysN >= 1 && daysN <= 60)) { toast(t('badDays')); return; }
    if (!cityV) { toast(t('needWhere')); return; }
    if (textV.length < 2) { toast(t('needText')); return; }
    if (textV.length > 80) textV = textV.slice(0, 80);
    var toV = addDaysStr(fromV, daysN - 1);
    var uid = uid16(), nick = nickNow();
    var payload = { uid: uid, nick: nick, kind: MEET_KIND, city: cityV.slice(0, 40), room: (fromV + '~' + toV).slice(0, 40), title: textV, body: textV, from: fromV, to: toV, days: daysN };
    function localAdd(errNote) {
      var lp = { id: 'lm_' + Date.now().toString(36) + Math.floor(Math.random() * 999).toString(16), from: fromV, to: toV, days: daysN, city: cityV.slice(0, 40), text: textV, nick: nick, at: Date.now(), ah: (window.jb276 && jb276.ah) ? String(jb276.ah(uid) || '') : '', acctId: '', local: true };
      var arr = localPosts(); arr.unshift(lp); saveLocalPosts(arr);
      S.items = mergePosts(S.src === 'server' ? S.items.filter(function (x) { return !x.local; }) : []);
      S.src = S.src === 'server' ? 'server' : 'local';
      if (S.src === 'local') S.note = t('localNote');
      paintList();
      if (textEl) textEl.value = '';
      toast(errNote || t('postedLocal'));
    }
    var btn = el('v370MbPost'); if (btn) btn.disabled = true;
    function done() { if (btn) btn.disabled = false; }
    var url = COMM + '/posts';
    if (typeof fetch !== 'function') { localAdd(); done(); return; }
    var hdr = commHeaders(url, { 'Content-Type': 'application/json', 'Accept': 'application/json' });
    fetch(url, { method: 'POST', headers: hdr, body: JSON.stringify(payload) }).then(function (r) {
      return r.text().then(function (tx) { var j = null; try { j = tx ? JSON.parse(tx) : null; } catch (e) { j = null; } return { ok: r.ok, status: r.status, j: j }; });
    }).then(function (res) {
      done();
      var j = res && res.j;
      if (res && res.ok && j && j.ok) {
        var item = j.item ? normPost(j.item) : normPost(payload);
        if (S.src !== 'server') { S.src = 'server'; S.note = ''; }
        S.items = mergePosts([item].concat(S.items.filter(function (x) { return x.local; })));
        paintList(); if (textEl) textEl.value = '';
        toast(t('posted'));
        return;
      }
      var err = (j && j.error) || '';
      if (err === 'daily_limit') { toast(t('dailyLimit')); return; }
      if (err === 'filtered' || err === 'pii' || err === 'ad') { toast(lang() === 'ko' ? '쓸 수 없는 표현이나 개인정보·광고가 들어 있어요' : 'This text is not allowed (personal info or ads)'); return; }
      /* 워커가 아직 kind:'meet' 를 모르면(bad_kind) 이 기기에 저장 */
      localAdd();
    }).catch(function () { done(); localAdd(); });
  }
  function closeBoard() { var b = el('v370MeetBoard'); if (b) b.hidden = true; }
  function openBoard() {
    injectCss();
    var b = el('v370MeetBoard');
    if (!b) {
      b = document.createElement('div'); b.id = 'v370MeetBoard'; b.hidden = true;
      b.setAttribute('role', 'dialog'); b.setAttribute('aria-modal', 'true');
      b.innerHTML = '<div class="v370mcard" role="document">' +
        '<div class="v370mhead"><b id="v370MbTitle"></b><button type="button" class="v370mx" id="v370MbClose" aria-label="close">✕</button></div>' +
        '<p class="v370mlead" id="v370MbLead"></p>' +
        '<div class="v370mbrow">' +
          '<div class="v370mf"><label for="v370MbFrom" id="v370MbFromL"></label><input id="v370MbFrom" type="date"></div>' +
          '<div class="v370mf" style="flex:0 0 82px"><label for="v370MbDays" id="v370MbDaysL"></label><input id="v370MbDays" type="number" inputmode="numeric" min="1" max="60" value="1"></div>' +
          '<div class="v370mf"><label for="v370MbTo" id="v370MbToL"></label><input id="v370MbTo" type="text" readonly></div>' +
        '</div>' +
        '<div class="v370mf" style="margin-bottom:8px"><label for="v370MbWhere" id="v370MbWhereL"></label><input id="v370MbWhere" type="text" maxlength="40" autocomplete="off"></div>' +
        '<div class="v370mf" style="margin-bottom:10px"><label for="v370MbText" id="v370MbTextL"></label><input id="v370MbText" type="text" maxlength="80" autocomplete="off"></div>' +
        '<button type="button" class="v370mbpost" id="v370MbPost"></button>' +
        '<p class="v370mbnote" id="v370MbNote"></p>' +
        '<div class="v370mblist" id="v370MbList"></div>' +
        '</div>';
      document.body.appendChild(b);
      b.addEventListener('click', function (ev) {
        try {
          if (ev && ev.target === b) { closeBoard(); return; }
          var id = ev && ev.target && ev.target.id;
          if (id === 'v370MbClose') { ev.preventDefault(); closeBoard(); return; }
          if (id === 'v370MbPost') { ev.preventDefault(); submitPost(); return; }
        } catch (e) { }
      }, false);
      b.addEventListener('input', function (ev) {
        try { var id = ev && ev.target && ev.target.id; if (id === 'v370MbFrom' || id === 'v370MbDays') updateTo(); } catch (e) { }
      }, false);
      b.addEventListener('change', function (ev) {
        try { var id = ev && ev.target && ev.target.id; if (id === 'v370MbFrom' || id === 'v370MbDays') updateTo(); } catch (e) { }
      }, false);
    }
    /* 문구를 지금 언어로 */
    try {
      el('v370MbTitle').textContent = t('boardTitle');
      el('v370MbLead').textContent = t('boardLead');
      el('v370MbFromL').textContent = t('lblFrom');
      el('v370MbDaysL').textContent = t('lblDays');
      el('v370MbToL').textContent = t('lblTo');
      el('v370MbWhereL').textContent = t('lblWhere');
      el('v370MbTextL').textContent = t('lblText');
      el('v370MbWhere').setAttribute('placeholder', t('phWhere'));
      el('v370MbText').setAttribute('placeholder', t('phText'));
      el('v370MbPost').textContent = t('postBtn');
      el('v370MbClose').setAttribute('aria-label', t('close'));
      b.setAttribute('aria-label', t('boardTitle'));
      var f = el('v370MbFrom');
      if (f && !f.value) f.value = todayStr();
      var w = el('v370MbWhere');
      if (w && !w.value) {
        var city = '';
        try {
          if (window.jb348Meet && typeof window.jb348Meet.getCity === 'function' && window.jb348Meet.cityName) city = String(window.jb348Meet.cityName(window.jb348Meet.getCity()) || '');
        } catch (eC) { }
        try { if (!city && window.v291 && typeof window.v291.commFilterCity === 'function') city = String(window.v291.commFilterCity() || ''); } catch (eC2) { }
        if (city) w.value = city;
      }
      updateTo();
    } catch (eL) { }
    b.hidden = false;
    S.items = []; paintList(); loadPosts();
    return true;
  }

  /* ---- 뒤로가기(폰 ◀) — 열려 있으면 먼저 닫는다: window.jb370Meet.handleBack ---- */
  function handleBack() {
    var b = el('v370MeetBoard'); if (b && !b.hidden) { closeBoard(); return true; }
    var c = el('v370MeetChooser'); if (c && !c.hidden) { closeChooser(); return true; }
    return false;
  }

  /* ---- 초기화: 헤더 래핑 + 로드 후에도 한 번 더 ---- */
  function init() {
    try { injectCss(); } catch (e0) { }
    try { wrapWorkerHeaders(); } catch (e1) { }
    try { setTimeout(wrapWorkerHeaders, 900); setTimeout(wrapWorkerHeaders, 2500); } catch (e2) { }
    try {
      document.addEventListener('keydown', function (ev) {
        if (ev && (ev.key === 'Escape' || ev.keyCode === 27)) { try { handleBack(); } catch (e0) { } }
      }, false);
    } catch (e3) { }
  }
  try {
    if (typeof window !== 'undefined') {
      window.jb370Meet = {
        version: VERSION, openChooser: openChooser, closeChooser: closeChooser, openBoard: openBoard, closeBoard: closeBoard,
        goFlash: goFlash, handleBack: handleBack, flashWindow: flashWindow, wrapWorkerHeaders: wrapWorkerHeaders,
        loadPosts: loadPosts, submitPost: submitPost, todayStr: todayStr, addDaysStr: addDaysStr, daysBetween: daysBetween,
        normPost: normPost, t: t, T: T, COMM: COMM, MEET_KIND: MEET_KIND, state: function () { return S; }
      };
    }
  } catch (eW) { }
  try {
    if (typeof document === 'undefined') { /* 단독 검사 */ }
    else if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, false);
    else init();
  } catch (eI) { }
})();
