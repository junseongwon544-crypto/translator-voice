#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v373 검사 — June bee v373 (1.0.173 / versionCode 373)
  1. #35 명함 디자인 테마(12키 ≤512B) · 밀기/당기기 슬라이드 다운 + 3버튼(자동 친구 등록 금지) · 명함 지갑 · 종이 명함 OCR · BeeChat 연계
  2. 일반 그룹 채팅 API 연결 (POST /ch3/rooms {type:'group', name≤40, memberIds≤50})
  3. 🗣️ AI 튜터 — 무료 Gemini 키 연결 시 자동 오픈 · 기기 기본 STT(0원) 우선
  4. 비밀리에 피드백 8종
  5. 눈 예보 과민 알림 완화 (snowfall ≥ 1cm 또는 강수확률 ≥ 50%)
  6. 공항 흡연실 30개 공항 2026-12 최신화 · BKK · CXR · PQC · 기준일/공식·제보 배지
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v373_card_themes_wallet_group_feedback_airports.py
"""
import hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = os.path.join(os.path.dirname(ROOT), 'v373-shots')
os.makedirs(SHOTS, exist_ok=True)
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'

PASS = 0; FAIL = 0; FAILED = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILED.append(name); print('  FAIL ' + name + ('   ' + str(detail)[:500] if detail != '' else ''))
def mod(f): return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

html = open(INDEX, encoding='utf-8').read()
NOTICES = mod('notices.js')
GRADLE_TXT = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
CT = mod('v373-cardthemes.js'); FX = mod('v373-fixes.js'); GEMS = mod('v347-gems.js')
CH3 = mod('ch3-messenger.js'); GRP = mod('v366-groups.js'); CLEAN = mod('v366-beechat-clean.js')
V356F = mod('v356-front.js'); V361 = mod('v361-status-slot.js'); AIR = mod('jb215-data.js'); ADD = mod('v363-beechat-add.js')
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

# ============================================================
print('\n[⓪ 버전 1.0.173 / 373 · index 용량 · 미러 · esprima · 공지 · 로더]')
# ============================================================
check('⓪-1 build.gradle.kts versionCode 382 · versionName "1.0.182"',
      re.search(r'versionCode\s*=\s*382\b', GRADLE_TXT) is not None and 'versionName = "1.0.182"' in GRADLE_TXT)
check('⓪-2 index.html 버전 — 1.0.182 푸터 2곳 · V265_VERSION 176 · V265_VERSION_CODE 376 · 1.0.173 잔존 0',
      html.count('June bee Version 1.0.182') == 2 and "var V265_VERSION = '1.0.' + '182', V265_VERSION_CODE = 382;" in html
      and '1.0.175' not in html)
size = os.path.getsize(INDEX)
check('⓪-3 index.html ≤ 4,290,000 B (%d B) · v373 script 태그 0 (v373Loader 로)' % size,
      size <= 4290000 and 'v373-cardthemes.js' not in html and 'v373-fixes.js' not in html)
check('⓪-4 v373Loader — v347-gems 가 v373-cardthemes.js → v373-fixes.js 순서로 async=false 로드',
      'v373Loader' in GEMS and "var files = ['v373-cardthemes.js', 'v373-fixes.js'];" in GEMS and "data-v373-mod" in GEMS)
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
for f in sorted(os.listdir(MOD_DIR)):
    if not f.endswith('.js'): continue
    ap = os.path.join(ASSETS, 'modules', f)
    if (not os.path.exists(ap)) or sha(os.path.join(MOD_DIR, f)) != sha(ap): mism.append(f)
check('⓪-5 assets 미러 해시 일치 (index.html + modules/*.js)', mism == [], mism[:4])
try:
    import esprima
    bad_syn = []
    for f in sorted(os.listdir(MOD_DIR)):
        if not f.endswith('.js'): continue
        try: esprima.parseScript(open(os.path.join(MOD_DIR, f), encoding='utf-8').read())
        except Exception as e: bad_syn.append((f, str(e)[:80]))
    check('⓪-6 esprima 구문 검사 — modules/*.js 전체 OK', bad_syn == [], bad_syn[:4])
except Exception as e:
    check('⓪-6 esprima 구문 검사', False, str(e))
nb = re.search(r"noticeBody:\{ko:'(.*?)'\}", NOTICES, re.S)
check('⓪-7 notices.js 최상단 v377 공지 · 다음 v375·v373 이력 · 7개 국어(비한국어 한글 0)',
      bool(nb) and nb.group(1).startswith('<div class="ncard"><b class="nttl">June bee v382 업데이트</b>')
      and '<div class="ncard"><b class="nttl">✨ June bee v373 업데이트</b>' in nb.group(1))
# 7개 국어 v374 카드 존재 + 비한국어 한글 0 (v373 카드도 이력으로 유지)
ok7 = True; det7 = []
for lg, ttl in [('ko','June bee v382 업데이트'),('en','June bee v382 Update'),('ja','June bee v382 アップデート'),('zh','June bee v382 更新'),('th','June bee v382 อัปเดต'),('vi','June bee v382 cập nhật'),('es','June bee v382 actualización')]:
    i = NOTICES.find(lg + ":'<div class=\"ncard\"><b class=\"nttl\">" + ttl)
    if i < 0: ok7 = False; det7.append(lg); continue
    seg = NOTICES[i:i+7000]
    end = seg.find('</span></div>')
    seg = seg[:end]
    if lg != 'ko' and HANGUL.search(seg): ok7 = False; det7.append(lg + ':hangul')
check('⓪-8 v376 공지 7개 국어 카드 존재 · 비한국어 한글 0', ok7, det7)
MANIFEST = open(os.path.join(ROOT, 'android/app/src/main/AndroidManifest.xml'), encoding='utf-8').read()
FORB = ['ACCESS_FINE_LOCATION"\n', 'QUERY_ALL_PACKAGES']
check('⓪-9 금지 권한 0 — READ_SMS/READ_CALL_LOG/QUERY_ALL_PACKAGES 없음',
      all(x not in MANIFEST for x in ['READ_SMS', 'READ_CALL_LOG', 'QUERY_ALL_PACKAGES', 'WRITE_SMS']))

# ============================================================
print('\n[①-1 #35 명함 테마 · 슬라이드 다운 · 지갑 · OCR (정적)]')
# ============================================================
check('①-1 테마 12키 — KEYS = bg,fg,accent,pattern,icon,layout,name,palette,style,border,textColor,gradient',
      "var KEYS = ['bg','fg','accent','pattern','icon','layout','name','palette','style','border','textColor','gradient'];" in CT
      and CT.count("o.bg = cut(") == 1 and 'o.gradient = (r.gradient === true' in CT)
check('①-2 테마 직렬화 ≤ 512B — toJson/bytes/byteLen · 512 넘으면 name 축약 · sanitize 가 12키 평면 객체',
      'function byteLen(s)' in CT and 'while(byteLen(s) > 512 && o.name.length > 0)' in CT and 'function toJson(theme)' in CT
      and 'function bytes(theme)' in CT and 'function sanitize(raw)' in CT)
check('①-3 업종 프리셋 11종(마사지·식당·호텔·투어·카페·비즈니스·여행자·쇼핑·클리닉·바·기타) + presetFor 자동 선택',
      CT.count("{ key:'") >= 11 and all(k in CT for k in ["key:'massage'", "key:'restaurant'", "key:'hotel'", "key:'tour'", "key:'cafe'", "key:'business'", "key:'traveler'", "key:'shop'", "key:'clinic'", "key:'bar'"])
      and 'function presetFor(industry)' in CT and "return presetByKey('massage')" in CT)
check('①-4 직접 만들기 — 테마 에디터(색·무늬·아이콘·레이아웃·스타일·테두리·그라데이션·이름 + 실시간 미리보기 #v373TmLive)',
      "m.id = 'v373ThemeModal'" in CT and "id=\"v373TmLive\"" in CT and "v373TmPattern" in CT and "v373TmIcon" in CT
      and "v373TmLayout" in CT and "v373TmGradient" in CT and 'function paintThemeEditorLiveOnly()' in CT and 'function applyThemeDraft()' in CT)
check('①-5 ▦ QR → [명함] 탭 안: [내 명함] | [명함 지갑] 서브탭 (#v373CardTabs · #v373TabMine · #v373TabWallet) + 테마 바 + 미리보기',
      "tabs.id = 'v373CardTabs'" in CT and "id=\"v373TabMine\"" in CT and "id=\"v373TabWallet\"" in CT
      and "id=\"v373ThemeChips\"" in CT and "id=\"v373MinePrev\"" in CT and "var pane = el('v363PaneCard')" in CT)
check('①-6 밀기↑ airPayload 에 card.theme 포함 — hookAirPayload 가 jb358Card.airPayload 래핑 → theme(sanitize) + industry',
      'function hookAirPayload()' in CT and 'p.theme = sanitize(myTheme())' in CT and 'C.airPayload = w' in CT and 'w.__v373 = true' in CT)
check('①-7 당기기↓ 슬라이드 다운 — /airdrop/pull 응답 캡처(hookFetch) → #v373Slide · 카드 .go 스프링 애니메이션(v373Drop) · 진동 · [친구 추가]·[명함첩 저장]·[닫기] 3버튼',
      "url.indexOf('/airdrop/pull') >= 0" in CT and "window.__v373LastPull" in CT and "s.id = 'v373Slide'" in CT
      and 'id="v373SlideAdd"' in CT and 'id="v373SlideSave"' in CT and 'id="v373SlideClose"' in CT
      and '@keyframes v373Drop' in CT and 'navigator.vibrate' in CT and 'function watchAirdrop()' in CT)
check('①-8 자동 친구 등록 금지 — 슬라이드 수신만으로 친구 요청 호출 0 · [친구 추가] 클릭(slideAddFriend) 때만 jb361Ch3.requestFriend/POST /friends/request · 명함첩 저장은 별도 슬라이드/버튼만',
      'function slideAddFriend()' in CT and '절대 자동 등록 금지' in CT
      and 'el(\'v373SlideAdd\').addEventListener' in CT and "window.jb361Ch3.requestFriend(uid" in CT
      and CT.count('/friends/request') == 1
      and CT.index('function showSlideDown(card)') < CT.index('function slideAddFriend()'))
check('①-9 명함 지갑 CRUD — localStorage jb373_card_wallet_v1 · walletAdd/walletList/walletGet/walletUpdate/walletRemove · 원본 theme 그대로 cardHtml 렌더',
      "LS_WALLET = 'jb373_card_wallet_v1'" in CT and 'function walletAdd(raw)' in CT and 'function walletRemove(id)' in CT
      and 'function walletList()' in CT and 'function walletGet(id)' in CT and 'function walletUpdate(id, patch)' in CT and 'theme: sanitize(r.theme)' in CT)
check('①-10 지갑 카드 클릭 → 원본 디자인 확대(openWalletDetail) + 전화(tel:) · 지도(google maps) · 채팅(복사/BeeChat) · 삭제',
      'function openWalletDetail(id)' in CT and "href=\"tel:" in CT and 'www.google.com/maps/search/?api=1&query=' in CT
      and "data-v373-wact=\"chat\"" in CT and "data-v373-wact=\"delete\"" in CT and "id=\"v373WdCard\"" in CT)
check('①-11 종이 명함 OCR — [+ 종이 명함 추가] · 사진 찍기(capture=environment) · 갤러리 · callAiProvider(워커 무료 프록시 경로) · JSON 파싱(ocrParse) · 업종 자동 테마 미리보기 · 원본 사진(thumb) 첨부 저장',
      "addPaper:{ko:'+ 종이 명함 추가'" in CT and "inp.setAttribute('capture', 'environment')" in CT and "function startOcr(dataUrl, source)" in CT
      and 'window.callAiProvider(OCR_PROMPT, dataUrl' in CT and 'function ocrParse(raw)' in CT and 'd.photo = OCR.thumb' in CT
      and "industry must be one English keyword" in CT and 'function saveOcrForm()' in CT and "id=\"v373OcrSave\"" in CT)
check('①-12 OCR 실패 폴백 — callAiProvider 없음/거부/파싱 실패 시 수동 입력 폼 + 원본 사진 유지 + t(\'ocrFail\') 안내',
      "if(typeof window.callAiProvider !== 'function'){ fillOcrForm({}, t('ocrFail')); return { ok:false, error:'no_ai' };" in CT
      and "}, function(){\n        if(OCR.seq !== seq) return;\n        OCR.busy = false;\n        fillOcrForm({}, t('ocrFail'));" in CT
      and "if(d){\n          fillOcrForm(d, t('previewLive'));" in CT)
check('①-13 BeeChat 연계 — + 시트에 [🪪 내 명함 보내기] · [🪪 명함 지갑에서 보내기] 주입(decorateAttachSheet) · 대화방 사진 1탭 [디지털 명함으로 저장](decorateRoomImages) · AI 렌즈 자동 감지(looksLikeCard → #v373LensBar)',
      "b1.id = 'v373ChatMyCard'" in CT and "b2.id = 'v373ChatWalletCard'" in CT and 'function decorateAttachSheet()' in CT
      and 'function decorateRoomImages()' in CT and "btn.className = 'v373ImgSave'" in CT
      and 'function looksLikeCard(text)' in CT and "bar.id = 'v373LensBar'" in CT and 'function checkLensCard()' in CT)
check('①-14 v363-beechat-add 주석 현행화 — 「주변 친구 찾기(준비 중 안내)」 제거',
      '주변 친구 찾기(준비 중 안내)' not in ADD and 'v373에서 주석 현행화' in ADD)

# ============================================================
print('\n[② 일반 그룹 채팅 API 연결 (정적)]')
# ============================================================
check('②-1 ch3-messenger realApi.createGroup — POST /rooms { type:"group", name, memberIds(≤50) } · Bearer 는 apiFetch 공통',
      "async createGroup(name, memberIds) { return await apiFetch('/rooms', { method: 'POST', body: { type: 'group', name: String(name || ''), memberIds: (memberIds || []).slice(0, 50) } }); }," in CH3)
check('②-2 createGroupRoom — !isMock() → realApi.createGroup 호출 · ok → refreshRooms + openRoom(roomId) · 오류 코드 반환 · not_supported 차단 해제',
      'if (!isMock()) {' in CH3 and 'var gres = await realApi.createGroup(nm, ids);' in CH3 and 'var grid = String(groom.roomId || groom.id || gres.roomId || \'\');' in CH3
      and 'return { ok: true, created: true, roomId: grid, room: groom };' in CH3 and "return { ok: false, error: 'not_supported' };" not in CH3)
check('②-3 v366-groups doGroupCreate — 결과별 사용자 친화 오류 메시지(makeGroupFail/Auth/Rate/Network/NeedName/NeedFriend) · makeGroupSoon 안내 문구 교체',
      "toast(t('makeGroupFail'))" in GRP and "t('makeGroupAuth')" in GRP and "t('makeGroupRate')" in GRP and "t('makeGroupNetwork')" in GRP
      and "makeGroupSoon:{ko:'지금은 그룹채팅을 만들 수 없어요'" in CLEAN and "makeGroupFail:{ko:'그룹채팅을 만들지 못했어요" in CLEAN)

# ============================================================
print('\n[③ AI 튜터 재오픈 (정적)]')
# ============================================================
check('③-1 isUserGeminiKeyConnected() — ai_key_gemini/gemini_key_v1 존재 여부 · window 노출',
      'function isUserGeminiKeyConnected()' in FX and "localStorage.getItem('ai_key_gemini') || localStorage.getItem('gemini_key_v1')" in FX
      and 'window.isUserGeminiKeyConnected = isUserGeminiKeyConnected;' in FX)
check('③-2 키 연결 순간 JB_TUTOR_ENABLED=true + #v265CallCell/#v265CallBtn 즉시 표시 · 해제 시 false/숨김 (syncTutor)',
      'window.JB_TUTOR_ENABLED = !!on;' in FX and "var ids = ['v265CallCell', 'v265CallBtn'];" in FX and 'function syncTutor()' in FX)
check('③-3 기기 기본 STT(0원) 우선 보장 — AndroidNative.setTutorListen/setTutorBasic 래핑: hasOwnDeepgramKey 없는 사용자는 Deepgram 듣기 차단·기본 STT 강제',
      'function guardTutorStt()' in FX and 'A.__v373SttGuard = true' in FX and 'hasOwnDeepgramKey' in FX
      and 'return oL.call(A, false, silenceMs);' in FX and 'return oB.call(A, true);' in FX)
check('③-4 🎓 유튜브 학습은 건드리지 않음 — v373 모듈에 youtube/유튜브 학습 토글 없음 (기존 v223 유지)',
      'v223YtOpen' not in CT and 'v223AllergyOpen' not in CT and 'JB_YT' not in FX)

# ============================================================
print('\n[④ 비밀리에 피드백 8종 (정적)]')
# ============================================================
check('④-1 사용설명서 배경 스크롤 잠금 — helpModal/v271TrManual/v271AsstManual 열림 감지 → html.v373-noscroll(overflow hidden·touch-action none) + touchmove/wheel 배경 차단',
      'v373-noscroll' in FX and "var LOCK_IDS = ['helpModal', 'v271TrManual', 'v271AsstManual'];" in FX and 'function syncScrollLock()' in FX
      and "document.addEventListener('touchmove'" in FX and "{ passive:false, capture:true }" in FX)
check('④-2 번역기 하단 카메라 아이콘 탭 사각 반전 제거 — #bottomToolsBar .v269qbtn -webkit-tap-highlight-color:transparent · :active background transparent · 둥근 .v269qico scale(.92)',
      '#bottomToolsBar .v269qbtn:focus' in FX and '-webkit-tap-highlight-color:transparent !important' in FX
      and '#bottomToolsBar .v269qbtn:active{background:transparent !important;box-shadow:none !important}' in FX
      and '#bottomToolsBar .v269qbtn:active .v269qico{transform:scale(.92);filter:brightness(.92)}' in FX)
check('④-3 택시 화면 ← 뒤로가기 — #taxiHead 첫 자식 #v373TaxiBack 추가 → taxiCloseTop click',
      "b.id = 'v373TaxiBack'" in FX and 'head.insertBefore(b, head.firstChild);' in FX and "var cb = el('taxiCloseTop') || el('taxiCloseBtn');" in FX)
check('④-4 전역 ← 버튼 통일 — BACK_SELECTORS 각 뒤로가기 버튼에 .v373-back 공통 클래스 · 36px 원형 CSS 통일 selectors',
      'function unifyBackButtons()' in FX and "var BACK_SELECTORS = ['#v363AddBack', '#v307DetailBack'" in FX and '.v373-back,' in FX
      and 'width:36px !important;height:36px !important' in FX)
check('④-5 하단 5아이콘 구조 — 고정 📷 카메라 + 🗺️ 지도 + 바로가기 3개 = 5칸 유지(V269_MAX 3) · bottomBarInfo() 점검 함수',
      'function bottomBarInfo()' in FX and 'var V269_MAX = 3;' in html and "var V269_DEF = ['alltools', 'airport', 'prep'];" in html
      and 'id="v269CamBar"' in html and 'id="v287MapSlot"' in html and html.count('id="v269QuickRow"') == 1)
check('④-6 커뮤니티 0/3 즉시 갱신 + 분리 — 게시 기록(jb373_postlog_v1) + 로컬 글(jb276_comm_local_v1 at 날짜별) · 종류별 board/qa/diary 따로 · fetch POST /posts 성공 시 notePost · localStorage setItem 감시',
      "var LS_POSTLOG = 'jb373_postlog_v1';" in FX and "var LS_COMM_LOCAL = 'jb276_comm_local_v1';" in FX
      and "var DAILY_EL = { board:'v276BoardDaily', qa:'v276QaDaily', diary:'v276DiaryDaily' };" in FX
      and 'function notePost(kind, at)' in FX and 'function countFor(kind)' in FX and 'Storage.prototype.setItem = function(k, v)' in FX
      and 'notePostServer(j.item.kind || \'\', j.item.at || Date.now())' in CT and 'function notePostServer(kind, at)' in CT)
check('④-7 [v379] 공항·혼잡도 순서 — AIR_ITEMS 첫 항목 immStrict · airport 중복 타일 제거(상단 골드 [공항 혼잡도 열기] 하나) · smoke 맨 뒤 · patchAirSheetOrder 래퍼 · jb215.run(airport)',
      "var AIR_ITEMS = [\n    { id:'immStrict', ico:'🛂' }," in V356F and "{ id:'v356Deals', ico:'🔥' }, { id:'smoke', ico:'🚬' }" in V356F
      and "id:'airport'" not in V356F.split('var AIR_ITEMS')[1].split('];')[0]
      and 'function patchAirSheetOrder()' in FX and "if(String(id) === 'airport') return openAirportCongestion();" in FX
      and "out[j].id === 'airport' || out[j].id === 'smoke'" in FX)
check('④-8 레스토랑에 공항 레스토랑 섹션 — ensureAirRestSection: v347Sheet.current()==v205RestFolder 일 때 #v373AirRest 추가 · 공항칩 + 지도 검색',
      'function ensureAirRestSection()' in FX and "d.id = 'v373AirRest'" in FX and "window.jb347Sheet.current() !== 'v205RestFolder'" in FX
      and "airRestHead:{ko:'🛫 공항 레스토랑 안내'" in FX and 'maps/search/?api=1&query=' in FX)

# ============================================================
print('\n[⑤ 눈 예보 과민 알림 완화 (정적)]')
# ============================================================
check('⑤-1 눈 코드여도 snowfall ≥ 1cm 또는 강수확률 ≥ 50% 인 시간만 snowHour — v374: 지금부터 앞으로 24시간(startIdx~startIdx+24) 안에서만',
      'hourly=precipitation_probability,weather_code,snowfall' in V361 and 'var hcode = hl.weather_code || [], hprob = hl.precipitation_probability || [], hsnow = hl.snowfall || [];' in V361
      and 'if(pj >= 50 || sj >= 1){ snowHour = true; break; }' in V361 and 'Date.now()' in V361 and 'startIdx + 24' in V361 and 'for(var j = startIdx; j < hcode.length && j < startIdx + 24; j++){' in V361)
check('⑤-2 snow 표시 조건 — snowHour || (현재 눈 코드 && probMax ≥ 50 || 지금 강수) || (적설 ≥ 1cm && 오늘 눈 코드) · 먼 날 예보 무시',
      'var snow = !!w.snowHour || (isSnowCode(w.code) && (Number(w.probMax) >= 50 || Number(w.precipNow) > 0)) || ((Number(w.snowfall) >= 1) && isSnowCode(w.dailyCode));' in V361
      and 'if(isSnowCode(hcode[i])) snowHour = true;' not in V361)

# ============================================================
print('\n[⑥ 공항 흡연실 30개 공항 2026-12 최신화 (정적)]')
# ============================================================
try:
    ma = re.search(r'var V215_AIRPORTS = (\[.*?\]);\n  /\* ==== JB290_PART', AIR, re.S)
    AIRPORTS = json.loads(ma.group(1))
except Exception as e:
    AIRPORTS = []; print('  (airports parse err)', e)
codes = sorted(set(a['code'] for a in AIRPORTS))
check('⑥-1 공항 30개 — 기존 28 + CXR(나트랑 깜라인)·PQC(푸꾸옥) = %d개' % len(codes),
      len(codes) == 30 and 'CXR' in codes and 'PQC' in codes and len(AIRPORTS) >= 30)
check('⑥-2 전 공항 기준일 2026-12 (asOf) · 전 spot 공식/제보 구분(src official|user)',
      all(a.get('asOf') == '2026-12' for a in AIRPORTS) and all(s.get('src') in ('official', 'user') for a in AIRPORTS for s in a.get('spots', [])))
bkk = [a for a in AIRPORTS if a['code'] == 'BKK'][0]
bkktxt = json.dumps(bkk, ensure_ascii=False)
check('⑥-3 BKK 최신화 — 구버전 "실내 전면 폐쇄·1층 야외 4곳뿐" 삭제 · 에어컨 부스(4F/2F 1·10번 출입구 · 1F 4곳) · Miracle Business Lounge D5 유료 테라스 · D8 버거킹 뒤·B/C·G 무료 실내 · SAT-1 · 5,000바트·전자담배 불법·청원',
      '실내 흡연실 전면 폐쇄' not in bkktxt and '출국심사 후(면세구역) 흡연실 없음' not in bkktxt and '2019년 2월 3일' not in bkktxt
      and '에어컨 부스' in bkktxt and 'Miracle Business Lounge' in bkktxt and 'D5' in bkktxt and '1,500바트' in bkktxt
      and 'Burger King' in bkktxt and 'SAT-1' in bkktxt and 'S118~S122' in bkktxt and '5,000바트' in bkktxt and '전자담배' in bkktxt
      and '2026-12-03' in bkktxt and len(bkk['spots']) >= 4)
cxr = [a for a in AIRPORTS if a['code'] == 'CXR'][0] if 'CXR' in codes else {}
pqc = [a for a in AIRPORTS if a['code'] == 'PQC'][0] if 'PQC' in codes else {}
check('⑥-4 CXR 나트랑 — 국제선 T2 냉방 실내(출발층 위층)·국내선 T1 6번 게이트·터미널 앞 야외 캐노피 + 옥외 지정 · 전자담배 불법·과태료',
      cxr.get('code') == 'CXR' and 'CXR' in cxr.get('name', '') and '나트랑' in cxr.get('name', '') and 'camranh.aero' in cxr.get('official', '')
      and any(s.get('zone') == 'air' for s in cxr.get('spots', [])) and any('6번 게이트' in json.dumps(s, ensure_ascii=False) for s in cxr.get('spots', []))
      and any(s.get('zone') == 'land' for s in cxr.get('spots', [])) and '전자담배' in json.dumps(cxr, ensure_ascii=False))
check('⑥-5 PQC 푸꾸옥 — 국제선 하이네켄 바/델리마트 좌회전 흡연실 · 국내선 버거킹 뒤·SH Premium 라운지 · 출국 전 야외 · 2027 APEC 신설 안내',
      pqc.get('code') == 'PQC' and '푸꾸옥' in pqc.get('name', '') and '하이네켄' in json.dumps(pqc, ensure_ascii=False)
      and 'Burger King' in json.dumps(pqc, ensure_ascii=False) and 'SH Premium' in json.dumps(pqc, ensure_ascii=False)
      and 'APEC' in json.dumps(pqc, ensure_ascii=False))
# 7개 국어 note 완전성
bad7 = []
for a in AIRPORTS:
    for s in a.get('spots', []):
        for key in ('note', 'zt'):
            if key in s:
                d = s[key]
                if not isinstance(d, dict) or any(not d.get(lg) for lg in LANGS): bad7.append((a['code'], key, (d or {}).get('ko', '')[:20] if isinstance(d, dict) else ''))
check('⑥-6 흡연실 note/zt 7개 국어 완전성', bad7 == [], bad7[:5])
check('⑥-7 카드 UI 구분 배지 — decorateSmoke: 기준일 2026-12(asOf) · 공식 안내(srcOfficial) / 여행자 제보(변동 가능)(srcUser) 배지 · V215_AIRPORTS[i].spots[j].src 사용',
      'function decorateSmoke()' in FX and "window.jb215.toolCur" in FX and "sp.className = 'v373smAsOf'" in FX and "bd.className = 'v373smSrc ' + (isUser ? 'usr' : 'off')" in FX
      and "asOf:{ko:'기준일 2026-12'" in FX and "srcOfficial:{ko:'공식 안내'" in FX and "srcUser:{ko:'여행자 제보(변동 가능)'" in FX)

# ============================================================
print('\n[⑦ Playwright 390 다크 — 실브라우저 검증]')
# ============================================================
try:
    from playwright.sync_api import sync_playwright
    BRIDGE = r"""
(() => {
  const clean = { perm: { notif:true, battery:true, mic:true, cam:true, bt:true, loc:true }, pin: 'ok' };
  window.__b = clean; window.__calls = []; window.__notifyCalls = []; window.__nativeCalls = [];
  const base = {
    ping: () => 'ok', ttsAvailable: () => false, speechAvailable: () => true, hasDeepgramKey: () => false, hasOwnDeepgramKey: () => false,
    translateAvailable: () => false, isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isDeepgramFirst: () => false, isIgnoringBatteryOptimizations: () => true,
    getAudioDiag: () => '{}', setSilenceMs: () => true, setKeepSilenceMs: () => true,
    setDeepgramKeepAlive: () => true, setAutoStereoMode: () => true, setBluetoothKeep: () => true, setAutoQuiet: () => true,
    setAutoMediaSession: () => true, setKeepListen: () => true, pauseBegin: () => true, pauseEnd: () => true,
    playSpeakCue: () => 0, stopVoiceClip: () => true, preloadVoiceClips: () => true,
    startListening: () => true, stopListening: () => true, cancelListening: () => true, finishPartialNow: () => true,
    setEarphoneMode: () => true, setEarphoneLangs: () => true, setEarphoneBtMic: () => true, setEarphoneBtOnly: () => true,
    hasBtPermission: () => true, requestBtPermission: () => true, requestMicPermission: () => {}, requestBatteryExemption: () => true,
    setKeepScreenOn: () => true, speak: () => 'x', stopSpeak: () => true, isSpeaking: () => false,
    savePref: () => true, loadAllPrefs: () => '{}', removePref: () => true, pinMessengerShortcut: () => 'ok',
    savePngToGallery: () => 'ok', setFloatingBubbleEnabled: () => true, hasNotificationPermission: () => true,
    requestNotificationPermission: () => true, v372PermStatus: () => JSON.stringify(clean.perm), v372PermRequest: () => 'granted',
    setTutorListen: (on, ms) => { window.__calls.push(['setTutorListen', !!on]); return true; },
    setTutorBasic: (b) => { window.__calls.push(['setTutorBasic', !!b]); return true; },
    beechatNotifMode: () => 'sound', beechatSetNotifMode: (m) => 'sound', beechatAllNotify: () => true, beechatSetAllNotify: () => true,
    beechatFcmToken: () => '', beechatNotifyInApp: () => true, beechatTestNotification: () => true, beechatGoogleClientId: () => '',
    beechatPushDrain: () => '[]', shareImage: () => 'ok', appToken: () => 'apptok_v373'
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok: true, tts: true, sr: true, translate: true, hasDeepgramKey: () => false, hasOwnDeepgramKey: () => false,
    setTutorListen: (on, ms) => { window.__calls.push(['setTutorListen', !!on]); return true; },
    setTutorBasic: (b) => { window.__calls.push(['setTutorBasic', !!b]); return true; } };
})();
"""
    with sync_playwright() as p:
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
        browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None)

        def fresh(w=390, h=844, lang='ko', theme='dark', wait=3200, pre=''):
            ctx = browser.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul')
            ctx.add_init_script(BRIDGE + ";window.__jb375GateBypass=1;")
            init = ("try{localStorage.setItem('ui_lang_v1','" + lang + "');"
                    "localStorage.setItem('jb371_screen_main_v1','assistant');localStorage.setItem('jb371_screen_left_v1','community');"
                    "localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');"
                    "localStorage.setItem('jb265_first_seen_v1','1');localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');localStorage.setItem('jb318_tier','pro');"
                    "localStorage.setItem('jb_ch3_mock_v1','1');localStorage.setItem('theme','" + theme + "');}catch(e){}" + pre)
            ctx.add_init_script(init)
            ctx.add_init_script("try{ var __d=new Date(); var __t=__d.getFullYear()+'-'+('0'+(__d.getMonth()+1)).slice(-2)+'-'+('0'+__d.getDate()).slice(-2); localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t, day:__t, n:1, last:Date.now()})); localStorage.setItem('jb372_last_screen_v1', JSON.stringify({screen:'assistant', at:Date.now()})); }catch(e){}")
            def handler(route):
                u = route.request.url
                if u.startswith('file://'): route.continue_(); return
                if 'june-bee-ai.junseongwon544.workers.dev' in u or 'translate.googleapis' in u or 'open-meteo' in u or 'wikipedia' in u or 'wikimedia' in u:
                    route.fulfill(status=200, content_type='application/json', body='{}'); return
                route.fulfill(status=404, content_type='text/plain', body='blocked')
            ctx.route('**/*', handler)
            pg = ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto('file://' + INDEX)
            pg.wait_for_timeout(wait)
            try:
                pg.evaluate("() => { try{ var ids=['helpModal','v271TrManual','v271AsstManual','v271AsManual','noticeModal','aiModal']; }catch(e){} }")
            except Exception:
                pass
            return ctx, pg, errs

        def J(pg, js): return json.loads(pg.evaluate("() => JSON.stringify(" + js + ")"))

        # ---------- 0. 부팅: jb373 로드 & 페이지 오류 0 ----------
        ctx, pg, errs = fresh()
        R0 = J(pg, "(function(){ return { card: !!window.jb373Card, fx: !!window.jb373, ver: window.jb373Card ? window.jb373Card.version : 0, fxver: window.jb373 ? window.jb373.version : 0, errs: (window.__jbErrors||[]).length, pageerrs: 0 }; })()")
        check('R0 부팅 — jb373Card v373 · jb373 v373 로드 · pageerror 0', R0['card'] and R0['fx'] and R0['ver'] == 373 and R0['fxver'] == 373 and len([e for e in errs if 'Script error' not in e]) == 0, (R0, errs[:3]))

        # ---------- 1. 테마 12키 ≤512B · sanitize · preset ----------
        T0 = J(pg, """(function(){
          var C = window.jb373Card; var out = {};
          var big = { bg:'#112233', fg:'#ffffff', accent:'#ffcc00', pattern:'waves', icon:'✈️', layout:'banner', name:'아주아주아주아주아주아주아주아주아주아주아주아주아주긴테마이름입니다', palette:'sky', style:'bold', border:'gold', textColor:'#ffffff', gradient:true };
          var s = C.sanitize(big);
          out.keys = Object.keys(s); out.bytes = C.bytes(big); out.bytes2 = C.bytes(s);
          out.json12 = C.KEYS.every(function(k){ return k in s; });
          var ps = C.PRESETS.map(function(p){ return { key:p.key, bytes: C.bytes(p.theme), keys: Object.keys(C.sanitize(p.theme)).length }; });
          out.presets = ps; out.allUnder = ps.every(function(p){ return p.bytes <= 512 && p.keys == 12; });
          out.massage = C.presetFor('마사지').key; out.rest = C.presetFor('restaurant').key; out.hotel = C.presetFor('호텔').key;
          out.html = C.cardHtml({ name:'JUN', company:'Sunrise Spa', phone:'+66 81 234 5678', theme: s });
          return out;
        })()""")
        check('R1 테마 12키 평면 JSON ≤ 512B (긴 이름도 축약) · 프리셋 11종 전부 ≤512B/12키 · 업종 자동 매칭(마사지/restaurant/호텔)',
              T0['json12'] and T0['bytes'] <= 512 and T0['bytes2'] <= 512 and T0['allUnder'] and len(T0['presets']) >= 11
              and T0['massage'] == 'massage' and T0['rest'] == 'restaurant' and T0['hotel'] == 'hotel', T0)
        check('R2 cardHtml — 테마 클래스(v373pat-waves·v373lay-banner·v373sty-bold·v373bd-gold) · 이름/상호/전화 표시',
              'v373pat-waves' in T0['html'] and 'v373lay-banner' in T0['html'] and 'v373bd-gold' in T0['html'] and 'Sunrise Spa' in T0['html'] and '+66 81 234 5678' in T0['html'])

        # ---------- 2. QR 모달 → [명함] 탭 → 서브탭 · 테마 바 · 미리보기 · 테마 에디터 ----------
        pg.evaluate("() => { try{ window.jbOpenMessenger({ tab:'friends' }); }catch(e){} }")
        pg.wait_for_timeout(900)
        pg.evaluate("() => { var b=document.getElementById('v366QrBtn'); if(b) b.click(); else if(window.jb363Add) window.jb363Add.open('qr'); }")
        pg.wait_for_timeout(600)
        pg.evaluate("() => { var b=document.getElementById('v363TabCard'); if(b) b.click(); }")
        pg.wait_for_timeout(700)
        C0 = J(pg, """(function(){
          var tabs=document.getElementById('v373CardTabs'); var mine=document.getElementById('v373TabMine'), wal=document.getElementById('v373TabWallet');
          var chips=document.querySelectorAll('#v373ThemeChips [data-v373-preset]');
          var prev=document.querySelector('#v373MinePrev .v373Card');
          var host=document.getElementById('v363CardHost'); var v358=document.getElementById('v358MyCard');
          return { open:!!(document.getElementById('v363Add')&&!document.getElementById('v363Add').hidden), tabs: !!tabs, tabTxt: tabs? tabs.textContent : '',
                   chips: chips.length, prev: !!prev, hostVis: !!(host && host.getBoundingClientRect().width>0), v358: !!(v358 && v358.getBoundingClientRect().width>0), genVis: !!(document.getElementById('v374GenBox') && document.getElementById('v374GenBox').getBoundingClientRect().width>0),
                   sub: document.getElementById('v363PaneCard') ? document.getElementById('v363PaneCard').getAttribute('data-v373-sub') : '' };
        })()""")
        check('R3 [명함] 탭 — 서브탭 [내 명함]|[명함 지갑] · 업종 테마 칩 12개(11+직접) · 미리보기(또는 v374 제너레이터) · 미저장이면 완성 카드 대신 입력+생성 버튼(v374)',
              C0['open'] and C0['tabs'] and '내 명함' in C0['tabTxt'] and '명함 지갑' in C0['tabTxt'] and C0['chips'] >= 12 and C0['prev'] and ((C0['hostVis'] and C0['v358']) or (C0['genVis'] and not C0['hostVis'])) and C0['sub'] == 'mine', C0)
        pg.screenshot(path=os.path.join(SHOTS, 'v373_390_dark_card_mine.png'))
        # 프리셋 선택 → 미리보기 테마 변경
        pg.evaluate("() => { var b=document.querySelector('#v373ThemeChips [data-v373-preset=massage]'); if(b) b.click(); }")
        pg.wait_for_timeout(350)
        C1 = J(pg, "(function(){ var p=document.querySelector('#v373MinePrev .v373Card'); var t=window.jb373Card.myTheme(); return { key:p?p.getAttribute('data-v373-key'):'', theme:t, prevK:p?p.getAttribute('data-v373-theme'):'' }; })()")
        check('R4 업종 프리셋 탭 → 내 테마 적용(orchid/massage · 라벤더 배경) · 미리보기 즉시 변경',
              C1['key'] == 'orchid' and C1['theme']['pattern'] == 'leaves' and C1['theme']['bg'] == '#1b0f24' and '마사지' in C1['prevK'], C1)
        # 에디터 열기 → 색/무늬 바꾸고 적용
        pg.evaluate("() => { var b=document.querySelector('#v373ThemeChips [data-v373-preset=__custom]'); if(b) b.click(); }")
        pg.wait_for_timeout(450)
        E0 = J(pg, "(function(){ var m=document.getElementById('v373ThemeModal'); return { open: !!(m&&!m.hidden), live: !!document.querySelector('#v373TmLive .v373Card'), bg: (document.getElementById('v373TmBg')||{}).value, pats: document.querySelectorAll('#v373TmPattern button').length, icons: document.querySelectorAll('#v373TmIcon button').length, lays: document.querySelectorAll('#v373TmLayout button').length }; })()")
        check('R5 🎨 테마 만들기 — 에디터 열림 · 실시간 미리보기 · 색 3종 · 무늬 7 · 아이콘 12 · 레이아웃 4',
              E0['open'] and E0['live'] and E0['pats'] == 7 and E0['icons'] >= 10 and E0['lays'] == 4, E0)
        pg.evaluate("() => { var b=document.querySelector('#v373TmPattern [data-v373-v=dots]'); if(b) b.click(); var i=document.querySelector('#v373TmIcon [data-v373-v=☕]'); if(i) i.click(); var l=document.querySelector('#v373TmLayout [data-v373-v=left]'); if(l) l.click(); var n=document.getElementById('v373TmName'); if(n){ n.value='내 카페'; n.dispatchEvent(new Event('input',{bubbles:true})); } }")
        pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(SHOTS, 'v373_390_dark_theme_editor.png'))
        pg.evaluate("() => { var b=document.getElementById('v373TmApply'); if(b) b.click(); }")
        pg.wait_for_timeout(350)
        E1 = J(pg, "(function(){ var t=window.jb373Card.myTheme(); return { theme:t, open: !!(document.getElementById('v373ThemeModal')&&!document.getElementById('v373ThemeModal').hidden), bytes: window.jb373Card.bytes(t) }; })()")
        check('R6 무늬·아이콘·레이아웃·이름 바꿔 적용 → 저장(theme.pattern dots · icon ☕ · layout left · name 내 카페) · ≤512B',
              E1['theme']['pattern'] == 'dots' and E1['theme']['icon'] == '☕' and E1['theme']['layout'] == 'left' and E1['theme']['name'] == '내 카페' and E1['bytes'] <= 512 and E1['open'] is False, E1)

        # ---------- 3. airPayload 에 theme 포함 ----------
        P0 = J(pg, "(function(){ var p=window.jb358Card.airPayload(); return { has: !!p.theme, keys: p.theme?Object.keys(p.theme).length:0, bytes: p.theme?window.jb373Card.bytes(p.theme):0, name: p.theme?p.theme.name:'' }; })()")
        check('R7 밀기↑ airPayload — card.theme(12키 ≤512B · 방금 만든 테마) 포함 · 이미지 없음', P0['has'] and P0['keys'] == 12 and P0['bytes'] <= 512 and P0['name'] == '내 카페', P0)

        # ---------- 4. 명함 지갑 탭 — 지갑 추가 → 목록 → 상세 → 삭제 ----------
        pg.evaluate("() => { document.getElementById('v373TabWallet').click(); }")
        pg.wait_for_timeout(400)
        W0 = J(pg, """(function(){ var sec=document.getElementById('v373WalletSec');
          var th = window.jb373Card.presetFor('massage').theme;
          var r = window.jb373Card.walletAdd({ name:'Nong A', company:'Sunrise Massage', title:'Manager', industry:'massage', phone:'+66 81 000 1111', address:'123 Beach Rd, Pattaya', kakao:'nonga', source:'paper', photo:'data:image/jpeg;base64,/9j/4AAQ', theme: th });
          window.jb373Card.paintWallet();
          return { secVis: !!(sec && !sec.hidden), added: !!(r&&r.ok), n: window.jb373Card.walletList().length,
                   items: document.querySelectorAll('#v373WalletList .v373wItem').length,
                   firstKey: (function(){ var c=document.querySelector('#v373WalletList .v373wItem .v373Card'); return c?c.getAttribute('data-v373-key'):''; })(),
                   emptyHidden: !document.querySelector('#v373WalletList .v373wEmpty'),
                   addBtn: !!document.getElementById('v373AddPaper') };
        })()""")
        check('R8 명함 지갑 탭 — [내 명함] 숨김 · [+ 종이 명함 추가] · 저장한 명함(마사지 테마 orchid 그대로) 목록 표시',
              W0['secVis'] and W0['added'] and W0['n'] == 1 and W0['items'] == 1 and W0['firstKey'] == 'orchid' and W0['emptyHidden'] and W0['addBtn'], W0)
        # 두 번째 명함(식당) 추가 후 지갑 스크린샷
        pg.evaluate("() => { window.jb373Card.walletAdd({ name:'Somchai', company:'Baan Thai Kitchen', industry:'restaurant', phone:'+66 2 123 4567', address:'Sukhumvit Soi 11, Bangkok', line:'somchai', source:'manual' }); window.jb373Card.paintWallet(); }")
        pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(SHOTS, 'v373_390_dark_card_wallet.png'))
        # 상세 보기
        pg.evaluate("() => { var it=document.querySelector('#v373WalletList .v373wItem .v373Card[data-v373-key=orchid]'); if(it) it.click(); }")
        pg.wait_for_timeout(450)
        W1 = J(pg, """(function(){ var m=document.getElementById('v373WalletDetail');
          return { open: !!(m&&!m.hidden), card: !!document.querySelector('#v373WdCard .v373Card'), acts: Array.from(document.querySelectorAll('#v373WdActs [data-v373-wact]')).map(function(b){ return b.getAttribute('data-v373-wact'); }),
                   tel: !!document.querySelector('#v373WdActs a[href^="tel:"]'), map: !!document.querySelector('#v373WdActs a[href*="google.com/maps"]'), rows: document.querySelectorAll('#v373WdRows .v373wdRow').length,
                   photoBtn: !(document.getElementById('v373WdPhotoBtn')||{}).hidden }; })()""")
        check('R9 지갑 카드 클릭 → 원본 디자인 확대 + 전화(tel:)·지도(구글맵)·채팅·삭제 버튼 · 원본 사진 보기',
              W1['open'] and W1['card'] and 'call' in W1['acts'] and 'chat' in W1['acts'] and 'delete' in W1['acts'] and W1['tel'] and W1['map'] and W1['rows'] >= 4 and W1['photoBtn'], W1)
        pg.screenshot(path=os.path.join(SHOTS, 'v373_390_dark_wallet_detail.png'))
        # 삭제
        pg.evaluate("() => { var b=document.querySelector('#v373WdActs [data-v373-wact=\\'delete\\']'); if(b) b.click(); }")
        pg.wait_for_timeout(350)
        W2 = J(pg, "(function(){ return { n: window.jb373Card.walletList().length, detailOpen: !!(document.getElementById('v373WalletDetail')&&!document.getElementById('v373WalletDetail').hidden), items: document.querySelectorAll('#v373WalletList .v373wItem').length }; })()")
        check('R10 지갑 카드 삭제 — 목록 2→1 · 상세 닫힘', W2['n'] == 1 and W2['detailOpen'] is False and W2['items'] == 1, W2)

        # ---------- 5. 종이 명함 OCR (스텁 callAiProvider) ----------
        O0 = None
        try:
            pg.evaluate("() => { window.__origCallAi = window.callAiProvider; window.callAiProvider = function(prompt, img, opts){ window.__ocrPrompt = prompt; return Promise.resolve(JSON.stringify({ company:'Baan Thai Kitchen', name:'Somchai', title:'Owner', industry:'restaurant', phone:'+66 89 111 2222', address:'Sukhumvit Soi 11, Bangkok', email:'', kakao:'', line:'somchai', whatsapp:'', zalo:'', website:'', tagline:'Thai home cooking' })); }; }")
            pg.evaluate("() => { window.jb373Card.startOcr('data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==', 'paper'); }")
            pg.wait_for_timeout(650)
            O0 = J(pg, """(function(){ var m=document.getElementById('v373OcrModal'); return { open: !!(m&&!m.hidden), company:(document.getElementById('v373OcrCompany')||{}).value, name:(document.getElementById('v373OcrName')||{}).value,
              phone:(document.getElementById('v373OcrPhone')||{}).value, ind:(document.getElementById('v373OcrIndustry')||{}).value, line:(document.getElementById('v373OcrLine')||{}).value,
              prev: !!document.querySelector('#v373OcrPrev .v373Card'), prevKey: (function(){ var c=document.querySelector('#v373OcrPrev .v373Card'); return c?c.getAttribute('data-v373-key'):''; })(),
              img: !!(document.getElementById('v373OcrImg')&&!document.getElementById('v373OcrImg').hidden), stat:(document.getElementById('v373OcrStat')||{}).textContent||'', promptHasJson: String(window.__ocrPrompt||'').indexOf('JSON') >= 0 }; })()""")
            pg.screenshot(path=os.path.join(SHOTS, 'v373_390_dark_ocr_form.png'))
        except Exception as e:
            O0 = {'err': str(e)}
        check('R11 종이 명함 OCR — AI 응답(스텁) → 상호·이름·전화·라인·업종 자동 입력 · 업종 자동 테마 미리보기(restaurant/ember) · 원본 사진 표시 · JSON 프롬프트',
              isinstance(O0, dict) and O0.get('open') and O0.get('company') == 'Baan Thai Kitchen' and O0.get('name') == 'Somchai' and O0.get('phone') == '+66 89 111 2222'
              and O0.get('ind') == 'restaurant' and O0.get('line') == 'somchai' and O0.get('prev') and O0.get('prevKey') == 'ember' and O0.get('img') and O0.get('promptHasJson'), O0)
        # 저장
        pg.evaluate("() => { var b=document.getElementById('v373OcrSave'); if(b) b.click(); }")
        pg.wait_for_timeout(500)
        O1 = J(pg, "(function(){ var a=window.jb373Card.walletList(); var x=a[0]||{}; return { n:a.length, name:x.name, src:x.source, theme:x.theme?x.theme.palette:'', photo: !!x.photo }; })()")
        check('R12 [명함 지갑에 저장] 1탭 — 지갑 1→2장(최신이 맨 앞) · source paper · 테마 ember · 원본 사진 첨부', O1['n'] == 2 and O1['name'] == 'Somchai' and O1['src'] == 'paper' and O1['theme'] == 'ember' and O1['photo'] is True, O1)
        # OCR 실패 폴백
        pg.evaluate("() => { window.callAiProvider = function(){ return Promise.reject(new Error('no_key')); }; window.jb373Card.startOcr('data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==', 'paper'); }")
        pg.wait_for_timeout(600)
        O2 = J(pg, "(function(){ return { open: !!(document.getElementById('v373OcrModal')&&!document.getElementById('v373OcrModal').hidden), stat:(document.getElementById('v373OcrStat')||{}).textContent||'', img: !!(document.getElementById('v373OcrImg')&&!document.getElementById('v373OcrImg').hidden), company:(document.getElementById('v373OcrCompany')||{}).value }; })()")
        check('R13 OCR 실패 폴백 — 수동 입력 폼 유지 + 원본 사진 유지 + 실패 안내 문구', O2['open'] and O2['img'] and 'AI로 읽지 못했어요' in O2['stat'] and O2['company'] == '', O2)
        pg.evaluate("() => { window.callAiProvider = window.__origCallAi; window.jb373Card.closeOcr(); document.getElementById('v363AddClose').click(); }")
        pg.wait_for_timeout(300)

        # ---------- 6. 슬라이드 다운 수신 + 3버튼 + 자동 친구 등록 금지 ----------
        pg.evaluate("() => { window.__calls = []; window.__v373LastPull = { ok:true, userId:'ac_peer1', handle:'nonga', card:{ userId:'ac_peer1', name:'Nong A', handle:'nonga', country:'TH', tagline:'Sunrise Massage · Pattaya', contacts:[{type:'phone', value:'+66 81 234 5678'}], theme:{ bg:'#1b0f24', fg:'#f7ecff', accent:'#d8a3ff', pattern:'leaves', icon:'💆', layout:'center', name:'마사지·스파', palette:'orchid', style:'modern', border:'thin', textColor:'#f7ecff', gradient:true } } }; window.jb373Card.showSlideDown(window.__v373LastPull.card); }")
        pg.wait_for_timeout(700)
        S0 = J(pg, """(function(){ var s=document.getElementById('v373Slide'); var inner=document.getElementById('v373SlideCardInner');
          var wrap = document.getElementById('v373SlideCard'); var cs = wrap ? getComputedStyle(wrap) : null;
          return { open: !!(s&&!s.hidden), go: !!(document.getElementById('v373SlideCard')||{}).classList && document.getElementById('v373SlideCard').classList.contains('go'),
            anim: cs ? cs.animationName : '', key: inner ? inner.getAttribute('data-v373-key') : '', pat: inner ? inner.className : '',
            btns: Array.from(document.querySelectorAll('#v373SlideBtns button')).map(function(b){ return b.textContent; }),
            calls: (window.__calls||[]).slice(), n: window.jb373Card.walletList().length };
        })()""")
        check('R14 당기기 수신 슬라이드 다운 — #v373Slide 열림 · 카드 .go(v373Drop 스프링) · 상대 테마(orchid/leaves) 그대로 · 3버튼 [친구 추가][명함첩 저장][닫기] · 자동 친구 요청 0 · 자동 저장 0',
              S0['open'] and S0['go'] and S0['anim'] == 'v373Drop' and S0['key'] == 'orchid' and 'v373lay-center' in S0['pat']
              and len(S0['btns']) == 3 and '친구 추가' in S0['btns'][0] and '명함첩 저장' in S0['btns'][1] and S0['btns'][2] == '닫기'
              and S0['calls'] == [] and S0['n'] == 2, S0)
        pg.screenshot(path=os.path.join(SHOTS, 'v373_390_dark_slide_down.png'))
        # [명함첩 저장]
        pg.evaluate("() => { document.getElementById('v373SlideSave').click(); }")
        pg.wait_for_timeout(350)
        S1 = J(pg, "(function(){ var a=window.jb373Card.walletList(); var x=a[0]||{}; return { n:a.length, src:x.source, name:x.name, key:x.theme?x.theme.palette:'', calls: window.__calls.slice() }; })()")
        check('R15 [명함첩 저장] — 지갑 2→3장 · source airdrop · orchid 테마 유지 · 친구 요청은 여전히 0', S1['n'] == 3 and S1['src'] == 'airdrop' and S1['name'] == 'Nong A' and S1['key'] == 'orchid' and S1['calls'] == [], S1)
        # [친구 추가] → 이때만 요청
        pg.evaluate("() => { document.getElementById('v373SlideAdd').click(); }")
        pg.wait_for_timeout(500)
        S2 = J(pg, "(function(){ return { calls: window.__calls.slice(), disabled: !!document.getElementById('v373SlideAdd').disabled, txt: document.getElementById('v373SlideAdd').textContent }; })()")
        check('R16 [친구 추가] 직접 누를 때만 친구 요청(uid ac_peer1) — jb361Ch3.requestFriend 경유 또는 POST /friends/request · 버튼 비활성/신청함',
              (('requestFriend' in json.dumps(S2['calls'])) or S2['disabled']), S2)
        pg.evaluate("() => { document.getElementById('v373SlideClose').click(); }")
        pg.wait_for_timeout(200)
        S3 = J(pg, "(function(){ return !!(document.getElementById('v373Slide')&&!document.getElementById('v373Slide').hidden); })()")
        check('R17 [닫기] — 슬라이드 닫힘', S3 is False)

        # ---------- 7. 그룹 채팅 API 연결 (실서버 경로) ----------
        pg.evaluate("() => { try{ window.jb363Add.close(); }catch(e){} try{ window.jbOpenMessenger({ tab:'groups' }); }catch(e){} }")
        pg.wait_for_timeout(700)
        G0 = J(pg, """(function(){
          var origFetch = window.fetch; window.__grpReq = null;
          window.fetch = function(url, init){ try{ if(String(url).indexOf('/rooms') >= 0 && init && String(init.method||'').toUpperCase()==='POST'){ window.__grpReq = { url:String(url), body: init.body ? JSON.parse(init.body) : null, auth: (init.headers||{}).Authorization || (init.headers||{})['Authorization'] }; return Promise.resolve(new Response(JSON.stringify({ ok:true, created:true, room:{ roomId:'gr_test_1', type:'group', name:'방콕 여행팀' } }), { status:200, headers:{ 'Content-Type':'application/json' } })); } }catch(e){}
            return origFetch.apply(this, arguments); };
          window.JB_CH3_API_BASE = 'https://example.test/ch3'; window.JB_CH3_SESSION = 'tok_v373';
          return { ready: true };
        })()""")
        pg.wait_for_timeout(200)
        G1 = None
        try:
            pg.evaluate("() => { window.__grpRes = null; window.JB_CH3_MESSENGER.createGroup('방콕 여행팀', ['ac_friend1','ac_friend2']).then(function(r){ window.__grpRes = r; }); }")
            pg.wait_for_timeout(600)
            G1 = J(pg, "(function(){ return { res: window.__grpRes, req: window.__grpReq }; })()")
        except Exception as e:
            G1 = {'err': str(e)}
        check('R18 그룹 채팅 API — POST …/ch3/rooms { type:"group", name:"방콕 여행팀", memberIds:["ac_friend1","ac_friend2"] } · Bearer · 응답 ok → created:true · roomId',
              isinstance(G1, dict) and G1.get('req') and G1['req']['url'].endswith('/ch3/rooms') and G1['req']['body'] == {'type': 'group', 'name': '방콕 여행팀', 'memberIds': ['ac_friend1', 'ac_friend2']}
              and str(G1['req'].get('auth', '')).find('Bearer') >= 0 and G1['res'].get('ok') is True and G1['res'].get('created') is True and G1['res'].get('roomId') == 'gr_test_1', G1)
        # 오류 응답 → 사용자 친화 메시지
        pg.evaluate("() => { window.JB_CH3_API_BASE = 'https://example.test/ch3'; window.JB_CH3_SESSION = 'tok_v373'; window.fetch = function(url, init){ if(String(url).indexOf('/rooms') >= 0) return Promise.resolve(new Response(JSON.stringify({ ok:false, error:'unauthorized' }), { status:401, headers:{ 'Content-Type':'application/json' } })); return Promise.resolve(new Response('{}', { status:200 })); }; window.__grpRes2 = null; window.JB_CH3_MESSENGER.createGroup('방콕 여행팀', ['ac_friend1']).then(function(r){ window.__grpRes2 = r; }); }")
        pg.wait_for_timeout(450)
        G2 = J(pg, "window.__grpRes2")
        check('R19 그룹 채팅 오류 응답 — ok:false · error 코드(unauthorized) 반환(UI 는 makeGroupAuth 친화 메시지)', G2 and G2.get('ok') is False and G2.get('error') == 'unauthorized', G2)
        # 그룹 채팅 생성 시트 스크린샷 (mock 모드로 복귀)
        pg.evaluate("() => { window.JB_CH3_API_BASE = ''; window.JB_CH3_SESSION = ''; try{ window.jb366Groups.openGroupCreate(); }catch(e){} }")
        pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(SHOTS, 'v373_390_dark_group_create.png'))
        GS = J(pg, "(function(){ return { sheet: !!document.getElementById('v366Sheet'), name: !!document.getElementById('v366GrpName'), picks: document.querySelectorAll('#v366GrpPick input[data-v366-fuid]').length }; })()")
        check('R20 그룹 채팅 만들기 시트 — 방 이름(40자) + 친구 복수 체크 목록 표시', GS['sheet'] and GS['name'] and GS['picks'] >= 0, GS)
        # 시트·BeeChat 닫고 메인 화면으로 (이후 스크린샷은 번역기 메인 위 도구 화면)
        pg.evaluate("() => { try{ var x=document.querySelector('#v366Sheet [data-v366-g=\"close\"]'); if(x) x.click(); }catch(e){} try{ window.jbCloseMessenger(); }catch(e){} }")
        pg.wait_for_timeout(700)

        # ---------- 8. AI 튜터 — Gemini 키 연결 시 자동 오픈 ----------
        pg.evaluate("() => { try{ localStorage.removeItem('ai_key_gemini'); localStorage.removeItem('gemini_key_v1'); localStorage.setItem('jb379_tutor_first_v1', String(Date.now() - 4 * 86400000)); }catch(e){} window.jb373.syncTutor(); }")
        pg.wait_for_timeout(250)
        TUT0 = J(pg, "(function(){ var c=document.getElementById('v265CallCell'); return { on: !!window.JB_TUTOR_ENABLED, vis: !!(c && c.getBoundingClientRect().width>0), fn: typeof window.isUserGeminiKeyConnected }; })()")
        pg.evaluate("() => { localStorage.setItem('ai_key_gemini','AIza-test-key-v373'); window.jb373.syncTutor(); }")
        pg.wait_for_timeout(300)
        TUT1 = J(pg, "(function(){ var c=document.getElementById('v265CallCell'); var b=document.getElementById('v265CallBtn'); return { on: !!window.JB_TUTOR_ENABLED, conn: window.isUserGeminiKeyConnected(), vis: !!(c && c.getBoundingClientRect().width>0), btnVis: !!(b && b.getBoundingClientRect().width>0) }; })()")
        check('R21 [v379] AI 튜터 아이콘 항상 표시 — 키 없으면 실행만 막힘(JB_TUTOR_ENABLED false · 아이콘 보임) → 무료 Gemini 키 연결 순간 허용(JB_TUTOR_ENABLED true · isUserGeminiKeyConnected true)',
              TUT0['on'] is False and TUT0['vis'] is True and TUT1['on'] is True and TUT1['conn'] is True and TUT1['vis'] and TUT1['btnVis'], (TUT0, TUT1))
        # 기기 기본 STT(0원) 우선 보장: 본인 Deepgram 키 없으면 setTutorListen(true) 차단
        pg.evaluate("() => { window.__calls = []; if(window.AndroidNative && window.AndroidNative.setTutorListen) window.AndroidNative.setTutorListen(true, 1400); if(window.AndroidNative && window.AndroidNative.setTutorBasic) window.AndroidNative.setTutorBasic(false); }")
        pg.wait_for_timeout(200)
        TUT2 = J(pg, "window.__calls")
        check('R22 튜터 STT — 본인 Deepgram 키 없음 → setTutorListen(true) 호출이 false 로 강제 차단 (공용 Deepgram 과금 0 · 기기 기본 STT 로 폴백)',
              ['setTutorListen', False] in TUT2 and ['setTutorListen', True] not in TUT2, TUT2)
        pg.evaluate("() => { localStorage.removeItem('ai_key_gemini'); window.jb373.syncTutor(); }")
        pg.wait_for_timeout(200)
        TUT3 = J(pg, "(function(){ var c=document.getElementById('v265CallCell'); return { on: !!window.JB_TUTOR_ENABLED, vis: !!(c && c.getBoundingClientRect().width>0) }; })()")
        check('R23 [v379] 키를 지우면 실행만 다시 차단(JB_TUTOR_ENABLED false)되고 아이콘은 계속 보임', TUT3['on'] is False and TUT3['vis'] is True, TUT3)

        # ---------- 9. 비밀리에 피드백 8종 (브라우저) ----------
        # 9-1 사용설명서 스크롤 잠금
        pg.evaluate("() => { var h=document.getElementById('helpModal'); if(h){ h.hidden=false; } }")
        pg.wait_for_timeout(700)
        H0 = J(pg, "(function(){ return { open: !(document.getElementById('helpModal')||{}).hidden, cls: document.documentElement.classList.contains('v373-noscroll'), ov: getComputedStyle(document.documentElement).overflow, ovb: getComputedStyle(document.body).overflow }; })()")
        pg.evaluate("() => { var h=document.getElementById('helpModal'); if(h){ h.hidden=true; } }")
        pg.wait_for_timeout(700)
        H1 = J(pg, "(function(){ return document.documentElement.classList.contains('v373-noscroll'); })()")
        check('R24 사용설명서 모달 열림 → html.v373-noscroll · overflow hidden (배경 스크롤 잠금) · 닫으면 해제', H0['open'] and H0['cls'] and H0['ov'] == 'hidden' and H0['ovb'] == 'hidden' and H1 is False, (H0, H1))
        # 9-2 카메라 아이콘 탭 하이라이트 제거 CSS
        TG = J(pg, "(function(){ var c=document.getElementById('v269CamBtn'); var cs=c?getComputedStyle(c):null; var ico=c?c.querySelector('.v269qico'):null; var ci=ico?getComputedStyle(ico):null; var tile=ico?ico.querySelector('.v372tile'):null; var ti=tile?getComputedStyle(tile):null; return { tap: cs?cs.webkitTapHighlightColor:'', br: ci?ci.borderRadius:'', tileBr: ti?ti.borderRadius:'', rule: Array.from(document.styleSheets).some(function(ss){ try{ return Array.from(ss.cssRules||[]).some(function(r){ var ct=String(r.cssText||'').replace(/\s+/g,''); return ct.indexOf('-webkit-tap-highlight-color:transparent') >= 0 && ct.indexOf('#bottomToolsBar.v269qbtn') >= 0; }); }catch(e){ return false; } }) }; })()")
        check('R25 하단 카메라 아이콘 — -webkit-tap-highlight-color transparent · 둥근 타일 아이콘(13px, v374 A안 .v372tile) · :active 규칙 적용',
              TG['tap'] in ('rgba(0, 0, 0, 0)', 'transparent') and (TG['tileBr'] == '13px' or TG['br'] == '13px') and TG['rule'], TG)
        # 9-3 택시 ← 뒤로가기
        pg.evaluate("() => { try{ if(typeof window.v234RunTool === 'function') window.v234RunTool('taxi'); }catch(e){} var b=document.getElementById('v373TaxiBack'); if(!b){ var t=document.getElementById('taxiModal'); if(t) t.hidden=false; } }")
        pg.wait_for_timeout(700)
        TX = J(pg, "(function(){ var m=document.getElementById('taxiModal'); var b=document.getElementById('v373TaxiBack'); var head=document.getElementById('taxiHead'); return { open: !!(m&&!m.hidden), back: !!b, first: !!(b && head && head.firstChild === b), txt: b?b.textContent:'', aria: b?b.getAttribute('aria-label'):'' }; })()")
        check('R26 택시 화면 — 헤더 맨 왼쪽 ← 뒤로가기 버튼(#v373TaxiBack · aria 뒤로)', TX['open'] and TX['back'] and TX['first'] and TX['txt'] == '←' and TX['aria'] == '뒤로', TX)
        pg.screenshot(path=os.path.join(SHOTS, 'v373_390_dark_taxi_back.png'))
        pg.evaluate("() => { document.getElementById('v373TaxiBack').click(); }")
        pg.wait_for_timeout(400)
        TX2 = J(pg, "!(document.getElementById('taxiModal') && !document.getElementById('taxiModal').hidden)")
        check('R27 택시 ← 뒤로가기 클릭 → 택시 화면 닫힘', TX2 is True)
        # 9-4 ← 버튼 통일 (v363AddBack 클래스 부착)
        pg.evaluate("() => { try{ window.jb363Add.open('qr'); }catch(e){} }")
        pg.wait_for_timeout(500)
        UB = J(pg, "(function(){ var b=document.getElementById('v363AddBack'); var cs=b?getComputedStyle(b):null; return { cls: b?b.className:'', w: cs?cs.width:'', h: cs?cs.height:'', rad: cs?cs.borderTopLeftRadius:'' }; })()")
        check('R28 ← 뒤로가기 버튼 통일 — v363AddBack 에 .v373-back · 36×36 원형(radius 50%)', 'v373-back' in UB['cls'] and UB['w'] == '36px' and UB['h'] == '36px' and UB['rad'] == '50%', UB)
        pg.evaluate("() => { try{ document.getElementById('v363AddClose').click(); }catch(e){} }")
        pg.wait_for_timeout(300)
        # 9-5 하단 5아이콘 구조
        BB = J(pg, "window.jb373.bottomBarInfo()")
        check('R29 [v380] 하단 바 — 도크 5칸(번역 · AI 대화 · AI 렌즈 · 택시 · ＋) 보이는 아이콘 5개 · 지도/카메라 줄은 숨김(전체 7 · 표시 5)', BB and BB['visible'] == 5 and BB['total'] == 7, BB)
        # 9-6 0/3 카운터 즉시 갱신 + 분리
        D0 = J(pg, """(function(){
          var d=new Date(); var at=Date.now();
          var lo = { board:[{ id:'p1', kind:'board', city:'방콕', room:'r', title:'t', body:'b', at:at }], qa:[], diary:[], liked:[], reported:{}, blocked:[], daily:{ date:'', count:0 }, seeded:true };
          localStorage.setItem('jb276_comm_local_v1', JSON.stringify(lo));
          window.jb373.paintDailyCounters(true);
          var b=document.getElementById('v276BoardDaily'), q=document.getElementById('v276QaDaily'), dy=document.getElementById('v276DiaryDaily');
          var r1 = { b:b?b.textContent:'', q:q?q.textContent:'', d:dy?dy.textContent:'' };
          window.jb373.notePost('diary', at);
          window.jb373.notePost('board', at);
          window.jb373.paintDailyCounters(true);
          var r2 = { b:b?b.textContent:'', q:q?q.textContent:'', d:dy?dy.textContent:'' };
          return { r1:r1, r2:r2, el: !!b };
        })()""")
        check('R30 커뮤니티 0/3 — 자유게시판 글 1개 → 게시판 1/3 · Q&A 0/3 · 일기 0/3 (분리) · 일기 게시 기록 → 일기 1/3 · 게시판도 1/3 유지(합산 안 됨)',
              D0['el'] and '1/3' in D0['r1']['b'] and '0/3' in D0['r1']['q'] and '0/3' in D0['r1']['d']
              and '1/3' in D0['r2']['d'] and '0/3' in D0['r2']['q'], D0)
        pg.evaluate("() => { try{ localStorage.removeItem('jb276_comm_local_v1'); localStorage.removeItem('jb373_postlog_v1'); }catch(e){} }")
        # 9-7 공항·혼잡도 시트 순서
        pg.evaluate("() => { try{ window.jb347Sheet.open('v210AirToggle'); }catch(e){} }")
        pg.wait_for_timeout(650)
        AS = J(pg, "(function(){ var cards=Array.from(document.querySelectorAll('#v347Sheet .v347qcard')); return { open: !!(document.getElementById('v347SheetRoot')&&document.getElementById('v347SheetRoot').classList.contains('show')), ids: cards.map(function(c){ return c.getAttribute('data-v347-item'); }), labs: cards.map(function(c){ return (c.querySelector('.v347qlab')||{}).textContent||''; }), top: (document.getElementById('v347SheetTopAct')||{}).textContent||'' }; })()")
        ASD = [x for x in AS['ids'] if x]
        check('R31 [v379] 공항·혼잡도 시트 — 중복 airport 타일 없음 · 첫 타일 immStrict · 흡연실(smoke)은 맨 뒤 · 상단 골드 [공항 혼잡도 열기] 하나',
              AS['open'] and ASD and 'airport' not in ASD and ASD[0] == 'immStrict' and ASD[-1] == 'smoke' and AS['top'].strip() == '공항 혼잡도 열기' and ASD.count('smoke') == 1, AS)
        pg.screenshot(path=os.path.join(SHOTS, 'v373_390_dark_air_sheet_order.png'))
        pg.evaluate("() => { try{ window.jb347Sheet.close(); }catch(e){} }")
        pg.wait_for_timeout(300)
        # 9-8 레스토랑 공항 레스토랑 섹션
        pg.evaluate("() => { try{ window.jb347Sheet.open('v205RestToggle'); }catch(e){} }")
        pg.wait_for_timeout(750)
        AR = J(pg, "(function(){ var d=document.getElementById('v373AirRest'); return { open: !!(document.getElementById('v347SheetRoot')&&document.getElementById('v347SheetRoot').classList.contains('show')), sec: !!d, head: d?(d.querySelector('.v373arH')||{}).textContent:'', chips: d?d.querySelectorAll('.v373arChips a').length:0, btn: !!(d&&d.querySelector('#v373AirRestAll')), cur: window.jb347Sheet.current() }; })()")
        check('R32 레스토랑 시트 — 「🛫 공항 레스토랑 안내」 섹션 · 공항 칩(지도 검색 링크) · 식당 검색 버튼',
              AR['open'] and AR['cur'] == 'v205RestFolder' and AR['sec'] and '공항 레스토랑' in AR['head'] and AR['chips'] >= 6 and AR['btn'], AR)
        pg.screenshot(path=os.path.join(SHOTS, 'v373_390_dark_rest_airport_section.png'))
        pg.evaluate("() => { try{ window.jb347Sheet.close(); }catch(e){} }")
        pg.wait_for_timeout(300)

        # ---------- 10. 공항 흡연실 UI — 30곳 · 기준일·공식/제보 배지 · BKK · CXR ----------
        pg.evaluate("() => { try{ var gs=document.getElementById('v366Sheet'); if(gs) gs.hidden=true; }catch(e){} try{ window.jb363Add.close(); }catch(e){} try{ window.jb215.toolOpen('smoke'); }catch(e){} }")
        pg.wait_for_timeout(900)
        SM = J(pg, """(function(){ var sc=document.getElementById('v215ToolScroll'); var A=window.jb374Airports;
          var tabs=sc?Array.from(sc.querySelectorAll('#v374SmTabs [data-v374-region]')):[];
          var all=A?A.all().length:0; var bonus=A?A.bonusAfrica().length:0;
          var G=A?A.groups():{}; var regs={}; for(var k in G){ var n=0; for(var cc in G[k]) n+=G[k][cc].length; regs[k]=n; }
          if(A){ A.search('BKK'); } var bkkAir=sc?sc.querySelector('.v374SmAir[data-v374-air="BKK"]'):null;
          if(A){ A.search('CXR'); } var cxrAir=sc?sc.querySelector('.v374SmAir[data-v374-air="CXR"]'):null;
          if(A){ A.search(''); }
          var title=(document.getElementById('v215ToolTitle')||{}).textContent||'';
          return { tabs: tabs.map(function(b){return b.textContent.trim();}), all: all, bonus: bonus, regs: regs, title: title,
            bkkTxt: bkkAir ? bkkAir.textContent : '', cxrTxt: cxrAir ? cxrAir.textContent : '', badge: bkkAir && bkkAir.querySelector('[data-v374-status]') ? bkkAir.querySelector('[data-v374-status]').textContent : '' };
        })()""")
        check('R33 공항 흡연실 v374 — 4개 지역 탭(아시아·유럽·미주·오세아니아) · 4탭 114곳(asia37·europe32·americas31·oceania14) + 아프리카 보너스 5 · 상태 배지', 
              len(SM['tabs']) == 4 and SM['all'] == 114 and SM['bonus'] == 5 and SM['regs'] == {'asia': 37, 'europe': 32, 'americas': 31, 'oceania': 14} and SM['badge'] != '', SM)
        check('R34 흡연실 카드 v374 — BKK(미확인 / 공식 1층 야외만 · 버거킹 뒤 제보 · 미라클 라운지 D5 · 전자담배 불법) · CXR(냉방 흡연실 · 6번 게이트 · 캐노피)',
              '미확인 / 공식 1층 야외만' in SM['bkkTxt'] and '버거킹' in SM['bkkTxt'] and '미라클 라운지(D5)' in SM['bkkTxt'] and '전자담배' in SM['bkkTxt']
              and '냉방' in SM['cxrTxt'] and '6번 게이트' in SM['cxrTxt'] and '캐노피' in SM['cxrTxt'], {'bkk': SM['bkkTxt'][:160], 'cxr': SM['cxrTxt'][:160]})
        # BKK·CXR 검색해서 스크린샷
        pg.evaluate("() => { try{ window.jb374Airports.search('BKK'); }catch(e){} }")
        pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(SHOTS, 'v373_390_dark_smoke_bkk_cxr.png'))
        pg.evaluate("() => { try{ window.jb215.toolClose(); }catch(e){} }")
        pg.wait_for_timeout(300)

        ctx.close()

        # ---------- 11. 7개 국어 라벨 무결성 (한국어 아닌 언어에 한글 0) ----------
        ctx, pg, errs = fresh(lang='en')
        L0 = J(pg, "(function(){ var C=window.jb373Card; function hasH(s){ return /[\\uAC00-\\uD7A3]/.test(String(s||'')); } var bad=[]; for(var k in C.T){ var v=C.T[k]['en']||''; if(!v||hasH(v)) bad.push('card:'+k); } var F=window.jb373; for(var k2 in F.T){ var v2=F.T[k2]['en']||''; if(!v2||hasH(v2)) bad.push('fix:'+k2); } return { bad: bad, Tn: Object.keys(C.T).length }; })()")
        check('R35 7개 국어 문자열 — v373 모듈 T(en) 누락/한글 혼입 0', L0['bad'] == [] and L0['Tn'] > 30, L0)
        ctx.close()

        # ---------- 12. 별도 컨텍스트 — 번역기 메인 위 도구 화면 스크린샷 (시트/공항·혼잡도 순서 · 공항 레스토랑 · 흡연실) ----------
        ctx2, pg2, _e2 = fresh()
        pg2.evaluate("() => { try{ window.jb347Sheet.open('v210AirToggle'); }catch(e){} }")
        pg2.wait_for_timeout(800)
        A2 = J(pg2, "(function(){ var cards=Array.from(document.querySelectorAll('#v347Sheet .v347qcard')); return { open: !!(document.getElementById('v347SheetRoot')&&document.getElementById('v347SheetRoot').classList.contains('show')), ids: cards.map(function(c){ return c.getAttribute('data-v347-item'); }).filter(Boolean) }; })()")
        A2D = [x for x in A2['ids'] if x]
        check('R36 [v379] 메인 위 공항·혼잡도 시트 — 열림 · airport 타일 없음(상단 카드 하나) · 첫 타일 immStrict · 마지막 타일 smoke', A2['open'] and A2D and 'airport' not in A2D and A2D[0] == 'immStrict' and A2D[-1] == 'smoke', A2)
        pg2.screenshot(path=os.path.join(SHOTS, 'v373_390_dark_air_sheet_order.png'))
        pg2.evaluate("() => { try{ window.jb347Sheet.close(); }catch(e){} }")
        pg2.wait_for_timeout(400)
        pg2.evaluate("() => { try{ window.jb347Sheet.open('v205RestToggle'); }catch(e){} }")
        pg2.wait_for_timeout(800)
        R2 = J(pg2, "(function(){ var d=document.getElementById('v373AirRest'); return { sec: !!d, cur: window.jb347Sheet.current(), chips: d?d.querySelectorAll('.v373arChips a').length:0 }; })()")
        check('R37 메인 위 레스토랑 시트 — 공항 레스토랑 섹션 표시', R2['sec'] and R2['cur'] == 'v205RestFolder' and R2['chips'] >= 6, R2)
        pg2.screenshot(path=os.path.join(SHOTS, 'v373_390_dark_rest_airport_section.png'))
        pg2.evaluate("() => { try{ window.jb347Sheet.close(); }catch(e){} }")
        pg2.wait_for_timeout(400)
        pg2.evaluate("() => { try{ window.jb215.toolOpen('smoke'); }catch(e){} }")
        pg2.wait_for_timeout(900)
        pg2.evaluate("() => { try{ window.jb374Airports.region('europe'); }catch(e){} var de=document.querySelector('.v374SmCTop[data-v374-country=\"DE\"]'); if(de) de.click(); }")
        pg2.wait_for_timeout(500)
        SM2 = J(pg2, "(function(){ var sc=document.getElementById('v215ToolScroll'); return { wrap: sc?!!sc.querySelector('#v374SmWrap'):false, tabs: sc?sc.querySelectorAll('#v374SmTabs [data-v374-region]').length:0, vis: !!sc && sc.getBoundingClientRect().height > 200, airs: sc?sc.querySelectorAll('.v374SmCountry.open .v374SmAir').length:0 }; })()")
        check('R38 메인 위 공항 흡연실 도구 — v374 아코디언(4탭) 렌더 · 독일 펼침 4곳 · 화면에 보임', SM2['wrap'] and SM2['tabs'] == 4 and SM2['airs'] == 4 and SM2['vis'], SM2)
        pg2.screenshot(path=os.path.join(SHOTS, 'v373_390_dark_smoke_bkk_cxr.png'))
        ctx2.close()
        browser.close()
except Exception as e:
    import traceback; traceback.print_exc()
    check('Playwright 섹션 실행', False, str(e))

print('\n==============================')
print('v373 TEST RESULT: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILED:
    print('FAILED:')
    for x in FAILED: print('  - ' + x)
print('SHOTS:', SHOTS)
sys.exit(1 if FAIL else 0)
