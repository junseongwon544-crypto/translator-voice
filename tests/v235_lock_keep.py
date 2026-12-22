# -*- coding: utf-8 -*-
"""v235 검사 — 🔒 켜놓기 '계속 듣기' · 문장 끝 대기 1.6초 · 일시 오류 재시도 · 🔇 마이크 감도(먼 소리 컷)

준 제보(2026-12-19): "마이크 감도를 엄청 높여 놨나 봐. TV에서 나오는 소리를 번역기가 다 알아듣고 있어.
                    근데 켜 놓기 모드에 시간이 너무 짧아. 켜 놓기가 이번엔 안 돼. 다른 건 정상 작동하는 것 같아."

v235 동작
  · 🔒 켜놓기는 사용자가 ⏹ 로 끄기 전까지 계속 듣는다 — 한 문장을 번역해도 끄지 않고 250ms 뒤 다음 문장을 듣는다
  · 문장 끝 대기는 0.7초 → 1.6초 (말을 잠깐 쉬어도 문장이 잘리지 않게)
  · onend 는 곧바로 마이크를 다시 열지 않는다 (확정 직전에 마이크를 열었다 닫던 v234 의 '켜놓기가 안 되는' 원인)
  · 일시 오류(audio-capture·busy·network)는 켜놓기를 끄지 않고 700ms 뒤 다시 듣는다 (5번까지)
  · 읽어 주는 중이면 읽기가 끝난 뒤에 마이크를 연다 (읽던 소리를 끊지 않는다)
  · 앱을 벗어나면(마이크가 실제로 닫히면) 켜놓기 표시도 함께 끈다
  · DeepgramSpeech 일반 모드 — 절대 최소 음량(-38dB) + 게이트 마진 12dB + 최소 발화 -40dB (TV·멀리서 나는 소리 컷)

index.html 안의 블록·함수를 그대로 떼어 QuickJS 로 실행한다(가짜 타이머·가짜 DOM·가짜 인식기).

  python3 tests/v235_lock_keep.py [index.html 경로]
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
GRADLE = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')
GRADLE_TXT = open(GRADLE, encoding='utf-8').read() if os.path.exists(GRADLE) else ''
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')


def kt_fun(src, name):
    """Kotlin 함수 본문 — 'fun name(' 부터 같은 깊이의 닫는 '    }' 까지 (테스트용 얇은 추출)"""
    i = src.find('fun ' + name + '(')
    if i < 0:
        return ''
    j = src.find('\n    }', i)
    return src[i:j + 6] if j > 0 else src[i:]


def kt(name):
    p = os.path.join(JAVA, name)
    return open(p, encoding='utf-8').read() if os.path.exists(p) else ''


DG_KT = kt('DeepgramSpeech.kt')
WH_KT = kt('WhisperSpeech.kt')
MAIN_KT = kt('MainActivity.kt')

NONKO = ['en', 'ja', 'zh', 'th', 'vi', 'es']
LANGS = ['ko'] + NONKO
HANGUL = re.compile(r'[\uac00-\ud7af]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-100s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-100s %s' % (name, detail))


def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        return ''
    k = src.find('{', i)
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


def grab(a, b):
    i = html.find(a)
    if i < 0:
        return ''
    j = html.find(b, i + len(a))
    return html[i:j + len(b)] if j >= 0 else html[i:]


print('v235 검사 —', path)

# ======================================================================
print('\n[① 버전 · 파일 · 문법 · 공지]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 320', vc is not None and int(vc.group(1)) == 320, vc.group(1) if vc else '')
check('gradle versionName 1.0.120', vn is not None and vn.group(1) == '1.0.120', vn.group(1) if vn else '')
check('푸터 1.0.120', '<div class="footver">June bee Version 1.0.120</div>' in html)
check('여행비서 버전 표기 1.0.120', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.120<', html) is not None)
check('appVersion 7개 국어 = 1.0.120 · 1.0.120 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.120'[^}]*es:'June bee Version 1\.0\.120'\}", html) is not None
      and html.count('1.0.120') == 9, str(html.count('1.0.120')))
cards = re.findall(r'✨ June bee v235 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v235 공지 카드 7개 국어 · 비한국어 6장 한국어 0건',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v235 공지가 v234 카드보다 앞 · 7개 국어 (v239 카드가 그 위에 붙는다)',
      html.find('✨ June bee v235 ') < html.find('✨ June bee v234 ') and html.count('✨ June bee v235 ') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v320 " % lg) in html for lg in LANGS))
check('v235 공지 한국어 — 켜놓기 계속 · 1.6초 · 감도(먼 소리 컷)',
      len(cards) == 7 and all(k in cards[0] for k in ['켜놓기', '계속', '1.6초', '감도', 'TV']),
      (cards[0][:90] if cards else ''))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js = True
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        print('     esprima block %d:' % bi, str(e)[:160])
check('esprima — 모든 <script>', ok_js, '스크립트 %d블록' % len(blocks_js))
check('assets/index.html 과 바이트 동일',
      os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# ======================================================================
print('\n[② 🔒 켜놓기 — 끄기 전까지 계속 듣기 (quickjs)]')
# ======================================================================
HARNESS = r'''
/* ---------------- 가짜 시계 · 타이머 ---------------- */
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
  for(var i = 0; i < timers.length; i++) a.push(timers[i].due - __now);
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
  return b;
}
var els = {};
function $(id){
  if(!els[id]) els[id] = { textContent: '', hidden: true, style: {}, classList: cls() };
  return els[id];
}
var micLockBtn = fakeBtn(), micLockBtn2 = fakeBtn();
var micLockLabel = $('micLockLabel'), micLockLabel2 = $('micLockLabel2');
micLockLabel.textContent = '🔒 켜놓기'; micLockLabel2.textContent = '🔒 켜놓기';

/* ---------------- 가짜 상태 · 스텁 ---------------- */
var input = { value: '' };
var recog = { fake: 1 }, listening = false, which = 'src', holdTimer = null;
var baseText = '', lockedListen = false, lockSilenceTimer = null, pointerHolding = false;
var heard = false, tgtSpeechBuf = '', lockFinalizing = false, lockSessionInterim = false;
var appPaused = false;
var GATHER_MS = 700, GATHER_MS_2 = 700;
var startCalls = [], stopRecogCalls = 0, translateCalls = [];
var blockedNow = false, leftMsNow = 0;
function v177Blocked(){ return blockedNow; }
function v177LeftMs(){ return leftMsNow; }
function startListen(w, lock, keep){ startCalls.push([w, !!lock, !!keep]); listening = true; which = w; return true; }
function stopRecog(){ stopRecogCalls++; listening = false; recog = null; }
function finishListenTranslation(w){ translateCalls.push(w); }
function uiT(k){ return (k === 'lock') ? '🔒 켜놓기' : k; }
function paintBigMicBtnsSafe(){ return true; }
function paintHeartbeat(){ return true; }
var r = {};
function t(name, got){ r[name] = got; }
'''

TESTS = r'''
/* ============ ① 문장을 번역해도 켜놓기는 꺼지지 않고 다음 문장을 듣는다 ============ */
micLockLabel.textContent = '⏹ 멈추기';
lockedListen = true; heard = true; input.value = '안녕하세요';
t('w_wait', lockWaitMs('src'));
startCalls = []; translateCalls = [];
finishLockedTurn('src');
t('a_locked_still', lockedListen);
t('a_label_keep', micLockLabel.textContent);
t('a_translate', translateCalls.slice());
t('a_restart_delay', pendingDelays());
t('a_start_before', startCalls.length);
advance(249);
t('a_start_249', startCalls.length);
advance(1);
t('a_start_250', startCalls.length);
t('a_start_args', startCalls.length ? startCalls[0] : null);
t('a_new_text_cleared', [input.value, heard, baseText, tgtSpeechBuf]);   /* 입력칸은 직전 문장이 남고, 받아 적기는 새로 */

/* ============ ② 두 번째 문장도 그대로 이어 듣는다 (반복해도 살아 있다) ============ */
listening = false; which = 'src'; lockedListen = true;
startCalls = []; translateCalls = [];
for(var i = 0; i < 3; i++){
  heard = true; input.value = '문장' + i;
  finishLockedTurn('src');
  advance(250);
}
t('b_locked', lockedListen);
t('b_starts', startCalls.length);
t('b_translates', translateCalls.length);

/* ============ ③ 이미 듣고 있으면 또 열지 않는다 ============ */
startCalls = [];
listening = true; lockedListen = true;
heard = true; input.value = '이미 듣는 중';
finishLockedTurn('src');
listening = true;                        // 확정 직후 다른 경로가 이미 듣고 있는 상황
advance(250);
t('c_no_dup', startCalls.length);

/* ============ ④ 읽어 주는 중에는 읽기가 끝난 뒤에 연다 ============ */
startCalls = []; listening = false; lockedListen = true;
blockedNow = true; leftMsNow = 900;
heard = true; input.value = '읽어 주는 중';
finishLockedTurn('src');
advance(250);
t('d_blocked_start', startCalls.length);
t('d_retry_left', pendingDelays().length ? pendingDelays()[0] : -1);
blockedNow = false;
advance(2000);
t('d_after_tts', startCalls.length);

/* ============ ⑤ 앱을 벗어나 있으면(paused) 마이크를 열지 않는다 ============ */
startCalls = []; listening = false; lockedListen = true;
heard = true; input.value = '앱 밖';
appPaused = true;
finishLockedTurn('src');
advance(250);
t('e_paused_start', startCalls.length);
appPaused = false;

/* ============ ⑥ 사용자가 ⏹ 로 끄면 예약된 다음 듣기도 취소된다 ============ */
startCalls = []; listening = false; lockedListen = true;
heard = true; input.value = '끄기 직전';
finishLockedTurn('src');
t('f_pending', pendingDelays());
clearMicLock();
t('f_locked_off', lockedListen);
advance(2000);
t('f_no_start', startCalls.length);

/* ============ ⑦ 일시 오류는 켜놓기를 끄지 않고 다시 듣는다 (5번까지) ============ */
lockedListen = true; startCalls = []; listening = false;
t('g_retryable_audio', v235LockRetryable('audio-capture'));
t('g_retryable_network', v235LockRetryable('network'));
t('g_retryable_busy', v235LockRetryable('busy'));
t('g_retryable_other', v235LockRetryable('some-weird-code'));
t('g_no_retry_perm', v235LockRetryable('not-allowed'));
t('g_no_retry_service', v235LockRetryable('service-not-allowed'));
t('g_no_retry_lang', v235LockRetryable('language-not-supported'));
t('g_no_retry_aborted', v235LockRetryable('aborted'));
var retry = [];
for(var k = 0; k < 7; k++) retry.push(v235LockRetry('src'));
t('g_retry_seq', retry);
t('g_locked_after_max', lockedListen);          // 끄는 것은 부른 쪽(onerror) 몫 — 함수는 false 만 돌려준다
t('g_retry_delay', pendingDelays());
advance(2000);
t('g_retry_starts', startCalls.length);

/* ============ ⑧ 문장이 한 번 성공하면 오류 카운터가 초기화된다 ============ */
lockedListen = true; listening = false; v235LockErrors = 4;
v235LockHeard();
t('h_errors_reset', v235LockErrors);

/* ============ ⑨ 무음 세션(onend·no-speech)도 250ms 뒤 다시 듣는다 ============ */
lockedListen = true; listening = false; startCalls = [];
v235LockContinue('tgt');
t('i_delay', pendingDelays());
advance(250);
t('i_args', startCalls.length ? startCalls[0] : null);

JSON.stringify(r);
'''

WIRING = '\n'.join([
    func_src(html, 'clearMicLock'),
    func_src(html, 'lockWaitMs'),
    func_src(html, 'armLockSilenceTimer'),
    func_src(html, 'lockSilenceLeftMs'),
    func_src(html, 'lockNativeVad'),
    func_src(html, 'lockNativeFinalOnly'),
    func_src(html, 'finishLockedTurn'),
    grab('/* ==== v235 lock continue', '/* ==== /v235 lock continue ==== */'),
])

js = HARNESS + '\n' + WIRING + '\n' + TESTS
if os.environ.get('V235_DUMP'):
    open(os.environ['V235_DUMP'], 'w', encoding='utf-8').write(js)

ctx = quickjs.Context()
try:
    raw = ctx.eval(js)
    got = json.loads(raw)
except Exception as e:
    print('quickjs 실행 실패:', e)
    sys.exit(1)

check('lockWaitMs — v254 켜놓기 1.3초 고정 (v235 1.6초 · GATHER_MS 0.7초가 아니다)', got.get('w_wait') == 1300, repr(got.get('w_wait')))
check('문장을 번역해도 켜놓기가 켜져 있다 (v121 의 한 문장용을 되돌림)', got.get('a_locked_still') is True)
check('버튼도 ⏹ 멈추기 그대로', got.get('a_label_keep') == '⏹ 멈추기', repr(got.get('a_label_keep')))
check('그 문장은 한 번 번역한다', got.get('a_translate') == ['src'], repr(got.get('a_translate')))
check('다음 문장 듣기를 250ms 뒤로 예약', got.get('a_restart_delay') == [250], repr(got.get('a_restart_delay')))
check('249ms 에는 아직 열지 않는다', got.get('a_start_249') == 0, repr(got.get('a_start_249')))
check('250ms 에 다음 문장 듣기를 연다 — 같은 쪽(src) · 켜놓기 유지 · 새 문장', got.get('a_start_args') == ['src', True, False],
      repr(got.get('a_start_args')))
check('새 문장 준비 — 직전 문장은 화면에 남고 받아 적기(heard·baseText·tgtSpeechBuf)는 비운다',
      got.get('a_new_text_cleared') == ['안녕하세요', False, '', ''], repr(got.get('a_new_text_cleared')))
check('세 문장을 이어 말해도 켜놓기가 살아 있다', got.get('b_locked') is True)
check('문장마다 다시 듣기 (3번)', got.get('b_starts') == 3, repr(got.get('b_starts')))
check('문장마다 한 번씩 번역 (3번)', got.get('b_translates') == 3, repr(got.get('b_translates')))
check('이미 듣고 있으면 또 열지 않는다', got.get('c_no_dup') == 0, repr(got.get('c_no_dup')))
check('읽어 주는 중에는 마이크를 열지 않는다', got.get('d_blocked_start') == 0, repr(got.get('d_blocked_start')))
check('읽기가 끝나는 시간만큼 미룬다 (900+150ms)', got.get('d_retry_left') == 1050, repr(got.get('d_retry_left')))
check('읽기가 끝나면 다시 듣는다', got.get('d_after_tts') == 1, repr(got.get('d_after_tts')))
check('앱을 벗어나 있으면 마이크를 열지 않는다', got.get('e_paused_start') == 0, repr(got.get('e_paused_start')))
check('⏹ 로 끄면 예약된 다음 듣기도 취소', got.get('f_locked_off') is False and got.get('f_no_start') == 0,
      'pending=%s start=%s' % (got.get('f_pending'), got.get('f_no_start')))
check('일시 오류는 재시도한다 (audio-capture · network · busy · 모르는 코드)',
      all(got.get('g_retryable_%s' % k) is True for k in ['audio', 'network', 'busy', 'other']),
      repr([got.get('g_retryable_%s' % k) for k in ['audio', 'network', 'busy', 'other']]))
check('권한·서비스·언어·중단은 재시도하지 않는다',
      all(got.get('g_no_retry_%s' % k) is False for k in ['perm', 'service', 'lang', 'aborted']),
      repr([got.get('g_no_retry_%s' % k) for k in ['perm', 'service', 'lang', 'aborted']]))
check('일시 오류 5번까지는 켜놓기 유지, 6번째에 false(끈다)', got.get('g_retry_seq') == [True] * 5 + [False] * 2,
      repr(got.get('g_retry_seq')))
check('재시도는 700ms 뒤 다시 듣는다 (여러 번 겹쳐도 예약은 하나)',
      got.get('g_retry_delay') == [700] and got.get('g_retry_starts') == 1,
      '%s %s' % (got.get('g_retry_delay'), got.get('g_retry_starts')))
check('문장이 한 번 성공하면 오류 카운터 0', got.get('h_errors_reset') == 0, repr(got.get('h_errors_reset')))
check('무음 세션은 250ms 뒤 같은 쪽 재개', got.get('i_delay') == [250] and got.get('i_args') == ['tgt', True, False],
      '%s %s' % (got.get('i_delay'), got.get('i_args')))

# ======================================================================
print('\n[③ 정적 — onend · onerror · 앱 pause · 문장 끝 대기]')
# ======================================================================
onend = grab("      r.onend = function(){\n        if(recog !== r) return;", "      // 앱(Whisper)은 무음이 이만큼")
check('onend — 말이 있었던 세션은 곧바로 마이크를 다시 열지 않는다 (확정 직전 열었다 닫던 churn 제거)',
      'keepLockSilenceTimer(w);\n            return;' in onend and "startListen(w || 'src', true, true)" not in onend)
check('onend — 말이 없던 세션은 켜놓기를 끄지 않고 다시 듣는다', 'v235LockContinue(w || \'src\')' in onend)
onerr = grab("      r.onerror = function(ev){", "      r.onend = function(){")
check('onerror — no-speech · 일시 오류에도 켜놓기는 꺼지지 않는다',
      'v235LockContinue(w || \'src\')' in onerr and 'v235LockRetry(w || \'src\')' in onerr)
check('clearMicLock — 예약된 다음 듣기·오류 카운터를 함께 정리', 'v235LockStop' in func_src(html, 'clearMicLock'))
pause = grab('  function onAppPause(){', '  function onAppResume(){')
check('앱 pause — 마이크가 닫히므로 켜놓기 표시도 함께 끈다 (버튼은 ⏹ 인데 안 듣던 상태)',
      'clearMicLock' in pause and 'lockedListen' in pause)
sl = func_src(html, 'startListen')
check('startListen — 켜놓기만 lockWaitMs(1.6초), 수동·자동은 GATHER_MS(0.7초) 그대로',
      "var holdSilMs = isLocked ? lockWaitMs(w) : ((w === 'tgt') ? GATHER_MS_2 : GATHER_MS);" in sl
      and 'if(!isLocked && pointerHolding) holdSilMs = HOLD_SILENCE_MS;' in sl)
check('finishLockedTurn — clearMicLock() 을 부르지 않는다 (끄지 않고 계속 듣는다)',
      'clearMicLock()' not in func_src(html, 'finishLockedTurn')
      and 'v235LockContinue(w)' in func_src(html, 'finishLockedTurn'))
check('v235LockContinue — 읽어 주는 중(v177Blocked)이면 그 뒤로 미룬다',
      'v177Blocked()' in grab('  function v235LockContinue(', '/* ==== /v235 lock continue'))
check('V235_LOCK_WAIT_MS = 1300 (v254) · 재시작 250ms · 재시도 700ms · 최대 5번',
      'var V235_LOCK_WAIT_MS = 1300;' in html and 'var V235_LOCK_RESTART_MS = 250;' in html
      and 'var V235_LOCK_RETRY_MS = 700;' in html and 'var V235_LOCK_MAX_ERRORS = 5;' in html)

# ======================================================================
print('\n[④ 🔇 마이크 감도 — 일반 모드는 먼 소리를 받아 적지 않는다 (Kotlin)')
# ======================================================================
check('DeepgramSpeech — 일반 모드 절대 최소 음량 -48dB (v309: -38 → -48 · 조용한 목소리·짧은 단어도 연결)',
      'private const val NORMAL_FLOOR_DB = -48.0' in DG_KT
      and 'val gateFloorDb = if (s.earphone) earFloorCfg' in DG_KT
      and 'maxOf(noiseDb + NOISE_GATE_MARGIN_DB, NORMAL_FLOOR_DB)' in DG_KT
      and 'val loudNow = db > gateFloorDb' in DG_KT)
check('DeepgramSpeech — 일반 게이트 마진 6dB (v309: 12 → 6dB)', 'private const val NOISE_GATE_MARGIN_DB = 6.0' in DG_KT)
check('DeepgramSpeech — 일반 최소 발화 -44dB → -40dB (말 아닌 소리를 말로 안 본다)',
      'private const val VOICED_DB = -40.0' in DG_KT)
check('DeepgramSpeech — 이어폰 모드 완화 기준(EAR_-54 · 8dB)은 그대로 · 게이트는 v237 튜닝값(earGateCfg)을 따른다',
      'private const val EAR_VOICED_DB = -54.0' in DG_KT and 'private const val EAR_PEAK_MARGIN_DB = 8.0' in DG_KT
      and 'val softGateOn = if (s.earphone) earGateCfg else NOISE_GATE_ENABLED' in DG_KT)
check('DeepgramSpeech — 일반 모드 과증폭 없음 (BT 입력만 2.0배 · 이어폰은 v237 earGain 기본 1.8배)',
      'private const val BT_GAIN = 2.0f' in DG_KT and 'private const val EAR_GAIN_DEFAULT = 1.8f' in DG_KT
      and 'if (s.earphone) applyBluetoothGain(copy, earGainCfg)' in DG_KT
      and 'else if (btTuned) applyBluetoothGain(copy, BT_GAIN)' in DG_KT)
check('WhisperSpeech — 최소 발화 음량 -44dB → -40dB (오프라인·키 없음 경로도 같은 기준)',
      'private const val VOICED_DB = -40.0' in WH_KT)
check('MainActivity — setSilenceMs 는 그대로 (수동·자동 0.7초, 이어폰 최소 1,450ms)',
      'whisperSilenceMs = ms.coerceIn(300, WhisperSpeech.MAX_MS)' in MAIN_KT)


# ======================================================================
print('\n[⑤ 🎧 이어폰 모드 → 자동/수동 전환 시 이어폰 모드 자동 OFF]')
# ======================================================================
dlg = grab("  dialogBtn.addEventListener('click', function(){", "  function flipListen(){")
check('자동 대화 버튼 — 이어폰 모드에서도 잠기지 않고, 누르면 이어폰 모드를 먼저 끄고 자동 대화를 켠다',
      "if(typeof v221EarOn !== 'undefined' && v221EarOn) return;" not in dlg
      and "v235EarOffForMode('dialog')" in dlg
      and dlg.find("v235EarOffForMode('dialog')") < dlg.find('dialogOn = true;'))
wire = grab("  function wireMic(btn, w){", "  function wireHoldEndNever()") or grab("  function wireMic(btn, w){", "  // ---- 켜놓기")
check('수동 마이크(micBtn·micBtn2) — 누르는 순간 이어폰 모드를 먼저 끄고 그대로 수동 듣기',
      "v235EarOffForMode('mic')" in wire and wire.find("v235EarOffForMode('mic')") < wire.find('holdStart(btn, w, e);'))
lockbtn = grab("  if(micLockBtn){\n    micLockBtn.addEventListener('click'", "  // ---- 자동 대화 모드")
check('🔒 켜놓기 두 버튼 — 누르면 이어폰 모드를 먼저 끄고 켜놓기로 듣는다',
      lockbtn.count("v235EarOffForMode('mic-lock')") == 2
      and lockbtn.find("v235EarOffForMode('mic-lock')") < lockbtn.find("startLockedListen('src')"))
lock_src = func_src(html, 'v232SyncEarDialogLock')
check('v232SyncEarDialogLock — v235: disabled 잠금 제거 (disabled=false · opacity·pointerEvents 해제 · aria-disabled 제거)',
      'b.disabled = false' in lock_src and "b.style.opacity = ''" in lock_src
      and "b.style.pointerEvents = ''" in lock_src and 'removeAttribute' in lock_src
      and 'b.disabled = ear' not in lock_src)
check('v232EarDialogLocked — 더 이상 잠기지 않는다(false)', 'function v232EarDialogLocked(){ return false; }' in html)
ear_start = func_src(html, 'v221EarStart')
check('이어폰 모드를 켜면 자동 대화·🔒 켜놓기는 먼저 꺼진다 (같은 마이크를 다투지 않게)',
      'clearMicLock' in ear_start and 'stopDialog' in ear_start)

H = r'''
var __seq = 1, timers = [];
function setTimeout(fn, ms){ var id = __seq++; timers.push({ id:id, fn:fn }); return id; }
function clearTimeout(id){ for(var i = timers.length - 1; i >= 0; i--){ if(timers[i].id === id) timers.splice(i, 1); } }
var v221EarOn = false, lockedListen = false, calls = [];
function v221EarStop(){ calls.push('earStop'); v221EarOn = false; return true; }
function clearMicLock(){ calls.push('clearLock'); lockedListen = false; return true; }
function stopRecog(){ calls.push('stopRecog'); return true; }
function v232SyncEarDialogLock(){ calls.push('sync'); return true; }
var r = {};
function t(k, v){ r[k] = v; }
'''
T = r'''
t('off_when_off', v235EarOffForMode('mic'));
t('calls_off', calls.slice());
v221EarOn = true; lockedListen = true; calls = [];
t('off_when_on', v235EarOffForMode('dialog'));
t('calls_on', calls.slice());
t('ear_after', v221EarOn);
t('locked_after', lockedListen);
JSON.stringify(r);
'''
W = func_src(html, 'v235EarOnNow') + '\n' + func_src(html, 'v235EarOffForMode')
try:
    eo = json.loads(quickjs.Context().eval(H + '\n' + W + '\n' + T))
except Exception as e:
    print('quickjs 실행 실패(이어폰 전환):', e)
    sys.exit(1)
check('이어폰 모드가 꺼져 있으면 아무 것도 하지 않는다', eo.get('off_when_off') is False and eo.get('calls_off') == [],
      repr(eo.get('calls_off')))
check('이어폰 모드가 켜져 있으면 끄고(earStop) · 켜놓기 표시도 내리고 · 인식기 정리',
      eo.get('off_when_on') is True and eo.get('calls_on') == ['earStop', 'clearLock', 'stopRecog', 'sync'],
      repr(eo.get('calls_on')))
check('전환 뒤에는 이어폰 모드·켜놓기가 모두 꺼진 상태', eo.get('ear_after') is False and eo.get('locked_after') is False)


# ======================================================================
print('\n[⑥ 🎧 블루투스 이어폰 마이크(SCO) — 어떤 모드에서도 쓰지 않는다]')
# ======================================================================
acq = kt_fun(MAIN_KT, 'acquireBluetoothMic')
# v239: SCO 경로는 '이어폰 모드 + 🎧 이어폰 마이크로 듣기(테스트) 토글(기본 OFF)' 일 때만 — 그 밖은 v235 그대로 폰 본체 마이크
_gate = acq.find('if (earphoneMode && earphoneBtMicTest) {')
check('MainActivity — acquireBluetoothMic: SCO(startBluetoothSco·setCommunicationDevice·isBluetoothScoOn=true)는 earphoneMode && earphoneBtMicTest 가지 안에만 있다',
      bool(acq) and _gate >= 0
      and _gate < acq.find('startBluetoothSco') and _gate < acq.find('setCommunicationDevice')
      and _gate < acq.find('isBluetoothScoOn = true'))
check('MainActivity — acquireBluetoothMic: 토글 밖(기본)은 v235 그대로 — releaseBluetoothMic(force=true) + WhisperSpeech.bluetoothMic = false + return false',
      acq.rfind('releaseBluetoothMic(force = true)') > _gate and acq.rfind('WhisperSpeech.bluetoothMic = false') > _gate
      and re.search(r'return false\s*\}\s*$', acq) is not None)
check('MainActivity — beginListen 은 여전히 acquireBluetoothMic() 를 거친다 (기본은 폰 마이크, 테스트 토글 때만 SCO)',
      'acquireBluetoothMic()' in kt_fun(MAIN_KT, 'beginListen'))
check('DeepgramSpeech — useBluetoothInput: s.earphone && earBtMicTestOn 일 때만 SCO 입력 · 그 밖은 false (수동 · 🔒 켜놓기 · 자동 대화 · 이어폰 기본)',
      'private fun useBluetoothInput(s: Session): Boolean {' in DG_KT
      and 'if (!(s.earphone && earBtMicTestOn)) return false' in DG_KT and 'val cur = am.communicationDevice' in DG_KT
      and DG_KT.split('private fun useBluetoothInput(s: Session): Boolean {')[1][:400].count('return false') >= 1
      and '@Volatile private var earBtMicTestOn = false' in DG_KT
      and 'fun setEarphoneBtMicTest(on: Boolean)' in DG_KT)
check('WhisperSpeech — bluetoothMic 은 false 로만 유지 (SCO 대기·VOICE_COMMUNICATION·BT 게인 경로는 기본 꺼짐)',
      'return false' in DG_KT and 'WhisperSpeech.bluetoothMic = false' in MAIN_KT)
check('v235 공지 — 블루투스 이어폰을 끼고 있어도 폰 마이크로만 듣는다는 안내 (7개 국어)',
      len(cards) == 7 and all(('SCO' in c) for c in cards))

print('\n' + '=' * 74)
print('%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패 목록:')
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('v235 모든 검사 통과 ✅')
