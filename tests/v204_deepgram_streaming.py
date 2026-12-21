# -*- coding: utf-8 -*-
"""v204 검사 — ⚡ Deepgram Nova-3 실시간 WebSocket 스트리밍 (말하는 즉시 받아 적기)

v201: 녹음이 끝난 PCM 을 WAV 한 덩이로 HTTPS POST → 말 끝난 뒤 1.5~2.5초
v204: AudioRecord 로 읽은 20ms PCM(linear16)을 **읽는 즉시**
      wss://api.deepgram.com/v1/listen 바이너리 프레임으로 보낸다.
      · interim_results=true → !is_final 은 onPartial → 화면 srPartial 실시간 미리보기
      · speech_final / Finalize 뒤 is_final → onResult → 화면 srFinal 최종 발화
      · 연결 실패·타임아웃·인증 오류 → onError → MainActivity 가 조용히 구글 인식기로 폴백
      · 무음/이어폰 규칙(VOICE_COMMUNICATION · BT_GAIN) · 35초 최대 · 8초 무음 · 태국어 공백 정리 유지

  python3 tests/v204_deepgram_streaming.py [index.html 경로]
"""
import json
import os
import re
import subprocess
import sys

import esprima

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
_m = re.search(r'DEEPGRAM_API_KEY\s*=\s*(\S+)', _LP_TXT)
KEY = (_m.group(1) if _m else os.environ.get('DEEPGRAM_API_KEY', '')).strip()

fails = []
checks = [0]
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
WORDS = ['업데이트', 'update', '更新', 'อัปเดต', 'cập nhật', 'actualización']


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-58s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-58s %s' % (name, detail))


def _brace_src(src, needle):
    """{ ... } 덩이를 꺼낸다 — 문자열·주석 안의 괄호는 세지 않는다."""
    i = src.find(needle)
    if i < 0:
        return ''
    j = src.find('{', i)
    if j < 0:
        return ''
    depth, k, in_str = 0, j, None
    in_line = False
    in_block = False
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


def fun_src(src, name):
    return _brace_src(src, 'fun ' + name + '(')


def cls_src(src, name):
    return _brace_src(src, 'class ' + name)


def sh(cmd):
    try:
        r = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           shell=True, timeout=60)
        return r.returncode, r.stdout.decode('utf-8', 'replace')
    except Exception as e:                          # noqa: BLE001
        return -1, str(e)


print('v204 검사 —', path)

# ======================================================================
# ① build.gradle.kts — OkHttp 의존성 · 버전 204 / 1.0.4 · 키는 local.properties 만
# ======================================================================
print('\n[① build.gradle.kts — OkHttp WebSocket 의존성 · 버전 204 / 1.0.4]')
check('okhttp 의존성 (com.squareup.okhttp3:okhttp:4.12.0)',
      'implementation("com.squareup.okhttp3:okhttp:4.12.0")' in GRADLE_TXT)
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
check('versionCode 204', vc is not None and int(vc.group(1)) == 204, vc.group(1) if vc else '')
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('versionName 1.0.4', vn is not None and vn.group(1) == '1.0.4', vn.group(1) if vn else '')
check('BuildConfig.DEEPGRAM_API_KEY 규칙 유지 (local.properties → buildConfigField)',
      'rootProject.file("local.properties")' in GRADLE_TXT
      and 'buildConfigField("String", "DEEPGRAM_API_KEY"' in GRADLE_TXT
      and 'buildFeatures {\n        buildConfig = true\n    }' in GRADLE_TXT)
check('.gitignore — local.properties · android/local.properties',
      'local.properties' in [ln.strip() for ln in GITIGNORE_TXT.splitlines()]
      and 'android/local.properties' in [ln.strip() for ln in GITIGNORE_TXT.splitlines()])
check('android/local.properties 가 git 추적에 없다', 'android/local.properties' not in sh('git ls-files')[1])
check('android/local.properties 에 DEEPGRAM_API_KEY 가 있다', KEY != '' and KEY in _LP_TXT)
if KEY:
    rc, out = sh('git grep -l %s || true' % KEY)
    check('git grep — 추적 파일에 키가 0건', out.strip() == '', out.strip()[:80])
    check('키 값이 소스·테스트(추적 파일)에 박혀 있지 않다',
          out.strip() == '' and KEY not in DG_TXT and KEY not in KT_TXT)

# ======================================================================
# ② DeepgramSpeech.kt — WebSocket URL · 요청 파라미터
# ======================================================================
print('\n[② DeepgramSpeech.kt — wss://api.deepgram.com/v1/listen · 파라미터 10종]')
check('WS_ENDPOINT = "wss://api.deepgram.com/v1/listen"',
      'const val WS_ENDPOINT = "wss://api.deepgram.com/v1/listen"' in DG_TXT)
check('MODEL = "nova-3"', 'const val MODEL = "nova-3"' in DG_TXT)
SU = fun_src(DG_TXT, 'streamUrl')
check('streamUrl(dgLang, endpointingMs) 가 있다', SU != '')
for frag in ['model=$MODEL', 'language=$dgLang', 'encoding=linear16', 'sample_rate=$SAMPLE_RATE',
             'channels=1', 'interim_results=true', 'punctuate=true', 'smart_format=$smartFormat',
             'endpointing=$ep', 'vad_events=true']:
    check('streamUrl 파라미터 %s' % frag, frag in SU)
check('v250 smart_format — dgLang 이 ko 로 시작하면 false · 그 외 true (한국어 「구조」가 숫자로 바뀌던 것)',
      'val smartFormat = if (dgLang.trim().lowercase().startsWith("ko")) "false" else "true"' in SU)
check('endpointing 은 300~2000ms 로 자른다 (MIN_ENDPOINTING_MS/MAX_ENDPOINTING_MS)',
      'MIN_ENDPOINTING_MS = 300L' in DG_TXT and 'MAX_ENDPOINTING_MS = 2000L' in DG_TXT
      and 'coerceIn(MIN_ENDPOINTING_MS, MAX_ENDPOINTING_MS)' in SU)
check('sample_rate 16000 · FRAME 320(20ms)',
      'SAMPLE_RATE = 16000' in DG_TXT and 'const val FRAME = 320' in DG_TXT)
# Python 복제로 실제 URL 문자열 확인 (실측 때 Deepgram 이 받아 준 그대로)
sr = int(re.search(r'SAMPLE_RATE = (\d+)', DG_TXT).group(1))
model = re.search(r'const val MODEL = "([^"]+)"', DG_TXT).group(1)
_ep = lambda ms: max(300, min(2000, ms))
_py_url = ('wss://api.deepgram.com/v1/listen?model=%s&language=ko&encoding=linear16'
           '&sample_rate=%d&channels=1&interim_results=true&punctuate=true&smart_format=false'
           '&endpointing=%d&vad_events=true' % (model, sr, _ep(700)))
check('복제 URL — ko / 700ms (v250: 한국어 smart_format=false)', _py_url ==
      'wss://api.deepgram.com/v1/listen?model=nova-3&language=ko&encoding=linear16'
      '&sample_rate=16000&channels=1&interim_results=true&punctuate=true&smart_format=false'
      '&endpointing=700&vad_events=true', _py_url[:70] + '…')
check('endpointing clamp — 100→300 · 5000→2000 · 700→700',
      _ep(100) == 300 and _ep(5000) == 2000 and _ep(700) == 700)

# ======================================================================
# ③ DeepgramSpeech.kt — OkHttp WebSocket 연결 · Authorization · 실패 처리
# ======================================================================
print('\n[③ DeepgramSpeech.kt — OkHttp WebSocket · Authorization · onFailure/타임아웃]')
for imp in ['import okhttp3.OkHttpClient', 'import okhttp3.Request', 'import okhttp3.WebSocket',
            'import okhttp3.WebSocketListener', 'import okio.ByteString',
            'import okio.ByteString.Companion.toByteString']:
    check('import %s' % imp.split()[-1], imp in DG_TXT)
HC = re.search(r'private val httpClient: OkHttpClient by lazy \{(.*?)\n    \}', DG_TXT, re.S)
check('httpClient — connectTimeout 5초 · readTimeout 0(스트리밍) · writeTimeout 8초',
      HC is not None
      and 'connectTimeout(CONNECT_TIMEOUT_MS.toLong(), TimeUnit.MILLISECONDS)' in HC.group(1)
      and 'readTimeout(0, TimeUnit.MILLISECONDS)' in HC.group(1)
      and 'writeTimeout(WRITE_TIMEOUT_MS.toLong(), TimeUnit.MILLISECONDS)' in HC.group(1)
      and 'CONNECT_TIMEOUT_MS = 5000' in DG_TXT and 'WRITE_TIMEOUT_MS = 8000' in DG_TXT)
check('Authorization: Token <key> 헤더', '.header("Authorization", "Token ${s.apiKey}")' in DG_TXT)
check('httpClient.newWebSocket(request, StreamListener(s, dgLang))',
      'httpClient.newWebSocket(request, StreamListener(s, dgLang))' in DG_TXT)
SL = cls_src(DG_TXT, 'StreamListener')
check('StreamListener — WebSocketListener 상속', 'WebSocketListener()' in DG_TXT and SL != '')
for cb in ['override fun onOpen(webSocket: WebSocket, response: Response)',
           'override fun onMessage(webSocket: WebSocket, text: String)',
           'override fun onClosing(webSocket: WebSocket, code: Int, reason: String)',
           'override fun onClosed(webSocket: WebSocket, code: Int, reason: String)',
           'override fun onFailure(webSocket: WebSocket, t: Throwable, response: Response?)']:
    check('StreamListener %s' % cb.split('(')[0], cb in SL)
ONO = _brace_src(SL, 'override fun onOpen(')
check('onOpen — pending 오디오를 순서대로 flush 후 비운다',
      'for (chunk in s.pending)' in ONO and 'webSocket.send(chunk.toByteString())' in ONO
      and 's.pending.clear()' in ONO and 's.pendingBytes = 0' in ONO and 's.socketOpen = true' in ONO)
ONF = _brace_src(SL, 'override fun onFailure(')
check('onFailure — 401/403 은 deepgram-auth · 그 밖은 deepgram-ws',
      '"deepgram-auth"' in ONF and '"deepgram-ws"' in ONF
      and 'httpCode == 401 || httpCode == 403' in ONF)
check('onFailure — 이미 결과를 넘겼거나 우리가 닫은 뒤면 무시',
      'if (s.failed || s.delivered || s.closeRequested || s.endpointed || s.finalized) return' in ONF)
ONC = _brace_src(SL, 'override fun onClosed(')
check('onClosed — 우리가 닫지 않았는데 결과 없이 끊기면 failed (→ 구글 폴백)',
      's.socketClosed = true' in ONC and '!s.closeRequested && !s.cancelled && !s.delivered' in ONC
      and 's.failCode = "deepgram-ws"' in ONC and '"closed_$code"' in ONC)
ONM = _brace_src(SL, 'override fun onMessage(webSocket: WebSocket, text: String)')
check('onMessage — Results → handleResults · Error → fail · KeepAlive/평문 무시',
      '"Results" -> handleResults(s, dgLang, obj)' in ONM
      and '"Error" ->' in ONM and 's.fail("deepgram-ws", msg)' in ONM
      and 'if (!trimmed.startsWith("{")) return' in ONM)
RS = fun_src(DG_TXT, 'runSession')
check('핸드셰이크 타임아웃 — connect_timeout → failed',
      'connect_timeout' in RS and 'if (!s.socketOpen && System.currentTimeMillis() - connectStarted > CONNECT_TIMEOUT_MS)' in RS)
check('새 WebSocket 생성 실패도 deepgram-ws 오류로',
      'callback.onError("deepgram-ws", t.message ?: "ws_create")' in RS)
check('sendAudio 반환 false → send_failed',
      'if (!ws.send(bytes.toByteString())) s.fail("deepgram-ws", "send_failed")' in DG_TXT)

# ======================================================================
# ④ DeepgramSpeech.kt — Results 처리 · 중간/최종 · 태국어 정리
# ======================================================================
print('\n[④ DeepgramSpeech.kt — Results 파싱 · onPartial/onResult · speech_final/from_finalize]')
HR = fun_src(DG_TXT, 'handleResults')
check('channel.alternatives[0].transcript · is_final · speech_final · from_finalize',
      all(k in HR for k in ['optJSONObject("channel")', 'optJSONArray("alternatives")',
                            'optString("transcript"', 'optBoolean("is_final"',
                            'optBoolean("speech_final"', 'optBoolean("from_finalize"']))
check('최종(is_final) → finalSegments.add(raw) · interimRaw 비움',
      's.finalSegments.add(raw)' in HR and 's.interimRaw = ""' in HR)
check('speech_final → endpointed · from_finalize → finalized',
      'if (speechFinal) s.endpointed = true' in HR and 'if (fromFinalize) s.finalized = true' in HR)
check('중간 결과 → onPartial (cleanupTranscript 를 거친 미리보기)',
      's.callback.onPartial(p)' in HR and 'cleanupTranscript(dgLang, all)' in HR)
check('최종 조각 미리보기는 speech_final/from_finalize 가 아닐 때만',
      'if (!speechFinal && !fromFinalize && s.finalSegments.isNotEmpty())' in HR)
IF = _brace_src(DG_TXT, 'interface Callback')
check('Callback — onPartial · onResult · onNoSpeech · onError · onEnd',
      all(k in IF for k in ['fun onPartial(text: String)', 'fun onResult(text: String)',
                            'fun onNoSpeech()', 'fun onError(code: String, message: String)',
                            'fun onEnd()']))
check('결과를 넘기기 전 delivered=true · 최종은 cleanupTranscript(dgLang, raw)',
      's.delivered = true' in RS and 'cleanupTranscript(dgLang, raw)' in RS)
check('최종 텍스트 비면 onNoSpeech · 아니면 onResult → onEnd',
      'if (text.isBlank()) {\n            callback.onNoSpeech()\n        } else {\n            callback.onResult(text)\n        }\n        callback.onEnd()' in RS)
check('실패하면 onError → onEnd (MainActivity 가 listenWithRecognizer 로 폴백)',
      'callback.onError(s.failCode, s.failMessage)\n            callback.onEnd()' in RS)

# ── 실측 Deepgram 메시지 순서로 Python 복제 실행 ──
def _py_cleanup(lang, text):
    if lang != 'th':
        return text.strip()
    out = []
    for i, c in enumerate(text):
        if c in ' \u00A0' and 0 < i < len(text) - 1 and \
                0x0E00 <= ord(text[i - 1]) <= 0x0E7F and 0x0E00 <= ord(text[i + 1]) <= 0x0E7F:
            continue
        out.append(c)
    return ''.join(out).strip()


class _Sim:
    """handleResults 를 그대로 옮긴 파이썬 복제 (실측 순서 검증용)"""

    def __init__(self, lang):
        self.lang = lang
        self.final = []
        self.interim = ''
        self.endpointed = False
        self.finalized = False
        self.delivered = False
        self.cancelled = False
        self.failed = False
        self.partials = []

    def results(self, raw, is_final, speech_final=False, from_finalize=False):
        if self.delivered or self.cancelled or self.failed:
            return
        preview = None
        if is_final:
            if raw.strip():
                self.final.append(raw)
            self.interim = ''
            if speech_final:
                self.endpointed = True
            if from_finalize:
                self.finalized = True
            if not speech_final and not from_finalize and self.final:
                preview = _py_cleanup(self.lang, ' '.join(self.final))
        elif raw.strip():
            self.interim = raw
            all_ = raw if not self.final else ' '.join(self.final) + ' ' + raw
            preview = _py_cleanup(self.lang, all_)
        if preview:
            self.partials.append(preview)

    def text(self):
        raw = ' '.join(self.final) if self.final else self.interim
        return _py_cleanup(self.lang, raw)


print('\n[⑤ 런타임 복제 — 실측 Deepgram 메시지 순서 (2026-12-18 JFK 표본 실측)]')
sim = _Sim('en')
for raw, fin, sf in [('And so', False, False), ('And so my fellow', False, False),
                     ('And so my fellow Americans,', False, False),
                     ('And so my fellow Americans,', False, False),
                     ('And so my fellow Americans, ask not', False, False),
                     ('And so my fellow Americans, ask not', False, False),
                     ('And so my fellow Americans,', True, False),
                     ('ask not', False, False), ('ask not what your', False, False),
                     ('ask not what your country can do', False, False),
                     ('ask not what your country can do for you', True, False),
                     ('Ask what', False, False)]:
    sim.results(raw, fin, speech_final=sf)
_before_sf = len(sim.partials)
sim.results('Ask what you', True, speech_final=True)
check('중간 결과 — 말하는 동안 미리보기가 나온다 (첫 미리보기 "And so")',
      sim.partials and sim.partials[0] == 'And so', sim.partials[0] if sim.partials else '')
check('최종 조각 뒤 중간 결과는 앞 조각 + 이번 조각으로 이어진다',
      any(p == 'And so my fellow Americans, ask not' for p in sim.partials))
check('speech_final=false 최종 조각은 srPartial 으로도 미리 보인다',
      'And so my fellow Americans,' in sim.partials)
check('speech_final=true 최종 조각은 미리보기로 내보내지 않는다 (srFinal 이 맡는다)',
      len(sim.partials) == _before_sf
      and sim.partials[-1] == 'And so my fellow Americans, ask not what your country can do for you Ask what',
      sim.partials[-1])
check('최종 텍스트 = 최종 조각들을 공백으로 이어 붙인 것', sim.text() ==
      'And so my fellow Americans, ask not what your country can do for you Ask what you',
      sim.text())
check('speech_final → endpointed=True', sim.endpointed is True)
# Finalize 응답(from_finalize) 경로 — 3초에서 멈췄을 때 실측 순서 그대로
sim2 = _Sim('en')
sim2.results('And so', False)
sim2.results('And so my fellow Americans,', True, speech_final=True, from_finalize=True)
check('Finalize 응답(from_finalize=true) — finalized · endpointed · 텍스트 완성',
      sim2.finalized and sim2.endpointed
      and sim2.text() == 'And so my fellow Americans,' and len(sim2.partials) == 1,
      sim2.text())
# 태국어 — 조각을 공백으로 이어 붙인 뒤 cleanupTranscript 가 태국 글자 사이 공백을 지운다
sim3 = _Sim('th')
sim3.results('สวัสดีครับไป', False)
sim3.results('สวัส ดี ครับ', True, speech_final=False)
sim3.results('ไป สนามบิน', True, speech_final=True)
check('태국어 — 조각 사이 공백도 cleanupTranscript 가 지운다',
      sim3.text() == 'สวัสดีครับไปสนามบิน', sim3.text())
check('태국어 — 중간 미리보기도 음절 공백이 붙는다', sim3.partials[0] == 'สวัสดีครับไป',
      sim3.partials[0])

# ======================================================================
# ⑥ 읽는 즉시 전송 · 오디오 라우팅·VAD 규칙 유지 · stop/cancel/Finalize
# ======================================================================
print('\n[⑥ DeepgramSpeech.kt — 읽는 즉시 전송 · VAD 규칙 · stop/Finalize/CloseStream]')
_i_send = RS.find('sendAudio(s, pcm16Bytes(copy, n))')
_i_vad = RS.find('val db = frameDb(copy)')
_i_read = RS.find('rec.read(shorts, 0, FRAME)')
check('AudioRecord 로 읽은 20ms PCM 을 곧바로 sendAudio 로 보낸다 (VAD 계산보다 먼저)',
      0 < _i_read < _i_send < _i_vad,
      'read=%d send=%d vad=%d' % (_i_read, _i_send, _i_vad))
PB = fun_src(DG_TXT, 'pcm16Bytes')
check('pcm16Bytes — linear16 little-endian (n * 2 바이트)',
      'ByteArray(n * 2)' in PB and 'out[i * 2] = (v and 0xFF).toByte()' in PB
      and 'out[i * 2 + 1] = ((v shr 8) and 0xFF).toByte()' in PB)


def _py_pcm16(shorts):
    out = bytearray()
    for v in shorts:
        v &= 0xFFFF
        out.append(v & 0xFF)
        out.append((v >> 8) & 0xFF)
    return bytes(out)


check('복제 pcm16Bytes — [1, -1, 258] → 01 00 FF FF 02 01',
      _py_pcm16([1, -1, 258]) == bytes([1, 0, 255, 255, 2, 1]))
check('20ms 프레임 = 320 샘플 = 640바이트 → sendAudio 가 바로 바이너리 프레임 전송',
      'FRAME = 320' in DG_TXT and 'ws.send(bytes.toByteString())' in DG_TXT)
SA = fun_src(DG_TXT, 'sendAudio')
check('sendAudio — 아직 연결 전이면 pending 에 순서대로 모은다 (최대 5초)',
      'if (s.socketOpen && ws != null && s.pending.isEmpty())' in SA
      and 's.pending.add(bytes)' in SA and 'MAX_PENDING_BYTES' in SA
      and 'MAX_PENDING_BYTES = SAMPLE_RATE * 2 * 5' in DG_TXT)
check('오디오 소스 — VOICE_RECOGNITION · 이어폰일 때만 VOICE_COMMUNICATION',
      'if (WhisperSpeech.bluetoothMic) MediaRecorder.AudioSource.VOICE_COMMUNICATION' in DG_TXT
      and 'MediaRecorder.AudioSource.VOICE_RECOGNITION' in DG_TXT)
check('이어폰 규칙 유지 — BT_GAIN 2.8배(v232) · BT_VAD_SCALE · preferBluetoothInput · waitForBluetoothLink',
      'BT_GAIN = 2.8f' in DG_TXT and 'BT_VAD_SCALE = 0.65f' in DG_TXT
      and 'preferBluetoothInput(rec)' in DG_TXT and 'waitForBluetoothLink(s)' in DG_TXT
      and 'applyBluetoothGain(copy)' in DG_TXT)
check('음량·포커스·통화모드·SpeechRecognizer 없음',
      all(k not in DG_TXT for k in ['setStreamVolume', 'requestAudioFocus', 'MODE_IN_COMMUNICATION',
                                    'SpeechRecognizer', 'import android.speech',
                                    'adjustStreamVolume', 'setSpeakerphoneOn']))
check('VAD 규칙 유지 — 기본 0.7초 · 최대 35초 · 무음 8초 · 최소 180ms · VOICED_DB -44',
      'DEFAULT_SILENCE_MS = 700' in DG_TXT and 'DEFAULT_MAX_MS = 35_000L' in DG_TXT
      and 'NO_SPEECH_MAX_MS = 8_000L' in DG_TXT and 'MIN_VOICED_MS = 180' in DG_TXT
      and 'VOICED_DB = -44.0' in DG_TXT and 'NOISE_MARGIN_DB = 10.0' in DG_TXT
      and 'PEAK_MARGIN_DB = 16.0' in DG_TXT and 'VOICED_RUN_FRAMES = 3' in DG_TXT)
check('말 없음·약한 소리 규칙 유지 (v232: Deepgram 이 텍스트를 돌려줬으면 speechOk=false 여도 살린다 → onNoSpeech)',
      'val speechOk = (speechFound && voicedMs >= MIN_VOICED_MS && peakDb >= noiseDb + peakMarginDb) || dgHeard' in RS
      and 'var dgHeard = false' in RS
      and 'callback.onNoSpeech()' in RS)
check('무음 종료·최대 35초·무음 8초 종료 조건 유지',
      'if (speechFound && elapsedMs - lastVoicedMs >= s.silenceMs) break' in RS
      and 'if (elapsedMs >= s.maxMs) break' in RS
      and 'if (!speechFound && elapsedMs >= NO_SPEECH_MAX_MS) break' in RS)
check('서버 speech_final/finalized 가 오면 오디오 루프가 먼저 끊는다',
      'if (s.failed || s.endpointed || s.finalized) break' in RS)
check('stop() · cancel() · isRunning',
      'fun stop()' in DG_TXT and 's.stopRequested = true' in DG_TXT
      and 'fun cancel()' in DG_TXT and 's.ws?.cancel()' in DG_TXT
      and 'w.join(150)' in DG_TXT and 'releaseRecorder()' in DG_TXT
      and 'val isRunning' in DG_TXT)
RF = fun_src(DG_TXT, 'requestFinalize')
check('Finalize — {"type":"Finalize"} 를 보낸다', '{\\"type\\":\\"Finalize\\"}' in RF)
check('Finalize 응답 대기 상한 FINALIZE_WAIT_MS = 1200ms',
      'FINALIZE_WAIT_MS = 1200' in DG_TXT and 's.finalized || s.endpointed || s.socketClosed || s.failed || s.cancelled' in RS)
CW = fun_src(DG_TXT, 'closeWebSocket')
check('CloseStream — {"type":"CloseStream"} 뒤 close(1000, "done") · abort 면 cancel()',
      '{\\"type\\":\\"CloseStream\\"}' in CW and 'ws.close(1000, "done")' in CW
      and 'ws.cancel()' in CW)
check('말이 끝났는데 speech_final 이 안 왔으면 Finalize 를 요청한다',
      'if (!s.endpointed) {\n            requestFinalize(s)' in RS)

# ======================================================================
# ⑦ MainActivity.kt — srPartial/onPartial · srFinal · 폴백 · 생명주기
# ======================================================================
print('\n[⑦ MainActivity.kt — onPartial→srPartial · ttsEchoCheck · 구글 폴백]')
SD = fun_src(KT_TXT, 'startDeepgram')
check('startDeepgram — DeepgramSpeech.Callback 에 onPartial 구현',
      'override fun onPartial(text: String)' in SD)
OP = _brace_src(SD, 'override fun onPartial(text: String)')
check('onPartial — gen 확인 · 빈 글자 무시 · ttsEchoCheck · emit("srPartial", "text" to text)',
      'if (gen != srGeneration) return' in OP and 'if (text.isBlank()) return' in OP
      and 'if (ttsEchoCheck(text)) return' in OP and 'emit("srPartial", "text" to text)' in OP)
check('onResult — ttsEchoCheck 로 에코 버리고 srFinal',
      'if (ttsEchoCheck(text))' in SD and 'emit("srFinal", "text" to text)' in SD)
check('onNoSpeech — srNoSpeech + srError no-speech 유지',
      'emit("srNoSpeech", "code" to "no-speech")' in SD
      and 'emit("srError", "code" to "no-speech")' in SD)
check('onError — fellBack=true → listenWithRecognizer 폴백 유지',
      'fellBack = true' in SD
      and 'listenWithRecognizer(gen, srLangTag, srContinuing, srWantInterim)' in SD)
check('onEnd — 폴백·에코 세션은 srEnd 를 또 보내지 않고 나머지는 releaseBluetoothMic + srFinish',
      'if (fellBack || echoDropped) return' in SD and 'releaseBluetoothMic()' in SD and 'srFinish()' in SD)
SLN = fun_src(KT_TXT, 'startListenNow')
_i_dg = SLN.find('startDeepgram(gen, langTag)')
_i_wh = SLN.find('if (whisperFirstOn())')
_i_lr = SLN.find('listenWithRecognizer(gen, langTag')
check('startListenNow — Deepgram(설정·키·인터넷) 우선 순서 유지',
      'if (deepgramFirstOn() && activeDeepgramKey().isNotBlank() && isNetworkAvailable())' in SLN
      and 0 < _i_dg < _i_wh and _i_dg < _i_lr
      and re.search(r'startDeepgram\(gen, langTag\)\s*\n\s*return', SLN) is not None)
check('stopListening — ds.stop() · cancelListening/finishPartialNow/startTtsSession/onPause/onDestroy — cancel()',
      'ds.stop()' in fun_src(KT_TXT, 'stopListening')
      and 'deepgramSpeech?.cancel()' in fun_src(KT_TXT, 'cancelListening')
      and 'deepgramSpeech?.cancel()' in fun_src(KT_TXT, 'finishPartialNow')
      and 'deepgramSpeech?.cancel()' in fun_src(KT_TXT, 'startTtsSession')
      and 'deepgramSpeech?.cancel()' in _brace_src(KT_TXT, 'override fun onPause()')
      and 'deepgramSpeech?.cancel()' in _brace_src(KT_TXT, 'override fun onDestroy()'))
check('activeDeepgramKey — 사용자 키 → BuildConfig 순서 유지',
      'aiPrefs.getString(KEY_DEEPGRAM_KEY' in fun_src(KT_TXT, 'activeDeepgramKey')
      and 'BuildConfig.DEEPGRAM_API_KEY' in fun_src(KT_TXT, 'activeDeepgramKey'))

# ======================================================================
# ⑧ index.html — srPartial 계약 · 버전 1.0.4 · v204 공지 7개 국어 · assets 동일
# ======================================================================
print('\n[⑧ index.html — srPartial 화면 계약 · 버전 1.0.4 · v204 공지 · assets 동일]')
check('페이지 srPartial → onresult(isFinal=false) · srFinal → onresult(isFinal=true)',
      "on('srPartial', function(d){ var s = live(); if(s && s.onresult) s.onresult(result(false, d.text)); });" in html
      and "on('srFinal', function(d){ var s = live(); if(s && s.onresult) s.onresult(result(true, d.text)); });" in html)
check('페이지 srEnd — _live=false (최종 뒤 늦게 온 srPartial 무시)',
      "on('srEnd', function(){\n      var s = live();\n      if(!s) return;\n      s._live = false;" in html)
check('v201 Deepgram 설정 토글 유지 (deepgramFirstBtn · Native.setDeepgramFirst · isDeepgramFirst · hasDeepgramKey)',
      'id="deepgramFirstBtn"' in html and 'Native.setDeepgramFirst = function(on)' in html
      and 'Native.isDeepgramFirst = function()' in html and 'Native.hasDeepgramKey = function()' in html)
check('푸터 1.0.4 · 1.0.3 잔존 없음',
      '<div class="footver">June bee Version 1.0.4</div>' in html
      and 'June bee Version 1.0.3' not in html)
check('여행비서 버전 표기 1.0.4',
      re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.4<', html) is not None)
check('appVersion 7개 국어 = 1.0.4 (10곳)',
      html.count('June bee Version 1.0.4') >= 9, '%d회' % html.count('June bee Version 1.0.4'))
check('공지: v204 카드 7개 국어', html.count('✨ June bee v204') == 7
      and all(('✨ June bee v204 %s' % w) in html for w in WORDS),
      '%d개' % html.count('✨ June bee v204'))
_v204cards = re.findall(r'✨ June bee v204 [^<]{1,20}</b><span class="ntx">(.*?)</span>', html)
check('v204 공지 7장 모두 — 실시간 · WebSocket · Deepgram Nova-3 · 폴백 안내',
      len(_v204cards) == 7 and all('WebSocket' in c and 'Deepgram Nova-3' in c for c in _v204cards),
      '%d장' % len(_v204cards))
check('v204 공지가 v202 공지보다 맨 위에 있다 (한국어)',
      html.find('✨ June bee v204 업데이트') < html.find('✨ June bee v202 업데이트'))
check('이전 공지 카드(v201·v202·v203 아님) 유지', '✨ June bee v201 업데이트' in html
      and '✨ June bee v202 업데이트' in html)
if os.path.exists(ASSETS):
    check('assets/index.html 과 바이트 동일', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('assets/index.html 과 바이트 동일', False, '없음')

blocks = re.findall(r'<script>(.*?)</script>', html, re.S)
ok_js = True
for b in blocks:
    try:
        esprima.parseScript(b)
    except Exception as e:                          # noqa: BLE001
        ok_js = False
        print('     esprima:', str(e)[:160])
check('esprima — 모든 <script>', ok_js, '스크립트 %d블록' % len(blocks))

print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('v204 모든 검사 통과 ✅')
