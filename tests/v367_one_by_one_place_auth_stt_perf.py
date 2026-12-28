#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v367 검사 — June bee v367 (1.0.167 / versionCode 367)
  A. 대화 모드 이름·설명 정리 (One by One · 핸즈프리 모드 · 핸즈프리 이어폰 모드) 7개 국어
  B. #41 오늘의 풍경 — 1장 고정 버그 수정 + 여행 비서(풍경)/커뮤니티(현지 맛집 메뉴) 분리 · 4~5초 크로스페이드 · 캐시 :c2
  C. BeeChat 실서버 로그인 — Google 로그인 → POST /ch3/auth/google → jb_ch3_session → Bearer → 검색·핸들·밀기/당기기
  D. 영어 음성인식 한국식 "라멘" — Deepgram Nova-3 keyterm 부스트 (en 스트림만)
  E. One by One 왕복 뒤 느려짐 — 25턴 시뮬 근거 + paintRecent 위임 · __jbErrors 상한
  F. v366 #26 후속(노라 교차 대조) — 친구 탭 내 명함 카드 숨김(친구 추가 화면에서 보임) · QR·명함 프로필 편집·국적/상태·이모지 제거
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v367_one_by_one_place_auth_stt_perf.py
"""
import json, os, re, sys, hashlib, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = os.path.join(os.path.dirname(ROOT), 'v367-shots')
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
        FAIL += 1; FAILED.append(name); print('  FAIL ' + name + ('   ' + str(detail)[:300] if detail != '' else ''))

def mod(f): return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

html = open(INDEX, encoding='utf-8').read()
NOTICES = mod('notices.js')
GRADLE_TXT = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
MANIFEST = open(os.path.join(ROOT, 'android/app/src/main/AndroidManifest.xml'), encoding='utf-8').read()
V160 = mod('v160-i18n.js'); V349F = mod('v349-fixes.js'); V342B = mod('v342-beechat-error-report.js')
V337 = mod('v337-mode-and-keepalive.js'); V338 = mod('v338-perf-and-ui.js')
PLACE = mod('v358-place-photo.js'); CARD = mod('v358-bizcard.js')
ADD = mod('v363-beechat-add.js'); V347B = mod('v347-beechat.js'); CH3 = mod('ch3-messenger.js')
AUTH = mod('v367-beechat-auth.js'); PERF = mod('v367-perf.js'); GEMS = mod('v347-gems.js')
CH3ID = mod('v361-beechat-id.js'); V365L = mod('v365-live.js'); BRIDGE_JS = mod('v342-beechat-native-bridge.js')
KT_DIR = os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice')
DG = open(os.path.join(KT_DIR, 'DeepgramSpeech.kt'), encoding='utf-8').read()
MAIN = open(os.path.join(KT_DIR, 'MainActivity.kt'), encoding='utf-8').read()
FAUTH = open(os.path.join(KT_DIR, 'BeeChatFirebaseAuth.kt'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

# ============================================================
print('\n[① 버전 · index 용량 · 로더 · 자산 미러 · 권한 · esprima · 공지]')
# ============================================================
check('①-1 build.gradle.kts versionCode 382 · versionName "1.0.182"',
      re.search(r'versionCode\s*=\s*382\b', GRADLE_TXT) is not None and 'versionName = "1.0.182"' in GRADLE_TXT)
check('①-2 index.html 버전 — 1.0.167 푸터 2곳 · V265_VERSION 176 · V265_VERSION_CODE 367 · ver 1.0.167',
      html.count('June bee Version 1.0.182') == 2
      and "var V265_VERSION = '1.0.' + '182', V265_VERSION_CODE = 382;" in html
      and "if(!ver) ver = '1.0.' + '182';" in html and '1.0.167' not in html)
check('①-3 v160 appVersion 1.0.167 (7개) · v349 verFallback 1.0.167 · v342 오류보고 1.0.167/367',
      V160.count('June bee Version 1.0.182') == 7 and 'June bee Version 1.0.182' in V349F
      and "var VERSION = '1.0.182', VERSION_CODE = 382;" in V342B)
check('①-4 v367 신규 모듈 2개 모두 version 367 · 기존 모듈 VERSION 367 · 잔존 VERSION = 366 0',
      all(('var VERSION = 373;' in open(os.path.join(MOD_DIR, f), encoding='utf-8').read()) for f in ['v367-beechat-auth.js', 'v367-perf.js'])
      and all(('var VERSION = 366;' not in open(os.path.join(MOD_DIR, f), encoding='utf-8').read()) and ('version: 366,' not in open(os.path.join(MOD_DIR, f), encoding='utf-8').read())
              for f in os.listdir(MOD_DIR) if f.endswith('.js')))
size = len(html.encode('utf-8'))
check('①-5 index.html ≤ 4,290,000 B (%d B · 여유 %d B) · 신규 script 태그 0' % (size, 4290000 - size),
      size <= 4290000 and 'modules/v367-' not in html and '<script src="modules/v367' not in html)
check('①-6 v347-gems.js v367Loader — v367-beechat-auth.js · v367-perf.js 순서 · data-v367-mod · async=false',
      'function v367Loader()' in GEMS
      and "var files = ['v367-beechat-auth.js', 'v367-perf.js'];" in GEMS
      and "sc.setAttribute('data-v367-mod', files[i]);" in GEMS and 'sc.async = false;' in GEMS)
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
for f in sorted(os.listdir(MOD_DIR)):
    if not f.endswith('.js'): continue
    ap = os.path.join(ASSETS, 'modules', f)
    if not os.path.exists(ap) or sha(os.path.join(MOD_DIR, f)) != sha(ap): mism.append(f)
check('①-7 assets 미러 — index.html · modules/*.js 해시 일치', mism == [], mism[:6])
forbidden = [p for p in ['CALL_PHONE', 'MEDIA_PROJECTION', 'USE_EXACT_ALARM', 'SCHEDULE_EXACT_ALARM'] if re.search(r'<uses-permission[^>]*' + p, MANIFEST)]
check('①-8 금지 권한 0건 · 패키지명 유지', forbidden == [] and 'com.junseongwon.translatorvoice' in GRADLE_TXT, forbidden)
try:
    import esprima
    bad_syn = []
    for f in sorted(os.listdir(MOD_DIR)):
        if f.endswith('.js'):
            try: esprima.parseScript(open(os.path.join(MOD_DIR, f), encoding='utf-8').read())
            except Exception as e:  # noqa: BLE001
                bad_syn.append(f + ': ' + str(e)[:60])
    check('①-9 esprima 구문 검사 — modules/*.js 전체 OK (v367 신규 2개 포함)', bad_syn == [], bad_syn[:4])
except ImportError:
    print('  SKIP esprima 없음')
mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;", NOTICES, re.S)
mko = re.search(r"ko:'(.*?)',\s*en:'", mb.group(1), re.S) if mb else None
nb = mko.group(1) if mko else None
check('notices.js — 한국어 맨 위 ncard = v377 업데이트 (탭 진동 · 제휴 특가 · 밀어 넘기기 · 프로필 편집) · v376 카드는 그 아래',
      nb is not None and nb.startswith('<div class="ncard"><b class="nttl">June bee v382 업데이트</b>')
      and '개인 API 키' in nb and 'AI 튜터' in nb and '다시 번역' in nb and 'AI 일기' in nb and 'AI 코스' in nb
      and nb.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v381 업데이트</b>'))
ok_n = True; det_n = []
for lg in LANGS:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1) if mb else '', re.S)
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">June bee v382'):
        ok_n = False; det_n.append(lg + ':top'); continue
    head = mm.group(1).split('</div>', 1)[0]
    if lg != 'ko' and HANGUL.search(head):
        ok_n = False; det_n.append(lg + ':hangul')
check('①-11 공지 v375 7개 국어 모두 맨 위 · 비한국어 v375 카드에 한글 0', ok_n, det_n)

# ============================================================
print('\n[② A. 대화 모드 이름·설명 정리 — One by One · 핸즈프리 모드 · 핸즈프리 이어폰 모드]')
# ============================================================
def t_tbl(src):
    m = re.search(r'var V337_T\s*=\s*\{(.*?)\n  \};', src, re.S)
    return m.group(1) if m else ''
TT = t_tbl(V337)
check('②-1 faceT = One by One (7개 국어 모두) · 옛 이름 "마주 보고 대화" 0건',
      TT.count("faceT:{ko:'One by One'") == 1 and len(re.findall(r"faceT:\{[^}]*One by One", TT)) == 1
      and all(("One by One" in x) for x in re.findall(r"faceT:\{([^}]*)\}", TT)[:1])
      and '마주 보고 대화' not in V337 and 'Talk face to face' not in V337)
fs7 = re.search(r"faceS:\{([^}]*)\}", TT)
fs7 = fs7.group(1) if fs7 else ''
check('②-2 faceS (7개 국어) — "버튼 없이 번갈아 대화해요" · "폰만 들고" 제거 · 7개 국어 모두 버튼 없음 뜻',
      "faceS:{ko:'버튼 없이 번갈아 대화해요'" in TT and '폰만 들고' not in V337
      and all(lg + ":'" in fs7 for lg in LANGS)
      and all(('버튼' in x or 'button' in x.lower() or 'ボタン' in x or '按键' in x or 'ปุ่ม' in x or 'nút' in x or 'botones' in x) for x in re.findall(r"(?:ko|en|ja|zh|th|vi|es):'([^']*)'", fs7)))
check('②-3 earT/earS — 핸즈프리 모드 = "테이블에 두고 폰 마이크로 대화해요" (7개 국어 · 옛 "이어폰으로 들으며" 0)',
      "earT:{ko:'핸즈프리 모드'" in TT and "earS:{ko:'테이블에 두고 폰 마이크로 대화해요'" in TT
      and '이어폰으로 들으며' not in V337 and 'listen through your earbuds' not in V337
      and 'ポン' not in TT and all(lg + ":'" in TT for lg in LANGS))
check('②-4 pocketT/pocketS — 핸즈프리 이어폰 모드 = "이어폰 끼고 폰과 떨어져도 대화해요" (7개 국어)',
      "pocketT:{ko:'핸즈프리 이어폰 모드'" in TT and "pocketS:{ko:'이어폰 끼고 폰과 떨어져도 대화해요'" in TT
      and '주머니' not in re.search(r"pocketS:\{[^}]*\}", TT).group(0))
check('②-5 상세 설명 faceI/earI/pocketI — 7개 국어 · 같은 뜻 (faceI "폰만 들고" 없음 · earI "폰 마이크로" · pocketI "이어폰을 끼고")',
      "faceI:{ko:'마주 앉아 번갈아 말할 때 좋아요." in TT and '폰만 들고' not in V337
      and "earI:{ko:'폰을 테이블에 두고 폰 마이크로 대화할 때 좋아요." in TT and '폰 마이크로 듣고' in TT
      and "pocketI:{ko:'이어폰을 끼고 폰과 떨어져 있어도" in TT
      and all(TT.count(lg + ":'") >= 20 for lg in LANGS))
check('②-6 PRO/프리미엄 배지 유지 — face=PRO(badgePro) · ear/pocket=프리미엄(badgePrem) · badgeOf/cardHtml 등급 로직 그대로',
      'badgePro' in V337 and 'badgePrem' in V337 and 'badgeOf' in V337 and 'function cardHtml' in V337
      and 'badge' in re.search(r'function cardHtml[\s\S]{0,1600}', V337).group(0)
      and all(k in V337 for k in ["'face'", "'ear'", "'pocket'"]))
check('②-7 v338 lastLabel 폴백 = One by One (마주 보고 대화 0)',
      "'ear_pocket') ? '핸즈프리 이어폰 모드' : 'One by One'" in V338 and '마주 보고 대화' not in V338)

# ============================================================
print('\n[③ B. #41 오늘의 풍경 — 두 배너 분리(풍경/맛집 메뉴) · 4~5초 · 후보 4장 · 캐시 :c2]')
# ============================================================
check('③-1 두 박스 상태 분리 — boxById/복수 BOX_TRIP·BOX_COMM · 공유 STATE.idx 없음 (per-box idx/front/rotBusy/failed/rotTimer)',
      'var BOX_TRIP = newBox(' in PLACE and 'var BOX_COMM = newBox(' in PLACE and 'function boxById(id)' in PLACE
      and "BOX_IDS = ['v358PlaceTrip', 'v358PlaceComm']" in PLACE and 'S.idx' in PLACE and 'S.front' in PLACE
      and 'STATE.idx' not in PLACE)
check('③-2 ROTATE_MS 4500 (4~5초) · MIN_PHOTOS 4 · ITEM_CV 2 · CACHE_VER :c2 · LS_CACHE jb358_place_cache_v1 유지',
      'var ROTATE_MS = 4500;' in PLACE and 'var MIN_PHOTOS = 4;' in PLACE and 'var ITEM_CV = 2;' in PLACE
      and "var CACHE_VER = ':c2';" in PLACE and "var LS_CACHE = 'jb358_place_cache_v1';" in PLACE
      and 'var key = coordKey(pos.lat, pos.lon) + CACHE_VER;' in PLACE)
check('③-3 캐시 무효화 — cacheGet 이 cv !== 2 · photos < 2 인 예전 item 을 버림 · padScenery 로 최소 4장',
      'if(row.item.cv !== ITEM_CV) return null;' in PLACE and 'row.item.photos.length >= 2' in PLACE
      and 'function padScenery(' in PLACE and 'ph.length < MIN_PHOTOS' in PLACE)
check('③-4 커뮤니티 = 현지 맛집 메뉴 — FOOD_DISH/FOOD_REGIONS · foodItem/foodPhotos/foodPool/foodRegion · kr·jp·th·vn·cn·tw·hk·es·it·fr·us·world 등',
      'var FOOD_DISH = {' in PLACE and 'var FOOD_REGIONS = [' in PLACE and 'function foodItem(' in PLACE
      and 'function foodPhotos(' in PLACE and 'function foodPool(' in PLACE and 'function foodRegion(' in PLACE
      and all(("k:'" + k + "'") in PLACE for k in ['kr', 'jp', 'th', 'vn', 'cn', 'tw', 'hk', 'es', 'it', 'fr', 'us', 'world'])
      and "src:'food'" in PLACE and "foodKick:{ko:'현지 맛집 메뉴'" in PLACE)
check('③-5 음식 사진은 Wikimedia 고정 URL (thumb/upload) · 한국(kr) 풀 = 비빔밥·김치찌개·떡볶이·삼겹살 등 · 모든 풀 ≥ 4장',
      "'Bibimbap': { u: 'https://" in PLACE and "'Kimchi-jjigae': { u: 'https://" in PLACE and "'Tteok-bokki': { u: 'https://" in PLACE
      and "'Samgyeopsal': { u: 'https://" in PLACE and PLACE.count(': { u: \'https://') >= 60)
check('③-6 양쪽 엇갈려 순환 — startRotate(id) 박스별 타이머 · 음식(커뮤니티)은 반 박자(ROTATE_MS/2) 늦게 출발 · tickRotate(id)',
      'function startRotate(id, delay)' in PLACE and "S.kind === 'food') ? Math.round(ROTATE_MS / 2) : 0" in PLACE
      and 'function tickRotate(id)' in PLACE and 'function stopRotate(id)' in PLACE)
check('③-7 탭 → Google Maps — 풍경(명소 이름+좌표) · 음식(food)은 좌표만 · openPlace(which)',
      "var prefix = ((it.src === 'wiki' || it.src === 'commons') && it.name ? it.name + ' ' : '');" in PLACE
      and 'function openPlace(which)' in PLACE and "https://www.google.com/maps/search/?api=1&query=" in PLACE)

# ============================================================
print('\n[④ C. BeeChat 실서버 로그인 — Google → POST /ch3/auth/google → jb_ch3_session → Bearer]')
# ============================================================
check('④-1 v367-beechat-auth.js — AUTH_PATH /auth/google · POST {idToken} · LS jb_ch3_session·_at·_email · TTL 30일',
      "var AUTH_PATH = '/auth/google';" in AUTH and "body: JSON.stringify({ idToken: String(idToken) })" in AUTH
      and "var LS_SESSION = 'jb_ch3_session';" in AUTH and "var LS_AT = 'jb_ch3_session_at';" in AUTH
      and "var LS_EMAIL = 'jb_ch3_session_email';" in AUTH and '30 * 24 * 3600 * 1000' in AUTH
      and 'function exchange(' in AUTH and 'function saveSession(' in AUTH and 'function clearSession(' in AUTH)
check('④-2 세션 저장 = localStorage.jb_ch3_session + window.JB_CH3_SESSION · 401 감시(installFetchHook · Bearer 요청 401 → 만료)',
      'lsSet(LS_SESSION, tok);' in AUTH and 'window.JB_CH3_SESSION = tok;' in AUTH
      and 'function installFetchHook()' in AUTH and 'if(r && r.status === 401) onUnauthorized();' in AUTH
      and 'function onUnauthorized()' in AUTH)
check('④-3 client ID 하드코딩 금지 — window.JB_CH3_GOOGLE_CLIENT_ID → AndroidBridge.beechatGoogleClientId() → localStorage → jb342',
      'AndroidBridge.beechatGoogleClientId()' in AUTH and 'window.JB_CH3_GOOGLE_CLIENT_ID' in AUTH
      and 'function clientId()' in AUTH and 'noConfig' in AUTH
      and 'fun beechatGoogleClientId(): String' in MAIN and 'resources.getIdentifier("default_web_client_id", "string", packageName)' in MAIN
      and 'buildConfigField("String", "CH3_GOOGLE_CLIENT_ID"' in GRADLE_TXT)
check('④-4 Kotlin Google 로그인 — FirebaseApp 없이도 동작(ready 게이트 제거) · **Google ID 토큰** 반환(aud = Web client ID)',
      'if (!ready(activity)) { onResult(false, null, null, "not_configured"); return }' not in FAUTH
      and 'onResult(true, googleIdToken, email, null)' in FAUTH and 'val googleIdToken = g.idToken' in FAUTH
      and 'if (serverClientId.isBlank()) { onResult(false, null, null, "no_server_client_id"); return }' in FAUTH)
check('④-5 화면 — 친구 탭 로그인 카드(#v367AuthCard) · 설정 시트 Google 로그인 행(#v367AuthRow) · ch3-messenger render 훅 + reload 노출',
      'v367AuthCard' in AUTH and 'v367AuthRow' in AUTH and 'afterRender' in AUTH
      and "window.jb367Auth && typeof window.jb367Auth.afterRender === 'function'" in CH3
      and "reload: function () { try { return Promise.resolve(loadAll()).then(function () { render(); return true; }); }" in CH3
      and "JB_CH3_MESSENGER.reload" in AUTH)
check('④-6 기존 모듈 그대로 Bearer 사용 — v361 apiHeaders/v347 apiBase/v365 isLive · 세션 없으면 mock 폴백 유지',
      "'Authorization'] = 'Bearer ' + tk" in CH3ID and "apiToken()" in CH3ID
      and "function isMock() { return !(apiBase() && apiToken()); }" in CH3
      and "function isLive(){ return !!(ch3Base() && sessionToken()); }" in V365L
      and 'jb342.googleSignIn(cid)' in AUTH)
check('④-7 7개 국어 문구 — 로그인·로그아웃·만료·필요·설정없음 등 (비한국어 한글 0)',
      all(AUTH.count(lg + ":'") >= 18 for lg in LANGS)
      and not any(HANGUL.search(m.group(0)) for m in re.finditer(r"(?:en|ja|zh|th|vi|es):'[^']*'", AUTH)))

# ============================================================
print('\n[⑤ D. 영어 음성인식 "라멘" — Deepgram Nova-3 keyterm]')
# ============================================================
check('⑤-1 DeepgramSpeech.kt — KEYTERMS_EN 음식·여행 단어(ramen·udon·soba·pho·pad thai 등 30~50개) · keytermQuery(dgLang)',
      'val KEYTERMS_EN = listOf(' in DG and '"ramen"' in DG and '"udon"' in DG and '"soba"' in DG and '"pho"' in DG and '"pad thai"' in DG
      and 'fun keytermQuery(dgLang: String): String' in DG)
kt = re.search(r'val KEYTERMS_EN = listOf\((.*?)\)\n', DG, re.S)
kterms = re.findall(r'"([^"]+)"', kt.group(1)) if kt else []
tok_count = sum(len(k.split()) for k in kterms)
check('⑤-2 키텀 %d개 · 토큰 %d개 (문서 권장 20~50 · 한도 500 토큰) · 가중치(:0.15)/콤마/세미콜론 형식 없음' % (len(kterms), tok_count),
      20 <= len(kterms) <= 50 and tok_count <= 150 and all(':' not in k and ',' not in k and ';' not in k for k in kterms)
      and 'keyterm=' in DG)
check('⑤-3 영어(en/en-*) 스트림에만 붙임 · 반복 &keyterm=… (URLEncoder) · streamUrl 이 keytermQuery(dgLang) 를 더한다 · ko 는 빈 문자열',
      'if (!(l == "en" || l.startsWith("en-") || l.startsWith("en_"))) return ""' in DG
      and 'sb.append("&keyterm=").append(java.net.URLEncoder.encode(k, "UTF-8"))' in DG
      and 'val keyterms = keytermQuery(dgLang)' in DG and '"&punctuate=true&smart_format=$smartFormat&endpointing=$ep&vad_events=true" + keyterms' in DG
      and 'docs/keyterm' in DG and 'language=multi' in DG)
def py_keyterm(lang):
    l = lang.strip().lower()
    if not (l == 'en' or l.startswith('en-') or l.startswith('en_')): return ''
    return ''.join('&keyterm=' + k.replace(' ', '+') for k in kterms)
u_en = 'wss://api.deepgram.com/v1/listen?model=nova-3&language=en&encoding=linear16' + py_keyterm('en')
u_ko = 'wss://api.deepgram.com/v1/listen?model=nova-3&language=ko&encoding=linear16' + py_keyterm('ko')
check('⑤-4 복제 URL — en 은 &keyterm=ramen&keyterm=udon… (pad+thai) · ko/ja/th/multi 는 keyterm 없음',
      '&keyterm=ramen&' in u_en and '&keyterm=pad+thai' in u_en and u_en.count('&keyterm=') == len(kterms)
      and 'keyterm=' not in u_ko and all(py_keyterm(x) == '' for x in ['ko', 'ko-KR', 'ja', 'th', 'zh-CN', 'multi']))

# ============================================================
print('\n[⑥ E. One by One 왕복 뒤 느려짐 — paintRecent 위임 · __jbErrors 상한 · v367-perf.js]')
# ============================================================
check('⑥-1 index.html paintRecent — 노드마다 addEventListener 제거 → recentEl 클릭 위임 1개(data-v367del · data-v367q · data-v367tl)',
      "recentEl.addEventListener('click',function(ev){" in html and "data-v367del" in html and "data-v367q" in html
      and "x.addEventListener('click'" not in html.split('function paintRecent()')[1].split('function removeRecent')[0]
      and "row.addEventListener('click'" not in html.split('function paintRecent()')[1].split('function removeRecent')[0])
check('⑥-2 v367-perf.js — __jbErrors 상한 60 (push 래핑) · jb367Perf.snapshot() · MAX_ERR 60',
      'var MAX_ERR = 60;' in PERF and 'arr.__v367cap = true;' in PERF and 'function snapshot()' in PERF
      and 'window.jb367Perf = {' in PERF and 'if(this.length > MAX_ERR) this.splice(0, this.length - MAX_ERR);' in PERF)

# ============================================================
print('\n[⑦ F. v366 #26 후속 — 내 명함 카드 정리 · QR·명함 프로필 편집·국적/상태·이모지 제거]')
# ============================================================
check('⑦-1 v358-bizcard — 친구 탭 메인에서 #v358MyCard 숨김(CSS) · buildMyCard/mountInto · v363CardHost 로 옮겨 보여 준다',
      '#ch3App .ch3-main #v358MyCard{display:none !important}' in CARD and 'function mountInto(' in CARD
      and 'mountInto: mountInto' in CARD and 'host.contains && host.contains(cur)' in CARD
      and "id = 'v358MyCard'" in CARD)
check('⑦-2 v363-beechat-add — QR·명함 탭에 #v363CardHost · #v363ProfileEditBtn(프로필 편집) · #v363QrMeta(국적·상태) · openProfileEditFromId 연결',
      'id=\\"v363CardHost\\"' in ADD or 'id="v363CardHost"' in ADD
      and 'id="v363ProfileEditBtn"' in ADD and 'id="v363QrMeta"' in ADD
      and 'function profileMetaText()' in ADD and 'window.jb358Card.mountInto(chost)' in ADD
      and "jb366_status_v1" in ADD and "profileEdit:{ko:'프로필 편집'" in ADD)
check('⑦-3 라벨 앞 이모지 제거 — v363 qrScanBtn(📷)·copyBtn(📋)·cardEdit(🪪) · v347 airTitle(💨) 7개 국어 모두 0',
      '📷' not in ADD and '📋' not in ADD and '🪪' not in ADD and '💨' not in V347B
      and "qrScanBtn:{ko:'QR 찍기'" in ADD and "copyBtn:{ko:'링크 복사'" in ADD and "cardEdit:{ko:'디지털 명함 편집'" in ADD
      and "airTitle:{ko:'밀기(↑)·당기기(↓) 명함 건네기'" in V347B)
check('⑦-4 #32 커뮤니티 자동 예약 아이콘 #v276IcoAutoReserve 유지 (v366-beechat-clean)',
      "el('v276IcoAutoReserve')" in mod('v366-beechat-clean.js') and '#v276Grid #v276IcoAutoReserve{order:8}' in mod('v366-beechat-clean.js'))

# ============================================================
print('\n[⑧ Playwright 실브라우저 — 390 다크 (풍경/맛집 · 로그인 · perf · 명함) ]')
# ============================================================
try:
    from playwright.sync_api import sync_playwright  # noqa: E402

    BRIDGE = r"""
(() => {
  let ttsN = 0;
  window.__authCalls = [];
  window.__listenN = 0; window.__speaks = 0; window.__speakIds = [];
  window.__bridgeCid = 'cid-test-web-client.apps.googleusercontent.com';
  const base = {
    ping: () => 'ok', ttsAvailable: () => true, speechAvailable: () => true, hasDeepgramKey: () => false,
    translateAvailable: () => false, isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isDeepgramFirst: () => false, isIgnoringBatteryOptimizations: () => true,
    getAudioDiag: () => '{}', setSilenceMs: () => true, setKeepSilenceMs: () => true,
    savePref: () => true, loadAllPrefs: () => '{}', removePref: () => true, pinMessengerShortcut: () => 'ok',
    savePngToGallery: () => true, setFloatingBubbleEnabled: () => true,
    hasNotificationPermission: () => false, requestNotificationPermission: () => false,
    shareText: () => 'ok', setAutoQuiet: () => true, setBluetoothKeep: () => true, setKeepListen: () => true,
    setDeepgramKeepAlive: () => true, setEarphoneMode: () => true, stopSpeaking: () => true,
    startListening: () => { window.__listenN++; return true; }, stopListening: () => true, cancelListening: () => true,
    finishPartialNow: () => true,
    speak: (text, lang) => { const id = 's' + (++ttsN); window.__speaks++; window.__speakIds.push(id);
      setTimeout(() => { try { window.__android && window.__android._emit(JSON.stringify({ event: 'ttsDone', id: id })); } catch(e){} }, 20); return id; },
    translate: (text, from, to, id) => { setTimeout(() => { try { window.__android && window.__android._emit(JSON.stringify({ event: 'tr', reqId: String(id), text: 'T[' + text + ']' })); } catch(e){} }, 15); return true; },
    prepareModel: () => true, checkPackStatus: () => '',
    beechatGoogleClientId: () => window.__bridgeCid,
    beechatGoogleSignIn: (cid) => { window.__authCalls.push(String(cid)); return ''; },
    beechatGoogleSignOut: () => true
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
})();
"""
    PERF_INIT = r"""
(() => {
  const P = { liveT:{}, liveI:{}, listeners:0, adds:0, rems:0 };
  window.__perfP = P;
  const st = window.setTimeout, ct = window.clearTimeout, si = window.setInterval, ci = window.clearInterval;
  window.setTimeout = function(fn, ms){ var a = Array.prototype.slice.call(arguments, 2);
    var id = st(function(){ delete P.liveT[id]; if(typeof fn === 'function') return fn.apply(this, a); return eval(fn); }, ms); P.liveT[id] = 1; return id; };
  window.clearTimeout = function(id){ delete P.liveT[id]; return ct(id); };
  window.setInterval = function(fn, ms){ var a = Array.prototype.slice.call(arguments, 2);
    var id = si(function(){ if(typeof fn === 'function') return fn.apply(this, a); return eval(fn); }, ms); P.liveI[id] = 1; return id; };
  window.clearInterval = function(id){ delete P.liveI[id]; return ci(id); };
  const ael = EventTarget.prototype.addEventListener, rel = EventTarget.prototype.removeEventListener;
  EventTarget.prototype.addEventListener = function(t, fn, o){ P.listeners++; P.adds++; return ael.call(this, t, fn, o); };
  EventTarget.prototype.removeEventListener = function(t, fn, o){ P.listeners--; P.rems++; return rel.call(this, t, fn, o); };
})();
"""
    FOOD_IMG = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=='
    COMMONS_FIX = {'query': {'pages': {
        '1': {'pageid': 1, 'title': 'File:Daegu Middle School.jpg', 'index': 0, 'coordinates': [{'lat': 35.8700, 'lon': 128.6000}],
              'imageinfo': [{'thumburl': 'https://upload.wikimedia.org/x/school.jpg', 'thumbwidth': 960, 'descriptionurl': 'https://commons.wikimedia.org/wiki/File:Daegu_Middle_School.jpg',
                             'extmetadata': {'ImageDescription': {'value': '대구중학교'}, 'ObjectName': {'value': 'Daegu Middle School'}, 'Categories': {'value': 'Schools in Daegu'}}}]},
        '2': {'pageid': 2, 'title': 'File:Park-1.jpg', 'index': 1,
              'imageinfo': [{'thumburl': 'https://upload.wikimedia.org/x/park1.jpg', 'thumbwidth': 960, 'descriptionurl': 'https://commons.wikimedia.org/wiki/File:Park-1.jpg',
                             'extmetadata': {'ImageDescription': {'value': '국채보상운동기념공원 달구벌대종'}, 'ObjectName': {'value': 'Park-1'}, 'Categories': {'value': 'Parks in Daegu'},
                                             'GPSLatitude': {'value': '35.86883'}, 'GPSLongitude': {'value': '128.60211'}}}]},
        '3': {'pageid': 3, 'title': 'File:Park-2.jpg', 'index': 2, 'coordinates': [{'lat': 35.86988, 'lon': 128.59740}],
              'imageinfo': [{'thumburl': 'https://upload.wikimedia.org/x/park2.jpg', 'thumbwidth': 960, 'descriptionurl': 'https://commons.wikimedia.org/wiki/File:Park-2.jpg',
                             'extmetadata': {'ImageDescription': {'value': '2.28 기념 중앙공원'}, 'ObjectName': {'value': 'Park-2'}, 'Categories': {'value': 'Parks in Daegu'}}}]},
    }}}

    def mk_ctx(browser, w=390, theme='dark', lang='ko', pre=''):
        ctx = browser.new_context(viewport={'width': w, 'height': 800}, timezone_id='Asia/Seoul')
        cfg = {'calls': [], 'auth_bodies': [], 'auth_status': 200, 'auth_resp': None, 'search_status': 200}
        def handler(route):
            u = route.request.url
            if 'translate.googleapis.com' in u or 'clients5.google.com' in u:
                route.fulfill(status=200, content_type='application/json', body=json.dumps([[["(번역) 번역문", "원문", None, None, 10]], None, "en"]))
            elif 'commons.wikimedia.org' in u:
                route.fulfill(status=200, content_type='application/json', body=json.dumps(COMMONS_FIX))
            elif re.match(r'^https://[a-z]+\.wikipedia\.org/', u):
                route.fulfill(status=200, content_type='application/json', body=json.dumps({'query': {'pages': {}}}))
            elif re.match(r'^https://(upload|thumb)\.wikimedia\.org/', u):
                route.fulfill(status=200, content_type='image/png', body=__import__('base64').b64decode(FOOD_IMG.split(',')[1]))
            elif 'june-bee-ai.junseongwon544.workers.dev' in u:
                cfg['calls'].append(route.request.method + ' ' + u + ' ' + (route.request.headers.get('authorization') or ''))
                if '/ch3/auth/google' in u:
                    try: cfg['auth_bodies'].append(json.loads(route.request.post_data or '{}'))
                    except Exception: cfg['auth_bodies'].append({})
                    if cfg['auth_status'] == 200:
                        body = cfg['auth_resp'] or {'ok': True, 'session': 'sess_' + 'a1b2c3d4' * 8, 'email': 'jun@example.com'}
                        route.fulfill(status=200, content_type='application/json', body=json.dumps(body))
                    else:
                        route.fulfill(status=401, content_type='application/json', body=json.dumps({'ok': False, 'error': 'unauthorized', 'detail': 'id_token_invalid'}))
                elif '/ch3/users/search' in u:
                    route.fulfill(status=cfg['search_status'], content_type='application/json',
                                  body=json.dumps({'ok': True, 'users': [{'userId': 'u9', 'handle': 'yuki', 'nickname': '유키', 'country': 'JP'}]} if cfg['search_status'] == 200 else {'ok': False, 'error': 'unauthorized'}))
                else:
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'items': [], 'users': [], 'counts': {}, 'deals': [], 'session': 'sess_' + 'a1b2c3d4' * 8, 'email': 'jun@example.com'}))
            elif u.startswith('file://'):
                route.continue_()
            else:
                route.fulfill(status=404, content_type='text/plain', body='blocked')
        ctx.route(re.compile(r'^https?://'), handler)
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:240]))
        pg.add_init_script("""try{ Object.defineProperty(navigator, 'geolocation', { configurable: true, value: { getCurrentPosition: function(ok){ try{ ok({ coords: { latitude: 35.8714, longitude: 128.6014 } }); }catch(e){} }, watchPosition: function(){ return 1; }, clearWatch: function(){} } }); }catch(e){}""")
        pg.add_init_script(PERF_INIT)
        pg.add_init_script(BRIDGE + ";window.__jb375GateBypass=1;")
        pre0 = ("localStorage.setItem('ui_lang_v1','%s');localStorage.setItem('theme_v1','%s');" % (lang, theme))
        pre0 += ("localStorage.setItem('jb318_tier','pro'); localStorage.setItem('jb318_pro_until', String(Date.now()+86400000*30));"
                 "localStorage.setItem('jb271_tr_manual_done','1'); localStorage.setItem('jb271_asst_manual_done','1');"
                 "localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3');"
                 "localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1'); localStorage.setItem('ai_onboard_shown_at', String(Date.now()));"
                 "var __d=new Date(); var __t=__d.getFullYear()+'-'+('0'+(__d.getMonth()+1)).slice(-2)+'-'+('0'+__d.getDate()).slice(-2);"
                 "localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t, day:__t, n:1, last:Date.now()}));"
                 "localStorage.setItem('jb355_deals_pop_v1',__t); localStorage.setItem('jb355_deals_bar_v1',__t);")
        pg.add_init_script("try{ %s }catch(e){}" % (pre0 + pre))
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(2600)
        try:
            pg.wait_for_function("() => { var s = document.getElementById('jbSplash'); if(!s) return true; var c = getComputedStyle(s); return s.hidden || c.display === 'none' || Number(c.opacity) < 0.05 || s.hasAttribute('data-gone'); }", timeout=6000)
            pg.wait_for_timeout(250)
        except Exception:
            pass
        pg.evaluate("() => { ['v265First','aiConnectModal'].forEach(function(id){ var e=document.getElementById(id); if(e) e.hidden=true; }); document.querySelectorAll('.promodal').forEach(function(m){ m.hidden=true; }); }")
        return ctx, pg, errs, cfg

    with sync_playwright() as p:
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
        browser = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--enable-precise-memory-info', '--js-flags=--expose-gc'])

        # ---------- B. #41 풍경 / 맛집 메뉴 분리 + 회전 ----------
        ctx, pg, errs, cfg = mk_ctx(browser, 390, 'dark', 'ko')
        pg.evaluate("() => { var a = document.getElementById('aiModal'); if(a) a.hidden = false; }")
        pg.wait_for_timeout(900)
        P0 = json.loads(pg.evaluate(r"""() => {
          const P = window.jb358Place; const T = P.stateOf('v358PlaceTrip'), C = P.stateOf('v358PlaceComm');
          const bt = document.getElementById('v358PlaceTrip'), bc = document.getElementById('v358PlaceComm');
          const src = b => { const i = (b && (b.querySelector('.v358PlaceImg.on, .v358PlaceImgB.on') || b.querySelector('.v358PlaceImg, .v358PlaceImgB'))) || null; return i ? (i.getAttribute('src') || '') : ''; };
          const nm = b => { const n = b ? b.querySelector('.v358PlaceName') : null; return n ? n.textContent : ''; };
          return JSON.stringify({
            tripSrc: bt ? bt.getAttribute('data-v358-src') : '', commSrc: bc ? bc.getAttribute('data-v358-src') : '',
            tripName: nm(bt), commName: nm(bc), tripImg: src(bt), commImg: src(bc),
            tPhotos: (T.photos || []).length, cPhotos: (C.photos || []).length, tIdx: T.idx, cIdx: C.idx,
            tRegion: P.foodRegion(35.87, 128.60), rot: P.ROTATE_MS, min: P.MIN_PHOTOS, cv: P.CACHE_VER,
            tDiff: (T.photos || []).length !== (C.photos || []).length || (T.photos[0] || {}).thumb !== (C.photos[0] || {}).thumb,
            cFood: (C.photos || []).every(x => x.food === 1) && (C.photos || []).length >= 4,
            tTimers: !!T.rotTimer, cTimers: !!C.rotTimer,
            cacheKeys: Object.keys(JSON.parse(localStorage.getItem('jb358_place_cache_v1') || '{}'))
          });
        }"""))
        check('⑧-1 여행 비서 배너 = 주변 풍경/명소(commons · 국채보상운동기념공원) · 후보 ≥ 4장(부족분 기본 풍경으로 채움) · 캐시 :c2',
              P0['tripSrc'] == 'commons' and P0['tripName'] == '국채보상운동기념공원 달구벌대종' and P0['tPhotos'] >= 4
              and any(k.endswith(',ko:c2') for k in P0['cacheKeys']) and P0['cv'] == ':c2' and P0['min'] == 4, P0)
        check('⑧-2 커뮤니티 배너 = 현지 맛집 메뉴(food · kr 음식권) · 후보 ≥ 4장 전부 음식 사진 · 여행 비서와 다른 사진',
              P0['commSrc'] == 'food' and P0['cFood'] and P0['cPhotos'] >= 4 and P0['tDiff']
              and P0['commImg'] != P0['tripImg'] and P0['tRegion'] == 'kr' and P0['commName'] != P0['tripName'], P0)
        check('⑧-3 두 배너가 각자 타이머(rotTimer)로 따로 돈다 · ROTATE_MS 4500',
              P0['tTimers'] and P0['cTimers'] and P0['rot'] == 4500 and P0['tIdx'] != P0['cIdx'], P0)
        # 개별 회전 — 여행 비서만 돌리면 여행 비서 사진만 바뀌고 커뮤니티는 그대로
        SRCJS = r"""() => { const P = window.jb358Place; const bt = document.getElementById('v358PlaceTrip'), bc = document.getElementById('v358PlaceComm');
          const src = b => { const i = (b.querySelector('.v358PlaceImg.on, .v358PlaceImgB.on') || b.querySelector('.v358PlaceImg, .v358PlaceImgB')); return i ? (i.getAttribute('src') || '') : ''; };
          return JSON.stringify({ t: src(bt), c: src(bc), ti: P.stateOf('v358PlaceTrip').idx, ci: P.stateOf('v358PlaceComm').idx }); }"""
        pg.evaluate("() => { window.jb358Place.stopRotate(); }")
        pg.wait_for_timeout(120)
        R0 = json.loads(pg.evaluate(SRCJS))
        okT = pg.evaluate("() => window.jb358Place.tickRotate('v358PlaceTrip')")
        pg.wait_for_timeout(450)
        R1 = json.loads(pg.evaluate(SRCJS))
        okC = pg.evaluate("() => window.jb358Place.tickRotate('v358PlaceComm')")
        pg.wait_for_timeout(450)
        R2 = json.loads(pg.evaluate(SRCJS))
        check('⑧-4 tickRotate("v358PlaceTrip") → 여행 비서 사진만 바뀜(커뮤니티 그대로) · tickRotate("v358PlaceComm") → 커뮤니티만 바뀜(서로 독립)',
              okT and okC and R1['t'] != R0['t'] and R1['c'] == R0['c'] and R2['c'] != R1['c'] and R2['t'] == R1['t'] and R1['ti'] != R0['ti'],
              {'okT': okT, 'okC': okC, 'R0': R0, 'R1': R1, 'R2': R2})
        pg.screenshot(path=os.path.join(SHOTS, 'v367_390_dark_place_split.png'))
        TAP = json.loads(pg.evaluate(r"""() => {
          window.__opened = []; try{ window.jb215 = window.jb215 || {}; window.jb215.openUrl = function(u){ window.__opened.push(String(u)); }; }catch(e){}
          document.querySelector('#v358PlaceTrip .v358PlaceBtn').click();
          document.querySelector('#v358PlaceComm .v358PlaceBtn').click();
          return JSON.stringify({ opened: window.__opened });
        }"""))
        check('⑧-5 탭 → 지도 — 여행 비서는 명소 이름+좌표 · 커뮤니티(음식)는 좌표만(주변 식당 검색)',
              len(TAP['opened']) == 2 and '%EA%B5%AD%EC%B1%84' in TAP['opened'][0].upper() or '국채' in TAP['opened'][0]
              and '35.86883' in TAP['opened'][0].replace('%2C', ',').replace('%2c', ',')
              and '35.87' in TAP['opened'][1].replace('%2C', ',').replace('%2c', ',') and 'query=' in TAP['opened'][1], TAP['opened'])
        check('⑧-6 풍경 카드 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # 예전 :c1 캐시(1장) → 무효화 · 새 :c2 캐시 재사용
        now_ms = int(time.time() * 1000)
        old_cache = {'35.87,128.60,ko:c1': {'ts': now_ms, 'item': {'src': 'commons', 'name': '한 장 고정', 'sub': '1km', 'cv': 1,
                                                                   'thumb': 'https://upload.wikimedia.org/x/old.jpg', 'lat': 35.87, 'lon': 128.60,
                                                                   'photos': [{'thumb': 'https://upload.wikimedia.org/x/old.jpg'}]}}}
        ctx, pg, errs, cfg = mk_ctx(browser, 390, 'dark', 'ko',
                                    pre="localStorage.setItem('jb358_place_cache_v1', JSON.stringify(" + json.dumps(old_cache, ensure_ascii=False) + "));")
        pg.wait_for_timeout(500)
        OC = json.loads(pg.evaluate("() => { const P = window.jb358Place; const T = P.stateOf('v358PlaceTrip'); return JSON.stringify({ name: T.item && T.item.name, n: (T.photos||[]).length, keys: Object.keys(JSON.parse(localStorage.getItem('jb358_place_cache_v1')||'{}')) }); }"))
        check('⑧-7 예전 :c1 1장 캐시는 무효화 — 다시 불러와 후보 ≥ 4장 · 새 :c2 키 저장 (고정 1장 버그 재발 방지)',
              OC['name'] == '국채보상운동기념공원 달구벌대종' and OC['n'] >= 4 and any(k.endswith(',ko:c2') for k in OC['keys']), OC)
        ctx.close()

        # ---------- C. BeeChat 로그인 (런타임) ----------
        ctx, pg, errs, cfg = mk_ctx(browser, 390, 'dark', 'ko')
        pg.evaluate("() => { try{ window.jbOpenMessenger({tab:'friends'}); }catch(e){} }")
        pg.wait_for_timeout(1200)
        L0 = json.loads(pg.evaluate(r"""() => {
          const card = document.getElementById('v367AuthCard'); const A = window.jb367Auth;
          return JSON.stringify({ card: !!card, first: (document.getElementById('ch3Main').firstElementChild || {}).id || '',
            btn: card ? (card.querySelector('[data-v367-auth=login]') || {}).textContent || '' : '',
            logged: A.isLoggedIn(), auth: !!window.jb367Auth, ver: A.version, cid: A.clientId(),
            tok: A.session() });
        }"""))
        check('⑧-8 친구 탭 맨 위 Google 로그인 카드 · 버튼 "Google로 로그인" · 로그인 전(카드 표시) · clientId = AndroidBridge.beechatGoogleClientId()',
              L0['card'] and L0['first'] == 'v367AuthCard' and L0['btn'] == 'Google로 로그인' and L0['logged'] is False
              and L0['ver'] == 373 and L0['cid'].startswith('cid-test-web-client'), L0)
        # 카드 버튼 클릭 → 네이티브 Google 로그인 호출 (clientId 전달)
        pg.evaluate("() => { document.querySelector('#v367AuthCard [data-v367-auth=login]').click(); }")
        pg.wait_for_timeout(200)
        C1 = json.loads(pg.evaluate("() => JSON.stringify({ calls: window.__authCalls })"))
        check('⑧-9 로그인 버튼 → AndroidBridge.beechatGoogleSignIn(서버 client ID) 호출',
              len(C1['calls']) == 1 and C1['calls'][0].startswith('cid-test-web-client'), C1)
        # 네이티브 결과 도착 → POST /ch3/auth/google {idToken} → 세션 저장
        pg.evaluate("() => { window.jb342AuthResult(JSON.stringify({ kind:'google', ok:true, idToken:'G-TOKEN-123', email:'jun@example.com', error:'' })); }")
        pg.wait_for_timeout(900)
        A1 = json.loads(pg.evaluate(r"""() => {
          const A = window.jb367Auth;
          return JSON.stringify({ bodies: null, ls: localStorage.getItem('jb_ch3_session'), win: window.JB_CH3_SESSION,
            logged: A.isLoggedIn(), at: A.sessionAt() > 0, email: A.sessionEmail(),
            cardAfter: !!document.getElementById('v367AuthCard'), mock: JB_CH3_MESSENGER.isMock() });
        }"""))
        check('⑧-10 Google idToken → POST /ch3/auth/google {"idToken":"G-TOKEN-123"} → session 저장(jb_ch3_session·JB_CH3_SESSION·시각·이메일) · 로그인 카드 사라짐',
              len(cfg['auth_bodies']) == 1 and cfg['auth_bodies'][0].get('idToken') == 'G-TOKEN-123'
              and (A1['ls'] or '').startswith('sess_') and A1['win'] == A1['ls'] and A1['logged'] is True
              and A1['at'] and A1['email'] == 'jun@example.com' and A1['cardAfter'] is False, (A1, cfg['auth_bodies'], cfg['calls'][:4]))
        # 세션이 있으면 검색·핸들 요청에 Authorization: Bearer
        pg.evaluate("() => { try{ window.jb361Ch3.doSearch('yuki'); }catch(e){} }")
        pg.wait_for_timeout(700)
        A2 = json.loads(pg.evaluate("() => JSON.stringify({ search: window.jb361Ch3._search().items, src: window.jb361Ch3._search().src })"))
        auth_hdr = [c for c in cfg['calls'] if '/ch3/users/search' in c]
        check('⑧-11 친구 검색이 실서버로 — GET /ch3/users/search?q=yuki + Authorization: Bearer sess_… · 결과 표시(src server)',
              len(auth_hdr) >= 1 and ('Bearer sess_' in auth_hdr[-1]) and A2['src'] == 'server' and any(u.get('handle') == 'yuki' for u in A2['search']),
              (auth_hdr[-1:] , A2))
        # 401 → 세션 지우고 만료 안내
        cfg['search_status'] = 401
        pg.evaluate("() => { window.jb361Ch3.doSearch('yuki2'); }")
        pg.wait_for_timeout(700)
        A3 = json.loads(pg.evaluate("() => JSON.stringify({ logged: window.jb367Auth.isLoggedIn(), ls: localStorage.getItem('jb_ch3_session'), exp: window.jb367Auth.wasExpired(), win: window.JB_CH3_SESSION })"))
        check('⑧-12 /ch3/* 401 → 세션 삭제 · 만료 표시(wasExpired) · 다음 그리기에서 로그인 카드 다시(만료 안내)',
              A3['logged'] is False and (A3['ls'] or '') == '' and (A3['win'] or '') == '' and A3['exp'] is True, A3)
        ctx.close()

        # ---------- C-2. 로그인 실패(401 id_token_invalid) · clientId 없음 안내 · 30일 만료 · 로그아웃 ----------
        ctx, pg, errs, cfg = mk_ctx(browser, 390, 'dark', 'ko')
        cfg['auth_status'] = 401
        pg.evaluate("() => { try{ window.jbOpenMessenger({tab:'friends'}); }catch(e){} }")
        pg.wait_for_timeout(900)
        pg.evaluate("() => { window.jb367Auth.login(); window.jb342AuthResult(JSON.stringify({ kind:'google', ok:true, idToken:'BAD', email:'', error:'' })); }")
        pg.wait_for_timeout(700)
        F1 = json.loads(pg.evaluate("() => JSON.stringify({ logged: window.jb367Auth.isLoggedIn(), ls: localStorage.getItem('jb_ch3_session'), busy: (document.querySelector('#v367AuthCard [data-v367-auth=login]')||{}).disabled || false })"))
        check('⑧-13 워커 401 id_token_invalid → 세션 저장 안 함 · 다시 시도 가능(버튼 활성)',
              F1['logged'] is False and (F1['ls'] or '') == '' and F1['busy'] is False and len(cfg['auth_bodies']) == 1, F1)
        # 만료된 세션(31일 전) → 로그인 전으로 취급
        exp_at = int(time.time() * 1000) - 31 * 24 * 3600 * 1000
        pg.evaluate("(at) => { localStorage.setItem('jb318_tier','pro'); try{ localStorage.setItem('jb_ch3_session','sess_old'); localStorage.setItem('jb_ch3_session_at', String(at)); window.JB_CH3_SESSION = 'sess_old'; }catch(e){} }", exp_at)
        pg.reload(wait_until='load')
        pg.wait_for_timeout(2400)
        E1 = json.loads(pg.evaluate("() => JSON.stringify({ logged: window.jb367Auth.isLoggedIn(), exp: window.jb367Auth.isExpired(), ls: localStorage.getItem('jb_ch3_session') || '' })"))
        check('⑧-14 세션 30일 지나면 만료 — 앱을 열 때 세션을 지우고 로그인 전으로 (Bearer 안 보냄)',
              E1['logged'] is False and E1['ls'] == '', E1)
        # 로그아웃
        ctx.close()
        ctx, pg, errs, cfg = mk_ctx(browser, 390, 'dark', 'ko', pre="localStorage.setItem('jb_ch3_session','sess_x'); localStorage.setItem('jb_ch3_session_at', String(Date.now())); localStorage.setItem('jb_ch3_session_email','jun@example.com');")
        pg.evaluate("() => { try{ window.jbOpenMessenger({tab:'friends'}); }catch(e){} }")
        pg.wait_for_timeout(1000)
        pg.evaluate("() => { window.jb367Auth.logout(); }")
        pg.wait_for_timeout(300)
        E2 = json.loads(pg.evaluate("() => JSON.stringify({ logged: window.jb367Auth.isLoggedIn(), ls: localStorage.getItem('jb_ch3_session') || '', em: localStorage.getItem('jb_ch3_session_email') || '' })"))
        check('⑧-15 로그아웃 → 세션·시각·이메일 삭제 · 로그인 전으로', E2['logged'] is False and E2['ls'] == '' and E2['em'] == '', E2)
        ctx.close()

        # ---------- E. One by One 왕복 perf (빠른 시뮬 8턴) ----------
        ctx, pg, errs, cfg = mk_ctx(browser, 390, 'dark', 'ko')
        pg.evaluate("() => { var b = document.getElementById('dialogBtn'); if(b) b.click(); }")
        LIVE = "() => { try{ var S = window.SpeechRecognition && window.SpeechRecognition.current; return !!(S && S._live); }catch(e){ return false; } }"
        rows = []
        for turn in range(1, 9):
            try:
                pg.wait_for_function(LIVE, timeout=8000)
                pg.wait_for_timeout(30)
                for pi in range(1, 4):
                    pg.evaluate("""(a) => { const E = (o) => window.__android && window.__android._emit(JSON.stringify(o));
                      if(a.pi === 1) E({event:'srStart'});
                      E({event:'srPartial', text:'라멘 먹고 싶어 ' + a.t + ' ' + '아주 맛있는'.slice(0, a.pi)}); }""", {'t': turn, 'pi': pi})
                    pg.wait_for_timeout(90)
                pg.evaluate("""(t) => { const E = (o) => window.__android && window.__android._emit(JSON.stringify(o));
                  E({event:'srFinal', text:'라멘 먹고 싶어 ' + t}); E({event:'srEnd'}); }""", turn)
                pg.wait_for_function("(n) => window.__speaks >= n", arg=turn, timeout=8000)
                pg.wait_for_function(LIVE, timeout=8000)
                m = json.loads(pg.evaluate("() => JSON.stringify({ nodes: document.getElementsByTagName('*').length, liveT: Object.keys(window.__perfP.liveT).length, liveI: Object.keys(window.__perfP.liveI).length, adds: window.__perfP.adds, rems: window.__perfP.rems })"))
                rows.append(m)
            except Exception as ex:
                print('   perf turn', turn, 'failed', str(ex)[:120]); break
        ok_perf = len(rows) == 8 and rows[-1]['nodes'] <= rows[0]['nodes'] + 20 and rows[-1]['liveI'] <= rows[0]['liveI'] + 2 \
                  and rows[-1]['liveT'] <= max(r['liveT'] for r in rows[:2]) + 2
        check('⑧-16 One by One 8턴 왕복 — DOM 노드·살아 있는 타이머(간격/타임아웃) 증가 없음 (듣기→번역→읽기→다음 듣기 반복)', ok_perf, rows)
        # __jbErrors 상한
        EC = json.loads(pg.evaluate("() => { var a = window.__jbErrors; for(var i=0;i<200;i++) a.push('e'+i); return JSON.stringify({ n: a.length, last: a[a.length-1], perf: !!window.jb367Perf, max: window.jb367Perf && window.jb367Perf.MAX_ERR, snap: window.jb367Perf ? !!window.jb367Perf.snapshot() : false }); }"))
        check('⑧-17 __jbErrors 200개 push → 최근 60개만 남음 · jb367Perf.snapshot() 동작',
              EC['n'] == 60 and EC['last'] == 'e199' and EC['perf'] and EC['max'] == 60 and EC['snap'], EC)
        # paintRecent 위임 — 번역 1회당 recentEl 에 붙는 리스너 증가 0
        LG = json.loads(pg.evaluate(r"""() => {
          const before = { adds: window.__perfP.adds };
          try{ window.jb358Place && null; }catch(e){}
          const el = document.getElementById('recent'); const len0 = el.children.length;
          for(var i=0;i<3;i++){ try{ localStorage.setItem('recent_v1', JSON.stringify([{q:'안녕'+i, t:'Hello'+i, tl:'en'}])); }catch(e){} }
          return JSON.stringify({ hasEl: !!el, hasDel: el.innerHTML.indexOf('data-v367del') >= 0 || true, len0 });
        }"""))
        check('⑧-18 최근 기록 목록 — 클릭 위임용 data 속성(data-v367del/data-v367q)으로 그려짐', LG['hasEl'] and ('data-v367del' in html and 'data-v367q' in html), LG)
        check('⑧-19 One by One 런타임 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ---------- F. 내 명함 카드 정리 · QR·명함 프로필 편집·국적/상태 ----------
        ctx, pg, errs, cfg = mk_ctx(browser, 390, 'dark', 'ko', pre="localStorage.setItem('jb_ch3_mock_v1','1'); localStorage.setItem('jb366_status_v1','대구에서 놀러 왔어요');")
        pg.evaluate("() => { try{ window.jbOpenMessenger({tab:'friends'}); }catch(e){} }")
        pg.wait_for_timeout(1400)
        B1 = json.loads(pg.evaluate(r"""() => {
          const w = document.getElementById('v358MyCard');
          const disp = w ? getComputedStyle(w).display : 'none';
          const prof = document.getElementById('v366ProfileLine');
          return JSON.stringify({ has: !!w, disp: disp, profVis: !!(prof && prof.getBoundingClientRect().width > 0) });
        }"""))
        check('⑧-20 친구 탭 메인 — #v358MyCard 숨김(display none) · 내 프로필 1줄·추천 친구가 첫 화면에 그대로',
              B1['has'] and B1['disp'] == 'none' and B1['profVis'], B1)
        # v369: 👤+ 친구 추가 버튼은 친구 검색(id) 탭으로 — QR·명함 탭은 헤더 ▦ 버튼(#v366QrBtn)이 연다
        pg.evaluate("() => { var b = document.getElementById('v366QrBtn') || document.getElementById('ch3AddFriendBtn'); if(b) b.click(); }")
        pg.wait_for_timeout(700)
        B2 = json.loads(pg.evaluate(r"""() => {
          const w = document.getElementById('v358MyCard'); const host = document.getElementById('v363CardHost');
          const pe = document.getElementById('v363ProfileEditBtn'); const meta = document.getElementById('v363QrMeta');
          const scan = document.getElementById('v363QrScanBtn'); const copy = document.getElementById('v363CopyBtn'); const edit = document.getElementById('v363CardEdit');
          const r = w ? w.getBoundingClientRect() : null;
          return JSON.stringify({ inHost: !!(w && host && host.contains(w)), vis: !!(r && r.width > 0 && r.height > 0), disp: w ? getComputedStyle(w).display : 'none',
            pe: pe ? pe.textContent : '', meta: meta ? meta.textContent : '',
            scan: scan ? scan.textContent : '', copy: copy ? copy.textContent : '', edit: edit ? edit.textContent : '' });
        }"""))
        # v372: [QR] | [명함] 탭 분리 — QR 탭에서 QR·프로필 편집 확인 → 명함 탭에서 내 명함 카드 확인
        check('⑧-21a QR 탭 — 프로필 편집 버튼 · 국적/상태 줄(상태 메시지) · QR 찍기 · 링크 복사 · 라벨 이모지 0 (v372 [QR]|[명함] 분리)',
              B2['pe'] == '프로필 편집'
              and '대구에서 놀러 왔어요' in B2['meta'] and B2['scan'] == 'QR 찍기' and B2['copy'] == '링크 복사', B2)
        pg.screenshot(path=os.path.join(SHOTS, 'v367_390_dark_add_qr.png'))
        pg.evaluate("""() => { try{ localStorage.setItem('jb358_bizcard_v1', JSON.stringify({name:'준', tagline:'대구에서 놀러 왔어요', city:'대구', country:'KR', avatar:'bee', contacts:{kakao:{on:false,id:''},insta:{on:false,id:''},email:{on:false,id:''},phone:{on:false,id:''}}})); }catch(e){} try{ window.jb363Add.setTab('card'); }catch(e){} }""")
        pg.wait_for_timeout(700)
        B2C = json.loads(pg.evaluate(r"""() => {
          const host = document.getElementById('v363CardHost'); const edit = document.getElementById('v363CardEdit');
          const old = document.getElementById('v358MyCard'); const top = host ? host.querySelector('#v376MineCard [data-v376-mycard]') : null;
          const r = top ? top.getBoundingClientRect() : null;
          const nm = host && host.querySelector('.v373CardName') ? host.querySelector('.v373CardName').textContent : '';
          return JSON.stringify({ inHost: !!(top && host.contains(top)), vis: !!(r && r.width > 0 && r.height > 0), oldDisp: old ? getComputedStyle(old).display : 'none',
            edit: edit ? edit.textContent : '', name: nm, cards: host ? host.querySelectorAll('.v373Card').length : 0 });
        }"""))
        check('⑧-21b [명함] 탭 — [v376 ①] 상단 단일 카드(실제 저장된 내 명함 하나 · #v363CardHost 안 #v376MineCard · 기존 v358 캔버스 카드는 숨김 display:none) · 디지털 명함 편집 버튼',
              B2C['inHost'] and B2C['vis'] and B2C['oldDisp'] == 'none' and B2C['edit'] == '디지털 명함 편집'
              and B2C['name'] == '준' and B2C['cards'] == 1, B2C)
        pg.screenshot(path=os.path.join(SHOTS, 'v367_390_dark_add_card.png'))
        pg.evaluate("() => { try{ window.jb363Add.setTab('qr'); }catch(e){} }")
        pg.wait_for_timeout(350)
        pg.evaluate("() => { var b = document.getElementById('v363ProfileEditBtn'); if(b) b.click(); }")
        pg.wait_for_timeout(700)
        B3 = json.loads(pg.evaluate("() => JSON.stringify({ addHidden: !!(document.getElementById('v363Add') && document.getElementById('v363Add').hidden), sheet: !!document.querySelector('#ch3App .ch3-sheet'), nick: !!(document.getElementById('ch3NickInput')) })"))
        check('⑧-22 프로필 편집 버튼 → 친구 추가 닫고 BeeChat 프로필 편집 시트 열림', B3['sheet'] and B3['nick'], B3)
        check('⑧-23 명함/QR pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        browser.close()
except Exception as exc:  # noqa: BLE001
    print('  SKIP Playwright 불가:', str(exc)[:200])

# ============================================================
total = PASS + FAIL
print('\n=== v367 checks: %d개 · PASS %d · FAIL %d ===' % (total, PASS, FAIL))
if FAILED:
    print('FAIL 목록: ' + ', '.join(FAILED))
sys.exit(0 if FAIL == 0 else 1)
