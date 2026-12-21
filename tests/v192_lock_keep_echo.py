# -*- coding: utf-8 -*-
"""v192 검사 — ① 🔒 켜놓기에서 지난 문장이 새 말 앞에 붙던 문제 (빈 onend 재시작)
                  ② 읽는 중에 마이크를 누르면 읽던 소리의 꼬리("I love")를 받아 적던 문제
                  ③ 자동모드에서 마이크가 켜졌다 꺼졌다 하며 '띠리띡' 소리가 계속 나던 문제

준 제보(2026-12-17~18, 화면 녹화 1000031942.mp4 · 1000031943.mp4)
  ① "🔒 켜놓기 누르고 말하면 앞에 있던 문장이 그대로 붙어요"
     · 앞 차례 '기원' → 🔒 → '여기' = "기원 여기"
     · 앞 차례 '너무 사랑해요' → 🔒 → = "너무 사랑해요 I love you so much 너무"
     · 원인: 🔒 를 누르면 baseText 는 비우지만 input.value 는 남고, 아무 말 없이 인식기가 끝난(onend)
       빈 이어 듣기 재시작이 keepText=true 로 들어와 지난 input.value 를 baseText 로 집어 왔다.
     · 고침: 이어 듣기에서 앞말을 쓰는 건 '이번 듣기에서 실제로 들은 말(heard)'이 있을 때만
       (startListen → v192KeepBase, onend 재시작은 startListen(w, true, !!heard))
  ② "읽는 중에 켜놓기를 누르면 읽던 영어 꼬리가 입력칸에 적혀요" ('읽는 중' → "I love")
     · 원인: v188 이 손으로 누른 시작을 0ms 에 열어 스피커가 아직 흘려보내던 소리를 받았고,
       조각 "I love" 는 짧아서(5/14=0.357) 에코 판별의 절반 규칙(0.5)에 걸리지 않았다.
     · 고침: ① 읽던 소리를 끊었으면 손누름이라도 650ms(V177_STOP_GAP_MS) 미룬다
             ② 앱도 읽던 중이었으면 0ms 가 아니라 450ms(TTS_TAP_FLUSH_MS) 뒤에 연다
             ③ 읽은 문장의 앞부분 조각이면(또는 끊은 지 2초 안이면) 에코로 버린다
  ③ "자동모드에서 마이크가 계속 켜졌다 꺼졋다 해서 띠리 띡 띠리 띡 소리가 계속나"
     · 원인: autoQuiet(자동 대화 모드)이면 lockMode 가 false 라 무음 판정이 0.7초로 줄어
       구글 인식기가 1초마다 스스로 끝났다 다시 걸렸다(NO_MATCH → resumeRecognizer) → 그때마다 '띠'
     · 고침: 자동 대화도 '이어 듣기' — 무음 판정 8초/6초 (문장 끝은 화면 타이머가 정한다)
              + v191 에서 no-op 이던 quietRecognizerBeep() 을 되살리되 음악 재생 중에는 건드리지 않고
                700ms → 350ms 로 줄인다

  python3 tests/v192_lock_keep_echo.py [index.html 경로]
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
KT_PATH = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                       'translatorvoice', 'MainActivity.kt')
KT = open(KT_PATH, encoding='utf-8').read() if os.path.exists(KT_PATH) else ''
GRADLE_TXT = open(GRADLE, encoding='utf-8').read() if os.path.exists(GRADLE) else ''

fails = []
checks = [0]

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-46s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-46s %s' % (name, detail))


def func_src(src, name):
    """function 이름(...){ ... } 를 중괄호 짝으로 잘라 온다"""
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
    return src[i:] if j < 0 else src[i:j + len(b)]


def kblock(a, b, src=None, start=0):
    src = KT if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i)
    return src[i:] if j < 0 else src[i:j + len(b)]


print('v192 검사 —', path)

STARTLISTEN = func_src(html, 'startListen')
KEEPBASE = func_src(html, 'v192KeepBase')
ONEND = block('      r.onend = function(){', '      // 앱(Whisper)은 무음이 이만큼 이어지면', STARTLISTEN) \
    if STARTLISTEN else ''
GATE = func_src(html, 'v177MicGateAction')

# ======================================================================
# ① 🔒 켜놓기 — 빈 onend 재시작이 지난 문장을 붙이지 않는다
# ======================================================================
print('\n[① 🔒 켜놓기 — 지난 문장 붙임]')
check('v192KeepBase 있음', 'function v192KeepBase(w, heardNow){' in html)
check('startListen 이 v192KeepBase 를 쓴다', 'baseText = v192KeepBase(w, heard);' in STARTLISTEN)
check('이어 듣기 누적은 들은 말이 있을 때만', 'if(!heardNow) return \'\';' in KEEPBASE)
check('tgt 는 tgtSpeechBuf · src 는 input.value',
      'String(tgtSpeechBuf || \'\').trim()' in KEEPBASE and 'String(input.value || \'\').trim()' in KEEPBASE)
check('켜놓기 onend 는 !!heard 로 잇는다', "startListen(w || 'src', true, !!heard);" in ONEND)
check('빈 onend 여도 예전 true 고정은 없다', "startListen(w || 'src', true, true);" not in html)
check('누르고 말하기 onend 도 !!heard', "startListen(w || 'src', false, !!heard);" in ONEND)
check('PTT 예전 true 고정은 없다', "startListen(w || 'src', false, true);" not in html)
check('새로 시작이면 그대로 비운다',
      'heard = false; baseText = \'\'; if(w === \'tgt\') tgtSpeechBuf = \'\';' in STARTLISTEN)

# 실행 검사 — 앞말 유지 규칙
KB_JS = KEEPBASE + """
var input = { value: ' 기원 ' };
var tgtSpeechBuf = ' 너무 사랑해요 ';
var out = {
  fresh_src: v192KeepBase('src', false),
  fresh_tgt: v192KeepBase('tgt', false),
  heard_src: v192KeepBase('src', true),
  heard_tgt: v192KeepBase('tgt', true)
};
JSON.stringify(out);
"""
kb = json.loads(quickjs.Context().eval(KB_JS))
check('run: 새 듣기(src) → 빈 앞말', kb['fresh_src'] == '', repr(kb['fresh_src']))
check('run: 새 듣기(tgt) → 빈 앞말', kb['fresh_tgt'] == '', repr(kb['fresh_tgt']))
check('run: 들은 말이 있으면 이어 붙임(src)', kb['heard_src'] == '기원', repr(kb['heard_src']))
check('run: 들은 말이 있으면 이어 붙임(tgt)', kb['heard_tgt'] == '너무 사랑해요', repr(kb['heard_tgt']))

# 화면 시나리오 그대로: 지난 문장 '기원' + 빈 onend 재시작 → baseText ''
SC_JS = KEEPBASE + """
var input = { value: '기원' };
var tgtSpeechBuf = '';
var heard = false;              /* 🔒 를 누른 뒤 아무 말 없이 끝난 세션 */
var baseText = v192KeepBase('src', heard) + '여기';   /* 새로 들어온 말만 */
JSON.stringify({ box: baseText });
"""
sc = json.loads(quickjs.Context().eval(SC_JS))
check('run: "기원 여기" 가 아니라 "여기"', sc['box'] == '여기', repr(sc['box']))

# ======================================================================
# ② 읽는 중 누름 — 스피커 꼬리("I love")를 받지 않는다
# ======================================================================
print('\n[② 읽는 중 누름 · 조각 에코]')
check('게이트가 읽던 중을 먼저 적는다', 'var v192TtsWasOn = !!v177TtsOn();' in GATE)
check('읽던 소리를 끊었으면 미룬다', 'if(v192TtsWasOn){' in GATE and 'v177DeferStart(w, isLocked, keepText); return true;' in GATE)
check('읽던 소리가 없을 때만 손누름 즉시', 'if(!userTap && v177Blocked()){ v177DeferStart(w, isLocked, keepText); return true; }' in GATE)
check('켜놓기 라벨은 준비 중', 'lockPendingLabel(w)' in GATE)
check('조각 에코 상수 2초', 'var V192_ECHO_FRAG_MS = 2000;' in html)
ECHO = func_src(html, 'v180IsTtsEcho')
check('앞부분 조각 규칙', 'said.indexOf(t) === 0' in ECHO and 'd <= V192_ECHO_FRAG_MS' in ECHO)
check('시험 다리에 ECHO_FRAG_MS', 'ECHO_FRAG_MS: V192_ECHO_FRAG_MS' in html)

# 앱(MainActivity.kt)
check('kt:TTS_ECHO_FRAG_MS 2000', 'const val TTS_ECHO_FRAG_MS = 2000L' in KT)
check('kt:TTS_TAP_FLUSH_MS 900 (v194: 읽던 중 손누름)', 'const val TTS_TAP_FLUSH_MS = 900L' in KT)
CHECKF = kblock('private fun ttsEchoCheck(', 'private fun destroyRecognizer')
check('kt:앞부분 조각이면 에코', 'said.startsWith(raw) || gap <= TTS_ECHO_FRAG_MS' in CHECKF)
BEGIN = kblock('private fun beginListen(', 'private fun startListenNow(')
check('kt:읽던 직후 손누름을 안다', 'val tapRecentTts = userTap && (ttsBusy || (ttsEndedAt > 0L &&' in BEGIN)
check('kt:읽던 중이면 대기를 지우지 않는다', 'if (userTap && !tapRecentTts) clearTtsEchoBlock()' in BEGIN)
check('kt:손누름도 450ms 뒤에 연다', 'tapRecentTts -> if (ttsBusy || ttsEndedAt <= 0L) TTS_TAP_FLUSH_MS' in BEGIN)
check('kt:재시도가 손누름을 잃지 않는다',
      'beginListen(langTag, continuing, wantInterim, tries + 1, userTap)' in BEGIN)

# ======================================================================
# ③ 자동모드 '띠리띡' — 무음 판정을 이어 듣기로 + 비프음 억제 되살리기
# ======================================================================
print('\n[③ 자동모드 띠리띡]')
INTENT = kblock('private fun recognizerIntent(', 'private fun resumeRecognizer(')
check('kt:자동모드도 이어 듣기', 'val lockMode = continuing\n' in INTENT)
check('kt:예전 자동모드 예외 없음', 'continuing && !autoQuiet' not in KT)
check('kt:무음 8초/6초', 'if (lockMode) 8000L else silenceMs' in INTENT
      and 'if (lockMode) 6000L else silenceMs' in INTENT)
QUIET = kblock('private fun quietRecognizerBeep()', '\n    /** v192: 자동 대화 모드')
if not QUIET:
    QUIET = kblock('private fun quietRecognizerBeep()', 'private fun restoreBeepVolumes()')
check('kt:억제가 다시 음량을 내린다', 'am.setStreamVolume(s, 0, 0)' in QUIET)
check('kt:자동모드에서만 · 읽는 중엔 안 건드림', 'if (!autoQuiet || ttsBusy) return' in QUIET)
check('kt:음악 재생 중이면 안 건드림', 'if (am.isMusicActive) return' in QUIET)
check('kt:내린 음량은 예약해 되돌린다', 'ui.postDelayed(beepRestore, BEEP_MUTE_MS)' not in QUIET)
# v194: 삼성 늦은 시작음·5~9초 끝음을 덮으려고 듣는 동안 계속 0 으로 둔다 — 350ms 되돌리기는 없앴다
check('kt:v194 듣는 동안 계속 억제', 'ui.removeCallbacks(beepRestore)' in QUIET
      and 'ui.postDelayed(beepRestore, BEEP_MUTE_MS)' not in QUIET, '350ms 뒤 되돌리지 않는다')
check('kt:읽기 전에 음량 복구', 'restoreBeepVolumes()' in kblock('private fun doSpeak(', 'startTtsSession()'))
check('kt:억제 시간 350ms', 'const val BEEP_MUTE_MS = 350L' in KT)
check('kt:onPause·onDestroy 에서 되돌림',
      'restoreBeepVolumes()' in kblock('override fun onPause()', 'super.onPause()')
      and 'restoreBeepVolumes()' in KT[KT.find('override fun onDestroy()'):KT.find('override fun onDestroy()') + 500])
check('kt:setAutoQuiet(false) 에서 되돌림', 'fun setAutoQuiet(on: Boolean)' in KT)
SETQ = kblock('fun setAutoQuiet(on: Boolean)', 'fun recognizePhoto')
check('kt:자동모드 끄면 바로 복구', 'ui.post { restoreBeepVolumes() }' in SETQ)
check('kt:인식기 거는 자리마다 억제', KT.count('quietRecognizerBeep()') >= 3,
      '%d회' % KT.count('quietRecognizerBeep()'))

# ======================================================================
# ④ 문법 · 버전 · assets · 공지
# ======================================================================
print('\n[④ 문법 · 버전 · assets · 공지]')
bad = []
for k, b in enumerate(re.findall(r'<script>(.*?)</script>', html, re.S)):
    if not b.strip():
        continue
    try:
        esprima.parseScript(b)
    except Exception as e:          # noqa: BLE001
        bad.append('%d:%s' % (k, str(e)[:60]))
check('esprima — 모든 <script>', not bad, ', '.join(bad))
check('versionCode 192', re.search(r'versionCode\s*=\s*192\b', GRADLE_TXT) is not None)
check('versionName 1.9.2', 'versionName = "1.9.2"' in GRADLE_TXT)
check('화면 버전 1.9.2', 'June bee Version 1.9.2' in html and 'June bee Version 1.9.1' not in html)
check('공지 v192 카드 7개 국어', html.count('June bee v192') == len(LANGS),
      '%d개' % html.count('June bee v192'))
NB = block("noticeBody:{ko:'", "', en:'")
check('공지 본문 첫 카드가 v192', NB.find('June bee v192') < NB.find('June bee v191'))
check('공지:자동모드 마이크 소리', '띠리띡' in NB)
if os.path.exists(ASSETS):
    check('assets 동일', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('assets 동일', False, 'assets/index.html 없음')

# ======================================================================
# ⑤ v177 블록 런타임 — 읽는 중 손누름은 미루고, 조각은 에코로 버린다
# ======================================================================
print('\n[⑤ 런타임 (quickjs · v177 블록)]')
CORE = '/* ==== v177 auto-ptt-echo'
END_MARK = '/* ==== /v177 auto-ptt-echo ==== */'
s0 = html.find(CORE)
s1 = html.find(END_MARK, s0)
V177 = html[s0:s1 + len(END_MARK)] if s0 >= 0 and s1 > s0 else ''
# 에코 판정은 cleanNorm·cleanSim(v118 다듬기 도우미)을 쓴다 — 페이지와 같은 조건으로 돌린다
CLEAN = block('/* ==== v118 speech-clean helpers', '/* ==== /v118 speech-clean helpers ==== */')
_m = re.search(r'var V177_STOP_GAP_MS = (\d+);', V177)
STOP_GAP = int(_m.group(1)) if _m else 0

HARNESS = r'''
var __now = 1000000, __seq = 1, timers = [];
Date.now = function(){ return __now; };
function setTimeout(fn, ms){ var id = __seq++; timers.push({ id:id, fn:fn, due:__now + (ms === undefined ? 0 : ms) }); return id; }
function clearTimeout(id){ for(var i = timers.length - 1; i >= 0; i--){ if(timers[i].id === id) timers.splice(i, 1); } }
function advance(ms){
  var target = __now + ms;
  for(;;){
    var best = -1;
    for(var i = 0; i < timers.length; i++){ if(timers[i].due <= target && (best < 0 || timers[i].due < timers[best].due)) best = i; }
    if(best < 0) break;
    var job = timers.splice(best, 1)[0];
    __now = job.due; job.fn();
  }
  __now = target; return __now;
}
function pendingDelays(){ var a = []; for(var i = 0; i < timers.length; i++) a.push(timers[i].ms); return a; }
var document = { hidden:false, body:{ children:[] }, addEventListener:function(){}, querySelector:function(){ return null; } };
var window = { addEventListener: function(){} };
function toast(m){ return true; }
function stateOf(){}
function clearMicLock(){}
var SR = function(){};
var dialogOn = false, speaking = false, jbSpeakBusy = 0;
function jbSpeakOn(){ return jbSpeakBusy > 0 || speaking; }
var stopSpeakCount = 0;
function stopSpeak(){ stopSpeakCount++; speaking = false; jbSpeakBusy = 0; }
var listenCalls = [];
function startListen(w, lock, keep){ listenCalls.push([w, !!lock, !!keep]); }
var lockedListen = false, which = null, heard = false, listening = false;
var holdActive = false, pointerHolding = false, holdWhich = null;
var __bt = false;
var AND = { sr: true, isBluetoothEnabled: function(){ return __bt; }, setAutoQuiet: function(){} };
function lockPendingLabel(){ return true; }
'''

BODY = r'''
var J = window.jb177;
var r = {};
function t(k, v){ r[k] = v; }
function resetAll(){
  timers.length = 0; listenCalls.length = 0; stopSpeakCount = 0; speaking = false; jbSpeakBusy = 0;
  lockedListen = false; which = null; heard = false; listening = false;
  holdActive = false; pointerHolding = false; holdWhich = null; __bt = false;
  J.pttClear(); J.cancelDefer();
}

/* ②-1 읽는 중에 🔒 켜놓기(손누름)를 누르면 → 0ms 가 아니라 잔향 뒤로 미룬다 */
resetAll();
speaking = true;
t('tap_during_tts_gate', J.micGate('src', true, false, true));   /* true = 이번 시작은 하지 않는다 */
t('tap_during_tts_stopped', stopSpeakCount);                     /* 읽기는 먼저 끊었다 */
t('tap_during_tts_no_listen', listenCalls.length);               /* 아직 마이크는 안 열었다 */
advance(STOP_MS - 50);
t('tap_before_gap', listenCalls.length);                         /* 650ms 전에는 안 열린다 */
advance(100);
t('tap_after_gap', listenCalls.length);                          /* 잔향이 지나면 연다 */
t('tap_after_gap_keep', listenCalls.length ? JSON.stringify(listenCalls[0]) : '');

/* ②-2 읽지 않을 때 손누름은 그대로 0ms (v188 동작 유지) */
resetAll();
t('tap_no_tts_gate', J.micGate('src', true, false, true));        /* false = 막지 않는다 */
t('tap_no_tts_listen', listenCalls.length);
t('tap_no_tts_pending', pendingDelays().length);

/* ②-3 읽는 중이 아니어도 잔향 대기 중이면(자동 이어 듣기) 미룬다 */
resetAll();
lockedListen = true; which = 'src';          /* 🔒 로 듣던 중이었다 */
J.noteSpeakEnd();
t('cool_gate', J.micGate('src', true, true, false));
t('cool_deferred', pendingDelays().length > 0);
advance(1100);
t('cool_after', listenCalls.length);

/* ②-4 조각 에코 — "I love you so much" 를 읽던 중 "I love" 가 돌아오면 에코 */
resetAll();
J.noteSpeakStart('I love you so much');
J.noteSpeakEnd();
t('frag_prefix', J.isTtsEcho('I love'));
t('frag_partial_kr', J.isTtsEcho('사랑해'));
t('frag_full', J.isTtsEcho('I love you so much'));
t('frag_other', J.isTtsEcho('Where is the station'));
t('frag_short_answer', J.isTtsEcho('네'));
advance(7000);
t('frag_late_prefix', J.isTtsEcho('I love'));       /* v194: 6초 에코 창이 지나면 진짜 발화로 본다 */

/* ②-4b 손으로 끊은 직후(2초 안)에는 앞부분이 아니어도 조각이면 에코 */
resetAll();
speaking = true;                            /* 읽고 있던 중에 손으로 마이크를 눌렀다 */
J.noteSpeakStart('I love you so much');
J.stopSpeakForListen();
t('stop_frag_inside', J.isTtsEcho('love you'));
advance(7000);                              /* v194: 6초 에코 창을 지나면 진짜 발화로 본다 */
t('stop_frag_late', J.isTtsEcho('love you'));

/* ① onend 빈 재시작은 keepText=false 로 — 게이트가 잔향을 보고 미룬다 */
resetAll();
lockedListen = true; which = 'src';          /* 켜놓기로 듣던 중에 인식기가 끝났다 */
J.noteSpeakEnd();
t('restart_gate', J.micGate('src', true, false, false));
t('restart_scheduled', pendingDelays().length > 0);
advance(1100);
t('restart_listen_keep', listenCalls.length ? listenCalls[0][2] : null);
JSON.stringify(r);
'''

JS = HARNESS + '\n' + CLEAN + '\n' + V177 + '\nvar STOP_MS = %d;\n' % STOP_GAP + BODY
res = json.loads(quickjs.Context().eval(JS))

check('run:읽는 중 손누름은 막는다', res['tap_during_tts_gate'] is True)
check('run:읽기는 먼저 끊는다', res['tap_during_tts_stopped'] == 1)
check('run:0ms 에는 마이크를 열지 않는다', res['tap_during_tts_no_listen'] == 0)
check('run:%dms 전에는 그대로' % (STOP_GAP - 50), res['tap_before_gap'] == 0)
check('run:잔향이 지나면 연다', res['tap_after_gap'] == 1, res['tap_after_gap_keep'])
check('run:그때도 새 문장(keep=false)', res['tap_after_gap_keep'] == '["src",true,false]',
      res['tap_after_gap_keep'])
check('run:읽지 않을 때 손누름은 그대로', res['tap_no_tts_gate'] is False and res['tap_no_tts_pending'] == 0,
      'v188 동작 유지')
check('run:잔향 중 이어 듣기는 미룬다', res['cool_gate'] is True and res['cool_deferred'] is True)
check('run:잔향이 지나면 시작', res['cool_after'] == 1)
check('run:조각 "I love" 는 에코', res['frag_prefix'] is True)
check('run:"사랑해" ⊂ "I love you so much" 아님', res['frag_partial_kr'] is False)
check('run:같은 문장은 에코', res['frag_full'] is True)
check('run:다른 말은 통과', res['frag_other'] is False)
check('run:짧은 대답은 통과', res['frag_short_answer'] is False)
check('run:6초 지나면 진짜 발화', res['frag_late_prefix'] is False)
check('run:끊은 직후 조각은 에코', res['stop_frag_inside'] is True)
check('run:끊은 지 7초 뒤는 통과', res['stop_frag_late'] is False)
check('run:빈 onend 재시작도 잔향 뒤로', res['restart_gate'] is True and res['restart_scheduled'] is True)
check('run:재시작은 keep=false', res['restart_listen_keep'] is False, str(res['restart_listen_keep']))

print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('v192 모든 검사 통과 ✅')
