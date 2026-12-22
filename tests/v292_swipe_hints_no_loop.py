# -*- coding: utf-8 -*-
"""v292 검사 — June bee v292 (1.0.129) 🚨 비서 모드 ON 번역기 전환 무한 루프 핫픽스

  원준성 님 2026-12-21 제보 (v291 1.0.91 실기기):
   비서 모드 ON 상태로 커뮤니티 → 번역기로 넘어가면 앱이 완전히 멈춘다(100% CPU 무한 루프).
   원인: paintSwipeHints() 가 hide=false(번역기)일 때 #swipeHintRight.hidden=false 로 쓰고,
        끝에서 부른 v291SyncEdgeTabs(hide) 가 비서 모드 ON 이라 다시 hidden=true 로 써서
        hidden 속성이 false→true→false→true 왕복 → MutationObserver 가 매 마이크로태스크마다
        paintSwipeHints() 를 다시 호출.

  검사:
   ① 버전 292 / 1.0.129 · 1.0.129 정확히 9군데 · v292 핫픽스 공지 7개 국어 맨 위 · esprima · assets SHA-256
   ② paintSwipeHints — #swipeHintRight 를 v291SyncEdgeTabs 와 겹쳐 쓰지 않는다 (한 곳에서만 최종값)
   ③ 재진입 가드 _v292Painting + watchSwipeHints 가 자기 자신의 엣지 탭 hidden 변경을 무시
   ④ 다른 엣지 탭(#swipeHintLeft · #swipeHintTransit · #v224EdgeRail · #v291TrCommTab · #v283CommTab ·
      #v291CommTripTab · #v291CommTrTab · #v276CommBackBtn) 왕복 토글 없음 점검
   ⑤ quickjs 시뮬레이션 — 비서 모드 ON / 번역기 / 모달 열기·닫기 / 모드 전환에서 paint 가 수렴하고
      observer 호출이 폭주하지 않는다 (고정 반복 한도 안에서 정지)

  python3 tests/v292_swipe_hints_no_loop.py
"""
import hashlib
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
raw_html = open(path, encoding='utf-8').read()
html = raw_html
try:
    import v290_testlib as _v290tl
    html = _v290tl.inline_modules(html)
except Exception:
    pass

ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
MODULES = ['v160-i18n.js', 'jb215-i18n.js', 'notices.js', 'jb215-data.js', 'help.js', 'tips.js',
           'v234-drawer.js', 'v281-hub.js', 'v238-v279.js']
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-108s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-108s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def func_src(src, name):
    i = src.find('\n  function ' + name + '(')
    indent = 2
    if i < 0:
        i = src.find('\n    function ' + name + '(')
        indent = 4
    if i < 0:
        return ''
    j = src.find('\n' + ' ' * indent + 'function ', i + 5)
    k = src.find('\n' + ' ' * indent + '(function ', i + 5)
    ends = [x for x in [j, k, len(src)] if x > 0]
    return src[i:min(ends)]


def mod(name):
    fp = os.path.join(ROOT, 'modules', name)
    return open(fp, encoding='utf-8').read() if os.path.exists(fp) else ''


def sha(fp):
    return hashlib.sha256(open(fp, 'rb').read()).hexdigest()


# ======================================================================
print('[① 버전 292 / 1.0.129 · v292 핫픽스 공지 7개 국어 · 문법 · assets SHA-256]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 329 · versionName 1.0.129',
      vc is not None and int(vc.group(1)) == 329 and vn is not None and vn.group(1) == '1.0.129',
      (vc.group(1) if vc else '') + '/' + (vn.group(1) if vn else ''))
check('1.0.129 정확히 9군데(푸터 2 + appVersion 7) · 1.0.91 잔존 0 · 폴백/상수 292',
      html.count('1.0.129') == 9 and html.count('1.0.91') == 0
      and "ver = '1.0.' + '129'" in html
      and "var V265_VERSION = '1.0.' + '129', V265_VERSION_CODE = 329;" in html
      and "June bee Version 1.0.129" in html, str(html.count('1.0.129')))
cards = re.findall(r'✨ June bee v292 [^<]*</b><span class="ntx">([^<]*)</span>', html)
ko_need = ['무한 루프', '비서 모드', '커뮤니티', '번역기']
missing = [k for k in ko_need if not cards or k not in cards[0]]
check('v292 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 핵심어 모두',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)] and not missing,
      str(len(cards)) + ' missing=' + str(missing[:4]))
check('v292 카드가 각 언어 noticeBody 안에 유지 (v293 아래 · v291·v290·v289·v288 위)',
      all(("✨ June bee v292 " in html) for _ in LANGS)
      and html.count('✨ June bee v292 ') == 7
      and html.find('✨ June bee v297 ') < html.find('✨ June bee v296 ') < html.find('✨ June bee v295 ') < html.find('✨ June bee v292 ') < html.find('✨ June bee v291 ') < html.find('✨ June bee v290 ')
      < html.find('✨ June bee v289 ') < html.find('✨ June bee v288 '))
blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err_js = True, ''
for b in blocks:
    try:
        esprima.parseScript(b)
    except Exception as exc:  # noqa: BLE001
        ok_js = False
        err_js = str(exc)[:120]
        break
mods_ok = True
for mf in MODULES:
    try:
        esprima.parseScript(mod(mf))
    except Exception as exc:  # noqa: BLE001
        mods_ok = False
        err_js = mf + ': ' + str(exc)[:100]
check('esprima — index.html 인라인 스크립트 + modules/*.js 9개 문법 통과', ok_js and mods_ok, err_js)
same = (sha(os.path.join(ROOT, 'index.html')) == sha(os.path.join(ASSETS, 'index.html')))
for mf in MODULES:
    same = same and os.path.exists(os.path.join(ASSETS, 'modules', mf)) and sha(os.path.join(ROOT, 'modules', mf)) == sha(os.path.join(ASSETS, 'modules', mf))
check('index.html · modules/*.js 9개 root == android assets SHA-256 일치', same, sha(os.path.join(ROOT, 'index.html'))[:12])

# ======================================================================
print('\n[② paintSwipeHints — #swipeHintRight 최종값은 한 곳에서만 · 왕복 쓰기 제거]')
# ======================================================================
paint_src = cut('  function swipeHintEl(which){', '  // 탭을 눌렀을 때', html)
sync_src = cut('  function v291SyncEdgeTabs(hideOverride){',
               "  try{ if(typeof window !== 'undefined'){ window.v291SyncEdgeTabs", html)
check('paintSwipeHints — old 왕복 쓰기 `setSwipeHintHidden(swipeHintEl(\'right\'), hide);` 제거',
      'setSwipeHintHidden(swipeHintEl(\'right\'), hide);' not in paint_src)
check('paintSwipeHints — v291SyncEdgeTabs 가 있으면 비서 탭은 그쪽에 맡기고, 없을 때만 hide || v292EdgeAsstMode() 로 최종값 한 번',
      "if(typeof v291SyncEdgeTabs !== 'function') setSwipeHintHidden(swipeHintEl('right'), hide || v292EdgeAsstMode());" in paint_src
      and "try{ if(typeof v291SyncEdgeTabs === 'function') v291SyncEdgeTabs(hide); }catch(eSync291){}" in paint_src)
check('v292EdgeAsstMode — v285SwipeMode 우선 · 없으면 v175HomeModeSafe 폴백 · === \'assistant\'',
      'function v292EdgeAsstMode(){' in paint_src and "v285SwipeMode() === 'assistant'" in paint_src
      and "v175HomeModeSafe() === 'assistant'" in paint_src)
check('v291SyncEdgeTabs — 비서 모드 ON 이면 #swipeHintRight.hidden=true · #v291TrCommTab.hidden=false (같을 때는 다시 쓰지 않음)',
      "var aHide = hide || (mode === 'assistant');" in sync_src
      and 'if(assist.hidden !== aHide){ try{ assist.hidden = aHide; }catch(e2){} }' in sync_src
      and 'if(trcomm.hidden !== tHide){ try{ trcomm.hidden = tHide; }catch(e4){} }' in sync_src)

# ======================================================================
print('\n[③ 재진입 가드 _v292Painting · watchSwipeHints 자기 변경 무시]')
# ======================================================================
watch_src = cut('  // 모달이 열리고 닫힐 때(hidden 속성 변화)', '  wireSwipeHints();', html)
check('paintSwipeHints — 재진입 가드 _v292Painting (진입 시 true · finally false · 재진입이면 즉시 반환)',
      'var _v292Painting = false;' in paint_src and 'if(_v292Painting) return swipeHintsHidden();' in paint_src
      and '_v292Painting = true;' in paint_src and 'finally {' in paint_src and '_v292Painting = false;' in paint_src)
check('watchSwipeHints — observer 콜백이 _v292Painting 이면 반환 · 자기 엣지 탭 id(v292Own) 변경은 무시 · 진짜 모달 hidden 변화만 paint',
      'if(_v292Painting) return;' in watch_src
      and 'v292Own = { swipeHintTransit:1, swipeHintLeft:1, swipeHintRight:1, v224EdgeRail:1, v291TrCommTab:1 }' in watch_src
      and 'if(!v292Need) return;' in watch_src
      and "attributeFilter: ['hidden']" in watch_src and 'MutationObserver' in watch_src)

# ======================================================================
print('\n[④ 다른 엣지 탭 왕복 토글 없음 점검]')
# ======================================================================
def count_assign(src, el):
    return len(re.findall(r'\b' + re.escape(el) + r'\s*\.\s*hidden\s*=(?!=)', src))

check('#swipeHintLeft · #swipeHintTransit · #v224EdgeRail — 직접 .hidden= 쓰기 없음 (paintSwipeHints 의 setSwipeHintHidden 한 곳뿐 · v297: 왼쪽 대화 탭은 v297LeftHintHide(hide) 로 모드별 첫 화면 규칙)',
      count_assign(html, 'swipeHintLeft') == 0 and count_assign(html, 'swipeHintTransit') == 0
      and count_assign(html, 'v224EdgeRail') == 0
      and 'function v297LeftHintHide(hide){' in paint_src
      and 'setSwipeHintHidden(swipeHintEl(\'left\'), v297LeftHintHide(hide));' in paint_src
      and 'setSwipeHintHidden(swipeHintEl(\'transit\'), hide);' in paint_src
      and 'setSwipeHintHidden(rail, hide);' in paint_src)
check('#swipeHintRight 직접 쓰기는 v291SyncEdgeTabs 안 한 곳뿐 (paint 는 sync 없을 때만 폴백 setSwipeHintHidden)',
      count_assign(html, 'swipeHintRight') == 0 and count_assign(sync_src, 'assist') == 1
      and 'assist.hidden = aHide' in sync_src)
check('#v291TrCommTab .hidden= 쓰기는 v291SyncEdgeTabs 안(trcomm 변수) 한 곳뿐 · id 직접 쓰기 0 · paintSwipeHints 에는 없음',
      count_assign(html, 'v291TrCommTab') == 0 and count_assign(sync_src, 'trcomm') == 1
      and 'trcomm.hidden = tHide' in sync_src and 'v291TrCommTab' not in paint_src)
check('#v283CommTab .hidden= 는 v276PaintTabs 안(v283ct 변수) 한 곳뿐 · id 직접 쓰기 0 · paintSwipeHints/v291SyncEdgeTabs 와 무관',
      count_assign(html, 'v283CommTab') == 0 and count_assign(html, 'v283ct') == 1
      and 'v283ct.hidden = !!commOn' in func_src(html, 'v276PaintTabs')
      and 'v283CommTab' not in paint_src and 'v283CommTab.hidden' not in sync_src)
check('#v291CommTripTab · #v291CommTrTab — .hidden= 쓰기 자체가 없음 (항상 표시 · 라벨/aria 만 갱신)',
      count_assign(html, 'v291CommTripTab') == 0 and count_assign(html, 'v291CommTrTab') == 0)
check('#v276CommBackBtn — 현 index.html 에는 이 id 없음 (커뮤니티 뒤로가기는 #v276CommClose · v276CommBack) · v276PaintTabs 와 충돌 writer 없음',
      'id="v276CommBackBtn"' not in html and 'id="v276CommClose"' in html
      and 'v276CommBackBtn' not in html)

# ======================================================================
print('\n[⑤ quickjs 시뮬레이션 — 비서 모드 ON / 번역기 / 모달 / 모드 전환에서 수렴 (무한 루프 0)]')
# ======================================================================
H = r'''
var __mut = 0, __pending = [], __obs = [], __watching = false, __modalOpen = false, __mode = 'assistant';
var __els = {};
function __mk(id, hidden){
  var _h = !!hidden;
  var el = {
    id: id, style: {}, textContent: '', title: '',
    setAttribute: function(){},
    get hidden(){ return _h; },
    set hidden(v){ v = !!v; if(_h !== v){ _h = v; __mut++; __pending.push({ target: el }); } }
  };
  __els[id] = el; return el;
}
__mk('swipeHintTransit', false); __mk('swipeHintLeft', false); __mk('swipeHintRight', false);
__mk('v224EdgeRail', false); __mk('v291TrCommTab', true);
__mk('v291TrCommTabLab', false); __mk('v291CommTripTabLab', false); __mk('v291CommTrTabLab', false);
__mk('v291CommTripTab', false); __mk('v291CommTrTab', false);
__mk('aiModal', true);
function MutationObserver(cb){ this.cb = cb; __obs.push(this); }
MutationObserver.prototype.observe = function(){ __watching = true; };
MutationObserver.prototype.disconnect = function(){ __watching = false; };
var document = { body: { nodeType: 1 }, getElementById: function(id){ return __els[id] || null; } };
function $(id){ return __els[id] || null; }
function aiSwipeModalOpen(){ return __modalOpen; }
var __onlyAi = false;
function aiSwipeOnlyAssistantOpen(){ return !!__onlyAi; }
function v291T(k){ return String(k); }
function v285SwipeMode(){ return __mode; }
function v175HomeModeSafe(){ return __mode; }
''' + paint_src + '\n' + sync_src + '\n' + watch_src + r'''
function __flush(max){
  var steps = 0;
  while(__pending.length && steps < max){
    var recs = __pending.splice(0, __pending.length);
    steps++;
    for(var oi = 0; oi < __obs.length; oi++){ __obs[oi].cb(recs, __obs[oi]); }
  }
  return steps;
}
function __snap(){
  return { right:__els.swipeHintRight.hidden, trcomm:__els.v291TrCommTab.hidden,
           left:__els.swipeHintLeft.hidden, transit:__els.swipeHintTransit.hidden, rail:__els.v224EdgeRail.hidden };
}
var out = {};
out.watchRet = watchSwipeHints();
out.watching = __watching;
/* ① 비서 모드 ON · 번역기 화면 (v291 무한 루프 재현 조건) */
__mode = 'assistant'; __modalOpen = false; __pending.length = 0; __mut = 0;
paintSwipeHints();
out.steps1 = __flush(60);
out.mut1 = __mut;
out.after1 = __snap();
out.pending1 = __pending.length;
/* ② 비서 모드 OFF (번역기 모드) */
__mode = 'translator'; __mut = 0;
paintSwipeHints();
out.steps2 = __flush(60);
out.mut2 = __mut;
out.after2 = __snap();
/* ③ 모달 열림 (진짜 모달 hidden 변화) → 모두 숨김 */
__modalOpen = true; __mut = 0;
__els.aiModal.hidden = false;
out.steps3 = __flush(60);
out.mut3 = __mut;
out.after3 = __snap();
/* ④ 모달 닫힘 → 다시 표시 (번역기 모드) */
__modalOpen = false; __mut = 0;
__els.aiModal.hidden = true;
out.steps4 = __flush(60);
out.mut4 = __mut;
out.after4 = __snap();
/* ⑤ 비서 모드로 전환 (v175Switch → v291SyncEdgeTabs 경로) */
__mode = 'assistant'; __mut = 0;
v291SyncEdgeTabs();
out.steps5 = __flush(60);
out.mut5 = __mut;
out.after5 = __snap();
/* ⑥ 이미 같은 상태에서 한 번 더 paint 해도 쓰기 0 */
__mut = 0;
paintSwipeHints();
out.steps6 = __flush(60);
out.mut6 = __mut;
/* ⑦ 자기 엣지 탭 기록만 들어온 경우 observer 는 paint 를 부르지 않는다 */
__mut = 0; __pending.push({ target: __els.swipeHintRight });
out.steps7 = __flush(60);
out.mut7 = __mut;
/* ⑧ 번역기로 복귀 */
__mode = 'translator'; __onlyAi = false; __mut = 0;
paintSwipeHints();
out.steps8 = __flush(60);
out.mut8 = __mut;
out.after8 = __snap();
/* ⑨ v297: 비서 모드 ON · 여행 비서(#aiModal)만 열린 첫 화면 → › 대화 왼쪽 탭 표시 (다른 엣지 탭은 숨김) */
__mode = 'assistant'; __modalOpen = true; __onlyAi = true; __mut = 0;
__pending.length = 0;
paintSwipeHints();
out.steps9 = __flush(60);
out.mut9 = __mut;
out.after9 = __snap();
/* ⑩ v297: 비서 모드 ON · 커뮤니티/다른 창까지 열림(__onlyAi=false) → › 대화 왼쪽 탭 숨김 유지 */
__onlyAi = false; __mut = 0;
paintSwipeHints();
out.steps10 = __flush(60);
out.mut10 = __mut;
out.after10 = __snap();
JSON.stringify(out);
'''
try:
    q = json.loads(quickjs.Context().eval(H))
except Exception as exc:  # noqa: BLE001
    print('  quickjs(no-loop) 오류:', str(exc)[:400])
    q = {}
check('quickjs: ① 비서 모드 ON 번역기 — paint 후 종료(observer 폭주 없음) · #swipeHintRight 숨김 · #v291TrCommTab 표시 · v297 왼쪽 대화 탭은 🌏 탭과 겹치지 않게 숨김',
      q.get('steps1') in (1, 2) and q.get('mut1', 99) <= 3 and q.get('pending1') == 0
      and q.get('after1') == {'right': True, 'trcomm': False, 'left': True, 'transit': False, 'rail': False}
      and q.get('watching') is True, str(q.get('after1')) + ' steps=' + str(q.get('steps1')) + ' mut=' + str(q.get('mut1')))
check('quickjs: ② 번역기 모드 — #swipeHintRight 표시 · #v291TrCommTab 숨김 · › 대화 왼쪽 탭 다시 표시 · 수렴',
      q.get('steps2') in (1, 2) and q.get('mut2', 99) <= 3
      and q.get('after2') == {'right': False, 'trcomm': True, 'left': False, 'transit': False, 'rail': False},
      str(q.get('after2')) + ' steps=' + str(q.get('steps2')))
check('quickjs: ③ 모달 열림 → 다섯 엣지 탭 모두 숨김 · ④ 모달 닫힘 → 번역기 상태 복원 · 수렴',
      q.get('steps3', 99) <= 2 and q.get('after3') == {'right': True, 'trcomm': True, 'left': True, 'transit': True, 'rail': True}
      and q.get('steps4', 99) <= 2 and q.get('after4') == {'right': False, 'trcomm': True, 'left': False, 'transit': False, 'rail': False},
      str(q.get('after3')) + ' / ' + str(q.get('after4')))
check('quickjs: ⑤ 비서 모드 전환(v291SyncEdgeTabs) → right 숨김·trcomm 표시 · ⑥ 같은 상태 재paint 는 왼쪽 대화 탭만 한 번 숨기고 수렴(왕복 0) · ⑦ 자기 엣지 탭 기록만 있으면 observer 가 paint 안 함',
      q.get('steps5', 99) <= 2 and q.get('after5') == {'right': True, 'trcomm': False, 'left': False, 'transit': False, 'rail': False}
      and q.get('steps6', 99) <= 2 and q.get('mut6') == 1
      and q.get('steps7') == 1 and q.get('mut7') == 0,
      str({k: q.get(k) for k in ['steps5', 'mut6', 'steps7', 'mut7']}))
check('quickjs: ⑧ 번역기 복귀 — #swipeHintRight 표시로 돌아오고 수렴 (엣지 탭 3개가 한 번씩만 바뀜 · 왕복 toggle 0)',
      q.get('steps8', 99) <= 2 and q.get('mut8', 99) <= 3
      and q.get('after8') == {'right': False, 'trcomm': True, 'left': False, 'transit': False, 'rail': False}
      and q.get('steps1', 99) < 60 and q.get('steps8', 99) < 60,
      str(q.get('after8')))
check('quickjs: ⑨ v297 비서 모드 ON 여행 비서 첫 화면(__onlyAi) — › 대화 왼쪽 탭 표시(숨김 아님) · 다른 엣지 탭은 숨김 · 수렴',
      q.get('steps9', 99) <= 2 and q.get('mut9', 99) <= 3
      and q.get('after9') == {'right': True, 'trcomm': True, 'left': False, 'transit': True, 'rail': True},
      str(q.get('after9')) + ' steps=' + str(q.get('steps9')))
check('quickjs: ⑩ v297 비서 모드 ON 커뮤니티·다른 창 위(__onlyAi=false) — › 대화 왼쪽 탭 숨김 유지',
      q.get('steps10', 99) <= 2 and q.get('after10') == {'right': True, 'trcomm': True, 'left': True, 'transit': True, 'rail': True},
      str(q.get('after10')))

print('\n' + '=' * 70)
if fails:
    print('v292 실패 %d / %d' % (len(fails), checks[0]))
    for f in fails:
        print(' -', f)
    sys.exit(1)
print('v292 %d개 검사 전부 통과 ✅' % checks[0])
