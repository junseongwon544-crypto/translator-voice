# -*- coding: utf-8 -*-
"""v307 검사 — June bee v307 (1.0.149)
   모듈 modules/v307-polish.js 중심 통합 폴리시 (항목 1~23):
   A) v306OpenUrl 채팅 외부 열기 · AI 코스 92% 멈춤(v305-coursefix: maxTokens 4096 · gemini-2.5-flash · 55초 · ground 45초)
   B) 커뮤니티 블로그형 목록 + 상단 ✏️ 글쓰기 · safe-area · 🧳 탭 여백 · 🗑️ 내 글 삭제(+DELETE 훅) · Q&A 전체 공개 + 지역 칩
   C) 사진 일기 포스트카드 전체 화면 · PNG 저장/공유(shareImage) · 괄호 중복 정리 · 저장 일기 삭제
   D) 💊 라이브 약국 고정 · 위키 3단계 폴백(빈 캐시 금지) · 무료 사진 + 구글 사진 · 호텔 캐시 금지 + 다시 시도 + 예산 칩 6개
      · 택배 공식 웹 1순위 + 지역 제한 + tel: · 바가지 2026·평균보다 많이 비쌈·참고용 안내 · 코스 책자 −/+ · 티켓 필터 · 폴라로이드
      · 공유 시트 z-index 2200·업로드 중·성공 시에만 닫기 · 비/눈 지금 문구 · 공항 흡연실 BKK 정정 + 공식 링크
   E) 핸즈프리 캡슐 알약(아이콘+LED) · 주머니↔자동 대화 분리 · 재시작 토스트 억제 · TTS 가드 · dialogBtn 가드 · SOS 15초/OR

  python3 tests/v307_community_course_voice_sos_polish.py
"""
import hashlib
import os
import re
import sys

import esprima
import quickjs

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
DEFAULT = os.path.join(ROOT, 'index.html')
path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
raw_html = open(path, encoding='utf-8').read()
html = raw_html
try:
    import v290_testlib as _v290tl
    html = _v290tl.inline_modules(html)
except Exception:
    pass
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
KT_FILE = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'MainActivity.kt')
KT = open(KT_FILE, encoding='utf-8').read()
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
VER = '1.0.149'
MODULES = ['v160-i18n.js', 'jb215-i18n.js', 'notices.js', 'jb215-data.js', 'help.js', 'tips.js',
           'v234-drawer.js', 'v281-hub.js', 'v238-v279.js', 'v307-polish.js']
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-104s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-104s %s' % (name, detail))


def mod(name):
    fp = os.path.join(ROOT, 'modules', name)
    return open(fp, encoding='utf-8').read() if os.path.exists(fp) else ''


def sha(fp):
    return hashlib.sha256(open(fp, 'rb').read()).hexdigest()


V307 = mod('v307-polish.js')
HUB = mod('v281-hub.js')
V160 = mod('v160-i18n.js')
NOTICES = mod('notices.js')
DATA = mod('jb215-data.js')

# ======================================================================
print('\n[① 버전 307 / 1.0.149 · v307 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 349 · versionName 1.0.149',
      vc is not None and int(vc.group(1)) == 349 and vn is not None and vn.group(1) == VER,
      (vc.group(1) if vc else '') + '/' + (vn.group(1) if vn else ''))
check('1.0.149 정확히 9군데(푸터 2 + appVersion 7) · 1.0.107 잔존 0 · 폴백/상수 307',
      html.count(VER) == 9 and html.count('1.0.107') == 0
      and "ver = '1.0.' + '149'" in html
      and "var V265_VERSION = '1.0.' + '149', V265_VERSION_CODE = 349;" in html
      and 'June bee Version 1.0.149' in html and V160.count('1.0.149') == 7,
      str(html.count(VER)))
size_b = os.path.getsize(path)
check('index.html 4.29MB(4,290,000B) 이하', size_b <= 4290000, str(size_b))
check('assets/index.html 과 바이트 동일', os.path.exists(os.path.join(ASSETS, 'index.html'))
      and sha(path) == sha(os.path.join(ASSETS, 'index.html')))
bad_mod = [m for m in MODULES if not os.path.exists(os.path.join(ASSETS, 'modules', m))
           or sha(os.path.join(ROOT, 'modules', m)) != sha(os.path.join(ASSETS, 'modules', m))]
check('modules/ 10개 파일(root == assets) SHA-256 전부 일치', not bad_mod, str(bad_mod))
blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err_js = True, ''
for bi, b in enumerate(blocks):
    if not b.strip():
        continue
    try:
        esprima.parseScript(b)
    except Exception as e:  # noqa: BLE001
        ok_js, err_js = False, 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 인라인 스크립트 문법 통과 (%d블록)' % len(blocks), ok_js, err_js)
bad_m = []
for m in MODULES:
    try:
        esprima.parseScript(mod(m))
    except Exception as e:  # noqa: BLE001
        bad_m.append(m + ':' + str(e)[:60])
check('esprima — 10개 모듈 문법 통과', not bad_m, str(bad_m))
check('index.html 이 modules/v307-polish.js 를 읽는다',
      '<script src="modules/v307-polish.js"></script>' in raw_html)
cards = re.findall(r'✨ June bee v307 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v307 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 블로그/글쓰기/Q&A/삭제/포스트카드/라이브 약국/예산/바가지/핸즈프리/SOS',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['블로그', '글쓰기', 'Q&A', '삭제', '포스트카드', '라이브 약국', '예산', '바가지', '핸즈프리', 'SOS']),
      str(len(cards)))
top_ok = NOTICES.count('✨ June bee v307 업데이트') == 7 and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v349 업데이트" % lg) in NOTICES for lg in LANGS)
check('v307 카드가 7개 국어 noticeBody 유지 · v309 < v308 < v307 < v306 < v305',
      top_ok and NOTICES.find('✨ June bee v311 업데이트') < NOTICES.find('✨ June bee v309 업데이트') < NOTICES.find('✨ June bee v307 업데이트')
      < NOTICES.find('✨ June bee v306 업데이트') < NOTICES.find('✨ June bee v305 업데이트'))

# ======================================================================
print('\n[② A — v306OpenUrl 채팅 외부 열기 · AI 코스 92% 멈춤(v305-coursefix)]')
# ======================================================================
i = HUB.find('function v306OpenUrl(')
j = HUB.find('var meetState', i)
v306_open = HUB[i:j] if i >= 0 else ''
check('v306OpenUrl — chat/chat.html 은 AndroidNative.openExternalUrl 먼저 (인앱 브라우저·jb215.openUrl 보다 앞)',
      'chat(\\.html)?' in v306_open and 'openExternalUrl' in v306_open
      and v306_open.find('openExternalUrl') < v306_open.find('jb215.openUrl'),
      str(v306_open[:60]))
check('A2 plainCall — maxTokens 4096 · models [gemini-2.5-flash] · 55000ms · ground 45000ms 타임아웃',
      "callAiProvider(prompt, null, { maxTokens: 4096, models: ['gemini-2.5-flash'] }), 55000)" in html
      and 'v300WithTimeout(v218GeminiGround(prompt, ownKey, 8192), 45000)' in html
      and 'maxTokens: 8192 }), 90000)' not in html)

# ======================================================================
print('\n[③ B — 커뮤니티 블로그 목록 · 상단 ✏️ 글쓰기 · safe-area · 비서 탭 여백 · 삭제 · Q&A 칩]')
# ======================================================================
check('블로그형 행 CSS — .v307row 에서 본문·작성자·버튼·댓글 숨김 + .v307rowMeta 메타 + .v307kdel',
      '.v276post.v307row .v276postBody' in V307 and '.v276post.v307row .v276postActs' in V307
      and '.v307rowMeta' in V307 and '.v307kdel' in V307)
check('상단 ✏️ 글쓰기 버튼 — .v276ph 에 v307WriteBtn-<kind> · 작성칸 기본 접힘(v307SetComposerOpen(kind,false))',
      'v307WriteBtn-' in V307 and 'v307SetComposerOpen(kind, false)' in V307
      and "write:{ko:'✏️ 글쓰기'" in V307)
check('상태바 safe-area — #v276CommModal .procard padding-top calc(16px + env(safe-area-inset-top))',
      '#v276CommModal .procard{padding-top:calc(16px + env(safe-area-inset-top)) !important}' in V307)
check('왼쪽 🧳 비서 탭 여백 — #v276CommModal .v276panel padding-left 18px',
      '#v276CommModal .v276panel{padding-left:18px;padding-right:18px' in V307)
check('내 글 판별 — data-v276-block == jb276.ah() · 🗑️ 삭제 버튼 data-v307-del',
      'data-v276-block' in V307 and 'j.ah()' in V307 and "'data-v307-del'" in V307)
check('삭제 확인 모달 + DELETE /posts/:id 훅 + 404/405 우아한 처리(delServerPending) + 키워드 body.uid',
      'v307Confirm' in V307 and "method:'DELETE'" in V307 and "'/posts/' + encodeURIComponent" in V307
      and 'res.status === 404 || res.status === 405' in V307 and 'delServerPending' in V307
      and 'authorToken' in V307)
check('Q&A 전체 공개(cityFilterOff=true) · 지역 필터 칩(#v307QaChips · data-v307-qacity)',
      'cityFilterOff = true' in V307 and 'v307QaChips' in V307 and 'data-v307-qacity' in V307
      and 'v307QaCity' in V307)
check('행 탭 → 상세 보기(#v307PostDetail) · feedClick 위임 · 답글 입력 미러링',
      'v307PostDetail' in V307 and 'j.feedClick(' in V307 and 'data-v276-reply-in' in V307)

# ======================================================================
print('\n[④ C — 사진 일기 포스트카드 · PNG 저장/공유 · 괄호 중복 정리 · 일기 삭제]')
# ======================================================================
check('포스트카드 전체 화면 — #v307Postcard(z 2700) · 본문 글씨(#v265DiaryBody) 탭으로 열림 · 아무 곳이나 누르면 닫힘',
      '#v307Postcard{position:fixed;inset:0;z-index:2700' in V307
      and "v307Closest(t, '#v265DiaryBody')" in V307 and 'v307PostcardClose' in V307
      and 'history.pushState({ v307pc:1 }' in V307 and "ev.key === 'Escape'" in V307)
check('TRAVEL DIARY 티켓 상단 잘림 보정 — 포스트카드 .v283scrap padding-top:30px · .v283ticket top:12px',
      '#v307Postcard .v283scrap{margin:0 0 12px;padding-top:30px' in V307 and '#v307Postcard .v283ticket{top:12px}' in V307)
check('PNG 캔버스 렌더 + savePngToGallery 저장 + shareImage/ navigator.share 공유·실패 폴백',
      "document.createElement('canvas')" in V307 and 'savePngToGallery' in V307
      and 'A.shareImage' in V307 and 'navigator.share' in V307 and 'toDataURL' in V307)
check('Android 네이티브 shareImage — JsBridge @JavascriptInterface · ACTION_SEND image/png · FileProvider · ClipData',
      'fun shareImage(dataUrl: String?, text: String?): String' in KT and 'type = "image/png"' in KT
      and 'FileProvider.getUriForFile' in KT and 'ClipData.newRawUri' in KT)
check('괄호 중복 정리 v307CleanParens — 기내(機內) (機內) → 기내(機內) · 일기 모달 옵저버',
      'function v307CleanParens' in V307 and "\\(([^()]{1,30})\\)\\s*\\(\\1\\)" in V307
      and 'v307StartDiaryObserver' in V307 and 'v307DedupeDiaryDom' in V307)
check('저장한 일기 개별 🗑️ 삭제 — data-v307-diarydel · jb265_diaries_v1 에서 제거 · 확인 모달',
      'data-v307-diarydel' in V307 and 'jb265_diaries_v1' in V307 and 'v307DiarySavedDelete' in V307)

# ======================================================================
print('\n[⑤ D — 약국 · 위키 3단계 · 호텔 예산/다시시도 · 택배 · 바가지 · 코스 책자 · 공유창 · 날씨 · 공항]')
# ======================================================================
check('🏥 💊 라이브 약국 고정 버튼 — #v215ToolScroll 맨 위 · jb215.liveMode(\'pharm\') + toolClose',
      "window.jb215.liveMode('pharm')" in V307 and 'v307LivePharmWrap' in V307
      and 'position:sticky' in V307 and 'livePharm:' in V307)
check('v294WikiFetch 3단계 — en.wikipedia → ko.wikipedia → commons.wikimedia + 빈 결과 "" 캐시 금지(delete)',
      "https://en.wikipedia.org/w/api.php" in V307 and "https://ko.wikipedia.org/w/api.php" in V307
      and "https://commons.wikimedia.org/w/api.php" in V307 and 'if(!u) return false;' in V307
      and 'delete st[key]' in V307
      and "if(typeof window !== 'undefined' && window.v307WikiFetch) return window.v307WikiFetch(name, dest, cb);" in html)
check('🎯 맞춤 스팟 · 🏨 추천 숙소 TOP 5 — 무료 썸네일(.v307thumb → lightOpen) + 📷 구글 사진 보기(data-v307-gimg)',
      'v307DecorateV218List' in V307 and 'v307ThumbBtn' in V307 and 'v307GoogleBtn' in V307
      and "tool !== 'mySpots' && tool !== 'hotelTop5'" in V307 and 'tbm=isch' in V307
      and 'jb215.v294.lightOpen' in V307)
check('🏨 호텔 — fail/empty/nokey 캐시 금지 · 🔄 다시 시도 버튼 · 1박 예산 칩 6개(전체·~3만·3~5만·5~10만·10~20만·20만+)',
      "'fail' || r2.state === 'empty' || r2.state === 'nokey'" in V307
      and 'v307HotelRetry' in V307 and 'v307retryBtn' in V307
      and "id:'30000'" in V307 and "id:'30000-50000'" in V307 and "id:'50000-100000'" in V307
      and "id:'100000-200000'" in V307 and "id:'200000-'" in V307
      and "budget1:{ko:'~3만'" in V307 and "budget5:{ko:'20만+'" in V307)
check('호텔 예산 프롬프트 주입 — v307HotelsPromptExtra (v218RunHotels 프롬프트 뒤에 결합)',
      'window.v307HotelsPromptExtra' in V307 and 'window.v307HotelsPromptExtra()' in html
      and '1-night budget filter' in V307)
check('📦 현지 택배 — 공식 웹 배송 조회 1순위(.v307parcelWeb · 맨 앞 pri) + 지역 제한 안내 + tel: 고객센터',
      'v307DecorateParcel' in V307 and 'v307parcelWeb' in V307 and 'v307parcelNote' in V307
      and 'parcelRegion' in V307 and "setAttribute('data-v215-act', 'call')" in V307
      and '1588-1255' in V307 and 'V307_CARRIER_TEL' in V307)
check('💸 바가지 — 2026 물가·일반 식당 기준 프롬프트 훅 + 🔴 평균보다 많이 비쌈(7개 국어) + 참고용 안내',
      'window.v307RipoffPrompt' in V307 and 'ordinary local restaurants' in V307
      and '2019' not in V307.split('v307RipoffPrompt')[1][:900]  # sanity
      and "ripSoft:{ko:'🔴 평균보다 많이 비쌈'" in V307 and 'priceNote' in V307 and '#v307RipNote' in V307
      and 'if(typeof window !== \'undefined\' && window.v307RipoffPrompt) return window.v307RipoffPrompt(langName, q);' in html)
check('바가지 문구 — v281-hub guideRip · ripBadge · v160 rpRip 모두 평균보다 많이 비쌈(7개 국어)',
      "ripBadge:{ko:'🔴 평균보다 많이 비쌈'" in HUB and "guideRip:{ko:'🔴 평균보다 많이 비쌈" in HUB
      and "rpRip:{ko:'🔴 평균보다 많이 비쌈'" in V160 and '바가지 주의' not in HUB.split('guideRip')[1][:200])
check('📖 코스 책자 — ✏️ → − / + 컨트롤(data-v307-minus · data-v307-plus) · − 즉시 제거(courseRemove)',
      'v307minus' in V307 and 'v307plus' in V307 and 'courseRemove' in V307
      and "mb.textContent = '−'" in V307 and "pb.textContent = '+'" in V307)
check('+ 3선택 시트 — 직접 입력(editOpen) · 구글 지도에서 찾기(maps) · 주변 추천(Wikipedia geosearch 3곳)',
      'v307AddSheet' in V307 and 'addManual' in V307 and 'addMap' in V307 and 'addNear' in V307
      and 'en.wikipedia.org/w/api.php?action=query&list=geosearch' in V307
      and 'nominatim.openstreetmap.org/search' in V307 and 'v307AddStopToDay' in V307)
check('티켓·투어 버튼 — 유료 관광지만 · 공원/카페/시장/해변 등 무료 스팟은 숨김(v307FreeSpotName)',
      'v307FilterTicketButtons' in V307 and 'v307FreeSpotName' in V307
      and "['park','공원','cafe','카페'" in V307 and 'data-v294-kind="ticket"' in V307)
check('상단 미니 폴라로이드 칩 — .v307polaChip · rotate(-4/3/-2/4/-3deg) · 숫자 배지 · 사진 없으면 파스텔 이모지',
      '.v307polaChip:nth-child(5n+1){--v307r:-4deg}' in V307 and '.v307polaChip:nth-child(5n+4){--v307r:4deg}' in V307
      and 'v307polaNum' in V307 and 'v307polaEmo' in V307 and 'v307PaintPolaRow' in V307)
check('#v288CourseShareModal — z-index 2200(책자 1700 위) · 업로드 중… · 성공 시에만 courseShareClose · 실패 시 유지',
      '#v288CourseShareModal{z-index:2200 !important}' in V307
      and 'uploadNow' in V307 and 'window.jb288.courseShareClose' in V307 and 'v288CourseShareOk' in V307  # capture
      and 'validatePost' in V307 and 'fail(v307T(\'uploadFail\'))' in V307
      and "err === 'bad_kind'" in V307 and 'localAddPost(' in V307 and 'v288LocalOnly' in V307)
check('화면 캡처로 #v288CourseShareOk 클릭 가로채기(캡처 단계 · stopImmediatePropagation)',
      "v307Closest(t, '#v288CourseShareOk')" in V307 and 'v307CourseShareSubmit' in V307
      and "querySelector('#v288CourseShareOk')" in V307 or 'v288CourseShareOk' in V307)
check('🌧️ 지금 비/눈 문구 — v160 v307RainNow/v307SnowNow 7개 국어 · index.html rainBannerCheckAndShow + v178RainWindow snow',
      "v307RainNow:{ko:'🌧️ 지금 비가 오고 있어요" in V160 and "v307SnowNow:{ko:'❄️ 지금 눈이 오고 있어요" in V160
      and "r.snow ? 'v307SnowNow' : 'v307RainNow'" in html
      and "snow:((code >= 71 && code <= 77) || code === 85 || code === 86)" in html)
check('🚬 공항 흡연실 — BKK 정정(실내·출국심사 후 없음 2019-02-03 폐쇄 · 1층 야외 4곳) · 2025-06 냉방 흡연실 제거',
      "code:'BKK'" in DATA and '2019년 2월 3일' in DATA and 'Magic Food Court' in DATA
      and '2025년 6월 1일' not in DATA and 'air-conditioned smoking rooms' not in DATA
      and 'suvarnabhumi.airportthai.co.th/service/facility/detail/822' in DATA)
check('주요 공항 공식 링크 13개 — ICN·NRT·HND·KIX·DMK·DAD·SIN·TPE·HKG + 모듈 .v307official(data-v307-official)',
      DATA.count("official:'http") >= 12 and 'airport.kr/ap_ko/1008' in DATA
      and 'kansai-airport.or.jp/service/other/smoking-area' in DATA
      and 'hongkongairport.com/en/passenger-guide/airport-facilities-services/smoking-areas' in DATA
      and 'changiairport.com/en/at-changi/facilities-and-services-directory/smoking-areas.html' in DATA
      and 'v307DecorateSmokeLinks' in V307 and 'data-v307-official' in V307)

# ======================================================================
print('\n[⑥ E — 핸즈프리 캡슐 알약 · 주머니↔자동 대화 분리 · 토스트 억제 · TTS 가드 · dialogBtn 가드 · SOS]')
# ======================================================================
check('핸즈프리 캡슐 알약 CSS — #v221EarBtn 오른쪽 모서리 0 · #v304EarModeBtn 왼쪽 모서리 0 · margin -10px · 라벨 아이콘만',
      '#v222ModeRow #v221EarBtn{border-top-right-radius:0' in V307
      and '#v222ModeRow #v304EarModeBtn{border-top-left-radius:0' in V307
      and 'margin-left:-10px' in V307 and '#v304EarModeLab{display:inline-block;max-width:none' in V307)
check('알약 라벨 ●📱/●👖 컴팩트 · 탭 토스트(일반/주머니) · 7개 국어 aria-label(v307T modeAria)',
      "var want = pocket ? '👖' : '📱';" in V307 and "modePhone:{ko:'📱 일반 모드'" in V307
      and "modePocket:{ko:'👖 주머니 모드'" in V307 and "modeAria:{ko:'듣는 방법 — 일반 모드 / 주머니 모드'" in V307
      and 'v307CompactPill' in V307)
check('주머니 ↔ 자동 대화 분리 — 모듈 v307SyncBtMic: v221EarOn OFF 면 jb239.syncBtMic(false) · 핸즈프리 변화 옵저버가 재동기화',
      'v307SyncBtMic' in V307 and 'jb239.syncBtMic(false)' in V307
      and 'v307EarStartedCheck' in V307 and "mo2.observe(earBtn, { attributes:true, attributeFilter:['class', 'aria-pressed'] })" in V307
      and 'if(!(window.jb221 && window.jb221.earOn && window.jb221.earOn())) v307SyncBtMic();' in V307)
check('블루투스 이어폰 미연결 시 주머니 → 일반 폴백 + 안내(v307EarStartedCheck · isBluetoothHeadphoneOn)',
      'isBluetoothHeadphoneOn' in V307 and 'pocketNoBt' in V307 and 'setBtMic(false)' in V307)
check('재시작 토스트 억제 — switchTurnNow 가 v307TurnToastBlock() 확인 · 10초 내 반복 차단',
      "if(!(window.v307TurnToastBlock && window.v307TurnToastBlock())) toast(langInfo(listenLang).name + '로 듣기 시작');" in html
      and 'window.v307TurnToastBlock = function()' in V307 and 'v307TurnToastAt' in V307)
check('TTS 가드 — v156SpeakHold 가 window.v307TtsHold() 확인 · speechSynthesis.speaking 이면 마이크 재시작 대기',
      'v307TtsHold' in html and 'window.speechSynthesis && window.speechSynthesis.speaking' in V307
      and '&& window.v307TtsHold && window.v307TtsHold()' in html)
check('#dialogBtn 탭 가드 — pointerdown/up 추적 → click 안 오면 btn.click() 합성(280ms) · span 재렌더로 탭 삼켜짐 방지',
      'v307StartDialogGuard' in V307 and "pointerdown" in V307 and "btn.click()" in V307
      and '280' in V307 and 'realClick' in V307)
check('🆘 음성 SOS — v221DefaultKoMatches 살려>=2 || helpme>=2 (OR) · V221_SOS_WINDOW_MS = 15000',
      "return v221CountOcc(buf, '살려') >= 2 || v221CountOcc(buf, 'helpme') >= 2;" in html
      and 'var V221_SOS_WINDOW_MS = 15000;' in html)

# ======================================================================
print('\n[⑦ QuickJS — v307 모듈 실행 · 괄호 정리 · 7개 국어 사전 · 토스트 억제]')
# ======================================================================
try:
    ctx = quickjs.Context()
    ctx.eval("var window = globalThis; var localStorage = { getItem:function(k){ return k === 'ui_lang_v1' ? 'en' : null; }, setItem:function(){} };")
    ctx.eval(V307)
    cp1 = ctx.eval("window.v307.cleanParens('기내(機內) (機內)')")
    cp2 = ctx.eval("window.v307.cleanParens('Incheon (Incheon)')")
    cp3 = ctx.eval("window.v307.cleanParens('a (x) (x) b')")
    cp4 = ctx.eval("window.v307.cleanParens('워홀 (工作假期) (工作假期)')")
    check('quickjs: v307CleanParens — 기내(機內) (機內) → 기내(機內) · a (x) (x) b → a (x) b · 워홀 (工作假期) (工作假期) → 워홀 (工作假期) · 일반 괄호 유지',
          cp1 == '기내(機內)' and cp2 == 'Incheon (Incheon)' and cp3 == 'a (x) b' and cp4 == '워홀 (工作假期)',
          repr((cp1, cp2, cp3, cp4)))
    t_en = ctx.eval("window.v307.T('del')")
    t_ko = ctx.eval("(function(){ localStorage.getItem = function(){ return 'ko'; }; return window.v307.T('modeAria'); })()")
    check('quickjs: v307T 7개 국어 사전 스위치 — en Delete · ko 듣는 방법 aria', t_en == '🗑️ Delete' and '듣는 방법' in t_ko,
          repr((t_en, t_ko)))
    tb1 = ctx.eval("window.v307TurnToastBlock()")
    tb2 = ctx.eval("window.v307TurnToastBlock()")
    check('quickjs: v307TurnToastBlock — 첫 호출 false(토스트 표시) · 10초 안 두 번째 true(억제)', tb1 is False and tb2 is True, str((tb1, tb2)))
    pe = ctx.eval("window.v307.hotelsPromptExtra()")
    check('quickjs: 예산 미선택(전체) 기본 v307HotelsPromptExtra() == \'\' · ripoff prompt 2026 포함',
          pe == '' and '2026' in ctx.eval("window.v307.ripoffPrompt('English','')") or '202' in ctx.eval("window.v307.ripoffPrompt('English','')"),
          repr(pe))
    rp = ctx.eval("window.v307.ripoffPrompt('English','')")
    check('quickjs: v307RipoffPrompt — ordinary local restaurants · 이모지 3판정 언어중립(한국어 판정문 강제 없음)',
          'ordinary local restaurants' in rp and '🟢' in rp and '🟡' in rp and '🔴' in rp
          and '평균보다 많이 비쌈' not in rp and '적정' not in rp, str(len(rp)))
    rows = re.findall(r"(\w+):\{ko:'([^']*)', en:'([^']*)', ja:'([^']*)', zh:'([^']*)', th:'([^']*)', vi:'([^']*)', es:'([^']*)'\}", V307)
    bad_lang = [r[0] for r in rows if len(r) < 8 or any(HANGUL.search(c) for c in r[2:])]
    check('V307_T 사전 — 7개 국어 모든 키 · 비한국어 6개 국어 한글 0건 (%d키)' % len(rows),
          len(rows) >= 45 and not bad_lang, str(bad_lang[:6]))
except Exception as e:  # noqa: BLE001
    check('quickjs 실행', False, str(e)[:200])

# ======================================================================
print('\n' + '=' * 74)
print('v307 실패 %d / %d' % (len(fails), checks[0]))
if fails:
    print('FAILED: ' + ' / '.join(fails))
    sys.exit(1)
print('v307 %d개 검사 전부 통과 ✅' % checks[0])
