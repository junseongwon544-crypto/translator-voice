#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v369 검사 — June bee v369 (1.0.173 / versionCode 369) — 🐝 BeeChat 실시간 폴링 · 보내기 즉시 말풍선 · ◀ 뒤로가기 · 알림음/FCM 타입
  A. 대화방 폴링 (4초 · GET /ch3/rooms/:id/messages?since=<seq>&limit=50) · 중복 id/seq 무시 · readRoom · 바닥일 때만 스크롤 · paintRoomTranslations 재실행 · 타이머 하나만 · 정리
  B. 목록 12초 폴링 · 친구 요청 15초 폴링 · 친구 요청 배지 max(counts.requests, state.requests.length) · mock 에선 폴링 안 함
  C. 보낸 뒤 낙관적 말풍선 즉시 표시 — textarea 노드·포커스 유지 (reloadRoom 전체 재렌더 없음) · enterkeyhint/inputmode · .ch3-send 44px·touch-action
  D. ◀ 뒤로가기 — 대화방이면 번역기로 나가지 않고 목록 탭 · 시트/모달 먼저 닫기 · 헤더 ✕ 는 번역기 복귀 유지
  E. 앱 안 알림음/진동 — notifyMode · 방 알림 · 전체 알림 존중 (AndroidBridge.beechatNotifyInApp) · FCM 푸시 타입 매핑 · push/register 앱 시작 시
  F. v364 위치 카드 → Google Maps 내비게이션 모드(driving + dir_action=navigate) · v361 @ID 서버 복원 · @ID 30일 쿨다운(nextChangeAt·canChange) · v363 친구 검색 탭 2섹션 · 친구 탭 메인 검색 박스/헤더 돋보기 제거 · 👤+ → 친구 검색 탭
  G. v358 내 명함 시트 — 저장/⬇️ 내려받기/📤 공유 3버튼 한 줄 · toast z-index 가 시트 위 · 공유는 AndroidBridge.shareImage 먼저
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v369_realtime_polling.py
"""
import json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = os.path.join(os.path.dirname(ROOT), 'v369-shots')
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
import hashlib

html = open(INDEX, encoding='utf-8').read()
NOTICES = mod('notices.js')
GRADLE_TXT = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
MANIFEST = open(os.path.join(ROOT, 'android/app/src/main/AndroidManifest.xml'), encoding='utf-8').read()
V160 = mod('v160-i18n.js'); V349F = mod('v349-fixes.js'); V342B = mod('v342-beechat-error-report.js')
CH3 = mod('ch3-messenger.js'); BECHAT = mod('v356-beechat.js'); CLEAN = mod('v366-beechat-clean.js')
BRIDGE_JS = mod('v342-beechat-native-bridge.js'); V347B = mod('v347-beechat.js'); LOC = mod('v364-location.js')
IDJS = mod('v361-beechat-id.js'); ADD = mod('v363-beechat-add.js'); CARD = mod('v358-bizcard.js'); AUTH = mod('v367-beechat-auth.js')
KT_DIR = os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice')
NOTIF_KT = open(os.path.join(KT_DIR, 'BeeChatNotifications.kt'), encoding='utf-8').read()
MAIN_KT = open(os.path.join(KT_DIR, 'MainActivity.kt'), encoding='utf-8').read()
FCM_KT = open(os.path.join(KT_DIR, 'BeeChatMessagingService.kt'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

# ============================================================
print('\n[⓪ 버전 1.0.173 / 369 · index 용량 · 미러 · 권한 · esprima · 공지]')
# ============================================================
check('⓪-1 build.gradle.kts versionCode 382 · versionName "1.0.182"',
      re.search(r'versionCode\s*=\s*382\b', GRADLE_TXT) is not None and 'versionName = "1.0.182"' in GRADLE_TXT)
check('⓪-2 index.html 버전 — 1.0.173 푸터 2곳 · V265_VERSION 176 · V265_VERSION_CODE 369 · 1.0.168 잔존 0',
      html.count('June bee Version 1.0.182') == 2
      and "var V265_VERSION = '1.0.' + '182', V265_VERSION_CODE = 382;" in html
      and "if(!ver) ver = '1.0.' + '182';" in html and '1.0.168' not in html)
check('⓪-3 v160 appVersion 1.0.173 (7개) · v349 verFallback 1.0.173 · v342 오류보고 1.0.173/369',
      V160.count('June bee Version 1.0.182') == 7 and 'June bee Version 1.0.182' in V349F
      and "var VERSION = '1.0.182', VERSION_CODE = 382;" in V342B)
check('⓪-4 모듈 VERSION 369 — var VERSION = 369 · version: 369 · 잔존 VERSION = 368 0',
      'var VERSION = 373;' in ADD and 'var VERSION = 373;' in IDJS and 'var VERSION = 373;' in AUTH
      and all(('var VERSION = 368;' not in mod(f)) and ('version: 368,' not in mod(f)) and ('version: 368 ' not in mod(f))
              for f in os.listdir(MOD_DIR) if f.endswith('.js')))
size = len(html.encode('utf-8'))
check('⓪-5 index.html ≤ 4,290,000 B (%d B · 여유 %d B) · 신규 script 태그 0' % (size, 4290000 - size),
      size <= 4290000 and '<script src="modules/v369' not in html)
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
print('\n[① 정적 — 폴링 · 낙관적 전송 · 뒤로가기 · 알림 · Kotlin]')
# ============================================================
check('①-1 ch3-messenger — getMessagesSince: /messages?since=<n>&limit=50 · 주기 상수 1500(v372)·12000·15000',
      "/messages?since=' + encodeURIComponent(Number(since) || 0) + '&limit=50'" in CH3
      and 'var POLL_ROOM_MS = 1500, POLL_LIST_MS = 12000, POLL_REQ_MS = 15000;' in CH3)
check('①-2 [v379] 방 폴링 — 중복 id/seq 체크(appendMessages) · readRoom · 바닥일 때만 스크롤(isMsgsAtBottom) · added>0 || readChanged(읽음 변화) 일 때 다시 그림 · paintRoomTranslations 재실행',
      'function appendMessages(items)' in CH3 and "if ((mid && seenId[mid]) || (sq > 0 && seenSeq[sq])) continue;" in CH3
      and 'await api().readRoom(rid);' in CH3 and 'function isMsgsAtBottom()' in CH3 and 'if (added > 0 && atBottom) scrollRoomToBottom();' in CH3
      and 'var readChanged = (roomReadSig(state.room) !== prevReadSig);' in CH3 and 'if (added > 0 || readChanged) {' in CH3
      and "jb347Ch3.paintRoomTranslations === 'function'" in CH3 and 'paintRoomTranslations: paintRoomTranslations' in V347B)
check('①-3 타이머 정리 — closeApp · roomBack · visibilitychange · document.hidden · 타이머 하나(syncPolls 가 먼저 stop)',
      'function syncPolls()' in CH3 and 'stopRoomPoll(); stopListPoll();' in CH3
      and "function closeApp() {\n    stopRoomPoll(); stopListPoll();" in CH3
      and "document.addEventListener('visibilitychange', function () {\n        if (document.hidden) { stopRoomPoll(); stopListPoll(); }" in CH3
      and 'state.open && !isMock() && !document.hidden' in CH3)
check('①-4 mock 모드에선 폴링 안 함 (canPollNow → !isMock() · openApp 끝 syncPolls)',
      'state.open && !isMock() && !document.hidden' in CH3 and 'try { syncPolls(); } catch (ePoll0) {}' in CH3)
check('①-5 목록 12초(rooms) · 친구 탭 15초(friends/requests) · 변화 있을 때만 render (roomsSig · reqSig)',
      "listPollTimer = setInterval(function () { pollListOnce(); }, POLL_LIST_MS);" in CH3
      and "if (state.tab === 'friends') reqPollTimer = setInterval(function () { pollReqOnce(); }, POLL_REQ_MS);" in CH3
      and 'if (roomsSig() !== before) render();' in CH3 and 'if (reqSig() !== beforeSig) render();' in CH3
      and "var r = await api().getFriendRequests();" in CH3)
check('①-6 친구 요청 배지 = Math.max(effectiveRequestCount(), state.requests.length)',
      'var reqN = Math.max(effectiveRequestCount(), (state.requests || []).length);' in CH3)
check('①-7 낙관적 표시 — sendTextAction 이 res.message 를 state.messages 에 push(중복 체크) · reloadRoom 전체 재렌더 없음 · paintRoomMessages(메시지 목록만)',
      'var msg = res.message || null;' in CH3 and 'if (!dup) state.messages.push(msg);' in CH3 and 'paintRoomMessages();' in CH3
      and "state.focusInput = true; await reloadRoom(false); return; }" in CH3 and 'settleTmp(msg, false)' in CH3
      and "state.busy = false;\n        /* v369 낙관적 표시" in CH3)
check('①-8 입력창 유지 — enterkeyhint="send" · inputmode="text" · .ch3-send 44px · touch-action:manipulation',
      'enterkeyhint="send" inputmode="text" autocomplete="off"' in CH3
      and '.ch3-send{flex:none;height:44px;min-height:44px;' in CH3 and 'touch-action:manipulation;-webkit-tap-highlight-color:transparent' in CH3
      and '.ch3-composer textarea{flex:1;min-height:44px;' in CH3)
check('①-9 ◀ 뒤로가기 — popstate 가 ch3BackStep() 로 시트/모달 닫기·대화방→목록 먼저, 그 다음에야 standbyTranslator()',
      'function ch3BackStep()' in BECHAT and 'if(ch3BackStep()) return;' in BECHAT
      and 'standbyTranslator();\n        }\n      });' in BECHAT
      and "typeof window.JB_CH3_MESSENGER.back === 'function') return !!window.JB_CH3_MESSENGER.back();" in BECHAT
      and "window.jb366UI.isSheetOpen" in BECHAT and "window.jb363Add.isOpen" in BECHAT)
check('①-10 ch3-messenger backAction — 시트 닫기(v377 프로필 편집이면 친구 추가 복귀) → 대화방이면 goRoomBack(목록 탭 · refreshRooms · render) · ✕(closeApp)는 그대로 번역기 복귀',
      'function backAction()' in CH3 and "if (state.sheet) {" in CH3
      and "var wasPE1 = !!(state.sheet && state.sheet.type === 'profileEdit');" in CH3 and 'if (wasPE1) returnToAddAfterProfile();' in CH3
      and "if (state.view === 'room') { goRoomBack(); return true; }" in CH3 and 'back: backAction,' in CH3
      and "if (act === 'close') { closeApp(); return; }" in CH3 and "if(tg.closest('.ch3-header [data-act=\"close\"]')" in BECHAT)
check('①-11 앱 안 알림 — notifyIncoming 이 notifyMode · 방 muted/notify:false/request · allNotify=false 존중 · AndroidBridge.beechatNotifyInApp',
      'function notifyIncoming(roomId, title, body, msgId)' in CH3 and 'if (state.allNotify === false) return false;' in CH3
      and "r.muted || r.notify === false || r.state === 'request'" in CH3
      and 'var mode = state.notifyMode || \'sound\';' in CH3
      and "B.beechatNotifyInApp(mode, String(title || 'BeeChat'), String(body || ''), String(msgId || ''))" in CH3)
check('①-12 v342 브리지 — 워커 FCM 타입 매핑(ch3_message→ch3_msg · ch3_friend_request→ch3_note · ch3_friend_accept/ch3_request_accepted→ch3_accept) · workerType 보존 · 기존 ch3_msg/ch3_note 폴백 유지',
      "ch3_message: 'ch3_msg'" in BRIDGE_JS and "ch3_friend_request: 'ch3_note'" in BRIDGE_JS
      and "ch3_friend_accept: 'ch3_accept', ch3_request_accepted: 'ch3_accept'" in BRIDGE_JS
      and "if (data.workerType == null) data.workerType = data.type || '';" in BRIDGE_JS
      and "data.type === 'ch3_msg' || data.type === 'ch3_note'" in BRIDGE_JS
      and 'function notifyInApp(mode, title, body, msgId)' in BRIDGE_JS and 'beechatNotifyInApp' in BRIDGE_JS and 'notifyInApp: notifyInApp,' in BRIDGE_JS)
check('①-13 v366 푸시 훅 — ch3_friend_request/ch3_friend_accept/ch3_request_accepted 처리 · allNotify/방 muted/request 차단 유지 · 통과 시 토스트 + notifyIncoming(소리·진동)',
      "wty === 'ch3_friend_accept' || wty === 'ch3_request_accepted'" in CLEAN and "wty === 'ch3_friend_request'" in CLEAN
      and 'if(st.allNotify === false) return false;' in CLEAN and "r.muted || r.notify === false || r.state === 'request'" in CLEAN
      and "mm.notifyIncoming(rid, 'BeeChat', body || label" in CLEAN)
check('①-14 push/register 보장 — ensurePushRegistered (앱 시작 openApp · 6시간 스로틀 · fcmToken 있을 때 registerPush)',
      'function ensurePushRegistered()' in CH3 and "window.jb342.fcmToken()" in CH3
      and 'window.jb342.registerPush(apiToken())' in CH3 and 'try { ensurePushRegistered(); } catch (ePush0) {}' in CH3)
check('①-15 v364 위치 — gmapDirUrl = travelmode=driving & dir_action=navigate · 카드 링크·미니 지도 버튼 모두 같은 함수',
      "function gmapDirUrl(loc){ return 'https://www.google.com/maps/dir/?api=1&destination=' + Number(loc.lat) + ',' + Number(loc.lng) + '&travelmode=driving&dir_action=navigate'; }" in LOC
      and LOC.count('gmapDirUrl(') >= 4 and 'travelmode=walking' not in LOC)
c16 = ("if(st.view !== 'room' && st.tab === 'friends'){\n        try{ var oldBox = el('v361SearchBox');" in IDJS
       and 'function restoreHandleFromProfile()' in IDJS and 'setMyHandle(sh, true);' in IDJS and 'applyServerIdState(p)' in IDJS
       and "try{ restoreHandleFromProfile(); }catch(eRes){}" in IDJS)
check('①-16 v361 — 친구 탭 검색 박스 주입 제거(injectAll 에서 #v361SearchBox 치움) · 서버 프로필 handle 복원(restoreHandleFromProfile · setMyHandle(sh,true) · applyServerIdState)', c16)
check('①-17 v361 @ID 30일 쿨다운 — nextChangeAt 있으면 그때까지 잠금·남은 일수 한 줄(stLockedDays 7개 국어) · 지나면 변경 가능 · canChange 필드 · 필드 없으면 changedCount>=1 폴백',
      'var nx = Number(o.nextChangeAt || 0);\n    if(nx > 0) return Date.now() < nx;' in IDJS
      and "if(o.canChange === true) return false;" in IDJS and 'return getChangedCount() >= 1;' in IDJS
      and "['nextChangeAt', 'nextAllowedAt'," in IDJS and "stLockedDays:{ko:'{n}일 뒤에 변경할 수 있어요'" in IDJS
      and 'return tr(\'stLockedDays\', { n: days });' in IDJS)
check('①-18 v363 — (v372 스펙) 탭 [QR]|[명함] 분리 + 친구 검색 pane 2섹션 · 「준비 중」 문구 제거 · #v363IdInput·#v363IdMine 유지 · 👤+ → open(\'id\')',
      "tabId:{ko:'친구 검색', en:'Friend search'" in ADD and "tabQr:{ko:'QR'" in ADD and "tabCard:{ko:'명함'" in ADD
      and "secFindById:{ko:'ID로 찾기'" in ADD and "secFindNear:{ko:'주변 친구 찾기'" in ADD
      and 'nearSoon' not in ADD and "nearEmptyNote:{ko:'상대도 최근 10분 내 체크인해야 떠요'" in ADD
      and 'id="v363TabCard"' in ADD and 'id="v363SecId"' in ADD and 'id="v363SecNear"' in ADD and 'id="v363IdInput"' in ADD and 'id="v363IdMine"' in ADD
      and "window.jb363Add.open('id'); }" in V347B)
check('①-19 헤더 돋보기 숨김(V370_SEARCH_BTN=false · v366SearchBtn 만들지 않고 옛 버튼은 제거) · 코드는 남김 · QR·친구 추가·설정 그대로',
      'var V370_SEARCH_BTN = false;' in CLEAN and 'if(V370_SEARCH_BTN && !el(\'v366SearchBtn\')){' in CLEAN
      and "else if(!V370_SEARCH_BTN){ var b1old = el('v366SearchBtn');" in CLEAN and "id = 'v366QrBtn'" in CLEAN)
check('①-19c v366-exit.js — 방→목록(back) 먼저 · assistantPrevScreen · v348-meet #v348CreateBtn 없음(위 v366MakeRoomBtn 하나)',
      'function assistantPrevScreen()' in mod('v366-exit.js') and 'JB_CH3_MESSENGER.back()) return true;' in mod('v366-exit.js')
      and 'id="v348CreateBtn"' not in mod('v348-meet.js') and 'window.jb348Meet.openSheet === \'function\') window.jb348Meet.openSheet(\'create\')' in mod('v366-groups.js')
      and 'v366MakeRoomBtn' in mod('v366-groups.js'))
check('①-20 v361 handleRule = 4~12자 만 (7개 국어) · stInvalid 유지',
      "handleRule:{ko:'4~12자', en:'4–12 characters', ja:'4〜12文字', zh:'4~12位', th:'4–12 ตัวอักษร', vi:'4–12 ký tự', es:'4–12 caracteres'}" in IDJS
      and "stInvalid:{ko:'영문 소문자·숫자·밑줄(_) 4~12자로 만들어 주세요'" in IDJS)
check('①-21 v358 명함 시트 — 버튼 3개 한 줄(저장 #v358cmSavePng · ⬇️ 내려받기 #v358cmDownload · 📤 공유 #v358cmShare) + 닫기 · 저장=saveCardOnly(앱 저장) · 내려받기=savePng(PNG) · 공유=shareCard(sharing 은 AndroidBridge.shareImage 먼저)',
      'id="v358cmSavePng"' in CARD and 'id="v358cmDownload"' in CARD and 'id="v358cmShare"' in CARD
      and 'grid-template-columns:1fr 1fr 1fr' in CARD and 'function saveCardOnly()' in CARD
      and "wire('v358cmSavePng', function(){ saveCardOnly(); });" in CARD and "wire('v358cmDownload', function(){ savePng(); });" in CARD
      and "if(B && typeof B.shareImage === 'function')" in CARD and "window.AndroidBridge" in CARD
      and "toast(t('savedCard'));" in CARD and "toast(t('downloaded'));" in CARD and "toast(t('shared'));" in CARD)
check('①-22 toast z-index — #ch3Toast 100030(> 명함 시트 100020) · v358 CSS 에도 #ch3Toast{z-index:100030 !important}',
      '#v358CardModal{position:fixed;inset:0;z-index:100020;' in CARD and '#ch3Toast{z-index:100030 !important}' in CARD
      and 'transform:translate(-50%,10px);z-index:100030;' in CH3)
check('①-23 Kotlin — BeeChatNotifications.notifyInApp(MediaPlayer soundResFor 비챗~/왔어! · Vibrator) · JsBridge.beechatNotifyInApp · MessagingService 새 타입 4종',
      'fun notifyInApp(ctx: Context, mode: String = "", title: String = "BeeChat", body: String = "")' in NOTIF_KT
      and ('R.raw.beechat_v3_clean' in NOTIF_KT or 'soundResFor' in NOTIF_KT) and 'VibrationEffect' in NOTIF_KT
      and 'fun beechatNotifyInApp(mode: String, title: String, body: String, msgId: String): Boolean' in MAIN_KT
      and 'BeeChatNotifications.notifyInApp(' in MAIN_KT
      and '"ch3_message", "ch3_friend_request", "ch3_friend_accept", "ch3_request_accepted"' in FCM_KT)
# 새 문구 7개 국어 · 비한국어 한글 0
def rows_of(src, keys):
    d = {}
    for m in re.finditer(r"^\s*(\w+):\{(ko:.*?)\},?\s*$", src, re.M):
        d[m.group(1)] = m.group(2)
    return {k: d.get(k, '') for k in keys}
def seven_ok(row):
    if not row: return False
    got = dict(re.findall(r"(?<![\w])(ko|en|ja|zh|th|vi|es):\s*'((?:[^'\\]|\\.)*)'", row))
    if any(lg not in got or not got[lg].strip() for lg in LANGS): return False
    for lg in LANGS[1:]:
        if HANGUL.search(got[lg]): return False
    return True
def row_spaced(src, key):
    m = re.search(r"^\s*" + key + r":\s*\{([^\n]*)\},?\s*$", src, re.M)
    return ('{' + m.group(1) + '}') if m else ''
r_ch3 = {'newMsgPreview': row_spaced(CH3, 'newMsgPreview'), 'friendReqNew': row_spaced(CH3, 'friendReqNew')}
r_clean = rows_of(CLEAN, ['pushFriendRequest', 'pushFriendAccept'])
r_add = rows_of(ADD, ['tabId', 'tabQr', 'tabCard', 'secFindById', 'secFindNear', 'nearEmptyNote'])
r_loc = rows_of(LOC, ['gmapDir'])
r_id = rows_of(IDJS, ['handleRule', 'stLockedDays'])
r_card = rows_of(CARD, ['savePng', 'saveOnly', 'savedCard', 'downloaded', 'shared'])
bad_lang = []
for nm, rr in [('ch3', r_ch3), ('clean', r_clean), ('add', r_add), ('loc', r_loc), ('id', r_id), ('card', r_card)]:
    for k, v in rr.items():
        if not seven_ok(v): bad_lang.append(nm + '.' + k)
check('①-24 새 문구 전부 7개 국어 · 비한국어 한글 0 (ch3·v366·v363·v364·v361·v358)', bad_lang == [], bad_lang)

# ============================================================
try:
    from playwright.sync_api import sync_playwright  # noqa: E402
    BRIDGE = r"""
(() => {
  window.__notifyCalls = []; window.__shareCalls = [];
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
    savePngToGallery: () => 'ok', setFloatingBubbleEnabled: () => true,
    hasNotificationPermission: () => false, requestNotificationPermission: () => false,
    beechatNotifMode: () => (window.__notifMode || 'sound'),
    beechatSetNotifMode: (m) => String(m || 'sound'),
    beechatAllNotify: () => (window.__allNotify !== false),
    beechatSetAllNotify: (on) => !!on,
    beechatFcmToken: () => (window.__fcmTok || ''),
    beechatNotifyInApp: (mode, title, body, msgId) => { window.__notifyCalls.push({ mode:String(mode||''), title:String(title||''), body:String(body||''), msgId:String(msgId||'') }); return true; },
    shareImage: (dataUrl, text) => { window.__shareCalls.push({ len: String(dataUrl||'').length, head: String(dataUrl||'').slice(0, 22), text: String(text||'') }); return (window.__shareOk === false) ? 'failed' : 'ok'; },
    savePngToGalleryX: () => 'ok'
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
})();
"""
    API = 'https://june-bee-ai.junseongwon544.workers.dev/ch3'
    NOW = int(time.time() * 1000)

    def msg(mid, rid, frm, text, seq, at, frm_name='유키', mtype='text', **kw):
        d = {'id': mid, 'roomId': rid, 'from': frm, 'type': mtype, 'text': text, 'seq': seq, 'at': at, 'fromName': frm_name}
        d.update(kw)
        return d

    def room_sum(rid, name='유키', unread=0, last=None, muted=False, notify=True, state='accepted', seq=0):
        return {'roomId': rid, 'type': 'dm', 'name': name, 'state': state, 'requestFor': None, 'outgoingRequest': False,
                'peer': {'userId': 'ac_yuki0001', 'nickname': name, 'country': 'JP', 'avatar': None}, 'avatar': None,
                'memberCount': 2, 'left': False, 'muted': muted, 'notify': notify, 'unread': unread, 'newCount': 0,
                'lastMessage': last, 'lastAt': (last or {}).get('at', NOW), 'seq': seq, 'createdAt': NOW - 100000}

    with sync_playwright() as p:
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
        browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None)

        def fresh(w=390, lang='ko', theme='dark', session=True, wait=2500, pre_extra='', mock=False):
            cfg = {
                'calls': [], 'get_calls': [], 'read_calls': [], 'send_calls': [], 'push_reg': [],
                'profile_handle': 'jun_kr', 'requests_items': [], 'counts': {'requests': 0, 'unread': 0},
                'rooms': [], 'messages': {}, 'seq': {}, 'send_delay': 0.25, 'send_fail': False,
                'profile_extra': {},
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
                import urllib.parse as _up
                qs = _up.parse_qs(_up.urlparse(u).query)
                if '/push/register' in pth:
                    try: bd = json.loads(post or '{}')
                    except Exception: bd = {}
                    cfg['push_reg'].append({'auth': auth, 'body': bd})
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True})); return
                m = re.search(r'/rooms/([^/]+)/messages', pth)
                if m:
                    rid = m.group(1)
                    if method == 'POST':
                        try: bd = json.loads(post or '{}')
                        except Exception: bd = {}
                        cfg['send_calls'].append({'rid': rid, 'body': bd, 'auth': auth})
                        if cfg['send_delay']: time.sleep(cfg['send_delay'])
                        if cfg['send_fail']:
                            route.fulfill(status=500, content_type='application/json', body=json.dumps({'ok': False, 'error': 'internal'})); return
                        sq = (cfg['seq'].get(rid) or 0) + 1
                        cfg['seq'][rid] = sq
                        mm = {'id': 'm_me_' + str(sq), 'roomId': rid, 'from': 'ac_me', 'type': 'text', 'text': bd.get('text', ''), 'seq': sq, 'at': int(time.time() * 1000), 'fromName': '준'}
                        cfg['messages'].setdefault(rid, []).append(mm)
                        for r in cfg['rooms']:
                            if r['roomId'] == rid: r['lastMessage'] = {'from': 'ac_me', 'type': 'text', 'preview': mm['text'], 'at': mm['at'], 'seq': sq}; r['lastAt'] = mm['at']; r['seq'] = sq
                        route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'message': mm, 'notify': False, 'push': 'skipped', 'roomState': 'accepted', 'promoted': False, 'seq': sq})); return
                    # GET
                    since = _up.parse_qs(_up.urlparse(u).query).get('since')
                    since_n = int(since[0]) if since is not None else None
                    lim = int((qs.get('limit') or ['100'])[0])
                    cfg['get_calls'].append({'rid': rid, 'since': since_n, 'limit': lim, 'url': u})
                    arr = sorted(cfg['messages'].get(rid, []), key=lambda x: x.get('seq', 0))
                    if since_n is not None:
                        arr = [x for x in arr if x.get('seq', 0) > since_n]
                    arr = arr[:lim]
                    rr = None
                    for r in cfg['rooms']:
                        if r['roomId'] == rid: rr = r
                    if rr is None: rr = room_sum(rid, seq=cfg['seq'].get(rid, 0))
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'room': rr, 'items': arr, 'seq': cfg['seq'].get(rid, 0)})); return
                m = re.search(r'/rooms/([^/]+)/read', pth)
                if m:
                    cfg['read_calls'].append(m.group(1))
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'roomId': m.group(1), 'unread': 0})); return
                if pth.rstrip('/').split('?')[0].endswith('/friends/requests'):
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'items': cfg['requests_items']})); return
                if '/friends/recommended' in pth:
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'items': []})); return
                if pth.rstrip('/').split('?')[0].endswith('/friends/request'):
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'state': 'pending'})); return
                if '/friends' in pth:
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'items': []})); return
                if '/profile/handle' in pth:
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'handle': cfg['profile_handle'], 'available': True})); return
                if '/profile' in pth:
                    prof = {'userId': 'ac_me', 'nickname': '준', 'country': 'KR', 'city': 'Daegu', 'lang': 'ko', 'discoverable': True,
                            'handle': cfg['profile_handle'], 'avatar': {'type': 'character', 'character': 'coffee'}}
                    prof.update(cfg['profile_extra'])
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'profile': prof, 'card': {'userId': 'ac_me', 'nickname': '준', 'country': 'KR'}})); return
                if pth.rstrip('/').split('?')[0].endswith('/rooms'):
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'items': cfg['rooms'], 'counts': cfg['counts']})); return
                if '/users/search' in pth:
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'users': [], 'items': []})); return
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
            if mock:
                pre += "localStorage.setItem('jb_ch3_mock_v1','1');"
            elif session:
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

        # ------------------------------------------------------------
        # R1~R4. 대화방 4초 폴링 — 새 메시지 append · readRoom · since/limit · 중복 · 번역 재실행
        # ------------------------------------------------------------
        ctx, pg, errs, cfg = fresh()
        rid = 'r_yuki'
        cfg['rooms'] = [room_sum(rid, '유키', 0, {'from': 'ac_yuki0001', 'type': 'text', 'preview': '첫 쪽지', 'at': NOW - 5000, 'seq': 2}, seq=2)]
        cfg['messages'][rid] = [
            msg('m_p1', rid, 'ac_yuki0001', '첫 쪽지', 1, NOW - 9000),
            msg('m_p2', rid, 'ac_yuki0001', '둘째 쪽지', 2, NOW - 5000),
        ]
        cfg['seq'][rid] = 2
        open_friends(pg)
        # 번역 재실행 스파이
        pg.evaluate("() => { window.__ptCalls = 0; if(window.jb347Ch3 && jb347Ch3.paintRoomTranslations){ var o=jb347Ch3.paintRoomTranslations; jb347Ch3.paintRoomTranslations = function(){ window.__ptCalls++; return o.apply(this, arguments); }; } }")
        pg.evaluate("(rid) => JB_CH3_MESSENGER.openRoomById(rid)", rid)
        pg.wait_for_timeout(700)
        R0 = json.loads(pg.evaluate("() => JSON.stringify({ view: JB_CH3_MESSENGER.getState().view, roomId: JB_CH3_MESSENGER.getState().roomId, n: document.querySelectorAll('#ch3Msgs .ch3-msg').length, roomPoll: JB_CH3_MESSENGER.v369.roomPolling(), listPoll: JB_CH3_MESSENGER.v369.listPolling() })"))
        check('R0 대화방 열림 — view room · 말풍선 2개 · 방 폴링 타이머 1개(roomPolling true · listPolling false)', R0['view'] == 'room' and R0['roomId'] == rid and R0['n'] == 2 and R0['roomPoll'] is True and R0['listPoll'] is False, R0)
        n_get0 = len(cfg['get_calls'])
        pt0 = pg.evaluate("() => window.__ptCalls")
        # 서버에 새 메시지 도착 (폴링 4초 뒤 잡혀야 함)
        cfg['messages'][rid].append(msg('m_p3', rid, 'ac_yuki0001', '새 쪽지 도착!', 3, int(time.time() * 1000)))
        cfg['seq'][rid] = 3
        pg.wait_for_timeout(4700)
        R1 = json.loads(pg.evaluate("""() => JSON.stringify({
          n: document.querySelectorAll('#ch3Msgs .ch3-msg').length,
          mid3: !!document.querySelector('#ch3Msgs .ch3-msg[data-mid="m_p3"]'),
          txt: (document.querySelector('#ch3Msgs .ch3-msg[data-mid="m_p3"] .ch3-bubble')||{}).textContent || '',
          pt: window.__ptCalls,
          roomPoll: JB_CH3_MESSENGER.v369.roomPolling()
        })"""))
        poll_calls = [c for c in cfg['get_calls'][n_get0:] if c['since'] is not None]
        check('R1 1.5초(v372) 폴링으로 새 쪽지(m_p3) 가 말풍선으로 붙음 (총 3개) · 내용 "새 쪽지 도착!" · paintRoomTranslations 다시 실행',
              R1['n'] == 3 and R1['mid3'] is True and R1['txt'] == '새 쪽지 도착!' and R1['pt'] > pt0 and R1['roomPoll'] is True, (R1, pt0))
        check('R1b 폴링 요청 = GET /ch3/rooms/:id/messages?since=<마지막 seq>&limit=50 · Bearer 세션 헤더',
              len(poll_calls) >= 1 and poll_calls[0]['since'] == 2 and poll_calls[0]['limit'] == 50 and 'since=2' in poll_calls[0]['url'] and 'limit=50' in poll_calls[0]['url']
              and any(c.endswith('Bearer sess_' + 'a' * 64) for c in cfg['calls'] if '/messages' in c), poll_calls[:2])
        check('R1c 새 메시지를 받으면 readRoom 호출', rid in cfg['read_calls'], cfg['read_calls'])
        # 중복 방지 — 같은 항목만 다시 와도 말풍선 수 그대로
        dup_n = pg.evaluate("() => { var r = JB_CH3_MESSENGER.v369; return 0; }")
        R2 = json.loads(pg.evaluate("() => JSON.stringify({ n: document.querySelectorAll('#ch3Msgs .ch3-msg').length, seqs: Array.from(document.querySelectorAll('#ch3Msgs .ch3-msg')).map(function(e){ return e.getAttribute('data-mid'); }) })"))
        check('R2 id/seq 중복 체크 — 같은 메시지가 두 번 붙지 않음 (m_p1,m_p2,m_p3 각 1개)', R2['n'] == 3 and R2['seqs'] == ['m_p1', 'm_p2', 'm_p3'], R2['seqs'])
        # 다음 폴링에도 증분 없음 → since=3 요청 · 말풍선 그대로 · 요청 수 안정(타이머 하나)
        n_get1 = len([c for c in cfg['get_calls'] if c['since'] is not None])
        pg.wait_for_timeout(8500)
        n_get2 = len([c for c in cfg['get_calls'] if c['since'] is not None])
        last_poll = [c for c in cfg['get_calls'] if c['since'] is not None][-1] if n_get2 else {}
        R3 = json.loads(pg.evaluate("() => JSON.stringify({ n: document.querySelectorAll('#ch3Msgs .ch3-msg').length })"))
        check('R3 변화 없으면 말풍선/render 없음 · since=3 증분 요청 · 8.5초에 1.5초 폴링 약 5~6회(타이머 하나만)',
              R3['n'] == 3 and last_poll.get('since') == 3 and 4 <= (n_get2 - n_get1) <= 8, (n_get2 - n_get1, last_poll.get('since')))
        pg.screenshot(path=os.path.join(SHOTS, 'v369_390_dark_room_polled.png'))
        check('R3b 폴링 흐름 pageerror 0', len(errs) == 0, errs[:3])

        # ------------------------------------------------------------
        # R4~R5. 보낸 뒤 낙관적 말풍선 + 입력창(textarea) 노드·포커스 유지
        # ------------------------------------------------------------
        pg.evaluate("() => { var i=document.getElementById('ch3Input'); window.__inpRef = i; i.value='잘 지내?'; i.dispatchEvent(new Event('input',{bubbles:true})); i.focus(); window.__focusBefore = (document.activeElement === i); }")
        lim_calls0 = len([c for c in cfg['get_calls'] if c['since'] is None])
        pg.evaluate("() => { document.querySelector('.ch3-send').click(); }")
        pg.wait_for_timeout(120)
        S0 = json.loads(pg.evaluate("() => JSON.stringify({ busy: JB_CH3_MESSENGER.getState().busy, postN: Array.from({length:0}).length })"))
        pg.wait_for_timeout(450)
        S1 = json.loads(pg.evaluate("""() => { var i=document.getElementById('ch3Input'); return JSON.stringify({
          busy: JB_CH3_MESSENGER.getState().busy,
          sameNode: window.__inpRef === i, focused: document.activeElement === i, val: i.value,
          mine: !!document.querySelector('#ch3Msgs .ch3-msg.mine[data-mid="m_me_4"]'),
          mineTxt: (document.querySelector('#ch3Msgs .ch3-msg.mine[data-mid="m_me_4"] .ch3-bubble')||{}).textContent || '',
          n: document.querySelectorAll('#ch3Msgs .ch3-msg').length,
          lastPrev: (JB_CH3_MESSENGER.getState().rooms[0]||{}).lastMessage ? JB_CH3_MESSENGER.getState().rooms[0].lastMessage.preview : ''
        }); }"""))
        lim_calls1 = len([c for c in cfg['get_calls'] if c['since'] is None])
        post_body = cfg['send_calls'][-1]['body'] if cfg['send_calls'] else {}
        check('R4 보내기 → 응답 오자마자 내 말풍선(m_me_4) 바로 표시 · state.busy false · 목록 lastMessage 갱신',
              S1['busy'] is False and S1['mine'] is True and S1['mineTxt'] == '잘 지내?' and S1['n'] == 4 and S1['lastPrev'] == '잘 지내?'
              and post_body.get('text') == '잘 지내?', (S1, post_body))
        check('R4b reloadRoom 전체 재렌더 없음 — 보낸 뒤 GET messages?limit=100(전체 재조회) 호출 0 (증분 폴링외) · textarea 노드 동일 · 포커스 유지 · 입력창 비움',
              lim_calls1 == lim_calls0 and S1['sameNode'] is True and S1['focused'] is True and S1['val'] == '', (lim_calls0, lim_calls1, S1))
        pg.screenshot(path=os.path.join(SHOTS, 'v369_390_dark_room_sent_optimistic.png'))
        # 두 번째 전송도 바로 (busy 즉시 해제)
        pg.wait_for_timeout(300)
        pg.evaluate("() => { var i=document.getElementById('ch3Input'); i.value='두 번째'; i.focus(); document.querySelector('.ch3-send').click(); }")
        pg.wait_for_timeout(600)
        S2 = json.loads(pg.evaluate("() => JSON.stringify({ busy: JB_CH3_MESSENGER.getState().busy, mine2: !!document.querySelector('#ch3Msgs .ch3-msg.mine[data-mid=\"m_me_5\"]'), n: document.querySelectorAll('#ch3Msgs .ch3-msg').length, sends: 0 })"))
        check('R5 보낸 직후 state.busy 즉시 해제 → 두 번째 메시지(m_me_5)도 바로 말풍선 (총 5개)', S2['busy'] is False and S2['mine2'] is True and S2['n'] == 5 and len(cfg['send_calls']) == 2, (S2, len(cfg['send_calls'])))
        # 전송 실패 → 입력 글 유지 (바로 다시 보낼 수 있게)
        cfg['send_fail'] = True
        pg.evaluate("() => { var i=document.getElementById('ch3Input'); i.value='실패해도 남아'; i.focus(); document.querySelector('.ch3-send').click(); }")
        pg.wait_for_timeout(500)
        S3 = json.loads(pg.evaluate("() => JSON.stringify({ val: (document.getElementById('ch3Input')||{}).value || '', busy: JB_CH3_MESSENGER.getState().busy })"))
        cfg['send_fail'] = False
        check('R5b 전송 실패 → 입력창 글 그대로 남고 busy 해제 (다시 보낼 수 있게)', S3['val'] == '실패해도 남아' and S3['busy'] is False, S3)
        pg.evaluate("() => { var i=document.getElementById('ch3Input'); i.value=''; i.dispatchEvent(new Event('input',{bubbles:true})); }")

        # ------------------------------------------------------------
        # R6~R8. 앱 안 알림음/진동 — notifyMode · 방 알림 · 전체 알림 존중 (폴링 수신)
        # ------------------------------------------------------------
        def add_peer_msg(text, seq):
            cfg['messages'][rid].append(msg('m_p' + str(seq), rid, 'ac_yuki0001', text, seq, int(time.time() * 1000)))
            cfg['seq'][rid] = seq
        pg.evaluate("() => { window.__notifyCalls.length = 0; }")
        add_peer_msg('소리 알림 확인', 6)
        pg.wait_for_timeout(4600)
        N1 = json.loads(pg.evaluate("() => JSON.stringify(window.__notifyCalls)"))
        M6 = pg.evaluate("() => document.querySelectorAll('#ch3Msgs .ch3-msg').length")
        check('R6 [v379] 지금 보고 있는 방에 새 쪽지가 오면 말풍선은 붙지만 알림음·진동은 울리지 않는다 (beechatNotifyInApp 0회)',
              len(N1) == 0 and M6 == 6, (N1[:2], M6))
        # 다른 방(푸시) — 같은 방이 아니므로 소리 알림 호출
        pg.evaluate("() => { window.__notifyCalls.length = 0; JB_CH3_MESSENGER.setNotifyMode('sound'); window.jb342OnPush({type:'ch3_message', roomId:'r_mina', fromName:'미나', body:'다른 방 소리', msgId:'m_p6b'}); }")
        pg.wait_for_timeout(250)
        N1b = json.loads(pg.evaluate("() => JSON.stringify(window.__notifyCalls)"))
        check('R6b [v379] 다른 방 푸시 → beechatNotifyInApp(mode="sound") 호출 · 본문 포함 · 상단 배너로 안내', len(N1b) >= 1 and N1b[0]['mode'] == 'sound' and '다른 방 소리' in N1b[0]['body'], N1b[:2])
        pg.evaluate("() => { window.jb379Banner.hide(); window.jb379Banner.hide(); }")
        # 진동 모드 — 다른 방 푸시로
        pg.evaluate("() => { window.__notifyCalls.length = 0; JB_CH3_MESSENGER.setNotifyMode('vibrate'); }")
        pg.wait_for_timeout(300)
        pg.evaluate("() => { window.jb342OnPush({type:'ch3_message', roomId:'r_mina', fromName:'미나', body:'진동 알림 확인', msgId:'m_p7'}); }")
        pg.wait_for_timeout(250)
        N2 = json.loads(pg.evaluate("() => JSON.stringify(window.__notifyCalls)"))
        check('R7 [v379] notifyMode=vibrate → beechatNotifyInApp(mode="vibrate")', len(N2) >= 1 and N2[0]['mode'] == 'vibrate', N2[:2])
        # 무음 모드
        pg.evaluate("() => { window.__notifyCalls.length = 0; JB_CH3_MESSENGER.setNotifyMode('silent'); }")
        pg.wait_for_timeout(300)
        add_peer_msg('무음 알림 확인', 8)
        pg.wait_for_timeout(4600)
        N3 = json.loads(pg.evaluate("() => JSON.stringify(window.__notifyCalls)"))
        M3 = pg.evaluate("() => document.querySelectorAll('#ch3Msgs .ch3-msg').length")
        check('R8 [v379] notifyMode=silent → 알림 호출 없음(같은 방 보는 중) · 말풍선은 붙음 (총 7개)', (len(N3) == 0) and M3 == 7, (N3, M3))
        # 전체 알림 OFF
        pg.evaluate("() => { window.__notifyCalls.length = 0; JB_CH3_MESSENGER.setNotifyMode('sound'); JB_CH3_MESSENGER.toggleAllNotify(); }")
        pg.wait_for_timeout(300)
        add_peer_msg('전체알림오프', 9)
        pg.wait_for_timeout(4600)
        N4 = json.loads(pg.evaluate("() => JSON.stringify(window.__notifyCalls)"))
        check('R8b 전체 알림 OFF(allNotify=false) → 알림 호출 없음', len(N4) == 0, N4)
        pg.evaluate("() => { JB_CH3_MESSENGER.toggleAllNotify(); window.__notifyCalls.length = 0; }")
        pg.wait_for_timeout(300)
        # 방 음소거 — state.rooms 의 muted true 로 (서버 muteRoom 없이 상태만)
        pg.evaluate("() => { var st=JB_CH3_MESSENGER.getState(); st.rooms[0].muted = true; st.room.muted = true; }")
        add_peer_msg('음소거방', 10)
        pg.wait_for_timeout(4600)
        N5 = json.loads(pg.evaluate("() => JSON.stringify(window.__notifyCalls)"))
        check('R8c 방 알림 OFF(muted) → 알림 호출 없음', len(N5) == 0, N5)
        pg.evaluate("() => { var st=JB_CH3_MESSENGER.getState(); st.rooms[0].muted = false; st.room.muted = false; }")

        # ------------------------------------------------------------
        # R9~R12. ◀ 뒤로가기 — 대화방이면 목록 탭으로 (번역기로 안 나감) · 시트 먼저 닫기 · 탭에서 ◀ → 번역기
        # ------------------------------------------------------------
        pg.evaluate("() => { window.dispatchEvent(new PopStateEvent('popstate')); }")
        pg.wait_for_timeout(500)
        B1 = json.loads(pg.evaluate("() => JSON.stringify({ view: JB_CH3_MESSENGER.getState().view, roomId: JB_CH3_MESSENGER.getState().roomId, nMsgs: JB_CH3_MESSENGER.getState().messages.length, open: JB_CH3_MESSENGER.getState().open, appHidden: document.getElementById('ch3App').hidden, roomPoll: JB_CH3_MESSENGER.v369.roomPolling(), listPoll: JB_CH3_MESSENGER.v369.listPolling(), tabShown: !!document.getElementById('ch3Tabs5') })"))
        check('R9 방에서 ◀ → 번역기로 안 나가고 목록 탭으로 (ch3 열림 · view tabs · roomId null · 메시지 비움 · 목록 탭바 표시)',
              B1['view'] == 'tabs' and B1['roomId'] is None and B1['nMsgs'] == 0 and B1['open'] is True and B1['appHidden'] is False and B1['tabShown'] is True, B1)
        check('R9b 방 폴링 정지 · 목록 폴링 시작 (타이머 교체)', B1['roomPoll'] is False and B1['listPoll'] is True, B1)
        # 헤더 ✕ 는 지금처럼 번역기 복귀 (closeApp → ch3App hidden)
        pg.evaluate("() => { var b=document.querySelector('#ch3App .ch3-header [data-act=\"close\"]'); if(b) b.click(); }")
        pg.wait_for_timeout(400)
        B2 = json.loads(pg.evaluate("() => JSON.stringify({ open: JB_CH3_MESSENGER.getState().open, hidden: document.getElementById('ch3App').hidden, listPoll: JB_CH3_MESSENGER.v369.listPolling() })"))
        check('R10 헤더 ✕ → 번역기 복귀 유지 (closeApp · ch3App hidden · 폴링 정지)', B2['open'] is False and B2['hidden'] is True and B2['listPoll'] is False, B2)
        # 다시 열기 → 방 열고 시트 열어 ◀ → 시트만 닫힘
        pg.evaluate("() => { window.jbOpenMessenger({tab:'chats'}); }")
        pg.wait_for_timeout(900)
        pg.evaluate("(rid) => JB_CH3_MESSENGER.openRoomById(rid)", rid)
        pg.wait_for_timeout(700)
        pg.evaluate("() => { document.querySelector('#ch3App .ch3-roomhead [data-act=\"roomReport\"]').click(); }")
        pg.wait_for_timeout(300)
        B3 = json.loads(pg.evaluate("() => JSON.stringify({ sheet: !!JB_CH3_MESSENGER.getState().sheet, view: JB_CH3_MESSENGER.getState().view })"))
        pg.evaluate("() => { window.dispatchEvent(new PopStateEvent('popstate')); }")
        pg.wait_for_timeout(300)
        B4 = json.loads(pg.evaluate("() => JSON.stringify({ sheet: !!JB_CH3_MESSENGER.getState().sheet, view: JB_CH3_MESSENGER.getState().view, open: JB_CH3_MESSENGER.getState().open })"))
        check('R11 방에서 시트(신고)가 열려 있으면 ◀ 한 번에 시트만 닫힘 (방 유지)', B3['sheet'] is True and B4['sheet'] is False and B4['view'] == 'room' and B4['open'] is True, (B3, B4))
        pg.evaluate("() => { window.dispatchEvent(new PopStateEvent('popstate')); }")
        pg.wait_for_timeout(400)
        B5 = json.loads(pg.evaluate("() => JSON.stringify({ view: JB_CH3_MESSENGER.getState().view, open: JB_CH3_MESSENGER.getState().open })"))
        check('R11b 다시 ◀ → 목록 탭으로', B5['view'] == 'tabs' and B5['open'] is True, B5)
        # v366 롱프레스 시트가 열려 있으면 먼저 닫힘
        pg.evaluate("() => { jb366UI.openSheet('<b>x</b>'); }")
        pg.wait_for_timeout(200)
        pg.evaluate("() => { window.dispatchEvent(new PopStateEvent('popstate')); }")
        pg.wait_for_timeout(300)
        B6 = json.loads(pg.evaluate("() => JSON.stringify({ sheetOpen: jb366UI.isSheetOpen(), open: JB_CH3_MESSENGER.getState().open })"))
        check('R12 v366 액션시트 열림 중 ◀ → 시트 먼저 닫힘 (ch3 유지)', B6['sheetOpen'] is False and B6['open'] is True, B6)
        # 탭 화면에서 ◀ → 번역기 복귀 (ch3 닫힘)
        pg.evaluate("() => { window.dispatchEvent(new PopStateEvent('popstate')); }")
        pg.wait_for_timeout(500)
        B7 = json.loads(pg.evaluate("() => JSON.stringify({ open: JB_CH3_MESSENGER.getState().open, hidden: document.getElementById('ch3App').hidden })"))
        check('R12b 탭 화면에서 ◀ → 번역기 복귀 (기존 동작 · ch3 닫힘)', B7['open'] is False and B7['hidden'] is True, B7)
        check('R12c 뒤로가기 흐름 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ------------------------------------------------------------
        # R13~R17. 목록 12초 폴링 · 친구 요청 15초 폴링 · 배지 · FCM 푸시 훅 · push/register
        # ------------------------------------------------------------
        ctx, pg, errs, cfg = fresh(pre_extra="window.__fcmTok='FCMTOK_V369_ABC';")
        cfg['rooms'] = []
        open_friends(pg)
        L0 = json.loads(pg.evaluate("() => JSON.stringify({ listPoll: JB_CH3_MESSENGER.v369.listPolling(), reqPoll: JB_CH3_MESSENGER.v369.reqPolling(), view: JB_CH3_MESSENGER.getState().view })"))
        check('R13 친구 탭 — 목록 폴링(12초)·친구 요청 폴링(15초) 타이머 둘 다 켜짐', L0['listPoll'] is True and L0['reqPoll'] is True and L0['view'] == 'tabs', L0)
        check('R13b 앱 시작 시 FCM 토큰 등록 — POST /ch3/push/register {token:FCMTOK_V369_ABC} + Bearer · jb369_push_reg_at 기록',
              len(cfg['push_reg']) >= 1 and cfg['push_reg'][0]['body'].get('token') == 'FCMTOK_V369_ABC' and 'Bearer sess_' in cfg['push_reg'][0]['auth']
              and pg.evaluate("() => !!localStorage.getItem('jb369_push_reg_at')") is True, cfg['push_reg'][:1])
        # 12초 목록 폴링 — 방 1개(미나 · 안읽음 2)가 새로 생김
        cfg['rooms'] = [room_sum('r_mina', '미나', 2, {'from': 'ac_mina0002', 'type': 'text', 'preview': '폴링으로 온 쪽지', 'at': int(time.time() * 1000), 'seq': 5}, seq=5)]
        cfg['counts'] = {'requests': 0, 'unread': 2}
        pg.evaluate("() => { window.__notifyCalls.length = 0; }")
        pg.wait_for_timeout(12700)
        L1 = json.loads(pg.evaluate("""() => JSON.stringify({
          tabs: Array.from(document.querySelectorAll('#ch3App .ch3-tabs button')).map(function(b){ return b.textContent.replace(/\\s+/g,' ').trim(); }),
          tabBadge: (document.querySelector('#ch3App .ch3-tabs [data-tab="chats"] .ch3-badge')||{}).textContent || '',
          stateRooms: JB_CH3_MESSENGER.getState().rooms.length
        })"""))
        check('R14 12초 목록 폴링 — 새 방(미나 · 안읽음 2) · 채팅 탭 배지 2 · state.rooms 1',
              L1['stateRooms'] == 1 and L1['tabBadge'] == '2' and any(t.startswith('채팅') for t in L1['tabs']), L1)
        # 친구 요청 15초 폴링 — 응답에 요청 1건(미나) 추가 → 행·배지·토스트·알림
        pg.evaluate("() => { window.__notifyCalls.length = 0; }")
        cfg['requests_items'] = [{'userId': 'ac_mina0002', 'profile': {'userId': 'ac_mina0002', 'nickname': '미나', 'country': 'KR', 'handle': 'mina_kr', 'avatar': None}, 'at': int(time.time() * 1000)}]
        pg.wait_for_timeout(15500)
        L2 = json.loads(pg.evaluate("""() => JSON.stringify({
          rows: Array.from(document.querySelectorAll('#ch3Main .ch3-row')).map(function(r){ return r.textContent.replace(/\\s+/g,' ').trim(); }),
          reqBadge: (document.querySelector('#ch3App .ch3-tabs [data-tab="requests"] .ch3-badge')||{}).textContent || '',
          empty: !!document.getElementById('v368NoFriendReq'),
          toast: (function(){ var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; })()
        })"""))
        N6 = json.loads(pg.evaluate("() => JSON.stringify(window.__notifyCalls)"))
        check('R15 15초 친구 요청 폴링 — 받은 친구 요청 1건(미나)이 화면에 뜸 · 빈 안내 사라짐 · 요청 탭 배지 1 (counts.requests=0 이어도 state.requests.length)',
              L2['empty'] is False and len(L2['rows']) == 1 and '미나' in L2['rows'][0] and L2['reqBadge'] == '1', L2)
        check('R15b 새 친구 요청 도착 → 알림 호출(새 친구 요청) + 새 요청 감지', len(N6) >= 1 and '친구 요청' in N6[0]['body'], N6[:1])
        # 채팅 탭으로 가면 요청 폴링 타이머는 꺼지고 목록 폴링만
        pg.evaluate("() => { document.querySelector('#ch3App .ch3-tabs [data-tab=\"chats\"]').click(); }")
        pg.wait_for_timeout(700)
        L3 = json.loads(pg.evaluate("() => JSON.stringify({ listPoll: JB_CH3_MESSENGER.v369.listPolling(), reqPoll: JB_CH3_MESSENGER.v369.reqPolling(), rows: document.querySelectorAll('#ch3App .ch3-room').length })"))
        check('R16 채팅 탭 — 요청 폴링 타이머 꺼짐 · 목록 폴링만 · 방 1개(미나) 보임', L3['listPoll'] is True and L3['reqPoll'] is False and L3['rows'] == 1, L3)

        # FCM 푸시(워커 타입) — 포그라운드 훅
        toast_clear(pg)
        pg.evaluate("() => { window.__notifyCalls.length = 0; }")
        P1 = json.loads(pg.evaluate("""() => { var d = {type:'ch3_message', roomId:'r_mina', fromName:'미나', body:'푸시로 온 쪽지', msgId:'m_push1'}; window.__lastPush = d; window.jb342OnPush(d); return JSON.stringify({ norm: d.type, raw: d.workerType, toast: (function(){ var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; })(), bTitle: window.jb379Banner.title(), bBody: window.jb379Banner.body(), notify: window.__notifyCalls }); }"""))
        check('R17 [v379] jb342OnPush type=ch3_message → ch3_msg 로 매핑(workerType 보존) · 상단 드롭다운 배너(미나: 푸시로 온 쪽지) · 알림음 호출 · 중복 토스트 없음',
              P1['norm'] == 'ch3_msg' and P1['raw'] == 'ch3_message' and P1['toast'] == '' and P1.get('bTitle') == '미나' and '푸시로 온 쪽지' in P1.get('bBody', '') and len(P1['notify']) >= 1, P1)
        toast_clear(pg)
        P2 = json.loads(pg.evaluate("""() => { var d = {type:'ch3_friend_request', fromName:'유키', body:'친구 요청을 보냈어요', msgId:'fr1'}; window.jb342OnPush(d); return JSON.stringify({ norm: d.type, toast: (function(){ var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; })(), bOpen: window.jb379Banner.isOpen(), bTitle: window.jb379Banner.title(), bBody: window.jb379Banner.body() }); }"""))
        check('R17b [v379] type=ch3_friend_request → ch3_note 매핑 · 배너(유키: 친구 요청을 보냈어요) · 토스트 없음', P2['norm'] == 'ch3_note' and P2['toast'] == '' and P2['bOpen'] and P2['bTitle'] == '유키' and '친구 요청을 보냈어요' in P2['bBody'], P2)
        toast_clear(pg)
        P3 = json.loads(pg.evaluate("""() => { var d = {type:'ch3_friend_accept', fromName:'유키', body:'요청을 수락했어요', msgId:'fa1'}; window.jb342OnPush(d); return JSON.stringify({ norm: d.type, toast: (function(){ var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; })(), bOpen: window.jb379Banner.isOpen(), bTitle: window.jb379Banner.title(), bBody: window.jb379Banner.body() }); }"""))
        check('R17c [v379] type=ch3_friend_accept → ch3_accept 매핑 · 배너(유키: 요청을 수락했어요) · 토스트 없음', P3['norm'] == 'ch3_accept' and P3['toast'] == '' and P3['bOpen'] and P3['bTitle'] == '유키' and '요청을 수락했어요' in P3['bBody'], P3)
        toast_clear(pg)
        P4 = json.loads(pg.evaluate("""() => { window.jb379Banner.hide(); window.__notifyCalls.length = 0; JB_CH3_MESSENGER.toggleAllNotify(); var tt=document.getElementById('ch3Toast'); if(tt){ tt.textContent=''; tt.classList.remove('show'); } var d = {type:'ch3_request_accepted', body:'x'}; window.jb342OnPush(d); var t=(document.getElementById('ch3Toast')||{}).textContent||''; var bo = window.jb379Banner.isOpen(); JB_CH3_MESSENGER.toggleAllNotify(); return JSON.stringify({ toast: t, notify: window.__notifyCalls, banner: bo }); }"""))
        check('R17d 전체 알림 OFF → 푸시 훅 차단(토스트·배너·알림 없음)', P4['toast'] == '' and len(P4['notify']) == 0 and P4['banner'] is False, P4)
        # 기존 타입 폴백 유지
        P5 = pg.evaluate("() => { var d = {type:'ch3_msg', body:'old'}; window.jb342OnPush(d); return d.type; }")
        check('R17e 기존 ch3_msg 타입 폴백 유지', P5 == 'ch3_msg', P5)
        check('R17f 목록/푸시 흐름 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ------------------------------------------------------------
        # R18~R21. 위치 카드 내비게이션 · 친구 검색 탭(2섹션) · 헤더 돋보기 숨김 · @ID 서버 복원 · 30일 쿨다운
        # ------------------------------------------------------------
        ctx, pg, errs, cfg = fresh()
        open_friends(pg)
        H0 = json.loads(pg.evaluate("""() => JSON.stringify({
          headBtns: Array.from(document.querySelectorAll('#ch3App .ch3-header button')).map(function(b){ return b.id || b.getAttribute('data-act') || b.className; }),
          box: !!document.getElementById('v361SearchBox'), boxInMain: !!document.querySelector('#ch3Main #v361SearchBox'),
          first: (document.getElementById('ch3Main').firstElementChild||{}).id || '',
          handle: (window.jb361Ch3 && window.jb361Ch3.getMyHandle) ? window.jb361Ch3.getMyHandle() : ''
        })"""))
        check('R18 친구 탭 — 검색 박스 없음(#v361SearchBox 0) · 첫 칸 컴팩트 프로필 줄 · 헤더에 돋보기(v366SearchBtn) 없음 (QR·친구 추가·설정 유지)',
              H0['box'] is False and H0['boxInMain'] is False and H0['first'] == 'v366ProfileLine'
              and H0['headBtns'] == ['close', 'ch3PinShortcutBtn', 'v366QrBtn', 'ch3AddFriendBtn', 'openSettings'], H0)
        pg.screenshot(path=os.path.join(SHOTS, 'v369_390_dark_friends_main.png'))
        pg.evaluate("() => { document.getElementById('ch3AddFriendBtn').click(); }")
        pg.wait_for_timeout(600)
        H1 = json.loads(pg.evaluate("""() => JSON.stringify({
          open: !!(document.getElementById('v363Add') && !document.getElementById('v363Add').hidden),
          tabAttr: (document.getElementById('v363Add')||{}).getAttribute ? document.getElementById('v363Add').getAttribute('data-v363-tab') : '',
          tabs: Array.from(document.querySelectorAll('#v363Add .v363-tab')).map(function(b){ return b.textContent.trim(); }),
          selected: Array.from(document.querySelectorAll('#v363Add .v363-tab')).filter(function(b){ return b.classList.contains('on'); }).map(function(b){ return b.textContent.trim(); }),
          sec1: (document.getElementById('v363SecIdTtl')||{}).textContent || '',
          sec2: (document.getElementById('v363SecNearTtl')||{}).textContent || '',
          near: (document.getElementById('v363NearNote')||{}).textContent || '',
          tabsHidden: !!(document.querySelector('#v363Add .v363-tabs') && document.querySelector('#v363Add .v363-tabs').hidden),
          modalHasSoon: (document.getElementById('v363Add')||{}).innerHTML ? document.getElementById('v363Add').innerHTML.indexOf('준비 중이에요') >= 0 : false,
          title: (document.getElementById('v363AddTitle')||{}).textContent || '',
          mine: (document.getElementById('v363IdMine')||{}).textContent || '',
          input: !!document.getElementById('v363IdInput'), btn: !!document.getElementById('v363IdSearchBtn'),
          sec1BeforeSec2: (function(){ var a=document.getElementById('v363SecId'), b=document.getElementById('v363SecNear'); if(!a||!b) return false; return !!(a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING); })()
        })"""))
        check('R19 👤+ 친구 추가 → 바로 「친구 검색」 pane(id) 직행 · 탭(QR·명함·친구 검색) 숨김 · 제목 친구 검색 · 기본 선택 친구 검색 (v372)',
              H1['open'] and H1['tabAttr'] == 'id' and H1['tabs'] == ['QR', '명함', '친구 검색'] and H1['selected'] == ['친구 검색']
              and H1['tabsHidden'] is True and H1['title'] == '친구 검색', H1)
        check('R19b 친구 검색 pane 2섹션 — ① 「ID로 찾기」(내 ID 칩·검색칸·[검색]) 아래 ② 「주변 친구 찾기」 · 「준비 중이에요」 문구 제거(v372) · 빈 결과 안내 문구 7개 국어',
              H1['sec1'] == 'ID로 찾기' and H1['sec2'] == '주변 친구 찾기' and H1['sec1BeforeSec2'] is True
              and H1['modalHasSoon'] is False and '준비 중' not in H1['near']
              and 'near10min' in mod('v370-profile.js') and '상대도 최근 10분 내 체크인해야 떠요' in mod('v370-profile.js')
              and H1['input'] and H1['btn'], H1)
        pg.screenshot(path=os.path.join(SHOTS, 'v369_390_dark_friend_search_tab.png'))
        H2 = json.loads(pg.evaluate("""() => JSON.stringify({
          handle: window.jb361Ch3.getMyHandle(),
          mine: (document.getElementById('v363IdMine')||{}).textContent || '',
          ls: localStorage.getItem('jb361_handle_v1') || ''
        })"""))
        check('R20 로컬에 @ID 없이 로그인만 해도 서버 프로필 handle(jun_kr) 로 복원 — getMyHandle "jun_kr" · 모달 내 ID 칩 "@jun_kr" · jb361_handle_v1 synced:true',
              H2['handle'] == 'jun_kr' and H2['mine'] == '@jun_kr' and '"handle":"jun_kr"' in H2['ls'] and '"synced":true' in H2['ls'], H2)
        # 위치 카드 링크 — 내비게이션 모드(자동차)
        H3 = json.loads(pg.evaluate("""() => { var h = window.jb364Loc.cardHtml({ id:'m_loc1', from:'ac_yuki0001', at: Date.now(), location:{ lat:35.8714, lng:128.6014, name:'동성로' } }, false); var m = /href="([^"]+)"/.exec(h); return JSON.stringify({ href: m ? m[1].replace(/&amp;/g,'&') : '', label: (document.querySelector ? '' : '') }); }"""))
        check('R21 v364 위치 카드 링크 → Google Maps 내비게이션 모드: travelmode=driving & dir_action=navigate · 목적지 좌표',
              'https://www.google.com/maps/dir/?api=1&destination=35.8714,128.6014&travelmode=driving&dir_action=navigate' == H3['href'], H3)

        # @ID 30일 쿨다운 — nextChangeAt 미래면 잠금(한 줄 안내) · 지나면 변경 가능 · canChange:true 면 가능
        pg.evaluate("() => { try{ window.jb363Add.close(); }catch(e){} }")
        pg.wait_for_timeout(200)
        fut = int(time.time() * 1000) + 86400000 * 10
        pg.evaluate("(nx) => { localStorage.setItem('jb361_handle_v1', JSON.stringify({ handle:'jun_kr', synced:true, ts:Date.now(), changedCount:1, everIssued:true, nextChangeAt: nx })); }", fut)
        pg.evaluate("() => { document.querySelector('.ch3-mycard').click(); }")
        pg.wait_for_timeout(500)
        C1 = json.loads(pg.evaluate("() => JSON.stringify({ locked: window.jb361Ch3.isIdLocked(), dis: !!document.getElementById('v361HandleInput').disabled, st: (document.getElementById('v361HandleStatus')||{}).textContent || '' })"))
        check('R22 @ID 쿨다운(nextChangeAt = 10일 뒤) → 잠금 · 입력 비활성 · 작은 한 줄 안내 "10일 뒤에 변경할 수 있어요"',
              C1['locked'] is True and C1['dis'] is True and C1['st'] == '10일 뒤에 변경할 수 있어요', C1)
        pg.evaluate("() => { localStorage.setItem('jb361_handle_v1', JSON.stringify({ handle:'jun_kr', synced:true, ts:Date.now(), changedCount:1, everIssued:true, nextChangeAt: Date.now() - 1000 })); }")
        C2 = json.loads(pg.evaluate("() => JSON.stringify({ locked: window.jb361Ch3.isIdLocked() })"))
        pg.evaluate("() => { var st=JB_CH3_MESSENGER.getState(); st.sheet={type:'profileEdit'}; JB_CH3_MESSENGER.render(); }")
        pg.wait_for_timeout(400)
        C3 = json.loads(pg.evaluate("() => JSON.stringify({ dis: !!document.getElementById('v361HandleInput').disabled })"))
        check('R22b nextChangeAt 이 지나면 다시 변경 가능 (잠금 풀림 · 입력 활성)', C2['locked'] is False and C3['dis'] is False, (C2, C3))
        pg.evaluate("() => { localStorage.setItem('jb361_handle_v1', JSON.stringify({ handle:'jun_kr', synced:true, ts:Date.now(), changedCount:1, everIssued:true, nextChangeAt: Date.now() + 86400000, canChange: true })); }")
        C4 = pg.evaluate("() => window.jb361Ch3.isIdLocked()")
        check('R22c 서버 canChange:true → nextChangeAt 이 있어도 변경 가능', C4 is False, C4)
        # 필드 없으면 기존 폴백
        pg.evaluate("() => { localStorage.setItem('jb361_handle_v1', JSON.stringify({ handle:'jun_kr', synced:true, ts:Date.now(), changedCount:1, everIssued:true })); }")
        C5 = pg.evaluate("() => window.jb361Ch3.isIdLocked()")
        check('R22d 서버 필드 없음(changedCount 1 만) → 기존처럼 잠금 폴백', C5 is True, C5)
        check('R22e 검색 탭·위치·ID 흐름 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ------------------------------------------------------------
        # R23~R26. 내 명함 시트 — 저장 / ⬇️ 내려받기 / 📤 공유(AndroidBridge.shareImage) · 토스트가 시트 위
        # ------------------------------------------------------------
        ctx, pg, errs, cfg = fresh(mock=True)
        pg.evaluate("() => { try{ window.jbOpenMessenger({tab:'friends'}); }catch(e){} }")
        pg.wait_for_timeout(1300)
        pg.evaluate("() => { window.jb358Card.open(); }")
        pg.wait_for_timeout(500)
        D0 = json.loads(pg.evaluate("""() => JSON.stringify({
          modal: !!(document.getElementById('v358CardModal') && !document.getElementById('v358CardModal').hidden),
          ids: ['v358cmSavePng','v358cmDownload','v358cmShare'].map(function(id){ return !!document.getElementById(id); }),
          txt: ['v358cmSavePng','v358cmDownload','v358cmShare'].map(function(id){ return (document.getElementById(id)||{}).textContent || ''; }),
          rects: ['v358cmSavePng','v358cmDownload','v358cmShare'].map(function(id){ var e=document.getElementById(id); if(!e) return null; var r=e.getBoundingClientRect(); return { t:Math.round(r.top), h:Math.round(r.height), l:Math.round(r.left), r:Math.round(r.right) }; }),
          closeTxt: (document.getElementById('v358cmClose')||{}).textContent || '',
          closeSpan: (function(){ var b=document.getElementById('v358cmClose'); var p=b?b.parentNode:null; var c=b?getComputedStyle(b):null; return c ? c.gridColumnStart + ' ' + c.gridColumnEnd : ''; })()
        })"""))
        same_row = all(D0['rects'][i] and D0['rects'][0] and abs(D0['rects'][i]['t'] - D0['rects'][0]['t']) <= 2 for i in range(3))
        check('R23 명함 시트 버튼 3개 한 줄 — 「저장」 · 「⬇️ 내려받기」 · 「📤 공유」 (같은 줄 · 폭 360 안) + 아래 닫기',
              D0['modal'] and D0['ids'] == [True, True, True] and D0['txt'] == ['저장', '⬇️ 내려받기', '📤 공유'] and same_row
              and all(r and r['l'] >= 0 and r['r'] <= 390 for r in D0['rects']) and D0['closeTxt'] == '닫기'
              and D0['rects'][0]['h'] >= 44, D0)
        pg.screenshot(path=os.path.join(SHOTS, 'v369_390_dark_bizcard_btns.png'))
        # z-index — toast 가 시트 위
        Z0 = json.loads(pg.evaluate("""() => JSON.stringify({
          modalZ: Number(getComputedStyle(document.getElementById('v358CardModal')).zIndex) || 0,
          toastZ: Number(getComputedStyle(document.getElementById('ch3Toast')).zIndex) || 0
        })"""))
        check('R24 #ch3Toast z-index 가 명함 시트(100020)보다 위', Z0['toastZ'] > Z0['modalZ'] and Z0['modalZ'] == 100020, Z0)
        # 저장 → 앱 안 저장 + 토스트 (시트 위에 보이는 z-index)
        toast_clear(pg)
        pg.evaluate("() => { document.getElementById('v358cmSavePng').click(); }")
        pg.wait_for_timeout(300)
        D1 = json.loads(pg.evaluate("""() => JSON.stringify({
          toast: (function(){ var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; })(),
          ls: !!localStorage.getItem('jb358_bizcard_v1'), modal: !!(document.getElementById('v358CardModal') && !document.getElementById('v358CardModal').hidden),
          toastZ: Number(getComputedStyle(document.getElementById('ch3Toast')).zIndex) || 0
        })"""))
        check('R24b 「저장」 → 명함을 앱에 저장 + 토스트 "명함을 저장했어요" (시트 유지 · 토스트 z-index > 시트)',
              D1['toast'] == '명함을 저장했어요' and D1['ls'] and D1['modal'] and D1['toastZ'] > Z0['modalZ'], D1)
        # ⬇️ 내려받기 → PNG 갤러리/다운로드 + 토스트
        toast_clear(pg)
        pg.evaluate("() => { try{ window.AndroidBridge.savePngToGallery = function(){ return ''; }; }catch(e){} window.__dlClicks = 0; var oc = HTMLAnchorElement.prototype.click; HTMLAnchorElement.prototype.click = function(){ if(this.download){ window.__dlClicks++; window.__dlName = this.download; window.__dlHref = String(this.href||'').slice(0,22); return; } return oc.apply(this, arguments); }; document.getElementById('v358cmDownload').click(); }")
        pg.wait_for_timeout(400)
        D2 = json.loads(pg.evaluate("() => JSON.stringify({ toast: (function(){ var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; })(), dl: window.__dlClicks || 0, name: window.__dlName || '', href: window.__dlHref || '' })"))
        check('R25 「⬇️ 내려받기」 → PNG 내보내기(다운로드 anchor · june-bee-card-*.png · data:image/png) + 토스트 "명함 사진을 내려받았어요"',
              D2['toast'] == '명함 사진을 내려받았어요' and D2['dl'] == 1 and D2['name'].startswith('june-bee-card-') and D2['href'].startswith('data:image/png'), D2)
        # 📤 공유 → AndroidBridge.shareImage 먼저
        toast_clear(pg)
        pg.evaluate("() => { window.__shareCalls.length = 0; window.__shareOk = true; }")
        pg.evaluate("() => { document.getElementById('v358cmShare').click(); }")
        pg.wait_for_timeout(500)
        D3 = json.loads(pg.evaluate("() => JSON.stringify({ calls: window.__shareCalls, toast: (function(){ var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; })() })"))
        check('R26 「📤 공유」 → AndroidBridge.shareImage(pngDataUrl, text) 먼저 호출 (다른 앱 공유 시트 · 이미지 + 초대 링크 글) · 토스트 "명함을 공유했어요"',
              len(D3['calls']) == 1 and D3['calls'][0]['len'] > 100000 and D3['calls'][0]['head'].startswith('data:image/png') and 'https://june-bee.pages.dev/?invite=' in D3['calls'][0]['text'] and D3['toast'] == '명함을 공유했어요', D3)
        # shareImage 실패 → navigator.share/클립보드 폴백 유지
        toast_clear(pg)
        pg.evaluate("() => { window.__shareOk = false; window.__shareCalls.length = 0; window.__copied = ''; try{ Object.defineProperty(navigator, 'share', { configurable: true, value: undefined }); }catch(e){} try{ Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: function(s){ window.__copied = String(s); return Promise.resolve(); } } }); }catch(e){} document.getElementById('v358cmShare').click(); }")
        pg.wait_for_timeout(400)
        D4 = json.loads(pg.evaluate("() => JSON.stringify({ calls: window.__shareCalls.length, copied: window.__copied, toast: (function(){ var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; })() })"))
        check('R26b shareImage 실패 → 기존 폴백(클립보드에 초대 링크 글 복사 + "공유를 지원하지 않아 링크를 복사했어요")',
              D4['calls'] == 1 and 'https://june-bee.pages.dev/?invite=' in D4['copied'] and '링크를 복사' in D4['toast'], D4)
        check('R26c 명함 시트 흐름 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ------------------------------------------------------------
        # R27. mock 모드에선 폴링 안 함
        # ------------------------------------------------------------
        ctx, pg, errs, cfg = fresh(mock=True)
        pg.evaluate("() => { try{ window.jbOpenMessenger({tab:'chats'}); }catch(e){} }")
        pg.wait_for_timeout(1200)
        M0 = json.loads(pg.evaluate("() => JSON.stringify({ mock: JB_CH3_MESSENGER.isMock(), listPoll: JB_CH3_MESSENGER.v369.listPolling(), reqPoll: JB_CH3_MESSENGER.v369.reqPolling() })"))
        check('R27 mock 모드(세션 없음) → 목록·방 폴링 타이머 없음', M0['mock'] is True and M0['listPoll'] is False and M0['reqPoll'] is False, M0)
        ctx.close()

        browser.close()
except ImportError:
    print('  SKIP playwright 없음')

print('\n============================================')
print('v369 총 %d개 · PASS %d · FAIL %d' % (PASS + FAIL, PASS, FAIL))
if FAILED:
    print('FAILED:')
    for f in FAILED: print('  - ' + f)
sys.exit(1 if FAIL else 0)
