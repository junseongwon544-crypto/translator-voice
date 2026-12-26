#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v360 검사 — June bee v361 (1.0.165 / versionCode 361)
  ① 🔥 뚝 떨어진 항공권 카드 — -39% 배지 · 평균가 · 출발/도착 시각(+1) · 소요 시간 · 항공사·편명 · 할인율순/가격순 · 20% 필터 · 빈 상태+새로고침
     · 요청에 locale=<앱 언어> (currency 자동 매핑) · 통화별 표기/기록 분리
  ② ✈️ 노선 상세 시트 — 헤더 `부산 ⇄ 푸꾸옥` · 날짜 칩 가로 스크롤(최저가) · 편 카드(시각/소요/직항·경유/항공사·편명/기간/-39%·평균가/가격)
     · 예약하기 → aviasales 링크(locale·currency) · 닫기(✕·바깥·Escape) · 390/360 다크·라이트
  ③ 🔔 가격 알림 모달 — 목표가 슬라이더(최저~평균 · 기본 현재 최저가 -5%) · 문구 · 저장 브리지(AndroidBridge.setFlightPriceAlerts)
     · 토스트 · ⚙️ 설정 켜 둔 알림 목록·해제 · 알림 탭 → jb360OpenFlights
  ④ 7개 국어 키 · ⑤ 필드 없는 딜 폴백 · ⑥ Kotlin FlightPriceAlertWorker 정적 assert · 금지 권한 0 · 버전/공지/index/미러/esprima

  LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v360_flights_detail_alert.py
"""
import base64
import datetime
import hashlib
import json
import os
import re
import sys
import urllib.parse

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
KT_DIR = os.path.join(ANDROID, 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
MA_KT = open(os.path.join(KT_DIR, 'MainActivity.kt'), encoding='utf-8').read()
WORKER_KT_PATH = os.path.join(KT_DIR, 'FlightPriceAlertWorker.kt')
WORKER_KT = open(WORKER_KT_PATH, encoding='utf-8').read() if os.path.exists(WORKER_KT_PATH) else ''


def mod(f):
    return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()


FLIGHTS = mod('v347-flights.js')
DETAIL = mod('v360-flights-detail.js')
DEALS = mod('v355-deals-banner.js')
GEMS = mod('v347-gems.js')
NOTICES = mod('notices.js')
V160 = mod('v160-i18n.js')
V349F = mod('v349-fixes.js')
V342B = mod('v342-beechat-error-report.js')
SHOTS = os.environ.get('SHOT_DIR', '/workspace/work/v361-shots/reg-v360')
os.makedirs(SHOTS, exist_ok=True)

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-100s %s' % (name, str(detail)[:150]))
    else:
        fails.append(name)
        print('  FAIL %-100s %s' % (name, str(detail)[:300]))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def obj_body(text, key):
    m = re.search(r"(?:^|[{,\s])" + re.escape(key) + r"\s*:\s*\{", text)
    if not m:
        return None
    i = m.end() - 1
    depth = 0
    inq = False
    q = ''
    out = []
    n = len(text)
    while i < n:
        ch = text[i]
        if inq:
            out.append(ch)
            if ch == chr(92) and i + 1 < n:
                out.append(text[i + 1]); i += 2; continue
            if ch == q:
                inq = False
        else:
            if ch == "'" or ch == '"':
                inq = True; q = ch; out.append(ch)
            elif ch == '{':
                depth += 1
                if depth > 1:
                    out.append(ch)
            elif ch == '}':
                depth -= 1
                if depth == 0:
                    break
                out.append(ch)
            else:
                out.append(ch)
        i += 1
    return ''.join(out)


def row7(text, key):
    body = obj_body(text, key)
    if body is None:
        return None
    row = {}
    for k, v in re.findall(r"(ko|en|ja|zh|th|vi|es)\s*:\s*'((?:\\.|[^'\\])*)'", body):
        row[k] = v.replace(chr(92) + chr(39), chr(39))
    return row if len(row) == 7 else None


# ======================================================================
print('\n[① 버전 361 / 1.0.165 · index ≤ 4,290,000 B · assets 미러 · esprima · 금지 권한 0 · 공지 v361]')
# ======================================================================
check('build.gradle.kts versionCode 360 · versionName "1.0.165"',
      re.search(r'versionCode\s*=\s*371\b', GRADLE_TXT) is not None and 'versionName = "1.0.171"' in GRADLE_TXT)
check('index.html 버전 — 1.0.165 푸터 2곳 · V265_VERSION 161 · V265_VERSION_CODE 360 · 1.0.160 잔존 0',
      html.count('June bee Version 1.0.171') == 2
      and "var V265_VERSION = '1.0.' + '171', V265_VERSION_CODE = 371;" in html
      and "ver = '1.0.' + '171'" in html and '1.0.161' not in html)
idx_b = os.path.getsize(path)
check('index.html 크기 ≤ 4,290,000 B', idx_b <= 4290000, '%d B (여유 %d B)' % (idx_b, 4290000 - idx_b))
check('assets/index.html 미러 일치 · assets/modules 전체 동기화',
      os.path.exists(ASSETS) and sha(ASSETS) == sha(path)
      and all(sha(os.path.join(MOD_DIR, f)) == sha(os.path.join(ASSETS_DIR, 'modules', f)) for f in os.listdir(MOD_DIR) if f.endswith('.js')))
check('v160 appVersion 1.0.165 (7개) · v349 verFallback 1.0.165 · v342 오류보고 1.0.165/360',
      V160.count('June bee Version 1.0.171') == 7 and '1.0.161' not in V160
      and 'June bee Version 1.0.171' in V349F and "var VERSION = '1.0.171', VERSION_CODE = 371;" in V342B)
bad_syn = []
for f in sorted(os.listdir(MOD_DIR)):
    if not f.endswith('.js'):
        continue
    try:
        esprima.parseScript(mod(f))
    except Exception as exc:  # noqa: BLE001
        bad_syn.append((f, str(exc)[:60]))
check('esprima 구문 검사 — modules/*.js 전체 OK (신규 v360-flights-detail.js 포함)', bad_syn == [], str(bad_syn)[:200])
check('모듈 VERSION 361 — v347-flights · v360-flights-detail · v355-deals-banner · v358-* · v356-* · v357 · version: 360',
      'var VERSION = 371;' in DETAIL and 'version: 371, open: open,' in FLIGHTS
      and 'var VERSION = 371;' in DEALS and 'var VERSION = 371;' in mod('v358-place-photo.js')
      and 'var VERSION = 371;' in mod('v356-front.js') and 'version: 371,' in mod('v318-stereo-tier.js')
      and 'version: 371, T: V349_T' in V349F)
check('v360 로더 — v347-gems.js v360-loader 가 v360-flights-detail.js 로드 · index 스크립트 태그 추가 0',
      "var files = ['v360-flights-detail.js'];" in GEMS and 'function v360Loader()' in GEMS
      and 'v360-flights-detail.js' not in html)
check('금지 권한/API 0건 — CALL_PHONE · MEDIA_PROJECTION · USE_EXACT_ALARM · SCHEDULE_EXACT_ALARM · YoutubeAudioCaptureService 없음 (POST_NOTIFICATIONS 유지)',
      re.search(r'uses-permission[^>]*CALL_PHONE', MANIFEST) is None
      and 'MEDIA_PROJECTION' not in MANIFEST and 'YoutubeAudioCaptureService' not in MANIFEST
      and 'USE_EXACT_ALARM' not in MANIFEST and 'SCHEDULE_EXACT_ALARM' not in MANIFEST
      and 'USE_EXACT_ALARM' not in WORKER_KT and 'SCHEDULE_EXACT_ALARM' not in WORKER_KT
      and 'android.permission.POST_NOTIFICATIONS' in MANIFEST
      and all('CALL_PHONE' not in m and 'MEDIA_PROJECTION' not in m for m in (FLIGHTS, DETAIL, DEALS)))
nb = None
m = re.search(r"noticeBody:\{ko:'(.*?)', en:'", NOTICES, flags=re.S)
if m:
    nb = m.group(1)
check('notices.js — 한국어 맨 위 ncard = v363 업데이트 (Bee 친구 추가 · QR 카드 · 밀기·당기기 이동 · Bee ID) · v362·v361·v359 카드는 그 아래 유지',
      nb is not None and nb.startswith('<div class="ncard"><b class="nttl">✨ June bee v371 업데이트</b>')
      and '위치 공유' in nb and '3시간 전' in nb and '비 챗!' in nb and '실시간' in nb
      and 'Bee 친구 추가' in nb and 'QR 카드' in nb and '밀기·당기기' in nb and 'Bee ID' in nb
      and '화면 모드' in nb and '1회만 변경' in nb
      and '가격 알림' in nb and '노선 상세' in nb and 'June bee v362 업데이트' in nb and 'June bee v361 업데이트' in nb and 'June bee v359 업데이트' in nb and 'Commons' in nb)
ok_notice = True
det_notice = []
for lg in LANGS:
    mm = re.search(r"(?:noticeBody:\{|, )" + lg + r":'(.*?)'(?=, (?:en|ja|zh|th|vi|es):'|\})", NOTICES, flags=re.S)
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">✨ June bee v371'):
        ok_notice = False; det_notice.append(lg)
        continue
    card = mm.group(1).split('</div>')[0]
    if lg != 'ko' and HANGUL.search(card):
        ok_notice = False; det_notice.append(lg + ':hangul')
check('공지 v364 7개 국어 모두 맨 위 · 비한국어 v363 공지 카드에 한글 0', ok_notice, str(det_notice))


# ======================================================================
print('\n[② 정적 — ①~③ JS·Kotlin 코드 확인]')
# ======================================================================
check('① v347-flights 요청 — locale=<앱 언어> 포함 · currency 자동 매핑(하드코딩 currency=krw 제거) · 응답 currency 저장',
      "'&locale=' + encodeURIComponent(lang()) + '&limit=12&intlOnly=1'" in FLIGHTS
      and "STATE.currency = String(res.json.currency || 'krw').toLowerCase();" in FLIGHTS
      and "&currency=krw" not in FLIGHTS)
check('① v355-deals-banner 요청 — locale=<앱 언어> 포함 · 응답 currency 저장 · fmtMoney 공유',
      "'&locale=' + encodeURIComponent(lang()) + '&limit=12&intlOnly=1'" in DEALS
      and "STATE.currency = String(res.json.currency || 'krw').toLowerCase();" in DEALS
      and "f0.fmtMoney" in DEALS and '&currency=krw' not in DEALS)
check('① fmtMoney 7개 통화 — krw(원/₩) · usd($) · jpy(¥) · cny(CN¥) · thb(฿) · vnd(₫) · eur(€) · fmtWon 호환',
      "function fmtMoney(n, cur)" in FLIGHTS and "if(cur === 'vnd') return num + '₫';" in FLIGHTS
      and "if(cur === 'usd') return '$' + num;" in FLIGHTS and "if(cur === 'jpy') return '¥' + num;" in FLIGHTS
      and "if(cur === 'cny') return 'CN¥' + num;" in FLIGHTS and "if(cur === 'thb') return '฿' + num;" in FLIGHTS
      and "if(cur === 'eur') return '€' + num;" in FLIGHTS and "function fmtWon(n){ return fmtMoney(n, 'krw'); }" in FLIGHTS)
check('① 항공사 표 — airlineName/airlineText (BX→에어부산 · 7C→제주항공 · VJ→비엣젯항공 · 모르는 코드는 코드 그대로 · `에어부산 BX 655`)',
      "BX:{ko:'에어부산', en:'Air Busan'}" in FLIGHTS and "'7C':{ko:'제주항공', en:'Jeju Air'}" in FLIGHTS
      and "VJ:{ko:'비엣젯항공', en:'VietJet Air'}" in FLIGHTS and 'function airlineName(code)' in FLIGHTS
      and 'function airlineText(d)' in FLIGHTS and "if(ac && fn) parts.push(ac + ' ' + fn);" in FLIGHTS)
check('① 시각·소요 — isoInfo(오프셋 파싱) · flightTimes(출발+소요 → 도착지 오프셋 · (+n) · return_at/duration_back) · fmtDuration(4시간 35분)',
      'function isoInfo(v)' in FLIGHTS and 'function flightTimes(d)' in FLIGHTS
      and 'var destOff = ret ? ret.offMin : destOffsetMin(d.destination, dep.offMin);' in FLIGHTS
      and 'dep.epoch + to * 60000 + destOff * 60000' in FLIGHTS and 'function fmtDuration(min)' in FLIGHTS
      and "t('durHM', { h:h, m:m })" in FLIGHTS)
check('① 카드 — -{p}% 배지(dropPct) · 평균 {p} 줄 · 출발→도착 시각 줄 · 항공사 편명을 기간 줄에 · 필드 없으면 줄 숨김 · data-v347-idx',
      '''var avgRow = hasAvg ? '<div class="v347davg">' in FLIGHTS and "t('avg', { p: fmtMoney(avgN) })" in FLIGHTS'''
      and 'timesRow' in FLIGHTS and "t('dep', { t: ft.dep })" in FLIGHTS and "t('arr', { t: ft.arr })" in FLIGHTS
      and "data-v347-idx=\"" in FLIGHTS and 'hasOwn(d, \'avgPrice\')' in FLIGHTS)
check('① 정렬 — 할인율순 dropPct 내림차순 · 가격순 price 오름차순 · MIN_DROP 20 필터 · 빈 상태 문구 + 새로고침 버튼',
      'function sortDeals(list)' in FLIGHTS and 'if(dy !== dx) return dy - dx;' in FLIGHTS
      and 'var MIN_DROP = 20;' in FLIGHTS and 'function filterDeals(list)' in FLIGHTS
      and 'id="v347DealsEmptyRefresh"' in FLIGHTS and 'data-v347-refresh="1"' in FLIGHTS
      and (row7(FLIGHTS, 'empty') or {}).get('ko') == '지금은 뚝 떨어진 특가가 없어요')
check('① 가격 기록 키 언어·통화 분리 (histKey: ko 는 기존 키 · 그 밖 언어는 `en:PUS:CEB`) · 언어 바뀌면 다시 불러오기',
      'function histKey(origin, dest)' in FLIGHTS and "return (lg === 'ko' ? '' : lg + ':') + o + ':' + dd;" in FLIGHTS
      and 'hist[histKey(STATE.origin, dk)]' in FLIGHTS and "ev.target.id === 'uiLangSel'" in FLIGHTS)
check('① 카드 탭 → 상세 시트(jb360FlightsDetail.open) 폴백 예약 링크 · 목록 하단 🔔 가격 알림 버튼(jb360FlightsDetail.openAlert)',
      'window.jb360FlightsDetail.open(dd)' in FLIGHTS and "var ix = n.getAttribute('data-v347-idx');" in FLIGHTS
      and 'id="v347DealsBell"' in FLIGHTS and "window.jb360FlightsDetail.openAlert(best)" in FLIGHTS)

check('② 상세 시트 — 바텀시트 #v360Detail · 헤더 #v360dsTitle(cityName ⇄ cityName) · 날짜 칩 #v360dsChips 가로 스크롤(data-v360-date) · ✕/바깥/Escape 닫기',
      "detailModal.id = 'v360Detail'" in DETAIL and 'align-items:flex-end' in DETAIL
      and 'touch-action:pan-x' in DETAIL and 'data-v360-date' in DETAIL
      and "el('v360dsTitle').textContent = fCity(STATE.origin) + ' ⇄ ' + fCity(dest);" in DETAIL
      and "if(ev && ev.target === detailModal) close();" in DETAIL and 'Escape' in DETAIL)
check('② 편 카드 — 헤더/직항·경유/기간 · 출발→도착(+1)·소요 · 항공사·편명 · -39% · 평균가 · 큰 가격 · 예약하기(linkedUrl) · 🔔 가격 알림',
      "data-v360-open-alert=\"" in DETAIL and "data-v360-book=\"" in DETAIL and "t('book')" in DETAIL
      and "openLink(fLinked(db.link))" in DETAIL and '.v360dsTimes{' in DETAIL and '.v360dsPrice{' in DETAIL
      and "fTimes(d)" in DETAIL and "fAir(d)" in DETAIL and 'discountAvgHtml(d)' in DETAIL)
check('② 필드 없으면 시각·항공사 줄 숨김 (flightTimes null → .v360dsTimes 생략) · 딜 1건이면 칩 1개 · 칩 탭 → 그 날짜 딜로 목록 갱신',
      'if(ft){' in DETAIL and "STATE.dateKey = k; paintDetail(); return;" in DETAIL
      and 'var gs = groupsFor(dest);' in DETAIL and "var sel = (STATE.dateKey && groups[STATE.dateKey]) ? STATE.dateKey : (order[0] || '');" in DETAIL)
check('③ 가격 알림 모달 — Trip.com 스타일 #v360AlertModal · 제목/문구/노선/현재 최저가 · 슬라이더 #v360alRange · 설정/나중에 버튼',
      "alertModal.id = 'v360AlertModal'" in DETAIL and 'id="v360alRange"' in DETAIL and 'id="v360alSet"' in DETAIL
      and 'id="v360alLater"' in DETAIL and "el('v360alTitle').textContent = t('alertTitle');" in DETAIL
      and "el('v360alSub').textContent = t('alertSub');" in DETAIL and "el('v360alRoute').textContent = t('alertRoute'" in DETAIL)
check('③ 슬라이더 범위 — 최저가 60% ~ 평균가(avgPrice) · 단계(1,000/100/10/1) · 기본값 = 현재 최저가 × 0.95 라운드',
      'function alertRange(deal)' in DETAIL and 'var min = Math.floor(price * 0.6 / step) * step;' in DETAIL
      and 'var max = (isFinite(avg) && avg > price) ? Math.round(avg / step) * step' in DETAIL
      and 'var def = Math.round(price * 0.95 / step) * step;' in DETAIL)
check('③ 저장 — localStorage jb360_flight_alerts_v1 + AndroidBridge.setFlightPriceAlerts(JSON) · createdAt/lastChecked/lastNotified/lastNotifiedPrice · 토스트',
      "var LS_ALERTS = 'jb360_flight_alerts_v1';" in DETAIL and 'nb.setFlightPriceAlerts(JSON.stringify(arr || alertsGet()))' in DETAIL
      and 'createdAt: now, lastChecked: 0, lastNotified: 0, lastNotifiedPrice: 0' in DETAIL
      and "toast(t('savedToast'));" in DETAIL and "toast(t('removedToast'));" in DETAIL)
check('③ 알림 권한 — 기존 hasNotificationPermission/requestNotificationPermission 재사용 · 설정 #v360AlertBox 목록(data-v360-del 해제) · 알림 탭 jb360OpenFlights',
      "nb.hasNotificationPermission()" in DETAIL and 'requestNotificationPermission()' in DETAIL
      and "box.id = 'v360AlertBox'" in DETAIL and 'data-v360-del' in DETAIL
      and 'window.jb360OpenFlights = openFromNotification;' in DETAIL and 'function openFromNotification(origin, dest, departDate)' in DETAIL
      and 'getFlightPriceAlerts' in DETAIL and 'touch-action:manipulation' in DETAIL)

# --- ④ 7개 국어 키 ---
T_FLIGHT_KEYS = ['dep', 'arr', 'durHM', 'durH', 'durM', 'avg', 'alertBtn']
T_DETAIL_KEYS = ['close', 'book', 'alertBtn', 'alertTitle', 'alertLine', 'alertSub', 'alertRoute', 'alertSet', 'later',
                 'rangeAria', 'savedToast', 'removedToast', 'settingsHead', 'settingsEmpty', 'settingsRemove', 'settingsTarget', 'settingsNote']
ok7 = True
det7 = []
for k in T_FLIGHT_KEYS:
    r = row7(FLIGHTS, k)
    if r is None:
        ok7 = False; det7.append('flights:' + k)
    elif any(HANGUL.search(r[lg]) for lg in LANGS if lg != 'ko'):
        ok7 = False; det7.append('flights-hangul:' + k)
for k in T_DETAIL_KEYS:
    r = row7(DETAIL, k)
    if r is None:
        ok7 = False; det7.append('detail:' + k)
    elif any(HANGUL.search(r[lg]) for lg in LANGS if lg != 'ko'):
        ok7 = False; det7.append('detail-hangul:' + k)
check('④ v347-flights 7개 국어 키 7종(dep·arr·durHM·durH·durM·avg·alertBtn) · v360 7개 국어 키 17종 — 비한국어 한글 0', ok7, str(det7)[:200])
check('④ ko 문구 확정 — `출발 {t}`·`도착 {t}`·`{h}시간 {m}분`·`평균 {p}`·`예약하기 →`·`더 저렴한 요금을 찾고 계세요?`·`목표가 미만이면 알려드려요 · 하루 몇 번 확인해요 …`·`가격 알림 설정`·`나중에`·`목표가 아래로 떨어지면 알려드릴게요`',
      (row7(FLIGHTS, 'dep') or {}).get('ko') == '출발 {t}' and (row7(FLIGHTS, 'arr') or {}).get('ko') == '도착 {t}'
      and (row7(FLIGHTS, 'durHM') or {}).get('ko') == '{h}시간 {m}분' and (row7(FLIGHTS, 'avg') or {}).get('ko') == '평균 {p}'
      and (row7(DETAIL, 'book') or {}).get('ko') == '예약하기 →' and (row7(DETAIL, 'alertTitle') or {}).get('ko') == '더 저렴한 요금을 찾고 계세요?'
      and '목표가 미만이면 알려드려요' in (row7(DETAIL, 'alertSub') or {}).get('ko', '') and '하루 몇 번 확인해요' in (row7(DETAIL, 'alertSub') or {}).get('ko', '')
      and (row7(DETAIL, 'alertSet') or {}).get('ko') == '가격 알림 설정' and (row7(DETAIL, 'later') or {}).get('ko') == '나중에'
      and (row7(DETAIL, 'savedToast') or {}).get('ko') == '목표가 아래로 떨어지면 알려드릴게요'
      and (row7(DETAIL, 'settingsHead') or {}).get('ko') == '🔔 항공권 가격 알림')

# --- ⑥ Kotlin 정적 assert ---
check('⑥ FlightPriceAlertWorker.kt — class FlightPriceAlertWorker : Worker · 6시간 PeriodicWorkRequest · NetworkType.CONNECTED · UPDATE · 알림 없으면 cancel',
      os.path.exists(WORKER_KT_PATH)
      and 'class FlightPriceAlertWorker(context: Context, params: WorkerParameters) : Worker(context, params)' in WORKER_KT
      and 'const val PERIOD_HOURS = 6L' in WORKER_KT
      and 'PeriodicWorkRequestBuilder<FlightPriceAlertWorker>(PERIOD_HOURS, TimeUnit.HOURS)' in WORKER_KT
      and 'NetworkType.CONNECTED' in WORKER_KT and 'ExistingPeriodicWorkPolicy.UPDATE' in WORKER_KT
      and 'if (arr.length() > 0) schedule(context) else cancel(context)' in WORKER_KT
      and 'WorkManager.getInstance(context).cancelUniqueWork(WORK_NAME)' in WORKER_KT)
check('⑥ 워커 조회 — GET …/flights/deals?origin=<origin>&locale=<lang>&limit=12&intlOnly=1 · destination·departDate·price 확인 · X-JB-App-Token',
      'const val API = "https://june-bee-ai.junseongwon544.workers.dev/flights/deals"' in WORKER_KT
      and '"?origin=" + origin + "&locale=" + locale + "&limit=12&intlOnly=1"' in WORKER_KT
      and 'if (!d.optString("destination", "").equals(dest, ignoreCase = true)) continue' in WORKER_KT
      and 'if (depart.isNotEmpty() && dd != depart.take(10)) continue' in WORKER_KT
      and 'X-JB-App-Token' in WORKER_KT)
check('⑥ 목표가 이하 알림 — price <= target · 제목 `✈️ 부산 → 푸꾸옥 256,339원!` · 본문 `목표가 … 아래로 떨어졌어요. 눌러서 확인하세요` · 탭 인텐트 extras',
      'if (best <= target)' in WORKER_KT
      and 'val title = "✈️ " + from + " → " + to + " " + fmtPrice(price, currency) + "!"' in WORKER_KT
      and 'val text = "목표가 " + fmtPrice(target, currency) + " 아래로 떨어졌어요. 눌러서 확인하세요"' in WORKER_KT
      and 'putExtra(EXTRA_OPEN_FLIGHTS, true)' in WORKER_KT and 'PendingIntent.getActivity' in WORKER_KT
      and 'NotificationCompat.Builder(ctx, CHANNEL_ID)' in WORKER_KT and 'nm.notify(NOTIF_ID, n)' in WORKER_KT)
check('⑥ 중복 알림 방지 — 24시간(REALERT_AFTER_MS) 또는 가격이 더 내려갔을 때만 재알림(lastNotified·lastNotifiedPrice)',
      'const val REALERT_AFTER_MS = 24L * 60 * 60 * 1000' in WORKER_KT
      and 'val cooled = lastNotified == 0L || (now - lastNotified) >= REALERT_AFTER_MS' in WORKER_KT
      and 'val cheaper = best < lastPrice - 0.5' in WORKER_KT and 'if (cooled || cheaper)' in WORKER_KT
      and 'a.put("lastNotified", now)' in WORKER_KT and 'a.put("lastNotifiedPrice", best)' in WORKER_KT
      and 'a.put("lastChecked", now)' in WORKER_KT)
check('⑥ MainActivity — JsBridge setFlightPriceAlerts/getFlightPriceAlerts · 알림 탭 flightPriceAlertFromIntent/deliverOpenFlights → window.jb360OpenFlights · onPageFinished 연결',
      'fun setFlightPriceAlerts(json: String?): String' in MA_KT and 'fun getFlightPriceAlerts(): String' in MA_KT
      and 'FlightPriceAlertWorker.sync(this@MainActivity, json ?: "[]")' in MA_KT
      and 'private fun flightPriceAlertFromIntent(intent: Intent?)' in MA_KT and 'private fun deliverOpenFlights()' in MA_KT
      and 'window.jb360OpenFlights(' in MA_KT
      and 'if (pendingOpenFlights) ui.postDelayed({ deliverOpenFlights() }, 650)' in MA_KT
      and MA_KT.count('flightPriceAlertFromIntent(intent)') == 2)


# ======================================================================
print('\n[③ Playwright 390·360 · 라이트/다크 실브라우저 검증]')
# ======================================================================
try:
    from playwright.sync_api import sync_playwright  # noqa: E402
    URL = 'file://' + os.path.join(ROOT, 'index.html')
    PNG_1PX = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==')
    BRIDGE = r"""
(() => {
  window.__galleryCalls = []; window.__priceAlertCalls = []; window.__notifAsked = 0; window.__alertNative = [];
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
    savePngToGallery: (dataUrl, filename) => { window.__galleryCalls.push({ len: String(dataUrl||'').length, name: String(filename||'') }); return 'ok'; },
    setFloatingBubbleEnabled: (v) => true,
    hasNotificationPermission: () => false,
    requestNotificationPermission: () => { window.__notifAsked++; return false; },
    setFlightPriceAlerts: (json) => { window.__priceAlertCalls.push(String(json || '')); window.__alertNative = JSON.parse(String(json || '[]')); return 'ok'; },
    getFlightPriceAlerts: () => JSON.stringify(window.__alertNative || [])
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
})();
"""
    EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
    KST = datetime.timezone(datetime.timedelta(hours=9))
    CACHED_AT = int(datetime.datetime(2026, 12, 25, 22, 30, tzinfo=KST).timestamp() * 1000)

    # 실 응답 예(PUS→CEB) + 같은 노선 다른 날짜 + 다른 노선(필드 없음/미달)
    DEALS_RICH = {'ok': True, 'origin': 'PUS', 'locale': 'ko', 'currency': 'krw', 'cachedAt': CACHED_AT, 'notice': '캐시 가격 기준 · 실시간 좌석/수하물 옵션에 따라 변동 가능', 'deals': [
        {'origin': 'PUS', 'destination': 'CEB', 'departDate': '2027-02-27', 'returnDate': '2027-03-06', 'price': 256339, 'changes': 0, 'gate': 'Trip.com',
         'link': 'https://www.aviasales.com/search/PUS2702CEB06031?locale=ko&currency=krw', 'avgPrice': 421133, 'dropPct': 39, 'sampleCount': 5,
         'airline': 'BX', 'flight_number': '655', 'departure_at': '2027-02-27T21:10:00+09:00', 'return_at': '2027-03-06T01:40:00+08:00',
         'duration': 530, 'duration_to': 275, 'duration_back': 255},
        {'origin': 'PUS', 'destination': 'CEB', 'departDate': '2027-03-06', 'returnDate': '2027-03-13', 'price': 268000, 'changes': 0,
         'link': 'https://www.aviasales.com/search/PUS0603CEB13031?locale=ko&currency=krw', 'avgPrice': 420000, 'dropPct': 36, 'sampleCount': 4,
         'airline': '7C', 'flight_number': '123', 'departure_at': '2027-03-06T21:30:00+09:00', 'return_at': '2027-03-13T22:00:00+08:00',
         'duration': 500, 'duration_to': 240, 'duration_back': 260},
        {'origin': 'PUS', 'destination': 'PQC', 'departDate': '2027-01-25', 'returnDate': '2027-01-30', 'price': 267123, 'changes': 0,
         'link': 'https://www.aviasales.com/search/PUS2501PQC30031?locale=ko&currency=krw', 'avgPrice': 408280, 'dropPct': 35, 'sampleCount': 5,
         'airline': 'VJ', 'flight_number': '977', 'departure_at': '2027-01-25T05:00:00+09:00', 'return_at': '2027-01-30T20:45:00+07:00',
         'duration': 665, 'duration_to': 350, 'duration_back': 315},
        {'origin': 'PUS', 'destination': 'SIN', 'departDate': '2027-03-02', 'returnDate': '2027-03-09', 'price': 354300, 'changes': 1,
         'link': 'https://www.aviasales.com/sin', 'dropPct': 48, 'avgPrice': 680000},
        {'origin': 'PUS', 'destination': 'OSA', 'departDate': '2027-03-02', 'returnDate': '2027-03-05', 'price': 120000, 'changes': 0,
         'link': 'https://www.aviasales.com/osa', 'dropPct': 12, 'avgPrice': 136000},
        {'origin': 'PUS', 'destination': 'JMU', 'departDate': '2027-03-02', 'returnDate': '2027-03-05', 'price': 642086, 'changes': 0,
         'link': 'https://www.aviasales.com/jmu', 'dropPct': None, 'avgPrice': None},
    ]}
    DEALS_RICH_EN = {'ok': True, 'origin': 'PUS', 'locale': 'en', 'currency': 'usd', 'cachedAt': CACHED_AT, 'notice': 'Cached fares', 'deals': [
        {'origin': 'PUS', 'destination': 'CEB', 'departDate': '2027-02-27', 'returnDate': '2027-03-06', 'price': 192, 'changes': 0,
         'link': 'https://www.aviasales.com/search/PUS2702CEB06031?locale=en&currency=usd', 'avgPrice': 316, 'dropPct': 39, 'sampleCount': 5,
         'airline': 'BX', 'flight_number': '655', 'departure_at': '2027-02-27T21:10:00+09:00', 'return_at': '2027-03-06T01:40:00+08:00',
         'duration': 530, 'duration_to': 275, 'duration_back': 255},
        {'origin': 'PUS', 'destination': 'PQC', 'departDate': '2027-01-25', 'returnDate': '2027-01-30', 'price': 201, 'changes': 0,
         'link': 'https://www.aviasales.com/search/PUS2501PQC30031?locale=en&currency=usd', 'avgPrice': 307, 'dropPct': 35, 'sampleCount': 5,
         'airline': 'VJ', 'flight_number': '977', 'departure_at': '2027-01-25T05:00:00+09:00', 'return_at': '2027-01-30T20:45:00+07:00',
         'duration': 665, 'duration_to': 350, 'duration_back': 315},
    ]}
    DEALS_LOW_ONLY = {'ok': True, 'origin': 'PUS', 'currency': 'krw', 'cachedAt': CACHED_AT, 'notice': 'test', 'deals': [
        {'origin': 'PUS', 'destination': 'OSA', 'departDate': '2027-03-02', 'returnDate': '2027-03-05', 'price': 120000, 'changes': 0, 'link': 'https://www.aviasales.com/osa', 'dropPct': 12, 'avgPrice': 136000},
        {'origin': 'PUS', 'destination': 'JMU', 'departDate': '2027-03-02', 'returnDate': '2027-03-05', 'price': 642086, 'changes': 0, 'link': 'https://www.aviasales.com/jmu', 'dropPct': None, 'avgPrice': None},
    ]}
    DEALS_LEGACY = {'ok': True, 'origin': 'PUS', 'currency': 'krw', 'cachedAt': CACHED_AT, 'notice': 'test', 'deals': [
        {'origin': 'PUS', 'destination': 'BKK', 'departDate': '2027-03-01', 'returnDate': '2027-03-08', 'price': 129000, 'changes': 0, 'gate': '', 'link': 'https://www.aviasales.com/bkk'},
        {'origin': 'PUS', 'destination': 'DAD', 'departDate': '2027-02-10', 'returnDate': None, 'price': 219000, 'changes': 1, 'gate': '', 'link': 'https://www.aviasales.com/dad'},
    ]}

    def api_handler(cfg, route):
        u = route.request.url
        if '/flights/deals' in u:
            cfg['deal_urls'].append(u)
            q = urllib.parse.parse_qs(urllib.parse.urlparse(u).query)
            lg = (q.get('locale') or ['ko'])[0]
            if lg == 'en' and cfg.get('deals_en') is not None:
                route.fulfill(status=200, content_type='application/json', body=json.dumps(cfg['deals_en']))
            else:
                route.fulfill(status=200, content_type='application/json', body=json.dumps(cfg['deals_resp']))
        elif u.startswith('https://commons.wikimedia.org/') or re.match(r'^https://[a-z]+\.wikipedia\.org/', u):
            route.fulfill(status=200, content_type='application/json', body=json.dumps({'query': {'pages': {}}}))
        elif u.startswith('https://june-bee-ai.junseongwon544.workers.dev/'):
            route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True}))
        elif u.startswith('https://api.open-meteo.com/'):
            now_s = datetime.datetime.now(KST).strftime('%Y-%m-%dT%H:00')
            body = {'current': {'time': now_s, 'weather_code': 0, 'precipitation': 0, 'rain': 0, 'showers': 0},
                    'minutely_15': {'time': [now_s], 'precipitation': [0], 'weather_code': [0]},
                    'hourly': {'time': [now_s], 'precipitation': [0], 'precipitation_probability': [0], 'weather_code': [0]}}
            route.fulfill(status=200, content_type='application/json', body=json.dumps(body))
        elif re.match(r'^https://(upload|thumb)\.wikimedia\.org/', u):
            route.fulfill(status=200, content_type='image/png', body=PNG_1PX)
        else:
            route.fulfill(status=404, content_type='text/plain', body='blocked')

    with sync_playwright() as p:
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
        browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None)

        def fresh(w=390, lang='ko', theme='dark', tz='Asia/Seoul', deals_resp=None, deals_en=None, pre_extra='', wait=3200):
            cfg = {'deals_resp': deals_resp if deals_resp is not None else DEALS_RICH,
                   'deals_en': deals_en if deals_en is not None else DEALS_RICH_EN,
                   'deal_urls': []}
            ctx = browser.new_context(viewport={'width': w, 'height': 800}, timezone_id=tz)
            ctx.route(re.compile(r'^https?://'), lambda route: api_handler(cfg, route))
            pg = ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
            pg.add_init_script(BRIDGE)
            pre = ("localStorage.setItem('ui_lang_v1','%s');" % lang) + ("localStorage.setItem('theme_v1','%s');" % theme)
            pre += ("localStorage.setItem('jb318_tier','free');"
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

        def toast_spy(pg):
            pg.evaluate(r"""() => {
              window.__toasts = [];
              ['v215Toast','v234Toast','toast'].forEach(function(k){
                try{ var o = window[k]; if(typeof o === 'function'){ window[k] = function(m){ window.__toasts.push(String(m)); try{ return o.apply(this, arguments); }catch(e){} }; } }catch(e){}
              });
            }""")

        # ============ A. 목록 카드 (390 다크) — 배지·평균가·시각·소요·항공사·정렬·20% 필터 ============
        ctx, pg, errs, cfg = fresh(390, 'ko', 'dark')
        pg.evaluate("() => { window.jb347Flights.open('PUS'); }")
        pg.wait_for_timeout(1200)
        F = json.loads(pg.evaluate(r"""() => JSON.stringify({
          n: document.querySelectorAll('#v347DealsBody .v347ddeal').length,
          deal: Array.from(document.querySelectorAll('.v347ddeal')).map(x => x.getAttribute('data-v347-deal')),
          drop: Array.from(document.querySelectorAll('.v347ddrop')).map(x => x.textContent),
          route: Array.from(document.querySelectorAll('.v347droute')).map(x => x.textContent),
          times: Array.from(document.querySelectorAll('.v347dtimes')).map(x => x.textContent),
          meta: Array.from(document.querySelectorAll('.v347dmeta')).map(x => x.textContent),
          avg: Array.from(document.querySelectorAll('.v347davg')).map(x => x.textContent),
          price: Array.from(document.querySelectorAll('.v347dprice')).map(x => x.textContent),
          low: Array.from(document.querySelectorAll('.v347dlow')).map(x => x.textContent),
          bell: (document.getElementById('v347DealsBell')||{}).textContent || '',
          overflow: document.documentElement.scrollWidth > window.innerWidth
        })"""))
        check('PW 390 다크: 20% 필터 — 20% 미만(OSA 12%)·null(JMU) 제외 4장 · 할인율순 기본 정렬(SIN 48 → CEB 39 → CEB 36 → PQC 35)',
              F['n'] == 4 and F['deal'] == ['SIN', 'CEB', 'CEB', 'PQC'] and F['drop'] == ['-48%', '-39%', '-36%', '-35%'], (F['n'], F['deal']))
        check('PW 390: 카드 2번째(CEB 2/27) — 출발 21:10 → 도착 00:45(+1) · 4시간 35분 · 기간·왕복·직항·에어부산 BX 655 · 평균 421,133원 · 256,339원',
              F['times'][0] == '출발 21:10 → 도착 00:45(+1) · 4시간 35분'
              and F['meta'][1] == '2.27(토) - 3.6(토) · 왕복 · 직항 · 에어부산 BX 655'
              and F['avg'][1] == '평균 421,133원' and F['price'][1] == '256,339원'
              and F['route'][1] == '김해 ↔ 세부 8일' and F['low'] == ['최저가'], (F['times'][1], F['meta'][1], F['avg'][1]))
        check('PW 390: 카드 3번째(CEB 3/6) — 제주항공 7C 123 · 21:30 → 00:30(+1) · 4시간 · -36% · 268,000원',
              F['times'][1] == '출발 21:30 → 도착 00:30(+1) · 4시간' and '제주항공 7C 123' in F['meta'][2]
              and F['drop'][2] == '-36%' and F['price'][2] == '268,000원', (F['times'][1], F['meta'][2]))
        check('PW 390: 카드 4번째(PQC) — 비엣젯항공 VJ 977 · 05:00 → 08:50(+0 없음) · 5시간 50분 · 평균 408,280원 · 267,123원',
              F['times'][2] == '출발 05:00 → 도착 08:50 · 5시간 50분' and '비엣젯항공 VJ 977' in F['meta'][3]
              and F['avg'][3] == '평균 408,280원' and F['price'][3] == '267,123원', (F['times'][2], F['meta'][3]))
        check('PW 390: 필드 없는 SIN 카드 — 시각 줄 없음(times 3개뿐) · 평균가 줄은 표시 · 🔔 가격 알림 버튼 · 가로 넘침 0',
              len(F['times']) == 3 and F['avg'][0] == '평균 680,000원' and F['bell'] == '🔔 가격 알림' and not F['overflow'], (len(F['times']), F['bell']))
        urls = cfg['deal_urls']
        check('PW 390: /flights/deals 요청에 locale=ko 포함 · currency 하드코딩 없음 (워커가 통화 자동 매핑)',
              any('/flights/deals' in u and 'locale=ko' in u and 'origin=PUS' in u and 'limit=12' in u and 'intlOnly=1' in u and 'currency=' not in u for u in urls),
              urls[:3])
        pg.screenshot(path=os.path.join(SHOTS, 'v360_390_dark_flights_cards.png'))
        # 가격순 토글
        pg.evaluate("() => { document.querySelector('.v347dsort[data-v347-sort=\"price\"]').click(); }")
        pg.wait_for_timeout(300)
        F2 = json.loads(pg.evaluate("() => JSON.stringify({ deal: Array.from(document.querySelectorAll('.v347ddeal')).map(x => x.getAttribute('data-v347-deal')), price: Array.from(document.querySelectorAll('.v347dprice')).map(x => x.textContent) })"))
        check('PW 390: 가격순 정렬 → 256,339 → 267,123 → 268,000 → 354,300 (CEB·PQC·CEB·SIN)',
              F2['deal'] == ['CEB', 'PQC', 'CEB', 'SIN'] and F2['price'] == ['256,339원', '267,123원', '268,000원', '354,300원'], F2['price'])
        pg.evaluate("() => { document.querySelector('.v347dsort[data-v347-sort=\"drop\"]').click(); }")
        pg.wait_for_timeout(250)

        # ============ B. 노선 상세 시트 (390 다크) ============
        pg.evaluate("() => { window.__opened = ''; try{ window.jb215 = window.jb215 || {}; window.jb215.openUrl = function(u){ window.__opened = String(u); }; }catch(e){} document.querySelectorAll('.v347ddeal[data-v347-deal=\"CEB\"]')[0].click(); }")
        pg.wait_for_timeout(500)
        D0 = json.loads(pg.evaluate(r"""() => { const m = document.getElementById('v360Detail');
          const R = e => { if(!e) return null; const r = e.getBoundingClientRect(); return {l:Math.round(r.left),t:Math.round(r.top),r:Math.round(r.right),b:Math.round(r.bottom),w:Math.round(r.width),h:Math.round(r.height)}; };
          return JSON.stringify({ open: !!(m && !m.hidden), title: (document.getElementById('v360dsTitle')||{}).textContent || '',
            chips: Array.from(document.querySelectorAll('.v360dsChip')).map(x => ({ d: x.getAttribute('data-v360-date'), on: x.className.indexOf('on') >= 0, t: x.textContent })),
            times: (document.querySelector('.v360dsTimes')||{}).textContent || '', tag: (document.querySelector('.v360dsTag')||{}).textContent || '',
            air: (document.querySelector('.v360dsAir')||{}).textContent || '', avg: (document.querySelector('.v360dsAvg')||{}).textContent || '',
            per: (document.querySelector('.v360dsPer')||{}).textContent || '', price: (document.querySelector('.v360dsPrice')||{}).textContent || '',
            trip: (document.querySelector('.v360dsTrip')||{}).textContent || '',
            btns: Array.from(document.querySelectorAll('.v360dsBtn')).map(x => x.textContent),
            R: R(document.getElementById('v360dsCard')), overflow: document.documentElement.scrollWidth > window.innerWidth }); }"""))
        check('PW 390: 카드 탭 → 상세 시트 열림 · 헤더 `부산 ⇄ 세부` · 날짜 칩 2개(2.27(토) 256,339원 선택 · 3.6(토) 268,000원) 가로 스크롤',
              D0['open'] and D0['title'] == '부산 ⇄ 세부' and len(D0['chips']) == 2
              and D0['chips'][0]['d'] == '2027-02-27' and D0['chips'][0]['on'] is True and '2.27(토)' in D0['chips'][0]['t'] and '256,339원' in D0['chips'][0]['t']
              and '3.6(토)' in D0['chips'][1]['t'] and '268,000원' in D0['chips'][1]['t'], D0['chips'])
        check('PW 390: 편 카드 — 21:10 → 00:45 +1 · 4시간 35분 · 직항 · 에어부산 BX 655 · -39% · 평균 421,133원 · 256,339원 · 왕복 · [🔔 가격 알림][예약하기 →]',
              '21:10' in D0['times'] and '00:45' in D0['times'] and '+1' in D0['times'] and '4시간 35분' in D0['times']
              and D0['tag'] == '직항' and D0['air'] == '에어부산 BX 655' and D0['avg'] == '-39% · 평균 421,133원'
              and D0['price'] == '256,339원' and D0['trip'] == '왕복' and '2.27(토) - 3.6(토)' in D0['per']
              and D0['btns'] == ['🔔 가격 알림', '예약하기 →'], D0)
        check('PW 390: 상세 시트가 화면 안(폭 ≤ 390 · 넘침 0 · 바텀시트 아래 정렬)', D0['R'] and D0['R']['w'] <= 390 and D0['R']['l'] >= 0 and D0['R']['r'] <= 390 and not D0['overflow'], D0['R'])
        pg.screenshot(path=os.path.join(SHOTS, 'v360_390_dark_detail.png'))
        # 칩 2 탭 → 그 날짜 딜로 갱신
        pg.evaluate("() => { document.querySelectorAll('.v360dsChip')[1].click(); }")
        pg.wait_for_timeout(350)
        D1 = json.loads(pg.evaluate(r"""() => JSON.stringify({ on: Array.from(document.querySelectorAll('.v360dsChip')).map(x => x.className.indexOf('on') >= 0),
          times: (document.querySelector('.v360dsTimes')||{}).textContent || '', air: (document.querySelector('.v360dsAir')||{}).textContent || '',
          avg: (document.querySelector('.v360dsAvg')||{}).textContent || '', price: (document.querySelector('.v360dsPrice')||{}).textContent || '' })"""))
        check('PW 390: 날짜 칩 3.6(토) 탭 → 그 날짜 딜로 목록 갱신 (제주항공 7C 123 · 21:30 → 00:30 +1 · 4시간 · -36% · 268,000원)',
              D1['on'] == [False, True] and '21:30' in D1['times'] and '00:30' in D1['times'] and '4시간' in D1['times']
              and D1['air'] == '제주항공 7C 123' and '-36%' in D1['avg'] and D1['price'] == '268,000원', D1)
        # 예약하기 → 아비아세일즈 링크 (locale·currency)
        pg.evaluate("() => { document.querySelector('.v360dsBtn.book').click(); }")
        pg.wait_for_timeout(250)
        BK = json.loads(pg.evaluate("() => JSON.stringify({ opened: window.__opened })"))
        check('PW 390: 예약하기 → 아비아세일즈 링크 (locale=ko&currency=krw 붙음 · 외부 열기)',
              BK['opened'].startswith('https://www.aviasales.com/search/PUS0603CEB13031') and 'locale=ko' in BK['opened'] and 'currency=krw' in BK['opened'], BK['opened'])
        # 닫기 규칙: ✕ · 바깥 · Escape
        pg.evaluate("() => { document.getElementById('v360dsX').click(); }")
        pg.wait_for_timeout(200)
        C1 = json.loads(pg.evaluate("() => JSON.stringify({ hidden: document.getElementById('v360Detail').hidden })"))
        pg.evaluate("() => { document.querySelectorAll('.v347ddeal[data-v347-deal=\"CEB\"]')[0].click(); }")
        pg.wait_for_timeout(350)
        pg.evaluate("() => { var m = document.getElementById('v360Detail'); m.dispatchEvent(new MouseEvent('click', { bubbles: true })); }")
        pg.wait_for_timeout(200)
        C2 = json.loads(pg.evaluate("() => JSON.stringify({ hidden: document.getElementById('v360Detail').hidden })"))
        pg.evaluate("() => { document.querySelectorAll('.v347ddeal[data-v347-deal=\"CEB\"]')[0].click(); }")
        pg.wait_for_timeout(350)
        pg.keyboard.press('Escape')
        pg.wait_for_timeout(200)
        C3 = json.loads(pg.evaluate("() => JSON.stringify({ hidden: document.getElementById('v360Detail').hidden })"))
        check('PW 390: 상세 시트 닫기 — ✕ 닫힘 · 바깥(백드롭) 탭 닫힘 · Escape 닫힘', C1['hidden'] and C2['hidden'] and C3['hidden'], (C1, C2, C3))
        check('PW 390 목록·상세 pageerror 0', len(errs) == 0, errs[:3])

        # ============ C. 🔔 가격 알림 모달 · 저장 · 설정 목록·해제 ============
        ctx.close()
        ctx, pg, errs, cfgC = fresh(390, 'ko', 'dark')
        toast_spy(pg)
        pg.evaluate("() => { window.jb347Flights.open('PUS'); }")
        pg.wait_for_timeout(1100)
        pg.evaluate("() => { document.querySelectorAll('.v347ddeal[data-v347-deal=\"CEB\"]')[0].click(); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { document.querySelector('.v360dsBtn.bell').click(); }")
        pg.wait_for_timeout(350)
        A0 = json.loads(pg.evaluate(r"""() => { const m = document.getElementById('v360AlertModal'); const rg = document.getElementById('v360alRange');
          return JSON.stringify({ open: !!(m && !m.hidden), title: (document.getElementById('v360alTitle')||{}).textContent || '',
            line: (document.getElementById('v360alLine')||{}).textContent || '', price: (document.getElementById('v360alPrice')||{}).textContent || '',
            sub: (document.getElementById('v360alSub')||{}).textContent || '', route: (document.getElementById('v360alRoute')||{}).textContent || '',
            min: rg.min, max: rg.max, step: rg.step, value: rg.value, minTxt: (document.getElementById('v360alMin')||{}).textContent || '',
            maxTxt: (document.getElementById('v360alMax')||{}).textContent || '',
            setTxt: (document.getElementById('v360alSet')||{}).textContent || '', laterTxt: (document.getElementById('v360alLater')||{}).textContent || '' }); }"""))
        check('PW 390: 🔔 가격 알림 모달 — `더 저렴한 요금을 찾고 계세요?` · `요금이 244,000원 미만일 때 알림 받기` · 목표가 미만이면 알려드려요 · 하루 몇 번 확인해요',
              A0['open'] and A0['title'] == '더 저렴한 요금을 찾고 계세요?' and A0['line'] == '요금이 244,000원 미만일 때 알림 받기'
              and A0['price'] == '244,000원' and '목표가 미만이면 알려드려요' in A0['sub'] and '하루 몇 번 확인해요' in A0['sub']
              and '절전' in A0['sub'], A0)
        check('PW 390: 슬라이더 — 최저가 60%(153,000원) ~ 평균가(421,000원) · 1,000원 단위 · 기본값 현재 최저가 -5%(244,000원) · 노선/현재 최저가',
              A0['min'] == '153000' and A0['max'] == '421000' and A0['step'] == '1000' and A0['value'] == '244000'
              and A0['minTxt'] == '153,000원' and A0['maxTxt'] == '421,000원'
              and A0['route'] == '부산 ⇄ 세부 · 현재 최저가 256,339원', (A0['min'], A0['max'], A0['step'], A0['value'], A0['route']))
        check('PW 390: 버튼 `가격 알림 설정` · `나중에`', A0['setTxt'] == '가격 알림 설정' and A0['laterTxt'] == '나중에', (A0['setTxt'], A0['laterTxt']))
        pg.screenshot(path=os.path.join(SHOTS, 'v360_390_dark_alert_modal.png'))
        # 슬라이더 240,000으로 조절
        pg.evaluate("() => { const rg = document.getElementById('v360alRange'); rg.value = '240000'; rg.dispatchEvent(new Event('input', { bubbles: true })); }")
        pg.wait_for_timeout(250)
        A1 = json.loads(pg.evaluate("() => JSON.stringify({ line: (document.getElementById('v360alLine')||{}).textContent || '', price: (document.getElementById('v360alPrice')||{}).textContent || '' })"))
        check('PW 390: 슬라이더 240,000 이동 → 문구 `요금이 240,000원 미만일 때 알림 받기` 실시간 갱신', A1['line'] == '요금이 240,000원 미만일 때 알림 받기' and A1['price'] == '240,000원', A1)
        # 저장
        pg.evaluate("() => { document.getElementById('v360alSet').click(); }")
        pg.wait_for_timeout(350)
        S = json.loads(pg.evaluate(r"""() => { const calls = window.__priceAlertCalls || []; const last = calls.length ? JSON.parse(calls[calls.length-1]) : [];
          return JSON.stringify({ closed: document.getElementById('v360AlertModal').hidden, calls: calls.length, last: last,
            ls: JSON.parse(localStorage.getItem('jb360_flight_alerts_v1') || '[]'), toastTxt: (document.getElementById('v360Toast')||{}).textContent || '', toasts: window.__toasts || [], notif: window.__notifAsked }); }"""))
        al = S['last'][0] if S['last'] else {}
        check('PW 390: [가격 알림 설정] → AndroidBridge.setFlightPriceAlerts 호출 (origin PUS · destination CEB · target 240000 · departDate 2027-02-27 · fromName 부산 · toName 세부 · currency krw · locale ko)',
              S['closed'] and S['calls'] >= 1 and len(S['last']) == 1
              and al.get('origin') == 'PUS' and al.get('destination') == 'CEB' and al.get('target') == 240000
              and al.get('departDate') == '2027-02-27' and al.get('fromName') == '부산' and al.get('toName') == '세부'
              and al.get('currency') == 'krw' and al.get('locale') == 'ko' and al.get('price') == 256339
              and al.get('createdAt', 0) > 0 and 'lastChecked' in al and 'lastNotified' in al, al)
        check('PW 390: localStorage jb360_flight_alerts_v1 저장 · 토스트 `목표가 아래로 떨어지면 알려드릴게요` · 알림 권한 요청(기존 흐름) 호출',
              len(S['ls']) == 1 and S['ls'][0].get('target') == 240000
              and ('목표가 아래로 떨어지면 알려드릴게요' in S['toastTxt'] or any('목표가 아래로 떨어지면 알려드릴게요' in x for x in S['toasts'])) and S['notif'] >= 1, (S['toastTxt'], S['toasts'], S['notif']))
        # ⚙️ 설정 목록
        pg.evaluate("() => { try{ window.jb360FlightsDetail.close(); }catch(e){} try{ window.jb347Flights.close(); }catch(e){} document.getElementById('setModal').hidden = false; }")
        pg.wait_for_timeout(400)
        SB = json.loads(pg.evaluate(r"""() => { const b = document.getElementById('v360AlertBox');
          return JSON.stringify({ box: !!b, inSet: !!(b && b.closest('#setModal')), head: (document.getElementById('v360AlertHead')||{}).textContent || '',
            rows: Array.from(document.querySelectorAll('#v360AlertList .v360abRow')).map(x => x.textContent),
            note: (document.getElementById('v360AlertNote')||{}).textContent || '',
            del: (document.querySelector('#v360AlertList .v360abDel')||{}).textContent || '' }); }"""))
        check('PW 390: ⚙️ 설정(#setModal)에 🔔 항공권 가격 알림 칸 — 켜 둔 알림 1개(`부산 ⇄ 세부` · `목표 240,000원` · 해제) · 하루 몇 번 확인 안내',
              SB['box'] and SB['inSet'] and SB['head'] == '🔔 항공권 가격 알림' and len(SB['rows']) == 1
              and '부산 ⇄ 세부' in SB['rows'][0] and '목표 240,000원' in SB['rows'][0] and SB['del'] == '해제'
              and '하루 몇 번 확인해요' in SB['note'], SB)
        pg.screenshot(path=os.path.join(SHOTS, 'v360_390_dark_settings_alert_list.png'))
        pg.evaluate("() => { document.querySelector('#v360AlertList .v360abDel').click(); }")
        pg.wait_for_timeout(350)
        SB2 = json.loads(pg.evaluate(r"""() => JSON.stringify({ rows: document.querySelectorAll('#v360AlertList .v360abRow').length,
          empty: (document.getElementById('v360AlertEmpty')||{}).textContent || '',
          calls: (window.__priceAlertCalls || []).length, last: (window.__priceAlertCalls || []).slice(-1)[0] || '', toastTxt: (document.getElementById('v360Toast')||{}).textContent || '', toasts: window.__toasts || [],
          ls: localStorage.getItem('jb360_flight_alerts_v1') });"""))
        check('PW 390: 해제 → 목록 비움(`켜 둔 가격 알림이 없어요`) · 브리지 [] 동기화 · 토스트 `가격 알림을 꺼뒀어요` · localStorage []',
              SB2['rows'] == 0 and SB2['empty'] == '켜 둔 가격 알림이 없어요' and SB2['last'] == '[]'
              and ('가격 알림을 꺼뒀어요' in SB2['toastTxt'] or any('가격 알림을 꺼뒀어요' in x for x in SB2['toasts'])) and SB2['ls'] == '[]', SB2)
        pg.evaluate("() => { document.getElementById('setModal').hidden = true; }")
        # 목록 하단 🔔 버튼 → 가장 싼 카드(CEB 256,339) 알림 모달 · 나중에 닫기
        pg.evaluate("() => { window.jb347Flights.close(); window.jb347Flights.open('PUS'); }")
        pg.wait_for_timeout(1000)
        pg.evaluate("() => { document.getElementById('v347DealsBell').click(); }")
        pg.wait_for_timeout(350)
        B0 = json.loads(pg.evaluate("() => JSON.stringify({ open: !document.getElementById('v360AlertModal').hidden, route: (document.getElementById('v360alRoute')||{}).textContent || '', line: (document.getElementById('v360alLine')||{}).textContent || '' })"))
        pg.evaluate("() => { document.getElementById('v360alLater').click(); }")
        pg.wait_for_timeout(200)
        B1 = json.loads(pg.evaluate("() => JSON.stringify({ hidden: document.getElementById('v360AlertModal').hidden })"))
        check('PW 390: 목록 하단 🔔 가격 알림 버튼 → 가장 싼 카드(부산 ⇄ 세부 256,339원) 모달 · [나중에] 닫기',
              B0['open'] and B0['route'] == '부산 ⇄ 세부 · 현재 최저가 256,339원' and '244,000원' in B0['line'] and B1['hidden'], (B0, B1))
        check('PW 390 알림 모달·설정 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ============ D. 360 라이트 · 영어(en → usd 통화 자동 매핑) ============
        ctx, pg, errs, cfgD = fresh(360, 'ko', 'light')
        pg.evaluate("() => { window.jb347Flights.open('PUS'); }")
        pg.wait_for_timeout(1000)
        pg.evaluate("() => { document.querySelectorAll('.v347ddeal[data-v347-deal=\"CEB\"]')[0].click(); }")
        pg.wait_for_timeout(400)
        L = json.loads(pg.evaluate(r"""() => { const c = document.getElementById('v360dsCard'); const r = c.getBoundingClientRect(); const ch = document.getElementById('v360dsChips');
          return JSON.stringify({ w: Math.round(r.width), r: Math.round(r.right), overflow: document.documentElement.scrollWidth > window.innerWidth,
            chipsScroll: getComputedStyle(ch).overflowX, prices: Array.from(document.querySelectorAll('.v360dsPrice')).map(x => x.textContent), title: document.getElementById('v360dsTitle').textContent }); }"""))
        check('PW 360 라이트: 상세 시트 폭 ≤ 360 · 넘침 0 · 날짜 칩 가로 스크롤(overflow-x auto) · 제목 `부산 ⇄ 세부` · 256,339원',
              L['w'] <= 360 and L['r'] <= 360 and not L['overflow'] and L['chipsScroll'] == 'auto' and L['title'] == '부산 ⇄ 세부' and L['prices'][0] == '256,339원', L)
        pg.screenshot(path=os.path.join(SHOTS, 'v360_360_light_detail.png'))
        ctx.close()

        ctx, pg, errs, cfgE = fresh(390, 'en', 'dark')
        toast_spy(pg)
        pg.evaluate("() => { window.jb347Flights.open('PUS'); }")
        pg.wait_for_timeout(1100)
        E = json.loads(pg.evaluate(r"""() => JSON.stringify({
          drop: Array.from(document.querySelectorAll('.v347ddrop')).map(x => x.textContent),
          price: Array.from(document.querySelectorAll('.v347dprice')).map(x => x.textContent),
          avg: Array.from(document.querySelectorAll('.v347davg')).map(x => x.textContent),
          times: Array.from(document.querySelectorAll('.v347dtimes')).map(x => x.textContent),
          meta: Array.from(document.querySelectorAll('.v347dmeta')).map(x => x.textContent),
          sort: Array.from(document.querySelectorAll('.v347dsort')).map(x => x.textContent),
          url: (window.__dummy || '') })"""))
        check('PW 390 EN: locale=en 요청 → currency usd 자동 매핑 · 카드 `$192` · `Avg $316` · `Departs 21:10 → Arrives 00:45(+1) · 4h 35m` · `Air Busan BX 655`',
              any('/flights/deals' in u and 'locale=en' in u and 'currency=' not in u for u in cfgE['deal_urls'])
              and E['price'][0] == '$192' and E['price'][1] == '$201' and E['avg'][0] == 'Avg $316'
              and E['times'][0] == 'Departs 21:10 → Arrives 00:45(+1) · 4h 35m' and 'Air Busan BX 655' in E['meta'][0]
              and E['sort'][0] == '↑↓ Best discount' and not HANGUL.search(' '.join(E['price'] + E['avg'] + E['times'] + E['meta'] + E['sort'])), E)
        pg.evaluate("() => { document.querySelectorAll('.v347ddeal[data-v347-deal=\"CEB\"]')[0].click(); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { document.querySelector('.v360dsBtn.bell').click(); }")
        pg.wait_for_timeout(350)
        E2 = json.loads(pg.evaluate(r"""() => { const rg = document.getElementById('v360alRange');
          return JSON.stringify({ title: document.getElementById('v360alTitle').textContent, line: document.getElementById('v360alLine').textContent,
            sub: document.getElementById('v360alSub').textContent, route: document.getElementById('v360alRoute').textContent,
            setTxt: document.getElementById('v360alSet').textContent, laterTxt: document.getElementById('v360alLater').textContent,
            value: rg.value, min: rg.min, max: rg.max, book: (document.querySelector('.v360dsBtn.book')||{}).textContent || '' }); }"""))
        check('PW 390 EN: 알림 모달 영어 — `Looking for a lower fare?` · `Alert me when the fare drops below $182` · `Set price alert` / `Later` · 슬라이더 115~316 · 한글 0',
              E2['title'] == 'Looking for a lower fare?' and E2['line'] == 'Alert me when the fare drops below $182' and E2['value'] == '182'
              and E2['min'] == '115' and E2['max'] == '316' and E2['setTxt'] == 'Set price alert' and E2['laterTxt'] == 'Later'
              and E2['book'] == 'Book →' and E2['route'] == 'Busan ⇄ Cebu · lowest now $192'
              and not HANGUL.search(' '.join([E2['title'], E2['line'], E2['sub'], E2['route'], E2['setTxt'], E2['laterTxt'], E2['book']])), E2)
        # 7개 국어 함수 출력 (한글 누수 0)
        LK = json.loads(pg.evaluate(r"""() => { const out = {}; const f = window.jb347Flights; const d = window.jb360FlightsDetail;
          ['ko','en','ja','zh','th','vi','es'].forEach(function(lg){ try{ localStorage.setItem('ui_lang_v1', lg); }catch(e){}
            out[lg] = { dep: f.t('dep', {t:'21:10'}), arr: f.t('arr', {t:'00:45'}), dur: f.fmtDuration(275), avg: f.t('avg', {p:(lg==='ko' ? '421,133원' : '$316')}),
              title: d.t('alertTitle'), set: d.t('alertSet'), later: d.t('later'), toast: d.t('savedToast'), head: d.t('settingsHead'), book: d.t('book') }; });
          try{ localStorage.setItem('ui_lang_v1', 'ko'); }catch(e){}
          return JSON.stringify(out); }"""))
        ok7pw = all(isinstance(v, dict) and all(v.values()) for v in LK.values())
        for lg in LANGS:
            if lg != 'ko' and HANGUL.search(' '.join(LK[lg].values())):
                ok7pw = False
        check('PW 390: 7개 국어 표기 — dep/arr/소요/평균/알림 제목·버튼·토스트·설정 제목·예약하기 모두 각 언어로 · 비한국어 한글 0',
              ok7pw and LK['ko']['dur'] == '4시간 35분' and LK['en']['dur'] == '4h 35m' and LK['ja']['dur'] == '4時間35分'
              and LK['zh']['dur'] == '4小时35分' and LK['es']['dur'] == '4 h 35 min' and LK['ko']['book'] == '예약하기 →'
              and LK['en']['book'] == 'Book →' and LK['ja']['book'] == '予約する →', LK.get('en'))
        check('PW 390 EN pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ============ E. 빈 상태 + 새로고침 · 필드 없는 딜 폴백 · 알림 탭(jb360OpenFlights) ============
        ctx, pg, errs, cfgF = fresh(360, 'ko', 'light', deals_resp=DEALS_LOW_ONLY)
        pg.evaluate("() => { window.jb347Flights.open('PUS'); }")
        pg.wait_for_timeout(1100)
        EM = json.loads(pg.evaluate(r"""() => { const s = document.getElementById('v347DealsStatus'); const rb = document.getElementById('v347DealsEmptyRefresh');
          return JSON.stringify({ n: document.querySelectorAll('.v347ddeal').length, err: s ? s.getAttribute('data-v347-err') : '', txt: s ? s.textContent : '',
            ref: rb ? rb.textContent : '', bellVis: (document.getElementById('v347DealsBell')||{}).style ? document.getElementById('v347DealsBell').style.display : '',
            overflow: document.documentElement.scrollWidth > window.innerWidth }); }"""))
        check('PW 360 라이트: 20% 미만/null 뿐 → 카드 0장 · 빈 상태 `지금은 뚝 떨어진 특가가 없어요` + 🔄 새로고침 버튼 · 🔔 숨김 · 넘침 0',
              EM['n'] == 0 and EM['err'] == 'empty' and EM['txt'] == '지금은 뚝 떨어진 특가가 없어요'
              and EM['ref'] == '🔄 새로고침' and EM['bellVis'] == 'none' and not EM['overflow'], EM)
        nBefore = len(cfgF['deal_urls'])
        pg.evaluate("() => { document.getElementById('v347DealsEmptyRefresh').click(); }")
        pg.wait_for_timeout(600)
        check('PW 360: 빈 상태 새로고침 버튼 탭 → /flights/deals 다시 요청(locale=ko)',
              len(cfgF['deal_urls']) > nBefore and 'locale=ko' in cfgF['deal_urls'][-1], cfgF['deal_urls'][-1:])
        pg.screenshot(path=os.path.join(SHOTS, 'v360_360_light_empty.png'))
        ctx.close()

        ctx, pg, errs, cfgG = fresh(390, 'ko', 'dark', deals_resp=DEALS_LEGACY)
        pg.evaluate("() => { window.jb347Flights.open('PUS'); }")
        pg.wait_for_timeout(1100)
        G0 = json.loads(pg.evaluate(r"""() => JSON.stringify({ n: document.querySelectorAll('.v347ddeal').length,
          times: document.querySelectorAll('.v347dtimes').length, avg: document.querySelectorAll('.v347davg').length,
          price: Array.from(document.querySelectorAll('.v347dprice')).map(x => x.textContent),
          meta: Array.from(document.querySelectorAll('.v347dmeta')).map(x => x.textContent) })"""))
        pg.evaluate("() => { document.querySelector('.v347ddeal[data-v347-deal=\"BKK\"]').click(); }")
        pg.wait_for_timeout(400)
        G1 = json.loads(pg.evaluate(r"""() => JSON.stringify({ open: !document.getElementById('v360Detail').hidden, title: document.getElementById('v360dsTitle').textContent,
          chips: document.querySelectorAll('.v360dsChip').length, times: document.querySelectorAll('.v360dsTimes').length,
          air: document.querySelectorAll('.v360dsAir').length, avg: document.querySelectorAll('.v360dsAvg').length,
          drop: document.querySelectorAll('.v360dsDrop').length, price: (document.querySelector('.v360dsPrice')||{}).textContent || '',
          book: (document.querySelector('.v360dsBtn.book')||{}).textContent || '', overflow: document.documentElement.scrollWidth > window.innerWidth })"""))
        check('PW 390: 새 필드 없는 응답(구 워커) → 목록 2장 그대로(시각·평균 줄 없음) · 상세 시트도 시각/항공사/평균 줄 숨김 · 칩 1개 · 가격 129,000원 · 예약하기',
              G0['n'] == 2 and G0['times'] == 0 and G0['avg'] == 0 and G0['price'] == ['129,000원', '219,000원']
              and G1['open'] and G1['title'] == '부산 ⇄ 방콕' and G1['chips'] == 1 and G1['times'] == 0 and G1['air'] == 0
              and G1['avg'] == 0 and G1['drop'] == 0 and G1['price'] == '129,000원' and G1['book'] == '예약하기 →' and not G1['overflow'], (G0, G1))
        pg.screenshot(path=os.path.join(SHOTS, 'v360_390_dark_detail_legacy.png'))
        # 알림 탭 → jb360OpenFlights(origin, dest, departDate) → 목록 + 상세 열기
        pg.evaluate("() => { window.jb347Flights.close(); document.getElementById('v360Detail').hidden = true; window.jb360OpenFlights('PUS', 'DAD', '2027-02-10'); }")
        pg.wait_for_timeout(1300)
        G2 = json.loads(pg.evaluate("() => JSON.stringify({ detail: !document.getElementById('v360Detail').hidden, title: (document.getElementById('v360dsTitle')||{}).textContent || '', price: (document.querySelector('.v360dsPrice')||{}).textContent || '' })"))
        check('PW 390: 알림 탭 jb360OpenFlights(PUS, DAD, 2027-02-10) → 특가 목록 + 다낭 상세 시트 열기 (219,000원)',
              G2['detail'] and G2['title'] == '부산 ⇄ 다낭' and G2['price'] == '219,000원', G2)
        check('PW 390 폴백·알림탭 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        browser.close()
except Exception as exc:  # noqa: BLE001
    import traceback
    traceback.print_exc()
    check('Playwright 섹션 실행', False, str(exc)[:300])

# ======================================================================
print('\n=== v360 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
print('SHOTS:', SHOTS)
if fails:
    print('FAIL 목록:', ', '.join(fails))
