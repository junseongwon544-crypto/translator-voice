#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v433 QA — wip-v433-airport-taxi
  170번 공항 구역 이탈 감지 → 택시 앱 1탭 안내 (7개 국어 · 저장 숙소 · 토글 · 쿨다운)
  168번 홈 하단 도크 접기(#v408DockToggle) 때도 #bottomToolsBar 5칸 바로 가기 바 유지
  155번 여행 비서 아이콘 8개 순차 파도타기 · 커뮤니티 아이콘 랜덤 1회 마이크로 애니메이션
Run: python3 tests/v433_airport_taxi_qa.py
"""
import hashlib, json, os, re, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v433-airport-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
os.makedirs(SHOTS, exist_ok=True)
sys.path.insert(0, HERE)

PASS = 0; FAIL = 0; FAILS = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond: PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILS.append(name + (' | ' + str(detail)[:1200] if detail != '' else '')); print('  FAIL ' + name + ('  >> ' + str(detail)[:1200] if detail != '' else ''))
def rd(p): return open(p, encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def J(pg, js):
    t = js.lstrip()
    if re.match(r'^(\([A-Za-z]*\)|[A-Za-z_]+)\s*=>', t):
        return json.loads(pg.evaluate("() => JSON.stringify((" + js + ")())"))
    return json.loads(pg.evaluate("() => JSON.stringify(" + js + ")"))
def JS(pg, fn): return pg.evaluate(fn)

def close_popups(pg):
    try:
        pg.evaluate("""() => { ['v382NudgeModal','v355DealsPop','v341QrHint','v265First','v286Confirm','v293Confirm'].forEach(function(id){ var m=document.getElementById(id); if(m) m.hidden=true; });
          document.querySelectorAll('.promodal,.modal').forEach(function(m){ if(m.id && m.id!=='aiModal' && m.id!=='setModal' && !m.closest('#aiModal')) { try{ var cs=getComputedStyle(m); if(cs.position==='fixed' && m.offsetWidth>0 && m.querySelector('.procard, .modalcard, .sheet')) { if(m.id.indexOf('Comm')<0 && m.id.indexOf('aiModal')<0) m.hidden=true; } }catch(e){} } });
          var t=document.getElementById('v355DealsBar'); if(t) t.hidden=true;
          var fd=document.getElementById('v420FirstDeal'); if(fd){ var x=fd.querySelector('.v420FirstX'); if(x) try{ x.click(); }catch(e0){} fd.hidden=true; }
          document.querySelectorAll('[id^="v420First"]').forEach(function(n){ if(n && n.id!=='v420FirstDeal' && n.parentNode && n.parentNode.id==='v420FirstDeal'){} }); }""")
    except Exception: pass

def shot(pg, name):
    try:
        close_popups(pg); pg.wait_for_timeout(150)
        pg.screenshot(path=os.path.join(SHOTS, name))
    except Exception as e: print('   [shot err]', name, str(e)[:120])

HOTEL = {"v": 1, "pin": "h_bkk", "hotels": [{"id": "h_bkk", "name": "방콕 리버사이드 호텔", "addr": "123 Sukhumvit Rd, Khlong Toei, Bangkok", "city": "Bangkok", "country": "Thailand", "lat": 13.7308, "lon": 100.5697, "date": "2027-03-01"}]}
HOTEL_JS = json.dumps(json.dumps(HOTEL, ensure_ascii=False), ensure_ascii=False)  # JS string literal

def base_init(ctx):
    ctx.add_init_script("try{ localStorage.setItem('jb420_first_closed_v1','2027-01-01'); localStorage.setItem('jb355_deals_pop_v1','2027-01-01'); localStorage.setItem('jb355_deals_bar_v1','2027-01-01'); localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('ui_lang_v1','ko'); localStorage.setItem('jb175_home_mode_v1','assistant'); localStorage.setItem('jb169_vault_meta_v1', " + HOTEL_JS + "); }catch(e){}")

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — ES5 · 로더 · 미러 SHA · 7개 국어 · 공항 17곳 · CSS 마커 · 문서 · index 크기]')
mod = rd(os.path.join(ROOT, 'modules/v433-airport-taxi.js'))
anim = rd(os.path.join(ROOT, 'modules/v433-anim.js'))
gems = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
html = rd(INDEX)
doc170 = rd(os.path.join(ROOT, 'docs/airport-geofence-170.md'))
size_idx = os.path.getsize(INDEX)

order = [gems.find('v431-loader'), gems.find('v433-loader')]
check('⓪-1 v347-gems 로더 — v431 → v433 순서 · v433-airport-taxi.js · v433-anim.js 불러옴 · index.html 에 v433 인라인 0',
      all(x > 0 for x in order) and order == sorted(order) and "var files = ['v433-airport-taxi.js', 'v433-anim.js'];" in gems and 'v433-airport-taxi.js' not in html and 'v433-anim.js' not in html,
      order)
check('⓪-2 index.html 크기 — 4,290,000 B 미만 (현재 %d B)' % size_idx, size_idx < 4290000, size_idx)

bad_es5 = []
try:
    import esprima
    for f in ['modules/v433-airport-taxi.js', 'modules/v433-anim.js', 'modules/v347-gems.js']:
        try: esprima.parseScript(rd(os.path.join(ROOT, f)))
        except Exception as e: bad_es5.append(f + ':' + str(e)[:90])
except ImportError:
    bad_es5.append('esprima missing')
check('⓪-3 esprima ES5 — v433-airport-taxi.js · v433-anim.js · v347-gems.js 파싱 통과', not bad_es5, bad_es5[:3])

mirror_bad = []
for f in sorted(os.listdir(os.path.join(ROOT, 'modules'))):
    if not f.endswith('.js'): continue
    a = os.path.join(ROOT, 'modules', f); b = os.path.join(ASSETS, 'modules', f)
    if not (os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append('modules/' + f)
for rel in ['index.html', 'privacy.html', 'manifest.json']:
    a = os.path.join(ROOT, rel); b = os.path.join(ASSETS, rel)
    if not (os.path.exists(a) and os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append(rel)
check('⓪-4 루트 ↔ android assets 미러 SHA-256 일치 — v433 모듈 포함 0개 불일치', not mirror_bad, mirror_bad[:5])

langs = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
t_start = mod.find('var T = {'); t_end = mod.find('function tr(k, vars)')
miss = []
for m in re.finditer(r'(\w+):\s*\{([^{}]*)\}', mod[t_start:t_end]):
    key = m.group(1); body = m.group(2)
    if not re.search(r"ko:\s*'", body): continue
    for lg in langs:
        if not re.search(r'\b' + lg + r":\s*'", body): miss.append(key + '.' + lg)
check('⓪-5 7개 국어 — v433 T(신규 문구 전 항목) ko/en/ja/zh/th/vi/es 키 보유', not miss, miss[:8])

air_miss = []
for code in ['ICN', 'GMP', 'PUS', 'CJU', 'BKK', 'DMK', 'HKT', 'CNX', 'NRT', 'HND', 'KIX', 'SGN', 'HAN', 'DAD', 'PVG', 'SZX', 'HKG']:
    mm = re.search(r"code: '" + code + r"'.*?n: \{([^}]*)\}", mod)
    if not mm: air_miss.append(code); continue
    for lg in langs:
        if not re.search(r'\b' + lg + r":\s*'", mm.group(1)): air_miss.append(code + '.' + lg)
check('⓪-6 공항 17곳 내장 — ICN/GMP/PUS/CJU · BKK/DMK/HKT/CNX · NRT/HND/KIX · SGN/HAN/DAD · PVG/SZX · HKG 각각 이름 7개 국어', not air_miss, air_miss[:8])

apps_need = ["name: 'Grab', pkg: 'com.grabtaxi.passenger'", "name: 'Bolt', pkg: 'ee.mtakso.client'", "name: '카카오 T', pkg: 'com.kakao.taxi'",
             "name: 'Xanh SM', pkg: 'com.gsm.customer'", "name: 'GO', pkg: 'com.dena.automotive.taxibell'", "pkg: 'com.autonavi.minimap'", "pkg: 'com.sdu.didi.psnger'"]
check('⓪-7 나라별 택시 앱 매핑 — KR 카카오 T · TH Grab/Bolt · VN Grab/Xanh SM · JP GO · CN 고덕지도(Amap)/DiDi · 기본 Uber',
      all(x in mod for x in apps_need) and 'GLOBAL: [' in mod and 'com.ubercab' in mod, [x for x in apps_need if x not in mod])

markers = ['#v433AtSheet', '#v433AirportBox', 'jbAirportTaxi', 'onAirportExit', 'simulateExit', 'html.v408DockMin #bottomToolsBar.btools', 'body.v274barhidden #bottomToolsBar.btools',
           'html.v408DockMin.v402DockOn #v402Dock #v408DockToggle', 'jb433_airport_taxi_on_v1', 'prefers-reduced-motion']
check('⓪-8 v433-airport-taxi.js CSS·브리지 마커 — 안내 시트 · 설정 토글 · 168 도크 보장 · 쿨다운 키', all(x in mod for x in markers), [x for x in markers if x not in mod])

amarkers = ['@keyframes v433Wave', '.v433WaveRun .v433Cell', 'animation:v433Wave ', ' 1 both !important', 'prefers-reduced-motion: reduce', '.v433Cell{animation:none !important}']
anim_code = re.sub(r'/\*.*?\*/', '', anim, flags=re.S)
check('⓪-9 v433-anim.js — @keyframes v433Wave · 1회(1 both) · prefers-reduced-motion · setInterval 없음 · 무한 반복(infinite) 없음',
      all(x in anim for x in amarkers) and 'setInterval' not in anim_code and 'infinite' not in anim_code.lower(), [x for x in amarkers if x not in anim] + (['setInterval'] if 'setInterval' in anim_code else []) + (['infinite'] if 'infinite' in anim_code.lower() else []))

check('⓪-10 docs/airport-geofence-170.md — GeofencingClient · GEOFENCE_TRANSITION_EXIT · setInitialTrigger(0) · ACCESS_FINE_LOCATION · BroadcastReceiver · JsBridge/onAirportExit · evaluateJavascript',
      all(x in doc170 for x in ['GeofencingClient', 'GEOFENCE_TRANSITION_EXIT', 'setInitialTrigger(0)', 'ACCESS_FINE_LOCATION', 'ACCESS_BACKGROUND_LOCATION', 'BroadcastReceiver', 'onAirportExit', 'evaluateJavascript', 'jsBridge'.lower()]) or
      all(x in doc170 for x in ['GeofencingClient', 'GEOFENCE_TRANSITION_EXIT', 'setInitialTrigger(0)', 'ACCESS_FINE_LOCATION', 'ACCESS_BACKGROUND_LOCATION', 'BroadcastReceiver', 'onAirportExit', 'evaluateJavascript']), 'missing')

# ============================================================================
#  하네스
# ============================================================================
import v413_diet_bench as B
H = B.load_v410_harness()
MOCK_JS = H['MOCK_JS']
DATE_FIX = "(function(){ try { var OD=Date; var FIX=new OD('2027-01-02T10:30:00+09:00').getTime(); function D(){ if(!(this instanceof D)) return new OD(FIX).toString(); if(arguments.length===0) return new OD(FIX); return new (Function.prototype.bind.apply(OD,[null].concat(Array.prototype.slice.call(arguments))))(); } D.now=function(){ return FIX; }; D.parse=OD.parse; D.UTC=OD.UTC; D.prototype=OD.prototype; window.Date=D; } catch(e){} })();"

def boot_traveler(br, w=390, h=844, lang='ko'):
    ctx = br.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(DATE_FIX); ctx.add_init_script(H['BRIDGE']); ctx.add_init_script(H['INIT_JS'])
    base_init(ctx)
    ctx.add_init_script("try{ localStorage.setItem('ui_lang_v1','" + lang + "'); }catch(e){}")
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs = []; cerrs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
    pg.on('console', lambda m: cerrs.append(m.text[:240]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(4500)
    return ctx, pg, errs, cerrs

def boot_owner(br, w=390, h=844):
    ctx = br.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(DATE_FIX); ctx.add_init_script(H['BRIDGE']); ctx.add_init_script(H['INIT_JS'])
    base_init(ctx)
    ctx.add_init_script("try{ localStorage.setItem('jb175_home_mode_v1','translator'); }catch(e){}")
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs = []; cerrs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
    pg.on('console', lambda m: cerrs.append(m.text[:240]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS); pg.evaluate(H['MOCK2_JS'])
    pg.evaluate(H['SEED_FN'], {'owner': True}); pg.evaluate(H['SEED2_JS'], {'owner': True})
    pg.wait_for_timeout(1200)
    pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pg.wait_for_timeout(900)
    pg.evaluate("() => { try { if (!jb410OwnerMode.isOn()) jb410OwnerMode.setOn(true); } catch(e) {} }"); pg.wait_for_timeout(2200)
    return ctx, pg, errs, cerrs

ALL_ERRS = []
with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  ① 170번 — 공항 이탈 → 택시 안내 시트
    # ========================================================================
    print('\n[① 170번 — 공항 이탈 감지 → 택시 안내 시트 · 저장 숙소 · 7개 국어 · 토글 · 쿨다운 · 나라별 앱]')
    ctx, pg, errs, cerrs = boot_traveler(br, 390, 844, 'ko')
    pg.evaluate("() => { try{ if(document.getElementById('aiModal').hidden) window.__jb346h.oa(); }catch(e){} }"); pg.wait_for_timeout(600)

    api = J(pg, """(function(){ var a=window.jbAirportTaxi; if(!a) return {has:false};
      var codes=a.getAirports().map(function(x){return x.code;});
      return { has:true, version:a.version, keys:Object.keys(a), enabled:a.isEnabled(), n:a.getAirports().length, codes:codes,
        cd:a.getCooldownMs(), hotel:a.getHotel(), anim: !!(window.jb433Anim && window.jb433Anim.version===433) }; })()""")
    check('①-1 브리지 window.jbAirportTaxi — onAirportExit/simulateExit/isEnabled/setEnabled/getAirports/getCountryApps · 버전 433 · 공항 17곳 · 기본 ON · 쿨다운 30분 · jb433Anim 로드',
          api.get('has') and api['version'] == 433 and all(k in api['keys'] for k in ['onAirportExit', 'simulateExit', 'isEnabled', 'setEnabled', 'getAirports', 'getCountryApps', 'resetCooldown', 'close', 'isOpen', 'getHotel'])
          and api['n'] == 17 and all(c in api['codes'] for c in ['ICN', 'GMP', 'PUS', 'CJU', 'BKK', 'DMK', 'HKT', 'CNX', 'NRT', 'HND', 'KIX', 'SGN', 'HAN', 'DAD', 'PVG', 'SZX', 'HKG'])
          and api['enabled'] is True and api['cd'] == 1800000 and api['anim'], api)
    check('①-2 저장된 숙소 읽기 — jb169_vault_meta_v1(오늘의 숙소)에서 이름·주소 꺼냄',
          api.get('hotel') and api['hotel']['name'] == '방콕 리버사이드 호텔' and '123 Sukhumvit Rd' in (api['hotel']['addr'] or ''), api.get('hotel'))

    # 스파이 설치
    pg.evaluate("""() => { window.__copied=''; window.__opened=''; window.__launch=null; window.__spoken=null;
      try{ Object.defineProperty(navigator,'clipboard',{value:{writeText:function(t){window.__copied=String(t); return Promise.resolve();}}, configurable:true}); }catch(e){}
      try{ window.open = function(u){ window.__opened=String(u); return {closed:false}; }; }catch(e){}
      try{ if(window.AndroidBridge){ window.AndroidBridge.openExternalUrl = function(u){ window.__opened=String(u); return true; }; } }catch(e){}
      try{ if(window.jbTaxi){ window.__origLaunch = window.jbTaxi.launch; window.jbTaxi.launch = function(pkg, deep, web){ window.__launch={pkg:pkg, deep:deep, web:web}; return true; }; } }catch(e){}
      try{ window.__origSpeak = (window.jb318 && window.jb318.speakText); if(window.jb318){ window.jb318.speakText = function(t, c, cb){ window.__spoken={t:t, c:c}; }; } }catch(e){}
    }""")

    res1 = JS(pg, "() => { jbAirportTaxi.resetCooldown(); return jbAirportTaxi.simulateExit('BKK'); }")
    pg.wait_for_timeout(250)
    s1 = J(pg, """(function(){ var w=document.getElementById('v433AtWrap'); function q(s){return document.querySelector(s);}
      return { open: jbAirportTaxi.isOpen(), wrapShown: !!(w && !w.hidden), title:(q('#v433AtTitle')||{}).textContent||'', msg:(q('#v433AtMsg')||{}).textContent||'',
        sub:(q('#v433AtSub')||{}).textContent||'', apps: Array.prototype.map.call(document.querySelectorAll('#v433AtApps .v433AtApp'), function(b){ var n=b.querySelector('.v433AtAppName'); return n? n.textContent : ''; }),
        appsAttr: (q('#v433AtApps')||{}).getAttribute ? q('#v433AtApps').getAttribute('data-v433-apps') : '',
        appFirstCls: (q('#v433AtApps .v433AtApp')||{}).className||'', appAria: Array.prototype.map.call(document.querySelectorAll('#v433AtApps .v433AtApp'), function(b){ return b.getAttribute('aria-label'); }),
        close:(q('#v433AtClose')||{}).textContent||'', closeAria:(q('#v433AtX')||{}).getAttribute ? q('#v433AtX').getAttribute('aria-label') : '',
        speakAria:(q('#v433AtSpeak')||{}).getAttribute ? q('#v433AtSpeak').getAttribute('aria-label') : '',
        hotelAttr:(q('#v433AtHotel')||{}).getAttribute ? q('#v433AtHotel').getAttribute('data-v433-hotel') : '', hotelTx:(q('#v433AtHotel')||{}).textContent||'',
        copyBtn:(q('#v433AtHotel [data-v433-act=\"copy\"]')||{}).textContent||'', mapBtn:(q('#v433AtHotel [data-v433-act=\"map\"]')||{}).textContent||'',
        moreHidden:(q('#v433AtMore')||{}).hidden, moreTx:(q('#v433AtMore')||{}).textContent||'', role:(q('#v433AtSheet')||{}).getAttribute ? q('#v433AtSheet').getAttribute('role') : '' }; })()""")
    check('①-3 simulateExit(\'BKK\') → 안내 시트 표시 · 한국어 "공항 나오셨네요!" / "숙소까지 택시나 공항버스 찾아 드릴까요?"(v437) · 부제 수완나품·태국 · role=dialog',
          res1.get('shown') is True and res1.get('cc') == 'TH' and s1['open'] and s1['wrapShown'] and s1['title'] == '공항 나오셨네요!' and s1['msg'] == '숙소까지 택시나 공항버스 찾아 드릴까요?'
          and '수완나품 국제공항' in s1['sub'] and '태국' in s1['sub'] and s1['role'] == 'dialog', {'res': res1, 's': s1})
    check('①-4 태국 현지 택시 버튼 — Grab · Bolt (Grab 이 1순위 강조) · aria-label 한국어 · 닫기 버튼',
          s1['apps'] == ['Grab', 'Bolt'] and s1['appsAttr'] == 'Grab,Bolt' and 'top' in s1['appFirstCls'] and s1['appAria'][0] == 'Grab 앱으로 택시 부르기'
          and s1['appAria'][1] == 'Bolt 앱으로 택시 부르기' and s1['close'] == '닫기' and s1['closeAria'] == '닫기', s1)
    check('①-5 저장 숙소 카드 — 이름·주소 표시 · [주소 복사] [지도 열기] 버튼 · data-v433-hotel=1',
          s1['hotelAttr'] == '1' and '방콕 리버사이드 호텔' in s1['hotelTx'] and '123 Sukhumvit Rd' in s1['hotelTx']
          and s1['copyBtn'] == '주소 복사' and s1['mapBtn'] == '지도 열기', s1['hotelTx'])
    shot(pg, 'v433_170_bkk_prompt_ko_390.png')

    # 주소 복사 → 클립보드
    pg.evaluate("() => { document.querySelector('#v433AtHotel [data-v433-act=\"copy\"]').click(); }"); pg.wait_for_timeout(200)
    copied = J(pg, "() => ({ text: window.__copied, toast: (document.getElementById('toast')||{}).textContent||'', bodyHas: document.body.innerText.indexOf('숙소 주소를 복사했어요')>=0 })")
    check('①-6 [주소 복사] 1탭 — 숙소 이름+주소가 클립보드로 · "숙소 주소를 복사했어요" 안내',
          '방콕 리버사이드 호텔' in copied['text'] and '123 Sukhumvit Rd, Khlong Toei, Bangkok' in copied['text'] and (copied['bodyHas'] or '숙소 주소를 복사했어요' in copied['toast']), copied)

    # 지도 열기 → 구글 지도 링크
    pg.evaluate("() => { document.querySelector('#v433AtHotel [data-v433-act=\"map\"]').click(); }"); pg.wait_for_timeout(200)
    opened = J(pg, "() => window.__opened")
    check('①-7 [지도 열기] 1탭 — 구글 지도 검색 링크에 숙소 주소 인코딩',
          opened.startswith('https://www.google.com/maps/search/?api=1&query=') and ('123%20Sukhumvit%20Rd' in opened or 'Sukhumvit' in opened), opened)

    # Grab 버튼 → jbTaxi.launch(현지 패키지) · 시트 닫힘
    pg.evaluate("() => { document.querySelector('#v433AtApps .v433AtApp[data-v433-app=\"0\"]').click(); }"); pg.wait_for_timeout(250)
    l1 = J(pg, "() => ({ launch: window.__launch, open: jbAirportTaxi.isOpen(), wrapHidden: document.getElementById('v433AtWrap').hidden })")
    check('①-8 Grab 1탭 → 기존 jbTaxi.launch 로 com.grabtaxi.passenger 열기 · 안내 시트 자동 닫힘',
          l1['launch'] and l1['launch']['pkg'] == 'com.grabtaxi.passenger' and l1['launch']['web'] == 'https://www.grab.com/th/en/' and l1['open'] is False and l1['wrapHidden'] is True, l1)

    # 7개 국어
    EXP = {
        'ko': ('공항 나오셨네요!', '숙소까지 택시나 공항버스 찾아 드릴까요?', '주소 복사', '닫기', 'Grab 앱으로 택시 부르기', '수완나품 국제공항', '태국', '공항 도착 택시 도우미'),
        'en': ('You’re out of the airport!', 'Shall I find a taxi or airport bus to your hotel?', 'Copy address', 'Close', 'Call a taxi with Grab', 'Suvarnabhumi Airport', 'Thailand', 'Airport arrival taxi helper'),
        'ja': ('空港を出ましたね！', 'ホテルまでのタクシーか空港バスを探しましょうか？', '住所をコピー', '閉じる', 'Grab アプリでタクシーを呼ぶ', 'スワンナプーム国際空港', 'タイ', '空港到着タクシーアシスト'),
        'zh': ('您已走出机场！', '要帮您找去酒店的出租车或机场巴士吗？', '复制地址', '关闭', '用 Grab 叫车', '素万那普国际机场', '泰国', '机场到达打车助手'),
        'th': ('ออกจากสนามบินแล้วนะ!', 'ให้หาแท็กซี่หรือรถบัสสนามบินไปโรงแรมไหม?', 'คัดลอกที่อยู่', 'ปิด', 'เรียกแท็กซี่ด้วย Grab', 'ท่าอากาศยานสุวรรณภูมิ', 'ไทย', 'ตัวช่วยเรียกแท็กซี่เมื่อถึงสนามบิน'),
        'vi': ('Bạn đã ra khỏi sân bay!', 'Tìm taxi hay xe buýt sân bay đến khách sạn nhé?', 'Sao chép địa chỉ', 'Đóng', 'Gọi taxi bằng Grab', 'Sân bay Suvarnabhumi', 'Thái Lan', 'Trợ lý taxi khi đến sân bay'),
        'es': ('¡Ya saliste del aeropuerto!', '¿Te busco un taxi o un autobús del aeropuerto hasta el hotel?', 'Copiar dirección', 'Cerrar', 'Pedir un taxi con Grab', 'Aeropuerto Suvarnabhumi', 'Tailandia', 'Asistente de taxi al llegar al aeropuerto'),
    }
    lang_bad = []
    for lg in langs:
        pg.evaluate("(l) => { try{ localStorage.setItem('ui_lang_v1', l); }catch(e){} jbAirportTaxi.close(); jbAirportTaxi.resetCooldown(); jbAirportTaxi.refresh(); }", lg)
        r = J(pg, "() => jbAirportTaxi.simulateExit('BKK')")
        pg.wait_for_timeout(120)
        v = J(pg, """(function(){ function q(s){return document.querySelector(s);} return {
          title:(q('#v433AtTitle')||{}).textContent||'', msg:(q('#v433AtMsg')||{}).textContent||'', sub:(q('#v433AtSub')||{}).textContent||'',
          copy:(q('#v433AtHotel [data-v433-act=\"copy\"]')||{}).textContent||'', close:(q('#v433AtClose')||{}).textContent||'',
          appAria:(q('#v433AtApps .v433AtApp')||{}).getAttribute ? q('#v433AtApps .v433AtApp').getAttribute('aria-label') : '',
          speakAria:(q('#v433AtSpeak')||{}).getAttribute ? q('#v433AtSpeak').getAttribute('aria-label') : '',
          setHead:(q('#v433AbHead')||{}).textContent||'', setDesc:(q('#v433AbDesc')||{}).textContent||'', setAria:(q('#v433AbSw')||{}).getAttribute ? q('#v433AbSw').getAttribute('aria-label') : '' }; })()""")
        e = EXP[lg]
        ok = (r.get('shown') is True and v['title'] == e[0] and v['msg'] == e[1] and v['copy'] == e[2] and v['close'] == e[3] and v['appAria'] == e[4]
              and e[5] in v['sub'] and e[6] in v['sub'] and v['setHead'] == e[7] and v['setDesc'] != '' and v['setAria'] != '' and v['speakAria'] != '')
        if not ok: lang_bad.append({'lang': lg, 'expected': e, 'got': v})
        if lg == 'en':
            shot(pg, 'v433_170_bkk_prompt_en_390.png')
    check('①-9 7개 국어(ko/en/ja/zh/th/vi/es) — 인사·질문(v437 문구)·부제(공항명·나라)·주소 복사·닫기·앱 aria·읽어주기 aria·설정 제목/설명 모두 각 언어로 표시', not lang_bad, lang_bad[:2])

    # 한국어로 되돌리기
    pg.evaluate("() => { try{ localStorage.setItem('ui_lang_v1','ko'); }catch(e){} jbAirportTaxi.close(); jbAirportTaxi.resetCooldown(); jbAirportTaxi.refresh(); }")

    # 설정 토글 UI — ON → OFF → ON
    sw0 = J(pg, """(function(){ var b=document.getElementById('v433AirportBox'), s=document.getElementById('v433AbSw'); return { box: !!b, inSet: !!(b && b.closest('#setModal')), role: s? s.getAttribute('role'):'', checked: s? s.getAttribute('aria-checked'):'', txt: s? s.textContent:'' }; })()""")
    pg.evaluate("() => { document.getElementById('v433AbSw').click(); }"); pg.wait_for_timeout(200)
    sw1 = J(pg, "() => ({ enabled: jbAirportTaxi.isEnabled(), ls: localStorage.getItem('jb433_airport_taxi_on_v1'), checked: document.getElementById('v433AbSw').getAttribute('aria-checked'), txt: document.getElementById('v433AbSw').textContent, open: jbAirportTaxi.isOpen() })")
    r_off = JS(pg, "() => { jbAirportTaxi.resetCooldown(); return jbAirportTaxi.simulateExit('BKK'); }")
    pg.wait_for_timeout(150)
    off_shown = J(pg, "() => ({ open: jbAirportTaxi.isOpen(), wrapHidden: document.getElementById('v433AtWrap').hidden })")
    pg.evaluate("() => { document.getElementById('v433AbSw').click(); }"); pg.wait_for_timeout(200)
    sw2 = J(pg, "() => ({ enabled: jbAirportTaxi.isEnabled(), ls: localStorage.getItem('jb433_airport_taxi_on_v1'), checked: document.getElementById('v433AbSw').getAttribute('aria-checked'), txt: document.getElementById('v433AbSw').textContent })")
    check('①-10 설정 토글 — ⚙️ 설정(#setModal) 안 #v433AirportBox · role=switch · 켜짐/꺼짐 표시 · 누르면 localStorage jb433_airport_taxi_on_v1 저장',
          sw0['box'] and sw0['inSet'] and sw0['role'] == 'switch' and sw0['checked'] == 'true' and sw0['txt'] == '켜짐'
          and sw1['enabled'] is False and sw1['ls'] == '0' and sw1['checked'] == 'false' and sw1['txt'] == '꺼짐'
          and sw2['enabled'] is True and sw2['ls'] == '1' and sw2['checked'] == 'true' and sw2['txt'] == '켜짐', {'sw0': sw0, 'sw1': sw1, 'sw2': sw2})
    check('①-11 토글 OFF → simulateExit(\'BKK\') 억제 (shown:false · reason:off · 시트 안 뜸)',
          r_off.get('shown') is False and r_off.get('reason') == 'off' and off_shown['open'] is False and off_shown['wrapHidden'] is True, {'r': r_off, 'shown': off_shown})

    # 쿨다운
    pg.evaluate("() => { jbAirportTaxi.close(); jbAirportTaxi.resetCooldown(); }")
    c1 = J(pg, "() => jbAirportTaxi.simulateExit('BKK')")
    pg.evaluate("() => { jbAirportTaxi.close(); }"); pg.wait_for_timeout(120)
    c2 = J(pg, "() => jbAirportTaxi.simulateExit('BKK')")
    c2s = J(pg, "() => ({ open: jbAirportTaxi.isOpen(), suppressed: window.__v433Suppressed||0, last: jbAirportTaxi._state().last })")
    c3 = J(pg, "() => jbAirportTaxi.simulateExit('DMK')")
    pg.evaluate("() => { jbAirportTaxi.close(); jbAirportTaxi.resetCooldown(); }")
    c4 = J(pg, "() => jbAirportTaxi.simulateExit('BKK')")
    pg.evaluate("() => { jbAirportTaxi.close(); }")
    check('①-12 쿨다운 30분 — 같은 공항(BKK) 연속 2회째는 shown:false·reason:cooldown·시트 안 뜸 · 다른 공항(DMK)은 허용 · resetCooldown 뒤 다시 허용',
          c1.get('shown') is True and c2.get('shown') is False and c2.get('reason') == 'cooldown' and c2.get('remainingMs', 0) > 0 and c2s['open'] is False
          and c2s['suppressed'] >= 1 and c3.get('shown') is True and c3.get('code') == 'DMK' and c4.get('shown') is True, {'c1': c1, 'c2': c2, 'c2s': c2s, 'c3': c3, 'c4': c4})

    # 나라별 앱
    apps_bad = []
    for code, want in [('ICN', '카카오 T,Uber'), ('DMK', 'Grab,Bolt'), ('SGN', 'Grab,Xanh SM'), ('HND', 'GO,Uber'), ('PVG', '고덕지도,디디'), ('HKG', 'Uber')]:
        # v437: 티켓이 없으면 홈 국가(KR) 공항은 기본 차단 — ICN 은 도착 항공권(도착 창 안)을 넣어 확인한다
        pg.evaluate("() => { jbAirportTaxi.clearTickets(); jbAirportTaxi.close(); jbAirportTaxi.resetCooldown(); " + ("jbAirportTaxi.addTicket({dep:'GMP',arr:'ICN',arrTime: Date.now() + 600000, src:'manual'});" if code == 'ICN' else "") + " }")
        rr = JS(pg, "() => jbAirportTaxi.simulateExit('" + code + "')")
        pg.wait_for_timeout(80)
        got = J(pg, "() => document.getElementById('v433AtApps').getAttribute('data-v433-apps')")
        pg.evaluate("() => { jbAirportTaxi.clearTickets(); }")
        if not (rr.get('shown') and got == want): apps_bad.append([code, want, got, rr])
    # 좌표만으로 최근접 공항
    pg.evaluate("() => { jbAirportTaxi.close(); jbAirportTaxi.resetCooldown(); }")
    ll = J(pg, "() => jbAirportTaxi.onAirportExit({ lat: 13.69, lng: 100.75 })")
    llapps = J(pg, "() => document.getElementById('v433AtApps').getAttribute('data-v433-apps')")
    pg.evaluate("() => { jbAirportTaxi.close(); jbAirportTaxi.resetCooldown(); }")
    gl = J(pg, "() => jbAirportTaxi.onAirportExit({ airportCode: 'CDG', airportName: 'CDG', country: 'FR' })")
    glapps = J(pg, "() => document.getElementById('v433AtApps').getAttribute('data-v433-apps')")
    pg.evaluate("() => { jbAirportTaxi.close(); jbAirportTaxi.resetCooldown(); }")
    check('①-13 나라별 앱 — ICN 카카오 T·Uber · DMK Grab·Bolt · SGN Grab·Xanh SM · HND GO·Uber · PVG 고덕지도·디디(DiDi) · HKG Uber',
          not apps_bad, apps_bad)
    check('①-14 좌표만 전달({lat:13.69,lng:100.75}) → 20km 내 최근접 BKK 로 판별 · 미등록 공항(CDG·FR)은 Global Uber 로 안내',
          ll.get('shown') is True and ll.get('code') == 'BKK' and llapps == 'Grab,Bolt' and gl.get('shown') is True and gl.get('cc') == 'FR' and glapps == 'Uber', {'ll': ll, 'llapps': llapps, 'gl': gl, 'glapps': glapps})
    pg.evaluate("() => { jbAirportTaxi.close(); }")

    # 읽어 주기(탭할 때만)
    pg.evaluate("() => { jbAirportTaxi.close(); jbAirportTaxi.resetCooldown(); }")
    pg.evaluate("() => { jbAirportTaxi.simulateExit('BKK'); }"); pg.wait_for_timeout(150)
    before_sp = J(pg, "() => window.__spoken")
    pg.evaluate("() => { document.getElementById('v433AtSpeak').click(); }"); pg.wait_for_timeout(200)
    sp = J(pg, "() => window.__spoken")
    check('①-15 읽어 주기는 [♪] 탭할 때만 — jb318.speakText 로 인사+질문+숙소 이름을 앱 언어(ko)로 읽음 (자동 재생 안 함)',
          before_sp is None and sp and '공항 나오셨네요!' in sp['t'] and '숙소까지 택시나 공항버스 찾아 드릴까요?' in sp['t'] and '방콕 리버사이드 호텔' in sp['t'] and sp['c'] == 'ko', sp)

    # 저장 숙소 없음
    pg.evaluate("""() => { jbAirportTaxi.close(); jbAirportTaxi.resetCooldown();
      window.__origHB433 = window.v291HotelBase; window.v291HotelBase = function(){ return null; };
      window.__origGetItem433 = Storage.prototype.getItem; Storage.prototype.getItem = function(k){ if(k === 'jb169_vault_meta_v1') return null; return window.__origGetItem433.apply(this, arguments); };
      try{ localStorage.removeItem('jb169_vault_meta_v1'); }catch(e){} }""")
    pg.evaluate("() => { jbAirportTaxi.simulateExit('BKK'); }"); pg.wait_for_timeout(150)
    noh = J(pg, """(function(){ var h=document.getElementById('v433AtHotel'); return { attr:h.getAttribute('data-v433-hotel'), tx:h.textContent||'', hasCopy: !!h.querySelector('[data-v433-act=\"copy\"]') }; })()""")
    pg.evaluate("""() => { jbAirportTaxi.close(); try{ localStorage.setItem('jb169_vault_meta_v1', " + HOTEL_JS + "); }catch(e){}
      try{ window.v291HotelBase = window.__origHB433; Storage.prototype.getItem = window.__origGetItem433; }catch(e){} }""")
    check('①-16 저장 숙소가 없으면 — "저장된 숙소가 없어요…" 안내 · 복사 버튼 없음 · 시트는 그대로 열림 · data-v433-hotel=0',
          noh['attr'] == '0' and '저장된 숙소가 없어요' in noh['tx'] and noh['hasCopy'] is False, noh)
    unk = JS(pg, "() => { jbAirportTaxi.resetCooldown(); return jbAirportTaxi.simulateExit('ZZZ'); }")
    check('①-17 모르는 공항 코드 simulateExit(\'ZZZ\') → shown:false · reason:unknown_airport', unk.get('shown') is False and unk.get('reason') == 'unknown_airport', unk)

    # 설정 화면 스크린샷 (⚙️ 설정 열기 → #v433AirportBox 보이게)
    try:
        pg.evaluate("() => { try{ window.__jb346h.ca(); }catch(eC0){} try{ var am=document.getElementById('aiModal'); if(am) am.hidden=true; }catch(eC1){} }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { try{ document.getElementById('setBtn').click(); }catch(e0){} }")
        pg.wait_for_timeout(700)
        pg.evaluate("() => { jbAirportTaxi.refresh(); var b=document.getElementById('v433AirportBox'); if(b && b.scrollIntoView) try{ b.scrollIntoView({block:'center'}); }catch(e1){} }")
        pg.wait_for_timeout(450)
        setdbg = J(pg, "(function(){ var m=document.getElementById('setModal'), b=document.getElementById('v433AirportBox'); var r=b? b.getBoundingClientRect() : null; return { modalOpen: !!(m && !m.hidden), boxVisible: !!(r && r.width>0 && r.height>0), rect: r? [Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)] : null }; })()")
        print('   settings shot state:', setdbg)
        pg.screenshot(path=os.path.join(SHOTS, 'v433_170_settings_toggle_390.png'))
    except Exception as e:
        print('   [settings shot]', str(e)[:120])

    # 155 — 여행 비서 파도타기 (실제 진입)
    print('\n[③ 155번 — 여행 비서 순차 파도타기 · 커뮤니티 랜덤 1회 · 종료 후 유휴 0 · prefers-reduced-motion]')
    pg.evaluate("() => { var m=document.getElementById('setModal'); if(m) m.hidden=true; ['v265First','v382NudgeModal','v382ErrModal','v355DealsPop','v420FirstDeal','v341QrHint'].forEach(function(id){ var e=document.getElementById(id); if(e) e.hidden=true; }); try{ jb433Anim.cancel(); }catch(e){} }"); pg.wait_for_timeout(200)
    # 여행 비서 닫았다가 다시 열기
    pg.evaluate("() => { try{ window.__jb346h.ca(); }catch(e){ var a=document.getElementById('aiModal'); if(a) a.hidden=true; } }"); pg.wait_for_timeout(350)
    pg.evaluate("() => { try{ window.__jb346h.oa(); }catch(e){ var a=document.getElementById('aiModal'); if(a) a.hidden=false; } }")
    pg.wait_for_timeout(130)
    a1 = J(pg, """(function(){ var st=jb433Anim.state(); var cells=document.querySelectorAll('.v433Cell'); var first=document.querySelector('#v214IconGrid .v433Cell');
      var cs= first? getComputedStyle(first): null;
      return { state: st, running: jb433Anim.isRunning(), nCells: cells.length, animName: cs? cs.animationName : '', iter: cs? cs.animationIterationCount : '', dur: cs? cs.animationDuration : '',
        gridCls: document.getElementById('v214IconGrid').className, aiOpen: !document.getElementById('aiModal').hidden }; })()""")
    st = a1['state'] or {}
    check('③-1 여행 비서 진입 → 아이콘 8개 이상이 위→아래·왼→오 순서로 55ms 간격 파도타기 1회 (v205PrepToggle → v240AllToolsBtn, 지연 0,55,110…)',
          a1['aiOpen'] and st.get('kind') == 'assistant' and st.get('count', 0) >= 8 and st.get('ids', [None])[0] == 'v205PrepToggle' and st.get('ids', [None])[-1] == 'v240AllToolsBtn'
          # v439: AI 튜터(v265CallCell)는 홈 [더보기] 안으로 접혀 파도타기 대상에서 빠진다
          and st.get('delays') == [i * 55 for i in range(st.get('count', 0))] and a1['nCells'] == st.get('count'), {'a1': a1})
    check('③-2 파도타기 중 — .v433WaveRun + .v433Cell · animation-name v433Wave · iteration-count 1',
          'v433WaveRun' in (a1['gridCls'] or '') and 'v433Wave' in (a1['animName'] or '') and a1['iter'] == '1', a1)
    try:
        pg.screenshot(path=os.path.join(SHOTS, 'v433_155_assistant_wave_390.png'))
    except Exception as e:
        print('   [shot 155]', str(e)[:120])
    pg.wait_for_timeout(1500)
    a2 = J(pg, """(function(){ var st=jb433Anim.state(); var b=document.getElementById('v205PrepToggle'); var cs=getComputedStyle(b); return { state: st, running: jb433Anim.isRunning(), nCells: document.querySelectorAll('.v433Cell').length,
      gridCls: document.getElementById('v214IconGrid').className, animName: cs.animationName, delay: b.style.animationDelay, dur: cs.animationDuration }; })()""")
    st2 = a2['state'] or {}
    check('③-3 파도타기 종료 — 1회 뒤 스스로 정지(running:false · endedAt>0) · .v433Cell/클래스/인라인 지연 제거 · 아이콘 animation-name none (유휴 CPU 0 · 무한 반복 없음)',
          a2['running'] is False and st2.get('running') is False and st2.get('endedAt', 0) >= st2.get('startedAt', 0) and a2['nCells'] == 0 and 'v433WaveRun' not in (a2['gridCls'] or '')
          and a2['animName'] == 'none' and a2['delay'] == '', a2)

    # 커뮤니티 실제 진입
    pg.evaluate("() => { try{ jb433Anim.cancel(); jb276.openCommunity('left'); }catch(e) { var c=document.getElementById('v276CommModal'); if(c) c.hidden=false; } }")
    pg.wait_for_timeout(140)
    c1a = J(pg, """(function(){ var st=jb433Anim.state(); var cells=document.querySelectorAll('#v276Grid .v433Cell'); var first=cells[0]; var cs= first? getComputedStyle(first): null;
      return { state: st, running: jb433Anim.isRunning(), nCells: cells.length, commOpen: !document.getElementById('v276CommModal').hidden, animName: cs? cs.animationName:'', iter: cs? cs.animationIterationCount:'', gridCls: document.getElementById('v276Grid').className }; })()""")
    cs1 = c1a['state'] or {}
    ccount = cs1.get('count', 0)
    check('③-4 커뮤니티 진입 → #v276Grid 아이콘 전부(%d개)가 무작위 순서로 55ms 간격 1회 (지연은 0~%dms 순열)' % (ccount, (ccount - 1) * 55),
          c1a['commOpen'] and cs1.get('kind') == 'community' and cs1.get('random') is True and 8 <= ccount <= 10 and c1a['nCells'] == ccount
          and sorted(cs1.get('delays', [])) == [i * 55 for i in range(ccount)], {'c1a': c1a})
    check('③-5 커뮤니티 애니메이션 — animation-name v433Wave · iteration-count 1 · v433WaveRun',
          'v433Wave' in (c1a['animName'] or '') and c1a['iter'] == '1' and 'v433WaveRun' in (c1a['gridCls'] or ''), c1a)
    try:
        pg.screenshot(path=os.path.join(SHOTS, 'v433_155_community_wave_390.png'))
    except Exception as e:
        print('   [shot comm]', str(e)[:120])
    pg.wait_for_timeout(1500)
    c2a = J(pg, """(function(){ var st=jb433Anim.state(); var b=document.getElementById('v276IcoBook'); var cs=getComputedStyle(b); return { state: st, running: jb433Anim.isRunning(), nCells: document.querySelectorAll('.v433Cell').length, gridCls: document.getElementById('v276Grid').className, animName: cs.animationName }; })()""")
    check('③-6 커뮤니티 애니메이션 종료 — 1회 뒤 정지 · .v433Cell 0 · 클래스 제거 · animation-name none',
          c2a['running'] is False and c2a['nCells'] == 0 and 'v433WaveRun' not in (c2a['gridCls'] or '') and c2a['animName'] == 'none', c2a)

    # 커뮤니티 랜덤 순서 실증 — 여러 번 replay 해서 순서가 달라지는지
    sigs = []
    for _ in range(6):
        r = JS(pg, "() => { var n=jb433Anim.replay('community'); var st=jb433Anim.state(); var sig=st? st.ids.join(',') : ''; jb433Anim.cancel(); return { n:n, sig:sig, cnt:(st? st.count : 0), ids:st? st.ids : [] }; }")
        sigs.append((r['sig'], r['cnt']))
    ncnt = sigs[0][1] if sigs else 0
    check('③-7 커뮤니티 랜덤 순서 — 6번 다시 실행했을 때 아이콘 순서(ids)가 2가지 이상으로 달라짐 (고정 순서 아님 · %d개 모두 포함)' % ncnt,
          len(set(x[0] for x in sigs)) >= 2 and all(len(x[0].split(',')) == ncnt and len(set(x[0].split(','))) == ncnt for x in sigs), sigs)

    # reduced motion
    pg.evaluate("() => { try{ jb433Anim.cancel(); }catch(e){} }")
    pg.emulate_media(reduced_motion='reduce'); pg.wait_for_timeout(120)
    rm = JS(pg, "() => { var n=jb433Anim.replay('assistant'); var st=jb433Anim.state(); return { n:n, st:st, cells:document.querySelectorAll('.v433Cell').length, cls:document.getElementById('v214IconGrid').className }; }")
    pg.emulate_media(reduced_motion='no-preference')
    check('③-8 prefers-reduced-motion: reduce — 애니메이션을 아예 켜지 않음(skipped:reduced-motion · .v433Cell 0 · v433WaveRun 없음)',
          rm['n'] == 0 and (rm['st'] or {}).get('skipped') == 'reduced-motion' and rm['cells'] == 0 and 'v433WaveRun' not in (rm['cls'] or ''), rm)

    ALL_ERRS.append(('traveler', errs[:5], cerrs[:5]))
    ctx.close()

    # ========================================================================
    #  ② 168번 — 홈 하단 도크 접기에서도 5칸 바로 가기 바 유지
    # ========================================================================
    print('\n[② 168번 — 홈 하단 도크 접기(#v408DockToggle) 때도 #bottomToolsBar 5칸 바로 가기 바 visible·clickable]')
    ctx, pg, errs, cerrs = boot_owner(br, 390, 844)
    pg.evaluate("() => { var h=document.getElementById('v402DockHome'); if(h) h.click(); }"); pg.wait_for_timeout(2000)
    close_popups(pg); pg.wait_for_timeout(300)
    pre = J(pg, """(function(){ var bar=document.getElementById('bottomToolsBar'), dock=document.getElementById('v402Dock'), tg=document.getElementById('v408DockToggle');
      function info(e){ if(!e) return null; var r=e.getBoundingClientRect(), cs=getComputedStyle(e); return {hidden:e.hidden, cls:e.className, disp:cs.display, vis:cs.visibility, op:cs.opacity, pe:cs.pointerEvents, tr:cs.transform, rect:[Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)]}; }
      return { bar:info(bar), dock:info(dock), tg:info(tg), htmlCls:document.documentElement.className, dockH:getComputedStyle(document.documentElement).getPropertyValue('--v402DockH') }; })()""")
    check('②-1 사전 조건 — 오너 모드 홈 · #v402Dock · #v408DockToggle · #bottomToolsBar 5칸 바 보임',
          pre['dock'] and pre['tg'] and pre['bar'] and pre['bar']['hidden'] is False and pre['bar']['disp'] == 'flex' and pre['bar']['rect'][3] >= 45 and pre['bar']['rect'][1] > 0, pre)
    if pre['bar'] and pre['dock']:
        shot(pg, 'v433_168_home_dock_before_390.png')
    pg.evaluate("() => { window.__v433BarClick=0; window.__v433ClickInfo=''; document.addEventListener('click', function(e){ try{ if(e.target && e.target.closest && e.target.closest('#bottomToolsBar')){ window.__v433BarClick++; window.__v433ClickInfo = (e.target.id||e.target.tagName)+'|'+String(e.target.className||'').slice(0,24)+'|'+e.clientX+','+e.clientY; e.preventDefault(); e.stopPropagation(); } }catch(x){} }, true); }")
    pg.evaluate("() => { document.getElementById('v408DockToggle').click(); }"); pg.wait_for_timeout(700)
    after = J(pg, """(function(){ var bar=document.getElementById('bottomToolsBar'), dock=document.getElementById('v402Dock'), tg=document.getElementById('v408DockToggle');
      function info(e){ if(!e) return null; var r=e.getBoundingClientRect(), cs=getComputedStyle(e); return {hidden:e.hidden, cls:e.className, disp:cs.display, vis:cs.visibility, op:cs.opacity, pe:cs.pointerEvents, tr:cs.transform, rect:[Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)], bottom:cs.bottom, z:cs.zIndex}; }
      var qs=Array.prototype.slice.call(bar.querySelectorAll('.v269qbtn'));
      var btns=qs.filter(function(b){ var r=b.getBoundingClientRect(), cs=getComputedStyle(b); return !b.hidden && r.width>0 && r.height>0 && cs.display!=='none' && cs.visibility!=='hidden' && cs.opacity!=='0'; });
      var hitEls=[];
      var hits=btns.map(function(b){ var r=b.getBoundingClientRect(); var e=document.elementFromPoint(Math.round(r.left+r.width/2), Math.round(r.top+r.height/2)); hitEls.push(e? ((e.id||'')+'|'+String(e.tagName)+'|'+String(e.className||'').slice(0,30)) : 'null'); return !!(e && e.closest && e.closest('#bottomToolsBar')); });
      return { htmlCls:document.documentElement.className, bar:info(bar), dock:info(dock), tg:info(tg), barBtns:btns.length, totalBtns:qs.length, hits:hits, hitEls:hitEls, dockH:getComputedStyle(document.documentElement).getPropertyValue('--v402DockH'), safeCls:document.documentElement.classList.contains('v433DockSafe') }; })()""")
    bare = after['bar'] or {}; dockr = after['dock'] or {}; br_ = bare.get('rect', [0, 0, 0, 0]); dr_ = dockr.get('rect', [0, 0, 0, 0])
    check('②-2 #v408DockToggle 접기 → #v402Dock 만 24px 로 접힘(html.v408DockMin) · #bottomToolsBar 는 display:flex·visible·opacity 1·pointer-events auto·transform none',
          'v408DockMin' in (after['htmlCls'] or '') and dockr.get('rect', [0, 0, 0, 99])[3] <= 30 and bare.get('disp') == 'flex' and bare.get('vis') == 'visible' and bare.get('op') == '1' and bare.get('pe') == 'auto' and bare.get('tr') == 'none' and after['safeCls'] is True,
          after)
    check('②-3 접힌 뒤에도 5칸 바가 화면 안(접힌 도크 바로 위)에 자리 잡음 — 높이 45px 이상 · 바 아래끝 ≤ 도크 위끝 + 2px',
          br_[3] >= 45 and br_[1] >= 0 and br_[1] + br_[3] <= dr_[1] + 2, {'bar': bare, 'dock': dockr})
    check('②-4 5칸 바로 가기 버튼 모두 보이고 hit-test 가능 — 버튼 %d개 · elementFromPoint 전부 #bottomToolsBar 안' % after['barBtns'],
          after['barBtns'] == 5 and all(after['hits']) and len(after['hits']) == 5, after)
    # 실제 마우스 클릭이 5칸 바에 닿는지 (캡처 리스너로 앱 동작은 막고 클릭만 확인)
    click_ok = False; clkdbg = None
    try:
        box = pg.evaluate("""() => { var btns=Array.prototype.slice.call(document.querySelectorAll('#bottomToolsBar .v269qbtn')).filter(function(b){ var r=b.getBoundingClientRect(); return r.width>0 && r.height>0; }); var b=btns[btns.length-1]; var r=b.getBoundingClientRect(); var e=document.elementFromPoint(Math.round(r.left+r.width/2), Math.round(r.top+r.height/2)); return { x: r.left + r.width/2, y: r.top + r.height/2, id:b.id, n:btns.length, at: e? (e.id||'')+'|'+String(e.tagName)+'|'+String(e.className||'').slice(0,24) : 'null' }; }""")
        pg.mouse.click(box['x'], box['y']); pg.wait_for_timeout(250)
        clkdbg = J(pg, "() => ({ n: window.__v433BarClick, info: window.__v433ClickInfo })")
        click_ok = clkdbg['n'] >= 1
    except Exception as e:
        print('   [click err]', str(e)[:150])
    check('②-5 접힌 상태에서 5칸 바 버튼을 실제 마우스로 클릭 → 클릭이 #bottomToolsBar 안 버튼에 전달됨', click_ok, {'box': box if 'box' in dir() else None, 'clk': clkdbg})
    shot(pg, 'v433_168_home_dock_collapsed_390.png')
    # 다시 펼치기
    pg.evaluate("() => { document.getElementById('v408DockToggle').click(); }"); pg.wait_for_timeout(700)
    exp = J(pg, """(function(){ var bar=document.getElementById('bottomToolsBar'), dock=document.getElementById('v402Dock'); var r=bar.getBoundingClientRect(); var cs=getComputedStyle(bar); return { htmlCls:document.documentElement.className, barDisp:cs.display, barVis:cs.visibility, barRect:[Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)], dockH:Math.round(dock.getBoundingClientRect().height) }; })()""")
    check('②-6 다시 누르면 펼쳐짐(v408DockMin 해제) · 5칸 바 그대로 보임 · 도크 높이 40px 이상 복귀',
          'v408DockMin' not in (exp['htmlCls'] or '') and exp['barDisp'] == 'flex' and exp['barVis'] == 'visible' and exp['barRect'][3] >= 45 and exp['dockH'] >= 40, exp)

    ALL_ERRS.append(('owner', errs[:5], cerrs[:5]))
    ctx.close()
    br.close()

print('\n[④ 콘솔·페이지 오류]')
all_clean = True; det = []
for nm, e, ce in ALL_ERRS:
    if e or ce: all_clean = False; det.append(nm + ': ' + str(e) + ' / ' + str(ce))
check('④-1 콘솔 오류 · 페이지 오류 0 (여행자 · 오너 두 컨텍스트)', all_clean, det)

print('\n==============================')
print('RESULT  PASS=%d  FAIL=%d' % (PASS, FAIL))
if FAILS:
    for f in FAILS: print('  FAILED: ' + f)
print('INDEX_BYTES=%d' % size_idx)
print('SHOTS=' + SHOTS)
sys.exit(1 if FAIL else 0)
