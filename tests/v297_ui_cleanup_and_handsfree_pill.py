# -*- coding: utf-8 -*-
"""v297 검사 — June bee v297 (1.0.101) 🧹 설정 정리 · 🎧 핸즈프리 일반|주머니 알약 · 🤖 AI 대화 첫 화면 왼쪽 고정

  원준성 님 요청 5건 (2026-12-21):
   ① AI 대화(#swipeHintLeft · › 대화) 첫 화면 왼쪽 고정
      · 번역기 모드(mode !== 'assistant'): 번역기 첫 화면 왼쪽에 표시
      · 비서 모드 ON(mode === 'assistant'): 여행 비서(#aiModal) 첫 화면 왼쪽에 표시
        (번역기 화면 왼쪽에서는 🌏 커뮤니티 탭(#v291TrCommTab) 과 겹치지 않게 숨김 · 커뮤니티 화면에서는 기존대로 숨김)
   ② 설정(#setModal) — ✨ AI 고품질 번역 (Gemini) 체크박스 UI(#v259AiTrBox) 숨김 (DOM 호환 유지)
      · 동작은 그대로 — Gemini 키가 있으면 v259AiRefineOn() 자동 ON (저장값 '0' 이 없으면 기본 ON)
   ③ 설정(#setModal) — 📱 홈 화면 위젯(#v234SetWidget) 빼서 4칸(2×2): 공지사항 · 사용 설명서 · 언어 바꾸기 · 오프라인 팩
   ④ 설정(#setModal) — 🚕 택시(#v273SetTaxi) · 🗺️ 지도(#v258SetMap) 제거 (바깥 ⚙️ 꾹 누르기 부채꼴 · 하단 🗺️ 고정 버튼은 유지)
   ⑤ 🎧 핸즈프리 모드 버튼(#v221EarBtn) 안에 📱 일반 | 👖 주머니 모드 통합
      · 기본값 일반 · 두 모드가 버튼만 보고 보이고 원터치 전환 · ⚙️ 핸즈프리 설정과 양방향 동기화 · 7개 국어 · 이벤트 분리
  + 버전 297 / 1.0.101 · v297 공지 7개 국어 맨 위 · esprima · assets SHA-256

  python3 tests/v297_ui_cleanup_and_handsfree_pill.py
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
print('[① 버전 297 / 1.0.101 · v297 공지 7개 국어 · esprima · assets SHA-256]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 301 · versionName 1.0.101',
      vc is not None and int(vc.group(1)) == 301 and vn is not None and vn.group(1) == '1.0.101',
      (vc.group(1) if vc else '') + '/' + (vn.group(1) if vn else ''))
check('1.0.101 정확히 9군데(푸터 2 + appVersion 7) · 1.0.96 잔존 0 · 폴백/상수 297',
      html.count('1.0.101') == 9 and html.count('1.0.96') == 0
      and "ver = '1.0.' + '101'" in html
      and "var V265_VERSION = '1.0.' + '101', V265_VERSION_CODE = 301;" in html
      and "June bee Version 1.0.101" in html, str(html.count('1.0.101')))
cards = re.findall(r'✨ June bee v297 [^<]*</b><span class="ntx">([^<]*)</span>', html)
ko_need = ['AI 대화', '설정', '홈 화면 위젯', '핸즈프리', '주머니']
missing = [k for k in ko_need if not cards or k not in cards[0]]
check('v297 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 핵심어 모두',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)] and not missing,
      str(len(cards)) + ' missing=' + str(missing[:4]))
check('v297 카드가 각 언어 noticeBody 맨 위 (그 아래 v296·v295·v294·v293 유지)',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v301 " % lg) in html for lg in LANGS[1:])
      and "noticeBody:{ko:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v301 업데이트" in html
      and html.find('✨ June bee v297 ') < html.find('✨ June bee v296 ') < html.find('✨ June bee v295 ')
      < html.find('✨ June bee v294 ') < html.find('✨ June bee v293 '))
blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err_js = True, ''
for b in blocks:
    if not b.strip():
        continue
    try:
        esprima.parseScript(b)
    except Exception as exc:  # noqa: BLE001
        ok_js = False
        err_js = str(exc)[:140]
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
print('\n[② 🤖 AI 대화(#swipeHintLeft) 첫 화면 왼쪽 고정 — 번역기 모드 / 비서 모드 ON]')
# ======================================================================
paint_src = cut('  function swipeHintEl(which){', '  // 탭을 눌렀을 때', html)
watch_src = cut('  // 모달이 열리고 닫힐 때(hidden 속성 변화)', '  wireSwipeHints();', html)
sync_src = cut('  function v291SyncEdgeTabs(hideOverride){', "  try{ if(typeof window !== 'undefined'){ window.v291SyncEdgeTabs", html)
check('v297LeftHintHide — 번역기 모드 첫 화면(모달 없음) 왼쪽 표시 · 비서 모드 ON 번역기 화면에선 숨김 · 여행 비서 첫 화면만 열렸을 때 표시',
      'function v297LeftHintHide(hide){' in paint_src
      and 'var asst = v292EdgeAsstMode();' in paint_src
      and 'if(!hide) return asst;' in paint_src
      and "typeof aiSwipeOnlyAssistantOpen === 'function' && aiSwipeOnlyAssistantOpen()" in paint_src
      and 'return false;' in paint_src and 'return true;' in paint_src)
check('paintSwipeHints — › 대화 왼쪽 탭은 v297LeftHintHide(hide) 최종값 하나만 · re-entry 가드·v291SyncEdgeTabs 호출 유지',
      "setSwipeHintHidden(swipeHintEl('left'), v297LeftHintHide(hide));" in paint_src
      and 'var _v292Painting = false;' in paint_src
      and "try{ if(typeof v291SyncEdgeTabs === 'function') v291SyncEdgeTabs(hide); }catch(eSync291){}" in paint_src)
check('#swipeHintLeft 직접 .hidden= 쓰기 0 (setSwipeHintHidden 한 곳뿐) · 왼쪽 고정 CSS 유지 · 비서 모드 ON 에서는 #aiModal(z-index 90) 위 z-index 91',
      len(re.findall(r'\bswipeHintLeft\s*\.\s*hidden\s*=(?!=)', html)) == 0
      and '#swipeHintLeft{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:5px;left:0;right:auto;' in html
      and '#swipeHintLeft{left:0;right:auto;top:50%;' in html
      and 'html.jbAsstMode #swipeHintLeft{z-index:91}' in html)
sw = func_src(html, 'v175Switch')
check('v175Switch — 모드 전환 뒤 v291SyncEdgeTabs + paintSwipeHints 로 › 대화 왼쪽 탭도 새 모드 규칙으로 다시 칠함',
      "if(typeof v291SyncEdgeTabs === 'function') v291SyncEdgeTabs();" in sw
      and "if(typeof paintSwipeHints === 'function') paintSwipeHints();" in sw)

H_LEFT = r'''
var __mut = 0, __pending = [], __obs = [], __watching = false, __mode = 'translator';
var __els = {};
function __mk(id, hidden){
  var _h = !!hidden;
  var el = { id:id, style:{}, textContent:'', title:'',
    setAttribute:function(){}, getAttribute:function(){ return null; },
    set hidden(v){ v = !!v; if(_h !== v){ _h = v; __mut++; __pending.push({ target:el }); } },
    get hidden(){ return _h; } };
  __els[id] = el; return el;
}
['swipeHintTransit','swipeHintLeft','swipeHintRight','v224EdgeRail','v291TrCommTab',
 'v291TrCommTabLab','v291CommTripTabLab','v291CommTrTabLab','v291CommTripTab','v291CommTrTab'].forEach(function(id){ __mk(id, false); });
__els.v291TrCommTab.hidden = true;
['aiModal','v276CommModal','setModal','aiVoiceModal','aiConnectModal','transitModal','helpModal','noticeModal'].forEach(function(id){ __mk(id, true); });
var __MODALS = ['aiModal','v276CommModal','aiVoiceModal','v285FoodModal','transitModal','setModal','helpModal','noticeModal',
  'langPanel','mapDrawer','mapModal','onboardModal','proModal','v228ProModal','packModal','aiConnectModal','aiGuideZoom','photoBox',
  'taxiModal','sosModal','weatherModal','tipModal','airportModal','ledgerModal','ripoffModal','bigShowModal'];
function MutationObserver(cb){ this.cb = cb; __obs.push(this); }
MutationObserver.prototype.observe = function(){ __watching = true; };
MutationObserver.prototype.disconnect = function(){ __watching = false; };
var document = { body:{ nodeType:1 }, getElementById:function(id){ return __els[id] || null; } };
function $(id){ return __els[id] || null; }
function aiSwipeModalOpen(){
  for(var i = 0; i < __MODALS.length; i++){ var e = __els[__MODALS[i]]; if(e && !e.hidden) return true; }
  return false;
}
function aiSwipeOnlyAssistantOpen(){
  var m = __els.aiModal; if(!m || m.hidden) return false;
  for(var i = 0; i < __MODALS.length; i++){
    if(__MODALS[i] === 'aiModal') continue;
    var e = __els[__MODALS[i]]; if(e && !e.hidden) return false;
  }
  return true;
}
function v291T(k){ return String(k); }
function v285SwipeMode(){ return __mode; }
function v175HomeModeSafe(){ return __mode; }
''' + paint_src + '\n' + watch_src + '\n' + sync_src + r'''
function __flush(max){
  var steps = 0;
  while(__pending.length && steps < max){
    var recs = __pending.splice(0, __pending.length); steps++;
    for(var oi = 0; oi < __obs.length; oi++){ __obs[oi].cb(recs, __obs[oi]); }
  }
  return steps;
}
function __reset(){ __MODALS.forEach(function(id){ if(__els[id]) __els[id].hidden = true; }); __pending.length = 0; }
function __snap(){
  return { left:__els.swipeHintLeft.hidden, right:__els.swipeHintRight.hidden,
           trcomm:__els.v291TrCommTab.hidden, transit:__els.swipeHintTransit.hidden, rail:__els.v224EdgeRail.hidden };
}
var out = {};
watchSwipeHints();
/* A. 번역기 모드 · 번역기 첫 화면(모달 없음) */
__mode = 'translator'; __reset(); __mut = 0; paintSwipeHints(); out.A_steps = __flush(60); out.A = __snap(); out.A_mut = __mut;
/* B. 번역기 모드 · 여행 비서 열림(첫 화면 아님 — 기존처럼 숨김) */
__mode = 'translator'; __reset(); __els.aiModal.hidden = false; __mut = 0; paintSwipeHints(); out.B_steps = __flush(60); out.B = __snap();
/* C. 비서 모드 ON · 여행 비서(#aiModal)만 열린 첫 화면 → › 대화 왼쪽 탭 표시 */
__mode = 'assistant'; __reset(); __els.aiModal.hidden = false; __mut = 0; paintSwipeHints(); out.C_steps = __flush(60); out.C = __snap(); out.C_mut = __mut;
/* C2. 같은 상태에서 한 번 더 paint → 쓰기 0 (수렴) */
__mut = 0; paintSwipeHints(); out.C2_steps = __flush(60); out.C2_mut = __mut; out.C2 = __snap();
/* D. 비서 모드 ON · 번역기 화면(모달 없음) → 🌏 커뮤니티 탭 자리라 › 대화 숨김 */
__mode = 'assistant'; __reset(); __mut = 0; paintSwipeHints(); out.D_steps = __flush(60); out.D = __snap(); out.D_mut = __mut;
/* E. 비서 모드 ON · 커뮤니티 화면(#v276CommModal 열림 · aiModal 도 열림) → 기존대로 숨김 */
__mode = 'assistant'; __reset(); __els.aiModal.hidden = false; __els.v276CommModal.hidden = false; __mut = 0; paintSwipeHints(); out.E_steps = __flush(60); out.E = __snap();
/* F. 비서 모드 ON · 여행 비서 위에 다른 창(setModal) → 숨김 */
__mode = 'assistant'; __reset(); __els.aiModal.hidden = false; __els.setModal.hidden = false; __mut = 0; paintSwipeHints(); out.F_steps = __flush(60); out.F = __snap();
/* G. 비서 모드 ON · aiModal 이 열렸다 닫히는 실제 흐름(observer) — 번역기 첫 화면으로 돌아가면 숨김 */
__mode = 'assistant'; __reset(); __mut = 0; __els.aiModal.hidden = false; out.G1_steps = __flush(60); out.G1 = __snap();
__mut = 0; __els.aiModal.hidden = true; out.G2_steps = __flush(60); out.G2 = __snap(); out.G2_pending = __pending.length;
JSON.stringify(out);
'''
try:
    ql = json.loads(quickjs.Context().eval(H_LEFT))
except Exception as exc:  # noqa: BLE001
    print('  quickjs(left) 오류:', str(exc)[:400])
    ql = {}
check('quickjs: A 번역기 모드 번역기 첫 화면 — › 대화 왼쪽 탭 표시(left 숨김 아님) · 비서 탭 표시 · 커뮤니티 탭 숨김 · 수렴',
      ql.get('A_steps') in (0, 1, 2) and ql.get('A_mut', 99) <= 2
      and ql.get('A') == {'left': False, 'right': False, 'trcomm': True, 'transit': False, 'rail': False},
      str(ql.get('A')) + ' steps=' + str(ql.get('A_steps')))
check('quickjs: B 번역기 모드에서 여행 비서 열림 — › 대화 왼쪽 탭 숨김(기존처럼)',
      ql.get('B') == {'left': True, 'right': True, 'trcomm': True, 'transit': True, 'rail': True}, str(ql.get('B')))
check('quickjs: C 비서 모드 ON 여행 비서 첫 화면 — › 대화 왼쪽 탭 표시(left=False) · 다른 엣지 탭은 모두 숨김 · C2 재paint 쓰기 0(수렴)',
      ql.get('C') == {'left': False, 'right': True, 'trcomm': True, 'transit': True, 'rail': True}
      and ql.get('C2_mut') == 0 and ql.get('C2_steps') in (0, 1),
      str(ql.get('C')) + ' C2_mut=' + str(ql.get('C2_mut')))
check('quickjs: D 비서 모드 ON 번역기 화면(모달 없음) — › 대화 숨김(left=True) · #v291TrCommTab 표시 · #swipeHintRight 숨김 · 수렴',
      ql.get('D') == {'left': True, 'right': True, 'trcomm': False, 'transit': False, 'rail': False}
      and ql.get('D_steps') in (1, 2) and ql.get('D_mut', 99) <= 4,
      str(ql.get('D')) + ' steps=' + str(ql.get('D_steps')))
check('quickjs: E 비서 모드 ON 커뮤니티 화면 · F 다른 창 위 — › 대화 숨김 유지(겹침 없음)',
      ql.get('E') == {'left': True, 'right': True, 'trcomm': True, 'transit': True, 'rail': True}
      and ql.get('F') == {'left': True, 'right': True, 'trcomm': True, 'transit': True, 'rail': True},
      str(ql.get('E')) + ' / ' + str(ql.get('F')))
check('quickjs: G 비서 모드 ON — #aiModal 이 열리면 observer 가 › 대화 표시(left=False), 닫히면 번역기 화면이라 숨김(left=True) · 폭주 없음',
      ql.get('G1') == {'left': False, 'right': True, 'trcomm': True, 'transit': True, 'rail': True}
      and ql.get('G2') == {'left': True, 'right': True, 'trcomm': False, 'transit': False, 'rail': False}
      and ql.get('G1_steps', 99) <= 2 and ql.get('G2_steps', 99) <= 2 and ql.get('G2_pending') == 0,
      str(ql.get('G1')) + ' → ' + str(ql.get('G2')))

# ======================================================================
print('\n[③ 설정 정리 — #v259AiTrBox 숨김(동작 유지) · #v234SetWidget 빼고 4칸 2×2]')
# ======================================================================
setm = cut('<div class="promodal" id="setModal" hidden>', '<div class="promodal" id="aiConnectModal"', html)
check('② #v259AiTrBox — 설정 안에 호환 DOM 유지하되 hidden (체크박스 UI 숨김) · CSS [hidden] display:none',
      re.search(r'<div id="v259AiTrBox" hidden ', setm) is not None
      and 'id="v259AiTrChk"' in setm and 'id="v259AiTrLab"' in setm and 'id="v259AiTrHint"' in setm
      and '#v259AiTrBox[hidden]' in html and 'display:none !important' in cut('#v259AiTrBox[hidden]', '}', html))
ref = func_src(html, 'v259AiRefineOn')
check('② 동작 유지 — v259AiRefineOn(): 저장값 "0" 이면 OFF, 그 밖(없음·"1")은 Gemini 키가 있으면 ON (기본 ON)',
      "if(raw === '0') return false;" in ref and 'return !!v259GemKey();' in ref
      and "var V259_LS_AI_TR = 'jb259_ai_translate_v1';" in html)
H_REF = r'''
var V259_LS_AI_TR = 'jb259_ai_translate_v1';
var __store = {}, __key = '';
var localStorage = { getItem:function(k){ return Object.prototype.hasOwnProperty.call(__store,k) ? __store[k] : null; },
  setItem:function(k,v){ __store[k] = String(v); }, removeItem:function(k){ delete __store[k]; } };
function v259GemKey(){ return __key; }
''' + ref + r'''
var out = {};
__key = 'AIzaTEST'; delete __store['jb259_ai_translate_v1'];
out.keyDefault = v259AiRefineOn();
__store['jb259_ai_translate_v1'] = '1'; out.keyOne = v259AiRefineOn();
__store['jb259_ai_translate_v1'] = '0'; out.keyZero = v259AiRefineOn();
__key = ''; delete __store['jb259_ai_translate_v1']; out.noKeyDefault = v259AiRefineOn();
JSON.stringify(out);
'''
try:
    qr = json.loads(quickjs.Context().eval(H_REF))
except Exception as exc:  # noqa: BLE001
    print('  quickjs(v259) 오류:', str(exc)[:300])
    qr = {}
check('quickjs: ② Gemini 키 있음 — 저장값 없음 → ON(기본) · "1" → ON · "0" → OFF · 키 없음 → OFF',
      qr == {'keyDefault': True, 'keyOne': True, 'keyZero': False, 'noKeyDefault': False}, str(qr))

grid = cut('<div class="v234setgrid">', '</div>\n    </div>\n    <!-- ==== /v234 설정 더보기', setm)
vis_buttons = re.findall(r'<button type="button" class="v234setbtn3"(?![^>]*\bhidden\b)[^>]*>([^<]+)</button>', grid)
check('③ #v234SetWidget — #v234SetMore 그리드 안에 hidden 호환 DOM 유지 · 보이는 버튼은 정확히 4칸(공지사항·사용 설명서·언어 바꾸기·오프라인 팩)',
      re.search(r'<button type="button" class="v234setbtn3" hidden id="v234SetWidget">📱 홈 화면 위젯</button>', grid) is not None
      and vis_buttons == ['📢 공지사항', '📖 사용설명서', '🌐 언어 바꾸기', '📥 오프라인팩'],
      str(vis_buttons))
check('③ 4칸 배치 CSS — .v234setgrid 2열(2×2) · 숨긴 #v234SetWidget 은 자리를 차지하지 않음(display:none !important)',
      '.v234setgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));' in html
      and '#v259AiTrBox[hidden], #v234SetWidget[hidden]' in html
      and '.v234setgrid{grid-template-columns:repeat(2,minmax(0,1fr))}' in html)

# ======================================================================
print('\n[④ 설정 정리 — 🚕 택시 · 🗺️ 지도 제거 (바깥 퀵 메뉴 · 하단 바로가기 바는 유지)]')
# ======================================================================
quick = cut('<div id="v273SetQuick"', '<div id="v273ThemeBox"', setm)
check('④ #v273SetQuick 안 — 🚕 택시(#v273SetTaxi) · 🗺️ 지도(#v258SetMap) hidden · 🌙 다크(#v258SetTheme)는 그대로 보임',
      re.search(r'<button type="button" class="v273sqbtn" hidden id="v273SetTaxi">🚕 택시</button>', quick) is not None
      and re.search(r'<button type="button" class="v273sqbtn" hidden id="v258SetMap">🗺️ 지도</button>', quick) is not None
      and re.search(r'<button type="button" class="v273sqbtn" id="v258SetTheme">🌙 다크</button>', quick) is not None
      and quick.find('id="v273SetTaxi"') < quick.find('id="v258SetMap"') < quick.find('id="v258SetTheme"'))
check('④ #v273SetQuick 1열로 정리 · 숨긴 두 버튼 display:none !important · 기존 배선(id 클릭 핸들러)은 호환 유지',
      '#v273SetQuick{grid-template-columns:repeat(1,minmax(0,1fr))}' in html
      and '#v273SetTaxi[hidden], #v258SetMap[hidden], .v273sqbtn[hidden]{display:none !important}' in html
      and "on('v273SetTaxi', 'click', function(){" in html
      and "on('v258SetMap', 'click', function(){ v258SetRun('mapToggleBtn'); });" in html)
fan = cut('var V215_SET_FAN =', '};', html)
check('④ 바깥 ⚙️ 꾹 누르기 부채꼴 퀵 메뉴(V215_SET_FAN)에는 🚕 택시 유지 · 🧳 비서 모드 · 🌙 다크 그대로',
      "{ id:'taxi', ico:'🚕', k:'q_taxi' }" in fan and "{ id:'modeToggle'" in fan and "{ id:'themeToggle'" in fan)
check('④ 하단 바로가기 바 🗺️ 지도 고정 버튼(#v287MapBtn) · 번역기 🗺️ 지도(#mapToggleBtn) 그대로 유지',
      'id="v287MapBtn"' in html and 'id="mapToggleBtn"' in html
      and 'function v287ApplyLang' in html and "getElementById('v287MapBtn')" in html)

# ======================================================================
print('\n[⑤ 🎧 핸즈프리 모드 버튼 안 📱 일반 | 👖 주머니 모드 통합 — 기본 일반 · 원터치 · 양방향 동기화 · 7개 국어]')
# ======================================================================
ebtn = cut('<button type="button" class="dlg v222ear" id="v221EarBtn"', '</button>', html)
check('⑤ 알약 버튼(#v221EarBtn) 안에 #v297EarModes(role=group) · #v297EarModePhone(📱 일반 · on · aria-pressed=true · data-v297-mic=phone) · #v297EarModePocket(👖 주머니 · aria-pressed=false · data-v297-mic=pocket)',
      'id="v297EarModes"' in ebtn and 'role="group"' in ebtn
      and re.search(r'class="v297EarMode on" id="v297EarModePhone" role="button" tabindex="0" aria-pressed="true" data-v297-mic="phone">📱 일반<', ebtn) is not None
      and re.search(r'class="v297EarMode" id="v297EarModePocket" role="button" tabindex="0" aria-pressed="false" data-v297-mic="pocket">👖 주머니<', ebtn) is not None
      and all(x in ebtn for x in ['id="v256EarLab"', 'id="v256EarState"', 'id="v256EarLive"', 'class="v256EarSw"']))
check('⑤ 기존 버튼 글씨/상태/듣는중/PRO 배지/ON·OFF 토글 그대로 — 새 모드 선택은 <span> 만(중첩 <button> 없음)',
      ebtn.count('<button') == 1 and ebtn.startswith('<button type="button" class="dlg v222ear" id="v221EarBtn"')
      and 'id="v221EarBtn" aria-pressed="false"><span class="v256EarIn"><span class="v256EarLab" id="v256EarLab">🎧 핸즈프리 모드</span>' in html)
check('⑤ CSS — 알약 버튼 flex-wrap 두 줄 · .v297EarModes flex:1 0 100%/order:9 둘째 줄 · .v297EarMode 선택 색(.on)',
      '.v222mgmtrow #v221EarBtn{flex-wrap:wrap !important;' in html
      and '.v297EarModes{flex:1 0 100%;order:9;display:inline-flex;' in html
      and '.v297EarMode{' in html and '.v297EarMode.on{background:linear-gradient(135deg,#ffe7a3,#f4c95d);' in html
      and '.v222mgmtrow #v221EarBtn.on .v297EarMode.on{background:#fff;color:#374151}' in html)
i18n = mod('jb215-i18n.js')


def i18n_row(key):
    m = re.search(key + r":\{([^}]*)\}", i18n)
    if not m:
        return {}
    return dict(re.findall(r"(ko|en|ja|zh|th|vi|es):'([^']*)'", m.group(1)))


rows = {k: i18n_row(k) for k in ['v297EarModePhone', 'v297EarModePocket', 'v297EarModeAria']}
check('⑤ 7개 국어 라벨 — v297EarModePhone(📱 일반) · v297EarModePocket(👖 주머니) · v297EarModeAria(듣는 방법) 모두 7개 언어 · 비한국어 한글 0건',
      all(rows[k] and all(rows[k].get(l) for l in LANGS) for k in rows)
      and not any(HANGUL.search(rows[k][l]) for k in rows for l in LANGS[1:])
      and '일반' in rows['v297EarModePhone']['ko'] and '주머니' in rows['v297EarModePocket']['ko']
      and all(rows['v297EarModePhone'][l] != rows['v297EarModePocket'][l] for l in LANGS),
      '; '.join('%s:%s' % (k, len(rows[k])) for k in rows))
pm = func_src(html, 'v256PaintMicMode')
check('⑤ 양방향 동기화 — v256PaintMicMode 끝에서 v297PaintEarMode() 호출(⚙️ 설정 카드 → 알약) · v297SetEarMode → v256SetMicMode(알약 → ⚙️ 설정 카드)',
      "if(typeof v297PaintEarMode === 'function') v297PaintEarMode();" in pm
      and 'function v297SetEarMode(mode){' in html
      and 'if(typeof v256SetMicMode === \'function\') v256SetMicMode(want);' in html)
wire = cut('(function v297EarModeWire(){', '})();', html)
assert wire.strip()
check('⑤ 이벤트 분리 — 모드 선택은 box(#v297EarModes) 에서 data-v297-mic 만 읽어 preventDefault+stopPropagation 후 모드 전환(버튼 ON/OFF 토글 v221EarToggle 에 안 닿음) · Enter/Space 키 지원',
      'box.addEventListener(\'click\'' in wire and 'box.addEventListener(\'keydown\'' in wire
      and wire.count('ev.preventDefault') >= 2 and wire.count('ev.stopPropagation') >= 2
      and "getAttribute('data-v297-mic')" in func_src(html, 'v297EarModeFromEvent')
      and 'v221EarToggle' not in wire
      and "on('v221EarBtn', 'click', v221EarToggle);" in html)

H_PILL = r'''
var __store = {}, __native = [], __toasts = [], __perm = 0, __uiLang = 'ko', __touched = [];
var localStorage = { getItem:function(k){ return Object.prototype.hasOwnProperty.call(__store,k) ? __store[k] : null; },
  setItem:function(k,v){ __store[k] = String(v); }, removeItem:function(k){ delete __store[k]; } };
var AND = { setEarphoneBtMic:function(on){ __native.push(!!on); return true; } };
function v263EarPermFlow(){ __perm++; return true; }
function v215Toast(m){ __toasts.push(String(m)); }
function aiPrefNative(){}
function __mkEl(id){
  var cls = {}, attrs = {}, ls = {};
  var e = { id:id, textContent:'', title:'', className:'', hidden:false,
    classList:{ add:function(c){ cls[c]=1; }, remove:function(c){ delete cls[c]; }, contains:function(c){ return !!cls[c]; } },
    setAttribute:function(k,v){ attrs[k]=String(v); }, getAttribute:function(k){ return Object.prototype.hasOwnProperty.call(attrs,k) ? attrs[k] : null; },
    addEventListener:function(ev,fn){ (ls[ev] || (ls[ev]=[])).push(fn); }, __ls:ls, __attrs:attrs,
    parentNode:null };
  __els[id] = e; return e;
}
var __els = {};
['v256MicPhone','v256MicPocket','v256MicPhoneSub','v256MicPocketSub','v256MicPhoneLab','v256MicPocketLab',
 'v297EarModePhone','v297EarModePocket','v297EarModes'].forEach(__mkEl);
function __sel(id){ return __els[id]; }
function v215El(id){ return __els[id] || null; }
function v215UiLang(){ return __uiLang; }
function v215T(k){ var row = V215_I18N[k]; var l = __uiLang; return row ? (row[l] || row['ko'] || row['en'] || '') : String(k); }
function v221LsGet(k){ try{ return localStorage.getItem(k); }catch(e){ return null; } }
function v221LsSet(k,v){ try{ if(v == null) localStorage.removeItem(k); else localStorage.setItem(k,v); }catch(e){} }
function v221SetTx(id, txt){ var e = v215El(id); if(e) e.textContent = txt; return e; }
''' + '''
var V215_I18N = __V215_I18N__;
var V239_LS_EAR_BTMIC = 'jb239_ear_btmic_v1';
var v263MicOpen = '';
''' + func_src(html, 'v239BtMicOn') + func_src(html, 'v256MicMode') + func_src(html, 'v239SyncNativeBtMic') \
    + func_src(html, 'v263MicSetOpen') + func_src(html, 'v256PaintMicMode') + func_src(html, 'v239SetBtMic') \
    + func_src(html, 'v256SetMicMode') + func_src(html, 'v256OnMicPhone') + func_src(html, 'v256OnMicPocket') \
    + func_src(html, 'v297PaintEarMode') + func_src(html, 'v297SetEarMode') + func_src(html, 'v297EarModeFromEvent') \
    + wire + '})();' + r'''
__sel('v297EarModePhone').setAttribute('data-v297-mic','phone');
__sel('v297EarModePocket').setAttribute('data-v297-mic','pocket');
__sel('v297EarModePhone').parentNode = __sel('v297EarModes');
__sel('v297EarModePocket').parentNode = __sel('v297EarModes');
function __snap(){
  return {
    store:Object.prototype.hasOwnProperty.call(__store,'jb239_ear_btmic_v1') ? __store['jb239_ear_btmic_v1'] : null,
    native:__native.slice(),
    phoneOn:__sel('v297EarModePhone').classList.contains('on'), pocketOn:__sel('v297EarModePocket').classList.contains('on'),
    phonePressed:__sel('v297EarModePhone').getAttribute('aria-pressed'), pocketPressed:__sel('v297EarModePocket').getAttribute('aria-pressed'),
    phoneLab:__sel('v297EarModePhone').textContent, pocketLab:__sel('v297EarModePocket').textContent,
    inPhoneOn:__sel('v256MicPhone').classList.contains('on'), inPocketOn:__sel('v256MicPocket').classList.contains('on'),
    inPhoneChk:__sel('v256MicPhone').getAttribute('aria-checked'), inPocketChk:__sel('v256MicPocket').getAttribute('aria-checked')
  };
}
var out = {};
/* A. 기본값 = 일반 모드 (저장값 없음) */
out.A_mode = v256MicMode();
v256PaintMicMode(); out.A = __snap();
/* B. ⚙️ 설정 카드에서 주머니 선택 (안쪽 → 알약 동기화) */
v256OnMicPocket(); out.B = __snap(); out.B_toast = __toasts[__toasts.length - 1]; out.B_perm = __perm;
/* C. 알약에서 일반 탭 (바깥 → ⚙️ 설정 카드 동기화) */
v297SetEarMode('phone'); out.C = __snap(); out.C_toast = __toasts[__toasts.length - 1];
/* D. 알약에서 주머니 탭 */
v297SetEarMode('pocket'); out.D = __snap();
/* E. 이미 주머니인데 주머니를 한 번 더 → 같은 값 유지(토스트 추가 없음) */
var tlen0 = __toasts.length; v297SetEarMode('pocket'); out.E_same = __snap(); out.E_toastAdded = __toasts.length - tlen0;
/* F. click 이벤트 분리 — box click 핸들러에 data-v297-mic=phone span 이벤트를 넣으면 preventDefault+stopPropagation + phone 전환 */
var box = __sel('v297EarModes');
var spanPhone = __sel('v297EarModePhone'); spanPhone.parentNode = box;
var ev = { target:spanPhone, pd:0, sp:0, preventDefault:function(){ this.pd++; }, stopPropagation:function(){ this.sp++; } };
box.__ls.click[0](ev);
out.F = __snap(); out.F_pd = ev.pd; out.F_sp = ev.sp;
/* G. keydown Enter — 주머니 span 으로 전환 · 다른 키는 무시 */
var spanPocket = __sel('v297EarModePocket'); spanPocket.parentNode = box;
var ek = { target:spanPocket, key:'Enter', pd:0, sp:0, preventDefault:function(){ this.pd++; }, stopPropagation:function(){ this.sp++; } };
box.__ls.keydown[0](ek);
out.G = __snap(); out.G_pd = ek.pd; out.G_sp = ek.sp;
var ek2 = { target:spanPhone, key:'a', pd:0, sp:0, preventDefault:function(){ this.pd++; }, stopPropagation:function(){ this.sp++; } };
box.__ls.keydown[0](ek2);
out.G2_pd = ek2.pd; out.G2_sp = ek2.sp; out.G2_mode = v256MicMode();
/* H. 잘못된 인자 → 일반 */
v297SetEarMode('xxx'); out.H_mode = v256MicMode();
/* I. 7개 국어 라벨 — 비한국어 한글 0건 · 일반/주머니 라벨 서로 다름 */
out.I = {};
['ko','en','ja','zh','th','vi','es'].forEach(function(l){
  __uiLang = l; v297PaintEarMode();
  out.I[l] = [__sel('v297EarModePhone').textContent, __sel('v297EarModePocket').textContent, __sel('v297EarModes').getAttribute('aria-label')];
});
JSON.stringify(out);
'''
H_PILL = H_PILL.replace('__V215_I18N__', json.dumps({k: rows[k] for k in rows}, ensure_ascii=False))
try:
    qp = json.loads(quickjs.Context().eval(H_PILL))
except Exception as exc:  # noqa: BLE001
    print('  quickjs(pill) 오류:', str(exc)[:400])
    qp = {}
check('quickjs: A 기본값 일반 모드 — 저장값 없음 · 알약 📱 일반 .on/aria-pressed=true · 👖 주머니 off · ⚙️ 설정 카드 📱 일반 on/aria-checked=true',
      qp.get('A_mode') == 'phone' and qp.get('A', {}).get('phoneOn') is True and qp.get('A', {}).get('pocketOn') is False
      and qp.get('A', {}).get('phonePressed') == 'true' and qp.get('A', {}).get('pocketPressed') == 'false'
      and qp.get('A', {}).get('phoneLab') == '📱 일반' and qp.get('A', {}).get('pocketLab') == '👖 주머니'
      and qp.get('A', {}).get('inPhoneOn') is True and qp.get('A', {}).get('inPocketOn') is False
      and qp.get('A', {}).get('inPhoneChk') == 'true' and qp.get('A', {}).get('inPocketChk') == 'false',
      str(qp.get('A')))
check('quickjs: B 안쪽 ⚙️ 설정에서 주머니 선택 → 알약 👖 주머니 .on · 📱 일반 off · 저장값 "1" · native setEarphoneBtMic(true) · 안쪽 카드 동기화 · 권한 흐름 호출',
      qp.get('B', {}).get('store') == '1' and qp.get('B', {}).get('native', [])[-1] is True
      and qp.get('B', {}).get('pocketOn') is True and qp.get('B', {}).get('phoneOn') is False
      and qp.get('B', {}).get('pocketPressed') == 'true' and qp.get('B', {}).get('phonePressed') == 'false'
      and qp.get('B', {}).get('inPocketOn') is True and qp.get('B', {}).get('inPhoneOn') is False
      and qp.get('B', {}).get('inPocketChk') == 'true' and qp.get('B_perm') == 1,
      str({k: qp.get('B', {}).get(k) for k in ['store', 'phoneOn', 'pocketOn', 'inPhoneOn', 'inPocketOn']}))
check('quickjs: C 알약에서 📱 일반 탭 → ⚙️ 설정 카드도 📱 일반 on/aria-checked=true · 저장값 "0" · native false (양방향)',
      qp.get('C', {}).get('store') == '0' and qp.get('C', {}).get('native', [])[-1] is False
      and qp.get('C', {}).get('phoneOn') is True and qp.get('C', {}).get('pocketOn') is False
      and qp.get('C', {}).get('inPhoneOn') is True and qp.get('C', {}).get('inPocketOn') is False
      and qp.get('C', {}).get('inPhoneChk') == 'true',
      str({k: qp.get('C', {}).get(k) for k in ['store', 'phoneOn', 'pocketOn', 'inPhoneOn', 'inPocketOn']}))
check('quickjs: D 알약에서 👖 주머니 탭 → 주머니 전환 · E 이미 주머니면 다시 눌러도 토스트·저장 추가 없음',
      qp.get('D', {}).get('store') == '1' and qp.get('D', {}).get('pocketOn') is True and qp.get('D', {}).get('inPocketOn') is True
      and qp.get('E_same', {}).get('store') == '1' and qp.get('E_toastAdded') == 0,
      str({k: qp.get('D', {}).get(k) for k in ['store', 'pocketOn', 'inPocketOn']}) + ' toast+' + str(qp.get('E_toastAdded')))
check('quickjs: F 클릭 이벤트 분리 — 👖 주머니 상태에서 모드 span(📱 일반) 클릭 → preventDefault+stopPropagation 호출 · 📱 일반으로 전환',
      qp.get('F_pd', 0) == 1 and qp.get('F_sp', 0) == 1 and qp.get('F', {}).get('phoneOn') is True and qp.get('F', {}).get('store') == '0',
      'pd=' + str(qp.get('F_pd')) + ' sp=' + str(qp.get('F_sp')) + ' mode=' + str(qp.get('F', {}).get('store')))
check('quickjs: G 키보드 Enter/Space 로 모드 전환(주머니) · preventDefault+stopPropagation · 일반 키(a)는 무시 · H 잘못된 인자 → 일반',
      qp.get('G_pd', 0) == 1 and qp.get('G_sp', 0) == 1 and qp.get('G', {}).get('pocketOn') is True
      and qp.get('G2_pd', 1) == 0 and qp.get('G2_sp', 1) == 0 and qp.get('G2_mode') == 'pocket'
      and qp.get('H_mode') == 'phone',
      str(qp.get('G', {}).get('store')) + ' G2_pd=' + str(qp.get('G2_pd')))
il = qp.get('I', {})
check('quickjs: I 7개 국어 — 알약 라벨이 화면 언어를 따라감 · 비한국어 6개 국어 한글 0건 · ko 일반/주머니 · 두 라벨 서로 다름',
      all(isinstance(il.get(l), list) and len(il[l]) == 3 and all(il[l]) for l in LANGS)
      and not any(HANGUL.search(' '.join(il[l])) for l in LANGS[1:])
      and '일반' in il['ko'][0] and '주머니' in il['ko'][1]
      and all(il[l][0] != il[l][1] for l in LANGS),
      str(il.get('en')))

print('\n' + '=' * 70)
if fails:
    print('v297 실패 %d / %d' % (len(fails), checks[0]))
    for f in fails:
        print(' -', f)
    sys.exit(1)
print('v297 %d개 검사 전부 통과 ✅' % checks[0])
