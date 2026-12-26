#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v364 검사 — June bee v364 (1.0.165 / versionCode 365) — 📍 BeeChat 위치 공유·길 안내 · ✈️ 출발 3시간 전 알림 · 🔔 BeeChat 알림음 v2

  ① 1:1 채팅방 +(첨부) → 📍 위치 공유 열림 · 친구 목록에서 친구 탭 → 프로필 시트 📍 위치 보기 / 📍 내 위치 보내기
  ② 1탭 「지금 내 위치 보내기」 → 위치 카드(type:'location') + 🗺️ 구글 지도에서 길찾기 링크 (geolocation mock + Nominatim 주소)
  ③ 실시간 공유 15분/1시간/오늘 하루(기본 OFF) → 공유 중 배너 + 중단 즉시 OFF + 만료 자동 종료 + 40m 이동 갱신
  ④ 미니 지도(OSM 타일·오프라인 폴백) + OSRM 도보 경로 mock 호출 + 30~50m 이동 재계산 헬퍼(40m) + 🗺️ Google Maps 열기
  ⑤ 위치 권한 거부 시 안내 메시지(깨짐 없음 · 메시지 안 늘어남)
  ⑥ 다크/라이트 · 390/360 겹침·잘림 0 + 스크린샷(/workspace/work/v364-shots/)
  ⑦ Kotlin 정적 — FlightAlertWorker 출발 3시간 전(1회 dedup · R.raw.flight_alert · 출국/리턴 구분 없이 전부)
              · BeeChatNotifications beechat_sound_v2 + R.raw.beechat_notif
  ⑧ 7개 국어(비한국어 한글 0) · 버전 1.0.165 / 364 · notices v364 · index ≤ 4,289,940 B · assets 미러 · esprima · 금지 권한 0

  LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v364_location_and_pre3h.py
"""
import hashlib
import json
import os
import re
import sys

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
JAVA_DIR = os.path.join(ANDROID, 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
FAW = open(os.path.join(JAVA_DIR, 'FlightAlertWorker.kt'), encoding='utf-8').read()
BCN = open(os.path.join(JAVA_DIR, 'BeeChatNotifications.kt'), encoding='utf-8').read()


def mod(f):
    return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()


LOC = mod('v364-location.js')
CH3M = mod('ch3-messenger.js')
GEMS = mod('v347-gems.js')
V347B = mod('v347-beechat.js')
V160 = mod('v160-i18n.js')
V349F = mod('v349-fixes.js')
V342B = mod('v342-beechat-error-report.js')
NOTICES = mod('notices.js')
SHOTS = os.environ.get('SHOT_DIR', '/workspace/work/v364-shots')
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
    out = {}
    for m in re.finditer(r"(\w+)\s*:\s*\{\s*ko\s*:\s*'([^']*)'\s*,\s*en\s*:\s*'([^']*)'\s*,\s*ja\s*:\s*'([^']*)'\s*,\s*zh\s*:\s*'([^']*)'\s*,\s*th\s*:\s*'([^']*)'\s*,\s*vi\s*:\s*'([^']*)'\s*,\s*es\s*:\s*'([^']*)'\s*\}", text):
        out[m.group(1)] = {'ko': m.group(2), 'en': m.group(3), 'ja': m.group(4), 'zh': m.group(5), 'th': m.group(6), 'vi': m.group(7), 'es': m.group(8)}
    return out


# ======================================================================
print('\n[① 버전 364 / 1.0.165 · index ≤ 4,289,940 B · assets 미러 · esprima · 금지 권한 0 · notices v364]')
# ======================================================================
check('build.gradle.kts versionCode 373 · versionName "1.0.165"',
      re.search(r'versionCode\s*=\s*373\b', GRADLE_TXT) is not None and 'versionName = "1.0.173"' in GRADLE_TXT)
check('index.html 버전 — 1.0.165 푸터 2곳 · V265_VERSION 164 · V265_VERSION_CODE 365 · 1.0.163 잔존 0',
      html.count('June bee Version 1.0.173') == 2
      and "var V265_VERSION = '1.0.' + '173', V265_VERSION_CODE = 373;" in html
      and "if(!ver) ver = '1.0.' + '173';" in html and '1.0.163' not in html)
check('v160 appVersion 1.0.165 (7개) · v349 verFallback 1.0.165 · v342 오류보고 1.0.165/364',
      V160.count('June bee Version 1.0.173') == 7 and '1.0.163' not in V160
      and 'June bee Version 1.0.173' in V349F and "var VERSION = '1.0.173', VERSION_CODE = 373;" in V342B)
check('모듈 VERSION 364 — v364-location · v356-beechat · v361-beechat-id · v363-beechat-add · v356-front · v361-status-slot · v355-deals-banner · v347-flights · v349 · v318',
      'var VERSION = 373;' in LOC and 'var VERSION = 373;' in mod('v356-beechat.js') and 'var VERSION = 373;' in mod('v361-beechat-id.js')
      and 'var VERSION = 373;' in mod('v363-beechat-add.js') and 'var VERSION = 373;' in mod('v356-front.js')
      and 'var VERSION = 373;' in mod('v361-status-slot.js') and 'var VERSION = 373;' in mod('v355-deals-banner.js')
      and 'version: 373, open: open,' in mod('v347-flights.js') and 'version: 373, T: V349_T' in V349F
      and 'version: 373,' in mod('v318-stereo-tier.js'))
all_mod_txt = '\n'.join(mod(f) for f in sorted(os.listdir(MOD_DIR)) if f.endswith('.js'))
check('모듈 전체에 1.0.163 · VERSION = 363 · version: 363 잔존 0',
      '1.0.163' not in all_mod_txt and 'VERSION = 363;' not in all_mod_txt and 'version: 363,' not in all_mod_txt and 'version: 363' not in all_mod_txt)
idx_size = os.path.getsize(path)
check('index.html ≤ 4,289,940 B · v364-location.js 직접 script 태그 없음 (v347-gems v364-loader 로드)',
      idx_size <= 4289940 and 'v364-location.js' not in html, '%d B' % idx_size)
check('v347-gems — v364-loader 가 modules/v364-location.js 를 불러온다 (data-v364-mod · async=false)',
      "var files = ['v364-location.js'];" in GEMS and 'data-v364-mod' in GEMS and 'function v364Loader()' in GEMS)
bad_syn = []
for f in sorted(os.listdir(MOD_DIR)):
    if not f.endswith('.js'):
        continue
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, f), encoding='utf-8').read())
    except Exception as e:  # noqa: BLE001
        bad_syn.append((f, str(e)[:100]))
check('esprima 구문 검사 — modules/*.js 전체 OK (v364-location · ch3-messenger · notices 포함)', bad_syn == [], bad_syn[:3])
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
check('assets 미러 — index.html · modules/*.js 해시 일치', mism == [], mism[:5])
forbidden = [p for p in ['CALL_PHONE', 'MEDIA_PROJECTION', 'USE_EXACT_ALARM', 'SCHEDULE_EXACT_ALARM', 'ACCESS_BACKGROUND_LOCATION'] if ('android.permission.' + p) in MANIFEST]
check('금지 권한 0건 — CALL_PHONE · MEDIA_PROJECTION · USE_EXACT_ALARM · SCHEDULE_EXACT_ALARM · ACCESS_BACKGROUND_LOCATION(백그라운드 위치 금지)',
      forbidden == [], forbidden)
check('기존 위치 권한만 사용 — ACCESS_FINE_LOCATION · ACCESS_COARSE_LOCATION 선언 그대로 (새 위치 권한 추가 없음)',
      'android.permission.ACCESS_FINE_LOCATION' in MANIFEST and 'android.permission.ACCESS_COARSE_LOCATION' in MANIFEST)

# ---------- notices v364 7개 국어 ----------
mb = re.search(r"noticeBody:\{(.*?)\}\s*\};", NOTICES, re.S)
nb = None
if mb:
    mko = re.search(r"ko:'(.*?)',\s*en:'", mb.group(1), re.S)
    nb = mko.group(1) if mko else None
check('notices.js — 한국어 맨 위 ncard = v373 업데이트 (명함 테마 · 명함 지갑 · 밀기/당기기 · 그룹 채팅 · AI 튜터 · 흡연실 30개 공항) · v372 카드는 그 아래',
      nb is not None and nb.startswith('<div class="ncard"><b class="nttl">✨ June bee v373 업데이트</b>')
      and '명함' in nb and '명함 지갑' in nb and '그룹채팅' in nb and 'AI 튜터' in nb and '흡연실' in nb and '0/3' in nb
      and nb.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">✨ June bee v372 업데이트</b>'))
ok_notice = True
det_notice = []
for lang in LANGS:
    mm = re.search(r"(?<![\w])" + lang + r":'((?:[^'\\]|\\.)*)'", mb.group(1) if mb else '', re.S)
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">✨ June bee v373'):
        ok_notice = False
        det_notice.append(lang + ':top')
        continue
    head = mm.group(1).split('</div>', 1)[0]
    if lang != 'ko' and HANGUL.search(head):
        ok_notice = False
        det_notice.append(lang + ':hangul')
check('공지 v364 7개 국어 모두 맨 위 · 비한국어 v364 공지 카드에 한글 0', ok_notice, det_notice)

# ---------- 정적: v364-location.js ----------
check('v364-location — 7개 국어 헬퍼(LANGS · normLang · lang) · 라이트/다크(data-theme="dark") · 버전 364',
      "var LANGS = ['ko','en','ja','zh','th','vi','es'];" in LOC and 'function normLang(v)' in LOC and 'ui_lang_v1' in LOC
      and 'html[data-theme="dark"] #v364LocCard' in LOC and 'html[data-theme="dark"] #v364MapCard' in LOC and 'var VERSION = 373;' in LOC)
loc_rows = rows(LOC)
leak = []
for name, r in loc_rows.items():
    for lg in LANGS:
        if not r.get(lg):
            leak.append('%s:%s:empty' % (name, lg))
        elif lg != 'ko' and HANGUL.search(r.get(lg, '')):
            leak.append('%s:%s:ko' % (name, lg))
check('v364 T 문구 — %d개 행 모두 7개 국어 존재 · 비한국어 한글 0' % len(loc_rows), len(loc_rows) >= 40 and leak == [], leak[:6])
check('v364-location — 1탭 보내기: 지금 내 위치 보내기 · navigator.geolocation(getCurrentPosition) · 기존 헬퍼 jb169.geolocate 재사용 · 실패 시 기본 테스트 좌표 미사용',
      "sendNow:{ko:'📍 지금 내 위치 보내기'" in LOC and 'navigator.geolocation' in LOC and 'g.getCurrentPosition' in LOC
      and 'jb169' in LOC and "window.__jb364GeoMock" in LOC
      and "errDenied:{ko:'위치 권한이 필요해요" in LOC and "errTimeout:{ko:'위치를 찾지 못했어요" in LOC
      and 'if(err || !pos){' in LOC and 'locErrorText(err)' in LOC)
check('v364-location — 위치 카드 HTML: 좌표 표시 · 🗺️ 구글 지도에서 길찾기 링크(https://www.google.com/maps/dir/?api=1&destination=LAT,LNG) · 📍 지도에서 보기',
      'https://www.google.com/maps/dir/?api=1&destination=' in LOC and "Number(loc.lat) + ',' + Number(loc.lng)" in LOC
      and "gmapDir:{ko:'🗺️ 길안내 시작'" in LOC and "openInMap:{ko:'📍 지도에서 보기'" in LOC
      and 'data-v364-loc="1"' in LOC and 'function cardHtml(m, mine)' in LOC)
check('v364-location — 실시간 공유: 15분/1시간/오늘 하루(기본 OFF · 시작 시에만 liveSave) · 공유 중 배너(bannerHtml · 중단 버튼) · 만료 자동 종료(stopLive(auto)) · 40m 이동 시 갱신',
      "live15:{ko:'15분'" in LOC and "live60:{ko:'1시간'" in LOC and "liveDay:{ko:'오늘 하루'" in LOC
      and 'REROUTE_METERS = 40' in LOC and 'POLL_MS = 20000' in LOC and 'function startLive(kind)' in LOC
      and 'function stopLive(silent, auto)' in LOC and 'function bannerHtml(roomId)' in LOC and 'id="v364LiveBanner"' in LOC
      and 'id="v364LiveLeft"' in LOC and "data-act=\"v364LocLiveStop\"" in LOC
      and 'Number(live.until) <= Date.now()' in LOC and 'function liveLoad()' in LOC
      and 'if(liveLoad()){ toast' in LOC)
check('v364-location — 미니 지도: OpenStreetMap 타일(tile.openstreetmap.org · Leaflet/CDN 없음) · 오프라인 폴백(data-v364-offline · 그라데이션 배경) · OSRM 도보 API(overview=full&geometries=geojson) · 🗺️ Google Maps 열기 · 거리·경로 재계산',
      'https://tile.openstreetmap.org/' in LOC and 'data-v364-offline' in LOC and 'linear-gradient(135deg,#E6EFE3' in LOC
      and 'https://router.project-osrm.org/route/v1/foot/' in LOC and '?overview=full&geometries=geojson' in LOC
      and "gmapOpen:{ko:'🗺️ Google Maps 열기'" in LOC and 'function computeRoute()' in LOC and 'function maybeReroute(peer)' in LOC
      and 'function tickMap()' in LOC and 'function distanceMeters(a, b)' in LOC and 'L.map(' not in LOC
      and 'leaflet.js' not in LOC.lower() and 'unpkg' not in LOC.lower() and 'function setPeer(roomId, peer)' in LOC)
check('v364-location — 권한은 버튼을 눌렀을 때만 요청(init 에 getPos 호출 없음 · openSheet 는 getPos 미호출) · 백그라운드 위치 없음',
      'function init(){' in LOC and LOC.count('getPos(function') >= 3
      and 'getPos' not in LOC.split('function init(){')[1].split('/* ----------')[0])
check('v364-location — 친구 프로필 시트 액션: viewFriend / sendToFriend · 친구 위치 없으면 안내(noPeerLoc) · 위치 없이 내 위치만 보내기',
      'function viewFriend(uid)' in LOC and 'function sendToFriend(uid)' in LOC and "noPeerLoc:{ko:'아직 친구가 공유한 위치가 없어요'" in LOC
      and "noPeerHint:{ko:'내 위치를 보내면 친구가 길 안내를 볼 수 있어요'" in LOC)
check('v364-location — 앱 언어를 네이티브(jb_ai_prefs ui_lang_v1)에 저장(syncLangPref) · Nominatim 주소·장소명은 보낸 뒤 조용히(실패해도 카드 동작)',
      'function syncLangPref()' in LOC and "savePref('ui_lang_v1'" in LOC and 'function reverseGeocode(lat, lng, cb)' in LOC
      and 'nominatim.openstreetmap.org/reverse' in LOC and '2600' in LOC)

# ---------- 정적: ch3-messenger / v202 항공 알림 시각 ----------
check('ch3-messenger — type:\'location\' 메시지 지원(mock sendMessage · mHydrate out.location · mPreview 📍 · messageHtml 위치 카드 분기)',
      "if (type === 'location') {" in CH3M and 'msg.location = {' in CH3M and 'out.location = msg.location;' in CH3M
      and "if (msg.type === 'location') return '📍 '" in CH3M and "else if (m.type === 'location' && m.location)" in CH3M
      and 'window.jb364Loc.cardHtml(m, mine, r)' in CH3M)
check('ch3-messenger — 1:1 첨부 시트에 📍 위치 공유(v364LocPick · dm 만) · 친구 프로필 시트에 📍 위치 보기 / 📍 내 위치 보내기(v364LocView/v364LocSend)',
      "data-act=\"v364LocPick\" data-kind=\"location\"" in CH3M and "state.room.type === 'dm'" in CH3M
      and "data-act=\"v364LocView\"" in CH3M and "data-act=\"v364LocSend\"" in CH3M
      and "locView: { ko: '📍 위치 보기'" in CH3M and "locSend: { ko: '📍 내 위치 보내기'" in CH3M
      and "attachLoc: { ko: '📍 위치 공유'" in CH3M)
check('ch3-messenger — 실시간 공유 배너 훅(bannerHtml) · afterRender 훅 · 액션 위임(v364LocPick/View/Send/OpenMap/LiveStop) · 공개 API(sendLocation · refreshRoom · openRoomById · openDmWith)',
      'window.jb364Loc.bannerHtml(r.roomId)' in CH3M and 'window.jb364Loc.afterRender()' in CH3M
      and "if (act === 'v364LocPick')" in CH3M and "if (act === 'v364LocView')" in CH3M and "if (act === 'v364LocSend')" in CH3M
      and "if (act === 'v364LocOpenMap')" in CH3M and "if (act === 'v364LocLiveStop')" in CH3M
      and 'sendLocation: sendLocationAction' in CH3M and 'refreshRoom: function' in CH3M and 'openRoomById: function' in CH3M and 'openDmWith: function' in CH3M)
check('index.html — v202FlightAlertList 가 등록 시 저장된 출발 시각(time)을 함께 넘긴다 (출국·리턴 동일)',
      "time:String(x.time || '')" in html and "['outbound', 'ret'].forEach" in html)
check('기존 기능 보존 — ch3-messenger 친구 탭/검색창 · v361-beechat-id · v363-beechat-add · v347-beechat 원형 유지',
      "t('recommended')" in CH3M and "t('friendsList')" in CH3M and "id=\"v361SearchBox\"" in mod('v361-beechat-id.js')
      and 'window.jb363Add' in mod('v363-beechat-add.js') and 'window.jb347Ch3' in V347B)

# ---------- 정적: Kotlin ⑦ ----------
faw_code = re.sub(r'/\*.*?\*/', '', FAW, flags=re.S)
check('FlightAlertWorker — 출발 3시간 전 상수: PREFS_PRE3H jb_flight_alerts_pre3h · KEY_PRE3H_DONE · NOTIF_ID_PRE3H 17904 · PRE3H_WINDOW_MIN 180.0',
      'PREFS_PRE3H = "jb_flight_alerts_pre3h"' in FAW and 'KEY_PRE3H_DONE = "done"' in FAW
      and 'NOTIF_ID_PRE3H = 17904' in FAW and 'PRE3H_WINDOW_MIN = 180.0' in FAW)
check('FlightAlertWorker — 시각 파싱: 워커 응답 depTime/scheduled/departureLocal → 등록 시 time/depTime/scheduled/departure_at · ISO 8601과 HH:mm 모두(departureEpochMs)',
      'private fun firstTime(' in FAW and 'arrayOf("depTime", "scheduled", "departureLocal", "departure_at", "dep")' in FAW
      and 'private fun firstRowTime(' in FAW and 'arrayOf("time", "depTime", "scheduled", "departure_at", "departureLocal", "dep")' in FAW
      and 'private fun departureEpochMs(date: String, rawTime: String): Long' in FAW
      and "yyyy-MM-dd'T'HH:mmXXX" in FAW and 'yyyy-MM-dd HH:mm' in FAW)
check('FlightAlertWorker — 1회 발송: 출발 180분 이하 ~ 0분 초과 · 항공편+날짜당 딱 1회(done Set) · 출국/리턴 구분 없이 등록된 모든 항공편 대상',
      'private fun notifyPre3hIfDue(' in FAW and 'if (remainMin <= 0.0 || remainMin > PRE3H_WINDOW_MIN) return' in FAW
      and 'val key = flight + "|" + date.trim().take(10)' in FAW and 'if (done.contains(key)) return' in FAW
      and 'putStringSet(KEY_PRE3H_DONE, done)' in FAW
      and 'notifyPre3hIfDue(ctx, row, flight, date, depMs, useTime)' in FAW
      and '"ret"' not in faw_code.split('notifyPre3hIfDue(')[1].split('private fun pre3hLang')[0])
check('FlightAlertWorker — 알림음·채널: 기존 1번 R.raw.flight_alert · CHANNEL_ID jb_flight_alert_cute_v1 재사용 (지연·결항·게이트·회항 4종 채널 그대로)',
      'private fun notifyPre3h(' in FAW and 'R.raw.flight_alert' in FAW and 'NotificationChannel(CHANNEL_ID' in FAW
      and 'const val CHANNEL_ID = "jb_flight_alert_cute_v1"' in FAW
      and 'const val CHANNEL_CANCEL = "jb_flight_alert_cancel_v286"' in FAW and 'const val CHANNEL_DELAY = "jb_flight_alert_delay_v286"' in FAW
      and 'const val CHANNEL_GATE = "jb_flight_alert_gate_v286"' in FAW and 'const val CHANNEL_DIVERT = "jb_flight_alert_divert_v286"' in FAW
      and 'private fun notifyFlight(' in FAW and 'R.raw.flight_delayed_chime' in FAW)
check('FlightAlertWorker — 문구 7개 국어: 비행기 출발 3시간 전입니다! · {편명} ({출발} → {도착}) · 수속·출국심사 준비하세요. (+ 출발 시각) · ko/en/ja/zh/th/vi/es',
      '✈️ 비행기 출발 3시간 전입니다!' in FAW and '수속·출국심사 준비하세요.' in FAW and 'private fun pre3hTitle(lang: String)' in FAW
      and 'Your flight departs in 3 hours!' in FAW and '飛行機の出発まで3時間です' in FAW and '飞机起飞还有3小时' in FAW
      and 'เที่ยวบินจะออกในอีก 3 ชั่วโมง' in FAW and 'Chuyến bay khởi hành sau 3 giờ' in FAW and 'Tu vuelo sale en 3 horas' in FAW
      and 'private fun pre3hLang(ctx: Context)' in FAW and 'ui_lang_v1' in FAW)
check('FlightAlertWorker — 기존 지연·결항·게이트·회항 로직 유지(doWork okRes 처리 · sig 비교 · notifyFlight · firstTime 로직과 분리)',
      'val okRes = res != null && res.optBoolean("ok", false)' in FAW and 'if (old == sig) continue' in FAW
      and 'if (old.isNotEmpty()) {' in FAW and 'notifyFlight(ctx, flight, cancelled, diverted, dep, arr, depGate, depTerm)' in FAW)
check('BeeChatNotifications — 소리 채널 beechat_sound_v2 (구 beechat_sound 는 더 이상 쓰지 않고 deleteNotificationChannel) · R.raw.beechat_notif 연결 유지',
      'const val CH_SOUND = "beechat_sound_v2"' in BCN and 'const val CH_SOUND_LEGACY = "beechat_sound"' in BCN
      and 'deleteNotificationChannel(CH_SOUND_LEGACY)' in BCN and 'R.raw.beechat_notif' in BCN
      and 'setSound(soundUri(ctx), audioAttr)' in BCN)
check('BeeChatNotifications — CH_VIBRATE·CH_SILENT·mode()/setMode()/channelIdFor() 그대로 유지',
      'const val CH_VIBRATE = "beechat_vibrate"' in BCN and 'const val CH_SILENT = "beechat_silent"' in BCN
      and 'fun mode(ctx: Context): String' in BCN and 'fun setMode(ctx: Context, mode: String): String' in BCN
      and 'fun channelIdFor(mode: String): String' in BCN and 'MODE_VIBRATE -> CH_VIBRATE' in BCN and 'MODE_SILENT -> CH_SILENT' in BCN)
check('알림 리소스 존재 — res/raw/flight_alert.mp3 · beechat_notif.mp3', os.path.exists(os.path.join(ANDROID, 'app', 'src', 'main', 'res', 'raw', 'flight_alert.mp3'))
      and os.path.exists(os.path.join(ANDROID, 'app', 'src', 'main', 'res', 'raw', 'beechat_notif.mp3')))

# ======================================================================
print('\n[② Playwright 390 · 실브라우저 검증 — 위치 공유 진입 · 1탭 핀 · 실시간 공유 · 미니 지도 · 권한 거부]')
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
    GEO_OK = """() => { Object.defineProperty(navigator, 'geolocation', { configurable: true, value: { getCurrentPosition: function(s, e){ setTimeout(function(){ s({ coords: { latitude: 35.8714, longitude: 128.6014 } }); }, 40); } } }); }"""
    GEO_DENIED = """() => { Object.defineProperty(navigator, 'geolocation', { configurable: true, value: { getCurrentPosition: function(s, e){ setTimeout(function(){ e({ code: 1, message: 'denied' }); }, 40); } } }); }"""
    GEO_ERR = """() => { Object.defineProperty(navigator, 'geolocation', { configurable: true, value: { getCurrentPosition: function(s, e){ setTimeout(function(){ e({ code: 3, message: 'timeout' }); }, 40); } } }); }"""

    with sync_playwright() as p:
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
        browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None)

        def fresh(w=390, lang='ko', theme='dark', pre_extra='', wait=2800):
            cfg = {'osrm': [], 'nom': 0, 'tiles': 0}
            ctx = browser.new_context(viewport={'width': w, 'height': 800}, timezone_id='Asia/Seoul')
            OSRM_BODY = {"code": "Ok", "routes": [{"distance": 421.0, "duration": 320.0,
                        "geometry": {"type": "LineString", "coordinates": [[128.6014, 35.8714], [128.6026, 35.8726], [128.6040, 35.8740]]}}]}

            def handler(route):
                u = route.request.url
                if 'router.project-osrm.org' in u:
                    cfg['osrm'].append(u)
                    route.fulfill(status=200, content_type='application/json', body=json.dumps(OSRM_BODY))
                elif 'nominatim.openstreetmap.org' in u:
                    cfg['nom'] += 1
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({"name": "수성못", "display_name": "수성못, 두산동, 수성구, 대구, 대한민국"}))
                elif 'tile.openstreetmap.org' in u:
                    cfg['tiles'] += 1
                    route.fulfill(status=404, content_type='text/plain', body='no tile')
                elif 'june-bee-ai.junseongwon544.workers.dev' in u:
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'items': [], 'users': [], 'counts': {'requests': 0, 'unread': 0}}))
                else:
                    route.fulfill(status=404, content_type='text/plain', body='blocked')

            ctx.route(re.compile(r'^https?://'), handler)
            pg = ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
            pg.add_init_script(BRIDGE)
            pre = "localStorage.setItem('ui_lang_v1','%s');localStorage.setItem('theme_v1','%s');" % (lang, theme)
            pre += ("localStorage.setItem('jb318_tier','pro');"
                    "localStorage.setItem('jb271_tr_manual_done','1'); localStorage.setItem('jb271_asst_manual_done','1');"
                    "localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3');"
                    "localStorage.setItem('ai_onboard_done_v1','1'); localStorage.setItem('ai_onboard_shown_at', String(Date.now()));"
                    "var __d=new Date(); var __t=__d.getFullYear()+'-'+('0'+(__d.getMonth()+1)).slice(-2)+'-'+('0'+__d.getDate()).slice(-2);"
                    "localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t, day:__t, n:1, last:Date.now()}));"
                    "localStorage.setItem('jb355_deals_pop_v1',__t); localStorage.setItem('jb355_deals_bar_v1',__t);")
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
            return ctx, pg, errs, cfg

        def open_friends(pg):
            pg.evaluate("() => { try{ window.jbOpenMessenger({tab:'friends'}); }catch(e){} }")
            pg.wait_for_timeout(1400)

        def open_room(pg, rid='dm_me_u_yuki'):
            pg.evaluate("(rid) => { window.JB_CH3_MESSENGER.openRoomById(rid); }", rid)
            pg.wait_for_timeout(800)

        def toast_text(pg):
            return pg.evaluate("() => { var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; }")

        # ============================================================
        # A. ① 진입 — 1:1 채팅방 + → 📍 위치 공유 · 친구 탭 프로필 시트
        # ============================================================
        ctx, pg, errs, cfg = fresh(pre_extra="localStorage.setItem('jb_ch3_mock_v1','1');")
        A0 = json.loads(pg.evaluate("() => JSON.stringify({ mod: !!(window.jb364Loc && window.jb364Loc.version), ver: window.jb364Loc ? window.jb364Loc.version : 0, reroute: window.jb364Loc ? window.jb364Loc.REROUTE_METERS : 0, poll: window.jb364Loc ? window.jb364Loc.POLL_MS : 0 })"))
        check('A0 로드 — jb364Loc(v364) · REROUTE_METERS 40(30~50m) · POLL_MS 20000(10~30초)',
              A0['mod'] and A0['ver'] == 373 and 30 <= A0['reroute'] <= 50 and 10000 <= A0['poll'] <= 30000, A0)
        open_friends(pg)
        open_room(pg)
        pg.evaluate("() => { var b=document.querySelector('#ch3App .ch3-plus'); if(b) b.click(); }")
        pg.wait_for_timeout(350)
        A1 = json.loads(pg.evaluate("""() => JSON.stringify({
          btns: Array.from(document.querySelectorAll('#ch3App .ch3-sheet .ch3-sheetbtn')).map(function(b){ return b.textContent.replace(/\\s+/g,' ').trim(); }),
          locBtn: !!document.querySelector('#ch3App [data-act="v364LocPick"][data-kind="location"]'),
          locationBtnTxt: (document.querySelector('#ch3App [data-act="v364LocPick"]')||{}).textContent || ''
        })"""))
        check('A1 1:1 채팅방 + → 첨부 시트에 기존 3개(사진·파일·연락처) 그대로 + 📍 위치 공유 버튼',
              len(A1['btns']) == 6 and '📍 위치 공유' in A1['btns'] and A1['btns'][0] == '사진 보내기' and A1['btns'][1] == '파일 보내기'
              and A1['btns'][2] == '내 연락처 보내기' and A1['btns'][3].startswith('🪪 내 명함 보내기') and A1['btns'][4].startswith('🪪 명함 지갑에서 보내기')
              and A1['locBtn'] and A1['locationBtnTxt'].strip() == '📍 위치 공유', A1['btns'])
        pg.evaluate("() => { document.querySelector('#ch3App [data-act=\"v364LocPick\"]').click(); }")
        pg.wait_for_timeout(450)
        A2 = json.loads(pg.evaluate("""() => {
          var m = document.getElementById('v364Loc');
          return JSON.stringify({ open: !!(m && !m.hidden), role: m ? m.getAttribute('role') : '', title: (document.getElementById('v364LocTitle')||{}).textContent || '',
            send: (document.getElementById('v364SendNow')||{}).textContent || '',
            opts: ['v364Live15','v364Live60','v364LiveDay'].map(function(id){ var e=document.getElementById(id); return e ? e.textContent.trim() : 'MISSING'; }),
            sub: (m ? m.querySelector('.v364s-sub') : null) ? m.querySelector('.v364s-sub').textContent : '',
            priv: (m ? m.querySelector('.v364s-priv') : null) ? m.querySelector('.v364s-priv').textContent : '',
            sheetGone: !document.querySelector('#ch3App .ch3-sheet'),
            live: !window.jb364Loc.liveState(), banner: !document.getElementById('v364LiveBanner')
          }); }"""))
        check('A2 + → 📍 위치 공유 클릭 → 공유 시트 열림(role=dialog) · 제목 "📍 위치 공유" · [📍 지금 내 위치 보내기] · 기본 OFF(배너·공유 상태 없음)',
              A2['open'] and A2['role'] == 'dialog' and A2['title'] == '📍 위치 공유' and A2['send'] == '📍 지금 내 위치 보내기'
              and A2['opts'] == ['15분', '1시간', '오늘 하루'] and A2['live'] and A2['banner'] and A2['sheetGone']
              and '위치' in A2['sub'] and '자동' in A2['priv'], A2['opts'])
        check('A2b 권한 문구 — 위치는 버튼을 눌렀을 때만 가져와요 · 실시간 공유는 시간이 지나면 자동으로 꺼져요', '버튼을 눌렀을 때만' in A2['priv'] and '자동으로' in A2['priv'], A2['priv'])
        pg.screenshot(path=os.path.join(SHOTS, 'v364_390_dark_sheet.png'))
        pg.evaluate("() => { document.getElementById('v364LocClose').click(); }")
        pg.wait_for_timeout(250)
        A3 = pg.evaluate("() => { var m=document.getElementById('v364Loc'); return !m || m.hidden; }")
        check('A3 ✕ 닫기 → 공유 시트 닫힘', A3 is True)

        # 단체방에는 위치 공유 버튼 없음 (1:1 전용)
        pg.evaluate("() => { window.JB_CH3_MESSENGER.getState().view='tabs'; window.JB_CH3_MESSENGER.getState().roomId=null; window.JB_CH3_MESSENGER.render(); }")
        pg.wait_for_timeout(300)
        open_room(pg, 'rm_bkk')
        pg.evaluate("() => { var b=document.querySelector('#ch3App .ch3-plus'); if(b) b.click(); }")
        pg.wait_for_timeout(300)
        A4 = pg.evaluate("() => ({ pick: !!document.querySelector('#ch3App [data-act=\"v364LocPick\"]'), n: document.querySelectorAll('#ch3App .ch3-sheet .ch3-sheetbtn').length })")
        check('A4 단체방 + 에는 📍 위치 공유 없음 (1:1 전용) — 기존 첨부 3개 + v373 명함 2개', A4['pick'] is False and A4['n'] == 5, A4)
        pg.evaluate("() => { window.JB_CH3_MESSENGER.closeSheet(); window.JB_CH3_MESSENGER.getState().view='tabs'; window.JB_CH3_MESSENGER.getState().tab='friends'; window.JB_CH3_MESSENGER.getState().roomId=null; window.JB_CH3_MESSENGER.render(); }")
        pg.wait_for_timeout(500)
        pg.evaluate("() => { var r=document.querySelector('#ch3Main [data-act=\"openProfileCard\"][data-uid=\"u_yuki\"]'); if(r) r.click(); }")
        pg.wait_for_timeout(450)
        A5 = json.loads(pg.evaluate("""() => JSON.stringify({
          btns: Array.from(document.querySelectorAll('#ch3App .ch3-sheet .ch3-sheetbtn')).map(function(b){ return b.textContent.replace(/\\s+/g,' ').trim(); }),
          view: !!document.querySelector('#ch3App .ch3-sheet [data-act="v364LocView"][data-uid="u_yuki"]'),
          send: !!document.querySelector('#ch3App .ch3-sheet [data-act="v364LocSend"][data-uid="u_yuki"]')
        })"""))
        check('A5 친구 목록에서 친구(u_yuki) 탭 → 프로필 시트에 📍 위치 보기 · 📍 내 위치 보내기 추가 (기존 1:1 채팅·통화·연락처 유지)',
              A5['view'] and A5['send'] and '📍 위치 보기' in A5['btns'] and '📍 내 위치 보내기' in A5['btns']
              and '1:1 채팅' in A5['btns'] and '일반 통화(무료)' in A5['btns'] and '내 연락처 보내기' in A5['btns'], A5['btns'])
        pg.screenshot(path=os.path.join(SHOTS, 'v364_390_dark_profile_sheet.png'))
        # 내 위치 보내기 → DM 열리고 공유 시트 열림
        pg.evaluate("() => { document.querySelector('#ch3App .ch3-sheet [data-act=\"v364LocSend\"]').click(); }")
        pg.wait_for_timeout(1100)
        A6 = json.loads(pg.evaluate("() => JSON.stringify({ room: window.JB_CH3_MESSENGER.getState().roomId, sheet: !!(document.getElementById('v364Loc') && !document.getElementById('v364Loc').hidden) })"))
        check('A6 프로필 시트 📍 내 위치 보내기 → 1:1 방(dm_me_u_yuki) 열리고 위치 공유 시트 자동 열림', A6['room'] == 'dm_me_u_yuki' and A6['sheet'], A6)
        pg.evaluate("() => { document.getElementById('v364LocClose').click(); }")
        pg.wait_for_timeout(200)
        # 위치 보기 (아직 친구 위치 없음) → 방 열고 미니 지도 + 안내
        pg.evaluate("() => { window.JB_CH3_MESSENGER.getState().view='tabs'; window.JB_CH3_MESSENGER.getState().tab='friends'; window.JB_CH3_MESSENGER.getState().roomId=null; window.JB_CH3_MESSENGER.render(); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { var r=document.querySelector('#ch3Main [data-act=\"openProfileCard\"][data-uid=\"u_yuki\"]'); if(r) r.click(); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { document.querySelector('#ch3App .ch3-sheet [data-act=\"v364LocView\"]').click(); }")
        pg.wait_for_timeout(900)
        A7 = json.loads(pg.evaluate("() => JSON.stringify({ room: window.JB_CH3_MESSENGER.getState().roomId, map: !!(document.getElementById('v364Map') && !document.getElementById('v364Map').hidden), info: (document.getElementById('v364MapInfo')||{}).textContent || '' })"))
        check('A7 프로필 시트 📍 위치 보기 → DM 열고 미니 지도 · 친구 위치 없으면 "아직 친구가 공유한 위치가 없어요" 안내',
              A7['room'] == 'dm_me_u_yuki' and A7['map'] and '아직 친구가 공유한 위치가 없어요' in A7['info'], A7)
        pg.evaluate("() => { window.jb364Loc.closeMap(); }")
        check('A8 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ============================================================
        # B. ② 1탭 내 위치 보내기 → 위치 카드 + 구글 지도 링크
        # ============================================================
        ctx, pg, errs, cfg = fresh(pre_extra="localStorage.setItem('jb_ch3_mock_v1','1');")
        open_friends(pg)
        open_room(pg)
        pg.evaluate(GEO_OK)
        before_n = pg.evaluate("() => window.JB_CH3_MESSENGER.getState().messages.length")
        pg.evaluate("() => { document.querySelector('#ch3App .ch3-plus').click(); }")
        pg.wait_for_timeout(250)
        pg.evaluate("() => { document.querySelector('#ch3App [data-act=\"v364LocPick\"]').click(); }")
        pg.wait_for_timeout(350)
        pg.evaluate("() => { document.getElementById('v364SendNow').click(); }")
        pg.wait_for_timeout(1000)
        B0 = json.loads(pg.evaluate("""() => {
          var st = window.JB_CH3_MESSENGER.getState();
          var msg = st.messages[st.messages.length - 1] || {};
          var msgs = document.querySelectorAll('#ch3Msgs .ch3-msg');
          var last = msgs[msgs.length - 1];
          var card = last ? last.querySelector('.v364-loccard') : null;
          var link = last ? last.querySelector('.v364-loclink') : null;
          var ls = localStorage.getItem('jb_ch3_mock_v1') || '';
          return JSON.stringify({ nBefore: %d, n: st.messages.length, type: msg.type, loc: msg.location || null,
            card: !!card, lat: card ? card.getAttribute('data-lat') : '', coord: card ? (card.querySelector('.v364-loccoord')||{}).textContent : '',
            linkHref: link ? link.getAttribute('href') : '', linkTxt: link ? link.textContent : '', linkTarget: link ? link.getAttribute('target') : '',
            mapBtn: card ? (card.querySelector('.v364-locminibtn')||{}).textContent : '',
            title: card ? (card.querySelector('.v364-lochead b')||{}).textContent : '',
            addr: card ? (card.querySelector('.v364-locaddr')||{}).textContent : '',
            sheetClosed: !document.getElementById('v364Loc') || document.getElementById('v364Loc').hidden,
            lsHasLoc: (function(){ try{ var s = JSON.parse(ls); var r = (s.rooms || []).filter(function(x){ return x.roomId === 'dm_me_u_yuki'; })[0]; var mm = (r && r.messages) || []; var last = mm[mm.length - 1] || {}; return last.type === 'location' && last.location && Math.abs(last.location.lat - 35.8714) < 1e-6; }catch(e){ return false; } })(),
            toast: (function(){ var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; })()
          }); }""" % before_n))
        check('B0 1탭 「지금 내 위치 보내기」 → 메시지 +1 · type "location" · lat 35.8714 / lng 128.6014 · 시트 닫힘 · "위치를 보냈어요"',
              B0['n'] == B0['nBefore'] + 1 and B0['type'] == 'location' and B0['loc'] and abs(B0['loc']['lat'] - 35.8714) < 1e-6 and abs(B0['loc']['lng'] - 128.6014) < 1e-6
              and B0['sheetClosed'] and '위치를 보냈어요' in B0['toast'], (B0['type'], B0['loc'], B0['toast']))
        check('B1 채팅방에 위치 카드 표시 — 좌표 "35.87140, 128.60140" · 장소명/주소(수성못 · 두산동 · 대구) · 카드 data-lat/data-lng',
              B0['card'] and B0['coord'] == '35.87140, 128.60140' and B0['lat'] == '35.8714'
              and '수성못' in B0['title'] and '두산동' in B0['addr'], (B0['title'], B0['addr'], B0['coord']))
        check('B2 위치 카드에 🗺️ 구글 지도에서 길찾기 링크 — https://www.google.com/maps/dir/?api=1&destination=35.8714,128.6014 (새 창) · 📍 지도에서 보기 버튼',
              B0['linkHref'] == 'https://www.google.com/maps/dir/?api=1&destination=35.8714,128.6014&travelmode=driving&dir_action=navigate' and B0['linkTxt'] == '🗺️ 길안내 시작'
              and B0['linkTarget'] == '_blank' and B0['mapBtn'] == '📍 지도에서 보기', (B0['linkHref'], B0['linkTxt']))
        check('B3 위치 메시지가 localStorage(mock) BeeChat 메시지 모델에도 저장됨(jb_ch3_mock_v1) · Nominatim 주소 조회 1회',
              B0['lsHasLoc'] and cfg['nom'] == 1, (B0['lsHasLoc'], cfg['nom']))
        pg.screenshot(path=os.path.join(SHOTS, 'v364_390_dark_card.png'))
        # 저장된 위치 메시지 구조 — mock localStorage jb_ch3_mock_v1 안에 type:'location' · 좌표 보관 (새로고침 뒤 로드되는 저장소)
        B4 = json.loads(pg.evaluate("""() => { try{ var s=JSON.parse(localStorage.getItem('jb_ch3_mock_v1')||'{}'); var r=(s.rooms||[]).filter(function(x){ return x.roomId==='dm_me_u_yuki'; })[0]; var mm=(r&&r.messages)||[]; var last=mm[mm.length-1]||{}; return JSON.stringify({ type:last.type, lat:last.location&&last.location.lat, lng:last.location&&last.location.lng, prev: r?r.lastMessage:(null) }); }catch(e){ return JSON.stringify({ err:String(e) }); } }"""))
        check('B4 mock 저장소(jb_ch3_mock_v1)에 위치 메시지 저장 — type location · lat 35.8714 · lng 128.6014 · lastMessage 도 위치',
              B4['type'] == 'location' and abs(B4['lat'] - 35.8714) < 1e-6 and abs(B4['lng'] - 128.6014) < 1e-6 and B4['prev'] and B4['prev']['type'] == 'location', B4)
        check('B5 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ============================================================
        # C. ③ 실시간 공유 15분/1시간/오늘 하루 · 배너 · 중단 · 만료 자동 종료 · 40m 이동 갱신
        # ============================================================
        ctx, pg, errs, cfg = fresh(pre_extra="localStorage.setItem('jb_ch3_mock_v1','1');")
        open_friends(pg)
        open_room(pg)
        pg.evaluate(GEO_OK)

        def open_sheet(pg):
            pg.evaluate("() => { if(window.jb364Loc && window.jb364Loc.isOpen()) return; var m=document.getElementById('v364Loc'); if(!m || m.hidden){ window.jb364Loc.openSheet(window.JB_CH3_MESSENGER.getState().roomId); } }")
            pg.wait_for_timeout(350)

        def live_info(pg):
            return json.loads(pg.evaluate("""() => {
              var b = document.getElementById('v364LiveBanner'); var l = window.jb364Loc.liveState();
              return JSON.stringify({ banner: !!b, txt: b ? b.innerText.replace(/\\n/g,' ').trim() : '',
                left: (document.getElementById('v364LiveLeft')||{}).textContent || '',
                stopBtn: !!(b && b.querySelector('#v364LiveStop')),
                live: l ? { room: l.roomId, kind: l.kind, leftMs: Math.round(l.until - Date.now()), until: l.until, lastLat: l.lastLat, lastLng: l.lastLng } : null,
                toast: (function(){ var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; })(),
                nLoc: (window.JB_CH3_MESSENGER.getState().messages || []).filter(function(m){ return m.type === 'location'; }).length
              }); }"""))

        open_sheet(pg)
        pg.evaluate("() => { document.getElementById('v364Live15').click(); }")
        pg.wait_for_timeout(1100)
        C0 = live_info(pg)
        check('C0 15분 선택 → 공유 중 배너(📍 실시간 위치 공유 중 · 남은 시간 14:5x · 중단) · live 상태(room · kind 15 · until ≈ 15분) · 실시간 위치 메시지 live:true',
              C0['banner'] and '실시간 위치 공유 중' in C0['txt'] and C0['stopBtn'] and C0['live'] and C0['live']['room'] == 'dm_me_u_yuki'
              and C0['live']['kind'] == '15' and 14 * 60000 < C0['live']['leftMs'] <= 15 * 60000 and re.match(r'^14:5\d$', C0['left'] or '') is not None
              and C0['nLoc'] >= 1, (C0['txt'], C0['left'], C0['live']))
        Cmsg = json.loads(pg.evaluate("() => { var ms=window.JB_CH3_MESSENGER.getState().messages.filter(function(m){return m.type==='location';}); var m=ms[ms.length-1]; return JSON.stringify({ live: m.location.live, until: m.location.until, tag: (function(){ var c=document.querySelector('#ch3Msgs .v364-loccard .v364-loclive'); return c ? c.textContent : ''; })() }); }"))
        check('C1 실시간 위치 카드에 "실시간" 배지 · location.live true · location.until 있음', Cmsg['live'] is True and Cmsg['until'] > 0 and Cmsg['tag'] == '실시간', Cmsg)
        pg.screenshot(path=os.path.join(SHOTS, 'v364_390_dark_live.png'))
        # 시트를 다시 열면 공유 중 상태 + 중단
        open_sheet(pg)
        C2 = json.loads(pg.evaluate("() => JSON.stringify({ status: !!document.getElementById('v364LiveStatus'), txt: (document.getElementById('v364LiveStatus')||{}).textContent || '', stop2: !!document.getElementById('v364LiveStop2') })"))
        check('C2 공유 중에 시트를 다시 열면 "지금 실시간 위치를 공유하고 있어요 · HH:MM까지" 상태 + 중단 버튼(옵션 대신)', C2['status'] and C2['stop2'] and '공유하고 있어요' in C2['txt'] and '까지' in C2['txt'], C2)
        pg.evaluate("() => { document.getElementById('v364LocClose').click(); }")
        pg.wait_for_timeout(200)
        # 중단 → 즉시 OFF
        pg.evaluate("() => { document.getElementById('v364LiveStop').click(); }")
        pg.wait_for_timeout(700)
        C3 = live_info(pg)
        check('C3 배너 중단 클릭 → 즉시 OFF(배너 없음 · live 상태 없음 · 토스트 "실시간 위치 공유를 중단했어요")',
              C3['banner'] is False and C3['live'] is None and '실시간 위치 공유를 중단했어요' in C3['toast'], (C3['banner'], C3['live'], C3['toast']))
        # 1시간
        open_sheet(pg)
        pg.evaluate("() => { document.getElementById('v364Live60').click(); }")
        pg.wait_for_timeout(1000)
        C4 = live_info(pg)
        check('C4 1시간 선택 → live kind 60 · leftMs ≈ 60분(59~60분) · 배너 표시',
              C4['banner'] and C4['live'] and C4['live']['kind'] == '60' and 59 * 60000 < C4['live']['leftMs'] <= 60 * 60000, C4['live'])
        pg.evaluate("() => { window.jb364Loc.stopLive(); }")
        pg.wait_for_timeout(500)
        # 오늘 하루 → 오늘 23:59:59.999 까지
        open_sheet(pg)
        pg.evaluate("() => { document.getElementById('v364LiveDay').click(); }")
        pg.wait_for_timeout(1000)
        C5 = json.loads(pg.evaluate("""() => {
          var l = window.jb364Loc.liveState(); var e = new Date(); e.setHours(23,59,59,999);
          return JSON.stringify({ live: !!l, kind: l && l.kind, diff: l ? Math.abs(l.until - e.getTime()) : -1 });
        }"""))
        check('C5 오늘 하루 선택 → kind "day" · until = 오늘 23:59:59.999 (오차 5초 이내)', C5['live'] and C5['kind'] == 'day' and 0 <= C5['diff'] <= 5000, C5)
        # 실시간 이동 갱신 — 20초 폴링 훅(tick): 40m 이상 움직이면 새 위치 전송
        n_before = pg.evaluate("() => window.JB_CH3_MESSENGER.getState().messages.length")
        pg.evaluate("""() => {
          var l = JSON.parse(localStorage.getItem('jb364_loc_live_v1'));
          l.lastPosAt = Date.now() - 25000;
          localStorage.setItem('jb364_loc_live_v1', JSON.stringify(l));
          Object.defineProperty(navigator, 'geolocation', { configurable: true, value: { getCurrentPosition: function(s, e){ setTimeout(function(){ s({ coords: { latitude: 35.8730, longitude: 128.6014 } }); }, 40); } } });
        }""")
        pg.evaluate("() => window.jb364Loc.tick()")
        pg.wait_for_timeout(1000)
        C6 = pg.evaluate("() => { var st=window.JB_CH3_MESSENGER.getState(); var ms=st.messages.filter(function(m){return m.type==='location';}); var m=ms[ms.length-1]; return { n: st.messages.length, lat: m && m.location ? m.location.lat : 0, live: m && m.location ? m.location.live : false }; }")
        check('C6 20초 폴링 훅(tick) — 40m 이상(약 178m) 이동 시 새 실시간 위치 메시지 전송(live:true · lat 35.8730)',
              C6['n'] == n_before + 1 and abs(C6['lat'] - 35.8730) < 1e-6 and C6['live'] is True, (n_before, C6))
        pg.evaluate("() => window.jb364Loc.stopLive()")
        pg.wait_for_timeout(400)
        # 만료 자동 종료
        pg.evaluate("""() => { localStorage.setItem('jb364_loc_live_v1', JSON.stringify({ roomId:'dm_me_u_yuki', kind:'15', startedAt:Date.now(), until:Date.now() + 900, lastLat:35.8714, lastLng:128.6014, lastPosAt:Date.now() })); window.JB_CH3_MESSENGER.refreshRoom(true); }""")
        pg.wait_for_timeout(350)
        C7a = live_info(pg)
        pg.wait_for_timeout(1600)
        C7b = live_info(pg)
        check('C7 만료 시각이 지나면 자동 종료 — 시작 직후 배너 표시 → 900ms 뒤 배너·live 상태 사라짐 · "실시간 위치 공유가 끝났어요" 안내',
              C7a['banner'] is True and C7a['live'] is not None and C7b['banner'] is False and C7b['live'] is None
              and ('실시간 위치 공유가 끝났어요' in C7b['toast'] or '실시간 위치 공유가 끝났어요' in C7a['toast']), (C7a['banner'], C7b['banner'], C7b['toast']))
        # 1시간·오늘 하루 옵션 버튼이 시트에 존재(이미 A2 확인) + 중단 버튼 1탭
        check('C8 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ============================================================
        # D. ④ 미니 지도 + OSRM 도보 경로 + 재계산 헬퍼(40m) + Google Maps 보조 버튼
        # ============================================================
        ctx, pg, errs, cfg = fresh(pre_extra="localStorage.setItem('jb_ch3_mock_v1','1');")
        open_friends(pg)
        open_room(pg)
        pg.evaluate(GEO_OK)
        # 친구(Yuki)가 보낸 위치 메시지 시뮬레이션
        pg.evaluate("""() => {
          var st = window.JB_CH3_MESSENGER.getState();
          st.messages.push({ id:'m_yloc1', roomId:'dm_me_u_yuki', seq:99, from:'u_yuki', fromName:'Yuki', type:'location', text:'', at: Date.now()-60000,
            location:{ lat:35.8740, lng:128.6040, name:'대구 수성못', live:false, until:0 } });
          window.JB_CH3_MESSENGER.render();
        }""")
        pg.wait_for_timeout(400)
        D0 = json.loads(pg.evaluate("() => { var cs=document.querySelectorAll('#ch3Msgs .v364-loccard'); var c=cs[cs.length-1]; return JSON.stringify({ n: cs.length, txt: c ? c.innerText.replace(/\\n/g,' | ') : '', link: c ? c.querySelector('.v364-loclink').getAttribute('href') : '' }); }"))
        check('D0 친구가 보낸 위치 카드 표시 — "대구 수성못" · 좌표 · 구글 지도 길찾기 링크(destination=35.874,128.604)',
              D0['n'] == 1 and '대구 수성못' in D0['txt'] and '35.87400, 128.60400' in D0['txt']
              and D0['link'] == 'https://www.google.com/maps/dir/?api=1&destination=35.874,128.604&travelmode=driving&dir_action=navigate', D0)
        pg.evaluate("() => { var cs=document.querySelectorAll('.v364-loccard'); cs[cs.length-1].querySelector('.v364-locminibtn').click(); }")
        pg.wait_for_timeout(1400)
        D1 = json.loads(pg.evaluate("""() => {
          var m = document.getElementById('v364Map'); var ms = window.jb364Loc.mapState();
          var cv = document.getElementById('v364MapCanvas');
          var cs = cv ? getComputedStyle(cv) : null;
          var g = document.getElementById('v364MapGoogle');
          return JSON.stringify({ open: !!(m && !m.hidden), title: (document.getElementById('v364MapTitle')||{}).textContent || '',
            info: (document.getElementById('v364MapInfo')||{}).textContent || '',
            mine: ms && ms.mine, peer: ms && ms.peer, status: ms && ms.status,
            routeDist: ms && ms.route ? ms.route.distance : 0, routeDur: ms && ms.route ? ms.route.duration : 0,
            pins: Array.from(document.querySelectorAll('#v364MapCanvas .v364-pin')).map(function(p){ return p.getAttribute('data-v364-pin') + ':' + p.textContent; }),
            poly: document.querySelectorAll('#v364MapCanvas polyline.v364-route-line').length,
            polyPts: (document.querySelector('#v364MapCanvas polyline')||{}).getAttribute ? document.querySelector('#v364MapCanvas polyline').getAttribute('points') : '',
            tiles: Array.from(document.querySelectorAll('#v364MapCanvas .v364-tile')).map(function(i){ return i.getAttribute('src'); }),
            offline: cv ? cv.getAttribute('data-v364-offline') : '', bg: cs ? cs.backgroundImage : '',
            google: g ? g.getAttribute('href') : '', googleTxt: g ? g.textContent : '', googleTarget: g ? g.getAttribute('target') : '',
            refreshBtn: (document.getElementById('v364MapRefresh')||{}).textContent || ''
          }); }"""))
        check('D1 위치 카드 📍 지도에서 보기 → 미니 지도 모달(📍 길 안내) · 내 위치(35.8714) + 친구 위치(35.874) 핀 2개',
              D1['open'] and D1['title'] == '📍 길 안내' and D1['mine'] and abs(D1['mine']['lat'] - 35.8714) < 1e-6
              and D1['peer'] and abs(D1['peer']['lat'] - 35.8740) < 1e-6
              and len(D1['pins']) == 2 and any(p.startswith('me:') for p in D1['pins']) and any(p.startswith('peer:') for p in D1['pins']), (D1['pins'], D1['mine'], D1['peer']))
        u0 = cfg['osrm'][0] if cfg['osrm'] else ''
        check('D2 OSRM 도보 경로 API 호출 1회 — router.project-osrm.org/route/v1/foot/128.6014,35.8714;128.604,35.874?overview=full&geometries=geojson',
              len(cfg['osrm']) == 1 and u0.startswith('https://router.project-osrm.org/route/v1/foot/128.6014,35.8714;128.604,35.874')
              and 'overview=full' in u0 and 'geometries=geojson' in u0, u0)
        check('D3 경로 결과 표시 — "421m · 도보 5분" · 지도 위 경로선(SVG polyline) · status ok',
              D1['status'] == 'ok' and D1['info'] == '421m · 도보 5분' and D1['poly'] == 1 and len((D1['polyPts'] or '').split(' ')) >= 2, (D1['info'], D1['poly']))
        check('D4 OpenStreetMap 타일 <img> 그리드(https://tile.openstreetmap.org/{z}/{x}/{y}.png) · Leaflet/CDN 없음 · 타일 404 여도 깔끔한 그라데이션 오프라인 폴백',
              len(D1['tiles']) >= 1 and all(t.startswith('https://tile.openstreetmap.org/') for t in D1['tiles'])
              and 'linear-gradient' in D1['bg'] and 'L.map(' not in LOC and 'leaflet.js' not in LOC.lower(), (len(D1['tiles']), D1['tiles'][:1]))
        pg.wait_for_timeout(300)
        D4b = json.loads(pg.evaluate("""() => { var cv=document.getElementById('v364MapCanvas'); var vis=Array.from(cv.querySelectorAll('.v364-tile')).filter(function(i){ return i.style.display !== 'none'; }).length; return JSON.stringify({ offline: cv.getAttribute('data-v364-offline'), vis: vis, total: cv.querySelectorAll('.v364-tile').length }); }"""))
        check('D4b 타일 모두 실패(404) → 깨진 이미지 숨김(display none) + data-v364-offline="1" 폴백 표시', D4b['offline'] == '1' and D4b['vis'] == 0 and D4b['total'] >= 1, D4b)
        check('D5 보조 1탭 🗺️ Google Maps 열기 버튼 — destination=35.874,128.604 (친구 위치) · 새 창 · 🔄 다시 계산 버튼',
              D1['googleTxt'] == '🗺️ Google Maps 열기' and D1['google'] == 'https://www.google.com/maps/dir/?api=1&destination=35.874,128.604&travelmode=driving&dir_action=navigate'
              and D1['googleTarget'] == '_blank' and D1['refreshBtn'] == '🔄 다시 계산', (D1['google'], D1['googleTxt']))
        pg.screenshot(path=os.path.join(SHOTS, 'v364_390_dark_map.png'))
        # 재계산 헬퍼 — 20m 이동: 재계산 안 함 / 55m 이동: 재계산
        n0 = len(cfg['osrm'])
        R25 = pg.evaluate("() => { var r = window.jb364Loc.setPeer('dm_me_u_yuki', { lat: 35.87418, lng: 128.6040 }); return r; }")
        pg.wait_for_timeout(500)
        n1 = len(cfg['osrm'])
        d25 = pg.evaluate("() => window.jb364Loc.distanceMeters({ lat:35.8740, lng:128.6040 }, { lat:35.87418, lng:128.6040 })")
        R55 = pg.evaluate("() => { var r = window.jb364Loc.setPeer('dm_me_u_yuki', { lat: 35.87450, lng: 128.6040 }); return r; }")
        pg.wait_for_timeout(800)
        n2 = len(cfg['osrm'])
        d55 = pg.evaluate("() => window.jb364Loc.distanceMeters({ lat:35.8740, lng:128.6040 }, { lat:35.87450, lng:128.6040 })")
        check('D6 거리 헬퍼(haversine) — 약 20m · 약 55m 계산 정확(오차 3m 이내)', abs(d25 - 20.0) < 3 and abs(d55 - 55.6) < 3, (round(d25, 1), round(d55, 1)))
        check('D7 40m 미만(20m) 이동 → 경로 재계산 없음(OSRM 호출 그대로) · 40m 이상(55m) 이동 → 경로 재계산(OSRM +1)',
              R25 is False and n1 == n0 and R55 is True and n2 == n1 + 1, (R25, n0, n1, R55, n2))
        T1 = pg.evaluate("() => { window.jb364Loc._state().peerMock = { lat:35.87600, lng:128.6040 }; var r = window.jb364Loc.tickMap(); return r; }")
        pg.wait_for_timeout(700)
        n3 = len(cfg['osrm'])
        check('D8 20초 폴링 훅(tickMap) — 상대가 멀리(약 222m) 이동하면 재계산 반환 true · OSRM 다시 호출', T1 is True and n3 == n2 + 1, (T1, n2, n3))
        D9 = pg.evaluate("() => { var ms=window.jb364Loc.mapState(); return { status: ms.status, dist: ms.route ? ms.route.distance : 0, info: (document.getElementById('v364MapInfo')||{}).textContent }; }")
        check('D9 재계산 뒤에도 지도 상태 정상(ok · 421m · 도보 5분)', D9['status'] == 'ok' and D9['dist'] == 421.0 and D9['info'] == '421m · 도보 5분', D9)
        # 지도 닫기
        pg.evaluate("() => { document.getElementById('v364MapClose').click(); }")
        pg.wait_for_timeout(300)
        D10 = pg.evaluate("() => ({ hidden: !!document.getElementById('v364Map').hidden, map: window.jb364Loc.mapState() })")
        check('D10 ✕ 닫기 → 미니 지도 닫힘 · map 상태 해제', D10['hidden'] and D10['map'] is None, D10)
        check('D11 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ============================================================
        # E. ⑤ 권한 거부·타임아웃 안내 (깨짐 없음 · 메시지 안 늘어남)
        # ============================================================
        ctx, pg, errs, cfg = fresh(pre_extra="localStorage.setItem('jb_ch3_mock_v1','1');")
        open_friends(pg)
        open_room(pg)
        pg.evaluate(GEO_DENIED)
        n_before = pg.evaluate("() => window.JB_CH3_MESSENGER.getState().messages.length")
        open_sheet(pg)
        pg.evaluate("() => { document.getElementById('v364SendNow').click(); }")
        pg.wait_for_timeout(700)
        E0 = json.loads(pg.evaluate("""() => { var m=document.getElementById('v364Loc'); var note=document.getElementById('v364LocNote');
          return JSON.stringify({ open: !!(m && !m.hidden), note: note ? note.textContent : '', noteHidden: note ? note.hidden : true,
            n: window.JB_CH3_MESSENGER.getState().messages.length,
            toast: (function(){ var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; })(),
            overflow: document.documentElement.scrollWidth > window.innerWidth,
            cardW: m ? Math.round(document.getElementById('v364LocCard').getBoundingClientRect().width) : 0 }); }"""))
        check('E0 위치 권한 거부(code 1) → 시트 유지 · 안내 "위치 권한이 필요해요 · 기기 설정에서 위치 권한을 허용해 주세요" · 토스트 · 기본 좌표로 보내지 않음(메시지 불변)',
              E0['open'] and not E0['noteHidden'] and '위치 권한이 필요해요' in E0['note'] and '허용해 주세요' in E0['note']
              and E0['n'] == n_before and '위치 권한이 필요해요' in E0['toast'] and not E0['overflow'] and E0['cardW'] <= 390, E0)
        pg.screenshot(path=os.path.join(SHOTS, 'v364_390_dark_denied.png'))
        # 타임아웃(code 3)
        pg.evaluate(GEO_ERR)
        pg.evaluate("() => { document.getElementById('v364SendNow').click(); }")
        pg.wait_for_timeout(700)
        E1 = json.loads(pg.evaluate("() => JSON.stringify({ note: (document.getElementById('v364LocNote')||{}).textContent || '', n: window.JB_CH3_MESSENGER.getState().messages.length })"))
        check('E1 위치 타임아웃(code 3) → 안내 "위치를 찾지 못했어요 · 밖이나 창가에서 다시 시도해 주세요" · 메시지 불변',
              '위치를 찾지 못했어요' in E1['note'] and '다시 시도' in E1['note'] and E1['n'] == n_before, E1)
        # 위치 기능 아예 없음
        pg.evaluate("() => { Object.defineProperty(navigator, 'geolocation', { configurable: true, value: undefined }); }")
        pg.evaluate("() => { document.getElementById('v364SendNow').click(); }")
        pg.wait_for_timeout(700)
        E2 = json.loads(pg.evaluate("() => JSON.stringify({ note: (document.getElementById('v364LocNote')||{}).textContent || '', n: window.JB_CH3_MESSENGER.getState().messages.length })"))
        check('E2 이 기기에서 위치 기능 없음 → 안내 "이 기기에서는 위치 기능을 쓸 수 없어요" · 메시지 불변', '이 기기에서는 위치 기능을 쓸 수 없어요' in E2['note'] and E2['n'] == n_before, E2)
        # 거부 상태에서 실시간 공유 시도도 안내만 (상태 안 시작)
        pg.evaluate(GEO_DENIED)
        pg.evaluate("() => { var e=document.getElementById('v364Live15'); if(e) e.click(); }")
        pg.wait_for_timeout(700)
        E3 = pg.evaluate("() => ({ live: !!window.jb364Loc.liveState(), banner: !!document.getElementById('v364LiveBanner') })")
        check('E3 권한 거부 상태에서 15분 눌러도 공유 시작 안 됨 (live 상태·배너 없음)', E3['live'] is False and E3['banner'] is False, E3)
        check('E4 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ============================================================
        # F. ⑥ 다크/라이트 · 390/360 겹침·잘림 0 + 스크린샷
        # ============================================================
        for w, theme in [(390, 'dark'), (390, 'light'), (360, 'light')]:
            tag = '%d_%s' % (w, theme)
            ctx, pg, errs, cfg = fresh(w=w, theme=theme, pre_extra="localStorage.setItem('jb_ch3_mock_v1','1');")
            open_friends(pg)
            open_room(pg)
            pg.evaluate(GEO_OK)
            open_sheet(pg)
            F0 = json.loads(pg.evaluate("""() => {
              function R(id){ var e=document.getElementById(id); if(!e) return null; var r=e.getBoundingClientRect();
                return { l:Math.round(r.left), r:Math.round(r.right), t:Math.round(r.top), b:Math.round(r.bottom), w:Math.round(r.width), h:Math.round(r.height), clip:e.scrollWidth > e.clientWidth + 1 }; }
              var card = document.getElementById('v364LocCard'); var cr = card.getBoundingClientRect();
              var els = {}; ['v364SendNow','v364Live15','v364Live60','v364LiveDay','v364LocTitle'].forEach(function(k){ els[k]=R(k); });
              var cs = card ? getComputedStyle(card) : null;
              return JSON.stringify({ open: !!(document.getElementById('v364Loc') && !document.getElementById('v364Loc').hidden), card:{l:Math.round(cr.left),r:Math.round(cr.right),t:Math.round(cr.top),b:Math.round(cr.bottom)},
                els: els, bg: cs ? cs.backgroundColor : '', overflow: document.documentElement.scrollWidth > window.innerWidth,
                docW: document.documentElement.scrollWidth, winW: window.innerWidth });
            }"""))
            ok_sheet = (F0['open'] and F0['card']['l'] >= 0 and F0['card']['r'] <= w and not F0['overflow']
                        and all(F0['els'][k] and F0['els'][k]['l'] >= 0 and F0['els'][k]['r'] <= w and not F0['els'][k]['clip'] for k in ['v364SendNow', 'v364Live15', 'v364Live60', 'v364LiveDay']))
            check('F[%s] 공유 시트 — 화면 안 · 넘침 0 · 버튼 3개·보내기 잘림 0' % tag, ok_sheet, F0['els'])
            pg.screenshot(path=os.path.join(SHOTS, 'v364_%s_sheet.png' % tag))
            # 1탭 보내기 → 카드 + 배너
            pg.evaluate("() => { document.getElementById('v364SendNow').click(); }")
            pg.wait_for_timeout(1000)
            # 친구 위치 주입 후 지도 열기
            pg.evaluate("""() => { var st=window.JB_CH3_MESSENGER.getState(); st.messages.push({ id:'m_yloc1', roomId:'dm_me_u_yuki', seq:99, from:'u_yuki', fromName:'Yuki', type:'location', text:'', at: Date.now()-60000, location:{ lat:35.8740, lng:128.6040, name:'대구 수성못', live:false, until:0 } }); window.JB_CH3_MESSENGER.render(); }""")
            pg.wait_for_timeout(400)
            pg.evaluate("() => { var cs=document.querySelectorAll('.v364-loccard'); cs[cs.length-1].querySelector('.v364-locminibtn').click(); }")
            pg.wait_for_timeout(1300)
            F1 = json.loads(pg.evaluate("""() => {
              var card = document.getElementById('v364MapCard'); var cr = card ? card.getBoundingClientRect() : null;
              function R(id){ var e=document.getElementById(id); if(!e) return null; var r=e.getBoundingClientRect(); return { l:Math.round(r.left), r:Math.round(r.right), b:Math.round(r.bottom), clip:e.scrollWidth > e.clientWidth + 1 }; }
              var els={}; ['v364MapCanvas','v364MapInfo','v364MapGoogle','v364MapRefresh'].forEach(function(k){ els[k]=R(k); });
              return JSON.stringify({ open: !!(document.getElementById('v364Map') && !document.getElementById('v364Map').hidden), card: cr ? {l:Math.round(cr.left), r:Math.round(cr.right), t:Math.round(cr.top), b:Math.round(cr.bottom)} : null,
                els: els, overflow: document.documentElement.scrollWidth > window.innerWidth, info: (document.getElementById('v364MapInfo')||{}).textContent || '' });
            }"""))
            ok_map = (F1['open'] and F1['card']['l'] >= 0 and F1['card']['r'] <= w and not F1['overflow']
                      and all(F1['els'][k] and F1['els'][k]['l'] >= 0 and F1['els'][k]['r'] <= w for k in ['v364MapCanvas', 'v364MapInfo', 'v364MapGoogle', 'v364MapRefresh'])
                      and F1['info'] == '421m · 도보 5분')
            check('F[%s] 미니 지도 — 화면 안 · 넘침 0 · Google Maps 버튼/다시 계산·지도·경로 문구 정상' % tag, ok_map, F1['els'])
            pg.screenshot(path=os.path.join(SHOTS, 'v364_%s_map.png' % tag))
            pg.evaluate("() => { window.jb364Loc.closeMap(); }")
            pg.wait_for_timeout(250)
            # 실시간 배너 (15분) — 헤더와 겹치지 않음
            open_sheet(pg)
            pg.evaluate("() => { document.getElementById('v364Live15').click(); }")
            pg.wait_for_timeout(1000)
            F2 = json.loads(pg.evaluate("""() => {
              var b=document.getElementById('v364LiveBanner'); var h=document.querySelector('#ch3App .ch3-roomhead'); var c=document.getElementById('ch3Msgs');
              if(!b) return JSON.stringify({ banner:false });
              var br=b.getBoundingClientRect(), hr=h?h.getBoundingClientRect():null, cr=c?c.getBoundingClientRect():null;
              return JSON.stringify({ banner:true, l:Math.round(br.left), r:Math.round(br.right), t:Math.round(br.top), b:Math.round(br.bottom),
                headB: hr ? Math.round(hr.bottom) : 0, msgsT: cr ? Math.round(cr.top) : 0,
                stop: !!document.getElementById('v364LiveStop'), stopClip: (function(){ var s=document.getElementById('v364LiveStop'); return s ? s.scrollWidth > s.clientWidth + 1 : true; })(),
                overflow: document.documentElement.scrollWidth > window.innerWidth,
                txt: b.innerText.replace(/\\n/g,' ').trim() });
            }"""))
            check('F[%s] 실시간 배너 — 헤더 아래·메시지 위(겹침 0) · 화면 안 · 넘침 0 · 중단 버튼 잘림 0' % tag,
                  F2['banner'] and F2['l'] >= 0 and F2['r'] <= w and F2['t'] >= F2['headB'] - 1 and F2['b'] <= F2['msgsT'] + 1 and not F2['overflow'] and F2['stop'] and not F2['stopClip'], F2)
            if theme == 'dark':
                pg.screenshot(path=os.path.join(SHOTS, 'v364_%s_live.png' % tag))
            pg.evaluate("() => { window.jb364Loc.stopLive(); }")
            pg.wait_for_timeout(400)
            check('F[%s] pageerror 0' % tag, len(errs) == 0, errs[:2])
            ctx.close()

        # ============================================================
        # G. ⑧ 7개 국어 — 비한국어 한글 0 · 버전 1.0.165
        # ============================================================
        for lang in LANGS:
            ctx, pg, errs, cfg = fresh(lang=lang, pre_extra="localStorage.setItem('jb_ch3_mock_v1','1');")
            open_friends(pg)
            open_room(pg)
            pg.evaluate(GEO_OK)
            open_sheet(pg)
            G0 = json.loads(pg.evaluate("""() => JSON.stringify({
              ver: (document.querySelector('.footver')||{}).textContent || '', locVer: window.jb364Loc ? window.jb364Loc.version : 0,
              sheetTxt: (document.getElementById('v364Loc')||{}).textContent || '',
              title: (document.getElementById('v364LocTitle')||{}).textContent || '',
              opts: ['v364Live15','v364Live60','v364LiveDay'].map(function(id){ var e=document.getElementById(id); return e ? e.textContent.trim() : ''; })
            })"""))
            if lang == 'ko':
                check('G[ko] 한국어 — 제목 "📍 위치 공유" · 옵션 [15분, 1시간, 오늘 하루] · 푸터 버전 1.0.173 · jb364Loc.version 369',
                      G0['title'] == '📍 위치 공유' and G0['opts'] == ['15분', '1시간', '오늘 하루'] and 'June bee Version 1.0.173' in G0['ver'] and G0['locVer'] == 373,
                      (G0['title'], G0['opts'], G0['ver']))
            else:
                check('G[%s] 공유 시트 전체 문구에 한글 0 · 제목·옵션 번역됨' % lang,
                      not HANGUL.search(G0['sheetTxt']) and G0['title'] != '📍 위치 공유' and G0['title'] != '' and G0['opts'] != ['15분', '1시간', '오늘 하루'], G0['title'])
            # 1탭 보내기 → 위치 카드(비한국어 한글 0: 장소명은 mock 응답 '수성못'이 한국어라 이름만 빼고 검사)
            pg.evaluate("() => { document.getElementById('v364SendNow').click(); }")
            pg.wait_for_timeout(900)
            G1 = pg.evaluate("""() => { var c=document.querySelector('#ch3Msgs .v364-loccard'); if(!c) return ''; var t=c.innerText.replace(/수성못/g,'').replace(/두산동|수성구|대구|대한민국/g,''); return JSON.stringify({ txt: t, link: c.querySelector('.v364-loclink').textContent, btn: c.querySelector('.v364-locminibtn').textContent }); }""")
            G1 = json.loads(G1) if G1 else {'txt': '', 'link': '', 'btn': ''}
            if lang != 'ko':
                check('G[%s] 위치 카드 버튼 문구(📍 지도에서 보기 · 🗺️ 구글 지도에서 길찾기) 한글 0' % lang,
                      not HANGUL.search(G1['txt']) and G1['btn'] != '' and G1['link'] != '', (G1['btn'], G1['link']))
            # 친구 위치 주입 → 지도 열기 → 비한국어 지도 문구 한글 0
            pg.evaluate("""() => { var st=window.JB_CH3_MESSENGER.getState(); st.messages.push({ id:'m_yloc1', roomId:'dm_me_u_yuki', seq:99, from:'u_yuki', fromName:'Yuki', type:'location', text:'', at: Date.now()-60000, location:{ lat:35.8740, lng:128.6040, name:'', live:false, until:0 } }); window.JB_CH3_MESSENGER.render(); }""")
            pg.wait_for_timeout(350)
            pg.evaluate("() => { var cs=document.querySelectorAll('.v364-loccard'); cs[cs.length-1].querySelector('.v364-locminibtn').click(); }")
            pg.wait_for_timeout(1200)
            G2 = json.loads(pg.evaluate("() => JSON.stringify({ title: (document.getElementById('v364MapTitle')||{}).textContent || '', info: (document.getElementById('v364MapInfo')||{}).textContent || '', g: (document.getElementById('v364MapGoogle')||{}).textContent || '', r: (document.getElementById('v364MapRefresh')||{}).textContent || '', pins: Array.from(document.querySelectorAll('#v364MapCanvas .v364-pin')).map(function(p){ return p.textContent; }).join(' ') })"))
            if lang != 'ko':
                allm = G2['title'] + ' ' + G2['info'] + ' ' + G2['g'] + ' ' + G2['r'] + ' ' + G2['pins']
                check('G[%s] 미니 지도 문구(제목·거리·Google Maps·다시 계산·핀) 한글 0' % lang, not HANGUL.search(allm), allm[:120])
            if lang in ('en', 'ja'):
                pg.screenshot(path=os.path.join(SHOTS, 'v364_390_dark_map_%s.png' % lang))
            pg.evaluate("() => { window.jb364Loc.closeMap(); }")
            pg.wait_for_timeout(200)
            pg.evaluate("() => { window.jb364Loc.openSheet('dm_me_u_yuki'); }")
            pg.wait_for_timeout(300)
            if lang in ('en', 'ja'):
                pg.screenshot(path=os.path.join(SHOTS, 'v364_390_dark_sheet_%s.png' % lang))
            check('G[%s] pageerror 0' % lang, len(errs) == 0, errs[:2])
            ctx.close()

        browser.close()
except Exception as exc:  # noqa: BLE001
    import traceback
    traceback.print_exc()
    check('Playwright 섹션 실행', False, str(exc)[:300])

# ======================================================================
print('\n=== v364 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
print('SHOTS:', SHOTS)
if fails:
    print('FAIL 목록:', ', '.join(fails))
sys.exit(1 if fails else 0)
