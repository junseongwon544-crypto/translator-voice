/* =====================================================================
   v375 ① 실기기 수정 모음 (modules/v375-fixes.js · v347-gems v375-loader 가 불러온다 · index.html 무증가)
     1. 🍽️ v285 맛집 후기 raw i18n 키 누출 긴급 수정 — V285_T 사전을 활성 V215_I18N 에 강제 병합 + 열릴 때 재번역
        + 닫기 버튼을 텍스트 대신 깔끔한 × SVG 아이콘으로 · 전수 스캔에서 빠진 키(close · v232YtAutoResumeBtn) 보충
     2. 🌏 여행자 커뮤니티 서브 화면 거대 공백 제거 — 서브 패널이 열리면 메인 배너·TRAVEL VOICE 푸터·홈 전용 줄 숨김
        (margin-top:auto 는 커뮤니티 메인 홈일 때만) + 커뮤니티 메인 상단에 항공 특가·날씨 알림 바 미러(#v375CommSlot)
     3. 📔 여행 비서 → 여행 일기 통합 — 비서 격자의 여행 일기 아이콘 숨김 · 커뮤니티 일기·코스 안에
        [내 일기] · [AI 코스] · [여행기·코스] 3탭 (AI 여행일기 생성은 보류 유지)
     4. 🛂 입국 패스(PRO 배지 제거·무료 개방) · 🎓 AI 튜터 PRO 배지 우상단 안쪽 재배치
     5. 🛍️ AI 쇼핑 결과 — 우상단 ✕ 닫기 + 바깥 어두운 영역 탭 닫기 · 주황 「아마존에서 찾기」 중복 제거(아마존 1개만)
     6. 🔐 미로그인 첫 터치 Google 연동 안내 팝업 — BeeChat 핵심 액션 · 커뮤니티 작성 액션
        「구글 계정 연동 후 사용할 수 있어요」 [Google로 로그인] [닫기] → 로그인 완료 시 「연동되었습니다」 + 원래 액션 재개
   ===================================================================== */
(function () {
  'use strict';
  var VERSION = 375;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];

  function lang() {
    var l = 'ko';
    try { l = String(localStorage.getItem('ui_lang_v1') || 'ko'); } catch (e) { }
    if (l.indexOf('zh') === 0) l = 'zh';
    if (LANGS.indexOf(l) < 0) l = 'ko';
    return l;
  }
  function L(row) { return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qsa(sel, root) { try { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function toast(m) {
    try { if (window.jb372 && typeof window.jb372.queueToast === 'function') { window.jb372.queueToast(m); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
    try { var te = el('toast'); if (te) { te.textContent = String(m); te.classList.add('on'); } } catch (e2) { }
  }
  function hap(kind) { try { if (window.jb374Haptic) window.jb374Haptic(kind || 'tap'); } catch (e) { } }
  function bridge() { try { return window.AndroidBridge || null; } catch (e) { return null; } }

  var T = {
    gateTitle: { ko: '구글 계정 연동 후 사용할 수 있어요', en: 'Link your Google account to use this', ja: 'Google アカウントを連携すると使えます', zh: '关联 Google 账号后即可使用', th: 'เชื่อมต่อบัญชี Google แล้วจึงใช้งานได้', vi: 'Liên kết tài khoản Google để sử dụng', es: 'Vincula tu cuenta de Google para usarlo' },
    gateSub: { ko: '구경·읽기는 로그인 없이도 돼요. 쓰기·친구·메시지 같은 기능만 연동이 필요해요.', en: 'Browsing and reading work without signing in. Only writing, friends and messages need it.', ja: '閲覧・読み取りはログインなしでOK。投稿・友だち・メッセージだけ連携が必要です。', zh: '浏览和阅读无需登录，只有发帖、好友和消息需要关联。', th: 'ดูและอ่านได้โดยไม่ต้องเข้าสู่ระบบ เฉพาะการเขียน เพื่อน และข้อความที่ต้องเชื่อมต่อ', vi: 'Xem và đọc không cần đăng nhập. Chỉ viết, bạn bè và tin nhắn cần liên kết.', es: 'Ver y leer no requiere iniciar sesión. Solo escribir, amigos y mensajes lo necesitan.' },
    gateBtn: { ko: 'Google로 로그인', en: 'Sign in with Google', ja: 'Google でログイン', zh: '使用 Google 登录', th: 'เข้าสู่ระบบด้วย Google', vi: 'Đăng nhập bằng Google', es: 'Iniciar sesión con Google' },
    gateClose: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar' },
    linked: { ko: '연동되었습니다', en: 'Linked', ja: '連携しました', zh: '已关联', th: 'เชื่อมต่อแล้ว', vi: 'Đã liên kết', es: 'Vinculado' },
    dtabMy: { ko: '내 일기', en: 'My diary', ja: 'マイ日記', zh: '我的日记', th: 'ไดอารี่ของฉัน', vi: 'Nhật ký của tôi', es: 'Mi diario' },
    dtabAi: { ko: 'AI 코스', en: 'AI course', ja: 'AIコース', zh: 'AI 路线', th: 'เส้นทาง AI', vi: 'Lộ trình AI', es: 'Ruta IA' },
    dtabTrips: { ko: '여행기·코스', en: 'Trip logs·courses', ja: '旅日記・コース', zh: '游记·路线', th: 'บันทึก·เส้นทาง', vi: 'Nhật ký·lộ trình', es: 'Diarios·rutas' },
    myHint: { ko: '나만 보는 비공개 일기도, 여행자들과 나누는 공유 일기도 여기에 적어 두세요', en: 'Write private diaries only you can see, or share one with travelers', ja: '自分だけの非公開日記も、旅行者と共有する日記もここに書けます', zh: '只给自己看的私密日记，或与旅行者分享的日记，都在这里写', th: 'เขียนไดอารี่ส่วนตัวหรือแชร์ให้นักเดินทางที่นี่', vi: 'Viết nhật ký riêng tư hoặc chia sẻ với du khách tại đây', es: 'Escribe diarios privados o comparte uno con los viajeros aquí' },
    myTitlePh: { ko: '제목 (예: 방콕 첫째 날)', en: 'Title (e.g. Bangkok day 1)', ja: 'タイトル（例：バンコク初日）', zh: '标题（例：曼谷第一天）', th: 'หัวเรื่อง (เช่น วันแรกในกรุงเทพฯ)', vi: 'Tiêu đề (vd: Ngày 1 ở Bangkok)', es: 'Título (p. ej. Bangkok día 1)' },
    myBodyPh: { ko: '오늘의 여행 일기를 적어 주세요', en: 'Write today’s travel diary', ja: '今日の旅日記を書いてください', zh: '写写今天的旅行日记', th: 'เขียนไดอารี่วันนี้', vi: 'Viết nhật ký hôm nay', es: 'Escribe el diario de hoy' },
    myPrivate: { ko: '🔒 비공개 (나만 보기)', en: '🔒 Private (only me)', ja: '🔒 非公開（自分のみ）', zh: '🔒 私密（仅自己）', th: '🔒 ส่วนตัว (เฉพาะฉัน)', vi: '🔒 Riêng tư (chỉ tôi)', es: '🔒 Privado (solo yo)' },
    myShare: { ko: '📤 공유 (커뮤니티에 올리기)', en: '📤 Share (post to community)', ja: '📤 共有（コミュニティに投稿）', zh: '📤 分享（发布到社区）', th: '📤 แชร์ (โพสต์ในชุมชน)', vi: '📤 Chia sẻ (đăng lên cộng đồng)', es: '📤 Compartir (publicar en la comunidad)' },
    mySave: { ko: '💾 일기 저장', en: '💾 Save diary', ja: '💾 日記を保存', zh: '💾 保存日记', th: '💾 บันทึกไดอารี่', vi: '💾 Lưu nhật ký', es: '💾 Guardar diario' },
    myEmpty: { ko: '아직 적은 일기가 없어요 · 첫 일기를 남겨 보세요', en: 'No diaries yet · write your first one', ja: 'まだ日記がありません · 最初の日記を書きましょう', zh: '还没有日记 · 写下第一篇吧', th: 'ยังไม่มีไดอารี่ · เขียนไดอารี่แรกเลย', vi: 'Chưa có nhật ký · hãy viết bài đầu tiên', es: 'Aún no hay diarios · escribe el primero' },
    mySaved: { ko: '일기를 저장했어요', en: 'Diary saved', ja: '日記を保存しました', zh: '已保存日记', th: 'บันทึกไดอารี่แล้ว', vi: 'Đã lưu nhật ký', es: 'Diario guardado' },
    myShared: { ko: '여행자들과 공유했어요', en: 'Shared with travelers', ja: '旅行者と共有しました', zh: '已与旅行者分享', th: 'แชร์ให้นักเดินทางแล้ว', vi: 'Đã chia sẻ với du khách', es: 'Compartido con los viajeros' },
    myNeedTitle: { ko: '제목을 먼저 적어 주세요', en: 'Type a title first', ja: '先にタイトルを入力してください', zh: '请先填写标题', th: 'กรอกหัวเรื่องก่อน', vi: 'Hãy nhập tiêu đề trước', es: 'Escribe primero un título' },
    myDel: { ko: '삭제', en: 'Delete', ja: '削除', zh: '删除', th: 'ลบ', vi: 'Xóa', es: 'Eliminar' },
    myDeleted: { ko: '일기를 삭제했어요', en: 'Diary deleted', ja: '日記を削除しました', zh: '已删除日记', th: 'ลบไดอารี่แล้ว', vi: 'Đã xóa nhật ký', es: 'Diario eliminado' },
    myPrivateTag: { ko: '🔒 비공개', en: '🔒 Private', ja: '🔒 非公開', zh: '🔒 私密', th: '🔒 ส่วนตัว', vi: '🔒 Riêng tư', es: '🔒 Privado' },
    mySharedTag: { ko: '📤 공유됨', en: '📤 Shared', ja: '📤 共有済み', zh: '📤 已分享', th: '📤 แชร์แล้ว', vi: '📤 Đã chia sẻ', es: '📤 Compartido' },
    aiHint: { ko: '항공권 · 숙소를 반영해 AI가 여행 코스를 짜 줘요 · 다른 여행자의 코스는 아래 공유 코드로 가져올 수 있어요', en: 'AI builds a route from your flight and hotel · import other travelers’ courses with a share code below', ja: '航空券・宿泊を反映して AI がコースを作ります · 他の旅行者のコースは下の共有コードで取り込めます', zh: 'AI 会结合机票和住宿规划路线 · 下方分享代码可导入其他旅行者的路线', th: 'AI จะวางเส้นทางจากเที่ยวบินและที่พัก · นำเข้าเส้นทางของนักเดินทางท่านอื่นได้ด้วยโค้ดแชร์ด้านล่าง', vi: 'AI lên lộ trình dựa trên vé máy bay và khách sạn · nhập lộ trình của người khác bằng mã chia sẻ bên dưới', es: 'La IA crea una ruta según tu vuelo y hotel · importa rutas de otros viajeros con el código de abajo' },
    aiBtn: { ko: '✨ AI 여행 코스 짜기', en: '✨ Plan an AI course', ja: '✨ AI 旅行コースを作る', zh: '✨ 规划 AI 路线', th: '✨ วางเส้นทาง AI', vi: '✨ Tạo lộ trình AI', es: '✨ Crear ruta IA' },
    fltAll: { ko: '전체', en: 'All', ja: 'すべて', zh: '全部', th: 'ทั้งหมด', vi: 'Tất cả', es: 'Todo' },
    fltBest: { ko: '🏆 베스트', en: '🏆 Best', ja: '🏆 ベスト', zh: '🏆 精选', th: '🏆 ยอดนิยม', vi: '🏆 Hay nhất', es: '🏆 Mejores' },
    fltEmpty: { ko: '아직 좋아요가 많은 여행기가 없어요', en: 'No popular trip logs yet', ja: 'まだ人気の旅日記がありません', zh: '还没有热门的游记', th: 'ยังไม่มีบันทึกยอดนิยม', vi: 'Chưa có nhật ký nổi bật', es: 'Aún no hay diarios populares' },
    closeAria: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar' }
  };
  function t(k) { var r = T[k] || {}; return r[lang()] || r.en || r.ko || k; }

  /* =====================================================================
     1. 🍽️ v285 맛집 후기 i18n 누출 수정 — V285_T 를 활성 V215_I18N 에 강제 병합
     ===================================================================== */
  var V285_T = {

    v285FoodTitle:{ko:'🍽️ 맛집 후기', en:'🍽️ Food reviews', ja:'🍽️ グルメ口コミ', zh:'🍽️ 美食评价', th:'🍽️ รีวิวอร่อย', vi:'🍽️ Đánh giá quán ăn', es:'🍽️ Reseñas de comida'},
    v285FoodSub:{ko:'현지에서 직접 먹어 본 맛집을 나눠 주세요 · 사진 1장은 자동으로 가로 800px로 줄여 올라가요', en:'Share places you actually ate at · one photo is resized to 800px wide automatically', ja:'実際に食べてきたお店を共有しましょう · 写真1枚は自動的に横幅800pxに縮小されます', zh:'分享你亲自吃过的美食店 · 一张照片会自动缩小到宽800px', th:'แชร์ร้านอร่อยที่คุณเคยกินจริง · รูป 1 รูปจะถูกย่อเหลือกว้าง 800px อัตโนมัติ', vi:'Chia sẻ quán bạn đã thực sự ăn · ảnh 1 tấm tự động thu còn rộng 800px', es:'Comparte lugares donde comiste de verdad · una foto se reduce sola a 800 px de ancho'},
    v285FoodShopPh:{ko:'가게명', en:'Place name', ja:'お店の名前', zh:'店名', th:'ชื่อร้าน', vi:'Tên quán', es:'Nombre del lugar'},
    v285FoodCityPh:{ko:'도시 / 지역', en:'City / area', ja:'都市・地域', zh:'城市／地区', th:'เมือง / พื้นที่', vi:'Thành phố / khu vực', es:'Ciudad / zona'},
    v285FoodRatingLab:{ko:'별점', en:'Rating', ja:'評価', zh:'评分', th:'คะแนน', vi:'Đánh giá', es:'Puntuación'},
    v285FoodTagsLab:{ko:'한줄 태그', en:'One-line tags', ja:'一行タグ', zh:'一行标签', th:'แท็กสั้นๆ', vi:'Thẻ một dòng', es:'Etiquetas'},
    v285FoodBodyPh:{ko:'짧은 후기 — 가격·맛·분위기·팁을 적어 주세요', en:'Short review — price, taste, vibe or tips', ja:'短い口コミ — 価格・味・雰囲気・コツを書いてください', zh:'简短评价——写写价格、味道、氛围或小贴士', th:'รีวิวสั้นๆ — ราคา รสชาติ บรรยากาศ หรือทิป', vi:'Đánh giá ngắn — giá, vị, không khí hoặc mẹo', es:'Reseña corta: precio, sabor, ambiente o consejos'},
    v285FoodMapPh:{ko:'구글맵 링크 (선택 · 비우면 가게 이름으로 검색)', en:'Google Maps link (optional · we search by place name if empty)', ja:'Google マップのリンク（任意・空欄なら店名で検索）', zh:'谷歌地图链接（可选 · 留空则按店名搜索）', th:'ลิงก์ Google Maps (ไม่บังคับ · เว้นว่างแล้วค้นด้วยชื่อร้าน)', vi:'Liên kết Google Maps (tùy chọn · để trống sẽ tìm theo tên quán)', es:'Enlace de Google Maps (opcional · si está vacío buscamos por el nombre)'},
    v285FoodPhotoBtn:{ko:'📷 사진 1장 첨부', en:'📷 Add one photo', ja:'📷 写真を1枚添付', zh:'📷 添加一张照片', th:'📷 แนบรูป 1 รูป', vi:'📷 Đính kèm 1 ảnh', es:'📷 Añadir una foto'},
    v285FoodPhotoInfo:{ko:'✓ {kb}KB · 가로 {w}px', en:'✓ {kb}KB · {w}px wide', ja:'✓ {kb}KB · 横幅 {w}px', zh:'✓ {kb}KB · 宽 {w}px', th:'✓ {kb}KB · กว้าง {w}px', vi:'✓ {kb}KB · rộng {w}px', es:'✓ {kb}KB · {w}px de ancho'},
    v285FoodPhotoDelete:{ko:'✕ 사진 빼기', en:'✕ Remove photo', ja:'✕ 写真を外す', zh:'✕ 移除照片', th:'✕ เอารูปออก', vi:'✕ Bỏ ảnh', es:'✕ Quitar foto'},
    v285FoodPhotoFail:{ko:'사진을 읽지 못했어요 · 다른 사진으로 해 보세요', en:'Could not read the photo · try another one', ja:'写真を読み込めませんでした · 別の写真で試してください', zh:'无法读取照片 · 请换一张试试', th:'อ่านรูปไม่สำเร็จ · ลองรูปอื่น', vi:'Không đọc được ảnh · hãy thử ảnh khác', es:'No se pudo leer la foto · prueba con otra'},
    v285FoodPhotoLocalWarn:{ko:'📷 사진은 기기 저장 공간이 부족해 빼고 저장했어요 · 서버 연결 후에는 사진도 함께 올라가요', en:'📷 Saved without the photo because device storage was full · photos upload once the server is connected', ja:'📷 端末の保存容量が足りないため写真なしで保存しました · サーバー接続後は写真も一緒に上がります', zh:'📷 设备存储空间不足，已不带照片保存 · 连接服务器后照片也会一起上传', th:'📷 พื้นที่เก็บข้อมูลเต็ม จึงบันทึกโดยไม่มีรูป · เมื่อเชื่อมเซิร์ฟเวอร์แล้วรูปจะอัปโหลดด้วย', vi:'📷 Đã lưu không kèm ảnh vì bộ nhớ máy đầy · khi có máy chủ ảnh cũng sẽ được tải lên', es:'📷 Guardado sin la foto porque no queda espacio · cuando haya servidor la foto también se sube'},
    v285FoodSubmit:{ko:'등록', en:'Post', ja:'投稿', zh:'发布', th:'โพสต์', vi:'Đăng', es:'Publicar'},
    v285FoodPosted:{ko:'🍽️ 맛집 후기를 등록했어요', en:'🍽️ Food review posted', ja:'🍽️ グルメ口コミを投稿しました', zh:'🍽️ 已发布美食评价', th:'🍽️ โพสต์รีวิวอร่อยแล้ว', vi:'🍽️ Đã đăng đánh giá quán ăn', es:'🍽️ Reseña publicada'},
    v285FoodNeedShop:{ko:'가게명을 적어 주세요', en:'Please enter the place name', ja:'お店の名前を入力してください', zh:'请填写店名', th:'กรุณากรอกชื่อร้าน', vi:'Hãy nhập tên quán', es:'Escribe el nombre del lugar'},
    v285FoodNeedCity:{ko:'도시를 적어 주세요', en:'Please enter the city', ja:'都市を入力してください', zh:'请填写城市', th:'กรุณากรอกเมือง', vi:'Hãy nhập thành phố', es:'Escribe la ciudad'},
    v285FoodNeedBody:{ko:'짧은 후기를 적어 주세요', en:'Please write a short review', ja:'短い口コミを書いてください', zh:'请写一句简短评价', th:'กรุณาเขียนรีวิวสั้นๆ', vi:'Hãy viết đánh giá ngắn', es:'Escribe una reseña corta'},
    v285FoodNeedRating:{ko:'별점을 1~5점으로 골라 주세요', en:'Please choose a rating from 1 to 5', ja:'評価を1〜5で選んでください', zh:'请选择1~5星评分', th:'กรุณาเลือกคะแนน 1-5', vi:'Hãy chọn đánh giá từ 1 đến 5', es:'Elige una puntuación del 1 al 5'},
    v285FoodFilterBad:{ko:'욕설·광고가 들어가 등록할 수 없어요', en:'Cannot post: contains blocked words or ads', ja:'暴言・広告が含まれているため投稿できません', zh:'含有辱骂或广告内容，无法发布', th:'มีคำหยาบหรือโฆษณา จึงโพสต์ไม่ได้', vi:'Không thể đăng: chứa từ ngữ thô tục hoặc quảng cáo', es:'No se puede publicar: contiene palabras ofensivas o anuncios'},
    v285FoodFilterPii:{ko:'개인정보(전화번호·여권번호 등)는 적을 수 없어요', en:'Personal info (phone, passport no., etc.) cannot be posted', ja:'個人情報（電話番号・パスポート番号など）は書けません', zh:'不能填写个人信息（电话号码、护照号码等）', th:'ห้ามเขียนข้อมูลส่วนตัว (เบอร์โทร เลขพาสปอร์ต ฯลฯ)', vi:'Không được ghi thông tin cá nhân (số điện thoại, hộ chiếu...)', es:'No se puede publicar información personal (teléfono, pasaporte, etc.)'},
    v285FoodFilterAd:{ko:'광고·홍보·링크는 등록할 수 없어요', en:'Ads, promotions or links cannot be posted', ja:'広告・宣伝・リンクは投稿できません', zh:'不能发布广告、推广或链接', th:'ห้ามโพสต์โฆษณา โปรโมชัน หรือลิงก์', vi:'Không được đăng quảng cáo, khuyến mãi hoặc liên kết', es:'No se pueden publicar anuncios, promociones o enlaces'},
    v285FoodModeOff:{ko:'🧪 서버 연결 준비 중이에요 (로컬 미리보기 모드)', en:'🧪 Server is not ready yet (local preview mode)', ja:'🧪 サーバー接続の準備中です（ローカルプレビューモード）', zh:'🧪 服务器连接准备中（本地预览模式）', th:'🧪 กำลังเตรียมเชื่อมต่อเซิร์ฟเวอร์ (โหมดพรีวิวในเครื่อง)', vi:'🧪 Đang chuẩn bị máy chủ (chế độ xem trước cục bộ)', es:'🧪 Servidor en preparación (modo de vista previa local)'},
    v285FoodModeOn:{ko:'🟢 맛집 후기 서버 연결됨', en:'🟢 Food reviews server connected', ja:'🟢 グルメ口コミサーバーに接続済み', zh:'🟢 已连接美食评价服务器', th:'🟢 เชื่อมต่อเซิร์ฟเวอร์รีวิวอร่อยแล้ว', vi:'🟢 Đã kết nối máy chủ đánh giá quán ăn', es:'🟢 Servidor de reseñas conectado'},
    v285FoodAll:{ko:'전체', en:'All', ja:'すべて', zh:'全部', th:'ทั้งหมด', vi:'Tất cả', es:'Todo'},
    v285FoodLike:{ko:'👍 도움됐어요', en:'👍 Helpful', ja:'👍 参考になった', zh:'👍 有帮助', th:'👍 มีประโยชน์', vi:'👍 Hữu ích', es:'👍 Útil'},
    v285FoodMap:{ko:'🗺️ 구글맵', en:'🗺️ Google Maps', ja:'🗺️ Google マップ', zh:'🗺️ 谷歌地图', th:'🗺️ Google Maps', vi:'🗺️ Google Maps', es:'🗺️ Google Maps'},
    v285FoodEmpty:{ko:'아직 후기가 없어요 · 첫 맛집 후기를 남겨 보세요', en:'No reviews yet · be the first to share', ja:'まだ口コミがありません · 最初の口コミを書いてみましょう', zh:'还没有评价 · 来发第一条美食评价吧', th:'ยังไม่มีรีวิว · มาแชร์รีวิวแรกกัน', vi:'Chưa có đánh giá · hãy là người đầu tiên', es:'Aún no hay reseñas · sé el primero'},
    v285FoodMail:{ko:'✉️ 문의 이메일', en:'✉️ Contact email', ja:'✉️ 問い合わせメール', zh:'✉️ 联系邮箱', th:'✉️ อีเมลติดต่อ', vi:'✉️ Email liên hệ', es:'✉️ Correo de contacto'},
    v285FoodClose:{ko:'✕ 닫기', en:'✕ Close', ja:'✕ 閉じる', zh:'✕ 关闭', th:'✕ ปิด', vi:'✕ Đóng', es:'✕ Cerrar'},
    v285TagSolo:{ko:'#혼밥', en:'#Solo', ja:'#一人飯', zh:'#一个人吃', th:'#กินคนเดียว', vi:'#Ăn một mình', es:'#Solo'},
    v285TagValue:{ko:'#가성비', en:'#Good value', ja:'#コスパ', zh:'#性价比', th:'#คุ้มค่า', vi:'#Đáng tiền', es:'#Buen precio'},
    v285TagKorean:{ko:'#한국어메뉴', en:'#Korean menu', ja:'#韓国語メニュー', zh:'#韩语菜单', th:'#เมนูภาษาเกาหลี', vi:'#Menu tiếng Hàn', es:'#Menú en coreano'},
    v285TagCard:{ko:'#카드가능', en:'#Card OK', ja:'#カード可', zh:'#可刷卡', th:'#รับบัตร', vi:'#Nhận thẻ', es:'#Aceptan tarjeta'},
    v285TagWait:{ko:'#웨이팅', en:'#Wait', ja:'#行列', zh:'#排队', th:'#ต่อคิว', vi:'#Xếp hàng', es:'#Cola'},
    v285Seed1Shop:{ko:'팟타이 카오산', en:'Pad Thai Khaosan', ja:'パッタイ カオサン', zh:'考山路泰式炒河粉', th:'ผัดไทย ข้าวสาร', vi:'Pad Thai Khaosan', es:'Pad Thai Khaosan'},
    v285Seed1City:{ko:'방콕', en:'Bangkok', ja:'バンコク', zh:'曼谷', th:'กรุงเทพฯ', vi:'Bangkok', es:'Bangkok'},
    v285Seed1Body:{ko:'반타이·팟타이 등 야시장 옆 노점 · 현금만 되고 가격 착해요. 저녁 7시 전에 가면 줄이 짧아요.', en:'Street stall near the night market · cash only, great price. Go before 7pm to skip the queue.', ja:'ナイトマーケット横の屋台 · 現金のみで安い。19時前なら並びが短いです。', zh:'夜市旁的摊位 · 只收现金，价格实惠。晚上7点前去人少。', th:'แผงลอยข้างตลาดกลางคืน · รับเฉพาะเงินสด ราคาดี ก่อน 3 ทุ่มคิวสั้น', vi:'Quầy vỉa hè cạnh chợ đêm · chỉ nhận tiền mặt, giá rẻ. Đi trước 19h để đỡ xếp hàng.', es:'Puesto junto al mercado nocturno · solo efectivo, buen precio. Ve antes de las 19 h y evitas la cola.'},
    v285Seed2Shop:{ko:'이치란 도톤보리점', en:'Ichiran Dotonbori', ja:'一蘭 道頓堀店', zh:'一兰 道顿堀店', th:'อิจิรัน โดทงโบริ', vi:'Ichiran Dotonbori', es:'Ichiran Dotonbori'},
    v285Seed2City:{ko:'오사카', en:'Osaka', ja:'大阪', zh:'大阪', th:'โอซาก้า', vi:'Osaka', es:'Osaka'},
    v285Seed2Body:{ko:'24시간 영업 · 1인 칸막이 좌석이라 혼밥하기 편해요. 면 추가는 현금으로 후불이에요.', en:'Open 24h · solo booth seats make it easy to eat alone. Noodle refills are paid in cash at the end.', ja:'24時間営業 · 一人用の仕切り席で気軽に。替え玉は現金で後払いです。', zh:'24小时营业 · 一人隔间座位，独自用餐很方便。加面用现金后付。', th:'เปิด 24 ชม. · มีที่นั่งคั่นกันสำหรับคนเดียว คิดเงินคืนบะหมี่เป็นเงินสดทีหลัง', vi:'Mở 24h · ghế vách ngăn cho 1 người, ăn một mình thoải mái. Gọi thêm mì trả tiền mặt sau.', es:'Abierto 24 h · asientos con separador para comer solo. La recarga de fideos se paga en efectivo al final.'}
  
  };
  var EXTRA_T = {
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar' },
    v232YtAutoResumeBtn: { ko: '⏱️ 이어보기', en: '⏱️ Resume watching', ja: '⏱️ 続きを見る', zh: '⏱️ 继续观看', th: '⏱️ ดูต่อ', vi: '⏱️ Xem tiếp', es: '⏱️ Seguir viendo' }
  };
  function activeI18n() {
    try { if (window.V215_I18N) return window.V215_I18N; } catch (e0) { }
    try { if (window.jb215 && window.jb215.i18n) return window.jb215.i18n; } catch (e1) { }
    return null;
  }
  function mergeI18n() {
    try {
      var I = activeI18n(); if (!I) return false;
      var k;
      for (k in V285_T) if (Object.prototype.hasOwnProperty.call(V285_T, k)) I[k] = V285_T[k];
      for (k in EXTRA_T) if (Object.prototype.hasOwnProperty.call(EXTRA_T, k) && !I[k]) I[k] = EXTRA_T[k];
      return true;
    } catch (e) { return false; }
  }
  var X_SVG = '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true" focusable="false" style="display:block;pointer-events:none"><path d="M5 5l14 14M19 5L5 19" fill="none" stroke="currentColor" stroke-width="2.7" stroke-linecap="round"/></svg>';
  function foodCloseLabel() {
    var r = V285_T.v285FoodClose || {};
    var s = String(r[lang()] || r.ko || '닫기').replace(/^[✕×]\s*/, '').trim();
    return s || t('closeAria');
  }
  function iconifyFoodClose() {
    try {
      var cl = el('v285FoodClose'); if (!cl) return false;
      if (cl.getAttribute('data-v375icon') !== '1' || !cl.querySelector || !cl.querySelector('svg')) {
        cl.innerHTML = X_SVG;
        cl.setAttribute('data-v375icon', '1');
      }
      var lab = foodCloseLabel();
      if (cl.getAttribute('aria-label') !== lab) cl.setAttribute('aria-label', lab);
      if (cl.title !== lab) cl.title = lab;
      return true;
    } catch (e) { return false; }
  }
  function applyFood() {
    mergeI18n();
    try { if (typeof window.jb285ApplyLang === 'function') window.jb285ApplyLang(); } catch (e0) { }
    try { if (typeof window.jb285 === 'object' && window.jb285 && typeof window.jb285.applyLang === 'function' && typeof window.jb285ApplyLang !== 'function') window.jb285.applyLang(); } catch (e1) { }
    iconifyFoodClose();
    return true;
  }
  function watchFood() {
    try {
      var m = el('v285FoodModal'); if (!m || m.__v375food) return;
      m.__v375food = true;
      if (typeof MutationObserver === 'function') {
        var mo = new MutationObserver(function () { try { if (!m.hidden) setTimeout(applyFood, 0); } catch (e0) { } });
        try { mo.observe(m, { attributes: true, attributeFilter: ['hidden'] }); } catch (e1) { }
      }
    } catch (e) { }
  }

  /* =====================================================================
     2. 🌏 커뮤니티 서브 화면 — 메인 배너·푸터 숨김 + 상단 알림 바 미러
     ===================================================================== */
  function commSubOpen() {
    try {
      var card = el('v276CommCard'); if (!card) return false;
      var panels = qsa(':scope > .v276panel', card);
      for (var i = 0; i < panels.length; i++) { if (!panels[i].hidden) return true; }
      return false;
    } catch (e) { return false; }
  }
  function syncCommunity() {
    try {
      var card = el('v276CommCard'); if (!card) return false;
      var sub = commSubOpen();
      var has = card.classList.contains('v375sub');
      if (has !== sub) card.classList.toggle('v375sub', sub);
      ensureCommSlot();
      syncCommSlot();
      if (sub && DTAB !== 'trips' && !el('v276SharePanel').hidden) { /* 서브 패널 열림 유지 */ }
      return sub;
    } catch (e) { return false; }
  }
  function ensureCommSlot() {
    try {
      var card = el('v276CommCard'); if (!card) return null;
      var s = el('v375CommSlot');
      if (!s) {
        s = document.createElement('div'); s.id = 'v375CommSlot'; s.hidden = true;
        s.setAttribute('role', 'region'); s.setAttribute('aria-live', 'off');
        s.innerHTML = '<button type="button" class="v361ssOpen" id="v375SlotOpen"><span class="v361ssIco" id="v375SlotIco" aria-hidden="true"></span><span class="v361ssTxt" id="v375SlotTxt"></span></button>' +
          '<button type="button" class="v361ssClose" id="v375SlotClose" aria-label="' + esc(t('closeAria')) + '">✕</button>';
        var head = null;
        var kids = card.children || [];
        for (var i = 0; i < kids.length; i++) { if (kids[i].classList && kids[i].classList.contains('aihead')) { head = kids[i]; break; } }
        if (head && head.nextSibling) card.insertBefore(s, head.nextSibling); else card.appendChild(s);
        var op = el('v375SlotOpen');
        if (op) op.addEventListener('click', function (ev) { try { ev.preventDefault(); } catch (e0) { } try { if (window.jb361Status && window.jb361Status.openCurrent) window.jb361Status.openCurrent(); } catch (e1) { } });
        var cl = el('v375SlotClose');
        if (cl) cl.addEventListener('click', function (ev) { try { ev.preventDefault(); } catch (e0) { } try { if (window.jb361Status && window.jb361Status.hideCurrent) window.jb361Status.hideCurrent(); } catch (e1) { } });
      }
      return s;
    } catch (e) { return null; }
  }
  function syncCommSlot() {
    try {
      var s = el('v375CommSlot'); if (!s) return false;
      var src = el('v361StatusSlot');
      if (!src || src.hidden) { if (!s.hidden) s.hidden = true; return false; }
      var ico = el('v361SlotIco'), tx = el('v361SlotTxt');
      var mi = el('v375SlotIco'), mt = el('v375SlotTxt');
      var it = ico ? String(ico.textContent || '') : '', tt = tx ? String(tx.textContent || '') : '';
      if (mi && mi.textContent !== it) mi.textContent = it;
      if (mt && mt.textContent !== tt) mt.textContent = tt;
      var ty = src.getAttribute('data-type') || 'flight';
      if (s.getAttribute('data-type') !== ty) s.setAttribute('data-type', ty);
      var a1 = el('v375SlotOpen'); if (a1) { var ar = (el('v361SlotOpen') && el('v361SlotOpen').getAttribute('aria-label')) || '알림'; if (a1.getAttribute('aria-label') !== ar) a1.setAttribute('aria-label', ar); }
      if (s.hidden) s.hidden = false;
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     3. 📔 여행 비서 여행 일기 → 커뮤니티 일기·코스 3탭 통합
     ===================================================================== */
  var DTAB = 'trips', TRIPF = 'all';
  var LS_MYDIARY = 'jb375_my_diary_v1';
  function myDiaryLoad() { try { var a = JSON.parse(localStorage.getItem(LS_MYDIARY) || '[]'); return Array.isArray(a) ? a : []; } catch (e) { return []; } }
  function myDiarySave(a) { try { localStorage.setItem(LS_MYDIARY, JSON.stringify(a || [])); return true; } catch (e) { return false; } }
  function dt(d) { try { var x = new Date(Number(d) || 0); function p(n) { return (n < 10 ? '0' : '') + n; } return x.getFullYear() + '.' + p(x.getMonth() + 1) + '.' + p(x.getDate()) + ' ' + p(x.getHours()) + ':' + p(x.getMinutes()); } catch (e) { return ''; } }
  function myDiaryListHtml() {
    var a = myDiaryLoad(); if (!a.length) return '<p class="v375dEmpty">' + esc(t('myEmpty')) + '</p>';
    var h = '';
    for (var i = 0; i < a.length; i++) {
      var it = a[i] || {};
      h += '<article class="v375dItem" data-v375-did="' + esc(it.id) + '">' +
        '<div class="v375dItemTop"><b class="v375dItemTtl">' + esc(it.title || '') + '</b><span class="v375dItemTag' + (it.share ? ' on' : '') + '">' + esc(it.share ? t('mySharedTag') : t('myPrivateTag')) + '</span></div>' +
        '<p class="v375dItemBody">' + esc(it.body || '') + '</p>' +
        '<div class="v375dItemFoot"><small>' + esc(dt(it.at)) + '</small><button type="button" class="v375dDel" data-v375-ddel="' + esc(it.id) + '">' + esc(t('myDel')) + '</button></div>' +
        '</article>';
    }
    return h;
  }
  function ensureDiaryTabs() {
    try {
      var panel = el('v276SharePanel'); if (!panel) return null;
      var bar = el('v375DTabs');
      if (!bar) {
        bar = document.createElement('div'); bar.id = 'v375DTabs'; bar.setAttribute('role', 'tablist');
        bar.innerHTML = '<button type="button" class="v375dtab" data-v375-dtab="my" role="tab">' + esc(t('dtabMy')) + '</button>' +
          '<button type="button" class="v375dtab" data-v375-dtab="ai" role="tab">' + esc(t('dtabAi')) + '</button>' +
          '<button type="button" class="v375dtab" data-v375-dtab="trips" role="tab">' + esc(t('dtabTrips')) + '</button>';
        var ph = panel.querySelector('.v276ph');
        if (ph && ph.parentNode === panel && ph.nextSibling) panel.insertBefore(bar, ph.nextSibling); else panel.insertBefore(bar, panel.firstChild);
        bar.addEventListener('click', function (ev) {
          var b = ev.target && ev.target.closest ? ev.target.closest('[data-v375-dtab]') : null; if (!b) return;
          try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
          diaryTab(b.getAttribute('data-v375-dtab')); hap('tap');
        });
      }
      if (!el('v375TripFilters')) {
        var flt = document.createElement('div'); flt.id = 'v375TripFilters'; flt.setAttribute('role', 'group');
        flt.innerHTML = '<button type="button" class="v375dflt on" data-v375-tflt="all">' + esc(t('fltAll')) + '</button>' +
          '<button type="button" class="v375dflt" data-v375-tflt="best">' + esc(t('fltBest')) + '</button>';
        var dp = el('v276DiaryPost');
        if (dp && dp.parentNode === panel && dp.nextSibling) panel.insertBefore(flt, dp.nextSibling); else panel.appendChild(flt);
        flt.addEventListener('click', function (ev) {
          var b = ev.target && ev.target.closest ? ev.target.closest('[data-v375-tflt]') : null; if (!b) return;
          try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
          applyTripFilter(b.getAttribute('data-v375-tflt'));
        });
      }
      if (!el('v375MyDiary')) {
        var box = document.createElement('div'); box.id = 'v375MyDiary'; box.hidden = true;
        box.innerHTML = '<p class="v375dHint">' + esc(t('myHint')) + '</p>' +
          '<div class="v375dField"><input id="v375MyTitle" type="text" maxlength="80" autocomplete="off" placeholder="' + esc(t('myTitlePh')) + '"></div>' +
          '<div class="v375dField"><textarea id="v375MyBody" maxlength="2000" placeholder="' + esc(t('myBodyPh')) + '"></textarea></div>' +
          '<div class="v375dSeg" role="group"><button type="button" class="v375dSegBtn on" data-v375-share="0" aria-pressed="true">' + esc(t('myPrivate')) + '</button>' +
          '<button type="button" class="v375dSegBtn" data-v375-share="1" aria-pressed="false">' + esc(t('myShare')) + '</button></div>' +
          '<button type="button" class="v276btn" id="v375MySave">' + esc(t('mySave')) + '</button>' +
          '<div id="v375MyList" class="v375dList"></div>';
        panel.appendChild(box);
        box.addEventListener('click', function (ev) {
          var b = ev.target && ev.target.closest ? ev.target.closest('[data-v375-share]') : null;
          if (b) {
            try { ev.preventDefault(); } catch (e0) { }
            var on = b.getAttribute('data-v375-share') === '1';
            qsa('[data-v375-share]', box).forEach(function (x) { var o = x.getAttribute('data-v375-share') === '1' ? x === b : false; x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
            return;
          }
          var d = ev.target && ev.target.closest ? ev.target.closest('[data-v375-ddel]') : null;
          if (d) {
            try { ev.preventDefault(); } catch (e1) { }
            var id = d.getAttribute('data-v375-ddel'); var a = myDiaryLoad().filter(function (x) { return x && x.id !== id; });
            myDiarySave(a); paintMyDiary(); toast(t('myDeleted')); return;
          }
          var s = ev.target && ev.target.closest ? ev.target.closest('#v375MySave') : null;
          if (s) { try { ev.preventDefault(); } catch (e2) { } myDiarySubmit(); }
        });
      }
      if (!el('v375AiBox')) {
        var ab = document.createElement('div'); ab.id = 'v375AiBox'; ab.hidden = true;
        ab.innerHTML = '<p class="v375dHint">' + esc(t('aiHint')) + '</p>' +
          '<button type="button" class="v276btn" id="v375AiCourseBtn">' + esc(t('aiBtn')) + '</button>';
        panel.appendChild(ab);
        var abtn = el('v375AiCourseBtn');
        if (abtn) abtn.addEventListener('click', function (ev) { try { ev.preventDefault(); } catch (e0) { } openAiCourse(); });
      }
      return bar;
    } catch (e) { return null; }
  }
  function myDiarySubmit() {
    var ti = el('v375MyTitle'), bo = el('v375MyBody');
    var title = ti ? String(ti.value || '').trim() : '', body = bo ? String(bo.value || '').trim() : '';
    if (!title) { toast(t('myNeedTitle')); try { ti.focus(); } catch (e0) { } return false; }
    var shareBtn = el('v375MyDiary') ? el('v375MyDiary').querySelector('[data-v375-share="1"].on') : null;
    var share = !!shareBtn;
    if (share && !loggedIn()) { openGate({ el: el('v375MySave') }); return false; }
    var a = myDiaryLoad();
    a.unshift({ id: 'd' + Date.now().toString(36) + Math.floor(Math.random() * 1e4).toString(36), title: title.slice(0, 80), body: body.slice(0, 2000), at: Date.now(), share: share });
    myDiarySave(a);
    if (ti) ti.value = ''; if (bo) bo.value = '';
    paintMyDiary(); hap('tap');
    if (share) {
      toast(t('myShared'));
      try {
        var dtEl = el('v276DiaryTitle'), dbEl = el('v276DiaryBody');
        if (dtEl) dtEl.value = title; if (dbEl) dbEl.value = body;
        if (window.jb276 && typeof window.jb276.diarySubmit === 'function') window.jb276.diarySubmit();
      } catch (e1) { }
    } else toast(t('mySaved'));
    return true;
  }
  function paintMyDiary() { try { var l = el('v375MyList'); if (l) l.innerHTML = myDiaryListHtml(); } catch (e) { } }
  function applyTripFilter(f) {
    TRIPF = (f === 'best') ? 'best' : 'all';
    var box = el('v375TripFilters');
    if (box) qsa('[data-v375-tflt]', box).forEach(function (x) { x.classList.toggle('on', x.getAttribute('data-v375-tflt') === TRIPF); });
    var list = el('v276DiaryList'); if (!list) return;
    var arts = qsa('article.v276post', list);
    for (var i = 0; i < arts.length; i++) {
      var sp = arts[i].querySelector('[data-v276-like] span');
      var n = sp ? (Number(String(sp.textContent || '').replace(/[^0-9]/g, '')) || 0) : 0;
      try { arts[i].setAttribute('data-v375-likes', String(n)); } catch (e0) { }
    }
    if (TRIPF === 'best') {
      arts.sort(function (a, b) { return (Number(b.getAttribute('data-v375-likes')) || 0) - (Number(a.getAttribute('data-v375-likes')) || 0); });
      for (var j = 0; j < arts.length; j++) { list.appendChild(arts[j]); arts[j].classList.toggle('v375dhide', (Number(arts[j].getAttribute('data-v375-likes')) || 0) < 1); }
      var vis = arts.filter(function (a) { return !a.classList.contains('v375dhide'); }).length;
      var emp = el('v375BestEmpty'); if (!emp) { emp = document.createElement('p'); emp.id = 'v375BestEmpty'; emp.className = 'v276empty'; emp.textContent = t('fltEmpty'); list.appendChild(emp); }
      emp.hidden = vis > 0;
    } else {
      for (var k = 0; k < arts.length; k++) arts[k].classList.remove('v375dhide');
      var e2 = el('v375BestEmpty'); if (e2) e2.hidden = true;
    }
  }
  function diaryTab(tab) {
    tab = (tab === 'my' || tab === 'ai') ? tab : 'trips';
    DTAB = tab;
    try {
      var panel = el('v276SharePanel'); if (!panel) return tab;
      ensureDiaryTabs();
      var skip = { v276SharePanel: 1, v375DTabs: 1, v375MyDiary: 1, v375AiBox: 1, v375TripFilters: 1, v276ShareCodeBox: 1 };
      var kids = panel.children || [];
      for (var i = 0; i < kids.length; i++) {
        var c = kids[i]; var id = c.id || '';
        if (skip[id]) continue;
        if (c.classList && (c.classList.contains('v276ph') || c.classList.contains('v375dPersist'))) continue;
        c.classList.toggle('v375dhide', tab !== 'trips');
      }
      var flt = el('v375TripFilters'); if (flt) flt.classList.toggle('v375dhide', tab !== 'trips');
      var code = el('v276ShareCodeBox'); if (code) { code.classList.toggle('v375dhide', tab !== 'ai'); if (tab === 'ai') { try { code.open = true; } catch (e0) { } } }
      var my = el('v375MyDiary'); if (my) my.hidden = (tab !== 'my');
      var ai = el('v375AiBox'); if (ai) ai.hidden = (tab !== 'ai');
      if (tab === 'my') paintMyDiary();
      if (tab === 'trips') applyTripFilter(TRIPF);
      var bs = qsa('#v375DTabs [data-v375-dtab]');
      for (var j = 0; j < bs.length; j++) { var on = bs[j].getAttribute('data-v375-dtab') === tab; bs[j].classList.toggle('on', on); bs[j].setAttribute('aria-selected', on ? 'true' : 'false'); }
      try { panel.scrollIntoView && panel.scrollIntoView({ block: 'start' }); } catch (e1) { }
    } catch (e) { }
    return tab;
  }
  function openAiCourse() {
    try {
      if (window.jb215 && typeof window.jb215.toolOpen === 'function') { window.jb215.toolOpen('course'); return true; }
    } catch (e0) { }
    try { var b = el('v229CourseIn'); if (b && b.click) { b.click(); return true; } } catch (e1) { }
    return false;
  }

  /* =====================================================================
     5. 🛍️ AI 쇼핑 결과 — ✕ 닫기 · 바깥 탭 닫기 · 아마존에서 찾기 중복 제거
     ===================================================================== */
  window.__jb375HideLensAmz = true;
  function isShopMode() {
    try { if (window.jb215 && typeof window.jb215.liveModeNow === 'function') return String(window.jb215.liveModeNow() || '') === 'shop'; } catch (e0) { }
    try { var c = el('v215LiveModes'); if (c) { var on = c.querySelector('.v215lmode.on'); if (on && on.getAttribute('data-v215mode') === 'shop') return true; } } catch (e1) { }
    return false;
  }
  function closeLive() {
    try {
      var b = el('liveFullCloseBtn'); if (b && b.click) { b.click(); return true; }
    } catch (e0) { }
    try { var m = el('liveFullModal'); if (m) m.hidden = true; } catch (e1) { }
    return true;
  }
  function killDupAmazon() {
    try {
      var nodes = qsa('.v366amzfind, #v366LensAmazonBtn');
      for (var i = 0; i < nodes.length; i++) { try { if (nodes[i].parentNode) nodes[i].parentNode.removeChild(nodes[i]); } catch (e0) { } }
      var m = qsa('#ch3App .v366amzfind'); for (var j = 0; j < m.length; j++) { try { m[j].parentNode.removeChild(m[j]); } catch (e1) { } }
    } catch (e) { }
  }
  function ensureLiveX() {
    try {
      var live = el('liveFullModal'); if (!live) return false;
      if (!el('v375LiveX')) {
        var x = document.createElement('button'); x.type = 'button'; x.id = 'v375LiveX';
        x.setAttribute('aria-label', t('closeAria')); x.title = t('closeAria');
        x.innerHTML = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path d="M5 5l14 14M19 5L5 19" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round"/></svg>';
        live.appendChild(x);
        x.addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } closeLive(); });
        live.addEventListener('click', function (ev) {
          try {
            if (!isShopMode()) return;
            var tg = ev.target;
            if (!tg) return;
            if (tg === live || tg.id === 'liveFullVideo' || tg.id === 'liveFullScroll' || tg.id === 'v224LiveStack') { closeLive(); }
          } catch (e1) { }
        }, true);
      }
      var on = isShopMode();
      var xb = el('v375LiveX'); if (xb && xb.hidden === on) xb.hidden = !on;
      return on;
    } catch (e) { return false; }
  }

  /* =====================================================================
     6. 🔐 미로그인 첫 터치 Google 연동 안내 팝업
     ===================================================================== */
  var BC_SEL = ['[data-act="sendText"]', '.ch3-send', '[data-act="recAdd"]', '[data-act="recMsg"]', '[data-act="roomAccept"]',
    '#v363IdSearchBtn', '#v363QrScanBtn', '[data-act="qr"]', '#v366QrBtn', '#v363AddOpen', '#v363FabAdd', '#v363AddBtn', '#v363IdSearchBtn',
    '[data-act="attachPick"][data-kind="contact"]', '#v373ChatMyCard', '#v373ChatWalletCard',
    '#v366MakeRoomBtn', '[data-v366-g="mkGroup"]', '[data-v366-g="mkMeet"]', '[data-v366-g="grpCreate"]'].join(',');
  var COMM_SEL = ['#v276DiaryPost', '#v276BoardPost', '#v276QaPost', '[data-v276-reply-send]', '#v375MySave', '#v375AiSave',
    '[id^="v307WriteBtn-"]', '#v348Cok', '#v348CreateBtn'].join(',');
  var GATE = { open: false, pending: null, watch: 0 };
  function loggedIn() {
    try { if (window.jb367Auth && typeof window.jb367Auth.isLoggedIn === 'function') return !!window.jb367Auth.isLoggedIn(); } catch (e0) { }
    try { return !!String(window.JB_CH3_SESSION || localStorage.getItem('jb_ch3_session') || localStorage.getItem('jb_ch3_session_v1') || ''); } catch (e1) { return false; }
  }
  function ensureGate() {
    try {
      var m = el('v375Gate');
      if (!m) {
        m = document.createElement('div'); m.id = 'v375Gate'; m.hidden = true;
        m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true'); m.setAttribute('aria-labelledby', 'v375GateTitle');
        m.innerHTML = '<div class="v375gCard"><div class="v375gIco" aria-hidden="true">🔐</div><b id="v375GateTitle"></b><p id="v375GateSub"></p>' +
          '<div class="v375gBtns"><button type="button" class="v375gBtnPri" id="v375GateLogin"></button><button type="button" class="v375gBtn" id="v375GateClose"></button></div></div>';
        (document.body || document.documentElement).appendChild(m);
        m.addEventListener('click', function (ev) { try { if (ev.target === m) closeGate(); } catch (e0) { } });
        var lb = el('v375GateLogin');
        if (lb) lb.addEventListener('click', function (ev) {
          try { ev.preventDefault(); } catch (e0) { }
          try { if (window.jb367Auth && typeof window.jb367Auth.login === 'function') window.jb367Auth.login(); } catch (e1) { }
          startGateWatch();
        });
        var cb = el('v375GateClose');
        if (cb) cb.addEventListener('click', function (ev) { try { ev.preventDefault(); } catch (e0) { } closeGate(); });
      }
      return m;
    } catch (e) { return null; }
  }
  function paintGate() {
    try {
      var a = el('v375GateTitle'), b = el('v375GateSub'), c = el('v375GateLogin'), d = el('v375GateClose');
      if (a) a.textContent = t('gateTitle'); if (b) b.textContent = t('gateSub'); if (c) c.textContent = t('gateBtn'); if (d) d.textContent = t('gateClose');
    } catch (e) { }
  }
  function openGate(pending) {
    var m = ensureGate(); if (!m) return false;
    GATE.open = true; GATE.pending = pending || null;
    paintGate(); m.hidden = false; hap('tap');
    return true;
  }
  function closeGate() {
    GATE.open = false;
    try { var m = el('v375Gate'); if (m) m.hidden = true; } catch (e) { }
  }
  function startGateWatch() {
    try { clearInterval(GATE.watch); } catch (e0) { }
    var n = 0;
    GATE.watch = setInterval(function () {
      n++;
      if (loggedIn()) {
        clearInterval(GATE.watch); GATE.watch = 0;
        var pend = GATE.pending; GATE.pending = null;
        closeGate();
        toast(t('linked')); hap('tap');
        if (pend && pend.el) setTimeout(function () { try { if (pend.el.click) pend.el.click(); } catch (e1) { } }, 350);
      } else if (n > 240 || !GATE.open) { clearInterval(GATE.watch); GATE.watch = 0; }
    }, 500);
  }
  function gateClick(ev) {
    try {
      if (GATE.open) return;
      if (window.__jb375GateBypass === 1) return;   /* 테스트 전용(로그인 상태 흉내) */
      if (loggedIn()) return;
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var hit = null, inBc = false;
      if (tg.closest('#ch3App')) {
        hit = tg.closest(BC_SEL); inBc = true;
      } else if (tg.closest('#v276CommModal')) {
        hit = tg.closest(COMM_SEL);
      } else if (tg.closest(COMM_SEL)) {
        hit = tg.closest(COMM_SEL);
      }
      if (!hit) return;
      /* 확인용 버튼(취소/닫기)은 통과 */
      try { ev.preventDefault(); ev.stopPropagation(); if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e1) { }
      openGate({ el: hit, bc: inBc });
    } catch (e) { }
  }

  /* =====================================================================
     CSS
     ===================================================================== */
  function injectCss() {
    try {
      if (el('v375FixCss')) return;
      var st = document.createElement('style'); st.id = 'v375FixCss';
      st.textContent =
        /* ① v285 맛집 후기 닫기 버튼 — × 아이콘 */
        '.v285FoodClose{font-size:0 !important;width:36px;height:36px;display:inline-flex !important;align-items:center;justify-content:center;padding:0 !important}' +
        '.v285FoodClose svg{width:16px;height:16px;display:block}' +
        /* ② 여행 비서 여행 일기 아이콘 제거 + 입국 패스 PRO 배지 제거 + AI 튜터 PRO 배지 우상단 안쪽 */
        '#v265DiaryCell{display:none !important}' +
        '#aiPhotoGrid #hubViewerBtn::after,#aiPhotoGrid.v180core #hubViewerBtn::after,#aiPhotoGrid.v211circle #hubViewerBtn::after{content:none !important;display:none !important}' +
        '#v265CallBtn{position:relative !important}' +
        '#v265CallPro.v265pro{position:absolute !important;top:5px !important;right:2px !important;left:auto !important;z-index:6 !important;padding:1px 6px !important;font-size:9px !important;line-height:1.35 !important;background:linear-gradient(135deg,#3B82F6,#2563EB) !important;color:#fff !important;border:0 !important;box-shadow:0 1px 4px rgba(37,99,235,.45) !important}' +
        '@media (max-width:380px){#v265CallPro.v265pro{top:4px !important;right:0 !important}}' +
        /* ③ 커뮤니티 서브 화면 — 배너·푸터·홈 전용 줄 숨김, margin-top:auto 는 메인 홈만 */
        '#v276CommCard.v375sub > #v358PlaceComm,#v276CommCard.v375sub > #v287CommFoot,#v276CommCard.v375sub > #v291CommBaseBar,#v276CommCard.v375sub > #v279ScamAlert,#v276CommCard.v375sub > #v276CommSub,#v276CommCard.v375sub > #v276HubNickRow,#v276CommCard.v375sub > #v375CommSlot{display:none !important}' +
        '#v276CommCard > #v358PlaceComm{margin-top:0 !important}' +
        '#v276CommCard:not(.v375sub) > #v358PlaceComm{margin-top:auto !important}' +
        '#v276CommCard > #v287CommFoot{margin-top:0 !important}' +
        '#v276CommCard:not(.v375sub) > #v287CommFoot{margin-top:auto !important}' +
        '#v276CommCard.v375sub > .v276panel{margin-top:0 !important}' +
        '.v375dhide{display:none !important}' +
        /* 커뮤니티 상단 알림 바 미러 */
        '#v375CommSlot{display:flex;align-items:center;gap:4px;height:34px;min-height:32px;max-height:34px;padding:0 4px 0 10px;box-sizing:border-box;overflow:hidden;border-radius:999px;border:1px solid rgba(56,189,248,.55);background:linear-gradient(135deg,#e0f2fe 0%,#bae6fd 60%,#7dd3fc 100%);color:#0c4a6e;box-shadow:0 2px 8px rgba(15,23,42,.14);font-family:inherit;width:100%;margin:0 0 8px;flex:none}' +
        '#v375CommSlot[hidden]{display:none !important}' +
        '#v375CommSlot .v361ssOpen{flex:1 1 auto;min-width:0;display:flex;align-items:center;gap:5px;height:30px;border:0;background:transparent;color:inherit;font-family:inherit;font-size:11.5px;font-weight:900;line-height:1.2;text-align:left;padding:0;cursor:pointer}' +
        '#v375CommSlot .v361ssIco{flex:0 0 auto;font-size:13px;line-height:1}' +
        '#v375CommSlot .v361ssTxt{flex:1 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '#v375CommSlot .v361ssClose{flex:0 0 auto;width:28px;height:28px;border-radius:999px;border:0;background:rgba(15,23,42,.12);color:inherit;font-family:inherit;font-size:12px;font-weight:900;line-height:1;cursor:pointer}' +
        'html[data-theme="dark"] #v375CommSlot{background:linear-gradient(135deg,#0c4a6e 0%,#075985 60%,#0369a1 100%);color:#e0f2fe;border-color:#38bdf8}' +
        'html[data-theme="dark"] #v375CommSlot .v361ssClose{background:rgba(255,255,255,.16)}' +
        '#v375CommSlot[data-type="flight"]{background:linear-gradient(135deg,#dbeafe 0%,#bfdbfe 60%,#93c5fd 100%);color:#1e3a8a;border-color:rgba(59,130,246,.6)}' +
        'html[data-theme="dark"] #v375CommSlot[data-type="flight"]{background:linear-gradient(135deg,#1e3a8a 0%,#1d4ed8 60%,#2563eb 100%);color:#eff6ff;border-color:#93c5fd}' +
        '#v375CommSlot[data-type="protest"]{background:linear-gradient(135deg,#ffedd5 0%,#fed7aa 60%,#fdba74 100%);color:#7c2d12;border-color:rgba(234,88,12,.55)}' +
        'html[data-theme="dark"] #v375CommSlot[data-type="protest"]{background:linear-gradient(135deg,#7c2d12 0%,#9a3412 60%,#c2410c 100%);color:#ffedd5;border-color:#fdba74}' +
        '#v375CommSlot[data-type="event"]{background:linear-gradient(135deg,#fef3c7 0%,#fde68a 60%,#fcd34d 100%);color:#3b2300;border-color:rgba(180,83,9,.45)}' +
        'html[data-theme="dark"] #v375CommSlot[data-type="event"]{background:linear-gradient(135deg,#78350f 0%,#92400e 60%,#b45309 100%);color:#fff7e6;border-color:#fcd34d}' +
        '#v375CommSlot[data-type="deals"]{background:linear-gradient(135deg,#fee2e2 0%,#fecaca 60%,#fca5a5 100%);color:#450a0a;border-color:rgba(220,38,38,.45)}' +
        'html[data-theme="dark"] #v375CommSlot[data-type="deals"]{background:linear-gradient(135deg,#7f1d1d 0%,#991b1b 60%,#b91c1c 100%);color:#fff1f2;border-color:#fca5a5}' +
        '#v375CommSlot[data-type="congestion"]{background:linear-gradient(135deg,#f87171 0%,#ef4444 45%,#dc2626 100%);color:#fff;border-color:#991b1b}' +
        /* 일기·코스 3탭 */
        '#v375DTabs{display:flex;gap:6px;margin:2px 0 6px}' +
        '#v375DTabs .v375dtab{flex:1 1 0;min-height:38px;padding:4px 6px;border-radius:12px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:12.5px;font-weight:900;white-space:nowrap;cursor:pointer}' +
        '#v375DTabs .v375dtab.on{border-color:#F59E0B;background:#FFF7DB;color:#92400E}' +
        'html[data-theme="dark"] #v375DTabs .v375dtab.on{background:#3a2e10;color:#fde68a}' +
        '#v375TripFilters{display:flex;gap:6px;margin:2px 0 6px}' +
        '#v375TripFilters .v375dflt{min-height:32px;padding:3px 12px;border-radius:999px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}' +
        '#v375TripFilters .v375dflt.on{border-color:#F59E0B;background:#FFF7DB;color:#92400E}' +
        'html[data-theme="dark"] #v375TripFilters .v375dflt.on{background:#3a2e10;color:#fde68a}' +
        '#v375MyDiary,#v375AiBox{display:flex;flex-direction:column;gap:8px}' +
        '#v375MyDiary[hidden],#v375AiBox[hidden]{display:none !important}' +
        '.v375dHint{font-size:11.5px;font-weight:700;color:var(--sub,#64748b);margin:0;line-height:1.45;word-break:keep-all}' +
        '.v375dField input,.v375dField textarea{width:100%;box-sizing:border-box;border-radius:12px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:13.5px;font-weight:800;padding:10px 12px}' +
        '.v375dField textarea{min-height:92px;resize:vertical}' +
        '.v375dSeg{display:flex;gap:6px}' +
        '.v375dSegBtn{flex:1 1 0;min-height:38px;border-radius:12px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
        '.v375dSegBtn.on{border-color:#2563EB;background:#EFF6FF;color:#1D4ED8}' +
        'html[data-theme="dark"] .v375dSegBtn.on{background:#1e3a8a;color:#dbeafe}' +
        '.v375dList{display:flex;flex-direction:column;gap:8px;margin-top:4px}' +
        '.v375dEmpty{font-size:12px;font-weight:800;color:var(--sub,#64748b);text-align:center;padding:12px 6px;margin:0}' +
        '.v375dItem{border:1.5px solid var(--line,#e2e8f0);border-radius:14px;padding:10px 12px;background:var(--card,#fff);display:flex;flex-direction:column;gap:5px}' +
        '.v375dItemTop{display:flex;align-items:center;gap:6px}' +
        '.v375dItemTtl{flex:1 1 auto;min-width:0;font-size:13.5px;font-weight:900;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '.v375dItemTag{flex:0 0 auto;font-size:10.5px;font-weight:900;padding:2px 7px;border-radius:999px;background:var(--soft,#f1f5f9);color:var(--sub,#64748b)}' +
        '.v375dItemTag.on{background:#DCFCE7;color:#166534}' +
        '.v375dItemBody{margin:0;font-size:12.5px;font-weight:700;line-height:1.5;white-space:pre-wrap;word-break:break-word}' +
        '.v375dItemFoot{display:flex;align-items:center;justify-content:space-between;gap:6px}' +
        '.v375dItemFoot small{font-size:10.5px;font-weight:700;color:var(--sub,#94a3b8)}' +
        '.v375dDel{min-height:28px;padding:2px 10px;border-radius:999px;border:1.5px solid #FCA5A5;background:#FEF2F2;color:#B91C1C;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer}' +
        /* AI 쇼핑 결과 ✕ 닫기 */
        '#v375LiveX{position:fixed;top:calc(10px + env(safe-area-inset-top,0px));right:12px;z-index:1370;width:42px;height:42px;border-radius:999px;border:1.5px solid rgba(255,255,255,.45);background:rgba(15,23,42,.82);color:#fff;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;box-shadow:0 4px 14px rgba(0,0,0,.4)}' +
        '#v375LiveX:active{transform:scale(.94)}' +
        '#v375LiveX[hidden]{display:none !important}' +
        /* 로그인 연동 팝업 */
        '#v375Gate{position:fixed;inset:0;z-index:190000;display:flex;align-items:center;justify-content:center;padding:18px;background:rgba(8,10,16,.62)}' +
        '#v375Gate[hidden]{display:none !important}' +
        '#v375Gate .v375gCard{width:min(420px,100%);border-radius:20px;padding:20px 16px 16px;background:var(--card,#fff);color:var(--ink,#0f172a);border:1.5px solid var(--line,#e2e8f0);font-family:inherit;text-align:center;box-shadow:0 18px 48px rgba(0,0,0,.35)}' +
        '#v375Gate .v375gIco{font-size:30px;line-height:1;margin:0 0 8px}' +
        '#v375Gate b{display:block;font-size:16.5px;font-weight:900;line-height:1.35;margin:0 0 6px;word-break:keep-all}' +
        '#v375Gate p{font-size:12px;font-weight:700;line-height:1.5;color:var(--sub,#64748b);margin:0 0 14px;word-break:keep-all}' +
        '#v375Gate .v375gBtns{display:flex;flex-direction:column;gap:8px}' +
        '#v375Gate button{min-height:48px;border-radius:14px;border:1.5px solid var(--line,#cbd5e1);background:var(--bg,#f8fafc);color:inherit;font-family:inherit;font-size:14.5px;font-weight:900;cursor:pointer}' +
        '#v375Gate .v375gBtnPri{border-color:#1D4ED8;background:linear-gradient(135deg,#3B82F6,#2563EB);color:#fff;box-shadow:0 4px 14px rgba(37,99,235,.32)}' +
        '#v375Gate button:active{transform:scale(.97)}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     tick · init
     ===================================================================== */
  var lastCommSig = '';
  function tick() {
    try { mergeI18n(); } catch (e0) { }
    try { iconifyFoodClose(); } catch (e1) { }
    try { watchFood(); } catch (e2) { }
    try {
      var card = el('v276CommCard');
      if (card) {
        var sig = (card.hidden ? 'h' : 'v') + (commSubOpen() ? 's' : 'm');
        if (sig !== lastCommSig) { lastCommSig = sig; syncCommunity(); }
        if (!card.hidden) { ensureCommSlot(); syncCommSlot(); }
        if (!card.hidden && !el('v276SharePanel').hidden) { ensureDiaryTabs(); if (el('v375MyDiary') && !el('v375MyDiary').hidden) paintMyDiary(); }
      }
    } catch (e3) { }
    try { ensureLiveX(); } catch (e4) { }
    try { killDupAmazon(); } catch (e5) { }
    try { var dc = el('v265DiaryCell'); if (dc && dc.style.display !== 'none') dc.style.display = 'none'; } catch (e6) { }
    try { var db = el('v276DiaryList'); if (db && TRIPF === 'best' && !el('v276SharePanel').hidden) { var mark = db.getAttribute('data-v375-n'); var cur = String(db.childElementCount) + '|' + (db.firstElementChild ? String(db.firstElementChild.textContent || '').slice(0, 40) : ''); if (mark !== cur) { db.setAttribute('data-v375-n', cur); applyTripFilter('best'); } } } catch (e7) { }
  }
  var started = false;
  function init() {
    if (started) return; started = true;
    try { injectCss(); } catch (e0) { }
    try { mergeI18n(); } catch (e1) { }
    try { applyFood(); } catch (e2) { }
    try { watchFood(); } catch (e3) { }
    try { watchSharePanel(); } catch (e4) { }
    try { document.addEventListener('click', gateClick, true); } catch (e5) { }
    try { document.addEventListener('change', function (ev) { try { if (ev && ev.target && ev.target.id === 'uiLangSel') { setTimeout(applyFood, 420); setTimeout(paintGate, 480); setTimeout(function () { try { ensureDiaryTabs(); diaryTab(DTAB); } catch (e0) { } }, 460); } } catch (e0) { } }, true); } catch (e6) { }
    try { setInterval(function () { try { if (document.hidden) return; } catch (eH) { } tick(); }, 350); } catch (e7) { }
    try { tick(); } catch (e8) { }
  }
  function watchSharePanel() {
    try {
      var p = el('v276SharePanel'); if (!p || p.__v375sp) return; p.__v375sp = true;
      if (typeof MutationObserver === 'function') {
        var mo = new MutationObserver(function () { try { if (!p.hidden) { ensureDiaryTabs(); diaryTab(DTAB); } } catch (e0) { } });
        try { mo.observe(p, { attributes: true, attributeFilter: ['hidden'] }); } catch (e1) { }
      }
    } catch (e) { }
  }

  window.jb375 = {
    version: VERSION, T: T, t: t,
    mergeI18n: mergeI18n, applyFood: applyFood, iconifyFoodClose: iconifyFoodClose, V285_T: V285_T,
    syncCommunity: syncCommunity, commSubOpen: commSubOpen, syncCommSlot: syncCommSlot,
    diaryTab: diaryTab, diaryTabNow: function () { return DTAB; }, applyTripFilter: applyTripFilter,
    myDiaryLoad: myDiaryLoad, myDiarySave: myDiarySave, myDiarySubmit: myDiarySubmit,
    openGate: openGate, closeGate: closeGate, gateOpen: function () { return GATE.open; },
    isShopMode: isShopMode, ensureLiveX: ensureLiveX, killDupAmazon: killDupAmazon, closeLive: closeLive,
    loggedIn: loggedIn, openAiCourse: openAiCourse, tick: tick
  };
  try { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init(); } catch (eI) { }
})();
