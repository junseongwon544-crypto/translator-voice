/* =====================================================================
   v354 🗣️ 자유게시판 시드 20개(실전 꿀팁 15 + 📔 여행 일기 3 + 🎬 쇼츠 2 · 7개 국어 · 세부 cebu 추가)
   · 기존 v344 시드 6개는 전부 삭제하고 20개로 교체
   =====================================================================
   v344 🗣️ 자유게시판 개편 + 🧭 3화면 일직선 배치 복구
   ① 여행자 보드 → 자유게시판 (7개 국어) · 도시/나라 필터 칩 · 도시별 초기 시드 글 6개
      · 블로그식 목록 → 눌러서 상세(v307) 그대로 · 상단 ✏️ 글쓰기 · 📝 내 글 · 🗑️ 내 글 삭제 · 날짜 자동 채움(v312)
      · 서버(/community/posts) 연결/실패/오프라인 어느 쪽이어도 시드 글·로컬 글·필터가 깨지지 않는다
   ② 커뮤니티(왼쪽) ↔ 번역기(가운데) ↔ 비서(오른쪽) 일직선 배치
      · 번역기 기본 모드: 잠김 | 커뮤니티 ↔ 번역기 ↔ 비서 | 잠김
      · 비서 기본 모드  : 잠김 | 커뮤니티 ↔ 비서 ↔ 번역기 | 잠김
      · 🤖 AI 대화(#swipeHintLeft)는 오른쪽 아래 탭 전용(스와이프 X · 길게 밀기 X)
      · 비서 화면 왼쪽 탭: 번역기 기본 → 🎙️ 번역기(돌아가기) / 비서 기본 → 🌏 커뮤니티
      · 커뮤니티 화면 오른쪽 탭: 번역기 기본 → 🎙️ 번역기 / 비서 기본 → 🧳 비서(돌아가기)
   index.html 여유가 1KB 미만이라 새 UI/동작은 이 모듈 하나에 모은다.
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  function v344Lang(){
    var l = 'ko';
    try{ l = String((typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function L(row){ return row ? String(row[v344Lang()] || row.en || row.ko || '') : ''; }
  var V344_T = {
    tabTr:{ko:'번역기', en:'Translator', ja:'翻訳', zh:'翻译', th:'แปลภาษา', vi:'Dịch', es:'Traductor', ru:'Переводчик'},
    tabTrip:{ko:'비서', en:'Assistant', ja:'アシスタント', zh:'助手', th:'ผู้ช่วย', vi:'Trợ lý', es:'Asistente', ru:'Ассистент'},
    tabComm:{ko:'커뮤니티', en:'Community', ja:'コミュニティ', zh:'社区', th:'ชุมชน', vi:'Cộng đồng', es:'Comunidad', ru:'Сообщество'},
    tabArTr:{ko:'눌러서 🎙️ 번역기로', en:'Tap to go to 🎙️ Translator', ja:'タップして 🎙️ 翻訳へ', zh:'点按前往 🎙️ 翻译', th:'แตะเพื่อไปที่ 🎙️ ตัวแปลภาษา', vi:'Nhấn để đến 🎙️ Dịch', es:'Toca para ir al 🎙️ Traductor', ru:'Нажмите, чтобы перейти к 🎙️ Переводчику.'},
    tabArTrip:{ko:'눌러서 🧳 여행 비서로', en:'Tap to go to 🧳 Travel assistant', ja:'タップして 🧳 旅行アシスタントへ', zh:'点按前往 🧳 旅行助手', th:'แตะเพื่อไปที่ 🧳 ผู้ช่วยเดินทาง', vi:'Nhấn để đến 🧳 Trợ lý du lịch', es:'Toca para ir al 🧳 Asistente de viaje', ru:'Нажмите, чтобы перейти в 🧳 Помощник по путешествиям.'},
    tabArComm:{ko:'눌러서 🌏 커뮤니티로', en:'Tap to go to 🌏 Community', ja:'タップして 🌏 コミュニティへ', zh:'点按前往 🌏 社区', th:'แตะเพื่อไปที่ 🌏 ชุมชน', vi:'Nhấn để đến 🌏 Cộng đồng', es:'Toca para ir a 🌏 Comunidad', ru:'Нажмите, чтобы перейти в 🌏 Сообщество'},
    all:{ko:'전체', en:'All', ja:'すべて', zh:'全部', th:'ทั้งหมด', vi:'Tất cả', es:'Todos', ru:'Все'},
    emptyCity:{ko:'이 도시에는 아직 글이 없어요 · 첫 글을 남겨 보세요', en:'No posts in this city yet · Be the first to share', ja:'この都市にはまだ投稿がありません · 最初の投稿をしてみましょう', zh:'这个城市还没有帖子 · 来发第一条吧', th:'เมืองนี้ยังไม่มีโพสต์ · มาเป็นคนแรกกัน', vi:'Thành phố này chưa có bài nào · Hãy là người đầu tiên', es:'Aún no hay publicaciones en esta ciudad · Sé el primero', ru:'В этом городе пока нет публикаций · Поделитесь первым'}
  };
  /* ---- ① 자유게시판 이름 (7개 국어) — index.html 의 V215_I18N 을 덮어쓴다 ---- */
  var RENAME = {
    v276Board:{ko:'자유게시판', en:'Free board', ja:'自由掲示板', zh:'自由讨论区', th:'กระดานพูดคุยเสรี', vi:'Bảng tự do', es:'Tablón libre', ru:'Бесплатная доска'},
    v276BoardHint:{ko:'여행지 이야기부터 일상까지 자유롭게 나눠요', en:'Share anything, from trip tips to daily life', ja:'旅の話から日常まで自由に共有しましょう', zh:'从旅行故事到日常，都可以自由分享', th:'แชร์ได้อิสระตั้งแต่เรื่องเที่ยวจนถึงชีวิตประจำวัน', vi:'Chia sẻ thoải mái từ chuyện du lịch đến đời thường', es:'Comparte libremente desde viajes hasta el día a día', ru:'Делитесь чем угодно: от советов о путешествии до повседневной жизни.'},
    v276SeedBoardT:{ko:'자유게시판 사용법', en:'How to use the free board', ja:'自由掲示板の使い方', zh:'自由讨论区使用说明', th:'วิธีใช้กระดานพูดคุยเสรี', vi:'Cách dùng bảng tự do', es:'Cómo usar el tablón libre', ru:'Как пользоваться бесплатной доской'}
  };
  var BOARD_ICO = '🗣️';

  /* ---- ② 나라 · 도시 표 ---- */
  var COUNTRY = {
    th:{flag:'🇹🇭', name:{ko:'태국', en:'Thailand', ja:'タイ', zh:'泰国', th:'ประเทศไทย', vi:'Thái Lan', es:'Tailandia', ru:'Таиланд'}},
    jp:{flag:'🇯🇵', name:{ko:'일본', en:'Japan', ja:'日本', zh:'日本', th:'ญี่ปุ่น', vi:'Nhật Bản', es:'Japón', ru:'Япония'}},
    kr:{flag:'🇰🇷', name:{ko:'한국', en:'South Korea', ja:'韓国', zh:'韩国', th:'เกาหลีใต้', vi:'Hàn Quốc', es:'Corea del Sur', ru:'Южная Корея'}},
    tw:{flag:'🇹🇼', name:{ko:'대만', en:'Taiwan', ja:'台湾', zh:'台湾', th:'ไต้หวัน', vi:'Đài Loan', es:'Taiwán', ru:'Тайвань'}},
    sg:{flag:'🇸🇬', name:{ko:'싱가포르', en:'Singapore', ja:'シンガポール', zh:'新加坡', th:'สิงคโปร์', vi:'Singapore', es:'Singapur', ru:'Сингапур'}},
    vn:{flag:'🇻🇳', name:{ko:'베트남', en:'Vietnam', ja:'ベトナム', zh:'越南', th:'เวียดนาม', vi:'Việt Nam', es:'Vietnam', ru:'Вьетнам'}},
    my:{flag:'🇲🇾', name:{ko:'말레이시아', en:'Malaysia', ja:'マレーシア', zh:'马来西亚', th:'มาเลเซีย', vi:'Malaysia', es:'Malasia', ru:'Малайзия'}},
    ph:{flag:'🇵🇭', name:{ko:'필리핀', en:'Philippines', ja:'フィリピン', zh:'菲律宾', th:'ฟิลิปปินส์', vi:'Philippines', es:'Filipinas', ru:'Филиппины'}},
    id:{flag:'🇮🇩', name:{ko:'인도네시아', en:'Indonesia', ja:'インドネシア', zh:'印度尼西亚', th:'อินโดนีเซีย', vi:'Indonesia', es:'Indonesia', ru:'Индонезия'}},
    fr:{flag:'🇫🇷', name:{ko:'프랑스', en:'France', ja:'フランス', zh:'法国', th:'ฝรั่งเศส', vi:'Pháp', es:'Francia', ru:'Франция'}},
    gb:{flag:'🇬🇧', name:{ko:'영국', en:'United Kingdom', ja:'イギリス', zh:'英国', th:'สหราชอาณาจักร', vi:'Anh', es:'Reino Unido', ru:'Великобритания'}},
    us:{flag:'🇺🇸', name:{ko:'미국', en:'United States', ja:'アメリカ', zh:'美国', th:'สหรัฐอเมริกา', vi:'Hoa Kỳ', es:'Estados Unidos', ru:'Соединенные Штаты'}},
    gu:{flag:'🇬🇺', name:{ko:'괌', en:'Guam', ja:'グアム', zh:'关岛', th:'กวม', vi:'Guam', es:'Guam', ru:'Гуам'}},
    hk:{flag:'🇭🇰', name:{ko:'홍콩', en:'Hong Kong', ja:'香港', zh:'香港', th:'ฮ่องกง', vi:'Hồng Kông', es:'Hong Kong', ru:'Гонконг'}},
    mo:{flag:'🇲🇴', name:{ko:'마카오', en:'Macau', ja:'マカオ', zh:'澳门', th:'มาเก๊า', vi:'Ma Cao', es:'Macao', ru:'Макао'}}
  };
  var COUNTRY_ORDER = ['th', 'jp', 'kr', 'tw', 'sg', 'vn', 'my', 'ph', 'id', 'fr', 'gb', 'us', 'gu', 'hk', 'mo'];
  var CITY_COUNTRY = {
    bangkok:'th', chiangmai:'th', phuket:'th', pattaya:'th',
    tokyo:'jp', osaka:'jp', fukuoka:'jp', sapporo:'jp', okinawa:'jp',
    seoul:'kr', busan:'kr', taipei:'tw', singapore:'sg',
    hanoi:'vn', danang:'vn', hochiminh:'vn', kualalumpur:'my', manila:'ph', cebu:'ph', bali:'id',
    paris:'fr', london:'gb', newyork:'us', guam:'gu', hongkong:'hk', macau:'mo'
  };

  /* ---- ③ 도시별 초기 시드 글 6개 (읽기 전용 안내 글 · 상세 보기 가능) ---- */
  var SEEDS = [
    { id:'v354-seed-bkk-transit', city:'bangkok', date:'2026-12-23', type:'tip',
      t:{ko:'방콕 시내는 BTS·MRT + 그랩 조합이 편해요', en:'Bangkok is easiest with BTS/MRT plus Grab', ja:'バンコク市内はBTS・MRT＋Grabの組み合わせが便利', zh:'曼谷市区用 BTS·MRT 加 Grab 最方便', th:'ในกรุงเทพฯ ใช้ BTS/MRT คู่กับ Grab สะดวกที่สุด', vi:'Ở Bangkok dùng BTS/MRT kết hợp Grab là tiện nhất', es:'En Bangkok lo más fácil es BTS/MRT combinado con Grab', ru:'В Бангкоке проще всего с BTS/MRT плюс Grab.'},
      b:{ko:'출퇴근 시간(17~20시)에는 도로가 막혀서 지하철이 빠르고, 2~3명이면 그랩이 더 저렴할 때도 있어요. 그랩은 호텔 로비나 큰 건물 앞에서 부르면 기사님 찾기 쉬워요.', en:'Roads jam at rush hour (5–8 pm), so the metro is faster; with 2–3 people Grab can be cheaper. Calling a Grab from a hotel lobby or a big building entrance makes pickup easy.', ja:'朝夕のラッシュ（17〜20時）は道路が渋滞するので電車が早いです。2〜3人ならGrabの方が安いことも。Grabはホテルのロビーや大きな建物の前から呼ぶと拾いやすいです。', zh:'上下班高峰(17~20点)道路堵，坐地铁更快；2~3人同行时 Grab 有时更便宜。在酒店大堂或大建筑门口叫车，司机更好找。', th:'ช่วงเร่งด่วน (17–20 น.) ถนนติดรถไฟฟ้าเร็วกว่า ถ้าไป 2–3 คน Grab อาจถูกกว่า เรียกรถจากล็อบบี้โรงแรมหรือหน้า อาคารใหญ่จะหาเจอง่าย', vi:'Giờ cao điểm (17–20h) đường tắc nên tàu điện nhanh hơn; đi 2–3 người thì Grab đôi khi rẻ hơn. Gọi Grab ở sảnh khách sạn hoặc trước toà nhà lớn sẽ dễ tìm tài xế.', es:'En hora punta (17–20 h) hay atascos, así que el metro es más rápido; entre 2–3 personas Grab puede salir más barato. Pedir el Grab desde el lobby del hotel o frente a un edificio grande facilita que te encuentren.', ru:'В час пик (17–20:00) дороги пробки, поэтому на метро быстрее; с 2–3 людьми Grab может быть дешевле. Позвонив в службу Grab из вестибюля отеля или у входа в большое здание, вы сможете легко забрать груз.'} },
    { id:'v354-seed-bkk-scam', city:'bangkok', date:'2026-12-23', type:'tip',
      t:{ko:'방콕 툭툭·사원 근처 사기 조심하세요', en:'Watch out for tuk-tuk and temple-area scams in Bangkok', ja:'バンコクのトゥクトゥク・寺院周りの詐欺に注意', zh:'曼谷嘟嘟车和寺庙周边要当心骗局', th:'ระวังมิจฉาชีพกับตุ๊กตุ๊กแถววัดในกรุงเทพฯ', vi:'Cảnh giác lừa đảo xe tuk-tuk và quanh chùa ở Bangkok', es:'Cuidado con las estafas de tuk-tuk y templos en Bangkok', ru:'Остерегайтесь мошенничества на тук-туках и в районе храмов в Бангкоке.'},
      b:{ko:'툭툭을 타기 전에 꼭 가격을 정하세요. "사원이 오늘 문 닫았으니 다른 곳 데려가 줄게"라는 말에 따라가지 말고, 보석·양복 가게는 일단 나와서 생각해 보세요.', en:'Always agree on the price before getting into a tuk-tuk. If someone says "the temple is closed today, I\'ll take you somewhere else", don\'t go — and step out before deciding at gem or tailor shops.', ja:'トゥクトゥクは乗る前に必ず値段を決めましょう。「今日お寺は閉まっているから別の所へ案内する」と言われてもついて行かず、宝石店・仕立て屋は一度外に出て考えましょう。', zh:'上嘟嘟车前一定先谈好价钱。有人说"今天寺庙关门，我带你去别处"，不要跟去；宝石店、裁缝店先进去看也最好出来再想想。', th:'ตกลงราคาก่อนขึ้นตุ๊กตุ๊กทุกครั้ง ถ้ามีคนบอกว่า "วันนี้วัดปิด เดี๋ยวพาไปที่อื่น" อย่าไปด้วย ร้านจิวเวลรี่และร้านตัดสูทให้ออกมาค่อยคิดก่อน', vi:'Luôn thỏa giá trước khi lên tuk-tuk. Nếu ai nói "hôm nay chùa đóng, tôi đưa đi nơi khác", đừng đi theo; vào tiệm đá quý hay tiệm may thì nên ra ngoài rồi tính tiếp.', es:'Acuerda el precio antes de subir a un tuk-tuk. Si alguien dice "hoy el templo está cerrado, te llevo a otro sitio", no vayas; si entras a una joyería o sastrería, sal antes de decidir.', ru:'Всегда договаривайтесь о цене, прежде чем сесть в тук-тук. Если кто-то говорит: «Храм сегодня закрыт, я отвезу тебя куда-нибудь еще», не уходите — и выйдите, прежде чем сделать выбор в магазине драгоценных камней или в ателье по пошиву одежды.'} },
    { id:'v354-seed-pty-songthaew', city:'pattaya', date:'2026-12-23', type:'tip',
      t:{ko:'파타야 쏭테우·야시장 시간 팁', en:'Pattaya songthaew and night market timing tips', ja:'パタヤのソンテウ・ナイトマーケットの時間のコツ', zh:'芭提雅双条车和夜市时间小贴士', th:'เคล็ดลับรถสองแถวและตลาดกลางคืนพัทยา', vi:'Mẹo songthaew và chợ đêm ở Pattaya', es:'Consejos de songthaew y mercado nocturno en Pattaya', ru:'Советы по выбору времени для сонгтеу и ночного рынка в Паттайе'},
      b:{ko:'쏭테우(픽업트럭 택시)는 달리고 있을 때 손을 들고, 내릴 때 요금을 내요. 해변 도로는 저녁에 붐비니 야시장은 18시 이후에 가는 게 좋아요.', en:'Flag down a songthaew (pickup taxi) while it\'s moving and pay when you get off. Beach Road is busy in the evening, so the night market is best after 6 pm.', ja:'ソンテウ（ピックアップトラックのタクシー）は走っている時に手を挙げ、降りる時に料金を払います。ビーチロードは夕方混むので、ナイトマーケットは18時以降がおすすめです。', zh:'双条车（皮卡出租车）在行驶中招手拦车，下车时付钱。海滨路晚上很堵，夜市最好18点以后去。', th:'รถสองแถวโบกขณะวิ่งแล้วจ่ายตอนลงรถ ถนนเลียบหาดช่วงเย็นรถติด ตลาดกลางคืนควรไปหลัง 18:00 น.', vi:'Vẫy songthaew (taxi bán tải) khi xe đang chạy và trả tiền khi xuống. Đường ven biển đông vào buổi tối nên chợ đêm nên đi sau 18h.', es:'Haz señas a un songthaew (taxi pickup) mientras circula y paga al bajarte. La avenida de la playa se llena por la noche, así que el mercado nocturno se disfruta mejor después de las 18:00.', ru:'Остановите сонгтеу (такси-пикап) во время движения и заплатите, когда выйдете. Вечером на Бич-Роуд многолюдно, поэтому ночной рынок лучше всего работает после 18:00.'} },
    { id:'v354-seed-cnx-redtruck', city:'chiangmai', date:'2026-12-23', type:'tip',
      t:{ko:'치앙마이 레드카 타는 법·님만해민 마사지', en:'How to ride a Chiang Mai red truck · Nimman massage tips', ja:'チェンマイのレッドトラックの乗り方・ニマンヘミンでのマッサージ', zh:'清迈红车怎么坐·宁曼路按摩', th:'วิธีนั่งรถแดงเชียงใหม่ · นวดย่านนิมมาน', vi:'Cách đi xe đỏ Chiang Mai · massage Nimman', es:'Cómo tomar el camión rojo en Chiang Mai · masajes en Nimman', ru:'Как ездить на красном грузовике Чиангмая · Советы по массажу Ниммана'},
      b:{ko:'치앙마이는 빨간 픽업 \'레드카\'가 편한데, 차에 타서 목적지를 말하고 30~50밧 정도 내요. 님만해민 마사지는 오후 일찍 가야 대기 없이 들어갈 수 있어요.', en:'In Chiang Mai the red pickup trucks (songthaew) are handy: tell the driver your stop when you get in and pay about 30–50 baht. For Nimman massages, go early in the afternoon to avoid the wait.', ja:'チェンマイは赤いピックアップ「ソンテウ」が便利です。乗ってから行き先を伝え、30〜50バーツほど払います。ニマンヘミンのマッサージは午後早めに行くと待たずに入れます。', zh:'清迈坐红色皮卡\'双条车\'最方便，上车告诉司机目的地，给30~50铢左右。宁曼路按摩下午早点去不用排队。', th:'เชียงใหม่ใช้รถแดงสะดวก บอกที่หมายตอนขึ้นรถแล้วจ่ายราว 30–50 บาท นวดย่านนิมมานถ้าไปช่วงบ่ายต้นๆ จะไม่ต้องรอคิว', vi:'Ở Chiang Mai xe bán tải đỏ (songthaew) rất tiện: lên xe nói điểm đến rồi trả khoảng 30–50 baht. Massage khu Nimman nên đi đầu giờ chiều để khỏi phải chờ.', es:'En Chiang Mai los songthaew rojos son muy prácticos: al subir di tu parada y paga unos 30–50 baht. Los masajes de Nimman se disfrutan mejor a primera hora de la tarde, sin esperas.', ru:'В Чиангмае на помощь приходят красные пикапы (сонгтеу): при посадке сообщите водителю о своей остановке и заплатите около 30–50 бат. На массаж Ниммана приходите рано днем, чтобы не ждать.'} },
    { id:'v354-seed-hkt-taxi', city:'phuket', date:'2026-12-23', type:'tip',
      t:{ko:'푸켓 공항 택시는 정가 확인부터', en:'Check the flat fare first for Phuket airport taxis', ja:'プーケット空港タクシーは定額を先に確認', zh:'普吉机场打车先确认固定价', th:'แท็กซี่สนามบินภูเก็ตราคาเหมา ตรวจราคาก่อนขึ้น', vi:'Taxi sân bay Phuket: xác nhận giá cố định trước', es:'Taxi del aeropuerto de Phuket: confirma la tarifa fija', ru:'Сначала проверьте фиксированную стоимость проезда на такси в аэропорту Пхукета.'},
      b:{ko:'푸켓 공항 택시는 호텔마다 가격표가 붙어 있어요. 탑승 전에 가격을 확인하고, 그랩이 더 저렴하면 그랩을 불러도 돼요. 시내 툭툭도 미터기가 없어 반드시 흥정이에요.', en:'Phuket airport taxis post fixed fares by hotel zone. Check the price before getting in, and if Grab is cheaper, call a Grab instead. Town tuk-tuks have no meter, so always agree on the fare.', ja:'プーケット空港のタクシーはホテルごとの料金表があります。乗る前に料金を確認し、Grabの方が安ければGrabを呼びましょう。市内のトゥクトゥクはメーターがないので必ず交渉です。', zh:'普吉机场出租车按酒店区域贴好价目表。上车前先问清楚，Grab更便宜就改叫Grab。市区嘟嘟车没有计价器，一定要讲价。', th:'แท็กซี่สนามบินภูเก็ตมีราคาเหมาบอกตามโซนโรงแรม ดูราคาก่อนขึ้น ถ้า Grab ถูกกว่าเรียก Grab ได้ ตุ๊กตุ๊กในเมืองไม่มีมิเตอร์ต้องตกลงราคา', vi:'Taxi sân bay Phuket có bảng giá cố định theo khu khách sạn. Xem giá trước khi lên, nếu Grab rẻ hơn thì gọi Grab. Tuk-tuk trong phố không có đồng hồ nên phải mặc cả.', es:'Los taxis del aeropuerto de Phuket tienen tarifas fijas por zona de hotel. Pregunta el precio antes de subir y, si Grab sale más barato, pide un Grab. Los tuk-tuk de la ciudad no tienen taxímetro: siempre negocia.', ru:'Такси в аэропорту Пхукета устанавливают фиксированные тарифы по зонам отеля. Прежде чем войти, проверьте цену, и если Grab дешевле, вместо этого позвоните в Grab. В городских тук-туках нет счетчика, поэтому о стоимости проезда всегда договаривайтесь.'} },
    { id:'v354-seed-tyo-exit', city:'tokyo', date:'2026-12-23', type:'tip',
      t:{ko:'도쿄 지하철 출구 번호·IC 카드 팁', en:'Tokyo subway exit numbers and IC card tips', ja:'東京メトロの出口番号・ICカードのコツ', zh:'东京地铁出口编号和 IC 卡小贴士', th:'เลขทางออกและบัตร IC รถไฟฟ้าใต้ดินโตเกียว', vi:'Số cửa ra và thẻ IC ở tàu điện ngầm Tokyo', es:'Números de salida y tarjeta IC del metro de Tokio', ru:'Номера выходов из токийского метро и советы по использованию IC-карт'},
      b:{ko:'출구 번호와 역 번호를 함께 확인하면 길을 잃기 쉬워요. Suica·PASMO 같은 IC 카드 하나면 지하철·버스·편의점 결제가 다 돼요. 환승할 때는 같은 역 안에서도 많이 걸어요.', en:'Check the exit number and station code together so you don\'t get lost. One IC card (Suica or PASMO) covers subways, buses and convenience stores. Transfers inside big stations can be a long walk.', ja:'出口番号と駅番号を一緒に確認すると迷いにくいです。Suica・PASMOなどのICカード1枚で地下鉄・バス・コンビニの支払いができます。大きな駅の乗り換えはけっこう歩きます。', zh:'同时看清出口号和车站编号就不容易迷路。一张 Suica·PASMO 等 IC 卡能坐地铁、公交，还能在便利店付款。大站里换乘要走不少路。', th:'ดูเลขทางออกคู่กับรหัสสถานีจะหลงยากขึ้น บัตร IC อย่าง Suica หรือ PASMO ใบเดียวจ่ายได้ทั้งรถไฟฟ้า รถเมล์ และร้านสะดวกซื้อ ต่อรถในสถานีใหญ่อาจเดินไกล', vi:'Xem số cửa ra cùng mã ga để khỏi lạc. Một thẻ IC (Suica, PASMO) dùng được cho tàu điện, xe buýt và cửa hàng tiện lợi. Chuyển tuyến trong ga lớn có thể phải đi bộ khá xa.', es:'Mira juntos el número de salida y el código de estación para no perderte. Una tarjeta IC (Suica o PASMO) sirve para metro, autobuses y tiendas de conveniencia. Los transbordos en estaciones grandes son un buen paseo.', ru:'Проверьте номер выхода и код станции вместе, чтобы не заблудиться. Одна карта IC (Suica или PASMO) распространяется на метро, ​​автобусы и магазины повседневного спроса. Трансферы внутри больших станций могут занять долгую прогулку.'} },
    { id:'v354-seed-osa-rapit', city:'osaka', date:'2026-12-23', type:'tip',
      t:{ko:'오사카 난카이 라피트·도톤보리 대기 팁', en:'Osaka Nankai Rapi:t and Dotonbori queue tips', ja:'大阪 南海ラピート・道頓堀の待ち時間のコツ', zh:'大阪南海特急 Rapi:t·道顿堀排队小贴士', th:'รถด่วนนันไก ราพีท โอซาก้า · ต่อแถวโดทงโบริ', vi:'Tàu Nankai Rapi:t và xếp hàng ở Dotonbori, Osaka', es:'Nankai Rapi:t de Osaka y colas en Dotonbori', ru:'Советы по очереди в Осаке Нанкай Рапи:т и Дотонбори'},
      b:{ko:'간사이공항에서 난바까지는 난카이 라피트가 빠르고 편해요. 도톤보리 인기 식당은 18~20시에 줄이 길어서, 17시 전이나 21시 이후에 가면 덜 기다려요.', en:'From Kansai Airport to Namba, the Nankai Rapi:t is fast and comfortable. Popular Dotonbori restaurants have long lines from 6 to 8 pm — go before 5 pm or after 9 pm to wait less.', ja:'関西空港から難波までは南海ラピートが速くて快適です。道頓堀の人気店は18〜20時に行列が長いので、17時前か21時以降に行くと待ちが少ないです。', zh:'关西机场到难波坐南海 Rapi:t 又快又舒服。道顿堀热门餐厅18~20点排长队，17点前或21点后去能少等些。', th:'จากสนามบินคันไซไปนัมบะ รถด่วนนันไก Rapi:t เร็วและสบาย ร้านดังในโดทงโบริช่วง 18–20 น. คิวยาว ถ้าไปก่อน 17 น. หรือหลัง 21 น. จะรอน้อยลง', vi:'Từ sân bay Kansai vào Namba, tàu Nankai Rapi:t nhanh và thoải mái. Quán nổi tiếng ở Dotonbori xếp hàng dài từ 18–20h; đi trước 17h hoặc sau 21h sẽ đỡ chờ hơn.', es:'Del aeropuerto de Kansai a Namba, el Nankai Rapi:t es rápido y cómodo. Los restaurantes populares de Dotonbori tienen colas largas de 18 a 20 h; ve antes de las 17 h o después de las 21 h.', ru:'Из аэропорта Кансай в Намбу можно добраться на поезде Nankai Rapi:t быстро и комфортно. В популярных ресторанах Дотонбори длинные очереди с 18:00 до 20:00 — приходите до 17:00 или после 21:00, чтобы меньше ждать.'} },
    { id:'v354-seed-fuk-airport', city:'fukuoka', date:'2026-12-23', type:'tip',
      t:{ko:'후쿠오카 공항→하카타 5분·현금 챙기기', en:'Fukuoka airport to Hakata in 5 minutes · carry some cash', ja:'福岡空港→博多5分・現金も少し準備', zh:'福冈机场到博多5分钟·备点现金', th:'สนามบินฟุกุโอกะ→ฮากาตะ 5 นาที · เตรียมเงินสด', vi:'Sân bay Fukuoka tới Hakata 5 phút · nhớ mang tiền mặt', es:'Aeropuerto de Fukuoka a Hakata en 5 minutos · lleva efectivo', ru:'Из аэропорта Фукуока до Хакаты за 5 минут · возьмите с собой немного наличных'},
      b:{ko:'후쿠오카 공항은 도심과 가까워서 지하철로 하카타역까지 5분이면 가요. 한국과 달리 작은 식당·시장은 현금만 받는 곳도 있으니 1만엔 정도는 현금으로 준비해 두세요.', en:'Fukuoka Airport is close to downtown: the subway reaches Hakata Station in about 5 minutes. Some small restaurants and markets take cash only, so keep around 10,000 yen in cash.', ja:'福岡空港は市街地に近く、地下鉄で博多駅まで約5分です。小さな食堂や市場では現金のみの店もあるので、1万円ほどは現金で持っておきましょう。', zh:'福冈机场离市区很近，坐地铁到博多站约5分钟。有些小餐馆、市场只收现金，建议备好1万日元左右的现金。', th:'สนามบินฟุกุโอกะใกล้ตัวเมือง นั่งรถไฟฟ้าใต้ดินไปสถานีฮากาตะราว 5 นาที ร้านเล็กและตลาดบางที่รับเฉพาะเงินสด ควรเตรียมเงินสดราว 10,000 เยน', vi:'Sân bay Fukuoka gần trung tâm: tàu điện ngầm tới ga Hakata chỉ khoảng 5 phút. Một số quán nhỏ và chợ chỉ nhận tiền mặt, nên giữ khoảng 10.000 yên tiền mặt.', es:'El aeropuerto de Fukuoka está cerca del centro: el metro llega a la estación de Hakata en unos 5 minutos. Algunos restaurantes pequeños y mercados solo aceptan efectivo, así que lleva unos 10.000 yenes en efectivo.', ru:'Аэропорт Фукуока находится недалеко от центра города: метро доходит до станции Хаката примерно за 5 минут. Некоторые небольшие рестораны и рынки принимают только наличные, поэтому держите около 10 000 иен наличными.'} },
    { id:'v354-seed-dad-money', city:'danang', date:'2026-12-23', type:'tip',
      t:{ko:'다낭 공항은 그랩, 환전은 시내에서', en:'Grab at Da Nang airport, exchange money in town', ja:'ダナン空港はGrab、両替は市内で', zh:'岘港机场叫 Grab，换钱去市区', th:'สนามบินดานังเรียกรถ Grab แลกเงินในเมือง', vi:'Sân bay Đà Nẵng gọi Grab, đổi tiền trong phố', es:'Grab en el aeropuerto de Da Nang y cambio de dinero en la ciudad', ru:'Возьмите в аэропорту Дананга и обменяйте деньги в городе.'},
      b:{ko:'다낭 공항에서는 그랩을 부르거나 미터기 택시를 타세요. 공항보다 시내 금은방·환전소 환율이 좋은 편이에요. 그랩 결제는 카드로 하면 거스름돈 걱정이 없어요.', en:'At Da Nang Airport, call a Grab or take a metered taxi. Gold shops and exchange counters in town usually give better rates than the airport. Paying Grab by card saves you change worries.', ja:'ダナン空港ではGrabを呼ぶかメータータクシーに乗りましょう。空港より市内の金券ショップ・両替所のレートが良いことが多いです。Grabはカード払いならお釣りの心配がありません。', zh:'在岘港机场可以叫 Grab 或坐打表出租车。市区的金店、换钱店汇率通常比机场好。Grab 用卡付款就不用担心找零。', th:'ที่สนามบินดานังเรียกรถ Grab หรือนั่งแท็กซี่มิเตอร์ ร้านทองและร้านแลกเงินในเมืองมักได้เรตดีกว่าสนามบิน จ่าย Grab ด้วยบัตรไม่ต้องกังวลเรื่องเงินทอน', vi:'Ở sân bay Đà Nẵng hãy gọi Grab hoặc đi taxi bấm đồng hồ. Tiệm vàng, tiệm đổi tiền trong phố thường có tỷ giá tốt hơn sân bay. Trả Grab bằng thẻ khỏi lo tiền thối.', es:'En el aeropuerto de Da Nang, pide un Grab o toma un taxi con taxímetro. Las joyerías y casas de cambio de la ciudad suelen dar mejor tasa que el aeropuerto. Pagar el Grab con tarjeta evita problemas de cambio.', ru:'В аэропорту Дананга вызовите Grab или возьмите такси по счетчику. В магазинах золота и обменных пунктах в городе курс обычно выше, чем в аэропорту. Оплата Grab картой избавит вас от забот.'} },
    { id:'v354-seed-han-oldq', city:'hanoi', date:'2026-12-23', type:'tip',
      t:{ko:'하노이 구시가지 횡단·에그커피 팁', en:'Crossing Hanoi\'s Old Quarter · egg coffee tips', ja:'ハノイ旧市街の横断・エッグコーヒーのコツ', zh:'河内老城区过马路·蛋咖啡小贴士', th:'ข้ามถนนย่านเมืองเก่าฮานอย · กาแฟไข่', vi:'Qua đường phố cổ Hà Nội · cà phê trứng', es:'Cruzar el barrio antiguo de Hanói · café de huevo', ru:'Пересечение старого квартала Ханоя · советы по приготовлению яичного кофе'},
      b:{ko:'하노이 구시가지는 오토바이가 많아서 천천히 일정한 속도로 건너면 차들이 피해 가요. 뛰면 오히려 위험해요. 에그커피는 골목 안 작은 카페가 더 조용하고 좋아요.', en:'Hanoi\'s Old Quarter is full of motorbikes: cross slowly at a steady pace and traffic will flow around you — running is more dangerous. For egg coffee, small alley cafés are quieter and nicer.', ja:'ハノイ旧市街はバイクが多く、ゆっくり一定の速さで渡ると車が避けてくれます。走ると逆に危険です。エッグコーヒーは路地裏の小さなカフェが静かでおすすめです。', zh:'河内老城区摩托车很多，匀速慢慢走，车会绕开你；跑反而更危险。蛋咖啡去小巷里的小店更安静。', th:'ย่านเมืองเก่าฮานอยมีมอเตอร์ไซค์เยอะ ข้ามถนนช้าๆ ด้วยความเร็วสม่ำเสมอ รถจะค่อยๆ หลบให้ วิ่งกลับอันตรายกว่า กาแฟไข่ร้านเล็กในซอยจะเงียบกว่า', vi:'Phố cổ Hà Nội nhiều xe máy: cứ đi bộ chậm và đều bước, xe sẽ tự tránh; chạy lại nguy hiểm hơn. Cà phê trứng ở quán nhỏ trong ngõ yên tĩnh và ngon hơn.', es:'El barrio antiguo de Hanói está lleno de motos: cruza despacio y a paso constante y el tráfico te rodea; correr es más peligroso. El café de huevo en cafeterías pequeñas de callejones es más tranquilo.', ru:'Старый квартал Ханоя полон мотоциклов: переходите дорогу медленно, в устойчивом темпе, и вас окружит поток машин — бег опаснее. Что касается яичного кофе, то небольшие уличные кафе тише и приятнее.'} },
    { id:'v354-seed-tpe-easycard', city:'taipei', date:'2026-12-23', type:'tip',
      t:{ko:'타이베이 이지카드·MRT 안에서는 음식 금지', en:'Taipei EasyCard · no food or drink on the MRT', ja:'台北の悠遊カード・MRT車内では飲食禁止', zh:'台北悠游卡·捷运上禁止饮食', th:'บัตร EasyCard ไทเป · ห้ามกินของบน MRT', vi:'Thẻ EasyCard Đài Bắc · cấm ăn uống trên tàu MRT', es:'EasyCard de Taipéi · prohibido comer en el MRT', ru:'Taipei EasyCard · в метро запрещено есть и пить'},
      b:{ko:'타이베이 MRT 안에서는 음식·음료를 마실 수 없어요. 어기면 과태료가 붙어요. 이지카드(悠遊卡) 하나면 MRT·버스·편의점까지 다 결제돼요. 공항에서 바로 살 수 있어요.', en:'Eating and drinking are not allowed on the Taipei MRT and fines apply. One EasyCard covers the MRT, buses and convenience stores — you can buy it right at the airport.', ja:'台北のMRT車内では飲食が禁止されていて、違反すると罰金があります。悠遊カード1枚でMRT・バス・コンビニの支払いができ、空港ですぐ買えます。', zh:'台北捷运车厢内禁止饮食，违规会被罚款。一张悠游卡就能坐捷运、公交，还能在便利店付款，机场就能买到。', th:'บนรถไฟฟ้า MRT ไทเปห้ามกินอาหารและเครื่องดื่ม มีค่าปรับ บัตร EasyCard ใบเดียวจ่ายได้ทั้ง MRT รถเมล์ และร้านสะดวกซื้อ ซื้อได้ที่สนามบินเลย', vi:'Trên tàu MRT Đài Bắc cấm ăn uống, vi phạm sẽ bị phạt. Một thẻ EasyCard dùng được cho MRT, xe buýt và cửa hàng tiện lợi — mua ngay ở sân bay.', es:'En el MRT de Taipéi no se puede comer ni beber y hay multas. Una EasyCard sirve para MRT, autobuses y tiendas de conveniencia, y se compra en el aeropuerto.', ru:'В метро Тайбэя запрещено есть и пить, за это взимаются штрафы. Одна карта EasyCard распространяется на метро, ​​автобусы и магазины — ее можно купить прямо в аэропорту.'} },
    { id:'v354-seed-sin-fine', city:'singapore', date:'2026-12-23', type:'tip',
      t:{ko:'싱가포르는 과태료가 엄격해요 · 컨택리스 결제', en:'Singapore fines are strict · use contactless pay', ja:'シンガポールは罰金が厳しい・コンタクトレス決済', zh:'新加坡罚款很严·用感应支付', th:'สิงคโปร์ค่าปรับหนัก · ใช้บัตรแตะจ่าย', vi:'Singapore phạt rất nặng · dùng thẻ chạm', es:'Las multas en Singapur son severas · pago sin contacto', ru:'В Сингапуре строгие штрафы · используйте бесконтактную оплату'},
      b:{ko:'무단 투기, MRT 안 음식, 정해진 곳 밖 흡연은 과태료가 붙어요. 껌도 반입·판매가 제한돼요. 대중교통은 해외 카드 컨택리스 탭으로 바로 탈 수 있어요.', en:'Littering, eating on the MRT and smoking outside marked areas all bring fines, and chewing gum is restricted. You can tap a foreign contactless card straight on public transport.', ja:'ポイ捨て、MRT車内での飲食、喫煙所以外での喫煙は罰金の対象で、ガムも輸入・販売が制限されています。公共交通は海外のコンタクトレスカードをタッチして乗れます。', zh:'乱扔垃圾、在捷运上饮食、在吸烟区外吸烟都会被罚款，口香糖也有入境和销售限制。公共交通可以直接刷境外感应卡。', th:'ทิ้งขยะ กินบน MRT หรือสูบบุหรี่นอกที่กำหนดมีค่าปรับ และหมากฝรั่งมีข้อจำกัด รถสาธารณะแตะจ่ายด้วยบัตรต่างประเทศแบบ contactless ได้เลย', vi:'Xả rác, ăn trên tàu MRT hay hút thuốc ngoài khu vực quy định đều bị phạt; kẹo cao su cũng bị hạn chế. Phương tiện công cộng chấp nhận chạm thẻ contactless nước ngoài.', es:'Tirar basura, comer en el MRT o fumar fuera de las zonas permitidas conlleva multas, y los chicles tienen restricciones. En el transporte público puedes tocar directamente con una tarjeta sin contacto extranjera.', ru:'За мусор, прием пищи в метро и курение вне отмеченных мест предусмотрены штрафы, а жевание жвачки запрещено. Иностранную бесконтактную карту можно использовать прямо в общественном транспорте.'} },
    { id:'v354-seed-dps-exchange', city:'bali', date:'2026-12-23', type:'tip',
      t:{ko:'발리 환전은 공식 환전소에서 · 그랩/고젝', en:'Change money at authorized counters in Bali · Grab/Gojek', ja:'バリの両替は公認両替所で・Grab/Gojek', zh:'巴厘岛换钱去正规兑换点·Grab/Gojek', th:'แลกเงินในบาหลีที่ร้านถูกกฎหมาย · Grab/Gojek', vi:'Đổi tiền ở Bali tại quầy có phép · Grab/Gojek', es:'Cambia dinero en Bali en casas autorizadas · Grab/Gojek', ru:'Меняйте деньги в авторизованных пунктах на Бали · Grab/Gojek'},
      b:{ko:'발리는 길가 간판만 붙은 환전소보다 \'Authorized Money Changer\' 같은 공식 환전소를 이용하세요. 그랩·고젝은 공항·관광지 일부 구역에서 승하차가 제한될 수 있어요.', en:'In Bali, use an authorized money changer rather than a roadside sign-only booth. Grab and Gojek pickups and drop-offs may be restricted in some airport or tourist zones.', ja:'バリでは看板だけの両替所より「Authorized Money Changer」のような公認両替所を使いましょう。GrabやGojekは空港や一部の観光地で乗り降りが制限されることがあります。', zh:'在巴厘岛别去只有招牌的路边兑换点，认准「Authorized Money Changer」这类正规兑换点。Grab、Gojek 在机场和部分景区可能会限制上下车。', th:'ที่บาหลีให้ใช้ร้านแลกเงินที่มีป้าย Authorized Money Changer แทนร้านริมถนน Grab และ Gojek อาจรับส่งจำกัดในสนามบินหรือแหล่งท่องเที่ยวบางโซน', vi:'Ở Bali hãy đổi tiền ở quầy "Authorized Money Changer" thay vì quán ven đường chỉ có biển hiệu. Grab và Gojek có thể bị hạn chế đón/trả ở một số khu sân bay, điểm du lịch.', es:'En Bali usa casas de cambio autorizadas (Authorized Money Changer) en vez de puestos de carretera con solo un cartel. Grab y Gojek pueden tener restricciones de recojo en el aeropuerto y algunas zonas turísticas.', ru:'На Бали пользуйтесь услугами авторизованного обменного пункта, а не придорожной будки с табличками. В некоторых аэропортах или туристических зонах посадка и высадка Grab и Gojek могут быть ограничены.'} },
    { id:'v354-seed-hkg-octopus', city:'hongkong', date:'2026-12-23', type:'tip',
      t:{ko:'홍콩 옥토퍼스 카드·실내 냉방 대비', en:'Hong Kong Octopus card · bring a layer for the AC', ja:'香港のオクトパスカード・室内の冷房対策', zh:'香港八达通·室内冷气记得带外套', th:'บัตรอ็อกโตปัสฮ่องกง · เตรียมผ้าบางกันห้องเย็น', vi:'Thẻ Octopus ở Hong Kong · mang áo mỏng vì điều hòa lạnh', es:'Tarjeta Octopus de Hong Kong · lleva algo para el aire acondicionado', ru:'Карта Гонконгского осьминога · принесите слой для кондиционера'},
      b:{ko:'홍콩은 옥토퍼스 카드 하나면 MTR·버스·편의점이 다 돼요. 공항에서 사서 남은 금액은 환불받을 수 있어요. 실내 에어컨이 세니 얇은 겉옷이나 목도리를 하나 챙기세요.', en:'In Hong Kong one Octopus card covers the MTR, buses and convenience stores, and you can buy it at the airport and get the balance refunded. Indoor air conditioning is strong, so bring a light layer or scarf.', ja:'香港はオクトパスカード1枚でMTR・バス・コンビニの支払いができます。空港で買えて残額は払い戻し可能です。室内の冷房が強いので薄手の上着かストールを1枚持っていきましょう。', zh:'香港一张八达通就能坐 MTR、公交，还能在便利店付款，机场就能买，余额可以退。室内冷气很足，带一件薄外套或围巾。', th:'ที่ฮ่องกงบัตร Octopus ใบเดียวใช้ได้ทั้ง MTR รถเมล์ และร้านสะดวกซื้อ ซื้อที่สนามบินและคืนยอดคงเหลือได้ แอร์ในอาคารเย็นมาก พกเสื้อคลุมบางหรือผ้าพันคอไปด้วย', vi:'Ở Hong Kong một thẻ Octopus dùng được cho MTR, xe buýt và cửa hàng tiện lợi; mua ở sân bay và hoàn lại số dư được. Điều hòa trong nhà rất lạnh nên mang theo áo khoác mỏng hoặc khăn.', es:'En Hong Kong una tarjeta Octopus sirve para MTR, autobuses y tiendas; se compra en el aeropuerto y se devuelve el saldo. El aire acondicionado interior es fuerte, así que lleva una capa ligera o bufanda.', ru:'В Гонконге одна карта Octopus распространяется на метро, ​​автобусы и магазины повседневного спроса, и вы можете купить ее в аэропорту и получить остаток. Кондиционер в помещении мощный, поэтому возьмите с собой легкую одежду или шарф.'} },
    { id:'v354-seed-ceb-hopping', city:'cebu', date:'2026-12-23', type:'tip',
      t:{ko:'세부는 그랩·호핑 투어 준비물 챙기기', en:'Cebu: Grab and what to pack for island hopping', ja:'セブはGrab・ホッピングツアーの持ち物', zh:'宿务用 Grab·跳岛游要带的东西', th:'เซบูใช้ Grab · เตรียมของไปทัวร์เกาะกระโดด', vi:'Cebu: dùng Grab và đồ cần mang khi đi nhảy đảo', es:'Cebú: Grab y qué llevar para el island hopping', ru:'Себу: возьмите с собой и что взять с собой для прогулки по островам'},
      b:{ko:'세부 시내는 그랩이 편하고, 공항에서도 그랩을 부를 수 있어요. 호핑 투어에 갈 때는 방수팩, 아쿠아슈즈, 여분 수건, 선크림을 꼭 챙기세요. 배를 갈아탈 때는 소지품을 잘 챙기세요.', en:'Grab works well around Cebu and you can call one from the airport too. For island-hopping tours, pack a waterproof pouch, aqua shoes, an extra towel and sunscreen — and keep an eye on your bag when changing boats.', ja:'セブ市内はGrabが便利で、空港からも呼べます。アイランドホッピングには防水ポーチ、マリンシューズ、替えのタオル、日焼け止めを必ず持っていきましょう。船を乗り換える時は荷物に注意を。', zh:'宿务市区用 Grab 很方便，机场也能叫。跳岛游一定带上防水袋、溯溪鞋、备用毛巾和防晒霜。换船时注意看好随身物品。', th:'ในตัวเมืองเซบูใช้ Grab สะดวก เรียกรถจากสนามบินได้ ทัวร์เกาะกระโดดควรพกซองกันน้ำ รองเท้าลุยน้ำ ผ้าเช็ดตัวสำรอง และครีมกันแดด ระวังกระเป๋าตอนเปลี่ยนเรือ', vi:'Trong thành phố Cebu, Grab rất tiện và gọi được ngay từ sân bay. Đi tour nhảy đảo nhớ mang túi chống nước, giày lội nước, khăn dự phòng, kem chống nắng — và để ý đồ khi đổi thuyền.', es:'En Cebú Grab funciona muy bien y también se pide desde el aeropuerto. Para el tour de islas lleva bolsa impermeable, zapatos de agua, toalla extra y protector solar; cuida tus cosas al cambiar de bote.', ru:'Grab хорошо работает в окрестностях Себу, и вы также можете позвонить ему из аэропорта. Для туров по островам возьмите с собой водонепроницаемую сумку, водную обувь, дополнительное полотенце и солнцезащитный крем — и следите за своей сумкой при смене лодки.'} },
    { id:'v354-seed-diary-bkk', city:'bangkok', date:'2026-12-24', type:'diary',
      t:{ko:'여행 일기 · 방콕 왓아룬 석양과 야시장 하루', en:'Travel diary · Wat Arun sunset and a night market in Bangkok', ja:'旅日記・バンコク ワットアルンの夕日とナイトマーケット', zh:'旅行日记·曼谷郑王庙日落和夜市', th:'บันทึกการเดินทาง · วัดอรุณยามเย็นและตลาดกลางคืนกรุงเทพฯ', vi:'Nhật ký du lịch · Hoàng hôn chùa Arun và chợ đêm Bangkok', es:'Diario de viaje · Atardecer en Wat Arun y mercado nocturno en Bangkok', ru:'Дневник путешествия · Закат Ват Арун и ночной рынок в Бангкоке'},
      b:{ko:'오후에는 차오프라야강 배를 타고 왓아룬에 가서 석양을 봤어요. 해가 질 때 강 건너로 비치는 탑이 정말 예뻤어요. 저녁에는 야시장에서 팟타이랑 망고 스무디를 먹고 숙소로 돌아왔어요. 걷기만 해도 1만 5천 걸음이었어요.', en:'In the afternoon we took a Chao Phraya boat to Wat Arun and watched the sunset. The temple glowing across the river at dusk was beautiful. In the evening we ate pad thai and mango smoothies at a night market, then headed back to the hotel. Just walking, we hit 15,000 steps.', ja:'午後はチャオプラヤ川の船でワットアルンへ行き、夕日を見ました。日が沈むとき川の向こうに浮かぶ塔がとてもきれいでした。夜はナイトマーケットでパッタイとマンゴースムージーを食べて宿へ。歩いただけで1万5千歩でした。', zh:'下午坐湄南河的船去了郑王庙看日落，太阳落山时河对岸的佛塔特别美。晚上在夜市吃了泰式炒河粉和芒果冰沙就回酒店了，光是走路就走了1万5千步。', th:'บ่ายนั่งเรือเจ้าพระยาไปวัดอรุณ ดูพระอาทิตย์ตก ยามตะวันลับฟ้าพระปรางค์ที่เห็นฝั่งตรงข้ามสวยมาก ตอนค่ำกินผัดไทยกับมะม่วงปั่นที่ตลาดกลางคืนแล้วกลับที่พัก เดินอย่างเดียวก็ได้ 15,000 ก้าว', vi:'Buổi chiều bọn mình đi thuyền sông Chao Phraya tới chùa Arun ngắm hoàng hôn. Lúc mặt trời lặn, tháp chùa bên kia sông đẹp lắm. Tối ăn pad thai và sinh tố xoài ở chợ đêm rồi về khách sạn. Chỉ đi bộ thôi đã 15.000 bước.', es:'Por la tarde tomamos un barco por el Chao Phraya hasta Wat Arun para ver el atardecer. Al caer el sol, la torre del templo brillaba al otro lado del río. Por la noche comimos pad thai y batidos de mango en un mercado nocturno y volvimos al hotel. Solo caminando llegamos a 15.000 pasos.', ru:'Днем мы сели на лодку Чао Прайя в Ват Арун и наблюдали закат. Храм, сияющий в сумерках над рекой, был прекрасен. Вечером мы поели пад тай и смузи из манго на ночном рынке, а затем направились обратно в отель. Просто идя, мы преодолели 15 000 шагов.'} },
    { id:'v354-seed-diary-tyo', city:'tokyo', date:'2026-12-24', type:'diary',
      t:{ko:'여행 일기 · 도쿄 아사쿠사에서 시부야까지 산책', en:'Travel diary · A walk from Asakusa to Shibuya in Tokyo', ja:'旅日記・東京 浅草から渋谷まで散歩', zh:'旅行日记·东京从浅草走到涩谷', th:'บันทึกการเดินทาง · เดินจากอาซากุสะถึงชิบูย่า โตเกียว', vi:'Nhật ký du lịch · Đi bộ từ Asakusa đến Shibuya, Tokyo', es:'Diario de viaje · Un paseo de Asakusa a Shibuya en Tokio', ru:'Дневник путешествия · Прогулка из Асакусы в Сибую в Токио'},
      b:{ko:'아침 일찍 아사쿠사 센소지를 돌고, 도중에 작은 빵집에서 멜론빵을 먹었어요. 오후에는 지하철로 시부야에 가서 스크램블 교차로를 구경하고, 옥상 전망대에서 도쿄 타워를 봤어요. 하루 종일 걷기 좋은 날씨였어요.', en:'Early in the morning we walked around Senso-ji in Asakusa and grabbed a melon bread at a tiny bakery on the way. In the afternoon we took the subway to Shibuya, watched the scramble crossing and saw Tokyo Tower from a rooftop terrace. Perfect walking weather all day.', ja:'朝早く浅草寺を回り、途中の小さなパン屋でメロンパンを食べました。午後は地下鉄で渋谷へ行き、スクランブル交差点を見て、屋上展望台から東京タワーを眺めました。一日中歩くのに気持ちのいい天気でした。', zh:'一早逛了浅草的浅草寺，路上在小面包店吃了菠萝包。下午坐地铁去涩谷看了全向十字路口，还在楼顶观景台看到了东京塔。一整天都很适合散步。', th:'เช้าแต่ไปไหว้วัดเซ็นโซจิที่อาซากุสะ แวะกินเมลอนปังร้านเล็กๆ ระหว่างทาง บ่ายนั่งรถไฟฟ้าไปชิบูย่าดูทางม้าลาย scramble แล้วขึ้นดาดฟ้าชมวิวโตเกียวทาวเวอร์ อากาศดีเหมาะเดินทั้งวัน', vi:'Sáng sớm bọn mình đi chùa Senso-ji ở Asakusa, trên đường ghé tiệm bánh nhỏ ăn bánh dưa lưới. Chiều đi tàu điện tới Shibuya ngắm ngã tư chéo và lên sân thượng nhìn tháp Tokyo. Thời tiết đẹp cả ngày, đi bộ rất thích.', es:'Temprano recorrimos el templo Senso-ji en Asakusa y comimos un melon pan en una panadería diminuta del camino. Por la tarde tomamos el metro hasta Shibuya, vimos el cruce peatonal y el Tokyo Tower desde una terraza. Todo el día fue ideal para caminar.', ru:'Рано утром мы прогулялись по Сэнсо-дзи в Асакусе и по дороге купили дынный хлеб в крошечной пекарне. Днем мы поехали на метро до Сибуи, наблюдали за переездом и увидели Токийскую башню с террасы на крыше. Идеальная погода для прогулок в течение всего дня.'} },
    { id:'v354-seed-diary-dad', city:'danang', date:'2026-12-24', type:'diary',
      t:{ko:'여행 일기 · 다낭 미케비치 아침 산책', en:'Travel diary · Morning walk on My Khe Beach, Da Nang', ja:'旅日記・ダナン ミーケビーチの朝散歩', zh:'旅行日记·岘港美溪海滩晨间散步', th:'บันทึกการเดินทาง · เดินเล่นยามเช้าที่หาดหมีเค ดานัง', vi:'Nhật ký du lịch · Tản bộ sáng trên bãi biển Mỹ Khê, Đà Nẵng', es:'Diario de viaje · Paseo matutino por la playa My Khe, Da Nang', ru:'Дневник путешествия · Утренняя прогулка по пляжу Ми Кхе, Дананг'},
      b:{ko:'해 뜨기 직전 미케비치 해변을 산책했어요. 현지 분들이 체조하고 수영하는 모습이 평화로웠어요. 해변 앞 카페에서 베트남 커피를 마시고 돌아왔는데, 오전 8시만 넘어도 햇볕이 뜨거워요.', en:'Just before sunrise we walked along My Khe Beach. Locals doing exercises and swimming looked so peaceful. We had Vietnamese coffee at a café by the beach and headed back — by 8 am the sun is already hot.', ja:'日の出前にミーケビーチを散歩しました。地元の人が体操や水泳をしていて穏やかでした。ビーチ前のカフェでベトナムコーヒーを飲んで戻りましたが、午前8時を過ぎると日差しがもう暑いです。', zh:'日出前的美溪海滩散步很舒服，当地人在做操、游泳，很安静祥和。在海边咖啡馆喝完越南咖啡就回去了——过了早上8点太阳就很晒了。', th:'เดินเล่นหาดหมีเคก่อนพระอาทิตย์ขึ้น คนท้องถิ่นออกกำลังกายและว่ายน้ำกันดูสงบมาก ดื่มกาแฟเวียดนามที่คาเฟ่ริมชายหาดแล้วกลับ เข้า 8 โมงแสงแดดก็ร้อนแล้ว', vi:'Ngay trước khi mặt trời mọc, bọn mình dạo dọc bãi biển Mỹ Khê. Người địa phương tập thể dục và bơi lội trông thật yên bình. Uống cà phê Việt ở quán cạnh biển rồi về — mới qua 8h sáng nắng đã gắt.', es:'Justo antes del amanecer paseamos por la playa My Khe. Ver a la gente local haciendo ejercicio y nadando transmitía mucha calma. Tomamos un café vietnamita en un café frente al mar y volvimos: pasadas las 8 de la mañana el sol ya pega fuerte.', ru:'Перед восходом солнца мы прогулялись по пляжу Микхе. Местные жители, занимающиеся зарядкой и плаванием, выглядели такими умиротворенными. Выпили вьетнамский кофе в пляжном кафе и направились обратно — к 8 утра солнце уже припекает.'} },
    { id:'v354-seed-shorts-bkk', city:'bangkok', date:'2026-12-24', type:'shorts',
      t:{ko:'쇼츠 · 방콕 야시장 15초 먹방', en:'Shorts · 15-second Bangkok night market food tour', ja:'ショート · バンコク ナイトマーケット 15秒食べ歩き', zh:'短视频 · 曼谷夜市 15 秒吃播', th:'คลิปสั้น · กินเที่ยวตลาดกลางคืนกรุงเทพฯ 15 วินาที', vi:'Video ngắn · Ẩm thực chợ đêm Bangkok 15 giây', es:'Shorts · 15 segundos de comida en un mercado nocturno de Bangkok', ru:'Шорты · 15-секундный гастрономический тур по ночному рынку Бангкока'},
      b:{ko:'팟타이 볶는 소리, 🥭 망고 스무디, 🍢 꼬치구이 불꽃까지 담은 방콕 야시장 15초 영상이에요. 소리 켜고 보세요!', en:'A 15-second clip of a Bangkok night market: the sizzle of pad thai, a mango smoothie and skewers over the flame. Turn the sound on!', ja:'バンコクのナイトマーケットの15秒動画です。パッタイを炒める音、マンゴースムージー、串焼きの炎の音まで。音を出して見てください！', zh:'15 秒的曼谷夜市小视频：泰式炒河粉的翻炒声、芒果冰沙、烤串的火光都在里面。记得开声音看！', th:'คลิป 15 วินาทีในตลาดกลางคืนกรุงเทพฯ เสียงผัดไทย มะม่วงปั่น และไฟย่างไม้เสียบ เปิดเสียงดูนะ!', vi:'Clip 15 giây ở chợ đêm Bangkok: tiếng pad thai xào, sinh tố xoài và xiên nướng trên lửa. Nhớ bật âm thanh nhé!', es:'Un clip de 15 segundos en un mercado nocturno de Bangkok: el sonido del pad thai, un batido de mango y brochetas al fuego. ¡Sube el volumen!', ru:'15-секундный ролик ночного рынка Бангкока: шипящий пад тай, смузи из манго и шашлык на огне. Включите звук!'} },
    { id:'v354-seed-shorts-osa', city:'osaka', date:'2026-12-24', type:'shorts',
      t:{ko:'쇼츠 · 오사카 도톤보리 밤거리 15초', en:'Shorts · 15 seconds of Dotonbori night streets in Osaka', ja:'ショート · 大阪 道頓堀の夜の街 15秒', zh:'短视频 · 大阪道顿堀夜景 15 秒', th:'คลิปสั้น · โดทงโบริ โอซาก้ายามค่ำ 15 วินาที', vi:'Video ngắn · Phố đêm Dotonbori Osaka 15 giây', es:'Shorts · 15 segundos de la noche de Dotonbori en Osaka', ru:'Шорты · 15 секунд ночных улиц Дотонбори в Осаке'},
      b:{ko:'도톤보리 강변 네온 불빛과 글리코 간판, 지나가는 사람들 물결을 담은 15초 영상이에요. 밤 산책 기분을 그대로 느껴 보세요!', en:'A 15-second clip of Dotonbori: neon lights along the canal, the Glico sign and streams of people walking by. Feel the night-walk mood!', ja:'道頓堀の川沿いのネオン、グリコ看板、行き交う人々を収めた15秒の動画です。夜散歩の気分をそのまま感じてください！', zh:'15 秒的大阪道顿堀：河边的霓虹灯、格力高招牌和川流不息的人群。感受一下夜游的氛围吧！', th:'คลิป 15 วินาทีของโดทงโบริ ไฟนีออนริมคลอง ป้ายกลิโก้ และผู้คนที่เดินผ่านไปมา สัมผัสบรรยากาศเดินเล่นยามค่ำได้เลย!', vi:'Clip 15 giây ở Dotonbori: đèn neon dọc bờ kênh, biển Glico và dòng người qua lại. Cảm nhận không khí tản bộ ban đêm nhé!', es:'Un clip de 15 segundos en Dotonbori: neones junto al canal, el cartel de Glico y ríos de gente paseando. ¡Siente el ambiente del paseo nocturno!', ru:'15-секундный ролик Дотонбори: неоновые огни вдоль канала, вывеска «Глико» и потоки проходящих мимо людей. Почувствуйте настроение ночной прогулки!'} },
  ];

  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function toast(m){ try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(m); return; } }catch(e0){} try{ if(typeof window.toast === 'function') window.toast(m); }catch(e1){} }
  function t(k, vars){
    var row = V344_T[k] || {};
    var s = L(row) || k;
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function seedNick(){ try{ return window.jb215 && window.jb215.t ? String(window.jb215.t('v276SeedNick')) : '여행꿀벌 안내'; }catch(e){ return '여행꿀벌 안내'; } }
  /* v354 세부(cebu) 등 jb285 도시 표에 없는 도시 이름 (7개 국어) */
  var V354_CITY_EXTRA = {
    cebu:{ko:'세부', en:'Cebu', ja:'セブ', zh:'宿务', th:'เซบู', vi:'Cebu', es:'Cebú', ru:'Себу'}
  };
  function cityName(keyOrRaw, raw){
    var k0 = String(raw || keyOrRaw || '').trim().toLowerCase().replace(/\s+/g, '');
    if(V354_CITY_EXTRA[k0]) return L(V354_CITY_EXTRA[k0]);
    try{
      if(window.jb285 && typeof window.jb285.cityName === 'function'){
        var nm = String(window.jb285.cityName(raw || keyOrRaw) || '').trim();
        if(nm) return nm;
      }
    }catch(e){}
    return String(raw || keyOrRaw || '');
  }
  function cityKeyOf(raw){
    var tx = String(raw == null ? '' : raw).trim();
    if(!tx) return '';
    try{ if(window.jb285 && typeof window.jb285.cityKey === 'function'){ var k = String(window.jb285.cityKey(tx) || '').trim(); if(k) return k; } }catch(e){}
    return tx.toLowerCase().replace(/\s+/g, '');
  }

  /* ---------- CSS ---------- */
  function injectCss(){
    try{
      if(el('v344Css')) return;
      var st = document.createElement('style'); st.id = 'v344Css';
      st.textContent =
        /* ② 🤖 AI 대화 — 오른쪽 아래 탭 전용 (스와이프 X · 오른쪽 가장자리) */
        '#swipeHintLeft{position:fixed !important;left:auto !important;right:0 !important;top:auto !important;bottom:150px !important;' +
          'transform:none !important;width:auto !important;min-width:24px !important;height:auto !important;' +
          'padding:10px 4px 10px 3px !important;box-sizing:border-box !important;' +
          'border:1.5px solid rgba(255,255,255,.55) !important;border-right:0 !important;border-left:0 !important;' +
          'border-left:1.5px solid rgba(255,255,255,.55) !important;border-radius:14px 0 0 14px !important;' +
          'box-shadow:-2px 3px 8px rgba(232,98,42,.28) !important;z-index:90 !important;touch-action:manipulation}' +
        '#swipeHintLeft .sharrow{display:none !important}' +
        '#swipeHintLeft .shcircle{gap:0 !important}' +
        '#swipeHintLeft .shlabel{writing-mode:vertical-rl !important;text-orientation:upright !important}' +
        /* ② 커뮤니티 화면 오른쪽 탭 복구 (번역기 기본: 🎙️ 번역기 / 비서 기본: 🧳 비서) */
        '#v276CommModal #v291CommTrTab{display:flex !important;pointer-events:auto !important}' +
        /* ② 비서 화면 오른쪽 커뮤니티 탭은 번역기 기본 모드에선 잠금(양 끝) */
        'html:not(.jbAsstMode) #v283CommTab{display:none !important;pointer-events:none !important}' +
        /* ① 자유게시판 도시/나라 필터 칩 */
        '#v344BoardChips{display:flex;gap:6px;overflow-x:auto;-webkit-overflow-scrolling:touch;scrollbar-width:none;padding:2px 2px 6px;margin:0}' +
        '#v344BoardChips::-webkit-scrollbar{display:none}' +
        '.v344chip{flex:0 0 auto;min-height:32px;padding:5px 11px;border:1.5px solid var(--line);border-radius:999px;background:var(--card);color:var(--ink);font-family:inherit;font-size:11.5px;font-weight:900;line-height:1.1;white-space:nowrap;cursor:pointer}' +
        '.v344chip.on{border-color:var(--accent);background:var(--accent);color:#fff}' +
        '#v276BoardList[data-v344-cf] article.v276post.v307row:not([data-v344-cm="1"]){display:none !important}' +
        '#v276BoardList article.v344seed .v329Count,#v276BoardList article.v344seed .v329br{display:none !important}' +
        'article.v344seed{border-left:3px solid var(--accent) !important}' +
        '#v307DetailBody article.v344seed{border-left:0 !important}' +
        '#v344BoardEmpty{margin:10px 0;font-size:12.5px;font-weight:800;color:var(--sub);text-align:center;line-height:1.45}' +
        '#v344BoardEmpty[hidden]{display:none !important}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* ---------- ① 자유게시판 — 이름·시드·도시 필터 ---------- */
  var v344Filter = '';   /* '' | 'c:th' | 'k:bangkok' */
  function patchI18n(){
    try{
      var d = window.jb215 && window.jb215.i18n;
      if(d){ for(var k in RENAME){ if(Object.prototype.hasOwnProperty.call(RENAME, k)) d[k] = RENAME[k]; } }
      var j = window.jb276;
      if(j && j.i18n){ for(var k2 in RENAME){ if(Object.prototype.hasOwnProperty.call(RENAME, k2)) j.i18n[k2] = RENAME[k2]; } }
    }catch(e){}
  }
  function paintBoardIcon(){
    try{
      var ico = document.querySelector ? document.querySelector('#v276IcoBoard .v276ico') : null;
      if(ico && ico.getAttribute && ico.getAttribute('data-v372-ico')) return;   /* v372: A안 SVG 아이콘 우선 */
      if(ico && ico.textContent !== BOARD_ICO) ico.textContent = BOARD_ICO;
    }catch(e){}
  }
  function migrateOldSeed(){
    try{
      var KEY = (window.jb276 && window.jb276.LOCAL_KEY) || 'jb276_comm_local_v1';
      var raw = localStorage.getItem(KEY); if(!raw) return;
      var o = JSON.parse(raw); if(!o || !o.board || !o.board.length) return;
      var out = [], changed = false;
      for(var i = 0; i < o.board.length; i++){
        var it = o.board[i];
        if(it && String(it.id) === 'seed-board-1'){ changed = true; continue; }
        out.push(it);
      }
      if(changed){ o.board = out; localStorage.setItem(KEY, JSON.stringify(o)); }
    }catch(e){}
  }
  function seedDateStr(seed){
    return String(seed.date || '');
  }
  function seedHtml(seed){
    var nm = cityName(seed.city);
    return '<article class="v276post v344seed" data-v276-post="' + esc(seed.id) + '" data-v344-seed="1" data-v344-city="' + esc(seed.city) + '"' + (seed.type ? ' data-v354-type="' + esc(seed.type) + '"' : '') + '>'
      + '<div class="v276postTop"><span class="v276postRoom">' + esc(nm) + '</span><span class="v276postAt">' + esc(seedDateStr(seed)) + '</span></div>'
      + '<h4 class="v276postTtl">' + esc(L(seed.t)) + '</h4>'
      + '<p class="v276postBody">' + esc(L(seed.b)) + '</p>'
      + '<div class="v276postMe">' + esc(seedNick()) + '</div>'
      + '</article>';
  }
  function ensureSeeds(){
    var list = el('v276BoardList'); if(!list || !list.querySelector) return;
    var changed = false;
    for(var i = 0; i < SEEDS.length; i++){
      var sd = SEEDS[i];
      var have = null;
      try{ have = list.querySelector('article[data-v276-post="' + sd.id + '"]'); }catch(e0){}
      if(have) continue;
      try{
        var tmp = document.createElement('div');
        tmp.innerHTML = seedHtml(sd);
        var node = tmp.firstChild;
        if(!node) continue;
        var emp = list.querySelector ? list.querySelector('p.v276empty') : null;
        if(emp && emp.parentNode === list) list.removeChild(emp);
        list.appendChild(node);
        changed = true;
      }catch(e1){}
    }
    if(changed) applyBoardFilter();
  }
  function articleCity(art){
    try{
      var direct = art.getAttribute ? art.getAttribute('data-v344-city') : '';
      if(direct) return String(direct);
      var rm = art.querySelector ? art.querySelector('.v276postRoom') : null;
      var tx = rm ? String(rm.textContent || '') : '';
      tx = tx.replace(/^\s*📍\s*/, '').split('·')[0].trim();
      if(!tx){
        var c = art.querySelector ? art.querySelector('.v329City') : null;
        if(c) tx = String(c.textContent || '').replace(/^\s*📍\s*/, '').split('·')[0].trim();
      }
      return tx;
    }catch(e){ return ''; }
  }
  function articleKey(art){
    var raw = articleCity(art);
    if(!raw) return '';
    return cityKeyOf(raw);
  }
  function applyBoardFilter(){
    try{
      var list = el('v276BoardList'); if(!list || !list.querySelectorAll) return;
      var arts = list.querySelectorAll('article.v276post');
      var shown = 0, total = arts.length;
      var type = '', id = '';
      if(v344Filter.indexOf(':') > 0){ type = v344Filter.slice(0, v344Filter.indexOf(':')); id = v344Filter.slice(v344Filter.indexOf(':') + 1); }
      for(var i = 0; i < arts.length; i++){
        var key = articleKey(arts[i]);
        var ctry = CITY_COUNTRY[key] || '';
        var show = true;
        if(type === 'c') show = !!ctry && ctry === id;
        else if(type === 'k') show = !!key && key === id;
        try{ arts[i].setAttribute('data-v344-cm', show ? '1' : '0'); }catch(e0){}
        if(show) shown++;
      }
      if(v344Filter){ try{ list.setAttribute('data-v344-cf', v344Filter); }catch(e1){} }
      else { try{ list.removeAttribute('data-v344-cf'); }catch(e2){} }
      var note = el('v344BoardEmpty');
      if(!note){
        var list2 = list;
        if(list2.parentNode){
          note = document.createElement('p'); note.id = 'v344BoardEmpty'; note.className = 'v344Empty'; note.hidden = true;
          note.textContent = t('emptyCity');
          if(list2.nextSibling) list2.parentNode.insertBefore(note, list2.nextSibling); else list2.parentNode.appendChild(note);
        }
      }
      if(note) note.hidden = !(total > 0 && shown === 0);
      paintChipOn();
    }catch(e){}
  }
  function collectCities(){
    var list = el('v276BoardList'); var map = {}, order = [];
    if(!list || !list.querySelectorAll) return { map:map, order:order };
    var arts = list.querySelectorAll('article.v276post');
    for(var i = 0; i < arts.length; i++){
      var raw = articleCity(arts[i]);
      if(!raw) continue;
      var key = cityKeyOf(raw);
      if(!key) continue;
      if(!map[key]){ map[key] = { key:key, name:cityName(key, raw), count:0, country:CITY_COUNTRY[key] || '' }; order.push(key); }
      map[key].count++;
    }
    return { map:map, order:order };
  }
  function buildChips(){
    var list = el('v276BoardList'); if(!list || !list.parentNode) return null;
    var box = el('v344BoardChips');
    if(!box){
      box = document.createElement('div'); box.id = 'v344BoardChips'; box.className = 'v344chips';
      box.setAttribute('role', 'tablist');
      box.addEventListener('click', function(ev){
        var n = ev && ev.target, d = 0;
        while(n && d < 6){
          try{ if(n.getAttribute){ var f = n.getAttribute('data-v344-f'); if(f != null && f !== ''){ v344Filter = (f === 'all') ? '' : f; applyBoardFilter(); return; } } }catch(e0){}
          n = n.parentNode; d++;
        }
      });
    }
    var tools = el('v312Tools-board');
    if(tools && tools.parentNode === list.parentNode){
      if(tools.nextSibling !== box) list.parentNode.insertBefore(box, tools.nextSibling);
    } else if(box.parentNode !== list.parentNode || box.nextSibling !== list){
      list.parentNode.insertBefore(box, list);
    }
    var cs = collectCities();
    var byCountry = {}, cOrder = [];
    for(var i = 0; i < cs.order.length; i++){
      var c = cs.map[cs.order[i]];
      var cc = c.country || '_';
      if(!byCountry[cc]){ byCountry[cc] = []; cOrder.push(cc); }
      byCountry[cc].push(c);
    }
    cOrder.sort(function(a, b){
      var ia = (a === '_') ? 99 : COUNTRY_ORDER.indexOf(a), ib = (b === '_') ? 99 : COUNTRY_ORDER.indexOf(b);
      if(ia < 0) ia = 98; if(ib < 0) ib = 98;
      return ia - ib;
    });
    var h = '<button type="button" class="v344chip' + (!v344Filter ? ' on' : '') + '" data-v344-f="all" role="tab" aria-selected="' + (!v344Filter ? 'true' : 'false') + '">' + esc(t('all')) + '</button>';
    for(var k = 0; k < cOrder.length; k++){
      var cc2 = cOrder[k];
      if(cc2 !== '_' && COUNTRY[cc2]){
        var f = 'c:' + cc2;
        h += '<button type="button" class="v344chip' + (v344Filter === f ? ' on' : '') + '" data-v344-f="' + f + '" role="tab" aria-selected="' + (v344Filter === f ? 'true' : 'false') + '">' + esc(L(COUNTRY[cc2].name)) + '</button>';   /* v365 (#17): 지역 필터 국기/핀 제거 */
      }
      var cities = byCountry[cc2].slice().sort(function(a, b){ return b.count - a.count; });
      for(var m = 0; m < cities.length; m++){
        var f2 = 'k:' + cities[m].key;
        h += '<button type="button" class="v344chip' + (v344Filter === f2 ? ' on' : '') + '" data-v344-f="' + esc(f2) + '" role="tab" aria-selected="' + (v344Filter === f2 ? 'true' : 'false') + '">' + esc(cities[m].name) + '</button>';
      }
    }
    if(box.getAttribute('data-v344-sig') !== h){ box.innerHTML = h; box.setAttribute('data-v344-sig', h); }
    box.hidden = false;
    return box;
  }
  function paintChipOn(){
    var box = el('v344BoardChips'); if(!box || !box.querySelectorAll) return;
    var chips = box.querySelectorAll('[data-v344-f]');
    for(var i = 0; i < chips.length; i++){
      var f = String(chips[i].getAttribute('data-v344-f') || '');
      var on = (f === 'all') ? !v344Filter : (f === v344Filter);
      try{ if(on) chips[i].classList.add('on'); else chips[i].classList.remove('on'); }catch(e0){}
      try{ chips[i].setAttribute('aria-selected', on ? 'true' : 'false'); }catch(e1){}
    }
  }
  function boardOpen(){ var p = el('v276BoardPanel'); return !!(p && !p.hidden); }
  function purgeOldSeed(){
    try{
      var KEY = (window.jb276 && window.jb276.LOCAL_KEY) || 'jb276_comm_local_v1';
      var raw = localStorage.getItem(KEY);
      if(!raw || raw.indexOf('seed-board-1') < 0) return;
      var o = JSON.parse(raw);
      if(!o || !o.board || !o.board.length) return;
      var out = [], ch = false;
      for(var i = 0; i < o.board.length; i++){
        var it = o.board[i];
        if(it && String(it.id) === 'seed-board-1'){ ch = true; continue; }
        out.push(it);
      }
      if(ch){
        o.board = out; localStorage.setItem(KEY, JSON.stringify(o));
        try{ if(window.jb276 && typeof window.jb276.paintFeed === 'function') window.jb276.paintFeed('board'); }catch(eP){}
      }
    }catch(e){}
  }
  function boardTick(){
    if(!boardOpen()) return;
    purgeOldSeed();
    try{
      var j = window.jb276;
      if(j && j.state && !j.state.cityFilterOff){
        /* 자유게시판은 도시 칩으로 직접 고른다 — 숙소/위치 자동 필터로 목록이 가려지지 않게 전체 공개 */
        j.state.cityFilterOff = true;
        try{ if(typeof j.paintFeed === 'function') j.paintFeed('board'); }catch(e0){}
      }
    }catch(e1){}
    ensureSeeds();
    buildChips();
    applyBoardFilter();
  }

  /* ---------- ② 3화면 일직선 배치 — 탭 ---------- */
  function isAsst(){ try{ return document.documentElement.classList.contains('jbAsstMode'); }catch(e){ return false; } }
  function ensureAiLeftTab(){
    var ai = el('aiModal'); if(!ai) return null;
    var t = el('v344AiLeftTab');
    if(!t){
      t = document.createElement('div'); t.id = 'v344AiLeftTab'; t.className = 'v283commtab left triptab';
      t.setAttribute('role', 'button'); t.setAttribute('tabindex', '0');
      t.innerHTML = '<span class="v283commtabIco" aria-hidden="true">🎙️</span><span class="v283commtabLab" id="v344AiLeftLab">번역기</span>';
      ai.appendChild(t);
      t.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){} try{ if(ev && ev.stopPropagation) ev.stopPropagation(); }catch(e1){} aiLeftAct(); });
      t.addEventListener('keydown', function(ev){ if(ev && (ev.key === 'Enter' || ev.key === ' ')){ try{ ev.preventDefault(); }catch(e2){} aiLeftAct(); } });
    }
    return t;
  }
  function aiLeftAct(){
    if(isAsst()){
      /* v371: 비서 메인 모드의 왼쪽 화면 = 🌏 커뮤니티 또는 💬 BeeChat */
      var leftBee = false;
      try{ leftBee = !!(window.jb371Modes && window.jb371Modes.left() === 'beechat'); }catch(eL0){}
      if(leftBee){
        try{ if(window.jb366Mode && typeof window.jb366Mode.openBeechat === 'function') window.jb366Mode.openBeechat('v346inL'); else if(typeof window.jbOpenMessenger === 'function') window.jbOpenMessenger({}); }catch(eL1){}
      } else {
        /* 비서 기본 모드: 비서(가운데) 왼쪽 = 🌏 커뮤니티 */
        try{ if(window.jb276 && typeof window.jb276.openCommunity === 'function'){ window.jb276.openCommunity('left'); } }catch(e0){}
      }
    } else {
      /* 번역기 기본 모드: 비서(오른쪽 끝) 왼쪽 = 🎙️ 번역기 (돌아가기) */
      try{ if(window.jb175 && typeof window.jb175.toTranslator === 'function'){ window.jb175.toTranslator(); } }catch(e1){}
    }
    try{ if(typeof window.v291SyncEdgeTabs === 'function') window.v291SyncEdgeTabs(); }catch(e2){}
    setTimeout(syncTabs, 60);
    setTimeout(syncTabs, 260);
  }
  function setTxt(node, tx){ try{ if(node && node.textContent !== tx) node.textContent = tx; }catch(e){} }
  function syncTabs(){
    try{
      /* 공용 sync 먼저 — 그 다음에 우리 라벨(비서 기본 모드의 🧳 비서 등)로 덮는다 */
      try{ if(typeof window.v291SyncEdgeTabs === 'function') window.v291SyncEdgeTabs(); }catch(e00){}
      var comm = el('v276CommModal'), ai = el('aiModal');
      var commOn = !!(comm && !comm.hidden), aiOn = !!(ai && !ai.hidden);
      var asst = isAsst();
      /* 비서 화면 왼쪽 탭 */
      var tabL = ensureAiLeftTab();
      if(tabL){
        var show = aiOn && !commOn;
        setTxt(tabL.querySelector('.v283commtabIco'), asst ? '🌏' : '🎙️');
        setTxt(tabL.querySelector('.v283commtabLab'), asst ? t('tabComm') : t('tabTr'));
        var aria = asst ? t('tabArComm') : t('tabArTr');
        try{ if(tabL.getAttribute('aria-label') !== aria){ tabL.setAttribute('aria-label', aria); tabL.title = aria; } }catch(e0){}
        try{ if(tabL.classList){ if(asst) tabL.classList.remove('triptab'); else tabL.classList.add('triptab'); } }catch(e1){}
        if(tabL.hidden !== !show){ tabL.hidden = !show; }
        try{ if(tabL.style){ var dv = show ? '' : 'none'; if(tabL.style.display !== dv) tabL.style.display = dv; } }catch(e2){}
      }
      /* 커뮤니티 화면 오른쪽 탭 — 번역기 기본: 🎙️ 번역기 / 비서 기본: 🧳 비서 */
      var cr = el('v291CommTrTab');
      if(cr){
        setTxt(cr.querySelector('.v283commtabIco'), asst ? '🧳' : '🎙️');
        setTxt(cr.querySelector('.v283commtabLab'), asst ? t('tabTrip') : t('tabTr'));
        var caria = asst ? t('tabArTrip') : t('tabArTr');
        try{ if(cr.getAttribute('aria-label') !== caria){ cr.setAttribute('aria-label', caria); cr.title = caria; } }catch(e3){}
        try{ if(cr.classList){ if(asst) cr.classList.add('triptab'); else cr.classList.remove('triptab'); } }catch(e4){}
      }
      /* v371: 라벨·표시는 jb371Modes 규칙(왼쪽 선택 BeeChat 포함)을 마지막에 적용 */
      try{ if(window.jb371Modes && typeof window.jb371Modes.syncEdges === 'function') window.jb371Modes.syncEdges(); }catch(e371s){}
    }catch(e){}
  }
  function openAssistantTap(){
    try{ if(isAsst()) return; var ai = el('aiModal'); if(ai && !ai.hidden) return;
      if(window.jb175 && typeof window.jb175.openAssistant === 'function') window.jb175.openAssistant();
    }catch(e){}
  }
  function hookTabs(){
    try{
      var sr = el('swipeHintRight');
      if(sr && !sr.__v344tap){ sr.__v344tap = true; sr.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){} openAssistantTap(); }); }
    }catch(e){}
    /* 커뮤니티 오른쪽 탭: 비서 기본 모드에서는 🧳 비서(돌아가기) — 번역기 기본은 기존 wireTab(🎙️ 번역기) 유지 */
    if(typeof document !== 'undefined' && document.addEventListener && !window.__v344tabClick){
      window.__v344tabClick = true;
      document.addEventListener('click', function(ev){
        var n = ev && ev.target, d = 0, on = false;
        while(n && d < 6){ try{ if(n.id === 'v291CommTrTab'){ on = true; break; } }catch(e0){} n = n.parentNode; d++; }
        if(!on || !isAsst()) return;
        try{ if(ev.preventDefault) ev.preventDefault(); }catch(e1){}
        try{ if(ev.stopPropagation) ev.stopPropagation(); }catch(e2){}
        try{ if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e3){}
        try{ if(window.jb276 && typeof window.jb276.commBack === 'function') window.jb276.commBack(); }catch(e4){}
        setTimeout(syncTabs, 80);
      }, true);
      document.addEventListener('touchmove', function(ev){
        var n = ev && ev.target, d = 0, on = false;
        while(n && d < 6){ try{ if(n.id === 'v291CommTrTab'){ on = true; break; } }catch(e0){} n = n.parentNode; d++; }
        if(!on || !isAsst()) return;
        try{ if(ev.stopPropagation) ev.stopPropagation(); }catch(e1){}
        try{ if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e2){}
      }, true);
      /* 🤖 AI 대화 탭 — 누르기(탭) 전용: 이 탭 위에서 시작한 터치는 가로 스와이프로 화면을 넘기지 않는다 */
      var noSwipe = function(ev){
        var n = ev && ev.target, d = 0;
        while(n && d < 6){ try{ if(n.id === 'swipeHintLeft'){ try{ if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e0){} try{ if(ev.stopPropagation) ev.stopPropagation(); }catch(e1){} return; } }catch(e2){} n = n.parentNode; d++; }
      };
      document.addEventListener('touchstart', noSwipe, true);
      document.addEventListener('touchmove', noSwipe, true);
      document.addEventListener('touchend', noSwipe, true);
    }
    /* 지연 생성되는 탭 라벨·시드·목록 변경에만 가볍게 반응한다 */
    try{
      if(typeof MutationObserver === 'function' && !window.__v344tabObs){
        window.__v344tabObs = true;
        var pend = 0, bpend = 0;
        var mo = new MutationObserver(function(){
          if(pend) return;
          pend = setTimeout(function(){ pend = 0; syncTabs(); }, 40);
        });
        var crm = el('v291CommTrTab'); if(crm) try{ mo.observe(crm, { childList:true, subtree:true, characterData:true, attributes:true }); }catch(eO1){}
        var aim = el('aiModal'); if(aim) try{ mo.observe(aim, { attributes:true, attributeFilter:['hidden'] }); }catch(eO2){}
        var cmm = el('v276CommModal'); if(cmm) try{ mo.observe(cmm, { attributes:true, attributeFilter:['hidden'] }); }catch(eO3){}
        var bl = el('v276BoardList');
        var mo2 = new MutationObserver(function(){
          if(bpend) return;
          bpend = setTimeout(function(){ bpend = 0; try{ boardTick(); }catch(eB){} }, 60);
        });
        if(bl) try{ mo2.observe(bl, { childList:true }); }catch(eO4){}
        var bp = el('v276BoardPanel'); if(bp) try{ mo2.observe(bp, { attributes:true, attributeFilter:['hidden', 'class'] }); }catch(eO5){}
      }
    }catch(e){}
  }

  /* ---------- 주기 점검 ---------- */
  function tick(){
    if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v344Tick')) return;
    try{ paintBoardIcon(); }catch(e0){}
    try{ boardTick(); }catch(e1){}
    try{ syncTabs(); }catch(e2){}
  }
  function init(){
    try{ injectCss(); }catch(e0){}
    try{ patchI18n(); }catch(e1){}
    try{ migrateOldSeed(); }catch(e2){}
    try{ if(window.jb276 && typeof window.jb276.paintLabels === 'function') window.jb276.paintLabels(); }catch(e3){}
    try{ paintBoardIcon(); }catch(e4){}
    try{ hookTabs(); }catch(e5){}
    try{ syncTabs(); }catch(e6){}
    try{ boardTick(); }catch(e7){}
    try{ setInterval(tick, 800); }catch(e8){}   /* v390 ⚡ 400ms → 800ms (게시판 아이콘·탭 주기 점검) */
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb344 = {
        version: 344, i18n: V344_T, rename: RENAME, t: t, lang: v344Lang,
        seeds: SEEDS, country: COUNTRY, cityCountry: CITY_COUNTRY,
        getFilter: function(){ return v344Filter; },
        setFilter: function(f){ v344Filter = f || ''; applyBoardFilter(); },
        chips: function(){ return el('v344BoardChips'); },
        applyBoardFilter: applyBoardFilter, ensureSeeds: ensureSeeds, boardTick: boardTick,
        syncTabs: syncTabs, isAsst: isAsst,
        aiLeftAct: aiLeftAct
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 실행(검사) */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eInit){}
})();

/* ==== v346-loader — index.html 스크립트 줄을 늘리지 않고 v346 모듈 4개를 순서대로 불러온다 (async=false 로 순서 보장) ==== */
(function v346Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v346-polish.js', 'v346-diary.js', 'v346-map-data.js', 'v346-map.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v346-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v347-loader — index.html 스크립트 줄을 늘리지 않고 v347 모듈 5개를 순서대로 불러온다 (async=false 로 순서 보장) ==== */
(function v347Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v347-quick-sheet.js', 'v347-flights.js', 'v347-admin.js', 'v347-beechat.js', 'v347-gems.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v347-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();

/* ==== v354-loader — index.html 스크립트 줄을 늘리지 않고 v354 모듈 2개를 순서대로 불러온다 (async=false 로 순서 보장) ====
   · v354-freeboard-fix.js  : 자유게시판 내 글 판별·🗑️ 삭제 버튼(목록 카드·상세 위쪽)·삭제 즉시 반영·기기 ID 백업
   · v354-quick-translate.js : 번역기 본 화면 「⚡ 빠른 번역」 버튼 (7개 국어 · 무료/PRO 공통) */
(function v354Loader(){
  try{
    if(typeof document === 'undefined') return;
    var files = ['v354-freeboard-fix.js', 'v354-quick-translate.js'];
    for(var i = 0; i < files.length; i++){
      var sc = document.createElement('script');
      sc.src = 'modules/' + files[i];
      sc.async = false;
      sc.setAttribute('data-v354-mod', files[i]);
      (document.body || document.documentElement).appendChild(sc);
    }
  }catch(e){}
})();
