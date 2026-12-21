# -*- coding: utf-8 -*-
"""v266 검사 — 첫 화면 안내 버튼 먹통 고침 · 차분한 색 · 위 ✕ + 좌우 스와이프 닫기 · 문구 「구글 API(무료)」

준 2026-12-20 15:53~:
  · "여기서 닫기 눌러도 api 눌러도 창이 사라지지가 않아. 디자인을 손좀 봐야겠당 빨간색 없애고 차분하게 가쟈"
  · "반드시 빼고 구글 api(무료) 바꾸장"
  · "닫기빼고 좌우 넘겨 닫기랑 위에 x로 닫기"

원인: v265 의 v265WireOn(id, ev, fn) 이 $(id) 가 아니라 $('id') 라는 리터럴을 찾아 버튼에 click 이 하나도 안 붙었다
      (v265SetTx 도 같은 실수 — 그래서 v265 문구 번역도 안 됐다).

  python3 tests/v266_first_screen_fix.py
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


def func_src(src, name):
    i = src.find('\n  function ' + name + '(')
    if i >= 0:
        m = re.search(r'\n  (?:function |/\*|\(function|window\.|[A-Za-z_$][\w$]*\s*=)', src[i + 3:])
        j = (i + 3 + m.start()) if m else len(src)
        return src[i:j]
    i = src.find('function ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


print('[① 버전 · 공지 · 문법 · assets]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 310', vc is not None and int(vc.group(1)) == 310, vc.group(1) if vc else '')
check('gradle versionName 1.0.110', vn is not None and vn.group(1) == '1.0.110', vn.group(1) if vn else '')
check('1.0.110 9군데 · 1.0.65 잔존 0 · 폴백/상수 분리 표기',
      html.count('1.0.110') == 9 and html.count('1.0.65') == 0
      and "ver = '1.0.' + '110'" in html and "V265_VERSION = '1.0.' + '110', V265_VERSION_CODE = 310;" in html,
      str(html.count('1.0.110')))
cards = re.findall(r'✨ June bee v266 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v266 공지 카드 7개 국어 · 비한국어 6장 한글 0건 · 한국어에 눌리지 않던/구글 API(무료)/차분한 색',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['눌리지 않던', '구글 API(무료)', '차분한 색']), str(len(cards)))
check('v269 공지가 각 언어 맨 위 · v268 카드 다음 자리 · v267 한국어에 「프로그램을」 문구',
      html.count('✨ June bee v270 ') == 7 and html.count('✨ June bee v268 ') == 7 and html.count('✨ June bee v267 ') == 7 and html.count('✨ June bee v266 ') == 7
      and html.find('✨ June bee v270 ') < html.find('✨ June bee v268 ') < html.find('✨ June bee v267 ') < html.find('✨ June bee v266 ') < html.find('✨ June bee v265 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v310 " % lg) in html for lg in LANGS)
      and '프로그램을 효율적으로 사용하시려면' in re.findall(r'✨ June bee v267 [^<]*</b><span class="ntx">([^<]*)</span>', html)[0])
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        err = 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 모든 <script> 문법 통과 (%d블록)' % len(blocks_js), ok_js, err)
if os.path.exists(ASSETS):
    check('index.html == android/app/src/main/assets/index.html 바이트 일치', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('android/app/src/main/assets/index.html 존재', False, '없음')

print('\n[② 버튼 먹통 원인 — $(id) 리터럴]')
check("v265WireOn · v265SetTx 가 $(id) 로 찾는다 · index.html 전체에 $('id') 리터럴 0",
      'function v265WireOn(id, ev, fn){ var e = $(id); if(e && e.addEventListener) e.addEventListener(ev, fn); return e; }' in html
      and 'function v265SetTx(id, key){ var e = $(id); if(e) e.textContent = v215T(key); }' in html
      and "$('id')" not in html)
check("첫 안내 버튼 연결 — v283WireOn('v283FirstOk', 'click', … → v283FirstOk) · v283WireOn('v283FirstCancel', 'click', … → v265FirstClose) · v265WireOn('v265FirstCloseBtn', 'click', …)",
      "v265WireOn('v283FirstOk', 'click', function(){ v283FirstOk(); });" in html
      and "v265WireOn('v283FirstCancel', 'click', function(){ v265FirstClose(); });" in html
      and "v265WireOn('v265FirstCloseBtn', 'click', function(){ v265FirstClose(); });" in html)

Q_WIRE = r'''
var __got = [];
function $(id){ return { id:id, addEventListener:function(ev, fn){ __got.push(id + ':' + ev); this['on_' + ev] = fn; } }; }
''' + func_src(html, 'v265WireOn') + r'''
v265WireOn('v265FirstCloseBtn', 'click', function(){ return 1; });
v265WireOn('v265FirstApiBtn', 'click', function(){ return 2; });
var __els = {};
function $t(id){ return __els[id] || null; }
function v215T(k){ return 'T:' + k; }
''' + func_src(html, 'v265SetTx').replace("var e = $(id)", "var e = $t(id)") + r'''
__els.v265FirstBox = { textContent:'' };
v265SetTx('v265FirstBox', 'v265FirstMsg');
JSON.stringify({ got:__got, box:__els.v265FirstBox.textContent });
'''
try:
    qw = json.loads(quickjs.Context().eval(Q_WIRE))
except Exception as exc:  # noqa: BLE001
    qw = {}
    print('  quickjs(wire) 오류:', str(exc)[:300])
check("quickjs: v265WireOn 이 인자로 받은 id 의 요소에 리스너를 단다 (전엔 $('id') 라 아무것도 안 붙었다)",
      qw.get('got') == ['v265FirstCloseBtn:click', 'v265FirstApiBtn:click'], str(qw.get('got')))
check('quickjs: v265SetTx 도 인자 id 에 글자를 넣는다', qw.get('box') == 'T:v265FirstMsg', str(qw.get('box')))

print('\n[②b 첫 화면 말고 비서 화면에서 — openAiModal')
ai_src = func_src(html, 'openAiModal')
check('부팅 때 v265FirstShow() 를 부르지 않는다 (첫 화면에 안 뜬다)',
      'try{ v265FirstShow(); }catch(eF){}' not in html and 'v265FirstShow(); }catch(eF1){}' in html)
check('비서 화면 openAiModal — aiModal.hidden = false 바로 다음에 v265FirstShow() (번역기→비서로 넘어가면 처음 한 번 뜬다)',
      "if(aiModal){\n      aiModal.hidden = false;" in ai_src and 'if(typeof v265FirstShow === \'function\') v265FirstShow();' in ai_src
      and ai_src.find('aiModal.hidden = false') < ai_src.find('v265FirstShow();'))

print('\n[③ 차분한 첫 화면 · 위 ✕ · 좌우 스와이프]')
first = cut('id="v265First" role="dialog"', '<!-- ==== v152', html)
check('첫 안내 마크업 — 카드 안 첫 줄에 위 ✕ 버튼(#v265FirstCloseBtn ✕ · aria-label 닫기) · 아래 「✕ 닫기」 버튼 없음 · v283 [취소] / [확인] 두 버튼',
      'id="v265FirstCloseBtn" aria-label="닫기" title="닫기">✕</button>' in first
      and '✕ 닫기</button>' not in first
      and 'id="v283FirstCancel" class="v283firstCancel">취소</button>' in first
      and 'id="v283FirstOk" class="v283firstOk">확인</button>' in first
      and first.find('id="v265FirstCloseBtn"') < first.find('id="v265FirstBox"') < first.find('id="v283FirstCancel"') < first.find('id="v283FirstOk"'))
box = cut('#v265FirstBox{', '}', html)
closecss = cut('#v265FirstCloseBtn{', '}', html)
check('CSS — 박스는 차분한 꿀빛(빨간색 #FF5A1F·#F0442A·#D92662 없음) · 다크 테마 대응',
      'linear-gradient(180deg,#FFF9EC' in box and all(c not in box for c in ['#FF5A1F', '#F0442A', '#D92662'])
      and 'html[data-theme="dark"] #v265FirstBox' in html)
check('CSS — ✕ 는 윗줄(#v265FirstTop) 오른쪽 36px 원 · 🔔 아이콘은 왼쪽 44px 원 · 배경은 차분한 반투명 한 색',
      'width:36px;height:36px' in closecss and 'border-radius:50%' in closecss and 'align-self:flex-end' not in closecss
      and '#v265FirstTop{display:flex;align-items:center;justify-content:space-between}' in html
      and 'width:44px;height:44px' in cut('#v265FirstIcon{', '}', html)
      and 'rgba(10,12,18,.6)' in cut('#v265First{', '}', html))
noticetouch = cut('function v265FirstClose', 'F) 🔑 API 키 한 번에 연결', html)
check('v268 — 첫 안내는 위 ✕ 로만 닫는다: 좌우 스와이프 닫기(v266FirstSwipe) 제거 · 안내 쪽에 touchmove 리스너 없음',
      'v266FirstSwipe' not in html and 'touchmove' not in noticetouch)

print('\n[④ 문구 — 「구글 API(무료)」 · 7개 국어]')
V265T = cut('  var V265_T = {', '  (function(){ for(var k in V265_T)', html)
i = V265T.find('v265FirstMsg:{')
row = brace_from(V265T, i) if i >= 0 else ''
langs = dict(re.findall(r"(?:^|[{,\s])(ko|en|ja|zh|th|vi|es):'((?:[^'\\]|\\.)*)'", row))
check('HTML · i18n — 「프로그램을 효율적으로 사용하시려면 구글 API(무료)를 연결하세요」 (v267: June bee → 프로그램) · 「반드시」 없음',
      'id="v265FirstBox">프로그램을 효율적으로 사용하시려면 구글 API(무료)를 연결하세요</div>' in html
      and '반드시 무료 API' not in html and '반드시' not in row and 'June bee를 효율적으로' not in html
      and langs.get('ko') == '프로그램을 효율적으로 사용하시려면 구글 API(무료)를 연결하세요', langs.get('ko', '')[:40])
check('i18n v265FirstMsg 7개 국어 · 비한국어 한글 0 · 모두 Google API 포함',
      set(langs.keys()) == set(LANGS) and all(not HANGUL.search(v) for k, v in langs.items() if k != 'ko')
      and all('Google API' in v for k, v in langs.items() if k != 'ko'))
check('닫기 버튼은 글자가 아니라 aria-label/title (v265FirstClose 7개 국어 · ✕ 없음) · v265ApplyLang 은 setAttribute 로 넣는다',
      "v265SetTx('v265FirstCloseBtn', 'v265FirstClose')" not in html
      and "cb.setAttribute('aria-label', v215T('v265FirstClose'))" in html
      and "v265FirstClose:{ko:'닫기', en:'Close', ja:'閉じる', zh:'关闭', th:'ปิด', vi:'Đóng', es:'Cerrar'}" in V265T)

print('\n' + '=' * 74)
if fails:
    print('v266 실패 %d / %d' % (len(fails), checks[0]))
    for x in fails:
        print('  -', x)
    sys.exit(1)
print('v266 %d개 검사 전부 통과 ✅' % checks[0])
