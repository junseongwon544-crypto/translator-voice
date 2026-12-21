# -*- coding: utf-8 -*-
"""v121 검사 — 손으로 '누르고 말하기' (준 요청 2026-12-15).

준 요청: "누르고 말하기는 누르고 있는 동안 말이 끊기지 않고, 버튼을 떼자마자 번역되게."

v121 동작
  · 누르고 있는 동안(holding = lockedListen 없음 + pointerHolding)에는 무음으로 문장을 끝내지 않는다.
    앱(Whisper)에는 AND.setSilenceMs(8000 = WhisperSpeech.MAX_MS)을 넘겨 '손을 뗄 때'만 문장이 끝난다.
  · 웹·안드로이드 인식기의 onend 가 와도 50ms 안에 startListen(w, false, true) 로 이어 듣는다(누적).
  · 손을 떼면(pointerup → stopListen → recog.stop() → onend) 대기속도를 기다리지 않고 곧바로 번역한다.
  · 켜놓기(대기속도만큼 조용하면 꺼지고 번역)와 자동 대화 모드 값은 그대로다.

index.html 안의 블록·함수를 그대로 떼어 QuickJS 로 실행한다(가짜 타이머·가짜 인식기·가짜 DOM).

  python3 tests/hold_v121.py [index.html 경로]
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


def grab116(tag):
    return grab('v116 ' + tag)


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
lock_block = grab('v117 lock helpers')
lock120_block = grab('v120 lock silence')
lock_handlers = block_between("\n  if(micLockBtn){\n    micLockBtn.addEventListener('click'",
                              "\n  // ---- 자동 대화 모드")

HOLD_MS = int(re.search(r'HOLD_SILENCE_MS = (\d+)', html).group(1))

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
function pendingDelays(){
  var a = [];
  for(var i = 0; i < timers.length; i++) a.push({ due: timers[i].due, left: timers[i].due - __now });
  a.sort(function(x, y){ return x.due - y.due; });
  var out = [];
  for(var k = 0; k < a.length; k++) out.push(a[k].left);
  return out;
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
var GATHER_MS = 2000, GATHER_MS_2 = 2000;
var sl = 'ko', tl = 'en', autoRead = false, dialogOn = false, pristine = true;
var recog = null, listening = false, which = null, holdTimer = null;
var baseText = '', lockedListen = false, lockSilenceTimer = null, pointerHolding = false;
var heard = false, tgtSpeechBuf = '', lockTurn = false;
var AND = { sr: true, setSilenceMs: function(ms){ silenceCalls.push(ms); } };
function useApp(){ AND = { sr: true, setSilenceMs: function(ms){ silenceCalls.push(ms); } }; }
function useWeb(){ AND = { setSilenceMs: function(ms){ silenceCalls.push(ms); } }; }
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
function endSR(){ var s = lastSR(); if(s && s.onend) s.onend(); }

var r = {};
function t(name, got){ r[name] = got; }
'''

TESTS = r'''
/* =============== ① 누르고 있는 동안 — 앱에 무음 8초를 넘긴다 =============== */
useApp();
GATHER_MS = 2000; GATHER_MS_2 = 2000;
var sr0 = srInstances.length;
micBtn.fire('pointerdown');
t('a_holding', pointerHolding);
advance(120);                                  /* 120ms 뒤 듣기 시작 (v116 그대로) */
t('a_sr', srInstances.length - sr0);
t('a_silence', silenceCalls[silenceCalls.length - 1]);   /* 8000 */
t('a_locked', lockedListen);
feed('첫 말', true);
t('a_input', input.value);
t('a_no_wait_timer', pendingDelays());         /* holding 은 대기속도 타이머를 걸지 않는다 */

/* =============== ② 누르고 있는 중 onend — 50ms 안에 이어 듣고 누적 =============== */
var tr0 = translateCalls.length;
var sr1 = srInstances.length;
endSR();
t('b_tr', translateCalls.length - tr0);        /* 아직 번역 없음 */
t('b_restart_timer', pendingDelays());         /* 50ms */
advance(50);
t('b_new_sr', srInstances.length - sr1);       /* 하나 새로 — 이어 듣기 */
t('b_keep_silence', silenceCalls[silenceCalls.length - 1]);
t('b_kept_text', baseText);                    /* 누적 유지 */
feed('이어서 말함', true);
t('b_accum', input.value);

/* =============== ③ 손을 떼면 — 대기시간 없이 곧바로 번역 =============== */
var tr1 = translateCalls.length;
micBtn.fire('pointerup');
t('c_holding_off', pointerHolding);
t('c_stopped', !!(lastSR().stopped || lastSR().aborted));   /* v150: 인식기를 그 자리에서 닫는다 */
endSR();                                       /* srFinal → srEnd */
t('c_tr', translateCalls.length - tr1);        /* 1 */
t('c_tr_text', translateCalls.length > tr1 ? translateCalls[tr1][0] : null);
t('c_timers', pendingDelays());                /* 기다리는 타이머 없음 */
t('c_no_wait', 1);                             /* advance 없이 바로 번역됐다 */

/* =============== ④ 켜놓기·자동 대화 모드 값은 그대로 =============== */
useWeb();
heard = false; input.value = '';
micLockBtn.click();                            /* 켜놓기 */
t('d_lock_silence', silenceCalls[silenceCalls.length - 1]);   /* 대기속도 그대로 (2000) */
t('d_lock_on', lockedListen);
var trd = translateCalls.length;
feed('켜놓기 문장', true);                       /* 말이 있어야 무음 타이머가 걸린다 */
t('d_lock_timer', pendingDelays());
advance(2000);                                 /* 조용하면 꺼지고 번역 (v121) */
t('d_lock_off', lockedListen);
t('d_lock_tr', translateCalls.length - trd);

JSON.stringify(r);
'''

WIRING = '\n'.join([
    func_src(html, 'clearMicLock'),
    func_src(html, 'stopRecog'),
    lock_block,
    lock120_block,
    grab('v150 partial commit'),      # v150: 인식기 마무리를 기다리지 않고 조각으로 바로 번역
    func_src(html, 'startListen'),
    func_src(html, 'finishListenTranslation'),
    func_src(html, 'stopListen'),
    grab('v124 hold release'),
    lock_handlers,
])

js = (HARNESS + '\nvar HOLD_SILENCE_MS = %d;\n' % HOLD_MS) + paint_block + '\n' + state_block + '\n' + WIRING + '\n' + TESTS

if os.environ.get('HOLD_V121_DUMP'):
    open(os.environ['HOLD_V121_DUMP'], 'w', encoding='utf-8').write(js)

ctx = quickjs.Context()
got = json.loads(ctx.eval(js))

fails = []
checks = [0]


def waits(v):
    # v124: 누르고 있는 동안에는 15초 안전장치 타이머가 함께 걸린다 — 그 밖의 대기 타이머만 본다
    return [d for d in (v or []) if d < 14000]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-22s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-22s %s' % (name, detail))


print('hold v121 검사 —', path)

# ①
check('a_holding', got.get('a_holding') is True, 'pointerdown 이 holding 을 켠다')
check('a_sr', got.get('a_sr') == 1, repr(got.get('a_sr')))
check('a_silence', got.get('a_silence') == HOLD_MS and HOLD_MS == 12000,
      '누르고 있는 동안 무음 %dms (v184: 12초)' % HOLD_MS)
check('a_locked', got.get('a_locked') is False, 'holding 은 켜놓기가 아니다')
check('a_input', got.get('a_input') == '첫 말', repr(got.get('a_input')))
check('a_no_wait_timer', waits(got.get('a_no_wait_timer')) == [], 'holding 은 대기속도 타이머를 걸지 않는다 (15초 안전장치 제외)')

# ②
check('b_tr', got.get('b_tr') == 0, '누르고 있는 중에는 번역하지 않는다')
check('b_restart_timer', waits(got.get('b_restart_timer')) == [50], repr(got.get('b_restart_timer')))
check('b_new_sr', got.get('b_new_sr') == 1, '50ms 안에 이어 듣는다')
check('b_keep_silence', got.get('b_keep_silence') == HOLD_MS, '이어 듣기도 무음 %dms' % HOLD_MS)
check('b_kept_text', got.get('b_kept_text') == '첫 말', '적은 말을 잃지 않는다')
check('b_accum', got.get('b_accum') == '첫 말 이어서 말함', repr(got.get('b_accum')))

# ③
check('c_holding_off', got.get('c_holding_off') is False, 'pointerup 이 holding 을 끝낸다')
check('c_stopped', got.get('c_stopped') is True, 'v150: 손을 떼면 인식기를 닫고 지금까지의 말로 번역')
check('c_tr', got.get('c_tr') == 1, '떼면 바로 한 번 번역')
check('c_tr_text', got.get('c_tr_text') is True, repr(got.get('c_tr_text')))
check('c_timers', got.get('c_timers') == [], '기다리는 타이머 없음 — 대기시간을 기다리지 않는다')

# ④
check('d_lock_silence', got.get('d_lock_silence') == 2000, '켜놓기는 화면 대기속도 그대로')
check('d_lock_on', got.get('d_lock_on') is True, repr(got.get('d_lock_on')))
check('d_lock_timer', got.get('d_lock_timer') == [2000], repr(got.get('d_lock_timer')))
check('d_lock_off', got.get('d_lock_off') is False, 'v121: 조용하면 꺼지고 번역')
check('d_lock_tr', got.get('d_lock_tr') == 1, repr(got.get('d_lock_tr')))

# ---------- 소스 ----------
start_block = func_src(html, 'startListen')
onend_block = block_between("      r.onend = function(){", "      // 앱(Whisper)은 무음이 이만큼")
check('src_hold_const', 'var HOLD_SILENCE_MS = 12000;' in html, 'HOLD_SILENCE_MS = 12000 (v184)')
check('src_hold_branch', 'if(!isLocked && pointerHolding) holdSilMs = HOLD_SILENCE_MS;' in start_block,
      '누르고 있는 동안에만 8초를 넘긴다')
check('src_lock_unchanged', "var holdSilMs = (w === 'tgt') ? GATHER_MS_2 : GATHER_MS;" in start_block
      and "AND.setSilenceMs(holdSilMs)" in start_block, '그 밖에는 패널 대기속도 그대로')
check('src_hold_restart', "startListen(w || 'src', false, true)" in onend_block and '}, 50);' in onend_block,
      'holding onend → 50ms 뒤 이어 듣기(누적)')
check('src_pointerup', "btn.addEventListener('pointerup'" in html
      and "holdEnd('pointerup')" in func_src(html, 'wireMic')
      and 'stopListen();' in grab('v124 hold release'),
      '떼면 holdEnd → stopListen → onend 에서 곧바로 번역')
check('src_dialog_same', 'AND.setSilenceMs(dialogSilenceMs())' in html, '자동 대화 모드 값은 그대로')

kt = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'),
          encoding='utf-8').read()
ws = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/WhisperSpeech.kt'),
          encoding='utf-8').read()
check('src_kt_cap', 'coerceIn(300, WhisperSpeech.MAX_MS)' in kt, '앱이 8초를 받아들인다')
check('src_kt_max', 'internal const val MAX_MS = 35_000' in ws, 'WhisperSpeech.MAX_MS 공개 (v184: 35초)')

print()
if fails:
    print('실패 %d / %d' % (len(fails), checks[0]), fails)
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
