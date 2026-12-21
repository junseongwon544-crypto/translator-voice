# -*- coding: utf-8 -*-
"""v198 검사 — ① 자동모드에서 이어폰 없이 볼륨 바(통화 포커스)가 움직이지 않게
             ② 같은 말을 두 번 읽는 문제(에코·중복 읽기) 차단
             ③ v196·v197 기능 유지 · 버전/공지/파일/문법

준 제보(2026-12-18)
  · "자동모드에서 소리 바가 계속 움직여" — 이어폰이 없어도 setBluetoothKeep(true) 가
    USAGE_VOICE_COMMUNICATION 오디오 포커스를 잡아 삼성 음량 막대가 뜨고 바뀌었다.
  · "두 번 읽는 거" — 읽기 뒤 잔향 대기(1.5초) · 손으로 끊은 뒤(1.2초) · 에코 창(6초) ·
    낱말 50% 겹침("Write or speak here" → "right or speak here") · 1.5초 중복 읽기 차단

  python3 tests/v198_voice_no_focus_echo.py [index.html 경로]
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
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-58s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-58s %s' % (name, detail))


def _brace_src(src, needle):
    """{ ... } 덩이를 꺼낸다 — 문자열·주석·정규식(/.../) 안의 괄호는 세지 않는다."""
    i = src.find(needle)
    if i < 0:
        return ''
    j = src.find('{', i)
    depth, k, in_str = 0, j, None
    in_re = False
    in_line = False
    in_block = False
    regex_prev = set('(=,:;[!&|?{};+*%<>~^')
    while k < len(src):
        c = src[k]
        n = src[k + 1] if k + 1 < len(src) else ''
        if in_line:
            if c == '\n':
                in_line = False
            k += 1
            continue
        if in_block:
            if c == '*' and n == '/':
                in_block = False
                k += 2
                continue
            k += 1
            continue
        if in_re:
            if c == '\\':
                k += 2
                continue
            if c == '[':
                k += 1
                while k < len(src) and src[k] != ']':
                    if src[k] == '\\':
                        k += 1
                    k += 1
                k += 1
                continue
            if c == '/':
                in_re = False
                k += 1
                continue
            k += 1
            continue
        if in_str:
            if c == '\\':
                k += 2
                continue
            if c == in_str:
                in_str = None
            k += 1
            continue
        if c == '/' and n == '/':
            in_line = True
            k += 2
            continue
        if c == '/' and n == '*':
            in_block = True
            k += 2
            continue
        if c == '/':
            # 앞 글자가 식을 시작하는 자리면 정규식 리터럴
            p = k - 1
            while p >= 0 and src[p] in ' \t\r\n':
                p -= 1
            if p < i or src[p] in regex_prev:
                in_re = True
                k += 1
                continue
        if c in '\'"`':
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
    return _brace_src(src, 'function ' + name + '(')


def fun_src(src, name):
    return _brace_src(src, 'fun ' + name + '(')


print('v198 검사 —', path)

# ======================================================================
# ① 자동모드에서 이어폰 없이 볼륨 바(통신 포커스) 고정
# ======================================================================
print('\n[① 이어폰 없을 때 통화 포커스·MODE_IN_COMMUNICATION 없음]')
KEEP = fun_src(KT_TXT, 'setBluetoothKeep')
check('kt: setBluetoothKeep 있음', KEEP != '')
check('kt: setBluetoothKeep — canUseBluetoothMic() 일 때만 requestAudioFocus',
      'if (canUseBluetoothMic()) requestAudioFocus() else abandonAudioFocus()' in KEEP)
check('kt: setBluetoothKeep 안에 무조건 requestAudioFocus() 호출 없음',
      KEEP.count('requestAudioFocus()') == 1 and 'ui.post { requestAudioFocus() }' not in KEEP)
check('kt: setBluetoothKeep 안에 MODE_IN_COMMUNICATION 전환 없음',
      'am.mode = AudioManager.MODE_IN_COMMUNICATION' not in KEEP and 'setCommunicationDevice' not in KEEP)
check('kt: 이어폰 우선을 끄면 포커스도 반납',
      'abandonAudioFocus(); releaseBluetoothMic(force = true)' in fun_src(KT_TXT, 'setBluetoothPreferred'))
CAN = fun_src(KT_TXT, 'canUseBluetoothMic')
check('kt: canUseBluetoothMic = btPreferred && bluetoothEnabled() && 통신 장치',
      'if (!btPreferred || !bluetoothEnabled()) return false' in CAN
      and 'return hasBluetoothCommDevice(am)' in CAN)
HAS = fun_src(KT_TXT, 'hasBluetoothCommDevice')
check('kt: hasBluetoothCommDevice — SCO · BLE_HEADSET 확인 (API 31+)',
      'availableCommunicationDevices' in HAS and 'TYPE_BLUETOOTH_SCO' in HAS
      and 'TYPE_BLE_HEADSET' in HAS)
ACQ = fun_src(KT_TXT, 'acquireBluetoothMic')
check('kt: acquireBluetoothMic — 장치 확인 뒤에만 MODE_IN_COMMUNICATION',
      'val dev = am.availableCommunicationDevices' in ACQ
      and ACQ.find('val dev = am.availableCommunicationDevices')
      < ACQ.find('am.mode = AudioManager.MODE_IN_COMMUNICATION')
      and ACQ.find('if (!btPreferred)') < ACQ.find('am.mode = AudioManager.MODE_IN_COMMUNICATION')
      and ACQ.find('if (!bluetoothEnabled())') < ACQ.find('am.mode = AudioManager.MODE_IN_COMMUNICATION'))
check('kt: 볼륨 스트림 조작 없음 (set/getStreamVolume 없음)',
      'setStreamVolume' not in KT_TXT and 'getStreamVolume' not in KT_TXT)
DUCK = fun_src(KT_TXT, 'requestDuckFocus')
check('kt: 덕킹 포커스는 USAGE_MEDIA · STREAM_MUSIC 뿐 (통화 아님)',
      'USAGE_MEDIA' in DUCK and 'STREAM_MUSIC' in DUCK
      and 'USAGE_VOICE_COMMUNICATION' not in DUCK and 'STREAM_VOICE_CALL' not in DUCK)
_duck_calls = [ln for ln in KT_TXT.splitlines() if 'requestDuckFocus()' in ln and 'private fun' not in ln]
check('kt: requestDuckFocus 는 doSpeak 의 duck=true 에서만 부른다',
      len(_duck_calls) == 1
      and 'if (duck) requestDuckFocus() else abandonDuckFocus()' in fun_src(KT_TXT, 'doSpeak'))
_focus_calls = [ln for ln in KT_TXT.splitlines() if 'requestAudioFocus()' in ln and 'private fun' not in ln]
check('kt: requestAudioFocus 호출은 setBluetoothKeep 한 곳뿐',
      len(_focus_calls) == 1 and _focus_calls[0] in KEEP, str(len(_focus_calls)))

# ======================================================================
# ② 두 번 읽기 · 에코 차단
# ======================================================================
print('\n[② 두 번 읽기 · 에코 차단 — 상수]')
m = re.search(r'const val TTS_MIC_GAP_MS\s*=\s*(\d+)L', KT_TXT)
check('kt: TTS_MIC_GAP_MS >= 1500', m is not None and int(m.group(1)) >= 1500, m.group(1) if m else '')
m = re.search(r'const val TTS_ECHO_WINDOW_MS\s*=\s*(\d+)L', KT_TXT)
check('kt: TTS_ECHO_WINDOW_MS >= 6000', m is not None and int(m.group(1)) >= 6000, m.group(1) if m else '')
m = re.search(r'const val TTS_ECHO_WORD_OVERLAP\s*=\s*([0-9.]+)', KT_TXT)
check('kt: TTS_ECHO_WORD_OVERLAP = 0.5', m is not None and abs(float(m.group(1)) - 0.5) < 1e-9,
      m.group(1) if m else '')
m = re.search(r'var V177_STOP_GAP_MS\s*=\s*(\d+)', html)
check('js: V177_STOP_GAP_MS >= 1200', m is not None and int(m.group(1)) >= 1200, m.group(1) if m else '')
m = re.search(r'var V180_ECHO_MS\s*=\s*(\d+)', html)
check('js: V180_ECHO_MS >= 6000', m is not None and int(m.group(1)) >= 6000, m.group(1) if m else '')
check('kt: ttsEchoCheck — 낱말 겹침 50% + 앞머리 일치 + 품기',
      'ttsEchoWordOverlap(wa, wb) >= TTS_ECHO_WORD_OVERLAP' in fun_src(KT_TXT, 'ttsEchoCheck')
      and 'ttsEchoPrefixSame(raw, said)' in fun_src(KT_TXT, 'ttsEchoCheck')
      and 'raw.contains(said) || said.contains(raw)' in fun_src(KT_TXT, 'ttsEchoCheck'))
check('kt: ttsEchoTokens · ttsEchoWordOverlap · ttsEchoPrefixSame 있음',
      fun_src(KT_TXT, 'ttsEchoTokens') != '' and fun_src(KT_TXT, 'ttsEchoWordOverlap') != ''
      and fun_src(KT_TXT, 'ttsEchoPrefixSame') != '')

print('\n[②-2 index.html 에코 — 낱말 겹침·6초 창]')
V180 = func_src(html, 'v180IsTtsEcho')
V177 = func_src(html, 'v177IsEcho')
check('js: v180IsTtsEcho — v198WordOverlap · v198PrefixSame 사용',
      'v198WordOverlap(q, v177SpokeText) >= 0.5' in V180 and 'v198PrefixSame(t, said)' in V180)
check('js: v177IsEcho — 6초 창 안 낱말 겹침 · 앞머리 일치',
      'v198WordOverlap(t, said) >= 0.5' in V177 and 'V180_ECHO_MS' in V177
      and 'v198PrefixSame(a, b)' in V177)
check('js: v198WordOverlap · v198WordTokens · v198PrefixSame 있음',
      func_src(html, 'v198WordOverlap') != '' and func_src(html, 'v198WordTokens') != ''
      and func_src(html, 'v198PrefixSame') != '')

print('\n[②-3 index.html speakText — 1.5초 중복 읽기 차단]')
SPK = func_src(html, 'speakText')
check('js: speakText — v198SpeakDup 로 중복 차단 · o.replay 통과',
      'v198SpeakDup(text, code, !!o.replay)' in SPK and 'v198SpeakDone(v198Tick)' in SPK)
check('js: V198_DUP_SPEAK_MS = 1500', re.search(r'var V198_DUP_SPEAK_MS\s*=\s*1500', html) is not None)
check('js: 🔊 speakOut 은 replay:true (직접 누름)',
      'replay: true' in func_src(html, 'speakOut'))
check('js: stopSpeak 이 v198SpeakReset 으로 읽는 중 표시를 푼다',
      'v198SpeakReset()' in func_src(html, 'stopSpeak'))
AUTO_DLG = func_src(html, 'dialogHandle')
check('js: 자동모드 dialogHandle 은 replay 없이 speakText (중복 차단 대상)',
      "speakText(text, to, function(){" in AUTO_DLG and 'replay' not in AUTO_DLG)

print('\n[②-4 런타임 — 낱말 겹침·에코·중복 읽기 (quickjs)]')
try:
    ctx = quickjs.Context()
    res = json.loads(ctx.eval(r"""
var __now = 1000;
Date.now = function(){ return __now; };
var V180_ECHO_MS = 6000, V180_ECHO_MIN_LEN = 4, V180_ECHO_SIM = 0.70;
var V183_STOP_ECHO_MS = 1800, V183_STOP_SIM = 0.60, v183StopAt = -1;
var V177_ECHO_WINDOW_MS = 8000, V177_ECHO_SIM = 0.85, V177_ECHO_MIN_LEN = 4, V177_ECHO_INSIDE_LEN = 6;
var v177SpokeText = '', v177SpokeAt = -1, v177SpokeEndAt = -1;
function v177Now(){ return __now; }
""" + func_src(html, 'cleanNorm') + func_src(html, 'cleanLev') + func_src(html, 'cleanSim')
      + func_src(html, 'v198WordTokens') + func_src(html, 'v198WordOverlap')
      + func_src(html, 'v198PrefixSame') + func_src(html, 'v180IsTtsEcho')
      + func_src(html, 'v177IsEcho') + r"""
(function(){
  var out = {};
  out.overlap1 = v198WordOverlap('right or speak here', 'Write or speak here');
  out.overlap2 = v198WordOverlap('hello there', 'Write or speak here');
  v177SpokeText = 'Write or speak here'; v177SpokeAt = 1000; v177SpokeEndAt = 2000;
  out.misheard = v180IsTtsEcho('right or speak here', 3000);
  out.misheardLate = v180IsTtsEcho('right or speak here', 8500);
  out.isEchoMis = v177IsEcho('right or speak here', 3000);
  out.exactIn6 = v180IsTtsEcho('Write or speak here', 7900);
  out.outAt6500 = v180IsTtsEcho('Write or speak here', 8500);
  out.other = v180IsTtsEcho('Where is the station', 3000);
  out.shortNo = v180IsTtsEcho('네', 3000);
  out.prefix = v180IsTtsEcho('Write or speak', 3000);
  out.overlapVal = v198WordOverlap('Write or speak', 'Write or speak here');
  return JSON.stringify(out);
})();
"""))
    check('run: 낱말 겹침 "right or speak here" = 0.75',
          abs(res['overlap1'] - 0.75) < 1e-9, str(res['overlap1']))
    check('run: 관계없는 말은 겹침 0', res['overlap2'] == 0, str(res['overlap2']))
    check('run: 3초 뒤 잘못 들린 에코 → 에코', res['misheard'] is True)
    check('run: 6초 창(7300ms 지점) 안 exact → 에코', res['exactIn6'] is True)
    check('run: 6초가 지난 잘못 들린 말(8500ms) → 에코 아님', res['misheardLate'] is False)
    check('run: v177IsEcho 도 낱말 겹침 에코', res['isEchoMis'] is True)
    check('run: 8.5초 뒤(6초 창 밖, 8초 창 안) exact → 에코 아님',
          res['outAt6500'] is False)
    check('run: 관계없는 말은 에코 아님', res['other'] is False)
    check('run: 짧은 대답 "네" 는 에코 아님', res['shortNo'] is False)
    check('run: 앞머리만 겹치는 에코("Write or speak") → 에코', res['prefix'] is True)
    check('run: 앞머리 겹침 비율 3/4', abs(res['overlapVal'] - 0.75) < 1e-9, str(res['overlapVal']))
except Exception as e:                          # noqa: BLE001
    check('run: 에코 quickjs 실행', False, str(e)[:160])

try:
    c2 = quickjs.Context()
    sp = json.loads(c2.eval(r"""
var __now = 1000;
Date.now = function(){ return __now; };
var V198_DUP_SPEAK_MS = 1500;
var v198SpeakKey = '', v198SpeakTick = 0, v198SpeakActiveTick = 0, v198SpeakEndAt = -1;
var AND = { tts:true, speak:function(text, lang, cb, duck){
  __speaks.push([text, lang, !!duck]); __cbs.push(cb);
} };
var __speaks = [], __cbs = [];
var jbSpeakTok = 0, jbSpeakBusy = 0;
function plainForSpeech(t){ return String(t == null ? '' : t).replace(/\s+/g, ' ').trim(); }
function jbSpeakStart(){ jbSpeakTok++; jbSpeakBusy = 1; return jbSpeakTok; }
function jbSpeakEnd(){ jbSpeakBusy = 0; }
function v156NoteSpoken(){}
function v177NoteSpeakStart(){}
function v177NoteSpeakEnd(){}
function langInfo(c){ return { speak:(c === 'ko' ? 'ko-KR' : 'en-US') }; }
var speaking = false;
""" + func_src(html, 'v198SpeakNow') + func_src(html, 'v198SpeakNorm')
      + func_src(html, 'v198SpeakDup') + func_src(html, 'v198SpeakDone')
      + func_src(html, 'v198SpeakReset') + func_src(html, 'speakText') + r"""
(function(){
  var out = {};
  var done1 = 0, done2 = 0, done3 = 0;
  speakText('Hello world', 'en', function(){ done1++; });
  out.s1 = __speaks.length;
  // 읽는 중 같은 문장 → 무시 (onDone 도 부르지 않는다)
  speakText('  hello   WORLD ', 'en', function(){ done2++; });
  out.s2 = __speaks.length; out.done2 = done2;
  // 첫 읽기 끝
  __cbs[0](); out.done1 = done1;
  // 끝난 지 500ms 뒤 같은 문장 → 무시하되 onDone 은 불러 준다
  __now += 500;
  speakText('Hello world', 'en', function(){ done3++; });
  out.s3 = __speaks.length; out.done3 = done3;
  // 끝난 지 2100ms 뒤 → 다시 읽는다
  __now += 1600;
  speakText('Hello world', 'en');
  out.s4 = __speaks.length;
  // 읽는 중 사용자가 직접 🔊 (replay) → 바로 다시 읽는다
  __cbs[__cbs.length - 1](); __now += 100;
  speakText('Hello world', 'en', null, { replay: true });
  out.s5 = __speaks.length;
  // 다른 언어 코드는 통과
  speakText('Hello world', 'ko');
  out.s6 = __speaks.length;
  // stopSpeak 처럼 리셋하면 같은 문장도 바로 읽는다
  v198SpeakReset(); __now += 100;
  speakText('Hello world', 'en');
  out.s7 = __speaks.length;
  out.ducks = __speaks.map(function(x){ return x[2]; });
  return JSON.stringify(out);
})();
"""))
    check('run: 처음 읽기 1번', sp['s1'] == 1, json.dumps(sp))
    check('run: 읽는 중 같은 문장(대소문자·공백 무시) → 무시 · onDone 없음',
          sp['s2'] == 1 and sp['done2'] == 0, json.dumps(sp))
    check('run: 첫 읽기 완료 콜백 1번', sp['done1'] == 1)
    check('run: 끝난 지 500ms 뒤 같은 문장 → 안 읽고 onDone 만 1번',
          sp['s3'] == 1 and sp['done3'] == 1, json.dumps(sp))
    check('run: 1500ms 가 지나면 다시 읽는다', sp['s4'] == 2, json.dumps(sp))
    check('run: 직접 누른 replay 는 바로 다시 읽는다', sp['s5'] == 3, json.dumps(sp))
    check('run: 다른 언어 코드는 통과', sp['s6'] == 4, json.dumps(sp))
    check('run: v198SpeakReset 뒤에는 다시 읽는다', sp['s7'] == 5, json.dumps(sp))
except Exception as e:                          # noqa: BLE001
    check('run: speakText 중복 quickjs 실행', False, str(e)[:160])

# ======================================================================
# ③ v196·v197 기능 유지
# ======================================================================
print('\n[③ v196·v197 기능 유지]')
check('js: v197 영수증↔주문 대조·추가 주문 유지',
      all(k in html for k in ['v186Summary', 'v197MenuEdit', 'v197RestoreMenuFromSaved',
                              'v186CrossCheck', 'rcpStep1', 'rcpStep2']))
check('js: v196 숙소 저장 그대로 머무르기·소주/양주 유지',
      all(k in html for k in ['v196SavedDay', 'v171AfterHotelSave', "key:'soju'", "key:'whisky'"]))
check('kt: quietRecognizerBeep no-op 유지',
      'AudioManager' not in fun_src(KT_TXT, 'quietRecognizerBeep'))

# ======================================================================
# ④ 버전 · 공지 · 파일 · 문법
# ======================================================================
print('\n[④ 버전 · 공지 · 파일 · 문법]')
# v199 에서 versionCode 199 · 1.9.9 로 올렸다 — 이 검사는 'v198 이상'을 본다 (정확한 현재 버전은 v199 검사가 본다)
_vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
check('versionCode ≥198', _vc is not None and int(_vc.group(1)) >= 198, _vc.group(1) if _vc else '')
_vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('versionName ≥1.9.8', _vn is not None and tuple(int(x) for x in _vn.group(1).split('.')) >= (1, 9, 8),
      _vn.group(1) if _vn else '')
_ver = _vn.group(1) if _vn else ''
check('푸터 ' + _ver, ('June bee Version ' + _ver) in html and 'June bee Version 1.9.7' not in html)
check('여행비서 버전 표기 ' + _ver,
      re.search(r'id="aiTripVer"[^>]*>June bee Version ' + re.escape(_ver) + '<', html) is not None)
check('appVersion 7개 국어 = ' + _ver, html.count('June bee Version ' + _ver) >= 9,
      '%d회' % html.count('June bee Version ' + _ver))
WORDS = ['업데이트', 'update', '更新', 'อัปเดต', 'cập nhật', 'actualización']
check('공지: v198 카드 7개 국어', html.count('✨ June bee v198') >= 7
      and all(('✨ June bee v198 %s' % w) in html for w in WORDS),
      '%d개' % html.count('✨ June bee v198'))
check('공지 문구: 볼륨 바 · 두 번 읽기 · 1.5초',
      '삼성 음량 막대' in html and '같은 말을 두 번 읽던' in html and '1.5초' in html)
if os.path.exists(ASSETS):
    check('assets/index.html 과 바이트 동일', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('assets/index.html 과 바이트 동일', False, 'assets/index.html 없음')

blocks = re.findall(r'<script>(.*?)</script>', html, re.S)
ok_js = True
for b in blocks:
    try:
        esprima.parseScript(b)
    except Exception as e:                      # noqa: BLE001
        ok_js = False
        print('     esprima:', e)
check('esprima — 모든 <script>', ok_js, '스크립트 %d블록' % len(blocks))

print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('v198 모든 검사 통과 ✅')
