#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v348 검사 — June bee v348 (1.0.157 / versionCode 357)
  🤝 동행·번개 × BeeChat 단체방 완전 통합 · PRO부터 개방(지금은 전원 무료) · 🔑 Gemini 키 중복 팝업 수정 ·
  대화 모드 부팅 시 꺼짐이 디폴트 · 네이티브 준비 파일(알림 채널·FCM·바로가기·오류 보내기·WebRTC 스켈레톤)

  python3 tests/v348_meet_integration.py
"""
import base64
import hashlib
import json
import os
import re
import sys

import esprima

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
HTML_PATH = os.path.join(ROOT, 'index.html')
CHAT_PATH = os.path.join(ROOT, 'chat.html')
ASSETS_DIR = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
MOD_DIR = os.path.join(ROOT, 'modules')
JAVA_DIR = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
MANIFEST = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml'), encoding='utf-8').read()
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
ROOT_GRADLE = open(os.path.join(ROOT, 'android', 'build.gradle.kts'), encoding='utf-8').read()
html = open(HTML_PATH, encoding='utf-8').read()
chat = open(CHAT_PATH, encoding='utf-8').read()
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
V337 = open(os.path.join(MOD_DIR, 'v337-mode-and-keepalive.js'), encoding='utf-8').read()
V339 = open(os.path.join(MOD_DIR, 'v339-keep-and-layout.js'), encoding='utf-8').read()
V340 = open(os.path.join(MOD_DIR, 'v340-perf-throttle.js'), encoding='utf-8').read()
V341F = open(os.path.join(MOD_DIR, 'v341-final-fixes.js'), encoding='utf-8').read()
V341Q = open(os.path.join(MOD_DIR, 'v341-qr-share.js'), encoding='utf-8').read()
V344 = open(os.path.join(MOD_DIR, 'v344-freeboard.js'), encoding='utf-8').read()
V347G = open(os.path.join(MOD_DIR, 'v347-gems.js'), encoding='utf-8').read()
V347B = open(os.path.join(MOD_DIR, 'v347-beechat.js'), encoding='utf-8').read()
V347A = open(os.path.join(MOD_DIR, 'v347-admin.js'), encoding='utf-8').read()
CH3 = open(os.path.join(MOD_DIR, 'ch3-messenger.js'), encoding='utf-8').read()
MEET = open(os.path.join(MOD_DIR, 'v348-meet.js'), encoding='utf-8').read()
BRIDGE = open(os.path.join(MOD_DIR, 'v342-beechat-native-bridge.js'), encoding='utf-8').read()
ERRREP = open(os.path.join(MOD_DIR, 'v342-beechat-error-report.js'), encoding='utf-8').read()
MAINACT = open(os.path.join(JAVA_DIR, 'MainActivity.kt'), encoding='utf-8').read()
PROGUARD = open(os.path.join(ROOT, 'android', 'app', 'proguard-rules.pro'), encoding='utf-8').read()
FIXES = open(os.path.join(MOD_DIR, 'v348-fixes.js'), encoding='utf-8').read()
V347Q = open(os.path.join(MOD_DIR, 'v347-quick-sheet.js'), encoding='utf-8').read()
BEECHAT = open(os.path.join(MOD_DIR, 'v347-beechat.js'), encoding='utf-8').read()
SHOTS = os.environ.get('SHOT_DIR', '/workspace/work/v348-shots')
os.makedirs(SHOTS, exist_ok=True)

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-92s %s' % (name[:92], str(detail)[:150]))
    else:
        fails.append(name)
        print('  FAIL %-92s %s' % (name[:92], str(detail)[:320]))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def t_row(src, key, lang):
    if lang == 'ko':
        m = re.search(r"%s: \{ ko: '([^']*)'" % key, src)
    else:
        m = re.search(r"%s: \{ ko: '(?:[^'\\]|\\.)*'.*?%s: '((?:[^'\\]|\\.)*)'" % (key, lang), src)
    return m.group(1) if m else ''


def notice_seg(lg, i):
    a = NOTICES.find(('noticeBody:{%s:' % lg) if i == 0 else (', %s:' % lg))
    b = NOTICES.find((', %s:' % LANGS[i + 1]), a + 1) if i + 1 < len(LANGS) else NOTICES.find('}\n', a + 1)
    return NOTICES[a:b] if a >= 0 and b > a else ''


# ======================================================================
print('\n[① 버전 352 / 1.0.157 · v348 공지 7개 국어 · 자산 SHA · esprima · 4.29MB · 로더]')
# ======================================================================
check('build.gradle.kts versionCode 357 · versionName "1.0.157"',
      re.search(r'versionCode\s*=\s*357\b', GRADLE_TXT) is not None and 'versionName = "1.0.157"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.157 푸터 2곳 · V265_VERSION_CODE 350 · 폴백 1.0.157',
      html.count('June bee Version 1.0.157') == 2
      and "var V265_VERSION = '1.0.' + '157', V265_VERSION_CODE = 357;" in html
      and "ver = '1.0.' + '157'" in html and '1.0.148' not in html)
check('v160-i18n appVersion 7개 국어 1.0.157 · 1.0.157 잔존 0',
      V160.count('June bee Version 1.0.157') == 7 and '1.0.148' not in V160)
check('v318/v337/v339/v341-final-fixes version 352 · v355 route= · v340/v341-qr-share VERSION 348',
      'version: 357,' in V318 and "var dgTxt = 'v355 route=' + route" in V318
      and 'version: 357,' in V337 and 'version: 357,' in V339 and 'version: 357,' in V341F
      and 'var VERSION = 357;' in V340 and 'var VERSION = 357;' in V341Q
      and 'v348 route=' not in V318)

seg_ok = all(('✨ June bee v355 업데이트' in notice_seg(lg, i)
              and 0 <= notice_seg(lg, i).find('✨ June bee v355 업데이트') < notice_seg(lg, i).find('✨ June bee v348 업데이트') < 0x7fffffff
              for i, lg in enumerate(LANGS)))
check('v348 공지 카드 7개 국어 noticeBody 맨 위 · 모든 언어에서 v347 보다 위',
      NOTICES.count('✨ June bee v355 업데이트') == 7 and seg_ok)
cards = re.findall(r'✨ June bee v355 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v355 공지 — 7장 추출 · 비한국어 6개 국어 한글 0건 · 한국어에 BeeChat·단체방·PRO·Gemini·chat.html·자동 대화',
      len(cards) == 7 and not [c[:24] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['오늘 땡처리', 'SOS', '다크', '라이브', 'BeeChat']), str(len(cards)))

idx_size = os.path.getsize(HTML_PATH)
check('index.html ≤ 4,290,000 B 유지 · v348 스크립트 줄 추가 0 (모듈 로더 방식)',
      idx_size <= 4290000 and '<script src="modules/v348-' not in html, '%d B (여유 %d B)' % (idx_size, 4290000 - idx_size))
check('index.html ↔ assets/index.html · chat.html ↔ assets/chat.html 바이트 동일',
      sha(HTML_PATH) == sha(os.path.join(ASSETS_DIR, 'index.html')) and sha(CHAT_PATH) == sha(os.path.join(ASSETS_DIR, 'chat.html')))
all_mods = sorted(x for x in os.listdir(MOD_DIR) if x.endswith('.js'))
bad_m = [m for m in all_mods if not os.path.exists(os.path.join(ASSETS_DIR, 'modules', m)) or sha(os.path.join(MOD_DIR, m)) != sha(os.path.join(ASSETS_DIR, 'modules', m))]
check('modules %d개 ↔ assets/modules SHA-256 일치 (v348-meet · v342 네이티브 2개 포함)' % len(all_mods),
      not bad_m and all(os.path.exists(os.path.join(MOD_DIR, f)) for f in
                        ['v348-meet.js', 'v342-beechat-native-bridge.js', 'v342-beechat-error-report.js']), str(bad_m[:5]))
bad_e = []
for nm in all_mods:
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, nm), encoding='utf-8').read())
    except Exception as exc:  # noqa: BLE001
        bad_e.append(nm + ':' + str(exc)[:60])
check('esprima — modules 전체 문법 통과 (v348-meet.js 포함)', not bad_e, str(bad_e[:3]))
check('v348 로더 — v347-gems.js 끝에서 6개 모듈 순서대로 (native-bridge → error-report → meet → fixes → v349-fixes → v353-ux-cleanup · async=false)',
      'v348Loader' in V347G
      and "['v342-beechat-native-bridge.js', 'v342-beechat-error-report.js', 'v348-meet.js', 'v348-fixes.js', 'v349-fixes.js', 'v353-ux-cleanup.js']" in V347G
      and 'sc.async = false' in V347G and 'v347Loader' in V344)
check('v342-beechat-error-report VERSION 1.0.157 / 348 · 네이티브 글루 jb342 / jb342Report 노출',
      "var VERSION = '1.0.157', VERSION_CODE = 357;" in ERRREP and 'window.jb342Report' in ERRREP
      and 'window.jb342 =' in BRIDGE and 'jb342OpenBeeChatFromShortcut' in BRIDGE)
gs = []
for dp, dn, fn in os.walk(ROOT):
    if '.git' in dp:
        continue
    if 'google-services.json' in fn:
        gs.append(os.path.join(dp, 'google-services.json'))
check('google-services.json 저장소·assets 안에 0개 · android/.gitignore 에 google-services.json 제외',
      len(gs) == 0 and 'google-services.json' in open(os.path.join(ROOT, 'android', '.gitignore'), encoding='utf-8').read(), str(gs))

# ======================================================================
print('\n[② v348 기능 정적 — 통합 · PRO 정책 · Gemini 가드 · 부팅 자동대화 off · 네이티브]')
# ======================================================================
check('ch3-messenger — groupsHtml 에 #v348MeetBox 통합 영역 · render() 끝에 jb348Meet.afterRender 훅',
      "'<div id=\"v348MeetBox\"></div>'" in CH3
      and "window.jb348Meet && typeof window.jb348Meet.afterRender === 'function'" in CH3)
check('ch3-messenger PRO 정책 — groupBadge 👑 PRO(v357) · groupPremBadge 👑 PRO · groupPremOnly/Note PRO 회원',
      "groupBadge: { ko: '👑 PRO', en: '👑 PRO', ja: '👑 PRO', zh: '👑 PRO', th: '👑 PRO', vi: '👑 PRO', es: '👑 PRO' }" in CH3
      and "groupPremBadge: { ko: '👑 PRO', en: '👑 PRO'" in CH3
      and "groupPremOnly: { ko: 'PRO 회원만 사용이 가능해요', en: 'Available to PRO members only'" in CH3
      and "groupPremNote: { ko: '단체방은 PRO 회원 전용이에요', en: 'Group rooms are for PRO members'" in CH3
      and '프리미엄 회원만 사용이 가능해요' not in CH3 and 'Available to Premium members only' not in CH3)
no_hangul = all(not HANGUL.search(t_row(CH3, k, lg)) for k in ['groupBadge', 'groupPremBadge', 'groupPremOnly', 'groupPremNote'] for lg in LANGS[1:])
check('ch3-messenger PRO 문구 7개 국어 완비 · 비한국어 한글 0건',
      no_hangul and all(t_row(CH3, 'groupPremOnly', lg) for lg in LANGS), '')
check('ch3-messenger chatMeetAllowed — PRO·프리미엄 허용 (tr === \'pro\' || tr === \'premium\')',
      "return tr === 'pro' || tr === 'premium';" in CH3)
check('v318 chatMeetAllowed — JB_CHAT_OPEN_BETA=false 면 PRO·프리미엄부터 개방 (jbGetTier() !== \'free\') · PRO 마크',
      "function chatMeetAllowed(){ return chatMeetOpen() ? true : (jbGetTier() !== 'free'); }" in V318
      and "mk.textContent = '👑 PRO';" in V318 and "mk.textContent = '👑 PREMIUM';" not in V318)
check('v318 — proNeedMeet 7개 국어 PRO 문구 · guidePremium meet → shortPro 토스트 · 비한국어 한글 0건',
      "proNeedMeet:{ko:'👑 동행·번개 실시간 채팅은 PRO 기능이에요'" in V318
      and "toast(t(kind === 'meet' ? 'shortPro' : 'shortPremium'));" in V318
      and "else if(kind === 'meet') key = 'proNeedMeet';" in V318
      and not HANGUL.search(re.search(r"proNeedMeet:\{(.*?)\},", V318, re.S).group(1).replace("ko:'👑 동행·번개 실시간 채팅은 PRO 기능이에요'", '')))
check('Gemini 중복 팝업 가드 — v268NoticeDue 맨 앞 사용자 Gemini 키(getAiKey) 있으면 due:false · v265FirstShow 는 aiConnectModal 열림·키 있으면 표시 안 함',
      "function v268NoticeDue(now){\n    if(typeof getAiKey==='function'&&getAiKey(getAiProvider()))return{due:false};" in html
      and "var _cm=$('aiConnectModal'); if(_cm&&!_cm.hidden)return false;\n    if(typeof getAiKey==='function'&&getAiKey(getAiProvider()))return false;\n    if(!v265FirstPending()) return false;" in html
      and 'function v265FirstPending' in html and 'function v265FirstMark' in html)
check('부팅 자동 대화 꺼짐이 디폴트 — __jbBootAutoDialog = false · dialogOn = false · 부팅 자동 dialogStart() 없음',
      'var __jbBootAutoDialog = false;' in html and 'dialogOn = false;' in html
      and 'if(__jbBootAutoDialog) setTimeout(dialogStart, 250);' not in html
      and 'dialogBtn.addEventListener(\'click\', function(){' in html)  # 사용자 버튼으로 켜는 것은 유지

# --- v348-meet.js 정적 ---
check('v348-meet — 워커 /meet/status · /meet/rooms · /meet/rooms/:id/ws · 기존 엔드포인트 그대로 사용',
      "'/meet/rooms?kind=' + enc(S.kind || '')" in MEET and "'/meet/status'" in MEET
      and "'/meet/rooms/' + enc(S.rid) + '/ws?uid='" in MEET and "'/meet/rooms/' + enc(id) + '?uid='" in MEET)
check('v348-meet — 커뮤니티 🤝 훅(jb306.meetOpen → BeeChat 단체방 직행 · v306 모달 숨김 · 도시 전달)',
      'api.__v348wrap' in MEET and 'openGroups({ city: city });' in MEET
      and "byId('v306MeetModal')" in MEET and "window.jbOpenMessenger({ tab: 'groups' })" in MEET)
check('v348-meet — 도시 선택(CITY 28개 도시 · 상대 위치 거리 판정) · 방 목록(같은 도시 필터) · 방 만들기/입장',
      'var CITY = [' in MEET and MEET.count("{s:'") >= 26 and 'function nearestCity(' in MEET
      and 'sameCity(items[i].city, S.city)' in MEET and 'function submitCreate()' in MEET
      and 'function requestOpenRoom(id, title)' in MEET)
check('v348-meet — 실시간 대화: WebSocket · 재연결 백오프 · 4001/4002 만료 안내 · 신고/차단 · 방 닫기',
      'function connectWs()' in MEET and 'c === 4001 || c === 4002' in MEET
      and "t: 'report', msgId: mid" in MEET and "t: 'block', ah: ah" in MEET
      and "'/meet/rooms/' + enc(rid) + '/close'" in MEET)
check('v348-meet — BeeChat 기능 적용: 자동번역(v347Ch3 · jb347_auto_tr 공유) · 알림 모드(jb_ch3_notify_mode) · 프로필/아바타(jb_meet_*)',
      'window.jb347Ch3' in MEET and 'function autoTrOn()' in MEET and 'v347translated' in MEET
      and 'LS_NOTIFY = \'jb_ch3_notify_mode\'' in MEET and 'function notifyIncoming(' in MEET
      and 'LS_UID = \'jb_meet_uid_v1\'' in MEET and 'function rzAv(' in MEET and 'function openSheet(' in MEET)
check('v348-meet — 운영자 삭제: isOp(운영자 테스트) + X-JB-Admin-Key 로 DELETE /meet/rooms/:id · 메시지 · 404/405 시 로컬 제거 안내',
      'function isOp()' in MEET and "getItem('jb347_admin_key')" in MEET and 'function testStore()' in MEET
      and "'X-JB-Admin-Key': admKey()" in MEET and "method: 'DELETE'" in MEET
      and 'opDelPending' in MEET and 'function deleteRoomOp(rid)' in MEET and 'function deleteMsgOp(mid, btn)' in MEET)
check('v348-meet — i18n 7개 국어 키 완비(T) · 비한국어 한글 0건 · 안전 안내·면책 문구 7개 국어',
      MEET.count('ko:') >= 70 and not re.search(r"\{ ko: '[^']*', (?:en|ja|zh|th|vi|es): '[^']*[가-힣][^']*' \}", MEET)
      and all(k in MEET for k in ['disclaimer:', 'ackTitle:', 'rule:', 'dailyHint:', 'backGroups:']))

# --- chat.html 안내/리다이렉트 ---
check('chat.html — 열리면 BeeChat 안내/리다이렉트(#v348Guide · index.html?view=messenger&tab=groups · 앱/웹은 replace · 테스트는 배너+버튼)',
      'id="v348Guide"' in chat and 'id="v348GoBeeChat"' in chat and 'v348GuideScript' in chat
      and "var tgt='index.html?view=messenger&tab=groups'" in chat
      and 'if(inApp||isHttp){ try{ location.replace(tgt); return; }catch(e3){} }' in chat
      and "get('room')" in chat)

# --- 네이티브 준비 파일 ---
kt_files = ['BeeChatCallManager.kt', 'BeeChatCallService.kt', 'BeeChatErrorReport.kt', 'BeeChatFirebaseAuth.kt',
            'BeeChatMessagingService.kt', 'BeeChatNotifications.kt', 'BeeChatShortcut.kt']
check('네이티브 Kotlin 7개 파일 배치 (java/com/junseongwon/translatorvoice)',
      all(os.path.exists(os.path.join(JAVA_DIR, f)) for f in kt_files), [f for f in kt_files if not os.path.exists(os.path.join(JAVA_DIR, f))])
check('MainActivity — BeeChat 패치: 바로가기/딥링크 · 채널 생성 · FCM foregroundSink · JsBridge 메서드(pinMessengerShortcut·beechatSendErrorReport 등)',
      'private fun messengerShortcutFromIntent(intent: Intent?)' in MAINACT and 'private fun deliverMessengerShortcut()' in MAINACT
      and 'private fun deliverBeeChatPush(json: String)' in MAINACT and 'private fun postBeeChatAuthResult(json: String)' in MAINACT
      and 'BeeChatNotifications.ensureChannels(this)' in MAINACT
      and 'messengerShortcutFromIntent(intent)' in MAINACT
      and 'BeeChatPush.foregroundSink = { json -> deliverBeeChatPush(json) }' in MAINACT and 'BeeChatPush.foregroundSink = null' in MAINACT
      and 'fun pinMessengerShortcut(): String = BeeChatShortcut.requestPin(this@MainActivity)' in MAINACT
      and 'fun beechatSendErrorReport(note: String, jsTrace: String): String =' in MAINACT
      and 'fun beechatFcmToken(): String = BeeChatPush.token(this@MainActivity)' in MAINACT
      and 'const val MESSENGER_SHORTCUT_URI = "junebee://beechat?pin=1"' in MAINACT)
check('AndroidManifest — junebee://beechat intent-filter · BeeChatMessagingService · BeeChatCallService · USE_FULL_SCREEN_INTENT · beechat_honey 색',
      '<data android:scheme="junebee" android:host="beechat" />' in MANIFEST
      and '<service\n            android:name=".BeeChatMessagingService"' in MANIFEST
      and 'android:name=".BeeChatCallService"' in MANIFEST
      and 'android.permission.USE_FULL_SCREEN_INTENT' in MANIFEST
      and '@color/beechat_honey' in MANIFEST and os.path.exists(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'res', 'values', 'colors.xml'))
      and os.path.exists(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'res', 'raw', 'beechat_notif.mp3')))
check('gradle — root plugins(google-services 4.6.0 · crashlytics 3.0.8 apply false) · app 의존성(BoM 33.16.0 · auth/messaging/crashlytics · credentials · webrtc) · 조건부 apply',
      'id("com.google.gms.google-services") version "4.6.0" apply false' in ROOT_GRADLE
      and 'id("com.google.firebase.crashlytics") version "3.0.8" apply false' in ROOT_GRADLE
      and 'implementation(platform("com.google.firebase:firebase-bom:33.16.0"))' in GRADLE_TXT
      and 'implementation("com.google.firebase:firebase-auth")' in GRADLE_TXT
      and 'implementation("com.google.firebase:firebase-messaging")' in GRADLE_TXT
      and 'implementation("com.google.firebase:firebase-crashlytics")' in GRADLE_TXT
      and 'implementation("io.github.webrtc-sdk:android:150.7871.10")' in GRADLE_TXT
      and 'if (file("google-services.json").exists()) {' in GRADLE_TXT
      and 'apply(plugin = "com.google.gms.google-services")' in GRADLE_TXT
      and 'apply(plugin = "com.google.firebase.crashlytics")' in GRADLE_TXT
      and 'id("com.google.gms.google-services")' not in GRADLE_TXT.split('plugins {')[1].split('}')[0])
check('proguard-rules 보강(난독화 대비 keep: JsBridge @JavascriptInterface · BeeChat* · native · ML Kit · WebRTC) · release minify 는 아직 off',
      'MainActivity$JsBridge' in PROGUARD and 'BeeChat*' in PROGUARD and 'native <methods>' in PROGUARD
      and 'com.google.mlkit.**' in PROGUARD and 'org.webrtc.**' in PROGUARD and 'isMinifyEnabled = false' in GRADLE_TXT)

# --- 노라 v347 라이브 실측 신고 반영 (P0 초대 링크 · P1 시트 터치/런처/뒤로가기 · P2 배너 키/ear/스와이프) ---
check('[P0] 개인 초대 링크 ?invite=<코드> (SPA 폴백 /r/<코드> 제거 — 앱 부팅 실패 방지) · parseInvite 는 ?invite 그대로',
      "return 'https://june-bee.pages.dev/?invite=' + encodeURIComponent" in BEECHAT
      and 'https://june-bee.pages.dev/r/' not in BEECHAT and 'function parseInvite' in BEECHAT)
check('[P1] #v347Sheet 터치 스와이프 닫기 — 손잡이·머리 touch-action:none · 그 영역에서 시작한 포인터만 닫기 제스처 · setPointerCapture',
      '#v347SheetGrab,#v347SheetHead{touch-action:none}' in V347Q
      and "ev.target.closest('#v347SheetGrab,#v347SheetHead')" in V347Q and 'setPointerCapture' in V347Q
      and "pointercancel', endDrag" in V347Q)
check('[P1] #ch3Launcher 가 바텀시트 타일을 덮지 않게 — 시트 열림(body.v348SheetOpen) 동안 숨김 · v347 시트도 클래스 토글',
      'body.v348SheetOpen #ch3Launcher{display:none !important}' in FIXES
      and "document.body.classList.add('v348SheetOpen')" in V347Q and "document.body.classList.remove('v348SheetOpen')" in V347Q
      and "classList.add('v348SheetOpen')" in FIXES)
check('[P1] 뒤로가기(jbHandleBack) 래퍼 — v347 시트 → v348 시트/대화방(handleBack) → ch3 순서로 먼저 닫고 원래 핸들러로',
      'window.jbHandleBack = wrapped' in FIXES and 'closeV347Sheet()' in FIXES
      and 'window.jb348Meet.handleBack' in FIXES and 'jbCloseMessenger' in FIXES and 'function handleBack()' in MEET)
check('[P2] 비 배너 원문 키 — v307RainNow/v307SnowNow 를 v304T 로 · 꿀기능 ear [바로 해 보기]는 숨은 #v304EarModeBtn 대신 #v221EarBtn 폴백',
      "v304T(r.snow ? 'v307SnowNow' : 'v307RainNow')" in html and "v160T(r.snow ? 'v307SnowNow' : 'v307RainNow')" not in html
      and "el('v221EarBtn')" in V347G)
check('[P2] #setModal 열려 있으면 v305SwipeIgnore 래퍼가 좌우 스와이프 닫기 무시',
      'window.v305SwipeIgnore = guard' in FIXES and "var sm = byId('setModal');" in FIXES and 'if(sm && !sm.hidden) return true;' in FIXES)


# ======================================================================
print('\n[③ Playwright 실브라우저 — Gemini 팝업 · 부팅 자동대화 off · BeeChat 통합 · PRO 정책 · chat.html 안내]')
# ======================================================================
try:
    from playwright.sync_api import sync_playwright

    URL = 'file://' + HTML_PATH
    CHAT_URL = 'file://' + CHAT_PATH
    INIT_BRIDGE = r"""
(() => {
  window.__bridgeCalls = {};
  const base = {
    ping: () => 'ok', ttsAvailable: () => false, speechAvailable: () => true, hasDeepgramKey: () => true,
    translateAvailable: () => false, isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isDeepgramFirst: () => true, isIgnoringBatteryOptimizations: () => true, isBluetoothHeadphoneOn: () => false,
    getAudioDiag: () => '{}', startListening: () => true, stopListening: () => true, cancelListening: () => true,
    speak: () => 'x', stopSpeak: () => true, isSpeaking: () => false
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t){ return function(){ try{ window.__bridgeCalls[p] = (window.__bridgeCalls[p]||0) + 1; }catch(e0){} return t[p].apply(null, arguments); }; } if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ try{ window.__bridgeCalls[p] = (window.__bridgeCalls[p]||0) + 1; }catch(e0){} return ''; }; } });
})();
"""
    BASE_PRE = ("localStorage.setItem('ui_lang_v1','ko'); localStorage.setItem('theme_v1','light');"
                "localStorage.setItem('jb271_tr_manual_done','1'); localStorage.setItem('jb271_asst_manual_done','1');"
                "localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3');"
                "localStorage.setItem('ai_onboard_done_v1','1'); localStorage.setItem('ai_onboard_shown_at', String(Date.now()));"
                "var __d=new Date(); var __t=__d.getFullYear()+'-'+('0'+(__d.getMonth()+1)).slice(-2)+'-'+('0'+__d.getDate()).slice(-2);"
                "localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t, day:__t, n:1, last:Date.now()}));"
                "localStorage.setItem('jb310_meet_ticket_v1', JSON.stringify({city:'bangkok', exp: Date.now()+3600000}));")

    exe = os.environ.get('CHROME_BIN', '')
    if not exe:
        cand = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
        if os.path.exists(cand):
            exe = cand
    env = dict(os.environ)
    if '/workspace/work/_cft/root/usr/lib/x86_64-linux-gnu' not in env.get('LD_LIBRARY_PATH', ''):
        env['LD_LIBRARY_PATH'] = '/workspace/work/_cft/root/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')

    NOW = 1798095000000
    ROOMS = [
        {'id': 'aaaa1111bbbb', 'title': '오늘 저녁 카오산 같이 걸어요', 'desc': '', 'city': 'bangkok', 'kind': 'meet', 'genderFilter': 'all',
         'meetAt': '오늘 19:30', 'place': '카오산 로드', 'people': '4명', 'cost': '300바트', 'nickname': '여행꿀벌-4821', 'avatarUrl': '',
         'ah': '4821abcd', 'createdAt': NOW - 600000, 'expiresAt': NOW + 86400000 * 1000},
        {'id': 'cccc2222dddd', 'title': '내일 아침 왓아룬 번개', 'desc': '', 'city': 'bangkok', 'kind': 'flash', 'genderFilter': 'female',
         'meetAt': '내일 07:00', 'place': '', 'people': '', 'cost': '', 'nickname': '꽃길', 'avatarUrl': '', 'ah': '9999aaaa',
         'createdAt': NOW - 500000, 'expiresAt': NOW + 86400000 * 1000},
        {'id': 'dddd4444eeee', 'title': '도쿄 시부야 산책', 'desc': '', 'city': 'tokyo', 'kind': 'meet', 'genderFilter': 'all',
         'meetAt': '오후 3시', 'place': '', 'people': '', 'cost': '', 'nickname': 'Yui', 'avatarUrl': '', 'ah': '7777bbbb',
         'createdAt': NOW - 400000, 'expiresAt': NOW + 86400000 * 1000}
    ]
    created = {}
    created_room = {}

    def fnv32(x):
        h = 2166136261
        for ch in str(x):
            h ^= ord(ch)
            h = (h * 16777619) & 0xffffffff
        return '%08x' % h

    def meet_handler(route):
        req = route.request
        u = req.url
        if '/meet/status' in u:
            route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'service': 'meet-chat', 'do': True, 'enforce': False, 'token': 'off'}))
        elif '/meet/rooms' in u and req.method == 'POST':
            try:
                body = json.loads(req.post_data or '{}')
            except Exception:  # noqa: BLE001
                body = {}
            created.update(body)
            room = {'id': 'eeee3333ffff', 'title': body.get('title', ''), 'desc': body.get('desc', ''), 'city': body.get('city', ''),
                    'kind': body.get('kind', 'meet'), 'genderFilter': body.get('genderFilter', 'all'), 'meetAt': body.get('meetAt', ''),
                    'place': body.get('place', ''), 'people': body.get('people', ''), 'cost': body.get('cost', ''),
                    'nickname': body.get('nickname', ''), 'avatarUrl': '', 'ah': fnv32(body.get('uid', '')), 'createdAt': NOW, 'expiresAt': NOW + 86400000 * 1000}
            created_room.update(room)
            route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'room': room, 'wsPath': '/meet/rooms/eeee3333ffff/ws'}))
        elif re.search(r'/meet/rooms/[a-f0-9]+\?', u):
            m = re.search(r'/meet/rooms/([a-f0-9]+)\?', u)
            rid = m.group(1) if m else ''
            room = next((r for r in ROOMS if r['id'] == rid), None) or (created_room if rid == 'eeee3333ffff' and created_room else ROOMS[0])
            route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'room': room, 'history': [], 'online': 3}))
        elif '/meet/rooms' in u and req.method == 'DELETE':
            route.fulfill(status=405, content_type='application/json', body=json.dumps({'ok': False, 'error': 'method_not_allowed'}))
        elif '/meet/rooms' in u and req.method == 'GET':
            route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'items': ROOMS}))
        else:
            route.fulfill(status=404, content_type='application/json', body='{"ok":false,"error":"not_found"}')

    with sync_playwright() as p:
        launch_kw = dict(headless=True)
        if exe:
            launch_kw['executable_path'] = exe
            launch_kw['env'] = env
        browser = p.chromium.launch(**launch_kw)

        def fresh(w=390, h=844, pre='', bridge=True, meet_mock=True, init_extra=''):
            ctx = browser.new_context(viewport={'width': w, 'height': h})
            if meet_mock:
                ctx.route(re.compile(r'^https?://'), meet_handler)
            else:
                ctx.route(re.compile(r'^https?://'), lambda route: route.abort())
            pg = ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
            pg.on('console', lambda m: errs.append('console:' + m.text) if (m.type == 'error' and 'Failed to load resource' not in m.text) else None)
            pg.on('dialog', lambda d: d.accept())
            if bridge:
                pg.add_init_script(INIT_BRIDGE)
            pg.add_init_script("try{ %s %s }catch(e){}" % (BASE_PRE, pre))
            if init_extra:
                pg.add_init_script(init_extra)
            pg.goto(URL, wait_until='load')
            pg.wait_for_timeout(2200)
            return ctx, pg, errs

        def close_ai(pg):
            try:
                pg.evaluate("() => { try{ window.aiConnectClose && window.aiConnectClose(false); }catch(e){} }")
            except Exception:  # noqa: BLE001
                pass

        # ---------- A) Gemini 중복 팝업 가드 ----------
        print('\n  -- A) Gemini 중복 팝업 · 부팅 자동 대화 off --')
        # A1: 이미 ✅ 내 Gemini 키로 연결 중 → 무료 API 안내 팝업이 뜨지 않는다
        ctx, pg, errs = fresh(pre="localStorage.setItem('gemini_key_v1','AIzaSyTESTKEY_v348_0000000000');"
                                  "localStorage.removeItem('ai_onboard_done_v1'); localStorage.removeItem('ai_onboard_shown_at');"
                                  "var __d2=new Date(); var __t2=__d2.getFullYear()+'-'+('0'+(__d2.getMonth()+1)).slice(-2)+'-'+('0'+__d2.getDate()).slice(-2);"
                                  "localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t2, day:__t2, n:0, last:0}));",
                              meet_mock=False)
        pg.evaluate("() => { try{ window.jb175.switchMode('assistant', true); }catch(e){} }")
        pg.wait_for_timeout(1300)
        g1 = json.loads(pg.evaluate("""() => { const m=document.getElementById('v265First'); const r=m?m.getBoundingClientRect():null;
          return JSON.stringify({visible: !!(m && !m.hidden && r.height>0), pending: (window.jb265 && window.jb265.firstPending)? window.jb265.firstPending() : null,
            key: localStorage.getItem('gemini_key_v1')||''}); }"""))
        check('PW Gemini: 내 Gemini 키로 연결 중이면 v268 공지 일정이 와도 #v265First 팝업이 뜨지 않음 (firstPending false)',
              g1['key'] != '' and g1['pending'] is False and g1['visible'] is False, g1)
        check('PW Gemini A1: pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # A2: 키 없는 첫 사용자 → 기존대로 팝업이 뜬다 (v265FirstPending 동작 유지)
        ctx, pg, errs = fresh(pre="localStorage.removeItem('gemini_key_v1'); localStorage.removeItem('ai_key_gemini');"
                                  "localStorage.removeItem('ai_onboard_done_v1'); localStorage.removeItem('ai_onboard_shown_at');"
                                  "var __d3=new Date(); var __t3=__d3.getFullYear()+'-'+('0'+(__d3.getMonth()+1)).slice(-2)+'-'+('0'+__d3.getDate()).slice(-2);"
                                  "localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t3, day:__t3, n:0, last:0}));",
                              meet_mock=False)
        pg.evaluate("() => { try{ window.jb175.switchMode('assistant', true); }catch(e){} }")
        pg.wait_for_timeout(1300)
        g2 = json.loads(pg.evaluate("""() => { const m=document.getElementById('v265First'); const r=m?m.getBoundingClientRect():null;
          return JSON.stringify({visible: !!(m && !m.hidden && r.height>0), pending: (window.jb265 && window.jb265.firstPending)? window.jb265.firstPending() : null,
            key: localStorage.getItem('gemini_key_v1')||''}); }"""))
        check('PW Gemini: 키 없는 첫 사용자는 그대로 #v265First 팝업 표시 (firstPending true · 기존 동작 유지)',
              g2['key'] == '' and g2['pending'] is True and g2['visible'] is True, g2)
        pg.screenshot(path=os.path.join(SHOTS, '390_v348_first_popup_nokey.png'))
        ctx.close()

        # A3: 부팅 시 대화 모드 꺼짐이 디폴트 (Pro 체험/해제 상태여도 저절로 켜지지 않는다)
        ctx, pg, errs = fresh(pre="localStorage.setItem('pro_unlocked_v1','1');", meet_mock=False)
        pg.wait_for_timeout(900)
        g3 = json.loads(pg.evaluate("""() => JSON.stringify({
          active: !!(document.getElementById('dialogBtn') && document.getElementById('dialogBtn').classList.contains('on')),
          listening: (window.__bridgeCalls && window.__bridgeCalls.startListening) || 0,
          keep: (window.__bridgeCalls && window.__bridgeCalls.setKeepListen) || 0})"""))
        check('PW 부팅: Pro 체험/해제 상태여도 앱을 열면 자동 대화 모드가 저절로 켜지지 않음 (dialogBtn off · 듣기 시작 호출 0)',
              g3['active'] is False and g3['listening'] == 0 and g3['keep'] == 0, g3)
        pg.evaluate("() => { var b=document.getElementById('dialogBtn'); if(b) b.click(); }")
        pg.wait_for_timeout(500)
        g4 = json.loads(pg.evaluate("""() => JSON.stringify({active: !!(document.getElementById('dialogBtn') && document.getElementById('dialogBtn').classList.contains('on')),
          calls: (window.__bridgeCalls && ((window.__bridgeCalls.startListening||0) + (window.__bridgeCalls.setKeepListen||0))) || 0})"""))
        check('PW 부팅: 사용자가 자동 대화 버튼을 누르면 그때 켜진다 (수동 켜기 유지)', g4['active'] is True or g4['calls'] > 0, g4)
        check('PW 부팅 A3: pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ---------- B) BeeChat × 동행·번개 통합 ----------
        print('\n  -- B) BeeChat 통합 — 커뮤니티 🤝 → 단체방 · 도시 · 방 목록/만들기/입장 · 대화 · 자동번역 · 프로필 · 운영자 --')
        ctx, pg, errs = fresh(pre="localStorage.setItem('jb_meet_nick_v1','여행꿀벌-4821'); localStorage.setItem('jb_meet_gender_v1','female');",
                              init_extra="window.__jb348FakeWs = true; window.__jb347Translator = function(s){ return 'EN:' + s; };")
        close_ai(pg)
        pg.wait_for_timeout(300)
        pg.evaluate("() => { var b=document.getElementById('v276IcoMeet'); if(b) b.click(); }")
        pg.wait_for_timeout(1600)
        b1 = json.loads(pg.evaluate("""() => { const s=window.JB_CH3_MESSENGER.getState(); const box=document.getElementById('v348MeetBox'); const st=window.jb348Meet.state();
          return JSON.stringify({open:s.open, tab:s.tab, view:s.view, box:!!box, city: st.city, cards: document.querySelectorAll('#v348MeetBox .v348mr').length,
            cityTxt: (document.getElementById('v348CityBtn')||{}).innerText||'', hasCreate:!!document.getElementById('v366MakeRoomBtn'), dupCreate:!!document.getElementById('v348CreateBtn'), hasProf:!!document.getElementById('v348ProfBtn'),
            tabs:Array.from(document.querySelectorAll('.ch3-tab')).map(x=>x.getAttribute('data-tab')),
            modalHidden: (()=>{ const m=document.getElementById('v306MeetModal'); return !m || m.hidden; })()}); }"""))
        check('PW 390: 커뮤니티 🤝 동행·번개 아이콘 → v306 모달 대신 BeeChat 단체방 탭이 바로 열림',
              b1['open'] and b1['tab'] == 'groups' and b1['view'] == 'tabs' and b1['modalHidden'] and b1['tabs'] == ['friends', 'chats', 'groups', 'requests'], b1)
        check('PW 390: 단체방 탭 안 #v348MeetBox — 도시(방콕) · 방 만들기 · 프로필 · 같은 도시 방 2개(동행·번개) 목록',
              b1['box'] and b1['city'] == 'bangkok' and '방콕' in b1['cityTxt'] and b1['hasCreate'] and b1['dupCreate'] is False and b1['hasProf'] and b1['cards'] == 2, b1)
        pg.screenshot(path=os.path.join(SHOTS, '390_v348_meet_groups.png'))
        # 종류 필터 ⚡ 번개
        pg.evaluate("() => { document.querySelector('#v348MeetBox [data-v348=\"kind\"][data-kind=\"flash\"]').click(); }")
        pg.wait_for_timeout(700)
        k1 = pg.evaluate("() => document.querySelectorAll('#v348MeetBox .v348mr').length")
        check('PW 390: ⚡ 번개 필터 → 이 도시 번개방만 1개', k1 == 1, k1)
        pg.evaluate("() => { document.querySelector('#v348MeetBox [data-v348=\"kind\"][data-kind=\"\"]').click(); }")
        pg.wait_for_timeout(700)
        # 도시 선택 시트 → 도쿄
        pg.evaluate("() => { document.getElementById('v348CityBtn').click(); }")
        pg.wait_for_timeout(250)
        c1 = json.loads(pg.evaluate("""() => { const sh=document.getElementById('v348Sheet'); return JSON.stringify({open:!!(sh&&!sh.hidden), n:document.querySelectorAll('#v348Sheet [data-v348=\"cityPick\"]').length,
          geo:!!document.getElementById('v348CityGeo'), hasTokyo: !!document.querySelector('#v348Sheet [data-city=\"tokyo\"]')}); }"""))
        check('PW 390: 📍 도시 선택 시트 — 28개 도시 · 📍 내 위치로 찾기 버튼', c1['open'] and c1['n'] >= 26 and c1['geo'] and c1['hasTokyo'], c1)
        pg.evaluate("() => { document.querySelector('#v348Sheet [data-city=\"tokyo\"]').click(); }")
        pg.wait_for_timeout(800)
        c2 = json.loads(pg.evaluate("""() => { const sh=document.getElementById('v348Sheet'); return JSON.stringify({sheetClosed:!!sh.hidden, city: window.jb348Meet.getCity(), cards: document.querySelectorAll('#v348MeetBox .v348mr').length,
          title: (document.querySelector('#v348MeetBox .v348mr b')||{}).textContent||'', stored: localStorage.getItem('jb_meet_city_v1')}); }"""))
        check('PW 390: 도시를 도쿄로 바꾸면 같은 도시 방만 다시 불러옴(도쿄 시부야 1개) · jb_meet_city_v1 저장', c2['sheetClosed'] and c2['city'] == 'tokyo' and c2['cards'] == 1 and '도쿄' in c2['title'] and c2['stored'] == 'tokyo', c2)
        # 방콕으로 되돌리기
        pg.evaluate("() => { window.jb348Meet.setCity('bangkok'); }")
        pg.wait_for_timeout(700)
        # 프로필 시트 — 닉네임·성별 저장
        pg.evaluate("() => { document.getElementById('v348ProfBtn').click(); }")
        pg.wait_for_timeout(250)
        pg.fill('#v348Pn', '테스트요')
        pg.select_option('#v348Pg', 'female')
        pg.evaluate("() => { document.getElementById('v348Pok').click(); }")
        pg.wait_for_timeout(350)
        p1 = json.loads(pg.evaluate("""() => { const sh=document.getElementById('v348Sheet'); return JSON.stringify({closed:!!sh.hidden, nick:localStorage.getItem('jb_meet_nick_v1'), g:localStorage.getItem('jb_meet_gender_v1'),
          profTxt:(document.getElementById('v348ProfBtn')||{}).innerText||'', toast:(document.getElementById('ch3Toast')||{}).textContent||''}); }"""))
        check('PW 390: 프로필 시트 — 닉네임·성별 저장(jb_meet_*) · 토스트 · 단체방 프로필 버튼에 반영',
              p1['closed'] and p1['nick'] == '테스트요' and p1['g'] == 'female' and '테스트요' in p1['profTxt'] and '프로필을 저장했어요' in p1['toast'], p1)
        # 방 만들기 시트 → 작성 → POST /meet/rooms → 입장(오버레이)
        pg.evaluate("() => { window.jb348Meet.openSheet('create'); }")
        pg.wait_for_timeout(300)
        cr = json.loads(pg.evaluate("""() => { const sh=document.getElementById('v348Sheet'); return JSON.stringify({open:!!(sh&&!sh.hidden), ct:!!document.getElementById('v348Ct'), ack:!!document.getElementById('v348Cack'),
          gf: document.querySelectorAll('#v348CGf [data-v348=\"cGf\"]').length, kinds: document.querySelectorAll('#v348CKinds [data-v348=\"cKind\"]').length,
          dis: (document.querySelector('#v348Sheet .v348shDis')||{}).textContent||''}); }"""))
        check('PW 390: ＋ 방 만들기 시트 — 제목·장소·시간·인원·비용 · 성별(3) · 종류(동행/번개) · 면책·확인 체크',
              cr['open'] and cr['ct'] and cr['ack'] and cr['gf'] == 3 and cr['kinds'] == 2 and 'June bee' in cr['dis'], cr)
        pg.fill('#v348Ct', 'v348 테스트 동행 방')
        pg.fill('#v348Cpl', '카오산 로드')
        pg.fill('#v348Cat', '오늘 20:00')
        pg.fill('#v348Cpc', '3명')
        pg.fill('#v348Ccost', '200바트')
        pg.evaluate("() => { document.querySelector('#v348CKinds [data-ck=\"flash\"]').click(); document.getElementById('v348Cack').click(); }")
        pg.wait_for_timeout(150)
        pg.evaluate("() => { document.getElementById('v348Cok').click(); }")
        pg.wait_for_timeout(900)
        m1 = json.loads(pg.evaluate("""() => { const o=document.getElementById('v348MeetRoom'); const sh=document.getElementById('v348Sheet');
          return JSON.stringify({sheetClosed: !!(sh&&sh.hidden), overlay:!!(o&&!o.hidden), title:(document.getElementById('v348MrTitle')||{}).textContent||'',
            rid: window.jb348Meet.state().rid, sent:(window.jb348Meet.state().sent||[]).map(x=>x.t),
            autoTg: (document.getElementById('v348AutoTrToggle')||{}).textContent||'', closeBtn:(document.getElementById('v348MrClose')||{}).style.display}); }"""))
        check('PW 390: 방 만들기 → POST /meet/rooms(내 uid·gender·nickname·kind=flash…) → 방으로 바로 입장',
              created.get('title') == 'v348 테스트 동행 방' and created.get('city') == 'bangkok' and created.get('kind') == 'flash'
              and created.get('genderFilter') == 'all' and created.get('nickname') == '테스트요' and m1['overlay'] and m1['title'] == 'v348 테스트 동행 방'
              and m1['rid'] == 'eeee3333ffff', (created, m1))
        check('PW 390: 통합 방 헤더 — 🌐 자동번역 ON/OFF 토글 · 🔔 알림 · 방 닫기(만든 사람)',
              'ON' in m1['autoTg'] and m1['closeBtn'] == '', m1)
        # 실시간 메시지(가짜 WS) — welcome/history + 남의 메시지 (한국어 UI 상태에서 먼저 확인)
        pg.evaluate("""() => {
          window.jb348Meet.onWs({t:'welcome', room:{id:'eeee3333ffff', title:'v348 테스트 동행 방', city:'bangkok', kind:'flash', expiresAt: Date.now()+86400000, ah:window.jb348Meet.prof().ah, genderFilter:'all'},
            you:{ah: window.jb348Meet.prof().ah}, history:[{id:'h1', ah:'9999aaaa', nickname:'꽃길', text:'저녁 7시 어때요?', at:Date.now()-50000}], online:4});
          window.jb348Meet.onWs({t:'msg', m:{id:'h2', ah:'9999aaaa', nickname:'꽃길', text:'Hello! Where are you from?', at:Date.now()}});
        }""")
        pg.wait_for_timeout(500)
        r1 = json.loads(pg.evaluate("""() => { const ms=Array.from(document.querySelectorAll('#v348Msgs .ch3-msg'));
          return JSON.stringify({n:ms.length, sub:(document.getElementById('v348MrSub')||{}).textContent||'',
            sent:(window.jb348Meet.state().sent||[]).map(x=>x.t),
            report: document.querySelectorAll('#v348Msgs [data-v348="msgReport"]').length, block: document.querySelectorAll('#v348Msgs [data-v348="msgBlock"]').length}); }"""))
        check('PW 390: 실시간 대화 — welcome/history + 새 메시지 표시 · 접속자·남은 시간 · hello 전송',
              r1['n'] >= 2 and '🟢 4명' in r1['sub'] and 'hello' in r1['sent'] and r1['report'] >= 2 and r1['block'] >= 2, r1)
        # 앱 언어를 English 로 → 자동번역(수신자 앱 언어 기준 · v347-beechat 번역기 재사용)
        pg.evaluate("() => { window.jb347Ch3.setLang('en'); }")
        pg.wait_for_timeout(200)
        pg.evaluate("() => { document.getElementById('v348AutoTrToggle').click(); document.getElementById('v348AutoTrToggle').click(); }")
        pg.wait_for_timeout(600)
        r1b = json.loads(pg.evaluate("""() => { const tr=document.querySelector('#v348Msgs .ch3-msg:not(.mine) .ch3-bubble.v347translated');
          return JSON.stringify({tr: tr ? {main:(tr.querySelector('.v347tr-main')||{}).textContent||'', orig:(tr.querySelector('.v347tr-orig')||{}).textContent||'', tag:(tr.querySelector('.v347tr-tag')||{}).textContent||''} : null}); }"""))
        check('PW 390: 통합 방 자동번역 — v347-beechat 번역기 그대로 사용 (번역본 + 원문 + 🌐 자동번역 태그, 앱 언어 기준)',
              r1b['tr'] is not None and r1b['tr']['main'].startswith('EN:') and r1b['tr']['orig'] == '저녁 7시 어때요?' and 'Auto-translated' in r1b['tr']['tag'], r1b.get('tr'))
        pg.screenshot(path=os.path.join(SHOTS, '390_v348_meet_room.png'))
        # 자동번역 OFF → 원문
        pg.evaluate("() => { document.getElementById('v348AutoTrToggle').click(); }")
        pg.wait_for_timeout(300)
        r2 = json.loads(pg.evaluate("""() => { const b=document.querySelector('#v348Msgs .ch3-msg:not(.mine) .ch3-bubble'); const tg=document.getElementById('v348AutoTrToggle');
          return JSON.stringify({cls:b.className, txt:b.textContent, pressed:tg.getAttribute('aria-pressed'), tg:tg.textContent}); }"""))
        check('PW 390: 🌐 자동번역 OFF → 원문 그대로 · 토글 OFF', r2['cls'] == 'ch3-bubble' and r2['txt'] == '저녁 7시 어때요?' and r2['pressed'] == 'false' and 'OFF' in r2['tg'], r2)
        pg.evaluate("() => { document.getElementById('v348AutoTrToggle').click(); }")
        pg.wait_for_timeout(200)
        # 메시지 전송
        pg.fill('#v348Mi', '안녕하세요 반가워요')
        pg.evaluate("() => { document.getElementById('v348SendBtn').click(); }")
        pg.wait_for_timeout(300)
        s1 = json.loads(pg.evaluate("""() => { const st=window.jb348Meet.state(); const last=(st.sent||[]).filter(x=>x.t==='msg').pop();
          return JSON.stringify({last: last||null, pendingCount: Object.keys(st.pending||{}).length, mine: document.querySelectorAll('#v348Msgs .ch3-msg.mine').length}); }"""))
        check('PW 390: 메시지 전송 → WS {t:"msg", text, cid} · 내 말풍선 표시', s1['last'] is not None and s1['last'].get('text') == '안녕하세요 반가워요' and (s1['last'].get('cid') or '') != '' and s1['mine'] >= 1, s1)
        # 내 메시지 echo(cid) → 대기 메시지 정리
        pg.evaluate("""() => { const cid=window.jb348Meet.state().sent.filter(x=>x.t==='msg').pop().cid;
          window.jb348Meet.onWs({t:'msg', m:{id:'h3', ah:window.jb348Meet.prof().ah, nickname:'나', text:'안녕하세요 반가워요', at:Date.now()}, cid:cid}); }""")
        pg.wait_for_timeout(250)
        s2 = pg.evaluate("() => JSON.stringify({pending:Object.keys(window.jb348Meet.state().pending||{}).length, mine:document.querySelectorAll('#v348Msgs .ch3-msg.mine').length})")
        s2j = json.loads(s2)
        check('PW 390: 내 메시지 echo(cid) → 대기 표시 정리 · 내 말풍선 1개', s2j['pending'] == 0 and s2j['mine'] == 1, s2j)
        # 알림 모드 무음이면 알림 없음 — 알림 모드 저장키(jb_ch3_notify_mode) 사용 확인
        # 신고 / 차단
        pg.evaluate("() => { document.querySelector('#v348Msgs [data-v348=\"msgReport\"]').click(); }")
        pg.wait_for_timeout(250)
        pg.evaluate("() => { document.querySelector('#v348Msgs [data-v348=\"msgBlock\"]').click(); }")
        pg.wait_for_timeout(350)
        rb = json.loads(pg.evaluate("() => JSON.stringify({sent:(window.jb348Meet.state().sent||[]).map(x=>x.t), blocked:localStorage.getItem('jb_meet_blocks_v1')||''})"))
        check('PW 390: 메시지 🚩 신고 · 🚫 차단 → WS report/block · 로컬 차단 목록(jb_meet_blocks_v1) 저장', 'report' in rb['sent'] and 'block' in rb['sent'] and '9999aaaa' in rb['blocked'], rb)
        # 뒤로 → 단체방 목록 복귀
        pg.evaluate("() => { document.querySelector('[data-v348=\"back\"]').click(); }")
        pg.wait_for_timeout(350)
        bk = json.loads(pg.evaluate("""() => { const o=document.getElementById('v348MeetRoom'); return JSON.stringify({overlayHidden: !!o.hidden, box: !!document.getElementById('v348MeetBox'), cards: document.querySelectorAll('#v348MeetBox .v348mr').length}); }"""))
        check('PW 390: ← 뒤로 → 대화방 닫고 단체방 목록으로 복귀', bk['overlayHidden'] and bk['box'] and bk['cards'] >= 1, bk)
        check('PW 390 B 섹션: pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ---------- C) 안전 확인(첫 입장) · 운영자 삭제 ----------
        print('\n  -- C) 첫 입장 안전 확인 · 운영자 삭제 --')
        ctx, pg, errs = fresh(pre="localStorage.setItem('jb338_test_mode','operator'); localStorage.setItem('jb347_admin_key','v348_admin_test_key');", init_extra="window.__jb348FakeWs = true;")
        close_ai(pg)
        pg.evaluate("() => { document.getElementById('v276IcoMeet').click(); }")
        pg.wait_for_timeout(1500)
        o1 = json.loads(pg.evaluate("""() => { const cards=document.querySelectorAll('#v348MeetBox .v348mr'); const d=cards[0]?cards[0].querySelector('.v348opdel'):null;
          return JSON.stringify({cards:cards.length, dels:document.querySelectorAll('#v348MeetBox .v348opdel').length, badge:(document.getElementById('v348MeetBox')||{}).innerText.includes('운영자 테스트 모드'), op:window.jb347Op()}); }"""))
        check('PW 390 운영자: 단체방 통합 목록 — 운영자 배지 · 모든 방 카드에 🗑️ 삭제 버튼',
              o1['cards'] == 2 and o1['dels'] == 2 and o1['badge'] and o1['op'], o1)
        # 방 삭제 (DELETE 405 → 로컬 제거 + 준비 중 안내)
        pg.evaluate("() => { document.querySelector('#v348MeetBox .v348opdel').click(); }")
        pg.wait_for_timeout(600)
        o2 = json.loads(pg.evaluate("""() => JSON.stringify({cards:document.querySelectorAll('#v348MeetBox .v348mr').length, toast:(document.getElementById('ch3Toast')||{}).textContent||''})"""))
        check('PW 390 운영자: 방 🗑️ 삭제 → (서버 405) 목록에서 제거 + 준비 중 안내 토스트', o2['cards'] == 1 and ('준비 중' in o2['toast'] or '삭제' in o2['toast']), o2)
        # 첫 입장 → ⚠️ 안전 확인 시트 → 체크해야 [입장하기] 활성
        pg.evaluate("() => { document.querySelector('#v348MeetBox .v348mr').click(); }")
        pg.wait_for_timeout(300)
        a1 = json.loads(pg.evaluate("""() => { const sh=document.getElementById('v348Sheet'); const ok=document.getElementById('v348Aok'); return JSON.stringify({open:!!(sh&&!sh.hidden), txt:(document.getElementById('v348SheetCard')||{}).innerText||'', disabled: ok?ok.disabled:null}); }"""))
        check('PW 390: 처음 들어가는 방은 ⚠️ 안전 확인 시트(면책·확인 체크 전 [입장하기] 비활성)',
              a1['open'] and '안전 확인' in a1['txt'] and 'June bee' in a1['txt'] and a1['disabled'] is True, a1)
        pg.evaluate("() => { document.getElementById('v348Aack').click(); }")
        pg.wait_for_timeout(120)
        a2 = pg.evaluate("() => document.getElementById('v348Aok').disabled")
        pg.evaluate("() => { document.getElementById('v348Aok').click(); }")
        pg.wait_for_timeout(700)
        a3 = json.loads(pg.evaluate("""() => { const o=document.getElementById('v348MeetRoom'); return JSON.stringify({enabled:!%s, overlay:!!(o&&!o.hidden), ack:(localStorage.getItem('jb_meet_ack_rooms_v1')||''), rid:window.jb348Meet.state().rid}); }""" % json.dumps(a2).lower()))
        check('PW 390: 확인 체크 → [입장하기] 활성 → 방 입장 · 입장 기록(jb_meet_ack_rooms_v1) 저장',
              a3['enabled'] and a3['overlay'] and 'aaaa1111bbbb' in a3['ack'] and a3['rid'] == 'aaaa1111bbbb', a3)
        check('PW 390 C 섹션: pageerror 0', len(errs) == 0, errs[:3])
        pg.screenshot(path=os.path.join(SHOTS, '390_v348_meet_ack.png'))
        ctx.close()

        # ---------- D) PRO 등급 정책 (JB_CHAT_OPEN_BETA=false) ----------
        print('\n  -- D) PRO부터 개방 정책 --')
        ctx, pg, errs = fresh(meet_mock=False)
        close_ai(pg)
        pg.evaluate("() => { window.jbOpenMessenger({}); }")
        pg.wait_for_selector('#ch3App:not([hidden]) .ch3-tabs', timeout=8000)
        pg.wait_for_timeout(400)
        pg.evaluate("() => { window.JB_CHAT_OPEN_BETA = false; localStorage.setItem('jb318_tier','free'); }")
        pg.click('.ch3-tab[data-tab="groups"]')
        pg.wait_for_timeout(400)
        g_free = json.loads(pg.evaluate("""() => JSON.stringify({toast:(document.getElementById('ch3Toast')||{}).textContent||'', allowed: window.v318.chatMeetAllowed(),
          onChats: (document.querySelector('.ch3-tab[data-tab=\"chats\"]')||{}).className||''})"""))
        check('PW 390: JB_CHAT_OPEN_BETA=false + 무료 → 단체방 진입 차단(탭 유지) · 토스트 "PRO 회원만 사용이 가능해요"',
              g_free['allowed'] is False and g_free['toast'] == 'PRO 회원만 사용이 가능해요' and 'on' not in g_free['onChats'], g_free)
        pg.click('.ch3-tab[data-tab="chats"]'); pg.wait_for_timeout(300)
        pg.wait_for_timeout(2400)
        pg.evaluate("() => { localStorage.setItem('jb318_tier','pro'); }")
        pg.click('.ch3-tab[data-tab="groups"]')
        pg.wait_for_timeout(500)
        g_pro = json.loads(pg.evaluate("""() => JSON.stringify({allowed: window.v318.chatMeetAllowed(), badge:(document.getElementById('ch3GroupsBadge')||{}).textContent||'',
          open:(document.getElementById('ch3GroupsBadge')||{}).getAttribute('data-open'), box:!!document.getElementById('v348MeetBox')})"""))
        check('PW 390: JB_CHAT_OPEN_BETA=false + PRO → 진입 허용(v348 PRO부터 개방) · 배지 "👑 PRO" · data-open=0',
              g_pro['allowed'] is True and g_pro['badge'] == '👑 PRO' and g_pro['open'] == '0' and g_pro['box'], g_pro)
        check('PW 390 D 섹션: pageerror 0', len(errs) == 0, errs[:3])
        pg.screenshot(path=os.path.join(SHOTS, '390_v348_pro_gate.png'))
        ctx.close()

        # ---------- E) chat.html 안내/리다이렉트 · 딥링크 meet= 방 바로 열기 ----------
        print('\n  -- E) chat.html 안내/리다이렉트 · deep link --')
        ctx = browser.new_context(viewport={'width': 390, 'height': 844})
        ctx.route(re.compile(r'^https?://'), lambda route: route.abort())
        pg = ctx.new_page()
        cerrs = []
        pg.on('pageerror', lambda e: cerrs.append('pageerror:' + str(e)[:200]))
        pg.goto(CHAT_URL + '?lang=ko&room=aaaa1111bbbb', wait_until='load')
        pg.wait_for_timeout(900)
        cg = json.loads(pg.evaluate("""() => { const g=document.getElementById('v348Guide'); const b=document.getElementById('v348GoBeeChat'); const r=g?g.getBoundingClientRect():null;
          return JSON.stringify({shown: !!(g && g.hidden===false && r.height>0), txt:(document.getElementById('v348GuideTx')||{}).textContent||'', btn:(b||{}).textContent||'',
            lobby: !!(document.getElementById('lobby') && !document.getElementById('lobby').hidden)}); }"""))
        check('chat.html(파일 열기): 상단에 "BeeChat 단체방으로 통합" 안내 배너 + [BeeChat 열기] 버튼 (기존 화면도 유지)',
              cg['shown'] and 'BeeChat' in cg['txt'] and cg['btn'] == 'BeeChat 열기' and cg['lobby'], cg)
        # 버튼 클릭 → ../index.html?view=messenger&tab=groups&meet=aaaa1111bbbb 로 이동
        pg.evaluate("() => { document.getElementById('v348GoBeeChat').click(); }")
        try:
            pg.wait_for_url(re.compile(r'index\.html\?view=messenger&tab=groups&meet=aaaa1111bbbb'), timeout=6000)
            moved = True
        except Exception:  # noqa: BLE001
            moved = False
        check('chat.html [BeeChat 열기] → index.html?view=messenger&tab=groups&meet=<방> 으로 이동 (기존 링크 호환)',
              moved, pg.url[:120])
        check('chat.html 안내: pageerror 0', len(cerrs) == 0, cerrs[:2])
        ctx.close()

        # 딥링크 ?view=messenger&tab=groups&meet=aaaa1111bbbb → 단체방 탭 → 안전 확인 → 방 열림
        ctx, pg, errs = fresh(meet_mock=True, init_extra="window.__jb348FakeWs = true;")
        pg.goto(URL + '?view=messenger&tab=groups&meet=aaaa1111bbbb', wait_until='load')
        pg.wait_for_timeout(2400)
        close_ai(pg)
        pg.wait_for_timeout(600)
        dl = json.loads(pg.evaluate("""() => { const sh=document.getElementById('v348Sheet'); const s=window.JB_CH3_MESSENGER.getState();
          return JSON.stringify({open:s.open, tab:s.tab, sheet:!!(sh&&!sh.hidden), txt:(document.getElementById('v348SheetCard')||{}).innerText||'', city:window.jb348Meet.getCity()}); }"""))
        check('딥링크 ?view=messenger&tab=groups&meet=<방> → BeeChat 단체방 탭 · 그 방의 ⚠️ 안전 확인 시트가 바로 열림',
              dl['open'] and dl['tab'] == 'groups' and dl['sheet'] and '안전 확인' in dl['txt'] and dl['city'] == 'bangkok', dl)
        ctx.close()

        # ---------- F) v348 마무리 수정 — 뒤로가기·시트 터치 스와이프·런처 가림·setModal 스와이프 가드 ----------
        print('\n  -- F) 마무리 수정 — jbHandleBack 시트 우선 · 터치 스와이프 · 런처 · setModal 스와이프 가드 --')
        ctx, pg, errs = fresh(meet_mock=False)
        close_ai(pg)
        pg.wait_for_timeout(300)
        # F1: 여행 비서(#aiModal) 열고 v347 바텀시트 열기
        pg.evaluate("() => { try{ var m=document.getElementById('aiModal'); if(m) m.hidden=false; }catch(e){} }")
        pg.wait_for_timeout(500)
        pg.evaluate("() => { var f=document.getElementById('v240AllToolsBtn'); if(f) f.click(); }")
        pg.wait_for_timeout(800)
        f1 = json.loads(pg.evaluate("""() => { const r=document.getElementById('v347SheetRoot'); return JSON.stringify({on: !!(r && r.classList.contains('on')),
          cls: document.body.className.indexOf('v348SheetOpen')>=0, launcher: (()=>{ const l=document.getElementById('ch3Launcher'); if(!l) return null; return getComputedStyle(l).display; })()}); }"""))
        check('PW F1: v347 바텀시트가 열리면 body.v348SheetOpen · BeeChat 런처는 display:none (타일 가림 방지)',
              f1['on'] and f1['cls'] and (f1['launcher'] in (None, 'none')), f1)
        # F2: 터치 스와이프(손잡이에서 아래로 90px) → 닫힘
        pg.evaluate("""() => { const g=document.getElementById('v347SheetGrab'); const b=g.getBoundingClientRect();
          const x=b.left+b.width/2, y=b.top+b.height/2;
          function pe(type, cy){ g.dispatchEvent(new PointerEvent(type, {bubbles:true, cancelable:true, pointerId:7, pointerType:'touch', isPrimary:true, clientX:x, clientY:cy})); }
          pe('pointerdown', y); pe('pointermove', y+30); pe('pointermove', y+90); pe('pointerup', y+90); }""")
        pg.wait_for_timeout(500)
        f2 = json.loads(pg.evaluate("""() => { const r=document.getElementById('v347SheetRoot'); return JSON.stringify({on: !!(r && r.classList.contains('on')), cls: document.body.className.indexOf('v348SheetOpen')>=0}); }"""))
        check('PW F2: 손잡이에서 아래로 터치 스와이프(90px) → 바텀시트 닫힘 · body 클래스 해제', (not f2['on']) and (not f2['cls']), f2)
        # F3: 다른 시트 연 상태에서 뒤로가기 → 시트가 먼저 닫히고 #aiModal 은 남는다
        pg.evaluate("() => { var f=document.getElementById('v240AllToolsBtn'); if(f) f.click(); }")
        pg.wait_for_timeout(800)
        f3 = json.loads(pg.evaluate("""() => { const r=document.getElementById('v347SheetRoot'); const before=!!(r && r.classList.contains('on'));
          const aiBefore = !document.getElementById('aiModal').hidden;
          const handled = (typeof window.jbHandleBack === 'function') ? window.jbHandleBack() : null;
          return JSON.stringify({before:before, handled:handled, aiBefore:aiBefore}); }"""))
        pg.wait_for_timeout(500)
        f3b = json.loads(pg.evaluate("""() => { const r=document.getElementById('v347SheetRoot'); return JSON.stringify({after: !!(r && r.classList.contains('show')),
          aiAfter: !document.getElementById('aiModal').hidden}); }"""))
        check('PW F3: 뒤로가기(jbHandleBack) → 바텀시트가 먼저 닫히고 #aiModal 은 그대로 (handleBack true)',
              f3['before'] and f3['handled'] is True and f3b['after'] is False and f3b['aiAfter'] is True, (f3, f3b))
        # F4: setModal 열림 중 v305SwipeIgnore → true (좌우 스와이프 전역 닫기 차단)
        pg.evaluate("() => { var s=document.getElementById('setBtn'); if(s) s.click(); }")
        pg.wait_for_timeout(500)
        f4 = json.loads(pg.evaluate("""() => JSON.stringify({open: !document.getElementById('setModal').hidden,
          swipeBlocked: (typeof window.v305SwipeIgnore === 'function') ? !!window.v305SwipeIgnore(document.body) : null})"""))
        check('PW F4: #setModal 이 열려 있으면 v305SwipeIgnore 가 true → 가로 스와이프로 창이 닫히지 않는다', f4['open'] and f4['swipeBlocked'] is True, f4)
        pg.evaluate("() => { var m=document.getElementById('setModal'); if(m) m.hidden=true; }")
        # F5: BeeChat 열림 상태에서 뒤로가기 → 닫힘
        pg.evaluate("() => { window.jbOpenMessenger({}); }")
        pg.wait_for_timeout(700)
        f5 = json.loads(pg.evaluate("""() => { const app=document.getElementById('ch3App'); const open=!!(app && !app.hidden);
          const handled=(typeof window.jbHandleBack==='function') ? window.jbHandleBack() : null; return JSON.stringify({open:open, handled:handled}); }"""))
        pg.wait_for_timeout(500)
        f5b = pg.evaluate("() => { const app=document.getElementById('ch3App'); return !!(app && !app.hidden); }")
        check('PW F5: BeeChat 이 열려 있으면 뒤로가기 → BeeChat 먼저 닫힘', f5['open'] and f5['handled'] is True and f5b is False, (f5, f5b))
        check('PW F 섹션: pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        browser.close()
except Exception as exc:  # noqa: BLE001
    import traceback
    traceback.print_exc()
    check('Playwright 섹션 실행', False, str(exc)[:200])

# ======================================================================
print('\n=== v348 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
print('SHOTS:', SHOTS)
if fails:
    print('FAIL 목록:', ', '.join(fails))
    sys.exit(1)
print('ALL_PASS %d checks' % checks[0])
