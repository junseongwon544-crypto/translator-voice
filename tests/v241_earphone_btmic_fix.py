# -*- coding: utf-8 -*-
"""v241 검사 — 🎧 이어폰 마이크로 듣기(테스트) 수리 — 켜도 글자가 하나도 안 뜨던 문제

  원인 ① v237 통화 감시가 우리가 SCO 링크를 열려고 직접 건 MODE_IN_COMMUNICATION 을 통화로 오인
         → 500ms 만에 pauseEarphoneForCall → 이어폰 듣기가 곧바로 멈추는 무한 루프 (isCallActiveNow)
  원인 ② 블루투스 이어폰 마이크(SCO) 입력에 NoiseSuppressor/AEC 를 걸어 녹음이 통째로 무음
  원인 ③ SCO 입력에 소프트웨어 0-무음 게이트(-42dB)와 1.8배 증폭 → 작은 SCO 소리가 0 PCM 으로 잘림
  원인 ④ useBluetoothInput 이 hasBluetoothInputDevice() 만으로 SCO 라고 판단 → 라우팅 실패 때 무음 입력 고정
  원인 ⑤ setEarphoneMode(true) 가 옵션 변경 때마다 듣던 SCO 라우팅을 해제 · SCO/BLE 장치 선택 순서
  방어: 3초 동안 SCO 입력이 완전 무음이면 → 폰 본체 마이크로 같은 세션에서 자동 전환 + 화면 토스트(v241ScoFallback, 코드 S2)
        · 2분 동안 SCO 재시도 보류(scoBlockedUntil) · 다시 켜면(SET BT MIC on) 즉시 재시도 · OFF 는 v235 그대로 폰 마이크

  python3 tests/v241_earphone_btmic_fix.py [index.html 경로]
"""
import os
import re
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
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
MAIN_KT = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()
DG_KT = open(os.path.join(JAVA, 'DeepgramSpeech.kt'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
NONKO = ['en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-96s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-96s %s' % (name, detail))


def kt_fun(src, name):
    needle = 'private fun ' + name + '('
    i = src.find(needle)
    if i < 0:
        return ''
    j = src.find('{', i)
    if j < 0:
        return ''
    depth, k, in_str, in_line, in_blk = 0, j, None, False, False
    while k < len(src):
        c = src[k]
        n = src[k + 1] if k + 1 < len(src) else ''
        if in_line:
            if c == '\n':
                in_line = False
            k += 1
            continue
        if in_blk:
            if c == '*' and n == '/':
                in_blk = False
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
            in_blk = True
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


print('v241 이어폰 마이크 검사 —', path)

# ======================================================================
print('\n[① MainActivity — 통화 감시 오인 · SCO 라우팅 · 자동 폴백]')
# ======================================================================
ic = kt_fun(MAIN_KT, 'isCallActiveNow')
check('isCallActiveNow — 우리가 연 SCO 통신 모드는 통화가 아니다: ownSco = btSessionActive && isBluetoothCommOpen(am) · v247 ownScoKept(통신 장치 null 기기에서도 유지 중 SCO) · MODE_IN_CALL/RINGTONE 은 통화 · MODE_IN_COMMUNICATION 은 !ownScoKept 일 때만 통화',
      'val ownSco = btSessionActive && am != null && isBluetoothCommOpen(am)' in ic
      and 'val ownScoKept = ownSco || (btSessionActive && WhisperSpeech.bluetoothMic && earScoKeep())' in ic
      and 'if (mode == AudioManager.MODE_IN_CALL || mode == AudioManager.MODE_RINGTONE) return true' in ic
      and 'if (mode == AudioManager.MODE_IN_COMMUNICATION && !ownScoKept && !ownStaleNoBt) return true' in ic
      and 'val ownStaleNoBt = btSessionActive && !bluetoothEnabled()' in ic
      and 'v241' in ic)
acq = kt_fun(MAIN_KT, 'acquireBluetoothMic')
gate = acq.find('if (earphoneMode && earphoneBtMicTest) {')
check('acquireBluetoothMic — scoBlockedUntil 필드 · scoBlockedNow() 면 SCO 건너뛰고 폰 마이크(return false) · 다시 켜면 즉시 재시도',
      '@Volatile private var scoBlockedUntil = 0L' in MAIN_KT
      and 'private fun scoBlockedNow(): Boolean = scoBlockedUntil > SystemClock.uptimeMillis()' in MAIN_KT
      and gate >= 0 and acq.find('if (scoBlockedNow()) {') > gate
      and acq.find('if (scoBlockedNow()) {') < acq.find('am.setCommunicationDevice(dev)')
      and 'if (on) {\n                    scoBlockedUntil = 0L' in MAIN_KT)
check('acquireBluetoothMic — SCO 장치를 먼저, 그다음 BLE_HEADSET (LE Audio 오선택 방지)',
      "val commDevs = am.availableCommunicationDevices" in acq
      and "commDevs.firstOrNull { it.type == AudioDeviceInfo.TYPE_BLUETOOTH_SCO }" in acq
      and "?: commDevs.firstOrNull { it.type == AudioDeviceInfo.TYPE_BLE_HEADSET }" in acq
      and acq.find('TYPE_BLUETOOTH_SCO }') < acq.find('TYPE_BLE_HEADSET }'))
check('acquireBluetoothMic — setCommunicationDevice 실패(ok=false)면 btSessionActive 를 켠 채 두지 않고 MODE_NORMAL 복구 · 코드 S1 로그 · 폰 마이크로',
      'val ok = am.setCommunicationDevice(dev)' in acq
      and 'btSessionActive = ok' in acq and 'WhisperSpeech.bluetoothMic = ok' in acq
      and 'btColdStart = ok' in acq and 'deepgramSpeech?.setEarphoneBtMic(ok)' in acq
      and 'if (!ok) {' in acq and 'am.mode = AudioManager.MODE_NORMAL' in acq and '코드 S1' in acq)
check('acquireBluetoothMic — v235 기본(토글 OFF)은 그대로 폰 본체 마이크: releaseBluetoothMic(force = true) 후 false',
      acq.rfind('releaseBluetoothMic(force = true)') > gate and acq.rfind('return false') > gate)
check('setEarphoneMode(on) — 🎧 이어폰 마이크로 듣기(테스트)가 켜져 있으면 SCO 라우팅을 해제하지 않는다 (if (!earphoneBtMicTest) releaseBluetoothMic(force = true))',
      'if (on) ui.post { try { if (!earphoneBtMicTest) releaseBluetoothMic(force = true) } catch (t: Throwable) { } }' in MAIN_KT)
sd = MAIN_KT[MAIN_KT.find('private fun startDeepgram(gen: Int, langTag: String)'):]
sd = sd[:sd.find('private fun listenWithRecognizer(')]
check('startDeepgram Callback — override fun onScoSilent(): scoBlockedUntil = now + SCO_FALLBACK_MS · releaseBluetoothMic(force = true) · emit("scoFallback", "code" to "S2")',
      'override fun onScoSilent() {' in sd
      and 'scoBlockedUntil = SystemClock.uptimeMillis() + SCO_FALLBACK_MS' in sd
      and 'releaseBluetoothMic(force = true)' in sd
      and 'emit("scoFallback", "code" to "S2")' in sd
      and 'const val SCO_FALLBACK_MS = 120_000L' in MAIN_KT)
check('v239 브리지 유지 — earphoneBtMicTest 기본 false · setEarphoneBtMic(on) → deepgramSpeech?.setEarphoneBtMicTest(on) · 끄면 releaseBluetoothMic(force = true)',
      '@Volatile private var earphoneBtMicTest = false' in MAIN_KT
      and 'fun setEarphoneBtMic(on: Boolean): Boolean {' in MAIN_KT
      and 'earphoneBtMicTest = on' in MAIN_KT and 'deepgramSpeech?.setEarphoneBtMicTest(on)' in MAIN_KT
      and 'if (!on) {\n                    /* v250 🎧 껐을 때' in MAIN_KT and 'ui.post { try { releaseBluetoothMic(force = true) } catch (t: Throwable) { } }' in MAIN_KT
      and 'ds.setEarphoneBtMicTest(earphoneBtMicTest)' in MAIN_KT)

# ======================================================================
print('\n[② DeepgramSpeech — SCO 입력 판정 · 효과음 제거 · 게이트/증폭 · 3초 무음 자동 전환]')
# ======================================================================
cb = DG_KT[DG_KT.find('interface Callback {'):]
cb = cb[:cb.find('\n    }')]
check('Callback — fun onScoSilent() {} 기본 구현 (기존 구현체도 컴파일된다) · onAmbient 유지',
      'fun onScoSilent() {}' in cb and 'fun onAmbient(db: Double) {}' in cb)
ub = kt_fun(DG_KT, 'useBluetoothInput')
check('useBluetoothInput — s.earphone && earBtMicTestOn 아닐 때 false · 실제 통신 장치(am.communicationDevice)가 SCO·BLE_HEADSET 일 때만 true (hasBluetoothInputDevice 만으로 판단하지 않음)',
      'if (!(s.earphone && earBtMicTestOn)) return false' in ub
      and 'val cur = am.communicationDevice' in ub
      and 'cur.type == AudioDeviceInfo.TYPE_BLUETOOTH_SCO' in ub and 'cur.type == AudioDeviceInfo.TYPE_BLE_HEADSET' in ub
      and 'hasBluetoothInputDevice()' not in ub
      and ub.count('return false') >= 2)
op = kt_fun(DG_KT, 'openRecord')
run = kt_fun(DG_KT, 'runSession')
check('openRecord(btInput, s) — AudioRecord 생성 도우미 · 실패 이유 lastRecordError(audio_record/record_not_initialized) · runSession 이 var rec: AudioRecord = openRecord(btInput, s) 로 씀 (v242: source 인자 추가)',
      'private fun openRecord(btInput: Boolean, s: Session, source: Int = 0): AudioRecord?' in DG_KT
      and 'btInput || s.earphone || s.noiseGate -> MediaRecorder.AudioSource.VOICE_COMMUNICATION' in op
      and 'source > 0 -> source' in op
      and 'var rec: AudioRecord = openRecord(btInput, s)' in run
      and 'record_not_initialized' in op and 'lastRecordError' in DG_KT)
check('NoiseSuppressor/AEC — 블루투스 이어폰 마이크(SCO) 입력에는 걸지 않는다: if ((s.earphone || s.noiseGate) && !btInput) enableAudioEffects(rec, s)',
      'if ((s.earphone || s.noiseGate) && !btInput) enableAudioEffects(rec, s)' in run
      and 'enableAudioEffects(rec, s)' in DG_KT and 'private fun enableAudioEffects(rec: AudioRecord, s: Session)' in DG_KT)
check('게이트·증폭 — v256: btInput(SCO = 주머니 모드)이면 고정 증폭 최소 2.4배(SCO_FIXED_GAIN 1.0 → SCO_GAIN_MIN) · 게이트 ON · 문턱 -26dB: earGainCfg = if (scoPocket) maxOf(SCO_FIXED_GAIN, SCO_GAIN_MIN) else earGain · earGateCfg = if (scoPocket) true else earGateOn · SCO_GAIN_MIN 2.4f',
      'val scoPocket = btInput' in DG_KT
      and 'val earGainCfg = if (scoPocket) maxOf(SCO_FIXED_GAIN, SCO_GAIN_MIN) else earGain' in DG_KT
      and 'val earGateCfg = if (scoPocket) true else earGateOn' in DG_KT
      and 'val earFloorCfg = if (scoPocket) SCO_FIXED_FLOOR_DB else earFloorDb' in DG_KT
      and 'private const val SCO_GAIN_MIN = 2.4f' in DG_KT
      and 'val softGateOn = if (s.earphone) earGateCfg else NOISE_GATE_ENABLED' in DG_KT
      and 'if (s.earphone) applyBluetoothGain(copy, earGainCfg)' in DG_KT)
check('3초 무음 감시 — BT_SILENCE_CHECK_MS 3_000 · scoHeard(db > SCO_HEARD_DB) · v242 벽시계(scoWallClockTick · wall >= BT_SILENCE_CHECK_MS) 에서 callback.onScoSilent()',
      'private const val BT_SILENCE_CHECK_MS = 3_000L' in DG_KT
      and 'var scoHeard = false' in DG_KT and 'var scoChecked = !btInput' in DG_KT
      and ('if (btInput && db > SCO_HEARD_DB) scoHeard = true' in DG_KT or 'if (btInput && scoHeardNow) scoHeard = true' in DG_KT)   # v243: 소음 바닥보다 큰 말소리 기준
      and 'scoWallClockTick()' in DG_KT
      and 'if (wall >= BT_SILENCE_CHECK_MS) {' in DG_KT
      and 'callback.onScoSilent()' in DG_KT)
check('같은 세션에서 폰 마이크로 갈아끼움 — openRecord(false, s) → rec.stop() · closeRecorder(rec) · rec = phoneRec · record = phoneRec · startRecording · forceRaw = true (게이트 건너뛰고 실제 PCM)',
      'val phoneRec = openRecord(false, s)' in DG_KT
      and 'rec = phoneRec' in DG_KT and 'record = phoneRec' in DG_KT
      and 'phoneRec.startRecording()' in DG_KT and 'forceRaw = true' in DG_KT
      and '} else if (forceRaw) {' in DG_KT)
check('SCO 링크 대기 — BT_LINK_WAIT_MS 600L · 통신 장치가 SCO·BLE_HEADSET 종류인지 확인 · preferBluetoothInput 도 SCO 를 먼저 고른다',
      'private const val BT_LINK_WAIT_MS = 600L' in DG_KT
      and DG_KT.count('cur.type == AudioDeviceInfo.TYPE_BLUETOOTH_SCO') >= 2
      and 'ins.firstOrNull { d -> d.type == AudioDeviceInfo.TYPE_BLUETOOTH_SCO }' in DG_KT)
check('v239·v232 불변식 유지 — earBtMicTestOn 기본 false · setEarphoneBtMicTest · EAR_GAIN_DEFAULT 1.8f · NOISE_GATE_ENABLED true · onAmbient 평균',
      '@Volatile private var earBtMicTestOn = false' in DG_KT and 'fun setEarphoneBtMicTest(on: Boolean) {' in DG_KT
      and 'private const val EAR_GAIN_DEFAULT = 1.8f' in DG_KT and 'private const val NOISE_GATE_ENABLED = true' in DG_KT
      and 'try { callback.onAmbient(ambientDb) } catch (t: Throwable) { }' in DG_KT)

# ======================================================================
print('\n[③ index.html — scoFallback 토스트 · i18n 7개 국어 · 문법]')
# ======================================================================
check('v241WireScoFallback — window.__jbOn("scoFallback", …) 핸들러 등록 → v215Toast(v215T("v241ScoFallback")) · android:scoFallback 이벤트 폴백',
      "window.__jbOn('scoFallback', onSco)" in html and "v215Toast(v215T('v241ScoFallback'))" in html
      and 'android:scoFallback' in html)
I18N = html[html.find('  var V215_I18N = {'):]
I18N = I18N[:I18N.find('\n  };')]
m = re.search(r'\n    v241ScoFallback:\{([^\n]*)\},?[ \t]*(?=\n)', I18N)
bad = []
if not m:
    bad.append('missing')
else:
    for lg in LANGS:
        mm = re.search(r"(?:^|[,{ ])%s:'((?:[^'\\]|\\.)*)'" % lg, m.group(1))
        if not mm or not mm.group(1).strip():
            bad.append(lg)
        elif lg != 'ko' and HANGUL.search(mm.group(1)):
            bad.append(lg + ':hangul')
check('v241ScoFallback i18n 7개 국어 (비한국어 한글 0)', not bad, str(bad))
check('v235 기본 동작 유지 — 토글 OFF(jb239_ear_btmic_v1="0")면 v239SyncNativeBtMic(false) → AND.setEarphoneBtMic(false) · 이어폰 모드 버튼/토글 그대로',
      'function v239BtMicOn()' in html and "v221LsGet(V239_LS_EAR_BTMIC) === '1'" in html
      and 'AND.setEarphoneBtMic(on)' in html
      and "on('v256MicPhone', 'click', v256OnMicPhone)" in html and "on('v256MicPocket', 'click', v256OnMicPocket)" in html)

blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js, err = False, 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 모든 <script>', ok_js, err or ('%d블록' % len(blocks_js)))
check('assets/index.html 과 바이트 동일', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

print('\n결과: %d개 검사 중 %d개 실패' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('ALL PASS')
