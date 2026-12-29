#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v390 성능 검사 — BeeChat(채팅) → 단체방 → 예약 → 채팅 전환 속도·누수 측정 (BEFORE/AFTER 비교용)

  측정 항목
    · 탭 클릭 → 화면 표시 완료 ms (초기 1회 + 30회 반복, 전환별 평균·최대·30회차)
    · DOM 노드 수 (시작 / 끝 / 증가량)
    · MutationObserver 콜백 호출 횟수·레코드 수·소요 ms (상위 site)
    · activity 중 setInterval: 살아 있는 수 · 생성/해제 수 · 콜백 횟수 · 소요 ms · 초당 콜백
    · long task(>50ms) 수 · 총 ms · 최대 ms (전환 구간만, 부팅 제외)
    · 이벤트 리스너 추가/제거 (element · document · window · body)
    · fetch 호출 수 (전환 구간)
    · pageerror 0

  환경
    · 390×844 모바일 · CPU 4x throttling · mock fetch 지연 250ms (실기기 네트워크 대기 재현)
    · 데이터셋: 가게 8곳(사진 3장씩) · 친구 10명(사진 아바타) · 1:1 방 4 · 단체방 5

  실행
    LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v390_perf_tab_switch.py --json out.json
    (BEFORE 측정) JB390_ROOT=/workspace/work/translator-voice-v389 python3 tests/v390_perf_tab_switch.py --json before.json
    (비교) python3 tests/v390_perf_tab_switch.py --compare before.json --json after.json
"""
import argparse, base64, io, json, os, sys, time
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get('JB390_ROOT') or os.path.dirname(HERE)
SRC_TESTS = os.path.join(ROOT, 'tests')
INDEX = os.path.join(ROOT, 'index.html')
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
LD_PATH = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu'


def data_url(img, q=60):
    b = io.BytesIO(); img.save(b, 'JPEG', quality=q)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()


def make_photos():
    sp = []
    for seed in range(1, 9):
        im = Image.new('RGB', (640, 480), ((seed * 53) % 200 + 40, (seed * 97) % 200 + 40, (seed * 31) % 200 + 40))
        d = ImageDraw.Draw(im)
        for i in range(12):
            y = (seed * 17 + i * 29) % 400
            d.rectangle([i * 50, y, i * 50 + 40, y + 60], fill=((seed + i) * 40 % 255, (seed * 7 + i) * 90 % 255, (seed * 3 + i) * 70 % 255))
        sp.append(data_url(im))
    av = []
    for seed in range(1, 11):
        im = Image.new('RGB', (128, 128), ((seed * 83) % 220 + 30, (seed * 47) % 220 + 30, (seed * 61) % 220 + 30))
        ImageDraw.Draw(im).ellipse([24, 24, 104, 104], fill=((seed * 11) % 255, (seed * 13) % 255, (seed * 17) % 255))
        av.append(data_url(im, 70))
    return sp, av


SHOP_PHOTOS, AVATARS = make_photos()

src389 = open(os.path.join(SRC_TESTS, 'v389_qa_owner_window_alerts_beechat.py'), encoding='utf-8').read()
CH3_STUB = src389.split('CH3_STUB = r"""', 1)[1].split('"""', 1)[0]
src381 = open(os.path.join(SRC_TESTS, 'v381_qa_real_server_owner_booking.py'), encoding='utf-8').read()
MOCK_JS = src381.split('MOCK_JS = r"""', 1)[1].split('"""', 1)[0]
MOCK_JS = MOCK_JS.replace("var out = { shopId: s.shopId, name: s.name,", "var out = { shopId: s.shopId, ownerUid: s.ownerUid, name: s.name,")
MOCK_JS = MOCK_JS.replace(
    "couponText: s.couponText, status: s.status",
    "couponText: s.couponText, hours: s.hours || '', promoBenefitText: s.promoBenefitText || '', introBlocks: s.introBlocks || [], promoVideo: s.promoVideo || '', promoVideoLink: s.promoVideoLink || '', promoVideoKind: s.promoVideoKind || '', status: s.status"
)
MOCK_JS = MOCK_JS.replace("tier: s.tier, ratingAvg: 0, ratingCount: 0", "tier: s.tier, ratingAvg: s.ratingAvg || 0, ratingCount: s.ratingCount || 0")
MOCK_JS = MOCK_JS.replace(
    "if (mode === 'owner' || mode === 'detail') out.photos = (s.photos || []).slice(); else out.cover = (s.photos || [])[0] || '';",
    "out.cover = s.cover || (s.photos || [])[0] || ''; if (mode === 'owner' || mode === 'detail') out.photos = (s.photos || []).slice();"
)
FILES_STUB = r"""
      var mfile = p.match(/^\/ch3\/files\/([^\/]+)$/);
      if (mfile && method === 'GET') { var avd = (window.__AVATARS || {})[decodeURIComponent(mfile[1])]; if (avd) return Promise.resolve(J({ ok: true, file: { mime: 'image/jpeg' }, data: avd })); }
"""
MOCK_JS = MOCK_JS.replace("      return Promise.resolve(J({ ok: false, error: 'not_found' }, 404));\n    } catch (e)", CH3_STUB + FILES_STUB + "      return Promise.resolve(J({ ok: false, error: 'not_found' }, 404));\n    } catch (e)")
assert 'ch3calls' in MOCK_JS
BRIDGE = src389.split('BRIDGE = r"""', 1)[1].split('"""', 1)[0]

INIT_JS = ("try{localStorage.setItem('ui_lang_v1','ko');localStorage.setItem('jb_ch3_session','sess_v390_0123456789abcdef');"
           "localStorage.setItem('jb318_tier','premium');localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');"
           "localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');localStorage.setItem('jb265_first_seen_v1','1');"
           "localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');"
           "localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');localStorage.setItem('jb342_qr_hint_v1','1');}catch(e){}")

SEED_JS = r"""
() => {
  const st = window.__MOCK; const now = Date.now(); const SP = window.__SHOP_PHOTOS;
  function pad(n){ return String(n).padStart(2,'0'); }
  function pd(n){ var d=new Date(); d.setDate(d.getDate()+n); return d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate()); }
  window.__pd = pd;
  st.shops = {}; st.index = []; st.sched = {}; st.bookings = {}; st.order = [];
  for (var i = 0; i < 8; i++) {
    var id = 'shp_' + i;
    st.shops[id] = { shopId:id, ownerUid:'ac_o'+i, name:'방콕 가게 '+i, category:'etc', region:'방콕', city:'방콕', address:'방콕시 무슨동 '+i, localAddress:'', landmark:'방콕 아속', lat:null, lng:null, mapUrl:'', hours:'매일 10:00-22:00', description:'방콕 아속 가게 '+i, photos:[SP[i],SP[(i+1)%8],SP[(i+2)%8]], cover:SP[i], avgReplyMinutes:30, cancelPolicy:'', noShowNotice:'', couponText:'', promoBenefitText:'', introBlocks:[], ratingAvg:0, ratingCount:0, sections:[{id:'sec_'+i,name:'마사지',enabled:true,items:[{id:'itm_'+i,name:'타이 마사지 60분',durationMin:60,price:400,currency:'THB',quoteOnly:false,description:''}]}], status:'active', tier:'general', createdAt:now, updatedAt:now };
    st.index.push(id);
    for (var k=0;k<8;k++) st.sched[id+'|sec_'+i+'|'+pd(k)] = { shopId:id, sectionId:'sec_'+i, date:pd(k), slots:[{time:'10:00',capacity:5,reserved:0,open:true},{time:'14:00',capacity:5,reserved:1,open:true}], updatedAt:now };
  }
  st.ch3calls = []; st.airdrops = []; st.nearItems = []; st.nearMode = '';
  st.ch3profile = { userId:'ac_me', nickname:'준', country:'KR', handle:'jun' };
  st.ch3friends = [];
  for (var f = 0; f < 10; f++) st.ch3friends.push({ userId:'ac_f'+f, nickname:'친구'+f, country: f%2? 'KR':'TH', handle:'fr'+f, avatar: f%2 ? { type:'photo', fileId:'av_'+f } : { type:'character', character:'coffee' } });
  st.ch3freqs = [];
  st.ch3rooms = {};
  for (var r = 0; r < 4; r++) st.ch3rooms['dm_'+r] = { roomId:'dm_'+r, type:'dm', name:'', owner:'', peer:{ userId:'ac_f'+r, nickname:'친구'+r, country:'KR', avatar: r%2 ? { type:'photo', fileId:'av_'+r } : { type:'character', character:'coffee' } }, state:'accepted', seq:1, lastAt:now-1000*(r+1), lastMessage:{ from:'ac_f'+r, type:'text', preview:'안녕하세요 '+r, at:now-1000*(r+1), seq:1 }, unread: r, members:['ac_me','ac_f'+r] };
  for (var g = 0; g < 5; g++) st.ch3rooms['rm_g'+g] = { roomId:'rm_g'+g, type:'group', name:'단체방 '+g, owner:'ac_f'+g, members:['ac_me','ac_f'+g], memberCount:2+g, state:'accepted', seq:1, lastAt:now-2000*(g+1), lastMessage:{ from:'ac_f'+g, type:'text', preview:'단체 메시지 '+g, at:now-2000*(g+1), seq:1 }, unread:0, avatar: g%2 ? { type:'photo', fileId:'av_'+(g+4) } : null };
  st.calls = [];
}
"""

INSTRUMENT = r"""
(() => {
  if (window.__perf) return;
  const P = window.__perf = {
    mos: [], moSeq: 0, moCalls: 0, moRecords: 0, moMs: 0,
    intervals: [], intervalSeq: 0, liveIntervals: {}, ivCreated: 0, ivCleared: 0, ivCalls: 0, ivMs: 0,
    timeouts: 0, timeoutRun: 0,
    rafs: 0, fetches: [],
    lisEl: 0, lisDoc: 0, lisWin: 0, lisBody: 0, lisRemoved: 0,
    longtasks: 0, longMs: 0, longMax: 0, longList: [],
    t0: performance.now()
  };
  function site(){
    try {
      var st = (new Error()).stack || '';
      var lines = st.split('\n');
      for (var i = 0; i < lines.length; i++) {
        var l = lines[i];
        if (l.indexOf('modules/') >= 0) return l.replace(/^.*?modules\//, 'modules/').split(')')[0].trim();
        if (l.indexOf('index.html') >= 0) return l.replace(/^.*?index\.html/, 'index.html').split(')')[0].trim();
      }
    } catch(e) {}
    return '(inline)';
  }
  function shortSite(s){ return s.split(':').slice(0,2).join(':'); }
  function desc(t){
    try {
      if (!t) return '';
      if (t === document.body) return 'body';
      if (t === document.documentElement) return 'html';
      if (t.id) return '#' + t.id;
      return (t.tagName || '?').toLowerCase() + (t.className && typeof t.className === 'string' ? '.' + t.className.split(' ')[0] : '');
    } catch(e){ return ''; }
  }
  var _MO = window.MutationObserver;
  if (_MO) {
    window.MutationObserver = class extends _MO {
      constructor(cb){
        var rec = { id: ++P.moSeq, site: shortSite(site()), calls: 0, records: 0, ms: 0, target: '', opts: '' };
        super(function(rs, ob){
          var t0 = performance.now();
          try { return cb(rs, ob); }
          finally { var dt = performance.now() - t0; rec.calls++; rec.records += (rs ? rs.length : 0); rec.ms += dt; P.moCalls++; P.moRecords += (rs ? rs.length : 0); P.moMs += dt; }
        });
        this.__rec = rec;
        P.mos.push(rec);
      }
      observe(target, opts){ try { this.__rec.target = desc(target); this.__rec.opts = JSON.stringify(opts); } catch(e){} return super.observe(target, opts); }
    };
  }
  var _si = window.setInterval, _ci = window.clearInterval;
  window.setInterval = function(fn, ms){
    var rec = { id: ++P.intervalSeq, site: shortSite(site()), ms: ms, calls: 0, cost: 0, alive: true, realId: 0 };
    var wrapped = (typeof fn === 'function') ? function(){
      var t0 = performance.now();
      try { return fn.apply(this, arguments); }
      finally { var dt = performance.now() - t0; rec.calls++; rec.cost += dt; P.ivCalls++; P.ivMs += dt; }
    } : fn;
    var id = _si.call(window, wrapped, ms);
    rec.realId = id; P.ivCreated++;
    P.intervals.push(rec); P.liveIntervals[id] = rec;
    return id;
  };
  window.clearInterval = function(id){
    var r = P.liveIntervals[id];
    if (r) { r.alive = false; delete P.liveIntervals[id]; P.ivCleared++; }
    return _ci.call(window, id);
  };
  var _st = window.setTimeout;
  window.setTimeout = function(fn, ms){ P.timeouts++; return _st.call(window, function(){ P.timeoutRun++; return typeof fn === 'function' ? fn.apply(this, arguments) : 0; }, ms); };
  var _raf = window.requestAnimationFrame;
  window.requestAnimationFrame = function(cb){ P.rafs++; return _raf.call(window, cb); };
  try {
    var et = EventTarget.prototype; var _add = et.addEventListener, _rem = et.removeEventListener;
    et.addEventListener = function(){
      if (this === document) P.lisDoc++; else if (this === window) P.lisWin++;
      else if (this === document.body || this === document.documentElement) P.lisBody++; else P.lisEl++;
      return _add.apply(this, arguments);
    };
    et.removeEventListener = function(){ P.lisRemoved++; return _rem.apply(this, arguments); };
  } catch(e) {}
  try {
    var po = new PerformanceObserver(function(list){
      var es = list.getEntries();
      for (var i = 0; i < es.length; i++) { P.longtasks++; P.longMs += es[i].duration; if (es[i].duration > P.longMax) P.longMax = es[i].duration; P.longList.push(Math.round(es[i].duration)); }
    });
    po.observe({ entryTypes: ['longtask'] });
  } catch(e) {}
  window.__perfSnap = function(){
    var alive = 0; for (var k in P.liveIntervals) alive++;
    return {
      nodes: document.querySelectorAll('*').length,
      moCount: P.mos.length, moCalls: P.moCalls, moRecords: P.moRecords, moMs: Math.round(P.moMs),
      ivAlive: alive, ivCreated: P.ivCreated, ivCleared: P.ivCleared, ivCalls: P.ivCalls, ivMs: Math.round(P.ivMs),
      timeouts: P.timeouts, timeoutRun: P.timeoutRun, rafs: P.rafs,
      fetches: P.fetches.length,
      lisEl: P.lisEl, lisDoc: P.lisDoc, lisWin: P.lisWin, lisBody: P.lisBody, lisRemoved: P.lisRemoved,
      longtasks: P.longtasks, longMs: Math.round(P.longMs), longMax: Math.round(P.longMax)
    };
  };
  window.__perfDetail = function(){
    var mo = {}; P.mos.forEach(function(r){ var k = r.site + ' ' + r.target; if (!mo[k]) mo[k] = { site: r.site, target: r.target, opts: r.opts, calls: 0, records: 0, ms: 0 }; mo[k].calls += r.calls; mo[k].records += r.records; mo[k].ms += r.ms; });
    var iv = {}; P.intervals.forEach(function(r){ if (!r.alive) return; var k = r.site + ' @' + r.ms; if (!iv[k]) iv[k] = { site: r.site, ms: r.ms, alive: 0, calls: 0, cost: 0 }; iv[k].alive++; iv[k].calls += r.calls; iv[k].cost += r.cost; });
    var fa = {}; P.intervals.forEach(function(r){ var k = r.site + ' @' + r.ms; fa[k] = (fa[k]||0) + 1; });
    return {
      mo: Object.keys(mo).map(function(k){ return mo[k]; }).sort(function(a,b){ return b.calls - a.calls; }).slice(0, 12),
      ivAliveBySite: Object.keys(iv).map(function(k){ return iv[k]; }).sort(function(a,b){ return b.cost - a.cost; }).slice(0, 15),
      ivAllBySite: fa,
      longList: P.longList.slice(0),
      longMax: P.longMax, longMs: P.longMs, longtasks: P.longtasks
    };
  };
})();
"""

FETCH_WRAP = r"""
() => {
  const P = window.__perf;
  const orig = window.fetch;
  window.__netDelay = 0;
  window.fetch = function(url, opt){
    let path = String(url).replace('https://june-bee-ai.junseongwon544.workers.dev', '');
    P.fetches.push(path);
    const pr = orig.apply(this, arguments);
    const d = window.__netDelay | 0;
    if (d > 0) return new Promise(function(res){ setTimeout(function(){ res(pr); }, d); });
    return pr;
  };
}
"""

SWITCH_JS = r"""
(tab) => new Promise((resolve) => {
  function visibleNow(){
    var app = document.getElementById('ch3App');
    if (!app || app.hidden) return false;
    var on = document.querySelector('#ch3Tabs5 .ch3-tab.on');
    if (!on || on.getAttribute('data-tab') !== tab) return false;
    if (tab === 'groups') { var g = document.getElementById('v366GroupsRoot'); return !!g && !g.hidden; }
    if (tab === 'autoreserve') { return !!document.getElementById('v381BookRoot'); }
    if (tab === 'chats') { return !!document.getElementById('ch3Main'); }
    return true;
  }
  var btn = document.querySelector('#ch3Tabs5 .ch3-tab[data-tab="' + tab + '"]');
  if (!btn) { resolve({ ok: false, reason: 'no-btn' }); return; }
  var t0 = performance.now();
  btn.click();
  var syncMs = performance.now() - t0;
  var frames = 0;
  function step(){
    frames++;
    if (visibleNow()) {
      var domMs = performance.now() - t0;
      requestAnimationFrame(function(){
        resolve({ ok: true, ms: +(performance.now() - t0).toFixed(1), domMs: +domMs.toFixed(1), syncMs: +syncMs.toFixed(1), frames: frames });
      });
      return;
    }
    if (performance.now() - t0 > 20000) { resolve({ ok: false, reason: 'timeout', ms: +(performance.now() - t0).toFixed(1) }); return; }
    requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
})
"""

TRANSITIONS = [('groups', '채팅→단체방', 'chats→groups'), ('autoreserve', '단체방→예약', 'groups→reserve'), ('chats', '예약→채팅', 'reserve→chats')]


def run(args):
    net = args.net
    cpu = args.cpu
    iters = args.iters
    result = {'root': ROOT, 'net_ms': net, 'cpu': cpu, 'iters': iters, 'ts': time.strftime('%Y-%m-%d %H:%M:%S')}
    with sync_playwright() as p:
        env = dict(os.environ); env['LD_LIBRARY_PATH'] = LD_PATH + ':' + env.get('LD_LIBRARY_PATH', '')
        browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None,
                                    args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--allow-file-access-from-files',
                                          '--autoplay-policy=no-user-gesture-required'])
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Seoul')
        ctx.add_init_script(BRIDGE); ctx.add_init_script(INSTRUMENT); ctx.add_init_script(INIT_JS)
        ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        cdp = ctx.new_cdp_session(pg)
        if cpu > 1:
            cdp.send('Emulation.setCPUThrottlingRate', {'rate': cpu})
        pg.goto('file://' + INDEX); pg.wait_for_timeout(4200)
        pg.evaluate(MOCK_JS)
        pg.evaluate("(d) => { window.__SHOP_PHOTOS = d.s; window.__AVATARS = d.a; }", {'s': SHOP_PHOTOS, 'a': AVATARS})
        pg.evaluate(SEED_JS)
        pg.evaluate(FETCH_WRAP)
        pg.evaluate("(d) => { window.__netDelay = d; }", net)
        pg.wait_for_timeout(300)

        # 부팅 상태
        boot = pg.evaluate("() => window.__perfSnap()")
        pg.evaluate("() => { window.jbOpenMessenger({ tab: 'chats' }); }")
        pg.wait_for_timeout(1800)
        pg.evaluate("() => { try{ const m=document.getElementById('v382NudgeModal'); if(m) m.hidden=true; }catch(e){} }")
        pg.wait_for_timeout(200)
        # 측정 기준점 (부팅 longtask 제외)
        baseline = pg.evaluate("() => window.__perfSnap()")
        detail0 = pg.evaluate("() => window.__perfDetail()")
        t_start = time.time()

        times = {key: [] for _, _, key in TRANSITIONS}
        rows = []
        snaps = []
        n_rounds = 1 + iters
        for rd in range(n_rounds):
            for tab, ko, key in TRANSITIONS:
                r = pg.evaluate(SWITCH_JS, tab)
                times[key].append(r)
                pg.wait_for_timeout(400)   # 사람이 다음 탭을 누르기 전 여유 (배경 갱신 완료 대기)
            snap = pg.evaluate("() => window.__perfSnap()")
            snaps.append(snap)
            rows.append({'round': rd + 1, 'ms': {key: (times[key][-1].get('ms') if times[key][-1].get('ok') else -1) for _, _, key in TRANSITIONS}, 'nodes': snap['nodes'], 'moCalls': snap['moCalls'], 'ivAlive': snap['ivAlive'], 'longtasks': snap['longtasks'], 'fetches': snap['fetches']})
            if args.verbose:
                print('round %2d: %s | nodes=%d moCalls=%d ivAlive=%d long=%d fetch=%d' % (
                    rd + 1, ' '.join('%s=%s' % (key, (times[key][-1].get('ms') if times[key][-1].get('ok') else 'X')) for _, _, key in TRANSITIONS),
                    snap['nodes'], snap['moCalls'], snap['ivAlive'], snap['longtasks'], snap['fetches']))
        elapsed = time.time() - t_start
        final = pg.evaluate("() => window.__perfSnap()")
        detail1 = pg.evaluate("() => window.__perfDetail()")
        ok_all = all(all(x.get('ok') for x in v) for v in times.values())
        result['ok'] = bool(ok_all)
        result['errors'] = errs[:5]
        result['elapsed_s'] = round(elapsed, 1)

        # 전환별 통계
        stat = {}
        for tab, ko, key in TRANSITIONS:
            vals = [x.get('ms', -1) for x in times[key]]
            doms = [x.get('domMs', -1) for x in times[key]]
            first = vals[0]; rest = vals[1:]
            stat[key] = {
                'ko': ko, 'initial': round(first, 1), 'avg': round(sum(rest) / len(rest), 1) if rest else -1,
                'max': round(max(vals), 1), 'last30': round(vals[-1], 1), 'min': round(min(vals), 1),
                'avg_dom': round(sum(doms[1:]) / len(doms[1:]), 1) if len(doms) > 1 else -1,
                'ok': sum(1 for x in times[key] if x.get('ok')), 'n': len(vals),
            }
        result['stat'] = stat
        all_rest = [x.get('ms', -1) for v in times.values() for x in v[1:]]
        result['overall'] = {'avg': round(sum(all_rest) / len(all_rest), 1), 'max': round(max(all_rest), 1), 'last30': round(max(v[-1].get('ms', -1) for v in times.values()), 1)}
        result['boot'] = boot
        result['baseline'] = baseline
        result['final'] = final
        result['delta'] = {k: final[k] - baseline[k] for k in final if isinstance(final[k], (int, float))}
        result['nodes_growth'] = final['nodes'] - snaps[0]['nodes'] if snaps else 0
        result['nodes_first_round'] = snaps[0]['nodes'] if snaps else None
        result['rows'] = rows
        result['mo_top'] = detail1['mo']
        result['iv_top'] = detail1['ivAliveBySite']
        result['iv_all_by_site'] = detail1['ivAllBySite']
        llist = detail1['longList'][baseline['longtasks']:]
        result['long_list'] = llist
        result['long_after_baseline'] = {'count': len(llist), 'ms': sum(llist), 'max': max(llist) if llist else 0}
        result['mo_total_observers'] = final['moCount']
        browser.close()
    return result


def fmt_row(name, b, a):
    return '%-12s | %10s | %10s | %8s' % (name, b, a, ('%+.0f%%' % ((a / b - 1) * 100)) if (isinstance(b, (int, float)) and b) else '-')


def print_report(r, compare=None):
    print('\n' + '=' * 78)
    print('v390 PERFORMANCE — BeeChat 탭 전환 (390×844 · CPU %sx · net %dms · 반복 %d회)  root=%s' % (r['cpu'], r['net_ms'], r['iters'], r['root']))
    print('=' * 78)
    print('\n[전환 속도 — 탭 클릭 → 화면 표시(그린 프레임) ms]')
    print('%-14s %10s %10s %10s %10s' % ('전환', '초기', '평균(2~)', '최대', '30회차'))
    for _, ko, key in TRANSITIONS:
        s = r['stat'][key]; print('%-14s %10s %10s %10s %10s' % (ko, s['initial'], s['avg'], s['max'], s['last30']))
    print('%-14s %10s %10s %10s %10s' % ('전체(평균/최대)', '-', r['overall']['avg'], r['overall']['max'], r['overall']['last30']))
    b, f = r['baseline'], r['final']
    d = r['delta']
    print('\n[누수 · 부하 — 부팅 후 측정 구간(%.0fs) 변화]' % r['elapsed_s'])
    print('  DOM 노드        : 시작 %d → 끝 %d (증가 %+d)' % (f['nodes'], f['nodes'], r['nodes_growth']))
    print('  MutationObserver: 관찰자 %d개 · 콜백 %d회 · 레코드 %d개 · %.0f ms' % (f['moCount'], d['moCalls'], d['moRecords'], d['moMs']))
    print('  setInterval     : 살아있음 %d → %d (생성 %d / 해제 %d) · 콜백 %d회 · %.0f ms (%.1f 콜백/초)' % (b['ivAlive'], f['ivAlive'], d['ivCreated'], d['ivCleared'], d['ivCalls'], d['ivMs'], d['ivCalls'] / max(r['elapsed_s'], 1)))
    print('  long task(>50ms): %d회 · 총 %.0f ms · 최대 %.0f ms  (목록 %s)' % (r['long_after_baseline']['count'], r['long_after_baseline']['ms'], r['long_after_baseline']['max'], r['long_list'][-10:]))
    print('  리스너 추가     : element +%d · document +%d · window +%d · body +%d · 해제 %d' % (d['lisEl'], d['lisDoc'], d['lisWin'], d['lisBody'], d['lisRemoved']))
    print('  fetch           : %d회' % d['fetches'])
    print('  pageerror       : %d' % len(r['errors']))
    if r['errors']: print('   ', r['errors'][:3])
    print('\n[상위 MutationObserver site]')
    for m in r['mo_top'][:8]:
        print('  %4d회 %5d레코드 %4.0fms  %-28s target=%-16s opts=%s' % (m['calls'], m['records'], m['ms'], m['site'], m['target'], m['opts'][:70]))
    print('\n[setInterval — 살아 있는 타이머 소요시간 상위]')
    for iv in r['iv_top'][:12]:
        print('  %4d회 %5.0fms  %-30s @%dms' % (iv['calls'], iv['cost'], iv['site'], iv['ms']))
    print('\n[전환별 소요시간 2~끝 분포 요약]')
    for _, ko, key in TRANSITIONS:
        print('  %-14s avg=%s max=%s last=%s ok=%d/%d' % (ko, r['stat'][key]['avg'], r['stat'][key]['max'], r['stat'][key]['last30'], r['stat'][key]['ok'], r['stat'][key]['n']))

    if compare:
        b = compare
        print('\n' + '=' * 78)
        print('BEFORE vs AFTER')
        print('=' * 78)
        print('%-22s %12s %12s %10s' % ('항목', 'BEFORE', 'AFTER', '변화'))
        print(fmt_row('초기 전환 평균(ms)', round(sum(b['stat'][k]['initial'] for _, _, k in TRANSITIONS) / 3, 1), round(sum(r['stat'][k]['initial'] for _, _, k in TRANSITIONS) / 3, 1)))
        print(fmt_row('평균 전환(ms)', b['overall']['avg'], r['overall']['avg']))
        print(fmt_row('최대 전환(ms)', b['overall']['max'], r['overall']['max']))
        print(fmt_row('30회차 최대(ms)', b['overall']['last30'], r['overall']['last30']))
        for _, ko, key in TRANSITIONS:
            print(fmt_row('  ' + ko + ' 평균', b['stat'][key]['avg'], r['stat'][key]['avg']))
        print(fmt_row('long task 수', b['long_after_baseline']['count'], r['long_after_baseline']['count']))
        print(fmt_row('long task 총 ms', b['long_after_baseline']['ms'], r['long_after_baseline']['ms']))
        print(fmt_row('MO 콜백 수', b['delta']['moCalls'], r['delta']['moCalls']))
        print(fmt_row('MO 레코드 수', b['delta']['moRecords'], r['delta']['moRecords']))
        print(fmt_row('MO 소요 ms', b['delta']['moMs'], r['delta']['moMs']))
        print(fmt_row('setInterval 살아있음', b['final']['ivAlive'], r['final']['ivAlive']))
        print(fmt_row('setInterval 콜백 수', b['delta']['ivCalls'], r['delta']['ivCalls']))
        print(fmt_row('setInterval 소요 ms', b['delta']['ivMs'], r['delta']['ivMs']))
        print(fmt_row('DOM 노드 증가', b['nodes_growth'], r['nodes_growth']))
        print(fmt_row('리스너(element) 추가', b['delta']['lisEl'], r['delta']['lisEl']))
        print(fmt_row('fetch 수', b['delta']['fetches'], r['delta']['fetches']))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--net', type=int, default=250)
    ap.add_argument('--cpu', type=float, default=4)
    ap.add_argument('--iters', type=int, default=30)
    ap.add_argument('--json', default='')
    ap.add_argument('--compare', default='')
    ap.add_argument('--verbose', action='store_true')
    args = ap.parse_args()
    r = run(args)
    print_report(r)
    if args.compare and os.path.exists(args.compare):
        before = json.load(open(args.compare, encoding='utf-8'))
        print_report(r, before)
    if args.json:
        json.dump(r, open(args.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('\n저장:', args.json)
    sys.exit(0 if r.get('ok') else 1)


if __name__ == '__main__':
    main()
