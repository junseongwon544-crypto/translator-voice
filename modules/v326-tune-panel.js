/* =====================================================================
   v326 🎛️ 테스트 튜닝 패널 (v237 테스트 UI 를 가볍게 복원 — 슬라이더 3개 + 소음 차단 체크 + 기본값)
      · 준 님 요청(2026-12-23 03:10): "소음 문턱 최대로 낮춰줘" · "이어폰 모드 테스트 [버튼]" · "증폭은 1이면 될 것 같아"
      · 들어가는 곳: ⚙️ 핸즈프리 / 자동 대화 설정 시트(#v221EarSheet) 맨 아래 (#v326TuneBox)
      · 조절 항목: 🔇 소음 문턱(-56~-26dB · 기본 -46) · 🎚️ 증폭(1.0~3.5x · 기본 3.2) · ⏱️ 말 끝 대기(700~2000ms · 기본 1000) · 🚪 소음 차단 켜기/끄기 · ↺ 기본값 복원
      · v330: 기본값을 옛 v256과 동일하게(-42dB · 1.8x · 1.3초) 복원 · 저장 객체에 def: 330 마커가 없으면 새 기본값으로 1회 마이그레이션(gateOn 은 유지)
      · v332: 준 님 08:00 확정 — 기본값 -46dB · 3.2x · 1000ms · def: 332 마커로 1회 마이그레이션
      · 값은 localStorage jb326_tune_v1 에 저장하고 AndroidNative.setEarphoneTune(gain, gateOn, floorDb, endpointMs) 로 즉시 넘긴다
      · DeepgramSpeech 는 이 값을 이어폰 모드와 자동 대화 모드(폰 마이크) 게이트·증폭에 함께 쓴다
      · index.html 은 줄이려고 로직·스타일을 모두 이 모듈 안에 둔다
   ===================================================================== */
(function(){
  'use strict';
  var LS = 'jb326_tune_v1';
  var DEF = { gain: 3.2, gateOn: true, floorDb: -46, endpointMs: 1000 };
  var DEF_MARK = 332;   /* v332: 옛 기본값(-42dB · 1.8x · 1300ms)으로 저장된 값을 새 기본값(-46dB · 3.2x · 1000ms)으로 1회 마이그레이션하는 마커 */
  var RANGE = { gainMin: 1.0, gainMax: 3.5, floorMin: -56, floorMax: -26, epMin: 700, epMax: 2000 };
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var T = {
    head: { ko: '🎛️ 테스트 튜닝', en: '🎛️ Test tuning', ja: '🎛️ テスト調整', zh: '🎛️ 测试调优', th: '🎛️ ปรับแต่งทดสอบ', vi: '🎛️ Chỉnh thử', es: '🎛️ Ajuste de prueba', ru:'🎛️ Тестовый тюнинг' },
    hint: { ko: '자동 대화·이어폰(폰 마이크) 인식에 바로 적용돼요', en: 'Applies right away to auto dialog & earbud phone-mic recognition', ja: '自動会話・イヤホン（スマホマイク）の認識にすぐ反映されます', zh: '立即应用于自动对话·耳机（手机麦克风）识别', th: 'มีผลทันทีกับการรู้จำโหมดอัตโนมัติและหูฟัง (ไมโครโฟนโทรศัพท์)', vi: 'Áp dụng ngay cho hội thoại tự động và tai nghe (mic điện thoại)', es: 'Se aplica al instante al diálogo automático y al micrófono del teléfono en auriculares', ru:'Применяется сразу к автоматическому диалогу и распознаванию микрофона в наушниках.' },
    floor: { ko: '🔇 소음 문턱', en: '🔇 Noise threshold', ja: '🔇 ノイズしきい値', zh: '🔇 噪声门限', th: '🔇 ระดับตัดเสียง', vi: '🔇 Ngưỡng lọc ồn', es: '🔇 Umbral de ruido', ru:'🔇 Шумовой порог' },
    gain: { ko: '🎚️ 증폭', en: '🎚️ Gain', ja: '🎚️ 増幅', zh: '🎚️ 增益', th: '🎚️ เพิ่มเสียง', vi: '🎚️ Khuếch đại', es: '🎚️ Ganancia', ru:'🎚️ Выигрыш' },
    endpoint: { ko: '⏱️ 말 끝 대기', en: '⏱️ End-of-speech wait', ja: '⏱️ 発話終了の待ち時間', zh: '⏱️ 说完后等待时间', th: '⏱️ เวลารอจบประโยค', vi: '⏱️ Chờ hết câu', es: '⏱️ Espera de fin de frase', ru:'⏱️ Ожидание окончания речи' },
    gate: { ko: '🚪 소음 차단 켜기', en: '🚪 Noise gate ON', ja: '🚪 ノイズ遮断 ON', zh: '🚪 开启噪声门', th: '🚪 เปิดการตัดเสียงรบกวน', vi: '🚪 Bật lọc ồn', es: '🚪 Activar puerta de ruido', ru:'🚪 Шумоподавитель включен' },
    reset: { ko: '↺ 기본값', en: '↺ Defaults', ja: '↺ 初期値', zh: '↺ 默认值', th: '↺ ค่าเริ่มต้น', vi: '↺ Mặc định', es: '↺ Valores', ru:'↺ По умолчанию' },
    resetDone: { ko: '튜닝값을 기본값으로 되돌렸어요', en: 'Tuning reset to defaults', ja: '調整値を初期値に戻しました', zh: '已恢复默认调优值', th: 'คืนค่าการปรับแต่งเป็นค่าเริ่มต้นแล้ว', vi: 'Đã khôi phục giá trị mặc định', es: 'Ajuste restaurado a valores iniciales', ru:'Сброс настроек к настройкам по умолчанию' }
  };

  function lsGet(k){ try{ return window.localStorage.getItem(k); }catch(e){ return null; } }
  function lsSet(k, v){ try{ window.localStorage.setItem(k, v); }catch(e){} }
  function langNow(){
    var l = 'ko';
    try{ l = String(lsGet('ui_lang_v1') || 'ko'); }catch(e){}
    if(l === 'zh-TW' || l === 'zh-CN' || l === 'zh_CN') l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function tr(k){
    var e = T[k];
    if(!e) return '';
    return e[langNow()] || e.ko || e.en || '';
  }
  function num(v, def, lo, hi){ var n = Number(v); if(!isFinite(n)) n = def; if(n < lo) n = lo; if(n > hi) n = hi; return n; }
  function clean(o){
    o = (o && typeof o === 'object') ? o : {};
    return {
      gain: Math.round(num(o.gain, DEF.gain, RANGE.gainMin, RANGE.gainMax) * 10) / 10,
      gateOn: (o.gateOn === undefined || o.gateOn === null) ? DEF.gateOn : !!o.gateOn,
      floorDb: Math.round(num(o.floorDb, DEF.floorDb, RANGE.floorMin, RANGE.floorMax) / 2) * 2,
      endpointMs: Math.round(num(o.endpointMs, DEF.endpointMs, RANGE.epMin, RANGE.epMax) / 100) * 100,
      def: DEF_MARK
    };
  }
  function load(){
    var raw = lsGet(LS), o = null;
    try{ o = raw ? JSON.parse(raw) : null; }catch(e){ o = null; }
    /* v332: 저장 객체에 새 마커(def: 332)가 없으면(예전 -42dB/1.8x/1300ms) 새 기본값으로 1회 리셋·저장 — gateOn 은 유지 */
    if(o && typeof o === 'object' && Number(o.def) !== DEF_MARK){
      var g = (o.gateOn === undefined || o.gateOn === null) ? DEF.gateOn : !!o.gateOn;
      var t = clean({ gain: DEF.gain, gateOn: g, floorDb: DEF.floorDb, endpointMs: DEF.endpointMs });
      lsSet(LS, JSON.stringify(t));
      return t;
    }
    return clean(o);
  }
  function sync(t){
    var q = t || load();
    try{
      var A = (typeof window !== 'undefined') ? (window.AndroidNative || window.AndroidBridge) : null;
      if(A && typeof A.setEarphoneTune === 'function') A.setEarphoneTune(q.gain, !!q.gateOn, q.floorDb, q.endpointMs);
    }catch(e){}
    return q;
  }
  var els = { box: null, head: null, hint: null, floorName: null, floorVal: null, floor: null, gainName: null, gainVal: null, gain: null, epName: null, epVal: null, ep: null, gate: null, gateName: null, reset: null };
  function paint(t){
    var q = t || load();
    try{
      if(els.head) els.head.textContent = tr('head');
      if(els.hint) els.hint.textContent = tr('hint');
      if(els.floorName) els.floorName.textContent = tr('floor') + ' ';
      if(els.gainName) els.gainName.textContent = tr('gain') + ' ';
      if(els.epName) els.epName.textContent = tr('endpoint') + ' ';
      if(els.gateName) els.gateName.textContent = ' ' + tr('gate');
      if(els.reset) els.reset.textContent = tr('reset');
      if(els.floorVal) els.floorVal.textContent = q.floorDb + 'dB';
      if(els.gainVal) els.gainVal.textContent = q.gain.toFixed(1) + 'x';
      if(els.epVal) els.epVal.textContent = q.endpointMs + 'ms';
      if(els.floor){ els.floor.value = String(q.floorDb); els.floor.setAttribute('aria-label', tr('floor')); }
      if(els.gain){ els.gain.value = String(q.gain); els.gain.setAttribute('aria-label', tr('gain')); }
      if(els.ep){ els.ep.value = String(q.endpointMs); els.ep.setAttribute('aria-label', tr('endpoint')); }
      if(els.gate){ els.gate.checked = !!q.gateOn; els.gate.setAttribute('aria-label', tr('gate')); }
    }catch(e){}
    return q;
  }
  function save(patch){
    var cur = load(), k;
    if(patch && typeof patch === 'object'){ for(k in patch){ if(Object.prototype.hasOwnProperty.call(patch, k)) cur[k] = patch[k]; } }
    var t = clean(cur);
    lsSet(LS, JSON.stringify(t));
    sync(t);
    paint(t);
    return t;
  }
  function reset(){
    var t = clean(DEF);
    lsSet(LS, JSON.stringify(t));
    sync(t);
    paint(t);
    try{ if(typeof window.v215Toast === 'function') window.v215Toast(tr('resetDone')); }catch(e){}
    return t;
  }
  function mk(tag, id, style){
    var e = document.createElement(tag);
    if(id) e.id = id;
    if(style) e.setAttribute('style', style);
    return e;
  }
  function ensureBox(){
    try{
      if(document.getElementById('v326TuneBox')) return true;
      var card = document.getElementById('v221EarCard');
      if(!card) return false;
      var boxStyle = 'margin:12px 0 4px;padding:10px 10px 8px;border-radius:14px;border:1.5px dashed var(--line,#c8c8c8);background:var(--soft,#f7f7f7);color:var(--ink,#111);font-size:13px;line-height:1.35';
      var rowStyle = 'display:block;margin:8px 0 2px;font-weight:800';
      var inpStyle = 'display:block;width:100%;height:30px;margin:2px 0 0;accent-color:var(--accent,#3b82f6)';
      var valStyle = 'float:right;font-weight:900;color:var(--accent-ink,#1d4ed8);font-variant-numeric:tabular-nums';
      var box = mk('div', 'v326TuneBox', boxStyle);
      els.box = box;

      els.head = mk('div', 'v326TuneHead', 'font-size:13px;font-weight:900;margin:0 0 2px');
      box.appendChild(els.head);
      els.hint = mk('p', 'v326TuneHint', 'margin:0 0 4px;font-size:11.5px;font-weight:700;color:var(--sub,#666)');
      box.appendChild(els.hint);

      var lab1 = mk('label', '', rowStyle); lab1.setAttribute('for', 'v326Floor');
      els.floorName = mk('span', '');
      els.floorVal = mk('span', 'v326FloorVal', valStyle);
      els.floor = mk('input', 'v326Floor', inpStyle);
      els.floor.type = 'range'; els.floor.min = String(RANGE.floorMin); els.floor.max = String(RANGE.floorMax); els.floor.step = '2';
      lab1.appendChild(els.floorName); lab1.appendChild(els.floorVal); lab1.appendChild(els.floor);
      box.appendChild(lab1);

      var lab2 = mk('label', '', rowStyle); lab2.setAttribute('for', 'v326Gain');
      els.gainName = mk('span', '');
      els.gainVal = mk('span', 'v326GainVal', valStyle);
      els.gain = mk('input', 'v326Gain', inpStyle);
      els.gain.type = 'range'; els.gain.min = String(RANGE.gainMin); els.gain.max = String(RANGE.gainMax); els.gain.step = '0.1';
      lab2.appendChild(els.gainName); lab2.appendChild(els.gainVal); lab2.appendChild(els.gain);
      box.appendChild(lab2);

      var lab2b = mk('label', '', rowStyle); lab2b.setAttribute('for', 'v326Endpoint');
      els.epName = mk('span', '');
      els.epVal = mk('span', 'v326EndpointVal', valStyle);
      els.ep = mk('input', 'v326Endpoint', inpStyle);
      els.ep.type = 'range'; els.ep.min = String(RANGE.epMin); els.ep.max = String(RANGE.epMax); els.ep.step = '100';
      lab2b.appendChild(els.epName); lab2b.appendChild(els.epVal); lab2b.appendChild(els.ep);
      box.appendChild(lab2b);

      var lab3 = mk('label', '', 'display:block;margin:8px 0 0;font-weight:800');
      els.gate = mk('input', 'v326GateChk', 'vertical-align:middle;margin-right:4px');
      els.gate.type = 'checkbox';
      els.gateName = mk('span', '');
      lab3.appendChild(els.gate); lab3.appendChild(els.gateName);
      box.appendChild(lab3);

      els.reset = mk('button', 'v326TuneReset', 'width:100%;min-height:36px;margin-top:8px;border:1.5px solid var(--line,#c8c8c8);border-radius:10px;background:var(--card,#fff);color:var(--ink,#111);font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer');
      els.reset.type = 'button';
      box.appendChild(els.reset);

      card.appendChild(box);

      var onFloor = function(){ var v = els.floor ? Number(els.floor.value) : DEF.floorDb; return save({ floorDb: v }); };
      var onGain = function(){ var v = els.gain ? Number(els.gain.value) : DEF.gain; return save({ gain: v }); };
      var onEp = function(){ var v = els.ep ? Number(els.ep.value) : DEF.endpointMs; return save({ endpointMs: v }); };
      var onGate = function(){ return save({ gateOn: !!(els.gate && els.gate.checked) }); };
      try{
        els.floor.addEventListener('input', onFloor); els.floor.addEventListener('change', onFloor);
        els.gain.addEventListener('input', onGain); els.gain.addEventListener('change', onGain);
        els.ep.addEventListener('input', onEp); els.ep.addEventListener('change', onEp);
        els.gate.addEventListener('change', onGate);
        els.reset.addEventListener('click', reset);
      }catch(eEv){}

      /* ⚙️ 설정 시트를 열면(언어가 바뀌었을 수 있으니) 문구를 다시 그린다 */
      try{
        var gear = document.getElementById('v221EarSetBtn');
        if(gear) gear.addEventListener('click', function(){ try{ paint(); sync(); }catch(eP){} });
      }catch(eG){}

      paint(load());
      sync();
      return true;
    }catch(e){
      return false;
    }
  }

  var tries = 0;
  function boot(){
    if(ensureBox()) return;
    if(tries++ < 30){ setTimeout(boot, 400); return; }
    try{ if(window.console && console.warn) console.warn('v326 tune panel: #v221EarCard not found'); }catch(e){}
  }
  try{ if(document.readyState === 'loading') window.addEventListener('DOMContentLoaded', boot); else boot(); }catch(eB){ try{ boot(); }catch(eB2){} }

  try{
    window.v326Tune = {
      DEF: DEF, DEF_MARK: DEF_MARK, RANGE: RANGE, LS: LS,
      load: load, save: save, reset: reset, sync: sync, paint: paint, ensureBox: ensureBox,
      text: tr
    };
  }catch(eW){}
})();
