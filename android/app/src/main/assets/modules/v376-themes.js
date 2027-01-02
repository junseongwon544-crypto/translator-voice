/* =====================================================================
   v376 ② 🎨 디자인 선택 ▾ — 2단 폴더형 명함 테마 (modules/v376-themes.js)
     · 기존 5칩(랜덤/럭셔리/미니멀/내추럴/네온) · 업종 테마 칩 제거 → 「디자인 선택 ▾」 버튼 하나
     · 패널 안 상위 카테고리 아코디언 7개 (🎨 색상 · 🏙️ 도시 · ✈️ 여행 · 🍽️ 푸드/카페 · 🏨 호텔/스파 · 💼 비즈니스 · 🌿 자연)
       → 카테고리 탭하면 하위 목록 펼침 → 항목 탭 즉시 명함 미리보기 실시간 반영
     · 색상 13종(블랙골드 허니콤 = 기존 기본 명함 재현 포함) · 도시 6 · 여행 5 · 푸드/카페 4 · 호텔/스파 3 · 비즈니스 4 · 자연 5
     · 사진 배경 24종 = 오프라인 저용량 WebP (v376-themes/<id>.webp, index.html 기준 상대 경로 · 어두운 스크림 자동)
     · 저장 호환 — theme 의 12키 중 palette 에 짧은 테마 id 만 저장 (≤512B · 워커 airdrop theme 통과)
     · window.jb376Themes = { version, CATS, THEMES, byId, label, cardBg, qrPayload, qrSvg, openPanel, closePanel, togglePanel, applyTheme, currentId, decorate, state }
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb376Themes) return;
  var VERSION = 376;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];

  function lang() {
    var l = 'ko';
    try { l = String(localStorage.getItem('ui_lang_v1') || 'ko'); } catch (e) { }
    if (l.indexOf('zh') === 0) l = 'zh';
    if (LANGS.indexOf(l) < 0) l = 'ko';
    return l;
  }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qsa(sel, root) { try { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function toast(m) {
    try { if (window.jb372 && typeof window.jb372.queueToast === 'function') { window.jb372.queueToast(m); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
    try { var te = el('toast'); if (te) { te.textContent = String(m); te.classList.add('on'); } } catch (e2) { }
  }
  function hap(kind) { try { if (window.jb374Haptic) window.jb374Haptic(kind || 'tap'); } catch (e) { } }
  function C() { return window.jb373Card || null; }
  function G() { try { return (window.jb374Cards && window.jb374Cards.state) ? window.jb374Cards.state().gen : null; } catch (e) { return null; } }

  var T = {
    designBtn: { ko: '🎨 디자인 선택 ▾', en: '🎨 Choose design ▾', ja: '🎨 デザインを選ぶ ▾', zh: '🎨 选择设计 ▾', th: '🎨 เลือกดีไซน์ ▾', vi: '🎨 Chọn thiết kế ▾', es: '🎨 Elegir diseño ▾', ru:'🎨 Выберите дизайн ▾' },
    designTitle: { ko: '디자인 선택', en: 'Choose design', ja: 'デザインを選ぶ', zh: '选择设计', th: 'เลือกดีไซน์', vi: 'Chọn thiết kế', es: 'Elegir diseño', ru:'Выберите дизайн' },
    custom: { ko: '🎨 직접 만들기', en: '🎨 Customize', ja: '🎨 自分で作る', zh: '🎨 自己制作', th: '🎨 สร้างเอง', vi: '🎨 Tùy chỉnh', es: '🎨 Personalizar', ru:'🎨 Настроить' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    applied: { ko: '디자인을 적용했어요', en: 'Design applied', ja: 'デザインを適用しました', zh: '已应用设计', th: 'ใช้ดีไซน์แล้ว', vi: 'Đã áp dụng thiết kế', es: 'Diseño aplicado', ru:'Применен дизайн' }
  };
  function t(k) { var r = T[k] || {}; return r[lang()] || r.en || r.ko || k; }
  function Lb(arr) { return { ko: arr[0], en: arr[1], ja: arr[2], zh: arr[3], th: arr[4], vi: arr[5], es: arr[6] }; }

  var CATS = [
    { id: 'color', icon: '🎨', lb: Lb(['색상', 'Colors', 'カラー', '纯色', 'สี', 'Màu sắc', 'Colores']) },
    { id: 'city', icon: '🏙️', lb: Lb(['도시', 'City', '都市', '城市', 'เมือง', 'Thành phố', 'Ciudad']) },
    { id: 'travel', icon: '✈️', lb: Lb(['여행', 'Travel', '旅行', '旅行', 'ท่องเที่ยว', 'Du lịch', 'Viaje']) },
    { id: 'food', icon: '🍽️', lb: Lb(['푸드/카페', 'Food/Cafe', 'フード・カフェ', '美食/咖啡', 'อาหาร/คาเฟ่', 'Đồ ăn/Cà phê', 'Comida/Café']) },
    { id: 'hotel', icon: '🏨', lb: Lb(['호텔/스파', 'Hotel/Spa', 'ホテル・スパ', '酒店/水疗', 'โรงแรม/สปา', 'Khách sạn/Spa', 'Hotel/Spa']) },
    { id: 'biz', icon: '💼', lb: Lb(['비즈니스', 'Business', 'ビジネス', '商务', 'ธุรกิจ', 'Kinh doanh', 'Negocios']) },
    { id: 'nature', icon: '🌿', lb: Lb(['자연', 'Nature', '自然', '自然', 'ธรรมชาติ', 'Thiên nhiên', 'Naturaleza']) }
  ];

  /* RAW 항목: [id, cat, [ko,en,ja,zh,th,vi,es], theme-base, opts]
     opts: photo(파일 id) · ov(어두운 스크림) · css(특수 배경 CSS) */
  var RAW = [
    /* ---- 🎨 색상 (13) ---- */
    ['white', 'color', ['화이트', 'White', 'ホワイト', '白色', 'สีขาว', 'Trắng', 'Blanco'], { bg: '#FFFFFF', fg: '#111827', accent: '#2563EB', pattern: 'dots', layout: 'left', border: 'thin', gradient: false }],
    ['black', 'color', ['블랙', 'Black', 'ブラック', '黑色', 'สีดำ', 'Đen', 'Negro'], { bg: '#0B0B0D', fg: '#FFFFFF', accent: '#9CA3AF', pattern: 'none', layout: 'left', border: 'thin', gradient: true }],
    ['navy', 'color', ['딥네이비', 'Deep navy', 'ディープネイビー', '深海军蓝', 'กรมท่าเข้ม', 'Xanh navy đậm', 'Azul marino'], { bg: '#0A1A3C', fg: '#E6EEFF', accent: '#4F7CFF', pattern: 'honeycomb', layout: 'left', border: 'thin', gradient: true }],
    ['blackgold', 'color', ['블랙골드 허니콤', 'Blackgold honeycomb', 'ブラックゴールド', '黑金蜂巢', 'ดำทองรังผึ้ง', 'Đen vàng tổ ong', 'Negro dorado'], { bg: '#141519', fg: '#f2d98f', accent: '#ffc62e', pattern: 'honeycomb', icon: '🐝', layout: 'center', border: 'gold', gradient: true, name: '블랙골드 허니콤' }],
    ['marble', 'color', ['화이트마블', 'White marble', 'ホワイトマーブル', '白色大理石', 'หินอ่อนขาว', 'Đá cẩm thạch trắng', 'Mármol blanco'], { bg: '#F3F4F7', fg: '#1F2937', accent: '#B79A6B', pattern: 'waves', layout: 'left', border: 'thin', gradient: false }, { css: 'linear-gradient(120deg,#f8f8fa 0%,#e6e8ee 34%,#ffffff 50%,#dfe2e9 68%,#f4f5f8 100%)' }],
    ['cream', 'color', ['크림미니멀', 'Cream minimal', 'クリームミニマル', '奶油极简', 'ครีมมินิมอล', 'Kem tối giản', 'Crema minimal'], { bg: '#FAF5EA', fg: '#3B3027', accent: '#C9A77A', pattern: 'none', layout: 'minimal', border: 'none', gradient: false }],
    ['rosegold', 'color', ['로즈골드', 'Rose gold', 'ローズゴールド', '玫瑰金', 'โรสโกลด์', 'Vàng hồng', 'Oro rosa'], { bg: '#3A1F27', fg: '#FFE9DF', accent: '#F0B7A3', pattern: 'waves', layout: 'center', border: 'gold', gradient: true }],
    ['sage', 'color', ['세이지그린', 'Sage green', 'セージグリーン', '鼠尾草绿', 'เขียวเสจ', 'Xanh xô thơm', 'Verde salvia'], { bg: '#DCE6DB', fg: '#2E4235', accent: '#7C9A83', pattern: 'leaves', layout: 'left', border: 'thin', gradient: false }],
    ['wine', 'color', ['와인버건디', 'Wine burgundy', 'ワインバーガンディ', '酒红', 'ไวน์เบอร์กันดี', 'Đỏ rượu vang', 'Vino burdeos'], { bg: '#4B0F1F', fg: '#FFE8E8', accent: '#D4A373', pattern: 'stripes', layout: 'left', border: 'gold', gradient: true }],
    ['nightsky', 'color', ['밤하늘네이비', 'Night sky navy', '夜空ネイビー', '夜空深蓝', 'ท้องฟ้าไนท์', 'Xanh bầu trời đêm', 'Azul cielo nocturno'], { bg: '#081030', fg: '#E8ECFF', accent: '#7C93FF', pattern: 'dots', layout: 'center', border: 'thin', gradient: true }],
    ['goldglitter', 'color', ['골드글리터', 'Gold glitter', 'ゴールドグリッター', '金色闪粉', 'โกลด์กลิตเตอร์', 'Vàng lấp lánh', 'Oro brillo'], { bg: '#1C1508', fg: '#FFE9A8', accent: '#F2C94C', pattern: 'dots', layout: 'center', border: 'gold', gradient: true }],
    ['linen', 'color', ['린넨베이지', 'Linen beige', 'リネンベージュ', '亚麻米色', 'ลินินเบจ', 'Be vải lanh', 'Lino beige'], { bg: '#EEE4D4', fg: '#3D3327', accent: '#B89B72', pattern: 'stripes', layout: 'left', border: 'none', gradient: false }],
    ['terra', 'color', ['테라코타', 'Terracotta', 'テラコッタ', '陶土色', 'เทอร์ราคอตตา', 'Đất nung', 'Terracota'], { bg: '#B35C3E', fg: '#FFF4E8', accent: '#F2C6A0', pattern: 'waves', layout: 'left', border: 'none', gradient: true }],

    /* ---- 🏙️ 도시 (6) ---- */
    ['seoul', 'city', ['서울 야경', 'Seoul night', 'ソウル夜景', '首尔夜景', 'กรุงโซลยามค่ำ', 'Seoul về đêm', 'Seúl de noche'], { bg: '#0B1220', fg: '#FFFFFF', accent: '#FFC62E', layout: 'left', border: 'thin' }, { photo: 'seoul', ov: 0.42 }],
    ['tokyo', 'city', ['도쿄 야경', 'Tokyo night', '東京夜景', '东京夜景', 'โตเกียวยามค่ำ', 'Tokyo về đêm', 'Tokio de noche'], { bg: '#0B1220', fg: '#FFFFFF', accent: '#FF6B81', layout: 'left', border: 'thin' }, { photo: 'tokyo', ov: 0.40 }],
    ['bangkok', 'city', ['방콕 야경', 'Bangkok night', 'バンコク夜景', '曼谷夜景', 'กรุงเทพฯ ยามค่ำ', 'Bangkok về đêm', 'Bangkok de noche'], { bg: '#0B1220', fg: '#FFFFFF', accent: '#FFB347', layout: 'left', border: 'thin' }, { photo: 'bangkok', ov: 0.42 }],
    ['danang', 'city', ['다낭 야경', 'Da Nang night', 'ダナン夜景', '岘港夜景', 'ดานังยามค่ำ', 'Đà Nẵng về đêm', 'Da Nang de noche'], { bg: '#0B1220', fg: '#FFFFFF', accent: '#F59E0B', layout: 'left', border: 'thin' }, { photo: 'danang', ov: 0.42 }],
    ['paris', 'city', ['파리', 'Paris', 'パリ', '巴黎', 'ปารีส', 'Paris', 'París'], { bg: '#1A1420', fg: '#FFFFFF', accent: '#E5C07B', layout: 'left', border: 'thin' }, { photo: 'paris', ov: 0.34 }],
    ['newyork', 'city', ['뉴욕 야경', 'New York night', 'ニューヨーク夜景', '纽约夜景', 'นิวยอร์กยามค่ำ', 'New York về đêm', 'Nueva York de noche'], { bg: '#0A1020', fg: '#FFFFFF', accent: '#60A5FA', layout: 'left', border: 'thin' }, { photo: 'newyork', ov: 0.42 }],

    /* ---- ✈️ 여행 (5) ---- */
    ['plane', 'travel', ['비행기·구름', 'Plane & clouds', '飛行機と雲', '飞机与云', 'เครื่องบินกับเมฆ', 'Máy bay và mây', 'Avión y nubes'], { bg: '#1A2033', fg: '#FFFFFF', accent: '#FFD37A', layout: 'left', border: 'thin' }, { photo: 'plane', ov: 0.28 }],
    ['runway', 'travel', ['공항 활주로', 'Airport runway', '空港滑走路', '机场跑道', 'รันเวย์สนามบิน', 'Đường băng sân bay', 'Pista de aterrizaje'], { bg: '#101827', fg: '#FFFFFF', accent: '#7DD3FC', layout: 'left', border: 'thin' }, { photo: 'runway', ov: 0.36 }],
    ['antique', 'travel', ['앤틱 건축물', 'Antique architecture', 'アンティーク建築', '古典建筑', 'สถาปัตยกรรมโบราณ', 'Kiến trúc cổ', 'Arquitectura antigua'], { bg: '#1B1308', fg: '#FFFFFF', accent: '#FFD37A', layout: 'banner', border: 'thin' }, { photo: 'antique', ov: 0.36 }],
    ['foggym', 'travel', ['안개 낀 산', 'Foggy mountain', '霧の山', '雾中山', 'ภูเขาในหมอก', 'Núi sương mù', 'Montaña con niebla'], { bg: '#334155', fg: '#FFFFFF', accent: '#CBD5E1', layout: 'center', border: 'thin' }, { photo: 'foggym', ov: 0.30 }],
    ['beach', 'travel', ['해변·휴양지', 'Beach resort', 'ビーチ・リゾート', '海滩度假', 'ชายหาดรีสอร์ท', 'Bãi biển nghỉ dưỡng', 'Playa y resort'], { bg: '#0E3A4A', fg: '#FFFFFF', accent: '#FFE08A', layout: 'left', border: 'thin' }, { photo: 'beach', ov: 0.32 }],

    /* ---- 🍽️ 푸드/카페 (4) ---- */
    ['latte', 'food', ['카페 라테아트', 'Cafe latte art', 'カフェラテアート', '咖啡馆拉花', 'กาแฟลาเต้อาร์ต', 'Latte art quán cà phê', 'Café con latte art'], { bg: '#2A1B10', fg: '#FFFFFF', accent: '#E8B87A', layout: 'left', border: 'thin' }, { photo: 'latte', ov: 0.36 }],
    ['sushi', 'food', ['스시·현지 음식', 'Sushi & local food', '寿司・現地の料理', '寿司与当地美食', 'ซูชิและอาหารท้องถิ่น', 'Sushi và món địa phương', 'Sushi y comida local'], { bg: '#1A1210', fg: '#FFFFFF', accent: '#FF9F6B', layout: 'left', border: 'thin' }, { photo: 'sushi', ov: 0.42 }],
    ['wine', 'food', ['와인', 'Wine', 'ワイン', '红酒', 'ไวน์', 'Rượu vang', 'Vino'], { bg: '#2A0F18', fg: '#FFFFFF', accent: '#F2C6A0', layout: 'banner', border: 'thin' }, { photo: 'wine', ov: 0.38 }],
    ['beans', 'food', ['커피콩', 'Coffee beans', 'コーヒー豆', '咖啡豆', 'เมล็ดกาแฟ', 'Hạt cà phê', 'Granos de café'], { bg: '#1F140C', fg: '#FFFFFF', accent: '#D9A066', layout: 'left', border: 'thin' }, { photo: 'beans', ov: 0.48 }],

    /* ---- 🏨 호텔/스파 (3) ---- */
    ['resort', 'hotel', ['럭셔리 리조트', 'Luxury resort', 'ラグジュアリーリゾート', '豪华度假村', 'รีสอร์ทหรู', 'Resort sang trọng', 'Resort de lujo'], { bg: '#0E2430', fg: '#FFFFFF', accent: '#FFD37A', layout: 'left', border: 'thin' }, { photo: 'resort', ov: 0.34 }],
    ['spa', 'hotel', ['스파 돌·양초', 'Spa stones & candles', 'スパの石とキャンドル', '水疗石与蜡烛', 'หินสปาและเทียน', 'Đá spa và nến', 'Piedras de spa y velas'], { bg: '#241A10', fg: '#FFFFFF', accent: '#E9C46A', layout: 'center', border: 'thin' }, { photo: 'spa', ov: 0.40 }],
    ['lobby', 'hotel', ['호텔 로비', 'Hotel lobby', 'ホテルロビー', '酒店大堂', 'ล็อบบี้โรงแรม', 'Sảnh khách sạn', 'Vestíbulo del hotel'], { bg: '#1B150C', fg: '#FFFFFF', accent: '#F2D18B', layout: 'banner', border: 'thin' }, { photo: 'lobby', ov: 0.42 }],

    /* ---- 💼 비즈니스 (4) ---- */
    ['darkgrid', 'biz', ['다크그리드', 'Dark grid', 'ダークグリッド', '暗色网格', 'ตารางเข้ม', 'Lưới tối', 'Cuadrícula oscura'], { bg: '#0B1020', fg: '#E2E8F0', accent: '#38BDF8', pattern: 'grid', layout: 'left', border: 'thin', gradient: true }],
    ['miniline', 'biz', ['미니멀 라인', 'Minimal line', 'ミニマルライン', '极简线条', 'มินิมอลไลน์', 'Đường nét tối giản', 'Línea minimal'], { bg: '#FFFFFF', fg: '#0F172A', accent: '#0F172A', pattern: 'none', layout: 'minimal', border: 'thin', gradient: false }],
    ['silver', 'biz', ['메탈 실버', 'Metal silver', 'メタルシルバー', '金属银', 'เมทัลซิลเวอร์', 'Bạc kim loại', 'Plata metálica'], { bg: '#C7CBD1', fg: '#111827', accent: '#475569', pattern: 'none', layout: 'left', border: 'bold', gradient: false }, { css: 'linear-gradient(135deg,#eef1f5 0%,#b8c0ca 42%,#f6f8fa 58%,#9aa4b0 100%)' }],
    ['office', 'biz', ['오피스 빌딩', 'Office building', 'オフィスビル', '办公大楼', 'อาคารสำนักงาน', 'Tòa nhà văn phòng', 'Edificio de oficinas'], { bg: '#0B1526', fg: '#FFFFFF', accent: '#93C5FD', layout: 'left', border: 'thin' }, { photo: 'office', ov: 0.40 }],

    /* ---- 🌿 자연 (5) ---- */
    ['forest', 'nature', ['숲', 'Forest', '森', '森林', 'ป่า', 'Rừng', 'Bosque'], { bg: '#0F2417', fg: '#FFFFFF', accent: '#86EFAC', layout: 'left', border: 'thin' }, { photo: 'forest', ov: 0.46 }],
    ['desert', 'nature', ['사막', 'Desert', '砂漠', '沙漠', 'ทะเลทราย', 'Sa mạc', 'Desierto'], { bg: '#3A2A18', fg: '#FFFFFF', accent: '#FFD37A', layout: 'center', border: 'thin' }, { photo: 'desert', ov: 0.30 }],
    ['aurora', 'nature', ['오로라', 'Aurora', 'オーロラ', '极光', 'ออโรร่า', 'Cực quang', 'Aurora'], { bg: '#07142A', fg: '#FFFFFF', accent: '#6EE7B7', layout: 'center', border: 'thin' }, { photo: 'aurora', ov: 0.22 }],
    ['starry', 'nature', ['별밤', 'Starry night', '星空', '星空', 'ท้องฟ้าดาว', 'Đêm sao', 'Noche estrellada'], { bg: '#070B1E', fg: '#FFFFFF', accent: '#A5B4FC', layout: 'center', border: 'thin' }, { photo: 'starry', ov: 0.28 }],
    ['snowmt', 'nature', ['설산', 'Snow mountain', '雪山', '雪山', 'ภูเขาหิมะ', 'Núi tuyết', 'Montaña nevada'], { bg: '#152538', fg: '#FFFFFF', accent: '#BAE6FD', layout: 'left', border: 'thin' }, { photo: 'snowmt', ov: 0.34 }]
  ];

  var THEMES = [];
  var BY = {};
  function build() {
    for (var i = 0; i < RAW.length; i++) {
      var r = RAW[i]; var id = r[0], cat = r[1], lb = Lb(r[2]), base = r[3] || {}, opt = r[4] || {};
      var photo = opt.photo || '';
      var th = {
        bg: base.bg || '#141519', fg: base.fg || '#ffffff', accent: base.accent || '#ffc62e',
        pattern: base.pattern || 'none', icon: base.icon || '🐝', layout: base.layout || 'left',
        name: String(base.name || lb.ko).slice(0, 40), palette: id, style: base.style || 'modern',
        border: base.border || 'thin', textColor: base.fg || '#ffffff',
        gradient: (base.gradient !== undefined) ? !!base.gradient : !photo
      };
      var it = { id: id, cat: cat, lb: lb, theme: th, photo: photo, ov: (typeof opt.ov === 'number') ? opt.ov : 0.4, css: opt.css || '' };
      THEMES.push(it); BY[id] = it;
    }
  }
  build();

  function byId(id) { return BY[String(id || '').toLowerCase()] || null; }
  function label(it) { if (!it) return ''; return it.lb[lang()] || it.lb.en || it.lb.ko || it.id; }
  /* 테마 라벨 — 카탈로그 테마가 아니면(생성기 랜덤 스타일 luxury·minimal·natural·neon) v374 스타일 이름으로 */
  function labelOfTheme(th) {
    if (!th) return '';
    var it = byId(th.palette);
    if (it) return label(it);
    try {
      var p = String(th.palette || '');
      var row = window.jb374Cards && window.jb374Cards.T ? window.jb374Cards.T['s_' + p] : null;
      if (row) return String(row[lang()] || row.en || row.ko || p);
    } catch (e) { }
    return String(th.name || '');
  }
  function itemsOf(cat) { var out = []; for (var i = 0; i < THEMES.length; i++) if (THEMES[i].cat === cat) out.push(THEMES[i]); return out; }

  /* ---------- 카드 배경 CSS (사진 스크림 / 특수 CSS / 기본 그라데이션) ---------- */
  function hexA(hex, a) {
    var h = String(hex || '#000000').replace('#', ''); if (h.length === 3) h = h.charAt(0) + h.charAt(0) + h.charAt(1) + h.charAt(1) + h.charAt(2) + h.charAt(2);
    var r = parseInt(h.slice(0, 2), 16) || 0, g = parseInt(h.slice(2, 4), 16) || 0, b = parseInt(h.slice(4, 6), 16) || 0;
    return 'rgba(' + r + ',' + g + ',' + b + ',' + a + ')';
  }
  function cardBg(th) {
    var it = byId(th && th.palette); if (!it) return '';
    if (it.css) return it.css;
    if (it.photo) {
      var ov = (typeof it.ov === 'number') ? it.ov : 0.4;
      var a1 = Math.max(0, ov - 0.06).toFixed(2), a2 = Math.min(0.88, ov + 0.16).toFixed(2);
      return 'linear-gradient(180deg,rgba(8,10,18,' + a1 + ') 0%,rgba(8,10,18,' + a1 + ') 46%,rgba(8,10,18,' + a2 + ') 100%),url(\'v376-themes/' + it.photo + '.webp\') center/cover no-repeat';
    }
    return '';
  }
  function swatchBg(it) {
    if (!it) return '#141519';
    if (it.css) return it.css;
    if (it.photo) {
      var ov = (typeof it.ov === 'number') ? it.ov : 0.4;
      return 'linear-gradient(180deg,rgba(8,10,18,' + Math.max(0, ov - 0.1).toFixed(2) + ') 0%,rgba(8,10,18,' + ov.toFixed(2) + ') 100%),url(\'v376-themes/' + it.photo + '.webp\') center/cover no-repeat';
    }
    var th = it.theme;
    return th.gradient
      ? 'radial-gradient(circle at 86% 6%,' + hexA(th.accent, .38) + ' 0%,rgba(0,0,0,0) 56%),linear-gradient(150deg,' + th.bg + ' 0%,' + th.bg + ' 58%,' + hexA(th.accent, .24) + ' 100%)'
      : th.bg;
  }

  /* ---------- 미니 QR — 내용(@ID·초대 링크) · SVG 생성 ---------- */
  function qrPayload() {
    try { if (window.jb363Add && typeof window.jb363Add.cardInfo === 'function') { var ci = window.jb363Add.cardInfo(); if (ci && ci.link) return String(ci.link); } } catch (e0) { }
    try { if (window.jb347Ch3 && typeof window.jb347Ch3.inviteLink === 'function') return String(window.jb347Ch3.inviteLink() || ''); } catch (e1) { }
    try { if (window.jb347Ch3 && typeof window.jb347Ch3.inviteCode === 'function') return 'https://june-bee.pages.dev/?invite=' + encodeURIComponent(window.jb347Ch3.inviteCode() || ''); } catch (e2) { }
    return 'https://june-bee.pages.dev/';
  }
  function qrSvg(text, dark) {
    try {
      var mk = (window.jb341 && typeof window.jb341.makeMatrix === 'function') ? window.jb341.makeMatrix(String(text || ''), 'M') : null;
      if (!mk || !mk.n || !mk.rows) return '';
      var n = mk.n, rects = '';
      for (var r = 0; r < n; r++) {
        var row = mk.rows[r]; var start = -1;
        for (var x = 0; x <= n; x++) {
          var on = x < n && row.charAt(x) === '1';
          if (on && start < 0) start = x;
          if (!on && start >= 0) { rects += '<rect x="' + start + '" y="' + r + '" width="' + (x - start) + '" height="1"/>'; start = -1; }
        }
      }
      if (!rects) return '';
      return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1 -1 ' + (n + 2) + ' ' + (n + 2) + '" width="100%" height="100%" shape-rendering="crispEdges" aria-hidden="true"><g fill="' + (dark || '#111827') + '">' + rects + '</g></svg>';
    } catch (e) { return ''; }
  }

  /* ---------- 현재 적용 중인 테마 · 생성기 여부 ---------- */
  function genActive() {
    try {
      var box = el('v374GenBox'); if (!box) return false;
      if (box.hidden || !box.offsetParent) return false;
      var g = G(); return !!(g && g.card);
    } catch (e) { return false; }
  }
  function currentId() {
    try {
      if (genActive()) { var g = G(); return String((g.card.theme && g.card.theme.palette) || ''); }
      var th = C() && C().myTheme ? C().myTheme() : null;
      return String((th && th.palette) || '');
    } catch (e) { return ''; }
  }
  function curTheme() {
    try { if (genActive()) return G().card.theme; } catch (e0) { }
    try { return C() && C().myTheme ? C().myTheme() : null; } catch (e1) { return null; }
  }
  function mergeExtras(from, to) {
    try {
      if (!from || !to) return to;
      if (from.pos && Object.keys(from.pos).length) to.pos = JSON.parse(JSON.stringify(from.pos));
      if (from.sty && Object.keys(from.sty).length) to.sty = JSON.parse(JSON.stringify(from.sty));
      if (from.blocks && from.blocks.length) to.blocks = JSON.parse(JSON.stringify(from.blocks));
      if (from.qr) to.qr = 1;
      if (from.q && from.q.length === 2) to.q = from.q.slice();
    } catch (e) { }
    return to;
  }
  function applyTheme(id) {
    var c = C(); if (!c || !c.sanitize) return false;
    var it = byId(id); if (!it) return false;
    try { recentPush(it.id); } catch (eRec) { }
    var th = c.sanitize(JSON.parse(JSON.stringify(it.theme)));
    var cur = curTheme();
    th = c.sanitize(mergeExtras(cur, th));
    try {
      if (genActive()) {
        var g = G(); if (!g || !g.card) return false;
        g.card.theme = th;
        try { if (window.jb375Cards && window.jb375Cards.renderPreview) window.jb375Cards.renderPreview(); } catch (e0) { }
        try { if (window.jb374Cards && window.jb374Cards.state) window.jb374Cards.state().gen.style = 'design'; } catch (e1) { }
      } else {
        c.setMyTheme(th, it.id);
        try { if (window.jb376Card && typeof window.jb376Card.onThemeChanged === 'function') window.jb376Card.onThemeChanged(th, it.id); } catch (e2) { }
      }
    } catch (e3) { }
    paintPanel();
    paintButtons();
    hap('tap');
    return true;
  }

  /* ---------- 패널 (2단 아코디언) ---------- */
  var PANEL = { open: false, cat: '' };
  function ensurePanel() {
    var p = el('v376DesignPanel'); if (p) return p;
    p = document.createElement('div'); p.id = 'v376DesignPanel'; p.hidden = true;
    p.setAttribute('role', 'region'); p.setAttribute('aria-label', t('designTitle'));
    var h = '<div class="v376dpHead"><b>' + esc(t('designTitle')) + '</b><button type="button" class="v376dpCustom" id="v376DpCustom">' + esc(t('custom')) + '</button><button type="button" class="v376dpX" id="v376DpX" aria-label="' + esc(t('close')) + '">✕</button></div>';
    for (var i = 0; i < CATS.length; i++) {
      var cat = CATS[i];
      h += '<div class="v376dpCat" data-v376-dpcat="' + cat.id + '">' +
        '<button type="button" class="v376dpHeadBtn" data-v376-cat="' + cat.id + '" aria-expanded="false"><span>' + cat.icon + ' ' + esc(cat.lb[lang()] || cat.lb.ko) + '</span><i aria-hidden="true">▾</i></button>' +
        '<div class="v376dpBody" data-v376-catbody="' + cat.id + '" hidden></div></div>';
    }
    p.innerHTML = h;
    (document.body || document.documentElement).appendChild(p);
    p.addEventListener('click', function (ev) {
      try {
        var tg = ev && ev.target; if (!tg || !tg.closest) return;
        if (tg.closest('#v376DpX')) { ev.preventDefault(); closePanel(); return; }
        if (tg.closest('#v376DpCustom')) {
          ev.preventDefault(); closePanel();
          try { if (C() && C().openThemeEditor) C().openThemeEditor(); } catch (e0) { }
          return;
        }
        var hb = tg.closest('[data-v376-cat]');
        if (hb) {
          ev.preventDefault(); ev.stopPropagation();
          var k = hb.getAttribute('data-v376-cat');
          PANEL.cat = (PANEL.cat === k) ? '' : k;
          paintPanel(); hap('tap'); return;
        }
        var ib = tg.closest('[data-v376-theme]');
        if (ib) {
          ev.preventDefault(); ev.stopPropagation();
          applyTheme(ib.getAttribute('data-v376-theme'));
          toast(t('applied'));
          return;
        }
      } catch (e) { }
    }, false);
    return p;
  }
  function paintPanel() {
    try {
      var p = ensurePanel();
      var curId = currentId();
      if (PANEL.open && !PANEL.cat) {
        var cur = byId(curId); PANEL.cat = cur ? cur.cat : 'color';
      }
      for (var i = 0; i < CATS.length; i++) {
        var cat = CATS[i];
        var head = p.querySelector('[data-v376-cat="' + cat.id + '"]');
        var body = p.querySelector('[data-v376-catbody="' + cat.id + '"]');
        if (!head || !body) continue;
        var open = PANEL.open && PANEL.cat === cat.id;
        head.setAttribute('aria-expanded', open ? 'true' : 'false');
        head.classList.toggle('on', open);
        if (body.getAttribute('data-v376-built') !== '1') {
          var items = itemsOf(cat.id), bh = '';
          for (var j = 0; j < items.length; j++) {
            var it = items[j];
            bh += '<button type="button" class="v376Item" data-v376-theme="' + esc(it.id) + '">' +
              '<span class="v376Sw" style="background:' + esc(swatchBg(it)) + ';color:' + esc(it.theme.textColor) + '"><b>Aa</b></span>' +
              '<span class="v376SwLb">' + esc(label(it)) + '</span></button>';
          }
          body.innerHTML = bh;
          body.setAttribute('data-v376-built', '1');
        }
        body.hidden = !open;
        qsa('[data-v376-theme]', body).forEach(function (b) {
          var on = b.getAttribute('data-v376-theme') === curId;
          b.classList.toggle('on', on);
          b.setAttribute('aria-pressed', on ? 'true' : 'false');
        });
      }
      p.hidden = !PANEL.open;
      return true;
    } catch (e) { return false; }
  }
  function anchorPanel() {
    try {
      var p = ensurePanel();
      var genBox = el('v374GenBox');
      var genOpen = !!(genBox && !genBox.hidden && genBox.offsetParent);
      var anchor = genOpen ? el('v376GenDesign') : el('v373ThemeBar');
      if (!anchor) anchor = genOpen ? genBox : el('v373MineSec');
      if (anchor && p.parentNode !== anchor) anchor.appendChild(p);
      p.classList.toggle('v376DpGen', genOpen);
      return true;
    } catch (e) { return false; }
  }
  function openPanel() {
    ensurePanel(); PANEL.open = true;
    var cur = byId(currentId()); PANEL.cat = cur ? cur.cat : 'color';
    anchorPanel(); paintPanel();
    try { var p = el('v376DesignPanel'); if (p) p.hidden = false; } catch (e) { }
    return true;
  }
  function closePanel() { PANEL.open = false; try { var p = el('v376DesignPanel'); if (p) p.hidden = true; } catch (e) { } return true; }
  function togglePanel() {
    if (PANEL.open) { closePanel(); return false; }
    openPanel(); return true;
  }

  /* ---------- 버튼(디자인 선택 ▾) 배치 ---------- */
  function designBtnHtml(cls) {
    return '<button type="button" class="v376DesignBtn ' + (cls || '') + '" data-v376-designbtn="1"><span class="v376DbSw" aria-hidden="true"></span><span class="v376DbLab">' + esc(t('designBtn')) + '</span><small class="v376DbCur"></small></button>';
  }
  /* v377 ⑤: 선택한 디자인 미리보기 스와치 + 최근 선택 칩(최대 4개 · 현재 적용 강조) */
  var LS_RECENT = 'jb377_recent_themes_v1';
  function recentList() {
    try {
      var a = JSON.parse(localStorage.getItem(LS_RECENT) || '[]');
      if (!Array.isArray(a)) return [];
      var out = [];
      for (var i = 0; i < a.length; i++) { var id = String(a[i] || ''); if (byId(id) && out.indexOf(id) < 0) out.push(id); }
      return out.slice(0, 4);
    } catch (e) { return []; }
  }
  function recentPush(id) {
    try {
      id = String(id || ''); if (!byId(id)) return false;
      var a = recentList(); var n = [id];
      for (var i = 0; i < a.length; i++) if (a[i] !== id) n.push(a[i]);
      localStorage.setItem(LS_RECENT, JSON.stringify(n.slice(0, 4)));
      return true;
    } catch (e) { return false; }
  }
  function swatchOfTheme(th) {
    try {
      if (!th) return '';
      var it = byId(th.palette); if (it) return swatchBg(it);
      var bg = String(th.bg || '#141519'), acc = String(th.accent || '#ffc62e');
      if (th.gradient) return 'radial-gradient(circle at 86% 6%,' + hexA(acc, .38) + ' 0%,rgba(0,0,0,0) 56%),linear-gradient(150deg,' + bg + ' 0%,' + bg + ' 58%,' + hexA(acc, .24) + ' 100%)';
      return 'linear-gradient(150deg,' + bg + ' 0%,' + bg + ' 58%,' + hexA(acc, .24) + ' 100%)';
    } catch (e) { return ''; }
  }
  function paintRecentChips() {
    try {
      var curId = currentId();
      var rec = recentList();
      if (!rec.length && byId(curId)) rec = [curId];
      var wraps = qsa('.v376DesignWrap');
      for (var w = 0; w < wraps.length; w++) {
        var wrap = wraps[w];
        var box = wrap.querySelector('.v377DbChips');
        if (!box) { box = document.createElement('div'); box.className = 'v377DbChips'; box.id = wrap.id ? (wrap.id + 'Chips') : ''; wrap.appendChild(box); }
        var h = '';
        for (var i = 0; i < rec.length; i++) {
          var it = byId(rec[i]); if (!it) continue;
          var on = it.id === curId;
          h += '<button type="button" class="v377DbChip' + (on ? ' on' : '') + '" data-v377-recent="' + esc(it.id) + '" aria-pressed="' + (on ? 'true' : 'false') + '">' +
            '<span class="v377DbSw" style="background:' + esc(swatchBg(it)) + ';color:' + esc(it.theme.textColor) + '">Aa</span>' +
            '<span class="v377DbChipLb">' + esc(label(it)) + '</span></button>';
        }
        if (box.getAttribute('data-v377-sig') !== h) { box.innerHTML = h; box.setAttribute('data-v377-sig', h); }
        box.hidden = !h;
      }
      return true;
    } catch (e) { return false; }
  }
  function wireRecentChips() {
    if (window.__v377RecentWire) return false;
    window.__v377RecentWire = true;
    document.addEventListener('click', function (ev) {
      try {
        var tg = ev && ev.target; var c = tg && tg.closest ? tg.closest('[data-v377-recent]') : null;
        if (!c) return;
        ev.preventDefault(); ev.stopPropagation();
        var id = c.getAttribute('data-v377-recent');
        if (applyTheme(id)) toast(t('applied'));
      } catch (e) { }
    }, true);
    return true;
  }
  function ensureSavedBtn() {
    try {
      var bar = el('v373ThemeBar'); if (!bar) return false;
      var chips = el('v373ThemeChips'); if (chips) chips.hidden = true;
      var lab0 = bar.querySelector('.v373tLab'); if (lab0) lab0.style.display = 'none';
      if (!bar.querySelector('[data-v376-designbtn]')) {
        var wrap = document.createElement('div'); wrap.id = 'v376SavedDesign'; wrap.className = 'v376DesignWrap';
        wrap.innerHTML = designBtnHtml();
        bar.insertBefore(wrap, bar.firstChild);
        wrap.addEventListener('click', function (ev) { try { if (ev.target && ev.target.closest && ev.target.closest('[data-v376-designbtn]')) { ev.preventDefault(); ev.stopPropagation(); togglePanel(); } } catch (e0) { } }, false);
      }
      return true;
    } catch (e) { return false; }
  }
  function ensureGenBtn() {
    try {
      var box = el('v374GenBox'); if (!box) return false;
      /* 기존 스타일 5칩(🎲 랜덤·럭셔리·미니멀·내추럴·네온) 제거 — 노드째 삭제 */
      var old = box.querySelector('.v374gStyles');
      if (old) {
        old.hidden = true; old.style.display = 'none';
        var fld = old.closest ? old.closest('.v374gf') : null;
        if (fld && fld.parentNode) { try { fld.parentNode.removeChild(fld); } catch (eR) { fld.style.display = 'none'; } }
        else if (old.parentNode) { try { old.parentNode.removeChild(old); } catch (eR2) { } }
      }
      if (!el('v376GenDesign')) {
        var wrap = document.createElement('div'); wrap.id = 'v376GenDesign'; wrap.className = 'v376DesignWrap v376GenDesign';
        wrap.innerHTML = designBtnHtml('v376GenDesignBtn');
        var genBtn = el('v374GenBtn');
        if (genBtn && genBtn.parentNode === box) box.insertBefore(wrap, genBtn); else box.appendChild(wrap);
        wrap.addEventListener('click', function (ev) { try { if (ev.target && ev.target.closest && ev.target.closest('[data-v376-designbtn]')) { ev.preventDefault(); ev.stopPropagation(); togglePanel(); } } catch (e0) { } }, false);
      }
      return true;
    } catch (e) { return false; }
  }
  function paintButtons() {
    try {
      var th = curTheme();
      var lab = labelOfTheme(th);
      var sw = swatchOfTheme(th);
      qsa('.v376DesignBtn').forEach(function (b) {
        var s = b.querySelector('.v376DbCur'); if (s) s.textContent = lab ? ('· ' + lab) : '';
        var swEl = b.querySelector('.v376DbSw');
        if (swEl) { swEl.style.background = sw || '#e5e7eb'; if (th && th.textColor) swEl.style.color = th.textColor; }
      });
      paintRecentChips();
      return true;
    } catch (e) { return false; }
  }
  function decorate() {
    try {
      ensureSavedBtn(); ensureGenBtn(); anchorPanel();
      if (PANEL.open) paintPanel();
      paintButtons();
      return true;
    } catch (e) { return false; }
  }

  /* ---------- CSS ---------- */
  function injectCss() {
    try {
      if (el('v376ThemesCss')) return;
      var st = document.createElement('style'); st.id = 'v376ThemesCss';
      st.textContent =
        '.v376DesignWrap{margin:2px 0 4px}' +
        '.v376DesignBtn{display:flex;align-items:center;gap:6px;width:100%;min-height:44px;padding:6px 12px;border-radius:13px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer;text-align:left;-webkit-tap-highlight-color:transparent}' +
        '.v376DesignBtn .v376DbSw{flex:none;display:inline-block;width:26px;height:18px;border-radius:5px;border:1.5px solid rgba(0,0,0,.18);box-shadow:inset 0 0 0 1px rgba(255,255,255,.25);background:#e5e7eb}' +
        '.v377DbChips{display:flex;flex-wrap:wrap;gap:5px;margin:5px 0 2px;padding:0 2px}' +
        '.v377DbChips[hidden]{display:none !important}' +
        '.v377DbChip{display:inline-flex;align-items:center;gap:5px;min-height:30px;padding:3px 9px 3px 4px;border-radius:999px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:11px;font-weight:800;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '.v377DbChip .v377DbSw{flex:none;display:inline-flex;align-items:center;justify-content:center;width:20px;height:20px;border-radius:999px;border:1.5px solid rgba(0,0,0,.15);font-size:8.5px;font-weight:900;line-height:1}' +
        '.v377DbChip.on{border-color:#F59E0B;background:#FFF7DB;color:#92400E;box-shadow:0 0 0 1px #F59E0B}' +
        'html[data-theme="dark"] .v377DbChip{background:#1D212A;border-color:#3B4354;color:#F2F4F8}' +
        'html[data-theme="dark"] .v377DbChip.on{background:#3a2e10;border-color:#f59e0b;color:#fde68a}' +
        '.v377DbChip:active{transform:scale(.97)}' +
        '.v376DesignBtn .v376DbLab{flex:none}' +
        '.v376DesignBtn .v376DbCur{flex:1 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:11px;font-weight:800;color:var(--sub,#64748b);text-align:right}' +
        '.v376DesignBtn:active{transform:scale(.98)}' +
        'html[data-theme="dark"] .v376DesignBtn{background:#1D212A;border-color:#3B4354;color:#F2F4F8}' +
        '#v376DesignPanel{display:flex;flex-direction:column;gap:6px;margin:6px 0 8px;padding:8px;border-radius:16px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);max-height:58vh;overflow-y:auto;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;touch-action:pan-y;box-shadow:0 8px 22px rgba(0,0,0,.14)}' +
        '#v376DesignPanel[hidden]{display:none !important}' +
        /* v377 ④: 펼친 폴더가 58vh 를 넘어도 접힌 폴더(도시·여행·…)가 flex 로 납작하게 압축되지 않게 — 각 자식 고정 높이 + 패널만 내부 스크롤 */
        '#v376DesignPanel>*{flex:0 0 auto}' +
        '.v376dpHead{display:flex;align-items:center;gap:6px;padding:2px 2px 4px;flex:0 0 auto}' +
        '.v376dpHead b{flex:1;font-size:13px;font-weight:900}' +
        '.v376dpCustom{flex:none;min-height:32px;padding:4px 10px;border-radius:999px;border:1.5px dashed var(--line,#cbd5e1);background:transparent;color:inherit;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer}' +
        '.v376dpX{flex:none;width:30px;height:30px;border-radius:999px;border:1.5px solid var(--line,#cbd5e1);background:var(--bg,#f8fafc);color:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
        '.v376dpCat{border-radius:12px;border:1.5px solid var(--line,#e2e8f0);overflow:hidden;flex:0 0 auto}' +
        '.v376dpHeadBtn{display:flex;align-items:center;justify-content:space-between;width:100%;min-height:42px;padding:6px 12px;border:0;background:var(--bg,#f8fafc);color:inherit;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer;text-align:left;flex:0 0 auto}' +
        '.v376dpHeadBtn i{font-style:normal;font-size:11px;transition:transform .18s}' +
        '.v376dpHeadBtn.on{background:#FFF7DB;color:#92400E}' +
        'html[data-theme="dark"] .v376dpHeadBtn.on{background:#3a2e10;color:#fde68a}' +
        '.v376dpHeadBtn.on i{transform:rotate(180deg)}' +
        '.v376dpBody{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;padding:8px}' +
        '.v376dpBody[hidden]{display:none !important}' +
        '@media (max-width:340px){.v376dpBody{grid-template-columns:repeat(2,minmax(0,1fr))}}' +
        '.v376Item{display:flex;flex-direction:column;gap:3px;min-width:0;padding:0;border:0;background:transparent;color:inherit;font-family:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '.v376Item .v376Sw{position:relative;display:flex;align-items:flex-end;width:100%;aspect-ratio:16/10;border-radius:9px;overflow:hidden;border:1.5px solid var(--line,#cbd5e1);background-size:cover;background-position:center;box-shadow:0 2px 6px rgba(0,0,0,.12)}' +
        '.v376Item .v376Sw b{display:block;padding:3px 5px;font-size:11px;font-weight:900;line-height:1;text-shadow:0 1px 4px rgba(0,0,0,.45)}' +
        '.v376Item .v376SwLb{display:block;font-size:10px;font-weight:800;line-height:1.2;text-align:left;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:var(--sub,#475569)}' +
        '.v376Item.on .v376Sw{border-color:#F59E0B;box-shadow:0 0 0 2px #F59E0B}' +
        '.v376Item.on .v376SwLb{color:#B45309;font-weight:900}' +
        '.v376Item:active{transform:scale(.96)}' +
        /* 카드 내부 미니 QR · 자유 글씨 */
        '.v376QrBox{line-height:0}' +
        '.v376QrBox svg{display:block;width:100%;height:100%}' +
        '.v376FreeBlk{text-shadow:0 1px 3px rgba(0,0,0,.35)}' +
        '#v374GenPrev .v376QrBox{cursor:grab;touch-action:none;-webkit-user-select:none;user-select:none}' +
        '#v374GenPrev .v376QrBox.v376QrDragging{outline:1.5px dashed rgba(255,255,255,.7);outline-offset:3px}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* ---------- 화면 모드 엣지 탭 깜빡임 방지 (v376) ----------
     레거시 paintSwipeHints(index.html 내부 local v291SyncEdgeTabs)가 화면과 무관하게 #v291TrCommTab·#swipeHintRight 를 다시 보여,
     BeeChat·비서·커뮤니티 화면에서 엣지 탭이 300ms 주기로 번쩍였다. v371 모드 currentScreen() 이 translator 가 아니면 즉시 다시 숨긴다. */
  function wireEdgeGuard() {
    try {
      if (window.__v376EdgeGuard) return;
      if (!(window.jb371Modes && typeof window.jb371Modes.currentScreen === 'function')) return;
      window.__v376EdgeGuard = true;
      var ids = ['v291TrCommTab', 'swipeHintRight'];
      var guard = function () {
        try {
          if (window.jb371Modes.currentScreen() === 'translator') return;
          for (var i = 0; i < ids.length; i++) { var e = document.getElementById(ids[i]); if (e && !e.hidden) e.hidden = true; }
        } catch (e0) { }
      };
      try {
        if (typeof MutationObserver !== 'undefined') {
          var mo = new MutationObserver(guard);
          for (var j = 0; j < ids.length; j++) { var ex = document.getElementById(ids[j]); if (ex) mo.observe(ex, { attributes: true, attributeFilter: ['hidden'] }); }
        }
      } catch (e1) { }
      try { setInterval(guard, 120); } catch (e2) { }
      guard();
    } catch (e) { }
  }

  var started = false;
  function init() {
    if (started) return; started = true;
    injectCss();
    try { wireEdgeGuard(); } catch (eG) { }
    try { wireRecentChips(); } catch (eRC) { }
    try { decorate(); } catch (e0) { }
    try {
      setInterval(function () {
        try { if (document.hidden) return; } catch (eH) { }
        if (!window.__v376EdgeGuard) { try { wireEdgeGuard(); } catch (eG2) { } }
        decorate();
      }, 800);   /* v390 ⚡ 500ms → 800ms */
    } catch (e1) { }
  }
  window.jb376Themes = {
    version: VERSION, T: T, t: t, CATS: CATS, THEMES: THEMES,
    byId: byId, label: label, labelOfTheme: labelOfTheme, itemsOf: itemsOf, cardBg: cardBg, swatchBg: swatchBg,
    qrPayload: qrPayload, qrSvg: qrSvg,
    openPanel: openPanel, closePanel: closePanel, togglePanel: togglePanel, paintPanel: paintPanel,
    applyTheme: applyTheme, currentId: currentId, decorate: decorate, state: function () { return PANEL; },
    ensureSavedBtn: ensureSavedBtn, ensureGenBtn: ensureGenBtn
  };
  try { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init(); } catch (eI) { }
})();
