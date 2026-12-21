# -*- coding: utf-8 -*-
"""v148 검사 — ⚡ 번역 병렬 경주(0.5초) + 🔊 일반 번역은 음악 유지·TTS 증폭 + 🧳 여행 비서 AI 설명만 덕킹

준 요청(2026-12-16)
  ① "말이 화면에 뜨고 밑에 번역되기까지 시간이 아직 많이 걸려 · 한 4~5초 걸리는 거 같아"
  ② "번역되는 동안에도 이어폰에 음악이 계속 나와도 될 거 같아 변경해 줘.
      음악 어플과 따로 번역기 어플만 소리를 더 크게 키울 수 있게 할 수 있어? · 덕킹은 안 해도 될 거 같애 증폭되게만 해 줄래"
  ③ "여행 비서에서 AI가 설명해 줄 때는 덕킹이 되게 해 줘"

고친 내용
  index.html
    · gtxTranslate — 직렬 체인(느린 서버를 2.2초씩 기다림) → 병렬 경주(gtxRace).
      1순위를 GTX_FIRST_WAIT_MS(500ms)만 기다려 보고 안 오면 나머지 끝점을 동시에 출발,
      가장 먼저 온 유효 번역을 즉시 채택하고 나머지는 AbortController 로 끊는다 (Promise.any 미사용).
    · raceSlowDevice — 웹 번역이 GTX_DEVICE_LANE_MS(당시 0.9초 · v150 에서 0.35초) 안에 안 끝나면 기기 안 번역(ML Kit)도 같이 달리게 해 먼저 온 쪽을 쓴다.
    · speakText(text, code, onDone, opts) — opts.duck 이면 AndroidBridge.speak(text, lang, true).
      askAi · 🔊 다시 듣기 · liveFullModal 다시 듣기만 { duck:true } 를 넘긴다.
  MainActivity.kt
    · 수동 모드(beginListen · 일반 읽어 주기)는 오디오 포커스를 아예 잡지 않는다 (음악 계속 재생).
      자동 대화·AI 음성 대화만 AUDIOFOCUS_GAIN 유지.
    · TTS 출력 세션에 LoudnessEnhancer(TTS_BOOST_MB = +10dB) + KEY_PARAM_VOLUME 1.0f → 번역기 목소리만 증폭.
    · 여행 비서 설명(duck=true)은 AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK 로 배경 음악을 살짝 숙이고,
      onDone/onError/stopSpeaking/onPause/onDestroy 에서 바로 반납한다.

  python3 tests/speed_audio_v148.py [index.html 경로]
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
        print('  OK   %-30s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-30s %s' % (name, detail))


def body_of(src, signature):
    """`signature` 로 시작하는 함수 본문(중괄호 균형)을 꺼낸다. 없으면 ''."""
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


def func_text(src, signature):
    """`signature` 부터 함수 끝까지 (quickjs 에 그대로 넣을 수 있는 완전한 함수)."""
    body = body_of(src, signature)
    if not body:
        return ''
    at = src.find(signature)
    i = src.find(body, at)
    return src[at:i + len(body)]


gtx_fetch = func_text(html, 'function gtxFetch(')
gtx_endpoints = func_text(html, 'function gtxEndpoints(')
gtx_race = func_text(html, 'function gtxRace(')
gtx_translate = func_text(html, 'function gtxTranslate(')
gtx_parse = func_text(html, 'function gtxParse(')
lane = func_text(html, 'function raceSlowDevice(')
speak_text = func_text(html, 'function speakText(')
native_speak = func_text(html, 'Native.speak = function(')
ask_ai = body_of(html, 'function askAi(')
live_speak = body_of(html, 'function liveFullSpeak(')
run_tr = body_of(html, 'function runTranslate(')
speak_out = body_of(html, 'function speakOut(')
finish_listen = body_of(html, 'function finishListenTranslation(')
finalize = body_of(html, 'function dialogFinalizeNow(')
commit = body_of(html, 'function dialogCommit(')
handle = body_of(html, 'function dialogHandle(')
begin = body_of(main_kt, 'private fun beginListen(')
acq = body_of(main_kt, 'private fun acquireBluetoothMic(')
rel = body_of(main_kt, 'private fun releaseBluetoothMic(')
keep = body_of(main_kt, 'fun setBluetoothKeep(')
do_speak = body_of(main_kt, 'private fun doSpeak(')
init_tts = body_of(main_kt, 'private fun initTts(')
req_focus = body_of(main_kt, 'private fun requestAudioFocus(')
req_duck = body_of(main_kt, 'private fun requestDuckFocus(')
ab_duck = body_of(main_kt, 'private fun abandonDuckFocus(')
on_done = body_of(main_kt, 'override fun onDone(utteranceId: String?)')
stop_speak = body_of(main_kt, 'fun stopSpeaking()')

print('v148 번역 병렬 경주 · 음악 유지 · TTS 증폭 · AI 설명 덕킹 검사 —', path)

# ======================================================================
# ① 구조 — 병렬 경주 · 상수 · Promise.any 미사용
# ======================================================================
check('js_race_found', bool(gtx_race) and bool(gtx_translate), 'gtxRace() · gtxTranslate()')
check('js_endpoints_found', bool(gtx_endpoints), 'gtxEndpoints()')
m = re.search(r'var GTX_FIRST_WAIT_MS = (\d+);', html)
check('js_first_wait_500', bool(m) and int(m.group(1)) == 500,
      'GTX_FIRST_WAIT_MS = %s (500)' % (m.group(1) if m else '없음'))
mt = re.search(r'var GTX_TIMEOUT_MS = (\d+);', html)
check('js_timeout_kept', bool(mt) and int(mt.group(1)) == 2200, '한 요청 타임아웃 2200ms 유지')
md = re.search(r'var GTX_DEVICE_LANE_MS = (\d+);', html)
check('js_device_lane', bool(md) and 250 <= int(md.group(1)) <= 1200,
      '기기 안 번역 병렬 출발 %sms (v150: 0.9초 → 0.35초)' % (md.group(1) if md else '?'))
check('js_no_promise_any', 'Promise.any' not in html, 'Promise.any 미사용 (구형 웹뷰 호환)')
check('js_race_counter', 'alive' in gtx_race and 'launchNext' in gtx_race,
      '직접 센 숫자(alive·next)로 경주를 짠다')
check('js_race_abort_others', 'abort()' in gtx_race and 'stopOthers' in gtx_race,
      '이긴 뒤 나머지 요청은 abort 로 끊는다')
check('js_race_slow_timer', 'GTX_FIRST_WAIT_MS' in gtx_race, '1순위만 500ms 기다린다')
check('js_serial_chain_gone', 'return gtxFetch(url).catch(function(){ return next(); })' not in html,
      '예전 직렬 체인(next → 다음 서버)은 사라졌다')
check('js_fetch_abort_handle', 'onAbort' in gtx_fetch and 'aborts.push' in gtx_race,
      '요청별 AbortController 를 경주에 넘긴다')
check('js_device_lane_found', bool(lane), 'raceSlowDevice()')
check('js_q_uses_lane', 'raceSlowDevice(webTranslateQ(q, from, to), deviceTranslate)' in html,
      '번역 한 건은 웹 + 기기 안 번역을 함께 달린다')

# ======================================================================
# ② 행동 — quickjs 로 실제 경주를 돌려 본다
# ======================================================================
HARNESS = r'''
var __now = 0, __timers = [], __seq = 0, requested = [], aborts = [];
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
function AbortController(){
  var self = this;
  this.signal = { aborted:false, _l:[], addEventListener:function(t, f){ if(t === 'abort') self.signal._l.push(f); } };
  this.abort = function(){
    if(self.signal.aborted) return;
    self.signal.aborted = true;
    for(var i=0;i<self.signal._l.length;i++){ try{ self.signal._l[i](); }catch(e){} }
  };
}
var PLAN = { gtx:{delay:80}, c5t:{delay:80}, c5s:{delay:80} };
function __which(url){
  if(url.indexOf('translate.googleapis.com') >= 0) return 'gtx';
  if(url.indexOf('/translate_a/t') >= 0) return 'c5t';
  return 'c5s';
}
function fetch(url, opt){
  requested.push(url);
  var kind = __which(url), plan = PLAN[kind] || {delay:80};
  return new Promise(function(resolve, reject){
    if(opt && opt.signal){
      opt.signal.addEventListener('abort', function(){
        aborts.push({kind:kind, at:__now});
        reject(new Error('aborted'));
      });
    }
    if(plan.hang) return;                     /* 스스로는 영영 응답하지 않는 느린 서버 */
    setTimeout(function(){
      if(plan.fail){ reject(new Error('fail_' + kind)); return; }
      var body = plan.empty ? '[]' : JSON.stringify([['번역됨','원문']]);
      resolve({ ok:true, text:function(){ return Promise.resolve(body); } });
    }, plan.delay || 0);
  });
}
function __plan(o){ PLAN = { gtx:{delay:80}, c5t:{delay:80}, c5s:{delay:80} };
  for(var k in o){ PLAN[k] = o[k]; } }
'''


def new_ctx():
    ctx = quickjs.Context()
    ctx.eval(HARNESS)
    ctx.eval('var GTX_TIMEOUT_MS = 2200; var GTX_FIRST_WAIT_MS = %s; var GTX_DEVICE_LANE_MS = %s;'
             % (m.group(1) if m else '500', md.group(1) if md else '900'))
    for src in (gtx_parse, gtx_fetch, gtx_endpoints, gtx_race, gtx_translate, lane):
        if not src:
            raise RuntimeError('함수를 찾지 못했습니다: %r' % src[:20])
        ctx.eval(src)
    return ctx


def drain(ctx):
    for _ in range(300):
        try:
            if not ctx.execute_pending_job():
                return
        except Exception:                       # noqa: BLE001
            return


def pump(ctx, ms):
    ctx.eval('var __dl = __now + %d;' % ms)
    for _ in range(400):
        fired = ctx.eval('__fireNext(__dl)')
        drain(ctx)
        if not fired:
            return
    drain(ctx)


def start(ctx):
    ctx.eval('var result = null;'
             'gtxTranslate("안녕", "ko", "en").then(function(t){ result = t; },'
             ' function(e){ result = "ERR:" + (e && e.message); });')
    drain(ctx)


try:
    # ②-1 1순위가 빠르면 예전처럼 한 번의 요청으로 끝난다
    ctx = new_ctx()
    start(ctx)
    pump(ctx, 200)
    check('run_first_fast', ctx.eval('result') == '번역됨', '1순위 정상 → 결과 = %s' % ctx.eval('result'))
    check('run_first_fast_single', ctx.eval('requested.length') == 1,
          '0.5초 안에 오면 다른 서버는 부르지 않는다 (요청 %s개)' % ctx.eval('requested.length'))

    # ②-2 1순위가 0.5초 안이지만 조금 느려도 그대로 1순위 (400ms)
    ctx = new_ctx()
    ctx.eval('__plan({ gtx:{delay:400} });')
    start(ctx)
    pump(ctx, 499)
    check('run_before_500_single', ctx.eval('requested.length') == 1, '499ms 까지는 1순위만 달린다')
    pump(ctx, 100)
    check('run_slow_but_wins', ctx.eval('result') == '번역됨', '400ms 에 온 1순위를 그대로 쓴다')
    check('run_slow_but_single', ctx.eval('requested.length') == 1, '경주를 벌이지 않았다')

    # ②-3 1순위가 막히면 0.5초에 나머지가 '동시에' 출발 → 먼저 온 쪽 채택 → 느린 요청 취소
    ctx = new_ctx()
    ctx.eval('__plan({ gtx:{hang:true}, c5t:{delay:300}, c5s:{delay:60} });')
    start(ctx)
    pump(ctx, 499)
    check('run_hang_wait_499', ctx.eval('requested.length') == 1, '499ms: 아직 1순위만')
    pump(ctx, 1)
    check('run_race_at_500', ctx.eval('requested.length') == 3,
          '500ms: 나머지 두 곳이 동시에 출발 (요청 %s개)' % ctx.eval('requested.length'))
    check('run_race_no_result_yet', ctx.eval('result') is None, '아직 결과 없음 (1순위는 막혀 있음)')
    pump(ctx, 60)
    check('run_race_fast_wins', ctx.eval('result') == '번역됨',
          '가장 먼저 온 번역을 즉시 채택 (결과=%s)' % ctx.eval('result'))
    check('run_race_abort_slow', ctx.eval('aborts.length') >= 2 and ctx.eval('aborts[0].kind') == 'gtx',
          '막혀 있던 1순위·뒤처진 요청은 취소 (aborts=%s, kind=%s)'
          % (ctx.eval('aborts.length'), ctx.eval('aborts[0].kind')))
    check('run_race_abort_at', ctx.eval('aborts[0].at') == 560,
          '취소 시각 = 이긴 시점(560ms), aborts[0].at=%s' % ctx.eval('aborts[0].at'))

    # ②-4 1순위가 곧바로 실패하면 대기 없이 다음 후보로
    ctx = new_ctx()
    ctx.eval('__plan({ gtx:{delay:20, fail:true}, c5t:{delay:30} });')
    start(ctx)
    pump(ctx, 100)
    check('run_fail_next', ctx.eval('requested.length') == 2, '실패한 자리는 바로 다음 후보로 (요청 %s개)'
          % ctx.eval('requested.length'))
    check('run_fail_next_ok', ctx.eval('result') == '번역됨', '다음 후보 번역 = %s' % ctx.eval('result'))
    check('run_fail_no_500_wait', ctx.eval('__now') <= 100, '0.5초를 기다리지 않고 바로 넘어갔다')

    # ②-5 빈 응답은 실패로 보고 다음 후보
    ctx = new_ctx()
    ctx.eval('__plan({ gtx:{delay:10, empty:true}, c5t:{delay:20} });')
    start(ctx)
    pump(ctx, 100)
    check('run_empty_next', ctx.eval('result') == '번역됨', '빈 응답은 버리고 다음 후보 = %s'
          % ctx.eval('result'))

    # ②-6 전부 실패하면 실패로 끝난다 (헛돌지 않는다)
    ctx = new_ctx()
    ctx.eval('__plan({ gtx:{delay:20, fail:true}, c5t:{delay:20, fail:true}, c5s:{delay:20, fail:true} });')
    start(ctx)
    pump(ctx, 500)
    check('run_all_fail', str(ctx.eval('result')).startswith('ERR:'),
          '모두 실패 → 실패 결과 (%s)' % ctx.eval('result'))
    check('run_all_fail_once_each', ctx.eval('requested.length') == 3,
          '세 곳을 한 번씩만 시도 (요청 %s개)' % ctx.eval('requested.length'))

    # ②-7 기기 안 번역 lane — 웹이 빠르면 부르지 않고, 늦으면 GTX_DEVICE_LANE_MS(v150: 0.35초)에 함께 달린다
    ctx = new_ctx()
    ctx.eval('var called = 0, out = null;'
             'var webP = new Promise(function(res, rej){ setTimeout(function(){ res("웹번역"); }, 100); });'
             'raceSlowDevice(webP, function(){ called++; return Promise.resolve("기기번역"); })'
             '.then(function(t){ out = t; }, function(e){ out = "ERR:" + e.message; });')
    drain(ctx)
    pump(ctx, 150)
    check('lane_web_fast', ctx.eval('out') == '웹번역', '웹이 빠르면 웹 번역 (%s)' % ctx.eval('out'))
    check('lane_web_fast_skip', ctx.eval('called') == 0, '기기 안 번역은 부르지 않는다 (품질 유지)')

    ctx = new_ctx()
    ctx.eval('var called = 0, out = null;'
             'var webP = new Promise(function(res, rej){ });'      # 웹은 느리다
             'raceSlowDevice(webP, function(){ called++; return Promise.resolve("기기번역"); })'
             '.then(function(t){ out = t; }, function(e){ out = "ERR:" + e.message; });')
    drain(ctx)
    # v150: lane 출발 시각이 0.9초 → 0.35초로 당겨졌다
    PREFIRE = int(md.group(1)) - 1 if md else 349
    pump(ctx, PREFIRE)
    check('lane_wait_prefire', ctx.eval('called') == 0 and ctx.eval('out') is None,
          '%dms 전에는 아직 기다린다' % PREFIRE)
    pump(ctx, 1)
    check('lane_start_at', ctx.eval('called') == 1, '%sms 에 기기 안 번역도 출발' % (md.group(1) if md else '350'))
    pump(ctx, 40)
    check('lane_device_wins', ctx.eval('out') == '기기번역',
          '기기 안 번역이 먼저 오면 그 값을 쓴다 (%s)' % ctx.eval('out'))

    ctx = new_ctx()
    ctx.eval('var called = 0, out = null;'
             'var webP = new Promise(function(res, rej){ setTimeout(function(){ rej(new Error("webfail")); }, 100); });'
             'raceSlowDevice(webP, function(){ called++; return Promise.resolve("기기번역"); })'
             '.then(function(t){ out = t; }, function(e){ out = "ERR:" + e.message; });')
    drain(ctx)
    pump(ctx, 200)
    check('lane_web_fail_quick', ctx.eval('out') == 'ERR:webfail',
          '웹이 먼저 실패하면 바로 알린다 (%s)' % ctx.eval('out'))
    check('lane_web_fail_nocall', ctx.eval('called') == 0,
          '상위 체인이 ML Kit 로 넘어간다 (여기서 중복 호출 없음)')
except Exception as e:                          # noqa: BLE001
    check('run_quickjs', False, 'quickjs 실행 실패: %s' % e)

# ======================================================================
# ③ 인식이 끝나면 곧바로 번역 (추가 지연 없음)
# ======================================================================
check('js_manual_immediate', 'translate(true)' in finish_listen
      and finish_listen.find('pendingSpeechClean = true;') < finish_listen.find('translate(true)'),
      '수동 듣기 확정 → translate(true) 를 바로 부른다')
check('js_manual_no_timer', 'setTimeout' not in finish_listen.split('translate(true)')[0][-200:],
      '번역 앞에 대기 타이머를 걸지 않는다')
check('js_auto_immediate', 'dialogCommit(text)' in finalize and 'dialogHandle(t)' in commit,
      '자동 대화 확정 → dialogHandle 로 바로')
check('js_auto_translate_now', 'translateQ(say, from, to, true)' in handle,
      'dialogHandle 안에서 바로 translateQ')

# ======================================================================
# ④ 일반 번역 = 음악 유지 (수동 모드는 오디오 포커스를 잡지 않는다)
# ======================================================================
check('kt_begin_no_focus', bool(begin) and 'requestAudioFocus' not in begin,
      'beginListen 은 포커스를 잡지 않는다')
check('kt_acquire_no_focus', bool(acq) and 'requestAudioFocus' not in acq,
      'acquireBluetoothMic 도 포커스를 잡지 않는다')
check('kt_release_no_focus', bool(rel) and 'abandonAudioFocus' not in rel,
      'releaseBluetoothMic 에서 반납할 포커스가 없다 (수동은 안 잡음)')
check('kt_old_manual_gone', 'requestAudioFocus(permanent = false)' not in main_kt,
      '예전 수동 일시 포커스 호출은 사라졌다')
check('kt_transient_exclusive_gone', 'AUDIOFOCUS_GAIN_TRANSIENT_EXCLUSIVE' not in main_kt,
      '수동 모드의 EXCLUSIVE 포커스(음악 멈춤) 제거')
check('kt_auto_gain_kept', bool(req_focus) and 'AUDIOFOCUS_GAIN' in req_focus,
      '자동 대화·AI 음성 대화는 AUDIOFOCUS_GAIN 유지')
check('kt_keep_on_focus', bool(keep) and 'requestAudioFocus()' in keep,
      'setBluetoothKeep(true) → 상시 포커스 (자동 대화만 음악 정지)')
check('kt_speak_no_focus', bool(do_speak) and 'requestDuckFocus()' in do_speak
      and 'else abandonDuckFocus()' in do_speak,
      '일반 읽기는 덕킹도 잡지 않는다 (duck 일 때만)')

# ======================================================================
# ⑤ 번역기 목소리(TTS) 증폭 — LoudnessEnhancer + KEY_PARAM_VOLUME 1.0
# ======================================================================
check('kt_loudness_import', 'import android.media.audiofx.LoudnessEnhancer' in main_kt,
      'LoudnessEnhancer import')
mg = re.search(r'const val TTS_BOOST_MB = (\d+)', main_kt)
check('kt_boost_range', bool(mg) and 900 <= int(mg.group(1)) <= 1200,
      'TTS_BOOST_MB = %s (900~1200mB)' % (mg.group(1) if mg else '없음'))
apply_l = body_of(main_kt, 'private fun applyLoudness(')
check('kt_loudness_apply', bool(apply_l) and 'LoudnessEnhancer(sessionId)' in apply_l,
      'applyLoudness() — 세션에 이펙트 생성')
check('kt_loudness_gain', 'setTargetGain(TTS_BOOST_MB)' in apply_l and '.enabled = true' in apply_l,
      '목표 이득 + 켜기')
check('kt_loudness_session_guard', 'sessionId <= 0' in apply_l, '세션이 0 이면 건너뛴다')
check('kt_loudness_in_init', 'applyLoudness(ttsSessionId(' in init_tts,
      'TTS 준비되면 세션에 건다')
check('kt_loudness_session_api', 'getMethod("getAudioSessionId")' in main_kt,
      '세션 번호는 플랫폼 API 로 얻는다 (빌드 스텁 호환)')
check('kt_loudness_retry', 'if (loudness == null) applyLoudness(ttsSessionId(engine))' in do_speak,
      '세션이 늦게 생기는 엔진도 다음 발화에서 한 번 더 시도')
check('kt_loudness_release', 'loudness?.release()' in main_kt, '창을 닫으면 이펙트를 푼다')
check('kt_tts_volume_one', 'KEY_PARAM_VOLUME, 1.0f' in do_speak, 'TTS 출력 음량 1.0f (최대)')

# ======================================================================
# ⑥ 여행 비서 AI 설명 = 덕킹 (AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK)
# ======================================================================
check('js_askai_duck', '{ duck: true }' in ask_ai and 'speakText(cleanAns, aiLang' in ask_ai,
      'askAi 설명 읽을 때 duck')
check('js_livefull_duck', '{ duck: true }' in live_speak, '라이브 전체화면 🔊 다시 듣기 duck')
check('js_ai_speak_btn_duck', html.count('{ duck: true }') >= 3, 'AI 설명 다시 듣기까지 duck (%d곳)'
      % html.count('{ duck: true }'))
check('js_general_no_duck', 'speakText(text, to, null)' in run_tr and 'duck' not in run_tr,
      '일반 번역 자동 읽기는 duck 없음 (음악 그대로)')
check('js_speakout_no_duck', 'speakText(text, code, function()' in speak_out and 'duck' not in speak_out,
      '🔊 일반 읽어 주기도 duck 없음')
check('js_speaktext_sig', bool(speak_text) and 'opts.duck' in speak_text,
      'speakText(text, code, onDone, opts)')
check('js_speaktext_obj_arg', "typeof onDone === 'object'" in speak_text,
      '세 번째 인자로 { duck:true } 만 넘겨도 받는다')
check('js_speaktext_passes', ", duck);" in speak_text, 'AND.speak 로 duck 을 넘긴다')
check('js_native_speak_duck', bool(native_speak) and 'wantDuck' in native_speak,
      'Native.speak(text, langTag, onDone, duck)')
check('js_native_speak_call', 'B.speak(s, String(langTag || \'ko-KR\'), wantDuck)' in native_speak,
      'AndroidBridge.speak(text, lang, duck)')
check('js_native_speak_fallback', native_speak.count('B.speak(') >= 2,
      '예전 APK(인자 둘)에서도 읽기는 된다')
check('kt_speak_bridge', 'fun speak(text: String, langTag: String, duck: Boolean): String' in main_kt,
      '@JavascriptInterface speak(text, langTag, duck)')
check('kt_duck_gain', bool(req_duck) and 'AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK' in req_duck,
      'requestDuckFocus() = GAIN_TRANSIENT_MAY_DUCK')
check('kt_duck_media_usage', 'USAGE_MEDIA' in req_duck, '음악 앱이 멈추지 않고 숙이게 미디어 사용')
check('kt_duck_in_dospeak', 'if (duck) requestDuckFocus()' in do_speak, 'duck=true 일 때만 잡는다')
check('kt_duck_release_done', bool(on_done) and 'abandonDuckFocus()' in on_done,
      '다 읽으면(onDone) 반납')
tts_errs = re.findall(r'override fun onError\([^\n]*\n\s*abandonDuckFocus\(\)', main_kt)
check('kt_duck_release_error', len(tts_errs) >= 2, '읽기 실패(onError)에도 반납')
check('kt_duck_release_stop', bool(stop_speak) and 'abandonDuckFocus()' in stop_speak,
      '멈추기(stopSpeaking)에서 반납')
check('kt_duck_release_pause', main_kt.count('abandonDuckFocus()') >= 8,
      'onPause·onDestroy 등 정리 자리에서도 반납 (%d곳)' % main_kt.count('abandonDuckFocus()'))

# speakText 행동 검사 — 앱 다리(fake)로 duck 전달 확인
SPEAK_HARNESS = r'''
var spoke = [];
var canSpeak = false;
var AND = { tts:true, speak: function(t, c, cb, duck){ spoke.push([String(t), String(c), !!duck]); if(cb) cb(); } };
function langInfo(c){ return { speak:'ko-KR', name:'한국어' }; }
function toast(){}
'''

try:
    ctx = quickjs.Context()
    ctx.eval(SPEAK_HARNESS)
    for src in (func_text(html, 'function aiSpeakDropCode('),
                func_text(html, 'function plainForDisplay('),
                func_text(html, 'function plainForSpeech('),
                speak_text):
        if not src:
            raise RuntimeError('speak helper 없음')
        ctx.eval(src)
    ctx.eval('speakText("안녕하세요", "ko", null, { duck: true });')
    ctx.eval('speakText("보통 번역", "ko", null);')
    ctx.eval('speakText("설명", "ko", { duck: true });')          # 세 번째 인자로 opts 만
    ctx.eval('speakText("콜백", "ko", function(){});')
    duck1 = ctx.eval('spoke[0][2]')
    duck2 = ctx.eval('spoke[1][2]')
    duck3 = ctx.eval('spoke[2][2]')
    duck4 = ctx.eval('spoke[3][2]')
    check('speak_duck_true', duck1 is True, 'speakText(..., {duck:true}) → AndroidBridge duck=true')
    check('speak_duck_false', duck2 is False, '일반 읽기는 duck=false')
    check('speak_duck_short', duck3 is True, '세 번째 인자 {duck:true} 도 인식')
    check('speak_callback_kept', duck4 is False, 'onDone 콜백을 넣어도 duck=false 그대로')
    check('speak_text_plain', '안녕하세요' in ctx.eval('spoke[0][0]'), '기호 정리 후 그대로 읽는다')
except Exception as e:                          # noqa: BLE001
    check('speak_quickjs', False, 'speakText 실행 실패: %s' % e)

# ======================================================================
# ⑦ 버전 · 파일 동일 · 문법
# ======================================================================
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 148')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.4.8')
check('ver_code_old', 'versionCode = 147' not in gradle, '예전 147 아님')
check('ver_name_old', 'versionName = "1.4.7"' not in gradle, '예전 1.4.7 아님')
check('js_footer', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.5.0')
check('js_footer_old', 'June bee Version 1.4.7' not in html, '예전 1.4.7 표기 없음')
check('js_help_music', '번역하는 동안에도 음악은 멈추지 않아요' in html, '설명서: 번역 중 음악 유지')
check('js_help_boost', '번역기 목소리는 음악보다 크게' in html, '설명서: 목소리 증폭')
check('js_help_duck', '여행 비서의 AI 설명을 읽어 줄 때는 음악이 살짝' in html, '설명서: AI 설명만 덕킹')

assets = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')
if os.path.exists(assets):
    same = open(assets, 'rb').read() == open(path, 'rb').read()
    check('bytes_same', same, 'index.html = assets/index.html')
else:
    check('bytes_same', False, 'assets/index.html 없음')

blocks = re.findall(r'<script>(.*?)</script>', html, re.S)
ok_js = True
for b in blocks:
    try:
        esprima.parseScript(b)
    except Exception as e:                      # noqa: BLE001
        ok_js = False
        print('     esprima:', e)
check('esprima', ok_js, '스크립트 %d블록 문법 통과' % len(blocks))

print()
if fails:
    print('FAILED %d/%d — %s' % (len(fails), checks[0], ', '.join(fails)))
    sys.exit(1)
print('ALL PASS (%d checks)' % checks[0])
