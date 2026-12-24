/* =====================================================================
   v349 P0 묶음 — index.html 무증가 모듈 (modules/v349-fixes.js)
     ① 출시 요금제 최종안 UI (7개 국어) — PRO 1개월 3,900원(정가 4,900) ·
        PRO 1년 19,900원(정가 25,000) · 프리미엄 1년 28,000원(정가 35,000)+AI 통화 2시간 티켓 ·
        통화 충전 60분 1,900원 / 30분 950원 · 평생권 폐지 · 무료=0원 내장 STT + 자동 대화 10회 맛보기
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
    planHead:{ko:'요금제 고르기', en:'Choose a plan', ja:'料金プランを選ぶ', zh:'选择套餐', th:'เลือกแพ็กเกจ', vi:'Chọn gói', es:'Elige un plan'},
    m1Name:{ko:'PRO 1개월', en:'PRO 1 month', ja:'PRO 1か月', zh:'PRO 1 个月', th:'PRO 1 เดือน', vi:'PRO 1 tháng', es:'PRO 1 mes'},
    m1Price:{ko:'3,900원', en:'₩3,900', ja:'3,900ウォン', zh:'3,900 韩元', th:'3,900 วอน', vi:'3.900 won', es:'3.900 wones'},
    m1Term:{ko:'정가 4,900원 · 1개월', en:'Regular ₩4,900 · 1 month', ja:'定価 4,900ウォン · 1か月', zh:'原价 4,900 韩元 · 1 个月', th:'ราคาปกติ 4,900 วอน · 1 เดือน', vi:'Giá gốc 4.900 won · 1 tháng', es:'Precio normal 4.900 wones · 1 mes'},
    y1Name:{ko:'PRO 1년', en:'PRO 1 year', ja:'PRO 1年', zh:'PRO 1 年', th:'PRO 1 ปี', vi:'PRO 1 năm', es:'PRO 1 año'},
    y1Price:{ko:'19,900원', en:'₩19,900', ja:'19,900ウォン', zh:'19,900 韩元', th:'19,900 วอน', vi:'19.900 won', es:'19.900 wones'},
    y1Term:{ko:'정가 25,000원 · 월 1,658원꼴', en:'Regular ₩25,000 · about ₩1,658/mo', ja:'定価 25,000ウォン · 月 1,658ウォンほど', zh:'原价 25,000 韩元 · 每月约 1,658 韩元', th:'ราคาปกติ 25,000 วอน · ประมาณ 1,658 วอน/เดือน', vi:'Giá gốc 25.000 won · khoảng 1.658 won/tháng', es:'Precio normal 25.000 wones · unos 1.658 wones/mes'},
    y1Badge:{ko:'추천', en:'Recommended', ja:'おすすめ', zh:'推荐', th:'แนะนำ', vi:'Đề xuất', es:'Recomendado'},
    p1Name:{ko:'프리미엄 1년', en:'Premium 1 year', ja:'プレミアム1年', zh:'高级版 1 年', th:'พรีเมียม 1 ปี', vi:'Cao cấp 1 năm', es:'Premium 1 año'},
    p1Price:{ko:'28,000원', en:'₩28,000', ja:'28,000ウォン', zh:'28,000 韩元', th:'28,000 วอน', vi:'28.000 won', es:'28.000 wones'},
    p1Term:{ko:'정가 35,000원 · AI 통화 2시간 티켓', en:'Regular ₩35,000 · includes a 2-hour AI call ticket', ja:'定価 35,000ウォン · AI通話2時間チケット付き', zh:'原价 35,000 韩元 · 含 2 小时 AI 通话券', th:'ราคาปกติ 35,000 วอน · รวมตั๋วโทร AI 2 ชั่วโมง', vi:'Giá gốc 35.000 won · kèm vé gọi AI 2 giờ', es:'Precio normal 35.000 wones · incluye bono de llamada AI de 2 horas'},
    sel:{ko:'✓ 선택됨', en:'✓ Selected', ja:'✓ 選択中', zh:'✓ 已选择', th:'✓ เลือกแล้ว', vi:'✓ Đã chọn', es:'✓ Seleccionado'},
    charge:{ko:'☎️ AI 통화 충전 · 60분 1,900원 / 30분 950원', en:'☎️ AI call top-up · 60 min ₩1,900 / 30 min ₩950', ja:'☎️ AI通話チャージ · 60分 1,900ウォン / 30分 950ウォン', zh:'☎️ AI 通话充值 · 60 分钟 1,900 韩元 / 30 分钟 950 韩元', th:'☎️ เติมเวลาสาย AI · 60 นาที 1,900 วอน / 30 นาที 950 วอน', vi:'☎️ Nạp phút gọi AI · 60 phút 1.900 won / 30 phút 950 won', es:'☎️ Recarga de llamada AI · 60 min 1.900 wones / 30 min 950 wones'},
    free:{ko:'🆓 무료 · 0원 내장 STT + 자동 대화 10회 맛보기', en:'🆓 Free · built-in STT at ₩0 + 10 trial auto-dialog turns', ja:'🆓 無料 · 0円内蔵STT + 自動会話10回お試し', zh:'🆓 免费 · 0 元内置 STT + 自动对话 10 次体验', th:'🆓 ฟรี · STT ในเครื่อง 0 วอน + ลองคุยอัตโนมัติ 10 ครั้ง', vi:'🆓 Miễn phí · STT sẵn có 0 won + dùng thử tự động 10 lượt', es:'🆓 Gratis · STT integrado por 0 wones + 10 turnos de prueba de diálogo automático'},
    verFallback:{ko:'June bee Version 1.0.149', en:'June bee Version 1.0.149', ja:'June bee Version 1.0.149', zh:'June bee Version 1.0.149', th:'June bee Version 1.0.149', vi:'June bee Version 1.0.149', es:'June bee Version 1.0.149'}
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
    setText(el('proChargeNote'), t('charge'));
    setText(el('proFreeNote'), t('free'));
    return true;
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

  /* ---------- 주기 점검 ---------- */
  function tick(){
    try{ syncTier(false); }catch(e0){}
    try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v349Tick')) return false; }catch(e1){}
    try{ paintVersion(); }catch(e2){}
    try{ paintPricing(); }catch(e3){}
    try{ wrapToasts(); }catch(e4){}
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
    try{ paintPricing(); }catch(e5){}
    try{ setInterval(function(){ tick(); }, 900); }catch(e6){}
    try{ document.addEventListener('visibilitychange', function(){ if(!document.hidden){ try{ syncTier(false); }catch(e7){} try{ paintVersion(); }catch(e8){} } }); }catch(e9){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb349 = {
        version: 349, T: V349_T, t: t,
        paintPricing: paintPricing, paintVersion: paintVersion,
        syncTier: syncTier, maskKey: maskKey,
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
