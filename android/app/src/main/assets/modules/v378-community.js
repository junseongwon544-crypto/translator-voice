/* =====================================================================
   v378 ④⑤ 커뮤니티 — 일기·코스 공유 하위 2탭 + 추천 여행지 (베스트 여행기 전환)
     ④ 일기·코스 공유
        · 상위 3번째 탭 이름: 공유 → 「일기·코스 공유」 (7개 국어)
        · 하위 2탭: 「일기 공유」(일반 일기 + 내 일기로 저장) · 「AI 코스 공유」(AI 코스 + 내 코스에 담기)
        · 일기 하위 3탭(AI 생성 · 직접 쓰기 · 내 일기) · AI 코스 하위 2탭(AI 코스 생성 · 내 코스) 유지
        · 상위·하위 탭 모두 비순환 좌우 스와이프(v377-swipe/v374-ui 공통 규칙)로 전환
     ⑤ 추천 여행지 (구 베스트 여행기 · 7개 국어 키 갱신)
        · 내부 상위 2탭(좌우 스와이프): 「추천 여행지」 (유저 작성 + 사진 첨부/압축/미리보기/삭제/확대) ·
          「AI 코스」 (일기·코스 공유의 AI 코스 글 자동 연동 · 같은 피드 데이터 참조 · 이중 저장 없음)
        · 좋아요 · 내 코스에 담기 지원 · 오프라인/목업(localStorage)에서도 안전 동작
     · 신규 UI 문구는 이모지 없이 글씨로 깔끔하게 (2026-12-27 확정 원칙)
     · index.html 무증가 — v347-gems v378-loader 가 불러온다
   ===================================================================== */
(function () {
  'use strict';
  var VERSION = 378;
  if (window.jb378Community) return;

  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var LS_RECS = 'jb378_recs_v1';
  var SUB_DEFAULT = 'diary', BEST_DEFAULT = 'places';
  var shareSub = SUB_DEFAULT, bestTab = BEST_DEFAULT;

  function lang() {
    var l = 'ko';
    try { l = String(localStorage.getItem('ui_lang_v1') || 'ko'); } catch (e) { }
    if (l.indexOf('zh') === 0) l = 'zh';
    if (LANGS.indexOf(l) < 0) l = 'ko';
    return l;
  }
  function L(row) { return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(sel, root) { try { return (root || document).querySelector(sel); } catch (e) { return null; } }
  function qsa(sel, root) { try { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function lsGet(k, d) { try { var v = localStorage.getItem(k); return v == null ? d : v; } catch (e) { return d; } }
  function lsSet(k, v) { try { localStorage.setItem(k, v); } catch (e) { } }
  function hap() { try { if (typeof window.jb374Haptic === 'function') window.jb374Haptic('tap'); } catch (e) { } }
  function toast(m) {
    try { if (window.jb372 && typeof window.jb372.queueToast === 'function') { window.jb372.queueToast(m); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
    try { if (window.jb276 && jb276.toast) { /* no-op */ } } catch (e2) { }
    try { var te = el('toast'); if (te) { te.textContent = String(m); te.classList.add('on'); } } catch (e3) { }
  }
  function commPanel() { try { var st = window.jb276 && jb276.state; if (typeof st === 'function') st = st(); return (st && st.panel) ? String(st.panel) : ''; } catch (e) { return ''; } }
  function ch3state() { try { return window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.getState ? JB_CH3_MESSENGER.getState() : null; } catch (e) { return null; } }

  var T = {
    tabShare: { ko: '일기·코스 공유', en: 'Diary & course share', ja: '日記・コース共有', zh: '日记·路线分享', th: 'แชร์ไดอารี่·เส้นทาง', vi: 'Chia sẻ nhật ký·lộ trình', es: 'Diario y rutas', ru:'Дневник и обмен курсами' },
    shareSubDiary: { ko: '일기 공유', en: 'Shared diaries', ja: '日記の共有', zh: '日记分享', th: 'แชร์ไดอารี่', vi: 'Nhật ký chia sẻ', es: 'Diarios compartidos', ru:'Общие дневники' },
    shareSubCourse: { ko: 'AI 코스 공유', en: 'Shared AI courses', ja: 'AIコースの共有', zh: 'AI 路线分享', th: 'แชร์เส้นทาง AI', vi: 'Lộ trình AI chia sẻ', es: 'Rutas IA compartidas', ru:'Общие курсы по искусственному интеллекту' },
    saveToMyDiary: { ko: '내 일기로 저장', en: 'Save to my diary', ja: 'マイ日記に保存', zh: '保存到我的日记', th: 'บันทึกในไดอารี่ของฉัน', vi: 'Lưu vào nhật ký của tôi', es: 'Guardar en mi diario', ru:'Сохрани себе в дневник' },
    shareDiaryEmpty: { ko: '아직 공유된 일기가 없어요 · 첫 여행 일기를 나눠 보세요', en: 'No shared diaries yet · share your first travel diary', ja: 'まだ共有された日記がありません · 最初の旅日記を共有しましょう', zh: '还没有分享的日记 · 来分享第一篇旅行日记吧', th: 'ยังไม่มีไดอารี่ที่แชร์ · มาแชร์ไดอารี่แรกกัน', vi: 'Chưa có nhật ký được chia sẻ · hãy chia sẻ bài đầu tiên', es: 'Aún no hay diarios compartidos · comparte el primero', ru:'Общих дневников пока нет · поделитесь своим первым дневником путешествий' },
    shareCourseEmpty: { ko: '아직 공유된 AI 코스가 없어요', en: 'No shared AI courses yet', ja: 'まだ共有されたAIコースがありません', zh: '还没有分享的 AI 路线', th: 'ยังไม่มีเส้นทาง AI ที่แชร์', vi: 'Chưa có lộ trình AI chia sẻ', es: 'Aún no hay rutas IA compartidas', ru:'Общих курсов по искусственному интеллекту пока нет.' },
    recTitle: { ko: '추천 여행지', en: 'Recommended places', ja: 'おすすめ旅行先', zh: '推荐旅行地', th: 'สถานที่แนะนำ', vi: 'Điểm đến gợi ý', es: 'Lugares recomendados', ru:'Рекомендуемые места' },
    recHintPlaces: { ko: '여행자들이 직접 추천하는 여행지와 꿀팁을 모았어요', en: 'Places and tips recommended by fellow travelers', ja: '旅行者が直接すすめる旅行先とコツを集めました', zh: '旅行者亲自推荐的旅行地和实用小贴士', th: 'รวมสถานที่และเคล็ดลับที่นักเดินทางแนะนำเอง', vi: 'Những điểm đến và mẹo do du khách tự giới thiệu', es: 'Lugares y consejos recomendados por viajeros', ru:'Места и советы, рекомендованные попутчиками' },
    recHintCourses: { ko: '일기·코스 공유에 올라온 AI 코스를 모았어요 · 내 코스에 담을 수 있어요', en: 'AI courses shared in Diary & course share · add them to your courses', ja: '日記・コース共有に投稿されたAIコースです · マイコースに追加できます', zh: '来自「日记·路线分享」的 AI 路线 · 可以加入我的路线', th: 'เส้นทาง AI ที่แชร์ในแชร์ไดอารี่·เส้นทาง · เก็บไว้ในเส้นทางของฉันได้', vi: 'Lộ trình AI được chia sẻ ở Chia sẻ nhật ký·lộ trình · có thể lưu vào lộ trình của tôi', es: 'Rutas IA compartidas en Diario y rutas · puedes añadirlas a tus rutas', ru:'Курсы искусственного интеллекта, опубликованные в Дневнике, и общий доступ к курсам · добавьте их в свои курсы' },
    recTabPlaces: { ko: '추천 여행지', en: 'Recommended places', ja: 'おすすめ旅行先', zh: '推荐旅行地', th: 'สถานที่แนะนำ', vi: 'Điểm đến gợi ý', es: 'Lugares recomendados', ru:'Рекомендуемые места' },
    recTabCourses: { ko: 'AI 코스', en: 'AI course', ja: 'AIコース', zh: 'AI 路线', th: 'เส้นทาง AI', vi: 'Lộ trình AI', es: 'Ruta IA', ru:'курс искусственного интеллекта' },
    recCityPh: { ko: '나라·도시 (예: 태국 방콕)', en: 'Country · city (e.g. Bangkok, Thailand)', ja: '国・都市（例：タイ バンコク）', zh: '国家·城市（例：泰国曼谷）', th: 'ประเทศ·เมือง (เช่น กรุงเทพฯ ไทย)', vi: 'Quốc gia·thành phố (vd: Bangkok, Thái Lan)', es: 'País · ciudad (p. ej. Bangkok, Tailandia)', ru:'Страна · город (например, Бангкок, Таиланд)' },
    recTitlePh: { ko: '제목', en: 'Title', ja: 'タイトル', zh: '标题', th: 'หัวเรื่อง', vi: 'Tiêu đề', es: 'Título', ru:'Заголовок' },
    recReasonPh: { ko: '추천 이유', en: 'Why recommend it', ja: 'おすすめの理由', zh: '推荐理由', th: 'เหตุผลที่แนะนำ', vi: 'Lý do giới thiệu', es: 'Por qué lo recomiendas', ru:'Почему рекомендую' },
    recTipPh: { ko: '꿀팁 (선택)', en: 'Tips (optional)', ja: 'コツ（任意）', zh: '小贴士（可选）', th: 'เคล็ดลับ (ไม่บังคับ)', vi: 'Mẹo (tùy chọn)', es: 'Consejos (opcional)', ru:'Советы (необязательно)' },
    recPhotoAdd: { ko: '사진 첨부', en: 'Add photo', ja: '写真を添付', zh: '添加照片', th: 'แนบรูป', vi: 'Đính kèm ảnh', es: 'Añadir foto', ru:'Добавить фото' },
    recPhotoDel: { ko: '사진 삭제', en: 'Remove photo', ja: '写真を削除', zh: '删除照片', th: 'ลบรูป', vi: 'Xóa ảnh', es: 'Quitar foto', ru:'Удалить фото' },
    recPhotoHint: { ko: '사진은 자동으로 줄여 저장돼요 · 누르면 크게 볼 수 있어요', en: 'Photos are resized automatically · tap to enlarge', ja: '写真は自動で縮小されます · タップで拡大', zh: '照片会自动缩小保存 · 点击可放大', th: 'รูปจะถูกย่ออัตโนมัติ · แตะเพื่อขยาย', vi: 'Ảnh tự động được thu nhỏ · chạm để xem lớn', es: 'La foto se reduce sola · toca para ampliarla', ru:'Размер фотографий изменяется автоматически · нажмите, чтобы увеличить' },
    recSubmit: { ko: '등록', en: 'Post', ja: '投稿', zh: '发布', th: 'โพสต์', vi: 'Đăng', es: 'Publicar', ru:'Почта' },
    recNeedCity: { ko: '나라·도시를 적어 주세요', en: 'Enter the country and city', ja: '国・都市を入力してください', zh: '请填写国家·城市', th: 'กรุณากรอกประเทศ·เมือง', vi: 'Hãy nhập quốc gia·thành phố', es: 'Escribe el país y la ciudad', ru:'Введите страну и город' },
    recNeedTitle: { ko: '제목을 적어 주세요', en: 'Enter a title', ja: 'タイトルを入力してください', zh: '请填写标题', th: 'กรุณากรอกหัวเรื่อง', vi: 'Hãy nhập tiêu đề', es: 'Escribe un título', ru:'Введите название' },
    recNeedReason: { ko: '추천 이유를 적어 주세요', en: 'Tell us why you recommend it', ja: 'おすすめの理由を入力してください', zh: '请填写推荐理由', th: 'กรุณากรอกเหตุผลที่แนะนำ', vi: 'Hãy nhập lý do giới thiệu', es: 'Escribe por qué lo recomiendas', ru:'Расскажите нам, почему вы рекомендуете это' },
    recPosted: { ko: '추천 여행지를 등록했어요', en: 'Recommended place posted', ja: 'おすすめ旅行先を投稿しました', zh: '已发布推荐旅行地', th: 'โพสต์สถานที่แนะนำแล้ว', vi: 'Đã đăng điểm đến gợi ý', es: 'Lugar recomendado publicado', ru:'Рекомендуемое место опубликовано' },
    recEmpty: { ko: '아직 추천 여행지가 없어요 · 첫 여행지를 추천해 보세요', en: 'No recommended places yet · recommend the first one', ja: 'まだおすすめ旅行先がありません · 最初のおすすめを投稿しましょう', zh: '还没有推荐旅行地 · 来推荐第一个吧', th: 'ยังไม่มีสถานที่แนะนำ · มาแนะนำแห่งแรกกัน', vi: 'Chưa có điểm đến gợi ý · hãy giới thiệu nơi đầu tiên', es: 'Aún no hay lugares recomendados · recomienda el primero', ru:'Рекомендованных мест пока нет · порекомендуйте первое' },
    recLike: { ko: '좋아요', en: 'Like', ja: 'いいね', zh: '点赞', th: 'ถูกใจ', vi: 'Thích', es: 'Me gusta', ru:'Нравиться' },
    recAddCourse: { ko: '내 코스에 담기', en: 'Add to my courses', ja: 'マイコースに追加', zh: '加入我的路线', th: 'เก็บในเส้นทางของฉัน', vi: 'Lưu vào lộ trình của tôi', es: 'Añadir a mis rutas', ru:'Добавить в мои курсы' },
    recCourseAdded: { ko: '내 코스에 담았어요', en: 'Added to my courses', ja: 'マイコースに追加しました', zh: '已加入我的路线', th: 'เก็บไว้ในเส้นทางของฉันแล้ว', vi: 'Đã lưu vào lộ trình của tôi', es: 'Añadido a mis rutas', ru:'Добавлено в мои курсы' },
    recNoCourse: { ko: '담을 코스 정보가 없어요', en: 'No course information to add', ja: '追加できるコース情報がありません', zh: '没有可加入的路线信息', th: 'ไม่มีข้อมูลเส้นทางที่จะเก็บ', vi: 'Không có thông tin lộ trình để lưu', es: 'No hay información de ruta para añadir', ru:'Нет информации о курсе, которую можно было бы добавить.' },
    recDel: { ko: '삭제', en: 'Delete', ja: '削除', zh: '删除', th: 'ลบ', vi: 'Xóa', es: 'Eliminar', ru:'Удалить' },
    recDelDone: { ko: '추천 여행지를 삭제했어요', en: 'Recommended place deleted', ja: 'おすすめ旅行先を削除しました', zh: '已删除推荐旅行地', th: 'ลบสถานที่แนะนำแล้ว', vi: 'Đã xóa điểm đến gợi ý', es: 'Lugar recomendado eliminado', ru:'Рекомендованное место удалено.' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    myDiarySaved: { ko: '내 일기에 저장했어요', en: 'Saved to my diary', ja: 'マイ日記に保存しました', zh: '已保存到我的日记', th: 'บันทึกในไดอารี่ของฉันแล้ว', vi: 'Đã lưu vào nhật ký của tôi', es: 'Guardado en mi diario', ru:'Сохранено в моем дневнике' }
  };
  function t(k, vars) {
    var row = T[k] || {}; var s = L(row) || k;
    if (vars) { for (var x in vars) { if (Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  var LABEL_ROW = {};
  for (var lk in T) if (Object.prototype.hasOwnProperty.call(T, lk)) {
    if (lk === 'recTitle' || lk === 'recTabPlaces' || lk === 'tabShare') LABEL_ROW[lk] = T[lk];
  }

  /* ---------- 7개 국어 키 갱신 (jb276.i18n.v276Best → 추천 여행지) ---------- */
  function patchLabels() {
    try {
      if (!window.jb276 || !jb276.i18n) return false;
      jb276.i18n.v276Best = T.recTitle;
      jb276.i18n.v288BestHint = T.recHintPlaces;
      return true;
    } catch (e) { return false; }
  }
  function tidyTopTab() {
    try {
      var p = el('v276SharePanel'); if (!p) return;
      var b = p.querySelector('#v375DTabs [data-v375-dtab="share"]');
      var want = t('tabShare');
      if (b && b.textContent !== want) b.textContent = want;
    } catch (e) { }
  }

  /* =====================================================================
     ④ 일기·코스 공유 하위 2탭
     ===================================================================== */
  function injectCss() {
    try {
      if (el('v378CommCss')) return;
      var st = document.createElement('style'); st.id = 'v378CommCss';
      st.textContent =
        '.v378Hide{display:none !important}' +
        '.v378SubTabs{display:flex;gap:6px;margin:0 0 6px}' +
        '.v378SubTabs[hidden]{display:none !important}' +
        '.v378SubTabs .v378Sub{flex:1 1 0;min-width:0;min-height:36px;padding:4px 6px;border-radius:11px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:12px;font-weight:900;white-space:nowrap;cursor:pointer}' +
        '.v378SubTabs .v378Sub.on{border-color:#2563EB;background:#EFF6FF;color:#1D4ED8}' +
        'html[data-theme="dark"] .v378SubTabs .v378Sub.on{background:#1e3a8a;color:#dbeafe;border-color:#60a5fa}' +
        '#v378BestTabs{margin-top:6px}' +
        '#v378RecPane{display:flex;flex-direction:column;gap:8px}' +
        '#v378RecPane[hidden]{display:none !important}' +
        '.v378RecField{display:flex;flex-direction:column;gap:4px}' +
        '.v378RecField label{font-size:11px;font-weight:900;color:var(--sub,#64748b)}' +
        '.v378RecField input,.v378RecField textarea{width:100%;box-sizing:border-box;min-height:42px;padding:8px 10px;border-radius:11px;border:1.5px solid var(--line,#e2e8f0);background:var(--bg,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:13px;font-weight:700}' +
        '.v378RecField textarea{min-height:66px;resize:vertical}' +
        '.v378RecPhotoRow{display:flex;align-items:center;gap:8px;flex-wrap:wrap}' +
        '.v378RecPhotoBtn{min-height:38px;padding:0 12px;border-radius:11px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
        '.v378RecPhotoInfo{font-size:11px;font-weight:800;color:var(--sub,#64748b)}' +
        '.v378RecPhotoPrev{position:relative;display:inline-flex;max-width:100%}' +
        '.v378RecPhotoPrev img{max-width:100%;max-height:180px;border-radius:12px;border:1.5px solid var(--line,#e2e8f0);object-fit:cover;cursor:zoom-in;display:block}' +
        '.v378RecPhotoDel{margin-left:6px;align-self:flex-start;min-height:30px;padding:0 9px;border-radius:999px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:#b91c1c;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer}' +
        '.v378RecSubmit{width:100%;min-height:44px;border-radius:13px;border:1.5px solid #b45309;background:linear-gradient(135deg,#fde68a,#fbbf24);color:#3b2300;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
        '.v378RecHint{font-size:11px;font-weight:700;color:var(--sub,#64748b);margin:0;line-height:1.45}' +
        '.v378RecList{display:flex;flex-direction:column;gap:10px}' +
        '.v378RecCard{border:1.5px solid var(--line,#e2e8f0);border-radius:14px;background:var(--card,#fff);padding:11px 12px;display:flex;flex-direction:column;gap:6px}' +
        '.v378RecCardTop{display:flex;align-items:flex-start;justify-content:space-between;gap:8px}' +
        '.v378RecCardCity{font-size:11.5px;font-weight:900;color:#1d4ed8}' +
        'html[data-theme="dark"] .v378RecCardCity{color:#93c5fd}' +
        '.v378RecCardTtl{margin:0;font-size:14px;font-weight:900;color:var(--ink,#0f172a);line-height:1.3}' +
        '.v378RecCardBody{margin:0;font-size:12.5px;font-weight:700;color:var(--ink,#0f172a);line-height:1.5;white-space:pre-wrap}' +
        '.v378RecCardTip{margin:0;padding:7px 9px;border-radius:10px;background:var(--soft,#f8fafc);border:1px dashed var(--line,#cbd5e1);font-size:12px;font-weight:700;color:var(--sub,#475569);line-height:1.5;white-space:pre-wrap}' +
        '.v378RecCard img{max-width:100%;max-height:220px;border-radius:12px;object-fit:cover;cursor:zoom-in;display:block}' +
        '.v378RecActs{display:flex;flex-wrap:wrap;gap:6px}' +
        '.v378RecActs button{flex:1 1 auto;min-height:36px;padding:4px 10px;border-radius:11px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}' +
        '.v378RecActs button.on{border-color:#16A34A;background:#f0fdf4;color:#166534}' +
        'html[data-theme="dark"] .v378RecActs button.on{background:#052e16;color:#bbf7d0}' +
        '.v378RecActs button.v378RecAdd{border-color:#2563EB;color:#1D4ED8}' +
        'html[data-theme="dark"] .v378RecActs button.v378RecAdd{color:#93c5fd;border-color:#3b82f6}' +
        '.v378RecActs button.v378RecDel{flex:0 0 auto;color:#b91c1c;border-color:#fecaca}' +
        '#v378RecLightbox{position:fixed;inset:0;z-index:100050;background:rgba(0,0,0,.92);display:flex;align-items:center;justify-content:center;padding:14px;box-sizing:border-box}' +
        '#v378RecLightbox[hidden]{display:none !important}' +
        '#v378RecLightbox img{max-width:100%;max-height:100%;border-radius:12px;object-fit:contain}' +
        '#v378RecLightboxX{position:absolute;top:14px;right:14px;width:38px;height:38px;border-radius:50%;border:1.5px solid rgba(255,255,255,.5);background:rgba(0,0,0,.4);color:#fff;font-size:16px;font-weight:900;cursor:pointer}' +
        '#v276BestPanel .v328BestWrite,#v276BestPanel .v328BestMy{display:none !important}' +
        '#v378ShareEmpty{margin:10px 0 2px;text-align:center;font-size:12px;font-weight:800;color:var(--sub,#64748b);line-height:1.5}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  function ensureShareSubTabs() {
    try {
      var panel = el('v276SharePanel'); if (!panel) return null;
      injectCss();
      tidyTopTab();
      var bar = el('v378ShareSubTabs');
      if (!bar) {
        bar = document.createElement('div'); bar.id = 'v378ShareSubTabs'; bar.className = 'v378SubTabs'; bar.setAttribute('role', 'tablist');
        bar.innerHTML = '<button type="button" class="v378Sub" data-v378-ssub="diary" role="tab">' + esc(t('shareSubDiary')) + '</button>' +
          '<button type="button" class="v378Sub" data-v378-ssub="course" role="tab">' + esc(t('shareSubCourse')) + '</button>';
        var aw = el('v377AiWrap');
        if (aw && aw.parentNode === panel && aw.nextSibling) panel.insertBefore(bar, aw.nextSibling);
        else if (aw && aw.parentNode === panel) panel.appendChild(bar);
        else {
          var tb = el('v375DTabs');
          if (tb && tb.parentNode === panel) panel.insertBefore(bar, tb.nextSibling); else panel.appendChild(bar);
        }
      }
      var emp = el('v378ShareEmpty');
      if (!emp) {
        emp = document.createElement('p'); emp.id = 'v378ShareEmpty'; emp.className = 'v378Hide';
        emp.hidden = true;
        var dl = el('v276DiaryList');
        if (dl && dl.parentNode === panel && dl.nextSibling) panel.insertBefore(emp, dl.nextSibling);
        else if (dl && dl.parentNode === panel) panel.appendChild(emp);
        else panel.appendChild(emp);
      }
      return bar;
    } catch (e) { return null; }
  }

  function paintShareSub() {
    try {
      var panel = el('v276SharePanel'); if (!panel) return false;
      var bar = ensureShareSubTabs(); if (!bar) return false;
      var modal = el('v276CommModal');
      var commOpen = !!(modal && !modal.hidden);
      var top = 'diary';
      try { if (window.jb375 && jb375.diaryTabNow) top = String(jb375.diaryTabNow() || 'diary'); } catch (e0) { }
      var panelNow = '';
      try { panelNow = commPanel(); } catch (e1) { }
      var shareOn = commOpen && panelNow === 'share' && top === 'share';
      bar.hidden = !shareOn;
      var btnD = bar.querySelector('[data-v378-ssub="diary"]'), btnC = bar.querySelector('[data-v378-ssub="course"]');
      if (btnD) { btnD.classList.toggle('on', shareSub === 'diary'); btnD.setAttribute('aria-selected', shareSub === 'diary' ? 'true' : 'false'); }
      if (btnC) { btnC.classList.toggle('on', shareSub === 'course'); btnC.setAttribute('aria-selected', shareSub === 'course' ? 'true' : 'false'); }
      var flt = el('v375TripFilters'), code = el('v276ShareCodeBox');
      if (flt && shareOn) flt.classList.toggle('v378Hide', shareSub === 'course');
      if (code && shareOn) code.classList.toggle('v378Hide', shareSub === 'course');
      var list = el('v276DiaryList'); if (!list) return true;
      var arts = qsa('article.v276post', list);
      var shown = 0;
      for (var i = 0; i < arts.length; i++) {
        var art = arts[i];
        var isAI = !!(art.querySelector('.v288AiBadge') || art.querySelector('[data-v288-save-course]'));
        var hide = (shareSub === 'course') ? !isAI : isAI;
        art.classList.toggle('v378Hide', hide);
        if (!hide) shown++;
        if (!isAI) {
          var sb = art.querySelector('[data-v377-save-diary]');
          if (!sb) {
            var acts = art.querySelector('.v276postActs');
            if (acts) {
              sb = document.createElement('button'); sb.type = 'button'; sb.className = 'v276act v377SaveDiary';
              sb.setAttribute('data-v377-save-diary', '1');
              sb.textContent = t('saveToMyDiary');
              acts.insertBefore(sb, acts.firstChild);
            }
          }
          if (sb && !sb.getAttribute('data-v377-saved')) {
            var want = t('saveToMyDiary');
            if (sb.textContent !== want) sb.textContent = want;
          }
        }
      }
      var emp = el('v378ShareEmpty');
      if (emp) {
        var showEmp = shareOn && shown === 0;
        emp.hidden = !showEmp;
        emp.textContent = shareSub === 'course' ? t('shareCourseEmpty') : t('shareDiaryEmpty');
        var nat = list.querySelector('p.v276empty');
        if (nat) nat.classList.toggle('v378Hide', showEmp);
      }
      return true;
    } catch (e) { return false; }
  }
  function setShareSub(sub) {
    shareSub = (sub === 'course') ? 'course' : 'diary';
    try { paintShareSub(); } catch (e) { }
    return shareSub;
  }

  /* =====================================================================
     ⑤ 추천 여행지 (구 베스트 여행기)
     ===================================================================== */
  function recsLoad() {
    try {
      var a = JSON.parse(lsGet(LS_RECS, '[]') || '[]');
      return Array.isArray(a) ? a : [];
    } catch (e) { return []; }
  }
  function recsStore(list) { lsSet(LS_RECS, JSON.stringify((list || []).slice(0, 60))); }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function todayKey() { var d = new Date(); return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
  function dtText(ms) {
    try { var d = new Date(Number(ms) || Date.now()); return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); } catch (e) { return ''; }
  }
  function myNick() { try { return (window.jb276 && jb276.nickLoad) ? String(jb276.nickLoad() || '') : ''; } catch (e) { return ''; } }
  var recPhoto = { dataUrl: '', bytes: 0, w: 0 };

  function ensureRecPanel() {
    try {
      var panel = el('v276BestPanel'); if (!panel) return null;
      injectCss();
      var hint = el('v276BestHint');
      if (hint) { try { hint.removeAttribute('data-v276-k'); } catch (eH) { } }
      var title = el('v276BestTitleH');
      if (title) { try { title.removeAttribute('data-v276-k'); } catch (eT) { } if (title.textContent !== t('recTitle')) title.textContent = t('recTitle'); }
      var bar = el('v378BestTabs');
      if (!bar) {
        bar = document.createElement('div'); bar.id = 'v378BestTabs'; bar.className = 'v378SubTabs'; bar.setAttribute('role', 'tablist');
        bar.innerHTML = '<button type="button" class="v378Sub" data-v378-btab="places" role="tab">' + esc(t('recTabPlaces')) + '</button>' +
          '<button type="button" class="v378Sub" data-v378-btab="courses" role="tab">' + esc(t('recTabCourses')) + '</button>';
        var ph = panel.querySelector('.v276ph');
        if (ph && ph.nextSibling) panel.insertBefore(bar, ph.nextSibling); else panel.insertBefore(bar, panel.firstChild);
      }
      var rp = el('v378RecPane');
      if (!rp) {
        rp = document.createElement('div'); rp.id = 'v378RecPane';
        rp.innerHTML =
          '<div class="v378RecField"><input id="v378RecCity" type="text" maxlength="40" autocomplete="off" placeholder="' + esc(t('recCityPh')) + '"></div>' +
          '<div class="v378RecField"><input id="v378RecTitle" type="text" maxlength="60" autocomplete="off" placeholder="' + esc(t('recTitlePh')) + '"></div>' +
          '<div class="v378RecField"><textarea id="v378RecReason" maxlength="500" placeholder="' + esc(t('recReasonPh')) + '"></textarea></div>' +
          '<div class="v378RecField"><textarea id="v378RecTip" maxlength="300" placeholder="' + esc(t('recTipPh')) + '"></textarea></div>' +
          '<div class="v378RecPhotoRow">' +
            '<input type="file" id="v378RecPhotoInput" accept="image/*" hidden>' +
            '<button type="button" class="v378RecPhotoBtn" id="v378RecPhotoBtn">' + esc(t('recPhotoAdd')) + '</button>' +
            '<span class="v378RecPhotoInfo" id="v378RecPhotoInfo"></span>' +
          '</div>' +
          '<div class="v378RecPhotoPrev" id="v378RecPhotoPrev" hidden><img id="v378RecPhotoImg" alt=""><button type="button" class="v378RecPhotoDel" id="v378RecPhotoDel">' + esc(t('recPhotoDel')) + '</button></div>' +
          '<p class="v378RecHint">' + esc(t('recPhotoHint')) + '</p>' +
          '<button type="button" class="v378RecSubmit" id="v378RecSubmit">' + esc(t('recSubmit')) + '</button>' +
          '<div class="v378RecList" id="v378RecList"></div>';
        panel.insertBefore(rp, bar.nextSibling);
      }
      var lb = el('v378RecLightbox');
      if (!lb) {
        lb = document.createElement('div'); lb.id = 'v378RecLightbox'; lb.hidden = true;
        lb.innerHTML = '<button type="button" id="v378RecLightboxX" aria-label="' + esc(t('close')) + '">✕</button><img id="v378RecLightboxImg" alt="">';
        document.body.appendChild(lb);
        /* 라이트박스는 #v276CommModal 밖(body)에 붙으므로 자체 클릭으로 닫는다 */
        lb.addEventListener('click', function (ev) { try { ev.preventDefault(); closeLightbox(); } catch (eL) { } }, true);
      }
      return bar;
    } catch (e) { return null; }
  }

  function paintRecPhoto() {
    var pv = el('v378RecPhotoPrev'), im = el('v378RecPhotoImg'), inf = el('v378RecPhotoInfo');
    if (pv) pv.hidden = !recPhoto.dataUrl;
    if (im && recPhoto.dataUrl) { try { im.src = recPhoto.dataUrl; } catch (e0) { } }
    if (inf) inf.textContent = recPhoto.dataUrl ? (Math.max(1, Math.round(recPhoto.bytes / 1024)) + 'KB') : '';
  }
  function clearRecPhoto() {
    recPhoto.dataUrl = ''; recPhoto.bytes = 0; recPhoto.w = 0;
    try { var gi = el('v378RecPhotoInput'); if (gi) gi.value = ''; } catch (e0) { }
    paintRecPhoto();
  }
  function compressPhoto(file, cb) {
    try {
      if (window.jb285 && typeof jb285.compressFile === 'function') {
        var done = false;
        jb285.compressFile(file, function (res) { done = true; cb(res); });
        return;
      }
    } catch (e0) { }
    try {
      var fr = new FileReader();
      fr.onload = function () {
        var im = new Image();
        im.onload = function () {
          try {
            var w = im.naturalWidth || im.width, h = im.naturalHeight || im.height;
            var sc = Math.min(1, 800 / Math.max(1, w));
            var cw = Math.max(1, Math.round(w * sc)), ch = Math.max(1, Math.round(h * sc));
            var cv = document.createElement('canvas'); cv.width = cw; cv.height = ch;
            var cx = cv.getContext('2d'); cx.fillStyle = '#fff'; cx.fillRect(0, 0, cw, ch); cx.drawImage(im, 0, 0, cw, ch);
            var u = cv.toDataURL('image/jpeg', 0.78);
            cb({ dataUrl: u, bytes: Math.round(u.length * 0.75), w: cw, h: ch });
          } catch (e1) { cb(null); }
        };
        im.onerror = function () { cb(null); };
        im.src = String(fr.result || '');
      };
      fr.onerror = function () { cb(null); };
      fr.readAsDataURL(file);
    } catch (e2) { cb(null); }
  }

  function likeLabel(n) { return t('recLike') + ' ' + (Number(n) || 0); }
  function recCardHtml(it) {
    var liked = !!it.liked;
    var h = '<article class="v378RecCard" data-v378-recid="' + esc(it.id) + '">' +
      '<div class="v378RecCardTop"><div><div class="v378RecCardCity">' + esc(it.city || '') + '</div><h4 class="v378RecCardTtl">' + esc(it.title || '') + '</h4></div><small>' + esc(dtText(it.at)) + '</small></div>' +
      '<p class="v378RecCardBody">' + esc(it.reason || '') + '</p>';
    if (it.tip) h += '<p class="v378RecCardTip">' + esc(it.tip) + '</p>';
    if (it.photo) h += '<img src="' + esc(it.photo) + '" alt="" data-v378-recimg="1">';
    h += '<div class="v378RecActs">' +
      '<button type="button" class="' + (liked ? 'on' : '') + '" data-v378-reclike="' + esc(it.id) + '">' + esc(likeLabel(it.likes)) + '</button>' +
      '<button type="button" class="v378RecAdd' + (it.added ? ' on' : '') + '" data-v378-reccourse="' + esc(it.id) + '"' + (it.added ? ' data-v378-saved="1"' : '') + '>' + esc(it.added ? t('recCourseAdded') : t('recAddCourse')) + '</button>' +
      '<button type="button" class="v378RecDel" data-v378-recdel="' + esc(it.id) + '">' + esc(t('recDel')) + '</button>' +
      '</div></article>';
    return h;
  }
  function paintRecList() {
    try {
      var box = el('v378RecList'); if (!box) return false;
      var list = recsLoad();
      if (!list.length) { box.innerHTML = '<p class="v378RecHint" id="v378RecEmpty">' + esc(t('recEmpty')) + '</p>'; return true; }
      var h = '';
      for (var i = 0; i < list.length; i++) h += recCardHtml(list[i] || {});
      box.innerHTML = h;
      return true;
    } catch (e) { return false; }
  }

  function recSubmit() {
    var city = String((el('v378RecCity') || {}).value || '').trim();
    var title = String((el('v378RecTitle') || {}).value || '').trim();
    var reason = String((el('v378RecReason') || {}).value || '').trim();
    var tip = String((el('v378RecTip') || {}).value || '').trim();
    if (!city) { toast(t('recNeedCity')); return false; }
    if (!title) { toast(t('recNeedTitle')); return false; }
    if (!reason) { toast(t('recNeedReason')); return false; }
    var list = recsLoad();
    var it = { id: 'r' + Date.now().toString(36) + Math.floor(Math.random() * 1e4).toString(36), city: city.slice(0, 40), title: title.slice(0, 60), reason: reason.slice(0, 500), tip: tip.slice(0, 300), photo: recPhoto.dataUrl || '', at: Date.now(), likes: 0, liked: false, nick: myNick() };
    list.unshift(it);
    recsStore(list);
    ['v378RecCity', 'v378RecTitle', 'v378RecReason', 'v378RecTip'].forEach(function (id) { var e = el(id); if (e) e.value = ''; });
    clearRecPhoto();
    paintRecList();
    toast(t('recPosted'));
    hap();
    return true;
  }

  /* 추천 여행지 / 공유 AI 코스 → 내 코스에 담기 (저장 코스 jb276.importAdd 재사용) */
  function addRecToCourse(id) {
    try {
      var list = recsLoad(), it = null;
      for (var i = 0; i < list.length; i++) if (list[i] && String(list[i].id) === String(id)) { it = list[i]; break; }
      if (!it) return false;
      var course = {
        title: String(it.title || it.city || t('recTitle')).slice(0, 60), dest: String(it.city || '').slice(0, 40), style: '', pace: 'relaxed',
        days: [{ day: 1, date: todayKey(), title: String(it.title || '').slice(0, 60), area: String(it.city || '').slice(0, 40), returnKm: 0,
          stops: [{ slot: 'morning', time: '', name: String(it.title || it.city || '').slice(0, 60), desc: String(it.reason || '').slice(0, 500), tip: String(it.tip || '').slice(0, 300) }] }]
      };
      var added = null;
      if (window.jb276 && typeof jb276.importAdd === 'function') added = jb276.importAdd(course);
      else if (window.jb215 && jb215.v261 && typeof jb215.v261.savedStore === 'function') { var cur = jb215.v261.savedLoad() || []; cur.unshift(course); jb215.v261.savedStore(cur); added = course; }
      if (!added) { toast(t('recNoCourse')); return false; }
      try { if (window.jb215 && jb215.v261 && typeof jb215.v261.savedPaint === 'function') jb215.v261.savedPaint(); } catch (e0) { }
      /* 버튼 피드백 — 같은 카드에서 다시 눌러도 중복 저장되지 않게 담김 표시(저장 + 다시 그리기) */
      try {
        it.added = true;
        var all = recsLoad();
        for (var a = 0; a < all.length; a++) if (all[a] && String(all[a].id) === String(id)) all[a].added = true;
        recsStore(all);
        paintRecList();
      } catch (eR) { }
      toast(t('recCourseAdded'));
      hap();
      return true;
    } catch (e) { toast(t('recNoCourse')); return false; }
  }

  function paintBestTabs() {
    try {
      var panel = el('v276BestPanel'); if (!panel) return false;
      var bar = ensureRecPanel(); if (!bar) return false;
      var modal = el('v276CommModal');
      var open = !!(modal && !modal.hidden);
      var panelNow = '';
      try { panelNow = commPanel(); } catch (e0) { }
      var on = open && panelNow === 'best';
      var bP = bar.querySelector('[data-v378-btab="places"]'), bC = bar.querySelector('[data-v378-btab="courses"]');
      if (bP) { bP.classList.toggle('on', bestTab === 'places'); bP.setAttribute('aria-selected', bestTab === 'places' ? 'true' : 'false'); }
      if (bC) { bC.classList.toggle('on', bestTab === 'courses'); bC.setAttribute('aria-selected', bestTab === 'courses' ? 'true' : 'false'); }
      var hint = el('v276BestHint');
      if (hint) { var ht = bestTab === 'courses' ? t('recHintCourses') : t('recHintPlaces'); if (hint.textContent !== ht) hint.textContent = ht; if (hint.hidden !== !on) hint.hidden = !on; }
      var rp = el('v378RecPane'); if (rp) rp.hidden = (bestTab !== 'places');
      var list = el('v276BestList'); if (list) {
        list.classList.toggle('v378Hide', bestTab !== 'courses');
        var arts = qsa('article.v276post', list);
        var shown = 0;
        for (var i = 0; i < arts.length; i++) {
          var isAI = !!(arts[i].querySelector('.v288AiBadge') || arts[i].querySelector('[data-v288-save-course]'));
          arts[i].classList.toggle('v378Hide', !isAI);
          if (isAI) shown++;
        }
        var emp = el('v378RecCourseEmpty');
        if (!emp) {
          emp = document.createElement('p'); emp.id = 'v378RecCourseEmpty'; emp.className = 'v378RecHint';
          if (list.parentNode) list.parentNode.insertBefore(emp, list.nextSibling);
        }
        emp.hidden = !(on && bestTab === 'courses' && shown === 0);
        emp.textContent = t('shareCourseEmpty');
      }
      if (on && bestTab === 'places') paintRecList();
      return true;
    } catch (e) { return false; }
  }
  function setBestTab(tab) {
    bestTab = (tab === 'courses') ? 'courses' : 'places';
    try {
      if (bestTab === 'courses') { try { if (window.jb276 && jb276.bestPaint) jb276.bestPaint(); } catch (e0) { } }
      paintBestTabs();
    } catch (e) { }
    return bestTab;
  }

  /* ---------- 클릭 · 입력 위임 ---------- */
  function openLightbox(src) {
    try {
      var lb = el('v378RecLightbox'), im = el('v378RecLightboxImg');
      if (!lb || !im || !src) return false;
      im.src = src; lb.hidden = false; return true;
    } catch (e) { return false; }
  }
  function closeLightbox() { var lb = el('v378RecLightbox'); if (lb) lb.hidden = true; }

  function onPanelClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var b;
      b = tg.closest('[data-v378-ssub]');
      if (b) { ev.preventDefault(); ev.stopPropagation(); setShareSub(b.getAttribute('data-v378-ssub')); hap(); return; }
      b = tg.closest('[data-v378-btab]');
      if (b) { ev.preventDefault(); ev.stopPropagation(); setBestTab(b.getAttribute('data-v378-btab')); hap(); return; }
      if (tg.closest('#v276BestBack')) {
        /* 돌아가기 — 패널 안 추천 여행지 상태는 유지, 패널만 닫는다 (스택은 백스택 모듈이 정리) */
        ev.preventDefault(); ev.stopPropagation();
        try { if (window.jb276 && jb276.panelBack) jb276.panelBack(); } catch (e0) { }
        return;
      }
      /* 추천 여행지 — 사진 */
      if (tg.closest('#v378RecPhotoBtn')) { ev.preventDefault(); var gi = el('v378RecPhotoInput'); if (gi && gi.click) gi.click(); return; }
      if (tg.closest('#v378RecPhotoDel')) { ev.preventDefault(); clearRecPhoto(); return; }
      if (tg.closest('#v378RecPhotoImg')) { ev.preventDefault(); openLightbox(recPhoto.dataUrl); return; }
      if (tg.closest('#v378RecSubmit')) { ev.preventDefault(); recSubmit(); return; }
      b = tg.closest('[data-v378-recimg]');
      if (b) { ev.preventDefault(); var card = b.closest('[data-v378-recid]'); var src = b.getAttribute('src') || ''; openLightbox(src); return; }
      b = tg.closest('[data-v378-reclike]');
      if (b) {
        ev.preventDefault(); ev.stopPropagation();
        var list = recsLoad(), id = b.getAttribute('data-v378-reclike'), found = null;
        for (var i = 0; i < list.length; i++) if (list[i] && String(list[i].id) === String(id)) { found = list[i]; break; }
        if (found) {
          found.liked = !found.liked;
          found.likes = Math.max(0, (Number(found.likes) || 0) + (found.liked ? 1 : -1));
          recsStore(list); paintRecList(); hap();
        }
        return;
      }
      b = tg.closest('[data-v378-reccourse]');
      if (b) { ev.preventDefault(); ev.stopPropagation(); addRecToCourse(b.getAttribute('data-v378-reccourse')); return; }
      b = tg.closest('[data-v378-recdel]');
      if (b) {
        ev.preventDefault(); ev.stopPropagation();
        var id2 = b.getAttribute('data-v378-recdel');
        recsStore(recsLoad().filter(function (x) { return !(x && String(x.id) === String(id2)); }));
        paintRecList(); toast(t('recDelDone')); return;
      }
      if (tg.closest('#v378RecLightbox') || tg.closest('#v378RecLightboxX')) { ev.preventDefault(); closeLightbox(); return; }
      /* 공유 일기 「내 일기로 저장」 (v375 버튼과 같은 동작을 우리 라벨로도 보장) */
      b = tg.closest('[data-v377-save-diary]');
      if (b) {
        if (window.jb375 && typeof jb375.saveSharedDiaryFromArticle === 'function') {
          ev.preventDefault(); ev.stopPropagation();
          jb375.saveSharedDiaryFromArticle(b);
          return;
        }
      }
    } catch (e) { }
  }

  function onPanelChange(ev) {
    try {
      var tg = ev && ev.target; if (!tg) return;
      if (tg.id === 'v378RecPhotoInput') {
        var f = tg.files && tg.files[0];
        try { tg.value = ''; } catch (e0) { }
        if (!f) return;
        compressPhoto(f, function (res) {
          if (!res || !res.dataUrl) return;
          recPhoto.dataUrl = res.dataUrl; recPhoto.bytes = Number(res.bytes) || 0; recPhoto.w = Number(res.w) || 0;
          paintRecPhoto();
        });
      }
    } catch (e) { }
  }

  /* ---------- 관찰(틱) — 다른 모듈이 다시 그려도 라벨·하위 탭·추천 여행지 상태를 맞춘다 ---------- */
  var lastTopTabSig = '';
  function tick() {
    try {
      var cm = el('v276CommModal');
      if (!cm || cm.hidden) return;
      injectCss();
      tidyTopTab();
      var panel = '';
      try { panel = commPanel(); } catch (e0) { }
      if (panel === 'share') paintShareSub();
      else {
        var bar = el('v378ShareSubTabs'); if (bar && !bar.hidden) bar.hidden = true;
      }
      if (panel === 'best') {
        if (el('v378BestTabs')) {
          /* 데이터가 새로 그려졌을 수 있으니 목록 상태만 가볍게 맞춘다 */
          paintBestTabs();
        } else {
          paintBestTabs();
        }
      }
    } catch (e1) { }
  }

  function init() {
    try { injectCss(); } catch (e0) { }
    try { patchLabels(); } catch (e1) { }
    try { ensureShareSubTabs(); ensureRecPanel(); } catch (e2) { }
    try {
      var panel = el('v276SharePanel');
      if (panel && !panel.__v378bind) { panel.__v378bind = true; panel.addEventListener('click', onPanelClick, true); panel.addEventListener('change', onPanelChange, true); }
      var bp = el('v276BestPanel');
      if (bp && !bp.__v378bind) { bp.__v378bind = true; bp.addEventListener('click', onPanelClick, true); bp.addEventListener('change', onPanelChange, true); }
      var cm = el('v276CommModal');
      if (cm && !cm.__v378bind) { cm.__v378bind = true; cm.addEventListener('click', onPanelClick, true); }
    } catch (e3) { }
    /* 목록 다시 그리기(비동기 피드 로드 등) 뒤 하위 탭 필터 재적용 */
    try {
      if (typeof MutationObserver !== 'undefined') {
        var dl = el('v276DiaryList');
        if (dl && !dl.__v378mo) { dl.__v378mo = true; var mo = new MutationObserver(function () { setTimeout(paintShareSub, 40); }); mo.observe(dl, { childList: true }); }
        var bl = el('v276BestList');
        if (bl && !bl.__v378mo) { bl.__v378mo = true; var mo2 = new MutationObserver(function () { setTimeout(paintBestTabs, 40); }); mo2.observe(bl, { childList: true }); }
        var tb = el('v375DTabs');
        if (tb && !tb.__v378mo) { tb.__v378mo = true; var mo3 = new MutationObserver(function () { tidyTopTab(); }); mo3.observe(tb, { childList: true, subtree: true, characterData: true }); }
      }
    } catch (e4) { }
    try { patchLabels(); if (window.jb276 && jb276.paintLabels) jb276.paintLabels(); } catch (e5) { }
    try {
      setInterval(function () {
        try { if (typeof window.v338PollSkip === 'function' && window.v338PollSkip('v378Comm')) return; } catch (eP) { }
        tick();
      }, 260);
    } catch (e6) { }
    try { setTimeout(function () { try { patchLabels(); if (window.jb276 && jb276.paintLabels) jb276.paintLabels(); ensureShareSubTabs(); ensureRecPanel(); tick(); } catch (e7) { } }, 500); } catch (e8) { }
  }

  window.jb378Community = {
    version: VERSION, T: T, t: t,
    state: function () { return { shareSub: shareSub, bestTab: bestTab }; },
    setShareSub: setShareSub, setBestTab: setBestTab, paintShareSub: paintShareSub, paintBestTabs: paintBestTabs,
    recsLoad: recsLoad, recsStore: recsStore, recSubmit: recSubmit, addRecToCourse: addRecToCourse,
    patchLabels: patchLabels, tick: tick, _photo: recPhoto, _form: function () { return {}; }
  };
  try {
    if (typeof document !== 'undefined') {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
      else init();
    }
  } catch (eI) { }
})();
