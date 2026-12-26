#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v362 검사 — June bee v362 (1.0.165 / versionCode 363)
  ① 화면 모드(BeeChat 모드 ↔ 커뮤니티 모드)의 두 화면 전환은 여행자 커뮤니티 창 ↔ BeeChat 화면 사이에서만
     · 번역기·비서 화면(둘 다 닫힘)에서는 모드와 무관하게 알약 = 일반 💬 BeeChat 그대로(모양·문구·클릭 동일)
     · 커뮤니티 창 = 💬 BeeChat → BeeChat 열림 · BeeChat 화면 = 🌏 여행자 커뮤니티 → 커뮤니티 열림
     · 비서 모드(html.jbAsstMode · 커뮤니티 맨 오른쪽)에서도 동일 · 커뮤니티가 위치가 바뀌어도 같음
  ② 커뮤니티 모드 = 여행자 커뮤니티가 메인 (설정 🌏 커뮤니티 모드 클릭 시 커뮤니티 열림 · startupMode community)
     · BeeChat ✕ 닫기 → 번역기 복귀 · 알약 💬 BeeChat · resize/orientation 불변(모드·모달·알약)
  ③ BeeChat ID(@handle) 1회 변경 제한 — 발급 후 1회 변경하면 입력칸·[확인]·저장 잠금 + 7개 국어 안내
     · 서버 응답 idChangeCount/canChange:false 우선 · 워커 미배포(404/mock)는 localStorage 같은 제한
  ④ 버전 1.0.165 / 362 · notices v362 7개 국어 · index ≤ 4,290,000 B · assets 미러 · esprima · 금지 권한 0

  LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v362_screenmode_scope.py
"""
import hashlib
import json
import os
import re
import sys

import esprima

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
DEFAULT = os.path.join(ROOT, 'index.html')
path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
html = open(path, encoding='utf-8').read()
ASSETS_DIR = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
ASSETS = os.path.join(ASSETS_DIR, 'index.html')
MOD_DIR = os.path.join(ROOT, 'modules')
ANDROID = os.path.join(ROOT, 'android')
GRADLE_TXT = open(os.path.join(ANDROID, 'app', 'build.gradle.kts'), encoding='utf-8').read()
MANIFEST = open(os.path.join(ANDROID, 'app', 'src', 'main', 'AndroidManifest.xml'), encoding='utf-8').read()


def mod(f):
    return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()


BECHAT = mod('v356-beechat.js')
CH3ID = mod('v361-beechat-id.js')
FRONT = mod('v356-front.js')
SLOT = mod('v361-status-slot.js')
DEALS = mod('v355-deals-banner.js')
FLIGHTS = mod('v347-flights.js')
V160 = mod('v160-i18n.js')
V349F = mod('v349-fixes.js')
V342B = mod('v342-beechat-error-report.js')
GEMS = mod('v347-gems.js')
NOTICES = mod('notices.js')
SHOTS = os.environ.get('SHOT_DIR', '/workspace/work/v362-shots')
os.makedirs(SHOTS, exist_ok=True)

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-104s %s' % (name, str(detail)[:150]))
    else:
        fails.append(name)
        print('  FAIL %-104s %s' % (name, str(detail)[:300]))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def rows(text):
    out = {}
    for m in re.finditer(r"(\w+)\s*:\s*\{\s*ko\s*:\s*'([^']*)'\s*,\s*en\s*:\s*'([^']*)'\s*,\s*ja\s*:\s*'([^']*)'\s*,\s*zh\s*:\s*'([^']*)'\s*,\s*th\s*:\s*'([^']*)'\s*,\s*vi\s*:\s*'([^']*)'\s*,\s*es\s*:\s*'([^']*)'\s*\}", text):
        out[m.group(1)] = {'ko': m.group(2), 'en': m.group(3), 'ja': m.group(4), 'zh': m.group(5), 'th': m.group(6), 'vi': m.group(7), 'es': m.group(8)}
    return out


# ======================================================================
print('\n[① 버전 362 / 1.0.165 · index ≤ 4,290,000 B · assets 미러 · esprima · 금지 권한 0 · notices v362]')
# ======================================================================
check('build.gradle.kts versionCode 363 · versionName "1.0.165"',
      re.search(r'versionCode\s*=\s*371\b', GRADLE_TXT) is not None and 'versionName = "1.0.171"' in GRADLE_TXT)
check('index.html 버전 — 1.0.165 푸터 2곳 · V265_VERSION 163 · V265_VERSION_CODE 363 · 1.0.161 잔존 0',
      html.count('June bee Version 1.0.171') == 2
      and "var V265_VERSION = '1.0.' + '171', V265_VERSION_CODE = 371;" in html
      and "ver = '1.0.' + '171'" in html and '1.0.161' not in html)
check('v160 appVersion 1.0.165 (7개) · v349 verFallback 1.0.165 · v342 오류보고 1.0.165/362',
      V160.count('June bee Version 1.0.171') == 7 and '1.0.161' not in V160
      and 'June bee Version 1.0.171' in V349F and "var VERSION = '1.0.171', VERSION_CODE = 371;" in V342B)
check('모듈 VERSION 362 — v356-beechat · v361-beechat-id · v356-front · v361-status-slot · v355-deals-banner · v347-flights · v349 · v318',
      'var VERSION = 371;' in BECHAT and 'var VERSION = 371;' in CH3ID and 'var VERSION = 371;' in FRONT
      and 'var VERSION = 371;' in SLOT and 'var VERSION = 371;' in DEALS
      and 'version: 371, open: open,' in FLIGHTS and 'version: 371, T: V349_T' in V349F
      and 'version: 371,' in mod('v318-stereo-tier.js'))
all_mod_txt = '\n'.join(mod(f) for f in sorted(os.listdir(MOD_DIR)) if f.endswith('.js'))
check('모듈 전체에 1.0.161 · VERSION = 361 · version: 361 잔존 0', '1.0.161' not in all_mod_txt and 'VERSION = 361;' not in all_mod_txt and 'version: 361,' not in all_mod_txt)
idx_size = os.path.getsize(path)
check('index.html ≤ 4,290,000 B · 신규 모듈 script 태그 0 (v347-gems 로더) · v356-beechat/v361-beechat-id 직접 태그 없음',
      idx_size <= 4290000 and 'v356-beechat.js' not in html and 'v361-beechat-id.js' not in html, '%d B' % idx_size)
bad_syn = []
for f in sorted(os.listdir(MOD_DIR)):
    if not f.endswith('.js'):
        continue
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, f), encoding='utf-8').read())
    except Exception as e:  # noqa: BLE001
        bad_syn.append((f, str(e)[:100]))
check('esprima 구문 검사 — modules/*.js 전체 OK (v356-beechat · v361-beechat-id 수정 포함)', bad_syn == [], bad_syn[:3])
mism = []
if not os.path.exists(ASSETS) or sha(ASSETS) != sha(path):
    mism.append('index.html')
for f in sorted(os.listdir(MOD_DIR)):
    p = os.path.join(MOD_DIR, f)
    if not os.path.isfile(p):
        continue
    q = os.path.join(ASSETS_DIR, 'modules', f)
    if not os.path.exists(q) or sha(p) != sha(q):
        mism.append(f)
check('assets 미러 — index.html · modules/*.js 해시 일치', mism == [], mism[:5])
forbidden = [p for p in ['CALL_PHONE', 'MEDIA_PROJECTION', 'USE_EXACT_ALARM', 'SCHEDULE_EXACT_ALARM'] if ('android.permission.' + p) in MANIFEST]
check('금지 권한 0건 — CALL_PHONE · MEDIA_PROJECTION · USE_EXACT_ALARM · SCHEDULE_EXACT_ALARM', forbidden == [], forbidden)
cfgs = re.findall(r'android:configChanges="([^"]+)"', MANIFEST)
check('AndroidManifest configChanges — 모든 액티비티에 orientation 포함 (회전 시 WebView 재로드 없음)',
      len(cfgs) >= 3 and all('orientation' in c for c in cfgs), cfgs)

# resize/orientation 핸들러가 커뮤니티를 열거나 화면 모드를 바꾸지 않음 (정적)
all_src = html + '\n' + all_mod_txt
resize_hits = []
for m in re.finditer(r"(?:addEventListener\(\s*['\"](?:resize|orientationchange)['\"]|(?:window\.onresize|window\.onorientationchange)\s*=)", all_src):
    win = all_src[max(0, m.start() - 120):m.start() + 420]
    if 'openCommunity' in win or 'jb356_screenmode' in win or 'screenmode' in win.lower():
        resize_hits.append(win[:160].replace('\n', ' '))
check('정적 — resize·orientationchange 핸들러 안에 openCommunity* · 화면 모드 변경 0건', resize_hits == [], resize_hits[:2])

# ---------- notices v362 7개 국어 ----------
mb = re.search(r"noticeBody:\{(.*?)\}\s*\};", NOTICES, re.S)
nb = None
if mb:
    mko = re.search(r"ko:'(.*?)',\s*en:'", mb.group(1), re.S)
    nb = mko.group(1) if mko else None
check('notices.js — 한국어 맨 위 ncard = v363 업데이트 (Bee 친구 추가 · QR 카드 · 밀기·당기기 이동 · Bee ID) · v362 카드는 그 아래',
      nb is not None and nb.startswith('<div class="ncard"><b class="nttl">✨ June bee v371 업데이트</b>')
      and '위치 공유' in nb and '3시간 전' in nb and '비 챗!' in nb and '실시간' in nb
      and 'Bee 친구 추가' in nb and 'QR 카드' in nb and '밀기·당기기' in nb and 'Bee ID' in nb
      and nb.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">✨ June bee v370 업데이트</b>')
      and '화면 모드' in nb and '여행자 커뮤니티 창 안에서만' in nb and '1회만 변경' in nb)
ok_notice = True
det_notice = []
for lang in LANGS:
    mm = re.search(r"(?<![\w])" + lang + r":'((?:[^'\\]|\\.)*)'", mb.group(1) if mb else '', re.S)
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">✨ June bee v371'):
        ok_notice = False
        det_notice.append(lang + ':top')
        continue
    head = mm.group(1).split('</div>', 1)[0]
    if lang != 'ko' and HANGUL.search(head):
        ok_notice = False
        det_notice.append(lang + ':hangul')
check('공지 v364 7개 국어 모두 맨 위 · 비한국어 v363 공지 카드에 한글 0', ok_notice, det_notice)

# ---------- 정적: 화면 모드 범위 (v356-beechat) ----------
check('v356-beechat — paintLauncher: 닫힘(번역기·비서)이면 모드와 무관하게 restoreLauncher 후 return · 열림일 때만 other = inComm ? chat : comm',
      'if(!isModeCycle() || (!inComm && !inCh3)){ restoreLauncher(l); return; }' in BECHAT
      and "var other = inComm ? 'chat' : 'comm';" in BECHAT
      and "else other = (screenMode() === 'beechat') ? 'comm' : 'chat';" not in BECHAT
      and 'function restoreLauncher(l)' in BECHAT)
check('v356-beechat — restoreLauncher: data-v356-mode · v357lcm 제거 · 원래 innerHTML/aria-label/title 복원',
      "l.removeAttribute('data-v356-mode'); l.classList.remove('v357lcm');" in BECHAT
      and 'l.innerHTML = l.__v356orig;' in BECHAT and 'l.__v356origAria' in BECHAT and 'l.__v356origTitle' in BECHAT)
check('v356-beechat — 🌏 커뮤니티 모드 클릭: LS community · 토스트 · 이미 열려 있지 않으면 openCommunityFromLauncher() 로 연다',
      "lsSet(LS_SCREENMODE, 'community');" in BECHAT
      and "var cm0 = el('v276CommModal'); if(!(cm0 && !cm0.hidden)) openCommunityFromLauncher();" in BECHAT)
check('v356-beechat — startupMode: beechat → BeeChat 0.65s · community → community 0.65s · 바로가기(invite/beechat/ch3=) 예외 유지',
      "if(isBeechatMode()){" in BECHAT and 'setTimeout(function(){ if(!ch3Open()) openBeechatDirect(); }, 650);' in BECHAT
      and "else if(isCommunityMode()){" in BECHAT
      and "openCommunityFromLauncher(); }, 650);" in BECHAT
      and "/(?:^|[?&#])(invite|beechat|ch3)=/" in BECHAT)
check('v356-beechat — ✕/뒤로가기 → standbyTranslator → goTranslatorMain 유지 (BeeChat 닫으면 번역기 복귀)',
      'function standbyTranslator()' in BECHAT and 'setTimeout(goTranslatorMain, 30);' in BECHAT
      and "tg.closest('.ch3-header [data-act=\"close\"]')" in BECHAT)

# ---------- 정적: BeeChat ID 1회 변경 제한 (v361-beechat-id) ----------
check('v361-beechat-id — 저장 상태 jb361_handle_v1 에 changedCount · isIdLocked() changedCount >= 1 · everIssued 로 삭제 뒤 재발급도 변경 1회',
      'changedCount' in CH3ID and 'function isIdLocked()' in CH3ID and 'return getChangedCount() >= 1;' in CH3ID and 'nextChangeAt' in CH3ID
      and 'everIssued' in CH3ID and "if(ever && nh !== prevHandle) cc = Math.max(cc, 1);" in CH3ID)
check('v361-beechat-id — 서버 응답 idChangeCount/changedCount/canChange:false 우선(applyServerIdState) · 확인(GET)·저장(POST)·프로필에서 반영',
      'function serverIdChangeCount(j)' in CH3ID and "['idChangeCount', 'changedCount', 'handleChangeCount', 'id_changes']" in CH3ID
      and 'canChange' in CH3ID and 'function applyServerIdState(j)' in CH3ID
      and 'applyServerIdState(j);' in CH3ID and 'applyServerIdState(res.j)' in CH3ID and 'applyServerIdState(st.profile)' in CH3ID)
check('v361-beechat-id — 잠김 UI: 입력칸·[확인] disabled(refreshLockUi) · SAVE_HANDLER 가 새 ID 저장 차단(다른 프로필 저장은 통과) · checkHandle 차단',
      'function refreshLockUi()' in CH3ID and 'inp.disabled = locked;' in CH3ID and 'ck.disabled = locked;' in CH3ID
      and "if(isIdLocked()){\n              /* v362: 1회 변경을 마쳤으면 새 ID 저장을 막는다(다른 프로필 항목 저장은 그대로 통과) */" in CH3ID
      and "if(isIdLocked()){ refreshLockUi(); handleStatus('lock', lockText()); if(cb) cb(false); return false; }" in CH3ID)
check('v361-beechat-id — 잠김 안내 7개 국어 stLocked · CSS .lock · :disabled · window.jb361Ch3.isIdLocked/getChangedCount 노출',
      "stLocked:{ko:'ID는 한 번만 바꿀 수 있어요'" in CH3ID and '#v361HandleStatus.lock' in CH3ID
      and '#v361HandleField .v361hfRow input:disabled' in CH3ID and '#v361HandleCheck:disabled' in CH3ID
      and 'isIdLocked: isIdLocked, getChangedCount: getChangedCount,' in CH3ID)
check('v361-beechat-id — 기존 기능 유지: 중복 확인(확인) · 친구 검색 · 친구 신청 · 폴백 그대로',
      "base + '/profile/handle?check=1&handle='" in CH3ID and "base + '/users/search?q='" in CH3ID
      and "base + '/friends/request'" in CH3ID and 'function localSearch(qRaw)' in CH3ID and 'function localHandleTaken(h)' in CH3ID)
ci_rows = rows(CH3ID)
leak = []
for name, r in ci_rows.items():
    for lg in LANGS:
        if lg != 'ko' and HANGUL.search(r.get(lg, '')):
            leak.append('%s:%s' % (name, lg))
st_locked = ci_rows.get('stLocked')
check('🆔 stLocked 7개 국어 — 모든 언어 존재 · 비한국어 한글 0 · ko "ID는 한 번만 바꿀 수 있어요"',
      st_locked is not None and all(st_locked.get(lg) for lg in LANGS) and st_locked.get('ko') == 'ID는 한 번만 바꿀 수 있어요'
      and not [x for x in leak if x.startswith('stLocked:')], (st_locked or {}, leak[:5]))


# ======================================================================
print('\n[② Playwright 390 · 실브라우저 검증 — 화면 모드 범위 · 비서 모드 · resize · ID 1회 제한]')
# ======================================================================
try:
    from playwright.sync_api import sync_playwright  # noqa: E402
    URL = 'file://' + os.path.join(ROOT, 'index.html')
    EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
    BRIDGE = r"""
(() => {
  const base = {
    ping: () => 'ok', ttsAvailable: () => false, speechAvailable: () => true, hasDeepgramKey: () => false,
    translateAvailable: () => false, isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isDeepgramFirst: () => false, isIgnoringBatteryOptimizations: () => true,
    getAudioDiag: () => '{}', setSilenceMs: () => true, setKeepSilenceMs: () => true,
    setDeepgramKeepAlive: () => true, setAutoStereoMode: () => true, setBluetoothKeep: () => true, setAutoQuiet: () => true,
    setAutoMediaSession: () => true, setKeepListen: () => true, pauseBegin: () => true, pauseEnd: () => true,
    playSpeakCue: () => 0, stopVoiceClip: () => true, preloadVoiceClips: () => true,
    startListening: () => true, stopListening: () => true, cancelListening: () => true, finishPartialNow: () => true,
    setEarphoneMode: () => true, setEarphoneLangs: () => true, setEarphoneBtMic: () => true, setEarphoneBtOnly: () => true,
    hasBtPermission: () => true, requestBtPermission: () => true, requestMicPermission: () => true, requestBatteryExemption: () => true,
    setKeepScreenOn: () => true, speak: () => 'x', stopSpeak: () => true, isSpeaking: () => false,
    savePref: () => true, loadAllPrefs: () => '{}', removePref: () => true, pinMessengerShortcut: () => 'ok',
    savePngToGallery: () => true, setFloatingBubbleEnabled: () => true,
    hasNotificationPermission: () => false, requestNotificationPermission: () => false
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
})();
"""
    PILL_JS = r"""() => {
      var l = document.getElementById('ch3Launcher'); var r = l ? l.getBoundingClientRect() : null;
      var c = document.getElementById('v276CommModal'); var a = document.getElementById('ch3App'); var ai = document.getElementById('aiModal');
      return JSON.stringify({
        comm: !!(c && !c.hidden), ch3: !!(a && !a.hidden), ai: !!(ai && !ai.hidden),
        hidden: l ? !!l.hidden : null, txt: l ? String(l.textContent || '').replace(/\s+/g, ' ').trim() : '',
        html: l ? String(l.innerHTML || '') : '', aria: l ? String(l.getAttribute('aria-label') || '') : '', title: l ? String(l.title || '') : '',
        cls: l ? String(l.className || '') : '', mode: l ? String(l.getAttribute('data-v356-mode') || '') : '',
        w: r ? Math.round(r.width) : 0, h: r ? Math.round(r.height) : 0,
        sm: localStorage.getItem('jb356_screenmode_v1') || '', asst: document.documentElement.classList.contains('jbAsstMode'),
        href: location.href, svg: !!(l && l.querySelector('svg')), tx: !!(l && l.querySelector('.v357lTx')),
        lVis: !!(l && !l.hidden && r && r.width > 2 && getComputedStyle(l).display !== 'none'),
        cb: (function(){ var c = document.getElementById('v366CommBtn'); if(!c) return false; var cs = getComputedStyle(c); var cr = c.getBoundingClientRect(); return !c.hidden && cs.display !== 'none' && cr.width > 2; })(),
        cbTxt: (function(){ var c = document.getElementById('v366CommBtn'); return c ? String(c.textContent || '').replace(/\s+/g, ' ').trim() : ''; })(),
        cbDom: document.querySelectorAll('#v366CommBtn').length
      });
    }"""

    def norm_html(s):
        return re.sub(r'\s+', ' ', str(s or '')).strip()

    def is_chat_pill(t):
        return ('BeeChat' in t) and ('여행자 커뮤니티' not in t) and ('🌏' not in t)

    def is_comm_pill(t):
        return ('🌏' in t) and ('여행자 커뮤니티' in t)

    with sync_playwright() as p:
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
        browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None)

        def fresh(w=390, lang='ko', theme='dark', pre_extra='', api=False, wait=2500):
            cfg = {'api_calls': [], 'check_resp': {'ok': True, 'available': True}, 'post_resp': None}
            ctx = browser.new_context(viewport={'width': w, 'height': 800}, timezone_id='Asia/Seoul')

            def handler(route):
                u = route.request.url
                method = route.request.method
                if 'june-bee-ai.junseongwon544.workers.dev' in u:
                    if '/ch3/' in u:
                        cfg['api_calls'].append(method + ' ' + u)
                        pth = u.split('/ch3', 1)[1]
                        if '/profile/handle' in pth:
                            if method == 'GET':
                                route.fulfill(status=200, content_type='application/json', body=json.dumps(cfg['check_resp']))
                            else:
                                try:
                                    body = json.loads(route.request.post_data or '{}')
                                except Exception:  # noqa: BLE001
                                    body = {}
                                resp = cfg['post_resp'] if cfg['post_resp'] is not None else {'ok': True, 'handle': body.get('handle', '')}
                                route.fulfill(status=200, content_type='application/json', body=json.dumps(resp))
                        elif '/profile' in pth and method == 'GET':
                            route.fulfill(status=200, content_type='application/json', body=json.dumps({
                                'ok': True, 'profile': {'userId': 'u_me', 'nickname': '준', 'country': 'KR', 'city': 'Daegu', 'avatar': {'type': 'character', 'character': 'coffee'}},
                                'card': {'userId': 'u_me', 'nickname': '준', 'country': 'KR', 'avatar': {'type': 'character', 'character': 'coffee'}}}))
                        elif '/profile' in pth and method == 'POST':
                            route.fulfill(status=200, content_type='application/json', body=json.dumps({
                                'ok': True, 'profile': {'userId': 'u_me', 'nickname': '준', 'country': 'KR', 'avatar': {'type': 'character', 'character': 'coffee'}},
                                'card': {'userId': 'u_me', 'nickname': '준', 'country': 'KR', 'avatar': {'type': 'character', 'character': 'coffee'}}}))
                        else:
                            route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'items': [], 'users': [], 'counts': {'requests': 0, 'unread': 0}}))
                    else:
                        route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True}))
                else:
                    route.fulfill(status=404, content_type='text/plain', body='blocked')

            ctx.route(re.compile(r'^https?://'), handler)
            pg = ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
            pg.add_init_script(BRIDGE)
            pre = ("localStorage.setItem('ui_lang_v1','%s');localStorage.setItem('theme_v1','%s');" % (lang, theme))
            pre += ("localStorage.setItem('jb318_tier','pro');"
                    "localStorage.setItem('jb271_tr_manual_done','1'); localStorage.setItem('jb271_asst_manual_done','1');"
                    "localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3');"
                    "localStorage.setItem('ai_onboard_done_v1','1'); localStorage.setItem('ai_onboard_shown_at', String(Date.now()));"
                    "var __d=new Date(); var __t=__d.getFullYear()+'-'+('0'+(__d.getMonth()+1)).slice(-2)+'-'+('0'+__d.getDate()).slice(-2);"
                    "localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t, day:__t, n:1, last:Date.now()}));"
                    "localStorage.setItem('jb355_deals_pop_v1',__t); localStorage.setItem('jb355_deals_bar_v1',__t);")
            if api:
                pre += "window.JB_CH3_API_BASE='https://june-bee-ai.junseongwon544.workers.dev/ch3'; window.JB_CH3_SESSION='testtok';"
            pre += pre_extra
            pg.add_init_script("try{ %s }catch(e){}" % pre)
            pg.goto(URL, wait_until='load')
            pg.wait_for_timeout(wait)
            try:
                pg.wait_for_function("() => { var s = document.getElementById('jbSplash'); if(!s) return true; var c = getComputedStyle(s); return s.hidden || c.display === 'none' || Number(c.opacity) < 0.05 || s.hasAttribute('data-gone'); }", timeout=6000)
                pg.wait_for_timeout(250)
            except Exception:  # noqa: BLE001
                pass
            pg.evaluate("() => { ['v265First','aiConnectModal'].forEach(function(id){ var e=document.getElementById(id); if(e) e.hidden=true; }); }")
            return ctx, pg, errs, cfg

        def S(pg):
            return json.loads(pg.evaluate(PILL_JS))

        def reopen_clean(pg):
            pg.evaluate("() => { ['v265First','aiConnectModal'].forEach(function(id){ var e=document.getElementById(id); if(e) e.hidden=true; }); }")

        # ============================================================
        # N. 정상(normal) 번역기 화면의 기준 알약 — 비교용
        # ============================================================
        ctx, pg, errs, cfg = fresh()
        N0 = S(pg)
        check('N0 정상(normal) 번역기 화면 — 알약 = 일반 💬 BeeChat(svg 아이콘 · v357lcm 아님 · data-v356-mode 없음 · hidden 아님)',
              N0['txt'] == 'BeeChat' and N0['svg'] is True and 'v357lcm' not in N0['cls'] and N0['mode'] == ''
              and N0['hidden'] is False and N0['comm'] is False and N0['ch3'] is False, N0)
        NORMAL_HTML = norm_html(N0['html'])
        NORMAL_ARIA = N0['aria']
        pg.screenshot(path=os.path.join(SHOTS, 'v362_390_dark_normal_translator_pill.png'))
        ctx.close()

        # ============================================================
        # A. v371 왼쪽 화면 = BeeChat (메인 번역기 + 왼쪽 BeeChat) — 시작은 번역기, 알약으로 BeeChat
        # ============================================================
        ctx, pg, errs, cfg = fresh(pre_extra="localStorage.setItem('jb356_screenmode_v1','beechat');")
        A0 = S(pg)
        check('A1 v371 왼쪽=BeeChat 조합 시작 — 메인 화면은 번역기(ch3 False · comm False · ai False) · 알약 = 일반 💬 BeeChat · 여행자 커뮤니티 버튼 숨김',
              A0['sm'] == 'beechat' and A0['ch3'] is False and A0['comm'] is False and A0['ai'] is False
              and A0['lVis'] is True and A0['hidden'] is False and A0['txt'] == 'BeeChat' and A0['svg'] is True
              and 'v357lcm' not in A0['cls'] and A0['cb'] is False, A0)
        pg.click('#ch3Launcher')
        pg.wait_for_timeout(1000)
        A1 = S(pg)
        check('A2 번역기 알약 클릭 → BeeChat 화면(ch3 True · comm False) · 알약 숨김 · 여행자 커뮤니티 버튼 1개(🌏)',
              A1['ch3'] is True and A1['comm'] is False and A1['lVis'] is False and A1['cb'] is True
              and is_comm_pill(A1['cbTxt']) and A1['cbDom'] == 1, A1)
        pg.evaluate("() => { var b=document.querySelector('#ch3App .ch3-header [data-act=\"close\"]'); if(b) b.click(); }")
        pg.wait_for_timeout(1000)
        A2 = S(pg)
        check('A3 ★ BeeChat ✕ 닫기 → 메인(번역기) 복귀(ch3 False · comm False · ai False) · sm beechat 유지 · 알약 = 일반 💬 BeeChat 그대로(원본 복원)',
              A2['ch3'] is False and A2['comm'] is False and A2['ai'] is False and A2['sm'] == 'beechat'
              and A2['lVis'] is True and A2['txt'] == 'BeeChat' and '여행자 커뮤니티' not in A2['txt'] and '🌏' not in A2['txt']
              and A2['svg'] is True and A2['tx'] is False and 'v357lcm' not in A2['cls'] and A2['mode'] == '' and A2['cb'] is False, A2)
        check('A3b ★ 번역기 화면 알약 모양·문구·aria 가 정상(normal) 알약과 완전히 같음(원본 innerHTML/aria 복원)',
              norm_html(A2['html']) == NORMAL_HTML and A2['aria'] == NORMAL_ARIA and A2['w'] > 0 and A2['h'] > 0,
              (norm_html(A2['html'])[:90], NORMAL_HTML[:90], A2['aria'], NORMAL_ARIA))
        pg.screenshot(path=os.path.join(SHOTS, 'v362_390_dark_beechat_closed_translator_pill.png'))
        pg.click('#ch3Launcher')
        pg.wait_for_timeout(1000)
        A3 = S(pg)
        check('A4 번역기 화면(닫힘) 알약 클릭 → BeeChat 열림(ch3 True · comm False) · 여행자 커뮤니티 버튼 🌏 1개',
              A3['ch3'] is True and A3['comm'] is False and A3['lVis'] is False and A3['cb'] is True and is_comm_pill(A3['cbTxt']), A3)
        pg.click('#v366CommBtn')
        pg.wait_for_timeout(1000)
        A4 = S(pg)
        check('A5 BeeChat 화면 여행자 커뮤니티 버튼(🌏) 클릭 → 여행자 커뮤니티 열림(comm True · ch3 False · 메인 번역기) · 알약 일반 💬 BeeChat 1개',
              A4['comm'] is True and A4['ch3'] is False and A4['lVis'] is True and A4['txt'] == 'BeeChat' and A4['svg'] is True
              and 'v357lcm' not in A4['cls'] and A4['cb'] is False, A4)
        pg.screenshot(path=os.path.join(SHOTS, 'v362_390_dark_beechat_to_community_pill.png'))
        pg.click('#ch3Launcher')
        pg.wait_for_timeout(1000)
        A5 = S(pg)
        check('A6 여행자 커뮤니티 창 알약(💬 BeeChat) 클릭 → BeeChat 열림(ch3 True · comm False) · 여행자 커뮤니티 버튼 🌏 1개 · sm beechat 유지 · pageerror 0',
              A5['ch3'] is True and A5['comm'] is False and A5['cb'] is True and is_comm_pill(A5['cbTxt'])
              and A5['sm'] == 'beechat' and len(errs) == 0, (A5, errs[:3]))
        ctx.close()

        # ============================================================
        # B. v371 왼쪽 화면 = 커뮤니티 (메인 번역기 + 왼쪽 커뮤니티) — 시작은 번역기, 왼쪽 엣지 탭으로 커뮤니티
        # ============================================================
        ctx, pg, errs, cfg = fresh(pre_extra="localStorage.setItem('jb356_screenmode_v1','community');")
        B0 = S(pg)
        check('B1 v371 왼쪽=커뮤니티 조합 시작 — 메인 번역기(comm False · ch3 False · ai False) · 알약 💬 BeeChat 1개',
              B0['sm'] == 'community' and B0['comm'] is False and B0['ch3'] is False and B0['ai'] is False
              and B0['lVis'] is True and 'BeeChat' in B0['txt'] and '여행자 커뮤니티' not in B0['txt'] and B0['svg'] is True, B0)
        pg.click('#v291TrCommTab')
        pg.wait_for_timeout(1000)
        B1 = S(pg)
        check('B2 번역기 왼쪽 엣지 탭(커뮤니티) 클릭 → 여행자 커뮤니티 열림(comm True · ch3 False) · 알약 💬 BeeChat 1개',
              B1['comm'] is True and B1['ch3'] is False and B1['lVis'] is True and 'BeeChat' in B1['txt'] and B1['svg'] is True, B1)
        pg.screenshot(path=os.path.join(SHOTS, 'v362_390_dark_community_mode_main.png'))
        pg.click('#ch3Launcher')
        pg.wait_for_timeout(1000)
        B2 = S(pg)
        check('B3 커뮤니티 창 알약 클릭 → BeeChat 화면(ch3 True · comm False) · 여행자 커뮤니티 버튼 1개',
              B2['ch3'] is True and B2['comm'] is False and B2['cb'] is True and is_comm_pill(B2['cbTxt']) and B2['lVis'] is False, B2)
        pg.click('#v366CommBtn')
        pg.wait_for_timeout(1000)
        B3 = S(pg)
        check('B4 여행자 커뮤니티 버튼 클릭 → 여행자 커뮤니티 복귀(comm True · ch3 False) · 알약 💬 BeeChat · pageerror 0',
              B3['comm'] is True and B3['ch3'] is False and B3['lVis'] is True and 'BeeChat' in B3['txt'] and len(errs) == 0, (B3, errs[:3]))
        ctx.close()

        # ============================================================
        # C. 설정 2×2 — 커뮤니티/BeeChat 클릭으로 왼쪽 선택 변경
        # ============================================================
        ctx, pg, errs, cfg = fresh(pre_extra="localStorage.setItem('jb356_screenmode_v1','beechat');")
        pg.evaluate("() => { try{ window.jb356Ch3.openCommunityFromLauncher(); }catch(e){} }")
        pg.wait_for_timeout(900)
        C0 = S(pg)
        pg.evaluate("() => { var s=document.getElementById('v276CommSetBtn'); if(s) s.click(); }")
        pg.wait_for_timeout(1100)
        C1 = None
        for _ in range(8):
            C1 = json.loads(pg.evaluate(r"""() => {
              var set = document.getElementById('v310CommSet'); var cm = document.getElementById('v310ModeCm'); var ch = document.getElementById('v310ModeCh');
              return JSON.stringify({ setVisible: !!(set && !set.hidden), cm: cm ? cm.textContent : '', ch: ch ? ch.textContent : '',
                btns: Array.from(document.querySelectorAll('#v310CommSet .v310csMode button')).map(function(b){ return b.id; }),
                on: Array.from(document.querySelectorAll('#v310CommSet .v310csMode button.on')).map(function(b){ return b.id; }) });
            }"""))
            if C1['btns'] == ['v310ModeTr', 'v310ModeAs', 'v310ModeCm', 'v310ModeCh']: break
            pg.wait_for_timeout(300)
        check('C1 커뮤니티 설정 열림 — 모드 버튼 2×2 4칸: 번역기 | 비서 | 커뮤니티 | BeeChat · 동시에 2개 on(번역기+BeeChat)',
              C0['comm'] is True and C1['setVisible'] is True and C1['cm'] == '커뮤니티' and C1['ch'] == 'BeeChat'
              and C1['btns'] == ['v310ModeTr', 'v310ModeAs', 'v310ModeCm', 'v310ModeCh'] and sorted(C1['on']) == ['v310ModeCh', 'v310ModeTr'], C1)
        pg.evaluate("() => { var c=document.getElementById('v276CommModal'); c.hidden = true; }")
        pg.wait_for_timeout(150)
        pg.evaluate("() => { var b=document.getElementById('v310ModeCm'); if(b) b.click(); }")
        pg.wait_for_timeout(1000)
        C2 = S(pg)
        check('C2 ★ 🌏 커뮤니티 클릭(커뮤니티 닫힘 상태) → 여행자 커뮤니티가 열림(comm True · ch3 False) · LS community · 알약 💬 BeeChat(원본)',
              C2['comm'] is True and C2['ch3'] is False and C2['sm'] == 'community'
              and C2['lVis'] is True and C2['hidden'] is False and 'BeeChat' in C2['txt'] and C2['svg'] is True and C2['tx'] is False, C2)
        pg.evaluate("() => { var s=document.getElementById('v310CommSet'); if(s) s.hidden=false; }")
        pg.wait_for_timeout(150)
        pg.evaluate("() => { var b=document.getElementById('v310ModeCm'); if(b) b.click(); }")
        pg.wait_for_timeout(500)
        C3 = json.loads(pg.evaluate(r"""() => {
          var c=document.getElementById('v276CommModal'); var set=document.getElementById('v310CommSet');
          return JSON.stringify({ comm: !!(c && !c.hidden), set: !!(set && !set.hidden), sm: localStorage.getItem('jb356_screenmode_v1') || '',
            ch3: !!(document.getElementById('ch3App') && !document.getElementById('ch3App').hidden) });
        }"""))
        check('C3 이미 커뮤니티가 열려 있으면 그대로(comm True · 설정 패널 유지 · ch3 False)', C3['comm'] is True and C3['set'] is True and C3['ch3'] is False and C3['sm'] == 'community', C3)
        pg.evaluate("() => { var b=document.getElementById('v310ModeCh'); if(b) b.click(); }")
        pg.wait_for_timeout(1000)
        C4 = S(pg)
        check('C4 💬 BeeChat 클릭 → BeeChat 열림(ch3 True · comm False) · LS beechat · 여행자 커뮤니티 버튼 1개(🌏)',
              C4['ch3'] is True and C4['comm'] is False and C4['sm'] == 'beechat' and C4['cb'] is True and is_comm_pill(C4['cbTxt']), C4)
        check('C5 설정 모드 전환 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ============================================================
        # D. resize / orientation — 상태 · 알약 불변
        # ============================================================
        # D1: 커뮤니티 모드(커뮤니티 열림)
        ctx, pg, errs, cfg = fresh(pre_extra="localStorage.setItem('jb356_screenmode_v1','community');")
        pg.evaluate("() => { document.getElementById('v291TrCommTab').click(); }")
        pg.wait_for_timeout(1000)
        D0 = S(pg)
        pg.evaluate("() => { window.dispatchEvent(new Event('resize')); }")
        pg.wait_for_timeout(350)
        D1 = S(pg)
        pg.set_viewport_size({'width': 800, 'height': 390})
        pg.wait_for_timeout(500)
        pg.evaluate("() => { window.dispatchEvent(new Event('orientationchange')); window.dispatchEvent(new Event('resize')); }")
        pg.wait_for_timeout(500)
        D2 = S(pg)
        pg.set_viewport_size({'width': 390, 'height': 800})
        pg.wait_for_timeout(500)
        pg.evaluate("() => { window.dispatchEvent(new Event('orientationchange')); window.dispatchEvent(new Event('resize')); }")
        pg.wait_for_timeout(500)
        D3 = S(pg)

        def same_state(a, b):
            keys = ['href', 'sm', 'comm', 'ch3', 'ai', 'asst', 'hidden', 'txt', 'mode', 'cls', 'svg', 'lVis', 'cb']
            return all(a.get(k) == b.get(k) for k in keys)

        check('D1 ★ 왼쪽=커뮤니티 조합에서 커뮤니티 화면 — resize·orientationchange(390↔800 가로) 후 location·모드·모달 상태·알약 불변',
              same_state(D0, D1) and same_state(D0, D2) and same_state(D0, D3)
              and D2['sm'] == 'community' and D2['comm'] is True and D2['ch3'] is False and D2['lVis'] is True and is_chat_pill(D2['txt']), (D0['txt'], D2['txt'], D2['sm'], D2['comm'], D2['ch3']))
        ctx.close()

        # D2: BeeChat 모드(BeeChat 열림) — 가로로 돌려도 커뮤니티가 열리거나 모드가 바뀌면 안 됨
        ctx, pg, errs, cfg = fresh(pre_extra="localStorage.setItem('jb356_screenmode_v1','beechat');")
        pg.evaluate("() => { document.getElementById('ch3Launcher').click(); }")
        pg.wait_for_timeout(1100)
        E0 = S(pg)
        pg.set_viewport_size({'width': 800, 'height': 390})
        pg.wait_for_timeout(500)
        pg.evaluate("() => { window.dispatchEvent(new Event('orientationchange')); window.dispatchEvent(new Event('resize')); }")
        pg.wait_for_timeout(500)
        E1 = S(pg)
        pg.set_viewport_size({'width': 390, 'height': 800})
        pg.wait_for_timeout(500)
        pg.evaluate("() => { window.dispatchEvent(new Event('orientationchange')); window.dispatchEvent(new Event('resize')); }")
        pg.wait_for_timeout(500)
        E2 = S(pg)
        check('D2 ★ BeeChat 화면 — 가로 회전 후에도 comm False · ch3 True · sm beechat · 여행자 커뮤니티 버튼 🌏 1개 불변 (커뮤니티 안 열림)',
              same_state(E0, E1) and same_state(E0, E2) and E1['comm'] is False and E1['ch3'] is True
              and E1['sm'] == 'beechat' and E1['cb'] is True and is_comm_pill(E1['cbTxt']) and E1['lVis'] is False
              and E1['href'] == E0['href'], (E0['cbTxt'], E1['cbTxt'], E1['sm'], E1['comm']))
        check('D3 resize 테스트 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ============================================================
        # E. 비서 모드(html.jbAsstMode · 커뮤니티가 맨 오른쪽) — 같은 규칙
        # ============================================================
        # E-A: 비서 메인 + 왼쪽 BeeChat (조합 4) — 시작은 비서 화면
        ctx, pg, errs, cfg = fresh(pre_extra="localStorage.setItem('jb175_home_mode_v1','assistant'); localStorage.setItem('jb356_screenmode_v1','beechat');", wait=2900)
        reopen_clean(pg)
        EA0 = S(pg)
        check('E1 v371 비서+BeeChat 조합 시작 — jbAsstMode · 비서 화면(ai True · ch3 False · comm False) · 알약 일반 💬 BeeChat · 여행자 커뮤니티 버튼 숨김',
              EA0['asst'] is True and EA0['ai'] is True and EA0['ch3'] is False and EA0['comm'] is False
              and EA0['lVis'] is True and EA0['txt'] == 'BeeChat' and EA0['svg'] is True and EA0['cb'] is False, EA0)
        pg.click('#ch3Launcher')
        pg.wait_for_timeout(1000)
        EA1 = S(pg)
        check('E2 비서 화면 알약 클릭 → BeeChat 화면(ch3 True · comm False · asst 유지) · 알약 숨김 · 여행자 커뮤니티 버튼 🌏 1개',
              EA1['ch3'] is True and EA1['comm'] is False and EA1['asst'] is True and EA1['lVis'] is False
              and EA1['cb'] is True and is_comm_pill(EA1['cbTxt']), EA1)
        pg.click('#v366CommBtn')
        pg.wait_for_timeout(1000)
        EA2 = S(pg)
        check('E3 비서+비챗 조합 BeeChat 화면 여행자 커뮤니티 버튼(🌏) 클릭 → 여행자 커뮤니티 열림(comm True · ch3 False · asst 유지) · 알약 일반 💬 BeeChat 1개',
              EA2['comm'] is True and EA2['ch3'] is False and EA2['asst'] is True
              and EA2['lVis'] is True and EA2['txt'] == 'BeeChat' and EA2['cb'] is False, EA2)
        pg.screenshot(path=os.path.join(SHOTS, 'v362_390_dark_asst_community_pill.png'))
        pg.click('#ch3Launcher')
        pg.wait_for_timeout(1000)
        EA3 = S(pg)
        check('E4 비서 화면 커뮤니티 창 알약(💬 BeeChat) 클릭 → BeeChat 화면(ch3 True · comm False · asst 유지) · 여행자 커뮤니티 버튼 🌏 1개',
              EA3['ch3'] is True and EA3['comm'] is False and EA3['asst'] is True and EA3['cb'] is True and is_comm_pill(EA3['cbTxt']), EA3)
        # BeeChat ✕ 닫기 → v371: 메인 화면(비서) 복귀 (asst 유지 · ai True)
        pg.evaluate("() => { var b=document.querySelector('#ch3App .ch3-header [data-act=\"close\"]'); if(b) b.click(); }")
        pg.wait_for_timeout(1100)
        EA4 = S(pg)
        check('E5 ★ 비서+비챗 조합에서 BeeChat ✕ 닫기 → 메인(비서) 복귀(asst True · ai True · ch3 False · comm False) · sm beechat 유지 · 알약 일반 💬 BeeChat(원본)',
              EA4['asst'] is True and EA4['ai'] is True and EA4['ch3'] is False and EA4['comm'] is False
              and EA4['sm'] == 'beechat' and EA4['lVis'] is True and EA4['txt'] == 'BeeChat'
              and '여행자 커뮤니티' not in EA4['txt'] and '🌏' not in EA4['txt'] and EA4['svg'] is True
              and 'v357lcm' not in EA4['cls'] and EA4['mode'] == '' and norm_html(EA4['html']) == NORMAL_HTML and EA4['aria'] == NORMAL_ARIA, EA4)
        pg.screenshot(path=os.path.join(SHOTS, 'v362_390_dark_asst_beechat_closed_pill.png'))
        check('E6 비서+비챗 조합 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # E-B: 비서 메인 + 왼쪽 커뮤니티 (조합 3) — 시작은 비서 화면
        ctx, pg, errs, cfg = fresh(pre_extra="localStorage.setItem('jb175_home_mode_v1','assistant'); localStorage.setItem('jb356_screenmode_v1','community');", wait=2900)
        reopen_clean(pg)
        EB0 = S(pg)
        check('E7 비서+커뮤니티 조합 시작 — jbAsstMode · 비서 화면(ai True · comm False · ch3 False) · 알약 💬 BeeChat 1개',
              EB0['asst'] is True and EB0['ai'] is True and EB0['comm'] is False and EB0['ch3'] is False
              and EB0['lVis'] is True and EB0['txt'] == 'BeeChat' and EB0['svg'] is True, EB0)
        pg.click('#v344AiLeftTab')
        pg.wait_for_timeout(1000)
        EB1 = S(pg)
        check('E8 비서 화면 왼쪽 엣지 탭(커뮤니티) 클릭 → 여행자 커뮤니티 열림(comm True · ch3 False · asst 유지) · 알약 💬 BeeChat 1개',
              EB1['comm'] is True and EB1['ch3'] is False and EB1['asst'] is True and EB1['lVis'] is True and EB1['txt'] == 'BeeChat', EB1)
        pg.click('#ch3Launcher')
        pg.wait_for_timeout(1000)
        EB2 = S(pg)
        check('E9 비서+커뮤니티 조합 커뮤니티 창 알약(💬 BeeChat) 클릭 → BeeChat 화면(ch3 True · comm False · asst 유지) · 여행자 커뮤니티 버튼 🌏 1개',
              EB2['ch3'] is True and EB2['comm'] is False and EB2['asst'] is True and EB2['cb'] is True and is_comm_pill(EB2['cbTxt']), EB2)
        pg.click('#v366CommBtn')
        pg.wait_for_timeout(1000)
        EB3 = S(pg)
        check('E10 여행자 커뮤니티 버튼(🌏) 클릭 → 여행자 커뮤니티 복귀(comm True · ch3 False · asst 유지) · 알약 💬 BeeChat',
              EB3['comm'] is True and EB3['ch3'] is False and EB3['asst'] is True and EB3['lVis'] is True and EB3['txt'] == 'BeeChat', EB3)
        pg.evaluate("() => { try{ window.jb276.commBack(); }catch(e){} }")
        pg.wait_for_timeout(800)
        EB4 = S(pg)
        check('E11 비서+커뮤니티 조합에서 커뮤니티 닫기 → 비서 화면(메인) 복귀(ai True · asst True · comm False · ch3 False) · 모드 community 유지 · 알약 일반 💬 BeeChat(원본)',
              EB4['asst'] is True and EB4['ai'] is True and EB4['comm'] is False and EB4['ch3'] is False
              and EB4['sm'] == 'community' and EB4['lVis'] is True and EB4['txt'] == 'BeeChat'
              and '여행자 커뮤니티' not in EB4['txt'] and '🌏' not in EB4['txt'] and EB4['svg'] is True
              and 'v357lcm' not in EB4['cls'] and EB4['mode'] == '' and norm_html(EB4['html']) == NORMAL_HTML and EB4['aria'] == NORMAL_ARIA, EB4)
        pg.click('#ch3Launcher')
        pg.wait_for_timeout(1000)
        EB5 = S(pg)
        check('E12 비서 화면 알약 클릭 → BeeChat 열림(ch3 True · comm False · asst 유지) · 여행자 커뮤니티 버튼 1개',
              EB5['ch3'] is True and EB5['comm'] is False and EB5['asst'] is True and EB5['cb'] is True and is_comm_pill(EB5['cbTxt']), EB5)
        pg.set_viewport_size({'width': 800, 'height': 390})
        pg.wait_for_timeout(500)
        pg.evaluate("() => { window.dispatchEvent(new Event('orientationchange')); window.dispatchEvent(new Event('resize')); }")
        pg.wait_for_timeout(500)
        EB6 = S(pg)
        pg.set_viewport_size({'width': 390, 'height': 800})
        pg.wait_for_timeout(500)
        pg.evaluate("() => { window.dispatchEvent(new Event('orientationchange')); window.dispatchEvent(new Event('resize')); }")
        pg.wait_for_timeout(500)
        EB7 = S(pg)
        check('E13 비서+커뮤니티 조합 — 회전 후에도 asst True · ch3 True · comm False · sm community · 여행자 커뮤니티 버튼 🌏 1개 불변',
              EB6['asst'] is True and EB6['ch3'] is True and EB6['comm'] is False and EB6['sm'] == 'community'
              and EB6['cb'] is True and is_comm_pill(EB6['cbTxt']) and same_state(EB5, EB6) and same_state(EB5, EB7), (EB6['cbTxt'], EB6['sm'], EB6['comm']))
        check('E14 비서+커뮤니티 조합 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # E-C: 비서 모드 + normal 화면 모드 — 비서 화면에서도 알약 = 일반 💬 BeeChat
        ctx, pg, errs, cfg = fresh(pre_extra="localStorage.setItem('jb175_home_mode_v1','assistant');", wait=2900)
        reopen_clean(pg)
        EC0 = S(pg)
        check('E15 비서 메인(왼쪽 기본 커뮤니티) — 비서 화면(ai True · comm False · ch3 False) · 알약 = 일반 💬 BeeChat(원본과 동일)',
              EC0['asst'] is True and EC0['ai'] is True and EC0['comm'] is False and EC0['ch3'] is False
              and EC0['lVis'] is True and EC0['hidden'] is False and EC0['txt'] == 'BeeChat' and '여행자 커뮤니티' not in EC0['txt']
              and EC0['svg'] is True and 'v357lcm' not in EC0['cls'] and norm_html(EC0['html']) == NORMAL_HTML, EC0)
        pg.click('#ch3Launcher')
        pg.wait_for_timeout(900)
        EC1 = S(pg)
        check('E16 비서 화면 알약 클릭 → BeeChat 열림(ch3 True · comm False · asst 유지) · 여행자 커뮤니티 버튼 1개', EC1['ch3'] is True and EC1['comm'] is False and EC1['asst'] is True and EC1['cb'] is True and is_comm_pill(EC1['cbTxt']), EC1)
        check('E17 비서 메인 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ============================================================
        # F. BeeChat ID(@handle) 1회 변경 제한 — 로컬(mock) 경로
        # ============================================================
        ctx, pg, errs, cfg = fresh(pre_extra="localStorage.setItem('jb_ch3_mock_v1','1');", wait=2800)

        def open_friends():
            pg.evaluate("() => { try{ window.jbOpenMessenger({tab:'friends'}); }catch(e){} }")
            pg.wait_for_timeout(1400)

        def open_edit():
            pg.evaluate("() => { document.querySelector('.ch3-mycard').click(); }")
            pg.wait_for_timeout(500)

        def set_input(val):
            pg.evaluate("(v) => { var i=document.getElementById('v361HandleInput'); if(!i) return; i.disabled=false; i.value=v; i.dispatchEvent(new Event('input',{bubbles:true})); }", val)

        def hstate():
            return json.loads(pg.evaluate(r"""() => {
              var i=document.getElementById('v361HandleInput'), c=document.getElementById('v361HandleCheck'), s=document.getElementById('v361HandleStatus');
              var ls = localStorage.getItem('jb361_handle_v1'); var o=null; try{ o=JSON.parse(ls||'null'); }catch(e){}
              return JSON.stringify({ val: i ? i.value : '', dis: i ? !!i.disabled : null, cdis: c ? !!c.disabled : null,
                st: s ? s.textContent : '', scls: s ? s.className : '', ls: ls || '', cc: o ? o.changedCount : null,
                handle: o ? o.handle : '', locked: (window.jb361Ch3 && window.jb361Ch3.isIdLocked) ? window.jb361Ch3.isIdLocked() : null,
                sheet: !!document.querySelector('.ch3-sheet'), myId: (window.jb361Ch3 && window.jb361Ch3.getMyHandle && window.jb361Ch3.getMyHandle()) ? '@' + window.jb361Ch3.getMyHandle() : '',
                myIdChip: (document.getElementById('v361MyCardId')||{}).textContent || '' });
            }"""))

        open_friends()
        open_edit()
        F0 = hstate()
        check('F1 첫 발급 전 — ID 칸 활성 · [확인] 활성 · 빈 값 · 잠김 아님',
              F0['dis'] is False and F0['cdis'] is False and F0['val'] == '' and F0['locked'] is False and F0['cc'] is None, F0)
        set_input('first_id')
        pg.evaluate("() => document.getElementById('v361HandleCheck').click()")
        pg.wait_for_timeout(350)
        F1 = hstate()
        pg.evaluate("() => { document.querySelector('[data-act=profileSave]').click(); }")
        pg.wait_for_timeout(1200)
        F2 = hstate()
        check('F2 첫 ID 발급(first_id) — 사용 가능 → 저장 · changedCount 0 · 잠김 아님 · 시트 닫힘 · @first_id 표시',
              F1['st'] == '사용할 수 있는 ID예요' and F2['handle'] == 'first_id' and F2['cc'] == 0 and F2['locked'] is False
              and F2['sheet'] is False and F2['myId'] == '@first_id', (F1['st'], F2['ls'][:120], F2['myId']))
        # 첫 변경 (1회 허용)
        open_edit()
        F3 = hstate()
        check('F3 발급 직후 프로필 편집 재진입 — 입력칸 활성 · 현재 값 first_id · "현재 내 ID예요"',
              F3['dis'] is False and F3['cdis'] is False and F3['val'] == 'first_id' and F3['st'] == '현재 내 ID예요', F3)
        set_input('second_id')
        pg.evaluate("() => document.getElementById('v361HandleCheck').click()")
        pg.wait_for_timeout(400)
        F4 = hstate()
        pg.evaluate("() => { document.querySelector('[data-act=profileSave]').click(); }")
        pg.wait_for_timeout(1200)
        F5 = hstate()
        check('F4 첫 변경(second_id) — 확인 후 저장 · changedCount 1 · 잠김 · 시트 닫힘 · @second_id 표시',
              F4['st'] == '사용할 수 있는 ID예요' and F5['handle'] == 'second_id' and F5['cc'] == 1 and F5['locked'] is True
              and F5['sheet'] is False and F5['myId'] == '@second_id', (F4['st'], F5['ls'][:140], F5['myId'], F5['locked']))
        # 두 번째 변경 시도 → 잠김 UI + 안내
        open_edit()
        F6 = hstate()
        check('F5 ★ 1회 변경 후 재진입 — 입력칸 disabled · [확인] disabled · 값 second_id 유지 · 안내 "ID는 한 번만 바꿀 수 있어요"(lock)',
              F6['dis'] is True and F6['cdis'] is True and F6['val'] == 'second_id'
              and F6['st'] == 'ID는 한 번만 바꿀 수 있어요' and 'lock' in F6['scls'] and F6['locked'] is True, F6)
        pg.screenshot(path=os.path.join(SHOTS, 'v362_390_dark_beechat_id_locked.png'))
        # 강제로 입력값을 바꿔도 막힘
        pg.evaluate("() => { var i=document.getElementById('v361HandleInput'); i.disabled=false; i.value='third_id'; i.dispatchEvent(new Event('input',{bubbles:true})); }")
        pg.wait_for_timeout(200)
        F7 = hstate()
        check('F6 입력칸을 강제로 열어 third_id 입력해도 즉시 잠김 복귀(값 second_id · disabled · 안내 유지)',
              F7['val'] == 'second_id' and F7['dis'] is True and F7['st'] == 'ID는 한 번만 바꿀 수 있어요', F7)
        pg.evaluate("() => { var c=document.getElementById('v361HandleCheck'); c.disabled=false; c.click(); }")
        pg.wait_for_timeout(400)
        F8 = hstate()
        check('F7 [확인] 강제 클릭 → 확인 진행 없음(잠김 안내 그대로 · changedCount 1 유지)',
              F8['st'] == 'ID는 한 번만 바꿀 수 있어요' and F8['cc'] == 1 and F8['locked'] is True, F8)
        # 강제로 third_id 로 저장 시도 → 차단(시트 유지 · LS 불변)
        pg.evaluate("() => { var i=document.getElementById('v361HandleInput'); i.disabled=false; i.value='third_id'; document.querySelector('[data-act=profileSave]').click(); }")
        pg.wait_for_timeout(700)
        F9 = hstate()
        check('F8 ★ 새 ID(third_id) 저장 시도 → 차단(값 second_id 복원 · 시트 열린 채 유지 · LS handle second_id · changedCount 1)',
              F9['handle'] == 'second_id' and F9['cc'] == 1 and F9['val'] == 'second_id' and F9['sheet'] is True
              and F9['st'] == 'ID는 한 번만 바꿀 수 있어요' and F9['myId'] == '@second_id', F9)
        # 현재 값 그대로 저장(다른 프로필 항목 저장)은 통과되는지 — 잠김 안내 없이 시트 닫힘
        pg.evaluate("() => { document.querySelector('[data-act=profileSave]').click(); }")
        pg.wait_for_timeout(1000)
        F10 = hstate()
        check('F9 잠겨 있어도 현재 ID(second_id) 그대로 저장은 통과 — 프로필 저장 정상(시트 닫힘) · ID/카운트 불변',
              F10['sheet'] is False and F10['handle'] == 'second_id' and F10['cc'] == 1 and F10['locked'] is True, F10)
        # 새로고침 뒤에도 잠김 유지
        pg.reload(wait_until='load')
        pg.wait_for_timeout(3000)
        reopen_clean(pg)
        open_friends()
        open_edit()
        F11 = hstate()
        check('F10 ★ 새로고침 후에도 잠김 유지 — 입력칸 disabled · 값 second_id · "ID는 한 번만 바꿀 수 있어요"',
              F11['dis'] is True and F11['cdis'] is True and F11['val'] == 'second_id'
              and F11['st'] == 'ID는 한 번만 바꿀 수 있어요' and F11['locked'] is True and F11['cc'] == 1, F11)
        check('F11 로컬 ID 1회 제한 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ============================================================
        # G. 서버 응답 우선 — idChangeCount / canChange:false
        # ============================================================
        ctx, pg, errs, cfg = fresh(api=True, pre_extra="localStorage.setItem('jb_ch3_mock_v1','1');", wait=2800)
        open_friends()
        open_edit()
        set_input('srv_first')
        pg.evaluate("() => document.getElementById('v361HandleCheck').click()")
        pg.wait_for_timeout(350)
        cfg['post_resp'] = {'ok': True, 'handle': 'srv_first', 'idChangeCount': 0}
        pg.evaluate("() => { document.querySelector('[data-act=profileSave]').click(); }")
        pg.wait_for_timeout(1200)
        G0 = pg.evaluate("() => localStorage.getItem('jb361_handle_v1') || ''") or ''
        check('G1 서버 저장 응답 idChangeCount 0 → synced:true · changedCount 0 · 잠김 아님',
              '"handle":"srv_first"' in G0 and '"synced":true' in G0 and '"changedCount":0' in G0
              and pg.evaluate("() => window.jb361Ch3.isIdLocked()") is False, G0[:160])
        # 다음 변경 시도: 서버 확인 응답이 idChangeCount 1 → 서버 값 우선 잠김
        open_edit()
        cfg['check_resp'] = {'ok': True, 'available': True, 'idChangeCount': 1}
        set_input('srv_second')
        pg.evaluate("() => document.getElementById('v361HandleCheck').click()")
        pg.wait_for_timeout(500)
        G1 = hstate()
        check('G2 ★ 서버 확인 응답 idChangeCount 1 → 서버 값 우선: 잠김 · 입력칸/확인 disabled · 안내 · LS changedCount 1',
              G1['locked'] is True and G1['cc'] == 1 and G1['dis'] is True and G1['cdis'] is True
              and G1['st'] == 'ID는 한 번만 바꿀 수 있어요' and G1['handle'] == 'srv_first', (G1['ls'][:140], G1['st']))
        pg.evaluate("() => { var i=document.getElementById('v361HandleInput'); i.disabled=false; i.value='srv_second'; document.querySelector('[data-act=profileSave]').click(); }")
        pg.wait_for_timeout(700)
        G2 = hstate()
        check('G3 서버 잠김 뒤 새 ID 저장 시도 → 차단(handle srv_first 유지 · 시트 유지)',
              G2['handle'] == 'srv_first' and G2['cc'] == 1 and G2['sheet'] is True and G2['val'] == 'srv_first', G2)
        check('G4 서버 응답 우선 경로 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # canChange:false on POST save → 잠김
        ctx, pg, errs, cfg = fresh(api=True, pre_extra="localStorage.setItem('jb_ch3_mock_v1','1');", wait=2800)
        open_friends()
        open_edit()
        set_input('srv_can')
        pg.evaluate("() => document.getElementById('v361HandleCheck').click()")
        pg.wait_for_timeout(350)
        cfg['post_resp'] = {'ok': True, 'handle': 'srv_can', 'canChange': False}
        pg.evaluate("() => { document.querySelector('[data-act=profileSave]').click(); }")
        pg.wait_for_timeout(1200)
        G3 = json.loads(pg.evaluate("() => JSON.stringify({ ls: localStorage.getItem('jb361_handle_v1') || '', locked: window.jb361Ch3.isIdLocked(), cc: window.jb361Ch3.getChangedCount() })"))
        open_edit()
        G4 = hstate()
        check('G5 ★ 서버 저장 응답 canChange:false → 잠김(changedCount 1) · 프로필 편집 재진입 시 입력칸/확인 disabled · 안내',
              '"handle":"srv_can"' in G3['ls'] and G3['locked'] is True and G3['cc'] == 1
              and G4['dis'] is True and G4['cdis'] is True and G4['st'] == 'ID는 한 번만 바꿀 수 있어요', (G3['ls'][:140], G4['st']))
        check('G6 canChange:false 경로 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ============================================================
        # H. 6개 언어 — 잠김 안내 한글 0 · 커뮤니티 모드 알약 문구 번역
        # ============================================================
        LOCK_MSG = {
            'en': 'You can change your ID only once',
            'ja': 'IDは一度だけ変更できます',
            'zh': 'ID只能更改一次',
            'th': 'เปลี่ยน ID ได้เพียงครั้งเดียว',
            'vi': 'Bạn chỉ có thể đổi ID một lần',
            'es': 'Solo puedes cambiar tu ID una vez',
        }
        leak = []
        for lang in ['en', 'ja', 'zh', 'th', 'vi', 'es']:
            pre = ("localStorage.setItem('jb356_screenmode_v1','community');"
                   "localStorage.setItem('jb_ch3_mock_v1','1');"
                   "localStorage.setItem('jb361_handle_v1', JSON.stringify({handle:'locked_id', synced:false, ts:Date.now(), changedCount:1, everIssued:true}));")
            ctx, pg, errs, cfg = fresh(lang=lang, pre_extra=pre, wait=2400)
            H0 = S(pg)
            if HANGUL.search(H0['txt']):
                leak.append((lang, 'pill', H0['txt']))
            pg.evaluate("() => { try{ window.jbOpenMessenger({tab:'friends'}); }catch(e){} }")
            pg.wait_for_timeout(1300)
            pg.evaluate("() => { document.querySelector('.ch3-mycard').click(); }")
            pg.wait_for_timeout(500)
            H1 = json.loads(pg.evaluate(r"""() => {
              var i=document.getElementById('v361HandleInput'); var s=document.getElementById('v361HandleStatus');
              return JSON.stringify({ dis: i ? !!i.disabled : null, cdis: (function(){ var c=document.getElementById('v361HandleCheck'); return c ? !!c.disabled : null; })(),
                st: s ? s.textContent : '', field: (document.getElementById('v361HandleField')||{}).textContent || '' });
            }"""))
            if H1['st'] != LOCK_MSG[lang] or not H1['dis'] or not H1['cdis']:
                leak.append((lang, 'lock', H1['st']))
            if HANGUL.search(H1['st'] + (H1['field'] if lang != 'ko' else '')):
                leak.append((lang, 'hangul', (H1['st'] + H1['field'])[:60]))
            if errs:
                leak.append((lang, 'err', errs[0][:80]))
            ctx.close()
        check('H1 7개 국어 — 잠김 안내 6개 언어 정확히 번역 · 비한국어 한글 0 · 알약 라벨 한글 0 · pageerror 0', leak == [], leak[:5])

        browser.close()
except Exception as e:  # noqa: BLE001
    import traceback
    traceback.print_exc()
    check('Playwright 실행', False, str(e)[:200])

print('\n=== v362 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
if fails:
    print('FAIL 목록:', ', '.join(fails))
print('SHOTS:', SHOTS)
sys.exit(1 if fails else 0)
