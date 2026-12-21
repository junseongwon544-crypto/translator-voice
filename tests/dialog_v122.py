# -*- coding: utf-8 -*-
"""v122 검사 — 🔁 자동 대화 모드에서도 화면의 대기속도(#waitSel / #waitSel2)만큼 조용해야 번역.

준이 겪은 버그: 자동 대화 모드에서 대기속도를 2초로 해 두어도 말이 끊기면 번역이 곧바로 나갔다.
원인은 v121 코드의 `r.onend` 가 "말이 끊겼다"는 신호만 받고 바로 dialogHandle(번역)을 부른 것.

v122 동작
  ① onend 직후에는 번역하지 않는다 — 대기속도만큼 더 조용해야 그 문장을 확정한다
     (2초: onend 직후 0회 → 1999ms 0회 → 2000ms 1회)
  ② 대기 중에 다시 말하면 이어서 받아 적고, 타이머는 마지막 발화 기준으로 다시 센다
     (최종 확정은 한 번, 문장은 누적된 하나)
  ③ 대기속도를 0.5초로 바꾸면 500ms 에 한 번
  ④ 앱(Whisper)은 네이티브 VAD 가 이미 대기속도만큼 조용했다 — 조각 결과 없이 마무리만 온
     세션은 기다리지 않고 바로 한 번 (대기시간을 두 번 세지 않는다)
  ⑤ stopDialog / flipListen 은 확정 대기 타이머를 정리한다 (유령 호출 없음)

index.html 안의 v122 블록과 진짜 함수를 그대로 떼어 QuickJS 로 실행한다
(가상 시계 set/clearTimeout · 가짜 인식기 · 가짜 DOM).

  python3 tests/dialog_v122.py [index.html 경로]
"""
import json
import os
import re
import sys

import quickjs

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, os.pardir)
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


block122 = grab('v122 dialog silence')
paint_block = grab('v116 mic-paint helpers')

HARNESS = r'''
/* ---------- 가상 시계 ---------- */
var __now = 0, __seq = 1, __timers = [];
function setTimeout(fn, ms){
  var id = __seq++;
  __timers.push({ id: id, fn: fn, at: __now + (ms || 0), ms: ms || 0 });
  return id;
}
function clearTimeout(id){
  for(var i = __timers.length - 1; i >= 0; i--){ if(__timers[i].id === id) __timers.splice(i, 1); }
}
function pendingTimers(){ return __timers.length; }
function pendingDelays(){ var a = []; for(var i = 0; i < __timers.length; i++) a.push(__timers[i].ms); return a; }
function advance(ms){
  var target = __now + ms;
  for(;;){
    var best = null;
    for(var i = 0; i < __timers.length; i++){
      var t = __timers[i];
      if(t.at > target) continue;
      if(!best || t.at < best.at || (t.at === best.at && t.id < best.id)) best = t;
    }
    if(!best) break;
    __now = best.at;
    __timers.splice(__timers.indexOf(best), 1);
    best.fn();
  }
  __now = target;
}

var r = {};
function t(name, got){ r[name] = got; }

/* ---------- 화면·앱 대신 ---------- */
var handled = [], srInstances = [], silenceCalls = [], toasts = [];
var AND = { setSilenceMs: function(ms){ silenceCalls.push(ms); } };
var dialogOn = true, listenLang = 'ko', sl = 'ko', tl = 'en';
var speaking = false, listening = false, recog = null;
var gatherTxt = '', interimBuf = '', gatherTimer = null, restartTimer = null, srNotAllowedRetry = 0;
var GATHER_MS = 2000, GATHER_MS_2 = 2000;
var input = { value: '' };
var window = { speechSynthesis: { cancel: function(){} } };
var localStorage = { setItem: function(){}, getItem: function(){ return null; } };
function autoGrow(){}
function toast(m){ toasts.push(m); }
function dialogLabel(){}
function paintStopBtns(){}
function paintLangs(){}
function stopRecog(){
  if(recog){ var o = recog; recog = null; try{ o.onstart=null; o.onresult=null; o.onerror=null; o.onend=null; o.abort(); }catch(e){} }
  listening = false;
}
function dialogHandle(q){ handled.push(q); }     // 번역·읽기로 넘어간 자리
function effectiveForeign(){ return 'en'; }
function langInfo(c){ return { name: c, fl: '', speak: c + '-KR' }; }
function SR(){
  var self = this;
  this.lang = ''; this.continuous = false; this.interimResults = false; this.maxAlternatives = 1;
  this.onstart = null; this.onresult = null; this.onerror = null; this.onend = null;
  this.live = false;
  this.start = function(){ self.live = true; srInstances.push(self); if(self.onstart) self.onstart(); };
  this.stop = function(){};
  this.abort = function(){ self.live = false; };
}
function lastSR(){ return srInstances[srInstances.length - 1]; }
function feed(text, isFinal){
  var s = lastSR();
  s.onresult({ resultIndex: 0, results: [ { isFinal: !!isFinal, 0: { transcript: text }, length: 1 } ] });
}
function endListening(){ var s = lastSR(); if(s.onend) s.onend(); }
function reset(){
  handled.length = 0; srInstances.length = 0; silenceCalls.length = 0;
  __timers.length = 0; __now = 0;
  dialogOn = true; listenLang = 'ko'; sl = 'ko'; tl = 'en';
  speaking = false; listening = false; recog = null;
  gatherTxt = ''; interimBuf = ''; gatherTimer = null; restartTimer = null;
  dialogFinalizing = false; dialogSessionInterim = false; dialogPendingText = '';
  delete AND.sr;
}
'''

TESTS = r'''
/* ================= ① 대기 2초: onend 직후 0회 → 1999ms 0회 → 2000ms 1회 ================= */
reset();
dialogStart();
t('a_started', srInstances.length);
feed('안녕하세요', false);              // 말하는 중 (조각)
endListening();                          // 인식기: "말이 끊겼다"
t('a_right_after_onend', handled.length);
t('a_timer_kept', pendingDelays().join(','));
advance(1999);
t('a_at_1999', handled.length);
advance(1);
t('a_at_2000', handled.length);
t('a_text', handled.join('|'));
t('a_timers_left', pendingTimers());

/* ================= ② 대기 중 새 발화: 누적 + 타이머 리셋, 최종 1회 ================= */
reset();
dialogStart();
feed('오늘', false);
endListening();
advance(1500);                           // 대기 1.5초 지난 시점
t('b_at_1500', handled.length);
feed('날씨', false);                     // 이어서 말한다 (재시작된 인식기)
t('b_rearmed', pendingDelays().join(','));
advance(1999);
t('b_at_3499', handled.length);
advance(1);
t('b_final', handled.length);
t('b_text', handled.join('|'));

/* ================= ③ 대기 0.5초로 바꾸면 500ms 에 한 번 ================= */
reset();
GATHER_MS = 500;
dialogStart();
feed('네', true);
endListening();
advance(499);
t('c_at_499', handled.length);
advance(1);
t('c_at_500', handled.length);
GATHER_MS = 2000;

/* ================= ④ Whisper(마무리 결과만): 기다리지 않고 즉시 1회 ================= */
reset();
AND.sr = {};                             // 앱 네이티브 인식기(Whisper) 경로
dialogStart();
feed('감사합니다', true);                 // srFinal 하나만 온다 (조각 결과 없음)
t('d_before_end', handled.length);
endListening();                          // 네이티브 VAD 가 이미 대기속도만큼 조용했다
t('d_at_end', handled.length);
t('d_text', handled.join('|'));
t('d_timers_left', pendingTimers());
advance(5000);                           // 두 번 기다리지 않는다 — 추가 호출 없음
t('d_after_5000', handled.length);

/* ④-b 앱에서도 조각 결과가 온 세션은 대기시간을 우리가 센다 */
reset();
AND.sr = {};
dialogStart();
feed('여보세요', false);
endListening();
t('e_at_end', handled.length);
advance(1999);
t('e_at_1999', handled.length);
advance(1);
t('e_at_2000', handled.length);

/* ================= ⑤ stopDialog / flipListen 타이머 정리 ================= */
reset();
dialogStart();
feed('잠깐만', false);
t('f_timers_before_stop', pendingTimers());
stopDialog();
t('f_timers_after_stop', pendingTimers());
t('f_off', dialogOn);
t('f_finalizing_cleared', dialogFinalizing);
advance(5000);
t('f_ghost', handled.length);

reset();
dialogStart();
feed('다음 사람', false);
t('g_timers_before_flip', pendingTimers());
flipListen();
t('g_timers_after_flip', pendingTimers());
t('g_lang', listenLang);
advance(5000);
t('g_ghost', handled.length);

/* ================= ⑦ 빈 onend(다시 듣기)는 확정 시각을 늦추지 않는다 ================= */
reset();
dialogStart();
feed('문장', false);
endListening();                            // t=0 에 타이머(2000)
advance(1000);
endListening();                            // 이어 듣기로 재시작한 인식기가 빈 onend 를 준다
advance(999);
t('i_at_1999', handled.length);
advance(1);
t('i_at_2000', handled.length);
t('i_text', handled.join('|'));

/* ================= ⑧ 마무리 결과 뒤 늦게 오는 onend 도 마지막 발화 기준 ================= */
reset();
dialogStart();
feed('늦은', true);                        // t=0: 마무리 결과 (마지막 발화)
advance(300);
endListening();                            // t=300: 인식기가 끝났다
t('j_at_end', handled.length);
advance(1699);
t('j_at_1999', handled.length);
advance(1);
t('j_at_2000', handled.length);

/* ================= ⑥ 같은 문장이 두 번 처리되지 않는다 ================= */
reset();
dialogStart();
feed('중복 확인', false);
endListening();
advance(2000);
var first = handled.length;
__timers.push({ id: 99999, fn: dialogSentenceEnd, at: __now, ms: 0 });   // 늦게 도착한 중복 타이머
advance(1);
t('h_one_call', first === 1 && handled.length === 1);

JSON.stringify(r);
'''

WIRING = '\n'.join([
    func_src(html, 'getDialogPair'),
    func_src(html, 'dialogOther'),
    func_src(html, 'dialogSilenceMs'),
    block122,
    func_src(html, 'dialogSentenceEnd'),
    func_src(html, 'armGatherTimer'),
    func_src(html, 'dialogStart'),
    func_src(html, 'stopDialog'),
    func_src(html, 'flipListen'),
])

js = (paint_block + '\n' + HARNESS + '\n' + WIRING + '\n' + TESTS)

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


print('v122 자동 대화 모드 대기시간 검사 —', path)

check('a_started', got.get('a_started') == 1, repr(got.get('a_started')))
check('a_right_after_onend', got.get('a_right_after_onend') == 0,
      'onend 직후 번역 %s회' % got.get('a_right_after_onend'))
check('a_timer_kept', '2000' in (got.get('a_timer_kept') or ''), repr(got.get('a_timer_kept')))
check('a_at_1999', got.get('a_at_1999') == 0, '1999ms %s회' % got.get('a_at_1999'))
check('a_at_2000', got.get('a_at_2000') == 1, '2000ms %s회' % got.get('a_at_2000'))
check('a_text', got.get('a_text') == '안녕하세요', repr(got.get('a_text')))
check('a_timers_left', got.get('a_timers_left') == 0, repr(got.get('a_timers_left')))

check('b_at_1500', got.get('b_at_1500') == 0, '1.5초엔 아직 %s회' % got.get('b_at_1500'))
check('b_rearmed', got.get('b_rearmed') == '2000', '마지막 발화 기준 재장전 %s' % got.get('b_rearmed'))
check('b_at_3499', got.get('b_at_3499') == 0, '재장전 뒤 1999ms %s회' % got.get('b_at_3499'))
check('b_final', got.get('b_final') == 1, '최종 %s회' % got.get('b_final'))
check('b_text', got.get('b_text') == '오늘 날씨', '누적 문장 %r' % got.get('b_text'))

check('c_at_499', got.get('c_at_499') == 0, '499ms %s회' % got.get('c_at_499'))
check('c_at_500', got.get('c_at_500') == 1, '500ms %s회' % got.get('c_at_500'))

check('d_before_end', got.get('d_before_end') == 0, 'srFinal 만 온 때 %s회' % got.get('d_before_end'))
check('d_at_end', got.get('d_at_end') == 1, 'Whisper 는 onend 에 바로 %s회' % got.get('d_at_end'))
check('d_text', got.get('d_text') == '감사합니다', repr(got.get('d_text')))
check('d_timers_left', got.get('d_timers_left') == 0, '대기 타이머 %s개' % got.get('d_timers_left'))
check('d_after_5000', got.get('d_after_5000') == 1, '두 번 기다리지 않음 (%s회)' % got.get('d_after_5000'))

check('e_at_end', got.get('e_at_end') == 0, '앱+조각 결과는 onend 에 처리하지 않음 (%s회)' % got.get('e_at_end'))
check('e_at_1999', got.get('e_at_1999') == 0, '1999ms %s회' % got.get('e_at_1999'))
check('e_at_2000', got.get('e_at_2000') == 1, '2000ms %s회' % got.get('e_at_2000'))

check('f_timers_before_stop', got.get('f_timers_before_stop') >= 1, repr(got.get('f_timers_before_stop')))
check('f_timers_after_stop', got.get('f_timers_after_stop') == 0, 'stopDialog 뒤 타이머 %s개' % got.get('f_timers_after_stop'))
check('f_off', got.get('f_off') is False, repr(got.get('f_off')))
check('f_finalizing_cleared', got.get('f_finalizing_cleared') is False, repr(got.get('f_finalizing_cleared')))
check('f_ghost', got.get('f_ghost') == 0, 'stopDialog 뒤 유령 호출 %s회' % got.get('f_ghost'))

check('g_timers_before_flip', got.get('g_timers_before_flip') >= 1, repr(got.get('g_timers_before_flip')))
check('g_timers_after_flip', got.get('g_timers_after_flip') == 0, 'flipListen 뒤 타이머 %s개' % got.get('g_timers_after_flip'))
check('g_lang', got.get('g_lang') == 'en', repr(got.get('g_lang')))
check('g_ghost', got.get('g_ghost') == 0, 'flipListen 뒤 유령 호출 %s회' % got.get('g_ghost'))

check('h_one_call', got.get('h_one_call') is True, '같은 문장 두 번 처리 없음')

check('i_at_1999', got.get('i_at_1999') == 0, '재시작 빈 onend 는 타이머를 다시 걸지 않는다 (%s회)' % got.get('i_at_1999'))
check('i_at_2000', got.get('i_at_2000') == 1, '말이 끊긴 시점부터 2초에 한 번 (%s회)' % got.get('i_at_2000'))
check('i_text', got.get('i_text') == '문장', repr(got.get('i_text')))

check('j_at_end', got.get('j_at_end') == 0, 'onend 가 늦게 와도 바로 번역하지 않는다 (%s회)' % got.get('j_at_end'))
check('j_at_1999', got.get('j_at_1999') == 0, '마지막 발화 +1999ms %s회' % got.get('j_at_1999'))
check('j_at_2000', got.get('j_at_2000') == 1, '마지막 발화 +2000ms %s회' % got.get('j_at_2000'))


# ---------------------------------------------------------------- 정적 검사
def onend_block():
    i = html.index('r.onend = function(){', html.index('function dialogStart('))
    k = html.index('{', i)
    depth, j = 0, k
    while j < len(html):
        if html[j] == '{':
            depth += 1
        elif html[j] == '}':
            depth -= 1
            if depth == 0:
                return html[i:j + 1]
        j += 1
    raise SystemExit('unbalanced onend')


def body(name):
    return func_src(html, name)


onend = onend_block()
start = body('dialogStart')
stop = body('stopDialog')
flip = body('flipListen')

check('src_no_immediate_handle', 'dialogHandle(' not in onend,
      'onend 에서 곧바로 dialogHandle 을 부르지 않는다')
check('src_onend_whisper', 'dialogNativeFinalOnly()' in onend and 'dialogFinalizeNow(pending)' in onend,
      'Whisper(마무리만)는 즉시 확정')
check('src_onend_rearm', 'armGatherTimer()' in onend, '이미 건 타이머는 그대로 둔다')
check('src_onend_restart', 'dialogStart(true)' in onend, '이어지는 말을 계속 받아 적는다')
check('src_arm_uses_panel', 'armDialogSilence(dialogSilenceMs()' in body('armGatherTimer'),
      '대기시간은 지금 듣는 쪽 패널 값')
check('src_start_clears', 'clearDialogSilence()' in start, 'dialogStart 가 타이머를 정리')
check('src_start_keep', 'if(!keepText){' in start and 'clearDialogSilence();' in start, '이어 듣기는 누적·타이머 유지')
check('src_stop_clears', 'clearDialogSilence()' in stop, 'stopDialog 가 타이머를 정리')
check('src_flip_clears', 'clearDialogSilence()' in flip, 'flipListen 이 타이머를 정리')
check('src_commit_guard', 'dialogFinalizing' in body('dialogCommit'), '중복 처리 방지')
check('src_interim_flag', 'dialogSessionInterim = true' in start, '조각 결과가 온 세션 표시')

gradle = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
check('src_ver_code', 'versionCode = 184' in gradle, 'v140 (versionCode 140)')
check('src_ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.3.8')

asset = os.path.join(ROOT, 'android/app/src/main/assets/index.html')
same = os.path.exists(asset) and open(asset, 'rb').read() == open(path, 'rb').read()
check('src_same_asset', same, '두 index.html 동일' if same else '다름')

print()
if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
