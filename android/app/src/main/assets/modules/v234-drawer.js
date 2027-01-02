/* =====================================================================
   v234 — 🧰 전체 여행 도구 서랍(검색 · ⭐ 자주 쓰는 핵심 편집 · 4개 폴더)
         + 첫 화면 다이어트 보조(⚙️ 설정 더보기) + 마이크 즉각 진동/헛인식 거르기 + 🎵 재생 폴백
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko','en','ja','zh','th','vi','es'];
  function jbI18n(){ try{ return (window.jb215 && window.jb215.i18n) || null; }catch(e){ return null; } }
  function v234T(k){
    try{ if(typeof window.jb215 === 'object' && window.jb215 && typeof window.jb215.t === 'function'){ var x = window.jb215.t(k); if(x && x !== k) return x; } }catch(e){}
    var I = jbI18n(); var row = I && I[k]; var l = 'ko';
    try{ l = localStorage.getItem('ui_lang_v1') || 'ko'; }catch(e){}
    if(row) return row[l] || row.ko || row.en || k;
    return String(k);
  }
  /* ---- 새 7개 국어 문구를 V215_I18N 에 더한다 ---- */
  (function addI18n(){
    var I = jbI18n(); if(!I) return;
    var add = {
      q_drawer:{ko:'전체 도구', en:'All tools', ja:'すべてのツール', zh:'全部工具', th:'เครื่องมือทั้งหมด', vi:'Tất cả công cụ', es:'Todas las herramientas', ru:'Все инструменты'},
      q_airport:{ko:'공항 혼잡도', en:'Airport congestion', ja:'空港混雑度', zh:'机场拥挤度', th:'ความแออัดสนามบิน', vi:'Độ đông sân bay', es:'Congestión aeropuerto', ru:'Перегруженность аэропорта'},
      q_docent:{ko:'AI 명소 해설', en:'AI landmark guide', ja:'AI名所解説', zh:'AI景点讲解', th:'ไกด์สถานที่ AI', vi:'Thuyết minh danh thắng AI', es:'Guía de lugares IA', ru:'Путеводитель по достопримечательностям с искусственным интеллектом'},
      v234Title:{ko:'전체 여행 도구', en:'All travel tools', ja:'すべての旅行ツール', zh:'全部旅行工具', th:'เครื่องมือท่องเที่ยวทั้งหมด', vi:'Tất cả công cụ du lịch', es:'Todas las herramientas de viaje', ru:'Все инструменты для путешествий'},
      v234SearchPh:{ko:'검색: 흡연실, 환율, 택시, 약국, 비자...', en:'Search: smoking, exchange, taxi, pharmacy, visa...', ja:'検索: 喫煙所・両替・タクシー・薬局・ビザ…', zh:'搜索：吸烟室、汇率、打车、药店、签证…', th:'ค้นหา: ห้องสูบบุหรี่, อัตราแลกเปลี่ยน, แท็กซี่, ร้านยา, วีซ่า...', vi:'Tìm: phòng hút thuốc, tỷ giá, taxi, nhà thuốc, visa...', es:'Buscar: fumar, cambio, taxi, farmacia, visado...', ru:'Поиск: курение, обмен, такси, аптека, виза...'},
      v234Fav:{ko:'자주 쓰는 핵심', en:'Favorites', ja:'よく使うもの', zh:'常用核心', th:'ใช้บ่อย', vi:'Hay dùng', es:'Favoritos', ru:'Избранное'},
      v234FavEdit:{ko:'편집', en:'Edit', ja:'編集', zh:'编辑', th:'แก้ไข', vi:'Sửa', es:'Editar', ru:'Редактировать'},
      v234FavDone:{ko:'완료', en:'Done', ja:'完了', zh:'完成', th:'เสร็จ', vi:'Xong', es:'Listo', ru:'Сделанный'},
      v234FavHint:{ko:'첫 줄에 고정할 도구를 골라 주세요 (최대 8개)', en:'Pick the tools to pin on the first row (up to 8)', ja:'1行目に固定するツールを選んでください（最大8個）', zh:'请选择要固定在第一行的工具（最多8个）', th:'เลือกเครื่องมือที่จะปักหมุดแถวแรก (สูงสุด 8)', vi:'Chọn công cụ ghim hàng đầu (tối đa 8)', es:'Elige las herramientas de la primera fila (máx. 8)', ru:'Выберите инструменты, которые нужно закрепить в первом ряду (до 8).'},
      v234FavFull:{ko:'자주 쓰는 핵심은 8개까지 고를 수 있어요', en:'You can pin up to 8 favorites', ja:'お気に入りは8個まで選べます', zh:'最多可固定8个常用项', th:'ปักหมุดได้สูงสุด 8 รายการ', vi:'Có thể ghim tối đa 8 mục', es:'Puedes fijar hasta 8 favoritos', ru:'Вы можете закрепить до 8 избранных'},
      v234Search:{ko:'검색 결과', en:'Results', ja:'検索結果', zh:'搜索结果', th:'ผลการค้นหา', vi:'Kết quả', es:'Resultados', ru:'Результаты'},
      v234Empty:{ko:'검색 결과가 없어요 · 다른 말로 찾아보세요', en:'No results · try another word', ja:'見つかりません · 別の言葉で検索してください', zh:'没有结果 · 换个词试试', th:'ไม่พบผลลัพธ์ · ลองคำอื่น', vi:'Không có kết quả · thử từ khác', es:'Sin resultados · prueba otra palabra', ru:'Нет результатов · попробуйте другое слово'},
      v234Foot:{ko:'폴더를 누르면 펼쳐지고, 위 검색창에서 1초 만에 바로 열 수 있어요', en:'Tap a folder to expand; search opens anything in a second', ja:'フォルダを押すと開き、上の検索から1秒で開けます', zh:'点文件夹展开，用上方搜索一秒直达', th:'แตะโฟลเดอร์เพื่อขยาย หรือค้นหาด้านบนใน 1 วินาที', vi:'Chạm thư mục để mở rộng, tìm ở trên để mở ngay', es:'Toca una carpeta para abrirla; busca arriba al instante', ru:'Коснитесь папки, чтобы развернуть ее; поиск открывает что угодно за секунду'},
      v234More:{ko:'＋ {n}개 더', en:'＋ {n} more', ja:'＋ あと{n}個', zh:'＋ 还有{n}个', th:'＋ อีก {n} รายการ', vi:'＋ thêm {n}', es:'＋ {n} más', ru:'＋ {n} ещё'},
      v234Fold:{ko:'접기 ▴', en:'Fold ▴', ja:'閉じる ▴', zh:'收起 ▴', th:'ย่อ ▴', vi:'Thu ▴', es:'Cerrar ▴', ru:'Сложите ▴'},
      v234Master:{ko:'모든 도구', en:'All tools', ja:'すべてのツール', zh:'全部工具', th:'เครื่องมือทั้งหมด', vi:'Tất cả công cụ', es:'Todas las herramientas', ru:'Все инструменты'},
      v234GAir:{ko:'공항·출입국', en:'Airport·immigration', ja:'空港・出入国', zh:'机场·出入境', th:'สนามบิน·ตรวจคนเข้าเมือง', vi:'Sân bay·nhập cảnh', es:'Aeropuerto·inmigración', ru:'Аэропорт·иммиграция'},
      v234GFood:{ko:'식사·쇼핑', en:'Food·shopping', ja:'食事・ショッピング', zh:'餐饮·购物', th:'อาหาร·ช้อปปิ้ง', vi:'Ăn uống·mua sắm', es:'Comida·compras', ru:'Еда·шопинг'},
      v234GMove:{ko:'이동·숙소', en:'Transport·stay', ja:'移動・宿泊', zh:'交通·住宿', th:'เดินทาง·ที่พัก', vi:'Di chuyển·lưu trú', es:'Transporte·alojamiento', ru:'Транспорт·пребывание'},
      v234GPrep:{ko:'출발 준비', en:'Departure prep', ja:'出発準備', zh:'出发准备', th:'เตรียมออกเดินทาง', vi:'Chuẩn bị khởi hành', es:'Preparación de salida', ru:'Подготовка к отъезду'},
      /* v306: 7개 폴더 재정리 — 🛡️ 안전·스캠 · 🌤️ 날씨·가이드 · 💱 환율·번역 도구 + 📷 QR 안전 스캔 */
      v234GSafe:{ko:'안전·스캠', en:'Safety·scams', ja:'安全・詐欺', zh:'安全·诈骗', th:'ปลอดภัย·มิจฉาชีพ', vi:'An toàn·lừa đảo', es:'Seguridad·estafas', ru:'Мошенничество с безопасностью'},
      v234GWeather:{ko:'날씨·가이드', en:'Weather·guide', ja:'天気・ガイド', zh:'天气·指南', th:'อากาศ·ไกด์', vi:'Thời tiết·hướng dẫn', es:'Tiempo·guía', ru:'Погода·путеводитель'},
      v234GFx:{ko:'환율·번역 도구', en:'Currency·translation tools', ja:'両替・翻訳ツール', zh:'汇率·翻译工具', th:'อัตราแลกเปลี่ยน·เครื่องมือแปล', vi:'Tỷ giá·công cụ dịch', es:'Cambio·herramientas de traducción', ru:'Инструменты перевода валюты'},
      /* v328: 8번째 폴더 🌏 커뮤니티 + 7개 퀵앱 라벨 */
      v234GComm:{ko:'커뮤니티', en:'Community', ja:'コミュニティ', zh:'社区', th:'ชุมชน', vi:'Cộng đồng', es:'Comunidad', ru:'Сообщество'},
      v328Share:{ko:'일기·코스 공유', en:'Diary & course share', ja:'日記・コース共有', zh:'日记·路线分享', th:'แชร์ไดอารี่·เส้นทาง', vi:'Chia sẻ nhật ký·lộ trình', es:'Diario·rutas compartidas', ru:'Дневник и обмен курсами'},
      v328Board:{ko:'자유게시판', en:'Free board', ja:'自由掲示板', zh:'自由讨论区', th:'กระดานพูดคุยเสรี', vi:'Bảng tự do', es:'Tablón libre', ru:'Бесплатная доска'},
      v328Qa:{ko:'현지 Q&A', en:'Local Q&A', ja:'現地Q&A', zh:'当地问答', th:'ถาม-ตอบในพื้นที่', vi:'Hỏi đáp địa phương', es:'Preguntas locales', ru:'Местные вопросы и ответы'},
      v328Meet:{ko:'동행·번개', en:'Meetups', ja:'同行・出会い', zh:'同行·约伴', th:'เดินทางด้วยกัน', vi:'Đồng hành', es:'Compañeros', ru:'Встречи'},
      v328Best:{ko:'추천 여행지', en:'Recommended places', ja:'おすすめ旅行先', zh:'推荐旅行地', th:'สถานที่แนะนำ', vi:'Điểm đến gợi ý', es:'Lugares recomendados', ru:'Рекомендуемые места'},
      v328Deals:{ko:'제휴 특가', en:'Partner deals', ja:'提携お得情報', zh:'合作优惠', th:'ดีลพาร์ตเนอร์', vi:'Ưu đãi đối tác', es:'Ofertas aliadas', ru:'Партнерские предложения'},
      v328Food:{ko:'맛집 후기', en:'Food reviews', ja:'グルメ口コミ', zh:'美食评价', th:'รีวิวร้านอร่อย', vi:'Đánh giá quán ngon', es:'Reseñas de comida', ru:'Обзоры еды'},
      v306QrName:{ko:'QR 안전 스캔', en:'QR safety scan', ja:'QR安全スキャン', zh:'QR安全扫描', th:'สแกน QR อย่างปลอดภัย', vi:'Quét QR an toàn', es:'Escaneo QR seguro', ru:'QR-сканирование безопасности'},
      v234Sos:{ko:'긴급 SOS', en:'Emergency SOS', ja:'緊急SOS', zh:'紧急SOS', th:'SOS ฉุกเฉิน', vi:'SOS khẩn cấp', es:'SOS de emergencia', ru:'Экстренный SOS'},
      v234Live:{ko:'라이브 번역', en:'Live translate', ja:'ライブ翻訳', zh:'实时翻译', th:'แปลสด', vi:'Dịch trực tiếp', es:'Traducción en vivo', ru:'Живой перевод'},
      v234Cam:{ko:'카메라 번역', en:'Camera Translate', ja:'カメラ翻訳', zh:'拍照翻译', th:'แปลกล้อง', vi:'Dịch camera', es:'Traducir cámara', ru:'Камера-переводчик'},
      v234Album:{ko:'앨범 번역', en:'Photo Translate', ja:'写真翻訳', zh:'相册翻译', th:'แปลรูป', vi:'Dịch ảnh', es:'Traducir foto', ru:'Фотоперевод'},
      v234Notice:{ko:'공지사항', en:'Notices', ja:'お知らせ', zh:'公告', th:'ประกาศ', vi:'Thông báo', es:'Avisos', ru:'Уведомления'},
      v234Widget:{ko:'홈 화면 위젯', en:'Home widget', ja:'ホームウィジェット', zh:'主屏幕小组件', th:'วิดเจ็ตหน้าจอหลัก', vi:'Widget màn hình chính', es:'Widget de inicio', ru:'Домашний виджет'},
      v234Help:{ko:'사용설명서', en:'User guide', ja:'使用説明書', zh:'使用说明', th:'คู่มือการใช้งาน', vi:'Hướng dẫn sử dụng', es:'Manual de uso', ru:'Руководство пользователя'},
      v234Lang:{ko:'앱 언어', en:'App language', ja:'アプリ言語', zh:'应用语言', th:'ภาษาของแอป', vi:'Ngôn ngữ ứng dụng', es:'Idioma de la app', ru:'Язык приложения'},
      v234Settings:{ko:'설정', en:'Settings', ja:'設定', zh:'设置', th:'ตั้งค่า', vi:'Cài đặt', es:'Ajustes', ru:'Настройки'},
      v274PrepDocs:{ko:'출국준비서류', en:'Departure documents', ja:'出国準備書類', zh:'出境准备文件', th:'เอกสารเตรียมออกเดินทาง', vi:'Giấy tờ chuẩn bị xuất cảnh', es:'Documentos para la salida', ru:'Выездные документы'},
      v234Offline:{ko:'오프라인팩', en:'Offline pack', ja:'オフラインパック', zh:'离线包', th:'แพ็กออฟไลน์', vi:'Gói ngoại tuyến', es:'Paquete offline', ru:'Офлайн-пакет'},
      v234Map:{ko:'지도', en:'Map', ja:'地図', zh:'地图', th:'แผนที่', vi:'Bản đồ', es:'Mapa', ru:'Карта'},
      v234NoListen:{ko:'잘 안 들렸어요. 다시 눌러서 말해 봐요', en:'Didn\'t catch that. Hold and speak again', ja:'うまく聞き取れませんでした。もう一度押して話してください', zh:'没听清。请再按住说一次', th:'ไม่ได้ยินชัดเจน กรุณากดพูดอีกครั้ง', vi:'Không nghe rõ. Hãy nhấn và nói lại', es:'No se entendió. Pulsa y habla otra vez', ru:'Не уловил этого. Подожди и скажи еще раз'},
      v234BgmPick:{ko:'{n}곡을 불러왔어요', en:'Loaded {n} track(s)', ja:'{n}曲を読み込みました', zh:'已载入{n}首', th:'โหลดแล้ว {n} เพลง', vi:'Đã tải {n} bài', es:'Cargadas {n} pistas', ru:'Загружено {n} трек(ов)'},
      v234BgmFail:{ko:'음악을 재생하지 못했어요 · MP3·M4A 파일을 골라 주세요', en:'Could not play the music · pick an MP3 or M4A file', ja:'音楽を再生できません · MP3・M4Aファイルを選んでください', zh:'无法播放音乐 · 请选择 MP3/M4A 文件', th:'เล่นเพลงไม่ได้ · เลือกไฟล์ MP3 หรือ M4A', vi:'Không phát được nhạc · hãy chọn tệp MP3 hoặc M4A', es:'No se pudo reproducir · elige un archivo MP3 o M4A', ru:'Не удалось воспроизвести музыку · выберите файл MP3 или M4A.'},
      v234BgmPickTitle:{ko:'폰에 저장된 음악 파일을 골라 주세요', en:'Pick music files stored on your phone', ja:'スマホに保存された音楽ファイルを選んでください', zh:'请选择手机里保存的音乐文件', th:'เลือกไฟล์เพลงที่บันทึกในโทรศัพท์', vi:'Chọn tệp nhạc lưu trên điện thoại', es:'Elige archivos de música guardados en el teléfono', ru:'Выбирайте музыкальные файлы, хранящиеся на вашем телефоне'},
      v281HubName:{ko:'스캠 · 안심 가격 체크', en:'Scam · fair price check', ja:'詐欺・安心価格チェック', zh:'诈骗·安心价格检查', th:'ตรวจมิจฉาชีพ · ตรวจสอบราคายุติธรรม', vi:'Kiểm tra lừa đảo · kiểm tra giá hợp lý', es:'Verificador de estafas · verificación de precio justo', ru:'Мошенничество · проверка честной цены'}
    };
    for(var k in add){ if(Object.prototype.hasOwnProperty.call(add, k) && !I[k]) I[k] = add[k]; }
  })();

  /* ---- v234 도우미 전역 ---- */
  window.v234Toast = function(msg){
    var m = String(msg == null ? '' : msg).trim(); if(!m) return false;
    try{
      var t = document.getElementById('toast'); if(!t) return false;
      t.textContent = m; t.classList.add('on');
      try{ clearTimeout(window.__v234ToastT); }catch(e0){}
      window.__v234ToastT = setTimeout(function(){ try{ t.classList.remove('on'); }catch(e1){} }, 1900);
      return true;
    }catch(e){ return false; }
  };
  window.v234Haptic = function(ms){
    var n = Math.max(1, Math.min(80, parseInt(ms, 10) || 12));
    try{ var N = window.AndroidNative; if(N && typeof N.haptic === 'function'){ if(N.haptic(n)) return true; } }catch(e0){}
    try{ if(typeof navigator !== 'undefined' && navigator.vibrate){ navigator.vibrate(n); return true; } }catch(e1){}
    return false;
  };
  /* 듣는 언어와 다른 문자권의 짧은 문장(예: ko 로 듣는데 "She going home.")은 헛인식으로 본다 */
  window.v234LangMismatch = function(text, code){
    var s = String(text == null ? '' : text).trim();
    if(!s) return false;
    var c = String(code == null ? '' : code).toLowerCase();
    if(c.length > 2) c = c.slice(0, 2);
    var latin = /[A-Za-z]/.test(s), latinOnly = latin && !/[^\x00-\x7F]/.test(s);
    if(s.length > 80) return false;
    if(c === 'ko') return latinOnly;
    if(c === 'th') return latinOnly;
    if(c === 'ja') return latinOnly;
    if(c === 'zh') return latinOnly;
    if(c === 'ru') return latinOnly;
    if(c === 'es' || c === 'en' || c === 'vi') return false;
    return false;
  };
  /* ---- 🎵 재생 실패 폴백: blob → FileReader data URL → 안내 토스트 ---- */
  window.v234BgmSrc = function(c){ return (c && (c.dataUrl || c.url)) || ''; };
  window.v234BgmDataRetry = function(a, c){
    if(!a || !c || !c.file || c._v234DataTried) return false;
    if(typeof FileReader !== 'function') return false;
    c._v234DataTried = true;
    try{
      var fr = new FileReader();
      fr.onload = function(){
        try{
          var d = String(fr.result || ''); if(!d) return;
          c.dataUrl = d;
          a.src = d; try{ if(a.load) a.load(); }catch(e0){}
          var p = a.play();
          if(p && typeof p.catch === 'function') p.catch(function(){ window.v234Toast(v234T('v234BgmFail')); });
        }catch(e1){ window.v234Toast(v234T('v234BgmFail')); }
      };
      fr.onerror = function(){ window.v234Toast(v234T('v234BgmFail')); };
      fr.readAsDataURL(c.file);
      return true;
    }catch(e2){ return false; }
  };
  window.v234BgmPlayFailed = function(a, c, err){
    try{ if(a && a._v234ErrAt && (Date.now() - a._v234ErrAt) < 400) return; if(a) a._v234ErrAt = Date.now(); }catch(e0){}
    if(window.v234BgmDataRetry(a, c)) return true;
    window.v234Toast(v234T('v234BgmFail'));
    return false;
  };

  /* ---- 도구 목록 (그룹 · 아이콘 · 이름) ---- */
  /* v306: 7개 폴더 · v328: 🌏 커뮤니티 8번째 폴더 추가 */
  var G = {
    /* v306: 4개 폴더 → 7개 폴더 (안전·스캠 / 공항·출입국 / 출발 준비 / 식사·쇼핑 / 이동·숙소 / 날씨·가이드 / 환율·번역 도구) */
    safe:    { key:'safe',    title:'v234GSafe',    bg:'#fee2e2', ink:'#b91c1c' },
    air:     { key:'air',     title:'v234GAir',     bg:'#e0f2fe', ink:'#0369a1' },
    prep:    { key:'prep',    title:'v234GPrep',    bg:'#ede9fe', ink:'#6d28d9' },
    food:    { key:'food',    title:'v234GFood',    bg:'#ffedd5', ink:'#c2410c' },
    move:    { key:'move',    title:'v234GMove',    bg:'#dcfce7', ink:'#15803d' },
    weather: { key:'weather', title:'v234GWeather', bg:'#fef9c3', ink:'#a16207' },
    fx:      { key:'fx',      title:'v234GFx',      bg:'#cffafe', ink:'#0e7490' },
    community:{ key:'community', title:'v234GComm', bg:'#dcfce7', ink:'#166534' }   /* v328: 8번째 폴더 🌏 커뮤니티 */
  };
  var TOOLS = [
    /* v306: 📷 QR 안전 스캔 — 🛡️ 안전·스캠 폴더 맨 위 전용 퀵앱 (식당 메뉴판·전자입국·티켓 QR 검사 · 결제용 이체 QR 제외 안내) */
    { id:'qrSafe', ico:'📷', k:'v306QrName', g:'safe' },
    { id:'scamHub', ico:'🛡️', k:'v281HubName', g:'safe' },
    { id:'sos', ico:'🆘', k:'v234Sos', g:'safe' },
    { id:'allergyScan', ico:'⚠️', k:'q_allergyScan', g:'safe' },
    { id:'vault', ico:'🔒', k:'q_vault', g:'safe' },
    { id:'pharmNum', ico:'🏥', k:'q_pharmNum', g:'safe' },

    { id:'airport', ico:'🛫', k:'q_airport', g:'air' },
    { id:'transfer', ico:'🔄', k:'q_transfer', g:'air' },
    { id:'smoke', ico:'🚬', k:'q_smoke', g:'air' },
    { id:'lounge', ico:'🛋️', k:'q_lounge', g:'air' },
    { id:'immStrict', ico:'🛂', k:'q_immStrict', g:'air' },
    { id:'visa', ico:'🌐', k:'q_visa', g:'air' },
    { id:'immQA', ico:'💬', k:'q_immQA', g:'air' },
    { id:'customs', ico:'🛃', k:'q_customs', g:'air' },
    { id:'lostbag', ico:'🧳', k:'q_lostbag', g:'air' },
    { id:'cheapFlight', ico:'💸', k:'q_cheapFlight', g:'air' },

    { id:'prepDocs', ico:'🧳', k:'v274PrepDocs', g:'prep' },
    { id:'pack', ico:'✅', k:'q_pack', g:'prep' },
    { id:'plug', ico:'🔌', k:'q_plug', g:'prep' },
    { id:'offline', ico:'📥', k:'v234Offline', g:'prep' },
    { id:'card', ico:'💳', k:'q_card', g:'prep' },
    { id:'rent', ico:'🚗', k:'q_rent', g:'prep' },
    { id:'course', ico:'🗺️', k:'q_course', g:'prep' },

    { id:'delivery', ico:'🛵', k:'q_delivery', g:'food' },
    { id:'restNearby', ico:'🍽️', k:'q_restNearby', g:'food' },
    { id:'michelin', ico:'⭐', k:'q_michelin', g:'food' },
    { id:'aiShop', ico:'🛍️', k:'q_aiShop', g:'food' },
    { id:'aiPrice', ico:'🏷️', k:'q_aiPrice', g:'food' },
    { id:'aiPharm', ico:'💊', k:'q_aiPharm', g:'food' },
    { id:'ledger', ico:'🧾', k:'q_ledger', g:'food' },

    { id:'taxi', ico:'🚕', k:'q_taxi', g:'move' },
    { id:'lastTrain', ico:'🚇', k:'q_lastTrain', g:'move' },
    { id:'kick', ico:'🛴', k:'q_kick', g:'move' },
    { id:'hotelTop5', ico:'🏨', k:'q_hotelTop5', g:'move' },
    { id:'taxiHotel', ico:'🏨', k:'q_taxiHotel', g:'move' },
    { id:'parcel', ico:'📦', k:'q_parcel', g:'move' },
    { id:'map', ico:'🗺️', k:'v234Map', g:'move' },

    { id:'wxClothes', ico:'👕', k:'q_wxClothes', g:'weather' },
    { id:'wxUv', ico:'☀️', k:'q_wxUv', g:'weather' },
    { id:'wxRain', ico:'☔', k:'q_wxRain', g:'weather' },
    { id:'ytStudy', ico:'🎓', k:'q_ytStudy', g:'weather' },
    { id:'docent', ico:'🏛️', k:'q_docent', g:'weather' },
    { id:'mySpots', ico:'🎯', k:'q_mySpots', g:'weather' },

    { id:'fx', ico:'💱', k:'q_fx', g:'fx' },
    { id:'atm', ico:'🏧', k:'q_atm', g:'fx' },
    { id:'webTr', ico:'🌐', k:'q_webTr', g:'fx' },
    { id:'live', ico:'🎥', k:'v234Live', g:'fx' },
    { id:'cam', ico:'📷', k:'v234Cam', g:'fx' },
    { id:'album', ico:'🖼️', k:'v234Album', g:'fx' },

    /* v356 기본 순서: 자유게시판 · 현지 Q&A · 동행·번개 · 일기·코스 공유 · 베스트 여행기 · 제휴 특가 · 맛집 후기 */
    { id:'cBoard', ico:'🗺️', k:'v328Board', g:'community' },
    { id:'cQa', ico:'💬', k:'v328Qa', g:'community' },
    { id:'cMeet', ico:'🤝', k:'v328Meet', g:'community' },
    { id:'cShare', ico:'📔', k:'v328Share', g:'community' },
    { id:'cBest', ico:'🏆', k:'v328Best', g:'community' },
    { id:'cDeals', ico:'🎁', k:'v328Deals', g:'community' },
    { id:'cFood', ico:'🍽️', k:'v328Food', g:'community' },
  ];
  var BY_ID = {}; TOOLS.forEach(function(t){ BY_ID[t.id] = t; });
  /* v264: 🎓 유튜브 학습 노출 잠금 — 도구 정의(TOOLS)는 그대로 두고 목록·즐겨찾기·검색에서만 뺀다 (플래그 true 면 원래대로) */
  function ytStudyHidden(id){
    try{ if(typeof window !== 'undefined' && typeof window.jbYtStudyHidden === 'function') return !!window.jbYtStudyHidden(id); }catch(e0){}
    return String(id || '') === 'ytStudy' && !(typeof window !== 'undefined' && window.JB_YT_STUDY_ENABLED === true);
  }
  var DEFAULT_FAV = ['taxi', 'fx', 'visa', 'sos'];
  var LS_KEY = 'v234_drawer_fav_v1';
  var state = { open:false, editing:false, q:'', expanded:{} };
  function lsGet(){ try{ return JSON.parse(localStorage.getItem(LS_KEY) || 'null'); }catch(e){ return null; } }
  function lsSet(a){ try{ localStorage.setItem(LS_KEY, JSON.stringify(a)); }catch(e){} }
  function favs(){
    var a = lsGet();
    if(!Array.isArray(a) || !a.length) return DEFAULT_FAV.slice();
    var out = []; for(var i = 0; i < a.length; i++){ if(BY_ID[a[i]] && !ytStudyHidden(a[i]) && out.indexOf(a[i]) < 0) out.push(a[i]); }
    return out.length ? out : DEFAULT_FAV.slice();
  }
  function toolLabel(t){ return v234T(t.k); }
  function tileHtml(t, on){
    return '<button type="button" class="v234tile' + (on ? ' on' : '') + '" data-v234-run="' + t.id + '" title="' + esc(toolLabel(t)) + '" aria-label="' + esc(toolLabel(t)) + '" aria-pressed="' + (on ? 'true' : 'false') + '">'
      + '<span class="v234ico" aria-hidden="true">' + t.ico + '</span><span class="v234ttx">' + esc(toolLabel(t)) + '</span></button>';
  }
  function esc(x){ return String(x == null ? '' : x).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }

  function renderFav(){
    var box = document.getElementById('v234FavBox'), g = document.getElementById('v234FavGrid'), ttl = document.getElementById('v234FavTitle'), eb = document.getElementById('v234FavEdit');
    if(!g) return;
    if(state.editing){
      if(box) box.classList.add('edit');
      if(ttl) ttl.textContent = v234T('v234FavHint');
      if(eb){ eb.textContent = v234T('v234FavDone'); eb.setAttribute('aria-pressed', 'true'); }
      var f = favs(), h = '';
      for(var i = 0; i < TOOLS.length; i++){ if(ytStudyHidden(TOOLS[i].id)) continue; h += tileHtml(TOOLS[i], f.indexOf(TOOLS[i].id) >= 0); }
      g.innerHTML = h;
      g.style.gridTemplateColumns = 'repeat(4,minmax(0,1fr))';
      return;
    }
    if(box) box.classList.remove('edit');
    var f2 = favs();
    var koTxt = (v234T('v234Fav').indexOf('⭐') >= 0);
    if(ttl) ttl.textContent = v234T('v234Fav') + ' ' + f2.length + (koTxt ? '개' : '');
    if(eb){ eb.textContent = v234T('v234FavEdit'); eb.setAttribute('aria-pressed', 'false'); }
    var h2 = '';
    for(var j = 0; j < f2.length; j++){ var t = BY_ID[f2[j]]; if(t) h2 += tileHtml(t, false); }
    g.innerHTML = h2;
    g.style.gridTemplateColumns = 'repeat(4,minmax(0,1fr))';
  }
  function renderFolders(){
    var box = document.getElementById('v234Folders'); if(!box) return;
    var order = ['safe', 'air', 'prep', 'food', 'move', 'weather', 'fx', 'community'];   /* v328: 8개 폴더 */
    var h = '';
    for(var oi = 0; oi < order.length; oi++){
      var gk = order[oi], meta = G[gk];
      var list = TOOLS.filter(function(t){ return t.g === gk && !ytStudyHidden(t.id); });
      var open = !!state.expanded[gk];
      var show = open ? list : list.slice(0, 4);
      h += '<div class="v234folder" data-v234-group="' + gk + '">'
        + '<button type="button" class="v234fhead" data-v234-fold="' + gk + '" style="background:' + meta.bg + ';color:' + meta.ink + ';border:0;width:100%;cursor:pointer" aria-expanded="' + (open ? 'true' : 'false') + '">'
        + '<span class="v234fname">' + esc(v234T(meta.title)) + '</span><span class="v234fcount">' + list.length + (v234T('v234Fav').indexOf('⭐') >= 0 ? '개' : '') + '</span></button>'
        + '<div class="v234grid">';
      for(var i = 0; i < show.length; i++) h += tileHtml(show[i], false);
      h += '</div>';
      if(list.length > 4){
        h += '<button type="button" class="v234more" data-v234-fold="' + gk + '">' + esc(open ? v234T('v234Fold') : v234T('v234More').replace('{n}', String(list.length - 4))) + '</button>';
      }
      h += '</div>';
    }
    box.innerHTML = h;
  }
  function renderSearch(){
    var q = String(state.q || '').trim().toLowerCase();
    var sb = document.getElementById('v234SearchBox'), sg = document.getElementById('v234SearchGrid'), se = document.getElementById('v234SearchEmpty'), st = document.getElementById('v234SearchTitle');
    var fav = document.getElementById('v234FavBox'), fo = document.getElementById('v234Folders'), ft = document.getElementById('v234DrawerFoot');
    if(!sb || !sg) return;
    if(!q){
      sb.hidden = true;
      if(fav) fav.hidden = false;
      if(fo) fo.hidden = false;
      if(ft) ft.hidden = false;
      return;
    }
    sb.hidden = false;
    if(fav) fav.hidden = true;
    if(fo) fo.hidden = true;
    if(ft) ft.hidden = true;
    if(st) st.textContent = v234T('v234Search');
    var hits = [];
    for(var i = 0; i < TOOLS.length; i++){
      var t = TOOLS[i], hay = (toolLabel(t) + ' ' + t.id + ' ' + t.ico).toLowerCase();
      if(t.id === 'scamHub') hay += ' 스캠 바가지 사이트 qr 피싱 공식 공식사이트 대행 주의보 위치 스캠주의보 통합 판독기 rip-off scam phishing official';   /* v281: 서랍 검색어 보강 */
      if(t.id === 'qrSafe') hay += ' qr QR 스캔 안전 메뉴판 전자입국 티켓 이체 결제 사기 피싱 스캠 scan menu ticket arrival payment';   /* v306: QR 안전 스캔 검색어 */
      if(ytStudyHidden(t.id)) continue;   /* v264: 검색 결과에서도 유튜브 학습 제외 */
      if(hay.indexOf(q) >= 0) hits.push(t);
    }
    var h = '';
    for(var j = 0; j < hits.length; j++) h += tileHtml(hits[j], false);
    sg.innerHTML = h;
    if(se) se.hidden = hits.length > 0;
  }
  function renderAll(){
    var ti = document.getElementById('v234DrawerTitle'); if(ti) ti.textContent = v234T('v234Title');
    var si = document.getElementById('v234DrawerSearch'); if(si && si.placeholder !== undefined) si.placeholder = v234T('v234SearchPh');
    var ft = document.getElementById('v234DrawerFoot'); if(ft) ft.textContent = v234T('v234Foot');
    renderFav(); renderFolders(); renderSearch();
    try{ if(typeof window.v238PaintBanner === 'function') window.v238PaintBanner(); }catch(e238b){}
  }

  /* ---- 도구 실행 ---- */
  function clickId(id){ try{ var e = document.getElementById(id); if(e && typeof e.click === 'function'){ e.click(); return true; } }catch(e0){} return false; }
  function runTool(id){
    var t = String(id || '');
    if(ytStudyHidden(t)) return false;   /* v264: 숨김 도구는 직접 호출해도 실행하지 않는다 */
    /* v328: 🌏 커뮤니티 퀵앱 7개 → v328 모듈이 커뮤니티 패널·맛집 후기를 연다 */
    if(t.indexOf('c') === 0 && typeof window.jb328 === 'object' && window.jb328 && typeof window.jb328.openTool === 'function'){ try{ if(window.jb328.openTool(t)) return true; }catch(e328c){} }
    /* v306: 📷 QR 안전 스캔 전용 퀵앱 → 허브(v281-hub.js)의 v306QrOpen */
    if(t === 'qrSafe'){ try{ if(typeof window.jb306QrOpen === 'function') return !!window.jb306QrOpen(); if(typeof window.jb290Ensure === 'function'){ window.jb290Ensure('hub', function(ok){ if(ok) try{ window.jb306QrOpen && window.jb306QrOpen(); }catch(eQrB){} }); return true; } }catch(eQr){} return false; }
    if(t === 'scamHub'){ try{ if(typeof window.jb281Open === 'function') return !!window.jb281Open(''); if(typeof window.jb290Ensure === 'function'){ window.jb290Ensure('hub', function(ok){ if(ok) try{ window.jb281Open && window.jb281Open(''); }catch(e281b){} }); return true; } }catch(e281){ } return false; }
    try{ if(t === 'airport'){ var hub = window.jbTravelHub; if(hub && typeof hub.apOpenModal === 'function'){ hub.apOpenModal(''); return true; } } }catch(eA){}
    if(t === 'prepDocs'){ try{ window.v234DrawerClose(); if(window.jb273 && typeof window.jb273.openPrep === 'function') return !!window.jb273.openPrep(); }catch(ePD){} return false; }
    if(t === 'sos') return clickId('aiSosBtn');
    if(t === 'live'){ return clickId('aiLiveBtn'); }
    if(t === 'docent'){ try{ if(window.jb215 && typeof window.jb215.liveMode === 'function') window.jb215.liveMode('docent'); }catch(eD){} return clickId('aiLiveBtn'); }
    if(t === 'cam') return clickId('v178CamBtn');
    if(t === 'album') return clickId('v178AlbumBtn');
    if(t === 'notice') return clickId('topNoticeBtn');
    if(t === 'widget') return clickId('v184WidgetBtn');
    if(t === 'help') return clickId('helpBtn');
    if(t === 'offline') return clickId('proBtn');
    if(t === 'settings') return clickId('setBtn');
    if(t === 'map') return clickId('mapToggleBtn');
    if(t === 'webTr'){ try{ if(typeof window.jb215.run === 'function'){ if(window.jb215.run('webTr')) return true; } }catch(eW){} return clickId('v233WebTrBtn'); }
    try{ if(window.jb215 && typeof window.jb215.run === 'function') return !!window.jb215.run(t); }catch(eR){}
    return false;
  }
  window.v234RunTool = function(id){
    var ok = runTool(id);
    try{ window.v234DrawerClose(); }catch(e){}
    return ok;
  };

  /* ---- 열기/닫기 ---- */
  window.v234DrawerOpen = function(){
    var m = document.getElementById('v234DrawerModal'); if(!m) return false;
    state.open = true; state.editing = false; state.q = '';
    var si = document.getElementById('v234DrawerSearch'); if(si) si.value = '';
    renderAll();
    m.hidden = false;
    try{ document.body.classList.add('v234DrawerOpen'); }catch(e0){}
    try{ window.v234Haptic && window.v234Haptic(8); }catch(e1){}
    try{ if(si) setTimeout(function(){ try{ if(document.activeElement !== si) si.focus({preventScroll:true}); }catch(e2){} }, 60); }catch(e3){}
    return true;
  };
  window.v234DrawerClose = function(){
    var m = document.getElementById('v234DrawerModal'); if(!m) return false;
    if(state.editing){ state.editing = false; renderFav(); }
    state.open = false;
    m.hidden = true;
    try{ document.body.classList.remove('v234DrawerOpen'); }catch(e0){}
    return true;
  };
  window.v234DrawerState = function(){ return { open:state.open, editing:state.editing, q:state.q, expanded:state.expanded }; };
  window.v234DrawerTools = function(){ return TOOLS.filter(function(t){ return !ytStudyHidden(t.id); }).map(function(t){ return { id:t.id, ico:t.ico, g:t.g, k:t.k }; }); };
  window.v234DrawerFavs = favs;

  /* ---- 서랍 와이어 ---- */
  (function wire(){
    function on(id, ev, fn){ var e = document.getElementById(id); if(e && e.addEventListener) e.addEventListener(ev, fn); return e; }
    on('v234DrawerBtn', 'click', function(ev){ if(ev && ev.preventDefault) ev.preventDefault(); window.v234Haptic && window.v234Haptic(8); window.v234DrawerOpen(); });
    /* v240 🧰 전체 도구 상위 아이콘 타일 — 여행 비서에서 바로 v234 서랍 열기 */
    on('v240AllToolsBtn', 'click', function(ev){ if(ev && ev.preventDefault) ev.preventDefault(); window.v234Haptic && window.v234Haptic(8); window.v234DrawerOpen(); });
  /* v234: 웹에서 보이는 🐝 PRO 버튼 → Pro 혜택·요금제 */
  /* v234: 웹에서 보이는 🐝 PRO 버튼 → Pro 혜택·요금제 (v267: 2번 스크립트의 v228ProOpen 을 window 로 노출해 클릭이 먹통이지 않게 수정 — 헤더 중복은 CSS 로 숨김) */
  on('v234TopPro', 'click', function(){ try{ if(typeof window.v228ProOpen === 'function'){ window.v228ProOpen(); return; } }catch(eP267){} try{ if(typeof v228ProOpen === 'function'){ v228ProOpen(); return; } }catch(eP268){} try{ clickId('proTrialBar'); }catch(eP269){} });
    on('v234DrawerBack', 'click', function(){ window.v234DrawerClose(); });
    on('v234DrawerSearch', 'input', function(){ var s = document.getElementById('v234DrawerSearch'); state.q = s ? String(s.value || '') : ''; renderSearch(); });
    on('v234FavEdit', 'click', function(){
      if(!state.editing){ state.editing = true; renderFav(); return; }
      state.editing = false; renderFav();
    });
    var grid = document.getElementById('v234FavGrid');
    if(grid && grid.addEventListener) grid.addEventListener('click', function(ev){
      var n = ev && ev.target, d = 0, id = '';
      while(n && d < 6){ try{ if(n.getAttribute){ id = String(n.getAttribute('data-v234-run') || ''); if(id) break; } }catch(e){} n = n.parentNode; d++; }
      if(!id) return;
      if(state.editing){
        var f = favs(), i = f.indexOf(id);
        if(i >= 0){ if(f.length <= 1) return; f.splice(i, 1); }
        else { if(f.length >= 8){ window.v234Toast(v234T('v234FavFull')); return; } f.push(id); }
        lsSet(f); renderFav();
        return;
      }
      window.v234RunTool(id);
    });
    var fo = document.getElementById('v234Folders');
    if(fo && fo.addEventListener) fo.addEventListener('click', function(ev){
      var n = ev && ev.target, d = 0, fold = '', run = '';
      while(n && d < 7){
        try{ if(n.getAttribute){ fold = String(n.getAttribute('data-v234-fold') || ''); run = String(n.getAttribute('data-v234-run') || ''); if(fold || run) break; } }catch(e){}
        n = n.parentNode; d++;
      }
      if(run){ window.v234RunTool(run); return; }
      if(fold){ state.expanded[fold] = !state.expanded[fold]; renderFolders(); }
    });
    var sg = document.getElementById('v234SearchGrid');
    if(sg && sg.addEventListener) sg.addEventListener('click', function(ev){
      var n = ev && ev.target, d = 0, id = '';
      while(n && d < 6){ try{ if(n.getAttribute){ id = String(n.getAttribute('data-v234-run') || ''); if(id) break; } }catch(e){} n = n.parentNode; d++; }
      if(id) window.v234RunTool(id);
    });
    /* ---- ⚙️ 설정 더보기 ---- */
    var ls = document.getElementById('v234LangSel'), us = document.getElementById('uiLangSel');
    if(ls){
      if(us) try{ ls.value = us.value || 'ko'; }catch(e0){}
      ls.addEventListener('change', function(){
        if(!us) return;
        try{ us.value = ls.value; us.dispatchEvent(new Event('change', { bubbles:true })); }catch(e1){ try{ us.onchange && us.onchange(); }catch(e2){} }
      });
    }
    on('v234SetFontDown', 'click', function(){ clickId('fontDown'); });
    on('v234SetFontUp', 'click', function(){ clickId('fontUp'); });
    var rs = document.getElementById('v234SetRate'), ur = document.getElementById('rateSel');
    if(rs){
      if(ur) try{ rs.value = ur.value || '0.9'; }catch(e3){}
      rs.addEventListener('change', function(){ if(!ur) return; try{ ur.value = rs.value; ur.dispatchEvent(new Event('change', { bubbles:true })); }catch(e4){} });
      if(ur) ur.addEventListener('change', function(){ try{ rs.value = ur.value; }catch(e5){} });
    }
    on('v234SetWidget', 'click', function(){ clickId('v184WidgetBtn'); });
    on('v234SetNotice', 'click', function(){ clickId('topNoticeBtn'); });
    on('v234SetHelp', 'click', function(){ clickId('helpBtn'); });
    on('v234SetLangLabel', 'click', function(){ try{ var s = document.getElementById('v234LangSel'); if(s) s.focus(); }catch(e6){} });
    /* v258 ⚙️ 설정 원클릭 — 📥 오프라인팩 · 🗺️ 지도 · 🌙 다크 모드 (설정 창을 닫고 숨긴 첫 화면 버튼을 대신 눌러 준다 · ⚙️ 꾹 누르기 부채꼴도 같은 버튼을 누른다) */
    function v258SetRun(id){
      var sm = document.getElementById('setModal');
      if(sm) sm.hidden = true;
      clickId(id);
    }
    on('v258SetOffline', 'click', function(){ v258SetRun('proBtn'); });
    on('v258SetMap', 'click', function(){ v258SetRun('mapToggleBtn'); });
    /* v273: 🌙 다크 퀵 버튼 — 설정을 닫고 다크 모드로 (이미 다크면 그대로 · 밝은 모드는 설정 안 버튼으로) */
    on('v258SetTheme', 'click', function(){
      var sm2 = document.getElementById('setModal'); if(sm2) sm2.hidden = true;
      try{ if(typeof window.applyTheme === 'function'){ window.applyTheme('dark'); return; } }catch(e273d){}
      v258SetRun('themeBtn');
    });
    document.addEventListener('keydown', function(ev){
      if(ev && ev.key === 'Escape' && state.open){ window.v234DrawerClose(); }
    });
  })();
})();

try{ if(typeof window !== "undefined"){ window.jb290Loaded && window.jb290Loaded("drawer"); } }catch(e){}
