# -*- coding: utf-8 -*-
"""v120/v121 검사 — 🔒 켜놓기에서 "대기속도만큼 조용해야 번역" + v121 "한 번 누르면 한 문장".

준이 겪은 버그: 대기속도를 2초로 해 두어도 말이 끊기면 곧바로 번역이 나왔다.
원인은 인식기(구글)가 자기 판단(약 1초)으로 문장을 끝내며 r.onend 를 주는데,
v119 코드가 그 onend 에서 바로 finishLockedTurn(번역)을 불렀기 때문.

v120 동작 (그대로 유지)
  · onend 는 "문장 끝" 신호일 뿐 — 말이 있었으면 이미 걸린 무음 타이머를 그대로 두고
    곧바로 다시 듣기를 시작한다(이어지는 말은 같은 문장으로 누적).
  · 그 타이머가 만료되어야(=대기속도만큼 조용해야) 번역한다.
  · no-speech·재시작으로 인한 빈 onend 는 타이머를 취소하지도 다시 걸지도 않는다.
  · 앱(Whisper)은 네이티브 VAD 가 이미 대기속도만큼 조용한 뒤 srEnd 를 주므로
    확인 타이머를 0ms 로 걸어 대기시간을 두 번 기다리지 않는다.
  · 손으로 누르고 말하기(holding)는 예전 그대로 onend 에서 바로 번역한다.

v121 동작 (준 재정의 2026-12-15)
  · 🔒 켜놓기는 한 번 누르면 '한 문장용' — 대기속도만큼 조용해지면 clearMicLock() 으로
    켜놓기를 끄고(버튼이 '🔒 켜놓기'로 돌아간다) 그 문장을 한 번 번역한다.
  · 다시 듣기로 재시작하지 않는다 (v120 의 LOCK_RESTART_MS 250ms 새 문장 듣기는 없앴다).
  · 대기시간 안에 말이 이어지면 꺼지지 않고 타이머만 다시 걸린다.
  · 자동 대화 모드(dialogStart 재시작)는 그대로.

index.html 안의 블록·함수를 그대로 떼어 QuickJS 로 실행한다(가짜 타이머·가짜 인식기·가짜 DOM).

  python3 tests/wait_v120.py [index.html 경로]
"""
import json
import os
import re
import sys

import quickjs

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT = os.path.join(HERE, os.pardir, 'index.html')
path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
html = open(path, encoding='utf-8').read()
try:
    import v290_testlib as _v290tl
    html = _v290tl.inline_modules(html)
except Exception:
    pass


def grab(tag):
    start = html.index('/* ==== v117 ' + tag)
    end = html.index('/* ==== /v117 ' + tag)
    end = html.index('*/', end) + 2
    return html[start:end]


def grab124(tag):
    start = html.index('/* ==== ' + tag)
    end = html.index('/* ==== /' + tag)
    end = html.index('*/', end) + 2
    return html[start:end]


def grab120():
    start = html.index('/* ==== v120 lock silence')
    end = html.index('/* ==== /v120 lock silence')
    end = html.index('*/', end) + 2
    return html[start:end]


def grab116(tag):
    start = html.index('/* ==== v116 ' + tag)
    end = html.index('/* ==== /v116 ' + tag)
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


def block_between(start_marker, end_marker):
    a = html.index(start_marker)
    b = html.index(end_marker, a)
    return html[a:b]


paint_block = grab116('mic-paint helpers')
state_block = grab116('mic-state')
lock_block = grab('lock helpers')
lock120_block = grab120()
lock_handlers = block_between("\n  if(micLockBtn){\n    micLockBtn.addEventListener('click'",
                              "\n  // ---- 자동 대화 모드")

HARNESS = r'''
/* ---------------- 가짜 시계 · 가짜 타이머 ---------------- */
var __now = 0, __seq = 1, timers = [];
function setTimeout(fn, ms){
  var id = __seq++;
  timers.push({ id: id, fn: fn, ms: (ms === undefined ? 0 : ms), due: __now + (ms === undefined ? 0 : ms) });
  return id;
}
function clearTimeout(id){
  for(var i = timers.length - 1; i >= 0; i--){ if(timers[i].id === id) timers.splice(i, 1); }
}
/* 걸려 있는 타이머의 남은 시간 (곧 만료될 것부터) */
function pendingDelays(){
  var a = [];
  for(var i = 0; i < timers.length; i++) a.push({ due: timers[i].due, left: timers[i].due - __now });
  a.sort(function(x, y){ return x.due - y.due; });
  var out = [];
  for(var k = 0; k < a.length; k++) out.push(a[k].left);
  return out;
}
function pendingCount(){ return timers.length; }
/* 시계를 ms 만큼 앞으로 돌리며 그 사이 만료되는 타이머를 차례로 실행한다 */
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
  var b = { _h: {}, textContent: '', title: '', style: {}, classList: cls(), disabled: false };
  b.addEventListener = function(ev, fn){ (b._h[ev] = b._h[ev] || []).push(fn); };
  b.fire = function(ev){
    var h = b._h[ev] || [];
    var e = { preventDefault: function(){}, target: { closest: function(){ return null; } } };
    for(var i = 0; i < h.length; i++) h[i](e);
  };
  b.click = function(){ b.fire('click'); };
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

/* ---------------- 가짜 앱·번역·화면 ---------------- */
var input = { value: '' };
var out = { textContent: '', classList: cls() };
var outLang = { textContent: '' };
var errEl = { hidden: true, textContent: '' };
var silenceCalls = [], translateCalls = [], translateQCalls = [], toasts = [];
var srInstances = [];
var GATHER_MS = 500, GATHER_MS_2 = 500;
var sl = 'ko', tl = 'en', autoRead = false, dialogOn = false, pristine = true;
/* index.html 과 같은 이름의 상태 변수 */
var recog = null, listening = false, which = null, holdTimer = null;
var baseText = '', lockedListen = false, lockSilenceTimer = null, pointerHolding = false;
var heard = false, tgtSpeechBuf = '', lockTurn = false;
/* 앱 브리지 흉내 — sr 가 없으면 웹(구글 인식기), sr 가 있으면 앱(Whisper) */
var AND = { setSilenceMs: function(ms){ silenceCalls.push(ms); } };
function useWeb(){ AND = { setSilenceMs: function(ms){ silenceCalls.push(ms); } }; }
function useApp(){ AND = { sr: true, setSilenceMs: function(ms){ silenceCalls.push(ms); } }; }
function toast(m){ toasts.push(m); }
function autoGrow(){}
function speakText(){}
function stopDialog(){}
function uiT(k){ return (k === 'lock') ? '🔒 켜놓기' : k; }
function langInfo(c){ return { name: c, speak: c + '-KR', mm: c, fl: '' }; }
function bottomLang(){ return 'en'; }
function effectiveForeign(){ return 'en'; }
function translate(doSpeak, ff, ft){ translateCalls.push([doSpeak, ff || null, ft || null]); }
function translateQ(q, from, to, allowAi){
  translateQCalls.push([q, from, to, !!allowAi]);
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
  this.stop = function(){ self.stopped = true; };
  this.abort = function(){ self.aborted = true; };
}
function lastSR(){ return srInstances[srInstances.length - 1]; }
function feed(text, isFinal){
  lastSR().onresult({ resultIndex: 0, results: [ { isFinal: !!isFinal, 0: { transcript: text }, length: 1 } ] });
}
/* 지금 살아 있는 인식기가 문장을 끝냈다고 알린다 (재시작하면 새 인식기 기준) */
function endSR(){ var s = lastSR(); if(s && s.onend) s.onend(); }

var r = {};
function t(name, got){ r[name] = got; }
'''

TESTS = r'''
/* =============== ① 대기 2초 — onend 직후엔 번역 없음, 2000ms 에 한 번 + 켜놓기 꺼짐 =============== */
useWeb();
GATHER_MS = 2000; GATHER_MS_2 = 2000;
micLockBtn.click();                                   /* 위 패널 🔒 켜놓기 — v121: 한 문장용 */
t('a_locked', lockedListen);
t('a_sr_n', srInstances.length);
feed('안녕하세요', true);
t('a_timer', pendingDelays());                        /* 말이 끊긴 순간 2000ms 타이머 */
endSR();                                              /* 구글은 ~1초 만에 문장 끝이라고 한다 */
t('a_onend_translate', translateCalls.length);        /* 곧바로 번역하지 않는다 */
t('a_onend_sr_n', srInstances.length);                /* 바로 다시 듣기 시작 */
t('a_onend_timer', pendingDelays());                  /* 말이 끊긴 시점 기준 그대로 */
t('a_onend_heard', heard);
t('a_onend_locked', lockedListen);                    /* 아직 켜져 있다 */
var aSr = srInstances.length;
advance(1999);
t('a_1999', translateCalls.length);                   /* 1ms 모자라면 아직 */
t('a_1999_locked', lockedListen);
advance(1);
t('a_2000', translateCalls.length);                   /* 2000ms 에 한 번 */
t('a_2000_text', translateCalls.length ? translateCalls[0][0] : null);
t('a_after_locked', lockedListen);                    /* v121: 한 문장 끝 → 꺼진다 */
t('a_after_label', micLockLabel.textContent);         /* 버튼이 🔒 켜놓기로 복귀 */
t('a_after_box', !!$('micLockBox').classList.contains('on'));
t('a_after_delays', pendingDelays());                 /* 기다리는 타이머 없음 */
t('a_after_timers', pendingCount());
t('a_no_restart', srInstances.length - aSr);          /* v121: 다시 듣기로 재시작하지 않는다 */

/* =============== ② 대기 도중 다시 말하면 꺼지지 않고 타이머만 리셋된다 =============== */
micLockBtn.click();                                   /* 새 한 문장 */
t('b_locked2', lockedListen);
var bSr = srInstances.length;
var tr0 = translateCalls.length;
feed('오늘', true);
endSR();                                              /* 문장 끝 → 다시 듣기 */
advance(1500);                                        /* 아직 1500ms */
t('b_mid_locked', lockedListen);                      /* 대기 중에는 꺼지지 않는다 */
feed('날씨가 좋네요', true);                           /* 이어서 말했다 */
t('b_accum', input.value);                            /* 같은 문장으로 이어 받아 적는다 */
t('b_timer_reset', pendingDelays());                  /* 마지막 발화 + 2000ms 로 다시 */
endSR();
t('b_kept', pendingDelays());
advance(1999);
t('b_1999', translateCalls.length - tr0);             /* 0 */
t('b_still_locked', lockedListen);
advance(1);
t('b_2000', translateCalls.length - tr0);             /* 1 */
t('b_text', translateCalls.length ? translateCalls[translateCalls.length - 1][0] : null);
t('b_after_locked', lockedListen);                    /* 이제 꺼진다 */
t('b_no_restart', srInstances.length - bSr);          /* onend 이어 듣기 2번뿐 — 번역 뒤 재시작 없음 */

/* =============== ③ onend 가 연달아 여러 번 와도 번역은 한 번 + 꺼짐 =============== */
micLockBtn.click();
var cSr = srInstances.length;
var tr1 = translateCalls.length;
feed('세 번째 문장', true);
t('c_timers', pendingCount());                        /* 타이머 하나 */
endSR(); endSR(); endSR();                            /* 재시작·no-speech 로 onend 가 계속 */
t('c_translate_0', translateCalls.length - tr1);      /* 아직 0 */
t('c_still_one_timer', pendingCount());               /* 타이머는 하나뿐 (취소·중복 없음) */
t('c_timing', pendingDelays());                       /* 처음 말이 끊긴 시점 그대로 */
var cSr2 = srInstances.length;
advance(2000);
t('c_translate_1', translateCalls.length - tr1);      /* 딱 한 번 */
t('c_locked', lockedListen);                          /* v121: 꺼진다 */
t('c_label', micLockLabel.textContent);
t('c_no_restart', srInstances.length - cSr2);         /* 번역 뒤 새 듣기 없음 */
t('c_timers_after', pendingCount());

/* =============== ④ 대기속도를 0.5초로 바꾸면 500ms =============== */
GATHER_MS = 500;
micLockBtn.click();
var tr2 = translateCalls.length;
feed('짧은 대기', true);
endSR();
t('d_timer', pendingDelays());
advance(499);
t('d_499', translateCalls.length - tr2);              /* 0 */
advance(1);
t('d_500', translateCalls.length - tr2);              /* 1 */
t('d_silence_arg', silenceCalls[silenceCalls.length - 1]);   /* Whisper VAD 도 같은 값 */
t('d_locked', lockedListen);                          /* 꺼짐 */

/* =============== ⑤ 손으로 누르고 말하기 — 누르고 있는 동안은 끊기지 않고, 떼면 바로 번역 =============== */
t('e_lock_off', lockedListen);                        /* ④에서 이미 꺼졌다 */
var tr3 = translateCalls.length;
var sr3 = srInstances.length;
micBtn.fire('pointerdown');                           /* 누르고 말하기 */
advance(120);
t('e_holding_sr', srInstances.length - sr3);
t('e_holding_locked', lockedListen);
t('e_hold_silence', silenceCalls[silenceCalls.length - 1]);   /* v121: 누르고 있는 동안 8000 */
feed('누르고 말한 문장', true);
t('e_holding_no_wait', pendingDelays());              /* 대기속도 타이머는 걸지 않는다 */
endSR();                                              /* 누르고 있는 중 인식기가 끝나면 */
t('e_holding_restart', pendingDelays());              /* v121: 50ms 뒤 다시 듣기 */
t('e_holding_no_tr', translateCalls.length - tr3);    /* 아직 번역 없음 */
advance(50);
t('e_restart_silence', silenceCalls[silenceCalls.length - 1]); /* 이어 듣기도 8000 */
micBtn.fire('pointerup');                             /* 떼면 */
t('e_pointer_off', pointerHolding);
endSR();                                              /* 문장 확정 → 바로 번역 */
t('e_holding_immediate', translateCalls.length - tr3);/* 기다리지 않는다 */
t('e_holding_timers', pendingCount());                /* 기다리는 타이머 없음 */

/* =============== ⑥ 앱(Whisper) — 네이티브 VAD 가 이미 기다렸으니 두 번 기다리지 않는다 =============== */
useApp();
heard = false; input.value = '';                     /* ⑤ 에서 남은 문장 정리 (테스트 준비) */
GATHER_MS = 2000;
var tr4 = translateCalls.length;
startLockedListen('src');
var sr4 = srInstances.length;
feed('앱에서 말한 문장', true);                        /* VAD 가 2초 조용한 뒤 srFinal */
endSR();                                              /* 곧이어 srEnd */
t('f_app_onend_sr', srInstances.length - sr4);        /* 마이크를 또 열지 않는다 */
t('f_app_now', translateCalls.length - tr4);          /* 대기시간을 두 번 기다리지 않는다 */
t('f_app_pending', pendingDelays());                  /* 확인 타이머(0ms) 하나 → 다음 틱에 확정 */
advance(0);
t('f_app_after', translateCalls.length - tr4);        /* 한 번만 */
var fSr = srInstances.length;
advance(1999);
t('f_app_no_double', translateCalls.length - tr4);    /* 2초 뒤에도 또 번역하지 않는다 */
advance(1);
t('f_app_silence', silenceCalls[silenceCalls.length - 1]);
t('f_app_locked', lockedListen);                      /* v121: 꺼짐 */
t('f_app_no_restart', srInstances.length - fSr);
t('f_app_which', which);

/* =============== ⑦ 앱(안드로이드 인식기) — 조각 결과가 오면 말이 끊긴 시점부터 대기시간을 센다 =============== */
useApp();                                             /* sr 가 있어도 조각 결과가 오면 앱 보정을 쓰지 않는다 */
GATHER_MS = 2000;
heard = false; input.value = '';
startLockedListen('src');
var tr5 = translateCalls.length;
feed('안', false);                                    /* 말하는 중 — 조각 결과 */
t('g_partial_timer', pendingDelays());
advance(1000);
feed('안녕하세요', false);                             /* 계속 말하는 중 */
t('g_reset', pendingDelays());                        /* 마지막 조각부터 다시 센다 */
advance(1999);
t('g_1999', translateCalls.length - tr5);             /* 아직 */
feed('안녕하세요', true);                             /* 이때쯤 네이티브가 문장 끝을 알린다 */
endSR();
t('g_final_no_reset', pendingDelays());               /* 마무리 결과는 남은 시간을 늘리지 않는다 */
advance(1);
t('g_2000', translateCalls.length - tr5);             /* 설정한 대기시간에 한 번 */
var gSr = srInstances.length;
advance(1999);
t('g_no_double', translateCalls.length - tr5);        /* 두 번 기다리지도, 두 번 번역하지도 않는다 */
advance(1);
t('g_still', translateCalls.length - tr5);
t('g_locked', lockedListen);                          /* v121: 한 문장 끝 → 꺼짐 */
t('g_no_restart', srInstances.length - gSr);

JSON.stringify(r);
'''

WIRING = '\n'.join([
    func_src(html, 'clearMicLock'),
    func_src(html, 'stopRecog'),
    lock_block,
    lock120_block,
    grab124('v150 partial commit'),   # v150: 인식기 마무리를 기다리지 않고 조각으로 바로 번역
    func_src(html, 'startListen'),
    func_src(html, 'finishListenTranslation'),
    func_src(html, 'stopListen'),
    grab124('v124 hold release'),
    lock_handlers,
])

# v121: 누르고 말하는 동안 넘기는 무음시간 (index.html 의 HOLD_SILENCE_MS 와 같은 값으로 돌린다)
HOLD_MS = int(re.search(r'HOLD_SILENCE_MS = (\d+)', html).group(1))

js = (HARNESS + '\nvar HOLD_SILENCE_MS = %d;\n' % HOLD_MS) + '\n' + paint_block + '\n' + state_block + '\n' + WIRING + '\n' + TESTS

if os.environ.get('WAIT_V120_DUMP'):
    open(os.environ['WAIT_V120_DUMP'], 'w', encoding='utf-8').write(js)

ctx = quickjs.Context()
raw = ctx.eval(js)
got = json.loads(raw)

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-24s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-24s %s' % (name, detail))


print('wait v120 검사 —', path)

# ① 대기 2초 → 한 번 번역 + 켜놓기 꺼짐 (v121)
check('a_locked', got.get('a_locked') is True, repr(got.get('a_locked')))
check('a_sr_n', got.get('a_sr_n') == 1, repr(got.get('a_sr_n')))
check('a_timer', got.get('a_timer') == [2000], repr(got.get('a_timer')))
check('a_onend_translate', got.get('a_onend_translate') == 0, 'onend 로 곧바로 번역하지 않는다')
check('a_onend_sr_n', got.get('a_onend_sr_n') == 2, 'onend 뒤 바로 다시 듣는다')
check('a_onend_timer', got.get('a_onend_timer') == [2000], '말이 끊긴 시점 기준 그대로')
check('a_onend_heard', got.get('a_onend_heard') is True, repr(got.get('a_onend_heard')))
check('a_onend_locked', got.get('a_onend_locked') is True, '대기 중에는 켜져 있다')
check('a_1999', got.get('a_1999') == 0, '1999ms 에는 아직 번역 없음')
check('a_1999_locked', got.get('a_1999_locked') is True, '기다리는 동안에도 켜놓기 유지')
check('a_2000', got.get('a_2000') == 1, '2000ms 에 한 번 번역')
check('a_2000_text', got.get('a_2000_text') is True, repr(got.get('a_2000_text')))
check('a_after_locked', got.get('a_after_locked') is False, 'v121: 한 문장 끝 → 켜놓기 꺼짐')
check('a_after_label', got.get('a_after_label') == '🔒 켜놓기', repr(got.get('a_after_label')))
check('a_after_box', got.get('a_after_box') is False, '🔒 박스 표시도 꺼짐')
check('a_after_delays', got.get('a_after_delays') == [], repr(got.get('a_after_delays')))
check('a_after_timers', got.get('a_after_timers') == 0, repr(got.get('a_after_timers')))
check('a_no_restart', got.get('a_no_restart') == 0, 'v121: 다시 듣기로 재시작하지 않는다')

# ② 대기 중 새 발화 → 꺼지지 않고 리셋
check('b_locked2', got.get('b_locked2') is True, repr(got.get('b_locked2')))
check('b_mid_locked', got.get('b_mid_locked') is True, '대기 중에는 꺼지지 않는다')
check('b_accum', got.get('b_accum') == '오늘 날씨가 좋네요', repr(got.get('b_accum')))
check('b_timer_reset', got.get('b_timer_reset') == [2000], '마지막 발화부터 다시 센다')
check('b_kept', got.get('b_kept') == [2000], repr(got.get('b_kept')))
check('b_1999', got.get('b_1999') == 0, repr(got.get('b_1999')))
check('b_still_locked', got.get('b_still_locked') is True, '리셋되는 동안에도 켜져 있다')
check('b_2000', got.get('b_2000') == 1, '마지막 발화 + 대기시간 뒤 한 번')
check('b_text', got.get('b_text') is True, repr(got.get('b_text')))
check('b_after_locked', got.get('b_after_locked') is False, '번역하면 꺼진다')
check('b_no_restart', got.get('b_no_restart') == 2, 'onend 이어 듣기 2번뿐 (번역 뒤 재시작 없음)')

# ③ onend 여러 번 → 한 번 + 꺼짐
check('c_timers', got.get('c_timers') == 1, repr(got.get('c_timers')))
check('c_translate_0', got.get('c_translate_0') == 0, repr(got.get('c_translate_0')))
check('c_still_one_timer', got.get('c_still_one_timer') == 1, 'onend 가 타이머를 늘리지 않는다')
check('c_timing', got.get('c_timing') == [2000], '처음 말이 끊긴 시점부터')
check('c_translate_1', got.get('c_translate_1') == 1, '번역은 한 번')
check('c_locked', got.get('c_locked') is False, 'v121: 번역하면 켜놓기가 꺼진다')
check('c_label', got.get('c_label') == '🔒 켜놓기', repr(got.get('c_label')))
check('c_no_restart', got.get('c_no_restart') == 0, '번역 뒤 새 듣기 없음')
check('c_timers_after', got.get('c_timers_after') == 0, repr(got.get('c_timers_after')))

# ④ 0.5초
check('d_timer', got.get('d_timer') == [500], repr(got.get('d_timer')))
check('d_499', got.get('d_499') == 0, repr(got.get('d_499')))
check('d_500', got.get('d_500') == 1, '500ms 에 한 번')
check('d_silence_arg', got.get('d_silence_arg') == 500, repr(got.get('d_silence_arg')))
check('d_locked', got.get('d_locked') is False, '번역하면 꺼진다')

# ⑤ holding — 누르고 있는 동안 8초, 떼면 바로 번역
check('e_lock_off', got.get('e_lock_off') is False, repr(got.get('e_lock_off')))
check('e_holding_sr', got.get('e_holding_sr') == 1, repr(got.get('e_holding_sr')))
check('e_holding_locked', got.get('e_holding_locked') is False, 'holding 은 켜놓기가 아니다')
check('e_hold_silence', got.get('e_hold_silence') == HOLD_MS, 'v121: 누르고 있는 동안 무음 %dms' % HOLD_MS)
check('e_holding_no_wait', [d for d in (got.get('e_holding_no_wait') or []) if d < 14000] == [],
      'holding 은 대기속도 타이머를 걸지 않는다 (v124: 15초 안전장치 제외)')
check('e_holding_restart', [d for d in (got.get('e_holding_restart') or []) if d < 14000] == [50], 'v121: 50ms 뒤 다시 듣는다')
check('e_holding_no_tr', got.get('e_holding_no_tr') == 0, repr(got.get('e_holding_no_tr')))
check('e_restart_silence', got.get('e_restart_silence') == HOLD_MS, '이어 듣기도 %d' % HOLD_MS)
check('e_holding_immediate', got.get('e_holding_immediate') == 1, '떼면 onend 에서 바로 번역')
check('e_holding_timers', got.get('e_holding_timers') == 0, repr(got.get('e_holding_timers')))
check('e_pointer_off', got.get('e_pointer_off') is False, 'pointerup 이 holding 을 끝낸다')

# ⑥ 앱 경로
check('f_app_onend_sr', got.get('f_app_onend_sr') == 0, '앱은 onend 에서 마이크를 또 열지 않는다')
check('f_app_now', got.get('f_app_now') == 0, 'VAD 가 이미 기다렸다 — 바로 확정하지 않고 확인 타이머')
check('f_app_pending', got.get('f_app_pending') == [0], repr(got.get('f_app_pending')))
check('f_app_after', got.get('f_app_after') == 1, '한 번만 번역')
check('f_app_no_double', got.get('f_app_no_double') == 1, '대기시간을 두 번 기다리지 않는다')
check('f_app_silence', got.get('f_app_silence') == 2000, repr(got.get('f_app_silence')))
check('f_app_locked', got.get('f_app_locked') is False, 'v121: 번역하면 꺼진다')
check('f_app_no_restart', got.get('f_app_no_restart') == 0, repr(got.get('f_app_no_restart')))
check('f_app_which', got.get('f_app_which') == 'src', repr(got.get('f_app_which')))

# ⑦ 앱 안드로이드 인식기(조각 결과)
check('g_partial_timer', got.get('g_partial_timer') == [2000], repr(got.get('g_partial_timer')))
check('g_reset', got.get('g_reset') == [2000], '마지막 조각부터 다시 센다')
check('g_1999', got.get('g_1999') == 0, repr(got.get('g_1999')))
check('g_final_no_reset', got.get('g_final_no_reset') == [1], '마무리 결과는 남은 시간을 늘리지 않는다')
check('g_2000', got.get('g_2000') == 1, '설정한 대기시간에 한 번')
check('g_no_double', got.get('g_no_double') == 1, '두 번 기다리지도, 두 번 번역하지도 않는다')
check('g_still', got.get('g_still') == 1, repr(got.get('g_still')))
check('g_locked', got.get('g_locked') is False, 'v121: 한 문장 끝 → 꺼짐')
check('g_no_restart', got.get('g_no_restart') == 0, repr(got.get('g_no_restart')))

# ---------------------------------------------------------------- 정적 검사
onend_block = block_between("      r.onend = function(){", "      // 앱(Whisper)은 무음이 이만큼")
onresult_block = block_between("        if(isLocked && heard && curTxt){", "        pristine = false; autoGrow();")
start_block = func_src(html, 'startListen')

check('src_onend_no_finish', 'finishLockedTurn(w);' not in onend_block,
      'onend 는 문장을 곧바로 확정하지 않는다')
check('src_onend_keep_timer', 'keepLockSilenceTimer(w)' in onend_block,
      'onend 는 걸린 타이머를 건드리지 않고 확인만 한다')
check('src_onend_restart', "startListen(w || 'src', true, true)" in onend_block,
      'onend 는 이어 듣기를 시작한다 (누적)')
check('src_onend_native', 'lockNativeFinalOnly()' in onend_block,
      '앱에서 조각 없이 온 세션은 onend 에서 마이크를 또 열지 않는다')
check('src_onresult_arm', 'armLockSilenceTimer(w)' in onresult_block, '말이 갱신되면 타이머를 다시 건다')
check('src_start_keep', 'if(!keepText){' in start_block and 'clearTimeout(lockSilenceTimer)' in start_block,
      '이어 듣기로 다시 시작할 때 타이머를 취소하지 않는다')
check('src_left_ms', 'lockSilenceLeftMs(w)' in html, '남은 대기시간을 한 곳에서 정한다')
check('src_native_flag', 'AND.sr' in lock120_block, '앱 판별은 Native.sr 로만')
check('src_native_interim', 'lockSessionInterim' in html, '조각 결과가 오면 앱 보정을 쓰지 않는다')
check('src_hold_untouched', "startListen(w || 'src', false, true)" in onend_block,
      'holding 의 onend 동작은 그대로')
finish_block = func_src(html, 'finishLockedTurn')
check('src_finish_off_lock', 'clearMicLock();' in finish_block, 'v121: 확정하면 켜놓기를 끈다')
check('src_no_restart', 'LOCK_RESTART_MS' not in html and 'startListen(w || \'src\', true, false)' not in finish_block,
      'v121: 확정 뒤 다시 듣기로 재시작하지 않는다')
check('src_hold_silence', HOLD_MS == 12000 and 'holdSilMs = HOLD_SILENCE_MS' in html,
      'v121: 누르고 있는 동안 무음 8초')
check('src_hold_restart_50', '}, 50);' in func_src(html, 'startListen'), 'v121: holding 이어 듣기 50ms')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
kt = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'),
          encoding='utf-8').read()
check('src_kt_hold_cap', 'coerceIn(300, WhisperSpeech.MAX_MS)' in kt, 'v121: 앱도 8초까지 받는다')

if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
