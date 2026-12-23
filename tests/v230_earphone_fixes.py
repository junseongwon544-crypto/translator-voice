# -*- coding: utf-8 -*-
"""v230 검사 — 🎧 이어폰 모드 6대 버그 수정

  ① 절단 (DeepgramSpeech.kt + index.html)
     - 300ms(15프레임) 프리롤 링버퍼: 게이트가 열리는 순간 직전 300ms 를 먼저 전송
     - 게이트가 닫혀 있어도 무음(0) PCM 바이트 전송 (오디오 클럭 유지) · 600ms 행오버
     - 이어폰 모드 endpointing 최소 1,300ms · 기본 1,600ms · MAX 2,500ms (v233: 말 끝 대기 1.6초 상향)
     - v221EarListen 문장 마감 대기 260ms → 650ms → v232: 220ms
  ② 이어폰 마이크 (MainActivity.kt + DeepgramSpeech.kt + index.html)
     - isBluetoothHeadsetConnected() · v232 부터 acquireBluetoothMic 은 이어폰 모드에서 SCO 를 아예 켜지 않는다
       (항상 폰 본체 마이크 + 고음질 A2DP 스테레오 — 제보 "음질이 왔다갔다해 폰마이크로 해야지")
     - DeepgramSpeech: setEarphoneBtMic · useBluetoothInput — 이어폰 모드(s.earphone)면 false (폰 마이크)
     - TTS 전 releaseBluetoothMic(force=true) · v232 부터는 SCO 를 안 쓰므로 A2DP 대기 없이 바로 출력 (speak / speakStereo)
     - v221EarStart 에서 btOn 강제 OFF·setBluetoothPreferred(false) 제거, v221EarStop 의 (true) 제거
  ③ 화면 꺼짐 (MainActivity.kt + EarphoneForegroundService.kt + index.html)
     - onPause: 이어폰 모드면 __onAppPause 를 부르지 않고 webView.onResume()/resumeTimers()
     - EARPHONE_WATCHDOG_MS 1500ms · scheduleEarphoneWatchdog → window.jb230EarKick && window.jb230EarKick()
     - srFinish / TTS onDone·onError 뒤 워치독 예약 · beginListen 에서 취소
     - EarphoneForegroundService: PARTIAL_WAKE_LOCK 타임아웃 없이 서비스 종료까지 · FOREGROUND_SERVICE_TYPE_MICROPHONE
     - window.jb230EarKick = v230EarKick (v221EarOn && !v221EarListening && !speaking 이면 다음 듣기)
     - v157MuteSpeech / onAppPause 는 이어폰 모드에서 TTS 를 끊지 않는다
  ④ 🔔 턴 알림음
     - #v221EarSheet 에 🔔 턴 알림음 토글(기본 ON · localStorage jb230_ear_cue_v1) · 7개 국어 라벨
     - 내 언어(sl) 턴 → 낮은 1음(440Hz) · 상대 언어(tl) 턴 → 밝은 2음(660Hz→880Hz)
     - MainActivity playTurnCue / playEarCue · Native.playTurnCue 다리
     - v222EarSwapTurn · v221EarCommit(턴 변경) 에서 호출, 끄면 재생 안 함
  ⑤ 듀얼 스트림 승자 판정 보강
     - langMatchesScript 강하게 우선 + isWeakHallucination (confidence < 0.55 · 1~2글자/단어)
     - 한쪽이 저신뢰 환각 조각이면 다른 쪽 정상 문장 채택
  ⑥ 턴 언어 2개 스트림 유지
     - 루프 종료는 allDone() (한 스트림이 먼저 endpointed/실패해도 다른 스트림은 계속)
     - CONNECT_TIMEOUT_MS ≥ 4500ms (5000ms) — 불필요한 구글 1언어 폴백 방지
     - MainActivity startListening / setSilenceMs / startDeepgram / listenWithRecognizer / startWhisper:
       earphoneMode 면 silenceMs 최소 950ms (v232: EARPHONE_MIN_SILENCE_MS 950 · 이어폰 TTS 뒤 마이크 대기 250ms)
     - v221DetectLang 언어 쌍(ko↔en 등) 스크립트 판별 보강
  ⑦ versionCode 248 / versionName 1.0.135 · v230 공지 7개 국어 맨 위 · esprima · assets 일치

  python3 tests/v230_earphone_fixes.py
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
SRC = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
MANIFEST = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml')


def kt(name):
    p = os.path.join(SRC, name)
    return open(p, encoding='utf-8').read() if os.path.exists(p) else ''


MAIN_KT = kt('MainActivity.kt')
DG_KT = kt('DeepgramSpeech.kt')
EFG_KT = kt('EarphoneForegroundService.kt')
MANIFEST_TXT = open(MANIFEST, encoding='utf-8').read() if os.path.exists(MANIFEST) else ''

NONKO = ['en', 'ja', 'zh', 'th', 'vi', 'es']
LANGS = ['ko'] + NONKO
HANGUL = re.compile(r'[\uac00-\ud7af]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-96s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-96s %s' % (name, detail))


def cut(a, b, src):
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i)
    return src[i:j] if j >= 0 else src[i:]


def brace_src(src, header):
    i = src.find(header)
    if i < 0:
        return ''
    j = src.find('{', i)
    if j < 0:
        return ''
    depth, k, in_str = 0, j, None
    in_line = in_block = False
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


def func_src(src, name, kind='function '):
    return brace_src(src, kind + name + '(')


def nocomment(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    s = re.sub(r'(^|[^:])//[^\n]*', r'\1', s)
    return s


print('v230 검사 —', path)

# ======================================================================
print('\n[① 버전 · 파일 · 문법 · 공지]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 335', vc is not None and int(vc.group(1)) == 335, vc.group(1) if vc else '')
check('gradle versionName 1.0.135', vn is not None and vn.group(1) == '1.0.135', vn.group(1) if vn else '')
check('푸터 1.0.135', '<div class="footver">June bee Version 1.0.135</div>' in html)
check('여행비서 버전 표기 1.0.135', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.135<', html) is not None)
check('appVersion 7개 국어 = 1.0.135', re.search(r"appVersion:\{ko:'June bee Version 1\.0\.135'[^}]*es:'June bee Version 1\.0\.135'\}", html) is not None)
check('1.0.135 은 9군데 (푸터·여행비서·appVersion 7개)', html.count('1.0.135') == 9, str(html.count('1.0.135')))
check('v230 공지 카드 7개 국어', html.count('✨ June bee v230 ') == 7, str(html.count('✨ June bee v230 ')))
cards = re.findall(r'✨ June bee v230 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v230 공지 카드 7장 추출', len(cards) == 7, str(len(cards)))
badc = [c[:24] for idx, c in enumerate(cards) if idx > 0 and HANGUL.search(c)]
check('v230 공지 비한국어 6장 한국어 0건', len(cards) == 7 and not badc, str(badc[:3]))
check('v230 공지가 각 언어 맨 위 · 기존 v229 카드도 7개 국어 유지',
      html.count('✨ June bee v234 ') == 7
      and html.count('✨ June bee v229 ') == 7)
check('v230 공지 한국어 — 절단·이어폰 마이크·화면 꺼짐·턴 알림음·오인식 판정',
      len(cards) == 7 and all(k in cards[0] for k in ['이어폰 모드', '프리롤', '600ms', '1.45초', '이어폰 마이크', 'SCO',
                                                     'A2DP', '화면을 꺼도', '워치독', '턴 알림음', '딩', '딩동', '잘못 인식']),
      (cards[0][:80] if cards else ''))
check('v230 공지 비한국어 — earphone / pre-roll / A2DP / screen off / chime / script 문구', len(cards) == 7 and all(
    any(k in cards[i] for k in ks) for i, ks in [
        (1, ['Earphone Mode', 'pre-roll', 'A2DP', 'screen off', 'Turn chime', 'script']),
        (2, ['イヤホンモード', 'プリロール', 'A2DP', '画面をオフ', 'ターン通知音', 'スクリプト']),
        (3, ['耳机模式', '预录', 'A2DP', '关闭屏幕', '轮次提示音', '字码']),
        (4, ['โหมดหูฟัง', 'พรีโรล', 'A2DP', 'ปิดหน้าจอ', 'เสียงแจ้งรอบพูด', 'ตัวอักษร']),
        (5, ['Chế độ tai nghe', 'bộ đệm trước', 'A2DP', 'Tắt màn hình', 'Chuông báo lượt', 'hệ chữ']),
        (6, ['Modo auriculares', 'búfer previo', 'A2DP', 'pantalla apagada', 'Campanilla de turno', 'alfabeto'])]))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js = True
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        print('     esprima block %d:' % bi, str(e)[:160])
check('esprima — 모든 <script>', ok_js, '스크립트 %d블록' % len(blocks_js))
check('assets/index.html 과 바이트 동일', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# ======================================================================
print('\n[② 1번 버그 — 절단 (프리롤 300ms · 무음 PCM · 600ms 행오버 · endpointing 1.45초)]')
# ======================================================================
check('DeepgramSpeech.kt — 프리롤 300ms 상수 (PREROLL_FRAMES 15 · 20ms = 300ms · ArrayDeque 링버퍼)',
      'private const val PREROLL_FRAMES = 15' in DG_KT
      and 'private const val PREROLL_MS = PREROLL_FRAMES * 20' in DG_KT
      and 'import java.util.ArrayDeque' in DG_KT
      and 'val preRoll = ArrayDeque<ByteArray>()' in DG_KT)
check('DeepgramSpeech.kt — 게이트가 열리는 순간 링버퍼 직전 300ms 를 먼저 한 번에 전송 (while preRoll.isNotEmpty)',
      'while (preRoll.isNotEmpty())' in DG_KT and 'val chunk = preRoll.removeFirst()' in DG_KT
      and 'for (st in streams) sendAudio(s, st, chunk)' in DG_KT)
check('DeepgramSpeech.kt — v234 분리: 일반 자동 대화·수동 마이크는 노이즈 게이트 정상(NOISE_GATE_ENABLED=true · softGateOn=NOISE_GATE_ENABLED && !s.earphone) · 이어폰만 실제 PCM',
      'private const val NOISE_GATE_ENABLED = true' in DG_KT
      and 'val softGateOn = earGateCfg' in DG_KT
      and 'if (!softGateOn) {' in DG_KT
      and 'for (st in streams) sendAudio(s, st, bytes)' in DG_KT
      and 'val silence = ByteArray(bytes.size)' in DG_KT
      and 'for (st in streams) sendAudio(s, st, silence)' in DG_KT)
check('DeepgramSpeech.kt — 600ms 행오버 (GATE_HANGOVER_MS = 600L · gateHoldUntilMs · gateOpen = speechFound || loudNow || elapsedMs <= gateHoldUntilMs)',
      'private const val GATE_HANGOVER_MS = 600L' in DG_KT
      and 'var gateHoldUntilMs = -1L' in DG_KT
      and 'if (loudNow) gateHoldUntilMs = elapsedMs + GATE_HANGOVER_MS' in DG_KT
      and 'val gateOpen = speechFound || loudNow || elapsedMs <= gateHoldUntilMs' in DG_KT)
check('DeepgramSpeech.kt — v233 이어폰 endpointing 최소 1,300ms · 기본 1,600ms · MAX 2,500ms',
      'private const val EARPHONE_MIN_ENDPOINTING_MS = 1300L' in DG_KT
      and 'private const val EARPHONE_DEFAULT_ENDPOINTING_MS = 1600L' in DG_KT
      and 'private const val MAX_ENDPOINTING_MS = 2500L' in DG_KT
      and 'private const val MIN_ENDPOINTING_MS = 300L' in DG_KT
      and 'val endpointingMs = if (s.earphone) {' in DG_KT
      and 'earEndpointCfg.coerceIn(EAR_ENDPOINT_MIN_MS.toLong(), EAR_ENDPOINT_MAX_MS.toLong())' in DG_KT)
check('MainActivity.kt — v232 이어폰 모드 silenceMs 최소 950ms · 최대 2,500ms (EARPHONE_MIN_SILENCE_MS 950 · EARPHONE_MAX_SILENCE_MS 2500)',
      'const val EARPHONE_MIN_SILENCE_MS = 950L' in MAIN_KT
      and 'const val EARPHONE_MAX_SILENCE_MS = 2500L' in MAIN_KT
      and 'maxOf(EARPHONE_MIN_SILENCE_MS, whisperSilenceMs.toLong()).coerceIn(EARPHONE_MIN_SILENCE_MS, EARPHONE_MAX_SILENCE_MS).toInt()' in MAIN_KT)
listen_src = nocomment(func_src(html, 'v221EarListen'))
check('index.html v221EarListen — v232 문장 마감 대기 v221EarTimer 220ms (Deepgram endpointing 이 이미 침묵을 기다림)', '}, 220);' in listen_src and '}, 650);' not in listen_src)
check('index.html v221EarStart — setSilenceMs(700) 유지 (이어폰 최소 950ms 는 네이티브가 보장)',
      'AND.setSilenceMs(700)' in nocomment(func_src(html, 'v221EarStart')))

# ======================================================================
print('\n[③ 2번 버그 — 이어폰 마이크 (듣기 SCO ↔ 읽기 A2DP 자동 스위칭)]')
# ======================================================================
check('MainActivity.kt — isBluetoothHeadsetConnected() (블루투스 통신장치 + 입력장치 SCO/BLE_HEADSET 확인)',
      'private fun isBluetoothHeadsetConnected(): Boolean' in MAIN_KT
      and 'if (hasBluetoothCommDevice(am)) return true' in MAIN_KT
      and 'AudioManager.GET_DEVICES_INPUTS' in MAIN_KT
      and 'AudioDeviceInfo.TYPE_BLUETOOTH_SCO' in MAIN_KT
      and 'AudioDeviceInfo.TYPE_BLE_HEADSET' in MAIN_KT)
_acq230 = MAIN_KT.split('private fun acquireBluetoothMic(): Boolean {')[1]
_acq230_end = _acq230.find('private fun isBluetoothCommOpen')
_acq230 = _acq230[:_acq230_end if _acq230_end > 0 else 4000]
check('MainActivity.kt — v239 acquireBluetoothMic: 기본(토글 OFF)은 v235 그대로 폰 본체 마이크 (releaseBluetoothMic(force=true) 후 false) · SCO 는 earphoneMode && earphoneBtMicTest 가지에서만',
      'private fun acquireBluetoothMic(): Boolean {' in MAIN_KT
      and 'if (earphoneMode && earphoneBtMicTest) {' in _acq230
      and 'WhisperSpeech.bluetoothMic = false' in _acq230
      and 'releaseBluetoothMic(force = true)' in _acq230
      and 'return false' in _acq230)
check('MainActivity.kt — v239 acquireBluetoothMic: SCO 켜기(setEarphoneBtMic(true)/(ok))는 earphoneMode && earphoneBtMicTest 가지 안에만 · releaseBluetoothMic 은 false 만',
      'deepgramSpeech?.setEarphoneBtMic(false)' in MAIN_KT
      and _acq230.find('if (earphoneMode && earphoneBtMicTest) {') < _acq230.find('deepgramSpeech?.setEarphoneBtMic(true)')
      and _acq230.find('if (earphoneMode && earphoneBtMicTest) {') < _acq230.find('deepgramSpeech?.setEarphoneBtMic(ok)')
      and 'deepgramSpeech?.setEarphoneBtMic(false)' in MAIN_KT.split('private fun releaseBluetoothMic')[1][:600])
check('DeepgramSpeech.kt — v235 useBluetoothInput 은 어떤 모드든 false (폰 본체 마이크) · setEarphoneBtMic 은 남아 있다',
      'fun setEarphoneBtMic(on: Boolean)' in DG_KT
      and 'private fun hasBluetoothInputDevice(): Boolean' in DG_KT
      and 'private fun useBluetoothInput(s: Session): Boolean {' in DG_KT
      and DG_KT.split('private fun useBluetoothInput(s: Session): Boolean {')[1][:400].count('return false') >= 1)
check('DeepgramSpeech.kt — runSession: btInput 이면 SCO 대기 · VOICE_COMMUNICATION 소스 · preferBluetoothInput · applyBluetoothGain 적용',
      'val btInput = useBluetoothInput(s)' in DG_KT
      and 'if (btInput) waitForBluetoothLink(s)' in DG_KT
      and 'btInput || s.earphone || s.noiseGate -> MediaRecorder.AudioSource.VOICE_COMMUNICATION' in DG_KT
      and 'if (btInput) preferBluetoothInput(rec)' in DG_KT
      and 'val btTuned = btInput' in DG_KT)
check('MainActivity.kt — v232 이어폰 모드 TTS: SCO 대기 없이 바로 doSpeak/doSpeakStereo · setEarphoneMode 진입 시 남은 SCO 해제',
      'private fun onEarphoneA2dpReady' not in MAIN_KT
      and 'if (earphoneMode) {\n                    // v232 🎧 이어폰 모드 — SCO 를 쓰지 않으므로 A2DP 대기 없이 바로 고음질 스테레오로 읽는다\n                    doSpeak(text, langTag, id, duck)' in MAIN_KT
      and 'doSpeakStereo(text, langTag, id, lv, rv, stopAt)' in MAIN_KT
      and 'if (on) ui.post { try { if (!earphoneBtMicTest) releaseBluetoothMic(force = true) } catch (t: Throwable) { } }' in MAIN_KT
      and MAIN_KT.count('doSpeak(text, langTag, id, duck)') >= 2
      and MAIN_KT.count('doSpeakStereo(text, langTag, id, lv, rv, stopAt)') >= 2)
check('MainActivity.kt — doSpeak / doSpeakStereo 에서도 earphoneMode 면 releaseBluetoothMic(force = true) (v247: SCO 세션 유지 중에는 풀지 않는다 — !earScoKeep())',
      'if (earphoneMode && !earScoKeep()) releaseBluetoothMic(force = true)     // v230: 읽어 줄 때는 SCO 를 풀어 A2DP 스테레오로' in MAIN_KT
      and 'if (earphoneMode && !earScoKeep()) releaseBluetoothMic(force = true)     // v230: 스테레오 읽기도 SCO 를 풀어 A2DP 스테레오로' in MAIN_KT)
esrc = nocomment(func_src(html, 'v221EarStart'))
check('index.html v221EarStart — setBluetoothPreferred(false) · btOn 강제 OFF 제거 (이어폰 모드 자동 스위칭에 맡김)',
      'setBluetoothPreferred' not in esrc and 'btOn = false' not in esrc and "bt_pref_v1" not in esrc)
estop = nocomment(func_src(html, 'v221EarStop'))
check('index.html v221EarStop — setBluetoothPreferred(true) 제거 (사용자 설정 변경 안 함)',
      'setBluetoothPreferred' not in estop and 'btKeep(false)' in estop)
check('MainActivity.kt — onResume 에서 이어폰 모드면 releaseBluetoothMic(force=true) 를 건너뛴다 (듣기 중 SCO 유지)',
      'if (!earphoneMode) releaseBluetoothMic(force = true)' in MAIN_KT)
check('MainActivity.kt — beginListen: btColdStart && WhisperSpeech.bluetoothMic 이면 SCO 링크를 기다린 뒤 듣기 (기존 규칙 유지)',
      'if (!autoNoScoNow && btColdStart && WhisperSpeech.bluetoothMic) {' in MAIN_KT
      and 'waitForBluetoothCommLink(BT_SCO_WAIT_MS)' in MAIN_KT)

# ======================================================================
print('\n[④ 3번 버그 — 화면 꺼짐 (onPause 유지 · 워치독 · WakeLock · jb230EarKick)]')
# ======================================================================
pause = cut('override fun onPause() {', 'override fun onDestroy() {', MAIN_KT)
check('MainActivity.kt onPause — 이어폰 모드에서는 window.__onAppPause 를 부르지 않는다',
      'if (!earphoneMode) {' in pause and 'window.__onAppPause && window.__onAppPause()' in pause
      and pause.index('if (!earphoneMode) {') < pause.index('window.__onAppPause && window.__onAppPause()'))
check('MainActivity.kt onPause — 이어폰 모드면 webView.onResume() · webView.resumeTimers() 로 JS 타이머 유지 + 워치독 예약',
      'webView.onResume()' in pause and 'webView.resumeTimers()' in pause
      and 'scheduleEarphoneWatchdog("onPause")' in pause
      and pause.index('webView.resumeTimers()') > pause.index('if (!earphoneMode) {\n            try {')
      )
check('MainActivity.kt — EARPHONE_WATCHDOG_MS 1500ms · scheduleEarphoneWatchdog → window.jb230EarKick && window.jb230EarKick()',
      'const val EARPHONE_WATCHDOG_MS = 1500L' in MAIN_KT
      and 'private fun scheduleEarphoneWatchdog(reason: String)' in MAIN_KT
      and 'if (!earphoneMode || earphonePausedByCall) return' in MAIN_KT
      and 'earWatchdogSeq.incrementAndGet()' in MAIN_KT
      and 'if (srActive) return@postDelayed' in MAIN_KT
      and 'webView.evaluateJavascript("window.jb230EarKick && window.jb230EarKick()", null)' in MAIN_KT
      and '}, EARPHONE_WATCHDOG_MS)' in MAIN_KT)
check('MainActivity.kt — 워치독 예약: srFinish · TTS onDone/onError · 취소: beginListen / setEarphoneMode / onDestroy',
      'scheduleEarphoneWatchdog("srFinish")' in MAIN_KT
      and 'scheduleEarphoneWatchdog("ttsDone")' in MAIN_KT
      and 'scheduleEarphoneWatchdog("ttsError")' in MAIN_KT
      and 'cancelEarphoneWatchdog()          // v230: 새 듣기 요청이 들어왔으니 워치독을 끈다' in MAIN_KT
      and 'cancelEarphoneWatchdog()' in cut('fun setEarphoneMode(on: Boolean, optsJson: String)', 'fun setEarphoneLangs', MAIN_KT)
      and 'cancelEarphoneWatchdog()' in cut('override fun onDestroy()', 'fun finishFileChooser', MAIN_KT))
check('EarphoneForegroundService.kt — PARTIAL_WAKE_LOCK 타임아웃 없이 서비스 종료까지 유지 (wl.acquire() · onDestroy release)',
      'wakeLock = pm.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, WAKELOCK_TAG)' in EFG_KT
      and 'wl.acquire()' in EFG_KT and 'wl.acquire(WAKELOCK_TIMEOUT_MS)' not in EFG_KT
      and 'releaseWakeLock()' in EFG_KT and 'WAKELOCK_TIMEOUT_MS' not in EFG_KT)
check('EarphoneForegroundService.kt + Manifest — FOREGROUND_SERVICE_TYPE_MICROPHONE · foregroundServiceType="microphone"',
      'startForeground(NOTIF_ID, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE)' in EFG_KT
      and 'android:foregroundServiceType="microphone"' in MANIFEST_TXT
      and 'FOREGROUND_SERVICE_MICROPHONE' in MANIFEST_TXT)
wsrc = nocomment(func_src(html, 'v230EarKick'))
check('index.html window.jb230EarKick = v230EarKick — v221EarOn && !v221EarListening && !speaking 이면 즉시 다음 듣기',
      'window.jb230EarKick = v230EarKick;' in html
      and 'if(!v221EarOn || v221EarListening || v221EarRecog || v237EarPausedByCall) return false;' in wsrc
      and 'speakNow = (typeof speaking !== \'undefined\' && speaking)' in wsrc
      and 'if(speakNow || v256EarBusyNow()) return false;' in wsrc   # v256: 번역·읽기 진행 중(busy)도 기다린다
      and 'return !!v221EarListen();' in wsrc)
mute = nocomment(func_src(html, 'v157MuteSpeech'))
check('index.html v157MuteSpeech / onAppPause — 이어폰 모드에서는 화면 꺼짐·blur 로 TTS 를 끊지 않는다',
      'if(typeof v221EarOn !== \'undefined\' && v221EarOn) return false;' in mute
      and 'if(!earKeep){\n      try{ if(typeof v157MuteSpeech === \'function\') v157MuteSpeech(\'apppause\'); }' in nocomment(func_src(html, 'onAppPause')))

# ======================================================================
print('\n[⑤ 4번 버그 — 🔔 턴 알림음]')
# ======================================================================
check('index.html #v221EarSheet — 🔔 턴 알림음 체크박스(기본 checked · #v230EarCueChk) + 라벨/안내',
      '<input type="checkbox" id="v230EarCueChk" checked>' in html
      and 'id="v230EarCueLab"' in html and 'id="v230EarCueHint"' in html
      and cut('<label class="v221earchk" for="v230EarCueChk">', '</label>', html).find('v230EarCueChk') >= 0)
check('index.html — V230_LS_EAR_CUE = jb230_ear_cue_v1 · v230EarCueOn() 기본 ON(id !== "0")',
      "var V230_LS_EAR_CUE = 'jb230_ear_cue_v1';" in html
      and "function v230EarCueOn(){ return v221LsGet(V230_LS_EAR_CUE) !== '0'; }" in html
      and 'function v230SetEarCue(on){ v221LsSet(V230_LS_EAR_CUE, on ? \'1\' : \'0\'); v221PaintEar(); return !!on; }' in html
      and "on('v230EarCueChk', 'change', v230EarCueChange);" in html)
i_txt = cut('  var V215_I18N = {', '\n  };', html)
keys_all = {}
for ln in i_txt.split('\n'):
    m = re.match(r'\s{4}([A-Za-z0-9_]+):\{(.*)\},?\s*$', ln)
    if m:
        keys_all[m.group(1)] = m.group(2)
bad7, nohang = [], []
for k in ['v230EarCue', 'v230EarCueHint']:
    body = keys_all.get(k, '')
    for lg in LANGS:
        mm = re.search(r"(?:^|, )%s:'((?:[^'\\]|\\.)*)'" % lg, body)
        if not mm or not mm.group(1).strip():
            bad7.append(k + '.' + lg)
        elif lg != 'ko' and HANGUL.search(mm.group(1)):
            nohang.append(k + '.' + lg)
check('V215_I18N v230 키 — 7개 국어 값 완비 · 비한국어 한글 0건', not bad7 and not nohang, str((bad7[:3], nohang[:3])))
check('index.html v230WebCue / v230TurnCue — 내 언어 1음(440Hz) · 상대 언어 2음(660→880Hz) · 네이티브 playTurnCue 우선',
      'var notes = (kind === \'other\') ? [[660, 0, 0.13], [880, 0.19, 0.19]] : [[440, 0, 0.24]];' in html
      and 'AND.playTurnCue(k)' in html and 'function v230WebCue(kind)' in html and 'function v230TurnCue(kind)' in html)
check('Native.playTurnCue 다리 (1번 스크립트) · MainActivity @JavascriptInterface playTurnCue(kind)',
      'Native.playTurnCue = function(kind)' in html and 'B.playTurnCue(String(kind' in html
      and 'fun playTurnCue(kind: String): Boolean' in MAIN_KT
      and 'val other = (kind == "other" || kind == "tl")' in MAIN_KT
      and 'ui.post { playEarCue(other, "both") }' in MAIN_KT)
check('MainActivity playEarCue — 낮고 부드러운 1음 440Hz 220ms · 밝고 경쾌한 2음 660Hz 120ms + 880Hz 170ms · AudioTrack USAGE_MEDIA/CONTENT_TYPE_SONIFICATION',
      'private fun playEarCue(otherTurn: Boolean, side: String = "both")' in MAIN_KT
      and 'listOf(440.0 to 220)' in MAIN_KT
      and 'listOf(660.0 to 120, 0.0 to 60, 880.0 to 170)' in MAIN_KT
      and 'AudioAttributes.USAGE_MEDIA' in MAIN_KT and 'AudioAttributes.CONTENT_TYPE_SONIFICATION' in MAIN_KT
      and 'private fun stopEarCue()' in MAIN_KT)
swap_src = nocomment(func_src(html, 'v222EarSwapTurn'))
commit_src = nocomment(func_src(html, 'v221EarCommit'))
check('v222EarSwapTurn — 원터치 턴 전환 시 v230EarSwapCue(after[0]) 재생 (없으면 v222SwapBeep 폴백)',
      'cueOk = v230EarSwapCue(after[0])' in swap_src and 'if(!cueOk){ try{ v222SwapBeep(); }catch(eB){} }' in swap_src)
check('v221EarCommit — 턴이 바뀌면 v230EarTurnChanged(cueLang254) 로 알림음 (v251: 방향은 v251EarDir(t, pair) · v254: 방향 고정 ON 이어도 감지 언어 v221DetectLang(t) 로 화자를 가른다)',
      'v230EarTurnChanged(cueLang254)' in commit_src and 'v251EarDir(t, pair)' in commit_src
      and 'var cueLang254 = dir.locked ? v221DetectLang(t) : from;' in commit_src)
check('v221EarStart — v230EarMineLang = __ep0[0] · v230EarTurnWho 초기화 / v221EarStop 초기화',
      'v230EarMineLang = __ep0[0] || \'ko\';' in esrc and 'v230EarTurnWho = \'\';' in esrc
      and 'v230EarMineLang = \'\'; v230EarTurnWho = \'\';' in estop)
check('index.html — window.jb230 공개 (cueOn · setCue · turnCue · swapCue · turnChanged · earKick · cueKey)',
      'window.jb230 = {' in html and 'cueOn: v230EarCueOn, setCue: v230SetEarCue' in html
      and 'swapCue: v230EarSwapCue, turnChanged: v230EarTurnChanged' in html and 'earKick: v230EarKick' in html)

# ======================================================================
print('\n[⑥ 5번 버그 — 듀얼 스트림 승자 판정 보강]')
# ======================================================================
pick_src = cut('fun isWeakHallucination(', 'fun streamUrl(', DG_KT)
check('DeepgramSpeech.kt — LOW_CONF_HALLUCINATION = 0.55 · isWeakHallucination (1~2단어 또는 1~2글자)',
      'private const val LOW_CONF_HALLUCINATION = 0.55' in DG_KT
      and 'fun isWeakHallucination(text: String, confidence: Double): Boolean' in DG_KT
      and 'if (confidence >= LOW_CONF_HALLUCINATION) return false' in DG_KT
      and 'return words.size <= 2 || letters <= 2' in DG_KT)
check('DeepgramSpeech.kt — pickBetter: 스크립트 일치 강하게 우선 → 저신뢰 환각 조각이면 다른 쪽 정상 문장 채택 → confidence → 길이',
      'val aMatch = langMatchesScript(dgLangA, textA)' in pick_src
      and 'val bMatch = langMatchesScript(dgLangB, textB)' in pick_src
      and 'if (aMatch && !bMatch) return 0' in pick_src and 'if (bMatch && !aMatch) return 1' in pick_src
      and 'val aWeak = isWeakHallucination(textA, confA)' in pick_src
      and 'val bWeak = isWeakHallucination(textB, confB)' in pick_src
      and 'if (aWeak && !bWeak) return 1' in pick_src and 'if (bWeak && !aWeak) return 0' in pick_src
      and pick_src.index('if (aMatch && !bMatch) return 0') < pick_src.index('val aWeak = isWeakHallucination')
      and pick_src.index('if (bWeak && !aWeak) return 0') < pick_src.index('if (confA > confB + CONFIDENCE_MARGIN)'))


def pick_better(dgA, txA, cA, dgB, txB, cB):
    """Kotlin pickBetter 의 의미를 그대로 옮긴 참고 구현 (검사용)."""
    def script_of(t):
        for ch in t:
            if '\uac00' <= ch <= '\ud7af' or '\u1100' <= ch <= '\u11ff' or '\u3130' <= ch <= '\u318f':
                return 'hangul'
            if '\u0e00' <= ch <= '\u0e7f':
                return 'thai'
            if '\u3040' <= ch <= '\u30ff':
                return 'kana'
        for ch in t:
            if '\u4e00' <= ch <= '\u9fff':
                return 'han'
        for ch in t:
            if ('a' <= ch <= 'z') or ('A' <= ch <= 'Z') or '\u00c0' <= ch <= '\u024f':
                return 'latin'
        return 'other'

    def matches(dg, t):
        sc = script_of(t)
        if sc == 'other':
            return False
        if dg == 'ko':
            return sc == 'hangul'
        if dg == 'th':
            return sc == 'thai'
        if dg == 'ja':
            return sc in ('kana', 'han')
        if dg in ('zh-CN', 'zh-TW'):
            return sc == 'han'
        return sc == 'latin' if dg in ('en', 'es', 'vi') else True

    def weak(t, c):
        tt = t.strip()
        if not tt:
            return True
        if c >= 0.55:
            return False
        words = [w for w in tt.split() if w]
        letters = sum(1 for x in tt if x.isalnum())
        return len(words) <= 2 or letters <= 2

    a_ok, b_ok = bool(txA.strip()), bool(txB.strip())
    if not a_ok and not b_ok:
        return -1
    if a_ok and not b_ok:
        return 0
    if not a_ok and b_ok:
        return 1
    am, bm = matches(dgA, txA), matches(dgB, txB)
    if am and not bm:
        return 0
    if bm and not am:
        return 1
    aw, bw = weak(txA, cA), weak(txB, cB)
    if aw and not bw:
        return 1
    if bw and not aw:
        return 0
    if cA > cB + 0.05:
        return 0
    if cB > cA + 0.05:
        return 1
    return 0 if len(txA) >= len(txB) else 1


check('승자 판정 시나리오 — ko 스트림이 1글자 저신뢰(0.35) 환각 "네" vs en 스트림 정상 문장 → en 채택',
      pick_better('ko', '네', 0.35, 'en', 'Where is the station', 0.72) == 1)
check('승자 판정 시나리오 — ko 스트림 한글 정상 문장 vs en 스트림 짧은 저신뢰 "the" → ko 채택',
      pick_better('ko', '공항에 가고 싶어요', 0.81, 'en', 'the', 0.30) == 0)
check('승자 판정 시나리오 — 스크립트 일치를 강하게 우선 (ko 스트림 한글 vs en 스트림에 튄 한글)',
      pick_better('ko', '감사합니다', 0.50, 'en', '고마워요', 0.90) == 0
      and pick_better('en', 'Thank you', 0.40, 'ko', '고맙습니다', 0.90) == 1)
check('승자 판정 시나리오 — 둘 다 약한 조각이면 confidence 높은 쪽', pick_better('ko', '예', 0.30, 'en', 'ok', 0.50) == 1)

# ======================================================================
print('\n[⑦ 6번 버그 — 턴 언어 2개 스트림 유지]')
# ======================================================================
check('DeepgramSpeech.kt — 이어폰 듀얼 스트림 언어 2개 유지 (earphoneStreamLangs: a != b → [a, b])',
      'a != "multi" && b != "multi" && a != b -> listOf(a, b)' in DG_KT
      and 'val streams = dgLangs.map { Stream(it) }' in DG_KT)
check('DeepgramSpeech.kt — 한 스트림이 먼저 끝/실패해도 루프는 모든 스트림이 끝났을 때만 나간다 (s.allDone(), anyEndpointed 로 조기 종료 안 함)',
      'if (s.stopRequested || s.cancelled || s.allFailed() || s.allDone()) { cutWhy = if (s.stopRequested) "stop" else if (s.allDone()) "server" else "fail"; break }' in DG_KT
      and 'if (s.allFailed() || s.allDone()) { cutWhy = if (s.allDone()) "server" else "fail"; break }' in DG_KT
      and 's.anyEndpointed()) break' not in DG_KT
      and '|| s.anyEndpointed() || s.anyFinalized()) break' not in DG_KT)
check('DeepgramSpeech.kt — CONNECT_TIMEOUT_MS = 5000 (≥ 4500ms) · anyOpen 일 때는 타임아웃으로 죽이지 않음',
      'private const val CONNECT_TIMEOUT_MS = 5000' in DG_KT
      and 'if (!s.anyOpen() && System.currentTimeMillis() - connectStarted > CONNECT_TIMEOUT_MS)' in DG_KT)
check('DeepgramSpeech.kt — allDone() 은 모든 스트림이 endpointed/finalized/socketClosed/failed 일 때만 true',
      'fun allDone(): Boolean = synchronized(lock) {' in DG_KT
      and 'streams.all { it.endpointed || it.finalized || it.socketClosed || it.failed }' in DG_KT)
check('MainActivity.kt — startListening(NativeSpeechRecognition 브리지) 에서 earphoneMode 면 silenceMs 최소 1,450ms 보장',
      'if (earphoneMode) {\n                val minMs = maxOf(EARPHONE_MIN_SILENCE_MS, whisperSilenceMs.toLong())' in MAIN_KT
      and 'WhisperSpeech.silenceEndMs = minMs.toInt()' in MAIN_KT)
check('MainActivity.kt — setSilenceMs · listenWithRecognizer · startWhisper 모두 이어폰 모드에서 최소 1,450ms',
      'if (earphoneMode)\n                maxOf(EARPHONE_MIN_SILENCE_MS, whisperSilenceMs.toLong()).coerceAtMost(EARPHONE_MAX_SILENCE_MS).toInt()' in MAIN_KT
      and 'maxOf(EARPHONE_MIN_SILENCE_MS, whisperSilenceMs.toLong()).coerceIn(EARPHONE_MIN_SILENCE_MS, EARPHONE_MAX_SILENCE_MS)\n        } else if (WhisperSpeech.bluetoothMic)' in MAIN_KT
      and 'WhisperSpeech.silenceEndMs = maxOf(EARPHONE_MIN_SILENCE_MS, whisperSilenceMs.toLong())' in MAIN_KT)
det_src = nocomment(func_src(html, 'v221DetectLang'))
check('index.html v221DetectLang — 언어 쌍(ko↔en 등)에 맞는 라틴 언어 선택 · 키릴/그리스/데바나가리 판별 보강',
      "if(pair.indexOf('ko') >= 0 && pair.indexOf('en') >= 0) return 'en';" in det_src
      and "'fr','de','it','pt'" in det_src.replace(' ', '')
      and '\\u0400-\\u04FF' in det_src and '\\u0370-\\u03FF' in det_src and '\\u0900-\\u097F' in det_src)

# ======================================================================
print('\n[⑧ quickjs — 턴 알림음 · 워치독 깨우기 · 언어 판별 · silence 최소값]')
# ======================================================================
_s = html.find('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴 · 🌤️ 날씨/🆘 SOS 퀵 메뉴 · 비상 연락처 · 라이브 HUD')
_e = html.find('/* ==== /v215 ==== */', _s)
V215_JS = html[_s:_e]
check('v215~v230 JS 블록 추출', len(V215_JS) > 150000 and 'function v230EarKick' in V215_JS
      and 'function v230TurnCue' in V215_JS, str(len(V215_JS)))

v219_test_path = os.path.join(HERE, 'v219_travel_weather_gear.py')
v219_src = open(v219_test_path, encoding='utf-8').read()
mi = v219_src.find("MOCK = r'''")
mj = v219_src.find("'''", mi + len("MOCK = r'''"))
MOCK = v219_src[mi + len("MOCK = r'''"):mj]

v221_test_path = os.path.join(HERE, 'v221_earphone_and_voice_sos.py')
v221_src = open(v221_test_path, encoding='utf-8').read()
hi = v221_src.find("HARNESS = r'''")
hj = v221_src.find("'''", hi + len("HARNESS = r'''"))
HARNESS = v221_src[hi + len("HARNESS = r'''"):hj]

EXTRA = r'''
/* v230 추가 — 🔔 턴 알림음 토글 요소 · playTurnCue 모의 · swapLangs 모의 */
['v230EarCueChk','v230EarCueLab','v230EarCueHint'].forEach(__el2);
__els['v230EarCueChk'].checked = true;
var __cueCalls = [];
window.__cueCalls = __cueCalls;
AND.playTurnCue = function(kind){ __cueCalls.push(String(kind)); return true; };
function swapLangs(){ var t = sl; sl = tl; tl = t; }
function __aliveTimersN(ms){ var n=0; for(var i=0;i<__timers.length;i++){ if(!__timers[i].dead && __timers[i].ms === ms) n++; } return n; }
'''

ctx = quickjs.Context()
ctx.eval(MOCK)
ctx.eval(HARNESS)
ctx.eval(EXTRA)
ctx.eval(V215_JS)


def flush(c, n=600):
    for _ in range(n):
        try:
            if not c.execute_pending_job():
                break
        except Exception as e:
            print('   job err', str(e)[:200])
            break


flush(ctx)


def J(code):
    return json.loads(ctx.eval(code))


q0 = J(r'''
__out = {};
var J21 = window.jb221, J30 = window.jb230;
__out.cue0 = J30.cueOn();
__out.chk = __els['v230EarCueChk'].checked;
__out.key = J30.cueKey();
__out.hasKick = (typeof window.jb230EarKick === 'function');
__out.kickOff = window.jb230EarKick();
JSON.stringify(__out);
''')
check('quickjs: 초기 — 🔔 턴 알림음 기본 ON · #v230EarCueChk checked · jb230_ear_cue_v1 · jb230EarKick 존재 · 이어폰 OFF 면 false',
      q0.get('cue0') is True and q0.get('chk') is True and q0.get('key') == 'jb230_ear_cue_v1'
      and q0.get('hasKick') is True and q0.get('kickOff') is False, str(q0))

q1 = J(r'''
__out = {};
var J21 = window.jb221, J22 = window.jb222, J30 = window.jb230;
sl = 'ko'; tl = 'en';
v221SetOutMode('split');   /* v254 🔔 차례 알림음은 L/R 분리(split) 출력일 때만 울린다 */
__cueCalls.length = 0; __srInsts.length = 0;
J21.earStart();
__runTimers(0, 100);
__out.mine = J30.mineLang();
__out.turn0 = J30.turnWho();
__out.sr0 = __srInsts.length;
__out.sw1 = window.jb222EarphoneSwapTurn();
__out.cue1 = __cueCalls.slice();
__out.pair1 = [sl, tl];
__out.turn1 = J30.turnWho();
__out.sw2 = window.jb222EarphoneSwapTurn();
__out.cue2 = __cueCalls.slice();
__out.pair2 = [sl, tl];
__out.turn2 = J30.turnWho();
JSON.stringify(__out);
''')
flush(ctx)
check('quickjs: 원터치 턴 전환 — 첫 전환(상대 언어 en 차례)은 상대 2음 "other" · 두 번째(내 언어 ko 차례)는 낮은 1음 "my"',
      q1.get('mine') == 'ko' and q1.get('sw1') is True and q1.get('pair1') == ['en', 'ko']
      and q1.get('cue1') == ['other'] and q1.get('turn1') == 'other'
      and q1.get('sw2') is True and q1.get('pair2') == ['ko', 'en']
      and q1.get('cue2') == ['other', 'my'] and q1.get('turn2') == 'my', str(q1)[:400])

q2 = J(r'''
__out = {};
var J30 = window.jb230;
__cueCalls.length = 0;
/* 기준: 내 언어(ko) 로 턴을 맞춰 둔다 */
v230EarTurnChanged('ko');
__out.base = __cueCalls.slice();
/* 턴 알림음 설정을 끄면 재생하지 않는다 */
__els['v230EarCueChk'].checked = false;
__out.off = J30.cueChange();
__out.cueOnOff = J30.cueOn();
__out.stored = __store['jb230_ear_cue_v1'];
__cueCalls.length = 0;
__out.ch = v230EarTurnChanged('en');
__out.afterOff = __cueCalls.slice();
/* 다시 켜기 — 이번엔 언어가 바뀌면 1회 재생 */
__els['v230EarCueChk'].checked = true;
__out.on = J30.cueChange();
__out.ch2 = v230EarTurnChanged('ko');
__out.afterOn = __cueCalls.slice();
__out.same = v230EarTurnChanged('ko');
__out.afterSame = __cueCalls.slice();
JSON.stringify(__out);
''')
flush(ctx)
check('quickjs: 🔔 토글 OFF 저장(0)·재생 0회 · 다시 ON 뒤 언어 변경에만 1회 재생 · 같은 언어 반복은 재생 안 함',
      q2.get('off') is False and q2.get('cueOnOff') is False and q2.get('stored') == '0'
      and q2.get('afterOff') == [] and q2.get('on') is True
      and q2.get('afterOn') == ['my'] and q2.get('same') is False
      and q2.get('afterSame') == ['my'], str(q2)[:400])

q2b = J(r'''
__out = {};
var J30 = window.jb230;
v221SetOutMode('both');
__cueCalls.length = 0;
__out.ch = v230EarTurnChanged('en');
__out.afterBoth = __cueCalls.slice();
v221SetOutMode('split');
__out.ch2 = v230EarTurnChanged('ko');
__out.afterSplit = __cueCalls.slice();
JSON.stringify(__out);
''')
flush(ctx)
check('quickjs: v254 🔔 차례 알림음은 「L/R 분리(split)」일 때만 울리고 「양쪽 모두(both)」에서는 안 울린다',
      q2b.get('afterBoth') == [] and q2b.get('afterSplit') == ['my'], str(q2b)[:300])

q3 = J(r'''
__out = {};
var J30 = window.jb230;
/* 워치독 깨우기 — 듣고 있는 중이면 아무 일도 안 한다 */
__out.kickWhileListening = window.jb230EarKick();
/* 말소리 인식이 끝난 상태(듣기 ✕ · speaking ✕)면 새 SR 을 열어 다음 듣기 시작 */
v221EarStopRecog();
__out.before = __srInsts.length;
__out.kick = window.jb230EarKick();
__out.after = __srInsts.length;
__out.listening = v221EarListening;
/* 말하는 중(speaking)이면 깨우지 않는다 */
v221EarStopRecog();
__out.before2 = __srInsts.length;
speaking = true;
__out.kickSpeaking = window.jb230EarKick();
__out.after2 = __srInsts.length;
speaking = false;
JSON.stringify(__out);
''')
flush(ctx)
check('quickjs: jb230EarKick — 듣는 중/말하는 중이면 false · 유휴면 새 SR 로 다음 듣기 시작(true)',
      q3.get('kickWhileListening') is False and q3.get('kick') is True
      and (q3.get('after') or 0) == (q3.get('before') or 0) + 1
      and q3.get('listening') is True
      and q3.get('kickSpeaking') is False and q3.get('after2') == q3.get('before2'), str(q3)[:300])

q4 = J(r'''
__out = {};
var J21 = window.jb221;
sl = 'ko'; tl = 'en';
__out.ko = v221DetectLang('안녕하세요');
__out.en = v221DetectLang('Where is the station');
sl = 'ko'; tl = 'th';
__out.th = v221DetectLang('ไปสนามบินยังไง');
__out.thLat = v221DetectLang('Hello there');
sl = 'ko'; tl = 'en';
__out.en2 = v221DetectLang('Hello there');
sl = 'en'; tl = 'ko';
__out.en3 = v221DetectLang('Thank you');
__out.ko3 = v221DetectLang('감사합니다');
__runTimers(0, 100);
/* v232 문장 마감 타이머 220ms 확인 — 유휴 상태에서 다음 듣기 SR 을 연다 */
window.jb230EarKick();
__trCalls.length = 0; __speakTextCalls.length = 0;
__srEmit('안녕하세요', true);
__out.t220 = __aliveTimersN(220);
__out.t650 = __aliveTimersN(650);
__out.t260 = __aliveTimersN(260);
__out.before = __trCalls.length;
__runTimers(200, 300);
__out.after = __trCalls.length;
J21.earStop();
JSON.stringify(__out);
''')
flush(ctx)
q4b = J(r'''
__out = {};
__out.tr = __trCalls.slice();
JSON.stringify(__out);
''')
check('quickjs: v221DetectLang — ko↔en 에서 라틴=en · ko↔th 에서 태국어=th · en↔ko 에서 한글=ko / 문장 마감은 220ms 타이머(v232)',
      q4.get('ko') == 'ko' and q4.get('en') == 'en' and q4.get('th') == 'th' and q4.get('thLat') == 'th' and q4.get('en2') == 'en'
      and q4.get('en3') == 'en' and q4.get('ko3') == 'ko'
      and q4.get('t220') == 1 and q4.get('t260') == 0 and q4.get('t650') == 0
      and q4.get('before') == 0 and q4.get('after') == 1
      and len(q4b.get('tr') or []) >= 1 and q4b['tr'][-1]['from'] == 'ko' and q4b['tr'][-1]['to'] == 'en', str(q4)[:400])

q5 = J(r'''
__out = {};
uiLang = 'en';
window.jb221.paintEar();
__out.lab = __els['v230EarCueLab'].textContent;
__out.hint = __els['v230EarCueHint'].textContent;
uiLang = 'ko';
window.jb221.paintEar();
__out.labKo = __els['v230EarCueLab'].textContent;
JSON.stringify(__out);
''')
check('quickjs: 영어 UI — 🔔 Turn chime · 안내 문구 영어(한글 0건) · 한국어 복원',
      q5.get('lab') == '🔔 Turn chime' and not HANGUL.search(q5.get('hint') or '')
      and q5.get('labKo') == '🔔 턴 알림음', str(q5)[:200])

# ======================================================================
print('\n[⑨ quickjs — 2번 스크립트 Native.playTurnCue 다리 (첫 <script> 소스 정적 검사)]')
# ======================================================================
check('1번 스크립트 Native.playTurnCue — B.playTurnCue(String(kind)) 연결 · B 없으면 false',
      "Native.playTurnCue = function(kind){" in html
      and "if(B && typeof B.playTurnCue === 'function') return !!B.playTurnCue(String(kind == null ? '' : kind));" in html
      and "if(typeof kind === 'undefined') kind = 'my';" not in html)

print('\n' + '=' * 70)
print('v230 checks: %d  failed: %d' % (checks[0], len(fails)))
if fails:
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('ALL PASSED')
