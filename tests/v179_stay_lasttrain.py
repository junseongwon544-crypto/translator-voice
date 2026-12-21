# -*- coding: utf-8 -*-
"""v179 검사 — ① 🚇 숙소 막차 목적지 = 오늘의 숙소 자동 (수동 입력·📍 현재 위치를 숙소로 버튼 제거)
            ② 🏨 일차 탭 꾹 누르기(약 500~550ms 롱프레스) → 그 일차를 오늘의 숙소로 지정
               · 짧은 탭은 그대로 그 일차 보기 · 토스트 + 📌 오늘 배지 · 막차 창 열려 있으면 목적지 즉시 갱신
            ③ versionCode 179 / versionName 1.8.1 동기화

  python3 tests/v179_stay_lasttrain.py [index.html 경로]
"""
import json
import os
import re
import sys

import esprima
import quickjs

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
DEFAULT = os.path.join(ROOT, 'index.html')
path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
html = open(path, encoding='utf-8').read()
try:
    import v290_testlib as _v290tl
    html = _v290tl.inline_modules(html)
except Exception:
    pass
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')
GRADLE = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
CSS = html[html.index('<style>'):html.index('</style>')]

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-38s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-38s %s' % (name, detail))


def block(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i)
    if j < 0:
        return src[i:]
    return src[i:j + len(b)]


def cut(a, b, src=None):
    """a 부터 b 직전까지 (b 제외)"""
    src = html if src is None else src
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i)
    return src[i:j] if j >= 0 else src[i:]


def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        return ''
    j = src.find('{', i)
    depth, k, in_str = 0, j, None
    while k < len(src):
        c = src[k]
        if in_str:
            if c == '\\':
                k += 2
                continue
            if c == in_str:
                in_str = None
        elif c in '\'"`':
            in_str = c
        elif c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[i:k + 1]
        k += 1
    return ''


LT_MK = block('<div id="lastTrainModal"', '<!-- ==== /v168 🚇 숙소 막차 ==== -->')
V168_HEAD = cut('  var JB168_LODG_KEY = ', '  /* ---- 14 🛂 입국신고서 · 숙소복사 ---- */')
V168_LT = cut('  /* ---- 15 🚇 숙소 막차 카운트다운 ---- */', '  /* ---- 16 ⛈️ 비 올 때 실내 피신처')
JS169 = block('/* ==== v169 🔒 오프라인 서류 금고 · ⭐ 평점 4.5+ 주변 (PRO) ====',
              '/* ==== /v169 🔒 서류 금고 · ⭐ 평점 4.5+ 주변 ==== */')
_i171 = html.find('/* ==== v171 🗂️ 서류 금고 4칸')
_j171 = html.find('  /* ==== /v171 🗂️ 서류 금고 4칸', _i171)
JS171 = html[_i171:_j171] if _i171 >= 0 and _j171 > _i171 else ''
CSS179 = block('/* ==== v179 css', '/* ==== /v179 css ==== */')
CSS179_AIR = block('/* ==== v179 css(a)', '/* ==== /v179 css 공항 ==== */')
_iRet = html.find('/* ==== v179 🛬 리턴 티켓')
_jRet = html.find('/* ==== /v179 🛬 리턴 티켓', _iRet)
JS_RET = html[_iRet:_jRet] if _iRet >= 0 and _jRet > _iRet else ''
DICT_PART = cut('var V160_T = {', '  };\n  var V160_LANGS')
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
KTS = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'MainActivity.kt'), encoding='utf-8').read()
RCV_PATH = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'LastTrainAlarmReceiver.kt')
RCV = open(RCV_PATH, encoding='utf-8').read() if os.path.exists(RCV_PATH) else ''
MANIFEST = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml'), encoding='utf-8').read()

print('v179 검사 —', path)

# =====================================================================
# ① 정적 — 숙소 막차 오늘의 숙소 자동
# =====================================================================
print('\n[① 🚇 숙소 막차 — 오늘의 숙소 자동]')
check('mk_no_usehere', 'id="ltUseHereBtn"' not in LT_MK and "v168El('ltUseHereBtn')" not in V168_LT
      and 'function ltUseHere(' not in V168_LT, '#ltUseHereBtn 제거 (마크업 + 스크립트)')
check('mk_no_manual_input', all(('id="%s"' % x) not in LT_MK for x in ['ltPlace', 'ltSavePlaceBtn', 'ltGeoBtn'])
      and 'ltSavePlace(' not in V168_LT and 'ltUseHere(' not in V168_LT,
      '수동 숙소 입력칸·저장·숙소 위치 찾기 버튼 제거')
check('mk_stay_card', 'id="ltStayInfo"' in LT_MK and 'id="ltPlaceNote"' in LT_MK
      and 'id="ltCountdown"' in LT_MK and '오늘의 숙소' in LT_MK, '오늘의 숙소 자동 카드 + 카운트다운 유지')
check('mk_hint_longpress', '🚇 지하철' in LT_MK and '🚌 버스' in LT_MK and '도시 평균' in LT_MK
      and '🚇🚌 숙소 막차' in LT_MK, '제목·안내 — 🚇 지하철 · 🚌 버스 막차 기준 (도시 평균 안내)')
lt_res = func_src(V168_LT, 'ltResolve')
check('js_resolve_today', 'v169TodayHotel' in func_src(V168_LT, 'ltStayPick')
      and 'v169ApplyToday' in lt_res and 'jbTaxiGeocode' in lt_res
      and 'ltPlace' not in lt_res.replace('ltPlaceNote', ''), 'ltResolve → 오늘의 숙소(v169TodayHotel · v169ApplyToday) 기준')
check('js_stay_paint', 'v169DayLabel' in func_src(V168_LT, 'ltPaintStay')
      and 'v169WhyTag' in func_src(V168_LT, 'ltPaintStay')
      and 'v169Pinned' not in func_src(V168_LT, 'ltPaintStay'), '오늘의 숙소 카드 — 일차 배지 · 이유 태그')
check('js_route_no_input', 'ltState.place' in func_src(V168_LT, 'ltRouteUrl')
      and 'v168FieldVal' not in func_src(V168_LT, 'ltRouteUrl'), '경로 URL 은 ltState.place 사용')
check('js_no_ltwire_removed', all(("v168El('%s')" % x) not in V168_LT for x in ['ltUseHereBtn', 'ltSavePlaceBtn', 'ltGeoBtn'])
      and 'ltWire' in V168_LT, 'ltWire 에 제거된 버튼 배선 없음')
check('css_stay_card', '.ltstay' in CSS179 and '.ltstay_day' in CSS179 and '.ltstay_name' in CSS179,
      'v179 css — 오늘의 숙소 카드')

# =====================================================================
# ①-b 정적 — 🚇 지하철 / 🚌 버스 나눔 · 출발지 선택 · 🔔 1시간 전 알림
# =====================================================================
print('\n[①-b 지하철·버스 나눔 · 출발지 선택 · 🔔 알림]')
check('mk_two_rows', 'id="ltRowSubway"' in LT_MK and 'id="ltRowBus"' in LT_MK
      and 'id="ltCountdown"' in LT_MK and 'id="ltBusCountdown"' in LT_MK and 'id="ltBusCustomTime"' in LT_MK,
      '🚇 지하철 · 🚌 버스 두 줄 + 각각 직접 지정')
check('mk_two_route_btns', 'id="ltSubwayBtn"' in LT_MK and 'id="ltBusBtn"' in LT_MK
      and '🚇 지하철 경로 (구글 지도)' in LT_MK and '🚌 버스 경로 (구글 지도)' in LT_MK
      and 'id="ltRouteBtn"' not in LT_MK, '지하철 / 버스 경로 버튼 두 개')
check('js_route_mode', "transit_mode=bus" in V168_LT and "transit_mode=subway" in V168_LT
      and "travelmode=transit" in V168_LT and 'function ltRouteUrl(mode)' in V168_LT,
      '구글 지도 travelmode=transit + transit_mode(subway|bus)')
check('js_city_bus', all((k + ':{') in V168_LT and (k + '}') not in V168_LT for k in ['KR', 'TH', 'JP'])
      and "bus:'23" in V168_LT and 'busNote' in V168_LT, '도시별 지하철·버스 평균 막차 시각·안내')
check('js_remain_bus', 'function ltRemainSecFor(' in V168_LT and 'function ltRemainSecBus(' in V168_LT
      and 'ltRemainSecFor(\'bus\')' in func_src(V168_LT, 'ltPaint'), '버스 막차 남은 시간 따로 계산')
check('mk_origin', 'id="ltOriginHereBtn"' in LT_MK and 'id="ltOriginPickBtn"' in LT_MK
      and 'id="ltOriginInput"' in LT_MK and 'id="ltOriginSearchBtn"' in LT_MK and 'id="ltOriginFindRow"' in LT_MK,
      '출발지 — 기본 현재 위치(GPS) · 직접 입력·검색')
check('js_origin', 'function ltOriginSearch(' in V168_LT and 'function ltOriginUseHere(' in V168_LT
      and 'function ltGetOrigin(' in V168_LT and 'ltOriginMode = \'gps\'' in V168_LT,
      '출발지 검색·현재 위치 복귀 · 열 때마다 GPS 기본')
check('js_no_clock_now', '현재 시각' not in V168_LT and "현지 기준" not in V168_LT
      and 'ltLocalSecs' in V168_LT, '현재 시각 표시 없음 (남은 시간·거리·소요 시간만)')
check('js_travel_modes', 'subMin' in V168_LT and 'busMin' in V168_LT
      and '🚇 지하철 약' in V168_LT and '🚌 버스 약' in V168_LT, '지하철/버스 예상 소요 시간 표시')
check('mk_alarm', 'id="ltAlarmToggle"' in LT_MK and 'id="ltAlarmInfo"' in LT_MK
      and '🔔 출발 1시간 전 알림' in LT_MK and 'aria-pressed="false"' in LT_MK, '🔔 출발 1시간 전 알림 토글 (기본 OFF)')
check('js_alarm_plan', 'function ltAlarmPlan(' in V168_LT and 'deadlineDelta - 3600' in V168_LT
      and 'function ltAlarmToggle(' in V168_LT and 'alarmOn' in V168_LT, '마지노선 1시간 전 알림 계획 · 토글 저장')
check('js_alarm_web', 'function ltAlarmWebSchedule(' in V168_LT and 'function ltAlarmFireWeb(' in V168_LT
      and 'Notification.permission' in V168_LT and 'setTimeout' in V168_LT, '웹 폴백 — 열린 상태 타이머 + Web Notification/토스트')
check('js_alarm_native', 'setLastTrainAlarm' in V168_LT and 'cancelLastTrainAlarm' in V168_LT
      and 'v179AlarmNotif' in V168_LT, '앱 브리지 — AndroidNative.setLastTrainAlarm · cancelLastTrainAlarm')
check('native_wrapper', 'Native.setLastTrainAlarm = function' in html and 'Native.cancelLastTrainAlarm = function' in html
      and "B.setLastTrainAlarm" in html and 'B.cancelLastTrainAlarm' in html, 'window.AndroidNative 래퍼 연결')
check('kt_alarm_api', all(x in KTS for x in ['fun setLastTrainAlarm(', 'fun cancelLastTrainAlarm(', 'fun hasNotificationPermission(',
      'Manifest.permission.POST_NOTIFICATIONS', 'AlarmManager', 'REQUEST_LT'.replace('REQUEST_LT', 'REQ_LT_ALARM'),
      'NotificationManagerCompat', 'setExactAndAllowWhileIdle', 'setAndAllowWhileIdle']), 'MainActivity — AlarmManager · POST_NOTIFICATIONS · 취소')
check('kt_receiver', os.path.exists(RCV_PATH) and 'class LastTrainAlarmReceiver' in RCV
      and 'BroadcastReceiver()' in RCV and 'NotificationCompat.Builder' in RCV
      and 'PendingIntent.getActivity' in RCV and 'MainActivity::class.java' in RCV
      and '🚇🚌 숙소 막차 출발 1시간 전이에요! 지금 준비하세요' in RCV, 'BroadcastReceiver + NotificationCompat + 탭하면 앱 열림')
check('manifest_alarm', 'android.permission.POST_NOTIFICATIONS' in MANIFEST
      and 'android:name=".LastTrainAlarmReceiver"' in MANIFEST and 'exported="false"' in MANIFEST.split('LastTrainAlarmReceiver')[1][:120],
      '매니페스트 — POST_NOTIFICATIONS 권한 + 리시버')
check('css_alarm', '.ltmode{' in CSS179 and '.ltalarm_tog' in CSS179 and '.ltorigin{' in CSS179,
      'v179 css — 지하철/버스 두 줄 · 출발지 · 알림 토글')

# =====================================================================
# ② 정적 — 일차 탭 롱프레스
# =====================================================================
print('\n[② 🏨 일차 탭 꾹 누르기(롱프레스)]')
m = re.search(r'var V171_LONGPRESS_MS\s*=\s*(\d+)', JS171)
ms = int(m.group(1)) if m else 0
check('js_longpress_ms', 500 <= ms <= 550, 'V171_LONGPRESS_MS = %s (500~550ms)' % ms)
lp = func_src(JS171, 'v171DayLongPress')
check('js_longpress_pin', 'v169Pin' in lp and 'v171HotelOfDay' in lp and 'v171Toast' in lp,
      '롱프레스 → 그 일차 숙소를 v169Pin 으로 오늘의 숙소 지정 + 토스트')
check('js_longpress_no_hotel', 'v179DayNoHotel' in lp, '숙소 없는 일차는 안내 토스트')
tabs = func_src(JS171, 'v171PaintDayTabs')
check('js_tab_badge', 'data-v171today' in tabs and 'v171tabpin' in tabs and 'v171TodayDayNo' in tabs,
      '오늘의 숙소 일차 탭에 📌 오늘 배지')
check('js_tab_hint', 'v179DayLongHint' in tabs and 'title=' in tabs, '탭에 꾹 누르기 안내(title·aria)')
wire = cut('var tabsEl = v171El(\'vaultDayTabs\')', "// 하루 사진 등록 (AI 자동 인식)", JS171)
check('js_wire_events', 'pointerdown' in wire and 'touchstart' in wire and 'mousedown' in wire
      and 'pointerup' in wire and 'touchend' in wire and 'contextmenu' in wire,
      'pointer/touch/mouse 누름·뗌 + contextmenu 막기')
check('js_wire_click_guard', 'v171LpFired' in wire and 'v171DayTap(Number(tab))' in wire,
      '롱프레스 뒤 따라오는 click 무시 · 짧은 탭은 그대로 보기')
check('js_wire_move_cancel', 'lpMove' in wire and '> 12' in wire, '12px 넘게 움직이면 롱프레스 취소')
check('css_touch_callout', '-webkit-touch-callout:none' in CSS179 and 'user-select:none' in CSS179
      and 'touch-action:manipulation' in CSS179, '안드로이드 길게 누르기 메뉴·글자 선택 차단 css')
check('js_export', 'dayLongPress:v171DayLongPress' in JS171 and 'todayDayNo:v171TodayDayNo' in JS171,
      'jb171 에 dayLongPress · todayDayNo 공개')
# 사전 — 새 문구 7개 언어
bad = []
for key in ['v179LtNoStay', 'v179PinnedFmt', 'v179DayNoHotel', 'v179DayLongHint', 'v179TodayBadge']:
    mm = re.search(r'\n    %s:\{([^\n]*)\}' % key, DICT_PART)
    if not mm:
        bad.append(key)
        continue
    for L in LANGS:
        if not re.search(r'(?:^|, )%s:' % L, mm.group(1)):
            bad.append(key + ':' + L)
check('dict_v179_7langs', not bad, 'v179 문구 5개 × 7개 언어 ' + (', '.join(bad) if bad else ''))

# =====================================================================
# ②-b 정적 — 🛬 리턴 티켓 · 출국심사 모드 · 공항 혼잡도 연동
# =====================================================================
print('\n[②-b 🛬 리턴 티켓 · 출국심사 모드 · 공항 연동]')
AP_MK = block('<div id="airportModal"', '<!-- ==== /v163 🛫 공항 혼잡도 ==== -->')
ALL_MK = block('<div id="vaultAllModal"', '<!-- ==== /v169 🪪 입국·체크인 서류 한 번에 보기 ==== -->')
AIR_MK = block('<button type="button" class="aigridbtn v180air" id="hubAirportBtn"', '</button>')
check('mk_return_btn', 'id="airportReturnShotBtn"' in AP_MK and 'id="airportReturnInput"' in AP_MK
      and '🛬 리턴 티켓 등록' in AP_MK and 'id="airportShotBtn"' in AP_MK, '공항 혼잡도 창 — 🛬 리턴 티켓 등록 (출발 티켓 옆)')
check('mk_mode_row', 'id="airportModeOutBtn"' in AP_MK and 'id="airportModeRetBtn"' in AP_MK
      and 'id="apLinkedInfo"' in AP_MK, '출발/리턴 모드 전환 버튼 + 연동 안내')
check('mk_return_form', 'id="apReturnForm"' in AP_MK and 'id="apRetFlight"' in AP_MK and 'id="apRetFrom"' in AP_MK
      and 'id="apRetTo"' in AP_MK and 'id="apRetSaveBtn"' in AP_MK, '리턴 티켓 직접 입력·저장')
check('mk_arr_btn', 'id="airportArrBtn"' in AP_MK and 'id="airportArrNote"' in AP_MK, '도착 공항(입국) 혼잡도 버튼')
check('mk_all_secs', 'id="allHotelSec"' in ALL_MK and 'id="allTicketSec"' in ALL_MK and 'id="allEticketNote2"' in ALL_MK,
      '#vaultAllModal — 숙소 카드 숨김용 id · 리턴 티켓 정보줄')
check('js_ret_block', len(JS_RET) > 5000 and all(f in JS_RET for f in ['function v179ReturnAttach(', 'function v179FinishReturn(',
      'function v179ReturnSave(', 'function v179IsReturnMode(', 'function v179SetReturnMode(', 'function v179AirportSync(',
      'function v179ApCodeOf(', 'function v179OpenArrival(', 'function v179MirrorFlights(']), 'v179 리턴 티켓 블록 %d 바이트' % len(JS_RET))
ret_save = func_src(JS_RET, 'v179ReturnSave')
check('js_return_auto_mode', 'm.returnMode = true' in ret_save and 'returnTicket' in ret_save,
      '리턴 티켓 저장 → 자동 returnMode = true')
check('js_mode_switch', 'm.returnMode = !!on' in func_src(JS_RET, 'v179SetReturnMode')
      and 'v179AllBtnRet' in func_src(JS_RET, 'v179ApplyModeUi')
      and 'vaultAllTitle' in func_src(JS_RET, 'v179ApplyModeUi'), '모드 전환 — 🛫 출국심사 한꺼번에 보기/제목 바꾸기')
check('js_ret_ai', 'v173bExtractTicket' in func_src(JS_RET, 'v179ReturnAttach')
      and "v169ImgSave(V179_RET_KEY" in func_src(JS_RET, 'v179ReturnAttach'), '리턴 티켓 사진 IndexedDB(eticket_return) + AI 인식')
allp = func_src(html, 'v169AllPaint')
check('js_all_mode', 'v179IsReturnMode' in allp and 'eticket_return' in allp
      and 'allHotelSec' in allp and 'hidden = ret' in allp and 'v179AllTicketHeadRet' in allp,
      '출국심사 모드 한 번에 보기 — 숙소 카드 숨김 · 리턴 티켓 사진')
vp = func_src(html, 'v171ViewerPaint')
check('js_viewer_mode', 'v179IsReturnMode' in vp and 'eticket_return' in vp and 'ret ? 2 : 4' in vp,
      '미리보기 뷰어 — 출국 모드는 여권+리턴 티켓 2장만')
check('js_airport_auto', 'v179AirportSync(true)' in func_src(html, 'v163ApOpenModal')
      and 'v179AirportPaintExtra' in func_src(html, 'v163ApPaintCard')
      and 'v179MirrorFlights' in func_src(html, 'v173bTicketSave'), '공항 창 열 때 티켓 연동 · 숙소 창 항공권 저장 시 사본')
mir = func_src(JS_RET, 'v179MirrorFlights')
check('js_flights_mirror', 'd.flights' in mir and 'outbound' in mir and 'ret' in mir and 'returnMode' in mir,
      'jb168_lodging_v1.flights 사본 (출발 · 리턴 · 모드)')
check('js_arr_congestion', 'airportArrBtn' in func_src(JS_RET, 'v179AirportPaintExtra')
      and 'v179ArrOpenFmt' in func_src(JS_RET, 'v179AirportPaintExtra')
      and 'v163ApOpen(apRetCode)' in func_src(JS_RET, 'v179OpenArrival'), '도착 공항(입국) 혼잡도 버튼 → 공식 링크')
check('js_dep_congestion', 'v179DepOpenFmt' in func_src(JS_RET, 'v179AirportPaintExtra')
      and 'apRetCode' in func_src(JS_RET, 'v179AirportSync'), '출발·도착 공항 코드 분리')

# =====================================================================
# ②-c 정적 — 🛫 공항 혼잡도 버튼 디자인
# =====================================================================
print('\n[②-c 🛫 공항 혼잡도 큰 칸 디자인]')
check('air_mk_sub', 'class="v179apsub"' in AIR_MK and 'id="hubAirportSub"' in AIR_MK
      and '출발·도착 · 지연·게이트' in AIR_MK, '공항 버튼에 서브 라벨(출발·도착 · 지연·게이트)')
check('air_mk_plane', '🛫' in AIR_MK and 'class="aigicon"' in AIR_MK
      and 'class="hubline1">공항<' in AIR_MK and 'class="hubline2">혼잡도<' in AIR_MK, ' 🛫 큰 아이콘 + 공항/혼잡도 두 줄 유지 (v180: 맨 위 3칸)')
check('air_css_grad', 'linear-gradient(158deg,#38BDF8' in CSS179_AIR and '#1E3A8A' in CSS179_AIR
      and '#1D4ED8' in CSS179_AIR and 'border:2px solid' in CSS179_AIR, '스카이→네이비 그라데이션 + 테두리')
check('air_css_big', 'font-size:24px' in CSS179_AIR and 'font-size:23px' in CSS179_AIR
      and '.v176ico.v176icoLg' in CSS179_AIR and 'width:54px;height:54px' in CSS179_AIR
      and 'font-size:30px' in CSS179_AIR, '제목 24px · 아이콘 30px/54px 확대')
check('air_css_sub', '.v179apsub' in CSS179_AIR and '#E0F2FE' in CSS179_AIR and 'border-radius:999px' in CSS179_AIR,
      '서브 라벨 — 반투명 알약')
check('air_css_dark', 'html[data-theme="dark"] #aiTripRow3 #hubAirportBtn.v176hubair{' in CSS179_AIR,
      '다크 모드 — 깊은 하늘·네이비')
check('air_i18n', "sub('hubAirportBtn', '.v179apsub', 'hubAirportSub')" in html
      and re.search(r'\n    hubAirportSub:\{[^\n]*\}', DICT_PART) is not None, '서브 라벨 7개 국어 배선')

# 사전 — v179 모든 키 + hubAirportSub 7개 언어
allkeys = re.findall(r'\n    (v179[A-Za-z0-9_]+):\{', DICT_PART) + ['hubAirportSub']
bad2 = []
for key in allkeys:
    mm = re.search(r'\n    %s:\{([^\n]*)\}' % key, DICT_PART)
    if not mm:
        bad2.append(key)
        continue
    for L in LANGS:
        if not re.search(r'(?:^|, )%s:' % L, mm.group(1)):
            bad2.append(key + ':' + L)
check('dict_all_v179', len(allkeys) >= 70 and not bad2, 'v179 문구 %d개 × 7개 언어 %s' % (len(allkeys), (', '.join(bad2[:4]) if bad2 else '')))

# =====================================================================
# ②-d 정적 — #photoBox 탭 정리 · 사진 번역 언어 선택 · 📷 카메라 축소
# =====================================================================
print('\n[②-d #photoBox 탭 정리 · 언어 선택 · 카메라 축소]')
PHOTO_MK = block('<div class="photobox" id="photoBox"', '<div class="tail">')
PH = re.sub(r'<!--.*?-->', '', PHOTO_MK, flags=re.S)   # 주석은 빼고 실제 마크업만
check('photo_no_live_part', 'photoModeLive' not in PH and 'photoModePart' not in PH
      and 'photoModeBar' not in PH and 'phmodes' not in PH
      and 'id="photoModeLive"' not in html and 'id="photoModePart"' not in html and 'id="photoModeBar"' not in html,
      '실시간 번역·부분번역 탭 제거 — 전체번역 하나로 단순화 (탭 바 없음)')
check('photo_no_tab_labels', '실시간 번역' not in PH and '부분번역' not in PH and '전체번역' not in PH,
      '탭 글자도 화면에 없음')
check('photo_lang_selects', 'id="photoSrcSel"' in PHOTO_MK and 'id="photoTgtSel"' in PHOTO_MK
      and 'id="photoLangSwapBtn"' in PHOTO_MK and 'id="photoLangRow"' in PHOTO_MK, '원본 → 번역 언어 드롭다운 + ⇄ 버튼')
check('photo_lang_css', '.photolangrow' in html and '.photolangsel' in html and '.photolangswapbtn' in html,
      '사진 언어 줄 css')
pick = func_src(html, 'photoPickLang')
check('photo_lang_pick', 'function photoPickLang(' in html and 'sl = code' in pick and 'tl = code' in pick
      and 'runFullPhotoTranslate(photoSeq)' in pick and 'paintPhotoLangPair' in pick,
      'photoPickLang — 바꾸면 즉시 그 언어로 재번역')
check('photo_lang_wire', 'photoSrcSel' in html and 'photoTgtSel' in html
      and "$('photoSrcSel').addEventListener('change'" in html and "$('photoTgtSel').addEventListener('change'" in html
      and "$('photoLangSwapBtn').addEventListener('click'" in html, '두 select change + ⇄ 배선')
check('photo_lang_fill', 'function photoFillLangSelects(' in html and 'LANGS.concat(ALL_LANGS' in html
      and 'function paintPhotoLangSelects(' in html, '원본·번역 언어 목록 채우기')
check('photo_live_ui_gone', 'photoLiveTimer' in html and "setPhotoMode('full')" in html,
      '기존 실시간 코드는 남아도 UI 로는 못 들어감 (전체번역만)')

check('kt_cam_state', 'override fun onSaveInstanceState' in KTS and 'jb_camera_output_uri' in KTS
      and 'cameraOutputPath' in KTS and 'savedInstanceState?.getString("jb_camera_output_uri")' in KTS,
      'onSaveInstanceState / onCreate — cameraOutputUri 저장·복원')
check('kt_cam_shrink', 'fun shrinkCameraShot(' in KTS and 'inSampleSize' in KTS and 'inJustDecodeBounds' in KTS
      and 'applyShotExifRotation' in KTS and 'TAG_ORIENTATION' in KTS and 'fitShotMaxSide' in KTS
      and '1600' in KTS and 'Bitmap.CompressFormat.JPEG, 85' in KTS and 'shot_small_' in KTS,
      '백그라운드 축소 — inSampleSize · EXIF 정방향 · 최대 1600px · JPEG 85% · shot_small_*.jpg')
check('kt_cam_bg', 'REQ_TAKE_PICTURE -> {' in KTS and 'Thread {' in KTS
      and 'shrinkCameraShot(uri!!, origPath)' in KTS and 'ui.post { finishFileChooser(' in KTS
      and 'catch (t: Throwable)' in KTS, 'REQ_TAKE_PICTURE — 백그라운드 스레드에서 축소 후 finishFileChooser')
check('kt_cam_cleanup', 'origPath' in KTS and 'shot_small_' in KTS and '3L * 1024L * 1024L' in KTS,
      '원본 임시 파일·오래된 축소본 정리 + 큰 원본 fallback 금지(3MB 이하만)')

# =====================================================================
# ③ 실행 검사 (quickjs)
# =====================================================================
print('\n[③ 실행 검사 (quickjs — 오늘의 숙소 · 롱프레스)]')
UI_SRC = block('  var V160_T = {', '  function v160ApplyExtraUi(){')[:-len('  function v160ApplyExtraUi(){')]

HARNESS = r'''
var __els = {}, __toasts = [], __copied = [], __opened = [], __maps = [], __taxiOpen = [], __trainOpen = [];
var __lastSet = null, __prefs = [], __proCalls = [], __timers = [], __tid = 1, __geoReqs = [], __geoCalls = [];
function mkEl(id){
  var e = { id:id, textContent:'', innerHTML:'', hidden:false, value:'', src:'', placeholder:'', style:{}, files:null,
    _cls:{}, _listeners:{}, _attrs:{},
    classList:{ add:function(c){ e._cls[c]=1; }, remove:function(c){ delete e._cls[c]; }, contains:function(c){ return !!e._cls[c]; }, toggle:function(c,f){ if(f===undefined) f=!e._cls[c]; if(f) e._cls[c]=1; else delete e._cls[c]; return !!f; } },
    addEventListener:function(t, fn){ (e._listeners[t] = e._listeners[t] || []).push(fn); },
    removeEventListener:function(){},
    getAttribute:function(k){ return (e._attrs && e._attrs[k] != null) ? e._attrs[k] : null; },
    setAttribute:function(k, v){ e._attrs = e._attrs || {}; e._attrs[k] = String(v); },
    getBoundingClientRect:function(){ return { left:0, top:0, width:46, height:46 }; },
    click:function(){ var l = e._listeners['click'] || []; for(var i=0;i<l.length;i++) l[i]({ target:e }); return true; },
    parentNode:null };
  __els[id] = e; return e;
}
var IDS = ['hubVaultBtn','hubPlacesBtn','vaultModal','vaultTitle','vaultSafeNote','vaultSafeTx','vaultCloseTop','vaultCloseBtn',
 'vaultAllBtn','vaultAllNote','vaultToday','vaultTodayTag','vaultHotels','vaultPassportImg','vaultPassportNote','vaultPassportInput',
 'vaultPassportPickBtn','vaultPassportViewBtn','vaultPassportDelBtn','vaultEticketImg','vaultEticketNote','vaultEticketInput',
 'vaultEticketPickBtn','vaultEticketViewBtn','vaultEticketDelBtn','vaultHDay','vaultHDate','vaultHName','vaultHAddr','vaultHPhone',
 'vaultHPrice','vaultHVoucherInput','vaultHVoucherNote','vaultHVoucherPickBtn','vaultHotelAddBtn','vaultDayHint',
 'vaultDayTabs','vaultDayPhotoBtn','vaultDayPhotoNote','vaultDayPhotoInput','vaultEntryDocsList','vaultEntryDocInput',
 'vaultEntryDocPickBtn','vaultEntryDocNote','vaultEntryDocsHead','vaultPassportHead','vaultEticketHead','vaultHotelsHead',
 'vaultAllModal','vaultAllTitle','vaultAllCloseTop','vaultAllCloseBtn','allPassportImg','allPassportNote','allHotelHead',
 'allHotelDay','allHotelName','allHotelAddr','allHotelPhone','allHotelCopyBtn','allHotelPhoneCopyBtn','allHotelVoucher',
 'allHotelTaxiBtn','allHotelMapBtn','allHotelTrainBtn','allEticketImg','allEticketNote',
 'placesModal','placesTitle','placesHint','placesFoodBtn','placesHotelBtn','placesNote','placesCloseTop','placesCloseBtn','placesUrl',
 'rainFloatIcon','rainWhereModal','rainWhereTitle','rainWhereHint','rainWhereCloseTop','rainWhereStep1','rainWhereStep2',
 'rainWhereStep2Hint','rainWhereKindRow','rainWhereActRow','rainWhereHotelBtn','rainWhereFoodBtn','rainWhereRestBtn',
 'rainWhereCafeBtn','rainWhereTaxiBtn','rainWhereMapBtn','rainWhereBackBtn',
 'v171Viewer','v171ViewClose','v171ViewCount','v171ViewDel','v171ViewStage','v171ViewPrev','v171ViewNext','v171ViewHint',
 'v171ViewDots','v171Slide0','v171Slide1','v171Slide2','v171Slide3',
 'v171SlidePassLabel','v171SlideTicketLabel','v171SlideEntryLabel','v171SlideHotelLabel',
 'v171SlidePassImg','v171SlidePassNone','v171SlideTicketImg','v171SlideTicketNone',
 'v171SlideEntryImg','v171SlideEntryNone','v171SlideEntryTitle','v171SlideHotelImg','v171SlideHotelNone','v171SlideHotelName',
 'floatingBubbleBtn','floatingBubbleDesc',
 'hubLastTrainBtn','ltCloseTop','ltCloseBtn','lastTrainModal','ltStayInfo','ltCitySel','ltCustomTime','ltBusCustomTime',
 'ltBusCountdown','ltBusSub','ltSubBase','ltBusBase','ltHint','ltCustomLabel','ltBusCustomLabel',
 'ltOriginHereBtn','ltOriginPickBtn','ltOriginFindRow','ltOriginInput','ltOriginSearchBtn','ltOriginInfo','ltOriginNote',
 'ltSubwayBtn','ltBusBtn','ltAlarmToggle','ltAlarmInfo','ltAlarmNote',
 'ltTaxiBtn','ltPlaceNote','ltCountdown','ltSub','ltTravel','ltCityNote','ltTitle',
 'entryViewerBtn','allEticketNote2','allPassportHead','allEticketHead','allHotelSec','allTicketSec',
 'airportModal','airportPic','airportOpenBtn','airportArrBtn','airportArrNote','airportHint',
 'airportReturnShotBtn','airportReturnInput','airportModeOutBtn','airportModeRetBtn','airportShotBtn','airportShotInput',
 'apLinkedInfo','apReturnForm','apReturnHead','apRetFlight','apRetDate','apRetFrom','apRetTo','apRetSaveBtn'];
for(var i = 0; i < IDS.length; i++){ var _e = mkEl(IDS[i]); if(/Modal$/.test(IDS[i]) || /^v171Viewer$/.test(IDS[i]) || /^vault/.test(IDS[i]) && /Input$/.test(IDS[i])) _e.hidden = true; }
E('rainFloatIcon').hidden = true; E('rainWhereModal').hidden = true; E('v171Viewer').hidden = true;
E('allHotelSec').hidden = false; E('allTicketSec').hidden = false; E('airportArrBtn').hidden = true; E('apReturnForm').hidden = true;
E('ltOriginFindRow').hidden = true; E('airportModal').hidden = true; E('allEticketNote2').hidden = false;
function E(id){ return __els[id]; }
function $(id){ return __els[id] || null; }
var document = { getElementById:function(id){ return __els[id] || null; },
  body:{ classList:{ add:function(){}, remove:function(){} } },
  addEventListener:function(){}, createElement:function(){ return mkEl('tmp'); } };
function v168El(id){ return document.getElementById(id); }
var window = { innerWidth:360, innerHeight:640,
  jbTaxi:{ setLast:function(e){ __lastSet = e; return true; } } };
var uiLang = 'ko';

/* ---- 진짜 IndexedDB 흉내 (비동기 큐) ---- */
var __q = [], __stores = {};
function later(fn){ __q.push(fn); }
function flush(){ var g = 0; while(__q.length && g++ < 500){ var f = __q.shift(); try{ f(); }catch(e){} } return __q.length; }
var indexedDB = { open:function(name, ver){
  var req = { onupgradeneeded:null, onsuccess:null, onerror:null, onblocked:null, result:null };
  later(function(){
    var db = { name:name, version:ver,
      objectStoreNames:{ _n:{}, contains:function(n){ return !!this._n[n]; } },
      createObjectStore:function(n){ this.objectStoreNames._n[n] = 1; __stores[n] = __stores[n] || {}; return { name:n }; },
      transaction:function(store, mode){
        var tx = { oncomplete:null, onerror:null, onabort:null };
        var st = {
          put:function(o){ var r = {}; later(function(){ __stores[store] = __stores[store] || {};
              __stores[store][o.key] = JSON.parse(JSON.stringify(o));
              if(r.onsuccess) r.onsuccess({ target:{ result:o.key } }); if(tx.oncomplete) tx.oncomplete(); }); return r; },
          get:function(k){ var r = {}; later(function(){ var v = (__stores[store] || {})[k] || null;
              if(r.onsuccess) r.onsuccess({ target:{ result: v ? JSON.parse(JSON.stringify(v)) : null } }); if(tx.oncomplete) tx.oncomplete(); }); return r; },
          'delete':function(k){ var r = {}; later(function(){ if(__stores[store]) delete __stores[store][k];
              if(r.onsuccess) r.onsuccess({ target:{ result:true } }); if(tx.oncomplete) tx.oncomplete(); }); return r; }
        };
        tx.objectStore = function(){ return st; };
        return tx;
      } };
    req.result = db;
    if(!db.objectStoreNames.contains('files') && req.onupgradeneeded) req.onupgradeneeded({ target:{ result:db } });
    if(req.onsuccess) req.onsuccess({ target:{ result:db } });
  });
  return req;
} };

var __ls = {};
var localStorage = { getItem:function(k){ return Object.prototype.hasOwnProperty.call(__ls, k) ? __ls[k] : null; },
  setItem:function(k, v){ __ls[k] = String(v); }, removeItem:function(k){ delete __ls[k]; } };
function aiPrefNative(k, v){ __prefs.push([k, v]); return true; }
function toast(m){ __toasts.push(String(m)); return String(m); }
function copyToClipboard(v){ __copied.push(String(v)); return true; }
function v163Open(u){ __opened.push(String(u)); return true; }
function taxiWeb(u){ __opened.push(String(u)); return true; }
function taxiOpen(cc){ __taxiOpen.push(String(cc || '')); return true; }
function aiOpenMap(q, z){ __maps.push(String(q)); return true; }
function v157MuteSpeech(){ return true; }
var __gate = { allow:true };
function jbRequirePro(f){ __proCalls.push(String(f)); return __gate.allow; }
var __tripOrigin = { lat:13.7563, lon:100.5018, src:'gps' };
function jbTaxiOrigin(cb){ cb(__tripOrigin); }
var __geoMap = {};
function jbTaxiGeocode(q, cb){ __geoCalls.push(String(q)); cb(__geoMap[q] || null); }
function jbHaversineM(a, b, c, d){
  var R = 6371000, p = Math.PI / 180;
  var dLat = (c - a) * p, dLon = (d - b) * p;
  var x = Math.sin(dLat/2)*Math.sin(dLat/2) + Math.cos(a*p)*Math.cos(c*p)*Math.sin(dLon/2)*Math.sin(dLon/2);
  return 2 * R * Math.atan2(Math.sqrt(x), Math.sqrt(1 - x));
}
function jbDistText(m){ m = Number(m); if(!isFinite(m)) return '--'; return m < 1000 ? (Math.round(m) + 'm') : ((m/1000).toFixed(1) + 'km'); }
function v163Cc(){ return 'TH'; }
var wxCc = '';
var HUB_CAPITALS = { TH:{ lat:13.7563, lon:100.5018, ko:'방콕', en:'Bangkok', flag:'🇹🇭' } };
var __fakeTime = '23:00:00';
var Intl = { DateTimeFormat:function(){ return { formatToParts:function(){
  var p = __fakeTime.split(':');
  return [{ type:'hour', value:p[0] }, { type:'minute', value:p[1] }, { type:'second', value:p[2] }]; } }; } };
function setTimeout(fn, ms){ __timers.push({ id:__tid, fn:fn, ms:Number(ms), done:false }); return __tid++; }
function clearTimeout(id){ for(var i=0;i<__timers.length;i++) if(__timers[i].id===id) __timers[i].done = true; }
function fireTimer(ms){
  var list = __timers.slice();
  for(var i=0;i<list.length;i++){ var t=list[i]; if(!t.done && t.ms===ms){ t.done=true; t.fn(); return true; } }
  return false;
}
function setInterval(fn, ms){ return __tid++; }
function clearInterval(){ }
function mkTarget(attrs){ return { getAttribute:function(k){ return (attrs && attrs[k] != null) ? String(attrs[k]) : null; }, parentNode:null }; }
function tabTarget(day){ return { getAttribute:function(k){ return k === 'data-v171tab' ? String(day) : null; }, parentNode:null }; }
function evFire(el, type, ev){ var l = (el && el._listeners && el._listeners[type]) || []; for(var i=0;i<l.length;i++) l[i](ev); return l.length; }
function resizePhoto(file, x, o){ return { then:function(ok){ ok({ dataUrl: String(file && file.__dataUrl || 'data:image/jpeg;base64,FOTO') }); } }; }
var __aiQueue = [], __aiCalls = [];
function callAiProvider(prompt, img, opts){
  __aiCalls.push({ prompt:String(prompt || ''), img:String(img || ''), opts:opts || {} });
  var raw = __aiQueue.length ? __aiQueue.shift() : '{}';
  return { then:function(ok, fail){
    if(raw === '__FAIL__'){ if(fail) fail(new Error('ai_fail')); }
    else if(ok) ok(raw);
    return { then:function(){} };
  } };
}
/* ---- v179 공항 혼잡도 스텁 (v163 여행 허브 블록 대신) ---- */
var HUB_AIRPORTS = [
  { code:'ICN', kr:true, flag:'🇰🇷', name:{ ko:'인천', en:'Incheon' }, url:'https://www.airport.kr/' },
  { code:'BKK', kr:false, flag:'🇹🇭', name:{ ko:'수완나품', en:'Suvarnabhumi' }, url:'https://suvarnabhumiairport.com/' },
  { code:'NRT', kr:false, flag:'🇯🇵', name:{ ko:'나리타', en:'Narita' }, url:'https://www.narita-airport.jp/' }
];
var apLast = null, apCc = '';
function v163ApFind(code){ var c = String(code == null ? '' : code).toUpperCase(); for(var i=0;i<HUB_AIRPORTS.length;i++) if(HUB_AIRPORTS[i].code === c) return HUB_AIRPORTS[i]; return null; }
function v163ApName(a){ return a ? (uiLang === 'ko' ? a.name.ko : a.name.en) : ''; }
function v163ApShort(a){ return a ? (a.flag + ' ' + v163ApName(a) + ' ' + a.code) : ''; }
function v163ApOpen(code){ __opened.push(String(code)); return true; }
var __flightPainted = [];
function v163ApPaintCard(){ if(window.v166FlightPaint && apLast) window.v166FlightPaint(apLast); return true; }
window.v166FlightPaint = function(e){ __flightPainted.push(e && e.flight ? String(e.flight) : ''); };
function v179TestSetNative(st){ window.AndroidNative = st; }
var out = {};
'''

TEST_JS = r'''
__gate.allow = true;
var h1 = v169HotelSave({ day:1, date:'2027-03-01', name:'Hotel One', addr:'1 Sukhumvit Rd, Bangkok', phone:'+66 2 111 1111' });
var h2 = v169HotelSave({ day:2, date:'2027-03-02', name:'Hotel Two', addr:'2 Silom Rd, Bangkok', phone:'+66 2 222 2222' });
var h3 = v169HotelSave({ day:3, date:'2027-03-03', name:'Hotel Three', addr:'3 Sukhumvit Rd, Bangkok', phone:'+66 2 333 3333' });
__geoMap['2 Silom Rd, Bangkok'] = { lat:13.72, lon:100.52, name:'Hotel Two' };
__geoMap['3 Sukhumvit Rd, Bangkok'] = { lat:13.73, lon:100.56, name:'Hotel Three' };

/* ---- ① 숙소 막차: 핀한 2일차 숙소로 자동 계산 ---- */
v169Pin(h2.id);
out.lodg_pin = JSON.parse(localStorage.getItem('jb168_lodging_v1') || '{}');
out.lt_open = ltOpen();
out.lt_modal = E('lastTrainModal').hidden === false;
out.lt_stay_html = E('ltStayInfo').innerHTML;
out.lt_travel = E('ltTravel').textContent;
out.lt_note = E('ltPlaceNote').textContent;
out.lt_route = ltRouteUrl();
out.lt_geo_calls = __geoCalls.slice(0);
out.geo_dest = ltState && ltState.dest ? ltState.dest : null;
var h2b = v169HotelById(h2.id);
out.h2_cached = (h2b && h2b.lat === 13.72 && h2b.lon === 100.52);
ltClose();

/* ---- 핀을 3일차로 바꾸면 막차 목적지도 3일차 숙소로 ---- */
v169Pin(h3.id);
out.lt_open3 = ltOpen();
out.lt_stay_html3 = E('ltStayInfo').innerHTML;
out.lt_route3 = ltRouteUrl();
out.lt_note3 = E('ltPlaceNote').textContent;
ltClose();

/* ---- 좌표를 못 찾은 숙소(수동 지오코딩 실패) — 안내 문구 ---- */
__geoMap['1 Sukhumvit Rd, Bangkok'] = null;
v169Pin(h1.id);
out.lt_open1 = ltOpen();
out.lt_note1 = E('ltPlaceNote').textContent;
out.lt_stay_html1 = E('ltStayInfo').innerHTML;
ltClose();

/* ---- 오늘의 숙소가 하나도 없을 때(기존 수동 숙소도 없음) ---- */
localStorage.removeItem('jb169_vault_meta_v1');
localStorage.removeItem('jb168_lodging_v1');
out.lt_open0 = ltOpen();
out.lt_stay_none = E('ltStayInfo').innerHTML;
out.lt_note0 = E('ltPlaceNote').textContent;
out.lt_route0 = ltRouteUrl();
ltClose();

/* ---- 다시 숙소 3개 등록 (롱프레스 검사용) ---- */
h1 = v169HotelSave({ day:1, date:'2027-03-01', name:'Hotel One', addr:'1 Sukhumvit Rd, Bangkok', phone:'+66 2 111 1111' });
h2 = v169HotelSave({ day:2, date:'2027-03-02', name:'Hotel Two', addr:'2 Silom Rd, Bangkok', phone:'+66 2 222 2222' });
h3 = v169HotelSave({ day:3, date:'2027-03-03', name:'Hotel Three', addr:'3 Sukhumvit Rd, Bangkok', phone:'+66 2 333 3333' });
__geoMap['1 Sukhumvit Rd, Bangkok'] = { lat:13.71, lon:100.50, name:'Hotel One' };
__geoMap['2 Silom Rd, Bangkok'] = { lat:13.72, lon:100.52, name:'Hotel Two' };
v169Pin(h2.id);
v171PaintVault();
out.tab_html_before = E('vaultDayTabs').innerHTML;

/* ---- ② 롱프레스: 1일차 탭을 520ms 꾹 ---- */
__toasts = [];
evFire(E('vaultDayTabs'), 'pointerdown', { target:tabTarget(1), clientX:20, clientY:20 });
out.lp_timer_set = !!v171LpTimer;
fireTimer(520);
flush();
out.lp1_pin = JSON.parse(localStorage.getItem('jb169_vault_meta_v1') || '{}').pin;
out.lp1_h1id = h1.id;
out.lp1_today = v169TodayHotel();
out.lp1_lodg = JSON.parse(localStorage.getItem('jb168_lodging_v1') || '{}');
out.lp1_toast = __toasts[__toasts.length - 1] || '';
out.lp1_sel = v171SelDay;
out.lp1_tab_html = E('vaultDayTabs').innerHTML;

/* 롱프레스 뒤 따라오는 click 은 무시 (짧은 탭으로 넘어가지 않는다) */
evFire(E('vaultDayTabs'), 'click', { target:tabTarget(3) });
out.lp1_trailing_click_sel = v171SelDay;
out.lp1_trailing_pin = JSON.parse(localStorage.getItem('jb169_vault_meta_v1') || '{}').pin;

/* 짧은 탭은 그대로 그 일차 내용 보기 — 선택만 바뀌고 오늘의 숙소는 그대로 */
evFire(E('vaultDayTabs'), 'click', { target:tabTarget(3) });
out.tap3_sel = v171SelDay;
out.tap3_pin = JSON.parse(localStorage.getItem('jb169_vault_meta_v1') || '{}').pin;
out.tap3_form = E('vaultHName').value;

/* 움직이면 취소 — 1일차 탭을 누른 채 30px 움직이면 롱프레스 아님 */
__toasts = [];
evFire(E('vaultDayTabs'), 'pointerdown', { target:tabTarget(2), clientX:20, clientY:20 });
evFire(E('vaultDayTabs'), 'pointermove', { target:tabTarget(2), clientX:55, clientY:20 });
out.lp_move_timer = !!v171LpTimer;
fireTimer(520);
out.lp_move_pin = JSON.parse(localStorage.getItem('jb169_vault_meta_v1') || '{}').pin;
out.lp_move_h1id = h1.id;
out.lp_move_sel = v171SelDay;

/* 뗐을 때도 취소 */
evFire(E('vaultDayTabs'), 'touchstart', { target:tabTarget(2), touches:[{ clientX:10, clientY:10 }] });
evFire(E('vaultDayTabs'), 'touchend', { target:tabTarget(2), changedTouches:[{ clientX:10, clientY:10 }] });
out.lp_up_timer = !!v171LpTimer;
fireTimer(520);
out.lp_up_pin = JSON.parse(localStorage.getItem('jb169_vault_meta_v1') || '{}').pin;
out.lp_up_h1id = h1.id;

/* touchstart 롱프레스(안드로이드 WebView 경로) — 2일차 → 오늘의 숙소 (지금 핀은 2일차지만 1일차로 바꿔 본다) */
v169Pin(h2.id);
__toasts = [];
evFire(E('vaultDayTabs'), 'touchstart', { target:tabTarget(1), touches:[{ clientX:10, clientY:10 }] });
fireTimer(520);
flush();
out.lp_touch_pin = JSON.parse(localStorage.getItem('jb169_vault_meta_v1') || '{}').pin;
out.lp_touch_h1 = h1.id;
out.lp_touch_toast = __toasts[__toasts.length - 1] || '';

/* contextmenu 는 막는다 (안드로이드 길게 누르기 메뉴 방지) */
var __ctxPrevented = false;
evFire(E('vaultDayTabs'), 'contextmenu', { target:tabTarget(1), preventDefault:function(){ __ctxPrevented = true; } });
out.ctx_prevented = __ctxPrevented;

/* 숙소가 없는 일차(4일차) 롱프레스 → 안내 토스트만, 핀 유지 */
v171DayAdd();
__toasts = [];
out.lp4_ret = v171DayLongPress(4);
out.lp4_toast = __toasts[__toasts.length - 1] || '';
out.lp4_pin = JSON.parse(localStorage.getItem('jb169_vault_meta_v1') || '{}').pin;

/* 막차 창이 열려 있으면 롱프레스로 목적지가 바로 바뀐다 */
v169Pin(h2.id);
__geoMap['3 Sukhumvit Rd, Bangkok'] = { lat:13.73, lon:100.56, name:'Hotel Three' };
out.lt2_open = ltOpen();
out.lt2_route_before = ltRouteUrl();
__toasts = [];
v171DayLongPress(3);
flush();
out.lt2_route_after = ltRouteUrl();
out.lt2_stay_after = E('ltStayInfo').innerHTML;
out.lt2_tab_today = E('vaultDayTabs').innerHTML;
ltClose();

/* ---- ③ 오늘의 숙소 카드가 날짜(오늘) 기준일 때도 자동 ---- */
var todayISO = v169TodayISO();
var ht = v169HotelSave({ day:4, date:todayISO, name:'Today Hotel', addr:'4 Rama IV Rd, Bangkok' });
__geoMap['4 Rama IV Rd, Bangkok'] = { lat:13.74, lon:100.53, name:'Today Hotel' };
(function(){ var mm = v169MetaGet(); mm.pin = ''; v169MetaSave(mm); })();
out.lt3_open = ltOpen();
out.lt3_stay = E('ltStayInfo').innerHTML;
out.lt3_route = ltRouteUrl();
out.lt3_todaywhy = v169TodayHotel().why;
ltClose();

/* ================= v179 추가: 🚇 지하철 · 🚌 버스 · 출발지 · 🔔 알림 ================= */
v169Pin(h2.id);
ltClose(); ltOpen();
out.f_sub_cd = E('ltCountdown').textContent;
out.f_bus_cd = E('ltBusCountdown').textContent;
out.f_sub_sub = E('ltSub').textContent;
out.f_bus_sub = E('ltBusSub').textContent;
out.f_city_note = E('ltCityNote').textContent;
out.f_route_sub = ltRouteUrl();
out.f_route_bus = ltRouteUrl('bus');
E('ltBusCustomTime').value = '23:30';
ltCityChange();
out.f_bus_cd2 = E('ltBusCountdown').textContent;
out.f_remain_bus = ltRemainSecBus();
out.f_city_note2 = E('ltCityNote').textContent;
E('ltBusCustomTime').value = '';
ltCityChange();

/* 출발지 — 기본 GPS */
ltClose(); ltOpen();
out.f_origin_default = E('ltOriginInfo').textContent;
out.f_route_gps = ltRouteUrl();
out.f_here_on = E('ltOriginHereBtn').classList.contains('on');
out.f_find_hidden0 = E('ltOriginFindRow').hidden;
E('ltOriginPickBtn').click();
out.f_pick_row_shown = E('ltOriginFindRow').hidden === false;
out.f_pick_hint = E('ltOriginNote').textContent;
E('ltOriginInput').value = 'BTS Asok';
__geoMap['BTS Asok'] = { lat:13.7373, lon:100.5604, name:'BTS Asok' };
E('ltOriginSearchBtn').click();
flush();
out.f_origin_manual = E('ltOriginInfo').textContent;
out.f_origin_travel = E('ltTravel').textContent;
out.f_route_manual = ltRouteUrl();
out.f_route_manual_bus = ltRouteUrl('bus');
out.f_origin_state = (ltState && ltState.origin) ? ltState.origin : null;
E('ltOriginInput').value = '없는 장소';
E('ltOriginSearchBtn').click();
flush();
out.f_origin_fail_note = E('ltOriginNote').textContent;
E('ltOriginHereBtn').click();
flush();
out.f_origin_back = E('ltOriginInfo').textContent;
out.f_route_back = ltRouteUrl();
out.f_find_row_hidden = E('ltOriginFindRow').hidden;

/* 🔔 출발 1시간 전 알림 */
out.f_alarm_off_txt = E('ltAlarmToggle').textContent;
out.f_alarm_aria = E('ltAlarmToggle').getAttribute('aria-pressed');
out.f_alarm_info_off = E('ltAlarmInfo').textContent;
out.f_alarm_settings0 = JSON.parse(localStorage.getItem('jb168_lt_v1') || '{}');
__fakeTime = '21:00:00';
ltPaint();
out.f_alarm_plan = ltAlarmPlan();
__toasts = [];
E('ltAlarmToggle').click();
flush();
out.f_alarm_on_txt = E('ltAlarmToggle').textContent;
out.f_alarm_aria_on = E('ltAlarmToggle').getAttribute('aria-pressed');
out.f_alarm_info_on = E('ltAlarmInfo').textContent;
out.f_alarm_settings = JSON.parse(localStorage.getItem('jb168_lt_v1') || '{}');
out.f_alarm_toast = __toasts[__toasts.length - 1] || '';
out.f_alarm_timer_set = (ltAlarmTimer != null);
out.f_alarm_at = ltSettingsGet().alarmAt || 0;
out.f_now_ms = Date.now();
E('ltAlarmToggle').click();
flush();
out.f_alarm_off2 = JSON.parse(localStorage.getItem('jb168_lt_v1') || '{}');
out.f_alarm_timer_after_off = ltAlarmTimer;
out.f_alarm_toggle_off_txt = E('ltAlarmToggle').textContent;
/* 앱(AndroidNative) 경로 */
var __nativeCalls = [];
window.AndroidNative = {
  setLastTrainAlarm:function(at, title, text){ __nativeCalls.push(['set', at, title, text]); return 'ok'; },
  cancelLastTrainAlarm:function(){ __nativeCalls.push(['cancel']); return true; }
};
__toasts = [];
E('ltAlarmToggle').click();
flush();
out.f_native_calls = __nativeCalls.slice(0);
out.f_native_at = __nativeCalls.length ? __nativeCalls[0][1] : 0;
out.f_native_title = __nativeCalls.length ? __nativeCalls[0][2] : '';
out.f_native_body = __nativeCalls.length ? __nativeCalls[0][3] : '';
out.f_native_toast = __toasts[__toasts.length - 1] || '';
E('ltAlarmToggle').click();
flush();
out.f_native_after_off = __nativeCalls.slice(0);
window.AndroidNative = undefined;
ltClose();

/* ================= v179 추가: 🛬 리턴 티켓 · 출국심사 모드 · 공항 연동 ================= */
(function(){
  var mm = v169MetaGet();
  mm.ticket = { flight:'TG657', date:'2027-03-01', from:'ICN 인천', to:'BKK 방콕' };
  mm.returnTicket = null; mm.returnMode = false;
  v169MetaSave(mm);
})();
v179MirrorFlights();
v169ImgSave('eticket', { dataUrl:'data:image/png;base64,OUTBOUND' }, function(){});
v169ImgSave('eticket_return', { dataUrl:'data:image/png;base64,RETURN' }, function(){});
flush();
out.f_outbound_mode = v179IsReturnMode();
out.f_tickets0 = v179Tickets();
/* 공항 연동 — 출발 티켓(출발 ICN · 도착 BKK) */
v179AirportSync(true); flush();
out.f_ap_out_last = apLast;
out.f_ap_out_retcode = apRetCode;
out.f_ap_out_linked = E('apLinkedInfo').textContent;
out.f_ap_out_dep_btn = E('airportOpenBtn').textContent;
out.f_ap_out_arr_btn = E('airportArrBtn').textContent;
out.f_ap_out_arr_hidden = E('airportArrBtn').hidden;
out.f_ap_out_pic = E('airportPic').src;
out.f_ap_out_note = E('airportArrNote').textContent;
out.f_ap_flight_painted = __flightPainted.slice(0);
__opened = [];
out.f_ap_arr_ret = v179OpenArrival();
out.f_ap_opened = __opened.slice(0);
/* 입국 모드 한꺼번에 보기 */
out.f_all_open0 = vaultAllOpen(); flush();
out.f_all_title0 = E('vaultAllTitle').textContent;
out.f_all_btn0 = E('vaultAllBtn').textContent;
out.f_all_hotel_hidden0 = E('allHotelSec').hidden;
out.f_all_ticket_src0 = E('allEticketImg').src;
out.f_all_ticket_head0 = E('allEticketHead').textContent;
vaultAllClose();
/* 리턴 티켓 등록 → 자동 출국(리턴) 모드 */
__toasts = [];
out.f_ret_rec = v179FinishReturn({ flight:'TG656', date:'2027-03-10', from:'BKK 방콕', to:'ICN 인천' }, '');
flush();
out.f_meta_after_ret = JSON.parse(localStorage.getItem('jb169_vault_meta_v1') || '{}');
out.f_lodg_flights = JSON.parse(localStorage.getItem('jb168_lodging_v1') || '{}').flights;
out.f_all_btn_after = E('vaultAllBtn').textContent;
out.f_all_title_after = E('vaultAllTitle').textContent;
out.f_entry_btn_after = E('entryViewerBtn').textContent;
out.f_ret_toast = __toasts[__toasts.length - 1] || '';
out.f_all_open1 = vaultAllOpen(); flush();
out.f_all_hotel_hidden1 = E('allHotelSec').hidden;
out.f_all_ticket_src1 = E('allEticketImg').src;
out.f_all_ticket_head1 = E('allEticketHead').textContent;
out.f_all_ticket_note2 = E('allEticketNote2').textContent;
out.f_all_pass_head1 = E('allPassportHead').textContent;
vaultAllClose();
/* 공항 연동 — 리턴 티켓(출발 BKK · 도착 ICN) */
v179AirportSync(true); flush();
out.f_ap_ret_last = apLast;
out.f_ap_ret_retcode = apRetCode;
out.f_ap_ret_linked = E('apLinkedInfo').textContent;
out.f_ap_ret_dep_btn = E('airportOpenBtn').textContent;
out.f_ap_ret_arr_btn = E('airportArrBtn').textContent;
out.f_ap_ret_pic = E('airportPic').src;
out.f_ap_ret_form_hidden = E('apReturnForm').hidden;
out.f_ap_ret_form_flight = E('apRetFlight').value;
/* 미리보기 뷰어 — 출국 모드는 여권 + 리턴 티켓 2장만 */
out.f_viewer_open = v171ViewerOpen(0); flush();
out.f_vw_count0 = E('v171ViewCount').textContent;
out.f_vw_s0 = (E('v171Slide0').hidden === false && E('v171Slide1').hidden === true && E('v171Slide2').hidden === true && E('v171Slide3').hidden === true);
out.f_vw_ticket0 = E('v171SlideTicketImg').src;
v171ViewerGo(1); flush();
out.f_vw_count1 = E('v171ViewCount').textContent;
out.f_vw_s1 = (E('v171Slide2').hidden === false && E('v171Slide0').hidden === true && E('v171Slide1').hidden === true && E('v171Slide3').hidden === true);
out.f_vw_ticket1 = E('v171SlideTicketImg').src;
out.f_vw_label1 = E('v171SlideTicketLabel').textContent;
v171ViewerGo(1);
out.f_vw_count2 = E('v171ViewCount').textContent;
v171ViewerClose();
/* 모드 다시 돌리기 — 입국 모드 */
v179SetReturnMode(false, true); flush();
out.f_back_mode = v179IsReturnMode();
out.f_all_btn_back = E('vaultAllBtn').textContent;
out.f_all_open2 = vaultAllOpen(); flush();
out.f_all_hotel_hidden2 = E('allHotelSec').hidden;
out.f_all_ticket_src2 = E('allEticketImg').src;
vaultAllClose();
/* 리턴 티켓 직접 입력 저장 → 다시 출국 모드 */
E('apRetFlight').value = 'TG655'; E('apRetFrom').value = 'BKK'; E('apRetTo').value = 'ICN 인천';
out.f_form_save = v179ReturnSaveForm(); flush();
out.f_form_mode = v179IsReturnMode();
out.f_form_meta = v179Tickets().ret;
out.f_apcode = [v179ApCodeOf('ICN 인천'), v179ApCodeOf('BKK'), v179ApCodeOf('Suvarnabhumi'), v179ApCodeOf('ICN'), v179ApCodeOf('XYZ'), v179ApCodeOf('인천')];

JSON.stringify(out);
'''

JS = HARNESS + UI_SRC + V168_HEAD + V168_LT + JS169 + JS171 + JS_RET + TEST_JS
ctx = quickjs.Context()
res = json.loads(ctx.eval(JS))

check('run_lt_open', res['lt_open'] is True and res['lt_modal'] is True, '숙소 막차 열림')
check('run_lt_stay_2day', 'Hotel Two' in res['lt_stay_html'] and '2일차' in res['lt_stay_html']
      and '직접 고른 숙소' in res['lt_stay_html'] and '2 Silom Rd' in res['lt_stay_html'],
      '핀한 2일차 숙소를 오늘의 숙소 카드로')
check('run_lt_auto_dest', '직선' in res['lt_travel'] and 'Hotel Two' in res['lt_note']
      and 'destination=13.72000,100.52000' in res['lt_route'],
      '2일차 숙소 주소·좌표로 거리·경로 자동 계산')
check('run_lt_geocode_saved', res['lt_geo_calls'] == ['2 Silom Rd, Bangkok'] and res['h2_cached'] is True,
      '숙소 좌표 없으면 지오코딩 → 일차 숙소에 좌표 캐싱')
check('run_lt_pin_change', 'Hotel Three' in res['lt_stay_html3'] and '3일차' in res['lt_stay_html3']
      and 'destination=13.73000,100.56000' in res['lt_route3'],
      '핀 변경 → 목적지도 3일차 숙소로 (이전 좌표 안 씀)')
check('run_lt_geocode_fail', '찾지 못했' in res['lt_note1'] and 'Hotel One' in res['lt_stay_html1'],
      '좌표 못 찾으면 안내 문구 · 카드엔 숙소 이름은 유지')
# v184: 같은 안내가 숙소 카드와 #ltPlaceNote 두 줄로 겹치던 것을 카드 한 줄로 정리했다
check('run_lt_no_stay', '아직 오늘의 숙소가 없어요' in res['lt_stay_none'] and res['lt_note0'].strip() == ''
      and res['lt_route0'] == '', 'v184: 숙소 없으면 카드 한 줄만 · 아래 안내줄은 비움 · 경로 URL 없음')

check('run_lp_timer', res['lp_timer_set'] is True, 'pointerdown → 롱프레스 타이머 시작')
check('run_lp_pin', res['lp1_pin'] == res['lp1_h1id'] and res['lp1_today']['why'] == 'pin'
      and res['lp1_today']['hotel']['name'] == 'Hotel One', '520ms 꾹 → 1일차가 오늘의 숙소(핀)로')
check('run_lp_lodg', res['lp1_lodg'].get('name') == 'Hotel One' and res['lp1_lodg'].get('addr') == '1 Sukhumvit Rd, Bangkok',
      'jb168_lodging_v1 도 1일차 숙소로 즉시 연동')
check('run_lp_toast', '1일차' in (res['lp1_toast'] or '') and '오늘의 숙소' in (res['lp1_toast'] or ''), res['lp1_toast'])
check('run_lp_sel_badge', res['lp1_sel'] == 1 and 'data-v171today="1"' in res['lp1_tab_html']
      and 'v171tabpin' in res['lp1_tab_html'] and '📌' in res['lp1_tab_html'],
      '탭에 📌 오늘 배지 + 그 일차 선택')
check('run_lp_click_guard', res['lp1_trailing_click_sel'] == 1 and res['lp1_trailing_pin'] == res['lp1_h1id'],
      '롱프레스 뒤 따라오는 click 무시')
check('run_tap_select', res['tap3_sel'] == 3 and res['tap3_pin'] == res['lp1_h1id']
      and res['tap3_form'] == 'Hotel Three', '짧은 탭은 그대로 그 일차 보기 (핀 유지)')
check('run_lp_move_cancel', res['lp_move_timer'] is False and res['lp_move_pin'] == res['lp_move_h1id'],
      '누른 채 움직이면 롱프레스 취소 (핀 유지)')
check('run_lp_up_cancel', res['lp_up_timer'] is False and res['lp_up_pin'] == res['lp_up_h1id'],
      '손 떼면 타이머 취소 (핀 유지)')
check('run_lp_touch', res['lp_touch_pin'] == res['lp_touch_h1'] and '1일차' in (res['lp_touch_toast'] or ''),
      'touchstart 경로(안드로이드 WebView)도 롱프레스 동작')
check('run_ctx_prevented', res['ctx_prevented'] is True, 'contextmenu preventDefault')
check('run_lp_no_hotel', res['lp4_ret'] is False and '4일차' in (res['lp4_toast'] or '')
      and '저장된 숙소가 없어요' in (res['lp4_toast'] or '') and res['lp4_pin'] == res['lp_touch_h1'],
      '숙소 없는 일차는 안내 토스트 · 핀 유지')
check('run_lp_lt_refresh', res['lt2_open'] is True
      and 'destination=13.72000,100.52000' in res['lt2_route_before']
      and 'destination=13.73000,100.56000' in res['lt2_route_after']
      and 'Hotel Three' in res['lt2_stay_after'],
      '막차 창 열린 채 롱프레스 → 목적지 즉시 갱신')
check('run_lp_badge_moves', 'data-v171today="1"' in res['lt2_tab_today']
      and re.search(r'data-v171tab="3"[^>]*data-v171today="1"', res['lt2_tab_today']) is not None,
      '📌 배지가 3일차 탭으로 이동')
check('run_today_date_auto', res['lt3_todaywhy'] == 'today' and 'Today Hotel' in res['lt3_stay']
      and 'destination=13.74000,100.53000' in res['lt3_route'],
      '핀이 없어도 오늘 날짜 일차 숙소로 자동 계산')

# ---- 🚇 지하철 · 🚌 버스 두 줄 · 경로 버튼 ----
check('run_two_rows', res['f_sub_cd'] == '막차까지 1시간 남음' and '막차 종료' in res['f_bus_cd'],
      '23:00 방콕 — 지하철 24:00 남음 · 버스 23:00 이미 종료: ' + res['f_sub_cd'] + ' / ' + res['f_bus_cd'])
check('run_two_rows_sub', '지하철' in res['f_sub_sub'] and '24:00' in res['f_sub_sub']
      and '버스' in res['f_bus_sub'] and '23:00' in res['f_bus_sub'], res['f_sub_sub'][:60])
check('run_bus_custom', res['f_remain_bus'] == 1800 and '30분' in res['f_bus_cd2']
      and '버스 직접 지정 23:30' in res['f_city_note2'], res['f_bus_cd2'])
check('run_city_note', '도시 평균' in res['f_city_note'] and '지하철' in res['f_city_note']
      and '버스' in res['f_city_note'], res['f_city_note'][:70])
check('run_route_sub_bus', 'travelmode=transit' in res['f_route_sub'] and 'transit_mode=subway' in res['f_route_sub']
      and 'transit_mode=bus' in res['f_route_bus'] and 'origin=13.75630,100.50180' in res['f_route_sub']
      and 'destination=13.72000,100.52000' in res['f_route_bus'], '지하철/버스 경로 URL')

# ---- 출발지 선택 ----
check('run_origin_default', '지금 내 위치' in res['f_origin_default'] and res['f_here_on'] is True
      and res['f_find_hidden0'] is True and 'origin=13.75630,100.50180' in res['f_route_gps'],
      '기본은 현재 위치(GPS)')
check('run_origin_pick_ui', res['f_pick_row_shown'] is True and '출발지를 입력' in (res['f_pick_hint'] or ''),
      '출발지 직접 입력 → 검색칸 펼침 + 안내')
check('run_origin_manual', 'BTS Asok' in res['f_origin_manual'] and '직접 지정' in res['f_origin_manual']
      and 'BTS Asok' in res['f_origin_travel'] and 'origin=13.73730,100.56040' in res['f_route_manual']
      and 'destination=13.72000,100.52000' in res['f_route_manual_bus']
      and res['f_origin_state'] and res['f_origin_state']['src'] == 'manual',
      '직접 지정한 출발지 → 거리·소요 시간·경로 URL origin 반영')
check('run_origin_fail_note', '찾지 못했' in (res['f_origin_fail_note'] or ''), res['f_origin_fail_note'][:50])
check('run_origin_back', '지금 내 위치' in res['f_origin_back'] and 'origin=13.75630,100.50180' in res['f_route_back']
      and res['f_find_row_hidden'] is True, '📍 현재 위치로 되돌림')

# ---- 🔔 출발 1시간 전 알림 ----
check('run_alarm_default_off', '꺼짐' in res['f_alarm_off_txt'] and res['f_alarm_aria'] == 'false'
      and not res['f_alarm_settings0'].get('alarmOn'), '기본 OFF · aria-pressed=false')
plan = res.get('f_alarm_plan') or {}
check('run_alarm_plan', plan.get('ok') is True and plan.get('kind') == 'bus'
      and plan.get('deadlineClock') == '22:29' and plan.get('alarmClock') == '21:29'
      and plan.get('when') == '오늘 밤' and plan.get('travelMin') == 31,
      '21:00 방콕 — 버스 막차 23:00 − 31분 = 마지노선 22:29 → 알림 21:29 (%s)' % plan.get('alarmClock'))
check('run_alarm_on', '켜짐' in res['f_alarm_on_txt'] and res['f_alarm_aria_on'] == 'true'
      and '21:29' in res['f_alarm_info_on'] and '22:29' in res['f_alarm_info_on']
      and '버스' in res['f_alarm_info_on'], res['f_alarm_info_on'].replace('\n', ' | ')[:90])
check('run_alarm_saved', res['f_alarm_settings'].get('alarmOn') is True and res['f_alarm_at'] > res['f_now_ms']
      and res['f_alarm_timer_set'] is True and '예약' in (res['f_alarm_toast'] or ''),
      '토글 ON 저장(jb168_lt_v1) + 열린 상태 웹 타이머 폴백')
check('run_alarm_off', not res['f_alarm_off2'].get('alarmOn') and not res['f_alarm_off2'].get('alarmAt')
      and res['f_alarm_timer_after_off'] is None and '꺼짐' in res['f_alarm_toggle_off_txt'],
      '토글 OFF → 예약 시각 지우고 타이머 취소')
check('run_alarm_native', res['f_native_calls'] and res['f_native_calls'][0][0] == 'set'
      and res['f_native_at'] > res['f_now_ms'] and '숙소 막차 출발 1시간 전' in res['f_native_title']
      and '22:29' in res['f_native_body'] and '31' in res['f_native_body'], '앱 브리지 — setLastTrainAlarm(epochMs, 제목, 본문)')
check('run_alarm_native_cancel', len(res['f_native_after_off']) >= 2 and res['f_native_after_off'][-1][0] == 'cancel',
      '토글 OFF → cancelLastTrainAlarm')

# ---- 🛬 리턴 티켓 · 출국심사 모드 · 공항 연동 ----
check('run_outbound_mode', res['f_outbound_mode'] is False and res['f_tickets0']['outbound']['flight'] == 'TG657',
      '처음엔 입국(출발) 모드')
check('run_ap_outbound', res['f_ap_out_last']['flight'] == 'TG657' and res['f_ap_out_last']['code'] == 'ICN'
      and res['f_ap_out_retcode'] == 'BKK' and res['f_ap_out_pic'] == 'data:image/png;base64,OUTBOUND'
      and '출발' in res['f_ap_out_dep_btn'] and 'ICN' in res['f_ap_out_dep_btn']
      and '도착' in res['f_ap_out_arr_btn'] and 'BKK' in res['f_ap_out_arr_btn']
      and res['f_ap_out_arr_hidden'] is False and res['f_ap_opened'] == ['BKK'],
      '출발 티켓 연동 — 편명·출발(ICN)/도착(BKK) 공항·사진 + 도착 공항 열기')
check('run_ap_out_flight', 'TG657' in res['f_ap_flight_painted'], '편명 → v166FlightPaint 전달')
check('run_all_normal', res['f_all_open0'] is True and '입국' in res['f_all_title0']
      and '입국' in res['f_all_btn0'] and res['f_all_hotel_hidden0'] is False
      and res['f_all_ticket_src0'] == 'data:image/png;base64,OUTBOUND'
      and 'E-티켓' in res['f_all_ticket_head0'], '입국 모드 한꺼번에 보기 — 여권·숙소·출발 티켓')
check('run_return_auto_mode', res['f_meta_after_ret'].get('returnMode') is True
      and res['f_meta_after_ret']['returnTicket']['flight'] == 'TG656'
      and res['f_meta_after_ret']['returnTicket']['ai'] is True
      and res['f_lodg_flights']['ret']['flight'] == 'TG656' and res['f_lodg_flights']['outbound']['flight'] == 'TG657'
      and res['f_lodg_flights']['returnMode'] is True, '리턴 티켓 등록 → 자동 returnMode · jb168_lodging_v1.flights 사본')
check('run_return_ui', '출국심사' in res['f_all_btn_after'] and '한꺼번에' in res['f_all_btn_after']
      and '출국심사' in res['f_entry_btn_after'] and '출국심사' in res['f_all_title_after']
      and '리턴 티켓' in (res['f_ret_toast'] or ''), res['f_all_btn_after'])
check('run_all_return_hides_hotel', res['f_all_hotel_hidden1'] is True
      and res['f_all_ticket_src1'] == 'data:image/png;base64,RETURN'
      and '리턴 티켓' in res['f_all_ticket_head1'] and 'TG656' in res['f_all_ticket_note2']
      and 'BKK 방콕 → ICN 인천' in res['f_all_ticket_note2'] and '여권' in res['f_all_pass_head1'],
      '출국 모드 — 입국 QR·숙소 카드 숨김 · 리턴 티켓 사진·정보')
check('run_ap_return', res['f_ap_ret_last']['flight'] == 'TG656' and res['f_ap_ret_last']['code'] == 'BKK'
      and res['f_ap_ret_retcode'] == 'ICN' and res['f_ap_ret_pic'] == 'data:image/png;base64,RETURN'
      and '리턴' in res['f_ap_ret_linked'] and 'TG656' in res['f_ap_ret_linked']
      and 'BKK' in res['f_ap_ret_dep_btn'] and 'ICN' in res['f_ap_ret_arr_btn']
      and res['f_ap_ret_form_hidden'] is False and res['f_ap_ret_form_flight'] == 'TG656',
      '리턴 티켓 공항 연동 — 출발 BKK · 도착(입국) ICN · 사진')
check('run_viewer_return', res['f_viewer_open'] is True and res['f_vw_count0'] == '1 / 2' and res['f_vw_s0'] is True
      and res['f_vw_count1'] == '2 / 2' and res['f_vw_s1'] is True
      and res['f_vw_ticket1'] == 'data:image/png;base64,RETURN' and '리턴 티켓' in res['f_vw_label1']
      and res['f_vw_count2'] == '2 / 2', '미리보기 뷰어 — 출국 모드 여권+리턴 티켓 2장만')
check('run_mode_back', res['f_back_mode'] is False and '입국' in res['f_all_btn_back']
      and res['f_all_hotel_hidden2'] is False and res['f_all_ticket_src2'] == 'data:image/png;base64,OUTBOUND',
      '모드 되돌리기 → 입국 모드 (숙소·출발 티켓 복귀)')
check('run_form_save_mode', res['f_form_save'] and res['f_form_mode'] is True
      and res['f_form_meta']['flight'] == 'TG655' and res['f_form_meta']['from'] == 'BKK',
      '리턴 티켓 직접 입력 저장 → 출국 모드 자동 전환')
check('run_apcode', res['f_apcode'] == ['ICN', 'BKK', 'BKK', 'ICN', 'XYZ', 'ICN'], str(res['f_apcode']))

# =====================================================================
# ④ 버전 · 문법 · 동기화
# =====================================================================
print('\n[④ 버전 · 문법 · 동기화]')
check('ver_code', 'versionCode = 184' in GRADLE, 'versionCode 179')
check('ver_name', 'versionName = "1.8.4"' in GRADLE, 'versionName 1.8.1')
check('ver_footer', '<div class="footver">June bee Version 1.8.4</div>' in html
      and 'June bee Version 1.7.8' not in html, '푸터 1.8.1')
check('ver_aitrip', 'id="aiTripVer">June bee Version 1.8.4' in html, '여행비서 격자 버전 표기 1.8.1')
check('ver_dict', "appVersion:{ko:'June bee Version 1.8.4'" in html, 'appVersion 사전 1.8.1')
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
bad_syn = 0
for b in blocks_js:
    try:
        esprima.parseScript(b)
    except Exception:
        bad_syn += 1
check('js_syntax', bad_syn == 0, 'script %d개 문법 통과' % len(blocks_js))
check('same_asset', open(ASSETS, 'rb').read() == open(path, 'rb').read(), 'index.html == assets/index.html')

print('\n%d개 검사 · 실패 %d%s' % (checks[0], len(fails), (' — ' + ', '.join(fails)) if fails else ''))
if fails:
    sys.exit(1)
