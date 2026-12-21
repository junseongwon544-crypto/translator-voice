# -*- coding: utf-8 -*-
"""v177 검사 — ① 자동 대화 모드 5초 비프음·5분 자동 종료·화면 이탈/복귀
                  ② 누르고 말하기 손 떼면 무조건 꺼짐(짧은 탭 레이스 차단)
                  ③ 스피커 TTS 에코(마이크가 읽은 소리를 다시 먹던 문제) 차단

준 요청(2026-12-17)
  ① "자동대화모드가 약 5초 간격으로 음성 인식이 꺼졌다 켜졌다 하면서 비프음/소리가 계속 반복해서 나요"
     · 앱(구글 인식기)이 이어 듣기에서 무음 5초마다 스스로 다시 걸리며 내는 '띠' 소리
     · 고침 = 앱이 인식기를 걸기 직전 소리 스트림을 잠깐(700ms) 0 으로 내렸다 되돌린다
       (AND.setAutoQuiet → MainActivity.quietRecognizerBeep, 읽는 중에는 건드리지 않는다)
  ② "켜 놓고 5분 동안 말이 없으면 자동으로 꺼지게" — 300,000ms, 실제 발화·조작으로만 되돌린다
  ③ "여행비서·모달·지도·설정·낙서장·다른 앱으로 가면 멈추고, 번역기로 돌아오면 다시 켜지게
      (직접 껐거나 5분 타임아웃이면 다시 켜지지 않는다)"
  ④ "누르고 말하기를 짧게 탭만 해도 듣기가 켜진 채로 남아요" — 손을 떼면 무조건 즉시 꺼짐.
     120ms 뒤 도착하는 늦은 시작 콜백은 pttHeld 로 막고, 아직 시작 전인 인식기는 그 자리에서 abort
  ⑤ "아직 마이크가 소리를 먹나봐 두 번 얘기해" — 읽는 동안 마이크 잠금 · 읽은 뒤 700ms(이어폰 1.1초)
     잔향 대기 · 같은 문장은 에코로 버리기(2중 안전장치). 앱에서도 읽는 동안 인식기를 닫는다.

  python3 tests/v177_auto_ptt_fix.py [index.html 경로]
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
GRADLE = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
KT = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                       'translatorvoice', 'MainActivity.kt'), encoding='utf-8').read()

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-38s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-38s %s' % (name, detail))


def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        return ''
    j = src.find('{', i)
    depth, k, in_str = 0, j, None
    while k < len(src):
        c = src[k]
        if in_str:
            if c == '\\':
                k += 2
                continue
            if c == in_str:
                in_str = None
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


def block(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i)
    if j < 0:
        return ''
    return src[i:j + len(b)]


CORE = '/* ==== v177 auto-ptt-echo'
END_MARK = '/* ==== /v177 auto-ptt-echo ==== */'
V177_START = html.find(CORE)
V177_END = html.find(END_MARK, V177_START)
V177_BLOCK = html[V177_START:V177_END + len(END_MARK)] if V177_START >= 0 and V177_END > V177_START else ''
CLEAN = block('/* ==== v118 speech-clean helpers', '/* ==== /v118 speech-clean helpers ==== */')
# v183: 손으로 읽기를 끊은 뒤 마이크를 다시 여는 시간 — 250 → 650ms. 시험은 이 값을 그대로 따라간다.
_m = re.search(r'var V177_STOP_GAP_MS = (\d+);', V177_BLOCK)
STOP_GAP = int(_m.group(1)) if _m else 0

STARTLISTEN = func_src(html, 'startListen')
STOPLISTEN = func_src(html, 'stopListen')
HOLDSTART = func_src(html, 'holdStart')
HOLDFORGET = func_src(html, 'holdForget')
HOLDEND = func_src(html, 'holdEnd')
DIALOGSTART = func_src(html, 'dialogStart')
DIALOGHANDLE = func_src(html, 'dialogHandle')
FIN = func_src(html, 'finishListenTranslation')
SPEAKTEXT = func_src(html, 'speakText')
STOPDIALOG = func_src(html, 'stopDialog')

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
DICT_PART = block('var V160_T = {', "  };\n  var V160_LANGS", html, html.find('var V160_T = {'))
NEW_KEYS = ['v177IdleOff', 'v177AutoBack']


def langs_of(key):
    m = re.search(r'\n    %s:\{([^\n]*)\}' % key, DICT_PART)
    if not m:
        return {}
    out = {}
    for L in LANGS:
        mm = re.search(r'(?:^|, )%s:(.*?)(?=, (?:%s):|$)' % (L, '|'.join(LANGS)), m.group(1))
        out[L] = mm.group(1).strip().strip("'") if mm else ''
    return out


print('v177 검사 —', path)

# ======================================================================
# ① 상수 · 블록
# ======================================================================
print('\n[① v177 블록 · 상수]')
check('block', V177_START > 0 and V177_END > V177_START, '%d자' % len(V177_BLOCK))
check('idle_5min', 'var V177_IDLE_MS = 300000;' in V177_BLOCK, '5분 = 300,000ms')
check('echo_gap', 'var V177_ECHO_GAP_MS = 1000;' in V177_BLOCK
      and 'var V177_ECHO_GAP_BT_MS = 1300;' in V177_BLOCK, 'v180: 읽은 뒤 1000ms · 이어폰 1.3초')
check('echo_window', 'var V177_ECHO_WINDOW_MS = 8000;' in V177_BLOCK, '읽은 문장 8초 기억')
check('state_fn', 'function v177AwayNow()' in V177_BLOCK and 'function v177IdleDue(now)' in V177_BLOCK
      and 'function v177PttHeld(w)' in V177_BLOCK, '핵심 판단 함수')
check('expose', 'window.jb177 = {' in V177_BLOCK, '시험용 다리 window.jb177')
check('away_ids', "var V177_AWAY_IDS = ['langPanel'];" in V177_BLOCK, 'body 밖 덮개(언어 패널)도 본다')
check('wake_auto', 'function v177WakeAuto()' in V177_BLOCK and 'v177WakeAuto()' in V177_BLOCK,
      '읽기로 마이크가 닫혀도 저절로 다시 듣는다')

# ======================================================================
# ② 호출 자리 — 듣기를 여는 모든 길
# ======================================================================
print('\n[② 호출 자리]')
check('start_gate', 'v177MicGateAction(w, isLocked, keepText)' in STARTLISTEN,
      'startListen 맨 앞에서 손 떼기·읽기·잔향을 본다')
check('start_gate_order', STARTLISTEN.index('v177MicGateAction') < STARTLISTEN.index('stopRecog();'),
      '인식기를 끊기 전에 먼저 판단')
check('stop_pending_abort', 'v177AbortPendingStart(recog, which)' in STOPLISTEN,
      '시작 전(이어폰 링크 대기) 인식기도 그 자리에서 닫는다')
check('hold_arm', 'v177PttArm(w)' in HOLDSTART, '누른 순간 표시')
check('hold_delayed_guard', 'v177PttHeld(w)' in HOLDSTART and 'startListen(w, false, false);' in HOLDSTART,
      '120ms 늦은 시작은 손이 붙어 있을 때만')
check('forget_clears', 'v177PttClear()' in HOLDFORGET and 'clearTimeout(holdTimer)' in HOLDFORGET
      and 'v177CancelDefer()' in HOLDFORGET, '손을 떼면 예약된 시작을 모두 버린다')
check('dialog_gate', 'v177DialogGate(keepText)' in DIALOGSTART, '자동 대화도 읽는 중·잔향이면 미룬다')
check('dialog_gate_order', DIALOGSTART.index('v177DialogGate') < DIALOGSTART.index('if(listening || speaking) return;'),
      '말없이 return 하기 전에 미룬다')
check('dialog_echo', 'v177IsEcho(q)' in DIALOGHANDLE, '자동 대화 에코 차단')
check('dialog_touch', "v177Touch('speech')" in DIALOGHANDLE, '실제 발화만 5분 타이머를 되돌린다')
check('fin_echo', 'v177IsEcho(v177q)' in FIN, '켜놓기·누르고 말하기도 에코 차단')
check('speak_note', 'v177NoteSpeakStart(text)' in SPEAKTEXT and 'v177NoteSpeakEnd()' in SPEAKTEXT,
      '읽기 시작·끝을 기록 (모든 읽기)')
check('native_bridge', 'Native.setAutoQuiet = function(on){' in html, 'AND.setAutoQuiet 다리')
check('quiet_sync', 'AND.setAutoQuiet(want)' in V177_BLOCK and 'function v177SyncQuiet()' in V177_BLOCK,
      '자동 대화 모드일 때만 앱에 알린다')

# ======================================================================
# ③ 5분 · 화면 이탈/복귀 로직 (빠른 실행)
# ======================================================================
print('\n[③ 실행 검사 (quickjs)]')
HARNESS = r'''
/* ---------- 가짜 시계 · 타이머 ---------- */
var __now = 0, __seq = 1, timers = [], intervals = [];
Date.now = function(){ return __now; };
function setTimeout(fn, ms){
  var id = __seq++;
  timers.push({ id:id, fn:fn, ms:(ms === undefined ? 0 : ms), due:__now + (ms === undefined ? 0 : ms) });
  return id;
}
function clearTimeout(id){
  for(var i = timers.length - 1; i >= 0; i--){ if(timers[i].id === id) timers.splice(i, 1); }
}
function setInterval(fn, ms){ var id = __seq++; intervals.push({ id:id, fn:fn, ms:ms }); return id; }
function advance(ms){
  var target = __now + ms;
  for(;;){
    var best = -1;
    for(var i = 0; i < timers.length; i++){
      if(timers[i].due <= target && (best < 0 || timers[i].due < timers[best].due)) best = i;
    }
    if(best < 0) break;
    var job = timers.splice(best, 1)[0];
    __now = job.due;
    job.fn();
  }
  __now = target;
  return __now;
}
function tick(){ for(var i = 0; i < intervals.length; i++) intervals[i].fn(); }
function pendingDelays(){ var a = []; for(var i = 0; i < timers.length; i++) a.push(timers[i].ms); return a; }
function pendingCount(){ return timers.length; }

/* ---------- 가짜 DOM ---------- */
var __docH = {};
var document = {
  hidden: false,
  body: { children: [] },
  addEventListener: function(ev, fn){ (__docH[ev] = __docH[ev] || []).push(fn); },
  querySelector: function(){ return null; }
};
var window = { addEventListener: function(){} };
function addOverlay(id){ var el = { id:id, hidden:true }; document.body.children.push(el); return el; }
var __modals = {};
['aiModal','setModal','padModal','bigShowModal','mapDrawer','langPanel','noticeModal'].forEach(function(id){ __modals[id] = addOverlay(id); });
function fireDoc(ev, e){ var l = (__docH[ev] || []).slice(); for(var i = 0; i < l.length; i++) l[i](e || {}); }

/* ---------- 바깥 상태 (index.html 의 같은 이름들) ---------- */
var toasts = [];
function toast(m){ toasts.push(String(m)); return true; }
function fakeBtn(){
  var b = { _h: {}, addEventListener: function(ev, fn){ (b._h[ev] = b._h[ev] || []).push(fn); } };
  b.click = function(){ var h = (b._h.click || []).slice(); for(var i = 0; i < h.length; i++) h[i]({ target: null }); };
  return b;
}
var dialogOn = false, dialogBtn = fakeBtn(), SR = function(){};
var jbRequirePro = function(){ return true; };
var stopDialogCount = 0, dialogStarts = [], listenCalls = [], quietSent = [];
var speaking = false, jbSpeakBusy = 0;
function jbSpeakOn(){ return jbSpeakBusy > 0 || speaking; }
var stopSpeakCount = 0;
function stopSpeak(){ stopSpeakCount++; speaking = false; jbSpeakBusy = 0; }
function stopDialog(){ stopDialogCount++; dialogOn = false; }
function dialogStart(keep){ dialogStarts.push(!!keep); }
function dialogLabel(){}
function getDialogPair(){ return ['ko', 'en']; }
var listenLang = 'ko', srNotAllowedRetry = 0, dialogFinalizing = false, gatherTxt = '', interimBuf = '';
function clearDialogSilence(){}
function stateOf(){}
function startListen(w, lock, keep){ listenCalls.push([w, !!lock, !!keep]); }
var lockedListen = false, which = null, heard = false, listening = false;
var holdActive = false, pointerHolding = false, holdWhich = null;
var __bt = false;
var AND = {
  sr: true,
  isBluetoothEnabled: function(){ return __bt; },
  setAutoQuiet: function(v){ quietSent.push(!!v); }
};
'''

BODY = r'''
var J = window.jb177;
var r = {};
function t(k, v){ r[k] = v; }
/* 시계는 거꾸로 가지 않는다 (읽은 시각·잔향 대기는 절대 시각으로 비교한다) — 타이머만 비운다 */
function resetClock(){ timers.length = 0; }
function resetAll(){
  resetClock(); toasts.length = 0; stopDialogCount = 0; dialogStarts.length = 0; listenCalls.length = 0;
  quietSent.length = 0; stopSpeakCount = 0; speaking = false; jbSpeakBusy = 0;
  dialogOn = false; lockedListen = false; which = null; heard = false; listening = false;
  holdActive = false; pointerHolding = false; holdWhich = null; __bt = false;
  document.hidden = false;
  for(var k in __modals){ if(__modals.hasOwnProperty(k)) __modals[k].hidden = true; }
  J.pttClear(); J.cancelDefer();
}

/* ---------- ⑤ 읽기 잠금 · 잔향 ---------- */
resetAll();
t('tts_off_blocked', J.blocked());
J.noteSpeakStart('The translator is strange');
speaking = true;
t('tts_on_blocked', J.blocked());
t('tts_on_moving', J.stopSpeakForListen());       /* 손으로 마이크를 누르면 읽기를 끊는다 */
t('tts_stop_gap', J.leftMs());                    /* 남은 잔향 = V177_STOP_GAP_MS (v183: 650ms) */
t('tts_stop_after', J.blocked());
advance(STOP_MS + 10);
t('tts_stop_free', J.blocked());
J.noteSpeakEnd();
t('end_gap_left', J.leftMs());                    /* 1000ms */
t('end_blocked', J.blocked());
advance(1000);
t('end_free', J.blocked());
__bt = true;
J.noteSpeakEnd();
t('bt_gap_left', J.leftMs());                     /* 이어폰 = 1300ms */
advance(800);
t('bt_still_blocked', J.blocked());
advance(600);
t('bt_free', J.blocked());
__bt = false;

/* ---------- ⑤ 에코 판별 ---------- */
resetAll();
J.noteSpeakStart('The translator is strange');
J.noteSpeakEnd();
t('echo_same', J.isEcho('The translator is strange'));
t('echo_case', J.isEcho('the translator is strange.'));
t('echo_other', J.isEcho('Where is the station'));
t('echo_empty', J.isEcho(''));
t('echo_short', J.isEcho('네'));
t('echo_inside', J.isEcho('translator is strange'));
advance(9000);
t('echo_late', J.isEcho('The translator is strange'));

/* ---------- ④ 누르고 말하기 레이스 ---------- */
resetAll();
J.pttArm('src');
/* 손을 떼지 않은 채(holdActive=false) 120ms 뒤 늦은 시작이 왔다 */
t('ptt_late_gate', J.micGate('src', false, false));   /* true = 시작하지 않는다 */
t('ptt_no_listen', listenCalls.length);
resetAll();
holdActive = true; pointerHolding = true; holdWhich = 'src';
J.pttArm('src');
t('ptt_claim_held_true', J.pttClaim('src'));
t('ptt_gate_ok', J.micGate('src', false, false));  /* false = 막지 않았다 → 그대로 듣는다 */
t('ptt_listen_proceeds', listenCalls.length === 0);  /* 막지 않았으니 startListen 이 이어서 진행 */
resetAll();
J.pttArm('src');
pointerHolding = false; holdActive = false;
t('ptt_claim_released', J.pttClaim('src'));
t('ptt_state_cleared', J.state().ptt);
/* 떼고 나서 다른 쪽 시작은 막지 않는다 */
resetAll();
J.pttArm('tgt');
holdActive = false; pointerHolding = false; holdWhich = null;
t('ptt_late_blocked', J.micGate('tgt', false, false));
t('ptt_other_side_ok', J.micGate('src', false, false));

/* ---------- ⑤ 듣기 시작 미루기 (읽는 중) ---------- */
resetAll();
lockedListen = true;          /* 🔒 켜놓기로 듣는 중이었다 */
speaking = true;
t('defer_gate_blocked', J.micGate('src', true, false));
t('defer_scheduled', pendingCount() > 0);
t('defer_no_listen_yet', listenCalls.length);
speaking = false; jbSpeakBusy = 0;
J.noteSpeakEnd();
advance(1100);                 /* v194: 잔향 대기 650 → 900ms (읽던 중 손누름) */
t('defer_listen_done', listenCalls.length);

/* ---------- ② 5분 무사용 ---------- */
resetAll();
dialogOn = true;
J.touch('on');
advance(299000);
tick();
t('idle_299_keep', dialogOn);
advance(1000);
tick();
t('idle_300_off', dialogOn === false);
t('idle_toast', toasts[toasts.length - 1] || '');
t('idle_stop_called', stopDialogCount);
/* 조작이 있으면 다시 5분 */
resetAll();
dialogOn = true;
J.touch('on');
advance(280000);
tick();
J.touch('press');
advance(60000);
tick();
t('idle_touch_resets', dialogOn);

/* ---------- ③ 화면 이탈 → 복귀 ---------- */
resetAll();
dialogOn = true;
J.touch('on');
__modals.aiModal.hidden = false;             /* 여행비서 */
t('away_step1', J.awayStep());
t('away_stopped', dialogOn === false && stopDialogCount === 1);
t('away_remembers', J.state().resume);
tick();
t('away_quiet_off', quietSent[quietSent.length - 1]);
__modals.aiModal.hidden = true;              /* 돌아왔다 */
t('back_step', J.awayStep());
t('back_dialog_on', dialogOn);
advance(200);                                 /* dialogStart 는 150ms 뒤에 걸린다 */
t('back_starts', dialogStarts.length);
t('back_toast', toasts[toasts.length - 1] || '');
t('back_quiet_on', quietSent[quietSent.length - 1]);

/* 직접 끈 뒤에는 돌아와도 다시 켜지 않는다 */
resetAll();
dialogOn = true;
J.touch('on');
__modals.setModal.hidden = false;
J.awayStep();
__modals.setModal.hidden = true;
/* 사용자가 직접 껐다 == dialogBtn 클릭 리스너가 v177Resume 을 지운다 */
var rel = (window.jb177 && window.jb177.state) ? null : null;
J.stopAuto('user-off', false);
J.awayStep();
t('manual_off_no_resume', dialogOn === false && J.state().resume === false);

/* 5분 타임아웃으로 꺼진 뒤에도 다시 켜지지 않는다 */
resetAll();
dialogOn = true;
J.touch('on');
advance(300000);
tick();
t('timeout_off', dialogOn === false);
t('timeout_no_resume', J.state().resume === false);

/* 읽기(에코 차단)로 마이크가 닫힌 뒤 자동 대화가 조용히 멈추지 않는다 */
resetAll();
dialogOn = true;
J.touch('on');
advance(5000);
tick();
t('wake_scheduled', pendingCount() > 0 || dialogStarts.length > 0);
advance(250);
t('wake_started', dialogStarts.length);

/* 다른 앱(백그라운드)도 이탈로 본다 */
resetAll();
dialogOn = true;
J.touch('on');
document.hidden = true;
t('hidden_away', J.awayStep());
t('hidden_stopped', dialogOn === false);
document.hidden = false;
J.awayStep();
t('hidden_back', dialogOn);

/* 모달 id 가 hidden=false 인 것만 이탈 — id 규칙 */
resetAll();
dialogOn = true;
__modals.langPanel.hidden = false;
t('panel_away', J.awayNow());
__modals.langPanel.hidden = true;
t('panel_back', J.awayNow() === false);

JSON.stringify(r);
'''

JS = HARNESS + '\n' + CLEAN + '\n' + V177_BLOCK + '\n' + ('var STOP_MS = %d;\n' % STOP_GAP) + BODY
res = json.loads(quickjs.Context().eval(JS))

check('run_tts_off', res['tts_off_blocked'] is False, '읽지 않을 때는 마이크 가능')
check('run_tts_on', res['tts_on_blocked'] is True, '읽는 동안 마이크 잠금')
check('run_tts_stop', res['tts_on_moving'] is True and res['tts_stop_gap'] == STOP_GAP,
      '손으로 누르면 읽기를 끊고 %dms 뒤 (남은 %s ms)' % (STOP_GAP, res['tts_stop_gap']))
check('run_tts_stop_free', res['tts_stop_after'] is True and res['tts_stop_free'] is False,
      '%dms 뒤에는 열린다' % STOP_GAP)
check('run_end_gap', res['end_gap_left'] == 1000 and res['end_blocked'] is True and res['end_free'] is False,
      '읽기 끝 → 1000ms 잔향')
check('run_bt_gap', res['bt_gap_left'] == 1300 and res['bt_still_blocked'] is True and res['bt_free'] is False,
      '이어폰 → 1.3초 잔향')
check('run_echo_same', res['echo_same'] is True and res['echo_case'] is True, '같은 문장은 에코')
check('run_echo_other', res['echo_other'] is False and res['echo_empty'] is False, '다른 말은 통과')
check('run_echo_short', res['echo_short'] is False, '"네" 같은 짧은 대답은 막지 않는다')
check('run_echo_inside', res['echo_inside'] is True, '읽은 문장 안에 들어 있어도 에코')
check('run_echo_late', res['echo_late'] is False, '8초가 지나면 진짜 말로 본다')
check('run_ptt_tap', res['ptt_late_gate'] is True, '짧은 탭 — 손을 뗐으면 시작하지 않는다')
check('run_ptt_no_listen', res['ptt_no_listen'] == 0, 'startListen 까지 가지 않는다')
check('run_ptt_held', res['ptt_claim_held_true'] is True and res['ptt_gate_ok'] is False,
      '누르고 있으면 그대로 듣는다')
check('run_ptt_release', res['ptt_claim_released'] is False and res['ptt_state_cleared'] is None,
      '떼면 표시도 지운다')
check('run_ptt_late', res['ptt_late_blocked'] is True and res['ptt_other_side_ok'] is False,
      '늦게 온 시작은 조용히 버린다')
check('run_defer', res['defer_gate_blocked'] is True and res['defer_scheduled'] is True
      and res['defer_no_listen_yet'] == 0, '읽는 중이면 듣기를 미룬다')
check('run_defer_done', res['defer_listen_done'] == 1, '잔향이 지나면 그때 시작한다')
check('run_idle_keep', res['idle_299_keep'] is True, '4분 59초에는 그대로')
check('run_idle_off', res['idle_300_off'] is True and res['idle_stop_called'] == 1, '5분에 자동 종료')
check('run_idle_toast', '5분' in (res['idle_toast'] or ''), res['idle_toast'])
check('run_idle_touch', res['idle_touch_resets'] is True, '조작하면 5분을 다시 센다')
check('run_away', res['away_step1'] == 'away' and res['away_stopped'] is True, '여행비서를 열면 멈춘다')
check('run_away_remember', res['away_remembers'] is True and res['away_quiet_off'] is False,
      '"켜져 있었음"을 기억하고 비프음 억제도 끈다')
check('run_back', res['back_step'] == 'back' and res['back_dialog_on'] is True and res['back_starts'] == 1,
      '돌아오면 다시 켠다')
check('run_back_toast', '다시 켰어요' in (res['back_toast'] or ''), res['back_toast'])
check('run_back_quiet', res['back_quiet_on'] is True, '비프음 억제도 다시 켠다')
check('run_manual_off', res['manual_off_no_resume'] is True, '직접 끄면 다시 켜지 않는다')
check('run_timeout', res['timeout_off'] is True and res['timeout_no_resume'] is True,
      '5분 타임아웃 뒤에도 다시 켜지 않는다')
check('run_wake', res['wake_scheduled'] is True and res['wake_started'] == 1,
      '읽기 뒤 마이크가 닫혀도 다시 듣게 한다')
check('run_hidden', res['hidden_away'] == 'away' and res['hidden_stopped'] is True
      and res['hidden_back'] is True, '다른 앱에 갔다 와도 같다')
check('run_panel', res['panel_away'] is True and res['panel_back'] is True,
      '서랍·패널 모달도 이탈로 본다')

# ======================================================================
# ④ 앱(MainActivity) 쪽
# ======================================================================
print('\n[④ MainActivity.kt]')
check('kt_bridge', '@JavascriptInterface\n        fun setAutoQuiet(on: Boolean)' in KT, 'setAutoQuiet 다리')
check('kt_quiet_fn', 'private fun quietRecognizerBeep()' in KT and 'private fun restoreBeepVolumes()' in KT,
      '소리 스트림 잠깐 0 → 되돌리기')
# v191: 비프음 억제는 **음량을 0 으로 내리지 않는다** (제보 "소리가 음소거됐다 켜졌다 반복이야").
#   quietRecognizerBeep() 은 이름만 남은 no-op 이고, 부르는 자리·되돌리기 다리는 그대로다.
check('kt_quiet_guard', 'private fun quietRecognizerBeep()' in KT
      and 'setStreamVolume' not in KT[KT.find('private fun quietRecognizerBeep()'):
                                       KT.find('private fun restoreBeepVolumes()')],
      'v191: 억제 함수가 음량을 건드리지 않는다 (no-op)')
check('kt_mute_window', 'const val BEEP_MUTE_MS = 700L' in KT and 'const val TTS_MIC_GAP_MS = 1000L' in KT,
      '700ms 억제 · 1000ms 재개 (v180)')
check('kt_mute_streams', 'val BEEP_STREAMS = intArrayOf(' in KT,
      'v186/v191: 스트림 목록은 남겨 두되 이제 쓰지 않는다')
check('kt_save_restore', 'private fun restoreBeerVolumes()' in KT or ('private fun restoreBeepVolumes()' in KT
      and 'am.setStreamVolume(s, v, 0)' in KT and 'beepMuted' in KT),
      '되돌리기 다리는 그대로 (v191: 내린 적이 없어 아무 일도 안 한다)')
check('kt_quiet_reuse', KT.count('quietRecognizerBeep()') >= 3,
      '인식기를 다시 거는 두 자리 모두 (%d회)' % KT.count('quietRecognizerBeep()'))
check('kt_quiet_onpause', block('override fun onPause()', 'super.onPause()', KT).count('restoreBeepVolumes()') == 1,
      '화면을 벗어나면 원래 음량으로')
check('kt_quiet_ondestroy', block('override fun onDestroy()', 'restoreBeepVolumes()', KT) != ''
      and 'restoreBeepVolumes()' in block('override fun onDestroy()', 'onDestroy', KT, KT.find('override fun onDestroy()'))[:0] + KT[KT.find('override fun onDestroy()'):KT.find('override fun onDestroy()') + 400], '앱을 닫아도 되돌린다')
check('kt_tts_session', 'private fun startTtsSession()' in KT and 'private fun endTtsSession()' in KT,
      '읽기 세션 (읽는 동안 마이크 닫기)')
check('kt_speak_session', block('private fun doSpeak(', 'val engine = tts', KT).count('startTtsSession()') == 1,
      '읽기 시작에서 인식기를 닫는다')
check('kt_tts_done', KT.count('endTtsSession()') >= 5, 'onDone · onError · 멈추기 (%d회)' % KT.count('endTtsSession()'))
check('kt_sr_close', 'srGeneration++          // 늦게 도착하는 인식 결과는 모두 버린다' in KT
      and 'if (!srActive) return' in KT, '읽기 시작 시 듣던 인식기를 닫고 화면에 알린다')
check('kt_begin_defer', 'if (ttsBusy) {' in KT and 'val gapLeft = TTS_MIC_GAP_MS - (SystemClock.uptimeMillis() - ttsEndedAt)' in KT
      and 'if (gapLeft > 0 && tries < 12)' in KT,
      'v180: 읽는 중에는 절대 열지 않고(최대 10초 미룸) 잔향 1초도 기다린다')
check('kt_begin_seq', 'if (seq == listenReqSeq) beginListen(langTag, continuing, wantInterim, tries + 1)' in KT,
      '그사이 취소·새 요청이면 버린다')
check('kt_seq_all', KT.count('listenReqSeq++') >= 3, 'startListening · stopListening · cancelListening')
check('kt_gap_after', 'ttsEndedAt = SystemClock.uptimeMillis()' in KT, '읽기 끝난 시각을 적는다')

# ======================================================================
# ⑤ 문구 · 공지 · 버전 · 파일
# ======================================================================
print('\n[⑤ i18n · 공지 · 버전]')
for k in NEW_KEYS:
    d = langs_of(k)
    ok = all(d.get(L) for L in LANGS) and len(set(d.values())) >= 6
    check('i18n_' + k, ok, d.get('ko', '')[:36])
check('i18n_idle_ko', '5분' in (langs_of('v177IdleOff').get('ko') or ''), langs_of('v177IdleOff').get('ko'))
check('notice_v177', html.count('June bee v177') == 7, '공지 v177 카드 7개 국어 (%d)' % html.count('June bee v177'))
check('notice_body', '5분' in html and '비프' in html, '공지에 5분·비프음')
check('ver_code', 'versionCode = 184' in GRADLE and 'versionCode = 176' not in GRADLE, 'versionCode 177')
check('ver_name', 'versionName = "1.8.4"' in GRADLE, 'versionName 1.7.7')
check('ver_footer', 'June bee Version 1.8.4' in html and 'June bee Version 1.7.6' not in html, '하단 1.7.7')
check('ver_marker', "version: '1.7.7'" in html, 'window.jb172 version 1.7.7')
check('assets_same', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read(),
      'index.html == assets/index.html')
scripts = re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', html, re.S)
ok_js, bad = True, ''
for s in scripts:
    if not s.strip():
        continue
    try:
        esprima.parseScript(s)
    except Exception as ex:                       # noqa: BLE001
        ok_js = False
        bad = str(ex)
        break
check('esprima', ok_js, bad or '%d개 script 문법 통과' % len(scripts))

print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('v177 모든 검사 통과 ✅')
