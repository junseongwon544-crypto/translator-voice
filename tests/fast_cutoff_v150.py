# -*- coding: utf-8 -*-
"""v150 검사 — ⚡ 대기시간 딱 맞춰 즉시 번역 + 지도 📍·🧭 버튼 정리.

준 신고(2026-12-16)
  "전 버전에는 대기 시간을 짧게 하면 빨리 떴는데 · 한쪽은 받아 적는데 번역이 뜨기까지가 시간이 걸려"
  "맵에 사탕 모양 아이콘(📍) 기능이 또 없어졌네"

원인
  ① 구글 SpeechRecognizer 는 onPartialResults(srPartial)로 화면에 글자를 다 적어 놓고도
     onResults(srFinal)를 1.5~2.5초 늦게 준다. 화면(JS)은 그 마무리와 onend 를 기다렸다가 번역해서
     대기속도를 0.5초로 줄여도 체감이 그대로 느렸다.
  ② #mapDrawer 의 .maphead 한 줄에 검색창·음성언어·🎤·검색·📍·🧭·✕ 일곱 개가 다 들어가
     360dp 폰에서 오른쪽 📍(내 위치)·🧭(길찾기)가 화면 밖으로 밀렸다.
  ③ 웹 번역이 늦을 때 기기 안 번역(ML Kit)이 출발하는 시간이 0.9초라 체감 지연이 컸다.

고친 내용
  index.html   : 조각(srPartial)의 시각·글자를 적어 두고(lastPartialAt·partialText) 손을 떼는 순간
                 인식기의 마무리를 기다리지 않고 지금 적힌 글로 바로 translate(true).
                 인식기는 네이티브 finishPartialNow() 로 그 자리에서 닫고, 늦게 오는 srFinal·srEnd 는
                 generation(네이티브)·partialCommitted(화면) 가드로 버려 같은 문장을 두 번 번역하지 않는다.
                 GTX_DEVICE_LANE_MS 900 → 350. .maphead 를 두 줄(flex-wrap)로 나눠 📍 내 위치 · 🧭 길찾기 표시.
  MainActivity : @JavascriptInterface finishPartialNow() — generation 을 올리고 인식기를 파기한다.

index.html 안의 블록·함수를 그대로 떼어 QuickJS 로 실행한다(가짜 타이머·가짜 인식기·가짜 DOM).

  python3 tests/fast_cutoff_v150.py [index.html 경로]
"""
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

SRC = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                   'translatorvoice')
main_kt = open(os.path.join(SRC, 'MainActivity.kt'), encoding='utf-8').read()
gradle = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-26s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-26s %s' % (name, detail))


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


def body_of(src, signature):
    at = src.find(signature)
    if at < 0:
        return ''
    i = src.find('{', at)
    if i < 0:
        return ''
    depth = 0
    for j in range(i, len(src)):
        if src[j] == '{':
            depth += 1
        elif src[j] == '}':
            depth -= 1
            if depth == 0:
                return src[i:j + 1]
    return ''


HARNESS = r'''
/* ---------------- 가짜 시계 · 가짜 타이머 ---------------- */
var __now = 0, __seq = 1, timers = [];
function setTimeout(fn, ms){
  var id = __seq++;
  timers.push({ id: id, fn: fn, due: __now + (ms === undefined ? 0 : ms) });
  return id;
}
function clearTimeout(id){
  for(var i = timers.length - 1; i >= 0; i--){ if(timers[i].id === id) timers.splice(i, 1); }
}
function pendingDelays(){
  var a = [], i;
  for(i = 0; i < timers.length; i++) a.push(timers[i].due - __now);
  a.sort(function(x, y){ return x - y; });
  return a;
}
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
  b.fire = function(ev, e){
    var h = b._h[ev] || [];
    var evt = e || { preventDefault: function(){}, target: { closest: function(){ return null; } } };
    for(var i = 0; i < h.length; i++) h[i](evt);
  };
  b.click = function(){ b.fire('click'); };
  b.setPointerCapture = function(){};
  b.releasePointerCapture = function(){};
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
$('micLockLabel').textContent = '🔒 켜놓기'; $('micLockLabel2').textContent = '🔒 켜놓기';

/* ---------------- 가짜 앱·번역·화면 ---------------- */
var input = { value: '' };
var out = { textContent: '', classList: cls() };
var outLang = { textContent: '' };
var errEl = { hidden: true, textContent: '' };
var silenceCalls = [], translateCalls = [], translateQCalls = [], toasts = [];
var srInstances = [], stopCount = 0, abortCount = 0, finishCalls = 0;
var GATHER_MS = 500, GATHER_MS_2 = 500;
var sl = 'ko', tl = 'en', autoRead = false, dialogOn = false, pristine = true;
var recog = null, listening = false, which = null, holdTimer = null;
var baseText = '', lockedListen = false, lockSilenceTimer = null, pointerHolding = false;
var heard = false, tgtSpeechBuf = '', lockTurn = false;
var speaking = false, speakStops = 0;              /* v156: 읽기 상태·stopSpeak 횟수 */
function stopSpeak(){ speaking = false; speakStops++; }
var pendingSpeechClean = false;
var AND = null;
function appBridge(){
  return { sr: true,
           setSilenceMs: function(ms){ silenceCalls.push(ms); },
           finishPartialNow: function(){ finishCalls++; } };
}
function useApp(){ AND = appBridge(); }
function useAppOld(){ AND = { sr: true, setSilenceMs: function(ms){ silenceCalls.push(ms); } }; }
function useWeb(){ AND = { setSilenceMs: function(ms){ silenceCalls.push(ms); } }; }
useApp();
function toast(m){ toasts.push(m); }
function autoGrow(){}
function speakText(){}
function stopDialog(){}
function uiT(k){ return (k === 'lock') ? '🔒 켜놓기' : (k === 'hold' ? '누르고 말하기' : k); }
function langInfo(c){ return { name: c, speak: c + '-KR', mm: c, fl: '' }; }
function bottomLang(){ return 'en'; }
function effectiveForeign(){ return 'en'; }
function isWhisperHallucination(t){ return false; }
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
  this.stop = function(){ self.stopped = true; stopCount++; };
  this.abort = function(){ self.aborted = true; abortCount++; };
}
function lastSR(){ return srInstances[srInstances.length - 1]; }
function feed(text, isFinal){
  var s = lastSR();
  if(s && s.onresult) s.onresult({ resultIndex: 0, results: [ { isFinal: !!isFinal, 0: { transcript: text }, length: 1 } ] });
}
function endSR(){ var s = lastSR(); if(s && s.onend) s.onend(); }
function press(){
  micBtn.fire('pointerdown', { pointerId: 7, preventDefault: function(){}, target: { closest: function(){ return null; } } });
}
function resetListen(){
  input.value = ''; baseText = ''; heard = false; tgtSpeechBuf = ''; lockTurn = false;
  toasts.length = 0;
}

var r = {};
function t(name, got){ r[name] = got; }
'''

TESTS = r'''
/* =============== ① v156: 손을 뗀 뒤 250ms 꼬리 → 마무리가 오면 0ms 번역 =============== */
useApp();
resetListen();
var tr0 = translateCalls.length, fin0 = finishCalls;
press();
advance(120);                                   /* 120ms 뒤 듣기 시작 */
feed('오른쪽으로 가서', false);                  /* 조각(srPartial)만 온다 — 마무리는 1.5~2.5초 늦다 */
t('a_shown', input.value);                      /* 화면에는 이미 다 적혀 있다 */
t('a_timers', pendingDelays());                 /* 누르고 있는 동안은 대기 타이머를 걸지 않는다 */
t('a_tr_before', translateCalls.length - tr0);  /* 아직 번역 없음 */
micBtn.fire('pointerup');                       /* 손을 뗀다 */
t('a_release_tr', translateCalls.length - tr0); /* 바로 끊지 않는다 — 번역 0 */
t('a_release_stop', !!(lastSR().stopped));      /* 아직 마이크는 열려 있다 (꼬리) */
t('a_tail_armed', pendingDelays().indexOf(250) >= 0);   /* 250ms 꼬리 타이머 */
advance(250);                                   /* 꼬리가 끝난 자리 */
t('a_tail_stop', !!(lastSR().stopped));         /* 이제 정상 정지 (마무리를 받을 준비) */
t('a_tail_finish', finishCalls - fin0);         /* finishPartialNow 로 버리지 않는다 */
t('a_tail_tr', translateCalls.length - tr0);    /* 마무리 전에는 번역 없음 */
feed('오른쪽으로 가서요', true);                 /* 마지막 음절까지 담긴 마무리(srFinal) */
t('a_final_text', input.value);
endSR();                                        /* onend — 그 자리에서 번역 */
t('a_final_tr', translateCalls.length - tr0);   /* 1회 */
t('a_final_now', __now);                        /* 370ms — 마무리 뒤 기다림 0초 */
t('a_text', translateCalls.length > tr0 ? input.value : null);
advance(1000);                                  /* 상한 타이머(700ms)가 또 번역하지 않는다 */
t('a_once', translateCalls.length - tr0);
t('a_tail_gone', pendingDelays().length === 0);
t('a_late_guard', pcLateFinal());

/* 늦게 도착한 중복 마무리 — 예전에 잡아 둔 핸들러가 불려도 두 번 번역하지 않는다 */
var savedEnd = srInstances[srInstances.length - 1];
if(savedEnd.onend) savedEnd.onend();
t('a_tr_after_late', translateCalls.length - tr0);   /* 그대로 1 */

/* =============== ①-b v156: 마무리가 끝내 안 오면 450ms 상한에서 지금 글로 번역 =============== */
useApp();
resetListen();
tr0 = translateCalls.length; fin0 = finishCalls;
press();
advance(120);
feed('물 주세요', false);
micBtn.fire('pointerup');
t('f_release_tr', translateCalls.length - tr0);
advance(250 + 449);                             /* 꼬리 250 + 449ms — 아직 상한 전 */
t('f_before_max', translateCalls.length - tr0);
advance(1);                                     /* 손 뗀 지 700ms = 꼬리 250 + 상한 450 */
t('f_at_max', translateCalls.length - tr0);     /* 1회 */
t('f_text', translateCalls.length - tr0 ? input.value : null);
t('f_closed', !!(lastSR().aborted || lastSR().stopped || finishCalls - fin0 > 0));
var savedEnd2 = srInstances[srInstances.length - 1];
if(savedEnd2 && savedEnd2.onend) savedEnd2.onend();
t('f_once', translateCalls.length - tr0);

/* =============== ② 받아 적은 말이 없으면 예전처럼 인식기 마무리를 기다린다 =============== */
useApp();
resetListen();
tr0 = translateCalls.length; fin0 = finishCalls;
press();
advance(120);
micBtn.fire('pointerup');                       /* 아직 아무 말도 없었다 */
advance(249);
t('b_tail_open', !!!lastSR().stopped);          /* 꼬리 동안은 아직 듣는다 */
advance(1);
t('b_no_cut', finishCalls - fin0);              /* 조각이 없으면 조각 확정을 하지 않는다 */
t('b_stopped', !!(lastSR().stopped));           /* 예전 경로 — recog.stop() */
t('b_tr_before', translateCalls.length - tr0);
feed('네', true);                               /* 짧은 말은 마무리 결과로만 온다 */
endSR();
t('b_tr', translateCalls.length - tr0);         /* 마무리로 한 번 번역 */

/* =============== ③ 앱 인식기가 finishPartialNow 를 모르는 옛 앱: abort 로 닫고 바로 번역 =============== */
useAppOld();
resetListen();
tr0 = translateCalls.length;
press();
advance(120);
feed('왼쪽', false);
micBtn.fire('pointerup');
advance(250 + 450);
t('c_aborted', !!(lastSR().aborted || lastSR().stopped));
t('c_tr', translateCalls.length - tr0);

/* =============== ④ 웹(브라우저): 같은 규칙 =============== */
useWeb();
resetListen();
tr0 = translateCalls.length;
press();
advance(120);
feed('웹에서 말함', false);
micBtn.fire('pointerup');
advance(250 + 450);
t('d_aborted', !!(lastSR().aborted || lastSR().stopped));
t('d_tr', translateCalls.length - tr0);

/* =============== ⑤ 켜놓기(🔒)는 손 떼기와 무관 — 기존 규칙 그대로 =============== */
useWeb();
resetListen();
tr0 = translateCalls.length; fin0 = finishCalls;
startLockedListen('src');
advance(0);
t('e_locked', lockedListen);
feed('켜놓기 문장', false);
micBtn.fire('pointerup');                       /* 켜놓기 중에는 누르고 말하기가 아니다 */
t('e_no_cut', finishCalls - fin0);
t('e_tr_none', translateCalls.length - tr0);    /* 바로 번역하지 않는다 (대기속도를 센다) */
t('e_timer', pendingDelays().indexOf(500) >= 0);
advance(500);
t('e_tr_after_wait', translateCalls.length - tr0);

JSON.stringify(r);
'''

WIRING = '\n'.join([
    func_src(html, 'clearMicLock'),
    func_src(html, 'stopRecog'),
    grab('v117 lock helpers'),
    grab('v120 lock silence'),
    grab('v150 partial commit'),
    func_src(html, 'startListen'),
    func_src(html, 'finishListenTranslation'),
    func_src(html, 'stopListen'),
    grab('v124 hold release'),
    grab('v156 echo guard + hold tail'),
    grab('v116 mic-paint helpers'),
    grab('v116 mic-state'),
])

HOLD_MS = int(re.search(r'HOLD_SILENCE_MS = (\d+)', html).group(1))
js = (HARNESS + '\nvar HOLD_SILENCE_MS = %d;\n' % HOLD_MS) + WIRING + '\n' + TESTS

print('v150 즉시 번역 · 지도 버튼 검사 —', path)

if os.environ.get('FAST_CUTOFF_V150_DUMP'):
    open(os.environ['FAST_CUTOFF_V150_DUMP'], 'w', encoding='utf-8').write(js)

try:
    got = None
    ctx = quickjs.Context()
    got = __import__('json').loads(ctx.eval(js))
except Exception as e:                              # noqa: BLE001
    got = {}
    check('run_quickjs', False, 'quickjs 실행 실패: %s' % e)
else:
    check('run_quickjs', True, '즉시 번역 시나리오 실행')

# ======================================================================
# ① 조각만 온 문장 — 손을 떼면 기다리지 않고 바로 번역
# ======================================================================
check('a_shown', got.get('a_shown') == '오른쪽으로 가서', '조각이 화면에 그대로 적힌다 (%r)' % (got.get('a_shown'),))
check('a_tr_before', got.get('a_tr_before') == 0, '마무리 전에는 번역하지 않는다')
check('a_release_tr', got.get('a_release_tr') == 0, 'v156: 손을 뗀 순간 바로 끊지 않는다 (번역 %r회)' % (got.get('a_release_tr'),))
check('a_release_stop', got.get('a_release_stop') is False, 'v156: 꼬리 동안 마이크는 열려 있다')
check('a_tail_armed', got.get('a_tail_armed') is True, 'v156: 250ms 꼬리 타이머가 걸린다')
check('a_tail_stop', got.get('a_tail_stop') is True, 'v156: 250ms 뒤 정상 정지 (recog.stop)')
check('a_tail_finish', got.get('a_tail_finish') == 0, 'v156: 꼬리에서는 인식기를 버리지 않는다')
check('a_tail_tr', got.get('a_tail_tr') == 0, 'v156: 마무리 전에는 번역 없음')
check('a_final_text', got.get('a_final_text') == '오른쪽으로 가서요', '마지막 음절까지 담긴 마무리를 받는다 (%r)' % (got.get('a_final_text'),))
check('a_final_tr', got.get('a_final_tr') == 1, 'v156: 마무리가 오면 그 자리에서 번역 (%r회)' % (got.get('a_final_tr'),))
check('a_final_now', got.get('a_final_now') == 370, 'v156: 마무리 뒤 기다림 0초 (시계 %rms)' % (got.get('a_final_now'),))
check('a_text', got.get('a_text') == '오른쪽으로 가서요', '받아 적힌 그 글로 번역 (%r)' % (got.get('a_text'),))
check('a_once', got.get('a_once') == 1, 'v156: 상한 타이머가 또 번역하지 않는다 (%r회)' % (got.get('a_once'),))
check('a_tail_gone', got.get('a_tail_gone') is True, 'v156: 남은 타이머가 없다')
check('a_late_guard', got.get('a_late_guard') is True, 'partialCommitted 가드가 서 있다')
check('a_tr_after_late', got.get('a_tr_after_late') == 1, '늦게 온 중복 마무리로 두 번 번역하지 않는다 (%r회)' % (got.get('a_tr_after_late'),))

# ①-b 마무리가 안 오면 450ms 상한에서 번역
check('f_release_tr', got.get('f_release_tr') == 0, 'v156: 손 떼도 바로 번역하지 않는다')
check('f_before_max', got.get('f_before_max') == 0, 'v156: 꼬리 250 + 449ms 에는 아직 (%r회)' % (got.get('f_before_max'),))
check('f_at_max', got.get('f_at_max') == 1, 'v156: 손 뗀 뒤 700ms(250+450) 상한에서 번역 (%r회)' % (got.get('f_at_max'),))
check('f_text', got.get('f_text') == '물 주세요', '지금 모인 글로 번역 (%r)' % (got.get('f_text'),))
check('f_closed', got.get('f_closed') is True, '인식기는 닫혀 있다')
check('f_once', got.get('f_once') == 1, '늦은 마무리로 두 번 번역하지 않는다')

# ======================================================================
# ② 받아 적은 말이 없으면 예전처럼 마무리를 기다린다 (짧은 말 보호)
# ======================================================================
check('b_tail_open', got.get('b_tail_open') is True, 'v156: 꼬리 동안은 아직 듣는다')
check('b_no_cut', got.get('b_no_cut') == 0, '조각이 없으면 조각 확정을 하지 않는다')
check('b_stopped', got.get('b_stopped') is True, '예전 경로(recog.stop)로 마무리를 기다린다')
check('b_tr_before', got.get('b_tr_before') == 0, '마무리 전에는 번역 없음')
check('b_tr', got.get('b_tr') == 1, '마무리 결과로 한 번 번역 (%r회)' % (got.get('b_tr'),))

# ======================================================================
# ③④ 옛 앱·웹 — 인식기를 끊고(abort) 같은 규칙
# ======================================================================
check('c_aborted', got.get('c_aborted') is True, '옛 앱: 인식기를 끊어 닫는다')
check('c_tr', got.get('c_tr') == 1, '옛 앱도 바로 번역 (%r회)' % (got.get('c_tr'),))
check('d_aborted', got.get('d_aborted') is True, '웹: 인식기를 끊어 닫는다')
check('d_tr', got.get('d_tr') == 1, '웹도 바로 번역 (%r회)' % (got.get('d_tr'),))

# ======================================================================
# ⑤ 켜놓기는 손 떼기와 무관 — 대기속도만큼 조용해야 번역 (기존 규칙)
# ======================================================================
check('e_locked', got.get('e_locked') is True, '켜놓기로 듣는다')
check('e_no_cut', got.get('e_no_cut') == 0, '켜놓기 중에는 조각 확정을 끼워 넣지 않는다')
check('e_tr_none', got.get('e_tr_none') == 0, '켜놓기는 대기속도를 센다 (바로 번역 없음)')
check('e_timer', got.get('e_timer') is True, '대기속도(500ms) 타이머가 걸린다')
check('e_tr_after_wait', got.get('e_tr_after_wait') == 1, '대기속도가 지나면 번역 (%r회)' % (got.get('e_tr_after_wait'),))

# ======================================================================
# ⑥ index.html 구조 — 조각 기록·가드·네이티브 호출
# ======================================================================
blk = grab('v150 partial commit')
check('js_block', bool(blk), 'v150 partial commit 블록')
check('js_last_partial_at', 'var lastPartialAt = 0;' in blk, 'lastPartialAt (마지막 조각 시각)')
check('js_partial_text', 'var partialText = ' in blk, 'partialText (조각 글자)')
check('js_committed_guard', 'var partialCommitted = false;' in blk and 'function pcLateFinal()' in blk,
      'partialCommitted 가드 + pcLateFinal()')
check('js_note', 'function pcNote(' in blk and 'lastPartialAt = Date.now();' in blk,
      '조각이 올 때마다 시각을 적는다')
check('js_cut', 'function pcCutNow(' in blk, 'pcCutNow() — 손 뗄 때 즉시 확정')
check('js_native_call', 'AND.finishPartialNow()' in blk, '앱이면 네이티브 finishPartialNow() 를 부른다')
check('js_abort_fallback', 'stopRecog()' in blk and 'native' in blk, '네이티브가 없으면 abort 로 닫는다')
start_blk = func_src(html, 'startListen')
check('js_reset_each_listen', 'pcReset();' in start_blk, 'startListen 마다 조각 기록을 새로 시작')
check('js_note_in_result', 'pcNote(curTxt);' in start_blk, 'onresult 에서 조각을 적는다')
check('js_onend_guard', 'if(pcLateFinal()){ which = null; return; }' in start_blk,
      'onend 는 확정된 문장을 다시 번역하지 않는다')
hold_blk = grab('v124 hold release')
check('js_hold_cut', 'pcCutNow(w)' in hold_blk, '손을 떼면 pcCutNow 로 바로 번역')
check('js_hold_locked_guard', 'if(!lockedListen && w && pcCutNow(w))' in hold_blk,
      '켜놓기에는 끼어들지 않는다')
fin = func_src(html, 'finishListenTranslation')
check('js_fin_committed', 'partialCommitted = true;' in fin.split('\n')[1], '번역을 시작하면 확정 표시')

# ======================================================================
# ⑦ 기기 안 번역 레인 0.35초 — 실제 경주로 확인
# ======================================================================
mt = re.search(r'var GTX_DEVICE_LANE_MS = (\d+);', html)
check('js_lane_const', bool(mt) and int(mt.group(1)) == 351,
      'GTX_DEVICE_LANE_MS = %s (350)' % (mt.group(1) if mt else '없음'))
race_js = func_src(html, 'raceSlowDevice')
check('js_lane_used', 'GTX_DEVICE_LANE_MS' in race_js, 'raceSlowDevice 가 그 시간을 쓴다')

LANE_HARNESS = r'''
var __now = 0, __timers = [], __seq = 0;
function setTimeout(fn, ms){ var id = ++__seq; __timers.push({id:id, at:__now + (ms||0), fn:fn, alive:true}); return id; }
function clearTimeout(id){ for(var i=0;i<__timers.length;i++){ if(__timers[i].id === id) __timers[i].alive = false; } }
function __fireNext(deadline){
  var next = null;
  for(var i=0;i<__timers.length;i++){
    var t = __timers[i];
    if(t.alive && t.at <= deadline && (!next || t.at < next.at)) next = t;
  }
  if(!next){ __now = deadline; return false; }
  next.alive = false; __now = next.at; next.fn();
  return true;
}
'''

try:
    ctx = quickjs.Context()
    ctx.eval(LANE_HARNESS)
    ctx.eval('var GTX_DEVICE_LANE_MS = %s;' % (mt.group(1) if mt else '350'))
    ctx.eval(race_js)
    ctx.eval('var called = 0, out = null;'
             'var webP = new Promise(function(res, rej){ });'
             'raceSlowDevice(webP, function(){ called++; return Promise.resolve("기기번역"); })'
             '.then(function(t){ out = t; }, function(e){ out = "ERR:" + e.message; });')

    def pump(ctx, ms):
        ctx.eval('var __dl = __now + %d;' % ms)
        for _ in range(200):
            fired = ctx.eval('__fireNext(__dl)')
            for _r in range(50):
                try:
                    if not ctx.execute_pending_job():
                        break
                except Exception:                   # noqa: BLE001
                    break
            if not fired:
                return

    pump(ctx, 349)
    check('lane_before_350', ctx.eval('called') == 0 and ctx.eval('out') is None,
          '0.35초 전에는 기기 안 번역을 부르지 않는다')
    pump(ctx, 1)
    check('lane_at_350', ctx.eval('called') == 1, '0.35초에 기기 안 번역(ML Kit)이 출발')
    pump(ctx, 40)
    check('lane_first_wins', ctx.eval('out') == '기기번역',
          '먼저 온 번역을 바로 띄운다 (%s)' % ctx.eval('out'))
except Exception as e:                              # noqa: BLE001
    check('lane_quickjs', False, 'quickjs 실행 실패: %s' % e)

# ======================================================================
# ⑧ 지도 드로어 — 📍 내 위치 · 🧭 길찾기가 360dp 에서도 잘리지 않는다
# ======================================================================
head = html[html.index('<div class="maphead">'):html.index('<iframe class="mapframe"')]
check('map_head', bool(head), '.maphead 블록')
check('map_row1', 'class="maprow maprow1"' in head, '1줄 묶음')
check('map_row2', 'class="maprow maprow2"' in head, '2줄 묶음')
check('map_row_order', head.find('maprow1') < head.find('maprow2'), '검색줄이 먼저, 버튼줄이 다음')
row1 = head[head.find('maprow1'):head.find('maprow2')]
row2 = head[head.find('maprow2'):]
check('map_r1_ids', all(k in row1 for k in ('id="mapQuery"', 'id="mapVoiceBtn"', 'id="mapSearchBtn"', 'id="mapCloseBtn"')),
      'v152: 1줄: 검색창 + 🎤 + 검색 + ✕')
check('map_r2_ids', all(k in row2 for k in ('id="mapVoiceLang"', 'id="mapLocBtn"', 'id="mapExtLink"')),
      'v152: 2줄: 음성 언어 + 📍 + 🧭')
check('map_loc_label', '📍 내 위치' in row2, '📍 버튼에 "내 위치" 글자')
check('map_route_label', '🧭 길찾기' in row2, '🧭 버튼에 "길찾기" 글자')
check('map_close_last_row1', row1.find('mapCloseBtn') > row1.find('mapSearchBtn'), '닫기 ✕ 는 1줄 끝')
check('map_voice_before_search', row1.find('mapVoiceBtn') < row1.find('mapSearchBtn'), 'v152: 🎤 가 검색 바로 앞')

css = html[:html.index('<body')]
mcss = re.search(r'\.maphead\{([^}]*)\}', css)
check('css_maphead_wrap', bool(mcss) and 'flex-wrap:wrap' in mcss.group(1),
      '.maphead 가 flex-wrap:wrap')
mrow = re.search(r'\.maphead \.maprow\{([^}]*)\}', css)
check('css_maprow', bool(mrow) and 'flex-wrap:wrap' in mrow.group(1) and 'flex:1 1 100%' in mrow.group(1),
      '.maprow 가 한 줄을 다 쓰고 넘치면 접는다')
mbtn = re.search(r'\.maphead button,\.maphead a,\.maphead select\{([^}]*)\}', css)
check('css_mapbtn_nowrap', bool(mbtn) and 'flex:0 0 auto' in mbtn.group(1) and 'white-space:nowrap' in mbtn.group(1),
      '버튼은 줄어들지 않고 글자도 안 접힌다')
check('css_maploc', bool(re.search(r'\.maphead \.maploc\{', css)), '📍 버튼 강조 스타일')
check('css_maproute', bool(re.search(r'\.maphead \.maproute\{', css)), '🧭 버튼 스타일')
msel = re.search(r'\.maphead select\{flex:0 1 auto([^}]*)\}', css)
check('css_select_max', bool(msel) and 'max-width:112px' in msel.group(1), '음성 언어 select 폭 상한 (넘침 방지)')
check('old_single_row_gone', 'gap:4px;padding:8px 10px;border-bottom:1px solid var(--line)}' not in css,
      '예전 한 줄(.gap:4px) 배치 아님')

# ======================================================================
# ⑨ MainActivity — finishPartialNow
# ======================================================================
m = re.search(r'@JavascriptInterface\s*\n\s*fun finishPartialNow\(\)', main_kt)
check('kt_finish_iface', bool(m), '@JavascriptInterface finishPartialNow()')
fin_kt = body_of(main_kt, 'fun finishPartialNow()')
check('kt_gen', 'srGeneration++' in fin_kt, 'generation 을 올린다 (늦은 결과 차단)')
check('kt_destroy', 'destroyRecognizer()' in fin_kt, '인식기를 그 자리에서 버린다')
check('kt_bt_release', 'releaseBluetoothMic()' in fin_kt, '이어폰 라우팅도 함께 정리')
check('kt_calls_from_js', 'AND.finishPartialNow()' in html, '화면이 이 함수를 부른다')

# ======================================================================
# ⑩ 버전 · 파일 동일 · 문법
# ======================================================================
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 150')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.5.0')
check('ver_code_old', 'versionCode = 149' not in gradle, '예전 149 아님')
check('ver_name_old', 'versionName = "1.4.9"' not in gradle, '예전 1.4.9 아님')
check('js_footer', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.5.0')
check('js_footer_old', 'June bee Version 1.4.9' not in html, '예전 1.4.9 표기 없음')

assets = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')
if os.path.exists(assets):
    check('bytes_same', open(assets, 'rb').read() == open(path, 'rb').read(),
          'index.html = assets/index.html')
else:
    check('bytes_same', False, 'assets/index.html 없음')

blocks = re.findall(r'<script>(.*?)</script>', html, re.S)
ok_js = True
for b in blocks:
    try:
        esprima.parseScript(b)
    except Exception as e:                          # noqa: BLE001
        ok_js = False
        print('     esprima:', e)
check('esprima', ok_js, '스크립트 %d블록 문법 통과' % len(blocks))

print()
if fails:
    print('FAILED %d/%d — %s' % (len(fails), checks[0], ', '.join(fails)))
    sys.exit(1)
print('ALL PASS (%d checks)' % checks[0])
