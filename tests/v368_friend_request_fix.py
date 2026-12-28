#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v368 검사 — June bee v368 (1.0.173 / versionCode 368)
  A. 밀기(↑)·당기기(↓) 카드의 [친구 요청 보내기] — 실제 POST /ch3/friends/request · card.userId/최상위 userId · @handle 표시 · 성공 「신청함」 · 실패 토스트
  B. 친구 신청 실패 삼킴 제거 — 세션 있으면 기기 저장 금지 · 409 detail·404·401·403·네트워크별 7개 국어 토스트 · 실패 시 state.requested 유지 안 함
  C. 친구 검색 — 세션 있을 때 실패/타임아웃이어도 샘플(SAMPLE_DIR) 미노출 · "서버에 연결하지 못했어요 · 다시 시도" + [다시 시도] · tooShort "2자 이상 입력해 주세요"
  D. 받은 친구 요청 빈 상태 한 줄 · 검색 결과 카드 신청 상태(서버 기준) · Bee ID 탭 오류 표시
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v368_friend_request_fix.py
"""
import json, os, re, sys, hashlib, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = os.path.join(os.path.dirname(ROOT), 'v368-shots')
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
        FAIL += 1; FAILED.append(name); print('  FAIL ' + name + ('   ' + str(detail)[:400] if detail != '' else ''))

def mod(f): return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

html = open(INDEX, encoding='utf-8').read()
NOTICES = mod('notices.js')
GRADLE_TXT = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
MANIFEST = open(os.path.join(ROOT, 'android/app/src/main/AndroidManifest.xml'), encoding='utf-8').read()
V160 = mod('v160-i18n.js'); V349F = mod('v349-fixes.js'); V342B = mod('v342-beechat-error-report.js')
CH3ID = mod('v361-beechat-id.js'); V347B = mod('v347-beechat.js'); CH3 = mod('ch3-messenger.js'); ADD = mod('v363-beechat-add.js')
GEMS = mod('v347-gems.js'); AUTH = mod('v367-beechat-auth.js')

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

# ============================================================
print('\n[⓪ 버전 1.0.173 / 368 · index 용량 · 미러 · 권한 · esprima · 공지]')
# ============================================================
check('⓪-1 build.gradle.kts versionCode 382 · versionName "1.0.182"',
      re.search(r'versionCode\s*=\s*382\b', GRADLE_TXT) is not None and 'versionName = "1.0.182"' in GRADLE_TXT)
check('⓪-2 index.html 버전 — 1.0.173 푸터 2곳 · V265_VERSION 176 · V265_VERSION_CODE 368 · 1.0.167 잔존 0',
      html.count('June bee Version 1.0.182') == 2
      and "var V265_VERSION = '1.0.' + '182', V265_VERSION_CODE = 382;" in html
      and "if(!ver) ver = '1.0.' + '182';" in html and '1.0.167' not in html)
check('⓪-3 v160 appVersion 1.0.173 (7개) · v349 verFallback 1.0.173 · v342 오류보고 1.0.173/368',
      V160.count('June bee Version 1.0.182') == 7 and 'June bee Version 1.0.182' in V349F
      and "var VERSION = '1.0.182', VERSION_CODE = 382;" in V342B)
check('⓪-4 모듈 VERSION 368 — v361-beechat-id · v347-beechat · v363-beechat-add · v367-beechat-auth · 잔존 VERSION = 367 0',
      'var VERSION = 373;' in CH3ID and 'var VERSION = 373;' in ADD and 'var VERSION = 373;' in AUTH
      and all(('var VERSION = 367;' not in mod(f)) and ('version: 367,' not in mod(f)) and ('version: 367 ' not in mod(f))
              for f in os.listdir(MOD_DIR) if f.endswith('.js')))
size = len(html.encode('utf-8'))
check('⓪-5 index.html ≤ 4,290,000 B (%d B · 여유 %d B) · 신규 script 태그 0' % (size, 4290000 - size),
      size <= 4290000 and '<script src="modules/v368' not in html)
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
        ok_n = False; det_n.append(lg + ':v368not2nd')
check('⓪-10 notices v376 카드 7개 국어 맨 위 · v375 카드 바로 아래 · 비한국어 한글 0', ok_n, det_n)

# ============================================================
print('\n[① 정적 — v347 밀기·당기기 [친구 요청 보내기] 실요청]')
# ============================================================
check('①-1 #v347AirReq 리스너가 toast+closeModal 이 아니라 airSendRequest(uid) 를 부른다',
      "byId('v347AirReq').addEventListener('click', function(ev){ try{ ev.preventDefault(); }catch(e0){} airSendRequest(uid); });" in V347B
      and "function airSendRequest(uid){" in V347B
      and "toast(t('reqSent')); closeModal();" not in V347B)
check('①-2 응답의 card.userId · 최상위 userId · card.handle · 최상위 handle 을 쓴다',
      "var uid = String(card.userId || (top && top.userId) || '');" in V347B
      and "var hd = String(card.handle || (top && top.handle) || '');" in V347B
      and "if(c) finish(c, j); else finish(null);" in V347B
      and "stt.setAttribute('data-v347-uid', uid);" in V347B)
check('①-3 카드에 @handle 표시(#v347AirMeta) · style(.v347airmeta)',
      "meta.id = 'v347AirMeta'" in V347B and "<b>@' + esc(hd)" in V347B and '.v347airmeta{' in V347B)
check('①-4 back 요청 POST /friends/request + 공용 구현(jb361Ch3.requestFriend) 우선 · Bearer 헤더(airHeaders)',
      "window.jb361Ch3.requestFriend(uid, function(ok, reason){" in V347B
      and "apiBase() + '/friends/request'" in V347B
      and "function airHeaders(){" in V347B and "h['Authorization'] = 'Bearer ' + tk;" in V347B
      and "headers: airHeaders()" in V347B and 'headers: hd1' not in V347B)
check('①-5 성공 → 버튼 disabled · 「신청함」(reqDone) · 실패는 already_requested/already_friends→신청함, 그 밖은 이유별 토스트',
      "btn.disabled = true; btn.textContent = t('reqDone');" in V347B
      and "if(reason === 'already_requested' || reason === 'already_friends'){ markDone(); return; }" in V347B
      and "if(reason === 'network') toast(t('reqNetwork'));" in V347B
      and "reqDone:{ko:'신청함'" in V347B)
v347_rows = dict((m.group(1), m.group(2)) for m in re.finditer(r"^\s{4}(\w+):\{(ko:'.*?)\},?$", V347B, re.M))
need_v347 = ['reqDone', 'reqFail', 'reqNetwork', 'reqAlreadyFriends', 'reqIncoming', 'reqNotFound', 'reqUnauthorized', 'reqBlocked']
leak347 = []
for k in need_v347:
    row = None
    mm = re.search(r"^\s{4}" + k + r":\{(.*)\},?$", V347B, re.M)
    if not mm: leak347.append(k + ':missing'); continue
    body = mm.group(1)
    for lg in LANGS:
        lm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", body)
        if not lm: leak347.append(k + ':' + lg + ':missing')
        elif lg != 'ko' and HANGUL.search(lm.group(1)): leak347.append(k + ':' + lg + ':hangul')
check('①-6 v347 새 문구 8키 7개 국어 · 비한국어 한글 0', leak347 == [], leak347[:8])

# ============================================================
print('\n[② 정적 — v361 친구 신청 실패 처리 · 검색 오류 상태]')
# ============================================================
check('②-1 requestFriend — 세션 있으면 실패를 localSave 로 삼키지 않는다 (실패 시 reqLocalSet 없음)',
      'function requestFriend(uid, cb){' in CH3ID
      and 'if(!hasSession){ localSave(); return; }' in CH3ID
      and 'function localSave(){' in CH3ID and "if(!hasSession){ localSave(); return; }" in CH3ID
      and CH3ID.find('function finish(ok, reason){') > CH3ID.find('if(!hasSession){ localSave(); return; }'))
check('②-2 성공 시 markRequested(uid) · state.requested[uid]=true · 실패(already_requested 제외) 시 state.requested 를 만들지 않는다',
      "if(ok){\n        markRequested(uid);" in CH3ID
      and "} else if(reason === 'already_requested'){" in CH3ID
      and "markRequested(uid);" in CH3ID
      and "if(st){ if(!st.requested) st.requested = {}; try{ st.requested[uid] = true; }catch(e0){} }" in CH3ID)
check('②-3 409 detail 4종 · 404 · 401 · 403 · 네트워크 매핑 (reqReason)',
      "if(detail === 'already_requested') return 'already_requested';" in CH3ID
      and "if(detail === 'already_friends') return 'already_friends';" in CH3ID
      and "if(detail === 'incoming_request_exists') return 'incoming_request_exists';" in CH3ID
      and "if(detail === 'declined_before') return 'declined_before';" in CH3ID
      and "|| err === 'not_found') return 'not_found';" in CH3ID
      and "|| err === 'unauthorized') return 'unauthorized';" in CH3ID
      and "|| err === 'blocked') return 'blocked';" in CH3ID
      and "return 'network';" in CH3ID)
need_ch3id = ['searchFail', 'searchRetry', 'searchTooShort', 'reqAlreadySent', 'reqAlreadyFriends', 'reqIncoming', 'reqDeclined', 'reqNotFound', 'reqUnauthorized', 'reqBlocked', 'reqNetwork', 'reqFail']
leak_id = []
for k in need_ch3id:
    mm = re.search(r"^\s{4}" + k + r":\{(.*)\},?$", CH3ID, re.M)
    if not mm: leak_id.append(k + ':missing'); continue
    for lg in LANGS:
        lm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mm.group(1))
        if not lm: leak_id.append(k + ':' + lg + ':missing')
        elif lg != 'ko' and HANGUL.search(lm.group(1)): leak_id.append(k + ':' + lg + ':hangul')
check('②-4 v361 새 문구 12키 7개 국어 · 비한국어 한글 0', leak_id == [], leak_id[:8])
check('②-5 doRequest 는 requestFriend 로 위임 · 세션이 있으면 기기에 남은 옛 신청 기록 무시(isRequestedUid)',
      "function doRequest(uid){\n    uid = String(uid || '');\n    if(!uid) return;\n    requestFriend(uid, null);\n  }" in CH3ID
      and "if(apiToken()) return false;" in CH3ID)
check('②-6 doSearch — hadSession 캡처 · 세션 모드 실패는 useError (SAMPLE_DIR 폴백 금지) · mock 만 useLocal',
      'var hadSession = !!apiToken();' in CH3ID
      and "function fail(){ if(hadSession) useError(); else useLocal(); }" in CH3ID
      and "if(hadSession && qn.length < 2){ useTooShort(); return; }" in CH3ID
      and "if(j.tooShort === true){ useTooShort(); return; }" in CH3ID
      and "SEARCH.src = 'error';" in CH3ID and "SEARCH.note = tr('searchFail');" in CH3ID
      and "SEARCH.src = 'server'; SEARCH.done = true;\n      SEARCH.note = tr('searchTooShort');" in CH3ID)
check('②-7 오류 상태 카드([data-v361-err]) + [다시 시도](data-v361-retry) 버튼 · 클릭 시 doSearch(SEARCH.q)',
      'data-v361-err="1"' in CH3ID and 'data-v361-retry="1"' in CH3ID
      and "if(rt){ ev.preventDefault(); doSearch(SEARCH.q); return; }" in CH3ID and '.v361srRetry{' in CH3ID)
check('②-8 공용 구현 노출 — requestFriend · reqReasonText · reqReason · markRequested · isRequestedUid',
      'requestFriend: requestFriend, reqReason: reqReason, reqReasonText: reqReasonText, markRequested: markRequested, isRequestedUid: isRequestedUid,' in CH3ID)

# ============================================================
print('\n[③ 정적 — 받은 친구 요청 빈 상태 · Bee ID 탭 오류 표시]')
# ============================================================
check('③-1 친구 탭 「받은 친구 요청」 칸은 항상 보이고 비면 #v368NoFriendReq "받은 친구 요청이 없어요"',
      'data-v368-reqsec="1"' in CH3 and "html += '<div class=\"ch3-empty\" id=\"v368NoFriendReq\">' + esc(t('noFriendRequests')) + '</div>';" in CH3
      and 'if (state.requests.length) {' in CH3)
nf = re.search(r"noFriendRequests:\s*\{([^}]*)\}", CH3)
nfok = nf is not None and all((lg + ':') in nf.group(1) for lg in LANGS) and not [lg for lg in LANGS if lg != 'ko' and HANGUL.search((re.search(r"(?<![\w])" + lg + r":\s*'((?:[^'\\]|\\.)*)'", nf.group(1)) or type('x', (), {'group': lambda s, i: ''})()).group(1))]
check('③-2 noFriendRequests 7개 국어 · 비한국어 한글 0', nfok, nf.group(1)[:120] if nf else None)
check('③-3 v363 Bee ID 탭 — 검색 오류(src=error) 안내 · 서버 오류 문구 표시 · 세션 있으면 LS_REQ 무시',
      "if(S.src === 'error'){ box.innerHTML = '<div class=\"v363-idempty\" data-v363-err=\"1\">' + esc(S.note || t('resultNone')) + '</div>'; }" in ADD
      and "esc((S.src === 'server' && S.note) ? S.note : t('resultNone'))" in ADD
      and "localStorage.getItem('jb_ch3_session') || localStorage.getItem('jb_ch3_session_v1')) return false;" in ADD)

# ============================================================
print('\n[④ 런타임 — 실브라우저 390×800 다크]')
# ============================================================
try:
    from playwright.sync_api import sync_playwright  # noqa: E402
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
    API = 'https://june-bee-ai.junseongwon544.workers.dev/ch3'
    USERS = [
        {'userId': 'ac_yuki0001', 'nickname': '유키', 'country': 'JP', 'handle': 'yuki_jp', 'avatar': {'type': 'character', 'character': 'coffee'}},
        {'userId': 'ac_mina0002', 'nickname': '미나', 'country': 'KR', 'handle': 'mina_kr', 'avatar': None},
    ]

    with sync_playwright() as p:
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
        browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None)

        def fresh(w=390, lang='ko', theme='dark', session=True, wait=2600, pre_extra=''):
            cfg = {
                'calls': [], 'req_calls': [], 'search_calls': [],
                'search_mode': 'ok', 'search_users': USERS,
                'req_mode': {},            # uid -> (status, body) or 'abort'
                'pull': {'ok': True, 'card': {'nickname': 'Yuki', 'country': 'JP'}, 'userId': 'ac_yuki0001', 'handle': 'yuki_jp'},
                'requests_items': [],
                'profile_handle': 'jun_kr',
            }
            ctx = browser.new_context(viewport={'width': w, 'height': 800}, timezone_id='Asia/Seoul')

            def handler(route):
                u = route.request.url
                method = route.request.method
                if 'june-bee-ai.junseongwon544.workers.dev' not in u:
                    if u.startswith('file://'):
                        route.continue_()
                    else:
                        route.fulfill(status=404, content_type='text/plain', body='blocked')
                    return
                pth = u.split('/ch3', 1)[1] if '/ch3' in u else u
                auth = route.request.headers.get('authorization') or ''
                post = ''
                try: post = route.request.post_data or ''
                except Exception: post = ''
                cfg['calls'].append(method + ' ' + pth + ' | ' + auth)
                if '/users/search' in pth:
                    import urllib.parse as _up
                    q = (_up.parse_qs(_up.urlparse(u).query).get('q') or [''])[0]
                    cfg['search_calls'].append(q)
                    sm = cfg['search_mode']
                    if sm == 'abort':
                        route.abort(); return
                    if sm == 'hang':
                        return   # 응답하지 않음 → 8초 타임아웃 유도
                    if sm == '500':
                        route.fulfill(status=500, content_type='application/json', body=json.dumps({'ok': False, 'error': 'internal'})); return
                    if sm == 'tooshort' or len(q.strip().lstrip('@').lower()) < 2:
                        route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'q': q, 'users': [], 'items': [], 'count': 0, 'limit': 20, 'tooShort': True})); return
                    qn = q.strip().lstrip('@').lower()
                    arr = [x for x in cfg['search_users'] if qn in x['handle'].lower() or qn in x['nickname'].lower()]
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'q': q, 'users': arr, 'items': arr, 'count': len(arr), 'limit': 20}))
                elif '/friends/requests' in pth:
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'items': cfg['requests_items']}))
                elif '/friends/recommended' in pth:
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'items': []}))
                elif pth.rstrip('/').split('?')[0].endswith('/friends/request'):
                    body = {}
                    try: body = json.loads(post or '{}')
                    except Exception: body = {}
                    cfg['req_calls'].append({'uid': body.get('userId', ''), 'auth': auth, 'body': body})
                    uid = body.get('userId', '')
                    mode = cfg['req_mode'].get(uid, cfg['req_mode'].get('*', (200, None)))
                    if mode == 'abort':
                        route.abort(); return
                    st, bd = mode if isinstance(mode, tuple) else (200, None)
                    if bd is None: bd = {'ok': True, 'state': 'pending', 'request': {'from': 'ac_me', 'to': uid, 'at': int(time.time() * 1000)}}
                    route.fulfill(status=st, content_type='application/json', body=json.dumps(bd))
                elif '/friends' in pth:
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'items': []}))
                elif '/airdrop/pull' in pth:
                    route.fulfill(status=200, content_type='application/json', body=json.dumps(cfg['pull']))
                elif '/airdrop/push' in pth:
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True}))
                elif '/profile/handle' in pth:
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'handle': cfg['profile_handle'], 'available': True}))
                elif '/profile' in pth:
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'profile': {'userId': 'ac_me', 'nickname': '준', 'country': 'KR', 'city': 'Daegu', 'lang': 'ko', 'discoverable': True, 'handle': cfg['profile_handle'], 'avatar': {'type': 'character', 'character': 'coffee'}}, 'card': {'userId': 'ac_me', 'nickname': '준', 'country': 'KR'}}))
                elif '/rooms' in pth:
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'items': [], 'counts': {'requests': 0, 'unread': 0}}))
                else:
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'items': []}))

            ctx.route(re.compile(r'^https?://'), handler)
            pg = ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
            pg.add_init_script(BRIDGE + ";window.__jb375GateBypass=1;")
            pre = "localStorage.setItem('ui_lang_v1','%s');localStorage.setItem('theme_v1','%s');" % (lang, theme)
            pre += ("localStorage.setItem('jb318_tier','pro'); localStorage.setItem('jb318_pro_until', String(Date.now()+86400000*30));"
                    "localStorage.setItem('jb271_tr_manual_done','1'); localStorage.setItem('jb271_asst_manual_done','1');"
                    "localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3');"
                    "localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1'); localStorage.setItem('ai_onboard_shown_at', String(Date.now()));"
                    "var __d=new Date(); var __t=__d.getFullYear()+'-'+('0'+(__d.getMonth()+1)).slice(-2)+'-'+('0'+__d.getDate()).slice(-2);"
                    "localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t, day:__t, n:1, last:Date.now()}));"
                    "localStorage.setItem('jb355_deals_pop_v1',__t); localStorage.setItem('jb355_deals_bar_v1',__t);")
            if session:
                pre += "window.JB_CH3_API_BASE='%s'; window.JB_CH3_SESSION='sess_%s'; localStorage.setItem('jb_ch3_session','sess_%s'); localStorage.setItem('jb_ch3_session_at', String(Date.now()));" % (API, 'a' * 64, 'a' * 64)
            pre += pre_extra
            pg.add_init_script("try{ %s }catch(e){}" % pre)
            pg.goto(URL, wait_until='load')
            pg.wait_for_timeout(wait)
            try:
                pg.wait_for_function("() => { var s = document.getElementById('jbSplash'); if(!s) return true; var c = getComputedStyle(s); return s.hidden || c.display === 'none' || Number(c.opacity) < 0.05 || s.hasAttribute('data-gone'); }", timeout=6000)
                pg.wait_for_timeout(250)
            except Exception:  # noqa: BLE001
                pass
            pg.evaluate("() => { ['v265First','aiConnectModal'].forEach(function(id){ var e=document.getElementById(id); if(e) e.hidden=true; }); document.querySelectorAll('.promodal').forEach(function(m){ m.hidden=true; }); }")
            return ctx, pg, errs, cfg

        def open_friends(pg):
            pg.evaluate("() => { try{ window.jbOpenMessenger({tab:'friends'}); }catch(e){} }")
            pg.wait_for_timeout(1400)

        def toast_text(pg):
            return pg.evaluate("() => { var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; }")

        def toast_clear(pg):
            pg.evaluate("() => { var t=document.getElementById('ch3Toast'); if(t){ t.classList.remove('show'); t.textContent=''; } }")

        def do_search(pg, q):
            # v369: 친구 탭 메인의 v361 검색 박스 제거 → 친구 추가 모달의 「친구 검색」(Bee ID) 탭(v363)에서 검색
            pg.evaluate("(q) => { if(!document.getElementById('v363PaneId')){ window.jb363Add.open('id'); } var i=document.getElementById('v363IdInput'); if(i){ i.value=q; i.dispatchEvent(new Event('input',{bubbles:true})); } document.getElementById('v363IdSearchBtn').click(); }", q)

        def search_state(pg):
            return json.loads(pg.evaluate(r"""() => JSON.stringify({
              src: window.jb361Ch3._search().src, q: window.jb361Ch3._search().q, note: window.jb361Ch3._search().note, done: window.jb361Ch3._search().done,
              cards: Array.from(document.querySelectorAll('#v363IdResults .v363-idcard')).map(function(c){ return { uid: c.getAttribute('data-v363-uid'), handle: (c.querySelector('.v363-idhandle')||{}).textContent||'', btn: (c.querySelector('.v363-idadd')||{}).textContent||'', dis: !!(c.querySelector('.v363-idadd')||{}).disabled }; }),
              empty: (document.querySelector('#v363IdResults .v363-idempty')||{}).textContent || '',
              err: !!document.querySelector('#v363IdResults [data-v363-err]'),
              noteEl: (function(){ var n=document.getElementById('v363IdNote'); return { hidden: n ? n.hidden : null, text: n ? n.textContent : '' }; })()
            })"""))

        # ------------------------------------------------------------
        # R1~R2. 서버 검색 성공 + 친구 신청 성공
        # ------------------------------------------------------------
        ctx, pg, errs, cfg = fresh()
        open_friends(pg)
        R0 = json.loads(pg.evaluate("() => JSON.stringify({ ch3: !!(document.getElementById('ch3App') && !document.getElementById('ch3App').hidden), mock: JB_CH3_MESSENGER.isMock(), authCard: !!document.getElementById('v367AuthCard'), first: (document.getElementById('ch3Main').firstElementChild||{}).id || '' })"))
        check('R0 세션 로그인 상태 — 로그인 카드 없음 · 친구 탭 첫 칸 = 컴팩트 프로필 줄(검색 박스 없음) · isMock false', R0['ch3'] and R0['mock'] is False and R0['authCard'] is False and R0['first'] == 'v366ProfileLine', R0)
        do_search(pg, '유키')
        pg.wait_for_timeout(600)
        S1 = search_state(pg)
        check('R1 서버 검색 성공(친구 검색 탭) — 카드 1명(유키 · @yuki_jp · 🇯🇵 · [친구 신청]) · 샘플 아님 · src server · note 숨김',
              S1['src'] == 'server' and len(S1['cards']) == 1 and S1['cards'][0]['uid'] == 'ac_yuki0001' and S1['cards'][0]['handle'] == '@yuki_jp'
              and S1['cards'][0]['btn'] == '친구 신청' and S1['cards'][0]['dis'] is False and S1['noteEl']['hidden'] is True, S1)
        check('R1b 검색 요청에 Bearer 세션 헤더', any(c.startswith('GET /users/search') and 'Bearer sess_' in c for c in cfg['calls']), cfg['calls'][-3:])
        pg.screenshot(path=os.path.join(SHOTS, 'v368_390_dark_friend_search.png'))
        pg.evaluate("() => { document.querySelector('#v363IdResults .v363-idadd').click(); }")
        pg.wait_for_timeout(500)
        S2 = search_state(pg); T2 = toast_text(pg)
        R2 = json.loads(pg.evaluate("() => JSON.stringify({ req: (JB_CH3_MESSENGER.getState().requested||{})['ac_yuki0001'] === true, lsReq: localStorage.getItem('jb361_friend_req_v1') || '' })"))
        last_req = cfg['req_calls'][-1] if cfg['req_calls'] else {}
        check('R2 친구 신청 성공 — POST /friends/request {userId:ac_yuki0001} + Bearer · 토스트 "친구 신청을 보냈어요" · 카드 「신청함」 비활성 · state.requested=true · 기기 저장 없음',
              last_req.get('uid') == 'ac_yuki0001' and 'Bearer sess_' in last_req.get('auth', '')
              and T2 == '친구 신청을 보냈어요' and S2['cards'][0]['btn'] == '신청함' and S2['cards'][0]['dis'] is True
              and R2['req'] is True and R2['lsReq'] == '', (last_req, T2, S2['cards'], R2))
        pg.screenshot(path=os.path.join(SHOTS, 'v368_390_dark_friend_search_sent.png'))
        check('R2b 검색·신청 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ------------------------------------------------------------
        # R3~R8. 친구 신청 실패 — 409 detail 4종 · 404 · 403 · 네트워크
        # ------------------------------------------------------------
        ctx, pg, errs, cfg = fresh()
        open_friends(pg)
        do_search(pg, '유키')
        pg.wait_for_timeout(500)
        REQ_CASES = [
            ('ac_yuki0001', (409, {'ok': False, 'error': 'conflict', 'detail': 'already_requested'}), '이미 친구 신청을 보낸 상태예요', '신청함', True),
            ('ac_yuki0001', (409, {'ok': False, 'error': 'conflict', 'detail': 'already_friends'}), '이미 친구예요', '친구 신청', False),
            ('ac_yuki0001', (409, {'ok': False, 'error': 'conflict', 'detail': 'incoming_request_exists'}), '상대가 먼저 보낸 요청이 있어요 · 친구 탭에서 수락해 주세요', '친구 신청', False),
            ('ac_yuki0001', (409, {'ok': False, 'error': 'conflict', 'detail': 'declined_before'}), '이전에 거절한 요청이에요', '친구 신청', False),
            ('ac_yuki0001', (404, {'ok': False, 'error': 'not_found'}), '계정을 찾을 수 없어요', '친구 신청', False),
            ('ac_yuki0001', (403, {'ok': False, 'error': 'blocked'}), '친구 신청을 보낼 수 없는 상태예요', '친구 신청', False),
            ('ac_yuki0001', 'abort', '서버에 연결하지 못했어요 · 다시 시도해 주세요', '친구 신청', False),
        ]
        for i, (uid, mode, exp_toast, exp_btn, exp_dis) in enumerate(REQ_CASES):
            # 새 페이지 상태를 위해 신청 상태 초기화
            pg.evaluate("() => { var st=JB_CH3_MESSENGER.getState(); st.requested={}; JB_CH3_MESSENGER.render(); }")
            pg.wait_for_timeout(200)
            do_search(pg, '유키')
            pg.wait_for_timeout(500)
            toast_clear(pg)
            cfg['req_mode'][uid] = mode
            pg.evaluate("() => { document.querySelector('#v363IdResults .v363-idadd').click(); }")
            pg.wait_for_timeout(600)
            S = search_state(pg); T = toast_text(pg)
            R = json.loads(pg.evaluate("() => JSON.stringify({ req: !!(JB_CH3_MESSENGER.getState().requested||{})['ac_yuki0001'], lsReq: localStorage.getItem('jb361_friend_req_v1') || '' })"))
            label = exp_toast if i else '이미 신청함'
            check('R%d 실패 케이스 — 토스트 "%s" · 카드 「%s」%s · state.requested=%s · 기기 저장 없음' % (i + 3, exp_toast[:16] + '…', exp_btn, ' 비활성' if exp_dis else ' 유지', R['req']),
                  T == exp_toast and S['cards'][0]['btn'] == exp_btn and S['cards'][0]['dis'] is exp_dis
                  and R['req'] is exp_dis and (R['lsReq'] or '') == '', (T, S['cards'], R))
        check('R10 실패 흐름 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ------------------------------------------------------------
        # R11. 401 unauthorized — 세션 만료 안내 (별도 컨텍스트)
        # ------------------------------------------------------------
        ctx, pg, errs, cfg = fresh()
        open_friends(pg)
        do_search(pg, '유키')
        pg.wait_for_timeout(500)
        toast_clear(pg)
        cfg['req_mode']['ac_yuki0001'] = (401, {'ok': False, 'error': 'unauthorized'})
        pg.evaluate("() => { document.querySelector('#v363IdResults .v363-idadd').click(); }")
        pg.wait_for_timeout(700)
        T = toast_text(pg)
        R = json.loads(pg.evaluate("() => JSON.stringify({ req: !!(JB_CH3_MESSENGER.getState().requested||{})['ac_yuki0001'], lsReq: localStorage.getItem('jb361_friend_req_v1') || '', session: localStorage.getItem('jb_ch3_session') || '' })"))
        check('R11 401 unauthorized → 토스트 "로그인이 만료됐어요 · 다시 로그인해 주세요" · state.requested 안 생김 · 기기 저장 없음 · 세션 삭제(만료 처리)',
              T == '로그인이 만료됐어요 · 다시 로그인해 주세요' and R['req'] is False and R['lsReq'] == '' and R['session'] == '', (T, R))
        check('R11b 401 흐름 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ------------------------------------------------------------
        # R12~R15. 검색 실패 — 500 · 네트워크 abort · 타임아웃 · 샘플 미노출 · [다시 시도] · tooShort
        # ------------------------------------------------------------
        ctx, pg, errs, cfg = fresh()
        open_friends(pg)
        cfg['search_mode'] = '500'
        do_search(pg, '유키')
        pg.wait_for_timeout(600)
        E1 = search_state(pg)
        check('R12 검색 500 → 오류 안내 "서버에 연결하지 못했어요 · 다시 시도해 주세요" · 샘플(SAMPLE_DIR) 카드 0 (여행꾼/탐험가 등)',
              E1['src'] == 'error' and E1['err'] is True and E1['empty'] == '서버에 연결하지 못했어요 · 다시 시도해 주세요'
              and len(E1['cards']) == 0
              and not any(h in ('@travel_kr', '@tabi_jp', '@honey_th') for h in [c['handle'] for c in E1['cards']]), E1)
        cfg['search_mode'] = 'ok'
        n_calls = len(cfg['search_calls'])
        pg.evaluate("() => { document.getElementById('v363IdSearchBtn').click(); }")
        pg.wait_for_timeout(600)
        E2 = search_state(pg)
        check('R13 [검색] 다시 누름 → 검색 재요청 · 성공 결과 카드(유키) 표시', len(cfg['search_calls']) > n_calls and E2['src'] == 'server' and len(E2['cards']) == 1 and E2['cards'][0]['uid'] == 'ac_yuki0001', (cfg['search_calls'][-2:], E2))
        cfg['search_mode'] = 'abort'
        do_search(pg, '미나')
        pg.wait_for_timeout(600)
        E3 = search_state(pg)
        check('R14 검색 네트워크 실패(abort) → 오류 상태 · 샘플 카드 0', E3['src'] == 'error' and E3['err'] is True and len(E3['cards']) == 0, E3)
        cfg['search_mode'] = 'tooshort'
        do_search(pg, 'zz')
        pg.wait_for_timeout(500)
        E4 = search_state(pg)
        check('R15 서버 tooShort:true → "2자 이상 입력해 주세요" 안내 · 카드 0', E4['src'] == 'server' and E4['empty'] == '2자 이상 입력해 주세요' and len(E4['cards']) == 0, E4)
        cfg['search_mode'] = 'ok'
        n_calls = len(cfg['search_calls'])
        do_search(pg, '가')
        pg.wait_for_timeout(400)
        E5 = search_state(pg)
        check('R15b 1글자 검색어 → 서버를 부르지 않고 "2자 이상 입력해 주세요"', E5['empty'] == '2자 이상 입력해 주세요' and len(cfg['search_calls']) == n_calls and len(E5['cards']) == 0, (E5, cfg['search_calls'][-2:]))
        # 타임아웃 (8초) — 응답 없는 요청
        cfg['search_mode'] = 'hang'
        do_search(pg, '유키')
        pg.wait_for_timeout(7800)
        E6 = search_state(pg)
        check('R15c 타임아웃 직전(7.8초)은 아직 로딩 중 (샘플 미노출)', E6['src'] == 'loading' and len(E6['cards']) == 0, E6['src'])
        pg.wait_for_timeout(900)
        E7 = search_state(pg)
        check('R16 검색 응답 타임아웃(8초) → 오류 안내 · 샘플 미노출', E7['src'] == 'error' and E7['err'] is True and len(E7['cards']) == 0, E7)
        check('R16b 검색 오류 흐름 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ------------------------------------------------------------
        # R17~R18. mock(로그인 전) — 샘플 검색 · 기기 저장 폴백 유지
        # ------------------------------------------------------------
        ctx, pg, errs, cfg = fresh(session=False)
        open_friends(pg)
        do_search(pg, '여행꾼')
        pg.wait_for_timeout(500)
        M1 = search_state(pg)
        check('R17 mock 모드(세션 없음) — 샘플 검색 유지(여행꾼 2명 @travel_kr/@tabi_jp · src local · "기기 목록에서 찾았어요" 안내)',
              M1['src'] == 'local' and len(M1['cards']) == 2 and sorted(c['handle'] for c in M1['cards']) == ['@tabi_jp', '@travel_kr']
              and '기기 목록' in M1['noteEl']['text'] and M1['noteEl']['hidden'] is False, M1)
        pg.evaluate("() => { document.querySelector('#v363IdResults .v363-idadd').click(); }")
        pg.wait_for_timeout(500)
        M2 = json.loads(pg.evaluate("() => JSON.stringify({ lsReq: localStorage.getItem('jb361_friend_req_v1') || '', toast: (function(){ var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; })() })"))
        check('R18 mock 모드 친구 신청 — 기기 저장(jb361_friend_req_v1) + "기기에 저장했어요 · 서버 반영 대기" 안내 (기존 폴백 유지)',
              'u_demo_travelkr' in M2['lsReq'] and '기기에 저장했어요' in M2['toast'], M2)
        ctx.close()

        # ------------------------------------------------------------
        # R19~R22. 밀기·당기기 — pull 카드 userId/handle → 친구 요청 실호출
        # ------------------------------------------------------------
        ctx, pg, errs, cfg = fresh()
        open_friends(pg)
        pg.evaluate("() => { var b=document.getElementById('ch3AddFriendBtn'); if(b) b.click(); }")
        pg.wait_for_timeout(600)
        A00 = json.loads(pg.evaluate("() => JSON.stringify({ tab: (document.getElementById('v363Add')||{}).getAttribute ? document.getElementById('v363Add').getAttribute('data-v363-tab') : '' })"))
        check('R19a v369: 👤+ 친구 추가 → 바로 「친구 검색」 탭(친구 검색 탭이 기본) · 헤더 ▦ QR 은 QR·명함 탭', A00['tab'] == 'id', A00)
        pg.evaluate("() => { document.getElementById('v363TabQr').click(); }")
        pg.wait_for_timeout(500)
        A0 = json.loads(pg.evaluate("() => JSON.stringify({ add: !!(document.getElementById('v363Add') && !document.getElementById('v363Add').hidden), air: !!document.getElementById('v347AirCard'), pull: !!document.getElementById('v347AirPullBtn') })"))
        check('R19 Bee 친구 추가(QR·명함) 안에 밀기·당기기 카드 · [↓ 아래로 당겨 받기]', A0['add'] and A0['air'] and A0['pull'], A0)
        pg.evaluate("() => { document.getElementById('v347AirPullBtn').click(); }")
        pg.wait_for_timeout(700)
        P1 = json.loads(pg.evaluate(r"""() => JSON.stringify({
          open: !!(document.getElementById('v347Modal') && !document.getElementById('v347Modal').hidden),
          state: (document.getElementById('v347AirStatus')||{}).getAttribute ? document.getElementById('v347AirStatus').getAttribute('data-v347-air-state') : '',
          uid: (document.getElementById('v347AirStatus')||{}).getAttribute ? document.getElementById('v347AirStatus').getAttribute('data-v347-uid') : '',
          status: (document.getElementById('v347AirStatus')||{}).textContent || '',
          meta: (document.getElementById('v347AirMeta')||{}).textContent || '',
          metaHidden: !!(document.getElementById('v347AirMeta')||{}).hidden,
          reqBtn: (document.getElementById('v347AirReq')||{}).textContent || '',
          reqDis: !!(document.getElementById('v347AirReq')||{}).disabled
        })"""))
        check('R20 ↓ 당기기 — 카드 1건(Yuki) · data-v347-uid=ac_yuki0001 · @yuki_jp · JP 표시 · [친구 요청 보내기] 활성',
              P1['open'] and P1['state'] == 'got' and P1['uid'] == 'ac_yuki0001' and 'Yuki' in P1['status'] and '연결됐어요' in P1['status']
              and P1['meta'] == '@yuki_jp · JP' and P1['metaHidden'] is False and P1['reqBtn'] == '친구 요청 보내기' and P1['reqDis'] is False, P1)
        toast_clear(pg)
        pg.evaluate("() => { document.getElementById('v347AirReq').click(); }")
        pg.wait_for_timeout(700)
        P2 = json.loads(pg.evaluate("() => JSON.stringify({ btn: (document.getElementById('v347AirReq')||{}).textContent || '', dis: !!(document.getElementById('v347AirReq')||{}).disabled, open: !!(document.getElementById('v347Modal') && !document.getElementById('v347Modal').hidden), toast: (function(){ var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; })(), req: !!(JB_CH3_MESSENGER.getState().requested||{})['ac_yuki0001'] })"))
        lr = cfg['req_calls'][-1] if cfg['req_calls'] else {}
        check('R21 [친구 요청 보내기] → POST /friends/request {userId:ac_yuki0001} + Bearer · 토스트 "친구 신청을 보냈어요" · 버튼 「신청함」 비활성 유지(모달 유지)',
              lr.get('uid') == 'ac_yuki0001' and 'Bearer sess_' in lr.get('auth', '') and P2['toast'] == '친구 신청을 보냈어요'
              and P2['btn'] == '신청함' and P2['dis'] is True and P2['req'] is True, (lr, P2))
        pg.evaluate("() => { document.querySelectorAll('#v347AirReq').forEach(function(b){ if(b){ b.scrollIntoView && b.scrollIntoView({block:'center'}); } }); }")
        pg.screenshot(path=os.path.join(SHOTS, 'v368_390_dark_airdrop_card.png'))
        pg.evaluate("() => { var b=document.getElementById('v347AirCancel'); if(b) b.click(); }")
        pg.wait_for_timeout(300)

        # 최상위 userId·handle 만 있는 응답 (card 안에 없음)
        cfg['pull'] = {'ok': True, 'card': {'nickname': '미나', 'country': 'KR'}, 'userId': 'ac_mina0002', 'handle': 'mina_kr'}
        pg.evaluate("() => { window.jb347Ch3.airPull(); }")
        pg.wait_for_timeout(700)
        P3 = json.loads(pg.evaluate("() => JSON.stringify({ uid: (document.getElementById('v347AirStatus')||{}).getAttribute ? document.getElementById('v347AirStatus').getAttribute('data-v347-uid') : '', meta: (document.getElementById('v347AirMeta')||{}).textContent || '', status: (document.getElementById('v347AirStatus')||{}).textContent || '' })"))
        check('R22 최상위 j.userId·j.handle 만 있어도 카드에 연결 — uid=ac_mina0002 · @mina_kr · 미나', P3['uid'] == 'ac_mina0002' and P3['meta'] == '@mina_kr · KR' and '미나' in P3['status'], P3)
        # 실패(409 declined_before) → 토스트 이유 · 버튼은 그대로 활성
        toast_clear(pg)
        cfg['req_mode']['ac_mina0002'] = (409, {'ok': False, 'error': 'conflict', 'detail': 'declined_before'})
        pg.evaluate("() => { document.getElementById('v347AirReq').click(); }")
        pg.wait_for_timeout(600)
        P4 = json.loads(pg.evaluate("() => JSON.stringify({ btn: (document.getElementById('v347AirReq')||{}).textContent || '', dis: !!(document.getElementById('v347AirReq')||{}).disabled, toast: (function(){ var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; })(), req: !!(JB_CH3_MESSENGER.getState().requested||{})['ac_mina0002'], lsReq: localStorage.getItem('jb361_friend_req_v1') || '' })"))
        check('R23 밀기·당기기 친구 요청 실패(409 declined_before) → 토스트 "이전에 거절된 요청이에요" · 버튼 「친구 요청 보내기」 유지 · 상태 안 바뀜 · 기기 저장 없음',
              P4['toast'] == '이전에 거절한 요청이에요' and P4['btn'] == '친구 요청 보내기' and P4['dis'] is False and P4['req'] is False and P4['lsReq'] == '', P4)
        # 이미 보낸 요청(409 already_requested) → 「신청함」 비활성
        cfg['req_mode']['ac_mina0002'] = (409, {'ok': False, 'error': 'conflict', 'detail': 'already_requested'})
        toast_clear(pg)
        pg.evaluate("() => { document.getElementById('v347AirReq').click(); }")
        pg.wait_for_timeout(600)
        P5 = json.loads(pg.evaluate("() => JSON.stringify({ btn: (document.getElementById('v347AirReq')||{}).textContent || '', dis: !!(document.getElementById('v347AirReq')||{}).disabled, toast: (function(){ var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; })(), req: !!(JB_CH3_MESSENGER.getState().requested||{})['ac_mina0002'] })"))
        check('R24 409 already_requested → 토스트 "이미 친구 신청을 보낸 상태예요" · 버튼 「신청함」 비활성 · state.requested=true',
              P5['toast'] == '이미 친구 신청을 보낸 상태예요' and P5['btn'] == '신청함' and P5['dis'] is True and P5['req'] is True, P5)
        check('R24b 밀기·당기기 흐름 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ------------------------------------------------------------
        # R25~R26. 받은 친구 요청 빈 상태 / 요청 도착
        # ------------------------------------------------------------
        ctx, pg, errs, cfg = fresh()
        open_friends(pg)
        Q1 = json.loads(pg.evaluate(r"""() => JSON.stringify({
          sec: !!document.querySelector('#ch3Main [data-v368-reqsec]'), secTxt: (document.querySelector('#ch3Main [data-v368-reqsec]')||{}).textContent || '',
          empty: (document.getElementById('v368NoFriendReq')||{}).textContent || '', rows: document.querySelectorAll('#ch3Main .ch3-row').length
        })"""))
        check('R25 받은 친구 요청 0건 — 「받은 친구 요청」 칸 + "#v368NoFriendReq" "받은 친구 요청이 없어요" 한 줄',
              Q1['sec'] is True and '받은 친구 요청' in Q1['secTxt'] and Q1['empty'] == '받은 친구 요청이 없어요' and Q1['rows'] == 0, Q1)
        cfg['requests_items'] = [{'userId': 'ac_mina0002', 'profile': {'userId': 'ac_mina0002', 'nickname': '미나', 'country': 'KR', 'handle': 'mina_kr', 'avatar': None}, 'at': int(time.time() * 1000)}]
        pg.evaluate("() => { return JB_CH3_MESSENGER.reload(); }")
        pg.wait_for_timeout(900)
        Q2 = json.loads(pg.evaluate(r"""() => JSON.stringify({
          empty: !!document.getElementById('v368NoFriendReq'), secTxt: (document.querySelector('#ch3Main [data-v368-reqsec]')||{}).textContent || '',
          rows: Array.from(document.querySelectorAll('#ch3Main .ch3-row')).map(function(r){ return r.textContent.replace(/\s+/g, ' ').trim(); })
        })"""))
        check('R26 받은 요청 1건(미나) → 빈 안내 사라지고 행 + [거절][수락] 표시 · 칸 숫자 1',
              Q2['empty'] is False and '1' in Q2['secTxt'] and len(Q2['rows']) == 1 and '미나' in Q2['rows'][0] and '수락' in Q2['rows'][0], Q2)
        pg.screenshot(path=os.path.join(SHOTS, 'v368_390_dark_friend_requests.png'))
        check('R26b 친구 요청 흐름 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ------------------------------------------------------------
        # R27. Bee ID 탭 오류 표시 (v363)
        # ------------------------------------------------------------
        ctx, pg, errs, cfg = fresh()
        open_friends(pg)
        pg.evaluate("() => { window.jb363Add.open('id'); }")
        pg.wait_for_timeout(500)
        cfg['search_mode'] = '500'
        pg.evaluate("() => { var i=document.getElementById('v363IdInput'); i.value='유키'; i.dispatchEvent(new Event('input',{bubbles:true})); document.getElementById('v363IdSearchBtn').click(); }")
        pg.wait_for_timeout(700)
        I1 = json.loads(pg.evaluate("() => JSON.stringify({ err: !!document.querySelector('#v363IdResults [data-v363-err]'), txt: (document.querySelector('#v363IdResults .v363-idempty')||{}).textContent || '', cards: document.querySelectorAll('#v363IdResults .v363-idcard').length, note: (document.getElementById('v363IdNote')||{}).textContent || '' })"))
        check('R27 Bee ID 탭 검색 실패 → 샘플 없이 "서버에 연결하지 못했어요 · 다시 시도해 주세요" 안내 · 카드 0',
              I1['err'] is True and I1['txt'] == '서버에 연결하지 못했어요 · 다시 시도해 주세요' and I1['cards'] == 0, I1)
        cfg['search_mode'] = 'ok'
        pg.evaluate("() => { document.getElementById('v363IdSearchBtn').click(); }")
        pg.wait_for_timeout(700)
        I2 = json.loads(pg.evaluate("() => JSON.stringify({ cards: Array.from(document.querySelectorAll('#v363IdResults .v363-idcard')).map(function(c){ return c.getAttribute('data-v363-uid'); }) })"))
        check('R27b 다시 검색 → 서버 카드(ac_yuki0001) 표시', I2['cards'] == ['ac_yuki0001'], I2)
        check('R27c Bee ID 탭 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        browser.close()
except ImportError:
    print('  SKIP playwright 없음')

print('\n============================================')
print('v368 총 %d개 · PASS %d · FAIL %d' % (PASS + FAIL, PASS, FAIL))
if FAILED:
    print('FAILED:')
    for f in FAILED: print('  - ' + f)
sys.exit(1 if FAIL else 0)
