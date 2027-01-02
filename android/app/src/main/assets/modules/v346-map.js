/* =====================================================================
   v346 🗺️ 내 세계 여행 지도 — 초경량 오프라인 SVG 세계 지도(0원 · 수십 KB)
     · 방문 국가 색칠 + 핀 + 「방문 N / 195개국 (X%)」 카운터 + 수동 체크/해제
     · 색칠된 나라 탭 → 날짜 · 여행 일기 · 사진 · 쇼츠 기록 + 자랑 카드 공유
     · 과거/신규 사진 EXIF(폰 내부, 0원) — 촬영 날짜 + GPS 후보 제안 UI
       안전장치 4종: ① 기본 OFF ② GPS 없는 사진 자동 제외 ③ 기본 해외(거주 국가 밖)만
       ④ 유저가 썸네일에서 직접 체크한 사진만 등록(자동 저장/공개 X)
       GPS 없음/미지원은 나라 · 연도 1탭 수동 지정
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  function lang(){
    var l = 'ko';
    try{ l = String((typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function t(k, vars){
    var row = V346M_T[k] || {};
    var s = String(row[lang()] || row.en || row.ko || k);
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function q(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function toast(m){ try{ var h=window.__jb346h; if(h && typeof h.ts === 'function'){ h.ts(m); return; } }catch(eH){} try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(m); return; } }catch(e0){} try{ if(typeof window.toast === 'function'){ window.toast(m); return; } }catch(e1){} }

  var V346M_T = {
    mapTitle: {ko:'🗺️ 내 세계 여행 지도', en:'🗺️ My world travel map', ja:'🗺️ 私の世界旅行マップ', zh:'🗺️ 我的世界旅行地图', th:'🗺️ แผนที่ท่องเที่ยวโลกของฉัน', vi:'🗺️ Bản đồ du lịch thế giới của tôi', es:'🗺️ Mi mapa de viajes del mundo', ru:'🗺️ Моя карта путешествий по миру'},
    mapSub: {ko:'다녀온 나라를 색칠하고 그때의 추억을 모아요', en:'Color the countries you have visited and collect those memories', ja:'行った国を塗って、その時の思い出を集めましょう', zh:'给去过的国家涂色，收集那时的回忆', th:'ระบายสีประเทศที่ไปมาแล้วและรวบรวมความทรงจำ', vi:'Tô màu quốc gia đã đến và lưu lại kỷ niệm', es:'Colorea los países visitados y guarda sus recuerdos', ru:'Раскрасьте страны, которые вы посетили, и соберите эти воспоминания.'},
    visitedFmt: {ko:'방문 {n} / 195개국 ({p}%)', en:'Visited {n} / 195 countries ({p}%)', ja:'訪問 {n} / 195か国 ({p}%)', zh:'已访问 {n} / 195 个国家 ({p}%)', th:'เยี่ยมชม {n} / 195 ประเทศ ({p}%)', vi:'Đã đến {n} / 195 quốc gia ({p}%)', es:'Visitados {n} / 195 países ({p}%)', ru:'Посетил {n} / 195 стран ({p}%)'},
    hintTap: {ko:'나라를 탭해서 방문 체크하거나 기록을 봐요', en:'Tap a country to check it off or see its records', ja:'国をタップして訪問を記録したり記録を見たりします', zh:'点按国家可标记访问或查看记录', th:'แตะประเทศเพื่อเช็กว่ามาแล้วหรือดูบันทึก', vi:'Chạm vào quốc gia để đánh dấu đã đến hoặc xem ghi chép', es:'Toca un país para marcarlo o ver sus registros', ru:'Коснитесь страны, чтобы отметить ее или просмотреть ее записи.'},
    visitOn: {ko:'✅ 방문했어요', en:'✅ Visited', ja:'✅ 行きました', zh:'✅ 去过了', th:'✅ ไปมาแล้ว', vi:'✅ Đã đến', es:'✅ Visitado', ru:'✅ Посетили'},
    visitOff: {ko:'⬜ 방문 체크하기', en:'⬜ Mark as visited', ja:'⬜ 訪問を記録', zh:'⬜ 标记为已访问', th:'⬜ ทำเครื่องหมายว่าไปแล้ว', vi:'⬜ Đánh dấu đã đến', es:'⬜ Marcar como visitado', ru:'⬜ Отметить как посещенное'},
    visitUnset: {ko:'눌러서 방문 해제', en:'Tap to unmark', ja:'タップして解除', zh:'点按取消', th:'แตะเพื่อยกเลิก', vi:'Nhấn để bỏ đánh dấu', es:'Toca para quitar', ru:'Нажмите, чтобы снять пометку'},
    visitedOnToast: {ko:'{c} 방문으로 색칠했어요', en:'Colored {c} as visited', ja:'{c} を訪問済みにしました', zh:'已将 {c} 涂色', th:'ระบายสี {c} ว่าไปแล้ว', vi:'Đã tô màu {c} là đã đến', es:'{c} marcado como visitado', ru:'Цветной {c} при посещении'},
    visitedOffToast: {ko:'{c} 방문을 해제했어요', en:'Removed {c} from visited', ja:'{c} の訪問記録を外しました', zh:'已取消 {c} 的访问标记', th:'ยกเลิก {c} ออกจากประเทศที่ไปแล้ว', vi:'Đã bỏ {c} khỏi danh sách đã đến', es:'Se quitó {c} de visitados', ru:'Удален {c} из посещенных'},
    recordsEmpty: {ko:'이 나라의 날짜·일기·사진·쇼츠가 여기에 모여요', en:'Dates, diaries, photos and shorts for this country gather here', ja:'この国の日付・日記・写真・ショートがここに集まります', zh:'这个国家的日期、日记、照片、短视频都会汇集在这里', th:'วันที่ ไดอารี่ รูป และคลิปสั้นของประเทศนี้จะรวมอยู่ที่นี่', vi:'Ngày, nhật ký, ảnh và video ngắn của quốc gia này sẽ ở đây', es:'Aquí se reúnen las fechas, diarios, fotos y videos de este país', ru:'Здесь собраны даты, дневники, фотографии и короткометражки по этой стране.'},
    recDiary: {ko:'📔 여행 일기', en:'📔 Travel diary', ja:'📔 旅行日記', zh:'📔 旅行日记', th:'📔 ไดอารี่ท่องเที่ยว', vi:'📔 Nhật ký du lịch', es:'📔 Diario de viaje', ru:'📔 Дневник путешествий'},
    recPhoto: {ko:'🖼️ 사진', en:'🖼️ Photos', ja:'🖼️ 写真', zh:'🖼️ 照片', th:'🖼️ รูปภาพ', vi:'🖼️ Ảnh', es:'🖼️ Fotos', ru:'🖼️ Фотографии'},
    recShorts: {ko:'🎬 쇼츠', en:'🎬 Shorts', ja:'🎬 ショート', zh:'🎬 短视频', th:'🎬 คลิปสั้น', vi:'🎬 Video ngắn', es:'🎬 Videos cortos', ru:'🎬 Шорты'},
    recPhotoCount: {ko:'🖼️ 사진 {n}장', en:'🖼️ {n} photos', ja:'🖼️ 写真 {n}枚', zh:'🖼️ {n} 张照片', th:'🖼️ รูป {n} รูป', vi:'🖼️ {n} ảnh', es:'🖼️ {n} fotos', ru:'🖼️ {n} фото'},
    exifTitle: {ko:'📷 사진 속 GPS로 과거 여행 찾기', en:'📷 Find past trips from photo GPS', ja:'📷 写真のGPSで過去の旅行を見つける', zh:'📷 用照片里的GPS找回过去的旅行', th:'📷 ค้นหาทริปเก่าจาก GPS ในรูป', vi:'📷 Tìm chuyến đi cũ từ GPS trong ảnh', es:'📷 Encuentra viajes pasados con el GPS de las fotos', ru:'📷 Найдите прошлые поездки по фото GPS'},
    exifDesc: {ko:'사진의 촬영 날짜와 위치를 폰 안에서만 읽어 후보로 보여 줘요 (0원 · 업로드 없음)', en:'Reads the shot date and location on the phone only and suggests candidates (free · no upload)', ja:'写真の撮影日と場所をスマホ内だけで読み、候補として表示します（無料・アップロードなし）', zh:'只在手机内读取照片的拍摄日期和位置并作为候选显示（免费 · 不上传）', th:'อ่านวันที่และตำแหน่งจากรูปในเครื่องเท่านั้นแล้วเสนอเป็นตัวเลือก (ฟรี · ไม่อัปโหลด)', vi:'Chỉ đọc ngày chụp và vị trí trong máy rồi gợi ý ứng viên (miễn phí · không tải lên)', es:'Lee la fecha y la ubicación en el teléfono y propone candidatas (gratis · sin subir nada)', ru:'Считывает дату и место съемки только на телефоне и предлагает кандидатов (бесплатно · без загрузки)'},
    exifToggle: {ko:'사진 GPS 감지 켜기', en:'Turn on photo GPS detection', ja:'写真GPS検出をオンにする', zh:'开启照片GPS检测', th:'เปิดการตรวจจับ GPS ในรูป', vi:'Bật nhận diện GPS từ ảnh', es:'Activar detección de GPS en fotos', ru:'Включить GPS-обнаружение фотографий'},
    exifOffNote: {ko:'기본 꺼짐 · 직접 켰을 때만 사진을 읽어요', en:'Off by default · reads photos only after you turn it on', ja:'既定はオフ · オンにした時だけ写真を読みます', zh:'默认关闭 · 只有开启后才会读取照片', th:'ปิดไว้เป็นค่าเริ่มต้น · อ่านรูปเมื่อคุณเปิดเท่านั้น', vi:'Mặc định tắt · chỉ đọc ảnh khi bạn bật lên', es:'Desactivado por defecto · solo lee fotos cuando lo activas', ru:'По умолчанию выключено · читает фотографии только после включения'},
    exifDomestic: {ko:'국내(거주 국가) 사진도 포함', en:'Include photos from my home country', ja:'国内（居住国）の写真も含める', zh:'也包含国内（居住国）的照片', th:'รวมรูปในประเทศบ้านเกิดด้วย', vi:'Bao gồm cả ảnh trong nước (quốc gia cư trú)', es:'Incluir fotos del país de residencia', ru:'Включить фотографии из моей родной страны'},
    exifPick: {ko:'🖼️ 사진 고르기', en:'🖼️ Pick photos', ja:'🖼️ 写真を選ぶ', zh:'🖼️ 选择照片', th:'🖼️ เลือกรูป', vi:'🖼️ Chọn ảnh', es:'🖼️ Elegir fotos', ru:'🖼️ Выбирайте фотографии'},
    exifNoGps: {ko:'GPS 없는 사진 {n}장은 자동 제외했어요 (스크린샷·카톡·다운로드)', en:'Excluded {n} photos without GPS (screenshots, messengers, downloads)', ja:'GPSのない写真 {n}枚は自動で除外しました（スクショ・メッセージ・ダウンロード）', zh:'已自动排除 {n} 张没有GPS的照片（截图、聊天、下载）', th:'ตัดรูปที่ไม่มี GPS ออกอัตโนมัติแล้ว {n} รูป (ภาพหน้าจอ · แชท · ดาวน์โหลด)', vi:'Đã tự động loại {n} ảnh không có GPS (ảnh chụp màn hình, chat, tải xuống)', es:'Se excluyeron {n} fotos sin GPS (capturas, chat, descargas)', ru:'Исключено {n} фото без GPS (скриншоты, мессенджеры, загрузки)'},
    exifDomesticSkipped: {ko:'국내 사진 {n}장은 숨겼어요 (지금은 해외만 감지)', en:'Hid {n} home-country photos (only foreign trips are detected now)', ja:'国内の写真 {n}枚は除外しました（今は海外のみ検出）', zh:'已隐藏 {n} 张国内照片（现在只检测海外）', th:'ซ่อนรูปในประเทศไว้ {n} รูป (ตอนนี้ตรวจจับเฉพาะต่างประเทศ)', vi:'Đã ẩn {n} ảnh trong nước (hiện chỉ nhận diện chuyến đi nước ngoài)', es:'Se ocultaron {n} fotos nacionales (ahora solo se detectan viajes al extranjero)', ru:'Спрятаны {n} фотографии родной страны (теперь обнаруживаются только зарубежные поездки)'},
    exifCandTitle: {ko:'후보 사진 — 체크한 사진만 등록돼요', en:'Candidate photos — only checked photos are added', ja:'候補写真 — チェックした写真だけ登録されます', zh:'候选照片 — 只登记勾选的照片', th:'รูปตัวเลือก — ลงทะเบียนเฉพาะรูปที่ติ๊กเลือก', vi:'Ảnh ứng viên — chỉ ảnh được tích mới được thêm', es:'Fotos candidatas: solo se añaden las marcadas', ru:'Фотографии кандидатов — добавляются только проверенные фотографии.'},
    exifRegister: {ko:'✅ 선택한 사진 지도에 등록 ({n})', en:'✅ Add selected photos to the map ({n})', ja:'✅ 選んだ写真を地図に登録 ({n})', zh:'✅ 将选中的照片登记到地图 ({n})', th:'✅ ลงทะเบียนรูปที่เลือกในแผนที่ ({n})', vi:'✅ Thêm ảnh đã chọn vào bản đồ ({n})', es:'✅ Añadir fotos seleccionadas al mapa ({n})', ru:'✅ Добавить выбранные фотографии на карту ({n})'},
    exifRegisterDone: {ko:'{n}장을 {c} 지도에 등록했어요', en:'Added {n} photos to {c} on the map', ja:'{n}枚を {c} の地図に登録しました', zh:'已将 {n} 张照片登记到 {c}', th:'ลงทะเบียน {n} รูปในแผนที่ {c} แล้ว', vi:'Đã thêm {n} ảnh vào {c} trên bản đồ', es:'Se añadieron {n} fotos a {c} en el mapa', ru:'Добавлено {n} фотографий в {c} на карте.'},
    exifPickFirst: {ko:'등록할 사진을 먼저 체크해 주세요', en:'Check the photos you want to add first', ja:'登録する写真を先にチェックしてください', zh:'请先勾选要登记的照片', th:'กรุณาติ๊กเลือกรูปที่จะลงทะเบียนก่อน', vi:'Hãy tích chọn ảnh cần thêm trước', es:'Marca primero las fotos que quieras añadir', ru:'Сначала проверьте фотографии, которые хотите добавить.'},
    exifManualTitle: {ko:'GPS가 없거나 못 읽는 사진은 나라·연도 1탭 지정', en:'For photos without GPS or unreadable, pick country and year in one tap', ja:'GPSがない・読めない写真は国・年を1タップで指定', zh:'没有GPS或无法读取的照片，一键指定国家和年份', th:'รูปที่ไม่มี GPS หรืออ่านไม่ได้ เลือกประเทศและปีได้ในแตะเดียว', vi:'Ảnh không có GPS hoặc không đọc được: chọn quốc gia và năm chỉ một chạm', es:'Si una foto no tiene GPS o no se puede leer, elige país y año con un toque', ru:'Для фотографий без GPS или нечитаемых фотографий выберите страну и год одним нажатием.'},
    exifManualCountry: {ko:'나라 선택', en:'Choose country', ja:'国を選択', zh:'选择国家', th:'เลือกประเทศ', vi:'Chọn quốc gia', es:'Elegir país', ru:'Выберите страну'},
    exifManualYear: {ko:'연도 선택', en:'Choose year', ja:'年を選択', zh:'选择年份', th:'เลือกปี', vi:'Chọn năm', es:'Elegir año', ru:'Выберите год'},
    exifManualAdd: {ko:'➕ 지도에 추가', en:'➕ Add to map', ja:'➕ 地図に追加', zh:'➕ 添加到地图', th:'➕ เพิ่มในแผนที่', vi:'➕ Thêm vào bản đồ', es:'➕ Añadir al mapa', ru:'➕ Добавить на карту'},
    exifManualDone: {ko:'{c} · {y}년으로 추가했어요', en:'Added {c} · {y}', ja:'{c} · {y}年として追加しました', zh:'已添加 {c} · {y}年', th:'เพิ่ม {c} · ปี {y} แล้ว', vi:'Đã thêm {c} · {y}', es:'Añadido {c} · {y}', ru:'Добавлено {c} · {y}'},
    exifReading: {ko:'사진을 읽고 있어요… ({i}/{n})', en:'Reading photos… ({i}/{n})', ja:'写真を読み込んでいます… ({i}/{n})', zh:'正在读取照片… ({i}/{n})', th:'กำลังอ่านรูป… ({i}/{n})', vi:'Đang đọc ảnh… ({i}/{n})', es:'Leyendo fotos… ({i}/{n})', ru:'Читаю фотографии… ({i}/{n})'},
    exifNeedOn: {ko:'먼저 「사진 GPS 감지 켜기」를 켜 주세요', en:'Turn on “photo GPS detection” first', ja:'先に「写真GPS検出をオン」にしてください', zh:'请先开启“照片GPS检测”', th:'กรุณาเปิด "ตรวจจับ GPS ในรูป" ก่อน', vi:'Hãy bật “nhận diện GPS từ ảnh” trước', es:'Activa primero “detección de GPS en fotos”', ru:'Сначала включите «обнаружение фото GPS»'},
    shareCard: {ko:'📸 지도 자랑 카드 공유', en:'📸 Share map brag card', ja:'📸 地図の自慢カードを共有', zh:'📸 分享地图炫耀卡', th:'📸 แชร์การ์ดอวดแผนที่', vi:'📸 Chia sẻ thẻ khoe bản đồ', es:'📸 Compartir tarjeta de tu mapa', ru:'📸 Поделитесь карточкой хвастовства картой'},
    cardTitle: {ko:'나의 세계 여행 지도', en:'My world travel map', ja:'私の世界旅行マップ', zh:'我的世界旅行地图', th:'แผนที่ท่องเที่ยวโลกของฉัน', vi:'Bản đồ du lịch thế giới của tôi', es:'Mi mapa de viajes del mundo', ru:'Моя карта путешествий по миру'},
    cardFoot: {ko:'June bee 와 함께한 여행', en:'Travels with June bee', ja:'June bee と一緒の旅', zh:'与 June bee 同行的旅行', th:'การเดินทางกับ June bee', vi:'Những chuyến đi cùng June bee', es:'Viajes con June bee', ru:'Путешествие с июньской пчелой'},
    cardSend: {ko:'📤 공유하기', en:'📤 Share', ja:'📤 共有', zh:'📤 分享', th:'📤 แชร์', vi:'📤 Chia sẻ', es:'📤 Compartir', ru:'📤 Поделиться'},
    cardCopied: {ko:'📋 자랑 카드를 복사했어요', en:'📋 Brag card copied', ja:'📋 自慢カードをコピーしました', zh:'📋 已复制炫耀卡', th:'📋 คัดลอกการ์ดแล้ว', vi:'📋 Đã sao chép thẻ', es:'📋 Tarjeta copiada', ru:'📋 Карта хвастовства скопирована'},
    cardDone: {ko:'자랑 카드를 만들었어요', en:'Brag card ready', ja:'自慢カードを作りました', zh:'炫耀卡已生成', th:'สร้างการ์ดแล้ว', vi:'Đã tạo thẻ khoe', es:'Tarjeta lista', ru:'Карта хвастовства готова.'},
    noCountry: {ko:'나라를 먼저 탭해 주세요', en:'Tap a country first', ja:'先に国をタップしてください', zh:'请先点按一个国家', th:'แตะประเทศก่อน', vi:'Hãy chạm vào một quốc gia trước', es:'Toca primero un país', ru:'Сначала выберите страну'},
    close: {ko:'닫기', en:'Close', ja:'閉じる', zh:'关闭', th:'ปิด', vi:'Đóng', es:'Cerrar', ru:'Закрывать'},
    noVisited: {ko:'아직 색칠한 나라가 없어요', en:'No countries colored yet', ja:'まだ塗った国がありません', zh:'还没有涂色的国家', th:'ยังไม่มีประเทศที่ระบายสี', vi:'Chưa tô màu quốc gia nào', es:'Aún no hay países coloreados', ru:'Страны пока не раскрашены'},
    andMore: {ko:'외 {n}개국', en:'+{n} more', ja:'ほか {n}か国', zh:'另有 {n} 国', th:'และอีก {n} ประเทศ', vi:'và {n} quốc gia khác', es:'y {n} más', ru:'+{n} ещё'},
    shareTextFmt: {ko:'🗺️ 나의 세계 여행 지도 — 방문 {n}/195개국 ({p}%) · {list}', en:'🗺️ My world travel map — {n}/195 countries ({p}%) · {list}', ja:'🗺️ 私の世界旅行マップ — 訪問 {n}/195か国 ({p}%) · {list}', zh:'🗺️ 我的世界旅行地图 — 已访问 {n}/195 个国家 ({p}%) · {list}', th:'🗺️ แผนที่ท่องเที่ยวโลกของฉัน — เยี่ยมชม {n}/195 ประเทศ ({p}%) · {list}', vi:'🗺️ Bản đồ du lịch thế giới của tôi — {n}/195 quốc gia ({p}%) · {list}', es:'🗺️ Mi mapa de viajes del mundo — {n}/195 países ({p}%) · {list}', ru:'🗺️ Моя карта путешествий по миру — {n}/195 стран ({p}%) · {list}'}
  };

  var MAP = null;
  try{ MAP = window.JB346_MAP || null; }catch(e){}
  var TOTAL = (MAP && MAP.total) || 195;
  var LS_WORLD = 'jb346_world_v1', LS_EXIF = 'jb346_exif_on_v1', LS_DOM = 'jb346_exif_domestic_v1';
  var RESIDENCE = 'KR';
  var selected = '';
  var candidates = [];   /* EXIF 후보 {cc, date, lat, lon, src, name} */
  var exifBusy = false;
  var nameCache = {};

  function load(){
    var o = null;
    try{ o = JSON.parse(localStorage.getItem(LS_WORLD) || 'null'); }catch(e){ o = null; }
    if(!o || typeof o !== 'object') o = {};
    if(!o.visited || typeof o.visited !== 'object') o.visited = {};
    return o;
  }
  function save(o){ try{ localStorage.setItem(LS_WORLD, JSON.stringify(o)); }catch(e){} return o; }
  function exifEnabled(){ try{ return localStorage.getItem(LS_EXIF) === '1'; }catch(e){ return false; } }
  function domesticEnabled(){ try{ return localStorage.getItem(LS_DOM) === '1'; }catch(e){ return false; } }
  function setExifEnabled(on){ try{ localStorage.setItem(LS_EXIF, on ? '1' : '0'); }catch(e){} return !!on; }
  function setDomesticEnabled(on){ try{ localStorage.setItem(LS_DOM, on ? '1' : '0'); }catch(e){} return !!on; }

  function displayName(cc){
    cc = String(cc || '').toUpperCase();
    try{
      if(typeof Intl !== 'undefined' && Intl.DisplayNames){
        var lc = lang();
        if(!nameCache[lc]){ var locs = { ko:'ko', en:'en', ja:'ja', zh:'zh-Hans', th:'th', vi:'vi', es:'es', ru:'ru' }; nameCache[lc] = new Intl.DisplayNames([locs[lc] || 'en'], { type:'region' }); }
        var n = nameCache[lc].of(cc);
        if(n && n !== cc) return n;
      }
    }catch(e){}
    try{ if(MAP && MAP.names && MAP.names[cc]) return MAP.names[cc]; }catch(e2){}
    return cc;
  }
  function flagOf(cc){
    try{
      var s = String(cc || '').toUpperCase();
      if(s.length !== 2) return '🏳️';
      return String.fromCodePoint(0x1F1E6 + s.charCodeAt(0) - 65) + String.fromCodePoint(0x1F1E6 + s.charCodeAt(1) - 65);
    }catch(e){ return '🏳️'; }
  }

  /* ---------- 좌표 → 나라 (오프라인 폴리곤 판정) ---------- */
  function ccAtLatLon(lat, lon){
    try{
      lat = Number(lat); lon = Number(lon);
      if(!isFinite(lat) || !isFinite(lon)) return '';
      if(lat < -90 || lat > 90 || lon < -180 || lon > 180) return '';
      if(!MAP || !MAP.polys) return '';
      var px = ((lon + 180) / 360 * MAP.w) * 10;
      var py = ((90 - lat) / 180 * MAP.h) * 10;
      var codes = Object.keys(MAP.polys);
      for(var c = 0; c < codes.length; c++){
        var rings = MAP.polys[codes[c]];
        for(var r = 0; r < rings.length; r++){
          if(pointInRing(px, py, rings[r])) return codes[c];
        }
      }
    }catch(e){}
    return '';
  }
  function pointInRing(px, py, flat){
    var inside = false, n = flat.length / 2;
    for(var i = 0, j = n - 1; i < n; j = i++){
      var xi = flat[i * 2], yi = flat[i * 2 + 1];
      var xj = flat[j * 2], yj = flat[j * 2 + 1];
      if(((yi > py) !== (yj > py)) && (px < (xj - xi) * (py - yi) / (yj - yi) + xi)) inside = !inside;
    }
    return inside;
  }
  function pathD(rings){
    var out = '';
    for(var r = 0; r < rings.length; r++){
      var flat = rings[r], n = flat.length / 2;
      for(var i = 0; i < n; i++){
        var x = (flat[i * 2] / 10), y = (flat[i * 2 + 1] / 10);
        out += (i === 0 ? 'M' : 'L') + x + ' ' + y;
      }
      out += 'Z';
    }
    return out;
  }

  /* ---------- CSS ---------- */
  function injectCss(){
    try{
      if(q('v346MapCss')) return;
      var st = document.createElement('style'); st.id = 'v346MapCss';
      st.textContent =
        '#v346WorldModal{z-index:1850;align-items:flex-start;justify-content:center;padding:10px 8px calc(12px + env(safe-area-inset-bottom));box-sizing:border-box}' +
        '#v346WorldModal[hidden]{display:none !important}' +
        '#v346WorldCard{width:100%;max-width:460px;max-height:92vh;overflow-y:auto;border-radius:20px;padding:14px 12px 16px;box-sizing:border-box;display:flex;flex-direction:column;gap:9px}' +
        '#v346WorldCard .v346wHead{display:flex;align-items:center;gap:8px}' +
        '#v346WorldCard .v346wHead h3{flex:1 1 auto;margin:0;font-size:17px;font-weight:900;letter-spacing:-.3px;color:var(--ink)}' +
        '#v346WorldSub{margin:0;font-size:11.5px;font-weight:800;color:var(--sub);line-height:1.4;text-align:center;word-break:keep-all}' +
        '#v346WorldCount{margin:0;padding:9px 10px;border-radius:13px;border:1.5px solid var(--accent);background:var(--soft);color:var(--accent-ink);font-size:15px;font-weight:900;text-align:center;letter-spacing:-.1px}' +
        '#v346MapWrap{width:100%;border-radius:14px;border:1.5px solid var(--line);background:#f8fafc;overflow:hidden;box-sizing:border-box}' +
        'html[data-theme="dark"] #v346MapWrap{background:#0b1220}' +
        '#v346MapSvg{display:block;width:100%;height:auto;aspect-ratio:2/1;touch-action:manipulation;user-select:none}' +
        '#v346MapSvg .v346wPath{fill:#dfe5ee;stroke:#ffffff;stroke-width:.55;cursor:pointer;transition:fill .15s ease}' +
        '#v346MapSvg .v346wPath.v346vis{fill:#f59e0b}' +
        '#v346MapSvg .v346wPath.v346sel{fill:#ea580c;stroke:#7c2d12;stroke-width:1.2}' +
        '#v346MapSvg .v346wPath.v346vis.v346sel{fill:#dc2626}' +
        'html[data-theme="dark"] #v346MapSvg .v346wPath{fill:#243044;stroke:#0b1220}' +
        'html[data-theme="dark"] #v346MapSvg .v346wPath.v346vis{fill:#fbbf24}' +
        '#v346MapSvg .v346wPin{fill:#dc2626;stroke:#fff;stroke-width:1.6;pointer-events:none}' +
        '#v346WorldHint{margin:0;font-size:11px;font-weight:800;color:var(--sub);text-align:center;line-height:1.35;word-break:keep-all}' +
        '#v346CountryPanel{border:1.5px solid var(--line);border-radius:14px;background:var(--card);padding:10px 11px;display:flex;flex-direction:column;gap:7px}' +
        '#v346CountryPanel[hidden]{display:none !important}' +
        '#v346CountryPanel .v346cHead{display:flex;align-items:center;gap:7px;flex-wrap:wrap}' +
        '#v346CountryName{flex:1 1 auto;min-width:0;font-size:15px;font-weight:900;color:var(--ink);line-height:1.25;word-break:keep-all}' +
        '#v346CountryToggle{min-height:36px;padding:6px 11px;border-radius:999px;border:1.5px solid var(--accent);background:var(--soft);color:var(--accent-ink);font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        '#v346CountryToggle.v346off{border-color:var(--line);background:var(--bg);color:var(--ink)}' +
        '#v346CountryRecords{display:flex;flex-direction:column;gap:5px}' +
        '#v346CountryRecords .v346recRow{display:flex;align-items:flex-start;gap:7px;padding:8px 9px;border-radius:11px;background:var(--fill);border:1px solid var(--line);font-size:12px;font-weight:800;color:var(--ink);line-height:1.4}' +
        '#v346CountryRecords .v346recRow b{font-weight:900}' +
        '#v346CountryRecords .v346recDate{flex:0 0 auto;font-size:10.5px;font-weight:900;color:var(--accent-ink)}' +
        '#v346WorldEmptyRec{margin:0;font-size:11.5px;font-weight:800;color:var(--sub);line-height:1.45;text-align:center;word-break:keep-all}' +
        '#v346ShareCardBtn{align-self:stretch;min-height:44px;border-radius:13px;border:0;background:linear-gradient(155deg,#FB923C,#EA580C);color:#fff;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer}' +
        '#v346WorldShareCard{border:1.5px solid var(--accent);border-radius:16px;background:var(--soft);padding:10px;display:flex;flex-direction:column;gap:7px}' +
        '#v346WorldShareCard[hidden]{display:none !important}' +
        '#v346WorldShareCard .v346scTitle{font-size:14px;font-weight:900;color:var(--ink);text-align:center}' +
        '#v346WorldShareCard .v346scSub{font-size:12px;font-weight:900;color:var(--accent-ink);text-align:center}' +
        '#v346WorldShareCard .v346scFlags{font-size:13px;line-height:1.5;text-align:center;word-break:break-word}' +
        '#v346WorldShareCard .v346scFoot{font-size:10.5px;font-weight:800;color:var(--sub);text-align:center}' +
        '#v346ShareCardSend{min-height:40px;border-radius:12px;border:1.5px solid var(--accent);background:var(--card);color:var(--accent-ink);font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        '#v346ExifBox{border:1.5px solid var(--line);border-radius:15px;background:var(--card);padding:10px 11px;display:flex;flex-direction:column;gap:8px}' +
        '#v346ExifBox h4{margin:0;font-size:13.5px;font-weight:900;color:var(--ink);line-height:1.3;word-break:keep-all}' +
        '#v346ExifDesc{margin:0;font-size:11px;font-weight:800;color:var(--sub);line-height:1.4;word-break:keep-all}' +
        '.v346swRow{display:flex;align-items:center;gap:8px;padding:8px 9px;border-radius:11px;border:1.5px solid var(--line);background:var(--bg);font-size:12.5px;font-weight:900;color:var(--ink);cursor:pointer;line-height:1.3}' +
        '.v346swRow input{flex:0 0 auto;width:18px;height:18px;accent-color:var(--accent)}' +
        '.v346swRow small{display:block;font-size:10.5px;font-weight:700;color:var(--sub);margin-top:1px}' +
        '#v346PickPhotos{min-height:44px;border-radius:13px;border:1.5px solid var(--accent);background:var(--soft);color:var(--accent-ink);font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
        '#v346PickPhotos[disabled]{opacity:.45;cursor:default}' +
        '#v346ExifNote{margin:0;font-size:11px;font-weight:800;color:var(--accent-ink);background:var(--soft);border:1px solid var(--accent);border-radius:10px;padding:7px 9px;line-height:1.4;word-break:keep-all}' +
        '#v346ExifNote[hidden]{display:none !important}' +
        '#v346PhotoCands{display:flex;flex-direction:column;gap:6px}' +
        '#v346PhotoCands[hidden]{display:none !important}' +
        '#v346PhotoCands .v346candHead{font-size:11.5px;font-weight:900;color:var(--accent-ink)}' +
        '#v346PhotoCands .v346candRow{display:flex;align-items:center;gap:8px;padding:6px;border:1.5px solid var(--line);border-radius:11px;background:var(--bg)}' +
        '#v346PhotoCands .v346candRow input{flex:0 0 auto;width:20px;height:20px;accent-color:var(--accent)}' +
        '#v346PhotoCands .v346candRow img{flex:0 0 auto;width:46px;height:46px;object-fit:cover;border-radius:8px;background:#ddd}' +
        '#v346PhotoCands .v346candTx{flex:1 1 auto;min-width:0;font-size:11.5px;font-weight:800;color:var(--ink);line-height:1.3}' +
        '#v346PhotoCands .v346candTx b{display:block;font-size:12.5px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '#v346CandRegister{min-height:42px;border-radius:12px;border:0;background:var(--accent);color:#fff;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        '#v346ManualRow{display:flex;gap:6px;align-items:stretch}' +
        '#v346ManualRow select{flex:1 1 0;min-width:0;min-height:40px;padding:4px 6px;border:1.5px solid var(--line);border-radius:11px;background:var(--bg);color:var(--ink);font-family:inherit;font-size:11.5px;font-weight:800}' +
        '#v346ManualAdd{flex:0 0 auto;min-height:40px;padding:0 11px;border-radius:11px;border:1.5px solid var(--accent);background:var(--soft);color:var(--accent-ink);font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        '@media (max-width:380px){#v346WorldCard{padding:12px 9px 14px}#v346WorldCard .v346wHead h3{font-size:15.5px}}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* ---------- 모달 DOM ---------- */
  function ensureModal(){
    var m = q('v346WorldModal');
    if(m) return m;
    m = document.createElement('div');
    m.className = 'promodal'; m.id = 'v346WorldModal'; m.hidden = true;
    var yearNow = (new Date()).getFullYear();
    var h = '<div class="procard" id="v346WorldCard" role="dialog" aria-modal="true" aria-labelledby="v346WorldTitle">' +
      '<div class="v346wHead"><h3 id="v346WorldTitle"></h3><button type="button" class="aiicon" id="v346WorldClose">✕</button></div>' +
      '<p id="v346WorldSub"></p>' +
      '<p id="v346WorldCount"></p>' +
      '<div id="v346MapWrap"><svg id="v346MapSvg" viewBox="0 0 1000 500" preserveAspectRatio="xMidYMid meet" role="img"></svg></div>' +
      '<p id="v346WorldHint"></p>' +
      '<div id="v346CountryPanel" hidden>' +
        '<div class="v346cHead"><span id="v346CountryFlag" aria-hidden="true"></span><b id="v346CountryName"></b><button type="button" id="v346CountryToggle"></button></div>' +
        '<div id="v346CountryRecords"></div>' +
      '</div>' +
      '<button type="button" id="v346ShareCardBtn"></button>' +
      '<div id="v346WorldShareCard" hidden>' +
        '<div class="v346scTitle" id="v346ScTitle"></div>' +
        '<div class="v346scSub" id="v346ScSub"></div>' +
        '<div class="v346scFlags" id="v346ScFlags"></div>' +
        '<div class="v346scFoot" id="v346ScFoot"></div>' +
        '<button type="button" id="v346ShareCardSend"></button>' +
      '</div>' +
      '<div id="v346ExifBox">' +
        '<h4 id="v346ExifTitle"></h4>' +
        '<p id="v346ExifDesc"></p>' +
        '<label class="v346swRow"><input type="checkbox" id="v346ExifOn"><span><span id="v346ExifToggleLab"></span><small id="v346ExifOffNote"></small></span></label>' +
        '<label class="v346swRow"><input type="checkbox" id="v346ExifDomestic"><span id="v346ExifDomesticLab"></span></label>' +
        '<button type="button" id="v346PickPhotos"></button>' +
        '<input type="file" id="v346PhotoInput" accept="image/*" multiple hidden>' +
        '<p id="v346ExifNote" hidden></p>' +
        '<div id="v346PhotoCands" hidden>' +
          '<div class="v346candHead" id="v346CandTitle"></div>' +
          '<div id="v346CandList"></div>' +
          '<button type="button" id="v346CandRegister"></button>' +
        '</div>' +
        '<h4 id="v346ManualTitle"></h4>' +
        '<div id="v346ManualRow">' +
          '<select id="v346ManualCountry" aria-label="country"></select>' +
          '<select id="v346ManualYear" aria-label="year"></select>' +
          '<button type="button" id="v346ManualAdd"></button>' +
        '</div>' +
      '</div>' +
    '</div>';
    m.innerHTML = h;
    (document.body || document.documentElement).appendChild(m);

    /* 지도 paths */
    var svg = q('v346MapSvg');
    if(svg && MAP && MAP.polys){
      var sd = '';
      var codes = Object.keys(MAP.polys);
      for(var i = 0; i < codes.length; i++){
        sd += '<path class="v346wPath" data-cc="' + codes[i] + '" d="' + pathD(MAP.polys[codes[i]]) + '"></path>';
      }
      var pins = '';
      for(var j = 0; j < codes.length; j++){
        var cc = codes[j];
        if(MAP.pins && MAP.pins[cc]){
          pins += '<circle class="v346wPin" data-pin="' + cc + '" cx="' + (MAP.pins[cc][0] / 10) + '" cy="' + (MAP.pins[cc][1] / 10) + '" r="4.2" style="display:none"></circle>';
        }
      }
      svg.innerHTML = sd + '<g id="v346MapPins">' + pins + '</g>';
    }

    /* select options */
    var csel = q('v346ManualCountry');
    if(csel && MAP && MAP.names){
      var list = Object.keys(MAP.names).map(function(c){ return { c:c, n:displayName(c) }; });
      list.sort(function(a, b){ try{ return a.n.localeCompare(b.n, lang()); }catch(e){ return a.n < b.n ? -1 : 1; } });
      var oh = '<option value="">' + esc(t('exifManualCountry')) + '</option>';
      for(var k = 0; k < list.length; k++) oh += '<option value="' + esc(list[k].c) + '">' + esc(flagOf(list[k].c) + ' ' + list[k].n) + '</option>';
      csel.innerHTML = oh;
    }
    var ysel = q('v346ManualYear');
    if(ysel){
      var yh = '<option value="">' + esc(t('exifManualYear')) + '</option>';
      for(var y = yearNow; y >= 1980; y--) yh += '<option value="' + y + '">' + y + '</option>';
      ysel.innerHTML = yh;
    }

    /* events */
    var closeB = q('v346WorldClose'); if(closeB) closeB.addEventListener('click', function(){ close(); });
    m.addEventListener('click', function(ev){ if(ev && ev.target === m) close(); });
    if(svg && svg.addEventListener) svg.addEventListener('click', function(ev){
      var n = ev && ev.target, d = 0;
      while(n && d < 5){
        try{ if(n.getAttribute && n.getAttribute('data-cc')){ selectCountry(String(n.getAttribute('data-cc'))); return; } }catch(e0){}
        n = n.parentNode; d++;
      }
    });
    var tg = q('v346CountryToggle'); if(tg) tg.addEventListener('click', function(){ if(selected) toggleCountry(selected); });
    var sb = q('v346ShareCardBtn'); if(sb) sb.addEventListener('click', function(){ showShareCard(true); });
    var ss = q('v346ShareCardSend'); if(ss) ss.addEventListener('click', function(){ sendShareCard(); });
    var ex = q('v346ExifOn'); if(ex) ex.addEventListener('change', function(){ setExifEnabled(!!ex.checked); paintExif(); });
    var dm = q('v346ExifDomestic'); if(dm) dm.addEventListener('change', function(){ setDomesticEnabled(!!dm.checked); });
    var pk = q('v346PickPhotos'); if(pk) pk.addEventListener('click', function(){
      if(!exifEnabled()){ toast(t('exifNeedOn')); return; }
      var inp = q('v346PhotoInput'); if(inp){ try{ inp.value = ''; }catch(e0){} try{ inp.click(); }catch(e1){} }
    });
    var inp = q('v346PhotoInput'); if(inp) inp.addEventListener('change', function(ev){
      var fs = ev && ev.target && ev.target.files;
      handleFiles(fs);
      try{ ev.target.value = ''; }catch(e0){}
    });
    var cr = q('v346CandRegister'); if(cr) cr.addEventListener('click', registerChecked);
    var ma = q('v346ManualAdd'); if(ma) ma.addEventListener('click', manualAdd);
    return m;
  }

  function paintLabels(){
    var set = function(id, txt){ var e = q(id); if(e) e.textContent = txt; };
    set('v346WorldTitle', t('mapTitle'));
    set('v346WorldSub', t('mapSub'));
    set('v346WorldHint', t('hintTap'));
    set('v346ShareCardBtn', t('shareCard'));
    set('v346ScTitle', t('cardTitle'));
    set('v346ScFoot', t('cardFoot'));
    set('v346ShareCardSend', t('cardSend'));
    set('v346ExifTitle', t('exifTitle'));
    set('v346ExifDesc', t('exifDesc'));
    set('v346ExifToggleLab', t('exifToggle'));
    set('v346ExifOffNote', t('exifOffNote'));
    set('v346ExifDomesticLab', t('exifDomestic'));
    set('v346PickPhotos', t('exifPick'));
    set('v346CandTitle', t('exifCandTitle'));
    set('v346ManualTitle', t('exifManualTitle'));
    set('v346ManualAdd', t('exifManualAdd'));
    var cl = q('v346WorldClose'); if(cl){ var c = t('close'); try{ cl.setAttribute('aria-label', c); cl.title = c; }catch(e){} }
    var csel = q('v346ManualCountry'); if(csel && csel.options && csel.options.length){ csel.options[0].textContent = t('exifManualCountry'); }
    var ysel = q('v346ManualYear'); if(ysel && ysel.options && ysel.options.length){ ysel.options[0].textContent = t('exifManualYear'); }
  }

  function visitedList(st){
    var out = [];
    try{ var keys = Object.keys(st.visited || {}); for(var i = 0; i < keys.length; i++){ if(keys[i] && keys[i] !== 'undefined') out.push(keys[i]); } }catch(e){}
    return out;
  }
  function percentStr(n){
    var p = TOTAL ? (n / TOTAL * 100) : 0;
    return (Math.round(p * 10) / 10).toFixed(1);
  }
  function paintMap(){
    var st = load();
    var vis = visitedList(st);
    var visSet = {}; for(var i = 0; i < vis.length; i++) visSet[vis[i]] = 1;
    var svg = q('v346MapSvg');
    if(svg && svg.querySelectorAll){
      var paths = svg.querySelectorAll('path.v346wPath');
      for(var j = 0; j < paths.length; j++){
        var cc = String(paths[j].getAttribute('data-cc') || '');
        try{
          if(visSet[cc]) paths[j].classList.add('v346vis'); else paths[j].classList.remove('v346vis');
          if(cc === selected) paths[j].classList.add('v346sel'); else paths[j].classList.remove('v346sel');
        }catch(e0){}
      }
      var pins = svg.querySelectorAll('circle.v346wPin');
      for(var k = 0; k < pins.length; k++){
        var pc = String(pins[k].getAttribute('data-pin') || '');
        try{ pins[k].style.display = visSet[pc] ? '' : 'none'; }catch(e1){}
      }
    }
    var cnt = q('v346WorldCount');
    if(cnt) cnt.textContent = t('visitedFmt', { n:String(vis.length), p:percentStr(vis.length) });
    paintCountryPanel();
    if(q('v346WorldShareCard') && !q('v346WorldShareCard').hidden) showShareCard(false);
  }
  function paintCountryPanel(){
    var panel = q('v346CountryPanel'); if(!panel) return;
    if(!selected){ panel.hidden = true; return; }
    panel.hidden = false;
    var st = load();
    var v = st.visited[selected] || null;
    var isVis = !!v;
    var fl = q('v346CountryFlag'); if(fl) fl.textContent = flagOf(selected);
    var nm = q('v346CountryName'); if(nm) nm.textContent = displayName(selected);
    var tg = q('v346CountryToggle');
    if(tg){
      tg.textContent = isVis ? (t('visitOn') + ' · ' + t('visitUnset')) : t('visitOff');
      try{ if(isVis) tg.classList.remove('v346off'); else tg.classList.add('v346off'); }catch(e0){}
      tg.setAttribute('data-v346-visited', isVis ? '1' : '0');
    }
    var rec = q('v346CountryRecords'); if(!rec) return;
    if(!isVis || !v.items || !v.items.length){
      rec.innerHTML = '<p id="v346WorldEmptyRec">' + esc(t('recordsEmpty')) + '</p>';
      return;
    }
    var h = '';
    var items = v.items.slice().sort(function(a, b){ return String(b.date || '').localeCompare(String(a.date || '')); });
    for(var i = 0; i < items.length; i++){
      var it = items[i] || {};
      var label = t('recDiary'), sub = String(it.title || '');
      if(it.type === 'photo'){ label = t('recPhoto'); sub = String(it.label || t('exifManualTitle')).slice(0, 40); }
      else if(it.type === 'shorts'){ label = t('recShorts'); sub = String(it.title || ''); }
      var extra = '';
      if(it.type === 'diary'){
        if(it.photos) extra += ' · ' + t('recPhotoCount', { n:String(it.photos) });
        if(it.shorts) extra += ' · ' + t('recShorts');
      }
      h += '<div class="v346recRow" data-v346-rec="' + esc(it.type || '') + '"><span class="v346recDate">' + esc(String(it.date || '')) + '</span><span><b>' + esc(label) + (sub ? ' · ' + esc(sub) : '') + '</b>' + esc(extra) + '</span></div>';
    }
    rec.innerHTML = h;
  }
  function selectCountry(cc){
    cc = String(cc || '').toUpperCase();
    if(!cc) return false;
    selected = cc;
    paintMap();
    return true;
  }
  function toggleCountry(cc){
    cc = String(cc || selected || '').toUpperCase(); if(!cc) return false;
    var st = load();
    if(st.visited[cc]){
      delete st.visited[cc];
      save(st);
      paintMap();
      toast(t('visitedOffToast', { c:displayName(cc) }));
      return false;
    }
    st.visited[cc] = { dates:[], items:[] };
    save(st);
    paintMap();
    toast(t('visitedOnToast', { c:displayName(cc) }));
    return true;
  }
  function addRecord(cc, item){
    cc = String(cc || '').toUpperCase(); if(!cc || !item) return false;
    var st = load();
    if(!st.visited[cc]) st.visited[cc] = { dates:[], items:[] };
    var v = st.visited[cc];
    if(item.key){
      for(var i = 0; i < v.items.length; i++){ if(v.items[i] && v.items[i].key === item.key) return true; }
    }
    v.items = v.items || [];
    v.dates = v.dates || [];
    v.items.push(item);
    if(v.items.length > 200) v.items.shift();
    if(item.date && v.dates.indexOf(item.date) < 0) v.dates.push(item.date);
    save(st);
    paintMap();
    return true;
  }

  /* ---------- 일기 자동 연동 ---------- */
  function addFromDiary(day){
    try{
      if(!day) return false;
      var lat = day.lat, lon = day.lon;
      if(lat == null || lon == null) return false;
      var cc = ccAtLatLon(lat, lon);
      if(!cc) return false;
      var date = String(day.date || '');
      var title = String(day.title || '');
      var key = 'diary:' + date + ':' + title;
      var shorts = false;
      try{ shorts = !!(window.jb346Diary && window.jb346Diary.isShortsWanted && window.jb346Diary.isShortsWanted()); }catch(e0){}
      var st = load();
      var ex = (st.visited[cc] && st.visited[cc].items) ? st.visited[cc].items : [];
      for(var i = 0; i < ex.length; i++){
        if(ex[i] && ex[i].key === key){
          var cu = ex[i], ch = false;
          if(shorts && !cu.shorts){ cu.shorts = true; ch = true; }
          if(cu.excerpt !== String(day.diary || '').slice(0, 140)){ cu.excerpt = String(day.diary || '').slice(0, 140); ch = true; }
          if(cu.photos !== (day.imgs || []).length){ cu.photos = (day.imgs || []).length; ch = true; }
          if(ch){ save(st); paintMap(); }
          return true;
        }
      }
      return addRecord(cc, { key:key, type:'diary', date:date, title:title, excerpt:String(day.diary || '').slice(0, 140), photos:(day.imgs || []).length, shorts:shorts });
    }catch(e){ return false; }
  }

  /* ---------- EXIF 후보 (안전장치 4종) ---------- */
  function paintExif(){
    var on = exifEnabled();
    var cb = q('v346ExifOn'); if(cb) cb.checked = on;
    var dm = q('v346ExifDomestic'); if(dm) dm.checked = domesticEnabled();
    var pk = q('v346PickPhotos'); if(pk) pk.disabled = !on;
    var inp = q('v346PhotoInput'); if(inp) inp.disabled = !on;
    paintCandidates();
  }
  function paintCandidates(){
    var box = q('v346PhotoCands'); if(!box) return;
    if(!candidates.length){ box.hidden = true; var l0 = q('v346CandList'); if(l0) l0.innerHTML = ''; return; }
    box.hidden = false;
    var h = '';
    for(var i = 0; i < candidates.length; i++){
      var c = candidates[i];
      h += '<label class="v346candRow" data-v346-candrow="' + i + '">' +
        '<input type="checkbox" data-v346-cand="' + i + '">' +
        (c.src ? '<img src="' + esc(c.src) + '" alt="">' : '') +
        '<span class="v346candTx"><b>' + esc(flagOf(c.cc) + ' ' + displayName(c.cc)) + '</b>' + esc(String(c.date || '')) + ' · ' + esc(String(c.fileName || '')) + '</span></label>';
    }
    var l = q('v346CandList'); if(l) l.innerHTML = h;
    var rb = q('v346CandRegister'); if(rb) rb.textContent = t('exifRegister', { n:String(candidates.length) });
  }
  function setNote(text){
    var n = q('v346ExifNote'); if(!n) return;
    if(!text){ n.hidden = true; n.textContent = ''; n.innerHTML = ''; return; }
    n.hidden = false; n.innerHTML = text;
  }
  function readFileBuf(file){
    return new Promise(function(res){
      try{
        var sl = (file && file.slice) ? file.slice(0, 384 * 1024) : file;
        if(sl && sl.arrayBuffer){ sl.arrayBuffer().then(function(b){ res(new Uint8Array(b)); }, function(){ res(null); }); }
        else res(null);
      }catch(e){ res(null); }
    });
  }
  function dateKeyOf(ms){
    try{ var d = new Date(Number(ms) || Date.now()); var p = function(n){ return (n < 10 ? '0' : '') + n; }; return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate()); }catch(e){ return ''; }
  }
  function revokeCandidates(){
    for(var i = 0; i < candidates.length; i++){ try{ if(candidates[i] && candidates[i].src && candidates[i].src.indexOf('blob:') === 0) URL.revokeObjectURL(candidates[i].src); }catch(e){} }
  }
  function clearCandidates(){ revokeCandidates(); candidates = []; paintCandidates(); }
  function handleFiles(files){
    if(!exifEnabled()){ toast(t('exifNeedOn')); return false; }
    if(exifBusy) return false;
    var arr = []; try{ for(var i = 0; i < (files || []).length; i++){ if(files[i]) arr.push(files[i]); } }catch(e){ arr = []; }
    if(!arr.length) return false;
    clearCandidates();
    setNote('');
    exifBusy = true;
    var noGps = 0, domSkip = 0, idx = 0;
    var seq = Promise.resolve();
    for(var k = 0; k < arr.length; k++){
      (function(ii){
        seq = seq.then(function(){
          idx = ii + 1;
          var f = arr[ii];
          try{ if(window.jb346 && window.jb346Toast) {} }catch(eT){}
          return readFileBuf(f).then(function(u8){
            var ex = null;
            try{ ex = (u8 && window.jb265 && typeof window.jb265.exifRead === 'function') ? window.jb265.exifRead(u8) : null; }catch(e0){ ex = null; }
            var lat = ex && ex.lat != null ? Number(ex.lat) : null;
            var lon = ex && ex.lon != null ? Number(ex.lon) : null;
            /* 안전장치 ②: GPS 없는 사진(스샷·카톡·다운로드) 자동 제외 */
            if(lat == null || lon == null || !isFinite(lat) || !isFinite(lon)){ noGps++; return; }
            var cc = ccAtLatLon(lat, lon);
            if(!cc){ noGps++; return; }
            /* 안전장치 ③: 기본은 거주 국가 밖(해외) GPS만 */
            if(cc === RESIDENCE && !domesticEnabled()){ domSkip++; return; }
            var ms = (ex && ex.time) ? Number(ex.time) : (Number(f.lastModified) || Date.now());
            var src = '';
            try{ if(typeof URL !== 'undefined' && URL.createObjectURL) src = URL.createObjectURL(f); }catch(e2){ src = ''; }
            candidates.push({ cc:cc, date:dateKeyOf(ms), lat:lat, lon:lon, src:src, fileName:String(f.name || 'photo').slice(0, 28) });
          });
        });
      })(k);
    }
    seq.then(function(){
      exifBusy = false;
      var notes = '';
      if(noGps) notes += '<div data-v346-note="nops">' + esc(t('exifNoGps', { n:String(noGps) })) + '</div>';
      if(domSkip) notes += '<div data-v346-note="dom">' + esc(t('exifDomesticSkipped', { n:String(domSkip) })) + '</div>';
      setNote(notes);
      paintCandidates();
    }, function(){
      exifBusy = false; paintCandidates();
    });
    return true;
  }
  function registerChecked(){
    if(!candidates.length){ toast(t('exifPickFirst')); return false; }
    var picked = [];
    var list = q('v346CandList');
    if(list && list.querySelectorAll){
      var cbs = list.querySelectorAll('input[data-v346-cand]');
      for(var i = 0; i < cbs.length; i++){
        if(cbs[i].checked){
          var idx = parseInt(String(cbs[i].getAttribute('data-v346-cand') || ''), 10);
          if(candidates[idx]) picked.push(candidates[idx]);
        }
      }
    }
    if(!picked.length){ toast(t('exifPickFirst')); return false; }
    var names = [], seen = {};
    for(var p = 0; p < picked.length; p++){
      var it = picked[p];
      addRecord(it.cc, { key:'photo:' + it.cc + ':' + it.date + ':' + (it.fileName || ''), type:'photo', date:it.date, label:it.fileName || '' });
      if(!seen[it.cc]){ seen[it.cc] = 1; names.push(displayName(it.cc)); }
    }
    toast(t('exifRegisterDone', { n:String(picked.length), c:names.join(', ') }));
    selected = picked[0].cc;
    clearCandidates();
    setNote('');
    paintMap();
    return true;
  }
  function manualAdd(){
    var csel = q('v346ManualCountry'), ysel = q('v346ManualYear');
    var cc = csel ? String(csel.value || '') : '';
    var yy = ysel ? String(ysel.value || '') : '';
    if(!cc){ toast(t('noCountry')); return false; }
    if(!yy) yy = String((new Date()).getFullYear());
    addRecord(cc, { key:'manual:' + cc + ':' + yy + ':' + Date.now(), type:'photo', date:yy + '-01-01', label:yy + '年' });
    selected = cc;
    toast(t('exifManualDone', { c:displayName(cc), y:yy }));
    paintMap();
    return true;
  }

  /* ---------- 자랑 카드 ---------- */
  function showShareCard(announce){
    var card = q('v346WorldShareCard'); if(!card) return false;
    var st = load();
    var vis = visitedList(st);
    var flags = '', names = [];
    for(var i = 0; i < Math.min(vis.length, 12); i++){ flags += flagOf(vis[i]) + ' '; names.push(flagOf(vis[i]) + ' ' + displayName(vis[i])); }
    var sub = q('v346ScSub'); if(sub) sub.textContent = t('visitedFmt', { n:String(vis.length), p:percentStr(vis.length) });
    var fl = q('v346ScFlags');
    if(fl){
      if(!vis.length) fl.textContent = t('noVisited');
      else fl.textContent = flags + (vis.length > 12 ? ' ' + t('andMore', { n:String(vis.length - 12) }) : '');
    }
    card.hidden = false;
    card.setAttribute('data-v346-count', String(vis.length));
    if(announce) toast(t('cardDone'));
    return true;
  }
  function shareText(){
    var st = load();
    var vis = visitedList(st);
    var names = [];
    for(var i = 0; i < Math.min(vis.length, 8); i++) names.push(flagOf(vis[i]) + ' ' + displayName(vis[i]));
    var listTxt = names.join(', ') + (vis.length > 8 ? ' ' + t('andMore', { n:String(vis.length - 8) }) : '');
    return t('shareTextFmt', { n:String(vis.length), p:percentStr(vis.length), list:listTxt });
  }
  function sendShareCard(){
    var text = shareText();
    var copied = function(){ toast(t('cardCopied')); };
    try{
      if(typeof navigator !== 'undefined' && typeof navigator.share === 'function'){
        var pr = navigator.share({ title:t('cardTitle'), text:text });
        if(pr && pr.then){ pr.then(function(){}, function(err){ if(err && String(err.name || '') === 'AbortError') return; copyText(text, copied); }); return true; }
      }
    }catch(e){}
    return copyText(text, copied);
  }
  function copyText(text, done){
    try{
      if(typeof navigator !== 'undefined' && navigator.clipboard && navigator.clipboard.writeText){
        navigator.clipboard.writeText(text).then(done, function(){ legacyCopy(text, done); });
        return true;
      }
    }catch(e){}
    return legacyCopy(text, done);
  }
  function legacyCopy(text, done){
    try{
      var ta = document.createElement('textarea'); ta.value = text; ta.setAttribute('readonly', '');
      ta.style.position = 'fixed'; ta.style.left = '-9999px'; (document.body || document.documentElement).appendChild(ta);
      try{ ta.focus(); ta.select(); }catch(e0){}
      var ok = false; try{ ok = document.execCommand && document.execCommand('copy'); }catch(e1){ ok = false; }
      try{ ta.parentNode.removeChild(ta); }catch(e2){}
      if(ok && done) done();
      return !!ok;
    }catch(e3){ return false; }
  }

  /* ---------- 열기/닫기 ---------- */
  function open(){
    var m = ensureModal();
    paintLabels();
    var card = q('v346WorldShareCard'); if(card) card.hidden = true;
    setNote('');
    paintExif();
    paintMap();
    m.hidden = false;
    try{ if(window.jb346 && typeof window.jb346.syncLauncher === 'function') window.jb346.syncLauncher(); }catch(e){}
    return true;
  }
  function close(){
    var m = q('v346WorldModal'); if(m) m.hidden = true;
    try{ if(window.jb346 && typeof window.jb346.syncLauncher === 'function') window.jb346.syncLauncher(); }catch(e){}
    return true;
  }

  function init(){
    try{ injectCss(); }catch(e0){}
    try{ if(window.jb346 && typeof window.jb346.addDict === 'function') window.jb346.addDict('map', V346M_T); }catch(e1){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb346Map = {
        version: 346,
        i18n: V346M_T, t: t,
        total: TOTAL,
        open: open, close: close,
        selectCountry: selectCountry,
        toggleCountry: toggleCountry,
        addRecord: addRecord,
        addFromDiary: addFromDiary,
        status: function(){
          var st = load(); var vis = visitedList(st);
          return { visited:vis, count:vis.length, total:TOTAL, pct:percentStr(vis.length), state:st, selected:selected };
        },
        displayName: displayName, flagOf: flagOf,
        ccAtLatLon: ccAtLatLon,
        exif: {
          enabled: exifEnabled, setEnabled: setExifEnabled,
          domestic: domesticEnabled, setDomestic: setDomesticEnabled,
          residence: function(){ return RESIDENCE; },
          handleFiles: handleFiles,
          candidates: function(){ return candidates.slice(); },
          registerChecked: registerChecked,
          manualAdd: manualAdd,
          clear: clearCandidates,
          reset: function(){ try{ localStorage.removeItem(LS_EXIF); localStorage.removeItem(LS_DOM); }catch(e){} }
        },
        resetWorld: function(){ try{ localStorage.removeItem(LS_WORLD); }catch(e){} selected=''; paintMap(); },
        showShareCard: showShareCard, shareText: shareText, sendShareCard: sendShareCard
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 실행(검사) */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eInit){}
})();
