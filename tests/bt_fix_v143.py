# -*- coding: utf-8 -*-
"""v143 검사 — 🎧 이어폰 '앞 단어 잘림' · 자동 모드 음성인식 불량 수정.

준 신고(2026-12-16)
  "이어폰 연결했을 때 앞 소리는 몇 단어 잘라먹고 들리고"
  "자동 모드는 음성 인식이 안 돼"

원인
  ① 수동 모드: beginListen 이 acquireBluetoothMic() 직후 대기 없이 emit("srStart") 를 보내
     화면엔 '🎙️ 듣는 중' 이 떠도 실제 SCO 오디오 링크는 0.6~0.9초 뒤에 열려 앞 단어가 잘렸다.
  ② 자동 모드: btKeepSession 이라 acquireBluetoothMic() 이 곧바로 return 하고,
     listenWithRecognizer 가 이전 SpeechRecognizer 를 cancel() 후 150ms 만에 재사용 —
     SCO 세션 위 재사용이 내부 오디오 세션을 꼬이게 해 ERROR_RECOGNIZER_BUSY / ERROR_AUDIO /
     no-speech 무한 반복.

고친 내용 (MainActivity.kt)
  ① acquireBluetoothMic(): btSessionActive 가 true 여도 API 31+ 에서 am.communicationDevice 가
     실제 이어폰(SCO/BLE)인지 다시 확인하고, 풀렸으면 setCommunicationDevice(dev) 로 다시 잡는다.
     이번에 새로 켰으면 btColdStart = true (이미 붙어 있던 턴은 대기 없이 즉시).
  ② beginListen(): cold start 면 백그라운드 스레드에서 통신 장치가 붙을 때까지(최대 850ms, 50ms 폴링)
     기다리고 +250ms 안정화 버퍼 뒤 UI 스레드로 돌아와 gen 확인 후 startListenNow() —
     이때 emit("srStart") 와 listenWithRecognizer/startWhisper 가 함께 시작된다.
  ③ listenWithRecognizer(): WhisperSpeech.bluetoothMic && existing != null 이면 cancel() 재사용 대신
     destroy() → recognizer = null → 220ms 뒤 startNewRecognizer() 로 새 인스턴스.
  ④ onError: ERROR_AUDIO / ERROR_RECOGNIZER_BUSY 면 인식기를 destroy 하고 null 로 비워
     다음 턴이 새 인스턴스로 복구되게 한다.
  ⑤ 버전 143 / 1.4.3 · index.html == assets/index.html · esprima 문법.

  python3 tests/bt_fix_v143.py [index.html 경로]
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


def const(name):
    m = re.search(r'const val %s\s*=\s*(\d+)L' % name, main_kt)
    return int(m.group(1)) if m else None


print('v143 이어폰 앞단어 잘림 · 자동모드 인식 검사 —', path)

begin = body_of(main_kt, 'private fun beginListen(')
start_now = body_of(main_kt, 'private fun startListenNow(')
acq = body_of(main_kt, 'private fun acquireBluetoothMic(')
listen = body_of(main_kt, 'private fun listenWithRecognizer(')
fresh_rec = body_of(main_kt, 'private fun startNewRecognizer(')
wait = body_of(main_kt, 'private fun waitForBluetoothCommLink(')
comm_open = body_of(main_kt, 'private fun isBluetoothCommOpen(')
err = body_of(main_kt, 'override fun onError(error: Int)')

# ======================================================================
# ① 실제 SCO 링크를 기다린 뒤에 '듣는 중'(emit srStart)
# ======================================================================
check('kt_begin_found', bool(begin) and bool(start_now), 'beginListen · startListenNow')
check('kt_begin_cold_branch', 'btColdStart' in begin, 'cold start 면 링크를 기다린다')
check('kt_begin_thread', 'Thread({' in begin and 'bt-sco-wait' in begin,
      '백그라운드 스레드에서 기다린다 (UI 를 막지 않게)')
check('kt_begin_wait_call', 'waitForBluetoothCommLink(BT_SCO_WAIT_MS)' in begin,
      '통신 장치가 붙을 때까지 폴링하는 대기 호출')
check('kt_begin_stabilize', 'Thread.sleep(BT_STABILIZE_MS)' in begin, '+250ms 안정화 버퍼')
check('kt_begin_back_to_ui', 'ui.post {' in begin, 'UI 스레드로 돌아온다')
check('kt_begin_gen_check', 'if (gen != srGeneration) return@post' in begin,
      '돌아와서 gen 확인 (취소·새 듣기면 버린다)')
check('kt_begin_order_wait_before_post',
      begin.find('waitForBluetoothCommLink') < begin.find('Thread.sleep(BT_STABILIZE_MS)')
      < begin.find('ui.post {'),
      '대기 → 안정화 → UI 복귀 순서')
check('kt_begin_acquire_first', begin.find('acquireBluetoothMic()') < begin.find('btColdStart'),
      '마이크를 켠 뒤에 cold start 를 본다')
# beginListen 은 이제 srStart 를 직접 보내지 않는다 (링크가 열린 뒤에만)
check('kt_begin_no_early_srstart', 'emit("srStart")' not in begin,
      'beginListen 에서 성급히 srStart 를 보내지 않는다')
check('kt_start_now_srstart', 'emit("srStart")' in start_now, 'startListenNow 가 srStart 를 보낸다')
check('kt_start_now_recognizer', 'listenWithRecognizer(gen, langTag, continuing, wantInterim)' in start_now,
      '링크가 열린 뒤 구글 인식기로 듣기')
check('kt_start_now_whisper', 'startWhisper(gen, langTag)' in start_now, '링크가 열린 뒤 whisper 로 듣기')
check('kt_start_now_gen', start_now.find('gen != srGeneration') < start_now.find('emit("srStart")'),
      'srStart 전에 gen 확인')
check('kt_begin_warm_no_wait', 'startListenNow(gen, langTag, continuing, wantInterim)' in begin.split('}, "bt-sco-wait").start()')[-1],
      '이미 열려 있던 턴(warm)은 기다리지 않고 바로 듣는다')

# ======================================================================
# ② acquireBluetoothMic — 통신 장치 재확인 + 다시 잡기 + cold start 표시
# ======================================================================
check('kt_acq_found', bool(acq), 'acquireBluetoothMic()')
check('kt_acq_recheck', 'am.communicationDevice' in acq or 'isBluetoothCommOpen(am)' in acq,
      'API 31+ 통신 장치를 다시 확인')
check('kt_acq_regrab', acq.find('setCommunicationDevice(dev)') > acq.find('isBluetoothCommOpen(am)'),
      '풀렸으면 setCommunicationDevice 로 다시 잡는다')
check('kt_acq_warm_guard', 'btSessionActive && WhisperSpeech.bluetoothMic && isBluetoothCommOpen(am)' in acq,
      '이미 붙어 있을 때만 대기 없이 통과')
check('kt_acq_no_bare_early_return',
      'if (btSessionActive && WhisperSpeech.bluetoothMic) return true' not in acq,
      '예전 순수 플래그 검사(플래그만 남아 마이크가 죽던 원인) 제거')
check('kt_acq_cold_flag', 'btColdStart = ok' in acq and 'btColdStart = true' in acq,
      '새로 켰으면 btColdStart (API 31+ / API <31)')
check('kt_acq_cold_reset', acq.strip().startswith('{') and acq.find('btColdStart = false') >= 0
      and acq.find('btColdStart = false') < acq.find('btPreferred'),
      '매번 cold start 를 false 로 초기화')
check('kt_acq_types', 'TYPE_BLUETOOTH_SCO' in acq and 'TYPE_BLE_HEADSET' in acq,
      'SCO · BLE 헤드셋')
check('kt_acq_bt_off', 'bluetoothEnabled()' in acq, '블루투스가 꺼져 있으면 라우팅하지 않는다')

check('kt_comm_open', bool(comm_open) and 'communicationDevice' in comm_open
      and 'isBluetoothScoOn' in comm_open,
      'isBluetoothCommOpen(): API 31+ 통신 장치 · API <31 SCO 상태')
check('kt_wait_found', bool(wait), 'waitForBluetoothCommLink()')
check('kt_wait_poll', 'BT_SCO_POLL_MS' in wait and 'Thread.sleep(BT_SCO_POLL_MS)' in wait,
      '50ms 간격 폴링')
check('kt_wait_bound', 'while (waited <= maxMs)' in wait, '최대 시간까지만 기다린다')
check('kt_wait_open', 'isBluetoothCommOpen(am)' in wait, '링크가 열렸는지 확인')

sco_wait = const('BT_SCO_WAIT_MS')
poll = const('BT_SCO_POLL_MS')
settle = const('BT_SETTLE_MS')
stab = const('BT_STABILIZE_MS')
check('kt_const_sco_wait', sco_wait == 850, 'BT_SCO_WAIT_MS = %s (850)' % sco_wait)
check('kt_const_poll', poll == 50, 'BT_SCO_POLL_MS = %s (50)' % poll)
check('kt_const_settle', settle == 220, 'BT_SETTLE_MS = %s (220 · 예전 150)' % settle)
check('kt_const_stabilize', stab == 250, 'BT_STABILIZE_MS = %s (250)' % stab)
old_settle = 'const val BT_SETTLE_MS = 150L' in main_kt
check('kt_settle_raised', not old_settle, '예전 150ms 그대로가 아니다')

# ======================================================================
# ③ 자동 모드 — 쓰던 인식기를 버리고 220ms 뒤 새로 만든다
# ======================================================================
check('kt_listen_found', bool(listen), 'listenWithRecognizer()')
check('kt_listen_bt_branch', 'existing != null && WhisperSpeech.bluetoothMic' in listen,
      '블루투스 마이크 + 쓰던 인식기일 때 분기')
check('kt_listen_destroy', 'existing.destroy()' in listen, 'cancel() 대신 destroy()')
check('kt_listen_null', 'recognizer = null' in listen, 'recognizer = null 로 비운다')
check('kt_listen_delay', '}, BT_SETTLE_MS)' in listen, '220ms 뒤')
check('kt_listen_recreate', 'startNewRecognizer(gen, intent)' in listen, '새 인스턴스로 시작')
check('kt_listen_order', listen.find('existing.destroy()') < listen.find('startNewRecognizer(gen, intent)'),
      'destroy → 새 인스턴스 순서')
check('kt_listen_no_fresh', 'var fresh' not in listen and 'if (!fresh)' not in listen,
      '예전 fresh 플래그 정리')
check('kt_reuse_path', 'r.cancel()' in listen and 'SR_REUSE_MS' in listen,
      '폰·유선 마이크는 쓰던 인식기 재사용 (90ms)')
check('kt_fresh_found', bool(fresh_rec), 'startNewRecognizer()')
check('kt_fresh_create', 'createRecognizer()' in fresh_rec, 'createRecognizer()')
check('kt_fresh_start', 'made.startListening(intent)' in fresh_rec, '새 인식기를 바로 건다')
check('kt_fresh_listener', 'made.setRecognitionListener(listenerFor(gen))' in fresh_rec,
      '새 인스턴스에 리스너')
check('kt_fresh_gen', 'gen != srGeneration' in fresh_rec, '새 인스턴스도 gen 확인')
check('kt_fresh_fallback', 'fallbackToWhisper("create_failed")' in fresh_rec,
      '생성 실패는 whisper 로')

# ======================================================================
# ④ onError — 오디오 오류면 인식기를 비운다
# ======================================================================
check('kt_err_found', bool(err), 'RecognitionListener.onError')
check('kt_err_audio', 'SpeechRecognizer.ERROR_AUDIO' in err, 'ERROR_AUDIO 처리')
check('kt_err_busy', 'SpeechRecognizer.ERROR_RECOGNIZER_BUSY' in err, 'ERROR_RECOGNIZER_BUSY 처리')
check('kt_err_destroy', 'dead?.destroy()' in err, '인식기를 destroy')
check('kt_err_null', 'recognizer = null' in err, 'recognizer = null')
check('kt_err_cleanup_first',
      err.find('ERROR_AUDIO') < err.find('srContinuing &&'),
      '이어 듣기 재시작 판단보다 먼저 정리')
check('kt_err_keeps_flow', 'emit("srError", "code" to code' in err and 'emit("srEnd")' in err,
      '오류 알림 흐름은 그대로')

# ======================================================================
# ⑤ 버전 · 파일 동일 · 문법
# ======================================================================
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 143')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.4.3')
check('ver_code_old', 'versionCode = 142' not in gradle, '예전 142 아님')
check('ver_name_old', 'versionName = "1.4.2"' not in gradle, '예전 1.4.2 아님')
check('js_footer', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.4.3')
check('js_footer_old', 'June bee Version 1.4.2' not in html, '예전 1.4.2 표기 없음')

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
