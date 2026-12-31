#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v413 성능·렉 다이어트 벤치 — 전/후 동일 조건 측정 (before.json / after.json)

  측정 항목
    · 정적: index.html B · modules 합계 B(js/gif) · 파일 수 · notices.js B · MO 문자열 수 · backdrop-filter 수
    · 부팅(390×844 · CPU 4x): DCL · load · __bootDone · FCP · long task 수/총합/최대 · DOM 노드
      · 생성된 MutationObserver 수 · boot 구간 MO 콜백 호출/레코드/소요 ms · 살아있는 setInterval 수 · backdrop-filter 요소(전체/보임)
    · 유휴 5초: MO 콜백 수/ms · setInterval 콜백 수/ms · setTimeout 수 · long task
    · 상호작용: 공지 열기(→ 첫 카드) · 이전 공지 더 보기 · HoneyWay 전환 · BeeChat 전환
    · 오너 1280×800(v410 QA 목 하네스): 오너 모드 ON → 3분할 진입 시간 · DOM 노드 · backdrop-filter · 캡처
  사용
    python3 tests/v413_diet_bench.py --label before --shots /workspace/work/v413-shots
    python3 tests/v413_diet_bench.py --label after  --shots /workspace/work/v413-shots
    python3 tests/v413_diet_bench.py --compare /workspace/work/v413-shots/bench_before.json /workspace/work/v413-shots/bench_after.json
"""
import argparse, ast, base64, hashlib, io, json, os, re, subprocess, sys, time, glob
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
LD_PATH = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu'

# ---- v410 QA 목 하네스 재사용(오너 3분할 컨텍스트용) ----
def load_v410_harness():
    rd = lambda p: open(p, encoding='utf-8').read()
    PH = []
    for col in [(230, 60, 60), (60, 200, 90), (60, 120, 230), (240, 190, 50), (150, 80, 220)]:
        b = io.BytesIO(); __import__('PIL.Image', fromlist=['Image']).new('RGB', (8, 6), col).save(b, 'PNG')
        PH.append('data:image/png;base64,' + base64.b64encode(b.getvalue()).decode())
    NS = {'json': json, 'PH': PH, 'PH_JSON': json.dumps(PH)}
    tree = ast.parse(rd(os.path.join(HERE, 'v400_qa_bundle.py')))
    for n in tree.body:
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id in ('MOCK_JS', 'SEED_FN', 'BRIDGE', 'INIT_JS'):
            try: NS[n.targets[0].id] = ast.literal_eval(n.value)
            except Exception: NS[n.targets[0].id] = eval(compile(ast.Expression(n.value), '<x>', 'eval'), NS)
    src410 = rd(os.path.join(HERE, 'v410_qa_bundle.py'))
    t410 = ast.parse(src410)
    for n in t410.body:
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id in ('MOCK2_JS', 'SEED2_JS'):
            NS[n.targets[0].id] = ast.literal_eval(n.value)
    # v410 QA 의 MOCK_JS patches
    MOCK_JS = NS['MOCK_JS']; SEED_FN = NS['SEED_FN']; BRIDGE = NS['BRIDGE']; INIT_JS = NS['INIT_JS']
    MOCK2_JS = NS['MOCK2_JS']; SEED2_JS = NS['SEED2_JS']
    MOCK_JS = MOCK_JS.replace("out7.push(JSON.parse(JSON.stringify(d7)))",
        "out7.push({shopId:d7.shopId,sectionId:d7.sectionId,date:d7.date,slots:(d7.slots||[]).map(function(x){return {time:x.time,capacity:x.capacity,reserved:x.reserved||0,remaining:(x.open===false||x.full)?0:Math.max(0,(Number(x.capacity)||0)-(Number(x.reserved)||0)),open:x.open!==false,full:!!x.full};})})")
    MOCK_JS = MOCK_JS.replace("['status','bizStatus','closedDates'].forEach(function(k){ if (k in body) sp2[k] = body[k]; });",
        "['status','bizStatus','closedDates','autoConfirm','heroEffectV2','heroMood'].forEach(function(k){ if (k in body) sp2[k] = body[k]; });")
    return dict(MOCK_JS=MOCK_JS, SEED_FN=SEED_FN, BRIDGE=BRIDGE, INIT_JS=INIT_JS, MOCK2_JS=MOCK2_JS, SEED2_JS=SEED2_JS)

# ---- 계측 스크립트 (페이지 스크립트보다 먼저 실행) ----
INSTRUMENT = r"""
(() => {
  if (window.__diet) return;
  const P = window.__diet = {
    t0: performance.now(), mos: [], moSeq: 0, moCalls: 0, moRecords: 0, moMs: 0,
    iv: [], liveIv: {}, ivCreated: 0, ivCleared: 0, ivCalls: 0, ivMs: 0,
    to: 0, raf: 0, longtasks: 0, longMs: 0, longMax: 0, longList: [],
    bootDoneAt: 0, loadAt: 0, dclAt: 0
  };
  function shortSite(){
    try {
      var st = (new Error()).stack || ''; var lines = st.split('\n');
      for (var i = 2; i < lines.length; i++) {
        var l = lines[i];
        if (l.indexOf('modules/') >= 0) return l.replace(/^.*modules\//, 'modules/').replace(/\)$/, '').replace(/:\d+:\d+.*$/, '').slice(0, 60);
        if (l.indexOf('index.html') >= 0) return 'index.html:' + (l.match(/index\.html:(\d+)/) || ['', '?'])[1];
      }
      return (lines[2] || '').trim().slice(0, 70);
    } catch (e) { return ''; }
  }
  function desc(t){
    try {
      if (!t) return '';
      if (t === document.body) return 'body';
      if (t === document.documentElement) return 'html';
      if (t === document) return 'document';
      if (t.id) return '#' + t.id;
      if (t.className && typeof t.className === 'string') return (t.tagName || '').toLowerCase() + '.' + t.className.split(/\s+/).slice(0, 2).join('.');
      return (t.tagName || String(t)).toLowerCase().slice(0, 30);
    } catch (e) { return ''; }
  }
  const MO = window.MutationObserver;
  function DietMO(cb){
    var rec = { id: ++P.moSeq, site: shortSite(), calls: 0, records: 0, ms: 0, target: '', opts: '', nObs: 0 };
    var inst = new MO(function(rs, ob){
      var t = performance.now(); var ret;
      try { ret = cb(rs, ob); }
      finally {
        var dt = performance.now() - t;
        rec.calls++; rec.records += (rs ? rs.length : 0); rec.ms += dt;
        P.moCalls++; P.moRecords += (rs ? rs.length : 0); P.moMs += dt;
      }
    });
    rec.inst = inst;
    var oob = inst.observe.bind(inst);
    inst.observe = function(target, opts){
      try { rec.target = (rec.target ? rec.target + '|' : '') + desc(target); rec.opts = JSON.stringify(opts || {}); rec.nObs++; } catch (e) {}
      return oob(target, opts);
    };
    var odc = inst.disconnect.bind(inst);
    inst.disconnect = function(){ try { rec.disc = (rec.disc || 0) + 1; } catch (e) {} return odc(); };
    P.mos.push(rec);
    return inst;
  }
  DietMO.prototype = MO.prototype;
  window.MutationObserver = DietMO;

  var _si = window.setInterval, _ci = window.clearInterval;
  window.setInterval = function(fn, ms){
    var rec = { id: ++P.iv.length, site: shortSite(), ms: ms, calls: 0, cost: 0, alive: true };
    var wrapped = (typeof fn === 'function') ? function(){
      var t0 = performance.now();
      try { return fn.apply(this, arguments); }
      finally { var dt = performance.now() - t0; rec.calls++; rec.cost += dt; P.ivCalls++; P.ivMs += dt; }
    } : fn;
    var id = _si.call(window, wrapped, ms);
    rec.realId = id; P.ivCreated++; P.iv.push(rec); P.liveIv[id] = rec;
    return id;
  };
  window.clearInterval = function(id){
    var r = P.liveIv[id]; if (r) { r.alive = false; delete P.liveIv[id]; P.ivCleared++; }
    return _ci.call(window, id);
  };
  var _st = window.setTimeout;
  window.setTimeout = function(fn, ms){ P.to++; return _st.call(window, function(){ return typeof fn === 'function' ? fn.apply(this, arguments) : 0; }, ms); };
  var _raf = window.requestAnimationFrame;
  window.requestAnimationFrame = function(cb){ P.raf++; return _raf.call(window, cb); };
  try {
    var po = new PerformanceObserver(function(list){
      var es = list.getEntries();
      for (var i = 0; i < es.length; i++) { P.longtasks++; P.longMs += es[i].duration; if (es[i].duration > P.longMax) P.longMax = es[i].duration; P.longList.push(Math.round(es[i].duration)); }
    });
    po.observe({ entryTypes: ['longtask'], buffered: true });
  } catch (e) {}
  try {
    var _bd = false;
    Object.defineProperty(window, '__bootDone', { configurable: true, get: function(){ return _bd; }, set: function(v){ _bd = v; if (v && !P.bootDoneAt) P.bootDoneAt = +(performance.now() - P.t0).toFixed(1); } });
  } catch (e) {}
  window.addEventListener('load', function(){ P.loadAt = +(performance.now() - P.t0).toFixed(1); });
  document.addEventListener('DOMContentLoaded', function(){ P.dclAt = +(performance.now() - P.t0).toFixed(1); });

  window.__dietSnap = function(){
    var nodes = document.querySelectorAll('*').length;
    var bdAll = 0, bdVis = 0, bdList = [], bdVisBlurSum = 0, bdVisArea = 0, bdLarge = 0;
    try {
      var all = document.querySelectorAll('*');
      for (var i = 0; i < all.length; i++) {
        var el = all[i]; var cs = null;
        try { cs = getComputedStyle(el); } catch (e) { continue; }
        var v = cs.backdropFilter || cs.webkitBackdropFilter || 'none';
        if (v && v !== 'none') {
          bdAll++;
          var vis = false, rr = null; try { rr = el.getBoundingClientRect(); vis = el.getClientRects().length > 0 && cs.visibility !== 'hidden' && cs.display !== 'none'; } catch (e2) {}
          var mm = /blur\(([0-9.]+)px\)/.exec(v); var px = mm ? parseFloat(mm[1]) : 0;
          if (vis) { bdVis++; bdVisBlurSum += px; bdVisArea += Math.max(0, (rr.width | 0) * (rr.height | 0)); if (px >= 8) bdLarge++; }
          if (bdList.length < 12) bdList.push({ id: el.id || '', cls: String(el.className || '').slice(0, 40), v: v, vis: vis });
        }
      }
    } catch (e3) {}
    var alive = 0; for (var k in P.liveIv) alive++;
    return {
      nodes: nodes, bdAll: bdAll, bdVis: bdVis, bdList: bdList, bdVisBlurSum: bdVisBlurSum, bdVisArea: bdVisArea, bdLarge: bdLarge,
      moInstances: P.mos.length, moCalls: P.moCalls, moRecords: P.moRecords, moMs: +P.moMs.toFixed(1),
      ivAlive: alive, ivCreated: P.ivCreated, ivCleared: P.ivCleared, ivCalls: P.ivCalls, ivMs: +P.ivMs.toFixed(1),
      to: P.to, raf: P.raf, longtasks: P.longtasks, longMs: +P.longMs.toFixed(1), longMax: +P.longMax.toFixed(1),
      bootDoneAt: P.bootDoneAt, loadAt: P.loadAt, dclAt: P.dclAt
    };
  };
  window.__dietDetail = function(){
    var bySite = {};
    P.mos.forEach(function(r){
      var k = r.site + ' → ' + r.target + ' ' + r.opts;
      if (!bySite[k]) bySite[k] = { site: r.site, target: r.target, opts: r.opts, n: 0, calls: 0, records: 0, ms: 0 };
      bySite[k].n++; bySite[k].calls += r.calls; bySite[k].records += r.records; bySite[k].ms += r.ms;
    });
    var list = Object.keys(bySite).map(function(k){ return bySite[k]; }).sort(function(a, b){ return (b.ms + b.calls * 0.05) - (a.ms + a.calls * 0.05); }).slice(0, 25);
    list.forEach(function(x){ x.ms = +x.ms.toFixed(2); });
    var ivs = {};
    P.iv.forEach(function(r){
      if (!r.alive) return; var k = r.site + ' @' + r.ms;
      if (!ivs[k]) ivs[k] = { site: r.site, ms: r.ms, n: 0, calls: 0, cost: 0 };
      ivs[k].n++; ivs[k].calls += r.calls; ivs[k].cost += r.cost;
    });
    var ivl = Object.keys(ivs).map(function(k){ return ivs[k]; }).sort(function(a, b){ return (b.cost + b.calls * 0.02) - (a.cost + a.calls * 0.02); }).slice(0, 20);
    ivl.forEach(function(x){ x.cost = +x.cost.toFixed(2); });
    return { mo: list, iv: ivl, longList: P.longList.slice(-60) };
  };
  window.__dietReset = function(){
    P.moCalls = 0; P.moRecords = 0; P.moMs = 0; P.ivCalls = 0; P.ivMs = 0; P.to = 0; P.raf = 0;
    P.longtasks = 0; P.longMs = 0; P.longMax = 0; P.longList = [];
    P.mos.forEach(function(r){ r.calls = 0; r.records = 0; r.ms = 0; });
  };
})();
"""

POLL_VISIBLE_JS = r"""
(args) => new Promise((resolve) => {
  var sel = args.sel, ns = args.ns || '', t0 = performance.now();
  function ok(){
    var e = document.querySelector(sel);
    if (!e) return false;
    if (e.hidden) return false;
    var cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden') return false;
    if (ns) { var c = e.querySelector(ns); if (!c) return false; }
    return e.getClientRects().length > 0;
  }
  function step(){
    if (ok()) { requestAnimationFrame(function(){ resolve({ ok: true, ms: +(performance.now() - t0).toFixed(1) }); }); return; }
    if (performance.now() - t0 > 12000) { resolve({ ok: false, ms: +(performance.now() - t0).toFixed(1) }); return; }
    requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
})
"""

CLICK_AND_TIME_JS = r"""
(args) => new Promise((resolve) => {
  var el = document.querySelector(args.sel); if (!el) { resolve({ ok: false, reason: 'no-el' }); return; }
  var t0 = performance.now();
  try { el.click(); } catch (e) { resolve({ ok: false, reason: String(e) }); return; }
  var sync = +(performance.now() - t0).toFixed(1);
  function ok(){
    var b = document.querySelector(args.check || args.sel);
    if (!b) return false;
    if (args.hidden === false) { /* visible */ }
    if (args.mustNotHidden && b.hidden) return false;
    if (args.child && !b.querySelector(args.child)) return false;
    if (args.text && b.textContent.indexOf(args.text) < 0) return false;
    return true;
  }
  function step(){
    if (ok()) { requestAnimationFrame(function(){ resolve({ ok: true, sync: sync, ms: +(performance.now() - t0).toFixed(1) }); }); return; }
    if (performance.now() - t0 > 12000) { resolve({ ok: false, sync: sync, ms: +(performance.now() - t0).toFixed(1) }); return; }
    requestAnimationFrame(step);
  }
  if (ok()) { requestAnimationFrame(function(){ resolve({ ok: true, sync: sync, ms: +(performance.now() - t0).toFixed(1) }); }); return; }
  requestAnimationFrame(step);
})
"""

INIT_VISITOR = ("try{localStorage.setItem('ui_lang_v1','ko');"
                "localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');"
                "localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');localStorage.setItem('jb265_first_seen_v1','1');"
                "localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');"
                "localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');localStorage.setItem('jb342_qr_hint_v1','1');"
                "localStorage.setItem('jb271_hw_manual_done','1');localStorage.setItem('jb389_owner_win_pref_v1', JSON.stringify({closed:true}));}catch(e){}")


def static_metrics(root):
    idx = os.path.join(root, 'index.html')
    mods = sorted(glob.glob(os.path.join(root, 'modules', '*.js')))
    gifs = sorted(glob.glob(os.path.join(root, 'modules', '*.gif')))
    js_bytes = sum(os.path.getsize(f) for f in mods)
    gif_bytes = sum(os.path.getsize(f) for f in gifs)
    html = open(idx, encoding='utf-8').read()
    mo_mod = sum(open(f, encoding='utf-8', errors='ignore').read().count('MutationObserver') for f in mods)
    mo_idx = html.count('MutationObserver')
    new_mo = sum(open(f, encoding='utf-8', errors='ignore').read().count('new MutationObserver') for f in mods) + html.count('new MutationObserver')
    bd_mod = sum(open(f, encoding='utf-8', errors='ignore').read().count('backdrop-filter') for f in mods)
    bd_idx = html.count('backdrop-filter')
    # script tags at boot
    boot_scripts = re.findall(r'<script src="modules/([^"]+)"', html)
    # modules referenced via lazy loader MAP
    return {
        'index_bytes': os.path.getsize(idx),
        'modules_js_count': len(mods), 'modules_js_bytes': js_bytes, 'modules_gif_count': len(gifs), 'modules_gif_bytes': gif_bytes,
        'modules_total_bytes': js_bytes + gif_bytes,
        'notices_bytes': os.path.getsize(os.path.join(root, 'modules', 'notices.js')) if os.path.exists(os.path.join(root, 'modules', 'notices.js')) else 0,
        'notices_archive_bytes': os.path.getsize(os.path.join(root, 'modules', 'notices-archive.js')) if os.path.exists(os.path.join(root, 'modules', 'notices-archive.js')) else 0,
        'mo_mentions': mo_mod + mo_idx, 'new_mo_mentions': new_mo, 'backdrop_filter_mentions': bd_mod + bd_idx,
        'boot_script_tags': len(boot_scripts),
    }


def run_visitor(browser, out, shots, label, cpu):
    res = {}
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(INIT_VISITOR)
    ctx.add_init_script(INSTRUMENT)
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    cdp = ctx.new_cdp_session(pg)
    if cpu > 1:
        cdp.send('Emulation.setCPUThrottlingRate', {'rate': cpu})
    t0 = time.time()
    pg.goto('file://' + INDEX, wait_until='load')
    pg.wait_for_function("() => window.__bootDone === true", timeout=30000)
    pg.wait_for_timeout(3200)   # 첫 화면 정착(첫 안내·코치·아이콘 적용 등)까지
    res['boot'] = pg.evaluate("() => { var s = window.__dietSnap(); var nav = performance.getEntriesByType('navigation')[0] || {}; var paints = performance.getEntriesByType('paint') || []; var fcp = 0; paints.forEach(function(p){ if (p.name === 'first-contentful-paint') fcp = Math.round(p.startTime); }); s.navDcl = Math.round(nav.domContentLoadedEventEnd || 0); s.navLoad = Math.round(nav.loadEventEnd || 0); s.fcp = fcp; s.wallMs = Math.round((Date.now() - %d)); return s; }" % int(t0 * 1000))
    res['bootDetail'] = pg.evaluate("() => window.__dietDetail()")
    shot(pg, shots, label + '_01_translator_home_390.png')

    # --- 유휴 5초 ---
    pg.evaluate("() => window.__dietReset()")
    pg.wait_for_timeout(5000)
    idle = pg.evaluate("() => { var s = window.__dietSnap(); return { moCalls: s.moCalls, moRecords: s.moRecords, moMs: s.moMs, ivCalls: s.ivCalls, ivMs: s.ivMs, to: s.to, raf: s.raf, longtasks: s.longtasks, longMs: s.longMs, longMax: s.longMax }; }")
    res['idle5s'] = idle
    res['idleDetail'] = pg.evaluate("() => window.__dietDetail()")

    # --- 공지 열기 ---
    pg.evaluate("() => window.__dietReset()")
    r = pg.evaluate(CLICK_AND_TIME_JS, {'sel': '#topNoticeBtn', 'check': '#noticeBody', 'child': '.ncard'})
    pg.wait_for_timeout(400)
    n1 = pg.evaluate("() => window.__dietSnap()")
    nd = pg.evaluate("() => { var b = document.querySelector('#noticeBody'); return { cards: b ? b.querySelectorAll('.ncard').length : 0, more: !!document.querySelector('#noticeMoreBtn'), oldHidden: (function(){ var w=document.querySelector('#noticeOldWrap'); return w ? w.hidden : null; })(), oldCards: (function(){ var w=document.querySelector('#noticeOldWrap'); return w ? w.querySelectorAll('.ncard').length : 0; })(), html: b ? b.innerHTML.length : 0 }; }")
    res['noticeOpen'] = {'ms': r.get('ms'), 'sync': r.get('sync'), 'ok': r.get('ok'), 'moCalls': n1['moCalls'], 'moMs': n1['moMs'], 'nodes': n1['nodes'], 'detail': nd}
    shot(pg, shots, label + '_04_notice_390.png')
    # 이전 공지 더 보기
    pg.evaluate("() => window.__dietReset()")
    # 더 보기 후 기대하는 옛 공지 카드 수 = 알려진 경우(bench --expect-old) 만 제한 없음(0) → 뒤에서 최종 카드 수 비교
    r2 = pg.evaluate(r"""
      () => new Promise((resolve) => {
        var btn0 = document.querySelector('#noticeMoreBtn'); if (!btn0) { resolve({ ok:false, reason:'no-btn' }); return; }
        var t0 = performance.now(); btn0.click();
        var tSync = performance.now() - t0;
        var want = (window.__dietExpectedOld || 0) || 0;
        function step(){
          var btn = document.querySelector('#noticeMoreBtn');
          var w = document.querySelector('#noticeOldWrap');
          var n = w ? w.querySelectorAll('.ncard').length : 0;
          var expanded = btn && btn.getAttribute('aria-expanded') === 'true';
          if (expanded && w && !w.hidden && (want === 0 ? n > 0 : n >= want)) { requestAnimationFrame(function(){ resolve({ ok:true, sync:+tSync.toFixed(1), ms:+(performance.now()-t0).toFixed(1), oldCards:n }); }); return; }
          if (performance.now() - t0 > 12000) { resolve({ ok:false, ms:+(performance.now()-t0).toFixed(1), oldCards:n }); return; }
          requestAnimationFrame(step);
        }
        requestAnimationFrame(step);
      })
    """)
    pg.wait_for_timeout(300)
    nd2 = pg.evaluate("() => { var b=document.querySelector('#noticeBody'); var w=document.querySelector('#noticeOldWrap'); return { html: b?b.innerHTML.length:0, oldCards: w?w.querySelectorAll('.ncard').length:0, allCards: b?b.querySelectorAll('.ncard').length:0, aria: (document.querySelector('#noticeMoreBtn')||{}).getAttribute ? document.querySelector('#noticeMoreBtn').getAttribute('aria-expanded') : null }; }")
    res['noticeMore'] = {'ms': r2.get('ms'), 'ok': r2.get('ok'), 'oldCards': r2.get('oldCards'), 'after': nd2}
    shot(pg, shots, label + '_05_notice_old_390.png')
    pg.evaluate("() => { var b=document.getElementById('noticeCloseBtn') || document.getElementById('noticeCloseTop'); if (b) b.click(); else { var m=document.getElementById('noticeModal'); if (m) m.hidden = true; } }")
    pg.wait_for_timeout(300)

    # --- HoneyWay (예약 탭) ---
    pg.evaluate("() => window.__dietReset()")
    pg.evaluate("() => { window.jbOpenMessenger({ tab: 'friends' }); }")
    pg.wait_for_timeout(800)
    r3 = pg.evaluate(CLICK_AND_TIME_JS, {'sel': '#ch3Tabs5 [data-tab="autoreserve"]', 'check': '#v381BookRoot'})
    pg.wait_for_timeout(700)
    s3 = pg.evaluate("() => window.__dietSnap()")
    res['honeyway'] = {'ms': r3.get('ms'), 'ok': r3.get('ok'), 'moCalls': s3['moCalls'], 'moMs': s3['moMs'], 'nodes': s3['nodes'], 'longtasks': s3['longtasks'], 'longMax': s3['longMax']}
    shot(pg, shots, label + '_02_honeyway_390.png')

    # --- BeeChat (채팅 탭) ---
    pg.evaluate("() => window.__dietReset()")
    r4 = pg.evaluate(CLICK_AND_TIME_JS, {'sel': '#ch3Tabs5 [data-tab="chats"]', 'check': '#ch3Main'})
    pg.wait_for_timeout(700)
    s4 = pg.evaluate("() => window.__dietSnap()")
    res['beechat'] = {'ms': r4.get('ms'), 'ok': r4.get('ok'), 'moCalls': s4['moCalls'], 'moMs': s4['moMs'], 'nodes': s4['nodes'], 'longtasks': s4['longtasks'], 'longMax': s4['longMax']}
    shot(pg, shots, label + '_03_beechat_390.png')

    # --- 번역기 홈으로 복귀 (탭 전환) ---
    pg.evaluate("() => window.__dietReset()")
    r5 = pg.evaluate(r"""
      () => new Promise((resolve) => {
        var app = document.getElementById('ch3App');
        if (!app || app.hidden) { resolve({ ok:true, ms:0, alreadyHome:true }); return; }
        if (typeof window.jbCloseMessenger !== 'function') { resolve({ ok:false, reason:'no-close-fn' }); return; }
        var t0 = performance.now(); window.jbCloseMessenger();
        function step(){
          var a = document.getElementById('ch3App');
          if (!a || a.hidden) { requestAnimationFrame(function(){ resolve({ ok:true, ms:+(performance.now()-t0).toFixed(1) }); }); return; }
          if (performance.now() - t0 > 8000) { resolve({ ok:false, ms:+(performance.now()-t0).toFixed(1) }); return; }
          requestAnimationFrame(step);
        }
        requestAnimationFrame(step);
      })
    """)
    res['backHome'] = r5

    res['pageerrors'] = errs[:6]
    dfinal = pg.evaluate("() => window.__dietDetail()")
    res['finalDetail'] = {'mo': dfinal['mo'][:12], 'iv': dfinal['iv'][:12]}
    ctx.close()
    return res


def shot(pg, shots, name):
    try:
        pg.evaluate("() => { var m=document.getElementById('v382NudgeModal'); if (m && !m.hidden) { var bs=Array.from(m.querySelectorAll('button')); var b=bs.find(x=>/나중에/.test(x.textContent)); if (b) b.click(); else m.hidden=true; } }")
    except Exception:
        pass
    os.makedirs(shots, exist_ok=True)
    pg.screenshot(path=os.path.join(shots, name))


def run_owner(browser, shots, label):
    """1280×800 오너 모드 ON → 3분할 (v410 QA 목 하네스)"""
    H = load_v410_harness()
    ctx = browser.new_context(viewport={'width': 1280, 'height': 800}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(H['BRIDGE']); ctx.add_init_script(H['INIT_JS']); ctx.add_init_script(INSTRUMENT)
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000)
    pg.wait_for_timeout(4300)
    pg.evaluate(H['MOCK_JS']); pg.evaluate(H['MOCK2_JS'])
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(H['SEED_FN'], {'owner': True}); pg.evaluate(H['SEED2_JS'], {'owner': True})
    pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }")
    pg.wait_for_timeout(2600)
    pg.wait_for_timeout(600)
    out = {}
    pg.evaluate("() => window.__dietReset()")
    # HoneyWay → [가] → 오너 모드 ON
    pg.evaluate("() => { window.jbOpenMessenger({ tab: 'friends' }); }"); pg.wait_for_timeout(800)
    pg.evaluate("() => { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg.wait_for_timeout(1000)
    pg.evaluate("() => { var b=document.getElementById('v396FontQuickBtn'); if (b) b.click(); }"); pg.wait_for_timeout(500)
    t_on = time.time()
    pg.evaluate("() => { var t=document.getElementById('v410OwnerToggle'); if (t) t.click(); }")
    pg.wait_for_timeout(1800)
    out['ownerOn'] = pg.evaluate("() => { var s=window.__dietSnap(); return { nodes:s.nodes, bdAll:s.bdAll, bdVis:s.bdVis, dock: !!document.getElementById('v402Dock'), hw: (function(){var w=document.getElementById('v400HwWin'); return w ? !w.hidden : null;})() }; }")
    shot(pg, shots, label + '_06_owner_on_1280.png')
    # 오너 모드 ON 이면 3분할이 자동 진입한다 (tickSplit) → 상태 확인 후 캡처
    pg.wait_for_timeout(1200)
    out['split'] = pg.evaluate("() => ({ ok: !!jb402TabletDesktop.isSplit(), preset: jb402TabletDesktop.preset ? jb402TabletDesktop.preset() : '', ms: 0 })")
    out['splitSnap'] = pg.evaluate("() => { var s=window.__dietSnap(); return { nodes:s.nodes, bdAll:s.bdAll, bdVis:s.bdVis, moCalls:s.moCalls, moMs:s.moMs, moRecords:s.moRecords, longtasks:s.longtasks, longMax:s.longMax, split: (window.jb402TabletDesktop && jb402TabletDesktop.isSplit ? jb402TabletDesktop.isSplit() : null), ch3: (function(){var a=document.getElementById('ch3App'); return a? !a.hidden : null;})() }; }")
    shot(pg, shots, label + '_07_pos_3split_1280.png')
    # 3분할 토글 왕복 시간 (해제 → 재진입)
    pg.evaluate("() => { try{ document.getElementById('v402DockSplit').click(); }catch(e){} }"); pg.wait_for_timeout(500)
    pg.evaluate("() => window.__dietReset()")
    rt = pg.evaluate(r"""
      () => new Promise((resolve) => {
        var b = document.getElementById('v402DockSplit'); if (!b) { resolve({ ok:false }); return; }
        var t0 = performance.now(); b.click();
        function step(){
          if (jb402TabletDesktop.isSplit()) { requestAnimationFrame(function(){ resolve({ ok:true, ms:+(performance.now()-t0).toFixed(1) }); }); return; }
          if (performance.now() - t0 > 6000) { resolve({ ok:false, ms:+(performance.now()-t0).toFixed(1) }); return; }
          requestAnimationFrame(step);
        }
        requestAnimationFrame(step);
      })
    """)
    out['splitReenter'] = rt
    out['splitDetail'] = pg.evaluate("() => { var d = window.__dietDetail(); return { mo: d.mo.slice(0, 10) }; }")
    out['errs'] = errs[:5]
    ctx.close()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--label', default='before')
    ap.add_argument('--shots', default='/workspace/work/v413-shots')
    ap.add_argument('--out', default='')
    ap.add_argument('--cpu', type=int, default=4)
    ap.add_argument('--no-owner', action='store_true')
    ap.add_argument('--compare', nargs=2, metavar=('BEFORE', 'AFTER'))
    args = ap.parse_args()
    if args.compare:
        b = json.load(open(args.compare[0], encoding='utf-8')); a = json.load(open(args.compare[1], encoding='utf-8'))
        print_compare(b, a); return

    out = {'label': args.label, 'root': ROOT, 'cpu': args.cpu, 'ts': time.strftime('%Y-%m-%d %H:%M:%S'), 'static': static_metrics(ROOT)}
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = LD_PATH + ':' + env.get('LD_LIBRARY_PATH', '')
    with sync_playwright() as p:
        br = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None,
                               args=['--allow-file-access-from-files', '--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream'])
        out['visitor'] = run_visitor(br, out, args.shots, args.label, args.cpu)
        if not args.no_owner:
            try: out['owner'] = run_owner(br, args.shots, args.label)
            except Exception as e: out['owner'] = {'error': str(e)[:500]}
        br.close()
    path = args.out or os.path.join(args.shots, 'bench_%s.json' % args.label)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(out, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('saved', path)
    v = out.get('visitor', {}); b = v.get('boot', {})
    print('[%s] static: index %s B · modules %s B · notices %s B · archive %s B' % (args.label, out['static']['index_bytes'], out['static']['modules_total_bytes'], out['static']['notices_bytes'], out['static']['notices_archive_bytes']))
    print('  boot: dcl %sms load %sms bootDone %sms fcp %sms | nodes %s | MO inst %s calls %s ms %s | bd %s/%s | longtasks %s/%sms max %sms' % (
        b.get('navDcl'), b.get('navLoad'), b.get('bootDoneAt'), b.get('fcp'), b.get('nodes'), b.get('moInstances'), b.get('moCalls'), b.get('moMs'), b.get('bdVis'), b.get('bdAll'), b.get('longtasks'), b.get('longMs'), b.get('longMax')))
    print('  idle5s: MO calls %s ms %s · iv calls %s ms %s · to %s · longtasks %s ms %s' % (v.get('idle5s', {}).get('moCalls'), v.get('idle5s', {}).get('moMs'), v.get('idle5s', {}).get('ivCalls'), v.get('idle5s', {}).get('ivMs'), v.get('idle5s', {}).get('to'), v.get('idle5s', {}).get('longtasks'), v.get('idle5s', {}).get('longMs')))
    print('  notice: open %sms cards %s | more %sms old %s | hw %sms | chat %sms' % (v.get('noticeOpen', {}).get('ms'), v.get('noticeOpen', {}).get('detail', {}).get('cards'), v.get('noticeMore', {}).get('ms'), v.get('noticeMore', {}).get('oldCards'), v.get('honeyway', {}).get('ms'), v.get('beechat', {}).get('ms')))
    if out.get('owner'):
        print('  owner: split %s snap %s' % (out['owner'].get('split'), out['owner'].get('splitSnap')))


def print_compare(b, a):
    sb = b['static']; sa = a['static']
    rows = [
        ('index.html B', sb['index_bytes'], sa['index_bytes']),
        ('modules 합계 B', sb['modules_total_bytes'], sa['modules_total_bytes']),
        ('notices.js B', sb['notices_bytes'], sa['notices_bytes']),
        ('notices-archive.js B', sb.get('notices_archive_bytes', 0), sa.get('notices_archive_bytes', 0)),
        ('MutationObserver 문자열', sb['mo_mentions'], sa['mo_mentions']),
        ('backdrop-filter 문자열', sb['backdrop_filter_mentions'], sa['backdrop_filter_mentions']),
    ]
    vb = b['visitor']; va = a['visitor']
    bb = vb['boot']; ba = va['boot']
    rows += [
        ('boot: DCL ms', bb.get('navDcl'), ba.get('navDcl')),
        ('boot: load ms', bb.get('navLoad'), ba.get('navLoad')),
        ('boot: __bootDone ms', bb.get('bootDoneAt'), ba.get('bootDoneAt')),
        ('boot: FCP ms', bb.get('fcp'), ba.get('fcp')),
        ('boot: DOM 노드', bb.get('nodes'), ba.get('nodes')),
        ('boot: MO 콜백 수', bb.get('moCalls'), ba.get('moCalls')),
        ('boot: MO 콜백 ms', bb.get('moMs'), ba.get('moMs')),
        ('boot: MO 레코드', bb.get('moRecords'), ba.get('moRecords')),
        ('boot: MO 인스턴스', bb.get('moInstances'), ba.get('moInstances')),
        ('boot: backdrop-filter 보임/전체', '%s/%s' % (bb.get('bdVis'), bb.get('bdAll')), '%s/%s' % (ba.get('bdVis'), ba.get('bdAll'))),
        ('boot: 보임 블러 반경 합 px', bb.get('bdVisBlurSum'), ba.get('bdVisBlurSum')),
        ('boot: 보임 블러 면적 px2', bb.get('bdVisArea'), ba.get('bdVisArea')),
        ('boot: 보임 큰블러(>=8px) 수', bb.get('bdLarge'), ba.get('bdLarge')),
        ('boot: longtask 수', bb.get('longtasks'), ba.get('longtasks')),
        ('boot: longtask 합 ms', bb.get('longMs'), ba.get('longMs')),
        ('boot: longtask 최대 ms', bb.get('longMax'), ba.get('longMax')),
        ('idle 5s: MO 콜백 수', vb['idle5s'].get('moCalls'), va['idle5s'].get('moCalls')),
        ('idle 5s: MO ms', vb['idle5s'].get('moMs'), va['idle5s'].get('moMs')),
        ('idle 5s: setInterval 콜백', vb['idle5s'].get('ivCalls'), va['idle5s'].get('ivCalls')),
        ('idle 5s: setInterval ms', vb['idle5s'].get('ivMs'), va['idle5s'].get('ivMs')),
        ('idle 5s: setTimeout 수', vb['idle5s'].get('to'), va['idle5s'].get('to')),
        ('idle 5s: longtask ms', vb['idle5s'].get('longMs'), va['idle5s'].get('longMs')),
        ('공지 열기 ms', vb['noticeOpen'].get('ms'), va['noticeOpen'].get('ms')),
        ('공지 카드(초기)', vb['noticeOpen'].get('detail', {}).get('cards'), va['noticeOpen'].get('detail', {}).get('cards')),
        ('이전 공지 더 보기 ms', vb['noticeMore'].get('ms'), va['noticeMore'].get('ms')),
        ('이전 공지 카드 수', vb['noticeMore'].get('oldCards'), va['noticeMore'].get('oldCards')),
        ('HoneyWay 전환 ms', vb['honeyway'].get('ms'), va['honeyway'].get('ms')),
        ('BeeChat 전환 ms', vb['beechat'].get('ms'), va['beechat'].get('ms')),
    ]
    if b.get('owner') and a.get('owner') and 'splitSnap' in b['owner'] and 'splitSnap' in a['owner']:
        rows += [
            ('오너 3분할 재진입 ms', b['owner'].get('splitReenter', {}).get('ms'), a['owner'].get('splitReenter', {}).get('ms')),
            ('오너 3분할 DOM 노드', b['owner']['splitSnap'].get('nodes'), a['owner']['splitSnap'].get('nodes')),
            ('오너 3분할 블러 보임/전체', '%s/%s' % (b['owner']['splitSnap'].get('bdVis'), b['owner']['splitSnap'].get('bdAll')), '%s/%s' % (a['owner']['splitSnap'].get('bdVis'), a['owner']['splitSnap'].get('bdAll'))),
        ]
    print('%-30s %14s %14s %12s' % ('item', 'before', 'after', 'delta'))
    for k, x, y in rows:
        try: d = y - x
        except Exception: d = ''
        print('%-30s %14s %14s %12s' % (k, x, y, d))


if __name__ == '__main__':
    main()
