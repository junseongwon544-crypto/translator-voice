/* =====================================================================
   v349 P0 묶음 — index.html 무증가 모듈 (modules/v349-fixes.js)
     ① 출시 요금제 최종안 UI (7개 국어) — PRO 1개월 3,900원(정가 4,900) ·
        PRO 1년 19,900원(정가 25,000) · 프리미엄 1년 28,000원(정가 35,000)+AI 통화 2시간 티켓 ·
        충전 티켓 30분 정가 1,000원 → 오픈 50% 500원 / 60분 정가 1,900원 → 오픈 50% 950원 · PRO 연간 36시간 · 프리미엄 연간 60시간+AI 통화 2시간 티켓 · 평생권 폐지 · 무료=0원 내장 STT + 자동 대화 10회 맛보기
     ② 무료 등급 등급 동기화 — AndroidBridge.setTier('free') 로 네이티브 startDeepgram(과금) 차단
        (메인 마이크 버튼 라우팅은 modules/v318-stereo-tier.js BLOCK_IDS · pointerdown 가드)
     ③ ⚙️ 설정(#setModal) 안에 버전 글씨(#v349SetVer)를 채운다 — 7회 탭 테스트 패널 입구
     ④ 운영자 모드 X-JB-Admin-Key 마스킹 — 콘솔 로그·토스트에 키 값이 그대로 찍히지 않게
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko','en','ja','zh','th','vi','es'];
  function lang(){
    var l = 'ko';
    try{ l = String((typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function L(row){ return row ? String(row[lang()] || row.en || row.ko || '') : ''; }

  /* ---------- ① 출시 요금제 최종안 — 7개 국어 ---------- */
  var V349_T = {
    planHead:{ko:'요금제 고르기', en:'Choose a plan', ja:'料金プランを選ぶ', zh:'选择套餐', th:'เลือกแพ็กเกจ', vi:'Chọn gói', es:'Elige un plan', ru:'Выберите план'},
    m1Name:{ko:'PRO 1개월', en:'PRO 1 month', ja:'PRO 1か月', zh:'PRO 1 个月', th:'PRO 1 เดือน', vi:'PRO 1 tháng', es:'PRO 1 mes', ru:'ПРО 1 месяц'},
    m1Price:{ko:'3,900원', en:'₩3,900', ja:'3,900ウォン', zh:'3,900 韩元', th:'3,900 วอน', vi:'3.900 won', es:'3.900 wones', ru:'₩3900'},
    m1Term:{ko:'정가 4,900원 · 1개월', en:'Regular ₩4,900 · 1 month', ja:'定価 4,900ウォン · 1か月', zh:'原价 4,900 韩元 · 1 个月', th:'ราคาปกติ 4,900 วอน · 1 เดือน', vi:'Giá gốc 4.900 won · 1 tháng', es:'Precio normal 4.900 wones · 1 mes', ru:'Обычный ₩4,900 · 1 месяц'},
    y1Name:{ko:'PRO 1년', en:'PRO 1 year', ja:'PRO 1年', zh:'PRO 1 年', th:'PRO 1 ปี', vi:'PRO 1 năm', es:'PRO 1 año', ru:'ПРО 1 год'},
    y1Price:{ko:'19,900원', en:'₩19,900', ja:'19,900ウォン', zh:'19,900 韩元', th:'19,900 วอน', vi:'19.900 won', es:'19.900 wones', ru:'19 900 вон'},
    y1Term:{ko:'정가 25,000원 · 연간 36시간', en:'Regular ₩25,000 · 36 hours a year', ja:'定価 25,000ウォン · 年間36時間', zh:'原价 25,000 韩元 · 每年 36 小时', th:'ราคาปกติ 25,000 วอน · 36 ชั่วโมง/ปี', vi:'Giá gốc 25.000 won · 36 giờ/năm', es:'Precio normal 25.000 wones · 36 horas al año', ru:'Обычный ₩25,000 · 36 часов в год'},
    y1Badge:{ko:'추천', en:'Recommended', ja:'おすすめ', zh:'推荐', th:'แนะนำ', vi:'Đề xuất', es:'Recomendado', ru:'Рекомендуется'},
    p1Name:{ko:'프리미엄 1년', en:'Premium 1 year', ja:'プレミアム1年', zh:'高级版 1 年', th:'พรีเมียม 1 ปี', vi:'Cao cấp 1 năm', es:'Premium 1 año', ru:'Премиум 1 год'},
    p1Price:{ko:'28,000원', en:'₩28,000', ja:'28,000ウォン', zh:'28,000 韩元', th:'28,000 วอน', vi:'28.000 won', es:'28.000 wones', ru:'₩28,000'},
    p1Term:{ko:'정가 35,000원 · 연간 60시간 · AI 통화 2시간 티켓', en:'Regular ₩35,000 · 60 hours a year · 2-hour AI call ticket', ja:'定価 35,000ウォン · 年間60時間 · AI通話2時間チケット', zh:'原价 35,000 韩元 · 每年 60 小时 · 2 小时 AI 通话券', th:'ราคาปกติ 35,000 วอน · 60 ชั่วโมง/ปี · ตั๋วโทร AI 2 ชั่วโมง', vi:'Giá gốc 35.000 won · 60 giờ/năm · vé gọi AI 2 giờ', es:'Precio normal 35.000 wones · 60 horas al año · bono de llamada AI de 2 horas', ru:'Обычный 35 000 вон · 60 часов в год · 2-часовой билет на вызов AI'},
    sel:{ko:'✓ 선택됨', en:'✓ Selected', ja:'✓ 選択中', zh:'✓ 已选择', th:'✓ เลือกแล้ว', vi:'✓ Đã chọn', es:'✓ Seleccionado', ru:'✓ Выбрано'},
    charge: { ko: '☎️ 충전 티켓 · 30분 정가 1,000원 → 오픈 50% 500원 / 60분 정가 1,900원 → 오픈 50% 950원', en: '☎️ Recharge tickets · 30 min reg. ₩1,000 → 50% off ₩500 / 60 min reg. ₩1,900 → 50% off ₩950', ja: '☎️ チャージ券 · 30分 定価1,000ウォン → オープン50%オフ 500ウォン / 60分 定価1,900ウォン → オープン50%オフ 950ウォン', zh: '☎️ 充值券 · 30 分钟 原价 1,000 韩元 → 开业 5 折 500 韩元 / 60 分钟 原价 1,900 韩元 → 开业 5 折 950 韩元', th: '☎️ ตั๋วเติมเวลา · 30 นาที ราคาปกติ 1,000 วอน → โปรเปิดตัว 50% 500 วอน / 60 นาที ราคาปกติ 1,900 วอน → โปรเปิดตัว 50% 950 วอน', vi: '☎️ Vé nạp thêm · 30 phút giá gốc 1.000 won → giảm 50% khai trương 500 won / 60 phút giá gốc 1.900 won → giảm 50% khai trương 950 won', es: '☎️ Bonos de recarga · 30 min precio normal 1.000 wones → 50 % dscto. apertura 500 wones / 60 min precio normal 1.900 wones → 50 % dscto. apertura 950 wones', ru:'☎️ Билеты пополнения · 30 мин рег. 1000 ₩ → скидка 50% 500 ₩ / 60 мин зарег. 1900 ₩ → скидка 50% 950 ₩' },
    free:{ko:'🆓 무료 · 0원 내장 STT + 자동 대화 10회 맛보기', en:'🆓 Free · built-in STT at ₩0 + 10 trial auto-dialog turns', ja:'🆓 無料 · 0円内蔵STT + 自動会話10回お試し', zh:'🆓 免费 · 0 元内置 STT + 自动对话 10 次体验', th:'🆓 ฟรี · STT ในเครื่อง 0 วอน + ลองคุยอัตโนมัติ 10 ครั้ง', vi:'🆓 Miễn phí · STT sẵn có 0 won + dùng thử tự động 10 lượt', es:'🆓 Gratis · STT integrado por 0 wones + 10 turnos de prueba de diálogo automático', ru:'🆓 Бесплатно · встроенный STT за ₩0 + 10 пробных поворотов автодиалога'},
    /* v350 — Pro 창의 레거시 미번역 요소 5개 (비한국어 한글 잔존 0) */
    proUnlock:{ko:'💎 Pro 잠금 해제 안내', en:'💎 How to unlock Pro', ja:'💎 Pro のロック解除案内', zh:'💎 Pro 解锁说明', th:'💎 วิธีปลดล็อก Pro', vi:'💎 Hướng dẫn mở khóa Pro', es:'💎 Cómo desbloquear Pro', ru:'💎 Как разблокировать Pro'},
    proNoteP:{ko:'웹 버전은 인터넷이 필요하지만, Pro 앱을 받으면 해외 유심이 없거나 비행기 안에서도 바로 통역할 수 있어요. 여행 비서는 Pro 가 아니라 무료 AI 키(Gemini 등)를 넣으면 내 키로 써요 (첫 3일은 무료 AI 체험으로 자동 연결돼요).',
      en:'The web version needs the internet, but with the Pro app you can translate right away even without a foreign SIM or on a plane. The travel assistant is not part of Pro: add a free AI key (Gemini, etc.) to use it with your own key (the first 3 days connect automatically as a free AI trial).',
      ja:'ウェブ版はインターネットが必要ですが、Pro アプリを入れれば海外SIMがなくても飛行機の中でもすぐに通訳できます。旅行アシスタントは Pro ではなく、無料のAIキー（Gemini など）を入れれば自分のキーで使えます（最初の3日間は無料AI体験として自動接続されます）。',
      zh:'网页版需要联网，但安装 Pro 应用后，即使没有当地 SIM 卡或在飞机上也能立即翻译。旅行助手不属于 Pro，输入免费的 AI 密钥（Gemini 等）即可用我的密钥使用（前 3 天会自动连接免费 AI 体验）。',
      th:'เวอร์ชันเว็บต้องใช้อินเทอร์เน็ต แต่ถ้าใช้แอป Pro จะแปลได้ทันทีแม้ไม่มีซิมต่างประเทศหรืออยู่บนเครื่องบิน ผู้ช่วยท่องเที่ยวไม่ใช่ Pro แค่ใส่คีย์ AI ฟรี (Gemini ฯลฯ) ก็ใช้ด้วยคีย์ของคุณเองได้ (3 วันแรกเชื่อมต่ออัตโนมัติเป็นการทดลองใช้ AI ฟรี)',
      vi:'Bản web cần internet, nhưng với ứng dụng Pro bạn có thể dịch ngay cả khi không có SIM nước ngoài hoặc đang ở trên máy bay. Trợ lý du lịch không thuộc Pro — chỉ cần nhập khóa AI miễn phí (Gemini, v.v.) để dùng bằng khóa của riêng bạn (3 ngày đầu tự động kết nối như bản dùng thử AI miễn phí).',
      es:'La versión web necesita internet, pero con la app Pro puedes traducir al instante aunque no tengas SIM local o estés en el avión. El asistente de viaje no es parte de Pro: solo añade una clave de IA gratis (Gemini, etc.) para usarlo con tu propia clave (los primeros 3 días se conecta automáticamente como prueba gratis de IA).', ru:'Веб-версии нужен интернет, но с приложением Pro вы можете сразу переводить даже без зарубежной SIM-карты или в самолете. Помощник по путешествиям не является частью Pro: добавьте бесплатный ключ AI (Gemini и т. д.), чтобы использовать его со своим собственным ключом (первые 3 дня подключаются автоматически в качестве бесплатной пробной версии AI).'},
    proDl:{ko:'📥 오프라인 앱 다운로드 (Android)', en:'📥 Download the offline app (Android)', ja:'📥 オフラインアプリをダウンロード (Android)', zh:'📥 下载离线应用 (Android)', th:'📥 ดาวน์โหลดแอปออฟไลน์ (Android)', vi:'📥 Tải ứng dụng ngoại tuyến (Android)', es:'📥 Descargar la app sin conexión (Android)', ru:'📥 Загрузите автономное приложение (Android)'},
    proPreview:{ko:'👀 여행 비서 미리보기 (무료 AI 키로 동작)', en:'👀 Preview the travel assistant (works with a free AI key)', ja:'👀 旅行アシスタントをプレビュー（無料AIキーで動作）', zh:'👀 预览旅行助手（使用免费 AI 密钥运行）', th:'👀 ดูตัวอย่างผู้ช่วยท่องเที่ยว (ใช้ได้ด้วยคีย์ AI ฟรี)', vi:'👀 Xem trước trợ lý du lịch (dùng với khóa AI miễn phí)', es:'👀 Vista previa del asistente de viaje (funciona con una clave de IA gratis)', ru:'👀 Предварительный просмотр помощника по путешествиям (работает с бесплатным ключом AI)'},
    proClose:{ko:'닫기', en:'Close', ja:'閉じる', zh:'关闭', th:'ปิด', vi:'Đóng', es:'Cerrar', ru:'Закрывать'},
    verFallback:{ko:'June bee Version 1.0.226', en:'June bee Version 1.0.226', ja:'June bee Version 1.0.226', zh:'June bee Version 1.0.226', th:'June bee Version 1.0.226', vi:'June bee Version 1.0.226', es:'June bee Version 1.0.226', ru:'June bee Версия 1.0.226'}
  };
  function t(k){ return L(V349_T[k] || {}) || k; }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function setText(node, v){ try{ if(node && node.textContent !== v) node.textContent = v; }catch(e){} }
  function setPart(planId, cls, v){
    var b = el(planId); if(!b) return;
    var n = b.querySelector ? b.querySelector(cls) : null;
    if(n) setText(n, v);
  }
  function paintPricing(){
    var m = el('proModal');
    if(!m || m.hidden) return false;
    setText(el('proPlanHead'), t('planHead'));
    setPart('proPlanM1', '.ppname', t('m1Name'));
    setPart('proPlanM1', '.ppprice', t('m1Price'));
    setPart('proPlanM1', '.ppterm', t('m1Term'));
    setPart('proPlanY1', '.ppname', t('y1Name'));
    setPart('proPlanY1', '.ppprice', t('y1Price'));
    setPart('proPlanY1', '.ppterm', t('y1Term'));
    setPart('proPlanY1', '.ppbadge', t('y1Badge'));
    setPart('proPlanP1', '.ppname', t('p1Name'));
    setPart('proPlanP1', '.ppprice', t('p1Price'));
    setPart('proPlanP1', '.ppterm', t('p1Term'));
    var mains = ['proPlanM1','proPlanY1','proPlanP1'];
    for(var i = 0; i < mains.length; i++){
      var b = el(mains[i]); if(!b) continue;
      var ck = b.querySelector ? b.querySelector('.ppcheck') : null;
      if(ck && String(ck.textContent || '').trim()) setText(ck, t('sel'));
      var bg = b.getAttribute ? b.getAttribute('aria-checked') : '';
      if(bg === 'true') setText(ck, t('sel'));
    }
    var chargeTxt = t('charge');
    try{ if(window.jb424Core && jb424Core.pricing && typeof jb424Core.pricing.chargeLine === 'function') chargeTxt = jb424Core.pricing.chargeLine(); }catch(eC424){}
    setText(el('proChargeNote'), chargeTxt);
    setText(el('proFreeNote'), t('free'));
    setText(el('proSubPayBtn'), t('proUnlock'));
    setText(el('proDlLink'), t('proDl'));
    setText(el('proPreviewBtn'), t('proPreview'));
    setText(el('proCloseBtn'), t('proClose'));
    var lp = legacyProP(m); if(lp) setText(lp, t('proNoteP'));
    return true;
  }
  function legacyProP(m){
    try{
      var ps = (m && m.querySelectorAll) ? m.querySelectorAll('p') : null;
      if(ps){ for(var i = 0; i < ps.length; i++){ var p = ps[i]; if(p && !p.id && !(p.closest && p.closest('#v424ProBox'))) return p; } }
    }catch(e){}
    return null;
  }

  /* ---------- ③ ⚙️ 설정 안 버전 글씨 (#v349SetVer, 7회 탭 입구) ---------- */
  function paintVersion(){
    var e = el('v349SetVer'); if(!e) return false;
    var v = '';
    try{ if(typeof window.v160T === 'function') v = String(window.v160T('appVersion', '') || ''); }catch(e0){}
    if(!v){
      try{ var row = (typeof window.V160_T !== 'undefined') ? window.V160_T.appVersion : null; if(row) v = String(row[lang()] || row.ko || ''); }catch(e1){}
    }
    if(!v){ try{ var a = el('aiTripVer'); if(a) v = String(a.textContent || ''); }catch(e2){} }
    if(!v) v = t('verFallback');
    setText(e, v);
    return true;
  }

  /* ---------- ② 무료 등급 → 네이티브 Deepgram 차단 (setTier) ---------- */
  var lastTier = '';
  function syncTier(force){
    var tr = 'free';
    try{ if(typeof window.jbGetTier === 'function') tr = String(window.jbGetTier() || 'free'); }catch(e){}
    if(!force && tr === lastTier) return false;
    lastTier = tr;
    try{
      var b = window.AndroidBridge;
      if(b && typeof b.setTier === 'function'){ b.setTier(tr); return true; }
      var n = window.AndroidNative;
      if(n && typeof n.setTier === 'function'){ n.setTier(tr); return true; }
    }catch(e2){}
    return false;
  }

  /* ---------- ④ 운영자 모드 키 마스킹 — 로그·토스트에 X-JB-Admin-Key 값 노출 금지 ---------- */
  function adminKeyValue(){
    try{
      var st = (typeof window.jb349TestStore === 'function') ? window.jb349TestStore() : null;
      if(!st) st = (typeof localStorage !== 'undefined') ? localStorage : null;
      return st ? String(st.getItem('jb347_admin_key') || '') : '';
    }catch(e){ return ''; }
  }
  function maskKey(s){
    s = String(s == null ? '' : s);
    var k = adminKeyValue();
    if(k && k.length >= 4 && s.indexOf(k) >= 0) s = s.split(k).join('••••••');
    return s;
  }
  function maskArgs(args){
    var out = [];
    for(var i = 0; i < args.length; i++){
      var a = args[i];
      if(typeof a === 'string') out.push(maskKey(a));
      else out.push(a);
    }
    return out;
  }
  function wrapConsole(){
    try{
      if(typeof console === 'undefined' || console.__v349Mask) return false;
      console.__v349Mask = true;
      var names = ['log','warn','error','info','debug'];
      for(var i = 0; i < names.length; i++){
        (function(nm){
          var orig = console[nm];
          if(typeof orig !== 'function') return;
          console[nm] = function(){
            try{ return orig.apply(console, maskArgs(arguments)); }catch(e){ return orig.apply(console, arguments); }
          };
        })(names[i]);
      }
      return true;
    }catch(e){ return false; }
  }
  function wrapToastFn(name){
    try{
      var f = window[name];
      if(typeof f !== 'function' || f.__v349Mask) return false;
      var w = function(msg){ return f.apply(this, maskArgs([msg])); };
      w.__v349Mask = true;
      window[name] = w;
      return true;
    }catch(e){ return false; }
  }
  function wrapToasts(){
    wrapToastFn('v234Toast');
    wrapToastFn('v215Toast');
    wrapToastFn('toast');
  }

  /* ---------- v350 요금제 카드 클릭 직후 즉시 번역 — proPlanPaint 의 한국어 '✓ 선택됨' 깜빡임 제거 ----------
     index.html 의 proPlanPick 은 카드의 click(버블)에서 proPlanPaint 를 부르고 끝난다.
     #proPlans 에 버블 리스너를 달아 두면 카드 리스너 다음에 같은 클릭 안에서 paintPricing 이 돌아
     0ms 에 해당 언어의 '✓ Selected / 選択中 / เลือกแล้ว …' 로 바뀐다. */
  function onPlanClick(){ try{ paintPricing(); }catch(e){} }
  function wirePlanClicks(){
    try{
      var pl = el('proPlans');
      if(pl && !pl.__v350PickWire){ pl.__v350PickWire = true; if(pl.addEventListener) pl.addEventListener('click', onPlanClick, false); }
    }catch(e){}
  }

  /* ---------- 주기 점검 ---------- */
  function tick(){
    try{ if(document.hidden) return false; }catch(eH349){}   /* v418 ⑥ 유휴 가드 */
    try{ syncTier(false); }catch(e0){}
    try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v349Tick')) return false; }catch(e1){}
    try{ paintVersion(); }catch(e2){}
    try{ paintPricing(); }catch(e3){}
    try{ wrapToasts(); }catch(e4){}
    try{ wirePlanClicks(); }catch(e5){}
    return true;
  }
  function watchPro(){
    try{
      if(typeof MutationObserver !== 'function') return;
      var m = el('proModal');
      if(m && !m.__v349Obs){
        m.__v349Obs = true;
        var mo = new MutationObserver(function(){ try{ paintPricing(); }catch(e){} });
        mo.observe(m, { attributes: true, attributeFilter: ['hidden'] });
      }
    }catch(e){}
  }
  function init(){
    try{ wrapConsole(); }catch(e0){}
    try{ wrapToasts(); }catch(e1){}
    try{ paintVersion(); }catch(e2){}
    try{ syncTier(true); }catch(e3){}
    try{ watchPro(); }catch(e4){}
    try{ wirePlanClicks(); }catch(e4b){}
    try{ paintPricing(); }catch(e5){}
    try{ setInterval(function(){ tick(); }, 900); }catch(e6){}
    try{ document.addEventListener('visibilitychange', function(){ if(!document.hidden){ try{ syncTier(false); }catch(e7){} try{ paintVersion(); }catch(e8){} } }); }catch(e9){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb349 = {
        version: 374, T: V349_T, t: t,
        paintPricing: paintPricing, paintVersion: paintVersion,
        syncTier: syncTier, maskKey: maskKey, wirePlanClicks: wirePlanClicks,
        tick: tick, init: init
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, false);
    else init();
  }catch(eI){}
})();
