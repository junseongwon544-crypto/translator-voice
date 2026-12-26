#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v361 검사 — June bee v361 (1.0.165 / versionCode 361)
  ⓪ 🚨 상황 알림 통합 1줄 슬롯 (modules/v361-status-slot.js)
     · 공항 혼잡 예고 = 빨간 강조 + 최우선 · 항공 지연/결항 · 시위/교통(외부 훅) · 날씨 특보 · 행사 · 땡처리
     · SLOT_MS 3000 · 3초 순환 · 탭 이동(혼잡/항공편→공항 모달 · 날씨→날씨 모달 · 행사→행사 모달 · 땡처리→특가 목록)
     · ✕ 닫기 = 그 알림만 오늘(행사는 종료일)까지 숨김(localStorage jb361_slot_hide_v1) · 가짜 라이브 알림 0
     · 390 다크 / 360 라이트 겹침 0 · 7개 국어 한글 누수 0
  🆔 BeeChat 내 ID(@handle) + 🔍 친구 검색 (modules/v361-beechat-id.js)
     · 프로필 편집 ID 칸(영문 소문자·숫자·_ 4~12자 · 확인) · 통과/중복/형식 오류 · 저장(API 시도 → 실패 시 localStorage + "서버 반영 대기 · 기기에 저장됨")
     · 내 프로필·명함 바·친구 탭 @handle 표시(미발급 "ID 만들기") · 검색(닉네임·@ID) → 동명이인 구분(국기·@ID) → 친구 신청
     · 미배포/404 시 로컬 폴백 · 서버 API 경로(/ch3/users/search · /ch3/profile/handle · /ch3/friends/request) 시도 확인 · 연락처 자동 매칭 0
  ③ 버전 1.0.165 / 361 · notices v361 7개 국어 · index ≤ 4,290,000 B · assets 미러 · esprima · 금지 권한 0

  LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v361_status_slot_and_friends.py
"""
import base64
import datetime
import hashlib
import json
import os
import re
import sys
import urllib.parse
import time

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


SLOT = mod('v361-status-slot.js')
CH3ID = mod('v361-beechat-id.js')
GEMS = mod('v347-gems.js')
FRONT = mod('v356-front.js')
NOTICES = mod('notices.js')
V160 = mod('v160-i18n.js')
V349F = mod('v349-fixes.js')
V342B = mod('v342-beechat-error-report.js')
DEALS = mod('v355-deals-banner.js')
FLIGHTS = mod('v347-flights.js')
SHOTS = os.environ.get('SHOT_DIR', '/workspace/work/v361-shots')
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
    """key:{ko:'..', en:'..', ja:'..', zh:'..', th:'..', vi:'..', es:'..'} 전부 추출"""
    out = {}
    for m in re.finditer(r"(\w+)\s*:\s*\{\s*ko\s*:\s*'([^']*)'\s*,\s*en\s*:\s*'([^']*)'\s*,\s*ja\s*:\s*'([^']*)'\s*,\s*zh\s*:\s*'([^']*)'\s*,\s*th\s*:\s*'([^']*)'\s*,\s*vi\s*:\s*'([^']*)'\s*,\s*es\s*:\s*'([^']*)'\s*\}", text):
        out[m.group(1)] = {'ko': m.group(2), 'en': m.group(3), 'ja': m.group(4), 'zh': m.group(5), 'th': m.group(6), 'vi': m.group(7), 'es': m.group(8)}
    return out


KST = datetime.timezone(datetime.timedelta(hours=9))
BASE = int(datetime.datetime(2026, 12, 25, 12, 0, 0, tzinfo=KST).timestamp() * 1000)
QUIET = int(datetime.datetime(2026, 6, 15, 12, 0, 0, tzinfo=KST).timestamp() * 1000)

# ======================================================================
print('\n[① 버전 361 / 1.0.165 · index ≤ 4,290,000 B · assets 미러 · esprima · 로더 · 금지 권한 0]')
# ======================================================================
check('build.gradle.kts versionCode 361 · versionName "1.0.165"',
      re.search(r'versionCode\s*=\s*369\b', GRADLE_TXT) is not None and 'versionName = "1.0.169"' in GRADLE_TXT)
check('index.html 버전 — 1.0.165 푸터 2곳 · V265_VERSION 161 · V265_VERSION_CODE 361 · 1.0.160 잔존 0',
      html.count('June bee Version 1.0.169') == 2
      and "var V265_VERSION = '1.0.' + '169', V265_VERSION_CODE = 369;" in html
      and "ver = '1.0.' + '169'" in html and '1.0.161' not in html)
check('v160 appVersion 1.0.165 (7개) · v349 verFallback 1.0.165 · v342 오류보고 1.0.165/361',
      V160.count('June bee Version 1.0.169') == 7 and '1.0.161' not in V160
      and 'June bee Version 1.0.169' in V349F and "var VERSION = '1.0.169', VERSION_CODE = 369;" in V342B)
check('모듈 VERSION 361 — v361-status-slot · v361-beechat-id · v356-front · v355-deals-banner · v347-flights · v349',
      'var VERSION = 369;' in SLOT and 'var VERSION = 369;' in CH3ID and 'var VERSION = 369;' in FRONT
      and 'var VERSION = 369;' in DEALS and 'version: 369, open: open,' in FLIGHTS and 'version: 369, T: V349_T' in V349F)
idx_size = os.path.getsize(path)
check('index.html ≤ 4,290,000 B · 신규 모듈 script 태그 0 (v347-gems 로더)',
      idx_size <= 4290000 and 'v361-status-slot.js' not in html and 'v361-beechat-id.js' not in html, '%d B' % idx_size)
check('v361 로더 — v347-gems.js v361Loader 가 v361-status-slot.js → v361-beechat-id.js 순서 로드',
      "var files = ['v361-status-slot.js', 'v361-beechat-id.js'];" in GEMS and 'function v361Loader()' in GEMS
      and 'data-v361-mod' in GEMS)
check('v356-front.js — #v356TopSlot 이 #v361StatusSlot 표시 여부로 .on 결정 (v361 슬롯 단독 사용)',
      "var ss = el('v361StatusSlot');" in FRONT and "window.jb361Status.enabled" in FRONT and 'on = !!(ss && !ss.hidden)' in FRONT)
bad_syn = []
for f in sorted(os.listdir(MOD_DIR)):
    if not f.endswith('.js'):
        continue
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, f), encoding='utf-8').read())
    except Exception as e:  # noqa: BLE001
        bad_syn.append((f, str(e)[:100]))
check('esprima 구문 검사 — modules/*.js 전체 OK (v361-status-slot · v361-beechat-id 포함)', bad_syn == [], bad_syn[:3])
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
check('assets 미러 — index.html · modules/*.js 해시 일치 (v361 신규 2개 포함)', mism == [], mism[:5])
forbidden = [p for p in ['CALL_PHONE', 'MEDIA_PROJECTION', 'USE_EXACT_ALARM', 'SCHEDULE_EXACT_ALARM'] if ('android.permission.' + p) in MANIFEST]
check('금지 권한 0건 — CALL_PHONE · MEDIA_PROJECTION · USE_EXACT_ALARM · SCHEDULE_EXACT_ALARM', forbidden == [], forbidden)

# ---------- notices v361 7개 국어 ----------
mb = re.search(r"noticeBody:\{(.*?)\}\s*\};", NOTICES, re.S)
nb = None
if mb:
    mko = re.search(r"ko:'(.*?)',\s*en:'", mb.group(1), re.S)
    nb = mko.group(1) if mko else None
check('notices.js — 한국어 맨 위 ncard = v363 업데이트 (Bee 친구 추가 · QR 카드 · 밀기·당기기 이동 · Bee ID) · v362·v361 카드는 그 아래 유지',
      nb is not None and nb.startswith('<div class="ncard"><b class="nttl">✨ June bee v369 업데이트</b>')
      and '위치 공유' in nb and '3시간 전' in nb and '비 챗!' in nb and '실시간' in nb
      and 'Bee 친구 추가' in nb and 'QR 카드' in nb and '밀기·당기기' in nb and 'Bee ID' in nb
      and '화면 모드' in nb and '1회만 변경' in nb
      and '상황 알림 통합' in nb and '@handle' in nb and '친구 검색' in nb
      and nb.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">✨ June bee v368 업데이트</b>')
      and 'June bee v361' in nb)
ok_notice = True
det_notice = []
for lang in LANGS:
    mm = re.search(r"(?<![\w])" + lang + r":'((?:[^'\\]|\\.)*)'", mb.group(1) if mb else '', re.S)
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">✨ June bee v369'):
        ok_notice = False
        det_notice.append(lang + ':top')
        continue
    head = mm.group(1).split('</div>', 1)[0]
    if lang != 'ko' and HANGUL.search(head):
        ok_notice = False
        det_notice.append(lang + ':hangul')
check('공지 v364 7개 국어 모두 맨 위 · 비한국어 v363 공지 카드에 한글 0', ok_notice, det_notice)

# ---------- ⓪ 슬롯 정적 ----------
check('⓪ 슬롯 — SLOT_MS = 3000 · 우선순위 혼잡(100) > 항공(80) > 시위/교통(70) > 날씨(60) > 행사(40) > 땡처리(30)',
      'var SLOT_MS = 3000;' in SLOT and 'congestion:100, flight:80, protest:70, traffic:70, weather:60, info:50, event:40, deals:30' in SLOT)
check('⓪ 슬롯 — 빨간 강조(공항 혼잡) CSS · 기본색(항공/날씨) · 주황(시위) · 행사 노랑 · 땡처리 분홍 + 다크 대비',
      '#v361StatusSlot[data-type="congestion"]{background:linear-gradient(135deg,#f87171 0%,#ef4444 45%,#dc2626 100%);color:#fff' in SLOT
      and 'html[data-theme="dark"] #v361StatusSlot[data-type="congestion"]' in SLOT
      and 'html[data-theme="dark"] #v361StatusSlot[data-type="flight"]' in SLOT
      and '#v361StatusSlot[data-type="protest"]' in SLOT
      and '#v361StatusSlot[data-type="event"]' in SLOT
      and '#v361StatusSlot[data-type="deals"]' in SLOT
      and 'prefers-reduced-motion:reduce' in SLOT)
check('⓪ 슬롯 — 데이터원 0원: v185(?congestion=)·워커 ?flight=·Open-Meteo(jb361_slot_wx_v1)·jb353.events·jb355Deals · 가짜 시위 알림 없음',
      "base + '/?congestion='" in SLOT and "workerBase() + '/?flight='" in SLOT
      and 'api.open-meteo.com/v1/forecast' in SLOT and 'air-quality-api.open-meteo.com' in SLOT
      and "window.jb353" in SLOT and "window.jb355Deals" in SLOT
      and 'jb361_slot_cong_v1' in SLOT and 'jb361_slot_flight_v1' in SLOT and 'jb361_slot_wx_v1' in SLOT
      and 'jb361_slot_hide_v1' in SLOT
      and 'window.jb361SetAlerts = setAlerts' in SLOT and '시청' not in SLOT and '세종대로' not in SLOT)
check('⓪ 슬롯 — 탭 이동 핸들러(혼잡/항공편→apOpenModal · 날씨→wxOpen · 행사→jb353.events.open · 땡처리→jb355Deals.openList)',
      'function openAirportModal(code)' in SLOT and 'apOpenModal' in SLOT and 'jbTravelHub.wxOpen' in SLOT
      and 'window.jb353.events.open' in SLOT and 'window.jb355Deals.openList' in SLOT
      and "if(a.type === 'congestion') return openAirportModal(a.code || '');" in SLOT
      and "if(a.type === 'flight')" in SLOT and "if(a.type === 'weather') return openWeather();" in SLOT)
check('⓪ 슬롯 — ✕ 닫기 = 그 알림만 오늘(행사는 종료일)까지 숨김 · 예전 2줄 슬롯(#v353EventBar/#v355DealsBar) 숨김 CSS',
      'function hideCurrent()' in SLOT and "hideSet(a.key, until)" in SLOT
      and "if(a.type === 'event' && a.until && a.until >= until) until = a.until;" in SLOT
      and 'html.jb361on #v353EventBar,html.jb361on #v355DealsBar{display:none !important}' in SLOT)

# ---------- 🆔 BeeChat ID / 친구 검색 정적 ----------
check('🆔 ID — 규칙 영문 소문자·숫자·밑줄(_) 4~12자 · 중복 확인(확인) · 프로필 편집 칸(#v361HandleField) 주입',
      "var HANDLE_RE = /^[a-z0-9_]{4,12}$/;" in CH3ID and 'function validHandle(h)' in CH3ID
      and "field.id = 'v361HandleField'" in CH3ID and "id=\"v361HandleCheck\"" in CH3ID
      and "stInvalid" in CH3ID and "stAvail" in CH3ID and "stTaken" in CH3ID)
check('🆔 ID — 저장: POST /profile/handle 시도 → 미배포/404 시 localStorage jb361_handle_v1 + "서버 반영 대기 · 기기에 저장됨"',
      "if(!base || !fetch)" in CH3ID or "base && typeof fetch === 'function'" in CH3ID
      and "'/profile/handle'" in CH3ID and 'jb361_handle_v1' in CH3ID
      and "savePending:{ko:'서버 반영 대기 · 기기에 저장됨'" in CH3ID and "saveDone:{ko:'ID를 저장했어요'" in CH3ID
      and 'GET ' in CH3ID and "base + '/profile/handle?check=1&handle='" in CH3ID)
check('🔍 친구 검색 — 친구 탭 맨 위(#v361SearchBox) · GET /users/search 시도 → 미배포/404 시 기기 목록 폴백 + 안내',
      "id=\"v361SearchBox\"" in CH3ID and "base + '/users/search?q='" in CH3ID
      and "searchLocalNote:{ko:'서버 검색 준비 중 · 기기 목록에서 찾았어요'" in CH3ID
      and 'function localSearch(qRaw)' in CH3ID and "main.insertBefore(box, first)" in CH3ID)
check('🔍 친구 검색 — 결과 카드: 아바타·국기·대화명·@id + 친구 신청(POST /friends/request → 실패 시 기기 저장 jb361_friend_req_v1)',
      "class=\"v361srCard\"" in CH3ID and "v361srFlag" in CH3ID and "v361srHandle" in CH3ID
      and "data-v361-add" in CH3ID and "base + '/friends/request'" in CH3ID
      and 'jb361_friend_req_v1' in CH3ID and 'friendReqPending' in CH3ID)
check('🔍 동명이인 샘플(여행꾼×2 · 국기 KR/JP · @travel_kr/@tabi_jp) · 평소 화면에는 노출되지 않는 검색 폴백 전용',
      "nickname:'여행꾼', country:'KR', handle:'travel_kr'" in CH3ID
      and "nickname:'여행꾼', country:'JP', handle:'tabi_jp'" in CH3ID
      and 'function allDirectory()' in CH3ID and 'SAMPLE_DIR' in CH3ID)
check('🚫 연락처 자동 매칭 없음 — navigator.contacts · ContactsContract · contact picker 참조 0',
      'navigator.contacts' not in CH3ID and 'ContactsContract' not in CH3ID and 'contacts.select' not in CH3ID)
check('🆔 @handle 표시 — 내 프로필(.ch3-mycard) · 명함 바(.v358MyCardBar) · 친구·추천 행 · 프로필 카드 · 미발급 "ID 만들기"',
      ".ch3-mycard .ch3-myinfo" in CH3ID and ".v358MyCardBar" in CH3ID and "v361MyCardId" in CH3ID
      and '.ch3-row[data-uid], .ch3-reccard[data-uid]' in CH3ID and ".ch3-profilecard" in CH3ID
      and "makeId:{ko:'ID 만들기'" in CH3ID)

# ---------- 7개 국어 표 (정적) ----------
st_rows = rows(SLOT)
ci_rows = rows(CH3ID)
need_slot = ['congDep', 'congArr', 'fltCancel', 'fltDivert', 'fltDelay', 'wxSnow', 'wxRain', 'wxDust', 'evNow', 'evSoon', 'evFc', 'closeAria', 'hideToast', 'openAria']
need_ch3 = ['searchPh', 'searchBtn', 'searchAria', 'myId', 'makeId', 'handleLabel', 'handleRule', 'handlePh', 'checkBtn', 'stInvalid', 'stNeedCheck',
            'stAvail', 'stTaken', 'stMine', 'savePending', 'saveDone', 'resultNone', 'searchLocalNote', 'addFriend', 'requested', 'isFriend',
            'friendReqSent', 'friendReqPending', 'noHandleYet']
leak = []
for name, r in st_rows.items():
    for lg in LANGS:
        if lg != 'ko' and HANGUL.search(r.get(lg, '')):
            leak.append('slot:%s:%s' % (name, lg))
for name, r in ci_rows.items():
    for lg in LANGS:
        if lg != 'ko' and HANGUL.search(r.get(lg, '')):
            leak.append('ch3:%s:%s' % (name, lg))
check('⓪ 슬롯 7개 국어 문구 %d키 전부 · 비한국어 한글 0' % len(need_slot),
      all(k in st_rows for k in need_slot) and len(st_rows) >= len(need_slot) and not [x for x in leak if x.startswith('slot:')],
      [k for k in need_slot if k not in st_rows] + leak[:5])
check('🆔 BeeChat ID·친구 검색 7개 국어 문구 %d키 전부 · 비한국어 한글 0' % len(need_ch3),
      all(k in ci_rows for k in need_ch3) and len(ci_rows) >= len(need_ch3) and not [x for x in leak if x.startswith('ch3:')],
      [k for k in need_ch3 if k not in ci_rows] + leak[:5])


# ======================================================================
print('\n[② Playwright 390·360 · 라이트/다크 실브라우저 검증]')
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
    DEALS = {'ok': True, 'origin': 'PUS', 'locale': 'ko', 'currency': 'krw', 'cachedAt': BASE - 600000,
             'notice': 'cache', 'deals': [
                 {'origin': 'PUS', 'destination': 'KIX', 'departDate': '2027-01-12', 'returnDate': '2027-01-16', 'price': 110000, 'changes': 0,
                  'link': 'https://www.aviasales.com/kix', 'avgPrice': 200000, 'dropPct': 44, 'sampleCount': 5, 'airline': '7C', 'flight_number': '123',
                  'departure_at': '2027-01-12T09:00:00+09:00', 'return_at': '2027-01-16T12:00:00+09:00', 'duration': 180, 'duration_to': 90, 'duration_back': 90},
                 {'origin': 'PUS', 'destination': 'BKK', 'departDate': '2027-01-20', 'returnDate': '2027-01-25', 'price': 190000, 'changes': 0,
                  'link': 'https://www.aviasales.com/bkk', 'avgPrice': 280000, 'dropPct': 32, 'sampleCount': 4},
             ]}
    DEALS_EMPTY = {'ok': True, 'origin': 'PUS', 'locale': 'ko', 'currency': 'krw', 'cachedAt': BASE, 'notice': 'test', 'deals': []}
    CONG = {'sig': '', 'ts': 1, 'items': [{'kind': 'departure', 'code': 'ICN', 'airportName': 'Incheon', 'target': '09:00', 'level': 'busy', 'window30Count': 12, 'window60Count': 20}]}
    FLIGHT = {'code': 'KE651', 'ts': 1, 'cancelled': False, 'diverted': False, 'delayMin': 45, 'from': 'ICN', 'to': 'BKK'}
    WX_RAIN = {'key': '37.57,126.98', 'ts': 1, 'place': '서울', 'code': 61, 'dailyCode': 61, 'dailyPrecip': 25, 'snowfall': 0, 'probMax': 80, 'snowHour': False, 'rainHour': True, 'pm25': 10, 'pm10': 20}
    WX_DUST = {'key': '37.57,126.98', 'ts': 1, 'place': '서울', 'code': 0, 'dailyCode': 0, 'dailyPrecip': 0, 'snowfall': 0, 'probMax': 10, 'snowHour': False, 'rainHour': False, 'pm25': 48, 'pm10': 95}
    METEO = {'current': {'time': '2026-12-25T12:00', 'weather_code': 0, 'precipitation': 0, 'temperature_2m': 5},
             'hourly': {'time': ['2026-12-25T12:00'], 'precipitation_probability': [0], 'weather_code': [0]},
             'daily': {'time': ['2026-12-25'], 'weather_code': [0], 'precipitation_sum': [0], 'snowfall_sum': [0]}}
    AIR = {'current': {'pm2_5': 10, 'pm10': 20, 'european_aqi': 20}}

    def make_handler(cfg):
        def api_handler(route):
            u = route.request.url
            method = route.request.method
            if '/flights/deals' in u:
                cfg['deal_urls'].append(u)
                route.fulfill(status=200, content_type='application/json', body=json.dumps(cfg['deals']))
            elif 'air-quality-api.open-meteo.com' in u:
                route.fulfill(status=200, content_type='application/json', body=json.dumps(cfg.get('air', AIR)))
            elif 'api.open-meteo.com' in u:
                route.fulfill(status=200, content_type='application/json', body=json.dumps(cfg.get('meteo', METEO)))
            elif '/ch3/' in u:
                cfg['api_calls'].append(method + ' ' + u)
                p = u.split('/ch3', 1)[1]
                q = urllib.parse.parse_qs(urllib.parse.urlparse(u).query)
                mode = cfg.get('api_mode', 'ok')
                if mode == '404' and ('/profile/handle' in p or '/users/search' in p or '/friends/request' in p):
                    route.fulfill(status=404, content_type='application/json', body=json.dumps({'ok': False, 'error': 'not_found'}))
                elif '/profile/handle' in p:
                    if method == 'GET' and q.get('check') == ['1']:
                        h = (q.get('handle') or [''])[0]
                        route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'available': h != 'taken_id'}))
                    elif method == 'POST':
                        try:
                            body = json.loads(route.request.post_data or '{}')
                        except Exception:  # noqa: BLE001
                            body = {}
                        cfg['my_handle_saved'] = body.get('handle', '')
                        route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'handle': body.get('handle', '')}))
                    else:
                        route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'handle': cfg.get('my_handle_saved', '')}))
                elif '/users/search' in p:
                    qq = ((q.get('q') or [''])[0]).strip().lstrip('@').lower()
                    users = [u for u in cfg.get('api_users', []) if qq and (qq in str(u.get('nickname', '')).lower() or qq in str(u.get('handle', '')).lower())]
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'users': users}))
                elif '/friends/request' in p:
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'state': 'pending'}))
                elif '/profile' in p and method == 'POST':
                    try:
                        body = json.loads(route.request.post_data or '{}')
                    except Exception:  # noqa: BLE001
                        body = {}
                    prof = dict(cfg['me'])
                    for k in ('nickname', 'country', 'city', 'discoverable'):
                        if k in body:
                            prof[k] = body[k]
                    cfg['me'] = prof
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'profile': prof, 'card': {'userId': 'u_me', 'nickname': prof['nickname'], 'country': prof['country'], 'avatar': prof['avatar']}}))
                elif '/profile' in p:
                    prof = cfg['me']
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'profile': prof, 'card': {'userId': 'u_me', 'nickname': prof['nickname'], 'country': prof['country'], 'avatar': prof['avatar']}}))
                elif '/friends/requests' in p or '/friends/recommended' in p or '/friends' in p:
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'items': []}))
                elif '/rooms' in p:
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'items': [], 'counts': {'requests': 0, 'unread': 0}}))
                else:
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'items': []}))
            elif 'june-bee-ai.junseongwon544.workers.dev' in u:
                route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True}))
            else:
                route.fulfill(status=404, content_type='text/plain', body='blocked')
        return api_handler

    with sync_playwright() as p:
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
        browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None)

        def fresh(w=390, lang='ko', theme='dark', tz='Asia/Seoul', pre_extra='', deals=None, cong=CONG, flight=FLIGHT, wx=WX_RAIN,
                  base_now=BASE, api=False, api_mode='ok', api_users=None, wait=3200, screenshot=None):
            cfg = {'deals': deals if deals is not None else DEALS, 'deal_urls': [], 'api_calls': [],
                   'api_mode': api_mode, 'api_users': api_users or [],
                   'me': {'userId': 'u_me', 'nickname': '준', 'country': 'KR', 'city': 'Daegu', 'lang': 'ko', 'discoverable': True,
                          'avatar': {'type': 'character', 'character': 'coffee'}}}
            ctx = browser.new_context(viewport={'width': w, 'height': 800}, timezone_id=tz)
            ctx.route(re.compile(r'^https?://'), make_handler(cfg))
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
                    "localStorage.setItem('jb355_deals_pop_v1',__t);")
            if base_now:
                pre += "window.__jb361Now=%d; window.__jb353Now=%d;" % (base_now, base_now)
            if cong:
                c = dict(cong); c['ts'] = int(time.time() * 1000); pre += "localStorage.setItem('jb361_slot_cong_v1', JSON.stringify(%s));" % json.dumps(c)
            if flight:
                f = dict(flight); f['ts'] = int(time.time() * 1000); pre += "localStorage.setItem('jb361_slot_flight_v1', JSON.stringify(%s));" % json.dumps(f)
            if wx:
                wx2 = dict(wx); wx2['ts'] = int(time.time() * 1000); pre += "localStorage.setItem('jb361_slot_wx_v1', JSON.stringify(%s));" % json.dumps(wx2)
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
            if screenshot:
                pg.screenshot(path=os.path.join(SHOTS, screenshot))
            return ctx, pg, errs, cfg

        def set_now(pg, ms):
            pg.evaluate("(ms) => { window.jb361Status.setNow(ms); window.jb361Status.tick(); }", ms)
            pg.wait_for_timeout(120)

        def slot_state(pg):
            return json.loads(pg.evaluate(r"""() => {
              const b = document.getElementById('v361StatusSlot');
              if(!b) return JSON.stringify({none:true});
              const r = b.getBoundingClientRect(); const cs = getComputedStyle(b);
              const top = document.getElementById('v356TopSlot');
              return JSON.stringify({hidden:b.hidden, type:b.getAttribute('data-type'), key:b.getAttribute('data-key'),
                txt:(document.getElementById('v361SlotTxt')||{}).textContent||'', ico:(document.getElementById('v361SlotIco')||{}).textContent||'',
                full:b.textContent||'', h:Math.round(r.height), top:Math.round(r.top), left:Math.round(r.left), right:Math.round(r.right),
                bg:cs.backgroundImage||'', color:cs.color||'', anim:cs.animationName||'',
                parent:b.parentNode&&b.parentNode.id, slotOn:!!(top && top.classList.contains('on')),
                oldEv:(function(){ var e=document.getElementById('v353EventBar'); return e?getComputedStyle(e).display:''; })(),
                oldDeals:(function(){ var e=document.getElementById('v355DealsBar'); return e?getComputedStyle(e).display:''; })()});
            }"""))

        def toast_spy(pg):
            pg.evaluate(r"""() => {
              window.__toasts = [];
              ['v215Toast','v234Toast','toast'].forEach(function(k){
                try{ var o = window[k]; if(typeof o === 'function'){ window[k] = function(m){ window.__toasts.push(String(m)); try{ return o.apply(this, arguments); }catch(e){} }; } }catch(e){}
              });
            }""")

        # ============================================================
        # A. 상황 알림 통합 슬롯 — 우선순위 · 빨강 · 3초 순환 · 탭 · 닫기
        # ============================================================
        ctx, pg, errs, cfg = fresh(390, 'ko', 'dark')
        toast_spy(pg)
        A0 = json.loads(pg.evaluate(r"""() => JSON.stringify({
          mod: !!(window.jb361Status && window.jb361Ch3), ver: window.jb361Status && window.jb361Status.version, slotMs: window.jb361Status && window.jb361Status.SLOT_MS,
          alerts: window.jb361Status.alerts().map(function(a){ return [a.key, a.type, a.priority, a.color, a.text]; }),
          hookFn: typeof window.jb361SetAlerts,
          rootCls: document.documentElement.className
        })"""))
        check('A1 로드 — jb361Status(v361) · jb361Ch3 · SLOT_MS 3000 · window.jb361SetAlerts 훅', A0['mod'] and A0['ver'] == 369 and A0['slotMs'] == 3000 and A0['hookFn'] == 'function', A0['slotMs'])
        types = [a[1] for a in A0['alerts']]
        check('A2 우선순위 — 혼잡(100) → 항공(80) → 날씨(60) → 행사(40) → 땡처리(30) 순서 (지금 데이터 기준)',
              types == ['congestion', 'flight', 'weather', 'event', 'deals'] and [a[2] for a in A0['alerts']] == [100, 80, 60, 40, 30], types)
        check('A2b 알림 문구 — 🛫 ICN 출국 혼잡 예고 · ✈️ KE651 지연 +45분 ICN→BKK · 🌧️ 비 특보 · 🎉 행사 · 🔥 오사카',
              'Incheon (ICN) 출국 혼잡 예고' in A0['alerts'][0][4] and 'KE651 지연 +45분 · ICN→BKK' == A0['alerts'][1][4]
              and '비 특보' in A0['alerts'][2][4] and '진행 중' in A0['alerts'][3][4] and '오사카' in A0['alerts'][4][4], [a[4] for a in A0['alerts']])

        # 3초 순환 — 기준 시각 BASE = 0번(혼잡)
        set_now(pg, BASE)
        S0 = slot_state(pg)
        check('A3 t=0 — 공항 혼잡이 맨 앞(최우선) · 🛫 · data-type=congestion · #v356TopSlot 안 · 높이 34 · 예전 2줄 슬롯 display none',
              S0['type'] == 'congestion' and 'Incheon' in S0['txt'] and S0['ico'] == '🛫' and S0['parent'] == 'v356TopSlot'
              and S0['slotOn'] is True and 30 <= S0['h'] <= 40 and S0['oldEv'] == 'none' and S0['oldDeals'] == 'none' and not S0['hidden'], S0)
        check('A3b ★ 빨간 강조 — 혼잡 배경 rgb(239/248/220…) 빨강 그라데이션 · 글자 흰색 · 두근거림 애니메이션',
              ('rgb(248, 113, 113)' in S0['bg'] or 'rgb(239, 68, 68)' in S0['bg']) and 'rgb(220, 38, 38)' in S0['bg']
              and S0['color'] == 'rgb(255, 255, 255)' and S0['anim'] == 'v361Urgent', (S0['bg'][:90], S0['color'], S0['anim']))
        pg.screenshot(path=os.path.join(SHOTS, 'v361_390_dark_slot_congestion.png'))

        seq = []
        for i in range(7):
            set_now(pg, BASE + i * 3000)
            s = slot_state(pg)
            seq.append((s['type'], s['txt'][:22]))
        check('A4 3초 순환(SLOT_MS 3000) — 혼잡 → 항공 → 날씨 → 행사 → 땡처리 → 혼잡 → 항공 (6번째에서 한 바퀴)',
              [x[0] for x in seq] == ['congestion', 'flight', 'weather', 'event', 'deals', 'congestion', 'flight'] and len(set(x[0] for x in seq[:5])) == 5, seq)
        set_now(pg, BASE + 3000)
        S1 = slot_state(pg)
        check('A5 항공 지연 = 기본색(하늘/파랑 · 빨강 아님) · ✈️ · KE651 지연 +45분', S1['type'] == 'flight' and S1['ico'] == '✈️' and ('rgb(219, 234, 254)' in S1['bg'] or 'rgb(30, 58, 138)' in S1['bg']) and 'KE651' in S1['txt'], S1['bg'][:80])
        pg.screenshot(path=os.path.join(SHOTS, 'v361_390_dark_slot_flight.png'))
        set_now(pg, BASE + 6000)
        S2 = slot_state(pg)
        check('A6 날씨 특보 = 기본색 · 🌧️ · 비 특보 문구', S2['type'] == 'weather' and S2['ico'] == '🌧️' and '비 특보' in S2['txt'] and ('rgb(224, 242, 254)' in S2['bg'] or 'rgb(12, 74, 110)' in S2['bg']), S2['bg'][:80])
        pg.screenshot(path=os.path.join(SHOTS, 'v361_390_dark_slot_weather.png'))
        set_now(pg, BASE + 9000)
        S3 = slot_state(pg)
        check('A7 행사 = 노란색 기존 톤 · 행사 이모지(🎉/🎄 등)', S3['type'] == 'event' and len(S3['ico']) > 0 and ('rgb(254, 243, 199)' in S3['bg'] or 'rgb(253, 230, 138)' in S3['bg'] or 'rgb(120, 53, 15)' in S3['bg']), S3['bg'][:80])
        pg.screenshot(path=os.path.join(SHOTS, 'v361_390_dark_slot_event.png'))
        set_now(pg, BASE + 12000)
        S4 = slot_state(pg)
        check('A8 땡처리 = 분홍빛 빨강 기존 톤 · 🔥 · 오사카 (기간·일수 문구)', S4['type'] == 'deals' and S4['ico'] == '🔥' and '오사카' in S4['txt'] and ('rgb(254, 226, 226)' in S4['bg'] or 'rgb(127, 29, 29)' in S4['bg']), S4['txt'])

        # 시위·교통 통제 — 외부 훅으로만
        HOOK = pg.evaluate(r"""() => window.jb361SetAlerts([{id:'protest_seoul', type:'protest', icon:'🚧', text:'시청 광장 시위 · 세종대로 통제', until:'2026-12-25'}])""")
        pg.wait_for_timeout(120)
        A9 = json.loads(pg.evaluate(r"""() => JSON.stringify({ n: window.jb361SetAlerts ? 1 : 0, alerts: window.jb361Status.alerts().map(function(a){ return [a.key, a.type, a.priority, a.color]; }) })"""))
        types9 = [a[1] for a in A9['alerts']]
        check('A9 외부 훅 jb361SetAlerts(시위) → 항공(80) 다음·날씨(60) 앞 = 3번째(우선순위 70)',
              HOOK == 1 and types9 == ['congestion', 'flight', 'protest', 'weather', 'event', 'deals'] and A9['alerts'][2][3] == 'protest', types9)
        set_now(pg, BASE + 6000)
        S9 = slot_state(pg)
        check('A9b 시위 알림 = 주황 포인트 · 🚧 · 문구 그대로', S9['type'] == 'protest' and S9['ico'] == '🚧' and '시청 광장 시위' in S9['txt'] and ('rgb(253, 186, 116)' in S9['bg'] or 'rgb(124, 45, 18)' in S9['bg']), S9['bg'][:80])
        pg.screenshot(path=os.path.join(SHOTS, 'v361_390_dark_slot_protest.png'))
        pg.evaluate("() => window.jb361Status.clearAlerts()")
        pg.wait_for_timeout(120)
        check('A9c clearAlerts → 시위 알림 다시 0건 (평소 가짜 라이브 알림 없음)', pg.evaluate("() => window.jb361Status.alerts().filter(function(a){ return a.type === 'protest' || a.type === 'traffic'; }).length") == 0)

        # ---- 탭 이동 ----
        # ① 혼잡 → 공항 모달
        set_now(pg, BASE)
        pg.click('#v361SlotOpen')
        pg.wait_for_timeout(500)
        T1 = json.loads(pg.evaluate(r"""() => { var m=document.getElementById('airportModal'); var b=document.getElementById('v361StatusSlot').getBoundingClientRect();
          var top = document.elementFromPoint(Math.round((b.left+b.right)/2), Math.round((b.top+b.bottom)/2));
          return JSON.stringify({ air: !!(m && !m.hidden), z: m ? Number(getComputedStyle(m).zIndex)||0 : 0, covered: !!(top && top.closest && top.closest('#airportModal')) }); }"""))
        check('A10 탭(혼잡) → #airportModal 열림 · 모달(z 1390)이 슬롯을 덮어 가림(겹침 클릭 차단)', T1['air'] is True and T1['z'] >= 1000 and T1['covered'] is True, T1)
        pg.evaluate("() => { try{ window.jbTravelHub.apClose(); }catch(e){} try{ document.documentElement.classList.remove('jb353modalopen'); }catch(e){} }")
        pg.wait_for_timeout(400)
        # ② 항공 지연 → 공항 모달 + 내 비행기 편명 입력칸에 KE651
        set_now(pg, BASE + 3000)
        pg.click('#v361SlotOpen')
        pg.wait_for_timeout(500)
        T2 = json.loads(pg.evaluate(r"""() => JSON.stringify({ air: (function(){ var m=document.getElementById('airportModal'); return !!(m && !m.hidden); })(), flight: (document.getElementById('airportFlightInput')||{}).value || '' })"""))
        check('A11 탭(항공 지연) → #airportModal + 내 비행기 편명칸 KE651 자동 입력', T2['air'] is True and T2['flight'] == 'KE651', T2)
        pg.evaluate("() => { try{ window.jbTravelHub.apClose(); }catch(e){} try{ document.documentElement.classList.remove('jb353modalopen'); }catch(e){} }")
        pg.wait_for_timeout(400)
        # ③ 날씨 → 날씨 모달
        set_now(pg, BASE + 6000)
        pg.click('#v361SlotOpen')
        pg.wait_for_timeout(500)
        T3 = json.loads(pg.evaluate(r"""() => JSON.stringify({ wx: (function(){ var m=document.getElementById('weatherModal'); return !!(m && !m.hidden); })() })"""))
        check('A12 탭(날씨) → #weatherModal 열림', T3['wx'] is True, T3)
        pg.evaluate("() => { try{ window.jbTravelHub.wxClose(); }catch(e){} try{ document.documentElement.classList.remove('jb353modalopen'); }catch(e){} }")
        pg.wait_for_timeout(400)
        # ④ 행사 → 행사 모달
        set_now(pg, BASE + 9000)
        pg.click('#v361SlotOpen')
        pg.wait_for_timeout(400)
        T4 = json.loads(pg.evaluate(r"""() => JSON.stringify({ ev: (function(){ var m=document.getElementById('v353EventModal'); return !!(m && !m.hidden); })(), name: (document.getElementById('v353EvName')||{}).textContent || '' })"""))
        check('A13 탭(행사) → #v353EventModal 열림 · 행사 이름 표시', T4['ev'] is True and len(T4['name']) > 0, T4)
        pg.evaluate("() => { try{ window.jb353.events.close(); }catch(e){} try{ window.jb353.events.refresh(); }catch(e2){} try{ document.documentElement.classList.remove('jb353modalopen'); }catch(e){} }")
        pg.wait_for_timeout(500)
        # ⑤ 땡처리 → 특가 목록
        set_now(pg, BASE + 12000)
        pg.click('#v361SlotOpen')
        pg.wait_for_timeout(700)
        T5 = json.loads(pg.evaluate(r"""() => JSON.stringify({ fl: (function(){ var m=document.getElementById('v347DealsModal'); return !!(m && !m.hidden); })() })"""))
        check('A14 탭(땡처리) → #v347DealsModal(항공권 특가 목록) 열림', T5['fl'] is True, T5)
        pg.evaluate("() => { try{ window.jb347Flights.close(); }catch(e){} try{ document.documentElement.classList.remove('jb353modalopen'); }catch(e){} }")
        pg.wait_for_timeout(500)

        # ---- ✕ 닫기: 그 알림만 오늘 숨김 ----
        set_now(pg, BASE)
        before_cnt = pg.evaluate("() => window.jb361Status.alerts().length")
        pg.click('#v361SlotClose')
        pg.wait_for_timeout(300)
        C1 = json.loads(pg.evaluate(r"""() => JSON.stringify({ hide: localStorage.getItem('jb361_slot_hide_v1'), alerts: window.jb361Status.alerts().map(function(a){ return a.type; }),
          s: (function(){ var b=document.getElementById('v361StatusSlot'); return {type:b.getAttribute('data-type'), hidden:b.hidden}; })() })"""))
        check('A15 ✕(혼잡) → 그 알림만 오늘(2026-12-25)까지 숨김(localStorage) · 나머지 알림은 그대로 · 다음 알림이 즉시 표시',
              '"congestion:departure:ICN":"2026-12-25"' in C1['hide'] and 'congestion' not in C1['alerts'] and 'flight' in C1['alerts']
              and C1['s']['type'] == 'flight' and before_cnt == 5, C1)
        check('A15b 숨김 안내 토스트', any('오늘은 이 알림을 보여 드리지 않을게요' in x for x in pg.evaluate("() => window.__toasts || []")), pg.evaluate("() => window.__toasts"))
        # 새로고침 후에도 숨김 유지
        pg.reload(wait_until='load')
        pg.wait_for_timeout(3000)
        C2 = json.loads(pg.evaluate(r"""() => JSON.stringify({ hide: localStorage.getItem('jb361_slot_hide_v1'), alerts: window.jb361Status.alerts().map(function(a){ return a.type; }), now: window.__jb361Now || 0, isHid: window.jb361Status.isHidden('congestion:departure:ICN') })"""))
        check('A16 새로고침 후에도 숨긴 알림은 계속 숨김 · 나머지는 유지', 'congestion' not in C2['alerts'] and 'flight' in C2['alerts'] and 'congestion:departure:ICN' in C2['hide'], C2)
        pg.evaluate("() => window.jb361Status.hideClear()")
        ctx.close()

        # ---- 정상/빈 상태 — 가짜 알림 0 ----
        ctx, pg, errs, cfg = fresh(390, 'ko', 'dark', deals=DEALS_EMPTY, cong=None, flight=None, wx=None, base_now=QUIET)
        E0 = json.loads(pg.evaluate(r"""() => JSON.stringify({ alerts: window.jb361Status.alerts().length, types: window.jb361Status.alerts().map(function(a){ return a.type; }),
          s: (function(){ var b=document.getElementById('v361StatusSlot'); var t=document.getElementById('v356TopSlot'); return {hidden:b?b.hidden:null, slotOn:t?t.classList.contains('on'):null}; })() })"""))
        check('A17 정상·빈 상태(혼잡/지연/날씨/행사/땡처리 없음 · 훅 없음) → 알림 0 · 슬롯 숨김 · 가짜 시위·혼잡·날씨 알림 0',
              E0['alerts'] == 0 and E0['s']['hidden'] is True and E0['s']['slotOn'] is False, E0)
        ctx.close()

        # ============================================================
        # B. 360 라이트 · 겹침 0
        # ============================================================
        ctx, pg, errs, cfg = fresh(360, 'ko', 'light')
        set_now(pg, BASE)
        L0 = json.loads(pg.evaluate(r"""() => {
          const b = document.getElementById('v361StatusSlot'); const r = b.getBoundingClientRect();
          const brand = document.querySelector('.brandline') || document.getElementById('aiModalTitle');
          const br = brand ? brand.getBoundingClientRect() : null;
          const close = document.getElementById('v361SlotClose'); const cr = close.getBoundingClientRect();
          const txt = document.getElementById('v361SlotTxt');
          return JSON.stringify({ left:Math.round(r.left), right:Math.round(r.right), top:Math.round(r.top), bottom:Math.round(r.bottom), h:Math.round(r.height),
            brandTop: br ? Math.round(br.top) : null, brandLeft: br ? Math.round(br.left) : null, brandRight: br ? Math.round(br.right) : null,
            overlap: br ? !(r.bottom <= br.top || r.right <= br.left || r.left >= br.right) : false,
            scrollW: document.documentElement.scrollWidth, innerW: window.innerWidth,
            closeW: Math.round(cr.width), closeH: Math.round(cr.height), txtRight: Math.round(txt.getBoundingClientRect().right), txtL: Math.round(txt.getBoundingClientRect().left),
            bg: getComputedStyle(b).backgroundImage, color: getComputedStyle(b).color, clipped: txt.scrollWidth >= txt.clientWidth,
            txtW: Math.round(txt.getBoundingClientRect().width) });
        }"""))
        check('B1 360 라이트 — 슬롯 폭 0..360 안 · 높이 34 · 가로 넘침 0 · 로고(.brandline)와 겹침 0 (슬롯이 위에서 밀어 내림)',
              L0['left'] >= 0 and L0['right'] <= 360 and L0['h'] == 34 and L0['scrollW'] <= 360 and L0['overlap'] is False
              and L0['brandTop'] is not None and L0['bottom'] <= L0['brandTop'], L0)
        check('B2 360 라이트 — ✕ 버튼 28px(터치) · 긴 문구는 말줄임(넘침 hidden) · 빨간 강조 유지',
              L0['closeW'] >= 24 and L0['closeH'] >= 24 and L0['txtRight'] <= L0['right'] and 'rgb(248, 113, 113)' in L0['bg'] and L0['color'] == 'rgb(255, 255, 255)', (L0['txtRight'], L0['right'], L0['bg'][:60]))
        pg.screenshot(path=os.path.join(SHOTS, 'v361_360_light_slot_congestion.png'))
        check('B3 360 라이트 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ============================================================
        # C. BeeChat 내 ID(@handle) + 친구 검색 (로컬/mock 폴백)
        # ============================================================
        ctx, pg, errs, cfg = fresh(390, 'ko', 'dark', pre_extra="localStorage.setItem('jb_ch3_mock_v1','1');")
        pg.evaluate("() => { try{ window.jbOpenMessenger({tab:'friends'}); }catch(e){} }")
        pg.wait_for_timeout(1400)
        B0 = json.loads(pg.evaluate(r"""() => {
          const main = document.getElementById('ch3Main');
          const r0 = { open: JB_CH3_MESSENGER.getState().open, tab: JB_CH3_MESSENGER.getState().tab,
            box: !!document.querySelector('#ch3Main #v361SearchBox'), firstChild: main && main.firstElementChild && main.firstElementChild.id,
            profLine: !!document.getElementById('v366ProfileLine'), mainTxt: (main || {}).textContent || '',
            cardId: (document.getElementById('v361MyCardId')||{}).textContent || '',
            handle: (window.jb361Ch3 && window.jb361Ch3.getMyHandle) ? window.jb361Ch3.getMyHandle() : '' };
          try{ window.jb363Add.open('id'); }catch(e){}
          r0.modalBox = !!document.querySelector('#v361SearchBox');
          r0.placeholder = (document.getElementById('v363IdInput')||{}).placeholder || '';
          r0.btn = (document.getElementById('v363IdSearchBtn')||{}).textContent || '';
          r0.myId = (document.getElementById('v363IdMine')||{}).textContent || '';
          r0.tabLab = (document.getElementById('v363TabId')||{}).textContent || '';
          return JSON.stringify(r0);
        }"""))
        check('C1 v369: 친구 탭 메인에 검색 박스 없음(#v361SearchBox 0) · 첫 칸 = 컴팩트 프로필 줄/로그인 카드 · 검색 UI 는 친구 추가 모달 「친구 검색」 탭(placeholder·[검색]·내 ID 칩 "ID 만들기")',
              B0['box'] is False and B0['modalBox'] is False and B0['firstChild'] in ('v366ProfileLine', 'v367AuthCard') and B0['profLine']
              and '검색' in B0['btn'] and '@ID' in B0['placeholder']
              and B0['myId'] == 'ID 만들기' and B0['tabLab'] == '친구 검색', B0)
        pg.screenshot(path=os.path.join(SHOTS, 'v361_390_dark_beechat_friends.png'))
        pg.evaluate("() => { try{ window.jb363Add.close(); }catch(e){} }")
        pg.wait_for_timeout(200)

        # 프로필 편집 → ID 칸
        pg.evaluate("() => { document.querySelector('.ch3-mycard').click(); }")
        pg.wait_for_timeout(400)
        H0 = json.loads(pg.evaluate(r"""() => {
          const f = document.getElementById('v361HandleField');
          return JSON.stringify({ field: !!f, label: f ? f.querySelector('label').textContent : '', rule: f ? f.querySelector('.v361hfRule').textContent : '',
            input: (document.getElementById('v361HandleInput')||{}).value, chk: (document.getElementById('v361HandleCheck')||{}).textContent || '',
            ph: (document.getElementById('v361HandleInput')||{}).placeholder || '', beforeSave: !!(f && f.nextElementSibling && f.nextElementSibling.getAttribute('data-act') === 'profileSave') });
        }"""))
        check('C2 프로필 편집 — ID(@handle) 칸이 저장 버튼 바로 위 · 규칙 문구 · 확인 버튼 · 빈 입력칸',
              H0['field'] and '@handle' in H0['label'] and '4~12' in H0['rule'] and H0['chk'] == '확인' and H0['input'] == '' and H0['beforeSave'], H0)

        def set_handle_input(val):
            pg.evaluate("(v) => { var i=document.getElementById('v361HandleInput'); i.value=v; i.dispatchEvent(new Event('input',{bubbles:true})); }", val)

        def handle_status():
            return json.loads(pg.evaluate("() => { var s=document.getElementById('v361HandleStatus'); var i=document.getElementById('v361HandleInput'); return JSON.stringify({ st:s.textContent||'', cls:s.className||'', val:i.value }); }"))

        set_handle_input('ab')
        R1 = handle_status()
        check('C3 검증 — 2자 "ab" → 형식 오류(+err)', '4~12' in R1['st'] and 'err' in R1['cls'], R1)
        set_handle_input('bad-id!')
        R2 = handle_status()
        check('C3b 검증 — 허용 안 된 문자("-!") → 형식 오류', 'err' in R2['cls'] and '4~12' in R2['st'], R2)
        set_handle_input('toolonghandle')  # 13자
        R3 = handle_status()
        check('C3c 검증 — 13자 → 형식 오류', 'err' in R3['cls'], R3)
        set_handle_input('Jun_KR')
        R4 = handle_status()
        check('C3d 대문자 입력 → 소문자로 자동 정규화(jun_kr)', R4['val'] == 'jun_kr' and '4~12' not in R4['st'], R4)
        pg.evaluate("() => document.getElementById('v361HandleCheck').click()")
        pg.wait_for_timeout(300)
        R5 = handle_status()
        check('C4 확인 — "jun_kr" 사용 가능(초록 ok)', R5['st'] == '사용할 수 있는 ID예요' and 'ok' in R5['cls'], R5)
        set_handle_input('travel_kr')
        pg.evaluate("() => document.getElementById('v361HandleCheck').click()")
        pg.wait_for_timeout(300)
        R6 = handle_status()
        check('C4b 확인 — 이미 쓰는 ID(@travel_kr) → "이미 사용 중인 ID예요"(err)', R6['st'] == '이미 사용 중인 ID예요' and 'err' in R6['cls'], R6)
        pg.screenshot(path=os.path.join(SHOTS, 'v361_390_dark_beechat_handle_taken.png'))
        # 다시 jun_kr 확인 후 저장
        set_handle_input('jun_kr')
        pg.evaluate("() => document.getElementById('v361HandleCheck').click()")
        pg.wait_for_timeout(250)
        pg.evaluate("() => { document.querySelector('[data-act=profileSave]').click(); }")
        pg.wait_for_timeout(1100)
        S1 = json.loads(pg.evaluate(r"""() => JSON.stringify({
          ls: localStorage.getItem('jb361_handle_v1'), sheet: !!document.querySelector('.ch3-sheet'),
          myId: ((window.jb361Ch3 && window.jb361Ch3.getMyHandle && window.jb361Ch3.getMyHandle()) ? '@' + window.jb361Ch3.getMyHandle() : 'ID 만들기'), cardId: (document.getElementById('v361MyCardId')||{}).textContent || '',
          tag: (document.querySelector('.ch3-mycard .v361idTag')||{}).textContent || '',
          toast: (document.getElementById('ch3Toast')||{}).textContent || '', cardTag: (document.querySelector('.v361MyCardBar .v361idTag')||{}).textContent || '' })"""))
        check('C5 저장 — 로컬 폴백: jb361_handle_v1{handle:jun_kr, synced:false} · 시트 닫힘 · "서버 반영 대기 · 기기에 저장됨" 안내',
              '"handle":"jun_kr"' in (S1['ls'] or '') and '"synced":false' in (S1['ls'] or '') and S1['sheet'] is False
              and '서버 반영 대기 · 기기에 저장됨' in S1['toast'], S1)
        check('C6 @handle 표시 — 내 프로필 칩 @jun_kr · 친구 탭 내 ID @jun_kr · 명함 바 @jun_kr',
              S1['myId'] == '@jun_kr' and S1['cardId'] == '@jun_kr' and S1['tag'] == '@jun_kr', S1)
        # 프로필 카드에도 표시되는지 (검색 후 카드 확인은 아래에서)

        # 검색 '여행꾼' → 동명이인 2명 (친구 추가 모달의 「친구 검색」 탭 — v369: 친구 탭 메인 검색 박스 제거)
        pg.evaluate("() => { window.jb363Add.open('id'); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { var i=document.getElementById('v363IdInput'); i.value='여행꾼'; i.dispatchEvent(new Event('input',{bubbles:true})); document.getElementById('v363IdSearchBtn').click(); }")
        pg.wait_for_timeout(500)
        SR = json.loads(pg.evaluate(r"""() => JSON.stringify({
          cards: Array.from(document.querySelectorAll('#v363IdResults .v363-idcard')).map(function(c){
            return { uid: c.getAttribute('data-v363-uid'), nick: (c.querySelector('.v363-idnick')||{}).textContent||'',
                     sub: (c.querySelector('.v363-idsub')||{}).textContent||'',
                     handle: (c.querySelector('.v363-idhandle')||{}).textContent||'', btn: (c.querySelector('.v363-idadd')||{}).textContent||'',
                     av: !!c.querySelector('.v363-idav img'), dis: !!(c.querySelector('.v363-idadd')||{}).disabled }; }),
          note: (document.getElementById('v363IdNote')||{}).textContent || '', noteHidden: (document.getElementById('v363IdNote')||{}).hidden })"""))
        cards = SR['cards']
        check('C7 검색(닉네임 "여행꾼") — 로컬 폴백 결과 2명(동명이인) · 국기 🇰🇷/🇯🇵 · @travel_kr/@tabi_jp 로 구분 · 아바타 이미지',
              len(cards) == 2 and all(c['nick'] == '여행꾼' for c in cards)
              and cards[0]['handle'] == '@travel_kr' and cards[1]['handle'] == '@tabi_jp'
              and '🇰🇷' in cards[0]['sub'] and '🇯🇵' in cards[1]['sub'] and all(c['av'] for c in cards), cards)
        check('C7b 폴백 안내 문구 표시 — "서버 검색 준비 중 · 기기 목록에서 찾았어요" · 친구 신청 버튼',
              SR['note'] == '서버 검색 준비 중 · 기기 목록에서 찾았어요' and SR['noteHidden'] is False and all(c['btn'] == '친구 신청' and not c['dis'] for c in cards), SR['note'])
        pg.screenshot(path=os.path.join(SHOTS, 'v361_390_dark_beechat_search_same_name.png'))

        # 친구 신청 → 신청함(비활성) + 로컬 저장 + 안내
        pg.evaluate("() => { document.querySelectorAll('#v363IdResults .v363-idadd')[0].click(); }")
        pg.wait_for_timeout(500)
        RQ = json.loads(pg.evaluate(r"""() => JSON.stringify({ btn: (document.querySelector('#v363IdResults .v363-idadd')||{}).textContent||'',
          dis: !!(document.querySelector('#v363IdResults .v363-idadd')||{}).disabled, req: localStorage.getItem('jb361_friend_req_v1'),
          toast: (document.getElementById('ch3Toast')||{}).textContent||'', stateReq: !!(JB_CH3_MESSENGER.getState().requested || {})['u_demo_travelkr'] })"""))
        check('C8 친구 신청(로컬 폴백) → 버튼 "신청함" 비활성 · jb361_friend_req_v1 저장 · "서버 반영 대기" 안내',
              RQ['btn'] == '신청함' and RQ['dis'] is True and 'u_demo_travelkr' in (RQ['req'] or '') and '친구 신청을 기기에 저장했어요' in RQ['toast'] and RQ['stateReq'] is True, RQ)

        # @id 검색 + 없는 검색어
        pg.evaluate("() => { var i=document.getElementById('v363IdInput'); i.value='@tabi_jp'; i.dispatchEvent(new Event('input',{bubbles:true})); document.getElementById('v363IdSearchBtn').click(); }")
        pg.wait_for_timeout(400)
        SR2 = json.loads(pg.evaluate("() => JSON.stringify(Array.from(document.querySelectorAll('#v363IdResults .v363-idcard')).map(function(c){ return (c.querySelector('.v363-idhandle')||{}).textContent||''; }))"))
        check('C9 @ID 검색("@tabi_jp") → @tabi_jp 한 명만', SR2 == ['@tabi_jp'], SR2)
        pg.evaluate("() => { var i=document.getElementById('v363IdInput'); i.value='zzzz_nobody'; i.dispatchEvent(new Event('input',{bubbles:true})); document.getElementById('v363IdSearchBtn').click(); }")
        pg.wait_for_timeout(400)
        SR3 = pg.evaluate("() => (document.querySelector('#v363IdResults .v363-idempty')||{}).textContent || ''")
        check('C9b 결과 없음 → "검색 결과가 없어요"', SR3 == '검색 결과가 없어요', SR3)

        # 검색 결과 친구 카드 → 프로필 카드에 @handle 표시
        pg.evaluate("() => { var i=document.getElementById('v363IdInput'); i.value='travel_kr'; i.dispatchEvent(new Event('input',{bubbles:true})); document.getElementById('v363IdSearchBtn').click(); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { document.querySelector('#v363IdResults .v363-idcard .v363-idnick').click(); }")
        pg.wait_for_timeout(300)
        # 위 클릭은 아무 동작 없음(카드 자체는 버튼 아님) — 프로필 카드 표시는 핸들맵으로 확인
        H_TAG = pg.evaluate(r"""() => { try{ var c = window.jb361Ch3.handleForUid('u_demo_travelkr'); return c; }catch(e){ return ''; } }""")
        check('C10 동명이인 @handle 매핑 유지(handleForUid) · 검색 결과 카드에 @handle 표시', H_TAG == 'travel_kr', H_TAG)
        pg.evaluate("() => { try{ window.jb363Add.close(); }catch(e){} }")
        pg.wait_for_timeout(200)

        # 확인 없이 저장 눌러도 자동 확인 후 저장
        pg.evaluate("() => { document.querySelector('.ch3-mycard').click(); }")
        pg.wait_for_timeout(400)
        H1 = handle_status()
        check('C11 이미 발급된 내 ID 가 프로필 편집에 채워짐(@jun_kr)', H1['val'] == 'jun_kr' and H1['st'] == '현재 내 ID예요', H1)
        set_handle_input('bee_friend')
        pg.evaluate("() => { document.querySelector('[data-act=profileSave]').click(); }")
        pg.wait_for_timeout(1200)
        S2 = json.loads(pg.evaluate("() => JSON.stringify({ ls: localStorage.getItem('jb361_handle_v1'), sheet: !!document.querySelector('.ch3-sheet'), myId: ((window.jb361Ch3 && window.jb361Ch3.getMyHandle && window.jb361Ch3.getMyHandle()) ? '@' + window.jb361Ch3.getMyHandle() : 'ID 만들기'), toast: (document.getElementById('ch3Toast')||{}).textContent||'' })"))
        check('C12 확인 버튼 없이 저장 → 자동 중복 확인 후 저장(bee_friend) · 시트 닫힘 · @bee_friend 표시',
              '"handle":"bee_friend"' in (S2['ls'] or '') and S2['sheet'] is False and S2['myId'] == '@bee_friend', S2)

        # 새로고침 후에도 ID 유지
        pg.reload(wait_until='load')
        pg.wait_for_timeout(3000)
        pg.evaluate("() => { try{ window.jbOpenMessenger({tab:'friends'}); }catch(e){} }")
        pg.wait_for_timeout(1300)
        P0 = json.loads(pg.evaluate("() => JSON.stringify({ myId: ((window.jb361Ch3 && window.jb361Ch3.getMyHandle && window.jb361Ch3.getMyHandle()) ? '@' + window.jb361Ch3.getMyHandle() : 'ID 만들기'), cardId: (document.getElementById('v361MyCardId')||{}).textContent||'', tag: (document.querySelector('.ch3-mycard .v361idTag')||{}).textContent||'' })"))
        check('C13 새로고침 후에도 내 ID 유지(@bee_friend) — 친구 탭 칩 · 명함 바 · 내 프로필 태그',
              P0['myId'] == '@bee_friend' and P0['cardId'] == '@bee_friend' and P0['tag'] == '@bee_friend', P0)
        check('C14 BeeChat ID·검색 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ============================================================
        # D. 워커 API 시도 — 배포 시(성공) / 미배포(404 폴백)
        # ============================================================
        API_USERS = [
            {'userId': 'u_srv_1', 'nickname': '서버여행자', 'country': 'JP', 'handle': 'srv_travel', 'avatar': {'type': 'character', 'character': 'coffee'}},
            {'userId': 'u_srv_2', 'nickname': '서버여행자', 'country': 'TH', 'handle': 'srv_trip2'},
            {'userId': 'u_srv_3', 'nickname': '다른사람', 'country': 'KR', 'handle': 'other_kr'},
        ]
        ctx, pg, errs, cfg = fresh(390, 'ko', 'dark', api=True, api_users=API_USERS)
        pg.evaluate("() => { try{ window.jbOpenMessenger({tab:'friends'}); }catch(e){} }")
        pg.wait_for_timeout(1500)
        # 서버 검색 (v369: 친구 추가 모달 「친구 검색」 탭)
        pg.evaluate("() => { window.jb363Add.open('id'); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { var i=document.getElementById('v363IdInput'); i.value='서버여행자'; i.dispatchEvent(new Event('input',{bubbles:true})); document.getElementById('v363IdSearchBtn').click(); }")
        pg.wait_for_timeout(500)
        D1 = json.loads(pg.evaluate(r"""() => JSON.stringify({ cards: Array.from(document.querySelectorAll('#v363IdResults .v363-idcard')).map(function(c){ var sub=(c.querySelector('.v363-idsub')||{}).textContent||''; return [(c.querySelector('.v363-idhandle')||{}).textContent||'', sub.indexOf('🇯🇵')>=0 ? '🇯🇵' : (sub.indexOf('🇹🇭')>=0 ? '🇹🇭' : '')]; }),
          noteHidden: (document.getElementById('v363IdNote')||{}).hidden, src: window.jb361Ch3._search().src, calls: [] })"""))
        check('D1 서버 검색 — GET /ch3/users/search?q=… 호출 · 서버 결과 2명(같은 닉네임 · 🇯🇵 @srv_travel / 🇹🇭 @srv_trip2) · 로컬 안내 숨김',
              D1['src'] == 'server' and D1['noteHidden'] is True and len(D1['cards']) == 2
              and D1['cards'][0] == ['@srv_travel', '🇯🇵'] and D1['cards'][1] == ['@srv_trip2', '🇹🇭'], D1)
        check('D1b 요청 URL에 /ch3/users/search?q= 포함', any('/ch3/users/search?q=' in c for c in cfg['api_calls']), cfg['api_calls'][-4:])
        # 친구 신청 (서버)
        pg.evaluate("() => { document.querySelectorAll('#v363IdResults .v363-idadd')[0].click(); }")
        pg.wait_for_timeout(500)
        D2 = json.loads(pg.evaluate("() => JSON.stringify({ btn: (document.querySelector('#v363IdResults .v363-idadd')||{}).textContent||'', toast: (document.getElementById('ch3Toast')||{}).textContent||'', req: localStorage.getItem('jb361_friend_req_v1') })"))
        check('D2 서버 친구 신청 — POST /ch3/friends/request → "친구 신청을 보냈어요" · 신청함(기기 저장 아님)',
              D2['btn'] == '신청함' and D2['toast'] == '친구 신청을 보냈어요' and not (D2['req'] and 'u_srv_1' in D2['req'])
              and any(c.startswith('POST ') and '/ch3/friends/request' in c for c in cfg['api_calls']), D2)
        pg.evaluate("() => { try{ window.jb363Add.close(); }catch(e){} }")
        pg.wait_for_timeout(200)
        # 서버 ID 확인·저장
        pg.evaluate("() => { document.querySelector('.ch3-mycard').click(); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { var i=document.getElementById('v361HandleInput'); i.value='taken_id'; i.dispatchEvent(new Event('input',{bubbles:true})); document.getElementById('v361HandleCheck').click(); }")
        pg.wait_for_timeout(400)
        D3 = handle_status()
        check('D3 서버 중복 확인 — GET /ch3/profile/handle?check=1&handle=taken_id → available:false → "이미 사용 중인 ID예요"',
              D3['st'] == '이미 사용 중인 ID예요' and any('/ch3/profile/handle?check=1&handle=taken_id' in c for c in cfg['api_calls']), (D3, cfg['api_calls'][-3:]))
        pg.evaluate("() => { var i=document.getElementById('v361HandleInput'); i.value='my_srv_id'; i.dispatchEvent(new Event('input',{bubbles:true})); document.getElementById('v361HandleCheck').click(); }")
        pg.wait_for_timeout(400)
        D4 = handle_status()
        pg.evaluate("() => { document.querySelector('[data-act=profileSave]').click(); }")
        pg.wait_for_timeout(1200)
        D5 = json.loads(pg.evaluate("() => JSON.stringify({ ls: localStorage.getItem('jb361_handle_v1'), toast: (document.getElementById('ch3Toast')||{}).textContent||'', sheet: !!document.querySelector('.ch3-sheet'), myId: ((window.jb361Ch3 && window.jb361Ch3.getMyHandle && window.jb361Ch3.getMyHandle()) ? '@' + window.jb361Ch3.getMyHandle() : 'ID 만들기') })"))
        check('D4 서버 ID 저장 — POST /ch3/profile/handle{handle:my_srv_id} → synced:true · "ID를 저장했어요" · @my_srv_id 표시',
              D4['st'] == '사용할 수 있는 ID예요' and '"handle":"my_srv_id"' in (D5['ls'] or '') and '"synced":true' in (D5['ls'] or '')
              and D5['toast'] == 'ID를 저장했어요' and D5['sheet'] is False and D5['myId'] == '@my_srv_id'
              and any(c.startswith('POST ') and '/ch3/profile/handle' in c for c in cfg['api_calls']), (D4, D5))
        pg.screenshot(path=os.path.join(SHOTS, 'v361_390_dark_beechat_friends_api.png'))

        # 404 모드 → 폴백
        cfg['api_mode'] = '404'
        n_before = len(cfg['api_calls'])
        pg.evaluate("() => { localStorage.removeItem('jb361_handle_v1'); localStorage.removeItem('jb361_friend_req_v1'); window.jb361Ch3.setMyHandle('', false); window.jb363Add.open('id'); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { var i=document.getElementById('v363IdInput'); i.value='여행꾼'; i.dispatchEvent(new Event('input',{bubbles:true})); document.getElementById('v363IdSearchBtn').click(); }")
        pg.wait_for_timeout(900)
        F1 = json.loads(pg.evaluate(r"""() => JSON.stringify({ cards: Array.from(document.querySelectorAll('#v363IdResults .v363-idhandle')).map(function(h){ return h.textContent; }),
          note: (document.getElementById('v363IdNote')||{}).textContent||'', src: window.jb361Ch3._search().src,
          empty: (document.querySelector('#v363IdResults .v363-idempty')||{}).textContent||'', err: !!document.querySelector('#v363IdResults [data-v363-err]') })"""))
        # v368: 세션(실서버) 모드에서 검색 실패는 샘플(SAMPLE_DIR)로 폴백하지 않고 오류 안내만 보여 준다 (v369: 모달 친구 검색 탭 · [검색] 다시 누르면 재요청)
        check('D5 워커 404(세션) — 검색: /ch3/users/search 시도 후 샘플 미노출 · "서버에 연결하지 못했어요 · 다시 시도해 주세요"',
              F1['src'] == 'error' and len(F1['cards']) == 0 and F1['err'] is True
              and '서버에 연결하지 못했어요' in F1['empty'] and '기기 목록' not in F1['empty']
              and any('/ch3/users/search?q=' in c for c in cfg['api_calls'][n_before:]), F1)
        pg.evaluate("() => { window.jb361Ch3.doRequest('u_demo_travelkr'); }")
        pg.wait_for_timeout(600)
        F2 = json.loads(pg.evaluate("() => JSON.stringify({ toast: (document.getElementById('ch3Toast')||{}).textContent||'', req: localStorage.getItem('jb361_friend_req_v1') || '', reqState: !!(JB_CH3_MESSENGER.getState().requested||{})['u_demo_travelkr'] })"))
        # v368: 세션 모드 친구 신청 404 → 기기 저장으로 삼키지 않고 "계정을 찾을 수 없어요"
        check('D5b 워커 404(세션) — 친구 신청: /ch3/friends/request 시도 후 "계정을 찾을 수 없어요" · 기기 저장 없음 · state.requested 안 생김',
              F2['toast'] == '계정을 찾을 수 없어요' and (F2['req'] or '') == '' and F2['reqState'] is False
              and any('/ch3/friends/request' in c for c in cfg['api_calls'][n_before:]), F2)
        pg.evaluate("() => { try{ window.jb363Add.close(); }catch(e){} }")
        pg.wait_for_timeout(200)
        pg.evaluate("() => { document.querySelector('.ch3-mycard').click(); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { var i=document.getElementById('v361HandleInput'); i.value='fallback_id'; i.dispatchEvent(new Event('input',{bubbles:true})); document.getElementById('v361HandleCheck').click(); }")
        pg.wait_for_timeout(700)
        F3 = handle_status()
        pg.evaluate("() => { document.querySelector('[data-act=profileSave]').click(); }")
        pg.wait_for_timeout(1200)
        F4 = json.loads(pg.evaluate("() => JSON.stringify({ ls: localStorage.getItem('jb361_handle_v1'), toast: (document.getElementById('ch3Toast')||{}).textContent||'' })"))
        check('D5c 워커 404 — ID 확인·저장: /ch3/profile/handle 시도 후 localStorage{junsynced:false} + "서버 반영 대기 · 기기에 저장됨"',
              F3['st'] == '사용할 수 있는 ID예요' and '"handle":"fallback_id"' in (F4['ls'] or '') and '"synced":false' in (F4['ls'] or '')
              and '서버 반영 대기' in F4['toast']
              and any('/ch3/profile/handle?check=1' in c for c in cfg['api_calls'][n_before:])
              and any(c.startswith('POST ') and '/ch3/profile/handle' in c for c in cfg['api_calls'][n_before:]), (F3, F4))
        check('D6 API 경로 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ============================================================
        # E. 7개 국어 — 슬롯·BeeChat ID 문구 한글 누수 0 (PW)
        # ============================================================
        leak_pw = []
        for lang in ['en', 'ja', 'zh', 'th', 'vi', 'es']:
            ctx, pg, errs, cfgL = fresh(390, lang, 'dark', wait=3000)
            set_now(pg, BASE)
            SL = json.loads(pg.evaluate(r"""() => JSON.stringify({ txt: document.getElementById('v361StatusSlot').textContent||'', ico: (document.getElementById('v361SlotIco')||{}).textContent||'', aria: (document.getElementById('v361SlotClose')||{}).getAttribute('aria-label')||'' })"""))
            if HANGUL.search(SL['txt'] + SL['aria']):
                leak_pw.append((lang, 'slot', SL['txt'][:60]))
            pg.evaluate("() => { try{ window.jbOpenMessenger({tab:'friends'}); }catch(e){} }")
            pg.wait_for_timeout(1200)
            pg.evaluate("() => { try{ window.jb363Add.open('id'); }catch(e){} }")
            pg.wait_for_timeout(300)
            BL = json.loads(pg.evaluate(r"""() => JSON.stringify({ ph: (document.getElementById('v363IdInput')||{}).placeholder||'', btn: (document.getElementById('v363IdSearchBtn')||{}).textContent||'',
              tab: (document.getElementById('v363TabId')||{}).textContent||'', sec1: (document.getElementById('v363SecIdTtl')||{}).textContent||'', sec2: (document.getElementById('v363SecNearTtl')||{}).textContent||'', near: (document.getElementById('v363NearNote')||{}).textContent||'',
              mine: (document.getElementById('v363IdMine')||{}).textContent||'', hint: (document.getElementById('v363IdHint')||{}).textContent||'' })"""))
            if HANGUL.search(BL['ph'] + BL['btn'] + BL['tab'] + BL['sec1'] + BL['sec2'] + BL['near'] + BL['mine'] + BL['hint']):
                leak_pw.append((lang, 'search', (BL['ph'] + BL['btn'] + BL['tab'] + BL['sec1'] + BL['sec2'] + BL['near'] + BL['mine'] + BL['hint'])[:80]))
            pg.evaluate("() => { try{ window.jb363Add.close(); }catch(e){} }")
            pg.wait_for_timeout(200)
            pg.evaluate("() => { document.querySelector('.ch3-mycard').click(); }")
            pg.wait_for_timeout(400)
            pg.evaluate("() => { var i=document.getElementById('v361HandleInput'); i.value='ab'; i.dispatchEvent(new Event('input',{bubbles:true})); }")
            HL = json.loads(pg.evaluate(r"""() => JSON.stringify({ field: document.getElementById('v361HandleField') ? document.getElementById('v361HandleField').textContent : '', chk: (document.getElementById('v361HandleCheck')||{}).textContent||'', st: (document.getElementById('v361HandleStatus')||{}).textContent||'' })"""))
            if HANGUL.search(HL['field'] + HL['chk'] + HL['st']):
                leak_pw.append((lang, 'handle', (HL['field'] + HL['st'])[:80]))
            if lang == 'en':
                pg.screenshot(path=os.path.join(SHOTS, 'v361_en_dark_handle_field.png'))
            if errs:
                leak_pw.append((lang, 'err', errs[0][:80]))
            ctx.close()
        check('E1 7개 국어(en·ja·zh·th·vi·es) — 슬롯 문구·닫기 안내 · 검색창 · ID 칸에 한글 0 · pageerror 0', leak_pw == [], leak_pw[:5])

        browser.close()
except Exception as e:  # noqa: BLE001
    import traceback
    traceback.print_exc()
    check('Playwright 실행', False, str(e)[:200])

print('\n=== v361 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
if fails:
    print('FAIL 목록:', ', '.join(fails))
print('SHOTS:', SHOTS)
sys.exit(1 if fails else 0)
