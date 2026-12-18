# -*- coding: utf-8 -*-
"""v213 검사 — ✨ 번역기 상단 앱 이름 3D 로고 (글씨 'June bee'만 · 🐝 아이콘은 그대로)

준 요청(2026-12-18)
  "번역기 맨위에 어플이름을 3d처럼 이쁘게 디자인 변경해줄수 있어?"
  → "아이콘은 지금껏 이뻐 글씨만"

  · 메인 번역기 맨 위 워드마크 .jbword('June bee')만 입체 3D 로고 스타일로 꾸민다
  · 꿀벌 골드·앰버 톤 그라데이션 + 다층 text-shadow 입체 돌출 + 하이라이트 광택(::after)
  · 라이트·다크 모드(html[data-theme="dark"] · prefers-color-scheme: dark) 모두 선명하게
  · 🐝 아이콘(.jbmark)과 'Travel Voice' 배지(.jbtag)는 건드리지 않는다
  · versionCode 213 / versionName 1.0.13 · 7개 국어 appVersion · v213 공지 카드 7개 국어

  python3 tests/v213_3d_logo.py [index.html 경로]
"""
import os
import re
import sys

import esprima

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
DEFAULT = os.path.join(ROOT, 'index.html')
path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
html = open(path, encoding='utf-8').read()
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')
GRADLE = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')
GRADLE_TXT = open(GRADLE, encoding='utf-8').read() if os.path.exists(GRADLE) else ''

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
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


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i)
    return src[i:j] if j >= 0 else src[i:]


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


def all_rules(selector, src):
    out = []
    pos = 0
    while True:
        i = src.find(selector + '{', pos)
        if i < 0:
            break
        j = src.find('{', i)
        depth, k = 0, j
        while k < len(src):
            if src[k] == '{':
                depth += 1
            elif src[k] == '}':
                depth -= 1
                if depth == 0:
                    out.append(src[i:k + 1])
                    pos = k + 1
                    break
            k += 1
        else:
            break
    return out


print('v213 검사 —', path)

# ======================================================================
# ① 버전 · 파일
# ======================================================================
print('\n[① 버전 · 파일]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 213', vc is not None and int(vc.group(1)) == 213, vc.group(1) if vc else '')
check('gradle versionName 1.0.13', vn is not None and vn.group(1) == '1.0.13', vn.group(1) if vn else '')
check('푸터 1.0.13', '<div class="footver">June bee Version 1.0.13</div>' in html)
check('여행비서 버전 표기 1.0.13', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.13<', html) is not None)
check('appVersion 7개 국어 = 1.0.13',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.13'[^}]*es:'June bee Version 1\.0\.13'\}", html) is not None)
check('v213 공지 카드 7개 국어', html.count('✨ June bee v213 ') == 7, str(html.count('✨ June bee v213 ')))
cards = re.findall(r'✨ June bee v213 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v213 공지 카드 7장 추출', len(cards) == 7, str(len(cards)))
badc = [c[:24] for idx, c in enumerate(cards) if idx > 0 and HANGUL.search(c)]
check('v213 공지 비한국어 6장 한국어 0건', len(cards) == 7 and not badc, str(badc[:3]))
check('v213 공지 한국어: 3D 로고 · 그라데이션 · 입체 그림자 · 아이콘 그대로 안내',
      len(cards) == 7 and '3D' in cards[0] and '그라데이션' in cards[0] and '입체' in cards[0]
      and '아이콘' in cards[0] and '그대로' in cards[0])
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
# ② v213 CSS — 글씨(June bee)만 3D 로고
# ======================================================================
print('\n[② v213 3D 로고 CSS — .jbword 글씨만]')
V213_CSS = cut('/* ==== v213 🐝 번역기 상단 앱 이름 3D 로고', '/* ==== /v213 🐝 앱 이름 3D 로고 css ==== */')
V213_END = html.find('/* ==== /v213 🐝 앱 이름 3D 로고 css ==== */')
V213_CSS_CODE = re.sub(r'/\*.*?\*/', '', V213_CSS, flags=re.S)
check('v213 CSS 블록 존재 (시작·끝 표식)', bool(V213_CSS) and V213_END > 0
      and html.find('/* ==== v213 🐝 번역기 상단 앱 이름 3D 로고') < V213_END)
check('CSS 블록이 v149 워드마크 뒤에 와서 .jbword 를 덮어쓴다',
      html.find('/* ==== v149 wordmark css ==== */') < html.find('/* ==== v213 🐝 번역기 상단 앱 이름 3D 로고')
      and html.count('.jbword{') >= 2)

word_rule = rule('.jbword', V213_CSS)
check('v213 .jbword 규칙 — position:relative · inline-block · z-index:0',
      bool(word_rule) and 'position:relative' in word_rule and 'display:inline-block' in word_rule
      and 'z-index:0' in word_rule)
ts_m = re.search(r'text-shadow:(.*?)\}', word_rule, re.S)

def split_shadows(s):
    out, depth, cur = [], 0, ''
    for ch in s:
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        if ch == ',' and depth == 0:
            out.append(cur.strip())
            cur = ''
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out

ts_layers = split_shadows(ts_m.group(1)) if ts_m else []
check('다층 text-shadow 입체 돌출 — 6겹 이상', len(ts_layers) >= 6, '%d겹' % len(ts_layers))
check('입체 돌출 층 — 1px·2px·3px·4px 아래로 쌓인 꿀빛 갈색(#9A5203→#512602)',
      all(k in word_rule for k in ('0 1px 0 #9A5203', '0 2px 0 #834204', '0 3px 0 #693303', '0 4px 0 #512602')))
check('부드러운 그림자 · 앰버 글로우 — rgba(70,35,0,.36) · rgba(255,150,30,.26)',
      'rgba(70,35,0,.36)' in word_rule and 'rgba(255,150,30,.26)' in word_rule)
check('.jbword 는 글자 폭을 바꾸지 않는다 (font-size·letter-spacing·padding 없음)',
      'font-size' not in word_rule and 'letter-spacing' not in word_rule
      and 'padding' not in word_rule and 'margin' not in word_rule)

face = rule('.jbword::after', V213_CSS)
check('앞면 ::after — 같은 글자(June bee · 빈 대체텍스트 포함) 를 겹쳐 올린다',
      "content:'June bee'" in face and "content:'June bee' / ''" in face)
check('::after 자리 — left:0;top:0;z-index:1;pointer-events:none;white-space:nowrap',
      'position:absolute;left:0;top:0;z-index:1' in face and 'pointer-events:none' in face
      and 'white-space:nowrap' in face)
check('::after 그라데이션 2겹 — 위쪽 반짝 하이라이트 + 꿀벌 골드→앰버',
      face.count('linear-gradient(') == 2 and 'rgba(255,255,255,.86)' in face and 'rgba(255,255,255,0) 48%' in face
      and all(k in face for k in ('#FFE56B', '#FFC72C', '#FF9F12', '#E86A00')))
check('::after 글자 채우기 — background-clip:text · -webkit-text-fill-color:transparent',
      '-webkit-background-clip:text' in face and 'background-clip:text' in face
      and '-webkit-text-fill-color:transparent' in face and 'color:transparent' in face)
check('::after 는 그림자를 다시 그리지 않는다 (text-shadow:none · filter:none)',
      'text-shadow:none' in face and 'filter:none' in face)

dark_word = rule('html[data-theme="dark"] .jbword', V213_CSS)
dark_face = rule('html[data-theme="dark"] .jbword::after', V213_CSS)
check('다크 모드 .jbword — 어두운 바탕용 입체 층(#A05A06→#4A2402) + 앰버 글로우',
      bool(dark_word) and all(k in dark_word for k in ('0 1px 0 #A05A06', '0 2px 0 #844705',
                                                       '0 3px 0 #683604', '0 4px 0 #4A2402'))
      and 'rgba(0,0,0,.60)' in dark_word and 'rgba(255,176,40,.50)' in dark_word)
check('다크 모드 ::after — 더 밝은 골드 그라데이션(#FFF0A0→#FF7A12)',
      bool(dark_face) and all(k in dark_face for k in ('#FFF0A0', '#FFD64A', '#FFAE24', '#FF7A12'))
      and 'rgba(255,255,255,.80)' in dark_face and face != dark_face.replace('html[data-theme="dark"] .jbword::after', ''))
sys_dark = cut('@media (prefers-color-scheme: dark){', '\n  }\n', V213_CSS)
check('시스템 다크 분기 — :root:not([data-theme="light"]) .jbword · ::after',
      ':root:not([data-theme="light"]) .jbword{' in sys_dark
      and ':root:not([data-theme="light"]) .jbword::after{' in sys_dark
      and 'rgba(255,176,40,.50)' in sys_dark and '#FFF0A0' in sys_dark)
# prefers-color-scheme 블록 안의 .jbword 본문이 html[data-theme="dark"] 본문과 같다
sys_w = rule(':root:not([data-theme="light"]) .jbword', V213_CSS)
sys_f = rule(':root:not([data-theme="light"]) .jbword::after', V213_CSS)
def norm(x):
    return re.sub(r'\s+', ' ', x).strip()

check('시스템 다크 값 = data-theme=dark 값과 동일',
      norm(sys_w.replace(':root:not([data-theme="light"]) .jbword', '.jbword'))
      == norm(dark_word.replace('html[data-theme="dark"] .jbword', '.jbword'))
      and norm(sys_f.replace(':root:not([data-theme="light"]) .jbword::after', '.jbword::after'))
      == norm(dark_face.replace('html[data-theme="dark"] .jbword::after', '.jbword::after')))

# ======================================================================
# ③ 🐝 아이콘 · 기존 워드마크 마크업은 그대로
# ======================================================================
print('\n[③ 🐝 아이콘(.jbmark) · 마크업은 그대로]')
m = re.search(r'<div class="brandline">(.*?)</div>', html, re.S)
brandline = m.group(1) if m else ''
check('상단 마크업 그대로 — 🐝 아이콘 + June bee 워드마크',
      '<span class="jblogo"><span class="jbmark">🐝</span><span class="jbword">June <i>bee</i></span></span>' in brandline)
check('v213 CSS 는 .jbmark · .jbtag · .jbtail 을 건드리지 않는다',
      '.jbmark' not in V213_CSS_CODE and '.jbtag' not in V213_CSS_CODE and '.jbtail' not in V213_CSS_CODE
      and '.jblogo' not in V213_CSS_CODE)
mark_rule = rule('.jbmark')
check('🐝 아이콘 타일 규칙 유지 — 주황 그라데이션 · 라운드 9px',
      'linear-gradient(140deg,#FFC24B 0%,#FF8A3D 55%,#FF6A18 100%)' in mark_rule
      and 'border-radius:9px' in mark_rule and 'width:27px;height:27px' in mark_rule)
check('좁은 폰(≤430px) 워드마크 16px 규칙 유지 · v213 는 크기를 덮지 않는다',
      '.jbword{font-size:16px}' in html and 'font-size' not in word_rule)
check('v213 CSS 에 애니메이션 없음 (정적 3D · 배터리 부담 없음)',
      '@keyframes' not in V213_CSS_CODE and 'animation' not in V213_CSS_CODE and 'transition' not in V213_CSS_CODE)

# ======================================================================
print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('v213 모든 검사 통과 ✅')
