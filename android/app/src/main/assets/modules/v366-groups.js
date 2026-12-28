/* =====================================================================
   v366 🤝 BeeChat 단체방 탭 대청소 (#30) — modules/v366-groups.js
     · 상단 탭 2개: 1. 커뮤니티(무료) / 2. 동행·번개방(PRO) — 선택 시 목록 즉시 전환
     · 평소 메인(커뮤니티 탭)은 BeeChat 단체방 리스트만 — 도시·필터·경고·빈 상태 영역 없음
       (그 영역은 2. 동행·번개방 탭의 v348 #v348MeetBox 와 + 방 만들기 안으로 이동)
     · + 방 만들기 바텀시트: 그룹채팅 / 커뮤니티 공개방 / 동행·번개방
        - 그룹채팅: 친구 고르기 + 이름 → mock 그룹방 생성(서버 미지원이면 안내)
        - 커뮤니티 공개방: 서버 API 준비 전 → 다음 업데이트 안내
        - 동행·번개방: v348 동행·번개 방 만들기 시트로 이동
     · index.html 무증가(v347-gems 로더가 불러온다) · 문구는 jb366UI.T(7개 국어) 재사용
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
  var LS_TAB = 'jb366_groups_tab_v1';
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function qs(s){ try{ return document.querySelector(s); }catch(e){ return null; } }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function UI(){ try{ return window.jb366UI || null; }catch(e){ return null; } }
  function t(k, vars){ try{ return UI().t(k, vars); }catch(e){ return k; } }
  function toast(m){ try{ var mm = window.JB_CH3_MESSENGER; if(mm && mm.toast){ mm.toast(m); return; } }catch(e){} try{ if(window.v215Toast) window.v215Toast(m); }catch(e2){} }
  function ch3state(){ try{ return window.JB_CH3_MESSENGER.getState(); }catch(e){ return null; } }
  function lsGet(k, d){ try{ var v = localStorage.getItem(k); return v == null ? d : v; }catch(e){ return d; } }
  function lsSet(k, v){ try{ localStorage.setItem(k, String(v)); }catch(e){} }
  function curTab(){ var v = lsGet(LS_TAB, 'comm'); return v === 'meet' ? 'meet' : 'comm'; }
  function meetAllowed(){ try{ return !window.JB_CH3_MESSENGER.groupsAllowed || !!window.JB_CH3_MESSENGER.groupsAllowed(); }catch(e){ return true; } }

  function injectCss(){
    try{
      if(el('v366GroupsCss')) return;
      var st = document.createElement('style'); st.id = 'v366GroupsCss';
      st.textContent =
        '#ch3App .v366gtabs{display:flex;align-items:stretch;gap:6px;margin:0 0 12px}' +
        '#ch3App .v366gtab{flex:1 1 0;min-width:0;min-height:40px;padding:0 6px;border-radius:13px;border:1.5px solid var(--v-line2,#CFD3DB);background:var(--v-surface,#fff);color:var(--v-sub,#474E5C);font-family:inherit;font-size:12.5px;font-weight:900;line-height:1.2;white-space:nowrap;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;gap:4px;overflow:hidden;text-overflow:ellipsis;-webkit-tap-highlight-color:transparent}' +
        '#ch3App .v366gtab.on{background:var(--v-accent,#FFD43B);border-color:var(--v-accent-ink,#171200);color:var(--v-accent-ink,#171200)}' +
        '#ch3App .v366gtag{font-style:normal;font-size:8.5px;font-weight:900;padding:1px 5px;border-radius:999px;background:var(--v-chip,#ECEFF3);border:1px solid var(--v-line2,#CFD3DB);color:var(--v-sub,#474E5C);white-space:nowrap}' +
        '#ch3App .v366gtab.on .v366gtag{background:rgba(23,18,0,.12);border-color:rgba(23,18,0,.35);color:var(--v-accent-ink,#171200)}' +
        '#ch3App .v366gnew{flex:0 0 auto;min-height:40px;padding:0 11px;border-radius:13px;border:1.5px solid var(--v-accent-ink,#171200);background:var(--v-accent,#FFD43B);color:var(--v-accent-ink,#171200);font-family:inherit;font-size:12px;font-weight:900;line-height:1.2;white-space:nowrap;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '#ch3App .v366gpane[hidden]{display:none !important}' +
        '#ch3App #v366GroupMeetPane .ch3-section{display:none !important}' +
        '#ch3App .v366gempty{font-size:12px}' +
        '#v366ShCard .v366grpPick{max-height:230px;overflow-y:auto;margin:0 0 8px}' +
        '@media (max-width:360px){#ch3App .v366gtab{font-size:11.5px;padding:0 4px}#ch3App .v366gnew{padding:0 8px;font-size:11px}}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  function paintTabs(){
    var st = ch3state(); if(!st || !st.open || st.view !== 'tabs' || st.tab !== 'groups') return;
    var root = el('v366GroupsRoot'); if(!root) return;
    var box = el('v366GroupTabs');
    if(box && !box.__v366built){
      box.__v366built = true;
      box.innerHTML =
        '<button type="button" class="v366gtab" id="v366GTabComm" data-v366-gtab="comm" role="tab" aria-selected="false">' + esc(t('groupTabComm')) + '<i class="v366gtag">' + esc(t('groupFreeTag')) + '</i></button>' +
        '<button type="button" class="v366gtab" id="v366GTabMeet" data-v366-gtab="meet" role="tab" aria-selected="false">' + esc(t('groupTabMeet')) + '<i class="v366gtag">PRO</i></button>' +
        '<button type="button" class="v366gnew" id="v366MakeRoomBtn">' + esc(t('makeRoom')) + '</button>';
      box.addEventListener('click', function(ev){
        try{
          var b = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v366-gtab]') : null;
          if(b){
            ev.preventDefault(); ev.stopPropagation();
            var tab = b.getAttribute('data-v366-gtab') === 'meet' ? 'meet' : 'comm';
            if(tab === 'meet' && !meetAllowed()){ toast(t('groupPremOnly')); return; }
            lsSet(LS_TAB, tab);
            paintPanes();
            return;
          }
          if(ev && ev.target && ev.target.closest && ev.target.closest('#v366MakeRoomBtn')){
            ev.preventDefault(); ev.stopPropagation();
            openMakeSheet();
          }
        }catch(e){}
      }, false);
    }
    paintPanes();
  }
  function paintPanes(){
    var tab = curTab(); if(tab === 'meet' && !meetAllowed()) tab = 'comm';
    var pc = el('v366GroupCommPane'), pm = el('v366GroupMeetPane');
    if(pc && pc.hidden !== (tab !== 'comm')) pc.hidden = (tab !== 'comm');
    if(pm && pm.hidden !== (tab !== 'meet')) pm.hidden = (tab !== 'meet');
    var bc = el('v366GTabComm'), bm = el('v366GTabMeet');
    if(bc){ try{ bc.classList.toggle('on', tab === 'comm'); bc.setAttribute('aria-selected', tab === 'comm' ? 'true' : 'false'); }catch(e0){} }
    if(bm){ try{ bm.classList.toggle('on', tab === 'meet'); bm.setAttribute('aria-selected', tab === 'meet' ? 'true' : 'false'); }catch(e1){} }
    if(tab === 'meet'){
      try{ if(window.jb348Meet && typeof window.jb348Meet.afterRender === 'function') window.jb348Meet.afterRender(); }catch(e2){}
    }
  }

  /* ---------- + 방 만들기 바텀시트 ---------- */
  function sheetOpen(html){
    var ui = UI(); if(ui && ui.openSheet) return ui.openSheet(html);
    return null;
  }
  function makeRow(act, title, desc){
    return '<button type="button" class="v366shRow" data-v366-g="' + esc(act) + '"><b>' + esc(title) + (desc ? '<small>' + esc(desc) + '</small>' : '') + '</b></button>';
  }
  function openMakeSheet(){
    /* v387 58-3: 탭별 분리 — 1. 커뮤니티 탭은 커뮤니티 공개방 + 일반 친구 단체방만 · 2. 동행·번개방 탭은 동행/번개만 */
    var tab = curTab();
    var head = '<div class="v366shHead"><b>' + esc(t('makeTitle')) + '</b><button type="button" class="v366shX" data-v366-g="close" aria-label="' + esc(t('cancel')) + '">✕</button></div>';
    var rows = '';
    if (tab === 'meet') {
      rows = makeRow('mkMeet', t('makeMeetKind'), t('makeMeetKindDesc')) +
        makeRow('mkFlash', t('makeFlashKind'), t('makeFlashKindDesc'));
    } else {
      rows = makeRow('mkComm', t('makeComm'), t('makeCommDesc')) +
        makeRow('mkGroup', t('makeGroup'), t('makeGroupDesc'));
    }
    var html = head + rows +
      '<button type="button" class="v366shRow" data-v366-g="close"><b>' + esc(t('cancel')) + '</b></button>';
    sheetOpen(html);
  }
  function openGroupCreate(){
    var st = ch3state(); var fr = (st && st.friends) || [];
    var head = '<div class="v366shHead"><b>' + esc(t('makeGroup')) + '</b><button type="button" class="v366shX" data-v366-g="close" aria-label="' + esc(t('cancel')) + '">✕</button></div>';
    var html = head + '<input class="v366shInput" id="v366GrpName" type="text" maxlength="40" autocomplete="off" placeholder="' + esc(t('makeGroupNamePh')) + '">';
    html += '<div class="v366grpPick" id="v366GrpPick">';
    for(var i = 0; i < fr.length; i++){
      var f = fr[i]; if(!f) continue;
      var nm = String(f.nickname || '');
      html += '<label class="v366shPick"><input type="checkbox" data-v366-fuid="' + esc(f.userId) + '"><span>' + esc(nm) + (f.country ? ' · ' + esc(String(f.country)) : '') + '</span></label>';
    }
    html += '</div>';
    html += '<button type="button" class="v366shRow pri" data-v366-g="grpCreate"><b>' + esc(t('makeGroupCreate')) + '</b></button>';
    html += '<button type="button" class="v366shRow" data-v366-g="close"><b>' + esc(t('cancel')) + '</b></button>';
    sheetOpen(html);
    setTimeout(function(){ try{ var i = el('v366GrpName'); if(i) i.focus(); }catch(e){} }, 80);
  }
  function doGroupCreate(){
    var inp = el('v366GrpName'); var name = inp ? String(inp.value || '').replace(/\s+/g, ' ').trim() : '';
    var uids = [];
    var boxes = document.querySelectorAll('#v366GrpPick input[data-v366-fuid]');
    for(var i = 0; i < boxes.length; i++){ if(boxes[i].checked) uids.push(boxes[i].getAttribute('data-v366-fuid')); }
    if(!uids.length){ toast(t('makeGroupNeedFriend')); return; }
    if(name.length < 2){ toast(t('makeGroupNeedName')); return; }
    var M = window.JB_CH3_MESSENGER;
    try{ if(UI() && UI().closeSheet) UI().closeSheet(); }catch(e){}
    if(M && typeof M.createGroup === 'function'){
      M.createGroup(name, uids).then(function(res){
        try{
          if(res && res.ok){ toast(t('makeGroupDone')); }
          else {
            var er = String((res && res.error) || '');
            if(er === 'bad_fields' || er === 'invalid_name' || er === 'bad_name') toast(t('makeGroupNeedName'));
            else if(er === 'invalid_members' || er === 'bad_members' || er === 'no_members' || er === 'too_many_members') toast(t('makeGroupNeedFriend'));
            else if(er === 'unauthorized' || er === 'forbidden') toast(t('makeGroupAuth'));
            else if(er === 'rate_limited') toast(t('makeGroupRate'));
            else if(er === 'network' || er === 'http_0') toast(t('makeGroupNetwork'));
            else if(er === 'not_supported') toast(t('makeGroupSoon'));
            else toast(t('makeGroupFail'));
          }
        }catch(e0){}
      });
    } else toast(t('makeGroupFail'));
  }
  function goMeetCreate(kind){
    kind = kind === 'flash' ? 'flash' : 'meet';
    var tabBtn = el('v366GTabMeet');
    if(tabBtn && tabBtn.click){ try{ tabBtn.click(); }catch(e){} }
    setTimeout(function(){
      /* v379: + 방 만들기에서 고른 종류(동행/번개)로 바로 연다 — 시트 안의 중복 토글 없음 */
      try{
        if(window.jb348Meet && typeof window.jb348Meet.openCreateForKind === 'function'){ window.jb348Meet.openCreateForKind(kind); return; }
        if(window.jb348Meet && typeof window.jb348Meet.openSheet === 'function') window.jb348Meet.openSheet('create');
      }catch(e3){}
    }, 260);
  }
  function wireSheetClicks(){
    try{
      var m = el('v366Sheet'); if(!m || m.__v366gwire) return; m.__v366gwire = true;
      m.addEventListener('click', function(ev){
        try{
          var b = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v366-g]') : null;
          if(!b) return;
          ev.preventDefault(); ev.stopPropagation();
          var act = b.getAttribute('data-v366-g');
          var ui = UI();
          if(act === 'close'){ if(ui) ui.closeSheet(); return; }
          if(act === 'mkGroup'){ openGroupCreate(); return; }
          if(act === 'mkComm'){ if(ui) ui.closeSheet(); toast(t('makeCommSoon')); return; }
          if(act === 'mkMeet'){ if(ui) ui.closeSheet(); goMeetCreate('meet'); return; }
          if(act === 'mkFlash'){ if(ui) ui.closeSheet(); goMeetCreate('flash'); return; }
          if(act === 'grpCreate'){ doGroupCreate(); return; }
        }catch(e){}
      }, false);
    }catch(e){}
  }

  function hookAfterRender(){
    try{
      var j = window.jb347Ch3;
      if(j && typeof j.afterRender === 'function' && !j.afterRender.__v366gwrap){
        var orig = j.afterRender;
        var w = function(){ var r = orig.apply(this, arguments); try{ afterRenderGroups(); }catch(e){} return r; };
        w.__v366gwrap = true;
        j.afterRender = w;
        return true;
      }
    }catch(e){}
    return false;
  }
  function afterRenderGroups(){
    try{ injectCss(); }catch(e0){}
    try{ wireSheetClicks(); }catch(e1){}
    try{ paintTabs(); }catch(e2){}
  }
  function init(){
    try{ injectCss(); }catch(e0){}
    try{ hookAfterRender(); }catch(e1){}
    try{ setTimeout(function(){ try{ hookAfterRender(); wireSheetClicks(); }catch(e){} }, 800); }catch(e2){}
    try{
      setInterval(function(){
        try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v366Groups')) return; }catch(eP){}
        try{ hookAfterRender(); wireSheetClicks(); }catch(e3){}
        var st = ch3state();
        if(st && st.open && st.view === 'tabs' && st.tab === 'groups'){ try{ injectCss(); paintTabs(); }catch(e4){} }
      }, 700);
    }catch(e5){}
  }
  try{ if(typeof window !== 'undefined') window.jb366Groups = { version: VERSION, paint: paintTabs, openMakeSheet: openMakeSheet, openGroupCreate: openGroupCreate, afterRender: afterRenderGroups, makeRows: function(){ return curTab() === 'meet' ? ['mkMeet', 'mkFlash'] : ['mkComm', 'mkGroup']; } }; }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
