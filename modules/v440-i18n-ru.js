/* =====================================================================
   v440 June bee (1.0.240 / 440) — 번역기 P0 절(clause) 단위 로컬 사전 매칭 + 8개 국어(ru 정식 편입) 보강
     ① v440PhraseLookup — 기존 v278/v308 로컬 회화사전(ko→en/ja/zh/th/vi/es/ru · 역방향 ru→ko 포함) 안전 래퍼
     ② v440ClauseLookup — 복합문을 문장부호 [.?!。？！\n] 로 절 단위 분리 → 맞은 절은 로컬 사전 문장,
        못 맞춘 절만 기존 번역 파이프라인(translateQ)으로 → '땅콩 빼 주세요'·'조금 깎아 주세요'·'덜 맵게 해 주세요'가
        문장을 이어 말해도 Google 직역(반대 의미·shave 등)으로 무너지지 않는다
     ③ 390px 마사지 시간표 [10~19시 1시간 간격 채우기] ↔ [저장 · 미리 보기] 겹침 CSS 수정(세로 2줄 배치)
     ④ 8개 국어 상수 · jb440 진단 핸들
   ※ 데이터(ru 회화사전 175+5문장 · ru 역방향 · 응급/증상/약국/환승/수하물/입국심사 es·ru)는 index.html·jb215-data.js 에 직접 들어 있다
   ===================================================================== */
(function(){
  'use strict';

  var VERSION = 440;
  var SUP8 = { ko:1, en:1, ja:1, zh:1, th:1, vi:1, es:1, ru:1 };

  function lang2(x){
    var c = String(x == null ? '' : x).toLowerCase();
    if(c === 'zh-tw' || c === 'zh-cn') return 'zh';
    if(c.indexOf('zh') === 0) return 'zh';
    return c.slice(0, 2);
  }

  /* ① 로컬 회화사전 래퍼 — v278PhraseLookup 이 내부에서 v308PhraseLookup(15개 언어 안전 문구)도 먼저 본다 */
  function v440PhraseLookup(q, from, to){
    try{
      if(typeof window !== 'undefined' && window.jb278 && typeof window.jb278.phraseLookup === 'function'){
        var h = window.jb278.phraseLookup(q, from, to);
        if(h) return String(h);
      }
    }catch(e1){}
    return '';
  }

  /* ② 절 단위 매칭 */
  var DELIM = '.?!。？！\n';
  function splitClauses(text){
    var s = String(text == null ? '' : text).replace(/\r\n?/g, '\n');
    var out = [], buf = '', i = 0, ch;
    while(i < s.length){
      ch = s.charAt(i);
      buf += ch;
      if(DELIM.indexOf(ch) >= 0){
        /* 3.5 같은 소수점은 자르지 않는다 */
        if(ch === '.' && /[0-9]/.test(s.charAt(i - 1)) && /[0-9]/.test(s.charAt(i + 1))){ i++; continue; }
        while(i + 1 < s.length && DELIM.indexOf(s.charAt(i + 1)) >= 0){ buf += s.charAt(++i); }
        out.push(buf); buf = '';
      }
      i++;
    }
    if(buf.length) out.push(buf);
    return out;
  }
  function trimSp(x){ return String(x == null ? '' : x).replace(/^\s+|\s+$/g, ''); }
  function clauseLookupOne(core, from, to){
    var hit = '';
    var c = trimSp(core).replace(/[.?!。？！\s]+$/g, '');
    if(!c) return '';
    try{ hit = v440PhraseLookup(c, from, to) || ''; }catch(e1){}
    if(!hit){ try{ hit = v440PhraseLookup(trimSp(core), from, to) || ''; }catch(e2){} }
    return hit ? String(hit) : '';
  }
  function v440ClauseLookup(q, from, to){
    try{
      var src = lang2(from), tgt = lang2(to);
      var okDir = (src === 'ko' && SUP8[tgt] && tgt !== 'ko') || (tgt === 'ko' && src !== 'ko' && SUP8[src]);
      if(!okDir) return null;
      var str = String(q == null ? '' : q);
      if(str.length < 2) return null;
      var segs = splitClauses(str);
      if(segs.length < 2) return null;
      var parts = [], hits = 0, i, seg, core, hit, mEnd, punct;
      for(i = 0; i < segs.length; i++){
        seg = segs[i];
        core = trimSp(seg);
        if(!core){ parts.push({ hit:false, text:'' }); continue; }
        hit = clauseLookupOne(core, from, to);
        if(hit){
          hits++;
          mEnd = core.match(/[.?!。？！]+$/);
          punct = mEnd ? mEnd[0] : '';
          if(punct && !/[.?!。？！]$/.test(hit)) hit = hit + punct;
          parts.push({ hit:true, text:hit });
        }else{
          parts.push({ hit:false, text:core });
        }
      }
      if(!hits) return null;
      var jobs = [], p;
      for(i = 0; i < parts.length; i++){
        p = parts[i];
        if(p.hit){ jobs.push(Promise.resolve(p.text)); continue; }
        if(!p.text){ jobs.push(Promise.resolve('')); continue; }
        if(typeof window !== 'undefined' && typeof window.jbTranslateQ === 'function'){
          (function(pp){
            jobs.push(window.jbTranslateQ(pp.text, from, to).then(function(tx){
              return trimSp(tx == null ? '' : tx) || pp.text;
            }, function(){ return pp.text; }));
          })(p);
        }else{
          jobs.push(Promise.resolve(p.text));
        }
      }
      return Promise.all(jobs).then(function(rs){
        var out = [], k, v;
        for(k = 0; k < rs.length; k++){
          v = trimSp(rs[k]);
          if(v && v !== '') out.push(v);
        }
        return out.join(' ');
      });
    }catch(eC){ return null; }
  }

  /* ③ 390px 마사지 시간표 저장 줄 — [채우기] 버튼(flex 1칸)과 [저장 · 미리 보기] 가 겹치지 않게 세로 2줄 전체너비로 */
  function injectCss(){
    try{
      if(typeof document === 'undefined') return;
      if(document.getElementById('v440Css')) return;
      var st = document.createElement('style'); st.id = 'v440Css';
      st.textContent =
        '.v381Row3.v394SaveRow{display:flex !important;flex-direction:column !important;align-items:stretch !important;gap:8px !important}' +
        '.v381Row3.v394SaveRow > button{width:100% !important;margin:0 !important;box-sizing:border-box !important}' +
        '.v381Row3.v394SaveRow .v439FillBtn{white-space:nowrap !important;overflow:hidden !important;text-overflow:ellipsis !important}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e0){}
  }
  injectCss();

  try{
    window.v440PhraseLookup = v440PhraseLookup;
    window.v440ClauseLookup = v440ClauseLookup;
    window.jb440 = { VERSION:VERSION, version:VERSION, langs:['ko','en','ja','zh','th','vi','es','ru'],
      phraseLookup:v440PhraseLookup, clauseLookup:v440ClauseLookup, splitClauses:splitClauses };
  }catch(eW){}
})();
