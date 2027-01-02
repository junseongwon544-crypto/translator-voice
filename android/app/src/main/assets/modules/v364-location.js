/* =====================================================================
   v364 📍 BeeChat 위치 공유 · 길 안내 (챕터 4 §6 · 원가 0원) + ✈️ 출발 3시간 전 시각 동기화
     · 진입: ① 1:1 채팅방 + (첨부) → 📍 위치 공유   ② 친구 목록에서 친구 탭 → 프로필 시트의 📍 위치 보기 / 📍 내 위치 보내기
     · 1단계(1탭): 지금 내 위치 → 위치 카드(type:'location') + 🗺️ 구글 지도에서 길찾기
         https://www.google.com/maps/dir/?api=1&destination=LAT,LNG  (주소·장소명은 보낸 뒤 OSM Nominatim 으로 조용히 채움)
     · 2단계(시간 제한 실시간 공유): 15분 · 1시간 · 오늘 하루 (기본 OFF · 배너 + 중단 · 만료 시 자동 종료)
     · 앱 안 미니 지도: OpenStreetMap 타일(Leaflet 없이 자체 타일 그리드 · 실패 시 깔끔한 오프라인 폴백)
         + 무료 OSRM 도보 경로 API (router.project-osrm.org/route/v1/foot/...)
         · 상대가 40m(30~50m) 이상 움직이면 경로 재계산 · 20초(10~30초) 폴링 훅 · 로컬 mock 좌표 시뮬레이션(setPeer)
         · 보조 1탭: 🗺️ Google Maps 열기
     · 위치 권한은 사용자가 📍 위치 공유/내 위치 보내기/지도 보기 를 눌렀을 때만 요청한다 (자동 요청 없음 · 백그라운드 위치 없음)
     · v202 항공 알림 목록(v202FlightAlertList)을 감싸 등록 시 저장된 출발 시각(time)을 함께 넘긴다 (FlightAlertWorker 출발 3시간 전 알림용)
     · 버전 1.0.166 / 366 · 7개 국어 · 라이트/다크 · index.html 무증가 (v347-gems 로더가 불러온다)
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
  var LANGS = ['ko','en','ja','zh','th','vi','es'];

  function normLang(v){
    var l = String(v || '').toLowerCase().split(/[-_]/)[0];
    if(l === 'kr') l = 'ko';
    if(LANGS.indexOf(l) < 0) return 'ko';
    return l;
  }
  function lang(){
    var l = 'ko';
    try{ l = String((typeof window !== 'undefined' && window.JB_LANG) || (typeof document !== 'undefined' && document.documentElement && document.documentElement.lang) || (typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    l = normLang(l);
    if(LANGS.indexOf(l) < 0) l = 'ko';
    return l;
  }
  function L(row){ return row ? String(row[lang()] || row.en || row.ko || '') : ''; }

  var T = {
    sheetTitle:{ko:'📍 위치 공유', en:'📍 Share location', ja:'📍 位置を共有', zh:'📍 共享位置', th:'📍 แชร์ตำแหน่ง', vi:'📍 Chia sẻ vị trí', es:'📍 Compartir ubicación', ru:'📍 Поделиться местоположением'},
    sheetSub:{ko:'위치를 보내면 친구가 지도와 길 안내를 바로 볼 수 있어요', en:'When you send your location, your friend can see the map and directions right away', ja:'位置を送ると友だちが地図と道案内をすぐに見られます', zh:'发送位置后，好友可以立即查看地图和路线', th:'เมื่อส่งตำแหน่งแล้ว เพื่อนจะเห็นแผนที่และเส้นทางได้ทันที', vi:'Khi bạn gửi vị trí, bạn bè sẽ thấy bản đồ và chỉ đường ngay', es:'Al enviar tu ubicación, tu amigo verá el mapa y las indicaciones al instante', ru:'Когда вы отправите свое местоположение, ваш друг сразу увидит карту и маршруты.'},
    sendNow:{ko:'📍 지금 내 위치 보내기', en:'📍 Send my location now', ja:'📍 今の位置を送る', zh:'📍 发送我现在的位置', th:'📍 ส่งตำแหน่งของฉันตอนนี้', vi:'📍 Gửi vị trí hiện tại của tôi', es:'📍 Enviar mi ubicación ahora', ru:'📍Отправьте мое местоположение сейчас'},
    sectionLive:{ko:'⏱ 실시간 위치 공유', en:'⏱ Live location sharing', ja:'⏱ リアルタイム位置共有', zh:'⏱ 实时位置共享', th:'⏱ แชร์ตำแหน่งแบบเรียลไทม์', vi:'⏱ Chia sẻ vị trí trực tiếp', es:'⏱ Ubicación en vivo', ru:'⏱ Совместное использование местоположения в реальном времени'},
    liveNote:{ko:'정한 시간 동안 내 위치를 계속 알려 줘요 · 기본은 꺼져 있고 언제든 중단할 수 있어요', en:'Keeps sharing your location for the time you pick · off by default and you can stop anytime', ja:'選んだ時間だけ位置を共有します · 基本はオフで、いつでも停止できます', zh:'在选定时间内持续共享位置 · 默认关闭，可随时停止', th:'แชร์ตำแหน่งต่อเนื่องตามเวลาที่เลือก · ปิดไว้เป็นค่าเริ่มต้นและหยุดได้ทุกเมื่อ', vi:'Tiếp tục chia sẻ vị trí trong thời gian bạn chọn · mặc định tắt và có thể dừng bất cứ lúc nào', es:'Comparte tu ubicación durante el tiempo que elijas · apagado por defecto y puedes detenerlo cuando quieras', ru:'Продолжает делиться вашим местоположением в течение времени, которое вы выбрали · отключено по умолчанию, и вы можете прекратить это в любое время.'},
    live15:{ko:'15분', en:'15 min', ja:'15分', zh:'15分钟', th:'15 นาที', vi:'15 phút', es:'15 min', ru:'15 мин.'},
    live60:{ko:'1시간', en:'1 hour', ja:'1時間', zh:'1小时', th:'1 ชั่วโมง', vi:'1 giờ', es:'1 hora', ru:'1 час'},
    liveDay:{ko:'오늘 하루', en:'Today', ja:'今日中', zh:'今天内', th:'วันนี้ทั้งวัน', vi:'Hết hôm nay', es:'Todo hoy', ru:'Сегодня'},
    liveOn:{ko:'공유 중', en:'Sharing', ja:'共有中', zh:'共享中', th:'กำลังแชร์', vi:'Đang chia sẻ', es:'Compartiendo', ru:'Совместное использование'},
    liveBanner:{ko:'📍 실시간 위치 공유 중', en:'📍 Sharing live location', ja:'📍 リアルタイム位置共有中', zh:'📍 正在共享实时位置', th:'📍 กำลังแชร์ตำแหน่งแบบเรียลไทม์', vi:'📍 Đang chia sẻ vị trí trực tiếp', es:'📍 Compartiendo ubicación en vivo', ru:'📍 Совместное использование текущего местоположения'},
    liveStarted:{ko:'{t} 동안 실시간 위치 공유를 시작했어요', en:'Live location sharing started for {t}', ja:'{t} の間、リアルタイム位置共有を始めました', zh:'已开始 {t} 实时位置共享', th:'เริ่มแชร์ตำแหน่งแบบเรียลไทม์แล้ว {t}', vi:'Đã bắt đầu chia sẻ vị trí trực tiếp trong {t}', es:'Ubicación en vivo iniciada por {t}', ru:'Передача местоположения в реальном времени началась для {t}'},
    liveEnded:{ko:'실시간 위치 공유가 끝났어요', en:'Live location sharing ended', ja:'リアルタイム位置共有が終了しました', zh:'实时位置共享已结束', th:'สิ้นสุดการแชร์ตำแหน่งแบบเรียลไทม์แล้ว', vi:'Đã kết thúc chia sẻ vị trí trực tiếp', es:'La ubicación en vivo terminó', ru:'Передача местоположения в реальном времени прекращена'},
    liveStopped:{ko:'실시간 위치 공유를 중단했어요', en:'Live location sharing stopped', ja:'リアルタイム位置共有を停止しました', zh:'已停止实时位置共享', th:'หยุดการแชร์ตำแหน่งแบบเรียลไทม์แล้ว', vi:'Đã dừng chia sẻ vị trí trực tiếp', es:'Ubicación en vivo detenida', ru:'Передача местоположения в реальном времени прекращена'},
    liveActive:{ko:'지금 실시간 위치를 공유하고 있어요', en:'You are sharing your live location now', ja:'今、リアルタイム位置を共有しています', zh:'现在正在共享实时位置', th:'คุณกำลังแชร์ตำแหน่งแบบเรียลไทม์อยู่', vi:'Bạn đang chia sẻ vị trí trực tiếp', es:'Estás compartiendo tu ubicación en vivo', ru:'Вы делитесь своим текущим местоположением сейчас'},
    stop:{ko:'중단', en:'Stop', ja:'停止', zh:'停止', th:'หยุด', vi:'Dừng', es:'Detener', ru:'Останавливаться'},
    locating:{ko:'위치를 찾는 중…', en:'Finding your location…', ja:'位置を取得中…', zh:'正在获取位置…', th:'กำลังค้นหาตำแหน่ง…', vi:'Đang tìm vị trí…', es:'Buscando tu ubicación…', ru:'Поиск вашего местоположения…'},
    errDenied:{ko:'위치 권한이 필요해요 · 기기 설정에서 위치 권한을 허용해 주세요', en:'Location permission is needed · please allow location access in settings', ja:'位置情報の権限が必要です · 設定で位置情報を許可してください', zh:'需要位置权限 · 请在设备设置中允许位置访问', th:'ต้องได้รับสิทธิ์ตำแหน่ง · โปรดอนุญาตการเข้าถึงตำแหน่งในการตั้งค่า', vi:'Cần quyền vị trí · hãy cho phép truy cập vị trí trong phần cài đặt', es:'Se necesita permiso de ubicación · permite el acceso a la ubicación en ajustes', ru:'Требуется разрешение на определение местоположения · разрешите доступ к местоположению в настройках'},
    errTimeout:{ko:'위치를 찾지 못했어요 · 밖이나 창가에서 다시 시도해 주세요', en:'Could not find your location · try again near a window or outdoors', ja:'位置を取得できませんでした · 屋外や窓辺でもう一度お試しください', zh:'找不到位置 · 请在室外或窗边重试', th:'ค้นหาตำแหน่งไม่พบ · โปรดลองใหม่ใกล้วินโดว์หรือกลางแจ้ง', vi:'Không tìm thấy vị trí · hãy thử lại gần cửa sổ hoặc ngoài trời', es:'No se encontró tu ubicación · inténtalo de nuevo cerca de una ventana o al aire libre', ru:'Не удалось определить ваше местоположение · попробуйте еще раз возле окна или на улице.'},
    errUnavailable:{ko:'지금은 위치를 가져올 수 없어요 · 잠시 후 다시 시도해 주세요', en:'Location is not available right now · please try again in a moment', ja:'今は位置を取得できません · 少し後でもう一度お試しください', zh:'现在无法获取位置 · 请稍后再试', th:'ตอนนี้ไม่สามารถรับตำแหน่งได้ · โปรดลองอีกครั้งในภายหลัง', vi:'Hiện không thể lấy vị trí · vui lòng thử lại sau giây lát', es:'La ubicación no está disponible ahora · inténtalo de nuevo en un momento', ru:'Местоположение сейчас недоступно · повторите попытку позже.'},
    errUnsupported:{ko:'이 기기에서는 위치 기능을 쓸 수 없어요', en:'Location is not supported on this device', ja:'この端末では位置情報を利用できません', zh:'此设备不支持位置功能', th:'อุปกรณ์นี้ไม่รองรับการระบุตำแหน่ง', vi:'Thiết bị này không hỗ trợ định vị', es:'Este dispositivo no admite ubicación', ru:'Местоположение не поддерживается на этом устройстве.'},
    sent:{ko:'위치를 보냈어요', en:'Location sent', ja:'位置を送りました', zh:'已发送位置', th:'ส่งตำแหน่งแล้ว', vi:'Đã gửi vị trí', es:'Ubicación enviada', ru:'Местоположение отправлено'},
    sendFail:{ko:'위치를 보내지 못했어요', en:'Could not send your location', ja:'位置を送れませんでした', zh:'无法发送位置', th:'ส่งตำแหน่งไม่สำเร็จ', vi:'Không gửi được vị trí', es:'No se pudo enviar la ubicación', ru:'Не удалось отправить ваше местоположение'},
    sharedLoc:{ko:'공유된 위치', en:'Shared location', ja:'共有された位置', zh:'共享的位置', th:'ตำแหน่งที่แชร์', vi:'Vị trí đã chia sẻ', es:'Ubicación compartida', ru:'Общее местоположение'},
    liveTag:{ko:'실시간', en:'Live', ja:'リアルタイム', zh:'实时', th:'เรียลไทม์', vi:'Trực tiếp', es:'En vivo', ru:'Жить'},
    openInMap:{ko:'📍 지도에서 보기', en:'📍 View on map', ja:'📍 地図で見る', zh:'📍 在地图上看', th:'📍 ดูบนแผนที่', vi:'📍 Xem trên bản đồ', es:'📍 Ver en el mapa', ru:'📍Посмотреть на карте'},
    gmapDir:{ko:'🗺️ 길안내 시작', en:'🗺️ Start navigation', ja:'🗺️ ナビを開始', zh:'🗺️ 开始导航', th:'🗺️ เริ่มนำทาง', vi:'🗺️ Bắt đầu chỉ đường', es:'🗺️ Iniciar navegación', ru:'🗺️ Начать навигацию'},
    gmapOpen:{ko:'🗺️ Google Maps 열기', en:'🗺️ Open Google Maps', ja:'🗺️ Google マップを開く', zh:'🗺️ 打开 Google 地图', th:'🗺️ เปิด Google Maps', vi:'🗺️ Mở Google Maps', es:'🗺️ Abrir Google Maps', ru:'🗺️ Откройте Карты Google.'},
    mapTitle:{ko:'📍 길 안내', en:'📍 Directions', ja:'📍 道案内', zh:'📍 路线指引', th:'📍 นำทาง', vi:'📍 Chỉ đường', es:'📍 Indicaciones', ru:'📍Направления'},
    mePin:{ko:'나', en:'Me', ja:'私', zh:'我', th:'ฉัน', vi:'Tôi', es:'Yo', ru:'Мне'},
    peerPin:{ko:'친구', en:'Friend', ja:'友だち', zh:'好友', th:'เพื่อน', vi:'Bạn', es:'Amigo', ru:'Друг'},
    routeLoading:{ko:'경로를 찾는 중…', en:'Finding a route…', ja:'経路を検索中…', zh:'正在查找路线…', th:'กำลังค้นหาเส้นทาง…', vi:'Đang tìm đường…', es:'Buscando una ruta…', ru:'Поиск маршрута…'},
    routeDist:{ko:'{d} · 도보 {m}분', en:'{d} · {m} min walk', ja:'{d} · 徒歩 {m}分', zh:'{d} · 步行 {m}分钟', th:'{d} · เดิน {m} นาที', vi:'{d} · đi bộ {m} phút', es:'{d} · {m} min a pie', ru:'{d} · {m} мин пешком'},
    routeFail:{ko:'경로를 못 찾았어요 · 직선거리로 보여드려요', en:'Could not find a route · showing straight-line distance', ja:'経路が見つかりません · 直線距離で表示します', zh:'找不到路线 · 先显示直线距离', th:'ไม่พบเส้นทาง · แสดงระยะทางเส้นตรงแทน', vi:'Không tìm thấy đường · hiển thị khoảng cách đường thẳng', es:'No se encontró ruta · se muestra la distancia en línea recta', ru:'Не удалось найти маршрут · показано расстояние по прямой'},
    straight:{ko:'직선거리 약 {d}', en:'About {d} straight line', ja:'直線距離 約{d}', zh:'直线距离约 {d}', th:'ระยะทางเส้นตรงประมาณ {d}', vi:'Đường thẳng khoảng {d}', es:'Unos {d} en línea recta', ru:'Около {d} прямой'},
    noPeerLoc:{ko:'아직 친구가 공유한 위치가 없어요', en:'Your friend has not shared a location yet', ja:'まだ友だちが共有した位置はありません', zh:'好友还没有共享位置', th:'เพื่อนยังไม่ได้แชร์ตำแหน่ง', vi:'Bạn của bạn chưa chia sẻ vị trí', es:'Tu amigo aún no ha compartido una ubicación', ru:'Ваш друг еще не поделился местоположением'},
    noPeerHint:{ko:'내 위치를 보내면 친구가 길 안내를 볼 수 있어요', en:'Send your location so your friend can see directions', ja:'自分の位置を送ると友だちが道案内を見られます', zh:'发送你的位置，好友就能看到路线', th:'ส่งตำแหน่งของคุณเพื่อให้เพื่อนเห็นเส้นทาง', vi:'Gửi vị trí của bạn để bạn bè thấy chỉ đường', es:'Envía tu ubicación para que tu amigo vea las indicaciones', ru:'Отправьте свое местоположение, чтобы ваш друг мог видеть маршруты.'},
    viewLoc:{ko:'위치 보기', en:'View location', ja:'位置を見る', zh:'查看位置', th:'ดูตำแหน่ง', vi:'Xem vị trí', es:'Ver ubicación', ru:'Посмотреть местоположение'},
    sendLoc:{ko:'내 위치 보내기', en:'Send my location', ja:'自分の位置を送る', zh:'发送我的位置', th:'ส่งตำแหน่งของฉัน', vi:'Gửi vị trí của tôi', es:'Enviar mi ubicación', ru:'Отправить мое местоположение'},
    close:{ko:'닫기', en:'Close', ja:'閉じる', zh:'关闭', th:'ปิด', vi:'Đóng', es:'Cerrar', ru:'Закрывать'},
    privacy:{ko:'위치는 이 버튼을 눌렀을 때만 가져와요 · 실시간 공유는 시간이 지나면 자동으로 꺼져요', en:'Your location is fetched only when you tap · live sharing turns off automatically when time is up', ja:'位置はボタンを押したときだけ取得します · リアルタイム共有は時間が来ると自動でオフになります', zh:'只有点击按钮时才会获取位置 · 实时共享到期后自动关闭', th:'ระบบจะดึงตำแหน่งเมื่อคุณกดปุ่มเท่านั้น · การแชร์แบบเรียลไทม์จะปิดเองเมื่อครบเวลา', vi:'Vị trí chỉ được lấy khi bạn nhấn · chia sẻ trực tiếp sẽ tự tắt khi hết giờ', es:'Tu ubicación solo se obtiene al pulsar · la ubicación en vivo se apaga sola al terminar el tiempo', ru:'Ваше местоположение определяется только при нажатии · обмен данными в реальном времени автоматически отключается по истечении времени.'},
    tileFallback:{ko:'지도 타일을 불러오지 못했어요 · 오프라인 지도로 표시해요', en:'Map tiles could not load · showing the offline map', ja:'地図タイルを読み込めません · オフライン地図で表示します', zh:'无法加载地图瓦片 · 显示离线地图', th:'โหลดแผนที่ไม่ได้ · แสดงแผนที่ออฟไลน์แทน', vi:'Không tải được bản đồ · hiển thị bản đồ ngoại tuyến', es:'No se pudieron cargar los mapas · se muestra el mapa sin conexión', ru:'Не удалось загрузить фрагменты карты · отображается офлайн-карта'},
    untilAt:{ko:'{t}까지', en:'until {t}', ja:'{t}まで', zh:'至 {t}', th:'ถึง {t}', vi:'đến {t}', es:'hasta {t}', ru:'до {t}'},
    refresh:{ko:'🔄 다시 계산', en:'🔄 Recalculate', ja:'🔄 再計算', zh:'🔄 重新计算', th:'🔄 คำนวณใหม่', vi:'🔄 Tính lại', es:'🔄 Recalcular', ru:'🔄 Пересчитать'}
  };
  function t(k, vars){
    var s = L(T[k] || {}) || k;
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function ch3state(){ try{ return (window.JB_CH3_MESSENGER && window.JB_CH3_MESSENGER.getState) ? window.JB_CH3_MESSENGER.getState() : null; }catch(e){ return null; } }
  function currentRoomId(){ var st = ch3state(); return (st && st.roomId) || ''; }
  function toast(msg){
    try{
      var te = el('ch3Toast');
      if(te){
        te.textContent = String(msg);
        te.classList.add('show');
        try{ clearTimeout(window.__v364ToastT); }catch(e0){}
        window.__v364ToastT = setTimeout(function(){ try{ te.classList.remove('show'); }catch(e1){} }, 2600);
        return;
      }
    }catch(e2){}
    try{ if(window.v215Toast) window.v215Toast(msg); return; }catch(e3){}
    try{ if(window.v234Toast) window.v234Toast(msg); return; }catch(e4){}
    try{ if(window.toast) window.toast(msg); }catch(e5){}
  }
  function refresh(){ try{ if(window.JB_CH3_MESSENGER && typeof window.JB_CH3_MESSENGER.refreshRoom === 'function') window.JB_CH3_MESSENGER.refreshRoom(true); }catch(e){} }

  /* ---------- 저장소 ---------- */
  var LS_LIVE = 'jb364_loc_live_v1';
  var LS_GEO = 'jb364_geo_cache_v1';
  var REROUTE_METERS = 40;     /* 상대가 30~50m 이상 이동하면 경로 재계산 */
  var POLL_MS = 20000;         /* 만남 모드 10~30초 폴링 훅 */
  var TILE_URL = 'https://tile.openstreetmap.org/';
  var OSRM_BASE = 'https://router.project-osrm.org/route/v1/foot/';
  var NOMINATIM = 'https://nominatim.openstreetmap.org/reverse';

  function lsGet(k){ try{ return localStorage.getItem(k); }catch(e){ return null; } }
  function lsSet(k, v){ try{ localStorage.setItem(k, v); return true; }catch(e){ return false; } }
  function lsDel(k){ try{ localStorage.removeItem(k); }catch(e){} }

  function normPt(p){
    if(!p) return null;
    var lat = Number(p.lat != null ? p.lat : p.latitude);
    var lng = Number(p.lng != null ? p.lng : (p.lon != null ? p.lon : p.longitude));
    if(!isFinite(lat) || !isFinite(lng)) return null;
    return { lat:lat, lng:lng };
  }
  function coordKey(lat, lng){ return Number(lat).toFixed(5) + ',' + Number(lng).toFixed(5); }
  function geoCache(){
    var c = null;
    try{ c = JSON.parse(lsGet(LS_GEO) || '{}'); }catch(e){ c = null; }
    return (c && typeof c === 'object') ? c : {};
  }
  function placeOf(loc){
    if(loc && (loc.name || loc.addr)) return { name:String(loc.name || ''), addr:String(loc.addr || '') };
    if(!loc) return { name:'', addr:'' };
    var c = geoCache()[coordKey(loc.lat, loc.lng)];
    if(c) return { name:String(c.name || ''), addr:String(c.addr || '') };
    return { name:'', addr:'' };
  }

  function rawLive(){
    try{
      var raw = lsGet(LS_LIVE); if(!raw) return null;
      var o = JSON.parse(raw);
      if(!o || !o.roomId || !o.until) return null;
      return o;
    }catch(e){ return null; }
  }
  function liveLoad(){
    var o = rawLive();
    if(o && Number(o.until) <= Date.now()){ lsDel(LS_LIVE); return null; }
    return o;
  }
  function liveSave(o){ lsSet(LS_LIVE, JSON.stringify(o)); }
  function liveClear(){ lsDel(LS_LIVE); }

  /* ---------- 거리·시간 ---------- */
  function distanceMeters(a, b){
    a = normPt(a); b = normPt(b);
    if(!a || !b) return NaN;
    var R = 6371000, rad = Math.PI / 180;
    var dLat = (b.lat - a.lat) * rad, dLng = (b.lng - a.lng) * rad;
    var s1 = Math.sin(dLat / 2), s2 = Math.sin(dLng / 2);
    var h = s1 * s1 + Math.cos(a.lat * rad) * Math.cos(b.lat * rad) * s2 * s2;
    return 2 * R * Math.asin(Math.min(1, Math.sqrt(h)));
  }
  function fmtDist(m){
    if(!isFinite(m)) return '';
    if(m < 1000) return Math.max(1, Math.round(m)) + 'm';
    return (m / 1000).toFixed(1) + ' km';
  }
  function fmtLeft(ms){
    var s = Math.max(0, Math.floor(ms / 1000));
    var h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), ss = s % 60;
    function p2(n){ return (n < 10 ? '0' : '') + n; }
    if(h > 0) return h + ':' + p2(m) + ':' + p2(ss);
    return p2(m) + ':' + p2(ss);
  }
  function fmtClock(ms){
    try{
      var d = new Date(ms);
      return (d.getHours() < 10 ? '0' : '') + d.getHours() + ':' + (d.getMinutes() < 10 ? '0' : '') + d.getMinutes();
    }catch(e){ return ''; }
  }
  function endOfToday(){
    var d = new Date();
    d.setHours(23, 59, 59, 999);
    return d.getTime();
  }
  function kindLabel(kind){ return kind === '15' ? t('live15') : (kind === '60' ? t('live60') : t('liveDay')); }
  function kindMs(kind){ return kind === '15' ? 15 * 60000 : (kind === '60' ? 60 * 60000 : endOfToday() - Date.now()); }

  /* ---------- 위치 (사용자가 눌렀을 때만 요청) ---------- */
  function locErrorText(err){
    if(err === 'denied') return t('errDenied');
    if(err === 'timeout') return t('errTimeout');
    if(err === 'unsupported') return t('errUnsupported');
    return t('errUnavailable');
  }
  function getPos(cb){
    var done = false;
    function fin(err, pos){ if(done) return; done = true; try{ cb(err || null, pos || null); }catch(e){} }
    /* 시험·로컬 시뮬레이션용 목 좌표 (자동 요청 없음) */
    try{
      if(window.__jb364GeoMock){
        var mk = window.__jb364GeoMock;
        if(mk.error){ setTimeout(function(){ fin(mk.error, null); }, 0); return; }
        var mp = normPt(mk);
        if(mp){ setTimeout(function(){ fin(null, mp); }, 0); return; }
      }
    }catch(eM){}
    var guard = setTimeout(function(){ fin('timeout', null); }, 11000);
    var g = null;
    try{ g = (typeof navigator !== 'undefined') ? navigator.geolocation : null; }catch(e0){ g = null; }
    if(!g || typeof g.getCurrentPosition !== 'function'){
      clearTimeout(guard);
      fin('unsupported', null);
      return;
    }
    if(g && typeof g.getCurrentPosition === 'function'){
      try{
        g.getCurrentPosition(function(pos){
          clearTimeout(guard);
          var c = pos && pos.coords;
          if(c && isFinite(Number(c.latitude)) && isFinite(Number(c.longitude))) fin(null, { lat:Number(c.latitude), lng:Number(c.longitude) });
          else fin('unavailable', null);
        }, function(err){
          clearTimeout(guard);
          var code = err && (err.code != null ? Number(err.code) : 0);
          if(code === 1) fin('denied', null);
          else if(code === 3) fin('timeout', null);
          else fin('unavailable', null);
        }, { enableHighAccuracy:true, timeout:9000, maximumAge:60000 });
        return;
      }catch(e1){}
    }
    /* 기존 위치 헬퍼(jb169.geolocate) 재사용 — navigator.geolocation 이 없을 때만 */
    try{
      if(window.jb169 && typeof window.jb169.geolocate === 'function'){
        var started = window.jb169.geolocate(function(p){
          clearTimeout(guard);
          var pp = normPt(p);
          if(pp) fin(null, pp); else fin('unavailable', null);
        });
        if(started === false){ clearTimeout(guard); fin('unsupported', null); }
        return;
      }
    }catch(e2){}
    clearTimeout(guard);
    fin('unavailable', null);
  }

  /* 주소·장소명 — 무료 OSM Nominatim (실패해도 카드는 좌표로 그대로 동작) */
  function reverseGeocode(lat, lng, cb){
    var k = coordKey(lat, lng);
    var cache = geoCache();
    if(cache[k]){ cb(cache[k]); return; }
    var done = false;
    function fin(out){ if(done) return; done = true; try{ cb(out || null); }catch(e){} }
    var guard = setTimeout(function(){ fin(null); }, 2600);
    try{
      var url = NOMINATIM + '?format=jsonv2&zoom=18&addressdetails=1&accept-language=' + encodeURIComponent(lang()) +
        '&lat=' + encodeURIComponent(lat) + '&lon=' + encodeURIComponent(lng);
      fetch(url, { headers:{ 'Accept':'application/json' } }).then(function(r){ return r && r.ok ? r.json() : null; }).then(function(j){
        clearTimeout(guard);
        if(!j){ fin(null); return; }
        var a = j.address || {};
        var name = String(j.name || a.tourism || a.amenity || a.shop || a.road || a.neighbourhood || a.suburb || a.city || '').trim();
        var addr = String(j.display_name || '').trim();
        if(addr.length > 90) addr = addr.slice(0, 88) + '…';
        var out = { name:name, addr:addr };
        var c = geoCache(); c[k] = out;
        try{ lsSet(LS_GEO, JSON.stringify(c)); }catch(e1){}
        fin(out);
      }).catch(function(){ clearTimeout(guard); fin(null); });
    }catch(e2){ clearTimeout(guard); fin(null); }
  }

  /* ---------- CSS ---------- */
  function injectCss(){
    try{
      if(el('v364LocCss')) return;
      var st = document.createElement('style'); st.id = 'v364LocCss';
      st.textContent =
        /* 공유 시트 */
        '#v364Loc{position:fixed;inset:0;z-index:99997;display:flex;align-items:flex-end;justify-content:center;background:rgba(10,12,16,.56);box-sizing:border-box;font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        '#v364Loc[hidden]{display:none !important}' +
        '#v364LocCard{width:100%;max-width:440px;max-height:88dvh;overflow-y:auto;border-radius:22px 22px 0 0;box-shadow:0 -12px 44px rgba(0,0,0,.36);background:var(--v364-bg,#FFFFFF);color:var(--v364-text,#111318);--v364-bg:#FFFFFF;--v364-surf:#F6F7F9;--v364-text:#111318;--v364-sub:#474E5C;--v364-mute:#6E7686;--v364-line:#E1E4EA;--v364-line2:#CFD3DB}' +
        'html[data-theme="dark"] #v364LocCard{--v364-bg:#16191F;--v364-surf:#1D212A;--v364-text:#F2F4F8;--v364-sub:#BAC2CF;--v364-mute:#8C95A6;--v364-line:#2A2F3A;--v364-line2:#3B4354}' +
        '#v364LocCard *{box-sizing:border-box;-webkit-tap-highlight-color:transparent}' +
        '.v364s-head{display:flex;align-items:center;gap:8px;padding:13px 14px 9px;border-bottom:1px solid var(--v364-line,#E1E4EA)}' +
        '.v364s-head b{flex:1;min-width:0;font-size:16.5px;font-weight:900;letter-spacing:-.2px;line-height:1.25}' +
        '.v364s-x{flex:none;width:32px;height:32px;border-radius:50%;border:1.5px solid var(--v364-line2,#CFD3DB);background:var(--v364-surf,#F6F7F9);color:var(--v364-text,#111318);font-family:inherit;font-size:14px;font-weight:900;cursor:pointer;padding:0}' +
        '.v364s-body{padding:12px 14px calc(18px + env(safe-area-inset-bottom,0px))}' +
        '.v364s-sub{margin:0 0 11px;font-size:12.5px;line-height:1.45;color:var(--v364-sub,#474E5C);font-weight:600}' +
        '.v364s-primary{width:100%;min-height:48px;border-radius:16px;border:1.5px solid #2B2110;background:#FFD43B;color:#171200;font-family:inherit;font-size:15px;font-weight:900;cursor:pointer;box-shadow:0 2px 0 #2B2110}' +
        '.v364s-note{margin-top:10px;padding:9px 11px;border-radius:12px;border:1px solid #E5B4A8;background:#FFF1EC;color:#9A2B1C;font-size:12.5px;font-weight:700;line-height:1.4}' +
        'html[data-theme="dark"] .v364s-note{border-color:#7A3B33;background:#3A1F1C;color:#FFB4A6}' +
        '.v364s-note[hidden]{display:none !important}' +
        '.v364s-sec{margin:16px 0 8px;font-size:13px;font-weight:900;color:var(--v364-text,#111318)}' +
        '.v364s-opts{display:flex;gap:8px}' +
        '.v364s-opt{flex:1 1 0;min-width:0;min-height:44px;border-radius:14px;border:1.5px solid var(--v364-line2,#CFD3DB);background:var(--v364-surf,#F6F7F9);color:var(--v364-text,#111318);font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;padding:6px 8px}' +
        '.v364s-opt:active{background:#FFE45C;border-color:#2B2110;color:#171200}' +
        '.v364s-status{display:flex;align-items:center;gap:10px;margin-top:14px;padding:10px 12px;border-radius:14px;border:1.5px solid #E3CF92;background:#FFF6CC;color:#3A2E08}' +
        'html[data-theme="dark"] .v364s-status{border-color:#C9A300;background:#3B3413;color:#FFE9A8}' +
        '.v364s-statustxt{flex:1;min-width:0;font-size:12.5px;font-weight:800;line-height:1.35}' +
        '.v364s-stop{flex:none;min-height:34px;padding:0 13px;border-radius:999px;border:1.5px solid #2B2110;background:#FF8A8A;color:#2B0B0B;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        '.v364s-priv{margin:13px 0 0;font-size:11.5px;line-height:1.45;color:var(--v364-mute,#6E7686);font-weight:600}' +
        /* 채팅방 공유 중 배너 */
        '#ch3App .v364-livebanner{flex:none;display:flex;align-items:center;gap:8px;padding:7px 10px;background:#DCFCE7;border-bottom:1px solid #A7E3BE;color:#14532D;font-size:11.5px;font-weight:800}' +
        'html[data-theme="dark"] #ch3App .v364-livebanner{background:#123524;border-bottom-color:#1F5C3C;color:#A7F3C9}' +
        '#ch3App .v364-livebannertxt{flex:1;min-width:0;line-height:1.3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '#ch3App .v364-livebannerbtn{flex:none;height:28px;padding:0 11px;border-radius:999px;border:1.5px solid #14532D;background:#FFFFFF;color:#14532D;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] #ch3App .v364-livebannerbtn{border-color:#A7F3C9;background:#1C2028;color:#A7F3C9}' +
        /* 위치 카드 */
        '#ch3App .v364-loccard{width:236px;max-width:100%;border-radius:16px;border:1.5px solid #B9D1EA;background:linear-gradient(160deg,#F7FBFF,#E8F2FD);padding:10px 11px;box-shadow:0 2px 0 #B9D1EA;color:#12233A}' +
        'html[data-theme="dark"] #ch3App .v364-loccard{border-color:#2F4A68;background:linear-gradient(160deg,#1B2634,#16202C);box-shadow:none;color:#E6F0FA}' +
        '#ch3App .v364-lochead{display:flex;align-items:center;gap:5px;font-size:13px;font-weight:900;line-height:1.3}' +
        '#ch3App .v364-lochead b{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '#ch3App .v364-lochead .v364-loclive{flex:none;padding:2px 6px;border-radius:999px;background:#16A34A;color:#FFFFFF;font-size:9.5px;font-weight:900;letter-spacing:.2px}' +
        '#ch3App .v364-locaddr{margin-top:4px;font-size:11px;font-weight:700;line-height:1.35;color:#3E5A78;word-break:break-word}' +
        'html[data-theme="dark"] #ch3App .v364-locaddr{color:#9FB6CE}' +
        '#ch3App .v364-loccoord{margin-top:3px;font-size:10.5px;font-weight:700;letter-spacing:.1px;color:#5B7592;font-variant-numeric:tabular-nums}' +
        'html[data-theme="dark"] #ch3App .v364-loccoord{color:#7E97B2}' +
        '#ch3App .v364-locbtns{display:flex;flex-direction:column;gap:6px;margin-top:9px}' +
        '#ch3App .v364-locminibtn{width:100%;min-height:34px;padding:0 9px;border-radius:11px;border:1.5px solid #6C93BD;background:#FFFFFF;color:#12233A;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] #ch3App .v364-locminibtn{border-color:#4B6D92;background:#1E2B3B;color:#E6F0FA}' +
        '#ch3App .v364-loclink{display:flex;align-items:center;justify-content:center;min-height:34px;padding:4px 9px;border-radius:11px;border:1.5px solid #2B2110;background:#FFD43B;color:#171200;font-size:11.5px;font-weight:900;text-decoration:none;text-align:center;line-height:1.25}' +
        /* 미니 지도 모달 */
        '#v364Map{position:fixed;inset:0;z-index:99997;display:flex;align-items:center;justify-content:center;padding:10px;box-sizing:border-box;background:rgba(10,12,16,.6);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        '#v364Map[hidden]{display:none !important}' +
        '#v364MapCard{width:100%;max-width:440px;max-height:94dvh;overflow-y:auto;border-radius:22px;box-shadow:0 18px 60px rgba(0,0,0,.44);background:var(--v364-bg,#FFFFFF);color:var(--v364-text,#111318);--v364-bg:#FFFFFF;--v364-surf:#F6F7F9;--v364-text:#111318;--v364-sub:#474E5C;--v364-mute:#6E7686;--v364-line:#E1E4EA;--v364-line2:#CFD3DB}' +
        'html[data-theme="dark"] #v364MapCard{--v364-bg:#16191F;--v364-surf:#1D212A;--v364-text:#F2F4F8;--v364-sub:#BAC2CF;--v364-mute:#8C95A6;--v364-line:#2A2F3A;--v364-line2:#3B4354}' +
        '#v364MapCard *{box-sizing:border-box;-webkit-tap-highlight-color:transparent}' +
        '.v364m-head{display:flex;align-items:center;gap:8px;padding:12px 13px 9px;border-bottom:1px solid var(--v364-line,#E1E4EA)}' +
        '.v364m-head b{flex:1;min-width:0;font-size:16px;font-weight:900;letter-spacing:-.2px}' +
        '.v364m-x{flex:none;width:32px;height:32px;border-radius:50%;border:1.5px solid var(--v364-line2,#CFD3DB);background:var(--v364-surf,#F6F7F9);color:var(--v364-text,#111318);font-family:inherit;font-size:14px;font-weight:900;cursor:pointer;padding:0}' +
        '.v364m-canvas{position:relative;height:256px;margin:11px 12px 0;border-radius:16px;overflow:hidden;border:1.5px solid var(--v364-line,#E1E4EA);background:linear-gradient(135deg,#E6EFE3 0%,#DCE8F4 52%,#E7E4F4 100%)}' +
        'html[data-theme="dark"] .v364m-canvas{border-color:#2A2F3A;background:linear-gradient(135deg,#1B2A22 0%,#1A2634 52%,#262138 100%)}' +
        '.v364m-canvas .v364-tiles{position:absolute;inset:0;overflow:hidden}' +
        '.v364m-canvas .v364-tile{position:absolute;width:256px;height:256px;max-width:none;border:0;pointer-events:none;user-select:none;-webkit-user-drag:none;opacity:.96}' +
        '.v364m-canvas .v364-routesvg{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}' +
        '.v364m-canvas .v364-pin{position:absolute;width:0;height:0;transform:translate(-50%,-100%);pointer-events:none}' +
        '.v364m-canvas .v364-pin i{position:absolute;left:-9px;top:-26px;width:18px;height:18px;border-radius:50% 50% 50% 0;transform:rotate(-45deg);border:2px solid #FFFFFF;box-shadow:0 2px 5px rgba(0,0,0,.35)}' +
        '.v364m-canvas .v364-pin.me i{background:#2563EB}' +
        '.v364m-canvas .v364-pin.peer i{background:#E11D48}' +
        '.v364m-canvas .v364-pin b{position:absolute;left:-30px;top:-46px;width:60px;text-align:center;font-size:10px;font-weight:900;color:#111318;background:rgba(255,255,255,.92);border-radius:999px;padding:1px 4px;line-height:1.3;box-shadow:0 1px 3px rgba(0,0,0,.25);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        'html[data-theme="dark"] .v364m-canvas .v364-pin b{color:#111318}' +
        '.v364m-info{margin:10px 14px 0;min-height:20px;font-size:13px;font-weight:900;color:var(--v364-text,#111318);line-height:1.35;text-align:center}' +
        '.v364m-btns{display:flex;gap:8px;margin:11px 12px 0}' +
        '.v364m-gbtn{flex:1 1 0;display:flex;align-items:center;justify-content:center;min-height:44px;padding:4px 8px;border-radius:14px;border:1.5px solid #2B2110;background:#FFD43B;color:#171200;font-size:13px;font-weight:900;text-decoration:none;text-align:center;line-height:1.25}' +
        '.v364m-rbtn{flex:none;min-height:44px;padding:0 12px;border-radius:14px;border:1.5px solid var(--v364-line2,#CFD3DB);background:var(--v364-surf,#F6F7F9);color:var(--v364-text,#111318);font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        '.v364m-note{margin:10px 14px calc(14px + env(safe-area-inset-bottom,0px));font-size:11px;line-height:1.4;color:var(--v364-mute,#6E7686);font-weight:600}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* ---------- 상태 ---------- */
  var ST = { open:false, roomId:'', busy:false, note:'', map:null, peerMock:null };
  var liveTimer = 0, bannerTimer = 0, mapTimer = 0, routeSeq = 0;

  /* ---------- 공유 시트 ---------- */
  function sheetHtml(){
    var live = liveLoad();
    var active = !!(live && live.roomId === ST.roomId);
    var opts = '<button type="button" class="v364s-opt" data-v364act="live" data-kind="15" id="v364Live15">' + esc(t('live15')) + '</button>' +
      '<button type="button" class="v364s-opt" data-v364act="live" data-kind="60" id="v364Live60">' + esc(t('live60')) + '</button>' +
      '<button type="button" class="v364s-opt" data-v364act="live" data-kind="day" id="v364LiveDay">' + esc(t('liveDay')) + '</button>';
    var livePart;
    if(active){
      livePart = '<div class="v364s-status" id="v364LiveStatus">' +
        '<div class="v364s-statustxt">' + esc(t('liveActive')) + ' · <b>' + esc(t('untilAt', { t: fmtClock(Number(live.until)) })) + '</b></div>' +
        '<button type="button" class="v364s-stop" data-v364act="stop" id="v364LiveStop2">' + esc(t('stop')) + '</button>' +
        '</div>';
    } else {
      livePart = '<div class="v364s-sec">' + esc(t('sectionLive')) + '</div>' +
        '<div class="v364s-opts" id="v364LiveOpts">' + opts + '</div>' +
        '<p class="v364s-priv">' + esc(t('privacy')) + '</p>';
    }
    return '<div id="v364LocCard" role="document">' +
      '<div class="v364s-head"><b id="v364LocTitle">' + esc(t('sheetTitle')) + '</b>' +
      '<button type="button" class="v364s-x" data-v364act="close" id="v364LocClose" aria-label="' + esc(t('close')) + '">✕</button></div>' +
      '<div class="v364s-body">' +
        '<p class="v364s-sub">' + esc(t('sheetSub')) + '</p>' +
        '<button type="button" class="v364s-primary" data-v364act="send" id="v364SendNow">' + esc(t('sendNow')) + '</button>' +
        '<div class="v364s-note" id="v364LocNote"' + (ST.note ? '' : ' hidden') + '>' + esc(ST.note || '') + '</div>' +
        livePart +
      '</div></div>';
  }
  function paintSheet(){
    var m = el('v364Loc');
    if(!m || !ST.open) return;
    m.innerHTML = sheetHtml();
  }
  function ensureSheet(){
    var m = el('v364Loc');
    if(m) return m;
    m = document.createElement('div');
    m.id = 'v364Loc'; m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true'); m.hidden = true;
    document.body.appendChild(m);
    m.addEventListener('click', onSheetClick);
    return m;
  }
  function onSheetClick(ev){
    var node = ev.target && ev.target.closest ? ev.target.closest('[data-v364act]') : null;
    if(node){
      var a = node.getAttribute('data-v364act');
      if(a === 'close'){ closeSheet(); return; }
      if(a === 'send'){ sendNow(); return; }
      if(a === 'live'){ startLive(node.getAttribute('data-kind')); return; }
      if(a === 'stop'){ stopLive(); return; }
      return;
    }
    if(ev.target === el('v364Loc')) closeSheet();
  }
  function openSheet(roomId){
    injectCss();
    ST.roomId = roomId || currentRoomId() || '';
    ST.note = '';
    ST.open = true;
    var m = ensureSheet();
    m.innerHTML = sheetHtml();
    m.hidden = false;
    return true;
  }
  function closeSheet(){
    ST.open = false;
    var m = el('v364Loc'); if(m) m.hidden = true;
  }

  /* ---------- 1탭 내 위치 보내기 ---------- */
  function sendLocation(roomId, loc, extra){
    try{
      var M = window.JB_CH3_MESSENGER;
      if(M && typeof M.sendLocation === 'function') return M.sendLocation(roomId, loc, extra || {});
    }catch(e){}
    return Promise.reject(new Error('no_messenger'));
  }
  function sendNow(){
    var roomId = ST.roomId || currentRoomId();
    if(!roomId || ST.busy) return false;
    ST.busy = true; ST.note = t('locating'); paintSheet();
    getPos(function(err, pos){
      ST.busy = false;
      if(err || !pos){
        var msg = locErrorText(err);
        ST.note = msg; paintSheet(); toast(msg);
        return;
      }
      ST.note = '';
      var loc = { lat:pos.lat, lng:pos.lng, at:Date.now() };
      closeSheet();
      sendLocation(roomId, loc, {}).then(function(res){
        if(res && res.ok) toast(t('sent')); else toast(t('sendFail'));
      }, function(){ toast(t('sendFail')); });
      reverseGeocode(pos.lat, pos.lng, function(g){
        if(g){ try{ refresh(); }catch(e0){} }
      });
    });
    return true;
  }

  /* ---------- 실시간 위치 공유 ---------- */
  function ensureLiveTimers(){
    if(!liveTimer) liveTimer = setInterval(tick, POLL_MS);
    if(!bannerTimer) bannerTimer = setInterval(cheapTick, 1000);
  }
  function clearLiveTimers(){
    if(liveTimer){ clearInterval(liveTimer); liveTimer = 0; }
    if(bannerTimer){ clearInterval(bannerTimer); bannerTimer = 0; }
  }
  function cheapTick(){
    var live = rawLive();
    if(!live){ clearLiveTimers(); return; }
    if(Number(live.until) <= Date.now()){ stopLive(true, true); return; }
    var lf = el('v364LiveLeft');
    if(lf) lf.textContent = fmtLeft(Number(live.until) - Date.now());
  }
  /* v365 (#18-3): 실시간 공유 중단을 워커에 알린다 — POST /rooms/<roomId>/location/stop (실제 워커 모드일 때만 · 실패해도 조용히) */
  function stopLiveRemote(roomId){
    try{
      var b = ''; var tk = '';
      try{ b = String(window.JB_CH3_API_BASE || '').replace(/\/+$/, ''); }catch(e0){}
      try{ tk = window.JB_CH3_SESSION || localStorage.getItem('jb_ch3_session') || localStorage.getItem('jb_ch3_session_v1') || ''; }catch(e1){}
      if(!b || !tk || !roomId || typeof fetch !== 'function') return false;
      var h = { 'Content-Type':'application/json', 'Accept':'application/json', 'Authorization':'Bearer ' + tk };
      try{ if(window.JB_APP_TOKEN) h['X-JB-App-Token'] = window.JB_APP_TOKEN; }catch(e2){}
      fetch(b + '/rooms/' + encodeURIComponent(roomId) + '/location/stop', { method:'POST', headers:h, body:'{}' }).catch(function(){});
      return true;
    }catch(e){ return false; }
  }
  function stopLive(silent, auto){
    var live0 = rawLive();
    var had = !!live0;
    if(had && live0.roomId) stopLiveRemote(live0.roomId);
    liveClear(); clearLiveTimers();
    if(ST.open) paintSheet();
    if(had){
      if(!silent) toast(t('liveStopped')); else if(auto) toast(t('liveEnded'));
      refresh();
    }
    return true;
  }
  function sendLiveLoc(roomId, pos, until, isUpdate){
    sendLocation(roomId, { lat:pos.lat, lng:pos.lng, live:true, until:until, at:Date.now() }, { liveUpdate:!!isUpdate }).then(function(res){
      if(!isUpdate && res && res.ok) toast(t('sent'));
    }, function(){});
  }
  function startLive(kind){
    if(kind !== '15' && kind !== '60' && kind !== 'day') kind = '15';
    var roomId = ST.roomId || currentRoomId();
    if(!roomId || ST.busy) return false;
    if(liveLoad()){ toast(t('liveOn')); return false; }
    ST.busy = true; ST.note = t('locating'); paintSheet();
    getPos(function(err, pos){
      ST.busy = false;
      if(err || !pos){
        var msg = locErrorText(err);
        ST.note = msg; paintSheet(); toast(msg);
        return;
      }
      ST.note = '';
      var now = Date.now();
      var until = now + kindMs(kind);
      var live = { roomId:roomId, kind:kind, startedAt:now, until:until, lastLat:pos.lat, lastLng:pos.lng, lastPosAt:now };
      liveSave(live);
      ensureLiveTimers();
      closeSheet();
      sendLiveLoc(roomId, pos, until, false);
      toast(t('liveStarted', { t:kindLabel(kind) }));
      refresh();
      reverseGeocode(pos.lat, pos.lng, function(g){ if(g){ try{ refresh(); }catch(e0){} } });
    });
    return true;
  }
  /* 20초 폴링 훅 — 실시간 공유 중 내가 40m 이상 움직이면 새 위치를 보낸다 · 만료되면 자동 종료 */
  function tick(){
    var live = rawLive();
    if(!live){ clearLiveTimers(); return false; }
    if(Number(live.until) <= Date.now()){ stopLive(true, true); return false; }
    if(Date.now() - Number(live.lastPosAt || 0) < POLL_MS) return false;
    getPos(function(err, pos){
      var cur = rawLive(); if(!cur) return;
      if(err || !pos) return;
      var last = { lat:Number(cur.lastLat), lng:Number(cur.lastLng) };
      cur.lastPosAt = Date.now();
      if(isFinite(last.lat) && isFinite(last.lng) && distanceMeters(last, pos) < REROUTE_METERS){ liveSave(cur); return; }
      cur.lastLat = pos.lat; cur.lastLng = pos.lng;
      liveSave(cur);
      sendLiveLoc(cur.roomId, pos, Number(cur.until), true);
    });
    return true;
  }
  /* 채팅방 안 공유 중 배너 (ch3-messenger roomHtml 이 호출) */
  function bannerHtml(roomId){
    var live = liveLoad();
    if(!live || live.roomId !== roomId) return '';
    return '<div class="v364-livebanner" id="v364LiveBanner" data-until="' + esc(live.until) + '">' +
      '<span class="v364-livebannertxt">' + esc(t('liveBanner')) + ' · <b id="v364LiveLeft">' + esc(fmtLeft(Number(live.until) - Date.now())) + '</b></span>' +
      '<button type="button" class="v364-livebannerbtn" id="v364LiveStop" data-act="v364LocLiveStop">' + esc(t('stop')) + '</button></div>';
  }
  function liveState(){ return liveLoad(); }

  /* ---------- 위치 카드 (ch3-messenger messageHtml 이 호출) ---------- */
  /* v369: 구글 지도 '길찾기 미리보기'가 아니라 내비게이션 모드로 바로 진입 — 기본 이동수단 자동차(driving) + dir_action=navigate (PIP 축소 가능) */
  function gmapDirUrl(loc){ return 'https://www.google.com/maps/dir/?api=1&destination=' + Number(loc.lat) + ',' + Number(loc.lng) + '&travelmode=driving&dir_action=navigate'; }
  function cardHtml(m, mine){
    var loc = normPt(m && m.location);
    if(!loc) return '<div class="ch3-bubble">📍</div>';
    loc.name = (m.location && m.location.name) || loc.name || '';
    loc.addr = (m.location && m.location.addr) || loc.addr || '';
    var pl = placeOf(loc);
    var title = pl.name || t('sharedLoc');
    var addr = pl.addr || '';
    var coord = Number(loc.lat).toFixed(5) + ', ' + Number(loc.lng).toFixed(5);
    var live = !!(m.location && m.location.live && (!m.location.until || Number(m.location.until) > Date.now()));
    return '<div class="v364-loccard" data-v364-loc="1" data-lat="' + esc(loc.lat) + '" data-lng="' + esc(loc.lng) + '" data-mid="' + esc(m.id || '') + '">' +
      '<div class="v364-lochead">📍<b>' + esc(title) + '</b>' + (live ? '<span class="v364-loclive">' + esc(t('liveTag')) + '</span>' : '') + '</div>' +
      (addr ? '<div class="v364-locaddr">' + esc(addr) + '</div>' : '') +
      '<div class="v364-loccoord">' + esc(coord) + '</div>' +
      '<div class="v364-locbtns">' +
        '<button type="button" class="v364-locminibtn" data-act="v364LocOpenMap" data-mid="' + esc(m.id || '') + '">' + esc(t('openInMap')) + '</button>' +
        '<a class="v364-loclink" href="' + esc(gmapDirUrl(loc)) + '" target="_blank" rel="noopener">' + esc(t('gmapDir')) + '</a>' +
      '</div></div>';
  }

  /* ---------- 거리·경로 (OSRM 도보) ---------- */
  function getRoute(from, to, cb){
    var a = normPt(from), b = normPt(to);
    if(!a || !b){ cb(new Error('bad_points'), null); return; }
    var url = OSRM_BASE + a.lng + ',' + a.lat + ';' + b.lng + ',' + b.lat + '?overview=full&geometries=geojson';
    var done = false;
    function fin(err, route){ if(done) return; done = true; try{ cb(err || null, route || null); }catch(e){} }
    var guard = setTimeout(function(){ fin(new Error('timeout'), null); }, 6000);
    try{
      fetch(url, { headers:{ 'Accept':'application/json' } }).then(function(r){ return r && r.ok ? r.json() : null; }).then(function(j){
        clearTimeout(guard);
        if(!j || !j.routes || !j.routes.length){ fin(new Error('no_route'), null); return; }
        var r0 = j.routes[0];
        var geom = (r0.geometry && r0.geometry.coordinates) || [];
        fin(null, { distance:Number(r0.distance || 0), duration:Number(r0.duration || 0), geometry:geom });
      }).catch(function(e){ clearTimeout(guard); fin(e || new Error('network'), null); });
    }catch(e2){ clearTimeout(guard); fin(e2 || new Error('network'), null); }
  }

  /* ---------- 미니 지도 ---------- */
  function lngToWorldX(lng, z){ return (Number(lng) + 180) / 360 * 256 * Math.pow(2, z); }
  function latToWorldY(lat, z){
    var s = Math.sin(Number(lat) * Math.PI / 180);
    s = Math.min(Math.max(s, -0.9999), 0.9999);
    return (0.5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI)) * 256 * Math.pow(2, z);
  }
  function pickZoom(mine, peer, W, H){
    if(!mine || !peer) return 16;
    var d = distanceMeters(mine, peer);
    if(!isFinite(d)) return 16;
    var lat = (mine.lat + peer.lat) / 2;
    var cos = Math.max(0.1, Math.cos(lat * Math.PI / 180));
    var minPx = Math.max(80, Math.min(W, H) * 0.55);
    var z = Math.log(minPx * 156543.03392 * cos / Math.max(d, 30)) / Math.LN2;
    z = Math.floor(z);
    if(z < 3) z = 3; if(z > 17) z = 17;
    return z;
  }
  function ensureMap(){
    var m = el('v364Map');
    if(m) return m;
    m = document.createElement('div');
    m.id = 'v364Map'; m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true'); m.hidden = true;
    document.body.appendChild(m);
    m.addEventListener('click', onMapClick);
    return m;
  }
  function onMapClick(ev){
    var node = ev.target && ev.target.closest ? ev.target.closest('[data-v364mact]') : null;
    if(node){
      var a = node.getAttribute('data-v364mact');
      if(a === 'close'){ closeMap(); return; }
      if(a === 'refresh'){ computeRoute(); return; }
      return;
    }
    if(ev.target === el('v364Map')) closeMap();
  }
  function paintMapModal(){
    var m = ensureMap(); var s = ST.map;
    if(!s) return;
    var dst = s.peer || s.mine;
    var gurl = dst ? gmapDirUrl(dst) : 'https://www.google.com/maps/';
    m.innerHTML = '<div id="v364MapCard" role="document">' +
      '<div class="v364m-head"><b id="v364MapTitle">' + esc(t('mapTitle')) + '</b>' +
      '<button type="button" class="v364m-x" data-v364mact="close" id="v364MapClose" aria-label="' + esc(t('close')) + '">✕</button></div>' +
      '<div id="v364MapCanvas" class="v364m-canvas" data-v364-map="1"></div>' +
      '<div id="v364MapInfo" class="v364m-info"></div>' +
      '<div class="v364m-btns">' +
        '<a id="v364MapGoogle" class="v364m-gbtn" target="_blank" rel="noopener" href="' + esc(gurl) + '">' + esc(t('gmapOpen')) + '</a>' +
        '<button type="button" class="v364m-rbtn" data-v364mact="refresh" id="v364MapRefresh">' + esc(t('refresh')) + '</button>' +
      '</div>' +
      '<div class="v364m-note" id="v364MapNote">' + esc(t('privacy')) + '</div>' +
    '</div>';
    m.hidden = false;
    paintMapInfo();
    try{ setTimeout(drawMap, 0); }catch(e){}
  }
  function paintMapInfo(){
    var info = el('v364MapInfo'); var s = ST.map;
    if(!info || !s) return;
    var txt = '';
    if(!s.peer) txt = t('noPeerLoc') + ' · ' + t('noPeerHint');
    else if(s.status === 'ok' && s.route) txt = t('routeDist', { d: fmtDist(s.route.distance), m: Math.max(1, Math.round(s.route.duration / 60)) });
    else if(s.status === 'fail') txt = t('routeFail') + (s.mine ? ' · ' + t('straight', { d: fmtDist(distanceMeters(s.mine, s.peer)) }) : '');
    else if(s.status === 'loading' || !s.mine) txt = t('routeLoading');
    else txt = t('routeLoading');
    info.textContent = txt;
    var g = el('v364MapGoogle');
    if(g){ var dst = s.peer || s.mine; if(dst) g.setAttribute('href', gmapDirUrl(dst)); }
  }
  function drawMap(){
    var host = el('v364MapCanvas'); var s = ST.map;
    if(!host || !s) return;
    var W = host.clientWidth || 340, H = host.clientHeight || 256;
    var mine = normPt(s.mine), peer = normPt(s.peer);
    if(!mine && !peer){
      host.innerHTML = '<div style="padding:18px;text-align:center;font-size:12.5px;font-weight:800;color:#6E7686">' + esc(t('noPeerLoc')) + '</div>';
      return;
    }
    var center = (mine && peer) ? { lat:(mine.lat + peer.lat) / 2, lng:(mine.lng + peer.lng) / 2 } : (mine || peer);
    var z = pickZoom(mine, peer, W, H);
    var cx = lngToWorldX(center.lng, z), cy = latToWorldY(center.lat, z);
    var ox = cx - W / 2, oy = cy - H / 2;
    var n = Math.pow(2, z);
    var tx0 = Math.floor(ox / 256), ty0 = Math.floor(oy / 256);
    var tx1 = Math.floor((ox + W) / 256), ty1 = Math.floor((oy + H) / 256);
    var tiles = '';
    for(var tx = tx0; tx <= tx1; tx++){
      for(var ty = ty0; ty <= ty1; ty++){
        if(ty < 0 || ty >= n) continue;
        var wx = ((tx % n) + n) % n;
        tiles += '<img class="v364-tile" data-v364-tile="1" alt="" src="' + TILE_URL + z + '/' + wx + '/' + ty + '.png" style="left:' + Math.round(tx * 256 - ox) + 'px;top:' + Math.round(ty * 256 - oy) + 'px">';
      }
    }
    function px(p){ return { x: lngToWorldX(p.lng, z) - ox, y: latToWorldY(p.lat, z) - oy }; }
    var svg = '<svg class="v364-routesvg" width="' + W + '" height="' + H + '" viewBox="0 0 ' + W + ' ' + H + '" preserveAspectRatio="none">';
    var geom = s.route && s.route.geometry;
    if(geom && geom.length > 1){
      var pts = [];
      for(var k = 0; k < geom.length; k++){
        var gx = lngToWorldX(geom[k][0], z) - ox, gy = latToWorldY(geom[k][1], z) - oy;
        if(isFinite(gx) && isFinite(gy)) pts.push(gx.toFixed(1) + ',' + gy.toFixed(1));
      }
      if(pts.length > 1) svg += '<polyline class="v364-route-line" points="' + pts.join(' ') + '" fill="none" stroke="#2563EB" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>';
    } else if(mine && peer){
      var a = px(mine), b = px(peer);
      svg += '<line class="v364-route-fallback" x1="' + a.x.toFixed(1) + '" y1="' + a.y.toFixed(1) + '" x2="' + b.x.toFixed(1) + '" y2="' + b.y.toFixed(1) + '" stroke="#2563EB" stroke-width="3" stroke-dasharray="6 5" stroke-linecap="round"/>';
    }
    svg += '</svg>';
    function pin(cls, label, p){
      if(!p) return '';
      var q = px(p);
      if(q.x < -120 || q.x > W + 120 || q.y < -120 || q.y > H + 120) return '';
      return '<div class="v364-pin ' + cls + '" data-v364-pin="' + cls + '" style="left:' + q.x.toFixed(1) + 'px;top:' + q.y.toFixed(1) + 'px"><i></i><b>' + esc(label) + '</b></div>';
    }
    host.innerHTML = '<div class="v364-tiles">' + tiles + '</div>' + svg + pin('me', t('mePin'), mine) + pin('peer', t('peerPin'), peer);
    try{
      var imgs = host.querySelectorAll('img[data-v364-tile]');
      var broken = 0;
      for(var ii = 0; ii < imgs.length; ii++){
        imgs[ii].addEventListener('error', function(){
          this.style.display = 'none';
          broken++;
          if(broken >= imgs.length) host.setAttribute('data-v364-offline', '1');
        });
      }
    }catch(e0){}
  }
  function computeRoute(){
    var s = ST.map;
    if(!s || !s.open) return false;
    if(!s.mine || !s.peer){ s.status = 'idle'; paintMapInfo(); drawMap(); return false; }
    var seq = ++routeSeq;
    s.status = 'loading'; paintMapInfo();
    getRoute(s.mine, s.peer, function(err, route){
      var cur = ST.map;
      if(seq !== routeSeq || !cur || !cur.open) return;
      if(err || !route){ cur.status = 'fail'; cur.route = null; }
      else { cur.status = 'ok'; cur.route = route; cur.lastRoutePeer = { lat:cur.peer.lat, lng:cur.peer.lng }; }
      paintMapInfo(); drawMap();
    });
    return true;
  }
  function getPeer(roomId){
    var pm = normPt(ST.peerMock);
    if(pm){ pm.name = (ST.peerMock && ST.peerMock.name) || ''; return pm; }
    var st = ch3state(); var ms = (st && st.messages) || [];
    for(var i = ms.length - 1; i >= 0; i--){
      var x = ms[i];
      if(x && x.type === 'location' && x.location && x.from !== 'me' && (x.roomId === roomId || !roomId)){
        var p = normPt(x.location); if(p){ p.name = x.location.name || ''; return p; }
      }
    }
    return null;
  }
  function setPeer(roomId, peer){
    var p = normPt(peer); if(!p) return false;
    ST.peerMock = { lat:p.lat, lng:p.lng, name:(peer && peer.name) || '' };
    var s = ST.map;
    if(s && s.open){
      if(s.peer && s.mine) return maybeReroute(ST.peerMock);
      s.peer = { lat:p.lat, lng:p.lng, name:ST.peerMock.name };
      paintMapModal();
      if(s.mine) computeRoute();
      return true;
    }
    return true;
  }
  /* 상대가 30~50m(40m) 이상 움직였을 때만 경로를 다시 계산한다 */
  function maybeReroute(peer){
    var s = ST.map;
    if(!s || !s.open) return false;
    var p = normPt(peer); if(!p) return false;
    var last = s.lastRoutePeer;
    var sinceRoute = last ? distanceMeters(last, p) : Infinity;
    s.peer = { lat:p.lat, lng:p.lng, name:(peer && peer.name) || (s.peer && s.peer.name) || '' };
    if(s.mine && (!s.route || !last || sinceRoute >= REROUTE_METERS)){
      computeRoute();
      return true;
    }
    paintMapInfo(); drawMap();
    return false;
  }
  /* v365 (#18-5): 20초 폴링을 GET /rooms/<roomId>/location/live 경량 조회로 — 실제 워커 모드일 때만 (목 모드·목표 토큰 없음이면 기존 getPeer 그대로) */
  function livePeerFetch(roomId, cb){
    try{
      var b = String(window.JB_CH3_API_BASE || '').replace(/\/+$/, '');
      var tk = window.JB_CH3_SESSION || localStorage.getItem('jb_ch3_session') || localStorage.getItem('jb_ch3_session_v1') || '';
      if(!b || !tk || !roomId || typeof fetch !== 'function' || ST.peerMock) return false;
      var h = { 'Accept':'application/json', 'Authorization':'Bearer ' + tk };
      try{ if(window.JB_APP_TOKEN) h['X-JB-App-Token'] = window.JB_APP_TOKEN; }catch(e2){}
      fetch(b + '/rooms/' + encodeURIComponent(roomId) + '/location/live', { method:'GET', headers:h }).then(function(r){ return r && r.ok ? r.json() : null; }).then(function(j){
        if(!j || j.ok === false) return;
        var it = j.location || j.live || (j.items && j.items[0]) || j;
        var la = Number(it && (it.lat != null ? it.lat : it.latitude)); var ln = Number(it && (it.lng != null ? it.lng : it.longitude));
        if(isFinite(la) && isFinite(ln) && (la !== 0 || ln !== 0)) cb({ lat:la, lng:ln, name:it.name || it.addr || '' });
      }).catch(function(){});
      return true;
    }catch(e){ return false; }
  }
  /* 만남 모드 20초 폴링 훅 — 상대 위치가 바뀌었으면 재계산 판단 */
  function tickMap(){
    var s = ST.map;
    if(!s || !s.open) return false;
    if(livePeerFetch(s.roomId, function(p){ var cur = ST.map; if(cur && cur.open) maybeReroute(p); })){
      var p0 = getPeer(s.roomId);
      if(p0 && (!s.peer || distanceMeters(s.peer, p0) >= 10)) return maybeReroute(p0);
      return false;
    }
    var p = getPeer(s.roomId);
    if(!p) return false;
    if(s.peer && distanceMeters(s.peer, p) < 10) return false;
    return maybeReroute(p);
  }
  function startMapPoll(){
    if(mapTimer) clearInterval(mapTimer);
    mapTimer = setInterval(tickMap, POLL_MS);
  }
  function stopMapPoll(){ if(mapTimer){ clearInterval(mapTimer); mapTimer = 0; } }

  function openMap(opts){
    injectCss();
    opts = opts || {};
    ST.map = {
      open:true, roomId:opts.roomId || currentRoomId() || '',
      mine:normPt(opts.mine), peer:normPt(opts.peer),
      status:'idle', route:null, lastRoutePeer:null, name:opts.name || ''
    };
    if(ST.map.peer && opts.peer && opts.peer.name) ST.map.peer.name = opts.peer.name;
    paintMapModal();
    startMapPoll();
    if(ST.map.mine && ST.map.peer) computeRoute();
    else if(ST.map.peer && !ST.map.mine){
      /* 내 위치를 모르면 한 번 가져와 경로를 계산한다 (사용자가 지도를 눌렀을 때만) */
      getPos(function(err, pos){
        var s = ST.map; if(!s || !s.open || err || !pos) return;
        s.mine = pos; paintMapModal(); computeRoute();
      });
    }
    return true;
  }
  function closeMap(){
    ST.map = null; stopMapPoll();
    var m = el('v364Map'); if(m) m.hidden = true;
  }
  function openMapForMessage(mid){
    var st = ch3state(); var ms = (st && st.messages) || [];
    var msg = null;
    for(var i = 0; i < ms.length; i++) if(ms[i] && ms[i].id === mid){ msg = ms[i]; break; }
    if(!msg || !msg.location) return false;
    var loc = normPt(msg.location); if(!loc) return false;
    var mine = null, peer = null;
    if(msg.from === 'me'){
      mine = loc;
      peer = getPeer(msg.roomId || (st && st.roomId));
    } else {
      peer = { lat:loc.lat, lng:loc.lng, name:(msg.location && msg.location.name) || msg.fromName || '' };
      for(var j = ms.length - 1; j >= 0; j--){
        if(ms[j] && ms[j].type === 'location' && ms[j].from === 'me' && ms[j].location){ mine = normPt(ms[j].location); break; }
      }
    }
    return openMap({ roomId:msg.roomId || (st && st.roomId) || '', mine:mine, peer:peer, name:(peer && peer.name) || '' });
  }

  /* ---------- 친구 프로필 시트에서 ---------- */
  var friendUid = '';
  function findDmRoom(uid){
    var st = ch3state(); var rooms = (st && st.rooms) || [];
    for(var i = 0; i < rooms.length; i++){
      var r = rooms[i];
      if(r && r.type === 'dm' && r.peer && r.peer.userId === uid) return r.roomId;
    }
    return '';
  }
  function closeCh3Sheet(){
    try{ if(window.JB_CH3_MESSENGER && typeof window.JB_CH3_MESSENGER.closeSheet === 'function') window.JB_CH3_MESSENGER.closeSheet(); }catch(e){}
  }
  function viewFriend(uid){
    if(!uid) return false;
    closeCh3Sheet();
    var go = function(roomId){
      if(!roomId) return;
      var openMapInRoom = function(){
        var st = ch3state(); var ms = (st && st.messages) || [];
        var peer = null, mine = null;
        for(var i = ms.length - 1; i >= 0; i--){
          if(ms[i] && ms[i].type === 'location' && ms[i].location && ms[i].from !== 'me'){
            var pp = normPt(ms[i].location);
            if(pp){ pp.name = ms[i].location.name || ''; peer = pp; break; }
          }
        }
        if(!peer){
          for(var j = ms.length - 1; j >= 0; j--){
            if(ms[j] && ms[j].type === 'location' && ms[j].location && ms[j].from === 'me'){ mine = normPt(ms[j].location); break; }
          }
        }
        openMap({ roomId:roomId, mine:mine, peer:peer, name:(peer && peer.name) || '' });
      };
      try{
        var p = window.JB_CH3_MESSENGER.openRoomById(roomId);
        if(p && p.then) p.then(openMapInRoom, openMapInRoom); else openMapInRoom();
      }catch(e){ openMapInRoom(); }
    };
    var rid = findDmRoom(uid);
    if(rid){ go(rid); return true; }
    try{
      var q = window.JB_CH3_MESSENGER.openDmWith(uid);
      if(q && q.then) q.then(function(){ var st2 = ch3state(); go((st2 && st2.roomId) || ''); });
    }catch(e2){}
    return true;
  }
  function sendToFriend(uid){
    if(!uid) return false;
    closeCh3Sheet();
    var thenOpen = function(roomId){ if(roomId) setTimeout(function(){ openSheet(roomId); }, 280); };
    var rid = findDmRoom(uid);
    if(rid){
      try{
        var p = window.JB_CH3_MESSENGER.openRoomById(rid);
        if(p && p.then) p.then(function(){ thenOpen(rid); }, function(){ thenOpen(rid); }); else thenOpen(rid);
      }catch(e){ thenOpen(rid); }
      return true;
    }
    try{
      var q = window.JB_CH3_MESSENGER.openDmWith(uid);
      if(q && q.then) q.then(function(){ var st2 = ch3state(); thenOpen((st2 && st2.roomId) || ''); });
    }catch(e2){}
    return true;
  }

  /* ---------- afterRender (ch3-messenger render 끝) ---------- */
  function afterRender(){
    try{ injectCss(); }catch(e0){}
    try{
      var live = rawLive();
      if(live && Number(live.until) <= Date.now()){ stopLive(true, true); return; }
      if(live) ensureLiveTimers(); else clearLiveTimers();
      var lf = el('v364LiveLeft');
      if(lf && live) lf.textContent = fmtLeft(Number(live.until) - Date.now());
    }catch(e1){}
  }

  /* ---------- v202 항공 알림 목록에 등록 시 저장된 출발 시각(time)을 함께 넘긴다 ---------- */
  function wrapFlightAlerts(){
    try{
      if(typeof window.v202FlightAlertList !== 'function' || window.v202FlightAlertList.__v364wrap) return false;
      var orig = window.v202FlightAlertList;
      var wrapped = function(){
        var list = orig.apply(this, arguments) || [];
        try{
          var tk = (window.jb179 && typeof window.jb179.tickets === 'function') ? (window.jb179.tickets() || {}) : {};
          var cands = [tk.outbound, tk.ret];
          for(var i = 0; i < list.length; i++){
            var it = list[i]; if(!it || !it.flight) continue;
            var fl = String(it.flight).toUpperCase();
            for(var c = 0; c < cands.length; c++){
              var cd = cands[c];
              if(!cd || !cd.flight) continue;
              if(String(cd.flight).toUpperCase() !== fl) continue;
              if(it.date && cd.date && String(cd.date) !== String(it.date)) continue;
              var tm = String(cd.time || cd.depTime || cd.scheduled || '').trim();
              if(tm) it.time = tm;
              if(cd.from && !it.from) it.from = cd.from;
              if(cd.to && !it.to) it.to = cd.to;
              break;
            }
          }
        }catch(e1){}
        return list;
      };
      wrapped.__v364wrap = true;
      window.v202FlightAlertList = wrapped;
      try{ if(typeof window.v202SyncFlightAlerts === 'function') window.v202SyncFlightAlerts(); }catch(e2){}
      return true;
    }catch(e){ return false; }
  }

  /* ---------- 앱 언어를 네이티브(SharedPreferences jb_ai_prefs)에도 적어 둔다 — 출발 3시간 전 알림 문구 언어용 ---------- */
  function syncLangPref(){
    try{
      var l = lang();
      var B = window.AndroidBridge;
      if(B && typeof B.savePref === 'function') B.savePref('ui_lang_v1', l);
    }catch(e){}
  }

  /* ---------- 초기화 ---------- */
  function init(){
    try{ injectCss(); }catch(e0){}
    try{ wrapFlightAlerts(); }catch(e1){}
    try{ syncLangPref(); }catch(e2){}
    try{
      document.addEventListener('keydown', function(ev){
        try{
          if(ev && (ev.key === 'Escape' || ev.keyCode === 27)){
            if(ST.open) closeSheet();
            if(ST.map && ST.map.open) closeMap();
          }
        }catch(e0){}
      });
    }catch(e3){}
    try{
      document.addEventListener('change', function(ev){
        if(ev && ev.target && ev.target.id === 'uiLangSel') setTimeout(syncLangPref, 500);
      }, true);
    }catch(e4){}
    try{ if(liveLoad()) ensureLiveTimers(); }catch(e5){}
    try{ setTimeout(function(){ try{ wrapFlightAlerts(); syncLangPref(); }catch(e6){} }, 3000); }catch(e7){}
  }

  try{
    if(typeof window !== 'undefined'){
      window.jb364Loc = {
        version: VERSION, T: T, t: t,
        openSheet: openSheet, closeSheet: closeSheet, isOpen: function(){ return ST.open; },
        sendNow: sendNow, startLive: startLive, stopLive: stopLive, liveState: liveState,
        cardHtml: cardHtml, bannerHtml: bannerHtml, afterRender: afterRender,
        openMap: openMap, closeMap: closeMap, openMapForMessage: openMapForMessage,
        viewFriend: viewFriend, sendToFriend: sendToFriend,
        getRoute: getRoute, distanceMeters: distanceMeters, maybeReroute: maybeReroute,
        setPeer: setPeer, getPeer: getPeer, tick: tick, tickMap: tickMap,
        stopLiveRemote: stopLiveRemote, livePeerFetch: livePeerFetch,
        computeRoute: computeRoute, mapState: function(){ return ST.map; },
        geoCache: geoCache, reverseGeocode: reverseGeocode,
        wrapFlightAlerts: wrapFlightAlerts, syncLangPref: syncLangPref,
        REROUTE_METERS: REROUTE_METERS, POLL_MS: POLL_MS,
        _state: function(){ return ST; }
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
