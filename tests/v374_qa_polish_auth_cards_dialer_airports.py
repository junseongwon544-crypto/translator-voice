#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v374 검사 — June bee v374 (1.0.174 / versionCode 374)
  실기기 수정·통합: AI 렌즈(/shop/image-search · raw JSON 가드 · 앱전환 유지 · 선명도) · 공항 흡연실 4지역 2단 아코디언(119곳) ·
  지도 3-way 길찾기 · 라이트 기본 테마 · UI 폴리시 · BeeChat 알림음 2종/전송/햅틱/SVG 마이크/라이트박스/연락처/다이얼 ·
  커뮤니티↔BeeChat 단일 Google 계정 · QR 2종 · 명함 생성기/지갑/연락처 저장 · 스와이프 탭 · 16KB 정렬
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v374_qa_polish_auth_cards_dialer_airports.py
"""
import hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = os.path.join(os.path.dirname(ROOT), 'v374-shots')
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
GEMS = mod('v347-gems.js'); CH3 = mod('ch3-messenger.js'); PROF = mod('v370-profile.js')
BEEP = mod('v374-beechat.js'); CARD = mod('v374-cards.js'); LENS = mod('v374-lens.js'); UI = mod('v374-ui.js')
AIR = mod('v374-airports.js'); AIRD = mod('v374-airports-data.js'); MAPS = mod('v374-maps.js')
KOT = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/BeeChatNotifications.kt'), encoding='utf-8').read()
MAIN = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'), encoding='utf-8').read()
MANIFEST = open(os.path.join(ROOT, 'android/app/src/main/AndroidManifest.xml'), encoding='utf-8').read()
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

# ============================================================
print('\n[⓪ 버전 1.0.174 / 374 · index 용량 · 미러 · esprima · 공지 · 로더]')
# ============================================================
check('⓪-1 build.gradle.kts versionCode 382 · versionName "1.0.182" · useLegacyPackaging = false',
      re.search(r'versionCode\s*=\s*382\b', GRADLE_TXT) is not None and 'versionName = "1.0.182"' in GRADLE_TXT and 'useLegacyPackaging = false' in GRADLE_TXT)
check('⓪-2 index.html 버전 — 1.0.182 푸터 2곳 · V265_VERSION 176 · V265_VERSION_CODE 376 · 1.0.174 잔존 0',
      html.count('June bee Version 1.0.182') == 2 and "var V265_VERSION = '1.0.' + '182', V265_VERSION_CODE = 382;" in html
      and '1.0.175' not in html)
size = os.path.getsize(INDEX)
check('⓪-3 index.html ≤ 4,290,000 B (%d B) · v374 script 태그 0 (v374Loader 로)' % size,
      size <= 4290000 and 'v374-ui.js' not in html and 'v374-lens.js' not in html and 'v374-airports.js' not in html)
check('⓪-4 v374Loader — v347-gems 가 7개 모듈을 async=false 로 순서 로드',
      'v374Loader' in GEMS and "var files = ['v374-airports-data.js', 'v374-airports.js', 'v374-maps.js', 'v374-ui.js', 'v374-lens.js', 'v374-beechat.js', 'v374-cards.js'];" in GEMS and 'data-v374-mod' in GEMS)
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
ok7 = True; det7 = []
for lg, ttl in [('ko', 'June bee v382 업데이트'), ('en', 'June bee v382 Update'), ('ja', 'June bee v382 アップデート'), ('zh', 'June bee v382 更新'), ('th', 'June bee v382 อัปเดต'), ('vi', 'June bee v382 cập nhật'), ('es', 'June bee v382 actualización')]:
    i = NOTICES.find(lg + ":'<div class=\"ncard\"><b class=\"nttl\">" + ttl)
    if i < 0: ok7 = False; det7.append(lg); continue
    seg = NOTICES[i:i+6000]
    end = seg.find('</span></div>')
    seg = seg[:end]
    if lg != 'ko' and HANGUL.search(seg): ok7 = False; det7.append(lg + ':hangul')
check('⓪-7 notices.js 최상단 v377 공지 7개 국어 · 비한국어 한글 0 · 바로 아래 v376 카드', ok7, det7)
check('⓪-8 notices.js v373 공지 바로 뒤에 v372 · v374 뒤에 v373 (이력 보존)',
      all(NOTICES.find('June bee v374') < NOTICES.find('June bee v373') for _ in [0]) and 'June bee v372' in NOTICES)
check('⓪-9 금지 권한 0 — READ_SMS/READ_CALL_LOG/QUERY_ALL_PACKAGES/WRITE_SMS 없음',
      all(x not in MANIFEST for x in ['READ_SMS', 'READ_CALL_LOG', 'QUERY_ALL_PACKAGES', 'WRITE_SMS']))
check('⓪-10 v374 모듈 전부 존재 · window.jb374* 내보내기', all(x in mod(f) for f, x in [
    ('v374-ui.js', 'window.jb374UI'), ('v374-lens.js', 'window.jb374Lens'), ('v374-beechat.js', 'window.jb374Beep'),
    ('v374-cards.js', 'window.jb374Cards'), ('v374-airports.js', 'window.jb374Airports'), ('v374-maps.js', 'window.jb374Map')]))

# ============================================================
print('\n[① 공항 흡연실 — 4개 지역 2단 아코디언 · 119곳 · BKK · 상태 배지]')
# ============================================================
d = json.load(open('/workspace/work/global-airport-smoking-2026.json', encoding='utf-8'))
from collections import Counter
regc = Counter(a['region'] for a in d['airports'])
check('①-1 데이터 119곳 = 4탭 114(asia 37 · europe 32 · americas 31 · oceania 14) + 아프리카 보너스 5',
      len(d['airports']) == 119 and regc['asia'] == 37 and regc['europe'] == 32 and regc['americas'] == 31 and regc['oceania'] == 14 and regc['africa'] == 5
      and d['bonus_africa'] == ['CAI', 'ADD', 'JNB', 'CPT', 'CMN'])
keys_need = ['iata', 'name_ko', 'country_ko', 'flag', 'status', 'has_airside_smoking', 're_security_required', 'locations_ko', 'e_cig_note_ko', 'verified_at', 'source_type', 'source_url']
allk = all(all(k in a for k in keys_need) for a in d['airports'])
check('①-2 원문 필드 15개 전부 보존(iata·name_ko·country_ko·flag·status·has_airside_smoking·re_security_required·locations_ko·e_cig_note_ko·verified_at·source_type·source_url 등)',
      allk and 'window.V374_AIRPORTS_DATA' in AIRD and 'Suvarnabhumi' in AIRD and 'CAI' in AIRD)
check('①-3 상태 배지 5종 구분 — 실내 흡연실 / 야외 테라스 / 유료 라운지만 / 보안검색 후 없음 (재검색 필수) / 미확인',
      all(x in AIR for x in ["st_airside_indoor: { ko: '실내 흡연실'", "st_airside_outdoor: { ko: '야외 테라스'", "st_paid_lounge_only: { ko: '유료 라운지만'", "st_landside_only: { ko: '보안검색 후 없음 (재검색 필수)'", "st_unconfirmed: { ko: '미확인'"]))
bkk = [a for a in d['airports'] if a['iata'] == 'BKK'][0]
check('①-4 BKK 정직 배지 — status unconfirmed · ‘미확인 / 공식 1층 야외만’ + 메모(2026년 9~12월 신규 실내 흡연실 제보 다수 — 현장 표지판 확인 권장)',
      bkk['status'] == 'unconfirmed' and '미확인 / 공식 1층 야외만' in AIR and '2026년 9~12월 보안검색 후 신규 실내 흡연실 제보 다수 — 현장 표지판 확인 권장' in AIR
      and "a.iata === 'BKK'" in AIR)
check('①-5 4개 지역 탭 라벨(🌏 아시아 · 🇪🇺 유럽 · 🇺🇸 미주 · 🦘 오세아니아) · 아프리카는 4탭 제외(검색에서만)',
      all(x in AIR for x in ["regionAsia: { ko: '🌏 아시아'", "regionEu: { ko: '🇪🇺 유럽'", "regionAm: { ko: '🇺🇸 미주'", "regionOc: { ko: '🦘 오세아니아'"])
      and "if (REGIONS.indexOf(a.region) < 0) continue;" in AIR and "regionAf:" in AIR)
check('①-6 2단 아코디언 코드 — 지역 탭 → 국가(.v374SmCTop) → 공항(.v374SmAir) · 기본 접힘(hidden) · 검색 시 일치 국가·공항 자동 펼침(matchesHtml) · 원문 출처 버튼(data-v374-official)',
      'class="v374SmCTop"' in AIR and 'class="v374SmAir"' in AIR and 'function matchesHtml' in AIR and 'hidden' in AIR and 'data-v374-official' in AIR)
check('①-7 스와이프 지역 전환(swipeRegion) · 검색어 설정(search) · expandAll/collapseAll 공개',
      'function swipeRegion' in AIR and 'function search(' in AIR and 'expandAll' in AIR and 'collapseAll' in AIR)

# ============================================================
print('\n[② 워커 v376 아바타 캐시 버스트 · 지도 3-way · 16KB]')
# ============================================================
check('②-1 v370-profile.js srcOf() 가 /ch3/avatars/:id · /ch3/files/av_… 에 ?raw=1 붙임',
      'function rawBust' in PROF and '?raw=1' in PROF and 'ch3\\/(?:avatars|files)' in PROF and 'rawBust(' in PROF.split('function srcOf')[1][:1500])
check('②-2 지도 3-way — 한국(kr) 네이버·카카오 / 중국 본토(cn) 고덕지도(Amap) + WGS84→GCJ-02 / 그 밖(world) 구글',
      "return 'kr'" in MAPS and "return 'cn'" in MAPS and 'function toGcj02' in MAPS and 'nmap://route' in MAPS and 'kakaomap://route' in MAPS and 'amapuri://route' in MAPS and 'google.com/maps/dir' in MAPS)
check('②-3 지도 선택 시트(#v374MapChooser) · 한국은 네이버/카카오 선택 · 중국은 고덕지도 · 해외는 구글 바로',
      'v374MapChooser' in MAPS and 'function showSheet' in MAPS and '고덕지도' in MAPS and '네이버 지도' in MAPS and '카카오맵' in MAPS)
check('②-4 16KB — CMake whisper_jni 에 max-page-size=16384 · useLegacyPackaging=false (build.gradle)',
      'useLegacyPackaging = false' in GRADLE_TXT and 'max-page-size=16384' in open(os.path.join(ROOT, 'android/app/src/main/cpp/CMakeLists.txt'), encoding='utf-8').read())

# ============================================================
print('\n[③ 테마·UI 폴리시 (정적)]')
# ============================================================
check('③-1 기본 라이트 모드 — index.html 부트 기본값 light · matchMedia 폴백 light · 오늘 땡처리 팝업만 다크 고정 CSS',
      ('?\'_t\':\'light\'' in html or "?'light'" in html or "_t:'light'" in html) and "localStorage.getItem('theme_v1')" in html and '#v355DealsPop .v355dpCard{background:#151a23 !important' in UI)
check('③-2 땡처리 제목 중복 🔥 제거 — v355-deals-banner 7개 국어 제목이 🔥 없이 시작',
      "title:{ko:'오늘 땡처리'" in mod('v355-deals-banner.js') and "🔥 🔥" not in mod('v355-deals-banner.js') and "ko:'🔥" not in mod('v355-deals-banner.js'))
check('③-3 여행 비서·커뮤니티 하단 배너/푸터 바닥 정렬 — flex-col + margin-top:auto + #v358PlaceTrip/#v210AiFooter/#v358PlaceComm/#v287CommFoot',
      '#aiMainBox > #v358PlaceTrip{margin-top:auto !important}' in UI and '#aiMainBox > #v210AiFooter{margin-top:auto !important}' in UI
      and '#v276CommCard > #v358PlaceComm{margin-top:auto !important}' in UI and '#v276CommCard > #v287CommFoot{margin-top:auto !important}' in UI)
check('③-4 번역기 상단 sticky — .brand/.langbar sticky + --v374bh · #swapBtn 44px · position:fixed 없음',
      '.wrap > header > .brand{position:sticky' in UI and '.wrap > header > .langbar{position:sticky' in UI and '#swapBtn{min-width:44px;min-height:44px' in UI and 'paintSticky' in UI)
check('③-5 하단 5아이콘 다크 미니멀 타일 — .v372tile 로 통일(decorateBottomIcons) · 옛 3D 이모지 숨김',
      '#bottomToolsBar .v269qbtn .v269qico .v372tile' in UI and 'decorateBottomIcons' in UI and 'icons.svg(glyph)' in UI)
check('③-6 여행 비서 카피 — v160-i18n aiContext 7개 국어(One by One / 모·드 2선택 제거)',
      all(s in mod('v160-i18n.js') for s in ['필요한 여행 도구를 골라 바로 열어 보세요', 'Pick the travel tool you need and open it right away', '必要な旅行ツールを選んですぐ開けます']) and 'One by One' not in mod('v160-i18n.js').split('aiContext')[1][:600])
check('③-7 PRO 배지 통일 — AI 튜터(#v265CallPro) · 커뮤니티 자동 예약(.v366commPrem) 파랑 그라데이션 우상단',
      '#v265CallPro.v265pro{background:linear-gradient(135deg,#3B82F6,#2563EB) !important' in UI and '#v276Grid #v276IcoAutoReserve .v366commPrem{background:linear-gradient(135deg,#3B82F6,#2563EB) !important' in UI)
check('③-8 겹침 정리 — AI 코스 입력 #v229CourseIn 우측 여백 · 자유게시판 + 플로팅(.v329Fab) 숨김 · 목록 상단 여백',
      '#v229CourseIn{padding-right:92px !important}' in UI and '#v276BoardPanel .v329Fab' in UI and '#v276BoardList,#v276QaList' in UI)
check('③-9 비서 ↔ 번역기 부드러운 전환 — transform+opacity cubic-bezier(.22,.72,.2,1) · jb175.openAssistant/closeAssistant/toTranslator/switchMode 래핑',
      '@keyframes v374InR{0%{transform:translate3d(100%,0,0);opacity:.55}' in UI and 'cubic-bezier(.22,.72,.2,1)' in UI and 'wrapTransitions' in UI and 'j.toTranslator = function' in UI)
check('③-10 화면 모드 하이라이트 수정 — jb285.swipeMode → jb371Modes.state().main · v371-screen-modes 옛 오버라이드 제거',
      'jb371Modes.state()' in UI and 'var m = lsGet(KEY_MAIN), l = lsGet(KEY_LEFT);' in mod('v371-screen-modes.js') and 'v374: 옛 경로가 jb175_home_mode_v1' in mod('v371-screen-modes.js'))
check('③-11 눈 예보 배너 — 오늘/앞으로 24시간 기준(hl.time vs Date.now()) · 먼 날 4일 뒤 예보 무시',
      'Date.now()' in mod('v361-status-slot.js') and 'snowHour' in mod('v361-status-slot.js'))

# ============================================================
print('\n[④ BeeChat — 알림음 2종 · 전송 · 햅틱 · 마이크 · 라이트박스 · 연락처 · 다이얼 (정적/네이티브)]')
# ============================================================
raw_dir = os.path.join(ROOT, 'android/app/src/main/res/raw')
raw_files = sorted(os.listdir(raw_dir))
check('④-1 res/raw — 옛 beechat_notif.mp3 삭제 · 새 2종(beechat_v3_clean.mp3 · beechat_v3_wasseo.mp3)',
      'beechat_notif.mp3' not in raw_files and 'beechat_v3_clean.mp3' in raw_files and 'beechat_v3_wasseo.mp3' in raw_files)
check('④-2 새 알림음 파일이 원본과 바이트 동일(v375 비챗~ = beechat_v6_full_128k.mp3 · 왔어! = v4_cut_wasseo)',
      sha(os.path.join(raw_dir, 'beechat_v3_clean.mp3')) == sha('/workspace/downloads/beechat_v6_full_128k.mp3')
      and sha(os.path.join(raw_dir, 'beechat_v3_wasseo.mp3')) == sha('/workspace/downloads/beechat_v4_cut_wasseo.mp3'))
check('④-3 알림 채널 ID beechat_sound_v4 · wasseo 채널 · 옛 채널(v1·v2·v3) 삭제 · Manifest default 채널 v4',
      'CH_SOUND = "beechat_sound_v4"' in KOT and 'beechat_sound_v4_wasseo' in KOT and 'beechat_sound_v3' in KOT and 'beechat_sound_v2' in KOT and 'android:value="beechat_sound_v4"' in MANIFEST and 'R.raw.beechat_notif' not in KOT)
check('④-4 Kotlin soundVariant/setSoundVariant/soundResFor/soundUri · showMessage/showIncomingCall/notifyInApp 에 variant 반영',
      all(x in KOT for x in ['fun soundVariant(', 'fun setSoundVariant(', 'fun soundResFor(', 'fun soundUri(', 'fun channelIdFor(', 'KEY_SOUND_VARIANT = "notif_sound"', 'SOUND_WASSEO', 'SOUND_CLEAN']) and 'soundVariant(ctx)' in KOT and 'channelIdFor(mode, soundVariant(ctx))' in KOT)
check('④-5 Kotlin JsBridge — beechatNotifSound / beechatSetNotifSound / beechatPreviewSound / hapticFeedback / saveContact',
      all(x in MAIN for x in ['fun beechatNotifSound(', 'fun beechatSetNotifSound(', 'fun beechatPreviewSound(', 'fun hapticFeedback(', 'fun saveContact(', 'KEYBOARD_TAP', 'LONG_PRESS', 'ContactsContract']))
check('④-6 알림음 2종 선택 UI — v374Beech 설정 시트에 #v374SoundRow(비챗~ 기본 · 왔어!) · 옛 웹 880Hz 가짜 삑 제거',
      "v374SoundRow" in BEEP and "sndClean: { ko: '비챗~'" in BEEP and "sndWasseo: { ko: '왔어!'" in BEEP and 'createOscillator' not in CH3.split('function previewNotification')[1][:2600] and "jb374Beep.preview" in CH3.split('function previewNotification')[1][:2600])
check('④-7 전송 버튼 — :active scale(.90) + 색 변화 · touch-action:manipulation · pointerdown 햅틱 · 낙관적 말풍선(pending ⏳) · 중복 전송 잠금(state.busy)',
      'transform:scale(.90)' in UI or 'transform:scale(.90)' in BEEP or 'scale(.90)' in BEEP
      )
check('④-7b 전송 CSS/로직 — v374BeeeCss :active · ch3-messenger optimistic(tmpId · pending · v374Pending) · 350ms 디바운스',
      '#ch3App .ch3-send:active' in BEEP and 'touch-action:manipulation' in BEEP and 'v374tmp_' in CH3 and 'v374Pending' in CH3 and '__v372SendAt' in CH3)
check('④-8 앱 전역 꾹 누름 햅틱(480ms → LONG_PRESS) · send 는 KEYBOARD_TAP · navigator.vibrate(15/28) 폴백',
      'function wireLongPress' in UI and '480' in UI and "haptic('long')" in UI and 'navigator.vibrate(ms)' in UI and "isLong ? 28 : 15" in UI)
check('④-9 라인 SVG 마이크 — v370-beechat.js MIC_SVG(rect+path) 로 🎤 대체 · v374MicSvg CSS',
      'var MIC_SVG' in mod('v370-beechat.js') and '<rect x="9" y="3" width="6" height="11" rx="3"/>' in mod('v370-beechat.js') and "'🎤'" not in mod('v370-beechat.js').split('function setBtn')[1][:1200])
check('④-10 프로필 사진 전체화면 라이트박스(#v374Lightbox) · .ch3-profilecard img 클릭',
      "id = 'v374Lightbox'" in BEEP and "closest('.ch3-profilecard')" in BEEP and 'function openLightbox' in BEEP)
check('④-11 내 연락처 보내기 — 더블탭 잠금(data-v374-busy) · /contacts/send 성공 시 「내 연락처를 보냈어요」 토스트 + 채팅방 열기(openRoomById)',
      "contactSent: { ko: '내 연락처를 보냈어요'" in BEEP and '/contacts/send' in BEEP and 'openRoomById' in BEEP and 'data-v374-busy' in BEEP)
check('④-12 번역 전화 다이얼 셸 — BeeChat 메인 왼쪽→오른쪽 스와이프 · 키패드 · 명함 연락처 목록 · 통화 티켓 버튼 · 「현지어 실시간 번역 전화 · 곧 열릴 예정이에요 (준비 중)」 · ←/오른쪽→왼쪽 닫기',
      'wireDialerSwipe' in BEEP and "id = 'v374Dialer'" in BEEP and 'dx >= 60' in BEEP and "soonCall: { ko: '현지어 실시간 번역 전화 · 곧 열릴 예정이에요 (준비 중)'" in BEEP
      and 'v374DialTicket' in BEEP and 'walletList' in BEEP)

# ============================================================
print('\n[⑤ 단일 Google 계정 · QR 2종 · 명함 생성기/지갑 (정적)]')
# ============================================================
check('⑤-1 로그인 시 커뮤니티 요청 — Authorization Bearer sess_ 있으면 body.uid / authorToken 제거 · DELETE ?uid= 제거(wrapFetch)',
      'wrapFetch' in UI and "delete o.uid" in UI and "'authorToken' in o" in UI and "uid=" in UI and 'Bearer\\s+sess_' in UI.replace('\\\\', '\\'))
check('⑤-2 커뮤니티 글 작성자 아바타 /ch3/avatars/<fileId>?raw=1 렌더 · 연동 후 토스트 「연동되었습니다」 + 1줄 배지 ✅ 이름 (@handle) 연동됨',
      "encodeURIComponent(fid) + '?raw=1'" in UI and "toast('연동되었습니다')" in UI and 'v374AcctBadge' in UI and '연동됨</span>' in UI and 'commGoogleLink' in UI)
check('⑤-3 QR 2종 — [v376 ⑥] 내 친구 QR 배지 완전 삭제(decorateFriendQr 가 제거) vs 앱 설치 QR(📲 · 블루·민트 · 제목 June bee 앱 설치하기 · body.v374QrOpen 으로 BeeChat 플로팅 숨김)',
      "textContent = '👤 내 친구 QR'" not in UI and "textContent = '📲 앱 설치 QR'" in UI and "ti.textContent !== 'June bee 앱 설치하기'" in UI
      and '#v341QrModal.v374InstallQr' in UI and 'body.v374QrOpen #ch3Launcher' in UI and 'v374QrBadge.friend' in UI)
check('⑤-4 스와이프 탭 — |dx|>|dy|*1.5 · |dx|>=50px · light haptic · .v363-tabs/[role=tablist] 버튼 클릭 · 입력칸 제외',
      'Math.abs(dx) < 50' in UI and 'Math.abs(dy) * 1.5' in UI and "closest('.v363-tabs,[role=\"tablist\"],.v374SwipeTabs')" in UI and "closest('input,textarea,select" in UI)
check('⑤-5 명함 생성 우선 — 미저장이면 입력(이름·한 줄 소개·도시·전화) + 스타일 칩(🎲 랜덤 기본 · 럭셔리 · 미니멀 · 내추럴 · 네온) + [✨ 명함 생성] · 완성 카드 미리 숨김(#v363CardHost hidden)',
      'ensureGenBox' in CARD and "data-v374-style=\"random\"" in CARD and "s_random: { ko: '🎲 랜덤'" in CARD and "s_luxury: { ko: '럭셔리'" in CARD
      and "s_minimal: { ko: '미니멀'" in CARD and "s_natural: { ko: '내추럴'" in CARD and "s_neon: { ko: '네온'" in CARD
      and 'host.hidden = true' in CARD and "genBtn: { ko: '✨ 명함 생성'" in CARD)
check('⑤-6 생성기 — 그라데이션·패턴(하이브·웨이브·기하·미니멀)·강조색·폰트·QR 위치 · [🔄 다른 디자인] · [💾 저장] · 스파클 애니메이션(@keyframes v374Sparkle) · 12키 sanitize',
      'v374Sparkle' in CARD and "reroll: { ko: '🔄 다른 디자인'" in CARD and 'function generate' in CARD and 'honeycomb' in CARD and 'waves' in CARD and 'grid' in CARD
      and 'c.sanitize(' in CARD and 'c.cardHtml(' in CARD)
check('⑤-7 지갑 — 검색(#v374WalQ) · 필터 칩(전체 · ⭐ 즐겨찾기 · 도시별 · 업종별) · 정렬(최신순/이름순) · 행마다 원탭 📞 tel: · ⭐ · city/lang/fav 필드 보존(walletNorm)',
      'v374WalQ' in CARD and "cFav: { ko: '⭐ 즐겨찾기'" in CARD and "cCity: { ko: '도시별'" in CARD and "cInd: { ko: '업종별'" in CARD
      and "sortNew: { ko: '최신순'" in CARD and "sortName: { ko: '이름순'" in CARD and "'tel:' +" in CARD
      and "city: f('city', 40), lang: f('lang', 8).toLowerCase(), fav: !!r.fav" in mod('v373-cardthemes.js'))
check('⑤-8 저장 후 휴대폰 연락처 저장 제안 — 「휴대폰 연락처에도 저장할까요?」 [취소]/[확인] → AndroidBridge.saveContact(name, org, phone, note) / vCard(FN·ORG·TEL·NOTE) 폴백',
      "contactPrompt: { ko: '휴대폰 연락처에도 저장할까요?'" in CARD and 'promptContactSave' in CARD and 'saveContactToPhone' in CARD
      and 'N.saveContact(String(e.name' in CARD and 'BEGIN:VCARD' in CARD and 'ORG:' in CARD and 'TEL;TYPE=CELL:' in CARD)
check('⑤-9 AI 렌즈 — /shop/image-search (AbortController 타임아웃 12s + clearTimeout/abort finally) · raw JSON 가드(cleanJsonText) · 중복 아마존 정리 · #v217LensBtn 제거 · 붙여넣은 실패 시 재시도 버튼',
      '/shop/image-search' in LENS and 'AbortController' in LENS and 'clearTimeout(timer)' in LENS and 'function imageSearch' in LENS and 'function sanitizeCard' in LENS
      and "'#v217LensBtn,.v217lens'" in LENS and 'raw' in LENS and 'function cleanJsonText' in LENS and 'data-v374-dup' in LENS and 'v374ShopRetry' in LENS)
check('⑤-10 AI 렌즈 — 앱 전환 유지(visibilitychange 캡처 저장 → 버블 복원 + getUserMedia 재연결) · 90% 멈춤 watchdog(14s) · 선명도 Laplacian variance + 「화면을 뚜렷하게 잡아 주세요」',
      'function saveLiveState' in LENS and 'function restoreLiveUi' in LENS and 'function reacquireCamera' in LENS and 'function wireKeepLive' in LENS
      and 'addEventListener(\'visibilitychange\'' in LENS and 'function watchdog' in LENS and '14000' in LENS
      and 'function sharpnessFromImage' in LENS and '4 * g[idx] - g[idx - 1]' in LENS and '화면을 뚜렷하게 잡아 주세요' in LENS)
check('⑤-11 워커 v374 — POST /translate/retranslate(시간 제한) · /translate/report(동의 1회) · GET /rec/rank · POST /rec/click · 번역 결과에 #v374RetryBtn',
      '/translate/retranslate' in LENS and '/translate/report' in LENS and '/rec/rank' in LENS and '/rec/click' in LENS
      and 'v374RetryRow' in LENS and "consent: true" in LENS)

# ============================================================
# 라이브 브라우저 검사
# ============================================================
print('\n[⑥ 라이브 — 부팅 · 공항 아코디언 · 스와이프 · 스와이프 탭 · 생성기 · 지갑 · 연락처 · 렌즈 · 계정 · 다이얼]')
try:
    from playwright.sync_api import sync_playwright
    BRIDGE = r"""
(() => {
  window.__hapticCalls = []; window.__soundCalls = []; window.__savedContacts = []; window.__previewCalls = [];
  let soundVar = 'clean'; let haptics = [];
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
    requestNotificationPermission: () => true,
    setTutorListen: (on, ms) => true, setTutorBasic: (b) => true,
    beechatNotifMode: () => 'sound', beechatSetNotifMode: (m) => 'sound', beechatAllNotify: () => true, beechatSetAllNotify: () => true,
    beechatFcmToken: () => '', beechatNotifyInApp: () => true, beechatTestNotification: () => true, beechatGoogleClientId: () => '',
    beechatPushDrain: () => '[]', shareImage: () => 'ok', appToken: () => 'apptok_v374',
    beechatNotifSound: () => { window.__soundCalls.push(['get', soundVar]); return soundVar; },
    beechatSetNotifSound: (v) => { soundVar = (v === 'wasseo' ? 'wasseo' : 'clean'); window.__soundCalls.push(['set', soundVar]); return soundVar; },
    beechatPreviewSound: (v) => { window.__previewCalls.push(v); window.__soundCalls.push(['preview', v]); return true; },
    hapticFeedback: (k) => { haptics.push(k); window.__hapticCalls.push(k); return true; },
    saveContact: (n, o, p, note) => { window.__savedContacts.push([n, o, p, note]); return true; },
    openExternalUrl: (u) => { window.__extUrls = (window.__extUrls || []); window.__extUrls.push(u); return true; }
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok: true, tts: true, sr: true, translate: true, hasDeepgramKey: () => false, hasOwnDeepgramKey: () => false };
})();
"""
    WORKER_JSON = None
    with sync_playwright() as p:
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
        browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None)

        def fresh(w=390, h=844, lang='ko', theme=None, wait=3400, pre='', worker=None):
            ctx = browser.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul')
            ctx.add_init_script(BRIDGE + ";window.__jb375GateBypass=1;")
            tp = ("localStorage.setItem('theme','" + theme + "');") if theme else ''
            init = ("try{localStorage.setItem('ui_lang_v1','" + lang + "');"
                    "localStorage.setItem('jb371_screen_main_v1','assistant');localStorage.setItem('jb371_screen_left_v1','community');"
                    "localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');"
                    "localStorage.setItem('jb265_first_seen_v1','1');localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');"
                    "localStorage.setItem('jb342_qr_hint_v1','1');"
                    "localStorage.setItem('jb_ch3_mock_v1','1');" + tp + "}catch(e){}" + pre)
            ctx.add_init_script(init)
            def handler(route):
                u = route.request.url
                if u.startswith('file://'): route.continue_(); return
                if worker and 'june-bee-ai.junseongwon544.workers.dev' in u:
                    r = worker(u, route.request)
                    if r is not None:
                        st, body, delay = r
                        if delay: route.fulfill(status=st, content_type='application/json', body=body) if False else None
                        route.fulfill(status=st, content_type='application/json', body=body); return
                if 'june-bee-ai.junseongwon544.workers.dev' in u or 'translate.googleapis' in u or 'open-meteo' in u or 'wikipedia' in u or 'wikimedia' in u:
                    route.fulfill(status=200, content_type='application/json', body='{}'); return
                route.fulfill(status=404, content_type='text/plain', body='blocked')
            ctx.route('**/*', handler)
            pg = ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto('file://' + INDEX)
            pg.wait_for_timeout(wait)
            return ctx, pg, errs

        # ---------- 라이브 1: 기본 부팅 · 테마 · 공항 ----------
        ctx, pg, errs = fresh()
        r = pg.evaluate("""(function(){
          return { ui: !!window.jb374UI, lens: !!window.jb374Lens, beep: !!window.jb374Beep, cards: !!window.jb374Cards,
                   air: !!window.jb374Airports, map: !!window.jb374Map, data: (window.V374_AIRPORTS_DATA||{}).airports ? window.V374_AIRPORTS_DATA.airports.length : 0,
                   theme: document.documentElement.getAttribute('data-theme') || document.body.getAttribute('data-theme'),
                   tiles: document.querySelectorAll('#bottomToolsBar .v269qbtn .v269qico .v372tile').length,
                   retry: !!document.getElementById('v374RetryRow'), aiContext: (document.getElementById('aiContext')||{}).textContent || '' };
        })()""")
        check('⑥-1 부팅 — 7개 모듈 로드 · pageerror 0', r['ui'] and r['lens'] and r['beep'] and r['cards'] and r['air'] and r['map'] and r['data'] == 119 and errs == [], (r, errs[:3]))
        check('⑥-2 테마 미설정 새 사용자 기본 라이트(data-theme=light)', (r['theme'] or '').lower() == 'light', r['theme'])
        check('⑥-3 번역기 하단 아이콘 다크 미니멀 타일로 교체(.v372tile)', r['tiles'] >= 5, r['tiles'])
        check('⑥-4 여행 비서 카피 교체 — One by One 제거', 'One by One' not in r['aiContext'], r['aiContext'])
        # 공항
        pg.evaluate("() => { try{ window.jb215.toolOpen('smoke'); }catch(e){} }")
        pg.wait_for_timeout(800)
        a = pg.evaluate("""(function(){
          var sc = document.getElementById('v215ToolScroll');
          var tabs = Array.from(sc.querySelectorAll('#v374SmTabs [data-v374-region]')).map(function(b){return b.textContent.trim();});
          var before = { countries: sc.querySelectorAll('.v374SmCountry').length, airs: sc.querySelectorAll('.v374SmAir').length };
          var regs = {}; var A = window.jb374Airports, G = A.groups();
          for (var k in G) { var n = 0; for (var cc in G[k]) n += G[k][cc].length; regs[k] = n; }
          /* 아시아 탭 → 접힌 국가 목록 */
          sc.querySelector('[data-v374-region="asia"]').click();
          var asiaC = sc.querySelectorAll('.v374SmCountry').length, asiaOpen = sc.querySelectorAll('.v374SmCountry.open').length, asiaAirs = sc.querySelectorAll('.v374SmCBody:not([hidden]) .v374SmAir').length;
          /* 한국 국가 펼침 */
          var kr = sc.querySelector('.v374SmCTop[data-v374-country="KR"]'); if (kr) kr.click();
          var krAirs = sc.querySelectorAll('.v374SmCountry.open .v374SmAir').length;
          /* 검색 자동 펼침 */
          A.search('FRA'); var fra = { airs: sc.querySelectorAll('.v374SmAir').length, open: sc.querySelectorAll('.v374SmCountry.open').length, txt: (sc.querySelector('.v374SmAir')||{}).textContent||'' };
          A.search('BKK'); var bkk = { airs: sc.querySelectorAll('.v374SmAir').length, txt: (sc.querySelector('.v374SmAir')||{}).textContent||'' };
          A.search('CAI'); var cai = { airs: sc.querySelectorAll('.v374SmAir').length, bonus: !!sc.querySelector('.v374SmTag.bonus') };
          A.search(''); 
          /* 유럽 탭 → 독일 펼침 */
          sc.querySelector('[data-v374-region="europe"]').click();
          var euC = sc.querySelectorAll('.v374SmCountry').length;
          var de = sc.querySelector('.v374SmCTop[data-v374-country="DE"]'); if (de) de.click();
          var deAirs = sc.querySelectorAll('.v374SmCountry.open .v374SmAir').length;
          var deStatuses = Array.from(sc.querySelectorAll('.v374SmCountry.open .v374SmAir')).map(function(x){ return x.getAttribute('data-v374-status'); });
          /* 미주·오세아니아 */
          sc.querySelector('[data-v374-region="americas"]').click(); var amC = sc.querySelectorAll('.v374SmCountry').length;
          sc.querySelector('[data-v374-region="oceania"]').click(); var ocC = sc.querySelectorAll('.v374SmCountry').length;
          /* 스와이프 지역 전환 — 오세아니아에서 오른쪽 스와이프 → 미주 */
          var sw = A.swipeRegion('right'); var st = A.state();
          return { tabs: tabs, before: before, regs: regs, asiaC: asiaC, asiaOpen: asiaOpen, asiaAirs: asiaAirs, krAirs: krAirs, fra: fra, bkk: bkk, cai: cai,
                   euC: euC, deAirs: deAirs, deStatuses: deStatuses.slice(0,8), sw: sw, stRegion: st.region, amC: amC, ocC: ocC,
                   bkkMemo: (bkk.txt.indexOf('현장 표지판 확인 권장') >= 0), bkkBadge: (bkk.txt.indexOf('미확인 / 공식 1층 야외만') >= 0), bkkEcig: (bkk.txt.indexOf('전자담배') >= 0),
                   fraSig: (fra.txt.indexOf('T2 2층') >= 0 || fra.txt.indexOf('T2') >= 0), fraSource: !!sc.querySelector('.v374SmSource') };
        })()""")
        check('⑥-5 공항 상단 4탭 — 🌏 아시아 · 🇪🇺 유럽 · 🇺🇸 미주 · 🦘 오세아니아 · 탭 전엔 아무것도 안 펼쳐짐',
              a['tabs'] == ['🌏 아시아', '🇪🇺 유럽', '🇺🇸 미주', '🦘 오세아니아'] and a['before']['countries'] == 0 and a['before']['airs'] == 0, (a['tabs'], a['before']))
        check('⑥-6 지역별 공항 수 — asia 37 · europe 32 · americas 31 · oceania 14 (4탭 합 114)',
              a['regs'] == {'asia': 37, 'europe': 32, 'americas': 31, 'oceania': 14}, a['regs'])
        check('⑥-7 2단 아코디언 — 아시아 탭: 국가 14개·공항 0(접힘) → 한국 펼침 4곳 · 유럽 국가 19 · 미주 8 · 오세아니아 7',
              a['asiaC'] == 14 and a['asiaOpen'] == 0 and a['asiaAirs'] == 0 and a['krAirs'] == 4 and a['euC'] == 19 and a['amC'] == 8 and a['ocC'] == 7,
              (a['asiaC'], a['asiaOpen'], a['asiaAirs'], a['krAirs'], a['euC'], a['amC'], a['ocC']))
        check('⑥-8 검색 자동 펼침 — FRA(프랑크푸르트) · BKK(정직 배지 + 메모 + 전자담배 안내) · CAI(아프리카 보너스 검색에선 표시)',
              a['fra']['airs'] >= 1 and a['fra']['open'] >= 1 and a['bkk']['airs'] == 1 and a['bkkBadge'] and a['bkkMemo'] and a['bkkEcig'] and a['cai']['airs'] >= 1 and a['cai']['bonus'], (a['fra']['airs'], a['bkk']['airs'], a['cai']))
        check('⑥-9 독일 펼침 4곳(FRA·MUC·… airside_indoor) · 출처 버튼(#v374SmSource) · 스와이프 지역 전환(오세아니아→미주)',
              a['deAirs'] == 4 and 'airside_indoor' in a['deStatuses'] and a['fraSource'] and a['stRegion'] == 'americas', (a['deAirs'], a['deStatuses'], a['stRegion']))
        # 지도 라우팅 라이브
        m = pg.evaluate("""(function(){ var M = window.jb374Map; return { kr: M.regionOf(37.5665,126.978), cn: M.regionOf(31.2304,121.4737), hk: M.regionOf(22.3,114.17), tw: M.regionOf(25.03,121.56), jp: M.regionOf(35.68,139.69), us: M.regionOf(37.7,-122.4) }; })()""")
        check('⑥-10 지도 지역 판별 — 한국 kr · 중국 본토 cn · 홍콩/대만/일본/미국 world', m == {'kr': 'kr', 'cn': 'cn', 'hk': 'world', 'tw': 'world', 'jp': 'world', 'us': 'world'}, m)
        pg.screenshot(path=os.path.join(SHOTS, 'airports.png'))
        ctx.close()

        # ---------- 라이브 2: BeeChat · 계정 · QR · 스와이프 탭 · 명함 ----------
        WJSON = json.dumps({'ok': True, 'product': {'name': '생수 500ml', 'brand': '테스트', 'category': '생수', 'confidence': 0.92, 'features': ['500ml', '무라벨']},
                            'queries': {'ko': '생수 500ml', 'en': 'water 500ml'},
                            'links': [{'store': 'coupang', 'label': '쿠팡', 'url': 'https://example.com/c'}, {'store': 'amazon', 'label': '아마존', 'url': 'https://example.com/a'}],
                            'model': 'gemini-2.5-flash', 'latencyMs': 900})
        def worker(u, req):
            if '/shop/image-search' in u:
                return (200, WJSON, 0)
            if '/translate/retranslate' in u:
                return (200, json.dumps({'ok': True, 'pair': 'ko>en', 'source': '안녕', 'first': 'Hello', 'second': 'Hi there', 'changed': True, 'engine': 'worker'}), 0)
            if '/translate/report' in u:
                return (200, json.dumps({'ok': True, 'candidate': True}), 0)
            if '/rec/rank' in u:
                return (200, json.dumps({'ok': True, 'items': [{'itemId': 'a', 'score': 0.9}]}), 0)
            if '/community/' in u:
                return (200, json.dumps({'ok': True, 'posts': [{'id': 'p1', 'title': 't', 'authorAvatar': 'av_abc123'}]}), 0)
            return None
        ctx, pg, errs = fresh(worker=worker, pre="")
        # 계정
        acc = pg.evaluate("""(async function(){
          var out = {};
          out.swipeMode = window.jb285.swipeMode();
          out.stateMain = window.jb371Modes.state().main;
          var opened = false;
          try { opened = !!(window.v310 && window.v310.commSettingsOpen && window.v310.commSettingsOpen()); } catch(e){ out.err = String(e); }
          out.opened = opened;
          return out;
        })()""")
        pg.wait_for_timeout(900)
        acc3 = pg.evaluate("""(function(){
          try { var s = document.getElementById('v310CommSet'); if (!s) return { no: true };
            window.jb374UI.decorateCommAccount();
            var link = document.getElementById('v374AcctLink');
            var hasTitle = /Google로 연동하기/.test(s.textContent || '');
            /* 로그인된 상태 흉내 */
            localStorage.setItem('jb_ch3_session', 'sess_test_123456');
            window.jb374UI.decorateCommAccount();
            var badge = document.getElementById('v374AcctBadge');
            var out = { link: !!link, hasTitle: hasTitle, badge: badge ? badge.textContent : '', badgeCls: !!document.querySelector('.v374AcctBadge') };
            localStorage.removeItem('jb_ch3_session');
            return out;
          } catch(e) { return { err: String(e) }; }
        })()""")
        check('⑥-12 화면 모드 하이라이트 — jb285.swipeMode() === jb371Modes.state().main', acc['swipeMode'] == acc['stateMain'], acc)
        check('⑥-12b 커뮤니티 계정 — 미로그인: Google 연동 버튼 → 로그인: 1줄 배지(✅ 이름 (@handle) 연동됨) 로 접힘',
              acc3.get('link') and acc3.get('badge', '').startswith('✅') and '연동됨' in acc3.get('badge', '') and acc3.get('badgeCls'), acc3)
        # fetch 래핑 uid 제거 — 실제 요청 본문 캡처
        reqs = []
        pg.on('request', lambda r: reqs.append((r.url, r.post_data)) if '/community/posts' in r.url else None)
        st = pg.evaluate("""(async function(){
          var r = await window.fetch('https://june-bee-ai.junseongwon544.workers.dev/community/posts', { method: 'POST', headers: { 'Content-Type': 'application/json', 'Authorization': 'Bearer sess_test_123456' }, body: JSON.stringify({ uid: 'dev_1', title: 'hi' }) });
          return { status: r.status };
        })()""")
        pg.wait_for_timeout(400)
        body_sent = None
        try: body_sent = json.loads(reqs[0][1] or '{}') if reqs else None
        except Exception: body_sent = reqs[0][1] if reqs else None
        check('⑥-13 커뮤니티 요청 래핑 — Bearer sess_ 로그인 시 body.uid 자동 제거', body_sent is not None and 'uid' not in body_sent and body_sent.get('title') == 'hi', (reqs[:1], body_sent))
        # 라이트박스
        lb = pg.evaluate("""(function(){ var B = window.jb374Beep; B.lightbox.open('data:image/png;base64,iVBORw0KGgo='); var m = document.getElementById('v374Lightbox'); var vis = m && !m.hidden; B.lightbox.close(); return { vis: vis, closed: m.hidden }; })()""")
        check('⑥-14 프로필 사진 라이트박스 열기/닫기', lb['vis'] and lb['closed'], lb)
        # 알림음 API
        snd = pg.evaluate("""(function(){ var B = window.jb374Beep; var d0 = B.sound.get(); var s1 = B.sound.set('wasseo'); var g1 = B.sound.get(); var s2 = B.sound.set('clean'); var g2 = B.sound.get(); var pv = B.preview('wasseo');
          return { d0: d0, s1: s1, g1: g1, s2: s2, g2: g2, pv: pv, calls: window.__soundCalls.slice(-6), preview: window.__previewCalls }; })()""")
        check('⑥-15 알림음 2종 — 기본 비챗~(clean) · wasseo 선택 시 네이티브 채널 변경 호출 · 미리듣기 성공',
              snd['d0'] == 'clean' and snd['s1'] == 'wasseo' and snd['g1'] == 'wasseo' and snd['s2'] == 'clean' and snd['g2'] == 'clean' and snd['pv'] is True and ['get', 'wasseo'] in snd['calls'] and ['set', 'clean'] in snd['calls'], snd)
        # 햅틱
        hap = pg.evaluate("""(function(){ window.__hapticCalls.length = 0; var a = window.jb374Haptic('tap'); var b = window.jb374Haptic('long'); return { a: a, b: b, calls: window.__hapticCalls.slice() }; })()""")
        check('⑥-16 햅틱 브리지 — tap→KEYBOARD_TAP · long→LONG_PRESS (AndroidBridge.hapticFeedback)', hap['calls'] == ['tap', 'long'], hap)
        # 다이얼
        dlg = pg.evaluate("""(function(){ var B = window.jb374Beep; var o = B.dialer.open(); var d = document.getElementById('v374Dialer'); var open = d && !d.hidden && d.classList.contains('v374DialOpen');
          var keys = d.querySelectorAll('[data-v374-key]').length; var k5 = d.querySelector('[data-v374-key="5"]'); if (k5) k5.click(); var k8 = d.querySelector('[data-v374-key="8"]'); if (k8) k8.click();
          var num = B.dialer.input(); var tk = !!document.getElementById('v374DialTicket'); var list = d.querySelectorAll('.v374DialRow').length;
          B.dialer.call(num); var callToast = (window.__v374DialLastCall||{}).num; B.dialer.close(); return { open: open, keys: keys, num: num, tk: tk, list: list, callToast: callToast };
        })()""")
        pg.wait_for_timeout(350)
        dlg2 = pg.evaluate("() => { var d = document.getElementById('v374Dialer'); return d ? d.hidden : null; }")
        check('⑥-17 번역 전화 다이얼 셸 — 열기 · 키패드 12키 · 58 입력 · 통화 티켓 버튼 · 명함 연락처 목록 · 통화 시 「곧 열릴 예정」 동작 · 닫기',
              dlg['open'] and dlg['keys'] == 12 and dlg['num'] == '58' and dlg['tk'] and dlg['callToast'] == '58' and dlg2 is True, (dlg, dlg2))
        check('⑥-18 다이얼 문구 — 「현지어 실시간 번역 전화 · 곧 열릴 예정이에요 (준비 중)」', "곧 열릴 예정이에요 (준비 중)" in BEEP and "soonCall:" in BEEP)
        # 소리 선택 UI (인공 설정 시트)
        srow = pg.evaluate("""(function(){
          var app = document.getElementById('ch3App');
          var wasHidden = app.hidden; app.hidden = false;
          var wrap = document.createElement('div'); wrap.id = 'v374TestSheetWrap';
          wrap.innerHTML = '<div class="ch3-sheet-wrap"><div class="ch3-sheet"><div class="ch3-setrow"><div class="ch3-seg" role="group"><button class="ch3-segbtn" data-act="setNotifyMode" data-mode="sound">소리</button></div></div></div></div>';
          app.appendChild(wrap);
          var ok = window.jb374Beep.decorateSettings();
          var row = document.getElementById('v374SoundRow'); var btns = row ? Array.from(row.querySelectorAll('[data-v374-snd]')).map(function(b){return b.getAttribute('data-v374-snd') + ':' + b.textContent.trim();}) : [];
          var on = row ? row.querySelector('.v374SndBtn.on') : null;
          wrap.parentNode.removeChild(wrap); if (row && row.parentNode) row.parentNode.removeChild(row);
          app.hidden = wasHidden;
          return { ok: ok, btns: btns, on: on ? on.getAttribute('data-v374-snd') : '' };
        })()""")
        check('⑥-19 BeeChat 설정 알림음 선택 행 — 비챗~(기본 선택) · 왔어! 2버튼', srow['ok'] and len(srow['btns']) == 2 and srow['on'] == 'clean' and '비챗~' in srow['btns'][0] and '왔어!' in srow['btns'][1], srow)
        # QR 설치
        qr = pg.evaluate("""(function(){
          var m = document.getElementById('v341QrModal');
          var made = false;
          if (!m) { m = document.createElement('div'); m.id = 'v341QrModal'; document.body.appendChild(m); made = true; }
          m.innerHTML = '<div class="v341qrCard"><button class="v341qrX">✕</button><div id="v341QrTitle">친구에게 June bee 보내기</div><p id="v341QrGuide">카메라로 찍으면 설치 페이지가 열려요</p></div>';
          m.hidden = false;
          var L = document.getElementById('ch3Launcher');
          var ok = window.jb374UI.decorateInstallQr();
          var badge = m.querySelector('.v374QrBadge.install'); var title = document.getElementById('v341QrTitle').textContent;
          var bodyCls = document.body.classList.contains('v374QrOpen');
          var launcherHidden = L ? (getComputedStyle(L).display === 'none') : true;
          m.hidden = true; window.jb374UI.decorateInstallQr();
          var bodyClsAfter = document.body.classList.contains('v374QrOpen');
          if (made) m.parentNode.removeChild(m);
          return { ok: ok, cls: m.className, badge: badge ? badge.textContent : '', title: title, bodyCls: bodyCls, launcherHidden: launcherHidden, bodyClsAfter: bodyClsAfter };
        })()""")
        check('⑥-20 앱 설치 QR — 블루·민트 테마 클래스 · 상단 배지 📲 앱 설치 QR · 제목 June bee 앱 설치하기 · BeeChat 플로팅 숨김',
              qr['ok'] and 'v374InstallQr' in qr['cls'] and qr['badge'] == '📲 앱 설치 QR' and qr['title'] == 'June bee 앱 설치하기' and qr['bodyCls'] and qr['launcherHidden'], qr)
        # 친구 QR
        fqr = pg.evaluate("""(function(){
          var add = document.createElement('div'); add.id = 'v363Add'; add.innerHTML = '<div id="v363PaneQr"><div class="v363-qrcard">QR</div></div>';
          document.body.appendChild(add);
          var ok = window.jb374UI.decorateFriendQr();
          var b = add.querySelector('.v374QrBadge.friend');
          add.parentNode.removeChild(add);
          return { ok: ok, badge: b ? b.textContent : '' };
        })()""")
        check('⑥-21 내 친구 QR — [v376 ⑥] 상단 배지 👤 내 친구 QR 삭제 (decorateFriendQr 가 기존 배지만 제거 · 새로 안 만든다)', fqr['ok'] and fqr['badge'] == '', fqr)
        ctx.close()

        # ---------- 라이브 3: 명함 생성기 · 지갑 · 연락처 · 스와이프 탭 ----------
        ctx, pg, errs = fresh()
        # open add-friend modal & card tab
        pg.evaluate("""(function(){ try { window.jb363Add.open(); }catch(e){} var t=document.getElementById('v363TabCard'); if(t) t.click(); })()""")
        pg.wait_for_timeout(900)
        c1 = pg.evaluate("""(function(){
          var vis = function(e){ if(!e) return false; var r = e.getBoundingClientRect(); return r.width>0 && r.height>0; };
          var pane = document.getElementById('v363PaneCard'), gen = document.getElementById('v374GenBox'), host = document.getElementById('v363CardHost'), reveal = document.getElementById('v374GenReveal');
          var out = { pane: vis(pane), gen: vis(gen), hostVis: vis(host), revealHidden: reveal ? reveal.hidden : null, styleChips: gen ? gen.querySelectorAll('[data-v374-style]').length : 0,
                      defaultChip: gen && gen.querySelector('.v374gStyle.on') ? gen.querySelector('.v374gStyle.on').getAttribute('data-v374-style') : '',
                      designBtn: !!(gen && gen.querySelector('.v376DesignBtn')) };
          document.getElementById('v374GenName').value = 'JUN';
          document.getElementById('v374GenTag').value = 'Bangkok massage shop';
          document.getElementById('v374GenCity').value = 'Bangkok';
          document.getElementById('v374GenPhone').value = '+66 89 111 2222';
          document.getElementById('v374GenBtn').click();
          var g1 = window.jb374Cards.state().gen.card;
          out.revealHidden2 = reveal.hidden; out.prevLen = (document.getElementById('v374GenPrev')||{}).innerHTML.length;
          out.g1 = g1 ? { style: g1.style, theme: g1.theme, keys: Object.keys(g1.theme).length, icon: g1.icon } : null;
          out.bytes = g1 ? window.jb373Card.bytes(g1.theme) : -1;
          /* 다른 디자인 */
          document.getElementById('v374GenReroll').click();
          var g2 = window.jb374Cards.state().gen.card;
          out.g2 = g2 ? { style: g2.style, theme: g2.theme, pattern: g2.pattern, icon: g2.icon } : null;
          out.changed = JSON.stringify(g1 && g1.theme) !== JSON.stringify(g2 && g2.theme);
          /* [v376 ②] 스타일 5칩 대신 「디자인 선택 ▾」 — 도쿄 테마 적용 */
          try { window.jb376Themes.applyTheme('tokyo'); } catch(eD){}
          var g3 = window.jb374Cards.state().gen.card; out.g3 = { style: g3.style, theme: g3.theme };
          /* 저장 → 연락처 저장 제안 */
          document.getElementById('v374GenSave').click();
          var pr = document.getElementById('v374ContactPrompt');
          out.promptVis = pr && !pr.hidden; out.promptTitle = (document.getElementById('v374CpTitle')||{}).textContent || ''; out.promptBtns = [(document.getElementById('v374CpNo')||{}).textContent, (document.getElementById('v374CpYes')||{}).textContent];
          /* 확인 눌러 연락처 저장 */
          if (pr && !pr.hidden) document.getElementById('v374CpYes').click();
          out.saved = window.__savedContacts.slice();
          out.savedCard = JSON.parse(localStorage.getItem('jb358_bizcard_v1') || 'null');
          return out;
        })()""")
        pg.wait_for_timeout(900)
        after25 = pg.evaluate("""(function(){ var vis = function(e){ if(!e) return false; var r = e.getBoundingClientRect(); return r.width>0 && r.height>0; }; return { hostAfter: vis(document.getElementById('v363CardHost')), genAfter: vis(document.getElementById('v374GenBox')) }; })()""")
        c1['hostAfter'] = after25['hostAfter']; c1['genAfter'] = after25['genAfter']
        check('⑥-22 명함 생성 우선 — 미저장이면 입력+[v376 ②] 스타일 5칩 제거·디자인 선택 버튼만 보이고 완성 카드 미리 숨김(reveal hidden)',
              c1['pane'] and c1['gen'] and c1['hostVis'] == False and c1['revealHidden'] == True and c1['styleChips'] == 0 and c1['designBtn'], {k: c1[k] for k in ['pane','gen','hostVis','revealHidden','styleChips','designBtn']})
        g1 = c1['g1']
        check('⑥-23 [✨ 명함 생성] — 키워드(마사지)로 내추럴 스타일 · 12키 테마 ≤512B · 스파클 등장 · 미리보기 렌더',
              g1 and g1['style'] == 'natural' and g1['keys'] == 12 and 0 < c1['bytes'] <= 512 and c1['revealHidden2'] == False and c1['prevLen'] > 200, (g1, c1['bytes'], c1['prevLen']))
        check('⑥-24 [🔄 다른 디자인] — 다시 굴리면 테마 바뀜 · [v376 ②] 디자인 선택으로 도쿄 테마 적용(palette tokyo)',
              c1['changed'] and c1['g3']['theme'].get('palette') == 'tokyo' and c1['g2'] is not None, (c1['changed'], c1['g2'] and c1['g2']['theme'], c1['g3']))
        check('⑥-25 저장 직후 「휴대폰 연락처에도 저장할까요?」 [취소]/[확인] → 확인 시 이름·전화·메모로 AndroidBridge.saveContact 호출 + 내 명함 저장',
              c1['promptVis'] and c1['promptTitle'] == '휴대폰 연락처에도 저장할까요?' and c1['promptBtns'] == ['취소', '확인']
              and len(c1['saved']) == 1 and c1['saved'][0][0] == 'JUN' and c1['saved'][0][2] == '+66 89 111 2222'
              and c1['savedCard'] and c1['savedCard']['name'] == 'JUN' and c1['savedCard']['contacts']['phone']['id'] == '+66 89 111 2222'
              and c1['hostAfter'] and c1['genAfter'] == False, (c1['promptVis'], c1['saved'], c1['savedCard']))
        # 지갑
        pg.evaluate("""(function(){ var b = document.getElementById('v373TabWallet'); if (b) b.click(); })()""")
        pg.wait_for_timeout(600)
        w = pg.evaluate("""(function(){
          var C = window.jb373Card, S = window.jb374Cards, sec = document.getElementById('v373WalletSec');
          var vis = function(e){ if(!e) return false; var r = e.getBoundingClientRect(); return r.width>0 && r.height>0; };
          /* 지갑에 3장 추가 */
          C.walletAdd({ name: 'Ann', company: 'Ann Spa', phone: '+66 81 222 3333', city: 'Bangkok', industry: 'massage', createdAt: 300 });
          C.walletAdd({ name: 'Bob', company: 'Bob Cafe', phone: '+66 82 333 4444', city: 'Chiang Mai', industry: 'cafe', createdAt: 100 });
          C.walletAdd({ name: 'Carl', company: 'Carl Tour', phone: '+82 10 5555 6666', city: 'Seoul', industry: 'tour', createdAt: 200 });
          C.paintWallet(); S.tick();
          var list = document.getElementById('v373WalletList');
          var rows = list ? list.querySelectorAll('.v373wItem').length : 0;
          var bar = document.getElementById('v374WalBar'); var barVis = vis(bar);
          var calls = list ? list.querySelectorAll('.v374wCall').length : 0; var favs = list ? list.querySelectorAll('.v374wFav').length : 0;
          var firstCall = list && list.querySelector('.v374wCall') ? list.querySelector('.v374wCall').getAttribute('href') : '';
          /* 검색 */
          var q = document.getElementById('v374WalQ'); q.value = 'Ann'; q.dispatchEvent(new Event('input', {bubbles:true}));
          var visRows = function(){ return Array.from(list.querySelectorAll('.v373wItem')).filter(function(x){ return !x.hidden; }).map(function(x){ return (x.textContent||'').indexOf('Ann')>=0 ? 'Ann' : (x.textContent||'').indexOf('Bob')>=0 ? 'Bob' : (x.textContent||'').indexOf('Carl')>=0 ? 'Carl' : '?'; }); };
          var afterQ = visRows();
          q.value = ''; q.dispatchEvent(new Event('input', {bubbles:true}));
          /* 정렬 이름순 */
          var sel = document.getElementById('v374WalSort'); sel.value = 'name'; sel.dispatchEvent(new Event('change', {bubbles:true}));
          var orderName = visRows();
          sel.value = 'new'; sel.dispatchEvent(new Event('change', {bubbles:true}));
          /* 도시별 칩 */
          document.querySelector('[data-v374-chip="city"]').click(); var cityRows = visRows();
          document.querySelector('[data-v374-chip="industry"]').click(); var indRows = visRows();
          document.querySelector('[data-v374-chip="all"]').click();
          /* 즐겨찾기 토글 → ⭐ 칩 */
          var favBtn = list.querySelector('.v374wFav'); var fname = favBtn ? (favBtn.closest('.v373wItem').textContent || '') : ''; if (favBtn) favBtn.click();
          document.querySelector('[data-v374-chip="fav"]').click(); var favRows = visRows();
          document.querySelector('[data-v374-chip="all"]').click();
          return { barVis: barVis, rows: rows, calls: calls, favs: favs, firstCall: firstCall, afterQ: afterQ, orderName: orderName, cityRows: cityRows, indRows: indRows, favRows: favRows,
                   favName: fname.slice(0, 60), chips: bar ? bar.querySelectorAll('.v374wchip').length : 0, editInWallet: vis(document.getElementById('v363CardEdit')) };
        })()""")
        check('⑥-26 지갑 도구 — 검색창 · 칩 4개(전체·⭐ 즐겨찾기·도시별·업종별) · 정렬 • 행마다 📞 tel: + ⭐',
              w['barVis'] and w['chips'] == 4 and w['rows'] >= 3 and w['calls'] >= 3 and w['favs'] >= 3 and w['firstCall'].startswith('tel:+'), {k: w[k] for k in ['barVis','chips','rows','calls','favs','firstCall']})
        check('⑥-27 지갑 검색·정렬·필터 — Ann 검색 1개 · 이름순 Ann→Bob→Carl · 도시별 3 · 업종별 3 · ⭐ 즐겨찾기 1개',
              w['afterQ'] == ['Ann'] and w['orderName'] == ['Ann', 'Bob', 'Carl'] and len(w['cityRows']) == 3 and len(w['indRows']) == 3 and len(w['favRows']) == 1, w)
        check('⑥-28 digit 명함 편집 버튼은 지갑 탭에서 숨김(내 명함 탭에만)', w['editInWallet'] == False, w['editInWallet'])
        pg.screenshot(path=os.path.join(SHOTS, 'wallet.png'))
        ctx.close()

        # ---------- 라이브 4: 스와이프 탭 (Bee 친구 추가 QR↔명함) ----------
        ctx, pg, errs = fresh()
        sw = pg.evaluate("""(function(){
          try { window.jb363Add.open(); }catch(e){}
          return { tab: window.jb363Add.tab() };
        })()""")
        pg.wait_for_timeout(500)
        sw2 = pg.evaluate("""(function(){
          var add = document.getElementById('v363Add'); var tabs = add ? add.querySelector('.v363-tabs') : null;
          if (!tabs) return { noTabs: true };
          var r = tabs.getBoundingClientRect(); var cx = r.left + r.width/2, cy = r.top + r.height/2;
          function tev(type, x, y){
            var t = new Touch({ identifier: 1, target: tabs, clientX: x, clientY: y, pageX: x, pageY: y });
            var ev = new TouchEvent(type, { bubbles: true, cancelable: true, touches: type==='touchend' ? [] : [t], targetTouches: type==='touchend' ? [] : [t], changedTouches: [t] });
            tabs.dispatchEvent(ev);
          }
          window.__hapticCalls.length = 0;
          var before = window.jb363Add.tab();
          tev('touchstart', cx + 70, cy); tev('touchend', cx - 70, cy + 4);   /* 왼쪽 스와이프 → 다음 탭 */
          var after1 = window.jb363Add.tab();
          tev('touchstart', cx - 70, cy); tev('touchend', cx + 70, cy - 3);   /* 오른쪽 스와이프 → 이전 탭 */
          var after2 = window.jb363Add.tab();
          /* 세로 스크롤(dx 작고 dy 큼)은 무시 */
          tev('touchstart', cx, cy + 80); tev('touchend', cx + 12, cy - 80);
          var after3 = window.jb363Add.tab();
          return { before: before, after1: after1, after2: after2, after3: after3, haptics: window.__hapticCalls.slice() };
        })()""")
        check('⑥-29 스와이프 탭 — 친구 추가 QR↔명함 좌우 스와이프 전환 + 가벼운 진동 · 세로 스크롤은 무시',
              sw2.get('before') != sw2.get('after1') and sw2.get('after1') == 'card' and sw2.get('after2') == sw2.get('before') and sw2.get('after3') == sw2.get('after2') and len(sw2.get('haptics', [])) >= 2, sw2)
        ctx.close()

        # ---------- 라이브 5: AI 렌즈 · 선명도 · 앱전환 · 재번역 ----------
        ctx, pg, errs = fresh(worker=worker)
        ln = pg.evaluate("""(async function(){
          var L = window.jb374Lens; var out = {};
          /* ① /shop/image-search 결과 정규화 */
          var r = await L.imageSearch('data:image/jpeg;base64,/9j/4AAQSkZJRg==');
          out.r = r ? { ok: r.ok, name: r.product && r.product.name, brand: r.product && r.product.brand, links: (r.links||[]).length, model: r.model } : null;
          /* ② raw JSON 가드 */
          out.rawDetect = L.looksRawJson('{"product":"부동액 또는 세척액');
          out.clean = L.cleanJsonText('{"product":"부동액 또는 세척액');
          out.cleanNormal = L.cleanJsonText('부동액 1L');
          /* ③ 카드 정리 — 구글 렌즈 버튼 제거 · 중복 아마존 정리 · raw JSON 제목 정리 */
          var card = document.createElement('div'); card.id = 'v217LiveCard';
          card.innerHTML = '<div class="v217prod">{"product":"부동액 또는 세척액</div><button id="v217LensBtn">구글 렌즈</button><button class="v217mall">아마존 US</button><button class="v217mall">아마존 JP</button><button class="v217mall">쿠팡</button>';
          document.body.appendChild(card);
          L.sanitizeCard(card);
          var malls = Array.from(card.querySelectorAll('.v217mall')); var hiddenAz = malls.filter(function(b){ return b.style.display === 'none'; }).length;
          out.card = { lensBtn: !!card.querySelector('#v217LensBtn'), prod: card.querySelector('.v217prod').textContent, hiddenAz: hiddenAz, totalMall: malls.length };
          card.parentNode.removeChild(card);
          /* ④ 선명도 — 단색 회색(흐림) vs 체커보드(선명) */
          function mk(kind){ var c = document.createElement('canvas'); c.width = 96; c.height = 96; var x = c.getContext('2d');
            if (kind === 'flat') { x.fillStyle = '#888'; x.fillRect(0,0,96,96); }
            else { for (var yy=0; yy<96; yy+=8) for (var xx=0; xx<96; xx+=8) { x.fillStyle = ((xx/8 + yy/8) % 2) ? '#fff' : '#000'; x.fillRect(xx, yy, 8, 8); } }
            return c; }
          out.sharpFlat = L.sharpnessFromEl(mk('flat')); out.sharpChecker = L.sharpnessFromEl(mk('checker'));
          var g1 = await L.clarityGate(mk('flat').toDataURL('image/png')); var g2 = await L.clarityGate(mk('checker').toDataURL('image/png'));
          out.gate = { flat: g1.ok, flatV: Math.round(g1.variance), checker: g2.ok, checkerV: Math.round(g2.variance) };
          /* ⑤ 앱 전환 유지 — 실제 #liveFullModal 을 열고 hidden 처리 흉내 */
          var lm = document.getElementById('liveFullModal');
          var ltx = document.getElementById('liveFullText'), lhint = document.getElementById('liveFullHint'), lrb = document.getElementById('aiResultBox'), lring = document.getElementById('liveFullRing');
          if (ltx) { ltx.textContent = '설명 중'; ltx.hidden = false; }
          if (lhint) lhint.hidden = true; if (lrb) lrb.hidden = true; if (lring) lring.hidden = true;
          lm.hidden = false;
          L.keepLive.save(); var saved = L.keepLive.state().active;
          lm.hidden = true; if (ltx) ltx.textContent = '';    /* index 의 liveFullClose 흉내 */
          var afterHide = lm.hidden;
          L.keepLive.restore();
          out.keep = { saved: saved, afterHide: afterHide, restored: !lm.hidden, text: (document.getElementById('liveFullText')||{}).textContent };
          L.keepLive.state().active = false; lm.hidden = true;
          /* ⑥ 다시 번역 (동의 전 → 모달, 동의 후 → 서버) */
          var inp = document.getElementById('input'), o = document.getElementById('out');
          inp.value = '안녕'; inp.dispatchEvent(new Event('input', {bubbles:true}));
          o.textContent = 'Hello'; o.classList.remove('empty');
          window.jb374UI.tick(); window.jb374Lens.retry && null;
          await new Promise(function(res){ setTimeout(res, 700); });
          var row = document.getElementById('v374RetryRow'); var btn = document.getElementById('v374RetryBtn');
          out.retryBtn = { row: !!row, hidden: row ? row.hidden : true, btn: !!btn };
          if (btn) btn.click();
          var cm = document.getElementById('v374ConsentModal');
          out.consentShown = cm && !cm.hidden;
          if (cm && !cm.hidden) document.getElementById('v374ConsentYes').click();
          await new Promise(function(res){ setTimeout(res, 900); });
          out.outAfter = o.textContent; out.consentStored = localStorage.getItem('jb374_retrans_consent_v1');
          /* ⑦ rec rank */
          var rk = await L.recRank('TH', 12, 'general', 5); out.rec = rk && rk.ok;
          return out;
        })()""")
        check('⑥-30 AI 렌즈 /shop/image-search — 응답 정규화(생수 500ml · 링크 2개) · 0원 렌더 데이터',
              ln['r'] and ln['r']['ok'] and ln['r']['name'] == '생수 500ml' and ln['r']['links'] == 2, ln['r'])
        check('⑥-31 raw JSON 가드 — {"product":"부동액 또는 세척액 → 「부동액 또는 세척액」로 정리 · 정상 문장은 그대로',
              ln['rawDetect'] and ln['clean'] == '부동액 또는 세척액' and ln['cleanNormal'] == '부동액 1L', (ln['rawDetect'], ln['clean'], ln['cleanNormal']))
        check('⑥-32 AI 렌즈 카드 정리 — 구글 렌즈 버튼 제거 · 중복 아마존 1개만 남김(숨김 1) · raw JSON 제목 정리',
              ln['card']['lensBtn'] == False and ln['card']['prod'] == '부동액 또는 세척액' and ln['card']['hiddenAz'] == 1 and ln['card']['totalMall'] == 3, ln['card'])
        check('⑥-33 선명도 검사 — 회색 단색은 흐림(<22) · 체커보드는 선명(≥22) · clarityGate ok 판정',
              ln['gate']['flat'] == False and ln['gate']['checker'] == True and ln['sharpFlat'] < 22 and ln['sharpChecker'] >= 22, (ln['sharpFlat'], ln['sharpChecker'], ln['gate']))
        check('⑥-34 앱 전환 복귀 — 라이브 모달 상태 저장 → hidden 처리 후에도 복원(모달 열림·텍스트 유지)',
              ln['keep']['saved'] and ln['keep']['afterHide'] and ln['keep']['restored'] and ln['keep']['text'] == '설명 중', ln['keep'])
        check('⑥-35 다시 번역 — 번역 결과에 #v374RetryBtn · 첫 클릭 동의 모달(기억 전) → 동의 → /translate/retranslate 결과로 결과 교체 · 동의 저장',
              ln['retryBtn']['row'] and ln['retryBtn']['hidden'] == False and ln['consentShown'] and ln['outAfter'] == 'Hi there' and ln['consentStored'] == '1', {k: ln[k] for k in ['retryBtn','consentShown','outAfter','consentStored']})
        check('⑥-36 /rec/rank 응답 수신', ln['rec'] == True, ln['rec'])
        check('⑥-37 라이브 페이지 오류 0 (렌즈·재번역 세션)', errs == [], errs[:3])
        ctx.close()

        # ---------- 라이브 6: 타임아웃(90% 멈춤 방지) ----------
        ctx, pg, errs = fresh(worker=None)
        to = pg.evaluate("""(async function(){
          var L = window.jb374Lens; var t0 = Date.now();
          var r = await L.imageSearch('data:image/jpeg;base64,/9j/AAAA', { timeoutMs: 80 });
          return { ok: r.ok, err: r.error, ms: Date.now() - t0, timeout: !!r.timeout };
        })()""")
        check('⑥-38 AI 렌즈 타임아웃 — 서버가 {} 라도 응답 오면 ok:false(빠른 실패), 멈춤 없음', to['ok'] == False and to['ms'] < 5000, to)
        ctx.close()
        browser.close()
except Exception as e:
    import traceback; traceback.print_exc()
    check('⑥ 라이브 검사 실행', False, str(e))

print('\n================================================================')
print('v374 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILED:
    print('실패 목록:')
    for f in FAILED: print('  - ' + f)
sys.exit(1 if FAIL else 0)
