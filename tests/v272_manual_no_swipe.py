# -*- coding: utf-8 -*-
"""v272 검사 — 📖 첫 실행 설명서 좌우 스와이프 닫힘 방지 · 상단 ✕ 버튼 시인성 강화

원준성 님 요청 (2026-12-20):
  · "설명서는 좌우로 닫히지 않게 해 줄래?"
  · "위에 x로 표시하자"

 ① 첫 실행 설명서(#v271TrManual · #v271AsstManual)가 열려 있으면 v178SwipeBlocked() 가 true —
    모달 안쪽(그림·카드)·바깥(어두운 배경) 어디를 좌우로 밀어도 v178SwipeEnd 로 닫히지 않는다.
    · v178SwipeBegin 은 v178SwipeBlocked(ev.target) 로 시작 자체를 막고,
    · v178SwipeEnd 에도 설명서 레이어 가드(시작 뒤 열린 경우까지) 를 둔다.
    · 뒤로 가기(V178_LAYERS · v271BackFirst)와 ✕ · 「설명 닫기」 · 그림 클릭 다음 스텝은 그대로.
 ② 그림 영역(#v271TrStage · #v271AsStage)을 좌우로 12px 넘게 끌었을 때는 클릭(다음 스텝)으로 오인하지 않는다.
 ③ 상단 ✕(.v271Close) — 38px 원형 배지, 라이트 다크 모두 고대비(라이트 검정+흰 ✕ / 다크 주황+검은 ✕).
 ④ 버전 272 / 1.0.137 · 최상단 v272 공지 카드 7개 국어 · assets 바이트 일치.

  python3 tests/v272_manual_no_swipe.py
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


print('[① 버전 · 최상단 v272 공지 · 문법 · assets]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 337 · versionName 1.0.137', vc is not None and int(vc.group(1)) == 337 and vn is not None and vn.group(1) == '1.0.137',
      (vc.group(1) if vc else '') + ' / ' + (vn.group(1) if vn else ''))
check('1.0.137 정확히 9군데 (푸터·여행비서·appVersion 7) · 1.0.71 잔존 0 · 버전 폴백/상수 분리',
      html.count('1.0.137') == 9 and html.count('1.0.71') == 0
      and "ver = '1.0.' + '137'" in html and "var V265_VERSION = '1.0.' + '137', V265_VERSION_CODE = 337;" in html,
      str(html.count('1.0.137')))
cards = re.findall(r'✨ June bee v272 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v272 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 좌우로 밀어도/✕/설명 닫기/오른쪽', len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['좌우로 밀어도', '✕', '설명 닫기', '오른쪽']), str(len(cards)))
check('v275 공지가 각 언어 맨 위 (그 아래 v274·v273·v272·v271) · v274 카드 유지',
      html.count('✨ June bee v275 ') == 7 and html.count('✨ June bee v274 ') == 7 and html.count('✨ June bee v273 ') == 7 and html.count('✨ June bee v272 ') == 7 and html.count('✨ June bee v271 ') == 7
      and html.find('✨ June bee v275 ') < html.find('✨ June bee v274 ') < html.find('✨ June bee v273 ') < html.find('✨ June bee v272 ') < html.find('✨ June bee v271 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v337 " % lg) in html for lg in LANGS))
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

print('\n[② 좌우 스와이프 닫힘 차단 — v178SwipeBlocked · v178SwipeEnd · V178_LAYERS 유지]')
sb = func_src(html, 'v178SwipeBlocked')
se = func_src(html, 'v178SwipeEnd')
check('v178SwipeBlocked — 함수 맨 앞에서 #v271TrManual 또는 #v271AsstManual 이 열려 있으면 true (모달 안·밖 어디서든)',
      "v178El('v271TrManual')" in sb and "v178El('v271AsstManual')" in sb
      and "if((v272TrM && !v272TrM.hidden) || (v272AsM && !v272AsM.hidden)) return true;" in sb
      and sb.find("v272TrM && !v272TrM.hidden") < sb.find('while(n && depth < 30)'))
check('v178SwipeEnd — 설명서 레이어(v271TrManual·v271AsstManual)는 닫지 않고 빈 문자열 반환 (시작 뒤 열린 경우까지)',
      "if(L.id === 'v271TrManual' || L.id === 'v271AsstManual') return '';" in se
      and se.find("L.id === 'v271TrManual'") < se.find('v178CloseLayer(L)'))
check('뒤로 가기 유지 — V178_LAYERS 에 v271AsstManual·v271TrManual 그대로 · v178HandleBack 의 v271BackFirst 그대로',
      "{ id:'v271AsstManual'" in cut('  var V178_LAYERS = [', '\n  ];', html)
      and "{ id:'v271TrManual'" in cut('  var V178_LAYERS = [', '\n  ];', html)
      and 'v271BackFirst()' in func_src(html, 'v178HandleBack'))
check('설명서 닫기 경로 유지 — ✕ · 「설명 닫기」 · 그림 클릭(다음 스텝) · v271BackFirst',
      "on('v271TrClose', 'click', v271TrClose);" in html and "on('v271TrOk', 'click', v271TrClose);" in html
      and "on('v271AsClose', 'click', v271AsClose);" in html and "on('v271AsOk', 'click', v271AsClose);" in html
      and "on('v271TrStage', 'click', v271TrNext);" in html and "on('v271AsStage', 'click', v271AsNext);" in html
      and 'v271BackFirst' in func_src(html, 'v178HandleBack'))

print('\n[③ 그림 영역 좌우 드래그 — 클릭(다음 스텝) 오인 방지]')
check('v271TouchTrack / v271DragClick — 12px 넘게 가로로 끌면(v271Drag[key]=true) 그 뒤 클릭을 버린다',
      'function v271TouchTrack(id, key){' in html and 'function v271DragClick(key){' in html
      and "if(Math.abs(dx) > 12 && Math.abs(dx) > Math.abs(dy) * 1.2) v271Drag[key] = true;" in html
      and "e.addEventListener('touchstart', start, { passive: true });" in html
      and "e.addEventListener('touchmove', move, { passive: true });" in html
      and "e.addEventListener('touchend', end, { passive: true });" in html
      and "e.addEventListener('touchcancel', end, { passive: true });" in html)
check('v271TrNext · v271AsNext 맨 앞에서 v271DragClick — 끌었으면 다음 스텝/닫힘으로 가지 않는다 · 기존 스텝 로직 유지',
      func_src(html, 'v271TrNext').startswith('\n  function v271TrNext(){\n    if(v271DragClick(\'tr\')) return true;')
      and func_src(html, 'v271AsNext').startswith('\n  function v271AsNext(){\n    if(v271DragClick(\'as\')) return true;')
      and 'if(v271TrStep < V271_TR_STEPS){ v271TrStep++; return v271TrPaint(); }' in func_src(html, 'v271TrNext')
      and 'if(v271AsStep < V271_AS_STEPS){ v271AsStep++; return v271AsPaint(); }' in func_src(html, 'v271AsNext'))
check('v271Wire — 두 그림 영역(#v271TrStage·#v271AsStage)에 v271TouchTrack 연결',
      "v271TouchTrack('v271TrStage', 'tr');" in html and "v271TouchTrack('v271AsStage', 'as');" in html)

print('\n[④ 상단 ✕ 버튼 시인성 — .v271Close 38px 원형 배지 · 라이트/다크 고대비]')
cclose = cut('.v271Close{', '}', html)
cdark = cut('html[data-theme="dark"] .v271Close{', '}', html)
cmedia = cut('@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .v271Close{', '}', html)
check('.v271Close — 38px(≥36) 탭 영역 · 원형 · font-size 20px · 굵은 ✕ · 그림자',
      'width:38px;height:38px;min-width:38px;min-height:38px' in cclose
      and 'border-radius:50%' in cclose and 'font-size:20px' in cclose and 'font-weight:900' in cclose
      and 'box-shadow:' in cclose and 'cursor:pointer' in cclose)
check('.v271Close 라이트 모드 — 검정 배지(#1B1E26) + 흰 ✕(#FFFFFF) · 다크 모드 — 주황 배지(#FF7B32) + 검은 ✕(#14110C)',
      'background:#1B1E26' in cclose and 'color:#FFFFFF' in cclose
      and 'background:#FF7B32' in cdark and 'color:#14110C' in cdark
      and 'background:#FF7B32' in cmedia and 'color:#14110C' in cmedia)
check(':active 눌림 반응 · 두 설명서 상단 ✕(#v271TrClose·#v271AsClose) 모두 class="v271Close" · ✕ 글자',
      '.v271Close:active{filter:brightness(.9);transform:scale(.94)}' in html
      and '<button type="button" id="v271TrClose" class="v271Close" aria-label="닫기" title="닫기">✕</button>' in html
      and '<button type="button" id="v271AsClose" class="v271Close" aria-label="닫기" title="닫기">✕</button>' in html)

print('\n[⑤ quickjs — 설명서 열려 있으면 좌우 스와이프는 시작도·종료도 닫지 않는다 · 다른 창은 그대로]')
SWIPE_SRC = cut('  function v178El(id){', '  /* ---------- ② 오른쪽 비서 책갈피', html)
SWIPE_IDS = re.findall(r"\{ id:'([A-Za-z0-9_]+)'", cut('  var V178_LAYERS = [', '\n  ];', html))
SWIPE_HARNESS = r'''
var window = {};
var __els = {};
var __ids = __SWIPE_IDS__;
for(var i = 0; i < __ids.length; i++){ __els[__ids[i]] = { id:__ids[i], hidden:true }; }
if(!__els.v271TrManual) __els.v271TrManual = { id:'v271TrManual', hidden:true };
if(!__els.v271AsstManual) __els.v271AsstManual = { id:'v271AsstManual', hidden:true };
function $(id){ return __els[id] || null; }
var document = { addEventListener:function(){} };
var touchTarget = { nodeName:'DIV', id:'v271TrCard', className:'v271Card', parentNode:null };
var outsideTarget = { nodeName:'BODY', id:'', className:'', parentNode:null };
'''.replace('__SWIPE_IDS__', json.dumps(SWIPE_IDS))

Q1 = SWIPE_HARNESS + SWIPE_SRC + r'''
var out = {};
/* A. 번역기 설명서 열림 — 카드 안쪽을 오른쪽으로 밀기 */
__els.v271TrManual.hidden = false;
out.blockedIn = v178SwipeBlocked(touchTarget);
v178SwipeBegin({ target:touchTarget, touches:[{ clientX:100, clientY:200 }] });
out.startIn = (v178SwStart === null);
out.moveIn = v178SwipeMove({ touches:[{ clientX:260, clientY:200 }] });
out.endIn = v178SwipeEnd({ changedTouches:[{ clientX:260, clientY:200 }] });
out.trHidden1 = __els.v271TrManual.hidden;
/* B. 모달 바깥(어두운 배경)을 왼쪽으로 밀기 */
out.blockedOut = v178SwipeBlocked(outsideTarget);
v178SwipeBegin({ target:outsideTarget, touches:[{ clientX:260, clientY:200 }] });
out.startOut = (v178SwStart === null);
out.endOut = v178SwipeEnd({ changedTouches:[{ clientX:60, clientY:200 }] });
out.trHidden2 = __els.v271TrManual.hidden;
/* C. 스와이프가 시작된 뒤 설명서가 열린 경우 — v178SwipeEnd 가드 */
v178SwStart = { x:100, y:200, ms:(new Date()).getTime(), id:'v271TrManual' };
out.endGuardTr = v178SwipeEnd({ changedTouches:[{ clientX:300, clientY:200 }] });
out.trHidden3 = __els.v271TrManual.hidden;
/* D. 비서 설명서도 동일 */
__els.v271TrManual.hidden = true; __els.v271AsstManual.hidden = false;
out.blockedAs = v178SwipeBlocked(touchTarget);
v178SwipeBegin({ target:touchTarget, touches:[{ clientX:300, clientY:200 }] });
out.startAs = (v178SwStart === null);
out.endAs = v178SwipeEnd({ changedTouches:[{ clientX:100, clientY:200 }] });
out.asHidden1 = __els.v271AsstManual.hidden;
v178SwStart = { x:300, y:200, ms:(new Date()).getTime(), id:'v271AsstManual' };
out.endGuardAs = v178SwipeEnd({ changedTouches:[{ clientX:100, clientY:200 }] });
out.asHidden2 = __els.v271AsstManual.hidden;
/* E. 설명서가 닫혀 있으면 다른 창(v178 창) 스와이프 닫기는 그대로 동작 */
__els.v271AsstManual.hidden = true; __els.noticeModal.hidden = false;
out.blockedOther = v178SwipeBlocked(outsideTarget);
v178SwipeBegin({ target:outsideTarget, touches:[{ clientX:100, clientY:200 }] });
out.startOther = (v178SwStart !== null);
out.endOther = v178SwipeEnd({ changedTouches:[{ clientX:300, clientY:200 }] });
out.noticeHidden = __els.noticeModal.hidden;
/* F. V178_LAYERS 순서 — 설명서가 맨 위 쪽에 그대로 */
out.hasAs = false; out.hasTr = false;
for(var j = 0; j < V178_LAYERS.length; j++){ if(V178_LAYERS[j].id === 'v271AsstManual') out.hasAs = true; if(V178_LAYERS[j].id === 'v271TrManual') out.hasTr = true; }
JSON.stringify(out);
'''
try:
    q1 = json.loads(quickjs.Context().eval(Q1))
except Exception as exc:  # noqa: BLE001
    q1 = {}
    print('  quickjs(swipe) 오류:', str(exc)[:400])
check('quickjs: 번역기 설명서 열림 — 안쪽 스와이프 blocked=true · v178SwipeBegin 시작 안 함(startIn) · move/end 빈 값 · hidden 유지',
      q1.get('blockedIn') is True and q1.get('startIn') is True and q1.get('moveIn') == ''
      and q1.get('endIn') == '' and q1.get('trHidden1') is False, str(q1)[:220])
check('quickjs: 모달 바깥(배경) 스와이프도 blocked=true · 시작 안 함 · 닫히지 않음',
      q1.get('blockedOut') is True and q1.get('startOut') is True and q1.get('endOut') == '' and q1.get('trHidden2') is False)
check('quickjs: 스와이프 시작 뒤 설명서가 열려도 v178SwipeEnd 가드가 닫지 않는다 (번역기·비서)',
      q1.get('endGuardTr') == '' and q1.get('trHidden3') is False
      and q1.get('blockedAs') is True and q1.get('startAs') is True and q1.get('endAs') == '' and q1.get('asHidden1') is False
      and q1.get('endGuardAs') == '' and q1.get('asHidden2') is False)
check('quickjs: 설명서가 닫혀 있으면 다른 창(noticeModal) 좌우 스와이프 닫기는 기존대로 동작 · V178_LAYERS 에 설명서 2개 유지',
      q1.get('blockedOther') is False and q1.get('startOther') is True and q1.get('endOther') == 'right'
      and q1.get('noticeHidden') is True and q1.get('hasAs') is True and q1.get('hasTr') is True)

print('\n[⑥ quickjs — 그림 영역을 끌면 다음 스텝·닫힘 오인 없음 · 탭은 다음 스텝 · ✕/「설명 닫기」 유지]')
V271_SRC = cut('  var V271_TR_KEY = ', "  try{ if(typeof window !== 'undefined') window.jb269 = ", html)
HARNESS = r'''
var window = {};
var V215_I18N = {};
var __ls = {};
var localStorage = { getItem:function(k){ return __ls[k]===undefined?null:__ls[k]; }, setItem:function(k,v){ __ls[k]=String(v); }, removeItem:function(k){ delete __ls[k]; } };
var __prefs = {};
function aiPrefNative(k,v){ __prefs[k]=String(v); return true; }
function EL(id, hidden){
  var self = { id:id, hidden:!!hidden, textContent:'', attrs:{}, _h:{}, _cls:{},
    classList:{ add:function(c){ self._cls[c]=1; }, remove:function(c){ delete self._cls[c]; }, contains:function(c){ return !!self._cls[c]; } },
    addEventListener:function(ev, fn){ (self._h[ev] || (self._h[ev] = [])).push(fn); },
    setAttribute:function(k,v){ self.attrs[k]=v; } };
  self.fire = function(ev, evt){
    var a = self._h[ev] || [], last;
    for(var i = 0; i < a.length; i++){ last = a[i].call(self, evt || {}); }
    return last;
  };
  return self;
}
var __els = {
  v265First:EL('v265First', true), aiModal:EL('aiModal', true), aiConnectModal:EL('aiConnectModal', true),
  v271TrManual:EL('v271TrManual', true), v271AsstManual:EL('v271AsstManual', true), jbSplash:EL('jbSplash', true),
  v271TrStage:EL('v271TrStage', false), v271AsStage:EL('v271AsStage', false),
  v271TrOk:EL('v271TrOk', false), v271AsOk:EL('v271AsOk', false),
  v271TrClose:EL('v271TrClose', false), v271AsClose:EL('v271AsClose', false)
};
var __text = {};
function T(id){ if(__els[id]) return __els[id]; return __text[id] || (__text[id] = EL(id, false)); }
function $(id){ if(__els[id]) return __els[id]; if(id && id.indexOf('v271') === 0) return T(id); return null; }
function v215T(k){ return 'T:' + k; }
function __touch(x, y){ return { touches:[{ clientX:x, clientY:y }] }; }
function __tend(x, y){ return { type:'touchend', changedTouches:[{ clientX:x, clientY:y }], touches:[] }; }
'''
Q2 = HARNESS + V271_SRC + r'''
var out = {};
v271OnSplashGone();
out.show = (__els.v271TrManual.hidden === false);
var st = __els.v271TrStage;
/* 1) 그림 영역을 오른쪽으로 40px 끌고 손을 뗌 + 뒤따라 오는 클릭 → 다음 스텝으로 넘어가지 않는다 */
st.fire('touchstart', __touch(100, 200));
st.fire('touchmove', __touch(140, 200));
st.fire('touchend', __tend(140, 200));
st.fire('click', {});
out.dragStep = T('v271TrStep').textContent;
out.dragHidden = __els.v271TrManual.hidden;
/* 2) 살짝 흔들림(6px) 은 탭으로 인정 → 2/3 */
st.fire('touchstart', __touch(100, 200));
st.fire('touchmove', __touch(106, 201));
st.fire('touchend', __tend(106, 201));
st.fire('click', {});
out.tapStep = T('v271TrStep').textContent;
/* 3) 왼쪽으로 40px 끌기 → 넘어가지 않는다 */
st.fire('touchstart', __touch(200, 200));
st.fire('touchmove', __touch(160, 200));
st.fire('touchend', __tend(160, 200));
st.fire('click', {});
out.dragLStep = T('v271TrStep').textContent;
/* 4) 세로로만 30px 움직임 — 가로 드래그 아님 → 탭으로 인정 → 3/3 */
st.fire('touchstart', __touch(100, 200));
st.fire('touchmove', __touch(101, 230));
st.fire('touchend', __tend(101, 230));
st.fire('click', {});
out.vertStep = T('v271TrStep').textContent;
/* 5) 마지막 3/3 에서 왼쪽으로 끌기+클릭 → 닫히지 않는다 · 그냥 탭이면 닫힘 + 저장 */
st.fire('touchstart', __touch(200, 200));
st.fire('touchmove', __touch(140, 200));
st.fire('touchend', __tend(140, 200));
st.fire('click', {});
out.lastDragHidden = __els.v271TrManual.hidden;
out.lastDragStep = T('v271TrStep').textContent;
st.fire('touchstart', __touch(100, 200));
st.fire('touchend', __tend(100, 200));
st.fire('click', {});
out.lastTapHidden = __els.v271TrManual.hidden;
out.done = __ls['jb271_tr_manual_done'];
JSON.stringify(out);
'''
try:
    q2 = json.loads(quickjs.Context().eval(Q2))
except Exception as exc:  # noqa: BLE001
    q2 = {}
    print('  quickjs(drag tr) 오류:', str(exc)[:400])
check('quickjs: 번역기 설명서 — 좌우로 40px 끌기+클릭은 스텝 그대로(1/3) · 끌어도 닫히지 않음 · 6px 흔들림 탭은 2/3',
      q2.get('show') is True and q2.get('dragStep') == '1 / 3' and q2.get('dragHidden') is False
      and q2.get('tapStep') == '2 / 3', str(q2)[:220])
check('quickjs: 왼쪽 끌기 무시 · 세로 움직임은 탭 인정(3/3) · 마지막 3/3 끌기는 닫힘 무시 · 탭이면 닫힘+저장',
      q2.get('dragLStep') == '2 / 3' and q2.get('vertStep') == '3 / 3'
      and q2.get('lastDragHidden') is False and q2.get('lastDragStep') == '3 / 3'
      and q2.get('lastTapHidden') is True and q2.get('done') == '1')

Q3 = HARNESS + V271_SRC + r'''
var out = {};
v271OnSplashGone();
/* touchcancel 로 끝난 뒤에는 다음 탭이 정상 동작해야 한다 */
var st = __els.v271TrStage;
st.fire('touchstart', __touch(100, 200));
st.fire('touchmove', __touch(104, 200));
st.fire('touchcancel', { type:'touchcancel' });
st.fire('touchstart', __touch(100, 200));
st.fire('touchend', __tend(100, 200));
st.fire('click', {});
out.afterCancelStep = T('v271TrStep').textContent;
/* 하단 「설명 닫기」는 어느 스텝에서든 즉시 닫힘 + 저장 */
__els.v271TrOk.fire('click', {});
out.okHidden = __els.v271TrManual.hidden;
out.okDone = __ls['jb271_tr_manual_done'];
JSON.stringify(out);
'''
try:
    q3 = json.loads(quickjs.Context().eval(Q3))
except Exception as exc:  # noqa: BLE001
    q3 = {}
    print('  quickjs(drag cancel/ok) 오류:', str(exc)[:400])
check('quickjs: touchcancel 뒤 다음 탭은 정상(2/3) · 하단 「설명 닫기」 즉시 닫힘+저장 유지',
      q3.get('afterCancelStep') == '2 / 3' and q3.get('okHidden') is True and q3.get('okDone') == '1', str(q3)[:200])

Q4 = HARNESS + V271_SRC + r'''
var out = {};
__els.aiModal.hidden = false;
v271OnAssistantOpen(false);
out.aShow = (__els.v271AsstManual.hidden === false);
var ast = __els.v271AsStage;
/* 비서 설명서 1/5 — 좌우 끌기+클릭은 무시 */
ast.fire('touchstart', __touch(100, 200));
ast.fire('touchmove', __touch(150, 200));
ast.fire('touchend', __tend(150, 200));
ast.fire('click', {});
out.aDragStep = T('v271AsStep').textContent;
out.aDragHidden = __els.v271AsstManual.hidden;
/* 탭 → 2/5 */
ast.fire('touchstart', __touch(100, 200));
ast.fire('touchend', __tend(100, 200));
ast.fire('click', {});
out.aTapStep = T('v271AsStep').textContent;
/* 상단 ✕(v271AsClose) 즉시 닫힘+저장 유지 */
__els.v271AsClose.fire('click', {});
out.aXHidden = __els.v271AsstManual.hidden;
out.aXDone = __ls['jb271_asst_manual_done'];
JSON.stringify(out);
'''
try:
    q4 = json.loads(quickjs.Context().eval(Q4))
except Exception as exc:  # noqa: BLE001
    q4 = {}
    print('  quickjs(drag as) 오류:', str(exc)[:400])
check('quickjs: 비서 설명서 — 좌우 끌기+클릭 무시(1/8 유지·닫힘 없음) · 탭은 2/8 · 상단 ✕ 즉시 닫힘+저장 유지',
      q4.get('aShow') is True and q4.get('aDragStep') == '1 / 8' and q4.get('aDragHidden') is False
      and q4.get('aTapStep') == '2 / 8' and q4.get('aXHidden') is True and q4.get('aXDone') == '1', str(q4)[:220])

print('\n[⑦ 보존 — v271 설명서 다시 뜨지 않음 · v270 카메라 폴더 · v268 안내 일정 · 자산 일치]')
check('v271 저장 키·재진입 · v270 카메라 폴더(V269_KEY · v269CamFolder) · v268 안내 일정(jb268_notice_sched_v1) 유지',
      "var V271_TR_KEY = 'jb271_tr_manual_done';" in html and "var V271_AS_KEY = 'jb271_asst_manual_done';" in html
      and "var V269_KEY = 'jb287_quick_row_v1';" in html and 'id="v269CamFolder"' in html and 'jb268_notice_sched_v1' in html
      and 'window.JB_YT_STUDY_ENABLED = false;' in html)

print('\n' + '=' * 74)
if fails:
    print('v272 실패 %d / %d' % (len(fails), checks[0]))
    for x in fails:
        print('  -', x)
    sys.exit(1)
print('v272 %d개 검사 전부 통과 ✅' % checks[0])
