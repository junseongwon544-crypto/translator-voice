/* =====================================================================
   v348 🤝 동행·번개 × BeeChat 완전 통합 — modules/v348-meet.js
   ---------------------------------------------------------------------
   · 커뮤니티의 🤝 동행·번개 아이콘(#v276IcoMeet)은 그대로 두고, 누르면
     BeeChat(jbOpenMessenger)의 단체방 탭(groups)이 바로 열린다.
     (v310 GPS 24시간 입장권 → v306 meetOpen 훅을 가로채 BeeChat 으로 보낸다)
   · chat.html 의 동행·번개 기능(도시 선택 · 방 개설/참여 · 방 목록 · 실시간 대화 ·
     안전 확인 · 프로필/아바타 · 신고/차단 · 방 닫기)을 BeeChat 단체방 탭 안으로 흡수.
   · 통합 방에도 BeeChat 기능: 자동번역 ON/OFF(v347-beechat 과 같은 저장키·같은 번역기),
     알림 소리/진동/무음(jb_ch3_notify_mode), 프로필·아바타, 운영자 삭제(X-JB-Admin-Key).
   · 서버 API 는 기존 워커 엔드포인트(/meet/status · /meet/rooms · /meet/rooms/:id/ws …) 그대로.
   · chat.html 은 남겨 두되, 열리면 BeeChat 으로 안내/이동한다(chat.html 안내 스크립트).
   · ch3-messenger.js render() 끝에서 window.jb348Meet.afterRender() 를 호출한다.
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb348Meet) return;

  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var WORKER_DEF = 'https://june-bee-ai.junseongwon544.workers.dev';
  var LS_UID = 'jb_meet_uid_v1', LS_NICK = 'jb_meet_nick_v1', LS_GEN = 'jb_meet_gender_v1', LS_AV = 'jb_meet_avatar_v1';
  var LS_CITY = 'jb_meet_city_v1', LS_BLK = 'jb_meet_blocks_v1', LS_ACK = 'jb_meet_ack_rooms_v1', LS_MUTE = 'jb348_meet_muted_v1';
  var LS_NOTIFY = 'jb_ch3_notify_mode';
  var NG = /^https:\/\/[^\s"'<>]{8,500}$/i, DA = /^data:image\/(?:jpeg|jpg|png|webp);base64,[A-Za-z0-9+/]+={0,2}$/;

  function worker() {
    try { if (window.JB348_WORKER) return String(window.JB348_WORKER).replace(/\/+$/, ''); } catch (e0) {}
    try { if (window.JB347_WORKER) return String(window.JB347_WORKER).replace(/\/+$/, ''); } catch (e1) {}
    return WORKER_DEF;
  }
  function normLang(v) {
    var l = String(v || '').toLowerCase().split(/[-_]/)[0];
    if (l === 'kr') l = 'ko';
    if (LANGS.indexOf(l) < 0) return '';
    return l;
  }
  function lang() {
    /* v347-beechat 과 같은 우선순위 — JB_LANG(앱 언어) → 문서 lang → 저장 언어 → ch3 상태 */
    try { if (window.JB_LANG) { var c = normLang(window.JB_LANG); if (c) return c; } } catch (e0) {}
    try { var d = document.documentElement && document.documentElement.lang; var e = normLang(d); if (e) return e; } catch (e1) {}
    try { var s = localStorage.getItem('ui_lang_v1') || localStorage.getItem('jb_lang'); var b = normLang(s); if (b) return b; } catch (e2) {}
    try { var st = window.JB_CH3_MESSENGER && window.JB_CH3_MESSENGER.getState ? window.JB_CH3_MESSENGER.getState() : null; if (st && st.lang) { var a = normLang(st.lang); if (a) return a; } } catch (e3) {}
    return 'ko';
  }
  function t(k, vars) {
    var row = T[k];
    var s = row ? String(row[lang()] || row.en || row.ko || k) : k;
    if (vars) { for (var x in vars) { if (Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function esc(v) {
    return String(v == null ? '' : v).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }
  function byId(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function closest(n, sel) { try { return n && n.closest ? n.closest(sel) : null; } catch (e) { return null; } }
  function lsGet(k) { try { return localStorage.getItem(k) || ''; } catch (e) { return ''; } }
  function lsSet(k, v) { try { if (v) localStorage.setItem(k, v); else localStorage.removeItem(k); } catch (e) {} }
  function lsJson(k, def) { try { var a = JSON.parse(lsGet(k) || 'null'); return a == null ? def : a; } catch (e) { return def; } }
  function ch3state() { try { return (window.JB_CH3_MESSENGER && window.JB_CH3_MESSENGER.getState) ? window.JB_CH3_MESSENGER.getState() : null; } catch (e) { return null; } }
  function toast(msg) {
    try {
      var te = byId('ch3Toast');
      if (te) { te.textContent = String(msg || ''); te.classList.add('show'); try { clearTimeout(window.__v348ToastT); } catch (e0) {} window.__v348ToastT = setTimeout(function () { try { te.classList.remove('show'); } catch (e1) {} }, 2600); return; }
    } catch (e2) {}
    try { if (typeof window.v234Toast === 'function') window.v234Toast(msg); } catch (e3) {}
  }

  /* ------------------------------------------------------------------ *
   *  I18N (7개 국어 · 비한국어에 한글 0건)
   * ------------------------------------------------------------------ */
  var T = {
    cityPick: { ko: '도시 선택', en: 'Choose a city', ja: '都市を選ぶ', zh: '选择城市', th: 'เลือกเมือง', vi: 'Chọn thành phố', es: 'Elegir ciudad', ru:'Выберите город' },
    cityGeo: { ko: '📍 내 위치로 찾기', en: '📍 Find my city', ja: '📍 現在地から探す', zh: '📍 用我的位置查找', th: '📍 หาเมืองจากตำแหน่งฉัน', vi: '📍 Tìm theo vị trí của tôi', es: '📍 Buscar por mi ubicación', ru:'📍Найди мой город' },
    cityLocating: { ko: '📍 현재 도시 확인 중…', en: '📍 Checking your city…', ja: '📍 現在の都市を確認中…', zh: '📍 正在确认当前城市…', th: '📍 กำลังตรวจสอบเมืองปัจจุบัน…', vi: '📍 Đang kiểm tra thành phố…', es: '📍 Comprobando tu ciudad…', ru:'📍 Проверяем ваш город…' },
    cityUnknown: { ko: '📍 도시를 확인할 수 없어요 — 도시를 골라 주세요', en: '📍 Could not confirm your city — please choose one', ja: '📍 都市を確認できません — 都市を選んでください', zh: '📍 无法确认当前城市 — 请选择城市', th: '📍 ไม่พบเมืองปัจจุบัน — โปรดเลือกเมือง', vi: '📍 Không xác định được thành phố — hãy chọn thành phố', es: '📍 No se pudo confirmar tu ciudad — elige una', ru:'📍 Не удалось подтвердить ваш город — выберите его.' },
    refresh: { ko: '🔄 새로고침', en: '🔄 Refresh', ja: '🔄 更新', zh: '🔄 刷新', th: '🔄 รีเฟรช', vi: '🔄 Làm mới', es: '🔄 Actualizar', ru:'🔄 Обновить' },
    create: { ko: '＋ 방 만들기', en: '＋ Create room', ja: '＋ 部屋を作る', zh: '＋ 创建房间', th: '＋ สร้างห้อง', vi: '＋ Tạo phòng', es: '＋ Crear sala', ru:'＋ Создать комнату' },
    kindAll: { ko: '전체', en: 'All', ja: 'すべて', zh: '全部', th: 'ทั้งหมด', vi: 'Tất cả', es: 'Todo', ru:'Все' },
    kindMeet: { ko: '🤝 동행', en: '🤝 Meetup', ja: '🤝 同行', zh: '🤝 同行', th: '🤝 เดินทางด้วยกัน', vi: '🤝 Đồng hành', es: '🤝 Compañero', ru:'🤝 Встреча' },
    kindFlash: { ko: '⚡ 번개', en: '⚡ Flash', ja: '⚡ フラッシュ', zh: '⚡ 快闪', th: '⚡ ด่วน', vi: '⚡ Nhanh', es: '⚡ Quedada', ru:'⚡ Флэш' },
    rule: { ko: '⚠️ 전화번호·카톡·계좌 금지 · 사람 많은 공공장소에서 만나세요', en: '⚠️ No phone numbers, KakaoTalk or bank accounts · meet in busy public places', ja: '⚠️ 電話番号・KakaoTalk・口座は禁止 · 人の多い公共の場所で会いましょう', zh: '⚠️ 禁止电话号码、KakaoTalk、银行账号 · 请在人多公共场所见面', th: '⚠️ ห้ามใส่เบอร์โทร · KakaoTalk · เลขบัญชี · นัดพบในที่สาธารณะที่มีคนเยอะ', vi: '⚠️ Không ghi số điện thoại, KakaoTalk hay số tài khoản · hãy gặp ở nơi công cộng đông người', es: '⚠️ Nada de teléfonos, KakaoTalk ni cuentas bancarias · queda en lugares públicos concurridos', ru:'⚠️ Никаких номеров телефонов, KakaoTalk или банковских счетов · встречайтесь в оживленных общественных местах.' },
    ttl: { ko: '번개 방은 48시간 뒤 자동 삭제돼요 · 동행 방은 여행 종료 다음 날 자동 삭제돼요', en: 'Flash rooms delete after 48 hours · meetup rooms delete the day after the trip ends', ja: 'フラッシュ部屋は48時間後に自動削除 · 同行部屋は旅行終了の翌日に自動削除されます', zh: '闪约房48小时后自动删除 · 同行房在旅行结束次日自动删除', th: 'ห้องนัดด่วนลบอัตโนมัติหลัง 48 ชั่วโมง · ห้องเดินทางด้วยกันลบในวันถัดจากวันสิ้นสุดทริป', vi: 'Phòng nhanh tự xóa sau 48 giờ · Phòng đồng hành tự xóa vào ngày sau khi kết thúc chuyến đi', es: 'Las salas exprés se borran a las 48 horas · las salas de compañeros, el día siguiente al viaje', ru:'Flash-комнаты удаляются через 48 часов · комнаты для встреч удаляются на следующий день после окончания поездки' },
    ttlFlash: { ko: '번개 방은 48시간 뒤 자동 삭제돼요', en: 'Flash rooms delete automatically after 48 hours', ja: 'フラッシュ部屋は48時間後に自動削除されます', zh: '闪约房48小时后自动删除', th: 'ห้องนัดด่วนถูกลบอัตโนมัติหลัง 48 ชั่วโมง', vi: 'Phòng nhanh tự động xóa sau 48 giờ', es: 'Las salas exprés se borran solas a las 48 horas', ru:'Флеш-комнаты автоматически удаляются через 48 часов.' },
    ttlMeet: { ko: '동행 방은 여행 종료 다음 날 자동 삭제돼요', en: 'Meetup rooms delete automatically the day after the trip ends', ja: '同行部屋は旅行終了の翌日に自動削除されます', zh: '同行房在旅行结束次日自动删除', th: 'ห้องเดินทางด้วยกันจะถูกลบอัตโนมัติในวันถัดจากวันสิ้นสุดทริป', vi: 'Phòng đồng hành tự động xóa vào ngày sau khi kết thúc chuyến đi', es: 'Las salas de compañeros se borran solas el día siguiente al fin del viaje', ru:'Комнаты для встреч автоматически удаляются на следующий день после окончания поездки.' },
    loading: { ko: '불러오는 중…', en: 'Loading…', ja: '読み込み中…', zh: '加载中…', th: 'กำลังโหลด…', vi: 'Đang tải…', es: 'Cargando…', ru:'Загрузка…' },
    noRooms: { ko: '이 도시에 열린 방이 없어요 · 첫 방을 만들어 보세요!', en: 'No open rooms in this city yet · create the first!', ja: 'この都市に開いている部屋がありません · 最初の部屋を作りましょう！', zh: '这个城市还没有开放的房间 · 来创建第一个吧！', th: 'ยังไม่มีห้องที่เปิดในเมืองนี้ · สร้างห้องแรกเลย!', vi: 'Chưa có phòng nào mở ở thành phố này · hãy tạo phòng đầu tiên!', es: 'Aún no hay salas abiertas en esta ciudad · ¡crea la primera!', ru:'В этом городе пока нет свободных комнат · создайте первым!' },
    loadFail: { ko: '방 목록을 불러오지 못했어요 · 인터넷 연결을 확인해 주세요', en: 'Could not load rooms · check your internet connection', ja: '部屋を見つかりませんでした · インターネット接続を確認してください', zh: '无法加载房间列表 · 请检查网络连接', th: 'โหลดรายการห้องไม่สำเร็จ · โปรดตรวจสอบการเชื่อมต่ออินเทอร์เน็ต', vi: 'Không tải được danh sách phòng · hãy kiểm tra kết nối mạng', es: 'No se pudieron cargar las salas · comprueba tu conexión a internet', ru:'Не удалось загрузить комнаты · проверьте подключение к Интернету.' },
    leftH: { ko: '{h}시간', en: '{h}h', ja: '{h}時間', zh: '{h}小时', th: '{h} ชม.', vi: '{h} giờ', es: '{h} h', ru:'{h}ч' },
    leftM: { ko: '{m}분', en: '{m}m', ja: '{m}分', zh: '{m}分钟', th: '{m} นาที', vi: '{m} phút', es: '{m} min', ru:'{m}м' },
    leftShort: { ko: '⏳ {t} 뒤 삭제', en: '⏳ Deletes in {t}', ja: '⏳ あと{t}で削除', zh: '⏳ {t}后删除', th: '⏳ ลบใน {t}', vi: '⏳ Xóa sau {t}', es: '⏳ Borra en {t}', ru:'⏳ Удаляет через {t}' },
    online: { ko: '🟢 {n}명', en: '🟢 {n} online', ja: '🟢 {n}人', zh: '🟢 {n}人在线', th: '🟢 {n} คน', vi: '🟢 {n} người', es: '🟢 {n} en línea', ru:'🟢 {n} онлайн' },
    genderAll: { ko: '누구나', en: 'Anyone', ja: '誰でも', zh: '任何人', th: 'ทุกคน', vi: 'Mọi người', es: 'Todos', ru:'Любой' },
    genderFemale: { ko: '👩 여성만', en: '👩 Women only', ja: '👩 女性のみ', zh: '👩 仅女性', th: '👩 เฉพาะผู้หญิง', vi: '👩 Chỉ nữ', es: '👩 Solo mujeres', ru:'👩Только для женщин' },
    genderMale: { ko: '👨 남성만', en: '👨 Men only', ja: '👨 男性のみ', zh: '👨 仅男性', th: '👨 เฉพาะผู้ชาย', vi: '👨 Chỉ nam', es: '👨 Solo hombres', ru:'👨Только для мужчин' },
    genderFOnly: { ko: '여성 전용 방이에요', en: 'Women-only room', ja: '女性専用の部屋です', zh: '仅限女性的房间', th: 'ห้องสำหรับผู้หญิงเท่านั้น', vi: 'Phòng chỉ dành cho nữ', es: 'Sala solo para mujeres', ru:'Номер только для женщин' },
    genderMOnly: { ko: '남성 전용 방이에요', en: 'Men-only room', ja: '男性専用の部屋です', zh: '仅限男性的房间', th: 'ห้องสำหรับผู้ชายเท่านั้น', vi: 'Phòng chỉ dành cho nam', es: 'Sala solo para hombres', ru:'Комната только для мужчин' },
    /* v389 58-2 후속: 여성 전용 방 0원 검증 MVP — 규칙 동의 체크 + 입장 신청 → 방장 수락/거절 + 허위 기재 신고 안내 */
    gfRule: { ko: '여성 전용 방입니다. 나는 여성이며, 남성의 위장 입장·허위 기재는 신고·이용 제한될 수 있다는 규칙에 동의해요.', en: 'Women-only room. I am a woman and I agree that men pretending to be women or false information may be reported and restricted.', ja: '女性専用ルームです。私は女性であり、男性のなりすまし入室・虚偽の記載は通報・利用制限される場合があることに同意します。', zh: '这是女性专用房间。我确认自己是女性，并同意男性假扮进入或虚假填写可被举报并限制使用。', th: 'ห้องสำหรับผู้หญิงเท่านั้น ฉันเป็นผู้หญิงและยอมรับว่าการให้ชายแอบอ้างเข้าหรือกรอกข้อมูลเท็จอาจถูก報告และถูกจำกัดการใช้งาน', vi: 'Phòng chỉ dành cho nữ. Tôi là nữ và đồng ý rằng nam giới giả mạo vào phòng hoặc khai thông tin sai có thể bị báo cáo và hạn chế sử dụng.', es: 'Sala solo para mujeres. Soy mujer y acepto que un hombre que se haga pasar por mujer o dé información falsa puede ser reportado y restringido.', ru:'Комната только для женщин. Я женщина и согласна с тем, что о мужчинах, выдающих себя за женщин или предоставляющих ложную информацию, можно сообщать и ограничивать ее.' },
    gfRuleNeed: { ko: '여성 전용 방 규칙에 먼저 동의해 주세요', en: 'Please agree to the women-only room rules first', ja: '女性専用ルームのルールに先に同意してください', zh: '请先同意女性专用房间的规则', th: 'โปรดยอมรับกฎห้องสำหรับผู้หญิงก่อน', vi: 'Hãy đồng ý quy tắc phòng chỉ dành cho nữ trước', es: 'Acepta primero las reglas de la sala solo para mujeres', ru:'Пожалуйста, сначала согласитесь с правилами проживания в номерах только для женщин.' },
    gfEntryTitle: { ko: '여성 전용 방 입장', en: 'Enter women-only room', ja: '女性専用ルームに参加', zh: '进入女性专用房间', th: 'เข้าห้องสำหรับผู้หญิง', vi: 'Vào phòng chỉ dành cho nữ', es: 'Entrar a sala solo para mujeres', ru:'Войти в комнату только для женщин' },
    gfEntryAgree: { ko: '나는 여성이며, 위장·허위 기재는 신고될 수 있음을 확인하고 규칙에 동의해요', en: 'I confirm I am a woman and agree that impersonation or false information may be reported', ja: '私は女性であり、なりすまし・虚偽記載は通報される場合があることを確認してルールに同意します', zh: '我确认自己是女性，并同意假扮或虚假填写可被举报', th: 'ฉันยืนยันว่าเป็นผู้หญิงและยอมรับว่าการแอบอ้างหรือข้อมูลเท็จอาจถูก報告ได้', vi: 'Tôi xác nhận mình là nữ và đồng ý việc giả mạo hoặc khai sai có thể bị báo cáo', es: 'Confirmo que soy mujer y acepto que la suplantación o la información falsa puede ser reportada', ru:'Я подтверждаю, что я женщина, и согласен с тем, что может быть сообщено о выдаче себя за другое лицо или ложной информации.' },
    gfOnlyWomen: { ko: '여성 전용 방이에요 · 프로필의 성별이 여성으로 되어 있어야 입장 신청할 수 있어요', en: 'Women-only room · your profile gender must be set to female to request entry', ja: '女性専用ルームです · プロフィールの性別を女性に設定している必要があります', zh: '仅限女性的房间 · 个人资料性别需设为女性才能申请进入', th: 'ห้องสำหรับผู้หญิงเท่านั้น · โปรไฟล์ต้องระบุเพศหญิงจึงจะขอเข้าห้องได้', vi: 'Phòng chỉ dành cho nữ · hồ sơ của bạn phải đặt giới tính nữ mới xin vào được', es: 'Sala solo para mujeres · tu perfil debe tener género femenino para solicitar entrada', ru:'Комната только для женщин · для запроса входа в вашем профиле должен быть указан женский пол' },
    gfReport: { ko: '허위 기재 신고 안내 · 남성이 여성으로 위장해 입장한 것으로 보이면 상대 아바타를 길게 눌러 🚩 신고하면 운영자가 확인해 이용을 제한해요. 신고 내용은 비공개로 처리돼요.', en: 'Report notice · If a man appears to have entered as a woman, long-press the avatar and tap 🚩 Report; operators review it and restrict use. Reports stay private.', ja: '虚偽報告のご案内 · 男性が女性を装って入室したと思われる場合は、アバターを長押しして🚩通報すると運営者が確認して利用制限します。', zh: '虚假填写举报说明 · 若发现有人假扮女性进入，长按对方头像点 🚩 举报，运营人员会核实并限制使用。', th: 'แจ้งเตือนการรายงานข้อมูลเท็จ · หากพบว่าชายแอบอ้างเป็นหญิงเข้ามา ให้กดค้างที่อวาตาร์แล้วแตะ 🚩 รายงาน ผู้ดูแลจะตรวจสอบและจำกัดการใช้งาน', vi: 'Hướng dẫn báo cáo · Nếu thấy nam giới giả làm nữ vào phòng, hãy nhấn giữ ảnh đại diện và bấm 🚩 Báo cáo để quản trị viên kiểm tra và hạn chế.', es: 'Aviso de reporte · Si un hombre parece haber entrado como mujer, mantén pulsado el avatar y toca 🚩 Reportar; los operadores lo revisan y restringen el uso.', ru:'Уведомление о сообщении · Если кажется, что мужчина вошел как женщина, нажмите и удерживайте аватар и нажмите 🚩 Пожаловаться; операторы проверяют его и ограничивают использование. Отчеты остаются конфиденциальными.' },
    gfReqBtn: { ko: '입장 신청', en: 'Request to enter', ja: '参加申請', zh: '申请进入', th: 'ขอเข้าห้อง', vi: 'Xin vào phòng', es: 'Solicitar entrada', ru:'Запрос на вход' },
    gfWaitTitle: { ko: '입장 신청 완료', en: 'Entry requested', ja: '参加申請を送信しました', zh: '已提交进入申请', th: 'ส่งคำขอเข้าห้องแล้ว', vi: 'Đã gửi yêu cầu vào phòng', es: 'Solicitud enviada', ru:'Запрошена запись' },
    gfWaitMsg: { ko: '방장에게 입장 신청을 보냈어요 · 방장이 수락하면 입장할 수 있어요. 수락 확인을 누르면 바로 확인해요.', en: 'Sent your entry request to the host · you can enter once the host accepts. Tap Check to refresh.', ja: '主催者に参加申請を送りました · 承認されると入室できます。「承認を確認」を押すとすぐ確認します。', zh: '已向房主发送进入申请 · 房主接受后即可进入。点「查看是否接受」可立即确认。', th: 'ส่งคำขอเข้าห้องถึงเจ้าของห้องแล้ว · เมื่อเจ้าของห้องยอมรับจะเข้าห้องได้ กดตรวจสอบเพื่ออัปเดต', vi: 'Đã gửi yêu cầu đến chủ phòng · chủ phòng chấp nhận là vào được. Bấm kiểm tra để xem ngay.', es: 'Enviaste la solicitud al anfitrión · podrás entrar cuando la acepte. Toca Comprobar para ver si ya la aceptó.', ru:'Отправили хозяину запрос на участие · Вы сможете войти, как только хозяин примет. Нажмите «Проверить», чтобы обновить.' },
    gfCancelReq: { ko: '신청 취소', en: 'Cancel request', ja: '申請を取り下げる', zh: '取消申请', th: 'ยกเลิกคำขอ', vi: 'Hủy yêu cầu', es: 'Cancelar solicitud', ru:'Отменить запрос' },
    gfCheck: { ko: '수락 확인', en: 'Check status', ja: '承認を確認', zh: '查看是否接受', th: 'ตรวจสอบสถานะ', vi: 'Kiểm tra trạng thái', es: 'Comprobar estado', ru:'Проверить статус' },
    gfRejected: { ko: '방장이 입장 신청을 거절했어요 · 다시 신청할 수 있어요', en: 'The host declined your entry request · you can request again', ja: '主催者が参加申請を拒否しました · もう一度申請できます', zh: '房主拒绝了进入申请 · 可以再次申请', th: 'เจ้าของห้องปฏิเสธคำขอ · สามารถขอใหม่ได้', vi: 'Chủ phòng đã từ chối · bạn có thể xin lại', es: 'El anfitrión rechazó tu solicitud · puedes solicitar de nuevo', ru:'Хозяин отклонил ваш запрос на участие · вы можете запросить еще раз' },
    gfReAgain: { ko: '다시 신청', en: 'Request again', ja: 'もう一度申請', zh: '再次申请', th: 'ขออีกครั้ง', vi: 'Xin lại', es: 'Solicitar de nuevo', ru:'Запросить еще раз' },
    gfHostTitle: { ko: '입장 신청 관리 (방장)', en: 'Entry requests (host)', ja: '参加申請の管理（主催者）', zh: '进入申请管理（房主）', th: 'จัดการคำขอเข้าห้อง (เจ้าของห้อง)', vi: 'Quản lý yêu cầu vào phòng (chủ phòng)', es: 'Solicitudes de entrada (anfitrión)', ru:'Запросы на вход (хост)' },
    gfHostNone: { ko: '아직 입장 신청이 없어요', en: 'No entry requests yet', ja: '参加申請はまだありません', zh: '还没有进入申请', th: 'ยังไม่มีคำขอเข้าห้อง', vi: 'Chưa có yêu cầu vào phòng', es: 'Aún no hay solicitudes', ru:'Заявок на участие пока нет' },
    gfApprove: { ko: '수락', en: 'Accept', ja: '承認', zh: '接受', th: 'ยอมรับ', vi: 'Chấp nhận', es: 'Aceptar', ru:'Принимать' },
    gfReject: { ko: '거절', en: 'Decline', ja: '拒否', zh: '拒绝', th: 'ปฏิเสธ', vi: 'Từ chối', es: 'Rechazar', ru:'Отклонить' },
    gfReqSent: { ko: '방장에게 입장 신청을 보냈어요', en: 'Entry request sent to the host', ja: '主催者に参加申請を送りました', zh: '已向房主发送进入申请', th: 'ส่งคำขอเข้าห้องถึงเจ้าของห้องแล้ว', vi: 'Đã gửi yêu cầu đến chủ phòng', es: 'Solicitud enviada al anfitrión', ru:'Запрос на вход отправлен хосту' },
    gfHostBar: { ko: '입장 신청 {n}명 · 눌러서 수락/거절', en: '{n} entry request(s) · tap to accept/decline', ja: '参加申請 {n}件 · タップして承認/拒否', zh: '进入申请 {n}人 · 点击接受/拒绝', th: 'คำขอเข้าห้อง {n} รายการ · แตะเพื่อยอมรับ/ปฏิเสธ', vi: '{n} yêu cầu vào phòng · chạm để chấp nhận/từ chối', es: '{n} solicitud(es) · toca para aceptar/rechazar', ru:'{n} запрос(ы) на вход · нажмите, чтобы принять/отклонить' },
    createTitle: { ko: '새 방 만들기', en: 'Create a room', ja: '部屋を作る', zh: '新建房间', th: 'สร้างห้อง', vi: 'Tạo phòng', es: 'Crear sala', ru:'Создать комнату' },
    fTitle: { ko: '방 제목 (예: 오늘 저녁 카오산 같이 걸어요)', en: 'Room title (e.g. Khaosan walk tonight)', ja: '部屋のタイトル（例：今夜カオサンを歩こう）', zh: '房间标题（例：今晚一起逛考山路）', th: 'ชื่อห้อง (เช่น ค่ำนี้เดินข้าวสารกัน)', vi: 'Tiêu đề phòng (vd: Tối nay dạo Khaosan)', es: 'Título (ej. paseo por Khaosan)', ru:'Название комнаты (например, прогулка по Каосану сегодня вечером)' },
    fPlace: { ko: '📍 모임 장소 (예: 카오산 로드 맥도날드 앞)', en: '📍 Meeting place (e.g. Khaosan Rd McDonald\'s)', ja: '📍 集合場所（例：カオサン通りマクドナルド前）', zh: '📍 集合地点（例：考山路麦当劳前）', th: '📍 สถานที่นัด (เช่น หน้าฟาสต์ฟู้ดถนนข้าวสาร)', vi: '📍 Điểm hẹn (vd: trước McDonald\'s Khaosan)', es: '📍 Lugar de encuentro (ej. Khaosan Rd)', ru:'📍 Место встречи (например, Khaosan Rd McDonald\'s)' },
    fTime: { ko: '⏰ 시간 (예: 오늘 19:30)', en: '⏰ Time (e.g. today 19:30)', ja: '⏰ 時間（例：今日 19:30）', zh: '⏰ 时间（例：今天 19:30）', th: '⏰ เวลา (เช่น วันนี้ 19:30)', vi: '⏰ Thời gian (vd: hôm nay 19:30)', es: '⏰ Hora (ej. hoy 19:30)', ru:'⏰ Время (например, сегодня 19:30)' },
    /* v379: ⚡ 번개 48시간 제한 — 지금부터 48시간 안(시각까지 고르면 그 시각까지)에 만나는 모임만 */
    flashDateLbl: { ko: '날짜 (48시간 안)', en: 'Date (within 48 hours)', ja: '日付（48時間以内）', zh: '日期（48小时内）', th: 'วันที่ (ภายใน 48 ชั่วโมง)', vi: 'Ngày (trong 48 giờ)', es: 'Fecha (dentro de 48 horas)', ru:'Дата (в течение 48 часов)' },
    flashTimeLbl: { ko: '시간 (선택)', en: 'Time (optional)', ja: '時間（任意）', zh: '时间（可选）', th: 'เวลา (ไม่บังคับ)', vi: 'Giờ (không bắt buộc)', es: 'Hora (opcional)', ru:'Время (необязательно)' },
    flashHint: { ko: '48시간 안에 만나는 번개만 열 수 있어요 · 먼 날짜는 동행 글로 올려 주세요', en: 'Flash rooms can only meet within the next 48 hours · post farther dates on the Meetups board', ja: '48時間以内に会うフラッシュだけ開けます · 先の日付は同行の投稿へ', zh: '只能开接下来48小时内见面的闪约 · 更远的日期请发同行帖', th: 'เปิดห้องนัดด่วนได้เฉพาะนัดภายใน 48 ชั่วโมงข้างหน้า · วันที่ไกลกว่านั้นโพสต์เป็นเดินทางด้วยกัน', vi: 'Chỉ mở gặp gấp cho cuộc hẹn trong 48 giờ tới · ngày xa hơn hãy đăng ở Đồng hành', es: 'Solo quedadas dentro de las próximas 48 horas · fechas más lejanas van al tablón Compañeros', ru:'Флеш-комнаты могут встретиться только в течение следующих 48 часов · опубликуйте дальнейшие даты на доске встреч.' },
    flashLimit: { ko: '48시간 안에 만나는 번개만 열 수 있어요 · 먼 날짜는 동행 글로 올려 주세요', en: 'Flash rooms can only meet within the next 48 hours · post farther dates on the Meetups board', ja: '48時間以内に会うフラッシュだけ開けます · 先の日付は同行の投稿へ', zh: '只能开接下来48小时内见面的闪约 · 更远的日期请发同行帖', th: 'เปิดห้องนัดด่วนได้เฉพาะนัดภายใน 48 ชั่วโมงข้างหน้า · วันที่ไกลกว่านั้นโพสต์เป็นเดินทางด้วยกัน', vi: 'Chỉ mở gặp gấp cho cuộc hẹn trong 48 giờ tới · ngày xa hơn hãy đăng ở Đồng hành', es: 'Solo quedadas dentro de las próximas 48 horas · fechas más lejanas van al tablón Compañeros', ru:'Флеш-комнаты могут встретиться только в течение следующих 48 часов · опубликуйте дальнейшие даты на доске встреч.' },
    flashPast: { ko: '이미 지난 날짜예요 · 지금부터 48시간 안에서 골라 주세요', en: 'That date has already passed · pick a time within the next 48 hours', ja: 'すでに過ぎた日付です · 今から48時間以内から選んでください', zh: '已经过去的日期 · 请从现在起48小时内选择', th: 'วันที่ผ่านมาแล้ว · โปรดเลือกภายใน 48 ชั่วโมงจากนี้', vi: 'Ngày đó đã qua · hãy chọn trong 48 giờ tới', es: 'Esa fecha ya pasó · elige dentro de las próximas 48 horas', ru:'Эта дата уже прошла · выберите время в течение следующих 48 часов.' }, 
    lblFrom: { ko: '출발일', en: 'Start date', ja: '出発日', zh: '出发日', th: 'วันเริ่ม', vi: 'Ngày bắt đầu', es: 'Fecha de inicio', ru:'Дата начала' },
    lblTo: { ko: '종료일', en: 'End date', ja: '終了日', zh: '结束日', th: 'วันสิ้นสุด', vi: 'Ngày kết thúc', es: 'Fecha de fin', ru:'Дата окончания' },
    rangeLbl: { ko: '출발일 ~ 종료일', en: 'Start date ~ End date', ja: '出発日〜終了日', zh: '出发日 ~ 结束日', th: 'วันเริ่ม ~ วันสิ้นสุด', vi: 'Ngày bắt đầu ~ Ngày kết thúc', es: 'Fecha de inicio ~ Fecha de fin', ru:'Дата начала ~ Дата окончания' },
    needTo: { ko: '종료일을 골라 주세요', en: 'Please choose the end date', ja: '終了日を選んでください', zh: '请选择结束日', th: 'กรุณาเลือกวันสิ้นสุด', vi: 'Hãy chọn ngày kết thúc', es: 'Elige la fecha de fin', ru:'Пожалуйста, выберите дату окончания' },
    badRange: { ko: '종료일은 출발일보다 앞설 수 없어요', en: 'The end date cannot be before the start date', ja: '終了日は出発日より前にできません', zh: '结束日不能早于出发日', th: 'วันสิ้นสุดต้องไม่ก่อนวันเริ่ม', vi: 'Ngày kết thúc không thể trước ngày bắt đầu', es: 'La fecha de fin no puede ser anterior a la de inicio', ru:'Дата окончания не может быть раньше даты начала.' },
    fPeople: { ko: '👥 예상 인원 (예: 4명)', en: '👥 People (e.g. 4)', ja: '👥 予想人数（例：4人）', zh: '👥 预计人数（例：4人）', th: '👥 จำนวนคน (เช่น 4 คน)', vi: '👥 Số người (vd: 4)', es: '👥 Personas (ej. 4)', ru:'👥 Люди (например, 4)' },
    fCost: { ko: '💸 예상 비용 (예: 300바트)', en: '💸 Est. cost (e.g. 300 THB)', ja: '💸 予想費用（例：300バーツ）', zh: '💸 预计费用（例：300泰铢）', th: '💸 ค่าใช้จ่าย (เช่น 300 บาท)', vi: '💸 Chi phí (vd: 300 THB)', es: '💸 Coste (ej. 300 THB)', ru:'💸Приблизительно. стоимость (например, 300 бат)' },
    disclaimer: { ko: '개인 간 만남·거래에서 발생하는 문제에 대해 June bee는 책임을 지지 않습니다. 금전 요구·선입금·개인정보·외부 링크에 주의하시고, 반드시 사람 많은 공공장소에서 만나세요.', en: 'June bee is not responsible for any problems arising from meetings or transactions between individuals. Be careful of money requests, advance payments, personal information and external links, and always meet in busy public places.', ja: '個人間の出会い・取引で生じた問題について June bee は責任を負いません。金銭要求・前払い・個人情報・外部リンクに注意し、必ず人の多い公共の場で会ってください。', zh: '个人之间的见面·交易中发生的问题，June bee 不承担责任。请注意索要钱财、预付金、个人信息和外部链接，务必在人多公共场所见面。', th: 'June bee ไม่รับผิดชอบต่อปัญหาที่เกิดจากการนัดพบหรือธุรกรรมระหว่างบุคคล โปรดระวังการเรียกเงิน การโอนล่วงหน้า ข้อมูลส่วนตัว และลิงก์ภายนอก และพบกันในที่สาธารณะที่มีคนเยอะเสมอ', vi: 'June bee không chịu trách nhiệm về các vấn đề phát sinh từ việc gặp gỡ hoặc giao dịch giữa cá nhân. Hãy cẩn thận với yêu cầu tiền, trả trước, thông tin cá nhân và liên kết bên ngoài, và luôn gặp ở nơi công cộng đông người.', es: 'June bee no se responsabiliza de los problemas derivados de encuentros o transacciones entre particulares. Cuidado con peticiones de dinero, pagos anticipados, datos personales y enlaces externos, y queda siempre en lugares públicos concurridos.', ru:'June Bee не несет ответственности за любые проблемы, возникающие в результате встреч или сделок между отдельными лицами. Будьте осторожны с запросами денег, авансовыми платежами, личной информацией и внешними ссылками и всегда встречайтесь в оживленных общественных местах.' },
    ackText: { ko: '위 주의사항을 확인했어요', en: 'I have read and understood the warnings above', ja: '上記の注意事項を確認しました', zh: '我已确认上述注意事项', th: 'ฉันได้อ่านและเข้าใจคำเตือนด้านบน', vi: 'Tôi đã đọc và hiểu các cảnh báo trên', es: 'He leído y entiendo las advertencias', ru:'Я прочитал и понял предупреждения выше' },
    ackTitle: { ko: '⚠️ 안전 확인', en: '⚠️ Safety check', ja: '⚠️ 安全確認', zh: '⚠️ 安全确认', th: '⚠️ ตรวจสอบความปลอดภัย', vi: '⚠️ Kiểm tra an toàn', es: '⚠️ Comprobación de seguridad', ru:'⚠️ Проверка безопасности' },
    enterBtn: { ko: '입장하기', en: 'Enter', ja: '入室する', zh: '进入', th: 'เข้าห้อง', vi: 'Vào phòng', es: 'Entrar', ru:'Входить' },
    cancel: { ko: '취소', en: 'Cancel', ja: 'キャンセル', zh: '取消', th: 'ยกเลิก', vi: 'Hủy', es: 'Cancelar', ru:'Отмена' },
    createBtn: { ko: '방 만들기', en: 'Create', ja: '作成', zh: '创建', th: 'สร้างห้อง', vi: 'Tạo phòng', es: 'Crear', ru:'Создавать' },
    dailyHint: { ko: '동행·번개 방은 하루 2개까지 만들 수 있어요', en: 'Up to 2 rooms a day', ja: '部屋は1日2つまで作れます', zh: '每天最多创建2个房间', th: 'สร้างห้องได้วันละ 2 ห้อง', vi: 'Tối đa 2 phòng mỗi ngày', es: 'Hasta 2 salas al día', ru:'До 2 номеров в день' },
    profile: { ko: '내 동행·번개 프로필', en: 'My meetup profile', ja: '自分の同行プロフィール', zh: '我的结伴资料', th: 'โปรไฟล์เดินทางของฉัน', vi: 'Hồ sơ đồng hành của tôi', es: 'Mi perfil de quedadas', ru:'Мой профиль встречи' },
    nickPh: { ko: '닉네임 (예: 여행꿀벌-1234)', en: 'Nickname', ja: 'ニックネーム', zh: '昵称', th: 'ชื่อเล่น', vi: 'Biệt danh', es: 'Apodo', ru:'Псевдоним' },
    genderLabel: { ko: '성별', en: 'Gender', ja: '性別', zh: '性别', th: 'เพศ', vi: 'Giới tính', es: 'Género', ru:'Пол' },
    gUnset: { ko: '성별 미설정', en: 'Not set', ja: '未設定', zh: '未设置', th: 'ไม่ระบุ', vi: 'Chưa chọn', es: 'Sin definir', ru:'Не установлено' },
    gFemale: { ko: '여성', en: 'Female', ja: '女性', zh: '女性', th: 'หญิง', vi: 'Nữ', es: 'Mujer', ru:'Женский' },
    gMale: { ko: '남성', en: 'Male', ja: '男性', zh: '男性', th: 'ชาย', vi: 'Nam', es: 'Hombre', ru:'Мужской' },
    avPick: { ko: '사진 (256px)', en: 'Photo', ja: '写真', zh: '照片', th: 'รูป', vi: 'Ảnh', es: 'Foto', ru:'Фото' },
    save: { ko: '저장', en: 'Save', ja: '保存', zh: '保存', th: 'บันทึก', vi: 'Lưu', es: 'Guardar', ru:'Сохранять' },
    profileSaved: { ko: '프로필을 저장했어요', en: 'Profile saved', ja: 'プロフィールを保存しました', zh: '个人资料已保存', th: 'บันทึกโปรไฟล์แล้ว', vi: 'Đã lưu hồ sơ', es: 'Perfil guardado', ru:'Профиль сохранен.' },
    eFieldCity: { ko: '도시를 먼저 골라 주세요', en: 'Please choose a city first', ja: '先に都市を選んでください', zh: '请先选择城市', th: 'กรุณาเลือกเมืองก่อน', vi: 'Hãy chọn thành phố trước', es: 'Elige primero una ciudad', ru:'Пожалуйста, сначала выберите город' },
    eFieldTitle: { ko: '방 제목을 입력해 주세요', en: 'Please enter a room title', ja: '部屋のタイトルを入力してください', zh: '请输入房间标题', th: 'กรุณาใส่ชื่อห้อง', vi: 'Hãy nhập tiêu đề phòng', es: 'Escribe el título de la sala', ru:'Пожалуйста, введите название комнаты' },
    eFieldNick: { ko: '닉네임을 확인해 주세요', en: 'Please check your nickname', ja: 'ニックネームを確認してください', zh: '请确认昵称', th: 'กรุณาตรวจสอบชื่อเล่น', vi: 'Hãy kiểm tra biệt danh', es: 'Revisa tu apodo', ru:'Пожалуйста, проверьте свой никнейм' },
    eGen: { ko: '오류가 났어요 · 잠시 후 다시 시도해 주세요', en: 'Something went wrong · please try again', ja: 'エラーが発生しました · しばらくしてから再試行してください', zh: '出错了 · 请稍后再试', th: 'เกิดข้อผิดพลาด · โปรดลองอีกครั้ง', vi: 'Có lỗi · hãy thử lại sau', es: 'Algo salió mal · inténtalo de nuevo', ru:'Что-то пошло не так · попробуйте еще раз' },
    eNet: { ko: '📶 인터넷 연결을 확인해 주세요', en: '📶 Check your internet connection', ja: '📶 インターネット接続を確認してください', zh: '📶 请检查网络连接', th: '📶 ตรวจสอบการเชื่อมต่ออินเทอร์เน็ต', vi: '📶 Hãy kiểm tra kết nối mạng', es: '📶 Comprueba tu conexión', ru:'📶 Проверьте подключение к Интернету' },
    eRate: { ko: '잠시 후 다시 시도해 주세요', en: 'Please try again shortly', ja: 'しばらくしてから再試行してください', zh: '请稍后重试', th: 'โปรดลองใหม่อีกครั้งภายหลัง', vi: 'Hãy thử lại sau ít phút', es: 'Inténtalo de nuevo en un momento', ru:'Пожалуйста, повторите попытку в ближайшее время' },
    eDaily: { ko: '동행·번개 방은 하루 2개까지 만들 수 있어요', en: 'You can create up to 2 meetup rooms a day', ja: '部屋は1日2つまで作れます', zh: '每天最多创建 2 个结伴房间', th: 'สร้างห้องได้วันละ 2 ห้อง', vi: 'Mỗi ngày chỉ tạo tối đa 2 phòng', es: 'Puedes crear hasta 2 salas al día', ru:'Вы можете создавать до 2 комнат для встреч в день.' },
    eFil: { ko: '욕설은 못 보내요', en: 'No abuse', ja: '暴言は送れません', zh: '不能发送辱骂内容', th: 'ห้ามส่งคำหยาบ', vi: 'Không gửi lời thô tục', es: 'Sin insultos', ru:'Никаких злоупотреблений' },
    ePii: { ko: '개인정보(전화·카톡·계좌)는 못 보내요', en: 'No personal info (phone, Kakao, bank)', ja: '個人情報（電話・Kakao・口座）は送れません', zh: '不能发送个人信息（电话、Kakao、账号）', th: 'ห้ามส่งข้อมูลส่วนตัว (เบอร์ คาทอล์ก บัญชี)', vi: 'Không gửi thông tin cá nhân', es: 'Sin datos personales', ru:'Нет личной информации (телефон, Kakao, банк)' },
    eAd: { ko: '링크·광고는 못 보내요', en: 'No links or ads', ja: 'リンク・宣伝は送れません', zh: '不能发送链接或广告', th: 'ห้ามส่งลิงก์หรือโฆษณา', vi: 'Không gửi liên kết quảng cáo', es: 'Sin enlaces ni anuncios', ru:'Никаких ссылок и рекламы' },
    eBlocked: { ko: '차단돼 있어 보낼 수 없어요', en: 'You are blocked and cannot send', ja: 'ブロックされているため送信できません', zh: '已被屏蔽，无法发送', th: 'ถูกบล็อกจึงส่งไม่ได้', vi: 'Đã bị chặn nên không gửi được', es: 'Estás bloqueado y no puedes enviar', ru:'Вы заблокированы и не можете отправить' },
    eGender: { ko: '이 방의 성별 조건이 맞지 않아요', en: 'This room does not match your gender', ja: 'この部屋の性別条件に合いません', zh: '不符合此房间的性别条件', th: 'ไม่ตรงกับเงื่อนไขเพศของห้องนี้', vi: 'Không khớp điều kiện giới tính của phòng', es: 'No coincides con el género de esta sala', ru:'Эта комната не соответствует вашему полу' },
    notFound: { ko: '방을 찾을 수 없어요', en: 'Room not found', ja: '部屋が見つかりません', zh: '找不到房间', th: 'ไม่พบห้อง', vi: 'Không tìm thấy phòng', es: 'Sala no encontrada', ru:'Комната не найдена' },
    expiredB: { ko: '번개 방은 48시간, 동행 방은 여행 종료 다음 날 자동 삭제돼요', en: 'Flash rooms delete after 48 hours; meetup rooms delete the day after the trip ends', ja: 'フラッシュ部屋は48時間後、同行部屋は旅行終了の翌日に自動削除されます', zh: '闪约房48小时后自动删除，同行房在旅行结束次日自动删除', th: 'ห้องนัดด่วนลบหลัง 48 ชั่วโมง ห้องเดินทางด้วยกันลบวันถัดจากสิ้นสุดทริป', vi: 'Phòng nhanh tự xóa sau 48 giờ, phòng đồng hành tự xóa ngày sau khi kết thúc chuyến đi', es: 'Las salas exprés se borran a las 48 horas; las de compañeros, el día siguiente al viaje', ru:'Флеш-комнаты удаляются через 48 часов; Комнаты для встреч удаляются на следующий день после окончания поездки' },
    backGroups: { ko: '← 단체방으로', en: '← Groups', ja: '← グループへ', zh: '← 返回群聊', th: '← กลับไปกลุ่ม', vi: '← Về nhóm', es: '← Volver a grupos', ru:'← Группы' },
    msgPh: { ko: '메시지를 입력하세요', en: 'Type a message', ja: 'メッセージを入力', zh: '输入消息', th: 'พิมพ์ข้อความ', vi: 'Nhập tin nhắn', es: 'Escribe un mensaje', ru:'Введите сообщение' },
    send: { ko: '전송', en: 'Send', ja: '送信', zh: '发送', th: 'ส่ง', vi: 'Gửi', es: 'Enviar', ru:'Отправлять' },
    report: { ko: '신고', en: 'Report', ja: '通報', zh: '举报', th: 'รายงาน', vi: 'Báo cáo', es: 'Reportar', ru:'Отчет' },
    block: { ko: '차단', en: 'Block', ja: 'ブロック', zh: '屏蔽', th: 'บล็อก', vi: 'Chặn', es: 'Bloquear', ru:'Блокировать' },
    closeRoom: { ko: '방 닫기', en: 'Close room', ja: '部屋を閉じる', zh: '关闭房间', th: 'ปิดห้อง', vi: 'Đóng phòng', es: 'Cerrar sala', ru:'Закрыть комнату' },
    reportDone: { ko: '신고했어요', en: 'Reported', ja: '通報しました', zh: '已举报', th: 'รายงานแล้ว', vi: 'Đã báo cáo', es: 'Reportado', ru:'Сообщено' },
    blockDone: { ko: '차단했어요', en: 'Blocked', ja: 'ブロックしました', zh: '已屏蔽', th: 'บล็อกแล้ว', vi: 'Đã chặn', es: 'Bloqueado', ru:'Заблокировано' },
    hiddenMsg: { ko: '숨김 처리된 메시지예요', en: 'This message is hidden', ja: '非表示にされたメッセージです', zh: '此消息已被隐藏', th: 'ข้อความนี้ถูกซ่อน', vi: 'Tin nhắn này đã bị ẩn', es: 'Este mensaje está oculto', ru:'Это сообщение скрыто' },
    reportAsk: { ko: '이 메시지를 신고할까요?', en: 'Report this message?', ja: 'このメッセージを通報しますか？', zh: '要举报这条消息吗？', th: 'รายงานข้อความนี้หรือไม่', vi: 'Báo cáo tin nhắn này?', es: '¿Reportar este mensaje?', ru:'Пожаловаться на это сообщение?' },
    blockAsk: { ko: '이 사람을 차단할까요?', en: 'Block this person?', ja: 'この人をブロックしますか？', zh: '要屏蔽这个人吗？', th: 'บล็อกคนนี้หรือไม่', vi: 'Chặn người này?', es: '¿Bloquear a esta persona?', ru:'Заблокировать этого человека?' },
    closeAsk: { ko: '이 방을 닫을까요? (방이 바로 삭제돼요)', en: 'Close this room? (it will be deleted right away)', ja: 'この部屋を閉じますか？（すぐ削除されます）', zh: '要关闭这个房间吗？（会立即删除）', th: 'ปิดห้องนี้หรือไม่ (จะถูกลบทันที)', vi: 'Đóng phòng này? (sẽ xóa ngay)', es: '¿Cerrar esta sala? (se borrará al instante)', ru:'Закрыть эту комнату? (оно будет сразу удалено)' },
    opDel: { ko: '삭제', en: 'Delete', ja: '削除', zh: '删除', th: 'ลบ', vi: 'Xóa', es: 'Eliminar', ru:'Удалить' },
    opDelConfirm: { ko: '이 방을 삭제할까요? (운영자 테스트)', en: 'Delete this room? (operator test)', ja: 'この部屋を削除しますか？（運営者テスト）', zh: '要删除这个房间吗？（运营者测试）', th: 'ลบห้องนี้หรือไม่ (ทดสอบผู้ดูแล)', vi: 'Xóa phòng này? (thử quản trị)', es: '¿Eliminar esta sala? (prueba de operador)', ru:'Удалить эту комнату? (тест оператора)' },
    opDelMsgConfirm: { ko: '이 메시지를 삭제할까요? (운영자 테스트)', en: 'Delete this message? (operator test)', ja: 'このメッセージを削除しますか？（運営者テスト）', zh: '要删除这条消息吗？（运营者测试）', th: 'ลบข้อความนี้หรือไม่ (ทดสอบผู้ดูแล)', vi: 'Xóa tin nhắn này? (thử quản trị)', es: '¿Eliminar este mensaje? (prueba de operador)', ru:'Удалить это сообщение? (тест оператора)' },
    opDelDone: { ko: '🗑️ 삭제했어요', en: '🗑️ Deleted', ja: '🗑️ 削除しました', zh: '🗑️ 已删除', th: '🗑️ ลบแล้ว', vi: '🗑️ Đã xóa', es: '🗑️ Eliminado', ru:'🗑️ Удалено' },
    opDelPending: { ko: '서버 삭제 기능은 준비 중이에요 — 화면에서만 지웠어요', en: 'Server delete is not ready yet — removed on screen only', ja: 'サーバー削除は準備中です — 画面からのみ消しました', zh: '服务器删除功能正在准备中 — 仅在画面上移除', th: 'ฟังก์ชันลบฝั่งเซิร์ฟเวอร์ยังไม่พร้อม — ลบในหน้าจอเท่านั้น', vi: 'Xóa phía máy chủ chưa sẵn sàng — chỉ xóa trên màn hình', es: 'El borrado en servidor aún no está listo — eliminado solo en pantalla', ru:'Удаление сервера еще не готово — удалено только на экране' },
    opDelFail: { ko: '삭제하지 못했어요', en: 'Could not delete', ja: '削除できませんでした', zh: '无法删除', th: 'ลบไม่สำเร็จ', vi: 'Không thể xóa', es: 'No se pudo eliminar', ru:'Не удалось удалить' },
    autoTr: { ko: '자동번역', en: 'Auto-translate', ja: '自動翻訳', zh: '自动翻译', th: 'แปลอัตโนมัติ', vi: 'Tự động dịch', es: 'Traducción auto', ru:'Автоматический перевод' },
    trTag: { ko: '🌐 자동번역', en: '🌐 Auto-translated', ja: '🌐 自動翻訳', zh: '🌐 自动翻译', th: '🌐 แปลอัตโนมัติ', vi: '🌐 Tự dịch', es: '🌐 Traducido', ru:'🌐 Автоматический перевод' },
    muted: { ko: '방 알림을 껐어요', en: 'Room notifications off', ja: '部屋の通知をオフにしました', zh: '已关闭房间提醒', th: 'ปิดการแจ้งเตือนห้องแล้ว', vi: 'Đã tắt thông báo phòng', es: 'Notificaciones de la sala desactivadas', ru:'Уведомления в комнатах отключены' },
    unmuted: { ko: '방 알림을 켰어요', en: 'Room notifications on', ja: '部屋の通知をオンにしました', zh: '已开启房间提醒', th: 'เปิดการแจ้งเตือนห้องแล้ว', vi: 'Đã bật thông báo phòng', es: 'Notificaciones de la sala activadas', ru:'Уведомления о переговорах включены' },
    connecting: { ko: '연결 중…', en: 'Connecting…', ja: '接続中…', zh: '连接中…', th: 'กำลังเชื่อมต่อ…', vi: 'Đang kết nối…', es: 'Conectando…', ru:'Подключение…' },
    connected: { ko: '연결됨', en: 'Connected', ja: '接続済み', zh: '已连接', th: 'เชื่อมต่อแล้ว', vi: 'Đã kết nối', es: 'Conectado', ru:'Подключено' },
    expiring: { ko: '곧 방이 삭제돼요', en: 'This room will expire soon', ja: 'まもなく部屋が削除されます', zh: '房间即将到期并被删除', th: 'ห้องจะถูกลบในไม่ช้า', vi: 'Phòng sắp bị xóa', es: 'La sala caducará pronto', ru:'Срок действия этой комнаты скоро истечет' },
    firstMsg: { ko: '첫 메시지를 보내 보세요', en: 'Send the first message', ja: '最初のメッセージを送ってみましょう', zh: '来发第一条消息吧', th: 'ลองส่งข้อความแรกดู', vi: 'Hãy gửi tin nhắn đầu tiên', es: 'Envía el primer mensaje', ru:'Отправить первое сообщение' },
    beeGroups: { ko: 'BeeChat 단체방', en: 'BeeChat groups', ja: 'BeeChat グループ', zh: 'BeeChat 群聊', th: 'กลุ่ม BeeChat', vi: 'Nhóm BeeChat', es: 'Grupos de BeeChat', ru:'Группы BeeChat' },
    opBadge: { ko: '🛠 운영자 테스트 모드 · 전 권한', en: '🛠 Operator test mode · full access', ja: '🛠 運営者テストモード · 全権限', zh: '🛠 运营者测试模式 · 全部权限', th: '🛠 โหมดทดสอบผู้ดูแล · สิทธิ์เต็ม', vi: '🛠 Chế độ thử quản trị · toàn quyền', es: '🛠 Modo prueba operador · acceso total', ru:'🛠 Режим тестирования оператора · полный доступ' }
  };

  var CITY = [{s:'bangkok',n:['방콕','Bangkok','バンコク','曼谷','กรุงเทพฯ','Bangkok','Bangkok'],lat:13.7563,lon:100.5018,al:['bangkok','방콕','กรุงเทพ','バンコク','曼谷']},{s:'pattaya',n:['파타야','Pattaya','パタヤ','芭提雅','พัทยา','Pattaya','Pattaya'],lat:12.9236,lon:100.8825,al:['pattaya','파타야','พัทยา','パタヤ','芭提雅']},{s:'chiangmai',n:['치앙마이','Chiang Mai','チェンマイ','清迈','เชียงใหม่','Chiang Mai','Chiang Mai'],lat:18.7883,lon:98.9853,al:['chiang mai','chiangmai','치앙마이','เชียงใหม่','チェンマイ','清迈']},{s:'phuket',n:['푸켓','Phuket','プーケット','普吉','ภูเก็ต','Phuket','Phuket'],lat:7.8804,lon:98.3923,al:['phuket','푸켓','ภูเก็ต','プーケット','普吉']},{s:'krabi',n:['끄라비','Krabi','クラビ','甲米','กระบี่','Krabi','Krabi'],lat:8.0863,lon:98.9063,al:['krabi','끄라비','กระบี่','クラビ','甲米']},{s:'tokyo',n:['도쿄','Tokyo','東京','东京','โตเกียว','Tokyo','Tokio'],lat:35.6762,lon:139.6503,al:['tokyo','도쿄','東京','โตเกียว','东京']},{s:'osaka',n:['오사카','Osaka','大阪','大阪','โอซาก้า','Osaka','Osaka'],lat:34.6937,lon:135.5023,al:['osaka','오사카','大阪','โอซาก้า']},{s:'kyoto',n:['교토','Kyoto','京都','京都','เกียวโต','Kyoto','Kioto'],lat:35.0116,lon:135.7681,al:['kyoto','교토','京都']},{s:'fukuoka',n:['후쿠오카','Fukuoka','福岡','福冈','ฟุกุโอกะ','Fukuoka','Fukuoka'],lat:33.5904,lon:130.4017,al:['fukuoka','후쿠오카','福岡','福冈']},{s:'sapporo',n:['삿포로','Sapporo','札幌','札幌','ซัปโปโร','Sapporo','Sapporo'],lat:43.0618,lon:141.3545,al:['sapporo','삿포로','札幌']},{s:'okinawa',n:['오키나와','Okinawa','沖縄','冲绳','โอกินาวา','Okinawa','Okinawa'],lat:26.2124,lon:127.6809,al:['okinawa','오키나와','沖縄','那覇','naha']},{s:'danang',n:['다낭','Da Nang','ダナン','岘港','ดานัง','Đà Nẵng','Da Nang'],lat:16.0544,lon:108.2022,al:['da nang','danang','다낭','ดานัง','ダナン','岘港']},{s:'hanoi',n:['하노이','Hanoi','ハノイ','河内','ฮานอย','Hà Nội','Hanói'],lat:21.0278,lon:105.8342,al:['hanoi','하노이','ฮานอย','ハノイ','河内']},{s:'hochiminh',n:['호치민','Ho Chi Minh','ホーチミン','胡志明','โฮจิมินห์','TP.HCM','Ho Chi Minh'],lat:10.8231,lon:106.6297,al:['ho chi minh','hochiminh','saigon','호치민','호찌민','โฮจิมินห์','ホーチミン','胡志明']},{s:'nhatrang',n:['나트랑','Nha Trang','ニャチャン','芽庄','ญาจาง','Nha Trang','Nha Trang'],lat:12.2388,lon:109.1967,al:['nha trang','nhatrang','나트랑','냐짱','ญาจาง','ニャチャン','芽庄']},{s:'taipei',n:['타이베이','Taipei','台北','台北','ไทเป','Đài Bắc','Taipéi'],lat:25.033,lon:121.5654,al:['taipei','타이베이','台北','ไทเป']},{s:'singapore',n:['싱가포르','Singapore','シンガポール','新加坡','สิงคโปร์','Singapore','Singapur'],lat:1.3521,lon:103.8198,al:['singapore','싱가포르','สิงคโปร์','シンガポール','新加坡']},{s:'kualalumpur',n:['쿠알라룸푸르','Kuala Lumpur','クアラルンプール','吉隆坡','กัวลาลัมเปอร์','Kuala Lumpur','Kuala Lumpur'],lat:3.139,lon:101.6869,al:['kuala lumpur','kualalumpur','kl','쿠알라룸푸르','กัวลาลัมเปอร์','クアラルンプール','吉隆坡']},{s:'hongkong',n:['홍콩','Hong Kong','香港','香港','ฮ่องกง','Hong Kong','Hong Kong'],lat:22.3193,lon:114.1694,al:['hong kong','hongkong','홍콩','香港','ฮ่องกง']},{s:'manila',n:['마닐라','Manila','マニラ','马尼拉','มะนิลา','Manila','Manila'],lat:14.5995,lon:120.9842,al:['manila','마닐라','มะนิลา','マニラ','马尼拉']},{s:'cebu',n:['세부','Cebu','セブ','宿务','เซบู','Cebu','Cebú'],lat:10.3157,lon:123.8854,al:['cebu','세부','เซบู','セブ','宿务']},{s:'bali',n:['발리','Bali','バリ','巴厘','บาหลี','Bali','Bali'],lat:-8.4095,lon:115.1889,al:['bali','발리','บาหลี','バリ','巴厘']},{s:'jakarta',n:['자카르타','Jakarta','ジャカルタ','雅加达','จาการ์ตา','Jakarta','Yakarta'],lat:-6.2088,lon:106.8456,al:['jakarta','자카르타','จาการ์ตา','ジャカルタ','雅加达']},{s:'seoul',n:['서울','Seoul','ソウル','首尔','โซล','Seoul','Seúl'],lat:37.5665,lon:126.978,al:['seoul','서울','ソウル','โซล','首尔']},{s:'busan',n:['부산','Busan','釜山','釜山','ปูซาน','Busan','Busán'],lat:35.1796,lon:129.0756,al:['busan','부산','釜山','ปูซาน']},{s:'daegu',n:['대구','Daegu','大邱','大邱','แทกู','Daegu','Daegu'],lat:35.8714,lon:128.6014,al:['daegu','대구','大邱','แทกู']},{s:'jeju',n:['제주','Jeju','済州','济州','เชจู','Jeju','Jeju'],lat:33.4996,lon:126.5312,al:['jeju','제주','済州','เชจู']},{s:'incheon',n:['인천','Incheon','仁川','仁川','อินชอน','Incheon','Incheon'],lat:37.4563,lon:126.7052,al:['incheon','인천','仁川','อินชอน']}];

  function normCity(s) { return String(s == null ? '' : s).trim().toLowerCase().replace(/[\s_\-·,]+/g, ''); }
  function cityByAny(v) {
    var n = normCity(v); if (!n) return null;
    for (var i = 0; i < CITY.length; i++) { var al = CITY[i].al; for (var j = 0; j < al.length; j++) { if (normCity(al[j]) === n) return CITY[i]; } }
    for (var k = 0; k < CITY.length; k++) { if (CITY[k].s.length >= 4 && n.indexOf(CITY[k].s) >= 0) return CITY[k]; }
    return null;
  }
  function slugOf(v) {
    var c = cityByAny(v); if (c) return c.s;
    var s = String(v == null ? '' : v).trim().toLowerCase().replace(/[\s_\-]+/g, ' ');
    var a = s.replace(/[^a-z0-9]/g, ''); if (a.length >= 2) return a;
    return s.replace(/\s+/g, '');
  }
  function cityName(v) {
    var c = cityByAny(v); if (c) return c.n[LANGS.indexOf(lang())] || c.n[1] || c.s;
    var s = String(v == null ? '' : v).trim();
    if (/^[a-z0-9]+$/i.test(s) && s.length > 1) return s.charAt(0).toUpperCase() + s.slice(1);
    return s;
  }
  function sameCity(a, b) { var sa = slugOf(a), sb = slugOf(b); if (!sa || !sb) return false; return sa === sb || normCity(a) === normCity(b); }
  function havKm(la1, lo1, la2, lo2) { var R = 6371, dLa = (la2 - la1) * Math.PI / 180, dLo = (lo2 - lo1) * Math.PI / 180; var x = Math.sin(dLa / 2) * Math.sin(dLa / 2) + Math.cos(la1 * Math.PI / 180) * Math.cos(la2 * Math.PI / 180) * Math.sin(dLo / 2) * Math.sin(dLo / 2); return R * 2 * Math.atan2(Math.sqrt(x), Math.sqrt(1 - x)); }
  function nearestCity(la, lo, km) { var best = null; for (var i = 0; i < CITY.length; i++) { var d = havKm(la, lo, CITY[i].lat, CITY[i].lon); if (d <= (km || 50) && (!best || d < best.d)) best = { c: CITY[i], d: d }; } return best ? best.c : null; }

  function normG(v) {
    var g = String(v || '').trim().toLowerCase();
    if (g === 'female' || g === 'f' || g === 'woman' || g === '여성') return 'female';
    if (g === 'male' || g === 'm' || g === 'man' || g === '남성') return 'male';
    return 'unset';
  }
  function safeAv(u) { u = String(u || '').trim(); return !!u && u.length <= 32000 && (DA.test(u) || NG.test(u)); }
  function avSrc(u) { u = String(u || '').trim(); if (!u) return ''; if (u.indexOf('/meet/avatar/') === 0) return worker() + u; return (NG.test(u) || DA.test(u)) ? u : ''; }
  function hex(n) { var b = new Uint8Array(n); try { crypto.getRandomValues(b); } catch (e) { for (var i = 0; i < n; i++) b[i] = Math.floor(Math.random() * 256); } var s = ''; for (var j = 0; j < n; j++) s += ('0' + b[j].toString(16)).slice(-2); return s; }
  function fnv(s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; } return ('00000000' + h.toString(16)).slice(-8); }
  function enc(x) { return encodeURIComponent(x); }

  function meetProf() {
    var uid = lsGet(LS_UID); if (!/^[a-f0-9]{16,32}$/i.test(uid)) { uid = hex(8); lsSet(LS_UID, uid); }
    var ah = fnv(uid);
    var nk = String(lsGet(LS_NICK) || '').replace(/\s+/g, ' ').trim().slice(0, 16);
    if (!nk) { try { var st = ch3state(); var pr = st && st.profile; if (pr && pr.nickname) nk = String(pr.nickname).replace(/\s+/g, ' ').trim().slice(0, 16); } catch (e0) {} }
    if (!nk) nk = '여행꿀벌-' + ('000' + (parseInt(ah.slice(-4), 16) % 10000)).slice(-4);
    var av = String(lsGet(LS_AV) || ''); if (!safeAv(av)) av = '';
    if (!av) { try { var pr2 = ch3state() && ch3state().profile; var pa = pr2 && pr2.avatar; if (pa && pa.type === 'photo' && pa.url && safeAv(pa.url)) av = pa.url; } catch (e1) {} }
    var g = normG(lsGet(LS_GEN));
    return { uid: uid, ah: ah, nick: nk, av: av, g: g };
  }
  function saveProf(patch) {
    patch = patch || {};
    if (patch.nick != null) { var nk = String(patch.nick).replace(/\s+/g, ' ').trim().slice(0, 16); if (nk.length >= 2) lsSet(LS_NICK, nk); }
    if (patch.g != null) { var g = normG(patch.g); lsSet(LS_GEN, g === 'unset' ? '' : g); }
    if (patch.av != null) { lsSet(LS_AV, safeAv(patch.av) ? patch.av : ''); }
    return meetProf();
  }

  function blocksList() { var a = lsJson(LS_BLK, []); return Array.isArray(a) ? a : []; }
  function ackList() { var a = lsJson(LS_ACK, []); return Array.isArray(a) ? a : []; }
  function ackHas(id) { return ackList().indexOf(String(id)) >= 0; }
  function ackAdd(id) { id = String(id); var a = ackList(); if (a.indexOf(id) < 0) { a.push(id); if (a.length > 100) a.shift(); lsSet(LS_ACK, JSON.stringify(a)); } }
  function mutedList() { var a = lsJson(LS_MUTE, []); return Array.isArray(a) ? a : []; }
  function mutedHas(id) { return mutedList().indexOf(String(id)) >= 0; }
  function mutedToggle(id) { var a = mutedList(); var i = a.indexOf(String(id)); if (i >= 0) a.splice(i, 1); else a.push(String(id)); lsSet(LS_MUTE, JSON.stringify(a.slice(-100))); return i < 0; }

  var LA = /(시발|씨발|ㅅㅂ|병신|fuck|shit)/i,
      LP = /(01[016789])[-. ]?\d{3,4}[-. ]?\d{4}|\d{3,6}-\d{2,6}-\d{4,8}|카톡|카카오|텔레그램|오픈채팅|위챗|kakao|telegram|wechat|whatsapp|계좌|입금|송금|@[A-Za-z0-9_.]{3,}/i,
      LD = /https?:\/\/|www\./i;
  function lFil(tx) { return LA.test(tx) ? 'eFil' : LP.test(tx) ? 'ePii' : LD.test(tx) ? 'eAd' : ''; }

  /* v349 🔐 release 빌드에선 테스트 모드·관리자 키를 sessionStorage 에만 둔다 (앱을 다시 열면 초기화 · 개발 앱·웹은 localStorage 유지) */
  function devAllowed() {
    try { if (typeof window !== 'undefined' && typeof window.jb349DevAllowed === 'function') return !!window.jb349DevAllowed(); } catch (e0) {}
    try {
      var b = (typeof window !== 'undefined') ? window.AndroidBridge : null;
      if (b && typeof b.isDebugBuild === 'function') return !!b.isDebugBuild();
      var n = (typeof window !== 'undefined') ? window.AndroidNative : null;
      if (n && typeof n.isDebugBuild === 'function') return !!n.isDebugBuild();
      if (b || (n && n.ok)) return false;
    } catch (e1) {}
    return true;
  }
  function testStore() {
    try { return devAllowed() ? localStorage : sessionStorage; } catch (e0) { try { return localStorage; } catch (e1) { return null; } }
  }
  function isOp() { try { var st = testStore(); return String(st ? st.getItem('jb338_test_mode') : '') === 'operator'; } catch (e) { return false; } }
  function admKey() { try { var st = testStore(); return String((st && st.getItem('jb347_admin_key')) || ''); } catch (e) { return ''; } }
  function appToken() { try { return String(window.JB_APP_TOKEN || ''); } catch (e) { return ''; } }

  function api(path, body, method) {
    var h = { 'Content-Type': 'application/json' };
    var tk = appToken(); if (tk) h['X-JB-App-Token'] = tk;
    if (isOp() && admKey()) h['X-JB-Admin-Key'] = admKey();
    var m = method || (body ? 'POST' : 'GET');
    return fetch(worker() + path, { method: m, headers: h, body: body ? JSON.stringify(body) : undefined }).then(function (r) {
      return r.json().catch(function () { return null; }).then(function (j) { return { st: r.status, ok: !!(r.ok && j && j.ok), d: j }; });
    }).catch(function () { return { st: 0, ok: false, net: true }; });
  }

  /* ------------------------------------------------------------------ *
   *  상태
   * ------------------------------------------------------------------ */
  var S = {
    city: '', kind: '', rooms: [], loaded: false, loading: false, err: '', statusOk: null,
    rid: '', room: null, msgs: [], seen: {}, online: 0, exp: 0, conn: 'idle', ws: null, tries: 0,
    pending: {}, pendTm: {}, dead: false, notice: null, sent: [],
    sheet: null, sheetD: {}, createDraft: null, returnToCreate: false, profAv: '',
    pendingRoom: '', openedPending: '', lastCityAuto: false
  };

  /* ------------------------------------------------------------------ *
   *  아이콘 (단색 선 SVG)
   * ------------------------------------------------------------------ */
  function ico(name) {
    var P = {
      back: '<path d="M19 12H5M11 6l-6 6 6 6"/>',
      bell: '<path d="M6 16v-5a6 6 0 0 1 12 0v5l1.6 2.2H4.4z"/><path d="M10 20.6a2.2 2.2 0 0 0 4 0"/>',
      bellOff: '<path d="M6 16v-5a6 6 0 0 1 12 0v5l1.6 2.2H4.4z"/><path d="M10 20.6a2.2 2.2 0 0 0 4 0"/><path d="M4 4l16 16"/>',
      x: '<path d="M6 6l12 12M18 6L6 18"/>',
      refresh: '<path d="M20 11a8 8 0 1 0-2.3 6.3"/><path d="M20 4v7h-7"/>',
      lock: '<rect x="5" y="10" width="14" height="10" rx="2.5"/><path d="M8 10V7.5a4 4 0 0 1 8 0V10"/>'
    };
    return '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + (P[name] || '') + '</svg>';
  }

  /* ------------------------------------------------------------------ *
   *  CSS
   * ------------------------------------------------------------------ */
  function injectCss() {
    try {
      if (byId('v348MeetCss')) return;
      var css =
        '.v348mb{margin:2px 0 10px}' +
        '.v348mbar{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin:0 0 6px}' +
        '.v348mcity{display:inline-flex;align-items:center;gap:4px;height:34px;padding:0 11px;border-radius:999px;border:1px solid var(--v-line2,#CFD3DB);background:var(--v-surface,#fff);color:var(--v-text,#111318);font-family:inherit;font-size:12px;font-weight:800;cursor:pointer}' +
        '.v348mcity b{font-size:14px;font-weight:900}' +
        '.v348mnew{margin-left:auto;height:34px;padding:0 12px;border-radius:999px;border:1px solid var(--v-accent-ink,#171200);background:var(--v-accent,#FFD43B);color:var(--v-accent-ink,#171200);font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        '.v348mprof{height:34px;display:inline-flex;align-items:center;gap:5px;padding:0 9px 0 4px;border-radius:999px;border:1px solid var(--v-line,#E1E4EA);background:var(--v-surface,#fff);color:var(--v-text,#111318);font-family:inherit;font-size:11px;font-weight:800;cursor:pointer;max-width:130px}' +
        '.v348mprof span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '.v348mav{width:26px;height:26px;border-radius:50%;background:var(--v-on-bg,#FFF0AE);display:inline-flex;align-items:center;justify-content:center;font-size:14px;overflow:hidden;flex:none}' +
        '.v348mav img{width:100%;height:100%;object-fit:cover;display:block}' +
        '.v348mkinds{display:flex;gap:5px;align-items:center;margin:0 0 6px;flex-wrap:wrap}' +
        '.v348mchip{height:30px;padding:0 10px;border-radius:999px;border:1px solid var(--v-line,#E1E4EA);background:var(--v-surface,#fff);color:var(--v-sub,#474E5C);font-family:inherit;font-size:11.5px;font-weight:800;cursor:pointer;display:inline-flex;align-items:center;gap:4px}' +
        '.v348mchip.on{background:var(--v-accent,#FFD43B);border-color:var(--v-accent-ink,#171200);color:var(--v-accent-ink,#171200)}' +
        '.v348mchip.ic{padding:0 8px;font-size:0}' +
        '.v348mchip.ic .ch3-ico{width:16px;height:16px}' +
        '.v348mnote{font-size:10.5px;font-weight:700;color:var(--v-mute,#6E7686);line-height:1.4;margin:0 2px 8px;word-break:keep-all}' +
        '.v348mr{display:flex;align-items:center;gap:9px;padding:10px 11px;background:var(--v-surface,#fff);border:1px solid var(--v-line,#E1E4EA);border-radius:16px;margin-bottom:8px;cursor:pointer;position:relative}' +
        '.v348mr .v348mav{width:44px;height:44px;font-size:20px}' +
        '.v348mrmid{flex:1;min-width:0}' +
        '.v348mrtop{display:flex;align-items:center;gap:5px;min-width:0}' +
        '.v348mrtop b{font-size:14px;font-weight:900;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0;flex:1}' +
        '.v348mrtop .v348mleft{flex:none}' +
        '.v348mtags{display:flex;gap:4px;flex-wrap:wrap;margin-top:2px}' +
        '.v348mtag{display:inline-block;padding:1px 6px;border-radius:999px;background:var(--v-chip,#ECEFF3);color:var(--v-sub,#474E5C);font-size:9.5px;font-weight:800;white-space:nowrap}' +
        '.v348mtag.flash{background:#FFE45C;color:#5B4300}' +
        '.v348mtag.f{background:#FFE4EE;color:#A81E5A}' +
        '.v348mmeta{font-size:11px;font-weight:700;color:var(--v-sub,#474E5C);margin-top:3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v348mleft{font-size:10.5px;font-weight:800;color:var(--v-mute,#6E7686);white-space:nowrap}' +
        '.v348mempty{padding:14px 8px;text-align:center;font-size:12px;font-weight:700;color:var(--v-mute,#6E7686);line-height:1.55}' +
        '.v348opdel{flex:none;height:28px;padding:0 8px;border-radius:999px;border:1px solid #FCA5A5;background:#FEF2F2;color:#B91C1C;font-family:inherit;font-size:10.5px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] .v348opdel{background:#3B1D1D;border-color:#F87171;color:#FECACA}' +
        '#v348Sheet{position:fixed;inset:0;z-index:99993;display:flex;align-items:flex-end;justify-content:center;background:rgba(10,12,16,.5)}' +
        '#v348Sheet[hidden]{display:none!important}' +
        '#v348SheetCard{width:100%;max-width:480px;max-height:88dvh;overflow-y:auto;background:#FFFFFF;color:#111318;border-radius:22px 22px 0 0;padding:14px 14px calc(16px + env(safe-area-inset-bottom,0px));box-sizing:border-box;font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif;font-size:14px;line-height:1.4}' +
        'html[data-theme="dark"] #v348SheetCard{background:#16191F;color:#F2F4F8}' +
        '.v348shTitle{font-size:15px;font-weight:900;display:flex;align-items:center;gap:6px;margin-bottom:10px}' +
        '.v348shX{margin-left:auto;border:0;background:#ECEFF3;color:#111318;width:28px;height:28px;border-radius:50%;font-size:13px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] .v348shX{background:#242933;color:#F2F4F8}' +
        '.v348shField{margin-bottom:9px}' +
        '.v348shField label{display:block;font-size:11px;font-weight:900;color:#474E5C;margin-bottom:4px}' +
        'html[data-theme="dark"] .v348shField label{color:#BAC2CF}' +
        '.v348shInput{width:100%;box-sizing:border-box;height:40px;border-radius:12px;border:1px solid #CFD3DB;padding:0 11px;font-family:inherit;font-size:13.5px;font-weight:700;background:#F6F7F9;color:#111318;outline:none}' +
        'html[data-theme="dark"] .v348shInput{background:#1C2028;color:#F2F4F8;border-color:#3B4354}' +
        '.v348shRow{display:flex;gap:6px;flex-wrap:wrap}' +
        '.v348shChip{flex:1 1 0;min-width:88px;height:36px;border-radius:11px;border:1px solid #CFD3DB;background:#FFFFFF;color:#474E5C;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        'html[data-theme="dark"] .v348shChip{background:#1C2028;color:#BAC2CF;border-color:#3B4354}' +
        '.v348shChip.on{background:#FFD43B;border-color:#171200;color:#171200}' +
        '.v348shCity{display:flex;flex-wrap:wrap;gap:6px;max-height:50dvh;overflow-y:auto;padding-bottom:2px}' +
        '.v348shCity .v348shChip{flex:0 0 auto;min-width:0;padding:0 12px}' +
        '.v348shBtn{flex:1;height:42px;border-radius:13px;border:1px solid #CFD3DB;background:#FFFFFF;color:#111318;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] .v348shBtn{background:#1C2028;color:#F2F4F8;border-color:#3B4354}' +
        '.v348shBtn.pri{background:#FFD43B;border-color:#171200;color:#171200}' +
        '.v348shBtn[disabled]{opacity:.5}' +
        '.v348shBtns{display:flex;gap:6px;margin-top:12px}' +
        '.v348shNote{font-size:11px;font-weight:700;color:#6E7686;line-height:1.45;margin:6px 0;word-break:keep-all}' +
        '.v348shAck{display:flex;align-items:flex-start;gap:8px;font-size:12px;font-weight:800;line-height:1.45;margin:10px 0 2px;cursor:pointer}' +
        '.v348shAck input{width:18px;height:18px;margin:2px 0 0;flex:none}' +
        '.v348shDis{border:1.5px solid #F59E0B;border-radius:12px;background:#FFF3D6;color:#7C2D12;padding:9px 10px;font-size:11.5px;font-weight:800;line-height:1.5;word-break:keep-all}' +
        'html[data-theme="dark"] .v348shDis{background:#3A2A12;color:#FDE68A;border-color:#92610C}' +
        '.v348shErr{font-size:11.5px;font-weight:800;color:#C81E1E;min-height:14px;margin-top:4px}' +
        '.v348shAv{display:flex;align-items:center;gap:9px;margin:2px 0 4px}' +
        '.v348shAv .v348mav{width:56px;height:56px;font-size:28px}' +
        '.v348shAv button{height:34px;padding:0 11px;border-radius:999px;border:1px solid #CFD3DB;background:#FFFFFF;color:#111318;font-family:inherit;font-size:11.5px;font-weight:800;cursor:pointer}' +
        'html[data-theme="dark"] .v348shAv button{background:#1C2028;color:#F2F4F8;border-color:#3B4354}' +
        '#v348MeetRoom{--bg:#F2F3F5;--surface:#FFFFFF;--surface2:#F6F7F9;--line:#E1E4EA;--line2:#CFD3DB;--text:#111318;--sub:#474E5C;--mute:#6E7686;--accent:#FFD43B;--accent-ink:#171200;--mine:#FFE45C;--mine-line:#DCC014;--bubble:#FFFFFF;--bubble-line:#DFE2E8;--chip:#ECEFF3;--danger:#C81E1E;--on-bg:#FFF0AE;position:fixed;inset:0;z-index:99991;display:flex;flex-direction:column;background:var(--bg);color:var(--text);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR","Apple SD Gothic Neo",sans-serif;-webkit-font-smoothing:antialiased;font-size:14px;line-height:1.4;letter-spacing:-.15px}' +
        'html[data-theme="dark"] #v348MeetRoom{--bg:#0C0E12;--surface:#16191F;--surface2:#1C2028;--line:#292E39;--line2:#3B4354;--text:#F2F4F8;--sub:#BAC2CF;--mute:#8C95A6;--accent:#FFD43B;--accent-ink:#171200;--mine:#FFD43B;--mine-line:#C9A300;--bubble:#212632;--bubble-line:#333A4A;--chip:#242933;--danger:#FF7066;--on-bg:#3B3413}' +
        '#v348MeetRoom[hidden]{display:none!important}' +
        '#v348MeetRoom *{box-sizing:border-box}' +
        '#v348MeetRoom .v348mrhead{flex:none;display:flex;align-items:center;gap:4px;padding:6px 8px;background:var(--surface);border-bottom:1px solid var(--line);min-height:54px}' +
        '#v348MeetRoom .v348iconbtn{flex:none;width:32px;height:32px;border-radius:11px;border:1px solid var(--line);background:var(--surface);color:var(--text);display:flex;align-items:center;justify-content:center;cursor:pointer;padding:0;font-size:0}' +
        '#v348MeetRoom .v348iconbtn.off{background:var(--chip);color:var(--mute)}' +
        '#v348MeetRoom .v348rtitle{flex:1;min-width:0;padding-left:2px}' +
        '#v348MeetRoom .v348rtitle b{display:block;font-size:14px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '#v348MeetRoom .v348rtitle small{display:block;font-size:10px;color:var(--sub);font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '#v348MeetRoom .v348rhbtn{flex:none;height:30px;padding:0 7px;border-radius:999px;border:1px solid var(--line);background:var(--surface);font-size:10.5px;font-weight:900;font-family:inherit;color:var(--sub);cursor:pointer;white-space:nowrap}' +
        '#v348MeetRoom .v348rhbtn.danger{color:var(--danger)}' +
        '#v348MeetRoom .v348rhbtn.off{background:var(--chip);color:var(--mute)}' +
        '#v348MeetRoom .v348banner{flex:none;padding:7px 10px;background:var(--on-bg);color:var(--text);border-bottom:1px solid var(--line);font-size:10.5px;font-weight:800;line-height:1.35;word-break:keep-all}' +
        '#v348MeetRoom .v348msgs{flex:1;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:10px 10px 14px;display:flex;flex-direction:column;gap:7px;background:var(--bg);overscroll-behavior:contain}' +
        '#v348MeetRoom .v348daysep{align-self:center;font-size:10.5px;font-weight:800;color:var(--sub);background:var(--chip);border-radius:999px;padding:2px 10px}' +
        '#v348MeetRoom .ch3-msg{display:flex;flex-direction:column;max-width:82%;align-self:flex-start}' +
        '#v348MeetRoom .ch3-msg.mine{align-self:flex-end;align-items:flex-end}' +
        '#v348MeetRoom .ch3-sender{font-size:10.5px;font-weight:800;color:var(--sub);margin:0 4px 2px}' +
        '#v348MeetRoom .ch3-bubble{padding:8px 11px;border-radius:16px;border:1px solid var(--bubble-line);background:var(--bubble);font-size:13.5px;font-weight:500;color:var(--text);word-break:break-word;white-space:pre-wrap}' +
        '#v348MeetRoom .ch3-msg.mine .ch3-bubble{background:var(--mine);border-color:var(--mine-line);color:var(--accent-ink);font-weight:600}' +
        '#v348MeetRoom .ch3-bubble.v347translated{display:flex;flex-direction:column;gap:3px}' +
        '#v348MeetRoom .v347tr-main{font-weight:600;line-height:1.38}' +
        '#v348MeetRoom .v347tr-orig{font-size:10.5px;font-weight:600;color:var(--mute);line-height:1.3;opacity:.85}' +
        '#v348MeetRoom .v347tr-tag{font-size:9.5px;font-weight:800;color:var(--sub)}' +
        '#v348MeetRoom .v348mtime{display:flex;align-items:center;gap:3px;font-size:9.5px;color:var(--mute);font-weight:700;margin:2px 5px 0}' +
        '#v348MeetRoom .v348mact{border:0;background:transparent;color:var(--mute);font-size:11px;cursor:pointer;padding:2px 3px;font-family:inherit}' +
        '#v348MeetRoom .v348composer{flex:none;display:flex;align-items:flex-end;gap:6px;padding:7px 8px calc(7px + env(safe-area-inset-bottom,0px));background:var(--surface);border-top:1px solid var(--line)}' +
        '#v348MeetRoom .v348composer textarea{flex:1;min-height:38px;max-height:92px;resize:none;border:1px solid var(--line);border-radius:19px;padding:9px 12px;font-family:inherit;font-size:13.5px;font-weight:600;color:var(--text);background:var(--surface2);outline:none}' +
        '#v348MeetRoom .v348send{flex:none;height:38px;padding:0 13px;border-radius:19px;border:1px solid var(--accent-ink);background:var(--accent);color:var(--accent-ink);font-weight:900;font-size:12.5px;font-family:inherit;cursor:pointer}' +
        '#v348MeetRoom .v348mnotice{position:absolute;inset:54px 0 0 0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;background:var(--bg);padding:24px;text-align:center;font-size:13px;font-weight:800;line-height:1.5}' +
        '#v348MeetRoom .v348mnotice[hidden]{display:none!important}' +
        '#v348MeetRoom .v348mnotice button{height:40px;padding:0 16px;border-radius:12px;border:1px solid var(--accent-ink);background:var(--accent);color:var(--accent-ink);font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}';
      var st = document.createElement('style'); st.id = 'v348MeetCss'; st.textContent = css;
      (document.head || document.documentElement).appendChild(st);
    } catch (e) {}
  }

  /* ------------------------------------------------------------------ *
   *  도시
   * ------------------------------------------------------------------ */
  function ticketCity() {
    try { var o = JSON.parse(localStorage.getItem('jb310_meet_ticket_v1') || 'null'); if (o && o.city && Number(o.exp) > Date.now()) return slugOf(o.city); } catch (e) {}
    return '';
  }
  function autoCity() {
    var c = ticketCity(); if (c) return c;
    var s = slugOf(lsGet(LS_CITY) || ''); if (s) return s;
    try { if (window.v291 && typeof window.v291.commFilterCity === 'function') { var v = slugOf(window.v291.commFilterCity() || ''); if (v && v !== 'all') return v; } } catch (e0) {}
    return '';
  }
  function setCity(c, save) {
    var s = slugOf(c || '');
    S.city = s;
    if (save && s) lsSet(LS_CITY, s);
    S.loaded = false;
    S.rooms = [];
  }
  function cityNameNow() { return S.city ? cityName(S.city) : ''; }

  /* ------------------------------------------------------------------ *
   *  /meet API — 목록
   * ------------------------------------------------------------------ */
  function loadRooms(force) {
    if (S.loading) return;
    if (!S.city) { S.rooms = []; S.loaded = true; S.err = ''; repaintBox(); return; }
    S.loading = true; S.err = '';
    if (!S.loaded) repaintBox();
    var p = '/meet/rooms?kind=' + enc(S.kind || '');
    api(p).then(function (r) {
      S.loading = false; S.loaded = true;
      if (r.ok) {
        S.statusOk = true;
        var items = (r.d && r.d.items) || [];
        var out = [];
        for (var i = 0; i < items.length; i++) { if (!items[i] || !sameCity(items[i].city, S.city)) continue; if (S.kind && (items[i].kind === 'flash' ? 'flash' : 'meet') !== S.kind) continue; out.push(items[i]); }
        out.sort(function (a, b) { return (Number(b.createdAt) || 0) - (Number(a.createdAt) || 0); });
        S.rooms = out;
      } else if (r.net) {
        S.err = t('loadFail'); S.rooms = [];
      } else {
        S.err = t('loadFail'); S.rooms = [];
      }
      repaintBox();
    });
  }
  function meetStatusCheck() {
    api('/meet/status').then(function (r) {
      var d = r.d || {};
      S.statusOk = !!(r.ok && d.service === 'meet-chat' && d.do === true);
      repaintBox();
    });
  }

  /* ------------------------------------------------------------------ *
   *  단체방 탭 박스 (BeeChat 그룹 탭 안)
   * ------------------------------------------------------------------ */
  function avHtml(u) {
    var s = avSrc(u);
    if (!s) return '<span class="v348mav">🐝</span>';
    return '<span class="v348mav"><img src="' + esc(s) + '" alt="" referrerpolicy="no-referrer" onerror="this.parentNode.textContent=\'🐝\'"></span>';
  }
  function leftTxt(r) {
    var ms = Math.max(0, (Number(r.expiresAt) || 0) - Date.now());
    var mins = Math.round(ms / 60000);
    var s = (mins >= 60) ? t('leftH', { h: Math.floor(mins / 60) }) : t('leftM', { m: Math.max(1, mins) });
    return t('leftShort', { t: s });
  }
  function cardHtml(r) {
    if (!r || !r.id) return '';
    var kind = r.kind === 'flash' ? 'flash' : 'meet';
    var tags = '<span class="v348mtag ' + kind + '">' + esc(t(kind === 'flash' ? 'kindFlash' : 'kindMeet')) + '</span>' +
      '<span class="v348mtag">📍 ' + esc(cityName(r.city)) + '</span>' +
      (r.genderFilter === 'female' ? '<span class="v348mtag f">' + esc(t('genderFemale')) + '</span>' : (r.genderFilter === 'male' ? '<span class="v348mtag f">' + esc(t('genderMale')) + '</span>' : ''));
    var meta = [];
    if (r.place) meta.push('📍 ' + r.place);
    if (r.meetAt) meta.push('⏰ ' + r.meetAt);
    if (r.people != null && r.people !== '') meta.push('👥 ' + r.people);
    if (r.cost != null && r.cost !== '') meta.push('💸 ' + r.cost);
    var opBtn = isOp() ? '<button type="button" class="v348opdel" data-v348="meetDel" data-rid="' + esc(r.id) + '" aria-label="' + esc(t('opDel')) + '">🗑️</button>' : '';
    return '<div class="v348mr" data-v348="openRoom" data-rid="' + esc(r.id) + '" role="button" tabindex="0" aria-label="' + esc(r.title || '') + '">' + avHtml(r.avatarUrl) +
      '<div class="v348mrmid"><div class="v348mrtop"><b>' + esc(r.title || '') + '</b><span class="v348mleft">' + esc(leftTxt(r)) + '</span></div>' +
      '<div class="v348mtags">' + tags + '</div>' +
      '<div class="v348mmeta">' + (meta.length ? esc(meta.join(' · ')) : '') + (meta.length ? ' · ' : '') + esc(r.nickname || '') + '</div></div>' + opBtn + '</div>';
  }
  function listHtml() {
    if (S.loading && !S.loaded) return '<div class="v348mempty">' + esc(t('loading')) + '</div>';
    if (S.err) return '<div class="v348mempty">' + esc(S.err) + '</div>';
    if (!S.loaded) return '<div class="v348mempty">' + esc(t('loading')) + '</div>';
    if (!S.city) return '<div class="v348mempty">' + esc(t('cityUnknown')) + '</div>';
    if (!S.rooms.length) return '<div class="v348mempty">' + esc(t('noRooms')) + '</div>';
    var h = '';
    for (var i = 0; i < S.rooms.length; i++) h += cardHtml(S.rooms[i]);
    return h;
  }
  function paintBox() {
    var box = byId('v348MeetBox'); if (!box) return;
    var me = meetProf();
    var kindChip = function (k, label) { return '<button type="button" class="v348mchip' + (S.kind === k ? ' on' : '') + '" data-v348="kind" data-kind="' + k + '" aria-pressed="' + (S.kind === k) + '">' + esc(label) + '</button>'; };
    var html = '<div class="v348mb" id="v348MeetArea">' +
      '<div class="v348mbar">' +
      '<button type="button" class="v348mcity" id="v348CityBtn" data-v348="cityOpen">📍 <b>' + esc(cityNameNow() || t('cityPick')) + '</b> ▾</button>' +
      '<button type="button" class="v348mprof" id="v348ProfBtn" data-v348="profOpen">' + avHtml(me.av) + '<span>' + esc(me.nick) + '</span></button>' +
      /* v369: 아래 도시줄의 ＋방 만들기(#v348CreateBtn) 제거 — 위 v366-groups 머리줄의 「+ 방 만들기」 하나만 남긴다 */
      '</div>' +
      '<div class="v348mkinds">' +
      kindChip('', t('kindAll')) + kindChip('meet', t('kindMeet')) + kindChip('flash', t('kindFlash')) +
      '<button type="button" class="v348mchip ic" id="v348RefreshBtn" data-v348="refresh" aria-label="' + esc(t('refresh')) + '"><span class="ch3-ico">' + ico('refresh') + '</span></button>' +
      '</div>' +
      '<div class="v348mnote">' + esc(t('rule')) + ' · ' + esc(t('ttl')) + '</div>' +
      (isOp() ? '<div class="v348mnote" style="color:#7C3AED;font-weight:900">' + esc(t('opBadge')) + '</div>' : '') +
      '<div id="v348MeetList">' + listHtml() + '</div>' +
      '</div>';
    try {
      var st = ch3state();
      var gCount = 0;
      if (st && st.rooms) { for (var i = 0; i < st.rooms.length; i++) if (st.rooms[i] && st.rooms[i].type === 'group') gCount++; }
      if (gCount > 0) html += '<div class="ch3-section" style="margin-top:6px"><span>' + esc(t('beeGroups')) + '</span><small>' + gCount + '</small></div>';
    } catch (eC) {}
    box.innerHTML = html;
  }
  function repaintBox() { try { paintBox(); } catch (e) {} }
  function ensureBoxLoaded() {
    if (!S.city) { var c = autoCity(); if (c) setCity(c, false); }
    if (!S.city) { repaintBox(); return; }
    if (!S.loaded && !S.loading) loadRooms(true); else repaintBox();
  }

  /* ------------------------------------------------------------------ *
   *  Sheet (도시 선택 · 방 만들기 · 프로필 · 안전 확인)
   * ------------------------------------------------------------------ */
  function ensureSheet() {
    var sh = byId('v348Sheet'); if (sh) return sh;
    sh = document.createElement('div'); sh.id = 'v348Sheet'; sh.hidden = true;
    sh.innerHTML = '<div id="v348SheetCard" data-v348="sheetStop"></div>';
    document.body.appendChild(sh);
    return sh;
  }
  function closeSheet() { var sh = byId('v348Sheet'); if (sh) sh.hidden = true; S.sheet = null; }
  function openSheet(kind, data) {
    var sh = ensureSheet(); S.sheet = kind; if (data !== undefined) S.sheetD = data || {};
    var c = byId('v348SheetCard'); if (!c) return;
    c.innerHTML = sheetHtml(kind);
    sh.hidden = false;
    if (kind === 'profile') { S.profAv = meetProf().av; paintProfAv(); }
    if (kind === 'create') { paintCreateChips(); }
  }
  function shHead(title, iconName) {
    return '<div class="v348shTitle">' + ico(iconName || 'users') + ' ' + esc(title) + '<button type="button" class="v348shX" data-v348="sheetClose" aria-label="close">' + ico('x') + '</button></div>';
  }
  function sheetHtml(kind) {
    if (kind === 'city') {
      var h = shHead(t('cityPick'), 'users');
      h += '<button type="button" class="v348shBtn" id="v348CityGeo" data-v348="cityGeo" style="flex:none;width:100%;margin-bottom:8px">' + esc(t('cityGeo')) + '</button>';
      h += '<div class="v348shCity">';
      for (var i = 0; i < CITY.length; i++) {
        var on = S.city === CITY[i].s ? ' on' : '';
        h += '<button type="button" class="v348shChip' + on + '" data-v348="cityPick" data-city="' + CITY[i].s + '">' + esc(CITY[i].n[LANGS.indexOf(lang())] || CITY[i].n[1]) + '</button>';
      }
      h += '</div>';
      return h;
    }
    if (kind === 'create') {
      var d = S.sheetD || {};
      var ck = d.kind === 'flash' ? 'flash' : 'meet';
      var h2 = shHead(t('createTitle'), 'users');
      h2 += '<div class="v348shNote">📍 ' + esc(cityNameNow() || t('eFieldCity')) + '</div>';
      h2 += '<div class="v348shField"><input class="v348shInput" id="v348Ct" type="text" maxlength="60" placeholder="' + esc(t('fTitle')) + '" value="' + esc(d.title || '') + '"></div>';
      h2 += '<div class="v348shField"><input class="v348shInput" id="v348Cpl" type="text" maxlength="80" placeholder="' + esc(t('fPlace')) + '" value="' + esc(d.place || '') + '"></div>';
      /* v379: 종류(동행/번개)에 따라 날짜 칸을 나눈다 — 번개는 날짜+시각(지금부터 48시간 안),
         동행은 출발일 ~ 종료일 날짜 범위(제한 없음) · 폼 안의 중복 [동행|번개] 토글과 중복 날짜 글자칸은 없앤다 */
      var v370n = new Date();
      var v370pad = function(x){ return (x < 10 ? '0' : '') + x; };
      var v370ymd = function(dt){ return dt.getFullYear() + '-' + v370pad(dt.getMonth() + 1) + '-' + v370pad(dt.getDate()); };
      var v370today = v370ymd(v370n), v370max = v370ymd(new Date(v370n.getTime() + 2 * 86400000));
      if (ck === 'flash') {
        h2 += '<div class="v348shField"><label for="v348Cdate">' + esc(t('flashDateLbl')) + '</label><div class="v348shRow">' +
          '<input class="v348shInput" id="v348Cdate" type="date" min="' + v370today + '" max="' + v370max + '" value="' + esc(d.date || '') + '" style="flex:1;min-width:0">' +
          '<input class="v348shInput" id="v348Ctime" type="time" aria-label="' + esc(t('flashTimeLbl')) + '" value="' + esc(d.time || '') + '" style="flex:0 0 104px"></div></div>';
        h2 += '<div class="v348shNote" id="v348FlashHint">⚡ ' + esc(t('flashHint')) + '</div>';
      } else {
        h2 += '<div class="v348shField"><label for="v348Cfrom">' + esc(t('rangeLbl')) + '</label><div class="v348shRow">' +
          '<input class="v348shInput" id="v348Cfrom" type="date" aria-label="' + esc(t('lblFrom')) + '" min="' + v370today + '" value="' + esc(d.from || '') + '" style="flex:1;min-width:0">' +
          '<span aria-hidden="true" style="flex:0 0 auto;font-weight:900;color:var(--sub,#6b7280)">~</span>' +
          '<input class="v348shInput" id="v348Cto" type="date" aria-label="' + esc(t('lblTo')) + '" value="' + esc(d.to || '') + '" style="flex:1;min-width:0"></div></div>';
        h2 += '<div class="v348shNote" id="v348MeetTtlHint">' + esc(t('ttlMeet')) + '</div>';
      }
      /* v379: 날짜를 글로 다시 적던 중복 줄(#v348Cat)은 숨긴다 — 값은 제출 때 날짜/시각으로 채운다 */
      h2 += '<input type="hidden" id="v348Cat" value="' + esc(d.meetAt || '') + '">';
      h2 += '<div class="v348shRow" style="margin-bottom:9px"><div style="flex:1;min-width:0"><input class="v348shInput" id="v348Cpc" type="text" maxlength="20" inputmode="numeric" placeholder="' + esc(t('fPeople')) + '" value="' + esc(d.people || '') + '"></div>' +
        '<div style="flex:1;min-width:0"><input class="v348shInput" id="v348Ccost" type="text" maxlength="30" placeholder="' + esc(t('fCost')) + '" value="' + esc(d.cost || '') + '"></div></div>';
      /* v387 58-2: 성별 옵션은 v312 합의대로 「누구나 / 여성만」 2가지만 — 「남성만」 버튼 제거 */
      h2 += '<div class="v348shField"><label>' + esc(t('genderLabel')) + '</label><div class="v348shRow" id="v348CGf" role="group" aria-label="' + esc(t('genderLabel')) + '">' +
        '<button type="button" class="v348shChip" data-v348="cGf" data-gf="all" aria-pressed="false">' + esc(t('genderAll')) + '</button>' +
        '<button type="button" class="v348shChip" data-v348="cGf" data-gf="female" aria-pressed="false">' + esc(t('genderFemale')) + '</button>' +
        '</div></div>';
      /* v389 58-2 후속: 여성만 선택 시 규칙 동의 체크 표시 */
      h2 += '<div id="v348GfRuleWrap" class="v348shField" style="display:none"><label style="display:flex;gap:7px;align-items:flex-start;font-size:11.5px;font-weight:800;line-height:1.45"><input type="checkbox" id="v348Cgfr" style="flex:none;margin-top:2px"' + (d.gfr ? ' checked' : '') + '><span>' + esc(t('gfRule')) + '</span></label></div>';
      h2 += '<div class="v348shNote">' + esc(t('dailyHint')) + ' · ' + esc(t(ck === 'flash' ? 'ttlFlash' : 'ttlMeet')) + '</div>';
      h2 += '<div class="v348shDis">' + esc(t('disclaimer')) + '</div>';
      h2 += '<label class="v348shAck"><input type="checkbox" id="v348Cack"' + (d.ack ? ' checked' : '') + '><span>' + esc(t('ackText')) + '</span></label>';
      h2 += '<div class="v348shErr" id="v348Cerr"></div>';
      h2 += '<div class="v348shBtns"><button type="button" class="v348shBtn" data-v348="sheetClose">' + esc(t('cancel')) + '</button>' +
        '<button type="button" class="v348shBtn pri" id="v348Cok" data-v348="createSubmit">' + esc(t('createBtn')) + '</button></div>';
      return h2;
    }
    if (kind === 'profile') {
      var p = meetProf();
      var h3 = shHead(t('profile'), 'users');
      h3 += '<div class="v348shField"><label>' + esc(t('nickPh')) + '</label><input class="v348shInput" id="v348Pn" type="text" maxlength="16" value="' + esc(p.nick) + '"></div>';
      h3 += '<div class="v348shField"><label>' + esc(t('genderLabel')) + '</label><select class="v348shInput" id="v348Pg">' +
        '<option value="unset"' + (p.g === 'unset' ? ' selected' : '') + '>' + esc(t('gUnset')) + '</option>' +
        '<option value="female"' + (p.g === 'female' ? ' selected' : '') + '>' + esc(t('gFemale')) + '</option>' +
        '<option value="male"' + (p.g === 'male' ? ' selected' : '') + '>' + esc(t('gMale')) + '</option></select></div>';
      h3 += '<div class="v348shAv"><span id="v348Pav">' + avHtml(p.av) + '</span>' +
        '<input id="v348Pf" type="file" accept="image/*" style="display:none">' +
        '<button type="button" data-v348="profPick">' + esc(t('avPick')) + '</button>' +
        '<button type="button" data-v348="profClear">✕</button></div>';
      h3 += '<div class="v348shErr" id="v348Perr"></div>';
      h3 += '<div class="v348shBtns"><button type="button" class="v348shBtn" data-v348="sheetClose">' + esc(t('cancel')) + '</button>' +
        '<button type="button" class="v348shBtn pri" id="v348Pok" data-v348="profSave">' + esc(t('save')) + '</button></div>';
      return h3;
    }
    if (kind === 'ack') {
      var a = S.sheetD || {};
      var h4 = shHead(t('ackTitle'), 'lock');
      h4 += '<div style="font-size:14px;font-weight:900;margin:0 0 8px;word-break:break-word">' + esc(a.title || '') + '</div>';
      h4 += '<div class="v348shDis">' + esc(t('disclaimer')) + '</div>';
      h4 += '<label class="v348shAck"><input type="checkbox" id="v348Aack"><span>' + esc(t('ackText')) + '</span></label>';
      h4 += '<div class="v348shBtns"><button type="button" class="v348shBtn" data-v348="sheetClose">' + esc(t('cancel')) + '</button>' +
        '<button type="button" class="v348shBtn pri" id="v348Aok" data-v348="ackOk" disabled>' + esc(t('enterBtn')) + '</button></div>';
      return h4;
    }
    /* v389 58-2 후속: 여성 전용 방 — 규칙 동의 + 입장 신청 */
    if (kind === 'femEntry') {
      var fe = S.sheetD || {}; var meF = meetProf(); var isF = (String(meF.g || '') === 'female');
      var h5 = shHead(t('gfEntryTitle'), 'lock');
      h5 += '<div style="font-size:14px;font-weight:900;margin:0 0 8px;word-break:break-word">' + esc(fe.title || '') + '</div>';
      h5 += '<div class="v348shDis">' + esc(t('gfRule')) + '</div>';
      h5 += '<div class="v348shDis" style="margin-top:6px">' + esc(t('gfReport')) + '</div>';
      if (!isF) h5 += '<div class="v348shErr" id="v348FeErr">' + esc(t('gfOnlyWomen')) + '</div>';
      else h5 += '<label class="v348shAck"><input type="checkbox" id="v348FeAck"><span>' + esc(t('gfEntryAgree')) + '</span></label><div class="v348shErr" id="v348FeErr"></div>';
      h5 += '<div class="v348shBtns"><button type="button" class="v348shBtn" data-v348="sheetClose">' + esc(t('cancel')) + '</button>' +
        (isF ? '<button type="button" class="v348shBtn pri" id="v348FeOk" data-v348="femReq">' + esc(t('gfReqBtn')) + '</button>' : '') + '</div>';
      return h5;
    }
    if (kind === 'femWait') {
      var fw = S.sheetD || {};
      var h6 = shHead(t('gfWaitTitle'), 'lock');
      h6 += '<div style="font-size:14px;font-weight:900;margin:0 0 8px;word-break:break-word">' + esc(fw.title || '') + '</div>';
      if (fw.rejected) {
        h6 += '<div class="v348shDis" style="color:#B91C1C">' + esc(t('gfRejected')) + '</div>';
        h6 += '<div class="v348shBtns"><button type="button" class="v348shBtn" data-v348="sheetClose">' + esc(t('close')) + '</button>' +
          '<button type="button" class="v348shBtn pri" data-v348="femReapply">' + esc(t('gfReAgain')) + '</button></div>';
      } else {
        h6 += '<div class="v348shDis">' + esc(t('gfWaitMsg')) + '</div>';
        h6 += '<div class="v348shDis" style="margin-top:6px">' + esc(t('gfReport')) + '</div>';
        h6 += '<div class="v348shBtns"><button type="button" class="v348shBtn" data-v348="femCancelReq">' + esc(t('gfCancelReq')) + '</button>' +
          '<button type="button" class="v348shBtn pri" data-v348="femCheck">' + esc(t('gfCheck')) + '</button></div>';
      }
      return h6;
    }
    if (kind === 'femHost') {
      var h7 = shHead(t('gfHostTitle'), 'users'); var st7 = femLoad(); var pend7 = st7.pending[String(S.rid || '')] || {};
      var ks = []; for (var k7 in pend7) if (Object.prototype.hasOwnProperty.call(pend7, k7)) ks.push(k7);
      if (!ks.length) h7 += '<div class="v348shDis">' + esc(t('gfHostNone')) + '</div>';
      for (var q7 = 0; q7 < ks.length; q7++) {
        var u7 = ks[q7]; var p7 = pend7[u7] || {};
        h7 += '<div style="display:flex;align-items:center;gap:8px;padding:8px 0;border-bottom:1px solid rgba(128,128,128,.2)"><b style="flex:1;font-size:13px;font-weight:900">' + esc(p7.nick || u7) + '</b>' +
          '<button type="button" class="v348shBtn" data-v348="femReject" data-uid="' + esc(u7) + '">' + esc(t('gfReject')) + '</button>' +
          '<button type="button" class="v348shBtn pri" style="width:auto;padding:0 12px" data-v348="femApprove" data-uid="' + esc(u7) + '">' + esc(t('gfApprove')) + '</button></div>';
      }
      h7 += '<div class="v348shBtns"><button type="button" class="v348shBtn" data-v348="sheetClose">' + esc(t('close')) + '</button></div>';
      return h7;
    }
    return '';
  }
  function paintCreateChips() {
    var d = S.sheetD || {};
    /* v387 58-2: 「남성만」 제거 — 예전 초안에 male 이 남아 있으면 모두(all)로 되돌린다 */
    if (d.gf === 'male') d.gf = 'all';
    var gfCur = (d.gf === 'female') ? 'female' : 'all';
    var gfs = document.querySelectorAll('#v348CGf [data-v348="cGf"]');
    for (var i = 0; i < gfs.length; i++) {
      var onGf = gfs[i].getAttribute('data-gf') === gfCur;
      gfs[i].className = 'v348shChip' + (onGf ? ' on' : '');
      gfs[i].setAttribute('aria-pressed', onGf ? 'true' : 'false');
    }
    /* v389 58-2 후속: 여성만 선택 시 규칙 동의 체크 표시 */
    var rw = byId('v348GfRuleWrap'); if (rw) rw.style.display = (gfCur === 'female') ? '' : 'none';
    /* v379: 폼 안 [동행|번개] 토글을 없앴으므로 칠할 칩도 없다 */
  }
  function paintProfAv() { var box = byId('v348Pav'); if (box) box.innerHTML = avHtml(S.profAv); }
  function readCreateDraft() {
    var g = function (id) { var e = byId(id); return e ? String(e.value || '') : ''; };
    var ck = byId('v348Cack');
    var d = S.sheetD || {};
    var gfrEl = byId('v348Cgfr');
    return { title: g('v348Ct'), place: g('v348Cpl'), meetAt: g('v348Cat'), date: g('v348Cdate'), time: g('v348Ctime'), from: g('v348Cfrom'), to: g('v348Cto'), people: g('v348Cpc'), cost: g('v348Ccost'), gf: (d.gf === 'female' ? 'female' : 'all'), gfr: !!(gfrEl && gfrEl.checked), kind: d.kind === 'flash' ? 'flash' : 'meet', ack: !!(ck && ck.checked) };
  }
  function openCreateSheet(kind) {
    if (!S.city) { if (kind) S.pendingCreateKind = kind; openSheet('city'); return; }
    S.returnToCreate = false;
    if (S.createDraft) { S.sheetD = S.createDraft; S.createDraft = null; if (kind) S.sheetD.kind = kind === 'flash' ? 'flash' : 'meet'; }
    else S.sheetD = { gf: 'all', kind: (kind === 'flash' ? 'flash' : 'meet'), ack: false };
    openSheet('create');
  }
  /* v379: + 방 만들기에서 고른 종류(동행/번개)로 바로 연다 — 시트 안의 중복 토글 없음 */
  function openCreateForKind(kind) {
    kind = kind === 'flash' ? 'flash' : 'meet';
    S.pendingCreateKind = '';
    openCreateSheet(kind);
    return true;
  }
  function submitCreate() {
    var d = readCreateDraft();
    var me = meetProf();
    var err = byId('v348Cerr'); if (err) err.textContent = '';
    var title = d.title.replace(/\s+/g, ' ').trim();
    var city = slugOf(S.city || '');
    if (!city) { if (err) err.textContent = t('eFieldCity'); toast(t('eFieldCity')); return; }
    if (title.length < 2) { if (err) err.textContent = t('eFieldTitle'); toast(t('eFieldTitle')); return; }
    var kindV = d.kind === 'flash' ? 'flash' : 'meet';
    var fromV = '', toV = '', daysV = 0, meetAtV = String(d.meetAt || '').replace(/\s+/g, ' ').trim();
    if (kindV === 'flash') {
      /* v379: ⚡ 번개는 지금부터 48시간 안에 만나는 모임만 */
      try {
        var fw = (window.jb370Meet && typeof window.jb370Meet.flashWindow === 'function') ? window.jb370Meet.flashWindow(d.date, d.time, d.meetAt) : ({ ok: true });
        if (fw && fw.ok === false) { if (err) err.textContent = fw.msg; toast(fw.msg); return; }
      } catch (eFw) { }
      meetAtV = (d.date ? (d.date + (d.time ? ' ' + d.time : '')) : meetAtV).slice(0, 40);
    } else {
      /* v379: 🤝 동행은 출발일 ~ 종료일 범위 · 날짜 제한 없음 · 종료일+24시간 뒤 자동 삭제 */
      fromV = String(d.from || '').trim(); toV = String(d.to || '').trim();
      if (!/^\d{4}-\d{2}-\d{2}$/.test(fromV)) { if (err) err.textContent = t('needFrom'); toast(t('needFrom')); return; }
      if (!/^\d{4}-\d{2}-\d{2}$/.test(toV)) { if (err) err.textContent = t('needTo'); toast(t('needTo')); return; }
      if (toV < fromV) { if (err) err.textContent = t('badRange'); toast(t('badRange')); return; }
      daysV = Math.max(1, daysBetween(fromV, toV));
      meetAtV = (fromV === toV ? fromV : (fromV + ' ~ ' + toV)).slice(0, 40);
    }
    if (!d.ack) { toast(t('ackText')); return; }
    if (d.gf === 'female' && !d.gfr) { if (err) err.textContent = t('gfRuleNeed'); toast(t('gfRuleNeed')); return; }
    if (d.gf !== 'all' && me.g !== d.gf) {
      toast(t(d.gf === 'female' ? 'genderFOnly' : 'genderMOnly'));
      S.createDraft = d; S.returnToCreate = true;
      openSheet('profile');
      return;
    }
    var body = {
      uid: me.uid, gender: me.g, nickname: me.nick, avatarUrl: me.av, avatar: me.av, photo: me.av,
      title: title, city: city, kind: kindV, genderFilter: d.gf || 'all',
      date: kindV === 'flash' ? String(d.date || '') : '', time: kindV === 'flash' ? String(d.time || '') : '',
      from: fromV, to: toV, days: daysV,
      place: d.place.replace(/\s+/g, ' ').trim(), meetAt: meetAtV,
      people: d.people.replace(/\s+/g, ' ').trim(), cost: d.cost.replace(/\s+/g, ' ').trim(),
      desc: ''
    };
    var okBtn = byId('v348Cok'); if (okBtn) okBtn.disabled = true;
    api('/meet/rooms', body).then(function (r) {
      if (okBtn) okBtn.disabled = false;
      if (r.ok && r.d && r.d.room) {
        var room = r.d.room;
        closeSheet(); S.createDraft = null;
        S.city = city; lsSet(LS_CITY, city);
        S.rooms.unshift(room);
        ackAdd(room.id);
        doOpenRoom(room.id);
        return;
      }
      var e = (r.d && r.d.error) || '';
      var msg = e === 'gender_restricted' ? t((r.d && r.d.genderFilter) === 'male' ? 'genderMOnly' : 'genderFOnly')
        : e === 'bad_fields' ? t('eFieldTitle') : eTxt(e);
      if (err) err.textContent = msg;
      toast(msg);
    });
  }
  function saveProfileFromSheet() {
    var nk = byId('v348Pn'); var pg = byId('v348Pg');
    var nick = nk ? String(nk.value || '').replace(/\s+/g, ' ').trim() : '';
    if (nick.length < 2) { toast(t('eFieldNick')); return; }
    var g = normG(pg ? pg.value : 'unset');
    saveProf({ nick: nick, g: g, av: S.profAv || '' });
    toast(t('profileSaved'));
    if (S.returnToCreate && S.createDraft) {
      S.returnToCreate = false;
      var draft = S.createDraft; S.createDraft = null;
      S.sheetD = draft;
      openSheet('create');
      return;
    }
    closeSheet();
    repaintBox();
    if (S.rid && S.ws && S.ws.readyState === 1) {
      var me = meetProf();
      try { S.ws.send(JSON.stringify({ t: 'hello', nickname: me.nick, avatarUrl: me.av, avatar: me.av, gender: me.g })); } catch (eHi) {}
    }
  }

  /* ------------------------------------------------------------------ *
   *  방 오버레이 (실시간 대화)
   * ------------------------------------------------------------------ */
  function ensureOverlay() {
    var ov = byId('v348MeetRoom'); if (ov) return ov;
    ov = document.createElement('div'); ov.id = 'v348MeetRoom'; ov.hidden = true;
    ov.setAttribute('role', 'dialog'); ov.setAttribute('aria-label', 'meet room');
    ov.innerHTML =
      '<div class="v348mrhead">' +
      '<button type="button" class="v348iconbtn" id="v348MrBack" data-v348="back" aria-label="back">' + ico('back') + '</button>' +
      '<div class="v348rtitle"><b id="v348MrTitle"></b><small id="v348MrSub"></small></div>' +
      '<button type="button" class="v348iconbtn" id="v348MrBell" data-v348="mute" aria-label="bell">' + ico('bell') + '</button>' +
      '<button type="button" class="v348rhbtn off" id="v348AutoTrToggle" data-v348="autoTr" aria-pressed="true">🌐 ' + esc(t('autoTr')) + ' ON</button>' +
      '<button type="button" class="v348rhbtn danger" id="v348MrClose" data-v348="closeRoom" style="display:none">' + esc(t('closeRoom')) + '</button>' +
      '</div>' +
      '<div class="v348banner">' + esc(t('rule')) + '</div>' +
      /* v389 58-2 후속: 방장에게 온 여성 전용 방 입장 신청 바 */
      '<div class="v348banner" id="v348FemBar" hidden></div>' +
      '<div class="v348msgs" id="v348Msgs"></div>' +
      '<div class="v348composer"><textarea id="v348Mi" rows="1" maxlength="300" placeholder="' + esc(t('msgPh')) + '"></textarea>' +
      '<button type="button" class="v348send" id="v348SendBtn" data-v348="send">' + esc(t('send')) + '</button></div>' +
      '<div class="v348mnotice" id="v348MrNotice" hidden></div>';
    document.body.appendChild(ov);
    return ov;
  }
  function showOverlay() { var ov = ensureOverlay(); ov.hidden = false; paintHead(); paintMsgs(); }
  function hideOverlay() { var ov = byId('v348MeetRoom'); if (ov) ov.hidden = true; }
  function overlayOpen() { var ov = byId('v348MeetRoom'); return !!(ov && !ov.hidden); }
  function paintHead() {
    var ov = ensureOverlay();
    var tEl = byId('v348MrTitle'), sEl = byId('v348MrSub'), bEl = byId('v348MrBell'), cEl = byId('v348MrClose');
    var r = S.room || {};
    if (tEl) tEl.textContent = r.title || ('🐝 ' + t('kindMeet'));
    if (sEl) {
      var bits = [];
      if (r.city) bits.push('📍 ' + cityName(r.city));
      if (S.online) bits.push(t('online', { n: S.online }));
      bits.push(S.conn === 'connected' ? t('connected') : (S.conn === 'connecting' ? t('connecting') : ''));
      if (S.exp) bits.push(leftTxt(r));
      sEl.textContent = bits.filter(function (x) { return !!x; }).join(' · ');
    }
    if (bEl) {
      var mu = S.rid ? mutedHas(S.rid) : false;
      bEl.className = 'v348iconbtn' + (mu ? ' off' : '');
      bEl.innerHTML = ico(mu ? 'bellOff' : 'bell');
    }
    if (cEl) {
      var me = meetProf();
      cEl.style.display = (r && r.ah && me.ah && String(r.ah) === String(me.ah)) ? '' : 'none';
    }
    var trBtn = byId('v348AutoTrToggle');
    if (trBtn) {
      var on = autoTrOn();
      trBtn.className = 'v348rhbtn' + (on ? '' : ' off');
      trBtn.textContent = '🌐 ' + t('autoTr') + ' ' + (on ? 'ON' : 'OFF');
      trBtn.setAttribute('aria-pressed', on ? 'true' : 'false');
    }
    try { updateFemBar(); } catch (eFb) { }
  }
  function fmtHHMM(ts) { var d = new Date(Number(ts) || Date.now()); var p = function (n) { return (n < 10 ? '0' : '') + n; }; return p(d.getHours()) + ':' + p(d.getMinutes()); }

  function msgBlockHtml(m) {
    var mine = !!m.mine;
    var h = '<div class="ch3-msg' + (mine ? ' mine' : '') + '" data-mid="' + esc(m.id) + '" data-ah="' + esc(m.ah || '') + '">';
    if (!mine) h += '<div class="ch3-sender">' + esc(m.nickname || '') + '</div>';
    h += '<div class="ch3-bubble">' + esc(m.text || '') + '</div>';
    h += '<div class="v348mtime"><span>' + esc(fmtHHMM(m.at)) + '</span>';
    if (!mine && m.id && String(m.id).indexOf('p_') !== 0) {
      h += '<button type="button" class="v348mact" data-v348="msgReport" data-mid="' + esc(m.id) + '">🚩</button>' +
        '<button type="button" class="v348mact" data-v348="msgBlock" data-ah="' + esc(m.ah || '') + '">🚫</button>';
    }
    if (isOp() && m.id && String(m.id).indexOf('p_') !== 0) {
      h += '<button type="button" class="v348mact" data-v348="msgDel" data-mid="' + esc(m.id) + '">🗑️</button>';
    }
    h += '</div></div>';
    return h;
  }
  function paintMsgs() {
    var box = byId('v348Msgs'); if (!box) return;
    var html = '';
    var me = meetProf();
    if (S.msgs.length) {
      for (var i = 0; i < S.msgs.length; i++) html += msgBlockHtml(S.msgs[i]);
    } else if (!S.dead) {
      html += '<div class="v348daysep">' + esc(t('firstMsg')) + '</div>';
    }
    for (var cid in S.pending) { if (Object.prototype.hasOwnProperty.call(S.pending, cid)) {
      var p = S.pending[cid];
      html += msgBlockHtml({ id: 'p_' + cid, mine: true, text: p.text, at: p.at, ah: me.ah });
    } }
    box.innerHTML = html;
    try { box.scrollTop = box.scrollHeight; } catch (e) {}
    applyAutoTr();
  }
  function showNotice(msg, title) {
    S.dead = true; closeWs();
    var n = byId('v348MrNotice'); if (!n) return;
    n.hidden = false;
    n.innerHTML = '<div style="font-size:34px">⏳</div><div>' + esc(msg || '') + '</div><button type="button" data-v348="back">' + esc(t('backGroups')) + '</button>';
    var msgs = byId('v348Msgs'); if (msgs) msgs.innerHTML = '';
    paintHead();
  }
  function hideNotice() { var n = byId('v348MrNotice'); if (n) n.hidden = true; }

  function autoTrOn() { try { if (window.jb347Ch3 && typeof window.jb347Ch3.autoTranslateOn === 'function') return !!window.jb347Ch3.autoTranslateOn(); } catch (e0) {} try { return localStorage.getItem('jb347_auto_tr') !== '0'; } catch (e1) { return true; } }
  function setAutoTr(on) { try { if (window.jb347Ch3 && typeof window.jb347Ch3.setAutoTranslate === 'function') { window.jb347Ch3.setAutoTranslate(!!on); return; } } catch (e0) {} lsSet('jb347_auto_tr', on ? '1' : '0'); }
  function applyAutoTr() {
    try {
      var jb = window.jb347Ch3; if (!jb || typeof jb.translate !== 'function') return;
      var box = byId('v348Msgs'); if (!box) return;
      var on = autoTrOn(); var to = (typeof jb.detectLang === 'function' ? '' : '') || lang();
      var nodes = box.querySelectorAll('.ch3-msg:not(.mine)');
      for (var i = 0; i < nodes.length; i++) {
        (function (node) {
          var bubble = null;
          for (var k = 0; k < node.children.length; k++) { if (String(node.children[k].className || '').split(/\s+/).indexOf('ch3-bubble') >= 0) { bubble = node.children[k]; break; } }
          if (!bubble) return;
          var orig = bubble.getAttribute('data-v348-orig');
          if (orig == null) { orig = String(bubble.textContent || ''); bubble.setAttribute('data-v348-orig', orig); }
          var clear = function () { if (bubble.getAttribute('data-v348-tr') === '1') { bubble.textContent = orig; bubble.removeAttribute('data-v348-tr'); bubble.removeAttribute('data-v348-sig'); bubble.classList.remove('v347translated'); } };
          if (!on) { clear(); return; }
          var from = '';
          try { from = (typeof jb.detectLang === 'function') ? jb.detectLang(orig) : ''; } catch (e1) { from = ''; }
          if (!from || from === to) { clear(); return; }
          var sig = to + '|' + orig;
          if (bubble.getAttribute('data-v348-sig') === sig && bubble.getAttribute('data-v348-tr') === '1') return;
          jb.translate(orig, to, function (val) {
            if (!val) return;
            try {
              if (!autoTrOn()) return;
              if (String(bubble.getAttribute('data-v348-orig') || '') !== orig) return;
              bubble.innerHTML = '<span class="v347tr-main">' + esc(val) + '</span><span class="v347tr-orig">' + esc(orig) + '</span><span class="v347tr-tag">' + esc(t('trTag')) + '</span>';
              bubble.setAttribute('data-v348-tr', '1'); bubble.setAttribute('data-v348-sig', sig);
              bubble.classList.add('v347translated');
            } catch (e2) {}
          });
        })(nodes[i]);
      }
    } catch (e) {}
  }

  function notifyIncoming(m) {
    try {
      if (!S.rid || mutedHas(S.rid)) return;
      var mode = 'sound';
      try { var st = ch3state(); if (st && st.notifyMode) mode = st.notifyMode; } catch (e0) {}
      if (mode === 'sound') mode = lsGet(LS_NOTIFY) || mode;
      if (mode === 'silent') return;
      if (mode === 'vibrate') { try { if (navigator.vibrate) navigator.vibrate(120); } catch (e1) {} return; }
      try {
        var AC = window.AudioContext || window.webkitAudioContext;
        if (AC) { var ctx = new AC(); var o = ctx.createOscillator(); var g = ctx.createGain(); o.type = 'sine'; o.frequency.value = 880; g.gain.value = 0.06; o.connect(g); g.connect(ctx.destination); o.start(); setTimeout(function () { try { o.stop(); ctx.close(); } catch (e2) {} }, 150); }
      } catch (e3) {}
    } catch (e) {}
  }

  function closeWs() { if (S.ws) { var w = S.ws; S.ws = null; try { w.onclose = null; w.onmessage = null; w.onopen = null; w.close(); } catch (e) {} } }
  function wsSend(o) { try { if (S.ws && (S.ws.readyState === 1 || S.ws.readyState === undefined)) { S.ws.send(JSON.stringify(o)); return true; } } catch (e) {} return false; }

  function pushMsg(m, isMine) {
    if (!m) return false;
    var me = meetProf();
    var id = String(m.id || ''); if (!id) return false;
    if (S.seen[id]) return false;
    S.seen[id] = 1;
    var ah = String(m.ah || m.uid || '').toLowerCase();
    var mine = (isMine != null) ? isMine : (ah === String(me.ah).toLowerCase());
    if (!mine && ah && blocksList().indexOf(ah) >= 0) return false;
    S.msgs.push({ id: id, ah: ah, nickname: m.nickname || m.nick || '', avatarUrl: m.avatarUrl || m.avatar || '', text: String(m.text != null ? m.text : (m.msg || '')), at: m.at || Date.now(), mine: mine });
    if (S.msgs.length > 150) S.msgs.shift();
    return true;
  }

  function doOpenRoom(id) {
    if (!id) return;
    closeSheet();
    closeWs();
    S.rid = id; S.room = null; S.msgs = []; S.seen = {}; S.pending = {}; S.dead = false; S.conn = 'connecting'; S.online = 0; S.exp = 0;
    hideNotice();
    showOverlay();
    var me = meetProf();
    api('/meet/rooms/' + enc(id) + '?uid=' + enc(me.uid) + '&gender=' + enc(me.g)).then(function (r) {
      if (S.rid !== id) return;
      if (r.ok && r.d && r.d.room) {
        S.room = r.d.room; S.exp = Number(r.d.room.expiresAt) || 0; S.online = r.d.online || 0;
        var hist = r.d.history || [];
        for (var i = 0; i < hist.length; i++) pushMsg(hist[i]);
        ackAdd(id);
        paintHead(); paintMsgs();
        connectWs();
        return;
      }
      var e = (r.d && r.d.error) || '';
      if (e === 'gender_restricted') showNotice(t((r.d && r.d.genderFilter) === 'male' ? 'genderMOnly' : 'genderFOnly'));
      else if (e === 'expired' || e === 'closed' || e === 'not_found') showNotice(t('expiredB') + ' · ' + t('notFound'));
      else if (r.net) showNotice(t('eNet'));
      else showNotice(eTxt(e));
    });
  }
  function connectWs() {
    if (!S.rid) return;
    closeWs();
    var me = meetProf();
    S.conn = 'connecting'; paintHead();
    if (window.__jb348FakeWs) {
      S.ws = { readyState: 1, sent: S.sent, send: function (s) { try { S.sent.push(JSON.parse(s)); } catch (e0) {} }, close: function () {} };
      S.conn = 'connected'; paintHead();
      return;
    }
    var u = worker().replace(/^http/i, 'ws') + '/meet/rooms/' + enc(S.rid) + '/ws?uid=' + enc(me.uid) + '&gender=' + enc(me.g) + '&nickname=' + enc(me.nick) + (appToken() ? '&tk=' + enc(appToken()) : '');
    var ws;
    try { ws = new WebSocket(u); } catch (e) { S.conn = 'error'; paintHead(); return; }
    S.ws = ws; var op = false;
    ws.onopen = function () { op = true; S.tries = 0; };
    ws.onmessage = function (ev) { var d = null; try { d = JSON.parse(ev.data); } catch (e0) { return; } if (S.ws === ws) onWs(d); };
    ws.onclose = function (ev) {
      if (S.ws !== ws) return; S.ws = null;
      var c = ev && ev.code;
      if (c === 4001 || c === 4002) { showNotice(t('expiredB')); return; }
      if (!op) S.tries++;
      if (!S.rid || S.dead) return;
      S.conn = 'connecting'; paintHead();
      setTimeout(function () { if (S.rid && S.ws === null && !S.dead) connectWs(); }, Math.min(15000, 1000 * Math.pow(2, Math.min(4, S.tries))));
    };
    ws.onerror = function () {};
  }

  function eTxt(code, genderFilter) {
    if (code === 'gender_restricted') return t(genderFilter === 'male' ? 'genderMOnly' : 'genderFOnly');
    if (code === 'filtered') return t('eFil');
    if (code === 'pii') return t('ePii');
    if (code === 'ad') return t('eAd');
    if (code === 'rate_limited') return t('eRate');
    if (code === 'daily_limit') return t('eDaily');
    if (code === 'blocked') return t('eBlocked');
    if (code === 'bad_fields') return t('eFieldTitle');
    if (code === 'bad_nick') return t('eFieldNick');
    if (code === 'network' || code === 'net') return t('eNet');
    return t('eGen');
  }

  function onWs(d) {
    if (!d || !d.t) return;
    var t0 = d.t;
    if (t0 === 'welcome') {
      S.room = d.room || S.room; S.exp = Number(d.expiresAt || (d.room && d.room.expiresAt) || S.exp) || 0;
      S.online = d.online || 0; S.dead = false; S.conn = 'connected';
      if (d.room && d.room.id) ackAdd(d.room.id);
      hideNotice();
      S.msgs = []; S.seen = {};
      var h = d.history || []; for (var i = 0; i < h.length; i++) pushMsg(h[i]);
      paintHead(); paintMsgs();
      var me = meetProf();
      wsSend({ t: 'hello', nickname: me.nick, avatarUrl: me.av, avatar: me.av, gender: me.g });
      return;
    }
    if (t0 === 'you') { paintHead(); return; }
    if (t0 === 'msg') {
      var m = d.m || {};
      if (d.cid && S.pending[d.cid]) { delete S.pending[d.cid]; if (S.pendTm[d.cid]) { clearTimeout(S.pendTm[d.cid]); delete S.pendTm[d.cid]; } }
      var added = pushMsg(m);
      if (added) {
        var me0 = meetProf();
        var isMine = String(m.ah || '').toLowerCase() === String(me0.ah).toLowerCase();
        paintMsgs();
        if (!isMine) notifyIncoming(m);
      } else if (d.cid) paintMsgs();
      return;
    }
    if (t0 === 'sys') {
      if (d.evt === 'expired' || d.evt === 'room_closed') { showNotice(t('expiredB')); return; }
      if (d.evt === 'expiring') { toast(t('expiring')); return; }
      return;
    }
    if (t0 === 'presence') { S.online = d.online || 0; paintHead(); return; }
    if (t0 === 'hide') {
      var hid = String(d.msgId || '');
      for (var k = 0; k < S.msgs.length; k++) { if (String(S.msgs[k].id) === hid) { S.msgs.splice(k, 1); break; } }
      paintMsgs(); return;
    }
    if (t0 === 'blocked') {
      var bah = String(d.ah || '').toLowerCase();
      S.msgs = S.msgs.filter(function (x) { return String(x.ah || '').toLowerCase() !== bah; });
      paintMsgs(); return;
    }
    if (t0 === 'report_ok') { toast(t('reportDone')); if (d.hidden) { onWs({ t: 'hide', msgId: d.msgId }); } return; }
    if (t0 === 'block_ok') { toast(t('blockDone')); if (d.ah) { var a = blocksList(); if (a.indexOf(String(d.ah)) < 0) { a.push(String(d.ah)); lsSet(LS_BLK, JSON.stringify(a.slice(-100))); } if (d.blocked) onWs({ t: 'blocked', ah: d.ah }); } return; }
    if (t0 === 'error') {
      if (d.cid && S.pending[d.cid]) { delete S.pending[d.cid]; if (S.pendTm[d.cid]) { clearTimeout(S.pendTm[d.cid]); delete S.pendTm[d.cid]; } paintMsgs(); }
      toast(eTxt(d.error, d.genderFilter));
      return;
    }
  }

  function sendFromInput() {
    var inp = byId('v348Mi'); if (!inp || !S.rid) return;
    var tx = String(inp.value || '').replace(/\s+/g, ' ').trim().slice(0, 300);
    if (!tx) return;
    var fe = lFil(tx); if (fe) { toast(t(fe)); return; }
    if (!S.ws || !(S.ws.readyState === 1 || S.ws.readyState === undefined)) { toast(t('eGen')); return; }
    var cid = 'c' + Date.now().toString(36) + Math.floor(Math.random() * 1e6).toString(36);
    S.pending[cid] = { text: tx, at: Date.now() };
    inp.value = '';
    paintMsgs();
    try { S.ws.send(JSON.stringify({ t: 'msg', text: tx, cid: cid })); } catch (e) { delete S.pending[cid]; paintMsgs(); toast(t('eGen')); return; }
    S.pendTm[cid] = setTimeout(function () { if (S.pending[cid]) { delete S.pending[cid]; paintMsgs(); toast(t('eGen')); } }, 7000);
  }

  function closeOverlay() {
    closeWs();
    hideOverlay();
    S.rid = ''; S.room = null; S.msgs = []; S.seen = {}; S.pending = {}; S.dead = false; S.conn = 'idle';
    repaintBox();
  }
  /* ===== v389 58-2 후속: 여성 전용 방 0원 검증 MVP (클라이언트 안전 상태) ===== */
  var LS_FEM = 'jb389_female_entry_v1';
  function femLoad() { var o = null; try { o = JSON.parse(localStorage.getItem(LS_FEM) || 'null'); } catch (e) { o = null; } if (!o || typeof o !== 'object') o = {}; if (!o.pending || typeof o.pending !== 'object') o.pending = {}; if (!o.approved || typeof o.approved !== 'object') o.approved = {}; if (!o.rejected || typeof o.rejected !== 'object') o.rejected = {}; return o; }
  function femSave(o) { try { localStorage.setItem(LS_FEM, JSON.stringify(o)); } catch (e) { } }
  function femArr(o, kind, rid) { var a = o[kind][rid]; return Array.isArray(a) ? a : []; }
  function femIsHost(r) { try { var me = meetProf(); var r2 = r || S.room || {}; if (!me || !me.uid) return false; var uid = String(r2.uid || r2.ownerUid || r2.hostUid || ''); if (uid && uid === String(me.uid)) return true; if (r2.ah && me.ah && String(r2.ah) === String(me.ah)) return true; } catch (e) { } return false; }
  function femFindRoom(id) { for (var i = 0; i < S.rooms.length; i++) if (S.rooms[i] && S.rooms[i].id === id) return S.rooms[i]; return null; }
  function openFemaleEntry(r) {
    if (!r || !r.id) return;
    var me = meetProf(); var st = femLoad(); var rid = String(r.id); var uid = String(me.uid || '');
    var pend = st.pending[rid] || {};
    var appr = femArr(st, 'approved', rid), rej = femArr(st, 'rejected', rid);
    S.sheetD = { id: rid, title: r.title || '', uid: r.uid || r.ownerUid || r.ah || '', host: femIsHost(r) };
    if (appr.indexOf(uid) >= 0 || femIsHost(r)) { ackAdd(rid); closeSheet(); doOpenRoom(rid); return; }
    if (pend[uid]) { S.sheetD.pending = true; S.sheetD.rejected = false; openSheet('femWait'); return; }
    if (rej.indexOf(uid) >= 0) { S.sheetD.pending = false; S.sheetD.rejected = true; openSheet('femWait'); return; }
    openSheet('femEntry');
  }
  function femSubmitReq() {
    var d = S.sheetD || {}; var id = String(d.id || ''); if (!id) return;
    var err = byId('v348FeErr'); var me = meetProf();
    if (String(me.g || '') !== 'female') { if (err) err.textContent = t('gfOnlyWomen'); toast(t('gfOnlyWomen')); return; }
    var ack = byId('v348FeAck'); if (!ack || !ack.checked) { if (err) err.textContent = t('gfRuleNeed'); toast(t('gfRuleNeed')); return; }
    if (femIsHost(null) || (d.uid && String(d.uid) === String(me.uid))) { ackAdd(id); closeSheet(); doOpenRoom(id); return; }
    var st = femLoad(); if (!st.pending[id]) st.pending[id] = {};
    st.pending[id][String(me.uid)] = { nick: me.nick || '', at: Date.now() };
    var rj = femArr(st, 'rejected', id); var ix = rj.indexOf(String(me.uid)); if (ix >= 0) rj.splice(ix, 1); st.rejected[id] = rj;
    femSave(st);
    d.pending = true; d.rejected = false; toast(t('gfReqSent'));
    openSheet('femWait');
  }
  function femCancelReq() {
    var d = S.sheetD || {}; var id = String(d.id || ''); var me = meetProf(); if (!id) return;
    var st = femLoad(); if (st.pending[id] && st.pending[id][String(me.uid)]) { delete st.pending[id][String(me.uid)]; femSave(st); }
    closeSheet(); toast(t('gfCancelReq'));
  }
  function femCheck() {
    var d = S.sheetD || {}; var id = String(d.id || ''); var me = meetProf(); if (!id) return;
    var st = femLoad(); var appr = femArr(st, 'approved', id); var rj = femArr(st, 'rejected', id);
    if (appr.indexOf(String(me.uid)) >= 0 || femIsHost(null)) { ackAdd(id); closeSheet(); doOpenRoom(id); return; }
    if (st.pending[id] && st.pending[id][String(me.uid)]) { if (rj.indexOf(String(me.uid)) >= 0) { d.pending = false; d.rejected = true; openSheet('femWait'); } else toast(t('gfWaitMsg')); return; }
    if (rj.indexOf(String(me.uid)) >= 0) { d.pending = false; d.rejected = true; openSheet('femWait'); return; }
    toast(t('gfWaitMsg'));
  }
  function femReapply() { var d = S.sheetD || {}; d.pending = false; d.rejected = false; openSheet('femEntry'); }
  function femHostList() { var d = S.sheetD || {}; openSheet('femHost'); }
  function femHostDecide(uid, ok) {
    var rid = String(S.rid || ''); if (!rid || !uid) return;
    var st = femLoad(); if (!st.pending[rid]) st.pending[rid] = {};
    var p = st.pending[rid][uid]; delete st.pending[rid][uid];
    var ap = femArr(st, 'approved', rid), rj = femArr(st, 'rejected', rid);
    if (ok) { if (ap.indexOf(uid) < 0) ap.push(uid); var rj2 = []; for (var i = 0; i < rj.length; i++) if (rj[i] !== uid) rj2.push(rj[i]); rj = rj2; }
    else { if (rj.indexOf(uid) < 0) rj.push(uid); var ap2 = []; for (var j = 0; j < ap.length; j++) if (ap[j] !== uid) ap2.push(ap[j]); ap = ap2; }
    st.approved[rid] = ap; st.rejected[rid] = rj; femSave(st);
    toast(ok ? ((p && p.nick) ? p.nick + ' · ' + t('gfApprove') : t('gfApprove')) : t('gfReject'));
    updateFemBar(); if (S.sheet === 'femHost') openSheet('femHost');
  }
  function updateFemBar() {
    try {
      var bar = byId('v348FemBar'); if (!bar) return;
      var r = S.room || {}; if (!S.rid || r.genderFilter !== 'female' || !femIsHost(r)) { bar.hidden = true; return; }
      var st = femLoad(); var pend = st.pending[S.rid] || {}; var n = 0; for (var k in pend) if (Object.prototype.hasOwnProperty.call(pend, k)) n++;
      if (!n) { bar.hidden = true; return; }
      bar.hidden = false;
      bar.innerHTML = '<button type="button" data-v348="femHostList" style="border:0;background:transparent;color:inherit;font-family:inherit;font-weight:900;font-size:12.5px;cursor:pointer">👩 ' + esc(t('gfHostBar', { n: n })) + '</button>';
    } catch (e) { }
  }
  function requestOpenRoom(id, title) {
    if (!id) return;
    var rf = femFindRoom(id);
    if (rf && rf.genderFilter === 'female') { openFemaleEntry(rf); return; }
    if (!ackHas(id)) { S.sheetD = { id: id, title: title || '' }; openSheet('ack'); return; }
    doOpenRoom(id);
  }
  function reportMsg(mid) {
    if (!mid) return;
    if (window.confirm && !window.confirm(t('reportAsk'))) return;
    if (wsSend({ t: 'report', msgId: mid })) return;
    var me = meetProf();
    api('/meet/rooms/' + enc(S.rid) + '/report', { uid: me.uid, msgId: mid }).then(function (r) { toast(r.ok ? t('reportDone') : eTxt(r.d && r.d.error)); if (r.ok && r.d && r.d.hidden) onWs({ t: 'hide', msgId: mid }); });
  }
  function blockAh(ah) {
    if (!ah) return;
    if (window.confirm && !window.confirm(t('blockAsk'))) return;
    var a = blocksList(); ah = String(ah).toLowerCase();
    if (a.indexOf(ah) < 0) { a.push(ah); lsSet(LS_BLK, JSON.stringify(a.slice(-100))); }
    for (var i = S.msgs.length - 1; i >= 0; i--) { if (String(S.msgs[i].ah || '').toLowerCase() === ah) S.msgs.splice(i, 1); }
    paintMsgs();
    if (wsSend({ t: 'block', ah: ah })) toast(t('blockDone'));
    else {
      var me = meetProf();
      api('/meet/rooms/' + enc(S.rid) + '/block', { uid: me.uid, targetAh: ah }).then(function (r) { toast(r.ok ? t('blockDone') : eTxt(r.d && r.d.error)); });
    }
  }
  function closeRoomNow() {
    if (!S.rid) return;
    if (window.confirm && !window.confirm(t('closeAsk'))) return;
    var me = meetProf(); var rid = S.rid;
    api('/meet/rooms/' + enc(rid) + '/close', { uid: me.uid }).then(function (r) {
      if (r.ok) { S.rooms = S.rooms.filter(function (x) { return !x || x.id !== rid; }); closeOverlay(); toast(t('opDelDone')); }
      else toast(eTxt(r.d && r.d.error));
    });
  }
  function deleteRoomOp(rid) {
    if (!rid || !isOp()) return;
    if (window.confirm && !window.confirm(t('opDelConfirm'))) return;
    var rmLocal = function (tag) { S.rooms = S.rooms.filter(function (x) { return !x || x.id !== rid; }); repaintBox(); toast(t(tag)); };
    if (!admKey()) { rmLocal('opDelPending'); return; }
    fetch(worker() + '/meet/rooms/' + enc(rid), { method: 'DELETE', headers: { 'Content-Type': 'application/json', 'X-JB-Admin-Key': admKey() }, body: JSON.stringify({ uid: meetProf().uid }) }).then(function (r) {
      if (r && r.ok) { rmLocal('opDelDone'); return; }
      if (r && (r.status === 404 || r.status === 405 || r.status === 501)) { rmLocal('opDelPending'); return; }
      if (r && r.status === 403) { toast(t('opDelFail')); return; }
      rmLocal('opDelFail');
    }, function () { rmLocal('opDelPending'); });
  }
  function deleteMsgOp(mid, btn) {
    if (!mid || !isOp()) return;
    if (window.confirm && !window.confirm(t('opDelMsgConfirm'))) return;
    var rmDom = function (tag) { S.msgs = S.msgs.filter(function (x) { return String(x.id) !== String(mid); }); paintMsgs(); toast(t(tag)); };
    if (!admKey() || !S.rid) { rmDom('opDelPending'); return; }
    fetch(worker() + '/meet/rooms/' + enc(S.rid) + '/messages/' + enc(mid), { method: 'DELETE', headers: { 'Content-Type': 'application/json', 'X-JB-Admin-Key': admKey() } }).then(function (r) {
      if (r && r.ok) { rmDom('opDelDone'); return; }
      if (r && (r.status === 404 || r.status === 405 || r.status === 501)) { rmDom('opDelPending'); return; }
      rmDom('opDelFail');
    }, function () { rmDom('opDelPending'); });
  }

  /* ------------------------------------------------------------------ *
   *  아바타 리사이즈 (256px JPEG · 32,000자 이하)
   * ------------------------------------------------------------------ */
  function rzAv(f) {
    return new Promise(function (res) {
      if (!f || !/^image\//.test(f.type || '')) { res(''); return; }
      var im = new Image(), fr = new FileReader(), q = [0.8, 0.6, 0.45, 0.32];
      fr.onload = function () {
        im.onload = function () {
          try {
            var d = Math.min(256, im.width, im.height), cv = document.createElement('canvas'), cx = cv.getContext('2d'), o = '';
            cv.width = cv.height = d;
            cx.drawImage(im, (im.width - d) / 2, (im.height - d) / 2, d, d, 0, 0, d, d);
            for (var i = 0; i < 4 && !o; i++) { var s = cv.toDataURL('image/jpeg', q[i]); if (s.length <= 32000) o = s; }
            if (!o) { cv.width = cv.height = 128; cx.drawImage(im, 0, 0, 128, 128); o = cv.toDataURL('image/jpeg', 0.32); if (o.length > 32000) o = ''; }
            res(o);
          } catch (e) { res(''); }
        };
        im.onerror = function () { res(''); };
        im.src = String(fr.result || '');
      };
      fr.onerror = function () { res(''); };
      fr.readAsDataURL(f);
    });
  }

  /* ------------------------------------------------------------------ *
   *  이벤트 (document 위임 — data-v348)
   * ------------------------------------------------------------------ */
  function onDocClick(ev) {
    var node = closest(ev.target, '[data-v348]');
    if (!node) return;
    var act = node.getAttribute('data-v348');
    if (act === 'sheetStop') return;
    if (act === 'sheetClose') { ev.preventDefault(); closeSheet(); return; }
    if (act === 'cityOpen') { ev.preventDefault(); openSheet('city'); return; }
    if (act === 'cityPick') { ev.preventDefault(); setCity(node.getAttribute('data-city') || '', true); closeSheet(); loadRooms(true); if (S.pendingCreateKind) { var pck = S.pendingCreateKind; S.pendingCreateKind = ''; openSheet('create', { gf: 'all', kind: pck, ack: false }); } return; }
    if (act === 'cityGeo') {
      ev.preventDefault();
      var geoBtn = byId('v348CityGeo'); if (geoBtn) geoBtn.textContent = t('cityLocating');
      try {
        if (!navigator.geolocation) throw 0;
        navigator.geolocation.getCurrentPosition(function (pos) {
          var c = pos && pos.coords, n = c ? nearestCity(Number(c.latitude), Number(c.longitude), 50) : null;
          if (n) { setCity(n.s, true); closeSheet(); loadRooms(true); toast('📍 ' + cityName(n.s)); } else { toast(t('cityUnknown')); }
        }, function () { toast(t('cityUnknown')); }, { enableHighAccuracy: true, timeout: 8000, maximumAge: 300000 });
      } catch (e) { toast(t('cityUnknown')); }
      return;
    }
    if (act === 'kind') { ev.preventDefault(); S.kind = node.getAttribute('data-kind') || ''; S.loaded = false; loadRooms(true); return; }
    if (act === 'refresh') { ev.preventDefault(); S.loaded = false; loadRooms(true); return; }
    if (act === 'createOpen') { ev.preventDefault(); openCreateSheet(); return; }
    if (act === 'profOpen') { ev.preventDefault(); S.returnToCreate = false; S.createDraft = null; openSheet('profile'); return; }
    if (act === 'cGf') { var d = S.sheetD || (S.sheetD = {}); var picked = node.getAttribute('data-gf') || 'all'; d.gf = (picked === 'female') ? 'female' : 'all'; paintCreateChips(); return; }
    if (act === 'createSubmit') { ev.preventDefault(); submitCreate(); return; }
    if (act === 'profPick') { ev.preventDefault(); var f = byId('v348Pf'); if (f) f.click(); return; }
    if (act === 'profClear') { ev.preventDefault(); S.profAv = ''; paintProfAv(); return; }
    if (act === 'profSave') { ev.preventDefault(); saveProfileFromSheet(); return; }
    if (act === 'ackOk') { ev.preventDefault(); var id = S.sheetD && S.sheetD.id; if (id) { ackAdd(id); closeSheet(); doOpenRoom(id); } return; }
    /* v389 58-2 후속: 여성 전용 방 입장 신청 · 수락 확인 · 방장 수락/거절 */
    if (act === 'femReq') { ev.preventDefault(); femSubmitReq(); return; }
    if (act === 'femCheck') { ev.preventDefault(); femCheck(); return; }
    if (act === 'femCancelReq') { ev.preventDefault(); femCancelReq(); return; }
    if (act === 'femReapply') { ev.preventDefault(); femReapply(); return; }
    if (act === 'femHostList') { ev.preventDefault(); femHostList(); return; }
    if (act === 'femApprove') { ev.preventDefault(); femHostDecide(node.getAttribute('data-uid') || '', true); return; }
    if (act === 'femReject') { ev.preventDefault(); femHostDecide(node.getAttribute('data-uid') || '', false); return; }
    if (act === 'openRoom') { ev.preventDefault(); var rid = node.getAttribute('data-rid'); var r = null; for (var i = 0; i < S.rooms.length; i++) if (S.rooms[i].id === rid) r = S.rooms[i]; requestOpenRoom(rid, r && r.title); return; }
    if (act === 'meetDel') { ev.preventDefault(); ev.stopPropagation(); deleteRoomOp(node.getAttribute('data-rid')); return; }
    if (act === 'back') { ev.preventDefault(); closeOverlay(); return; }
    if (act === 'mute') { ev.preventDefault(); if (!S.rid) return; var nowMuted = mutedToggle(S.rid); paintHead(); toast(t(nowMuted ? 'muted' : 'unmuted')); return; }
    if (act === 'autoTr') { ev.preventDefault(); var now = !autoTrOn(); setAutoTr(now); paintHead(); applyAutoTr(); toast('🌐 ' + t('autoTr') + ' ' + (now ? 'ON' : 'OFF')); return; }
    if (act === 'send') { ev.preventDefault(); sendFromInput(); return; }
    if (act === 'msgReport') { ev.preventDefault(); reportMsg(node.getAttribute('data-mid')); return; }
    if (act === 'msgBlock') { ev.preventDefault(); blockAh(node.getAttribute('data-ah')); return; }
    if (act === 'msgDel') { ev.preventDefault(); deleteMsgOp(node.getAttribute('data-mid'), node); return; }
    if (act === 'closeRoom') { ev.preventDefault(); closeRoomNow(); return; }
  }
  function onDocClickBackdrop(ev) {
    var sh = byId('v348Sheet'); if (!sh || sh.hidden) return;
    if (ev.target === sh) closeSheet();
  }
  function onDocChange(ev) {
    var tg = ev.target;
    /* v379: 동행 날짜 범위 — 출발일을 고르면 종료일 최소값을 맞추고, 비어 있거나 앞서면 출발일로 채운다 (중복 글자칸 없음) */
    if (tg && (tg.id === 'v348Cfrom' || tg.id === 'v348Cto')) {
      var fr1 = byId('v348Cfrom'), to1 = byId('v348Cto');
      if (fr1 && to1) {
        if (fr1.value) { try { to1.min = fr1.value; } catch (eMin) { } }
        if (tg.id === 'v348Cfrom' && tg.value && (!to1.value || to1.value < tg.value)) to1.value = tg.value;
      }
      return;
    }
    if (tg && tg.id === 'v348Pf') { var f = tg.files && tg.files[0]; if (f) { rzAv(f).then(function (u) { if (u) { S.profAv = u; paintProfAv(); } else toast(t('eGen')); }); } try { tg.value = ''; } catch (e) {} return; }
    if (tg && tg.id === 'v348Aack') { var ok = byId('v348Aok'); if (ok) ok.disabled = !tg.checked; return; }
  }
  function onDocKey(ev) {
    var tg = ev.target;
    if (tg && tg.id === 'v348Mi' && ev.key === 'Enter' && !ev.shiftKey) { ev.preventDefault(); sendFromInput(); return; }
    if (ev && (ev.key === 'Escape' || ev.keyCode === 27)) { var sh = byId('v348Sheet'); if (sh && !sh.hidden) closeSheet(); }
  }

  /* ------------------------------------------------------------------ *
   *  커뮤니티 🤝 동행·번개 → BeeChat 단체방 직행 (v306 meetOpen 훅)
   * ------------------------------------------------------------------ */
  function hideV306() { try { var m = byId('v306MeetModal'); if (m) m.hidden = true; } catch (e) {} }
  function openGroups(opts) {
    opts = opts || {};
    if (opts.city) setCity(opts.city, true);
    if (opts.room) S.pendingRoom = String(opts.room);
    hideV306();
    try {
      if (typeof window.jbOpenMessenger === 'function') { window.jbOpenMessenger({ tab: 'groups' }); return true; }
    } catch (e) {}
    return false;
  }
  function hookJb306() {
    try {
      var api = window.jb306; if (!api || api.__v348wrap) return;
      api.__v348wrap = true;
      api.meetOpen = function () {
        var st = (typeof api.state === 'function') ? api.state() : null;
        var city = (st && st.city) || '';
        /* v348: 모달(#v306MeetModal) 대신 BeeChat 단체방 탭으로 바로 이동 */
        hideV306();
        openGroups({ city: city });
        return true;
      };
      api.meetGoRoom = function (id) {
        var st = (typeof api.state === 'function') ? api.state() : null;
        var city = (st && st.city) || '';
        S.pendingRoom = String(id || '');
        hideV306();
        openGroups({ city: city });
        return true;
      };
      api.meetCreate = function () {
        var st = (typeof api.state === 'function') ? api.state() : null;
        var city = (st && st.city) || '';
        hideV306();
        openGroups({ city: city });
        setTimeout(function () { try { if (S.sheet !== 'create') openCreateSheet(); } catch (e0) {} }, 500);
        return true;
      };
    } catch (e) {}
  }
  function parseMeetParam() {
    try {
      var q = new URLSearchParams(location.search);
      var v = q.get('meet') || q.get('meetRoom') || '';
      if (v) return String(v).trim();
      var m = /[#?&]meet=([a-zA-Z0-9]{4,24})/.exec(String(location.hash || ''));
      if (m) return m[1];
    } catch (e) {}
    return '';
  }

  /* ------------------------------------------------------------------ *
   *  afterRender 훅 (ch3-messenger.js render() 끝)
   * ------------------------------------------------------------------ */
  var bound = false, moBound = false;
  function bindOnce() {
    if (bound) return; bound = true;
    try {
      document.addEventListener('click', onDocClickBackdrop, false);
      document.addEventListener('click', onDocClick, false);
      document.addEventListener('change', onDocChange, false);
      document.addEventListener('keydown', onDocKey, false);
    } catch (e) {}
  }
  function watchCh3() {
    if (moBound) return;
    try {
      var app = byId('ch3App'); if (!app || typeof MutationObserver !== 'function') return;
      moBound = true;
      var mo = new MutationObserver(function () {
        try { if (app.hidden && overlayOpen()) closeOverlay(); } catch (e0) {}
      });
      mo.observe(app, { attributes: true, attributeFilter: ['hidden'] });
    } catch (e) {}
  }
  function afterRender() {
    try { injectCss(); } catch (e0) {}
    try { bindOnce(); } catch (e1) {}
    try { watchCh3(); } catch (e2) {}
    try { hookJb306(); } catch (e3) {}
    var st = ch3state();
    if (!st || !st.open) { if (overlayOpen()) closeOverlay(); return; }
    if (!S.pendingRoom) { var mp = parseMeetParam(); if (mp) S.pendingRoom = mp; }
    if (st.view === 'tabs' && st.tab === 'groups') {
      try { ensureBoxLoaded(); } catch (e4) {}
      if (S.pendingRoom && S.openedPending !== S.pendingRoom && !overlayOpen()) {
        var pid = S.pendingRoom; S.openedPending = pid; S.pendingRoom = '';
        var pr = null; for (var i = 0; i < S.rooms.length; i++) if (S.rooms[i].id === pid) pr = S.rooms[i];
        requestOpenRoom(pid, pr && pr.title);
      }
    } else if (overlayOpen()) {
      closeOverlay();
    }
  }

  /* 뒤로가기 — 열린 시트 → 대화방 순으로 닫는다 (v348-fixes.js 의 jbHandleBack 래퍼가 부른다) */
  function handleBack() {
    try {
      if (S.sheet) { closeSheet(); return true; }
      if (overlayOpen()) { closeOverlay(); return true; }
    } catch (e) {}
    return false;
  }

  /* ------------------------------------------------------------------ *
   *  초기화
   * ------------------------------------------------------------------ */
  function boot() {
    try { injectCss(); } catch (e0) {}
    try { bindOnce(); } catch (e1) {}
    /* 딥링크(?view=messenger&tab=groups&meet=…)로 ch3 가 먼저 열렸을 수 있으니 로드 직후 한 번 그려 준다 */
    try { setTimeout(function () { try { afterRender(); } catch (e0) {} }, 80); } catch (e2) {}
    try {
      var iv = setInterval(function () { try { hookJb306(); } catch (e0) {} if (window.jb306 && window.jb306.__v348wrap) clearInterval(iv); }, 500);
      setTimeout(function () { clearInterval(iv); }, 60000);
    } catch (e2) {}
  }
  try {
    if (typeof window !== 'undefined') {
      window.jb348Meet = {
        version: 348,
        afterRender: afterRender, openGroups: openGroups, openRoom: requestOpenRoom, doOpenRoom: doOpenRoom, closeRoom: closeOverlay,
        loadRooms: function () { S.loaded = false; loadRooms(true); },
        setCity: function (c) { setCity(c, true); loadRooms(true); }, getCity: function () { return S.city; },
        state: function () { return S; }, prof: meetProf, saveProf: saveProf,
        t: t, T: T, CITY: CITY, cityName: cityName, slugOf: slugOf, sameCity: sameCity, worker: worker,
        /* v389 58-2 후속: 여성 전용 방 입장 신청 상태/방장 바 */
        fem: { updateBar: updateFemBar, load: femLoad, isHost: femIsHost },
        onWs: function (d) { onWs(d); }, sendFromInput: sendFromInput,
        openSheet: openSheet, openCreateSheet: openCreateSheet, openCreateForKind: openCreateForKind, closeSheet: closeSheet, hookJb306: hookJb306, parseMeetParam: parseMeetParam, handleBack: handleBack
      };
    }
  } catch (eW) {}
  try {
    if (typeof document === 'undefined') { /* 단독 검사 */ }
    else if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot, false);
    else boot();
  } catch (eI) {}
})();
