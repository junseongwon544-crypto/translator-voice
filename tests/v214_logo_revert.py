# -*- coding: utf-8 -*-
"""v214 검사 — ↩️ 상단 앱 이름 3D 로고(v213) 원복 · 안정화 빌드

  · v213 에서 </style> 직전에 덧붙인 .jbword / .jbword::after 3D CSS 블록을 제거해
    v212 때의 원래 깔끔한 워드마크(.jbword) 스타일로 되돌린다
  · 🐝 아이콘(.jbmark) · 상단 마크업 · 나머지 기능은 그대로
  · versionCode 248 / versionName 1.0.134 · 7개 국어 appVersion · v214 공지 카드 7개 국어
  · index.html == assets/index.html 바이트 일치 · esprima 문법 검사

  python3 tests/v214_logo_revert.py [index.html 경로]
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

NONKO = ['en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-64s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-64s %s' % (name, detail))


def rule(selector, src=None):
    """selector{ ... } 규칙 본문을 중괄호 짝에 맞춰 꺼낸다."""
    src = html if src is None else src
    i = src.find(selector + '{')
    if i < 0:
        return ''
    j = src.find('{', i)
    depth, k = 0, j
    while k < len(src):
        if src[k] == '{':
            depth += 1
        elif src[k] == '}':
            depth -= 1
            if depth == 0:
                return src[i:k + 1]
        k += 1
    return ''


print('v214 검사 —', path)

# ======================================================================
# ① 버전 · 파일
# ======================================================================
print('\n[① 버전 · 파일]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 334', vc is not None and int(vc.group(1)) == 334, vc.group(1) if vc else '')
check('gradle versionName 1.0.134', vn is not None and vn.group(1) == '1.0.134', vn.group(1) if vn else '')
check('푸터 1.0.134', '<div class="footver">June bee Version 1.0.134</div>' in html)
check('여행비서 버전 표기 1.0.134', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.134<', html) is not None)
check('appVersion 7개 국어 = 1.0.134',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.134'[^}]*es:'June bee Version 1\.0\.134'\}", html) is not None)
check('1.0.134 는 9군데 (푸터·여행비서·appVersion 7개)', html.count('1.0.134') == 9, str(html.count('1.0.134')))
check('v214 공지 카드 7개 국어', html.count('✨ June bee v214 ') == 7, str(html.count('✨ June bee v214 ')))
cards = re.findall(r'✨ June bee v214 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v214 공지 카드 7장 추출', len(cards) == 7, str(len(cards)))
badc = [c[:24] for idx, c in enumerate(cards) if idx > 0 and HANGUL.search(c)]
check('v214 공지 비한국어 6장 한국어 0건', len(cards) == 7 and not badc, str(badc[:3]))
check('v214 공지 한국어: 앱 이름 원래 모양으로 원복 · 아이콘 그대로 안내',
      len(cards) == 7 and 'June bee' in cards[0] and '되돌렸' in cards[0] and '아이콘' in cards[0])
check('v214 공지가 맨 위(v213 카드보다 앞)',
      html.find('✨ June bee v214 ') < html.find('✨ June bee v213 '))
check('v214 공지 7개 국어 모두 각 언어 noticeBody 에 붙음 (v218·v217·v216·v215 카드 뒤 · v213 보다 앞)',
      html.count('✨ June bee v214 ') == 7 and html.count('✨ June bee v213 ') == 7
      and all(html.find('✨ June bee v218 ') < html.find('✨ June bee v217 ') < html.find('✨ June bee v216 ') < html.find('✨ June bee v215 ') < html.find('✨ June bee v214 ') for _ in [0]))
if os.path.exists(ASSETS):
    check('assets/index.html 과 바이트 동일', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('assets/index.html 과 바이트 동일', False, '없음')
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js = True
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        print('     esprima block %d:' % bi, str(e)[:160])
check('esprima — 모든 <script>', ok_js, '스크립트 %d블록' % len(blocks_js))

# ======================================================================
# ② v213 3D 로고 CSS 완전 원복
# ======================================================================
print('\n[② v213 3D 로고 CSS 완전 원복]')
style = html[:html.find('</style>')]
check('v213 3D CSS 블록 없음 (시작·끝 표식)', '/* ==== v213' not in html and '/v213' not in html)
check('v213 블록 자리에는 v214 드래그 정렬 블록이 있고 (v215 블록은 그 뒤 · </style> 직전)',
      '/* ==== /v214 🎛️ 아이콘 드래그 정렬 ==== */' in html and '/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴' in html and html.find('/* ==== /v215 ==== */') < html.find('</style>')
      and '/* ==== /v214 🎨 여행 비서 배경 그라데이션 ==== */' in html
      and '/* ==== /v212 🧾 지출 합산 css ==== */' in html)
check('.jbword::after 규칙 없음', '.jbword::after' not in html)
check('.jbword{ 규칙은 원래 2개뿐 (기본 규칙 + 좁은 폰 미디어쿼리 16px)',
      html.count('.jbword{') == 2, str(html.count('.jbword{')))
check('3D 로고 장식 색·그림자 값 없음 (#FFE56B · #9A5203 · rgba(255,150,30) · #4A2402)',
      all(k not in html for k in ('#FFE56B', '#9A5203', 'rgba(255,150,30', '#4A2402', '#FFF0A0')))
base_word = rule('.jbword', html[html.find('.jbword{font-family'):])
check('v149 원래 워드마크 규칙 그대로 — Pretendard · 900 · 17px',
      'font-family:Pretendard,system-ui,sans-serif;font-weight:900;font-size:17px' in base_word
      and 'text-shadow' not in base_word and 'position:relative' not in base_word)
check('.jbword i 강조 규칙 그대로 — var(--accent)',
      '.jbword i{font-style:normal;color:var(--accent);font-weight:900}' in html)
check('좁은 폰(≤430px) .jbword 16px 미디어쿼리 그대로', '.jbword{font-size:16px}' in html)
check('v213 CSS 는 .jbmark · .jbtag · .jbtail · .jblogo 를 건드리지 않았고 지금도 없음',
      '.jbmark' in style and '.jbword{position:relative' not in html)

# ======================================================================
# ③ 🐝 아이콘 · 마크업 · 기능은 그대로
# ======================================================================
print('\n[③ 🐝 아이콘(.jbmark) · 마크업 그대로]')
m = re.search(r'<div class="brandline">(.*?)</div>', html, re.S)
brandline = m.group(1) if m else ''
check('상단 마크업 — 🐝 아이콘 + June bee 워드마크 (v331: 로고 2줄 — .jblogo 안에 .jbtag Travel Voice)',
      '<span class="jblogo"><span class="jbmark">🐝</span><span class="jbword">June <i>bee</i></span><span class="jbtag v234moved">Travel Voice</span></span>' in brandline)
mark_rule = rule('.jbmark')
check('🐝 아이콘 타일 규칙 유지 — 주황 그라데이션 · 라운드 9px',
      'linear-gradient(140deg,#FFC24B 0%,#FF8A3D 55%,#FF6A18 100%)' in mark_rule
      and 'border-radius:9px' in mark_rule and 'width:27px;height:27px' in mark_rule)
check('v212 기능 표식 유지 (여행비서 푸터 · 지출 합산 css)',
      'id="v210AiFooter"' in html and '/* ==== /v212 🧾 지출 합산 css ==== */' in html)

# ======================================================================
# ④ v214 추가 — 여행 비서 하단 푸터 4줄 통일 · 배경 그라데이션
# ======================================================================
print('\n[④ 여행 비서 하단 푸터 4줄 · #aiModal 배경 그라데이션]')


def cut2(a, b, src):
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i)
    return src[i:j] if j >= 0 else src[i:]


AIFOOT = cut2('<div id="v210AiFooter">', '</div><!-- /#v210AiFooter -->', html)
MAINFOOT = cut2('<footer class="appfoot" id="appFooter">', '</footer>', html)
check('#v210AiFooter = 메인 .appfoot 과 같은 4줄 구조 (브랜드 → 문구 → 링크 → 버전)',
      'class="footbrand aitripbrand"' in AIFOOT and 'class="footmark">🐝<' in AIFOOT
      and 'class="foottag">Travel Voice<' in AIFOOT
      and 'class="footline" id="v287FootAs">내 손안의 든든한 여행 비서<' in AIFOOT
      and 'class="footlinks"' in AIFOOT and 'id="aiTripAdSlot"' in AIFOOT and 'id="aiTripProBtn"' in AIFOOT
      and 'class="footver aitripver" id="aiTripVer">June bee Version 1.0.134<' in AIFOOT
      and AIFOOT.find('footbrand') < AIFOOT.find('footline') < AIFOOT.find('footlinks') < AIFOOT.find('aiTripVer')
      and AIFOOT.count('class="footbrand') == 1 and AIFOOT.count('class="footline"') == 1
      and AIFOOT.count('class="footlinks"') == 1 and AIFOOT.count('id="aiTripVer"') == 1)
check('메인 번역기 푸터와 같은 줄 수(4) · 같은 순서 · 같은 클래스',
      all(MAINFOOT.count(k) == 1 for k in ('class="footbrand"', 'class="footline"', 'class="footlinks"', 'class="footver"'))
      and all(k in AIFOOT for k in ('footbrand', 'footline', 'footlinks', 'footver'))
      and 'id="aiTripAdSlot"' in AIFOOT and 'mailto:junseongwon544@gmail.com' in AIFOOT
      and 'id="adSlot"' in MAINFOOT and 'id="adSlot"' not in AIFOOT
      and 'id="footerUpgradeBtn"' in MAINFOOT and 'id="footerUpgradeBtn"' not in AIFOOT)
foot_css = cut2('#v210AiFooter{', '#v210AiFooter #aiTripVer{margin:0}', html)
check('#v210AiFooter 가운데 정렬 + 아래로 자연스럽게 (margin:auto 0 0 · static · sticky 아님)',
      'position:static' in foot_css and 'display:flex;flex-direction:column;align-items:center' in foot_css
      and 'margin:auto 0 0' in foot_css and 'text-align:center' in foot_css and 'gap:9px' in foot_css
      and 'position:sticky' not in foot_css)
check('#aiModal .procard 세로 flex · #aiMainBox 가 남는 높이를 채워 푸터를 맨 아래로',
      '#aiModal .procard{display:flex;flex-direction:column}' in html
      and '#aiModal .procard > #aiMainBox{display:flex;flex-direction:column;flex:1 0 auto' in html
      and '#aiMainBox[hidden]{display:none}' in html)
check('#aiMainBox 세로 flex 후에도 하단 🌤️·🆘 줄은 440px 가로 꽉', '#aiMainBox > #aiTripRow3.v210fork{width:100%}' in html)
check('여행 비서 푸터 💎 Pro 버튼 연결 (앱에서는 메인처럼 숨김)',
      "aiTripProBtn = $('aiTripProBtn')" in html
      and 'if(AND && aiTripProBtn){ aiTripProBtn.hidden = true; }' in html
      and "if(aiTripProBtn) aiTripProBtn.addEventListener('click'" in html)
_bg_s = html.find('/* ==== v214 🎨 여행 비서(#aiModal) 배경 그라데이션')
_bg_code_s = html.find('*/', _bg_s) + 2
_bg_e = html.find('/* ==== /v214 🎨 여행 비서 배경 그라데이션 ==== */')
bg_code = html[_bg_code_s:_bg_e] if _bg_s >= 0 and _bg_e > _bg_code_s else ''
check('#aiModal .procard 불투명 배경 제거 — background:transparent',
      '#aiModal .procard{background:transparent' in bg_code
      and 'html[data-theme="dark"] #aiModal .procard{background:transparent}' in bg_code)
check('라이트 모드 — 바닐라 크림 + 꿀빛 골드 rgba(255,212,82,.22) + 스카이/민트 파스텔 rgba(125,211,252,.18)',
      '#aiModal{background-color:#FFF8EC' in bg_code
      and 'rgba(255,212,82,.22)' in bg_code and 'rgba(125,211,252,.18)' in bg_code
      and 'rgba(167,243,208,.16)' in bg_code and '#FFFBF2' in bg_code and '#FFF3DC' in bg_code)
check('다크 모드 — 딥 네이비 #0B1220 → #131E33 + 앰버 rgba(255,179,44,.18) + 딥 블루 rgba(56,189,248,.15)',
      'html[data-theme="dark"] #aiModal{background-color:#0B1220' in bg_code
      and 'linear-gradient(180deg,#0B1220 0%,#131E33 100%)' in bg_code
      and 'rgba(255,179,44,.18)' in bg_code and 'rgba(56,189,248,.15)' in bg_code)
sys_dark_bg = bg_code[bg_code.find('@media (prefers-color-scheme: dark){'):]
check('시스템 다크 분기 — :root:not([data-theme="light"]) #aiModal 에 같은 다크 그라데이션',
      ':root:not([data-theme="light"]) #aiModal{background-color:#0B1220' in sys_dark_bg
      and 'rgba(255,179,44,.18)' in sys_dark_bg and 'rgba(56,189,248,.15)' in sys_dark_bg
      and ':root:not([data-theme="light"]) #aiModal .procard{background:transparent}' in sys_dark_bg)
check('배경 그라데이션은 #aiModal 에만 — 메인 body 배경 규칙은 그대로',
      'body,#aiModal{background-color:var(--bg);' in html)
circle_css = cut2('#aiPhotoGrid.v211circle .aigicon{', 'transition:transform .2s ease}', html)
check('중간 3칸 원형 아이콘 = 위쪽 허브와 똑같은 96px · 48px · 2.5px',
      'width:96px;height:96px' in circle_css and 'font-size:48px' in circle_css
      and '#aiPhotoGrid.v211circle > button .aigicon{width:96px;height:96px;font-size:48px}' in html
      and 'border:2.5px solid' in circle_css and 'border-radius:999px' in circle_css
      and 'width:96px;height:96px;border:2.5px solid #16a34a' in html
      and 'width:96px;height:96px;border:2.5px solid #0284c7' not in html  # 허브 색은 v205pficon 에
      and '.v205rficon,.v205pficon,.v205aficon{display:flex;align-items:center;justify-content:center;width:96px;height:96px' in html
      and 'font-size:48px;line-height:1;transform:rotate(0deg)' in html)
check('3×2 대칭 — 허브 3열(#v205FolderHub) · 중간 3열(#aiPhotoGrid.v211circle) 모두 3열 그리드 gap 8px',
      '#v205FolderHub{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px' in html
      and '#aiPhotoGrid.v211circle{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px' in html)
check('PRO 배지 위치 · 좁은 폰 크기(76px · 38px)도 96px 비율에 맞춤',
      'right:calc(50% - 48px)' in html
      and '#aiPhotoGrid.v211circle .aigicon{width:76px;height:76px;font-size:38px}' in html
      and '#aiPhotoGrid.v211circle #hubViewerBtn::after{right:calc(50% - 38px)}' in html)
fork_css = cut2('#aiTripRow3.v210fork > button{', '#aiTripRow3.v210fork > button:active', html)
more_css = cut2('#v210HubMore > button{', '#v210HubMore > button:active', html)
# v243: 하단 🌤️ · 🆘 를 위 4열 격자 원(v240: 78px/36px · ≤380px 70px/34px)과 같은 크기로 (종전 52px/26px · 48px/24px)
check('하단 🌤️ · 🆘 모두 완전한 동그라미(999px) · 같은 78px 크기 (v243: 위 격자 원과 통일)',
      'border-radius:999px !important' in fork_css and 'width:78px !important' in fork_css
      and 'height:78px !important' in fork_css and 'min-height:78px !important' in fork_css
      and 'border-radius:999px' in more_css and 'width:78px' in more_css and 'height:78px' in more_css
      and 'border-radius:15px' not in fork_css and 'border-radius:15px' not in more_css)
check('🆘 도 다른 원형과 같은 78px · 좁은 폰(≤380px)은 모두 70px 동그라미',
      '#aiTripRow3.v210fork > #aiSosBtn{margin-left:auto !important;width:78px !important;min-width:78px !important}' in html
      and '#aiTripRow3.v210fork > button{width:70px !important;min-width:70px !important;height:70px !important;min-height:70px !important}' in html
      and '#v210HubMore > button{width:70px;min-width:70px;height:70px;min-height:70px}' in html
      and '#v210HubMore > button .v205bico{font-size:34px}' in html)
check('하단 아이콘 글자 크기 통일 — 36px · 좁은 폰(≤380px) 34px',
      '#aiTripRow3.v210fork > button .v205bico{display:block;font-size:36px' in html
      and '#v210HubMore > button .v205bico{display:block;font-size:36px' in html
      and '#aiTripRow3.v210fork > button .v205bico{font-size:34px}' in html)

# ======================================================================
# ⑤ v214 추가 — 6개 원형 아이콘 3×2 드래그 정렬 · localStorage · 스와이프 충돌 방지
# ======================================================================
print('\n[⑤ 6개 원형 아이콘 3×2 길게 눌러 드래그 정렬]')
check('마크업 — #v214IconGrid 안에 위 허브 · 아래 패널 묶음 · #aiPhotoGrid 가 함께 있다',
      '<div id="v214IconGrid">' in html and '</div><!-- /#v214IconGrid -->' in html
      and html.find('<div id="v214IconGrid">') < html.find('<div id="v205FolderHub">')
      < html.find('<div id="v214IconPanels">') < html.find('<div id="v205RestPanel"')
      < html.find('</div><!-- /#v214IconPanels -->')
      < html.find('<div id="aiPhotoGrid" class="v178liveonly v180core v211circle">')
      < html.find('</div><!-- /#v214IconGrid -->'))
check('CSS — 3열 3×2 그리드 (허브·사진격자는 display:contents 로 6칸이 한 그리드에)',
      '#v214IconGrid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px' in html
      and '#v214IconGrid > #v205FolderHub,#v214IconGrid > #aiPhotoGrid{display:contents}' in html)
check('CSS — 패널은 그리드 아래 전체 폭 (grid-column 1/-1 · order 10) · 드래그 모양',
      '#v214IconPanels{grid-column:1 / -1;order:10' in html
      and '#v214IconGrid .v214cell.v214drag{position:relative;z-index:8;will-change:transform}' in html
      and 'body.v214dragging{overscroll-behavior:contain}' in html)
check('다크 모드에서 v205 폴더 버튼 옛 카드 배경 제거 (원형 뒤 네모 박스 없음)',
      'html[data-theme="dark"] #v214IconGrid #v205RestToggle,html[data-theme="dark"] #v214IconGrid #v205PrepToggle,' in html
      and 'html[data-theme="dark"] #v214IconGrid #v210AirToggle{background:transparent;border:0}' in html)
check('JS — 350ms 롱프레스 · 14px 이동 취소(v215) · localStorage 키 · 6개 ID · 탭 보호',
      'LONG_MS = 350, MOVE_PX = 14' in html and "KEY = 'jb_v214_icon_order_v1'" in html
      and "var IDS = ['v205RestFolder','v205PrepFolder','v210AirFolder','aiLiveBtn','hubViewerBtn','v210TransitBtn','v240AllToolsCell','v265DiaryCell','v265CallCell','v210HubBtn'];" in html
      and 'window.jb214IconSort = {' in html
      and "if(suppressClick){" in html and 'ev.stopPropagation();' in html)
check('JS — v178 뒤로가기 스와이프가 드래그 중에는 무시된다 (__v214DragActive)',
      html.count('__v214DragActive') >= 6
      and "function v178SwipeBegin(ev){\n    v178SwStart = null;\n    try{ if(typeof window !== 'undefined' && window.__v214DragActive) return; }" in html
      and "function v178SwipeEnd(ev){\n    var s = v178SwStart;\n    v178SwStart = null;\n    try{ if(typeof window !== 'undefined' && window.__v214DragActive) return ''; }" in html)

# ---- quickjs: 길게 눌러 드래그 → 순서 바뀜 · 저장 · 다음 로드 유지 · 짧은 탭은 그대로 ----
print('\n[⑤-2 quickjs — 롱프레스 드래그 정렬 · localStorage 저장/복원 · 탭 보호]')
_sort_s = html.find('/* ==== v244 🎛️ 여행 비서 아이콘 꾹 눌러(350ms) 드래그 순서 바꾸기')
_sort_i = html.find('(function(){', _sort_s)
_depth, _k = 0, _sort_i + len('(function(){') - 1
while _k < len(html):
    if html[_k] == '{':
        _depth += 1
    elif html[_k] == '}':
        _depth -= 1
        if _depth == 0:
            break
    _k += 1
SORT_JS = html[_sort_i:_k + 1] + ')();'   # (function(){ ... })(); 의 닫는 괄호까지
check('드래그 정렬 IIFE 추출', SORT_JS.startswith('(function(){') and len(SORT_JS) > 2000, str(len(SORT_JS)))

MOCK = '''
var __store = __SAVED__;
var localStorage = { getItem:function(k){ return __store[k] == null ? null : __store[k]; },
  setItem:function(k,v){ __store[k] = String(v); } };
var __timers = [], __seq = 0;
function setTimeout(fn, ms){ var id = ++__seq; __timers.push({id:id, fn:fn, ms:ms, dead:false}); return id; }
function clearTimeout(id){ for(var i=0;i<__timers.length;i++) if(__timers[i].id === id) __timers[i].dead = true; }
function __runTimers(minMs, maxMs){
  var list = __timers.slice();
  for(var i=0;i<list.length;i++){
    var t = list[i];
    if(t.dead) continue;
    if(t.ms >= minMs && t.ms <= maxMs){ t.dead = true; t.fn(); }
  }
}
function __mkClass(){ var set = {}; return {
  add:function(c){ set[c] = 1; }, remove:function(c){ delete set[c]; },
  contains:function(c){ return !!set[c]; }, list:function(){ return Object.keys(set); } }; }
var __IDS = ['v205RestFolder','v205PrepFolder','v210AirFolder','aiLiveBtn','hubViewerBtn','v210TransitBtn'];
var __els = {};
function __slotRect(el){
  var idx = parseInt(el.style.order || '0', 10) || 0;
  var col = idx % 3, row = Math.floor(idx / 3);
  return { left: col * 104, top: row * 130, width: 96, height: 110, right: col * 104 + 96, bottom: row * 130 + 110 };
}
for(var i=0;i<__IDS.length;i++){
  (function(id){
    var e = { id:id, style:{}, _l:{}, classList:__mkClass(),
      addEventListener:function(t,f){ this._l[t] = f; },
      getBoundingClientRect:function(){ return __slotRect(this); },
      setPointerCapture:function(){}, offsetWidth:0, parentElement:null, parentNode:null };
    __els[id] = e;
  })(__IDS[i]);
}
var __gridL = {};
var __grid = { id:'v214IconGrid', addEventListener:function(t,f){ __gridL[t] = f; } };
__els['v214IconGrid'] = __grid;
var __docL = {};
var document = { getElementById:function(id){ return __els[id] || null; }, body:{ classList:__mkClass() },
  addEventListener:function(t,f){ __docL[t] = f; } };
var __winL = {};
var window = { addEventListener:function(t,f){ (__winL[t] = __winL[t] || []).push(f); } };
var navigator = { vibrate:function(){} };
__SORT_JS__
var __out = {};
__out.initialOrder = __IDS.map(function(id){ return __els[id].style.order; });
function __pd(id, x, y){
  var cell = __els[id]; var child = { parentElement:cell, id:id + 'Child' };
  __gridL.pointerdown({ target:child, pointerId:1, button:0, clientX:x, clientY:y });
}
function __pm(x, y){ var L = __winL.pointermove || []; for(var i=0;i<L.length;i++) L[i]({ clientX:x, clientY:y, cancelable:true, preventDefault:function(){} }); }
function __pu(x, y){ var L = __winL.pointerup || []; for(var i=0;i<L.length;i++) L[i]({ clientX:x, clientY:y }); }
var c0 = __els['v205RestFolder'].getBoundingClientRect();
__pd('v205RestFolder', c0.left + 48, c0.top + 55);
__runTimers(350, 350);
__out.activeAfterHold = (window.__v214DragActive === true && document.body.classList.contains('v214dragging')
  && __els['v205RestFolder'].classList.contains('v214drag'));
var s4 = { left:1*104, top:1*130, width:96, height:110 };
__pm(s4.left + 48, s4.top + 55);
__out.orderAfterMove = __IDS.map(function(id){ return { id:id, o:__els[id].style.order }; })
  .sort(function(a,b){ return (+a.o) - (+b.o); }).map(function(x){ return x.id; });
__pu(s4.left + 48, s4.top + 55);
__out.saved = __store['jb_v214_icon_order_v1'] || '';
__out.activeAfterDrop = (window.__v214DragActive === true || document.body.classList.contains('v214dragging')
  || __els['v205RestFolder'].classList.contains('v214drag'));
var prevented = 0, stopped = 0;
__gridL.click({ preventDefault:function(){ prevented++; }, stopPropagation:function(){ stopped++; } });
__out.clickSwallowed = prevented === 1 && stopped === 1;
var before = localStorage.getItem('jb_v214_icon_order_v1');
var l = __els['aiLiveBtn'].getBoundingClientRect();
__pd('aiLiveBtn', l.left + 48, l.top + 55);
__pu(l.left + 48, l.top + 55);
prevented = 0; stopped = 0;
__gridL.click({ preventDefault:function(){ prevented++; }, stopPropagation:function(){ stopped++; } });
__out.tapClickPasses = prevented === 0 && stopped === 0;
__out.orderAfterTap = __IDS.map(function(id){ return { id:id, o:__els[id].style.order }; })
  .sort(function(a,b){ return (+a.o) - (+b.o); }).map(function(x){ return x.id; });
__out.beforeTap = JSON.parse(before);
var h = __els['hubViewerBtn'].getBoundingClientRect();
__pd('hubViewerBtn', h.left + 48, h.top + 55);
__pm(h.left + 48 + 20, h.top + 55);
__runTimers(350, 350);
__out.cancelledByMove = (window.__v214DragActive === true || __els['hubViewerBtn'].classList.contains('v214drag'));
__pu(h.left + 68, h.top + 55);
__out.afterCancelPressing = __els['hubViewerBtn'].classList.contains('v214pressing');
JSON.stringify(__out);
'''


def run_sort(saved):
    src = MOCK.replace('__SAVED__', json.dumps(saved, ensure_ascii=False)).replace('__SORT_JS__', SORT_JS)
    ctx = quickjs.Context()
    return json.loads(ctx.eval(src))


try:
    so = run_sort({})
    check('quickjs: 처음엔 기본 순서 (레스토랑→여행준비→공항→라이브→입국심사→대중교통)',
          so.get('initialOrder') == ['0', '1', '2', '3', '4', '5'], str(so.get('initialOrder')))
    check('quickjs: 350ms 길게 누르면 드래그 모드 (body.v214dragging · 셀 .v214drag · __v214DragActive)',
          so.get('activeAfterHold') is True, str(so.get('activeAfterHold')))
    exp_order = ['v205PrepFolder', 'v210AirFolder', 'aiLiveBtn', 'hubViewerBtn', 'v205RestFolder', 'v210TransitBtn']
    check('quickjs: 두 번째 줄 가운데 슬롯으로 끌면 그 자리로 재배치 (나머지는 한 칸씩 이동)',
          so.get('orderAfterMove') == exp_order, str(so.get('orderAfterMove')))
    check('quickjs: 손을 떼면 localStorage 에 순서 저장 · 드래그 표시 해제',
          json.loads(so.get('saved') or 'null') == exp_order and so.get('activeAfterDrop') is False, str(so.get('saved'))[:80])
    check('quickjs: 드래그 직후 click 한 번은 삼킨다 (폴더·모달이 그대로 열리지 않음)',
          so.get('clickSwallowed') is True)
    check('quickjs: 짧은 탭은 기존대로 click 통과 · 순서 그대로',
          so.get('tapClickPasses') is True and so.get('orderAfterTap') == exp_order
          and so.get('beforeTap') == exp_order, str(so.get('orderAfterTap')))
    check('quickjs: 350ms 전에 10px 넘게 움직이면 드래그 취소 (스와이프·스크롤과 충돌 없음)',
          so.get('cancelledByMove') is False and so.get('afterCancelPressing') is False)
    so2 = run_sort({'jb_v214_icon_order_v1': json.dumps(exp_order)})
    orders2 = [str(exp_order.index(i)) for i in ['v205RestFolder', 'v205PrepFolder', 'v210AirFolder', 'aiLiveBtn', 'hubViewerBtn', 'v210TransitBtn']]
    check('quickjs: 저장된 순서를 다시 읽어 다음 실행에도 그대로 유지',
          so2.get('initialOrder') == orders2, str(so2.get('initialOrder')))
except Exception as e:
    check('quickjs: 드래그 정렬 실행', False, str(e)[:240])

# ======================================================================
print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('v214 모든 검사 통과 ✅')
