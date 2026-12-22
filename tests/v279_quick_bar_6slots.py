# -*- coding: utf-8 -*-
"""v279 검사 — ⚡ 하단 바 바로가기 6칸 확장 (고정 📷 카메라 1개 + 바로가기 최대 5개)

준 2026-12-20:
  · "번역기 아래에 바로 가기 버튼. ... 옆에 좌우 공간이 6개까지 들어갈 수 있겠네. 그러면 ... 6개로 들어가게 해 줄 설정을 바꿔 줄래?"
  · "일단 네가 생각해서 중요하다고 생각하는 거 먼저 넣어 놔. 나중에 기능 다 살펴본 뒤에 수정할게."

  · V269_KEY 'jb279_quick_row_v1' (jb273_quick_row_v1 에서 분리 — 새 기본 5개가 바로 적용)
  · V269_MAX 5 (기존 3) · 고정 📷 카메라 1개 포함 총 6칸
  · V269_DEF ['alltools', 'airport', 'prep', 'taxi', 'fx']
    — 기존 3개(전체 메뉴 · 공항 혼잡도 · 출국준비서류) + 여행 중 자주 쓰는 택시 · 환율
  · 7개 국어 v269PickHint · v269Full 최대 5개 · v269Toggle 폴백 토스트 5개까지
  · CSS 6칸 균등(flex:1 1 0 · min-width:0 · #v269QuickRow display:contents) · 42px 원형 유지 + ≤330px 보정
  · 버전 279 / 1.0.124 · 최상단 v279 공지 7개 국어 · esprima · assets 바이트 일치

  python3 tests/v279_quick_bar_6slots.py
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


def func_src(name):
    i = html.find('\n  function ' + name + '(')
    if i < 0:
        return ''
    j = html.find('\n  function ', i + 5)
    k = html.find('\n  (function ', i + 5)
    ends = [x for x in [j, k, len(html)] if x > 0]
    return html[i:min(ends)]


print('[① 버전 279 / 1.0.124 · 최상단 v279 공지 7개 국어 · 문법 · assets]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 324 · versionName 1.0.124',
      vc is not None and int(vc.group(1)) == 324 and vn is not None and vn.group(1) == '1.0.124',
      (vc.group(1) if vc else '') + ' / ' + (vn.group(1) if vn else ''))
check('1.0.124 정확히 9군데 (푸터·여행비서·appVersion 7) · 1.0.78 잔존 0 · 버전 폴백/상수 분리',
      html.count('1.0.124') == 9 and html.count('1.0.78') == 0
      and "ver = '1.0.' + '124'" in html and "var V265_VERSION = '1.0.' + '124', V265_VERSION_CODE = 324;" in html,
      str(html.count('1.0.124')))
cards = re.findall(r'✨ June bee v279 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v279 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 5개/6칸/택시/환율/카메라',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['5개', '6칸', '택시', '환율', '카메라']), str(len(cards)))
check('v280 공지가 각 언어 맨 위 · 그 아래 v279·v278·v277 카드 그대로 7개 국어 · 순서 v280 < v279 < v278 < v277',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v324 " % lg) in html for lg in LANGS)
      and html.count('🍽️ June bee v285 ') == 7 and html.count('✨ June bee v279 업데이트') == 7
      and html.count('✨ June bee v278 업데이트') == 7 and html.count('✨ June bee v277 업데이트') == 7
      and html.find('🍽️ June bee v285 ') < html.find('✨ June bee v279 업데이트') < html.find('✨ June bee v278 업데이트') < html.find('✨ June bee v277 업데이트'))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:  # noqa: BLE001
        ok_js = False
        err = 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 모든 <script> 문법 통과 (%d블록)' % len(blocks_js), ok_js, err)
if os.path.exists(ASSETS):
    check('index.html == android/app/src/main/assets/index.html 바이트 일치', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('android/app/src/main/assets/index.html 존재', False, '없음')

print('\n[② 설정 — V269_KEY · V269_MAX 5 · 기본 5개(alltools·airport·prep·taxi·fx)]')
check('v287 — V269_KEY jb287_quick_row_v1 · V269_MAX 3 · V269_DEF 3개 (고정 📷+🗺️ 포함 5칸)',
      "var V269_KEY = 'jb287_quick_row_v1';" in html and 'var V269_MAX = 3;' in html
      and "var V269_DEF = ['alltools', 'airport', 'prep'];" in html,
      'key/max/def')
check('예전 키 jb273·jb279·jb286 는 V269_KEY 선언에 없음 (v287 새 기본 3개가 바로 적용)',
      "var V269_KEY = 'jb273_quick_row_v1'" not in html and "var V269_KEY = 'jb279_quick_row_v1'" not in html and "var V269_KEY = 'jb286_quick_row_v1'" not in html and "jb287_quick_row_v1" in html)
items = re.findall(r"\{ id:'(\w+)',\s+ico:'([^']+)',\s+k:'(\w+)'", cut('var V269_ITEMS = [', '];', html))
check('후보 13개 그대로 — taxi 는 v234RunTool(\'taxi\') · fx 는 v234RunTool(\'fx\') · cam/album 없음(고정 📷 폴더)',
      len(items) == 13 and [x[0] for x in items] == ['alltools', 'airport', 'prep', 'live', 'diary', 'call', 'viewer', 'transit', 'taxi', 'fx', 'sos', 'nearby', 'michelin']
      and "id:'taxi'" in html and "window.v234RunTool('taxi')" in html
      and "id:'fx'" in html and "window.v234RunTool('fx')" in html
      and 'cam' not in [x[0] for x in items] and 'album' not in [x[0] for x in items],
      str(len(items)))
check('V269_ITEMS taxi·fx 아이콘 = 🚕·💱',
      any(x[0] == 'taxi' and x[1] == '🚕' for x in items) and any(x[0] == 'fx' and x[1] == '💱' for x in items))

print('\n[③ 7개 국어 안내 문구 — 최대 5개 · 3 잔존 없음]')
for k, must in [('v269PickHint', '최대 3개'), ('v269Full', '3개까지')]:
    row = cut('    ' + k + ':{', '},', html)
    langs = re.findall(r"(?:^|[{,\s])(ko|en|ja|zh|th|vi|es):'((?:[^'\\]|\\.)*)'", row)
    d = dict(langs)
    ok = set(d.keys()) == set(LANGS) and all(d.get(l) for l in LANGS)
    check('%s — 7개 국어 · 비한국어 한글 0' % k, ok and not any(HANGUL.search(d[l]) for l in LANGS[1:]), str(len(d)))
    check('%s — 모든 언어에 3 반영 · 4 잔존 없음 (한국어에 「%s」)' % (k, must),
          all('3' in d[l] for l in LANGS if d.get(l)) and not any('4' in d[l] for l in LANGS if d.get(l))
          and must in d.get('ko', ''), str([d[l] for l in LANGS if d.get(l) and '3' not in d[l]]))
check('v269Toggle 전체 토스트 폴백도 3개까지 (4개까지 잔존 0)',
      "toast(v269T('v269Full', '바로가기는 3개까지 넣을 수 있어요'))" in html and "바로가기는 4개까지" not in html)

print('\n[④ quickjs — 기본 5개 렌더 · 6번째 추가 거부 · 1개 빼면 ＋ 표시 · 최대 5개 정리]')
block = html[html.find('  var V269_KEY'):html.find('  var V269_T = {')]
Q = r'''
var __ls = {};
var localStorage = { getItem:function(k){ return __ls[k]===undefined?null:__ls[k]; }, setItem:function(k,v){ __ls[k]=String(v); } };
var __toasts = [];
function toast(m){ __toasts.push(String(m)); }
var __row = { innerHTML:'' };
var __grid = { innerHTML:'' };
function $(id){ if(id === 'v269QuickRow') return __row; if(id === 'v269PickerGrid') return __grid; return null; }
function v215T(k){ return k; }
function v234T(k){ return k; }
''' + block + '\n' + '\n'.join(func_src(n) for n in ['v269Esc', 'v269Item', 'v269T', 'v269Lab', 'v269Load', 'v269Save', 'v269Render', 'v269PickerPaint', 'v269Toggle', 'v269Remove']) + r'''
var out = {};
out.def = v269Load();
out.max = V269_MAX;
out.key = V269_KEY;
v269Render();
out.html0 = __row.innerHTML;
out.fullT1 = v269Toggle('live');
out.fullToast = __toasts[__toasts.length - 1] || '';
out.afterFull = v269Load();
out.htmlAfterFull = __row.innerHTML;
out.r1 = v269Remove('prep');
out.afterR1 = v269Load();
out.htmlAfterR1 = __row.innerHTML;
out.t2 = v269Toggle('live');
out.afterT2 = v269Load();
out.htmlAfterT2 = __row.innerHTML;
out.t3 = v269Toggle('live');
out.afterT3 = v269Load();
out.htmlAfterT3 = __row.innerHTML;
out.r2 = v269Remove('nope');
__ls[V269_KEY] = JSON.stringify(['live','bogus','live','diary','call','viewer','taxi','fx']);
out.clean = v269Load();
var __ls2 = {};
out.oldKeyIgnored = (function(){
  var old = {}; old['jb273_quick_row_v1'] = JSON.stringify(['live','diary','call']);
  var saved = __ls; __ls = old; var d = v269Load(); __ls = saved; return d;
})();
JSON.stringify(out);
'''
try:
    q = json.loads(quickjs.Context().eval(Q))
except Exception as exc:  # noqa: BLE001
    q = {}
    print('  quickjs(v279) 오류:', str(exc)[:300])
check('V269_MAX 3 · V269_KEY jb287_quick_row_v1 · 저장 없으면 기본 3개 [alltools, airport, prep]',
      q.get('max') == 3 and q.get('key') == 'jb287_quick_row_v1'
      and q.get('def') == ['alltools', 'airport', 'prep'], str(q.get('def')))
h0 = q.get('html0') or ''
runs0 = re.findall(r'data-v269-run="(\w+)"', h0)
check('기본 렌더 — 3개 버튼(alltools·airport·prep) · ＋ 버튼 없음 · prep 아이콘 스타일 클래스',
      runs0 == ['alltools', 'airport', 'prep'] and 'v269AddBtn' not in h0
      and 'v273i-prep' in h0, str(runs0))
check('가득 찬 3개에서 4번째 추가(toggle live) 거부 → false · 「3개까지」 토스트 · 목록 그대로 3개',
      q.get('fullT1') is False and '3개까지' in (q.get('fullToast') or '')
      and q.get('afterFull') == ['alltools', 'airport', 'prep'], str(q.get('fullToast')))
h1 = q.get('htmlAfterR1') or ''
runs1 = re.findall(r'data-v269-run="(\w+)"', h1)
check('1개 빼면(remove prep) → 2개 [alltools, airport] · ＋ 버튼(#v269AddBtn) 표시',
      q.get('r1') is True and q.get('afterR1') == ['alltools', 'airport']
      and runs1 == ['alltools', 'airport'] and 'id="v269AddBtn"' in h1, str(q.get('afterR1')))
h2 = q.get('htmlAfterT2') or ''
runs2 = re.findall(r'data-v269-run="(\w+)"', h2)
check('다시 toggle live → 3개로 채워지고 ＋ 버튼 사라짐 [alltools, airport, live]',
      q.get('t2') is True and q.get('afterT2') == ['alltools', 'airport', 'live']
      and runs2 == ['alltools', 'airport', 'live'] and 'v269AddBtn' not in h2, str(q.get('afterT2')))
check('이미 있는 live 를 다시 toggle → 빠짐(2개) · 없는 id remove → false',
      q.get('t3') is True and q.get('afterT3') == ['alltools', 'airport']
      and q.get('r2') is False, str(q.get('afterT3')))
check('저장 목록 정리 — 모르는 id·중복 버리고 최대 3개만 ([live, diary, call])',
      q.get('clean') == ['live', 'diary', 'call'], str(q.get('clean')))
check('예전 저장 키 jb273_quick_row_v1 은 무시하고 새 기본 3개를 쓴다',
      q.get('oldKeyIgnored') == ['alltools', 'airport', 'prep'], str(q.get('oldKeyIgnored')))

print('\n[⑤ CSS · 마크업 — 6칸 균등 배치 · 42px 원형 · 카메라 폴더 · 택시/환율 아이콘]')
check('6칸 균등 — #v269QuickRow display:contents · #v269CamBar 와 .v269qbtn 모두 flex:1 1 0 · min-width:0',
      '#bottomToolsBar #v269QuickRow{display:contents}' in html
      and '#bottomToolsBar > #v269CamBar,' in html
      and '#bottomToolsBar > #v269QuickRow > .v269qbtn{flex:1 1 0;min-width:0;width:auto;height:56px;margin:0;' in html
      and cut('#bottomToolsBar > #v269CamBar,', '}', html).endswith('display:flex;align-items:center;justify-content:center'))
check('v286 52px 원형 확대(52×5=260px + padding 16px ≤ 360px 여유 84px) · ≤330px 에서만 46px 보정',
      '#bottomToolsBar .v269qbtn .v269qico{width:52px;height:52px;font-size:26px}' in html
      and '.v269qico[class*="v273i-"]{display:flex;align-items:center;justify-content:center;width:52px;height:52px;border-radius:50%;border:1.5px solid var(--v273b,#d7d3c8);font-size:26px;' in html
      and '@media (max-width:330px){#bottomToolsBar .v269qbtn .v269qico{width:46px;height:46px;font-size:23px}}' in html
      and 5 * 52 + 16 <= 360)
v279css = cut('/* ==== v279 🧩', '/* ==== /v279 ==== */', html)
check('v279 CSS 블록 존재', len(v279css) > 100 and '6칸 균등' in v279css, str(len(v279css)))
check('택시·환율 비서 아이콘 스타일 — 라이트/다크 모두 존재 (.v273i-taxi · .v273i-fx)',
      '.v269qico.v273i-taxi{--v273c1:#fefce8;--v273c2:#fef08a;--v273c3:#eab308;--v273b:#ca8a04}' in html
      and '.v269qico.v273i-fx{--v273c1:#f0fdf4;--v273c2:#bbf7d0;--v273c3:#16a34a;--v273b:#16a34a}' in html
      and 'html[data-theme="dark"] .v269qico.v273i-taxi{' in html
      and 'html[data-theme="dark"] .v269qico.v273i-fx{' in html)
check('카메라 고정 폴더 그대로 — #v269CamBtn · #v269CamFolder(카메라·앨범·낙서장·녹음기) · 펼침 .on 260px/폭 제한 · v273camopen',
      'id="v269CamBtn"' in html and 'class="v269qbtn v273camfixed"' in html and 'aria-controls="v269CamFolder"' in html
      and 'id="v269CamFolder"' in html and 'id="v269CamItem"' in html and 'id="v269AlbumItem"' in html
      and 'id="v269PadItem"' in html and 'id="v269RecItem"' in html
      and '#v269CamFolder.on{max-width:min(300px,calc(100vw - 64px));opacity:1;margin-left:0}' in html
      and '#bottomToolsBar.v273camopen #v269QuickRow .v269qbtn{display:none}' in html
      and '#bottomToolsBar.v273camopen > #v269CamBar{flex:1 1 100%}' in html
      and "syncBar(on);" in html)
check('＋ 버튼은 5개 미만일 때만 · 꾹 눌러 끌어내면 삭제(380ms armed · 24px) · 숨기기/복구 탭(⌄/⌃) 유지',
      'if(arr.length < V269_MAX){' in html and 'id="v269AddBtn"' in html
      and '}, 380);' in html and '>= 24' in html and 'v269Remove(d.id)' in html
      and 'id="v274BarHideBtn"' in html and 'id="v274BarShowBtn"' in html)

print('\n' + '=' * 74)
if fails:
    print('v279 실패 %d / %d' % (len(fails), checks[0]))
    for x in fails:
        print('  -', x)
    sys.exit(1)
print('v279 %d개 검사 전부 통과 ✅' % checks[0])
