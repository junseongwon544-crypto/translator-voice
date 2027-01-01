#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v424 검사 — June bee v426 (1.0.226 / versionCode 426) · v424 회귀(버전 갱신)
  154 번역기 잔여 티켓 시간 배지(남은 42분 / 00:42:15) + 5분 이하·0분 충전 배너 → 티켓 충전 시트(국가 통화 1줄)
  151 예약 대화방 무료 통화 / 번역 통화 + 차감 안내 + 티켓 구매 시트 + 통화 받기 ON/OFF·예약 확정 조건(문의 CTA)
  50  추천인 코드 1회 등록(설정) + BeeChat ID/@ID + QR 원터치 + 스마트 QR(?shop=&ref=) + 배너/자동 채움
  4   가격표·정책 UI 동기화 — 지점·오너 티켓·오너 AI 비서·유저 30/60분 5개국 통화·프리미엄 해외 5개국 · PRO 해외 보류
  스티어링: v423 AndroidBridge.setThemeColor · MainActivity edge-to-edge(scrim·decorView·FLAG) · 3분할/2분할 세로 구분선 테마 파랑
            · BeeChat 헤더 [친구+] [설정] [X] 첫 렌더 순서 고정
  ⓪ 정적 — 버전 1.0.226/426 · 미러 SHA · esprima ES5 · index.html ≤ 4,290,000 B · v424-loader · 핵심 불변식 · 7개 국어
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v424_qa_bundle.py
"""
import hashlib, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
ALERTS = os.path.join(ROOT, 'modules', 'alerts')
SHOTS = '/workspace/work/v424-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
os.makedirs(SHOTS, exist_ok=True)
sys.path.insert(0, HERE)

PASS = 0; FAIL = 0; FAILS = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILS.append(name + (' | ' + str(detail)[:1100] if detail != '' else '')); print('  FAIL ' + name + ('  >> ' + str(detail)[:1100] if detail != '' else ''))
def rd(p): return open(p, encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def _git(*args): return subprocess.run(['git', '-C', ROOT] + list(args), capture_output=True, text=True, timeout=30).stdout.strip()
def J(pg, js): return json.loads(pg.evaluate("() => JSON.stringify(" + js + ")"))

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — 버전 1.0.226/426 · 미러 SHA · esprima ES5 · index.html ≤ 4,290,000 B · v424-loader · 핵심 불변식 · 7개 국어]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
v397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
v347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
v423 = rd(os.path.join(ROOT, 'modules/v423-ux.js'))
v424 = rd(os.path.join(ROOT, 'modules/v424-core.js'))
v422 = rd(os.path.join(ROOT, 'modules/v422-ux.js'))
v385 = rd(os.path.join(ROOT, 'modules/v385-beechat.js'))
v421 = rd(os.path.join(ROOT, 'modules/v421-ux.js'))
ch3 = rd(os.path.join(ROOT, 'modules/ch3-messenger.js'))
v318 = rd(os.path.join(ROOT, 'modules/v318-stereo-tier.js'))
v326 = rd(os.path.join(ROOT, 'modules/v326-tune-panel.js'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))
MA = rd(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'))
themes = rd(os.path.join(ROOT, 'android/app/src/main/res/values/themes.xml'))
colors = rd(os.path.join(ROOT, 'android/app/src/main/res/values/colors.xml'))
manifest = rd(os.path.join(ROOT, 'android/app/src/main/AndroidManifest.xml'))

check('⓪-1 build.gradle.kts versionCode 435 · versionName "1.0.235" (v435)',
      re.search(r'versionCode\s*=\s*435\b', gradle) is not None and 'versionName = "1.0.235"' in gradle)
check('⓪-2 index.html 1.0.235 (v435) — 푸터 2곳 · V265_VERSION 235/435 · 1.0.225 0회 · %d B ≤ 4,290,000 B' % idx_bytes,
      html.count('June bee Version 1.0.235') == 2 and "var V265_VERSION = '1.0.' + '235', V265_VERSION_CODE = 435;" in html
      and '1.0.225' not in html and idx_bytes <= 4290000, idx_bytes)
check('⓪-3 v160 1.0.226 (7) · v349 1.0.226 (7) · v342 1.0.226/426 · v397 fallback 1.0.226',
      v160.count('June bee Version 1.0.226') == 7 and v349.count('June bee Version 1.0.226') == 7
      and "var VERSION = '1.0.226', VERSION_CODE = 426;" in v342 and "return '1.0.226'; }" in v397)
check('⓪-4 v424-loader — v347-gems 에 v424Loader · v424-core.js 로드 · v423Loader 뒤 · index.html 에 v424-core.js 인라인 0',
      'v424Loader' in v347 and "files = ['v424-core.js']" in v347 and v347.find('v424Loader') > v347.find('v423Loader')
      and 'v424-core.js' not in html and 'jb424Core' not in html)
# 미러 SHA
mirror_bad = []
for rel in ['index.html', 'privacy.html', 'manifest.json', 'icon-192.png', 'icon-512.png']:
    a = os.path.join(ROOT, rel); b = os.path.join(ASSETS, rel)
    if not (os.path.exists(a) and os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append(rel)
for f in sorted(os.listdir(os.path.join(ROOT, 'modules'))):
    if not f.endswith('.js'): continue
    a = os.path.join(ROOT, 'modules', f); b = os.path.join(ASSETS, 'modules', f)
    if not (os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append('modules/' + f)
if os.path.isdir(ALERTS):
    for f in sorted(os.listdir(ALERTS)):
        a = os.path.join(ALERTS, f); b = os.path.join(ASSETS, 'modules', 'alerts', f)
        if not (os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append('modules/alerts/' + f)
check('⓪-5 루트 ↔ android assets 미러 SHA-256 일치 — index · privacy · manifest · 아이콘 · modules/*.js · alerts (0개 불일치)', not mirror_bad, mirror_bad[:6])
# ES5
bad_es5 = []
try:
    import esprima
    for f in sorted(os.listdir(os.path.join(ROOT, 'modules'))):
        if not f.endswith('.js'): continue
        try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
        except Exception as e: bad_es5.append(f + ':' + str(e)[:60])
    for i, b in enumerate(re.findall(r'<script(?![^>]*\bsrc=)(?![^>]*type="text/plain")[^>]*>(.*?)</script>', html, re.S)):
        try: esprima.parseScript(b)
        except Exception as e: bad_es5.append('index_inline_' + str(i) + ':' + str(e)[:60])
except ImportError:
    bad_es5.append('esprima missing')
check('⓪-6 esprima ES5 — modules/*.js 전체 + index.html 인라인 스크립트 파싱 통과', not bad_es5, bad_es5[:5])
check('⓪-7 핵심 불변식 — 소음 문턱 -46dB · 증폭 3.2x · 일반 핸즈프리 무음 6초(6000ms) · 오너 1분(60000ms, v434) 그대로',
      'gain: 3.2' in v326 and 'floorDb: -46' in v326 and 'var PAUSE_SILENCE_MS = 6000;' in v318
      and 'var OWNER_PAUSE_SILENCE_MS = 60000;' in v318 and 'function pauseSilenceMs423' in v318)
# notices — v426 카드가 맨 위 1장(7개 국어) · 바로 아래 v425 카드 유지
n_ok = True
try:
    nbody_i = notices.find('noticeBody:{')
    ko_part = notices[nbody_i:nbody_i + 5200]
    n_ok = ('<div class="ncard"><b class="nttl">June bee v426 업데이트</b>' in ko_part)
    n_ok = n_ok and ko_part.find('June bee v426 업데이트') < ko_part.find('June bee v425 업데이트')
    for lang_mark in ['June bee v426 update', 'June bee v426 アップデート', 'June bee v426 更新', 'อัปเดต June bee v426', 'Cập nhật June bee v426', 'Actualización June bee v426']:
        if notices.count(lang_mark) != 1: n_ok = False
    for lang_mark in ['June bee v425 update', 'June bee v425 アップデート', 'June bee v425 更新', 'อัปเดต June bee v425', 'Cập nhật June bee v425', 'Actualización June bee v425']:
        if notices.count(lang_mark) != 1: n_ok = False
except Exception:
    n_ok = False
check('⓪-8 notices.js — 맨 위에 v426 공지 카드 1장(7개 국어) 추가 · 바로 아래 v425 카드 유지(언어별 v426·v425 각 1회 · ko 맨 앞)', n_ok and notices.count('June bee v426 업데이트') == 1 and notices.count('June bee v425 업데이트') == 1)
check('⓪-9 (스티어링) v423 테마색 브리지 — window.AndroidNative 단독 참조 0 · AndroidBridge || AndroidNative 로 호출(실기기 원인 수정)',
      'var A = window.AndroidBridge || window.AndroidNative;' in v423 and 'var A = window.AndroidNative;' not in v423
      and v423.count('window.AndroidNative') == 1)
check('⓪-10 (스티어링) MainActivity.kt — paintSystemBars423 공용 함수 · Q+ contrast scrim 제거 · decorView/rootFrame/status/nav 색 · FLAG_DRAWS_SYSTEM_BAR_BACKGROUNDS + TRANSLUCENT 제거 · applyImmersive/setThemeColor/setNavBarHidden 모두 호출 · 구형 systemUiVisibility 폴백',
      all(x in MA for x in ['private fun paintSystemBars423(c: Int)', 'isStatusBarContrastEnforced = false', 'isNavigationBarContrastEnforced = false',
                            'w.decorView.setBackgroundColor(c)', 'rootFrame.setBackgroundColor(c)', 'w.statusBarColor = c', 'w.navigationBarColor = c',
                            'FLAG_DRAWS_SYSTEM_BAR_BACKGROUNDS', 'FLAG_TRANSLUCENT_STATUS or android.view.WindowManager.LayoutParams.FLAG_TRANSLUCENT_NAVIGATION',
                            'paintSystemBars423(c0)', 'paintSystemBars423(c)', 'paintSystemBars423(Color.parseColor(themeColorHex))',
                            'SYSTEM_UI_FLAG_IMMERSIVE_STICKY'])
      and MA.count('private fun paintSystemBars423(c: Int)') == 1)
check('⓪-11 (v434 169 갱신) 테마 — themes.xml Theme.JuneBee(windowBackground = june_bee_theme_blue · windowFullscreen true · statusBarColor/navigationBarColor = transparent · shortEdges) · colors.xml june_bee_theme_blue #2563EB · AndroidManifest application theme="@style/Theme.JuneBee"',
      'name="Theme.JuneBee"' in themes and 'android:windowBackground">@color/june_bee_theme_blue' in themes
      and 'android:windowFullscreen">true' in themes
      and 'android:statusBarColor">@android:color/transparent' in themes and 'android:navigationBarColor">@android:color/transparent' in themes
      and 'android:windowLayoutInDisplayCutoutMode">shortEdges' in themes
      and 'name="june_bee_theme_blue">#2563EB' in colors and 'android:theme="@style/Theme.JuneBee"' in manifest)
check('⓪-12 (스티어링) v421 가게 추가 안내 — 6개월 1호점·2호점 무료 → 이후 1호점만 무료, 2호점부터 지점 티켓(1주 300 THB / 200,000 VND · 1개월 4장 1,200 THB)로 교체 · 옛 3호점 150 THB 문구 0',
      '오픈 6개월(제휴 기간)은 1호점 · 2호점 무료' in v421 and '6개월 후 1호점만 무료 · 2호점부터 지점 티켓(1주 300 THB / 200,000 VND · 1개월 4장 1,200 THB)' in v421
      and '무료 등록 2호점까지' not in v421 and '3호점부터 150 THB' not in v421)
# 광고 제거 오표기 0 (현행 모듈·index, 옛 공지 아카이브 제외)
bad_ad = []
for f in sorted(os.listdir(os.path.join(ROOT, 'modules'))):
    if not f.endswith('.js') or f == 'notices-archive.js': continue
    if '광고 제거' in rd(os.path.join(ROOT, 'modules', f)) or '광고제거' in rd(os.path.join(ROOT, 'modules', f)): bad_ad.append(f)
if '광고 제거' in html or '광고제거' in html: bad_ad.append('index.html')
check('⓪-13 가격표 오표기 — 현행 모듈·index.html 에 「광고 제거」 0건', not bad_ad, bad_ad[:5])
# v424 7개 국어 사전 완결성
t_missing = []
try:
    ti = v424.find('var T = {'); tj = v424.find('\n  };', ti)
    tblock = v424[ti:tj]
    keys = re.findall(r"^\s{4}([a-zA-Z0-9_]+):\s*\{(.*)\},?\s*$", tblock, re.M)
    for k, body in keys:
        for lg in ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']:
            if not re.search(r'(^|[,\s])' + lg + r':', body): t_missing.append(k + ':' + lg)
except Exception as e:
    t_missing.append('parse:' + str(e))
used = set(re.findall(r"t424\('([a-zA-Z0-9_]+)'", v424))
defined = set(re.findall(r"^\s{4}([a-zA-Z0-9_]+):\s*\{ ko:", v424, re.M))
check('⓪-14 v424 7개 국어 사전 — 모든 키에 ko/en/ja/zh/th/vi/es 누락 0 · t424() 참조 키 누락 0', not t_missing and len(defined) >= 80 and not (used - defined),
      (t_missing[:5], sorted(used - defined), len(defined)))
check('⓪-15 v424 가격 상수 — 지점(300 THB / 200,000 VND · 1,200 THB) · 오너(15 THB / 10,000 VND · 150 THB / 100,000 VND) · 유저 5개국(0.50/$1/500원/1,000원/950원/1,900원/¥80/¥150/¥300/€0.50/€1/¥4/¥7/¥14) · 프리미엄(28,000원/$19/€18/¥2,950/¥140) · PRO 해외 보류',
      all(x in v424 for x in ['300 THB / 200,000 VND', '1,200 THB', '15 THB / 10,000 VND', '150 THB / 100,000 VND',
                              "open30: '$0.50', open60: '$1', reg30: '$1', reg60: '$2'",
                              "open30: '500원', open60: '1,000원', reg30: '950원', reg60: '1,900원'",
                              "open30: '¥80', open60: '¥150', reg30: '¥150', reg60: '¥300'",
                              "open30: '€0.50', open60: '€1', reg30: '€1', reg60: '€2'",
                              "open30: '¥4', open60: '¥7', reg30: '¥7', reg60: '¥14'",
                              "price: '28,000원'", "price: '$19'", "price: '€18'", "price: '¥2,950'", "price: '¥140'",
                              'proOverseasHold', 'smartQrUrl424', 'jb424TicketRemainMs', 'jb424_pending_ref_v1', 'jb424_referral_v1',
                              'var LS_TICKET_SIM = \'jb424_ticket_remain_ms\'', 'jb424_call_accept']))
check('⓪-16 v424 구분선 CSS — 3분할·2분할 창 사이 세로 구분선 2px var(--v422theme,#2563EB) · ch3 양쪽 inset · POS 왼쪽 inset',
      all(x in v424 for x in ['.v417InSlot.v417Br{border-right:2px solid var(--v422theme,#2563EB) !important}',
                              '#ch3App.v417InSlot{box-shadow:inset 2px 0 0 0 var(--v422theme,#2563EB),inset -2px 0 0 0 var(--v422theme,#2563EB) !important}',
                              '#v417Pos.v417InSlot{box-shadow:inset 2px 0 0 0 var(--v422theme,#2563EB) !important}']))
check('⓪-17 (스티어링) BeeChat 헤더 순서 첫 렌더 고정 — ch3 headerHtml 에 openSettings 가 close 보다 먼저 · v385 가 close 를 맨 끝 유지 · v422 런타임 appendChild(closeB) 제거',
      ch3.find('data-act="openSettings"') < ch3.find('data-act="close"', ch3.find('function headerHtml'))
      and 'closeEnd' in v385 and "head.appendChild(closeEnd)" in v385
      and "head.appendChild(closeB)" not in v422)

# ============================================================================
#  공통 하네스
# ============================================================================
import v413_diet_bench as B
H = B.load_v410_harness()
MOCK_JS = H['MOCK_JS']
DATE_FIX = "(function(){ try { var OD=Date; var FIX=new OD('2027-01-01T15:30:00+09:00').getTime(); function D(){ if(!(this instanceof D)) return new OD(FIX).toString(); if(arguments.length===0) return new OD(FIX); return new (Function.prototype.bind.apply(OD,[null].concat(Array.prototype.slice.call(arguments))))(); } D.now=function(){ return FIX; }; D.parse=OD.parse; D.UTC=OD.UTC; D.prototype=OD.prototype; window.Date=D; } catch(e){} })();"

def close_popups(pg):
    try:
        pg.evaluate("() => { try{ localStorage.setItem('jb355_deals_pop_v1','2027-01-01'); localStorage.setItem('jb355_deals_bar_v1','2027-01-01'); var p=document.getElementById('v355DealsPop'); if(p) p.hidden=true; var n=document.getElementById('v382NudgeModal'); if(n) n.hidden=true; var q=document.getElementById('v341QrHint'); if(q) q.hidden=true; var hints=document.querySelectorAll('.v341qrHint,.v272logoHint'); for(var i=0;i<hints.length;i++) hints[i].style.display='none'; var sh=document.querySelectorAll('.v420Sheet'); for(var j=0;j<sh.length;j++) sh[j].hidden=true; var fd=document.querySelectorAll('.v420FirstDeal'); for(var k=0;k<fd.length;k++) fd[k].hidden=true; try{ if(window.jb420Ux && jb420Ux.first && typeof jb420Ux.first.close === 'function') jb420Ux.first.close(); }catch(eF){} }catch(e){} }")
    except Exception: pass

def shot(pg, name, scroll_sel=None):
    try:
        close_popups(pg)
        if scroll_sel:
            pg.evaluate("(sel) => { try{ var e=document.querySelector(sel); if(e && e.scrollIntoView) e.scrollIntoView({block:'center'}); }catch(e0){} }", scroll_sel); pg.wait_for_timeout(120); close_popups(pg)
        pg.wait_for_timeout(180)
        st = pg.evaluate("() => { var fd=document.getElementById('v420FirstDeal'); return fd? (fd.hidden? 'hidden' : ('shown:'+getComputedStyle(fd).display)) : 'none'; }")

        if st and st.startswith('shown'):
            print('   [shot] firstDeal still visible before', name, st)
            pg.evaluate("() => { try{ jb420Ux.first.close(); var f=document.getElementById('v420FirstDeal'); if(f){ f.hidden=true; f.style.display='none'; } }catch(e){} }"); pg.wait_for_timeout(60)
        pg.screenshot(path=os.path.join(SHOTS, name))
    except Exception as e: print('   [shot err]', name, str(e)[:120])

def boot_ctx(br, w, h, owner=True):
    ctx = br.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(DATE_FIX); ctx.add_init_script(H['BRIDGE']); ctx.add_init_script(H['INIT_JS']); ctx.add_init_script("try{ localStorage.setItem('jb420_first_closed_v1','2027-01-01'); localStorage.setItem('jb355_deals_pop_v1','2027-01-01'); localStorage.setItem('jb355_deals_bar_v1','2027-01-01'); }catch(e){}")
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS); pg.evaluate(H['MOCK2_JS'])
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(H['SEED_FN'], {'owner': owner}); pg.evaluate(H['SEED2_JS'], {'owner': owner})
    if owner:
        pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pg.wait_for_timeout(2500)
    close_popups(pg)
    return ctx, pg, errs

def set_lang(pg, lg, wait=750):
    pg.evaluate("(l) => { localStorage.setItem('ui_lang_v1', l); }", lg); pg.wait_for_timeout(wait)

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  Context A — 모바일 390×844 (일반 유저)
    # ========================================================================
    print('\n[A. 모바일 390×844 (일반 유저) — 154 · 151 · 50 · 4 · 7개 국어 · UI 겹침 0]')
    ctx, pg, errs = boot_ctx(br, 390, 844, owner=False)
    pg.wait_for_timeout(1200)

    print('\n[⓪-A 런타임 로드 · v424 CSS · pageerror 0]')
    r0 = J(pg, "(function(){ return { v424: !!(window.jb424Core && jb424Core.version === 424), css: !!document.getElementById('v424Css'), cssText: (document.getElementById('v424Css')||{}).textContent.length }; })()")
    check('⓪-A-1 v424-core 로드(version 424) · #v424Css 주입 · index.html 무증가(%d B)' % idx_bytes, r0['v424'] and r0['css'] and r0['cssText'] > 1000 and idx_bytes == 4289858, r0)
    check('⓪-A-2 pageerror 0', len(errs) == 0, errs[:3])

    # ------------------------------------------------------------------------
    print('\n[154 — 번역기 잔여 티켓 시간 배지 · 5분 이하/0분 충전 안내 · 티켓 충전 시트]')
    # ------------------------------------------------------------------------
    b0 = J(pg, """(function(){ var w=document.getElementById('v424TrTicketWrap'); var b=document.getElementById('v424TrTicket'); var p=document.getElementById('inPanelTop'); var l=document.getElementById('inTurnLang');
      function R(e){ if(!e) return null; var r=e.getBoundingClientRect(); return {l:Math.round(r.left),t:Math.round(r.top),r:Math.round(r.right),b:Math.round(r.bottom),w:Math.round(r.width),h:Math.round(r.height)}; }
      var br=R(b), lr=R(l); var ov=false; if(br&&lr) ov = !(br.r<=lr.l || lr.r<=br.l || br.b<=lr.t || lr.b<=br.t);
      return { parent: w? w.parentElement.id:'', main:(document.getElementById('v424TrTicketMain')||{}).textContent||'', time:(document.getElementById('v424TrTicketTime')||{}).textContent||'',
        cls:b?b.className:'', lowHidden: document.getElementById('v424TrTicketLow')? document.getElementById('v424TrTicketLow').hidden : null,
        br:br, lr:lr, overlap:ov, inView: !!(br && br.l>=0 && br.r<=390 && br.t>=0), sw:document.documentElement.scrollWidth, vw:window.innerWidth }; })()""")
    check('154-1 기본 상태 — #inPanelTop 안에 배지 표시(남은 2시간 0분 · 02:00:00) · 언어 알약과 겹침 false · 화면 밖/가로 넘침 0',
          b0['parent'] == 'inPanelTop' and b0['main'] == '남은 2시간 0분' and b0['time'] == '02:00:00' and b0['cls'] == 'v424TrTicket'
          and b0['lowHidden'] is True and b0['overlap'] is False and b0['inView'] and b0['sw'] <= b0['vw'] + 2, b0)
    pg.evaluate("() => { jb424Core.ticket.setRemainMs(42*60000 + 15000, false); }"); pg.wait_for_timeout(350)
    b42 = J(pg, "(function(){ var b=document.getElementById('v424TrTicket'); return { main:document.getElementById('v424TrTicketMain').textContent, time:document.getElementById('v424TrTicketTime').textContent, cls:b.className, lowHidden:document.getElementById('v424TrTicketLow').hidden }; })()")
    check('154-2 42분 15초 — 「남은 42분」 + 「00:42:15」 · low 아님 · 충전 버튼 숨김', b42 == {'main': '남은 42분', 'time': '00:42:15', 'cls': 'v424TrTicket', 'lowHidden': True}, b42)
    pg.evaluate("() => { jb424Core.ticket.setRemainMs(4*60000 + 30000, false); }"); pg.wait_for_timeout(350)
    b4 = J(pg, """(function(){ var b=document.getElementById('v424TrTicket'); var lb=document.getElementById('v424TrTicketLow'); function R(e){ var r=e.getBoundingClientRect(); return {l:Math.round(r.left),t:Math.round(r.top),r:Math.round(r.right),b:Math.round(r.bottom)}; }
      var br=R(b), lr=R(lb); var ov=!(br.r<=lr.l || lr.r<=br.l || br.b<=lr.t || lr.b<=br.t);
      return { main:document.getElementById('v424TrTicketMain').textContent, time:document.getElementById('v424TrTicketTime').textContent, cls:b.className, lowHidden:lb.hidden, lowTxt:lb.textContent, lowVis:lb.getBoundingClientRect().width>0, overlap:ov, lowIn: lr.r<=390 && lr.l>=0, sw:document.documentElement.scrollWidth }; })()""")
    check('154-3 5분 이하(4분 30초) — 배지 low 스타일 · 충전하기 버튼 표시(겹침 0 · 화면 안) · 가로 넘침 0',
          b4['main'] == '남은 4분' and b4['time'] == '00:04:30' and 'low' in b4['cls'] and b4['lowHidden'] is False
          and b4['lowTxt'] == '충전하기' and b4['lowVis'] and b4['overlap'] is False and b4['lowIn'] and b4['sw'] <= 392, b4)
    shot(pg, 'v424_01_translator_ticket_low_390.png')
    pg.evaluate("() => { document.getElementById('v424TrTicketLow').click(); }"); pg.wait_for_timeout(450)
    s1 = J(pg, "(function(){ var ov=document.getElementById('v424TicketSheet'); var u=ov.querySelector('#v424TicketSheetUserLine'); var opts=ov.querySelectorAll('.v424TkOpt'); return { open: !!ov && !ov.hidden, title:(document.getElementById('v424TicketSheetTitle')||{}).textContent||'', txt: ov? ov.innerText.replace(/\\n/g,' | ') : '', user: u? u.textContent : '', nOpts: opts.length, cur:(document.getElementById('v424TicketSheetCur')||{}).textContent||'', sw: ov? ov.querySelector('.v424Card').scrollWidth : 0, cw: ov? ov.querySelector('.v424Card').clientWidth : 0 }; })()")
    check('154-4 충전 버튼 → 티켓 충전 시트 열림 — 제목 「번역 · 통역 티켓 충전」 · 남은 4분/00:04:30 · KRW 한 줄(30분 500원 정가 950원 · 60분 1,000원 정가 1,900원) · 30/60분 2종 · 가로 넘침 0',
          s1['open'] and s1['title'] == '번역 · 통역 티켓 충전' and '남은 4분' in s1['txt'] and '00:04:30' in s1['txt']
          and s1['user'] == '30분 500원 (정가 950원) · 60분 1,000원 (정가 1,900원)' and s1['nOpts'] == 2 and s1['cur'] == 'KRW'
          and '$0.50' not in s1['user'] and '¥' not in s1['user'] and '€' not in s1['user'], s1)
    shot(pg, 'v424_02_ticket_sheet_390.png')
    pg.evaluate("() => { document.getElementById('v424TicketSheetBuy').click(); }"); pg.wait_for_timeout(300)
    buy_toast = J(pg, "(function(){ return (document.getElementById('v397Toast')||{}).textContent || ''; })()")
    check('154-5 티켓 구매 버튼 → 결제 연결 준비 중 안내 토스트', buy_toast == '결제 연결 준비 중이에요 · 곧 열려요', buy_toast)
    pg.evaluate("() => { document.getElementById('v424TicketSheet').hidden=true; jb424Core.ticket.setRemainMs(0, false); }"); pg.wait_for_timeout(350)
    b0z = J(pg, "(function(){ var b=document.getElementById('v424TrTicket'); var lb=document.getElementById('v424TrTicketLow'); return { main:document.getElementById('v424TrTicketMain').textContent, time:document.getElementById('v424TrTicketTime').textContent, cls:b.className, lowHidden:lb.hidden, lowTxt:lb.textContent }; })()")
    pg.evaluate("() => { document.getElementById('v424TrTicket').click(); }"); pg.wait_for_timeout(350)
    sz = J(pg, "(function(){ var ov=document.getElementById('v424TicketSheet'); return { open: !!ov && !ov.hidden, remain:(document.getElementById('v424TicketSheetRemain')||{}).textContent||'', time: ov? ov.querySelector('.v424TkRemain small').textContent : '' }; })()")
    check('154-6 0분 — 「티켓 소진」 empty 스타일 · 충전하기 표시 · 배지 탭 → 시트(남은 0분 · 00:00:00)',
          b0z['main'] == '티켓 소진' and b0z['time'] == '00:00:00' and 'empty' in b0z['cls'] and b0z['lowHidden'] is False and b0z['lowTxt'] == '충전하기'
          and sz['open'] and sz['remain'] == '남은 0분' and sz['time'] == '00:00:00', (b0z, sz))
    pg.evaluate("() => { document.getElementById('v424TicketSheet').hidden=true; }")
    # 5개국 통화 1줄
    cur_exp = {
        'KRW': ('30분 500원 (정가 950원) · 60분 1,000원 (정가 1,900원)', ['$', '€', '¥']),
        'USD': ('30분 $0.50 (정가 $1) · 60분 $1 (정가 $2)', ['원', '€', '¥']),
        'JPY': ('30분 ¥80 (정가 ¥150) · 60분 ¥150 (정가 ¥300)', ['원', '$', '€']),
        'EUR': ('30분 €0.50 (정가 €1) · 60분 €1 (정가 €2)', ['원', '$', '¥']),
        'CNY': ('30분 ¥4 (정가 ¥7) · 60분 ¥7 (정가 ¥14)', ['원', '$', '€'])
    }
    cur_res = {}
    for cur, (exp, bads) in cur_exp.items():
        pg.evaluate("(c) => { localStorage.setItem('jb424_currency_v1', c); }", cur); pg.wait_for_timeout(650)
        pg.evaluate("() => { jb424Core.ticket.sheet(''); }"); pg.wait_for_timeout(250)
        cur_res[cur] = J(pg, "(function(){ var ov=document.getElementById('v424TicketSheet'); var u=document.getElementById('v424TicketSheetUserLine'); return { cur:(document.getElementById('v424TicketSheetCur')||{}).textContent||'', line:u? u.textContent:'', lines: ov.querySelectorAll('#v424TicketSheetUserLine').length }; })()")
        pg.evaluate("() => { document.getElementById('v424TicketSheet').hidden=true; }")
    check('154-7 유저 티켓 5개국 통화 — 각 통화 1줄만 표시(USD $0.50/$1/$2 · KRW 500/1,000/950/1,900 · JPY ¥80/¥150/¥300 · EUR €0.50/€1/€2 · CNY ¥4/¥7/¥14), 다른 통화 기호 0',
          all(cur_res[c]['cur'] == c and cur_res[c]['line'] == cur_exp[c][0] and all(b not in cur_res[c]['line'] for b in cur_exp[c][1]) and cur_res[c]['lines'] == 1 for c in cur_exp), cur_res)
    pg.evaluate("() => { localStorage.removeItem('jb424_currency_v1'); }"); pg.wait_for_timeout(600)
    # 기존 저장 키 연동
    pg.evaluate("() => { jb424Core.ticket.clearSim(); localStorage.setItem('jb366_call_tickets_v1', JSON.stringify({minutes:30, log:[]})); }"); pg.wait_for_timeout(800)
    b30 = J(pg, "(function(){ return { main:document.getElementById('v424TrTicketMain').textContent, time:document.getElementById('v424TrTicketTime').textContent }; })()")
    check('154-8 기존 저장 키(jb366_call_tickets_v1 minutes=30) 연동 — 「남은 30분」 · 00:30:00', b30 == {'main': '남은 30분', 'time': '00:30:00'}, b30)
    pg.evaluate("() => { window.jb424TicketRemainMs = function(){ return 7*60000; }; }"); pg.wait_for_timeout(700)
    hk = J(pg, "(function(){ return { main:document.getElementById('v424TrTicketMain').textContent, time:document.getElementById('v424TrTicketTime').textContent }; })()")
    pg.evaluate("() => { try{ delete window.jb424TicketRemainMs; }catch(e){ window.jb424TicketRemainMs = undefined; } localStorage.setItem('jb423_owner_hf_remain_ms','900000'); }"); pg.wait_for_timeout(700)
    owk = J(pg, "(function(){ return { main:document.getElementById('v424TrTicketMain').textContent, time:document.getElementById('v424TrTicketTime').textContent }; })()")
    pg.evaluate("() => { localStorage.removeItem('jb423_owner_hf_remain_ms'); jb424Core.ticket.setRemainMs(10*60000, true); }"); pg.wait_for_timeout(400)
    run1 = J(pg, "(function(){ return { ms: jb424Core.ticket.remainMs(), time:document.getElementById('v424TrTicketTime').textContent }; })()")
    check('154-9 시뮬레이션 훅 — jb424TicketRemainMs() 7분 · 오너 잔여 키 jb423_owner_hf_remain_ms 15분 · 카운트다운 런 10분(00:10:00)',
          hk == {'main': '남은 7분', 'time': '00:07:00'} and owk == {'main': '남은 15분', 'time': '00:15:00'}
          and run1['time'] == '00:10:00' and 590000 <= run1['ms'] <= 600000, (hk, owk, run1))
    # 7개 국어 (배지 · 충전 버튼)
    pg.evaluate("() => { jb424Core.ticket.setRemainMs(42*60000, false); }"); pg.wait_for_timeout(300)
    exp_main = {'ko': '남은 42분', 'en': '42 min left', 'ja': '残り42分', 'zh': '剩余 42 分钟', 'th': 'เหลือ 42 นาที', 'vi': 'Còn 42 phút', 'es': 'Quedan 42 min'}
    exp_charge = {'ko': '충전하기', 'en': 'Top up', 'ja': 'チャージ', 'zh': '充值', 'th': 'เติมเงิน', 'vi': 'Nạp thêm', 'es': 'Recargar'}
    lang154 = {}
    for lg in ['en', 'ja', 'zh', 'th', 'vi', 'es', 'ko']:
        set_lang(pg, lg, 700)
        pg.evaluate("() => { jb424Core.ticket.setRemainMs(4*60000, false); }"); pg.wait_for_timeout(250)
        lang154[lg] = J(pg, "(function(){ return { main:document.getElementById('v424TrTicketMain').textContent, low:document.getElementById('v424TrTicketLow').textContent }; })()")
    check('154-10 배지 · 충전 버튼 7개 국어 실시간 전환 — en/ja/zh/th/vi/es/ko 모두 해당 언어 문구',
          all(lang154[lg]['main'].replace('4', '42') == exp_main[lg] and lang154[lg]['low'] == exp_charge[lg] for lg in exp_main), lang154)
    pg.evaluate("() => { jb424Core.ticket.clearSim(); localStorage.removeItem('jb423_owner_hf_remain_ms'); localStorage.setItem('jb366_call_tickets_v1', JSON.stringify({minutes:120, log:[]})); }"); pg.wait_for_timeout(600)

    # ------------------------------------------------------------------------
    print('\n[151 — 예약 대화방 무료/번역 통화 · 차감 안내 · 티켓 구매 시트 · 통화 받기 조건]')
    # ------------------------------------------------------------------------
    pg.evaluate("() => { try{ jb381.room.open('br_user1'); }catch(e){ window.__e=String(e); } }"); pg.wait_for_timeout(1700)
    rc0 = J(pg, """(function(){ var bar=document.getElementById('v424RoomCalls'); var f=document.getElementById('v424CallFree'); var t=document.getElementById('v424CallTrans'); var head=document.querySelector('#v381RoomModal .v393RoomHead'); var sum=document.querySelector('#v381RoomModal .v381RoomSummary');
      function R(e){ if(!e) return null; var r=e.getBoundingClientRect(); return {l:Math.round(r.left),t:Math.round(r.top),r:Math.round(r.right),b:Math.round(r.bottom),w:Math.round(r.width),h:Math.round(r.height)}; }
      var br=R(bar), hr=R(head), sr=R(sum); var ovH = br&&hr ? !(br.t>=hr.b-1) : true; var ovS = br&&sr ? !(br.b<=sr.t+1) : true;
      return { bar:!!bar, txt: bar? bar.innerText.replace(/\\n/g,' | '):'', free: f?f.textContent:'', trans: t?t.textContent:'', dis:[f?f.disabled:null, t?t.disabled:null], allowed: bar? bar.getAttribute('data-v424-allowed'):null,
        br:br, ovHead:ovH, ovSum:ovS, inView: !!(br && br.l>=0 && br.r<=390), sw:document.documentElement.scrollWidth }; })()""")
    check('151-1 (approved 유저) 예약 대화방 헤더 바로 아래 [📞 무료 통화] [🌐 번역 통화] 2버튼 · 활성 · 헤더/요약과 겹침 0 · 화면 안',
          rc0['bar'] and rc0['free'] == '📞 무료 통화' and rc0['trans'] == '🌐 번역 통화' and rc0['dis'] == [False, False] and rc0['allowed'] == '1'
          and rc0['ovHead'] is False and rc0['ovSum'] is False and rc0['inView'] and rc0['sw'] <= 392, rc0)
    shot(pg, 'v424_03_booking_calls_390.png')
    # 무료 통화
    pg.evaluate("() => { window.__v424CallLog=[]; document.getElementById('v424CallFree').click(); }"); pg.wait_for_timeout(350)
    cf1 = J(pg, "(function(){ var ov=document.getElementById('v424CallSheet'); var c=ov.querySelector('.v424Card'); return { open:!!ov && !ov.hidden, kind:c.getAttribute('data-v424-callkind'), state:c.getAttribute('data-v424-callstate'), title:(document.getElementById('v424CallSheetTitle')||{}).textContent||'', sub:(document.getElementById('v424CallSheetSub')||{}).textContent||'' }; })()")
    pg.wait_for_timeout(1400)
    cf2 = J(pg, "(function(){ var ov=document.getElementById('v424CallSheet'); var c=ov.querySelector('.v424Card'); return { open:!!ov && !ov.hidden, state:c.getAttribute('data-v424-callstate'), title:(document.getElementById('v424CallSheetTitle')||{}).textContent||'', sub:(document.getElementById('v424CallSheetSub')||{}).textContent||'', log: (window.__v424CallLog||[]).map(function(x){return x.kind+':'+x.stage;}) }; })()")
    shot(pg, 'v424_05_call_wait_390.png')
    pg.evaluate("() => { var b=document.querySelector('#v424CallSheet [data-v424-close]'); if(b) b.click(); }"); pg.wait_for_timeout(350)
    cf3 = J(pg, "(function(){ var ov=document.getElementById('v424CallSheet'); return { hidden: !!ov && ov.hidden, toast:(document.getElementById('v397Toast')||{}).textContent||'' }; })()")
    check('151-2 무료 통화 — 연결 중(대화상대 이름) → 1.2초 뒤 상대 미연결 안전 안내(통화 연결 대기 · 대화방에 메시지) · 닫으면 통화 종료 토스트',
          cf1['open'] and cf1['kind'] == 'free' and cf1['state'] == 'connecting' and '방콕 리조트 스파' in cf1['title']
          and cf2['open'] and cf2['state'] == 'waiting' and cf2['title'] == '통화 연결 대기' and '상대가 아직 앱에 연결되어 있지 않아요' in cf2['sub']
          and 'free:start' in cf2['log'] and 'free:waiting' in cf2['log'] and cf3['hidden'] and cf3['toast'] == '통화를 종료했어요', (cf1, cf2, cf3))
    # 번역 통화 — 남은 42분
    pg.evaluate("() => { jb424Core.ticket.setRemainMs(42*60000 + 15000, false); }"); pg.wait_for_timeout(350)
    pg.evaluate("() => { document.getElementById('v424CallTrans').click(); }"); pg.wait_for_timeout(400)
    tc1 = J(pg, "(function(){ var ov=document.getElementById('v424CallConfirm'); return { open:!!ov && !ov.hidden, title:(document.getElementById('v424CallConfirmTitle')||{}).textContent||'', desc:(document.getElementById('v424CallConfirmDesc')||{}).textContent||'', txt: ov? ov.innerText.replace(/\\n/g,' | ') : '' }; })()")
    shot(pg, 'v424_04_call_confirm_390.png')
    pg.evaluate("() => { document.getElementById('v424CallConfirmStart').click(); }"); pg.wait_for_timeout(400)
    tc2 = J(pg, "(function(){ var ov=document.getElementById('v424CallSheet'); var c=ov.querySelector('.v424Card'); return { confirmHidden: document.getElementById('v424CallConfirm').hidden, open:!!ov && !ov.hidden, kind:c.getAttribute('data-v424-callkind'), state:c.getAttribute('data-v424-callstate'), remain: jb424Core.ticket.remainMs(), main:document.getElementById('v424TrTicketMain').textContent, trans:(window.__v424TransLog||[]).slice(-1)[0]||null, toast:(document.getElementById('v397Toast')||{}).textContent||'' }; })()")
    pg.wait_for_timeout(1300)
    pg.evaluate("() => { var b=document.querySelector('#v424CallSheet [data-v424-close]'); if(b) b.click(); }"); pg.wait_for_timeout(300)
    check('151-3 번역 통화(42분) — 차감 안내 시트(남은 42분 · 통화한 만큼 차감) → [통화 시작] → 1분 차감(41분 · 배지 남은 41분) · 연결 중 시트',
          tc1['open'] and tc1['title'] == '번역 통화 시작' and '남은 통역 티켓 42분' in tc1['desc'] and '차감' in tc1['desc']
          and tc2['confirmHidden'] and tc2['open'] and tc2['kind'] == 'trans' and tc2['state'] == 'connecting'
          and tc2['remain'] == 42 * 60000 + 15000 - 60000 and tc2['main'] == '남은 41분' and tc2['trans'] and tc2['trans']['remainAfter'] == 42 * 60000 + 15000 - 60000
          and '통역 티켓 1분을 사용했어요' in tc2['toast'], (tc1, tc2))
    # 티켓 0 → 구매 시트로 바로
    pg.evaluate("() => { jb424Core.ticket.setRemainMs(0, false); }"); pg.wait_for_timeout(350)
    pg.evaluate("() => { window.__v424TicketSheetOpen = null; document.getElementById('v424CallTrans').click(); }"); pg.wait_for_timeout(450)
    tc3 = J(pg, "(function(){ var ts=document.getElementById('v424TicketSheet'); var cf=document.getElementById('v424CallConfirm'); return { sheet: !!ts && !ts.hidden, note:(document.getElementById('v424TicketSheetNote')||{}).textContent||'', confirm: !!cf && !cf.hidden }; })()")
    check('151-4 통역 티켓 0분 — 차감 안내 없이 티켓 구매 안내 시트로 바로 이동(통역 티켓이 필요해요 · 구매 시트 열림)',
          tc3['sheet'] and tc3['confirm'] is False and '통역 티켓이 필요해요' in tc3['note'], tc3)
    shot(pg, 'v424_04b_call_need_ticket_390.png')
    pg.evaluate("() => { document.getElementById('v424TicketSheet').hidden=true; jb424Core.ticket.clearSim(); }"); pg.wait_for_timeout(400)
    # 통화 허용 조건 (순수 함수 · 예약 확정/통화 받기 ON/OFF)
    g1 = J(pg, "(function(){ var before=jb424Core.calls.acceptOn(); jb424Core.calls.setAccept(false); var r={ off:jb424Core.calls.acceptOn(), reqUser:jb424Core.calls.allowed('requested','user'), apprUser:jb424Core.calls.allowed('approved','user'), reqOwner:jb424Core.calls.allowed('requested','owner') }; jb424Core.calls.setAccept(true); r.on=jb424Core.calls.acceptOn(); r.reqUserOn=jb424Core.calls.allowed('requested','user'); r.before=before; return r; })()")
    check('151-5 통화 받기 ON/OFF 조건 — OFF: 문의(미확정) 손님 false · 예약 확정 손님 true · 사장님 true / ON: 문의 손님도 true',
          g1['before'] is True and g1['off'] is False and g1['reqUser'] is False and g1['apprUser'] is True and g1['reqOwner'] is True and g1['on'] is True and g1['reqUserOn'] is True, g1)
    pg.evaluate("() => { jb424Core.calls.setAccept(false); }"); pg.wait_for_timeout(350)
    rc_dis = J(pg, "(function(){ return { dis:[document.getElementById('v424CallFree').disabled, document.getElementById('v424CallTrans').disabled], allowed: document.getElementById('v424RoomCalls').getAttribute('data-v424-allowed') }; })()")
    # approved 유저 대화방은 OFF 여도 활성 유지 (예약 확정 손님)
    check('151-5b 예약 확정 손님(br_user1 · approved)은 통화 받기 OFF 여도 대화방 통화 버튼 활성 유지', rc_dis['dis'] == [False, False] and rc_dis['allowed'] == '1', rc_dis)
    pg.evaluate("() => { jb424Core.calls.setAccept(true); document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]').click(); }"); pg.wait_for_timeout(500)
    # 151 7개 국어 (대화방 통화 버튼)
    pg.evaluate("() => { jb381.room.open('br_user1'); }"); pg.wait_for_timeout(1500)
    exp_free = {'ko': '📞 무료 통화', 'en': '📞 Free call', 'ja': '📞 無料通話', 'zh': '📞 免费通话', 'th': '📞 โทรฟรี', 'vi': '📞 Gọi miễn phí', 'es': '📞 Llamada gratis'}
    exp_trans = {'ko': '🌐 번역 통화', 'en': '🌐 Translated call', 'ja': '🌐 翻訳通話', 'zh': '🌐 翻译通话', 'th': '🌐 โทรแปลภาษา', 'vi': '🌐 Gọi dịch', 'es': '🌐 Llamada traducida'}
    lang151 = {}
    for lg in ['en', 'ja', 'zh', 'th', 'vi', 'es', 'ko']:
        set_lang(pg, lg, 750)
        pg.evaluate("() => { try{ jb381.room.open('br_user1'); }catch(e){} }"); pg.wait_for_timeout(900)
        lang151[lg] = J(pg, "(function(){ var f=document.getElementById('v424CallFree'), t=document.getElementById('v424CallTrans'); return { f: f? f.textContent:'', t: t? t.textContent:'' }; })()")
    check('151-6 대화방 통화 버튼 7개 국어 전환 — 무료/번역 통화 라벨 모두 해당 언어',
          all(lang151[lg]['f'] == exp_free[lg] and lang151[lg]['t'] == exp_trans[lg] for lg in exp_free), lang151)
    pg.evaluate("() => { try{ jb381.room.close(); }catch(e){} var c=document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]'); if(c) c.click(); }"); pg.wait_for_timeout(500)

    # 가게 상세 문의하기 옆(위) 통화 문의 버튼 — 통화 받기 ON / 예약 확정 조건
    pg.evaluate("() => { window.jbOpenMessenger({tab:'friends'}); }"); pg.wait_for_timeout(900)
    close_popups(pg)
    pg.evaluate("() => { var t=document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]'); if(t) t.click(); }"); pg.wait_for_timeout(1800)
    pg.evaluate("() => { var card=document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_bkk\"]'); if(card) card.click(); }"); pg.wait_for_timeout(1700)
    sc1 = J(pg, """(function(){ var sc=document.getElementById('v424ShopCall'); var chat=document.getElementById('v386CtaChat'); var bk=document.getElementById('v386CtaBook'); var bar=document.getElementById('v386CtaBar');
      function R(e){ if(!e) return null; var r=e.getBoundingClientRect(); return {l:Math.round(r.left),t:Math.round(r.top),r:Math.round(r.right),b:Math.round(r.bottom),w:Math.round(r.width),h:Math.round(r.height)}; }
      var a=R(sc), c=R(chat), b=R(bk), barR=R(bar); function ov(p,q){ return !(p.r<=q.l || q.r<=p.l || p.b<=q.t || q.b<=p.t); }
      return { exists:!!sc, txt: sc?sc.textContent:'', dis: sc?sc.disabled:null, allowed: sc?sc.getAttribute('data-v424-allowed'):null, a:a, ovChat: (a&&c)?ov(a,c):true, ovBook: (a&&b)?ov(a,b):true, inView: !!(a && a.l>=0 && a.r<=390), bar:barR, sw:document.documentElement.scrollWidth }; })()""")
    shot(pg, 'v424_12_shop_call_390.png', '#v386CtaBar')
    pg.evaluate("() => { jb424Core.calls.setAccept(false); }"); pg.wait_for_timeout(700)
    sc2 = J(pg, "(function(){ var sc=document.getElementById('v424ShopCall'); return { shop: sc.getAttribute('data-v424-shop'), dis: sc.disabled, allowed: sc.getAttribute('data-v424-allowed') }; })()")
    # 예약 확정 손님(shp_bkk · bk_user1 approved)은 OFF 여도 활성 → 확정 예약 없는 다른 가게(shp_other)는 OFF 면 비활성
    pg.evaluate("() => { var b=document.getElementById('v386BackBtn'); if(b) b.click(); }"); pg.wait_for_timeout(1000)
    pg.evaluate("() => { var card=document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_other\"]'); if(card) card.click(); }"); pg.wait_for_timeout(1600)
    off_o = J(pg, "(function(){ var sc=document.getElementById('v424ShopCall'); return { shop: sc? sc.getAttribute('data-v424-shop'):'', dis: sc? sc.disabled:null, allowed: sc? sc.getAttribute('data-v424-allowed'):null, aria: sc? sc.getAttribute('aria-disabled'):null }; })()")
    pg.evaluate("() => { window.jb424HasApprovedBooking = function(sid){ return true; }; }"); pg.wait_for_timeout(700)
    on_o = J(pg, "(function(){ var sc=document.getElementById('v424ShopCall'); return { dis: sc.disabled, allowed: sc.getAttribute('data-v424-allowed') }; })()")
    pg.evaluate("() => { try{ delete window.jb424HasApprovedBooking; }catch(e){ window.jb424HasApprovedBooking=undefined; } jb424Core.calls.setAccept(true); }"); pg.wait_for_timeout(400)
    shot(pg, 'v424_12b_shop_call_other_390.png')
    check('151-7 가게 상세 [📞 통화 문의] — CTA 바 위 겹침 0 · 화면 안 · 가로 넘침 0 · 예약 확정 손님(shp_bkk)은 OFF 여도 활성 · 확정 없는 가게(shp_other)는 OFF 때 비활성 · 예약 확정 조건이면 활성',
          sc1['exists'] and sc1['txt'] == '📞 통화 문의' and sc1['dis'] is False and sc1['allowed'] == '1' and sc1['ovChat'] is False and sc1['ovBook'] is False and sc1['inView'] and sc1['sw'] <= 392
          and sc2['dis'] is False and sc2['allowed'] == '1'
          and off_o['dis'] is True and off_o['allowed'] == '0' and off_o['aria'] == 'true' and on_o['dis'] is False and on_o['allowed'] == '1', (sc1, sc2, off_o, on_o))
    # 통화 문의 탭 → 번역 통화 확인 시트(티켓 있으면)
    pg.evaluate("() => { jb424Core.ticket.setRemainMs(20*60000, false); document.getElementById('v424ShopCall').click(); }"); pg.wait_for_timeout(450)
    sc4 = J(pg, "(function(){ var cf=document.getElementById('v424CallConfirm'); return { open: !!cf && !cf.hidden, desc:(document.getElementById('v424CallConfirmDesc')||{}).textContent||'' }; })()")
    pg.evaluate("() => { document.getElementById('v424CallConfirm').hidden=true; jb424Core.ticket.clearSim(); }"); pg.wait_for_timeout(300)
    check('151-8 [통화 문의] 탭 → 번역 통화 차감 안내 시트(남은 20분)', sc4['open'] and '남은 통역 티켓 20분' in sc4['desc'], sc4)

    # ------------------------------------------------------------------------
    print('\n[50 — 추천인 코드 1회 등록 · BeeChat ID/@ID · QR 원터치 · 스마트 QR(?shop=&ref=)]')
    # ------------------------------------------------------------------------
    # 메인으로 복귀
    pg.evaluate("() => { try{ var b=document.getElementById('v381BookBack'); if(b) b.click(); }catch(e){} }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { try{ JB_CH3_MESSENGER.backToList && JB_CH3_MESSENGER.backToList(); var c=document.querySelector('#ch3App .ch3-header [data-act=\"close\"]'); if(c && getComputedStyle(c).display!=='none') c.click(); }catch(e){} }"); pg.wait_for_timeout(700)
    pg.evaluate("() => { try{ var app=document.getElementById('ch3App'); if(app && !app.hidden) { var st=JB_CH3_MESSENGER.getState(); if(st&&st.view==='room'){ document.querySelector('#ch3App [data-act=\"roomBack\"]') && document.querySelector('#ch3App [data-act=\"roomBack\"]').click(); } } }catch(e){} }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { var c=document.querySelector('#ch3App .ch3-header [data-act=\"close\"]'); if(c && getComputedStyle(c).display!=='none') c.click(); }"); pg.wait_for_timeout(700)
    pg.evaluate("() => { var sb=document.getElementById('setBtn'); if(sb) sb.click(); }"); pg.wait_for_timeout(800)
    rf0 = J(pg, """(function(){ var c=document.getElementById('v424RefCard'); var inp=document.getElementById('v424RefInput'); var v349=document.getElementById('v349SetVer');
      function R(e){ if(!e) return null; var r=e.getBoundingClientRect(); return {l:Math.round(r.left),t:Math.round(r.top),r:Math.round(r.right),b:Math.round(r.bottom),w:Math.round(r.width),h:Math.round(r.height)}; }
      var cr=R(c), vr=R(v349); return { exists:!!c, vis: !!(cr && cr.w>0 && cr.h>0), title:(document.getElementById('v424RefTitle')||{}).textContent||'', badge:(document.getElementById('v424RefBadge')||{}).textContent||'',
        desc:(document.getElementById('v424RefDesc')||{}).textContent||'', ph: inp? inp.getAttribute('placeholder'):'', apply:(document.getElementById('v424RefApply')||{}).textContent||'', qr:(document.getElementById('v424RefQrBtn')||{}).textContent||'',
        topBelowVersion: !!(cr && vr && cr.t >= vr.b - 1), cr:cr, crWidth: cr? cr.w : 0, cardW: (function(){ var pc=document.querySelector('#setModal .procard'); return pc? Math.round(pc.getBoundingClientRect().width):0; })() }; })()""")
    check('50-1 설정 상단 — 추천인 코드 등록 카드(제목 · 1회 등록 배지 · 설명 · 입력칸 · 등록/QR 버튼) 버전 글씨 바로 아래 보임',
          rf0['exists'] and rf0['vis'] and rf0['title'] == '추천인 코드 등록' and rf0['badge'] == '1회 등록' and 'BeeChat ID' in rf0['desc']
          and '추천인 코드' in rf0['ph'] and rf0['apply'] == '등록' and rf0['qr'] == 'QR' and rf0['topBelowVersion'], rf0)
    pg.evaluate("() => { var inp=document.getElementById('v424RefInput'); inp.value='@bkk_spa'; document.getElementById('v424RefApply').click(); }"); pg.wait_for_timeout(500)
    rf1 = J(pg, "(function(){ var rec=jb424Core.referral.get(); var inp=document.getElementById('v424RefInput'); return { rec:rec, inp: inp.value, dis: inp.disabled, apDis: document.getElementById('v424RefApply').disabled, status:(document.getElementById('v424RefStatus')||{}).textContent||'', log:(window.__v424RefLog||[]).length }; })()")
    shot(pg, 'v424_06_settings_referral_390.png', '#v424RefCard')
    pg.evaluate("() => { window.__dup = jb424Core.referral.register('other_code', { source: 'settings' }); }"); pg.wait_for_timeout(400)
    rf2 = J(pg, "(function(){ var rec=jb424Core.referral.get(); var dup=window.__dup||{}; return { code: rec? rec.code:'', log:(window.__v424RefLog||[]).length, dupOk: dup.ok, dupWhy: dup.why, toast:(document.getElementById('v397Toast')||{}).textContent||'' }; })()")
    check('50-2 1회 등록 — @bkk_spa 등록 → 저장(jb424_referral_v1 · source settings) · 입력칸 잠금 · 상태 「등록된 추천인: @bkk_spa」 + 변경 불가 안내 · 재등록 시도해도 코드 유지(중복 변경 제한)',
          rf1['rec'] and rf1['rec']['code'] == 'bkk_spa' and rf1['rec']['source'] == 'settings' and rf1['inp'] == '@bkk_spa' and rf1['dis'] is True and rf1['apDis'] is True
          and '등록된 추천인: @bkk_spa' in rf1['status'] and '1회만' in rf1['status'] and rf1['log'] == 1
          and rf2['code'] == 'bkk_spa' and rf2['log'] == 1 and rf2['dupOk'] is False and rf2['dupWhy'] == 'already' and '이미 추천인이 등록되어 있어요' in rf2['toast'], (rf1, rf2))
    # 초기화 후 URL 파라미터
    pg.evaluate("() => { try{ localStorage.removeItem('jb424_referral_v1'); localStorage.removeItem('jb424_pending_ref_v1'); localStorage.removeItem('jb424_pending_shop_v1'); }catch(e){} var c=document.getElementById('v424RefCard'); if(c){ c.classList.remove('locked'); var i=document.getElementById('v424RefInput'); i.disabled=false; i.value=''; i.removeAttribute('data-v424-auto'); } }"); pg.wait_for_timeout(300)
    u1 = J(pg, "(function(){ var r=jb424Core.referral.applyUrl('?shop=shp_bkk&ref=@BKK_Spa'); var b=document.getElementById('v424RefBanner'); return { r:r, pending: localStorage.getItem('jb424_pending_ref_v1'), shop: localStorage.getItem('jb424_pending_shop_v1'), bannerOn: !!(b && b.classList.contains('on')), bannerTxt: b? b.textContent:'', bannerVis: !!(b && b.getBoundingClientRect().height>0), status:(document.getElementById('v424RefStatus')||{}).textContent||'', inp:(document.getElementById('v424RefInput')||{}).value||'' }; })()")
    shot(pg, 'v424_07_ref_banner_390.png')
    check('50-3 스마트 QR ?shop=shp_bkk&ref=@BKK_Spa — shop/ref 파싱 · 대기 저장(localStorage) · 입력칸 자동 채움(bkk_spa) · 대기 안내 · 상단 배너 표시',
          u1['r']['shop'] == 'shp_bkk' and u1['r']['ref'] == 'bkk_spa' and u1['pending'] == 'bkk_spa' and u1['shop'] == 'shp_bkk'
          and u1['bannerOn'] and u1['bannerVis'] and '@bkk_spa' in u1['bannerTxt'] and '추천인 @bkk_spa 님이 입력되어 있어요' in u1['status']
          and u1['inp'] == 'bkk_spa', u1)
    pg.evaluate("() => { window.jb424ResolveShop = function(code){ return { shopId:'shp_bkk', name:'방콕 리조트 스파' }; }; var b=document.getElementById('v424RefBanner'); if(b) b.click(); }"); pg.wait_for_timeout(500)
    u2 = J(pg, "(function(){ var sm=document.getElementById('setModal'); var setOpen = !!(sm && !sm.hidden); document.getElementById('v424RefApply').click(); return { setOpen: setOpen }; })()"); pg.wait_for_timeout(450)
    u3 = J(pg, "(function(){ var rec=jb424Core.referral.get(); var b=document.getElementById('v424RefBanner'); return { rec:rec, bannerOn: !!(b && b.classList.contains('on')), status:(document.getElementById('v424RefStatus')||{}).textContent||'', pending: localStorage.getItem('jb424_pending_ref_v1'), shop: localStorage.getItem('jb424_pending_shop_v1') }; })()")
    pg.evaluate("() => { document.getElementById('setModal').hidden=true; }")
    check('50-4 초대 배너 탭 → 설정 열림 · [등록] → 추천 가게 연결(방콕 리조트 스파) · 배너 숨김 · 대기 코드 삭제',
          u2['setOpen'] and u3['rec'] and u3['rec']['code'] == 'bkk_spa' and u3['rec']['shopId'] == 'shp_bkk' and u3['rec']['shopName'] == '방콕 리조트 스파'
          and u3['bannerOn'] is False and '추천 가게: 방콕 리조트 스파' in u3['status'] and u3['pending'] is None, (u2, u3))
    pg.evaluate("() => { try{ delete window.jb424ResolveShop; }catch(e){ window.jb424ResolveShop=undefined; } localStorage.removeItem('jb424_referral_v1'); localStorage.removeItem('jb424_pending_ref_v1'); localStorage.removeItem('jb424_pending_shop_v1'); }"); pg.wait_for_timeout(300)
    pg.evaluate("() => { var sb=document.getElementById('setBtn'); if(sb) sb.click(); }"); pg.wait_for_timeout(600)
    pg.evaluate("() => { document.getElementById('v424RefQrBtn').click(); }"); pg.wait_for_timeout(400)
    q0 = J(pg, "(function(){ var ov=document.getElementById('v424QrSheet'); return { open: !!ov && !ov.hidden, title:(document.getElementById('v424QrTitle')||{}).textContent||'', hasFile: !!document.getElementById('v424QrFile') }; })()")
    pg.evaluate("() => { document.getElementById('v424QrText').value='https://june-bee.pages.dev/?shop=shp_bkk&ref=@qr_spa'; document.getElementById('v424QrCheck').click(); }"); pg.wait_for_timeout(500)
    q1 = J(pg, "(function(){ var rec=jb424Core.referral.get(); return { rec:rec, sheetHidden: document.getElementById('v424QrSheet').hidden, shop: localStorage.getItem('jb424_pending_shop_v1'), smart: jb424Core.referral.smartQrUrl('shp_bkk','qr_spa') }; })()")
    pg.evaluate("() => { localStorage.removeItem('jb424_referral_v1'); localStorage.removeItem('jb424_pending_ref_v1'); localStorage.removeItem('jb424_pending_shop_v1'); var r=jb424Core.referral.applyQr('@one_tap'); window.__oneTap=r; }"); pg.wait_for_timeout(300)
    q2 = J(pg, "(function(){ var rec=jb424Core.referral.get(); return { ok: !!(window.__oneTap && window.__oneTap.ok), code: rec? rec.code:'', source: rec? rec.source:'' }; })()")
    pg.evaluate("() => { localStorage.removeItem('jb424_referral_v1'); localStorage.removeItem('jb424_pending_ref_v1'); localStorage.removeItem('jb424_pending_shop_v1'); var sb=document.getElementById('setBtn'); var m=document.getElementById('setModal'); if(m && !m.hidden) document.getElementById('setCloseBtn').click(); }"); pg.wait_for_timeout(500)
    check('50-5 QR 원터치 — [QR] 시트 열림 · 스마트 QR 링크(?shop&ref) 확인 → qr_spa 즉시 등록(source qr · shop 대기 저장) · smartQrUrl 정확 · 코드 문자열 @one_tap 도 즉시 등록',
          q0['open'] and q0['title'] == 'QR 찍기 · 추천인 등록' and q0['hasFile']
          and q1['rec'] and q1['rec']['code'] == 'qr_spa' and q1['rec']['source'] == 'qr' and q1['sheetHidden'] and q1['shop'] == 'shp_bkk'
          and q1['smart'] == 'https://june-bee.pages.dev/?shop=shp_bkk&ref=qr_spa'
          and q2['ok'] and q2['code'] == 'one_tap' and q2['source'] == 'qr', (q0, q1, q2))
    # 50 7개 국어
    pg.evaluate("() => { var sb=document.getElementById('setBtn'); if(sb) sb.click(); }"); pg.wait_for_timeout(700)
    exp_ref = {'ko': '추천인 코드 등록', 'en': 'Register referral code', 'ja': '紹介コード登録', 'zh': '登记推荐人代码', 'th': 'ลงทะเบียนรหัสผู้แนะนำ', 'vi': 'Đăng ký mã giới thiệu', 'es': 'Registrar código de referido'}
    lang50 = {}
    for lg in ['en', 'ja', 'zh', 'th', 'vi', 'es', 'ko']:
        set_lang(pg, lg, 750)
        lang50[lg] = J(pg, "(function(){ return { title:(document.getElementById('v424RefTitle')||{}).textContent||'', apply:(document.getElementById('v424RefApply')||{}).textContent||'' }; })()")
    check('50-6 추천인 카드 7개 국어 전환 — 제목·등록 버튼 모두 해당 언어로 표시',
          all(lang50[lg]['title'] == exp_ref[lg] and lang50[lg]['apply'] == {'ko': '등록', 'en': 'Register', 'ja': '登録', 'zh': '登记', 'th': 'ลงทะเบียน', 'vi': 'Đăng ký', 'es': 'Registrar'}[lg] for lg in exp_ref), lang50)
    pg.evaluate("() => { var m=document.getElementById('setModal'); if(m) m.hidden=true; }"); pg.wait_for_timeout(300)

    # ------------------------------------------------------------------------
    print('\n[4 — 가격표 · 정책 UI 동기화 (지점 · 오너 티켓 · 오너 AI 비서 · 유저 5개국 · 프리미엄 해외 5개국)]')
    # ------------------------------------------------------------------------
    pg.evaluate("() => { document.getElementById('setBtn').click(); }"); pg.wait_for_timeout(700)
    pg.evaluate("() => { document.getElementById('v424PriceRowBtn').click(); }"); pg.wait_for_timeout(500)
    p0 = J(pg, """(function(){ var ov=document.getElementById('v424PriceSheet'); if(!ov || ov.hidden) return { open:false };
      function sec(n){ var e=ov.querySelector('[data-v424-sec="'+n+'"]'); return e? e.innerText.replace(/\\n/g,' | ') : ''; }
      var prem=Array.from(ov.querySelectorAll('#v424PremTable .v424PremCell')).map(function(c){ return c.innerText.replace(/\\n/g,' '); });
      var card=ov.querySelector('.v424Card');
      return { open:true, title:(document.getElementById('v424PriceTitle')||{}).textContent||'', prem:sec('prem'), shop:sec('shop'), owner:sec('owner'),
        user: sec('user'), userLine:(ov.querySelector('[data-v424-userline]')||{}).textContent||'', premCells:prem, sw: card.scrollWidth, cw: card.clientWidth, docSw: document.documentElement.scrollWidth }; })()""")
    shot(pg, 'v424_08_price_sheet_390.png')
    check('4-1 가격표 · 정책 시트 — 프리미엄 해외 5개국(KRW 28,000원 · USD $19 · EUR €18 · JPY ¥2,950 · CNY ¥140) · PRO 해외 보류',
          p0.get('open') and p0['title'] == '가격표 · 정책' and p0['premCells'] == ['KRW 28,000원', 'USD $19', 'EUR €18', 'JPY ¥2,950', 'CNY ¥140'] and '보류' in p0['prem'], p0)
    check('4-2 지점 요금 — 오픈 6개월 1호점·2호점 무료 → 6개월 후 1호점만 무료, 2호점부터 지점 티켓(1주 300 THB / 200,000 VND · 1개월 4장 1,200 THB)',
          all(x in p0['shop'] for x in ['6개월', '1호점', '2호점', '300 THB / 200,000 VND', '1,200 THB']) and '오픈 6개월(제휴 기간): 1호점 · 2호점 무료' in p0['shop'], p0['shop'])
    check('4-3 오너 티켓 — 자동 정기결제 없음 · 3개월 프로모 15 THB / 10,000 VND = 번역 1시간 또는 가게 통역 통화 1시간 · 오너 AI 비서 월 150 THB / 100,000 VND',
          all(x in p0['owner'] for x in ['자동 정기결제 없음', '3개월 프로모 · 15 THB / 10,000 VND', '번역 1시간 또는 가게 통역 통화 1시간', '사장님 AI 비서 · 월 150 THB / 100,000 VND']), p0['owner'])
    check('4-4 유저 30/60분 티켓 — KRW 한 줄만(500원 정가 950원 · 1,000원 정가 1,900원) · 다른 통화 0 · 시트 가로 넘침 0',
          p0['userLine'] == '30분 500원 (정가 950원) · 60분 1,000원 (정가 1,900원)' and '$' not in p0['userLine'] and '€' not in p0['userLine'] and '¥' not in p0['userLine']
          and p0['sw'] <= p0['cw'] + 1 and p0['docSw'] <= 392, p0)
    # 4-5 5개국 통화 전환
    pcur = {}
    for cur, (exp, bads) in cur_exp.items():
        pg.evaluate("(c) => { localStorage.setItem('jb424_currency_v1', c); }", cur); pg.wait_for_timeout(700)
        pcur[cur] = J(pg, "(function(){ var ov=document.getElementById('v424PriceSheet'); var u=ov.querySelector('[data-v424-userline]'); var cc=ov.querySelector('[data-v424-curcode]'); return { line:u?u.textContent:'', cur: cc? cc.textContent:'' }; })()")
    pg.evaluate("() => { localStorage.removeItem('jb424_currency_v1'); }"); pg.wait_for_timeout(650)
    check('4-5 유저 티켓 통화 전환(5개국) — 시트의 유저 줄이 USD/JPY/EUR/CNY/KRW 각 1줄로 정확히 바뀜',
          all(pcur[c]['cur'] == c and pcur[c]['line'] == cur_exp[c][0] for c in cur_exp), pcur)
    # 4-6 통화 받기 토글 (가격표 시트 안)
    pg.evaluate("() => { document.getElementById('v424CallAcceptSw').click(); }"); pg.wait_for_timeout(350)
    tg1 = J(pg, "(function(){ var sw=document.getElementById('v424CallAcceptSw'); return { on: sw.getAttribute('data-v424-on'), txt: sw.textContent, ls: localStorage.getItem('jb424_call_accept'), pressed: sw.getAttribute('aria-pressed') }; })()")
    pg.evaluate("() => { document.getElementById('v424CallAcceptSw').click(); }"); pg.wait_for_timeout(350)
    tg2 = J(pg, "(function(){ var sw=document.getElementById('v424CallAcceptSw'); return { on: sw.getAttribute('data-v424-on'), txt: sw.textContent, ls: localStorage.getItem('jb424_call_accept') }; })()")
    check('4-6 통화 받기 ON/OFF 토글 — OFF 저장(jb424_call_accept=0 · aria-pressed) → 다시 ON(1)',
          tg1['on'] == '0' and tg1['txt'] == '통화 받기 OFF' and tg1['ls'] == '0' and tg1['pressed'] == 'false'
          and tg2['on'] == '1' and tg2['txt'] == '통화 받기 ON' and tg2['ls'] == '1', (tg1, tg2))
    pg.evaluate("() => { document.getElementById('v424PriceSheet').hidden=true; var m=document.getElementById('setModal'); if(m) m.hidden=true; }"); pg.wait_for_timeout(400)
    # 4-7 proModal 동기화
    pg.evaluate("() => { var p=document.getElementById('proModal'); if(p) p.hidden=false; }"); pg.wait_for_timeout(1100)
    pm1 = J(pg, "(function(){ var pm=document.getElementById('proModal'); var cn=document.getElementById('proChargeNote'); var pb=document.getElementById('v424ProBox'); var btn=document.getElementById('v424PriceBtn'); return { open: pm && !pm.hidden, cn: cn? cn.textContent:'', box: !!pb, boxTxt: pb? pb.innerText.replace(/\\n/g,' | ') : '', btn:!!btn, btnTxt: btn? btn.textContent:'' }; })()")
    shot(pg, 'v424_09_pro_pricing_390.png', '#proChargeNote')
    check('4-7 기존 PRO 요금제 창 동기화 — 충전 티켓 줄이 유저 통화 1줄(KRW)로 바뀜 · 가격표 박스(프리미엄 해외 5개국·지점·오너·유저) 표시 · [가격표 · 정책 보기] 버튼',
          pm1['open'] and pm1['cn'] == '☎️ 충전 티켓 30분 500원 (정가 950원) · 60분 1,000원 (정가 1,900원)'
          and pm1['box'] and all(x in pm1['boxTxt'] for x in ['28,000원', '$19', '€18', '¥2,950', '¥140', '300 THB / 200,000 VND', '15 THB / 10,000 VND', '150 THB / 100,000 VND', '30분 500원'])
          and pm1['btn'] and pm1['btnTxt'] == '💳 가격표 · 정책 보기', pm1)
    pg.evaluate("() => { document.getElementById('v424PriceBtn').click(); }"); pg.wait_for_timeout(400)
    pm2 = J(pg, "(function(){ var ov=document.getElementById('v424PriceSheet'); return { open: !!ov && !ov.hidden }; })()")
    pg.evaluate("() => { document.getElementById('v424PriceSheet').hidden=true; document.getElementById('proModal').hidden=true; }"); pg.wait_for_timeout(300)
    check('4-8 PRO 요금제 창의 [가격표 · 정책 보기] → 통합 가격표 시트 열림', pm2['open'], pm2)
    # 4-9 BeeChat 티켓 구매 버튼 → 통합 티켓 시트로 연결
    pg.evaluate("() => { document.getElementById('v424TicketSheet').hidden=true; var tmp=document.createElement('button'); tmp.id='v366TkBuy'; tmp.style.display='none'; document.body.appendChild(tmp); tmp.click(); }"); pg.wait_for_timeout(400)
    bt1 = J(pg, "(function(){ var ov=document.getElementById('v424TicketSheet'); var t=document.getElementById('v366TkBuy'); if(t&&t.parentNode) t.parentNode.removeChild(t); return { open: !!ov && !ov.hidden, txt: ov? ov.innerText.slice(0,120):'' }; })()")
    pg.evaluate("() => { document.getElementById('v424TicketSheet').hidden=true; }")
    check('4-9 BeeChat 티켓 구매 버튼(#v366TkBuy · #v366CallTicketBuy) → 토스트 대신 통합 티켓 충전 시트 열림', bt1['open'] and '번역 · 통역 티켓 충전' in bt1['txt'], bt1)
    # 4-10 7개 국어 가격표
    exp_sec = {
        'ko': ('가게(지점) 요금', '사장님(오너) 티켓 · 자동 정기결제 없음', '프리미엄 연 구독료 (AI 자동 예약 전용)', 'Pricing'),
        'en': ('Shop (branch) pricing', 'Owner tickets · no automatic recurring billing', 'Premium yearly subscription (AI auto-booking only)', '30 min $0.50 (reg. $1) · 60 min $1 (reg. $2)'),
        'ja': ('店舗（支店）料金', 'オーナーチケット・自動定期決済なし', 'プレミアム年額（AI自動予約専用）', '30分 $0.50（定価 $1） · 60分 $1（定価 $2）'),
        'zh': ('店铺（分店）价格', '店主（业主）券 · 无自动定期扣款', '高级版年订阅（AI 自动预约专用）', '30 分钟 $0.50（原价 $1） · 60 分钟 $1（原价 $2）'),
        'th': ('ราคาร้าน (สาขา)', 'ตั๋วเจ้าของร้าน · ไม่มีการตัดบัตรอัตโนมัติ', 'สมาชิกรายปีพรีเมียม (เฉพาะ AI จองอัตโนมัติ)', '30 นาที $0.50 (ราคาปกติ $1) · 60 นาที $1 (ราคาปกติ $2)'),
        'vi': ('Giá cửa hàng (chi nhánh)', 'Vé chủ quán · không tự động trừ định kỳ', 'Gói năm Premium (chỉ AI tự động đặt chỗ)', '30 phút $0.50 (giá gốc $1) · 60 phút $1 (giá gốc $2)'),
        'es': ('Precios de tienda (sucursal)', 'Bonos de dueño · sin cobro recurrente automático', 'Suscripción anual Premium (solo reserva automática con IA)', '30 min $0.50 (precio normal $1) · 60 min $1 (precio normal $2)')
    }
    pg.evaluate("() => { localStorage.setItem('jb424_currency_v1', 'USD'); }")
    lang4 = {}
    for lg in ['en', 'ja', 'zh', 'th', 'vi', 'es', 'ko']:
        set_lang(pg, lg, 750)
        pg.evaluate("() => { jb424Core.pricing.openSheet(); }"); pg.wait_for_timeout(250)
        lang4[lg] = J(pg, "(function(){ var ov=document.getElementById('v424PriceSheet'); function sec(n){ var e=ov.querySelector('[data-v424-sec=\"'+n+'\"] b'); return e? e.textContent : ''; } return { shop: sec('shop'), owner: sec('owner'), prem: sec('prem'), line:(ov.querySelector('[data-v424-userline]')||{}).textContent||'' }; })()")
        pg.evaluate("() => { document.getElementById('v424PriceSheet').hidden=true; }")
    pg.evaluate("() => { localStorage.removeItem('jb424_currency_v1'); }"); pg.wait_for_timeout(500)
    ok4 = True
    for lg, (s, o, p2, line) in exp_sec.items():
        if lg == 'ko':
            ok4 = ok4 and lang4[lg]['shop'] == s and lang4[lg]['owner'] == o and lang4[lg]['prem'] == p2 and lang4[lg]['line'] == '30분 $0.50 (정가 $1) · 60분 $1 (정가 $2)'
        else:
            ok4 = ok4 and lang4[lg]['shop'] == s.replace('Pricing', s) and s in lang4[lg]['shop'] and o in lang4[lg]['owner'] and p2 in lang4[lg]['prem'] and lang4[lg]['line'] == line
    check('4-10 가격표 · 정책 7개 국어 전환 — 지점·오너·프리미엄 제목과 유저 30/60분 한 줄이 각 언어로 정확히 표시', ok4, lang4)
    check('⓪-C pageerror 0 (모바일 390 전체 흐름)', len(errs) == 0, errs[:4])
    ctx.close()

    # ========================================================================
    #  Context B — 오너 태블릿 1280×800 3분할 · 2분할
    # ========================================================================
    print('\n[B. 오너 태블릿 1280×800 — 3분할/2분할 세로 구분선 테마 파랑 · AndroidBridge setThemeColor · v421 가게 추가 정책 · 7개 국어]')
    ctxo, pgo, errso = boot_ctx(br, 1280, 800, owner=True)
    pgo.evaluate("() => { if (!jb410OwnerMode.isOn()) jb410OwnerMode.setOn(true); }"); pgo.wait_for_timeout(1400)
    pgo.evaluate("() => { try{ jb402TabletDesktop.setPreset('3'); jb402TabletDesktop.enterSplit(); }catch(e){} }"); pgo.wait_for_timeout(2600)
    d3 = J(pgo, """(function(){ var w1=document.querySelector('#v389Win'), c=document.querySelector('#ch3App'), p=document.querySelector('#v417Pos');
      function cs(e){ if(!e) return null; var s=getComputedStyle(e); var r=e.getBoundingClientRect(); return { brW:s.borderRightWidth, brC:s.borderRightColor, blW:s.borderLeftWidth, blC:s.borderLeftColor, bs:s.boxShadow, l:Math.round(r.left), r:Math.round(r.right), t:Math.round(r.top), h:Math.round(r.height) }; }
      return { slots: jb402TabletDesktop.slots.list(), split: jb402TabletDesktop.isSplit(), branch: document.documentElement.getAttribute('data-v421-branch'), theme: getComputedStyle(document.documentElement).getPropertyValue('--v422theme').trim(), w1:cs(w1), c:cs(c), p:cs(p), sw:document.documentElement.scrollWidth, vw:window.innerWidth }; })()""")
    shot(pgo, 'v424_10_split_3blue_1280.png')
    BLUE = 'rgb(37, 99, 235)'
    check('B-1 3분할 — 예약 현황 | BeeChat 경계: 왼쪽 창 border-right 2px 파랑 + BeeChat 오른쪽 border-right 2px 파랑 (v427 대칭 2px solid 기준 · inset box-shadow 0) · POS 왼쪽 border 0',
          d3['split'] and d3['slots'] == ['v389', 'ch3', 'pos'] and d3['branch'] == '1' and d3['theme'].upper() == '#2563EB'
          and d3['w1']['brW'] == '2px' and d3['w1']['brC'] == BLUE and d3['c']['brW'] == '2px' and d3['c']['brC'] == BLUE
          and d3['c']['blW'] == '0px' and d3['p']['blW'] == '0px' and d3['c']['bs'] == 'none' and d3['p']['bs'] == 'none'
          and d3['sw'] <= d3['vw'] + 2, d3)
    # 지점 색상 2번(앰버)으로 바꾸면 구분선도 앰버
    pgo.evaluate("() => { jb423Ux.shopMgmt.pickColor('shp_my', '2'); }"); pgo.wait_for_timeout(900)
    d3b = J(pgo, """(function(){ var w1=document.querySelector('#v389Win'), c=document.querySelector('#ch3App'), p=document.querySelector('#v417Pos');
      function cs(e){ var s=getComputedStyle(e); return { brC:s.borderRightColor, bs:s.boxShadow }; }
      return { branch: document.documentElement.getAttribute('data-v421-branch'), theme: getComputedStyle(document.documentElement).getPropertyValue('--v422theme').trim(), w1:cs(w1), c:cs(c), p:cs(p) }; })()""")
    AMBER = 'rgb(217, 119, 6)'
    check('B-2 지점 색상을 2번(앰버)으로 바꾸면 3분할 세로 구분선도 현재 지점 테마색(#D97706)으로 즉시 바뀜 (v427 2px solid 대칭)',
          d3b['branch'] == '2' and d3b['theme'].upper() == '#D97706' and d3b['w1']['brC'] == AMBER and d3b['c']['brC'] == AMBER and d3b['c']['bs'] == 'none', d3b)
    # AndroidBridge 만 있을 때 setThemeColor 실제 호출 (스티어링: v423 AndroidNative 오타 수정 검증)
    pgo.evaluate("""() => { window.__bridgeThemeCalls = []; try{ window.AndroidBridge.setThemeColor = function(hex){ window.__bridgeThemeCalls.push(String(hex)); return true; }; }catch(e){} window.AndroidNative = undefined; window.__v423ThemeLog = []; }""")
    pgo.evaluate("() => { jb423Ux.shopMgmt.pickColor('shp_my', '3'); }"); pgo.wait_for_timeout(1000)
    br1 = J(pgo, "(function(){ return { calls: window.__bridgeThemeCalls.slice(), log: (window.__v423ThemeLog||[]).slice(-2), branch: document.documentElement.getAttribute('data-v421-branch'), nav: !!(window.AndroidNative === undefined) }; })()")
    GREEN = '#059669'
    check('B-3 (스티어링) mock AndroidBridge 만 있고 AndroidNative 가 없어도 setThemeColor(hex) 실제 호출 — 3번(에메랄드 #059669) · __v423ThemeLog ok',
          br1['nav'] and GREEN in br1['calls'] and any(x.get('hex') == GREEN and x.get('ok') is True for x in br1['log']) and br1['branch'] == '3', br1)
    # 원복 (파랑)
    pgo.evaluate("() => { jb423Ux.shopMgmt.pickColor('shp_my', '1'); }"); pgo.wait_for_timeout(700)
    # 2분할 구분선
    pgo.evaluate("() => { try{ jb402TabletDesktop.setPreset('2'); }catch(e){} }"); pgo.wait_for_timeout(1900)
    d2 = J(pgo, """(function(){ var w1=document.querySelector('#v389Win'), c=document.querySelector('#ch3App');
      function cs(e){ var s=getComputedStyle(e); return { brC:s.borderRightColor, brW:s.borderRightWidth, bs:s.boxShadow }; }
      return { preset: jb402TabletDesktop.preset(), slots: jb402TabletDesktop.slots.list(), w1:cs(w1), c:cs(c) }; })()""")
    shot(pgo, 'v424_11_split_2blue_1280.png')
    check('B-4 2분할 — 창 경계 테마 파랑(v427 대칭 2px solid: 왼쪽 예약 현황 border-right 2px 파랑 · BeeChat 왼쪽 border 0 · inset box-shadow 0)',
          d2['preset'] == '2' and d2['w1']['brW'] == '2px' and d2['w1']['brC'] == BLUE and d2['c']['bs'] == 'none' and d2['c']['brC'] == 'rgb(17, 19, 24)', d2)
    pgo.evaluate("() => { try{ jb402TabletDesktop.setPreset('3'); }catch(e){} }"); pgo.wait_for_timeout(1500)
    # v421 가게 추가 안내 (정책 교체 확인)
    pgo.evaluate("() => { try{ jb421Ux.addShop.warn(); }catch(e){ window.__warnErr = String(e); } }"); pgo.wait_for_timeout(450)
    aw = J(pgo, "(function(){ var ov=document.getElementById('v421AddShopOv'); return { open: !!ov && !ov.hidden, txt: ov? ov.innerText.replace(/\\n/g,' | ') : '', err: window.__warnErr||'' }; })()")
    shot(pgo, 'v424_13_addshop_policy_1280.png')
    pgo.evaluate("() => { try{ jb421Ux.addShop.close(); }catch(e){} }")
    check('B-5 v421 새 가게 추가 안내 — 새 정책(6개월 1호점·2호점 무료 · 이후 2호점부터 1주 300 THB / 200,000 VND · 1개월 4장 1,200 THB) · 옛 3호점 150 THB 문구 0',
          aw['open'] and all(x in aw['txt'] for x in ['6개월', '1호점', '2호점', '300 THB / 200,000 VND', '1,200 THB']) and '3호점' not in aw['txt'] and '150 THB' not in aw['txt'], aw)
    # v421 7개 국어 확인 (en)
    set_lang(pgo, 'en', 900)
    pgo.evaluate("() => { try{ jb421Ux.addShop.warn(); }catch(e){} }"); pgo.wait_for_timeout(450)
    aw_en = J(pgo, "(function(){ var ov=document.getElementById('v421AddShopOv'); return { txt: ov? ov.innerText.replace(/\\n/g,' | ') : '' }; })()")
    pgo.evaluate("() => { try{ jb421Ux.addShop.close(); }catch(e){} }")
    set_lang(pgo, 'ko', 900)
    check('B-6 v421 가게 추가 안내 7개 국어 — en: First 6 months / After 6 months / 300 THB / 200,000 VND / 1,200 THB',
          all(x in aw_en['txt'] for x in ['First 6 months (partner period)', 'After 6 months', '300 THB / 200,000 VND', '1,200 THB']), aw_en)
    # BeeChat 헤더 첫 렌더 순서 (오너 모드 아님 유저 헤더 기준 — 여기선 존재 순서만: settings 다음 close)
    hd = J(pgo, "(function(){ var head=document.querySelector('#ch3App .ch3-header'); if(!head) return null; var btns=Array.from(head.querySelectorAll('button')).filter(function(b){ return getComputedStyle(b).display!=='none'; }); var order=Array.from(head.querySelectorAll('button')).map(function(b){ return b.id || b.getAttribute('data-act') || ''; }); return { order: order }; })()")
    check('B-7 (스티어링) BeeChat 헤더 DOM 순서 — close(X) 버튼이 항상 설정 버튼 뒤(맨 끝) · 런타임 순간이동 없음',
          hd is not None and 'close' in hd['order'] and 'openSettings' in hd['order'] and hd['order'].index('close') > hd['order'].index('openSettings'), hd)
    check('⓪-D pageerror 0 (오너 1280 3분할·2분할 전체 흐름)', len(errso) == 0, errso[:4])
    ctxo.close()
    br.close()

print('\n==== v424 QA 결과: PASS %d · FAIL %d ====' % (PASS, FAIL))
if FAILS:
    print('FAIL 목록:')
    for f in FAILS: print('  - ' + f)
sys.exit(1 if FAIL else 0)
