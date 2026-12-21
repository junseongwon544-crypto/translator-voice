# -*- coding: utf-8 -*-
"""v146 검사 — 🎧 이어폰 감도(짧은 말·작은 소리) + ⚡ 인식 뒤 번역 속도 단축.

준 신고(2026-12-16)
  "인식되고 나서 번역되기까지가 되게 오래 걸려"
  "이어폰으로 말할 때 인식이 조금 안 되는 거 같은데"

원인
  ① index.html gtxTranslate 의 순서가 clients5(확장 프로그램용) 두 개 → translateapis 였다.
     clients5 가 429·지연 응답을 내는 동안 매번 1~3초를 그대로 기다렸고, 타임아웃도 없었다.
  ② 앱(네이티브)에서는 인식기가 이미 침묵을 세고 srFinal 을 주는데, 조각 결과(interim)가
     한 번이라도 왔던 세션은 화면 대기속도를 한 번 더 셌다 — 대기 2초 + 네이티브 2초 = 체감 4초.
  ③ MainActivity EXTRA_SPEECH_INPUT_MINIMUM_LENGTH_MILLIS = 600ms → 이어폰으로 짧게 말한
     "네"·"얼마"·"가자" 가 통째로 무시됐다.
  ④ WhisperSpeech 는 블루투스(HFP/SCO) 마이크의 작은 입력을 그대로 VAD 에 넣어 무음으로 놓쳤다.

고친 내용
  index.html   : translateapis(gtx) 1순위 → clients5 두 개는 폴백. gtxFetch 에 AbortController
                 2200ms 타임아웃. 네이티브 마무리(srFinal)가 온 세션은 dialogFinalizeNow 로 즉시 번역.
  MainActivity : MINIMUM_LENGTH 200ms · 블루투스일 때 완전침묵 상한 1.2초 ·
                 ERROR_AUDIO 면 (수동 모드에서도) whisper 로 즉시 이어 듣기.
  WhisperSpeech: 블루투스일 때 PCM 2.0x 소프트웨어 게인(클리핑) · VAD 임계값 0.65배.

  python3 tests/bt_speed_v146.py [index.html 경로]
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
whisper_kt = open(os.path.join(SRC, 'WhisperSpeech.kt'), encoding='utf-8').read()
gradle = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-28s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-28s %s' % (name, detail))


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


gtx = body_of(html, 'function gtxTranslate(')
endpoints_js = body_of(html, 'function gtxEndpoints(')
race_js = func_text(html, 'function gtxRace(')
endpoints_full = func_text(html, 'function gtxEndpoints(')
fetchjs = body_of(html, 'function gtxFetch(')
parse_js = func_text(html, 'function gtxParse(')
gtx_full = func_text(html, 'function gtxTranslate(')
fetch_full = func_text(html, 'function gtxFetch(')
dialog = body_of(html, 'function dialogStart(')
finalize = body_of(html, 'function dialogFinalizeNow(')

print('v146 이어폰 감도 · 번역 속도 검사 —', path)

# ======================================================================
# ① 번역 엔드포인트 순서 — translateapis(gtx) 가 1순위
#   v148: 목록은 gtxEndpoints() 로 옴겼고, 그 목록을 '병렬 경주'로 돌린다 (순서는 그대로 유지)
# ======================================================================
check('js_gtx_found', bool(gtx), 'gtxTranslate()')
m = re.search(r'var chain = \[(.*?)\];', endpoints_js, re.S) or re.search(r'return \[(.*?)\];', endpoints_js, re.S)
chain = re.findall(r"'(https://[^']+)'", m.group(1)) if m else []
check('js_chain_len', len(chain) == 3, '체인 %d개 (3)' % len(chain))
check('js_chain_first_gtx', bool(chain) and 'translate.googleapis.com/translate_a/single' in chain[0]
      and 'client=gtx' in chain[0], '1순위 = translate.googleapis.com (gtx)')
check('js_chain_clients5_after',
      all('clients5' in u for u in chain[1:]) and 'clients5' not in chain[0],
      'clients5 두 개는 폴백(2·3순위)')
check('js_chain_no_dup', len(set(chain)) == len(chain), '중복 없음')
check('js_race_used', bool(race_js) and 'gtxRace(gtxEndpoints(qs))' in html,
      'v148: 목록은 병렬 경주(gtxRace)로 돌린다')

# ======================================================================
# ② gtxFetch — AbortController 2200ms 타임아웃
# ======================================================================
check('js_fetch_found', bool(fetchjs), 'gtxFetch()')
check('js_fetch_abort', 'AbortController' in fetchjs, 'AbortController 로 끊는다')
check('js_fetch_signal', 'signal' in fetchjs, 'fetch 옵션에 signal 을 넘긴다')
check('js_fetch_timer', 'setTimeout' in fetchjs and 'abort()' in fetchjs,
      '타이머가 울리면 abort()')
check('js_fetch_clear', 'clearTimeout' in fetchjs, '끝나면 타이머를 지운다 (누수 없음)')
check('js_fetch_guard', "typeof AbortController !== 'undefined'" in fetchjs,
      'AbortController 없는 옛 웹뷰에서도 동작')
mt = re.search(r'var GTX_TIMEOUT_MS = (\d+);', html)
check('js_timeout_const', bool(mt) and int(mt.group(1)) == 2200,
      'GTX_TIMEOUT_MS = %s (2200)' % (mt.group(1) if mt else '없음'))

# ======================================================================
# ③ 앱 네이티브 마무리(srFinal) → 기다리지 않고 즉시 번역
# ======================================================================
check('js_dialog_found', bool(dialog), 'dialogStart()')
check('js_flag_decl', 'var dialogNativeFinalCame = false;' in html, '이번 듣기 마무리 도착 표시')
check('js_flag_set', 'if(dialogNativeVad()) dialogNativeFinalCame = true;' in dialog,
      '앱 마무리 결과가 오면 표시')
check('js_flag_set_after_final',
      dialog.find('if(finalTxt.trim()){') < dialog.find('dialogNativeFinalCame = true;')
      < dialog.find('}else if(interim.trim()){'),
      '마무리(finalTxt) 자리에서만 표시한다')
check('js_flag_used_onend', 'dialogNativeFinalOnly() || dialogNativeFinalCame' in dialog,
      'onend 에서 두 경우 모두 즉시 확정')
check('js_flag_finalize', 'dialogFinalizeNow(pending)' in dialog, 'dialogFinalizeNow 로 넘긴다')
check('js_flag_reset_each_turn', 'dialogNativeFinalCame = false;' in dialog.split('try{')[1].split('r.onresult')[0],
      '듣기를 시작할 때마다 새로 센다')
check('js_flag_reset_finalize', 'dialogNativeFinalCame = false;' in finalize,
      '확정하면 표시를 지운다 (다음 문장에 영향 없게)')

# ======================================================================
# ④ 행동 검사 — quickjs 로 실제 체인·타임아웃을 돌려 본다
# ======================================================================
HARNESS = r'''
var __now = 0, __timers = [], __seq = 0, requested = [];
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
/* quickjs 에는 AbortController 가 없다 — 있는 것처럼 흉내 낸다 */
function AbortController(){
  var self = this;
  this.signal = { aborted:false, _l:[], addEventListener:function(t, f){ if(t === 'abort') self.signal._l.push(f); } };
  this.abort = function(){
    if(self.signal.aborted) return;
    self.signal.aborted = true;
    for(var i=0;i<self.signal._l.length;i++){ try{ self.signal._l[i](); }catch(e){} }
  };
}
var __hang = false, __abortAt = -1;
function fetch(url, opt){
  requested.push(url);
  return new Promise(function(resolve, reject){
    if(__hang && url.indexOf('translate.googleapis.com') >= 0){
      if(opt && opt.signal){
        opt.signal.addEventListener('abort', function(){ __abortAt = __now; reject(new Error('aborted')); });
      }
      return;                                  // 스스로는 영영 응답하지 않는다 (느린 서버)
    }
    Promise.resolve().then(function(){
      resolve({ ok:true, text:function(){ return Promise.resolve(JSON.stringify([['번역됨','원문']])); } });
    });
  });
}
'''


def new_ctx():
    ctx = quickjs.Context()
    ctx.eval(HARNESS)
    ctx.eval('var GTX_TIMEOUT_MS = %s;' % (mt.group(1) if mt else '2200'))
    # v148: 병렬 경주 상수 (1순위만 500ms 기다리고 나머지를 동시에 출발)
    mf = re.search(r'var GTX_FIRST_WAIT_MS = (\d+);', html)
    ctx.eval('var GTX_FIRST_WAIT_MS = %s;' % (mf.group(1) if mf else '500'))
    for src in (parse_js, fetch_full, endpoints_full, race_js, gtx_full):
        if not src:
            raise RuntimeError('함수를 찾지 못했습니다')
        ctx.eval(src)
    return ctx


def drain(ctx):
    for _ in range(200):
        try:
            if not ctx.execute_pending_job():
                return
        except Exception:                       # noqa: BLE001
            return


def pump(ctx, ms):
    ctx.eval('var __dl = __now + %d;' % ms)
    for _ in range(200):
        fired = ctx.eval('__fireNext(__dl)')
        drain(ctx)
        if not fired:
            return
    drain(ctx)


try:
    ctx = new_ctx()
    ctx.eval("var result = null; gtxTranslate('안녕', 'ko', 'en').then(function(t){ result = t; },"
             " function(e){ result = 'ERR:' + e.message; });")
    drain(ctx)
    first = ctx.eval('requested[0] || ""')
    got = ctx.eval('result')
    check('run_first_is_gtx', 'translate.googleapis.com' in first, '실제 1번 요청 = %s' % first[:52])
    check('run_ok_text', got == '번역됨', '번역 결과 = %s' % got)
    check('run_single_request', ctx.eval('requested.length') == 1, '한 번에 끝나면 폴백을 부르지 않는다')

    ctx = new_ctx()
    ctx.eval("var result = null; __hang = true;"
             "gtxTranslate('안녕', 'ko', 'en').then(function(t){ result = t; },"
             " function(e){ result = 'ERR:' + e.message; });")
    drain(ctx)
    check('run_slow_no_block', ctx.eval('result') is None, '느린 1순위에 매달려 있지 않다')
    # v148: 예전에는 2.2초를 기다린 뒤에야 다음 서버로 넘어갔다 — 이제는 0.5초에 나머지를 동시에 띄운다
    pump(ctx, 499)
    check('run_before_500', ctx.eval('result') is None and ctx.eval('requested.length') == 1,
          '0.5초 전에는 1순위만 달린다')
    pump(ctx, 1)
    check('run_race_at_500', ctx.eval('requested.length') == 3,
          '500ms 에 나머지 끝점을 동시에 띄운다 (요청 %s개)' % ctx.eval('requested.length'))
    check('run_race_result', ctx.eval('result') == '번역됨',
          '0.5초에 바로 번역 결과 = %s (예전 2.2초 대기 없음)' % ctx.eval('result'))
    check('run_race_abort', ctx.eval('__abortAt') == 500,
          '막혀 있던 1순위 요청은 그 순간 끊는다 (abortAt=%s)' % ctx.eval('__abortAt'))
except Exception as e:                          # noqa: BLE001
    check('run_quickjs', False, 'quickjs 실행 실패: %s' % e)

# ======================================================================
# ⑤ MainActivity — 짧은 말 · 이어폰 침묵 상한 · ERROR_AUDIO 폴백
# ======================================================================
check('kt_min_len_200', 'EXTRA_SPEECH_INPUT_MINIMUM_LENGTH_MILLIS, 200L' in main_kt,
      'MINIMUM_LENGTH_MILLIS = 200L')
check('kt_min_len_old_gone', 'EXTRA_SPEECH_INPUT_MINIMUM_LENGTH_MILLIS, 600L' not in main_kt,
      '예전 600ms 아님')
listen = body_of(main_kt, 'private fun listenWithRecognizer(')
check('kt_bt_silence_cap', 'WhisperSpeech.bluetoothMic' in listen
      and 'coerceIn(450L, 1200L)' in listen, '이어폰일 때 완전침묵 상한 1.2초')
check('kt_phone_silence_kept', 'coerceIn(450L, 2000L)' in listen, '폰 마이크는 예전 상한(2초) 그대로')
check('kt_bt_silence_applied',
      'EXTRA_SPEECH_INPUT_COMPLETE_SILENCE_LENGTH_MILLIS, silenceMs' in listen,
      '인텐트에 silenceMs 를 넣는다')
err = body_of(main_kt, 'override fun onError(error: Int)')
check('kt_audio_fallback', 'SpeechRecognizer.ERROR_AUDIO && hasMic() && whisperReady()' in err,
      'ERROR_AUDIO + 마이크·모델 준비됨')
check('kt_audio_fallback_call', 'fallbackToWhisper("bt_audio")' in err, 'whisper 로 즉시 이어 듣기')
check('kt_audio_before_continuing', err.find('fallbackToWhisper("bt_audio")') < err.find('srContinuing &&'),
      '이어 듣기 재시작보다 먼저 판단')
check('kt_audio_after_cleanup',
      err.find('Recognizer.BUSY') < err.find('fallbackToWhisper("bt_audio")')
      or err.find('ERROR_RECOGNIZER_BUSY') < err.find('fallbackToWhisper("bt_audio")'),
      '인식기를 버린 뒤에 whisper 로')

# ======================================================================
# ⑥ WhisperSpeech — 블루투스 2.0x 게인 · VAD 0.65배
# ======================================================================
g = re.search(r'private const val BT_GAIN = ([\d.]+)f', whisper_kt)
check('ws_gain_const', bool(g) and float(g.group(1)) == 2.0, 'BT_GAIN = %s (2.0)' % (g.group(1) if g else '없음'))
v = re.search(r'private const val BT_VAD_SCALE = ([\d.]+)f', whisper_kt)
check('ws_vad_const', bool(v) and abs(float(v.group(1)) - 0.65) < 1e-6,
      'BT_VAD_SCALE = %s (0.65)' % (v.group(1) if v else '없음'))
gain = body_of(whisper_kt, 'private fun applyBluetoothGain(')
check('ws_gain_found', bool(gain), 'applyBluetoothGain()')
check('ws_gain_mul', 'BT_GAIN' in gain, 'PCM 에 BT_GAIN 을 곱한다')
check('ws_gain_clip', 'Short.MIN_VALUE' in gain and 'Short.MAX_VALUE' in gain, 'Short 범위로 클리핑')
check('ws_gain_loop', 'for (i in frame.indices)' in gain, '샘플마다 적용')
session = body_of(whisper_kt, 'private fun runSession(')
check('ws_gain_call', 'if (btTuned) applyBluetoothGain(copy)' in session, '블루투스일 때만 게인')
check('ws_gain_before_store', session.find('applyBluetoothGain(copy)') < session.find('frames.add(copy)'),
      '저장 전에 키운다 (Whisper 에 키운 소리가 간다)')
check('ws_gain_before_db', session.find('applyBluetoothGain(copy)') < session.find('frameDb(copy)'),
      'VAD 계산도 키운 소리로')
check('ws_vad_margin', 'db > noiseDb + marginDb' in session, '발화 판정에 marginDb')
check('ws_peak_margin', 'peakDb < noiseDb + peakMarginDb' in session, '약한 소리 판정도 완화')
check('ws_scale_used', 'NOISE_MARGIN_DB * BT_VAD_SCALE' in session
      and 'PEAK_MARGIN_DB * BT_VAD_SCALE' in session, '블루투스에서 0.65배')
check('ws_tuned_once', 'val btTuned = bluetoothMic' in session, '듣는 도중 값이 바뀌지 않게 한 번만')
check('ws_non_bt_kept', 'else NOISE_MARGIN_DB' in session and 'else PEAK_MARGIN_DB' in session,
      '폰 마이크 기준은 그대로')

# ======================================================================
# ⑦ 버전 · 파일 동일 · 문법
# ======================================================================
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 146')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.4.6')
check('ver_code_old', 'versionCode = 145' not in gradle, '예전 145 아님')
check('ver_name_old', 'versionName = "1.4.5"' not in gradle, '예전 1.4.5 아님')
check('js_footer', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.5.0')
check('js_footer_old', 'June bee Version 1.4.5' not in html, '예전 1.4.5 표기 없음')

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
