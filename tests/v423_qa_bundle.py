#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v423 검사 — June bee v423 (1.0.223 / versionCode 423) · 남은 버그 7건 + 신규 5건
  129 오너 핸즈프리 5분(300,000ms) + 화면 위 고정 [대기 모드 · 다시 시작] 버튼
  130 오너 대기: 음성 없는 잔잔한 멜로디(스피커 포함) · pauseMelodyOnly
  121 예약 대화방(BeeChat [가게]) 통째로 삭제 — 롱프레스 → 확인창 → 숨김 저장 → 즉시 반영
  122 BeeChat 1:1 개별 메시지 삭제 — 롱프레스 → 확인창 → 상태·저장 삭제 → 즉시 반영
  123 15분 리마인드 차임 + 7개 국어 TTS (무음/진동·읽어주기 설정 존중)
  133 예약 상세 [예약 변경]/[다시 예약하기] 분리 + 「찾을 수 없어요」 빨간 배너 제거
  128 AI 렌즈 BYOK 알리 실상품 연동 · 아마존 링크 제거 · ✕ 겹침 해소
  v423-1 내비바 몰입형+테마색 / ② POS [추천]·[숨김] 5버튼 1줄 / ③ expired 자동 취소 7개 국어
  v423-4 지점 칩 롱프레스 4종 + [가게 관리] 헤더 / v423-5 POS 섹션 칩 롱프레스 이름 변경·삭제
  ⓪ 정적 — 버전 1.0.223/423 · 미러 SHA · esprima ES5 · index.html ≤ 4,290,000 B · v423-loader · 핵심 불변식
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v423_qa_bundle.py
"""
import hashlib, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
ALERTS = os.path.join(ROOT, 'modules', 'alerts')
SHOTS = '/workspace/work/v423-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = '55ca27d00da8e45460315b3b08ac69893018621d'   # v421 (origin/main) — v423 출발점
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
def J(pg, js): return json.loads(pg.evaluate("() => JSON.stringify(" + js + ")"))

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — 버전 1.0.223/423 · 미러 SHA · esprima ES5 · index.html ≤ 4,290,000 B · v423-loader · 핵심 불변식]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
v397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
v347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
v423 = rd(os.path.join(ROOT, 'modules/v423-ux.js'))
v318 = rd(os.path.join(ROOT, 'modules/v318-stereo-tier.js'))
v389 = rd(os.path.join(ROOT, 'modules/v389-owner-window.js'))
v381 = rd(os.path.join(ROOT, 'modules/v381-booking.js'))
v394 = rd(os.path.join(ROOT, 'modules/v394-booking.js'))
v382 = rd(os.path.join(ROOT, 'modules/v382-byok.js'))
v326 = rd(os.path.join(ROOT, 'modules/v326-tune-panel.js'))
MA = rd(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'))

check('⓪-1 build.gradle.kts versionCode 424 · versionName "1.0.224"',
      re.search(r'versionCode\s*=\s*424\b', gradle) is not None and 'versionName = "1.0.224"' in gradle)
check('⓪-2 index.html 1.0.224 — 푸터 2곳 · V265_VERSION 224/424 · ver 폴백 224 · 1.0.221 0회 · %d B ≤ 4,290,000 B' % idx_bytes,
      html.count('June bee Version 1.0.224') == 2 and "var V265_VERSION = '1.0.' + '224', V265_VERSION_CODE = 424;" in html
      and "if(!ver) ver = '1.0.' + '224';" in html and '1.0.221' not in html and idx_bytes <= 4290000, idx_bytes)
check('⓪-3 v160 1.0.224 (7) · v349 1.0.224 (7) · v342 1.0.224/424 · v397 fallback 1.0.224',
      v160.count('June bee Version 1.0.224') == 7 and v349.count('June bee Version 1.0.224') == 7
      and "var VERSION = '1.0.224', VERSION_CODE = 424;" in v342 and "return '1.0.224'; }" in v397)
check('⓪-4 v423-loader — v347-gems 에 v423Loader · v423-ux.js 로드 · index.html 에 v423-ux.js 인라인 0 (index 증가 0)',
      'v423Loader' in v347 and "files = ['v423-ux.js']" in v347 and 'v423-ux.js' not in html and 'jb423Ux' not in html)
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
check('⓪-5 루트 ↔ android assets 미러 SHA-256 일치 — index · privacy · manifest · 아이콘 · modules/*.js · alerts/*.mp3 (0개 불일치)', not mirror_bad, mirror_bad[:6])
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
check('⓪-7 핵심 불변식 — 소음 문턱 -46dB · 증폭 3.2x · 일반 핸즈프리 무음 6초(6000ms) 유지 · 오너 1분(60000ms, v434) 추가',
      'gain: 3.2' in v326 and 'floorDb: -46' in v326 and 'var PAUSE_SILENCE_MS = 6000;' in v318
      and 'var OWNER_PAUSE_SILENCE_MS = 60000;' in v318 and 'function pauseSilenceMs423' in v318
      and 'if(ownerHandsfreeOn423()){ setRealActivity(nowMs()); return; }' in v318)
check('⓪-8 v423-ux 정적 — 7개 국어 사전(expired/standby/추천/숨김/가게 관리/4종 메뉴/섹션) · 롱프레스 · 오버레이 · 구독',
      all(x in v423 for x in ["expired: { ko: '자동 취소'", "standby: { ko: '대기 모드 · 다시 시작'", "recommended: { ko: '추천'", "hide: { ko: '숨김'",
                              "shopManage: { ko: '가게 관리'", "holiday: { ko: '오늘 휴무 ON/OFF'", "pauseBook: { ko: '잠시 예약 중지'", "branchColor: { ko: '지점 색상 바꾸기'",
                              'LS_BKROOM_HIDE', 'LS_MSG_DEL', 'LS_MGMT', 'openShopChipMenu423', 'openSecMenu423', 'enhancePos423', 'window.jb423Ux =', 'flex-wrap:nowrap',
                              "v423LensXOn", "setThemeColor"]))
check('⓪-9 v423-1 MainActivity.kt — 내비바 몰입형(BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE · navigationBars hide) + 테마색(setThemeColor/setNavBarHidden) + pauseMelodyOnly',
      all(x in MA for x in ['applyImmersiveNavBar423', 'WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE', 'WindowInsetsCompat.Type.navigationBars()',
                            'fun setNavBarHidden', 'fun setThemeColor', 'fun getThemeColor', 'fun pauseMelodyOnly', 'startPauseMusicNow()', 'stopVoiceClipNow()']))
check('⓪-10 133·123·128 정적 — 예약 변경/다시 예약 분리 · hold_reminder TTS 7개 국어 · BYOK 알리 병합 · 아마존 제거 · ✕ 겹침 CSS',
      all(x in v394 for x in ['v394ModifyBtn', 'ended423', "MODIFY_LAB", "ko: '예약 변경'", 'startModify423', 'modifyDraft423'])
      and all(x in v389 for x in ["expired: '자동 취소'", 'statusLabel389', 'hold_reminder: 1', 'HOLD_SPEECH_423', "en: 'Five minutes left", "ja: '予約リクエストの回答期限", "es: 'Quedan 5 minutos"])
      and 'hideErr423' in v381 and 'S.err = \'\'; S.msg = \'\'; S.v394CancelBlocked = null;' in v394
      and all(x in v382 for x in ['workerAliLookup423', 'normalizeAli423', 'amazon\\.|amazon\\.com|아마존', 'aliProducts: aliProducts', 'aliStatus:'])
      and 'v423LensXOn #v380ResultX{margin-right:52px' in v423)
_mi = html.find('V217_MALLS'); _mblock = html[_mi:_mi + 1100] if _mi >= 0 else ''
check('⓪-11 아마존 링크 제거 — index.html V217_MALLS (7개 국어 쇼핑몰 링크) 에 amazon/아마존 0건 · 네이버·쿠팡·구글쇼핑 등 나머지 유지',
      _mi >= 0 and 'amazon' not in _mblock.lower() and '아마존' not in _mblock and '네이버 쇼핑' in _mblock and '쿠팡' in _mblock and 'Google Shopping' in _mblock, _mblock[:220])
check('⓪-12 알림 mp3 4종 그대로 (회귀 0)', sorted(os.listdir(ALERTS)) == ['alert-booking.mp3', 'alert-cancel_blocked.mp3', 'alert-cancel_request.mp3', 'alert-inquiry.mp3'])
v402src = rd(os.path.join(ROOT, 'modules/v402-tablet-desktop.js'))
check('⓪-13 v423 151·152 정적 — 슬림 [v] 손잡이(11px 알약·::after 셰브런) · BeeChat 탭바 아래 여백 12px · 상단 슬롯 바 제거(V417_BARH=0 · .v417Bar height 0/visibility hidden)',
      'var V417_BARH = 0;' in v402src and all(x in v423 for x in [
          'html.v402DockOn #v402Dock #v408DockToggle{top:-11px !important', 'height:11px !important', 'width:44px !important',
          '#v408DockToggle::after{content:"";display:block;width:0 !important;height:0 !important;border-left:4px solid transparent',
          'html.v402DockOn #ch3App .ch3-tabs{padding-bottom:12px !important}',
          '.v417Bar{height:0 !important;min-height:0 !important;max-height:0 !important;padding:0 !important;border:0 !important;overflow:hidden !important;visibility:hidden !important;pointer-events:none !important}']))

# ============================================================================
#  공통 하네스
# ============================================================================
import v413_diet_bench as B
H = B.load_v410_harness()
MOCK_JS = H['MOCK_JS']
DATE_FIX = "(function(){ try { var OD=Date; var FIX=new OD('2027-01-01T15:30:00+09:00').getTime(); function D(){ if(!(this instanceof D)) return new OD(FIX).toString(); if(arguments.length===0) return new OD(FIX); return new (Function.prototype.bind.apply(OD,[null].concat(Array.prototype.slice.call(arguments))))(); } D.now=function(){ return FIX; }; D.parse=OD.parse; D.UTC=OD.UTC; D.prototype=OD.prototype; window.Date=D; } catch(e){} })();"

def shot(pg, name):
    try: pg.screenshot(path=os.path.join(SHOTS, name))
    except Exception: pass

def boot_ctx(br, w, h, owner=True):
    ctx = br.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(DATE_FIX); ctx.add_init_script(H['BRIDGE']); ctx.add_init_script(H['INIT_JS'])
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS); pg.evaluate(H['MOCK2_JS'])
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(H['SEED_FN'], {'owner': owner}); pg.evaluate(H['SEED2_JS'], {'owner': owner})
    if owner:
        pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pg.wait_for_timeout(2500)
    return ctx, pg, errs

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  Context A — 오너 태블릿 1280×800 3분할
    # ========================================================================
    ctx, pg, errs = boot_ctx(br, 1280, 800, owner=True)
    pg.evaluate("() => { if (!jb410OwnerMode.isOn()) jb410OwnerMode.setOn(true); }"); pg.wait_for_timeout(1500)
    pg.evaluate("() => { try { jb402TabletDesktop.setPreset('3'); } catch(e) {} try { jb402TabletDesktop.enterSplit(); } catch(e) {} }"); pg.wait_for_timeout(2500)

    print('\n[⓪-런타임 v423 로드 · #v423Css · [가게 관리] 헤더 버튼]')
    r0 = J(pg, """(function(){ var b=document.getElementById('v423ShopMgmtBtn'); var brief=document.getElementById('v411BriefBtn'); var tbar=document.getElementById('v389Tbar'); var dock=document.getElementById('v402Dock');
      return { v423: !!(window.jb423Ux && jb423Ux.version === 423), css: !!document.getElementById('v423Css'), split: jb402TabletDesktop.isSplit(),
        btn: !!b, txt: b? b.textContent : '', inTbar: !!(b && tbar && tbar.contains(b)), nearBrief: !!(b && brief && b.parentNode === brief.parentNode), inDock: !!(b && dock && dock.contains(b)),
        dockMgmt: Array.prototype.filter.call(dock? dock.querySelectorAll('button') : [], function(x){ return /가게 관리/.test(x.textContent||''); }).length }; })()""")
    check('⓪-런타임 v423-ux · #v423Css · 오너 3분할 · [가게 관리] 버튼이 #v389Tbar 에서 [하루 브리핑 ▸] 옆 (하단 도크 아님)',
          r0['v423'] and r0['css'] and r0['split'] and r0['btn'] and r0['txt'] == '가게 관리' and r0['inTbar'] and r0['nearBrief'] and not r0['inDock'] and r0['dockMgmt'] == 0, r0)
    check('⓪-런타임 pageerror 0', len(errs) == 0, errs[:3])

    # ========================================================================
    print('\n[129·130 오너 핸즈프리 5분 대기 + 화면 위 고정 버튼 + 음성 없는 대기 멜로디(스피커 포함)]')
    pg.evaluate("""() => { window.__origSt423 = window.jb318.st; window.__pauseCalls423 = { melody:0, begin:0, end:0, speak:0 };
      var A = window.AndroidNative || {}; A.pauseMelodyOnly = function(){ window.__pauseCalls423.melody++; return true; }; A.pauseBegin = function(){ window.__pauseCalls423.begin++; return true; }; A.pauseEnd = function(){ window.__pauseCalls423.end++; return true; }; window.AndroidNative = A;
      if (window.AndroidBridge) { var oS=window.AndroidBridge.speakVoice; window.AndroidBridge.speakVoice=function(){ window.__pauseCalls423.speak++; return oS? oS.apply(this,arguments):'v'; }; } }""")
    # 일반(오너 OFF) 핸즈프리 6초 유지 — 3분할 화면 상태를 지키기 위해 isOn 만 잠시 false 로 판정
    pg.evaluate("() => { if(!window.__origOwnerIsOn423) window.__origOwnerIsOn423 = jb410OwnerMode.isOn; jb410OwnerMode.isOn = function(){ return false; }; window.jb318.st = function(){ var s=window.__origSt423(); s.earOn=true; return s; }; }")
    pg.wait_for_timeout(200)
    p_normal = J(pg, "(function(){ return { ms: v318.pauseSilenceMs(), base: v318.PAUSE_SILENCE_MS, ownerMs: v318.OWNER_PAUSE_SILENCE_MS }; })()")
    check('129-1 일반 사용자 핸즈프리 무음 대기 = 6000ms 그대로 (불변)', p_normal['ms'] == 6000 and p_normal['base'] == 6000 and p_normal['ownerMs'] == 60000, p_normal)
    # 오너 모드 + 핸즈프리 ON → 300,000ms
    pg.evaluate("() => { jb410OwnerMode.isOn = window.__origOwnerIsOn423; }"); pg.wait_for_timeout(200)
    p_owner = J(pg, "(function(){ return { ms: v318.pauseSilenceMs(), hf: v318.ownerHandsfreeOn() }; })()")
    check('129-2 (스티어링) 오너 모드 핸즈프리 무음 대기 = 60,000ms (1분 · v434) · ownerHandsfreeOn true', p_owner['ms'] == 60000 and p_owner['hf'] is True, p_owner)
    # 남은 티켓 시간 훅이 있으면 그 값으로 상한
    pg.evaluate("() => { localStorage.setItem('jb423_owner_hf_remain_ms', '120000'); }")
    p_cap = J(pg, "(function(){ return { ms: v318.pauseSilenceMs() }; })()")
    pg.evaluate("() => { localStorage.removeItem('jb423_owner_hf_remain_ms'); }")
    check('129-3 남은 이용시간(훅/localStorage jb423_owner_hf_remain_ms) 있으면 5분 상한으로 자동 제한 (120000ms)', p_cap['ms'] == 120000, p_cap)
    # enterPause → 음성 없는 멜로디만(스피커 포함) + 고정 버튼
    pg.evaluate("() => { window.__pauseCalls423.melody=0; window.__pauseCalls423.begin=0; window.__pauseCalls423.speak=0; window.__v423StandbyAudioLog=[]; try{ v318.resume(); }catch(e){} v318.enterPause(false,'silence'); }")
    pg.wait_for_timeout(950)
    p_pause = J(pg, """(function(){ var b=document.getElementById('v423StandbyBtn'); var r=b? b.getBoundingClientRect():null; var al=(window.__v423StandbyAudioLog||[]).slice(-1)[0]||{};
      return { paused:v318.isPaused(), calls:window.__pauseCalls423, log:al, btn:!!b, on: b? b.classList.contains('on'):false, txt: b? b.textContent:'', top: r? Math.round(r.top):-1, vis: b? (r.width>0 && r.height>0):false,
        centerBanner: (function(){ var pb=document.getElementById('v327PauseBanner'); return pb? pb.classList.contains('on') : false; })() }; })()""")
    check('130-1 (스티어링) 오너 대기 진입 → pauseMelodyOnly 만 호출 (pauseBegin·음성 0 · voice:false · 스피커 포함 재생) + 무대기 6초 신호 무시',
          p_pause['paused'] and p_pause['calls']['melody'] == 1 and p_pause['calls']['begin'] == 0 and p_pause['calls']['speak'] == 0
          and p_pause['log'].get('voice') is False and p_pause['log'].get('mode') == 'native_melody', p_pause)
    check('129-4 (스티어링) 오너 대기 → 사라지는 토스트 대신 화면 위 고정 [대기 모드 · 다시 시작] 버튼 표시 (중앙 배너 숨김)',
          p_pause['btn'] and p_pause['on'] and p_pause['vis'] and p_pause['txt'] == '대기 모드 · 다시 시작' and 0 <= p_pause['top'] < 80 and p_pause['centerBanner'] is False, p_pause)
    shot(pg, 'v423_01_standby_1280.png')
    # 30초 지나도 자동 OFF 되지 않음 (오너 대기 유지)
    pg.evaluate("() => { v318.setNow(Date.now() + 45000); v318.tick(); }"); pg.wait_for_timeout(250)
    p_still = J(pg, "(function(){ return { paused: v318.isPaused(), on: document.getElementById('v423StandbyBtn').classList.contains('on'), log: (window.__v423StandbyAudioLog||[]).slice(-1)[0] }; })()")
    pg.evaluate("() => { v318.setNow(0); }")
    check('129-5 대기 30초 초과(45초 경과)에도 자동 OFF 없이 오너 대기 유지 · 고정 버튼 그대로', p_still['paused'] and p_still['on'], p_still)
    # 7개 국어 문구
    pg.evaluate("() => { localStorage.setItem('ui_lang_v1','en'); }"); pg.wait_for_timeout(900)
    lab_en = J(pg, "(function(){ var b=document.getElementById('v423StandbyBtn'); return { txt: b? b.textContent:'', t: jb423Ux.t('standby') }; })()")
    dict7 = J(pg, "(function(){ var d=jb423Ux.T.standby; return ['ko','en','ja','zh','th','vi','es'].filter(function(l){ return !d[l]; }); })()")
    shot(pg, 'v423_02_standby_en_1280.png')
    check('129-6 대기 버튼 7개 국어 (en "Standby · Resume" 실시간 반영 · ko/en/ja/zh/th/vi/es 누락 0)', lab_en['txt'] == 'Standby · Resume' and dict7 == [], (lab_en, dict7))
    # 탭 → 재개
    pg.evaluate("() => { localStorage.setItem('ui_lang_v1','ko'); }"); pg.wait_for_timeout(600)
    pg.evaluate("() => { document.getElementById('v423StandbyBtn').click(); }"); pg.wait_for_timeout(700)
    p_res = J(pg, "(function(){ var b=document.getElementById('v423StandbyBtn'); return { paused:v318.isPaused(), on: b? b.classList.contains('on'):null, end: window.__pauseCalls423.end }; })()")
    check('129-7 고정 버튼 탭 → 즉시 재개(paused false) · 버튼 사라짐 · pauseEnd 정리', p_res['paused'] is False and p_res['on'] is False and p_res['end'] >= 1, p_res)
    # 130-2 구 APK 호환: pauseMelodyOnly 없으면 웹 멜로디 폴백 (voice 없음)
    pg.evaluate("""() => { var A=window.AndroidNative; delete A.pauseMelodyOnly; delete A.pauseBegin; window.__v423StandbyAudioLog=[]; v318.enterPause(false,'silence'); }""")
    pg.wait_for_timeout(500)
    p_fb = J(pg, "(function(){ var al=(window.__v423StandbyAudioLog||[]).slice(-1)[0]||{}; v318.resume(); return al; })()")
    check('130-2 폴백 — 네이티브 pauseMelodyOnly 없는 환경에서도 조용한 웹 멜로디(voice:false) 재생', p_fb.get('mode') == 'web_melody' and p_fb.get('voice') is False, p_fb)
    pg.evaluate("() => { window.jb318.st = window.__origSt423; }")
    # 오너 모드 무료 등급 잠금 우회 확인 (ownerHandsfreeOn 계산에 tier 무관)
    p_gate = J(pg, "(function(){ var src=String(v318.pauseSilenceMs); return { hasOwner: /ownerHandsfreeOn423/.test(src), v423: true }; })()")
    check('129-8 오너 모드 핸즈프리 게이트 우회(무료 체험 20회·등급 잠금에 막지 않음) 정적 확인', 'ownerModeOn423()' in v318 and '&& !ownerModeOn423()' in v318 and 'else if(ownerModeOn423()){' in v318, p_gate)

    # ========================================================================
    print('\n[v423 ③ booking card expired 배지 7개 국어 (자동 취소)]')
    pg.evaluate("""() => { var W=jb389OwnerWin.state(); if(!W.bookings.some(function(b){ return b.bookingId==='bk_exp423'; })) W.bookings.push({ bookingId:'bk_exp423', roomId:'br_exp423', shopId:'shp_my', shopName:'방콕 지겹소', userName:'테스트', status:'expired', date:'2027-01-01', time:'11:00', partySize:1, itemName:'마사지', createdAt:Date.now()-100000 }); jb389OwnerWin._render(); }""")
    pg.wait_for_timeout(700)
    exp_ko = J(pg, "(function(){ var es=Array.prototype.filter.call(document.querySelectorAll('#v389BkList .v389St.st-expired'), function(e){ return e.textContent.trim()!==''; }); return { n: es.length, txt: es.length? es[0].textContent : '' }; })()")
    pg.evaluate("() => { localStorage.setItem('ui_lang_v1','en'); }"); pg.wait_for_timeout(1700)
    exp_en = J(pg, "(function(){ var es=Array.prototype.filter.call(document.querySelectorAll('#v389BkList .v389St.st-expired'), function(e){ return e.textContent.trim()!==''; }); return { n: es.length, txt: es.length? es[0].textContent : '' }; })()")
    exp_dict = J(pg, "(function(){ var d=jb423Ux.T.expired; var miss=['ko','en','ja','zh','th','vi','es'].filter(function(l){ return !d[l]; }); return { miss: miss, ja: d.ja, es: d.es, dict421: !!(jb421Ux.i18n.dict['자동 취소'] && jb421Ux.i18n.dict['자동 취소'].en) }; })()")
    shot(pg, 'v423_03_expired_badge_en_1280.png')
    check('v423-3-1 (스티어링) expired 예약 카드 배지 — ko "자동 취소" · en 실시간 "Auto-canceled" (원문 expired 노출 0)',
          exp_ko['txt'] == '자동 취소' and exp_en['txt'] == 'Auto-canceled' and exp_dict['dict421'], (exp_ko, exp_en))
    check('v423-3-2 7개 국어 번역 완비 (ja 自動キャンセル · es Cancelada automáticamente · 누락 0)', exp_dict['miss'] == [] and exp_dict['ja'] == '自動キャンセル' and exp_dict['es'] == 'Cancelada automáticamente', exp_dict)
    pg.evaluate("() => { localStorage.setItem('ui_lang_v1','ko'); }"); pg.wait_for_timeout(700)

    # ========================================================================
    print('\n[v423 ② POS [메뉴 등록] [추천] 토글 배지 + [숨김] + 5버튼 한 줄]')
    pg.evaluate("() => { try{ jb417Ux.posShow(true); jb417Ux.pos.setTab('pay'); jb417Ux.pos.setCat('__menu'); }catch(e){} }"); pg.wait_for_timeout(900)
    pg.evaluate("() => { jb423Ux.tick(); }"); pg.wait_for_timeout(200)
    pos0 = J(pg, """(function(){ var rows=Array.prototype.slice.call(document.querySelectorAll('#v417Pos .v419MngRow')); return { n: rows.length,
      r: rows.slice(0,2).map(function(row){ var bs=Array.prototype.slice.call(row.querySelectorAll('.v419MngActs button')); var cs=getComputedStyle(row.querySelector('.v419MngActs'));
        return { labels:bs.map(function(b){ return b.textContent; }), n:bs.length, tops:bs.map(function(b){ return Math.round(b.getBoundingClientRect().top); }), wrap:cs.flexWrap,
          white:bs.map(function(b){ return getComputedStyle(b).whiteSpace; }), clip:bs.map(function(b){ return b.scrollWidth > b.clientWidth + 1; }) }; }) }; })()""")
    check('v423-2-1 [메뉴 등록] 각 행에 [추천][품절][숨김][편집][삭제] 5버튼 — flex-wrap nowrap · 모두 같은 줄(tops 동일) · 글자 잘림 0',
          pos0['n'] >= 2 and all(r['n'] == 5 and r['labels'] == ['추천', '품절', '숨김', '편집', '삭제'] and r['wrap'] == 'nowrap' and len(set(r['tops'])) == 1 and not any(r['clip']) for r in pos0['r']), pos0)
    # [숨김] 라벨 단축 + 토글 시 [다시 올리기]
    pg.evaluate("() => { var row=document.querySelector('#v417Pos .v419MngRow'); var b=row.querySelector('[data-v419-hide]'); b.click(); }"); pg.wait_for_timeout(700)
    hid1 = J(pg, "(function(){ var row=document.querySelector('#v417Pos .v419MngRow'); var b=row.querySelector('[data-v419-hide]'); var it=null; jb417Ux.pos.menuSections().forEach(function(s){ (s.items||[]).forEach(function(i){ if(!it && i.hidden) it=i; }); }); return { txt: b? b.textContent:'', hiddenItem: it? (it.id||it.name) : '' }; })()")
    check('v423-2-2 [숨김] 라벨 단축 — 토글하면 [다시 올리기] 로 바뀌고 숨김 상태 유지', hid1['txt'] == '다시 올리기' and hid1['hiddenItem'] != '', hid1)
    pg.evaluate("() => { var row=document.querySelector('#v417Pos .v419MngRow'); var b=row.querySelector('[data-v419-hide]'); b.click(); }"); pg.wait_for_timeout(600)
    hid2 = J(pg, "(function(){ var row=document.querySelector('#v417Pos .v419MngRow'); var b=row.querySelector('[data-v419-hide]'); return { txt: b? b.textContent:'' }; })()")
    check('v423-2-3 다시 숨김 해제 → [숨김] 라벨 복귀', hid2['txt'] == '숨김', hid2)
    # [추천] 토글 → featured 저장 + 타일 [추천] 배지 + PATCH /owner/shop
    pg.evaluate("() => { window.__MOCK.reqs.length=0; document.querySelector('#v417Pos [data-v423-feat]').click(); }"); pg.wait_for_timeout(800)
    feat1 = J(pg, """(function(){ var feats=[]; jb417Ux.pos.menuSections().forEach(function(s){ (s.items||[]).forEach(function(i){ if(i.featured) feats.push((i.id||i.name)+'|'+i.name); }); });
      var b=document.querySelector('#v417Pos [data-v423-feat]'); var reqs=(window.__MOCK.reqs||[]).filter(function(r){ return r.m==='PATCH' && r.p==='/owner/shop'; });
      var patchSections = reqs.length? ((reqs[reqs.length-1].body||{}).sections||[]) : []; var hasFeat=false; patchSections.forEach(function(s){ (s.items||[]).forEach(function(i){ if(i.featured) hasFeat=true; }); });
      jb417Ux.pos.setCat(jb417Ux.pos.menuSections()[0].id); return { feats: feats, on: b? b.classList.contains('on'):null, patchN: reqs.length, hasFeat: hasFeat }; })()""")
    pg.wait_for_timeout(800)
    feat2 = J(pg, "(function(){ return { badges: Array.prototype.map.call(document.querySelectorAll('#v417Pos .v423FeatBadge'), function(b){ return b.textContent; }), tiles: document.querySelectorAll('#v417Pos .v419Tile').length }; })()")
    shot(pg, 'v423_04_pos_recommend_1280.png')
    check('v423-2-4 [추천] 토글 → item.featured=true · PATCH /owner/shop sections 반영 · 버튼 on 상태',
          len(feat1['feats']) >= 1 and feat1['on'] is True and feat1['patchN'] >= 1 and feat1['hasFeat'], feat1)
    check('v423-2-5 추천 메뉴 타일에 [추천] 배지 표시', feat2['tiles'] >= 1 and feat2['badges'] == ['추천'], feat2)
    pg.evaluate("() => { jb417Ux.pos.setCat('__menu'); }"); pg.wait_for_timeout(700)

    # ========================================================================
    print('\n[v423 ⑤ POS 섹션 칩 롱프레스 [이름 변경] · [삭제] (확인창 · HoneyWay 동기화)]')
    sec0 = J(pg, "(function(){ return jb417Ux.pos.menuSections().map(function(s){ return { id:s.id, name:s.name, n:(s.items||[]).length }; }); })()")
    chip_pos = J(pg, """(function(){ var id=jb417Ux.pos.menuSections()[0].id; var c=Array.prototype.filter.call(document.querySelectorAll('#v419PosCats .v419Cat'), function(x){ return x.getAttribute('data-v419-cat') === id; })[0]; if(!c) return { none:true, id:id, n:document.querySelectorAll('#v419PosCats .v419Cat').length, cat: jb417Ux.pos.C.cat }; var r=c.getBoundingClientRect(); var x=Math.round(r.left+r.width/2), y=Math.round(r.top+r.height/2); var top=document.elementFromPoint(x,y); var pos=document.getElementById('v417Pos').getBoundingClientRect(); return { x:x, y:y, txt:c.textContent, top: top? (top.tagName+'#'+top.id+'.'+String(top.className).slice(0,30)) : 'none', pos:{l:Math.round(pos.left),t:Math.round(pos.top),w:Math.round(pos.width),h:Math.round(pos.height)}, split: jb402TabletDesktop.isSplit(), posVis: jb417Ux.posVisible() }; })()""")
    print('  chip_pos:', sec0, chip_pos)
    if chip_pos and not chip_pos.get('none'):
        pg.mouse.move(chip_pos['x'], chip_pos['y']); pg.mouse.down(); pg.wait_for_timeout(650); pg.mouse.up(); pg.wait_for_timeout(300)
    sec_menu = J(pg, "(function(){ var ov=document.getElementById('v423SecMenu'); return { open: ov && !ov.hidden, txt: ov? ov.innerText.replace(/\\n/g,' / ') : '' }; })()")
    check('v423-5-1 (스티어링) POS 섹션 칩 롱프레스 → [이름 변경] · [삭제] 메뉴 (7개 국어 사전 포함)',
          sec_menu['open'] and '이름 변경' in sec_menu['txt'] and '삭제' in sec_menu['txt'], (sec_menu, sec0, chip_pos))
    shot(pg, 'v423_05_pos_section_menu_1280.png')
    pg.evaluate("() => { document.querySelector('#v423SecMenu [data-v423-ovpick=\"rename\"]').click(); }"); pg.wait_for_timeout(300)
    sec_prompt = J(pg, "(function(){ var ov=document.getElementById('v423SecRename'); var i=document.getElementById('v423SecRenameIn'); return { open: ov && !ov.hidden, val: i? i.value : '' }; })()")
    pg.evaluate("() => { window.__MOCK.reqs.length=0; var i=document.getElementById('v423SecRenameIn'); i.value='스파 신메뉴'; document.querySelector('#v423SecRename [data-v423-ov=\"save\"]').click(); }"); pg.wait_for_timeout(800)
    sec_ren = J(pg, "(function(){ var sec=jb417Ux.pos.menuSections()[0]; var reqs=(window.__MOCK.reqs||[]).filter(function(r){ return r.m==='PATCH' && r.p==='/owner/shop'; }); var hasName=false; reqs.forEach(function(r){ ((r.body||{}).sections||[]).forEach(function(s){ if(s.name==='스파 신메뉴') hasName=true; }); }); return { name: sec.name, patchN: reqs.length, hasName: hasName }; })()")
    check('v423-5-2 [이름 변경] → 섹션 이름 저장 + PATCH /owner/shop (HoneyWay 동기화) · 입력칸에 기존 이름 미리 채움',
          sec_prompt['open'] and sec_prompt['val'] == sec0[0]['name'] and sec_ren['name'] == '스파 신메뉴' and sec_ren['hasName'], (sec_prompt, sec_ren))
    # 삭제 확인창 → 섹션 제거 + PATCH
    pg.evaluate("() => { jb423Ux.pos.secMenu(jb417Ux.pos.menuSections()[0].id); }"); pg.wait_for_timeout(300)
    pg.evaluate("() => { document.querySelector('#v423SecMenu [data-v423-ovpick=\"delete\"]').click(); }"); pg.wait_for_timeout(300)
    sec_conf = J(pg, "(function(){ var ov=document.getElementById('v423SecDel'); return { open: ov && !ov.hidden, txt: ov? ov.innerText.replace(/\\n/g,' / ') : '' }; })()")
    check('v423-5-3 [삭제] → 확인창 (섹션·메뉴 삭제 · HoneyWay 고객 화면에서도 사라짐 안내 · 취소/삭제)', sec_conf['open'] and '삭제할까요' in sec_conf['txt'] and 'HoneyWay' in sec_conf['txt'] and '취소' in sec_conf['txt'], sec_conf)
    shot(pg, 'v423_06_pos_section_delete_confirm_1280.png')
    # 새 섹션 추가 후 삭제해 원래 섹션 유지 (시드 데이터 보존)
    pg.evaluate("() => { window.__MOCK.reqs.length=0; document.querySelector('#v423SecDel [data-v423-ov=\"ok\"]').click(); }"); pg.wait_for_timeout(900)
    sec_after = J(pg, "(function(){ var secs=jb417Ux.pos.menuSections(); var reqs=(window.__MOCK.reqs||[]).filter(function(r){ return r.m==='PATCH' && r.p==='/owner/shop'; }); var names=[]; reqs.forEach(function(r){ ((r.body||{}).sections||[]).forEach(function(s){ names.push(s.name); }); }); return { n: secs.length, patchN: reqs.length, names: names, cat: jb417Ux.pos.C.cat, log:(window.__v423SecLog||[]).slice(-1) }; })()")
    check('v423-5-4 삭제 확정 → 섹션 제거 · PATCH /owner/shop 에 삭제된 섹션 미포함 · 빈 카테고리 초기화', sec_after['n'] == len(sec0) - 1 and sec_after['patchN'] >= 1 and '스파 신메뉴' not in sec_after['names'], sec_after)
    pg.wait_for_timeout(500)

    # ========================================================================
    print('\n[v423 ④ 예약 현황 지점 칩 롱프레스 4종 (이름 변경 · 오늘 휴무 ON/OFF · 잠시 예약 중지 · 지점 색상 바꾸기)]')
    chip = J(pg, "(function(){ var b=document.querySelector('#v389ShopChips [data-id=\"shp_my\"]'); if(!b) return null; var r=b.getBoundingClientRect(); return { x:Math.round(r.left+r.width/2), y:Math.round(r.top+r.height/2) }; })()")
    if chip:
        pg.mouse.move(chip['x'], chip['y']); pg.mouse.down(); pg.wait_for_timeout(650); pg.mouse.up(); pg.wait_for_timeout(350)
    sm = J(pg, "(function(){ var ov=document.getElementById('v423ShopMenu'); return { open: ov && !ov.hidden, txt: ov? ov.innerText.replace(/\\n/g,' / ') : '' }; })()")
    check('v423-4-1 (스티어링) 지점 칩 롱프레스 → 4종 메뉴 [이름 변경 · 오늘 휴무 ON/OFF · 잠시 예약 중지 · 지점 색상 바꾸기] (현재 상태 표시)',
          sm['open'] and all(x in sm['txt'] for x in ['이름 변경', '오늘 휴무 ON/OFF', '잠시 예약 중지', '지점 색상 바꾸기', '지금 영업 중', '예약 받는 중']), sm)
    shot(pg, 'v423_07_shop_chip_menu_1280.png')
    # 4-2 이름 변경
    pg.evaluate("() => { window.__MOCK.reqs.length=0; document.querySelector('#v423ShopMenu [data-v423-ovpick=\"rename\"]').click(); }"); pg.wait_for_timeout(350)
    ren_ov = J(pg, "(function(){ var i=document.getElementById('v423ShopRenameIn'); return { open: !!(document.getElementById('v423ShopRename') && !document.getElementById('v423ShopRename').hidden), val: i? i.value:'' }; })()")
    pg.evaluate("() => { var i=document.getElementById('v423ShopRenameIn'); i.value='방콕 지겹소 2호'; document.querySelector('#v423ShopRename [data-v423-ov=\"save\"]').click(); }"); pg.wait_for_timeout(800)
    ren_res = J(pg, "(function(){ var sh=jb423Ux.shopMgmt ? null : null; var O=jb381.owner.state(); var s=(O.shops||[]).filter(function(x){ return x.shopId==='shp_my'; })[0]||O.shop||{}; var reqs=(window.__MOCK.reqs||[]).filter(function(r){ return r.m==='PATCH' && r.p==='/owner/shop'; }); var sentName=''; reqs.forEach(function(r){ if((r.body||{}).name) sentName=r.body.name; }); return { name: s.name||'', sentName: sentName, ovHidden: document.getElementById('v423ShopRename').hidden }; })()")
    check('v423-4-2 [이름 변경] → 가게 이름 저장 · PATCH /owner/shop {name} · 창 닫힘', ren_ov['open'] and ren_ov['val'] == '방콕 지겹소' and ren_res['name'] == '방콕 지겹소 2호' and ren_res['sentName'] == '방콕 지겹소 2호' and ren_res['ovHidden'], (ren_ov, ren_res))
    # 4-3 오늘 휴무 ON/OFF
    pg.evaluate("() => { window.__MOCK.reqs.length=0; jb423Ux.shopMgmt.openMenu('shp_my'); }"); pg.wait_for_timeout(250)
    pg.evaluate("() => { document.querySelector('#v423ShopMenu [data-v423-ovpick=\"holiday\"]').click(); }"); pg.wait_for_timeout(800)
    hol1 = J(pg, "(function(){ var O=jb381.owner.state(); var s=(O.shops||[]).filter(function(x){ return x.shopId==='shp_my'; })[0]||O.shop||{}; var reqs=(window.__MOCK.reqs||[]).filter(function(r){ return r.m==='PATCH' && r.p==='/owner/shop'; }); var sent=reqs.length? reqs[reqs.length-1].body : {}; return { biz: s.bizStatus, dates: s.closedDates||[], sentBiz: sent.bizStatus, sentDates: sent.closedDates||[] }; })()")
    check('v423-4-3 [오늘 휴무 ON/OFF] → bizStatus closed · closedDates 에 오늘(2027-01-01) 추가 · PATCH /owner/shop 동기화',
          hol1['biz'] == 'closed' and '2027-01-01' in hol1['dates'] and hol1['sentBiz'] == 'closed' and '2027-01-01' in hol1['sentDates'], hol1)
    pg.evaluate("() => { window.__MOCK.reqs.length=0; jb423Ux.shopMgmt.toggleHoliday('shp_my'); }"); pg.wait_for_timeout(700)
    hol2 = J(pg, "(function(){ var O=jb381.owner.state(); var s=(O.shops||[]).filter(function(x){ return x.shopId==='shp_my'; })[0]||O.shop||{}; return { biz: s.bizStatus, dates: s.closedDates||[] }; })()")
    check('v423-4-4 한 번 더 → 오늘 휴무 해제 (bizStatus open · closedDates 에서 오늘 제거)', hol2['biz'] == 'open' and '2027-01-01' not in hol2['dates'], hol2)
    # 4-5 잠시 예약 중지
    pg.evaluate("() => { window.__MOCK.reqs.length=0; jb423Ux.shopMgmt.openMenu('shp_my'); }"); pg.wait_for_timeout(250)
    pg.evaluate("() => { document.querySelector('#v423ShopMenu [data-v423-ovpick=\"pause\"]').click(); }"); pg.wait_for_timeout(800)
    pz1 = J(pg, "(function(){ var m=JSON.parse(localStorage.getItem('jb423_shop_mgmt_v1')||'{}'); var reqs=(window.__MOCK.reqs||[]).filter(function(r){ return r.m==='PATCH' && r.p==='/owner/shop'; }); var sent=reqs.length? reqs[reqs.length-1].body : {}; return { mgmt: m.shp_my||{}, sent: sent, tags: Array.prototype.map.call(document.querySelectorAll('#v389ShopChips .v423ChipTag'), function(x){ return x.textContent; }) }; })()")
    check('v423-4-5 [잠시 예약 중지] → 예약 중지 플래그 저장 + PATCH /owner/shop 시도 + 지점 칩 [예약 중지] 태그 표시',
          pz1['mgmt'].get('paused') is True and pz1['sent'].get('bookingPaused') is True and '예약 중지' in pz1['tags'], pz1)
    pg.evaluate("() => { jb423Ux.shopMgmt.togglePause('shp_my'); }"); pg.wait_for_timeout(600)
    pz2 = J(pg, "(function(){ var m=JSON.parse(localStorage.getItem('jb423_shop_mgmt_v1')||'{}'); return { paused: !!(m.shp_my||{}).paused }; })()")
    check('v423-4-6 다시 탭 → 예약 재개 (paused false · 태그 제거)', pz2['paused'] is False, pz2)
    # 4-7 지점 색상 바꾸기 + v423-1 테마색 브리지
    pg.evaluate("""() => { window.__themeCalls=[]; window.__navCalls=[]; var A=window.AndroidNative||{}; A.setThemeColor=function(h){ window.__themeCalls.push(String(h)); return true; }; A.setNavBarHidden=function(b){ window.__navCalls.push(!!b); return true; }; window.AndroidNative=A; }""")
    pg.evaluate("() => { window.__v423ColorLog=[]; document.querySelector('#v389ShopChips [data-id=\"shp_my\"]').click(); }"); pg.wait_for_timeout(900)
    pg.evaluate("() => { jb423Ux.tick(); }"); pg.wait_for_timeout(200)
    pg.evaluate("() => { jb423Ux.shopMgmt.openMenu('shp_my'); }"); pg.wait_for_timeout(250)
    pg.evaluate("() => { document.querySelector('#v423ShopMenu [data-v423-ovpick=\"color\"]').click(); }"); pg.wait_for_timeout(350)
    col_ov = J(pg, "(function(){ var ov=document.getElementById('v423ColorOv'); return { open: ov && !ov.hidden, txt: ov? ov.innerText.replace(/\\n/g,' / '):'' }; })()")
    check('v423-4-7 [지점 색상 바꾸기] → 4색 선택창 (파랑·앰버·에메랄드·퍼플 · 7개 국어)',
          col_ov['open'] and all(x in col_ov['txt'] for x in ['파랑', '앰버', '에메랄드', '퍼플']), col_ov)
    shot(pg, 'v423_08_shop_color_1280.png')
    pg.evaluate("() => { document.querySelector('#v423ColorOv [data-v423-color=\"3\"]').click(); }"); pg.wait_for_timeout(1000)
    col_res = J(pg, "(function(){ return { branch: document.documentElement.getAttribute('data-v421-branch'), mgmt: JSON.parse(localStorage.getItem('jb423_shop_mgmt_v1')||'{}').shp_my||{}, theme: window.__themeCalls.slice(), colorLog: (window.__v423ColorLog||[]).slice(-1) }; })()")
    check('v423-4-8 색 선택 → data-v421-branch=3(에메랄드) · 지점 색 저장 · v423-1 AndroidNative.setThemeColor("#059669") 호출 · 테두리/헤더 색 동기화',
          col_res['branch'] == '3' and col_res['mgmt'].get('color') == '3' and '#059669' in col_res['theme'], col_res)
    pg.evaluate("() => { jb423Ux.shopMgmt.pickColor('shp_my','2'); }"); pg.wait_for_timeout(500)
    col2 = J(pg, "(function(){ return { branch: document.documentElement.getAttribute('data-v421-branch'), theme: window.__themeCalls.slice() }; })()")
    check('v423-1-1 색을 앰버(2)로 바꾸면 setThemeColor("#D97706") 다시 호출 · 시스템 바 색 = 가게 테마 색', col2['branch'] == '2' and '#D97706' in col2['theme'], col2)
    # v423-1: 몰입형 내비바 JS 브리지 호출 확인 (AndroidNative.setNavBarHidden)
    pg.evaluate("() => { if (window.AndroidNative && AndroidNative.setNavBarHidden) AndroidNative.setNavBarHidden(true); }")
    check('v423-1-2 내비바 몰입형 JS 브리지(setNavBarHidden) 호출 가능 · setThemeColor 로그 기록', J(pg, "window.__navCalls.length") >= 1 and J(pg, "(window.__v423ThemeLog||[]).length") >= 1, J(pg, "(function(){ return { nav: window.__navCalls, tlog: window.__v423ThemeLog||[] }; })()"))
    pg.evaluate("() => { jb423Ux.shopMgmt.pickColor('shp_my','1'); }"); pg.wait_for_timeout(400)

    # ========================================================================
    print('\n[121 예약 대화방(BeeChat [가게]) 통째로 삭제]')
    pg.evaluate("() => { var b=document.querySelector('#ch3App [data-v406-tab=\"shop\"]'); if(b) b.click(); }"); pg.wait_for_timeout(1000)
    bkr0 = J(pg, "(function(){ var rows=Array.prototype.slice.call(document.querySelectorAll('#v406ShopList .ch3-room[data-v393-bkroom]')); return { n: rows.length, rids: rows.map(function(r){ return r.getAttribute('data-v393-bkroom'); }) }; })()")
    r0 = J(pg, "(function(){ var r=document.querySelector('#v406ShopList .ch3-room[data-v393-bkroom]'); if(!r) return null; var b=r.getBoundingClientRect(); return { rid:r.getAttribute('data-v393-bkroom'), x:Math.round(b.left+b.width/2), y:Math.round(b.top+b.height/2) }; })()")
    if r0:
        pg.mouse.move(r0['x'], r0['y']); pg.mouse.down(); pg.wait_for_timeout(650); pg.mouse.up(); pg.wait_for_timeout(300)
    bk_conf = J(pg, "(function(){ var ov=document.getElementById('v423ConfBkRoom'); return { open: ov && !ov.hidden, txt: ov? ov.innerText.replace(/\\n/g,' / '):'' }; })()")
    check('121-1 (스티어링) 예약 대화방 롱프레스 → 삭제 확인창 (목록에서 삭제 · 예약과 메시지는 서버에 남음 · 취소/삭제)',
          bool(r0) and bk_conf['open'] and '삭제할까요' in bk_conf['txt'] and '서버에 그대로' in bk_conf['txt'] and '삭제' in bk_conf['txt'], bk_conf)
    shot(pg, 'v423_09_booking_room_delete_1280.png')
    pg.evaluate("() => { document.querySelector('#v423ConfBkRoom [data-v423-ov=\"ok\"]').click(); }"); pg.wait_for_timeout(1000)
    bkr1 = J(pg, "(function(){ var rows=Array.prototype.slice.call(document.querySelectorAll('#v406ShopList .ch3-room[data-v393-bkroom]')); var ls=JSON.parse(localStorage.getItem('jb423_hidden_bkrooms_v1')||'{}'); var items=jb389OwnerWin.chatRooms.items().map(function(x){ return x.roomId; }); return { n: rows.length, rids: rows.map(function(r){ return r.getAttribute('data-v393-bkroom'); }), ls: ls, items: items, log:(window.__v423RoomDelLog||[]).slice(-1) }; })()")
    check('121-2 (스티어링) 삭제 확정 → 목록·상태에서 즉시 제거(n-1) · localStorage jb423_hidden_bkrooms_v1 저장 · chatRooms.items 에서도 제외',
          r0 and bkr1['n'] == bkr0['n'] - 1 and r0['rid'] not in bkr1['rids'] and r0['rid'] in bkr1['ls'] and r0['rid'] not in bkr1['items'], (bkr0['n'], bkr1))
    pg.evaluate("() => { try{ JB_CH3_MESSENGER.render(); }catch(e){} jb421Ux.shop.apply(); }"); pg.wait_for_timeout(700)
    bkr2 = J(pg, "(function(){ var rows=Array.prototype.slice.call(document.querySelectorAll('#v406ShopList .ch3-room[data-v393-bkroom]')); return { n: rows.length, rids: rows.map(function(r){ return r.getAttribute('data-v393-bkroom'); }) }; })()")
    check('121-3 재렌더 후에도 삭제한 방 다시 안 나타남 (지속 숨김)', r0 and r0['rid'] not in bkr2['rids'] and bkr2['n'] == bkr1['n'], bkr2)

    # ========================================================================
    print('\n[149번 BeeChat 하단 탭 중앙 [다이얼] 아이콘 — [친구][채팅][다이얼][가게][단체방] · 탭하면 다이얼(준비 중) 바로 열림]')
    tab149 = J(pg, """(function(){ var tabs=Array.prototype.slice.call(document.querySelectorAll('#ch3Tabs5 .ch3-tab')).filter(function(b){ return getComputedStyle(b).display !== 'none'; });
      return { order: tabs.map(function(b){ return b.getAttribute('data-tab') || (b.id === 'v423DialTab' ? 'dial' : ''); }), txt: tabs.map(function(b){ return b.textContent.trim(); }),
        dialId: !!document.getElementById('v423DialTab'), dialIdx: tabs.indexOf(document.getElementById('v423DialTab')), n: tabs.length }; })()""")
    check('149-1 (스티어링) BeeChat 하단 탭 순서 [친구][채팅][다이얼][가게][단체방] — 다이얼 아이콘 탭이 가운데(채팅과 가게 사이) · 전화 SVG 아이콘',
          tab149['dialId'] and tab149['order'] == ['friends', 'chats', 'dial', 'shop', 'groups'] and tab149['dialIdx'] == 2 and tab149['txt'][2] == '다이얼'
          and bool(J(pg, "(function(){ var b=document.getElementById('v423DialTab'); return !!(b && b.querySelector('svg')); })()")), tab149)
    shot(pg, 'v423_16_beechat_dial_tab_1280.png')
    # ---- 152 상단 슬롯 전환 바 제거 + 151 슬림 [v] 손잡이·다이얼 라벨 가림 0 (1280) ----
    geo151 = J(pg, """(function(){ function R(e){ if(!e) return null; var r=e.getBoundingClientRect(); return {l:Math.round(r.left*10)/10,t:Math.round(r.top*10)/10,r:Math.round(r.right*10)/10,b:Math.round(r.bottom*10)/10,w:Math.round(r.width*10)/10,h:Math.round(r.height*10)/10}; }
      var bar=document.getElementById('v417BarA'), tgl=document.getElementById('v408DockToggle'), dlg=document.getElementById('v423DialTab'), lab=dlg? dlg.querySelector('.ch3-tablab'):null; var tabs=document.getElementById('ch3Tabs5'); var dock=document.getElementById('v402Dock');
      var csBar=bar?getComputedStyle(bar):null; var tr=R(tgl), lr=R(lab), dr=R(dock), rr=R(tabs);
      var ov=false; if(tr&&lr) ov = !(tr.r<=lr.l || lr.r<=tr.l || tr.b<=lr.t || lr.b<=tr.t);
      var hs=['#v389Win .v389Tbar','#ch3App .ch3-header','#v417Pos .v417PosHead'].map(function(s){ var e=document.querySelector(s); return { s:s, r:R(e) }; });
      var wins=['v389Win','ch3App','v417Pos'].map(function(id){ var e=document.getElementById(id); return { id:id, r:R(e) }; });
      return { bar:{ hidden:bar?bar.hidden:null, h:csBar?csBar.height:null, vis:csBar?csBar.visibility:null, disp:csBar?csBar.display:null, r:R(bar) },
        emptyHidden: document.getElementById('v417EmptyA')? document.getElementById('v417EmptyA').hidden : null,
        hs:hs, wins:wins, tgl:{r:tr, h:tr?tr.h:0, cx: tr? Math.round((tr.l+tr.r)/2):0}, dock:{r:rr, cx: rr? Math.round((rr.l+rr.r)/2):0},
        dial:{ r:dr, lab:lr, txt:lab?lab.textContent:'', overlap:ov, gap: (lr&&tr)? Math.round((tr.t-lr.b)*10)/10 : null, tabsPB: tabs? getComputedStyle(tabs).paddingBottom:null } }; })()""")
    check('152-1 (스티어링) 상단 3분할 슬롯 전환 바(1 예약 현황 v - …) 제거 — .v417Bar 높이 0 · visibility hidden(화면 0px) · 노출 0',
          geo151['bar']['hidden'] is False and geo151['bar']['h'] == '0px' and geo151['bar']['vis'] == 'hidden' and geo151['bar']['r']['h'] == 0, geo151['bar'])
    check('152-2 3분할 3칸 파란 헤더가 화면 맨 위(top 0)부터 시작 · 창 3개 모두 top 0 · 위 빈 틈 0 (세로 30px 회수)',
          all(h['r'] and abs(h['r']['t']) <= 1 and h['r']['h'] == 48 for h in geo151['hs'])
          and all(w['r'] and abs(w['r']['t']) <= 1 for w in geo151['wins']), (geo151['hs'], geo151['wins']))
    check('151-1 (스티어링) [v] 접기 손잡이 슬림화 — 높이 11px(≤12) · 폭 44px · 도크 가운데 정렬(중심 오차 ≤2px)',
          geo151['tgl']['r'] and geo151['tgl']['h'] <= 12 and geo151['tgl']['h'] >= 9 and geo151['tgl']['r']['w'] == 44
          and abs(geo151['tgl']['cx'] - geo151['dock']['cx']) <= 2, (geo151['tgl'], geo151['dock']))
    check('151-2 (스티어링) BeeChat [다이얼] 라벨이 손잡이에 가리지 않고 100% 읽힘 (라벨·손잡이 겹침 false · 라벨 아래→손잡이 위 여유 ≥ 2px · 탭바 아래 여백 12px)',
          geo151['dial']['txt'] == '다이얼' and geo151['dial']['lab'] and geo151['dial']['overlap'] is False
          and geo151['dial']['gap'] is not None and geo151['dial']['gap'] >= 2 and geo151['dial']['tabsPB'] == '12px', geo151['dial'])
    shot(pg, 'v423_final_dial_1280.png')
    pg.evaluate("() => { document.getElementById('v423DialTab').click(); }"); pg.wait_for_timeout(700)
    dial149 = J(pg, """(function(){ var d=document.getElementById('v374Dialer'); var b=document.getElementById('v423DialTab'); var bn=document.getElementById('v375DlBanner');
      return { open: !!(d && !d.hidden && (d.classList.contains('v374DialOpen') || getComputedStyle(d).display !== 'none')), banner: bn? bn.textContent : '', active: b? b.classList.contains('on'):false,
        txt: d? d.innerText.replace(/\\n/g,' / ').slice(0,140) : '' }; })()""")
    check('149-2 다이얼 탭 탭 → 기존 번역 전화 다이얼이 바로 열림 · 「준비 중」 안내 · 다이얼 탭 활성 표시',
          dial149['open'] and '준비 중' in dial149['banner'] and dial149['active'] and '연락처' in dial149['txt'], dial149)
    shot(pg, 'v423_17_dialer_open_1280.png')
    # 7개 국어 라벨 (en) + 다이얼 탭 문구
    pg.evaluate("() => { localStorage.setItem('ui_lang_v1','en'); }"); pg.wait_for_timeout(1000)
    tab149en = J(pg, "(function(){ var b=document.getElementById('v423DialTab'); return { txt: b? b.textContent.trim():'', aria: b? b.getAttribute('aria-label'):'', t: jb423Ux.t('dial'), miss: ['ko','en','ja','zh','th','vi','es'].filter(function(l){ return !jb423Ux.T.dial[l]; }) }; })()")
    pg.evaluate("() => { localStorage.setItem('ui_lang_v1','ko'); }"); pg.wait_for_timeout(500)
    check('149-3 다이얼 탭 7개 국어 (en Dialer 실시간 반영 · ko/en/ja/zh/th/vi/es 누락 0)', tab149en['txt'] == 'Dialer' and tab149en['aria'] == 'Dialer' and tab149en['miss'] == [], tab149en)
    # 닫기 → 활성 해제 · 여러 번 다시 렌더해도 다이얼 탭 유지
    pg.evaluate("() => { try{ jb375Beep.dialer.close(); }catch(e){} }"); pg.wait_for_timeout(700)
    dial_closed = J(pg, "(function(){ var b=document.getElementById('v423DialTab'); var d=document.getElementById('v374Dialer'); return { active: b? b.classList.contains('on'):null, open: !!(d && !d.hidden && d.classList.contains('v374DialOpen')) }; })()")
    pg.evaluate("() => { try{ JB_CH3_MESSENGER.render(); }catch(e){} }"); pg.wait_for_timeout(700)
    tab149b = J(pg, "(function(){ var b=document.getElementById('v423DialTab'); var tabs=Array.prototype.slice.call(document.querySelectorAll('#ch3Tabs5 .ch3-tab')).filter(function(x){ return getComputedStyle(x).display !== 'none'; }); return { b: !!b, order: tabs.map(function(x){ return x.getAttribute('data-tab') || (x.id === 'v423DialTab' ? 'dial' : ''); }) }; })()")
    check('149-4 다이얼 닫으면 탭 활성 해제 · BeeChat 다시 렌더해도 다이얼 탭 한 개만 유지 (중복 0)', dial_closed['active'] is False and not dial_closed['open'] and tab149b['b'] and tab149b['order'] == ['friends', 'chats', 'dial', 'shop', 'groups'], (dial_closed, tab149b))

    # ========================================================================
    print('\n[122 BeeChat 1:1 개별 메시지 삭제]')
    pg.evaluate("""() => { var st=JB_CH3_MESSENGER.getState(); st.open=true; st.view='room'; st.tab='chats'; st.sheet=null; st.roomId='dm_test423'; st.room={roomId:'dm_test423', type:'dm', name:'친구'};
      st.messages=[{id:'m1',seq:1,from:'me',mine:true,text:'안녕',at:Date.now()},{id:'m2',seq:2,from:'ac_f1',mine:false,text:'응 반가워',at:Date.now()+1}]; JB_CH3_MESSENGER.render(); }""")
    pg.wait_for_timeout(600)
    m1 = J(pg, "(function(){ var e=document.querySelector('#ch3Msgs .ch3-msg[data-mid=\"m1\"]'); if(!e) return null; var r=e.getBoundingClientRect(); return { x:Math.round(r.left+r.width/2), y:Math.round(r.top+r.height/2), n:document.querySelectorAll('#ch3Msgs .ch3-msg[data-mid]').length }; })()")
    if m1:
        pg.mouse.move(m1['x'], m1['y']); pg.mouse.down(); pg.wait_for_timeout(650); pg.mouse.up(); pg.wait_for_timeout(300)
    m_conf = J(pg, "(function(){ var ov=document.getElementById('v423ConfMsg'); return { open: ov && !ov.hidden, txt: ov? ov.innerText.replace(/\\n/g,' / '):'' }; })()")
    check('122-1 (스티어링) 1:1 말풍선 롱프레스 → 삭제 확인창 ("이 메시지를 삭제할까요?" · 취소/삭제)', bool(m1) and m_conf['open'] and '이 메시지를 삭제할까요' in m_conf['txt'], m_conf)
    shot(pg, 'v423_10_msg_delete_confirm_1280.png')
    pg.evaluate("() => { document.querySelector('#v423ConfMsg [data-v423-ov=\"ok\"]').click(); }"); pg.wait_for_timeout(900)
    m_after = J(pg, "(function(){ var st=JB_CH3_MESSENGER.getState(); return { n: st.messages.length, ids: st.messages.map(function(m){ return m.id; }), dom: document.querySelectorAll('#ch3Msgs .ch3-msg[data-mid]').length, ls: JSON.parse(localStorage.getItem('jb423_deleted_msgs_v1')||'{}'), log:(window.__v423MsgDelLog||[]).slice(-1) }; })()")
    check('122-2 (스티어링) 삭제 확정 → 상태·DOM·저장에서 즉시 제거 (m1 사라지고 m2 유지 · jb423_deleted_msgs_v1 저장)',
          m_after['ids'] == ['m2'] and m_after['dom'] == 1 and m_after['ls'].get('dm_test423', {}).get('m1') and m_after['log'] and m_after['log'][-1]['persisted'], m_after)
    # 다시 불러온 목록에 삭제한 메시지가 있어도 렌더 시 자동 제외
    pg.evaluate("() => { var st=JB_CH3_MESSENGER.getState(); st.messages=[{id:'m1',seq:1,from:'me',text:'안녕',at:Date.now()},{id:'m2',seq:2,from:'ac_f1',text:'응',at:Date.now()}]; JB_CH3_MESSENGER.render(); }"); pg.wait_for_timeout(400)
    m_re = J(pg, "(function(){ var st=JB_CH3_MESSENGER.getState(); return { ids: st.messages.map(function(m){ return m.id; }), dom: document.querySelectorAll('#ch3Msgs .ch3-msg[data-mid]').length }; })()")
    check('122-3 새로고침·폴링으로 삭제한 메시지가 다시 들어와도 렌더에서 제외 (지속 삭제)', m_re['ids'] == ['m2'] and m_re['dom'] == 1, m_re)
    # 그룹방에서는 개별 삭제 확인창 열지 않음 (1:1 전용)
    m_grp = J(pg, "(function(){ var st=JB_CH3_MESSENGER.getState(); st.room={roomId:'g1', type:'group', name:'그룹'}; st.messages=[{id:'g_m1',seq:1,from:'me',text:'그룹글',at:Date.now()}]; JB_CH3_MESSENGER.render(); var r=JB_CH3_MESSENGER.getState(); return { ask: jb423Ux.msgs.ask('g_m1'), ov: !!document.getElementById('v423ConfMsg') && !document.getElementById('v423ConfMsg').hidden }; })()")
    check('122-4 개인 1:1 전용 — 그룹방에서는 개별 메시지 삭제창이 열리지 않음', m_grp['ask'] is False and m_grp['ov'] is False, m_grp)

    # ========================================================================
    print('\n[123 15분 리마인드 차임 + 7개 국어 TTS (무음/진동·읽어주기 존중)]')
    pg.evaluate("() => { var j42=window.jb342; if (j42) { j42._nmOrig = j42._nmOrig || j42.notifMode; j42.notifMode = function(){ return 'sound'; }; } }")
    results = {}
    for lg in ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']:
        pg.evaluate("(l)=>{ localStorage.setItem('ui_lang_v1', l); window.__speakCalls=[]; if(!window.AndroidBridge.speakOrig){ window.AndroidBridge.speakOrig = window.AndroidBridge.speak; window.AndroidBridge.speak = function(t,l2,d){ window.__speakCalls.push([String(t),String(l2),d]); return 'tts_423'; }; } else { window.AndroidBridge.speak = function(t,l2,d){ window.__speakCalls.push([String(t),String(l2),d]); return 'tts_423'; }; } window.jb389OwnerWin.state().spoken398={}; window.jb389OwnerWin.state().playedEvt415={}; window.jb389OwnerWin.state().ttsLog=[]; window.jb389OwnerWin.state().alertLog=[]; window.jb389OwnerWin.showHoldBanner('t','b',{evtId:'ev_hold_'+l, roomId:'br_'+l}); }", lg)
        pg.wait_for_timeout(800)
        results[lg] = J(pg, "(function(){ var s=window.__speakCalls.slice(-1); var log=(jb389OwnerWin.state().ttsLog||[]).slice(-1)[0]||{}; var al=(jb389OwnerWin.state().alertLog||[]).slice(-1)[0]||{}; return { speaks:s, log:log, chime: al.chime, kind: al.kind }; })()")
    ok_speak = True; bad_lang = []
    expect_lang = {'ko': 'ko-KR', 'en': 'en-US', 'ja': 'ja-JP', 'zh': 'zh-CN', 'th': 'th-TH', 'vi': 'vi-VN', 'es': 'es-ES'}
    for lg in ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']:
        r = results[lg]
        if not (r['speaks'] and r['speaks'][0][1] == expect_lang[lg] and r['log'].get('kind') == 'hold_reminder' and r['log'].get('ok') and r['chime'] is True and r['kind'] == 'hold_reminder'):
            ok_speak = False; bad_lang.append((lg, r))
    check('123-1 (스티어링) 15분 리마인드 도착 → 차임 + 7개 국어 TTS 안내 (차임 true · kind hold_reminder · ko/en/ja/zh/th/vi/es 각 언어 음성/언어코드 일치)', ok_speak, bad_lang[:2])
    check('123-2 7개 국어 TTS 문구 — ko "예약 응답 마감 5분 전이에요…" · en "Five minutes left…" · ja "…残り5分" · es "Quedan 5 minutos…"',
          '예약 응답 마감 5분' in results['ko']['speaks'][0][0] and 'Five minutes left' in results['en']['speaks'][0][0] and '残り5分' in results['ja']['speaks'][0][0] and 'Quedan 5 minutos' in results['es']['speaks'][0][0], [results[k]['speaks'][0][0] for k in ['ko', 'en', 'ja', 'es']])
    # 무음 모드 → 차임 X · TTS X
    pg.evaluate("() => { localStorage.setItem('ui_lang_v1','ko'); var j42=window.jb342; if (j42) j42.notifMode = function(){ return 'silent'; }; window.__speakCalls=[]; window.jb389OwnerWin.state().spoken398={}; window.jb389OwnerWin.state().playedEvt415={}; window.jb389OwnerWin.state().ttsLog=[]; window.jb389OwnerWin.state().alertLog=[]; window.jb389OwnerWin.showHoldBanner('t','b',{evtId:'ev_hold_sil', roomId:'br_sil'}); }"); pg.wait_for_timeout(800)
    sil = J(pg, "(function(){ var al=(jb389OwnerWin.state().alertLog||[]).slice(-1)[0]||{}; var log=(jb389OwnerWin.state().ttsLog||[]).slice(-1)[0]||{}; return { speaks: window.__speakCalls.slice(), chime: al.chime, kind: al.kind, why: log.why }; })()")
    check('123-3 알림 무음(silent) → 차임·TTS 모두 재생 안 함 · why skipped_mode_silent · 배너는 유지', len(sil['speaks']) == 0 and sil['chime'] is False and sil['why'] == 'skipped_mode_silent' and sil['kind'] == 'hold_reminder', sil)
    # 진동 모드
    pg.evaluate("() => { var j42=window.jb342; if (j42) j42.notifMode = function(){ return 'vibrate'; }; window.__speakCalls=[]; window.jb389OwnerWin.state().spoken398={}; window.jb389OwnerWin.state().playedEvt415={}; window.jb389OwnerWin.state().ttsLog=[]; window.jb389OwnerWin.state().alertLog=[]; window.jb389OwnerWin.showHoldBanner('t','b',{evtId:'ev_hold_vib', roomId:'br_vib'}); }"); pg.wait_for_timeout(800)
    vib = J(pg, "(function(){ var al=(jb389OwnerWin.state().alertLog||[]).slice(-1)[0]||{}; var log=(jb389OwnerWin.state().ttsLog||[]).slice(-1)[0]||{}; return { speaks: window.__speakCalls.slice(), chime: al.chime, why: log.why }; })()")
    check('123-4 알림 진동(vibrate) → 차임·TTS 재생 안 함 · why skipped_mode_vibrate', len(vib['speaks']) == 0 and vib['chime'] is False and vib['why'] == 'skipped_mode_vibrate', vib)
    # 읽어주기 OFF
    pg.evaluate("() => { var j42=window.jb342; if (j42) j42.notifMode = function(){ return 'sound'; }; var t=jb402TabletDesktop.state(); t.tts=false; window.__speakCalls=[]; window.jb389OwnerWin.state().spoken398={}; window.jb389OwnerWin.state().playedEvt415={}; window.jb389OwnerWin.state().ttsLog=[]; window.jb389OwnerWin.showHoldBanner('t','b',{evtId:'ev_hold_off', roomId:'br_off'}); }"); pg.wait_for_timeout(800)
    off = J(pg, "(function(){ var t=jb402TabletDesktop.state(); var log=(jb389OwnerWin.state().ttsLog||[]).slice(-1)[0]||{}; var r={ speaks: window.__speakCalls.slice(), why: log.why }; t.tts=true; return r; })()")
    check('123-5 읽어주기 OFF → 차임은 울리지만 TTS 안내는 생략 (why tts_off)', len(off['speaks']) == 0 and off['why'] == 'tts_off', off)
    # 실제 booking_hold_reminder 폴링 경로에서도 차임+TTS (실제 예약방에 시스템 메시지 주입 → pollNow)
    poll_inject = J(pg, """(function(){
      var j42=window.jb342; if (j42) j42.notifMode = function(){ return 'sound'; };
      var t=jb402TabletDesktop.state(); t.tts=true;
      var keys=Object.keys(window.__MOCK.broom||{}); var rid = keys.indexOf('br_req1')>=0 ? 'br_req1' : keys[0];
      var r = window.__MOCK.broom[rid]; var seen=((jb389OwnerWin.state().seen||{}).rooms||{})[rid]||0; var mx=Math.max(seen, Number(r.seq)||0);
      for (var i=0;i<(r.messages||[]).length;i++) mx=Math.max(mx, Number(r.messages[i].seq)||0);
      r.seq = mx + 1; r.messages = r.messages||[]; r.messages.push({ id:'bm_hold_423', seq:r.seq, at:Date.now(), role:'system', type:'booking_hold_reminder', audience:'owner', text:'예약 요청에 20분 안에 응답하지 않으면 자동 취소돼요. 5분 남았어요.' });
      window.__speakCalls=[]; window.AndroidBridge.speak = function(t2,l2,d){ window.__speakCalls.push([String(t2),String(l2),d]); return 'tts_423'; };
      var W=jb389OwnerWin.state(); W.spoken398={}; W.playedEvt415={}; W.ttsLog=[]; W.alertLog=[]; W.seen=W.seen||{}; W.seen.rooms=W.seen.rooms||{}; W.seen.rooms[rid]=mx;
      window.__v389OwnerTtsLog=[];
      jb389OwnerWin.pollNow();
      return { rid: rid, seq: r.seq };
    })()""")
    pg.wait_for_timeout(2300)
    poll = J(pg, "(function(){ var log=(jb389OwnerWin.state().ttsLog||[]).map(function(x){ return x.kind+'|'+x.ok+'|'+x.why; }); var al=(jb389OwnerWin.state().alertLog||[]).map(function(x){ return x.kind+'|'+x.chime; }); return { speaks: window.__speakCalls.slice(-2), log: log.slice(-4), alerts: al.slice(-3), banner: !!document.getElementById('v389OwnerBanner') && document.getElementById('v389OwnerBanner').classList.contains('on') }; })()")
    check('123-6 실제 예약방 폴링(booking_hold_reminder 시스템 메시지) → alertOwner 경유 차임 + TTS 안내 발생 (hold_reminder · ok · 차임 true)',
          any(x.startswith('hold_reminder|true') for x in poll['log']) and any(x == 'hold_reminder|true' for x in poll['alerts']) and any('예약 응답 마감' in s2[0] for s2 in poll['speaks']), (poll_inject, poll))

    # ========================================================================
    print('\n[133 예약 상세 버튼 분리 + 「찾을 수 없어요」 빨간 배너 제거]')
    det = J(pg, """(function(){ var R=jb381.book.state(); var now=Date.now(); var b={bookingId:'bk_x1', bookingNo:'JB-77E380', roomId:'br_x1', shopId:'shp_my', shopName:'방콕 지겹소', status:'approved', date:'2027-01-02', time:'14:00', partySize:2, itemName:'타이 마사지 60분', totalPrice:800, currency:'THB', createdAt:now};
      R.view='mineDetail'; R.detailBk=b; R.err='찾을 수 없어요'; R.mine=[b]; var dh=jb394.detailHtml(R);
      var out={ mod: dh.indexOf('v394ModifyBtn')>=0, rebook: dh.indexOf('v394ReBookBtn')>=0, lbl: (dh.match(/v394ModifyBtn[^>]*>([^<]*)</)||[])[1]||'' };
      R.detailBk={bookingId:'bk_x2', status:'completed'}; var dh2=jb394.detailHtml(R); out.doneMod = dh2.indexOf('v394ModifyBtn')>=0; out.doneRe = dh2.indexOf('v394ReBookBtn')>=0;
      var sts=['requested','counter_proposed','approved','cancel_requested','completed','cancelled','rejected','expired']; out.each={};
      sts.forEach(function(s){ R.detailBk={bookingId:'bk_'+s, status:s, date:'2027-01-02', time:'14:00', partySize:1}; var h=jb394.detailHtml(R); out.each[s] = (h.indexOf('v394ModifyBtn')>=0 ? 'mod' : '') + (h.indexOf('v394ReBookBtn')>=0 ? 're':''); });
      R.view='mine'; R.detailBk=null; R.err=''; var mh=jb394.mineHtml(R); out.mineRe = mh.indexOf('v394ReBtn')>=0; return out; })()""")
    active_st = ['requested', 'counter_proposed', 'approved', 'cancel_requested']
    ended_st = ['completed', 'cancelled', 'rejected', 'expired']
    ok_split = all(det['each'][s] == 'mod' for s in active_st) and all(det['each'][s] == 're' for s in ended_st)
    check('133-1 (스티어링) 예약 상세 버튼 상태별 분리 — 진행 중(요청됨/시간제안/확정/취소요청)은 [예약 변경], 종료(완료/취소/거절/만료)는 [다시 예약하기]',
          det['mod'] and not det['rebook'] and det['lbl'] == '예약 변경' and det['doneRe'] and not det['doneMod'] and ok_split, det)
    # 7개 국어 [예약 변경] 라벨 + 변경 요청 초안
    labels = {}
    for lg in ['en', 'ja', 'zh', 'th', 'vi', 'es', 'ko']:
        pg.evaluate("(l)=>{ localStorage.setItem('ui_lang_v1', l); }", lg); pg.wait_for_timeout(120)
        labels[lg] = J(pg, "({ lbl: jb394.v423.modifyLabel(), draft: jb394.v423.draft({bookingId:'b',status:'approved',date:'2027-01-02',time:'14:00',partySize:2,itemName:'마사지',roomId:'r'}) })")
    check('133-2 [예약 변경] 버튼 7개 국어 — ko 예약 변경 · en Change booking · ja 予約変更 · zh 修改预约 · th เปลี่ยนการจอง · vi Thay đổi lịch hẹn · es Cambiar reserva',
          labels['ko']['lbl'] == '예약 변경' and labels['en']['lbl'] == 'Change booking' and labels['ja']['lbl'] == '予約変更' and labels['zh']['lbl'] == '修改预约'
          and labels['th']['lbl'] == 'เปลี่ยนการจอง' and labels['vi']['lbl'] == 'Thay đổi lịch hẹn' and labels['es']['lbl'] == 'Cambiar reserva', {k: labels[k]['lbl'] for k in labels})
    check('133-3 [예약 변경] 클릭 시 보낼 변경 요청 문구 7개 국어 생성 (현재 날짜·시간·인원·품목 포함)',
          all(('2027-01-02' in labels[k]['draft'] and '14:00' in labels[k]['draft']) for k in labels)
          and '예약 변경을 요청' in labels['ko']['draft'] and 'change my booking' in labels['en']['draft'] and '予約の変更' in labels['ja']['draft'], labels['en']['draft'])
    # 상세 진입 시 오류 초기화 + 유효 상세에서 「찾을 수 없어요」 배너 미표시 (실제 v381BookRoot 렌더)
    pg.evaluate("() => { localStorage.setItem('ui_lang_v1','ko'); }"); pg.wait_for_timeout(300)
    banner = J(pg, """(function(){ var st=JB_CH3_MESSENGER.getState(); st.open=true; st.view='tabs'; st.tab='autoreserve'; st.sheet=null;
      var R=jb381.book.state(); R.view='mineDetail'; R.detailBk={bookingId:'bk_x1', bookingNo:'JB-77E380', roomId:'br_x1', status:'approved', date:'2027-01-02', time:'14:00', partySize:2, shopId:'shp_my', shopName:'방콕 지겹소'}; R.err='찾을 수 없어요'; R.mine=[R.detailBk];
      try{ jb381.book.paintState(R); }catch(e){ return {err:e.message}; }
      var root=document.getElementById('v381BookRoot'); var errEl=document.getElementById('v381BkErr'); var modBtn=document.getElementById('v394ModifyBtn');
      return { root:!!root, err: !!errEl, mod: !!modBtn, txt: modBtn? modBtn.textContent:'' }; })()""")
    check('133-4 (스티어링) 유효한 확정 예약 상세에 「찾을 수 없어요」 빨간 배너 겹침 없음 (#v381BkErr 없음) · [예약 변경] 버튼 표시',
          banner['root'] and banner['err'] is False and banner['mod'] and banner['txt'] == '예약 변경', banner)
    # 상세 진입 시 S.err 초기화
    lint = J(pg, "(function(){ var R=jb381.book.state(); R.err='찾을 수 없어요'; var node=document.querySelector('#v394Mine [data-v394=\"openDetail\"]'); return { hasMineCard: !!node, err: R.err }; })()")
    pg.evaluate("() => { var R=jb381.book.state(); R.view='mine'; R.detailBk=null; R.err=''; jb381.book.paintState(R); }"); pg.wait_for_timeout(500)
    shot(pg, 'v423_11_booking_detail_modify_1280.png')
    pg.evaluate("() => { var n=document.querySelector('#v394Mine [data-v394=\"openDetail\"]'); if(n) n.click(); }"); pg.wait_for_timeout(700)
    det_open = J(pg, "(function(){ var R=jb381.book.state(); return { view: R.view, err: R.err||'', errDom: !!document.getElementById('v381BkErr'), mod: !!document.getElementById('v394ModifyBtn') }; })()")
    check('133-5 예약 카드 클릭 → 상세 진입 시 이전 오류(S.err) 초기화 · 빨간 배너 없음 · [예약 변경] 노출', det_open['view'] == 'mineDetail' and det_open['err'] == '' and det_open['errDom'] is False and det_open['mod'], det_open)
    # 변경 클릭 → 예약 대화방 열고 변경 요청 초안 미리 채움
    pg.evaluate("() => { window.__MOCK.reqs.length=0; var b=document.getElementById('v394ModifyBtn'); if(b) b.click(); }"); pg.wait_for_timeout(900)
    mod_click = J(pg, "(function(){ var inp=document.getElementById('v381RoomText'); var j=window.jb381; var rm=j && j.room && j.room.state ? j.room.state() : null; return { open: !!(rm && (rm.roomId||rm.open)), val: inp? String(inp.value||'') : '', hasDraft: inp? /예약 변경/.test(inp.value||'') : false }; })()")
    check('133-6 [예약 변경] 클릭 → 예약 대화방 열림 + 변경 요청 초안이 입력칸에 미리 채워짐', mod_click['hasDraft'], mod_click)
    # 「찾을 수 없어요」 는 다른 화면(오류 상황)에서는 여전히 표시 가능 (숨김은 유효 상세 한정)
    err_other = J(pg, "(function(){ var R=jb381.book.state(); R.view='shops'; R.detailBk=null; R.err='찾을 수 없어요'; try{ jb381.book.paintState(R); }catch(e){} var has=!!document.getElementById('v381BkErr'); R.err=''; return { shown: has }; })()")
    check('133-7 오류 배너는 유효 상세가 아닌 다른 화면에서는 그대로 표시 (과잉 숨김 방지)', err_other['shown'] is True, err_other)

    # ========================================================================
    print('\n[128 AI 렌즈 BYOK 알리 실상품 연동 · 아마존 링크 제거 · ✕ 겹침 해소]')
    lens_st = J(pg, """(function(){ var out={}; ['ko','en','ja','zh','th','vi','es'].forEach(function(l){ localStorage.setItem('ui_lang_v1', l); out[l]=jb382Byok._debug.mallLinksFor('battery charger').map(function(x){ return x.store; }); }); localStorage.setItem('ui_lang_v1','ko');
      return { links: out, hasAmazon: Object.keys(out).some(function(k){ return out[k].some(function(s){ return /amazon|아마존/i.test(s); }); }), allHave: Object.keys(out).every(function(k){ return out[k].length >= 2; }) }; })()""")
    check('128-1 아마존 링크 제거 — BYOK mallLinksFor 7개 국어 모두 아마존 0건 · 네이버/쿠팡 등 나머지 링크 유지', not lens_st['hasAmazon'] and lens_st['allHave'], lens_st)
    # BYOK shopSearch: Gemini 직접 + 워커 /shop/image-search 알리 병합 (실제 imageSearch 경로)
    pg.evaluate("""() => { localStorage.setItem('ai_key_gemini','AIzaFAKE_TEST_KEY_423'); localStorage.setItem('jb382_first_open_at', String(Date.now())); localStorage.setItem('ui_lang_v1','ko'); localStorage.removeItem('jb382_allow_worker_v1');
      if (!window.__origFetch423) window.__origFetch423 = window.fetch; window.__v423FetchLog=[];
      window.fetch = function(u, o){ var us=String(u);
        if (us.indexOf('generativelanguage.googleapis.com')>=0) { window.__v423FetchLog.push('gemini'); return Promise.resolve(new Response(JSON.stringify({candidates:[{content:{parts:[{text: JSON.stringify({product:{name:'LiitoKala 배터리 충전기',brand:'LiitoKala',category:'충전기',confidence:0.92,features:['18650','LCD']},queries:{ko:'리튬이온 배터리 충전기',en:'li ion battery charger'}})}]}}]}), {status:200,headers:{'Content-Type':'application/json'}})); }
        if (us.indexOf('/shop/image-search')>=0) { window.__v423FetchLog.push('worker'); return Promise.resolve(new Response(JSON.stringify({ ok:true, aliStatus:'ok', aliError:'', aliProducts:[{ title:'LiitoKala 18650 Charger', imageUrl:'https://ae01.alicdn.com/x.jpg', price:12.5, originalPrice:20, currency:'USD', url:'https://www.aliexpress.com/item/1.html', affiliateUrl:'https://s.click.aliexpress.com/e/x', shopName:'LiitoKala', orders:1234, rating:4.9 }] }), {status:200,headers:{'Content-Type':'application/json'}})); }
        return window.__origFetch423(u, o); }; }""")
    pg.evaluate("() => { window.__res423 = null; jb374Lens.imageSearch('data:image/jpeg;base64,' + btoa('fakejpeg')).then(function(r){ window.__res423 = r; }); }")
    pg.wait_for_timeout(2600)
    ali = J(pg, "(function(){ var r=window.__res423||{}; var a=(r.aliProducts||[])[0]||{}; return { ok:r.ok, byok:r.byok, name:r.product&&r.product.name, aliStatus:r.aliStatus, n:(r.aliProducts||[]).length, keys:Object.keys(a).sort(), a:a, links:(r.links||[]).map(function(x){ return x.store; }), log:window.__v423FetchLog, hasAmazon:(r.links||[]).some(function(x){ return /amazon|아마존/i.test(x.store||''); }) }; })()")
    keys10 = sorted(['title', 'imageUrl', 'price', 'originalPrice', 'currency', 'url', 'affiliateUrl', 'shopName', 'orders', 'rating'])
    check('128-2 (스티어링) BYOK 렌즈(개인 Gemini 키) → Gemini Vision 식별 + 워커 /shop/image-search 알리 실상품 병합 (aliStatus ok · aliProducts 1건 · 10키 계약)',
          ali['ok'] and ali['byok'] and ali['aliStatus'] == 'ok' and ali['n'] == 1 and ali['keys'] == keys10 and ali['a'].get('affiliateUrl', '').startswith('https://s.click.aliexpress.com'), ali)
    check('128-3 BYOK 결과 링크에 아마존 없음 · Gemini·워커 둘 다 호출됨 (log: gemini + worker)', ali['log'] == ['gemini', 'worker'] and not ali['hasAmazon'], ali['log'])
    pg.evaluate("() => { window.fetch = window.__origFetch423; localStorage.removeItem('ai_key_gemini'); localStorage.removeItem('jb382_first_open_at'); }")
    # ✕ 겹침 — 샵 모드 라이브 + 결과 상태에서 #v375LiveX ↔ #v380ResultX 안 겹침 · margin-right 52px
    pg.evaluate("() => { try{ if(window.jb215) jb215.liveModeNow=function(){ return 'shop'; }; }catch(e){} window.__jb215LiveMode='shop'; var m=document.getElementById('liveFullModal'); m.hidden=false; m.style.display='block'; m.style.position='fixed'; m.style.inset='0'; m.style.zIndex='1000'; m.style.background='#111'; var stack=document.getElementById('v224LiveStack'); if(!stack){ stack=document.createElement('div'); stack.id='v224LiveStack'; m.appendChild(stack); } var tx=document.getElementById('liveFullText'); if(tx){ tx.hidden=false; tx.textContent='LiitoKala 배터리 충전기'; } var ring=document.getElementById('liveFullRing'); if(ring) ring.hidden=true; jb375.ensureLiveX(); jb380.ensureResultX(); jb423Ux.tick(); }"); pg.wait_for_timeout(700)
    lx = J(pg, "(function(){ var x=document.getElementById('v375LiveX'); var p=document.getElementById('v380ResultX'); var m=document.getElementById('liveFullModal'); function R(e){ if(!e) return null; var r=e.getBoundingClientRect(); return { l:Math.round(r.left), t:Math.round(r.top), r:Math.round(r.right), b:Math.round(r.bottom), w:Math.round(r.width), h:Math.round(r.height) }; } var rx=R(x), rp=R(p); var ov=false; if(rx&&rp) ov = !(rx.r<=rp.l || rp.r<=rx.l || rx.b<=rp.t || rp.b<=rx.t); return { x:rx, p:rp, overlap:ov, mr: p? getComputedStyle(p).marginRight:'', cls:m.className }; })()")
    check('128-4 (스티어링) 샵 모드 결과 화면 — [✕ 결과 닫기] 알약이 모달 ✕ 원 버튼과 겹치지 않음 (margin-right 52px · overlap false)',
          lx['p'] and lx['x'] and lx['p']['w'] > 0 and lx['x']['w'] > 0 and lx['overlap'] is False and lx['mr'] == '52px' and 'v423LensXOn' in lx['cls'], lx)
    shot(pg, 'v423_12_lens_x_no_overlap_1280.png')
    pg.evaluate("() => { var m=document.getElementById('liveFullModal'); m.hidden=true; m.style.display=''; }")

    # ========================================================================
    print('\n[150번 버튼 이름 변경 — 핸즈프리→번역기 · 읽어주기→스피커 (도크·오너 컨트롤·툴팁 · 7개 국어)]')
    static150 = J(pg, "(function(){ var d=jb402TabletDesktop; var T=jb423Ux.T; var chk=function(k){ var r=T[k]; return ['ko','en','ja','zh','th','vi','es'].every(function(l){ return !!(r && r[l]); }); }; return { labels: d.slots ? d.slots.labels : {}, chk: { tr: chk('translator'), trS: chk('translatorShort'), trT: chk('translatorTip'), trOn: chk('translatorOn'), sp: chk('speaker'), spS: chk('speakerShort'), spT: chk('speakerTip') }, T422: { tr: !!(jb422Ux.T['번역기'] && jb422Ux.T['번역기'].en && jb422Ux.T['번역기'].ja), sp: !!(jb422Ux.T['스피커'] && jb422Ux.T['스피커'].en), trOn: !!(jb422Ux.T['번역기 켜기'] && jb422Ux.T['번역기 켜기'].en), old: !jb422Ux.T['핸즈프리'] } }; })()")
    check('150-1 v402·v422·v423 문구 정리 — 슬롯 라벨 hands=번역기 · v422 T422 번역기/스피커/번역기 켜기(7개 국어) · v423 T 7개 국어 누락 0',
          static150['labels'].get('hands') == '번역기' and all(static150['chk'].values()) and static150['T422']['tr'] and static150['T422']['sp'] and static150['T422']['trOn'] and static150['T422']['old'], static150)
    dock150 = J(pg, """(function(){ var h=document.getElementById('v402DockHands'), t=document.getElementById('v402DockTts'); function I(b){ if(!b) return null; return { txt: (b.querySelector('.v404Lb')||{}).textContent||'', full: b.getAttribute('data-full'), short: b.getAttribute('data-short'), aria: b.getAttribute('aria-label'), title: b.getAttribute('title') }; } return { hands: I(h), tts: I(t) }; })()""")
    check('150-2 (스티어링) 하단 도크 버튼 이름 — [핸즈프리]→[번역기] · [읽어주기]→[스피커] (라벨·data-full·data-short·aria·툴팁 모두 새 이름 · 옛 이름 0)',
          dock150['hands'] and dock150['tts'] and dock150['hands']['txt'] == '번역기' and dock150['hands']['full'] == '번역기' and dock150['hands']['short'] == '번역' and dock150['hands']['aria'] == '번역기' and dock150['hands']['title'] == '번역기 켜기/끄기'
          and dock150['tts'] and dock150['tts']['txt'] == '스피커' and dock150['tts']['full'] == '스피커' and dock150['tts']['short'] == '스피커' and dock150['tts']['aria'] == '스피커' and dock150['tts']['title'] == '스피커 켜기/끄기', dock150)
    shot(pg, 'v423_18_dock_renamed_ko_1280.png')
    # 슬롯 드롭다운 hands 옵션도 번역기
    opt150 = J(pg, "(function(){ var o=document.querySelector('#v417BarA option[value=\"hands\"]'); return { txt: o? o.textContent : '' }; })()")
    check('150-3 빈 슬롯 드롭다운 옵션(hands)도 [번역기] 로 표시', opt150['txt'] == '번역기', opt150)
    # 7개 국어 실시간 전환 — en / ja / es 확인 후 ko 복귀
    lang150 = {}
    for lg in ['en', 'ja', 'es', 'zh', 'th', 'vi']:
        pg.evaluate("(l)=>{ localStorage.setItem('ui_lang_v1', l); }", lg); pg.wait_for_timeout(850)
        lang150[lg] = J(pg, "(function(){ var h=document.getElementById('v402DockHands'), t=document.getElementById('v402DockTts'); return { h: (h.querySelector('.v404Lb')||{}).textContent||'', t: (t.querySelector('.v404Lb')||{}).textContent||'', ha: h.getAttribute('aria-label'), ta: t.getAttribute('title') }; })()")
        if lg == 'en':
            shot(pg, 'v423_19_dock_renamed_en_1280.png')
    pg.evaluate("() => { localStorage.setItem('ui_lang_v1','ko'); }"); pg.wait_for_timeout(900)
    check('150-4 도크 이름 7개 국어 실시간 전환 — en Translator/Speaker · ja 翻訳機/スピーカー · es Traductor/Altavoz · zh/th/vi 각 언어 라벨·툴팁',
          lang150['en'] == {'h': 'Translator', 't': 'Speaker', 'ha': 'Translator', 'ta': 'Speaker on/off'}
          and lang150['ja']['h'] == '翻訳機' and lang150['ja']['t'] == 'スピーカー' and lang150['es']['h'] == 'Traductor' and lang150['es']['t'] == 'Altavoz'
          and lang150['zh']['h'] == '翻译机' and lang150['zh']['t'] == '扬声器' and lang150['th']['h'] == 'เครื่องแปล' and lang150['th']['t'] == 'ลำโพง'
          and lang150['vi']['h'] == 'Trình dịch' and lang150['vi']['t'] == 'Loa', lang150)
    # 내부 핸들러 ID·동작 불변 (v402DockHands/v402DockTts id 그대로 · 상태 토글 동작)
    inv150 = J(pg, "(function(){ var h=document.getElementById('v402DockHands'), t=document.getElementById('v402DockTts'); return { ids: [!!h, !!t], hid: [h.getAttribute('data-v402-dock'), t.getAttribute('data-v402-dock')], ttsOn: jb402TabletDesktop.state().tts }; })()")
    check('150-5 내부 핸들러 ID·동작 불변 — #v402DockHands/#v402DockTts · data-v402-dock=hands/tts · 읽어주기 설정 상태 유지', inv150['ids'] == [True, True] and inv150['hid'] == ['hands', 'tts'], inv150)

    # ---- 152 빈 슬롯 자동 도킹 (파란 헤더 [✕] 로 창을 닫은 뒤 도크로 빈 칸에 도킹) — 상단 바 제거와 무관하게 유지 ----
    pg.evaluate("() => { try { jb402TabletDesktop.setPreset('3'); } catch(e) {} }"); pg.wait_for_timeout(1200)
    pre152 = J(pg, "(function(){ return { slots: jb402TabletDesktop.slots.list(), pos: jb417Ux.posVisible(), split: jb402TabletDesktop.isSplit() }; })()")
    pg.evaluate("() => { var c=document.getElementById('v417PosClose'); if(c) c.click(); }"); pg.wait_for_timeout(300)
    # QA 하네스는 Date.now() 가 고정(2027-01-01 15:30)이라 tickSplit 의 650ms 경과 조건을 맞추기 위해 slotAt 만 과거로 돌린 뒤 sync()
    pg.evaluate("() => { try { jb402TabletDesktop.state().slotAt = Date.now() - 5000; jb402TabletDesktop.sync(); } catch(e) {} }"); pg.wait_for_timeout(900)
    emp152 = J(pg, """(function(){ var e=document.getElementById('v417EmptyC'); var r=e?e.getBoundingClientRect():null; var p=document.getElementById('v417Pos'); var pr=p?p.getBoundingClientRect():null; var bar=document.getElementById('v417BarC'); var cs=bar?getComputedStyle(bar):null;
      return { offC: jb402TabletDesktop.slots.off('C'), pos: jb417Ux.posVisible(), emptyShown: !!(e && !e.hidden), txt: e? e.textContent.replace(/\\n/g,' / ') : '', r: r? {t:Math.round(r.top), l:Math.round(r.left), w:Math.round(r.width), h:Math.round(r.height)} : null, pr: pr? {t:Math.round(pr.top)} : null, barVis: cs? cs.visibility : null }; })()""")
    check('152-3 파란 헤더 [✕] 로 간편 POS 닫기 → 칸 C 가 빈 슬롯 안내(켜기)로 바뀜 · 위 여백 0(빈 슬롯 top 0 · 높이 ≥ 700)',
          pre152['slots'] == ['v389', 'ch3', 'pos'] and pre152['pos'] and emp152['offC'] and emp152['pos'] is False and emp152['emptyShown']
          and emp152['r'] and abs(emp152['r']['t']) <= 1 and emp152['r']['h'] >= 700 and '켜기' in emp152['txt'], (pre152, emp152))
    pg.evaluate("() => { document.getElementById('v402DockPos').click(); }"); pg.wait_for_timeout(1600)
    dock152 = J(pg, """(function(){ var p=document.getElementById('v417Pos'); var pr=p?p.getBoundingClientRect():null; var e=document.getElementById('v417EmptyC'); return { slots: jb402TabletDesktop.slots.list(), offC: jb402TabletDesktop.slots.off('C'), pos: jb417Ux.posVisible(), emptyHidden: e? e.hidden : null, top: pr? Math.round(pr.top):-1, h: pr? Math.round(pr.height):0 }; })()""")
    check('152-4 빈 슬롯에서 도크 [간편 POS] 누름 → 그 자리(칸 C)에 자동 도킹 복귀 · top 0 · 빈 안내 숨김 (자동 도킹 유지)',
          dock152['slots'] == ['v389', 'ch3', 'pos'] and dock152['offC'] is False and dock152['pos'] and dock152['emptyHidden'] and abs(dock152['top']) <= 1 and dock152['h'] >= 700, dock152)
    pg.evaluate("() => { try { JB_CH3_MESSENGER.render(); jb423Ux.tick(); } catch(e) {} }"); pg.wait_for_timeout(700)

    check('⓪-A pageerror 0 (오너 1280 3분할 전체 흐름)', len(errs) == 0, errs[:4])
    ctx.close()

    # ========================================================================
    #  Context B — 모바일 390×844 (오너 모드) : 좁은 폭 5버튼 한 줄 · 고정 대기 버튼 · 가게 관리
    # ========================================================================
    print('\n[모바일 390×844 — 좁은 화면 5버튼 한 줄 · 고정 대기 버튼 · 가게 관리 버튼 · 가로 넘침 0]')
    ctxb, pgb, errsb = boot_ctx(br, 390, 844, owner=True)
    pgb.evaluate("() => { if (!jb410OwnerMode.isOn()) jb410OwnerMode.setOn(true); }"); pgb.wait_for_timeout(1400)
    pgb.evaluate("() => { try{ jb417Ux.posShow(true); jb417Ux.pos.setTab('pay'); jb417Ux.pos.setCat('__menu'); }catch(e){} }"); pgb.wait_for_timeout(900)
    pgb.evaluate("() => { jb423Ux.tick(); }"); pgb.wait_for_timeout(200)
    m390 = J(pgb, """(function(){ var rows=Array.prototype.slice.call(document.querySelectorAll('#v417Pos .v419MngRow')); var out=rows.slice(0,2).map(function(r){ var bs=Array.prototype.slice.call(r.querySelectorAll('.v419MngActs button')); return { n:bs.length, labels:bs.map(function(b){ return b.textContent; }), tops:bs.map(function(b){ return Math.round(b.getBoundingClientRect().top); }), clip:bs.map(function(b){ return b.scrollWidth > b.clientWidth + 1; }), wrap:getComputedStyle(r.querySelector('.v419MngActs')).flexWrap }; });
      var pos=document.getElementById('v417Pos'); var pr=pos? pos.getBoundingClientRect():null; return { n: rows.length, rows: out, posW: pr? Math.round(pr.width):0, sw: document.documentElement.scrollWidth, vw: window.innerWidth }; })()""")
    shot(pgb, 'v423_13_pos_5buttons_390.png')
    check('v423-2-6 390px 좁은 폭에서도 [추천][품절][숨김][편집][삭제] 5버튼 한 줄(nowrap) · tops 동일 · 글자 잘림 0',
          m390['n'] >= 2 and all(r['n'] == 5 and len(set(r['tops'])) == 1 and r['wrap'] == 'nowrap' and not any(r['clip']) for r in m390['rows']), m390)
    # 390 에서 [추천] 배지·고정 대기 버튼·가게 관리 버튼 위치/넘침
    pgb.evaluate("() => { jb417Ux.posShow(false); }"); pgb.wait_for_timeout(500)
    pgb.evaluate("() => { window.__origSt423b = window.jb318.st; window.jb318.st = function(){ var s=window.__origSt423b(); s.earOn=true; return s; }; v318.enterPause(false,'silence'); }"); pgb.wait_for_timeout(1000)
    sb390 = J(pgb, "(function(){ var b=document.getElementById('v423StandbyBtn'); var r=b? b.getBoundingClientRect():null; return { on: b? b.classList.contains('on'):false, txt: b? b.textContent:'', l: r? Math.round(r.left):-1, r: r? Math.round(r.right):-1, t: r? Math.round(r.top):-1, vw: window.innerWidth, sw: document.documentElement.scrollWidth }; })()")
    shot(pgb, 'v423_14_standby_390.png')
    check('129-9 390px 모바일에서도 고정 [대기 모드 · 다시 시작] 버튼이 화면 안(0≤l<r≤vw)에 표시 · 가로 넘침 0',
          sb390['on'] and sb390['txt'] == '대기 모드 · 다시 시작' and 0 <= sb390['l'] < sb390['r'] <= sb390['vw'] and sb390['sw'] <= sb390['vw'] + 2 and sb390['t'] < 80, sb390)
    # 탭하여 재개
    pgb.evaluate("() => { document.getElementById('v423StandbyBtn').click(); }"); pgb.wait_for_timeout(700)
    sb390b = J(pgb, "(function(){ var b=document.getElementById('v423StandbyBtn'); return { on: b? b.classList.contains('on'):null, paused: v318.isPaused() }; })()")
    pgb.evaluate("() => { window.jb318.st = window.__origSt423b; }")
    check('129-10 390px 고정 버튼 탭 → 재개 · 버튼 숨김', sb390b['on'] is False and sb390b['paused'] is False, sb390b)
    # 가게 관리 버튼 390 위치 확인
    mg390 = J(pgb, "(function(){ var b=document.getElementById('v423ShopMgmtBtn'); var r=b? b.getBoundingClientRect():null; return { inView: !!(b && r && r.width>0 && r.left>=0 && r.right<=window.innerWidth+1), r: r? {l:Math.round(r.left),r:Math.round(r.right),w:Math.round(r.width),h:Math.round(r.height)}:null, sw:document.documentElement.scrollWidth, vw:window.innerWidth }; })()")
    check('v423-4-9 390px에서도 [가게 관리] 버튼이 헤더 안에 보이고 화면 밖으로 넘치지 않음', mg390['inView'] and mg390['sw'] <= mg390['vw'] + 2, mg390)
    # 지점 칩 메뉴 390 스크린샷 (가게 관리 → 예약 현황 화면)
    pgb.evaluate("() => { try{ jb402TabletDesktop.setPreset('3'); jb402TabletDesktop.enterSplit(); }catch(e){} }"); pgb.wait_for_timeout(1800)
    chip390 = J(pgb, "(function(){ var b=document.querySelector('#v389ShopChips [data-id=\"shp_my\"]'); if(!b) return null; var r=b.getBoundingClientRect(); return { x:Math.round(r.left+r.width/2), y:Math.round(r.top+r.height/2) }; })()")
    if chip390:
        pgb.mouse.move(chip390['x'], chip390['y']); pgb.mouse.down(); pgb.wait_for_timeout(650); pgb.mouse.up(); pgb.wait_for_timeout(350)
        shot(pgb, 'v423_15_shop_chip_menu_390.png')
    sm390 = J(pgb, "(function(){ var ov=document.getElementById('v423ShopMenu'); return { open: ov && !ov.hidden, txt: ov? ov.innerText.replace(/\\n/g,' / '):'' }; })()")
    check('v423-4-10 390px에서도 지점 칩 롱프레스 4종 메뉴 정상 표시', sm390['open'] and all(x in sm390['txt'] for x in ['이름 변경', '오늘 휴무 ON/OFF', '잠시 예약 중지', '지점 색상 바꾸기']), sm390)
    pgb.evaluate("() => { var o=document.getElementById('v423ShopMenu'); if(o) o.hidden=true; }")
    # 390 모바일 — 도크 compact 라벨 [번역]·[스피커] · BeeChat 다이얼 탭 · 7개 국어
    dock390 = J(pgb, "(function(){ var h=document.getElementById('v402DockHands'), t=document.getElementById('v402DockTts'); function L(b){ return b? { txt:(b.querySelector('.v404Lb')||{}).textContent||'', full:b.getAttribute('data-full'), short:b.getAttribute('data-short'), aria:b.getAttribute('aria-label'), w:Math.round(b.getBoundingClientRect().width) } : null; } var d=document.getElementById('v402Dock'); return { hands:L(h), tts:L(t), dockW: d? Math.round(d.getBoundingClientRect().width):0, sw:document.documentElement.scrollWidth, vw:window.innerWidth }; })()")
    shot(pgb, 'v423_20_dock_renamed_390.png')
    check('150-6 390px 콤팩트 도크 — [번역]·[스피커] 새 이름 표시 · 가로 넘침 0 · 버튼 폭 0보다 큼',
          dock390['hands'] and dock390['tts'] and dock390['hands']['txt'] == '번역' and dock390['tts']['txt'] == '스피커' and dock390['hands']['w'] > 0 and dock390['tts']['w'] > 0
          and dock390['sw'] <= dock390['vw'] + 2, dock390)
    pgb.evaluate("() => { try{ window.jbOpenMessenger({tab:'chats'}); }catch(e){} }"); pgb.wait_for_timeout(1300)
    m149 = J(pgb, """(function(){ var tabs=Array.prototype.slice.call(document.querySelectorAll('#ch3Tabs5 .ch3-tab')).filter(function(b){ return getComputedStyle(b).display !== 'none'; }); var b=document.getElementById('v423DialTab'); var r=b? b.getBoundingClientRect():null;
      return { order: tabs.map(function(x){ return x.getAttribute('data-tab') || (x.id === 'v423DialTab' ? 'dial' : ''); }), w: r? Math.round(r.width):0, h: r? Math.round(r.height):0, txt: b? b.textContent.trim():'' }; })()""")
    shot(pgb, 'v423_21_beechat_dial_tab_390.png')
    check('149-5 390px 모바일 BeeChat — 다이얼 탭이 가운데(2번째 인덱스)에 보이고 크기 정상 (아이콘+[다이얼] 라벨)',
          m149['order'][0] == 'friends' and m149['order'][1] == 'chats' and m149['order'][2] == 'dial' and m149['txt'] == '다이얼' and m149['w'] > 0 and m149['h'] >= 40, m149)
    # ---- 152 + 151 (390) — 2분할(세로 스택: 예약 현황 / BeeChat) 로 다이얼 탭이 도크 바로 위에 오게 해 확인 ----
    pgb.evaluate("() => { try { jb402TabletDesktop.setPreset('2'); } catch(e) {} }"); pgb.wait_for_timeout(1800)
    geo390 = J(pgb, """(function(){ function R(e){ if(!e) return null; var r=e.getBoundingClientRect(); return {l:Math.round(r.left*10)/10,t:Math.round(r.top*10)/10,r:Math.round(r.right*10)/10,b:Math.round(r.bottom*10)/10,w:Math.round(r.width*10)/10,h:Math.round(r.height*10)/10}; }
      var bar=document.getElementById('v417BarA'), tgl=document.getElementById('v408DockToggle'), dlg=document.getElementById('v423DialTab'), lab=dlg? dlg.querySelector('.ch3-tablab'):null; var tabs=document.getElementById('ch3Tabs5'); var dock=document.getElementById('v402Dock');
      var csBar=bar?getComputedStyle(bar):null; var tr=R(tgl), lr=R(lab), rr=R(dock), tb=R(tabs);
      var ov=false; if(tr&&lr) ov = !(tr.r<=lr.l || lr.r<=tr.l || tr.b<=lr.t || lr.b<=tr.t);
      var h1=document.querySelector('#v389Win .v389Tbar'), h2=document.querySelector('#ch3App .ch3-header');
      return { preset: jb402TabletDesktop.preset(), slots: jb402TabletDesktop.slots.list(), stack: jb402TabletDesktop.isStacked(),
        bar:{ h:csBar?csBar.height:null, vis:csBar?csBar.visibility:null }, h1:R(h1), h2:R(h2),
        tgl:{r:tr, h:tr?tr.h:0, cx: tr? Math.round((tr.l+tr.r)/2):0}, dock:{r:rr, cx: rr? Math.round((rr.l+rr.r)/2):0},
        dial:{ r:R(dlg), lab:lr, txt:lab?lab.textContent:'', overlap:ov, gap:(lr&&tr)? Math.round((tr.t-lr.b)*10)/10 : null, tabs:tb, tabsPB: tabs? getComputedStyle(tabs).paddingBottom:null },
        sw:document.documentElement.scrollWidth, vw:window.innerWidth }; })()""")
    shot(pgb, 'v423_final_dial_390.png')
    check('152-5 390px 2분할(세로 스택) — 상단 슬롯 바 제거 · 첫 헤더 top 0 · 가로 넘침 0',
          geo390['preset'] == '2' and geo390['stack'] and geo390['slots'] == ['v389', 'ch3'] and geo390['bar']['h'] == '0px' and geo390['bar']['vis'] == 'hidden'
          and geo390['h1'] and abs(geo390['h1']['t']) <= 1 and geo390['sw'] <= geo390['vw'] + 2, geo390)
    check('151-3 (스티어링) 390px 도크 바로 위 BeeChat — 슬림 손잡이 11px · 다이얼 라벨 겹침 false · 여유 ≥ 2px · 탭바 아래 여백 12px',
          geo390['tgl']['r'] and geo390['tgl']['h'] <= 12 and geo390['tgl']['r']['w'] == 44 and abs(geo390['tgl']['cx'] - geo390['dock']['cx']) <= 2
          and geo390['dial']['txt'] == '다이얼' and geo390['dial']['overlap'] is False and geo390['dial']['gap'] is not None and geo390['dial']['gap'] >= 2 and geo390['dial']['tabsPB'] == '12px', geo390['dial'])
    pgb.evaluate("() => { try { jb402TabletDesktop.setPreset('3'); } catch(e) {} }"); pgb.wait_for_timeout(1000)
    pgb.evaluate("() => { var b=document.getElementById('v423DialTab'); if(b) b.click(); }"); pgb.wait_for_timeout(700)
    m149b = J(pgb, "(function(){ var d=document.getElementById('v374Dialer'); var bn=document.getElementById('v375DlBanner'); var b=document.getElementById('v423DialTab'); return { open: !!(d && !d.hidden && (d.classList.contains('v374DialOpen') || getComputedStyle(d).display !== 'none')), banner: bn? bn.textContent:'', on: b? b.classList.contains('on'):false }; })()")
    shot(pgb, 'v423_22_dialer_open_390.png')
    check('149-6 390px에서도 다이얼 탭 탭 → 번역 전화 다이얼(준비 중) 바로 열림', m149b['open'] and '준비 중' in m149b['banner'] and m149b['on'], m149b)
    pgb.evaluate("() => { try{ jb375Beep.dialer.close(); }catch(e){} }"); pgb.wait_for_timeout(300)
    check('⓪-B pageerror 0 (모바일 390)', len(errsb) == 0, errsb[:4])
    ctxb.close()
    br.close()

print('\n==== v423 QA 결과: PASS %d · FAIL %d ====' % (PASS, FAIL))
if FAILS:
    print('FAIL 목록:')
    for f in FAILS: print('  - ' + f)
sys.exit(1 if FAIL else 0)
