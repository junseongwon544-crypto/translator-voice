# -*- coding: utf-8 -*-
"""v124 검사 — ① 누르고 말하기가 안 꺼지던 버그 ② 자동 대화 모드 번역이 너무 늦던 문제.

준 버그(2026-12-15)
  ① "누르고 말하기를 눌렀을 때는 켜지는데, 떼면 꺼져야 하는데 계속 켜져 있을 때가 자주 있다."
     → 손을 뗀 pointerup 이 다른 요소로 가거나 아예 오지 않아 pointerHolding 과 '듣고 있어요' 표시가 남았다.
  ② "자동모드에서 번역이 너무 늦다" — 인식기가 스스로 끝나는 시간(약 1초)에 화면 대기속도(2초)가 더해져 3초로 느껴졌다.

v124 동작
  ① 무리 풀기(holdEnd)는 한 곳에서만 — pointerup · 포인터 캔슬 · 캡처 상실 · 창 흐림(blur) ·
     화면 가림(visibilitychange) · 다른 곳 누르기 어디서든 듣기가 끝나고, 여러 번 불러도 stopListen 은 한 번만.
     15초 안전장치로 무한 켜짐도 막는다.
  ② onend 시점에 '마지막 발화로부터 이미 흐른 시간'을 빼고 남은 시간만 기다린다
     (대기 2초 · 1.2초 경과 → 0.8초만, 2.5초 경과 → 더 기다리지 않음).
     앱(Whisper)은 네이티브 VAD 가 이미 셌으므로 지금처럼 즉시 확정.

index.html 안의 블록·함수를 그대로 떼어 QuickJS 로 실행한다(가짜 시계·가짜 인식기·가짜 DOM).

  python3 tests/holdfix_v124.py [index.html 경로]
"""
import json
import os
import re
import sys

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


def grab(tag):
    start = html.index('/* ==== ' + tag)
    end = html.index('/* ==== /' + tag)
    end = html.index('*/', end) + 2
    return html[start:end]


def func_src(src, name):
    i = src.index('function ' + name + '(')
    k = src.index('{', i)
    depth, j, in_str = 0, k, None
    while j < len(src):
        c = src[j]
        if in_str:
            if c == '\\':
                j += 2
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
                return src[i:j + 1]
        j += 1
    raise SystemExit('unbalanced: ' + name)


HOLD_MAX = int(re.search(r'var HOLD_MAX_MS = (\d+);', html).group(1))
HOLD_SIL = int(re.search(r'HOLD_SILENCE_MS = (\d+)', html).group(1))

HARNESS = r'''
/* ==== v164 시험 도우미 — 이 시험은 화면 언어 사전(V160_T)을 넣지 않는다.
   실제 코드와 같은 폴백으로 한국어 기본값을 그대로 돌려준다 (v160T 가 있으면 그걸 쓴다) ==== */
function v164T(k, d){ try{ if(typeof v160T === 'function') return v160T(k, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164F(k, v, d){ try{ if(typeof v160F === 'function') return v160F(k, v, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164Online(){ return true; }
function v164OfflineText(){ return v164T('netOffline', '인터넷 연결을 확인해 주세요'); }
function v164OfflineToast(){ return v164OfflineText(); }

/* ---------------- 가짜 시계 · 가짜 타이머 (Date.now 도 같은 시계) ---------------- */
var __now = 0, __seq = 1, timers = [];
Date.now = function(){ return __now; };
function setTimeout(fn, ms){
  var id = __seq++;
  timers.push({ id: id, fn: fn, ms: (ms === undefined ? 0 : ms), due: __now + (ms === undefined ? 0 : ms) });
  return id;
}
function clearTimeout(id){
  for(var i = timers.length - 1; i >= 0; i--){ if(timers[i].id === id) timers.splice(i, 1); }
}
function pendingDelays(){
  var a = [];
  for(var i = 0; i < timers.length; i++) a.push(timers[i].ms);
  return a;
}
function pendingCount(){ return timers.length; }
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

/* ---------------- 가짜 DOM ---------------- */
function cls(){
  var c = {};
  return {
    add: function(x){ c[x] = 1; },
    remove: function(){ for(var i = 0; i < arguments.length; i++) delete c[arguments[i]]; },
    contains: function(x){ return !!c[x]; }
  };
}
function fakeBtn(){
  var b = { _h: {}, textContent: '', title: '', style: {}, classList: cls(), disabled: false,
            captured: [], released: [] };
  b.addEventListener = function(ev, fn){ (b._h[ev] = b._h[ev] || []).push(fn); };
  b.fire = function(ev, e){
    var h = (b._h[ev] || []).slice();
    var ev2 = e || {};
    if(!ev2.preventDefault) ev2.preventDefault = function(){};
    if(!ev2.target) ev2.target = { closest: function(){ return null; } };
    for(var i = 0; i < h.length; i++) h[i](ev2);
  };
  b.click = function(){ b.fire('click'); };
  b.contains = function(x){ return x === b; };
  b.setPointerCapture = function(id){ b.captured.push(id); };
  b.releasePointerCapture = function(id){ b.released.push(id); };
  return b;
}
var els = {};
function $(id){
  if(!els[id]) els[id] = { textContent: '', hidden: true, style: {}, classList: cls() };
  return els[id];
}
var micBtn = fakeBtn(), mic2 = fakeBtn();
var micLabel = { textContent: '누르고 말하기' }, mic2Label = { textContent: '누르고 말하기' };
var micLockBtn = fakeBtn(), micLockBtn2 = fakeBtn();
var tgtMicRow = { hidden: false };
var micLockLabel = $('micLockLabel'), micLockLabel2 = $('micLockLabel2');
micLockLabel.textContent = '🔒 켜놓기'; micLockLabel2.textContent = '🔒 켜놓기';

/* document·window — v124 는 여기서도 손 떼기 신호를 받는다 */
var __docH = {}, __winH = {};
var document = {
  hidden: false,
  addEventListener: function(ev, fn){ (__docH[ev] = __docH[ev] || []).push(fn); },
  removeEventListener: function(ev, fn){
    var l = __docH[ev] || [], i = l.indexOf(fn);
    if(i >= 0) l.splice(i, 1);
  },
  querySelector: function(){ return null; }
};
var window = {
  addEventListener: function(ev, fn){ (__winH[ev] = __winH[ev] || []).push(fn); },
  removeEventListener: function(ev, fn){
    var l = __winH[ev] || [], i = l.indexOf(fn);
    if(i >= 0) l.splice(i, 1);
  }
};
function fireDoc(ev, e){
  var l = (__docH[ev] || []).slice();
  for(var i = 0; i < l.length; i++) l[i](e || {});
}
function fireWin(ev, e){
  var l = (__winH[ev] || []).slice();
  for(var i = 0; i < l.length; i++) l[i](e || {});
}
function docListeners(ev){ return (__docH[ev] || []).length; }

/* ---------------- 가짜 앱·번역·화면 ---------------- */
var input = { value: '' };
var out = { textContent: '', classList: cls() };
var outLang = { textContent: '' };
var errEl = { hidden: true, textContent: '' };
var silenceCalls = [], translateCalls = [], toasts = [], handled = [];
var srInstances = [], stopCount = 0, abortCount = 0;
var GATHER_MS = 2000, GATHER_MS_2 = 2000;
var sl = 'ko', tl = 'en', autoRead = false, dialogOn = false, pristine = true;
var recog = null, listening = false, which = null, holdTimer = null;
var baseText = '', lockedListen = false, lockSilenceTimer = null, pointerHolding = false;
var heard = false, tgtSpeechBuf = '', lockTurn = false;
var listenLang = 'ko', speaking = false, gatherTxt = '', interimBuf = '', gatherTimer = null;
var restartTimer = null, srNotAllowedRetry = 0;
var AND = { sr: true, setSilenceMs: function(ms){ silenceCalls.push(ms); } };
function useApp(){ AND = { sr: true, setSilenceMs: function(ms){ silenceCalls.push(ms); } }; }
function useWeb(){ AND = { setSilenceMs: function(ms){ silenceCalls.push(ms); } }; }
function toast(m){ toasts.push(m); }
function autoGrow(){}
function speakText(){}
function stopDialog(){ dialogOn = false; clearDialogSilence(); stopRecog(); }
function dialogLabel(){}
function dialogHandle(q){ handled.push(q); }
function uiT(k){ return (k === 'lock') ? '🔒 켜놓기' : (k === 'hold' ? '누르고 말하기' : k); }
function langInfo(c){ return { name: c, speak: c + '-KR', mm: c, fl: '' }; }
function bottomLang(){ return 'en'; }
function effectiveForeign(){ return 'en'; }
function translate(doSpeak, ff, ft){ translateCalls.push([doSpeak, ff || null, ft || null]); }
function translateQ(q, from, to, allowAi){
  translateCalls.push([q, from, to, !!allowAi]);
  var p = { then: function(fn){ try{ fn('번역:' + q); }catch(e){} return p; }, catch: function(){ return p; } };
  return p;
}

/* ---------------- 가짜 인식기 ---------------- */
function SR(){
  var self = this;
  this.lang = ''; this.continuous = false; this.interimResults = false; this.maxAlternatives = 1;
  this.onstart = null; this.onresult = null; this.onerror = null; this.onend = null;
  this.started = false; this.aborted = false; this.stopped = false;
  this.start = function(){ self.started = true; srInstances.push(self); if(self.onstart) self.onstart(); };
  this.stop = function(){ self.stopped = true; stopCount++; };
  this.abort = function(){ self.aborted = true; abortCount++; };
}
function lastSR(){ return srInstances[srInstances.length - 1]; }
function feed(text, isFinal){
  lastSR().onresult({ resultIndex: 0, results: [ { isFinal: !!isFinal, 0: { transcript: text }, length: 1 } ] });
}
function endSR(){ var s = lastSR(); if(s && s.onend) s.onend(); }
function endListening(){ endSR(); }

var r = {};
function t(name, got){ r[name] = got; }

/* 손으로 누르기 상태를 모두 처음으로 */
function resetHold(){
  timers.length = 0; __now = 0;
  pointerHolding = false; holdActive = false; holdWhich = null;
  holdBtnEl = null; holdPointerId = null; holdGuardTimer = null;
  lockedListen = false; listening = false; recog = null; which = null;
  heard = false; baseText = ''; input.value = ''; holdTimer = null;
  translateCalls.length = 0; silenceCalls.length = 0; toasts.length = 0;
  srInstances.length = 0; stopCount = 0; abortCount = 0;
  micLabel.textContent = '누르고 말하기'; mic2Label.textContent = '누르고 말하기';
  micBtn.captured.length = 0; micBtn.released.length = 0;
}
function resetDialog(){
  timers.length = 0; __now = 0;
  handled.length = 0; srInstances.length = 0; stopCount = 0; abortCount = 0;
  dialogOn = true; listenLang = 'ko'; sl = 'ko'; tl = 'en'; speaking = false; listening = false; recog = null;
  gatherTxt = ''; interimBuf = ''; gatherTimer = null; restartTimer = null; srNotAllowedRetry = 0;
  dialogFinalizing = false; dialogSessionInterim = false; dialogPendingText = ''; dialogLastSpeechAt = -1;
  GATHER_MS = 2000; GATHER_MS_2 = 2000;
  input.value = '';
  delete AND.sr;
}
function press(){
  micBtn.fire('pointerdown', { pointerId: 7, preventDefault: function(){}, target: { closest: function(){ return null; } } });
}
'''

TESTS = r'''
/* ============ ① 손 떼기 신호 네 가지 — 모두 holding 이 풀리고 stopListen 은 한 번 ============ */
resetHold();
press();
t('a_capture', micBtn.captured.join(','));       /* 7 — 포인터 캡처로 이 버튼이 이벤트를 붙잡는다 */
advance(120);
t('a_sr', srInstances.length);
t('a_label_hold', micLabel.textContent);         /* 듣고 있어요 · 떼면 멈춰요 */
feed('첫 말', true);                              /* 말을 하고 손을 뗀다 */
micBtn.fire('pointerup', { pointerId: 7 });
t('a_holding', pointerHolding);
t('a_active', holdActive);
t('a_stop', stopCount + abortCount);            /* v150: 인식기를 닫는다 (stop 또는 abort) */
t('a_label', micLabel.textContent);
t('a_guard', holdGuardTimer === null);
t('a_released', micBtn.released.join(','));
micBtn.fire('pointerup', { pointerId: 7 });      /* 두 번 와도 */
fireDoc('pointerup', {});                        /* document 위임도 */
t('a_stop_again', stopCount + abortCount);       /* 그대로 1 */
endSR();
t('a_tr', translateCalls.length);

resetHold();
press();
advance(120);
fireDoc('pointerup', {});                        /* 버튼이 아니라 document 로만 온 pointerup */
t('b_holding', pointerHolding);
t('b_stop', stopCount);
t('b_label', micLabel.textContent);

resetHold();
press();
advance(120);
micBtn.fire('lostpointercapture', {});           /* 캡처를 잃었다 */
t('c_holding', pointerHolding);
t('c_stop', stopCount);
t('c_label', micLabel.textContent);

resetHold();
press();
advance(120);
micBtn.fire('pointercancel', {});                /* 브라우저가 포인터를 취소했다 */
t('d_holding', pointerHolding);
t('d_stop', stopCount);
t('d_label', micLabel.textContent);

resetHold();
press();
advance(120);
fireWin('blur', {});                             /* 창이 흐려졌다 (전화·알림) */
t('e_holding', pointerHolding);
t('e_stop', stopCount);
t('e_label', micLabel.textContent);
t('e_guard', pendingCount());

resetHold();
press();
advance(120);
document.hidden = true;
fireDoc('visibilitychange', {});                 /* 화면이 가려졌다 */
t('f_holding', pointerHolding);
t('f_stop', stopCount);
document.hidden = false;

resetHold();
press();
advance(120);
fireDoc('pointerdown', { target: { closest: function(){ return null; } } });   /* 다른 곳을 눌렀다 */
t('g_holding', pointerHolding);
t('g_stop', stopCount);
t('g_label', micLabel.textContent);

/* 손가락이 버튼 밖으로 미끄러진 채 (이미 안 눌린 상태) 버튼을 벗어났다 */
resetHold();
press();
advance(120);
micBtn.fire('pointerleave', { pointerId: 7, buttons: 0 });
t('h_holding', pointerHolding);
t('h_stop', stopCount);
/* 아직 누르고 있는 채로 살짝 벗어난 것은 끝내지 않는다 */
resetHold();
press();
advance(120);
micBtn.fire('pointerleave', { pointerId: 7, buttons: 1 });
t('i_holding', pointerHolding);
t('i_stop', stopCount);

/* ============ ② 안전장치 — 떼는 신호를 못 받아도 스스로 끝난다 (v184: 35초) ============ */
resetHold();
press();
advance(120);
t('j_sr', srInstances.length);
advance(HOLD_MAX_MS - 320);                         /* 누른 뒤 34.8초 — 아직 안 끝난다 */
t('j_holding_before', pointerHolding);
advance(400);                                    /* 35초를 넘겼다 */
t('j_holding_after', pointerHolding);
t('j_active', holdActive);
t('j_stop', stopCount);
t('j_label', micLabel.textContent);
t('j_timers', pendingCount());
advance(60000);
t('j_stop_later', stopCount);                    /* 한 번만 — 계속 울리지 않는다 */

/* ============ ③ 자동모드: 1.2초 지나 onend, 대기 2초 → 0.8초만 더 ============ */
resetDialog();
dialogStart();
feed('안녕하세요', false);                        /* t=0 말 */
advance(1200);                                   /* 말이 끊긴 뒤 1.2초 */
clearTimeout(gatherTimer); gatherTimer = null;   /* 인식기가 스스로 끝나며 걸려 있던 대기 타이머가 사라졌다 */
endListening();                                  /* onend */
t('k_delays', pendingDelays());
t('k_at_end', handled.length);
t('k_has_800', pendingDelays().indexOf(800) >= 0);
t('k_no_2000', pendingDelays().indexOf(2000) < 0);
advance(799);
t('k_at_799', handled.length);
advance(1);
t('k_at_800', handled.length);
t('k_text', handled.join('|'));

/* ============ ④ 이미 2.5초 지났으면 더 기다리지 않는다 ============ */
resetDialog();
dialogStart();
feed('문장입니다', false);
__now = 2500;                                    /* 시계만 2.5초 앞으로 — 아직 타이머는 울리지 않았다 */
clearTimeout(gatherTimer); gatherTimer = null;
endListening();
t('l_delays', pendingDelays());
t('l_zero', pendingDelays().indexOf(0) >= 0);
advance(0);
t('l_now', handled.length);
t('l_text', handled.join('|'));

/* ============ ⑤ 앱(Whisper, 네이티브 VAD)은 지금처럼 즉시 ============ */
resetDialog();
AND.sr = {};                                     /* 앱 경로 */
dialogStart();
feed('감사합니다', true);                         /* 마무리 결과 하나만 — 조각 없음 */
t('m_before', handled.length);
endListening();                                  /* 네이티브 VAD 가 이미 대기속도만큼 조용했다 */
t('m_at_end', handled.length);
t('m_text', handled.join('|'));
t('m_timers', pendingCount());                   /* 기다리는 타이머 없음 (다시 듣기 타이머도 없다) */
advance(5000);
t('m_after', handled.length);

JSON.stringify(r);
'''

WIRING = '\n'.join([
    func_src(html, 'clearMicLock'),
    func_src(html, 'stopRecog'),
    grab('v117 lock helpers'),
    grab('v120 lock silence'),
    grab('v150 partial commit'),      # v150: 인식기 마무리를 기다리지 않고 조각으로 바로 번역
    func_src(html, 'startListen'),
    func_src(html, 'finishListenTranslation'),
    func_src(html, 'stopListen'),
    func_src(html, 'startLockedListen'),
    grab('v124 hold release'),
    grab('v116 mic-paint helpers'),
    grab('v116 mic-state'),
    func_src(html, 'getDialogPair'),
    func_src(html, 'dialogOther'),
    func_src(html, 'dialogSilenceMs'),
    grab('v122 dialog silence'),
    func_src(html, 'dialogSentenceEnd'),
    func_src(html, 'armGatherTimer'),
    func_src(html, 'dialogStart'),
])

js = (HARNESS + '\nvar HOLD_SILENCE_MS = %d;\nvar HOLD_MAX_MS = %d;\n' % (HOLD_SIL, HOLD_MAX)) + WIRING + '\n' + TESTS

if os.environ.get('HOLDFIX_V124_DUMP'):
    open(os.environ['HOLDFIX_V124_DUMP'], 'w', encoding='utf-8').write(js)

ctx = quickjs.Context()
got = json.loads(ctx.eval(js))

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-20s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-20s %s' % (name, detail))


print('holdfix v124 검사 —', path)

# ① 손 떼기
check('a_capture', got.get('a_capture') == '7', 'setPointerCapture(%r)' % (got.get('a_capture'),))
check('a_sr', got.get('a_sr') == 1, '120ms 뒤 듣기 시작')
check('a_label_hold', ('듣고 있어요' in (got.get('a_label_hold') or '')) or ('듣는 중' in (got.get('a_label_hold') or '')),
      '듣는 중 표시 (%r)' % (got.get('a_label_hold'),))
check('a_holding', got.get('a_holding') is False, 'pointerup 이 holding 을 끝낸다')
check('a_active', got.get('a_active') is False)
check('a_stop', got.get('a_stop') == 1, '인식기를 닫은 횟수 %r회 (stop+abort)' % (got.get('a_stop'),))
check('a_label', got.get('a_label') == '누르고 말하기', "'듣고 있어요' 가 남지 않는다 (%r)" % (got.get('a_label'),))
check('a_guard', got.get('a_guard') is True, '15초 안전장치도 함께 정리')
check('a_released', got.get('a_released') == '7', 'releasePointerCapture(%r)' % (got.get('a_released'),))
check('a_stop_again', got.get('a_stop_again') == 1, '두 번 불러도 인식기를 한 번만 닫는다')
check('a_tr', got.get('a_tr') == 1, '뗀 뒤 onend → 번역 한 번')

check('b_holding', got.get('b_holding') is False, 'document 로만 온 pointerup 도 끝낸다')
check('b_stop', got.get('b_stop') == 1, repr(got.get('b_stop')))
check('b_label', got.get('b_label') == '누르고 말하기', repr(got.get('b_label')))

check('c_holding', got.get('c_holding') is False, 'lostpointercapture 가 끝낸다')
check('c_stop', got.get('c_stop') == 1, repr(got.get('c_stop')))
check('c_label', got.get('c_label') == '누르고 말하기', repr(got.get('c_label')))

check('d_holding', got.get('d_holding') is False, 'pointercancel 이 끝낸다')
check('d_stop', got.get('d_stop') == 1, repr(got.get('d_stop')))
check('d_label', got.get('d_label') == '누르고 말하기', repr(got.get('d_label')))

check('e_holding', got.get('e_holding') is False, '창 blur 가 끝낸다')
check('e_stop', got.get('e_stop') == 1, repr(got.get('e_stop')))
check('e_label', got.get('e_label') == '누르고 말하기', repr(got.get('e_label')))
check('e_guard', got.get('e_guard') == 0, '남은 타이머 없음 (%r)' % (got.get('e_guard'),))

check('f_holding', got.get('f_holding') is False, '화면이 가려져도 끝낸다')
check('f_stop', got.get('f_stop') == 1, repr(got.get('f_stop')))

check('g_holding', got.get('g_holding') is False, '다른 곳을 누르면 끝낸다 (화면 전환·자동모드·언어)')
check('g_stop', got.get('g_stop') == 1, repr(got.get('g_stop')))
check('g_label', got.get('g_label') == '누르고 말하기', repr(got.get('g_label')))

check('h_holding', got.get('h_holding') is False, '버튼을 벗어난 채 손을 뗐다 (누른 상태 아님)')
check('h_stop', got.get('h_stop') == 1, repr(got.get('h_stop')))
check('i_holding', got.get('i_holding') is True, '누른 채 살짝 벗어난 것은 계속 듣는다')
check('i_stop', got.get('i_stop') == 0, repr(got.get('i_stop')))

# ② 15초
check('j_sr', got.get('j_sr') == 1, '듣기 시작')
check('j_holding_before', got.get('j_holding_before') is True, '35초 전에는 아직 듣는 중')
check('j_holding_after', got.get('j_holding_after') is False, '35초가 지나면 스스로 끝난다')
check('j_active', got.get('j_active') is False)
check('j_stop', got.get('j_stop') == 1, repr(got.get('j_stop')))
check('j_label', got.get('j_label') == '누르고 말하기', repr(got.get('j_label')))
check('j_timers', got.get('j_timers') == 0, '안전장치 타이머도 정리 (%r)' % (got.get('j_timers'),))
check('j_stop_later', got.get('j_stop_later') == 1, '되풀이되지 않는다 (%r)' % (got.get('j_stop_later'),))

# ③ 자동모드 남은 시간만
check('k_delays', got.get('k_has_800') is True and got.get('k_no_2000') is True,
      '남은 대기 %r (0.8초)' % (got.get('k_delays'),))
check('k_at_end', got.get('k_at_end') == 0, 'onend 직후에는 번역하지 않는다')
check('k_at_799', got.get('k_at_799') == 0, '0.8초 전에는 아직')
check('k_at_800', got.get('k_at_800') == 1, '0.8초 뒤 한 번 (3초 아님)')
check('k_text', got.get('k_text') == '안녕하세요', repr(got.get('k_text')))

# ④ 이미 지난 경우
check('l_delays', got.get('l_zero') is True, '더 기다리지 않는다 (0ms) %r' % (got.get('l_delays'),))
check('l_now', got.get('l_now') == 1, '바로 확정 (%r)' % (got.get('l_now'),))
check('l_text', got.get('l_text') == '문장입니다', repr(got.get('l_text')))

# ⑤ Whisper 즉시
check('m_before', got.get('m_before') == 0, 'onend 전에는 번역 없음')
check('m_at_end', got.get('m_at_end') == 1, '네이티브 VAD 는 즉시 확정')
check('m_text', got.get('m_text') == '감사합니다', repr(got.get('m_text')))
check('m_timers', got.get('m_timers') == 0, '두 번 기다리지 않는다 (%r)' % (got.get('m_timers'),))
check('m_after', got.get('m_after') == 1, '5초 뒤에도 한 번뿐')

# ---------- 소스 ----------
hold_block = grab('v124 hold release')
check('src_hold_max', HOLD_MAX == 35100, 'HOLD_MAX_MS = %d (v184: 15초 → 35초)' % HOLD_MAX)
check('src_capture', 'setPointerCapture' in hold_block, 'setPointerCapture 사용')
check('src_doc_up', "document.addEventListener('pointerup', end, true)" in hold_block,
      'document 레벨 위임으로 pointerup 을 받는다')
for ev in ['pointercancel', 'lostpointercapture', 'touchend', 'touchcancel']:
    check('src_doc_' + ev, "document.addEventListener('%s', end, true)" % ev in hold_block, ev)
check('src_blur', "window.addEventListener('blur'" in hold_block, 'blur 처리')
check('src_vis', 'visibilitychange' in hold_block, 'visibilitychange 처리')
check('src_leave', "btn.addEventListener('pointerleave'" in hold_block, 'pointerleave 처리')
check('src_one_place', hold_block.count('function holdEnd(') == 1
      and 'stopListen();' in func_src(hold_block, 'holdEnd'), '해제는 holdEnd 한 곳에서')
check('src_guard', 'holdGuardOn()' in func_src(hold_block, 'holdStart'), '누를 때 안전장치를 건다')

block122 = grab('v122 dialog silence')
check('src_left_fn', 'function dialogSilenceLeftMs' in block122, '남은 대기 계산 함수')
check('src_arm_left', 'dialogSilenceLeftMs(' in func_src(block122, 'armDialogSilence'),
      '확정 타이머는 남은 시간만 건다')
onres = html[html.index("      r.onresult = function(ev){", html.index('function dialogStart(')):]
onres = onres[:onres.index("      r.onerror = function(ev){")]
check('src_last_speech', 'dialogLastSpeechAt = Date.now();' in onres, '발화 시각을 적는다')
check('src_whisper_kept', 'dialogNativeFinalOnly()' in html and 'dialogFinalizeNow(pending)' in html,
      'Whisper 즉시 확정 유지')
check('src_lock_untouched', 'lockSilenceLeftMs(w)' in html and 'var HOLD_SILENCE_MS = 12000;' in html,
      '켜놓기·손누르기 로직은 그대로')

print()
if fails:
    print('실패 %d / %d' % (len(fails), checks[0]), fails)
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
