#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v434 QA (스티어링 2027-01-02 03:47·03:48) — 번역기 5분 → 1분 무음 대기 모드 + 대기 멜로디(2분 30초) 뒤 자동 완전 OFF
  ⓪ 정적 — modules/v318-stereo-tier.js OWNER_PAUSE_SILENCE_MS 60000 · STANDBY_MELODY_MS 150000 · 일반 6초/30초 불변 · 미러 SHA · ES5
  ① 런타임 — 오너 모드 핸즈프리: 1분 무음 상한 · 대기 진입 시 기존 대기 멜로디(pauseMelodyOnly) · 149초까지 유지 · 150초 지나면 자동 완전 OFF
     일반(비오너) 핸즈프리: 6초 그대로 · 대기 30초 뒤 자동 OFF 그대로
Run: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v434_standby_melody_qa.py
"""
import hashlib, json, os, re, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
sys.path.insert(0, HERE)

PASS = 0; FAIL = 0; FAILS = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond: PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILS.append(name); print('  FAIL ' + name + ('  >> ' + str(detail)[:1200] if detail != '' else ''))
def rd(p): return open(p, encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def J(pg, js): return json.loads(pg.evaluate("() => JSON.stringify(" + js + ")"))

print('\n[⓪ 정적 — v318 타이머 · 7개 국어 불변 · 미러 SHA · ES5]')
v318 = rd(os.path.join(ROOT, 'modules/v318-stereo-tier.js'))
v318a = rd(os.path.join(ASSETS, 'modules/v318-stereo-tier.js'))
check('⓪-1 오너 모드 무음 대기 5분(300000) → 1분(60000) · STANDBY_MELODY_MS 150000(2분 30초) 신설',
      'var OWNER_PAUSE_SILENCE_MS = 60000;' in v318 and 'var STANDBY_MELODY_MS = 150000;' in v318
      and 'var OWNER_PAUSE_SILENCE_MS = 300000;' not in v318 and '= 300000;' not in v318)
m = re.search(r'var STANDBY_MELODY_MS = (\d+);', v318)
check('⓪-2 대기 멜로디 길이 2~3분 범위(120000~180000ms) — %s ms' % (m.group(1) if m else '?'),
      bool(m) and 120000 <= int(m.group(1)) <= 180000)
check('⓪-3 일반 사용자 불변 — PAUSE_SILENCE_MS 6000 · AUTO_OFF_AFTER_PAUSE_MS 30000 그대로',
      'var PAUSE_SILENCE_MS = 6000;' in v318 and 'var AUTO_OFF_AFTER_PAUSE_MS = 30000;' in v318)
check('⓪-4 tick 자동 종료 — 오너 대기는 STANDBY_MELODY_MS · 일반은 AUTO_OFF_AFTER_PAUSE_MS 로 autoOffIdle()',
      '(ownerHandsfreeOn423() ? STANDBY_MELODY_MS : AUTO_OFF_AFTER_PAUSE_MS)) autoOffIdle();' in v318
      and 'function autoOffIdle(){' in v318)
check('⓪-5 진단 API 로 STANDBY_MELODY_MS 노출', 'STANDBY_MELODY_MS: STANDBY_MELODY_MS,' in v318)
check('⓪-6 루트 ↔ android assets 미러 SHA-256 일치(v318)', sha(os.path.join(ROOT, 'modules/v318-stereo-tier.js')) == sha(os.path.join(ASSETS, 'modules/v318-stereo-tier.js')))
bad = []
try:
    import esprima
    for f in ['modules/v318-stereo-tier.js', 'modules/notices.js']:
        try: esprima.parseScript(rd(os.path.join(ROOT, f)))
        except Exception as e: bad.append(f + ':' + str(e)[:100])
except ImportError:
    bad.append('esprima missing')
check('⓪-7 esprima ES5 — v318-stereo-tier.js · notices.js 파싱 통과', not bad, bad[:2])
nt = rd(os.path.join(ROOT, 'modules/notices.js'))
check('⓪-8 v434 공지 7개 국어 — 1분 대기·2분 30초 멜로디 문구 포함 (ko/en/ja/zh/th/vi/es) · v433 공지 보존',
      nt.count('June bee v434') == 7 and nt.count('June bee v433') == 7
      and nt.count('1분 동안 말이 없으면 대기 모드') == 1 and nt.count('2 minutes 30 seconds') == 1
      and nt.count('2 分 30 秒') == 2 and nt.count('2 นาที 30 วินาที') == 1
      and nt.count('2 phút 30 giây') == 1 and nt.count('2 minutos 30 segundos') == 1)

# ============================================================================
#  하네스
# ============================================================================
import v413_diet_bench as B
H = B.load_v410_harness()
ALL_ERRS = []

def boot(br, lang='ko'):
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(H['BRIDGE']); ctx.add_init_script(H['INIT_JS'])
    ctx.add_init_script("try{ localStorage.setItem('ui_lang_v1','" + lang + "'); localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb420_first_closed_v1','2027-01-01'); localStorage.setItem('jb355_deals_pop_v1','2027-01-01'); }catch(e){}")
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs = []; cerrs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
    pg.on('console', lambda m: cerrs.append(m.text[:240]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(4200)
    return ctx, pg, errs, cerrs

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])
    ctx, pg, errs, cerrs = boot(br)

    print('\n[① 런타임 — 1분 무음 → 대기 모드 + 기존 대기 멜로디 → 2분 30초 뒤 자동 완전 OFF]')
    pg.evaluate("""() => { window.__origSt433 = window.jb318.st; window.__c433 = { melody:0, begin:0, end:0, earStop:0, off:0 };
      var A = window.AndroidNative || {}; A.pauseMelodyOnly = function(){ window.__c433.melody++; return true; };
      A.pauseBegin = function(){ window.__c433.begin++; return true; }; A.pauseEnd = function(){ window.__c433.end++; return true; };
      A.cancelListening = function(){ return true; }; window.AndroidNative = A;
      try { window.__origIsOn433 = jb410OwnerMode.isOn; } catch(e) {}
      window.__earOn433 = true;
      window.jb318.v221EarStop = function(){ window.__c433.earStop++; window.__earOn433 = false; };
      window.addEventListener('jb379:autooff', function(){ window.__c433.off++; });
      window.v318.resetState(); }""")

    # ---- 일반(비오너) — 6초 그대로 ----
    pg.evaluate("() => { jb410OwnerMode.isOn = function(){ return false; }; window.jb318.st = function(){ var s=window.__origSt433(); s.earOn = (window.__earOn433 !== false); s.dialogOn=false; return s; }; }")
    pg.wait_for_timeout(150)
    g = J(pg, "(function(){ return { ms: v318.pauseSilenceMs(), base: v318.PAUSE_SILENCE_MS, auto: v318.AUTO_OFF_AFTER_PAUSE_MS, mel: v318.STANDBY_MELODY_MS }; })()")
    check('①-1 일반 핸즈프리 — 무음 대기 6,000ms 그대로 (STANDBY_MELODY_MS=150000 · AUTO_OFF 30000)',
          g['ms'] == 6000 and g['base'] == 6000 and g['auto'] == 30000 and g['mel'] == 150000, g)
    pg.evaluate("() => { window.__c433.melody=0; window.__c433.end=0; window.__c433.earStop=0; v318.resume(); try{ v318.enterPause(false,'silence'); }catch(e){} }")
    pg.wait_for_timeout(250)
    g1 = J(pg, "(function(){ return { paused: v318.isPaused(), ps: v318.pausedSince() }; })()")
    pg.evaluate("() => { v318.setNow(v318.pausedSince() + 30500); v318.tick(); }")
    pg.wait_for_timeout(200)
    g2 = J(pg, "(function(){ return { paused:v318.isPaused(), earStop: window.__c433.earStop, end: window.__c433.end }; })()")
    pg.evaluate("() => { v318.setNow(0); }")
    check('①-2 일반 대기 — 30초 지나면 자동 OFF 그대로 (비오너 변화 없음)',
          g1['paused'] is True and g2['paused'] is False and g2['earStop'] >= 1, [g1, g2])

    # ---- 오너 모드 핸즈프리 — 1분 무음 → 대기 + 멜로디 → 150초 뒤 자동 완전 OFF ----
    pg.evaluate("() => { window.__earOn433 = true; jb410OwnerMode.isOn = function(){ return true; }; window.v318.resetState(); window.__c433.melody=0; window.__c433.begin=0; window.__c433.end=0; window.__c433.earStop=0; window.__c433.off=0; }")
    pg.wait_for_timeout(200)
    o = J(pg, "(function(){ return { ms: v318.pauseSilenceMs(), hf: v318.ownerHandsfreeOn(), ownerMs: v318.OWNER_PAUSE_SILENCE_MS }; })()")
    check('①-3 오너 모드 핸즈프리 — 무음 1분(60,000ms)이면 대기 모드 진입 (구 5분 300000 → 60000)', o['ms'] == 60000 and o['ownerMs'] == 60000 and o['hf'] is True, o)
    pg.evaluate("() => { v318.resume(); try{ v318.enterPause(false,'silence'); }catch(e){} }")
    pg.wait_for_timeout(950)
    o1 = J(pg, "(function(){ var b=document.getElementById('v423StandbyBtn'); return { paused:v318.isPaused(), ps:v318.pausedSince(), calls:window.__c433, btnOn: !!(b && b.classList.contains('on')) }; })()")
    check('①-4 대기 진입 → 기존 대기 멜로디(pauseMelodyOnly) 재생 · 음성 안내(pauseBegin) 0 · 화면 위 [대기 모드 · 다시 시작] 버튼',
          o1['paused'] is True and o1['calls']['melody'] == 1 and o1['calls']['begin'] == 0 and o1['btnOn'] is True, o1)
    pg.evaluate("() => { v318.setNow(v318.pausedSince() + 149000); v318.tick(); }")
    pg.wait_for_timeout(250)
    o2 = J(pg, "(function(){ return { paused:v318.isPaused(), earStop:window.__c433.earStop, end:window.__c433.end, off:window.__c433.off }; })()")
    check('①-5 대기 149초 — 아직 대기 중 · 멜로디 계속 · 완전 OFF 안 됨 (2~3분 유지)',
          o2['paused'] is True and o2['earStop'] == 0 and o2['end'] == 0, o2)
    pg.evaluate("() => { v318.setNow(v318.pausedSince() + 151000); v318.tick(); }")
    pg.wait_for_timeout(300)
    o3 = J(pg, "(function(){ return { paused:v318.isPaused(), earStop:window.__c433.earStop, end:window.__c433.end, off:window.__c433.off }; })()")
    check('①-6 대기 151초 — 대기 멜로디 끝 → 번역기(핸즈프리) 자동 완전 OFF (v221EarStop · pauseEnd · jb379:autooff)',
          o3['paused'] is False and o3['earStop'] >= 1 and o3['end'] >= 1 and o3['off'] >= 1, o3)
    pg.evaluate("() => { v318.setNow(0); jb410OwnerMode.isOn = window.__origIsOn433; window.jb318.st = window.__origSt433; try{ v318.resume(); }catch(e){} }")
    pg.wait_for_timeout(300)

    print('\n[② 콘솔·페이지 오류]')
    check('②-1 콘솔 오류 · 페이지 오류 0', len(errs) == 0 and len(cerrs) == 0, {'pageerror': errs[:3], 'console': cerrs[:3]})
    br.close()

print('\n==============================')
print('RESULT  PASS=%d  FAIL=%d' % (PASS, FAIL))
if FAILS: print('FAILS:', FAILS)
sys.exit(0 if FAIL == 0 else 1)
