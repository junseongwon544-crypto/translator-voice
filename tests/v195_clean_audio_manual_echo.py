# -*- coding: utf-8 -*-
"""v195 검사 — ① 음량 무변경(음소거됐다 켜지는 문제) ② 수동 듣기가 스피커 소리를 먹는 문제

준 제보(2026-12-18, 갤럭시 · 화면 녹화)
  ① "소리가 음소거됐다 켜졌다 반복해 / 음악이 끊겨" — 자동 대화 모드에서 인식기의 '띠' 소리를 지우려고
     STREAM_MUSIC 음량을 0 으로 내렸다 되돌리던 것(v177·v192·v194)이 원인.
     → v195: 음량을 아예 건드리지 않는다 (미디어·알림·벨소리 스트림 모두 그대로). quietRecognizerBeep 은 no-op.
  ② "수동일 때 마이크가 스피커 소리를 먹어" — 읽는 중/읽은 직후에 누르고 말하기·🔒 켜놓기를 누르면
     v188 이 읽기 시각을 지워 0ms 에 마이크를 열었고, 스피커에 남아 있던 읽던 소리를 받아 적었다.
     → v195: 손으로 눌러도 읽기가 끝난 뒤 1.1초(TTS_MANUAL_GAP_MS · V177_STOP_GAP_MS)는 반드시 쉰다.
     · 읽는 동안에는 어떤 경우에도 마이크를 열지 않는다 (그대로)
     · 에코 필터(6초 창 · 단어 겹침)는 그대로 살아 있다

  python3 tests/v195_clean_audio_manual_echo.py [index.html 경로]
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
KT = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                  'translatorvoice', 'MainActivity.kt')
KT_TXT = open(KT, encoding='utf-8').read() if os.path.exists(KT) else ''

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-58s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-58s %s' % (name, detail))


def _brace_src(src, needle, name):
    i = src.find(needle)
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


def func_src(src, name):
    return _brace_src(src, 'function ' + name + '(', name)


def fun_src(src, name):
    return _brace_src(src, 'fun ' + name + '(', name)


def kfun(name):
    """Kotlin 최상위 함수 본문 (클래스 메서드 포함)"""
    return fun_src(KT_TXT, name)


print('v195 검사 —', path)

# ======================================================================
# ① 음량 무변경 — 미디어·알림·벨소리 어느 스트림도 건드리지 않는다
# ======================================================================
print('\n[① 음량 무변경 — 음소거됐다 켜지지 않는다]')
VOL_API = ['setStreamVolume', 'getStreamVolume']
check('kt: setStreamVolume · getStreamVolume 자체가 없다',
      all(a not in KT_TXT for a in VOL_API),
      '남은 호출: %s' % [a for a in VOL_API if a in KT_TXT])
check('kt: 알림·벨소리 스트림도 건드리지 않는다',
      'STREAM_NOTIFICATION' not in KT_TXT and 'STREAM_RING' not in KT_TXT)
QUIET = kfun('quietRecognizerBeep')
check('kt: quietRecognizerBeep() 는 그대로 있다', QUIET != '')
check('kt: quietRecognizerBeep() 는 no-op (음량 손대지 않음)',
      QUIET != '' and not any(a in QUIET for a in VOL_API + ['AudioManager', 'isMusicActive', 'beepMuted']),
      QUIET.replace('\n', ' ')[:80])
CALLS = KT_TXT.count('quietRecognizerBeep()') - 1     # 정의 1회 제외
check('kt: 인식기를 거는 자리마다 no-op 을 그대로 부른다 (>=3)', CALLS >= 3, '%d회' % CALLS)
DEAD = ['restoreBeepVolumes', 'restoreBeepVolumesOnBoot', 'restoreMutedMusicIfNeeded',
        'musicMutedForAuto', 'savedMusicVolume', 'beepMuted', 'beepSaved', 'beepRestore',
        'BEEP_STREAMS', 'BEEP_MUTE_MS', 'KEY_BEEP_MUTED', 'KEY_BEEP_SAVED_VOL', 'beep_mute']
check('kt: 내렸다 되돌리던 상태·상수·설정이 모두 없다', not any(d in KT_TXT for d in DEAD),
      '남음: %s' % [d for d in DEAD if d in KT_TXT])
check('kt: setAutoQuiet 는 모드 표시만 한다',
      'autoQuiet = on' in kfun('setAutoQuiet') and 'Volume' not in kfun('setAutoQuiet'))
check('kt: doSpeak 은 음량을 먼저 되돌리지 않는다',
      'Volume' not in kfun('doSpeak'))
check('kt: onPause·onDestroy 에서 음량을 만지지 않는다',
      all('Volume' not in KT_TXT[i:i + 2500] for i in [KT_TXT.find('override fun onPause()'),
                                                       KT_TXT.find('override fun onDestroy()')]))
check('kt: 인식기 무음 길이는 그대로 (이어 듣기 8초·6초 · 최소 200ms)',
      'val completeSilence = if (lockMode) 8000L else silenceMs' in KT_TXT
      and 'val possibleSilence = if (lockMode) 6000L else silenceMs' in KT_TXT
      and 'EXTRA_SPEECH_INPUT_MINIMUM_LENGTH_MILLIS, 200L' in KT_TXT)

# ======================================================================
# ② 수동 듣기 — 읽기 뒤 1.1초를 반드시 기다린다 (0ms 우회 없음)
# ======================================================================
print('\n[② 수동 듣기 — 읽기 뒤 1.1초 대기]')
check('kt: TTS_MANUAL_GAP_MS = 1100ms', 'const val TTS_MANUAL_GAP_MS = 1100L' in KT_TXT)
check('kt: 예전 900ms 상수는 없다', 'TTS_TAP_FLUSH_MS' not in KT_TXT)
BEGIN = kfun('beginListen')
check('kt: beginListen 이 읽기 뒤 경과시간을 잰다',
      'val sinceTts = if (ttsEndedAt > 0L) SystemClock.uptimeMillis() - ttsEndedAt' in BEGIN)
check('kt: 손누름(tapRecentTts)도 1.1초를 본다',
      'val tapRecentTts = userTap && (ttsBusy || sinceTts < TTS_MANUAL_GAP_MS)' in BEGIN)
GAP = BEGIN[BEGIN.find('val gapLeft = when {'):]
GAP = GAP[:GAP.find('}') + 1]
check('kt: userTap 0ms 우회가 없다', 'userTap || (continuing && autoQuiet) -> 0L' not in KT_TXT)
check('kt: gapLeft 첫 줄이 손누름 1.1초', GAP.find('tapRecentTts ->') >= 0
      and GAP.find('tapRecentTts ->') < GAP.find('userTap -> 0L'), GAP.replace('\n', ' ')[:120])
check('kt: 손누름 대기 = 1.1초 - 경과', '(TTS_MANUAL_GAP_MS - sinceTts).coerceIn(0L, TTS_MANUAL_GAP_MS)' in GAP)
check('kt: 읽는 중에는 절대 열지 않는다 (ttsBusy 먼저)',
      BEGIN.find('if (ttsBusy) {') >= 0 and BEGIN.find('if (ttsBusy) {') < BEGIN.find('val gapLeft'))
TAP = kfun('startListeningTap')
check('kt: startListeningTap 이 읽기 시각을 지우지 않는다',
      'clearTtsEchoBlock' not in TAP and 'ttsEndedAt = 0L' not in TAP)
check('kt: 읽기 시각을 지우던 함수는 없앴다', 'clearTtsEchoBlock' not in KT_TXT)
check('kt: startListeningTap 은 userTap=true 로 beginListen 에 넘긴다',
      'userTap = true' in TAP and 'beginListen(' in TAP)
check('kt: 켜놓기 수동 시작도 같은 함수 (startListeningTap)',
      "startListeningTap(langTag: String, continuous: Boolean, interim: Boolean)" in KT_TXT)

# ---- 페이지 쪽
print('\n[②-2 페이지 — 누르고 말하기 · 🔒 켜놓기]')
check('js: V177_STOP_GAP_MS = 1100ms', 'var V177_STOP_GAP_MS = 1100;' in html)
GATE = func_src(html, 'v177MicGateAction')
check('js: 손누름도 잔향 대기를 건너뛰지 않는다', '!userTap && v177Blocked()' not in GATE)
check('js: 막혔으면 미룬다 (모드 공통)', 'if(v177Blocked()){ v177DeferStart(w, isLocked, keepText); return true; }' in GATE)
check('js: 읽던 소리를 끊었으면 그때부터 1.1초', 'v177DeferStart(w, isLocked, keepText); return true;' in GATE
      and 'v192TtsWasOn' in GATE)
START = func_src(html, 'startListen')
check('js: startListen 이 게이트를 먼저 지난다',
      START.find('v177MicGateAction(w, isLocked, keepText, userTap)') >= 0
      and START.find('v177MicGateAction(w, isLocked, keepText, userTap)') < START.find('new SR()'))
check('js: 누르고 말하기도 startListen 으로 (게이트를 지난다)', 'startListen(w, false, false);' in func_src(html, 'holdStart'))
check('js: 🔒 켜놓기도 startListen 으로', 'startListen(w, true, false);' in func_src(html, 'startLockedListen'))
check('js: 새 듣기는 입력칸을 비운다', "if(w === 'src' && input) input.value = ''" in START)
check('js: 에코 창 6초 유지', 'var V180_ECHO_MS = 6000;' in html)
check('js: 단어 겹침 에코 유지', 'function v194WordOverlap(' in html and 'function v194EchoWords(' in html)
check('js: 읽은 문장 안내 낱말 목록 유지', 'ttsEchoWords = ttsEchoWordList(text)' in KT_TXT)

# ---- 런타임: 게이트가 실제로 미루는가
print('\n[②-3 런타임 — 손누름은 0ms 로 열지 않는다]')
STOP_GAP = re.search(r'var V177_STOP_GAP_MS = (\d+);', html).group(1)
PRE = """
var window = {};
var __wait = -1, __fired = null, __started = null;
function setTimeout(fn, ms){ __wait = ms; __fired = fn; return 1; }
function clearTimeout(){ }
function startListen(w, l, k){ __started = [w, l, k]; return true; }
function lockPendingLabel(){ return true; }
var speaking = false, listening = false, lockedListen = false, which = null;
var holdActive = false, pointerHolding = false, holdWhich = null;
var v177SpokeText = '', v177SpokeAt = -1, v177SpokeEndAt = -1;
var v183StopAt = -1, v177SpeakUntil = -1, v177QuietSent = null;
var v177DeferTimer = null, v177DeferArg = null;
var v177PttPending = null, v177PttAt = 0;
var AND = null;
var V177_STOP_GAP_MS = %s, V177_ECHO_GAP_MS = 1000, V177_ECHO_GAP_BT_MS = 1300, V177_PTT_ARM_MS = 3000;
function jbSpeakOn(){ return !!speaking; }
function stopSpeak(){ speaking = false; return true; }
function reset(){ __wait = -1; __fired = null; __started = null; speaking = false; v177SpeakUntil = -1;
  v177DeferTimer = null; v177DeferArg = null; v177PttPending = null; v177PttAt = 0;
  holdActive = false; pointerHolding = false; lockedListen = false; which = null; }
""" % STOP_GAP
FN = ['v177Now', 'v177TtsOn', 'v177BtOn', 'v177GapMs', 'v177Cooling', 'v177Blocked', 'v177LeftMs',
      'v177CancelDefer', 'v177DeferStart', 'v177PttHeld', 'v177PttClaim', 'v177PttArm', 'v177PttClear',
      'v177NoteSpeakStopped', 'v177StopSpeakForListen', 'v177MicGateAction']
JS = PRE + '\n'.join(func_src(html, n) for n in FN) + r"""
var r = {};
reset();
r.noTts = v177MicGateAction('src', false, false, true);      /* 읽은 적이 없으면 바로 연다 */
r.noTtsWait = __wait;

reset();
r.endGap = v177NoteSpeakStopped();                            /* 읽기를 막 끊었다 */
r.afterStop = v177MicGateAction('src', false, false, true);   /* 그 직후 손으로 누름 */
r.afterStopWait = __wait;

reset();
v177SpeakUntil = Date.now() + 800;                            /* 끊은 지 300ms 지났다 */
r.cooling = v177MicGateAction('src', false, false, true);
r.coolingWait = __wait;

reset();
v177SpeakUntil = Date.now() - 10;                             /* 잔향 대기가 끝났다 */
r.expired = v177MicGateAction('src', false, false, true);

reset();
v177SpeakUntil = Date.now() + 800;                            /* 자동 대화(손누름 아님)도 미룬다 */
r.autoCooling = v177MicGateAction('src', false, true, false);

reset();
v177PttPending = 'src'; v177PttAt = Date.now();                /* 손을 이미 뗀 늦은 시작 */
r.pttReleased = v177MicGateAction('src', false, false, true);
r.pttReleasedWait = __wait;

reset();
speaking = true;                                              /* 읽는 중에 🔒 켜놓기 */
r.lockedWhileTts = v177MicGateAction('src', true, false, false);
r.lockedWait = __wait;
JSON.stringify(r);
"""
res = json.loads(quickjs.Context().eval(JS))
check('run: 읽은 적 없으면 바로 연다 (지연 없음)', res['noTts'] is False and res['noTtsWait'] == -1, str(res['noTtsWait']))
check('run: 읽기를 끊었을 때 대기 = 1.1초', res['endGap'] == 1100 and res['afterStopWait'] >= 1000,
      '%sms' % res['afterStopWait'])
check('run: 그 직후 손누름도 미룬다 (0ms 아님)', res['afterStop'] is True and res['afterStopWait'] >= 1000,
      '%sms' % res['afterStopWait'])
check('run: 300ms 지난 손누름은 남은 시간만', res['cooling'] is True and 600 <= res['coolingWait'] <= 800,
      '%sms' % res['coolingWait'])
check('run: 잔향 대기가 끝났으면 바로', res['expired'] is False)
check('run: 자동 대화도 잔향 대기를 지킨다', res['autoCooling'] is True)
check('run: 손을 뗀 늦은 시작은 예약 없이 버린다', res['pttReleased'] is True and res['pttReleasedWait'] == -1)
check('run: 읽는 중 켜놓기는 1.1초 뒤로', res['lockedWhileTts'] is True and res['lockedWait'] >= 1000,
      '%sms' % res['lockedWait'])

# ======================================================================
# ③ 버전 · 파일 동기화 · 공지 · 문법
# ======================================================================
print('\n[③ 버전 · 동기화 · 공지 · 문법]')
check('versionCode 195', re.search(r'versionCode\s*=\s*195\b', GRADLE_TXT) is not None)
check('versionName 1.9.5', 'versionName = "1.9.5"' in GRADLE_TXT)
check('화면 버전 1.9.5', 'June bee Version 1.9.5' in html and 'June bee Version 1.9.4' not in html)
check('앱 버전 문구 7개 국어 모두 1.9.5', html.count("June bee Version 1.9.5'") >= 7,
      '%d개' % html.count("June bee Version 1.9.5'"))
if os.path.exists(ASSETS):
    same = open(ASSETS, 'rb').read() == open(path, 'rb').read()
    check('bytes_same', same, 'index.html = assets/index.html')
else:
    check('bytes_same', False, 'assets/index.html 없음')
WORDS = ['업데이트', 'update', '更新', 'อัปเดต', 'cập nhật', 'actualización']
check('공지: v195 카드 7개 국어', html.count('✨ June bee v195') >= 7 and
      all(('✨ June bee v195 %s' % w) in html for w in WORDS), '%d개' % html.count('✨ June bee v195'))
check('공지: v194 카드 7개 국어도 남아 있다', html.count('✨ June bee v194') >= 7,
      '%d개' % html.count('✨ June bee v194'))
check('공지 문구: 음량을 건드리지 않는다', '음량을 아예 건드리지' in html)
check('공지 문구: 1.1초', '1.1' in html and 'mic waits 1.1 s' in html)

blocks = re.findall(r'<script>(.*?)</script>', html, re.S)
ok_js = True
for b in blocks:
    try:
        esprima.parseScript(b)
    except Exception as e:                      # noqa: BLE001
        ok_js = False
        print('     esprima:', e)
check('esprima', ok_js, '스크립트 %d블록 문법 통과' % len(blocks))

print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('v195 모든 검사 통과 ✅')
