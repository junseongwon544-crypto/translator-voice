# -*- coding: utf-8 -*-
"""v201 검사 — ⚡ 직접 마이크(AudioRecord) + Deepgram Nova-3 STT (무음 · 고성능)

준 요청(2026-12-18): 삼성에서 '띠리띡' 소리·OS 음량 바 없이, 한국어·영어·태국어·일본어·중국어·
베트남어·스페인어를 빠르고 정확하게 받아 적기.
  → 구글 SpeechRecognizer 를 거치지 않고 AudioRecord(VOICE_RECOGNITION) 로 16kHz PCM 을 받아
    v204 부터는 읽은 PCM 을 실시간 WebSocket(wss) 바이너리로 보내고, 말이 끝나면
    Finalize/speech_final 로 최종 결과를 받는다.

  ① .gitignore — local.properties · android/local.properties (키가 git 에 올라가지 않는다)
  ② build.gradle.kts — buildFeatures buildConfig · local.properties → BuildConfig.DEEPGRAM_API_KEY
  ③ DeepgramSpeech.kt — AudioRecord 직접 · 음량/포커스/MODE_IN_COMMUNICATION/SpeechRecognizer 없음
     · nova-3 엔드포인트 · Token 인증 · audio/wav · 시간제한 · 언어 매핑 · stop/cancel
  ④ MainActivity.kt — 키·설정 기본값 · JsBridge 3종 · startListenNow 가 startDeepgram 을 **먼저**
     · srFinal/srEnd · 무음 srNoSpeech · HTTP/네트워크 오류 → listenWithRecognizer 폴백
     · stopListening · cancelListening · onPause · onDestroy 배선
  ⑤ index.html — ⚙️ 설정 토글(⚡ 무음 고성능 마이크) · 다리 3종 · 7개 국어 · quickjs 런타임
  ⑥ 버전 201 / 2.0.1 · v201 공지 7개 국어 · assets 동일 · esprima

  python3 tests/v201_deepgram_mic.py [index.html 경로]
"""
import json
import os
import re
import subprocess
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
DG = os.path.join(JAVA, 'DeepgramSpeech.kt')
DG_TXT = open(DG, encoding='utf-8').read() if os.path.exists(DG) else ''
GITIGNORE = os.path.join(ROOT, '.gitignore')
GITIGNORE_TXT = open(GITIGNORE, encoding='utf-8').read() if os.path.exists(GITIGNORE) else ''
LOCAL_PROPS = os.path.join(ROOT, 'android', 'local.properties')
_LP_TXT = open(LOCAL_PROPS, encoding='utf-8').read() if os.path.exists(LOCAL_PROPS) else ''
# 검사 파일에도 키를 적어 두지 않는다 — local.properties(또는 환경변수)에서 읽어 'git 에 올라갔는지'만 본다
_m = re.search(r'DEEPGRAM_API_KEY\s*=\s*(\S+)', _LP_TXT)
KEY = (_m.group(1) if _m else os.environ.get('DEEPGRAM_API_KEY', '')).strip()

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
    if j < 0:
        return ''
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
    m = re.search(r'\b' + re.escape(key) + r':\{([^\n]*)', src)
    return m.group(1) if m else ''


def sh(cmd):
    try:
        r = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           shell=True, timeout=60)
        return r.returncode, r.stdout.decode('utf-8', 'replace')
    except Exception as e:                          # noqa: BLE001
        return -1, str(e)


print('v201 검사 —', path)

# ======================================================================
# ① .gitignore — 키 파일은 git 에 올리지 않는다
# ======================================================================
print('\n[① .gitignore — local.properties · android/local.properties]')
lines = [ln.strip() for ln in GITIGNORE_TXT.splitlines()]
check('.gitignore 에 local.properties 줄', 'local.properties' in lines)
check('.gitignore 에 android/local.properties 줄', 'android/local.properties' in lines)
check('android/local.properties 가 저장소에 올라가 있지 않다 (git ls-files)',
      'android/local.properties' not in sh('git ls-files')[1])
check('android/local.properties 파일이 있다 (빌드용 키)', os.path.exists(LOCAL_PROPS))
_lp = open(LOCAL_PROPS, encoding='utf-8').read() if os.path.exists(LOCAL_PROPS) else ''
check('android/local.properties 에 DEEPGRAM_API_KEY 가 있다', 'DEEPGRAM_API_KEY=' in _LP_TXT)
rc, out = sh('git check-ignore -q android/local.properties && echo IGNORED')
check('git check-ignore — android/local.properties 는 무시된다', 'IGNORED' in out)
if KEY:
    rc, out = sh('git grep -l %s || true' % KEY)
    check('git grep — 추적 중인 파일에 키가 0건', out.strip() == '', out.strip()[:80])
    rc, out = sh('grep -rn %s . --exclude-dir=.git --exclude-dir=build --exclude-dir=.gradle '
                 '--exclude-dir=.cxx --exclude=local.properties 2>/dev/null | head -5' % KEY)
    check('작업 트리(git 제외 대상 빼고)에도 키가 0건', out.strip() == '', out.strip()[:100])
else:
    check('키를 local.properties 에서 읽어 검사한다', False, 'local.properties 에 키 없음')
# 키 모양(32자리 이상 헥스)이 소스에 박혀 있지 않은지 — 키 값을 몰라도 잡아낸다
_hexhits = []
for _f in sh('git ls-files')[1].split():
    if not os.path.exists(_f) or os.path.isdir(_f):
        continue
    try:
        _t = open(_f, encoding='utf-8', errors='ignore').read()
    except Exception:                           # noqa: BLE001
        continue
    if re.search(r'(DEEPGRAM_API_KEY|[Aa]uthorization)[^\n]{0,24}[0-9a-fA-F]{32}', _t):
        _hexhits.append(_f)
check('추적 파일에 키 값을 그대로 적어 둔 곳이 없다', not _hexhits, ','.join(_hexhits)[:80])

# ======================================================================
# ② build.gradle.kts — BuildConfig.DEEPGRAM_API_KEY
# ======================================================================
print('\n[② build.gradle.kts — buildConfig · local.properties → BuildConfig.DEEPGRAM_API_KEY]')
check('buildFeatures { buildConfig = true }', re.search(r'buildFeatures\s*\{\s*buildConfig\s*=\s*true', GRADLE_TXT) is not None)
check('rootProject.file("local.properties") 를 읽는다', 'rootProject.file("local.properties")' in GRADLE_TXT)
check('Properties().load — local.properties 파싱', 'dgProperties.load' in GRADLE_TXT)
check('getProperty("DEEPGRAM_API_KEY")', 'getProperty("DEEPGRAM_API_KEY")' in GRADLE_TXT)
check('buildConfigField("String", "DEEPGRAM_API_KEY", …)',
      re.search(r'buildConfigField\("String",\s*"DEEPGRAM_API_KEY"', GRADLE_TXT) is not None)
check('키가 없으면 빈 문자열 (?: "")', '?: ""' in GRADLE_TXT)
check('versionCode 204', re.search(r'versionCode\s*=\s*204\b', GRADLE_TXT) is not None)
check('versionName "1.0.4"', 'versionName = "1.0.4"' in GRADLE_TXT)

# ======================================================================
# ③ DeepgramSpeech.kt — 직접 마이크 · Nova-3 · 무음(음량·포커스 없음)
# ======================================================================
print('\n[③ DeepgramSpeech.kt — AudioRecord 직접 · nova-3 · 음량/포커스/인식기 없음]')
check('DeepgramSpeech.kt 파일이 있다', DG_TXT != '')
check('class DeepgramSpeech(context) · Callback 4종',
      'class DeepgramSpeech(private val context: Context)' in DG_TXT
      and all(k in DG_TXT for k in ['fun onResult(', 'fun onNoSpeech(', 'fun onError(', 'fun onEnd()']))
check('AudioRecord 직접 사용', 'AudioRecord(' in DG_TXT and 'AudioRecord.getMinBufferSize' in DG_TXT)
check('16kHz mono 16-bit PCM', 'SAMPLE_RATE = 16000' in DG_TXT
      and 'AudioFormat.CHANNEL_IN_MONO' in DG_TXT and 'AudioFormat.ENCODING_PCM_16BIT' in DG_TXT)
check('소스는 VOICE_RECOGNITION · 이어폰일 때만 VOICE_COMMUNICATION',
      'MediaRecorder.AudioSource.VOICE_RECOGNITION' in DG_TXT
      and 'MediaRecorder.AudioSource.VOICE_COMMUNICATION' in DG_TXT
      and 'if (WhisperSpeech.bluetoothMic) MediaRecorder.AudioSource.VOICE_COMMUNICATION' in DG_TXT)
check('SpeechRecognizer 를 쓰지 않는다',
      'SpeechRecognizer.' not in DG_TXT and 'import android.speech' not in DG_TXT
      and 'createSpeechRecognizer' not in DG_TXT)
check('setStreamVolume 없음', 'setStreamVolume' not in DG_TXT)
check('requestAudioFocus 없음', 'requestAudioFocus' not in DG_TXT)
check('MODE_IN_COMMUNICATION 없음', 'MODE_IN_COMMUNICATION' not in DG_TXT)
check('MODE_NORMAL · adjustVolume · setSpeakerphoneOn 없음',
      all(k not in DG_TXT for k in ['adjustStreamVolume', 'setSpeakerphoneOn', 'AudioManager.MODE_NORMAL']))
check('nova-3 엔드포인트 (model=nova-3)', 'model=nova-3' in DG_TXT)
check('api.deepgram.com/v1/listen (wss 스트리밍)', 'wss://api.deepgram.com/v1/listen' in DG_TXT)
check('smart_format=$smartFormat(ko false) · punctuate=true', 'smart_format=$smartFormat' in DG_TXT and 'punctuate=true' in DG_TXT
      and 'startsWith("ko")) "false" else "true"' in DG_TXT)
check('Authorization: Token <key>', '"Authorization", "Token ${s.apiKey}"' in DG_TXT)
check('OkHttp WebSocket (WebSocketListener · newWebSocket)',
      'WebSocketListener' in DG_TXT and 'newWebSocket(' in DG_TXT and 'import okhttp3.WebSocket' in DG_TXT)
check('connectTimeout 5000 · writeTimeout 8000 · 스트리밍 읽기 타임아웃 없음',
      'CONNECT_TIMEOUT_MS = 5000' in DG_TXT and 'WRITE_TIMEOUT_MS = 8000' in DG_TXT
      and 'readTimeout(0, TimeUnit.MILLISECONDS)' in DG_TXT)
check('linear16 PCM 바이트 (pcm16Bytes · n * 2)',
      'fun pcm16Bytes(' in DG_TXT and 'ByteArray(n * 2)' in DG_TXT)
check('Results 파싱 — channel.alternatives[0].transcript · is_final · speech_final',
      all(k in DG_TXT for k in ['"channel"', '"alternatives"', '"transcript"', '"is_final"', '"speech_final"']))
check('stop() · cancel() · isRunning', 'fun stop()' in DG_TXT and 'fun cancel()' in DG_TXT
      and 'val isRunning' in DG_TXT)
check('VAD 무음 종료 (silenceMs) · 최대 35초 (DEFAULT_MAX_MS = 35_000L)',
      'silenceMs' in DG_TXT and 'elapsedMs - lastVoicedMs >= s.silenceMs' in DG_TXT
      and 'DEFAULT_MAX_MS = 35_000L' in DG_TXT)
LANG = fun_src(DG_TXT, 'langFor')
check('langFor 있는지', LANG != '')
for tag, want in [('"ko"', 'startsWith("ko")'), ('"en"', 'startsWith("en")'),
                  ('"ja"', 'startsWith("ja")'), ('"th"', 'startsWith("th")'),
                  ('"vi"', 'startsWith("vi")'), ('"es"', 'startsWith("es")')]:
    check('langFor %s' % tag, want in LANG and tag in LANG)
check('langFor zh-TW (tw/hant/hk) · zh-CN · fallback multi',
      'zh-TW' in LANG and 'zh-CN' in LANG and '"multi"' in LANG)
# 태국어 공백 정리 — Nova-3 가 태국어를 음절마다 띄어 놓는 것을 되돌린다 (2026-12-18 실측)
CL = fun_src(DG_TXT, 'cleanupTranscript')
check('cleanupTranscript 있음 · 태국어(th)만 손댄다', CL != '' and 'if (lang != "th")' in CL)
check('태국 글자 범위 U+0E00~U+0E7F', '\\u0E00' in DG_TXT and '\\u0E7F' in DG_TXT)
check('태국 글자끼리 사이의 공백만 지운다 (양쪽 isThai)', 'isThai(text[i - 1]) && isThai(text[i + 1])' in CL)
check('최종·중간 결과가 cleanupTranscript(언어, 글) 를 거친다',
      'cleanupTranscript(dgLang, raw)' in DG_TXT and 'cleanupTranscript(dgLang, all)' in DG_TXT)


def _py_thai_cleanup(t):
    """Kotlin 과 같은 규칙 — 태국 글자 사이 공백만 지운다 (검사용 복제)"""
    out = []
    for i, c in enumerate(t):
        if c in ' \u00A0' and 0 < i < len(t) - 1 and 0x0E00 <= ord(t[i - 1]) <= 0x0E7F \
                and 0x0E00 <= ord(t[i + 1]) <= 0x0E7F:
            continue
        out.append(c)
    return ''.join(out).strip()


_MEASURED_TH = 'สวัส ดี ครับ ไป สนา ม บ น สุ ว รรณ ภู มิ เท่า ไหร่ ครับ'
_TH_WANT = _MEASURED_TH.replace(' ', '')   # 음절 사이 공백만 지운 결과
check('규칙(파이썬 복제) — 실측 태국어 음절 공백이 낱말로 붙는다',
      _py_thai_cleanup(_MEASURED_TH) == _TH_WANT, _py_thai_cleanup(_MEASURED_TH))
check('규칙 — 숫자·라틴 옆 공백은 그대로 (ห้อง 305)',
      _py_thai_cleanup('ห้อง 305') == 'ห้อง 305', _py_thai_cleanup('ห้อง 305'))

# ======================================================================
# ④ MainActivity.kt — 키·설정·JsBridge·startListenNow 순서·폴백·정리
# ======================================================================
print('\n[④ MainActivity.kt — 설정·JsBridge·startDeepgram 우선 · 폴백 · stop/cancel/onPause]')
check('KEY_DEEPGRAM_FIRST = "deepgram_first_v201"',
      'const val KEY_DEEPGRAM_FIRST = "deepgram_first_v201"' in KT_TXT)
check('KEY_DEEPGRAM_KEY = "deepgram_api_key"',
      'const val KEY_DEEPGRAM_KEY = "deepgram_api_key"' in KT_TXT)
DF = fun_src(KT_TXT, 'deepgramFirstOn')
check('deepgramFirstOn — 기본값 true · 실패해도 true',
      'aiPrefs.getBoolean(KEY_DEEPGRAM_FIRST, true)' in DF
      and re.search(r'private fun deepgramFirstOn\(\): Boolean = try \{.*?\} catch \(e: Exception\) \{\s*true\s*\}',
                    KT_TXT, re.S) is not None)
AK = fun_src(KT_TXT, 'activeDeepgramKey')
check('activeDeepgramKey — 사용자 키 → BuildConfig 순서',
      'aiPrefs.getString(KEY_DEEPGRAM_KEY' in AK and 'BuildConfig.DEEPGRAM_API_KEY' in AK
      and AK.find('aiPrefs.getString') < AK.find('BuildConfig.DEEPGRAM_API_KEY'))
check('activeDeepgramKey — 사용자 키가 비어 있지 않으면 그것을 쓴다',
      re.search(r'if \(saved\.isNotBlank\(\)\) return saved\.trim\(\)', AK) is not None)
check('JsBridge.setDeepgramFirst(on: Boolean): Boolean',
      re.search(r'@JavascriptInterface\s*\n\s*fun setDeepgramFirst\(on: Boolean\): Boolean', KT_TXT) is not None)
check('setDeepgramFirst — putBoolean(KEY_DEEPGRAM_FIRST, on)',
      'putBoolean(KEY_DEEPGRAM_FIRST, on)' in fun_src(KT_TXT, 'setDeepgramFirst'))
check('JsBridge.isDeepgramFirst(): Boolean = deepgramFirstOn()',
      re.search(r'fun isDeepgramFirst\(\): Boolean = deepgramFirstOn\(\)', KT_TXT) is not None)
check('JsBridge.hasDeepgramKey(): Boolean = activeDeepgramKey().isNotBlank()',
      re.search(r'fun hasDeepgramKey\(\): Boolean = activeDeepgramKey\(\)\.isNotBlank\(\)', KT_TXT) is not None)
check('필드 deepgramSpeech: DeepgramSpeech?', 'private var deepgramSpeech: DeepgramSpeech? = null' in KT_TXT)

SLN = fun_src(KT_TXT, 'startListenNow')
_i_dg = SLN.find('startDeepgram(gen, langTag)')
_i_wh = SLN.find('if (whisperFirstOn())')
_i_lr = SLN.find('listenWithRecognizer(gen, langTag')
check('startListenNow — 설정·키·인터넷 조건 확인',
      'if (deepgramFirstOn() && activeDeepgramKey().isNotBlank() && isNetworkAvailable())' in SLN)
check('startListenNow — startDeepgram 이 가장 먼저', 0 < _i_dg < _i_wh and 0 < _i_dg < _i_lr,
      'dg=%d whisper=%d recognizer=%d' % (_i_dg, _i_wh, _i_lr))
check('startListenNow — startDeepgram 뒤 return (아래 경로로 새지 않는다)',
      re.search(r'startDeepgram\(gen, langTag\)\s*\n\s*return', SLN) is not None)

SD = fun_src(KT_TXT, 'startDeepgram')
check('startDeepgram — DeepgramSpeech.start(key, langTag, callback, silenceMs, …)',
      'ds.start(key, langTag, object : DeepgramSpeech.Callback' in SD)
check('startDeepgram — 결과를 srFinal 로 보낸다', 'emit("srFinal", "text" to text)' in SD)
check('startDeepgram — 끝나면 srFinish (srEnd)', 'srFinish()' in SD)
check('startDeepgram — 무음이면 srNoSpeech + no-speech 오류',
      'emit("srNoSpeech"' in SD and 'emit("srError", "code" to "no-speech")' in SD)
check('startDeepgram — ttsEchoCheck 에코 차단 (6초 + 낱말 겹침)', 'ttsEchoCheck(text)' in SD)
check('startDeepgram — HTTP·네트워크 오류면 listenWithRecognizer 로 폴백',
      'listenWithRecognizer(gen, srLangTag, srContinuing, srWantInterim)' in SD
      and 'fellBack = true' in SD)
check('startDeepgram — 폴백·에코로 끝난 세션은 onEnd 에서 srEnd 를 또 보내지 않는다',
      'if (fellBack || echoDropped) return' in SD)
check('startDeepgram — 대기속도를 무음 종료 시간으로 (450~2000ms · 이어폰 450~1200ms)',
      'coerceIn(450L, 2000L)' in SD and 'coerceIn(450L, 1200L)' in SD)

STP = fun_src(KT_TXT, 'stopListening')
check('stopListening — Deepgram 듣던 것을 stop()', 'ds.stop()' in STP and 'deepgramSpeech' in STP)
CAN = fun_src(KT_TXT, 'cancelListening')
check('cancelListening — deepgramSpeech?.cancel()', 'deepgramSpeech?.cancel()' in CAN)
FNP = fun_src(KT_TXT, 'finishPartialNow')
check('finishPartialNow — deepgramSpeech?.cancel()', 'deepgramSpeech?.cancel()' in FNP)
TTS = fun_src(KT_TXT, 'startTtsSession')
check('읽기 시작 — deepgramSpeech?.cancel() (스피커 에코 방지)', 'deepgramSpeech?.cancel()' in TTS)
PAUSE = _brace_src(KT_TXT, 'override fun onPause()')
check('onPause — deepgramSpeech?.cancel()', 'deepgramSpeech?.cancel()' in PAUSE)
DEST = _brace_src(KT_TXT, 'override fun onDestroy()')
check('onDestroy — deepgramSpeech?.cancel() · null',
      'deepgramSpeech?.cancel()' in DEST and 'deepgramSpeech = null' in DEST)

# ======================================================================
# ⑤ index.html — ⚙️ 설정 토글 · 다리 · 7개 국어
# ======================================================================
print('\n[⑤ index.html — ⚙️ 설정 토글 · AndroidBridge 배선 · 7개 국어]')
check('설정 창(#setModal) 안에 ⚡ 무음 고성능 마이크 줄',
      'id="deepgramFirstBtn"' in html
      and html.find('id="setModal"') < html.find('id="deepgramFirstBtn"') < html.find('id="setCloseBtn"'))
check('whisperFirstBtn 바로 위에 있다 (브리프 순서)',
      html.find('id="deepgramFirstBtn"') < html.find('id="whisperFirstBtn"'))
check('설명 줄(#deepgramFirstDesc) 있음', 'id="deepgramFirstDesc"' in html)
check('라벨 — ⚡ 무음 고성능 마이크 (Deepgram · 띠릭 없음)',
      '⚡ 무음 고성능 마이크 (Deepgram · 띠릭 없음)' in html)
check('Native.setDeepgramFirst · isDeepgramFirst · hasDeepgramKey 다리',
      'Native.setDeepgramFirst = function(on)' in html
      and 'Native.isDeepgramFirst = function()' in html
      and 'Native.hasDeepgramKey = function()' in html)
check('다리가 B.setDeepgramFirst · B.isDeepgramFirst · B.hasDeepgramKey 를 부른다',
      'B.setDeepgramFirst ? !!B.setDeepgramFirst(!!on)' in html
      and 'B.isDeepgramFirst && B.isDeepgramFirst()' in html
      and 'B.hasDeepgramKey && B.hasDeepgramKey()' in html)
TOG = func_src(html, 'v201DeepgramToggle')
check('토글 — AndroidNative.setDeepgramFirst 로 켜고 끈다', 'setDeepgramFirst(want)' in TOG)
check('토글 — 앱이 값을 못 받으면 켜짐으로 속이지 않는다', 'var now = ret ? want : v201DeepgramOn();' in TOG)
PAINT = func_src(html, 'v201DeepgramPaint')
check('칠하기 — isDeepgramFirst 값을 읽어 켜짐/꺼짐 글자·class',
      'v201DeepgramOn()' in PAINT and "v171T('v201DeepgramOn'" in PAINT
      and "v171T('v201DeepgramOff'" in PAINT and 'classList' in PAINT)
check('칠하기 — 웹(브리지 없음)이면 줄을 숨긴다', 'b.hidden = !avail' in PAINT)
check('칠하기 — 키가 없으면 "키 없음" 안내로 바꾼다', 'v201DeepgramNoKey' in PAINT and 'v201DeepgramHasKey()' in PAINT)
WIRE = _brace_src(html, '(function v201DeepgramWire()')
check('배선 — deepgramFirstBtn 클릭 → v201DeepgramToggle()',
      "v171El('deepgramFirstBtn')" in WIRE and 'v201DeepgramToggle()' in WIRE)
check('배선 — ⚙️ 를 열 때마다 앱의 지금 값으로 다시 칠한다',
      "v171El('setBtn')" in WIRE and 'v201DeepgramPaint()' in WIRE)
check('화면 언어를 바꾸면 다시 칠한다 (v160ApplyExtraUi)',
      'window.v201DeepgramPaint()' in func_src(html, 'v160ApplyExtraUi')
      and 'window.v201DeepgramPaint = v201DeepgramPaint;' in WIRE)
for key in ['v201DeepgramOn', 'v201DeepgramOff', 'v201DeepgramDesc', 'v201DeepgramOnToast',
            'v201DeepgramOffToast', 'v201DeepgramWebOnly', 'v201DeepgramNoKey']:
    entry = dict_entry(html, key)
    check('js: %s 7개 국어' % key,
          all((ln + ':') in entry for ln in LANGS) and entry.count(":'") >= 7,
          '%d개' % entry.count(":'"))

# ======================================================================
# ⑥ 런타임 — Deepgram 토글 (quickjs)
# ======================================================================
print('\n[⑥ 런타임 — 토글 켜기/끄기 · 웹(브리지 없음) · 키 없음 · 옛 앱]')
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
var __els = { deepgramFirstBtn:mkEl('deepgramFirstBtn'), deepgramFirstDesc:mkEl('desc'), setBtn:mkEl('setBtn') };
function v171El(id){ return __els[id] || null; }
function v171T(k, d){ return d; }
var __toasts = [];
function v171Toast(m){ __toasts.push(m); }
var __calls = [];
""" + func_src(html, 'v201DeepgramAvailable') + func_src(html, 'v201DeepgramOn')
      + func_src(html, 'v201DeepgramHasKey') + func_src(html, 'v201DeepgramPaint')
      + func_src(html, 'v201DeepgramToggle') + r"""
(function(){
  var out = {};
  // ① 웹 — 브리지 없음
  out.webAvail = v201DeepgramAvailable();
  out.webPaint = v201DeepgramPaint();
  out.webHidden = __els.deepgramFirstBtn.hidden;
  out.webToggle = v201DeepgramToggle();
  out.webToast = __toasts[__toasts.length - 1];

  // ② 앱 — 기본 켜짐 · 키 있음
  var on = true, hasKey = true;
  window.AndroidNative = {
    setDeepgramFirst: function(v){ __calls.push(v); on = !!v; return true; },
    isDeepgramFirst: function(){ return on; },
    hasDeepgramKey: function(){ return hasKey; }
  };
  __toasts.length = 0;
  out.appAvail = v201DeepgramAvailable();
  out.appPaintOn = v201DeepgramPaint();
  out.appHidden = __els.deepgramFirstBtn.hidden;
  out.appOnClass = __els.deepgramFirstBtn.classList.contains('on');
  out.appLabel = __els.deepgramFirstBtn.textContent;
  out.appDesc = __els.deepgramFirstDesc.textContent;
  // 키가 없으면 설명이 "키 없음" 안내로
  hasKey = false;
  v201DeepgramPaint();
  out.noKeyDesc = __els.deepgramFirstDesc.textContent;
  hasKey = true;
  // 끄기
  out.off = v201DeepgramToggle();
  out.offCall = __calls[__calls.length - 1];
  out.offToast = __toasts[__toasts.length - 1];
  out.offPaint = v201DeepgramPaint();
  out.offClass = __els.deepgramFirstBtn.classList.contains('on');
  // 다시 켜기
  out.on2 = v201DeepgramToggle();
  out.on2Call = __calls[__calls.length - 1];

  // ③ 옛 앱 — setDeepgramFirst 가 값을 못 받는다 (false)
  on = true;
  window.AndroidNative.setDeepgramFirst = function(v){ __calls.push(v); return false; };
  out.oldApp = v201DeepgramToggle();
  return JSON.stringify(out);
})();
"""))
    check('run: 웹(브리지 없음) — 설정 줄은 숨김 · 켜짐 아님', res['webHidden'] is True and res['webPaint'] is False)
    check('run: 웹 — 토글은 거짓 + "안드로이드 앱에서만" 안내',
          res['webToggle'] is False and '안드로이드 앱에서만' in res['webToast'], res['webToast'][:40])
    check('run: 앱 — 기본 켜짐이면 줄이 보이고 class on · 라벨 켜짐',
          res['appAvail'] is True and res['appPaintOn'] is True and res['appHidden'] is False
          and res['appOnClass'] is True and '켜짐' in res['appLabel'], res['appLabel'])
    check('run: 켜짐 설명 — Deepgram Nova-3 · 여러 나라 말',
          'Deepgram Nova-3' in res['appDesc'] and '스페인어' in res['appDesc'], res['appDesc'][:40])
    check('run: 키가 없으면 설명이 "키 없음" 안내로 바뀐다', '키가 없' in res['noKeyDesc'], res['noKeyDesc'][:40])
    check('run: 끄기 — setDeepgramFirst(false) 를 부르고 꺼짐으로 바뀐다',
          res['off'] is False and res['offCall'] is False and res['offClass'] is False
          and res['offPaint'] is False)
    check('run: 끄기 안내 "무음 고성능 마이크를 껐어요"', '껐어요' in res['offToast'], res['offToast'][:40])
    check('run: 다시 켜기 — setDeepgramFirst(true)', res['on2'] is True and res['on2Call'] is True)
    check('run: 옛 앱(set 실패) — 켜짐으로 속이지 않고 지금 값(true)을 그대로', res['oldApp'] is True)
except Exception as e:                          # noqa: BLE001
    check('run: Deepgram 토글 quickjs 실행', False, str(e)[:160])

# ======================================================================
# ⑦ 이전 기능 유지 · 버전 201 / 2.0.1 · 공지 · 파일 · 문법
# ======================================================================
print('\n[⑦ v199·v200 기능 유지 · 버전 201 / 2.0.1 · v201 공지 · 파일 · 문법]')
check('js: v199 Whisper 토글 · v200 온디바이스 토글 유지',
      'id="whisperFirstBtn"' in html and 'id="onDeviceSrBtn"' in html
      and 'v199WhisperToggle' in html and 'v200OnDeviceToggle' in html)
check('kt: v199 WhisperSpeech · v200 온디바이스 인식기 유지',
      'private fun startWhisper(' in KT_TXT and 'canUseOnDeviceRecognizer(' in KT_TXT)
check('kt: v198 에코 상수 유지', 'TTS_MIC_GAP_MS' in KT_TXT and 'TTS_ECHO_WINDOW_MS' in KT_TXT)
check('versionCode 204', re.search(r'versionCode\s*=\s*204\b', GRADLE_TXT) is not None)
check('versionName "1.0.4"', 'versionName = "1.0.4"' in GRADLE_TXT)
check('푸터 1.0.4', 'June bee Version 1.0.4' in html and 'June bee Version 1.0.3' not in html)
check('여행비서 버전 표기 1.0.4',
      re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.4<', html) is not None)
check('appVersion 7개 국어 = 1.0.4', html.count('June bee Version 1.0.4') >= 9,
      '%d회' % html.count('June bee Version 1.0.4'))
WORDS = ['업데이트', 'update', '更新', 'อัปเดต', 'cập nhật', 'actualización']
check('공지: v201 카드 7개 국어', html.count('✨ June bee v201') >= 7
      and all(('✨ June bee v201 %s' % w) in html for w in WORDS),
      '%d개' % html.count('✨ June bee v201'))
check('공지 문구: 무음 · Deepgram Nova-3 · 설정 토글',
      'Deepgram Nova-3' in html and '무음 고성능 마이크' in html)
check('공지 문구: v200 카드(온디바이스)도 남아 있다', '✨ June bee v200' in html)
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
print('v201 모든 검사 통과 ✅')
