# -*- coding: utf-8 -*-
"""v117 검사 — 🔒 켜놓기(연속 듣기)에서 문장마다 번역되는지.

준이 겪은 버그: 켜놓기로 말하면 위·아래 어느 쪽도 번역이 안 됐다.
원인은 ① r.onend 가 lockedListen 일 때 번역 없이 다시 듣기만 하고
        ② 무음 타이머가 켜놓기를 통째로 꺼 버린 것.

index.html 안의 블록·함수를 그대로 떼어 QuickJS 로 실행한다.
  1) v117 lock helpers : lockWaitMs / armLockSilenceTimer / finishLockedTurn /
                         startLockedListen / isWhisperHallucination
  2) 진짜 startListen · finishListenTranslation · stopListen · clearMicLock ·
     🔒 버튼 클릭 배선을 가짜 인식기·가짜 타이머·가짜 DOM 으로 돌려
     ① 대기 0.5초면 500ms 뒤 한 문장 확정  ② 2초로 바꾸면 2000ms 뒤 확정
     ③ 타이머와 onend 가 겹쳐도 번역은 한 번만  ④ 아래 🔒 를 켜면 위 켜놓기가 정리
     ⑤ 환각 문구는 번역하지 않는다

  python3 tests/lock_v117.py [index.html 경로]

v120 주의: onend 는 이제 곧바로 확정하지 않는다(대기속도만큼 조용해야 번역 — tests/wait_v120.py).
  그래서 ③ 과 정적 검사 두 개를 "onend 뒤에도 한 문장은 한 번만" 으로 맞춰 고쳤다.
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
lock_handlers = block_between("\n  if(micLockBtn){\n    micLockBtn.addEventListener('click'", "\n  // ---- 자동 대화 모드")

HARNESS = r'''
/* ---------------- 가짜 타이머 ---------------- */
var __seq = 1, timers = [];
function setTimeout(fn, ms){
  var id = __seq++;
  timers.push({ id: id, fn: fn, ms: (ms === undefined ? 0 : ms) });
  return id;
}
function clearTimeout(id){
  for(var i = timers.length - 1; i >= 0; i--){ if(timers[i].id === id) timers.splice(i, 1); }
}
function pendingDelays(){ var a = []; for(var i = 0; i < timers.length; i++) a.push(timers[i].ms); return a; }
function runNext(){
  if(!timers.length) return -1;
  var best = 0;
  for(var i = 1; i < timers.length; i++){ if(timers[i].ms < timers[best].ms) best = i; }
  var job = timers.splice(best, 1)[0];
  job.fn();
  return job.ms;
}
function runAll(){ var n = 0; while(timers.length && n < 40){ runNext(); n++; } return n; }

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
  b.click = function(){
    var h = b._h.click || [];
    for(var i = 0; i < h.length; i++) h[i]({ target: { closest: function(){ return null; } } });
  };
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
var detectTag = { textContent: '' };
var roman = { textContent: '' };
var silenceCalls = [], translateCalls = [], translateQCalls = [], speakCalls = [], toasts = [];
var srInstances = [];
var GATHER_MS = 500, GATHER_MS_2 = 500;
var sl = 'ko', tl = 'en', autoRead = false, dialogOn = false, pristine = true;
/* 마이크 듣기 상태 (index.html 과 같은 이름) */
var recog = null, listening = false, which = null, holdTimer = null;
var baseText = '', lockedListen = false, lockSilenceTimer = null, pointerHolding = false;
var heard = false, tgtSpeechBuf = '', lockTurn = false;
var AND = { setSilenceMs: function(ms){ silenceCalls.push(ms); } };
function toast(m){ toasts.push(m); }
function autoGrow(){}
function speakText(txt, code){ speakCalls.push([txt, code]); }
function stopDialog(){}
function uiT(k){ return (k === 'lock') ? '🔒 켜놓기' : k; }
function langInfo(c){ return { name: c, speak: c + '-KR', mm: c, fl: '' }; }
function bottomLang(){ return 'en'; }
function effectiveForeign(){ return 'en'; }
function translate(doSpeak, ff, ft){ translateCalls.push([doSpeak, ff || null, ft || null]); }
function translateQ(q, from, to, allowAi){
  translateQCalls.push([q, from, to, !!allowAi]);
  var p = {
    then: function(fn){ try{ fn('번역:' + q); }catch(e){} return p; },
    catch: function(){ return p; }
  };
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
function endSR(){ var s = lastSR(); if(s.onend) s.onend(); }

var r = {};
function t(name, got){ r[name] = got; }
'''

TESTS = r'''
/* ================= ① 켜놓기: 대기 0.5초 → 500ms 뒤 한 문장 확정 (v121: 확정하면 꺼진다) ================= */
GATHER_MS = 500; GATHER_MS_2 = 500;
micLockBtn.click();                               /* 위 패널 🔒 켜놓기 — 한 문장용 */
t('a_sr_n', srInstances.length);
t('a_locked', lockedListen);
t('a_label_src', micLockLabel.textContent);
t('a_label_tgt', micLockLabel2.textContent);
t('a_silence_src', silenceCalls[silenceCalls.length - 1]);   /* Whisper VAD 도 같은 대기시간 */

feed('안녕하세요', true);
t('a_input', input.value);
t('a_delays_500', pendingDelays());               /* 500ms 타이머 하나 */
runNext();                                        /* 무음 0.5초 → 확정 */
t('a_translate_n', translateCalls.length);
t('a_translate_arg', translateCalls.length ? translateCalls[0][0] : null);
t('a_after_locked', lockedListen);                /* v121: 한 문장 끝 → 꺼진다 */
t('a_after_label', micLockLabel.textContent);     /* 🔒 켜놓기로 복귀 */
t('a_after_box', !!$('micLockBox').classList.contains('on'));
t('a_after_heard', heard);
t('a_after_input', input.value);                  /* 직전 문장은 화면에 남는다 */
t('a_after_delays', pendingDelays());             /* v121: 다시 듣기 타이머 없음 */
t('a_sr_n2', srInstances.length);                 /* 새 듣기 없음 */
t('a_sr1_aborted', srInstances[0].aborted);
/* 다음 문장은 다시 눌러서 (v121: 한 번 누르면 한 문장) */
micLockBtn.click();
t('a_relocked', lockedListen);
t('a_relabel', micLockLabel.textContent);
t('a_rsr', srInstances.length);                   /* 2 — 새 듣기 하나 */
feed('두', false);                                /* 새 문장 — 누적하지 않는다 */
t('a_no_accum', input.value);

/* ================= ② 대기 2초로 바꾸면 2000ms 뒤 확정 ================= */
GATHER_MS = 2000;
feed('긴 문장입니다', true);
t('b_delays_2000', pendingDelays());
runNext();
t('b_translate_n', translateCalls.length);
t('b_now_text', translateCalls.length ? translateCalls[translateCalls.length - 1][0] : null);
t('b_after_locked', lockedListen);                /* v121: 꺼진다 */
t('b_after_delays', pendingDelays());             /* [] */
GATHER_MS = 2000;
micLockBtn.click();                               /* 다시 켜고 */
feed('다음 문장', true);
t('b_silence_2000', silenceCalls[silenceCalls.length - 1]);
runNext();                                        /* 다음 문장 확정 */
t('b2_after_locked', lockedListen);               /* v121: 꺼진다 */
t('b2_timers', timers.length);

/* ================= ③ 타이머와 onend 가 겹쳐도 번역은 한 번 ================= */
/* v120 부터는 onend 만으로 번역하지 않는다(대기속도만큼 조용해야 확정) — 확정은 타이머 몫이고,
   그래도 한 문장은 한 번만 번역되는지만 본다. 자세한 대기시간 검사는 tests/wait_v120.py. */
micLockBtn.click();                               /* 새 문장 */
feed('네 번째 문장', true);
var before = translateCalls.length;
endSR();                                          /* onend 가 먼저 와도 */
t('c_onend_translate', translateCalls.length - before);   /* v120: 번역하지 않는다 */
t('c_after_onend_locked', lockedListen);          /* 아직 켜져 있다 */
finishLockedTurn('src');                          /* 무음 타이머 만료 → 확정 */
t('c_no_double', translateCalls.length - before); /* 한 번 */
endSR();                                          /* 겹쳐 온 onend */
t('c_no_double_end', translateCalls.length - before);
runAll();
t('c_locked_off', lockedListen);                  /* v121: 확정하면 꺼진다 */
t('c_label', micLockLabel.textContent);
t('c_timers_empty', timers.length);

var before2 = translateCalls.length;
micLockBtn.click();                               /* 다시 켜고 */
feed('세 번째 문장', true);
runNext();                                        /* 타이머가 먼저 */
t('c_timer_translate', translateCalls.length - before2);
finishLockedTurn('src');                          /* 겹쳐 온 onend — 이미 꺼져 있어 아무 것도 안 한다 */
t('c_no_double2', translateCalls.length - before2);
runAll();

/* ================= ④ 한쪽만 켜진다 — 아래 🔒 를 켜면 위 켜놓기가 정리 ================= */
micLockBtn.click();                               /* 위 패널을 켜 둔 상태에서 */
t('d0_locked', lockedListen);
var srBefore = srInstances.length;
micLockBtn2.click();
t('d_which', which);
t('d_locked', lockedListen);
t('d_src_label', micLockLabel.textContent);
t('d_tgt_label', micLockLabel2.textContent);
t('d_src_box_on', !!$('micLockBox').classList.contains('on'));
t('d_tgt_box_on', !!$('micLockBox2').classList.contains('on'));
t('d_new_sr', srInstances.length - srBefore);
t('d_prev_aborted', srInstances[srBefore - 1].aborted);

/* 아래 패널 문장 → 위(한국어)로 번역 */
var qBefore = translateQCalls.length;
feed('hello there', true);
t('d_out_foreign', out.textContent);
runNext();                                        /* 확정 */
t('d_q_n', translateQCalls.length - qBefore);
t('d_q_args', translateQCalls.length > qBefore ? translateQCalls[qBefore] : null);
t('d_top_text', input.value);
runAll();
t('d_after_locked', lockedListen);                /* v121: 한 문장 끝 → 꺼진다 */
t('d_after_label2', micLockLabel2.textContent);
t('d_after_box2', !!$('micLockBox2').classList.contains('on'));
t('d_which2', which);

/* 같은 버튼을 다시 누르면 다시 켜지고, 한 번 더 누르면 꺼진다 */
micLockBtn2.click();
t('d_reon', lockedListen);
micLockBtn2.click();
t('d_off_locked', lockedListen);
t('d_off_label2', micLockLabel2.textContent);
t('d_off_box2', !!$('micLockBox2').classList.contains('on'));

/* ================= ⑤ Whisper 환각 문구는 번역하지 않는다 ================= */
t('e_hall1', isWhisperHallucination('우와 나왔다 나왔다'));
t('e_hall2', isWhisperHallucination('I love you!'));
t('e_hall3', isWhisperHallucination('MBC 뉴스'));
t('e_hall4', isWhisperHallucination('자막 제공'));
t('e_hall5', isWhisperHallucination('구독과 좋아요'));
t('e_hall6', isWhisperHallucination('시청해주셔서 감사합니다'));
t('e_hall7', isWhisperHallucination('  Thank you for watching.  '));
t('e_real1', isWhisperHallucination('오늘 날씨 좋다'));
t('e_real2', isWhisperHallucination('I love you too'));
t('e_real3', isWhisperHallucination('MBC 뉴스가 끝났어요'));
t('e_real4', isWhisperHallucination('자막'));
t('e_real5', isWhisperHallucination(''));
t('e_real6', isWhisperHallucination('구독과 좋아요 눌러 주세요'));

/* 실제 finishListenTranslation 에서 걸러지는지 */
var tc = translateCalls.length;
heard = true; input.value = 'MBC 뉴스';
finishListenTranslation('src');
t('e_src_hall', translateCalls.length - tc);
heard = true; input.value = '오늘 몇 시예요';
finishListenTranslation('src');
t('e_src_real', translateCalls.length - tc);

var qc = translateQCalls.length;
heard = true; tgtSpeechBuf = 'I love you';
finishListenTranslation('tgt');
t('e_tgt_hall', translateQCalls.length - qc);
heard = true; tgtSpeechBuf = 'good morning';
finishListenTranslation('tgt');
t('e_tgt_real', translateQCalls.length - qc);

JSON.stringify(r);
'''

WIRING = '\n'.join([
    func_src(html, 'clearMicLock'),
    func_src(html, 'stopRecog'),
    lock_block,
    grab124('v150 partial commit'),   # v150: 인식기 마무리를 기다리지 않고 조각으로 바로 번역
    func_src(html, 'startListen'),
    func_src(html, 'finishListenTranslation'),
    func_src(html, 'stopListen'),
    grab124('v124 hold release'),      # v124: startLockedListen 이 holdEnd 로 누르고 말하기를 먼저 끝낸다
    lock_handlers,
])

HOLD_MS = int(re.search(r'HOLD_SILENCE_MS = (\d+)', html).group(1))

js = (HARNESS + '\nvar HOLD_SILENCE_MS = %d;\n' % HOLD_MS) + '\n' + paint_block + '\n' + state_block + '\n' + WIRING + '\n' + TESTS

if os.environ.get('LOCK_V117_DUMP'):
    open(os.environ['LOCK_V117_DUMP'], 'w', encoding='utf-8').write(js)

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


print('lock v117 검사 —', path)

# ① 대기 0.5초
check('a_sr_n', got.get('a_sr_n') == 1, repr(got.get('a_sr_n')))
check('a_locked', got.get('a_locked') is True, repr(got.get('a_locked')))
check('a_label_src', got.get('a_label_src') == '⏹ 멈추기', repr(got.get('a_label_src')))
check('a_label_tgt', got.get('a_label_tgt') == '🔒 켜놓기', repr(got.get('a_label_tgt')))
check('a_silence_src', got.get('a_silence_src') == 500, repr(got.get('a_silence_src')))
check('a_input', got.get('a_input') == '안녕하세요', repr(got.get('a_input')))
check('a_delays_500', got.get('a_delays_500') == [500], repr(got.get('a_delays_500')))
check('a_translate_n', got.get('a_translate_n') == 1, repr(got.get('a_translate_n')))
check('a_translate_arg', got.get('a_translate_arg') is True, repr(got.get('a_translate_arg')))
check('a_after_locked', got.get('a_after_locked') is False, 'v121: 한 문장 끝 → 켜놓기가 꺼진다')
check('a_after_label', got.get('a_after_label') == '🔒 켜놓기', repr(got.get('a_after_label')))
check('a_after_box', got.get('a_after_box') is False, '🔒 박스 표시도 꺼진다')
check('a_after_heard', got.get('a_after_heard') is False, repr(got.get('a_after_heard')))
check('a_after_input', got.get('a_after_input') == '안녕하세요', '문장은 화면에 남는다')
check('a_after_delays', got.get('a_after_delays') == [], 'v121: 다시 듣기 타이머 없음')
check('a_sr_n2', got.get('a_sr_n2') == 1, 'v121: 확정 뒤 새 듣기 없음')
check('a_sr1_aborted', got.get('a_sr1_aborted') is True, repr(got.get('a_sr1_aborted')))
check('a_relocked', got.get('a_relocked') is True, '다시 눌러 새 문장')
check('a_relabel', got.get('a_relabel') == '⏹ 멈추기', repr(got.get('a_relabel')))
check('a_rsr', got.get('a_rsr') == 2, repr(got.get('a_rsr')))
check('a_no_accum', got.get('a_no_accum') == '두', repr(got.get('a_no_accum')))

# ② 대기 2초
check('b_delays_2000', got.get('b_delays_2000') == [2000], repr(got.get('b_delays_2000')))
check('b_translate_n', got.get('b_translate_n') == 2, repr(got.get('b_translate_n')))
check('b_after_locked', got.get('b_after_locked') is False, 'v121: 꺼진다')
check('b_after_delays', got.get('b_after_delays') == [], repr(got.get('b_after_delays')))
check('b_now_text', got.get('b_now_text') is True, repr(got.get('b_now_text')))
check('b_silence_2000', got.get('b_silence_2000') == 2000, repr(got.get('b_silence_2000')))
check('b2_after_locked', got.get('b2_after_locked') is False, 'v121: 꺼진다')
check('b2_timers', got.get('b2_timers') == 0, repr(got.get('b2_timers')))

# ③ 겹쳐도 한 번
check('c_onend_translate', got.get('c_onend_translate') == 0,
      'v120: onend 로 곧바로 번역하지 않는다')
check('c_no_double', got.get('c_no_double') == 1, '타이머가 확정하면 한 번')
check('c_no_double_end', got.get('c_no_double_end') == 1, 'onend 가 겹쳐 와도 한 번')
check('c_after_onend_locked', got.get('c_after_onend_locked') is True, 'onend 만으로는 꺼지지 않는다')
check('c_locked_off', got.get('c_locked_off') is False, 'v121: 확정하면 꺼진다')
check('c_label', got.get('c_label') == '🔒 켜놓기', repr(got.get('c_label')))
check('c_timers_empty', got.get('c_timers_empty') == 0, repr(got.get('c_timers_empty')))
check('c_timer_translate', got.get('c_timer_translate') == 1, repr(got.get('c_timer_translate')))
check('c_no_double2', got.get('c_no_double2') == 1, '타이머 뒤 onend 가 와도 번역은 한 번')

# ④ 한쪽만
check('d0_locked', got.get('d0_locked') is True, '위 패널을 켜 둔 상태에서')
check('d_which', got.get('d_which') == 'tgt', repr(got.get('d_which')))
check('d_locked', got.get('d_locked') is True, repr(got.get('d_locked')))
check('d_src_label', got.get('d_src_label') == '🔒 켜놓기', repr(got.get('d_src_label')))
check('d_tgt_label', got.get('d_tgt_label') == '⏹ 멈추기', repr(got.get('d_tgt_label')))
check('d_src_box_on', got.get('d_src_box_on') is False, repr(got.get('d_src_box_on')))
check('d_tgt_box_on', got.get('d_tgt_box_on') is True, repr(got.get('d_tgt_box_on')))
check('d_new_sr', got.get('d_new_sr') == 1, repr(got.get('d_new_sr')))
check('d_prev_aborted', got.get('d_prev_aborted') is True, '위 패널 인식기는 정리됐다')
check('d_out_foreign', got.get('d_out_foreign') == 'hello there', repr(got.get('d_out_foreign')))
check('d_q_n', got.get('d_q_n') == 1, repr(got.get('d_q_n')))
check('d_q_args', got.get('d_q_args') == ['hello there', 'en', 'ko', True], repr(got.get('d_q_args')))
check('d_top_text', got.get('d_top_text') == '번역:hello there', repr(got.get('d_top_text')))
check('d_after_locked', got.get('d_after_locked') is False, 'v121: 아래 패널도 한 문장이면 꺼진다')
check('d_after_label2', got.get('d_after_label2') == '🔒 켜놓기', repr(got.get('d_after_label2')))
check('d_after_box2', got.get('d_after_box2') is False, repr(got.get('d_after_box2')))
check('d_reon', got.get('d_reon') is True, '다시 누르면 켜진다')
check('d_which2', got.get('d_which2') == 'tgt', repr(got.get('d_which2')))
check('d_off_locked', got.get('d_off_locked') is False, repr(got.get('d_off_locked')))
check('d_off_label2', got.get('d_off_label2') == '🔒 켜놓기', repr(got.get('d_off_label2')))
check('d_off_box2', got.get('d_off_box2') is False, repr(got.get('d_off_box2')))

# ⑤ 환각
for key in ['e_hall1', 'e_hall2', 'e_hall3', 'e_hall4', 'e_hall5', 'e_hall6', 'e_hall7']:
    check(key, got.get(key) is True, repr(got.get(key)))
for key in ['e_real1', 'e_real2', 'e_real3', 'e_real4', 'e_real5', 'e_real6']:
    check(key, got.get(key) is False, repr(got.get(key)))
check('e_src_hall', got.get('e_src_hall') == 0, '위 패널 환각은 번역 안 함')
check('e_src_real', got.get('e_src_real') == 1, repr(got.get('e_src_real')))
check('e_tgt_hall', got.get('e_tgt_hall') == 0, '아래 패널 환각은 번역 안 함')
check('e_tgt_real', got.get('e_tgt_real') == 1, repr(got.get('e_tgt_real')))


# ---------------------------------------------------------------- 정적 검사
onresult_block = block_between("        if(isLocked && heard && curTxt){", "        pristine = false; autoGrow();")
onend_block = block_between("      r.onend = function(){", "      // 앱(Whisper)은 무음이 이만큼")


def lock_handler(w):
    i = html.index("\n  if(micLockBtn" + ('' if w == 'src' else '2') + "){\n    micLockBtn" + ('' if w == 'src' else '2') + ".addEventListener")
    return html[i:i + 700]


check('src_onend_no_finalize', 'finishLockedTurn(w);' not in onend_block,
      'v120: onend 는 곧바로 확정하지 않는다 (대기속도를 기다린다)')
check('src_onend_keep_timer', 'keepLockSilenceTimer(w)' in onend_block,
      'v120: 걸린 무음 타이머를 그대로 둔다')
check('src_onend_restart', 'startListen(w || \'src\', true, true)' in onend_block,
      'v120: 이어지는 말을 계속 받아 적는다 (누적)')
check('src_onresult_arm', 'armLockSilenceTimer(w)' in onresult_block,
      '말이 갱신될 때마다 대기속도로 타이머를 다시 건다')
check('src_no_autoclose', 'clearMicLock' not in onresult_block and 'stopListen' not in onresult_block,
      'v121: 말이 갱신될 때는 끄지 않는다 (끄는 건 확정할 때)')
finish_block = func_src(html, 'finishLockedTurn')
check('src_finish_off_lock', 'clearMicLock();' in finish_block, 'v121: 확정하면 켜놓기를 끈다')
check('src_finish_no_restart', 'startListen(' not in finish_block and 'LOCK_RESTART_MS' not in html,
      'v121: 확정 뒤 다시 듣기로 재시작하지 않는다')
check('src_whisper_wait', "var holdSilMs = (w === 'tgt') ? GATHER_MS_2 : GATHER_MS;" in html,
      'Whisper 무음시간도 패널 대기속도')
check('src_hold_silence', HOLD_MS == 12000 and 'holdSilMs = HOLD_SILENCE_MS' in html,
      'v121: 누르고 있는 동안은 무음 12초 (v184)')
check('src_lock_handlers', 'startLockedListen' in lock_handler('src')
      and 'startLockedListen' in lock_handler('tgt'), '🔒 버튼이 상호 배제를 거친다')
check('src_final_guard', html.count('isWhisperHallucination(') >= 3,
      '번역 직전에 환각 문구를 거른다')

if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
