/* =====================================================================
   v340 ⚡ 성능 대수술 — 공통 헬퍼 + DOM 중복 쓰기 차단 가드 + 주기 완화
     ① v340DomGuard — 값이 그대로인데 다시 쓰는 DOM 호출을 전역에서 건너뛴다
        · Element.setAttribute / removeAttribute (같은 값·없는 속성 제거)
        · DOMTokenList.add / remove / toggle (이미 있음/없음)
        · Node.textContent (같은 문자열)
        · HTMLElement.hidden / title · Element.className (같은 값)
        → paintSwipeHints(v291SyncEdgeTabs) · v294BgLockApply 처럼
          MutationObserver → 무조건 classList.remove/setAttribute → 다시 Observer 로 이어지던
          유휴 상태에서도 초당 수십 번씩 돌던 DOM 변경 폭주를 끊는다.
     ② 공통 헬퍼 (다른 모듈이 바로 쓸 수 있게 window 전역)
        · window.v340Vis(id)            — 지금 화면에 정말 보이는가 (hidden·display·rect)
        · window.v340SetText(el, txt)   — 값이 다를 때만 textContent 쓰기
        · window.v340SetAttr(el, n, v)  — 값이 다를 때만 setAttribute 쓰기
        · window.v340SetHidden(el, h)   — 값이 다를 때만 hidden 쓰기
        · window.v340AddCls / RemoveCls / ToggleCls(el, cls[, on])
        · window.v340PerfStats()        — 가드가 건너뛴 횟수·설치 상태 (진단용)
        · window.jb340 = { version: 340, ... }
     ③ pollSkip 보강 — document.hidden 이면 true · v313Hidden 횟수 누적 (v338 과 같은 규칙)
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 362;
  var skipped = {};      /* 건너뛴 DOM 쓰기 횟수 (진단용) */
  var installed = { setAttribute:false, removeAttribute:false, classList:false, textContent:false, hidden:false, title:false, className:false };

  function bump(k){ skipped[k] = (skipped[k] || 0) + 1; }
  function nowMs(){ try{ return Date.now(); }catch(e){ return 0; } }
  function domReady(){ try{ return typeof document !== 'undefined' && !!document; }catch(e){ return false; } }

  /* ---------- ① 전역 DOM 중복 쓰기 가드 ---------- */
  function installDomGuards(){
    try{
      if(typeof Element === 'undefined' || typeof Node === 'undefined' || typeof HTMLElement === 'undefined') return false;
      var E = Element.prototype;
      /* setAttribute — 같은 값이면 건너뛴다 */
      try{
        if(!installed.setAttribute && typeof E.setAttribute === 'function'){
          var sa = E.setAttribute;
          E.setAttribute = function(name, value){
            try{
              if(this.getAttribute){
                var cur = this.getAttribute(name);
                if(cur !== null && cur === String(value)){ bump('setAttribute'); return; }
              }
            }catch(e0){}
            return sa.apply(this, arguments);
          };
          installed.setAttribute = true;
        }
      }catch(e1){}
      /* removeAttribute — 없는 속성이면 건너뛴다 */
      try{
        if(!installed.removeAttribute && typeof E.removeAttribute === 'function'){
          var ra = E.removeAttribute;
          E.removeAttribute = function(name){
            try{ if(this.hasAttribute && !this.hasAttribute(name)){ bump('removeAttribute'); return; } }catch(e0){}
            return ra.apply(this, arguments);
          };
          installed.removeAttribute = true;
        }
      }catch(e2){}
      /* classList.add / remove / toggle — 바뀌지 않으면 건너뛴다
         (Chromium 은 이미 없는 클래스를 remove 해도 class 속성 mutation 레코드를 만든다 → Observer 연쇄의 원인) */
      try{
        var D = (typeof DOMTokenList !== 'undefined') ? DOMTokenList.prototype : null;
        if(D && !installed.classList && typeof D.add === 'function' && typeof D.remove === 'function' && typeof D.toggle === 'function'){
          var oAdd = D.add, oRem = D.remove, oTog = D.toggle, oHas = D.contains;
          D.add = function(){
            try{
              var i, n = arguments.length;
              if(n){
                var allHave = true;
                for(i = 0; i < n; i++){ if(!oHas.call(this, arguments[i])){ allHave = false; break; } }
                if(allHave){ bump('classList.add'); return; }
              }
            }catch(e0){}
            return oAdd.apply(this, arguments);
          };
          D.remove = function(){
            try{
              var i, n = arguments.length, anyHave = false;
              for(i = 0; i < n; i++){ if(oHas.call(this, arguments[i])){ anyHave = true; break; } }
              if(!anyHave){ bump('classList.remove'); return; }
            }catch(e0){}
            return oRem.apply(this, arguments);
          };
          D.toggle = function(token, force){
            try{
              if(arguments.length > 1){
                var has = oHas.call(this, token);
                var want = !!force;
                if(has === want){ bump('classList.toggle'); return has; }
              }
            }catch(e0){}
            return oTog.apply(this, arguments);
          };
          installed.classList = true;
        }
      }catch(e3){}
      /* textContent — 같은 글자면 건너뛴다 (같은 값으로 다시 쓰면 텍스트 노드를 지웠다 다시 만든다) */
      try{
        var tc = Object.getOwnPropertyDescriptor(Node.prototype, 'textContent');
        if(tc && tc.set && !installed.textContent){
          var oTs = tc.set;
          var ts = function(v){
            try{
              var s = (v === null || v === undefined) ? '' : String(v);
              var ch = this.childNodes;
              if(ch){
                if(ch.length === 0 && s === ''){ bump('textContent'); return; }
                if(ch.length === 1 && ch[0] && ch[0].nodeType === 3 && ch[0].data === s){ bump('textContent'); return; }
              }
            }catch(e0){}
            return oTs.call(this, v);
          };
          Object.defineProperty(Node.prototype, 'textContent', { configurable:true, enumerable: tc.enumerable, get: tc.get, set: ts });
          installed.textContent = true;
        }
      }catch(e4){}
      /* hidden — 이미 같은 상태면 건너뛴다 */
      try{
        var hd = Object.getOwnPropertyDescriptor(HTMLElement.prototype, 'hidden');
        if(hd && hd.set && !installed.hidden){
          var oHd = hd.set;
          Object.defineProperty(HTMLElement.prototype, 'hidden', {
            configurable:true, enumerable: hd.enumerable, get: hd.get,
            set: function(v){
              try{
                var want = !!v;
                if(this.hasAttribute && (this.hasAttribute('hidden') === want)){ bump('hidden'); return; }
              }catch(e0){}
              return oHd.call(this, v);
            }
          });
          installed.hidden = true;
        }
      }catch(e5){}
      /* title — 같은 글자면 건너뛴다 (aria-label 은 setAttribute 가드가 막는다) */
      try{
        var td = Object.getOwnPropertyDescriptor(HTMLElement.prototype, 'title');
        if(td && td.set && !installed.title){
          var oTd = td.set;
          Object.defineProperty(HTMLElement.prototype, 'title', {
            configurable:true, enumerable: td.enumerable, get: td.get,
            set: function(v){
              try{
                var s = String(v);
                if(this.getAttribute && this.getAttribute('title') === s){ bump('title'); return; }
              }catch(e0){}
              return oTd.call(this, v);
            }
          });
          installed.title = true;
        }
      }catch(e6){}
      /* className — 같은 문자열이면 건너뛴다 */
      try{
        var cd = Object.getOwnPropertyDescriptor(E, 'className');
        if(cd && cd.set && !installed.className){
          var oCd = cd.set;
          Object.defineProperty(E, 'className', {
            configurable:true, enumerable: cd.enumerable, get: cd.get,
            set: function(v){
              try{ if(this.getAttribute && this.getAttribute('class') === String(v)){ bump('className'); return; } }catch(e0){}
              return oCd.call(this, v);
            }
          });
          installed.className = true;
        }
      }catch(e7){}
      return true;
    }catch(e){ return false; }
  }

  /* ---------- ② 공통 헬퍼 ---------- */
  function byId(id){
    try{ return (domReady() && document.getElementById) ? document.getElementById(id) : null; }catch(e){ return null; }
  }
  /* 지금 화면에 정말 보이는가 — 숨은 모달/시트 안의 폴링을 멈출 때 쓴다 */
  function v340Vis(id){
    try{
      var e = (typeof id === 'string') ? byId(id) : id;
      if(!e) return false;
      if(e.hidden) return false;
      try{ if(e.getClientRects && e.getClientRects().length === 0) return false; }catch(e0){}
      try{
        var cs = (typeof window !== 'undefined' && window.getComputedStyle) ? window.getComputedStyle(e) : null;
        if(cs && (cs.display === 'none' || cs.visibility === 'hidden')) return false;
      }catch(e1){}
      return true;
    }catch(e){ return false; }
  }
  function v340SetText(el, txt){
    try{
      if(!el) return false;
      var s = (txt === null || txt === undefined) ? '' : String(txt);
      if(el.textContent !== s){ el.textContent = s; return true; }
    }catch(e){}
    return false;
  }
  function v340SetAttr(el, name, val){
    try{
      if(!el || !el.getAttribute) return false;
      var s = String(val);
      if(el.getAttribute(name) !== s){ el.setAttribute(name, s); return true; }
    }catch(e){}
    return false;
  }
  function v340SetHidden(el, hide){
    try{
      if(!el) return false;
      var h = !!hide;
      if(!!el.hidden !== h){ el.hidden = h; return true; }
    }catch(e){}
    return false;
  }
  function v340AddCls(el, c){ try{ if(el && el.classList && !el.classList.contains(c)){ el.classList.add(c); return true; } }catch(e){} return false; }
  function v340RemoveCls(el, c){ try{ if(el && el.classList && el.classList.contains(c)){ el.classList.remove(c); return true; } }catch(e){} return false; }
  function v340ToggleCls(el, c, on){
    try{ if(el && el.classList){ var want = !!on, has = el.classList.contains(c); if(has !== want){ if(want) el.classList.add(c); else el.classList.remove(c); return true; } } }catch(e){}
    return false;
  }
  /* 숨은 화면이면 true — v338 pollSkip 과 같은 규칙의 가벼운 버전 */
  function v340Hidden(){
    try{ return !!(typeof document !== 'undefined' && document && document.hidden); }catch(e){ return false; }
  }
  function v340PollSkip(name){
    if(!v340Hidden()) return false;
    try{ if(typeof window.v313Hidden === 'function') window.v313Hidden(String(name || 'v340')); }catch(e){}
    return true;
  }
  function v340PerfStats(){
    var out = { version: VERSION, installed: {}, skipped: {}, at: nowMs() };
    try{ for(var k in installed){ if(Object.prototype.hasOwnProperty.call(installed, k)) out.installed[k] = !!installed[k]; } }catch(e0){}
    try{ for(var s in skipped){ if(Object.prototype.hasOwnProperty.call(skipped, s)) out.skipped[s] = skipped[s]; } }catch(e1){}
    return out;
  }

  /* ---------- 부팅 ---------- */
  function init(){
    installDomGuards();
  }
  try{
    if(typeof window !== 'undefined'){
      window.v340Vis = v340Vis;
      window.v340SetText = v340SetText;
      window.v340SetAttr = v340SetAttr;
      window.v340SetHidden = v340SetHidden;
      window.v340AddCls = v340AddCls;
      window.v340RemoveCls = v340RemoveCls;
      window.v340ToggleCls = v340ToggleCls;
      window.v340Hidden = v340Hidden;
      window.v340PollSkip = v340PollSkip;
      window.v340PerfStats = v340PerfStats;
      window.v340DomGuard = installDomGuards;
      window.jb340 = {
        version: VERSION,
        vis: v340Vis, setText: v340SetText, setAttr: v340SetAttr, setHidden: v340SetHidden,
        addCls: v340AddCls, removeCls: v340RemoveCls, toggleCls: v340ToggleCls,
        hidden: v340Hidden, pollSkip: v340PollSkip, installDomGuards: installDomGuards, perfStats: v340PerfStats
      };
    }
  }catch(eW){}
  init();
  try{
    if(typeof document !== 'undefined' && document && document.addEventListener){
      document.addEventListener('DOMContentLoaded', function(){ try{ installDomGuards(); }catch(e){} });
    }
  }catch(eI){}
})();
