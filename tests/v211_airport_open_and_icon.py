# -*- coding: utf-8 -*-
"""v211 검사 — ① 🛫 출발 모드 · 🛬 귀국 모드 공항 혼잡도 창 안 열리던 문제 수정 · ② 🐝 플로팅 꿀벌 아이콘 통일 · ③ #v210AiFooter sticky 제거

준 제보(2026-12-18)
  "공항 혼잡도에 출발모드 귀국모드 눌러도 아무것도 안뜨는데"
  "응. 앱 아이콘 모양을 플러팅 아이컨 모양으로 바꿀 수 있어?"
  추가: #v210AiFooter(여자아이 + 버전 표기)가 sticky 때문에 위 버튼들을 가린다 → static 으로 되돌림

  python3 tests/v211_airport_open_and_icon.py [index.html 경로]
"""
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

import esprima
import quickjs
from PIL import Image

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

ANDROID = os.path.join(ROOT, 'android')
RES = os.path.join(ANDROID, 'app', 'src', 'main', 'res')
GRADLE = os.path.join(ANDROID, 'app', 'build.gradle.kts')
ASSETS = os.path.join(ANDROID, 'app', 'src', 'main', 'assets', 'index.html')
WS = os.path.abspath(os.path.join(ROOT, os.pardir, os.pardir))
ICON512 = os.path.join(WS, 'downloads', 'june-bee-play-store', 'icon-512.png')
FLOAT = os.path.join(ANDROID, 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'FloatingBubbleService.kt')

checks = [0]
fails = []
LANGS = ['en', 'ja', 'zh', 'th', 'vi', 'es']


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-62s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-62s %s' % (name, detail))


def block(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i)
    return src[i:] if j < 0 else src[i:j + len(b)]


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
    return brace_from(src, i) if i >= 0 else ''


def iife_src(src, name):
    i = src.find('(function ' + name + '(')
    if i < 0:
        return ''
    f = brace_from(src, i)
    return src[i:i + len(f) + 4] if f else ''


print('v211 검사 —', path)

# ======================================================================
print('\n[① 공항 모드 열기 — 정적 검사]')
AIR_MODE = func_src(html, 'v210AirOpenMode')
AIR_WIRE = iife_src(html, 'v210AirWire')
check('v210AirOpenMode 가 window.jbTravelHub.apOpenModal 로 연다',
      'jbTravelHub' in AIR_MODE and 'apOpenModal' in AIR_MODE, AIR_MODE[:60].replace('\n', ' '))
AIR_MODE_CODE = re.sub(r'/\*.*?\*/', '', AIR_MODE, flags=re.S)
check('없던 window.jb163 참조 제거', 'window.jb163' not in html and 'jb163.apOpenModal' not in html and 'jb163' not in AIR_MODE_CODE)
refs = set(re.findall(r'window\.(jb[A-Za-z0-9_]+)', html))
assigns = set(re.findall(r'window\.(jb[A-Za-z0-9_]+)\s*=', html))
missing = sorted(r for r in refs if r not in assigns and r != 'jb179Mode')
check('index.html 의 모든 window.jb* 참조가 실제로 정의된다', not missing, str(missing))
check('여행 허브가 apOpenModal 을 window.jbTravelHub 로 내보낸다',
      re.search(r'window\.jbTravelHub\s*=\s*\{', html) is not None
      and 'apOpenModal:v163ApOpenModal' in html)
check('같은 클로저의 v163ApOpenModal 직접 호출 폴백', 'typeof v163ApOpenModal === \'function\'' in AIR_MODE)
check('v210AirWire 가 출발/귀국 버튼에 클릭을 단다',
      "on('v210DepModeBtn', 'click'" in AIR_WIRE and "on('v210RetModeBtn', 'click'" in AIR_WIRE
      and 'v210AirOpenMode(false)' in AIR_WIRE and 'v210AirOpenMode(true)' in AIR_WIRE)
check('v163ApOpenModal 이 #airportModal.hidden=false 부터 실행', 'm.hidden = false' in func_src(html, 'v163ApOpenModal'))

# ======================================================================
print('\n[② DOM 모의(quickjs) — 버튼 클릭 → 창 열림 · 모드 전환 · 예외 0건]')
ids = re.findall(r'<[a-zA-Z][^>]*\bid="([^"]+)"[^>]*>', html)
hidden_ids = []
for tag in re.findall(r'<[a-zA-Z][^>]*>', html):
    m = re.search(r'\bid="([^"]+)"', tag)
    if m and re.search(r'\shidden(?=[\s>=/])', tag):
        hidden_ids.append(m.group(1))

FUNCS = ['v163Esc', 'v163UiLang', 'v163T', 'v163ApName', 'v163ApShort', 'v163ApFind',
         'v163ApListHTML', 'v163ApPaint', 'v163ApSetHint', 'v163ApPaintHint', 'v163ApOpenModal',
         'v179MetaGet', 'v179MetaSave', 'v179TicketNorm', 'v179IsReturnMode', 'v179SetReturnMode',
         'v179ApCodeOf', 'v179ApInfoOf', 'v179AirportSync',
         'v210AirSet', 'v210AirOpenMode']
parts = []
missing_fns = []
for fn in FUNCS:
    f = func_src(html, fn)
    if not f:
        missing_fns.append(fn)
    parts.append(f)
check('검사할 실제 함수 %d개 모두 찾음' % len(FUNCS), not missing_fns, str(missing_fns))

HUB_ARR = block('var HUB_AIRPORTS = [', '];')
parts.append(HUB_ARR)
parts.append("var apCc = '', apLast = null, apBusy = false, apPhoto = '';")
parts.append("var V179_RET_KEY = 'eticket_return';")
parts.append("var apRetCode = '', apRetName = '', v179LinkedFromMeta = false;")

el_setup = []
for i in sorted(set(ids)):
    el_setup.append("__els[%s] = __mkEl(%s, %s);" % (json.dumps(i), json.dumps(i), 'true' if i in set(hidden_ids) else 'false'))

PRE = r'''
var window = globalThis;
var __errors = [];
var __els = {};
var __seq = 0;
function __mkEl(id, hidden){
  var handlers = {}, attrs = {}, cls = {};
  return {
    id:id, hidden:!!hidden, value:'', textContent:'', innerHTML:'', innerText:'', title:'', disabled:false,
    style:{}, dataset:{}, children:[],
    classList:{ add:function(c){ cls[c]=1; }, remove:function(c){ delete cls[c]; },
                toggle:function(c,f){ if(f===undefined){ if(cls[c]) delete cls[c]; else cls[c]=1; } else if(f) cls[c]=1; else delete cls[c]; },
                contains:function(c){ return !!cls[c]; } },
    setAttribute:function(k,v){ attrs[k]=String(v); },
    getAttribute:function(k){ return (k in attrs) ? attrs[k] : null; },
    removeAttribute:function(k){ delete attrs[k]; },
    addEventListener:function(ev,fn){ (handlers[ev]=handlers[ev]||[]).push(fn); },
    removeEventListener:function(ev,fn){ if(handlers[ev]) handlers[ev]=handlers[ev].filter(function(x){ return x!==fn; }); },
    click:function(){ var ev={ type:'click', target:this, currentTarget:this, preventDefault:function(){}, stopPropagation:function(){} };
                      var hs=(handlers.click||[]).slice(); for(var i=0;i<hs.length;i++){ hs[i].call(this, ev); } return true; },
    appendChild:function(c){ this.children.push(c); return c; },
    querySelector:function(){ return null; }, querySelectorAll:function(){ return []; },
    scrollIntoView:function(){}, focus:function(){}, blur:function(){}, closest:function(){ return null; }
  };
}
var __body = __mkEl('__body', false);
var document = {
  getElementById:function(id){ return __els[id] || null; },
  querySelector:function(){ return null; }, querySelectorAll:function(){ return []; },
  createElement:function(tag){ return __mkEl('__new_' + (++__seq), false); },
  addEventListener:function(){}, removeEventListener:function(){},
  documentElement:{ getAttribute:function(k){ return 'ko'; }, setAttribute:function(){} },
  body:__body, hidden:false
};
var localStorage = { _d:{}, getItem:function(k){ return (k in this._d) ? this._d[k] : null; },
  setItem:function(k,v){ this._d[k]=String(v); }, removeItem:function(k){ delete this._d[k]; } };
function $(id){ return document.getElementById(id); }
function jbRequirePro(f){ return true; }
function v157MuteSpeech(){}
function v206AirNoticePaint(){}
function toast(m){ (__calls.toast = __calls.toast || []).push(String(m)); }
var __calls = { open:[], setMode:[], sync:[], paintCard:0, soon:0, applyMode:0, mirror:0, extra:0, errors:[] };
function v163ApPaintCard(){ __calls.paintCard++; return true; }
function v185PaintSoon(){ __calls.soon++; return true; }
function v179ApplyModeUi(){ __calls.applyMode++; return false; }
function v179SyncReturnForm(){ return true; }
function v179MirrorFlights(){ __calls.mirror++; return true; }
function v169AllPaint(){} function v169VaultPaint(){}
function v179Toast(m){}
function v179T(k, d){ return (d == null) ? String(k) : d; }
function v179F(k, vars, d){ return (d == null) ? String(k) : d; }
function v179AirportPaintExtra(){ __calls.extra++; return true; }
''' + '\n'.join(el_setup) + '\n'

# real v179AirportSync 는 이름이 같으므로 진짜 함수를 살리기 위해 스텁하지 않는다 (위 FUNCS 에서 실제 함수를 실행)
POST = r'''
// 실제 앱과 같은 방식으로 내보낸다 (window.jb163 은 없다)
window.jb179 = { setReturnMode:v179SetReturnMode, isReturnMode:v179IsReturnMode, tickets:window.jb179 && window.jb179.tickets };
window.jbTravelHub = { apOpenModal:v163ApOpenModal };
__calls.setReturnMode = [];
(function(){
  var orig = window.jb179.setReturnMode;
  window.jb179.setReturnMode = function(on, silent){ __calls.setMode.push([!!on, !!silent]); return orig(on, silent); };
  var origOpen = window.jbTravelHub.apOpenModal;
  window.jbTravelHub.apOpenModal = function(cc){ __calls.open.push(String(cc == null ? '' : cc)); return origOpen(cc); };
})();
''' + AIR_WIRE + r'''
var out = { steps:[] };
function clickSafe(id){
  var before = __errors.length;
  try{ __els[id].click(); }
  catch(e){ __errors.push(id + ': ' + (e && e.message ? e.message : String(e))); }
  return __errors.length === before;
}
// 0) 처음엔 공항 창이 닫혀 있다
out.modal0 = __els.airportModal.hidden;
out.ret0 = window.jb179.isReturnMode();
// 1) 폴더를 열고 🛫 출발 모드 클릭
__els.v210AirToggle.click();
out.panelAfterToggle = __els.v210AirPanel.classList.contains('open');
out.okDep = clickSafe('v210DepModeBtn');
out.modalDep = __els.airportModal.hidden;
out.retDep = window.jb179.isReturnMode();
out.modeCallsDep = JSON.stringify(__calls.setMode);
out.openCallsDep = JSON.stringify(__calls.open);
out.bodyOpen = __body.classList.contains('airportOpen');
out.panelAfterDep = __els.v210AirPanel.classList.contains('open');
out.ariaAfterToggle = __els.v210AirToggle.getAttribute('aria-expanded');
out.paintCard = __calls.paintCard;
out.soon = __calls.soon;
out.sync = JSON.stringify(__calls.sync);
out.apHint = (__els.airportHint && __els.airportHint.textContent) || '';
out.apKrLen = (__els.airportKr && __els.airportKr.innerHTML) ? __els.airportKr.innerHTML.length : 0;

// 2) 창을 다시 닫고 🛬 귀국 모드 클릭
__els.airportModal.hidden = true;
__body.classList.remove('airportOpen');
__calls.setMode.length = 0; __calls.open.length = 0;
out.okRet = clickSafe('v210RetModeBtn');
out.modalRet = __els.airportModal.hidden;
out.retRet = window.jb179.isReturnMode();
out.modeCallsRet = JSON.stringify(__calls.setMode);
out.openCallsRet = JSON.stringify(__calls.open);
out.bodyOpenRet = __body.classList.contains('airportOpen');

// 3) 허브를 못 읽어도 같은 클로저의 v163ApOpenModal 로 폴백
__els.airportModal.hidden = true; window.jbTravelHub = undefined;
out.okFallback = clickSafe('v210DepModeBtn');
out.modalFallback = __els.airportModal.hidden;

// 4) 다시 출발 모드로 (귀국 → 출발 전환)
__els.airportModal.hidden = true; window.jbTravelHub = { apOpenModal:v163ApOpenModal };
out.okDep2 = clickSafe('v210DepModeBtn');
out.retDep2 = window.jb179.isReturnMode();
out.modalDep2 = __els.airportModal.hidden;

out.errors = __errors.slice();
JSON.stringify(out);
'''

r = {}
try:
    js = PRE + '\n'.join(parts) + '\n' + POST
    esprima.parseScript(PRE + '\n'.join(parts) + '\n' + POST.split("var out = ")[0] if False else js)
    r = json.loads(quickjs.Context().eval(js))
except Exception as exc:
    print('  실행 실패:', str(exc)[:500])

print('   mock:', {k: r.get(k) for k in ('modalDep', 'retDep', 'modalRet', 'retRet', 'errors')})
check('처음엔 #airportModal 닫힘 · 기본 출발 모드', r.get('modal0') is True and r.get('ret0') is False)
check('🛫 출발 모드 클릭 — 예외 0건', r.get('okDep') is True and r.get('errors') == [], str(r.get('errors')))
check('🛫 출발 모드 클릭 — airportModal.hidden === false', r.get('modalDep') is False)
check('🛫 출발 모드 클릭 — 출발 모드(returnMode=false)', r.get('retDep') is False and r.get('modeCallsDep') == '[[false,true]]', str(r.get('modeCallsDep')))
check('🛫 출발 모드 클릭 — 공항 창 열기 1회 · body.airportOpen', r.get('openCallsDep') == '[""]' and r.get('bodyOpen') is True)
check('창을 열면 공항 목록·안내도 채워진다', r.get('apKrLen', 0) > 100 and bool(r.get('apHint')))
check('창을 열면 폴더는 닫힌다 (aria-expanded=false)', r.get('panelAfterDep') is False and r.get('ariaAfterToggle') == 'false')
check('🛬 귀국 모드 클릭 — 예외 0건 · modal open', r.get('okRet') is True and r.get('modalRet') is False and r.get('errors') == [])
check('🛬 귀국 모드 클릭 — 귀국 모드(returnMode=true) 전환', r.get('retRet') is True and r.get('modeCallsRet') == '[[true,true]]', str(r.get('modeCallsRet')))
check('🛬 귀국 모드 클릭 — 공항 창 열기 1회', r.get('openCallsRet') == '[""]' and r.get('bodyOpenRet') is True)
check('window.jbTravelHub 없이도 v163ApOpenModal 직접 호출로 열림', r.get('okFallback') is True and r.get('modalFallback') is False)
check('귀국 모드 → 다시 출발 모드 전환', r.get('okDep2') is True and r.get('retDep2') is False and r.get('modalDep2') is False)
check('DOM 모의 전체 예외 0건', r.get('errors') == [], str(r.get('errors')))

# ======================================================================
print('\n[③ #v210AiFooter — sticky 제거 → 일반 흐름]')
CSS = html[html.index('<style>'):html.index('</style>')]
FOOT_CSS = cut('#v210AiFooter{', '#v210AiFooter #aiTripVer{margin:0}')
check('#v210AiFooter = position:static', '#v210AiFooter{position:static' in FOOT_CSS, FOOT_CSS[:70].replace('\n', ' '))
check('bottom 고정 없음 (bottom:auto · sticky/-20px 없음)',
      'bottom:auto' in FOOT_CSS and 'position:sticky' not in FOOT_CSS and 'bottom:-20px' not in FOOT_CSS and 'z-index:7' not in FOOT_CSS)
check('sticky 고정용 그라데이션 배경 제거', 'linear-gradient' not in FOOT_CSS and 'background:none' in FOOT_CSS)
# v212: 여행자 소녀 애니메이션(#aiTravelWalker) 삭제 — 메인 번역기 푸터와 같은 형식(🐝 Travel Voice · June bee Version 1.0.108)
check('#v210AiFooter 안에 버전 표기 · 여행자 소녀 애니메이션은 삭제',
      html.find('<div id="v210AiFooter">') < html.find('id="aiTripVer"')
      < html.find('</div><!-- /#v210AiFooter -->') and 'id="aiTravelWalker"' not in html
      and 'id="aiTripVer">June bee Version 1.0.108<' in html)
check('v210AiFooter 인라인 sticky 없음 · sticky 규칙이 v210AiFooter 를 가리키지 않는다',
      'style="position:sticky' not in html
      and not re.search(r'[^{}]*#v210AiFooter[^{}]*\{[^}]*position\s*:\s*sticky', CSS))

# ======================================================================
print('\n[④ 플로팅 꿀벌 아이콘 — mipmap PNG · vector · Play 512]')
SIZES = {'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}


def is_yellow(rgb, tol=40):
    r, g, b = rgb[:3]
    return r > 235 and 165 < g < 240 and b < 120


def near(rgb, target, tol=26):
    return all(abs(int(rgb[i]) - target[i]) <= tol for i in range(3))


PRO_RED = (232, 98, 42)
OUTLINE = (59, 42, 0)

for d, px in SIZES.items():
    for nm in ('ic_launcher.png', 'ic_launcher_round.png'):
        fp = os.path.join(RES, 'mipmap-' + d, nm)
        ok = os.path.isfile(fp)
        if not ok:
            check('mipmap-%s/%s' % (d, nm), False, 'missing')
            continue
        im = Image.open(fp).convert('RGBA')
        w, h = im.size
        pix = im.load()
        top = pix[w // 2, 2]
        dark = sum(1 for y in range(h) for x in range(w)
                   if pix[x, y][3] > 200 and near(pix[x, y], OUTLINE, 30))
        pro = sum(1 for y in range(h) for x in range(w)
                  if pix[x, y][3] > 200 and near(pix[x, y], PRO_RED, 14))
        corner = pix[0, 0]
        if 'round' in nm:
            corner_ok = corner[3] < 20
            border = pix[w // 2, int(h * 0.02)]
            bg_ok = is_yellow(border) or near(border, (255, 247, 204), 30)
        else:
            corner_ok = True
            bg_ok = is_yellow(top)
        check('mipmap-%s/%s %dpx' % (d, nm, px),
              (w, h) == (px, px) and bg_ok and corner_ok and dark > px * px * 0.02 and pro == 0,
              'top=%s corner=%s dark=%d pro=%d' % (top, corner, dark, pro))

f512 = Image.open(ICON512).convert('RGBA')
p512 = f512.load()
pro512 = sum(1 for y in range(512) for x in range(512) if near(p512[x, y], PRO_RED, 14))
dark512 = sum(1 for y in range(512) for x in range(512) if near(p512[x, y], OUTLINE, 30))
check('Play icon-512.png 512×512 RGBA 꽉 찬 노란 바탕',
      f512.size == (512, 512) and is_yellow(p512[4, 4]) and is_yellow(p512[256, 8])
      and min(p512[x, y][3] for y in range(0, 512, 16) for x in range(0, 512, 16)) == 255,
      'corner=%s center-top=%s' % (p512[4, 4], p512[256, 8]))
check('Play icon-512.png — 꿀벌 외곽선 있고 PRO 빨간 배지 없음', dark512 > 4000 and pro512 == 0, 'dark=%d pro=%d' % (dark512, pro512))

# old orange icon colour must be gone from the new PNGs
old_orange = sum(1 for y in range(0, 512, 4) for x in range(0, 512, 4) if near(p512[x, y], (255, 106, 24), 18))
check('옛 주황(#FF6A18) 아이콘 색이 남아 있지 않다', old_orange == 0, str(old_orange))

fg_xml = open(os.path.join(RES, 'drawable', 'ic_launcher_foreground.xml'), encoding='utf-8').read()
bg_xml = open(os.path.join(RES, 'drawable', 'ic_launcher_background.xml'), encoding='utf-8').read()
lg_xml = open(os.path.join(RES, 'drawable', 'ic_launcher.xml'), encoding='utf-8').read()
ad_xml = open(os.path.join(RES, 'mipmap-anydpi-v26', 'ic_launcher.xml'), encoding='utf-8').read()
adr_xml = open(os.path.join(RES, 'mipmap-anydpi-v26', 'ic_launcher_round.xml'), encoding='utf-8').read()
check('adaptive foreground — 꿀벌 벡터 (외곽선 #3B2A00 · 날개 #FFFFFF · 몸통 그라데이션)',
      'vector' in fg_xml and '#3B2A00' in fg_xml and '#FFFFFF' in fg_xml and '#FFD93B' in fg_xml and '#FFA21A' in fg_xml)
check('adaptive foreground — clip-path 로 몸통 줄무늬 자름 · PRO 배지(#E8622A) 없음',
      '<clip-path' in fg_xml and 'E8622A' not in fg_xml and '>PRO<' not in fg_xml)
m_scale = re.search(r'android:scaleX="([0-9.]+)"', fg_xml)
m_tx = re.search(r'android:translateX="([0-9.]+)"', fg_xml)
m_ty = re.search(r'android:translateY="([0-9.]+)"', fg_xml)
sc = float(m_scale.group(1)) if m_scale else 0
txv = float(m_tx.group(1)) if m_tx else 0
tyv = float(m_ty.group(1)) if m_ty else 0
# 꿀벌 512 좌표 경계 (날개·더듬이·침 포함) 대략 x 49..463 · y 102..448
x0, x1 = txv + 49 * sc, txv + 463 * sc
y0, y1 = tyv + 102 * sc, tyv + 448 * sc
check('adaptive foreground — 안전 영역(가운데 66dp, 대략 21..87) 안에 들어옴',
      0.10 <= sc <= 0.17 and 21 <= x0 and x1 <= 87 and 21 <= y0 and y1 <= 87,
      'scale=%.3f bbox x %.1f..%.1f y %.1f..%.1f' % (sc, x0, x1, y0, y1))
check('adaptive background — 노란 그라데이션 #FFE36B → #FFD43B → #FFB01F',
      '#FFE36B' in bg_xml and '#FFD43B' in bg_xml and '#FFB01F' in bg_xml and '#FF8A2B' not in bg_xml and '#FF5A1F' not in bg_xml)
check('adaptive icon xml 두 개가 새 background/foreground 를 가리킨다',
      '@drawable/ic_launcher_background' in ad_xml and '@drawable/ic_launcher_foreground' in ad_xml
      and '@drawable/ic_launcher_background' in adr_xml and '@drawable/ic_launcher_foreground' in adr_xml)
check('drawable/ic_launcher.xml 도 새 꿀벌(옛 #FF6A18 제거)', '#FFE36B' in lg_xml and '#3B2A00' in lg_xml and '#FF6A18' not in lg_xml)
for nm, xx in (('foreground', fg_xml), ('background', bg_xml), ('legacy', lg_xml)):
    okxml = True
    try:
        ET.fromstring(xx)
    except Exception:
        okxml = False
    check('vector XML 파싱 — ic_launcher %s' % nm, okxml and xx.count('<vector') == 1)
check('FloatingBubbleService 의 플로팅 아이콘 색(#FFD43B)과 같은 계열의 노란 바탕', '#FFD43B' in bg_xml and '#FFD43B' in open(FLOAT, encoding='utf-8').read())

# ======================================================================
print('\n[⑤ 버전 215 / 1.0.108 · 공지 카드 7개 국어 · assets 일치]')
gradle = open(GRADLE, encoding='utf-8').read()
vc = re.search(r'versionCode\s*=\s*(\d+)', gradle)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', gradle)
check('gradle versionCode 308', vc is not None and int(vc.group(1)) == 308, vc.group(1) if vc else '')
check('gradle versionName 1.0.108', vn is not None and vn.group(1) == '1.0.108', vn.group(1) if vn else '')
check('푸터 1.0.108', '<div class="footver">June bee Version 1.0.108</div>' in html)
check('여행비서 버전 표기 1.0.108', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.108<', html) is not None)
check('appVersion 7개 국어 = 1.0.108', re.search(r"appVersion:\{ko:'June bee Version 1\.0\.108'[^}]*es:'June bee Version 1\.0\.108'\}", html) is not None)
check('v211 공지 카드 7개 국어', html.count('✨ June bee v211') >= 7 and
      all(('June bee v211' in html) for _ in [0]))
for lg, word in (('ko', '업데이트'), ('en', 'update'), ('ja', '更新'), ('zh', '更新'), ('th', 'อัปเดต'), ('vi', 'cập nhật'), ('es', 'actualización')):
    check('v211 공지 카드 — %s (%s)' % (lg, word), ('June bee v211 %s</b>' % word) in html)
check('v211 공지에 세 가지 수정이 모두 적혀 있다',
      all(k in html for k in ('출발 모드', '플레이 스토어 아이콘', '여자아이')))
check('assets/index.html == index.html 바이트 일치',
      os.path.isfile(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# ======================================================================
print('\n[⑥ v211 UI — 중간 3칸 원형 아이콘 · 라이트/다크 배경화면]')
V211CSS = cut('/* ==== v211 🎨 UI 다듬기', '/* ==== /v211 🎨 UI 다듬기')
check('v211 CSS 블록 존재 · #aiPhotoGrid 에 v211circle 클래스',
      bool(V211CSS) and 'id="aiPhotoGrid" class="v178liveonly v180core v211circle"' in html)
# v214: 위쪽 3열 허브(.v205rficon 등 96px · 48px)와 똑같은 크기·비율로 확대
check('3열 원형 아이콘 버튼 — 96px 원형 .aigicon · 둥근 테두리 (v214: 허브와 같은 96px · 48px)',
      '#aiPhotoGrid.v211circle .aigicon{' in V211CSS and 'width:96px;height:96px' in V211CSS
      and 'font-size:48px' in V211CSS
      and 'border-radius:999px' in V211CSS and 'border:2.5px solid' in V211CSS
      and 'width:96px;height:96px;border:2.5px solid #16a34a' in html
      and 'font-size:48px;line-height:1;transform:rotate(0deg)' in html)
check('네모 카드 → 투명 버튼 + 아래 라벨 (테두리·카드 배경 제거)',
      'background:transparent;box-shadow:none' in V211CSS and 'aspect-ratio:auto;min-height:0' in V211CSS
      and '#aiPhotoGrid.v211circle .aiglab{display:block' in V211CSS)
check('세 칸 고유 그라데이션 — 라이브 로즈 · 입국심사 틸 · 대중교통 인디고',
      all(k in V211CSS for k in ('#e11d48', '#0d9488', '#4f46e5'))
      and V211CSS.count('radial-gradient(circle at 32% 26%') >= 6)
check('입국심사 한꺼번에 보기 PRO 배지 유지 (원형 위 오른쪽 · 96px 기준 48px)',
      "#aiPhotoGrid.v211circle #hubViewerBtn::after{content:'PRO'" in V211CSS
      and 'right:calc(50% - 48px)' in V211CSS)
check('다크 모드 원형 색 · 라벨 가독성 (var(--ink))',
      'html[data-theme="dark"] #aiPhotoGrid.v211circle #aiLiveBtn .aigicon' in V211CSS
      and 'html[data-theme="dark"] #aiPhotoGrid.v211circle .aiglab' in V211CSS)
check('좁은 폰(360px 이하) 원형 76px (허브 76px 와 같음)', 'width:76px;height:76px;font-size:38px' in V211CSS)
check('라이트 모드 — 따뜻한 크림·아이보리 #FBF6EC + 골드·스카이 파스텔 라디얼',
      '--bg:#FBF6EC' in html and 'body,#aiModal{background-color:var(--bg)' in V211CSS
      and 'radial-gradient(1100px 640px at 10% -8%,rgba(255,206,84,.34)' in V211CSS
      and 'radial-gradient(920px 640px at 104% 4%,rgba(125,196,255,.30)' in V211CSS)
check('다크 모드 — 딥 슬레이트/네이비 #0B1220 · 카드 #151C2A · 테두리 #263248',
      '--bg:#0B1220' in html and '--card:#151C2A' in html and '--line:#263248' in html)
check('다크 모드 글로우 — 앰버 · 블루 라디얼 + 시스템 다크 분기',
      'html[data-theme="dark"] body,html[data-theme="dark"] #aiModal' in V211CSS
      and 'rgba(255,176,32,.20)' in V211CSS and 'rgba(56,132,255,.24)' in V211CSS
      and ':root:not([data-theme="light"]) body,:root:not([data-theme="light"]) #aiModal' in V211CSS)
check('가독성 토큰 유지 — 라이트 잉크 #16181D · 다크 잉크 #F4F6FA',
      '--ink:#16181D' in html and '--ink:#F4F6FA' in html)
check('v211 공지에 원형 아이콘 · 배경화면 변경도 안내', '동그란 원형 아이콘' in html and '배경화면' in html)

# ======================================================================
print('\n[⑦ v211 번역기 책갈피 — 대화는 오른쪽 · 탭 전용 / 여행 비서는 위로]')
check('#swipeHintLeft 오른쪽 배치 CSS (#swipeHintLeft{left:auto;right:0...})',
      '#swipeHintLeft{left:auto;right:0' in V211CSS and '#swipeHintLeft .sharrow{display:inline-block;transform:rotate(180deg)' in V211CSS)
_lm = html[html.index('id="swipeHintLeft"') - 300:html.index('id="swipeHintLeft"') + 400]
check('#swipeHintLeft 마크업은 그대로 (탭으로 열림 · 안내 문구 갱신)',
      'class="swipehint left" id="swipeHintLeft"' in html and '누르면 AI 음성 대화가 열려요' in html
      and '왼쪽에서 오른쪽으로 밀면' not in _lm)
check('shLeftAria 7개 국어 = 누르면 열림 (스와이프 문구 제거)',
      "shLeftAria:{ko:'누르면 AI 음성 대화가 열려요'" in html and 'Swipe left to right for AI voice talk' not in html)
check('여행 비서 CSS 기본 자리도 위로 (top:46%)', '.v178assist{position:fixed;right:0;top:46%' in html)
check('v178PlaceSideTabs — v258/v263: 비서 슬라이더는 위 110px~아래 84px · › 대화 버튼은 왼쪽 가장자리 세로 가운데(반 높이)',
      'V233_TAB_BOTTOM = 84' in html and 'V233_ASSIST_TOP = 110' in html
      and 'var tCenter = Math.round(h / 2);' in func_src(html, 'v178PlaceSideTabs')
      and 'var aBottom = h - V233_TAB_BOTTOM;' in func_src(html, 'v178PlaceSideTabs')
      and 'left.style.top = tCenter' in func_src(html, 'v178PlaceSideTabs')
      and 'assist.style.top = aCenter' in func_src(html, 'v178PlaceSideTabs'))

# ① aiSwipeFire — 왼쪽→오른쪽(대화) 스와이프는 아무것도 열지 않는다 · 오른쪽→왼쪽은 여행 비서 (기존)
SW = r'''
var aiSwipeMode = 'open', aiSwipeFired = false, aiSwipeArmed = true;
var __voice = 0, __ai = 0, __close = 0;
function aiSwipeOpenVoice(){ __voice++; return true; }
function aiSwipeOpenAssistant(){ __ai++; return true; }
function closeAiModal(){ __close++; return true; }
var out = {};
out.right = aiSwipeFire('right');
out.voiceAfterRight = __voice; out.aiAfterRight = __ai;
aiSwipeFired = false; aiSwipeArmed = true; aiSwipeMode = 'open';
out.left = aiSwipeFire('left');
out.aiAfterLeft = __ai;
aiSwipeFired = false; aiSwipeArmed = true; aiSwipeMode = 'close';
out.closeLeft = aiSwipeFire('left');
out.closeAfter = __close;
JSON.stringify(out);
'''
swr = {}
try:
    swjs = func_src(html, 'aiSwipeFire') + '\n' + SW
    esprima.parseScript(swjs)
    swr = json.loads(quickjs.Context().eval(swjs))
except Exception as exc:
    print('  swipe 실행 실패:', str(exc)[:300])
check('v263: 왼쪽→오른쪽 스와이프로 AI 대화가 열린다 (dir right → aiSwipeOpenVoice)', swr.get('right') == 'right' and swr.get('voiceAfterRight') == 1, str(swr.get('right')))
check('v283: 번역기에서 오른쪽→왼쪽 스와이프는 여행 비서를 연다 (3단 순환 · AI 대화는 왼쪽→오른쪽만)', swr.get('left') == 'assistant' and swr.get('aiAfterLeft') == 1, str(swr.get('left')))
check('여행 비서에서 왼쪽 스와이프 = 닫기 (기존)', swr.get('closeLeft') == 'close-assistant' and swr.get('closeAfter') == 1)

# ② swipeHintTap('left') — 탭으로만 대화가 열린다
SW2 = r'''
var __voice = 0;
function aiSwipeOpenVoice(){ __voice++; return true; }
function aiSwipeOpenTransit(){}
function paintSwipeHints(){ return false; }
var out = {};
out.tap = swipeHintTap('left');
out.voice = __voice;
JSON.stringify(out);
'''
sw2 = {}
try:
    js2 = func_src(html, 'swipeHintTap') + '\n' + SW2
    sw2 = json.loads(quickjs.Context().eval(js2))
except Exception as exc:
    print('  tap 실행 실패:', str(exc)[:300])
check('탭(click)으로는 대화가 열린다 (swipeHintTap left → voice)', sw2.get('tap') == 'voice' and sw2.get('voice') == 1, str(sw2))

# ③ v178PlaceSideTabs — 실제 계산 (v224): 비서 슬라이더 위쪽 12%~40% · 대화 버튼 가운데 50% · 겹침 없음
PLACE = r'''
var window = globalThis; window.innerHeight = 800; window.addEventListener = function(){};
var V178_TAB_H = 96, V178_TAB_GAP = 36, V178_ASSIST_H = 168;
var V233_TAB_BOTTOM = 84, V233_ASSIST_TOP = 110, V233_ASSIST_GAP = 10;
var __style = { swipeHintLeft:{}, swipeHintRight:{}, swipeHintTransit:{} };
function v178El(id){ return (__style[id] ? { style: __style[id], hidden:false } : null); }
function setTimeout(){ return 0; }
''' + func_src(html, 'v178PlaceSideTabs') + r'''
var out = {};
out.ret = v178PlaceSideTabs();
out.leftTop = parseFloat(__style.swipeHintLeft.top);
out.assistTop = parseFloat(__style.swipeHintRight.top);
out.assistH = parseFloat(__style.swipeHintRight.height);
JSON.stringify(out);
'''
pl = {}
try:
    esprima.parseScript(PLACE)
    pl = json.loads(quickjs.Context().eval(PLACE))
except Exception as exc:
    print('  place 실행 실패:', str(exc)[:300])
lt, at, ah = pl.get('leftTop'), pl.get('assistTop'), pl.get('assistH')
# v258/v263: h=800 → 비서 슬라이더 110..716 (가운데 413 · 길이 606) · › 대화 버튼은 왼쪽 가장자리 세로 가운데 400 (352..448)
check('v258 비서 슬라이더 — 위 110px 부터 화면 아래 84px 까지 (가운데 413 · 길이 606)', at is not None and abs(at - 413) < 0.01 and ah is not None and abs(ah - 606) < 0.01,
      'top %s · h %s' % (at, ah))
check('v258 대화 / AI 버튼 — 왼쪽 가장자리 세로 가운데 (가운데 400)', lt is not None and abs(lt - 400) < 0.01 and lt - 48 >= 0 and lt + 48 <= 800, str(lt))
check('비서 슬라이더(오른쪽 가장자리 110~716)와 대화 버튼(왼쪽 가장자리 352~448)은 서로 다른 쪽이라 겹치지 않는다', at is not None and lt is not None and ah is not None
      and '#swipeHintLeft{left:0;right:auto;top:50%' in html and '.v178assist{position:fixed;right:0;' in html,
      'assist %s..%s · left %s..%s' % (at - ah/2, at + ah/2, lt - 48, lt + 48))
check('슬림 엣지 — 대화 width:14px · height:96px · 화면 끝에 붙음(right:0)',
      '#swipeHintLeft{left:auto;right:0;width:14px;min-width:14px;height:96px;min-height:96px' in V211CSS
      and 'border-radius:12px 0 0 12px;border-right:0' in V211CSS)
check('슬림 엣지 — 비서(width:14px · height:168px · v210 18×144 보다 길고 얇음)',
      '.v178assist{width:14px;height:168px' in V211CSS and 'V178_TAB_H = 96' in html and 'V178_ASSIST_H = 168' in html)
check('글씨 라벨 숨김 — .shlabel · .v178alabel display:none',
      '#swipeHintLeft .shlabel{display:none}' in V211CSS and '.v178assist .v178alabel{display:none}' in V211CSS)
check('접근성 aria-label · title 유지', 'aria-label="누르면 AI 음성 대화가 열려요"' in html
      and 'aria-label="잡아서 왼쪽으로 밀면 여행 비서"' in html and 'title="잡아서 왼쪽으로 밀면 여행 비서"' in html)

# ======================================================================
print('\n[⑧ v211 여행 비서 상단 헤더 — ⚙️ 설정만 남기고 번역기로 · ✕ 닫기 삭제]')
AIMK = cut('<div class="promodal" id="aiModal" hidden>', '<p id="aiContext">')
AIHEAD = cut('<div class="aihead">', '</div>', AIMK)
check('#aiModal 헤더 — ⚙️ 설정 + v240 💎 Pro 링크 + v265 🎨 배경 세 버튼', AIHEAD.count('<button') == 3 and 'id="aiSettingsBtn"' in AIHEAD and 'id="v240AiProLink"' in AIHEAD and 'id="v265BgBtn"' in AIHEAD)
check('🎙️ 번역기로(#v175ToTranslator) · ✕ 닫기(#aiCloseBtn) 삭제',
      'id="v175ToTranslator"' not in AIMK and 'id="aiCloseBtn"' not in AIMK
      and 'id="v175ToTranslator"' not in html and 'id="aiCloseBtn"' not in html)
check('없어진 #aiCloseBtn 배선은 null 가드 (부팅 예외 방지)',
      "if(aiCloseBtn) aiCloseBtn.addEventListener('click', closeAiModal);" in html
      and "aiCloseBtn.addEventListener('click', closeAiModal);\n" not in html)
check('뒤로 가기·스와이프로 비서 닫기 유지 — V178_LAYERS aiModal · v178HandleBack',
      "id:'aiModal',       close:function(){ try{ closeAiModal(); }catch(e){} }" in html
      and 'function v178HandleBack()' in html and "'touchstart', v178SwipeBegin" in html)

CLOSE = r'''
var window = globalThis;
var document = { body: { classList: { add:function(){}, remove:function(){} } } };
var __els = { aiModal:{ hidden:false, id:'aiModal' }, aiSettingsBox:{hidden:true}, aiMenuBox:{hidden:true}, aiLiveBox:{hidden:true}, aiResultBox:{hidden:true} };
function v178El(id){ return __els[id] || null; }
var __closed = 0;
function closeAiModal(){ __closed++; __els.aiModal.hidden = true; return true; }
function aiShowMain(){} function stopAiLive(){}
var v178SwStart = null;
''' + block('  var V178_LAYERS = [', '  ];') + func_src(html, 'closeV171ViewerSafe') + func_src(html, 'v178TopLayer') + func_src(html, 'v178CloseLayer') + func_src(html, 'v178BodyClass') + func_src(html, 'v178AiInnerClose') + func_src(html, 'v178HandleBack') + func_src(html, 'v178SwipeEnd') + r'''
var out = {};
__els.aiModal.hidden = false;
out.back = v178HandleBack();
out.afterBack = __els.aiModal.hidden;
out.closedByBack = __closed;
__els.aiModal.hidden = false;
v178SwStart = { x:100, y:300, ms:(new Date()).getTime(), id:'aiModal' };
out.swipe = v178SwipeEnd({ changedTouches:[{ clientX:220, clientY:302 }] });
out.afterSwipe = __els.aiModal.hidden;
JSON.stringify(out);
'''
cl = {}
try:
    esprima.parseScript(CLOSE)
    cl = json.loads(quickjs.Context().eval(CLOSE))
except Exception as exc:
    print('  close 실행 실패:', str(exc)[:300])
check('안드로이드 뒤로 가기 → 여행 비서 닫힘 (closeAiModal)', cl.get('back') is True and cl.get('afterBack') is True and cl.get('closedByBack') == 1, str(cl))
check('오른쪽으로 밀기 스와이프 → 여행 비서 닫힘 (v178SwipeEnd)', cl.get('swipe') == 'right' and cl.get('afterSwipe') is True, str(cl))

# ======================================================================
print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('v211 모든 검사 통과 ✅')
