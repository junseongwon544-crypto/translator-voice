# -*- coding: utf-8 -*-
"""v130 검사 (v131 갱신) — 손날(가로) 스와이프 + 🎙️ AI 음성 대화 모드.

준 요청(2026-12-15):
  ① "어플에서 화면을 오른쪽에서 왼쪽으로 넘기면 ai도우미로 넘어가고,
     왼쪽에서 오른쪽으로 넘기면 ai랑 대화할 수 있게도 할 수 있어?"
  ② "손날로 넘길 때 나올 수 있게. 글 말고 대화 모드가 뜨게 할 순 없어?"

검사 항목
  ① 스와이프 판정 — 방향·최소거리(50px)·가로우세(|dx| > |dy|*1.35)·시간(1000ms)·화면 끝 16px·모달 열림
  ② 제외 대상 — .topacts·.langgrid·.langsearch·.chips·.recent, select/button 위에서 시작한 터치
     (v131: 화면 가운데 흰 입력칸 textarea#input·input 위에서도 손날로 넘길 수 있게 막지 않는다)
  ②' v131 실기기 대응 — touchmove 에서 마지막 좌표 추적·확실해지면 그 자리에서 열기,
     touchend 대신 오는 touchcancel 도 같은 판정, 손날 터치 2점 허용(3손가락 핀치만 제외)
  ③ 두 방향 동작 — 오른쪽→왼쪽 = 🚆 나라별 교통·예약(openTransitModal·v141), 왼쪽→오른쪽 = 음성 대화(openAiVoiceModal)
  ④ 음성 대화 — 잠금이면 안 시작 · 시작하면 듣기 · 들은 말은 aiVoiceHandleUserSpeech 로만
     · 프롬프트(최근 6턴·1~3문장 구어체) · 기호 제거 · TTS 후 다시 듣기 · 닫기/일시정지 시 정리
  ⑤ index.html · assets/index.html 바이트 동일 + JS 문법(esprima) + 버전 143 / 1.4.3

  python3 tests/swipe_voice_v130.py [index.html 경로]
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
html = open(path, encoding='utf-8').read()
try:
    import v290_testlib as _v290tl
    html = _v290tl.inline_modules(html)
except Exception:
    pass

ASSETS = os.path.join(ROOT, 'android/app/src/main/assets/index.html')
GRADLE = os.path.join(ROOT, 'android/app/build.gradle.kts')


def grab(tag):
    start = html.index('/* ==== ' + tag)
    end = html.index('/* ==== /' + tag)
    end = html.index('*/', end) + 2
    return html[start:end]


SWIPE = grab('v130 swipe gesture')
VOICE = grab('v130 ai-voice-chat')

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-26s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-26s %s' % (name, detail))


# =====================================================================
# ① 스와이프 판정 — quickjs 로 그대로 실행
# =====================================================================
SWIPE_PRE = r"""
var __calls = { ai: 0, voice: 0, transit: 0, close: 0 };
function openAiModal(){ __calls.ai++; }
function openTransitModal(){ __calls.ai++; }   // 왼쪽→오른쪽(위쪽 절반) = 대중교통 (v165)
function aiSwipeOpenAssistant(){ __calls.ai++; return true; }   // v252: 왼쪽→오른쪽 = 🧳 여행 비서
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
function t(name, a, b, c){ __out[name] = arguments.length > 2 ? c : b; }
__out = {};
// 방향 — v131: 50px 부터 인정
__out.min_left = aiSwipeDirection(-100, 5) == 'left';
__out.min_right = aiSwipeDirection(100, -5) == 'right';
__out.min_50 = aiSwipeDirection(-50, 5) == 'left';
__out.min_51 = aiSwipeDirection(51, 0) == 'right';
__out.short = aiSwipeDirection(-49, 0) == '';
__out.short_60 = aiSwipeDirection(-60, 0) == 'left';          // v130 에서는 75px 미만이라 안 열렸다
__out.diagonal = aiSwipeDirection(-100, -100) == '';
__out.diagonal2 = aiSwipeDirection(90, 70) == '';
__out.ratio_ok = aiSwipeDirection(-100, 70) == 'left';        // 100 > 70 * 1.35 = 94.5
__out.ratio_no = aiSwipeDirection(-100, 80) == '';            // 100 <= 108 (세로가 커서 제외)
__out.wide_ok = aiSwipeDirection(-120, 40) == 'left';
__out.zero = aiSwipeDirection(0, 0) == '';
// 화면 끝 16px (v131: 28 → 16)
__out.edge_l = aiSwipeEdgeBlocked(10, 360) === true;
__out.edge_l15 = aiSwipeEdgeBlocked(15, 360) === true;
__out.edge_l16 = aiSwipeEdgeBlocked(16, 360) === false;
__out.edge_r = aiSwipeEdgeBlocked(350, 360) === true;
__out.edge_r16 = aiSwipeEdgeBlocked(343, 360) === false;
__out.edge_mid = aiSwipeEdgeBlocked(100, 360) === false;
__out.edge_nan = aiSwipeEdgeBlocked('x', 360) === true;
// 시간 — 1000ms 까지 (v131: 800 → 1000)
__out.time_ok = aiSwipeTimeOk(700) === true;
__out.time_max = aiSwipeTimeOk(1000) === true;
__out.time_slow = aiSwipeTimeOk(1001) === false;
// 제외 대상 — v131: textarea·input 은 더 이상 막지 않는다
function node(tag, cls, parent){
  return { nodeName: tag, className: cls || '', parentNode: parent || null };
}
__out.tg_button = aiSwipeBlockedByTarget(node('BUTTON')) === true;
__out.tg_input = aiSwipeBlockedByTarget(node('INPUT')) === false;
__out.tg_textarea = aiSwipeBlockedByTarget(node('TEXTAREA')) === false;
__out.tg_textarea_chain = aiSwipeBlockedByTarget(node('TEXTAREA', '', node('SECTION', 'panel', node('BODY')))) === false;
__out.tg_input_ok = aiSwipeBlockedByTarget(node('INPUT', '', node('DIV', 'mapbar'))) === false;
__out.tg_select = aiSwipeBlockedByTarget(node('SELECT')) === true;
__out.tg_option = aiSwipeBlockedByTarget(node('OPTION')) === true;
__out.tg_topacts = aiSwipeBlockedByTarget(node('DIV', 'topacts')) === true;
__out.tg_langgrid = aiSwipeBlockedByTarget(node('DIV', 'langgrid langall')) === true;
__out.tg_langsearch = aiSwipeBlockedByTarget(node('INPUT', 'langsearch')) === true;   // input 이라도 언어검색은 막는다
__out.tg_chips = aiSwipeBlockedByTarget(node('DIV', 'chips')) === true;
__out.tg_recent = aiSwipeBlockedByTarget(node('DIV', 'recent')) === false;   // v263: .recent 는 막지 않는다
__out.tg_child = aiSwipeBlockedByTarget(node('SPAN', 'chip', node('DIV', 'recent'))) === false;
__out.tg_ok = aiSwipeBlockedByTarget(node('DIV', 'panel', node('DIV', 'wrap'))) === false;
__out.tg_body = aiSwipeBlockedByTarget(node('BODY')) === false;
// 모달 열림
__out.modal_closed = aiSwipeModalOpen() === false;
__els['aiModal'] = __mk('aiModal'); __els['aiModal'].hidden = false;
__out.modal_open = aiSwipeModalOpen() === true;
__els['aiModal'].hidden = true;
// 진짜 터치 흉내 (touches = 지금 닿아 있는 점, changedTouches = 바뀐 점)
function ev(target, x, y){
  return { touches: [{ clientX:x, clientY:y }], changedTouches: [{ clientX:x, clientY:y }], target: target };
}
function upEv(target, x, y){
  return { touches: [], changedTouches: [{ clientX:x, clientY:y }], target: target };
}
var panel = node('DIV', 'panel', node('DIV', 'wrap'));
aiSwipeBegin(ev(panel, 300, 400));
__out.begin_ok = aiSwipeArmed === true;
aiSwipeEnd(upEv(panel, 100, 405));
__out.call_left = __calls.ai === 0 && __calls.voice === 0;      // v252: 오른쪽 → 왼쪽은 메인에서 아무것도 열지 않는다
aiSwipeBegin(ev(panel, 60, 400));
aiSwipeEnd(upEv(panel, 260, 397));
__out.call_right = __calls.ai === 0 && __calls.voice === 1;     // v257: 왼쪽 → 오른쪽 = 🎙️ AI 대화
// v131: 60px 만 밀어도 열린다
aiSwipeBegin(ev(panel, 60, 400));
aiSwipeEnd(upEv(panel, 120, 402));
__out.call_60 = __calls.voice === 2;
// v131: 손날 터치는 touchend 대신 touchcancel 로 끝난다
aiSwipeBegin(ev(panel, 60, 400));
aiSwipeEnd({ touches: [], changedTouches: [{ clientX:120, clientY:402 }], target: panel });
__out.call_cancel = __calls.voice === 3;
// touchcancel 에 좌표가 없으면 touchmove 로 적어 둔 마지막 좌표로 판정 (여기선 15px 라 안 열린다)
aiSwipeBegin(ev(panel, 60, 400));
aiSwipeMove({ touches: [], changedTouches: [{ clientX:75, clientY:401 }], target: panel });
var aiMid = __calls.voice;
aiSwipeEnd({ touches: [], changedTouches: [], target: panel });
__out.cancel_last = __calls.voice === aiMid && aiSwipeArmed === false;
// v131: touchmove 에서 이미 확실하면 손을 떼기 전에 바로 열린다 (그리고 한 번만)
var aiBefore = __calls.ai, voiceBefore = __calls.voice;
aiSwipeBegin(ev(panel, 240, 400));
var midDir = aiSwipeMove({ touches: [{ clientX:300, clientY:402 }], changedTouches: [{ clientX:300, clientY:402 }] });
__out.move_fire = midDir === 'right' && __calls.voice === voiceBefore + 1 && aiSwipeArmed === false;
aiSwipeEnd(upEv(panel, 240, 400));
__out.move_once = __calls.voice === voiceBefore + 1 && __calls.ai === aiBefore;   // 떼도 두 번 열지 않는다
// 손날 터치로 순간 2점이 잡혀도 된다 (3손가락 이상만 제외)
aiSwipeBegin({ touches: [{ clientX:240, clientY:400 }, { clientX:232, clientY:406 }], target: panel });
__out.begin_two = aiSwipeArmed === true;
aiSwipeEnd(upEv(panel, 300, 402));
__out.call_two = __calls.voice === voiceBefore + 2;
aiSwipeBegin({ touches: [{ clientX:300, clientY:400 }, { clientX:292, clientY:406 }, { clientX:310, clientY:395 }], target: panel });
__out.begin_three = aiSwipeArmed === false;
// 제외되는 제스처는 아무 것도 열지 않는다
var aiNow = __calls.ai, voiceNow = __calls.voice;
aiSwipeBegin(ev(node('BUTTON', '', panel), 60, 400));
aiSwipeEnd(upEv(node('BUTTON', '', panel), 260, 400));
__out.call_button = __calls.ai === aiNow && __calls.voice === voiceNow;
aiSwipeBegin(ev(panel, 10, 400));
aiSwipeEnd(upEv(panel, 200, 400));
__out.call_edge = __calls.voice === voiceNow + 1 && __calls.ai === aiNow;   // v263: 왼쪽 가장자리(› AI 대화 슬라이더 자리)에서도 열린다
aiNow = __calls.ai; voiceNow = __calls.voice;
aiSwipeBegin(ev(node('DIV', 'topacts'), 60, 400));
aiSwipeEnd(upEv(node('DIV', 'topacts'), 260, 400));
__out.call_topacts = __calls.ai === aiNow && __calls.voice === voiceNow;
// v252: 여행 비서만 열려 있을 때(아무것도 위에 없음) — 좌우 어느 쪽으로 밀어도 닫힌다
__els['aiModal'].hidden = false;
var closeBefore = __calls.close;
aiSwipeBegin(ev(panel, 300, 400));
aiSwipeEnd(upEv(panel, 100, 400));
__out.close_left = __calls.close === closeBefore + 1 && __calls.ai === aiNow && __calls.voice === voiceNow;
aiSwipeBegin(ev(panel, 60, 400));
aiSwipeEnd(upEv(panel, 260, 400));
__out.close_right = __calls.close === closeBefore + 2 && __calls.ai === aiNow && __calls.voice === voiceNow;
__out.call_modal = __calls.ai === aiNow && __calls.voice === voiceNow;
__els['aiModal'].hidden = true;
// 느린 끌기는 제스처가 아니다 (touchmove 에서도 접힌다)
aiSwipeBegin(ev(panel, 60, 400));
aiSwipeStartMs = aiSwipeStartMs - 2000;
aiSwipeEnd(upEv(panel, 260, 400));
__out.call_slow = __calls.ai === aiNow && __calls.voice === voiceNow;
aiSwipeBegin(ev(panel, 60, 400));
aiSwipeStartMs = aiSwipeStartMs - 2000;
aiSwipeMove({ touches: [{ clientX:120, clientY:400 }], changedTouches: [{ clientX:120, clientY:400 }] });
__out.slow_move_off = aiSwipeArmed === false && __calls.ai === aiNow;
// 세로로 밀기(스크롤)는 제스처가 아니다
aiSwipeBegin(ev(panel, 300, 400));
aiSwipeEnd(upEv(panel, 290, 100));
__out.call_vertical = __calls.ai === aiNow && __calls.voice === voiceNow;
// v131: 가운데 흰 입력칸(textarea#input) 위에서도 손날로 넘기면 열린다
aiSwipeBegin(ev(node('TEXTAREA', '', node('SECTION', 'panel', node('BODY'))), 60, 400));
aiSwipeEnd(upEv(panel, 120, 402));
__out.call_textarea = __calls.voice === voiceNow + 1;
JSON.stringify(__out);"""

ctx = quickjs.Context()
ctx.eval(SWIPE_PRE)
ctx.eval(SWIPE)
try:
    swipe_got = json.loads(ctx.eval(SWIPE_TEST))
except Exception as e:      # noqa: BLE001
    swipe_got = {}
    print('  (swipe eval 실패: %s)' % e)

print('swipe / voice v130(+v131) 검사 —', path)


def ok(name, key, detail=''):
    check(name, bool(swipe_got.get(key)), detail)


ok('dir_left', 'min_left', '오른쪽→왼쪽 = left')
ok('dir_right', 'min_right', '왼쪽→오른쪽 = right')
ok('dir_50', 'min_50', '50px 도 제스처 (v131)')
ok('dir_51', 'min_51')
ok('dir_short', 'short', '49px 는 제스처 아님')
ok('dir_60', 'short_60', 'v130 에서 막히던 60px 이 이제 열린다')
ok('dir_diagonal', 'diagonal', '|dx| <= |dy|*1.35 는 제스처 아님')
ok('dir_diagonal2', 'diagonal2', '90/70 은 대각선이라 제외')
ok('dir_ratio', 'ratio_ok', '100/70 은 가로 (100 > 94.5)')
ok('dir_ratio_no', 'ratio_no', '100/80 은 제외')
ok('dir_wide', 'wide_ok', '|dx|=120, |dy|=40 은 가로 제스처')
ok('dir_zero', 'zero')
ok('edge_left', 'edge_l', '화면 왼쪽 끝 16px 무시')
ok('edge_left2', 'edge_l15')
ok('edge_left3', 'edge_l16', '16px 부터는 시작 가능 (v131)')
ok('edge_right', 'edge_r', '화면 오른쪽 끝 16px 무시')
ok('edge_right3', 'edge_r16')
ok('edge_middle', 'edge_mid')
ok('edge_nan', 'edge_nan')
ok('time_ok', 'time_ok')
ok('time_max', 'time_max', '1000ms 까지 인정 (v131)')
ok('time_slow', 'time_slow', '1001ms 는 제외')
ok('skip_button', 'tg_button')
ok('allow_input', 'tg_input', 'input 위에서도 손날 스와이프 (v131)')
ok('allow_textarea', 'tg_textarea', 'textarea 위에서도 (v131)')
ok('allow_textarea2', 'tg_textarea_chain', '부모에 막는 클래스가 없으면 통과')
ok('allow_input2', 'tg_input_ok')
ok('skip_select', 'tg_select')
ok('skip_option', 'tg_option')
ok('skip_topacts', 'tg_topacts', '.topacts 위에서는 무시')
ok('skip_langgrid', 'tg_langgrid', '.langgrid 위에서는 무시')
ok('skip_langsearch', 'tg_langsearch', '언어 검색 input 은 여전히 제외')
ok('skip_chips', 'tg_chips')
ok('skip_recent', 'tg_recent', 'v263: .recent 위에서도 스와이프 허용')
ok('skip_child', 'tg_child', '자식 요소에서 시작해도 부모로 올라가 판정')
ok('allow_body', 'tg_ok', '본문 위에서는 제스처 인정')
ok('allow_body2', 'tg_body')
ok('modal_closed', 'modal_closed')
ok('modal_open', 'modal_open', '모달이 열려 있으면 무시')
ok('begin_armed', 'begin_ok', '터치를 받아 둔다')
ok('no_open_left', 'call_left', 'v252: 메인에서 오른쪽→왼쪽은 아무것도 열지 않는다')
ok('open_right', 'call_right', 'v257: 왼쪽→오른쪽 = 🎙️ AI 대화')
ok('open_60px', 'call_60', '60px 만 밀어도 연다 (v131)')
ok('open_cancel', 'call_cancel', 'touchend 없이 touchcancel 로 끝나도 연다 (v131)')
ok('cancel_last_xy', 'cancel_last', 'cancel 에 좌표가 없으면 마지막 좌표로 판정')
ok('move_fires', 'move_fire', '확실해지면 touchmove 에서 바로 연다 (v131)')
ok('move_once', 'move_once', '한 제스처에 한 번만 연다')
ok('begin_two_touch', 'begin_two', '손날 터치 2점까지 허용 (v131)')
ok('open_two_touch', 'call_two')
ok('begin_three_touch', 'begin_three', '3손가락 핀치는 제외')
ok('no_call_button', 'call_button', '버튼 위 제스처는 아무 것도 열지 않음')
ok('call_edge_open', 'call_edge', 'v263: 왼쪽 가장자리에서 시작한 왼→오른 스와이프도 연다')
ok('no_call_topacts', 'call_topacts')
ok('close_left', 'close_left', 'v252: 비서만 열려 있을 때 왼쪽 스와이프로 닫힘')
ok('close_right', 'close_right', 'v252: 비서만 열려 있을 때 오른쪽 스와이프로도 닫힘')
ok('no_call_modal', 'call_modal', '모달이 열려 있으면 열기 호출은 없다 (닫기만)')
ok('no_call_slow', 'call_slow')
ok('slow_move_off', 'slow_move_off', '느린 끌기는 touchmove 에서 접힌다')
ok('no_call_vertical', 'call_vertical', '세로 스크롤은 제스처 아님')
ok('open_textarea', 'call_textarea', '가운데 입력칸 위에서 손날로 넘기면 열린다 (v131)')

check('swipe_min_50', 'AI_SWIPE_MIN_X = 50' in SWIPE and 'AI_SWIPE_RATIO = 1.35' in SWIPE
      and 'AI_SWIPE_MAX_MS = 1000' in SWIPE and 'AI_SWIPE_EDGE = 16' in SWIPE, '상수 50/1.35/1000/16')
check('swipe_allow_typing', 'TEXTAREA:1' not in SWIPE and 'INPUT:1' not in SWIPE
      and 'SELECT:1' in SWIPE and 'BUTTON:1' in SWIPE, 'BLOCK_TAGS 에서 textarea·input 제외')
check('swipe_last_xy', 'aiSwipeLastX' in SWIPE and 'aiSwipeLastY' in SWIPE, 'touchmove 좌표 추적')
check('swipe_modal_ids', all(('#' + i) in SWIPE or ("'" + i + "'") in SWIPE for i in
                            ['aiModal', 'aiVoiceModal', 'setModal', 'helpModal', 'langPanel', 'mapModal', 'onboardModal']),
      '모달 목록에 aiModal·aiVoiceModal·setModal·helpModal·langPanel·mapModal·onboardModal')
check('swipe_wired', "document.addEventListener('touchstart', aiSwipeBegin" in SWIPE
      and "document.addEventListener('touchend', aiSwipeEnd" in SWIPE, 'touchstart/touchend 배선')
check('swipe_move_wired', "document.addEventListener('touchmove', aiSwipeMove" in SWIPE
      and "document.addEventListener('touchcancel', aiSwipeEnd" in SWIPE, 'touchmove/touchcancel 배선 (v131)')
check('swipe_passive', SWIPE.count('{ passive: true }') >= 3, '스크롤을 막지 않는다 (passive)')

# =====================================================================
# ② 음성 대화 — quickjs 로 그대로 실행
# =====================================================================
VOICE_PRE = r"""
var __els = {}, __calls = { ai:0, speak:[], prompt:'', aiCount:0 };
function __mk(id){
  return { id:id, hidden:true, textContent:'', className:'', innerHTML:'', children:[], style:{},
           scrollTop:0, scrollHeight:0,
           appendChild:function(c){ this.children.push(c); return c; },
           setAttribute:function(k,v){ this[k]=v; },
           addEventListener:function(){} };
}
function $(id){ if(!__els[id]) __els[id] = __mk(id); return __els[id]; }
var document = { getElementById:function(id){ return __els[id] || null; },
                 createElement:function(t){ return __mk(t); },
                 addEventListener:function(){}, hidden:false };
var window = { innerWidth:360 };
var __lastSR = null;
function FakeSR(){
  this.lang = ''; this.continuous = false; this.interimResults = false; this.maxAlternatives = 1;
  this.onstart = null; this.onresult = null; this.onerror = null; this.onend = null;
  __lastSR = this;
}
FakeSR.prototype.start = function(){ __calls.srStarts = (__calls.srStarts || 0) + 1; };
FakeSR.prototype.abort = function(){ __calls.srAborts = (__calls.srAborts || 0) + 1; };
FakeSR.prototype.stop = function(){ __calls.srStops = (__calls.srStops || 0) + 1; };
window.SpeechRecognition = FakeSR;
window.webkitSpeechRecognition = FakeSR;
var uiLang = 'ko';
var dialogOn = false, dialogBtn = null, speaking = false;
function stopDialog(){ dialogOn = false; }
function stopRecog(){ __calls.stopRecog = (__calls.stopRecog||0) + 1; }
function stopSpeak(){ __calls.stopSpeak = (__calls.stopSpeak||0) + 1; }
function langInfo(c){ return { speak: (c === 'en') ? 'en-US' : ((c === 'th') ? 'th-TH' : 'ko-KR') }; }
function langDisplayName(c){ return ({ko:'Korean', en:'English', th:'Thai'})[c] || 'Korean'; }
function plainForDisplay(t){
  var s = String(t == null ? '' : t);
  s = s.replace(/\[\s*MAP\s*:[^\]\n]*\]/gi, '');
  s = s.replace(/\*\*([^*\n]+)\*\*/g, '$1');
  s = s.replace(/[*#`~>]+/g, '');
  return s.replace(/^\s+|\s+$/g, '');
}
function aiExtractMapTag(t){
  var out = { text:String(t == null ? '' : t), query:'' };
  var m = /\[\s*MAP\s*:\s*([^\]\n]*)\]/gi.exec(out.text);
  if(m) out.query = m[1].trim();
  out.text = out.text.replace(/\[\s*MAP\s*:[^\]\n]*\]/gi, '');
  return out;
}
function aiErrorText(e){ return String((e && (e.message || e.apiMessage)) || e || ''); }
var __locked = false;
function aiLocked(){ return __locked; }
// AI 요청은 동기 thenable 로 흉내 (퀵JS Promise 잡큐 없이 흐름을 그대로 본다)
var __pending = null;
function callAiProvider(prompt, img, opts){
  __calls.aiCount++; __calls.prompt = prompt; __calls.opts = opts || {};
  var o = {};
  o.then = function(okFn, errFn){ o._ok = okFn; o._err = errFn; return o; };
  if(!Object.prototype.hasOwnProperty.call(o, 'catch')){ o['catch'] = function(f){ o._err = f; return o; }; }
  __pending = o;
  return o;
}
function speakText(text, code, onDone){
  __calls.speak.push({ text:text, code:code });
  if(onDone) onDone();
}
var __timers = [];
function setTimeout(fn, ms){ __timers.push({ fn:fn, ms:ms }); return __timers.length; }
function clearTimeout(id){ /* 테스트에서는 무시 */ }
function runTimers(){
  var list = __timers.slice(); __timers = [];
  for(var i = 0; i < list.length; i++){ try{ list[i].fn(); }catch(e){} }
  return list.length;
}
__els['aiVoiceModal'] = __mk('aiVoiceModal');
__els['aiVoiceStat'] = __mk('aiVoiceStat');
__els['aiVoiceMic'] = __mk('aiVoiceMic');
__els['aiVoiceLog'] = __mk('aiVoiceLog');
__els['aiVoiceHint'] = __mk('aiVoiceHint');
__els['aiVoiceTitle'] = __mk('aiVoiceTitle');
__els['aiVoicePauseBtn'] = __mk('aiVoicePauseBtn');
__els['aiVoiceCloseBtn2'] = __mk('aiVoiceCloseBtn2');
__els['aiLangSel'] = __mk('aiLangSel'); __els['aiLangSel'].value = 'ko';
"""

VOICE_TEST = r"""
var R = {};
// ① 프롬프트 — 말로 읽을 답이라 1~3문장 구어체·기호 금지·최근 대화
var p1 = aiVoicePrompt('오늘 날씨 어때?', [{role:'user', text:'안녕'}, {role:'ai', text:'안녕하세요'}], 'Korean');
R.p_short = p1.indexOf('1 to 3 short') >= 0;
R.p_plain = p1.indexOf('Never use markdown') >= 0 && p1.indexOf('emoji') >= 0;
R.p_lang = p1.indexOf('Korean') >= 0;
R.p_hist = p1.indexOf('User: 안녕') >= 0 && p1.indexOf('AI: 안녕하세요') >= 0;
R.p_said = p1.indexOf('just now: 오늘 날씨 어때?') >= 0;
R.p_spoken = p1.indexOf('spoken') >= 0;
// ② 최근 6턴만 — 10개를 주면 뒤에서 6개
var many = [];
for(var i = 1; i <= 10; i++) many.push({ role: (i % 2) ? 'user' : 'ai', text: 'm' + i });
R.trim6 = aiVoiceTrim(many, 6).length === 6 && aiVoiceTrim(many, 6)[5].text === 'm10';
R.trim_def = aiVoiceTrim(many).length === AI_VOICE_MAX_TURNS;
var p2 = aiVoicePrompt('지금', many, 'Korean');
R.p_trim = p2.indexOf('m1\n') < 0 && p2.indexOf('m4\n') < 0 && p2.indexOf('m5') >= 0 && p2.indexOf('m10') >= 0;
R.turns6 = AI_VOICE_MAX_TURNS === 6;
// ③ 잠긴 웹 무료판이면 안 시작
__locked = true;
openAiVoiceModal();
R.lock_state = aiVoiceState === 'locked';
R.lock_inactive = aiVoiceActive === false && aiVoicePaused === true;
R.lock_visible = __els['aiVoiceModal'].hidden === false;
R.lock_nostart = __timers.length === 0;
R.lock_noai = __calls.aiCount === 0;
// ④ 열기 — 번역 듣기를 먼저 정리하고 바로 듣기를 건다
__locked = false;
dialogOn = true; dialogBtn = { click: function(){ dialogOn = true; } };
openAiVoiceModal();
R.open_active = aiVoiceActive === true && aiVoicePaused === false;
R.open_stoprecog = __calls.stopRecog >= 1;
R.open_dialog_off = dialogOn === false;
R.open_visible = __els['aiVoiceModal'].hidden === false;
R.open_timer = __timers.length >= 1;
var srStart0 = __calls.srStarts || 0;
runTimers();                                   // 바로 듣기 시작
R.listen_started = (__calls.srStarts || 0) === srStart0 + 1;
R.listen_state = aiVoiceState === 'listening';
R.listen_lang = !!__lastSR && __lastSR.lang === 'ko-KR' && __lastSR.continuous === false;
// ⑤ 들은 말 → AI 답 → 읽기 → 다시 듣기 (진짜 onresult 로 흘려 본다)
var sr1 = __lastSR;
sr1.onresult({ resultIndex:0, results:[ { isFinal:false, 0:{ transcript:'근처' }, length:1 } ] });
R.interim_hint = __els['aiVoiceHint'].textContent.indexOf('근처') >= 0;
R.interim_noai = __calls.aiCount === 0;
sr1.onresult({ resultIndex:0, results:[ { isFinal:true, 0:{ transcript:'  근처   맛집 알려줘 ' }, length:1 } ] });
R.flow_busy = aiVoiceBusy === true;
R.flow_thinking = aiVoiceState === 'thinking';
R.flow_user = aiVoiceHistory.length === 1 && aiVoiceHistory[0].text === '근처 맛집 알려줘';
R.flow_prompt = __calls.prompt.indexOf('just now: 근처 맛집 알려줘') >= 0;
R.flow_tokens = __calls.opts && __calls.opts.maxTokens === AI_VOICE_MAX_TOKENS;
R.flow_abort = (__calls.srAborts || 0) >= 1;
R.no_translate_call = !__calls.translate && !__calls.dialogCommit && !__calls.askAi;
// 답이 오면 기호를 걷어내고 읽어 준다
__pending._ok('**좋아요!** [MAP: 대구 국밥] 근처에 국밥집이 많아요. 하나 골라 볼까요?');
R.flow_busy_off = aiVoiceBusy === false;
R.flow_ai_turn = aiVoiceHistory[aiVoiceHistory.length - 1].role === 'ai';
R.flow_clean = aiVoiceHistory[aiVoiceHistory.length - 1].text.indexOf('**') < 0
               && aiVoiceHistory[aiVoiceHistory.length - 1].text.indexOf('[MAP') < 0;
R.flow_spoken = __calls.speak.length === 1 && __calls.speak[0].text.indexOf('**') < 0;
R.flow_speak_lang = __calls.speak[0].code === 'ko';
R.flow_relisten = __timers.length >= 1;      // 다 읽었으면 다시 듣기
R.relisten_delay = __timers.length >= 1 && __timers[__timers.length - 1].ms >= 500;   // 바로 다시 켜지 않는다 (메아리 방지)
var srStart1 = __calls.srStarts || 0;
runTimers();                                   // 읽고 나서 다시 듣기
R.flow_loop = (__calls.srStarts || 0) === srStart1 + 1 && aiVoiceState === 'listening';
// 읽어 준 내 목소리가 마이크로 되돌아오면 AI 를 다시 부르지 않는다
var aiCountEcho = __calls.aiCount;
R.echo_ignored = aiVoiceHandleUserSpeech(aiVoiceHistory[aiVoiceHistory.length - 1].text) === false
                 && __calls.aiCount === aiCountEcho;
// ⑥ 번역 파이프라인으로는 절대 가지 않는다
R.no_translate = (VOICEBLOCK.indexOf('translate(') < 0) && (VOICEBLOCK.indexOf('dialogCommit') < 0)
                 && (VOICEBLOCK.indexOf('askAi(') < 0);
// ⑦ 일시정지 — 인식·읽기를 멈추고 답도 더 안 보낸다
var spokeBefore = __calls.speak.length;
aiVoiceTogglePause();
R.pause_state = aiVoiceState === 'paused' && aiVoicePaused === true;
R.pause_stop = __calls.stopSpeak >= 1;
R.pause_noai = aiVoiceHandleUserSpeech('또 말 걸기') === false && __calls.aiCount === 1;
R.pause_label = (__els['aiVoicePauseBtn'].textContent === '▶' || __els['aiVoicePauseBtn'].title === AI_VOICE_I18N.ko.resume);
aiVoiceTogglePause();
R.resume_active = aiVoiceActive === true && aiVoicePaused === false;
// ⑧ 닫기 — 인식·읽기를 멈추고 aiVoiceActive=false, 원래 자동모드 복구
closeAiVoiceModal();
R.close_inactive = aiVoiceActive === false;
R.close_hidden = __els['aiVoiceModal'].hidden === true;
R.close_stop = __calls.stopSpeak >= 2;
R.close_dialog = dialogOn === true;
// 닫힌 뒤에 늦게 온 답은 버린다
var turns = aiVoiceHistory.length;
openAiVoiceModal(); closeAiVoiceModal();
__locked = false;
R.late_open = aiVoiceActive === false;
R.state_after_close = aiVoiceState === 'idle';
// ⑨ 음성인식이 없는 기기
__els['aiVoiceModal'].hidden = false;
var __srSave = window.SpeechRecognition;
window.SpeechRecognition = null; window.webkitSpeechRecognition = null;
aiVoiceActive = true; aiVoicePaused = false;
var started = aiVoiceStartListen();
window.SpeechRecognition = __srSave; window.webkitSpeechRecognition = __srSave;
R.nomike = started === false && aiVoiceState === 'nomike';
// ⑩ 실패하면 한 번 멈춘다
__els['aiVoiceModal'].hidden = false;
aiVoiceActive = true; aiVoicePaused = false; aiVoiceBusy = false;
aiVoiceHandleUserSpeech('실패 테스트');
__pending._err(new Error('network down'));
R.fail_state = aiVoiceState === 'error' && aiVoicePaused === true && aiVoiceBusy === false;
JSON.stringify(R);
"""

ctx2 = quickjs.Context()
ctx2.eval(VOICE_PRE)
ctx2.eval(VOICE)
ctx2.eval('var VOICEBLOCK = %s;' % json.dumps(VOICE))
try:
    voice_got = json.loads(ctx2.eval(VOICE_TEST))
except Exception as e:      # noqa: BLE001
    voice_got = {}
    print('  (voice eval 실패: %s)' % e)


def vok(name, key, detail=''):
    check(name, bool(voice_got.get(key)), detail)


vok('prompt_1to3', 'p_short', '1~3문장')
vok('prompt_plain', 'p_plain', '마크다운·이모지 금지 지시')
vok('prompt_lang', 'p_lang', '답 언어 이름')
vok('prompt_history', 'p_hist', '최근 대화 맥락')
vok('prompt_said', 'p_said')
vok('prompt_spoken', 'p_spoken', '구어체 지시')
vok('prompt_6turns', 'p_trim', '프롬프트에는 최근 6턴만')
vok('trim_6', 'trim6', '뒤에서 6개')
vok('trim_default', 'trim_def', '기본 6턴')
vok('turns_const', 'turns6', 'AI_VOICE_MAX_TURNS = 6')
vok('lock_state', 'lock_state', '잠금 안내만 표시')
vok('lock_inactive', 'lock_inactive', '잠겨 있으면 듣기 시작 안 함')
vok('lock_visible', 'lock_visible')
vok('lock_nostart', 'lock_nostart', '타이머도 안 건다')
vok('lock_noai', 'lock_noai')
vok('open_active', 'open_active', '열면 바로 듣기 상태')
vok('open_stoprecog', 'open_stoprecog', '번역 듣기를 먼저 정리')
vok('open_dialog_off', 'open_dialog_off')
vok('open_visible', 'open_visible')
vok('open_timer', 'open_timer', '바로 듣기 예약')
vok('flow_busy', 'flow_busy')
vok('flow_thinking', 'flow_thinking', '생각 중 표시')
vok('flow_user', 'flow_user', '들은 말이 대화에 남는다')
vok('flow_prompt', 'flow_prompt', '들은 말이 프롬프트로')
vok('flow_tokens', 'flow_tokens', '답 길이 상한 400')
vok('flow_busy_off', 'flow_busy_off')
vok('flow_ai_turn', 'flow_ai_turn')
vok('flow_clean', 'flow_clean', '별표·[MAP] 기호 제거')
vok('flow_spoken', 'flow_spoken', 'TTS 로 읽는다')
vok('flow_speak_lang', 'flow_speak_lang', '같은 언어로 읽기')
vok('flow_relisten', 'flow_relisten', '읽고 나면 다시 듣기')
vok('no_translate', 'no_translate', 'translate·dialogCommit·askAi 로 안 간다')
vok('pause_state', 'pause_state')
vok('pause_stop', 'pause_stop', '일시정지 = 읽기 즉시 멈춤')
vok('pause_noai', 'pause_noai', '일시정지 중에는 AI 요청 안 함')
vok('pause_label', 'pause_label', '▶️ 계속 버튼 문구')
vok('resume_active', 'resume_active')
vok('close_inactive', 'close_inactive', 'aiVoiceActive=false 복원')
vok('close_hidden', 'close_hidden')
vok('close_stop', 'close_stop', '닫으면 TTS 즉시 정지')
vok('close_dialog', 'close_dialog', '원래 자동모드 복구')
vok('late_open', 'late_open')
vok('state_after_close', 'state_after_close')
vok('nomike', 'nomike', '음성인식 없는 기기 안내')
vok('listen_started', 'listen_started', '열면 바로 듣기 시작')
vok('listen_state', 'listen_state', '듣는 중 표시')
vok('listen_lang', 'listen_lang', '듣는 언어·한 문장씩')
vok('interim_hint', 'interim_hint', '듣는 중인 말을 보여 준다')
vok('interim_noai', 'interim_noai', '중간 결과로는 AI 를 부르지 않는다')
vok('flow_abort', 'flow_abort', '문장이 끝나면 듣기를 끊는다')
vok('no_translate_call', 'no_translate_call', '번역·대화 확정 호출 없음')
vok('flow_loop', 'flow_loop', '읽고 나서 다시 듣기까지 이어진다')
vok('relisten_delay', 'relisten_delay', '읽은 뒤 0.5초 이상 쉼 (메아리 방지)')
vok('echo_ignored', 'echo_ignored', '내 목소리 메아리는 무시')
vok('fail_stop', 'fail_state', '실패하면 한 번 멈추고 안내')

# =====================================================================
# ③ HTML · 파일 · 버전
# =====================================================================
for el_id in ['aiVoiceModal', 'aiVoiceMic', 'aiVoiceMicIcon', 'aiVoicePauseBtn', 'aiVoiceCloseBtn', 'aiVoiceTitle']:
    check('html_' + el_id, ('id="%s"' % el_id) in html, '#%s' % el_id)
check('html_v265_simplified', all(('id="%s"' % x) not in html for x in ['aiVoiceStat', 'aiVoiceLog', 'aiVoiceHint', 'aiVoiceCloseBtn2']),
      'v265: 위·아래 안내문/버튼 줄 제거 · 가운데 큰 마이크 아이콘만')
check('html_hidden_default', re.search(r'<div class="promodal" id="aiVoiceModal" hidden>', html) is not None,
      '처음에는 닫혀 있다')
check('html_pause_label', 'id="aiVoicePauseBtn" aria-label="⏸️ 일시정지"' in html and '✕ 닫기' in html, 'v265: ⏸ 버튼은 아이콘 안 (aria-label ⏸️ 일시정지)')
check('html_pause_toggle', "id=\"aiVoicePauseBtn\"" in html and "aiVoicePauseBtn').addEventListener" in html,
      '일시정지/계속 버튼 배선')
check('css_mic', '.aivoicemic' in html and '@keyframes aivpulse' in html, '가운데 🎙️ 원형 표시')
check('css_bubble', '.aivb.me' in html and '.aivb.ai' in html, '말풍선')
check('voice_block', '/* ==== /v130 ai-voice-chat ==== */' in html, '음성 대화 블록 경계')
check('swipe_block', '/* ==== /v130 swipe gesture ==== */' in html, '스와이프 블록 경계')

# esprima — 세 번째 <script> 전체 문법
blocks = re.findall(r'<script>(.*?)</script>', html, re.S)
syntax_ok = True
for i, b in enumerate(blocks):
    try:
        esprima.parseScript(b)
    except Exception as e:      # noqa: BLE001
        syntax_ok = False
        print('    문법 오류 script#%d: %s' % (i, e))
check('esprima', syntax_ok, 'script %d개' % len(blocks))

gradle = open(GRADLE, encoding='utf-8').read() if os.path.exists(GRADLE) else ''
check('ver_code', 'versionCode = 270' in gradle, 'versionCode 271')
check('ver_name', 'versionName = "1.0.71"' in gradle, 'versionName 1.0.71')

if os.path.exists(ASSETS):
    h1 = hashlib.sha256(open(path, 'rb').read()).hexdigest()
    h2 = hashlib.sha256(open(ASSETS, 'rb').read()).hexdigest()
    check('assets_same', h1 == h2, h1[:16])
else:
    check('assets_same', False, 'assets/index.html 없음')

print()
if fails:
    print('FAILED %d / %d' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('PASS %d checks' % checks[0])
