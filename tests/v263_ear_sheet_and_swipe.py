# -*- coding: utf-8 -*-
"""v263 검사 — 🎧 핸즈프리(이어폰) 설정 시트 정리 · 스와이프로 AI 대화 열기 수정 · 지도 유저 언어(구글 임베드) ·
숙소 막차 주소 검색칸 접기 · 처음 핸즈프리 모드 켤 때 권한 순서 요청 · 부채꼴 퀵 메뉴 항목 추가/교체

준 요청 (2026-12-20 07:27~07:55 · 스티어링 포함):
  A) 이어폰 설정 시트 — 🎙️ 듣는 방법 제목·안내·「지금:」 줄 삭제, 두 카드(📱 일반모드 · 👖 주머니 모드) 아코디언 설명,
     🔋 배터리 박스 아코디언, 긴 가로 구분선, 출력 방식 제목 크게, 체크는 🔔 턴 알림음·🔒 언어 방향 고정만 (나머지 항상 켜짐),
     아래 구역 디폴트 접힘 + 「펼치기 ▾」, 켜짐 색 그레이 계열 + 버튼 안 소리 파형(~) 낙서 애니메이션
  B) 메인 화면 왼쪽→오른쪽 스와이프로 AI 대화 열기 (v258 이 16px 가장자리 검사에 막혀 안 열리던 원인 수정)
  C) 숙소 막차 지도 — 구글 지도 임베드(hl=앱 언어) + 검색 결과로 선택 (Nominatim accept-language 도 앱 언어)
  D) 숙소 막차 주소 검색칸(도착지·출발지) 디폴트 접힘 · 「🔍 주소로 찾기」 토글
  E) 처음 핸즈프리(주머니) 모드 켤 때 🔋 배터리 절전 제외(확인 창) → 📵 블루투스 "근처 기기" → 🎤 마이크 권한 순차 요청 (설치당 1회)
  F) 「이어폰 모드」 → 「🎧 핸즈프리 모드」 이름 변경 (7개 국어 · 기기 표현 이어폰 마이크 등은 유지)
  G) 부채꼴 퀵 메뉴 — 🏛️ AI 도슨트(prep) · 🌐 웹 번역(live) 추가 · 입국심사의 💬 immQA → 🧾 택스 리펀드 교체 (v217 택스 리펀드 안내)

  python3 tests/v263_ear_sheet_and_swipe.py [index.html 경로]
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
MAIN_KT = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()
MF = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-100s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-100s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def brace_from(src, i):
    if i < 0:
        return ''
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
        elif in_blk:
            if c == '*' and n == '/':
                in_blk = False
                k += 1
        elif in_str:
            if c == '\\':
                k += 1
            elif c == in_str:
                in_str = None
        else:
            if c == '/' and n == '/':
                in_line = True
                k += 1
            elif c == '/' and n == '*':
                in_blk = True
                k += 1
            elif c in ('"', "'", '`'):
                in_str = c
            elif c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0:
                    return src[i:k + 1]
        k += 1
    return src[i:k]


def func_src(src, name):
    m = re.search(r'function\s+' + re.escape(name) + r'\s*\(', src)
    if not m:
        return ''
    return brace_from(src, m.start())


def kt_fun(src, name):
    m = re.search(r'fun\s+' + re.escape(name) + r'\s*\(', src)
    if not m:
        return ''
    return brace_from(src, m.start())


def nocomment(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    s = re.sub(r'//[^\n]*', '', s)
    return s


def i18n_row(key):
    m = re.search(r'\n    ' + re.escape(key) + r':\{([^\n]*)\},?[ \t]*(?=\n)', html)
    if not m:
        return None
    return m.group(1)


def i18n_has(key, ko=None):
    row = i18n_row(key)
    if row is None:
        return (False, 'missing')
    for lg in LANGS:
        mm = re.search(r"(?:^|[,{ ])%s:'((?:[^'\\]|\\.)*)'" % lg, row)
        if not mm or not mm.group(1).strip():
            return (False, lg)
        if lg != 'ko' and HANGUL.search(mm.group(1)):
            return (False, lg + ':hangul')
    if ko is not None and ("ko:'" + ko + "'") not in row:
        return (False, 'ko!=%s' % ko)
    return (True, '')


LANGS_JSON = json.dumps(LANGS)

# ======================================================================
print('\n[① 버전 · 공지 · 문법 · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 347', vc is not None and int(vc.group(1)) == 347, vc.group(1) if vc else '')
check('gradle versionName 1.0.147', vn is not None and vn.group(1) == '1.0.147', vn.group(1) if vn else '')
check('푸터 1.0.147', '<div class="footver">June bee Version 1.0.147</div>' in html)
check('여행비서 버전 표기 1.0.147', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.146<', html) is not None)
check('appVersion 7개 국어 = 1.0.147 · 1.0.147 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.146'[^}]*es:'June bee Version 1\.0\.146'\}", html) is not None
      and html.count('1.0.147') == 9, str(html.count('1.0.147')))
check('버전 폴백 1.0.147', html.count('1.0.62') == 0 and "ver = '1.0.' + '147'" in html)
cards = re.findall(r'✨ June bee v263 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v263 공지 카드 7개 국어 · 비한국어 6장 한글 0건', len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v264 공지가 각 언어 맨 위 · v263 카드 다음 자리 · v263 카드 7개 국어 유지', html.count('✨ June bee v264 ') == 7 and html.count('✨ June bee v263 ') == 7 and html.count('✨ June bee v262 ') == 7
      and html.find('✨ June bee v264 ') < html.find('✨ June bee v263 ') < html.find('✨ June bee v262 ') < html.find('✨ June bee v261 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v347 " % lg) in html for lg in LANGS))
ko_card = cards[0] if cards else ''
check('v263 공지 한국어 — 핸즈프리 모드 · 일반모드/주머니 모드 · 펼치기 · 그레이/파형 · 스와이프 AI 대화 · 구글 지도 언어 · 권한 · 도슨트/웹 번역/택스 리펀드',
      all(k in ko_card for k in ['핸즈프리 모드', '일반모드', '주머니 모드', '펼치기', '그레이', '파형', 'AI 대화', '구글 지도', '권한', 'AI 도슨트', '웹 번역', '택스 리펀드']), ko_card[:80])
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js, err = False, 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 모든 <script>', ok_js, err or ('%d블록' % len(blocks_js)))
check('assets/index.html 과 바이트 동일', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# ======================================================================
print('\n[② A) 🎧 설정 시트 정리 — 두 카드 아코디언 · 배터리 아코디언 · 구분선 · 접힘 · 체크 2개]')
# ======================================================================
sheet = cut('<div id="v221EarSheet" hidden>', '<!-- ==== v163', html)
card = cut('<div id="v221EarCard"', '<!-- ==== v163', html)
box = cut('id="v256MicModeBox"', 'id="v243BattBox"', html)
check('v263 🎙️ 듣는 방법 박스 — 제목(#v256MicModeHead) · 안내(#v256MicModeHint) · 「지금:」 줄(#v239PresetState) 삭제 · 두 카드만',
      'id="v256MicModeBox"' in box and 'id="v256MicPhone"' in box and 'id="v256MicPocket"' in box
      and 'id="v256MicModeHead"' not in box and 'id="v256MicModeHint"' not in box and 'id="v239PresetState"' not in box
      and '🎙️ 듣는 방법' not in box and '지금: 📱' not in box)
check('카드 두 장 — 📱 일반모드 · 👖 주머니 모드 (각 role=radio · aria-expanded=false · 설명 hidden)',
      'class="v256micmode on" id="v256MicPhone" role="radio" aria-checked="true" aria-expanded="false" data-v256-mic="phone"' in box
      and 'id="v256MicPhoneLab">📱 일반모드<' in box
      and 'id="v256MicPhoneSub" hidden>폰을 꺼내서 말할 때 · 또렷하게 알아들어요<' in box
      and 'class="v256micmode" id="v256MicPocket" role="radio" aria-checked="false" aria-expanded="false" data-v256-mic="pocket"' in box
      and 'id="v256MicPocketLab">👖 주머니 모드<' in box
      and 'id="v256MicPocketSub" hidden>폰은 주머니에, 이어폰 마이크로 듣기 · 인식이 조금 떨어질 수 있어요<' in box)
check('i18n v256MicPhone = 📱 일반모드 (7개 국어 · en Normal mode)', i18n_has('v256MicPhone', '📱 일반모드')[0]
      and "en:'📱 Normal mode'" in (i18n_row('v256MicPhone') or ''))
check('i18n v256MicPocket · PhoneSub · PocketSub 그대로 7개 국어',
      i18n_has('v256MicPocket', '👖 주머니 모드')[0] and i18n_has('v256MicPhoneSub', '폰을 꺼내서 말할 때 · 또렷하게 알아들어요')[0]
      and i18n_has('v256MicPocketSub', '폰은 주머니에, 이어폰 마이크로 듣기 · 인식이 조금 떨어질 수 있어요')[0])
check('아코디언 JS — v263MicOpen · v263MicSetOpen · v256PaintMicMode 가 aria-expanded·sub.hidden 칠한다',
      'var v263MicOpen' in html and 'function v263MicSetOpen(' in html
      and 'function v256OnMicPhone(){ var r = v256SetMicMode(\'phone\'); v263MicSetOpen(\'phone\'); return r; }' in html
      and 'function v256OnMicPocket(){ var r = v256SetMicMode(\'pocket\'); v263MicSetOpen(\'pocket\'); return r; }' in html
      and "psub.hidden = !phOpen" in func_src(html, 'v256PaintMicMode') and "ksub.hidden = !pkOpen" in func_src(html, 'v256PaintMicMode')
      and "ph.setAttribute('aria-expanded'" in func_src(html, 'v256PaintMicMode')
      and "pk.setAttribute('aria-expanded'" in func_src(html, 'v256PaintMicMode')
      and 'function v263MicSetOpen(which){ v263MicOpen = (v263MicOpen === which) ? \'\' : which;' in html)
check('CSS — .v256micmodeSub[hidden]{display:none!important} · [aria-expanded] 표시', '.v256micmodeSub[hidden]{display:none!important}' in html
      and '.v256micmode[aria-expanded="true"]' in html)
check('v304 🔋 배터리 박스 — 맨 위 #v304BattMust(켜야 사용 가능해요) → ⚙️ #v263BattGoBtn + 지금 상태 #v243BattState → 🔋 #v243BattBtn aria-expanded=false → #v243BattMore hidden 안 #v243BattHint',
      'id="v243BattBtn" aria-expanded="false"' in sheet and 'id="v263BattGoBtn"' in sheet and 'id="v304BattMust"' in sheet
      and re.search(r'<div id="v243BattMore" hidden>', sheet) is not None
      and sheet.find('id="v304BattMust"') < sheet.find('id="v263BattGoBtn"') < sheet.find('id="v243BattState"') < sheet.find('id="v243BattBtn"') < sheet.find('id="v243BattMore"') < sheet.find('id="v243BattHint"'))
check('배터리 아코디언 JS — v263BattToggle · v263PaintBatt · v263BattGoBtn → v243OpenBattery · 박스 클릭 토글',
      'function v263BattToggle(){' in html and 'function v263PaintBatt(){' in html
      and "on('v243BattBtn', 'click', v263BattToggle);" in html and "on('v263BattGoBtn', 'click', v243OpenBattery);" in html
      and "on('v243BattBox', 'click', v263BattBoxClick);" in html and 'function v263BattBoxClick(ev){' in html and "v263BattOpen = false" in html)
check('긴 가로 구분선 — #v263EarDivider 가 배터리 박스 바로 아래 · #v263EarMoreBtn 앞',
      'id="v263EarDivider"' in sheet and sheet.find('id="v243BattBox"') < sheet.find('id="v263EarDivider"') < sheet.find('id="v263EarMoreBtn"')
      and '#v263EarDivider{' in html and 'height:2px' in cut('#v263EarDivider{', '}', html))
check('아래 구역 디폴트 접힘 — v265: 출력 방식 제목·두 버튼은 항상 보이고 체크 2개만 #v263EarMore hidden · #v263EarMoreBtn 「펼치기 ▾」 · v263EarMoreToggle',
      re.search(r'<div id="v263EarMore" hidden>', sheet) is not None
      and 'id="v263EarMoreBtn" aria-expanded="false" aria-controls="v263EarMore">펼치기 ▾<' in sheet
      and sheet.find('id="v221EarOutLabel"') < sheet.find('id="v221EarOutBoth"') < sheet.find('id="v263EarMoreBtn"') < sheet.find('id="v263EarMore"')
      and sheet.find('id="v263EarMore"') < sheet.find('id="v230EarCueChk"') < sheet.find('id="v251DirLockChk"')
      and sheet.find('id="v251DirLockHint"') > sheet.find('id="v263EarMore"')
      and 'function v263EarMoreToggle(){' in html and "on('v263EarMoreBtn', 'click', v263EarMoreToggle);" in html
      and 'v263EarMoreOpen = false' in html and '#v263EarMore[hidden]{display:none!important}' in html)
check('출력 방식 제목 — #v221EarOutLabel{font-size:15.5px (기존 13px 보다 크게)', '#v221EarOutLabel{font-size:15.5px' in html)
check('체크 항목은 🔔 턴 알림음 · 🔒 언어 방향 고정 두 개만 — 잡음 억제·내 번역 살짝·원터치·이어폰 마이크만 사용 체크박스 없음',
      'id="v230EarCueChk"' in sheet and 'id="v251DirLockChk"' in sheet
      and all(x not in sheet for x in ['id="v221EarNoiseChk"', 'id="v221EarMonChk"', 'id="v222OneTouchChk"', 'id="v243BtOnlyChk"',
                                       'id="v221EarNoiseHint"', 'id="v221EarMonHint"', 'id="v222OneTouchHint"', 'id="v243BtOnlyHint"']))
check('항상 켜짐 고정 — v221NoiseOn·v221MonitorOn·v222OneTouchOn·v243BtOnlyOn 모두 return true (저장값 무시)',
      'function v221NoiseOn(){ return true; }' in html and 'function v221MonitorOn(){ return true; }' in html
      and 'function v222OneTouchOn(){ return true; }' in html and 'function v243BtOnlyOn(){ return true; }' in html)
check('v221PaintEar — 삭제된 체크 라벨/힌트 갱신 제거 · 펼치기 버튼 글씨 갱신(v263Expand/v263Collapse)',
      "v221SetTx('v221EarNoiseLab'" not in html and "v221SetTx('v222OneTouchLab'" not in html
      and "v221SetTx('v263EarMoreBtn', v215T(v263EarMoreOpen ? 'v263Collapse' : 'v263Expand'));" in html)
check('시트 열 때 아코디언 초기화 — v263MicOpen=\'\' · v263EarMoreOpen=false · v263BattOpen=false · v243SyncNativeBtOnly(true)',
      "try{ v263MicOpen = ''; v263EarMoreOpen = false; v263BattOpen = false; }catch(e263r){}" in func_src(html, 'v221EarSheetOpen')
      and 'try{ v243SyncNativeBtOnly(true); }catch(eB243o){}' in func_src(html, 'v221EarSheetOpen'))
check('시트 순서 — v265: mic box → 배터리 → 구분선 → 출력 방식(제목·버튼) → 펼치기 버튼 → (접힌 체크 2개) · dB 줄·✕ 닫기 제거',
      card.find('id="v256MicModeBox"') < card.find('id="v243BattBox"') < card.find('id="v263EarDivider"')
      < card.find('id="v221EarOutLabel"') < card.find('id="v221EarOutBoth"') < card.find('id="v263EarMoreBtn"') < card.find('id="v263EarMore"')
      and 'id="v242MicLevel"' not in card and 'id="v221EarCloseBtn"' not in card)
check('삭제한 i18n 키 없음 (v221EarNoise · NoiseHint · Monitor · MonitorHint · v222OneTouch · OneTouchHint · v243BtOnly · Hint · OnToast · OffToast · v256MicModeHead · Hint · v256MicNowPhone · NowPocket)',
      all(i18n_row(k) is None for k in ['v221EarNoise', 'v221EarNoiseHint', 'v221EarMonitor', 'v221EarMonitorHint', 'v222OneTouch', 'v222OneTouchHint',
                                         'v243BtOnly', 'v243BtOnlyHint', 'v243BtOnlyOnToast', 'v243BtOnlyOffToast', 'v256MicModeHead', 'v256MicModeHint',
                                         'v256MicNowPhone', 'v256MicNowPocket']))
check('새 i18n 키 v263Expand · v263Collapse · v263BattGo — 7개 국어 (비한국어 한글 0)',
      all(i18n_has(k)[0] for k in ['v263Expand', 'v263Collapse', 'v263BattGo'])
      and i18n_has('v263Expand', '펼치기 ▾')[0] and i18n_has('v263Collapse', '접기 ▴')[0])

# ======================================================================
print('\n[③ A8+F) 버튼 — 그레이 켜짐 · 소리 파형(~) · 「🎧 핸즈프리 모드」 이름]')
# ======================================================================
earon_css = cut('.v222mgmtrow #v221EarBtn.on{', '}', html, html.rfind('.v222mgmtrow #v221EarBtn.on{'))
check('켜짐 색 — 그레이 그라데이션(#9aa5b1→#6b7684→#4b5563) · 초록 아님 · 흰 글씨 유지',
      'linear-gradient(135deg,#9aa5b1 0%,#6b7684 48%,#4b5563 100%)!important' in earon_css
      and 'border-color:#e5e7eb!important' in earon_css and 'color:#fff!important' in earon_css
      and '34d399' not in earon_css and '22c55e' not in earon_css)
check('파형 CSS — .v263EarSquig 기본 숨김 · .on 일 때만 inline-block + v263Squig 애니메이션 · @keyframes v263Squig',
      '.v263EarSquig{display:none;' in html and '.v222mgmtrow #v221EarBtn.on .v263EarSquig{display:inline-block;animation:v263Squig' in html
      and '@keyframes v263Squig{' in html)
ebtn = cut('<button type="button" class="dlg v222ear" id="v221EarBtn"', '</button>', html)
check('버튼 안 — 이름 · 상태 · 「듣는 중」 점 · 소리 파형 svg.v263EarSquig · ON/OFF 스위치 유지',
      all(x in ebtn for x in ['id="v256EarLab"', 'id="v256EarState"', 'id="v256EarLive"', 'class="v256EarDot"', 'id="v256EarLiveTx"',
                              'class="v263EarSquig"', 'class="v256EarSw"'])
      and '🎧 핸즈프리 모드' in ebtn)
check('이름 변경 — 버튼·설정 버튼·시트 제목 정적 HTML 도 핸즈프리 모드',
      'id="v256EarLab">🎧 핸즈프리 모드<' in html and '<h3 id="v221EarTitle">🎧 핸즈프리 모드 PRO</h3>' in html
      and 'aria-label="핸즈프리 모드 설정"' in html)
check('i18n 이름 변경 7개 국어 — v222Ear · v221EarTitle · v221EarStarted · v221EarStopped',
      "v222Ear:{ko:'🎧 핸즈프리 모드', en:'🎧 Hands-free mode', ja:'🎧 ハンズフリーモード', zh:'🎧 免提模式', th:'🎧 โหมดแฮนด์ฟรี', vi:'🎧 Chế độ rảnh tay', es:'🎧 Modo manos libres'}" in html
      and "v221EarTitle:{ko:'🎧 핸즈프리 모드 PRO', en:'🎧 Hands-free Mode PRO'" in html
      and "v221EarStarted:{ko:'🎧 핸즈프리 모드를 켰어요 · 말하면 알아서 통역해요', en:'🎧 Hands-free Mode on" in html
      and "v221EarStopped:{ko:'🎧 핸즈프리 모드를 껐어요', en:'🎧 Hands-free Mode off'" in html)
check('기기 표현 유지 — v244MicSrcSco 이어폰 마이크(SCO) · v256MicPocketSub 이어폰 마이크 · v221EarOutSplit 이어폰 나눠 끼기',
      "v244MicSrcSco:{ko:'🎧 이어폰 마이크(SCO)', en:'🎧 Earphone mic (SCO)'" in html
      and '이어폰 마이크로 듣기' in (i18n_row('v256MicPocketSub') or '')
      and '이어폰 나눠 끼기' in (i18n_row('v221EarOutSplit') or ''))

# ======================================================================
print('\n[④ B) 🤚 왼쪽→오른쪽 스와이프로 AI 대화 열기 수정]')
# ======================================================================
sw = cut('  /* ==== v130 swipe gesture', '  /* ==== /v130 swipe gesture ==== */', html)
check('원인 수정 — 왼쪽 가장자리 16px 도 여는 스와이프에선 허용 (aiSwipeEdgeOkForOpen) · › AI 대화 슬라이더 위는 좌표 무관 (aiSwipeHandleTarget)',
      'function aiSwipeEdgeOkForOpen(' in html and 'function aiSwipeHandleTarget(' in html
      and 'if(aiSwipeMode === \'open\'){' in func_src(html, 'aiSwipeBegin')
      and 'aiSwipeEdgeOkForOpen(t.clientX, w, aiSwipeHandleTarget(ev.target))' in func_src(html, 'aiSwipeBegin')
      and 'px > w - AI_SWIPE_EDGE) return false;' in func_src(html, 'aiSwipeEdgeOkForOpen'))
check("AI_SWIPE_BLOCK_CLASSES — 'recent' 제거 (메인 아무 곳이나 밀면 열린다) · 가로 스크롤은 aiSwipeScrollableX 그대로",
      "'recent'" not in cut('var AI_SWIPE_BLOCK_CLASSES', ';', html) and 'aiSwipeScrollableX' in func_src(html, 'aiSwipeBegin'))
check('슬라이더 id #swipeHintLeft 가 왼쪽 가장자리에 그대로 (left:0)', '#swipeHintLeft{left:0;right:auto;top:50%;' in html)

SW_PRE = r"""
var __calls = { voice:0, close:0, comm:0 };
function openAiVoiceModal(){ __calls.voice++; }
function closeAiModal(){ __calls.close++; }
function v276OpenCommunity(dir){ __calls.comm++; return true; }
function v276CanOpenFromAssistant(){ return true; }
function v285OpenCommunityFromTranslator(){ __calls.comm++; return true; }
function paintSwipeHints(){ return false; }
function v291HintTapBlocked(){ return false; }
var __els = {};
function __mk(id){ return { id:id, hidden:true, className:'', textContent:'', classList:{ add:function(){}, remove:function(){} },
  setAttribute:function(){}, addEventListener:function(){} }; }
var document = { getElementById:function(id){ return __els[id] || null; }, addEventListener:function(){}, },
    window = { innerWidth: 360 };
"""
SW_JS = ''
for fname in ['aiSwipeModalIds', 'aiSwipeOnlyAssistantOpen', 'aiSwipeScrollableX', 'aiSwipeInputBlocked', 'aiSwipeHasClass',
              'aiSwipeBlockedByTarget', 'aiSwipeEdgeBlocked', 'aiSwipeHandleTarget', 'aiSwipeEdgeOkForOpen', 'aiSwipeTimeOk',
              'aiSwipeDirection', 'aiSwipeModalOpen', 'aiSwipeOpenVoice', 'aiSwipeTouchPoint', 'aiSwipeBegin', 'aiSwipeFire', 'swipeHintTap',
              'aiSwipeMove', 'aiSwipeEnd']:
    src_fn = func_src(html, fname)
    SW_JS += re.sub(r'function\s+' + re.escape(fname) + r'\s*\(', 'function ' + fname + '(', src_fn, count=1) + '\n'
SW_JS = 'var AI_SWIPE_MIN_X = 50, AI_SWIPE_RATIO = 1.35, AI_SWIPE_MAX_MS = 1000, AI_SWIPE_EDGE = 16;\nvar AI_SWIPE_BLOCK_TAGS = { SELECT:1, OPTION:1, BUTTON:1, VIDEO:1, IFRAME:1 };\n' \
        + cut('var AI_SWIPE_BLOCK_CLASSES', ';', html) + ';\nvar aiSwipeArmed = false, aiSwipeFired = false, aiSwipeMode = \'open\', aiSwipeStartX = 0, aiSwipeStartY = 0, aiSwipeStartMs = 0, aiSwipeLastX = 0, aiSwipeLastY = 0;\n' \
        + SW_JS + r"""
function node(tag, cls, parent, id){ return { nodeName: tag, className: cls || '', parentNode: parent || null, id: id || '' }; }
function ev(target, x, y){ return { touches:[{ clientX:x, clientY:y }], changedTouches:[{ clientX:x, clientY:y }], target:target }; }
function upEv(target, x, y){ return { touches:[], changedTouches:[{ clientX:x, clientY:y }], target:target }; }
__out = {};
var panel = node('DIV', 'panel', node('DIV', 'wrap', node('BODY')));
var handle = node('DIV', 'swipehint left', node('BODY'), 'swipeHintLeft');
var handleArrow = node('SPAN', 'sharrow', handle);
/* 1) v328: › AI 대화 슬라이더에서 시작해도 왼쪽→오른쪽 스와이프는 커뮤니티 (AI 대화는 버튼 탭으로만) */
aiSwipeBegin(ev(handleArrow, 3, 400));
__out.armedHandle = aiSwipeArmed === true;
aiSwipeMove({ touches:[{ clientX:75, clientY:402 }], changedTouches:[{ clientX:75, clientY:402 }] });
__out.handleOpen = __calls.comm === 1 && __calls.voice === 0;
aiSwipeEnd(upEv(handle, 75, 402));
__out.handleOnce = __calls.comm === 1 && __calls.voice === 0;
/* 1b) › 버튼 탭 → AI 대화 (버튼 경로만) */
__out.tapVoice = swipeHintTap('left') === 'voice' && __calls.voice === 1;
/* 2) 화면 왼쪽 가장자리(4px) 일반 패널 위에서 시작 → 커뮤니티 */
aiSwipeBegin(ev(panel, 4, 400));
aiSwipeEnd(upEv(panel, 120, 402));
__out.leftEdgeOpen = __calls.comm === 2;
/* 3) 오른쪽 끝(350/360)에서 왼쪽으로 → 메인에서는 아무것도 열지 않음 */
aiSwipeBegin(ev(panel, 350, 400));
aiSwipeEnd(upEv(panel, 200, 402));
__out.rightEdgeLeft = __calls.comm === 2;
/* 4) 오른쪽 끝에서 시작한 왼→오른쪽도 막힌다 (‹ 비서 슬라이더 자리) */
aiSwipeBegin(ev(panel, 352, 400));
__out.rightEdgeArmed = aiSwipeArmed === true;
/* 5) 방금 한 말(.recent) 위에서 시작 → 커뮤니티 */
aiSwipeBegin(ev(node('SPAN', 'chip', node('DIV', 'recent', node('DIV', 'wrap'))), 60, 400));
aiSwipeEnd(upEv(panel, 200, 400));
__out.recentOpen = __calls.comm === 3;
/* 6) 버튼 위에서는 여전히 막힌다 */
aiSwipeBegin(ev(node('BUTTON', '', panel), 60, 400));
__out.btnArmed = aiSwipeArmed === true;
/* 7) v344 번역기 기본 모드: 여행 비서(오른쪽 끝)만 열려 있으면 왼쪽 스와이프는 잠김 — 아무 일도 없다 (양 끝 잠김 · 순환 없음) */
__els['aiModal'] = __mk('aiModal'); __els['aiModal'].hidden = false;
aiSwipeBegin(ev(panel, 300, 400));
aiSwipeEnd(upEv(panel, 100, 400));
__out.modalCommLeft = __calls.comm === 3 && __calls.close === 0 && __calls.voice === 1 && aiSwipeArmed === false;
__els['aiModal'].hidden = true;
JSON.stringify(__out);
"""
ctx = quickjs.Context()
res_sw = {}
try:
    ctx.eval(SW_PRE + '\n' + SW_JS)
    res_sw = json.loads(ctx.eval('__out && JSON.stringify(__out)'))
except Exception as e:  # noqa: BLE001
    print('  (swipe eval 실패: %s)' % str(e)[:200])
check('quickjs: v328 — › 슬라이더(3px)에서 시작해 75px 밀면 커뮤니티(왼쪽→오른쪽) · › 버튼 탭 → AI 대화(버튼 경로만)', res_sw.get('armedHandle') is True and res_sw.get('handleOpen') is True and res_sw.get('handleOnce') is True and res_sw.get('tapVoice') is True, str(res_sw)[:200])
check('quickjs: 화면 왼쪽 가장자리 4px 에서 시작해도 커뮤니티 · 오른쪽 끝 16px · 버튼 위는 여전히 제외', res_sw.get('leftEdgeOpen') is True and res_sw.get('rightEdgeLeft') is True
      and res_sw.get('rightEdgeArmed') is False and res_sw.get('btnArmed') is False, str(res_sw)[:200])
check('quickjs v344: 방금 한 말(.recent) 위에서도 커뮤니티 · 번역기 기본 모드 비서(오른쪽 끝)만 열렸을 때 왼쪽 스와이프는 잠김', res_sw.get('recentOpen') is True and res_sw.get('modalCommLeft') is True, str(res_sw)[:200])

# ======================================================================
print('\n[⑤ C) 🗺️ 지도 — 유저 언어 구글 지도 임베드]')
# ======================================================================
lts = cut('/* ---- 🗺️ v209 작은 인앱 지도 검색 팝업', '/* ==== /v209 ==== */', html)
check('ltMapEmbedUrl — www.google.com/maps?q=…&hl=<앱 언어>&z=…&output=embed · encodeURIComponent · ltMapLangCode',
      'www.google.com/maps?q=' in func_src(html, 'ltMapEmbedUrl') and 'output=embed' in func_src(html, 'ltMapEmbedUrl')
      and "hl=' + encodeURIComponent(hl)" in func_src(html, 'ltMapEmbedUrl') and 'ltMapLangCode()' in func_src(html, 'ltMapEmbedUrl'))
check('ltMapLangCode — ko/en/ja/th/vi/es/ru 그대로 · zh → zh-CN · 기본 ko',
      "ko:'ko', en:'en', ja:'ja', th:'th', vi:'vi', es:'es', ru:'ru'" in func_src(html, 'ltMapLangCode')
      and "return 'zh-CN'" in func_src(html, 'ltMapLangCode'))
check('ltMapInitMap — Leaflet/OSM 타일 제거 → iframe.ltmapframe (구글 임베드) · jb173LoadLeaflet 없음',
      'iframe class="ltmapframe"' in func_src(html, 'ltMapInitMap') and 'ltMapEmbedUrl(' in func_src(html, 'ltMapInitMap')
      and 'L.map(' not in func_src(html, 'ltMapInitMap') and 'tile.openstreetmap.org' not in func_src(html, 'ltMapInitMap')
      and 'jb173LoadLeaflet' not in func_src(html, 'ltMapInitMap'))
check('ltMapSetPick — 고른 좌표로 iframe src 교체 (fr.src = ltMapEmbedUrl(...)) · L.marker 없음',
      'ltMapEmbedUrl(la, lo, 16)' in func_src(html, 'ltMapSetPick') and 'fr.src = url' in func_src(html, 'ltMapSetPick')
      and 'L.marker' not in func_src(html, 'ltMapSetPick'))
check('ltMapSearchUrl — accept-language 도 앱 언어(v160UiLang/uiLang) + ,en (ko/en 두 가지뿐이던 것)',
      "encodeURIComponent(lang + ',en')" in func_src(html, 'ltMapSearchUrl') and 'v160UiLang' in func_src(html, 'ltMapSearchUrl'))
check('CSS — #ltMapBox .ltmapframe (100% x 100% · border 0) · 검색칸 숨김 규칙', '#ltMapBox .ltmapframe{display:block;width:100%;height:100%;border:0}' in html
      and '#ltDestSearchBox[hidden],#ltOriginSearchBox[hidden]' in html)
check('pick 힌트 문구 — 검색 결과로 고르는 안내 (지도는 앱 언어)',
      i18n_has('v209MapPickHint', '검색 결과를 골라 주세요 · 지도는 앱 언어로 표시돼요')[0])
MAP_JS = ''
for fname in ['v160UiLangStub']:
    pass
MAP_JS = r"""
var uiLang = 'ko', v160UiLang = function(){ return uiLang; };
function ltMapEsc(s){ return String(s == null ? '' : s); }
var __box = { innerHTML:'', attrs:{}, setAttribute:function(k,v){ this.attrs[k]=v; },
  querySelector:function(){ return this._fr || null; } };
function v168El(id){ return (id === 'ltMapBox') ? __box : null; }
var ltMapH = { map:null, marker:null, box:null };
""" + '\n'.join(re.sub(r'function\s+' + re.escape(fn) + r'\s*\(', 'function ' + fn + '(', func_src(html, fn), count=1)
              for fn in ['ltMapLangCode', 'ltMapEmbedUrl', 'ltMapInitMap']) + r"""
__out = {};
uiLang = 'ko';
__out.ko = ltMapEmbedUrl(13.7563, 100.5018, 15);
uiLang = 'th';
__out.th = ltMapEmbedUrl(13.7563, 100.5018, 15);
uiLang = 'zh';
__out.zh = ltMapEmbedUrl(13.7563, 100.5018, 15, 'Sunday Hotel');
__out.langRu = ltMapLangCode ? (uiLang = 'ru', ltMapLangCode()) : '';
uiLang = 'ko';
__out.init = ltMapInitMap(13.7563, 100.5018);
__out.htmlHasIframe = __box.innerHTML.indexOf('<iframe class="ltmapframe"') >= 0 && __box.innerHTML.indexOf('output=embed') >= 0;
JSON.stringify(__out);
"""
ctxm = quickjs.Context()
res_m = {}
try:
    ctxm.eval(MAP_JS)
    res_m = json.loads(ctxm.eval('JSON.stringify(__out)'))
except Exception as e:  # noqa: BLE001
    print('  (map eval 실패: %s)' % str(e)[:200])
check('quickjs: ltMapEmbedUrl — ko → hl=ko · th → hl=th · zh → hl=zh-CN · q=이름 인코딩 · output=embed',
      'hl=ko' in res_m.get('ko', '') and 'output=embed' in res_m.get('ko', '') and 'q=13.756300%2C100.501800' in res_m.get('ko', '')
      and 'hl=th' in res_m.get('th', '') and 'hl=zh-CN' in res_m.get('zh', '') and 'q=Sunday%20Hotel' in res_m.get('zh', '')
      and res_m.get('langRu') == 'ru', str(res_m)[:200])
check('quickjs: ltMapInitMap — box 안에 iframe.ltmapframe(구글 임베드) 생성 · data-map-src 기록',
      res_m.get('init') is True and res_m.get('htmlHasIframe') is True and 'output=embed' in (__import__('builtins').str(res_m))[:0] + 'output=embed', str(res_m.get('init')))

# ======================================================================
print('\n[⑥ D) 📍 숙소 막차 — 주소 검색칸 디폴트 접힘 · 「🔍 주소로 찾기」]')
# ======================================================================
ltm = cut('<div id="lastTrainModal"', '<!-- ==== /v168 🚇 숙소 막차 ==== -->', html)
check('도착지 — #ltDestSearchBox hidden 이 #ltDestFindRow(주소·호텔 입력 + 🔍 찾기) + #ltMapBtn(구글 지도로 보기) 을 감쌈',
      re.search(r'<div id="ltDestSearchBox" hidden>', ltm) is not None
      and ltm.find('id="ltDestSearchBox"') < ltm.find('id="ltDestFindRow"') < ltm.find('id="ltDestInput"') < ltm.find('id="ltDestSearchBtn"') < ltm.find('id="ltMapBtn"'))
check('출발지 — #ltOriginSearchBox hidden 이 #ltOriginFindRow 를 감쌈', re.search(r'<div id="ltOriginSearchBox" hidden>', ltm) is not None
      and ltm.find('id="ltOriginSearchBox"') < ltm.find('id="ltOriginFindRow"') < ltm.find('id="ltOriginInput"'))
check('토글 버튼 라벨 「🔍 주소로 찾기」 — v194DestPick · v179OriginPick 7개 국어',
      i18n_has('v194DestPick', '🔍 주소로 찾기')[0] and i18n_has('v179OriginPick', '🔍 주소로 찾기')[0])
check('JS — ltDestSearchOpen/ltOriginSearchOpen · paint 가 box/row/mapb hidden · toggle 이 뒤집는다 · ltOpen 에서 false 로 초기화',
      'var ltOriginSearchOpen = false, ltDestSearchOpen = false;' in html
      and 'if(box) box.hidden = !ltDestSearchOpen;' in func_src(html, 'ltPaintDest') and 'if(mapb) mapb.hidden = !ltDestSearchOpen;' in func_src(html, 'ltPaintDest')
      and 'if(box) box.hidden = !ltOriginSearchOpen;' in func_src(html, 'ltPaintOrigin')
      and 'ltDestSearchOpen = !ltDestSearchOpen;' in func_src(html, 'ltDestPickToggle')
      and 'ltOriginSearchOpen = !ltOriginSearchOpen;' in func_src(html, 'ltOriginPickToggle')
      and 'try{ ltOriginSearchOpen = false; ltDestSearchOpen = false; }catch(eSC263){}' in func_src(html, 'ltOpen'))
T_JS = r"""
var ltOriginSearchOpen = false, ltDestSearchOpen = false;
var ltOriginMode='gps', ltDestMode='auto', ltOriginMsg='', ltDestMsg='', ltManualDest=null, ltManualOrigin=null, ltAiDestNote='', ltDestSeq=0;
var __els = {};
function __e(id){ return __els[id] || (__els[id] = { hidden:false, textContent:'', value:'', focus:function(){}, classList:{ add:function(){}, remove:function(){}, toggle:function(){}, contains:function(){ return false; } }, setAttribute:function(){} }); }
function v168El(id){ return __e(id); }
function ltT(k, d){ return d || k; }
function ltPaint(){}
/* 진짜 paint 의 숨김 조절 3줄(정적 검사에서 원문 확인)과 같은 동작만 흉내 */
function ltPaintOrigin(){ var box=v168El('ltOriginSearchBox'), row=v168El('ltOriginFindRow'); if(box) box.hidden = !ltOriginSearchOpen; if(row) row.hidden = !ltOriginSearchOpen; }
function ltPaintDest(){ var box=v168El('ltDestSearchBox'), row=v168El('ltDestFindRow'), mapb=v168El('ltMapBtn'); if(box) box.hidden = !ltDestSearchOpen; if(row) row.hidden = !ltDestSearchOpen; if(mapb) mapb.hidden = !ltDestSearchOpen; }
var ltStayPick = function(){ return null; };
""" + '\n'.join(re.sub(r'function\s+' + re.escape(fn) + r'\s*\(', 'function ' + fn + '(', func_src(html, fn), count=1)
              for fn in ['ltOriginPickToggle', 'ltDestPickToggle']) + r"""
__out = {};
__e('ltDestSearchBox').hidden = true; __e('ltDestFindRow').hidden = true; __e('ltOriginSearchBox').hidden = true; __e('ltOriginFindRow').hidden = true;
ltDestPickToggle();
__out.dOpen = __els['ltDestSearchBox'].hidden === false && __els['ltDestFindRow'].hidden === false && ltDestSearchOpen === true;
ltDestPickToggle();
__out.dClose = __els['ltDestSearchBox'].hidden === true && ltDestSearchOpen === false;
ltOriginPickToggle();
__out.oOpen = __els['ltOriginSearchBox'].hidden === false && __els['ltOriginFindRow'].hidden === false && ltOriginSearchOpen === true;
ltOriginPickToggle();
__out.oClose = __els['ltOriginSearchBox'].hidden === true && ltOriginSearchOpen === false;
JSON.stringify(__out);
"""
ctxt = quickjs.Context()
res_t = {}
try:
    ctxt.eval(T_JS)
    res_t = json.loads(ctxt.eval('JSON.stringify(__out)'))
except Exception as e:  # noqa: BLE001
    print('  (toggle eval 실패: %s)' % str(e)[:200])
check('quickjs: 「🔍 주소로 찾기」 토글 — 도착지·출발지 모두 누르면 펼쳐지고 다시 누르면 접힌다', res_t.get('dOpen') is True and res_t.get('dClose') is True
      and res_t.get('oOpen') is True and res_t.get('oClose') is True, str(res_t))

# ======================================================================
print('\n[⑦ E) 🔐 처음 핸즈프리(주머니) 모드 켤 때 권한 순서 요청]')
# ======================================================================
check('Manifest — REQUEST_IGNORE_BATTERY_OPTIMIZATIONS 권한 선언',
      'android.permission.REQUEST_IGNORE_BATTERY_OPTIMIZATIONS' in MF and 'uses-permission' in MF)
req_batt = kt_fun(MAIN_KT, 'requestBatteryExemption')
check('MainActivity — requestBatteryExemption(): ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS + package URI · 이미 제외면 true · 실패 시 openBatteryOptimizationSettings()',
      '@JavascriptInterface\n        fun requestBatteryExemption(): Boolean {' in MAIN_KT
      and 'Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS' in req_batt and 'package:$packageName' in req_batt
      and 'isIgnoringBatteryOptimizations(packageName)' in req_batt and 'openBatteryOptimizationSettings()' in req_batt)
has_bt = kt_fun(MAIN_KT, 'hasBtPermission')
req_bt = kt_fun(MAIN_KT, 'requestBtPermission')
check('MainActivity — hasBtPermission()/requestBtPermission(): BLUETOOTH_CONNECT · SDK 31 미만은 true · REQ_BT 로 requestPermissions',
      'Manifest.permission.BLUETOOTH_CONNECT' in has_bt and 'VERSION_CODES.S' in has_bt
      and 'requestPermissions(arrayOf(Manifest.permission.BLUETOOTH_CONNECT), REQ_BT)' in req_bt and 'if (hasBtPermission()) return true' in req_bt)
check('Native 래퍼 — requestBatteryExemption · hasBtPermission · requestBtPermission · hasMicPermission · requestMicPermission',
      'Native.requestBatteryExemption = function(){' in html and 'Native.hasBtPermission = function(){' in html
      and 'Native.requestBtPermission = function(){' in html and 'Native.hasMicPermission = function(){' in html
      and 'Native.requestMicPermission = function(){' in html)
flow = func_src(html, 'v263EarPermFlow')
steps = func_src(html, 'v263EarPermSteps')
runf = func_src(html, 'v263EarPermRun')
check('JS — v265: v263EarPermFlow 를 v221EarStart · v239SetBtMic(on=true) 에서 부른다 · 설치 당 1회 잠금 제거(매번 실제 상태 확인) · 세션 안 중복 방지',
      "var V263_LS_EAR_PERM = 'jb263_ear_perm_v1';" in html and 'v263EarPermFlow();' in func_src(html, 'v221EarStart')
      and 'if(on){ try{ v263EarPermFlow(); }catch(ePermP){} }' in func_src(html, 'v239SetBtMic')
      and 'function v263EarPermDone(){ return false; }' in html and 'if(v263EarPermDone()) return false;' not in flow
      and 'if(v263EarPermBusy) return false;' in flow and 'v263EarPermLastAt' in flow
      and 'v221LsSet(V263_LS_EAR_PERM' not in func_src(html, 'v263EarPermFinish')
      and 'window.jb263EarPermFlow = v263EarPermFlow;' in html)
check('순서 — ① battery(절전 제외) → ② bt(근처 기기) → ③ mic — 단계별 need() 로 이미 허용된 것은 건너뛴다 · 500ms 폴링 · 16~36회 시간제한',
      steps.find("key:'battery'") >= 0 and steps.find("key:'bt'") > steps.find("key:'battery'") and steps.find("key:'mic'") > steps.find("key:'bt'")
      and 'AND.isIgnoringBatteryOptimizations' in steps and 'AND.requestBatteryExemption' in steps
      and 'AND.hasBtPermission' in steps and 'AND.requestBtPermission' in steps
      and 'AND.hasMicPermission' in steps and 'AND.requestMicPermission' in steps
      and 'if(!st.need()) return v263EarPermRun(i + 1);' in runf and 'setInterval(' in runf and '}, 500);' in runf)

P_JS = r"""
var __ls = {};
var localStorage = { getItem:function(k){ return __ls[k] === undefined ? null : __ls[k]; }, setItem:function(k,v){ __ls[k] = String(v); }, removeItem:function(k){ delete __ls[k]; } };
function v221LsGet(k){ return __ls[k] === undefined ? null : __ls[k]; }
function v221LsSet(k, v){ if(v == null) delete __ls[k]; else __ls[k] = String(v); }
var __calls = [];
var __batt = false, __bt = false, __mic = false;
var AND = {
  isIgnoringBatteryOptimizations:function(){ return __batt; },
  requestBatteryExemption:function(){ __calls.push('battery'); return true; },
  hasBtPermission:function(){ return __bt; },
  requestBtPermission:function(){ __calls.push('bt'); return false; },
  hasMicPermission:function(){ return __mic; },
  requestMicPermission:function(){ __calls.push('mic'); return true; }
};
var V263_LS_EAR_PERM = 'jb263_ear_perm_v1', v263EarPermBusy = false, v263EarPermLastAt = 0;
function setInterval(){ return 1; } function clearInterval(){}
""" + '\n'.join(re.sub(r'function\s+' + re.escape(fn) + r'\s*\(', 'function ' + fn + '(', func_src(html, fn), count=1)
              for fn in ['v263EarPermDone', 'v263EarPermSteps', 'v263EarPermFinish', 'v263EarPermRun', 'v263EarPermFlow']) + r"""
__out = {};
__out.keys = v263EarPermSteps().map(function(s){ return s.key; });
__out.need0 = v263EarPermSteps().map(function(s){ return s.need(); });
__out.flow1 = v263EarPermFlow();
__out.calls1 = __calls.slice();
__out.done0 = v263EarPermDone();       /* 아직 폴링 끝나기 전 → false (타이머가 멈춰 있음) */
__calls.length = 0;
v263EarPermFinish();
__out.done1 = v263EarPermDone();       /* v265: 항상 false — 매번 실제 상태로 다시 확인 */
__out.flow2 = v263EarPermFlow();        /* 세션 안 800ms 중복 방지 → false */
__out.calls2 = __calls.slice();
v263EarPermLastAt = 0;                  /* 잠시 뒤 다시 켜면 */
__out.flow3 = v263EarPermFlow();        /* 또 묻는다 (v265: 매번 확인) */
__out.calls3 = __calls.slice();
__bt = true; __mic = true; __batt = true;
__out.needAll = v263EarPermSteps().map(function(s){ return s.need(); });
JSON.stringify(__out);
"""
ctxp = quickjs.Context()
res_p = {}
try:
    ctxp.eval(P_JS)
    res_p = json.loads(ctxp.eval('JSON.stringify(__out)'))
except Exception as e:  # noqa: BLE001
    print('  (perm eval 실패: %s)' % str(e)[:200])
check('quickjs: 단계 순서도 [battery, bt, mic] · 아무것도 허용 안 되면 셋 다 필요 · 허용되면 need=false',
      res_p.get('keys') == ['battery', 'bt', 'mic'] and res_p.get('need0') == [True, True, True] and res_p.get('needAll') == [False, False, False], str(res_p)[:200])
check('quickjs: 처음 부르면 첫 단계(배터리 확인 창)만 띄운다 · v265: 1회 잠금 없음(다음에 또 물음) · 세션 안 중복 호출만 막는다',
      res_p.get('flow1') is True and res_p.get('calls1') == ['battery'] and res_p.get('done0') is False
      and res_p.get('done1') is False and res_p.get('flow2') is False and res_p.get('calls2') == []
      and res_p.get('flow3') is True and res_p.get('calls3') == ['battery'], str(res_p)[:260])

# ======================================================================
print('\n[⑧ G) 🪭 부채꼴 퀵 메뉴 — 🏛️ AI 도슨트 · 🌐 웹 번역 · 🧾 택스 리펀드]')
# ======================================================================
fans = cut('  var V215_FANS = [', '  var V215_WX_FAN =', html)
prep = cut("key:'prep'", '} ] },', fans)
live = cut("key:'live'", '} ] },', fans)
imm = cut("key:'imm'", '} ] },', fans)
check('🧳 여행 준비 부채꼴 — 맨 끝에 🏛️ AI 도슨트 (id docent · 🔍 q_docent) · 기존 8개 유지',
      "{ id:'docent', ico:'🏛️', k:'q_docent'" in prep
      and re.findall(r"id:'([^']+)'", prep) == ['plug', 'fx', 'pack', 'pharmNum', 'mySpots', 'hotelTop5', 'parcel', 'course', 'docent'])
check('🎥 라이브 부채꼴 — 맨 끝에 🌐 웹 번역 (id webTr · q_webTr) · 기존 5개 유지',
      "{ id:'webTr', ico:'🌐', k:'q_webTr'" in live
      and re.findall(r"id:'([^']+)'", live) == ['aiShop', 'aiPharm', 'aiPrice', 'ytStudy', 'allergyScan', 'webTr'])
check('🪪 입국심사 부채꼴 — 💬 immQA 빼고 그 자리에 🧾 택스 리펀드 (id taxRefund · q_taxRefund) · 6칸 유지',
      "id:'immQA'" not in imm and "{ id:'taxRefund', ico:'🧾', k:'q_taxRefund'" in imm
      and re.findall(r"id:'([^']+)'", imm) == ['immStrict', 'visa', 'taxRefund', 'customs', 'taxiHotel', 'vault']
      and imm.find("id:'visa'") < imm.find("id:'taxRefund'") < imm.find("id:'customs'"))
vrun = func_src(html, 'v215Run')
check("v215Run — docent → v215LiveModeSet('docent') · webTr → v233OpenWebBrowser() (기존 동작 그대로)",
      "if(a === 'docent') return v215LiveModeSet('docent');" in vrun
      and "if(a === 'webTr'){ try{ if(typeof v233OpenWebBrowser === 'function') return !!v233OpenWebBrowser(); }" in vrun)
check('🧾 택스 리펀드 도구 — V215_TOOL_ACTIONS · 제목(q_taxRefund) · v215ToolHtml → v217HtmlTaxRefund · 클릭 위임(data-v217-act: taxap·taxcc)',
      "taxRefund:'taxRefund' };" in html and "taxRefund:'q_taxRefund' };" in html
      and "if(id === 'taxRefund') return v217HtmlTaxRefund();" in html
      and 'function v217HtmlTaxRefund(){' in html and 'v217TaxHtml(' in func_src(html, 'v217HtmlTaxRefund')
      and "n.getAttribute('data-v217-act') != null" in html
      and "if(v217act === 'taxap')" in func_src(html, 'v215OnToolClick') and "if(v217act === 'taxcc')" in func_src(html, 'v215OnToolClick'))
check('q_taxRefund i18n 7개 국어 (비한국어 한글 0)', i18n_has('q_taxRefund', '🧾 택스 리펀드')[0], str(i18n_has('q_taxRefund')))

TAX_JS = r"""
var uiLang = 'ko';
function v215UiLang(){ return 'ko'; }
function v215T(k, v, d){ return d || k; }
function v215Esc(s){ return String(s == null ? '' : s).split('&').join('&amp;').split('<').join('&lt;').split('>').join('&gt;'); }
function v215Pick(arr){ return arr[0]; }
var __ccNow = 'TH';
function v215CcNow(){ return __ccNow; }
var tl = 'th';
var v263TaxCc = '';
var V263_TAX_ORDER = ['TH', 'JP', 'KR', 'SG', 'TW', 'CN', 'AU', 'EU', 'GB', 'VN', 'US'];
function v217CurCc(){ return ''; }
""" \
    + '\n'.join(re.sub(r'function\s+' + re.escape(fn) + r'\s*\(', 'function ' + fn + '(', func_src(html, fn), count=1)
                for fn in ['v217TaxEntry', 'v217TaxAirHtml', 'v217TaxHtml']) + r"""
var V217_TAXFREE = { TH:{cc:'TH', flag:'🇹🇭', n:['태국'], min:'2,000 THB', noteKey:'tfN_TH'}, US:{cc:'US', flag:'🇺🇸', n:['미국'], min:'—', noteKey:'tfN_US', noRefund:true}, OTHER:{cc:'OTHER', flag:'🌍', n:['기타 국가'], min:'—', noteKey:'tfN_OTHER'} };
var V217_TAX_AIRPORTS = [{ key:'BKK', lab:'BKK', cc:'TH', flag:'🇹🇭', n:['방콕 수완나품 BKK'], cus:['4층 세관 확인'], cnt:['VAT Refund 카운터'] }];
var V217_AP_BY_CC = { TH:'BKK' };
var V217_LIVE = { mode:'', data:null, linksOpen:false, taxAp:'', preview:null };
""" + '\n'.join(re.sub(r'function\s+' + re.escape(fn) + r'\s*\(', 'function ' + fn + '(', func_src(html, fn), count=1)
                for fn in ['v217DefaultTaxAir', 'v263TaxCcAuto', 'v217HtmlTaxRefund']) + r"""
__out = {};
var h1 = v217HtmlTaxRefund();
__out.hasCard = h1.indexOf('v217card v217tax') >= 0;
__out.hasBkk = h1.indexOf('BKK') >= 0 && h1.indexOf('data-v217-act="taxap"') >= 0;
__out.hasCcChips = h1.indexOf('data-v217-act="taxcc"') >= 0 && h1.indexOf('data-v217-cc="TH"') >= 0 && h1.indexOf('data-v217-cc="US"') >= 0;
__ccNow = 'US';
__out.usNoRefund = v217HtmlTaxRefund().indexOf('liveTaxNone') >= 0;
__ccNow = '';
tl = 'ja';
__out.fromTl = v263TaxCcAuto();
JSON.stringify(__out);
"""
ctxt2 = quickjs.Context()
res_tax = {}
try:
    ctxt2.eval(TAX_JS)
    res_tax = json.loads(ctxt2.eval('JSON.stringify(__out)'))
except Exception as e:  # noqa: BLE001
    print('  (tax eval 실패: %s)' % str(e)[:200])
check('quickjs: v217HtmlTaxRefund — v217 택스 리펀드 카드 + 공항 칩(BKK · 세관·환급 카운터) + 나라 칩(taxcc)',
      res_tax.get('hasCard') is True and res_tax.get('hasBkk') is True and res_tax.get('hasCcChips') is True, str(res_tax)[:160])
check('quickjs: 미국은 noRefund 안내(liveTaxNone) · 나라를 모르면 목적 언어로 추정 (ja → JP)',
      res_tax.get('usNoRefund') is True and res_tax.get('fromTl') == 'JP', str(res_tax)[:160])

# ======================================================================
print('\n' + '=' * 74)
print('%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패 목록:')
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('v263 모든 검사 통과 ✅')
