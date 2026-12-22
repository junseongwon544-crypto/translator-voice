# -*- coding: utf-8 -*-
"""v309 검사 — June bee v309 (1.0.115) ⚡ 딥그램 인식 속도·첫 음절 복원 & 짧은 단어 TTS 무음 패딩

  ① 버전 309 / 1.0.115 · v309 공지 7개 국어 맨 위 · 자산 SHA · esprima · index 4.29MB
  ② DeepgramSpeech.kt — 수동(누르고 말하기) 즉시 WebSocket 연결(manual=true → 0초)
     · 자동 대화·켜놓기·핸즈프리: WARMUP_MS 220→60 · LAZY_PREROLL_FRAMES 20→50(1,000ms)
     · 문턱 완화 NOISE_GATE_MARGIN_DB 12→6 · NORMAL_FLOOR_DB -38→-48 · EAR_FLOOR_DB_DEFAULT -42→-48
     · lazyTriggerDb 상한(LAZY_TRIGGER_CEIL_DB -44 · LAZY_EAR_CEIL_DB -40) · SCO -26 존중
     · 연결 직후 CONNECT_FULL_PCM_MS(1,200ms) 동안 실제 PCM 전송 · gateOpen 조건
  ③ MainActivity.kt — manualTurn(수동만 즉시 연결) · ds.start(..., manualTurn)
     · 짧은 단어/이어폰/블루투스 TTS 앞 250ms 무음 패딩(playSilentUtterance + QUEUE_ADD)
     · pad_ 발화는 ttsDone/ttsError 에서 거름 · playStereoWav 앞 250ms 무음 패딩 · ttsBusy 계약 유지
  ④ Python 시뮬레이션 — 무음 8초 0연결 · 조용한 목소리(-46dB) 문턱 통과 · 1초 프리롤 보존
     · 연결 직후 1.2초 실제 PCM 유지 · 수동 즉시 연결 · SCO -26dB 존중 · 소음 큰 환경 상한 · cancel
  ⑤ 회귀 점검 — v284 지연 연결·v232~v254 이어폰·v251 확신도·v278 피치·기존 콜백 15종 유지

  python3 tests/v309_deepgram_sensitivity_and_tts_pad.py
"""
import hashlib
import os
import re
import sys

import esprima

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
DEFAULT = os.path.join(ROOT, 'index.html')
path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
raw_html = open(path, encoding='utf-8').read()
html = raw_html
try:
    import v290_testlib as _v290tl
    html = _v290tl.inline_modules(html)
except Exception:
    pass
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
KT = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()
DG_KT = open(os.path.join(JAVA, 'DeepgramSpeech.kt'), encoding='utf-8').read()
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
VER = '1.0.115'
MODULES = ['v160-i18n.js', 'jb215-i18n.js', 'notices.js', 'jb215-data.js', 'help.js', 'tips.js',
           'v234-drawer.js', 'v281-hub.js', 'v238-v279.js', 'v307-polish.js', 'v308-fix.js']
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-108s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-108s %s' % (name, detail))


def mod(name):
    fp = os.path.join(ROOT, 'modules', name)
    return open(fp, encoding='utf-8').read() if os.path.exists(fp) else ''


def sha(fp):
    return hashlib.sha256(open(fp, 'rb').read()).hexdigest()


def brace_from(src, i):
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


def kt_fun(src, name):
    i = src.find('fun ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


V308 = mod('v308-fix.js')
NOTICES = mod('notices.js')

# ======================================================================
print('\n[① 버전 309 / 1.0.115 · v309 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 315 · versionName 1.0.115',
      vc is not None and int(vc.group(1)) == 315 and vn is not None and vn.group(1) == VER,
      (vc.group(1) if vc else '') + '/' + (vn.group(1) if vn else ''))
check('1.0.115 정확히 9군데(푸터 2 + appVersion 7) · 1.0.108 잔존 0 · 폴백/상수 309',
      html.count(VER) == 9 and html.count('1.0.108') == 0
      and "ver = '1.0.' + '115'" in html
      and "var V265_VERSION = '1.0.' + '115', V265_VERSION_CODE = 315;" in html
      and 'June bee Version 1.0.115' in html and mod('v160-i18n.js').count('1.0.115') == 7,
      str(html.count(VER)))
check('index.html ≤ 4,290,000B (한도 4.3MB)', len(raw_html.encode('utf-8')) <= 4290000, str(len(raw_html.encode('utf-8'))))
bad_mod = [m for m in MODULES if not os.path.exists(os.path.join(ASSETS, 'modules', m))
           or sha(os.path.join(ROOT, 'modules', m)) != sha(os.path.join(ASSETS, 'modules', m))]
check('modules/ 11개 파일(root == assets) SHA-256 전부 일치', not bad_mod, str(bad_mod))
check('assets/index.html == index.html SHA-256', sha(path) == sha(os.path.join(ASSETS, 'index.html')))
bad_m = []
for m in MODULES:
    if m == 'notices.js':
        continue
    try:
        esprima.parseScript(mod(m))
    except Exception as e:
        bad_m.append((m, str(e)[:60]))
check('esprima — 10개 모듈 문법 통과 (notices.js 는 quickjs 실행)', not bad_m, str(bad_m))
import quickjs
ctx = quickjs.Context()
ctx.eval("var window={};")
ctx.eval(NOTICES)
nb = ctx.eval("Object.keys(window.JB290_NOTICES.noticeBody).length")
check('quickjs: notices.js 실행 OK · noticeBody 7개 언어', nb == 7, str(nb))
check('v310·v309 공지 카드 7개 국어 맨 위 · v308·v307 순서 유지',
      NOTICES.count('✨ June bee v309 업데이트') == 7 and NOTICES.count('✨ June bee v311 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v315 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v311 업데이트') < NOTICES.find('✨ June bee v309 업데이트')
      < NOTICES.find('✨ June bee v308 업데이트') < NOTICES.find('✨ June bee v307 업데이트'))
cards = re.findall(r'✨ June bee v309 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v309 공지 7개 국어 · 비한국어 6개 국어 한글 0건 · 한국어에 딥그램·즉시 연결·1초 프리롤·0.25초·TTS',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['딥그램', '즉시 연결', '프리롤', '재원확보', '1.2초', '0.25초', 'TTS']),
      str(len(cards)))

# ======================================================================
print('\n[② DeepgramSpeech.kt — 수동 즉시 연결 · 자동/켜놓기/핸즈프리 완화]')
# ======================================================================
RS = kt_fun(DG_KT, 'runSession')
START = kt_fun(DG_KT, 'start')
check('runSession · start 추출', len(RS) > 5000 and 'manual: Boolean = false' in START, '%d' % len(RS))
check('Session · manual 필드 추가 · start(..., manual) → Session(..., manual = manual)',
      'val manual: Boolean = false' in DG_KT
      and 'manual: Boolean = false' in START
      and 'keepMode = keepListenOn && !earphoneMode, manual = manual)' in START)
check('수동 즉시 연결 블록 — if (s.manual) { streamsOpened = true · connectStarted · openStreamsNow() }',
      'if (s.manual) {' in RS
      and 'connectHoldUntilMs = CONNECT_FULL_PCM_MS' in RS
      and '실시간 스트리밍 시작(수동 즉시 연결)' in RS)
_man = RS.find('if (s.manual) {')
_man_open = RS.find('val created = openStreamsNow()', _man)
_man_log = RS.find('수동 즉시 연결', _man_open)
check('수동 즉시 연결은 세션 시작 직후(루프 전) — openStreamsNow() 가 루프·lazyTrigger 분기보다 앞',
      0 <= _man < _man_open < _man_log < RS.find('while (true)'),
      '%d,%d,%d' % (_man, _man_open, _man_log))
check('[v315 원복] 상수 — WARMUP_MS 220L · LAZY_PREROLL_FRAMES 20(400ms) · NOISE_GATE_MARGIN_DB 12.0 · NORMAL_FLOOR_DB -38.0',
      'private const val WARMUP_MS = 220L' in DG_KT
      and 'private const val LAZY_PREROLL_FRAMES = 20' in DG_KT
      and 'private const val LAZY_PREROLL_MS = LAZY_PREROLL_FRAMES * 20' in DG_KT
      and 'private const val NOISE_GATE_MARGIN_DB = 12.0' in DG_KT
      and 'private const val NORMAL_FLOOR_DB = -38.0' in DG_KT
      and 'private const val WARMUP_MS = 60L' not in DG_KT
      and 'private const val LAZY_PREROLL_FRAMES = 50' not in DG_KT)
check('[v315 원복] 이어폰 기본 문턱 -42 · SCO -26 고정값은 그대로 존중',
      'private const val EAR_FLOOR_DB_DEFAULT = -42.0' in DG_KT
      and 'private const val SCO_FIXED_FLOOR_DB = -26.0' in DG_KT
      and 'private const val LAZY_EAR_MARGIN_DB = 4.0' in DG_KT
      and 'private const val LAZY_EAR_FLOOR_DB = -54.0' in DG_KT)
check('[v315 원복] 상한 상수 제거(LAZY_TRIGGER_CEIL_DB · LAZY_EAR_CEIL_DB) · CONNECT_FULL_PCM_MS 0L',
      'private const val LAZY_TRIGGER_CEIL_DB' not in DG_KT
      and 'private const val LAZY_EAR_CEIL_DB' not in DG_KT
      and 'private const val CONNECT_FULL_PCM_MS = 0L' in DG_KT)
check('gateFloorDb — 이어폰 earFloorCfg / 일반 max(noiseDb+12, -38) · loudNow = db > gateFloorDb 유지 (v315 원복)',
      'val gateFloorDb = if (s.earphone) earFloorCfg\n                                  else maxOf(noiseDb + NOISE_GATE_MARGIN_DB, NORMAL_FLOOR_DB)' in RS
      and 'val loudNow = db > gateFloorDb' in RS)
check('[v315 원복] lazyTriggerDb — forceRaw/일반 gateFloorDb · softGateOn gateFloorDb · s.earphone max(noiseDb+4,-54) · else gateFloorDb',
      'val lazyTriggerDb = when {' in RS
      and 'forceRaw -> maxOf(noiseDb + NOISE_GATE_MARGIN_DB, NORMAL_FLOOR_DB)' in RS
      and 'softGateOn -> gateFloorDb' in RS
      and 's.earphone -> maxOf(noiseDb + LAZY_EAR_MARGIN_DB, LAZY_EAR_FLOOR_DB)' in RS
      and 'else -> gateFloorDb' in RS)
check('지연 연결 분기 유지 — if (!streamsOpened) { if (!warmedUp || db <= lazyTriggerDb) { 프리롤(20프레임) } else { 연결 } }',
      'if (!streamsOpened) {' in RS
      and 'if (!warmedUp || db <= lazyTriggerDb) {' in RS
      and 'while (preRoll.size >= LAZY_PREROLL_FRAMES) preRoll.removeFirst()' in RS)
check('연결 순간 connectHoldUntilMs = elapsedMs + CONNECT_FULL_PCM_MS 설정',
      'connectHoldUntilMs = elapsedMs + CONNECT_FULL_PCM_MS' in RS)
check('gateOpen 조건에 연결 직후 실제 PCM 유지(elapsedMs <= connectHoldUntilMs) 추가',
      'val gateOpen = speechFound || loudNow || elapsedMs <= gateHoldUntilMs || elapsedMs <= connectHoldUntilMs' in RS)
check('[v315 원복] 수동 즉시 연결은 유지하되 워밍업 중에는 프리롤에만 모은다 — !warmedUp 안 s.manual 분기 없음',
      'if (s.manual) {\n            streamsOpened = true' in RS
      and 'while (preRoll.size >= PREROLL_FRAMES) preRoll.removeFirst()' in RS[RS.find('} else if (!warmedUp) {'):RS.find('} else {\n                        // v234')]
      and 'if (s.manual) {' not in RS[RS.find('} else if (!warmedUp) {'):RS.find('} else {\n                        // v234')])
check('endpointing·무음 대기 확인 — DEFAULT_SILENCE_MS 700 · NORMAL_MIN 1500 · KEEP 1300 · EAR 1300~1600 유지',
      'const val DEFAULT_SILENCE_MS = 700' in DG_KT
      and 'const val NORMAL_MIN_ENDPOINTING_MS = 1500L' in DG_KT
      and 'const val KEEP_ENDPOINT_DEFAULT_MS = 1300' in DG_KT
      and 'private const val EARPHONE_MIN_ENDPOINTING_MS = 1300L' in DG_KT
      and 'private const val EARPHONE_DEFAULT_ENDPOINTING_MS = 1600L' in DG_KT
      and 'private const val NO_SPEECH_MAX_MS = 8_000L' in DG_KT)
check('콜백 15종·이어폰 듀얼·SCO·확신도·피치 그대로',
      'private const val EAR_VOICED_DB = -54.0' in DG_KT and 'private const val PREROLL_FRAMES = 15' in DG_KT
      and 'private const val GATE_HANGOVER_MS = 600L' in DG_KT
      and 'val speechOk = strictSpeechOk || (s.earphone && dgHeard)' in RS
      and 'PitchTail.directionFrames(recentPcm, SAMPLE_RATE)' in RS
      and 'fun onConfidence(lowWords: List<String>) {}' in DG_KT)

# ======================================================================
print('\n[③ MainActivity.kt — manualTurn · 짧은 단어 TTS 0.25초 무음 패딩]')
# ======================================================================
SD = KT[KT.find('private fun startDeepgram(gen: Int, langTag: String)'):KT.find('ds.start(key, langTag')]
check('manualTurn — v314: 자동 대화까지 즉시 연결(!autoQuiet 제거): !earphoneMode && !keepListenActive && !tutorListenActive',
      'val manualTurn = !earphoneMode && !keepListenActive && !tutorListenActive' in SD
      and 'val manualTurn = !earphoneMode && !keepListenActive && !tutorListenActive && !autoQuiet' not in SD)
check('ds.start(...) 호출부에 manualTurn 전달 · 기존 Callback 인자는 그대로',
      'ds.start(key, langTag, object : DeepgramSpeech.Callback' in KT
      and '}, silenceMs, DeepgramSpeech.DEFAULT_MAX_MS, manualTurn)' in KT)
check('TTS 상수 — TTS_PAD_MS 250 · TTS_PAD_SHORT_LEN 15 (v314: 폰 스피커에는 쓰지 않음)',
      'const val TTS_PAD_MS = 250' in KT and 'const val TTS_PAD_SHORT_LEN = 15' in KT)
DOSP = kt_fun(KT, 'doSpeak')
check('doSpeak — v314 padNeeded(earphoneMode · 블루투스 출력만) · 폰 스피커는 짧은 단어도 무음 패딩 없이 바로 speak',
      'val padNeeded = earphoneMode || hasBluetoothAudioOutput()' in DOSP
      and 'text.trim().length <= TTS_PAD_SHORT_LEN' not in DOSP)
check('doSpeak — playSilentUtterance(250ms, QUEUE_FLUSH, "pad_$id") 뒤 본문 speak QUEUE_ADD',
      'engine.playSilentUtterance(TTS_PAD_MS.toLong(), TextToSpeech.QUEUE_FLUSH, "pad_$id")' in DOSP
      and 'engine.speak(text, TextToSpeech.QUEUE_ADD, params, id)' in DOSP
      and 'engine.speak(text, TextToSpeech.QUEUE_FLUSH, params, id)' in DOSP)
check('hasBluetoothAudioOutput — A2DP·SCO·BLE_HEADSET·BLE_SPEAKER 출력 확인 함수',
      'private fun hasBluetoothAudioOutput(): Boolean' in KT
      and 'AudioDeviceInfo.TYPE_BLUETOOTH_A2DP' in kt_fun(KT, 'hasBluetoothAudioOutput'))
check('UtteranceProgressListener — pad_ 발화는 onDone/onError 3곳 모두에서 거름 (ttsDone 조기 발생 방지)',
      KT.count('utteranceId.startsWith("pad_")') == 3
      and KT.count('utteranceId.startsWith("syn_")') == 3)
check('ttsBusy / ttsDone / ttsError 계약 유지 — speak() 가 ttsBusy=true · emit("ttsDone", "id" to utteranceId) · finishTtsSession 경로 그대로',
      'ttsBusy = true' in KT and 'emit("ttsDone", "id" to utteranceId)' in KT
      and 'emit("ttsError", "id" to utteranceId' in KT)
PSW = kt_fun(KT, 'playStereoWav')
check('playStereoWav — WAV PCM 앞 250ms 무음 패딩(padFrames = sampleRate * TTS_PAD_MS / 1000)',
      'val padFrames = wav.sampleRate * TTS_PAD_MS / 1000' in PSW
      and 'val out = ShortArray((frames + padFrames) * 2)' in PSW
      and 'val di = (i + padFrames) * 2' in PSW
      and 'out[di] =' in PSW and 'out[di + 1] =' in PSW)

# ======================================================================
print('\n[④ Python 시뮬레이션 — v309 지연 연결·문턱·프리롤·연결 직후 PCM 유지]')
# ======================================================================
WARMUP_MS = 220
FRAME_MS = 20
NO_SPEECH_MAX_MS = 8000
NOISE_FLOOR_MAX_DB = -50.0
NOISE_MARGIN_DB = 10.0
NOISE_GATE_MARGIN_DB = 12.0
NORMAL_FLOOR_DB = -38.0
EAR_VOICED_DB = -54.0
LAZY_EAR_MARGIN_DB = 4.0
LAZY_EAR_FLOOR_DB = -54.0
LAZY_PREROLL_FRAMES = 20
PREROLL_FRAMES = 15
GATE_HANGOVER_MS = 600
CONNECT_FULL_PCM_MS = 0
VOICED_DB = -40.0
NOISE_CLAMP_UNTIL_MS = WARMUP_MS + 1500


def simulate(dbs, earphone=False, soft_gate_on=True, ear_floor_cfg=-42.0, force_raw=False,
             manual=False, stop_at=None):
    """DeepgramSpeech.kt v309 runSession 지연 연결·게이트를 그대로 옮긴 모델."""
    elapsed = 0
    noise_db = -62.0
    noise_seeded = False
    warmed_up = False
    warmup = []
    streams_opened = False
    opened_at = None
    pre_roll = []
    sent = []
    gate_hold = -1
    connect_hold = 0
    speech_found = False
    voiced_run = 0
    last_voiced = 0
    gate_floor = 0.0
    trigger_db = 0.0
    conns = 0
    if manual:
        streams_opened = True
        opened_at = 0
        connect_hold = CONNECT_FULL_PCM_MS
        conns = 1
    for idx, db in enumerate(dbs):
        if stop_at is not None and idx >= stop_at:
            return dict(connections=conns, opened_frame=opened_at, sent=sent, result='cancelled')
        elapsed += FRAME_MS
        gate_floor = ear_floor_cfg if earphone else max(noise_db + NOISE_GATE_MARGIN_DB, NORMAL_FLOOR_DB)
        loud_now = db > gate_floor
        if force_raw:
            trigger_db = max(noise_db + NOISE_GATE_MARGIN_DB, NORMAL_FLOOR_DB)
        elif soft_gate_on:
            trigger_db = gate_floor
        elif earphone:
            trigger_db = max(noise_db + LAZY_EAR_MARGIN_DB, LAZY_EAR_FLOOR_DB)
        else:
            trigger_db = gate_floor
        if not streams_opened:
            if (not warmed_up) or db <= trigger_db:
                while len(pre_roll) >= LAZY_PREROLL_FRAMES:
                    pre_roll.pop(0)
                pre_roll.append(idx)
            else:
                streams_opened = True
                opened_at = idx
                connect_hold = elapsed + CONNECT_FULL_PCM_MS
                conns += 1
        if streams_opened:
            if not soft_gate_on:
                if pre_roll:
                    sent.extend(pre_roll)
                    pre_roll.clear()
                sent.append(idx)
            elif force_raw:
                if pre_roll:
                    sent.extend(pre_roll)
                    pre_roll.clear()
                sent.append(idx)
            elif not warmed_up:
                while len(pre_roll) >= PREROLL_FRAMES:
                    pre_roll.pop(0)
                pre_roll.append(idx)
            else:
                if loud_now:
                    gate_hold = elapsed + GATE_HANGOVER_MS
                gate_open = speech_found or loud_now or elapsed <= gate_hold or elapsed <= connect_hold
                if gate_open:
                    if pre_roll:
                        sent.extend(pre_roll)
                        pre_roll.clear()
                    sent.append(idx)
                else:
                    while len(pre_roll) >= PREROLL_FRAMES:
                        pre_roll.pop(0)
                    pre_roll.append(idx)
        if not warmed_up:
            warmup.append(db)
            if not noise_seeded:
                noise_db = db
                noise_seeded = True
            elif db < noise_db:
                noise_db = db
            if elapsed >= WARMUP_MS:
                warmed_up = True
                if noise_db > NOISE_FLOOR_MAX_DB:
                    noise_db = NOISE_FLOOR_MAX_DB
            if elapsed >= NO_SPEECH_MAX_MS:
                break
            continue
        voiced_frame = db > noise_db + NOISE_MARGIN_DB and db > (EAR_VOICED_DB if earphone else VOICED_DB)
        if voiced_frame:
            if not speech_found:
                voiced_run += 1
                if voiced_run >= 3:
                    speech_found = True
            last_voiced = elapsed
        else:
            voiced_run = 0
            if not speech_found:
                noise_db = noise_db * 0.6 + db * 0.4 if db < noise_db else noise_db * 0.95 + db * 0.05
                if elapsed < NOISE_CLAMP_UNTIL_MS and noise_db > NOISE_FLOOR_MAX_DB:
                    noise_db = NOISE_FLOOR_MAX_DB
        if not speech_found and elapsed >= NO_SPEECH_MAX_MS:
            break
        if speech_found and elapsed - last_voiced >= 1300:
            return dict(connections=conns, opened_frame=opened_at, sent=sent, result='utterance_end')
    return dict(connections=conns, opened_frame=opened_at, sent=sent,
                result='speech' if speech_found else 'no_speech')


# ① 무음 8초 → 연결 0건
r = simulate([-62.0] * (8000 // 20))
check('시뮬: 무음 8초 대기 → WebSocket 연결 0건 · onNoSpeech (과금 0원 유지)',
      r['connections'] == 0 and r['opened_frame'] is None and r['result'] == 'no_speech', str(r['result']))
# ② [v315 원복] 조용한 목소리(-46dB) — v315 문턱(-38dB) 아래라 연결하지 않는다 (v309 -48dB 완화 원복)
r = simulate([-62.0] * 10 + [-46.0] * 60 + [-62.0] * 100)
check('시뮬: 조용한 목소리 -46dB — v315 문턱(-38dB) 아래로 연결 0건 (v309 완화 원복)', r['connections'] == 0, 'conn=%s' % r['connections'])
r = simulate([-62.0] * 11 + [-30.0] * 60 + [-62.0] * 100)
check('시뮬: -30dB 말소리는 v315 문턱(-38dB)을 넘어 발화 순간(11번) 연결', r['connections'] == 1 and r['opened_frame'] == 11, 'opened=%s' % r['opened_frame'])
# ③ 첫 발화 순간 연결 + 400ms 프리롤
dbs = [-62.0] * 80 + [-25.0] * 60 + [-62.0] * 100
r = simulate(dbs)
check('시뮬: 1.6초 침묵 뒤 발화 — 발화 순간(80번) 연결 · 프리롤 최근 20프레임(60..79, 400ms) 전송',
      r['connections'] == 1 and r['opened_frame'] == 80 and r['sent'][0] == 60
      and r['sent'][:21] == list(range(60, 81)) and len(r['sent']) == len(set(r['sent'])),
      'opened=%s first=%s n=%d' % (r['opened_frame'], r['sent'][0] if r['sent'] else None, len(r['sent'])))
check('시뮬: 워밍업(220ms = 11프레임) 뒤 첫 발화 시 즉시 연결 — 프리롤도 처음부터 보존',
      simulate([-62.0] * 11 + [-25.0] * 60 + [-62.0] * 100)['opened_frame'] == 11
      and simulate([-62.0] * 11 + [-25.0] * 60 + [-62.0] * 100)['sent'][:12] == list(range(12)))
# ④ [v315 원복] 연결 직후 강제 개방(1.2초) 없음 — CONNECT_FULL_PCM_MS 0L · 소리가 떨어지면 행오버(600ms) 뒤 게이트가 닫힌다
dbs = [-62.0] * 11 + [-25.0] * 2 + [-62.0] * 100   # 발화 2프레임(40ms) 뒤 조용 (speech_found 전)
r = simulate(dbs)
check('시뮬: 연결 직후에도 강제 개방 없음 — 행오버(600ms)가 끝나면 게이트가 닫힌다 (v309 1.2초 강제 전송 원복)',
      r['connections'] == 1 and r['opened_frame'] == 11 and 42 in r['sent'] and 43 not in r['sent'],
      'opened=%s last=%s' % (r['opened_frame'], r['sent'][-1] if r['sent'] else None))
# ⑤ [v315 원복] 수동 모드 — 세션 시작 즉시(0초) 연결은 유지 · 워밍업 중에는 프리롤에만 모으고 게이트(-38dB/12dB) 적용
dbs = [-62.0] * 100 + [-25.0] * 60 + [-62.0] * 100
r = simulate(dbs, manual=True)
check('시뮬: 수동(누르고 말하기) — 0프레임 즉시 연결 유지 · 침묵은 보내지 않고 발화 순간 프리롤(15프레임 85..99)+현재 전송',
      r['connections'] == 1 and r['opened_frame'] == 0 and r['sent'][0] == 85
      and r['sent'][:16] == list(range(85, 101)) and 0 not in r['sent'],
      'opened=%s first=%s' % (r['opened_frame'], r['sent'][0] if r['sent'] else None))
# ⑥ 이어폰 일반 기본 -42dB — -46dB 연결 안 됨, -40dB 연결
r = simulate([-62.0] * 11 + [-46.0] * 60 + [-62.0] * 100, earphone=True, soft_gate_on=True, ear_floor_cfg=-42.0)
check('시뮬: 이어폰 일반(기본 -42dB) — -46dB 는 문턱 아래로 연결 안 됨', r['connections'] == 0)
r = simulate([-62.0] * 11 + [-40.0] * 60 + [-62.0] * 100, earphone=True, soft_gate_on=True, ear_floor_cfg=-42.0)
check('시뮬: 이어폰 일반(기본 -42dB) — -40dB 말소리에 연결', r['connections'] == 1 and r['opened_frame'] == 11)
r = simulate([-62.0] * (8000 // 20), earphone=True, soft_gate_on=False)
check('시뮬: 이어폰 !softGateOn 무음 8초 → 연결 0건', r['connections'] == 0 and r['result'] == 'no_speech')
r = simulate([-62.0] * 11 + [-40.0] * 60 + [-62.0] * 100, earphone=True, soft_gate_on=False)
check('시뮬: 이어폰 !softGateOn — -40dB 작은 목소리에 연결', r['connections'] == 1 and r['opened_frame'] == 11)
# ⑦ SCO 주머니 -26dB 존중
r = simulate([-62.0] * 11 + [-30.0] * 60 + [-62.0] * 100, earphone=True, soft_gate_on=True, ear_floor_cfg=-26.0)
check('시뮬: 👖 SCO 주머니 모드(-26dB) — -30dB 는 문턱 아래로 연결 안 됨 (설정 존중)', r['connections'] == 0)
r = simulate([-62.0] * 11 + [-20.0] * 60 + [-62.0] * 100, earphone=True, soft_gate_on=True, ear_floor_cfg=-26.0)
check('시뮬: 👖 SCO 주머니 모드(-26dB) — -20dB 에 연결', r['connections'] == 1 and r['opened_frame'] == 11)
# ⑧ [v315 원복] 시끄러운 길(-45dB) — 완화 상한(-44dB) 제거로 문턱(-38dB) 위 소리만 열린다
r = simulate([-45.0] * 300 + [-42.0] * 60 + [-45.0] * 100, earphone=False, soft_gate_on=True)
check('시뮬: 주변 소음 -45dB → 문턱 -38dB · -42dB 말은 열리지 않는다 (v309 상한 -44dB 원복)', r['connections'] == 0)
r = simulate([-45.0] * 300 + [-30.0] * 60 + [-45.0] * 100, earphone=False, soft_gate_on=True)
check('시뮬: 주변 소음 -45dB 에서도 -30dB 말소리는 문턱(-38dB)을 넘어 연결', r['connections'] == 1 and r['opened_frame'] == 300,
      'opened=%s' % r['opened_frame'])
# ⑨ cancel — 무음 중 3초 종료 0건 (자동/켜놓기), 수동은 즉시 연결 후 cancel 도 정상
r = simulate([-62.0] * 400, stop_at=150)
check('시뮬: 자동/켜놓기 무음 대기 중 cancel(3초) → 연결 0건', r['connections'] == 0 and r['result'] == 'cancelled')
r = simulate([-62.0] * 400, manual=True, stop_at=150)
check('시뮬: 수동 즉시 연결 뒤 cancel(3초) → 연결 1건 후 cancelled', r['connections'] == 1 and r['result'] == 'cancelled')
# ⑩ SCO 무음 폴백 뒤 forceRaw — 폰 마이크 문턱
r = simulate([-62.0] * 11 + [-30.0] * 60 + [-62.0] * 100, earphone=True, soft_gate_on=True,
             ear_floor_cfg=-26.0, force_raw=True)
check('시뮬: SCO 무음 폴백 뒤(forceRaw) — 폰 마이크 문턱으로 -30dB 말소리에 연결',
      r['connections'] == 1 and r['opened_frame'] == 11)

print('\n' + '=' * 70)
if fails:
    print('FAILED %d / %d:' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('v309 %d개 검사 전부 통과 ✅' % checks[0])
print('ALL_PASS')
