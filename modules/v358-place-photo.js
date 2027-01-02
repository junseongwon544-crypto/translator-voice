/* =====================================================================
   v359 🏞️ GPS 기반 명소·지형 사진 카드 (modules/v358-place-photo.js)
   v367 (#41) 🖼️ 두 배너 분리 + 여러 장 크로스페이드
     · 자리: 여행 비서 홈(#v358PlaceTrip · TRAVEL VOICE 위) + 커뮤니티 홈(#v358PlaceComm · #v276Grid 아래)
     · v367 확정 컨셉 —
         여행 비서 = 주변 풍경·명소 사진 (Commons 지오서치 → Wikipedia → 기본 풍경)
         커뮤니티 = 현지 맛집 메뉴 사진 (좌표가 속한 음식권의 요리 사진 풀 · Wikimedia 고정 URL · 네트워크 요청 0)
       · v365까지는 두 배너가 하나의 idx·photos·front 를 같이 써서 "같은 사진 한 장" 으로 보이고
         회전도 첫 번째 보이는 상자(여행 비서)만 돌았다 → 박스마다 따로 노는 상태(box state)로 분리
       · 4~5초 크로스페이드(ROTATE_MS 4500) · 양쪽은 서로 다른 사진 집합(풍경 vs 음식)을
         반 박자(ROTATE_MS/2) 어긋난 위상으로 돌린다 · 최소 4장 후보를 항상 보장한다
       · 캐시 키 버전업 ':c2' (:c1·구버전 캐시 자동 무효화 · item.cv !== 2 이면 버림) · 24h TTL localStorage
     · 1순위(v359): Wikimedia Commons 파일 지오서치 (generator=geosearch · ggsnamespace=6 · ggsradius=10000 · ggslimit=30)
     · 2순위: Wikipedia GeoSearch 중 pageimage 있는 문서만 + 문서 설명 키워드(공원·호수·산·사찰·박물관·해변…) 통과분
     · 3순위: 기본 풍경 4종(산악·바다·도시·들판 · Wikimedia 고정 URL) · 이미지마저 실패하면 그라데이션
     · 캐시: 위치 좌표 해시 + 언어 + 소스 버전(':c2') · 24h TTL localStorage (jb358_place_cache_v1)
     · 실패 시 조용히 숨김(에러 토스트 X) · timeout 2.5초 · pointer-events / 터치 방해 0 · prefers-reduced-motion 존중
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
  var T = {
    kick:{ko:'📍 근처 명소', en:'📍 Nearby spot', ja:'📍 近くの名所', zh:'📍 附近景点', th:'📍 สถานที่ใกล้เคียง', vi:'📍 Điểm gần đây', es:'📍 Cerca de aquí', ru:'📍Место рядом'},
    foodKick:{ko:'현지 맛집 메뉴', en:'Local food menu', ja:'地元グルメのメニュー', zh:'当地美食菜单', th:'เมนูร้านเด็ดท้องถิ่น', vi:'Thực đơn quán ngon địa phương', es:'Menú local', ru:'Меню местной кухни'},
    tapMap:{ko:'탭하면 지도로 열려요', en:'Tap to open the map', ja:'タップで地図を開く', zh:'点按打开地图', th:'แตะเพื่อเปิดแผนที่', vi:'Chạm để mở bản đồ', es:'Toca para abrir el mapa', ru:'Нажмите, чтобы открыть карту'},
    nearSub:{ko:'{d} · 탭하면 지도로', en:'{d} · tap for map', ja:'{d} · タップで地図', zh:'{d} · 点按看地图', th:'{d} · แตะเพื่อดูแผนที่', vi:'{d} · chạm để xem bản đồ', es:'{d} · toca para ver el mapa', ru:'{d} · нажмите, чтобы открыть карту'},
    foodSub:{ko:'근처 맛집 메뉴 · 탭하면 주변 식당 지도', en:'Local menu · tap for nearby restaurants on the map', ja:'地元のメニュー · タップで周辺の飲食店地図', zh:'当地菜单 · 点按查看附近餐厅地图', th:'เมนูท้องถิ่น · แตะเพื่อดูแผนที่ร้านอาหารใกล้ๆ', vi:'Thực đơn địa phương · chạm để xem quán ăn gần đây trên bản đồ', es:'Menú local · toca para ver restaurantes cercanos en el mapa', ru:'Местное меню · коснитесь ближайших ресторанов на карте.'},
    fallbackName:{ko:'오늘의 풍경', en:'Scenery today', ja:'今日の風景', zh:'今日风景', th:'วิววันนี้', vi:'Phong cảnh hôm nay', es:'Paisaje de hoy', ru:'Пейзаж сегодня'},
    aria:{ko:'근처 명소 사진', en:'Photo of a nearby spot', ja:'近くの名所の写真', zh:'附近景点照片', th:'ภาพสถานที่ใกล้เคียง', vi:'Ảnh điểm gần đây', es:'Foto de un lugar cercano', ru:'Фотография близлежащего места'},
    foodAria:{ko:'현지 맛집 메뉴 사진', en:'Photo of local food', ja:'地元グルメの写真', zh:'当地美食照片', th:'ภาพอาหารท้องถิ่น', vi:'Ảnh món ăn địa phương', es:'Foto de comida local', ru:'Фото местной еды'}
  };
  function t(k, vars){
    var s = L(T[k] || {}) || k;
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }

  var LS_CACHE = 'jb358_place_cache_v1';
  var CACHE_VER = ':c2';   /* v367 (#41): 소스 버전 — v359~v366 캐시(':c1' · 1장짜리 photos)는 자동으로 안 쓰이게 된다 */
  var ITEM_CV = 2;         /* v367 (#41): item 구조 버전 — photos 가 2장 이상인 새 구조만 캐시에서 쓴다 */
  var TTL = 24 * 3600 * 1000;
  var FETCH_MS = 2500;
  var WIKI_LANGS = { ko:'ko', en:'en', ja:'ja', zh:'zh', th:'th', vi:'vi', es:'es', ru:'ru' };
  var COMMONS_API = 'https://commons.wikimedia.org/w/api.php';
  var COMMONS_RADIUS = 10000;
  var COMMONS_LIMIT = 30;
  /* 3순위 폴백 기본 풍경 4종 — Wikimedia Commons 고정 URL (CC · 키 불필요) */
  var FALLBACK = [
    { k:'mountain', url:'https://thumb.wikimedia.org/wikipedia/commons/thumb/a/ab/Barn_on_Mastl%C3%A9_mountain_Gherd%C3%ABina.jpg/960px-Barn_on_Mastl%C3%A9_mountain_Gherd%C3%ABina.jpg' },
    { k:'sea', url:'https://thumb.wikimedia.org/wikipedia/commons/thumb/8/8f/Malapascua_%28island%29%2C_Bounty_Beach_with_palms%2C_Philippines.jpg/960px-Malapascua_%28island%29%2C_Bounty_Beach_with_palms%2C_Philippines.jpg' },
    { k:'city', url:'https://thumb.wikimedia.org/wikipedia/commons/thumb/f/f4/Qu%C3%A9bec_city_at_night%2C_view_from_L%C3%A9vis_city.jpg/960px-Qu%C3%A9bec_city_at_night%2C_view_from_L%C3%A9vis_city.jpg' },
    { k:'field', url:'https://thumb.wikimedia.org/wikipedia/commons/thumb/1/10/Square_plot_of_a_green_paddy_field%2C_hut_and_karst_mountains_under_colorful_clouds_at_sunset%2C_Vang_Vieng%2C_Laos.jpg/960px-Square_plot_of_a_green_paddy_field%2C_hut_and_karst_mountains_under_colorful_clouds_at_sunset%2C_Vang_Vieng%2C_Laos.jpg' }
  ];
  var FOOD_DISH = {
    'Apple pie': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/2/2f/Apple_pie_14.jpg/960px-Apple_pie_14.jpg', n: 'Apple pie' },
    'Baguette': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/8/86/Baguettes%2C_Paris%2C_France_-_panoramio.jpg/960px-Baguettes%2C_Paris%2C_France_-_panoramio.jpg', n: 'Baguette' },
    'Bakso': { u: 'https://upload.wikimedia.org/wikipedia/commons/2/28/Bakso_mi_bihun.jpg', n: 'Bakso' },
    'Barbecue': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/0/00/Barbecued_meats.jpg/960px-Barbecued_meats.jpg', n: 'Barbecue' },
    'Beef noodle soup': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/9/9e/Lanzhou_La_Mian.jpg/960px-Lanzhou_La_Mian.jpg', n: 'Beef noodle soup' },
    'Bibimbap': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/4/44/Dolsot-bibimbap.jpg/960px-Dolsot-bibimbap.jpg', n: 'Bibimbap' },
    'Biryani': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/5/5a/%22Hyderabadi_Dum_Biryani%22.jpg/960px-%22Hyderabadi_Dum_Biryani%22.jpg', n: 'Biryani' },
    'Bratwurst': { u: 'https://upload.wikimedia.org/wikipedia/commons/b/b0/German_Bratw%C3%BCrste.jpg', n: 'Bratwurst' },
    'Bubble tea': { u: 'https://upload.wikimedia.org/wikipedia/commons/a/a2/Bubble_Tea.png', n: 'Bubble tea' },
    'Buffalo wing': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/5/51/Buffalo_wings-01.jpg/960px-Buffalo_wings-01.jpg', n: 'Buffalo wing' },
    'Bulgogi': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/c/ce/Bulgogi_2.jpg/960px-Bulgogi_2.jpg', n: 'Bulgogi' },
    'Burrito': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/6/60/Burrito.JPG/960px-Burrito.JPG', n: 'Burrito' },
    'Butter chicken': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/4/41/Butter_Chicken_%26_Butter_Naan_-_Home_-_Chandigarh_-_India_-_0006.jpg/960px-Butter_Chicken_%26_Butter_Naan_-_Home_-_Chandigarh_-_India_-_0006.jpg', n: 'Butter chicken' },
    'Bánh cuốn': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/b/b2/B%C3%A1nh_cu%E1%BB%91n_Thanh_Tr%C3%AC.jpg/960px-B%C3%A1nh_cu%E1%BB%91n_Thanh_Tr%C3%AC.jpg', n: 'Bánh cuốn' },
    'Bánh xèo': { u: 'https://upload.wikimedia.org/wikipedia/commons/5/59/Banh_Xeo_with_fish_sauce_and_vegetables.jpg', n: 'Bánh xèo' },
    'Bún chả': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/4/4d/B%C3%BAn_ch%E1%BA%A3_Vietnamese_food.jpg/960px-B%C3%BAn_ch%E1%BA%A3_Vietnamese_food.jpg', n: 'Bún chả' },
    'Carbonara': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/3/33/Espaguetis_carbonara.jpg/960px-Espaguetis_carbonara.jpg', n: 'Carbonara' },
    'Char siu': { u: 'https://upload.wikimedia.org/wikipedia/commons/9/95/Charsiu.jpg', n: 'Char siu' },
    'Churro': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/c/c6/Chocolate_con_churros_%2827343655726%29.jpg/960px-Chocolate_con_churros_%2827343655726%29.jpg', n: 'Churro' },
    'Clam chowder': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/6/69/Quail_07_bg_041506.jpg/960px-Quail_07_bg_041506.jpg', n: 'Clam chowder' },
    'Croissant': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/2/2a/Croissant-Petr_Kratochvil.jpg/960px-Croissant-Petr_Kratochvil.jpg', n: 'Croissant' },
    'Croquette': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/b/b4/Croquetas_Caseras_%287068664101%29.jpg/960px-Croquetas_Caseras_%287068664101%29.jpg', n: 'Croquette' },
    'Crêpe': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/0/09/Crepes_dsc07085.jpg/960px-Crepes_dsc07085.jpg', n: 'Crêpe' },
    'Curry': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/6/6f/Taj_Mahal_-_Lamb_Curry_Madras.jpg/960px-Taj_Mahal_-_Lamb_Curry_Madras.jpg', n: 'Curry' },
    'Currywurst': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/4/4d/20220430_currywurst.jpg/960px-20220430_currywurst.jpg', n: 'Currywurst' },
    'Dak-galbi': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/3/32/Korean_cuisine-Dakgalbi-01.jpg/960px-Korean_cuisine-Dakgalbi-01.jpg', n: 'Dak-galbi' },
    'Dim sum': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/8/81/Chinese_DimSum_%289023590541%29.jpg/960px-Chinese_DimSum_%289023590541%29.jpg', n: 'Dim sum' },
    'Doughnut': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/a/a5/Glazed-Donut.jpg/960px-Glazed-Donut.jpg', n: 'Doughnut' },
    'Enchilada': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/e/ec/Enchilada_Rice_Beans.jpg/960px-Enchilada_Rice_Beans.jpg', n: 'Enchilada' },
    'Fish and chips': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/f/ff/Fish_and_chips_blackpool.jpg/960px-Fish_and_chips_blackpool.jpg', n: 'Fish and chips' },
    'Fried chicken': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/2/2c/Fried-Chicken-Set.jpg/960px-Fried-Chicken-Set.jpg', n: 'Fried chicken' },
    'Fried rice': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/c/c3/Koh_Mak%2C_Thailand%2C_Fried_rice_with_seafood%2C_Thai_fried_rice.jpg/960px-Koh_Mak%2C_Thailand%2C_Fried_rice_with_seafood%2C_Thai_fried_rice.jpg', n: 'Fried rice' },
    'Full breakfast': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/d/d2/Full_English_breakfast_%28cropped%29.jpg/960px-Full_English_breakfast_%28cropped%29.jpg', n: 'Full breakfast' },
    'Gado-gado': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/2/26/Gado_gado_jakarta.jpg/960px-Gado_gado_jakarta.jpg', n: 'Gado-gado' },
    'Gazpacho': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/9/99/Gazpacho_Malague%C3%B1o_con_su_%E2%80%9Cpica%C3%ADto%E2%80%9D_-_Moreno%2C_Playa_Burriana_%28cropped%29.jpg/960px-Gazpacho_Malague%C3%B1o_con_su_%E2%80%9Cpica%C3%ADto%E2%80%9D_-_Moreno%2C_Playa_Burriana_%28cropped%29.jpg', n: 'Gazpacho' },
    'Gelato': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/3/3a/Delicious_Gelato_on_display.jpg/960px-Delicious_Gelato_on_display.jpg', n: 'Gelato' },
    'Green curry': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/e/e5/Thai_green_chicken_curry_and_roti.jpg/960px-Thai_green_chicken_curry_and_roti.jpg', n: 'Green curry' },
    'Guacamole': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/6/64/Guacamole_IMGP1271.jpg/960px-Guacamole_IMGP1271.jpg', n: 'Guacamole' },
    'Gỏi cuốn': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/1/1a/Homemade_spring_rolls_%287010969349%29.jpg/960px-Homemade_spring_rolls_%287010969349%29.jpg', n: 'Gỏi cuốn' },
    'Hamburger': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/0/0b/RedDot_Burger.jpg/960px-RedDot_Burger.jpg', n: 'Hamburger' },
    'Hot pot': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/9/91/Hot_Pot.jpg/960px-Hot_Pot.jpg', n: 'Hot pot' },
    'Jiaozi': { u: 'https://upload.wikimedia.org/wikipedia/commons/8/88/%E5%8F%B0%E7%81%A3%E5%8D%97%E6%8A%95%E8%8D%89%E5%B1%AF%E6%B0%B4%E9%A4%83Nantou%2C_Taiwan_Caotun_dumplings.jpg', n: 'Jiaozi' },
    'Kebab': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/5/5b/Lula_kebab_2.jpg/960px-Lula_kebab_2.jpg', n: 'Kebab' },
    'Khao soi': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/c/cf/Khao_Soi_Northern_Thai_food_%E0%B8%82%E0%B9%89%E0%B8%B2%E0%B8%A7%E0%B8%8B%E0%B8%AD%E0%B8%A2_%E0%B8%9C%E0%B8%B1%E0%B8%81%E0%B8%94%E0%B8%AD%E0%B8%87.jpg/960px-Khao_Soi_Northern_Thai_food_%E0%B8%82%E0%B9%89%E0%B8%B2%E0%B8%A7%E0%B8%8B%E0%B8%AD%E0%B8%A2_%E0%B8%9C%E0%B8%B1%E0%B8%81%E0%B8%94%E0%B8%AD%E0%B8%87.jpg', n: 'Khao soi' },
    'Kimchi-jjigae': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/d/db/Korean_stew_dish_-_Kimchi-jjigae_Kimchi_Stew_2019_%2801%29.jpg/960px-Korean_stew_dish_-_Kimchi-jjigae_Kimchi_Stew_2019_%2801%29.jpg', n: 'Kimchi-jjigae' },
    'Kung Pao chicken': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/c/c2/Kung-pao-shanghai.jpg/960px-Kung-pao-shanghai.jpg', n: 'Kung Pao chicken' },
    'Lahmacun': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/c/c7/Lahmacun.jpg/960px-Lahmacun.jpg', n: 'Lahmacun' },
    'Lasagne': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/b/ba/Lasagne_-_stonesoup.jpg/960px-Lasagne_-_stonesoup.jpg', n: 'Lasagne' },
    'Lu rou fan': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/7/7e/Lurou_fan%28Taiwanese_cuisine%29.jpg/960px-Lurou_fan%28Taiwanese_cuisine%29.jpg', n: 'Lu rou fan' },
    'Macaron': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/1/11/VanillaMacaron.jpg/960px-VanillaMacaron.jpg', n: 'Macaron' },
    'Mango sticky rice': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/5/5d/Mango_sticy_rice_%283859549574%29.jpg/960px-Mango_sticy_rice_%283859549574%29.jpg', n: 'Mango sticky rice' },
    'Menemen': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/5/55/Menemen%2C_%C4%B0zmir%2C_Turkey.jpg/960px-Menemen%2C_%C4%B0zmir%2C_Turkey.jpg', n: 'Menemen' },
    'Mì Quảng': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/5/57/M%C3%AC_Qu%E1%BA%A3ng%2C_Da_Nang%2C_Vietnam.jpg/960px-M%C3%AC_Qu%E1%BA%A3ng%2C_Da_Nang%2C_Vietnam.jpg', n: 'Mì Quảng' },
    'Naengmyeon': { u: 'https://upload.wikimedia.org/wikipedia/commons/5/58/Naengmyeon_%28cold_noodles%29.jpg', n: 'Naengmyeon' },
    'Nasi goreng': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/c/c7/Nasi_Goreng_Kampung_%2811967588375%29.jpg/960px-Nasi_Goreng_Kampung_%2811967588375%29.jpg', n: 'Nasi goreng' },
    'Noodle soup': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/5/5e/Nabeyaku_ramen_%28cropped%29.jpg/960px-Nabeyaku_ramen_%28cropped%29.jpg', n: 'Noodle soup' },
    'Okonomiyaki': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/5/59/Okonomiyaki_001.jpg/960px-Okonomiyaki_001.jpg', n: 'Okonomiyaki' },
    'Oyster omelette': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/e/ef/Billyfoodoysteromelette.jpg/960px-Billyfoodoysteromelette.jpg', n: 'Oyster omelette' },
    'Pad thai': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/3/39/Phat_Thai_kung_Chang_Khien_street_stall.jpg/960px-Phat_Thai_kung_Chang_Khien_street_stall.jpg', n: 'Pad thai' },
    'Paella': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/e/ed/01_Paella_Valenciana_original.jpg/960px-01_Paella_Valenciana_original.jpg', n: 'Paella' },
    'Pasta': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/3/3f/%28Pasta%29_by_David_Adam_Kess_%28pic.2%29.jpg/960px-%28Pasta%29_by_David_Adam_Kess_%28pic.2%29.jpg', n: 'Pasta' },
    'Peking duck': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/8/81/Peking_Duck%2C_2014_%2802%29.jpg/960px-Peking_Duck%2C_2014_%2802%29.jpg', n: 'Peking duck' },
    'Pho': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/5/52/Bowl_of_Meatball_pho.jpg/960px-Bowl_of_Meatball_pho.jpg', n: 'Pho' },
    'Pizza': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/9/91/Pizza-3007395.jpg/960px-Pizza-3007395.jpg', n: 'Pizza' },
    'Pretzel': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/3/30/BrezelnSalz02_%28cropped%29.JPG/960px-BrezelnSalz02_%28cropped%29.JPG', n: 'Pretzel' },
    'Quiche': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/2/29/Quiche.jpg/960px-Quiche.jpg', n: 'Quiche' },
    'Ramen': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/c/c3/Shoyu_Ramen%EF%BC%88Tokyo_Ramen%EF%BC%89_-_01.jpg/960px-Shoyu_Ramen%EF%BC%88Tokyo_Ramen%EF%BC%89_-_01.jpg', n: 'Ramen' },
    'Ratatouille': { u: 'https://upload.wikimedia.org/wikipedia/commons/3/37/Ratatouille_home_cooked.jpg', n: 'Ratatouille' },
    'Rendang': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/7/70/Rendang_daging_sapi_asli_Padang.JPG/960px-Rendang_daging_sapi_asli_Padang.JPG', n: 'Rendang' },
    'Risotto': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/a/a5/Risotto_with_speck_and_goat_cheese_%286101067436%29.jpg/960px-Risotto_with_speck_and_goat_cheese_%286101067436%29.jpg', n: 'Risotto' },
    'Samgyeopsal': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/7/77/Samgyeopsal-gui.jpg/960px-Samgyeopsal-gui.jpg', n: 'Samgyeopsal' },
    'Samosa': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/c/c4/Samosas%2C_snack_food_at_Wikipedia%27s_16th_Birthday_celebration_in_Chittagong_%2801%29.jpg/960px-Samosas%2C_snack_food_at_Wikipedia%27s_16th_Birthday_celebration_in_Chittagong_%2801%29.jpg', n: 'Samosa' },
    'Satay': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/2/24/Sate_Udang.JPG/960px-Sate_Udang.JPG', n: 'Satay' },
    'Schnitzel': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/2/22/Breitenlesau_Krug_Br%C3%A4u_Schnitzel.JPG/960px-Breitenlesau_Krug_Br%C3%A4u_Schnitzel.JPG', n: 'Schnitzel' },
    'Scone': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/2/2a/Scone_varieties.jpg/960px-Scone_varieties.jpg', n: 'Scone' },
    'Simit': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/0/07/Simit-2x.JPG/960px-Simit-2x.JPG', n: 'Simit' },
    'Som tam': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/3/34/2013_Tam_Lao.jpg/960px-2013_Tam_Lao.jpg', n: 'Som tam' },
    'Spanish omelette': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/4/49/Tortilla_de_patata_-_San_Sebasti%C3%A1n.jpg/960px-Tortilla_de_patata_-_San_Sebasti%C3%A1n.jpg', n: 'Spanish omelette' },
    'Spring roll': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/1/1e/Spring_Rolls_%283357696061%29.jpg/960px-Spring_Rolls_%283357696061%29.jpg', n: 'Spring roll' },
    'Street food': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/a/a7/StreetfoodNY.jpg/960px-StreetfoodNY.jpg', n: 'Street food' },
    'Sushi': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/6/60/Sushi_platter.jpg/960px-Sushi_platter.jpg', n: 'Sushi' },
    'Taco': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/7/73/001_Tacos_de_carnitas%2C_carne_asada_y_al_pastor.jpg/960px-001_Tacos_de_carnitas%2C_carne_asada_y_al_pastor.jpg', n: 'Taco' },
    'Takoyaki': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/5/5c/%E3%82%BD%E3%83%BC%E3%82%B9%E3%81%A8%E3%83%9D%E3%83%B3%E9%85%A2%E3%81%AE%E3%81%9F%E3%81%93%E7%84%BC%E3%81%8D.jpg/960px-%E3%82%BD%E3%83%BC%E3%82%B9%E3%81%A8%E3%83%9D%E3%83%B3%E9%85%A2%E3%81%AE%E3%81%9F%E3%81%93%E7%84%BC%E3%81%8D.jpg', n: 'Takoyaki' },
    'Tapas': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/4/46/TapasenBarcelona.JPG/960px-TapasenBarcelona.JPG', n: 'Tapas' },
    'Tempura': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/2/2e/Tempura_01.jpg/960px-Tempura_01.jpg', n: 'Tempura' },
    'Tiramisu': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/5/58/Tiramisu_-_Raffaele_Diomede.jpg/960px-Tiramisu_-_Raffaele_Diomede.jpg', n: 'Tiramisu' },
    'Tom yum': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/e/e8/Tom_yam_kung_maenam.jpg/960px-Tom_yam_kung_maenam.jpg', n: 'Tom yum' },
    'Tonkatsu': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/9/93/%22Amai-Yuwaku%22_Special_Loin_Pork_Cutlet1.jpg/960px-%22Amai-Yuwaku%22_Special_Loin_Pork_Cutlet1.jpg', n: 'Tonkatsu' },
    'Tteok-bokki': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/4/4d/Tteokbokki.JPG/960px-Tteokbokki.JPG', n: 'Tteok-bokki' },
    'Turkish delight': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/b/bc/TurkishDelightDisplay.jpg/960px-TurkishDelightDisplay.jpg', n: 'Turkish delight' },
    'Udon': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/9/94/%E9%B6%8F%E5%A4%A9%E3%81%AE%E3%81%86%E3%81%A9%E3%82%93.jpg/960px-%E9%B6%8F%E5%A4%A9%E3%81%AE%E3%81%86%E3%81%A9%E3%82%93.jpg', n: 'Udon' },
    'Xiaolongbao': { u: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/3/3a/A_Xiaolongbao_from_The_Modern_Shanghai.jpg/960px-A_Xiaolongbao_from_The_Modern_Shanghai.jpg', n: 'Xiaolongbao' },
  };
  /* v367 (#41) 현지 음식권 — 좌표가 이 상자 안이면 그 나라·지역 메뉴 사진을 보여 준다 (위에서부터 먼저 맞는 것 · 마지막 world 는 기본값) */
  var FOOD_REGIONS = [
    { k:'kr', la:[33.0, 38.9], lo:[124.0, 132.6], dishes:['Bibimbap', 'Kimchi-jjigae', 'Tteok-bokki', 'Samgyeopsal', 'Dak-galbi', 'Naengmyeon', 'Bulgogi'] },
    { k:'jp', la:[24.0, 46.0], lo:[122.5, 154.0], dishes:['Ramen', 'Sushi', 'Tempura', 'Takoyaki', 'Okonomiyaki', 'Udon', 'Tonkatsu'] },
    { k:'th', la:[5.0, 20.5], lo:[97.0, 106.0], dishes:['Pad thai', 'Tom yum', 'Som tam', 'Green curry', 'Mango sticky rice', 'Khao soi'] },
    { k:'vn', la:[8.0, 23.5], lo:[102.0, 110.0], dishes:['Pho', 'Bún chả', 'Gỏi cuốn', 'Bánh xèo', 'Bánh cuốn', 'Mì Quảng'] },
    { k:'hk', la:[22.1, 22.6], lo:[113.8, 114.5], dishes:['Dim sum', 'Char siu', 'Bubble tea', 'Fried rice', 'Beef noodle soup'] },
    { k:'tw', la:[21.5, 25.5], lo:[119.5, 122.5], dishes:['Beef noodle soup', 'Bubble tea', 'Lu rou fan', 'Oyster omelette', 'Xiaolongbao'] },
    { k:'cn', la:[18.0, 54.0], lo:[73.0, 135.0], dishes:['Dim sum', 'Xiaolongbao', 'Hot pot', 'Kung Pao chicken', 'Peking duck', 'Jiaozi', 'Fried rice'] },
    { k:'id', la:[-11.0, 6.0], lo:[95.0, 141.0], dishes:['Nasi goreng', 'Satay', 'Rendang', 'Gado-gado', 'Bakso'] },
    { k:'in', la:[6.0, 36.0], lo:[68.0, 98.0], dishes:['Biryani', 'Butter chicken', 'Samosa', 'Curry', 'Nasi goreng'] },
    { k:'tr', la:[35.0, 43.0], lo:[25.0, 45.0], dishes:['Kebab', 'Lahmacun', 'Menemen', 'Turkish delight', 'Simit'] },
    { k:'es', la:[35.0, 44.5], lo:[-10.0, 4.5], dishes:['Paella', 'Tapas', 'Churro', 'Spanish omelette', 'Gazpacho', 'Croquette'] },
    { k:'it', la:[36.0, 48.0], lo:[6.0, 19.0], dishes:['Pizza', 'Pasta', 'Risotto', 'Tiramisu', 'Gelato', 'Lasagne', 'Carbonara'] },
    { k:'fr', la:[41.0, 52.0], lo:[-6.0, 10.0], dishes:['Croissant', 'Crêpe', 'Baguette', 'Macaron', 'Ratatouille', 'Quiche'] },
    { k:'de', la:[47.0, 56.0], lo:[5.0, 16.0], dishes:['Bratwurst', 'Pretzel', 'Schnitzel', 'Currywurst'] },
    { k:'uk', la:[49.0, 61.0], lo:[-9.0, 2.5], dishes:['Fish and chips', 'Scone', 'Full breakfast', 'Curry'] },
    { k:'us', la:[24.0, 50.0], lo:[-125.0, -66.0], dishes:['Hamburger', 'Barbecue', 'Doughnut', 'Clam chowder', 'Fried chicken', 'Apple pie', 'Buffalo wing'] },
    { k:'mx', la:[14.0, 33.0], lo:[-118.0, -86.0], dishes:['Taco', 'Burrito', 'Guacamole', 'Enchilada'] },
    { k:'world', la:[-90.0, 90.0], lo:[-180.0, 180.0], dishes:['Fried rice', 'Noodle soup', 'Curry', 'Spring roll', 'Street food', 'Hamburger', 'Pizza', 'Sushi'] },
  ];
  var ROTATE_MS = 4500;    /* v367 (#41): 4~5초 크로스페이드 (v365 6초 → 4.5초) */
  var MIN_PHOTOS = 4;      /* v367 (#41): 후보 최소 4장 보장 */
  var BOX_IDS = ['v358PlaceTrip', 'v358PlaceComm'];

  /* v367 (#41): 배너(박스)마다 따로 노는 상태 — idx·photos·front·rotBusy·failed·rotTimer 를 공유하지 않는다 */
  function newBox(id, kind){
    return { id:id, kind:kind, item:null, photos:[], idx:0, front:'a', rotBusy:false, failed:{}, rotTimer:0, hidden:true, started:false };
  }
  var BOX_TRIP = newBox('v358PlaceTrip', 'scenery');
  var BOX_COMM = newBox('v358PlaceComm', 'food');
  function boxById(id){ return (id === 'v358PlaceComm') ? BOX_COMM : BOX_TRIP; }
  function boxes(){ return [BOX_TRIP, BOX_COMM]; }
  function stOf(box){
    try{
      if(!box) return null;
      if(box.id === 'v358PlaceComm') return BOX_COMM;
      if(box.id === 'v358PlaceTrip') return BOX_TRIP;
      if(box.getAttribute && box.getAttribute('data-v358-place') === 'v358PlaceComm') return BOX_COMM;
    }catch(e){}
    return BOX_TRIP;
  }
  /* 호환: state() 는 여행 비서(풍경) 박스 상태를 돌려준다 (v365 테스트가 state().idx 를 본다) */
  function STATE(){ return BOX_TRIP; }

  /* ---------- 후보 사진 정리 ---------- */
  function photosOf(item){
    var out = [];
    var ps = (item && item.photos && item.photos.length) ? item.photos : null;
    if(ps){
      for(var i = 0; i < ps.length; i++){ if(ps[i] && ps[i].thumb) out.push(ps[i]); }
    }
    if(!out.length && item && item.thumb && item.src !== 'gradient') out.push({ thumb:item.thumb, name:item.name || '', lat:item.lat, lon:item.lon });
    return out;
  }
  function dedupePhotos(list){
    var out = [], seen = {};
    for(var i = 0; i < (list || []).length; i++){
      var p = list[i]; if(!p || !p.thumb) continue;
      var key = String(p.thumb).split('/').pop().split('?')[0];
      if(seen[key]) continue; seen[key] = 1;
      out.push(p);
    }
    return out;
  }
  /* v367 (#41): 풍경 후보가 4장보다 적으면 기본 풍경 4종으로 채운다 (seed 로 순서를 섞어 같은 사진이 늘 앞에 오지 않게) */
  function padScenery(item, seed){
    if(!item) return item;
    if(item.src === 'food' || item.src === 'gradient') return item;
    var ph = dedupePhotos(photosOf(item));
    seed = Math.abs(Math.floor(Number(seed) || 0));
    var have = {}; for(var a = 0; a < ph.length; a++) have[String(ph[a].thumb)] = 1;
    for(var i = 0; i < FALLBACK.length && ph.length < MIN_PHOTOS; i++){
      var fx = FALLBACK[(seed + i) % FALLBACK.length];
      if(fx && fx.url && !have[fx.url]){ have[fx.url] = 1; ph.push({ thumb:fx.url, name:item.name || t('fallbackName'), pad:1 }); }
    }
    if(ph.length >= MIN_PHOTOS) item.photos = ph;
    else if(ph.length) item.photos = ph;
    if(ph.length) item.thumb = ph[0].thumb;
    item.cv = ITEM_CV;
    return item;
  }
  function prefersReduced(){ try{ return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches); }catch(e){ return false; } }

  function ensureCss(){
    try{
      if(el('v358PlaceCss')) return;
      var st = document.createElement('style'); st.id = 'v358PlaceCss';
      st.textContent =
        '.v358Place{position:relative;margin:10px 0 12px;border-radius:20px;overflow:hidden;box-shadow:0 8px 22px rgba(15,23,42,.16);isolation:isolate}' +
        'html[data-theme=\"dark\"] .v358Place{box-shadow:0 10px 26px rgba(0,0,0,.5),inset 0 0 0 1px rgba(245,197,66,.28)}' +
        '.v358Place[hidden]{display:none !important}' +
        '.v358PlaceBtn{position:relative;display:block;width:100%;height:132px;padding:0;margin:0;border:0;border-radius:20px;overflow:hidden;background:#1b2029;color:#fff;font-family:inherit;text-align:left;cursor:pointer;-webkit-tap-highlight-color:transparent;touch-action:manipulation}' +
        '.v358PlaceBtn:active{filter:brightness(.94)}' +
        '.v358PlaceImg,.v358PlaceImgB{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block;opacity:0;transition:opacity .9s ease,transform .5s ease;transform:scale(1.02)}' +
        '.v358PlaceImg.on,.v358PlaceImgB.on{opacity:1}' +
        '.v358PlaceBtn:active .v358PlaceImg.on,.v358PlaceBtn:active .v358PlaceImgB.on{transform:scale(1.06)}' +
        '@media (prefers-reduced-motion: reduce){.v358PlaceImg,.v358PlaceImgB{transition:none !important;transform:none !important}}' +
        '.v358PlaceShade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,10,18,.02) 0%,rgba(6,10,18,.10) 60%,rgba(6,10,18,.30) 100%);pointer-events:none}' +
        'html[data-theme=\"dark\"] .v358PlaceShade{background:linear-gradient(180deg,rgba(4,6,12,.04) 0%,rgba(4,6,12,.14) 62%,rgba(4,6,12,.36) 100%)}' +
        /* v365 (#19): 사진 위 글씨 전면 제거 — 요소는 호환용으로 남기고 보이지만 않는다 */
        '.v358PlaceTx{display:none !important}' +
        '.v358PlaceKick{font-size:10.5px;font-weight:900;letter-spacing:.2px;color:#fde68a}' +
        'html[data-theme=\"light\"] .v358PlaceKick{color:#fef3c7}' +
        '.v358PlaceName{font-size:16.5px;font-weight:900;line-height:1.22;color:#fff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v358PlaceSub{font-size:11px;font-weight:800;line-height:1.3;color:rgba(255,255,255,.86);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v358Place.noimg .v358PlaceImg,.v358Place.noimg .v358PlaceImgB{display:none}' +
        '.v358Place.noimg[data-ftype=\"mountain\"] .v358PlaceBtn{background:linear-gradient(135deg,#2b3a55 0%,#5b6f8c 55%,#c9b18a 100%)}' +
        '.v358Place.noimg[data-ftype=\"sea\"] .v358PlaceBtn{background:linear-gradient(135deg,#0b4f6c 0%,#1a7f9e 55%,#7fd3d9 100%)}' +
        '.v358Place.noimg[data-ftype=\"city\"] .v358PlaceBtn{background:linear-gradient(135deg,#1a1a2e 0%,#3a2e5c 55%,#e0a458 100%)}' +
        '.v358Place.noimg[data-ftype=\"field\"] .v358PlaceBtn{background:linear-gradient(135deg,#204d2f 0%,#4f8a4f 55%,#c9d67a 100%)}' +
        '.v358Place.noimg[data-ftype=\"food\"] .v358PlaceBtn{background:linear-gradient(135deg,#6b2a12 0%,#c2571f 55%,#f2c14e 100%)}' +
        '@media (max-width:360px){.v358PlaceBtn{height:118px}.v358PlaceName{font-size:15.5px}}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* ---------- DOM ---------- */
  function bannerHtml(id){
    return '<button type=\"button\" class=\"v358PlaceBtn\" aria-label=\"' + esc(t('aria')) + '\">' +
      '<img class=\"v358PlaceImg v358PlaceImgA\" alt=\"\" decoding=\"async\" referrerpolicy=\"no-referrer\">' +
      '<img class=\"v358PlaceImgB\" alt=\"\" decoding=\"async\" referrerpolicy=\"no-referrer\" aria-hidden=\"true\">' +
      '<span class=\"v358PlaceShade\" aria-hidden=\"true\"></span>' +
      '<span class=\"v358PlaceTx\"><span class=\"v358PlaceKick\"></span><span class=\"v358PlaceName\"></span><span class=\"v358PlaceSub\"></span></span>' +
    '</button>';
  }
  function ensureBanner(id, anchorId, before){
    try{
      var existing = el(id); if(existing) return existing;
      if(typeof document === 'undefined' || !document.body) return null;
      ensureCss();
      var anchor = el(anchorId); if(!anchor || !anchor.parentNode) return null;
      var d = document.createElement('div'); d.id = id; d.className = 'v358Place'; d.setAttribute('data-v358-place', id);
      d.setAttribute('data-v367-kind', (id === 'v358PlaceComm') ? 'food' : 'scenery');
      d.innerHTML = bannerHtml(id);
      if(before) anchor.parentNode.insertBefore(d, anchor); else anchor.parentNode.insertBefore(d, anchor.nextSibling);
      var btn = d.querySelector('.v358PlaceBtn');
      if(btn) btn.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){} openPlace(id); });
      var img = d.querySelector('.v358PlaceImg');
      if(img) img.addEventListener('error', function(){ try{ onImgError(d); }catch(e1){} });
      var imgB = d.querySelector('.v358PlaceImgB');
      if(imgB) imgB.addEventListener('error', function(){ try{ STATE_B_error(d); }catch(e1){} });
      return d;
    }catch(e){ return null; }
  }
  function ensureBanners(){
    /* 여행 비서 홈: #aiTripRow3 아래 · #v210AiFooter(🐝 TRAVEL VOICE) 위 */
    ensureBanner('v358PlaceTrip', 'v210AiFooter', true);
    /* 커뮤니티 홈: #v276Grid 바로 아래 빈 공간 */
    ensureBanner('v358PlaceComm', 'v276Grid', false);
  }
  function imgA(box){ return box ? box.querySelector('.v358PlaceImgA') : null; }
  function imgB(box){ return box ? box.querySelector('.v358PlaceImgB') : null; }

  /* v367 (#41): 박스별 오류 처리 — 그 박스 상태만 만진다 */
  function STATE_B_error(box){ var S = stOf(box); if(S) S.rotBusy = false; try{ var b = imgB(box); if(b){ b.removeAttribute('src'); b.classList.remove('on'); } }catch(e){} }
  function firstOkIdx(S, from){
    var ph = (S && S.photos) || [];
    if(!ph.length) return -1;
    var start = ((Number(from) || 0) % ph.length + ph.length) % ph.length;
    for(var k = 0; k < ph.length; k++){
      var i = (start + k) % ph.length;
      var u = ph[i] && ph[i].thumb;
      if(u && !S.failed[u]) return i;
    }
    return -1;
  }
  function onImgError(box){
    try{
      if(!box) return;
      var S = stOf(box); if(!S) return;
      /* v365 (#19): 깨진 사진 — 같은 사진을 다시 걸지 않고(실패 목록) 다음 후보로만 넘긴다 · 남은 후보가 없으면 그라데이션 폴백 */
      var ph = S.photos || [];
      var curUrl = (ph[S.idx] && ph[S.idx].thumb) || '';
      if(curUrl) S.failed[curUrl] = 1;
      var nxt = firstOkIdx(S, (S.idx || 0) + 1);
      if(nxt >= 0){ if(showPhoto(box, nxt, true)) return; }
      stopRotate(S.id);
      box.classList.add('noimg');
      var it = S.item || {};
      box.setAttribute('data-ftype', it.src === 'food' ? 'food' : (it.ftype || 'mountain'));
      var a = imgA(box); if(a){ a.classList.remove('on'); a.removeAttribute('src'); }
      var b = imgB(box); if(b){ b.classList.remove('on'); b.removeAttribute('src'); }
    }catch(e){}
  }
  /* v367 (#41): 지정 사진을 앞판에 바로(instant) 또는 뒤판에서 크로스페이드로 바꾼다 — box 의 상태만 쓴다 */
  function showPhoto(box, idx, instant){
    try{
      var S = stOf(box); if(!S) return false;
      var ph = S.photos || []; if(!ph.length) return false;
      idx = ((idx % ph.length) + ph.length) % ph.length;
      var url = ph[idx] && ph[idx].thumb; if(!url) return false;
      var a = imgA(box), b = imgB(box); if(!a || !b) return false;
      if(instant){
        if(a.getAttribute('src') !== url) a.src = url;
        a.classList.add('on'); b.classList.remove('on');
        try{ b.removeAttribute('src'); }catch(e0){}
        S.front = 'a'; S.idx = idx; S.rotBusy = false;
        return true;
      }
      var frontEl = (S.front === 'b') ? b : a;
      var backEl = (S.front === 'b') ? a : b;
      var backKey = (S.front === 'b') ? 'a' : 'b';
      S.rotBusy = true;
      backEl.onload = function(){
        try{
          backEl.onload = null; backEl.onerror = null;
          backEl.classList.add('on'); frontEl.classList.remove('on');
          S.front = backKey; S.rotBusy = false; S.idx = idx;
          try{ window.setTimeout(function(){ try{ if((S.front === 'b' ? b : a) !== frontEl) frontEl.removeAttribute('src'); }catch(eP){} }, 1100); }catch(eT){}
        }catch(e1){ S.rotBusy = false; }
      };
      backEl.onerror = function(){
        try{ backEl.onerror = null; backEl.onload = null; backEl.removeAttribute('src'); backEl.classList.remove('on'); }catch(e0){}
        S.rotBusy = false;
        S.failed[url] = 1;
        /* 깨진 사진은 건너뛰고 아직 안 깨진 다음 사진만 시도 */
        var nx = firstOkIdx(S, idx + 1);
        if(nx >= 0 && nx !== idx){ S.idx = nx; showPhoto(box, nx, false); return; }
        /* 남은 사진이 없으면 그라데이션 폴백 */
        stopRotate(S.id);
        box.classList.add('noimg');
        var it = S.item || {};
        box.setAttribute('data-ftype', it.src === 'food' ? 'food' : (it.ftype || 'mountain'));
        var a2 = imgA(box); if(a2){ a2.classList.remove('on'); a2.removeAttribute('src'); }
        var b2 = imgB(box); if(b2){ b2.classList.remove('on'); b2.removeAttribute('src'); }
      };
      backEl.src = url;
      return true;
    }catch(e){ var S2 = stOf(box); if(S2) S2.rotBusy = false; return false; }
  }
  function stopRotate(id){
    try{
      var list = id ? [boxById(id)] : boxes();
      for(var i = 0; i < list.length; i++){
        var S = list[i];
        if(S && S.rotTimer){ clearTimeout(S.rotTimer); S.rotTimer = 0; }
      }
    }catch(e){}
  }
  function tickRotate(id){
    var S = boxById(id); if(!S || !S.item) return false;
    if(S.hidden) return false;
    if(typeof document !== 'undefined' && document.hidden) return false;
    if(S.rotBusy) return false;
    var box = el(S.id); if(!box || box.hidden) return false;
    if(box.classList.contains('noimg')) return false;
    var ph = S.photos || []; if(ph.length < 2) return false;
    var pick = firstOkIdx(S, (S.idx || 0) + 1);
    if(pick < 0 || pick === S.idx) return false;
    S.idx = pick;
    return showPhoto(box, pick, false);
  }
  /* v367 (#41): 박스마다 자기 타이머 — 풍경(여행 비서)은 바로, 음식(커뮤니티)은 반 박자 늦게 돌아 서로 엇갈린다 */
  function startRotate(id, delay){
    try{
      var targets = id ? [boxById(id)] : boxes();
      for(var i = 0; i < targets.length; i++){
        var S = targets[i]; if(!S) continue;
        if(S.rotTimer){ clearTimeout(S.rotTimer); S.rotTimer = 0; }
        if(prefersReduced()) continue;
        if(!S.photos || S.photos.length < 2) continue;
        var d0 = Number(delay);
        if(!(d0 > 0)) d0 = (S.kind === 'food') ? Math.round(ROTATE_MS / 2) : 0;
        (function(Sx, wait){
          Sx.rotTimer = setTimeout(function(){
            Sx.rotTimer = 0;
            try{ tickRotate(Sx.id); }catch(e0){}
            if(Sx.photos && Sx.photos.length >= 2 && !prefersReduced()){
              (function tick(){ Sx.rotTimer = setTimeout(function(){ Sx.rotTimer = 0; try{ tickRotate(Sx.id); }catch(e1){} tick(); }, ROTATE_MS); })();
            }
          }, wait);
        })(S, d0);
      }
      return true;
    }catch(e){ return false; }
  }
  function paintBox(S){
    try{
      var box = el(S.id); if(!box) return;
      var it = S.item;
      var btn = box.querySelector('.v358PlaceBtn');
      if(S.hidden || !it){ box.hidden = true; return; }
      box.hidden = false;
      var kick = box.querySelector('.v358PlaceKick'), nm = box.querySelector('.v358PlaceName'), sub = box.querySelector('.v358PlaceSub'), a = imgA(box), b = imgB(box);
      var isFood = (it.src === 'food');
      if(kick) kick.textContent = isFood ? t('foodKick') : t('kick');
      if(nm) nm.textContent = it.name || '';
      if(sub) sub.textContent = it.sub || '';
      if(btn) btn.setAttribute('aria-label', (isFood ? t('foodAria') : t('aria')) + (it.name ? ' · ' + it.name : ''));
      box.setAttribute('data-v358-src', it.src || '');
      box.setAttribute('data-v367-kind', isFood ? 'food' : 'scenery');
      if(it.ftype) box.setAttribute('data-ftype', it.ftype); else if(isFood) box.setAttribute('data-ftype', 'food');
      box.setAttribute('data-v358-n', String((S.photos && S.photos.length) || 0));
      var firstIdx = firstOkIdx(S, S.idx || 0);
      if(firstIdx >= 0 && it.src !== 'gradient'){
        S.idx = firstIdx;
        var first = S.photos[firstIdx];
        box.classList.remove('noimg');
        if(a && a.getAttribute('src') !== first.thumb){ a.src = first.thumb; }
        if(a) a.classList.add('on');
        if(b){ b.classList.remove('on'); try{ b.removeAttribute('src'); }catch(eB){} }
        S.front = 'a'; S.rotBusy = false;
      } else {
        box.classList.add('noimg');
        if(a){ a.classList.remove('on'); a.removeAttribute('src'); }
        if(b){ b.classList.remove('on'); b.removeAttribute('src'); }
      }
    }catch(e){}
  }
  function paint(){
    try{
      var list = boxes();
      for(var i = 0; i < list.length; i++) paintBox(list[i]);
    }catch(e){}
  }

  /* ---------- 캐시 ---------- */
  function cacheRead(){
    try{ var o = JSON.parse(localStorage.getItem(LS_CACHE) || '{}'); return (o && typeof o === 'object') ? o : {}; }catch(e){ return {}; }
  }
  function cacheGet(key){
    try{
      var c = cacheRead(); var row = c[key];
      if(!row || !row.ts || (Date.now() - row.ts) >= TTL || !row.item) return null;
      /* v367 (#41): 예전(:c1) 캐시 item 은 photos 가 1장이거나 cv 가 없다 → 버리고 다시 받는다 */
      if(row.item.cv !== ITEM_CV) return null;
      if(!(row.item.photos && row.item.photos.length >= 2)) return null;
      return row.item;
    }catch(e){ return null; }
  }
  function cachePut(key, item){
    try{
      if(!key || !item) return;
      var c = cacheRead();
      try{ item.cv = ITEM_CV; }catch(eCv){}
      c[key] = { ts: Date.now(), item: item };
      var keys = Object.keys(c);
      if(keys.length > 16){ keys.sort(function(a, b){ return (c[a].ts || 0) - (c[b].ts || 0); }); for(var i = 0; i < keys.length - 16; i++) delete c[keys[i]]; }
      localStorage.setItem(LS_CACHE, JSON.stringify(c));
    }catch(e){}
  }
  function coordKey(lat, lon){ return Number(lat).toFixed(2) + ',' + Number(lon).toFixed(2) + ',' + lang(); }

  /* ---------- 거리 ---------- */
  function haversineM(lat1, lon1, lat2, lon2){
    var R = 6371000, toR = Math.PI / 180;
    var dLat = (lat2 - lat1) * toR, dLon = (lon2 - lon1) * toR;
    var a = Math.sin(dLat / 2) * Math.sin(dLat / 2) + Math.cos(lat1 * toR) * Math.cos(lat2 * toR) * Math.sin(dLon / 2) * Math.sin(dLon / 2);
    return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  }
  function distText(m){
    var n = Number(m) || 0; if(n <= 0) return '';
    if(n < 1000) return Math.round(n) + 'm';
    if(n >= 10000) return Math.round(n / 1000) + 'km';
    return (Math.round(n / 100) / 10) + 'km';
  }

  /* ---------- 현지 맛집 메뉴 사진 (커뮤니티 전용 · v367 #41) ---------- */
  function foodRegion(lat, lon){
    var la = Number(lat), lo = Number(lon);
    if(!isFinite(la) || !isFinite(lo)) return 'world';
    for(var i = 0; i < FOOD_REGIONS.length; i++){
      var r = FOOD_REGIONS[i];
      if(la >= r.la[0] && la <= r.la[1] && lo >= r.lo[0] && lo <= r.lo[1]) return r.k;
    }
    return 'world';
  }
  function foodPool(lat, lon){
    var k = foodRegion(lat, lon);
    for(var i = 0; i < FOOD_REGIONS.length; i++){ if(FOOD_REGIONS[i].k === k) return FOOD_REGIONS[i].dishes.slice(); }
    return FOOD_REGIONS[FOOD_REGIONS.length - 1].dishes.slice();
  }
  function foodPhotos(lat, lon){
    var list = foodPool(lat, lon), out = [], seen = {};
    function add(name){
      var d = FOOD_DISH[name]; if(!d || !d.u || seen[d.u]) return;
      seen[d.u] = 1; out.push({ thumb:d.u, name:d.n || name, food:1 });
    }
    for(var i = 0; i < list.length; i++) add(list[i]);
    /* 최소 4장 보장 — 모자라면 세계 음식 풀에서 채운다 */
    var wl = FOOD_REGIONS[FOOD_REGIONS.length - 1].dishes;
    for(var j = 0; j < wl.length && out.length < MIN_PHOTOS; j++) add(wl[j]);
    return out;
  }
  function foodItem(lat, lon){
    var ph = foodPhotos(lat, lon);
    if(!ph.length) return null;
    var seed = Math.abs(Math.round((Number(lat) || 0) * 100) + Math.round((Number(lon) || 0) * 100));
    var start = seed % ph.length;
    var ordered = ph.slice(start).concat(ph.slice(0, start));
    return {
      src:'food', kind:'food', ftype:'food', name: ordered[0].name, sub: t('foodSub'),
      thumb: ordered[0].thumb, lat: Number(lat) || 0, lon: Number(lon) || 0, dist: 0,
      region: foodRegion(lat, lon), photos: ordered, cv: ITEM_CV
    };
  }

  /* ---------- Wikimedia Commons 파일 지오서치 (v359 1순위) ---------- */
  /* 주의: generator=geosearch 는 목록형(list=geosearch)과 달리 파라미터 앞에 g 를 하나 더 붙인다(ggscoord/ggsradius/ggsnamespace/ggslimit) */
  function commonsUrl(lat, lon){
    return COMMONS_API + '?action=query&generator=geosearch' +
      '&ggscoord=' + encodeURIComponent(Number(lat).toFixed(5) + '|' + Number(lon).toFixed(5)) +
      '&ggsradius=' + COMMONS_RADIUS + '&ggsnamespace=6&ggslimit=' + COMMONS_LIMIT +
      '&prop=imageinfo|coordinates&iiprop=url|extmetadata' +
      '&iiextmetadatafilter=ImageDescription|ObjectName|Categories|GPSLatitude|GPSLongitude' +
      '&iiurlwidth=960&format=json&origin=*';
  }
  function fetchJson(url, ms){
    if(typeof fetch !== 'function') return Promise.reject(new Error('no-fetch'));
    var ac = null, to = null, opts = { method:'GET', headers:{ 'Accept':'application/json' } };
    try{ if(typeof AbortController === 'function'){ ac = new AbortController(); opts.signal = ac.signal; to = setTimeout(function(){ try{ ac.abort(); }catch(e0){} }, ms || FETCH_MS); } }catch(eA){}
    return fetch(url, opts).then(function(r){
      if(to) clearTimeout(to);
      if(!r || !r.ok) throw new Error('http');
      return r.json();
    }, function(err){ if(to) clearTimeout(to); throw err; });
  }
  function metaVal(em, key){
    try{ var o = em && em[key]; if(!o) return ''; return (typeof o === 'object') ? String(o.value || '') : String(o); }catch(e){ return ''; }
  }
  function cleanMeta(s){
    try{
      var x = String(s == null ? '' : s);
      x = x.replace(/<style[\s\S]*?<\/style>/gi, ' ').replace(/<[^>]*>/g, ' ');
      x = x.replace(/&nbsp;/gi, ' ').replace(/&quot;/g, '"').replace(/&#0*39;|&apos;|&#x27;/gi, "'")
           .replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
      x = x.replace(/&#(\d+);/g, function(m, d){ var n = Number(d); return (n > 31 && n < 65536) ? String.fromCharCode(n) : ' '; });
      x = x.replace(/\s+/g, ' ').trim();
      return x;
    }catch(e){ return ''; }
  }
  function cleanName(s, lg){
    var x = cleanMeta(s);
    if(!x) return '';
    x = x.replace(/^File:/i, '');
    x = x.replace(/\s*[-–—]\s*panoramio(\s*\(\d+\))?\s*$/i, '').trim();
    if(/\.(jpe?g|png|gif|webp|tiff?|svg)$/i.test(x)) x = x.replace(/\.[a-z0-9]+$/i, '').replace(/_/g, ' ');
    if(lg === 'ko' && /[가-힣]/.test(x)){
      /* 한글 이름 뒤에 붙은 영문 지명 꼬리("수성못 오리떼 Taegu Korea") 정리 */
      var trimmed = x.replace(/\s+(?:[A-Za-z][A-Za-z.'’(),-]*\s*)+$/, '').trim();
      if(trimmed) x = trimmed;
    }
    if(x.length > 48) x = x.slice(0, 46).replace(/\s+\S*$/, '') + '…';
    return x;
  }
  /* 제외 키워드 — 학교·역·관공서·아파트·병원·교회·주유소·가게·도로표지·집회 등 (영/한/일/중) */
  var EXCLUDE_RE = /\b(school|elementary|middle school|high school|university|college|campus|academy|station|subway|metro|stn|railway|railroad|platform|turnstile|ticket gate|office|city hall|apartment|apt|villa|officetel|condo|hospital|clinic|pharmacy|church|cathedral|chapel|gas station|gasoline|petrol|lpg|store|mart|shop|mall|market|hotel|motel|inn|resort|restaurant|cafe|coffee|bakery|convenience|road sign|traffic sign|street sign|signage|signpost|parking|toilet|restroom|bank|post office|police|fire station|protest|rally|demonstration|billboard|banner|bus stop|bus|taxi|construction|map|diagram|logo|flag|poster|screenshot|chart|document|manuscript|specimen|outcrop|geology|geological|fossil|stratum|stratigraphy|micrograph|thin section)\b/i;
  var EXCLUDE_WORDS = [
    '초등학교','중학교','고등학교','대학교','학교','병원','의원','약국','교회','성당','대성당','아파트','빌라','주유소','편의점','마트','상점','가게','호텔','여관','모텔','식당','카페','커피','베이커리','주차장','표지판','안내판','이정표','안내도','현수막','집회','시위','시청','구청','주민센터','우체국','은행','경찰서','소방서','정류장','역명판','승강장','개찰구','지하철','전철','기차역','산후조리원','공사','리조트',
    '学校','小学校','中学校','高等学校','大学','駅','病院','教会','コンビニ','ホテル','ガソリンスタンド','駐車場','標識',
    '學校','中學','大學','車站','醫院','教堂','酒店','便利店','加油站','商店','路牌','停車'
  ];
  function isExcluded(c){
    var hay = ((c && c.title || '') + ' ' + (c && c.desc || '') + ' ' + (c && c.obj || '') + ' ' + (c && c.cats || '')).toLowerCase();
    if(EXCLUDE_RE.test(hay)) return true;
    for(var i = 0; i < EXCLUDE_WORDS.length; i++){
      if(hay.indexOf(EXCLUDE_WORDS[i]) >= 0) return true;
    }
    return false;
  }
  function parseCommons(json, lat, lon){
    var pages = (json && json.query && json.query.pages) || {};
    var list = [];
    for(var k in pages){
      if(!Object.prototype.hasOwnProperty.call(pages, k)) continue;
      var p = pages[k] || {}; if(!p.title) continue;
      var ii = (p.imageinfo && p.imageinfo[0]) || {};
      var em = ii.extmetadata || {};
      var thumb = ii.thumburl || ii.url || '';
      if(!thumb) continue;
      var co = (p.coordinates && p.coordinates[0]) || {};
      var gla = Number(metaVal(em, 'GPSLatitude')), glo = Number(metaVal(em, 'GPSLongitude'));
      if(!isFinite(gla) || !isFinite(glo) || (gla === 0 && glo === 0)){ gla = Number(co.lat); glo = Number(co.lon); }
      var hasGeo = isFinite(gla) && isFinite(glo) && (gla !== 0 || glo !== 0);
      var dist = hasGeo ? haversineM(lat, lon, gla, glo) : 999999;
      var idx = (typeof p.index === 'number') ? p.index : 999;
      list.push({
        title: String(p.title), file: String(p.title).replace(/^File:/i, ''),
        desc: cleanMeta(metaVal(em, 'ImageDescription')),
        obj: cleanMeta(metaVal(em, 'ObjectName')),
        cats: cleanMeta(metaVal(em, 'Categories')),
        thumb: thumb, w: Number(ii.thumbwidth) || 0,
        lat: hasGeo ? gla : Number(lat), lon: hasGeo ? glo : Number(lon),
        hasGeo: hasGeo, dist: dist, idx: idx, pageUrl: ii.descriptionurl || ''
      });
    }
    /* 가까운 순 — 좌표가 있으면 실제 거리, 없으면 API 색인 순서(index) */
    list.sort(function(a, b){
      if(a.hasGeo && b.hasGeo) return a.dist - b.dist;
      if(a.hasGeo !== b.hasGeo) return a.hasGeo ? -1 : 1;
      return a.idx - b.idx;
    });
    return list;
  }
  /* 현재 언어 글자 판별 — 한국어면 한글 이름 후보를 우선 */
  var SCRIPT = { ko:/[가-힣]/, ja:/[\u3040-\u30ff\u4e00-\u9fff]/, zh:/[\u4e00-\u9fff]/, th:/[\u0e00-\u0e7f]/ };
  function nameOf(c, lg){
    lg = lg || lang();
    var nativeFirst = !!SCRIPT[lg];
    var vals = nativeFirst ? [c.desc, c.obj, c.file] : [c.obj, c.desc, c.file];
    var re = SCRIPT[lg];
    if(re){
      for(var i = 0; i < vals.length; i++){ var v = cleanName(vals[i], lg); if(v && re.test(v)) return v; }
    }
    for(var j = 0; j < vals.length; j++){ var w = cleanName(vals[j], lg); if(w) return w; }
    return '';
  }
  function pickCommons(list, lg){
    if(!list || !list.length) return null;
    lg = lg || lang();
    var ok = [];
    for(var i = 0; i < list.length; i++){ if(!isExcluded(list[i])) ok.push(list[i]); }
    if(!ok.length) return null;
    var re = SCRIPT[lg] || null;
    for(var ti = 0; ti < 4; ti++){
      for(var j = 0; j < ok.length; j++){
        var c = ok[j], nm = nameOf(c, lg); if(!nm) continue;
        var big = c.w >= 320;
        var mine = re ? re.test(nm) : true;
        if(ti === 0 && big && mine) return c;
        if(ti === 1 && big) return c;
        if(ti === 2 && mine) return c;
        if(ti === 3) return c;
      }
    }
    return ok[0];
  }
  /* v365 (#19): 크로스페이드용 후보 여러 장 — 고른 1장 + 나머지 안 뺀 명소 후보(가까운 순 · 썸네일 큰 것, 최대 5장 · v367) */
  function pickCommonsList(list, lg, first){
    var out = [], seen = {};
    function add(c){
      if(!c || !c.thumb) return;
      var key = String(c.thumb).split('/').pop().split('?')[0];
      if(seen[key]) return; seen[key] = 1;
      out.push({ thumb:c.thumb, name:nameOf(c, lg) || cleanName(c.file, lg) || '', lat:c.lat, lon:c.lon, dist:Math.round(c.dist), pageUrl:c.pageUrl || '' });
    }
    add(first);
    if(!list) return out;
    for(var i = 0; i < list.length && out.length < 5; i++){
      if(isExcluded(list[i])) continue;
      if(list[i].w < 200) continue;
      add(list[i]);
    }
    return out;
  }
  function tryCommons(lat, lon){
    return fetchJson(commonsUrl(lat, lon), FETCH_MS).then(function(json){
      var parsed = parseCommons(json, lat, lon);
      var c = pickCommons(parsed, lang());
      if(!c) return null;
      var nm = nameOf(c, lang()) || cleanName(c.file, lang());
      var dtx = c.hasGeo ? distText(c.dist) : '';
      var photos = pickCommonsList(parsed, lang(), c);
      return {
        src: 'commons', name: nm,
        sub: dtx ? t('nearSub', { d: dtx }) : t('tapMap'),
        desc: c.desc || '', thumb: c.thumb, lat: c.lat, lon: c.lon, dist:Math.round(c.dist),
        w: c.w, pageUrl: c.pageUrl, photos: photos
      };
    });
  }

  /* ---------- 2순위: Wikipedia GeoSearch + pageimages (명소 문서만) ---------- */
  function wikiUrl(wl, lat, lon, radius){
    return 'https://' + wl + '.wikipedia.org/w/api.php?action=query&generator=geosearch' +
      '&ggscoord=' + encodeURIComponent(Number(lat).toFixed(5) + '|' + Number(lon).toFixed(5)) +
      '&ggsradius=' + radius + '&ggslimit=12&ggsnamespace=0' +
      '&prop=pageimages|coordinates|description&piprop=thumbnail&pithumbsize=960&pilimit=12&colimit=12' +
      '&format=json&origin=*';
  }
  function parseWiki(json, lat, lon){
    var pages = (json && json.query && json.query.pages) || {};
    var list = [];
    for(var k in pages){ if(!Object.prototype.hasOwnProperty.call(pages, k)) continue; var p = pages[k] || {}; if(!p.title) continue;
      var th = p.thumbnail || {}; var src = th.source || ''; if(!src) continue;
      var co = (p.coordinates && p.coordinates[0]) || {};
      var pla = Number(co.lat), plo = Number(co.lon);
      var dist = (isFinite(pla) && isFinite(plo)) ? haversineM(lat, lon, pla, plo) : 999999;
      list.push({ title:String(p.title), desc:String(p.description || ''), thumb:src, w:Number(th.width)||0, lat:pla, lon:plo, dist:dist, pageid:p.pageid });
    }
    list.sort(function(a, b){ return a.dist - b.dist; });
    return list;
  }
  /* 문서 설명/제목이 명소 키워드에 걸리는 문서만 (학교·회사·아파트 같은 문서 거르기) */
  var GOOD_RE = /\b(park|mountain|peak|beach|lake|pond|palace|temple|shrine|museum|gallery|landmark|garden|waterfall|valley|island|tower|observatory|plaza|square|bridge|fortress|ruins|monument|memorial|zoo|aquarium|forest|harbor|harbour|river|bay|coast|seaside|hot spring|viewpoint|lookout)\b/i;
  var GOOD_WORDS = [
    '공원','호수','저수지','해변','해수욕장','바다','궁궐','사찰','박물관','미술관','유적','문화재','기념관','폭포','계곡','섬','정원','타워','전망대','광장','유원지','동물원','수족관','온천','휴양림','수목원','성지','서원','향교','성곽','산성','왕릉','고분','한옥마을','관광','명소','기념공원','못',
    '公園','名所','滝','渓谷','島','庭園','温泉',
    '公园','景点','名胜','瀑布','园林'
  ];
  function isGoodDoc(p){
    var hay = (String(p && p.title || '') + ' ' + String(p && p.desc || '')).toLowerCase();
    if(GOOD_RE.test(hay)) return true;
    for(var i = 0; i < GOOD_WORDS.length; i++){ if(hay.indexOf(GOOD_WORDS[i].toLowerCase()) >= 0) return true; }
    if(/(?:^|[\s(,])산(?=$|[\s),.은는이가의을를에])/.test(hay)) return true;   /* '산' 한 글자는 낱말일 때만(부산·울산·산업 오인 방지) */
    return false;
  }
  function pickWiki(list, radius){
    if(!list || !list.length) return null;
    var good = [];
    for(var i = 0; i < list.length; i++){ if(isGoodDoc(list[i])) good.push(list[i]); }
    if(!good.length) return null;
    var best = null;
    for(var a = 0; a < good.length; a++){ if(good[a].w >= 320){ best = good[a]; break; } }
    if(!best){ for(var b = 0; b < good.length; b++){ if(good[b].w >= 200){ best = good[b]; break; } } }
    if(!best) best = good[0];
    best._radius = radius;
    return best;
  }
  function tryWiki(wl, lat, lon, radius){
    return fetchJson(wikiUrl(wl, lat, lon, radius), FETCH_MS).then(function(json){
      var list = parseWiki(json, lat, lon);
      var best = pickWiki(list, radius);
      if(best && !best._photos){
        /* v365 (#19): 명소 문서 중 썸네일 있는 것들을 최대 5장까지 후보로 (v367) */
        var ps = [{ thumb:best.thumb, name:best.title, lat:best.lat, lon:best.lon }], seen = {}; seen[best.thumb] = 1;
        for(var i = 0; i < list.length && ps.length < 5; i++){
          var g = list[i];
          if(!g || !g.thumb || !isGoodDoc(g) || g.w < 320 || seen[g.thumb]) continue;
          seen[g.thumb] = 1;
          ps.push({ thumb:g.thumb, name:g.title, lat:g.lat, lon:g.lon });
        }
        best._photos = ps;
      }
      return best;
    });
  }
  function findWiki(lat, lon){
    var lg = lang();
    var order = [];
    var first = WIKI_LANGS[lg] || 'en';
    order.push(first);
    if(first !== 'en') order.push('en');
    var radiusList = [10000, 30000];
    var idx = 0, ridx = 0;
    function next(){
      if(idx >= order.length) return Promise.resolve(null);
      var wl = order[idx], rad = radiusList[ridx];
      return tryWiki(wl, lat, lon, rad).then(function(best){
        if(best){
          var name = best.title, desc = best.desc;
          var dtx = distText(best.dist);
          var item = {
            src: 'wiki', wiki: wl, name: name, sub: dtx + (desc ? ' · ' + desc : ' · ' + t('tapMap')),
            desc: desc, thumb: best.thumb, lat: best.lat, lon: best.lon, dist: Math.round(best.dist),
            photos: best._photos || [{ thumb:best.thumb, name:best.title, lat:best.lat, lon:best.lon }],
            pageUrl: 'https://' + wl + '.wikipedia.org/wiki/' + encodeURIComponent(String(best.title).replace(/ /g, '_'))
          };
          return item;
        }
        ridx++;
        if(ridx >= radiusList.length){ ridx = 0; idx++; }
        return next();
      }, function(){ /* 이 위키 실패 → 다음 */ idx++; ridx = 0; return next(); });
    }
    return next();
  }
  /* 1순위 Commons → 2순위 Wikipedia(명소 문서) → null(→ 기본 풍경) */
  function findPlace(lat, lon){
    return tryCommons(lat, lon).then(function(item){
      if(item) return item;
      return findWiki(lat, lon);
    }, function(){ return findWiki(lat, lon); });
  }
  function fallbackItem(lat, lon){
    var seed = Math.abs(Math.round((Number(lat) || 0) * 1000)) + Math.abs(Math.round((Number(lon) || 0) * 1000));
    var f = FALLBACK[seed % FALLBACK.length] || FALLBACK[0];
    /* v365 (#19): 기본 풍경도 4종을 골고루 크로스페이드로 돌린다 */
    var photos = [];
    for(var i = 0; i < FALLBACK.length; i++){ var fx = FALLBACK[(seed + i) % FALLBACK.length]; if(fx && fx.url) photos.push({ thumb:fx.url, name:t('fallbackName') }); }
    return { src:'fallback', ftype:f.k, name:t('fallbackName'), sub:t('tapMap'), thumb:f.url, lat:Number(lat)||0, lon:Number(lon)||0, dist:0, photos:photos };
  }

  /* ---------- 위치 ---------- */
  function getPosition(cb){
    var done = false;
    function fin(p){ if(done) return; done = true; try{ cb(p); }catch(e){} }
    try{
      if(window.__jb358GeoMock && isFinite(Number(window.__jb358GeoMock.lat))){ fin({ lat:Number(window.__jb358GeoMock.lat), lon:Number(window.__jb358GeoMock.lon) }); return; }
    }catch(eM){}
    var guard = setTimeout(function(){ fin(null); }, 3000);
    try{
      if(window.jb169 && typeof window.jb169.geolocate === 'function'){
        window.jb169.geolocate(function(p){ clearTimeout(guard); if(p && isFinite(Number(p.lat))) fin({ lat:Number(p.lat), lon:Number(p.lon) }); else fin(null); });
        return;
      }
    }catch(e0){}
    try{
      var g = (typeof navigator !== 'undefined') ? navigator.geolocation : null;
      if(g && g.getCurrentPosition){
        g.getCurrentPosition(function(pos){ clearTimeout(guard); var c = pos && pos.coords; if(c && isFinite(Number(c.latitude))) fin({ lat:Number(c.latitude), lon:Number(c.longitude) }); else fin(null); },
          function(){ clearTimeout(guard); fin(null); }, { enableHighAccuracy:false, timeout:2800, maximumAge:300000 });
        return;
      }
    }catch(e1){}
    clearTimeout(guard); fin(null);
  }

  /* ---------- 적용 ---------- */
  function applyItem(which, item, key){
    var S = boxById(which); if(!S) return null;
    var seed = 0;
    try{ seed = Math.abs(Math.round((Number(item && item.lat) || 0) * 100) + Math.round((Number(item && item.lon) || 0) * 100)); }catch(eS){}
    if(item && S.kind === 'scenery') padScenery(item, seed);
    else if(item && S.kind === 'food' && !(item.photos && item.photos.length >= 2)) item = foodItem(item.lat, item.lon);
    S.item = item; S.hidden = !item;
    S.photos = photosOf(item); S.failed = {}; S.rotBusy = false; S.started = false;
    S.idx = (S.kind === 'food' && S.photos.length > 1) ? (seed % S.photos.length) : 0;
    S.front = 'a';
    if(item && key && S.kind === 'scenery') cachePut(key, item);
    paintBox(S);
    stopRotate(S.id);
    try{ startRotate(S.id); }catch(eR){}
    return item;
  }
  var SEQ = 0;
  function refresh(){
    ensureBanners();
    var seq = ++SEQ;
    function applyFallbackAll(lat, lon){
      applyItem('v358PlaceTrip', fallbackItem(lat, lon), '');
      applyItem('v358PlaceComm', foodItem(lat, lon), '');
    }
    if(typeof navigator !== 'undefined' && navigator && navigator.onLine === false){
      /* 오프라인: 네트워크 없이 기본 풍경 + 현지 음식(둘 다 고정 URL) */
      applyFallbackAll(35.8714, 128.6014);
      return Promise.resolve(BOX_TRIP.item);
    }
    getPosition(function(pos){
      if(seq !== SEQ) return;
      if(!pos || !isFinite(Number(pos.lat))){
        /* 위치 권한 없음 → 기본 풍경 폴백 · 음식은 기본 동네 기준 */
        applyFallbackAll(35.8714, 128.6014);
        return;
      }
      /* 커뮤니티(현지 맛집 메뉴)는 좌표만 있으면 바로 — 네트워크를 기다리지 않는다 */
      applyItem('v358PlaceComm', foodItem(pos.lat, pos.lon), '');
      /* v367: 캐시 키에 소스 버전을 붙여 예전 캐시(':c1' · 1장 photos)를 자동 무효화 */
      var key = coordKey(pos.lat, pos.lon) + CACHE_VER;
      var cached = cacheGet(key);
      if(cached){ applyItem('v358PlaceTrip', cached, key); return; }
      findPlace(pos.lat, pos.lon).then(function(item){
        if(seq !== SEQ){ return; }
        if(item){ applyItem('v358PlaceTrip', item, key); return; }
        applyItem('v358PlaceTrip', fallbackItem(pos.lat, pos.lon), key);
      }, function(){
        if(seq !== SEQ) return;
        applyItem('v358PlaceTrip', fallbackItem(pos.lat, pos.lon), '');
      });
    });
    return true;
  }

  /* ---------- 탭 → Google Maps ---------- */
  function openPlace(which){
    try{
      var S = which ? boxById(which) : BOX_TRIP;
      var it = (S && S.item) || {};
      var lat = isFinite(Number(it.lat)) && Number(it.lat) !== 0 ? Number(it.lat) : BOX_TRIP.lat;
      var lon = isFinite(Number(it.lon)) && Number(it.lon) !== 0 ? Number(it.lon) : BOX_TRIP.lon;
      if(!isFinite(Number(lat)) || lat == null) return false;
      var prefix = ((it.src === 'wiki' || it.src === 'commons') && it.name ? it.name + ' ' : '');
      var q = encodeURIComponent(prefix + Number(lat).toFixed(5) + ',' + Number(lon).toFixed(5));
      var url = 'https://www.google.com/maps/search/?api=1&query=' + q;
      return openUrl(url);
    }catch(e){ return false; }
  }
  function openUrl(url){
    try{ if(window.jb215 && typeof window.jb215.openUrl === 'function'){ window.jb215.openUrl(url); return true; } }catch(e0){}
    try{ if(window.AndroidBridge && typeof window.AndroidBridge.openUrl === 'function'){ window.AndroidBridge.openUrl(url); return true; } }catch(e1){}
    try{ window.open(url, '_blank'); return true; }catch(e2){}
    return false;
  }

  function init(){
    try{ ensureCss(); }catch(e0){}
    try{ ensureBanners(); }catch(e1){}
    try{ refresh(); }catch(e2){}
    try{
      window.addEventListener('online', function(){ try{ refresh(); }catch(e){} });
      document.addEventListener('change', function(ev){
        try{ if(ev && ev.target && ev.target.id === 'uiLangSel'){ setTimeout(function(){ try{ paint(); refresh(); }catch(e){} }, 420); } }catch(e3){}
      }, true);
    }catch(e4){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb358Place = {
        version: VERSION, T: T, t: t, state: STATE, stateOf: function(id){ return boxById(id); }, boxes: boxes,
        ensureBanners: ensureBanners, refresh: refresh, paint: paint, open: openPlace,
        findPlace: findPlace, findWiki: findWiki, fallbackItem: fallbackItem, distText: distText, haversineM: haversineM,
        coordKey: coordKey, cacheGet: cacheGet, cachePut: cachePut, parseWiki: parseWiki,
        commonsUrl: commonsUrl, parseCommons: parseCommons, pickCommons: pickCommons, pickCommonsList: pickCommonsList, nameOf: nameOf, isExcluded: isExcluded,
        photosOf: photosOf, showPhoto: showPhoto, startRotate: startRotate, stopRotate: stopRotate, ROTATE_MS: ROTATE_MS,
        tickRotate: tickRotate, padScenery: padScenery, foodItem: foodItem, foodPhotos: foodPhotos, foodPool: foodPool, foodRegion: foodRegion,
        FOOD_DISH: FOOD_DISH, FOOD_REGIONS: FOOD_REGIONS, MIN_PHOTOS: MIN_PHOTOS, ITEM_CV: ITEM_CV, BOX_IDS: BOX_IDS,
        LS_CACHE: LS_CACHE, CACHE_VER: CACHE_VER, TTL: TTL, FETCH_MS: FETCH_MS, FALLBACK: FALLBACK, MIN_DROP: 0,
        _apply: function(item){ applyItem('v358PlaceTrip', item, ''); if(item && item.src !== 'food') applyItem('v358PlaceComm', foodItem(item.lat, item.lon), ''); return BOX_TRIP.item; },
        _hide: function(){ var l = boxes(); for(var i = 0; i < l.length; i++){ l[i].hidden = true; } paint(); }
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
