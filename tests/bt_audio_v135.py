# -*- coding: utf-8 -*-
"""v135 검사 — 🎧 블루투스 이어폰 마이크 '듣는 동안만' + 수동모드 음악 공존.

준 요청(2026-12-15)
  "이어폰 연결 됐을 때 이어폰 마이크로 소리가 안 들어가는 거 같아 확인해 봐 줄래.
   자동 모드일 때는 어쩔 수가 없지만 수동 모드일 땐 말하거나 들을 때 빼고는
   음악 플레이도 같이 할 수 있게 되면 좋겠어."
  (+ 추가) "자동모드에선 아예 음악이 안 나오게 기능을 빼 버리자"

고친 내용
  ① MainActivity
     · onResume 에서 상시 `applyBluetoothRoute()`(MODE_IN_COMMUNICATION + setCommunicationDevice/
       startBluetoothSco) 를 걷어냈다 — 앱을 켜 둔 내내 HFP 통화 모드라 A2DP 음악이 멈추던 원인.
     · `acquireBluetoothMic()` 은 beginListen(듣기 시작)에서만 부르고,
       `releaseBluetoothMic()` 은 onEnd/onError/cancelListening/doSpeak/onPause/onDestroy 에서 불러
       MODE_NORMAL 로 되돌린다.
     · 자동 대화(dialogOn)·AI 음성 대화(aiVoiceActive)는 페이지가 `setBluetoothKeep(true)` 로 알려
       턴 사이에도 라우팅을 유지하고, `AUDIOFOCUS_GAIN` 으로 다른 앱 음악을 확실히 멈춘다.
       수동 모드는 `AUDIOFOCUS_GAIN_TRANSIENT_EXCLUSIVE` 로 듣는 동안만 가져갔다가 바로 반납.
     · 읽어 주기(doSpeak)는 수동 모드에서 라우팅을 풀고 일반 미디어(A2DP)로 재생.
  ② WhisperSpeech
     · 이어폰 입력 장치(TYPE_BLUETOOTH_SCO / TYPE_BLE_HEADSET)를 찾아 `rec.setPreferredDevice(...)`.
     · 녹음 시작 전 SCO 링크가 열릴 때까지(최대 250ms) 기다린다 — 무음 PCM 방지.
  ③ index.html
     · `Native.setBluetoothKeep` 다리 + 자동 대화/AI 음성 대화에서 btKeep(true/false) 호출.
     · 하단 표기 `June bee Version 1.4.3`.
  ④ 버전 143 / 1.4.3 · index.html == assets/index.html · esprima 문법.

  python3 tests/bt_audio_v135.py [index.html 경로]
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

SRC = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                   'translatorvoice')
main_kt = open(os.path.join(SRC, 'MainActivity.kt'), encoding='utf-8').read()
whisper_kt = open(os.path.join(SRC, 'WhisperSpeech.kt'), encoding='utf-8').read()
gradle = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-26s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-26s %s' % (name, detail))


def body_of(src, signature):
    """`signature` 로 시작하는 함수 본문(중괄호 균형)을 꺼낸다. 없으면 ''."""
    at = src.find(signature)
    if at < 0:
        return ''
    i = src.find('{', at)
    if i < 0:
        return ''
    depth = 0
    for j in range(i, len(src)):
        if src[j] == '{':
            depth += 1
        elif src[j] == '}':
            depth -= 1
            if depth == 0:
                return src[i:j + 1]
    return ''


print('v135 블루투스 이어폰 마이크 · 음악 공존 검사 —', path)

# ======================================================================
# ① onResume 에서 상시 통화 라우팅이 사라졌다
# ======================================================================
on_resume = body_of(main_kt, 'override fun onResume()')
check('kt_onresume_found', bool(on_resume), 'onResume() 본문')
check('kt_onresume_no_route', 'applyBluetoothRoute' not in on_resume,
      'onResume 에서 applyBluetoothRoute() 를 부르지 않는다')
check('kt_onresume_no_commmode', 'MODE_IN_COMMUNICATION' not in on_resume,
      'onResume 에서 MODE_IN_COMMUNICATION 을 걸지 않는다')
check('kt_onresume_no_sco', 'startBluetoothSco' not in on_resume and 'setCommunicationDevice' not in on_resume,
      'onResume 에서 SCO/통화장치를 걸지 않는다')
check('kt_onresume_release', 'releaseBluetoothMic(force = true)' in on_resume,
      '돌아오면 통화 라우팅을 풀어 둔다 (음악 재생)')
check('kt_onresume_emit', 'emitBtState()' in on_resume, '블루투스 상태는 그대로 알린다')

# applyBluetoothRoute 는 없앴다 (상시 라우팅 함수 자체가 사라져야 한다)
check('kt_no_apply_route', 'fun applyBluetoothRoute' not in main_kt, 'applyBluetoothRoute 함수 제거')

# ======================================================================
# ② acquire / release 구조
# ======================================================================
acq = body_of(main_kt, 'private fun acquireBluetoothMic(')
rel = body_of(main_kt, 'private fun releaseBluetoothMic(')
check('kt_acquire', bool(acq), 'acquireBluetoothMic() 있음')
check('kt_release', bool(rel), 'releaseBluetoothMic() 있음')
check('kt_acquire_api31', 'setCommunicationDevice' in acq and 'MODE_IN_COMMUNICATION' in acq,
      'API 31+ setCommunicationDevice + 통화 모드')
check('kt_acquire_sco', 'startBluetoothSco' in acq and 'isBluetoothScoOn' in acq,
      'API <31 startBluetoothSco + isBluetoothScoOn')
check('kt_acquire_guard_bt', 'bluetoothEnabled()' in acq, '블루투스가 꺼져 있으면 라우팅하지 않는다')
check('kt_acquire_type', 'TYPE_BLUETOOTH_SCO' in acq and 'TYPE_BLE_HEADSET' in acq,
      'SCO · BLE 헤드셋 입력')
check('kt_acquire_flag', 'WhisperSpeech.bluetoothMic' in acq, 'bluetoothMic 플래그를 켠다')
check('kt_acquire_idempotent', 'btSessionActive' in acq, '이미 켜져 있으면 그대로 둔다')

check('kt_release_clear', 'clearCommunicationDevice' in rel, 'API 31+ clearCommunicationDevice')
check('kt_release_sco_off', 'stopBluetoothSco' in rel and 'isBluetoothScoOn = false' in rel,
      'API <31 stopBluetoothSco + isBluetoothScoOn=false')
check('kt_release_normal', 'MODE_NORMAL' in rel, 'MODE_NORMAL 로 되돌린다')
check('kt_release_keep', 'btKeepSession' in rel, '연속 모드(btKeepSession)면 유지')
check('kt_release_force', 'force' in rel, 'force 로 반드시 푸는 자리(onPause/onDestroy)')

# 듣기 시작에서 켜고, 끝나는 자리마다 끈다
begin = body_of(main_kt, 'private fun beginListen(')
check('kt_begin_acquire', 'acquireBluetoothMic()' in begin, 'beginListen 에서 acquire')
check('kt_begin_after_mic_check', begin.find('hasMic()') < begin.find('acquireBluetoothMic()'),
      '마이크 권한 확인 뒤에 acquire (권한 팝업과 겹치지 않게)')

for name, sig, needle in [
    ('whisper_onend', 'override fun onEnd()', 'releaseBluetoothMic()'),
    ('whisper_onerror', 'override fun onError(code: String, message: String)', 'releaseBluetoothMic()'),
]:
    check('kt_' + name, needle in body_of(main_kt, sig), sig + ' 에서 라우팅 해제')

listen_ctx = body_of(main_kt, 'private fun listenWithRecognizer(')
listener_ctx = body_of(main_kt, 'override fun onResults(results: Bundle?)')
check('kt_sr_onresults_release', 'releaseBluetoothMic()' in listener_ctx, 'SpeechRecognizer onResults')
err_ctx = body_of(main_kt, 'override fun onError(error: Int)')
check('kt_sr_onerror_release', 'releaseBluetoothMic()' in err_ctx, 'SpeechRecognizer onError')
cancel = body_of(main_kt, 'fun cancelListening()')
check('kt_cancel_release', 'releaseBluetoothMic()' in cancel, 'cancelListening 에서 해제')
pause = body_of(main_kt, 'override fun onPause()')
check('kt_pause_release', 'releaseBluetoothMic(force = true)' in pause, 'onPause 에서 강제 해제')
destroy = body_of(main_kt, 'override fun onDestroy()')
check('kt_destroy_release', 'releaseBluetoothMic(force = true)' in destroy, 'onDestroy 에서 강제 해제')
speak = body_of(main_kt, 'private fun doSpeak(')
check('kt_speak_release', 'releaseBluetoothMic()' in speak and 'btKeepSession' in speak,
      '읽어 주기는 수동 모드에서 A2DP 로 (통화 모드 강제 아님)')

# 이어폰 마이크가 켜졌을 때만 SCO 링크를 기다렸다 듣기 시작
check('kt_sr_settle', 'BT_SETTLE_MS' in main_kt and 'WhisperSpeech.bluetoothMic' in listen_ctx,
      'SCO 링크가 열릴 때까지 조금 기다렸다 시작')

# ======================================================================
# ③ 오디오 포커스 — 자동모드는 음악을 확실히 멈추고, 수동모드는 잠깐만
# ======================================================================
check('kt_focus_request', 'fun requestAudioFocus(' in main_kt, 'requestAudioFocus()')
check('kt_focus_abandon', 'fun abandonAudioFocus(' in main_kt, 'abandonAudioFocus()')
check('kt_focus_gain', 'AUDIOFOCUS_GAIN' in main_kt, 'AUDIOFOCUS_GAIN (자동 대화·AI 음성 대화)')
# v148: 수동 모드의 일시 포커스는 없어졌고, 대신 여행 비서 AI 설명만 '살짝 숙임(DUCK)' 포커스를 잡는다
check('kt_focus_duck', 'AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK' in main_kt,
      'AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK (여행 비서 AI 설명만)')
check('kt_focus_no_manual', 'requestAudioFocus' not in begin,
      'v148: 수동 듣기는 포커스를 잡지 않는다 (음악 계속 나옴)')
check('kt_focus_abandon_request', 'abandonAudioFocusRequest' in main_kt, 'API 26+ 반납')
check('kt_focus_abandon_old', 'am.abandonAudioFocus(' in main_kt, 'API <26 반납')
keep = body_of(main_kt, 'fun setBluetoothKeep(')
check('kt_keep_js', '@JavascriptInterface' in main_kt and bool(keep), '@JavascriptInterface setBluetoothKeep(on)')
check('kt_keep_on_gain', 'requestAudioFocus()' in keep,
      '자동 대화 진입 → 상시 포커스(음악 정지)')
check('kt_keep_off', 'abandonAudioFocus()' in keep and 'releaseBluetoothMic()' in keep,
      '종료/수동 모드 → 포커스 반납 + MODE_NORMAL')
check('kt_focus_manual_none', 'requestAudioFocus(permanent = false)' not in main_kt,
      'v148: 수동 모드 일시 포커스(음악 멈춤) 제거')

# ======================================================================
# ④ WhisperSpeech — 이어폰 입력 장치 직접 지정 + 링크 대기
# ======================================================================
check('ws_preferred', 'setPreferredDevice' in whisper_kt, 'rec.setPreferredDevice(...)')
check('ws_getdevices', 'GET_DEVICES_INPUTS' in whisper_kt, 'getDevices(GET_DEVICES_INPUTS)')
check('ws_types', 'TYPE_BLUETOOTH_SCO' in whisper_kt and 'TYPE_BLE_HEADSET' in whisper_kt,
      'SCO · BLE 헤드셋 타입')
pref = body_of(whisper_kt, 'private fun preferBluetoothInput(')
check('ws_pref_guard', 'bluetoothMic' in whisper_kt and 'ok=' in pref, '지정 결과를 로그로 남긴다')
wait = body_of(whisper_kt, 'private fun waitForBluetoothLink(')
check('ws_wait_link', bool(wait), 'waitForBluetoothLink()')
check('ws_wait_api31', 'communicationDevice' in wait, 'API 31+ 통신 장치 확인')
check('ws_wait_apiold', 'isBluetoothScoOn' in wait, 'API <31 SCO 상태 확인')
m = re.search(r'BT_LINK_WAIT_MS\s*=\s*(\d+)L', whisper_kt)
check('ws_wait_200_300', bool(m) and 200 <= int(m.group(1)) <= 300,
      '최대 대기 %sms (200~300ms)' % (m.group(1) if m else '?'))
run = body_of(whisper_kt, 'private fun runSession(')
check('ws_wait_before_record', run.find('waitForBluetoothLink()') < run.find('AudioRecord('),
      'AudioRecord 생성 전에 링크 확인')
check('ws_pref_before_start', run.find('preferBluetoothInput(rec)') < run.find('startRecording()'),
      'setPreferredDevice 는 startRecording 전에')
check('ws_voice_comm', 'MediaRecorder.AudioSource.VOICE_COMMUNICATION' in whisper_kt,
      '이어폰이면 VOICE_COMMUNICATION 소스')

# ======================================================================
# ⑤ index.html 브리지 · 자동모드 배선
# ======================================================================
check('js_native_keep', 'Native.setBluetoothKeep' in html, 'Native.setBluetoothKeep')
check('js_native_calls', 'B.setBluetoothKeep' in html, 'AndroidBridge.setBluetoothKeep 로 내려간다')
check('js_btkeep_fn', 'function btKeep(' in html, 'btKeep(on) 도우미')

dlg = body_of(html, 'function dialogLabel()')
check('js_dialog_keep', 'btKeep(v321NeedBtKeep(!!dialogOn))' in dlg, 'v321 자동 대화 모드는 btKeep(false) · 주머니 모드만 true')

setf = body_of(html, 'function aiVoiceSetState(')
check('js_aivoice_keep', 'btLove' not in setf and 'btKeep(' in setf,
      'AI 음성 대화 상태가 바뀔 때 btKeep 동기화')
check('js_aivoice_keep_cond', 'aiVoiceActive && !aiVoicePaused' in setf,
      '대화 중일 때만 유지 (멈추면 폴기)')
check('js_keep_off_on_pause', 'aiVoiceTogglePause' in html and 'aiVoiceSetState(\'paused\')' in html,
      '일시정지/닫기에서도 풀린다')

# 이어폰 우선 켜기/끄기: 켤 때는 라우팅을 걸지 않는다 (수동 모드는 음악 재생)
js_on = body_of(html, 'Native.setBluetoothPreferred = function(on)')
check('js_pref_wrapper', 'setBluetoothPreferred' in js_on, '이어폰 우선 설정 그대로')

# 하단 버전 표기
check('js_footer_version', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.4.3')
check('js_footer_old_gone', 'June bee Version 1.0' not in html, '예전 1.0 표기 없음')

# 설명서 9번에 음악 공존 안내
check('js_help_music_ko', '음악을 들으면서 번역' in html, '설명서: 수동 모드는 음악과 함께')
check('js_help_music_en', 'keep listening to music' in html, 'manual: music keeps playing')
check('js_help_auto_pause', '음악이 잠시 멈추고' in html, '자동 모드는 음악을 멈춘다')
check('js_help_duck', '음악이 살짝 작아졌다가' in html, 'v148: AI 설명만 덕킹')
check('js_help_boost', '번역기 목소리는 음악보다 크게' in html, 'v148: 번역기 목소리 증폭')

# ======================================================================
# ⑥ 버전 · 파일 동일 · 문법
# ======================================================================
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 138')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.3.8')
check('ver_code_old', 'versionCode = 134' not in gradle, '예전 134 아님')

assets = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')
if os.path.exists(assets):
    same = open(assets, 'rb').read() == open(path, 'rb').read()
    check('bytes_same', same, 'index.html = assets/index.html')
else:
    check('bytes_same', False, 'assets/index.html 없음')

blocks = re.findall(r'<script>(.*?)</script>', html, re.S)
ok_js = True
for b in blocks:
    try:
        esprima.parseScript(b)
    except Exception as e:                      # noqa: BLE001
        ok_js = False
        print('     esprima:', e)
check('esprima', ok_js, '스크립트 %d블록 문법 통과' % len(blocks))

print()
if fails:
    print('FAILED %d/%d — %s' % (len(fails), checks[0], ', '.join(fails)))
    sys.exit(1)
print('ALL PASS (%d checks)' % checks[0])
