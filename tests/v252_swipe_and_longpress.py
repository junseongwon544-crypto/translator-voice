# -*- coding: utf-8 -*-
"""v252 검사 — 👆 여행 비서 스와이프 방향 · 하위 페이지 좌우 스와이프 닫기 · 아이콘 꾹 누르면 부채꼴 퀵 메뉴 복구

준 제보 (2026-12-20 03:24–03:29 KST, v250/v251 실기기)
  ① 「여행비서가 오른쪽으로 넘길때 들어가야 되는데 왼쪽으로 넘길때 들어가 수정해야 할 것 같아」
     → 「화면을 왼쪽→오른쪽으로 밀면 여행 비서가 열리게 바꾸자는 거지?」 → 「응」
  ② 「비서 아이콘 꾹누르면 퀵메뉴가 나와야되는데 갑자기 안돼」
  ③ 「페이지들이 왼쪽이나 오른쪽 넘기면 닫혀야되는데 다 안되」 + 스크린샷 3장
     (🛫 공항 혼잡도 · 내 비행기 / 🚆 나라별 교통 / 🔒 여권·정보)

A) 여행 비서 여닫기 스와이프 방향 (aiSwipeFire)
   · 메인 화면: 왼쪽→오른쪽('right')으로 밀면 여행 비서가 열린다. 오른쪽→왼쪽('left')은 아무것도 열지 않는다
     (v178 대화 열기 제거 · v211 › 대화 는 탭으로만 — 그대로).
   · 여행 비서만 열려 있을 때: 좌우 어느 쪽으로 밀어도 닫힌다 (v168~v251 은 왼쪽만).
   · v178SwipeEnd 의 「aiModal 은 오른쪽으로만」(v180) 도 풀었다.

B) 여행 비서 하위 페이지 좌우 스와이프 닫기 (v178 창 닫기 스와이프)
   · 원인 1: v178SwipeEnd 가 touchend 에만 붙어 있었다 — 손가락으로 밀면 touchend 대신 touchcancel 이 오는
     기기(v131 aiSwipe 와 같은 현상)에서는 창이 닫히지 않았다. → touchcancel 도 같은 판정 + touchmove 마지막 좌표로 판정,
     확실해지면(50px · 가로 우세) touchmove 에서 그 자리에서 닫는다.
   · 원인 2: 🚆 나라별 교통(transitModal)이 V178_LAYERS 에서 #aiModal 보다 아래(뒤)에 있어, 여행 비서 위에 떠 있어도
     「맨 위 창」이 aiModal 로 잡혔다 → 왼쪽 스와이프는 막히고 오른쪽 스와이프는 비서를 닫아 버렸다.
     → transitModal 을 aiModal 보다 위(먼저)로 옮긴다.
   · 원인 3: v178SwipeBlocked 의 가로 스크롤 예외 — overflow-y:auto 인 세로 스크롤 판(.p168scroll 등)은
     computed overflow-x 도 auto 라, 안쪽 글이 몇 px 넘치면(예: 여권 정보) 페이지 전체의 스와이프가 막혔다.
     → 세로로 스크롤되는 판은 가로로 조금 넘쳐도 막지 않는다 (가로 전용 스크롤 줄만 막는다).
   · 여행 비서 안쪽 화면(⚙️ 설정 · 메뉴 결과 · 라이브 · 사진 답)이 열려 있으면 비서 전체를 닫지 않고
     v178AiInnerClose() 로 안쪽 화면만 닫는다 (뒤로 가기와 같은 순서).
   · 부채꼴 퀵 메뉴(#v215Fan) · 꺼내기 시트(#v245Sheet) 위 스와이프는 뒤 창을 닫지 않는다.

C) 아이콘 꾹 누르면 부채꼴 퀵 메뉴 복구 (v244 드래그 엔진)
   · 원인: Android WebView 가 손가락이 아직 붙어 있는데도 pointercancel 을 보낸다 (v182 마이크 버튼과 같은 현상).
     v244 onCancel 은 pointercancel 이 오면 finish(false) 로 꾹 누르기 타이머(350ms)를 바로 꺼 버려서 부채꼴이 안 열렸다.
   · 고침: onCancel — 꾹 누르기 전이고 손가락이 버튼 위에 살아 있거나(v182TouchInside) 포인터가 아직 눌린 상태
     (ev.buttons !== 0)면 drag.canceled=true 로 표시만 하고 타이머를 살려 둔다.
     · 타이머가 울려 __v215FanOpen 이 부채꼴을 열면 finishCanceledFan() 으로 drag 만 비우고 click 한 번을 삼킨다(1.5초).
     · 꾹 누르기 전에 손을 떼면(touchend · touchcancel 에 touches 가 비었을 때) 타이머를 거둔다.
     · pointercancel 뒤에도 손가락이 14px 넘게 움직이면(스크롤) GRID touchmove 가 타이머를 거둔다.
     · 부채꼴이 열려 있으면 contextmenu(Android 600ms 롱프레스 메뉴)도 막는다.

  python3 tests/v252_swipe_and_longpress.py [index.html 경로]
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
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-92s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-92s %s' % (name, detail))


def cut(a, b, src=None):
    src = html if src is None else src
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j + len(b)] if j >= 0 else src[i:]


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


def js_fun(src, name):
    i = src.find('function ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


def nocomment(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    s = re.sub(r'(?m)//.*$', '', s)
    return s


print('v252 검사 — 스와이프 방향 · 하위 페이지 닫기 · 꾹 누르기 부채꼴 퀵 메뉴 —', path)

# ======================================================================
print('\n[① 버전 · 공지 · esprima · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 349', vc is not None and int(vc.group(1)) == 349, vc.group(1) if vc else '')
check('gradle versionName 1.0.149', vn is not None and vn.group(1) == '1.0.149', vn.group(1) if vn else '')
check('푸터 1.0.149', '<div class="footver">June bee Version 1.0.149</div>' in html)
check('여행비서 버전 표기 1.0.149', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.149<', html) is not None)
check('appVersion 7개 국어 = 1.0.149 · 1.0.149 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.149'[^}]*es:'June bee Version 1\.0\.149'\}", html) is not None
      and html.count('1.0.149') == 9, str(html.count('1.0.149')))
cards = re.findall(r'✨ June bee v252 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v252 공지 카드 7개 국어 · 비한국어 6장 한글 0건',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v252 공지가 각 언어 맨 위 (v251 카드보다 앞 · lang:\'<div class="ncard">…v252)',
      html.count('✨ June bee v252 ') == 7
      and html.find('✨ June bee v252 ') < html.find('✨ June bee v251 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v349 " % lg) in html for lg in LANGS))
ko_card = cards[0] if cards else ''
check('v252 공지 한국어 — 여행 비서 스와이프 방향 · 왼쪽→오른쪽 · 하위 페이지 좌우 스와이프 · 꾹 누르면 부채꼴 퀵 메뉴',
      all(k in ko_card for k in ['여행 비서 스와이프 방향', '왼쪽→오른쪽', '하위 페이지', '좌우 스와이프', '꾹 누르면 부채꼴 퀵 메뉴'])
      and 'v244' in ko_card, ko_card[:80])
en_card = cards[1] if len(cards) > 1 else ''
check('v252 공지 영어 — swipe direction · sub-pages · fan quick menu',
      all(k.lower() in en_card.lower() for k in ['swipe direction', 'sub-pages', 'fan quick menu', 'touchcancel']), en_card[:70])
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
print('\n[② A) 여행 비서 여닫기 스와이프 방향 — aiSwipeFire]')
# ======================================================================
SWIPEG = ''
_g0 = html.find('/* ==== v130 swipe gesture')
_g1 = html.find('/* ==== /v130 swipe gesture')
if _g0 >= 0 and _g1 > _g0:
    SWIPEG = html[_g0:html.find('*/', _g1) + 2]
fire = nocomment(js_fun(html, 'aiSwipeFire'))
check('aiSwipeFire — v328: close 에서 community 타깃이면 v276OpenCommunity · translator 타깃이면 closeAiModal (dir 로 목표 결정)',
      "if(aiSwipeMode === 'close')" in fire and 'v276OpenCommunity' in fire
      and "closeAiModal(); return 'close-assistant';" in fire and "['community', 'assistant', 'translator']" in fire)
check('aiSwipeFire — v328: 메인(open) ring [community, translator, assistant] — left=비서 · right=커뮤니티 · AI 대화(aiSwipeOpenVoice)는 스와이프로 열지 않는다',
      'aiSwipeOpenAssistant' in fire and 'openTransitModal' not in fire
      and 'aiSwipeOpenVoice' not in fire
      and "['community', 'translator', 'assistant']" in fire and "if(tgt === 'assistant')" in fire)
check('화면 맨 위 주석도 v257 방향으로 갱신', '왼쪽 → 오른쪽' in SWIPEG and 'AI 대화' in SWIPEG
      and '좌우 어느 쪽으로 밀어도 닫는다' in SWIPEG and 'v178 창 스와이프 스택' in SWIPEG)

SWIPE_PRE = r"""
var __calls = { ai: 0, close: 0, voice: 0, comm: 0 };
function v276CanOpenFromAssistant(){ return true; }
function v276OpenCommunity(dir){ __calls.comm++; return true; }
function v285OpenCommunityFromTranslator(){ __calls.comm++; return true; }
function openAiModal(){ __calls.ai++; }
function openTransitModal(){ __calls.ai++; }
function aiSwipeOpenAssistant(){ __calls.ai++; return true; }
function closeAiModal(){ __calls.close++; }
function openAiVoiceModal(){ __calls.voice++; }
var __els = {};
function __mk(id){
  return { id:id, hidden:true, textContent:'', className:'', innerHTML:'', children:[], style:{},
           scrollTop:0, scrollHeight:0,
           appendChild:function(c){ this.children.push(c); },
           setAttribute:function(k,v){ this[k]=v; },
           addEventListener:function(){} };
}
function $(id){ if(!__els[id]) __els[id] = __mk(id); return __els[id]; }
var document = { getElementById:function(id){ return __els[id] || null; },
                 createElement:function(t){ return __mk(t); },
                 addEventListener:function(){}, hidden:false };
var window = { innerWidth: 360 };
"""
SWIPE_TEST = r"""
__out = {};
function node(tag, cls, parent){ return { nodeName: tag, className: cls || '', parentNode: parent || null }; }
function ev(target, x, y){ return { touches: [{ clientX:x, clientY:y }], changedTouches: [{ clientX:x, clientY:y }], target: target }; }
function upEv(target, x, y){ return { touches: [], changedTouches: [{ clientX:x, clientY:y }], target: target }; }
var panel = node('DIV', 'panel', node('DIV', 'wrap'));
/* 메인: 오른쪽→왼쪽(left) = 여행 비서 (v283 3단 순환) */
aiSwipeBegin(ev(panel, 300, 400));
aiSwipeEnd(upEv(panel, 100, 405));
__out.main_left_assistant = __calls.ai === 1 && __calls.close === 0 && __calls.voice === 0;
/* 메인: 왼쪽→오른쪽(right) = AI 대화 (v257) */
aiSwipeBegin(ev(panel, 60, 400));
aiSwipeEnd(upEv(panel, 260, 397));
__out.main_right_open = __calls.comm === 1 && __calls.ai === 1 && __calls.close === 0 && __calls.voice === 0;
/* touchmove 에서 먼저 연다 (v131) */
aiSwipeBegin(ev(panel, 240, 400));
var midDir = aiSwipeMove({ touches: [{ clientX: 300, clientY: 402 }], changedTouches: [{ clientX: 300, clientY: 402 }] });
aiSwipeEnd(upEv(panel, 240, 400));
__out.move_right = midDir === 'community' && __calls.comm === 2;
/* v344 번역기 기본 모드: 비서(오른쪽 끝)만 열린 close 에서는 왼쪽 스와이프 차단(양 끝 잠김) · 오른쪽 → 번역기(closeAiModal) */
__els['aiModal'] = __mk('aiModal'); __els['aiModal'].hidden = false;
var c0 = __calls.close, a0 = __calls.ai, m0 = __calls.comm;
aiSwipeBegin(ev(panel, 300, 400));
aiSwipeEnd(upEv(panel, 100, 400));
__out.close_left = __calls.close === c0 && __calls.comm === m0 && __calls.ai === a0 && aiSwipeArmed === false;
aiSwipeBegin(ev(panel, 60, 400));
aiSwipeEnd(upEv(panel, 260, 400));
__out.close_right = __calls.close === c0 + 1 && __calls.comm === m0 && __calls.ai === a0;
__els['aiModal'].hidden = false;
__els['transitModal'] = __mk('transitModal'); __els['transitModal'].hidden = false;
aiSwipeBegin(ev(panel, 300, 400));
aiSwipeEnd(upEv(panel, 100, 400));
__out.other_modal_dead = __calls.close === c0 + 1 && __calls.comm === m0 && aiSwipeArmed === false;
__els['aiModal'].hidden = true; __els['transitModal'].hidden = true;
JSON.stringify(__out);
"""
ctx = quickjs.Context()
ctx.eval(SWIPE_PRE)
ctx.eval(SWIPEG)
try:
    a_got = json.loads(ctx.eval(SWIPE_TEST))
except Exception as e:      # noqa: BLE001
    a_got = {}
    print('  (swipe eval 실패: %s)' % e)
check('quickjs: 메인에서 오른쪽→왼쪽은 여행 비서를 연다 (v328 OFF ring)', a_got.get('main_left_assistant') is True)
check('quickjs: 메인에서 왼쪽→오른쪽은 커뮤니티를 연다 (v328)', a_got.get('main_right_open') is True)
check('quickjs: touchmove 에서 50px 넘으면 그 자리에서 열린다 (right)', a_got.get('move_right') is True)
check('quickjs v344: 번역기 기본 모드 비서(오른쪽 끝)만 열렸을 때 왼쪽 스와이프는 잠김(아무 일 없음)', a_got.get('close_left') is True)
check('quickjs: 비서만 열려 있으면 오른쪽 스와이프 → 번역기(closeAiModal)', a_got.get('close_right') is True)
check('quickjs: 다른 창(transitModal)이 위에 있으면 aiSwipe 는 아무것도 하지 않는다 (v178 이 닫는다)', a_got.get('other_modal_dead') is True)

# ======================================================================
print('\n[③ B) 하위 페이지 좌우 스와이프 닫기 — V178_LAYERS 순서 · v178 엔진]')
# ======================================================================
lb_i = html.find('  var V178_LAYERS = [')
lb_j = html.find('\n  ];', lb_i)
V178_LAYERS_SRC = html[lb_i:lb_j + len('\n  ];')] if lb_i >= 0 and lb_j >= 0 else ''


def layer_pos(lid):
    k = V178_LAYERS_SRC.find("id:'%s'" % lid)
    return k


ai_pos = layer_pos('aiModal')
check('V178_LAYERS 추출 · 45개 안팎', V178_LAYERS_SRC.startswith('  var V178_LAYERS = [') and V178_LAYERS_SRC.count("{ id:'") >= 40,
      str(V178_LAYERS_SRC.count("{ id:'")))
check('🚆 transitModal 이 #aiModal 보다 위(먼저) — 비서 위에 뜬 나라별 교통이 먼저 닫힌다',
      0 <= layer_pos('transitModal') < ai_pos and V178_LAYERS_SRC.count("id:'transitModal'") == 1, str(layer_pos('transitModal')))
sub_above = ['airportModal', 'vaultModal', 'vaultAllModal', 'ledgerModal', 'ripoffModal', 'weatherModal', 'tipModal',
             'taxiModal', 'sosModal', 'stayModal', 'entryModal', 'placesModal', 'lastTrainModal', 'menuFullModal',
             'totalOrderModal', 'receiptModal', 'bigShowModal', 'v171Viewer', 'v234DrawerModal', 'v223YtModal',
             'v223AllergyModal', 'v215Tool', 'aiConnectModal']
check('여행 비서 하위 페이지들이 모두 #aiModal 보다 위 — 공항 · 여권 · 지출 · 바가지 · 날씨 · 팁 · 택시 · SOS · 숙소 · 입국 · 맛집 · 막차 · 메뉴/총주문/영수증 · 서랍 · 유튜브 · 알레르기 · 도구창',
      all(0 <= layer_pos(x) < ai_pos for x in sub_above),
      ','.join([x for x in sub_above if not (0 <= layer_pos(x) < ai_pos)]))
check('v178SwipeEnd — v180 의 「aiModal 은 오른쪽만」 제거 · 안쪽 화면은 v178AiInnerClose() · touchcancel 배선',
      "L.id === 'aiModal' && dx < 0" not in html
      and 'try{ if(v178AiInnerClose()) return (dx < 0) ? \'left\' : \'right\'; }catch(eIC){}' in html
      and "document.addEventListener('touchcancel', v178SwipeEnd, { passive: true })" in html)
check('v178SwipeMove — 마지막 좌표를 적어 두고 50px 넘으면(가로 우세) v178SwipeEnd 로 그 자리에서 닫는다',
      'v178SwLast = { x:mx, y:my };' in html
      and 'if(Math.abs(mdx) >= 50 && Math.abs(mdx) > Math.abs(mdy) * 1.2){' in html
      and 'return v178SwipeEnd({ changedTouches: [{ clientX:mx, clientY:my }] });' in html)
end_src = nocomment(js_fun(html, 'v178SwipeEnd'))
check('v178SwipeEnd — touchcancel 에 좌표가 없어도 touchmove 마지막 좌표(last)로 판정',
      'var last = (typeof v178SwLast !== \'undefined\') ? v178SwLast : null;' in end_src
      and 'var x = last ? last.x : s.x, y = last ? last.y : s.y;' in end_src
      and 'if(isFinite(ex)) x = ex;' in end_src)
blocked_src = nocomment(js_fun(html, 'v178SwipeBlocked'))
check('v178SwipeBlocked — 세로 스크롤 판(overflow-y auto)은 가로로 넘쳐도 막지 않는다 (가로 전용 스크롤 줄만 막음)',
      'var vscroll = (Number(n.scrollHeight) > Number(n.clientHeight) + 4)' in blocked_src
      and "oy.indexOf('auto') >= 0 || oy.indexOf('scroll') >= 0" in blocked_src
      and 'if(!vscroll) return true;' in blocked_src)
check('v178SwipeBlocked — 부채꼴 퀵 메뉴(#v215Fan) · 꺼내기 시트(#v245Sheet) 위에서는 닫지 않는다',
      "id === 'v215Fan' || id === 'v215FanMask' || id === 'v245Sheet' || id === 'v245SheetMask'" in blocked_src)

SW_BLOCK = '  function v178SwipeBlocked(node){'
sw_i = html.find(SW_BLOCK)
sw_end = "try{ document.addEventListener('touchcancel', v178SwipeEnd, { passive: true }); }catch(e){}"
sw_j = html.find(sw_end, sw_i) + len(sw_end)
SW_JSRC = html[sw_i:sw_j] if sw_i >= 0 and sw_j > sw_i else ''
top_src = js_fun(html, 'v178TopLayer')
close_src = js_fun(html, 'v178CloseLayer')
SW_HARNESS = r"""
var __els = {};
function __mkL(id){ var e = { id:id, hidden:true, _cs:null, nodeName:'DIV', parentNode:null, className:'' }; __els[id] = e; return e; }
['airportModal','transitModal','vaultModal','aiModal','ledgerModal','weatherModal','taxiModal','sosModal','ripoffModal','menuFullModal',
 'receiptModal','v234DrawerModal','v215Tool','totalOrderModal','v171Viewer','bigShowModal','photoFullModal','liveFullModal','orderCardModal',
 'rainQuickPop','rainWhereModal','padModal','recModal','indoorModal','stayModal','entryModal','vaultAllModal','placesModal','lastTrainModal',
 'tipModal','mapDrawer','mapModal','noticeModal','helpModal','setModal','proModal','v228ProModal','packModal','aiConnectModal','aiGuideZoom',
 'aiVoiceModal','langPanel','photoBox'].forEach(__mkL);
function v178El(id){ return __els[id] || null; }
function v178BodyClass(){}
var __innerClose = false, __innerCalls = 0;
function v178AiInnerClose(){ __innerCalls++; return __innerClose; }
function v285SwipeMode(){ return 'translator'; }
function v276CanOpenFromAssistant(){ return true; }
var __commDirs = [];
function v276OpenCommunity(dir){ __commDirs.push(String(dir)); return true; }
function closeAiModal(){ __els['aiModal'].hidden = true; }
var window = { __v214DragActive:false,
  getComputedStyle:function(n){ return (n && n._cs) || { overflowX:'visible', overflowY:'visible', overflow:'visible' }; } };
var document = { addEventListener:function(){}, body:{ classList:{ add:function(){}, remove:function(){} } } };
"""
SW_TEST = r"""
var out = {};
function touch(x){ return { clientX:x, clientY:10 }; }
function begin(x, target){ v178SwipeBegin({ touches:[touch(x)], target: target || plain }); }
function end(x){ return v178SwipeEnd({ changedTouches:[touch(x)] }); }
var plain = { nodeName:'DIV', id:'inner', className:'', parentNode:{ nodeName:'BODY' } };
function show(id, on){ __els[id].hidden = !on; }
function topNow(){ var L = v178TopLayer(); return L ? L.id : ''; }
/* ① 공항 혼잡도(airportModal) 위에 비서(aiModal) — 왼쪽 스와이프로 공항만 닫힌다 */
show('aiModal', true); show('airportModal', true);
out.top_air = topNow();
begin(300); out.air_sw = end(200);
out.air_closed = __els.airportModal.hidden === true && __els.aiModal.hidden === false;
/* ② 나라별 교통(transitModal) 위에 비서 — 왼쪽 스와이프로 교통만 닫힌다 */
show('airportModal', false); show('transitModal', true);
out.top_tr = topNow();
begin(300); out.tr_sw = end(210);
out.tr_closed = __els.transitModal.hidden === true && __els.aiModal.hidden === false;
/* ③ 여권·정보(vaultModal) — 오른쪽 스와이프로 닫힌다 */
show('vaultModal', true);
out.top_vault = topNow();
begin(100); out.vault_sw = end(220);
out.vault_closed = __els.vaultModal.hidden === true && __els.aiModal.hidden === false;
/* ④ v344 비서만 열림(번역기 기본 모드 = 오른쪽 끝) — 왼쪽 스와이프는 잠김: 아무 일도 없다 */
out.top_ai = topNow();
begin(300); out.ai_left = end(200);
out.ai_left_comm = __commDirs.length === 0 && __els.aiModal.hidden === false && out.ai_left === '';
/* ⑤ 비서만 열림 — v328 OFF ring: 오른쪽(이전) = 번역기 (closeAiModal) */
show('aiModal', true);
begin(100); out.ai_right = end(220);
out.ai_right_closed = __els.aiModal.hidden === true;
/* ⑥ 비서 안쪽 화면이 열려 있으면 비서 전체 대신 안쪽 화면만 닫는다 */
show('aiModal', true); __innerClose = true;
var ic0 = __innerCalls;
begin(300); out.ai_inner_sw = end(200);
out.ai_inner_kept = __els.aiModal.hidden === false && __innerCalls === ic0 + 1;
__innerClose = false;
__innerCalls = 0;
/* ⑦ touchcancel — 좌표가 없어도 touchmove 마지막 좌표로 닫는다 */
show('ledgerModal', true);
begin(300);
v178SwipeMove({ touches:[touch(260)] });
out.ledger_before = __els.ledgerModal.hidden;
v178SwipeMove({ touches:[touch(240)] });
out.ledger_cancel_closed = __els.ledgerModal.hidden === true;
/* ⑧ touchcancel 이벤트에 좌표가 아예 없어도 마지막 좌표(45px)로 판정해 안 닫힌다 (50px 미만) */
show('weatherModal', true);
begin(300);
v178SwipeMove({ touches:[touch(255)] });
v178SwipeEnd({ changedTouches:[] });
out.weather_kept = __els.weatherModal.hidden === false;
/* ⑨ touchmove 에서 50px 넘으면 그 자리에서 닫힌다 (touchend 없이) */
begin(300);
v178SwipeMove({ touches:[touch(235)] });
out.weather_move_closed = __els.weatherModal.hidden === true;
/* ⑩ 두 손가락이 두 번째로 닿으면 취소 (v184) */
show('taxiModal', true);
begin(300);
v178SwipeMove({ touches:[touch(300), touch(280)] });
end(150);
out.taxi_multi_kept = __els.taxiModal.hidden === false;
/* ⑪ 느린 끌기(>900ms)는 닫지 않는다 */
begin(300); v178SwStart.ms = v178SwStart.ms - 2000; end(150);
out.taxi_slow_kept = __els.taxiModal.hidden === false;
/* ⑫ 세로 스크롤 판(.p168scroll 모양)은 가로로 조금 넘쳐도 막지 않는다 */
var sc = { nodeName:'DIV', id:'', className:'p168scroll', scrollWidth:344, clientWidth:336, scrollHeight:900, clientHeight:420, parentNode:{ nodeName:'BODY' },
  _cs:{ overflowX:'auto', overflowY:'auto', overflow:'auto' } };
out.vscroll_ok = v178SwipeBlocked(sc) === false;
begin(300, sc); end(200);
out.taxi_after_vscroll_closed = __els.taxiModal.hidden === true;
/* ⑬ 가로 전용 스크롤 줄(탭)은 막는다 */
var hrow = { nodeName:'DIV', id:'', className:'tabs', scrollWidth:500, clientWidth:330, scrollHeight:44, clientHeight:44, parentNode:{ nodeName:'BODY' },
  _cs:{ overflowX:'auto', overflowY:'auto', overflow:'auto' } };
out.hscroll_blocked = v178SwipeBlocked(hrow) === true;
/* ⑭ 지도 · 캔버스 · 부채꼴 위에서는 막는다 */
var mapn = { nodeName:'DIV', id:'mapRouteMain', className:'', parentNode:{ nodeName:'BODY' }, _cs:{ overflowX:'visible' } };
out.map_blocked = v178SwipeBlocked(mapn) === true;
var fanMask = { nodeName:'DIV', id:'v215FanMask', className:'', parentNode:{ nodeName:'BODY' }, _cs:{ overflowX:'visible' } };
out.fan_blocked = v178SwipeBlocked(fanMask) === true;
var cvs = { nodeName:'CANVAS', id:'', className:'', parentNode:{ nodeName:'BODY' }, _cs:{ overflowX:'visible' } };
out.canvas_blocked = v178SwipeBlocked(cvs) === true;
/* ⑮ menuFullModal — v212MenuSwipeGate 가 true 면 창을 닫지 않는다 · v269 receiptModal 은 왼쪽→오른쪽 닫기 · 오른쪽→왼쪽 지출 합산 */
show('menuFullModal', true);
window.v212MenuSwipeGate = function(dx){ return true; };
begin(300); end(180);
out.menu_gate_kept = __els.menuFullModal.hidden === false;
window.v212MenuSwipeGate = function(dx){ return false; };
begin(100); end(230);
out.menu_closed = __els.menuFullModal.hidden === true;
var __toLed = 0;
window.v267ReceiptToLedger = function(){ __toLed++; };
show('receiptModal', true);
begin(100); end(230);
out.receipt_close_right = __els.receiptModal.hidden === true && __toLed === 0;
show('receiptModal', true);
begin(230); end(100);
out.receipt_to_ledger = __toLed === 1 && __els.receiptModal.hidden === false;
JSON.stringify(out);
"""
try:
    swctx = quickjs.Context()
    swctx.eval(SW_HARNESS)
    swctx.eval(V178_LAYERS_SRC)
    swctx.eval(top_src)
    swctx.eval(close_src)
    swctx.eval(SW_JSRC)
    sw = json.loads(swctx.eval(SW_TEST))
except Exception as e:      # noqa: BLE001
    sw = {}
    print('  (v178 sweep eval 실패: %s)' % e)

check('quickjs: 공항 혼잡도가 맨 위 · 왼쪽 스와이프로 공항만 닫히고 비서는 남는다',
      sw.get('top_air') == 'airportModal' and sw.get('air_sw') == 'left' and sw.get('air_closed') is True, str(sw.get('top_air')))
check('quickjs: 나라별 교통이 비서보다 먼저(맨 위) · 왼쪽 스와이프로 교통만 닫힌다',
      sw.get('top_tr') == 'transitModal' and sw.get('tr_sw') == 'left' and sw.get('tr_closed') is True, str(sw.get('top_tr')))
check('quickjs: 여권·정보 — 오른쪽 스와이프로 닫힌다', sw.get('top_vault') == 'vaultModal' and sw.get('vault_closed') is True)
check('quickjs v344: 비서만 열려 있을 때 왼쪽 스와이프 → 잠김(양 끝 · v276OpenCommunity 호출 없음 · 비서 유지)',
      sw.get('top_ai') == 'aiModal' and sw.get('ai_left') == '' and sw.get('ai_left_comm') is True, str(sw.get('ai_left')))
check('quickjs: 비서만 열려 있을 때 오른쪽 스와이프 → 번역기(closeAiModal)', sw.get('ai_right') == 'right' and sw.get('ai_right_closed') is True)
check('quickjs: 비서 안쪽 화면(설정·메뉴 결과·라이브 등)이 열려 있으면 비서는 그대로, 안쪽만 닫는다',
      sw.get('ai_inner_kept') is True and sw.get('ai_inner_sw') == 'left')
check('quickjs: touchmove 마지막 좌표로 — 40px 에선 안 닫고, 60px 에서 그 자리에서 닫는다 (touchcancel · 좌표 없음)',
      sw.get('ledger_before') is False and sw.get('ledger_cancel_closed') is True)
check('quickjs: touchcancel 좌표 없음 + 마지막 좌표 45px → 50px 미만이라 안 닫힌다 (스크롤 오작동 없음)',
      sw.get('weather_kept') is True)
check('quickjs: touchmove 에서 50px 넘으면 touchend 없이 그 자리에서 닫힌다', sw.get('weather_move_closed') is True)
check('quickjs: 두 번째 손가락이 닿으면 스와이프 취소 (v184 유지)', sw.get('taxi_multi_kept') is True)
check('quickjs: 느린 끌기(900ms 초과)는 닫지 않는다', sw.get('taxi_slow_kept') is True)
check('quickjs: 세로 스크롤 판은 가로로 조금 넘쳐도 막지 않는다 · 가로 전용 스크롤 줄은 막는다',
      sw.get('vscroll_ok') is True and sw.get('taxi_after_vscroll_closed') is True and sw.get('hscroll_blocked') is True)
check('quickjs: 지도 · 캔버스 · 부채꼴 위는 막는다', sw.get('map_blocked') is True and sw.get('canvas_blocked') is True
      and sw.get('fan_blocked') is True)
check('quickjs: menuFullModal 게이트 유지 · v269 receiptModal 왼쪽→오른쪽(dx > 0)은 창 닫기 · 오른쪽→왼쪽(dx < 0)은 지출 합산(v267ReceiptToLedger · 창 유지)',
      sw.get('menu_gate_kept') is True and sw.get('menu_closed') is True
      and sw.get('receipt_close_right') is True and sw.get('receipt_to_ledger') is True)

# ======================================================================
print('\n[④ C) 아이콘 꾹 누르면 부채꼴 퀵 메뉴 — v244 드래그 엔진 pointercancel 방어]')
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
check('onCancel(ev) — 꾹 누르기 전 pointercancel 은 drag.canceled=true 로 타이머를 살린다 (v182TouchInside · ev.buttons !== 0)',
      'function onCancel(ev){' in V244_JS
      and "if(drag.active || drag.fan || drag.armed){ finish(!!drag.active); return; }" in V244_JS
      and "typeof ev.buttons === 'number' && ev.buttons !== 0){ drag.canceled = true; return; }" in V244_JS
      and "typeof v182TouchInside === 'function' && v182TouchInside(drag.el)){ drag.canceled = true; return; }" in V244_JS)
check('타이머 — 부채꼴이 열리면 drag.canceled 일 때 finishCanceledFan() · 부채꼴 없는 아이콘은 드래그 시작 안 함',
      'if(drag.canceled) finishCanceledFan();' in V244_JS and 'if(drag.canceled){ finish(false); return; }' in V244_JS)
check('finishCanceledFan — drag 비우고 .v214pressing 제거 · click 한 번 삼킴(1.5초) · armSwallow 시간 제한',
      'function finishCanceledFan(){' in V244_JS and 'armSwallow(1500);' in V244_JS
      and 'swallowUntil = (new Date()).getTime() + (Number(ms) || 600);' in V244_JS
      and 'if((new Date()).getTime() <= swallowUntil){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e){} }' in V244_JS)
check('touchend · touchcancel 감시 — pointercancel 뒤 꾹 누르기 전에 손을 떼면 타이머를 거둔다',
      'var v252CancelIfGone = function(ev){' in V244_JS
      and "document.addEventListener('touchend', v252CancelIfGone, { passive:true });" in V244_JS
      and "document.addEventListener('touchcancel', v252CancelIfGone, { passive:true });" in V244_JS)
check('GRID touchmove — pointercancel 뒤 14px 넘게 움직이면(스크롤) 타이머를 거둔다',
      'if(ddx*ddx + ddy*ddy > MOVE_PX*MOVE_PX) finish(false);' in V244_JS)
check('contextmenu — 부채꼴이 열려 있으면(v215 fanIsOpen) Android 롱프레스 메뉴도 막는다',
      "window.jb215 && typeof window.jb215.fanIsOpen === 'function' && window.jb215.fanIsOpen()" in V244_JS
      and 'if(drag || fanOn){ try{ if(ev.preventDefault) ev.preventDefault(); }catch(e){} }' in V244_JS)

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
var IDS = ['v205RestFolder','v205PrepFolder','v210AirFolder','aiLiveBtn','hubViewerBtn','v210TransitBtn','v240AllToolsCell','v210HubBtn'];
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
var __fanOpened = 0, __fanClosed = 0, __fanOpen = false;
var window = { addEventListener:function(t,f){ (__winL[t]=__winL[t]||[]).push(f); }, __v214DragActive:false,
  __v215FanOpen:function(el,id){ __fanOpened++; __fanOpen = true; return id !== 'v240AllToolsCell'; },
  __v215FanClose:function(){ __fanClosed++; __fanOpen = false; },
  jb215:{ fanIsOpen:function(){ return __fanOpen; } } };
var __touchInside = false;
function v182TouchInside(el){ return __touchInside; }
var navigator = { vibrate:function(){} };
__J__
var __out = {};
function __pd(id, x, y){ var cell=__els[id]; __grid._l['pointerdown'].forEach(function(f){ f({ target:{ parentElement:cell, id:id+'Child' }, pointerId:1, button:0, clientX:x, clientY:y }); }); }
function __pm(x,y){ (__winL['pointermove']||[]).forEach(function(f){ f({ clientX:x, clientY:y, cancelable:true, preventDefault:function(){} }); }); }
function __pu(x,y){ (__winL['pointerup']||[]).forEach(function(f){ f({ clientX:x, clientY:y }); }); }
function __pc(ev){ (__winL['pointercancel']||[]).forEach(function(f){ f(ev || {}); }); }
function __tm(x,y){ var prevented=0; (__grid._l['touchmove']||[]).forEach(function(f){ f({ cancelable:true, preventDefault:function(){ prevented++; }, touches:(x==null?undefined:[{clientX:x,clientY:y}]) }); }); return prevented; }
function __te(touches){ (__docL['touchend']||[]).forEach(function(f){ f({ touches: touches || [], changedTouches: touches || [] }); }); }
function __click(){ var p=0,s=0; __grid._l['click'][0]({ preventDefault:function(){ p++; }, stopPropagation:function(){ s++; } }); return { p:p, s:s }; }
var r0 = __els['v205RestFolder'].getBoundingClientRect();
var x0 = r0.left+40, y0 = r0.top+40;

/* ① WebView 가 손가락이 붙어 있는데 pointercancel 을 보냈다 — 꾹 누르기 타이머가 살아 부채꼴이 열린다 */
__touchInside = true;
__pd('v205RestFolder', x0, y0);
__pc({});
__out.cancelBeforeFan = __fanOpened;
__runTimers(350,350);
__out.spurious_fan = __fanOpened;
__out.spurious_dragOff = window.__v214DragActive !== true;
var ck1 = __click();
__out.spurious_click_swallowed = (ck1.p === 1 && ck1.s === 1);
/* 그 뒤 다른 아이콘 짧은 탭 — click 이 그대로 통과한다 (drag 상태가 안 남았다) */
__pd('aiLiveBtn', 3*84+40, y0);
__pu(3*84+40, y0);
var ck2 = __click();
__out.after_tap_click = (ck2.p === 0 && ck2.s === 0);
var n1 = __fanOpened;
__touchInside = false;
__pd('v210HubBtn', __els['v210HubBtn'].getBoundingClientRect().left+40, y0);
__runTimers(350,350);
__out.next_hold_fan = __fanOpened === n1 + 1;
__pu(__els['v210HubBtn'].getBoundingClientRect().left+40, y0);
/* ② pointercancel 뒤 꾹 누르기 전에 손을 떼면(touchend, touches 비었음) 타이머가 거둬진다 */
__touchInside = true;
var n2 = __fanOpened;
__pd('v205PrepFolder', 84+40, y0);
__pc({});
__te([]);
__runTimers(350,350);
__out.early_lift_nofan = __fanOpened === n2;
/* ③ pointercancel 뒤 손가락이 14px 넘게 움직이면(스크롤) 타이머가 거둬진다 */
__touchInside = true;
__pd('v210AirFolder', 2*84+40, y0);
__pc({});
__tm(2*84+40, y0 + 30);
__runTimers(350,350);
__out.scroll_nofan = __fanOpened === n2;
/* ④ ev.buttons !== 0 (포인터가 아직 눌린 상태) pointercancel 도 무시한다 */
__touchInside = false;
__pd('hubViewerBtn', 4*84+40, y0);
__pc({ buttons: 1 });
__runTimers(350,350);
__out.buttons_fan = __fanOpened === n2 + 1;
__pu(4*84+40, y0);
/* ⑤ 손가락이 이미 뗀 뒤의 pointercancel(v182TouchInside false · buttons 0)은 그대로 취소 */
__touchInside = false;
var n3 = __fanOpened;
__pd('v210TransitBtn', 5*84+40, y0);
__pc({});
__runTimers(350,350);
__out.real_cancel_nofan = __fanOpened === n3;
/* ⑥ drag 중 pointercancel — v244 대로 바꾼 순서 저장하고 끝낸다 */
__touchInside = false;
__pd('aiLiveBtn', 3*84+40, y0);
__runTimers(350,350);
__pm(1*84+40, 1*110+40);
__pc({});
__out.drag_cancel_ended = window.__v214DragActive !== true && !document.body.classList.contains('v214dragging');
/* ⑦ 부채꼴이 열려 있으면 contextmenu 를 막는다 */
var cmPrev = 0;
__fanOpen = true;
(__grid._l['contextmenu']||[]).forEach(function(f){ f({ preventDefault:function(){ cmPrev++; } }); });
__out.contextmenu_blocked = cmPrev === 1;
JSON.stringify(__out);
'''


def run_c():
    src = MOCK.replace('__SAVED__', '{}').replace('__J__', V244_JS)
    ctx = quickjs.Context()
    return json.loads(ctx.eval(src))


try:
    c = run_c()
    check('quickjs: pointercancel 이 와도 손가락이 붙어 있으면 꾹 누르기 타이머가 살아 부채꼴이 열린다 (회귀 수정)',
          c.get('cancelBeforeFan') == 0 and c.get('spurious_fan') == 1 and c.get('spurious_dragOff') is True)
    check('quickjs: 꾹 누르기로 열린 부채꼴 뒤 click 한 번은 삼킨다 (폴더·모달 안 열림) · 그 뒤 탭은 정상',
          c.get('spurious_click_swallowed') is True and c.get('after_tap_click') is True)
    check('quickjs: drag 상태가 안 남았다 — 다음 아이콘 꾹 누르기 정상 동작', c.get('next_hold_fan') is True)
    check('quickjs: pointercancel 뒤 꾹 누르기 전에 손을 떼면(touchend) 부채꼴이 안 열린다', c.get('early_lift_nofan') is True)
    check('quickjs: pointercancel 뒤 14px 넘게 움직이면(스크롤) 부채꼴이 안 열린다', c.get('scroll_nofan') is True)
    check('quickjs: ev.buttons !== 0 인 pointercancel 도 무시하고 부채꼴을 연다', c.get('buttons_fan') is True)
    check('quickjs: 손가락이 이미 뗀 뒤의 pointercancel 은 그대로 취소 (v244 규칙 유지)', c.get('real_cancel_nofan') is True)
    check('quickjs: 드래그 중 pointercancel 은 바꾼 순서를 저장하고 끝낸다 (v244 유지)', c.get('drag_cancel_ended') is True)
    check('quickjs: 부채꼴이 열려 있으면 contextmenu 를 막는다 (Android 롱프레스 메뉴)', c.get('contextmenu_blocked') is True)
except Exception as e:      # noqa: BLE001
    check('quickjs: v244 드래그 엔진 실행', False, str(e)[:300])

# ======================================================================
print('\n' + '=' * 70)
if fails:
    print('FAILED %d / %d — %s' % (len(fails), checks[0], ', '.join(fails)))
    sys.exit(1)
print('ALL PASS — %d checks' % checks[0])
