/* =====================================================================
   v353 🧹 UX 대청소 + v350 실기기 제보 안전 수정 (index.html 무증가 모듈)
   · index.html 여유가 4B 뿐이라 새 로직·스타일은 전부 이 모듈에 담는다 (v347-gems 로더가 불러온다).
     ① ⚙️ 설정(#setModal) 접이식 아코디언
        · 자주 쓰는 항목(화면 모드 · 언어 · 번역 글씨 크기 · 읽기속도 · 계정/요금제 · 버전)은 위에 그대로.
        · AI 연결·플로팅 아이콘 / 환율·통화·시작 화면 / 더보기(공지·설명서·오프라인팩) / 배터리·절전 제외 /
          진단·오류 로그(테스트 패널·오류 보내기 포함)는 <details> 로 접어 둔다 (기본 접힘).
        · 기존 노드는 옮기기만 하고 ID·이벤트 리스너는 그대로 유지한다 (삭제 0).
     ② 🧳 비서 홈 아이콘 3×3 고정 그리드
        · grid-template-columns:repeat(3,...) + 좌우 18px 안전 여백 → 360·412 폭 모두 엣지 탭과 겹침 0.
     ③ 🪭 퀵앱 바텀시트 맨 위 「최근 사용」 1줄 (localStorage jb353_recent_quick · 최대 4개 · 없으면 인기 4개)
     ④ 🎉 지역별 대형 행사·축제·명절 1줄 알림 (13개국 정적 데이터 · 0원 · 관심 지역 등록 없음)
        · 3단 자동 선정: ① 등록한 항공권/숙소/기본 위치 나라 ② 현재 위치·최근 번역 상대 언어 ③ 가장 가까운 대표 행사
        · 2단계 타이밍: (a) 60~90일 전 사전 예보(항공권 알아볼 타이밍) (b) 7일 전~당일 임박(휴무·혼잡·금주일 주의)
        · 앱 열 때 얇은 1줄 카드 1개 · 탭 → 상세 모달 · 닫기 → 그 행사 종료일까지 미노출 (localStorage jb353_event_hide)
     ⑤ v350 실기기 제보 안전 수정
        (a) 핸즈프리 10초 무음 대기 — 화면이 꺼지면 WebView JS 타이머가 얼어 v318.tick() 이 안 돈다.
            Kotlin 1.5초 펄스(window.jb243EarPulse)가 올 때마다 v318.tick() 도 함께 돌려 대기 시계를 살린다.
        (c) 자동 번역 직후 국기·글자 엇갈림 — v341 syncFlags 가 sl/tl 대신 화면에 보이는 라벨 글씨에서 국기를 읽는다.
        (d) 핸즈프리 문장 중복 누적 — v221EarCommit 래퍼: 연속 중복 구절을 접고 1.5초 내 같은 문장 재커밋 차단.
        (b) 핸즈프리 대기 중 비프음·안내음 반복 — 코드상 단일 원인이 명확치 않아 실기기 확인 항목으로 보고서에 정리.
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
  var LANGS = ['ko','en','ja','zh','th','vi','es'];
  function lang(){
    var l = 'ko';
    try{ l = String((typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function L(row){ return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function qs(s, r){ try{ return (r || document).querySelector(s); }catch(e){ return null; } }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function nowMs(){ try{ if(typeof window.__jb353Now === 'number' && window.__jb353Now > 0) return window.__jb353Now; }catch(e){} return Date.now(); }
  function lsGet(k){ try{ return (typeof localStorage !== 'undefined') ? localStorage.getItem(k) : null; }catch(e){ return null; } }
  function lsSet(k, v){ try{ if(typeof localStorage !== 'undefined') localStorage.setItem(k, v); }catch(e){} }

  var T = {
    /* ① 설정 아코디언 */
    accAi:{ko:'🔑 AI 연결 · 플로팅 대기 아이콘', en:'🔑 AI connection · floating icon', ja:'🔑 AI 接続・フローティングアイコン', zh:'🔑 AI 连接 · 悬浮图标', th:'🔑 เชื่อม AI · ไอคอนลอย', vi:'🔑 Kết nối AI · biểu tượng nổi', es:'🔑 Conexión AI · icono flotante', ru:'🔑 AI-подключение · плавающий значок'},
    accTravel:{ko:'💱 환율·통화 · 🔄 시작 화면', en:'💱 Currency · 🔄 Start screen', ja:'💱 為替・通貨 · 🔄 起動画面', zh:'💱 汇率·货币 · 🔄 启动画面', th:'💱 อัตราแลกเปลี่ยน · 🔄 หน้าแรก', vi:'💱 Tỷ giá · 🔄 Màn hình mở đầu', es:'💱 Moneda · 🔄 Pantalla inicial', ru:'💱 Валюта · 🔄 Стартовый экран'},
    accMore:{ko:'🗂 더보기 — 공지·설명서·오프라인팩', en:'🗂 More — notices, guide, offline pack', ja:'🗂 その他 — お知らせ・使い方・オフライン', zh:'🗂 更多 — 公告·说明·离线包', th:'🗂 เพิ่มเติม — ประกาศ·คู่มือ·ออฟไลน์', vi:'🗂 Thêm — thông báo, hướng dẫn, gói ngoại tuyến', es:'🗂 Más — avisos, guía, paquete sin conexión', ru:'🗂 Еще — уведомления, руководство, офлайн-пакет.'},
    accBatt:{ko:'🔋 배터리 · 절전 제외', en:'🔋 Battery · ignore optimization', ja:'🔋 バッテリー・省電力除外', zh:'🔋 电池 · 忽略省电', th:'🔋 แบตเตอรี่ · ยกเว้นประหยัดพลังงาน', vi:'🔋 Pin · miễn tiết kiệm pin', es:'🔋 Batería · excluir ahorro', ru:'🔋 Батарея · игнорировать оптимизацию'},
    accDiag:{ko:'🛠 진단 · 오류 로그', en:'🛠 Diagnostics · error log', ja:'🛠 診断・エラーログ', zh:'🛠 诊断 · 错误日志', th:'🛠 ตรวจสอบ · บันทึกข้อผิดพลาด', vi:'🛠 Chẩn đoán · nhật ký lỗi', es:'🛠 Diagnóstico · registro de errores', ru:'🛠 Диагностика · журнал ошибок'},
    planBtn:{ko:'🐝 PRO · 요금제 보기', en:'🐝 PRO · See plans', ja:'🐝 PRO · 料金プランを見る', zh:'🐝 PRO · 查看方案', th:'🐝 PRO · ดูแพ็กเกจ', vi:'🐝 PRO · Xem gói', es:'🐝 PRO · Ver planes', ru:'🐝 ПРО · Посмотреть планы'},
    /* ③ 최근 사용 */
    recent:{ko:'최근 사용', en:'Recent', ja:'最近使った', zh:'最近使用', th:'ใช้ล่าสุด', vi:'Dùng gần đây', es:'Recientes', ru:'Недавний'},
    /* ④ 행사 알림 */
    barFc:{ko:'{name} · D-{d} · 항공권 알아볼 타이밍', en:'{name} · D-{d} · time to look at flights', ja:'{name} · D-{d} · 航空券を見る時期', zh:'{name} · D-{d} · 该看机票了', th:'{name} · D-{d} · ถึงเวลาดูตั๋วเครื่องบิน', vi:'{name} · D-{d} · đã đến lúc xem vé máy bay', es:'{name} · D-{d} · hora de mirar vuelos', ru:'{name} · Д-{d} · пора посмотреть рейсы'},
    barSoon:{ko:'{name} · D-{d} · 미리 확인하세요', en:'{name} · D-{d} · check before you go', ja:'{name} · D-{d} · 事前に確認を', zh:'{name} · D-{d} · 请提前确认', th:'{name} · D-{d} · ตรวจสอบล่วงหน้า', vi:'{name} · D-{d} · kiểm tra trước nhé', es:'{name} · D-{d} · revísalo antes', ru:'{name} · D-{d} · проверьте, прежде чем идти'},
    barNow:{ko:'{name} · 오늘 시작 — 미리 확인하세요', en:'{name} · starts today — check before you go', ja:'{name} · 今日から — 事前に確認を', zh:'{name} · 今天开始 — 请提前确认', th:'{name} · เริ่มวันนี้ — ตรวจสอบล่วงหน้า', vi:'{name} · bắt đầu hôm nay — kiểm tra trước nhé', es:'{name} · empieza hoy — revísalo antes', ru:'{name} · начинается сегодня — проверьте, прежде чем идти'},
    barIng:{ko:'{name} · 진행 중 — 미리 확인하세요', en:'{name} · in progress — check before you go', ja:'{name} · 開催中 — 事前に確認を', zh:'{name} · 进行中 — 请提前确认', th:'{name} · กำลังจัด — ตรวจสอบล่วงหน้า', vi:'{name} · đang diễn ra — kiểm tra trước nhé', es:'{name} · en curso — revísalo antes', ru:'{name} · в процессе — проверьте, прежде чем идти'},
    fcTag:{ko:'미리 알림', en:'Early heads-up', ja:'事前のお知らせ', zh:'提前提醒', th:'แจ้งล่วงหน้า', vi:'Báo trước', es:'Aviso previo', ru:'Ранний хедз-ап'},
    imTag:{ko:'임박 알림', en:'Coming soon', ja:'まもなく', zh:'即将开始', th:'ใกล้แล้ว', vi:'Sắp tới', es:'Próximamente', ru:'Вскоре'},
    fcTip:{ko:'지금이 항공권 알아볼 타이밍이에요 — {name} 기간은 항공권·숙소가 빨리 오릅니다.', en:'Now is a good time to check flights — tickets and hotels for {name} sell fast.', ja:'今が航空券を見る時期です — {name} の期間は航空券・宿が早く埋まります。', zh:'现在该看机票了 — {name} 期间机票和酒店很快售罄。', th:'ตอนนี้เหมาะที่จะดูตั๋วเครื่องบิน — ช่วง {name} ตั๋วและที่พักเต็มเร็ว', vi:'Đây là lúc xem vé máy bay — vé và khách sạn dịp {name} hết nhanh.', es:'Ahora es buen momento para mirar vuelos — los billetes y hoteles de {name} se agotan rápido.', ru:'Сейчас самое время проверить авиабилеты — билеты и отели по цене {name} распродаются быстро.'},
    airfareBtn:{ko:'✈️ 항공권 특가 보기', en:'✈️ See flight deals', ja:'✈️ 航空券セールを見る', zh:'✈️ 查看特价机票', th:'✈️ ดูตั๋วเครื่องบินราคาพิเศษ', vi:'✈️ Xem vé máy bay giá tốt', es:'✈️ Ver ofertas de vuelos', ru:'✈️ Посмотрите предложения авиабилетов'},
    evtClose:{ko:'닫기', en:'Close', ja:'閉じる', zh:'关闭', th:'ปิด', vi:'Đóng', es:'Cerrar', ru:'Закрывать'},
    evtHide:{ko:'이 행사 알림 다시 보지 않기', en:'Hide this event until it ends', ja:'この行事の通知を終了まで表示しない', zh:'在该活动结束前不再提醒', th:'ไม่ต้องแจ้งกิจกรรมนี้จนจบงาน', vi:'Ẩn sự kiện này đến khi kết thúc', es:'No mostrar este evento hasta que termine', ru:'Скрыть это событие, пока оно не закончится'},
    evtHideDone:{ko:'이 행사는 끝날 때까지 다시 알려 드리지 않을게요', en:'We will not show this event again until it ends', ja:'この行事は終了まで表示しません', zh:'该活动结束前不再提醒', th:'จะไม่แจ้งกิจกรรมนี้จนจบงาน', vi:'Sẽ không hiện sự kiện này đến khi kết thúc', es:'No mostraremos este evento hasta que termine', ru:'Мы больше не будем показывать это мероприятие, пока оно не закончится.'},
    /* ④ 행사 상세 문구 (공용) */
    d_lunarNY:{ko:'연휴 동안 상점·식당이 문을 닫고 도로·기차·항공이 매우 붐벼요. 현금과 교통편을 미리 준비하세요.', en:'Shops and restaurants close for the holiday and roads, trains and flights get very busy. Prepare cash and transport in advance.', ja:'連休中は店やレストランが休み、道路・鉄道・航空便が大変混みます。現金と交通手段を事前に準備しましょう。', zh:'假期期间商店和餐厅歇业，道路、火车和航班非常拥挤。请提前准备现金和交通。', th:'ช่วงวันหยุดร้านค้าและร้านอาหารปิด และถนน รถไฟ เที่ยวบินแน่นมาก เตรียมเงินสดและการเดินทางไว้ล่วงหน้า', vi:'Dịp lễ các cửa hàng, quán ăn đóng cửa và đường sá, tàu xe, chuyến bay rất đông. Hãy chuẩn bị tiền mặt và phương tiện trước.', es:'Durante el feriado cierran tiendas y restaurantes y las carreteras, trenes y vuelos se llenan. Prepara efectivo y transporte con antelación.', ru:'Магазины и рестораны закрываются на время праздника, а дороги, поезда и самолеты становятся очень загруженными. Заранее подготовьте деньги и транспорт.'},
    d_lunarMA:{ko:'연휴 동안 도로가 정체되고 일부 상점이 문을 닫아요. 가족 모임으로 식당이 붐비니 예약을 권해요.', en:'Roads are congested and some shops close during the holiday. Restaurants are busy with family gatherings, so book ahead.', ja:'連休中は道路が渋滞し、一部の店が休みます。家族の集まりでレストランが混むので予約がおすすめです。', zh:'假期期间道路拥堵，部分商店休息。家庭聚会会让餐厅很忙，建议提前预订。', th:'ช่วงวันหยุดถนนติดขัดและร้านค้าบางส่วนปิด ร้านอาหารแน่นเพราะครอบครัวมารวมตัว ควรจองล่วงหน้า', vi:'Dịp lễ đường sá tắc nghẽn và một số cửa hàng đóng. Quán ăn đông do gia đình sum họp, nên đặt trước.', es:'En el feriado hay atascos y algunas tiendas cierran. Los restaurantes se llenan por reuniones familiares; conviene reservar.', ru:'Дороги перегружены, а некоторые магазины закрываются во время праздников. В ресторанах много семейных встреч, поэтому бронируйте заранее.'},
    d_xmas:{ko:'크리스마스 연휴 — 대부분의 상점·관공서가 문을 닫고 교통이 붐벼요. 식당과 교통을 미리 예약하세요.', en:'Christmas holidays — most shops and offices close and transport is busy. Book restaurants and transport in advance.', ja:'クリスマス連休 — ほとんどの店や役所が休み、交通が混みます。レストランと交通を早めに予約しましょう。', zh:'圣诞假期 — 大多数商店和机关歇业，交通拥挤。请提前预订餐厅和交通。', th:'คริสต์มาส — ร้านค้าและหน่วยงานส่วนใหญ่ปิด การเดินทางแน่น ควรจองร้านอาหารและตั๋วไว้ล่วงหน้า', vi:'Dịp Giáng sinh — hầu hết cửa hàng, cơ quan đóng cửa và giao thông đông. Hãy đặt nhà hàng và phương tiện trước.', es:'Navidad — cierran casi todas las tiendas y oficinas y el transporte va lleno. Reserva restaurantes y transporte con antelación.', ru:'Рождественские каникулы — большинство магазинов и офисов закрыты, транспорт перегружен. Бронируйте рестораны и транспорт заранее.'},
    d_ny:{ko:'연말연시 — 상점 휴무(1/1 전후)와 사원·도로 혼잡이 이어져요. 교통 시간표를 미리 확인하세요.', en:'Year-end and New Year — shops close around Jan 1 and shrines and roads are crowded. Check transport timetables in advance.', ja:'年末年始 — 店の休み（1/1前後）と神社・道路の混雑が続きます。交通の時刻表を早めに確認しましょう。', zh:'年末年初 — 1月1日前后商店歇业，神社和道路拥挤。请提前查看交通时刻表。', th:'ช่วงสิ้นปี-ปีใหม่ — ร้านค้าปิดช่วง 1/1 และศาลเจ้า ถนนแน่น ตรวจสอบตารางเดินทางล่วงหน้า', vi:'Cuối năm - năm mới — cửa hàng nghỉ quanh ngày 1/1, đền chùa và đường sá đông. Hãy xem lịch trình giao thông trước.', es:'Fin de año — cierran tiendas alrededor del 1/1 y hay mucha gente en santuarios y carreteras. Consulta horarios con antelación.', ru:'Конец года и Новый год — магазины закрываются примерно 1 января, а святыни и дороги переполнены. Расписание транспорта уточняйте заранее.'},
    d_songkran:{ko:'물 축제 기간 — 도로·교통이 크게 붐비고 일부 상점이 문을 닫아요. 휴대폰·소지품 방수에 신경 쓰세요.', en:'Water festival — roads and transport are very busy and some shops close. Keep your phone and belongings dry.', ja:'水かけ祭りの期間 — 道路・交通が大変混み、一部の店が休みます。スマホと持ち物の防水に気をつけましょう。', zh:'泼水节期间 — 道路和交通非常拥挤，部分商店歇业。请注意手机和随身物品防水。', th:'ช่วงสงกรานต์ — ถนนและการเดินทางแน่นมาก ร้านค้าบางส่วนปิด ระวังมือถือและสัมภาระเปียกน้ำ', vi:'Lễ hội nước — đường sá và giao thông rất đông, một số cửa hàng đóng. Hãy giữ khô điện thoại và đồ dùng.', es:'Fiesta del agua — carreteras y transporte muy llenos y algunas tiendas cierran. Mantén secos el móvil y tus cosas.', ru:'Водный фестиваль — дороги и транспорт очень загружены, некоторые магазины закрываются. Держите телефон и вещи сухими.'},
    d_alcohol:{ko:'불교 기념일(금주일) — 편의점·식당에서 술을 팔지 않고 사원 주변이 혼잡해요. 주류 구매는 다음 날로 미루세요.', en:'Buddhist holy day (alcohol-free day) — no alcohol sales at shops and restaurants, and temples are crowded. Buy drinks another day.', ja:'仏教の記念日（禁酒日）— コンビニや食堂で酒を売らず、寺の周りが混みます。酒は別の日に買いましょう。', zh:'佛教纪念日（禁酒日）— 便利店和餐厅不卖酒，寺庙周边拥挤。酒类请改天再买。', th:'วันสำคัญทางพุทธศาสนา (งดขายเหล้า) — ร้านสะดวกซื้อและร้านอาหารไม่ขายเหล้า วัดแน่นมาก ซื้อเหล้าวันอื่น', vi:'Ngày lễ Phật giáo (ngày cấm rượu bia) — cửa hàng, quán ăn không bán rượu, quanh chùa đông. Hãy mua đồ uống vào ngày khác.', es:'Día sagrado budista (sin alcohol) — no se vende alcohol en tiendas y restaurantes y los templos se llenan. Compra bebidas otro día.', ru:'Буддийский святой день (день без алкоголя) — в магазинах и ресторанах нет продажи алкоголя, а храмы переполнены. Купите напитки в другой день.'},
    d_loy:{ko:'등불 축제 — 사원과 강가가 붐비고 소매치기 주의가 필요해요. 늦은 밤 교통이 끊길 수 있어요.', en:'Lantern festival — temples and riversides are crowded and pickpockets are active. Late-night transport can stop early.', ja:'灯籠流し — 寺や川辺が混み、スリに注意。深夜の交通が早く終わる場合があります。', zh:'水灯节 — 寺庙和河边拥挤，注意小偷。深夜交通可能提前结束。', th:'ลอยกระทง — วัดและริมน้ำแน่น ระวังกระเป๋าตังค์ คืนดึกการเดินทางอาจหยุดเร็ว', vi:'Lễ thả đèn — đền chùa và bờ sông đông, coi chừng móc túi. Giao thông đêm muộn có thể dừng sớm.', es:'Festival de faroles — templos y riberas llenos y cuidado con los carteristas. El transporte nocturno puede acabar antes.', ru:'Фестиваль фонарей — храмы и берега рек переполнены, а карманники активны. Ночной транспорт может остановиться раньше.'},
    d_sakura:{ko:'벚꽃 성수기 — 명소·숙소·열차가 매우 붐벼요. 일정과 숙소를 미리 예약하세요.', en:'Cherry blossom peak — sights, hotels and trains are very crowded. Book your schedule and stay in advance.', ja:'桜の見頃 — 名所・宿・列車が大変混みます。日程と宿は早めに予約しましょう。', zh:'樱花旺季 — 景点、酒店和列车非常拥挤。请提前预订行程和住宿。', th:'ฤดูซากุระบาน — แหล่งท่องเที่ยว ที่พัก รถไฟแน่นมาก ควรจองตารางและที่พักล่วงหน้า', vi:'Mùa hoa anh đào — điểm ngắm, khách sạn và tàu rất đông. Hãy đặt lịch trình và chỗ ở trước.', es:'Temporada de cerezos — atracciones, hoteles y trenes muy llenos. Reserva itinerario y alojamiento con antelación.', ru:'Пик цветения сакуры — достопримечательности, отели и поезда очень многолюдны. Бронируйте расписание и оставайтесь заранее.'},
    d_gw:{ko:'골든위크 — 국내 여행으로 고속도로·신칸센·공항이 만원이에요. 이동 날짜를 앞뒤로 여유 있게 잡으세요.', en:'Golden Week — domestic travel fills highways, bullet trains and airports. Plan your travel dates with extra room.', ja:'ゴールデンウィーク — 国内旅行で高速道路・新幹線・空港が満員に。移動日は前後をゆとりを持って取りましょう。', zh:'黄金周 — 国内旅游让高速公路、新干线和机场爆满。请给出行日期留出余量。', th:'โกลเดนวีค — คนเที่ยวในประเทศแน่นทั้งทางด่วน รถชินคันเซ็น สนามบิน ควรเผื่อวันเดินทางไว้', vi:'Tuần lễ Vàng — du lịch nội địa làm cao tốc, tàu siêu tốc và sân bay kín chỗ. Hãy chừa thời gian di chuyển dư ra.', es:'Semana Dorada — el turismo nacional llena autopistas, trenes bala y aeropuertos. Deja margen en tus fechas de viaje.', ru:'Золотая неделя — внутренние путешествия заполняют автомагистрали, скоростные поезда и аэропорты. Планируйте даты поездки с дополнительным номером.'},
    d_obon:{ko:'오본 귀성 시기 — 열차·고속도로 정체와 일부 상점 휴무가 있어요.', en:'Obon holiday — trains and highways are congested and some shops close.', ja:'お盆の帰省時期 — 列車・高速道路の渋滞と一部の店の休みがあります。', zh:'盂兰盆返乡季 — 列车和高速公路拥堵，部分商店休息。', th:'ช่วงโอบง — รถไฟและทางด่วนติดขัด ร้านค้าบางส่วนปิด', vi:'Dịp Obon — tàu và cao tốc tắc nghẽn, một số cửa hàng nghỉ.', es:'Festividad de Obon — trenes y autopistas congestionados y algunas tiendas cierran.', ru:'Праздник Обон — поезда и автомагистрали перегружены, некоторые магазины закрыты.'},
    d_thanks:{ko:'추수감사절 연휴 — 항공·도로가 가장 붐비는 시기이고 다음 날은 블랙 프라이데이 세일이에요.', en:'Thanksgiving break — the busiest time for flights and roads, and Black Friday sales follow the next day.', ja:'感謝祭の連休 — 航空便・道路が最も混み合う時期で、翌日はブラックフライデーのセールです。', zh:'感恩节假期 — 航班和道路最拥挤的时期，次日是黑色星期五促销。', th:'วันขอบคุณพระเจ้า — ช่วงที่เที่ยวบินและถนนแน่นที่สุด วันถัดมาเป็นแบล็กฟรายเดย์', vi:'Lễ Tạ ơn — lúc chuyến bay và đường sá đông nhất, hôm sau là Black Friday sale.', es:'Día de Acción de Gracias — la época más llena para vuelos y carreteras, y al día siguiente es el Black Friday.', ru:'Перерыв на День Благодарения — самое загруженное время для перелетов и дорог, а на следующий день следуют распродажи в Черную пятницу.'},
    d_july4:{ko:'독립기념일 — 불꽃놀이·퍼레이드로 공원과 도심이 붐비고 일부 매장이 문을 닫아요.', en:'Independence Day — fireworks and parades fill parks and downtown, and some shops close.', ja:'独立記念日 — 花火とパレードで公園や中心街が混み、一部の店が休みます。', zh:'独立日 — 烟花和游行让公园和市中心拥挤，部分商店休息。', th:'วันประกาศอิสรภาพ — ดอกไม้ไฟและขบวนพาเหรดทำให้สวนสาธารณะและใจกลางเมืองแน่น ร้านบางส่วนปิด', vi:'Quốc khánh Mỹ — pháo hoa và diễu hành làm công viên, trung tâm đông và một số cửa hàng đóng.', es:'Día de la Independencia — fuegos artificiales y desfiles llenan parques y el centro y algunas tiendas cierran.', ru:'День независимости — фейерверки и парады заполняют парки и центр города, а некоторые магазины закрываются.'},
    d_market:{ko:'크리스마스 마켓 — 저녁 시간대가 매우 혼잡하고 소매치기 주의가 필요해요. 추운 날씨에 대비하세요.', en:'Christmas markets — packed in the evening and watch for pickpockets. Dress for cold weather.', ja:'クリスマスマーケット — 夜は大変混み、スリに注意。寒さ対策をしましょう。', zh:'圣诞集市 — 晚上非常拥挤，注意小偷。请做好防寒。', th:'ตลาดคริสต์มาส — ช่วงเย็นแน่นมาก ระวังกระเป๋าตังค์ และเตรียมเสื้อกันหนาว', vi:'Chợ Giáng sinh — buổi tối rất đông và cẩn thận móc túi. Hãy mặc ấm.', es:'Mercados navideños — muy llenos por la tarde y cuidado con los carteristas. Abrígate bien.', ru:'Рождественские ярмарки — вечером многолюдно и следите за карманниками. Платье для холодной погоды.'},
    d_krNY:{ko:'새해 연휴 — 일부 매장이 문을 닫고 귀성·귀경 교통이 정체돼요.', en:'New Year holiday — some shops close and holiday traffic backs up on the roads.', ja:'新年の連休 — 一部の店が休み、帰省・Uターンの交通が渋滞します。', zh:'新年假期 — 部分商店休息，返乡返程交通拥堵。', th:'วันหยุดปีใหม่ — ร้านบางส่วนปิด การเดินทางกลับบ้านติดขัด', vi:'Kỳ nghỉ năm mới — một số cửa hàng nghỉ và giao thông về quê tắc nghẽn.', es:'Fiesta de Año Nuevo — algunas tiendas cierran y el tráfico de regreso se congestiona.', ru:'Новогодние каникулы — некоторые магазины закрываются, а на дорогах возникают праздничные пробки.'}
  };
  function t(k){ return L(T[k] || {}) || k; }
  function tf(k, vars, fallback){ var s = T[k] ? L(T[k]) : (fallback || k); if(vars){ for(var v in vars){ if(Object.prototype.hasOwnProperty.call(vars, v)) s = s.split('{' + v + '}').join(String(vars[v])); } } return s; }

  /* =====================================================================
     ① ⚙️ 설정(#setModal) 접이식 아코디언
     ===================================================================== */
  function injectCss(){
    try{
      if(el('v353Style')) return true;
      var st = document.createElement('style'); st.id = 'v353Style';
      st.textContent =
        /* ① 설정 아코디언 */
        '#setModal .v353acc{border:1.5px solid var(--line,#e2e8f0);border-radius:14px;background:var(--bg,#f8fafc);margin:0 0 9px;overflow:hidden}' +
        '#setModal .v353acc > summary{list-style:none;display:flex;align-items:center;gap:8px;padding:12px 13px;font-family:inherit;font-size:13px;font-weight:900;line-height:1.25;color:var(--ink,#0f172a);cursor:pointer;-webkit-tap-highlight-color:transparent;user-select:none;-webkit-user-select:none}' +
        '#setModal .v353acc > summary::-webkit-details-marker{display:none}' +
        '#setModal .v353acc > summary::marker{content:""}' +
        '#setModal .v353acc > summary:active{background:rgba(100,116,139,.08)}' +
        '#setModal .v353acc > summary .v353accIco{flex:0 0 auto;font-size:15px;line-height:1}' +
        '#setModal .v353acc > summary .v353accTx{flex:1 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '#setModal .v353acc > summary .v353accArrow{flex:0 0 auto;font-size:11px;color:var(--sub,#64748b);transition:transform .15s ease}' +
        '#setModal .v353acc[open] > summary .v353accArrow{transform:rotate(180deg)}' +
        '#setModal .v353acc[open] > summary{border-bottom:1px solid var(--line,#e2e8f0)}' +
        '#setModal .v353accBody{padding:8px 11px 8px}' +
        '#setModal .v353accBody > .v304SetHead,#setModal .v353accBody > .v234setmorehead{display:none !important}' +
        'html[data-theme="dark"] #setModal .v353acc{background:rgba(255,255,255,.04);border-color:rgba(255,255,255,.12)}' +
        '#setModal #v353FreqBox{margin:2px 0 10px;padding:8px 11px 4px;border:1.5px solid var(--line,#e2e8f0);border-radius:14px;background:var(--bg,#f8fafc)}' +
        '#setModal #v353FreqBox > .v234setrow{margin:0 0 6px}' +
        '#setModal #v353PlanRow{margin:0 0 10px}' +
        '#setModal #v353PlanBtn{width:100%;min-height:42px;border:1.5px solid #d97706;border-radius:12px;background:linear-gradient(135deg,#fde68a 0%,#fbbf24 55%,#f59e0b 100%);color:#3b2300;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '#setModal #v353PlanBtn:active{transform:scale(.985)}' +
        'html[data-theme="dark"] #setModal #v353PlanBtn{border-color:#fcd34d;background:linear-gradient(135deg,#b45309 0%,#d97706 55%,#f59e0b 100%);color:#fff7e6}' +
        /* ② 비서 홈 3×3 고정 그리드 (좌우 18px 안전 여백) */
        '#v214IconGrid{grid-template-columns:repeat(3,minmax(0,1fr)) !important;padding-left:18px !important;padding-right:18px !important;box-sizing:border-box}' +
        '#v214IconGrid > .v214cell,#v214IconGrid > #v205FolderHub > div,#v214IconGrid > #aiPhotoGrid > button,#v214IconGrid > #v240AllToolsCell,#v214IconGrid > #v265DiaryCell{max-width:100%;justify-self:center}' +
        /* ③ 최근 사용 1줄 */
        '#v353RecentRow{display:flex;align-items:center;gap:6px;margin:0 0 8px;padding:4px 6px 4px 8px;border:1px solid rgba(148,163,184,.30);border-radius:12px;background:rgba(255,255,255,.72);overflow:hidden;box-sizing:border-box}' +
        'html[data-theme="dark"] #v353RecentRow{background:rgba(255,255,255,.06);border-color:rgba(255,255,255,.12)}' +
        '#v353RecentRow .v353rlab{flex:0 0 auto;font-size:10.5px;font-weight:900;color:var(--sub,#64748b);white-space:nowrap}' +
        '#v353RecentRow .v353rchips{flex:1 1 auto;min-width:0;display:flex;flex-wrap:nowrap;gap:5px;overflow-x:auto;overflow-y:hidden;-webkit-overflow-scrolling:touch;scrollbar-width:none}' +
        '#v353RecentRow .v353rchips::-webkit-scrollbar{display:none}' +
        '.v353rchip{flex:0 0 auto;display:inline-flex;align-items:center;gap:4px;max-width:132px;min-height:28px;padding:3px 9px;box-sizing:border-box;border:1px solid rgba(148,163,184,.35);border-radius:999px;background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:11px;font-weight:800;line-height:1.1;white-space:nowrap;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '.v353rchip:active{transform:scale(.96)}' +
        '.v353rchip .v353rco{font-size:13px;line-height:1}' +
        '.v353rchip .v353rcl{display:inline-block;overflow:hidden;text-overflow:ellipsis;max-width:88px}' +
        /* ④ 행사 1줄 카드 + 상세 모달 */
        '#v353EventBar{position:fixed;left:8px;right:8px;top:calc(env(safe-area-inset-top,0px) + 3px);z-index:91;display:flex;align-items:center;gap:4px;min-height:32px;padding:2px 4px 2px 10px;box-sizing:border-box;border-radius:999px;border:1px solid rgba(180,83,9,.45);background:linear-gradient(135deg,#fef3c7 0%,#fde68a 60%,#fcd34d 100%);color:#3b2300;box-shadow:0 3px 12px rgba(15,23,42,.18);font-family:inherit}' +
        'html.jb353modalopen #v353EventBar{display:none !important}' +
        /* 행사 카드가 보이는 동안 내용만 38px 아래로 (엣지 탭 같은 고정 자식은 안 움직이게 .procard 안쪽 여백만) */
        'html.jb353evon #aiModal .procard{padding-top:54px}' +
        'html.jb353evon #v276CommModal .procard{padding-top:54px}' +
        'html.jb353evon body > .wrap{margin-top:38px}' +
        'html[data-theme="dark"] #v353EventBar{background:linear-gradient(135deg,#78350f 0%,#92400e 60%,#b45309 100%);color:#fff7e6;border-color:#fcd34d}' +
        '#v353EventBar[hidden]{display:none !important}' +
        '#v353EventBar .v353evOpen{flex:1 1 auto;min-width:0;display:flex;align-items:center;gap:5px;border:0;background:transparent;color:inherit;font-family:inherit;font-size:11.5px;font-weight:900;line-height:1.2;text-align:left;padding:5px 0;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '#v353EventBar .v353evTxt{flex:1 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '#v353EventBar .v353evClose{flex:0 0 auto;width:28px;height:28px;border-radius:999px;border:0;background:rgba(124,45,18,.14);color:inherit;font-family:inherit;font-size:12px;font-weight:900;line-height:1;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '#v353EventModal{position:fixed;inset:0;z-index:1700;display:flex;align-items:center;justify-content:center;padding:18px 14px;box-sizing:border-box;background:rgba(0,0,0,.45)}' +
        '#v353EventModal[hidden]{display:none !important}' +
        '#v353EventModal .v353evCard{width:min(440px,100%);max-height:86vh;overflow:auto;box-sizing:border-box;border-radius:20px;padding:16px 16px 14px;background:var(--card,#fff);color:var(--ink,#0f172a);border:1.5px solid var(--line,#e2e8f0);box-shadow:0 18px 44px rgba(8,12,22,.30);font-family:inherit}' +
        'html[data-theme="dark"] #v353EventModal .v353evCard{background:#1b2029;border-color:rgba(255,255,255,.14)}' +
        '#v353EventModal .v353evTop{display:flex;align-items:flex-start;gap:10px}' +
        '#v353EventModal .v353evIco{flex:0 0 auto;width:46px;height:46px;border-radius:14px;display:flex;align-items:center;justify-content:center;font-size:24px;background:var(--soft,#f1f5f9)}' +
        '#v353EventModal .v353evH{flex:1 1 auto;min-width:0}' +
        '#v353EventModal .v353evName{margin:0;font-size:16px;font-weight:900;line-height:1.3}' +
        '#v353EventModal .v353evDate{margin:3px 0 0;font-size:12px;font-weight:800;color:var(--sub,#64748b)}' +
        '#v353EventModal .v353evTag{display:inline-block;margin:0 0 6px;padding:2px 8px;border-radius:999px;font-size:10.5px;font-weight:900;background:#fde68a;color:#7c2d12}' +
        '#v353EventModal .v353evTag.im{background:#fecaca;color:#7f1d1d}' +
        '#v353EventModal .v353evTx{margin:12px 0 0;font-size:13.5px;font-weight:700;line-height:1.55}' +
        '#v353EventModal .v353evTip{margin:10px 0 0;padding:9px 11px;border-radius:12px;background:var(--soft,#f1f5f9);font-size:12.5px;font-weight:800;line-height:1.5}' +
        '#v353EventModal .v353evBtns{display:flex;flex-direction:column;gap:8px;margin-top:14px}' +
        '#v353EventModal .v353evBtn{width:100%;min-height:44px;border-radius:12px;border:1.5px solid var(--line,#e2e8f0);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer}' +
        '#v353EventModal .v353evBtn.gold{border-color:#d97706;background:linear-gradient(135deg,#fde68a 0%,#fbbf24 55%,#f59e0b 100%);color:#3b2300}' +
        '#v353EventModal .v353evBtn:active{transform:scale(.985)}' +
        /* 🔋 배터리 박스 상태 모순 — 절전 제외됨(v243on)이면 경고 배너·설정 버튼 숨김 */
        '#v339SetBatt.v353battOn #v339SetBattMust,#v339SetBatt.v353battOn #v339SetBattGo{display:none !important}' +
        /* ⛈️ 비 플로팅 아이콘 — 모달이 열리면 숨김 · 여행 비서 홈에서는 왼쪽 아래(바 위)로 옮겨 레스토랑 아이콘과 겹치지 않게 */
        'html.jb353modalopen #rainFloatIcon,html.jb353modalopen #rainQuickPop{display:none !important}' +
        'html.jb353aiopen #rainFloatIcon{top:auto !important;bottom:calc(var(--jb-barh,60px) + var(--jb-sab,0px) + 76px) !important;left:10px !important}' +
        'html.jb353aiopen #rainQuickPop{z-index:88}';
      (document.head || document.documentElement).appendChild(st);
      return true;
    }catch(e){ return false; }
  }

  function ensurePlanRow(freq){
    if(el('v353PlanRow')) return true;
    var row = document.createElement('div'); row.id = 'v353PlanRow';
    var b = document.createElement('button'); b.type = 'button'; b.id = 'v353PlanBtn'; b.className = 'v353planbtn';
    b.textContent = t('planBtn');
    b.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){} openPlan(); });
    row.appendChild(b);
    if(freq && freq.parentNode) freq.parentNode.insertBefore(row, freq.nextSibling);
    return true;
  }
  function openPlan(){
    try{
      var sm = el('setModal'); if(sm) sm.hidden = true;
      /* index 내부 proSubOpen 은 전역이 아니라 window.jb318.proModal 훅으로 부른다 */
      if(window.jb318 && typeof window.jb318.proModal === 'function'){ if(window.jb318.proModal()) return true; }
      if(typeof window.proSubOpen === 'function'){ if(window.proSubOpen('pro')) return true; }
      var pm = el('proModal'); if(pm){ pm.hidden = false; return true; }
      return false;
    }catch(e){ return false; }
  }
  function mkDetails(id, labelKey){
    var det = document.createElement('details'); det.id = id; det.className = 'v353acc';
    det.setAttribute('data-v353-acc', '1');
    var sum = document.createElement('summary');
    /* 라벨에 이미 이모지가 들어 있어(예: '🔑 AI 연결 …') 이모지를 따로 넣지 않는다 */
    sum.innerHTML = '<span class="v353accTx">' + esc(t(labelKey)) + '</span><span class="v353accArrow" aria-hidden="true">▾</span>';
    var body = document.createElement('div'); body.className = 'v353accBody'; body.id = id + 'Body';
    det.appendChild(sum); det.appendChild(body);
    return det;
  }
  function placeAccordion(card, det, nodeIds, afterEl){
    /* det 이 아직 card 에 없으면 afterEl 바로 다음(없으면 setCloseBtn 바로 앞)에 넣는다 */
    if(det.parentNode !== card){
      var close = el('setCloseBtn');
      if(afterEl && afterEl.parentNode === card) card.insertBefore(det, afterEl.nextSibling);
      else if(close && close.parentNode === card) card.insertBefore(det, close);
      else card.appendChild(det);
    }
    var body = det.querySelector ? det.querySelector('.v353accBody') : null;
    if(!body) return;
    for(var i = 0; i < nodeIds.length; i++){
      var n = el(nodeIds[i]);
      if(n && n !== body && !det.contains(n)) body.appendChild(n);
    }
  }
  /* 🔋 배터리 박스 상태 모순 — '지금: 절전 제외됨 ✅'이면 위 경고 배너·설정 버튼 숨김 */
  function syncBattState(){
    try{
      var box = el('v339SetBatt'); if(!box || !box.classList) return false;
      var st = el('v339SetBattState');
      var on = false;
      try{ on = !!(st && ((st.classList && st.classList.contains('v243on')) || /✅/.test(String(st.textContent || '')))); }catch(e0){}
      if(on){ if(!box.classList.contains('v353battOn')) box.classList.add('v353battOn'); }
      else if(box.classList.contains('v353battOn')) box.classList.remove('v353battOn');
      return on;
    }catch(e){ return false; }
  }
  /* ⛈️ 비 플로팅 아이콘 — 모달 열림 여부 · 여행 비서 화면 여부를 html 클래스로 */
  var MODAL_IDS = ['setModal','proModal','v228ProModal','helpModal','noticeModal','v234DrawerModal','ch3App','v276CommModal','v285FoodModal','v288CourseShareModal','v238PreTripModal','v265DiaryModal','v346WorldModal','v306MeetModal','v283Lightbox','v215Tool','v171Viewer','liveFullModal','weatherModal','v271TrManual','v271AsstManual','v265First','v353EventModal','packModal'];
  function anyModalOpen(){
    try{
      for(var i = 0; i < MODAL_IDS.length; i++){
        var m = el(MODAL_IDS[i]); if(!m || m.hidden) continue;
        try{ if(m.getClientRects && m.getClientRects().length === 0) continue; }catch(eR){}
        return true;
      }
      try{ if(window.jb347Sheet && typeof window.jb347Sheet.isOpen === 'function' && window.jb347Sheet.isOpen()) return true; }catch(eS){}
    }catch(e){}
    return false;
  }
  function syncOverlayChrome(){
    try{
      var root = document.documentElement; if(!root || !root.classList) return;
      var mo = anyModalOpen();
      if(mo){ if(!root.classList.contains('jb353modalopen')) root.classList.add('jb353modalopen'); }
      else if(root.classList.contains('jb353modalopen')) root.classList.remove('jb353modalopen');
      var ai = el('aiModal');
      var aiOn = !!(ai && !ai.hidden);
      if(aiOn){ if(!root.classList.contains('jb353aiopen')) root.classList.add('jb353aiopen'); }
      else if(root.classList.contains('jb353aiopen')) root.classList.remove('jb353aiopen');
      /* 행사 1줄 카드가 보이는 동안에는 화면 내용을 그만큼 내려 겹치지 않게 */
      var bar = el('v353EventBar');
      var evOn = !!(bar && !bar.hidden && !mo);
      if(evOn){ if(!root.classList.contains('jb353evon')) root.classList.add('jb353evon'); }
      else if(root.classList.contains('jb353evon')) root.classList.remove('jb353evon');
    }catch(e){}
  }
  function buildSettingsAccordion(){
    try{
      var sm = el('setModal'); if(!sm) return false;
      var card = sm.querySelector ? sm.querySelector('.procard') : null; if(!card) return false;
      /* ⓐ 자주 쓰는 항목 — 화면 모드 아래에 언어·글씨 크기·읽기속도(더보기에서 옮김) + 계정/요금제 버튼 */
      var freq = el('v353FreqBox');
      if(!freq){
        freq = document.createElement('div'); freq.id = 'v353FreqBox';
        var more = el('v234SetMore');
        if(more){
          var rows = [];
          try{ var all = more.querySelectorAll('.v234setrow'); for(var r = 0; r < all.length; r++) rows.push(all[r]); }catch(eR){}
          for(var k = 0; k < rows.length; k++){ try{ freq.appendChild(rows[k]); }catch(eM){} }
        }
        var theme = el('v273ThemeBox');
        if(theme && theme.parentNode === card) card.insertBefore(freq, theme.nextSibling);
        else { var close0 = el('setCloseBtn'); if(close0 && close0.parentNode === card) card.insertBefore(freq, close0); else card.appendChild(freq); }
      }
      ensurePlanRow(freq);
      /* ⓑ 접이식 아코디언 5개 */
      var accAi = el('v353AccAi') || mkDetails('v353AccAi', 'accAi');
      var accTravel = el('v353AccTravel') || mkDetails('v353AccTravel', 'accTravel');
      var accMore = el('v353AccMore') || mkDetails('v353AccMore', 'accMore');
      var accBatt = el('v353AccBatt') || mkDetails('v353AccBatt', 'accBatt');
      var accDiag = el('v353AccDiag') || mkDetails('v353AccDiag', 'accDiag');
      /* 순서: AI → 환율·시작화면 → 더보기 → 배터리 → 진단 */
      placeAccordion(card, accAi, ['v304SetSec2', 'aiConnectRow', 'floatingBubbleBtn', 'floatingBubbleDesc', 'v259AiTrBox'], el('v353PlanRow') || freq);
      placeAccordion(card, accTravel, ['fxSection', 'v175HomeBox'], accAi);
      placeAccordion(card, accMore, ['v234SetMore', 'v273SetQuick', 'v234SetWidget'], accTravel);
      placeAccordion(card, accBatt, ['v339SetBatt'], accMore);
      placeAccordion(card, accDiag, ['v304SetSec6', 'bugLogBtn', 'v256ErrMailBtn', 'v343ErrSendBtn', 'v343ErrNote', 'v338TestPanel'], accBatt);
      /* 요약 문구·언어 갱신 */
      var defs = [['v353AccAi', 'accAi'], ['v353AccTravel', 'accTravel'], ['v353AccMore', 'accMore'], ['v353AccBatt', 'accBatt'], ['v353AccDiag', 'accDiag']];
      for(var d = 0; d < defs.length; d++){
        var dd = el(defs[d][0]); if(!dd) continue;
        var tx = qs('.v353accTx', dd);
        if(tx && tx.textContent !== t(defs[d][1])) tx.textContent = t(defs[d][1]);
      }
      var pb = el('v353PlanBtn'); if(pb && pb.textContent !== t('planBtn')) pb.textContent = t('planBtn');
      /* 숨은 테스트 패널(#v338TestPanel)이 열리면 그 아코디언도 펼친다 */
      hookTestPanelOpen();
      syncBattState();
      return true;
    }catch(e){ return false; }
  }
  var panelObs = null;
  function hookTestPanelOpen(){
    try{
      var box = el('v338TestPanel');
      if(!box || box.__v353obs) return false;
      box.__v353obs = true;
      if(typeof MutationObserver === 'function'){
        var mo = new MutationObserver(function(){
          try{
            if(box.hidden) return;
            var det = box.closest ? box.closest('details') : null;
            if(det && !det.open) det.open = true;
            try{ if(box.scrollIntoView) box.scrollIntoView({ block: 'nearest' }); }catch(eS){}
          }catch(e){}
        });
        mo.observe(box, { attributes:true, attributeFilter:['hidden'] });
      }
      if(!box.hidden){ var det2 = box.closest ? box.closest('details') : null; if(det2) det2.open = true; }
      return true;
    }catch(e){ return false; }
  }
  var accObs = null;
  function hookSetModalObserver(){
    try{
      if(accObs || typeof MutationObserver !== 'function') return false;
      var sm = el('setModal'); var card = sm && sm.querySelector ? sm.querySelector('.procard') : null;
      if(!card) return false;
      accObs = new MutationObserver(function(){
        try{ if(!sm.hidden) setTimeout(buildSettingsAccordion, 0); }catch(e){}
      });
      accObs.observe(card, { childList:true });
      return true;
    }catch(e){ return false; }
  }
  function hookSettingsOpen(){
    try{
      if(window.__v353SetWire) return;
      window.__v353SetWire = true;
      document.addEventListener('click', function(ev){
        try{
          var t0 = ev && ev.target;
          if(t0 && t0.closest && t0.closest('#setBtn')){ setTimeout(buildSettingsAccordion, 30); setTimeout(buildSettingsAccordion, 350); }
        }catch(e){}
      }, true);
    }catch(e){}
  }

  /* =====================================================================
     ③ 🪭 바텀시트 「최근 사용」 1줄
     ===================================================================== */
  var LS_RECENT = 'jb353_recent_quick';
  var RECENT_MAX = 4;
  var DEFAULT_RECENT = ['immStrict', 'wxClothes', 'taxRefund', 'lastTrain'];
  function recentGet(){
    try{
      var raw = lsGet(LS_RECENT);
      var a = raw ? JSON.parse(raw) : [];
      if(!a || !a.length || typeof a.length !== 'number') return [];
      var out = [];
      for(var i = 0; i < a.length && out.length < RECENT_MAX; i++){
        var it = a[i] || {};
        if(!it.id) continue;
        out.push({ id:String(it.id), ico:String(it.ico || '•'), lab:String(it.lab || it.id) });
      }
      return out;
    }catch(e){ return []; }
  }
  function recentSet(arr){ try{ lsSet(LS_RECENT, JSON.stringify((arr || []).slice(0, RECENT_MAX))); }catch(e){} }
  function recentPush(it){
    try{
      if(!it || !it.id) return false;
      var cur = recentGet();
      var out = [{ id:String(it.id), ico:String(it.ico || '•'), lab:String(it.lab || it.id) }];
      for(var i = 0; i < cur.length && out.length < RECENT_MAX; i++){ if(cur[i].id !== it.id) out.push(cur[i]); }
      recentSet(out);
      return true;
    }catch(e){ return false; }
  }
  function fanItemLookup(id){
    try{
      var jb = window.jb215 || {};
      var lists = [];
      if(jb.fans) for(var i = 0; i < jb.fans.length; i++){ var f = jb.fans[i]; if(f && f.items) lists.push(f.items); }
      if(jb.wxFan && jb.wxFan.items) lists.push(jb.wxFan.items);
      if(jb.allToolsFan && jb.allToolsFan.items) lists.push(jb.allToolsFan.items);
      if(jb.diaryFan && jb.diaryFan.items) lists.push(jb.diaryFan.items);
      for(var l = 0; l < lists.length; l++){
        var arr = lists[l];
        for(var j = 0; j < arr.length; j++){
          if(arr[j] && arr[j].id === id){
            var lab = id;
            try{ if(typeof jb.t === 'function') lab = String(jb.t(arr[j].k) || id); }catch(eT){}
            return { id:id, ico:String(arr[j].ico || '•'), lab:lab };
          }
        }
      }
    }catch(e){}
    return null;
  }
  function recentChipHtml(it){
    return '<button type="button" class="v353rchip" data-v353-recent="' + esc(it.id) + '" aria-label="' + esc(it.lab) + '">' +
      '<span class="v353rco" aria-hidden="true">' + esc(it.ico) + '</span><span class="v353rcl">' + esc(it.lab) + '</span></button>';
  }
  function recentListForShow(){
    /* 최근 누른 것 → 모자라면 기본 인기 항목으로 4칸을 채워 1줄을 늘 완성된 모양으로 */
    var cur = recentGet();
    var out = cur.slice();
    for(var i = 0; i < DEFAULT_RECENT.length && out.length < RECENT_MAX; i++){
      var id = DEFAULT_RECENT[i], dup = false;
      for(var j = 0; j < out.length; j++){ if(out[j].id === id){ dup = true; break; } }
      if(dup) continue;
      var it = fanItemLookup(id);
      if(it) out.push(it);
    }
    return out;
  }
  function ensureRecentRow(){
    try{
      var body = el('v347SheetBody'); if(!body) return false;
      var items = recentListForShow();
      if(!items.length) return false;
      var row = el('v353RecentRow');
      var sig = items.map(function(x){ return x.id + ':' + x.lab; }).join('|') + '|' + lang();
      if(row && row.parentNode === body && row.getAttribute('data-sig') === sig) return true;
      if(!row){
        row = document.createElement('div'); row.id = 'v353RecentRow'; row.setAttribute('role', 'group');
      }
      row.setAttribute('data-sig', sig);
      row.setAttribute('aria-label', t('recent'));
      var h = '<span class="v353rlab">' + esc(t('recent')) + '</span><div class="v353rchips">';
      for(var i = 0; i < items.length; i++) h += recentChipHtml(items[i]);
      h += '</div>';
      row.innerHTML = h;
      if(body.firstChild !== row) body.insertBefore(row, body.firstChild);
      return true;
    }catch(e){ return false; }
  }
  function runRecent(id){
    try{
      var it = fanItemLookup(id);
      try{ if(window.jb347Sheet && typeof window.jb347Sheet.close === 'function') window.jb347Sheet.close(); }catch(eC){}
      setTimeout(function(){
        try{
          if(id === 'v347Deals'){ if(window.jb347Flights && window.jb347Flights.open){ window.jb347Flights.open(); return; } }
          if(id === 'v347Gems'){ if(window.jb347Gems && window.jb347Gems.open){ window.jb347Gems.open(); return; } }
          var ok = false;
          try{ if(window.jb215 && typeof window.jb215.run === 'function') ok = window.jb215.run(id); }catch(e0){}
          if(!ok){ try{ if(typeof window.v234RunTool === 'function') window.v234RunTool(id); }catch(e1){} }
        }catch(e){}
      }, 40);
      return true;
    }catch(e){ return false; }
  }
  function hookSheetRecent(){
    try{
      if(window.__v353RecentWire) return;
      window.__v353RecentWire = true;
      /* 시트 본문이 다시 그려질 때(paint) 맨 위에 「최근 사용」 1줄 */
      var body = el('v347SheetBody');
      if(body && typeof MutationObserver === 'function'){
        var mo = new MutationObserver(function(){ try{ ensureRecentRow(); }catch(e){} });
        mo.observe(body, { childList:true });
      }
      /* 퀵앱 카드를 누르면 최근 사용에 기록 (v347 자체 클릭 핸들러보다 먼저 = 캡처) */
      document.addEventListener('click', function(ev){
        try{
          var t0 = ev && ev.target;
          var chip = t0 && t0.closest ? t0.closest('[data-v353-recent]') : null;
          if(chip){
            try{ if(ev.preventDefault) ev.preventDefault(); }catch(e0){}
            try{ if(ev.stopPropagation) ev.stopPropagation(); }catch(e1){}
            try{ if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e2){}
            runRecent(String(chip.getAttribute('data-v353-recent') || ''));
            return;
          }
          var card = t0 && t0.closest ? t0.closest('#v347Sheet [data-v347-item]') : null;
          if(card){
            var id = String(card.getAttribute('data-v347-item') || '');
            var items = (window.jb347Sheet && typeof window.jb347Sheet.items === 'function') ? window.jb347Sheet.items() : [];
            for(var i = 0; i < items.length; i++){
              if(items[i] && String(items[i].id) === id){ recentPush({ id:id, ico:items[i].ico, lab:items[i].lab }); break; }
            }
          }
        }catch(e){}
      }, true);
      /* ionic 뒤늦게 시트 DOM 이 생긴 경우 대비 */
      try{ setInterval(function(){ if(el('v347SheetBody') && !el('v353RecentRow') && !document.getElementById('v347SheetBody').__v353obs){ document.getElementById('v347SheetBody').__v353obs = true; try{ var mo2 = new MutationObserver(function(){ try{ ensureRecentRow(); }catch(e){} }); mo2.observe(document.getElementById('v347SheetBody'), { childList:true }); }catch(e2){} try{ ensureRecentRow(); }catch(e3){} } }, 1200); }catch(e4){}
      return true;
    }catch(e){ return false; }
  }

  /* =====================================================================
     ④ 🎉 지역별 대형 행사·축제·명절 1줄 알림
     ===================================================================== */
  function nm(ko, en, ja, zh, th, vi, es){ return { ko:ko, en:en, ja:ja, zh:zh, th:th, vi:vi, es:es }; }
  /* 규칙
     · md: [월,일] 시작 ~ [월,일] 끝 (같은 해)
     · cross: [월,일] 시작 ~ 다음 해 [월,일] 끝
     · nth: {m, wd(0=일..4=목), nth, span} — n번째 요일 + span일
     · lunar: {dates:{연도:'YYYY-MM-DD'}, pre, post} — 음력 기반 공휴일(표 확인된 연도만) */
  var EVENTS = [
    { id:'jp_newyear', ccs:['JP'], icon:'🇯🇵', name:nm('일본 연말연시','Japan New Year holidays','日本の年末年始','日本年末年始假期','วันหยุดปีใหม่ญี่ปุ่น','Kỳ nghỉ năm mới Nhật Bản','Vacaciones de Año Nuevo en Japón'), rule:{type:'cross', m:12, d:29, m2:1, d2:3}, dKey:'d_ny' },
    { id:'jp_sakura', ccs:['JP'], icon:'🌸', name:nm('일본 벚꽃 시즌','Japan cherry blossom season','日本の桜シーズン','日本樱花季','ฤดูซากุระญี่ปุ่น','Mùa hoa anh đào Nhật Bản','Temporada de cerezos en Japón'), rule:{type:'md', m:3, d:25, m2:4, d2:10}, dKey:'d_sakura' },
    { id:'jp_gw', ccs:['JP'], icon:'🎏', name:nm('일본 골든위크','Japan Golden Week','日本のゴールデンウィーク','日本黄金周','โกลเดนวีคญี่ปุ่น','Tuần lễ Vàng Nhật Bản','Semana Dorada de Japón'), rule:{type:'md', m:4, d:29, m2:5, d2:5}, dKey:'d_gw' },
    { id:'jp_obon', ccs:['JP'], icon:'🏮', name:nm('일본 오본(귀성 시기)','Japan Obon holiday','日本のお盆','日本盂兰盆节','โอบงญี่ปุ่น','Lễ Obon Nhật Bản','Festividad de Obon en Japón'), rule:{type:'md', m:8, d:13, m2:8, d2:16}, dKey:'d_obon' },
    { id:'th_songkran', ccs:['TH'], icon:'💦', name:nm('태국 송끄란(물 축제)','Thailand Songkran water festival','タイのソンクラーン','泰国宋干节(泼水节)','สงกรานต์ไทย','Lễ Songkran Thái Lan','Songkran en Tailandia'), rule:{type:'md', m:4, d:13, m2:4, d2:15}, dKey:'d_songkran' },
    { id:'th_makha', ccs:['TH'], icon:'🛕', name:nm('태국 마카 부차(금주일)','Thailand Makha Bucha (dry day)','タイのマカブチャ(禁酒日)','泰国万佛节(禁酒日)','วันมาฆบูชา (งดเหล้า)','Lễ Makha Bucha Thái Lan (cấm rượu)','Makha Bucha en Tailandia (sin alcohol)'), rule:{type:'lunar', dates:{2026:'2026-03-03', 2027:'2027-02-21', 2028:'2028-02-10'}, pre:0, post:0}, dKey:'d_alcohol' },
    { id:'th_visakha', ccs:['TH'], icon:'🛕', name:nm('태국 위사카 부차(금주일)','Thailand Visakha Bucha (dry day)','タイのヴィサカブチャ(禁酒日)','泰国卫塞节(禁酒日)','วันวิสาขบูชา (งดเหล้า)','Lễ Visakha Bucha Thái Lan (cấm rượu)','Visakha Bucha en Tailandia (sin alcohol)'), rule:{type:'lunar', dates:{2026:'2026-05-31', 2027:'2027-05-20', 2028:'2028-05-08'}, pre:0, post:0}, dKey:'d_alcohol' },
    { id:'th_loy', ccs:['TH'], icon:'🏮', name:nm('태국 로이끄라통(등불 축제)','Thailand Loy Krathong lantern festival','タイのロイクラトン','泰国水灯节','ลอยกระทง','Lễ hội đèn hoa đăng Loy Krathong','Festival Loy Krathong en Tailandia'), rule:{type:'lunar', dates:{2026:'2026-11-24', 2027:'2027-11-13', 2028:'2028-11-02'}, pre:0, post:0}, dKey:'d_loy' },
    { id:'vn_tet', ccs:['VN'], icon:'🧧', name:nm('베트남 뗏(설 연휴)','Vietnam Tet holiday','ベトナムのテト(旧正月)','越南春节( Tet )','ตรุษญวน','Tết Nguyên Đán Việt Nam','Fiesta Tet en Vietnam'), rule:{type:'lunar', dates:{2026:'2026-02-17', 2027:'2027-02-06', 2028:'2028-01-26'}, pre:1, post:3}, dKey:'d_lunarNY' },
    { id:'cny', ccs:['TW','HK','CN'], icon:'🧨', name:nm('중화권 춘절(설)','Lunar New Year (Greater China)','中華圏の旧正月(春節)','中华区春节','ตรุษจีน','Tết Nguyên Đán (Trung Hoa)','Año Nuevo Lunar (Gran China)'), rule:{type:'lunar', dates:{2026:'2026-02-17', 2027:'2027-02-06', 2028:'2028-01-26'}, pre:1, post:3}, dKey:'d_lunarNY' },
    { id:'sg_cny', ccs:['SG'], icon:'🧨', name:nm('싱가포르 춘절','Singapore Lunar New Year','シンガポールの旧正月','新加坡春节','ตรุษจีนสิงคโปร์','Tết Nguyên Đán Singapore','Año Nuevo Lunar en Singapur'), rule:{type:'lunar', dates:{2026:'2026-02-17', 2027:'2027-02-06', 2028:'2028-01-26'}, pre:1, post:2}, dKey:'d_lunarNY' },
    { id:'midautumn', ccs:['TW','HK','CN'], icon:'🥮', name:nm('중화권 중추절(가을 명절)','Mid-Autumn Festival','中華圏の中秋節','中华区中秋节','เทศกาลไหว้พระจันทร์','Tết Trung Thu','Festival del Medio Otoño'), rule:{type:'lunar', dates:{2026:'2026-09-25', 2027:'2027-09-15', 2028:'2028-10-03'}, pre:0, post:1}, dKey:'d_lunarMA' },
    { id:'us_thanksgiving', ccs:['US'], icon:'🦃', name:nm('미국 추수감사절·블랙 프라이데이','US Thanksgiving & Black Friday','米国の感謝祭・ブラックフライデー','美国感恩节·黑色星期五','วันขอบคุณพระเจ้าและแบล็กฟรายเดย์','Lễ Tạ ơn và Black Friday (Mỹ)','Acción de Gracias y Black Friday (EE. UU.)'), rule:{type:'nth', m:11, wd:4, nth:4, span:2}, dKey:'d_thanks' },
    { id:'us_july4', ccs:['US'], icon:'🎆', name:nm('미국 독립기념일','US Independence Day','米国の独立記念日','美国独立日','วันประกาศอิสรภาพสหรัฐ','Quốc khánh Mỹ','Día de la Independencia de EE. UU.'), rule:{type:'md', m:7, d:3, m2:7, d2:5}, dKey:'d_july4' },
    { id:'us_year_end', ccs:['US'], icon:'🎄', name:nm('미국 연말 휴일(크리스마스~새해)','US year-end holidays','米国の年末年始休暇','美国年末假期','วันหยุดสิ้นปีสหรัฐ','Kỳ nghỉ cuối năm (Mỹ)','Vacaciones de fin de año (EE. UU.)'), rule:{type:'cross', m:12, d:24, m2:1, d2:1}, dKey:'d_ny' },
    { id:'eu_xmas', ccs:['FR','DE','GB','ES','IT'], icon:'🎄', name:nm('유럽 크리스마스 연휴','Europe Christmas holidays','欧州のクリスマス休暇','欧洲圣诞假期','วันหยุดคริสต์มาสยุโรป','Kỳ nghỉ Giáng sinh châu Âu','Vacaciones de Navidad en Europa'), rule:{type:'md', m:12, d:24, m2:12, d2:26}, dKey:'d_xmas' },
    { id:'xmas_market', ccs:['DE','FR'], icon:'🎪', name:nm('독일·프랑스 크리스마스 마켓','Germany & France Christmas markets','ドイツ・フランスのクリスマスマーケット','德法圣诞集市','ตลาดคริสต์มาสเยอรมนี ฝรั่งเศส','Chợ Giáng sinh Đức và Pháp','Mercados navideños de Alemania y Francia'), rule:{type:'md', m:11, d:23, m2:12, d2:23}, dKey:'d_market' },
    { id:'kr_seollal', ccs:['KR'], icon:'🧧', name:nm('한국 설 연휴','Korea Seollal (Lunar New Year)','韓国の旧正月(ソルラル)','韩国春节','วันตรุษเกาหลี','Tết Nguyên Đán Hàn Quốc','Año Nuevo Lunar en Corea'), rule:{type:'lunar', dates:{2026:'2026-02-17', 2027:'2027-02-06', 2028:'2028-01-26'}, pre:1, post:2}, dKey:'d_lunarNY' },
    { id:'kr_chuseok', ccs:['KR'], icon:'🌕', name:nm('한국 추석 연휴','Korea Chuseok holiday','韓国の秋夕(チュソク)','韩国中秋节','วันชูซอกเกาหลี','Tết Trung Thu Hàn Quốc','Chuseok en Corea'), rule:{type:'lunar', dates:{2026:'2026-09-25', 2027:'2027-09-15', 2028:'2028-10-03'}, pre:1, post:1}, dKey:'d_lunarMA' },
    { id:'kr_newyear', ccs:['KR'], icon:'🎉', name:nm('한국 새해 연휴','Korea New Year holiday','韓国の新年休暇','韩国新年假期','วันหยุดปีใหม่เกาหลี','Kỳ nghỉ năm mới Hàn Quốc','Fiesta de Año Nuevo en Corea'), rule:{type:'md', m:12, d:31, m2:1, d2:1}, dKey:'d_krNY' }
  ];
  function dOnly(y, m, d){ return new Date(y, m - 1, d); }
  function parseD(s){ var p = String(s || '').split('-'); return new Date(Number(p[0]), Number(p[1]) - 1, Number(p[2])); }
  function isoD(d){ return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
  function addDays(d, n){ var x = new Date(d.getFullYear(), d.getMonth(), d.getDate()); x.setDate(x.getDate() + n); return x; }
  function todayD(){ var d = new Date(nowMs()); return new Date(d.getFullYear(), d.getMonth(), d.getDate()); }
  function diffDays(a, b){ return Math.round((b.getTime() - a.getTime()) / 86400000); }
  function occ(ev, y){
    try{
      var r = ev.rule;
      if(r.type === 'md') return [dOnly(y, r.m, r.d), dOnly(y, r.m2, r.d2)];
      if(r.type === 'cross') return [dOnly(y, r.m, r.d), dOnly(y + 1, r.m2, r.d2)];
      if(r.type === 'nth'){
        var first = dOnly(y, r.m, 1);
        var shift = (r.wd - first.getDay() + 7) % 7;
        var day = 1 + shift + (r.nth - 1) * 7;
        var s = dOnly(y, r.m, day);
        return [s, addDays(s, r.span || 0)];
      }
      if(r.type === 'lunar'){
        var ds = r.dates ? r.dates[y] : null;
        if(!ds) return null;
        var base = parseD(ds);
        return [addDays(base, -(r.pre || 0)), addDays(base, (r.post || 0))];
      }
    }catch(e){}
    return null;
  }
  function stateOf(ev, td){
    try{
      var y0 = td.getFullYear();
      for(var y = y0 - 1; y <= y0 + 2; y++){
        var sp = occ(ev, y);
        if(!sp) continue;
        if(sp[1].getTime() < td.getTime()) continue;   /* 이미 끝남 */
        var dStart = diffDays(td, sp[0]);
        if(dStart > 90) return null;
        var stage = '';
        if(sp[0].getTime() <= td.getTime()) stage = 'imminent';
        else if(dStart >= 60) stage = 'forecast';
        else if(dStart <= 7) stage = 'imminent';
        else return null;   /* 8~59일 사이 — 표시하지 않음 */
        return { ev:ev, start:sp[0], end:sp[1], stage:stage, days:(dStart > 0 ? dStart : 0) };
      }
    }catch(e){}
    return null;
  }
  /* 표시하지 않기: localStorage jb353_event_hide = { '<행사id>' : 'YYYY-MM-DD'(종료일) } */
  function hideGet(){
    try{ var o = JSON.parse(lsGet('jb353_event_hide') || '{}'); return (o && typeof o === 'object') ? o : {}; }catch(e){ return {}; }
  }
  function hideSet(id, endIso){
    try{ var o = hideGet(); o[String(id)] = String(endIso || ''); lsSet('jb353_event_hide', JSON.stringify(o)); }catch(e){}
  }
  function hideClear(){ try{ lsSet('jb353_event_hide', '{}'); }catch(e){} }
  function isHidden(st, td){
    try{
      var o = hideGet(); var e = o[st.ev.id];
      if(!e) return false;
      var endD = parseD(e);
      if(isNaN(endD.getTime())) return false;
      return endD.getTime() >= td.getTime();   /* 종료일까지(그날 포함) 미노출 */
    }catch(e){ return false; }
  }
  /* --- 3단 자동 선정 --- */
  var CITY_CC = [
    ['TH', ['bangkok','chiang mai','chiangmai','phuket','pattaya','krabi','samui','bkk','dmk','hkt','cnx','thailand','태국','방콕','치앙마이','푸켓','파타야']],
    ['JP', ['tokyo','osaka','kyoto','fukuoka','sapporo','nagoya','okinawa','nrt','hnd','kix','itm','japan','일본','도쿄','오사카','교토','후쿠오카','오키나와']],
    ['VN', ['hanoi','ho chi minh','saigon','da nang','danang','nha trang','phu quoc','sgn','vietnam','베트남','하노이','다낭','호치민']],
    ['TW', ['taipei','kaohsiung','tpe','taiwan','대만','타이베이']],
    ['HK', ['hong kong','hongkong','hkg','홍콩']],
    ['SG', ['singapore','changi','sin','싱가포르']],
    ['KR', ['seoul','busan','incheon','icn','gmp','korea','한국','서울','부산','인천']],
    ['US', ['new york','jfk','lax','los angeles','san francisco','sfo','las vegas','hawaii','hnl','seattle','chicago','boston','miami','usa','united states','미국','뉴욕','로스앤젤레스']],
    ['FR', ['paris','cdg','orly','nice','france','프랑스','파리']],
    ['DE', ['berlin','munich','frankfurt','fra','muc','germany','독일','베를린','뮌헨']],
    ['GB', ['london','lhr','gatwick','manchester','uk','england','영국','런던']],
    ['ES', ['madrid','barcelona','bcn','spain','스페인','마드리드','바르셀로나']],
    ['IT', ['rome','milan','venice','italy','이탈리아','로마','밀라노']],
    ['CN', ['beijing','shanghai','guangzhou','shenzhen','chengdu','pvg','pek','china','중국','베이징','상하이']]
  ];
  function ccFromText(s){
    var t0 = String(s == null ? '' : s).toLowerCase();
    if(!t0) return '';
    for(var i = 0; i < CITY_CC.length; i++){
      var arr = CITY_CC[i][1];
      for(var j = 0; j < arr.length; j++){ if(t0.indexOf(arr[j]) >= 0) return CITY_CC[i][0]; }
    }
    return '';
  }
  function tripCcs(){
    var out = [];
    function add(c){ if(c && out.indexOf(c) < 0) out.push(c); }
    try{
      var m = JSON.parse(lsGet('jb169_vault_meta_v1') || 'null');
      if(m && m.ticket && m.ticket.to) add(ccFromText(m.ticket.to));
      if(m && m.returnTicket && m.returnTicket.to) add(ccFromText(m.returnTicket.to));
    }catch(e0){}
    try{
      var d = JSON.parse(lsGet('jb168_lodging_v1') || 'null');
      var f = d && d.flights && d.flights.outbound;
      if(f && f.to) add(ccFromText(f.to));
      if(d && d.city) add(ccFromText(d.city));
      if(d && d.country) add(ccFromText(d.country));
    }catch(e1){}
    try{ if(window.v291 && typeof window.v291.baseCc === 'function') add(String(window.v291.baseCc() || '').toUpperCase()); }catch(e2){}
    try{
      var arr = JSON.parse(lsGet('jb265_diaries_v1') || '[]');
      if(arr && arr.length){ for(var i = 0; i < arr.length && i < 4; i++){ var it = arr[i] || {}; add(ccFromText(it.country || it.city || it.place || '')); } }
    }catch(e3){}
    return out;
  }
  function locCcs(){
    var out = [];
    function add(c){ c = String(c || '').toUpperCase(); if(c && out.indexOf(c) < 0) out.push(c); }
    try{ var t0 = JSON.parse(lsGet('transit_geo_v1') || '{}'); if(t0 && t0.cc) add(t0.cc); }catch(e0){}
    try{ var f = JSON.parse(lsGet('fx_geo_v1') || '{}'); if(f && f.cc) add(f.cc); }catch(e1){}
    return out;
  }
  function langCcs(){
    var out = [];
    var code = '';
    try{ code = String(lsGet('tl_v1') || ''); }catch(e0){}
    if(!code || code === 'auto'){ try{ code = String(lsGet('sl_v1') || ''); }catch(e1){} }
    code = String(code || '').toLowerCase().split(/[-_]/)[0];
    var map = { th:['TH'], ja:['JP'], zh:['TW','HK','CN'], vi:['VN'], en:['US','GB'], es:['ES'], ko:['KR'] };
    var arr = map[code] || [];
    for(var i = 0; i < arr.length; i++) out.push(arr[i]);
    return out;
  }
  function statesAt(td){
    var out = [];
    for(var i = 0; i < EVENTS.length; i++){
      var st = stateOf(EVENTS[i], td);
      if(st && !isHidden(st, td)){ st.idx = i; out.push(st); }
    }
    out.sort(function(a, b){ return (a.start.getTime() - b.start.getTime()) || (a.idx - b.idx); });
    return out;
  }
  function pickEvent(td){
    try{
      td = td || todayD();
      var states = statesAt(td);
      if(!states.length) return null;
      var groups = [tripCcs(), locCcs(), langCcs()];
      for(var g = 0; g < groups.length; g++){
        var grp = groups[g];
        if(!grp || !grp.length) continue;
        var best = null;
        for(var i = 0; i < states.length; i++){
          var st = states[i];
          var ccs = st.ev.ccs;
          var hit = false;
          for(var c = 0; c < ccs.length; c++){ if(grp.indexOf(ccs[c]) >= 0){ hit = true; break; } }
          if(!hit) continue;
          if(!best) best = st;
          if(st.stage === 'imminent' && best.stage !== 'imminent') best = st;
        }
        if(best) return best;
      }
      return states[0];   /* ③ 가장 가까운 대표 시즌 행사 1개 */
    }catch(e){ return null; }
  }
  function barText(st){
    var name = L(st.ev.name);
    if(st.stage === 'forecast') return tf('barFc', { name:name, d:String(st.days) });
    if(st.days <= 0){
      if(st.start.getTime() <= todayD().getTime() && todayD().getTime() <= st.end.getTime() && st.start.getTime() < todayD().getTime()) return tf('barIng', { name:name });
      return tf('barNow', { name:name });
    }
    return tf('barSoon', { name:name, d:String(st.days) });
  }
  function fmtRange(st){
    function f(d){ return d.getFullYear() + '.' + ('0' + (d.getMonth() + 1)).slice(-2) + '.' + ('0' + d.getDate()).slice(-2); }
    if(st.start.getTime() === st.end.getTime()) return f(st.start);
    var a = (st.start.getFullYear() === st.end.getFullYear()) ? (('0' + (st.start.getMonth() + 1)).slice(-2) + '.' + ('0' + st.start.getDate()).slice(-2)) : f(st.start);
    return a + ' – ' + f(st.end);
  }
  var curEvent = null;
  function ensureEventDom(){
    try{
      if(!el('v353EventBar')){
        var bar = document.createElement('div'); bar.id = 'v353EventBar'; bar.hidden = true;
        bar.setAttribute('role', 'region');
        bar.innerHTML = '<button type="button" class="v353evOpen" id="v353EvOpen"><span class="v353evTxt" id="v353EvTxt"></span></button>' +
          '<button type="button" class="v353evClose" id="v353EvClose" aria-label="' + esc(t('evtClose')) + '">✕</button>';
        document.body.appendChild(bar);
        el('v353EvOpen').addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){} openEventModal(); });
        el('v353EvClose').addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){} hideCurrentEvent(); });
      }
      if(!el('v353EventModal')){
        var md = document.createElement('div'); md.id = 'v353EventModal'; md.hidden = true;
        md.setAttribute('role', 'dialog'); md.setAttribute('aria-modal', 'true');
        md.innerHTML = '<div class="v353evCard" id="v353EvCard"></div>';
        document.body.appendChild(md);
        md.addEventListener('click', function(ev){ if(ev && ev.target === md) closeEventModal(); });
      }
      return true;
    }catch(e){ return false; }
  }
  function closeEventModal(){ try{ var md = el('v353EventModal'); if(md) md.hidden = true; }catch(e){} }
  function openEventModal(){
    try{
      if(!curEvent) return false;
      var md = el('v353EventModal'); var card = el('v353EvCard'); if(!md || !card) return false;
      var st = curEvent; var nmTxt = L(st.ev.name);
      var tag = st.stage === 'forecast' ? t('fcTag') : t('imTag');
      var h = '<div class="v353evTop"><span class="v353evIco" aria-hidden="true">' + esc(st.ev.icon) + '</span><div class="v353evH">' +
        '<span class="v353evTag' + (st.stage === 'forecast' ? '' : ' im') + '">' + esc(tag) + '</span>' +
        '<h3 class="v353evName" id="v353EvName">' + esc(nmTxt) + '</h3>' +
        '<p class="v353evDate">' + esc(fmtRange(st)) + '</p></div></div>' +
        '<p class="v353evTx">' + esc(t(st.ev.dKey)) + '</p>' +
        '<p class="v353evTip">' + esc(tf('fcTip', { name:nmTxt })) + '</p>' +
        '<div class="v353evBtns">' +
          '<button type="button" class="v353evBtn gold" id="v353EvAir">' + esc(t('airfareBtn')) + '</button>' +
          '<button type="button" class="v353evBtn" id="v353EvHide">' + esc(t('evtHide')) + '</button>' +
          '<button type="button" class="v353evBtn" id="v353EvClose2">' + esc(t('evtClose')) + '</button>' +
        '</div>';
      card.innerHTML = h;
      md.hidden = false;
      el('v353EvAir').addEventListener('click', function(){
        try{ closeEventModal(); if(window.jb347Flights && typeof window.jb347Flights.open === 'function') window.jb347Flights.open(); }catch(e){}
      });
      el('v353EvHide').addEventListener('click', function(){ hideCurrentEvent(); closeEventModal(); });
      el('v353EvClose2').addEventListener('click', function(){ closeEventModal(); });
      return true;
    }catch(e){ return false; }
  }
  function hideCurrentEvent(){
    try{
      if(!curEvent) return false;
      hideSet(curEvent.ev.id, isoD(curEvent.end));
      curEvent = null;
      var bar = el('v353EventBar'); if(bar) bar.hidden = true;
      try{ syncOverlayChrome(); }catch(eS){}
      try{ if(typeof window.v215Toast === 'function') window.v215Toast(t('evtHideDone')); else if(typeof window.toast === 'function') window.toast(t('evtHideDone')); }catch(e0){}
      return true;
    }catch(e){ return false; }
  }
  function paintEventBar(){
    try{
      if(!ensureEventDom()) return false;
      var bar = el('v353EventBar'); if(!bar) return false;
      var st = pickEvent(todayD());
      curEvent = st;
      if(!st){ bar.hidden = true; try{ syncOverlayChrome(); }catch(eO0){} return false; }
      var tx = barText(st);
      var txt = el('v353EvTxt');
      if(txt && txt.textContent !== ((st.ev.icon || '🎉') + ' ' + tx)) txt.textContent = (st.ev.icon || '🎉') + ' ' + tx;
      try{ bar.setAttribute('data-event', st.ev.id); bar.setAttribute('data-stage', st.stage); }catch(eA){}
      bar.hidden = false;
      try{ syncOverlayChrome(); }catch(eO){}
      return true;
    }catch(e){ return false; }
  }

  /* =====================================================================
     ⑤ v350 실기기 제보 — 안전 수정 3건
     ===================================================================== */
  /* (a) 핸즈프리 10초 무음 대기 — Kotlin 1.5초 펄스에서 v318.tick() 도 함께 (화면 꺼짐 JS 타이머 정지 우회) */
  function hookPulseTick(){
    try{
      if(typeof window.jb243EarPulse !== 'function' || window.jb243EarPulse.__v353wrap) return !!(window.jb243EarPulse && window.jb243EarPulse.__v353wrap);
      var orig = window.jb243EarPulse;
      var w = function(){
        var r = false;
        try{ r = orig.apply(this, arguments); }catch(e0){}
        try{ if(window.v318 && typeof window.v318.tick === 'function') window.v318.tick(); }catch(e1){}
        return r;
      };
      w.__v353wrap = true;
      window.jb243EarPulse = w;
      return true;
    }catch(e){ return false; }
  }
  /* (c) 국기·글자 엇갈림 — 화면에 보이는 라벨 글씨에서 국기를 읽는다 */
  var NAME_FLAG = null, NAME_FLAG_LANG = '';
  function flagCode(code){
    var c = String(code == null ? '' : code);
    if(!c || c === 'auto') return '🌐';
    try{ if(window.jb318 && typeof window.jb318.langInfo === 'function'){ var info = window.jb318.langInfo(c); if(info && info.fl) return String(info.fl); } }catch(e){}
    return '🌐';
  }
  function buildNameFlag(){
    var m = {};
    var codes = ['ko','en','ja','zh','zh-TW','th','vi','es','ru','fr','de','it','pt','id','ms','tl','ar','hi','tr','nl','pl','uk','cs','sk','hu','el','he','fa','bn','ne','si','ur','ta','te','mr','gu','kn','ml','pa','mn','km','lo','my','sv','no','da','fi','is','et','lv','lt','sw','am','km','lo','my'];
    var uiL = lang();
    var dn = null;
    try{ if(window.Intl && Intl.DisplayNames) dn = new Intl.DisplayNames([uiL], { type:'language' }); }catch(e){}
    for(var i = 0; i < codes.length; i++){
      var c = codes[i];
      var fl = flagCode(c);
      try{ if(window.jb318 && typeof window.jb318.langInfo === 'function'){ var info = window.jb318.langInfo(c); if(info && info.name) m[String(info.name).toLowerCase()] = fl; } }catch(e1){}
      if(dn){ try{ var nm2 = dn.of(c); if(nm2) m[String(nm2).toLowerCase()] = fl; }catch(e2){} }
    }
    return m;
  }
  function flagForLabel(label, fallbackCode){
    try{
      var tx = String(label == null ? '' : label).trim();
      if(!tx) return flagCode(fallbackCode);
      if(/^(자동|自動|自动|auto|อัตโนมัติ|tự động|autom)/i.test(tx)) return '🌐';
      var l = lang();
      if(!NAME_FLAG || NAME_FLAG_LANG !== l){ NAME_FLAG = buildNameFlag(); NAME_FLAG_LANG = l; }
      var f = NAME_FLAG[tx.toLowerCase()];
      if(f) return f;
      return flagCode(fallbackCode);
    }catch(e){ return flagCode(fallbackCode); }
  }
  /* (d) 핸즈프리 문장 중복 누적 — v221EarCommit 래퍼에서 연속 중복 구절 접기 + 1.5초 내 같은 문장 재커밋 차단 */
  var lastEarCommit = { t:'', at:0 };
  function normSpeech(s){ return String(s == null ? '' : s).replace(/\s+/g, ' ').trim(); }
  function collapseDupSpoken(t0){
    var s = normSpeech(t0);
    if(!s) return s;
    for(var guard = 0; guard < 4; guard++){
      var changed = false, n = s.length;
      for(var L = Math.floor(n / 2); L >= 3; L--){
        if(L > 80) continue;
        var p = s.slice(0, L).trim();
        if(p.length < 3) break;
        var rest = s.slice(L).replace(/^[\s,.;:!?~·\-]+/, '');
        if(rest.length < p.length) continue;
        if(rest.slice(0, p.length).toLowerCase() !== p.toLowerCase()) continue;
        var after = rest.slice(p.length);
        if(after !== '' && !/^[\s,.;:!?~·\-]/.test(after)) continue;
        if(after.trim() === '') s = p + after;
        else s = (p + ' ' + after.replace(/^[\s,.;:!?~·\-]+/, '')).trim();
        changed = true;
        break;
      }
      if(!changed) break;
    }
    return s;
  }
  /* v221EarCommit 은 index 의 클로저 안에 있어(window 프로퍼티 아님) 바깥에서 못 바꾼다.
     그래서 (1) 핸즈프리 커밋 경로에서 확정 문장을 넘겨받는 window.jb332EarDrop 을 감싸
     연속 중복 구절을 접고(정리한 문장은 window.jb221.earCommit 으로 다시 커밋), 1.5초 내 같은 문장 재커밋을 막는다.
     (2) 공개된 window.jb221.earCommit 도 접기만 통과시킨다. */
  var earDropBypass = null, earDropBypassAt = 0;
  function hookEarCommit(){
    try{
      var ok1 = true, ok2 = true;
      if(typeof window.jb332EarDrop === 'function' && !window.jb332EarDrop.__v353wrap){
        var orig = window.jb332EarDrop;
        var w = function(t){
          try{
            var raw = normSpeech(t);
            var ded = collapseDupSpoken(raw);
            var now = nowMs();
            if(earDropBypass !== null && (now - earDropBypassAt) < 500 && raw === earDropBypass){ earDropBypass = null; return orig.call(this, t); }
            if(ded && ded === lastEarCommit.t && (now - lastEarCommit.at) < 1500) return true;   /* 같은 문장 재커밋 차단 */
            if(ded !== raw){
              var drop = false;
              try{ drop = !!orig.call(this, ded); }catch(e0){ drop = false; }
              if(drop) return true;   /* 진짜 에코면 그대로 버림 */
              lastEarCommit = { t:ded, at:now };
              earDropBypass = ded; earDropBypassAt = now;
              try{
                setTimeout(function(){
                  try{ if(window.jb221 && typeof window.jb221.earCommit === 'function') window.jb221.earCommit(ded); }catch(e1){}
                }, 30);
                setTimeout(function(){ if(earDropBypass === ded && (nowMs() - earDropBypassAt) > 300) earDropBypass = null; }, 400);
              }catch(e2){}
              return true;   /* 원본(v221EarCommit)에는 중복 문장을 넘기지 않는다 */
            }
            if(ded) lastEarCommit = { t:ded, at:now };
            return orig.call(this, t);
          }catch(e3){ return orig.call(this, t); }
        };
        w.__v353wrap = true;
        window.jb332EarDrop = w;
        ok1 = true;
      } else ok1 = !!(window.jb332EarDrop && window.jb332EarDrop.__v353wrap);
      if(window.jb221 && typeof window.jb221.earCommit === 'function' && !window.jb221.earCommit.__v353wrap){
        var orig2 = window.jb221.earCommit;
        var w2 = function(text){
          try{ return orig2.call(this, collapseDupSpoken(text)); }catch(e0){ return orig2.call(this, text); }
        };
        w2.__v353wrap = true;
        window.jb221.earCommit = w2;
        ok2 = true;
      } else ok2 = !!(window.jb221 && window.jb221.earCommit && window.jb221.earCommit.__v353wrap);
      return !!(ok1 && ok2);
    }catch(e){ return false; }
  }

  /* =====================================================================
     🧩 v353 — 라이브·입국심사 단독 원터치 분리 + 하위 퀵앱 11개 이동
       · 입국심사( hubViewerBtn ) 하위 6개 → 출국준비서류( prep ) / 공항( air ) 그룹
       · 라이브( aiLiveBtn ) 하위 5개는 v347-quick-sheet.js 전체 도구의 '쇼핑·판독' 칸에 있다
       · 원본 V215_FANS(index.html) 는 수정하지 않고 런타임 배열만 옮긴다 (index 바이트 무변경)
     ===================================================================== */
  function moveFans(){
    try{
      if(window.__v353FansMoved) return true;
      var jb = window.jb215; if(!jb || !jb.fans || !jb.fans.length) return false;
      var fans = jb.fans;
      function idx(id){ for(var i = 0; i < fans.length; i++){ if(fans[i] && fans[i].id === id) return i; } return -1; }
      var iv = idx('hubViewerBtn'), il = idx('aiLiveBtn'), ip = idx('v205PrepFolder'), ia = idx('v210AirFolder');
      if(iv < 0 || il < 0 || ip < 0 || ia < 0) return false;
      var viewer = fans[iv], live = fans[il], prep = fans[ip], air = fans[ia];
      function pull(src, id){ var arr = src.items || []; for(var i = 0; i < arr.length; i++){ if(arr[i] && arr[i].id === id){ return arr.splice(i, 1)[0]; } } return null; }
      function push(dst, it){ if(!it) return; if(!dst.items) dst.items = []; for(var i = 0; i < dst.items.length; i++){ if(dst.items[i] && dst.items[i].id === it.id) return; } dst.items.push(it); }
      push(prep, pull(viewer, 'visa'));
      push(prep, pull(viewer, 'taxRefund'));
      push(prep, pull(viewer, 'customs'));
      push(prep, pull(viewer, 'vault'));
      push(air, pull(viewer, 'immStrict'));
      push(air, pull(viewer, 'taxiHotel'));
      if(live.items) live.items.length = 0;
      if(viewer.items) viewer.items.length = 0;
      window.__v353FansMoved = true;
      return true;
    }catch(e){ return false; }
  }

  /* =====================================================================
     초기화
     ===================================================================== */
  function applyLangAll(){
    try{ injectCss(); }catch(e0){}
    try{ buildSettingsAccordion(); }catch(e1){}
    try{ ensureRecentRow(); }catch(e2){}
    try{ paintEventBar(); }catch(e3){}
  }
  function init(){
    try{ injectCss(); }catch(e0){}
    try{ moveFans(); }catch(ef0){}
    try{ buildSettingsAccordion(); }catch(e1){}
    try{ hookSetModalObserver(); }catch(e2){}
    try{ hookSettingsOpen(); }catch(e3){}
    try{ hookSheetRecent(); }catch(e4){}
    try{ ensureRecentRow(); }catch(e5){}
    try{ ensureEventDom(); }catch(e6){}
    try{ paintEventBar(); }catch(e7){}
    try{ hookPulseTick(); }catch(e8){}
    try{ hookEarCommit(); }catch(e9){}
    try{ syncBattState(); }catch(e13){}
    try{ syncOverlayChrome(); }catch(e14){}
    try{
      if(document && document.addEventListener && !window.__v353LangWire){
        window.__v353LangWire = true;
        document.addEventListener('change', function(e){
          try{ if(e && e.target && e.target.id === 'uiLangSel'){ NAME_FLAG = null; setTimeout(applyLangAll, 420); } }catch(e0){}
        }, true);
      }
    }catch(e10){}
    /* 늦게 정의되는 전역(펄스·커밋·팬 데이터) 재시도 */
    try{
      var tries = 0;
      var iv = setInterval(function(){
        tries++;
        try{ moveFans(); }catch(ef1){}
        try{ hookPulseTick(); }catch(e0){}
        try{ hookEarCommit(); }catch(e1){}
        try{ if(!el('v353FreqBox') || !el('v353AccDiag')) buildSettingsAccordion(); }catch(e2){}
        try{ syncBattState(); }catch(e3){}
        try{ syncOverlayChrome(); }catch(e4){}
        if(tries > 20) clearInterval(iv);
      }, 800);
      /* 모달·화면 전환에 따른 구름 아이콘 숨김/위치 — 500ms 폴링 (값이 바뀔 때만 클래스 쓰기) */
      setInterval(function(){ try{ syncOverlayChrome(); }catch(e0){} try{ syncBattState(); }catch(e1){} }, 500);
    }catch(e11){}
    try{ setTimeout(paintEventBar, 1500); }catch(e12){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb353 = {
        version: VERSION,
        init: init, injectCss: injectCss, applyLang: applyLangAll,
        buildSettingsAccordion: buildSettingsAccordion,
        recent: { list: recentGet, push: recentPush, clear: function(){ recentSet([]); }, defaults: DEFAULT_RECENT.slice(), ensure: ensureRecentRow, run: runRecent },
        events: {
          list: EVENTS, pick: function(d){ return pickEvent(d || todayD()); }, stateOf: function(ev, d){ return stateOf(ev, d || todayD()); },
          current: function(){ return curEvent; }, refresh: paintEventBar, open: openEventModal, close: closeEventModal,
          hide: hideCurrentEvent, hideGet: hideGet, hideClear: hideClear,
          today: function(){ return isoD(todayD()); },
          setNow: function(ms){ try{ window.__jb353Now = (ms == null ? 0 : Number(ms)); }catch(e){} return nowMs(); },
          todayStr: function(){ return isoD(todayD()); }
        },
        flagForLabel: flagForLabel, flagCode: flagCode,
        collapseDupSpoken: collapseDupSpoken,
        moveFans: moveFans,
        T: T
      };
      /* v341 syncFlags 가 직접 부르는 전역 래퍼 */
      window.jb353FlagForLabel = flagForLabel;
    }
  }catch(eW){}
  try{
    if(typeof document !== 'undefined'){
      if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
      else init();
    }
  }catch(eI){}
})();
