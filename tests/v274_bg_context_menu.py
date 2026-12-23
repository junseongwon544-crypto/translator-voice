# -*- coding: utf-8 -*-
"""v274 검사 — 🎨 여행 비서 빈 배경 롱프레스 메뉴 · 🧩 하단 바 균등 배치 & 숨기기

준 요청(2026-12-20 19:13):
  · "아이콘 말고 빈 배경 화면에 꾹 누르면 배경 화면 설정할 수 있도록 하자.
     그리고 설정도 나올 수 있게 애니메이션으로 옆으로 윈도우처럼 상하 정렬."
  · 추가 요청(19:17 스크린샷): 하단 바 4개 아이콘 가로 4등분 균등 배치 + 위로 튀어나오지 않게,
     바 위 가운데 작은 ⌄(아래로 숨기기) · 숨기면 맨 아래 가운데 ⌃(다시 펼치기).

  python3 tests/v274_bg_context_menu.py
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


def func_src(src, name):
    i = src.find('\n  function ' + name + '(')
    if i < 0:
        return ''
    j = src.find('\n  function ', i + 5)
    k = src.find('\n  (function ', i + 5)
    ends = [x for x in [j, k, len(src)] if x > 0]
    return src[i:min(ends)]


print('[① 버전 · 공지 · 문법 · assets]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 340 · versionName 1.0.140',
      vc is not None and int(vc.group(1)) == 340 and vn is not None and vn.group(1) == '1.0.140')
check('푸터/여행비서/appVersion 7개 국어 = 1.0.140 · 정확히 9군데 · 1.0.73 잔존 0',
      '<div class="footver">June bee Version 1.0.140</div>' in html
      and re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.140<', html) is not None
      and re.search(r"appVersion:\{ko:'June bee Version 1\.0\.140'[^}]*es:'June bee Version 1\.0\.140'\}", html) is not None
      and html.count('1.0.140') == 9 and html.count('1.0.73') == 0, str(html.count('1.0.140')))
check('버전 폴백 1.0.140 · V265_VERSION 1.0.140 / versionCode 340',
      "ver = '1.0.' + '140'" in html and "var V265_VERSION = '1.0.' + '140', V265_VERSION_CODE = 340;" in html)
cards = re.findall(r'✨ June bee v274 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v274 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 빈 배경/꾹 누르면/배경 화면 설정/AI 설정/4칸/⌄/⌃',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['빈 배경', '꾹 누르면', '배경 화면 설정', 'AI 설정', '4칸', '⌄', '⌃']), str(len(cards)))
check('v275 공지가 각 언어 맨 위 (그 아래 v274·v273·v272) · v274 카드 유지 · 7개 국어 모두',
      html.count('✨ June bee v275 ') == 7 and html.count('✨ June bee v274 ') == 7 and html.count('✨ June bee v273 ') == 7 and html.count('✨ June bee v272 ') == 7
      and html.find('✨ June bee v275 ') < html.find('✨ June bee v274 ') < html.find('✨ June bee v273 ') < html.find('✨ June bee v272 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v340 " % lg) in html for lg in LANGS))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as exc:  # noqa: BLE001
        ok_js, err = False, 'block %d: %s' % (bi, str(exc)[:120])
        break
check('esprima — 모든 <script> 문법 통과', ok_js, err)
if os.path.exists(ASSETS):
    check('index.html == android/app/src/main/assets/index.html 바이트 일치', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('index.html == android/app/src/main/assets/index.html 바이트 일치', False, 'assets 없음')

print('\n[② 헤더 🎨 버튼 숨김 · 빈 배경 롱프레스 컨텍스트 메뉴 구조/CSS/i18n]')
v274css = cut('/* ==== v274 ', '/* ==== /v274 ==== */', html)
aimodal = cut('<div class="promodal" id="aiModal" hidden>', '<!-- ==== v136 📋 주문표 카드', html)
aihead = cut('<div class="aihead">', '</div>', cut('<div class="promodal" id="aiModal" hidden>', '<p id="aiContext">', html))
check('#aiModal .aihead #v265BgBtn{display:none !important} — 사용자 눈에는 헤더 🎨 없음 (DOM 은 호환용 유지 · 헤더 버튼 3개 그대로)',
      '#aiModal .aihead #v265BgBtn{display:none !important}' in v274css
      and 'id="v265BgBtn" title="🎨 여행 비서 배경" aria-label="🎨 여행 비서 배경">🎨</button>' in html
      and aihead.count('<button') == 3 and 'id="aiSettingsBtn"' in aihead and 'id="v240AiProLink"' in aihead
      and 'id="v265BgBtn"' in aihead)
menu = cut('<div id="v274BgCtxMenu"', '<!-- ==== v136 📋 주문표 카드', aimodal)
check('#v274BgCtxMenu 이 #aiModal 안 (.procard 바깥) · role=menu · aria-hidden · hidden · 상하 정렬 두 항목 (🎨 배경 화면 설정 → ⚙️ AI 설정)',
      'id="v274BgCtxMenu"' in aimodal and '</div>\n  <!-- ==== v274' in aimodal
      and 'role="menu" aria-hidden="true" aria-label="배경 메뉴" hidden' in menu
      and menu.count('role="menuitem"') == 2
      and menu.find('id="v274CtxBg"') < menu.find('class="v274ctxSep"') < menu.find('id="v274CtxSet"')
      and '<span class="v274ctxIco" aria-hidden="true">🎨</span><span class="v274ctxLab" id="v274CtxBgLab">배경 화면 설정</span>' in menu
      and '<span class="v274ctxIco" aria-hidden="true">⚙️</span><span class="v274ctxLab" id="v274CtxSetLab">AI 설정</span>' in menu
      and html.find('id="aiTripVer"') < html.find('id="v274BgCtxMenu"'))
check('#v274BgCtxMenu CSS — position:fixed · flex-direction:column · 둥근 모서리·그림자·구분선 · transform-origin + scale/translateX + opacity 전환 .2s cubic-bezier',
      '#v274BgCtxMenu{position:fixed;z-index:1800;' in v274css
      and 'display:flex;flex-direction:column;align-items:stretch;gap:2px' in v274css
      and 'border-radius:15px' in v274css and 'box-shadow:0 14px 34px' in v274css
      and 'transform-origin:top left;transform:translateX(var(--v274dx,-10px)) scale(.88);opacity:0' in v274css
      and 'transition:transform .2s cubic-bezier(.22,.72,.2,1),opacity .16s ease' in v274css
      and '#v274BgCtxMenu.v274open{transform:translateX(0) scale(1);opacity:1;pointer-events:auto}' in v274css
      and '#v274BgCtxMenu .v274ctxSep{' in v274css and '#v274BgCtxMenu[hidden]{display:none !important}' in v274css)
check('다크 테마 대응 + prefers-reduced-motion 존중 — html[data-theme="dark"] 메뉴/항목/아이콘/구분선 · reduce 면 transition:none',
      'html[data-theme="dark"] #v274BgCtxMenu{' in v274css
      and 'html[data-theme="dark"] #v274BgCtxMenu .v274ctxItem{color:#F1F5F9}' in v274css
      and 'html[data-theme="dark"] #v274BgCtxMenu .v274ctxIco{' in v274css
      and 'html[data-theme="dark"] #v274BgCtxMenu .v274ctxSep{' in v274css
      and '@media (prefers-reduced-motion:reduce){' in v274css and '#v274BgCtxMenu,#bottomToolsBar{transition:none}' in v274css)
for k in ['v274CtxBg', 'v274CtxSet', 'v274CtxMenu', 'v274BarHide', 'v274BarShow']:
    row = cut('    ' + k + ':{', '},', html)
    langs = re.findall(r"(?:^|[{,\s])(ko|en|ja|zh|th|vi|es):'((?:[^'\\]|\\.)*)'", row)
    d = dict(langs)
    ok = set(d.keys()) == set(LANGS) and all(d.get(l) for l in LANGS) and not any(HANGUL.search(d[l]) for l in LANGS[1:])
    check('i18n %s — 7개 국어 · 비한국어 한글 0' % k, ok, str(list(d.keys()))[:60])
check('v274 한국어 문구 — 배경 화면 설정 · AI 설정 · 하단 바 숨기기 · 하단 바 펼치기',
      "v274CtxBg:{ko:'배경 화면 설정'" in html and "v274CtxSet:{ko:'AI 설정'" in html
      and "v274BarHide:{ko:'하단 바 숨기기'" in html and "v274BarShow:{ko:'하단 바 펼치기'" in html)
check('언어 바뀔 때 메뉴·하단 바 라벨 갱신 — v215ApplyLang 이 v274ApplyLang 을 부른다',
      "if(typeof v274ApplyLang === 'function') v274ApplyLang();" in html
      and func_src(html, 'v274ApplyLang').find("at('v274BarHideBtn', 'v274BarHide')") > 0
      and func_src(html, 'v274ApplyLang').find("at('v274BarShowBtn', 'v274BarShow')") > 0
      and func_src(html, 'v274ApplyLang').find('v274CtxPaint') > 0)

print('\n[③ JS 정적 — 롱프레스 조건·차단·clamp·닫힘·동작]')
block = html[html.find('  var V274_LONGPRESS_MS = 450;'):html.find('  (function v274Wire(){')]
check('상수 — V274_LONGPRESS_MS 450 · V274_MOVE_TOL 10 · V274_EDGE_PAD 8 · 저장 키 jb274_bar_hidden_v1',
      'var V274_LONGPRESS_MS = 450;' in html and 'var V274_MOVE_TOL = 10;' in html
      and 'var V274_EDGE_PAD = 8;' in html and "var V274_BAR_KEY = 'jb274_bar_hidden_v1';" in html)
bt = func_src(html, 'v274CtxBlockedTarget')
check('발동 차단 — 버튼·링크·입력칸(BUTTON/A/INPUT/SELECT/TEXTAREA/LABEL) · role=button · onclick · 아이콘 타일/패널/카드 클래스 · cursor:pointer',
      all(t in bt for t in ['BUTTON:1', 'A:1', 'INPUT:1', 'SELECT:1', 'TEXTAREA:1', 'LABEL:1'])
      and "ROLES = { button:1, link:1, menuitem:1, tab:1" in bt
      and "n.getAttribute('onclick')" in bt and "v274CtxHasClass(n, 'v209panel')" in bt and "v274CtxHasClass(n, 'ncard')" in bt
      and "String(cs.cursor || '') === 'pointer'" in bt and "String(n.id || '') === 'aiModal'" in bt)
om = func_src(html, 'v274CtxOtherModalOpen')
check('다른 창 열림 차단 — v178TopLayer(aiModal 외) · v265First · v271AsstManual · v271TrManual · v265BgModal/통화/일기 · v215Fan.on · v245Sheet · v269Picker · .promodal',
      om.find('v178TopLayer') > 0 and om.find('v265First') > 0 and om.find('v271AsstManual') > 0
      and om.find('v245Sheet') > 0 and om.find('v269Picker') > 0 and "querySelectorAll('.promodal')" in om
      and om.find("v274CtxHasClass(fan, 'on')") > 0
      and om.find("if(st && !st.hidden) return true;") > 0 and om.find("if(main && main.hidden) return true;") > 0)
down = func_src(html, 'v274CtxDown')
check('롱프레스 — setTimeout(V274_LONGPRESS_MS) · 다시 v274CtxCanStart 확인 · navigator.vibrate(15) 가드 · click 1회 suppress(600ms)',
      down.find('}, V274_LONGPRESS_MS);') > 0 and down.find('if(!v274CtxCanStart(p.target))') > 0
      and down.find("navigator.vibrate(15)") > 0 and down.find('v274CtxSuppress = true;') > 0
      and down.find('v274CtxSuppress = false; }, 600)') > 0)
mv = func_src(html, 'v274CtxMove')
check('움직임 차단 — 10px(V274_MOVE_TOL) 넘게 움직이면 취소(v274CtxCancel) · ctxUp 도 취소',
      mv.find('Math.abs(dx) > V274_MOVE_TOL || Math.abs(dy) > V274_MOVE_TOL') > 0 and mv.find('v274CtxCancel()') > 0
      and func_src(html, 'v274CtxUp').find('v274CtxCancel()') > 0)
opn = func_src(html, 'v274CtxOpenAt')
check('위치 clamp — 누른 자리 +10 옆으로 · 오른쪽 자리 없으면 왼쪽으로 · 좌우 8px(EDGE_PAD) 안 · 상하 화면 밖으로 안 나감 · transform-origin 을 누른 쪽으로',
      opn.find('var left = px + 10;') > 0 and opn.find('if(left + w + pad > vw) left = px - w - 10;') > 0
      and opn.find('if(left < pad) left = pad;') > 0 and opn.find('if(left + w > vw - pad)') > 0
      and opn.find('var top = py - 14;') > 0 and opn.find('if(top + h + pad > vh) top = vh - h - pad;') > 0
      and opn.find('if(top < pad) top = pad;') > 0 and opn.find('m.style.transformOrigin = ox') > 0
      and opn.find('--v274dx') > 0 and opn.find("m.classList.add('v274open')") > 0)
check('닫힘 배선 — 바깥 pointerdown/touchstart · ESC(keydown) · 스크롤(캡처 + .procard) · aiModal hidden MutationObserver · contextmenu preventDefault(입력칸 예외)',
      "document.addEventListener('pointerdown', v274CtxOnOutside, true);" in html
      and "document.addEventListener('touchstart', v274CtxOnOutside, true);" in html
      and "document.addEventListener('keydown', v274CtxOnEsc, true);" in html
      and "document.addEventListener('scroll', v274CtxOnScroll, true);" in html
      and "pc.addEventListener('scroll', v274CtxOnScroll, { passive:true });" in html
      and "new MutationObserver(function(){ try{ if(ai.hidden) v274CtxClose(); }catch(eM){} })" in html
      and "ai.addEventListener('contextmenu', v274CtxOnContextMenu, true);" in html
      and func_src(html, 'v274CtxOnContextMenu').find("if(editable) return;") > 0
      and func_src(html, 'v274CtxOnContextMenu').find('ev.preventDefault()') > 0
      and func_src(html, 'v274CtxOnEsc').find("k === 'Escape'") > 0)
check('항목 동작 — 🎨 v265BgOpen() · ⚙️ aiSettingsBtn.click()(없으면 aiShowSettings) · 메뉴 닫고 실행 · 두 버튼 클릭 배선',
      func_src(html, 'v274CtxPickBg').find('v265BgOpen()') > 0
      and func_src(html, 'v274CtxPickSettings').find("$('aiSettingsBtn')") > 0
      and func_src(html, 'v274CtxPickSettings').find('b.click()') > 0
      and "on('v274CtxBg', 'click'" in html and "on('v274CtxSet', 'click'" in html
      and func_src(html, 'v274CtxPickBg').find('v274CtxClose();') > 0)
check('롱프레스 입력 — PointerEvent 있으면 pointerdown/pointermove/pointerup/pointercancel, 없으면 touchstart/move/end/cancel · window.jb274 노출',
      "window.PointerEvent" in html and "ai.addEventListener('pointerdown'" in html
      and "ai.addEventListener('touchstart'" in html and "window.jb274 = {" in html)

print('\n[④ quickjs — 롱프레스 메뉴 동작]')
Q1 = r'''
var __now = 1000000;
function Date(){ this.getTime = function(){ return __now; }; }
function mkEl(id, opt){
  opt = opt || {};
  var el = { id:id||'', nodeName:opt.tag||'DIV', hidden:!!opt.hidden, className:opt.cls||'', attrs:{}, children:[], textContent:'', title:'',
    _cl:{}, _listeners:{}, offsetWidth:1, style:{ setProperty:function(k,v){ this[k]=v; } } };
  el.classList = { add:function(c){ el._cl[c]=1; }, remove:function(c){ delete el._cl[c]; }, contains:function(c){ return !!el._cl[c]; } };
  el.setAttribute = function(k,v){ el.attrs[k]=String(v); };
  el.getAttribute = function(k){ return (k in el.attrs) ? el.attrs[k] : (k === 'class' ? el.className : null); };
  el.getBoundingClientRect = function(){ return { width: opt.w || 210, height: opt.h || 104, left:0, top:0 }; };
  el.addEventListener = function(ev, fn){ (el._listeners[ev] = el._listeners[ev] || []).push(fn); };
  el.contains = function(n){ while(n){ if(n === el) return true; n = n.parentNode; } return false; };
  el.parentNode = null;
  el.click = function(){ el._clicked = (el._clicked || 0) + 1; };
  return el;
}
var __els = {};
function $(id){ return __els[id] || null; }
var V215_I18N = {};
function v215T(k){ return k; }
var __ls = {};
var localStorage = { getItem:function(k){ return __ls[k]===undefined ? null : __ls[k]; }, setItem:function(k,v){ __ls[k] = String(v); } };
var __timers = [], __seq = 0;
function setTimeout(fn, ms){ __seq++; __timers.push({ id:__seq, fn:fn, ms:ms, dead:false }); return __seq; }
function clearTimeout(id){ for(var i=0;i<__timers.length;i++){ if(__timers[i].id === id) __timers[i].dead = true; } }
var __vib = [];
var navigator = { vibrate:function(v){ __vib.push(v); } };
var window = { innerWidth:360, innerHeight:640, addEventListener:function(){} };
var document = { body:{ classList:{ _c:{}, add:function(c){ this._c[c]=1; }, remove:function(c){ delete this._c[c]; }, contains:function(c){ return !!this._c[c]; } } },
  addEventListener:function(){}, querySelector:function(){ return null; }, querySelectorAll:function(){ return []; } };
var __top = { id:'aiModal' };
function v178TopLayer(){ return __top; }
var __bgOpen = 0, __showSettings = 0;
function v265BgOpen(){ __bgOpen++; return true; }
function aiShowSettings(){ __showSettings++; return true; }
''' + block + r'''
var out = {};
var ai = mkEl('aiModal'); ai.nodeName = 'DIV';
var pro = mkEl('procard'); pro.parentNode = ai;
var empty = mkEl('empty'); empty.parentNode = pro;
var btn = mkEl('b1', { tag:'BUTTON' }); btn.parentNode = pro;
var spanInBtn = mkEl('s1', { tag:'SPAN' }); spanInBtn.parentNode = btn;
var inp = mkEl('i1', { tag:'INPUT' }); inp.parentNode = pro;
var roleBtn = mkEl('r1'); roleBtn.attrs['role'] = 'button'; roleBtn.parentNode = pro;
var onclk = mkEl('o1'); onclk.attrs['onclick'] = 'x()'; onclk.parentNode = pro;
var tile = mkEl('t1', { cls:'v209panel' }); tile.parentNode = pro;
var plain = mkEl('p1', { cls:'procard' }); plain.parentNode = pro;
__els.aiModal = ai; __els.aiMainBox = mkEl('aiMainBox'); __els.aiSettingsBox = mkEl('aiSettingsBox', { hidden:true });
__els.v274BgCtxMenu = mkEl('v274BgCtxMenu', { hidden:true });
__els.v274CtxBgLab = mkEl('v274CtxBgLab'); __els.v274CtxSetLab = mkEl('v274CtxSetLab');
__els.v274CtxBg = mkEl('v274CtxBg', { tag:'BUTTON' }); __els.v274CtxSet = mkEl('v274CtxSet', { tag:'BUTTON' });
__els.aiSettingsBtn = mkEl('aiSettingsBtn', { tag:'BUTTON' });
__els.v274CtxBg.parentNode = __els.v274BgCtxMenu; __els.v274CtxSet.parentNode = __els.v274BgCtxMenu;
out.blockBtn = v274CtxBlockedTarget(btn);
out.blockSpanInBtn = v274CtxBlockedTarget(spanInBtn);
out.blockInp = v274CtxBlockedTarget(inp);
out.blockRole = v274CtxBlockedTarget(roleBtn);
out.blockOnclick = v274CtxBlockedTarget(onclk);
out.blockTile = v274CtxBlockedTarget(tile);
out.blockPlain = v274CtxBlockedTarget(plain);
out.canPlain = v274CtxCanStart(plain);
out.canBtn = v274CtxCanStart(btn);
/* 다른 모달 열림 */
__els.v271AsstManual = mkEl('v271AsstManual', { hidden:false });
out.canManual = v274CtxCanStart(plain);
__els.v271AsstManual.hidden = true;
__els.v265First = mkEl('v265First', { hidden:false });
out.canFirst = v274CtxCanStart(plain);
__els.v265First.hidden = true;
__top = { id:'v265BgModal' };
out.canTop = v274CtxCanStart(plain);
__top = { id:'aiModal' };
__els.aiSettingsBox.hidden = false;
out.canSettings = v274CtxCanStart(plain);
__els.aiSettingsBox.hidden = true;
ai.hidden = true;
out.canHidden = v274CtxCanStart(plain);
ai.hidden = false;
/* 타이머 → 메뉴 열림 */
var menu = __els.v274BgCtxMenu;
out.downOk = v274CtxDown(120, 300, plain);
out.timerCount0 = __timers.length;
out.lpMs = __timers[0] ? __timers[0].ms : -1;
out.openBefore = v274CtxIsOpen();
__timers[0].fn();
out.openAfter = v274CtxIsOpen();
out.menuHidden = menu.hidden;
out.menuOpenCls = menu.classList.contains('v274open');
out.vib = __vib[0];
out.left1 = menu.style.left; out.top1 = menu.style.top; out.origin1 = menu.style.transformOrigin; out.dx1 = menu.style['--v274dx'];
/* 움직임 10px 이내는 유지 · 10px 초과는 취소 */
v274CtxClose();
out.d2 = v274CtxDown(100, 100, plain);
var tid = __timers[__timers.length - 1].id;
out.move8 = v274CtxMove(108, 104);
out.move15 = v274CtxMove(116, 100);
out.cancelled = __timers.filter(function(t){ return t.id === tid; })[0].dead;
/* 취소된 타이머가 불려도 안 열린다 */
__timers.filter(function(t){ return t.id === tid; })[0].fn();
out.stillClosed = v274CtxIsOpen() === false;
/* 오른쪽 끝 · 아래 끝 clamp */
v274CtxOpenAt(340, 630);
out.left2 = menu.style.left; out.top2 = menu.style.top; out.origin2 = menu.style.transformOrigin; out.dx2 = menu.style['--v274dx'];
/* 왼쪽 위 끝 clamp */
v274CtxClose();
v274CtxOpenAt(2, 1);
out.left3 = menu.style.left; out.top3 = menu.style.top; out.origin3 = menu.style.transformOrigin;
/* ESC 닫기 */
__now += 500;
out.esc = v274CtxOnEsc({ key:'Escape' });
out.afterEsc = v274CtxIsOpen();
/* suppress click 1회 삼키기 (배경 클릭은 메뉴 안 닫고 삼킴) */
v274CtxOpenAt(100, 200);
var cd = { pd:0, sp:0 };
v274CtxOnClickCapture({ target: plain, preventDefault:function(){ cd.pd++; }, stopPropagation:function(){ cd.sp++; } });
out.supPd = cd.pd; out.supSp = cd.sp; out.afterSuppressOpen = v274CtxIsOpen();
/* suppress 가 이미 풀렸으니 바깥 탭은 닫힌다 (120ms 뒤) */
__now += 200;
v274CtxOnOutside({ target: plain });
out.closedByOutside = v274CtxIsOpen();
/* 메뉴 항목 클릭은 suppress 상태여도 통과 */
v274CtxOpenAt(100, 200);
var cd2 = { pd:0, sp:0 };
v274CtxOnClickCapture({ target: __els.v274CtxBg, preventDefault:function(){ cd2.pd++; }, stopPropagation:function(){ cd2.sp++; } });
out.inMenuPd = cd2.pd; out.inMenuOpen = v274CtxIsOpen();
out.pickBg = v274CtxPickBg();
out.bgCalls = __bgOpen; out.afterPickOpen = v274CtxIsOpen();
/* AI 설정 항목 */
v274CtxOpenAt(100, 200);
out.pickSet = v274CtxPickSettings();
out.setClicks = __els.aiSettingsBtn._clicked || 0; out.afterPickSetOpen = v274CtxIsOpen();
/* 스크롤 닫기 */
v274CtxOpenAt(100, 200);
out.scrollRet = v274CtxOnScroll();
out.afterScrollOpen = v274CtxIsOpen();
/* contextmenu — 입력칸은 허용 · 배경은 preventDefault */
__els.aiCtx = mkEl('v274BgCtxMenu');
var cm1 = { pd:0, preventDefault:function(){ cm1.pd++; } };
v274CtxOnContextMenu({ target: inp, preventDefault:cm1.preventDefault });
var cm2 = { pd:0, preventDefault:function(){ cm2.pd++; } };
v274CtxOnContextMenu({ target: plain, preventDefault:cm2.preventDefault });
out.cmInput = cm1.pd; out.cmPlain = cm2.pd;
JSON.stringify(out);
'''
try:
    q1 = json.loads(quickjs.Context().eval(Q1))
except Exception as exc:  # noqa: BLE001
    q1 = {}
    print('  quickjs(ctx) 오류:', str(exc)[:400])
check('차단 대상 — 버튼·버튼 안 span·입력칸·role=button·onclick·타일(v209panel) true · 빈 배경(plain) false · canStart true/false',
      q1.get('blockBtn') is True and q1.get('blockSpanInBtn') is True and q1.get('blockInp') is True
      and q1.get('blockRole') is True and q1.get('blockOnclick') is True and q1.get('blockTile') is True
      and q1.get('blockPlain') is False and q1.get('canPlain') is True and q1.get('canBtn') is False, str(q1)[:220])
check('다른 모달·설명서·첫 안내·다른 top layer·AI 설정 화면·비서 닫힘 모두 차단',
      q1.get('canManual') is False and q1.get('canFirst') is False and q1.get('canTop') is False
      and q1.get('canSettings') is False and q1.get('canHidden') is False, str(q1)[:220])
check('450ms 타이머 → 메뉴 열림 · 햅틱 15 · .v274open · aria-hidden=false · 누른 자리 (120,300) → left 130px top 286px · origin left top',
      q1.get('downOk') is True and q1.get('lpMs') == 450 and q1.get('openBefore') is False
      and q1.get('openAfter') is True and q1.get('menuHidden') is False and q1.get('menuOpenCls') is True
      and q1.get('vib') == 15 and q1.get('left1') == '130px' and q1.get('top1') == '286px'
      and q1.get('origin1') == 'left top' and q1.get('dx1') == '-10px', str({k: q1.get(k) for k in ['lpMs','openAfter','left1','top1','origin1','dx1']}))
check('움직임 8px·4px 은 아직 유지 · 16px 이동하면 취소(타이머 dead) · 취소된 타이머가 울려도 안 열림',
      q1.get('d2') is True and q1.get('move8') is False and q1.get('move15') is True
      and q1.get('cancelled') is True and q1.get('stillClosed') is True, str({k: q1.get(k) for k in ['move8','move15','cancelled','stillClosed']}))
check('clamp — 오른쪽 끝(340,630) → left 120px top 528px origin right bottom dx 10px · 왼쪽 위(2,1) → left 12px top 8px origin left top',
      q1.get('left2') == '120px' and q1.get('top2') == '528px' and q1.get('origin2') == 'right bottom' and q1.get('dx2') == '10px'
      and q1.get('left3') == '12px' and q1.get('top3') == '8px' and q1.get('origin3') == 'left top',
      str({k: q1.get(k) for k in ['left2','top2','origin2','dx2','left3','top3','origin3']}))
check('ESC 닫힘 · suppress click 1회 삼킴(메뉴는 유지) · 바깥 탭 닫힘 · 메뉴 항목 클릭은 통과 후 🎨 v265BgOpen 호출, ⚙️ aiSettingsBtn.click 호출, 스크롤 닫힘',
      q1.get('esc') == 'closed' and q1.get('afterEsc') is False and q1.get('supPd') == 1 and q1.get('supSp') == 1
      and q1.get('afterSuppressOpen') is True and q1.get('closedByOutside') is False
      and q1.get('inMenuPd') == 0 and q1.get('inMenuOpen') is True and q1.get('pickBg') is True and q1.get('bgCalls') == 1
      and q1.get('afterPickOpen') is False and q1.get('pickSet') is True and q1.get('setClicks') == 1
      and q1.get('afterPickSetOpen') is False and q1.get('scrollRet') is True and q1.get('afterScrollOpen') is False,
      str({k: q1.get(k) for k in ['esc','supPd','closedByOutside','inMenuPd','bgCalls','setClicks','afterScrollOpen']}))
check('contextmenu — 입력칸(INPUT)은 기본 메뉴 허용(pd 0) · 빈 배경은 preventDefault(pd 1)',
      q1.get('cmInput') == 0 and q1.get('cmPlain') == 1, str((q1.get('cmInput'), q1.get('cmPlain'))))

print('\n[⑤ 하단 바 — 4칸 균등 배치 · 세로 정중앙 · ⌄ 숨기기 / ⌃ 펼치기]')
bar = cut('<div class="btools" id="bottomToolsBar">', '<div class="toolmodal" id="padModal"', html)
check('4칸 균등 배치 CSS — .btools width 100% · justify-content:space-evenly · align-items:center · box-sizing:border-box · padding 2px · min-height 46px(+safe) · gap 0 (v276 아이콘 확대)',
      '.btools{padding:2px 8px calc(2px + env(safe-area-inset-bottom));gap:0;min-height:calc(58px + env(safe-area-inset-bottom));' in v274css
      and 'justify-content:space-evenly;align-items:center;box-sizing:border-box;' in v274css
      and 'position:fixed;left:0;right:0;bottom:0' in cut('.btools{', '}', html))
check('네 슬롯이 같은 너비 — #v269QuickRow display:contents 로 바로가기 3개가 바의 직계 flex 항목 · #v269CamBar 와 .v269qbtn 모두 flex:1 1 0 · 가운데 정렬',
      '#bottomToolsBar #v269QuickRow{display:contents}' in v274css
      and '#bottomToolsBar > #v269CamBar,' in v274css and '#bottomToolsBar > #v269QuickRow > .v269qbtn{flex:1 1 0;min-width:0;width:auto;height:56px;margin:0;' in v274css
      and 'display:flex;align-items:center;justify-content:center}' in v274css)
check('아이콘 크기 — .v269qbtn 높이 46px · .v269qico 42px · 21px (v276 확대 — 흰색 바탕에 꽉 차게 · 위로 튀어나오지 않음)',
      '#bottomToolsBar .v269qbtn .v269qico{width:52px;height:52px;font-size:26px}' in v274css)
check('카메라 폴더 펼칠 때 — 바로가기 버튼 숨김(display:none) · #v269CamBar 가 한 줄 전체(flex:1 1 100%) · #v269CamFolder.on max-width min(280px, 100vw-64px) 로 잘리지 않게',
      '#bottomToolsBar.v273camopen #v269QuickRow .v269qbtn{display:none}' in v274css
      and '#bottomToolsBar.v273camopen > #v269CamBar{flex:1 1 100%}' in v274css
      and '#v269CamFolder.on{max-width:min(300px,calc(100vw - 64px));opacity:1;margin-left:0}' in v274css)
check('⌄ 숨기기 버튼 마크업 — #bottomToolsBar 안 맨 끝 · 가운데 절대 위치 · ⌄ · aria-label/title/aria-controls/aria-expanded',
      'id="v274BarHideBtn"' in bar and '>⌄</button>' in bar
      and bar.find('id="v234DrawerBtn"') < bar.find('id="v274BarHideBtn"')
      and '<button type="button" id="v274BarHideBtn" aria-controls="bottomToolsBar" aria-expanded="true" aria-label="하단 바 숨기기" title="하단 바 숨기기">⌄</button>' in bar
      and '#v274BarHideBtn{position:absolute;left:50%;top:-15px;transform:translateX(-50%);z-index:2;' in v274css)
check('⌃ 복구 탭 마크업 — #bottomToolsBar 바로 밖 · fixed 맨 아래 가운데 · ⌃ · hidden 기본 · aria-label/title',
      'id="v274BarShowBtn" aria-controls="bottomToolsBar" aria-label="하단 바 펼치기" title="하단 바 펼치기" hidden>⌃</button>' in html
      and html.find('id="v274BarHideBtn"') < html.find('id="v274BarShowBtn"')
      and html.find('id="bottomToolsBar"') < html.find('id="v274BarShowBtn"')
      and '#v274BarShowBtn{position:fixed;left:50%;bottom:0;transform:translateX(-50%);z-index:46;' in v274css
      and '#v274BarShowBtn[hidden]{display:none}' in v274css)
check('숨김/펼침 CSS — .v274barhidden translateY(100%)+opacity 0 · body.v274barhidden .pad 줄임 · hide/show 탭 다크 테마 대응 · transition .24s',
      '#bottomToolsBar.v274barhidden{transform:translateY(100%);opacity:0;pointer-events:none}' in v274css
      and 'body.v274barhidden .pad{height:calc(10px + env(safe-area-inset-bottom))}' in v274css
      and 'html[data-theme="dark"] #v274BarHideBtn{' in v274css and 'html[data-theme="dark"] #v274BarShowBtn{' in v274css
      and 'transition:transform .24s cubic-bezier(.22,.72,.2,1),opacity .2s ease' in v274css)
check('숨김/펼침 JS 배선 — v274BarHideBtn/ShowBtn 클릭 · v274BarInit 초기화 · 저장 jb274_bar_hidden_v1 · 숨길 때 폴더 닫고 v273camopen 제거',
      "on('v274BarHideBtn', 'click'" in html and "on('v274BarShowBtn', 'click'" in html
      and "try{ v274BarInit(); }catch(eB){}" in html
      and "localStorage.setItem(V274_BAR_KEY, hidden ? '1' : '0')" in html
      and func_src(html, 'v274BarSetHidden').find("bar.classList.remove('v273camopen')") > 0)

Q2 = r'''
var __ls = {};
var V274_BAR_KEY = 'jb274_bar_hidden_v1';
var localStorage = { getItem:function(k){ return __ls[k]===undefined ? null : __ls[k]; }, setItem:function(k,v){ __ls[k] = String(v); } };
function mkEl(id){
  var el = { id:id||'', hidden:false, attrs:{}, _cl:{} };
  el.classList = { add:function(c){ el._cl[c]=1; }, remove:function(c){ delete el._cl[c]; }, contains:function(c){ return !!el._cl[c]; } };
  el.setAttribute = function(k,v){ el.attrs[k]=String(v); };
  el.getAttribute = function(k){ return el.attrs[k] || null; };
  return el;
}
var __els = { bottomToolsBar:mkEl('bottomToolsBar'), v274BarHideBtn:mkEl('v274BarHideBtn'), v274BarShowBtn:mkEl('v274BarShowBtn'),
  v269CamFolder:mkEl('v269CamFolder'), v269CamBtn:mkEl('v269CamBtn') };
function $(id){ return __els[id] || null; }
var document = { body: mkEl('body') };
''' + '\n'.join(func_src(html, n) for n in ['v274BarSetHidden', 'v274BarIsHidden', 'v274BarHide', 'v274BarShow', 'v274BarInit']) + r'''
var out = {};
out.initDefault = v274BarInit();
out.defaultHidden = __els.bottomToolsBar.classList.contains('v274barhidden');
out.showHidden0 = __els.v274BarShowBtn.hidden;
__els.v269CamFolder.classList.add('on'); __els.bottomToolsBar.classList.add('v273camopen');
out.hideRet = v274BarHide();
out.hiddenCls = __els.bottomToolsBar.classList.contains('v274barhidden');
out.bodyCls = document.body.classList.contains('v274barhidden');
out.showHidden1 = __els.v274BarShowBtn.hidden;
out.aria = __els.v274BarHideBtn.attrs['aria-expanded'];
out.folderOn = __els.v269CamFolder.classList.contains('on');
out.camOpen = __els.bottomToolsBar.classList.contains('v273camopen');
out.saved1 = __ls['jb274_bar_hidden_v1'];
out.showRet = v274BarShow();
out.hiddenCls2 = __els.bottomToolsBar.classList.contains('v274barhidden');
out.bodyCls2 = document.body.classList.contains('v274barhidden');
out.showHidden2 = __els.v274BarShowBtn.hidden;
out.saved0 = __ls['jb274_bar_hidden_v1'];
__ls['jb274_bar_hidden_v1'] = '1';
out.lsHidden = v274BarIsHidden();
out.initSaved = v274BarInit();
out.restoredCls = __els.bottomToolsBar.classList.contains('v274barhidden');
out.restoredShow = __els.v274BarShowBtn.hidden;
JSON.stringify(out);
'''
try:
    q2 = json.loads(quickjs.Context().eval(Q2))
except Exception as exc:  # noqa: BLE001
    q2 = {}
    print('  quickjs(bar) 오류:', str(exc)[:400])
check('quickjs: 기본 펼침 — barInit 후 숨김 아님 · ⌃ 탭 hidden · barHide → v274barhidden(body 포함) · ⌃ 표시 · aria-expanded=false · 펼친 카메라 폴더 닫힘 · 저장 1',
      q2.get('initDefault') is False and q2.get('defaultHidden') is False and q2.get('showHidden0') is True
      and q2.get('hideRet') is True and q2.get('hiddenCls') is True and q2.get('bodyCls') is True
      and q2.get('showHidden1') is False and q2.get('aria') == 'false' and q2.get('folderOn') is False
      and q2.get('camOpen') is False and q2.get('saved1') == '1', str(q2)[:240])
check('quickjs: barShow → 숨김 해제(body 포함) · ⌃ 탭 다시 hidden · 저장 0 · 저장값 1 이면 barInit 이 숨김 상태로 복원',
      q2.get('showRet') is False and q2.get('hiddenCls2') is False and q2.get('bodyCls2') is False
      and q2.get('showHidden2') is True and q2.get('saved0') == '0'
      and q2.get('lsHidden') is True and q2.get('initSaved') is True and q2.get('restoredCls') is True and q2.get('restoredShow') is False,
      str({k: q2.get(k) for k in ['showRet','hiddenCls2','saved0','lsHidden','initSaved','restoredCls','restoredShow']}))

print('\n[⑥ 보존 — v273 하단 한 줄 · 힌트 · v272 설명서 스와이프 차단 · v265 배경]')
check('v273 유지 — jb279_quick_row_v1(v279 분리) · 카메라 폴더 4개 · 2일 힌트 · 설정 퀵 · 다크 모드 · v272 스와이프 차단 · v265 배경 함수',
      "var V273_FIRST_KEY = 'jb273_first_v1';" in html and 'v273SetHintTry' in html and 'v273AsHintTry' in html
      and "var V269_KEY = 'jb287_quick_row_v1';" in html and 'v272TrM' in html
      and 'function v265BgOpen()' in html and 'html[data-theme="dark"]' in html
      and 'id="v265BgModal"' in html and 'id="v273AsHint"' in html)

print('\n' + '=' * 74)
if fails:
    print('v274 실패 %d / %d' % (len(fails), checks[0]))
    for x in fails:
        print('  -', x)
    sys.exit(1)
print('v274 %d개 검사 전부 통과 ✅' % checks[0])
