# -*- coding: utf-8 -*-
"""v191 검사 — 🧳 여행 비서로 넘어가면 자동모드·마이크·비프음이 함께 멈춘다 + 미디어 음량을 건드리지 않는다

준 제보(2026-12-17)
  ① "문제는 비서 넘어가서도 계속 띠릭 띡 띠리띡 소리가 계속 나"
     · 번역기에서 자동모드를 켜 둔 채 여행 비서(#aiModal)로 넘어가도 자동모드가 꺼지지 않고
       뒤에서 구글 인식기가 계속 다시 걸리며 비프음을 냈다.
  ② "소리가 음소거됐다가 켜졌다가 반복이야"
     · v177 의 비프음 억제(quietRecognizerBeep)가 STREAM_MUSIC 을 0 으로 내렸다가 700ms 뒤 되돌려
       폰·차량 블루투스의 미디어 음악까지 음소거↔소리 반복이 났다.

v191 에서 잡은 것
  · 페이지(index.html) — v191 assistant-auto-off 블록
      window.jb191.enter(where) = 여행 비서를 여는 모든 자리에서
        ① 자동모드(dialogOn)를 stopDialog 로 끄고
        ② 읽기 잔향·에코로 미뤄 둔 다음 듣기 예약(v177DeferDialog)과 restartTimer 도 버리고
        ③ 🔒 켜놓기(lockedListen)를 내려놓고
        ④ 화면 쪽 인식기를 닫고(abort → cancelListening)
        ⑤ 앱 다리로 stopListening · cancelListening(세대 증가·인식기 파기·이어폰 라우팅 해제) ·
           setAutoQuiet(false) · setBluetoothKeep(false) 까지 알린다.
      들어간 자리: openAiModal · v175OpenAssistant · photoFullBack(사진 전체화면에서 비서로) ·
                  영수증 결과(aiModal 다시 열기). 나올 때(closeAiModal)는 표시를 푼다.
      dialogStart 는 여행 비서가 열려 있는 동안 시작하지 않는다 (늦게 도는 타이머 차단).
  · 앱(MainActivity.kt) — quietRecognizerBeep() 이 더 이상 음량을 0 으로 내리지 않는다 (no-op).
      부르는 자리(인식기 시작·재시작)는 그대로 두어 기존 흐름·옛 시험이 깨지지 않는다.

  python3 tests/v191_assistant_auto_off.py [index.html 경로]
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
GRADLE = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
main = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-52s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-52s %s' % (name, detail))


def block(start, end, text=None):
    t = html if text is None else text
    i = t.find(start)
    if i < 0:
        return ''
    j = t.find(end, i)
    return t[i:] if j < 0 else t[i:j + len(end)]


def kblock(start, end):
    i = main.find(start)
    if i < 0:
        return ''
    j = main.find(end, i)
    return main[i:] if j < 0 else main[i:j + len(end)]


def func_src(src, name):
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


print('v191 여행 비서 진입 시 자동모드·비프음 정지 —', path)

# ======================================================================
# ① 페이지 — v191 블록과 진입 자리
# ======================================================================
print('\n[① 페이지 — v191 assistant-auto-off]')
CORE = '/* ==== v191 assistant-auto-off'
END_MARK = '/* ==== /v191 assistant-auto-off ==== */'
S = html.find(CORE)
E = html.find(END_MARK, S)
V191 = html[S:E + len(END_MARK)] if S >= 0 and E > S else ''
check('block', S > 0 and E > S, '%d자' % len(V191))
check('state_var', 'var v191AssistantOpen = false;' in V191, '여행 비서가 열려 있는지 표시')
check('fn_stop', 'function v191StopAudioForAssistant(where){' in V191, '정지 한 자리')
check('fn_enter', 'function v191EnterAssistant(where){' in V191 and 'v191AssistantOpen = true;' in V191,
      'enter = 표시 + 정지')
check('fn_leave', 'function v191LeaveAssistant(){' in V191 and 'v191AssistantOpen = false;' in V191, 'leave')
check('bridge', 'window.jb191 = {' in V191 and 'open: function(){ return v191AssistantOpen; }' in V191,
      '시험용 다리 window.jb191')
check('auto_off', 'if(typeof dialogOn !== \'undefined\' && dialogOn){ stopDialog(); did.auto = true; }' in V191,
      '자동모드는 stopDialog 로 (타이머·인식기·읽기 한 번에)')
check('defer_clear', 'v177CancelDefer' in V191 and 'clearTimeout(restartTimer)' in V191,
      '미뤄 둔 다음 듣기·재시작 타이머도 버린다')
check('lock_off', 'clearMicLock' in V191, '🔒 켜놓기도 내려놓는다')
check('recog_close', 'stopRecog' in V191, '화면 쪽 인식기 닫기')
check('bridge_stop', 'B.stopListening()' in V191, '앱 stopListening')
check('bridge_cancel', 'B.cancelListening()' in V191, '앱 cancelListening (세대 증가·인식기 파기·SCO 해제)')
check('bridge_quiet', 'AND.setAutoQuiet(false)' in V191 and 'B.setAutoQuiet(false)' in V191,
      '비프음 억제 해제 (다리 있으면 AND, 없으면 B)')
check('bridge_bt', 'AND.setBluetoothKeep(false)' in V191 and 'B.setBluetoothKeep(false)' in V191,
      '이어폰 통화(SCO·오디오 포커스) 해제')
check('quiet_sent', 'v177QuietSent = false' in V191, '마지막으로 넘긴 억제 값도 꺼짐으로')
check('enterances', 'v191EnterAssistant(' in func_src(html, 'openAiModal')
      and 'v191EnterAssistant(' in func_src(html, 'v175OpenAssistant')
      and 'v191EnterAssistant(' in func_src(html, 'photoFullBack')
      and "v191EnterAssistant('receipt')" in html,
      'openAiModal · v175OpenAssistant · photoFullBack · 영수증')
check('leave_close', 'v191LeaveAssistant()' in func_src(html, 'closeAiModal'), '비서를 닫으면 표시 해제')
DIALOG = func_src(html, 'dialogStart')
check('dialog_guard', 'v191AssistantOpen' in DIALOG and DIALOG.find('v191AssistantOpen') < DIALOG.find('jbRequirePro'),
      'dialogStart 맨 앞에서 비서가 열려 있으면 시작하지 않는다')
check('resume_guard', 'v191AssistantOpen' in func_src(html, 'v177ResumeAuto'), '돌아와도 비서가 열려 있으면 재개 안 함')
check('wake_guard', 'v191AssistantOpen' in func_src(html, 'v177WakeAuto'), '조용한 재듣기도 비서 화면에서는 안 함')

# ======================================================================
# ② 앱 — v192: 비프음 억제가 돌아왔다 (음악이 없을 때만 · 350ms)
#   v191 은 이 함수를 no-op 으로 만들었지만, 그러자 자동 대화 모드에서 인식기를 걸 때마다
#   '띠리띡' 소리가 다시 났다 (제보 2026-12-18). v192 가 아래처럼 되살렸다:
#     ① autoQuiet 이고 ttsBusy 가 아닐 때만  ② am.isMusicActive 면 건너뛴다  ③ BEEP_MUTE_MS 350ms
# ======================================================================
print('\n[② 앱(MainActivity.kt) — 비프음 억제 (v192: 음악 없을 때만)]')
QUIET = kblock('private fun quietRecognizerBeep()', '\n    }\n')
check('quiet_exists', QUIET != '', '인식기 거는 자리에서 부른다')
check('quiet_auto_only', 'if (!autoQuiet || ttsBusy) return' in QUIET, 'v192: 자동 대화 모드에서만 · 읽는 중엔 안 건드림')
check('quiet_music_guard', 'if (am.isMusicActive) return' in QUIET, 'v192: 음악을 듣고 있으면 안 건드림 (음소거↔소리 반복 방지)')
check('quiet_saves_volume', 'beepSaved[s] = am.getStreamVolume(s)' in QUIET, '내리기 전 음량을 기억')
check('quiet_restore_timer', 'ui.postDelayed(beepRestore, BEEP_MUTE_MS)' not in QUIET,
      'v194: 350ms 뒤 되돌리지 않는다 — 듣는 동안 계속 0 으로 둔다')
check('quiet_short_mute', 'const val BEEP_MUTE_MS = 350L' in main, 'v192: 700 → 350ms (음악이 끊겨 들리지 않게)')
check('quiet_callers', main.count('quietRecognizerBeep()') >= 3,
      '인식기 시작·재시작 자리에서 그대로 부른다 (%d회)' % main.count('quietRecognizerBeep()'))
RESUME = kblock('private fun resumeRecognizer(gen: Int)', 'SR_RESUME_MS)')
check('resume_quiet', 'quietRecognizerBeep()' in RESUME, 'resumeRecognizer 도 지난다')
check('restore_kept', 'private fun restoreBeepVolumes()' in main and 'setAutoQuiet(on: Boolean)' in main,
      '되돌리기·다리는 그대로')
check('restore_on_pause', 'restoreBeepVolumes()' in kblock('override fun onPause()', 'super.onPause()'),
      '화면을 벗어나면 원래 음량으로')
check('restore_on_destroy', 'restoreBeepVolumes()' in main[main.find('override fun onDestroy()'):main.find('override fun onDestroy()') + 500],
      '앱을 닫아도 되돌린다')

# ======================================================================
# ③ 실행 검사 (quickjs) — 진입하면 자동모드·듣기·억제·SCO 가 모두 꺼진다
# ======================================================================
print('\n[③ 실행 검사 (quickjs)]')
HARNESS = r'''
var calls = { stopDialog:0, stopRecog:0, clearMicLock:0, defer:0, restartCleared:0 };
var dialogOn = false, lockedListen = false, v177QuietSent = null;
var restartTimer = 777;
function stopDialog(){ calls.stopDialog++; dialogOn = false; }
function stopRecog(){ calls.stopRecog++; }
function clearMicLock(){ calls.clearMicLock++; lockedListen = false; }
function v177CancelDefer(){ calls.defer++; return true; }
function clearTimeout(id){ if(id === 777) calls.restartCleared++; }
function paintBigMicBtnsSafe(){}
var B = {
  ops: [],
  stopListening: function(){ this.ops.push('stopListening'); },
  cancelListening: function(){ this.ops.push('cancelListening'); },
  setAutoQuiet: function(v){ this.ops.push('B.setAutoQuiet:' + (!!v)); },
  setBluetoothKeep: function(v){ this.ops.push('B.setBluetoothKeep:' + (!!v)); }
};
var AND = {
  ops: B.ops,
  setAutoQuiet: function(v){ this.ops.push('setAutoQuiet:' + (!!v)); },
  setBluetoothKeep: function(v){ this.ops.push('setBluetoothKeep:' + (!!v)); }
};
var window = {};
'''
BODY = r'''
var J = window.jb191, r = {};
function t(k, v){ r[k] = v; }
function reset(){
  dialogOn = false; lockedListen = false; v177QuietSent = null; restartTimer = 777;
  calls.stopDialog = 0; calls.stopRecog = 0; calls.clearMicLock = 0; calls.defer = 0; calls.restartCleared = 0;
  B.ops.length = 0;
}
function has(o, v){ return o.indexOf(v) >= 0; }

/* 1) 자동모드를 켠 채 비서로 들어간다 */
reset();
dialogOn = true; v177QuietSent = true;
t('open_before', J.open());
var d1 = J.enter('openAiModal');
t('open_after', J.open());
t('auto_off', dialogOn);
t('stopped', calls.stopDialog);
t('defer', calls.defer);
t('restart', calls.restartCleared);
t('recog', calls.stopRecog);
t('stop_sent', has(B.ops, 'stopListening'));
t('cancel_sent', has(B.ops, 'cancelListening'));
t('quiet_off', has(B.ops, 'setAutoQuiet:false') && v177QuietSent === false);
t('bt_off', has(B.ops, 'setBluetoothKeep:false'));
t('did', d1 && d1.auto === true && d1.stop === true && d1.cancel === true && d1.quiet === true && d1.bt === true);

/* 2) 자동모드는 꺼져 있고 🔒 켜놓기만 켜져 있었다 */
reset();
lockedListen = true;
var d2 = J.enter('v175OpenAssistant');
t('lock_off', lockedListen === false && calls.clearMicLock === 1);
t('lock_did', d2.lock === true && d2.auto === false);
t('lock_bridge', has(B.ops, 'cancelListening'));

/* 3) 아무 것도 안 켜져 있어도 다리 정리는 그대로 (비프음 억제 확실히 끄기) */
reset();
var d3 = J.enter('photoFullBack');
t('idle_no_stopdialog', calls.stopDialog === 0 && d3.auto === false);
t('idle_quiet', has(B.ops, 'setAutoQuiet:false'));
t('idle_bt', has(B.ops, 'setBluetoothKeep:false'));

/* 4) 비서를 닫으면 표시가 풀린다 */
reset();
J.enter('x');
t('leave', J.leave() === true && J.open() === false);

/* 5) 다리가 없는 웹에서도 안 터진다 */
t('no_bridge_guard', (function(){
  var saveB = B, saveA = AND;
  reset();
  B = null; AND = null;
  dialogOn = true;
  var d = J.enter('web');
  var ok = (dialogOn === false && d.auto === true && d.cancel === false);
  B = saveB; AND = saveA;
  return ok;
})());
JSON.stringify(r);
'''
JS = HARNESS + '\n' + V191 + '\n' + BODY
res = json.loads(quickjs.Context().eval(JS))

check('run_open_before', res['open_before'] is False, '처음에는 비서가 닫혀 있다')
check('run_open_after', res['open_after'] is True, '들어가면 열림 표시')
check('run_auto_off', res['auto_off'] is False and res['stopped'] == 1, '자동모드를 stopDialog 로 끈다')
check('run_defer', res['defer'] == 1 and res['restart'] == 1, '미뤄 둔 듣기·재시작 타이머도 버린다')
check('run_recog', res['recog'] == 1, '화면 쪽 인식기를 닫는다')
check('run_bridge', res['stop_sent'] is True and res['cancel_sent'] is True, 'stopListening + cancelListening')
check('run_quiet', res['quiet_off'] is True, 'setAutoQuiet(false) · 보낸 값도 false')
check('run_bt', res['bt_off'] is True, 'setBluetoothKeep(false) = 이어폰 통화·포커스 해제')
check('run_did', res['did'] is True, '한 일을 그대로 돌려준다')
check('run_lock', res['lock_off'] is True and res['lock_did'] is True and res['lock_bridge'] is True,
      '🔒 켜놓기만 켜져 있어도 정리')
check('run_idle', res['idle_no_stopdialog'] is True and res['idle_quiet'] is True and res['idle_bt'] is True,
      '아무 것도 안 켜져 있어도 억제·SCO 는 확실히 끈다')
check('run_leave', res['leave'] is True, '닫으면 표시 해제')
check('run_web', res['no_bridge_guard'] is True, '다리 없는 웹에서도 안 터진다')

# ======================================================================
# ④ 버전 · 파일 · 문법
# ======================================================================
print('\n[④ 버전 · 파일 · 문법]')
check('ver_code', re.search(r'versionCode\s*=\s*(19[12])\b', GRADLE) is not None, 'versionCode 191+ (v192 에서 192)')
check('ver_name', re.search(r'versionName = "1\.9\.[12]"', GRADLE) is not None, 'versionName 1.9.1+ (v192 에서 1.9.2)')
check('ver_footer', re.search(r'June bee Version 1\.9\.[12]', html) is not None
      and 'June bee Version 1.9.0' not in html, '하단 1.9.1+ (v192 에서 1.9.2)')
check('notice_v191', html.count('June bee v191') == 7, '공지 v191 카드 7개 국어 (%d)' % html.count('June bee v191'))
check('notice_ko', '여행 비서로 넘어가면 자동모드가 바로 꺼지고' in html, '공지에 자동모드 정지 안내')
check('notice_vol', '음소거' in html and '음량을 건드리지 않아요' in html, '공지에 음소거 반복 수정 안내')
check('assets_same', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read(),
      'index.html == assets/index.html')
scripts = re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', html, re.S)
ok_js, bad = True, ''
for s in scripts:
    if not s.strip():
        continue
    try:
        esprima.parseScript(s)
    except Exception as ex:                        # noqa: BLE001
        ok_js = False
        bad = str(ex)
        break
check('esprima', ok_js, bad or '%d개 script 문법 통과' % len(scripts))

print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('v191 모든 검사 통과 ✅')
