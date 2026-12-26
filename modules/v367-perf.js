/* =====================================================================
   v367 ⚡ E. One by One(자동 대화) 여러 왕복 뒤 느려짐 — 점검·방어 (modules/v367-perf.js)
     · 25턴 반복 시뮬(Playwright · 가짜 네이티브 TTS/번역 · srcPartial×5 + srFinal) 측정 결과
         DOM 노드 16,683 고정 · GC 뒤 리스너 1,546 고정 · 살아 있는 타이머 4/67 고정 · heap 22.4MB 안정 ·
         턴 지연 speak 626ms → 626ms · 다음 듣기 1,657ms → 1,659ms (턴 수와 무관)
       → JS/WebView 쪽 누수 없음.
     · 고친 것 ①: 예전에는 번역 1회마다 「최근 기록」 2줄을 새로 그리며 리스너 4개를 새로 붙였다
         (GC 뒤 남는 수는 일정 — 누수는 아니지만 턴마다 버리는 일이었다)
         → index.html 의 paintRecent 를 클릭 위임 1개로 바꿔 턴마다 붙이는 리스너 0개 (index +202B)
     · 고친 것 ②: window.__jbErrors 는 오류가 날 때마다 끝없이 쌓였다 → 최근 60개만 남긴다 (여기서 push 를 감쌈)
     · 진단용: jb367Perf.snapshot() — 노드 수 · 오류 수 · heap(있으면)
     · 버전 1.0.167 / 367 · index.html 무증가 (v347-gems v367-loader 가 불러온다)
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 367;
  var MAX_ERR = 60;
  function capErrors(){
    try{
      var arr = window.__jbErrors;
      if(!Array.isArray(arr) || arr.__v367cap) return false;
      var op = arr.push;
      arr.push = function(){
        var r = op.apply(this, arguments);
        try{ if(this.length > MAX_ERR) this.splice(0, this.length - MAX_ERR); }catch(e0){}
        return r;
      };
      arr.__v367cap = true;
      return true;
    }catch(e){ return false; }
  }
  function snapshot(){
    try{
      var out = { nodes: document.getElementsByTagName('*').length, errors: (window.__jbErrors || []).length, at: Date.now() };
      try{ if(typeof performance !== 'undefined' && performance && performance.memory) out.heap = performance.memory.usedJSHeapSize; }catch(e1){}
      return out;
    }catch(e2){ return null; }
  }
  try{ window.jb367Perf = { version: VERSION, MAX_ERR: MAX_ERR, capErrors: capErrors, snapshot: snapshot }; }catch(eW){}
  try{ capErrors(); }catch(e){}
})();
