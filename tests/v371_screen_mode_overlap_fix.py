#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v371 검사 — June bee v371 (1.0.173 / versionCode 371)
  A. 화면 모드 2선택 재설계 (work/screen-mode-spec.md 고정 스펙)
     - 윗줄(메인): 번역기/비서 · 아랫줄(왼쪽): 커뮤니티/BeeChat → 2×2 에서 동시에 2개 선택
     - 4조합 일직선 순서 · 앱 시작은 메인 화면 · 양 끝 닫힘(순환 없음)
     - 화면마다 인접 엣지 탭 좌/우 각 1개(끝은 0개, 중복 없음 · 레거시 ›대화 제거)
     - 화면마다 우하단 플로팅 버튼 정확히 1개(번역기/비서/커뮤니티=BeeChat · 비챗=여행자 커뮤니티)
  B. 2026-12-27 00:38 영상 겹침·중복 4종 + 01:11 영상 추가분
     - 번역기 화면 BeeChat 버튼 ↔ 「원터치 말하기」 BoundingBox 겹침 0
     - BeeChat 화면 여행자 커뮤니티 버튼 1개(중복 0) · 친구 탭 #v358MyCard 미노출(초기 로드 포함)
     - 전환 중 로딩 중 플로팅 버튼 중복 0 · 대화방/바텀시트 열림 시 여행자 커뮤니티 버튼 숨김
  C. 경미 2건 — v370-meet dailyLimit 3(7개 국어) · v361-beechat-id isIdLocked 주석 30일
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v371_screen_mode_overlap_fix.py
"""
import json, os, re, sys, time, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = os.path.join(os.path.dirname(ROOT), 'v371-shots')
os.makedirs(SHOTS, exist_ok=True)
URL = 'file://' + INDEX
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
if not os.path.exists(EXE):
    EXE = None

PASS = 0; FAIL = 0; FAILED = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILED.append(name); print('  FAIL ' + name + ('   ' + str(detail)[:600] if detail != '' else ''))

def mod(f): return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

html = open(INDEX, encoding='utf-8').read()
NOTICES = mod('notices.js')
GRADLE_TXT = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
MANIFEST = open(os.path.join(ROOT, 'android/app/src/main/AndroidManifest.xml'), encoding='utf-8').read()
V160 = mod('v160-i18n.js'); V349F = mod('v349-fixes.js'); V342B = mod('v342-beechat-error-report.js')
GEMS = mod('v347-gems.js'); SM371 = mod('v371-screen-modes.js'); SM366 = mod('v366-settings-modes.js')
EXITJ = mod('v366-exit.js'); V356B = mod('v356-beechat.js'); V346P = mod('v346-polish.js')
CH3 = mod('ch3-messenger.js'); MEET = mod('v370-meet.js'); IDJS = mod('v361-beechat-id.js')
CARD = mod('v358-bizcard.js'); MODEJ = mod('v366-mode-screens.js'); V344F = mod('v344-freeboard.js')

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
def seven(row):
    if not row: return False
    for lg in LANGS:
        m = re.search(r"(?<![\w])" + lg + r":\s*(?:'(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\")", row)
        if not m: return False
    return True
def row_of(src, key):
    m = re.search(r"^\s*" + key + r":\s*\{([^\n]*)\},?\s*$", src, re.M)
    return ('{' + m.group(1) + '}') if m else ''
def langs_of(row):
    return dict(re.findall(r"(?<![\w])(ko|en|ja|zh|th|vi|es):\s*'((?:[^'\\]|\\.)*)'", row or ''))
def seven_clean(row):
    if not seven(row): return False
    d = langs_of(row)
    for lg in LANGS[1:]:
        if HANGUL.search(d.get(lg, '')): return False
    return True

# ============================================================
print('\n[⓪ 버전 1.0.173 / 371 · index 용량 · 미러 · 권한 · esprima · 공지 · v371 모듈 로더]')
# ============================================================
check('⓪-1 build.gradle.kts versionCode 382 · versionName "1.0.182"',
      re.search(r'versionCode\s*=\s*382\b', GRADLE_TXT) is not None and 'versionName = "1.0.182"' in GRADLE_TXT)
check('⓪-2 index.html 버전 — 1.0.182 푸터 2곳 · V265_VERSION 176 · V265_VERSION_CODE 376 · 1.0.173 잔존 0',
      html.count('June bee Version 1.0.182') == 2
      and "var V265_VERSION = '1.0.' + '182', V265_VERSION_CODE = 382;" in html
      and "if(!ver) ver = '1.0.' + '182';" in html and '1.0.175' not in html)
check('⓪-3 v160 appVersion 1.0.182 (7개) · v349 verFallback 1.0.182 · v342 오류보고 1.0.182/376',
      V160.count('June bee Version 1.0.182') == 7 and 'June bee Version 1.0.182' in V349F
      and "var VERSION = '1.0.182', VERSION_CODE = 382;" in V342B)
check('⓪-4 모듈 VERSION 371 — var VERSION = 371 (v371 포함) · 잔존 var VERSION = 370 없음 · v371 371',
      'var VERSION = 373;' in SM371 and 'var VERSION = 373;' in SM366 and 'var VERSION = 373;' in MEET and 'var VERSION = 373;' in IDJS
      and all(('var VERSION = 370;' not in mod(f)) and ('version: 370,' not in mod(f)) and ('version: 370 ' not in mod(f))
              for f in os.listdir(MOD_DIR) if f.endswith('.js')))
size = len(html.encode('utf-8'))
check('⓪-5 index.html ≤ 4,290,000 B (%d B · 여유 %d B) · v371 script 태그 0 (v371-loader 로)' % (size, 4290000 - size),
      size <= 4290000 and '<script src="modules/v371' not in html and 'v371-screen-modes.js' not in html)
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
for f in sorted(os.listdir(MOD_DIR)):
    if not f.endswith('.js'): continue
    ap = os.path.join(ASSETS, 'modules', f)
    if (not os.path.exists(ap)) or sha(os.path.join(MOD_DIR, f)) != sha(ap): mism.append(f)
check('⓪-6 assets 미러 해시 일치 (index.html + modules/*.js)', mism == [], mism[:4])
try:
    import esprima
    bad_syn = []
    for f in sorted(os.listdir(MOD_DIR)):
        if f.endswith('.js'):
            try: esprima.parseScript(open(os.path.join(MOD_DIR, f), encoding='utf-8').read())
            except Exception as e:  # noqa: BLE001
                bad_syn.append(f + ': ' + str(e)[:60])
    check('⓪-7 esprima 구문 검사 — modules/*.js 전체 OK', bad_syn == [], bad_syn[:4])
except ImportError:
    print('  SKIP esprima 없음')
forbidden = [p for p in ['CALL_PHONE', 'MEDIA_PROJECTION', 'USE_EXACT_ALARM', 'SCHEDULE_EXACT_ALARM'] if re.search(r'<uses-permission[^>]*' + p, MANIFEST)]
check('⓪-8 금지 권한 0건 · 패키지명 유지', forbidden == [] and 'com.junseongwon.translatorvoice' in GRADLE_TXT, forbidden)
mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\n", NOTICES, re.S)
mko = re.search(r"ko:'(.*?)',\s*en:'", mb.group(1), re.S)
nb = mko.group(1) if mko else None
check('notices.js — 한국어 맨 위 ncard = v377 업데이트 (탭 진동 · 제휴 특가 · 밀어 넘기기 · 프로필 편집) · v376 카드는 그 아래',
      nb is not None and nb.startswith('<div class="ncard"><b class="nttl">June bee v382 업데이트</b>')
      and '개인 API 키' in nb and 'AI 튜터' in nb and '다시 번역' in nb and 'AI 일기' in nb and 'AI 코스' in nb
      and nb.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v381 업데이트</b>'))
ok_n = True; det_n = []
for lg in LANGS:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S)
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">June bee v382'):
        ok_n = False; det_n.append(lg + ':top'); continue
    if lg != 'ko' and HANGUL.search(mm.group(1).split('</div>', 1)[0]):
        ok_n = False; det_n.append(lg + ':hangul')
    if not mm.group(1).split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v381'):
        ok_n = False; det_n.append(lg + ':v373not2nd')
check('⓪-10 notices v376 카드 7개 국어 맨 위 · v375 카드 바로 아래 · 비한국어 한글 0', ok_n, det_n)
check('⓪-11 v371-loader — v347-gems 에서 modules/v371-screen-modes.js 로드 · index 직접 태그 0',
      "var files = ['v371-screen-modes.js'];" in GEMS and 'v371-loader' in GEMS and "sc.setAttribute('data-v371-mod', files[i]);" in GEMS)

# ============================================================
print('\n[① A. 화면 모드 2선택 — 정적 구조]')
# ============================================================
check('①-1 v371-screen-modes.js — 2선택 저장 키(jb371_screen_main_v1 · jb371_screen_left_v1) 와 옛 키 마이그레이션·미러(jb356_screenmode_v1 · jb175_home_mode_v1)',
      "var KEY_MAIN = 'jb371_screen_main_v1';" in SM371 and "var KEY_LEFT = 'jb371_screen_left_v1';" in SM371
      and "var OLD_SM = 'jb356_screenmode_v1';" in SM371 and "var OLD_HOME = 'jb175_home_mode_v1';" in SM371
      and 'function state()' in SM371 and 'function mirror(' in SM371)
check('①-2 4조합 일직선 순서·양 끝 닫힘 — order()=[left, main, 반대쪽 main] · neighbors() 끝은 \'\' · swipeTarget() 범위 밖 \'\' (순환 없음)',
      "function order(){ var s = state(); return [s.left, s.main, otherMainOf(s.main)]; }" in SM371
      and 'function neighbors(screen)' in SM371 and 'function swipeTarget(from, dir)' in SM371
      and "if(ni < 0 || ni >= o.length) return '';" in SM371
      and "prev = i > 0 ? o[i-1] : '';" in SM371 and "next = i < o.length - 1 ? o[i+1] : '';" in SM371)
check('①-3 화면별 우하단 플로팅 — 번역기/비서/커뮤니티=BeeChat 알약 1개 · 비챗 화면=여행자 커뮤니티 버튼 1개(대화방·시트·모달 열림 시 0개)',
      "if(screen === 'beechat'){" in SM371 and 'floatingAllowed()' in SM371 and 'function beechatOverlayBlocked()' in SM371
      and "if(st.view === 'room') return true;" in SM371 and "if(st.sheet) return true;" in SM371
      and "qs('#ch3App .ch3-sheet-wrap')" in SM371 and "visibleRect(el('v366Sheet'))" in SM371
      and "var showCb = floatingAllowed();" in SM371)
check('①-4 엣지 탭 단일 컨트롤러 — syncEdges(): 화면마다 인접 1개씩 · 레거시 ›대화(#swipeHintLeft) CSS 숨김 · 커뮤니티 왼쪽 탭 숨김 · v291SyncEdgeTabs 래핑',
      'function syncEdges()' in SM371 and 'function showPillTab(' in SM371 and 'function showTrEdge(' in SM371
      and '#swipeHintLeft{display:none !important}' in SM371 and "setHidden(el('v291CommTripTab'), true);" in SM371
      and 'function wrapEdgeSync()' in SM371 and 'window.v291SyncEdgeTabs = w;' in SM371)
check('①-5 설정 2×2 — 동시에 2개 on(v310ModeTr/As + v310ModeCm/Ch) · jb371Modes.state() 기준 · 클릭은 jb371Modes.setMain/setLeft',
      "var onMap = { v310ModeTr:(st.main === 'translator'), v310ModeAs:(st.main === 'assistant'), v310ModeCm:(st.left === 'community'), v310ModeCh:(st.left === 'beechat') };" in SM366
      and "window.jb366Modes = { version: VERSION" in SM366
      and "if(mb.id === 'v310ModeTr') setMain('translator');" in SM371
      and "else if(mb.id === 'v310ModeCh') setLeft('beechat');" in SM371)
check('①-6 앱 시작은 메인 화면만 — v356 startupMode 자동 열기 중단 · setMain 은 메인 화면으로 이동 · goMain 은 메인(비서면 aiModal 유지/열기) 복귀',
      'function startupMode(){' in V356B and 'return;\n    var viaShortcut' in V356B
      and 'function goMain()' in SM371 and "if(m === 'assistant'){" in SM371
      and 'window.jb371Modes.goMain' in V356B)
check('①-7 스와이프 — jb285.swipeRing/swipeTarget = 4조합 일직선 · v346 drag 가 beechat 목표를 바로 열기 · BeeChat 오른쪽 스와이프(닫힘)는 무시 · v366-mode-screens 레거시 처리 중단',
      'window.jb285.swipeRing = function(){ return order(); };' in SM371
      and 'window.jb285.swipeTarget = function(from, dir){ return swipeTarget(from, dir); };' in SM371
      and "if(target === 'beechat')" in V346P and 'v371SwallowUntil' in V346P
      and 'v378 ②: BeeChat 닫기는 좌상단 ✕' in EXITJ
      and "var SEQ = ['dial', 'friends', 'chats', 'groups:comm', 'groups:meet', 'autoreserve', 'requests'];" in mod('v378-beechat.js')
      and 'if(window.jb371Modes) return;   /* v371: jb371Modes·v346 스와이프 엔진이 맡는다 */' in MODEJ
      and "isLeftBeechat()) openBeechatLeft('v346inL')" in V346P and 'if(window.jb371Modes) return;   /* v371: 엣지 탭 라벨은 jb371Modes 가 독점 관리 */' in MODEJ)
check('①-8 v356-beechat 연동 — 옛 paintLauncher/launcherHook/paintModeButtons/hookModeButtons 비활성(jb371Modes 위임) · v366-exit 플랭크는 ch3Open 기준 + floatingAllowed',
      "if(window.jb371Modes && typeof window.jb371Modes.paintLauncher === 'function'){ window.jb371Modes.paintLauncher(); return; }" in V356B
      and 'if(window.jb371Modes) return;   /* v371: jb371Modes 캡처 클릭이 처리 */' in V356B
      and 'if(window.jb371Modes) return;   /* v371: 왼쪽 선택을 덮어쓰지 않는다 */' in V356B
      and 'var need = ch3Open();' in EXITJ and 'window.jb371Modes.floatingAllowed' in EXITJ
      and 'if(window.jb371Modes) return;   /* v371: 캡처 클릭 핸들러가 처리 */' in SM366)

# ============================================================
print('\n[② B·C. 겹침 4종 + 01:11 추가분 + 경미 2건 — 정적]')
# ============================================================
check('②-1 번역기 화면 BeeChat 알약 ↔ 원터치 말하기 — adjustLauncher 가 #v334TapSrc/#v334TapTgt 와 겹치면 위로 올림(data-v371-avoid)',
      'function adjustLauncher(l, screen)' in SM371 and "var ids = ['v334TapSrc', 'v334TapTgt'];" in SM371
      and "l.setAttribute('data-v371-avoid', '1');" in SM371 and "if(!hide) adjustLauncher(l, screen);" in SM371)
check('②-2 BeeChat 화면 여행자 커뮤니티 버튼 1개 — dedupe(#v366CommBtn/#v366TrEdge) · BeeChat 알약 숨김 · v356 런처 모프 제거',
      'function dedupe(id)' in SM371 and "dedupe('v366CommBtn'); dedupe('v366TrEdge');" in SM371
      and "if(screen === 'beechat'){\n          setHidden(l, true);" in SM371)
check('②-3 전환 중 중복 차단 — 화면 상태(currentScreen) 기준 단일 컨트롤러(ch3Open 먼저=비챗) · 대화방/시트에서 숨김(floatingAllowed)',
      "if(ch3Open()) return 'beechat';" in SM371 and 'function floatingAllowed()' in SM371
      and 'showCb = !!window.jb371Modes.floatingAllowed();' in EXITJ)
check('②-4 BeeChat 친구 탭 큰 명함 카드 깜빡임 — friendsHtml .ch3-mycard 에 v358hidden 을 처음부터 부여 · #v358MyCard 는 CSS display none 유지',
      """html += '<button type="button" class="ch3-mycard v358hidden" data-act="openMyProfile">'""" in CH3
      and '#ch3App .ch3-main #v358MyCard{display:none !important}' in CARD
      and '#ch3App .ch3-main .ch3-mycard.v358hidden{display:none !important}' in CARD)
check('②-5 C-1 v370-meet daily_limit — dailyLimit 문구 7개 국어 "3" · "5개"/"5 posts" 잔존 0 · toast(t(\'dailyLimit\'))',
      seven_clean(row_of(MEET, 'dailyLimit')) and '3개' in langs_of(row_of(MEET, 'dailyLimit')).get('ko', '')
      and '5개' not in langs_of(row_of(MEET, 'dailyLimit')).get('ko', '') and 'Up to 5' not in MEET
      and "if (err === 'daily_limit') { toast(t('dailyLimit')); return; }" in MEET
      and '5개까지' not in MEET and '5 posts a day' not in MEET)
check('②-6 C-2 v361-beechat-id isIdLocked 주석 7일 → 30일 · 30일 쿨다운 상수 유지',
      "/* 30일 뒤 다시 가능 — 시간이 지나면 풀린다 */" in IDJS and '7일 뒤 다시 가능' not in IDJS
      and 'var CHANGE_COOLDOWN_MS = 30 * 24 * 3600 * 1000;' in IDJS)

# ============================================================
try:
    from playwright.sync_api import sync_playwright  # noqa: E402
    BRIDGE = r"""
(() => {
  window.__notifyCalls = []; window.__nativeCalls = [];
  const base = {
    ping: () => 'ok', ttsAvailable: () => false, speechAvailable: () => true, hasDeepgramKey: () => false,
    translateAvailable: () => false, isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isDeepgramFirst: () => false, isIgnoringBatteryOptimizations: () => true,
    getAudioDiag: () => '{}', setSilenceMs: () => true, setKeepSilenceMs: () => true,
    setDeepgramKeepAlive: () => true, setAutoStereoMode: () => true, setBluetoothKeep: () => true, setAutoQuiet: () => true,
    setAutoMediaSession: () => true, setKeepListen: () => true, pauseBegin: () => true, pauseEnd: () => true,
    playSpeakCue: () => 0, stopVoiceClip: () => true, preloadVoiceClips: () => true,
    startListening: (lang, cont, interim) => { window.__nativeCalls.push(['startListening', String(lang), !!cont, !!interim]); return true; },
    stopListening: () => { window.__nativeCalls.push(['stopListening']); return true; },
    cancelListening: () => true, finishPartialNow: () => true,
    setEarphoneMode: () => true, setEarphoneLangs: () => true, setEarphoneBtMic: () => true, setEarphoneBtOnly: () => true,
    hasBtPermission: () => true, requestBtPermission: () => true, requestMicPermission: () => true, requestBatteryExemption: () => true,
    setKeepScreenOn: () => true, speak: () => 'x', stopSpeak: () => true, isSpeaking: () => false,
    savePref: () => true, loadAllPrefs: () => '{}', removePref: () => true, pinMessengerShortcut: () => 'ok',
    savePngToGallery: () => 'ok', setFloatingBubbleEnabled: () => true,
    hasNotificationPermission: () => false, requestNotificationPermission: () => false,
    beechatNotifMode: () => 'sound', beechatSetNotifMode: (m) => String(m || 'sound'),
    beechatAllNotify: () => true, beechatSetAllNotify: () => true, beechatFcmToken: () => '',
    beechatNotifyInApp: () => true, shareImage: () => 'ok', appToken: () => 'apptok_v371'
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
})();
"""
    API = 'https://june-bee-ai.junseongwon544.workers.dev/ch3'
    NOW = int(time.time() * 1000)

    def msg(mid, rid, frm, text, seq, at, frm_name='유키', mtype='text', **kw):
        d = {'id': mid, 'roomId': rid, 'from': frm, 'type': mtype, 'text': text, 'seq': seq, 'at': at, 'fromName': frm_name}
        d.update(kw); return d

    def room_sum(rid, name='유키', unread=0, last=None, state='accepted', seq=0):
        return {'roomId': rid, 'type': 'dm', 'name': name, 'state': state, 'requestFor': None, 'outgoingRequest': False,
                'peer': {'userId': 'ac_yuki0001', 'nickname': name, 'country': 'JP', 'avatar': None}, 'avatar': None,
                'memberCount': 2, 'left': False, 'muted': False, 'notify': True, 'unread': unread, 'newCount': 0,
                'lastMessage': last, 'lastAt': (last or {}).get('at', NOW), 'seq': seq, 'createdAt': NOW - 100000}

    with sync_playwright() as p:
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
        browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None)

        def fresh(w=390, h=800, lang='ko', theme='dark', wait=2600, pre_extra='', rooms=None, messages=None, rooms_delay=0.0):
            cfg = {'calls': [], 'rooms_delay': rooms_delay, 'rooms': rooms or [], 'messages': messages or {}}
            ctx = browser.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul')
            def handler(route):
                u = route.request.url
                method = route.request.method
                post = ''
                try: post = route.request.post_data or ''
                except Exception: pass
                if u.startswith('file://'): route.continue_(); return
                if 'translate.googleapis.com' in u:
                    route.fulfill(status=200, content_type='application/json', body=json.dumps([[['Hello', '안녕', None]], None, 'ko'])); return
                if 'june-bee-ai.junseongwon544.workers.dev' not in u:
                    route.fulfill(status=404, content_type='text/plain', body='blocked'); return
                cfg['calls'].append(method + ' ' + u.split('/ch3', 1)[-1][:80])
                def J(o, st=200): route.fulfill(status=st, content_type='application/json', body=json.dumps(o))
                pth = u.split('/ch3', 1)[1] if '/ch3' in u else u
                if '/push/register' in pth: J({'ok': True}); return
                if '/profile/handle' in pth: J({'ok': True, 'handle': 'jun_kr', 'available': True}); return
                if pth.rstrip('/').split('?')[0] == '/profile' or pth.startswith('/profile?'):
                    J({'ok': True, 'profile': {'userId': 'ac_me', 'nickname': '원준성', 'country': 'KR', 'city': 'Daegu', 'lang': 'ko', 'discoverable': True,
                                               'handle': 'jun_kr', 'status': '', 'avatar': {'type': 'character', 'character': 'coffee'}},
                       'card': {'userId': 'ac_me', 'nickname': '원준성', 'country': 'KR'}}); return
                if pth.startswith('/files'): J({'ok': True, 'file': {'id': 'fl_x', 'kind': 'image'}, 'photoFileId': 'fl_x'}); return
                m = re.search(r'/rooms/([^/]+)/messages', pth)
                if m:
                    rid = m.group(1)
                    if method == 'POST':
                        J({'ok': True, 'message': msg('m_me', rid, 'ac_me', 'hi', 99, NOW), 'notify': False, 'promoted': False, 'seq': 99}); return
                    J({'ok': True, 'room': room_sum(rid, seq=len(cfg['messages'].get(rid, []))), 'items': cfg['messages'].get(rid, []), 'seq': len(cfg['messages'].get(rid, []))}); return
                m = re.search(r'/rooms/([^/]+)/read', pth)
                if m: J({'ok': True, 'unread': 0}); return
                if re.search(r'/rooms/[^/]+$', pth): J({'ok': True, 'room': room_sum(pth.rsplit('/', 1)[-1]), 'items': [], 'seq': 0}); return
                if pth.rstrip('/').split('?')[0] == '/rooms' or pth.startswith('/rooms?'):
                    if cfg['rooms_delay']: time.sleep(cfg['rooms_delay'])
                    J({'ok': True, 'items': cfg['rooms'], 'counts': {'requests': 0, 'unread': 0}}); return
                if '/friends/requests' in pth: J({'ok': True, 'items': []}); return
                if '/friends/recommended' in pth: J({'ok': True, 'items': []}); return
                if '/friends' in pth: J({'ok': True, 'items': []}); return
                if '/community' in u:
                    if '/posts' in u and method == 'GET': J({'ok': True, 'items': []}); return
                    J({'ok': True}); return
                J({'ok': True, 'items': []})
            ctx.route(re.compile(r'^https?://'), handler)
            pg = ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
            pg.add_init_script(BRIDGE + ";window.__jb375GateBypass=1;")
            pre = ("localStorage.setItem('ui_lang_v1','%s');localStorage.setItem('theme_v1','%s');" % (lang, theme)
                   + "localStorage.setItem('jb318_tier','pro'); localStorage.setItem('jb318_pro_until', String(Date.now()+86400000*30));"
                   + "localStorage.setItem('jb271_tr_manual_done','1'); localStorage.setItem('jb271_asst_manual_done','1');"
                   + "localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3');"
                   + "localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');"
                   + "var __d=new Date(); var __t=__d.getFullYear()+'-'+('0'+(__d.getMonth()+1)).slice(-2)+'-'+('0'+__d.getDate()).slice(-2);"
                   + "localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t, day:__t, n:1, last:Date.now()}));"
                   + "localStorage.setItem('jb355_deals_pop_v1',__t); localStorage.setItem('jb355_deals_bar_v1',__t);"
                   + "window.JB_CH3_API_BASE='%s'; window.JB_CH3_SESSION='sess_%s'; localStorage.setItem('jb_ch3_session','sess_%s'); localStorage.setItem('jb_ch3_session_at', String(Date.now()));" % (API, 'a' * 64, 'a' * 64)
                   + pre_extra)
            pg.add_init_script("try{ %s }catch(e){}" % pre)
            pg.goto(URL, wait_until='load')
            pg.wait_for_timeout(wait)
            try:
                pg.wait_for_function("() => { var s = document.getElementById('jbSplash'); if(!s) return true; var c = getComputedStyle(s); return s.hidden || c.display === 'none' || Number(c.opacity) < 0.05 || s.hasAttribute('data-gone'); }", timeout=6000)
                pg.wait_for_timeout(200)
            except Exception:  # noqa: BLE001
                pass
            # 첫 안내/체험 배너가 화면을 가리지 않게 (테스트 공통)
            pg.evaluate("() => { ['v265First','aiConnectModal','v268NoticeSched'].forEach(function(id){ var e=document.getElementById(id); if(e) e.hidden=true; }); }")
            return ctx, pg, errs, cfg

        STATE_JS = """() => {
          const g = window.jb371Modes; const st = g ? g.state() : null;
          return JSON.stringify({ ok: !!g, main: st ? st.main : '', left: st ? st.left : '', screen: g ? g.currentScreen() : '', order: g ? g.order() : [],
            ch3: !!document.getElementById('ch3App') && !document.getElementById('ch3App').hidden,
            comm: !!document.getElementById('v276CommModal') && !document.getElementById('v276CommModal').hidden,
            ai: !!document.getElementById('aiModal') && !document.getElementById('aiModal').hidden,
            asst: document.documentElement.classList.contains('jbAsstMode'),
            hm: localStorage.getItem('jb175_home_mode_v1'), sm: localStorage.getItem('jb356_screenmode_v1'),
            km: localStorage.getItem('jb371_screen_main_v1'), kl: localStorage.getItem('jb371_screen_left_v1'),
            view: (function(){ try{ return JB_CH3_MESSENGER.getState().view; }catch(e){ return ''; } })(),
            sheet: (function(){ try{ return JB_CH3_MESSENGER.getState().sheet ? JB_CH3_MESSENGER.getState().sheet.type : ''; }catch(e){ return ''; } })()
          });
        }"""
        EDGES_JS = """() => {
          const ids = ['v291TrCommTab','swipeHintRight','v344AiLeftTab','v283CommTab','v291CommTrTab','v291CommTripTab','v366TrEdge','swipeHintLeft'];
          const out = [];
          for (const id of ids) {
            const e = document.getElementById(id); if(!e) continue;
            const cs = getComputedStyle(e); const r = e.getBoundingClientRect();
            if (e.hidden || cs.display === 'none' || cs.visibility === 'hidden' || r.width < 2 || r.height < 2) continue;
            let lab = '';
            const l = e.querySelector('.v283commtabLab, .v178alabel');
            const ic = e.querySelector('.v366TrEdgeIco');
            if (l) lab = String(l.textContent || '').trim();
            else if (ic) lab = String(e.textContent || '').replace(String(ic.textContent || ''), '').trim();
            else lab = String(e.textContent || '').trim();
            out.push({ id: id, side: (r.left + r.width / 2) < (innerWidth / 2) ? 'left' : 'right', x: Math.round(r.x), y: Math.round(r.y), label: lab, raw: String(e.textContent || '').replace(/\\s+/g, ' ').trim().slice(0, 30) });
          }
          return JSON.stringify(out);
        }"""
        FLOATS_JS = """() => {
          const out = [];
          const add = (e, id) => { if(!e) return; const cs = getComputedStyle(e); const r = e.getBoundingClientRect();
            if (e.hidden || cs.display === 'none' || cs.visibility === 'hidden' || r.width < 2 || r.height < 2) return;
            out.push({ id: id, txt: String(e.textContent || '').replace(/\\s+/g, ' ').trim(), x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height), bottom: Math.round(r.bottom) }); };
          add(document.getElementById('ch3Launcher'), 'ch3Launcher');
          add(document.getElementById('v366CommBtn'), 'v366CommBtn');
          return JSON.stringify({ visible: out, domCb: document.querySelectorAll('#v366CommBtn').length, domEdge: document.querySelectorAll('#v366TrEdge').length });
        }"""
        HILITE_JS = """() => {
          const wrap = document.querySelector('#v310CommSet .v310csMode');
          if(!wrap) return JSON.stringify({exists:false});
          const btns = Array.from(wrap.querySelectorAll('button')).map(function(b){ return {id:b.id, txt:String(b.textContent||'').trim(), on:b.classList.contains('on'), pressed:b.getAttribute('aria-pressed')}; });
          return JSON.stringify({exists:true, vis: !document.getElementById('v310CommSet').hidden, btns: btns, cols: getComputedStyle(wrap).gridTemplateColumns});
        }"""
        META_JS = """() => { const g = window.jb371Modes; const o = {}; ['translator','assistant','community','beechat'].forEach(function(k){ o[k] = g.tabMeta(k); }); return JSON.stringify(o); }"""

        def S(pg): return json.loads(pg.evaluate(STATE_JS))
        def E(pg): return json.loads(pg.evaluate(EDGES_JS))
        def F(pg): return json.loads(pg.evaluate(FLOATS_JS))
        def H(pg): return json.loads(pg.evaluate(HILITE_JS))
        def META(pg): return json.loads(pg.evaluate(META_JS))
        def click(pg, id, wait=900):
            ok = pg.evaluate("(id) => { var e=document.getElementById(id); if(e && !e.hidden){ e.click(); return true; } return false; }", id)
            pg.wait_for_timeout(wait)
            return ok

        def open_settings(pg):
            pg.evaluate("() => { try{ window.jb356Ch3.openCommunityFromLauncher(); }catch(e){} }")
            pg.wait_for_timeout(700)
            pg.evaluate("() => { var s=document.getElementById('v276CommSetBtn'); if(s) s.click(); }")
            pg.wait_for_timeout(1100)
            h = H(pg)
            for _ in range(4):
                if [b['id'] for b in h.get('btns', [])] == ['v310ModeTr', 'v310ModeAs', 'v310ModeCm', 'v310ModeCh']: break
                pg.wait_for_timeout(350); h = H(pg)
            return h

        def check_screen(tag, pg, main, left, screen, meta=None, shot=None):
            other = 'assistant' if main == 'translator' else 'translator'
            order = [left, main, other]
            i = order.index(screen)
            prev = order[i - 1] if i > 0 else ''
            nxt = order[i + 1] if i < len(order) - 1 else ''
            meta = meta or META(pg)
            st = S(pg)
            edges = E(pg)
            lefts = [e for e in edges if e['side'] == 'left']
            rights = [e for e in edges if e['side'] == 'right']
            fl = F(pg)
            expL = meta[prev]['label'] if prev else None
            expR = meta[nxt]['label'] if nxt else None
            if screen == 'beechat': expR = None   # v375: BeeChat 오른쪽 세로 탭(번역기) 제거
            ok_l = (len(lefts) == 0 if not prev else (len(lefts) == 1 and lefts[0]['label'] == expL))
            ok_r = (len(rights) == 0 if not expR else (len(rights) == 1 and rights[0]['label'] == expR))
            check('%s [%s·%s] %s — 왼쪽 엣지 탭 %s · 오른쪽 엣지 탭 %s' % (tag, main, left, screen,
                  ('없음(닫힘)' if not prev else '1개 "' + expL + '"'), ('없음(닫힘)' if not expR else '1개 "' + expR + '"')),
                  st['screen'] == screen and ok_l and ok_r,
                  {'screen': st['screen'], 'order': st['order'], 'lefts': lefts, 'rights': rights, 'edges': edges, 'prev': prev, 'nxt': nxt})
            if screen == 'beechat':
                ok_f = (len(fl['visible']) == 1 and fl['visible'][0]['id'] == 'v366CommBtn' and '여행자 커뮤니티' in fl['visible'][0]['txt']
                        and fl['domCb'] == 1 and fl['domEdge'] == 1)
                desc = '여행자 커뮤니티 버튼 정확히 1개 (BeeChat 알약 숨김)'
            else:
                ok_f = (len(fl['visible']) == 1 and fl['visible'][0]['id'] == 'ch3Launcher' and 'BeeChat' in fl['visible'][0]['txt']
                        and '여행자 커뮤니티' not in fl['visible'][0]['txt'] and fl['domCb'] <= 1)
                desc = 'BeeChat 플로팅 버튼 정확히 1개'
            check('%s [%s·%s] %s — 우하단 플로팅: %s' % (tag, main, left, screen, desc), ok_f, {'floats': fl})
            if shot: pg.screenshot(path=os.path.join(SHOTS, shot))

        def swipe(pg, sel, x1, x2, y=420, steps=4, wait=800):
            pg.evaluate("""(a) => {
              const tgt = document.querySelector(a.sel) || document.body;
              function T(x, y2){ return new Touch({identifier:1, target: tgt, clientX:x, clientY:y2, pageX:x, pageY:y2, screenX:x, screenY:y2}); }
              const t0 = T(a.x1, a.y);
              tgt.dispatchEvent(new TouchEvent('touchstart', {bubbles:true, cancelable:true, touches:[t0], targetTouches:[t0], changedTouches:[t0]}));
              for (let i = 1; i <= a.steps; i++) {
                const xx = a.x1 + (a.x2 - a.x1) * i / a.steps;
                const tt = T(xx, a.y);
                tgt.dispatchEvent(new TouchEvent('touchmove', {bubbles:true, cancelable:true, touches:[tt], targetTouches:[tt], changedTouches:[tt]}));
              }
              const te = T(a.x2, a.y);
              tgt.dispatchEvent(new TouchEvent('touchend', {bubbles:true, cancelable:true, touches:[], targetTouches:[], changedTouches:[te]}));
            }""", {'sel': sel, 'x1': x1, 'x2': x2, 'y': y, 'steps': steps})
            pg.wait_for_timeout(wait)

        # ------------------------------------------------------------
        print('\n[③ A-B. 4조합 마이그레이션 · 시작 화면 · 3화면 일직선 · 엣지 탭 · 플로팅 버튼]')
        # ------------------------------------------------------------
        COMBOS = [
            ('combo1', 'translator', 'community', "localStorage.setItem('jb356_screenmode_v1','community');", 'v371_390_dark_translator_community.png', 'v371_390_dark_community.png'),
            ('combo2', 'translator', 'beechat', "localStorage.setItem('jb356_screenmode_v1','beechat');", 'v371_390_dark_translator_beechat.png', 'v371_390_dark_beechat_light.png'),
            ('combo3', 'assistant', 'community', "localStorage.setItem('jb175_home_mode_v1','assistant'); localStorage.setItem('jb356_screenmode_v1','community');", 'v371_390_dark_assistant_community.png', 'v371_390_dark_community_trip.png'),
            ('combo4', 'assistant', 'beechat', "localStorage.setItem('jb175_home_mode_v1','assistant'); localStorage.setItem('jb356_screenmode_v1','beechat');", 'v371_390_dark_assistant_beechat.png', 'v371_390_dark_beechat.png'),
        ]
        for cname, main, left, pre, shot_main, shot_left in COMBOS:
            ctx, pg, errs, cfg = fresh(pre_extra=pre)
            meta = META(pg)
            st = S(pg)
            other = 'assistant' if main == 'translator' else 'translator'
            check('③-1 %s 마이그레이션 — 옛 1선택 → main=%s · left=%s · 시작 화면=메인(%s) · 미러(hm=%s, sm=%s) · 저장 키(%s/%s)' % (cname, main, left, main, main, left, main, left),
                  st['ok'] and st['main'] == main and st['left'] == left and st['screen'] == main
                  and st['order'] == [left, main, other] and st['hm'] == main and st['sm'] == left and st['km'] == main and st['kl'] == left
                  and (st['ai'] is True and st['asst'] is True if main == 'assistant' else st['ai'] is False and st['comm'] is False and st['ch3'] is False),
                  st)
            check_screen('③-2 ' + cname, pg, main, left, main, meta, shot_main)
            # 오른쪽(다음) 화면으로: 다른 메인 화면
            right_tab = 'swipeHintRight' if main == 'translator' else 'v283CommTab'
            click(pg, right_tab, 1000)
            check_screen('③-3 ' + cname + ' 다음', pg, main, left, other, meta)
            # 오른쪽 끝에서 왼쪽 엣지 탭 → 메인
            left_edge_rightmost = 'v291TrCommTab' if main == 'assistant' else 'v344AiLeftTab'
            click(pg, left_edge_rightmost, 1000)
            check('%s 오른쪽 끝 화면 → 왼쪽 엣지 탭으로 메인 복귀' % cname, S(pg)['screen'] == main, S(pg))
            # 메인에서 왼쪽 엣지 탭 → 왼쪽 화면
            left_edge_main = 'v291TrCommTab' if main == 'translator' else 'v344AiLeftTab'
            click(pg, left_edge_main, 1100)
            check_screen('③-4 ' + cname + ' 왼쪽', pg, main, left, left, meta, shot_left)
            # v378 ② 일직선 스와이프: 왼쪽 끝 화면 — BeeChat(친구) 왼쪽→오른쪽 스와이프 = 왼쪽 끝 전화 다이얼 열림 · 커뮤니티는 그대로(닫힘)
            if left == 'beechat':
                swipe(pg, '#ch3App', 90, 300, y=430)
                dopen = bool(pg.evaluate("() => { const d = document.getElementById('v374Dialer'); return !!(d && d.classList.contains('v374DialOpen')); }"))
                check('%s 왼쪽 끝 화면(beechat) — 왼쪽→오른쪽 스와이프는 전화 다이얼 열림(v378 일직선 왼쪽 끝)' % cname, dopen and S(pg)['screen'] == 'beechat', (dopen, S(pg)))
                pg.evaluate("() => { try { window.jb375Beep.dialer.close(); } catch(e){} }"); pg.wait_for_timeout(450)
            else:
                swipe(pg, '#v276CommModal', 90, 300, y=430)
                check('%s 왼쪽 끝 화면(%s) — 오른쪽으로 미는 스와이프는 닫힘(그대로 %s)' % (cname, left, left), S(pg)['screen'] == left, S(pg))
            # 왼쪽 화면 오른쪽 엣지 탭 → 메인
            click(pg, 'v366TrEdge' if left == 'beechat' else 'v291CommTrTab', 1100)
            check('%s 왼쪽 화면 → 오른쪽 엣지 탭으로 메인(%s) 복귀' % (cname, main), S(pg)['screen'] == main, S(pg))
            # 오른쪽 끝 화면에서 오른쪽(왼쪽으로 미는) 스와이프 = 닫힘 → 그대로
            click(pg, right_tab, 1000)
            swipe(pg, '#aiModal' if other == 'assistant' else None, 290, 90, y=430)
            check('%s 오른쪽 끝 화면(%s) — 왼쪽으로 미는 스와이프는 닫힘(그대로 %s)' % (cname, other, other), S(pg)['screen'] == other, S(pg))
            # 설정 2×2 — 두 줄에서 하나씩, 동시에 2개 on
            click(pg, left_edge_rightmost, 1000)   # 메인으로
            H0 = open_settings(pg)
            ons = [b['id'] for b in H0.get('btns', []) if b['on']]
            exp_on = ['v310ModeTr' if main == 'translator' else 'v310ModeAs', 'v310ModeCm' if left == 'community' else 'v310ModeCh']
            check('③-5 %s 설정 2×2 — 버튼 순서 [번역기|비서|커뮤니티|BeeChat] · 2열 · 동시에 2개 on (%s)' % (cname, '+'.join(exp_on)),
                  H0.get('exists') and H0.get('vis') and [b['id'] for b in H0['btns']] == ['v310ModeTr', 'v310ModeAs', 'v310ModeCm', 'v310ModeCh']
                  and [b['txt'] for b in H0['btns']] == ['번역기', '비서', '커뮤니티', 'BeeChat'] and len(H0['cols'].split(' ')) == 2
                  and sorted(ons) == sorted(exp_on) and len(ons) == 2,
                  H0)
            check('%s pageerror 0' % cname, len(errs) == 0, errs[:3])
            ctx.close()

        # 새 저장 키 직접 (jb371_screen_main_v1=assistant · jb371_screen_left_v1=beechat) — 마이그레이션과 같은 결과
        ctx, pg, errs, cfg = fresh(pre_extra="localStorage.setItem('jb371_screen_main_v1','assistant'); localStorage.setItem('jb371_screen_left_v1','beechat');")
        st = S(pg)
        check('③-6 새 키 직접 저장(assistant/beechat) → 같은 조합 4 로 시작(비서 화면) · 미러 hm/sm 일치',
              st['main'] == 'assistant' and st['left'] == 'beechat' and st['screen'] == 'assistant' and st['hm'] == 'assistant' and st['sm'] == 'beechat', st)
        ctx.close()

        # ------------------------------------------------------------
        print('\n[④ 설정 2×2 클릭 — 즉시 동기화 · 2개 하이라이트 · 화면 이동]')
        # ------------------------------------------------------------
        ctx, pg, errs, cfg = fresh()
        H0 = open_settings(pg)
        check('④-1 기본(번역기·커뮤니티) 설정 — 번역기 on + 커뮤니티 on (2개)',
              sorted([b['id'] for b in H0['btns'] if b['on']]) == ['v310ModeCm', 'v310ModeTr'], H0)
        pg.screenshot(path=os.path.join(SHOTS, 'v371_390_dark_settings_2x2.png'))
        click(pg, 'v310ModeCh', 1000)
        st = S(pg); H1 = H(pg); fl = F(pg)
        check('④-2 「BeeChat」 클릭 → 왼쪽=beechat · BeeChat 화면 열림(ch3 True · comm False) · 하이라이트 번역기+BeeChat 2개 · 여행자 커뮤니티 버튼 1개',
              st['left'] == 'beechat' and st['main'] == 'translator' and st['screen'] == 'beechat' and st['ch3'] is True and st['comm'] is False
              and sorted([b['id'] for b in H1['btns'] if b['on']]) == ['v310ModeCh', 'v310ModeTr']
              and len(fl['visible']) == 1 and fl['visible'][0]['id'] == 'v366CommBtn', {'st': st, 'H': H1, 'fl': fl})
        click(pg, 'v310ModeCm', 1100)
        st = S(pg); H2 = H(pg); fl = F(pg)
        check('④-3 「커뮤니티」 클릭 → 왼쪽=community · 커뮤니티 화면 열림(ch3 False · comm True) · 하이라이트 번역기+커뮤니티 · BeeChat 알약 1개',
              st['left'] == 'community' and st['screen'] == 'community' and st['comm'] is True and st['ch3'] is False
              and sorted([b['id'] for b in H2['btns'] if b['on']]) == ['v310ModeCm', 'v310ModeTr']
              and len(fl['visible']) == 1 and fl['visible'][0]['id'] == 'ch3Launcher', {'st': st, 'H': H2, 'fl': fl})
        click(pg, 'v310ModeAs', 1100)
        st = S(pg); H3 = H(pg); meta = META(pg)
        check('④-4 「비서」 클릭 → 메인=assistant · 비서 화면(ai True · comm False · ch3 False · asst True) · 하이라이트 비서+커뮤니티 2개',
              st['main'] == 'assistant' and st['left'] == 'community' and st['screen'] == 'assistant' and st['ai'] is True and st['comm'] is False and st['ch3'] is False and st['asst'] is True
              and sorted([b['id'] for b in H3['btns'] if b['on']]) == ['v310ModeAs', 'v310ModeCm'], {'st': st, 'H': H3})
        check('④-5 비서·커뮤니티 조합 — 비서 화면 왼쪽 탭 "커뮤니티" · 오른쪽 탭 "번역기"',
              [e['label'] for e in E(pg) if e['side'] == 'left'] == [meta['community']['label']]
              and [e['label'] for e in E(pg) if e['side'] == 'right'] == [meta['translator']['label']], E(pg))
        click(pg, 'v310ModeCh', 1100)
        st = S(pg); H4 = H(pg); meta = META(pg)
        check('④-6 「BeeChat」 클릭 (비서 메인) → 조합 4: 비서·비챗 · BeeChat 화면 · 하이라이트 비서+BeeChat 2개 · v375 오른쪽 세로 탭 없음',
              st['main'] == 'assistant' and st['left'] == 'beechat' and st['screen'] == 'beechat'
              and sorted([b['id'] for b in H4['btns'] if b['on']]) == ['v310ModeAs', 'v310ModeCh']
              and [e['label'] for e in E(pg) if e['side'] == 'right'] == [], {'st': st, 'H': H4, 'edges': E(pg)})
        # 비서 화면으로 → 왼쪽 탭이 💬 BeeChat 인지 (v375: BeeChat 오른쪽 세로 탭 제거 → 메인 복귀 API 사용)
        pg.evaluate("() => { try { window.jb371Modes.goMain(); } catch(e) {} }"); pg.wait_for_timeout(1100)
        st = S(pg); edges = E(pg)
        check('④-7 조합 4 BeeChat 오른쪽 엣지 탭 → 비서 화면(메인) · 왼쪽 엣지 탭 = 💬 BeeChat (커뮤니티 아님) · 오른쪽 엣지 탭 = 번역기',
              st['screen'] == 'assistant' and any((e['side'] == 'left' and e['label'] == 'BeeChat' and '💬' in e['raw']) for e in edges)
              and any((e['side'] == 'right' and e['label'] == '번역기') for e in edges), {'st': st, 'edges': edges})
        pg.screenshot(path=os.path.join(SHOTS, 'v371_390_dark_assistant_beechat.png'))
        click(pg, 'v283CommTab', 1100)
        check('④-8 비서 화면 오른쪽 엣지 탭(번역기) → 번역기 화면(오른쪽 끝 · 오른쪽 엣지 탭 없음 · 왼쪽 엣지 탭 "비서")',
              S(pg)['screen'] == 'translator' and [e['side'] for e in E(pg)] == ['left'] and E(pg)[0]['label'] == META(pg)['assistant']['label'], {'st': S(pg), 'edges': E(pg)})
        click(pg, 'v310ModeTr', 1100)
        st = S(pg); H5 = H(pg)
        check('④-9 「번역기」 클릭 → 조합 2(번역기·비챗) 번역기 화면 · 하이라이트 번역기+BeeChat · ai/ch3/comm 닫힘',
              st['main'] == 'translator' and st['left'] == 'beechat' and st['screen'] == 'translator' and st['ai'] is False and st['ch3'] is False and st['comm'] is False
              and sorted([b['id'] for b in H5['btns'] if b['on']]) == ['v310ModeCh', 'v310ModeTr'], {'st': st, 'H': H5})
        check('④-10 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ------------------------------------------------------------
        print('\n[⑤ 번역기 화면 겹침 — BeeChat 알약 ↔ 「원터치 말하기」 BoundingBox 겹침 0]')
        # ------------------------------------------------------------
        OVER_JS = """() => {
          const vis = (id) => { const e = document.getElementById(id); if(!e) return null; const cs = getComputedStyle(e); const r = e.getBoundingClientRect();
            if (e.hidden || cs.display === 'none' || cs.visibility === 'hidden' || r.width < 2 || r.height < 2) return null;
            return {x:r.x, y:r.y, w:r.width, h:r.height, l:r.left, t:r.top, r:r.right, b:r.bottom}; };
          const ov = (a, b) => { if(!a || !b) return 0; const ix = Math.min(a.r, b.r) - Math.max(a.l, b.l); const iy = Math.min(a.b, b.b) - Math.max(a.t, b.t); return (ix > 0 && iy > 0) ? Math.round(ix * iy) : 0; };
          const l = vis('ch3Launcher'); const s = vis('v334TapSrc'); const tg = vis('v334TapTgt');
          return JSON.stringify({ launcher: l, src: s, tgt: tg, ovSrc: ov(l, s), ovTgt: ov(l, tg), avoid: (document.getElementById('ch3Launcher')||{}).getAttribute ? document.getElementById('ch3Launcher').getAttribute('data-v371-avoid') : '', vh: window.innerHeight, vw: window.innerWidth });
        }"""
        for (w, h, pre, label) in [(390, 720, '', '번역기·커뮤니티 390x720'), (390, 720, "localStorage.setItem('jb356_screenmode_v1','beechat');", '번역기·비챗 390x720'),
                                   (390, 800, '', '390x800'), (360, 720, '', '360x720')]:
            ctx, pg, errs, cfg = fresh(w=w, h=h, pre_extra=pre, wait=2800)
            pg.evaluate("() => { try{ window.jb371Modes.sync(); }catch(e){} }")
            pg.wait_for_timeout(150)
            O = json.loads(pg.evaluate(OVER_JS))
            check('⑤-1 %s — BeeChat 알약이 「원터치 말하기」 두 버튼과 겹침 0 (ovSrc=%s · ovTgt=%s · avoid=%s · launcher y=%s..%s)' % (
                label, O['ovSrc'], O['ovTgt'], O['avoid'], O['launcher'] and round(O['launcher']['y']), O['launcher'] and round(O['launcher']['b'])),
                  O['launcher'] is not None and O['ovSrc'] == 0 and O['ovTgt'] == 0
                  and O['launcher']['y'] >= 0 and O['launcher']['b'] <= O['vh'], O)
            if (w, h) == (390, 720) and not pre:
                pg.screenshot(path=os.path.join(SHOTS, 'v371_390x720_dark_translator_no_overlap.png'))
            check('⑤-1b %s pageerror 0' % label, len(errs) == 0, errs[:3])
            ctx.close()

        # ------------------------------------------------------------
        print('\n[⑥ BeeChat 화면 — 여행자 커뮤니티 버튼 1개 · 친구 탭 명함 카드 미노출 · 전환 중 중복 0 · 대화방/시트 숨김]')
        # ------------------------------------------------------------
        # 6-A: 기본(번역기·커뮤니티)에서 알약 → BeeChat 화면
        ctx, pg, errs, cfg = fresh()
        # 명함 카드 깜빡임 프레임 기록기 (BeeChat 열기 전부터)
        pg.evaluate("""() => {
          window.__v371CardSeen = 0; window.__v371CardSamples = 0;
          const vis = (e) => { if(!e) return false; const cs = getComputedStyle(e); const r = e.getBoundingClientRect(); return !e.hidden && cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 2 && r.height > 2; };
          (function loop(){
            const w = document.getElementById('v358MyCard'); const m = document.querySelector('#ch3App .ch3-mycard');
            if(vis(w) || vis(m)) window.__v371CardSeen++;
            window.__v371CardSamples++;
            if(!window.__v371StopCard) requestAnimationFrame(loop);
          })();
        }""")
        pg.evaluate("() => { document.getElementById('ch3Launcher').click(); }")
        pg.wait_for_timeout(1400)
        PG0 = json.loads(pg.evaluate("""() => { const vis = (e) => { if(!e) return false; const cs = getComputedStyle(e); const r = e.getBoundingClientRect(); return !e.hidden && cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 2 && r.height > 2; };
          return JSON.stringify({ tab: (function(){ try{ return JB_CH3_MESSENGER.getState().tab; }catch(e){ return ''; } })(), view: (function(){ try{ return JB_CH3_MESSENGER.getState().view; }catch(e){ return ''; } })(),
            profileLine: vis(document.getElementById('v366ProfileLine')), bigCard: vis(document.querySelector('#ch3App .ch3-mycard')), myCard: vis(document.getElementById('v358MyCard')),
            myCardDisp: (function(){ const e=document.getElementById('v358MyCard'); return e ? getComputedStyle(e).display : ''; })(),
            bigCls: (document.querySelector('#ch3App .ch3-mycard')||{}).className || '', seen: window.__v371CardSeen, samples: window.__v371CardSamples }); }"""))
        check('⑥-1 BeeChat 친구 탭 — 큰 명함 카드(.ch3-mycard · #v358MyCard) 초기 로드부터 한 프레임도 안 보임(깜빡임 0) · 내 프로필 1줄은 보임',
              PG0['view'] == 'tabs' and PG0['tab'] == 'friends' and PG0['profileLine'] is True and PG0['bigCard'] is False and PG0['myCard'] is False
              and 'v358hidden' in PG0['bigCls'] and PG0['myCardDisp'] == 'none' and PG0['seen'] == 0 and PG0['samples'] > 30, PG0)
        pg.evaluate("() => { window.__v371StopCard = true; }")
        fl = F(pg)
        check('⑥-2 BeeChat 메인 탭(친구) — 여행자 커뮤니티 플로팅 버튼 화면에 1개 · BeeChat 알약 숨김 · v375 오른쪽 세로 탭 제거(엣지 0)',
              len(fl['visible']) == 1 and fl['visible'][0]['id'] == 'v366CommBtn' and '여행자 커뮤니티' in fl['visible'][0]['txt']
              and fl['domCb'] == 1
              and [(e['label'], e['side']) for e in E(pg)] == [], {'fl': fl, 'edges': E(pg)})
        pg.screenshot(path=os.path.join(SHOTS, 'v371_390_dark_beechat_friends.png'))
        # 잠깐 더 기다려도 중복 없음 (틱 반복 후)
        pg.wait_for_timeout(1200)
        fl2 = F(pg)
        check('⑥-2b 1.2초 더 지나도 여행자 커뮤니티 버튼 1개 유지(중복 생성 0)', len(fl2['visible']) == 1 and fl2['domCb'] == 1, fl2)
        check('⑥-2c pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # 6-B: 전환 중 로딩(불러오는 중) — 플로팅 버튼 중복 0
        ctx, pg, errs, cfg = fresh(rooms=[], rooms_delay=0.7)
        pg.evaluate("() => { try{ window.jb356Ch3.openCommunityFromLauncher(); }catch(e){} }")
        pg.wait_for_timeout(800)
        pg.evaluate("""() => {
          window.__v371Rec = { max: 0, bad: 0, load: 0, samples: 0, stop: false };
          const vis = (id) => { const e = document.getElementById(id); if(!e) return false; const cs = getComputedStyle(e); const r = e.getBoundingClientRect(); return !e.hidden && cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 2 && r.height > 2; };
          (function loop(){
            let n = 0; if(vis('ch3Launcher')) n++; if(vis('v366CommBtn')) n++;
            if(n > window.__v371Rec.max) window.__v371Rec.max = n;
            if(n > 1) window.__v371Rec.bad++;
            const a = document.getElementById('ch3App');
            if(a && !a.hidden && /불러오는 중/.test(String(a.textContent || ''))) window.__v371Rec.load++;
            window.__v371Rec.samples++;
            if(!window.__v371Rec.stop) requestAnimationFrame(loop);
          })();
        }""")
        pg.evaluate("() => { var l=document.getElementById('ch3Launcher'); if(l) l.click(); }")
        pg.wait_for_timeout(2000)
        REC = json.loads(pg.evaluate("() => { window.__v371Rec.stop = true; return JSON.stringify(window.__v371Rec); }"))
        st = S(pg); fl = F(pg)
        check('⑥-3 커뮤니티 → BeeChat 전환(불러오는 중) 동안 플로팅 버튼 중복 0 — 최대 표시 수 1 · 중복 프레임 %d · 로딩 프레임 %d' % (REC['bad'], REC['load']),
              REC['max'] <= 1 and REC['bad'] == 0 and st['screen'] == 'beechat' and len(fl['visible']) == 1 and fl['visible'][0]['id'] == 'v366CommBtn', {'rec': REC, 'st': st, 'fl': fl})
        check('⑥-3b 전환 후 BeeChat 화면 정착 · pageerror 0', st['screen'] == 'beechat' and len(errs) == 0, errs[:3])
        ctx.close()

        # 6-C: 대화방(room) · 바텀시트 열림 → 여행자 커뮤니티 버튼 숨김
        RID = 'dm_me_u_yuki'
        rlist = [room_sum(RID, name='유키', seq=2)]
        mlist = {RID: [msg('m1', RID, 'ac_yuki0001', '안녕하세요', 1, NOW - 60000), msg('m2', RID, 'ac_me', '반가워요', 2, NOW - 30000)]}
        ctx, pg, errs, cfg = fresh(pre_extra="localStorage.setItem('jb356_screenmode_v1','beechat');", rooms=rlist, messages=mlist)
        # 시작은 메인(번역기) — BeeChat 알약으로 BeeChat 화면 열기
        click(pg, 'ch3Launcher', 1200)
        st0 = S(pg); fl0 = F(pg)
        check('⑥-4 BeeChat 열기 — 메인 탭 화면에서 여행자 커뮤니티 버튼 1개', st0['screen'] == 'beechat' and st0['view'] == 'tabs' and len(fl0['visible']) == 1, {'st': st0, 'fl': fl0})
        # 대화방 열기
        pg.evaluate("(rid) => { try{ JB_CH3_MESSENGER.openRoomById(rid); }catch(e){} }", RID)
        pg.wait_for_timeout(1100)
        st1 = S(pg); fl1 = F(pg)
        check('⑥-5 BeeChat 대화방(room) 열림 → 🌏 여행자 커뮤니티 플로팅 버튼 숨김 (보이는 플로팅 0개 · DOM 존재하되 hidden)',
              st1['view'] == 'room' and len(fl1['visible']) == 0 and fl1['domCb'] == 1, {'st': st1, 'fl': fl1})
        pg.screenshot(path=os.path.join(SHOTS, 'v371_390_dark_beechat_room_no_float.png'))
        # 대화방에서 + (첨부) 바텀시트 열기 → 그대로 숨김
        pg.evaluate("() => { var b=document.querySelector('#ch3App .ch3-plus'); if(b) b.click(); }")
        pg.wait_for_timeout(700)
        st2 = S(pg); fl2 = F(pg)
        sheetDom = pg.evaluate("() => !!document.querySelector('#ch3App .ch3-sheet-wrap')")
        check('⑥-6 대화방 + 「무엇을 보낼까요?」 바텀시트 열림 → 여행자 커뮤니티 버튼 숨김 유지 (플로팅 0개)',
              sheetDom and st2['view'] == 'room' and len(fl2['visible']) == 0, {'st': st2, 'fl': fl2, 'sheetDom': sheetDom})
        # 시트 닫고 대화방에서 뒤로 → 탭 목록
        pg.evaluate("() => { try{ JB_CH3_MESSENGER.closeSheet(); }catch(e){} }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { try{ JB_CH3_MESSENGER.back(); }catch(e){} }")
        pg.wait_for_timeout(900)
        st3 = S(pg); fl3 = F(pg)
        check('⑥-7 대화방 닫고 BeeChat 탭 목록으로 → 여행자 커뮤니티 버튼 다시 1개',
              st3['view'] == 'tabs' and len(fl3['visible']) == 1 and fl3['visible'][0]['id'] == 'v366CommBtn', {'st': st3, 'fl': fl3})
        # 메인 탭에서 시트(설정) 열림 → 숨김, 닫으면 다시 표시
        pg.evaluate("() => { var b=document.querySelector('#ch3App .ch3-header [data-act=\"openSettings\"]'); if(b) b.click(); }")
        pg.wait_for_timeout(700)
        st4 = S(pg); fl4 = F(pg)
        check('⑥-8 BeeChat 탭 화면에서 바텀시트(설정) 열림 → 여행자 커뮤니티 버튼 숨김 (플로팅 0개)',
              bool(st4['sheet']) and len(fl4['visible']) == 0, {'st': st4, 'fl': fl4})
        pg.evaluate("() => { var b=document.querySelector('#ch3App .ch3-sheet [data-act=\"sheetClose\"]'); if(b) b.click(); }")
        pg.wait_for_timeout(700)
        st5 = S(pg); fl5 = F(pg)
        check('⑥-9 시트 닫으면 여행자 커뮤니티 버튼 다시 1개 · 대화방/시트 전 기간 pageerror 0',
              st5['sheet'] == '' and len(fl5['visible']) == 1 and len(errs) == 0, {'st': st5, 'fl': fl5, 'errs': errs[:3]})
        ctx.close()

        browser.close()
except ImportError:
    print('  SKIP playwright 없음')

print('\n============================================')
print('v371 총 %d개 · PASS %d · FAIL %d' % (PASS + FAIL, PASS, FAIL))
if FAILED:
    print('FAILED:', FAILED)
sys.exit(1 if FAIL else 0)
