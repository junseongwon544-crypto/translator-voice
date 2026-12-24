/* =====================================================================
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
    tabTr:{ko:'번역기', en:'Translator', ja:'翻訳', zh:'翻译', th:'แปลภาษา', vi:'Dịch', es:'Traductor'},
    tabTrip:{ko:'비서', en:'Assistant', ja:'アシスタント', zh:'助手', th:'ผู้ช่วย', vi:'Trợ lý', es:'Asistente'},
    tabComm:{ko:'커뮤니티', en:'Community', ja:'コミュニティ', zh:'社区', th:'ชุมชน', vi:'Cộng đồng', es:'Comunidad'},
    tabArTr:{ko:'눌러서 🎙️ 번역기로', en:'Tap to go to 🎙️ Translator', ja:'タップして 🎙️ 翻訳へ', zh:'点按前往 🎙️ 翻译', th:'แตะเพื่อไปที่ 🎙️ ตัวแปลภาษา', vi:'Nhấn để đến 🎙️ Dịch', es:'Toca para ir al 🎙️ Traductor'},
    tabArTrip:{ko:'눌러서 🧳 여행 비서로', en:'Tap to go to 🧳 Travel assistant', ja:'タップして 🧳 旅行アシスタントへ', zh:'点按前往 🧳 旅行助手', th:'แตะเพื่อไปที่ 🧳 ผู้ช่วยเดินทาง', vi:'Nhấn để đến 🧳 Trợ lý du lịch', es:'Toca para ir al 🧳 Asistente de viaje'},
    tabArComm:{ko:'눌러서 🌏 커뮤니티로', en:'Tap to go to 🌏 Community', ja:'タップして 🌏 コミュニティへ', zh:'点按前往 🌏 社区', th:'แตะเพื่อไปที่ 🌏 ชุมชน', vi:'Nhấn để đến 🌏 Cộng đồng', es:'Toca para ir a 🌏 Comunidad'},
    all:{ko:'전체', en:'All', ja:'すべて', zh:'全部', th:'ทั้งหมด', vi:'Tất cả', es:'Todos'},
    emptyCity:{ko:'이 도시에는 아직 글이 없어요 · 첫 글을 남겨 보세요', en:'No posts in this city yet · Be the first to share', ja:'この都市にはまだ投稿がありません · 最初の投稿をしてみましょう', zh:'这个城市还没有帖子 · 来发第一条吧', th:'เมืองนี้ยังไม่มีโพสต์ · มาเป็นคนแรกกัน', vi:'Thành phố này chưa có bài nào · Hãy là người đầu tiên', es:'Aún no hay publicaciones en esta ciudad · Sé el primero'}
  };
  /* ---- ① 자유게시판 이름 (7개 국어) — index.html 의 V215_I18N 을 덮어쓴다 ---- */
  var RENAME = {
    v276Board:{ko:'🗣️ 자유게시판', en:'🗣️ Free board', ja:'🗣️ 自由掲示板', zh:'🗣️ 自由讨论区', th:'🗣️ กระดานพูดคุยเสรี', vi:'🗣️ Bảng tự do', es:'🗣️ Tablón libre'},
    v276BoardHint:{ko:'여행지 이야기부터 일상까지 자유롭게 나눠요', en:'Share anything, from trip tips to daily life', ja:'旅の話から日常まで自由に共有しましょう', zh:'从旅行故事到日常，都可以自由分享', th:'แชร์ได้อิสระตั้งแต่เรื่องเที่ยวจนถึงชีวิตประจำวัน', vi:'Chia sẻ thoải mái từ chuyện du lịch đến đời thường', es:'Comparte libremente desde viajes hasta el día a día'},
    v276SeedBoardT:{ko:'자유게시판 사용법', en:'How to use the free board', ja:'自由掲示板の使い方', zh:'自由讨论区使用说明', th:'วิธีใช้กระดานพูดคุยเสรี', vi:'Cách dùng bảng tự do', es:'Cómo usar el tablón libre'}
  };
  var BOARD_ICO = '🗣️';

  /* ---- ② 나라 · 도시 표 ---- */
  var COUNTRY = {
    th:{flag:'🇹🇭', name:{ko:'태국', en:'Thailand', ja:'タイ', zh:'泰国', th:'ประเทศไทย', vi:'Thái Lan', es:'Tailandia'}},
    jp:{flag:'🇯🇵', name:{ko:'일본', en:'Japan', ja:'日本', zh:'日本', th:'ญี่ปุ่น', vi:'Nhật Bản', es:'Japón'}},
    kr:{flag:'🇰🇷', name:{ko:'한국', en:'South Korea', ja:'韓国', zh:'韩国', th:'เกาหลีใต้', vi:'Hàn Quốc', es:'Corea del Sur'}},
    tw:{flag:'🇹🇼', name:{ko:'대만', en:'Taiwan', ja:'台湾', zh:'台湾', th:'ไต้หวัน', vi:'Đài Loan', es:'Taiwán'}},
    sg:{flag:'🇸🇬', name:{ko:'싱가포르', en:'Singapore', ja:'シンガポール', zh:'新加坡', th:'สิงคโปร์', vi:'Singapore', es:'Singapur'}},
    vn:{flag:'🇻🇳', name:{ko:'베트남', en:'Vietnam', ja:'ベトナム', zh:'越南', th:'เวียดนาม', vi:'Việt Nam', es:'Vietnam'}},
    my:{flag:'🇲🇾', name:{ko:'말레이시아', en:'Malaysia', ja:'マレーシア', zh:'马来西亚', th:'มาเลเซีย', vi:'Malaysia', es:'Malasia'}},
    ph:{flag:'🇵🇭', name:{ko:'필리핀', en:'Philippines', ja:'フィリピン', zh:'菲律宾', th:'ฟิลิปปินส์', vi:'Philippines', es:'Filipinas'}},
    id:{flag:'🇮🇩', name:{ko:'인도네시아', en:'Indonesia', ja:'インドネシア', zh:'印度尼西亚', th:'อินโดนีเซีย', vi:'Indonesia', es:'Indonesia'}},
    fr:{flag:'🇫🇷', name:{ko:'프랑스', en:'France', ja:'フランス', zh:'法国', th:'ฝรั่งเศส', vi:'Pháp', es:'Francia'}},
    gb:{flag:'🇬🇧', name:{ko:'영국', en:'United Kingdom', ja:'イギリス', zh:'英国', th:'สหราชอาณาจักร', vi:'Anh', es:'Reino Unido'}},
    us:{flag:'🇺🇸', name:{ko:'미국', en:'United States', ja:'アメリカ', zh:'美国', th:'สหรัฐอเมริกา', vi:'Hoa Kỳ', es:'Estados Unidos'}},
    gu:{flag:'🇬🇺', name:{ko:'괌', en:'Guam', ja:'グアム', zh:'关岛', th:'กวม', vi:'Guam', es:'Guam'}},
    hk:{flag:'🇭🇰', name:{ko:'홍콩', en:'Hong Kong', ja:'香港', zh:'香港', th:'ฮ่องกง', vi:'Hồng Kông', es:'Hong Kong'}},
    mo:{flag:'🇲🇴', name:{ko:'마카오', en:'Macau', ja:'マカオ', zh:'澳门', th:'มาเก๊า', vi:'Ma Cao', es:'Macao'}}
  };
  var COUNTRY_ORDER = ['th', 'jp', 'kr', 'tw', 'sg', 'vn', 'my', 'ph', 'id', 'fr', 'gb', 'us', 'gu', 'hk', 'mo'];
  var CITY_COUNTRY = {
    bangkok:'th', chiangmai:'th', phuket:'th', pattaya:'th',
    tokyo:'jp', osaka:'jp', fukuoka:'jp', sapporo:'jp', okinawa:'jp',
    seoul:'kr', busan:'kr', taipei:'tw', singapore:'sg',
    hanoi:'vn', danang:'vn', hochiminh:'vn', kualalumpur:'my', manila:'ph', bali:'id',
    paris:'fr', london:'gb', newyork:'us', guam:'gu', hongkong:'hk', macau:'mo'
  };

  /* ---- ③ 도시별 초기 시드 글 6개 (읽기 전용 안내 글 · 상세 보기 가능) ---- */
  var SEEDS = [
    { id:'v344-seed-bkk', city:'bangkok', date:'2026-12-20',
      t:{ko:'방콕에서의 팁, 자유롭게 나눠 주세요', en:'Share your Bangkok tips freely', ja:'バンコクの情報を自由にシェアしてください', zh:'欢迎自由分享曼谷的实用信息', th:'แชร์เคล็ดลับกรุงเทพฯ ได้อย่างอิสระ', vi:'Hãy chia sẻ thoải mái mẹo ở Bangkok', es:'Comparte libremente tus consejos de Bangkok'},
      b:{ko:'교통, 날씨, 맛집, 스캠 제보까지 무엇이든 좋아요. 글을 누르면 자세히 볼 수 있어요.', en:'Transport, weather, food, scam alerts — anything goes. Tap a post to read the full text.', ja:'交通・天気・グルメ・詐欺情報まで何でもOK。投稿をタップすると詳しく見られます。', zh:'交通、天气、美食、骗局提醒，什么都可以。点按帖子即可查看详细内容。', th:'จะเรื่องเดินทาง อากาศ อาหาร หรือเตือนภัยสแกมก็ได้ทั้งหมด แตะโพสต์เพื่อดูรายละเอียด', vi:'Đi lại, thời tiết, quán ăn hay cảnh báo lừa đảo đều được. Nhấn vào bài để xem chi tiết.', es:'Transporte, clima, comida o alertas de estafas: todo vale. Toca una publicación para ver el detalle.'} },
    { id:'v344-seed-pty', city:'pattaya', date:'2026-12-20',
      t:{ko:'파타야 해변 도로는 저녁에 붐벼요', en:'Pattaya beach road gets busy in the evening', ja:'パタヤのビーチロードは夜になると混みます', zh:'芭提雅海滨路晚上会变得很拥挤', th:'ถนนเลียบหาดพัทยาตอนเย็นจะคับคั่ง', vi:'Đường ven biển Pattaya đông vào buổi tối', es:'La avenida de la playa de Pattaya se llena por la noche'},
      b:{ko:'쏭테우(픽업트럭 택시)는 내릴 때 요금을 내면 편해요. 야시장은 18시 이후에 문을 열어요.', en:'Songthaews (pickup taxis) are easy: pay when you get off. Night markets open after 6 pm.', ja:'ソンテウ（ピックアップタクシー）は降りる時に支払うと便利です。ナイトマーケットは18時以降に開きます。', zh:'双条车（皮卡出租车）下车时付款更方便。夜市一般在18点后营业。', th:'รถสองแถวจ่ายตอนลงรถสะดวกกว่า ตลาดกลางคืนเปิดหลัง 18:00 น.', vi:'Xe songthaew trả tiền khi xuống xe cho tiện. Chợ đêm mở sau 18 giờ.', es:'Los songthaew (taxi-pickup) se pagan al bajar. Los mercados nocturnos abren después de las 18:00.'} },
    { id:'v344-seed-tyo', city:'tokyo', date:'2026-12-21',
      t:{ko:'도쿄 지하철 환승·출구 간단 팁', en:'Quick Tokyo subway transfer tips', ja:'東京メトロの乗り換え・出口の簡単なコツ', zh:'东京地铁换乘和出口的小技巧', th:'เคล็ดลับต่อรถและทางออกของรถไฟใต้ดินโตเกียว', vi:'Mẹo chuyển tuyến và cửa ra ga tàu điện Tokyo', es:'Consejos para transbordos y salidas del metro de Tokio'},
      b:{ko:'출구 번호와 역 번호를 함께 보면 길을 잃기 어려워요. IC 카드 하나면 지하철·버스·편의점 결제가 다 돼요.', en:'Check the station code together with the exit number to avoid getting lost. One IC card covers subway, bus and convenience stores.', ja:'出口番号と駅番号を一緒に確認すると迷いにくいです。ICカード1枚で地下鉄・バス・コンビニの支払いができます。', zh:'同时看清出口号和车站编号就不容易迷路。一张IC卡就能乘地铁、坐公交，还能在便利店付款。', th:'ดูเลขทางออกคู่กับรหัสสถานีจะหลงยากขึ้น บัตร IC ใบเดียวจ่ายได้ทั้งรถไฟฟ้า รถเมล์ และร้านสะดวกซื้อ', vi:'Xem số cửa ra cùng mã ga để khỏi lạc. Một thẻ IC trả được tàu điện, xe buýt và cửa hàng tiện lợi.', es:'Mira el número de salida junto al código de la estación para no perderte. Una tarjeta IC sirve para metro, autobús y tiendas.'} },
    { id:'v344-seed-dad', city:'danang', date:'2026-12-21',
      t:{ko:'다낭 공항·환전·택시 짧은 팁', en:'Short tips for Da Nang airport, money and taxis', ja:'ダナン空港・両替・タクシーのちょっとしたコツ', zh:'岘港机场、换钱和打车的小提示', th:'เคล็ดลับสั้น ๆ สนามบินดานัง แลกเงิน และแท็กซี่', vi:'Mẹo ngắn cho sân bay, đổi tiền và taxi ở Đà Nẵng', es:'Consejos breves para aeropuerto, cambio y taxi en Da Nang'},
      b:{ko:'공항에서는 그랩을 부르거나 미터기 택시를 타세요. 시내 사설 환전소가 공항보다 환율이 좋은 편이에요.', en:'At the airport, call a Grab or take a metered taxi. Private exchange shops in town usually offer better rates than the airport.', ja:'空港ではGrabを呼ぶかメータータクシーに乗りましょう。市内の両替所の方が空港よりレートが良いことが多いです。', zh:'在机场可以叫Grab或坐打表出租车。市区的换钱店汇率通常比机场好。', th:'ที่สนามบินเรียกรถ Grab หรือนั่งแท็กซี่มิเตอร์ ร้านแลกเงินในเมืองมักได้เรตดีกว่าสนามบิน', vi:'Ở sân bay hãy gọi Grab hoặc đi taxi bấm đồng hồ. Tiệm đổi tiền trong phố thường có tỷ giá tốt hơn sân bay.', es:'En el aeropuerto, pide un Grab o toma un taxi con taxímetro. Las casas de cambio de la ciudad suelen dar mejor tasa que el aeropuerto.'} },
    { id:'v344-seed-tpe', city:'taipei', date:'2026-12-22',
      t:{ko:'타이베이 이지카드·지하철 미세 팁', en:'Taipei EasyCard and MRT micro tips', ja:'台北の悠遊カード・MRTミニ情報', zh:'台北悠游卡和捷运的小贴士', th:'เกร็ดเล็ก ๆ บัตร EasyCard และรถไฟฟ้าไทเป', vi:'Mẹo nhỏ thẻ EasyCard và tàu điện ngầm Đài Bắc', es:'Pequeños consejos sobre la EasyCard y el metro de Taipéi'},
      b:{ko:'지하철 안에서는 음식·음료 반입이 제한돼요. 이지카드 하나면 지하철·버스·편의점까지 다 돼요.', en:'Eating and drinking are restricted on the MRT. An EasyCard works for the MRT, buses and convenience stores.', ja:'MRTの車内では飲食が制限されています。悠遊カード1枚でMRT・バス・コンビニが使えます。', zh:'捷运车厢内限制饮食。一张悠游卡就能坐捷运、公交，还能在便利店消费。', th:'ในรถไฟฟ้าห้ามนำอาหารและเครื่องดื่มเข้า บัตร EasyCard ใช้ได้ทั้งรถไฟฟ้า รถเมล์ และร้านสะดวกซื้อ', vi:'Trên tàu điện ngầm có hạn chế ăn uống. Thẻ EasyCard dùng được cho tàu điện, xe buýt và cửa hàng tiện lợi.', es:'En el metro hay restricciones para comer y beber. La EasyCard sirve para metro, autobuses y tiendas.'} },
    { id:'v344-seed-sin', city:'singapore', date:'2026-12-22',
      t:{ko:'싱가포르에서 조심할 점 몇 가지', en:'A few things to watch out for in Singapore', ja:'シンガポールで気をつけたいこと', zh:'在新加坡需要注意的几点', th:'ข้อควรระวัง 몇 가지ในสิงคโปร์', vi:'Vài điều cần lưu ý ở Singapore', es:'Algunas cosas a tener en cuenta en Singapur'},
      b:{ko:'무단 투기·지하철 내 음식·흡연 구역 밖 흡연은 과태료가 붙어요. 대중교통은 탭하면 되는 카드가 편해요.', en:'Littering, eating on the MRT and smoking outside marked areas bring fines. A contactless card makes public transport easy.', ja:'ポイ捨て・MRT車内での飲食・喫煙所以外での喫煙は罰金の対象です。公共交通はタッチ決済カードが便利です。', zh:'乱扔垃圾、在捷运上饮食、在吸烟区外吸烟都会被罚款。公共交通用感应卡更方便。', th:'ทิ้งขยะ กินอาหารบนรถไฟฟ้า หรือสูบบุหรี่นอกที่กำหนดจะมีค่าปรับ ใช้บัตรแตะจ่ายสำหรับขนส่งสาธารณะสะดวกกว่า', vi:'Xả rác, ăn uống trên tàu điện hay hút thuốc ngoài khu vực quy định đều bị phạt. Thẻ chạm để đi phương tiện công cộng rất tiện.', es:'Tirar basura, comer en el metro o fumar fuera de las zonas permitidas conlleva multas. Una tarjeta sin contacto facilita el transporte público.'} }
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
  function cityName(keyOrRaw, raw){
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
    return '<article class="v276post v344seed" data-v276-post="' + esc(seed.id) + '" data-v344-seed="1" data-v344-city="' + esc(seed.city) + '">'
      + '<div class="v276postTop"><span class="v276postRoom">📍 ' + esc(nm) + '</span><span class="v276postAt">' + esc(seedDateStr(seed)) + '</span></div>'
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
        h += '<button type="button" class="v344chip' + (v344Filter === f ? ' on' : '') + '" data-v344-f="' + f + '" role="tab" aria-selected="' + (v344Filter === f ? 'true' : 'false') + '">' + COUNTRY[cc2].flag + ' ' + esc(L(COUNTRY[cc2].name)) + '</button>';
      }
      var cities = byCountry[cc2].slice().sort(function(a, b){ return b.count - a.count; });
      for(var m = 0; m < cities.length; m++){
        var f2 = 'k:' + cities[m].key;
        h += '<button type="button" class="v344chip' + (v344Filter === f2 ? ' on' : '') + '" data-v344-f="' + esc(f2) + '" role="tab" aria-selected="' + (v344Filter === f2 ? 'true' : 'false') + '">📍 ' + esc(cities[m].name) + '</button>';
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
      /* 비서 기본 모드: 비서(가운데) 왼쪽 = 🌏 커뮤니티 */
      try{ if(window.jb276 && typeof window.jb276.openCommunity === 'function'){ window.jb276.openCommunity('left'); } }catch(e0){}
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
    try{ setInterval(tick, 400); }catch(e8){}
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
