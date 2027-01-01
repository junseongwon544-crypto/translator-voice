#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v434 QA — 169번 상태바·내비게이션 바 완전 숨김(근본 수정) + 절전/대기 화면 검정 풀스크린(오버레이 + 네이티브 검정/숨김)
  ⓪ 정적 — MainActivity 라이프사이클 재숨김 · 네이티브 insetsController · SHORT_EDGES · setPowerSaveOverlay(BLACK)
            themes.xml(windowFullscreen · transparent bars · shortEdges) · v431-polish #v431Oled 풀스크린 검정 · 미러 SHA · ES5 · v434 공지
  ① 런타임 — 절전 ON → #v431Oled 가 뷰포트를 빈틈없이(100vw×100vh) 검정으로 덮고 네이티브 setPowerSaveOverlay(true) 호출 · 해제 시 false
Run: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v434_immersive_qa.py
"""
import hashlib, json, os, re, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
MA = os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt')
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

print('\n[⓪ 정적 — MainActivity 169 · themes · 절전 오버레이 · 미러 SHA · ES5]')
ma = rd(MA)
themes = rd(os.path.join(ROOT, 'android/app/src/main/res/values/themes.xml'))
v431 = rd(os.path.join(ROOT, 'modules/v431-polish.js'))
nt = rd(os.path.join(ROOT, 'modules/notices.js'))

check('⓪-1 라이프사이클 재숨김 — onStart · onWindowFocusChanged · onConfigurationChanged · onResume 에서 applyImmersiveNavBar423 재호출',
      'override fun onStart()' in ma and 'override fun onWindowFocusChanged(hasFocus: Boolean)' in ma
      and 'override fun onConfigurationChanged(newConfig: android.content.res.Configuration)' in ma
      and ma.count('applyImmersiveNavBar423()') >= 7, ma.count('applyImmersiveNavBar423()'))
check('⓪-2 onCreate 재숨김 예약 — installImmersiveWatchers() + scheduleImmersiveRehide(200L) · postDelayed 재시도 · setOnSystemUiVisibilityChangeListener',
      'installImmersiveWatchers()' in ma and 'scheduleImmersiveRehide(200L)' in ma and 'private fun scheduleImmersiveRehide(' in ma
      and 'ui.postDelayed(' in ma and 'setOnSystemUiVisibilityChangeListener' in ma)
check('⓪-3 API 30+ 네이티브 — window.insetsController.hide(statusBars or navigationBars) · BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE · layoutInDisplayCutoutMode SHORT_EDGES',
      'w.insetsController' in ma and 'ic.hide(WindowInsets.Type.statusBars() or WindowInsets.Type.navigationBars())' in ma
      and 'WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE' in ma
      and 'LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES' in ma)
check('⓪-4 인셋 리스너 — 몰입형 중 systemBars 인셋을 여백으로 밀어 넣지 않음(컷아웃·IME 만) · 상태바/내비바 visible 감지 시 재숨김',
      'WindowInsets.Type.displayCutout()' in ma and 'insets.isVisible(WindowInsets.Type.statusBars())' in ma
      and 'WindowInsets.Type.navigationBars())' in ma and 'scheduleImmersiveRehide(200L + immersiveRehideAttempts * 150L)' in ma
      and 'if (immersiveNavOn) {' in ma)
check('⓪-5 절전/대기 오버레이 네이티브 — setPowerSaveOverlay(on) · Color.BLACK · paintSystemBars423 + applyImmersiveNavBar423 · powerSaveOverlayOn',
      'fun setPowerSaveOverlay(on: Boolean): Boolean' in ma and 'powerSaveOverlayOn' in ma
      and 'paintSystemBars423(if (powerSaveOverlayOn) Color.BLACK else Color.parseColor(themeColorHex))' in ma
      and 'if (powerSaveOverlayOn) Color.BLACK else Color.parseColor(themeColorHex)' in ma)
check('⓪-6 themes.xml 169 — windowFullscreen true · statusBarColor/navigationBarColor transparent · shortEdges · windowDrawsSystemBarBackgrounds',
      'android:windowFullscreen">true' in themes and 'android:statusBarColor">@android:color/transparent' in themes
      and 'android:navigationBarColor">@android:color/transparent' in themes
      and 'android:windowLayoutInDisplayCutoutMode">shortEdges' in themes and 'android:windowDrawsSystemBarBackgrounds">true' in themes)
check('⓪-7 #v431Oled 풀스크린 검정 — inset:0 · width/height 100vw/100vh/100dvh · html.v431PowerSave 검정 배경 · background #000000',
      '#v431Oled{position:fixed;left:0;top:0;right:0;bottom:0;inset:0;width:100vw;height:100vh;height:100dvh' in v431
      and 'html.v431PowerSave,html.v431PowerSave body{background:#000000 !important' in v431
      and 'background:#000000;color:rgba(255,255,255,.34)' in v431)
check('⓪-8 절전 진입/해제 시 네이티브 통지 — notifyPowerNative434 → AndroidBridge/AndroidNative.setPowerSaveOverlay(!!on)',
      'function notifyPowerNative434(on)' in v431 and 'setPowerSaveOverlay' in v431
      and "var A = window.AndroidBridge || window.AndroidNative;" in v431
      and 'try { notifyPowerNative434(PS.on); }' in v431)
check('⓪-9 v434 공지 7개 국어 — 시계줄·3버튼 바 완전 숨김 + 절전 화면 검정 + 1분 대기 멜로디 문구 · v433 공지 보존',
      nt.count('June bee v434') == 7 and nt.count('June bee v433') == 7
      and nt.count('위쪽 시계줄(상태바)과 아래쪽 3버튼 바') == 1 and nt.count('top clock bar (status bar)') == 1
      and nt.count('1분 동안 말이 없으면 대기 모드') == 1)
bad = []
try:
    import esprima
    for f in ['modules/v431-polish.js', 'modules/v318-stereo-tier.js', 'modules/notices.js']:
        try: esprima.parseScript(rd(os.path.join(ROOT, f)))
        except Exception as e: bad.append(f + ':' + str(e)[:90])
except ImportError:
    bad.append('esprima missing')
check('⓪-10 esprima ES5 — v431-polish.js · v318-stereo-tier.js · notices.js 파싱 통과', not bad, bad[:3])
mir = []
for f in ['v431-polish.js', 'v318-stereo-tier.js', 'notices.js', 'v347-gems.js', 'v433-airport-taxi.js', 'v433-anim.js']:
    if sha(os.path.join(ROOT, 'modules', f)) != sha(os.path.join(ASSETS, 'modules', f)): mir.append(f)
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mir.append('index.html')
check('⓪-11 루트 ↔ android assets 미러 SHA-256 일치 (index.html · v431 · v318 · notices · v433 · v433-anim · v347)', not mir, mir)
html = rd(INDEX)
check('⓪-12 버전 1.0.237 / versionCode 437 — 푸터 2곳 · V265_VERSION · build.gradle.kts',
      html.count('June bee Version 1.0.237') == 2 and "var V265_VERSION = '1.0.' + '237', V265_VERSION_CODE = 437;" in html
      and re.search(r'versionCode\s*=\s*437\b', rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))) is not None
      and 'versionName = "1.0.237"' in rd(os.path.join(ROOT, 'android/app/build.gradle.kts')))

# ============================================================================
#  하네스
# ============================================================================
import v413_diet_bench as B
H = B.load_v410_harness()
ALL_ERRS = []

def boot(br, w=1280, h=800):
    ctx = br.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(H['BRIDGE']); ctx.add_init_script(H['INIT_JS'])
    ctx.add_init_script("try{ localStorage.setItem('ui_lang_v1','ko'); localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb420_first_closed_v1','2027-01-01'); localStorage.setItem('jb355_deals_pop_v1','2027-01-01'); localStorage.setItem('jb355_deals_bar_v1','2027-01-01'); }catch(e){}")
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

    print('\n[① 런타임 — 절전/대기 오버레이 검정 풀스크린 + 네이티브 검정/숨김 통지]')
    pg.evaluate("""() => { window.__ps434 = []; try { window.AndroidBridge = window.AndroidBridge || {}; window.AndroidBridge.setPowerSaveOverlay = function(on){ window.__ps434.push(!!on); return true; }; } catch(e) {} }""")
    pg.evaluate("() => { jb431Polish.power.set(true); }"); pg.wait_for_timeout(500)
    a = J(pg, """(function(){ var o=document.getElementById('v431Oled'); var cs=o? getComputedStyle(o):null; var r=o? o.getBoundingClientRect():null;
      return { on: !!(o && o.classList.contains('on')), bg: cs? cs.backgroundColor : '', pos: cs? cs.position : '', w: r? r.width : 0, h: r? r.height : 0,
        vw: window.innerWidth, vh: window.innerHeight, rootPs: document.documentElement.classList.contains('v431PowerSave'),
        rootBg: getComputedStyle(document.documentElement).backgroundColor, bodyBg: getComputedStyle(document.body).backgroundColor,
        calls: (window.__ps434||[]).slice() }; })()""")
    check('①-1 절전 ON → #v431Oled 가 뷰포트 전체(가로·세로 100%)를 검정(rgb(0,0,0))으로 덮음 · html.v431PowerSave',
          a['on'] and a['bg'] == 'rgb(0, 0, 0)' and a['pos'] == 'fixed' and abs(a['w'] - a['vw']) <= 1 and abs(a['h'] - a['vh']) <= 1
          and a['rootPs'] and a['rootBg'] == 'rgb(0, 0, 0)' and a['bodyBg'] == 'rgb(0, 0, 0)', a)
    check('①-2 절전 ON → 네이티브 setPowerSaveOverlay(true) 호출 (상태바·내비바 검정 + hide(systemBars) 요청)', a['calls'] == [True], a['calls'])
    pg.wait_for_timeout(300)
    pg.evaluate("() => { document.getElementById('v431Oled').click(); }"); pg.wait_for_timeout(450)
    b = J(pg, """(function(){ var o=document.getElementById('v431Oled'); return { on: !!(o && o.classList.contains('on')), rootPs: document.documentElement.classList.contains('v431PowerSave'), calls: (window.__ps434||[]).slice() }; })()""")
    check('①-3 절전 화면 터치 → 해제 · 네이티브 setPowerSaveOverlay(false) 호출 (테마색 복귀) · html.v431PowerSave 해제',
          b['on'] is False and b['rootPs'] is False and b['calls'] == [True, False], b)

    print('\n[② 콘솔·페이지 오류]')
    check('②-1 콘솔 오류 · 페이지 오류 0', len(errs) == 0 and len(cerrs) == 0, {'pageerror': errs[:3], 'console': cerrs[:3]})
    br.close()

print('\n==============================')
print('RESULT  PASS=%d  FAIL=%d' % (PASS, FAIL))
if FAILS: print('FAILS:', FAILS)
sys.exit(0 if FAIL == 0 else 1)
