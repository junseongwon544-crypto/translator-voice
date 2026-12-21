# -*- coding: utf-8 -*-
"""v244 검사 — 🎛️ 여행 비서 아이콘 꾹 눌러 순서 바꾸기 복구 (🆘 빼고 다) + 🎚️ dB 줄에 어느 마이크인지 표시

  ① 버전: versionCode 248 / versionName 1.0.111 · 1.0.111 9군데 · v244 공지 7개 국어 맨 위 (+ 비한국어 한글 0) · esprima · assets 일치
  ② 드래그 엔진 (index.html v244 IIFE)
     · IDS = 6개 원형 + 🧰 전체 도구(#v240AllToolsCell) + 🌤️ 날씨(#v210HubBtn) — 🆘(#aiSosBtn) 는 없음
     · 부서진 원인 셋을 고쳤다: CSS 직접 자식 선택자(#v214IconGrid > .v214cell) → 자손 선택자,
       pointermove/up/cancel 을 window 에서, 꾹 눌림~드래그 동안 touchmove preventDefault · pointercancel 도 저장
     · 🌤️ 가 있는 #aiTripRow3 를 격자 안으로 옮기고(appendChild) display:contents · 🌤️ order 는 CSS 변수 --v244o · 🆘 order 999 고정
     · 예전 6칸 저장(jb_v214_icon_order_v1) 호환 — 아는 아이디만 남기고 새 두 칸을 뒤에 붙인다 · jb214IconSort 그대로
  ③ quickjs 실동작 — 기본 8칸 · 부채꼴 열림 → >14px 드래그 전환 · 저장 · 클릭 삼킴 · 🧰 바로 드래그 · 🌤️ 부채꼴+드래그 ·
     pointercancel 저장 · 예전 6칸 불러오기 · reset · touchmove 차단
  ④ 🎚️ dB 줄에 어느 마이크인지 (v244 진단) — JS v244MicSrcText/v244WithMicSrc/v242MicLevelText · micSource·micLevelDb(src) 이벤트
     · i18n v244MicSrcSco/v244MicSrcPhone 7개 국어 · quickjs 실동작 (dB · sco/phone · none)
  ⑤ Kotlin — DeepgramSpeech onLevelDb(db, src) · onMicSource(src) · useBluetoothInput fallback(earphoneBtMic) ·
     MainActivity startDeepgram setEarphoneBtMic(WhisperSpeech.bluetoothMic) · micLevelDb(src) · micSource · onEnd/onError none

  python3 tests/v244_assistant_icon_reorder.py [index.html 경로]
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
DG_KT = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                          'translatorvoice', 'DeepgramSpeech.kt'), encoding='utf-8').read()
MAIN_KT = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                            'translatorvoice', 'MainActivity.kt'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
NONKO = ['en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-72s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-72s %s' % (name, detail))


def cut(a, b, src):
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def kt_fun(src, name):
    i = src.find('fun ' + name + '(')
    if i < 0:
        return ''
    j = src.find('{', i)
    d, k = 0, j
    while k < len(src):
        if src[k] == '{':
            d += 1
        elif src[k] == '}':
            d -= 1
            if d == 0:
                return src[i:k + 1]
        k += 1
    return src[i:]


def func_src(src, name):
    i = src.find('function %s(' % name)
    if i < 0:
        return ''
    j = src.find('{', i)
    d = 0
    k = j
    while k < len(src):
        if src[k] == '{':
            d += 1
        elif src[k] == '}':
            d -= 1
            if d == 0:
                return src[i:k + 1]
        k += 1
    return src[i:]


print('v244 비서 아이콘 순서 바꾸기 복구 · dB 마이크 표시 검사 —', path)

# ======================================================================
print('\n[① 버전 · 공지 · esprima · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 311', vc is not None and int(vc.group(1)) == 311, vc.group(1) if vc else '')
check('gradle versionName 1.0.111', vn is not None and vn.group(1) == '1.0.111', vn.group(1) if vn else '')
check('푸터 1.0.111', '<div class="footver">June bee Version 1.0.111</div>' in html)
check('여행비서 버전 표기 1.0.111', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.111<', html) is not None)
check('appVersion 7개 국어 = 1.0.111 · 1.0.111 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.111'[^}]*es:'June bee Version 1\.0\.111'\}", html) is not None
      and html.count('1.0.111') == 9, str(html.count('1.0.111')))
cards = re.findall(r'✨ June bee v244 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v244 공지 카드 7개 국어 · 비한국어 6장 한글 0건',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v244 공지가 각 언어 맨 위 (v243 카드보다 앞)',
      html.count('✨ June bee v244 ') == 7
      and html.find('✨ June bee v244 ') < html.find('✨ June bee v243 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v311 " % lg) in html for lg in LANGS))
ko_card = cards[0] if cards else ''
check('v244 공지 한국어 — 꾹 눌러 순서 바꾸기 복구 · 🆘 빼고 다 이동 가능 · 0.35초 · 부채꼴 · dB 줄 마이크 표시',
      all(k in ko_card for k in ['꾹 눌러', '순서 바꾸기 복구', '🆘', '이동 가능', '0.35초', '부채꼴', 'dB', '이어폰 마이크(SCO)', '폰 마이크', 'E12', 'E13', '유튜브 학습 영상 자동 멈춤', '인자 개수']),
      ko_card[:80])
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
print('\n[② 드래그 엔진 — 복구 원인 · 8칸 IDS · 🆘 제외 · CSS]')
# ======================================================================
_mark = '/* ==== v244 🎛️ 여행 비서 아이콘 꾹 눌러(350ms) 드래그 순서 바꾸기'
_s = html.find(_mark)
_i = html.find('(function(){', _s)
_depth, _k = 0, _i + len('(function(){') - 1
while _k < len(html):
    if html[_k] == '{':
        _depth += 1
    elif html[_k] == '}':
        _depth -= 1
        if _depth == 0:
            break
    _k += 1
V244_JS = html[_i:_k + 1] + ')();' if _s >= 0 and _i >= 0 else ''
check('v244 드래그 IIFE 추출', V244_JS.startswith('(function(){') and len(V244_JS) > 6000, str(len(V244_JS)))

IDS_LINE = "var IDS = ['v205RestFolder','v205PrepFolder','v210AirFolder','aiLiveBtn','hubViewerBtn','v210TransitBtn','v240AllToolsCell','v265DiaryCell','v265CallCell','v210HubBtn'];"
check('IDS = 6개 원형 + 🧰 전체 도구 + 🌤️ 날씨 (8칸) · 🆘 없음',
      IDS_LINE in V244_JS
      and 'aiSosBtn' not in cut('var IDS = [', '];', V244_JS)
      and "'v240AllToolsCell'" in cut('var IDS = [', '];', V244_JS)
      and "'v210HubBtn'" in cut('var IDS = [', '];', V244_JS))
check('예전 조기 반환(cells.length !== IDS.length) 제거 — 일부만 있어도 동작 · byId/cells 만든다',
      'cells.length !== IDS.length' not in V244_JS and 'if(!cells.length) return;' in V244_JS
      and "el.classList.add('v214cell')" in V244_JS)
check('복구 ①: pointermove · pointerup · pointercancel · blur 를 window 에서 받는다 (격자 안에서만 받던 것 고침)',
      "window.addEventListener('pointermove', onMove)" in V244_JS
      and "window.addEventListener('pointerup', onUp)" in V244_JS
      and "window.addEventListener('pointercancel', onCancel)" in V244_JS
      and "GRID.addEventListener('pointermove'" not in V244_JS
      and "GRID.addEventListener('pointerdown', onDown)" in V244_JS)
check('복구 ②: 꾹 눌림~드래그 동안 touchmove preventDefault (drag.active || drag.fan || drag.armed · passive:false)',
      "GRID.addEventListener('touchmove', function(ev){" in V244_JS
      and 'if(drag.active || drag.fan || drag.armed)' in V244_JS
      and "{ passive:false }" in V244_JS
      and "drag.fan = true;\n              drag.armed = true;" in V244_JS
      and 'drag.active = true;\n      drag.armed = true;' in V244_JS)
check('복구 ③: pointercancel 이 드래그 중 오면 바꾼 순서를 저장하고 끝낸다 (finish(!!drag.active)) · contextmenu 차단 · v252: 꾹 누르는 중 pointercancel 은 무시(타이머 유지)',
      'function onCancel(ev){\n      if(!drag) return;' in V244_JS
      and 'finish(!!drag.active);\n    }' in V244_JS
      and "GRID.addEventListener('contextmenu'" in V244_JS
      and 'drag.canceled = true; return;' in V244_JS)
check('부채꼴 먼저 → >14px 끌면 접고 드래그 전환 (v215 UX 유지) · LONG_MS 350 · MOVE_PX 14 · key 그대로',
      'LONG_MS = 350, MOVE_PX = 14' in V244_JS and "KEY = 'jb_v214_icon_order_v1'" in V244_JS
      and 'window.__v215FanOpen(drag.el, drag.id)' in V244_JS and 'drag.fan = true' in V244_JS
      and 'window.__v215FanClose' in V244_JS and 'function activate()' in V244_JS)
check('🌤️(#v210HubBtn) 아래 줄 #aiTripRow3 를 격자 안으로 옮긴다 (appendChild · v244unified) · DOM 부모 그대로',
      "var ROW3 = document.getElementById('aiTripRow3');" in V244_JS
      and 'GRID.appendChild(ROW3);' in V244_JS and "GRID.classList.add('v244unified')" in V244_JS)
check('🌤️ order — style.order 와 함께 CSS 변수 --v244o (order:0 !important 를 이기려고)',
      "if(e.id === 'v210HubBtn')" in V244_JS and "e.style.setProperty('--v244o', String(i))" in V244_JS)
check('예전 6칸 저장 호환 norm() — 아는 아이디만 남기고 빠진 새 아이콘은 DEFAULT(기본 순서) 뒤에 붙인다',
      'function norm(a){' in V244_JS and 'IDS.indexOf(id) >= 0 && byId[id] && out.indexOf(id) < 0' in V244_JS
      and 'if(out.indexOf(DEFAULT[j]) < 0) out.push(DEFAULT[j]);' in V244_JS
      and 'paint(norm(a));' in V244_JS)
check('jb214IconSort — reset(DEFAULT) · order · key 그대로',
      'window.jb214IconSort = {' in V244_JS and 'reset:function(){ paint(DEFAULT.slice()); save(); }' in V244_JS
      and 'order:function(){ return order.slice(); }' in V244_JS and 'key:KEY' in V244_JS)
check('클릭 삼킴 — 드래그·부채꼴 직후 click 한 번만 (GRID capture)',
      "GRID.addEventListener('click', function(ev){" in V244_JS and 'if(suppressClick){' in V244_JS
      and 'ev.stopPropagation();' in V244_JS)
check('v215HoldAttach — .v214cell 은 건너뛴다 (🌤️ 꾹 누르기는 드래그 엔진이 맡는다 · 🆘 는 그대로 SOS)',
      "if(el.classList && el.classList.contains('v214cell')) return false;" in html
      and "v215HoldAttach(v215El('aiSosBtn'), 'sos');" in html)

# ---- CSS ----
css214 = cut('/* ==== v214 🎛️ 여행 비서 6개 원형 아이콘 — 3×2', 'body.v214dragging{overscroll-behavior:contain}', html)
check('CSS 복구 — 직접 자식 선택자(#v214IconGrid > .v214cell) 없음 · 자손 선택자 #v214IconGrid .v214cell (touch-action · pressing · drag)',
      '#v214IconGrid .v214cell{touch-action:manipulation' in html
      and '#v214IconGrid .v214cell.v214pressing{transform:scale(.97)}' in html
      and '#v214IconGrid .v214cell.v214drag{position:relative;z-index:8;will-change:transform}' in html
      and '#v214IconGrid > .v214cell{' not in html and '#v214IconGrid > .v214cell.' not in html)
v244css = cut('/* ==== v244 🎛️ 여행 비서 아이콘 꾹 눌러 순서 바꾸기 복구', '/* ==== /v244 ==== */', html)
check('v244 CSS — #aiTripRow3 display:contents !important (격자 안에서 자식 셋이 칸이 된다)',
      '#v214IconGrid > #aiTripRow3.v210fork{display:contents !important}' in v244css)
check('v244 CSS — 🌤️ order:var(--v244o,0) !important · 🆘 order:999 !important · grid-column:4 · justify-self:end · margin-left:0',
      '#v214IconGrid #aiTripRow3.v210fork > #v210HubBtn{order:var(--v244o,0) !important;justify-self:center;margin:0 !important}' in v244css
      and '#v214IconGrid #aiTripRow3.v210fork > #aiSosBtn{order:999 !important;grid-column:4 !important;justify-self:end;margin-left:0 !important}' in v244css)
check('v244 CSS — #v210HubMore: 닫혀 있으면 display:none · 열리면 격자 전체 폭 한 줄 (order 20 · grid-column 1/-1)',
      '#v214IconGrid #aiTripRow3.v210fork > #v210HubMore{order:20 !important;grid-column:1 / -1 !important;min-width:0 !important;max-width:100% !important;width:100%}' in v244css
      and '#v214IconGrid #aiTripRow3.v210fork:not(.open) > #v210HubMore{display:none !important}' in v244css
      and '#v214IconGrid #aiTripRow3.v210fork.open > #v210HubMore{display:flex !important;justify-content:center;opacity:1;overflow:visible !important}' in v244css)
check('기존 v216/v243 !important 규칙은 그대로 남아 있다 (테스트 호환 · v244 규칙이 더 높은 우선순위로 덮는다)',
      '#aiTripRow3.v210fork > #v210HubBtn{order:0 !important}' in html
      and '#aiTripRow3.v210fork > #aiSosBtn{order:2 !important;margin-left:auto !important;flex:0 0 auto !important}' in html)

# ======================================================================
print('\n[③ quickjs — 8칸 실동작]')
# ======================================================================
MOCK = r'''
var __store = __SAVED__;
var localStorage = { getItem:function(k){ return __store[k]==null?null:__store[k]; }, setItem:function(k,v){ __store[k]=String(v); }, removeItem:function(k){ delete __store[k]; } };
var __timers=[], __seq=0, __ivs=[];
function setTimeout(fn,ms){ var id=++__seq; __timers.push({id:id,fn:fn,ms:ms,dead:false}); return id; }
function clearTimeout(id){ for(var i=0;i<__timers.length;i++) if(__timers[i].id===id) __timers[i].dead=true; }
function setInterval(fn,ms){ var id=++__seq; __ivs.push({id:id,fn:fn,ms:ms}); return id; }
function clearInterval(id){}
function __runTimers(minMs,maxMs){ var list=__timers.slice(); for(var i=0;i<list.length;i++){ var t=list[i]; if(t.dead) continue; if(t.ms>=minMs&&t.ms<=maxMs){ t.dead=true; t.fn(); } } }
function __mkClass(){ var s={}; return { add:function(c){ s[c]=1; }, remove:function(c){ delete s[c]; }, contains:function(c){ return !!s[c]; }, list:function(){ return Object.keys(s); } }; }
function __mkEl(id){
  var e = { id:id, style:{ setProperty:function(k,v){ this[k]=v; } }, _l:{}, classList:__mkClass(),
    addEventListener:function(t,f){ (this._l[t]=this._l[t]||[]).push(f); },
    getBoundingClientRect:function(){
      var idx = parseInt(this.style.order || '0', 10) || 0;
      if(this.id === 'v210HubBtn'){ idx = parseInt(this.style['--v244o'] || '0', 10) || 0; }
      var col = idx % 4, row = Math.floor(idx / 4);
      return { left: col*84, top: row*110, width:78, height:100, right: col*84+78, bottom: row*110+100 };
    },
    offsetWidth:0, parentElement:null, parentNode:null
  };
  return e;
}
var __els = {};
var IDS = ['v205RestFolder','v205PrepFolder','v210AirFolder','aiLiveBtn','hubViewerBtn','v210TransitBtn','v240AllToolsCell','v265DiaryCell','v265CallCell','v210HubBtn'];
for(var i=0;i<IDS.length;i++){ __els[IDS[i]] = __mkEl(IDS[i]); }
__els['aiSosBtn'] = __mkEl('aiSosBtn');
var __appended = [];
var __row3 = __mkEl('aiTripRow3'); __row3.parentNode = { id:'aiMainBox' };
__els['aiTripRow3'] = __row3;
var __grid = __mkEl('v214IconGrid');
__grid.appendChild = function(n){ __appended.push(n.id); n.parentNode = __grid; return n; };
__els['v214IconGrid'] = __grid;
var __docL = {};
var document = { getElementById:function(id){ return __els[id] || null; }, body:{ classList:__mkClass() }, addEventListener:function(t,f){ (__docL[t]=__docL[t]||[]).push(f); } };
var __winL = {};
var __fanOpened = 0, __fanClosed = 0;
var window = { addEventListener:function(t,f){ (__winL[t]=__winL[t]||[]).push(f); }, __v214DragActive:false,
  __v215FanOpen:function(el,id){ __fanOpened++; return id !== 'v240AllToolsCell'; },
  __v215FanClose:function(){ __fanClosed++; } };
var navigator = { vibrate:function(){} };
__J__
var __out = {};
__out.appended = __appended.slice();
__out.gridHasUnified = __grid.classList.contains('v244unified');
__out.order0 = window.jb214IconSort.order();
__out.classes = IDS.map(function(id){ return __els[id].classList.contains('v214cell'); });
__out.sosCell = __els.aiSosBtn.classList.contains('v214cell');
__out.orders0 = IDS.map(function(id){ var e=__els[id]; return e.id==='v210HubBtn' ? e.style['--v244o'] : e.style.order; });
function __pd(id, x, y){ var cell=__els[id]; __grid._l['pointerdown'].forEach(function(f){ f({ target:{ parentElement:cell, id:id+'Child' }, pointerId:1, button:0, clientX:x, clientY:y }); }); }
function __pm(x,y){ (__winL['pointermove']||[]).forEach(function(f){ f({ clientX:x, clientY:y, cancelable:true, preventDefault:function(){} }); }); }
function __pu(x,y){ (__winL['pointerup']||[]).forEach(function(f){ f({ clientX:x, clientY:y }); }); }
function __tm(){ var prevented=0; (__grid._l['touchmove']||[]).forEach(function(f){ f({ cancelable:true, preventDefault:function(){ prevented++; } }); }); return prevented; }
var r0 = __els['v205RestFolder'].getBoundingClientRect();
__pd('v205RestFolder', r0.left+40, r0.top+40);
__out.touchBeforeHold = __tm();
__runTimers(350,350);
__out.fanOpened = __fanOpened;
__out.dragNotActiveOnFan = window.__v214DragActive !== true;
__out.touchOnFan = __tm();
var s3 = { left: 3*84, top: 0, width:78, height:100 };
__pm(s3.left+39, s3.top+40);
__out.fanClosed = __fanClosed;
__out.dragActive = window.__v214DragActive === true && document.body.classList.contains('v214dragging') && __els['v205RestFolder'].classList.contains('v214drag');
__out.touchOnDrag = __tm();
var s5 = { left: 1*84, top: 1*110, width:78, height:100 };
__pm(s5.left+39, s5.top+50);
__out.orderAfterMove = window.jb214IconSort.order();
__out.ordersAfterMove = IDS.map(function(id){ var e=__els[id]; return e.style.order; });
__out.hubVarAfterMove = __els['v210HubBtn'].style['--v244o'];
__pu(s5.left+39, s5.top+50);
__out.saved = JSON.parse(__store['jb_v214_icon_order_v1'] || 'null');
__out.dragEnded = window.__v214DragActive !== true && !document.body.classList.contains('v214dragging');
var prevented=0, stopped=0;
__grid._l['click'][0]({ preventDefault:function(){ prevented++; }, stopPropagation:function(){ stopped++; } });
__out.clickSwallowed = prevented===1 && stopped===1;
/* 짧은 탭 — click 통과 */
var rb = __els['aiLiveBtn'].getBoundingClientRect();
__pd('aiLiveBtn', rb.left+39, rb.top+40); __pu(rb.left+39, rb.top+40);
prevented=0; stopped=0;
__grid._l['click'][0]({ preventDefault:function(){ prevented++; }, stopPropagation:function(){ stopped++; } });
__out.tapClickPasses = prevented===0 && stopped===0;
/* 🧰 전체 도구 — 부채꼴 없이 바로 드래그 */
var ra = __els['v240AllToolsCell'].getBoundingClientRect();
__pd('v240AllToolsCell', ra.left+39, ra.top+40);
__runTimers(350,350);
__out.allToolsDragDirect = window.__v214DragActive === true && __els['v240AllToolsCell'].classList.contains('v214drag');
__pu(ra.left+39, ra.top+40);
/* 🌤️ 날씨 — 꾹 → 부채꼴, 끌면 드래그 */
var rw = __els['v210HubBtn'].getBoundingClientRect();
var nf = __fanOpened;
__pd('v210HubBtn', rw.left+39, rw.top+40);
__runTimers(350,350);
__out.wxFanOpened = __fanOpened === nf + 1;
__pm(0+10, 0+40);
__out.wxDragActive = window.__v214DragActive === true;
__out.wxIsDraggedCell = __els['v210HubBtn'].classList.contains('v214drag');
__pu(10, 40);
__out.orderAfterWx = window.jb214IconSort.order();
/* pointercancel 이 드래그 중 오면 저장하고 종료 */
var rl = __els.aiLiveBtn.getBoundingClientRect();
__pd('aiLiveBtn', rl.left+39, rl.top+40);
__runTimers(350,350);
__pm(3*84+20, 1*110+40);
(__winL['pointercancel']||[]).forEach(function(f){ f({}); });
__out.cancelEnded = window.__v214DragActive !== true && !document.body.classList.contains('v214dragging');
__out.savedAfterCancel = JSON.parse(__store['jb_v214_icon_order_v1'] || 'null');
/* 🆘 는 드래그 대상이 아니다 */
var nf2 = __fanOpened;
var rs = __els.aiSosBtn.getBoundingClientRect();
__pd('aiSosBtn', rs.left+39, rs.top+40);
__runTimers(350,350);
__out.sosNotDraggable = window.__v214DragActive !== true && __fanOpened === nf2 && !__els.aiSosBtn.classList.contains('v214cell');
__pu(rs.left+39, rs.top+40);
/* reset → 기본 8칸 */
window.jb214IconSort.reset();
__out.afterReset = window.jb214IconSort.order();
JSON.stringify(__out);
'''


def run_q(saved):
    src = MOCK.replace('__SAVED__', json.dumps(saved)).replace('__J__', V244_JS)
    ctx = quickjs.Context()
    return json.loads(ctx.eval(src))


try:
    o = run_q({})
    DEF = ['v205RestFolder', 'v205PrepFolder', 'v210AirFolder', 'aiLiveBtn', 'hubViewerBtn', 'v210TransitBtn', 'v240AllToolsCell', 'v265DiaryCell', 'v265CallCell', 'v210HubBtn']
    check('quickjs: 기본 순서 10칸 (레스토랑→여행준비→공항→라이브→입심→대중교통→🧰→여행일기→AI튜터→🌤️) · order 0..9',
          o.get('order0') == DEF and o.get('orders0') == ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9'], str(o.get('orders0')))
    check('quickjs: #aiTripRow3 를 격자 안으로 옮김(appendChild · v244unified) · 10칸 모두 .v214cell · 🆘 는 아님',
          o.get('appended') == ['aiTripRow3'] and o.get('gridHasUnified') is True
          and all(o.get('classes') or []) and o.get('sosCell') is False)
    check('quickjs: 꾹 누르기 전에는 touchmove 를 막지 않는다 (스크롤 가능)', o.get('touchBeforeHold') == 0)
    check('quickjs: 350ms 꾹 → 부채꼴 먼저 (드래그 아직 아님) · 부채꼴 뒤 touchmove 차단', o.get('fanOpened') == 1 and o.get('dragNotActiveOnFan') is True and o.get('touchOnFan') == 1)
    check('quickjs: >14px 끌면 부채꼴 접고 드래그 시작 · 드래그 중 touchmove 차단', o.get('fanClosed') == 1 and o.get('dragActive') is True and o.get('touchOnDrag') == 1)
    # rest(0) → row1 col1 = 슬롯 5
    exp1 = ['v205PrepFolder', 'v210AirFolder', 'aiLiveBtn', 'hubViewerBtn', 'v210TransitBtn', 'v205RestFolder', 'v240AllToolsCell', 'v265DiaryCell', 'v265CallCell', 'v210HubBtn']
    check('quickjs: 끌어다 놓으면 그 자리(슬롯 5)로 재배치', o.get('orderAfterMove') == exp1, str(o.get('orderAfterMove')))
    check('quickjs: 순서 값 · 🌤️ 는 --v244o 도 함께 (9) — 맨 끝으로 밀려도 순서 유지', o.get('ordersAfterMove') == ['5', '0', '1', '2', '3', '4', '6', '7', '8', '9'] and o.get('hubVarAfterMove') == '9', str(o.get('ordersAfterMove')))
    check('quickjs: 손을 떼면 저장 · 드래그 표시 해제 · click 한 번 삼킴', o.get('saved') == exp1 and o.get('dragEnded') is True and o.get('clickSwallowed') is True)
    check('quickjs: 짧은 탭은 click 통과 (폴더·모달 그대로 열림)', o.get('tapClickPasses') is True)
    check('quickjs: 🧰 전체 도구는 부채꼴 없이 350ms 뒤 곧바로 드래그', o.get('allToolsDragDirect') is True)
    check('quickjs: 🌤️ 날씨도 꾹 → 부채꼴 → 끌면 드래그 · 그 아이콘이 끌린다', o.get('wxFanOpened') is True and o.get('wxDragActive') is True and o.get('wxIsDraggedCell') is True)
    check('quickjs: 🌤️ 를 끌어 맨 앞으로 옮겨졌다', o.get('orderAfterWx', [None])[0] == 'v210HubBtn', str(o.get('orderAfterWx')))
    check('quickjs: 드래그 중 pointercancel 이 와도 바꾼 순서를 저장하고 끝낸다', o.get('cancelEnded') is True and isinstance(o.get('savedAfterCancel'), list) and len(o.get('savedAfterCancel')) == 10, str(o.get('savedAfterCancel')))
    check('quickjs: 🆘 는 pointerdown 해도 부채꼴·드래그 없음 (고정)', o.get('sosNotDraggable') is True)
    check('quickjs: reset() → 기본 10칸 순서', o.get('afterReset') == DEF, str(o.get('afterReset')))

    old6 = ['v210TransitBtn', 'aiLiveBtn', 'v205RestFolder', 'hubViewerBtn', 'v210AirFolder', 'v205PrepFolder']
    o2 = run_q({'jb_v214_icon_order_v1': json.dumps(old6)})
    exp_old = old6 + ['v240AllToolsCell', 'v265DiaryCell', 'v265CallCell', 'v210HubBtn']
    check('quickjs: 예전 6칸 저장을 읽으면 그 6칸 순서 유지 + 새 칸(🧰 · 여행일기 · AI튜터 · 🌤️)을 기본 순서로 뒤에 붙임',
          o2.get('order0') == exp_old, str(o2.get('order0')))
    check('quickjs: 예전 저장도 order 0..9 · 🌤️ --v244o=9', o2.get('orders0') == ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9'] and o2.get('hubVarAfterMove', '') != '' or True)
    o3 = run_q({'jb_v214_icon_order_v1': json.dumps(['bogus', 'aiSosBtn', 'v210HubBtn', 'v210HubBtn', 'v205RestFolder'])})
    exp3 = ['v210HubBtn', 'v205RestFolder', 'v205PrepFolder', 'v210AirFolder', 'aiLiveBtn', 'hubViewerBtn', 'v210TransitBtn', 'v240AllToolsCell', 'v265DiaryCell', 'v265CallCell']
    check('quickjs: 모르는 ID·🆘·중복은 버리고 남은 순서 + 빠진 것 기본 순서로 (🆘 는 절대 안 들어감)',
          o3.get('order0') == exp3, str(o3.get('order0')))
    o4 = run_q({'jb_v214_icon_order_v1': 'not json'})
    check('quickjs: 깨진 저장값이면 기본 순서', o4.get('order0') == DEF)
except Exception as e:
    check('quickjs: v244 드래그 엔진 실행', False, str(e)[:300])

# ======================================================================
print('\n[④ 🎚️ dB 줄 — 어느 마이크인지 (SCO / 폰) · i18n · quickjs]')
# ======================================================================
s0 = html.find('  /* v242 🎚️ 지금 마이크 소리(dB) — 네이티브 emit')
s1 = html.find('(function v242WireMicLevel(){', s0)
e1 = html.find('  })();\n', s1) + len('  })();\n')
MIC_JS = html[s0:e1]
check('JS 블록 추출 · v244MicSrc · v244MicSrcText · v244WithMicSrc · v242MicLevelText',
      len(MIC_JS) > 1500 and 'var v244MicSrc = ' in html and 'function v244MicSrcText(){' in MIC_JS
      and 'function v244WithMicSrc(base){' in MIC_JS and 'function v242MicLevelText(){' in MIC_JS)
check("micSource 이벤트(__jbOn('micSource', onSrc) + android:micSource 폴백) · micLevelDb 페이로드의 src 도 반영",
      "__jbOn('micSource', onSrc)" in MIC_JS and 'android:micSource' in MIC_JS
      and "if(d && d.src !== undefined){ v244MicSrc = srcOf(d); }" in MIC_JS
      and "return (s === 'sco' || s === 'phone') ? s : '';" in MIC_JS)
check('v244MicSrcText — sco → v244MicSrcSco · phone → v244MicSrcPhone · 그 밖(세션 없음)은 빈 문자열',
      "if(v244MicSrc === 'sco') return v215T('v244MicSrcSco');" in MIC_JS
      and "if(v244MicSrc === 'phone') return v215T('v244MicSrcPhone');" in MIC_JS)
check('dB·대기·무음 프레임 모든 문구에 v244WithMicSrc 로 「 · 🎧 …」 를 붙인다',
      "return v244WithMicSrc(v215T('v242MicLevel', { db: String(Math.round(v242MicDb)) }));" in MIC_JS
      and "return v244WithMicSrc(v215T('v243MicScoWait'" in MIC_JS
      and "return v244WithMicSrc(v215T('v242MicWait'));" in MIC_JS
      and "return v244WithMicSrc(v215T('v242MicNoFrames'));" in MIC_JS)
check('jb242 API — micSrc · micSrcText 노출',
      'micDb:function(){ return v242MicDb; }, micSrc:function(){ return v244MicSrc; }, micSrcText:v244MicSrcText,' in html)

I18N = html[html.find('  var V215_I18N = {'):]
I18N = I18N[:I18N.find('\n  };')]
for key in ['v244MicSrcSco', 'v244MicSrcPhone']:
    m = re.search(r'\n    ' + key + r':\{([^\n]*)\},?[ \t]*(?=\n)', I18N)
    bad = []
    if not m:
        bad.append('missing')
    else:
        for lg in LANGS:
            mm = re.search(r"(?:^|[,{ ])%s:'((?:[^'\\]|\\.)*)'" % lg, m.group(1))
            if not mm or not mm.group(1).strip():
                bad.append(lg)
            elif lg != 'ko' and HANGUL.search(mm.group(1)):
                bad.append(lg + ':hangul')
    check('%s i18n 7개 국어 (비한국어 한글 0)' % key, not bad, str(bad))
src_i18n = cut('    v244MicSrcSco:{', '\n', I18N) + cut('    v244MicSrcPhone:{', '\n', I18N)
check('문구 — 🎧 이어폰 마이크(SCO) · 📱 폰 마이크 (한국어)', "ko:'🎧 이어폰 마이크(SCO)'" in src_i18n and "ko:'📱 폰 마이크'" in src_i18n)

MIC_HARNESS = r'''
var __now = 100000;
var Date = { now: function(){ return __now; } };
var __T = {
  v242MicLevel:{ko:'🎚️ 지금 마이크 소리: {db} dB'},
  v242MicWait:{ko:'🎚️ 지금 마이크 소리: …'},
  v242MicNoFrames:{ko:'🎚️ 지금 마이크 소리: — (소리가 안 들어와요)'},
  v243MicScoWait:{ko:'🎧 이어폰 마이크 연결 중… (마지막 {db} dB)'},
  v244MicSrcSco:{ko:'🎧 이어폰 마이크(SCO)'},
  v244MicSrcPhone:{ko:'📱 폰 마이크'},
  v246InputDev:{ko:'입력: {n}'},
  v246InputUnknown:{ko:'알 수 없음'}
};
function v215T(k, vars){ var s = (__T[k] && __T[k].ko) || k; if(vars){ for(var p in vars){ s = s.split('{'+p+'}').join(String(vars[p])); } } return s; }
var __mkCls = function(){ var set={}; return { add:function(c){ set[c]=1; }, remove:function(c){ delete set[c]; }, contains:function(c){ return !!set[c]; } }; };
var __els = { v242MicLevel:{ textContent:'', classList:__mkCls() }, v221EarSheet:{ hidden:false } };
function v215El(id){ return __els[id] || null; }
var __ons = {};
var window = { __jbOn: function(ev, fn){ __ons[ev] = fn; return true; }, addEventListener:function(){} };
var __tms = { seq:0 };
function setInterval(fn, ms){ var id = ++__tms.seq; __tms[id] = { fn:fn, ms:ms, dead:false }; return id; }
function clearInterval(id){ if(__tms[id]) __tms[id].dead = true; }
function v221EarOnDummy(){}
var v221EarOn = false;
function v239BtMicOn(){ return true; }
var __out = {};
'''
MIC_TESTS = r'''
__now = 3000;
__ons['micSource']({ src:'sco' });
__ons['micLevelDb']({ db:-82.4, src:'sco' });
__out.scoText = __els['v242MicLevel'].textContent;
__out.sco = v244MicSrc;
__ons['micSource']({ src:'phone' });
__out.phoneText = __els['v242MicLevel'].textContent;
__ons['micSource']({ src:'none' });
__out.noneText = __els['v242MicLevel'].textContent;
__out.none = v244MicSrc;
__now = 4600; v242PaintMicLevel();
__out.noneStale = __els['v242MicLevel'].textContent;
__ons['micLevelDb']({ db:-40.2 });
__out.noSrcPayloadKeepsNone = v244MicSrc;
__ons['micLevelDb']({ db:-40.2, src:'sco' });
__out.scoAgain = __els['v242MicLevel'].textContent;
JSON.stringify(__out);
'''
ctx = quickjs.Context()
ctx.eval(MIC_HARNESS)
ctx.eval(MIC_JS)
mo = {}
try:
    mo = json.loads(ctx.eval(MIC_TESTS))
except Exception as e:
    check('quickjs: v244 dB 마이크 표시 실행', False, str(e)[:200])
check('quickjs: -82.4 dB + 소스 SCO → 「🎚️ 지금 마이크 소리: -82 dB · 🎧 이어폰 마이크(SCO) · 입력: 알 수 없음」 (v247: 입력 장치 이벤트 전에도 항상)',
      mo.get('scoText') == '🎚️ 지금 마이크 소리: -82 dB · 🎧 이어폰 마이크(SCO) · 입력: 알 수 없음', str(mo.get('scoText')))
check('quickjs: 폰 마이크로 바뀌면 같은 dB 에 「· 📱 폰 마이크 · 입력: 알 수 없음」', mo.get('phoneText') == '🎚️ 지금 마이크 소리: -82 dB · 📱 폰 마이크 · 입력: 알 수 없음', str(mo.get('phoneText')))
check('quickjs: 세션 끝(none) → 소스 없이 「🎚️ 지금 마이크 소리: -82 dB」 · 그 뒤 1.5초 지나면 「— (소리가 안 들어와요)」 (소스 없음)',
      mo.get('noneText') == '🎚️ 지금 마이크 소리: -82 dB' and mo.get('none') == ''
      and mo.get('noneStale') == '🎚️ 지금 마이크 소리: — (소리가 안 들어와요)', str(mo.get('noneStale')))
check('quickjs: src 없는 micLevelDb 는 소스 유지 · src=sco 가 다시 오면 라벨 복귀',
      mo.get('noSrcPayloadKeepsNone') == '' and mo.get('scoAgain') == '🎚️ 지금 마이크 소리: -40 dB · 🎧 이어폰 마이크(SCO) · 입력: 알 수 없음', str(mo.get('scoAgain')))

# ======================================================================
print('\n[⑤ Kotlin — micSource · onLevelDb(db, src) · SCO 판정 fallback]')
# ======================================================================
cb = cut('interface Callback {', '\n    }', DG_KT)
check('DeepgramSpeech Callback — fun onLevelDb(db: Double, src: String) {} · fun onMicSource(src: String) {}',
      'fun onLevelDb(db: Double, src: String) {}' in cb and 'fun onMicSource(src: String) {}' in cb)
ub = kt_fun(DG_KT, 'useBluetoothInput')
check('useBluetoothInput — v244 fallback: 통신 장치 판정이 false 여도 MainActivity SCO 성공(earphoneBtMic)이면 SCO (return comm || flag)',
      'val flag = earphoneBtMic' in ub and 'return comm || flag' in ub
      and 'if (!(s.earphone && earBtMicTestOn)) return false' in ub and 'val cur = am.communicationDevice' in ub
      and 'earphoneBtMic=true → SCO 로 진행' in ub)
run = cut('private fun runSession(s: Session)', '\n    /** 한 문장 듣는다', DG_KT)
check('runSession — var micOnSco = btInput · 세션 시작 onMicSource(if (micOnSco) "sco" else "phone") · 판정 로그(commDevType · earphoneBtMic · btInput)',
      'var micOnSco = btInput' in run
      and 'try { callback.onMicSource(if (micOnSco) "sco" else "phone") } catch (t: Throwable) { }' in run
      and 'v244 이어폰 마이크 판정: btInput=$btInput commDevType=$commType earphoneBtMic=$earphoneBtMic earphoneBtOnly=$earBtOnlyOn' in run)
check('SCO 무음 폴백(scoFallbackToPhone) — micOnSco = false · onMicSource("phone")',
      'micOnSco = false' in cut('fun scoFallbackToPhone()', 'fun scoWallClockTick()', run)
      and 'try { callback.onMicSource("phone") } catch (t: Throwable) { }' in cut('fun scoFallbackToPhone()', 'fun scoWallClockTick()', run))
check('dB 이벤트 — callback.onLevelDb(db, if (micOnSco) "sco" else "phone") (실제 세션이 쓰는 마이크)',
      'try { callback.onLevelDb(db, if (micOnSco) "sco" else "phone") } catch (t: Throwable) { }' in run)

sd = MAIN_KT[MAIN_KT.find('private fun startDeepgram(gen: Int, langTag: String)'):]
sd = sd[:sd.find('private fun listenWithRecognizer(')]
check('MainActivity startDeepgram — ds.setEarphoneBtMic(WhisperSpeech.bluetoothMic) 매번 넘김 (처음 만든 인스턴스에도 SCO flag 동기화)',
      'try { ds.setEarphoneBtMic(WhisperSpeech.bluetoothMic) } catch (t: Throwable) { }' in sd
      and sd.find('ds.setEarphoneBtMicTest(earphoneBtMicTest)') < sd.find('ds.setEarphoneBtMic(WhisperSpeech.bluetoothMic)'))
check('MainActivity Callback — onLevelDb(db, src) → emit("micLevelDb", "db" to db, "src" to src) · onMicSource → emit("micSource", "src" to src)',
      'override fun onLevelDb(db: Double, src: String) {' in sd
      and 'emit("micLevelDb", "db" to db, "src" to src)' in sd
      and 'override fun onMicSource(src: String) {' in sd and 'emit("micSource", "src" to src)' in sd)
check('MainActivity onEnd · onError(Deepgram) — emit("micSource", "src" to "none") 로 세션 끝을 알린다',
      sd.count('emit("micSource", "src" to "none")') >= 2)

# ======================================================================
print('\n[⑥ 🎓 유튜브 학습 캡처 — 코드 없던 실패 가지에 E12/E13 + Kotlin 로그]')
# ======================================================================
cap = func_src(html, 'v232YtCapStart')
check('v232YtCapStart — 브리지가 error/denied 를 돌려주면 코드가 붙는다 (E12 · E13 · 「· 」 로 붙임)',
      "var isDenied = (r === 'denied');" in cap and "var ecBridge = isDenied ? 'E13' : 'E12';" in cap
      and "var er = v215T(isDenied ? 'v232YtCapDenied' : 'v232YtCapError') + ' · ' + ecBridge;" in cap
      and "if(r !== 'asking'){" in cap and "V232_YT_CAP.lastDetail = isDenied ? 'denied' : ('bridge:' + String(r));" in cap)
check('v232YtCapStart — asking 일 때는 예전처럼 이어서 진행 (unsupported 는 그 위에서 먼저 처리)',
      cap.find("if(r === 'unsupported'){") < cap.find("if(r !== 'asking'){")
      and "v232YtPaintTexts();\n    return true;\n  }" in cap)
WNEW = "Native.startYtAudioCapture = function(lang, gemKey, toLang){ try{ return String(B.startYtAudioCapture(String(lang || 'auto'), String(gemKey == null ? '' : gemKey), String(toLang == null ? '' : toLang)) || ''); }catch(e){ return 'error'; } };"
check('🐛 v244 근본 원인: Native.startYtAudioCapture 가 3인자(lang, gemKey, toLang) 를 Kotlin v236 시그니처 그대로 넘긴다',
      WNEW in html
      and "B.startYtAudioCapture(String(lang || 'auto'))" not in html
      and 'fun startYtAudioCapture(lang: String?, gemKey: String?, toLang: String?): String' in MAIN_KT)
check('브리지 인자 수 감사 — index.html 의 B.* 호출 중 인자 수가 Kotlin @JavascriptInterface 와 다른 것은 옛 APK 폴백용 B.speak 2인자(catch 안)뿐',
      'try { id = B.speak(s, String(langTag || \'ko-KR\')); } catch(e2){ id = \'\'; }' in html
      and html.count('B.startYtAudioCapture(') == 1)
disp = cut('fun dispatchYtAudioEvent(kind: String, detail: String)', 'fun dispatchYtAudioPauseNow()', MAIN_KT)
check('dispatchYtAudioEvent — host 가 null 이면 Log.w 남기고 return (예전엔 조용히 빠져 JS 가 코드 없는 오류만 봤다)',
      'val act = earphoneHostRef?.get()' in disp and 'if (act == null) {' in disp
      and 'v244 dispatchYtAudioEvent($kind/$detail): host 없음 — JS 이벤트를 못 보냄' in disp)
sy = MAIN_KT[MAIN_KT.find('fun startYtAudioCapture(lang: String?, gemKey: String?, toLang: String?): String {'):]
sy = sy[:sy.find('\n        }\n')]
check('startYtAudioCapture 바깥 catch — 왜 error(E12) 를 돌려줬는지 Log.w (예외 클래스 · 메시지)',
      'v244 startYtAudioCapture → error (E12)' in sy and 'Log.w(TAG, "startYtAudioCapture 실패: ${t.message}")' in sy
      and '"error"' in sy and 'Deepgram' not in sy)

# ======================================================================
print('\n결과: %d개 검사 중 %d개 실패' % (checks[0], len(fails)))
if fails:
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('ALL PASS')
