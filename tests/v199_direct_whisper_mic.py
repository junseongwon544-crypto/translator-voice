# -*- coding: utf-8 -*-
"""v199 검사 — 🔇 무음 직접 마이크(Whisper) 우선 모드 + ⚙️ 설정 토글

준 제보(2026-12-18)
  · "구글 인식기를 쓰면 삼성에서 자동모드·수동모드에 OS 음량(미디어)이 내려갔다 올라오고
     '띠리띡' 비프음이 나요"
  → 구글 SpeechRecognizer 를 거치지 않고 AudioRecord(VOICE_RECOGNITION) 로 직접 받아 적는다.
    설정(⚙️ → 🔇 무음 직접 마이크)으로 언제든 예전 구글 인식기로 되돌릴 수 있다 (기본 켜짐).

  ① whisperFirst 기본값 true · 저장/읽기 (MainActivity.kt · jb_ai_prefs)
  ② startListenNow — whisperFirst && whisperReady() 이면 startWhisper 를 먼저 (구글 인식기 안 부름)
  ③ WhisperSpeech.kt — 음량·오디오 포커스·통화 라우팅 없음 (블루투스는 실제 연결일 때만)
  ④ index.html ⚙️ 설정 토글 + 다리 배선 (7개 국어)
  ⑤ 런타임 — 토글 켜기/끄기 · 브리지 없음(웹) (quickjs)
  ⑥ 버전 199 / 1.9.9 · v199 공지 7개 국어 · assets 동일 · esprima

  python3 tests/v199_direct_whisper_mic.py [index.html 경로]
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
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                    'translatorvoice')
KT = os.path.join(JAVA, 'MainActivity.kt')
KT_TXT = open(KT, encoding='utf-8').read() if os.path.exists(KT) else ''
WSP_F = os.path.join(JAVA, 'WhisperSpeech.kt')
WSP = open(WSP_F, encoding='utf-8').read() if os.path.exists(WSP_F) else ''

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


def dict_entry(src, key):
    """V160_T 같은 사전에서 key:{...}, 한 줄을 꺼낸다."""
    m = re.search(r'\b' + re.escape(key) + r':\{([^\n]*)', src)
    return m.group(1) if m else ''


print('v199 검사 —', path)

# ======================================================================
# ① whisperFirst 기본값 · 저장/읽기
# ======================================================================
print('\n[① whisperFirst — 기본값 켜짐 · SharedPreferences 저장]')
# v200: v199 의 저장값을 이어받지 않도록 키를 whisper_first_v200 으로 새로 시작했다
check('kt: KEY_WHISPER_FIRST 상수', 'const val KEY_WHISPER_FIRST = "whisper_first_v200"' in KT_TXT)
WF = fun_src(KT_TXT, 'whisperFirstOn')
check('kt: whisperFirstOn() 있음', WF != '')
# v200: whisperFirst 기본값은 다시 false (토글은 그대로 동작하고, 온디바이스 인식기를 먼저 시험한다)
check('kt: whisperFirstOn — jb_ai_prefs 기본값 false (getBoolean(KEY_WHISPER_FIRST, false))',
      'aiPrefs.getBoolean(KEY_WHISPER_FIRST, false)' in WF)
check('kt: whisperFirstOn — 읽기 실패해도 false (v200 기본값)',
      re.search(r'private fun whisperFirstOn\(\): Boolean = try \{.*?\} catch \(e: Exception\) \{\s*false\s*\}',
                KT_TXT, re.S) is not None)
check('kt: JsBridge.setWhisperFirst(on: Boolean) — @JavascriptInterface',
      re.search(r'@JavascriptInterface\s*\n\s*fun setWhisperFirst\(on: Boolean\): Boolean', KT_TXT)
      is not None)
check('kt: JsBridge.isWhisperFirst() — @JavascriptInterface',
      re.search(r'@JavascriptInterface\s*\n\s*fun isWhisperFirst\(\): Boolean', KT_TXT) is not None)
SET = fun_src(KT_TXT, 'setWhisperFirst')
check('kt: setWhisperFirst — putBoolean(KEY_WHISPER_FIRST, on) 로 남긴다',
      'putBoolean(KEY_WHISPER_FIRST, on)' in SET and 'aiPrefs' in SET)
check('kt: isWhisperFirst 는 whisperFirstOn() 을 그대로 돌려준다',
      'whisperFirstOn()' in _brace_src(KT_TXT, 'fun isWhisperFirst()'))

# ======================================================================
# ② startListenNow — 직접 마이크를 먼저
# ======================================================================
print('\n[② startListenNow — whisperFirst && whisperReady() 이면 startWhisper 먼저]')
SLN = fun_src(KT_TXT, 'startListenNow')
check('kt: startListenNow 있음', SLN != '')
check('kt: startListenNow — whisperFirstOn() 분기', 'if (whisperFirstOn())' in SLN)
_gate = SLN.find('if (whisperFirstOn())')
_first_whisper = SLN.find('startWhisper(gen, langTag)', _gate)
_first_recog = SLN.find('listenWithRecognizer(', _gate)
check('kt: whisperFirst 분기 안에서 startWhisper 를 listenWithRecognizer 보다 먼저 부른다',
      _gate >= 0 and _first_whisper > 0 and _first_recog > 0 and _first_whisper < _first_recog,
      'gate=%d whisper=%d recog=%d' % (_gate, _first_whisper, _first_recog))
_recog_call = SLN.find('listenWithRecognizer(gen, langTag, continuing, wantInterim)', _gate)
_head = SLN[_gate:_recog_call + 60] if (_gate >= 0 and _recog_call > 0) else ''
check('kt: whisperFirst 분기 — whisperReady() 일 때만 바로 startWhisper (그리고 return)',
      'if (whisperReady())' in _head and 'startWhisper(gen, langTag)' in _head
      and 'return' in _head)
check('kt: 모델이 없으면 startWhisperPreload() 뒤에만 구글 인식기로 (이번 한 번)',
      'startWhisperPreload()' in _head and 'listenWithRecognizer(gen, langTag, continuing, wantInterim)' in _head)
check('kt: 설정을 끄면(whisperFirst=false) 예전 구글 인식기 우선 분기가 그대로 있다',
      'if (!recognizerUnavailable && isNetworkAvailable() && isRecognizerAvailable())' in SLN)
check('kt: startListenNow 가 emit("srStart") 로 듣기 시작을 먼저 알린다',
      SLN.find('emit("srStart")') >= 0 and SLN.find('emit("srStart")') < _gate)
PRE = fun_src(KT_TXT, 'startWhisperPreload')
check('kt: startWhisperPreload() 있음 · WhisperEngine.preload 를 백그라운드에서',
      PRE != '' and 'WhisperEngine.preload(applicationContext)' in PRE and 'Thread(' in PRE)
check('kt: 이미 받는 중이면 겹쳐 받지 않는다 (AtomicBoolean compareAndSet)',
      'whisperPreloading.compareAndSet(false, true)' in PRE
      and 'private val whisperPreloading = AtomicBoolean(false)' in KT_TXT)
check('kt: 준비 중 안내 토스트 "📥 무음 직접 마이크 모델 준비 중…"',
      '📥 무음 직접 마이크 모델 준비 중' in PRE)
check('kt: 다운로드가 끝나면(실패해도 finally) 표시를 푼다',
      'finally' in PRE and 'whisperPreloading.set(false)' in PRE)
check('kt: startWhisper 는 WhisperSpeech.start 로 한 문장 듣는다',
      'ws.start(langTag' in fun_src(KT_TXT, 'startWhisper'))

# ======================================================================
# ③ WhisperSpeech — 소리를 건드리지 않는다
# ======================================================================
print('\n[③ WhisperSpeech.kt — 음량·오디오 포커스·통화 라우팅 없음]')
check('ws: 파일 있음', WSP != '')
for bad in ['setStreamVolume', 'getStreamVolume', 'requestAudioFocus', 'abandonAudioFocus',
            'MODE_IN_COMMUNICATION', 'startBluetoothSco(', 'stopBluetoothSco(', 'setCommunicationDevice(',
            'am.mode', 'setMode(']:
    check('ws: %s 없음' % bad, bad not in WSP)
check('ws: AudioManager 는 입력 장치(SCO) 확인에만 (getSystemService + GET_DEVICES_INPUTS)',
      WSP.count('as? AudioManager') == 2 and 'GET_DEVICES_INPUTS' in WSP)
_src_line = [ln for ln in WSP.splitlines() if 'AudioSource.VOICE_COMMUNICATION' in ln
             or 'AudioSource.VOICE_RECOGNITION' in ln]
check('ws: VOICE_COMMUNICATION 은 블루투스일 때만 · 아니면 VOICE_RECOGNITION',
      len(_src_line) >= 2
      and any('if (bluetoothMic)' in ln and 'VOICE_COMMUNICATION' in ln for ln in _src_line)
      and any('else MediaRecorder.AudioSource.VOICE_RECOGNITION' in ln for ln in _src_line),
      ' | '.join(ln.strip() for ln in _src_line)[:80])
check('ws: 이어폰 입력 지정(preferBluetoothInput)도 블루투스일 때만',
      'if (bluetoothMic) preferBluetoothInput(rec)' in WSP)
check('ws: 이어폰 링크 대기도 블루투스일 때만 (waitForBluetoothLink)',
      'if (bluetoothMic) waitForBluetoothLink()' in WSP)
check('ws: 블루투스 게인도 블루투스 세션에서만 (btTuned)',
      'if (btTuned) applyBluetoothGain(copy)' in WSP)
# 블루투스 플래그는 실제 연결(장치 확인)일 때만 켜진다
ACQ = fun_src(KT_TXT, 'acquireBluetoothMic')
check('kt: acquireBluetoothMic — 실패·없음 경로마다 bluetoothMic=false',
      ACQ.count('WhisperSpeech.bluetoothMic = false') >= 4)
check('kt: acquireBluetoothMic — 실제 장치(availableCommunicationDevices) 확인 뒤에만 켠다',
      'val dev = am.availableCommunicationDevices' in ACQ
      and ACQ.find('val dev = am.availableCommunicationDevices') < ACQ.find('WhisperSpeech.bluetoothMic = ok'))

# ======================================================================
# ④ index.html ⚙️ 설정 토글 + 다리 배선
# ======================================================================
print('\n[④ index.html — ⚙️ 설정 토글 · AndroidBridge 배선 · 7개 국어]')
check('js: 설정 창(#setModal)에 🔇 무음 직접 마이크 줄',
      'id="whisperFirstBtn"' in html
      and html.find('id="setModal"') < html.find('id="whisperFirstBtn"') < html.find('id="setCloseBtn"'))
check('js: 줄 이름 "🔇 무음 직접 마이크 (음소거·띠리띡 없음)"',
      '🔇 무음 직접 마이크 (음소거·띠리띡 없음)' in html)
check('js: 설명 줄(#whisperFirstDesc) 있음', 'id="whisperFirstDesc"' in html)
check('js: Native.setWhisperFirst · Native.isWhisperFirst 다리',
      'Native.setWhisperFirst = function(on)' in html and 'Native.isWhisperFirst = function()' in html)
check('js: 다리가 B.setWhisperFirst · B.isWhisperFirst 를 부른다',
      'B.setWhisperFirst ? !!B.setWhisperFirst(!!on)' in html
      and 'B.isWhisperFirst && B.isWhisperFirst()' in html)
TOG = func_src(html, 'v199WhisperToggle')
check('js: 토글 — AND(AndroidNative).setWhisperFirst 로 켜고 끈다',
      'setWhisperFirst(want)' in TOG)
check('js: 토글 — 앱이 값을 못 받으면(옛 앱) 켜짐으로 속이지 않는다',
      'var now = ret ? want : v199WhisperOn();' in TOG)
PAINT = func_src(html, 'v199WhisperPaint')
check('js: 칠하기 — isWhisperFirst 값을 읽어 켜짐/꺼짐 글자·class',
      'v199WhisperOn()' in PAINT and "v171T('v199WhisperOn'" in PAINT
      and "v171T('v199WhisperOff'" in PAINT and 'classList' in PAINT)
check('js: 칠하기 — 웹(브리지 없음)이면 줄을 숨긴다',
      'b.hidden = !avail' in PAINT)
WIRE = _brace_src(html, '(function v199WhisperWire()')
check('js: 배선 — whisperFirstBtn 클릭 → v199WhisperToggle()',
      "v171El('whisperFirstBtn')" in WIRE and 'v199WhisperToggle()' in WIRE)
check('js: 배선 — ⚙️ 를 열 때마다 앱의 지금 값으로 다시 칠한다',
      "v171El('setBtn')" in WIRE and 'v199WhisperPaint()' in WIRE)
check('js: 화면 언어를 바꾸면 다시 칠한다 (v160ApplyExtraUi)',
      'window.v199WhisperPaint()' in func_src(html, 'v160ApplyExtraUi')
      and 'window.v199WhisperPaint = v199WhisperPaint;' in WIRE)
for key in ['v199WhisperOn', 'v199WhisperOff', 'v199WhisperDesc', 'v199WhisperOnToast',
            'v199WhisperOffToast', 'v199WhisperWebOnly']:
    entry = dict_entry(html, key)
    check('js: %s 7개 국어' % key,
          all((ln + ':') in entry for ln in LANGS) and entry.count(":'") >= 7,
          '%d개' % entry.count(":'"))

# ======================================================================
# ⑤ 런타임 — 토글 동작 (quickjs)
# ======================================================================
print('\n[⑤ 런타임 — 토글 켜기/끄기 · 웹(브리지 없음) · 옛 앱]')
try:
    ctx = quickjs.Context()
    res = json.loads(ctx.eval(r"""
var window = {};
function mkEl(id){
  return { id:id, hidden:false, textContent:'',
           classList:{ _s:{}, add:function(c){ this._s[c]=1; }, remove:function(c){ delete this._s[c]; },
                       contains:function(c){ return !!this._s[c]; } },
           addEventListener:function(){}, setAttribute:function(){}, title:'' };
}
var __els = { whisperFirstBtn:mkEl('whisperFirstBtn'), whisperFirstDesc:mkEl('desc'), setBtn:mkEl('setBtn') };
function v171El(id){ return __els[id] || null; }
function v171T(k, d){ return d; }
var __toasts = [];
function v171Toast(m){ __toasts.push(m); }
var __calls = [];
""" + func_src(html, 'v199WhisperAvailable') + func_src(html, 'v199WhisperOn')
      + func_src(html, 'v199WhisperPaint') + func_src(html, 'v199WhisperToggle') + r"""
(function(){
  var out = {};
  // ① 웹 — 브리지 없음
  out.webAvail = v199WhisperAvailable();
  out.webPaint = v199WhisperPaint();
  out.webHidden = __els.whisperFirstBtn.hidden;
  out.webToggle = v199WhisperToggle();
  out.webToast = __toasts[__toasts.length - 1];

  // ② 앱 — 기본 켜짐
  var on = true;
  window.AndroidNative = {
    setWhisperFirst: function(v){ __calls.push(v); on = !!v; return true; },
    isWhisperFirst: function(){ return on; }
  };
  __toasts.length = 0;
  out.appAvail = v199WhisperAvailable();
  out.appPaintOn = v199WhisperPaint();
  out.appHidden = __els.whisperFirstBtn.hidden;
  out.appOnClass = __els.whisperFirstBtn.classList.contains('on');
  out.appLabel = __els.whisperFirstBtn.textContent;
  // 끄기
  out.off = v199WhisperToggle();
  out.offCall = __calls[__calls.length - 1];
  out.offToast = __toasts[__toasts.length - 1];
  out.offPaint = v199WhisperPaint();
  out.offClass = __els.whisperFirstBtn.classList.contains('on');
  // 다시 켜기
  out.on2 = v199WhisperToggle();
  out.on2Call = __calls[__calls.length - 1];

  // ③ 옛 앱 — setWhisperFirst 가 값을 못 받는다 (false)
  on = true;
  window.AndroidNative.setWhisperFirst = function(v){ __calls.push(v); return false; };
  out.oldApp = v199WhisperToggle();
  return JSON.stringify(out);
})();
"""))
    check('run: 웹(브리지 없음) — 설정 줄은 숨김 · 켜짐 아님', res['webHidden'] is True and res['webPaint'] is False)
    check('run: 웹 — 토글은 거짓 + "안드로이드 앱에서만" 안내',
          res['webToggle'] is False and '안드로이드 앱에서만' in res['webToast'], res['webToast'][:40])
    check('run: 앱 — 기본 켜짐이면 줄이 보이고 class on · 라벨 켜짐',
          res['appAvail'] is True and res['appPaintOn'] is True and res['appHidden'] is False
          and res['appOnClass'] is True and '켜짐' in res['appLabel'], res['appLabel'])
    check('run: 끄기 — setWhisperFirst(false) 를 부르고 꺼짐으로 바뀐다',
          res['off'] is False and res['offCall'] is False and res['offClass'] is False
          and res['offPaint'] is False)
    check('run: 끄기 안내 "무음 직접 마이크를 껐어요"', '껐어요' in res['offToast'], res['offToast'][:40])
    check('run: 다시 켜기 — setWhisperFirst(true)', res['on2'] is True and res['on2Call'] is True)
    check('run: 옛 앱(set 실패) — 켜짐으로 속이지 않고 지금 값(true)을 그대로',
          res['oldApp'] is True)
except Exception as e:                          # noqa: BLE001
    check('run: 토글 quickjs 실행', False, str(e)[:160])

# ======================================================================
# ⑥ 버전 · 공지 · 파일 · 문법
# ======================================================================
print('\n[⑥ 버전 199 · 1.9.9 · v199 공지 · 파일 · 문법]')
# v200 에서 versionCode 200 · 2.0.0 으로 올렸다 — 이 검사는 'v199 이상'을 본다 (정확한 현재 버전은 v200 검사가 본다)
_vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
check('versionCode ≥199', _vc is not None and int(_vc.group(1)) >= 199, _vc.group(1) if _vc else '')
_vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('versionName ≥1.9.9', _vn is not None and tuple(int(x) for x in _vn.group(1).split('.')) >= (1, 9, 9),
      _vn.group(1) if _vn else '')
_ver = _vn.group(1) if _vn else ''
check('푸터 ' + _ver, ('June bee Version ' + _ver) in html and 'June bee Version 1.9.8' not in html)
check('여행비서 버전 표기 ' + _ver,
      re.search(r'id="aiTripVer"[^>]*>June bee Version ' + re.escape(_ver) + '<', html) is not None)
check('appVersion 7개 국어 = ' + _ver, html.count('June bee Version ' + _ver) >= 9,
      '%d회' % html.count('June bee Version ' + _ver))
WORDS = ['업데이트', 'update', '更新', 'อัปเดต', 'cập nhật', 'actualización']
check('공지: v199 카드 7개 국어', html.count('✨ June bee v199') >= 7
      and all(('✨ June bee v199 %s' % w) in html for w in WORDS),
      '%d개' % html.count('✨ June bee v199'))
check('공지 문구: 무음 직접 마이크 · 설정에서 켜기/끄기 · 모델 준비',
      '무음 직접 마이크' in html and '설정에 🔇 무음 직접 마이크 켜기/끄기' in html
      and '모델을 아직 안 받았으면' in html)
check('공지 문구: v198 카드(볼륨 바·두 번 읽기)도 남아 있다',
      '✨ June bee v198' in html and '삼성 음량 막대' in html)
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
print('v199 모든 검사 통과 ✅')
