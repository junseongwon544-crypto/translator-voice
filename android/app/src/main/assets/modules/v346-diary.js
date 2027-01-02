/* =====================================================================
   v346 📸 여행 일기 개선 — 쇼츠 함께 생성 질문 · [일기 공유]/[쇼츠 공유] ·
     등급별 저장 정책(무료=워터마크 공유만·갤러리 저장 잠금 / PRO·프리미엄=워터마크 제거+저장) ·
     BOARDING PASS·제목 줄바꿈·BeeChat 런처 숨김 · 조합형 랜덤 스타일 100가지+ · 🎲 다른 스타일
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
    var row = V346D_T[k] || {};
    var s = String(row[lang()] || row.en || row.ko || k);
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function q(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function toast(m){ try{ var h=window.__jb346h; if(h && typeof h.ts === 'function'){ h.ts(m); return; } }catch(eH){} try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(m); return; } }catch(e0){} try{ if(typeof window.toast === 'function'){ window.toast(m); return; } }catch(e1){} }
  function reduced(){ try{ if(typeof window.matchMedia === 'function') return !!window.matchMedia('(prefers-reduced-motion: reduce)').matches; }catch(e){} return false; }

  var V346D_T = {
    shortsAsk: {ko:'🎬 쇼츠도 함께 생성할까요?', en:'🎬 Create a short video too?', ja:'🎬 ショート動画も一緒に作りますか？', zh:'🎬 要不要也一起生成短视频？', th:'🎬 สร้างคลิปสั้นด้วยไหม?', vi:'🎬 Có tạo video ngắn cùng không?', es:'¿Crear también un video corto?', ru:'🎬 Тоже создать короткое видео?'},
    shortsAskSub: {ko:'고른 사진과 일기 문장으로 15초 쇼츠를 바로 만들어요', en:'We will make a 15-second short from your photos and diary lines', ja:'選んだ写真と日記の文章で15秒のショートをすぐに作ります', zh:'用选好的照片和日记句子立即生成15秒短视频', th:'สร้างคลิปสั้น 15 วินาทีจากรูปและประโยคไดอารี่ที่เลือกทันที', vi:'Tạo ngay video ngắn 15 giây từ ảnh và câu nhật ký đã chọn', es:'Creamos al instante un video corto de 15 s con tus fotos y frases del diario', ru:'Сделаем 15-секундный короткометражный фильм из ваших фотографий и дневниковых строк.'},
    shortsYes: {ko:'🎬 네, 쇼츠도 만들기', en:'🎬 Yes, make a short too', ja:'🎬 はい、ショートも作る', zh:'🎬 好，也生成短视频', th:'🎬 ใช่ สร้างคลิปสั้นด้วย', vi:'🎬 Có, tạo video ngắn', es:'🎬 Sí, crear video corto', ru:'🎬 Да, сделай еще короткометражку'},
    shortsNo: {ko:'📔 일기만 만들기', en:'📔 Diary only', ja:'📔 日記だけ作る', zh:'📔 只写日记', th:'📔 ทำแค่ไดอารี่', vi:'📔 Chỉ làm nhật ký', es:'📔 Solo el diario', ru:'📔 Только дневник'},
    shortsReady: {ko:'🎬 15초 쇼츠 미리보기', en:'🎬 15-second short preview', ja:'🎬 15秒ショートのプレビュー', zh:'🎬 15秒短视频预览', th:'🎬 ตัวอย่างคลิปสั้น 15 วินาที', vi:'🎬 Xem trước video ngắn 15 giây', es:'🎬 Vista previa del video corto de 15 s', ru:'🎬 15-секундный короткий превью'},
    shortsPlay: {ko:'▶ 미리보기 재생', en:'▶ Play preview', ja:'▶ プレビュー再生', zh:'▶ 播放预览', th:'▶ เล่นตัวอย่าง', vi:'▶ Phát xem trước', es:'▶ Reproducir vista previa', ru:'▶ Предварительный просмотр воспроизведения'},
    shortsStop: {ko:'⏸ 멈추기', en:'⏸ Stop', ja:'⏸ 停止', zh:'⏸ 停止', th:'⏸ หยุด', vi:'⏸ Dừng', es:'⏸ Detener', ru:'⏸ Стоп'},
    shareDiary: {ko:'📤 일기 공유', en:'📤 Share diary', ja:'📤 日記を共有', zh:'📤 分享日记', th:'📤 แชร์ไดอารี่', vi:'📤 Chia sẻ nhật ký', es:'📤 Compartir diario', ru:'📤 Поделиться дневником'},
    shareShorts: {ko:'🎬 쇼츠 공유', en:'🎬 Share short', ja:'🎬 ショートを共有', zh:'🎬 分享短视频', th:'🎬 แชร์คลิปสั้น', vi:'🎬 Chia sẻ video ngắn', es:'🎬 Compartir video', ru:'🎬 Поделитесь коротко'},
    saveGallery: {ko:'📥 폰에 저장', en:'📥 Save to phone', ja:'📥 スマホに保存', zh:'📥 保存到手机', th:'📥 บันทึกลงเครื่อง', vi:'📥 Lưu vào điện thoại', es:'📥 Guardar en el teléfono', ru:'📥 Сохранить на телефон'},
    shuffle: {ko:'🎲 다른 스타일', en:'🎲 Another style', ja:'🎲 別のスタイル', zh:'🎲 换个风格', th:'🎲 เปลี่ยนสไตล์', vi:'🎲 Phong cách khác', es:'🎲 Otro estilo', ru:'🎲 Другой стиль'},
    styleToast: {ko:'🎨 {name} 스타일 · 조합 {total}가지 중', en:'🎨 {name} style · one of {total} combos', ja:'🎨 {name} スタイル · {total}通りの組み合わせ', zh:'🎨 {name} 风格 · {total}种组合之一', th:'🎨 สไตล์ {name} · 1 ใน {total} แบบ', vi:'🎨 Phong cách {name} · 1 trong {total} cách phối', es:'🎨 Estilo {name} · 1 de {total} combinaciones', ru:'🎨 {name} стиль · одна из {total} комбинаций'},
    styleNote: {ko:'🎲 셔플 {n}번 · 조합 {total}가지', en:'🎲 Shuffled {n} times · {total} combos', ja:'🎲 シャッフル {n}回 · 組み合わせ {total}通り', zh:'🎲 已随机 {n} 次 · {total} 种组合', th:'🎲 สุ่มแล้ว {n} ครั้ง · {total} แบบ', vi:'🎲 Đã đổi {n} lần · {total} cách', es:'🎲 Cambiado {n} veces · {total} combinaciones', ru:'🎲 Перетасовано {n} раз · {total} комбо'},
    freeSaveLocked: {ko:'📥 폰 갤러리 저장은 PRO/프리미엄 기능이에요', en:'📥 Saving to the phone gallery is a PRO/Premium feature', ja:'📥 スマホのギャラリー保存はPRO/プレミアム機能です', zh:'📥 保存到手机相册是 PRO/高级会员功能', th:'📥 การบันทึกลงแกลเลอรีมือถือเป็นฟีเจอร์ PRO/พรีเมียม', vi:'📥 Lưu vào thư viện điện thoại là tính năng PRO/Premium', es:'📥 Guardar en la galería del teléfono es una función PRO/Premium', ru:'📥 Сохранение в галерее телефона — функция PRO/Premium.'},
    savedGallery: {ko:'📥 폰 갤러리에 저장했어요', en:'📥 Saved to your phone gallery', ja:'📥 スマホのギャラリーに保存しました', zh:'📥 已保存到手机相册', th:'📥 บันทึกลงแกลเลอรีมือถือแล้ว', vi:'📥 Đã lưu vào thư viện điện thoại', es:'📥 Guardado en la galería del teléfono', ru:'📥 Сохранено в галерее вашего телефона.'},
    savedGalleryFail: {ko:'이미지를 만들지 못했어요', en:'Could not create the image', ja:'画像を作れませんでした', zh:'无法生成图片', th:'สร้างรูปภาพไม่สำเร็จ', vi:'Không tạo được hình ảnh', es:'No se pudo crear la imagen', ru:'Не удалось создать изображение'},
    shareDiaryDone: {ko:'🗣️ 자유게시판에 일기를 공유했어요', en:'🗣️ Diary shared to the free board', ja:'🗣️ 自由掲示板に日記を共有しました', zh:'🗣️ 已将日记分享到自由讨论区', th:'🗣️ แชร์ไดอารี่ไปที่กระดานพูดคุยเสรีแล้ว', vi:'🗣️ Đã chia sẻ nhật ký lên bảng tự do', es:'🗣️ Diario compartido en el tablón libre', ru:'🗣️ Дневник опубликован на бесплатной доске'},
    shareShortsDone: {ko:'🗣️ 자유게시판에 쇼츠를 공유했어요', en:'🗣️ Short shared to the free board', ja:'🗣️ 自由掲示板にショートを共有しました', zh:'🗣️ 已将短视频分享到自由讨论区', th:'🗣️ แชร์คลิปสั้นไปที่กระดานพูดคุยเสรีแล้ว', vi:'🗣️ Đã chia sẻ video ngắn lên bảng tự do', es:'🗣️ Video corto compartido en el tablón libre', ru:'🗣️ Короткометражка опубликована на бесплатной доске'},
    shareFail: {ko:'공유하지 못했어요 · 잠시 후 다시 시도해 주세요', en:'Could not share · please try again in a moment', ja:'共有できませんでした · しばらくして再度お試しください', zh:'分享失败 · 请稍后再试', th:'แชร์ไม่สำเร็จ · โปรดลองอีกครั้งภายหลัง', vi:'Không chia sẻ được · vui lòng thử lại sau', es:'No se pudo compartir · inténtalo de nuevo en un momento', ru:'Не удалось поделиться · повторите попытку через минуту'},
    shareCity: {ko:'여행지', en:'Travel', ja:'旅先', zh:'旅行地', th:'จุดหมาย', vi:'Điểm đến', es:'Destino', ru:'Путешествовать'},
    shareRoom: {ko:'여행 일기', en:'Travel diary', ja:'旅行日記', zh:'旅行日记', th:'ไดอารี่ท่องเที่ยว', vi:'Nhật ký du lịch', es:'Diario de viaje', ru:'Дневник путешествий'},
    shortsTag: {ko:'쇼츠', en:'short', ja:'ショート', zh:'短视频', th:'คลิปสั้น', vi:'video ngắn', es:'video', ru:'короткий'},
    watermark: {ko:'June bee', en:'June bee', ja:'June bee', zh:'June bee', th:'June bee', vi:'June bee', es:'June bee', ru:'June bee'},
    openWorldMap: {ko:'🗺️ 내 세계 여행 지도', en:'🗺️ My world travel map', ja:'🗺️ 私の世界旅行マップ', zh:'🗺️ 我的世界旅行地图', th:'🗺️ แผนที่ท่องเที่ยวโลกของฉัน', vi:'🗺️ Bản đồ du lịch thế giới của tôi', es:'🗺️ Mi mapa de viajes del mundo', ru:'🗺️ Моя карта путешествий по миру'},
    layoutNote: {ko:'줄노트', en:'Lined note', ja:'罫線ノート', zh:'横线本', th:'สมุดมีเส้น', vi:'Giấy kẻ dòng', es:'Cuaderno rayado', ru:'Примечание на подкладке'},
    layoutPostcard: {ko:'엽서', en:'Postcard', ja:'ポストカード', zh:'明信片', th:'โปสการ์ด', vi:'Bưu thiếp', es:'Postal', ru:'Открытка'},
    layoutFilm: {ko:'필름', en:'Film', ja:'フィルム', zh:'胶片', th:'ฟิล์ม', vi:'Phim', es:'Película', ru:'Фильм'},
    layoutMagazine: {ko:'매거진', en:'Magazine', ja:'雑誌', zh:'杂志', th:'นิตยสาร', vi:'Tạp chí', es:'Revista', ru:'Журнал'},
    layoutCollage: {ko:'콜라주', en:'Collage', ja:'コラージュ', zh:'拼贴', th:'คอลลาจ', vi:'Cắt dán', es:'Collage', ru:'Коллаж'},
    layoutStamp: {ko:'스탬프', en:'Stamp', ja:'スタンプ', zh:'邮票', th:'แสตมป์', vi:'Con tem', es:'Sello', ru:'Штамп'},
    lockedPro: {ko:'PRO/프리미엄 전용', en:'PRO/Premium only', ja:'PRO/プレミアム限定', zh:'仅限 PRO/高级会员', th:'เฉพาะ PRO/พรีเมียม', vi:'Chỉ PRO/Premium', es:'Solo PRO/Premium', ru:'Только PRO/Премиум'}
  };

  /* ---------- 조합형 스타일 100가지+ (CSS 초경량) ---------- */
  var LAYOUTS = ['note', 'postcard', 'film', 'magazine', 'collage', 'stamp'];            /* 6 */
  var BGS = ['cream', 'mint', 'sky', 'peach', 'lavender', 'sepia', 'night', 'mono'];        /* 8 */
  var FONTS = ['pen', 'gaegu', 'caveat', 'serif', 'sans'];                                  /* 5 */
  var DECORS = ['tape', 'stamp', 'washi', 'stars', 'dots'];                                 /* 5 */
  var TILTS = [0, 1, 2, 3, 4];                                                              /* 5 */
  var STYLE_COUNT = LAYOUTS.length * BGS.length * FONTS.length * DECORS.length * TILTS.length;   /* 6000 */
  var LAYOUT_KEYS = { note:'layoutNote', postcard:'layoutPostcard', film:'layoutFilm', magazine:'layoutMagazine', collage:'layoutCollage', stamp:'layoutStamp' };
  var curStyle = null, shuffleN = 0;

  function comboKey(c){ return c.join('|'); }
  function randomCombo(prev){
    for(var tries = 0; tries < 12; tries++){
      var c = [
        LAYOUTS[Math.floor(Math.random() * LAYOUTS.length)],
        BGS[Math.floor(Math.random() * BGS.length)],
        FONTS[Math.floor(Math.random() * FONTS.length)],
        DECORS[Math.floor(Math.random() * DECORS.length)],
        TILTS[Math.floor(Math.random() * TILTS.length)]
      ];
      if(!prev || comboKey(c) !== comboKey(prev)) return c;
    }
    return ['note', 'cream', 'pen', 'tape', 0];
  }
  function parseCombo(s){
    var p = String(s || '').split('|');
    if(p.length !== 5) return null;
    if(LAYOUTS.indexOf(p[0]) < 0 || BGS.indexOf(p[1]) < 0 || FONTS.indexOf(p[2]) < 0 || DECORS.indexOf(p[3]) < 0) return null;
    var ti = parseInt(p[4], 10); if(TILTS.indexOf(ti) < 0) return null;
    return [p[0], p[1], p[2], p[3], ti];
  }
  function applyCombo(c, announce){
    curStyle = c;
    var el = q('v283Scrap'); if(!el) return c;
    var all = [];
    for(var i = 0; i < LAYOUTS.length; i++) all.push('v346L-' + LAYOUTS[i]);
    for(var j = 0; j < BGS.length; j++) all.push('v346B-' + BGS[j]);
    for(var k = 0; k < FONTS.length; k++) all.push('v346F-' + FONTS[k]);
    for(var m = 0; m < DECORS.length; m++) all.push('v346D-' + DECORS[m]);
    for(var n = 0; n < TILTS.length; n++) all.push('v346T-' + TILTS[n]);
    try{ for(var x = 0; x < all.length; x++) el.classList.remove(all[x]); }catch(e0){}
    try{
      el.classList.add('v346st');
      el.classList.add('v346L-' + c[0], 'v346B-' + c[1], 'v346F-' + c[2], 'v346D-' + c[3], 'v346T-' + c[4]);
    }catch(e1){}
    try{ el.setAttribute('data-v346-style', comboKey(c)); }catch(e2){}
    var lab = q('v346StyleNote');
    if(lab) lab.textContent = t('styleNote', { n:shuffleN, total:STYLE_COUNT });
    if(announce){
      var nm = LAYOUT_KEYS[c[0]] ? t(LAYOUT_KEYS[c[0]]) : c[0];
      toast(t('styleToast', { name:nm, total:STYLE_COUNT }));
    }
    return c;
  }
  function shuffleStyle(){
    var prev = curStyle;
    shuffleN++;
    if(prev && String(prev[0]) === 'note' && String(prev[4]) === '0') shuffleN = shuffleN || 1;
    var c = randomCombo(prev);
    applyCombo(c, true);
    return comboKey(c);
  }

  /* ---------- CSS ---------- */
  function injectCss(){
    try{
      if(q('v346DiaryCss')) return;
      var st = document.createElement('style'); st.id = 'v346DiaryCss';
      st.textContent =
        /* UI 버그 3건 — BOARDING PASS 가 날짜 글자를 가리지 않게 · 제목 keep-all · (런처는 JS 로 숨김) */
        '.v283scrapHead{display:block;padding-top:0;min-height:108px}' +
        '#v265DiaryDate{display:block;max-width:100%;padding-right:0;word-break:keep-all;line-height:1.3;min-height:20px}' +
        '.v283ticket{top:32px;right:-8px;max-width:158px}' +
        '@media (max-width:380px){#v265DiaryDate{max-width:100%}.v283ticket{max-width:136px;top:30px}}' +
        '#v265DiaryDayTitle,.v283scrap .v265dDayTitle{word-break:keep-all !important;overflow-wrap:break-word;letter-spacing:-.2px}' +
        '#v283Scrap.v346st{position:relative;overflow:hidden;transition:background-color .2s ease,color .2s ease}' +
        '.v283scrap.v346st{position:relative;overflow:hidden}' +
        /* layout 6 */
        '#v283Scrap.v346L-note{background-image:linear-gradient(90deg,transparent 0,transparent 27px,rgba(239,98,108,.32) 27px,rgba(239,98,108,.32) 28px,transparent 28px),repeating-linear-gradient(180deg,transparent 0,transparent 30px,var(--v346line,rgba(96,165,250,.22)) 30px,var(--v346line,rgba(96,165,250,.22)) 31px);border-radius:14px}' +
        '#v283Scrap.v346L-postcard{background-image:repeating-linear-gradient(45deg,transparent 0 12px,rgba(0,0,0,.03) 12px 13px);border-radius:8px;border-style:dashed}' +
        '#v283Scrap.v346L-film{background-image:linear-gradient(90deg,rgba(12,12,16,.86) 0 18px,rgba(0,0,0,0) 18px calc(100% - 18px),rgba(12,12,16,.86) calc(100% - 18px));border-radius:4px;border:2px solid rgba(20,20,26,.8);padding-left:44px;padding-right:40px}' +
        '#v283Scrap.v346L-film:after{content:\'\';position:absolute;left:5px;right:5px;top:0;bottom:0;pointer-events:none;background:repeating-linear-gradient(180deg,transparent 0 12px,rgba(255,255,255,.55) 12px 18px);opacity:.35;z-index:1}' +
        '#v283Scrap.v346L-magazine{background-image:linear-gradient(180deg,rgba(255,255,255,.55) 0 68px,transparent 68px);border-radius:3px;border-left:6px solid var(--v346line,#ea580c)}' +
        '#v283Scrap.v346L-collage{background-image:radial-gradient(circle at 20% 20%,rgba(255,255,255,.65) 0 2px,transparent 3px),radial-gradient(circle at 70% 60%,rgba(0,0,0,.07) 0 3px,transparent 4px);background-size:26px 26px,34px 34px;border-radius:10px}' +
        '#v283Scrap.v346L-stamp{background-image:repeating-linear-gradient(90deg,transparent 0 14px,rgba(0,0,0,.055) 14px 15px),repeating-linear-gradient(180deg,transparent 0 14px,rgba(0,0,0,.055) 14px 15px);border-style:dotted;border-width:3px;border-radius:4px}' +
        /* bg / colour 8 */
        '#v283Scrap.v346B-cream{background-color:#fffdf4;--v346ink:#33302b;--v346line:rgba(96,165,250,.24);--v346sub:#7c6f5f}' +
        '#v283Scrap.v346B-mint{background-color:#f1fbf4;--v346ink:#22382b;--v346line:rgba(16,185,129,.24);--v346sub:#3f6b52}' +
        '#v283Scrap.v346B-sky{background-color:#f0f8ff;--v346ink:#1d3348;--v346line:rgba(59,130,246,.24);--v346sub:#3b5f80}' +
        '#v283Scrap.v346B-peach{background-color:#fff5ec;--v346ink:#482a17;--v346line:rgba(251,146,60,.28);--v346sub:#8a5a38}' +
        '#v283Scrap.v346B-lavender{background-color:#f7f4ff;--v346ink:#2e2352;--v346line:rgba(139,92,246,.24);--v346sub:#5b4b8a}' +
        '#v283Scrap.v346B-sepia{background-color:#f4e8d2;--v346ink:#49381f;--v346line:rgba(120,90,50,.24);--v346sub:#7a6444}' +
        '#v283Scrap.v346B-night{background-color:#1a2233 !important;--v346ink:#eef2fb;--v346line:rgba(148,163,184,.28);--v346sub:#b6c2d6}' +
        '#v283Scrap.v346B-mono{background-color:#f4f4f5;--v346ink:#1f2328;--v346line:rgba(0,0,0,.14);--v346sub:#555c66}' +
        '#v283Scrap.v346st .v265dDayTitle,#v283Scrap.v346st .v265dBody,#v283Scrap.v346st .v265dDate,#v283Scrap.v346st .v265dStop{color:var(--v346ink,#33302b) !important}' +
        '#v283Scrap.v346st .v265dDate{color:var(--v346sub,#c2410c) !important}' +
        '#v283Scrap.v346st .v283polaCap{color:var(--v346sub,#6b5c4b)}' +
        /* fonts 5 */
        '#v283Scrap.v346F-pen{font-family:\'Nanum Pen Script\',\'Gaegu\',\'Caveat\',cursive}' +
        '#v283Scrap.v346F-gaegu{font-family:\'Gaegu\',\'Nanum Pen Script\',\'Caveat\',cursive}' +
        '#v283Scrap.v346F-caveat{font-family:\'Caveat\',\'Nanum Pen Script\',cursive}' +
        '#v283Scrap.v346F-serif{font-family:Georgia,\'Noto Serif KR\',\'Batang\',serif}' +
        '#v283Scrap.v346F-sans{font-family:system-ui,-apple-system,\'Noto Sans KR\',sans-serif}' +
        '#v283Scrap.v346F-sans .v265dDayTitle{font-weight:900}' +
        '#v283Scrap.v346F-serif .v265dDayTitle{font-weight:800}' +
        /* decor 5 */
        '#v283Scrap.v346D-tape::before{content:\'\';position:absolute;top:2px;left:50%;width:88px;height:20px;transform:translateX(-50%) rotate(-2deg);background:repeating-linear-gradient(45deg,rgba(255,196,120,.85) 0 8px,rgba(255,226,170,.85) 8px 16px);border-left:1px dashed rgba(120,80,20,.25);border-right:1px dashed rgba(120,80,20,.25);box-shadow:0 1px 2px rgba(0,0,0,.12);z-index:3;pointer-events:none}' +
        '#v283Scrap.v346D-stamp::after{content:\'✈️\';position:absolute;right:10px;bottom:8px;width:40px;height:40px;display:flex;align-items:center;justify-content:center;border:2px dashed rgba(220,38,38,.55);border-radius:50%;font-size:19px;opacity:.75;transform:rotate(-12deg);pointer-events:none;z-index:3}' +
        '#v283Scrap.v346D-washi{background-image:repeating-linear-gradient(90deg,transparent 0 16px,rgba(255,255,255,.22) 16px 17px)}' +
        '#v283Scrap.v346D-washi::before{content:\'\';position:absolute;top:-6px;right:18px;width:58px;height:22px;transform:rotate(6deg);background:repeating-linear-gradient(45deg,rgba(147,197,253,.85) 0 6px,rgba(219,234,254,.85) 6px 12px);box-shadow:0 1px 2px rgba(0,0,0,.12);z-index:3;pointer-events:none}' +
        '#v283Scrap.v346D-stars::after{content:\'✦ ✧ ✦\';position:absolute;left:12px;bottom:8px;font-size:14px;letter-spacing:4px;color:var(--v346sub,#c2410c);opacity:.6;pointer-events:none;z-index:3}' +
        '#v283Scrap.v346D-dots::before{content:\'\';position:absolute;top:8px;left:10px;width:34px;height:10px;background:radial-gradient(circle,rgba(0,0,0,.28) 1.2px,transparent 1.6px);background-size:8px 8px;opacity:.5;pointer-events:none;z-index:3}' +
        /* tilt 5 */
        '#v283Scrap.v346T0 .v283polaroids{transform:rotate(0deg)}' +
        '#v283Scrap.v346T1 .v283polaroids{transform:rotate(1deg)}' +
        '#v283Scrap.v346T2 .v283polaroids{transform:rotate(-1.4deg)}' +
        '#v283Scrap.v346T3 .v283polaroids{transform:rotate(2deg)}' +
        '#v283Scrap.v346T4 .v283polaroids{transform:rotate(-2.2deg)}' +
        '#v283Scrap.v346F-sans .v265dBody{line-height:1.75}' +
        /* watermark */
        '#v346DiaryWm{position:absolute;right:12px;bottom:6px;z-index:4;font:900 11px system-ui,-apple-system,sans-serif;letter-spacing:.5px;color:var(--v346sub,#6b7280);opacity:.62;pointer-events:none}' +
        '#v346DiaryWm[hidden]{display:none !important}' +
        /* 공유/스타일 버튼 줄 */
        '#v346DiaryShareRow{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px;margin:0 0 12px}' +
        '#v346DiaryShareRow button{min-height:44px;padding:6px 8px;border-radius:13px;border:1.5px solid var(--line);background:var(--bg);color:var(--ink);font-family:inherit;font-size:12.5px;font-weight:900;line-height:1.25;cursor:pointer;word-break:keep-all}' +
        '#v346DiaryShareRow button.v346pri{border:0;background:var(--accent);color:#fff}' +
        '#v346DiaryShareRow button.locked{opacity:.72}' +
        '#v346DiaryShareRow button:active{filter:brightness(.96)}' +
        '#v346StyleNote{grid-column:1 / -1;margin:0;font-size:11px;font-weight:800;color:var(--sub);text-align:center;line-height:1.35}' +
        /* 쇼츠 질문 */
        '#v346ShortsAsk{margin:0 0 10px;padding:12px;border:1.5px solid var(--accent);border-radius:15px;background:var(--soft);text-align:center}' +
        '#v346ShortsAsk[hidden]{display:none !important}' +
        '#v346ShortsAsk .v346askQ{margin:0 0 4px;font-size:15px;font-weight:900;color:var(--ink);line-height:1.3;word-break:keep-all}' +
        '#v346ShortsAsk .v346askSub{margin:0 0 9px;font-size:11.5px;font-weight:800;color:var(--sub);line-height:1.4;word-break:keep-all}' +
        '#v346ShortsAsk .v346askBtns{display:flex;gap:7px}' +
        '#v346ShortsAsk button{flex:1 1 0;min-height:44px;border-radius:12px;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;line-height:1.2}' +
        '#v346ShortsYes{border:0;background:var(--accent);color:#fff}' +
        '#v346ShortsNo{border:1.5px solid var(--line);background:var(--card);color:var(--ink)}' +
        /* 쇼츠 미리보기 */
        '#v346ShortsCard{margin:0 0 10px;border:1.5px solid var(--line);border-radius:16px;background:var(--card);padding:10px;display:flex;flex-direction:column;gap:8px}' +
        '#v346ShortsCard[hidden]{display:none !important}' +
        '#v346ShortsCard .v346shHead{display:flex;align-items:center;justify-content:space-between;gap:6px;font-size:12.5px;font-weight:900;color:var(--ink)}' +
        '#v346ShortsStage{position:relative;width:100%;max-width:200px;aspect-ratio:9/16;margin:0 auto;border-radius:14px;overflow:hidden;background:#111827;box-shadow:0 8px 20px rgba(0,0,0,.25)}' +
        '#v346ShortsStage img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .35s ease}' +
        '#v346ShortsStage img.on{opacity:1}' +
        '#v346ShortsCap{position:absolute;left:8px;right:8px;bottom:26px;z-index:2;padding:6px 8px;border-radius:9px;background:rgba(0,0,0,.5);color:#fff;font-size:11px;font-weight:800;line-height:1.35;text-align:center;word-break:keep-all}' +
        '#v346ShortsStage .v346shMark{position:absolute;right:8px;bottom:7px;z-index:2;font-size:9px;font-weight:900;color:#fff;opacity:.7;letter-spacing:.4px}' +
        '#v346ShortsStage .v346shNoimg{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;background:linear-gradient(160deg,#fb923c,#facc15);color:#3a2a05;font-size:26px;font-weight:900}' +
        '#v346ShortsPlay{align-self:center;min-height:38px;padding:6px 14px;border-radius:999px;border:1.5px solid var(--accent);background:var(--soft);color:var(--accent-ink);font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* ---------- 등급 ---------- */
  function tier(){ try{ if(typeof window.jbGetTier === 'function') return String(window.jbGetTier()); }catch(e){} return 'free'; }
  function isPro(){ var tr = tier(); return tr === 'pro' || tr === 'premium'; }

  /* ---------- 일기 데이터 (index IIFE 안 v265Diary 는 window.__jb346h.d() 로 읽는다) ---------- */
  function diaryState(){ try{ var h = window.__jb346h; if(h && typeof h.d === 'function') return h.d(); }catch(e){} return null; }
  function curDay(){
    try{
      var d = diaryState();
      if(d && d.days && d.days.length){ var i = Math.max(0, Math.min(d.days.length - 1, Number(d.idx) || 0)); return d.days[i] || null; }
    }catch(e){}
    return null;
  }

  /* ---------- UI 생성 ---------- */
  function ensureAsk(){
    var card = q('v265DiaryCard'); if(!card) return null;
    var box = q('v346ShortsAsk');
    if(!box){
      box = document.createElement('div'); box.id = 'v346ShortsAsk'; box.hidden = true;
      box.innerHTML = '<p class="v346askQ" id="v346ShortsAskQ"></p><p class="v346askSub" id="v346ShortsAskSub"></p>'
        + '<div class="v346askBtns"><button type="button" id="v346ShortsYes"></button><button type="button" id="v346ShortsNo"></button></div>';
      var anchor = q('v265DiaryStatus');
      if(anchor && anchor.parentNode === card && anchor.nextSibling) card.insertBefore(box, anchor.nextSibling);
      else if(anchor && anchor.parentNode === card) card.appendChild(box);
      else card.appendChild(box);
      var yb = q('v346ShortsYes'), nb = q('v346ShortsNo');
      if(yb) yb.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} answerShorts(true); });
      if(nb) nb.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} answerShorts(false); });
    }
    var qq = q('v346ShortsAskQ'); if(qq) qq.textContent = t('shortsAsk');
    var ss = q('v346ShortsAskSub'); if(ss) ss.textContent = t('shortsAskSub');
    var y2 = q('v346ShortsYes'); if(y2) y2.textContent = t('shortsYes');
    var n2 = q('v346ShortsNo'); if(n2) n2.textContent = t('shortsNo');
    return box;
  }
  var pendingFiles = null, askBypass = false, shortsWanted = false;
  function showAsk(files){
    pendingFiles = files || pendingFiles || [];
    var box = ensureAsk(); if(!box) return false;
    box.hidden = false;
    try{ if(box.scrollIntoView) box.scrollIntoView({ block:'nearest' }); }catch(e){}
    return true;
  }
  function hideAsk(){ var b = q('v346ShortsAsk'); if(b) b.hidden = true; }
  function answerShorts(yes){
    shortsWanted = !!yes;
    var files = pendingFiles; pendingFiles = null;
    hideAsk();
    if(files && files.length){
      askBypass = true;
      try{ var h = window.__jb346h; if(h && typeof h.ds === 'function') h.ds(files); }catch(e){}
      askBypass = false;
    }
    try{ var inp = q('v265DiaryInput'); if(inp) inp.value = ''; }catch(e2){}
    lastSig = '';
    scheduleRender();
    return shortsWanted;
  }

  function ensureShareRow(){
    var view = q('v265DiaryView'); if(!view) return null;
    var row = q('v346DiaryShareRow');
    if(!row){
      row = document.createElement('div'); row.id = 'v346DiaryShareRow';
      row.innerHTML =
        '<button type="button" id="v346ShareDiary"></button>' +
        '<button type="button" id="v346ShareShorts"></button>' +
        '<button type="button" id="v346SaveGallery"></button>' +
        '<button type="button" id="v346Shuffle"></button>' +
        '<button type="button" id="v346MapBtn"></button>' +
        '<p id="v346StyleNote"></p>';
      var acts = view.querySelector ? view.querySelector('.v265dActs') : null;
      if(acts && acts.parentNode === view) view.insertBefore(row, acts.nextSibling);
      else view.appendChild(row);
      q('v346ShareDiary').addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} shareDiary(); });
      q('v346ShareShorts').addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} shareShorts(); });
      q('v346SaveGallery').addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} saveToGallery(); });
      q('v346Shuffle').addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} shuffleStyle(); });
      q('v346MapBtn').addEventListener('click', function(ev){
        try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){}
        try{ if(window.jb346Map && typeof window.jb346Map.open === 'function') window.jb346Map.open(); }catch(e1){}
      });
    }
    var b1 = q('v346ShareDiary'); if(b1) b1.textContent = t('shareDiary');
    var b2 = q('v346ShareShorts'); if(b2) b2.textContent = t('shareShorts');
    var b3 = q('v346SaveGallery');
    if(b3){
      b3.textContent = t('saveGallery');
      var pro = isPro();
      try{ if(pro) b3.classList.remove('locked'); else b3.classList.add('locked'); }catch(e2){}
      try{ b3.setAttribute('data-v346-locked', pro ? '0' : '1'); b3.title = pro ? '' : t('lockedPro'); }catch(e3){}
    }
    var b4 = q('v346Shuffle'); if(b4) b4.textContent = t('shuffle');
    var b5 = q('v346MapBtn'); if(b5) b5.textContent = t('openWorldMap');
    var note = q('v346StyleNote'); if(note) note.textContent = t('styleNote', { n:shuffleN, total:STYLE_COUNT });
    return row;
  }
  function ensureWatermark(){
    var scrap = q('v283Scrap'); if(!scrap) return null;
    var wm = q('v346DiaryWm');
    if(!wm){
      wm = document.createElement('div'); wm.id = 'v346DiaryWm';
      wm.textContent = t('watermark');
      scrap.appendChild(wm);
    }
    wm.hidden = isPro();
    return wm;
  }

  /* ---------- 쇼츠 미리보기 ---------- */
  var playTimer = 0, playIdx = 0, playOn = false;
  function stopShorts(){
    if(playTimer){ try{ clearInterval(playTimer); }catch(e){} playTimer = 0; }
    playOn = false;
    var pb = q('v346ShortsPlay'); if(pb) pb.textContent = t('shortsPlay');
  }
  function buildShorts(day){
    var view = q('v265DiaryView'); if(!view) return null;
    var card = q('v346ShortsCard');
    if(!card){
      card = document.createElement('div'); card.id = 'v346ShortsCard';
      var scrap = q('v283Scrap');
      if(scrap && scrap.parentNode === view && scrap.nextSibling) view.insertBefore(card, scrap.nextSibling);
      else view.appendChild(card);
      card.addEventListener('click', function(ev){
        var n = ev && ev.target, d = 0;
        while(n && d < 5){ try{ if(n.id === 'v346ShortsPlay'){ togglePlay(); return; } }catch(e0){} n = n.parentNode; d++; }
      });
    }
    if(!day || !shortsWanted){ card.hidden = true; return card; }
    card.hidden = false;
    var imgs = (day.imgs || []).filter(function(x){ return x && x.src; }).slice(0, 6);
    var title = String(day.title || day.date || '');
    var diary = String(day.diary || '');
    var lines = [title].concat(diary.split(/[.\n!?。]+/).map(function(s){ return String(s || '').trim(); }).filter(function(s){ return s.length > 1; })).slice(0, 4);
    var h = '<div class="v346shHead"><span>' + esc(t('shortsReady')) + '</span><span>📅 ' + esc(String(day.date || '')) + '</span></div>';
    h += '<div id="v346ShortsStage">';
    if(imgs.length){
      for(var i = 0; i < imgs.length; i++) h += '<img data-v346-si="' + i + '" src="' + esc(imgs[i].src) + '" alt="">';
    } else {
      h += '<div class="v346shNoimg">' + esc((title || '✈️').slice(0, 12)) + '</div>';
    }
    h += '<div id="v346ShortsCap"></div><span class="v346shMark">June bee</span></div>';
    h += '<button type="button" id="v346ShortsPlay">' + esc(t('shortsPlay')) + '</button>';
    card.innerHTML = h;
    card.setAttribute('data-v346-shorts', '1');
    card.setAttribute('data-v346-caps', lines.length);
    /* 첫 화면 */
    playIdx = 0;
    paintShortsFrame(imgs, lines);
    return card;
  }
  function paintShortsFrame(imgs, lines){
    var stage = q('v346ShortsStage'); if(!stage) return;
    var pics = stage.querySelectorAll('img[data-v346-si]');
    for(var i = 0; i < pics.length; i++){ try{ if(i === (playIdx % Math.max(1, pics.length))) pics[i].classList.add('on'); else pics[i].classList.remove('on'); }catch(e0){} }
    var cap = q('v346ShortsCap');
    if(cap) cap.textContent = lines && lines.length ? String(lines[playIdx % lines.length] || '') : '';
  }
  function togglePlay(){
    var card = q('v346ShortsCard'); if(!card || card.hidden) return false;
    var pb = q('v346ShortsPlay');
    if(playOn){ stopShorts(); return false; }
    if(reduced()){ return false; }
    playOn = true;
    if(pb) pb.textContent = t('shortsStop');
    var day = curDay(); var imgs = (day && day.imgs ? day.imgs : []).filter(function(x){ return x && x.src; });
    var lines = [String((day && day.title) || '')].concat(String((day && day.diary) || '').split(/[.\n!?。]+/).map(function(s){ return String(s || '').trim(); }).filter(function(s){ return s.length > 1; })).slice(0, 4);
    playTimer = setInterval(function(){
      var c2 = q('v346ShortsCard'); if(!c2 || c2.hidden){ stopShorts(); return; }
      playIdx++;
      paintShortsFrame(imgs, lines);
    }, 1600);
    return true;
  }

  /* ---------- renderExtras ---------- */
  var lastDayRef = null, lastSig = '';
  function diarySig(){
    var day = curDay();
    var modal = q('v265DiaryModal'); if(!modal || modal.hidden) return 'closed';
    var view = q('v265DiaryView');
    var dateEl = q('v265DiaryDate'), titleEl = q('v265DiaryDayTitle'), bodyEl = q('v265DiaryBody');
    return [view && !view.hidden ? 1 : 0, lang(), tier(), shortsWanted ? 1 : 0, day ? 1 : 0,
      dateEl ? String(dateEl.textContent || '') : '', titleEl ? String(titleEl.textContent || '') : '',
      bodyEl ? String(bodyEl.textContent || '').length : 0, day && day.imgs ? day.imgs.length : 0].join('|');
  }
  function renderExtras(force){
    try{
      var view = q('v265DiaryView');
      if(!view || view.hidden){ lastSig = ''; return false; }
      var day = curDay(); if(!day) return false;
      var scrap = q('v283Scrap'); if(!scrap) return false;
      var newDay = (day !== lastDayRef);
      var sig = diarySig();
      if(!force && !newDay && sig === lastSig && q('v346DiaryShareRow')) return false;
      if(newDay){ curStyle = randomCombo(null); lastDayRef = day; }
      lastSig = sig;
      applyCombo(curStyle, false);
      ensureWatermark();
      ensureShareRow();
      buildShorts(day);
      try{ if(window.jb346Map && typeof window.jb346Map.addFromDiary === 'function') window.jb346Map.addFromDiary(day); }catch(eM){}
      return true;
    }catch(e){ return false; }
  }

  /* ---------- 공유 → 자유게시판 ---------- */
  function postToBoard(f, done){
    var j = window.jb276;
    if(!j) return false;
    var local = function(){
      try{
        var res = (typeof j.localAddPost === 'function') ? j.localAddPost('board', f) : null;
        if(res && res.ok){
          try{ if(typeof j.paintFeed === 'function') j.paintFeed('board'); }catch(e0){}
          if(done) done(res.item, 'local');
          return true;
        }
        toast(t('shareFail'));
      }catch(e1){ toast(t('shareFail')); }
      return false;
    };
    var serverOn = false;
    try{ serverOn = !!(j.state && String(j.state.server || '') === 'on'); }catch(e2){}
    if(serverOn && typeof fetch === 'function'){
      try{
        var uid = '', nick = '';
        try{ uid = j.ensureUid ? j.ensureUid() : ''; }catch(e3){}
        try{ nick = j.nickLoad ? j.nickLoad() : ''; }catch(e4){}
        fetch(String(j.URL || '') + '/posts', {
          method:'POST', headers:{ 'Content-Type':'application/json' },
          body: JSON.stringify({ uid:uid, nick:nick, kind:'board', city:f.city, room:f.room, title:f.title, body:f.body })
        }).then(function(r){ return r.json ? r.json() : null; }).then(function(json){
          if(json && json.item){
            try{
              if(j.state && j.state.items && Array.isArray(j.state.items.board)) j.state.items.board.unshift(json.item);
              if(typeof j.paintFeed === 'function') j.paintFeed('board');
            }catch(e5){}
            if(done) done(json.item, 'server');
          } else { local(); }
        }, function(){ local(); });
        return true;
      }catch(e6){ return local(); }
    }
    return local();
  }
  function boardPostOf(day, kind){
    var title = String(day.title || day.date || '').trim();
    var diary = String(day.diary || '').trim();
    var pro = isPro();
    var outTitle, outBody;
    if(kind === 'shorts'){
      outTitle = ('🎬 ' + (title || day.date || '') + ' ' + t('shortsTag')).slice(0, 80);
      outBody = (diary ? diary + '\n\n' : '') + '🎬 ' + String(day.date || '') + (pro ? '' : '\n\nJune bee');
    } else {
      outTitle = (title || String(day.date || t('shareRoom'))).slice(0, 80);
      outBody = ('📅 ' + String(day.date || '') + '\n' + diary).trim();
      if(!pro) outBody += '\n\nJune bee';
    }
    outBody = outBody.slice(0, 2000);
    var city = t('shareCity');
    try{ var r0 = (day.route && day.route[0]) || null; if(r0 && r0.name) city = String(r0.name).slice(0, 40); }catch(e0){}
    return { city:city, room:t('shareRoom'), title:outTitle, body:outBody };
  }
  function openBoardAfterShare(){
    try{ var h = window.__jb346h; if(h && typeof h.dc === 'function') h.dc(); }catch(e0){}
    setTimeout(function(){
      try{
        if(window.jb328 && typeof window.jb328.openCommPanel === 'function') window.jb328.openCommPanel('board');
        else if(window.jb276 && typeof window.jb276.openCommunity === 'function'){ window.jb276.openCommunity('left'); window.jb276.panelOpen('board'); }
      }catch(e1){}
    }, 60);
  }
  function shareDiary(){
    var day = curDay(); if(!day) return false;
    var f = boardPostOf(day, 'diary');
    if(!f.body){ toast(t('shareFail')); return false; }
    var ok = postToBoard(f, function(){ toast(t('shareDiaryDone')); openBoardAfterShare(); });
    if(!ok) toast(t('shareFail'));
    return ok;
  }
  function shareShorts(){
    var day = curDay(); if(!day) return false;
    var f = boardPostOf(day, 'shorts');
    if(!f.body){ toast(t('shareFail')); return false; }
    var ok = postToBoard(f, function(){ toast(t('shareShortsDone')); openBoardAfterShare(); });
    if(!ok) toast(t('shareFail'));
    return ok;
  }

  /* ---------- 등급별 저장 정책 — 폰 갤러리 저장 ---------- */
  var lastSave = { ok:false, bytes:0, watermark:false, at:0, tier:'' };
  function wrapText(ctx, text, x, y, maxW, lh){
    var lines = String(text || '').split('\n');
    var yy = y;
    for(var i = 0; i < lines.length; i++){
      var ln = lines[i];
      if(!ln){ yy += lh; continue; }
      var cur = '';
      for(var j = 0; j < ln.length; j++){
        var test = cur + ln.charAt(j);
        if(ctx.measureText(test).width > maxW && cur){ ctx.fillText(cur, x, yy); yy += lh; cur = ln.charAt(j); } else cur = test;
      }
      if(cur){ ctx.fillText(cur, x, yy); yy += lh; }
    }
    return yy;
  }
  function buildDiaryCanvas(day){
    try{
      var W = 720, pad = 44;
      var cv = document.createElement('canvas'); cv.width = W; cv.height = 960;
      var ctx = cv.getContext('2d'); if(!ctx) return null;
      var bgMap = { cream:'#fffdf4', mint:'#f1fbf4', sky:'#f0f8ff', peach:'#fff5ec', lavender:'#f7f4ff', sepia:'#f4e8d2', night:'#1a2233', mono:'#f4f4f5' };
      var inkMap = { night:'#eef2fb' };
      var bgKey = (curStyle && curStyle[1]) || 'cream', inkKey = bgKey;
      ctx.fillStyle = bgMap[bgKey] || '#fffdf4'; ctx.fillRect(0, 0, W, cv.height);
      ctx.fillStyle = inkMap[inkKey] || '#33302b';
      ctx.font = '700 15px system-ui, sans-serif';
      ctx.fillText(String(day.date || ''), pad, 58);
      ctx.font = '800 34px system-ui, sans-serif';
      wrapText(ctx, String(day.title || day.date || ''), pad, 108, W - pad * 2, 44);
      ctx.font = '500 21px system-ui, sans-serif';
      wrapText(ctx, String(day.diary || ''), pad, 210, W - pad * 2, 34);
      var wm = !isPro();
      if(wm){ ctx.font = '800 14px system-ui, sans-serif'; ctx.globalAlpha = 0.6; ctx.fillText('June bee', W - pad - 72, cv.height - 26); ctx.globalAlpha = 1; }
      lastSave.watermark = wm;
      return cv;
    }catch(e){ return null; }
  }
  function saveToGallery(){
    if(!isPro()){
      toast(t('freeSaveLocked'));
      lastSave = { ok:false, bytes:0, watermark:true, at:(new Date()).getTime(), tier:tier() };
      return false;
    }
    var day = curDay(); if(!day){ toast(t('savedGalleryFail')); return false; }
    var cv = buildDiaryCanvas(day);
    if(!cv || !cv.toBlob){ toast(t('savedGalleryFail')); return false; }
    cv.toBlob(function(blob){
      if(!blob){ toast(t('savedGalleryFail')); return; }
      try{
        var url = URL.createObjectURL(blob);
        var a = document.createElement('a');
        a.href = url; a.download = 'june-bee-diary-' + String(day.date || 'today') + '.png';
        a.style.position = 'fixed'; a.style.left = '-9999px';
        (document.body || document.documentElement).appendChild(a);
        try{ a.click(); }catch(eC){}
        setTimeout(function(){ try{ a.parentNode.removeChild(a); }catch(e0){} try{ URL.revokeObjectURL(url); }catch(e1){} }, 600);
        lastSave = { ok:true, bytes:blob.size, watermark:false, at:(new Date()).getTime(), tier:tier() };
        toast(t('savedGallery'));
      }catch(e2){ lastSave = { ok:false, bytes:0, watermark:false, at:(new Date()).getTime(), tier:tier() }; toast(t('savedGalleryFail')); }
    }, 'image/png');
    return true;
  }

  /* ---------- DOM 후킹 (index IIFE 안 함수는 MutationObserver · 캡처 change 로 따라간다) ---------- */
  var modalWasHidden = true, renderPend = 0;
  function scheduleRender(){
    if(renderPend) return;
    renderPend = setTimeout(function(){ renderPend = 0; try{ renderExtras(false); }catch(e){} }, 0);
  }
  function hookDom(){
    try{
      /* 사진 여러 장 선택 순간 — 🎬 쇼츠도 함께 생성할까요? */
      window.addEventListener('change', function(ev){
        var tgt = ev && ev.target;
        if(!tgt || tgt.id !== 'v265DiaryInput') return;
        if(askBypass) return;
        var arr = [];
        try{ var fs = tgt.files; for(var i = 0; i < (fs || []).length; i++){ if(fs[i]) arr.push(fs[i]); } }catch(e0){}
        if(arr.length >= 2){
          try{ ev.preventDefault(); }catch(e1){}
          try{ ev.stopPropagation(); }catch(e2){}
          try{ ev.stopImmediatePropagation(); }catch(e3){}
          pendingFiles = arr; shortsWanted = false;
          showAsk(arr);
        }
      }, true);
      var modal = q('v265DiaryModal');
      if(modal && modal.hidden === false) modalWasHidden = false;
      if(typeof MutationObserver === 'function' && !window.__jb346hDiaryObs){
        window.__jb346hDiaryObs = true;
        var obs = new MutationObserver(function(){
          var m = q('v265DiaryModal'); if(!m) return;
          if(m.hidden !== modalWasHidden){
            modalWasHidden = m.hidden;
            if(m.hidden){ stopShorts(); }
            else { renderExtras(true); }
            try{ if(window.jb346 && typeof window.jb346.syncLauncher === 'function') window.jb346.syncLauncher(); }catch(eS){}
            return;
          }
          if(!m.hidden) scheduleRender();
        });
        obs.observe(modal, { attributes:true, attributeFilter:['hidden'], subtree:true, childList:true, characterData:true });
      }
    }catch(e){}
  }

  function init(){
    try{ injectCss(); }catch(e0){}
    try{ hookDom(); }catch(e1){}
    try{ if(window.jb346 && typeof window.jb346.addDict === 'function') window.jb346.addDict('diary', V346D_T); }catch(e2){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb346Diary = {
        version: 346,
        i18n: V346D_T, t: t,
        layouts: LAYOUTS, bgs: BGS, fonts: FONTS, decors: DECORS, tilts: TILTS,
        styleCount: function(){ return STYLE_COUNT; },
        combo: function(){ return curStyle ? curStyle.slice() : null; },
        comboKey: function(){ return curStyle ? comboKey(curStyle) : ''; },
        shuffleStyle: shuffleStyle,
        applyCombo: function(c, announce){ var pc = parseCombo(c) || c; if(pc) return applyCombo(pc, announce); return null; },
        renderExtras: renderExtras,
        showShortsAsk: showAsk,
        answerShorts: answerShorts,
        isShortsWanted: function(){ return !!shortsWanted; },
        shareDiary: shareDiary,
        shareShorts: shareShorts,
        boardPostOf: boardPostOf,
        saveToGallery: saveToGallery,
        lastSave: function(){ return lastSave; },
        isPro: isPro,
        tier: tier,
        togglePlay: togglePlay,
        stopShorts: stopShorts
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 실행(검사) */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eInit){}
})();
