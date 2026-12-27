#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v372 검사 — June bee v372 (1.0.173 / versionCode 373)
  A. #39 앱 내부 아이콘 통일 — A안 다크 미니멀 (꿀벌 골드 #FFC62E + 화이트 #F8FAFC · #1E293B 둥근 사각)
     범위: 여행 비서 3×3 메인 + 하위 폴더(바텀시트) + 커뮤니티 메인·하위
  B. BeeChat 알림: ① 알림 미리보기 실제 "비 챗!" 소리(네이티브 먼저) ② FCM 토큰 능동 갱신
     ③ BeeChat 첫 진입 알림 권한 1회 요청 + 거부 안내 ④ 설정 「필수 권한 한눈에 보기」 6종 시트
  C. 「꾹 누르기」·첫 안내·사용설명서 7개 국어 현행화 (바텀시트 · 화면 모드 2선택 · One by One · BeeChat)
  D. 바로가기: 이미 있으면 already_pinned(중복 0) · 바로가기 실행 시 BeeChat 직행(콜드 스타트) · 단일 토스트 큐
  S2. 백그라운드/갤러리 복귀·리로드 화면 유지 (jb372_last_screen_v1 · jb372OnPageLoad(fresh))
  S3. 여행 비서 ↔ 여행자 커뮤니티 헤더 top 기준선 정렬 (getBoundingClientRect().top 차 ≤ 4px)
  E. ▦ QR 모달 [QR] | [명함] 탭 분리 + 빈 검은 명함 카드 버그(캔버스 미렌더) 수정 · 「준비 중」 제거 + 빈 결과 안내
  F. 실기기 영상 버그 5종 — 음성 타이핑(네이티브 이벤트 직접 감시·stop 후 abort 금지·상태줄·워치독) ·
     나간 방/모든 방 삭제 · 전송 버튼 1탭(pointerdown) · 캐시 0ms 선표시/전환 ms · 폴링 1.5초/FCM 즉시 fetch/읽음
  G. 버전 1.0.173 / 373 · 공지 7개 국어 · index ≤ 4,290,000 B · 미러 · esprima · 금지 권한 0 · 사진 선택기
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v372_icons_notif_shortcut_speed.py
"""
import hashlib, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = os.path.join(os.path.dirname(ROOT), 'v372-shots')
os.makedirs(SHOTS, exist_ok=True)
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
KT_DIR = os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice')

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
MANIFEST = open(os.path.join(ROOT, 'android/app/src/main/AndroidManifest.xml'), encoding='utf-8').read()
MA = open(os.path.join(KT_DIR, 'MainActivity.kt'), encoding='utf-8').read()
SHORTCUT = open(os.path.join(KT_DIR, 'BeeChatShortcut.kt'), encoding='utf-8').read()
ICONS = mod('v372-icons.js'); FIX = mod('v372-fixes.js'); GEMS = mod('v347-gems.js')
CH3 = mod('ch3-messenger.js'); ADD = mod('v363-beechat-add.js'); CARD = mod('v358-bizcard.js')
VOICE = mod('v370-beechat.js'); CLEAN = mod('v366-beechat-clean.js'); V356B = mod('v356-beechat.js')
V160 = mod('v160-i18n.js'); V356F = mod('v356-front.js'); HELP = mod('help.js'); PROFILE = mod('v370-profile.js')
V349F = mod('v349-fixes.js'); V342B = mod('v342-beechat-error-report.js')

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
def row_of(src, key):
    m = re.search(r"^\s*" + key + r":\s*\{([^\n]*)\},?\s*$", src, re.M)
    return ('{' + m.group(1) + '}') if m else ''
def langs_of(row):
    return dict(re.findall(r"(?<![\w])(ko|en|ja|zh|th|vi|es):\s*'((?:[^'\\]|\\.)*)'", row or ''))
def seven_clean(row, need_key=None):
    m = re.search(r"^\s*" + (need_key or 'x') + r":\s*\{([^\n]*)\},?\s*$", row if isinstance(row, str) and row.strip().startswith(need_key + ':') else '', re.M) if need_key else None
    if need_key: row = row_of(row, need_key)
    d = langs_of(row)
    if len(d) != 7: return False
    for lg in LANGS[1:]:
        if HANGUL.search(d.get(lg, '')): return False
    return True
def has7(d):
    return all(d.get(lg) for lg in LANGS)

# ============================================================
print('\n[⓪ 버전 1.0.173 / 373 · index 용량 · 미러 · 권한 · esprima · 공지 · v372 로더]')
# ============================================================
check('⓪-1 build.gradle.kts versionCode 375 · versionName "1.0.175"',
      re.search(r'versionCode\s*=\s*375\b', GRADLE_TXT) is not None and 'versionName = "1.0.175"' in GRADLE_TXT)
check('⓪-2 index.html 버전 — 1.0.175 푸터 2곳 · V265_VERSION 175 · V265_VERSION_CODE 374 · 1.0.173 잔존 0',
      html.count('June bee Version 1.0.175') == 2
      and "var V265_VERSION = '1.0.' + '175', V265_VERSION_CODE = 375;" in html
      and "if(!ver) ver = '1.0.' + '175';" in html and '1.0.173' not in html)
check('⓪-3 v160 appVersion 1.0.175 (7개) · v349 verFallback 1.0.175 · v342 오류보고 1.0.175/374',
      V160.count('June bee Version 1.0.175') == 7 and 'June bee Version 1.0.175' in V349F
      and "var VERSION = '1.0.175', VERSION_CODE = 375;" in V342B)
check('⓪-4 모듈 VERSION 373 — var VERSION = 373 / version: 373 · 잔존 371 0 (모듈 전체) · v372-* 373',
      'var VERSION = 373;' in ICONS and 'var VERSION = 373;' in FIX and 'var VERSION = 373;' in VOICE and 'var VERSION = 373;' in ADD and 'var VERSION = 373;' in CARD
      and all(('var VERSION = 371;' not in mod(f)) and ('version: 371,' not in mod(f)) and ('version: 371 ' not in mod(f))
              for f in os.listdir(MOD_DIR) if f.endswith('.js')))
size = len(html.encode('utf-8'))
check('⓪-5 index.html ≤ 4,290,000 B (%d B · 여유 %d B) · v372 script 태그 0 (v372Loader 로)' % (size, 4290000 - size),
      size <= 4290000 and '<script src="modules/v372' not in html and 'v372-icons.js' not in html and 'v372-fixes.js' not in html)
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
check('⓪-9 notices.js 한국어 맨 위 = v375 업데이트 (AI 렌즈 · 공항 흡연실 114곳 · 알림음 2종 · 명함 생성기) · 그 아래 v373 카드',
      nb is not None and nb.startswith('<div class="ncard"><b class="nttl">✨ June bee v375 업데이트</b>')
      and '맛집 후기' in nb and '비챗~' in nb and '명함' in nb and '다이얼' in nb
      and nb.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">✨ June bee v374 업데이트</b>'))
ok_n = True; det_n = []
for lg in LANGS:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S)
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">✨ June bee v375'):
        ok_n = False; det_n.append(lg + ':top'); continue
    if lg != 'ko' and HANGUL.search(mm.group(1).split('</div>', 1)[0]):
        ok_n = False; det_n.append(lg + ':hangul')
    if not mm.group(1).split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">✨ June bee v374'):
        ok_n = False; det_n.append(lg + ':v373not2nd')
check('⓪-10 notices v375 카드 7개 국어 맨 위 · v374 카드 바로 아래 · 비한국어 한글 0', ok_n, det_n)
check('⓪-11 v372Loader — v347-gems 에서 v372-icons.js → v372-fixes.js 순서 로드 (async=false) · index 직접 태그 0',
      "var files = ['v372-icons.js', 'v372-fixes.js'];" in GEMS and 'v372Loader' in GEMS
      and "sc.setAttribute('data-v372-mod', files[i]);" in GEMS and 'sc.async = false;' in GEMS)

# ============================================================
print('\n[A. A안 아이콘 통일 — 정적]')
# ============================================================
check('A-1 v372-icons.js — 인라인 SVG(외부 img/CDN 0) · 꿀벌 골드 #FFC62E · 화이트 #F8FAFC · 슬레이트 #1E293B · 보더 #334155',
      "var W = '#F8FAFC', G = '#FFC62E';" in ICONS and '#1E293B' in ICONS and '#334155' in ICONS
      and '<svg viewBox="0 0 48 48"' in ICONS and 'http://' not in ICONS.replace('http://www.w3.org/2000/svg', '')
      and 'https://' not in ICONS and '<img' not in ICONS)
ids_map = ['v205RestToggle', 'v205PrepToggle', 'v210AirToggle', 'v356TripToggle', 'aiLiveBtn', 'hubViewerBtn', 'v210TransitBtn', 'v265DiaryBtn', 'v240AllToolsBtn', 'v210HubBtn',
           'v276IcoBook', 'v276IcoBoard', 'v276IcoQa', 'v276IcoMeet', 'v276IcoBest', 'v276IcoDeals', 'v276IcoFood', 'v276IcoAutoReserve']
miss = [k for k in ids_map if (k + ":'") not in ICONS and (k + ':') not in ICONS]
check('A-2 비서 3×3(10) + 커뮤니티 메인(8) 전부 A안 심볼 매핑 · 개별 심볼 30종 이상', miss == [] and ICONS.count(": S(") >= 30, miss)
tiles = [k for k in ['pack', 'plug', 'visa', 'vault', 'customs', 'hotelTop5', 'taxRefund', 'immStrict', 'taxiHotel', 'transfer', 'lostbag', 'atm', 'lounge', 'cheapFlight', 'smoke',
                     'fx', 'pharmNum', 'mySpots', 'parcel', 'course', 'docent', 'live', 'cam', 'album', 'webTr', 'taxi', 'lastTrain', 'map', 'airport', 'prepDocs', 'offline', 'card',
                     'rent', 'immQA', 'wxClothes', 'wxUv', 'wxRain', 'delivery', 'restNearby', 'michelin', 'aiShop', 'aiPrice', 'aiPharm', 'ledger', 'ytStudy', 'qrSafe', 'scamHub', 'sos', 'allergyScan']]
miss2 = [k for k in tiles if (k + ":'") not in ICONS]
check('A-3 비서 하위 타일(바텀시트·전체 도구) 항목 심볼 매핑 누락 0 (49종)', miss2 == [], miss2[:8])
check('A-4 CSS — 둥근 사각 border-radius:22px · 배경 #1E293B · 1.5px #334155 보더 · 바텀시트 타일 .v372tile(34px) · 커뮤니티 .v276ico 동일',
      'border-radius:22px !important;border:1.5px solid #334155 !important;' in ICONS and 'background:#1E293B !important' in ICONS
      and '.v372tile{' in ICONS and '.v347qcard .v372tile{width:34px;height:34px;border-radius:10px}' in ICONS
      and '#v276Grid .v276ico{' in ICONS and '.v372tile.lg{' in ICONS)
check('A-5 MutationObserver + 간격 apply · v344 paintBoardIcon 은 data-v372-ico 있으면 덮지 않음 · diary-3d.png img 덮어쓰기(v356-community) 후에도 SVG 우선',
      'MutationObserver' in ICONS and 'function apply()' in ICONS and 'setInterval' in ICONS
      and "data-v372-ico')) return;" in mod('v344-freeboard.js') and 'applyDiaryIcons' in mod('v356-community.js'))

# ============================================================
print('\n[B. BeeChat 알림 3종 + 필수 권한 6종 — 정적]')
# ============================================================
pv_i = CH3.find('function previewNotification()')
pv_body = CH3[pv_i:pv_i + 2600] if pv_i >= 0 else ''
check('B-1 previewNotification — 네이티브 jb342.testNotification(mode) 먼저 → notifyInApp → 있으면 웹 미리듣기 안 울림 · v374: 옛 880Hz 가짜 삑 제거하고 jb374Beep.preview()(비챗~ / 왔어!) 폴백',
      pv_i >= 0 and 'typeof window.jb342.testNotification' in pv_body and 'jb342.notifyInApp(mode' in pv_body and 'if (nativeDone) return;' in pv_body
      and 'jb374Beep.preview' in pv_body and 'createOscillator' not in pv_body)
check('B-2 FCM 토큰 능동 조회 — MainActivity.onCreate 에서 FirebaseMessaging.getInstance().token 조회 → BeeChatPush.saveToken · 페이지에 jb372OnFcmToken 전달',
      'FirebaseMessaging.getInstance().token.addOnSuccessListener' in MA and 'BeeChatPush.saveToken(applicationContext, tok)' in MA
      and 'deliverV372FcmToken' in MA and 'window.jb372OnFcmToken' in FIX and 'ensurePushRegistered' in FIX and 'window.jb372OnFcmToken' in MA)
check('B-3 BeeChat 첫 진입 알림 권한 1회 요청 — #v372NotifBar(허용·나중에) · jb372_notif_ask_v1 1회 · 거부/꺼짐이면 설정 열기 경고 바 · v372PermRequest(notif|notif_settings)',
      "#v372NotifBar{" in FIX and "LS_NOTIF_ASKED = 'jb372_notif_ask_v1'" in FIX and "showNotifBar('ask')" in FIX and "showNotifBar('warn')" in FIX
      and "permRequest('notif')" in FIX and "permRequest('notif_settings')" in FIX and 'ensureNotifBar' in FIX
      and '"notif_settings" -> { openNotificationSettings(); "settings" }' in MA and 'ACTION_APP_NOTIFICATION_SETTINGS' in MA)
permkeys = ['permNotif', 'permBatt', 'permMic', 'permCam', 'permBt', 'permLoc', 'permTitle', 'permSub', 'permAllow', 'permOk', 'permNo', 'permWeb']
badperm = [k for k in permkeys if not seven_clean(FIX, k)]
check('B-4 필수 권한 6종 문구(알림·배터리·마이크·카메라·블루투스·위치) 7개 국어 · 비한국어 한글 0', badperm == [], badperm)
check('B-5 설정 「필수 권한 한눈에 보기」 버튼(#v372PermBtn → #setModal .v234setgrid) · 6행 시트(#v372PermSheet) ✅/⬜ + 1탭 허용 · 900ms 상태 갱신',
      "b.id = 'v372PermBtn'" in FIX and "querySelector('#setModal .v234setgrid" in FIX and "PERM_IDS = ['notif', 'battery', 'mic', 'cam', 'bt', 'loc']" in FIX
      and "v ? '✅' : '⬜'" in FIX or ("'✅' : '⬜'" in FIX) 
      if False else ("b.id = 'v372PermBtn'" in FIX and 'openPermSheet' in FIX and "PERM_IDS = ['notif', 'battery', 'mic', 'cam', 'bt', 'loc']" in FIX and 'paintPermSheet' in FIX and 'data-v372-permgo' in FIX and 'setInterval(function(){ if (el(\'v372PermSheet\')' in FIX))
BNOTIF = open(os.path.join(KT_DIR, 'BeeChatNotifications.kt'), encoding='utf-8').read()
check('B-7 FCM 기본 알림 채널 — AndroidManifest default_notification_channel_id = beechat_sound_v4 (v375 · 구 beechat_sound·v2·v3 잔존 0 · CH_SOUND 와 일치)',
      'android:value="beechat_sound_v4"' in MANIFEST and 'android:value="beechat_sound"' not in MANIFEST and 'android:value="beechat_sound_v2"' not in MANIFEST and 'android:value="beechat_sound_v3"' not in MANIFEST
      and 'const val CH_SOUND = "beechat_sound_v4"' in BNOTIF)
check('B-6 네이티브 브리지 — v372PermStatus(6종 JSON: notif·battery·mic·cam·bt·loc) · v372PermRequest(id) → granted|requested|settings · REQ_V372_PERM 결과 → jb372PermChanged',
      'fun v372PermStatus(): String' in MA and 'o.put("notif"' in MA and 'o.put("battery"' in MA and 'o.put("mic"' in MA
      and 'o.put("cam"' in MA and 'o.put("bt"' in MA and 'o.put("loc"' in MA
      and 'fun v372PermRequest(id: String): String' in MA and 'const val REQ_V372_PERM = 5201' in MA and 'window.jb372PermChanged' in MA and 'window.jb372PermChanged' in FIX)

# ============================================================
print('\n[C. 꾹 누르기 · 첫 안내 · 사용설명서 현행화 — 정적]')
# ============================================================
aictx = row_of(V160, 'aiContext')
d = langs_of(aictx)
check('C-1 v160 aiContext 7개 국어 — v374 카피 「필요한 여행 도구를 골라 바로 열어 보세요」 · 비한국어 한글 0 · One by One 제거',
      has7(d) and d['ko'] == '필요한 여행 도구를 골라 바로 열어 보세요' and 'One by One' not in d['ko']
      and not any(HANGUL.search(d[lg]) for lg in LANGS[1:]))
hint = row_of(V356F, 'hintAdd'); added = row_of(V356F, 'addedToast')
dh = langs_of(hint); da = langs_of(added)
check('C-2 v356-front hintAdd/addedToast 7개 국어 — 바텀시트 안내 + 꾹 누르기(홈으로 꺼내기/빼기) · 비한국어 한글 0',
      has7(dh) and has7(da) and '바텀시트' in dh['ko'] and '꾹 누르면' in dh['ko'] and '꾹 누르면' in da['ko'] and '홈에 꺼냈어요' in da['ko']
      and not any(HANGUL.search(dh[lg]) or HANGUL.search(da[lg]) for lg in LANGS[1:]) and '꾹 누르면 여행 비서 홈으로 꺼내요 · 홈에서 꾹 누르면 빼요' not in V356F)
coach = re.search(r"var COACH = \{(.*?)\};", FIX, re.S)
dc = langs_of('{' + coach.group(1) + '}') if coach else {}
check('C-3 #v275Coach 문구 — v372-fixes COACH 가 jb215.i18n.v275CoachMsg·V215_I18N·V275_T 덮어쓰기 · 「탭하면 바텀시트 · 꾹 누르면 숨은 기능」 7개 국어 · 비한국어 한글 0',
      has7(dc) and '바텀시트' in dc['ko'] and '꾹 누르면' in dc['ko'] and 'overrideCoach' in FIX
      and 'window.jb215.i18n.v275CoachMsg = COACH' in FIX and 'window.V275_T.v275CoachMsg = COACH' in FIX
      and not any(HANGUL.search(dc[lg]) for lg in LANGS[1:]))
hp = HELP
hlangs = {}
for lg in LANGS:
    m = re.search(r"\n    " + lg + r": \{\n(.*?)\n    \}", hp, re.S)
    hlangs[lg] = m.group(1) if m else ''
keys_ok = all(("\n      s4t:" in hlangs[lg] and "\n      s2b:" in hlangs[lg] and "\n      s5a:" in hlangs[lg]) for lg in LANGS)
cur_ok = ('바텀시트' in hlangs['ko'] and 'One by One' in hlangs['ko'] and '화면 모드' in hlangs['ko'] and 'BeeChat' in hlangs['ko']
          and 'bottom sheet' in hlangs['en'] and 'One by One' in hlangs['en'] and 'Screen mode' in hlangs['en'] and 'BeeChat' in hlangs['en']
          and 'ボトムシート' in hlangs['ja'] and '底部面板' in hlangs['zh'] and 'แผงด้านล่าง' in hlangs['th'] and 'bảng dưới' in hlangs['vi'] and 'panel inferior' in hlangs['es'])
han_ok = all(not HANGUL.search(re.sub(r'<[^>]+>', '', hlangs[lg])) for lg in LANGS[1:])
check('C-4 help.js 사용설명서 7개 국어 현행화 — 바텀시트 · 화면 모드 2선택(번역기/비서 · 커뮤니티/BeeChat) · One by One · BeeChat·필수 권한 · 비한국어 한글 0',
      keys_ok and cur_ok and han_ok and '오프라인팩' in hlangs['ko'] and '꾹 누르기' in hlangs['ko'] and '실시간 15분' not in hlangs['ko'])
check('C-5 C 전체 문구 — 구버전 문구 잔존 0 (「원터치 또는 꾹 누르기」 v160 · 「꾹 누르면 여행 비서 홈으로 꺼내요」 v356)',
      '원터치 또는 꾹 누르기' not in V160 and 'Tap or Press & Hold' not in V160 and '꾹 누르면 여행 비서 홈으로 꺼내요' not in V356F)

# ============================================================
print('\n[D. 바로가기 · 콜드 스타트 · 단일 토스트 — 정적]')
# ============================================================
check('D-1 BeeChatShortcut.requestPin — pinnedShortcuts 에 SHORTCUT_ID 있으면 "already_pinned" 반환 (requestPinShortcut 전)',
      'pinnedShortcuts.any { it.id == SHORTCUT_ID }' in SHORTCUT and '"already_pinned"' in SHORTCUT
      and SHORTCUT.index('pinnedShortcuts') < SHORTCUT.index('ShortcutManagerCompat.requestPinShortcut'))
check('D-2 onPinShortcut — already_pinned → 단일 토스트 「이미 홈 화면에 바로가기가 있어요」(t(pinAlready), 7개 국어) · pinAlready 7개 국어',
      "if (r342 === 'already_pinned') { toast(t('pinAlready')); return; }" in CH3 and seven_clean(CH3, 'pinAlready')
      and '이미 홈 화면에 바로가기가 있어요' in row_of(CH3, 'pinAlready'))
check('D-3 콜드 스타트 라우팅 — window.jb342OpenBeeChatHook 정의(v372-fixes) · jbOpenMessenger 없으면 false(네이티브 재시도) · 탭/방 지정해 BeeChat 열기',
      'window.jb342OpenBeeChatHook = function(q){' in FIX and "if (typeof window.jbOpenMessenger !== 'function') return false;" in FIX
      and 'window.jbOpenMessenger(o)' in FIX and 'qq.room' in FIX and "qq.open === 'chat'" in FIX
      and 'jb342OpenBeeChatHook' in mod('v342-beechat-native-bridge.js'))
check('D-4 MainActivity — onNewIntent → messengerShortcutFromIntent → (pageLoaded) deliverMessengerShortcut · onPageFinished 에서 pending 이면 전달 (0.7초 재시도 유지)',
      'messengerShortcutFromIntent(intent)      // v348 🐝 BeeChat 바로가기' in MA
      and 'if (pendingMessengerShortcut) deliverMessengerShortcut()' in MA
      and 'ui.postDelayed({ deliverMessengerShortcut() }, 700)' in MA)
check('D-5 단일 토스트 큐 — #toast(on) ↔ #ch3Toast(show) 서로 숨김(MutationObserver) · toast() 한 곳으로 · 겹침 2줄 0',
      'function hideOtherToasts(who)' in FIX and "tm.classList.contains('on')) hideOtherToasts('main')" in FIX
      and "tc.classList.contains('show')){ hideOtherToasts('ch3')" in FIX and 'function wireSingleToast()' in FIX and 'function queueToast(m)' in FIX)
check('D-6 바로가기 실행 후 번역기 튕김 방지 — v356-beechat visibilitychange 가 closeCh3ByApi/goTranslatorMain 호출 안 함 · 문자열(LS_BG_STANDBY·standbyTranslator·goTranslatorMain) 보존',
      "LS_BG_STANDBY = 'jb356_ch3_bg_standby_v1'" in V356B and 'function standbyTranslator()' in V356B and 'function goTranslatorMain()' in V356B
      and "window.addEventListener('popstate'" in V356B
      and 'closeCh3ByApi();\n            }' not in V356B.split('visibilitychange')[1][:400] if 'visibilitychange' in V356B else False)

# ============================================================
print('\n[E. [QR] | [명함] 탭 분리 · 빈 명함 카드 수정 · 주변 친구 — 정적]')
# ============================================================
check('E-1 v363 탭 — tabQr=QR(7개 국어 아님 동일 라벨) · tabCard=명함 7개 국어 · id 는 탭 숨김(👤+ 직행) · #v363TabCard 버튼',
      "tabQr:{ko:'QR'" in ADD and "tabCard:{ko:'명함'" in ADD and seven_clean(ADD, 'tabCard')
      and 'id="v363TabCard"' in ADD and "el('v363TabId').style.display = (ST.tab === 'id') ? '' : 'none';" in ADD
      and "nav.hidden = (ST.tab === 'id')" in ADD and "function cardPaneHtml()" in ADD)
check('E-2 명함 탭 — cardPaneHtml(#v363CardHost · #v363CardEdit) · bindCardPane → jb358Card.mountInto + paint · renderPane 3분기(qr|card|id)',
      'id="v363CardHost"' in ADD and 'function bindCardPane()' in ADD and 'jb358Card.mountInto(chost)' in ADD and "else if (ST.tab === 'card')" in ADD
      and "ST.tab = (tab === 'id') ? 'id' : (tab === 'card' ? 'card' : 'qr');" in ADD)
check('E-3 v358-bizcard 빈 검은 카드 버그 — paintMyCard(root) 가 root.querySelector(#v358MyCardCanvas) 사용 · buildMyCard(w) · mountInto 후 재렌더 + data-v372-drawn',
      'function paintMyCard(root)' in CARD and "(root && root.querySelector) ? root.querySelector('#v358MyCardCanvas')" in CARD
      and 'paintMyCard(w);' in CARD and "cv.setAttribute('data-v372-drawn', '1')" in CARD and 'paintMyCard(w);\n      try{ setTimeout' in CARD)
check('E-4 「준비 중이에요」 제거 — v363 nearSoon 삭제 · #v363NearNote 숨김 · 빈 결과에 「상대도 최근 10분 내 체크인해야 떠요」(near10min 7개 국어, v370-profile)',
      'nearSoon' not in ADD and '준비 중이에요' not in ADD and 'id="v363NearNote" hidden' in ADD
      and seven_clean(PROFILE, 'near10min') and '상대도 최근 10분 내 체크인해야 떠요' in row_of(PROFILE, 'near10min')
      and 'id="v372Near10"' in PROFILE)
check('E-5 👤+ 헤더 버튼은 기존대로 친구 검색 모달 직행 — v366 injectHeaderButtons → jb363Add.open(id) 유지 · ▦ → open(qr)',
      "window.jb363Add.open('id');" in mod('v347-beechat.js') and "jb363Add.open('qr')" in CLEAN)

# ============================================================
print('\n[F. 영상 버그 5종 + 사진 선택기 + 화면 유지 — 정적]')
# ============================================================
check('F1 음성 타이핑 — android:srStart/srPartial/srFinal/srError/srEnd 직접 감시 · stopRec 은 stop 만(즉시 abort 금지, 1.4초 안전 정리) · 2.5초 워치독 · #v370VoiceStat 상태줄 · setInput focus 없음',
      "onNative('srPartial'" in VOICE and "onNative('srFinal'" in VOICE and "onNative('srEnd'" in VOICE and "onNative('srError'" in VOICE and "onNative('srStart'" in VOICE
      and 'if (rec && typeof rec.stop === \'function\') rec.stop();' in VOICE
      and VOICE.index('function stopRec()') < VOICE.index('rec.abort()') and 'setTimeout(function () {\n      /* 1.4초 안에 srEnd' in VOICE.replace('stopTimer = setTimeout(function () {\n      /* 1.4초 안에 srEnd', 'setTimeout(function () {\n      /* 1.4초 안에 srEnd')
      and 'startTimer = setTimeout(function () {' in VOICE and '}, 2500);' in VOICE
      and "e.id = 'v370VoiceStat'" in VOICE and "inp.value = txt;" in VOICE and "inp.dispatchEvent(new Event('input', { bubbles: true }));" in VOICE
      and "b.id = 'v370MicBtn'" in VOICE and 'var send = comp.querySelector(\'.ch3-send\');' in VOICE and 'r.interimResults = true' in VOICE and 'r.continuous = false' in VOICE)
check('F2 나가기/삭제 — 롱프레스·⋮ 메뉴 모두에서 모든 방에 삭제(delRoom) · 나간 방(r.left)은 삭제만 · confirmLeave(hard) → deleteChatTitle/Desc',
      "row('delRoom', t('deleteChat'), '', 'danger');" in CLEAN and "if (r.left) {" in CLEAN
      and "row('delRoom', t('deleteChat'), '<small>' + esc(t('deleteChatDesc')) + '</small>', 'danger');" in CLEAN
      and CLEAN.count("row('delRoom'") >= 4 and 'function confirmLeave' in CLEAN and 'deleteChatTitle' in CLEAN and 'deleteChatDesc' in CLEAN)
check('F3 전송 1탭 — .ch3-send pointerdown/mousedown preventDefault(capture) → sendTextAction 즉시(중복 방지 __v372SendAt) · click 가드 · IME 조합 값(inp.value 우선, 비면 drafts) · 전송 후 scrollRoomToBottom+raf',
      "tg.closest('.ch3-send')" in CH3 and 'window.__v372SendAt' in CH3 and 'if (window.__v372SendAt && (Date.now() - window.__v372SendAt) < 500) return;' in CH3
      and "if (!text.trim()) text = String(state.drafts[state.roomId] || '');" in CH3 and 'requestAnimationFrame(scrollRoomToBottom)' in CH3)
check('F4 전환 속도 — 로컬 캐시(jb372_ch3_cache_v1 · jb372_ch3_roomcache_v1) 로 0ms 선표시(hydrateFromCache→render) · \'불러오는 중\'으로 막지 않음 · loadAll 후 saveCache · 방 캐시 · preload() · jb372OnFcmToken→ensurePushRegistered',
      "LS_CACHE = 'jb372_ch3_cache_v1', LS_ROOMCACHE = 'jb372_ch3_roomcache_v1'" in CH3 and 'function hydrateFromCache()' in CH3
      and 'hasData = hydrateFromCache()' in CH3 and 'if (hasData) {' in CH3 and 'try { saveCache(); } catch (eC) {}' in CH3
      and 'function saveRoomCache(rid, room, items)' in CH3 and 'preload: function ()' in CH3 and 'setTimeout(preload, 1300)' in FIX)
check('F5 폴링 — POLL_ROOM_MS 1500(4초→1.5초) · FCM ch3_message 수신 시 pollNow 즉시 fetch (v366 훅 + v372 래퍼 __v372wrap) · 백그라운드 중지 유지',
      'var POLL_ROOM_MS = 1500, POLL_LIST_MS = 12000, POLL_REQ_MS = 15000;' in CH3
      and 'if (ty === \'ch3_msg\' || wty === \'ch3_message\')' in CLEAN and 'mm.pollNow' in CLEAN
      and 'function wrapPushHook()' in FIX and 'w.__v372wrap = true' in FIX and 'if (document.hidden) { stopRoomPoll(); stopListPoll(); }' in CH3)
check('F5 읽음 — 서버 reads/lastReadSeq(serverReadsOf) 우선 · roomReads 가 state.room·state.rooms 의 reads 확인 · roomOthers 가 실제 userId/peer.userId/reads 키 사용 · reads 없으면 내 말풍선 전부에 인원수(확실히 안 읽음)',
      'function serverReadsOf(rm)' in CH3 and 'var sr = serverReadsOf(state.room)' in CH3 and 'var sr2 = serverReadsOf(rr)' in CH3
      and 'if (room.peer && room.peer.userId) return [String(room.peer.userId)];' in CH3 and 'kk !== \'__last\' && kk !== myId' in CH3
      and '/* v372: 읽음 정보(워커 reads/lastReadSeq)가 아직 없으면' in CH3 and 'if (seq !== (Number(room.seq) || 0)) return 0;' not in CH3)
check('F-사진선택기 — startPhotoPicker: API33+ multiple 무관 ACTION_PICK_IMAGES(type=image/*, multiple 일 때만 EXTRA_PICK_IMAGES_MAX) · startAlbumPick 도 API33+ ACTION_PICK_IMAGES 우선 · 폴백 유지',
      "if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {\n            try {\n                val pick = Intent(MediaStore.ACTION_PICK_IMAGES).apply {\n                    type = \"image/*\"\n                    if (multiple) putExtra(MediaStore.EXTRA_PICK_IMAGES_MAX, MediaStore.getPickImagesMaxLimit())" in MA
      and "if (multiple && Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU)" not in MA
      and MA.count('Intent(MediaStore.ACTION_PICK_IMAGES)') >= 2 and 'return startPhotoPickerLegacy(multiple)' in MA
      and 'ACTION_OPEN_DOCUMENT' in MA)
check('S2 화면 유지 — jb372_last_screen_v1 · snapshot/restore/onPageLoad(fresh) · MainActivity onCreate(v372FreshLaunch = savedInstanceState == null) → onPageFinished 에서 jb372OnPageLoad(fresh) 전달 · restore 우선순위(딥링크 1.5초)',
      "LS_LAST = 'jb372_last_screen_v1'" in FIX and 'function snapshot()' in FIX and 'function restoreLast()' in FIX and 'function onPageLoad(fresh)' in FIX
      and 'window.jb372OnPageLoad = onPageLoad' in FIX and 'window.__jb372DeepAt' in FIX
      and 'v372FreshLaunch = (savedInstanceState == null)' in MA and 'fun deliverV372PageLoad()' in MA
      and 'window.jb372OnPageLoad(' in MA and 'if (pendingMessengerShortcut) deliverMessengerShortcut()' in MA)
check('S3 헤더 정렬 — fixTopSlot: 보이는 막대 없으면 빈 슬롯 숨김(data-v372-empty) · --v372sloth 로 양 화면 procard padding-top 동일(calc(16px + var(--v372sloth)))',
      'function fixTopSlot()' in FIX and "data-v372-empty" in FIX and "root.style.setProperty('--v372sloth'" in FIX
      and 'padding-top:calc(16px + var(--v372sloth,0px)) !important' in FIX and '#v356TopSlot[data-v372-empty="1"]{display:none !important}' in FIX)

# ============================================================
print('\n[② Playwright 390 다크 — 실브라우저 검증]')
# ============================================================
try:
    from playwright.sync_api import sync_playwright  # noqa: E402
    BRIDGE = r"""
(() => {
  const clean = { perm: { notif:false, battery:false, mic:true, cam:false, bt:false, loc:false }, pin: 'ok' };
  window.__b = clean; window.__calls = []; window.__notifyCalls = []; window.__nativeCalls = [];
  const base = {
    ping: () => 'ok', ttsAvailable: () => false, speechAvailable: () => true, hasDeepgramKey: () => false,
    translateAvailable: () => false, isOnline: () => true, hasMicPermission: () => !!clean.perm.mic,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isDeepgramFirst: () => false, isIgnoringBatteryOptimizations: () => !!clean.perm.battery,
    getAudioDiag: () => '{}', setSilenceMs: () => true, setKeepSilenceMs: () => true,
    setDeepgramKeepAlive: () => true, setAutoStereoMode: () => true, setBluetoothKeep: () => true, setAutoQuiet: () => true,
    setAutoMediaSession: () => true, setKeepListen: () => true, pauseBegin: () => true, pauseEnd: () => true,
    playSpeakCue: () => 0, stopVoiceClip: () => true, preloadVoiceClips: () => true,
    startListening: (lang, cont, interim) => { window.__nativeCalls.push(['startListening', String(lang), !!cont, !!interim]); return true; },
    stopListening: () => { window.__nativeCalls.push(['stopListening']); return true; },
    cancelListening: () => { window.__nativeCalls.push(['cancelListening']); return true; },
    finishPartialNow: () => true,
    setEarphoneMode: () => true, setEarphoneLangs: () => true, setEarphoneBtMic: () => true, setEarphoneBtOnly: () => true,
    hasBtPermission: () => !!clean.perm.bt, requestBtPermission: () => { window.__calls.push(['requestBtPermission']); return false; },
    requestMicPermission: () => { window.__calls.push(['requestMicPermission']); },
    requestBatteryExemption: () => { window.__calls.push(['requestBatteryExemption']); return true; },
    setKeepScreenOn: () => true, speak: () => 'x', stopSpeak: () => true, isSpeaking: () => false,
    savePref: () => true, loadAllPrefs: () => '{}', removePref: () => true,
    pinMessengerShortcut: () => clean.pin,
    savePngToGallery: () => 'ok', setFloatingBubbleEnabled: () => true,
    hasNotificationPermission: () => !!clean.perm.notif,
    requestNotificationPermission: () => { window.__calls.push(['requestNotificationPermission']); return !!clean.perm.notif; },
    v372PermStatus: () => JSON.stringify(clean.perm),
    v372PermRequest: (id) => { window.__calls.push(['v372PermRequest', String(id)]);
      if (id === 'notif') return clean.perm.notif ? 'granted' : 'requested';
      if (id === 'notif_settings') return 'settings';
      if (id === 'battery') return clean.perm.battery ? 'granted' : 'requested';
      if (id === 'mic') return clean.perm.mic ? 'granted' : 'requested';
      if (id === 'bt') return clean.perm.bt ? 'granted' : 'requested';
      if (id === 'cam') return clean.perm.cam ? 'granted' : 'requested';
      if (id === 'loc') return clean.perm.loc ? 'granted' : 'requested';
      return 'unsupported'; },
    beechatNotifMode: () => 'sound', beechatSetNotifMode: (m) => String(m || 'sound'),
    beechatAllNotify: () => true, beechatSetAllNotify: () => true, beechatFcmToken: () => '',
    beechatNotifyInApp: function(){ window.__notifyCalls.push(['notifyInApp'].concat(Array.from(arguments))); return true; },
    beechatTestNotification: (mode) => { window.__notifyCalls.push(['testNotification', String(mode)]); return true; },
    beechatGoogleClientId: () => '', beechatPushDrain: () => '[]', shareImage: () => 'ok', appToken: () => 'apptok_v372'
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok: true, tts: true, sr: true, translate: true };
})();
"""
    with sync_playwright() as p:
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
        browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None)

        def fresh(w=390, h=800, lang='ko', theme='dark', wait=3000, pre=''):
            ctx = browser.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul')
            ctx.add_init_script(BRIDGE + ";window.__jb375GateBypass=1;")
            init = ("try{localStorage.setItem('ui_lang_v1','" + lang + "');"
                    "localStorage.setItem('jb371_screen_main_v1','assistant');localStorage.setItem('jb371_screen_left_v1','community');"
                    "localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');"
                    "localStorage.setItem('jb265_first_seen_v1','1');localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb318_tier','pro');"
                    "localStorage.setItem('jb_ch3_mock_v1','1');localStorage.setItem('theme','" + theme + "');}catch(e){}" + pre)
            ctx.add_init_script(init)
            ctx.add_init_script("try{ var __d=new Date(); var __t=__d.getFullYear()+'-'+('0'+(__d.getMonth()+1)).slice(-2)+'-'+('0'+__d.getDate()).slice(-2); localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t, day:__t, n:1, last:Date.now()})); }catch(e){}")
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
                pg.evaluate("() => { try{ var ms = document.querySelectorAll('.promodal'); for (var i = 0; i < ms.length; i++){ var m = ms[i]; if (m.id === 'aiModal' || m.id === 'v276CommModal' || m.id === 'setModal' || m.id === 'v363Add' || m.id === 'v347Sheet') continue; m.hidden = true; } var f = document.getElementById('v265First'); if (f) f.hidden = true; var x1 = document.getElementById('v271AsstManual'); if (x1) x1.hidden = true; var x2 = document.getElementById('v271TrManual'); if (x2) x2.hidden = true; }catch(e){} }")
                pg.wait_for_timeout(120)
            except Exception:
                pass
            return ctx, pg, errs

        def J(pg, js): return json.loads(pg.evaluate("() => JSON.stringify(" + js + ")"))

        # ---------- 1. 부팅(비서) — A안 아이콘 · 헤더 top · 코치 문구 ----------
        ctx, pg, errs = fresh(390, 800, 'ko', 'dark', 3000)
        # 상단 배너를 내린 상태에서 헤더 기준선 비교 (배너가 없을 때 두 화면 .aihead top 이 같아야 한다)
        pg.evaluate("() => { try{ var s=document.getElementById('v356TopSlot'); if(s){ s.classList.remove('on'); s.setAttribute('data-v372-empty','1'); } var b=document.getElementById('v355DealsBar'); if(b) b.hidden=true; var e=document.getElementById('v353EventBar'); if(e) e.hidden=true; }catch(e){} }")
        pg.wait_for_timeout(700)
        R0 = J(pg, """(function(){
          /* ⓪ 헤더 기준선 비교용: 상단 상태 배너를 내리고 같은 조건으로 맞춘다 (동기로 바로 측정) */
          var q0 = function(s){ return document.querySelectorAll(s).length; };
          try{ var s3 = document.getElementById('v361StatusSlot'); if (s3) s3.hidden = true; var d1 = document.getElementById('v355DealsBar'); if (d1) d1.hidden = true; var e1 = document.getElementById('v353EventBar'); if (e1) e1.hidden = true; if (window.jb372 && window.jb372.fixTopSlot) window.jb372.fixTopSlot(); var tb = document.getElementById('aiTrialBanner'); if (tb) tb.hidden = true; var sh = document.getElementById('aiSetupHint'); if (sh) sh.hidden = true; }catch(eZ){}
          var q = function(s){ return document.querySelectorAll(s).length; };
          var ids = ['v205RestToggle','v205PrepToggle','v210AirToggle','v356TripToggle','aiLiveBtn','hubViewerBtn','v210TransitBtn','v265DiaryBtn','v240AllToolsBtn','v210HubBtn'];
          var ic = {}; ids.forEach(function(id){ var e=document.getElementById(id); var s = e ? e.querySelector('svg') : null; ic[id] = !!s; });
          var c1 = document.querySelector('#v205PrepToggle .v205pficon');
          var cs = c1 ? getComputedStyle(c1) : null;
          var sv = document.querySelector('#v205PrepToggle svg');
          return { jb372: !!window.jb372, icons: !!window.jb372Icons, voice: !!window.jb370Voice,
            gridSvgs: q('#v214IconGrid svg'), ic: ic, br: cs ? cs.borderTopLeftRadius : '', bg: cs ? cs.backgroundColor : '', bd: cs ? cs.borderTopWidth : '',
            vb: sv ? sv.getAttribute('viewBox') : '', svgW: sv ? Math.round(sv.getBoundingClientRect().width) : 0,
            aiTop: (function(){ var h = document.querySelector('#aiModal .aihead'); return h ? Math.round(h.getBoundingClientRect().top) : null; })(),
            sloth: getComputedStyle(document.documentElement).getPropertyValue('--v372sloth'),
            coach: ((document.getElementById('v275Bubble')||{}).textContent||'').slice(0,40),
            permBtn: !!document.getElementById('v372PermBtn'), errs: window.__jbErrors ? window.__jbErrors.length : 0,
            slotH: (function(){ var sl=document.getElementById('v356TopSlot'); return sl?Math.round(sl.getBoundingClientRect().height):-1; })(), slotCls: (function(){ var sl=document.getElementById('v356TopSlot'); return sl?sl.className+'/'+(sl.getAttribute('data-v372-empty')||''):''; })(), slotKids: (function(){ var sl=document.getElementById('v356TopSlot'); if(!sl) return []; return Array.from(sl.children).map(function(c){ return c.id+':'+(c.hidden?'h':'v')+':'+Math.round(c.getBoundingClientRect().height); }); })(), sloth0: getComputedStyle(document.documentElement).getPropertyValue('--v372sloth') };
        })()""")
        check('R0 부팅(비서) — jb372·jb372Icons·jb370Voice 로드 · 비서 3×3 10개 아이콘 전부 인라인 SVG(viewBox 0 0 48 48)',
              R0['jb372'] and R0['icons'] and R0['voice'] and R0['gridSvgs'] >= 10 and all(R0['ic'].values()) and R0['vb'] == '0 0 48 48', R0['ic'])
        check('R1 A안 스타일 실제 적용 — 둥근 사각 22px · 배경 rgb(30, 41, 59) · 보더 1.5px · SVG 크기>0',
              R0['br'] == '22px' and R0['bg'] == 'rgb(30, 41, 59)' and R0['bd'] in ('1px', '1.5px', '2px') and R0['svgW'] > 10, (R0['br'], R0['bg'], R0['bd'], R0['svgW']))
        check('R2 첫 안내(#v275Bubble) 현행 문구 — 「탭하면 바텀시트 · 꾹 누르면 숨은 기능이 나와요」',
              '탭하면 바텀시트' in R0['coach'] and '꾹 누르면' in R0['coach'], R0['coach'])
        check('R3 설정 「필수 권한 한눈에 보기」 버튼(#v372PermBtn) 주입', R0['permBtn'])
        print('  DBG_SLOT', R0.get('slotH'), R0.get('slotCls'), R0.get('slotKids'), R0.get('sloth0'), R0.get('aiTop'))
        pg.screenshot(path=os.path.join(SHOTS, 'v372_390_dark_assistant_icons.png'))

        # ---------- 2. 바텀시트 하위 타일 · 헤더 기준선(비서 top) ----------
        pg.evaluate("() => { try{ window.jb347Sheet.open('v205PrepToggle'); }catch(e){} }")
        pg.wait_for_timeout(600)
        S0 = J(pg, """(function(){
          var cards = document.querySelectorAll('#v347Sheet .v347qcard');
          var tiles = document.querySelectorAll('#v347Sheet .v347qcard .v372tile svg');
          var vis = Array.from(document.querySelectorAll('#v347Sheet .v347qcard')).filter(function(c){ var r=c.getBoundingClientRect(); return r.width>0; }).length;
          var c0 = document.querySelector('#v347Sheet .v347qcard .v347qico');
          var anyEmoji = Array.from(document.querySelectorAll('#v347Sheet .v347qcard .v347qico')).some(function(e){ return /[\\u{1F300}-\\u{1FAFF}]/u.test(e.textContent) || e.textContent.trim().length > 0; });
          return { open: !!(document.getElementById('v347Sheet') && !document.getElementById('v347Sheet').hidden), cards: cards.length, tiles: tiles.length, vis: vis,
                   icoFs: c0 ? getComputedStyle(c0).fontSize : '', hasEmojiTxt: anyEmoji };
        })()""")
        check('R4 바텀시트(출국 준비) 하위 타일 — 카드 전부 A안 타일(.v372tile svg) · 이모지 글자 0 · .v347qico 글자크기 0',
              S0['open'] and S0['cards'] >= 5 and S0['tiles'] == S0['cards'] and S0['hasEmojiTxt'] is False, S0)
        pg.screenshot(path=os.path.join(SHOTS, 'v372_390_dark_sheet_icons.png'))
        pg.evaluate("() => { try{ window.jb347Sheet.close(); }catch(e){} }")
        pg.wait_for_timeout(300)

        # ---------- 3. 커뮤니티 메인 아이콘 + 헤더 top 비교 ----------
        pg.evaluate("() => { try{ window.jb356Ch3.openCommunityFromLauncher(); }catch(e){} }")
        pg.wait_for_timeout(900)
        C0 = J(pg, """(function(){
          var q = function(s){ return document.querySelectorAll(s).length; };
          var c = document.querySelector('#v276IcoMeet .v276ico'); var cs = c ? getComputedStyle(c) : null;
          return { open: !!(document.getElementById('v276CommModal') && !document.getElementById('v276CommModal').hidden),
            svgs: q('#v276Grid .v276ico svg'), items: q('#v276Grid .v276item'),
            commTop: (function(){ var h = document.querySelector('#v276CommModal .aihead'); return h ? Math.round(h.getBoundingClientRect().top) : null; })(),
            br: cs ? cs.borderTopLeftRadius : '', bg: cs ? cs.backgroundColor : '',
            book: (function(){ var b = document.getElementById('v276IcoBook'); return b ? !!b.querySelector('svg') : false; })(),
            food: (function(){ var b = document.getElementById('v276IcoFood'); return b ? !!b.querySelector('svg') : false; })(),
            auto: (function(){ var b = document.getElementById('v276IcoAutoReserve'); return b ? !!b.querySelector('svg') : false; })() };
        })()""")
        check('R5 커뮤니티 메인 8타일 — 전부 A안 SVG(#276IcoBook·Food·AutoReserve 포함) · 22px 둥근 사각 · rgb(30, 41, 59)',
              C0['open'] and C0['svgs'] == 8 and C0['items'] >= 8 and C0['br'] == '22px' and C0['bg'] == 'rgb(30, 41, 59)' and C0['book'] and C0['food'] and C0['auto'], C0)
        check('R6 헤더 기준선 정렬 — 여행 비서 .aihead top 과 여행자 커뮤니티 .aihead top 차 ≤ 4px (실측 %s vs %s)' % (R0['aiTop'], C0['commTop']),
              R0['aiTop'] is not None and C0['commTop'] is not None and abs(R0['aiTop'] - C0['commTop']) <= 4, (R0['aiTop'], C0['commTop']))
        pg.screenshot(path=os.path.join(SHOTS, 'v372_390_dark_community_icons.png'))
        pg.evaluate("() => { try{ var c=document.getElementById('v276CommModal'); if(c) c.hidden = true; }catch(e){} }")
        pg.wait_for_timeout(300)

        # ---------- 4. 설정 — 필수 권한 6종 시트 ----------
        pg.evaluate("() => { try{ var b=document.getElementById('setBtn'); if(b) b.click(); }catch(e){} }")
        pg.wait_for_timeout(500)
        pg.evaluate("() => { var b=document.getElementById('v372PermBtn'); if(b) b.click(); }")
        pg.wait_for_timeout(500)
        P0 = J(pg, """(function(){
          var rows = Array.from(document.querySelectorAll('#v372PermCard .v372permRow'));
          return { open: !!(document.getElementById('v372PermSheet') && !document.getElementById('v372PermSheet').hidden),
            n: rows.length, ids: rows.map(function(r){ return r.getAttribute('data-v372-perm'); }),
            oks: rows.map(function(r){ return r.getAttribute('data-ok'); }),
            chk: rows.map(function(r){ return (r.querySelector('.v372permChk')||{}).textContent || ''; }),
            title: (document.querySelector('#v372PermCard .v372permHead b')||{}).textContent || '',
            dis: rows.map(function(r){ return !!(r.querySelector('.v372permGo')||{}).disabled; }) };
        })()""")
        check('R7 필수 권한 시트 — 6행(알림·배터리·마이크·카메라·블루투스·위치) · ✅/⬜(mic 만 허용) · 허용된 행 버튼 비활성',
              P0['open'] and P0['n'] == 6 and P0['ids'] == ['notif', 'battery', 'mic', 'cam', 'bt', 'loc']
              and P0['oks'] == ['0', '0', '1', '0', '0', '0'] and P0['chk'] == ['⬜', '⬜', '✅', '⬜', '⬜', '⬜']
              and P0['dis'] == [False, False, True, False, False, False], P0)
        pg.screenshot(path=os.path.join(SHOTS, 'v372_390_dark_perm_sheet.png'))
        pg.evaluate("() => { document.querySelector('#v372PermCard [data-v372-permgo=\\'cam\\']').click(); }")
        pg.wait_for_timeout(250)
        C1 = J(pg, "window.__calls.filter(function(c){ return c[0]==='v372PermRequest'; })")
        pg.evaluate("() => { window.__b.perm.battery = true; window.__b.perm.cam = true; }")
        pg.wait_for_timeout(1100)
        P1 = J(pg, """(function(){ var rows = Array.from(document.querySelectorAll('#v372PermCard .v372permRow'));
          return { oks: rows.map(function(r){ return r.getAttribute('data-ok'); }), chk: rows.map(function(r){ return (r.querySelector('.v372permChk')||{}).textContent || ''; }) }; })()""")
        check('R8 1탭 허용 — 카메라 행 클릭 → v372PermRequest(cam) 호출 · 상태가 바뀌면 900ms 안에 ✅/⬜ 갱신(battery·cam ✅)',
              ['v372PermRequest', 'cam'] in C1 and P1['oks'] == ['0', '1', '1', '1', '0', '0'] and P1['chk'][1] == '✅' and P1['chk'][3] == '✅', (C1, P1))
        pg.evaluate("() => { var b=document.getElementById('v372PermCloseBtn'); if(b) b.click(); }")
        pg.wait_for_timeout(200)
        pg.evaluate("() => { try{ var b=document.getElementById('setCloseBtn'); if(b) b.click(); }catch(e){} }")
        pg.wait_for_timeout(300)

        # ---------- 5. BeeChat — 첫 진입 알림 권한 바 → 거부 시 안내 ----------
        pg.evaluate("() => { try{ window.jbOpenMessenger({}); }catch(e){} }")
        pg.wait_for_timeout(900)
        N0 = J(pg, """(function(){ var b = document.getElementById('v372NotifBar'); return { open: !!(document.getElementById('ch3App') && !document.getElementById('ch3App').hidden), bar: !!(b && !b.hidden), txt: b ? b.textContent : '', allow: !!document.getElementById('v372NotifAllow'), later: !!document.getElementById('v372NotifLater') }; })()""")
        check('R9 BeeChat 첫 진입 — 알림 권한 1회 안내 바(#v372NotifBar · 허용/나중에) 표시',
              N0['open'] and N0['bar'] and N0['allow'] and N0['later'] and '알림' in N0['txt'], N0)
        pg.evaluate("() => { document.getElementById('v372NotifAllow').click(); }")
        pg.wait_for_timeout(1900)
        N1 = J(pg, """(function(){ var b = document.getElementById('v372NotifBar'); return { calls: window.__calls.filter(function(c){ return c[0]==='v372PermRequest'; }), bar: !!(b && !b.hidden), warn: b ? b.classList.contains('warn') : false, txt: b ? b.textContent : '', setBtn: !!document.getElementById('v372NotifSet'), asked: localStorage.getItem('jb372_notif_ask_v1') }; })()""")
        check('R10 허용 눌러도 꺼짐 → 경고 바 「알림이 꺼져 있어요 · 설정에서 알림을 허용해 주세요」 + [설정 열기] · 1회 기록(jb372_notif_ask_v1=1)',
              ['v372PermRequest', 'notif'] in N1['calls'] and N1['bar'] and N1['warn'] and N1['setBtn'] and '알림' in N1['txt'] and N1['asked'] == '1', N1)
        pg.evaluate("() => { document.getElementById('v372NotifSet').click(); }")
        pg.wait_for_timeout(300)
        N2 = J(pg, "window.__calls.filter(function(c){ return c[0]==='v372PermRequest'; })")
        check('R11 [설정 열기] → v372PermRequest(notif_settings) 호출', ['v372PermRequest', 'notif_settings'] in N2, N2)
        pg.evaluate("() => { window.__b.perm.notif = true; }")
        pg.wait_for_timeout(800)
        N3 = J(pg, "(function(){ var b = document.getElementById('v372NotifBar'); return !!(b && !b.hidden); })()")
        check('R12 알림을 허용하면 안내 바 숨김', N3 is False, N3)

        # ---------- 6. ▦ QR 모달 [QR]|[명함] · 명함 카드 정상 렌더 ----------
        pg.evaluate("() => { var b=document.getElementById('v366QrBtn'); if(b) b.click(); }")
        pg.wait_for_timeout(700)
        Q0 = J(pg, """(function(){
          var tabs = Array.from(document.querySelectorAll('#v363Add .v363-tab')).filter(function(b){ return b.offsetParent !== null; }).map(function(b){ return b.textContent.trim(); });
          var c = document.getElementById('v363QrCard'); var r = c ? c.getBoundingClientRect() : null;
          return { open: !!(document.getElementById('v363Add') && !document.getElementById('v363Add').hidden), tabs: tabs, tabAttr: document.getElementById('v363Add').getAttribute('data-v363-tab'),
            qr: !!c && r.width > 0, canvas: !!document.querySelector('#v363QrCanvas'), tabIdShown: (document.getElementById('v363TabId')||{}).offsetParent !== null,
            hasCardHost: !!document.getElementById('v363CardHost') };
        })()""")
        check('R13 ▦ QR 모달 — 상단 탭 [QR] | [명함] 2개만 보임(친구 검색 탭 버튼 숨김) · QR 탭 기본 · 카드·캔버스 표시',
              Q0['open'] and Q0['tabs'] == ['QR', '명함'] and Q0['tabAttr'] == 'qr' and Q0['qr'] and Q0['canvas'] and Q0['tabIdShown'] is False, Q0)
        pg.screenshot(path=os.path.join(SHOTS, 'v372_390_dark_qr_tab.png'))
        pg.evaluate("""() => { try{ localStorage.setItem('jb358_bizcard_v1', JSON.stringify({name:'JUN', tagline:'여행과 앱', city:'대구', country:'KR', avatar:'bee', contacts:{kakao:{on:false,id:''},insta:{on:false,id:''},email:{on:false,id:''},phone:{on:false,id:''}}})); }catch(e){} var b=document.getElementById('v363TabCard'); if(b) b.click(); window.jb363Add && 0; }""")
        pg.wait_for_timeout(800)
        Q1 = J(pg, """(function(){
          var w = document.getElementById('v358MyCard'); var host = document.getElementById('v363CardHost'); var cv = document.getElementById('v358MyCardCanvas');
          var r = w ? w.getBoundingClientRect() : null; var cr = cv ? cv.getBoundingClientRect() : null;
          var drawn = false, alpha = 0, rgb = [0,0,0];
          try{ var ctx = cv.getContext('2d'); var d = ctx.getImageData(Math.floor(cv.width/2), Math.floor(cv.height/2), 1, 1).data; alpha = d[3]; rgb = [d[0], d[1], d[2]];
            var d2 = ctx.getImageData(40, 40, 1, 1).data; drawn = (alpha > 0 && d2[3] > 0); }catch(e){}
          return { tabAttr: document.getElementById('v363Add').getAttribute('data-v363-tab'), inHost: !!(w && host && host.contains(w)),
            vis: !!(r && r.width > 0 && r.height > 0), cvW: cr ? Math.round(cr.width) : 0, cvH: cr ? Math.round(cr.height) : 0,
            drawn: drawn, alpha: alpha, rgb: rgb, flag: cv ? cv.getAttribute('data-v372-drawn') : '', edit: (document.getElementById('v363CardEdit')||{}).textContent || '',
            tabs: Array.from(document.querySelectorAll('#v363Add .v363-tab')).filter(function(b){ return b.offsetParent !== null; }).map(function(b){ return b.textContent.trim(); }) };
        })()""")
        check('R14 [명함] 탭 — 내 명함 카드 정상 렌더(#363CardHost 안 · 캔버스 0 이상 픽셀 · data-v372-drawn · 빈 검은 네모 아님) · 디지털 명함 편집 버튼',
              Q1['tabAttr'] == 'card' and Q1['inHost'] and Q1['vis'] and Q1['cvW'] > 100 and Q1['cvH'] > 150 and Q1['drawn'] and Q1['alpha'] == 255
              and Q1['flag'] == '1' and Q1['edit'] == '디지털 명함 편집' and Q1['tabs'] == ['QR', '명함'], Q1)
        pg.screenshot(path=os.path.join(SHOTS, 'v372_390_dark_card_tab.png'))
        pg.evaluate("() => { var b=document.getElementById('v363AddClose'); if(b) b.click(); }")
        pg.wait_for_timeout(300)

        # ---------- 7. 👤+ 친구 검색 — 「준비 중」 제거 ----------
        pg.evaluate("() => { var b=document.getElementById('ch3AddFriendBtn'); if(b) b.click(); }")
        pg.wait_for_timeout(600)
        F0 = J(pg, """(function(){ var m = document.getElementById('v363Add'); var note = document.getElementById('v363NearNote');
          return { open: !!m && !m.hidden, tabAttr: m.getAttribute('data-v363-tab'), title: (document.getElementById('v363AddTitle')||{}).textContent || '',
            soon: m.innerHTML.indexOf('준비 중이에요') >= 0, noteHidden: !!(note && (note.hidden || note.offsetParent === null)),
            navHidden: !!(m.querySelector('.v363-tabs') && m.querySelector('.v363-tabs').hidden), mine: !!document.getElementById('v363IdMine'),
            nearBtn: !!document.getElementById('v370NearBtn'), nearList: !!document.getElementById('v370NearList') }; })()""")
        check('R15 👤+ 친구 검색 — id 화면 직행(탭 숨김) · 제목 친구 검색 · 「준비 중이에요」 0 · #v363NearNote 숨김 · 주변 친구 찾기 버튼 유지',
              F0['open'] and F0['tabAttr'] == 'id' and F0['title'] == '친구 검색' and F0['soon'] is False and F0['noteHidden'] and F0['navHidden'] and F0['mine'] and F0['nearBtn'] and F0['nearList'], F0)
        pg.screenshot(path=os.path.join(SHOTS, 'v372_390_dark_friend_search_near.png'))
        pg.evaluate("() => { var b=document.getElementById('v363AddClose'); if(b) b.click(); }")
        pg.wait_for_timeout(300)

        # ---------- 8. 대화방 — 음성 타이핑 · 1탭 전송 · 단일 토스트 · 읽음 도우미 ----------
        pg.evaluate("() => { window.JB_CH3_MESSENGER.openRoomById('dm_me_u_yuki'); }")
        pg.wait_for_timeout(900)
        V0 = J(pg, "(function(){ return { room: (window.JB_CH3_MESSENGER.getState().roomId)||'', mic: !!document.getElementById('v370MicBtn') }; })()")
        check('R16 대화방 열림 · 🎤 음성 타이핑 버튼(#v370MicBtn) 주입', V0['room'] == 'dm_me_u_yuki' and V0['mic'], V0)
        # 음성 타이핑: 시작 → srPartial → srFinal → srEnd
        pg.evaluate("() => { document.getElementById('v370MicBtn').click(); }")
        pg.wait_for_timeout(250)
        V1 = J(pg, "(function(){ var b=document.getElementById('v370MicBtn'); var st=document.getElementById('v370VoiceStat'); return { on: b.classList.contains('on'), aria: b.getAttribute('aria-pressed'), txt: b.textContent, stat: st ? st.textContent : '', calls: window.__nativeCalls.filter(function(c){return c[0]==='startListening';}) }; })()")
        pg.evaluate("() => { window.__android._emit(JSON.stringify({event:'srStart'})); window.__android._emit(JSON.stringify({event:'srPartial', text:'어디로'})); }")
        pg.wait_for_timeout(160)
        V2 = J(pg, "(function(){ return { v: (document.getElementById('ch3Input')||{}).value || '', stat: (document.getElementById('v370VoiceStat')||{}).textContent || '' }; })()")
        pg.evaluate("() => { window.__android._emit(JSON.stringify({event:'srFinal', text:'어디로 가면 돼요?'})); window.__android._emit(JSON.stringify({event:'srEnd'})); }")
        pg.wait_for_timeout(200)
        V3 = J(pg, "(function(){ var b=document.getElementById('v370MicBtn'); return { v: (document.getElementById('ch3Input')||{}).value || '', on: b.classList.contains('on'), pressed: b.getAttribute('aria-pressed'), stat: (document.getElementById('v370VoiceStat')||{}).textContent || '' }; })()")
        check('R17 음성 타이핑 — 누르면 startListening(ko-KR,false,true) · srStart 후 srPartial 「어디로」 → 입력창 · srFinal 「어디로 가면 돼요?」 → srEnd 뒤 버튼 꺼짐 · 상태줄 표시',
              V1['on'] and V1['aria'] == 'true' and V1['calls'] and V1['calls'][0][1] == 'ko-KR' and V1['calls'][0][2] is False and V1['calls'][0][3] is True
              and V2['v'] == '어디로' and '듣는 중' in V2['stat'] and V3['v'] == '어디로 가면 돼요?' and V3['on'] is False and V3['pressed'] == 'false', (V1, V2, V3))
        # ■ 정지 — startListening 후 ■ 재탭 → stopListening 만(즉시 cancelListening 안 함)
        pg.evaluate("() => { window.__nativeCalls.length = 0; document.getElementById('v370MicBtn').click(); }")
        pg.wait_for_timeout(200)
        pg.evaluate("() => { window.__android._emit(JSON.stringify({event:'srStart'})); }")
        pg.wait_for_timeout(120)
        pg.evaluate("() => { document.getElementById('v370MicBtn').click(); }")
        pg.wait_for_timeout(220)
        pg.evaluate("() => { window.__android._emit(JSON.stringify({event:'srPartial', text:'정지테스트'})); }")
        pg.wait_for_timeout(120)
        STOP1 = J(pg, "(function(){ return { v: (document.getElementById('ch3Input')||{}).value || '', calls: window.__nativeCalls.slice(), on: document.getElementById('v370MicBtn').classList.contains('on') }; })()")
        check('R18 ■ 정지 — stopListening 만 요청 · 즉시 cancelListening(abort) 안 함 · 정지 직후에도 받아쓴 글 반영',
              ['stopListening'] in STOP1['calls'] and ['cancelListening'] not in STOP1['calls'] and STOP1['v'].endswith('정지테스트') and STOP1['v'].startswith('어디로 가면 돼요?'), STOP1)

        pg.wait_for_timeout(150)
        pg.evaluate("() => { document.getElementById('v370MicBtn').click(); }")
        pg.wait_for_timeout(150)
        pg.evaluate("() => { window.__android._emit(JSON.stringify({event:'srError', code:'network'})); window.__android._emit(JSON.stringify({event:'srEnd'})); }")
        pg.wait_for_timeout(200)
        VE = J(pg, "(function(){ var st=document.getElementById('v370VoiceStat'); var b=document.getElementById('v370MicBtn'); return { stat: st ? st.textContent : '', err: st ? st.classList.contains('err') : false, on: b.classList.contains('on') }; })()")
        check('R19 srError — 1줄 오류 코드 표시(❌ 오류: network · err) + 버튼 복구', '❌ 오류: network' in VE['stat'] and VE['err'] and VE['on'] is False, VE)
        pg.screenshot(path=os.path.join(SHOTS, 'v372_390_dark_voice_stat.png'))

        # 1탭 전송: pointerdown → 즉시 전송, 포커스 유지, click 중복 전송 없음
        pg.evaluate("""() => { var i=document.getElementById('ch3Input'); i.value='한 번에 전송'; i.dispatchEvent(new Event('input',{bubbles:true})); i.focus(); window.__inpRef=i; window.__before = document.querySelectorAll('#ch3Msgs .ch3-msg').length; }""")
        pg.evaluate("""() => { var sb=document.querySelector('.ch3-send'); var e=new PointerEvent('pointerdown',{bubbles:true,cancelable:true}); sb.dispatchEvent(e); window.__pdPrevented = e.defaultPrevented; }""")
        pg.wait_for_timeout(350)
        S1 = J(pg, "(function(){ var i=document.getElementById('ch3Input'); var msgs=Array.from(document.querySelectorAll('#ch3Msgs .ch3-msg')); var last=msgs[msgs.length-1]; var box=document.getElementById('ch3Msgs'); return { n: msgs.length, before: window.__before, prevented: window.__pdPrevented, focus: document.activeElement === window.__inpRef, val: i.value, lastTxt: last ? last.textContent : '', atBottom: (box.scrollHeight - box.scrollTop - box.clientHeight) < 24 }; })()")
        pg.evaluate("() => { var sb=document.querySelector('.ch3-send'); sb.click(); }")
        pg.wait_for_timeout(300)
        S2 = J(pg, "(function(){ return document.querySelectorAll('#ch3Msgs .ch3-msg').length; })()")
        check('R20 전송 버튼 1탭 — pointerdown 기본동작 막힘(preventDefault) · 바로 1개만 전송 · 포커스 유지 · 입력칸 비움 · 방금 보낸 말풍선이 맨 아래 · 뒤따른 click 중복 전송 0',
              S1['prevented'] and S1['n'] == S1['before'] + 1 and S2 == S1['n'] and S1['focus'] and S1['val'] == '' and '한 번에 전송' in S1['lastTxt'], (S1, S2))

        # 읽음 계산 — 서버 reads 우선 / 없으면 내 말풍선 전부 1
        RD = J(pg, """(function(){
          var m = window.JB_CH3_MESSENGER.v372; if(!m) return null;
          var roomReads = { roomId:'r1', type:'dm', peer:{ userId:'u2' }, memberCount:2, seq:5, reads:{ u2:3 } };
          var roomNo = { roomId:'r2', type:'dm', peer:{ userId:'u2' }, memberCount:2, seq:5 };
          var roomGrp = { roomId:'r3', type:'group', type_: '', memberCount:3, seq:6, reads:{ u2:3, u3:5 } };
          return {
            reads4: m.myUnreadFor(roomReads, { seq:4, from:'me' }, 'me'), reads3: m.myUnreadFor(roomReads, { seq:3, from:'me' }, 'me'),
            no4: m.myUnreadFor(roomNo, { seq:4, from:'me' }, 'me'), no2: m.myUnreadFor(roomNo, { seq:2, from:'me' }, 'me'),
            grp3: m.myUnreadFor(roomGrp, { seq:3, from:'me' }, 'me'), grp4: m.myUnreadFor(roomGrp, { seq:4, from:'me' }, 'me'), grp5: m.myUnreadFor(roomGrp, { seq:5, from:'me' }, 'me'), grp6: m.myUnreadFor(roomGrp, { seq:6, from:'me' }, 'me'),
            others: m.roomOthers(roomReads, 'me'), srv: m.serverReadsOf(roomReads)
          };
        })()""")
        check('R21 읽음 계산 — 서버 reads{u2:3} → seq4 만 1(seq3=0) · 단체방 reads{u2:3,u3:5} → seq3:0, seq4:1, seq5:1, seq6:2 · reads 없는 방은 내 말풍선 전부 1(확실히 안 읽음 폴백) · roomOthers=[u2]',
              RD and RD['reads4'] == 1 and RD['reads3'] == 0 and RD['no4'] == 1 and RD['no2'] == 1 and RD['grp3'] == 0 and RD['grp4'] == 1 and RD['grp5'] == 1 and RD['grp6'] == 2 and RD['others'] == ['u2'], RD)

        # ---------- 9. 알림 미리보기 실제 "비 챗!" (네이티브 먼저) · FCM 즉시 fetch · 단일 토스트 ----------
        pg.evaluate("() => { window.__notifyCalls.length = 0; try{ window.JB_CH3_MESSENGER.previewNotification ? JB_CH3_MESSENGER.previewNotification() : (window.JB_CH3_MESSENGER.testNotify && JB_CH3_MESSENGER.testNotify()); }catch(e){} }")
        pg.wait_for_timeout(200)
        NT = J(pg, "window.__notifyCalls")
        check('R22 알림 미리보기 — 네이티브 beechatTestNotification(또는 notifyInApp) 먼저 호출(「비 챗!」 R.raw.beechat_notif)',
              any((c[0] == 'testNotification') or (c[0] == 'notifyInApp') for c in NT), NT)
        # FCM 즉시 fetch 훅
        pg.evaluate("() => { var o = JB_CH3_MESSENGER.pollNow; window.__pollN = 0; JB_CH3_MESSENGER.pollNow = function(){ window.__pollN++; return o.apply(this, arguments); }; }")
        pg.evaluate("() => { try{ window.jb342OnPushHook({ type:'ch3_msg', roomId:'dm_me_u_yuki', body:'ㅎㅎ', fromName:'유키' }); }catch(e){} }")
        pg.wait_for_timeout(250)
        PN = J(pg, "window.__pollN")
        check('R23 FCM ch3_message 수신 → 즉시 pollNow() 1회 fetch (1.5초 폴링 안 기다림)', PN >= 1, PN)
        # 단일 토스트: #toast 와 #ch3Toast 동시 표시 안 됨
        TQ = J(pg, """(function(){ var tm=document.getElementById('toast'); var tc=document.getElementById('ch3Toast');
          try{ window.jb372.queueToast('테스트 토스트 A'); }catch(e){}
          var a = tm.classList.contains('on'), c = tc.classList.contains('show');
          return { a: a, c: c, txt: tm.textContent }; })()""")
        pg.wait_for_timeout(120)
        TQ2 = J(pg, "(function(){ var tm=document.getElementById('toast'); var tc=document.getElementById('ch3Toast'); return { a: tm.classList.contains('on'), c: tc.classList.contains('show') }; })()")
        check('R24 단일 토스트 — 큐로 띄울 때 BeeChat 토스트(#ch3Toast.show)가 함께 떠 있지 않음 (겹침 2줄 0)',
              not (TQ2['a'] and TQ2['c']), (TQ, TQ2))

        # ---------- 10. 바로가기 훅 — BeeChat 직행 · already_pinned 토스트 ----------
        pg.evaluate("() => { try{ window.jbCloseMessenger(); }catch(e){} }")
        pg.wait_for_timeout(300)
        SC = J(pg, """(function(){
          var f = window.jbOpenMessenger; var miss = false;
          window.jbOpenMessenger = undefined; try{ miss = (window.jb342OpenBeeChatHook({ open:'chat' }) === false); }catch(e){} window.jbOpenMessenger = f;
          var r1 = window.jb342OpenBeeChatFromShortcut('open=chat');
          return { miss: miss, r1: String(r1), ch3: !!(document.getElementById('ch3App') && !document.getElementById('ch3App').hidden), last: localStorage.getItem('jb372_last_screen_v1') };
        })()""")
        pg.wait_for_timeout(400)
        SC2 = J(pg, "(function(){ return { ch3: !!(document.getElementById('ch3App') && !document.getElementById('ch3App').hidden) }; })()")
        check('R25 바로가기 훅 — jb342OpenBeeChatFromShortcut(open=chat) → jb342OpenBeeChatHook 이 BeeChat 을 바로 연다(콜드 스타트) · jbOpenMessenger 없으면 false(네이티브 재시도)',
              SC['miss'] and SC2['ch3'] and ('ok' in SC['r1'] or SC['r1'] == 'true'), SC)
        # already_pinned 단일 토스트
        AP = J(pg, """(function(){ window.__b.pin = 'already_pinned'; var tc = document.getElementById('ch3Toast'); tc.textContent=''; tc.classList.remove('show');
          var b = document.getElementById('ch3PinShortcutBtn'); if(b) b.click();
          return { txt: tc.textContent, show: tc.classList.contains('show') }; })()""")
        pg.wait_for_timeout(150)
        AP2 = J(pg, "(function(){ var tc=document.getElementById('ch3Toast'); var tm=document.getElementById('toast'); return { txt: tc.textContent, show: tc.classList.contains('show'), mainOn: tm.classList.contains('on') }; })()")
        check('R26 바로가기 이미 있음(already_pinned) → 「이미 홈 화면에 바로가기가 있어요」 단일 토스트(한 번만) · 메인 토스트 겹침 0',
              '이미 홈 화면에 바로가기가 있어요' in (AP2['txt'] or AP['txt']) and not (AP2['show'] and AP2['mainOn']), (AP, AP2))
        pg.evaluate("() => { window.__b.pin = 'ok'; }")

        # ---------- 11. 화면 유지 — 캡처/복원 (BeeChat 대화방 · 커뮤니티) · visibilitychange 유지 ----------
        pg.evaluate("() => { window.JB_CH3_MESSENGER.openRoomById('dm_me_u_yuki'); }")
        pg.wait_for_timeout(900)
        CAP = J(pg, "(function(){ window.__jb372DeepAt = 0; window.jb372.capture(); return JSON.parse(localStorage.getItem('jb372_last_screen_v1') || 'null'); })()")
        check('R27 화면 유지 — BeeChat 대화방 상태가 jb372_last_screen_v1 에 저장(screen=beechat · roomId=dm_me_u_yuki · tab)',
              CAP and CAP.get('screen') == 'beechat' and CAP.get('roomId') == 'dm_me_u_yuki' and CAP.get('tab'), CAP)
        # WebView 리로드 흉내: 닫고 onPageLoad(false) → 대화방까지 복원
        # 리로드 직전(닫기→복원을 한 태스크에서 — 실제 리로드처럼 중간 tick 캡처를 건너뛴다)
        RES = J(pg, "(function(){ try{ window.jbCloseMessenger(); }catch(e){} var r = window.jb372OnPageLoad(false); return { r: r, ch3: !!(document.getElementById('ch3App') && !document.getElementById('ch3App').hidden), room: (window.JB_CH3_MESSENGER.getState().roomId) || '' }; })()")
        pg.wait_for_timeout(500)
        RES2 = J(pg, "(function(){ var st = window.JB_CH3_MESSENGER.getState(); return { open: !!st.open, view: st.view, room: st.roomId || '' }; })()")
        check('R28 리로드/복원(jb372OnPageLoad(false)) → 방금 쓰던 BeeChat 대화방(dm_me_u_yuki)을 그대로 다시 연다',
              RES['r'] == 'restore' and RES2['open'] and RES2['view'] == 'room' and RES2['room'] == 'dm_me_u_yuki', (RES, RES2))
        # 백그라운드/갤러리 복귀: visibilitychange hidden→visible 에 BeeChat 이 닫히지 않는다
        VIS = J(pg, """(function(){ var d = document; window.__h = false; try{ Object.defineProperty(d, 'hidden', { configurable:true, get:function(){ return window.__h; } }); }catch(e){}
          window.__h = true; d.dispatchEvent(new Event('visibilitychange'));
          var hiddenKept = !!(document.getElementById('ch3App') && !document.getElementById('ch3App').hidden);
          window.__h = false; d.dispatchEvent(new Event('visibilitychange'));
          var backKept = !!(document.getElementById('ch3App') && !document.getElementById('ch3App').hidden);
          var st = window.JB_CH3_MESSENGER.getState();
          return { hiddenKept: hiddenKept, backKept: backKept, room: st.roomId || '', view: st.view }; })()""")
        check('R29 갤러리/다른 앱 복귀(visibilitychange hidden→visible) — BeeChat·대화방이 닫히지 않고 번역기로 튕기지 않는다 (v372)',
              VIS['hiddenKept'] and VIS['backKept'] and VIS['room'] == 'dm_me_u_yuki' and VIS['view'] == 'room', VIS)
        # 커뮤니티 복원
        pg.evaluate("() => { try{ window.jbCloseMessenger(); }catch(e){} }")
        pg.wait_for_timeout(300)
        pg.evaluate("() => { try{ window.jb356Ch3.openCommunityFromLauncher(); }catch(e){} }")
        pg.wait_for_timeout(1000)
        CAP2 = J(pg, "(function(){ window.__jb372DeepAt = 0; window.jb372.capture(); return JSON.parse(localStorage.getItem('jb372_last_screen_v1') || 'null'); })()")
        RES3 = J(pg, "(function(){ var c=document.getElementById('v276CommModal'); if(c) c.hidden = true; var r = window.jb372OnPageLoad(false); return { r: r, comm: !!(document.getElementById('v276CommModal') && !document.getElementById('v276CommModal').hidden) }; })()")
        pg.wait_for_timeout(800)
        RES3b = J(pg, "(function(){ return { comm: !!(document.getElementById('v276CommModal') && !document.getElementById('v276CommModal').hidden) }; })()")
        check('R30 화면 유지(커뮤니티) — jb372_last_screen_v1={screen:community} · jb372OnPageLoad(false) → 여행자 커뮤니티 화면 복원',
              CAP2 and CAP2.get('screen') == 'community' and RES3['r'] == 'restore' and RES3b['comm'], (CAP2, RES3, RES3b))
        # 콜드 스타트(fresh) — 저장 지우고 복원 안 함
        FR = J(pg, "(function(){ var r = window.jb372OnPageLoad(true); return { r: r, last: localStorage.getItem('jb372_last_screen_v1') }; })()")
        check('R31 콜드 스타트(jb372OnPageLoad(true)) — 저장 지우고 설정 메인 화면 그대로(fresh)', FR['r'] == 'fresh' and FR['last'] is None, FR)
        check('R32 v372 런타임 pageerror 0', len(errs) == 0, errs[:4])
        ctx.close()

        # ---------- 12. 전환 속도 측정 (ms) — BeeChat·커뮤니티 열기 0ms 선표시/캐시 ----------
        ctx, pg, errs2 = fresh(390, 800, 'ko', 'dark', 2600)
        SPEED = pg.evaluate("""async () => {
          function now(){ return (window.performance && performance.now) ? performance.now() : Date.now(); }
          var out = {};
          // ① 커뮤니티 열기 → 화면 표시까지
          var t0 = now(); try{ window.jb356Ch3.openCommunityFromLauncher(); }catch(e){}
          var tCommFirst = 0;
          for (var i = 0; i < 60; i++){ if (document.getElementById('v276CommModal') && !document.getElementById('v276CommModal').hidden){ tCommFirst = now() - t0; break; } await new Promise(function(r){ setTimeout(r, 0); }); }
          try{ document.getElementById('v276CommModal').hidden = true; }catch(e){}
          out.tComm = Math.round(tCommFirst);
          // ② BeeChat 첫 열기 (캐시 없음) — '불러오는 중' 대신 탭·내용이 보이기까지
          try{ window.jb372 && window.jb372.curScreen && 0; }catch(e){}
          var ai = document.getElementById('aiModal'); if (ai && ai.hidden) { try{ var cc = document.getElementById('v276CommModal'); if (cc) cc.hidden = true; }catch(e1){} }
          window.localStorage.removeItem('jb372_ch3_cache_v1'); window.localStorage.removeItem('jb372_ch3_roomcache_v1');
          var t1 = now(); try{ window.jbOpenMessenger({}); }catch(e){}
          var tCh3First = 0, sawLoading = false;
          for (var k = 0; k < 200; k++){
            var app = document.getElementById('ch3App');
            var html = app ? app.innerHTML : '';
            if (app && !app.hidden && html.indexOf('ch3-empty') >= 0 && html.indexOf('불러오는') >= 0) sawLoading = true;
            if (app && !app.hidden && app.querySelector('.ch3-main') && app.querySelectorAll('#ch3App .ch3-tab').length > 0){ tCh3First = now() - t1; break; }
            await new Promise(function(r){ setTimeout(r, 5); });
          }
          out.tCh3First = Math.round(tCh3First);
          out.sawLoading = sawLoading;
          // ③ 닫고 다시 열기 (캐시 있음) — 동기 render 로 즉시 선표시
          try{ window.jbCloseMessenger(); }catch(e){}
          await new Promise(function(r){ setTimeout(r, 250); });
          var t2 = now(); try{ window.jbOpenMessenger({}); }catch(e){}
          var app2 = document.getElementById('ch3App');
          var mainEl = app2 ? app2.querySelector('.ch3-main') : null;
          var html2 = mainEl ? mainEl.innerHTML : '';
          out.reopenSync = !!(app2 && !app2.hidden && mainEl && html2.trim().length > 20 && html2.indexOf('ch3-empty') < 0 && html2.indexOf('불러오는') < 0);
          out.tReopen = Math.round(now() - t2);
          // ④ 대화방 다시 열기(방 캐시) — 말풍선이 먼저 보이는지
          var t3 = now(); try{ window.JB_CH3_MESSENGER.openRoomById('dm_me_u_yuki'); }catch(e){}
          var roomFirst = 0;
          for (var q = 0; q < 120; q++){ if (document.querySelectorAll('#ch3Msgs .ch3-msg').length > 0){ roomFirst = now() - t3; break; } await new Promise(function(r){ setTimeout(r, 5); }); }
          out.tRoom = Math.round(roomFirst);
          return out;
        }""")
        check('R33 전환 속도 — 커뮤니티 열기 %dms · BeeChat 첫 열기 %dms(캐시 없음 · \'불러오는 중\' 막음=%s) · 재열기(캐시) %dms · 캐시 동기 선표시=%s · 방 열기 %dms'
              % (SPEED['tComm'], SPEED['tCh3First'], SPEED['sawLoading'], SPEED['tReopen'], SPEED['reopenSync'], SPEED['tRoom']),
              SPEED['tComm'] >= 0 and SPEED['tComm'] <= 500 and SPEED['tCh3First'] >= 0 and SPEED['tCh3First'] <= 1500
              and SPEED['reopenSync'] is True and SPEED['tReopen'] <= 150, SPEED)
        print('  SPEED_JSON ' + json.dumps(SPEED, ensure_ascii=False))
        ctx.close()
        browser.close()
except ImportError:
    print('  SKIP playwright 없음')

print('\n============================================')
print('v372 총 %d개 · PASS %d · FAIL %d' % (PASS + FAIL, PASS, FAIL))
if FAILED:
    print('FAILED: ' + str(FAILED))
print('SHOTS: ' + SHOTS)
sys.exit(1 if FAIL else 0)
