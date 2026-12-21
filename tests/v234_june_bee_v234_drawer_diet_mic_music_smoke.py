# -*- coding: utf-8 -*-
"""v234 검사 — 🧰 전체 여행 도구(앱 서랍) · 첫 화면 다이어트 · 🎤 아래 마이크 즉각 반응/헛인식 · 🎵 음악 실행 ·
🚬 공항 흡연실 공식 확인만 · 🎧 일반 자동 대화 모드 말 끝 대기 1.5초 복구(이어폰과 분리)

  python3 tests/v234_june_bee_v234_drawer_diet_mic_music_smoke.py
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
GRADLE = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')
GRADLE_TXT = open(GRADLE, encoding='utf-8').read() if os.path.exists(GRADLE) else ''
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
MAIN_KT = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read() if os.path.exists(os.path.join(JAVA, 'MainActivity.kt')) else ''
DG_KT = open(os.path.join(JAVA, 'DeepgramSpeech.kt'), encoding='utf-8').read() if os.path.exists(os.path.join(JAVA, 'DeepgramSpeech.kt')) else ''

NONKO = ['en', 'ja', 'zh', 'th', 'vi', 'es']
LANGS = ['ko'] + NONKO
HANGUL = re.compile(r'[\uac00-\ud7af]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-96s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-96s %s' % (name, detail))


def cut(a, b, src):
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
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
    return brace_from(src, i) if i >= 0 else ''


print('v234 검사 —', path)

# ======================================================================
print('\n[① 버전 · 파일 · 문법 · 공지]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 308', vc is not None and int(vc.group(1)) == 308, vc.group(1) if vc else '')
check('gradle versionName 1.0.108', vn is not None and vn.group(1) == '1.0.108', vn.group(1) if vn else '')
check('푸터 1.0.108', '<div class="footver">June bee Version 1.0.108</div>' in html)
check('여행비서 버전 표기 1.0.108', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.108<', html) is not None)
check('appVersion 7개 국어 = 1.0.108 · 1.0.108 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.108'[^}]*es:'June bee Version 1\.0\.108'\}", html) is not None
      and html.count('1.0.108') == 9, str(html.count('1.0.108')))
cards = re.findall(r'✨ June bee v234 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v234 공지 카드 7개 국어 · 비한국어 6장 한국어 0건', len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v234 공지 7개 국어 · v233 카드보다 앞 (v235 카드가 그 위에 붙는다)',
      html.count('✨ June bee v234 ') == 7
      and html.find('✨ June bee v234 ') < html.find('✨ June bee v233 '))
check('v234 공지 한국어 — 앱 서랍 · 첫 화면 다이어트 · 아래 마이크 · 음악 · 흡연실 · 자동 대화 1.5초',
      len(cards) == 7 and all(k in cards[0] for k in ['전체 여행 도구', '첫 화면', '아래 마이크', '0ms', '음악', '흡연실', '자동 대화 모드 말 끝 대기 1.5초']),
      (cards[0][:80] if cards else ''))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js = True
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        print('     esprima block %d:' % bi, str(e)[:160])
check('esprima — 모든 <script>', ok_js, '스크립트 %d블록' % len(blocks_js))
check('assets/index.html 과 바이트 동일', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# ======================================================================
print('\n[② 🧰 전체 여행 도구 — 앱 서랍 (검색 · ⭐ 자주 쓰는 핵심 ✏️ 편집 · 4개 폴더)')
# ======================================================================
drawer = cut('<div id="v234DrawerModal" hidden', '<!-- ==== /v234 🧰 전체 여행 도구 ==== -->', html)
check('서랍 모달 #v234DrawerModal — ← 뒤로 · 제목 · 🔍 검색창 · ⭐ 자주 쓰는 핵심 ✏️ 편집 · 4개 폴더 · 검색 결과',
      all(x in drawer for x in ['id="v234DrawerBack"', 'id="v234DrawerTitle"', 'id="v234DrawerSearch"', 'id="v234FavBox"',
                                'id="v234FavEdit"', 'id="v234FavGrid"', 'id="v234Folders"', 'id="v234SearchBox"', 'id="v234SearchGrid"'])
      and '🧰 전체 여행 도구' in drawer and '🔍' in drawer and '✏️ 편집' in drawer and '검색: 흡연실, 환율, 택시, 약국, 비자...' in drawer)
check('맨 아래 줄 #bottomToolsBar — 📷 카메라 · ✏️ 낙서장 · 🎙️ 녹음기 · 🧰 전체 도구 (체험 D-30·👑 PRO 는 위 🐝 PRO 로 통합)',
      all(x in html for x in ['id="camHandle"', 'id="padHandle"', 'id="recHandle"', 'id="v234DrawerBtn"'])
      and html.find('id="recHandle"') < html.find('id="v234DrawerBtn"')
      and 'class="protrialbar v234moved"' in html and 'class="v228probtn v234moved"' in html)
check('서랍 도구 목록 — v306 7개 그룹(안전·스캠 / 공항·출입국 / 출발 준비 / 식사·쇼핑 / 이동·숙소 / 날씨·가이드 / 환율·번역 도구) · 49개 도구',
      all(x in html for x in ["g:'safe'", "g:'air'", "g:'food'", "g:'move'", "g:'prep'", "g:'weather'", "g:'fx'",
                                "v234GSafe:{ko:'🛡️ 안전·스캠'", "v234GAir:{ko:'✈️ 공항·출입국'",
                                "v234GFood:{ko:'🍽️ 식사·쇼핑'", "v234GMove:{ko:'🚇 이동·숙소'", "v234GPrep:{ko:'🧳 출발 준비'",
                                "v234GWeather:{ko:'🌤️ 날씨·가이드'", "v234GFx:{ko:'💱 환율·번역 도구'", "v306QrName:{ko:'QR 안전 스캔'"])
      and html.count("{ id:'") >= 49 and len(re.findall(r"\{ id:'[A-Za-z0-9]+', ico:'", html)) >= 49)
tools = re.findall(r"\{ id:'([A-Za-z0-9]+)', ico:'([^']+)', k:'([A-Za-z0-9_]+)', g:'(safe|air|prep|food|move|weather|fx)' \}", html)
ids = [t[0] for t in tools]
check('서랍 도구 — air/food/move/prep 그룹에 골고루 · 필수 도구(택시·환율·비자·SOS·흡연실·공항 혼잡도·위젯·공지·설명서) 포함',
      len(tools) >= 40 and all(i in ids for i in ['airport', 'transfer', 'smoke', 'lounge', 'immStrict', 'visa', 'delivery', 'michelin', 'aiShop',
                                                  'webTr', 'taxi', 'lastTrain', 'hotelTop5', 'course', 'fx', 'pack', 'pharmNum', 'atm', 'plug',
                                                  'wxClothes', 'ytStudy', 'vault', 'sos', 'live', 'cam', 'album', 'offline', 'map'])
      and len(tools) == 49 and all(len([t for t in tools if t[3] == g]) >= 5 for g in ['safe', 'air', 'prep', 'food', 'move', 'weather', 'fx']), str(len(tools)))
keys234 = ['q_drawer', 'q_airport', 'q_docent', 'v234Title', 'v234SearchPh', 'v234Fav', 'v234FavEdit', 'v234FavDone', 'v234FavHint',
           'v234FavFull', 'v234Search', 'v234Empty', 'v234Foot', 'v234More', 'v234Fold', 'v234GAir', 'v234GFood', 'v234GMove', 'v234GPrep',
           'v234Sos', 'v234Live', 'v234Cam', 'v234Album', 'v234Notice', 'v234Widget', 'v234Help', 'v234Lang', 'v234Settings', 'v234Offline',
           'v234Map', 'v234NoListen', 'v234BgmPick', 'v234BgmFail', 'v234BgmPickTitle']
badk = []
for k in keys234:
    m = re.search(r"\b%s:\{ko:'(?:[^'\\]|\\.)*', en:'(?:[^'\\]|\\.)*', ja:'(?:[^'\\]|\\.)*', zh:'(?:[^'\\]|\\.)*', th:'(?:[^'\\]|\\.)*', vi:'(?:[^'\\]|\\.)*', es:'(?:[^'\\]|\\.)*'\}" % re.escape(k), html)
    if not m:
        badk.append(k)
check('v234 새 문구 %d개 — 7개 국어(ko·en·ja·zh·th·vi·es) 모두 존재' % len(keys234), not badk, str(badk[:4]))
check('서랍 기능 — 기본 ⭐ 자주 쓰는 핵심 [taxi, fx, visa, sos] · localStorage 저장 키 · 편집 최대 8개 · 즉시 검색(input) · 도구 탭 시 실행 후 닫기',
      "var DEFAULT_FAV = ['taxi', 'fx', 'visa', 'sos'];" in html and "var LS_KEY = 'v234_drawer_fav_v1';" in html
      and "if(f.length >= 8){ window.v234Toast(v234T('v234FavFull')); return; }" in html
      and "on('v234DrawerSearch', 'input'" in html and 'window.v234RunTool = function(id){' in html
      and 'window.v234DrawerOpen = function(){' in html and 'window.v234DrawerClose = function(){' in html)
check('서랍 열기 연결 — 맨 아래 🧰 버튼 · 부채꼴 🧰 전체 도구(v215Run drawer) · 뒤로가기 V178_LAYERS 맨 앞',
      "on('v234DrawerBtn', 'click'" in html and "if(a === 'drawer'){" in html and 'window.v234DrawerOpen()' in html
      and "id:'v234DrawerModal', close:function(){" in html
      and html.find("id:'v234DrawerModal'") < html.find("id:'v223YtModal', close"))
check('서랍 도구 실행 — airport → 공항 혼잡도 · sos → #aiSosBtn · docent → 라이브 모드 · webTr → v215Run · 나머지 window.jb215.run(id)',
      "if(t === 'airport'){ var hub = window.jbTravelHub;" in html and "if(t === 'sos') return clickId('aiSosBtn');" in html
      and "if(t === 'docent'){ try{ if(window.jb215 && typeof window.jb215.liveMode === 'function') window.jb215.liveMode('docent'); }" in html
      and "if(window.jb215 && typeof window.jb215.run === 'function') return !!window.jb215.run(t);" in html)

# ======================================================================
print('\n[③ 부채꼴 퀵 메뉴 다이어트 — 부채꼴당 핵심 3개 + 🧰 전체 도구]')
# ======================================================================
fans = cut('  var V215_FANS = [', '  var V215_WX_FAN =', html)
check('v240 — 부채꼴은 v234 이전 목록으로 복원(drawer 항목 없음) · 🧰 전체 도구는 여행 비서 상위 아이콘 타일(#v240AllToolsBtn)이 v234 서랍을 연다',
      len(re.findall(r"\{ id:'v205RestFolder'|\{ id:'v205PrepFolder'|\{ id:'v210AirFolder'|\{ id:'aiLiveBtn', key|\{ id:'hubViewerBtn', key|\{ id:'v210TransitBtn', key", fans)) == 6
      and fans.count("{ id:'drawer', ico:'🧰', k:'q_drawer' }") == 0
      and 'id="v240AllToolsBtn"' in html and "on('v240AllToolsBtn', 'click'" in html)
check('v215Run drawrer → v234DrawerOpen · 날씨 부채꼴 3개 유지', "if(a === 'drawer'){" in func_src(html, 'v215Run')
      and re.findall(r"id:'(wx\w+)'", cut('  var V215_WX_FAN = {', '/* ---- v215 데이터 ②', html)) == ['wxClothes', 'wxUv', 'wxRain'])

# ======================================================================
print('\n[④ ✨ 첫 화면 다이어트')
# ======================================================================
brand = cut('<div class="brandline">', '<div class="topacts">', html)
topacts = cut('<div class="topacts">', '<span id="uiLangProbe"', html)
check('맨 위 줄 (v260) — 🐝 June bee 로고 옆 📥 오프라인팩(#proBtn, .v256hicon) · 💎 Pro · 🐝 PRO · ⚙️ 설정 만 (Travel Voice·📱 위젯·📢 공지·여행 문구는 v234moved · 🚕 택시는 헤더에서 빠져 ⚙️ 꾹 부채꼴로)',
      'class="v256hicon v287packbtn" id="proBtn"' in brand and 'id="topTaxiBtn"' not in brand and '>🚕 택시</button>' not in brand
      and 'id="v240TrProLink"' in brand and 'id="v178FloatBtn"' in brand and 'id="setBtn"' in brand
      and brand.find('id="v240TrProLink"') < brand.find('id="v178FloatBtn"') < brand.find('id="v234TopPro"') < brand.find('id="proBtn"') < brand.find('id="setBtn"')
      and 'id="v234TopPro"' in brand and '#v178FloatBtn:not([hidden]) + #v234TopPro{display:none}' in html
      and 'class="jbtag v234moved"' in brand and 'id="v184WidgetBtn"' in brand and 'class="jbwidget v234moved"' in brand
      and 'id="topNoticeBtn"' in brand and 'class="jbnotice v234moved"' in brand and 'id="jbTail"' in brand and 'jbtail v234moved' in brand)
check('v260 헤더 정리 — 둘째 줄 .topacts 는 🗺️ 지도 · 🌙 다크 버튼을 품고 CSS 로 숨긴다(.topacts{display:none!important}) · 맨 위 헤더 줄(brandline)엔 📥 오프라인팩(v256hicon) · 💎 Pro · 🐝 PRO · ⚙️ 설정 · ⚙️ 꾹 부채꼴 V215_SET_FAN = 🚕 택시 · 🗺️ 지도 · 🌙 다크',
      all(x in topacts for x in ['id="mapToggleBtn"', 'id="themeBtn"']) and 'id="proBtn"' not in topacts
      and 'id="aiCleanChip"' not in topacts and 'id="setBtn"' not in topacts
      and 'class="mapbtn v234moved" id="uiLangSel"' in topacts and 'class="mapbtn v234moved" id="helpBtn"' in topacts
      and '.topacts{display:none!important}' in html and 'v256hicon' in html
      and 'id="proBtn"' in brand and 'id="mapToggleBtn"' not in brand and 'id="themeBtn"' not in brand
      and 'id="v240TrProLink"' in brand and 'id="setBtn"' in brand
      and 'el.textContent = v287PackTxt();' in html and 'el.title = packTopLabel();' in html
      and "$('mapToggleBtn').textContent = uiT('map') || '🗺️ 지도';" in html
      and "themeBtn.textContent = dark ? '☀️ 라이트' : '🌙 다크';" in html
      and "{ id:'taxi', ico:'🚕', k:'q_taxi' }" in html and "{ id:'modeToggle', ico:'🧳', k:'q_modeToggle' }" in html and "{ id:'themeToggle', ico:'🌙', k:'q_themeToggle' }" in html)
check('v304 ⚙️ 설정 원클릭 — 📥 오프라인팩 · (숨긴) 지도 유지 · 🌙 다크 중복 버튼(#v258SetTheme)은 제거(화면 모드 1. 로 통일) · 숨긴 첫 화면 버튼을 대신 누른다',
      all(x in html for x in ['id="v258SetOffline">📥 오프라인팩</button>', 'id="v258SetMap">🗺️ 지도</button>'])
      and 'id="v258SetTheme">🌙 다크</button>' not in html
      and "on('v258SetOffline', 'click', function(){ v258SetRun('proBtn'); });" in html
      and "on('v258SetMap', 'click', function(){ v258SetRun('mapToggleBtn'); });" in html)
check('v256 F-추가 — 🚕 택시 버튼의 PRO 배지 제거 (#topTaxiBtn::after 없음 · #dialogBtn::after 는 그대로)',
      '#topTaxiBtn::after' not in html and "#dialogBtn::after{content:'PRO';" in html)
check('📣 읽어주기 — 글씨 빼고 아이콘만 (paintAutoRead → 📣 · aria-label/title v222ReadOn/Off)',
      'id="autoReadBtn" aria-pressed="true" aria-label="읽어주기" title="읽어주기">📣</button>' in html
      and "autoReadBtn.textContent = '📣';" in html and "autoReadBtn.setAttribute('aria-label', v222tx);" in html)
check('🎧 이어폰 모드 — 👑 PREMIUM 배지 · 다크·골드 그라데이션(샴페인 골드 테두리) · 🎧 이어폰 모드 라벨 (v256: 켜짐/꺼짐 표시용 span + 토글 스위치)',
      "id=\"v221EarBtn\" aria-pressed=\"false\"><span class=\"v256EarIn\"><span class=\"v256EarLab\" id=\"v256EarLab\">🎧 핸즈프리 모드</span>" in html
      and 'v256EarSw' in html and 'v256EarState' in html
      and "#v221EarBtn::after{content:'👑 PREMIUM'!important" in html
      and 'background:linear-gradient(135deg,#17161c 0%,#2c2416 52%,#14131a 100%)!important' in html
      and 'border:1.5px solid #e7c877!important' in html
      and "v222Ear:{ko:'🎧 핸즈프리 모드'" in html)
check('주황 번역 카드 — 📺 전체화면 · 복사 · 🔊 읽기/⏹️ 정지만 (가- · 가+ · 읽기속도는 v234moved → ⚙️ 설정으로)',
      'id="fontDown" class="v234moved"' in html and 'id="fontUp" class="v234moved"' in html and 'id="rateSel" class="v234moved"' in html
      and 'id="bigShowBtn"' in html and 'id="copyBtn"' in html and 'id="speakBtn"' in html and 'id="stopSpeakBtn"' in html)
check('📷 카메라 번역 · 🖼️ 앨범 번역 — 글씨·채움 배경 없이 투명 바닥 + 고화질 SVG 아이콘(.v234pico) · aria-label/title 유지',
      'id="v178CamBtn" aria-label="📷 카메라 번역" title="📷 카메라 번역"><svg class="v234pico"' in html
      and 'id="v178AlbumBtn" aria-label="🖼️ 앨범 번역" title="🖼️ 앨범 번역"><svg class="v234pico"' in html
      and '.v178photorow .v178photobtn{flex:1;min-height:56px;padding:8px 0;gap:0;border:0!important;border-radius:16px;background:transparent!important' in html
      and 'e.setAttribute(\'aria-label\', t); e.title = t;' in html
      and "txt('v178CamBtn', 'v178CamTr'" not in html)
check('💬 자주 쓰는 말 — 하얀 네모 배경·테두리 없이 투명 바탕에 글씨만',
      '.v178phrasetoggle{background:transparent!important;border:0!important;box-shadow:none!important' in html)
check('⚙️ 설정 더보기 — 🌐 앱 언어 · 🔤 가-/가+ · ⏱️ 읽기속도 · 📱 위젯 · 📢 공지 · 📖 설명서 (첫 화면에서 빠진 것들)',
      all(x in html for x in ['id="v234SetMore"', 'id="v234LangSel"', 'id="v234SetFontDown"', 'id="v234SetFontUp"', 'id="v234SetRate"',
                              'id="v234SetWidget"', 'id="v234SetNotice"', 'id="v234SetHelp"'])
      and "on('v234SetFontDown', 'click', function(){ clickId('fontDown'); });" in html
      and "us.dispatchEvent(new Event('change', { bubbles:true }))" in html)

# ======================================================================
print('\n[⑤ 🎤 아래 마이크(micBtn2) — 즉각 0ms 진동·눌림 + 언어 확정 + 헛인식 거르기')
# ======================================================================
wire = func_src(html, 'wireMic')
check('wireMic pointerdown — 0ms 즉시 v234Haptic(12) 진동 + .pressed + stateOf(w, holding) → holdStart',
      "window.v234Haptic(12)" in wire and "btn.classList.add('pressed'); stateOf(w, 'holding');" in wire
      and wire.find('v234Haptic') < wire.find('holdStart(btn, w, e);'))
hs = func_src(html, 'holdStart')
check('holdStart — 네이티브 마이크 시작은 requestAnimationFrame 다음 프레임(0ms 타이머)으로 미뤄 UI 페인트를 막지 않는다',
      'requestAnimationFrame(v234HoldFire)' in hs and '}, 0);' in hs and 'V182_HOLD_START_MS);' not in hs)
check('holdReleaseCapture — 손을 떼면 .pressed 제거', "if(el) el.classList.remove('pressed');" in func_src(html, 'holdReleaseCapture'))
sl = func_src(html, 'startListen')
check('startListen — 위 마이크 sl(자동이면 ko) · 아래 마이크(micBtn2) bottomLang()(tl) 로 듣는 언어를 정확히 확정 (r._v234code · r.lang)',
      "var v234ListenCode = (w === 'src') ? ((sl === 'auto') ? 'ko' : sl) : bottomLang();" in sl
      and "if(!v234ListenCode || v234ListenCode === 'auto') v234ListenCode = 'ko';" in sl
      and 'r._v234code = v234ListenCode;' in sl and 'r.lang = langInfo(v234ListenCode).speak;' in sl)
ft = func_src(html, 'finishListenTranslation')
check('finishListenTranslation(tgt) — tl 언어와 다른 문자권 헛인식("She going home.")은 버리고 다시 눌러 말하라고 안내 · roman 줄 비움',
      'window.v234LangMismatch(foreignSaid, fCode)' in ft and "v164T('v234NoListen'" in ft
      and "roman.textContent = '';" in ft and 'showEmpty' in ft)
check('finishListenTranslation(src) — 위 마이크도 같은 헛인식 거르기 · Whisper 환각 목록에 She going home 추가',
      'window.v234LangMismatch(input.value, sc)' in ft and "'She going home'," in html and "'Going home'," in html)
check('MainActivity — @JavascriptInterface haptic(ms) (Vibrator · VibrationEffect · 1~80ms 제한 · VIBRATE) · Native.haptic 브리지 · v234Haptic(네이티브 우선 → navigator.vibrate 폴백)',
      'fun haptic(ms: Int): Boolean' in MAIN_KT and 'VibrationEffect.createOneShot(dur, VibrationEffect.DEFAULT_AMPLITUDE)' in MAIN_KT
      and 'import android.os.VibratorManager' in MAIN_KT and 'Native.haptic = function(ms){' in html
      and 'window.v234Haptic = function(ms){' in html and 'N.haptic(n)' in html)
check('빈 검은 토스트 금지 — toast(msg) 가 빈 문자열이면 띄우지 않는다 · v234Toast 도 동일 가드',
      "var v234m = String(msg == null ? '' : msg).trim();" in func_src(html, 'toast') and 'if(!v234m) return;' in func_src(html, 'toast')
      and "var m = String(msg == null ? '' : msg).trim(); if(!m) return false;" in html)
check('.mic.pressed 시각 눌림 CSS 존재', '#micBtn.pressed' in html and '#micBtn2.pressed' in html)

# ---- quickjs: v234LangMismatch ----
mfunc = cut('  window.v234LangMismatch = function(text, code){', '\n  };', html)
if mfunc:
    mfunc += '\n  };'
qs = 'var window = globalThis;\n' + mfunc + r'''
JSON.stringify({
  koEn: window.v234LangMismatch('She going home.', 'ko'),
  koEn2: window.v234LangMismatch('Thank you', 'ko-KR'),
  koKo: window.v234LangMismatch('외로울 때면', 'ko'),
  enEn: window.v234LangMismatch('When I am lonely', 'en'),
  thEn: window.v234LangMismatch('She going home.', 'th'),
  thTh: window.v234LangMismatch('สวัสดีครับ', 'th'),
  es: window.v234LangMismatch('Hola amigo', 'es'),
  longko: window.v234LangMismatch(Array(51).join('a '), 'ko')
});
'''
try:
    esprima.parseScript(qs)
    qm = json.loads(quickjs.Context().eval(qs))
except Exception as exc:
    qm = {}
    print('  quickjs mismatch 실패:', str(exc)[:200])
check('quickjs: v234LangMismatch — ko 로 듣는데 영어권 문장이면 True · 한국어면 False · en/es 는 False · th 도 같은 규칙',
      qm.get('koEn') is True and qm.get('koEn2') is True and qm.get('koKo') is False and qm.get('enEn') is False
      and qm.get('thEn') is True and qm.get('thTh') is False and qm.get('es') is False and qm.get('longko') is False, str(qm))

# ======================================================================
print('\n[⑥ 🎵 인앱 음악 — 누르면 바로 파일 선택기 + 실패 시 폴백/안내')
# ======================================================================
tog = func_src(html, 'v222BgmToggleBtn')
check('v222BgmToggleBtn — 저장된 음악 0곡이면 바를 열면서 v222BgmPickFiles() 를 바로 연다',
      'if(v222BgmCurrent()){ if(!v222BgmPlaying) v222BgmPlay(); }' in tog and 'v222BgmPickFiles();' in tog
      and tog.find('else{') < tog.find('v222BgmPickFiles();'))
pl = func_src(html, 'v222BgmPlay')
check('v222BgmPlay — play() 거부/예외를 v234BgmFailCall 로 넘김 (조용히 삼키지 않음) · audio error 리스너',
      'v234BgmFailCall(a, c, err)' in pl and 'v234BgmFailCall(a, c, e2)' in pl
      and "a.addEventListener('error', function(){ try{ v234BgmFailCall(a, v222BgmCurrent(), null); }" in html)
check('v234BgmPlayFailed — blob 실패 시 FileReader.readAsDataURL(data URL) 로 한 번 더 시도 → 그래도 실패하면 안내 토스트 · 선택 시 v234BgmSrcSafe(dataUrl||url) · 곡 수 토스트',
      'window.v234BgmPlayFailed = function(a, c, err){' in html and 'fr.readAsDataURL(c.file);' in html
      and 'c.dataUrl = d;' in html and "window.v234Toast(v234T('v234BgmFail'));" in html
      and 'function v234BgmSrcSafe(c){ return (c && (c.dataUrl || c.url)) || \'\'; }' in html
      and "v215T('v234BgmPick', '🎵 {n}곡을 불러왔어요')" in html)
check('v234BgmFail 문구 — 7개 국어 · MP3·M4A 안내', "v234BgmFail:{ko:" in html and 'MP3·M4A' in html and not any(HANGUL.search(re.search(r"v234BgmFail:\{[^}]*%s:'([^']*)'" % lg, html).group(1)) for lg in NONKO))

# ======================================================================
print('\n[⑦ 🚬 공항 흡연실 — 공항 공식 확인 구역만 (수완나품 BKK 중심)')
# ======================================================================
air = cut('  var V215_AIRPORTS = [', '\n  ];', html)
bkk = cut("name:'방콕 수완나품 BKK'", "name:'방콕 돈므앙 DMK'", air)
check('v307 BKK 정정 — 실내 흡연실 2019-02-03 폐쇄 · 2025-06 냉방 흡연실·2025-06-01 개장 문구 제거 · official 링크',
      '2019년 2월 3일부터 실내 흡연실 전면 폐쇄' in bkk and '2019' in bkk and '2025년 6월 1일' not in bkk
      and 'air-conditioned smoking rooms' not in bkk and "fl:'4F'" not in bkk and "fl:'2F'" not in bkk)
check('v307 BKK — 1층 공항 공식 야외 4곳(경찰서 앞·Magic Food Court·주차빌딩 Zone 2·3)만 · 7개 국어',
      "fl:'1F', zone:'land'" in bkk and 'Magic Food Court' in bkk and 'Zone 2' in bkk and 'Zone 3' in bkk
      and '공식 지정 야외 흡연구역 4곳' in bkk)
check('v307 BKK — 비공식·제보 정보(버거킹·B구역·SAT-1) 없음 · 출국심사 후(면세구역) 흡연실 없음 · official https',
      'Burger King' not in bkk and '버거킹' not in bkk and 'SAT-1' not in bkk and '제보' not in bkk
      and '출국심사 후(면세구역) 흡연실 없음' in bkk and "official:'https://suvarnabhumi.airportthai.co.th/service/facility/detail/822'" in bkk)
dmk = cut("name:'방콕 돈므앙 DMK'", "name:'푸켓 Phuket 국제선'", air)
check('DMK — 실내·보안검색 후 없음(전면 금연) · 보안검색 전 1F 실외 2곳(T1 주차장 사이 · T2 끝)만 · 불확실한 Door 8/Door 10/게이트 15 문구 제거',
      "zone:'none'" in dmk and '전면 금연' in dmk and '터미널 1과 주차빌딩 사이' in dmk and '터미널 2 끝 주차장 쪽' in dmk
      and 'Door 8' not in dmk and 'Door 10' not in dmk and '15번 게이트' not in dmk)
hkt = cut("name:'푸켓 Phuket 국제선'", "name:'치앙마이 Chiang Mai'", air)
check('HKT — 보안검색 전 터미널 바깥 실외만 · 실내/출국심사 후 없음 · 확인되지 않은 Door 1 세부 제거',
      '보안검색 전 터미널 바깥 지정 실외 구역만' in hkt and 'Door 1' not in hkt and 'noneAfter' in hkt)
cnx = cut("name:'치앙마이 Chiang Mai'", "name:'다낭 Da Nang 국제선'", air)
check('CNX — 1층 9번 출입구 밖 독립 흡연 부스만 · 2층 출발 홀 문구 제거',
      "fl:'1F', zone:'land', gates:'Exit 9'" in cnx and '2층 출발 홀' not in cnx and 'noneAfter' in cnx)
lax = cut("name:'LA 엘에이 LAX TBIT'", "name:'파리 Charles de Gaulle", air)
check('LAX — LAWA 공식 TBIT Smoking Mezzanine · 130번 게이트 푸드코트 쪽 표지 안내',
      "gates:'Smoking Mezzanine'" in lax and 'LAWA 공식 지정 구역' in lax and '130번 게이트' in lax)
check('확인 안 된 문구 정리 — PUS "안내도 있음" · KIX "베이프숍" · GMP "4층 서쪽 끝" · NRT "Ploom/glo 전용" 삭제',
      '안내도 있음' not in air and 'some visitors say opposite Gate 8' not in air and '베이프숍' not in air and 'vape shop' not in air
      and '4층 라운지 쪽 서쪽 끝' not in air and 'Ploom/glo 전용' not in air and '베이프숍 안에도' not in air)
air_ctx = quickjs.Context()
try:
    air_ctx.eval('var V224_VISA = [];' + cut('  var V227_SM = {', '\n  var V215_AIRPORTS = [', html) + air + '\n  ];')
    airports = json.loads(air_ctx.eval('JSON.stringify(V215_AIRPORTS)'))
except Exception as exc:
    airports = []
    print('  airports quickjs 실패:', str(exc)[:200])
badnote = []
for a in airports:
    for s in a.get('spots', []):
        for key in ('note', 'zt'):
            if s.get(key):
                for lg in LANGS:
                    v = (s.get(key) or {}).get(lg)
                    if not v or not str(v).strip() or (lg != 'ko' and HANGUL.search(str(v))):
                        badnote.append((a['code'], lg))
check('공항 흡연실 데이터 31곳 · 모든 note/zt 7개 국어 완비 · 비한국어 한글 0건', len(airports) == 31 and not badnote, str(badnote[:5]))

# ======================================================================
print('\n[⑧ 🎧 자동 대화 모드 · 수동 마이크 · 이어폰 모드 분리 (v234 긴급 복구)')
# ======================================================================
check('DeepgramSpeech — 일반(!s.earphone)은 노이즈 게이트 정상 동작(NOISE_GATE_ENABLED=true · softGateOn=NOISE_GATE_ENABLED && !s.earphone · 조용하면 0 PCM) · 이어폰만 실제 PCM',
      'private const val NOISE_GATE_ENABLED = true' in DG_KT and 'private const val NOISE_GATE_MARGIN_DB = 12.0' in DG_KT
      and 'val softGateOn = if (s.earphone) earGateCfg else NOISE_GATE_ENABLED' in DG_KT and 'if (!softGateOn) {' in DG_KT
      and 'val silence = ByteArray(bytes.size)' in DG_KT and 'for (st in streams) sendAudio(s, st, silence)' in DG_KT)
check('DeepgramSpeech — 완화 기준(EAR_VOICED_DB -54 · EAR_PEAK_MARGIN_DB 8 · dgHeard)은 s.earphone 에만 · 일반은 v231 이전 그대로(BT_GAIN 2.0 · strictSpeechOk)',
      'val earTuned = s.earphone' in DG_KT and 'private const val BT_GAIN = 2.0f' in DG_KT
      and 'val speechOk = strictSpeechOk || (s.earphone && dgHeard)' in DG_KT
      and 'val voicedDb = if (earTuned) EAR_VOICED_DB else VOICED_DB' in DG_KT)
check('DeepgramSpeech — 일반 자동 대화 말 끝 대기 최소 1,500ms (NORMAL_MIN_ENDPOINTING_MS = 1500L) · endpointingMs·로컬 침묵(silenceBreakMs) 모두 적용',
      'const val NORMAL_MIN_ENDPOINTING_MS = 1500L' in DG_KT
      and 's.silenceMs.coerceIn(NORMAL_MIN_ENDPOINTING_MS, MAX_ENDPOINTING_MS)' in DG_KT
      and 'val silenceBreakMs = if (s.earphone) endpointingMs\n            else if (s.keepMode) endpointingMs\n            else maxOf(s.silenceMs, NORMAL_MIN_ENDPOINTING_MS)' in DG_KT
      and 'if (speechFound && elapsedMs - lastVoicedMs >= silenceBreakMs) {' in DG_KT
      and 'if (dgQuietFor >= silenceBreakMs) break' in DG_KT)   # v254 말하는 도중 끊김 방지
check('DeepgramSpeech — 이어폰 endpointing 1.3~2.5초(기본 1.6초)는 그대로 · 이어폰 일반 대화에 영향 없음(자동 대화는 이어폰 모드에서 잠김)',
      'EARPHONE_MIN_ENDPOINTING_MS = 1300L' in DG_KT and 'EARPHONE_DEFAULT_ENDPOINTING_MS = 1600L' in DG_KT
      and 'earEndpointCfg.coerceIn(EAR_ENDPOINT_MIN_MS.toLong(), EAR_ENDPOINT_MAX_MS.toLong())' in DG_KT)
ds = func_src(html, 'dialogSilenceMs')
check('index dialogSilenceMs — 일반 자동 대화 모드 최소 1,500ms (V234_DIALOG_SILENCE_MIN_MS = 1500) · 이어폰 모드(v221EarOn)는 예전 값 그대로',
      'var V234_DIALOG_SILENCE_MIN_MS = 1500;' in html and 'Math.max(V234_DIALOG_SILENCE_MIN_MS, v)' in ds
      and "if(typeof v221EarOn !== 'undefined' && v221EarOn) return v;" in ds)
sync = func_src(html, 'v232SyncEarDialogLock')
check('v235 — v232SyncEarDialogLock 은 이제 잠그지 않는다: disabled=false · pointerEvents="" · opacity="" (이어폰 모드에서도 자동 대화 버튼을 누를 수 있다)',
      "b.style.pointerEvents = '';" in sync and 'b.disabled = false' in sync and 'b.disabled = ear' not in sync)
es = func_src(html, 'v221EarStop')
check('v221EarStop — 이어폰을 끄면 자동 대화 버튼 잠금 해제 호출 + 일반 모드 대기값(700ms)으로 복귀',
      'v232SyncEarDialogLock();' in es and 'AND.setSilenceMs(typeof GATHER_MS' in es)
# quickjs: dialogSilenceMs
dwait = func_src(html, 'dialogWaitMs')
qds = r'''var window = globalThis; var GATHER_MS = 700, GATHER_MS_2 = 700, listenLang = 'ko', v221EarOn = false;
function getDialogPair(){ return ['ko','en']; }
''' + dwait + '\nvar V234_DIALOG_SILENCE_MIN_MS = 1500;\n' + ds + r'''
var normal = dialogSilenceMs();
v221EarOn = true; listenLang = 'en';
var ear = dialogSilenceMs();
JSON.stringify({ normal:normal, ear:ear });
'''
try:
    esprima.parseScript(qds)
    qd = json.loads(quickjs.Context().eval(qds))
except Exception as exc:
    qd = {}
    print('  quickjs dialogSilenceMs 실패:', str(exc)[:200])
check('quickjs: dialogSilenceMs — 일반 자동 대화 1500ms · 이어폰 모드 700ms (서로 분리)',
      qd.get('normal') == 1500 and qd.get('ear') == 700, str(qd))
check('수동 마이크 hold-to-talk 영향 없음 — 수동·자동은 GATHER_MS(700) / 손 누르는 중 HOLD_SILENCE_MS(12000) 그대로 (v235: 🔒 켜놓기만 1.6초)',
      "var holdSilMs = isLocked ? lockWaitMs(w) : ((w === 'tgt') ? GATHER_MS_2 : GATHER_MS);" in sl and 'if(!isLocked && pointerHolding) holdSilMs = HOLD_SILENCE_MS;' in sl)

print('\n' + '=' * 74)
print('%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패 목록:')
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('v234 모든 검사 통과 ✅')
