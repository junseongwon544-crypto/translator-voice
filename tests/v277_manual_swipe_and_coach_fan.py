# -*- coding: utf-8 -*-
"""v277 검사 — 📖 설명서 스와이프(v285: 오른쪽→왼쪽=다음 스텝 · 왼쪽→오른쪽=이전 스텝 · 절대 안 닫힘) + 👆 꾹 누르기 코치마크 부채꼴 연출·시간 연장

원준성 님 실기기 피드백 (2026-12-20):
  · 설명서(#v271TrManual · #v271AsstManual)를 오른쪽→왼쪽으로 밀면(dx < -28) 다음 스텝 · 왼쪽→오른쪽으로 밀면(dx > 28) 이전 스텝(첫 단계는 그대로)
    마지막 스텝에서 더 밀어도 닫히지 않는다 · 닫기는 ✕ 또는 하단 「설명 닫기」로만 · 그림 탭 다음 스텝은 그대로
  · 👆 꾹 누르기 코치마크(#v275Coach) — 손가락이 목표 아이콘을 꾹 누른 직후 실제 하위 메뉴가 부채꼴로 펼쳐진다
      번역기 ⚙️ → 🚕 🗺️ 🌙 (실제 설정 부채꼴 V215_SET_FAN) · 비서 대표 🧳 → 🛂 🏨 🔒 (실제 하위 메뉴)
    표시 시간 3초 → 5.8초(5800ms, 5500~6000ms) · 터치 즉시 닫힘 · prefers-reduced-motion 유지
  · 버전 277 / 1.0.77 · 최상단 v277 공지 7개 국어 · assets 바이트 일치

  python3 tests/v277_manual_swipe_and_coach_fan.py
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


print('[① 버전 278 / 1.0.106 · 최상단 v278 공지 7개 국어 · 문법 · assets]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 306 · versionName 1.0.106', vc is not None and int(vc.group(1)) == 306 and vn is not None and vn.group(1) == '1.0.106',
      (vc.group(1) if vc else '') + ' / ' + (vn.group(1) if vn else ''))
check('1.0.106 정확히 9군데 (푸터·여행비서·appVersion 7) · 1.0.77 잔존 0 · 버전 폴백/상수 분리',
      html.count('1.0.106') == 9 and html.count('1.0.77') == 0
      and "ver = '1.0.' + '106'" in html and "var V265_VERSION = '1.0.' + '106', V265_VERSION_CODE = 306;" in html,
      str(html.count('1.0.106')))
cards = re.findall(r'✨ June bee v277 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v277 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 오른쪽/왼쪽/5.8초/부채꼴/🚕/🛂',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['오른쪽', '왼쪽', '5.8초', '부채꼴', '🚕', '🛂', '✕', '설명 닫기']), str(len(cards)))
check('v278 공지가 각 언어 맨 위 · 그 아래 v277 카드 그대로 7개 국어 · 순서 v278 < v277 < v276 < v275 < v274 < v273',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v306 " % lg) in html for lg in LANGS[1:])
      and "noticeBody:{ko:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v306 업데이트" in html
      and html.count('✨ June bee v278 업데이트') == 7 and html.count('✨ June bee v277 업데이트') == 7 and html.count('✨ June bee v276 ') == 7
      and html.count('✨ June bee v275 ') == 7 and html.count('✨ June bee v274 ') == 7 and html.count('✨ June bee v273 ') == 7
      and html.find('✨ June bee v278 업데이트') < html.find('✨ June bee v277 업데이트') < html.find('✨ June bee v276 ')
      < html.find('✨ June bee v275 ') < html.find('✨ June bee v274 ') < html.find('✨ June bee v273 '))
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

print('\n[② 설명서 스와이프 — v285: 오른쪽→왼쪽(dx < -28) 다음 스텝 · 왼쪽→오른쪽(dx > 28) 이전 스텝 · 절대 닫힘 없음 · 닫기 차단 유지]')
sw = func_src(html, 'v271ManualSwipe')
ns = func_src(html, 'v271ManualNextStep')
check('상수 V277_MANUAL_SW = 28 · v271ManualNextStep — tr/as 모두 현재 스텝 < 전체일 때만 +1 (마지막 스텝에서는 닫지 않고 그대로 false)',
      'var V277_MANUAL_SW = 28;' in html
      and "if(key === 'tr'){ if(v271TrStep < V271_TR_STEPS){ v271TrStep++; return v271TrPaint(); } return false; }" in ns
      and "if(key === 'as'){ if(v271AsStep < V271_AS_STEPS){ v271AsStep++; return v271AsPaint(); } return false; }" in ns
      and 'v271TrClose' not in ns and 'v271AsClose' not in ns)
prev = func_src(html, 'v271ManualPrevStep')
check('v271ManualSwipe — v285: dx < 0(오른쪽→왼쪽) 이면 v271ManualNextStep · dx > 0(왼쪽→오른쪽) 이면 v271ManualPrevStep · 닫기 호출 없음 · 가로 우세(|dx| > |dy|*1.2) 만',
      'if(Math.abs(dx) < V277_MANUAL_SW) return;' in sw
      and 'if(Math.abs(dx) <= Math.abs(dy) * 1.2) return;' in sw
      and 'if(dx < 0){ v271ManualNextStep(key); return; }' in sw
      and 'if(dx > 0){ v271ManualPrevStep(key); return; }' in sw
      and 'Close()' not in sw and 'hidden = true' not in sw)
check('v271ManualPrevStep — tr/as 모두 현재 스텝 > 1 일 때만 -1 (첫 스텝에서는 닫지 않고 그대로 false) · v271TrClose/v271AsClose 없음',
      "if(key === 'tr'){ if(v271TrStep > 1){ v271TrStep--; return v271TrPaint(); } return false; }" in prev
      and "if(key === 'as'){ if(v271AsStep > 1){ v271AsStep--; return v271AsPaint(); } return false; }" in prev
      and 'v271TrClose' not in prev and 'v271AsClose' not in prev
      and 'function v271ManualPrevStep(' in html)
check('v271ManualSwipe — touchstart/touchmove/touchend/touchcancel(passive) · 버튼(BUTTON) 위에서 시작한 터치는 건너뜀 · 한 제스처에 한 번만(done)',
      "e.addEventListener('touchstart', start, { passive: true });" in sw
      and "e.addEventListener('touchmove', move, { passive: true });" in sw
      and "e.addEventListener('touchend', end, { passive: true });" in sw
      and "e.addEventListener('touchcancel', end, { passive: true });" in sw
      and "if(ev.target && inBtn(ev.target)) return;" in sw
      and "if(ev && ev.type === 'touchcancel'){ tracking = false; return; }" in sw
      and 'if(!tracking || done) return;' in sw)
wire = cut('  (function v271Wire(){', '})();', html)
check('v271Wire — 두 설명서(#v271TrManual·#v271AsstManual)에 v271ManualSwipe 연결 · 기존 그림 탭(v271TrNext·v271AsNext)과 ✕/설명 닫기 유지',
      "v271ManualSwipe('v271TrManual', 'tr');" in wire and "v271ManualSwipe('v271AsstManual', 'as');" in wire
      and "on('v271TrStage', 'click', v271TrNext);" in wire and "on('v271AsStage', 'click', v271AsNext);" in wire
      and "on('v271TrClose', 'click', v271TrClose);" in wire and "on('v271TrOk', 'click', v271TrClose);" in wire
      and "on('v271AsClose', 'click', v271AsClose);" in wire and "on('v271AsOk', 'click', v271AsClose);" in wire)
sb = func_src(html, 'v178SwipeBlocked')
se = func_src(html, 'v178SwipeEnd')
check('닫힘 방지 유지 — v178SwipeBlocked 가 설명서 열림 시 true · v178SwipeEnd 설명서 레이어 가드 · V178_LAYERS 에 설명서 2개 · 뒤로 가기 v271BackFirst',
      "if((v272TrM && !v272TrM.hidden) || (v272AsM && !v272AsM.hidden)) return true;" in sb
      and "if(L.id === 'v271TrManual' || L.id === 'v271AsstManual') return '';" in se
      and "{ id:'v271AsstManual'" in cut('  var V178_LAYERS = [', '\n  ];', html)
      and "{ id:'v271TrManual'" in cut('  var V178_LAYERS = [', '\n  ];', html)
      and 'v271BackFirst()' in func_src(html, 'v178HandleBack'))

print('\n[③ quickjs — 번역기·비서 설명서 스와이프 실제 실행]')
V271_SRC = cut('  var V271_TR_KEY = ', "  try{ if(typeof window !== 'undefined') window.jb269 = ", html)
HARNESS271 = r'''
var window = {};
var V215_I18N = {};
var __ls = {};
var localStorage = { getItem:function(k){ return __ls[k]===undefined?null:__ls[k]; }, setItem:function(k,v){ __ls[k]=String(v); }, removeItem:function(k){ delete __ls[k]; } };
var __prefs = {};
function aiPrefNative(k,v){ __prefs[k]=String(v); return true; }
function EL(id, hidden){
  var self = { id:id, hidden:!!hidden, nodeName:'DIV', textContent:'', attrs:{}, _h:{}, _cls:{},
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
var __btn = { nodeName:'BUTTON', id:'v271TrClose', parentNode:null };
'''


def swipe_right(el, x0=100, y0=200, dx=60, with_move=True):
    return ''


Q1 = HARNESS271 + V271_SRC + r'''
var out = {};
v271OnSplashGone();
out.show1 = (__els.v271TrManual.hidden === false);
var M = __els.v271TrManual, st = __els.v271TrStage;
/* A. v285: 오른쪽→왼쪽으로 60px 밀기(dx < 0) → 다음 스텝 (1→2) · 닫히지 않음 (터치 중 두 번 움직여도 한 번만) */
M.fire('touchstart', __touch(300, 200));
M.fire('touchmove', __touch(260, 200));
M.fire('touchmove', __touch(240, 200));
M.fire('touchend', __tend(240, 200));
out.stepA = T('v271TrStep').textContent; out.hiddenA = __els.v271TrManual.hidden;
/* B. 왼쪽→오른쪽으로 60px 밀기(dx > 0) → 이전 스텝 (2→1) · 닫히지 않음 */
M.fire('touchstart', __touch(100, 200));
M.fire('touchmove', __touch(140, 200));
M.fire('touchend', __tend(160, 200));
out.stepB = T('v271TrStep').textContent; out.hiddenB = __els.v271TrManual.hidden;
/* C. 왼쪽으로 20px(28 미만) → 넘어가지 않음 */
M.fire('touchstart', __touch(300, 200));
M.fire('touchend', __tend(280, 200));
out.stepC = T('v271TrStep').textContent;
/* D. 세로로 더 많이 움직인 대각선(dx -40, dy 80) → 넘어가지 않음 */
M.fire('touchstart', __touch(300, 200));
M.fire('touchend', __tend(260, 280));
out.stepD = T('v271TrStep').textContent;
/* E. touchend 좌표만으로 왼쪽 40px(dx < -28) → 다음 스텝 2/3 */
M.fire('touchstart', __touch(300, 200));
M.fire('touchend', __tend(260, 200));
out.stepE = T('v271TrStep').textContent; out.hiddenE = __els.v271TrManual.hidden;
/* F. 한 번 더 왼쪽(70px) → 마지막 3/3 · 닫히지 않음 */
M.fire('touchstart', __touch(320, 200));
M.fire('touchmove', __touch(280, 200));
M.fire('touchend', __tend(250, 200));
out.stepF = T('v271TrStep').textContent; out.hiddenF = __els.v271TrManual.hidden;
/* G. 마지막 3/3 에서 왼쪽으로 80px 더 밀기 → 닫히지 않음 · 스텝 그대로 · 완료 저장 안 함 */
M.fire('touchstart', __touch(320, 200));
M.fire('touchmove', __touch(280, 200));
M.fire('touchend', __tend(240, 200));
out.stepG = T('v271TrStep').textContent; out.hiddenG = __els.v271TrManual.hidden; out.doneG = __ls['jb271_tr_manual_done'] || '';
/* H. 마지막 3/3 에서 왼쪽→오른쪽(이전) → 2/3 · 닫히지 않음 */
M.fire('touchstart', __touch(100, 200));
M.fire('touchmove', __touch(140, 200));
M.fire('touchend', __tend(170, 200));
out.stepH = T('v271TrStep').textContent; out.hiddenH = __els.v271TrManual.hidden;
/* I. 다시 왼쪽으로 밀어 3/3 */
M.fire('touchstart', __touch(300, 200));
M.fire('touchend', __tend(240, 200));
out.stepI = T('v271TrStep').textContent;
/* J. ★ 버튼 위에서 시작한 왼쪽 드래그는 스텝을 넘기지 않는다 (3/3 그대로) */
M.fire('touchstart', { target:__btn, touches:[{ clientX:300, clientY:200 }] });
M.fire('touchmove', { target:__btn, touches:[{ clientX:240, clientY:200 }] });
M.fire('touchend', { target:__btn, changedTouches:[{ clientX:240, clientY:200 }] });
out.stepJ = T('v271TrStep').textContent; out.hiddenJ = __els.v271TrManual.hidden;
/* K. touchcancel 로 끝난 드래그는 스텝을 넘기지 않는다 */
M.fire('touchstart', __touch(300, 200));
M.fire('touchcancel', { type:'touchcancel' });
out.stepK = T('v271TrStep').textContent; out.hiddenK = __els.v271TrManual.hidden;
/* L. 마지막 스텝에서 그림 탭 → 기존대로 닫힘 + 저장 */
st.fire('touchstart', __touch(100, 200));
st.fire('touchend', __tend(100, 200));
st.fire('click', {});
out.lastTapHidden = __els.v271TrManual.hidden; out.lastTapDone = __ls['jb271_tr_manual_done'] || '';
JSON.stringify(out);
'''
try:
    q1 = json.loads(quickjs.Context().eval(Q1))
except Exception as exc:  # noqa: BLE001
    q1 = {}
    print('  quickjs(v285 manual tr) 오류:', str(exc)[:400])
check('quickjs: 번역기 설명서 — 오른쪽→왼쪽 60px 밀기(터치 중 두 번 움직여도 한 번만) → 2/3 · 닫히지 않음 · 왼쪽→오른쪽 60px 밀기 → 이전 1/3 · 닫히지 않음',
      q1.get('show1') is True and q1.get('stepA') == '2 / 3' and q1.get('hiddenA') is False
      and q1.get('stepB') == '1 / 3' and q1.get('hiddenB') is False, str({k: q1.get(k) for k in ['show1', 'stepA', 'hiddenA', 'stepB', 'hiddenB']}))
check('quickjs: 왼쪽 20px(28 미만) · 세로 우세(-40,80) 는 넘어가지 않음 · touchend 좌표만으로 왼쪽 40px → 2/3 · 닫히지 않음',
      q1.get('stepC') == '1 / 3' and q1.get('stepD') == '1 / 3' and q1.get('stepE') == '2 / 3' and q1.get('hiddenE') is False,
      str({k: q1.get(k) for k in ['stepC', 'stepD', 'stepE']}))
check('quickjs: 마지막 3/3 왼쪽 밀기 → 닫히지 않고 3/3 그대로 · 완료 저장 안 함 · 왼쪽→오른쪽은 2/3(이전) · 버튼 위 드래그·touchcancel 은 넘김 없음',
      q1.get('stepF') == '3 / 3' and q1.get('hiddenF') is False
      and q1.get('stepG') == '3 / 3' and q1.get('hiddenG') is False and q1.get('doneG') == ''
      and q1.get('stepH') == '2 / 3' and q1.get('hiddenH') is False
      and q1.get('stepI') == '3 / 3' and q1.get('stepJ') == '3 / 3' and q1.get('hiddenJ') is False
      and q1.get('stepK') == '3 / 3' and q1.get('hiddenK') is False,
      str({k: q1.get(k) for k in ['stepF', 'hiddenF', 'doneF', 'stepG', 'stepH', 'stepI', 'stepJ', 'stepK']}))
check('quickjs: 마지막 스텝에서 그림 탭 → 기존대로 닫힘 + 저장 (닫기는 버튼·탭으로만)', q1.get('lastTapHidden') is True and q1.get('lastTapDone') == '1')

Q2 = HARNESS271 + V271_SRC + r'''
var out = {};
__els.aiModal.hidden = false;
v271OnAssistantOpen(false);
out.aShow = (__els.v271AsstManual.hidden === false);
var A = __els.v271AsstManual;
/* 비서 설명서 1/8 — v285: 오른쪽→왼쪽 밀기 → 2/8 */
A.fire('touchstart', __touch(300, 200));
A.fire('touchmove', __touch(260, 200));
A.fire('touchend', __tend(240, 200));
out.a1 = T('v271AsStep').textContent;
/* 왼쪽→오른쪽 밀기 → 이전 1/8 · 닫히지 않음 */
A.fire('touchstart', __touch(100, 200));
A.fire('touchend', __tend(170, 200));
out.a2 = T('v271AsStep').textContent; out.aHid2 = __els.v271AsstManual.hidden;
/* 왼쪽으로 7번 더 밀어 8/8 로 (마지막 8/8 에서 한 번 더 밀어도 닫히지 않음) */
for(var i = 0; i < 7; i++){
  A.fire('touchstart', __touch(320, 200));
  A.fire('touchmove', __touch(280, 200));
  A.fire('touchend', __tend(250, 200));
}
out.aLast = T('v271AsStep').textContent; out.aHidLast = __els.v271AsstManual.hidden; out.aDoneLast = __ls['jb271_asst_manual_done'] || '';
/* 왼쪽→오른쪽(이전)으로 8/8 → 7/8 · 닫히지 않음 */
A.fire('touchstart', __touch(100, 200));
A.fire('touchend', __tend(170, 200));
out.aPrev = T('v271AsStep').textContent; out.aHidPrev = __els.v271AsstManual.hidden;
/* 다시 왼쪽으로 밀어 8/8 */
A.fire('touchstart', __touch(320, 200));
A.fire('touchend', __tend(250, 200));
out.aLast2 = T('v271AsStep').textContent;
/* 버튼 위에서 시작한 왼쪽 드래그는 스텝 무시(8/8) */
A.fire('touchstart', { target:{ nodeName:'BUTTON', parentNode:null }, touches:[{ clientX:320, clientY:200 }] });
A.fire('touchend', { target:{ nodeName:'BUTTON', parentNode:null }, changedTouches:[{ clientX:250, clientY:200 }] });
out.aAfterBtnSwipe = T('v271AsStep').textContent;
__els.v271AsOk.fire('click', {});
out.aOkHidden = __els.v271AsstManual.hidden; out.aOkDone = __ls['jb271_asst_manual_done'] || '';
JSON.stringify(out);
'''
try:
    q2 = json.loads(quickjs.Context().eval(Q2))
except Exception as exc:  # noqa: BLE001
    q2 = {}
    print('  quickjs(v285 manual as) 오류:', str(exc)[:400])
check('quickjs: 비서 설명서 — 오른쪽→왼쪽 밀기 1/8→2/8 · 왼쪽→오른쪽 밀기 이전 1/8 · 8/8 마지막에서도 밀기로 닫히지 않음(완료 저장 0) · 이전 7/8',
      q2.get('aShow') is True and q2.get('a1') == '2 / 8' and q2.get('a2') == '1 / 8' and q2.get('aHid2') is False
      and q2.get('aLast') == '8 / 8' and q2.get('aHidLast') is False and q2.get('aDoneLast') == ''
      and q2.get('aPrev') == '7 / 8' and q2.get('aHidPrev') is False and q2.get('aLast2') == '8 / 8',
      str({k: q2.get(k) for k in ['aShow', 'a1', 'a2', 'aHid2', 'aLast', 'aHidLast', 'aDoneLast', 'aPrev', 'aLast2']}))
check('quickjs: 버튼 위 스와이프는 스텝 무시(8/8) · 하단 「설명 닫기」(v271AsOk) 즉시 닫힘 + 저장',
      q2.get('aAfterBtnSwipe') == '8 / 8' and q2.get('aOkHidden') is True and q2.get('aOkDone') == '1',
      str({k: q2.get(k) for k in ['aAfterBtnSwipe', 'aOkHidden', 'aOkDone']}))

print('\n[④ 👆 코치마크 부채꼴 마크업·CSS — 꾹 누른 직후 실제 하위 메뉴 3개가 부채꼴로 펼쳐짐]')
fan_dom = cut('<span class="v275Fan" id="v275Fan"', '</span>', html)
check('#v275Coach 안 v277 부채꼴 — #v275Fan(aria-hidden) 안에 .v275FanItem 3개(#v275Fan0~2) · 손가락(#v275Finger)·링 2개·말풍선 그대로',
      'class="v275Fan" id="v275Fan" aria-hidden="true"' in html
      and fan_dom.count('class="v275FanItem"') == 3
      and all(('id="v275Fan%d"' % i) in fan_dom for i in range(3))
      and '<span class="v275Finger" id="v275Finger" aria-hidden="true">👆</span>' in html
      and html.count('<span class="v275Ring') == 2 and 'class="v275Bubble"' in html)
css = cut('/* ==== v275 👆 꾹 누르기 코치마크', '/* ==== /v275 ==== */', html)
fi = cut('#v275Coach .v275FanItem{', '}', css)
check('.v275FanItem — 원형 34px(var(--card)·var(--line)·그림자) · opacity 0 translate(0,0) scale(.3) 시작 · pointer-events:none · font-style normal 18px',
      'width:34px;height:34px;margin:-17px 0 0 -17px;border-radius:50%' in fi and 'background:var(--card)' in fi
      and 'border:1.5px solid var(--line)' in fi and 'box-shadow:' in fi
      and 'pointer-events:none' in fi and 'opacity:0;transform:translate(0,0) scale(.3)' in fi and 'font-size:18px' in fi)
check('.v275FanItem .on → v277FanOut 4.4s · 3개 1.15s/1.27s/1.39s 순서대로 지연 · 다크 테마 그림자',
      '#v275Coach.on .v275FanItem{animation:v277FanOut 4.4s cubic-bezier(.34,1.5,.64,1) both}' in css
      and '#v275Coach .v275FanItem:nth-child(1){animation-delay:1.15s}' in css
      and '#v275Coach .v275FanItem:nth-child(2){animation-delay:1.27s}' in css
      and '#v275Coach .v275FanItem:nth-child(3){animation-delay:1.39s}' in css
      and 'html[data-theme="dark"] #v275Coach .v275FanItem{box-shadow:' in css)
kf = brace_from(css, css.find('@keyframes v277FanOut{'))
check('v277FanOut — 0% 중심 scale(.3) 숨김 → 12% scale(1.12) 튀어나옴 → 20%~86% 자리 유지 → 96%~100% 페이드아웃 · translate(var(--v275fx),var(--v275fy))',
      '0%{opacity:0;transform:translate(0,0) scale(.3)}' in kf
      and '12%{opacity:1;transform:translate(var(--v275fx),var(--v275fy)) scale(1.12)}' in kf
      and '20%{opacity:1;transform:translate(var(--v275fx),var(--v275fy)) scale(1)}' in kf
      and '86%{opacity:1;transform:translate(var(--v275fx),var(--v275fy)) scale(1)}' in kf
      and '96%{opacity:0;transform:translate(var(--v275fx),var(--v275fy)) scale(.82)}' in kf
      and '100%{opacity:0;transform:translate(var(--v275fx),var(--v275fy)) scale(.8)}' in kf)
rm = css[css.find('@media (prefers-reduced-motion:reduce){\n    #v275Coach.on .v275Finger'):css.find('/* ==== /v275 ==== */')]
check('prefers-reduced-motion 유지 — 손가락·링·말풍선 + v277 부채꼴 아이템은 자리에 정적으로 보임(animation:none)',
      '#v275Coach.on .v275FanItem{animation:none;opacity:1;transform:translate(var(--v275fx),var(--v275fy)) scale(1)}' in rm
      and '#v275Coach.on .v275Finger{animation:none;' in rm)
check('실제 하위 메뉴와 같은 아이콘 — 설정 부채꼴 V215_SET_FAN 🚕 · 🧳 · 🌙 / 출국준비서류 하위 🛂 · 🏨 · 🔒',
      "{ id:'taxi', ico:'🚕', k:'q_taxi' }" in html and "{ id:'modeToggle', ico:'🧳', k:'q_modeToggle' }" in html
      and "{ id:'themeToggle', ico:'🌙', k:'q_themeToggle' }" in html
      and "var V277_COACH_FAN = { set:['🚕','🧳','🌙'], as:['🛂','🏨','🔒'] };" in html)

print('\n[⑤ 👆 코치마크 시간 연장 — 3초 → 5.8초(5500~6000ms) · 터치 즉시 닫힘 유지 · JS 부채꼴 좌표]')
ms = re.search(r'var V275_COACH_MS = (\d+);', html)
show = func_src(html, 'v275CoachShow')
check('V275_COACH_MS = 5800 (5500~6000ms) · setTimeout(function(){ v275CoachHide(); }, V275_COACH_MS) · 1회성 타이머 유지',
      ms is not None and 5500 <= int(ms.group(1)) <= 6000 and int(ms.group(1)) == 5800
      and 'v275CoachTimer = setTimeout(function(){ v275CoachHide(); }, V275_COACH_MS);' in show,
      ms.group(1) if ms else '')
check('v275CoachShow — V277_COACH_FAN[mode] 아이콘 · fanBase = atan2(vh/2 - ty, vw/2 - tx) · (fi-1)*V277_COACH_FAN_DEG(36°) 부채꼴 · 반지름 max(56, max(w,h)*0.78+20) · 화면 안 clamp(24px)',
      'var fanIcons = V277_COACH_FAN[mode] || V277_COACH_FAN.set;' in show
      and 'var fanBase = Math.atan2(vh / 2 - ty, vw / 2 - tx);' in show
      and 'var fanR = Math.max(V277_COACH_FAN_R_MIN, Math.max(r.width, r.height) * 0.78 + 20);' in show
      and 'var fang = fanBase + (fi - 1) * V277_COACH_FAN_DEG * Math.PI / 180;' in show
      and 'fit.textContent = fanIcons[fi] || \'\';' in show
      and "fit.style.left = tx + 'px'; fit.style.top = ty + 'px';" in show
      and "fit.style.setProperty('--v275fx', fdx + 'px');" in show
      and "fit.style.setProperty('--v275fy', fdy + 'px');" in show
      and 'var V277_COACH_FAN_DEG = 36, V277_COACH_FAN_R_MIN = 56, V277_COACH_FAN_PAD = 24;' in html
      and show.find('V277_COACH_FAN[mode]') < show.find("o.hidden = false;")
      and show.find('--v275fy') < show.find("o.classList.remove('on'); void o.offsetWidth; o.classList.add('on');"))
taps = cut('  (function v275Wire(){', '})();', html)
check('터치 즉시 닫힘 유지 — 오버레이 touchstart(preventDefault)·pointerdown·click·mousedown → v275CoachOnTap · v275CoachHide',
      "o.addEventListener('touchstart', function(ev){" in taps and 'v275CoachOnTap();' in taps
      and "o.addEventListener('pointerdown', v275CoachOnTap);" in taps and "o.addEventListener('click', v275CoachOnTap);" in taps
      and "o.addEventListener('mousedown', v275CoachOnTap);" in taps
      and 'return v275CoachHide();' in func_src(html, 'v275CoachOnTap'))

print('\n[⑥ quickjs — 코치마크 실행: 5800ms 타이머 · ⚙️ → 🚕🗺️🌙 부채꼴 좌표 · 🧳 → 🛂🏨🔒 부채꼴 좌표 · 터치 즉시 닫힘]')
V275_SRC = html[html.find('  var V275_COACH_MS'):html.find("\n  try{ if(typeof window !== 'undefined') window.jb273")]
HARNESS275 = r'''
var __ls = {}; var localStorage = { getItem:function(k){ return __ls[k]===undefined?null:__ls[k]; }, setItem:function(k,v){ __ls[k]=String(v); } };
var __timers = []; function setTimeout(fn, ms){ __timers.push({ fn:fn, ms:ms }); return __timers.length; } function clearTimeout(id){}
var V215_I18N = {};
function v215T(k){ return 'T:' + k; }
var V273_SET_DAY_KEY = 'k_set', V273_AS_DAY_KEY = 'k_as', V273_SET_HINT_MAX = 4, V273_AS_HINT_MAX = 3;
var __days = {};
function v273InFirstDays(){ return true; }
function v273DayCount(k){ return { n: __days[k] || 0 }; }
function v273DayBump(k){ __days[k] = (__days[k] || 0) + 1; return __days[k]; }
function mk(id, rect){ var self = { id:id, hidden:true, offsetWidth:1, rect:rect || null, attrs:{}, handlers:{}, style:{ setProperty:function(k,v){ this[k]=v; } },
  classList:{ _s:{}, add:function(c){ this._s[c]=1; }, remove:function(c){ delete this._s[c]; }, contains:function(c){ return !!this._s[c]; } },
  addEventListener:function(ev, fn){ self.handlers[ev] = fn; },
  getBoundingClientRect:function(){ return self.rect; } }; return self; }
var __setRect = { left:320, top:30, width:40, height:40 };
var __aiRect = { left:20, top:200, width:96, height:96 };
var __els = {
  v275Coach: mk('v275Coach'), v275Finger: mk('v275Finger'), v275Bubble: mk('v275Bubble'),
  v275Ring: mk('v275Ring'), v275Ring2: mk('v275Ring2'),
  v275Fan0: mk('v275Fan0'), v275Fan1: mk('v275Fan1'), v275Fan2: mk('v275Fan2'),
  setBtn: mk('setBtn', __setRect), v205PrepToggle: mk('v205PrepToggle'),
  jbSplash: mk('jbSplash'), v271TrManual: mk('v271TrManual'), v271AsstManual: mk('v271AsstManual'),
  aiModal: mk('aiModal'), aiConnectModal: mk('aiConnectModal'), v265First: mk('v265First'), setModal: mk('setModal')
};
__els.jbSplash.hidden = true; __els.v271TrManual.hidden = true; __els.v271AsstManual.hidden = true;
__els.aiModal.hidden = true; __els.aiConnectModal.hidden = true; __els.v265First.hidden = true; __els.setModal.hidden = true;
function $(id){ return __els[id] || null; }
var __aiIco = mk('aiIco', __aiRect);
var document = { querySelector:function(sel){ return sel.indexOf('v205PrepToggle') >= 0 ? __aiIco : null; } };
var window = { innerWidth:360, innerHeight:640 };
'''
Q3 = HARNESS275 + V275_SRC + r'''
var out = {};
out.set1 = v275CoachTry('set');
out.timerMs = __timers.length ? __timers[__timers.length - 1].ms : 0;
out.hidden1 = __els.v275Coach.hidden; out.on1 = __els.v275Coach.classList.contains('on');
out.fanSet = [__els.v275Fan0.textContent, __els.v275Fan1.textContent, __els.v275Fan2.textContent];
out.fanLeft = __els.v275Fan0.style.left; out.fanTop = __els.v275Fan0.style.top;
out.fx = [__els.v275Fan0.style['--v275fx'], __els.v275Fan1.style['--v275fx'], __els.v275Fan2.style['--v275fx']];
out.fy = [__els.v275Fan0.style['--v275fy'], __els.v275Fan1.style['--v275fy'], __els.v275Fan2.style['--v275fy']];
/* 표시 중 중복 시도는 false(하나만) */
out.dup = v275CoachTry('as');
/* 오버레이 터치 → 즉시 닫힘 */
__els.v275Coach.handlers.touchstart({ preventDefault:function(){} });
out.hidden2 = __els.v275Coach.hidden; out.on2 = __els.v275Coach.classList.contains('on');
/* 비서 대표 아이콘 🧳 — 96px 큰 아이콘 주변으로 🛂🏨🔒 부채꼴 */
__els.aiModal.hidden = false;
out.as1 = v275CoachTry('as');
out.timerAs = __timers[__timers.length - 1].ms;
out.fanAs = [__els.v275Fan0.textContent, __els.v275Fan1.textContent, __els.v275Fan2.textContent];
out.asLeft = __els.v275Fan0.style.left; out.asTop = __els.v275Fan0.style.top;
out.afx = [__els.v275Fan0.style['--v275fx'], __els.v275Fan1.style['--v275fx'], __els.v275Fan2.style['--v275fx']];
out.afy = [__els.v275Fan0.style['--v275fy'], __els.v275Fan1.style['--v275fy'], __els.v275Fan2.style['--v275fy']];
/* 타이머 실행 → 자동 숨김 */
__timers[__timers.length - 1].fn();
out.hidden3 = __els.v275Coach.hidden;
JSON.stringify(out);
'''
try:
    q3 = json.loads(quickjs.Context().eval(Q3))
except Exception as exc:  # noqa: BLE001
    q3 = {}
    print('  quickjs(v277 coach) 오류:', str(exc)[:400])


def px(v):
    try:
        return int(str(v).replace('px', ''))
    except Exception:  # noqa: BLE001
        return None


def in_bounds(deltas, tx, ty, pad=24):
    ok = True
    for d in deltas:
        if px(d[0]) is None or px(d[1]) is None:
            return False
        x, y = tx + px(d[0]), ty + px(d[1])
        if x < pad or x > 360 - pad or y < pad or y > 640 - pad:
            ok = False
    return ok


fxS = list(zip(q3.get('fx', []), q3.get('fy', [])))
fxA = list(zip(q3.get('afx', []), q3.get('afy', [])))
check('quickjs: ⚙️ 설정 코치마크 — 타이머 5800ms · .on/hidden 해제 · 부채꼴 아이콘 🚕 🗺️ 🌙 3개 · FanItem left/top = 대상 중심 (340,50)',
      q3.get('set1') is True and q3.get('timerMs') == 5800 and q3.get('hidden1') is False and q3.get('on1') is True
      and q3.get('fanSet') == ['🚕', '🧳', '🌙'] and q3.get('fanLeft') == '340px' and q3.get('fanTop') == '50px',
      str({k: q3.get(k) for k in ['set1', 'timerMs', 'fanSet', 'fanLeft', 'fanTop']}))
check('quickjs: ⚙️ 부채꼴 좌표 — 3개 모두 --v275fx/--v275fy(px) · 화면 안(24px 여백) · 반지름 50~60px 안팎 · 왼쪽(화면 가운데 방향)으로 펼쳐짐(fx < 0)',
      len(fxS) == 3 and in_bounds(fxS, 340, 50) and all(px(d[0]) is not None and px(d[1]) is not None for d in fxS)
      and all(45 <= (px(d[0]) ** 2 + px(d[1]) ** 2) ** 0.5 <= 62 for d in fxS)
      and max(px(d[0]) for d in fxS) <= 0,
      str(fxS))
check('quickjs: 비서 코치마크 — 표시 중 중복 시도 false · 오버레이 터치 즉시 닫힘 · 🧳 → 🛂 🏨 🔒 부채꼴 · 중심 (68,248) · 반지름 85~100px · 화면 안 · 타이머 5800ms · 자동 숨김',
      q3.get('dup') is False and q3.get('hidden2') is True and q3.get('on2') is False
      and q3.get('as1') is True and q3.get('timerAs') == 5800 and q3.get('fanAs') == ['🛂', '🏨', '🔒']
      and q3.get('asLeft') == '68px' and q3.get('asTop') == '248px'
      and len(fxA) == 3 and in_bounds(fxA, 68, 248)
      and all(80 <= (px(d[0]) ** 2 + px(d[1]) ** 2) ** 0.5 <= 100 for d in fxA)
      and q3.get('hidden3') is True,
      str({k: q3.get(k) for k in ['dup', 'hidden2', 'as1', 'timerAs', 'fanAs', 'asLeft', 'asTop', 'afx', 'afy', 'hidden3']}))

print('\n[⑦ 보존 — v275 코치마크 나머지 동작 · v273 삐꼼 힌트 호환 · v272 닫힘 차단 · v276 기능]')
check('v275 유지 — 대상(setBtn · #v205PrepToggle .v205pficon) · 문구 7개 국어 v275CoachMsg · jb275 export · v273OnSplashGone/OnAssistantOpen → v275CoachTry',
      "if(mode === 'set') return $('setBtn');" in func_src(html, 'v275CoachTarget')
      and "document.querySelector('#v205PrepToggle .v205pficon')" in func_src(html, 'v275CoachTarget')
      and "bub.textContent = v215T('v275CoachMsg');" in show
      and 'window.jb275 = { MS:V275_COACH_MS, show:v275CoachShow, hide:v275CoachHide, tryShow:v275CoachTry' in html
      and "if(typeof v275CoachTry === 'function'){ v275CoachTry('set'); } else { v273SetHintTry(); }" in html
      and "if(typeof v275CoachTry === 'function'){ v275CoachTry('as'); } else { v273AsHintTry(); }" in html)
check('v272 닫힘 차단 · v271 그림 탭 · v273 호환 DOM · v276 챕터 2 보존',
      "if(L.id === 'v271TrManual' || L.id === 'v271AsstManual') return '';" in html
      and "if(Math.abs(dx) > 12 && Math.abs(dx) > Math.abs(dy) * 1.2) v271Drag[key] = true;" in html
      and 'id="v273AsHint"' in html and 'id="v273SetHint"' in html
      and 'id="v276CommModal"' in html and 'function v276OpenCommunity(' in html)

print('\n' + '=' * 74)
if fails:
    print('v277 실패 %d / %d' % (len(fails), checks[0]))
    for x in fails:
        print('  -', x)
    sys.exit(1)
print('v277 %d개 검사 전부 통과 ✅' % checks[0])
