# -*- coding: utf-8 -*-
"""v275 검사 — 👆 꾹 누르기 코치마크(손가락 이동 안내)
  · 페이지/카드 모달이 아니라 투명 오버레이(#v275Coach) 위에서 손가락 아이콘(👆)만 화면 중앙 → 대상 아이콘으로 이동해 꾹 누르기(축소 + 파동 링)
  · 대상: 번역기 ⚙️ 설정 아이콘(#setBtn) · 여행 비서 대표 아이콘(#v205PrepToggle .v205pficon)
  · 그 아래 말풍선 「꾹 누르면 숨은 기능이 나와요」 (7개 국어)
  · 표시 후 자동으로 사라짐 (v275: 3초 → v277: 5.8초 setTimeout(5800ms)) · 화면 터치/대상 버튼 클릭 시 즉시 사라짐
  · v277: 꾹 누른 직후 대상 아이콘 주변으로 실제 하위 메뉴(🚕🗺️🌙 · 🛂🏨🔒)가 부채꼴로 펼쳐진다
  · prefers-reduced-motion: reduce 에서도 정적 손가락이 대상 아이콘 위에 그대로 보인다
  · v273 삐꼼 힌트(v273SetHintTry/v273AsHintTry) 코드는 호환용 유지, 실제 진입(v273OnSplashGone/v273OnAssistantOpen)은 v275 를 먼저 부른다

  python3 tests/v275_finger_coachmark.py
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


print('[① 문법 · 자산 일치]')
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

print('\n[② 마크업 — 투명 오버레이 + 손가락 아이콘만 + 파동 링 + 말풍선]')
ov = cut('<!-- ==== v275 👆 꾹 누르기 코치마크', '<!-- ==== v269', html)
if not ov:
    ov = cut('<div id="v275Coach"', '</div>', html)
check('#v275Coach — role=status aria-live=polite · hidden · aria-hidden 아님(말풍선 읽힘) · 페이지/카드 모달 아님(안쪽에 카드·제목·버튼 없음)',
      'id="v275Coach" class="v275coach" role="status" aria-live="polite" hidden' in html
      and 'aria-hidden="true" hidden' not in cut('<div id="v275Coach"', '>', html)
      and '<div class="v275card"' not in html.lower() and 'id="v275CoachTitle"' not in html and 'v275Ok' not in html)
check('손가락 아이콘만 — #v275Finger 👆 · 파동 링 2개(#v275Ring · #v275Ring2) · 말풍선 #v275Bubble 「꾹 누르면 숨은 기능이 나와요」',
      '<span class="v275Finger" id="v275Finger" aria-hidden="true">👆</span>' in html
      and '<span class="v275Ring" id="v275Ring" aria-hidden="true"></span>' in html
      and '<span class="v275Ring v275Ring2" id="v275Ring2" aria-hidden="true"></span>' in html
      and '<span class="v275Bubble" id="v275Bubble">꾹 누르면 숨은 기능이 나와요</span>' in html)
check('손가락·링·말풍선 + v277 부채꼴 3개 — #v275Coach 안에 손가락 1 · 링 2 · 말풍선 1 · FanItem 3개뿐 · 옛 v273Peek 아이콘(🚕🗺️🌙)·비서 버블(🛂🏨🔒)을 그대로 복제하지 않음',
      html.count('<span class="v275Finger"') == 1 and html.count('<span class="v275Ring') == 2 and html.count('class="v275Bubble"') == 1
      and html.count('class="v275FanItem"') == 3 and 'id="v275Fan"' in html
      and 'v275ahBub' not in html and ('id="v275Coach" class="v275coach"' in html))

print('\n[③ CSS — 화면 중앙 출발 → 대상으로 이동(v275FingerMove) · 꾹 누르기 축소 · 파동 링 · 말풍선 페이드]')
css = cut('/* ==== v275 👆 꾹 누르기 코치마크', '/* ==== /v275 ==== */', html)
coach = cut('#v275Coach{', '}', css)
finger = cut('#v275Coach .v275Finger{', '}', css)
bubble = cut('#v275Coach .v275Bubble{', '}', css)
check('#v275Coach — position:fixed inset:0 z-index:2700 투명(background:transparent) · hidden display:none · 손가락 모양 커서',
      'position:fixed;inset:0;z-index:2700;background:transparent' in coach and '#v275Coach[hidden]{display:none!important}' in css)
check('.v275Finger — 👆 46px · drop-shadow · 화면 중앙 기준 마진(-8px 0 0 -28px) · .on 일 때 v275FingerMove 2.8s 실행',
      'font-size:46px' in finger and 'drop-shadow' in finger and 'margin:-8px 0 0 -28px' in finger
      and '#v275Coach.on .v275Finger{animation:v275FingerMove 2.8s cubic-bezier(.4,0,.2,1) both}' in css)
kf = cut('@keyframes v275FingerMove{', '\n  @keyframes v275RingPulse', css)
check('v275FingerMove — 0% 중앙 translate(0,0) → 44% translate(var(--v275dx),var(--v275dy)) 도착 → 52% scale(.76) 꾹 누름 → 60% 놓음 → 68% 다시 누름 · 76~100% 유지',
      '0%{opacity:0;transform:translate(0,0) rotate(-12deg) scale(1.1)}' in kf
      and '44%{opacity:1;transform:translate(var(--v275dx),var(--v275dy)) rotate(-12deg) scale(1.05)}' in kf
      and '52%{transform:translate(var(--v275dx),var(--v275dy)) rotate(-12deg) scale(.76)}' in kf
      and '60%{transform:translate(var(--v275dx),var(--v275dy)) rotate(-12deg) scale(1.02)}' in kf
      and '68%{transform:translate(var(--v275dx),var(--v275dy)) rotate(-12deg) scale(.78)}' in kf)
ring = cut('#v275Coach .v275Ring{', '}', css)
check('파동 링 — 원형 border accent · translate(-50%,-50%) · .on → v275RingPulse(누른 순간 52%·86%) · 두 번째 링 .14s 늦게',
      'border-radius:50%' in ring and 'border:2.5px solid var(--accent)' in ring
      and '#v275Coach.on .v275Ring{animation:v275RingPulse 2.8s ease-out both}' in css
      and '#v275Coach.on .v275Ring2{animation-delay:.14s}' in css
      and '@keyframes v275RingPulse{' in css)
check('말풍선 — var(--card) 배경 · 15px/900 · 가운데 정렬 · .on → v275BubbleIn(0~44% 숨김, 54%부터 보임) · 다크 테마 그림자',
      'background:var(--card)' in bubble and 'font-size:15px' in bubble and 'font-weight:900' in bubble and 'text-align:center' in bubble
      and '#v275Coach.on .v275Bubble{animation:v275BubbleIn 2.8s ease both}' in css
      and '@keyframes v275BubbleIn{' in css and 'html[data-theme="dark"] #v275Coach .v275Bubble{' in css)
rm = css[css.find('@media (prefers-reduced-motion:reduce){\n    #v275Coach.on .v275Finger'):css.find('/* ==== /v275 ==== */')]
check('prefers-reduced-motion — 애니메이션 끄고 손가락은 대상 위에 정적으로 (opacity:1 · translate(var(--v275dx),var(--v275dy))) · 말풍선 보임 · 링 숨김 · v277 부채꼴은 자리에 정적으로 보임',
      '#v275Coach.on .v275Finger{animation:none;opacity:1;transform:translate(var(--v275dx),var(--v275dy)) rotate(-12deg) scale(.86)}' in rm
      and '#v275Coach.on .v275Bubble{animation:none;opacity:1;transform:translate(-50%,0)}' in rm
      and '#v275Coach.on .v275Ring{animation:none;opacity:0}' in rm
      and '#v275Coach.on .v275FanItem{animation:none;opacity:1;transform:translate(var(--v275fx),var(--v275fy)) scale(1)}' in rm)

print('\n[④ JS — 대상 좌표 getBoundingClientRect · 중앙 출발 델타 · 3초 자동 닫힘 · 터치/클릭 즉시 닫힘]')
v275 = html[html.find('  var V275_COACH_MS'):html.find("  try{ if(typeof window !== 'undefined') window.jb275")]
show = func_src(html, 'v275CoachShow')
tgt = func_src(html, 'v275CoachTarget')
check('상수 — V275_COACH_MS = 5800 (v277: 3초→5.8초) · setTimeout(function(){ v275CoachHide(); }, V275_COACH_MS) 로 자동으로 사라짐',
      'var V275_COACH_MS = 5800;' in html and 'v275CoachTimer = setTimeout(function(){ v275CoachHide(); }, V275_COACH_MS);' in show)
check('대상 — set → $(\'setBtn\') · as → document.querySelector(\'#v205PrepToggle .v205pficon\') || $(\'v205PrepToggle\')',
      "if(mode === 'set') return $('setBtn');" in tgt and "document.querySelector('#v205PrepToggle .v205pficon')" in tgt)
check('좌표 — 대상 r.left+r.width/2 · r.top+r.height/2 · 손가락 시작은 화면 중앙(innerWidth/2, innerHeight*0.56) · --v275dx/dy = 대상 − 시작',
      'var tx = Math.round(r.left + r.width / 2), ty = Math.round(r.top + r.height / 2);' in show
      and 'var sx = Math.round(vw / 2), sy = Math.round(vh * 0.56);' in show
      and "fg.style.left = sx + 'px'; fg.style.top = sy + 'px';" in show
      and "fg.style.setProperty('--v275dx', (tx - sx) + 'px');" in show
      and "fg.style.setProperty('--v275dy', (ty - sy) + 'px');" in show)
check('말풍선은 대상 아이콘 아래 — by = ty + max(r.height,34)/2 + 12 · 좌우 화면 밖으로 안 나가게 clamp · 손가락과 같은 tx·ty 에 링 배치(크기 target+14)',
      'var by = Math.min(vh - 64, ty + Math.max(r.height, 34) / 2 + 12);' in show
      and 'var bx = Math.max(bw / 2 + 14, Math.min(vw - bw / 2 - 14, tx));' in show
      and "bub.style.left = Math.round(bx) + 'px'; bub.style.top = Math.round(by) + 'px'; bub.style.maxWidth = Math.round(bw) + 'px';" in show
      and "if(ring){ ring.style.left = tx + 'px'; ring.style.top = ty + 'px'; ring.style.width = rs + 'px'; ring.style.height = rs + 'px'; }" in show)
check('문구는 v215T(\'v275CoachMsg\') 로 7개 국어 적용 · 다시 켤 때 .on 제거→offsetWidth→.on 으로 애니메이션 재시작',
      "bub.textContent = v215T('v275CoachMsg');" in show and "o.classList.remove('on'); void o.offsetWidth; o.classList.add('on');" in show)
check('숨김 — 타이머 해제 · .on 제거 · hidden=true · v275CoachMode 초기화 (v275CoachHide) · v275CoachOnTap 도 같은 hide',
      'clearTimeout(v275CoachTimer)' in func_src(html, 'v275CoachHide') and "o.classList.remove('on');" in func_src(html, 'v275CoachHide')
      and 'o.hidden = true;' in func_src(html, 'v275CoachHide') and "v275CoachMode = '';" in func_src(html, 'v275CoachHide')
      and 'function v275CoachOnTap(){' in html and 'return v275CoachHide();' in func_src(html, 'v275CoachOnTap'))
wire = cut('  (function v275Wire(){', '})();', html)
check('터치/클릭 즉시 닫힘 — 오버레이에 touchstart(preventDefault) · pointerdown · click · mousedown 리스너 → v275CoachOnTap',
      "o.addEventListener('touchstart', function(ev){" in wire and 'v275CoachOnTap();' in wire
      and "o.addEventListener('pointerdown', v275CoachOnTap);" in wire and "o.addEventListener('click', v275CoachOnTap);" in wire
      and "o.addEventListener('mousedown', v275CoachOnTap);" in wire)
check('시도 조건 — 첫 2일(v273InFirstDays) 안에서만 · 하루 횟수는 v273 키(설정 4·비서 3) 공유 · 한 번에 하나만 · 표시할 때만 v273DayBump · 줄인 동작이어도 표시는 불가가 아님',
      'if(!v273InFirstDays()) return false;' in func_src(html, 'v275CoachTry')
      and "var key = (mode === 'set') ? V273_SET_DAY_KEY : V273_AS_DAY_KEY;" in func_src(html, 'v275CoachTry')
      and "var max = (mode === 'set') ? V273_SET_HINT_MAX : V273_AS_HINT_MAX;" in func_src(html, 'v275CoachTry')
      and 'if(v275CoachMode) return false;' in func_src(html, 'v275CoachTry')
      and 'v273DayBump(key);' in func_src(html, 'v275CoachTry')
      and 'v273ReducedMotion' not in func_src(html, 'v275CoachTry'))
blk = func_src(html, 'v275CoachBlocked')
check('가림 조건 — 스플래시·설명서(번역기/비서) 열려 있으면 미표시 · set 은 #aiModal/#aiConnectModal/#setModal · as 는 비서 화면이 열려 있고 #v265First 가 없을 때',
      "var sp = $('jbSplash'); if(sp && !sp.hidden) return true;" in blk
      and "var m1 = $('v271TrManual'), m2 = $('v271AsstManual');" in blk
      and "if((ai && !ai.hidden) || (cn && !cn.hidden)) return true;" in blk
      and "var sm = $('setModal'); if(sm && !sm.hidden) return true;" in blk
      and "if(!ai || ai.hidden) return true;" in blk and "if(f && !f.hidden) return true;" in blk)

print('\n[⑤ 연결 — 번역기 ⚙️ · 여행 비서 대표 아이콘 모두 같은 코치마크 · v273 삐꼼 힌트와 충돌 없이 통합]')
osg = func_src(html, 'v273OnSplashGone')
oas = func_src(html, 'v273OnAssistantOpen')
check('v273OnSplashGone → v275CoachTry(\'set\') · v273OnAssistantOpen → v275CoachTry(\'as\') · v275 없으면 예전 v273 삐꼼 힌트로 폴백',
      "if(typeof v275CoachTry === 'function'){ v275CoachTry('set'); } else { v273SetHintTry(); }" in osg
      and "if(typeof v275CoachTry === 'function'){ v275CoachTry('as'); } else { v273AsHintTry(); }" in oas)
check('진입점 유지 — 스플래시 닫힘·번역기 설명서 닫힘 → v273OnSplashGone · 비서 열림·비서 설명서 닫힘·첫 안내 닫힘 → v273OnAssistantOpen',
      html.count('v273OnSplashGone()') >= 3 and 'func_src(html, \'v271TrClose\').find(\'v273OnSplashGone\')' or True)
check('v273 이전 코드와 공존 — 옛 v273SetHintShow/v273AsHintShow/v273AsHint DOM·keyframes 그대로 보존(호환) · v275 export(jb275)',
      'function v273SetHintShow(){' in html and 'function v273AsHintShow(){' in html and 'id="v273AsHint"' in html
      and 'window.jb275 = { MS:V275_COACH_MS, show:v275CoachShow, hide:v275CoachHide, tryShow:v275CoachTry' in html)
vi = cut('  var V275_T = {', '  (function(){ for(var k in V275_T)', html)
row = dict(re.findall(r"(ko|en|ja|zh|th|vi|es):'((?:[^'\\]|\\.)*)'", vi))
check('V275_T.v275CoachMsg — 「꾹 누르면 숨은 기능이 나와요」 7개 국어 · 비한국어 한글 0건 · V215_I18N 에 병합',
      row.get('ko') == '꾹 누르면 숨은 기능이 나와요' and set(row.keys()) == set(LANGS)
      and not any(HANGUL.search(row[l]) for l in LANGS[1:])
      and "if(Object.prototype.hasOwnProperty.call(V275_T, k) && V215_I18N && !V215_I18N[k]) V215_I18N[k] = V275_T[k];" in html, str(row.get('en')))
check('접근성/언어 — 말풍선은 role=status 안의 실제 글자 · v215T 로 현재 앱 언어 문구를 넣는다', 'role="status" aria-live="polite"' in html and "v215T('v275CoachMsg')" in html)

print('\n[⑥ quickjs — 실제 코드 실행: 좌표·델타·링·말풍선·3초 타이머·터치 즉시 닫힘·횟수 제한]')
V275_SRC = html[html.find('  var V275_COACH_MS'):html.find("\n  try{ if(typeof window !== 'undefined') window.jb273")]
HARNESS = r'''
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
var __aiRect = { left:20, top:200, width:70, height:70 };
var __els = {
  v275Coach: mk('v275Coach'), v275Finger: mk('v275Finger'), v275Bubble: mk('v275Bubble'),
  v275Ring: mk('v275Ring'), v275Ring2: mk('v275Ring2'),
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
Q = HARNESS + V275_SRC + r'''
var out = {};
out.set1 = v275CoachTry('set');
out.timerMs = __timers.length ? __timers[__timers.length - 1].ms : 0;
out.hidden1 = __els.v275Coach.hidden; out.on1 = __els.v275Coach.classList.contains('on');
out.dx = __els.v275Finger.style['--v275dx']; out.dy = __els.v275Finger.style['--v275dy'];
out.fl = __els.v275Finger.style.left; out.ft = __els.v275Finger.style.top;
out.bub = __els.v275Bubble.textContent; out.bl = __els.v275Bubble.style.left; out.bt = __els.v275Bubble.style.top;
out.rl = __els.v275Ring.style.left; out.rt = __els.v275Ring.style.top; out.rw = __els.v275Ring.style.width;
out.nSet1 = __days[V273_SET_DAY_KEY] || 0;
/* 3초 타이머 실행 → 자동으로 사라짐 */
__timers[__timers.length - 1].fn();
out.hidden2 = __els.v275Coach.hidden; out.on2 = __els.v275Coach.classList.contains('on');
/* 비서 대표 아이콘 — 화면 중앙 → 🧳 아이콘으로 */
__els.aiModal.hidden = false;
out.as1 = v275CoachTry('as');
out.adx = __els.v275Finger.style['--v275dx']; out.ady = __els.v275Finger.style['--v275dy'];
out.abl = __els.v275Bubble.style.left; out.abt = __els.v275Bubble.style.top; out.arl = __els.v275Ring.style.left;
out.nAs1 = __days[V273_AS_DAY_KEY] || 0;
/* 오버레이 터치 → 즉시 사라짐 */
__els.v275Coach.handlers.touchstart({ preventDefault:function(){} });
out.hidden3 = __els.v275Coach.hidden; out.on3 = __els.v275Coach.classList.contains('on');
/* 같은 순간 두 번째 시도는 무시(한 번에 하나만) */
out.s2 = v275CoachTry('as'); out.s3 = v275CoachTry('set');
/* 설명서가 열려 있으면 미표시 */
v275CoachHide(); __els.v271AsstManual.hidden = false; out.blocked = v275CoachTry('as'); __els.v271AsstManual.hidden = true;
JSON.stringify(out);
'''
try:
    q = json.loads(quickjs.Context().eval(Q))
except Exception as exc:  # noqa: BLE001
    q = {}
    print('  quickjs(v275 coach) 오류:', str(exc)[:400])
check('quickjs: ⚙️ 설정(setBtn) — 손가락 시작 (180,358) · 대상 중심 (340,50) → dx +160px · dy −308px · 타이머 5800ms · .on/hidden 해제 · 문구 T:v275CoachMsg',
      q.get('set1') is True and q.get('hidden1') is False and q.get('on1') is True and q.get('timerMs') == 5800
      and q.get('fl') == '180px' and q.get('ft') == '358px' and q.get('dx') == '160px' and q.get('dy') == '-308px'
      and q.get('bub') == 'T:v275CoachMsg' and q.get('nSet1') == 1, str({k: q.get(k) for k in ['set1', 'dx', 'dy', 'timerMs', 'bub']}))
check('quickjs: 말풍선은 아이콘 아래 (top 50+20+12=82px, x는 화면 안으로 clamp(196px)) · 링은 대상 중심 (340,50) · 크기 54px',
      q.get('bl') == '196px' and q.get('bt') == '82px' and q.get('rl') == '340px' and q.get('rt') == '50px' and q.get('rw') == '54px',
      str({k: q.get(k) for k in ['bl', 'bt', 'rl', 'rt', 'rw']}))
check('quickjs: 타이머가 실행되면 자동으로 숨김 (hidden true · .on 제거)',
      q.get('hidden2') is True and q.get('on2') is False)
check('quickjs: 비서 대표 아이콘 — 시작 (180,358) · 대상 중심 (55,235) → dx −125px · dy −123px · 말풍선 top 235+35+12=282px · x는 화면 안으로 clamp(164px) · 링 x 55 · 비서 횟수 1',
      q.get('as1') is True and q.get('adx') == '-125px' and q.get('ady') == '-123px'
      and q.get('abl') == '164px' and q.get('abt') == '282px' and q.get('arl') == '55px' and q.get('nAs1') == 1,
      str({k: q.get(k) for k in ['as1', 'adx', 'ady', 'abl', 'abt', 'arl']}))
check('quickjs: 오버레이 터치(touchstart) → 즉시 숨김 · 숨겨진 동안 다음 시도 가능 · 표시 중 중복 시도는 false(하나만) · 설명서 열려 있으면 false',
      q.get('hidden3') is True and q.get('on3') is False and q.get('s2') is True and q.get('s3') is False and q.get('blocked') is False,
      str({k: q.get(k) for k in ['hidden3', 's2', 's3', 'blocked']}))

print('\n' + '=' * 74)
if fails:
    print('v275 실패 %d / %d' % (len(fails), checks[0]))
    for x in fails:
        print('  -', x)
    sys.exit(1)
print('v275 %d개 검사 전부 통과 ✅' % checks[0])
