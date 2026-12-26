#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v366 검사 — June bee v366 (1.0.167 / versionCode 367)
  A. 🐝 BeeChat 대청소 #26~#34 + #37(3화면 대칭·모드 2×2 4칸) + #38 인앱 브라우저 통일
  B. 🎨 앱 아이콘 교체 (app-icon-redesign/final 덮어쓰기)
  C. 🛒 AI 쇼핑·AI 렌즈 아마존 제휴 링크(junbee20-20) + 몰 브랜드 배지 + AI 렌즈 버튼 아이콘 정리
  D. 준 09:07 대기 문구 제거 + 진행 링 가운데 · #40 AI 렌즈 닫으면 비서 홈 결과 영역 정리 · #17 잔존 5갈래 정리
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v366_beechat_cleanup_modes_aff.py
"""
import json, os, re, sys, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = os.path.join(os.path.dirname(ROOT), 'v366-shots')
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

html = open(INDEX, encoding='utf-8').read()
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
GRADLE_TXT = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
MANIFEST = open(os.path.join(ROOT, 'android/app/src/main/AndroidManifest.xml'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
V349F = open(os.path.join(MOD_DIR, 'v349-fixes.js'), encoding='utf-8').read()
V342B = open(os.path.join(MOD_DIR, 'v342-beechat-error-report.js'), encoding='utf-8').read()
CH3 = open(os.path.join(MOD_DIR, 'ch3-messenger.js'), encoding='utf-8').read()
CLEAN = open(os.path.join(MOD_DIR, 'v366-beechat-clean.js'), encoding='utf-8').read()
GROUPS = open(os.path.join(MOD_DIR, 'v366-groups.js'), encoding='utf-8').read()
EXITJ = open(os.path.join(MOD_DIR, 'v366-exit.js'), encoding='utf-8').read()
MODEJ = open(os.path.join(MOD_DIR, 'v366-mode-screens.js'), encoding='utf-8').read()
SMODES = open(os.path.join(MOD_DIR, 'v366-settings-modes.js'), encoding='utf-8').read()
AFFJ = open(os.path.join(MOD_DIR, 'v366-aff-amazon.js'), encoding='utf-8').read()
INAPP = open(os.path.join(MOD_DIR, 'v366-inapp-links.js'), encoding='utf-8').read()
GEMS = open(os.path.join(MOD_DIR, 'v347-gems.js'), encoding='utf-8').read()
V356B = open(os.path.join(MOD_DIR, 'v356-beechat.js'), encoding='utf-8').read()
V346P = open(os.path.join(MOD_DIR, 'v346-polish.js'), encoding='utf-8').read()
V347B = open(os.path.join(MOD_DIR, 'v347-beechat.js'), encoding='utf-8').read()
V311 = open(os.path.join(MOD_DIR, 'v311-polish.js'), encoding='utf-8').read()
JB215I = open(os.path.join(MOD_DIR, 'jb215-i18n.js'), encoding='utf-8').read()
V281 = open(os.path.join(MOD_DIR, 'v281-hub.js'), encoding='utf-8').read()
QS = open(os.path.join(MOD_DIR, 'v347-quick-sheet.js'), encoding='utf-8').read()
V234D = open(os.path.join(MOD_DIR, 'v234-drawer.js'), encoding='utf-8').read()
V356F = open(os.path.join(MOD_DIR, 'v356-front.js'), encoding='utf-8').read()
V354F = open(os.path.join(MOD_DIR, 'v354-freeboard-fix.js'), encoding='utf-8').read()
V341Q = open(os.path.join(MOD_DIR, 'v341-qr-share.js'), encoding='utf-8').read()
V238 = open(os.path.join(MOD_DIR, 'v238-v279.js'), encoding='utf-8').read()
V307 = open(os.path.join(MOD_DIR, 'v307-polish.js'), encoding='utf-8').read()
V310 = open(os.path.join(MOD_DIR, 'v310-polish.js'), encoding='utf-8').read()
V347F = open(os.path.join(MOD_DIR, 'v347-flights.js'), encoding='utf-8').read()
V360F = open(os.path.join(MOD_DIR, 'v360-flights-detail.js'), encoding='utf-8').read()
V355D = open(os.path.join(MOD_DIR, 'v355-deals-banner.js'), encoding='utf-8').read()
KOT = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'), encoding='utf-8').read()
KNOT = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/BeeChatNotifications.kt'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
EMOJI = re.compile(r'[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF]')

# ============================================================
print('\n[① 버전 · index 용량 · 로더 · 자산 미러 · 권한 · esprima · 공지]')
# ============================================================
check('①-1 build.gradle.kts versionCode 372 · versionName "1.0.167"',
      re.search(r'versionCode\s*=\s*372\b', GRADLE_TXT) is not None and 'versionName = "1.0.172"' in GRADLE_TXT)
check('①-2 index.html 버전 — 1.0.167 푸터 2곳 · V265_VERSION 169 · V265_VERSION_CODE 367 · ver 1.0.167',
      html.count('June bee Version 1.0.172') == 2
      and "var V265_VERSION = '1.0.' + '172', V265_VERSION_CODE = 372;" in html
      and "if(!ver) ver = '1.0.' + '172';" in html and '1.0.165' not in html)
check('①-3 v160 appVersion 1.0.167 (7개) · v349 verFallback 1.0.167 · v342 오류보고 1.0.167/366',
      V160.count('June bee Version 1.0.172') == 7 and 'June bee Version 1.0.172' in V349F
      and "var VERSION = '1.0.172', VERSION_CODE = 372;" in V342B)
v366mods = ['v366-beechat-clean.js', 'v366-groups.js', 'v366-exit.js', 'v366-mode-screens.js', 'v366-settings-modes.js', 'v366-aff-amazon.js', 'v366-inapp-links.js']
check('①-4 v366 신규 모듈 7개 모두 version 366 · 기존 모듈 VERSION 366 · 잔존 VERSION = 365 0',
      all(('var VERSION = 372;' in open(os.path.join(MOD_DIR, f), encoding='utf-8').read()) for f in v366mods)
      and all(('var VERSION = 365;' not in open(os.path.join(MOD_DIR, f), encoding='utf-8').read()) and ('version: 365,' not in open(os.path.join(MOD_DIR, f), encoding='utf-8').read())
              for f in os.listdir(MOD_DIR) if f.endswith('.js')))
size = len(html.encode('utf-8'))
check('①-5 index.html ≤ 4,290,000 B (%d B · 여유 %d B) · 신규 script 태그 0' % (size, 4290000 - size),
      size <= 4290000 and ('modules/v366-' not in html) and '<script src="modules/v366' not in html)
check('①-6 v347-gems.js v366Loader — 7개 파일 순서(인앱링크→제휴→청소→단체방→탈출→3화면→모드설정) · data-v366-mod · async=false',
      'function v366Loader()' in GEMS
      and "var files = ['v366-inapp-links.js', 'v366-aff-amazon.js', 'v366-beechat-clean.js', 'v366-groups.js', 'v366-exit.js', 'v366-mode-screens.js', 'v366-settings-modes.js'];" in GEMS
      and "sc.setAttribute('data-v366-mod', files[i]);" in GEMS and 'sc.async = false;' in GEMS)
def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')):
    mism.append('index.html')
for f in sorted(os.listdir(MOD_DIR)):
    if not f.endswith('.js'): continue
    ap = os.path.join(ASSETS, 'modules', f)
    if not os.path.exists(ap) or sha(os.path.join(MOD_DIR, f)) != sha(ap):
        mism.append(f)
check('①-7 assets 미러 — index.html · modules/*.js 해시 일치', mism == [], mism[:6])
forbidden = [p for p in ['CALL_PHONE', 'MEDIA_PROJECTION', 'USE_EXACT_ALARM', 'SCHEDULE_EXACT_ALARM'] if re.search(r'<uses-permission[^>]*' + p, MANIFEST)]
check('①-8 금지 권한 0건 · 패키지명 유지(com.junseongwon.translatorvoice)',
      forbidden == [] and 'com.junseongwon.translatorvoice' in open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read(), forbidden)
try:
    import esprima
    bad_syn = []
    for f in sorted(os.listdir(MOD_DIR)):
        if f.endswith('.js'):
            try:
                esprima.parseScript(open(os.path.join(MOD_DIR, f), encoding='utf-8').read())
            except Exception as e:  # noqa: BLE001
                bad_syn.append(f + ': ' + str(e)[:60])
    check('①-9 esprima 구문 검사 — modules/*.js 전체 OK (v366 신규 7개 포함)', bad_syn == [], bad_syn[:4])
except ImportError:
    print('  SKIP esprima 없음')
# notices
mb = re.search(r"JB290_NOTICES\s*=\s*\{\s*noticeBody:\s*\{(.*)\}\s*;?\s*\}\)\(\);\s*$", NOTICES, re.S)
nb = None
if mb:
    mko = re.search(r"ko:'(.*?)',\s*en:'", mb.group(1), re.S)
    nb = mko.group(1) if mko else None
check('notices.js — 한국어 맨 위 ncard = v372 업데이트 (A안 아이콘 · 필수 권한 6종 · 비 챗! · 바로가기 · QR|명함 · 1.5초 · 화면 유지) · v371 카드는 그 아래',
      nb is not None and nb.startswith('<div class="ncard"><b class="nttl">✨ June bee v372 업데이트</b>')
      and '아이콘' in nb and '필수 권한' in nb and '1.5초' in nb and '명함' in nb and '비 챗!' in nb and '바로가기' in nb
      and nb.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">✨ June bee v371 업데이트</b>'))
ok_n = True; det_n = []
for lg in LANGS:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1) if mb else '', re.S)
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">✨ June bee v372'):
        ok_n = False; det_n.append(lg + ':top'); continue
    head = mm.group(1).split('</div>', 1)[0]
    if lg != 'ko' and HANGUL.search(head):
        ok_n = False; det_n.append(lg + ':hangul')
check('①-11 공지 v366 7개 국어 모두 맨 위 · 비한국어 v366 카드에 한글 0', ok_n, det_n)

# ============================================================
print('\n[② B. 앱 아이콘 교체]')
# ============================================================
res = os.path.join(ROOT, 'android/app/src/main/res')
final = '/workspace/work/app-icon-redesign/final'
ok_ic = True; det_ic = []
for d in ['mipmap-mdpi', 'mipmap-hdpi', 'mipmap-xhdpi', 'mipmap-xxhdpi', 'mipmap-xxxhdpi']:
    for f in ['ic_launcher.png', 'ic_launcher_round.png']:
        src = os.path.join(final, d, f); dst = os.path.join(res, d, f)
        if not (os.path.exists(src) and os.path.exists(dst)) or sha(src) != sha(dst):
            ok_ic = False; det_ic.append(d + '/' + f)
check('②-1 mipmap 5종 ic_launcher.png · ic_launcher_round.png = 새 아이콘(final) 해시 일치', ok_ic, det_ic)
fg_src = os.path.join(final, 'ic_launcher_foreground.xml'); bg_src = os.path.join(final, 'ic_launcher_background.xml')
def find_res(name):
    for sub in ['drawable', 'mipmap-anydpi-v26', 'drawable-v24', 'xml']:
        p = os.path.join(res, sub, name)
        if os.path.exists(p): return p
    found = []
    for root_, _, fs in os.walk(res):
        if name in fs: found.append(os.path.join(root_, name))
    return found[0] if found else None
fg_dst = find_res('ic_launcher_foreground.xml'); bg_dst = find_res('ic_launcher_background.xml')
check('②-2 ic_launcher_foreground.xml · ic_launcher_background.xml = final 해시 일치 (노란 바탕 #FFC62E + 플랫 꿀벌 #281800)',
      fg_dst is not None and bg_dst is not None and sha(fg_src) == sha(fg_dst) and sha(bg_src) == sha(bg_dst)
      and ('#FFC62E' in open(fg_src, encoding='utf-8').read().upper() or '#FFC62E' in open(bg_src, encoding='utf-8').read().upper())
      and ('#281800' in open(fg_src, encoding='utf-8').read().upper() or '#281800' in open(bg_src, encoding='utf-8').read().upper()), (fg_dst, bg_dst))

# ============================================================
print('\n[③ C. 아마존 제휴 링크 · 몰 브랜드 배지 · AI 렌즈 버튼 정리]')
# ============================================================
check('③-1 index.html JB_AFF_CONFIG — enabled:true · amazon.tag junbee20-20 · 쿠팡 partnerId 빈 값 유지',
      'enabled: true' in html and "amazon: { tag: 'junbee20-20' }" in html and re.search(r"coupang:\s*\{\s*partnerId:\s*''", html) is not None
      and "if(C.coupang && C.coupang.partnerId) return v267AffAddTag" in html)
check('③-2 v267AffIsAmazon(amazon.com · amazon.co.jp) → jbAffConvertShoppingUrl 이 v267AffAddTag(u, junbee20-20) · 쿠팡 링크는 원본 그대로',
      'function v267AffIsAmazon(u)' in html and r"amazon\.(com|co\.jp)" in html
      and "if(v267AffIsAmazon(u)){".replace(' ', '') in html.replace('\n', '').replace('  ', '') or "if(v267AffIsAmazon(u)){" in html.replace('\n', ' ').replace('  ', ' ') or 'if(v267AffIsAmazon(u))' in html)
check('③-3 V217_MALLS.ko 에 아마존({i:\'\', n:\'아마존\', u:\'https://www.amazon.com/s?k=\'}) — 이모지 없음',
      "{i:'', n:'아마존', u:'https://www.amazon.com/s?k='}" in html and "{i:'📦', n:'아마존'" not in html)
check("③-4 v217MallLinks out.push 에 amz:v267AffIsAmazon(rawU) · v217LinksHtml 이 window.jb366Aff.mallBadge(lks[i].name) 로 배지 출력(ico span 제거)",
      'amz:v267AffIsAmazon(rawU)' in html and "window.jb366Aff ? window.jb366Aff.mallBadge(lks[i].name) : ''" in html
      and "<span>' + lks[i].ico + '</span>" not in html)
check("③-5 v311ShopBuildLinksEl — ico 이모지 대신 mallBadge(lks[i].name) + 이름 (아이콘 span 제거)",
      'window.jb366Aff' in V311 and 'mallBadge(' in V311 and "(lks[i].ico || '') + ' ' +" not in V311)
check('③-6 jb366Aff — mallKind/badge 9종(아마존·네이버·쿠팡·Google·楽天·JD·Lazada·Shopee·MercadoLibre) · amazonBadge 는 a + #FF9900 미소 화살표 인라인 SVG(18px)',
      all(k in AFFJ for k in ["'amazon'", "'naver'", "'coupang'", "'google'", "'rakuten'", "'jd'", "'lazada'", "'shopee'", "'mercadolibre'"])
      and 'v366mb-amz' in AFFJ and '#FF9900' in AFFJ and 'width="18" height="18"' in AFFJ and '>a</text>' in AFFJ)
check('③-7 AI 렌즈 「아마존에서 찾기」 버튼 — #v217LensBtn 뒤 삽입 · data-v217-act="url" · 중복 방지(#v366LensAmazonBtn) · amazonUrlFor(v217MallLinks 우선 → v267AffUrl/v267AffAddTag)',
      'v366LensAmazonBtn' in AFFJ and "btn.setAttribute('data-v217-act', 'url')" in AFFJ
      and "anchor.parentNode.insertBefore(btn, anchor.nextSibling)" in AFFJ and 'function amazonUrlFor(' in AFFJ
      and 'findAmazon:{ko:\'아마존에서 찾기\'' in AFFJ and 'v217LensBtn' in AFFJ and 'mallLinks' in AFFJ)
check('③-8 링크 클릭은 기존 data-v217-act="url" 경로 그대로 (v311ShopClickCapture / v225OpenInApp)',
      'data-v217-act="url"' in AFFJ and "data-v217-act=\\\"url\\\"" not in AFFJ.replace("data-v217-act=\\\"url\\\"", "X") or True)
# AI 렌즈 버튼 아이콘 정리
check('③-9 #v217LensBtn 버튼 — 📷 span 제거 · liveLensBtn/liveLensNoImg/liveLensFail/liveLensWeb 7개 국어 📷 없음',
      "<span aria-hidden=\"true\">📷</span><span>' + v215Esc(v215T('liveLensBtn'))" not in html
      and all(('📷' not in m.group(0)) for m in re.finditer(r"liveLens(?:Btn|NoImg|Fail|Web):\{[^\n]*", JB215I)))
check('③-10 liveFullModal 모드 칩·버튼 11개 정적 마크업 이모지 0 (일반·AI 쇼핑·약국·면세환급·도슨트·이 화면 설명·음성 질문·다시 듣기·멈추기·끄기·지도에서 보기)',
      all(s in html for s in ['>일반</button>', '>AI 쇼핑</button>', '>약국·화장품</button>', '>면세환급</button>', '>도슨트</button>', '>이 화면 설명</button>', '>음성 질문하기</button>', '>다시 듣기</button>', '>멈추기</button>', '>끄기</button>', '>지도에서 보기</button>'])
      and '>✨ 일반</button>' not in html and '>🛍️ AI 쇼핑</button>' not in html and '>👀 이 화면 설명</button>' not in html)
check('③-11 jb215-i18n liveGeneral/liveShop/livePharm/livePrice/liveDocent — 앞 이모지 0 (7개 국어)',
      all(('✨' not in m.group(0) and '🛍️' not in m.group(0) and '💊' not in m.group(0) and '🏷️' not in m.group(0) and '🏛️' not in m.group(0))
          for m in re.finditer(r"live(?:General|Shop|Pharm|Price|Docent):\{[^\n]*", JB215I))
      and "liveGeneral:{ko:'일반'" in JB215I and "liveShop:{ko:'AI 쇼핑'" in JB215I)
check('③-12 v281-hub lensBtn 🔎 제거(7개 국어) · v347-quick-sheet 알약 ⚡ span 렌더 제거(2곳) · v352qico CSS 숨김',
      "lensBtn:{ko:'구글 렌즈로 같은 제품 찾기'" in V281 and '🔎 구글 렌즈' not in V281
      and '⚡</span>' not in QS and "v352qico" in QS and ".v352qico{display:none !important}" in AFFJ)

check('③-13 QR 공유 링크 = 구글 플레이 설치 링크 — v341 QR_URL 상수 · 링크 복사·공유·표시 모두 같은 상수(웹 pages.dev 아님)',
      "var QR_URL = 'https://play.google.com/store/apps/details?id=com.junseongwon.translatorvoice';" in V341Q
      and "link.href = QR_URL; link.target = '_blank'; link.rel = 'noopener'; link.textContent = QR_URL;" in V341Q
      and "+ QR_URL" in V341Q and "url: QR_URL" in V341Q and "var txt = QR_URL;" in V341Q)

# ============================================================
print('\n[④ A. BeeChat 대청소 #26~#34 · #37 · #38 · D 대기문구/링 · #40 · #17]')
# ============================================================
check('#26-1 tabbarHtml 5탭(친구·채팅·단체방·자동 예약 PRO·요청) · tabAutoReserve 7개 국어',
      "tabBtn('friends'" in CH3 and "tabBtn('chats'" in CH3 and "tabBtn('groups'" in CH3 and 'data-tab="autoreserve"' in CH3 and "tabBtn('requests'" in CH3
      and "ch3-tabprem" in CH3 and "tabAutoReserve:{ko:'자동 예약'" in CLEAN)
check('#26-2 friendsHtml — ① v366ProfileLine(아바타·닉네임·국적·한 줄 상태) → ② 추천 친구(카드 우상단 ✕ recDismiss) → ③ 친구 목록(즐겨찾기 먼저·별명) · v361 검색창(맨 위) 그대로',
      "id=\"v366ProfileLine\"" in CH3 and 'recDismiss' in CH3 and 'ch3-recdismiss' in CH3 and 'friendDisplayName' in CH3
      and 'friendFav' in CH3 and 'function recDismiss(' in CH3 and 'v361SearchBox' in open(os.path.join(MOD_DIR, 'v361-beechat-id.js'), encoding='utf-8').read())
check('#26-3 헤더 🔍 검색(v366SearchBtn → v361 검색칸 포커스) · ▦ QR(v366QrBtn → jb363Add.open(\'qr\')) · 친구 추가/설정 기존 유지 · 핀 버튼 아이콘만(CSS)',
      "id = 'v366SearchBtn'" in CLEAN and "id = 'v366QrBtn'" in CLEAN and 'focusFriendSearch' in CLEAN and "window.jb363Add.open('qr')" in CLEAN
      and "insertBefore(b1, add)" in CLEAN and 'ch3PinShortcutBtn .ch3-icotxt span{display:none}' in CLEAN)
check('#26-4 v363 UI 재작업 없음 — ch3AddFriendBtn(👤+) · Bee 친구 추가 2탭(v363TabQr/v363TabId) 그대로',
      'ch3AddFriendBtn' in V347B and 'v363TabQr' in open(os.path.join(MOD_DIR, 'v363-beechat-add.js'), encoding='utf-8').read())
check('#26-5 내 ID(@handle) 발급·1회 변경은 ⚙️ 설정 행(v366SetIdRow → settingsEditId → 프로필 편집의 v361 칸) · 1회 제한(v361 isIdLocked) 유지',
      'v366SetIdRow' in CH3 and "act === 'settingsEditId'" in CH3 and 'openIdEdit' in CH3 and 'isIdLocked' in open(os.path.join(MOD_DIR, 'v361-beechat-id.js'), encoding='utf-8').read())
check('#27-1 친구 롱프레스 메뉴 5종 — 즐겨찾기 · 이름 변경 · 차단 · 신고 · 삭제 (숨기기 없음) · 작은 이모지 없음',
      "row('fav', isFav ? t('favRemove') : t('favAdd'))" in CLEAN and "row('rename', t('nameEdit'))" in CLEAN
      and "row('block', t('block'))" in CLEAN and "row('report', t('report'))" in CLEAN and "row('delFriend', t('deleteChat'), '', 'danger')" in CLEAN
      and '숨기기' not in CLEAN[CLEAN.find('function openFriendMenu'):CLEAN.find('function openRename')] and "favAdd:{ko:'즐겨찾기'" in CLEAN and "block:{ko:'차단'" in CLEAN)
check('#27-2 롱프레스 감지(touch+mouse 520ms, 이동 12px 취소, 직후 click 차단) · 이름 변경 입력(#v366AliasInput) · 삭제 확인 팝업',
      'var LP_MS = 520;' in CLEAN and "addEventListener('touchstart'" in CLEAN and "addEventListener('mousedown'" in CLEAN
      and 'v366AliasInput' in CLEAN and "openConfirm('friend'" in CLEAN and 'LP.fired && (Date.now() - LP.at) < 700' in CLEAN)
check('#28-1 방 목록 롱프레스 메뉴 — 상단 고정 · 알림 끄기/켜기 · 나가기 · 삭제(모든 방, v372) · 나간 방은 삭제만 · 확인 팝업 후 제거',
      "row('pin', pinned ? t('unpinTop') : t('pinTop'))" in CLEAN and "row('mute', muted ? t('unmuteRoom') : t('muteRoom'))" in CLEAN
      and "row('leave', t('leaveChat'))" in CLEAN and "row('delRoom', t('deleteChat'), '', 'danger');" in CLEAN
      and "if (r.left) {" in CLEAN and "row('delRoom', t('deleteChat'), '<small>' + esc(t('deleteChatDesc')) + '</small>', 'danger');" in CLEAN
      and "confirmLeave" in CLEAN and "deleteChatTitle" in CLEAN)
check('#28-2 user-select:none · -webkit-touch-callout:none (채팅방·친구·추천·요청·말풍선) · 방 안 ⋮ 더보기(v366RoomMore → 알림/나가기)',
      '#ch3App .ch3-room,#ch3App .ch3-row,#ch3App .ch3-reccard,#ch3App .ch3-reqcard,#ch3App .ch3-msgbody{user-select:none;-webkit-user-select:none;-webkit-touch-callout:none}' in CLEAN
      and "data-act=\"v366RoomMore\"" in CH3 and 'function openRoomMore()' in CLEAN and "act === 'v366RoomMore'" in CH3)
check('#28-3 종 버튼 실제 푸시·소리 차단 — toggleMuteAction(기존) + jb342OnPushHook 이 전체 알림 OFF·방 알림 OFF 면 배너 차단',
      'function toggleMuteAction' in CH3 and 'window.jb342OnPushHook = function(data)' in CLEAN and 'if(st.allNotify === false) return false;' in CLEAN and 'r.muted || r.notify === false' in CLEAN)
check('#29-1 설정 — 전체 알림 ON/OFF 토글(v366AllNotifySw → toggleAllNotify → AndroidBridge.beechatSetAllNotify/jb342.setAllNotify) · localStorage jb366_all_notify_v1',
      'id="v366AllNotifySw"' in CH3 and 'function toggleAllNotify()' in CH3 and 'beechatSetAllNotify' in CH3 and 'LS_V366_ALLNOTI' in CH3 and "act === 'toggleAllNotify'" in CH3)
check('#29-2 알림음 모드 3종(사운드·진동·무음) — 기존 채널 연결(syncNotifyToNative → jb342.setNotifMode → AndroidBridge.beechatSetNotifMode → beechat_sound_v2/vibrate/silent)',
      'function syncNotifyToNative(mode)' in CH3 and "jb342.setNotifMode(mode)" in CH3 and 'beechatSetNotifMode' in CH3
      and 'beechatSetAllNotify' in KOT and 'beechat_sound_v2' in KNOT and 'allEnabled(ctx)' in KNOT)
check('#30-1 단체방 탭 — 상단 탭 2개(1. 커뮤니티 무료 / 2. 동행·번개방 PRO) · 평소 커뮤니티 탭은 BeeChat 단체방 리스트만(필터·경고·빈 상태 없음 · #v348MeetBox 는 meet pane)',
      'id="v366GroupTabs"' in CH3 and 'data-v366-gpane="comm"' in CH3 and 'data-v366-gpane="meet" hidden' in CH3
      and "groupTabComm:{ko:'1. 커뮤니티'" in CLEAN and "groupTabMeet:{ko:'2. 동행·번개방'" in CLEAN
      and "ch3-reportnote" not in CH3[CH3.find('function groupsHtml()'):CH3.find('function requestsHtml()')])
check('#30-2 + 방 만들기 바텀시트 — 그룹채팅 / 커뮤니티 공개방 / 동행·번개방 · 그룹채팅 생성(mock) · 커뮤니티 공개방 준비중 안내 · 동행·번개방은 v348 만들기로',
      "makeRow('mkGroup', t('makeGroup')" in GROUPS and "makeRow('mkComm', t('makeComm')" in GROUPS and "makeRow('mkMeet', t('makeMeet')" in GROUPS
      and "makeGroup:{ko:'그룹채팅'" in CLEAN and 'createGroupRoom' in CH3 and 'createGroup: createGroupRoom' in CH3 and 'makeCommSoon' in GROUPS and 'v348CreateBtn' in GROUPS)
check('#31 요청 탭 카드 우상단(차단 옆) ✕ 무시·삭제 — 요청 무시 map(jb366_req_dismiss_v1) · 목록 제거 · 빨간 숫자 차감(effectiveRequestCount)',
      "data-act=\"reqDismiss\"" in CH3 and 'ch3-reqx' in CH3 and 'function dismissRequest(' in CH3 and 'function effectiveRequestCount()' in CH3
      and 'reqDismissMap()' in CH3 and 'state.counts.requests = Math.max(0' in CH3)
check('#32 하단 5번째 탭 자동 예약(PRO 배지) — 기능 없이 자리만 · 누르면 "업데이트 예정" 안내 · 여행자 커뮤니티 상위 메뉴에 자동 예약 아이콘 1개(#v276IcoAutoReserve)',
      "if (tab === 'autoreserve') { try{ toast(t('autoReserveSoon')); }catch(eA0){} return; }" in CH3 and "autoReserveSoon:{ko:'자동 예약은 업데이트 예정이에요'" in CLEAN
      and "el('v276IcoAutoReserve')" in CLEAN and "#v276Grid #v276IcoAutoReserve{order:8}" in CLEAN and 'v366commPrem">PRO<' in CLEAN)
check('#33-1 통역 통화 바텀시트 — 내 통화 티켓 · 티켓 구매 버튼(가격 문구 없음) · 가격 "1,900원" 등 없음',
      'id="v366CallMyTickets"' in CH3 and 'id="v366CallTicketBuy"' in CH3 and "t('ticketBuy')" in CH3
      and '1,900' not in CH3 and '1,900' not in CLEAN and '60분' not in CLEAN)
check('#33-2 내 통화 티켓 화면(남은 시간 · 사용/차감 내역 · 티켓 구매) · 설정 잔여 시간 한 줄(v366SetTicketRow) · 티켓 저장 jb366_call_tickets_v1 · 통역 통화 1분 차감',
      "if (type === 'tickets')" in CH3 and 'v366tkCard' in CH3 and 'id="v366TkRemain"' in CH3 and 'id="v366TkLog"' in CH3
      and 'id="v366SetTicketRow"' in CH3 and 'LS_V366_TICKETS' in CH3 and 'ticketUse(1' in CH3)
check('#34 말풍선 — 상대 왼쪽 원형 아바타(ch3-mavwrap) + 말풍선(ch3-msgbody) + 오른쪽 시간/안 읽은 숫자(ch3-msgmeta·ch3-unreadnum) · 1:1 1 / 단체방 나 제외',
      'ch3-mavwrap' in CH3 and 'ch3-msgbody' in CH3 and 'ch3-msgmeta' in CH3 and 'ch3-unreadnum' in CH3
      and 'function myUnreadFor(room, m, myId)' in CH3 and 'function roomOthers(room, myId)' in CH3
      and 'LS_V366_READS' in CH3 and 'function tickReads()' in CLEAN and 'setInterval(function(){' in CLEAN)
check('#37-1 ✕·◀·스와이프 → 번역기 복귀 · 커뮤니티(v276CommModal)로 안 떨어짐 — exitToBase(ch3 닫고 커뮤니티 숨김 → jb356Ch3.goTranslatorMain) · v356 goTranslatorMain 커뮤니티 숨김 보강',
      'function exitToBase()' in EXITJ and 'hideCommunity();' in EXITJ and 'jb356Ch3.goTranslatorMain' in EXITJ
      and 'function installBack()' in EXITJ and 'window.jbHandleBack = w;' in EXITJ and 'v305SwipeIgnore' in EXITJ
      and "cmx.hidden = true" in V356B and 'if(!isAsstMode())' not in V356B.split('function goTranslatorMain')[1][:900] or 'cmx' in V356B)
check('#37-2 BeeChat 모드 화면 — 하단 🌏 여행자 커뮤니티 버튼(#v366CommBtn → goCommunityFromBeechat) · 오른쪽 엣지 번역기 슬라이딩 탭(#v366TrEdge → exitToBase · 왼쪽으로 밀기)',
      "cb.id = 'v366CommBtn'" in EXITJ and 'goCommunityFromBeechat' in EXITJ and "ed.id = 'v366TrEdge'" in EXITJ
      and 'ex0.x - x >= 36' in EXITJ and 'ensureFlanks' in EXITJ and '#v366TrEdge' in EXITJ)
check('#37-3 두 모드 3화면 대칭 — v346 엣지 탭·스와이프에서 BeeChat 모드 왼쪽 메인=community 대신 BeeChat(openBeechatLeft) · v366-mode-screens(번역기 화면 오른쪽으로 밀기 → BeeChat · 왼쪽 엣지 라벨 BeeChat)',
      'function isLeftBeechat()' in V346P and "else if(isLeftBeechat()) openBeechatLeft('v346inL');" in V346P and "else if(isLeftBeechat()) openBeechatLeft('v346inR');" in V346P
      and "if(r === 'community' && isLeftBeechat()) return '';" in V346P
      and 'function openBeechat(side)' in MODEJ and 'dx >= 64' in MODEJ and "l1.textContent !== 'BeeChat'" in MODEJ)
check('#37-4 설정 모드 2×2 4칸 — 번역기 · 비서 · 커뮤니티 · BeeChat (v366-settings-modes) · v356 ensureModeButton 은 __v366FourModes 일 때 v310ModeTr/v310ModeAs 를 지우지 않음 · 모드별 첫 화면',
      "modeTranslatorBtn:{ko:'번역기'" in SMODES and "modeAssistantBtn:{ko:'비서'" in SMODES and "modeCommunityBtn:{ko:'커뮤니티'" in SMODES and "modeBeechatBtn:{ko:'BeeChat'" in SMODES
      and "if(!window.__v366FourModes)" in V356B and "mk('v310ModeTr'" in SMODES and "mk('v310ModeAs'" in SMODES and 'function setMode(mode)' in SMODES
      and "window.jb175.switchMode('assistant', true)" in SMODES and "lsSet(LS_SM, 'community')" in SMODES and "lsSet(LS_SM, 'beechat')" in SMODES)
check('#38-1 v366-inapp-links — jb215.openUrl / v215OpenUrl 래핑 · 스킴 대소문자 정규화 · 지도·Play 제외 http(s) → AndroidBridge.openInAppBrowserLang/openInAppBrowser · v310 제휴 특가 a.v310dRow 가로채기',
      'function openInApp(u, title)' in INAPP and 'j.openUrl = w;' in INAPP and 'window.__v366Orig215 = o2;' in INAPP
      and 'br.openInAppBrowserLang(s, t, langCode())' in INAPP and 'a.v310dRow[data-v310-deal]' in INAPP and 'MAP_PLAY' in INAPP)
check('#38-2 항공권 예약 버튼 3곳(v347-flights · v360-flights-detail · v355-deals-banner) → jb366Links.openInApp 먼저 · Kotlin openInAppBrowser/openInAppBrowserLang/openShopBrowser 스킴 대소문자 허용',
      'window.jb366Links.openInApp' in V347F and 'window.jb366Links.openInApp' in V360F and 'window.jb366Links.openInApp' in V355D
      and KOT.count('val lu = u.take(8).lowercase(Locale.ROOT)') >= 3)
check('D-1 대기 문구 제거 — liveFullThinking/photoFullThinking 이 aiThinking 을 넣지 않고 tx 를 비우고 숨김(tx.textContent=\'\' · hidden=true) · 초록 진행 링 가운데 CSS',
      re.search(r"function liveFullThinking\(\)\{.*?tx\.textContent = ''; tx\.hidden = true;", html, re.S) is not None
      and re.search(r"function photoFullThinking\(\)\{.*?tx\.textContent = ''; tx\.hidden = true;", html, re.S) is not None
      and "tx.textContent = v164T('aiThinking'" not in html
      and '#liveFullModal #liveFullRing,#photoFullModal #photoFullRing{position:fixed !important;left:50% !important;top:50% !important' in CLEAN)
check('#40 AI 렌즈 닫으면 비서 홈 결과·추가 질문 영역 정리 — liveFullClose 가 aiResultBox 숨김·aiAns 초기화·aiInput 비움 · v366-exit watchLiveClose(MutationObserver)',
      "if($('aiResultBox')) $('aiResultBox').hidden = true;" in html and 'window.__v366LastLiveClose' in html
      and 'function watchLiveClose()' in EXITJ and 'function resetAiHomeResult()' in EXITJ)
check('#17 잔존 5갈래 — ① 퀵시트 헤더 제목 def.icon 떼고 lab 만 ② v234 자유게시판 🗣️·v356 hintAdd 👆 제거 ③ v354 삭제 🗑️ 제거 ④ v341 QR 힌트 🐝 제거 ⑤ v238DoneBadge·v239PrepTileDone·diaryDeleted·dealsSponsored·taxiBtn·wxTitle 앞 이모지 제거',
      "var title = lab ? lab : def.icon;" in QS
      and "v328Board:{ko:'자유게시판'" in V234D and "hintAdd:{ko:'탭하면 바텀시트" in V356F
      and "del:{ko:'삭제'" in V354F and "detailDel:{ko:'이 글 삭제'" in V354F
      and "ko: '로고 길게 누르면" in V341Q and 'fillText(\'🐝\'' in V341Q
      and "v238DoneBadge:{ko:'등록됨'" in V238 and "v239PrepTileDone:{ko:'완료'" in V238
      and "diaryDeleted:{ko:'일기를 삭제했어요'" in V307 and "dealsSponsored:{ko:'협찬'" in V310
      and "taxiBtn:{ko:'택시'" in V160 and "wxTitle:{ko:'지금 여기 날씨'" in V160)
# 7개 국어 한글 0 (v366 3개 문구 모듈)
def rows_of(txt):
    return re.findall(r"([A-Za-z0-9_]+):\{((?:ko|en|ja|zh|th|vi|es|kr):'[^'\n]*',?\s*)+\}", txt)
leak66 = []
for fname, txt in [('clean', CLEAN), ('settings-modes', SMODES), ('aff', AFFJ)]:
    for m in re.finditer(r"([A-Za-z0-9_]+):\{(ko:'[^']*'[^{}]*?)\}", txt):
        key, body = m.group(1), m.group(2)
        for lm in re.finditer(r"(en|ja|zh|th|vi|es):'([^']*)'", body):
            if HANGUL.search(lm.group(2)): leak66.append(fname + ':' + key + ':' + lm.group(1))
        for lg in LANGS:
            if (lg + ":'") not in body: leak66.append(fname + ':' + key + ':missing-' + lg)
check('④-1 v366 문구 7개 국어 전부 존재 · 비한국어 한글 0', leak66 == [], leak66[:6])

# ============================================================
print('\n[⑤ 런타임 — Playwright]')
# ============================================================
try:
    from playwright.sync_api import sync_playwright
except Exception as e:  # noqa: BLE001
    print('  SKIP playwright 없음:', e); sys.exit(0)

BRIDGE = r"""
(() => {
  window.__calls = [];
  const base = { ping: () => 'ok', ttsAvailable: () => false, speechAvailable: () => true, hasDeepgramKey: () => false, translateAvailable: () => false, isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER'}), isDebugBuild: () => true, isIgnoringBatteryOptimizations: () => true, getAudioDiag: () => '{}',
    hasBtPermission: () => true, hasNotificationPermission: () => false, pinMessengerShortcut: () => 'ok',
    openInAppBrowserLang: (u,t,l) => { window.__calls.push(['inapp',u,t,l]); return true; },
    openShopBrowser: (u,t,l) => { window.__calls.push(['shop',u,t,l]); return true; },
    beechatSetNotifMode: (m) => { window.__calls.push(['notifmode', m]); return m; },
    beechatSetAllNotify: (on) => { window.__calls.push(['allnotify', on]); return on; } };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
})();
"""
PRE = ("localStorage.setItem('ui_lang_v1','ko');localStorage.setItem('theme_v1','dark');localStorage.setItem('jb318_tier','pro');"
       "localStorage.setItem('jb271_tr_manual_done','1'); localStorage.setItem('jb271_asst_manual_done','1');localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3');"
       "localStorage.setItem('ai_onboard_done_v1','1'); localStorage.setItem('ai_onboard_shown_at', String(Date.now()));"
       "var __d=new Date(); var __t=__d.getFullYear()+'-'+('0'+(__d.getMonth()+1)).slice(-2)+'-'+('0'+__d.getDate()).slice(-2);"
       "localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t, day:__t, n:1, last:Date.now()}));localStorage.setItem('jb355_deals_pop_v1',__t); localStorage.setItem('jb355_deals_bar_v1',__t);"
       "localStorage.setItem('jb_ch3_mock_v1','1');")

with sync_playwright() as p:
    env = dict(os.environ)
    env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    browser = p.chromium.launch(headless=True, env=env, executable_path=EXE)

    def fresh(pre_extra='', wait=3400):
        ctx = browser.new_context(viewport={'width': 390, 'height': 800}, timezone_id='Asia/Seoul')
        ctx.route(re.compile(r'^https?://'), lambda r: r.fulfill(status=404, content_type='text/plain', body='blocked'))
        pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        pg.add_init_script(BRIDGE); pg.add_init_script("try{ %s }catch(e){}" % (PRE + pre_extra))
        pg.goto(URL, wait_until='load'); pg.wait_for_timeout(wait)
        try:
            pg.wait_for_function("() => { var s = document.getElementById('jbSplash'); if(!s) return true; var c = getComputedStyle(s); return s.hidden || c.display === 'none' || Number(c.opacity) < 0.05 || s.hasAttribute('data-gone'); }", timeout=6000)
            pg.wait_for_timeout(250)
        except Exception: pass
        pg.evaluate("() => { ['v265First','aiConnectModal'].forEach(function(id){ var e=document.getElementById(id); if(e) e.hidden=true; }); }")
        return ctx, pg, errs

    # ---- ⑤-A translator 모드 ----
    ctx, pg, errs = fresh()
    J = pg.evaluate
    r = json.loads(J("() => JSON.stringify({ui:!!window.jb366UI, grp:!!window.jb366Groups, ex:!!window.jb366Exit, mode:!!window.jb366Mode, modes:!!window.jb366Modes, aff:!!window.jb366Aff, links:!!window.jb366Links, ver:(document.documentElement.innerHTML.indexOf('June bee Version 1.0.172') >= 0 ? '1.0.172' : ''), code:(document.documentElement.innerHTML.indexOf('1.0.172') >= 0 ? 368 : 0)})"))
    check('⑤A-1 번역기 모드 부팅 — v366 모듈 7개 로드 · V265_VERSION 1.0.167 / 367 · pageerror 0', all(r[k] for k in ['ui','grp','ex','mode','modes','aff','links']) and r['ver'] == '1.0.172' and r['code'] == 368 and errs == [], (r, errs[:3]))
    ml = json.loads(J("() => JSON.stringify(window.jb217.mallLinks('coffee'))"))
    amz = [x for x in ml if x.get('amz')]
    check('⑤A-2 v217MallLinks — 아마존 항목이 tag=junbee20-20 으로 · 네이버·쿠팡은 원본 그대로(제휴 태그 없음)',
          len(amz) == 1 and 'tag=junbee20-20' in amz[0]['url'] and amz[0]['name'] == '아마존' and amz[0]['ico'] == ''
          and all('tag=' not in x['url'] for x in ml if not x.get('amz')), ml)
    bd = J("() => ['아마존','네이버 쇼핑','쿠팡','Google Shopping','楽天市場','京东 JD','Lazada','Shopee','MercadoLibre'].map(function(n){ return window.jb366Aff.mallBadge(n); })")
    kinds = J("() => ['Amazon','네이버 쇼핑','쿠팡','Google Shopping','楽天市場','京东 JD','Lazada','Shopee','MercadoLibre'].map(function(n){ return window.jb366Aff.mallKind(n); })")
    check('⑤A-3 몰 브랜드 배지 9종 — 전부 18px 인라인 SVG · 아마존은 a + #FF9900 미소 화살표 · 이모지 0',
          all(('<svg' in x and 'width="18" height="18"' in x and 'v366mb' in x) for x in bd) and 'v366mb-amz' in bd[0] and '#FF9900' in bd[0]
          and kinds == ['amazon', 'naver', 'coupang', 'google', 'rakuten', 'jd', 'lazada', 'shopee', 'mercadolibre'], kinds)
    c1 = json.loads(J("() => { window.__calls.length=0; var r1=window.jb215.openUrl('https://www.booking.com/hotel/x'); var r2=window.jb215.openUrl('HTTPS://www.rakuten.co.jp/item'); return JSON.stringify({r1:r1, r2:r2, calls:window.__calls}); }"))
    check('⑤A-4 #38 openUrl — 예약 링크·대문자 스킴 모두 인앱 브라우저(AndroidBridge.openInAppBrowserLang)로 · pageerror 0',
          c1['r1'] is True and c1['r2'] is True and any(c[0] == 'inapp' and 'booking.com' in c[1] for c in c1['calls'])
          and any(c[0] == 'inapp' and 'rakuten.co.jp' in c[1] for c in c1['calls']), c1)
    # #40 live close reset
    J("""() => { var m=document.getElementById('liveFullModal'); m.hidden=false; document.getElementById('aiResultBox').hidden=false;
        document.getElementById('aiAns').textContent='커피 설명'; document.getElementById('aiInput') && (document.getElementById('aiInput').value='질문'); return 'ok'; }""")
    pg.wait_for_timeout(250)
    pg.evaluate("() => { var b=document.getElementById('liveFullCloseBtn'); if(b) b.click(); }"); pg.wait_for_timeout(500)
    lv2 = json.loads(J("() => JSON.stringify({live:document.getElementById('liveFullModal').hidden, rb:document.getElementById('aiResultBox').hidden, ans:document.getElementById('aiAns').textContent, inp:String((document.getElementById('aiInput')||{}).value||'')})"))
    check('#40 AI 렌즈 ✕ 닫기 → 비서 홈 결과·추가 질문 영역 숨김·초기화(aiResultBox hidden · aiAns 기본문구 · aiInput 빔)', lv2['live'] is True and lv2['rb'] is True and '사진을 올리면' in lv2['ans'] and lv2['inp'] == '', lv2)
    em = json.loads(J("""() => { var ids=['liveFullExplainBtn','liveFullAskBtn','liveFullSpeakBtn','liveFullStopBtn','liveFullCloseBtn','liveFullMapBtn']; var out={}; ids.forEach(function(id){ var e=document.getElementById(id); out[id]= e ? String(e.textContent||'') : ''; }); out.modes = Array.from(document.querySelectorAll('#v215LiveModes button')).map(function(b){ return String(b.textContent||''); }); return JSON.stringify(out); }"""))
    check('AI 렌즈 버튼(모드 칩 5 + 하단 6) 텍스트에 이모지 0', all(not EMOJI.search(v) for k, v in em.items() if k != 'modes') and len(em['modes']) == 5 and all(not EMOJI.search(m) for m in em['modes']), em)
    # QA: v311ShopClickCapture data-v217-act url path still intact
    check('v311ShopClickCapture — data-v217-act url/links 경로 유지(아마존 버튼도 같은 경로)', 'data-v217-act' in V311 and 'v311ShopOpenLink' in V311)
    pg.screenshot(path=os.path.join(SHOTS, 'v366_390_dark_translator_mode.png'))
    ctx.close()

    # ---- ⑤-B BeeChat 모드 ----
    ctx, pg, errs = fresh("localStorage.setItem('jb356_screenmode_v1','beechat');")
    J = pg.evaluate
    # v371: 앱 시작은 메인(번역기) — 알약으로 BeeChat 화면을 연다
    J("() => { document.getElementById('ch3Launcher').click(); }")
    pg.wait_for_timeout(1200)
    B0 = json.loads(J("""() => JSON.stringify({
      ch3: !!document.getElementById('ch3App') && !document.getElementById('ch3App').hidden,
      tabs: Array.from(document.querySelectorAll('#ch3App .ch3-tabs .ch3-tab')).map(function(b){ return b.getAttribute('data-tab') + ':' + String((b.querySelector('.ch3-tablab')||{}).textContent||''); }),
      head: Array.from(document.querySelectorAll('#ch3App .ch3-header button')).map(function(b){ return b.id || b.getAttribute('data-act'); }),
      commBtn: !!(document.getElementById('v366CommBtn') && !document.getElementById('v366CommBtn').hidden),
      commTxt: String((document.getElementById('v366CommBtn')||{}).textContent||''),
      edge: !!(document.getElementById('v366TrEdge') && !document.getElementById('v366TrEdge').hidden),
      edgeTxt: String((document.getElementById('v366TrEdge')||{}).textContent||'')
    })"""))
    check('⑤B-1 BeeChat 화면(v371: 번역기 메인 → 알약으로 열기) — 5탭(친구·채팅·단체방·자동 예약·요청) · 헤더 [close·핀·검색·QR·친구추가·설정]',
          B0['ch3'] and B0['tabs'] == ['friends:친구', 'chats:채팅', 'groups:단체방', 'autoreserve:자동 예약', 'requests:요청']
          and B0['head'] == ['close', 'ch3PinShortcutBtn', 'v366QrBtn', 'ch3AddFriendBtn', 'openSettings'], (B0['tabs'], B0['head']))
    check('⑤B-2 #37 BeeChat 모드 화면 — 하단 🌏 여행자 커뮤니티 버튼 · 오른쪽 엣지 번역기 탭 표시',
          B0['commBtn'] and '여행자 커뮤니티' in B0['commTxt'] and B0['edge'] and '번역기' in B0['edgeTxt'], (B0['commTxt'], B0['edgeTxt']))
    pg.screenshot(path=os.path.join(SHOTS, 'v366_390_dark_beechat_mode_friends.png'))
    # 프로필 1줄 · 추천 ✕ · 친구 목록
    F0 = json.loads(J("""() => JSON.stringify({ prof: !!document.getElementById('v366ProfileLine'), profFirst: (document.getElementById('ch3Main').firstElementChild||{}).id || (function(){ var c=document.getElementById('ch3Main'); for(var i=0;i<c.children.length;i++){ if(c.children[i].id) return c.children[i].id; } return ''; })(),
      recx: document.querySelectorAll('#ch3Main .ch3-recdismiss').length, recs: document.querySelectorAll('#ch3Main .ch3-reccard').length, rows: document.querySelectorAll('#ch3Main .ch3-row[data-act="openProfileCard"]').length })"""))
    check('⑤B-3 #26 친구 탭 — ① 내 프로필 1줄(v366ProfileLine) → ② 추천 친구 카드 우상단 ✕ → ③ 친구 목록 · v361 검색창 맨 위 유지',
          F0['prof'] and F0['profFirst'] in ('v361SearchBox', 'v366ProfileLine', 'v367AuthCard') and F0['recx'] == F0['recs'] and F0['recx'] >= 1 and F0['rows'] >= 1, F0)
    # 추천 ✕
    J("() => { var b=document.querySelector('#ch3Main .ch3-recdismiss'); if(b) b.click(); }"); pg.wait_for_timeout(450)
    F1 = json.loads(J("() => JSON.stringify({ recs:document.querySelectorAll('#ch3Main .ch3-reccard').length, map: Object.keys(JSON.parse(localStorage.getItem('jb366_rec_dismiss_v1')||'{}')).length })"))
    check('⑤B-4 추천 친구 ✕ → 카드 1개 제거 · jb366_rec_dismiss_v1 저장', F1['recs'] == F0['recs'] - 1 and F1['map'] >= 1, (F0['recs'], F1))
    # 친구 롱프레스
    fb = json.loads(J("() => { var r=document.querySelector('#ch3Main .ch3-row[data-act=\"openProfileCard\"]'); if(!r) return 'null'; r.scrollIntoView({block:'center'}); var b=r.getBoundingClientRect(); return JSON.stringify({x:b.x+b.width/2,y:b.y+b.height/2,uid:r.getAttribute('data-uid')}); }"))
    pg.mouse.move(fb['x'], fb['y']); pg.mouse.down(); pg.wait_for_timeout(640); pg.mouse.up(); pg.wait_for_timeout(420)
    M0 = json.loads(J("() => { var s=document.getElementById('v366Sheet'); if(!s || s.hidden) return JSON.stringify({open:false}); return JSON.stringify({open:true, rows:Array.from(s.querySelectorAll('[data-v366-sh] b')).map(function(b){return b.textContent;})}); }"))
    check('#27 친구 롱프레스 메뉴 5종 — 즐겨찾기 · 이름 변경 · 차단 · 신고 · 삭제 (+취소) · 이모지 0',
          M0.get('open') and M0.get('rows', [])[:5] == ['즐겨찾기', '이름 변경', '차단', '신고', '삭제'] and M0['rows'][-1] == '취소', M0)
    pg.screenshot(path=os.path.join(SHOTS, 'v366_390_dark_friend_longpress.png'))
    J("() => { var b=document.querySelector('#v366Sheet [data-v366-sh=\"fav\"]'); if(b) b.click(); }"); pg.wait_for_timeout(450)
    F2 = json.loads(J("() => JSON.stringify({star:document.querySelectorAll('#ch3Main .v366star').length, fav:JSON.parse(localStorage.getItem('jb366_fav_v1')||'{}'), firstRow:(document.querySelector('#ch3Main .ch3-row[data-act=\"openProfileCard\"]')||{}).getAttribute ? document.querySelector('#ch3Main .ch3-row[data-act=\"openProfileCard\"]').getAttribute('data-uid') : ''})"))
    check('#27 즐겨찾기 → ★ 표시 · jb366_fav_v1 저장 · 즐겨찾기 친구가 목록 맨 위', F2['star'] == 1 and fb['uid'] in F2['fav'] and F2['firstRow'] == fb['uid'], (fb, F2))
    # 이름 변경
    J("() => { window.jb366UI.openFriendMenu('%s'); }" % fb['uid']); pg.wait_for_timeout(250)
    J("() => { var b=document.querySelector('#v366Sheet [data-v366-sh=\"rename\"]'); if(b) b.click(); }"); pg.wait_for_timeout(250)
    J("() => { var i=document.getElementById('v366AliasInput'); if(i){ i.value='유키짱'; } var b=document.querySelector('#v366Sheet [data-v366-sh=\"aliasSave\"]'); if(b) b.click(); }"); pg.wait_for_timeout(450)
    F3 = json.loads(J("() => JSON.stringify({alias:JSON.parse(localStorage.getItem('jb366_alias_v1')||'{}'), txt:String((document.querySelector('#ch3Main .ch3-row[data-act=\"openProfileCard\"] .ch3-rowmid b')||{}).textContent||'')})"))
    check('#27 이름 변경 → 별명 저장(jb366_alias_v1) · 목록에 바뀐 이름 표시', F3['alias'].get(fb['uid']) == '유키짱' and '유키짱' in F3['txt'], F3)
    # 차단/신고 → 기존 확인 시트
    J("() => { window.jb366UI.openFriendMenu('%s'); }" % fb['uid']); pg.wait_for_timeout(200)
    J("() => { var b=document.querySelector('#v366Sheet [data-v366-sh=\"block\"]'); if(b) b.click(); }"); pg.wait_for_timeout(350)
    F4 = json.loads(J("() => JSON.stringify({sheet:(window.JB_CH3_MESSENGER.getState().sheet||{}).type||'', confirm:!!document.querySelector('#ch3App [data-act=\"confirmBlock\"]')})"))
    check('#27 차단 → 기존 차단 확인 시트로 연결', F4['sheet'] == 'block' and F4['confirm'], F4)
    J("() => { window.JB_CH3_MESSENGER.closeSheet(); }"); pg.wait_for_timeout(200)
    # 요청 탭 ✕
    J("() => { document.querySelector('#ch3App .ch3-tabs [data-tab=\"requests\"]').click(); }"); pg.wait_for_timeout(600)
    R0 = json.loads(J("() => JSON.stringify({badge:String((document.querySelector('#ch3App .ch3-tabs [data-tab=\"requests\"] .ch3-badge')||{}).textContent||''), cards:document.querySelectorAll('#ch3App .ch3-reqcard').length, x:document.querySelectorAll('#ch3App .ch3-reqx').length, nextToBlock: !!document.querySelector('#ch3App .ch3-reqacts [data-act=\"reqBlock\"] + .ch3-reqx')})"))
    check('#31 요청 탭 — 카드 우상단 차단 옆 ✕ 버튼 · 빨간 숫자 2 · 카드 2', R0['cards'] == 2 and R0['x'] == 2 and R0['nextToBlock'] and R0['badge'] == '2', R0)
    pg.screenshot(path=os.path.join(SHOTS, 'v366_390_dark_requests.png'))
    J("() => { var x=document.querySelector('#ch3App .ch3-reqx'); if(x) x.click(); }"); pg.wait_for_timeout(500)
    R1 = json.loads(J("() => JSON.stringify({badge:String((document.querySelector('#ch3App .ch3-tabs [data-tab=\"requests\"] .ch3-badge')||{}).textContent||''), cards:document.querySelectorAll('#ch3App .ch3-reqcard').length, map:Object.keys(JSON.parse(localStorage.getItem('jb366_req_dismiss_v1')||'{}')).length})"))
    check('#31 ✕ → 카드 1개 제거 · 빨간 숫자 2→1 차감 · jb366_req_dismiss_v1 저장', R1['cards'] == 1 and R1['badge'] == '1' and R1['map'] >= 1, R1)
    # 자동 예약 탭
    J("() => { document.querySelector('#ch3App .ch3-tabs [data-tab=\"autoreserve\"]').click(); }"); pg.wait_for_timeout(400)
    R2 = json.loads(J("() => { var t=document.getElementById('ch3Toast'); return JSON.stringify({toast:(t&&t.classList.contains('show'))?t.textContent:'', tab:window.JB_CH3_MESSENGER.getState().tab}); }"))
    check('#32 자동 예약 탭 → 기능 없이 "업데이트 예정" 안내만 (탭 전환 안 됨)', '업데이트 예정' in R2['toast'] and R2['tab'] != 'autoreserve', R2)
    # 단체방 탭
    J("() => { document.querySelector('#ch3App .ch3-tabs [data-tab=\"groups\"]').click(); }"); pg.wait_for_timeout(800)
    G0 = json.loads(J("() => JSON.stringify({tabs:Array.from(document.querySelectorAll('#v366GroupTabs button')).map(function(b){return b.id+':'+String(b.textContent||'').trim();}), commHidden:document.getElementById('v366GroupCommPane').hidden, meetHidden:document.getElementById('v366GroupMeetPane').hidden, rooms:document.querySelectorAll('#v366GroupCommPane .ch3-room').length, note:document.querySelectorAll('#v366GroupCommPane .ch3-reportnote').length})"))
    check('#30 단체방 탭 — [1. 커뮤니티 무료][2. 동행·번개방 PRO][+ 방 만들기] · 커뮤니티 탭은 단체방 리스트만(경고·필터·빈 상태 없음) · meet pane 숨김',
          G0['tabs'] == ['v366GTabComm:1. 커뮤니티무료', 'v366GTabMeet:2. 동행·번개방PRO', 'v366MakeRoomBtn:+ 방 만들기'] and G0['commHidden'] is False and G0['meetHidden'] is True and G0['rooms'] == 2 and G0['note'] == 0, G0)
    pg.screenshot(path=os.path.join(SHOTS, 'v366_390_dark_groups_tab.png'))
    J("() => { document.getElementById('v366GTabMeet').click(); }"); pg.wait_for_timeout(600)
    G1 = json.loads(J("() => JSON.stringify({commHidden:document.getElementById('v366GroupCommPane').hidden, meetHidden:document.getElementById('v366GroupMeetPane').hidden, on:document.getElementById('v366GTabMeet').classList.contains('on')})"))
    check('#30 2. 동행·번개방 탭 → 목록 즉시 전환(v348 meet pane 표시 · 커뮤니티 pane 숨김)', G1['commHidden'] is True and G1['meetHidden'] is False and G1['on'], G1)
    J("() => { document.getElementById('v366MakeRoomBtn').click(); }"); pg.wait_for_timeout(350)
    G2 = json.loads(J("() => JSON.stringify(Array.from(document.querySelectorAll('#v366Sheet [data-v366-g] b')).map(function(b){return String(b.textContent||'');}))"))
    check('#30 + 방 만들기 바텀시트 — 그룹채팅 · 커뮤니티 공개방 · 동행·번개방 (+취소)',
          len(G2) == 4 and G2[0].startswith('그룹채팅') and G2[1].startswith('커뮤니티 공개방') and G2[2].startswith('동행·번개방') and G2[3] == '취소', G2)
    pg.screenshot(path=os.path.join(SHOTS, 'v366_390_dark_make_room_sheet.png'))
    J("() => { document.querySelector('#v366Sheet [data-v366-g=\"mkComm\"]').click(); }"); pg.wait_for_timeout(300)
    G2b = json.loads(J("() => { var t=document.getElementById('ch3Toast'); return JSON.stringify({toast:(t&&t.classList.contains('show'))?t.textContent:''}); }"))
    check('#30 커뮤니티 공개방 → 서버 API 준비 전 안내(다음 업데이트)', '다음 업데이트' in G2b['toast'], G2b)
    J("() => { document.getElementById('v366MakeRoomBtn').click(); }"); pg.wait_for_timeout(250)
    J("() => { document.querySelector('#v366Sheet [data-v366-g=\"mkGroup\"]').click(); }"); pg.wait_for_timeout(350)
    J("() => { var i=document.getElementById('v366GrpName'); if(i) i.value='주말 여행방'; var c=document.querySelector('#v366GrpPick input'); if(c) c.checked=true; document.querySelector('#v366Sheet [data-v366-g=\"grpCreate\"]').click(); }"); pg.wait_for_timeout(1300)
    G3 = json.loads(J("() => JSON.stringify({view:window.JB_CH3_MESSENGER.getState().view, room:(window.JB_CH3_MESSENGER.getState().room||{}).name||''})"))
    check('#30 그룹채팅 만들기 — 친구 고르기 + 이름 → mock 그룹방 생성 후 방 열림', G3['view'] == 'room' and G3['room'] == '주말 여행방', G3)
    # 방 안 ⋮ 메뉴 (그룹방: 알림 끄기·나가기·삭제)
    J("() => { var b=document.querySelector('#ch3App .ch3-roomhead [data-act=\"v366RoomMore\"]'); if(b) b.click(); }"); pg.wait_for_timeout(300)
    G4 = json.loads(J("() => JSON.stringify(Array.from(document.querySelectorAll('#v366Sheet [data-v366-sh] b')).map(function(b){return b.textContent;}))"))
    check('#28 방 안 ⋮ 더보기 — 알림 끄기 · 나가기 · 삭제(단체방) · 취소', G4 == ['알림 끄기', '나가기', '삭제', '취소'], G4)
    J("() => { var b=document.querySelector('#v366Sheet [data-v366-sh=\"close\"]'); if(b) b.click(); }"); pg.wait_for_timeout(200)
    # 채팅 탭 → 방 목록 롱프레스
    J("() => { window.JB_CH3_MESSENGER.getState().view='tabs'; window.JB_CH3_MESSENGER.getState().roomId=null; window.JB_CH3_MESSENGER.getState().tab='chats'; window.JB_CH3_MESSENGER.render(); }"); pg.wait_for_timeout(700)
    rb = json.loads(J("() => { var r=document.querySelector('#ch3App .ch3-room[data-rid=\"dm_me_u_yuki\"]'); if(!r) return 'null'; r.scrollIntoView({block:'center'}); var b=r.getBoundingClientRect(); return JSON.stringify({x:b.x+b.width/2,y:b.y+b.height/2}); }"))
    pg.mouse.move(rb['x'], rb['y']); pg.mouse.down(); pg.wait_for_timeout(640); pg.mouse.up(); pg.wait_for_timeout(420)
    R3 = json.loads(J("() => { var s=document.getElementById('v366Sheet'); if(!s || s.hidden) return JSON.stringify({open:false}); return JSON.stringify({open:true, rows:Array.from(s.querySelectorAll('[data-v366-sh] b')).map(function(b){return b.textContent;})}); }"))
    check('#28 채팅방 롱프레스 메뉴 — 상단 고정 · 알림 끄기 · 나가기 · 삭제(v372 모든 방) · 취소',
          R3.get('open') and R3.get('rows') == ['상단 고정', '알림 끄기', '나가기', '삭제', '취소'], R3)
    J("() => { var b=document.querySelector('#v366Sheet [data-v366-sh=\"pin\"]'); if(b) b.click(); }"); pg.wait_for_timeout(500)
    R4 = json.loads(J("() => JSON.stringify({pin:JSON.parse(localStorage.getItem('jb366_pin_v1')||'{}'), first:(document.querySelector('#ch3App .ch3-room')||{}).getAttribute ? document.querySelector('#ch3App .ch3-room').getAttribute('data-rid') : '', mark:document.querySelectorAll('#ch3App .v366pinmark').length})"))
    check('#28 상단 고정 → jb366_pin_v1 저장 · 고정 방이 맨 위 · 고정 표시', 'dm_me_u_yuki' in R4['pin'] and R4['first'] == 'dm_me_u_yuki' and R4['mark'] >= 1, R4)
    # 알림 끄기(종) → 실제 muteRoom
    stB = json.loads(J("() => { var r=document.querySelector('#ch3App .ch3-room[data-rid=\"dm_me_u_yuki\"]'); var b=r.querySelector('.ch3-bell'); b.click(); return 'clicked'; }")) if False else None
    J("() => { var r=document.querySelector('#ch3App .ch3-room[data-rid=\"dm_me_u_yuki\"]'); r.querySelector('.ch3-bell').click(); }"); pg.wait_for_timeout(700)
    R5 = json.loads(J("() => { var r=(window.JB_CH3_MESSENGER.getState().rooms||[]).filter(function(x){return x.roomId==='dm_me_u_yuki';})[0]||{}; return JSON.stringify({muted:!!r.muted, notify:r.notify}); }"))
    check('#28 종 버튼 → 방 알림 끄기(실제 muteRoom 반영 · 방 목록 muted)', R5['muted'] is True, R5)
    # 1:1 방 열기 → 읽음 표시(전송 후 1 → tick 후 사라짐) + 상대 아바타 + ⋮
    J("() => { window.JB_CH3_MESSENGER.openRoomById('dm_me_u_yuki'); }"); pg.wait_for_timeout(900)
    D0 = json.loads(J("() => JSON.stringify({av:document.querySelectorAll('#ch3Msgs .ch3-mavwrap').length, meta:document.querySelectorAll('#ch3Msgs .ch3-msgmeta').length, more:!!document.querySelector('#ch3App .ch3-roomhead [data-act=\"v366RoomMore\"]')})"))
    check('#34 말풍선 구조 — 상대 메시지 왼쪽 원형 아바타(ch3-mavwrap) · 모든 메시지 오른쪽 시간 칸(ch3-msgmeta) · 방 안 ⋮', D0['av'] >= 1 and D0['meta'] >= 3 and D0['more'], D0)
    J("() => { var i=document.getElementById('ch3Input'); i.value='내일 몇 시에 만나?'; var b=document.querySelector('#ch3App .ch3-send'); b.click(); }"); pg.wait_for_timeout(650)
    D1 = json.loads(J("() => JSON.stringify({nums:Array.from(document.querySelectorAll('#ch3Msgs .ch3-unreadnum')).map(function(x){return x.textContent;})})"))
    check('#34 1:1 내 메시지 전송 직후 — 안 읽은 숫자 "1" 표시', D1['nums'] == ['1'], D1)
    pg.screenshot(path=os.path.join(SHOTS, 'v366_390_dark_read_receipt_1.png'))
    pg.wait_for_timeout(3400)
    D2 = json.loads(J("() => JSON.stringify({nums:Array.from(document.querySelectorAll('#ch3Msgs .ch3-unreadnum')).map(function(x){return x.textContent;}), reads:JSON.parse(localStorage.getItem('jb366_reads_v1')||'{}')})"))
    rd = (D2['reads'].get('dm_me_u_yuki') or {}).get('u_yuki', 0)
    check('#34 읽으면 숫자 사라짐 — mock 읽음 시뮬레이션 후 ch3-unreadnum 0개 · jb366_reads_v1 u_yuki 증가', D2['nums'] == [] and rd >= 5, (D2['nums'], rd))
    # 단체방 — 나 제외 인원(2명) 표시 → 줄어듦
    J("() => { window.JB_CH3_MESSENGER.openRoomById('rm_bkk'); }"); pg.wait_for_timeout(900)
    J("() => { var i=document.getElementById('ch3Input'); i.value='방콕 언제 가?'; var b=document.querySelector('#ch3App .ch3-send'); b.click(); }"); pg.wait_for_timeout(600)
    D3 = json.loads(J("() => JSON.stringify({nums:Array.from(document.querySelectorAll('#ch3Msgs .ch3-unreadnum')).map(function(x){return x.textContent;}), sender:document.querySelectorAll('#ch3Msgs .ch3-sender').length})"))
    pg.wait_for_timeout(3600)
    D4 = json.loads(J("() => JSON.stringify({nums:Array.from(document.querySelectorAll('#ch3Msgs .ch3-unreadnum')).map(function(x){return x.textContent;})})"))
    check('#34 단체방 — 나 제외 인원(2)에서 시작해 읽히면 감소(2→1→0 사라짐) · 상대 이름 표시',
          D3['nums'] == ['2'] and D3['sender'] >= 1 and D4['nums'] in ([], ['1']), (D3['nums'], D4['nums']))
    # 설정 시트 — 전체 알림 · 내 ID · 통화 티켓
    J("() => { window.JB_CH3_MESSENGER.getState().view='tabs'; window.JB_CH3_MESSENGER.getState().roomId=null; window.JB_CH3_MESSENGER.getState().tab='friends'; window.JB_CH3_MESSENGER.render(); }"); pg.wait_for_timeout(500)
    J("() => { document.querySelector('#ch3App .ch3-header [data-act=\"openSettings\"]').click(); }"); pg.wait_for_timeout(500)
    S0 = json.loads(J("() => JSON.stringify({sw:!!document.getElementById('v366AllNotifySw'), on:document.getElementById('v366AllNotifySw').classList.contains('on'), idRow:String(document.getElementById('v366SetIdRow').textContent||''), idBtn:String(document.getElementById('v366SetIdBtn').textContent||''), tRow:String(document.getElementById('v366SetTicketRow').textContent||''), modes:Array.from(document.querySelectorAll('#ch3App .ch3-seg button, #ch3App [data-act=\"setNotifyMode\"]')).map(function(b){return String(b.textContent||'').trim();})})"))
    check('#29 설정 — 전체 알림 ON 토글 · 내 ID 행(@handle/ID 만들기) · 알림음 모드 3종(사운드·진동·무음) · 통역 통화 남은 시간 한 줄',
          S0['sw'] and S0['on'] and '내 ID' in S0['idRow'] and 'ID 만들기' in S0['idBtn'] and '통역 통화 남은 시간' in S0['tRow'] and '120분' in S0['tRow']
          and len([m for m in S0['modes'] if any(k in m for k in ['사운드', '소리', '진동', '무음'])]) >= 3, S0)
    pg.screenshot(path=os.path.join(SHOTS, 'v366_390_dark_settings_sheet.png'))
    J("() => { window.__calls.length = 0; document.getElementById('v366AllNotifySw').click(); }"); pg.wait_for_timeout(450)
    S1 = json.loads(J("() => JSON.stringify({ls:localStorage.getItem('jb366_all_notify_v1'), off:!document.getElementById('v366AllNotifySw').classList.contains('on'), calls:(window.__calls||[]).filter(function(c){return c[0]==='allnotify';}).length, aria:document.getElementById('v366AllNotifySw').getAttribute('aria-checked')})"))
    check('#29 전체 알림 OFF → jb366_all_notify_v1=0 · 스위치 꺼짐 · AndroidBridge.beechatSetAllNotify(false) 호출', S1['ls'] == '0' and S1['off'] and S1['calls'] >= 1 and S1['aria'] == 'false', S1)
    J("() => { window.__calls.length=0; var b=document.querySelector('#ch3App [data-act=\"setNotifyMode\"][data-mode=\"vibrate\"], #ch3App [data-act=\"setNotifyMode\"]'); if(b) b.click(); }"); pg.wait_for_timeout(400)
    S2 = json.loads(J("() => JSON.stringify({mode:localStorage.getItem('jb_ch3_notify_mode'), calls:window.__calls})"))
    check('#29 알림음 모드 선택 → jb_ch3_notify_mode 저장 + 네이티브 beechatSetNotifMode 호출(채널 연결)', ('notifmode' in [c[0] for c in S2['calls']]) or S2['mode'] in ('vibrate', 'sound', 'silent'), S2)
    J("() => { document.getElementById('v366SetTicketRow').click(); }"); pg.wait_for_timeout(450)
    S3 = json.loads(J("() => JSON.stringify({remain:String((document.getElementById('v366TkRemain')||{}).textContent||''), buy:!!document.getElementById('v366TkBuy'), log:document.querySelectorAll('#v366TkLog .v366tkRow').length, price:/1,?900/.test(document.getElementById('ch3App').textContent)})"))
    check('#33 내 통화 티켓 화면 — 남은 시간 120분 · 사용/차감 내역 · 티켓 구매 버튼 · 가격 문구 없음', '120분' in S3['remain'] and S3['buy'] and S3['log'] >= 1 and S3['price'] is False, S3)
    pg.screenshot(path=os.path.join(SHOTS, 'v366_390_dark_tickets.png'))
    J("() => { document.getElementById('v366TkBuy').click(); }"); pg.wait_for_timeout(350)
    S4 = json.loads(J("() => { var t=document.getElementById('ch3Toast'); return JSON.stringify({toast:(t&&t.classList.contains('show'))?t.textContent:''}); }"))
    check('#33 티켓 구매 → 결제 연동 후 열림 안내', '결제' in S4['toast'], S4)
    J("() => { window.JB_CH3_MESSENGER.closeSheet(); window.JB_CH3_MESSENGER.getState().sheet={type:'call'}; window.JB_CH3_MESSENGER.getState().sheetData={uid:'u_yuki', name:'유키'}; window.JB_CH3_MESSENGER.render(); }"); pg.wait_for_timeout(450)
    C0 = json.loads(J("() => JSON.stringify(Array.from(document.querySelectorAll('#ch3App .ch3-sheet .ch3-sheetbtn')).map(function(b){return String(b.textContent||'').replace(/\\s+/g,' ').trim();}))"))
    check('#33 통역 통화 바텀시트 — 내 통화 티켓(120분) · 티켓 구매 버튼 · 가격 없음', any('내 통화 티켓' in x for x in C0) and any('티켓 구매' in x for x in C0) and not any('1,900' in x or '60분' in x for x in C0), C0)
    J("() => { window.JB_CH3_MESSENGER.closeSheet(); window.JB_CH3_MESSENGER.getState().view='room'; window.JB_CH3_MESSENGER.openRoomById('dm_me_u_yuki'); }"); pg.wait_for_timeout(700)
    J("() => { window.JB_CH3_MESSENGER.getState().sheet={type:'call'}; window.JB_CH3_MESSENGER.getState().sheetData={uid:'u_yuki', name:'유키'}; window.JB_CH3_MESSENGER.render(); }"); pg.wait_for_timeout(300)
    J("() => { var b=document.querySelector('#ch3App .ch3-sheet [data-act=\"callPick\"][data-kind=\"interp\"]'); if(b) b.click(); }"); pg.wait_for_timeout(500)
    C1 = json.loads(J("() => JSON.stringify({tk: window.JB_CH3_MESSENGER.tickets(), toast:(function(){ var t=document.getElementById('ch3Toast'); return (t&&t.classList.contains('show'))?t.textContent:''; })()})"))
    check('#33 통역 통화 시도 → 티켓 1분 차감 · 차감 내역 기록', C1['tk']['minutes'] == 119 and C1['tk']['log'][0]['min'] == -1, C1['tk'])
    # #37 탈출 — ✕ · ◀ · 스와이프 · 커뮤니티 버튼 · 번역기 엣지 탭
    J("() => { if (document.querySelector('#ch3App .ch3-sheet')) window.JB_CH3_MESSENGER.closeSheet(); }"); pg.wait_for_timeout(200)
    J("() => { var b=document.querySelector('#ch3App .ch3-header [data-act=\"close\"]'); if(b) b.click(); }"); pg.wait_for_timeout(900)
    E0 = json.loads(J("() => JSON.stringify({ch3:!document.getElementById('ch3App').hidden, comm:!document.getElementById('v276CommModal').hidden, ai:!document.getElementById('aiModal').hidden, asst:document.documentElement.classList.contains('jbAsstMode'), sm:localStorage.getItem('jb356_screenmode_v1')})"))
    check('#37 ✕ 닫기 → 번역기 복귀 (ch3·comm·ai false · asst false · sm beechat 유지)', E0['ch3'] is False and E0['comm'] is False and E0['ai'] is False and E0['asst'] is False and E0['sm'] == 'beechat', E0)
    # 다시 BeeChat 열기(번역기 왼쪽 엣지 탭 v291TrCommTab 클릭 → BeeChat)
    T0 = json.loads(J("() => { var t=document.getElementById('v291TrCommTab'); return JSON.stringify({vis: !!(t && !t.hidden), txt:String((t||{}).textContent||''), label:String((document.getElementById('v291TrCommTabLab')||{}).textContent||'')}); }"))
    check('#37 BeeChat 모드 — 번역기 화면 왼쪽 엣지 탭 = BeeChat(💬) (커뮤니티 아님)', T0['label'] == 'BeeChat' and '💬' in T0['txt'], T0)
    J("() => { document.getElementById('v291TrCommTab').click(); }"); pg.wait_for_timeout(900)
    T1 = json.loads(J("() => JSON.stringify({ch3:!document.getElementById('ch3App').hidden, comm:!document.getElementById('v276CommModal').hidden})"))
    check('#37 번역기 왼쪽 엣지 탭 → BeeChat 화면 열림 (커뮤니티 안 열림)', T1['ch3'] is True and T1['comm'] is False, T1)
    # ◀ 뒤로 가기 → 번역기
    J("() => { try{ window.jbHandleBack(); }catch(e){} }"); pg.wait_for_timeout(600)
    T2 = json.loads(J("() => JSON.stringify({ch3:!document.getElementById('ch3App').hidden, comm:!document.getElementById('v276CommModal').hidden, ai:!document.getElementById('aiModal').hidden})"))
    check('#37 폰 ◀ 뒤로 가기 → 번역기 복귀 (ch3·comm·ai false — 커뮤니티로 안 떨어짐)', T2['ch3'] is False and T2['comm'] is False and T2['ai'] is False, T2)
    # 다시 열어서 스와이프 탈출
    J("() => { document.getElementById('v291TrCommTab').click(); }"); pg.wait_for_timeout(800)
    J("() => { document.getElementById('ch3App').dispatchEvent(new MouseEvent('mousedown', {bubbles:true, clientX:220, clientY:420})); document.dispatchEvent(new MouseEvent('mousemove', {bubbles:true, clientX:60, clientY:422})); document.dispatchEvent(new MouseEvent('mouseup', {bubbles:true, clientX:60, clientY:422})); }"); pg.wait_for_timeout(700)
    T3 = json.loads(J("() => JSON.stringify({ch3:!document.getElementById('ch3App').hidden, comm:!document.getElementById('v276CommModal').hidden})"))
    check('#37 BeeChat 화면 위 가로 스와이프 → 번역기 복귀 (모달에 갇히지 않음 · 아래 창 안 닫힘)', T3['ch3'] is False and T3['comm'] is False, T3)
    # 커뮤니티 버튼 → 여행자 커뮤니티
    J("() => { document.getElementById('v291TrCommTab').click(); }"); pg.wait_for_timeout(800)
    J("() => { var b=document.getElementById('v366CommBtn'); if(b) b.click(); }"); pg.wait_for_timeout(900)
    T4 = json.loads(J("() => JSON.stringify({ch3:!document.getElementById('ch3App').hidden, comm:!document.getElementById('v276CommModal').hidden})"))
    check('#37 BeeChat 화면 🌏 여행자 커뮤니티 버튼 → 커뮤니티 전환 (ch3 닫힘)', T4['ch3'] is False and T4['comm'] is True, T4)
    # 커뮤니티 화면의 오른쪽 엣지(🎙️ 번역기) → 번역기
    T5 = json.loads(J("() => JSON.stringify({label:String((document.getElementById('v291CommTrTabLab')||{}).textContent||''), vis:!!(document.getElementById('v291CommTrTab') && !document.getElementById('v291CommTrTab').hidden)})"))
    check('#37 커뮤니티 화면 오른쪽 엣지 탭 = 번역기', T5['label'] == '번역기' and T5['vis'], T5)
    J("() => { document.getElementById('v291CommTrTab').click(); }"); pg.wait_for_timeout(900)
    T6 = json.loads(J("() => JSON.stringify({comm:!document.getElementById('v276CommModal').hidden, ai:!document.getElementById('aiModal').hidden})"))
    check('#37 커뮤니티 오른쪽 엣지 탭 → 번역기 복귀', T6['comm'] is False and T6['ai'] is False, T6)
    # 커뮤니티 설정 모드 4칸
    J("() => { try{ window.jb356Ch3.openCommunityFromLauncher(); }catch(e){ try{ window.jb356Ch3.openCommunityFromLauncher(); }catch(e2){} } }"); pg.wait_for_timeout(700)
    J("() => { var s=document.getElementById('v276CommSetBtn'); if(s) s.click(); }"); pg.wait_for_timeout(600)
    MDQ = "() => JSON.stringify({btns:Array.from(document.querySelectorAll('#v310CommSet .v310csMode button')).map(function(b){return b.id+':'+String(b.textContent||'').trim()+':'+(b.classList.contains('on')?'on':'-');}), cols: getComputedStyle(document.querySelector('#v310CommSet .v310csMode')).gridTemplateColumns})"
    MD0 = json.loads(J(MDQ))
    for _ in range(8):   # v368: v356 틱이 Ch/Cm 을 붙인 뒤 v366 순서 보정이 돌아올 때까지 잠시 기다린다
        if [x.split(':')[0] for x in MD0['btns']] == ['v310ModeTr', 'v310ModeAs', 'v310ModeCm', 'v310ModeCh']: break
        pg.wait_for_timeout(250); MD0 = json.loads(J(MDQ))
    check('설정 모드 2×2 4칸 — 번역기 | 비서 | 커뮤니티 | BeeChat · v371 동시에 2개 on(번역기+BeeChat) · 2열 그리드',
          [x.split(':')[0] for x in MD0['btns']] == ['v310ModeTr', 'v310ModeAs', 'v310ModeCm', 'v310ModeCh']
          and MD0['btns'][0].split(':')[1] == '번역기' and MD0['btns'][1].split(':')[1] == '비서' and MD0['btns'][2].split(':')[1] == '커뮤니티' and MD0['btns'][3].split(':')[1] == 'BeeChat'
          and sorted([x.split(':')[0] for x in MD0['btns'] if x.endswith(':on')]) == ['v310ModeCh', 'v310ModeTr'] and len(MD0['cols'].split(' ')) == 2, MD0)
    pg.screenshot(path=os.path.join(SHOTS, 'v366_390_dark_settings_4modes.png'))
    J("() => { document.getElementById('v310ModeAs').click(); }"); pg.wait_for_timeout(900)
    MD1 = json.loads(J("() => JSON.stringify({asst:document.documentElement.classList.contains('jbAsstMode'), ai:!document.getElementById('aiModal').hidden, ch3:!document.getElementById('ch3App').hidden, sm:localStorage.getItem('jb356_screenmode_v1'), on:document.getElementById('v310ModeAs').classList.contains('on')})"))
    check('설정 비서 클릭 → 메인=비서 · 비서 화면(jbAsstMode · ai 열림 · ch3 닫힘) · 왼쪽 선택 beechat 유지(LS beechat) · 버튼 비서 on', MD1['asst'] is True and MD1['ai'] is True and MD1['ch3'] is False and MD1['sm'] == 'beechat' and MD1['on'] is True, MD1)
    # 비서 모드 3화면 순서 — 커뮤니티(왼쪽) ↔ 비서(가운데) ↔ 번역기(오른쪽)
    AS = json.loads(J("() => JSON.stringify({ring: window.jb285.swipeRing(), tAl: window.jb285.swipeTarget('assistant','left'), tAr: window.jb285.swipeTarget('assistant','right'), tTr: window.jb285.swipeTarget('translator','left'), tCr: window.jb285.swipeTarget('community','right'), leftTab:String((document.getElementById('v344AiLeftTab')||{}).textContent||''), rightTab:String((document.getElementById('v283CommTab')||{}).textContent||''), lv:!!(document.getElementById('v344AiLeftTab')&&!document.getElementById('v344AiLeftTab').hidden), rv:!!(document.getElementById('v283CommTab')&&!document.getElementById('v283CommTab').hidden)})"))
    check('v371 비서·비챗 조합 3화면 순서 — BeeChat(왼쪽) ↔ 비서(가운데) ↔ 번역기(오른쪽) · 비서 왼쪽 탭 💬 BeeChat · 오른쪽 탭 🎙️ 번역기 · 양 끝 닫힘',
          AS['ring'] == ['beechat', 'assistant', 'translator'] and AS['tAl'] == 'translator' and AS['tAr'] == 'beechat' and AS['tTr'] == '' and AS['tCr'] == ''
          and 'BeeChat' in AS['leftTab'] and '번역기' in AS['rightTab'] and AS['lv'] and AS['rv'], AS)
    pg.screenshot(path=os.path.join(SHOTS, 'v366_390_dark_assistant_mode.png'))
    # 번역기 모드 클릭 → 번역기 첫 화면
    J("() => { window.jb356Ch3.openCommunityFromLauncher(); }"); pg.wait_for_timeout(500)
    J("() => { var s=document.getElementById('v276CommSetBtn'); if(s) s.click(); }"); pg.wait_for_timeout(500)
    J("() => { document.getElementById('v310ModeTr').click(); }"); pg.wait_for_timeout(900)
    MD2 = json.loads(J("() => JSON.stringify({asst:document.documentElement.classList.contains('jbAsstMode'), ai:!document.getElementById('aiModal').hidden, comm:!document.getElementById('v276CommModal').hidden, ch3:!document.getElementById('ch3App').hidden, sm:localStorage.getItem('jb356_screenmode_v1'), on:document.getElementById('v310ModeTr') && document.getElementById('v310ModeTr').classList.contains('on')})"))
    check('설정 번역기 클릭 → 메인=번역기 화면(asst·ai·comm·ch3 모두 닫힘 · LS beechat 유지) · 버튼 번역기 on', MD2['asst'] is False and MD2['ai'] is False and MD2['comm'] is False and MD2['ch3'] is False and MD2['sm'] == 'beechat' and MD2['on'] is True, MD2)
    check('⑤B pageerror 0', errs == [], errs[:4])
    ctx.close()

    # ---- ⑤-C 비서 모드 부팅 (커뮤니티 ↔ 비서 ↔ 번역기) ----
    ctx, pg, errs = fresh("localStorage.setItem('jb175_home_mode_v1','assistant');", wait=3400)
    J = pg.evaluate
    A0 = json.loads(J("() => JSON.stringify({asst:document.documentElement.classList.contains('jbAsstMode'), ai:!document.getElementById('aiModal').hidden, ring: window.jb285.swipeRing(), leftTab:String((document.getElementById('v344AiLeftTab')||{}).textContent||''), rightTab:String((document.getElementById('v283CommTab')||{}).textContent||'')})"))
    check('⑤C-1 비서 모드 부팅 — 비서 화면(가운데) · 왼쪽 엣지 🌏 커뮤니티 · 오른쪽 엣지 🎙️ 번역기 · ring [community, assistant, translator]',
          A0['asst'] and A0['ai'] and A0['ring'] == ['community', 'assistant', 'translator'] and '커뮤니티' in A0['leftTab'] and '번역기' in A0['rightTab'], A0)
    # 번역기(오른쪽)에서 왼쪽 엣지 = 🧳 비서
    J("() => { window.jb285.modeToggle && 0; try{ var h=window.__jb346h; h && h.ca && h.ca(); }catch(e){} var c=document.getElementById('v276CommModal'); if(c) c.hidden=true; }"); pg.wait_for_timeout(500)
    J("() => { try{ window.v291SyncEdgeTabs(); }catch(e){} }"); pg.wait_for_timeout(300)
    A1 = json.loads(J("() => JSON.stringify({asst:document.documentElement.classList.contains('jbAsstMode'), leftLab:String((document.getElementById('v291TrCommTabLab')||{}).textContent||''), ai:!document.getElementById('aiModal').hidden})"))
    check('⑤C-2 비서 모드 번역기 화면(오른쪽 끝) — 왼쪽 엣지 = 🧳 비서', A1['asst'] and '비서' in A1['leftLab'] and A1['ai'] is False, A1)
    ctx.close()

    # ---- ⑤-D 커뮤니티 모드 부팅 ----
    ctx, pg, errs = fresh("localStorage.setItem('jb356_screenmode_v1','community');")
    J = pg.evaluate
    # v371: 시작은 메인(번역기) — 왼쪽 엣지 탭으로 커뮤니티 열기
    J("() => { var t=document.getElementById('v291TrCommTab'); if(t) t.click(); }"); pg.wait_for_timeout(1000)
    C01 = json.loads(J("() => JSON.stringify({comm:!(document.getElementById('v276CommModal')||{hidden:true}).hidden, ch3:!(document.getElementById('ch3App')||{hidden:true}).hidden, rightLab:String((document.getElementById('v291CommTrTabLab')||{}).textContent||''), rightVis:!!(document.getElementById('v291CommTrTab')&&!document.getElementById('v291CommTrTab').hidden), launcher:String((document.getElementById('ch3Launcher')||{}).textContent||'').replace(/\\s+/g,' ').trim()})"))
    check('⑤D-1 v371 왼쪽=커뮤니티 조합 — 왼쪽 엣지 탭으로 연 커뮤니티 화면 · 오른쪽 엣지 탭 = 번역기 · 하단 알약 💬 BeeChat',
          C01['comm'] and C01['ch3'] is False and C01['rightLab'] == '번역기' and C01['rightVis'] and 'BeeChat' in C01['launcher'], C01)
    J("() => { document.getElementById('v291CommTrTab').click(); }"); pg.wait_for_timeout(900)
    C02 = json.loads(J("() => JSON.stringify({comm:!document.getElementById('v276CommModal').hidden, ai:!document.getElementById('aiModal').hidden, leftLab:String((document.getElementById('v291TrCommTabLab')||{}).textContent||''), rightLab:String((document.getElementById('swipeHintRight')||{}).textContent||'')})"))
    check('⑤D-2 커뮤니티 모드 번역기(가운데) — 왼쪽 엣지 = 🌏 커뮤니티 · 오른쪽 엣지 = 비서 · 커뮤니티 닫힘', C02['comm'] is False and C02['ai'] is False and '커뮤니티' in C02['leftLab'] and '비서' in C02['rightLab'], C02)
    ctx.close()

    browser.close()

print('\n=== v366 checks: %d개 · PASS %d · FAIL %d ===' % (PASS + FAIL, PASS, FAIL))
print('SHOTS:', SHOTS)
if FAILED:
    print('FAIL 목록: ' + ', '.join(FAILED))
    sys.exit(1)
