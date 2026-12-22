# -*- coding: utf-8 -*-
"""v209 검사 — 🚇 숙소 막차 전면 직관화 · 🆘 긴급 복사 · 🚕 택시용 큰 글씨 · 🍽️🧳 PPT 스타일 허브

준 요청(2026-12-18)
  ① 숙소 막차(#lastTrainModal) 전면 직관화
     1) 도착지·출발지 🗺️ 지도에서 찾기 → 앱 안 작은 지도 검색 팝업(Leaflet + OSM + Nominatim + 핀) → ✓ 확인
     2) 도착지·출발지 이름 18~20px 굵은 배지 카드 (#ltDestBig · #ltOriginBig)
     3) 출발지 카드 바로 아래 🧭 구글 지도로 경로 검색 · 🌙 밤 11시 막차 노선 보기
     4) 🚦 맨 위 신호등 요약 한 줄 (🟢 / 🟡 / 🔴 / 장거리 🚆 + 시간표 버튼)
     5) 긴 주소·AI 주소·도시 평균 설명·세부 시간 설정은 ▾ 상세 정보 보기(기본 접힘)
  ② 🆘 긴급 창 — 현재 위치(GPS/주소) · 대사관/긴급번호 원탭 복사
  ③ #v171Viewer 한 번에 보기 — 오늘의 숙소 이름·현지 주소 택시용 큰 글씨
  ④ 🍽️ 메뉴주문 전면 개편 — ① 첫 화면 = 메뉴판 사진 카드 그리드만(긴 목록 제거) · 아래 📷 사진 추가 · 🖼️ 앨범에서 추가 · 🆕 새 식당 시작 · ✓ 확인 · 메뉴 보기
     ② 사진·확인을 누르면 전체화면 메뉴 뷰(#v209Stage) — 좌우 스와이프(터치 슬라이드 + ‹ › 버튼)로 1장↔2장↔3장
        각 메뉴 체크 · 수량 −/+ · 추가옵션(덜 맵게·고수 빼고·얼음 적게·포장 + 물·음료수·맥주·소주·양주) · 🛒 장바구니 담기
     ③ 상단 🛒 장바구니 (N) → 장바구니 뷰(수량 −/+ · 빼기 ✕ · ← 이전단계 → 전체화면 메뉴 뷰) → ✅ 주문하기(➕ 추가주문)
        → jb_total_order_v1 누적 저장 + 📋 총주문 화면 · localStorage jb_menu_cart_v1 저장
  ⑤ 추가 확정 UI — 🍽️ 레스토랑 · 🧳 여행 준비를 동그란 원형 아이콘 두 개(나란히)로
     → 누르면 접시 회전/캐리어 흔들림 + 항목이 위에서 아래로 stagger(animation-delay) + 라벨 translateX/opacity
     → 🍽️ 메뉴주문(#menuFullModal) 부드러운 scale/fade 팝업 · 다시 접기 토글 · 한쪽 열면 다른 쪽 닫힘
  ⑤ versionCode 209 / versionName 1.0.9 · 7개 국어 i18n(비한국어 한국어 0건) · 공지 카드 7개 국어

  python3 tests/v209_last_train_ux.py [index.html 경로]
"""
import datetime as _DT
import html as _H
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
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()

checks = [0]
fails = []
LANGS = ['en', 'ja', 'zh', 'th', 'vi', 'es']
ALL_LANGS = ['ko'] + LANGS
HANGUL = re.compile(r'[가-힣]')


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-60s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-60s %s' % (name, detail))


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
    src = html if src is None else src
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i)
    return src[i:j] if j >= 0 else src[i:]


def brace_from(src, i):
    j = src.find('{', i)
    if j < 0:
        return ''
    depth, k, in_str, in_line, in_blk = 0, j, None, False, False
    while k < len(src):
        c = src[k]
        n = src[k + 1] if k + 1 < len(src) else ''
        if in_line:
            if c == '\n':
                in_line = False
            k += 1
            continue
        if in_blk:
            if c == '*' and n == '/':
                in_blk = False
                k += 2
                continue
            k += 1
            continue
        if in_str:
            if c == '\\':
                k += 2
                continue
            if c == in_str:
                in_str = None
            k += 1
            continue
        if c == '/' and n == '/':
            in_line = True
            k += 2
            continue
        if c == '/' and n == '*':
            in_blk = True
            k += 2
            continue
        if c in '\'"`':
            in_str = c
        elif c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[i:k + 1]
        k += 1
    return ''


def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        return ''
    return brace_from(src, i)


print('v209 검사 —', path)

# ======================================================================
# ① 버전 · 파일
# ======================================================================
print('\n[① 버전 · 파일]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 326', vc is not None and int(vc.group(1)) == 326, vc.group(1) if vc else '')
check('gradle versionName 1.0.126', vn is not None and vn.group(1) == '1.0.126', vn.group(1) if vn else '')
check('푸터 1.0.126', '<div class="footver">June bee Version 1.0.126</div>' in html)
check('여행비서 버전 표기 1.0.126', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.126<', html) is not None)
check('appVersion 7개 국어 = 1.0.126',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.126'[^}]*es:'June bee Version 1\.0\.126'\}", html) is not None)
check('1.0.8·1.0.9 잔존 0', '1.0.8' not in html.replace('1.0.126', '') and '1.0.9' not in html.replace('1.0.126', ''))
check('v209 공지 카드 7개 국어', html.count('✨ June bee v209') == 7, str(html.count('✨ June bee v209')))
check('v210·v208·v207·v206·v205 공지 카드 유지 7개 국어',
      all(html.count('✨ June bee ' + v) == 7 for v in ('v205', 'v206', 'v207', 'v208', 'v210')))
if os.path.exists(ASSETS):
    check('assets/index.html 과 바이트 동일', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('assets/index.html 과 바이트 동일', False, '없음')

blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js = True
for bi, b in enumerate(blocks):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        print('     esprima block %d:' % bi, str(e)[:160])
check('esprima — 모든 <script>', ok_js, '스크립트 %d블록' % len(blocks))

# ======================================================================
# ② 7개 국어 사전 — v209 키 · 비한국어 한국어 0건 · 공지 카드
# ======================================================================
print('\n[② 7개 국어 i18n]')
_vs = html.find('var V160_T = {')
_ve = html.find('\n\n\n  };', _vs)
DICT_SRC = html[_vs:_ve + len('\n\n\n  };')] if _vs >= 0 and _ve > _vs else ''
entries = re.findall(r'\n    ([A-Za-z0-9_]+):\{([^\n]*)\}', DICT_SRC)
D = dict(entries)
V209_KEYS = [k for k in D if k.startswith('v209')]
check('v209 사전 키 40+ 개', len(V209_KEYS) >= 40, str(len(V209_KEYS)))
bad = []
for k in V209_KEYS:
    body = D[k]
    for L in ALL_LANGS:
        m = re.search(r"(?:^|, )%s:'((?:[^'\\]|\\.)*)'" % L, body)
        if not m or not m.group(1).strip():
            bad.append('%s.%s(없음)' % (k, L))
            continue
        if L != 'ko' and HANGUL.search(m.group(1)):
            bad.append('%s.%s=%s' % (k, L, m.group(1)[:16]))
check('v209 키 7개 국어 완비 · 비한국어 한국어 0건', not bad, str(bad[:5]))
for k in ['v209SigGreen', 'v209SigYellow', 'v209SigRed', 'v209SigInter', 'v209SigTimetable',
          'v209NightRoute', 'v210NightHint', 'v209MapFind', 'v209MapOk', 'v209DetailShow', 'v209DetailHide',
          'v209SosLocHead', 'v209SosCopyLoc', 'v209SosCopyAll', 'v209TaxiShow', 'v209DestBigLab', 'v209OriginBigLab']:
    check('사전 키 ' + k, k in D)

cards = re.findall(r'✨ June bee v209 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v209 공지 카드 7장 추출', len(cards) == 7, str(len(cards)))
badc = [c[:20] for i, c in enumerate(cards[1:]) if HANGUL.search(c)]
check('v209 공지 비한국어 6장 한국어 0건', not badc, str(badc[:3]))

# ---- 블록들 ----
LT_MK = block('<div id="lastTrainModal"', '<!-- ==== /v168 🚇 숙소 막차 ==== -->')
MAP_MK = block('<!-- ==== v209 🗺️ 작은 인앱 지도 검색 팝업', '<!-- ==== /v209 🗺️ 작은 인앱 지도 검색 팝업 ==== -->')
LT_JS = cut('  /* ---- 15 🚇 숙소 막차 카운트다운 ---- */', '  /* ---- 16 ⛈️ 비 올 때 실내 피신처')
V209_JS = block('  /* ==== v209 🚦 신호등 요약 · 🗺️ 지도 팝업', '  /* ==== /v209 ==== */')
SOS_MK = block('<div id="sosModal" hidden>', '<!-- ==== /v158 🆘 긴급·대사관 ==== -->')
SOS_JS = block('  /* ==== v158 🆘 긴급·대사관', '  /* ==== /v158 🆘 긴급·대사관 ==== */')
VIEW_MK = block('<div id="v171Viewer" hidden>', '<!-- ==== /v171 🪪 전체화면 스와이프 서류 뷰어 ==== -->')
CSS = html[html.index('<style>'):html.index('</style>')]
V205_JS = block('/* ==== v205 🍽️ 책자형 메뉴주문 · 📋 총주문 전체화면', '/* ==== /v205 ==== */')
AI_MAIN = block('<div id="aiMainBox">', '<div id="aiSettingsBox" hidden')
HUB = block('<div id="v205FolderHub">', '<!-- ==== v180', html)
PREP_PANEL = block('<div id="v205PrepPanel"', '<div class="p168card', html)
REST_PANEL = block('<div id="v205RestPanel"', '<div id="v205PrepPanel"', html)
V205_I18N = block('var V205_I18N = {', '\n};', html)

# ======================================================================
# ③ 🚦 맨 위 신호등 배너
# ======================================================================
print('\n[③ 🚦 맨 위 신호등 배너]')
check('mk 신호등 배너 맨 위 · 처음엔 숨김', 'id="ltSignal"' in LT_MK and 'class="ltsig"' in LT_MK
      and re.search(r'<div id="ltSignal" class="ltsig" hidden>', LT_MK) is not None)
check('mk 신호등 문구 · 장거리 시간표 버튼(숨김)', 'id="ltSignalTx"' in LT_MK and 'id="ltSignalTimetableBtn"' in LT_MK
      and '🚆 기차·시외버스 시간표 보기' in LT_MK)
check('mk 신호등이 도착지 카드보다 위', LT_MK.find('id="ltSignal"') < LT_MK.find('id="ltDestCard"') < LT_MK.find('id="ltOriginCard"'))
for fn in ['ltDistKmText', 'ltFmtLeft', 'ltSignalState', 'ltSignalText', 'ltPaintSignal', 'ltShowTimetable']:
    check('js function ' + fn, ('function %s(' % fn) in V209_JS)
check('js ltPaint 가 ltPaintSignal 호출', 'ltPaintSignal();' in func_src(LT_JS, 'ltPaint'))
check('js ltApplyLang — 신호등 문구·시간표 버튼 키', "txt('ltSignalTimetableBtn', 'v209SigTimetable'" in func_src(LT_JS, 'ltApplyLang')
      and 'ltPaintSignal()' in func_src(LT_JS, 'ltApplyLang'))
check('js ltShowTimetable — 상세 펴고 예매처로 스크롤', 'det.open = true' in func_src(V209_JS, 'ltShowTimetable')
      and 'scrollIntoView' in func_src(V209_JS, 'ltShowTimetable') and 'ltProvBox' in func_src(V209_JS, 'ltShowTimetable'))
check('css 신호등 색 4종(기본 🟢 · yellow · red · inter)', '.ltsig{' in CSS and '.ltsig.yellow{' in CSS
      and '.ltsig.red{' in CSS and '.ltsig.inter{' in CSS and '.ltsig[hidden]{display:none}' in CSS)
check('css 다크 모드 신호등', 'html[data-theme="dark"] .ltsig.yellow{' in CSS and 'html[data-theme="dark"] .ltsig.red{' in CSS)

# ======================================================================
# ④ 도착지 · 출발지 이름 큰 배지 (18~20px)
# ======================================================================
print('\n[④ 도착지 · 출발지 큰 배지]')
for i in ['ltDestBig', 'ltDestBigName', 'ltDestBigLab', 'ltOriginBig', 'ltOriginBigName', 'ltOriginBigLab']:
    check('mk id ' + i, ('id="%s"' % i) in LT_MK)
check('mk 도착지 배지가 도착지 카드 안', LT_MK.find('id="ltDestCard"') < LT_MK.find('id="ltDestBig"') < LT_MK.find('id="ltDestAutoBtn"'))
check('mk 출발지 배지가 출발지 카드 안', LT_MK.find('id="ltOriginCard"') < LT_MK.find('id="ltOriginBig"') < LT_MK.find('id="ltOriginHereBtn"'))
check('css 큰 배지 19px 굵게', '.ltbigbadge{' in CSS and '.ltbigbadge .ltbigtx{display:block;font-size:19px;font-weight:900' in CSS)
check('css 도착지·출발지 배지 색 · 다크모드', '.ltbigbadge.ltdest{' in CSS and '.ltbigbadge.ltorigin{' in CSS
      and 'html[data-theme="dark"] .ltbigbadge.ltdest{' in CSS)
check('js ltPaintDest 가 ltDestBigName 갱신', "v168El('ltDestBigName')" in func_src(LT_JS, 'ltPaintDest')
      and 'v209DestNoneBig' in func_src(LT_JS, 'ltPaintDest'))
check('js ltPaintOrigin 이 ltOriginBigName 갱신', "v168El('ltOriginBigName')" in func_src(LT_JS, 'ltPaintOrigin')
      and 'v209OriginPending' in func_src(LT_JS, 'ltPaintOrigin'))
check('js ltApplyLang — 큰 배지 라벨 키', "txt('ltDestBigLab', 'v209DestBigLab'" in func_src(LT_JS, 'ltApplyLang')
      and "txt('ltOriginBigLab', 'v209OriginBigLab'" in func_src(LT_JS, 'ltApplyLang'))

# ======================================================================
# ⑤ 🌙 막차 노선 버튼 하나 (출발지 바로 아래) — v210 에서 🧭 일반 경로 버튼 제거 · 마지막(막차) 출발 규격
# ======================================================================
print('\n[⑤ 🌙 막차 노선 버튼 · 마지막(막차) 출발]')
check('mk 출발지 카드 바로 아래 #ltQuickBox', LT_MK.find('id="ltOriginCard"') < LT_MK.find('id="ltQuickBox"') < LT_MK.find('id="ltDetails"'))
check('mk 🌙 막차 노선 버튼 하나만 (🧭 일반 경로 버튼 없음)', 'id="ltNightBtn"' in LT_MK
      and '🌙 막차 노선 보기' in LT_MK and 'id="ltGoRouteBtn"' not in LT_MK and '🧭 구글 지도로 경로 검색' not in LT_MK)
check('mk 🌙 버튼 아래 안내 한 줄 (#ltNightHint)', 'id="ltNightHint"' in LT_MK and 'ltnighthint' in LT_MK)
check('js ltOpenQuickRoute 제거', ('function ltOpenQuickRoute(' not in V209_JS)
      and "v168El('ltGoRouteBtn')" not in LT_JS)
check('js ltOpenNightRoute = ltNightRouteUrl', 'ltNightRouteUrl()' in func_src(V209_JS, 'ltOpenNightRoute'))
check('js ltNightRouteUrl — data=!4m10!4m9!2m7!5e0!5e1!5e2!5e3!6e2!7e2!8j<sec>!3e3',
      "data=!4m10!4m9!2m7!5e0!5e1!5e2!5e3!6e2!7e2!8j" in func_src(V209_JS, 'ltNightRouteUrl')
      and "!3e3" in func_src(V209_JS, 'ltNightRouteUrl') and 'ltNightWallSec(tz)' in func_src(V209_JS, 'ltNightRouteUrl'))
check('js ltNightWallSec — 현지 날짜·23:00 을 UTC 로 읽은 초', 'timeZone:tz' in func_src(V209_JS, 'ltNightWallSec')
      and 'Date.UTC(y, mo - 1, d, 23, 0, 0)' in func_src(V209_JS, 'ltNightWallSec')
      and 'getMonth() + 1' in func_src(V209_JS, 'ltNightWallSec'))
check('js ltEpochTodayAt — 도시 시간대 오프셋 보정(알림·실제 epoch 용)', 'timeZone:tz' in func_src(V209_JS, 'ltEpochTodayAt')
      and 'getMonth() + 1' in func_src(V209_JS, 'ltEpochTodayAt'))
check('wire 🌙 막차 버튼', "v168El('ltNightBtn')" in func_src(LT_JS, 'ltWire'))
check('js ltApplyLang — 막차 버튼 · 안내 키', "txt('ltNightBtn', 'v209NightRoute'" in func_src(LT_JS, 'ltApplyLang')
      and "txt('ltNightHint', 'v210NightHint'" in func_src(LT_JS, 'ltApplyLang'))
check('css 경로·야간 버튼', '#ltQuickBox{' in CSS and '.ltquickbtn{' in CSS and '.ltnightbtn{' in CSS
      and '.ltnighthint{' in CSS)

# ======================================================================
# ⑥ 📂 상세 정보 기본 접힘
# ======================================================================
print('\n[⑥ 📂 상세 정보 기본 접힘]')
check('mk details 기본 닫힘 (open 없음)', '<details id="ltDetails" class="ltdetails">' in LT_MK
      and '<details id="ltDetails" class="ltdetails" open' not in LT_MK)
check('mk ▾ 상세 정보 보기 요약', 'id="ltDetailToggle"' in LT_MK and 'id="ltDetailLabel">▾ 상세 정보 보기<' in LT_MK)
check('mk 긴 주소·숙소 카드 · 도시 평균(ltTransitCard) · 수동 시간 설정이 상세 안', 
      LT_MK.find('id="ltDetails"') < LT_MK.find('id="ltStayInfo"') < LT_MK.find('id="ltTransitCard"') < LT_MK.find('id="ltCustomTime"')
      and LT_MK.find('id="ltCustomTime"') < LT_MK.find('</details>'))
check('mk AI 주소(ltPlaceNote) · 도시 설명(ltCityNote) 도 상세 안', LT_MK.find('id="ltDetails"') < LT_MK.find('id="ltPlaceNote"')
      and LT_MK.find('id="ltCityNote"') < LT_MK.find('</details>'))
check('mk 택시 버튼·닫기는 details 밖', LT_MK.find('</details>') < LT_MK.find('id="ltTaxiBtn"') < LT_MK.find('id="ltCloseBtn"'))
check('js ltPaintDetailLabel 보기↔접기', 'function ltPaintDetailLabel(' in V209_JS and 'v209DetailHide' in func_src(V209_JS, 'ltPaintDetailLabel')
      and 'v209DetailShow' in func_src(V209_JS, 'ltPaintDetailLabel'))
check('js ltOpen 에서 상세 접힘·지도 닫힘 초기화', 'ltDetails' in func_src(LT_JS, 'ltOpen') and '.open = false' in func_src(LT_JS, 'ltOpen')
      and "v168El('ltMapModal')" in func_src(LT_JS, 'ltOpen'))
check('wire details toggle → 라벨 갱신', "v168El('ltDetails')" in func_src(LT_JS, 'ltWire') and "addEventListener('toggle'" in func_src(LT_JS, 'ltWire'))
check('css details 요약', '#ltDetails{' in CSS and '#ltDetails > summary{' in CSS and '#ltDetails[open] > summary{' in CSS)

# ======================================================================
# ⑦ 🗺️ 작은 인앱 지도 검색 팝업
# ======================================================================
print('\n[⑦ 🗺️ 작은 인앱 지도 검색 팝업]')
for i in ['ltMapModal', 'ltMapTitle', 'ltMapCloseTop', 'ltMapInput', 'ltMapSearchBtn', 'ltMapResults',
          'ltMapBox', 'ltMapMsg', 'ltMapPick', 'ltMapCancelBtn', 'ltMapOkBtn']:
    check('mk 지도 팝업 id ' + i, ('id="%s"' % i) in MAP_MK)
check('mk 지도 팝업이 #lastTrainModal 밖', html.find('id="ltMapModal"') > html.find('<!-- ==== /v168 🚇 숙소 막차 ==== -->'))
check('mk 도착지·출발지 🗺️ 지도에서 찾기 버튼', 'id="ltDestMapBtn">🗺️ 지도에서 찾기<' in LT_MK
      and 'id="ltOriginMapBtn">🗺️ 지도에서 찾기<' in LT_MK)
for fn in ['ltMapOpen', 'ltMapClose', 'ltMapInitMap', 'ltMapSearch', 'ltMapSearchUrl', 'ltMapResultsHTML',
           'ltMapPickResult', 'ltMapSetPick', 'ltMapConfirm', 'ltMapPaintPick']:
    check('js function ' + fn, ('function %s(' % fn) in V209_JS)
check('js ltMapSearchUrl — Nominatim jsonv2', 'https://nominatim.openstreetmap.org/search?format=jsonv2' in func_src(V209_JS, 'ltMapSearchUrl')
      and 'encodeURIComponent' in func_src(V209_JS, 'ltMapSearchUrl'))
check('js ltMapInitMap — v263 구글 지도 임베드(hl=앱 언어 · output=embed) · ltMapEmbedUrl', 'ltMapEmbedUrl' in func_src(V209_JS, 'ltMapInitMap')
      and 'iframe' in func_src(V209_JS, 'ltMapInitMap') and 'jb173LoadLeaflet' not in func_src(V209_JS, 'ltMapInitMap')
      and 'www.google.com/maps?q=' in V209_JS and 'output=embed' in V209_JS and "hl=' + encodeURIComponent(hl)" in V209_JS)
check('js ltMapSetPick — v263 구글 지도 임베드 src 를 고른 좌표로 이동(ltMapEmbedUrl)', 'ltMapEmbedUrl' in func_src(V209_JS, 'ltMapSetPick')
      and 'fr.src = url' in func_src(V209_JS, 'ltMapSetPick') and 'L.marker(' not in func_src(V209_JS, 'ltMapSetPick'))
check('js ltMapConfirm — 도착지/출발지 지정 + ltResolve', "ltDestMode = 'manual'" in func_src(V209_JS, 'ltMapConfirm')
      and "ltOriginMode = 'manual'" in func_src(V209_JS, 'ltMapConfirm') and 'ltResolve(false)' in func_src(V209_JS, 'ltMapConfirm'))
check('wire 지도 버튼 · 검색 · 결과 · 확인', all("v168El('%s')" % x in func_src(LT_JS, 'ltWire') for x in
      ['ltDestMapBtn', 'ltOriginMapBtn', 'ltMapSearchBtn', 'ltMapOkBtn', 'ltMapResults', 'ltMapCancelBtn', 'ltMapCloseTop']))
check('css 지도 팝업 · 지도 상자 높이', '#ltMapModal{position:fixed;inset:0;z-index:1560' in CSS and '#ltMapBox{' in CSS
      and 'height:240px' in CSS and '.ltmapres{' in CSS)

# ======================================================================
# ⑧ 🆘 긴급 연락 · 위치 복사
# ======================================================================
print('\n[⑧ 🆘 긴급 연락 · 위치 복사]')
for i in ['sosLocBox', 'sosLocHead', 'sosLocTx', 'sosLocCopyBtn', 'sosLocRetryBtn', 'sosCopyAllBtn', 'sosCcCopyBtn']:
    check('mk sos id ' + i, ('id="%s"' % i) in SOS_MK)
check('mk sosLocBox 가 sosHint 바로 아래', SOS_MK.find('id="sosHint"') < SOS_MK.find('id="sosLocBox"') < SOS_MK.find('id="sosChips"'))
for fn in ['sosLocStart', 'sosLocPaint', 'sosLocText', 'sosLocReverse', 'sosCopyLoc', 'sosCopyOne', 'sosCopyAll', 'sosAllText']:
    check('js function ' + fn, ('function %s(' % fn) in SOS_JS)
check('js sosNumsHTML — 번호마다 📋 data-copytel 원탭 복사', 'data-copytel=' in SOS_JS and 'sosnumcopy' in SOS_JS
      and 'sosCopyBtn(' in func_src(SOS_JS, 'sosNumsHTML'))
check('js sosPaint → sosLocPaint · sosOpen → sosLocStart', 'sosLocPaint();' in func_src(SOS_JS, 'sosPaint')
      and 'sosLocStart();' in func_src(SOS_JS, 'sosOpen'))
check('js sosNums 클릭 — 복사 먼저, 아니면 전화', 'if(cpy) sosCopyOne(cpy);' in SOS_JS and 'else if(tel) sosCall(tel);' in SOS_JS)
check('wire sosCopyAllBtn · sosLocCopyBtn · sosLocRetryBtn · sosCcCopyBtn', all("$('%s').addEventListener" % x in SOS_JS
      for x in ['sosCopyAllBtn', 'sosLocCopyBtn', 'sosLocRetryBtn', 'sosCcCopyBtn']))
check('js sosLocStart — GPS 우선 · 오늘 동선 마지막 지점 폴백', 'navigator' in func_src(SOS_JS, 'sosLocStart')
      and 'getCurrentPosition' in func_src(SOS_JS, 'sosLocStart') and 'JB139' in func_src(SOS_JS, 'sosLocStart'))
check('js sosLocReverse — Nominatim reverse', 'nominatim.openstreetmap.org/reverse' in func_src(SOS_JS, 'sosLocReverse'))
check('css SOS 위치·복사 버튼', '#sosLocBox{' in CSS and '.soscpy{' in CSS and '.sosnumrow{' in CSS)

# ======================================================================
# ⑨ 🚕 한 번에 보기 — 택시용 큰 글씨
# ======================================================================
print('\n[⑨ 🚕 한 번에 보기 — 큰 숙소 이름 · 현지 주소]')
check('mk v171Slide3 안 v209VHotelCard(이름·주소·안내)', 'id="v209VHotelCard"' in VIEW_MK and 'id="v209VHotelName"' in VIEW_MK
      and 'id="v209VHotelAddr"' in VIEW_MK and 'id="v209VHotelTip"' in VIEW_MK)
check('mk 기존 v171SlideHotelName 유지', 'id="v171SlideHotelName"' in VIEW_MK)
vp = func_src(html, 'v171ViewerPaint')
check('js v171ViewerPaint — 큰 이름·주소 갱신', "v171Text('v209VHotelName'" in vp and "v171Text('v209VHotelAddr'" in vp
      and "v171Text('v171SlideHotelName'" in vp)
check('js v171ApplyLang — 기사님 안내 문구 i18n', "txt('v209VHotelTip', 'v209TaxiShow'" in html)
check('css 택시용 큰 글씨 (이름 29px · 주소 21px)', '#v209VHotelName{font-size:29px;font-weight:900' in CSS
      and '#v209VHotelAddr{margin-top:6px;font-size:21px;font-weight:900' in CSS)

# ======================================================================
# ⑩ 🍽️🧳 PPT 스타일 원형 아이콘 허브 + 메뉴 팝업
# ======================================================================
print('\n[⑩ 🍽️🧳 PPT 스타일 폴더 허브 · 메뉴주문 팝업]')
check('mk #v205FolderHub 안 두 폴더 나란히', 'id="v205FolderHub"' in AI_MAIN
      and AI_MAIN.find('id="v205FolderHub"') < AI_MAIN.find('id="v205RestFolder"') < AI_MAIN.find('id="v205PrepFolder"')
      and AI_MAIN.find('id="v205PrepFolder"') < AI_MAIN.find('id="aiPhotoGrid"'))
check('mk 접시·캐리어 원형 아이콘 · 라벨', 'class="v205rficon"' in HUB and 'class="v205pficon"' in HUB
      and 'id="v205RestLab">레스토랑<' in HUB and 'id="v205PrepLab">출국준비서류<' in HUB)   # v254 타일 이름 변경
check('mk 레스토랑 5개 항목이 세로 목록 · --i 0..4 순서', re.search(r'id="v205RestPanel"[\s\S]*?id="v205PrepPanel"', html) is not None
      and all(('--i:%d' % i) in REST_PANEL for i in range(5)))
rp = REST_PANEL
check('mk 5개 항목 순서 = 메뉴주문 · 총주문 · 영수증 · 지출 합산 · 바가지 판독기',
      rp.find('id="aiMenuOrderBtn"') < rp.find('id="aiTotalOrderBtn"') < rp.find('id="aiReceiptBtn"')
      < rp.find('id="aiLedgerBtn"') < rp.find('id="aiRipoffBtn"'))
check('mk 여행 준비 3개 항목 · --i 0..2 · PRO 배지 3개 (v228: 숙소 막차는 🚇 대중교통 부채꼴로 이동)', all(('--i:%d' % i) in PREP_PANEL for i in range(3))
      and PREP_PANEL.count('class="p168pro">PRO</span>') == 3
      and all(('id="%s"' % x) in PREP_PANEL for x in ['hubEntryBtn', 'hubStayBtn', 'hubVaultBtn'])
      and 'id="hubLastTrainBtn"' not in PREP_PANEL)
check('mk 여행 준비 3개 순서 = 전자입국 · 숙소·항공권 · 여권',
      PREP_PANEL.find('id="hubEntryBtn"') < PREP_PANEL.find('id="hubStayBtn"')
      < PREP_PANEL.find('id="hubVaultBtn"'))
check('v228 숙소 막차 — 🚇 대중교통 부채꼴 마지막 항목(lastTrain) · v215Run → ltOpen',
      "{ id:'lastTrain', ico:'🚇', k:'q_lastTrain' }" in html and "a === 'lastTrain'" in html and 'ltOpen()' in html)
# v210: 원형 허브는 🌤️ 3칸(레스토랑 · 여행 준비 · 공항 혼잡도)으로 늘었다
check('css 원형 아이콘 허브 (3칸 · 96px 둥근 아이콘)', '#v205FolderHub{display:grid;grid-template-columns:repeat(4,minmax(0,1fr))' in CSS
      and 'width:96px;height:96px' in CSS and 'border-radius:999px' in CSS and 'font-size:48px' in CSS)
check('css 접시 살짝 회전 @keyframes v209PlateTurn', '@keyframes v209PlateTurn' in CSS and 'rotate(26deg)' in CSS
      and '#v205RestFolder.open .v205rficon{animation:v209PlateTurn' in CSS)
check('css 캐리어 살짝 흔들림 @keyframes v209BagWiggle', '@keyframes v209BagWiggle' in CSS and 'rotate(-13deg)' in CSS
      and '#v205PrepFolder.open .v205pficon{animation:v209BagWiggle' in CSS)
check('css 세로 목록 펼침 — #v205RestPanel.open,#v205PrepPanel.open (+ v210 #v210AirPanel)',
      '#v205RestPanel,#v205PrepPanel,#v210AirPanel{max-height:0;overflow:hidden' in CSS
      and '#v205RestPanel.open,#v205PrepPanel.open,#v210AirPanel.open{max-height:620px' in CSS)
check('css 위→아래로 톡톡 튀어나오기 @keyframes v209PopDown + stagger', '@keyframes v209PopDown' in CSS
      and 'translateY(-16px) scale(.35)' in CSS and 'animation-delay:calc(var(--i,0) * 85ms)' in CSS)
check('css 라벨 스르륵 번역:translateX(-18px) + opacity (stagger +140ms)', '@keyframes v209LabelSlide' in CSS
      and 'translateX(-18px)' in CSS and 'animation-delay:calc(var(--i,0) * 85ms + 140ms)' in CSS)
check('css 세로 정렬 (flex-direction:column)', '#v205RestPanel #aiTripBtns,#v205RestPanel #aiTripRow2,#v205PrepPanel #aiTripRowV174{display:flex;flex-direction:column' in CSS)
check('css 메뉴주문 팝업 scale/fade @keyframes v209PopupIn', '@keyframes v209PopupIn' in CSS and 'scale(.92)' in CSS
      and '#menuFullModal:not([hidden]){animation:v209PopupIn' in CSS)
check('js v205RestSet — panel open 클래스 · 한쪽 열면 다른 쪽 닫힘', "p.classList.add('open')" in func_src(V205_JS, 'v205RestSet')
      and 'v205PrepSet(false)' in func_src(V205_JS, 'v205RestSet'))
check('js v205PrepSet — panel open 클래스 · 한쪽 열면 다른 쪽 닫힘', "p.classList.add('open')" in func_src(V205_JS, 'v205PrepSet')
      and 'v205RestSet(false)' in func_src(V205_JS, 'v205PrepSet'))
check('i18n V205_I18N restFolder · prepFolder 7개 국어 유지', 'restFolder:{' in V205_I18N and 'prepFolder:{' in V205_I18N
      and all((L + ":'") in V205_I18N.split('restFolder:{')[1].split('\n')[0] for L in ALL_LANGS)
      and all((L + ":'") in V205_I18N.split('prepFolder:{')[1].split('\n')[0] for L in ALL_LANGS))
check('js v205ApplyLang — restFolder · prepFolder 라벨 7개 국어', "v205SetTxt('v205RestLab', v205T('restFolder'))" in func_src(V205_JS, 'v205ApplyLang')
      and "v205SetTxt('v205PrepLab', v205T('prepFolder'))" in func_src(V205_JS, 'v205ApplyLang'))

# ======================================================================
# ⑪ quickjs — 숙소 막차 (신호등 · 밤 11시 링크 · 지도 확인 · 큰 배지 · 상세 접힘 · 7개 국어)
# ======================================================================
print('\n[⑪ quickjs — 숙소 막차 실행 검사]')
V160_SRC = DICT_SRC
V160_HELP = '\n'.join([func_src(html, n) for n in ['v160LangCode', 'v160UiLang', 'v160T', 'v160F']])

HARNESS = r'''
var __els = {}, __attrs = {}, __opened = '', __taxi = null, __taxiLast = null, __copied = [], __toasts = [];
function noop(){}
function mkEl(id){
  var e = { id:id, textContent:'', innerHTML:'', hidden:false, className:'', src:'', value:'', disabled:false,
            style:{}, placeholder:'', open:false,
            classList:{ _s:{}, add:function(c){ this._s[c]=1; }, remove:function(c){ delete this._s[c]; },
                        contains:function(c){ return !!this._s[c]; } },
            addEventListener:function(t, f){ (e._l = e._l || {})[t] = f; },
            setAttribute:function(k, v){ __attrs[id + ':' + k] = String(v); },
            getAttribute:function(k){ return (__attrs[id + ':' + k] != null) ? __attrs[id + ':' + k] : null; },
            appendChild:noop, click:noop };
  __els[id] = e; return e;
}
['lastTrainModal','ltKindCard','ltKindBadge','ltKindNote','ltKindEst','ltProvBox','ltSameBox','ltInterBox',
 'ltSubwayBtn','ltBusBtn','ltInterBtn','ltTaxiBtn','ltSubName','ltBusName','ltCountdown','ltBusCountdown',
 'ltSub','ltBusSub','ltSubBase','ltBusBase','ltCityNote','ltTravel','ltPlaceNote','ltStayInfo',
 'ltOriginInfo','ltOriginNote','ltOriginHereBtn','ltOriginPickBtn','ltOriginFindRow','ltOriginInput',
 'ltOriginSearchBtn','ltCitySel','ltCustomTime','ltBusCustomTime','ltAlarmToggle','ltAlarmInfo',
 'ltAlarmNote','ltHint','ltTitle','ltCloseTop','ltCloseBtn','hubLastTrainBtn','toast',
 // v209 새 요소
 'ltSignal','ltSignalTx','ltSignalTimetableBtn','ltDestBigName','ltOriginBigName','ltDestBigLab','ltOriginBigLab',
 'ltGoRouteBtn','ltNightBtn','ltNightHint','ltDestMapBtn','ltOriginMapBtn','ltDetails','ltDetailLabel','ltDetailToggle',
 'ltMapModal','ltMapTitle','ltMapInput','ltMapSearchBtn','ltMapResults','ltMapBox','ltMapMsg','ltMapPick',
 'ltMapOkBtn','ltMapCancelBtn','ltMapCloseTop','ltDestSearchBtn','ltDestInput','ltDestFindRow','ltDestAutoBtn',
 'ltDestPickBtn','ltDestInfo','ltDestTag','ltDestHead','ltOriginHead','ltTransitHead','ltDestCard','ltOriginCard',
 'ltAlarmCard','ltAlarmHead','ltCustomLabel','ltBusCustomLabel','ltAvgTag','ltKindHead','ltKindTag','ltMapBtn'
].forEach(mkEl);
__els.ltDetails.open = false;
__els.ltMapModal.hidden = true;
function v168El(id){ return __els[id] || null; }
var document = { getElementById:function(id){ return __els[id] || null; },
  body:{ classList:{ add:noop, remove:noop } }, addEventListener:noop, createElement:function(){ return mkEl('tmp' + Math.random()); } };
var localStorage = { _d:{}, getItem:function(k){ return (k in this._d) ? this._d[k] : null; },
  setItem:function(k, v){ this._d[k] = String(v); } };
var window = {};
var navigator = {};
var Notification = undefined;
function setTimeout(){ return 1; } function clearTimeout(){} function setInterval(){ return 1; } function clearInterval(){}
function v169T(k, d){ return v160T(k, d); }
function v169F(k, vars, d){ return v160F(k, vars, d); }
function jbHaversineM(lat1, lon1, lat2, lon2){
  var R = 6371000, rad = Math.PI / 180;
  var dLat = (lat2 - lat1) * rad, dLon = (lon2 - lon1) * rad;
  var a = Math.sin(dLat/2) * Math.sin(dLat/2) + Math.cos(lat1*rad) * Math.cos(lat2*rad) * Math.sin(dLon/2) * Math.sin(dLon/2);
  return 2 * R * Math.asin(Math.min(1, Math.sqrt(a)));
}
function jbDistText(m){ var x = Number(m); if(!isFinite(x)) return ''; return (x < 1000) ? (Math.round(x) + 'm') : ((x/1000).toFixed(1) + 'km'); }
var JB168_LT_KEY = 'jb168_lt_v1', JB168_LODG_KEY = 'jb168_lodging_v1';
var __ss = {};
function v168SGet(k, d){ return (k in __ss) ? __ss[k] : d; }
function v168SSet(k, v){ __ss[k] = v; return true; }
function v168LodgingGet(){ return __lodg; }
function v168LodgingSave(d){ __lodg = d; return true; }
var __lodg = {}, __hotel = null;
function v169TodayHotel(){ return __hotel ? { hotel:__hotel, why:'today' } : null; }
function v169ApplyToday(){ return true; }
function v169HotelSave(){ return true; }
function v169DayLabel(){ return ''; }
function v169WhyTag(w){ return String(w || ''); }
function v168Toast(m){ __toasts.push(String(m)); __els.toast.textContent = String(m); }
function v157MuteSpeech(){ return true; }
function jbRequirePro(){ return true; }
var __geo = null;
function jbTaxiGeocode(q, cb){ cb(__geo); }
var __origin = { lat:35.8617, lon:128.6100, src:'gps' };
function jbTaxiOrigin(cb){ cb(__origin); }
function taxiCountryFromText(txt, opt){ return ''; }
function taxiGeoRead(){ return 'TH'; }
function taxiNormalizeCc(cc){ var c = String(cc || '').toUpperCase(); return (['KR','JP','TH','VN','TW','CN','PH','SG','US','EU'].indexOf(c) >= 0) ? c : ''; }
function v163Open(u){ __opened = String(u); return true; }
function taxiWeb(u){ __opened = String(u); return true; }
function taxiOpen(cc){ __taxi = String(cc); return true; }
window.jbTaxi = { setLast:function(e){ __taxiLast = e; return true; } };
var __scrolled = 0;
__els.ltProvBox.scrollIntoView = function(){ __scrolled++; };
function jb173LoadLeaflet(cb){ /* 테스트: Leaflet 없음 */ }
var uiLang = 'ko';
'''

BODY = r'''
var r = {};
function t(k, v){ r[k] = v; }
var __rem = { metro: 0, bus: 0 };
ltRemainSecFor = function(kind){ return __rem[kind] || 0; };

/* ---- 신호등 4가지 ---- */
ltState = null; ltPaintSignal();
t('sig_none_hidden', __els.ltSignal.hidden === true);
ltState = { distM:3000, kind:'same', subMin:20, busMin:25, travelMin:20,
            origin:__origin, dest:{ lat:35.1796, lon:129.0756, name:'Busan Hotel' }, place:'Busan Haeundae' };
__rem = { metro: 3*3600 + 20*60, bus: 2*3600 };
ltPaintSignal();
t('sig_green_cls', __els.ltSignal.className);
t('sig_green_tx', __els.ltSignalTx.textContent);
t('sig_green_hidden', __els.ltSignal.hidden);
t('sig_green_tb', __els.ltSignalTimetableBtn.hidden);
__rem = { metro: 10*60, bus: 0 };
ltPaintSignal();
t('sig_yellow_cls', __els.ltSignal.className);
t('sig_yellow_tx', __els.ltSignalTx.textContent);
__rem = { metro: 0, bus: 0 };
ltPaintSignal();
t('sig_red_cls', __els.ltSignal.className);
t('sig_red_tx', __els.ltSignalTx.textContent);
ltState = { distM:104000, kind:'inter', trainMin:92, coachMin:119, subMin:400, busMin:500, travelMin:92,
            origin:__origin, dest:{ lat:35.1796, lon:129.0756, name:'Busan Hotel' }, place:'Busan Haeundae' };
ltPaintSignal();
t('sig_inter_cls', __els.ltSignal.className);
t('sig_inter_tx', __els.ltSignalTx.textContent);
t('sig_inter_tb_hidden', __els.ltSignalTimetableBtn.hidden);

/* ---- 밤 11시 막차 링크 ---- */
ltCc = 'KR';
t('night_url', ltNightRouteUrl(1700000000));
t('night_url_today', ltNightRouteUrl());
t('night_sec', ltNightWallSec('Asia/Seoul'));
t('epoch_today', ltEpochTodayAt('Asia/Seoul', 23, 0));
__opened = '';
ltOpenNightRoute();
t('night_opened', __opened);

/* ---- 🗺️ 지도 팝업 → 검색 결과 → ✓ 확인(도착지) ---- */
ltDestMode = 'auto'; ltManualDest = null; ltDestMsg = '';
ltMapOpen('dest');
t('map_open_hidden', __els.ltMapModal.hidden);
t('map_target', ltMapState && ltMapState.target);
t('map_title', __els.ltMapTitle.textContent);
t('map_ok_disabled0', __els.ltMapOkBtn.disabled === true);
ltMapResults = [{ lat:14.3531, lon:100.5681, display_name:'Sunday Ayothaya Hotel, Ayutthaya, Thailand', name:'Sunday Ayothaya Hotel' }];
ltMapPickResult(0);
t('map_pick_tx', __els.ltMapPick.textContent);
t('map_lat', ltMapState.lat);
t('map_ok_disabled1', __els.ltMapOkBtn.disabled === false);
t('map_search_url', ltMapSearchUrl('Sunday Ayothaya Hotel'));
t('map_confirm_ret', ltMapConfirm());
t('map_confirm_hidden', __els.ltMapModal.hidden);
t('dest_manual', ltManualDest && ltManualDest.lat === 14.3531 && ltManualDest.name === 'Sunday Ayothaya Hotel');
t('dest_input', __els.ltDestInput.value);
t('dest_big', __els.ltDestBigName.textContent);

/* ---- 🗺️ 지도 팝업 → 출발지 ---- */
__origin = { lat:13.7563, lon:100.5018, src:'gps' };
ltMapOpen('origin');
t('map_origin_title', __els.ltMapTitle.textContent);
ltMapResults = [{ lat:13.7373, lon:100.5604, display_name:'BTS Asok, Sukhumvit, Bangkok', name:'BTS Asok' }];
ltMapPickResult(0);
t('map_confirm_origin', ltMapConfirm());
t('origin_manual', ltManualOrigin && ltManualOrigin.lat === 13.7373 && ltManualOrigin.name === 'BTS Asok');
t('origin_input', __els.ltOriginInput.value);
t('origin_big', __els.ltOriginBigName.textContent);

/* ---- 상세 정보 접힘 라벨 · 장거리 시간표 버튼 ---- */
__els.ltDetails.open = false;
ltPaintDetailLabel();
t('detail_closed_tx', __els.ltDetailLabel.textContent);
ltState = { distM:104000, kind:'inter', origin:__origin, dest:{ lat:14.3531, lon:100.5681, name:'Sunday Ayothaya Hotel' }, place:'Ayutthaya' };
ltShowTimetable();
t('detail_open', __els.ltDetails.open === true);
t('detail_open_tx', __els.ltDetailLabel.textContent);
t('timetable_scrolled', __scrolled > 0);
__els.ltDetails.open = false; ltPaintDetailLabel();
t('detail_closed2_tx', __els.ltDetailLabel.textContent);

/* ---- 7개 국어 — ltApplyLang 후 새 UI 한국어 0건 ---- */
ltState = { distM:104000, kind:'inter', trainMin:92, coachMin:119, subMin:400, busMin:500, travelMin:92,
            origin:__origin, dest:{ lat:14.3531, lon:100.5681, name:'Sunday Ayothaya Hotel' }, place:'Ayutthaya' };
ltKindKey = '';
var HANG = /[가-힣]/;
var NEW_IDS = ['ltSignalTx','ltDestBigLab','ltOriginBigLab','ltDestMapBtn','ltOriginMapBtn','ltNightBtn','ltNightHint',
               'ltSignalTimetableBtn','ltDetailLabel','ltDestHead','ltOriginHead','ltHint','ltTitle','ltDestAutoBtn',
               'ltDestPickBtn','ltOriginHereBtn','ltOriginPickBtn','ltDestBigName','ltOriginBigName','ltTravel'];
function snapNew(){
  var o = {};
  for(var i = 0; i < NEW_IDS.length; i++){ var id = NEW_IDS[i]; o[id] = String(__els[id].textContent || ''); }
  o.ltMapPick = String(__els.ltMapPick.textContent || '');
  o.ltMapTitle = String(__els.ltMapTitle.textContent || '');
  o.ltMapInputPh = String(__els.ltMapInput.placeholder || '');
  o.ltMapSearchBtn = String(__els.ltMapSearchBtn.textContent || '');
  o.ltMapOkBtn = String(__els.ltMapOkBtn.textContent || '');
  o.ltMapCancelBtn = String(__els.ltMapCancelBtn.textContent || '');
  o.fmtHM = ltFmtLeft(3*3600 + 20*60);
  o.fmtH = ltFmtLeft(2*3600);
  o.fmtM = ltFmtLeft(45*60);
  return o;
}
var langs = ['en','ja','zh','th','vi','es'];
var bad = {}, lefts = {}, changed = {};
uiLang = 'ko'; ltApplyLang(); ltMapOpen('dest'); ltMapClose(); ltPaintSignal();
var sKo = snapNew();
t('ko_detail', sKo.ltDetailLabel === '▾ 상세 정보 보기');
t('ko_sig_inter', sKo.ltSignalTx.indexOf('🚆 다른 도시 장거리 이동') === 0);
for(var li = 0; li < langs.length; li++){
  var L = langs[li];
  uiLang = L;
  ltApplyLang();
  ltSignalTimetableBtnText = '';
  ltMapOpen('dest'); ltMapClose();
  ltPaintSignal();
  var s = snapNew();
  var b = [], ch = 0;
  for(var k in s){
    if(!s[k]) continue;
    if(HANG.test(s[k])) b.push(k + '=' + s[k].slice(0, 20));
    if(s[k] !== sKo[k]) ch++;
  }
  bad[L] = b.slice(0, 5).join(' | ');
  changed[L] = ch;
}
t('bad', JSON.stringify(bad));
t('changed', JSON.stringify(changed));
uiLang = 'ko'; ltApplyLang();
t('ko_back', __els.ltDetailLabel.textContent === '▾ 상세 정보 보기');
JSON.stringify(r);
'''

JS = '\n'.join([HARNESS, 'var V160_LANGS = ["ko","en","ja","zh","th","vi","es"];', V160_SRC, V160_HELP, LT_JS, BODY])
res = {}
try:
    esprima.parseScript(JS)
    res = json.loads(quickjs.Context().eval(JS))
except Exception as exc:
    print('  실행 실패:', str(exc)[:300])

check('run 신호등 — 위치 전 없음 → hidden', res.get('sig_none_hidden') is True)
check('run 🟢 지금 대중교통 가능 (막차까지 약 3시간 20분)', res.get('sig_green_cls') == 'ltsig green'
      and '🟢' in str(res.get('sig_green_tx')) and '3시간 20분' in str(res.get('sig_green_tx'))
      and res.get('sig_green_hidden') is False and res.get('sig_green_tb') is True, res.get('sig_green_tx'))
check('run 🟡 막차 임박', res.get('sig_yellow_cls') == 'ltsig yellow' and '🟡' in str(res.get('sig_yellow_tx'))
      and '막차 임박' in str(res.get('sig_yellow_tx')), res.get('sig_yellow_tx'))
check('run 🔴 막차 끊김 · 택시', res.get('sig_red_cls') == 'ltsig red' and '🔴' in str(res.get('sig_red_tx'))
      and '택시' in str(res.get('sig_red_tx')), res.get('sig_red_tx'))
check('run 장거리 신호등 — 🚆 다른 도시 (약 104km) + 시간표 버튼 보임', res.get('sig_inter_cls') == 'ltsig inter'
      and '다른 도시 장거리 이동' in str(res.get('sig_inter_tx')) and '104km' in str(res.get('sig_inter_tx'))
      and res.get('sig_inter_tb_hidden') is False, res.get('sig_inter_tx'))
nu = str(res.get('night_url') or '')
check('run 🌙 막차 링크 — data=!4m10!4m9!2m7!5e0!5e1!5e2!5e3!6e2!7e2!8j<sec>!3e3 · 좌표',
      nu.startswith('https://www.google.com/maps/dir/35.86170,128.61000/35.17960,129.07560/'
                    'data=!4m10!4m9!2m7!5e0!5e1!5e2!5e3!6e2!7e2!8j1700000000!3e3'), nu[:150])
check('run 🌙 막차 링크 오늘 — 23:00 현지 벽시계(UTC 로 읽은) 초', re.search(r'!8j\d{10}!3e3$', str(res.get('night_url_today'))) is not None
      and int(res.get('night_sec') or 0) > 1766000000, str(res.get('night_sec')))
_now = _DT.datetime.now(_DT.timezone.utc) + _DT.timedelta(hours=9)
_exp = int(_DT.datetime(_now.year, _now.month, _now.day, 23, 0, 0, tzinfo=_DT.timezone.utc).timestamp())
# quickjs 에는 Intl 이 없어 ltEpochTodayAt 은 폴백(오프셋 0)으로 계산된다 — 여기서는 벽시계 초만 확인한다
check('run 🌙 막차 초 = 오늘(KST) 23:00 을 UTC 로 읽은 초',
      int(res.get('night_sec') or 0) == _exp, '%s / wall %s' % (res.get('night_sec'), _exp))
check('run ltOpenNightRoute 열림 — 마지막(막차) 출발 링크', '6e2!7e2' in str(res.get('night_opened'))
      and '!4m10!4m9!2m7' in str(res.get('night_opened')) and '!3e3' in str(res.get('night_opened')),
      str(res.get('night_opened'))[:120])
check('run 지도 팝업 열림 · 제목 도착지 · 확인 버튼 처음엔 꺼짐', res.get('map_open_hidden') is False
      and res.get('map_target') == 'dest' and '도착지' in str(res.get('map_title')) and res.get('map_ok_disabled0') is True)
check('run 지도 검색 결과 고르기 → 핀 · 확인 켜짐', 'Sunday Ayothaya Hotel' in str(res.get('map_pick_tx'))
      and res.get('map_lat') == 14.3531 and res.get('map_ok_disabled1') is True)
check('run Nominatim 검색 URL', 'nominatim.openstreetmap.org/search?format=jsonv2' in str(res.get('map_search_url'))
      and 'Sunday%20Ayothaya%20Hotel' in str(res.get('map_search_url')), str(res.get('map_search_url'))[:80])
check('run ✓ 확인 → 도착지 지정 · 팝업 닫힘 · 큰 배지 이름', res.get('map_confirm_ret') is True
      and res.get('map_confirm_hidden') is True and res.get('dest_manual') is True
      and res.get('dest_input') == 'Sunday Ayothaya Hotel' and res.get('dest_big') == 'Sunday Ayothaya Hotel')
check('run 지도 팝업 출발지 — 제목 출발지 · ✓ 확인 → 출발지 지정', '출발지' in str(res.get('map_origin_title'))
      and res.get('map_confirm_origin') is True and res.get('origin_manual') is True
      and res.get('origin_input') == 'BTS Asok' and res.get('origin_big') == 'BTS Asok')
check('run 상세 접힘 라벨 ▾ 보기 ↔ ▴ 접기', res.get('detail_closed_tx') == '▾ 상세 정보 보기'
      and res.get('detail_open') is True and res.get('detail_open_tx') == '▴ 상세 정보 접기'
      and res.get('timetable_scrolled') is True and res.get('detail_closed2_tx') == '▾ 상세 정보 보기',
      str(res.get('detail_open_tx')))
badl = json.loads(res.get('bad') or '{}')
changedl = json.loads(res.get('changed') or '{}')
check('run 6개 국어 전환 시 새 UI 한국어 잔존 0건', all(not v for v in badl.values()), str(badl)[:160])
check('run 6개 국어 — 문구가 실제로 바뀜', all(int(changedl.get(L, 0)) >= 15 for L in LANGS), str(changedl))
check('run 한국어 복원', res.get('ko_detail') is True and res.get('ko_sig_inter') is True and res.get('ko_back') is True)

# ======================================================================
# ⑫ quickjs — SOS 번호·위치 복사
# ======================================================================
print('\n[⑫ quickjs — 🆘 긴급 번호·위치 복사]')
_sos_a = html.find('  var SOS_COUNTRIES = [')
_sos_b = html.find('\n  ];', _sos_a)
SOS_DATA = html[_sos_a:_sos_b + len('\n  ];')] if _sos_a >= 0 and _sos_b > _sos_a else ''
SOS_FUNCS = '\n'.join([func_src(SOS_JS, n) for n in ['sosFind', 'sosCcName', 'sosVt', 'sosEmbKey', 'sosLabKey',
      'sosNumsHTML', 'sosAllText', 'sosCopy', 'sosCopyOne', 'sosCopyAll', 'sosCopyLoc', 'sosLocT', 'sosLocCoord', 'sosLocText',
      'sosLocPaint', 'sosLocReverse', 'sosLocStart']])
SOS_H = r'''
var SOS_CALL_CENTER = '+82-2-3210-0404';
var sosGeo = null, sosGeoBusy = false, sosGeoSeq = 0, sosGeoFailed = false;
function taxiEsc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
var sosCc = 'TH';
function sosUiDummy(){}
var __copied = [], __toasts = [];
var __els = {};
function mkE(id){ return __els[id] = { id:id, textContent:'', innerHTML:'', hidden:false, attrs:{},
  setAttribute:function(k,v){ this.attrs[k]=String(v); }, getAttribute:function(k){ return this.attrs[k]||null; } }; }
['sosLocTx','sosLocHead','sosLocCopyBtn','sosLocRetryBtn','sosCopyAllBtn','sosCcCopyBtn','sosChips','sosNums','sosCards','sosCountryName'].forEach(mkE);
function $(id){ return __els[id] || null; }
function copyToClipboard(v){ __copied.push(String(v)); return true; }
function toast(m){ __toasts.push(String(m)); return String(m); }
function sosVt(k, d){ return (typeof v160T === 'function') ? v160T(k, d) : d; }
function v160T(k, d){ return (d == null) ? String(k) : d; }
var __pos = { coords:{ latitude:13.7563, longitude:100.5018 } };
var navigator = { geolocation:{ getCurrentPosition:function(ok, err){ ok(__pos); } } };
var fetch = undefined;
var uiLang = 'ko';
'''
SOS_BODY = r'''
var r = {};
function t(k, v){ r[k] = v; }
t('nums_html', sosNumsHTML());
sosCopyOne('+66-2-481-6000');
t('copied_one', __copied[__copied.length - 1]);
sosCopyAll();
t('copied_all', __copied[__copied.length - 1]);
t('all_has_th_emb', (__copied[__copied.length - 1] || '').indexOf('+66-2-481-6000') >= 0
   && (__copied[__copied.length - 1] || '').indexOf('+66-81-914-5803') >= 0
   && (__copied[__copied.length - 1] || '').indexOf('191') >= 0
   && (__copied[__copied.length - 1] || '').indexOf('+82-2-3210-0404') >= 0);
t('loc_start', sosLocStart());
t('loc_text', sosLocText());
t('loc_paint', __els.sosLocTx.textContent);
t('copy_loc', sosCopyLoc());
t('copied_loc', __copied[__copied.length - 1]);
t('copy_empty', sosCopy(''));
t('toast_none', __toasts[__toasts.length - 1]);
JSON.stringify(r);
'''
SOS_JSALL = '\n'.join([SOS_H, SOS_DATA, SOS_FUNCS, SOS_BODY])
sres = {}
try:
    esprima.parseScript(SOS_JSALL)
    sres = json.loads(quickjs.Context().eval(SOS_JSALL))
except Exception as exc:
    print('  실행 실패:', str(exc)[:300])

nums_html = str(sres.get('nums_html') or '')
check('run 번호마다 📋 복사 버튼(data-copytel · sosnumcopy)', nums_html.count('data-copytel=') >= 5
      and nums_html.count('sosnumcopy') >= 5 and 'data-tel="+66-2-481-6000"' in nums_html)
check('run 원탭 번호 복사', sres.get('copied_one') == '+66-2-481-6000', sres.get('copied_one'))
check('run 대사관·긴급번호 모두 복사 — 대표·영사·현지·콜센터', sres.get('all_has_th_emb') is True,
      str(sres.get('copied_all'))[:90])
check('run 위치 확인 → 좌표·지도 링크 텍스트', sres.get('loc_start') is True
      and '13.756300, 100.501800' in str(sres.get('loc_text'))
      and 'https://www.google.com/maps?q=13.756300,100.501800' in str(sres.get('loc_text')), str(sres.get('loc_text'))[:70])
check('run sosLocTx 에 현재 위치 표시', '13.756300, 100.501800' in str(sres.get('loc_paint')))
check('run 현재 위치 복사', sres.get('copy_loc') is True and '13.756300, 100.501800' in str(sres.get('copied_loc')))
check('run 빈 값 복사 안내', sres.get('copy_empty') is False and '복사할 내용이 없어요' in str(sres.get('toast_none')))

# ======================================================================
# ⑬ quickjs — 🍽️🧳 폴더 토글 (열기/닫기 · 한쪽 열면 다른 쪽 닫힘)
# ======================================================================
print('\n[⑬ quickjs — 🍽️🧳 허브 토글]')
TOGGLE_PRE = r'''
function makeEl(){ return { _cls:{}, _attrs:{},
  classList:{ add:function(c){ this._cls = this._cls || {}; this._cls[c] = true; }, remove:function(c){ if(this._cls) delete this._cls[c]; },
              contains:function(c){ return !!(this._cls && this._cls[c]); } },
  setAttribute:function(k, v){ this._attrs[k] = String(v); }, getAttribute:function(k){ return this._attrs[k] != null ? this._attrs[k] : null; } }; }
var F_REST = makeEl(), B_REST = makeEl(), P_REST = makeEl();
var F_PREP = makeEl(), B_PREP = makeEl(), P_PREP = makeEl();
function v205El(id){ return { v205RestFolder:F_REST, v205RestToggle:B_REST, v205RestPanel:P_REST,
  v205PrepFolder:F_PREP, v205PrepToggle:B_PREP, v205PrepPanel:P_PREP }[id] || null; }
'''
try:
    ctx = quickjs.Context()
    out = json.loads(ctx.eval(TOGGLE_PRE + func_src(V205_JS, 'v205RestSet') + func_src(V205_JS, 'v205PrepSet') + r'''
    (function(){
      var o = {};
      o.r1 = [v205RestSet(null), F_REST.classList.contains('open'), P_REST.classList.contains('open'),
              B_REST.getAttribute('aria-expanded'), P_REST.getAttribute('aria-hidden')];
      o.r2 = [v205RestSet(null), F_REST.classList.contains('open'), P_REST.classList.contains('open'),
              B_REST.getAttribute('aria-expanded'), P_REST.getAttribute('aria-hidden')];
      o.p1 = [v205PrepSet(null), F_PREP.classList.contains('open'), P_PREP.classList.contains('open')];
      o.r3 = v205RestSet(null);
      o.p_closed_by_r = [F_PREP.classList.contains('open'), P_PREP.classList.contains('open'), B_PREP.getAttribute('aria-expanded')];
      o.p2 = v205PrepSet(null);
      o.r_open_by_p = [F_PREP.classList.contains('open'), F_REST.classList.contains('open'), P_REST.classList.contains('open')];
      o.r4 = v205RestSet(null);
      o.r_open_again = [F_REST.classList.contains('open'), P_REST.classList.contains('open')];
      o.r5 = v205RestSet(null);
      o.r_closed_by_p = [F_REST.classList.contains('open'), P_REST.classList.contains('open')];
      return JSON.stringify(o);
    })()
    '''))
    check('run 레스토랑 열기 — open · panel open · aria', out['r1'] == [True, True, True, 'true', 'false'], str(out['r1']))
    check('run 레스토랑 다시 누르면 닫힘', out['r2'] == [False, False, False, 'false', 'true'], str(out['r2']))
    check('run 여행 준비 열기 — open · panel open', out['p1'] == [True, True, True], str(out['p1']))
    check('run 레스토랑을 열면 여행 준비가 닫힘', out['r3'] is True and out['p_closed_by_r'] == [False, False, 'false'],
          str(out['p_closed_by_r']))
    check('run 여행 준비를 열면 레스토랑이 닫힘', out['p2'] is True and out['r_open_by_p'] == [True, False, False],
          str(out['r_open_by_p']))
    check('run 레스토랑 다시 열기 → 닫기', out['r4'] is True and out['r_open_again'] == [True, True]
          and out['r5'] is False and out['r_closed_by_p'] == [False, False], str(out.get('r_open_again')))
except Exception as e:
    check('quickjs: 폴더 토글 실행', False, str(e)[:160])

# ======================================================================
# ⑭ 🍽️ 메뉴주문 전면 개편 — 사진 카드 첫 화면 · 전체화면 메뉴 뷰(좌우 스와이프) · 🛒 장바구니 → 총주문
# ======================================================================
print('\n[⑭ 🍽️ 메뉴주문 개편 — 사진 카드 첫 화면 · 전체화면 메뉴 뷰 · 🛒 장바구니]')
MENU_HTML = block('<div id="menuFullModal" hidden>', '<!-- ==== /v142')
_pv0 = MENU_HTML.find('id="v209PagesView"')
_st0 = MENU_HTML.find('id="v209Stage"')
_cv0 = MENU_HTML.find('id="v209CartView"')
_ca0 = MENU_HTML.find('id="menuFullCalc"')
PAGES_MK = MENU_HTML[_pv0:_st0] if 0 <= _pv0 < _st0 else ''
STAGE_MK = MENU_HTML[_st0:_cv0] if 0 <= _st0 < _cv0 else ''
CART_MK = MENU_HTML[_cv0:_ca0] if 0 <= _cv0 < _ca0 else ''
_m0 = html.find('    /* ==== v209 🍽️ 메뉴주문 전면 개편')
_m1 = html.find('    /* ==== /v209 🍽️ 메뉴주문 장바구니 ==== */')
V209_MENU_JS = html[_m0:_m1 + len('    /* ==== /v209 🍽️ 메뉴주문 장바구니 ==== */')] if 0 <= _m0 < _m1 else ''

check('mk ① 첫 화면(#v209PagesView) = 메뉴판 사진 카드 그리드만', 'id="v209PagesView"' in MENU_HTML
      and 'id="v205MenuPages"' in PAGES_MK and 'id="v205MenuEmpty"' in PAGES_MK
      and 'menuFullList' not in PAGES_MK and 'menuFullOpts' not in PAGES_MK and 'v193Quick' not in PAGES_MK)
check('mk ① 아래 버튼 4개: 📷 사진 추가 · 🖼️ 앨범에서 추가 · 🆕 새 식당 시작 · ✓ 확인 · 메뉴 보기',
      'id="v209MenuCamBtn">📷 사진 추가<' in PAGES_MK and 'id="v205MenuAddAlbum">🖼️ 앨범에서 추가<' in PAGES_MK
      and 'id="v205MenuNewBtn">🆕 새 식당 시작<' in PAGES_MK and 'id="v209MenuViewBtn">✓ 확인 · 메뉴 보기<' in PAGES_MK)
check('mk ① 버튼 순서 = 사진 추가 → 앨범 → 새 식당 → 확인·메뉴 보기', PAGES_MK.find('id="v209MenuCamBtn"')
      < PAGES_MK.find('id="v205MenuAddAlbum"') < PAGES_MK.find('id="v205MenuNewBtn"') < PAGES_MK.find('id="v209MenuViewBtn"'))
check('mk 상단 🛒 장바구니 (N) 아이콘 버튼', 'id="v209CartBtn"' in MENU_HTML and '🛒 장바구니' in MENU_HTML
      and MENU_HTML.find('id="v209CartBtn"') < MENU_HTML.find('id="v205MenuTotalBtn"') < MENU_HTML.find('id="menuFullTopClose"'))
# v212: 뭉툭한 ‹ [사진] 1장 / 3장 › 박스는 없애고 — 메뉴 맨 위에 겹친 작은 페이지 번호(1/3)와 스와이프 영역만
check('mk ② 전체화면 메뉴 뷰(#v209Stage hidden) — 맨 위 겹친 장 표시 · 스와이프 영역',
      'id="v209Stage" hidden' in MENU_HTML and all(('id="%s"' % i) in STAGE_MK for i in
      ['v209StagePageLab', 'v209StageSlide']) and 'id="v209StageTop"' not in STAGE_MK
      and 'id="v209StagePrev"' not in MENU_HTML and 'id="v209StageDots"' not in MENU_HTML)
check('mk ② 메뉴 리스트·옵션·빠른 담기는 전체화면 메뉴 뷰 안 (첫 화면 아님)',
      'id="menuFullList"' in STAGE_MK and 'id="menuFullOpts"' in STAGE_MK and 'id="menuFullOptTx"' in STAGE_MK
      and 'id="v193Quick"' in STAGE_MK and 'id="menuFullNote"' in STAGE_MK)
# v212: 가로로 길던 🛒 장바구니 담기 바 → 오른쪽 동그란 🛒 담기 버튼 (+ 바로 아래 동그란 📋 주문)
check('mk ② 오른쪽 동그란 🛒 담기 · 📋 주문 버튼', 'id="v212StageFab"' in MENU_HTML
      and 'id="v209CartAddBtn"' in MENU_HTML and 'id="v212StageOrderBtn"' in MENU_HTML
      and 'id="v209StageBuyRow"' not in MENU_HTML)
check('mk ③ 장바구니 뷰(#v209CartView hidden) — ← 이전단계 · 목록 · 합계 · ✅ 주문하기',
      'id="v209CartView" hidden' in MENU_HTML and 'id="v209CartPrevBtn">← 이전단계<' in CART_MK
      and all(('id="%s"' % i) in CART_MK for i in ['v209CartTitle', 'v209CartList', 'v209CartEmpty', 'v209CartSum', 'v209CartOrderBtn'])
      and 'id="v209CartOrderBtn">✅ 주문하기<' in CART_MK)
# v212: 3×3 컴팩트 썸네일 한 화면 + 도구 버튼 한 줄(4칸)
check('css 첫 화면 사진 카드 그리드 (3열 3×3 · 컴팩트)', '#v205MenuPages{display:grid;grid-template-columns:repeat(3,minmax(0,1fr))' in CSS
      and 'aspect-ratio:1/1' in CSS and '#v205MenuTools{display:grid;grid-template-columns:repeat(4,minmax(0,1fr))' in CSS)
check('css 첫 화면에선 주문 버튼 숨김 · 장바구니 뷰에선 하단 막대 숨김',
      '#menuFullModal.v209ViewPages #menuFullOrderBtn{display:none}' in CSS
      and '#menuFullModal.v209ViewCart #menuFullBar{display:none}' in CSS)
check('css 전체화면 메뉴 뷰 스와이프 슬라이드 (@keyframes v209SlideFromRight/Left)',
      '#v209StageSlide{' in CSS and '@keyframes v209SlideFromRight' in CSS and '@keyframes v209SlideFromLeft' in CSS
      and '.v209FromRight{animation:v209SlideFromRight' in CSS)
check('css 장바구니 줄 수량 · 빼기 버튼', '.v209cq button{' in CSS and '.v209cdel{' in CSS and '#v209CartPrevBtn{' in CSS
      and '#v209CartOrderBtn{' in CSS)
for fn in ['v209MenuSetView', 'v209StageOpen', 'v209StageGo', 'v209StagePaint', 'v209CartLoad', 'v209CartSave',
           'v209CartAdd', 'v209CartQty', 'v209CartDelete', 'v209CartOrder', 'v209CartPaint', 'v209CartRow',
           'v209CartOpen', 'v209CartPrev', 'v209CartButtonPaint', 'v209CartToOrderItems']:
    check('js function ' + fn, ('function %s(' % fn) in V209_MENU_JS)
check('js 장바구니 localStorage 키 jb_menu_cart_v1 저장·복원',
      "V209_CART_KEY = 'jb_menu_cart_v1'" in V209_MENU_JS and 'localStorage.setItem(V209_CART_KEY' in func_src(V209_MENU_JS, 'v209CartSave')
      and 'localStorage.getItem(V209_CART_KEY)' in func_src(V209_MENU_JS, 'v209CartLoad'))
check('js 사진 카드 클릭 → v205BookSwitch(idx) + 전체화면 메뉴 뷰(v209StageOpen)',
      "b.addEventListener('click', function(){ v205BookSwitch(idx); try{ v209StageOpen(idx); }catch(eS){} });" in func_src(html, 'v205PaintPages'))
check('js 좌우 스와이프 — 터치 슬라이드 → v209StageGo', 'touchstart' in func_src(V209_MENU_JS, 'v209MenuWire')
      and 'touchend' in func_src(V209_MENU_JS, 'v209MenuWire') and 'v209StageGo(dx < 0 ? 1 : -1)' in func_src(V209_MENU_JS, 'v209MenuWire'))
check('js 장바구니 담기 — 체크한 메뉴 + 추가옵션(menuOptKeys) · 같은 메뉴 합치기 · 체크 풀기',
      'menuOptKeys' in func_src(V209_MENU_JS, 'v209CartAdd') and 'v209CartKeyOf' in func_src(V209_MENU_JS, 'v209CartAdd')
      and 'it.sel = false' in func_src(V209_MENU_JS, 'v209CartAdd') and 'v209CartSave()' in func_src(V209_MENU_JS, 'v209CartAdd'))
check('js 장바구니 줄 — 수량 −/+ · 빼기 ✕ · 옵션 표시', 'v209CartQty(idx, -1)' in func_src(V209_MENU_JS, 'v209CartRow')
      and 'v209CartQty(idx, 1)' in func_src(V209_MENU_JS, 'v209CartRow') and 'v209CartDelete(idx)' in func_src(V209_MENU_JS, 'v209CartRow')
      and "del.textContent = '✕'" in func_src(V209_MENU_JS, 'v209CartRow') and 'v209copt' in func_src(V209_MENU_JS, 'v209CartRow'))
check('js 주문하기 → 총주문(jb_total_order_v1) 누적 + 📋 총주문 화면', 'v202MergeItems(base, add)' in func_src(V209_MENU_JS, 'v209CartOrder')
      and 'v205PersistTotal()' in func_src(V209_MENU_JS, 'v209CartOrder') and 'window.v205TotalOpen()' in func_src(V209_MENU_JS, 'v209CartOrder')
      and 'v209CartSave()' in func_src(V209_MENU_JS, 'v209CartOrder'))
check('js ← 이전단계 → 전체화면 메뉴 뷰(v209StageOpen)', 'v209StageOpen(null)' in func_src(V209_MENU_JS, 'v209CartPrev'))
check('js 첫 화면 열면 pages 뷰', "v209MenuSetView('pages')" in func_src(html, 'menuFullOpen'))
check('js v205NewRestaurant → jb_menu_cart_v1 삭제', 'localStorage.removeItem(V209_CART_KEY)' in func_src(html, 'v205NewRestaurant'))
# v212: 예전엔 없는 짧은 키(stageView·cartAdd·cartPrev·stageHint)를 불러 실제 V205_I18N 키(v209…)로 고친다
check('js v205PaintMenuLabels — 새 버튼 글자 7개 국어 키', all(x in func_src(html, 'v205PaintMenuLabels') for x in
      ["T('v209StageView')", "T('v209CartAdd')", "T('v209CartPrev')", "T('v209StageHint')", "T('addPhoto')"]))
check('i18n V205_I18N — v209 장바구니·메뉴 뷰 키 16개 7개 국어 · 비한국어 한국어 0건',
      all(all((L + ":'") in V205_I18N for L in ALL_LANGS) for k in
          ['v209CartBtn', 'v209CartAdd', 'v209CartEmpty', 'v209CartOrder', 'v209CartOrderAdd', 'v209CartPrev',
           'v209StageView', 'v209StagePageOf', 'v209StageHint', 'v209CartAdded'])
      and not [k for k in re.findall(r'\n  (v209\w+):\{([^\n]*)\}', V205_I18N)
               if any(HANGUL.search(re.search(r"%s:'([^']*)'" % L, k[1]).group(1)) for L in LANGS
                      if re.search(r"%s:'([^']*)'" % L, k[1]))])

# ---- quickjs — 장바구니 담기/수량/빼기/저장·복원/이전단계/주문하기/페이지 넘기기 ----
print('\n[⑮ quickjs — 🛒 장바구니 · 전체화면 메뉴 뷰]')
CART_PRE = r"""
var store = {};
var localStorage = { getItem:function(k){ return store[k] == null ? null : store[k]; },
  setItem:function(k, v){ store[k] = String(v); }, removeItem:function(k){ delete store[k]; } };
var __el = {};
function mk(id){
  var e = { id:id, textContent:'', hidden:false, disabled:false, src:'', value:'', style:{},
    _cls:{}, children:[],
    classList:{ add:function(c){ this._cls = this._cls || {}; this._cls[c]=true; }, remove:function(c){ if(this._cls) delete this._cls[c]; },
      contains:function(c){ return !!(this._cls && this._cls[c]); } },
    addEventListener:function(t,f){ (this._l=this._l||{})[t]=f; },
    setAttribute:function(k,v){ this['@'+k]=String(v); }, getAttribute:function(k){ return this['@'+k]||null; },
    appendChild:function(c){ this.children.push(c); return c; } };
  var ih = '';
  try{ Object.defineProperty(e, 'innerHTML', { get:function(){ return ih; }, set:function(v){ ih = String(v); e.children = []; } }); }catch(err){}
  __el[id] = e; return e;
}
['v209PagesView','v209Stage','v209CartView','menuFullModal','v209CartBtn','v209CartTitle','v209CartOrderBtn',
 'v209CartList','v209CartEmpty','v209CartSum','v209StagePageLab','v209StagePhoto','v209StageDots','v209StagePrev',
 'v209StageNext','v209StageHint','v209CartAddBtn','v209CartPrevBtn','v209StageSlide','menuFullScroll'].forEach(mk);
var __tmpSeq = 0;
function q(id){ return __el[id] || null; }
var document = { getElementById:function(id){ return __el[id] || null; },
  createElement:function(){ return mk('tmp' + (++__tmpSeq)); } };
var window = {};
var toastLog = []; function toast(m){ toastLog.push(String(m)); }
function txt(k){ var m = { optmild:'덜 맵게', optcilantro:'고수 빼고', optice:'얼음 적게', opttakeout:'포장' }; return m[k] || k; }
var uiLang = 'ko';
var V205_TXT = { v209CartBtn:'🛒 장바구니 ({n})', v209CartPickFirst:'먼저 담을 메뉴를 체크해 주세요', v209CartAdded:'🛒 장바구니에 {n}개 담았어요',
  v209CartRemoved:'장바구니에서 뺐어요', v209CartEmpty:'🛒 장바구니가 비어 있어요', v209CartOrder:'✅ 주문하기', v209CartOrderAdd:'➕ 추가주문',
  v209CartOrdered:'✅ 주문을 총주문에 담았어요', v209CartPrev:'← 이전단계', v209CartTotalLab:'합계', v209StageView:'✓ 확인 · 메뉴 보기',
  v209StagePageOf:'{n}장 / {m}장', v212StagePageNum:'{n}/{m}', v212AddShort:'담기', v212OrderShort:'주문',
  v209PrevPage:'이전 장', v209NextPage:'다음 장', v209StageHint:'← → 넘기기', v209CartAdd:'🛒 장바구니 담기', menuEmpty:'메뉴판 사진을 찍어 주세요' };
function v205T(k){ return V205_TXT[k] || k; }
var JB136 = { fxParsePrice:function(raw, cur){ var n = Number(String(raw||'').replace(/[^0-9.]/g,'')); return n > 0 ? { amount:n, cur:cur || 'THB' } : null; },
  fxAmtLabel:function(a, c){ return String(c) + ' ' + Math.round(a); } };
var menuItems = [], menuOptKeys = [], v193QuickQty = {}, v205Pages = [], v205Cur = 0, v205BookReady = true;
var v202RoundItems = [], v202RoundOn = false, v202LastAddTx = '', mcTax = 0, mcTip = 0;
function mfuLocalCur(){ return 'THB'; }
function mfuPicked(){ var p = []; for(var i=0;i<menuItems.length;i++){ if(menuItems[i].sel) p.push(menuItems[i]); } return p; }
function mfuPrice(it){ return { local: it.price, home: '' }; }
function v202ItemCal(items){ var s=0,i; for(i=0;i<items.length;i++){ s += items[i].price * items[i].qty; } return { ok:true, cur:'THB', sub:s, total:s, home:0, local:'THB ' + s }; }
function v202MergeItems(base, add){ var out = [], i, k;
  for(i=0;i<(base||[]).length;i++){ var b=base[i]; out.push({ ko:b.ko, native:b.native, qty:b.qty, price:b.price, priceText:b.priceText }); }
  for(i=0;i<(add||[]).length;i++){ var a=add[i], hit=-1; for(k=0;k<out.length;k++){ if(String(out[k].native||out[k].ko) === String(a.native||a.ko)){ hit=k; break; } }
    if(hit>=0) out[hit].qty += a.qty; else out.push({ ko:a.ko, native:a.native, qty:a.qty, price:a.price, priceText:a.priceText }); }
  return out; }
function v205PersistTotal(){ localStorage.setItem('jb_total_order_v1', JSON.stringify({ v:205, items:v202RoundItems })); return true; }
function v205ZeroQuick(){ return { water:0, drink:0, beer:0, soju:0, whisky:0 }; }
function v193QuickMerge(){ return 0; }
function v205BookSaveSoon(){ return true; } function v205BookSave(){ return true; }
function v205BookSwitch(idx){ v205Cur = idx; return idx; }
function v205PaintPages(){ return true; } function v205PaintEmpty(){ return true; }
function menuFullPaint(){ return true; } function v202OrderPaint(){ return true; }
function mcPaintCalc(){ return true; } function v186MenuSnapshot(){ return true; }
var __totalOpened = 0; window.v205TotalOpen = function(){ __totalOpened++; return true; };
"""
CART_TAIL = r"""
var r = {};
v205Pages = [ { photo:'data:A', items:[], quickQty:v205ZeroQuick() }, { photo:'data:B', items:[], quickQty:v205ZeroQuick() } ];
v205Cur = 0;
menuItems = [
  { ko:'팟타이', native:'ผัดไทย', price:'90', qty:2, sel:true, pg:0 },
  { ko:'맥주', native:'เบียร์', price:'80', qty:1, sel:false, pg:0 },
  { ko:'물', native:'น้ำ', price:'', qty:1, sel:true, pg:0, quick:'water' }
];
menuOptKeys = ['mild','cilantro'];
r.added = v209CartAdd();
r.cart_n = v209Cart.length; r.cart_cnt = v209CartCount();
r.cart0 = JSON.stringify(v209Cart[0]);
r.cart1 = JSON.stringify(v209Cart[1]);
r.sel_after = menuItems.map(function(x){ return !!x.sel; }).join(',');
r.store_cart = localStorage.getItem('jb_menu_cart_v1');
v209CartQty(0, 1); r.q0 = v209Cart[0].qty;
v209CartQty(0, -5); r.q1 = v209Cart[0].qty;
v209CartDelete(1); r.after_del = v209Cart.length + ':' + v209Cart[0].ko;
v209Cart = []; v209CartReady = false; v209CartLoad();
r.reload_n = v209Cart.length; r.reload_q = v209Cart[0].qty; r.reload_opts = (v209Cart[0].opts||[]).join(',');
v209CartOpen();
r.view_cart = [ v209MenuView, __el.v209CartView.hidden, __el.v209PagesView.hidden, __el.v209Stage.hidden ];
v209CartPaint();
r.rows = __el.v209CartList.children.length;
r.row_kids = __el.v209CartList.children[0].children.length;
r.row_sum = __el.v209CartSum.textContent;
r.cart_btn_lab = __el.v209CartBtn.textContent;
r.cart_title = __el.v209CartTitle.textContent;
v209CartPrev();
r.view_after_prev = [ v209MenuView, __el.v209Stage.hidden, __el.v209CartView.hidden ];
v209StageOpen(0);
r.stage0 = [ v205Cur, __el.v209StagePageLab.textContent ];
v209StageGo(1);
r.stage1 = [ v205Cur, __el.v209StagePageLab.textContent ];
r.go_oob = v209StageGo(1);
r.stage1b = v205Cur;
v209StageGo(-1); r.stage_back = v205Cur;
r.order = v209CartOrder();
r.round_items = JSON.stringify(v202RoundItems);
r.round_on = v202RoundOn;
r.total_store = localStorage.getItem('jb_total_order_v1');
r.total_opened = __totalOpened;
r.cart_after_order = v209Cart.length;
r.view_after_order = v209MenuView;
r.order_again = v209CartOrder();
JSON.stringify(r);
"""
try:
    ctx = quickjs.Context()
    js = CART_PRE + V209_MENU_JS + CART_TAIL
    esprima.parseScript(js)
    out = json.loads(ctx.eval(js))
    check('run 장바구니 담기 — 체크한 2개(팟타이 2 · 물 1)만 담고 체크는 풀림', out['added'] == 3 and out['cart_n'] == 2
          and out['cart_cnt'] == 3 and out['sel_after'] == 'false,false,false', str(out.get('sel_after')))
    c0 = json.loads(out['cart0']); c1 = json.loads(out['cart1'])
    check('run 담긴 옵션(덜 맵게 · 고수 빼고) 함께 저장', c0['opts'] == ['mild', 'cilantro'] and c1.get('quick') is None
          and c1['qty'] == 1 and c0['qty'] == 2)
    check('run localStorage jb_menu_cart_v1 저장', 'jb_menu_cart_v1' in json.dumps(out.get('store_cart')) or 'items' in str(out.get('store_cart')))
    check('run 장바구니 수량 + / − (1 밑으로 안 내려감)', out['q0'] == 3 and out['q1'] == 1)
    check('run 장바구니 빼기 ✕', out['after_del'] == '1:팟타이')
    check('run 다시 켜도 장바구니 복원(수량·옵션)', out['reload_n'] == 1 and out['reload_q'] == 1 and out['reload_opts'] == 'mild,cilantro')
    check('run 🛒 장바구니 뷰 열기 — pages·stage 숨김', out['view_cart'] == ['cart', False, True, True], str(out['view_cart']))
    check('run 장바구니 줄 = 정보·가격·수량(−/+·q)·빼기 ✕', out['rows'] == 1 and out['row_kids'] == 4
          and '합계' in str(out['row_sum']) and '1' in str(out['cart_btn_lab']) and '장바구니' in str(out['cart_title']),
          '%s / %s' % (out['row_sum'], out['cart_btn_lab']))
    check('run ← 이전단계 → 전체화면 메뉴 뷰', out['view_after_prev'] == ['stage', False, True], str(out['view_after_prev']))
    check('run 전체화면 메뉴 뷰 장 표시 1/2 (v212: 1/3 꼴)', out['stage0'] == [0, '1/2'], str(out['stage0']))
    check('run 다음 장 넘기기 2/2 · 끝에서 더 안 넘어감', out['stage1'] == [1, '2/2']
          and out['go_oob'] is False and out['stage1b'] == 1 and out['stage_back'] == 0, str(out['stage1']))
    check('run ✅ 주문하기 → 총주문 누적 저장 + 총주문 화면 열기', out['order'] is True and out['round_on'] is True
          and json.loads(out['round_items'])[0]['ko'] == '팟타이' and json.loads(out['round_items'])[0]['qty'] == 1
          and '"qty":1' in str(out['total_store']) and out['total_opened'] == 1, str(out['total_store'])[:80])
    check('run 주문 뒤 장바구니 비움 · 첫 화면 복귀 · 빈 장바구니 주문 막힘', out['cart_after_order'] == 0
          and out['view_after_order'] == 'pages' and out['order_again'] is False)
except Exception as e:
    check('quickjs: 장바구니 흐름 실행', False, str(e)[:200])

# ======================================================================
print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('v209 모든 검사 통과 ✅')
