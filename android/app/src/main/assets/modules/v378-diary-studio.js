/* =====================================================================
   v378 ⑥ 일기 스튜디오 — modules/v378-diary-studio.js
     ① 직접 쓰기 명함식 「디자인 선택」 패널 (글 입력 시작 시 아래에 펼침)
        · 바탕지(v376-themes.js 2단 폴더 재사용) · 글씨체(6종) · 글씨 색 · 실시간 미리보기 · 선택 칩
        · 안쪽 스크롤 · flex:0 0 auto · overscroll-behavior:contain · touch-action:pan-y
     ② AI 일기 결과 편집 캔버스 (#v283Scrap 위 자유 블록)
        · 빈 곳 탭 → 추가 글씨 입력창 → 텍스트 블록 추가 · 끌어서 이동
        · 글씨 블록 롱프레스 → 스타일 툴바(글씨체 · 크기 · 색상 · 삭제 · 선택적 이모지 버튼 — 기본값엔 이모지 없음)
        · 사진 블록 자유 편집 — 기울이기(회전 슬라이더) · 크기(스케일 슬라이더/핀치) · 끌어서 위치 이동
        · 블록(text·photo·video·sticker) 좌표/회전/스케일/스타일은 일기 데이터(day.blocks)에 저장 → 내 일기에서 다시 열어도 유지
     ③ 동영상 첨부 — accept="image/*,video/*" · 대표 프레임 썸네일(작은 재생 배지) · 탭하면 재생
     ④ 항공권 마스킹테이프 스티커 — 저장된 항공권 정보(금고 메타 ticket/eticket)가 있으면 자동 배치 · 이동/삭제 · 쇼츠에도 등장
     ⑤ 일기 → 무료 쇼츠(9:16) 변환 — Canvas + MediaRecorder (폰 안 0원 렌더, 유료 AI 영상 API 없음)
        · 사진 켄번즈 줌/팬 · 동영상 클립 · 글 자막 · 항공권 스티커 · BGM 선택(Web Audio) · 전환/필터
        · 9:16 미리보기 & 생성 · 다운로드 2버튼 분리: 「사진 파일로 저장」(일기장 PNG 합성) / 「영상 파일로 저장」(쇼츠 영상)
     · 신규 UI 문구는 이모지 없이 글씨로 깔끔하게 (2026-12-27 확정 원칙)
     · index.html 무증가 — v347-gems v378-loader 가 불러온다
   ===================================================================== */
(function () {
  'use strict';
  var VERSION = 378;
  if (window.jb378DiaryStudio) return;

  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var LS_DESIGN = 'jb378_diary_design_v1';
  var LS_AIDIARY = 'jb265_diaries_v1';
  var FONTS = [
    { id: 'd', fam: 'inherit', lb: { ko: '기본', en: 'Default', ja: '基本', zh: '默认', th: 'ค่าเริ่มต้น', vi: 'Mặc định', es: 'Predeterminada', ru:'По умолчанию' } },
    { id: 's', fam: "Georgia,'Times New Roman',serif", lb: { ko: '명조', en: 'Serif', ja: '明朝', zh: '宋体', th: 'เซริฟ', vi: 'Chữ có chân', es: 'Serif', ru:'с засечками' } },
    { id: 'g', fam: "'Noto Sans KR',Arial,sans-serif", lb: { ko: '고딕', en: 'Sans', ja: 'ゴシック', zh: '黑体', th: 'ซานส์', vi: 'Không chân', es: 'Sans', ru:'Санс' } },
    { id: 'r', fam: "'Varela Round','Noto Sans KR',sans-serif", lb: { ko: '라운드', en: 'Round', ja: '丸文字', zh: '圆体', th: 'มน', vi: 'Bo tròn', es: 'Redonda', ru:'Круглый' } },
    { id: 'h', fam: "'Nanum Pen Script','Comic Sans MS',cursive", lb: { ko: '손글씨', en: 'Handwriting', ja: '手書き', zh: '手写', th: 'ลายมือ', vi: 'Viết tay', es: 'Manuscrita', ru:'Почерк' } },
    { id: 'm', fam: "ui-monospace,'Courier New',monospace", lb: { ko: '모노', en: 'Mono', ja: '等幅', zh: '等宽', th: 'โมโน', vi: 'Đơn cách', es: 'Mono', ru:'Мононуклеоз' } }
  ];
  var COLORS = ['#1f2937', '#0f172a', '#7c2d12', '#b91c1c', '#be185d', '#1d4ed8', '#0f766e', '#15803d', '#92400e', '#ffffff'];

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
    try { var te = el('toast'); if (te) { te.textContent = String(m); te.classList.add('on'); } } catch (e2) { }
  }
  function fontFam(id) { for (var i = 0; i < FONTS.length; i++) if (FONTS[i].id === id) return FONTS[i].fam; return 'inherit'; }
  function fontLabel(id) { for (var i = 0; i < FONTS.length; i++) if (FONTS[i].id === id) return L(FONTS[i].lb); return ''; }

  var T = {
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    designTitle: { ko: '디자인 선택', en: 'Design', ja: 'デザイン選択', zh: '选择设计', th: 'เลือกดีไซน์', vi: 'Chọn thiết kế', es: 'Diseño', ru:'Дизайн' },
    collapse: { ko: '접기', en: 'Fold', ja: '閉じる', zh: '收起', th: 'พับ', vi: 'Thu gọn', es: 'Plegar', ru:'Складывать' },
    paper: { ko: '바탕지', en: 'Paper', ja: '用紙', zh: '底纸', th: 'กระดาษ', vi: 'Giấy nền', es: 'Papel', ru:'Бумага' },
    paperPick: { ko: '바탕지 고르기', en: 'Pick paper', ja: '用紙を選ぶ', zh: '选择底纸', th: 'เลือกกระดาษ', vi: 'Chọn giấy', es: 'Elegir papel', ru:'Выберите бумагу' },
    font: { ko: '글씨체', en: 'Font', ja: '書体', zh: '字体', th: 'ฟอนต์', vi: 'Phông chữ', es: 'Fuente', ru:'Шрифт' },
    textColor: { ko: '글씨 색', en: 'Text color', ja: '文字色', zh: '文字颜色', th: 'สีตัวอักษร', vi: 'Màu chữ', es: 'Color de texto', ru:'Цвет текста' },
    chipPaper: { ko: '바탕지', en: 'Paper', ja: '用紙', zh: '底纸', th: 'กระดาษ', vi: 'Giấy', es: 'Papel', ru:'Бумага' },
    chipFont: { ko: '글씨체', en: 'Font', ja: '書体', zh: '字体', th: 'ฟอนต์', vi: 'Phông', es: 'Fuente', ru:'Шрифт' },
    chipColor: { ko: '글씨 색', en: 'Color', ja: '文字色', zh: '颜色', th: 'สี', vi: 'Màu', es: 'Color', ru:'Цвет' },
    paperDefault: { ko: '기본 종이', en: 'Plain paper', ja: '基本の紙', zh: '默认纸', th: 'กระดาษพื้นฐาน', vi: 'Giấy trơn', es: 'Papel liso', ru:'Обычная бумага' },
    previewPh: { ko: '여기에 오늘의 여행 일기가 보여요', en: 'Your travel diary will appear here', ja: 'ここに今日の旅日記が表示されます', zh: '今天的旅行日记会显示在这里', th: 'ไดอารี่วันนี้จะแสดงที่นี่', vi: 'Nhật ký hôm nay sẽ hiện ở đây', es: 'Tu diario de hoy aparecerá aquí', ru:'Здесь появится ваш дневник путешествий.' },
    mediaAdd: { ko: '사진·동영상 첨부', en: 'Add photo · video', ja: '写真・動画を添付', zh: '添加照片·视频', th: 'แนบรูป·วิดีโอ', vi: 'Đính kèm ảnh·video', es: 'Añadir foto · vídeo', ru:'Добавить фото · видео' },
    mediaDel: { ko: '삭제', en: 'Remove', ja: '削除', zh: '删除', th: 'ลบ', vi: 'Xóa', es: 'Quitar', ru:'Удалять' },
    needTitle: { ko: '제목을 먼저 적어 주세요', en: 'Type a title first', ja: '先にタイトルを入力してください', zh: '请先填写标题', th: 'กรอกหัวเรื่องก่อน', vi: 'Hãy nhập tiêu đề trước', es: 'Escribe primero un título', ru:'Сначала введите заголовок' },
    saved: { ko: '일기를 저장했어요', en: 'Diary saved', ja: '日記を保存しました', zh: '已保存日记', th: 'บันทึกไดอารี่แล้ว', vi: 'Đã lưu nhật ký', es: 'Diario guardado', ru:'Дневник сохранен.' },
    shared: { ko: '여행자들과 공유했어요', en: 'Shared with travelers', ja: '旅行者と共有しました', zh: '已与旅行者分享', th: 'แชร์ให้นักเดินทางแล้ว', vi: 'Đã chia sẻ với du khách', es: 'Compartido con los viajeros', ru:'Доступно путешественникам' },
    addTextTitle: { ko: '글씨 추가', en: 'Add text', ja: '文字を追加', zh: '添加文字', th: 'เพิ่มข้อความ', vi: 'Thêm chữ', es: 'Añadir texto', ru:'Добавить текст' },
    addTextPh: { ko: '넣고 싶은 글씨를 적어 주세요', en: 'Type the text to add', ja: '入れたい文字を入力', zh: '请输入要添加的文字', th: 'พิมพ์ข้อความที่ต้องการ', vi: 'Nhập chữ muốn thêm', es: 'Escribe el texto', ru:'Введите текст, который нужно добавить' },
    add: { ko: '추가', en: 'Add', ja: '追加', zh: '添加', th: 'เพิ่ม', vi: 'Thêm', es: 'Añadir', ru:'Добавлять' },
    cancel: { ko: '취소', en: 'Cancel', ja: 'キャンセル', zh: '取消', th: 'ยกเลิก', vi: 'Hủy', es: 'Cancelar', ru:'Отмена' },
    editText: { ko: '글씨 편집', en: 'Edit text', ja: '文字の編集', zh: '编辑文字', th: 'แก้ไขข้อความ', vi: 'Sửa chữ', es: 'Editar texto', ru:'Редактировать текст' },
    editPhoto: { ko: '사진 편집', en: 'Edit photo', ja: '写真の編集', zh: '编辑照片', th: 'แก้ไขรูป', vi: 'Sửa ảnh', es: 'Editar foto', ru:'Редактировать фотографию' },
    editVideo: { ko: '동영상 편집', en: 'Edit video', ja: '動画の編集', zh: '编辑视频', th: 'แก้ไขวิดีโอ', vi: 'Sửa video', es: 'Editar vídeo', ru:'Редактировать видео' },
    editTicket: { ko: '항공권 스티커', en: 'Ticket sticker', ja: '航空券ステッカー', zh: '机票贴纸', th: 'สติกเกอร์ตั๋ว', vi: 'Nhãn vé máy bay', es: 'Sticker de billete', ru:'Наклейка на билет' },
    size: { ko: '크기', en: 'Size', ja: 'サイズ', zh: '大小', th: 'ขนาด', vi: 'Cỡ', es: 'Tamaño', ru:'Размер' },
    rotate: { ko: '기울이기', en: 'Rotate', ja: '傾き', zh: '旋转', th: 'หมุน', vi: 'Xoay', es: 'Rotar', ru:'Поворот' },
    scale: { ko: '크기', en: 'Scale', ja: '拡大縮小', zh: '缩放', th: 'ขยาย', vi: 'Tỉ lệ', es: 'Escala', ru:'Шкала' },
    color: { ko: '색상', en: 'Color', ja: '色', zh: '颜色', th: 'สี', vi: 'Màu', es: 'Color', ru:'Цвет' },
    emoji: { ko: '이모지', en: 'Emoji', ja: '絵文字', zh: '表情', th: 'อีโมจิ', vi: 'Emoji', es: 'Emoji', ru:'Эмодзи' },
    del: { ko: '삭제', en: 'Delete', ja: '削除', zh: '删除', th: 'ลบ', vi: 'Xóa', es: 'Eliminar', ru:'Удалить' },
    done: { ko: '완료', en: 'Done', ja: '完了', zh: '完成', th: 'เสร็จ', vi: 'Xong', es: 'Listo', ru:'Сделанный' },
    ticketTitle: { ko: 'BOARDING PASS', en: 'BOARDING PASS', ja: 'BOARDING PASS', zh: 'BOARDING PASS', th: 'BOARDING PASS', vi: 'BOARDING PASS', es: 'BOARDING PASS', ru:'ПОСАДОЧНЫЙ ТАЛОН' },
    shorts: { ko: '쇼츠 만들기', en: 'Make shorts', ja: 'ショートを作る', zh: '制作短视频', th: 'ทำชอร์ต', vi: 'Tạo shorts', es: 'Crear shorts', ru:'Сделать шорты' },
    shortsTitle: { ko: '일기 쇼츠 (9:16)', en: 'Diary shorts (9:16)', ja: '日記ショート（9:16）', zh: '日记短视频（9:16）', th: 'ไดอารี่ชอร์ต (9:16)', vi: 'Shorts nhật ký (9:16)', es: 'Shorts del diario (9:16)', ru:'Дневники (9:16)' },
    bgm: { ko: '배경음악', en: 'Music', ja: 'BGM', zh: '背景音乐', th: 'เพลงประกอบ', vi: 'Nhạc nền', es: 'Música', ru:'Музыка' },
    bgmNone: { ko: '없음', en: 'None', ja: 'なし', zh: '无', th: 'ไม่มี', vi: 'Không', es: 'Ninguna', ru:'Никто' },
    bgmPiano: { ko: '잔잔한 피아노', en: 'Soft piano', ja: '静かなピアノ', zh: '舒缓钢琴', th: 'เปียโนเบาๆ', vi: 'Piano nhẹ', es: 'Piano suave', ru:'Мягкое фортепиано' },
    bgmTrip: { ko: '여행 리듬', en: 'Travel rhythm', ja: '旅のリズム', zh: '旅行节奏', th: 'จังหวะท่องเที่ยว', vi: 'Nhịp du lịch', es: 'Ritmo viajero', ru:'Ритм путешествия' },
    bgmAcoustic: { ko: '어쿠스틱', en: 'Acoustic', ja: 'アコースティック', zh: '原声', th: 'อะคูสติก', vi: 'Mộc', es: 'Acústico', ru:'Акустический' },
    fx: { ko: '효과', en: 'Effect', ja: '効果', zh: '效果', th: 'เอฟเฟกต์', vi: 'Hiệu ứng', es: 'Efecto', ru:'Эффект' },
    fxNone: { ko: '기본', en: 'Basic', ja: '基本', zh: '基本', th: 'พื้นฐาน', vi: 'Cơ bản', es: 'Básico', ru:'Базовый' },
    fxWarm: { ko: '따뜻하게', en: 'Warm', ja: '暖かく', zh: '暖色', th: 'อบอุ่น', vi: 'Ấm', es: 'Cálido', ru:'Теплый' },
    fxCinema: { ko: '시네마', en: 'Cinema', ja: 'シネマ', zh: '电影感', th: 'ซีนีมา', vi: 'Điện ảnh', es: 'Cine', ru:'Кино' },
    preview: { ko: '미리보기', en: 'Preview', ja: 'プレビュー', zh: '预览', th: 'ดูตัวอย่าง', vi: 'Xem trước', es: 'Vista previa', ru:'Предварительный просмотр' },
    gen: { ko: '쇼츠 생성', en: 'Create shorts', ja: 'ショート生成', zh: '生成短视频', th: 'สร้างชอร์ต', vi: 'Tạo shorts', es: 'Crear shorts', ru:'Создать шорты' },
    savePhoto: { ko: '사진 파일로 저장', en: 'Save as photo', ja: '写真ファイルで保存', zh: '保存为图片', th: 'บันทึกเป็นรูปภาพ', vi: 'Lưu thành ảnh', es: 'Guardar como foto', ru:'Сохранить как фото' },
    saveVideo: { ko: '영상 파일로 저장', en: 'Save as video', ja: '動画ファイルで保存', zh: '保存为视频', th: 'บันทึกเป็นวิดีโอ', vi: 'Lưu thành video', es: 'Guardar como vídeo', ru:'Сохранить как видео' },
    stReady: { ko: '미리보기가 준비됐어요', en: 'Preview ready', ja: 'プレビューの準備ができました', zh: '预览已准备好', th: 'ตัวอย่างพร้อมแล้ว', vi: 'Đã có bản xem trước', es: 'Vista previa lista', ru:'Предварительный просмотр готов' },
    stRecording: { ko: '쇼츠를 만들고 있어요…', en: 'Creating shorts…', ja: 'ショートを作成中…', zh: '正在生成短视频…', th: 'กำลังสร้างชอร์ต…', vi: 'Đang tạo shorts…', es: 'Creando shorts…', ru:'Создание короткометражек…' },
    stRecorded: { ko: '영상이 준비됐어요', en: 'Video ready', ja: '動画の準備ができました', zh: '视频已准备好', th: 'วิดีโอพร้อมแล้ว', vi: 'Video đã sẵn sàng', es: 'Vídeo listo', ru:'Видео готово' },
    stNoRec: { ko: '이 기기에서는 영상 녹화를 지원하지 않아 대표 이미지만 만들 수 있어요', en: 'Video recording is not supported here · you can still save a photo', ja: 'この端末では動画録画に対応していないため、写真のみ保存できます', zh: '此设备不支持录像，只能保存图片', th: 'อุปกรณ์นี้ไม่รองรับการอัดวิดีโอ · บันทึกได้เฉพาะรูปภาพ', vi: 'Thiết bị này không hỗ trợ quay video · chỉ lưu được ảnh', es: 'Este dispositivo no graba vídeo · puedes guardar una foto', ru:'Запись видео здесь не поддерживается · вы все равно можете сохранить фотографию' },
    stPhotoSaved: { ko: '사진 파일로 저장했어요', en: 'Saved as a photo file', ja: '写真ファイルで保存しました', zh: '已保存为图片', th: 'บันทึกเป็นไฟล์รูปแล้ว', vi: 'Đã lưu thành tệp ảnh', es: 'Guardado como foto', ru:'Сохранено как файл фотографии.' },
    stPhotoFail: { ko: '저장하지 못했어요', en: 'Could not save', ja: '保存できませんでした', zh: '保存失败', th: 'บันทึกไม่สำเร็จ', vi: 'Không lưu được', es: 'No se pudo guardar', ru:'Не удалось сохранить' },
    stNeedGen: { ko: '먼저 쇼츠를 생성해 주세요', en: 'Create the shorts first', ja: '先にショートを生成してください', zh: '请先生成短视频', th: 'สร้างชอร์ตก่อน', vi: 'Hãy tạo shorts trước', es: 'Crea primero el shorts', ru:'Сначала создайте шорты' },
    stVideoSaved: { ko: '영상 파일로 저장했어요', en: 'Saved as a video file', ja: '動画ファイルで保存しました', zh: '已保存为视频', th: 'บันทึกเป็นไฟล์วิดีโอแล้ว', vi: 'Đã lưu thành tệp video', es: 'Guardado como vídeo', ru:'Сохранено как видеофайл' },
    stVideoNoSrc: { ko: '이 동영상은 다시 재생할 수 없어 대표 이미지만 보여요', en: 'This video cannot be played again · showing the preview image', ja: 'この動画は再生できないため、代表画像のみ表示します', zh: '该视频无法再次播放，仅显示封面图', th: 'วิดีโอนี้เล่นซ้ำไม่ได้ แสดงเฉพาะภาพหน้าปก', vi: 'Video này không phát lại được · chỉ hiện ảnh đại diện', es: 'Este vídeo no se puede reproducir · solo se muestra la miniatura', ru:'Это видео невозможно воспроизвести еще раз · показываем изображение для предварительного просмотра' }
  };
  function t(k, vars) {
    var row = T[k] || {}; var s = L(row) || k;
    if (vars) { for (var x in vars) { if (Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function t375(k) {
    try { var row = window.jb375 && jb375.T ? jb375.T[k] : null; if (row) return L(row); } catch (e) { }
    return t(k);
  }

  function injectCss() {
    try {
      if (el('v378StudioCss')) return;
      var st = document.createElement('style'); st.id = 'v378StudioCss';
      st.textContent =
        /* ① 디자인 선택 패널 */
        '#v378DesignPanel{margin:10px 0 4px;padding:10px;border-radius:16px;border:1.5px solid var(--line,#e2e8f0);background:var(--card,#fff);display:flex;flex-direction:column;gap:8px;max-height:56vh;overflow-y:auto;overscroll-behavior:contain;touch-action:pan-y;-webkit-overflow-scrolling:touch}' +
        '#v378DesignPanel[hidden]{display:none !important}' +
        '#v378DesignPanel>*{flex:0 0 auto}' +
        '.v378DpHead{display:flex;align-items:center;justify-content:space-between;gap:8px;min-height:36px}' +
        '.v378DpHead b{font-size:13.5px;font-weight:900;color:var(--ink,#0f172a)}' +
        '.v378DpHead button{min-height:32px;padding:0 10px;border-radius:999px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--sub,#475569);font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}' +
        '#v378DpPreview{min-height:84px;padding:12px 14px;border-radius:13px;border:1.5px solid rgba(148,163,184,.45);background:#fffdf4;color:#1f2937;display:flex;flex-direction:column;gap:4px;overflow:hidden}' +
        '#v378DpPreview b{font-size:15px;font-weight:900;line-height:1.3;word-break:keep-all}' +
        '#v378DpPreview p{margin:0;font-size:12.5px;line-height:1.5;white-space:pre-wrap;word-break:break-word;max-height:70px;overflow:hidden}' +
        '.v378DpChips{display:flex;gap:5px;flex-wrap:wrap}' +
        '.v378DpChip{display:inline-flex;align-items:center;gap:5px;min-height:28px;padding:2px 9px;border-radius:999px;border:1.5px solid var(--line,#cbd5e1);background:var(--soft,#f8fafc);color:var(--ink,#0f172a);font-size:11px;font-weight:900}' +
        '.v378DpChip i{display:inline-block;width:12px;height:12px;border-radius:50%;border:1px solid rgba(0,0,0,.25)}' +
        '.v378DpCat{border:1.5px solid var(--line,#e2e8f0);border-radius:12px;overflow:hidden;flex:0 0 auto}' +
        '.v378DpCatBtn{display:flex;align-items:center;justify-content:space-between;width:100%;min-height:42px;padding:6px 12px;border:0;background:transparent;color:var(--ink,#0f172a);font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;text-align:left}' +
        '.v378DpCatBtn i{font-style:normal;font-size:11px;transition:transform .15s}' +
        '.v378DpCatBtn[aria-expanded="true"]{background:var(--soft,#f1f5f9)}' +
        '.v378DpCatBtn[aria-expanded="true"] i{transform:rotate(180deg)}' +
        '.v378DpBody{padding:8px;display:flex;flex-direction:column;gap:8px;border-top:1.5px solid var(--line,#e2e8f0);flex:0 0 auto}' +
        '.v378DpBody[hidden]{display:none !important}' +
        '.v378DpCats{display:flex;gap:5px;flex-wrap:wrap}' +
        '.v378DpCats button{min-height:32px;padding:3px 9px;border-radius:999px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--sub,#475569);font-family:inherit;font-size:11px;font-weight:900;cursor:pointer}' +
        '.v378DpCats button.on{background:#FFD43B;border-color:#2B2110;color:#171200}' +
        '.v378DpGrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;max-height:190px;overflow-y:auto;overscroll-behavior:contain;touch-action:pan-y}' +
        '.v378DpItem{display:flex;flex-direction:column;align-items:center;gap:4px;padding:5px;border-radius:11px;border:1.5px solid var(--line,#e2e8f0);background:var(--card,#fff);cursor:pointer;min-width:0}' +
        '.v378DpItem.on{border-color:#2563EB;box-shadow:0 0 0 2px rgba(37,99,235,.25)}' +
        '.v378DpSw{width:100%;height:44px;border-radius:8px;border:1px solid rgba(0,0,0,.15);display:block}' +
        '.v378DpName{font-size:9.5px;font-weight:800;color:var(--sub,#475569);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%}' +
        '.v378ChipRow{display:flex;gap:5px;flex-wrap:wrap}' +
        '.v378ChipRow button{min-height:32px;padding:3px 10px;border-radius:999px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}' +
        '.v378ChipRow button.on{background:#FFD43B;border-color:#2B2110;color:#171200}' +
        '.v378SwRow{display:flex;align-items:center;gap:6px;flex-wrap:wrap}' +
        '.v378Sw{width:30px;height:30px;border-radius:50%;border:2px solid transparent;cursor:pointer;padding:0}' +
        '.v378Sw.on{border-color:#2563EB;box-shadow:0 0 0 2px rgba(37,99,235,.25)}' +
        '.v378ColorIn{width:44px;height:32px;border:1.5px solid var(--line,#cbd5e1);border-radius:8px;padding:0;background:transparent}' +
        /* 직접 쓰기 미디어 */
        '.v378WMedia{margin:6px 0 2px;display:flex;flex-direction:column;gap:6px}' +
        '.v378WMediaRow{display:flex;align-items:center;gap:8px;flex-wrap:wrap}' +
        '.v378WMediaBtn{min-height:36px;padding:0 12px;border-radius:11px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
        '.v378WMediaPrev{display:flex;gap:6px;flex-wrap:wrap}' +
        '.v378WMediaPrev[hidden]{display:none !important}' +
        '.v378Thumb{position:relative;width:64px;height:64px;border-radius:10px;overflow:hidden;border:1.5px solid var(--line,#e2e8f0);cursor:pointer;background:#000}' +
        '.v378Thumb img{width:100%;height:100%;object-fit:cover;display:block}' +
        '.v378Thumb .v378Play{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:22px;height:22px;border-radius:50%;background:rgba(0,0,0,.62);color:#fff;font-size:10px;line-height:22px;text-align:center}' +
        '.v378Thumb .v378X{position:absolute;right:2px;top:2px;width:18px;height:18px;border-radius:50%;border:0;background:rgba(0,0,0,.62);color:#fff;font-size:10px;line-height:18px;text-align:center;cursor:pointer;padding:0}' +
        /* AI 일기 편집 블록 */
        '#v378EditLayer{position:absolute;inset:0;pointer-events:none;z-index:4}' +
        '#v378EditLayer .v378Blk{position:absolute;pointer-events:auto;touch-action:none;user-select:none;-webkit-user-select:none;cursor:grab}' +
        '#v378EditLayer .v378Blk.v378Sel{outline:2px dashed #2563EB;outline-offset:3px;border-radius:6px}' +
        '#v378EditLayer .v378BlkTxt{padding:3px 6px;font-weight:800;line-height:1.35;white-space:pre-wrap;max-width:78%;word-break:break-word;text-shadow:0 1px 0 rgba(255,255,255,.25)}' +
        '#v378EditLayer .v378BlkPhoto{padding:5px 5px 16px;background:#fff;border-radius:2px;box-shadow:0 4px 10px rgba(0,0,0,.25);width:96px}' +
        '#v378EditLayer .v378BlkPhoto img{width:100%;display:block;border-radius:1px;pointer-events:none}' +
        '#v378EditLayer .v378BlkPhoto .v378Caption{display:block;font-size:8px;font-weight:800;color:#475569;text-align:center;margin-top:2px;height:11px;overflow:hidden;white-space:nowrap}' +
        '#v378EditLayer .v378BlkPhoto .v378Play{position:absolute;left:50%;top:42%;transform:translate(-50%,-50%);width:26px;height:26px;border-radius:50%;background:rgba(0,0,0,.62);color:#fff;font-size:12px;line-height:26px;text-align:center;pointer-events:none}' +
        '#v378EditLayer .v378BlkTkt{display:flex;align-items:stretch;border-radius:7px;overflow:visible;background:linear-gradient(135deg,#f7e6c4,#e9c98d);color:#2f1d06;box-shadow:0 5px 10px rgba(0,0,0,.22);padding:6px 9px;gap:8px;min-width:132px}' +
        '#v378EditLayer .v378BlkTkt .v378Tape{position:absolute;left:36%;top:-8px;width:46px;height:15px;background:rgba(255,248,214,.68);border-left:1px dashed rgba(180,150,80,.55);border-right:1px dashed rgba(180,150,80,.55);transform:rotate(-7deg);border-radius:2px;backdrop-filter:blur(1px);pointer-events:none}' +
        '#v378EditLayer .v378BlkTkt b{display:block;font-size:8px;font-weight:900;letter-spacing:.5px;opacity:.85}' +
        '#v378EditLayer .v378BlkTkt strong{display:block;font-size:12px;font-weight:900;line-height:1.15}' +
        '#v378EditLayer .v378BlkTkt small{display:block;font-size:8px;font-weight:800;opacity:.85}' +
        '#v378EditLayer .v378BlkTkt .v378Stub{border-left:1px dashed rgba(47,29,6,.5);padding-left:7px;display:flex;flex-direction:column;justify-content:center;font-size:8px;font-weight:900;line-height:1.25}' +
        '#v378EditHint{margin:2px 0 6px;font-size:10.5px;font-weight:800;color:var(--sub,#64748b);text-align:center}' +
        /* 글씨 추가 팝업 */
        '#v378TextPop{position:absolute;z-index:9;min-width:190px;max-width:82%;padding:8px;border-radius:13px;border:1.5px solid #2563EB;background:var(--card,#fff);box-shadow:0 10px 24px rgba(0,0,0,.28);display:flex;flex-direction:column;gap:6px}' +
        '#v378TextPop[hidden]{display:none !important}' +
        '#v378TextPop input{width:100%;box-sizing:border-box;min-height:40px;padding:7px 9px;border-radius:10px;border:1.5px solid var(--line,#cbd5e1);background:var(--bg,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:13px;font-weight:700}' +
        '#v378TextPop .v378PopBtns{display:flex;gap:6px}' +
        '#v378TextPop button{flex:1 1 0;min-height:36px;border-radius:10px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
        '#v378TextPop button.pri{background:#FFD43B;border-color:#2B2110;color:#171200}' +
        /* 블록 스타일 툴바 */
        '#v378BlkBar{position:fixed;left:8px;right:8px;bottom:calc(10px + env(safe-area-inset-bottom,0px));z-index:100045;max-width:460px;margin:0 auto;padding:9px 10px;border-radius:16px;border:1.5px solid #2B2110;background:#1d212a;color:#f2f4f8;box-shadow:0 10px 30px rgba(0,0,0,.45);display:flex;flex-direction:column;gap:7px;font-family:inherit}' +
        '#v378BlkBar[hidden]{display:none !important}' +
        '#v378BlkBar .v378BarHead{display:flex;align-items:center;justify-content:space-between;gap:8px}' +
        '#v378BlkBar .v378BarHead b{font-size:12.5px;font-weight:900}' +
        '#v378BlkBar .v378BarHead button{min-height:30px;padding:0 10px;border-radius:999px;border:1.5px solid #5b6472;background:transparent;color:#f2f4f8;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer}' +
        '#v378BlkBar .v378BarRow{display:flex;align-items:center;gap:6px;flex-wrap:wrap}' +
        '#v378BlkBar .v378BarRow>span{font-size:10.5px;font-weight:900;opacity:.82;flex:0 0 46px}' +
        '#v378BlkBar .v378BarRow button{min-height:30px;padding:0 9px;border-radius:999px;border:1.5px solid #5b6472;background:transparent;color:#f2f4f8;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer}' +
        '#v378BlkBar .v378BarRow button.on{background:#FFD43B;border-color:#2B2110;color:#171200}' +
        '#v378BlkBar .v378BarRow button.del{color:#ff8a8a;border-color:rgba(255,138,138,.55)}' +
        '#v378BlkBar input[type=range]{flex:1 1 120px;accent-color:#FFD43B}' +
        '#v378BlkBar .v378BarVal{font-size:10.5px;font-weight:900;min-width:38px;text-align:right}' +
        '#v378BlkBar .v378Sw{width:24px;height:24px;border-radius:50%;border:2px solid transparent;padding:0;cursor:pointer}' +
        '#v378BlkBar .v378Sw.on{border-color:#FFD43B}' +
        '#v378EmojiRow{display:flex;gap:5px;flex-wrap:wrap}' +
        '#v378EmojiRow button{min-height:30px;min-width:32px;padding:0 6px;border-radius:9px;border:1.5px solid #5b6472;background:transparent;color:#f2f4f8;font-size:15px;cursor:pointer}' +
        '#v378EmojiRow[hidden]{display:none !important}' +
        /* 영상 재생 오버레이 */
        '#v378VideoPlay{position:fixed;inset:0;z-index:100055;background:rgba(0,0,0,.92);display:flex;align-items:center;justify-content:center;padding:12px;box-sizing:border-box}' +
        '#v378VideoPlay[hidden]{display:none !important}' +
        '#v378VideoPlay video{max-width:100%;max-height:100%;border-radius:10px;background:#000}' +
        '#v378VideoPlayX{position:absolute;top:14px;right:14px;width:38px;height:38px;border-radius:50%;border:1.5px solid rgba(255,255,255,.5);background:rgba(0,0,0,.4);color:#fff;font-size:16px;font-weight:900;cursor:pointer}' +
        /* 쇼츠 */
        '#v378ShortsModal{position:fixed;inset:0;z-index:100060;background:rgba(6,8,12,.9);display:flex;align-items:stretch;justify-content:center;padding:10px;box-sizing:border-box}' +
        '#v378ShortsModal[hidden]{display:none !important}' +
        '#v378ShortsCard{width:100%;max-width:440px;max-height:100%;overflow-y:auto;overscroll-behavior:contain;border-radius:20px;background:#16191f;color:#f2f4f8;padding:12px;display:flex;flex-direction:column;gap:9px;font-family:inherit}' +
        '#v378ShortsHead{display:flex;align-items:center;justify-content:space-between;gap:8px}' +
        '#v378ShortsHead b{font-size:14.5px;font-weight:900}' +
        '#v378ShortsClose{min-height:32px;padding:0 11px;border-radius:999px;border:1.5px solid #5b6472;background:transparent;color:#f2f4f8;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}' +
        '#v378ShortsStage{display:flex;justify-content:center}' +
        '#v378ShortsCanvas{width:min(62vw,230px);aspect-ratio:9/16;border-radius:14px;background:#000;display:block}' +
        '#v378ShortsOpts{display:flex;gap:8px;flex-wrap:wrap}' +
        '#v378ShortsOpts label{flex:1 1 140px;display:flex;flex-direction:column;gap:4px;font-size:10.5px;font-weight:900;opacity:.86}' +
        '#v378ShortsOpts select{min-height:38px;border-radius:11px;border:1.5px solid #5b6472;background:#222733;color:#f2f4f8;font-family:inherit;font-size:12px;font-weight:800;padding:0 8px}' +
        '.v378ShortsBtns{display:flex;gap:6px;flex-wrap:wrap}' +
        '.v378ShortsBtns button{flex:1 1 45%;min-height:44px;border-radius:13px;border:1.5px solid #5b6472;background:#222733;color:#f2f4f8;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        '.v378ShortsBtns button.pri{background:#FFD43B;border-color:#2B2110;color:#171200}' +
        '.v378ShortsBtns button:disabled{opacity:.5}' +
        '#v378ShortsStatus{margin:0;min-height:16px;font-size:11.5px;font-weight:800;color:#fde68a;text-align:center}' +
        '#v378ShortsVideo{width:100%;max-height:220px;border-radius:12px;background:#000;display:none}' +
        '#v378ShortsVideo[src]{display:block}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     ① 직접 쓰기 — 디자인 선택 패널 + 미디어 첨부
     ===================================================================== */
  var directDesign = { paper: '', font: 'd', color: '#1f2937' };
  var directMedia = [];       /* [{type:'image'|'video', src, poster, name}] */
  var designPanelSeen = false;
  var dpCat = 'color';        /* 바탕지 안의 선택 카테고리 */
  var dpOpenCat = 'paper';    /* 펼쳐진 대분류 */

  function loadDesign() {
    try {
      var o = JSON.parse(lsGet(LS_DESIGN, '{}') || '{}');
      if (o && typeof o === 'object') {
        directDesign.paper = String(o.paper || '');
        directDesign.font = String(o.font || 'd');
        directDesign.color = /^#[0-9a-fA-F]{6}$/.test(String(o.color || '')) ? String(o.color) : '#1f2937';
      }
    } catch (e) { }
  }
  function saveDesign() { lsSet(LS_DESIGN, JSON.stringify(directDesign)); }

  function paperThemeOf(id) {
    try { if (window.jb376Themes && jb376Themes.byId) return jb376Themes.byId(id); } catch (e) { }
    return null;
  }
  function paperBgCss(id) {
    if (!id) return '#fffdf4';
    var it = paperThemeOf(id);
    if (!it) return '#fffdf4';
    try { if (window.jb376Themes && jb376Themes.cardBg) { var bg = jb376Themes.cardBg(it.theme); if (bg) return bg; } } catch (e) { }
    return (it.theme && it.theme.bg) || '#fffdf4';
  }
  function paperSwatchCss(it) {
    try {
      if (window.jb376Themes) {
        if (it.css) return it.css;
        if (it.photo) return "linear-gradient(180deg,rgba(8,10,18,.25),rgba(8,10,18,.25)),url('v376-themes/" + it.photo + ".webp') center/cover no-repeat";
        var th = it.theme || {};
        return th.gradient ? 'linear-gradient(150deg,' + th.bg + ' 0%,' + th.accent + ' 140%)' : th.bg;
      }
    } catch (e) { }
    return '#ccc';
  }
  function paperLabel(id) {
    if (!id) return t('paperDefault');
    var it = paperThemeOf(id);
    if (!it) return t('paperDefault');
    try { return window.jb376Themes.label(it); } catch (e) { return id; }
  }

  function applyPreview() {
    var pv = el('v378DpPreview'); if (!pv) return;
    var ti = String((el('v375MyTitle') || {}).value || '').trim();
    var bo = String((el('v375MyBody') || {}).value || '').trim();
    var b = pv.querySelector('b'), p = pv.querySelector('p');
    if (b) b.textContent = ti || t('designTitle');
    if (p) p.textContent = bo || t('previewPh');
    pv.style.background = paperBgCss(directDesign.paper);
    var lightOnDark = false;
    var it = paperThemeOf(directDesign.paper);
    if (it && it.photo) lightOnDark = true;
    if (it && it.theme && it.theme.bg) {
      try {
        var h = String(it.theme.bg).replace('#', '');
        if (h.length === 3) h = h.charAt(0) + h.charAt(0) + h.charAt(1) + h.charAt(1) + h.charAt(2) + h.charAt(2);
        var r = parseInt(h.slice(0, 2), 16), g = parseInt(h.slice(2, 4), 16), bl = parseInt(h.slice(4, 6), 16);
        if ((r * 299 + g * 587 + bl * 114) / 1000 < 128) lightOnDark = true;
      } catch (e0) { }
    }
    pv.style.color = directDesign.color || (lightOnDark ? '#fff' : '#1f2937');
    pv.style.fontFamily = fontFam(directDesign.font);
    pv.style.borderColor = 'rgba(148,163,184,.45)';
  }
  function paintChips() {
    var box = el('v378DpChips'); if (!box) return;
    box.innerHTML =
      '<span class="v378DpChip" data-v378-chip="paper">' + esc(t('chipPaper')) + ': ' + esc(paperLabel(directDesign.paper)) + '</span>' +
      '<span class="v378DpChip" data-v378-chip="font">' + esc(t('chipFont')) + ': ' + esc(fontLabel(directDesign.font)) + '</span>' +
      '<span class="v378DpChip" data-v378-chip="color">' + esc(t('chipColor')) + ' <i style="background:' + esc(directDesign.color) + '"></i></span>';
  }
  function paintPaperGrid() {
    var box = el('v378DpPaperList'); if (!box) return;
    var cats = [], items = [];
    try { cats = (window.jb376Themes && jb376Themes.CATS) ? jb376Themes.CATS : []; items = (window.jb376Themes && jb376Themes.THEMES) ? jb376Themes.THEMES : []; } catch (e) { }
    var ch = '<div class="v378DpCats">';
    for (var i = 0; i < cats.length; i++) {
      ch += '<button type="button" class="' + (dpCat === cats[i].id ? 'on' : '') + '" data-v378-dpcat="' + esc(cats[i].id) + '">' + esc(L(cats[i].lb)) + '</button>';
    }
    ch += '</div><div class="v378DpGrid">';
    ch += '<button type="button" class="v378DpItem' + (directDesign.paper === '' ? ' on' : '') + '" data-v378-paper=""><span class="v378DpSw" style="background:#fffdf4"></span><span class="v378DpName">' + esc(t('paperDefault')) + '</span></button>';
    for (var j = 0; j < items.length; j++) {
      var it = items[j]; if (!it || it.cat !== dpCat) continue;
      var nm = ''; try { nm = window.jb376Themes.label(it); } catch (e1) { nm = it.id; }
      ch += '<button type="button" class="v378DpItem' + (directDesign.paper === it.id ? ' on' : '') + '" data-v378-paper="' + esc(it.id) + '"><span class="v378DpSw" style="background:' + esc(paperSwatchCss(it)) + '"></span><span class="v378DpName">' + esc(nm) + '</span></button>';
    }
    ch += '</div>';
    box.innerHTML = ch;
  }
  function paintFontRow() {
    var box = el('v378DpFontRow'); if (!box) return;
    var h = '';
    for (var i = 0; i < FONTS.length; i++) {
      h += '<button type="button" class="' + (directDesign.font === FONTS[i].id ? 'on' : '') + '" data-v378-font="' + FONTS[i].id + '" style="font-family:' + FONTS[i].fam + '">' + esc(L(FONTS[i].lb)) + '</button>';
    }
    box.innerHTML = h;
  }
  function paintColorRow() {
    var box = el('v378DpColorRow'); if (!box) return;
    var h = '';
    for (var i = 0; i < COLORS.length; i++) {
      h += '<button type="button" class="v378Sw' + (directDesign.color.toLowerCase() === COLORS[i].toLowerCase() ? ' on' : '') + '" data-v378-color="' + COLORS[i] + '" style="background:' + COLORS[i] + '" aria-label="' + COLORS[i] + '"></button>';
    }
    box.innerHTML = h;
    var ci = el('v378DpColor');
    if (ci && String(ci.value).toLowerCase() !== directDesign.color.toLowerCase()) { try { ci.value = directDesign.color; } catch (e) { } }
  }
  function paintDesignPanel() {
    var p = el('v378DesignPanel'); if (!p) return;
    var cats = ['paper', 'font', 'color'];
    for (var i = 0; i < cats.length; i++) {
      var id = cats[i];
      var btn = p.querySelector('[data-v378-dphead="' + id + '"]'), body = p.querySelector('[data-v378-dpbody="' + id + '"]');
      var on = dpOpenCat === id;
      if (btn) btn.setAttribute('aria-expanded', on ? 'true' : 'false');
      if (body) body.hidden = !on;
    }
    paintPaperGrid(); paintFontRow(); paintColorRow(); paintChips(); applyPreview();
  }
  function ensureDesignPanel() {
    try {
      var form = el('v375MyDiary'); if (!form) return null;
      injectCss();
      /* 직접 쓰기 미디어 첨부 줄 */
      if (!el('v378WMedia')) {
        var wm = document.createElement('div'); wm.id = 'v378WMedia'; wm.className = 'v378WMedia';
        wm.innerHTML = '<div class="v378WMediaRow">' +
          '<input type="file" id="v378WriteMediaInput" accept="image/*,video/*" multiple hidden>' +
          '<button type="button" class="v378WMediaBtn" id="v378WriteMediaBtn">' + esc(t('mediaAdd')) + '</button></div>' +
          '<div class="v378WMediaPrev" id="v378WriteMediaPrev" hidden></div>';
        var sv = el('v375MySave');
        if (sv && sv.parentNode === form) form.insertBefore(wm, sv); else form.appendChild(wm);
      }
      var p = el('v378DesignPanel');
      if (!p) {
        p = document.createElement('div'); p.id = 'v378DesignPanel'; p.hidden = true;
        p.setAttribute('role', 'region'); p.setAttribute('aria-label', t('designTitle'));
        p.innerHTML =
          '<div class="v378DpHead"><b>' + esc(t('designTitle')) + '</b><button type="button" id="v378DpX">' + esc(t('collapse')) + '</button></div>' +
          '<div id="v378DpPreview"><b></b><p></p></div>' +
          '<div class="v378DpChips" id="v378DpChips"></div>' +
          '<div class="v378DpCat"><button type="button" class="v378DpCatBtn" data-v378-dphead="paper" aria-expanded="true">' + esc(t('paper')) + '<i>▾</i></button>' +
            '<div class="v378DpBody" data-v378-dpbody="paper"><div id="v378DpPaperList"></div></div></div>' +
          '<div class="v378DpCat"><button type="button" class="v378DpCatBtn" data-v378-dphead="font" aria-expanded="false">' + esc(t('font')) + '<i>▾</i></button>' +
            '<div class="v378DpBody" data-v378-dpbody="font" hidden><div class="v378ChipRow" id="v378DpFontRow"></div></div></div>' +
          '<div class="v378DpCat"><button type="button" class="v378DpCatBtn" data-v378-dphead="color" aria-expanded="false">' + esc(t('textColor')) + '<i>▾</i></button>' +
            '<div class="v378DpBody" data-v378-dpbody="color" hidden><div class="v378SwRow"><div class="v378ChipRow" id="v378DpColorRow" style="flex:1 1 auto"></div><input type="color" class="v378ColorIn" id="v378DpColor" value="' + esc(directDesign.color) + '"></div></div></div>';
        var sv2 = el('v375MySave');
        if (sv2 && sv2.parentNode === form) form.insertBefore(p, sv2.nextSibling); else form.appendChild(p);
      }
      paintDesignPanel();
      return p;
    } catch (e) { return null; }
  }
  function showDesignPanel() { var p = el('v378DesignPanel'); if (p && p.hidden) { p.hidden = false; paintDesignPanel(); } }

  function paintDirectMedia() {
    var box = el('v378WriteMediaPrev'); if (!box) return;
    box.hidden = !directMedia.length;
    var h = '';
    for (var i = 0; i < directMedia.length; i++) {
      var m = directMedia[i] || {};
      var src = m.type === 'video' ? (m.poster || m.src || '') : (m.src || '');
      h += '<div class="v378Thumb" data-v378-wmedia="' + i + '">' +
        (src ? '<img src="' + esc(src) + '" alt="">' : '') +
        (m.type === 'video' ? '<span class="v378Play">▶</span>' : '') +
        '<button type="button" class="v378X" data-v378-wmedel="' + i + '" aria-label="' + esc(t('mediaDel')) + '">✕</button></div>';
    }
    box.innerHTML = h;
  }
  function videoPosterFromFile(file, cb) {
    try {
      var url = URL.createObjectURL(file);
      var v = document.createElement('video');
      v.preload = 'metadata'; v.muted = true; v.playsInline = true; v.src = url;
      var done = false;
      function fin(poster) {
        if (done) return; done = true;
        try { URL.revokeObjectURL(url); } catch (e0) { }
        cb(poster || '');
      }
      v.onloadeddata = function () { try { v.currentTime = Math.min(0.15, (v.duration || 1) / 3); } catch (e1) { } };
      v.onseeked = function () {
        try {
          var w = v.videoWidth || 320, h = v.videoHeight || 240;
          var sc = Math.min(1, 480 / Math.max(1, w));
          var cv = document.createElement('canvas'); cv.width = Math.max(1, Math.round(w * sc)); cv.height = Math.max(1, Math.round(h * sc));
          var cx = cv.getContext('2d'); cx.drawImage(v, 0, 0, cv.width, cv.height);
          fin(cv.toDataURL('image/jpeg', 0.72));
        } catch (e2) { fin(''); }
      };
      v.onerror = function () { fin(''); };
      setTimeout(function () { if (!done) { try { if (v.videoWidth) v.onseeked(); } catch (e3) { fin(''); } } }, 1800);
    } catch (e) { cb(''); }
  }
  function readSmallDataUrl(file, maxBytes, cb) {
    try {
      if (!file || Number(file.size || 0) > (maxBytes || 700000)) { cb(''); return; }
      var fr = new FileReader();
      fr.onload = function () { cb(String(fr.result || '')); };
      fr.onerror = function () { cb(''); };
      fr.readAsDataURL(file);
    } catch (e) { cb(''); }
  }
  function addDirectFiles(files) {
    var arr = [];
    try { for (var i = 0; i < (files || []).length; i++) if (files[i]) arr.push(files[i]); } catch (e) { arr = []; }
    for (var k = 0; k < arr.length; k++) {
      (function (f) {
        var isVid = String(f.type || '').indexOf('video/') === 0;
        if (isVid) {
          videoPosterFromFile(f, function (poster) {
            readSmallDataUrl(f, 700000, function (du) {
              directMedia.push({ type: 'video', poster: poster, src: du, name: String(f.name || 'video'), at: Number(f.lastModified) || Date.now() });
              paintDirectMedia();
            });
          });
        } else {
          try {
            if (window.jb285 && typeof jb285.compressFile === 'function') {
              jb285.compressFile(f, function (res) {
                if (res && res.dataUrl) directMedia.push({ type: 'image', src: res.dataUrl, name: String(f.name || 'photo'), at: Number(f.lastModified) || Date.now() });
                else directMedia.push({ type: 'image', src: '', name: String(f.name || 'photo'), at: Date.now() });
                paintDirectMedia();
              });
            } else {
              var fr = new FileReader();
              fr.onload = function () { directMedia.push({ type: 'image', src: String(fr.result || ''), name: String(f.name || 'photo'), at: Date.now() }); paintDirectMedia(); };
              fr.readAsDataURL(f);
            }
          } catch (e0) { }
        }
      })(arr[k]);
    }
  }

  /* 직접 쓰기 저장 — v375 myDiarySubmit 과 같은 동작 + design · media 저장 */
  function submitDirectDiary() {
    try {
      var ti = el('v375MyTitle'), bo = el('v375MyBody');
      var title = ti ? String(ti.value || '').trim() : '', body = bo ? String(bo.value || '').trim() : '';
      if (!title) { toast(t('needTitle')); try { ti.focus(); } catch (e0) { } return false; }
      var shareBtn = el('v375MyDiary') ? el('v375MyDiary').querySelector('[data-v375-share="1"].on') : null;
      var share = !!shareBtn;
      if (share && window.jb375 && typeof jb375.loggedIn === 'function' && !jb375.loggedIn()) {
        try { jb375.openGate({ el: el('v375MySave') }); return false; } catch (e1) { }
      }
      var load = (window.jb375 && jb375.myDiaryLoad) ? jb375.myDiaryLoad : function () { try { return JSON.parse(lsGet('jb375_my_diary_v1', '[]') || '[]'); } catch (e) { return []; } };
      var save = (window.jb375 && jb375.myDiarySave) ? jb375.myDiarySave : function (a) { lsSet('jb375_my_diary_v1', JSON.stringify(a || [])); };
      var a = load();
      var item = {
        id: 'd' + Date.now().toString(36) + Math.floor(Math.random() * 1e4).toString(36),
        title: title.slice(0, 80), body: body.slice(0, 2000), at: Date.now(), share: share,
        design: { paper: directDesign.paper, font: directDesign.font, color: directDesign.color },
        media: directMedia.slice(0, 12)
      };
      a.unshift(item);
      save(a);
      if (ti) ti.value = ''; if (bo) bo.value = '';
      directMedia = []; paintDirectMedia();
      try { if (window.jb375 && jb375.paintDateList) jb375.paintDateList(); } catch (e2) { }
      hap();
      if (share) {
        toast(t375('myShared'));
        try {
          var dtEl = el('v276DiaryTitle'), dbEl = el('v276DiaryBody');
          if (dtEl) dtEl.value = title; if (dbEl) dbEl.value = body;
          if (window.jb276 && typeof jb276.diarySubmit === 'function') jb276.diarySubmit();
        } catch (e3) { }
      } else toast(t375('mySaved'));
      return true;
    } catch (e) { return false; }
  }

  /* 내 일기 목록 카드에 디자인·미디어 반영 */
  function decorateMyList() {
    try {
      var box = el('v375MyList'); if (!box) return;
      var list = (window.jb375 && jb375.myDiaryLoad) ? jb375.myDiaryLoad() : [];
      var map = {};
      for (var i = 0; i < list.length; i++) if (list[i] && list[i].id) map[String(list[i].id)] = list[i];
      var cards = qsa('.v377DiaryCard[data-v377-kind="manual"]', box);
      for (var j = 0; j < cards.length; j++) {
        var c = cards[j], it = map[String(c.getAttribute('data-v377-did') || '')];
        if (!it) continue;
        var body = c.querySelector('.v375dItemBody');
        var d = it.design || null;
        if (body && d && !body.getAttribute('data-v378-styled')) {
          body.setAttribute('data-v378-styled', '1');
          body.style.fontFamily = fontFam(d.font || 'd');
          if (d.color) body.style.color = d.color;
          if (d.paper) {
            c.style.background = paperBgCss(d.paper);
            c.style.borderRadius = '14px';
            var ttl = c.querySelector('.v375dItemTtl');
            if (ttl && paperThemeOf(d.paper) && paperThemeOf(d.paper).photo) { ttl.style.color = '#fff'; }
            else if (ttl) ttl.style.color = d.color || '';
          }
        }
        if (!c.getAttribute('data-v378-media' ) && it.media && it.media.length) {
          c.setAttribute('data-v378-media', '1');
          var pv = document.createElement('div'); pv.className = 'v378WMediaPrev'; pv.style.marginTop = '6px';
          var h = '';
          for (var k = 0; k < it.media.length; k++) {
            var m = it.media[k] || {};
            var src = m.type === 'video' ? (m.poster || m.src || '') : (m.src || '');
            h += '<div class="v378Thumb" data-v378-mmedia="' + k + '">' + (src ? '<img src="' + esc(src) + '" alt="">' : '') + (m.type === 'video' ? '<span class="v378Play">▶</span>' : '') + '</div>';
          }
          pv.innerHTML = h;
          var foot = c.querySelector('.v375dItemFoot');
          if (foot && foot.parentNode) foot.parentNode.insertBefore(pv, foot); else c.appendChild(pv);
        }
      }
    } catch (e) { }
  }
  function findManualMedia(div) {
    try {
      var card = div.closest ? div.closest('.v377DiaryCard') : null; if (!card) return null;
      var id = String(card.getAttribute('data-v377-did') || '');
      var list = (window.jb375 && jb375.myDiaryLoad) ? jb375.myDiaryLoad() : [];
      for (var i = 0; i < list.length; i++) if (list[i] && String(list[i].id) === id) return list[i];
    } catch (e) { }
    return null;
  }

  /* =====================================================================
     ③ 동영상 재생 오버레이
     ===================================================================== */
  function playVideo(src, title) {
    try {
      if (!src) { toast(t('stVideoNoSrc')); return false; }
      var ov = el('v378VideoPlay');
      if (!ov) {
        ov = document.createElement('div'); ov.id = 'v378VideoPlay'; ov.hidden = true;
        ov.innerHTML = '<button type="button" id="v378VideoPlayX" aria-label="' + esc(t('close')) + '">✕</button><video id="v378VideoPlayEl" controls playsinline preload="metadata"></video>';
        document.body.appendChild(ov);
      }
      var v = el('v378VideoPlayEl');
      if (v) { v.src = src; try { v.currentTime = 0; v.play(); } catch (e0) { } }
      ov.hidden = false;
      return true;
    } catch (e) { return false; }
  }
  function closeVideo() {
    var ov = el('v378VideoPlay'); if (ov) ov.hidden = true;
    var v = el('v378VideoPlayEl'); if (v) { try { v.pause(); } catch (e) { } }
  }

  /* =====================================================================
     ④ 항공권 정보
     ===================================================================== */
  function ticketInfo() {
    try {
      var raw = lsGet('jb169_vault_meta_v1', '');
      if (!raw) return null;
      var m = JSON.parse(raw) || {};
      var t0 = m.ticket || m.eticket || m.returnTicket || m.eticket_return || null;
      if (!t0 || typeof t0 !== 'object') return null;
      var from = String(t0.from || t0.dep || t0.fromAirport || '').toUpperCase().trim();
      var to = String(t0.to || t0.arr || t0.toAirport || '').toUpperCase().trim();
      var flight = String(t0.flight || t0.flightNo || '').toUpperCase().trim();
      var date = String(t0.date || '').trim();
      if (!from && !to && !flight && !date) return null;
      return { from: from, to: to, flight: flight, date: date };
    } catch (e) { return null; }
  }
  function ticketRouteText(tk) {
    if (!tk) return '';
    var r = '';
    if (tk.from && tk.to) r = tk.from + ' → ' + tk.to;
    else if (tk.to) r = '→ ' + tk.to;
    else if (tk.from) r = tk.from + ' →';
    return r;
  }

  /* =====================================================================
     ② AI 일기 결과 편집 캔버스
     ===================================================================== */
  var edit = {
    entryId: '', idx: 0, dayKey: '', blocks: [], sel: null,
    drag: null, lpTimer: 0, pinching: null, active: false
  };
  var runtimeVideoSrc = {};     /* blockId → objectURL / dataURL (이번 세션 재생용) */
  var pendingVideos = [];       /* [{poster, src, date, name}] */

  function aiLoad() {
    try { var a = JSON.parse(lsGet(LS_AIDIARY, '[]') || '[]'); return Array.isArray(a) ? a : []; } catch (e) { return []; }
  }
  function aiSave(a) { lsSet(LS_AIDIARY, JSON.stringify((a || []).slice(0, 30))); }
  function findEntry(list, id) {
    if (id) for (var i = 0; i < list.length; i++) if (list[i] && String(list[i].id) === String(id)) return list[i];
    return list.length ? list[0] : null;
  }
  function parseIdx() {
    try {
      var ind = el('v265DiaryInd'); var tx = ind ? String(ind.textContent || '') : '';
      var m = tx.match(/(\d+)/);
      if (m) return Math.max(0, parseInt(m[1], 10) - 1);
    } catch (e) { }
    return 0;
  }
  function dayDateKey(ms) {
    var d = new Date(Number(ms) || Date.now());
    return d.getFullYear() + '-' + (d.getMonth() < 9 ? '0' : '') + (d.getMonth() + 1) + '-' + (d.getDate() < 10 ? '0' : '') + d.getDate();
  }
  function uid(prefix) { return (prefix || 'b') + Date.now().toString(36) + Math.floor(Math.random() * 1e4).toString(36); }

  function buildDefaultBlocks(day) {
    var out = [];
    var imgs = (day && Array.isArray(day.imgs)) ? day.imgs : [];
    for (var i = 0; i < imgs.length && i < 6; i++) {
      var im = imgs[i] || {}; if (!im.src) continue;
      out.push({ id: uid('p'), type: 'photo', src: String(im.src), x: 20 + (i % 3) * 30, y: 66 + Math.floor(i / 3) * 16, rot: (i % 2 ? 3 : -3), scale: 1 });
    }
    /* 저장된 항공권 정보가 있으면 마스킹테이프 티켓 스티커 자동 배치 */
    var tk = ticketInfo();
    if (tk) out.push({ id: uid('t'), type: 'ticket', x: 68, y: 8, rot: 6, scale: 1, tk: tk });
    /* 같은 날짜의 동영상 첨부 */
    var dkey = String((day && day.date) || '');
    for (var v = 0; v < pendingVideos.length; v++) {
      var pv = pendingVideos[v];
      if (pv.date && dkey && pv.date === dkey) {
        var bid = uid('v');
        if (pv.src) runtimeVideoSrc[bid] = pv.src;
        out.push({ id: bid, type: 'video', poster: pv.poster || '', src: pv.src || '', x: 24, y: 58, rot: -2, scale: 1 });
        pv.used = true;
      }
    }
    return out;
  }

  function currentDayObj() {
    var list = aiLoad();
    var e = findEntry(list, edit.entryId);
    if (!e) return null;
    var days = e.days || [];
    if (!days.length) return null;
    var idx = Math.max(0, Math.min(days.length - 1, edit.idx));
    return { entry: e, day: days[idx] || {}, idx: idx, list: list };
  }
  function persistBlocks(force) {
    try {
      var cur = currentDayObj(); if (!cur) return false;
      if (!force && !edit.blocks.length) return false;
      cur.day.blocks = edit.blocks.slice();
      aiSave(cur.list);
      return true;
    } catch (e) { return false; }
  }

  function ensureEditLayer() {
    try {
      var scrap = el('v283Scrap'); if (!scrap) return null;
      injectCss();
      var layer = el('v378EditLayer');
      if (!layer) {
        layer = document.createElement('div'); layer.id = 'v378EditLayer';
        scrap.appendChild(layer);
      }
      /* 빈 곳 탭 → 글씨 추가 팝업 */
      var pop = el('v378TextPop');
      if (!pop) {
        pop = document.createElement('div'); pop.id = 'v378TextPop'; pop.hidden = true;
        pop.innerHTML = '<input id="v378TextPopIn" type="text" maxlength="120" placeholder="' + esc(t('addTextPh')) + '">' +
          '<div class="v378PopBtns"><button type="button" id="v378TextPopCancel">' + esc(t('cancel')) + '</button><button type="button" class="pri" id="v378TextPopAdd">' + esc(t('add')) + '</button></div>';
        scrap.appendChild(pop);
      }
      /* 편집 안내 (한 줄) */
      var hint = el('v378EditHint');
      if (!hint) {
        hint = document.createElement('p'); hint.id = 'v378EditHint'; hint.className = 'v378EditHint';
        var rt = el('v265DiaryRoute');
        if (rt && rt.parentNode) rt.parentNode.insertBefore(hint, rt); else scrap.appendChild(hint);
      }
      hint.textContent = L({ ko: '빈 곳을 탭하면 글씨를 넣고, 블록을 길게 누르면 꾸밀 수 있어요', en: 'Tap an empty spot to add text · long-press a block to style it', ja: '空いた所をタップすると文字を追加、長押しで飾れます', zh: '点击空白处添加文字，长按区块可调整样式', th: 'แตะที่ว่างเพื่อเพิ่มข้อความ · กดค้างที่บล็อกเพื่อตกแต่ง', vi: 'Chạm chỗ trống để thêm chữ · nhấn giữ khối để chỉnh kiểu', es: 'Toca un espacio vacío para añadir texto · mantén pulsado un bloque para editar', ru:'Коснитесь пустого места, чтобы добавить текст · нажмите и удерживайте блок, чтобы стилизовать его' });
      return layer;
    } catch (e) { return null; }
  }

  function blockStyleStr(b) {
    var s = 'left:' + (Number(b.x) || 0).toFixed(1) + '%;top:' + (Number(b.y) || 0).toFixed(1) + '%;';
    s += 'transform:translate(-50%,-50%) rotate(' + (Number(b.rot) || 0) + 'deg) scale(' + (Number(b.scale) || 1) + ');';
    return s;
  }
  function blockHtml(b) {
    var sel = (edit.sel === b.id) ? ' v378Sel' : '';
    var st = blockStyleStr(b);
    if (b.type === 'text') {
      var sz = Math.max(60, Math.min(260, Number(b.size) || 100));
      st += 'font-family:' + fontFam(b.font || 'd') + ';font-size:' + (Math.round(14 * sz / 100 * 10) / 10) + 'px;';
      if (b.color) st += 'color:' + esc(b.color) + ';';
      return '<div class="v378Blk v378BlkTxt' + sel + '" data-v378-blk="' + esc(b.id) + '" style="' + st + '">' + esc(b.text || '') + '</div>';
    }
    if (b.type === 'photo' || b.type === 'video') {
      var src = (b.type === 'video') ? (b.poster || runtimeVideoSrc[b.id] || b.src || '') : (b.src || '');
      return '<div class="v378Blk v378BlkPhoto' + sel + '" data-v378-blk="' + esc(b.id) + '" style="' + st + '">' +
        (src ? '<img src="' + esc(src) + '" alt="" draggable="false">' : '<div style="width:86px;height:86px;background:#eee"></div>') +
        (b.type === 'video' ? '<span class="v378Play">▶</span>' : '') +
        '<span class="v378Caption">' + esc(b.caption || (b.type === 'video' ? L({ ko: '동영상', en: 'Video', ja: '動画', zh: '视频', th: 'วิดีโอ', vi: 'Video', es: 'Vídeo', ru:'Видео' }) : '')) + '</span></div>';
    }
    if (b.type === 'ticket') {
      var tk = b.tk || ticketInfo() || {};
      return '<div class="v378Blk v378BlkTkt' + sel + '" data-v378-blk="' + esc(b.id) + '" style="' + st + '">' +
        '<span class="v378Tape"></span>' +
        '<div><b>' + esc(t('ticketTitle')) + '</b><strong>' + esc(ticketRouteText(tk) || 'BKK · 2027') + '</strong><small>' + esc([tk.flight, tk.date].filter(Boolean).join(' · ')) + '</small></div>' +
        '<div class="v378Stub"><span>' + esc(tk.flight || 'JB') + '</span><span>' + esc(String(tk.date || '').slice(0, 10) || 'TRIP') + '</span></div>' +
        '</div>';
    }
    return '';
  }
  function renderBlocks() {
    var layer = el('v378EditLayer'); if (!layer) return;
    var h = '', hasTkt = false;
    for (var i = 0; i < edit.blocks.length; i++) { if (edit.blocks[i] && edit.blocks[i].type === 'ticket') hasTkt = true; h += blockHtml(edit.blocks[i]); }
    layer.innerHTML = h;
    var pola = el('v283PolaRow'); if (pola) pola.classList.add('v378Hide');
    /* 기본 정적 티켓은 우리 티켓 스티커 블록이 있을 때만 숨긴다 */
    var st = el('v283Ticket'); if (st) st.classList.toggle('v378Hide', hasTkt);
  }
  function findBlock(id) {
    for (var i = 0; i < edit.blocks.length; i++) if (edit.blocks[i] && String(edit.blocks[i].id) === String(id)) return edit.blocks[i];
    return null;
  }
  function selectBlock(id) {
    edit.sel = id || null;
    var layer = el('v378EditLayer'); if (!layer) return;
    qsa('.v378Blk', layer).forEach(function (n) { n.classList.toggle('v378Sel', n.getAttribute('data-v378-blk') === edit.sel); });
  }

  /* ---------- 블록 스타일 툴바 ---------- */
  function ensureBlockBar() {
    var bar = el('v378BlkBar');
    if (!bar) {
      bar = document.createElement('div'); bar.id = 'v378BlkBar'; bar.hidden = true; bar.setAttribute('role', 'dialog');
      document.body.appendChild(bar);
    }
    return bar;
  }
  function closeBlockBar() { var b = el('v378BlkBar'); if (b) b.hidden = true; selectBlock(null); }
  function openBlockBar(id) {
    var b = findBlock(id); if (!b) return false;
    selectBlock(id);
    var bar = ensureBlockBar();
    var h = '<div class="v378BarHead"><b>' + esc(b.type === 'text' ? t('editText') : (b.type === 'photo' ? t('editPhoto') : (b.type === 'video' ? t('editVideo') : t('editTicket')))) + '</b>' +
      '<button type="button" data-v378-barclose="1">' + esc(t('done')) + '</button></div>';
    if (b.type === 'text') {
      var sz = Math.round(Number(b.size) || 100);
      h += '<div class="v378BarRow"><span>' + esc(t('size')) + '</span>' +
        '<button type="button" data-v378-bsz="-10">-</button><span id="v378BarSz">' + sz + '%</span><button type="button" data-v378-bsz="10">+</button></div>' +
        '<div class="v378BarRow"><span>' + esc(t('font')) + '</span>';
      for (var i = 0; i < FONTS.length; i++) h += '<button type="button" class="' + ((b.font || 'd') === FONTS[i].id ? 'on' : '') + '" data-v378-bfont="' + FONTS[i].id + '">' + esc(L(FONTS[i].lb)) + '</button>';
      h += '</div><div class="v378BarRow"><span>' + esc(t('color')) + '</span>';
      for (var c = 0; c < COLORS.length; c++) h += '<button type="button" class="v378Sw' + (String(b.color || '').toLowerCase() === COLORS[c].toLowerCase() ? ' on' : '') + '" data-v378-bcolor="' + COLORS[c] + '" style="background:' + COLORS[c] + '" aria-label="' + COLORS[c] + '"></button>';
      h += '<button type="button" data-v378-bcolor-pick="1">' + esc(t('color')) + '</button></div>' +
        '<div class="v378BarRow"><span>' + esc(t('emoji')) + '</span><button type="button" data-v378-bemoji="1">' + esc(t('emoji')) + '</button>' +
        '<button type="button" class="del" data-v378-bdel="1" style="margin-left:auto">' + esc(t('del')) + '</button></div>' +
        '<div id="v378EmojiRow" hidden>' + ['🙂', '😍', '✈️', '🌅', '🍜', '🏖️', '📍', '🌟'].map(function (e) { return '<button type="button" data-v378-bemoji-v="' + e + '">' + e + '</button>'; }).join('') + '</div>';
    } else {
      var rot = Math.round(Number(b.rot) || 0), sc = Math.round((Number(b.scale) || 1) * 100);
      h += '<div class="v378BarRow"><span>' + esc(t('rotate')) + '</span><input type="range" id="v378BlkRot" min="-180" max="180" step="1" value="' + rot + '"><span class="v378BarVal" id="v378BlkRotV">' + rot + '°</span></div>' +
        '<div class="v378BarRow"><span>' + esc(t('scale')) + '</span><input type="range" id="v378BlkScale" min="50" max="250" step="5" value="' + sc + '"><span class="v378BarVal" id="v378BlkScaleV">' + sc + '%</span></div>' +
        '<div class="v378BarRow"><span></span><button type="button" class="del" data-v378-bdel="1">' + esc(t('del')) + '</button></div>';
    }
    bar.innerHTML = h;
    bar.hidden = false;
    return true;
  }
  function refreshBlockEl(b) {
    try {
      var layer = el('v378EditLayer'); if (!layer || !b) return;
      var n = layer.querySelector('[data-v378-blk="' + String(b.id).replace(/"/g, '\\"') + '"]');
      if (!n) return;
      var st = blockStyleStr(b);
      if (b.type === 'text') {
        var sz = Math.max(60, Math.min(260, Number(b.size) || 100));
        st += 'font-family:' + fontFam(b.font || 'd') + ';font-size:' + (Math.round(14 * sz / 100 * 10) / 10) + 'px;';
        if (b.color) st += 'color:' + b.color + ';';
        n.textContent = b.text || '';
      }
      n.setAttribute('style', st);
    } catch (e) { }
  }

  /* ---------- 편집 레이어 동작 (끌기 · 롱프레스 · 핀치 · 빈 곳 탭) ---------- */
  function layerRect() {
    var scrap = el('v283Scrap'); if (!scrap) return null;
    return scrap.getBoundingClientRect();
  }
  function onBlockPointerDown(ev) {
    var tg = ev && ev.target; if (!tg || !tg.closest) return;
    var node = tg.closest('[data-v378-blk]'); if (!node) return;
    var id = node.getAttribute('data-v378-blk');
    var b = findBlock(id); if (!b) return;
    /* 핀치 두 손가락은 별도 */
    if (ev.touches && ev.touches.length === 2) return;
    ev.preventDefault();
    var r = layerRect(); if (!r) return;
    edit.drag = { id: id, sx: ev.clientX, sy: ev.clientY, ox: Number(b.x) || 0, oy: Number(b.y) || 0, r: r, moved: false, node: node, pid: ev.pointerId != null ? ev.pointerId : null };
    selectBlock(id);
    try { if (edit.lpTimer) clearTimeout(edit.lpTimer); } catch (e0) { }
    edit.lpTimer = setTimeout(function () {
      try {
        edit.lpTimer = 0;
        if (edit.drag && !edit.drag.moved) { edit.drag.locked = true; openBlockBar(id); hap(); }
      } catch (e1) { }
    }, 560);
  }
  function onBlockPointerMove(ev) {
    var d = edit.drag; if (!d || d.locked) return;
    var dx = ev.clientX - d.sx, dy = ev.clientY - d.sy;
    if (!d.moved && Math.abs(dx) + Math.abs(dy) < 6) return;
    if (!d.moved) { d.moved = true; try { if (edit.lpTimer) clearTimeout(edit.lpTimer); } catch (e0) { } }
    var b = findBlock(d.id); if (!b) return;
    b.x = Math.max(4, Math.min(96, d.ox + dx / d.r.width * 100));
    b.y = Math.max(4, Math.min(96, d.oy + dy / d.r.height * 100));
    if (d.node) {
      d.node.style.left = b.x.toFixed(1) + '%';
      d.node.style.top = b.y.toFixed(1) + '%';
    }
  }
  function onBlockPointerUp(ev) {
    var d = edit.drag;
    try { if (edit.lpTimer) { clearTimeout(edit.lpTimer); edit.lpTimer = 0; } } catch (e0) { }
    if (!d) return;
    edit.drag = null;
    if (d.moved) { persistBlocks(); hap(); return; }
    if (!d.locked) {
      /* 짧게 탭 — 동영상 블록은 바로 재생 (대표 프레임 썸네일 위 탭) */
      var bb = findBlock(d.id);
      if (bb && bb.type === 'video') {
        var vs = runtimeVideoSrc[d.id] || bb.src || '';
        if (vs) playVideo(vs, bb.caption || '');
      }
    }
  }
  /* 핀치(두 손가락) — 선택 블록 크기 조절 */
  function touchDist(t) {
    var dx = t[0].clientX - t[1].clientX, dy = t[0].clientY - t[1].clientY;
    return Math.sqrt(dx * dx + dy * dy);
  }
  function onLayerTouchStart(ev) {
    if (!ev || !ev.touches || ev.touches.length !== 2) return;
    if (!edit.sel) return;
    var b = findBlock(edit.sel); if (!b) return;
    edit.pinching = { id: b.id, d0: touchDist(ev.touches), s0: Number(b.scale) || 1 };
    ev.preventDefault();
  }
  function onLayerTouchMove(ev) {
    if (!edit.pinching || !ev.touches || ev.touches.length !== 2) return;
    var b = findBlock(edit.pinching.id); if (!b) return;
    var d = touchDist(ev.touches);
    var ratio = d / Math.max(1, edit.pinching.d0);
    b.scale = Math.max(0.5, Math.min(2.5, edit.pinching.s0 * ratio));
    refreshBlockEl(b);
    var sv = el('v378BlkScale'), svv = el('v378BlkScaleV');
    if (sv) sv.value = Math.round(b.scale * 100);
    if (svv) svv.textContent = Math.round(b.scale * 100) + '%';
    ev.preventDefault();
  }
  function onLayerTouchEnd() {
    if (edit.pinching) { edit.pinching = null; persistBlocks(); }
  }

  function openTextPop(clientX, clientY) {
    var scrap = el('v283Scrap'), pop = el('v378TextPop'); if (!scrap || !pop) return;
    var r = scrap.getBoundingClientRect();
    var px = Math.max(6, Math.min(r.width - 200, clientX - r.left));
    var py = Math.max(6, Math.min(r.height - 90, clientY - r.top));
    pop.style.left = Math.round(px) + 'px';
    pop.style.top = Math.round(py) + 'px';
    pop.setAttribute('data-x', String(Math.max(6, Math.min(94, (clientX - r.left) / r.width * 100))));
    pop.setAttribute('data-y', String(Math.max(6, Math.min(94, (clientY - r.top) / r.height * 100))));
    pop.hidden = false;
    try { var inp = el('v378TextPopIn'); if (inp) { inp.value = ''; inp.focus(); } } catch (e0) { }
  }
  function closeTextPop() { var p = el('v378TextPop'); if (p) p.hidden = true; }
  function addTextFromPop() {
    var pop = el('v378TextPop'), inp = el('v378TextPopIn'); if (!pop) return false;
    var tx = String(inp ? inp.value || '' : '').replace(/\s+/g, ' ').trim();
    if (!tx) { closeTextPop(); return false; }
    var x = Number(pop.getAttribute('data-x')) || 50, y = Number(pop.getAttribute('data-y')) || 40;
    var b = { id: uid('x'), type: 'text', text: tx.slice(0, 120), x: x, y: y, rot: 0, scale: 1, size: 100, font: 'd', color: '' };
    edit.blocks.push(b);
    persistBlocks();
    renderBlocks();
    selectBlock(b.id);
    closeTextPop();
    hap();
    return true;
  }

  function onScrapClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      if (tg.closest('#v378BlkBar') || tg.closest('#v378TextPop') || tg.closest('.v378Blk')) return;
      if (tg.closest('.v283pola') || tg.closest('.v283ticket') || tg.closest('button')) return;
      if (tg.closest('#v378EditLayer')) return;
      if (edit.drag) return;
      var scrap = el('v283Scrap'); if (!scrap || !scrap.contains(tg)) return;
      /* 빈 곳(배경 · 본문 글씨 · 날짜) 탭 → 글씨 추가 팝업 */
      var y = (ev.clientY != null) ? ev.clientY : (ev.pageY - (window.scrollY || 0));
      var x = (ev.clientX != null) ? ev.clientX : ev.pageX;
      if (!x && !y) { var r = scrap.getBoundingClientRect(); x = r.left + r.width / 2; y = r.top + r.height / 2; }
      openTextPop(x, y);
    } catch (e) { }
  }

  function initBlocksForDay() {
    try {
      var modal = el('v265DiaryModal'), view = el('v265DiaryView');
      if (!modal || modal.hidden || !view || view.hidden) { edit.active = false; return false; }
      var idx = parseIdx();
      var titleEl = el('v265DiaryDayTitle');
      var title = titleEl ? String(titleEl.textContent || '') : '';
      var list = aiLoad();
      if (!edit.entryId || !findEntry(list, edit.entryId)) {
        edit.entryId = list.length ? String(list[0].id || '') : '';
      }
      var e = findEntry(list, edit.entryId);
      if (!e || !e.days || !e.days[idx]) {
        /* 현재 보고 있는 날과 맞는 저장 일기를 제목으로 찾아 본다 */
        var found = null, fi = 0;
        for (var i = 0; i < list.length && !found; i++) {
          var ds = list[i] && list[i].days ? list[i].days : [];
          for (var j = 0; j < ds.length; j++) if (ds[j] && String(ds[j].title || '') === title) { found = list[i]; fi = j; break; }
        }
        if (found) { e = found; idx = fi; edit.entryId = String(found.id || ''); }
      }
      if (!e || !e.days || !e.days[idx]) return false;
      edit.idx = idx;
      var day = e.days[idx];
      var key = String(e.id || '') + '|' + idx + '|' + String(day.date || '') + '|' + String(day.title || '') + '|' + String((day.diary || '').length);
      if (edit.dayKey === key) { if (!el('v378EditLayer') || !el('v378EditLayer').children.length) renderBlocks(); return true; }
      edit.dayKey = key;
      edit.sel = null; closeBlockBar();
      ensureEditLayer();
      if (Array.isArray(day.blocks)) {
        edit.blocks = JSON.parse(JSON.stringify(day.blocks));
      } else {
        edit.blocks = buildDefaultBlocks(day);
        try { day.blocks = edit.blocks.slice(); aiSave(list); } catch (eS) { }
      }
      /* 같은 날짜의 동영상이 아직 안 붙었으면 추가 */
      var dkeyNow = String(day.date || '');
      for (var pv = 0; pv < pendingVideos.length; pv++) {
        var pvo = pendingVideos[pv];
        if (!pvo || pvo.used) continue;
        if (!pvo.date || !dkeyNow || pvo.date === dkeyNow) {
          var nid = uid('v');
          if (pvo.src) runtimeVideoSrc[nid] = pvo.src;
          edit.blocks.push({ id: nid, type: 'video', poster: pvo.poster || '', src: pvo.src || '', x: 24, y: 58, rot: -2, scale: 1 });
          pvo.used = true;
          persistBlocks(true);
        }
      }
      /* 저장된 동영상 블록은 runtime src 복원 시도 */
      for (var b = 0; b < edit.blocks.length; b++) {
        var bl = edit.blocks[b];
        if (bl && bl.type === 'video' && bl.src) runtimeVideoSrc[bl.id] = bl.src;
      }
      renderBlocks();
      edit.active = true;
      return true;
    } catch (e) { return false; }
  }

  /* =====================================================================
     ⑤ 일기 → 무료 쇼츠(9:16) + 사진 저장
     ===================================================================== */
  var SH = {
    open: false, bgm: 'none', fx: 'none', playing: false, raf: 0, blob: null, blobUrl: '',
    recording: false, scenes: [], startAt: 0, duration: 0, recorder: null, audioCtx: null, imgCache: {}
  };
  var SHORT_W = 360, SHORT_H = 640;   /* 9:16 */

  function shortsData() {
    var cur = currentDayObj();
    var day = cur ? cur.day : null;
    if (!day) {
      /* 수기 일기는 #v283Scrap 이 없으므로 안내용 빈 데이터 */
      return { day: null, title: '', diary: '', photos: [], videos: [], ticket: null, texts: [] };
    }
    var photos = [], videos = [];
    var blocks = edit.blocks.length ? edit.blocks : (Array.isArray(day.blocks) ? day.blocks : []);
    for (var i = 0; i < blocks.length; i++) {
      var b = blocks[i] || {};
      if (b.type === 'photo' && b.src) photos.push(b.src);
      if (b.type === 'video') videos.push({ poster: b.poster || '', src: runtimeVideoSrc[b.id] || b.src || '' });
    }
    if (!photos.length && Array.isArray(day.imgs)) for (var j = 0; j < day.imgs.length; j++) if (day.imgs[j] && day.imgs[j].src) photos.push(day.imgs[j].src);
    var texts = [];
    for (var k = 0; k < blocks.length; k++) if (blocks[k] && blocks[k].type === 'text' && blocks[k].text) texts.push(blocks[k].text);
    var tk = null;
    for (var m = 0; m < blocks.length; m++) if (blocks[m] && blocks[m].type === 'ticket') { tk = blocks[m].tk || ticketInfo(); break; }
    if (!tk) tk = ticketInfo();
    return { day: day, title: String(day.title || ''), diary: String(day.diary || ''), photos: photos, videos: videos, ticket: tk, texts: texts };
  }
  function splitCaption(text, maxLen) {
    text = String(text || '').replace(/\s+/g, ' ').trim();
    if (!text) return [];
    var out = [], i = 0;
    while (i < text.length && out.length < 12) { out.push(text.slice(i, i + maxLen)); i += maxLen; }
    return out;
  }
  function buildScenes(d) {
    var sc = [];
    var caps = splitCaption(d.diary, 48);
    var n = Math.max(1, Math.min(4, Math.max(d.photos.length + d.videos.length, 1)));
    var per = Math.max(1, Math.ceil(caps.length / n));
    for (var i = 0; i < n; i++) {
      var src = d.photos && d.photos[i] ? d.photos[i] : (d.videos && d.videos[i] ? d.videos[i].poster : '');
      var vidSrc = (i < d.videos.length && d.videos[i]) ? d.videos[i].src : '';
      var cap = caps.slice(i * per, (i + 1) * per).join(' ');
      if (!cap && i === 0) cap = d.title || '';
      sc.push({ img: src || '', video: vidSrc || '', caption: cap, dur: 2.4 });
    }
    return sc;
  }
  function loadImg(src) {
    if (!src) return null;
    if (SH.imgCache[src] && SH.imgCache[src].complete) return SH.imgCache[src];
    try {
      var im = new Image();
      im.onload = function () { try { drawShortsFrame(SH.playing ? (Date.now() - SH.startAt) / 1000 : 0); } catch (e) { } };
      im.src = src; SH.imgCache[src] = im;
      return im.complete ? im : (im.naturalWidth ? im : null);
    } catch (e) { return null; }
  }
  function roundRect(ctx, x, y, w, h, r) {
    try {
      if (ctx.roundRect) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); return; }
    } catch (e) { }
    ctx.beginPath(); ctx.rect(x, y, w, h);
  }
  function wrapCanvas(ctx, text, x, y, maxW, lh, maxLines) {
    var lines = [], line = '';
    var s = String(text || '');
    for (var i = 0; i < s.length; i++) {
      var ch = s.charAt(i);
      if (ch === '\n') { lines.push(line); line = ''; if (lines.length >= (maxLines || 6)) break; continue; }
      var test = line + ch;
      if (ctx.measureText(test).width > maxW && line) { lines.push(line); line = ch; if (lines.length >= (maxLines || 6)) break; }
      else line = test;
    }
    if (line && lines.length < (maxLines || 6)) lines.push(line);
    for (var j = 0; j < lines.length; j++) { ctx.fillText(lines[j], x, y + j * lh); }
    return y + lines.length * lh;
  }
  function drawTicketOnCanvas(ctx, tk, x, y, w) {
    if (!tk) return;
    var h = Math.round(w * 0.36);
    ctx.save();
    ctx.translate(x + w / 2, y + h / 2); ctx.rotate(6 * Math.PI / 180); ctx.translate(-(x + w / 2), -(y + h / 2));
    var g = ctx.createLinearGradient(x, y, x + w, y + h);
    g.addColorStop(0, '#f7e6c4'); g.addColorStop(1, '#e9c98d');
    ctx.fillStyle = g; roundRect(ctx, x, y, w, h, 8); ctx.fill();
    /* 마스킹테이프 */
    ctx.fillStyle = 'rgba(255,248,214,.72)';
    ctx.save(); ctx.translate(x + w * 0.55, y - 3); ctx.rotate(-7 * Math.PI / 180); ctx.fillRect(-w * 0.16, -5, w * 0.32, 10); ctx.restore();
    ctx.fillStyle = '#2f1d06';
    ctx.font = '900 ' + Math.round(w * 0.062) + 'px system-ui, sans-serif';
    ctx.fillText('BOARDING PASS', x + 8, y + h * 0.32);
    ctx.font = '900 ' + Math.round(w * 0.09) + 'px system-ui, sans-serif';
    ctx.fillText(ticketRouteText(tk) || 'BKK · 2027', x + 8, y + h * 0.62);
    ctx.font = '800 ' + Math.round(w * 0.058) + 'px system-ui, sans-serif';
    ctx.fillText([tk.flight, tk.date].filter(Boolean).join(' · '), x + 8, y + h * 0.86);
    ctx.restore();
  }
  function drawShortsFrame(sec) {
    var cv = el('v378ShortsCanvas'); if (!cv) return;
    var ctx = cv.getContext('2d'); if (!ctx) return;
    var d = shortsData();
    var scenes = SH.scenes.length ? SH.scenes : buildScenes(d);
    var total = 0; for (var i = 0; i < scenes.length; i++) total += scenes[i].dur;
    var tsec = Math.max(0, sec || 0) % Math.max(0.01, total);
    var acc = 0, si = 0, lt = 0;
    for (var j = 0; j < scenes.length; j++) { if (tsec < acc + scenes[j].dur) { si = j; lt = tsec - acc; break; } acc += scenes[j].dur; }
    var scn = scenes[si] || {};
    var p = Math.min(1, Math.max(0, lt / (scn.dur || 2.4)));
    var W = cv.width, H = cv.height;
    /* 배경 */
    var bg = ctx.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, '#101c2f'); bg.addColorStop(1, '#0b1525');
    ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
    try { ctx.filter = SH.fx === 'warm' ? 'sepia(.25) saturate(1.15)' : (SH.fx === 'cinema' ? 'contrast(1.12) saturate(.9)' : 'none'); } catch (eF) { }
    /* 사진 켄번즈 줌/팬 */
    var im = scn.img ? loadImg(scn.img) : null;
    if (im) {
      var zoom = 1.06 + 0.10 * p;
      var panX = (si % 2 ? -1 : 1) * 8 * p;
      var iw = im.naturalWidth || im.width || 1, ih = im.naturalHeight || im.height || 1;
      var base = Math.min(W * 0.86 / iw, H * 0.52 / ih);
      var dw = iw * base * zoom, dh = ih * base * zoom;
      var dx = W / 2 - dw / 2 + panX, dy = H * 0.40 - dh / 2 - 6 * p;
      try { ctx.drawImage(im, dx, dy, dw, dh); } catch (eI) { }
    } else {
      ctx.fillStyle = 'rgba(255,255,255,.08)'; roundRect(ctx, W * 0.08, H * 0.18, W * 0.84, H * 0.42, 18); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,.55)'; ctx.font = '900 ' + Math.round(W * 0.07) + 'px system-ui, sans-serif'; ctx.textAlign = 'center';
      ctx.fillText(String(d.title || 'TRAVEL'), W / 2, H * 0.40); ctx.textAlign = 'left';
    }
    try { ctx.filter = 'none'; } catch (eF2) { }
    /* 상단 날짜·제목 */
    ctx.fillStyle = '#f4ecd8'; ctx.font = '800 ' + Math.round(W * 0.045) + 'px system-ui, sans-serif';
    ctx.fillText(String((d.day && d.day.date) || ''), 22, 34);
    ctx.font = '900 ' + Math.round(W * 0.078) + 'px system-ui, sans-serif';
    wrapCanvas(ctx, String(d.title || ''), 22, 68, W - 44, Math.round(W * 0.095), 2);
    /* 항공권 마스킹테이프 스티커 */
    if (d.ticket) drawTicketOnCanvas(ctx, d.ticket, W * 0.50, H * 0.80, W * 0.44);
    /* 자막(글) — 기본값 이모지 없음 */
    if (scn.caption) {
      ctx.fillStyle = 'rgba(8,10,18,.52)'; roundRect(ctx, 18, H * 0.63, W - 36, H * 0.15, 12); ctx.fill();
      ctx.fillStyle = '#ffffff'; ctx.font = '800 ' + Math.round(W * 0.052) + 'px system-ui, sans-serif';
      wrapCanvas(ctx, scn.caption, 30, H * 0.67, W - 60, Math.round(W * 0.07), 3);
    }
    /* 추가 글씨 블록 */
    if (d.texts && d.texts.length) {
      ctx.fillStyle = '#fde68a'; ctx.font = '800 ' + Math.round(W * 0.046) + 'px system-ui, sans-serif';
      wrapCanvas(ctx, d.texts[0], 22, H * 0.90, W - 44, Math.round(W * 0.062), 2);
    }
    /* 전환 페이드 */
    if (SH.fx === 'fade' || SH.fx === 'cinema') {
      var fade = Math.min(1, lt / 0.25) * Math.min(1, (scn.dur - lt) / 0.25);
      if (fade < 1) { ctx.fillStyle = 'rgba(0,0,0,' + (1 - fade).toFixed(2) + ')'; ctx.fillRect(0, 0, W, H); }
    }
    /* 진행 바 */
    ctx.fillStyle = 'rgba(255,255,255,.25)'; ctx.fillRect(0, H - 4, W, 4);
    ctx.fillStyle = '#FFD43B'; ctx.fillRect(0, H - 4, W * (tsec / Math.max(0.01, total)), 4);
  }
  function stopShortsPreview() {
    SH.playing = false;
    try { if (SH.raf) cancelAnimationFrame(SH.raf); } catch (e) { }
    SH.raf = 0;
  }
  function startShortsPreview(once) {
    var d = shortsData();
    SH.scenes = buildScenes(d);
    var total = 0; for (var i = 0; i < SH.scenes.length; i++) total += SH.scenes[i].dur;
    SH.duration = total;
    stopShortsPreview();
    SH.playing = true; SH.startAt = Date.now();
    var st = el('v378ShortsStatus'); if (st) st.textContent = t('stReady');
    var loop = function () {
      if (!SH.playing) return;
      var sec = (Date.now() - SH.startAt) / 1000;
      drawShortsFrame(sec);
      if (once && sec >= 0.05) { SH.playing = false; return; }
      if (sec >= total + 0.4) { SH.playing = false; return; }
      SH.raf = requestAnimationFrame(loop);
    };
    SH.raf = requestAnimationFrame(loop);
  }
  /* BGM — Web Audio 오프라인 합성 (파일 없음 · 0원) */
  function playBgm(kind, destNode, seconds) {
    try {
      if (!kind || kind === 'none') return null;
      var AC = window.AudioContext || window.webkitAudioContext; if (!AC) return null;
      if (!SH.audioCtx) SH.audioCtx = new AC();
      var ctx = SH.audioCtx;
      try { if (ctx.state === 'suspended') ctx.resume(); } catch (e0) { }
      var gain = ctx.createGain(); gain.gain.value = 0.10;
      var out = destNode || ctx.destination;
      gain.connect(out);
      var notes = kind === 'piano' ? [262, 330, 392, 330, 294, 349, 440, 349]
        : kind === 'trip' ? [392, 440, 523, 440, 392, 523, 587, 523]
          : [330, 392, 494, 392, 330, 494, 587, 494];
      var step = kind === 'trip' ? 0.28 : 0.42;
      var total = Math.max(1, seconds || 6), n = Math.ceil(total / step), t0 = ctx.currentTime + 0.02;
      for (var i = 0; i < n; i++) {
        var o = ctx.createOscillator(), g2 = ctx.createGain();
        o.type = kind === 'piano' ? 'sine' : (kind === 'acoustic' ? 'triangle' : 'square');
        o.frequency.value = notes[i % notes.length] * (i % 8 >= 4 ? 1.5 : 1);
        g2.gain.setValueAtTime(0.0001, t0 + i * step);
        g2.gain.exponentialRampToValueAtTime(0.9, t0 + i * step + 0.03);
        g2.gain.exponentialRampToValueAtTime(0.0001, t0 + i * step + step * 0.9);
        o.connect(g2); g2.connect(gain);
        o.start(t0 + i * step); o.stop(t0 + i * step + step);
      }
      return { stop: function () { try { gain.disconnect(); } catch (e1) { } } };
    } catch (e) { return null; }
  }
  function pickMime() {
    try {
      var list = ['video/webm;codecs=vp9', 'video/webm;codecs=vp8', 'video/webm', 'video/mp4'];
      for (var i = 0; i < list.length; i++) if (window.MediaRecorder && MediaRecorder.isTypeSupported && MediaRecorder.isTypeSupported(list[i])) return list[i];
    } catch (e) { }
    return '';
  }
  function generateShorts(opts) {
    return new Promise(function (resolve) {
      try {
        var cv = el('v378ShortsCanvas'); if (!cv) { resolve(null); return; }
        opts = opts || {};
        startShortsPreview(true);
        drawShortsFrame(0);
        var st = el('v378ShortsStatus');
        var hasMR = !!(window.MediaRecorder && cv.captureStream);
        if (!hasMR || typeof cv.captureStream !== 'function') {
          if (st) st.textContent = t('stNoRec');
          SH.blob = null;
          resolve(null); return;
        }
        var mime = pickMime();
        if (st) st.textContent = t('stRecording');
        var secs = Number(opts.durationSec) > 0 ? Number(opts.durationSec) : Math.min(9, Math.max(2, SH.duration || 4));
        var stream;
        try { stream = cv.captureStream(24); } catch (eS) { if (st) st.textContent = t('stNoRec'); resolve(null); return; }
        var bgmStop = null;
        try {
          if (SH.bgm && SH.bgm !== 'none' && (window.AudioContext || window.webkitAudioContext)) {
            if (!SH.audioCtx) SH.audioCtx = new (window.AudioContext || window.webkitAudioContext)();
            if (!SH.audioDest) SH.audioDest = SH.audioCtx.createMediaStreamDestination();
            bgmStop = playBgm(SH.bgm, SH.audioDest, secs);
            if (SH.audioDest && SH.audioDest.stream && SH.audioDest.stream.getAudioTracks) {
              var at = SH.audioDest.stream.getAudioTracks();
              for (var a = 0; a < at.length; a++) stream.addTrack(at[a]);
            }
          }
        } catch (eA) { }
        var rec;
        try { rec = mime ? new MediaRecorder(stream, { mimeType: mime }) : new MediaRecorder(stream); } catch (eR) { if (st) st.textContent = t('stNoRec'); resolve(null); return; }
        SH.recorder = rec; SH.recording = true; SH.chunks = [];
        rec.ondataavailable = function (ev) { try { if (ev && ev.data && ev.data.size) SH.chunks.push(ev.data); } catch (e0) { } };
        rec.onstop = function () {
          try { if (bgmStop) bgmStop.stop(); } catch (e1) { }
          SH.recording = false;
          try {
            SH.blob = SH.chunks.length ? new Blob(SH.chunks, { type: mime || 'video/webm' }) : null;
            if (SH.blobUrl) { try { URL.revokeObjectURL(SH.blobUrl); } catch (e2) { } }
            SH.blob = SH.blob;
            if (SH.blob) SH.blobUrl = URL.createObjectURL(SH.blob);
            var vd = el('v378ShortsVideo');
            if (vd && SH.blobUrl) { vd.src = SH.blobUrl; }
            if (st) st.textContent = SH.blob ? t('stRecorded') : t('stNoRec');
          } catch (e3) { if (st) st.textContent = t('stNoRec'); }
          stopShortsPreview();
          resolve(SH.blob);
        };
        try { rec.start(120); } catch (eStart) { if (st) st.textContent = t('stNoRec'); resolve(null); return; }
        SH.startAt = Date.now();
        var t0 = Date.now();
        (function frame() {
          var sec = (Date.now() - t0) / 1000;
          drawShortsFrame(sec);
          if (sec >= secs) { try { rec.stop(); } catch (eStop) { try { rec.onstop && rec.onstop(); } catch (e4) { } } return; }
          if (opts.sync && opts.frames) {
            /* 테스트용: 프레임 수만큼 즉시 */
            if (sec >= secs) return;
          }
          setTimeout(frame, 40);
        })();
      } catch (e) { resolve(null); }
    });
  }
  /* 사진 파일로 저장 — 현재 일기장을 PNG 로 합성 */
  function buildDiaryPhotoCanvas() {
    var d = shortsData();
    var cv = document.createElement('canvas');
    var W = 720, H = 1000;
    cv.width = W; cv.height = H;
    var ctx = cv.getContext('2d'); if (!ctx) return cv;
    var g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, '#101c2f'); g.addColorStop(1, '#0b1525');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    /* 날짜 · 제목 */
    ctx.fillStyle = '#f4ecd8'; ctx.font = '800 20px system-ui, sans-serif';
    ctx.fillText(String((d.day && d.day.date) || ''), 40, 62);
    ctx.font = '900 36px system-ui, sans-serif';
    var y = wrapCanvas(ctx, String(d.title || ''), 40, 112, W - 80, 44, 2);
    /* 본문 */
    ctx.font = '500 22px "Nanum Pen Script","Apple SD Gothic Neo",cursive,sans-serif';
    y += 20;
    y = wrapCanvas(ctx, String(d.diary || ''), 40, y, W - 80, 34, 12);
    /* 항공권 스티커 */
    if (d.ticket) drawTicketOnCanvas(ctx, d.ticket, W - 300, 34, 260);
    /* 사진 (최대 3장, 블록 회전/스케일 반영) */
    var blocks = [];
    if (edit.blocks && edit.blocks.length) blocks = edit.blocks;
    var photos = [];
    for (var i = 0; i < blocks.length; i++) {
      var b = blocks[i] || {};
      if (b.type === 'photo' && b.src) photos.push({ src: b.src, rot: Number(b.rot) || 0, scale: Number(b.scale) || 1 });
      if (b.type === 'video' && (b.poster || b.src)) photos.push({ src: b.poster || '', rot: Number(b.rot) || 0, scale: Number(b.scale) || 1 });
    }
    if (!photos.length && d.photos) for (var j = 0; j < d.photos.length; j++) photos.push({ src: d.photos[j], rot: (j % 2 ? 3 : -3), scale: 1 });
    var top = Math.max(y + 24, 560);
    var loaded = 0, total = Math.min(3, photos.length), imgs = [];
    function drawAll() {
      for (var k = 0; k < imgs.length; k++) {
        var im = imgs[k]; if (!im) continue;
        var ph = photos[k];
        var bw = 190 * Math.min(1.3, ph.scale || 1), bh = 230 * Math.min(1.3, ph.scale || 1);
        var bx = 40 + k * 200, by = top + (k % 2) * 16;
        ctx.save(); ctx.translate(bx + bw / 2, by + bh / 2); ctx.rotate((ph.rot || 0) * Math.PI / 180); ctx.translate(-(bx + bw / 2), -(by + bh / 2));
        ctx.fillStyle = '#fff'; ctx.fillRect(bx, by, bw, bh);
        try {
          var iw = im.naturalWidth || im.width, ih = im.naturalHeight || im.height;
          var sc = Math.min((bw - 16) / iw, (bh - 30) / ih);
          ctx.drawImage(im, bx + (bw - iw * sc) / 2, by + 8 + (bh - 30 - ih * sc) / 2, iw * sc, ih * sc);
        } catch (e0) { }
        ctx.restore();
      }
      /* 추가 글씨 블록 */
      ctx.fillStyle = '#fde68a'; ctx.font = '800 22px system-ui, sans-serif';
      var ty = top + 270;
      for (var m = 0; m < d.texts.length && m < 3; m++) ty = wrapCanvas(ctx, d.texts[m], 40, ty, W - 80, 30, 2) + 8;
      /* 푸터 */
      ctx.fillStyle = 'rgba(244,236,216,.6)'; ctx.font = '900 16px system-ui, sans-serif';
      ctx.fillText('JUNE BEE · TRAVEL VOICE', 40, H - 36);
      finish(cv);
    }
    function finish(c) {
      try {
        var url = c.toDataURL('image/png');
        SH.photoUrl = url;
        var name = 'june-bee-diary-' + String((d.day && d.day.date) || 'today') + '.png';
        var saved = false;
        try {
          var b = window.AndroidBridge;
          if (b && typeof b.savePngToGallery === 'function') { var r = String(b.savePngToGallery(url, name) || ''); if (r.indexOf('ok') === 0) saved = true; }
        } catch (eA) { }
        try {
          var a = document.createElement('a'); a.href = url; a.download = name; a.style.position = 'fixed'; a.style.left = '-9999px';
          (document.body || document.documentElement).appendChild(a); a.click();
          setTimeout(function () { try { if (a.parentNode) a.parentNode.removeChild(a); } catch (e0) { } }, 600);
        } catch (eB) { }
        var st = el('v378ShortsStatus'); if (st) st.textContent = t('stPhotoSaved');
        toast(t('stPhotoSaved'));
        SH.photoSaved = true;
      } catch (eC) { var st2 = el('v378ShortsStatus'); if (st2) st2.textContent = t('stPhotoFail'); }
    }
    if (total) {
      for (var q = 0; q < total; q++) {
        (function (idx) {
          var im = new Image();
          im.onload = function () { imgs[idx] = im; loaded++; if (loaded >= total) drawAll(); };
          im.onerror = function () { imgs[idx] = null; loaded++; if (loaded >= total) drawAll(); };
          im.src = photos[idx].src;
        })(q);
      }
    } else drawAll();
    return cv;
  }
  function saveShortsPhoto() { buildDiaryPhotoCanvas(); return true; }
  function saveShortsVideo() {
    try {
      var st = el('v378ShortsStatus');
      if (!SH.blob) { if (st) st.textContent = t('stNeedGen'); toast(t('stNeedGen')); return false; }
      var name = 'june-bee-shorts-' + dayDateKey(Date.now()) + '.webm';
      var saved = false;
      try {
        var b = window.AndroidBridge;
        if (b && typeof b.saveVideoToGallery === 'function') { var r = String(b.saveVideoToGallery(SH.blobUrl, name) || ''); if (r.indexOf('ok') === 0) saved = true; }
      } catch (eA) { }
      try {
        var a = document.createElement('a'); a.href = SH.blobUrl; a.download = name; a.style.position = 'fixed'; a.style.left = '-9999px';
        (document.body || document.documentElement).appendChild(a); a.click();
        setTimeout(function () { try { if (a.parentNode) a.parentNode.removeChild(a); } catch (e0) { } }, 600);
      } catch (eB) { }
      if (st) st.textContent = t('stVideoSaved');
      toast(t('stVideoSaved'));
      SH.videoSaved = true;
      return true;
    } catch (e) { return false; }
  }

  function ensureShortsModal() {
    injectCss();
    var m = el('v378ShortsModal');
    if (m) return m;
    m = document.createElement('div'); m.id = 'v378ShortsModal'; m.hidden = true;
    m.innerHTML =
      '<div id="v378ShortsCard">' +
        '<div id="v378ShortsHead"><b>' + esc(t('shortsTitle')) + '</b><button type="button" id="v378ShortsClose">' + esc(t('close')) + '</button></div>' +
        '<div id="v378ShortsStage"><canvas id="v378ShortsCanvas" width="' + SHORT_W + '" height="' + SHORT_H + '"></canvas></div>' +
        '<div id="v378ShortsOpts">' +
          '<label>' + esc(t('bgm')) + '<select id="v378ShortsBgm">' +
            '<option value="none">' + esc(t('bgmNone')) + '</option><option value="piano">' + esc(t('bgmPiano')) + '</option><option value="trip">' + esc(t('bgmTrip')) + '</option><option value="acoustic">' + esc(t('bgmAcoustic')) + '</option></select></label>' +
          '<label>' + esc(t('fx')) + '<select id="v378ShortsFx">' +
            '<option value="none">' + esc(t('fxNone')) + '</option><option value="warm">' + esc(t('fxWarm')) + '</option><option value="cinema">' + esc(t('fxCinema')) + '</option></select></label>' +
        '</div>' +
        '<div class="v378ShortsBtns">' +
          '<button type="button" id="v378ShortsPreviewBtn">' + esc(t('preview')) + '</button>' +
          '<button type="button" class="pri" id="v378ShortsGenBtn">' + esc(t('gen')) + '</button>' +
          '<button type="button" id="v378ShortsPhotoBtn">' + esc(t('savePhoto')) + '</button>' +
          '<button type="button" id="v378ShortsVideoBtn">' + esc(t('saveVideo')) + '</button>' +
        '</div>' +
        '<video id="v378ShortsVideo" controls playsinline></video>' +
        '<p id="v378ShortsStatus"></p>' +
      '</div>';
    document.body.appendChild(m);
    return m;
  }
  function openShorts() {
    try {
      var m = ensureShortsModal(); if (!m) return false;
      SH.open = true; m.hidden = false;
      var d = shortsData(); SH.scenes = buildScenes(d);
      var total = 0; for (var i = 0; i < SH.scenes.length; i++) total += SH.scenes[i].dur;
      SH.duration = total;
      drawShortsFrame(0);
      var st = el('v378ShortsStatus'); if (st) st.textContent = t('stReady');
      return true;
    } catch (e) { return false; }
  }
  function closeShorts() {
    stopShortsPreview();
    var m = el('v378ShortsModal'); if (m) m.hidden = true;
    SH.open = false;
    return true;
  }

  /* =====================================================================
     이벤트 배선
     ===================================================================== */
  function onDocInput(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.id) return;
      if (tg.id === 'v375MyTitle' || tg.id === 'v375MyBody') {
        ensureDesignPanel();
        if (String((el('v375MyTitle') || {}).value || '').trim() || String((el('v375MyBody') || {}).value || '').trim()) showDesignPanel();
        applyPreview();
      } else if (tg.id === 'v378DpColor') {
        var c = String(tg.value || ''); if (/^#[0-9a-fA-F]{6}$/.test(c)) { directDesign.color = c; saveDesign(); paintDesignPanel(); }
      } else if (tg.id === 'v378BlkRot') {
        var br = findBlock(edit.sel); if (!br) return;
        br.rot = Math.max(-180, Math.min(180, Number(tg.value) || 0));
        var rv = el('v378BlkRotV'); if (rv) rv.textContent = br.rot + '°';
        refreshBlockEl(br); persistBlocks();
      } else if (tg.id === 'v378BlkScale') {
        var bs = findBlock(edit.sel); if (!bs) return;
        bs.scale = Math.max(0.5, Math.min(2.5, (Number(tg.value) || 100) / 100));
        var sv = el('v378BlkScaleV'); if (sv) sv.textContent = Math.round(bs.scale * 100) + '%';
        refreshBlockEl(bs); persistBlocks();
      }
    } catch (e) { }
  }
  function onDocClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var b;
      /* 디자인 패널 */
      if (tg.closest('#v378DpX')) { ev.preventDefault(); var dp = el('v378DesignPanel'); if (dp) { dp.hidden = true; } return; }
      b = tg.closest('[data-v378-dphead]');
      if (b) { ev.preventDefault(); var hk = b.getAttribute('data-v378-dphead'); dpOpenCat = (dpOpenCat === hk) ? '' : hk; paintDesignPanel(); return; }
      b = tg.closest('[data-v378-dpcat]');
      if (b) { ev.preventDefault(); dpCat = b.getAttribute('data-v378-dpcat') || 'color'; paintPaperGrid(); return; }
      b = tg.closest('[data-v378-paper]');
      if (b) { ev.preventDefault(); directDesign.paper = b.getAttribute('data-v378-paper') || ''; saveDesign(); paintDesignPanel(); hap(); return; }
      b = tg.closest('[data-v378-font]');
      if (b) { ev.preventDefault(); directDesign.font = b.getAttribute('data-v378-font') || 'd'; saveDesign(); paintDesignPanel(); hap(); return; }
      b = tg.closest('[data-v378-color]');
      if (b) { ev.preventDefault(); directDesign.color = b.getAttribute('data-v378-color') || '#1f2937'; saveDesign(); paintDesignPanel(); hap(); return; }
      /* 직접 쓰기 미디어 */
      if (tg.closest('#v378WriteMediaBtn')) { ev.preventDefault(); var wi = el('v378WriteMediaInput'); if (wi && wi.click) wi.click(); return; }
      b = tg.closest('[data-v378-wmedel]');
      if (b) {
        ev.preventDefault(); ev.stopPropagation();
        var wix = parseInt(b.getAttribute('data-v378-wmedel'), 10);
        if (isFinite(wix) && wix >= 0) { directMedia.splice(wix, 1); paintDirectMedia(); }
        return;
      }
      b = tg.closest('[data-v378-wmedia]');
      if (b) {
        ev.preventDefault();
        var mi = parseInt(b.getAttribute('data-v378-wmedia'), 10), mm = directMedia[mi];
        if (mm && mm.type === 'video' && mm.src) { playVideo(mm.src, mm.name); return; }
        return;
      }
      /* 직접 쓰기 저장 — design·media 저장을 위해 v375 기본 저장을 대신한다 */
      if (tg.closest('#v375MySave')) {
        ev.preventDefault(); ev.stopImmediatePropagation();
        submitDirectDiary(); return;
      }
      /* AI 일기 편집 블록 툴바 */
      b = tg.closest('[data-v265-diary]');
      if (b) { edit.entryId = String(b.getAttribute('data-v265-diary') || ''); edit.dayKey = ''; edit.savedPick = true; }
      if (tg.closest('#v265DiaryPickBtn')) { edit.entryId = ''; edit.dayKey = ''; edit.savedPick = false; }
      if (tg.closest('#v265DiarySave')) { setTimeout(function () { try { persistBlocks(true); } catch (ePS) { } }, 140); }
      b = tg.closest('[data-v378-barclose]');
      if (b) { ev.preventDefault(); closeBlockBar(); return; }
      b = tg.closest('[data-v378-bsz]');
      if (b) {
        ev.preventDefault(); var bb = findBlock(edit.sel); if (!bb) return;
        var dv = parseInt(b.getAttribute('data-v378-bsz'), 10) || 0;
        bb.size = Math.max(60, Math.min(260, (Number(bb.size) || 100) + dv));
        var szl = el('v378BarSz'); if (szl) szl.textContent = bb.size + '%';
        refreshBlockEl(bb); persistBlocks(); hap(); return;
      }
      b = tg.closest('[data-v378-bfont]');
      if (b) {
        ev.preventDefault(); var bb2 = findBlock(edit.sel); if (!bb2) return;
        bb2.font = b.getAttribute('data-v378-bfont') || 'd';
        qsa('[data-v378-bfont]', el('v378BlkBar')).forEach(function (x) { x.classList.toggle('on', x === b); });
        refreshBlockEl(bb2); persistBlocks(); hap(); return;
      }
      b = tg.closest('[data-v378-bcolor]');
      if (b) {
        ev.preventDefault(); var bb3 = findBlock(edit.sel); if (!bb3) return;
        bb3.color = b.getAttribute('data-v378-bcolor') || '#1f2937';
        qsa('[data-v378-bcolor]', el('v378BlkBar')).forEach(function (x) { x.classList.toggle('on', x === b); });
        refreshBlockEl(bb3); persistBlocks(); hap(); return;
      }
      if (tg.closest('[data-v378-bcolor-pick]')) {
        ev.preventDefault(); var bb4 = findBlock(edit.sel); if (!bb4) return;
        var inp = document.createElement('input'); inp.type = 'color'; inp.value = bb4.color || '#1f2937';
        inp.addEventListener('change', function () { bb4.color = String(inp.value || '#1f2937'); refreshBlockEl(bb4); persistBlocks(); });
        try { inp.click(); } catch (eC) { }
        return;
      }
      if (tg.closest('[data-v378-bemoji]')) { ev.preventDefault(); var er = el('v378EmojiRow'); if (er) er.hidden = !er.hidden; return; }
      b = tg.closest('[data-v378-bemoji-v]');
      if (b) {
        ev.preventDefault(); var bb5 = findBlock(edit.sel); if (!bb5 || bb5.type !== 'text') return;
        bb5.text = String(bb5.text || '') + b.getAttribute('data-v378-bemoji-v');
        refreshBlockEl(bb5); persistBlocks(); hap(); return;
      }
      b = tg.closest('[data-v378-bdel]');
      if (b) {
        ev.preventDefault();
        var delId = edit.sel; if (!delId) return;
        edit.blocks = edit.blocks.filter(function (x) { return x && String(x.id) !== String(delId); });
        persistBlocks(); closeBlockBar(); renderBlocks(); hap(); return;
      }
      /* 글씨 추가 팝업 */
      if (tg.closest('#v378TextPopAdd')) { ev.preventDefault(); addTextFromPop(); return; }
      if (tg.closest('#v378TextPopCancel')) { ev.preventDefault(); closeTextPop(); return; }
      /* 영상 재생 오버레이 닫기 */
      if (tg.closest('#v378VideoPlayX') || tg.id === 'v378VideoPlay') { ev.preventDefault(); closeVideo(); return; }
      /* 내 일기 미디어 썸네일 탭 */
      b = tg.closest('[data-v378-mmedia]');
      if (b) {
        ev.preventDefault();
        var it = findManualMedia(b); if (!it || !it.media) return;
        var m2 = it.media[parseInt(b.getAttribute('data-v378-mmedia'), 10)];
        if (m2 && m2.type === 'video' && m2.src) playVideo(m2.src, m2.name);
        return;
      }
      /* 쇼츠 모달 */
      if (tg.closest('#v378ShortsBtn')) { ev.preventDefault(); openShorts(); return; }
      if (tg.closest('#v378ShortsClose')) { ev.preventDefault(); closeShorts(); return; }
      if (tg.closest('#v378ShortsPreviewBtn')) { ev.preventDefault(); startShortsPreview(false); return; }
      if (tg.closest('#v378ShortsGenBtn')) {
        ev.preventDefault();
        generateShorts({});
        return;
      }
      if (tg.closest('#v378ShortsPhotoBtn')) { ev.preventDefault(); saveShortsPhoto(); return; }
      if (tg.closest('#v378ShortsVideoBtn')) { ev.preventDefault(); saveShortsVideo(); return; }
    } catch (e) { }
  }
  function onDocChange(ev) {
    try {
      var tg = ev && ev.target; if (!tg) return;
      if (tg.id === 'v378WriteMediaInput') {
        addDirectFiles(tg.files);
        try { tg.value = ''; } catch (e0) { }
      } else if (tg.id === 'v265DiaryInput' || tg.id === 'v312DiaryPhotoInput') {
        var files = tg.files || [];
        for (var i = 0; i < files.length; i++) {
          var f = files[i];
          if (!f || String(f.type || '').indexOf('video/') !== 0) continue;
          (function (vf) {
            videoPosterFromFile(vf, function (poster) {
              readSmallDataUrl(vf, 700000, function (du) {
                pendingVideos.push({ poster: poster, src: du, date: dayDateKey(Number(vf.lastModified) || Date.now()), name: String(vf.name || 'video'), used: false });
              });
            });
          })(f);
        }
      } else if (tg.id === 'v378ShortsBgm') {
        SH.bgm = String(tg.value || 'none');
      } else if (tg.id === 'v378ShortsFx') {
        SH.fx = String(tg.value || 'none');
        if (SH.open) drawShortsFrame(0);
      } else if (tg.id === 'v378BlkRot' || tg.id === 'v378BlkScale') {
        persistBlocks();
      }
    } catch (e) { }
  }
  function onDocPointerMove(ev) { if (edit.drag) onBlockPointerMove(ev); }
  function onDocPointerUp(ev) { if (edit.drag) onBlockPointerUp(ev); }
  function onDocTouchStart(ev) { onLayerTouchStart(ev); }
  function onDocTouchMove(ev) { onLayerTouchMove(ev); }
  function onDocTouchEnd() { onLayerTouchEnd(); }

  function hookScrap() {
    try {
      var scrap = el('v283Scrap');
      if (scrap && !scrap.__v378hooked) {
        scrap.__v378hooked = true;
        scrap.addEventListener('click', onScrapClick, false);
        scrap.addEventListener('pointerdown', onBlockPointerDown, true);
        scrap.addEventListener('input', function (e) { if (e && e.target && e.target.id === 'v378TextPopIn') { } }, true);
      }
      var layer = el('v378EditLayer');
      if (layer && !layer.__v378hooked) {
        layer.__v378hooked = true;
        layer.addEventListener('pointerdown', onBlockPointerDown, true);
      }
      /* AI 일기 동작 줄에 「쇼츠 만들기」 버튼 */
      var acts = el('v265DiaryView') ? el('v265DiaryView').querySelector('.v265dActs') : null;
      if (acts && !el('v378ShortsBtn')) {
        var sb = document.createElement('button'); sb.type = 'button'; sb.id = 'v378ShortsBtn';
        sb.textContent = t('shorts');
        acts.insertBefore(sb, acts.firstChild);
      }
      /* accept 보강 — 사진·동영상 모두 허용 */
      var di = el('v265DiaryInput'); if (di && di.getAttribute('accept') !== 'image/*,video/*') di.setAttribute('accept', 'image/*,video/*');
      var dpi = el('v312DiaryPhotoInput'); if (dpi && dpi.getAttribute('accept') !== 'image/*,video/*') dpi.setAttribute('accept', 'image/*,video/*');
    } catch (e) { }
  }

  function attachMyListMo() {
    try {
      var ml = el('v375MyList');
      if (ml && !ml.__v378mo && typeof MutationObserver !== 'undefined') {
        ml.__v378mo = true;
        var mo = new MutationObserver(function () { setTimeout(function () { decorateMyList(); }, 30); });
        mo.observe(ml, { childList: true });
        return true;
      }
    } catch (e) { }
    return false;
  }
  var lastMisc = 0, modalWasOpen = false;
  function tick() {
    try {
      try { attachMyListMo(); } catch (eMo) { }
      var now = Date.now();
      /* 내 일기 목록 장식 */
      if (now - lastMisc > 500) {
        lastMisc = now;
        decorateMyList();
        correctMyList();
      }
      var modal = el('v265DiaryModal');
      var isOpen = !!(modal && !modal.hidden);
      if (isOpen && !modalWasOpen) {
        /* 새로 열었을 때 — 저장 일기를 골라 연 게 아니면 새 일기 기준 */
        if (!edit.savedPick) { edit.entryId = ''; edit.dayKey = ''; }
        edit.savedPick = false;
        modalWasOpen = true;
      } else if (!isOpen && modalWasOpen) { modalWasOpen = false; edit.dayKey = ''; closeTextPop(); closeBlockBar(); }
      if (isOpen) {
        var view = el('v265DiaryView');
        if (view && !view.hidden) {
          hookScrap();
          initBlocksForDay();
          hookScrap();
        } else {
          hookScrap();
        }
      }
      var sp = el('v276SharePanel');
      if (sp && !sp.hidden) ensureDesignPanel();
    } catch (e) { }
  }

  /* 내 일기 카드가 다시 그려질 때 v375 카드가 설계·미디어를 지우지 않도록 보강 */
  function correctMyList() {
    /* v375 paintDateList 는 카드를 통째로 다시 그린다 → decorateMyList 가 이어서 다시 칠한다 */
    try { decorateMyList(); } catch (e) { }
  }

  function init() {
    try { injectCss(); } catch (e0) { }
    try { loadDesign(); } catch (e1) { }
    try {
      document.addEventListener('input', onDocInput, true);
      document.addEventListener('click', onDocClick, true);
      document.addEventListener('change', onDocChange, true);
      document.addEventListener('pointermove', onDocPointerMove, true);
      document.addEventListener('pointerup', onDocPointerUp, true);
      document.addEventListener('pointercancel', onDocPointerUp, true);
      document.addEventListener('touchstart', onDocTouchStart, { passive: false, capture: true });
      document.addEventListener('touchmove', onDocTouchMove, { passive: false, capture: true });
      document.addEventListener('touchend', onDocTouchEnd, true);
      document.addEventListener('touchcancel', onDocTouchEnd, true);
    } catch (e2) { }
    try { hookScrap(); } catch (e3) { }
    try {
      var ml = el('v375MyList');
      if (ml && typeof MutationObserver !== 'undefined' && !ml.__v378mo) {
        ml.__v378mo = true;
        var mo = new MutationObserver(function () { setTimeout(function () { decorateMyList(); }, 30); });
        mo.observe(ml, { childList: true });
      }
    } catch (e4) { }
    try { setInterval(function () { try { if (typeof window.v338PollSkip === 'function' && window.v338PollSkip('v378Studio')) return; } catch (eP) { } tick(); }, 220); } catch (e5) { }
    try { setTimeout(tick, 500); setTimeout(tick, 1500); } catch (e6) { }
  }

  window.jb378DiaryStudio = {
    version: VERSION, T: T, t: t,
    design: function () { return directDesign; }, media: function () { return directMedia; },
    submitDirectDiary: submitDirectDiary,
    blocks: function () { return edit.blocks; }, editState: function () { return edit; },
    ticketInfo: ticketInfo, addTextFromPop: addTextFromPop, openBlockBar: openBlockBar, closeBlockBar: closeBlockBar,
    persistBlocks: persistBlocks, initBlocksForDay: initBlocksForDay,
    playVideo: playVideo, closeVideo: closeVideo,
    shorts: {
      open: openShorts, close: closeShorts, state: function () { return SH; }, data: shortsData, buildScenes: buildScenes,
      drawFrame: drawShortsFrame, startPreview: startShortsPreview, stopPreview: stopShortsPreview,
      generate: generateShorts, savePhoto: saveShortsPhoto, saveVideo: saveShortsVideo, buildPhotoCanvas: buildDiaryPhotoCanvas
    },
    tick: tick
  };
  try {
    if (typeof document !== 'undefined') {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
      else init();
    }
  } catch (eI) { }
})();
