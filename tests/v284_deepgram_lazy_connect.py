# -*- coding: utf-8 -*-
"""v284 검사 — June bee v284 (1.0.153) ⚡ Deepgram 무음 대기 과금 차단 (Lazy WebSocket Connect)

  ① 버전 284 / 1.0.153 · 최상단 ⚡ June bee v284 공지 7개 국어 · 문법 · assets 바이트 일치
  ② DeepgramSpeech.kt — 지연 WebSocket 연결: 말소리가 감지되기 전에는 openStreamsNow() 를 부르지 않는다
     (WARMUP_MS 방 소음 측정 · preRoll 400ms 저장만 하고 연결 0건 → 무음 대기 과금 0원)
  ③ 첫 음절 보존 — 말소리 감지 순간 연결 + preRoll 플러시 → 현재 프레임 순서로 전송 (pending 큐로 핸드셰이크 중 오디오 보존)
  ④ Python 시뮬레이션 — 무음 대기 8초 0연결 / 발화 순간 연결·프리롤 순서 / 이어폰 !softGateOn 문턱 / SCO / cancel
  ⑤ 이어폰 듀얼 스트림 · SCO 폴백·워치독 · 기존 콜백·v232~v254 동작 그대로

  python3 tests/v284_deepgram_lazy_connect.py [index.html 경로]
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
GRADLE = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')
GRADLE_TXT = open(GRADLE, encoding='utf-8').read() if os.path.exists(GRADLE) else ''
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
DG_KT = open(os.path.join(JAVA, 'DeepgramSpeech.kt'), encoding='utf-8').read()
MAIN_KT = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-100s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-100s %s' % (name, detail))


def cut(a, b, src):
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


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


def nocomment(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    return re.sub(r'//[^\n]*', '', s)


print('v284 June bee 검사 —', path)

# ======================================================================
print('\n[① 버전 · 공지 · 문법 · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 353 · versionName 1.0.153',
      vc is not None and int(vc.group(1)) == 353 and vn is not None and vn.group(1) == '1.0.153',
      (vc.group(1) if vc else '') + ' / ' + (vn.group(1) if vn else ''))
check('1.0.153 정확히 9군데 · 1.0.83 잔존 0 · 폴백/상수 284',
      html.count('1.0.153') == 9 and html.count('1.0.83') == 0
      and "ver = '1.0.' + '153'" in html and "var V265_VERSION = '1.0.' + '153', V265_VERSION_CODE = 353;" in html,
      str(html.count('1.0.153')))
cards = re.findall(r'⚡ June bee v284 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('⚡ v284 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 지연 연결·과금 0원·프리롤·첫 음절·이어폰 안내',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['무음 대기 과금 0원', '지연 연결', '0건', '0.4초', '프리롤', '첫 음절',
                                      '이어폰', '듀얼 스트림', 'SCO', '켜놓기']),
      str(len(cards)))
check('🍽️ v285 공지가 각 언어 맨 위 · 그 아래 v284·v283·v282 유지 · v285 7개',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v353 " % lg) in html for lg in LANGS[1:])
      and "noticeBody:{ko:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v353 업데이트" in html
      and html.count('🍽️ June bee v285 ') == 7 and html.count('⚡ June bee v284 ') == 7 and html.count('✨ June bee v283 ') == 7
      and html.count('✨ June bee v282 ') == 7
      and html.find('🍽️ June bee v285 ') < html.find('⚡ June bee v284 ') < html.find('✨ June bee v283 ') < html.find('✨ June bee v282 '))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:  # noqa: BLE001
        ok_js, err = False, 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 모든 <script> 문법 통과 (%d블록)' % len(blocks_js), ok_js, err)
check('assets/index.html == index.html 바이트 일치',
      os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# ======================================================================
print('\n[② DeepgramSpeech.kt — 지연 WebSocket 연결 (Lazy Connect) · 무음 대기 0연결]')
# ======================================================================
RS = kt_fun(DG_KT, 'runSession')
OPEN = kt_fun(DG_KT, 'openStreamsNow')
check('runSession · openStreamsNow 추출', len(RS) > 5000 and len(OPEN) > 300, '%d / %d' % (len(RS), len(OPEN)))
check('httpClient.newWebSocket 은 파일에 딱 1곳 — openStreamsNow() 안에서만 호출',
      DG_KT.count('httpClient.newWebSocket(') == 1 and 'httpClient.newWebSocket(request, StreamListener(s, st))' in OPEN)
# runSession 에서 httpClient.newWebSocket 직접 호출 없음 (openStreamsNow 안에서만)
rs_no_open = RS.replace(OPEN, '')
check('runSession 안에서 직접 newWebSocket 을 열지 않는다 (openStreamsNow 안에서만)',
      'httpClient.newWebSocket' not in rs_no_open and 'openStreamsNow()' in RS)
check('streamsOpened=false 로 시작 · connectStarted=0L 로 시작 (열기 전에는 타임아웃 기준 시각 없음)',
      'var streamsOpened = false' in RS and 'var connectStarted = 0L' in RS
      and 'val connectStarted = System.currentTimeMillis()' not in DG_KT)
check('연결 전 분기 — if (!streamsOpened) { if (!warmedUp || db <= lazyTriggerDb) { 프리롤만 쌓음 } else { 연결 } }',
      'if (!streamsOpened) {' in RS
      and 'if (!warmedUp || db <= lazyTriggerDb) {' in RS
      and 'while (preRoll.size >= LAZY_PREROLL_FRAMES) preRoll.removeFirst()' in RS
      and 'preRoll.addLast(bytes)' in RS)
_l = RS.find('if (!streamsOpened) {')
_buf = RS.find('while (preRoll.size >= LAZY_PREROLL_FRAMES) preRoll.removeFirst()', _l)
_else = RS.find('streamsOpened = true', _buf)
_conn = RS.find('val created = openStreamsNow()', _else)
_log = RS.find('실시간 스트리밍 시작(지연 연결)', _conn)
check('말소리 감지 순간에만 연결 — 프리롤 버퍼 분기 뒤 else 에서 streamsOpened=true → openStreamsNow()',
      0 <= _l < _buf < _else < _conn < _log,
      '%d,%d,%d,%d,%d' % (_l, _buf, _else, _conn, _log))
check('전송 블록 전체가 if (streamsOpened) { … } 안 — 연결 전에는 sendAudio 자체를 하지 않는다',
      'if (streamsOpened) {' in RS and RS.find('if (streamsOpened) {', _conn if _conn > 0 else 0) > 0
      and 'if (!softGateOn) {' in RS
      and rs_no_open.find('if (streamsOpened) {') < rs_no_open.find('if (!softGateOn) {') < rs_no_open.find('for (st in streams) sendAudio(s, st, bytes)'))
check('연결 못 열면(created==0) 바로 break → 아래 allFailed 경로로 onError·onEnd (프리롤/루프 계속 안 함)',
      'if (created == 0) {' in RS and 'break' in RS[_conn:_conn + 400])
check('핸드셰이크 타임아웃은 streamsOpened 일 때만 — 열기 전에는 재지 않는다',
      'if (streamsOpened) {' in RS
      and 'if (!s.anyOpen() && System.currentTimeMillis() - connectStarted > CONNECT_TIMEOUT_MS)' in RS
      and RS.find('if (streamsOpened) {') < RS.find('if (!s.anyOpen() && System.currentTimeMillis() - connectStarted > CONNECT_TIMEOUT_MS)'))
check('커넥트 타임아웃 상수 유지 CONNECT_TIMEOUT_MS = 5000 · allFailed 시 onError → 구글 인식기 폴백 그대로',
      'private const val CONNECT_TIMEOUT_MS = 5000' in DG_KT
      and 'callback.onError(s.firstFailCode(), s.firstFailMessage())' in RS)
# constants
check('프리롤 상수 — LAZY_PREROLL_FRAMES 50 · LAZY_PREROLL_MS = LAZY_PREROLL_FRAMES * 20 (=1,000ms ≥ 350ms ≥ 기존 300ms) [v309: 20→50]',
      'private const val LAZY_PREROLL_FRAMES = 50' in DG_KT
      and 'private const val LAZY_PREROLL_MS = LAZY_PREROLL_FRAMES * 20' in DG_KT
      and 'private const val PREROLL_FRAMES = 15' in DG_KT
      and 50 * 20 >= 350 and 50 >= 15)
check('이어폰 !softGateOn 최소 로컬 문턱 상수 — LAZY_EAR_MARGIN_DB 4.0 · LAZY_EAR_FLOOR_DB -54.0',
      'private const val LAZY_EAR_MARGIN_DB = 4.0' in DG_KT
      and 'private const val LAZY_EAR_FLOOR_DB = -54.0' in DG_KT)
check('감지 문턱 — gateFloorDb = 이어폰 earFloorCfg / 일반 max(noiseDb+12, -38) · loudNow = db > gateFloorDb',
      'val gateFloorDb = if (s.earphone) earFloorCfg\n                                  else maxOf(noiseDb + NOISE_GATE_MARGIN_DB, NORMAL_FLOOR_DB)' in RS
      and 'val loudNow = db > gateFloorDb' in RS)
check('lazyTriggerDb — v309 forceRaw/일반 상한(LAZY_TRIGGER_CEIL_DB) · softGateOn 이어폰 설정 문턱 그대로 · !softGateOn 상한(LAZY_EAR_CEIL_DB)',
      'val lazyTriggerDb = when {' in RS
      and 'forceRaw -> minOf(maxOf(noiseDb + NOISE_GATE_MARGIN_DB, NORMAL_FLOOR_DB), LAZY_TRIGGER_CEIL_DB)' in RS
      and 'softGateOn -> if (s.earphone) gateFloorDb else minOf(gateFloorDb, LAZY_TRIGGER_CEIL_DB)' in RS
      and 's.earphone -> minOf(maxOf(noiseDb + LAZY_EAR_MARGIN_DB, LAZY_EAR_FLOOR_DB), LAZY_EAR_CEIL_DB)' in RS)
check('WARMUP_MS 60ms(v309: 220→60) 방 소음 측정 뒤 연결 · 워밍업 중에는 (수동 제외) 연결하지 않는다 (lazyTrigger 는 warmedUp 뒤에만)',
      'private const val WARMUP_MS = 60L' in DG_KT
      and 'if (!warmedUp || db <= lazyTriggerDb) {' in RS
      and 'warmedUp = true' in RS)
check('무음 8초(NO_SPEECH_MAX_MS 8000) 종료 → 소켓 없이 onNoSpeech·onEnd (cancel() 도 ws null 안전)',
      'private const val NO_SPEECH_MAX_MS = 8_000L' in DG_KT
      and 'if (!speechFound && elapsedMs >= NO_SPEECH_MAX_MS) break' in RS
      and 'callback.onNoSpeech()' in RS and 'callback.onEnd()' in RS
      and 'val ws = st.ws ?: continue' in kt_fun(DG_KT, 'closeWebSocket')
      and 'st.ws?.cancel()' in kt_fun(DG_KT, 'cancel'))
check('cancel() · stop() · isRunning 그대로 · s.streams = streams 는 연결 전에 이미 설정',
      'fun stop()' in DG_KT and 's.stopRequested = true' in DG_KT
      and 'fun cancel()' in DG_KT and 'w.join(150)' in DG_KT and 'releaseRecorder()' in DG_KT
      and 'val isRunning' in DG_KT
      and RS.find('s.streams = streams') < RS.find('fun openStreamsNow()'))
check('헤더 주석에 v284 Lazy WebSocket Connect · 무음 대기 과금 0원 설명',
      'v284: ⚡ 무음 대기 과금 차단 (Lazy WebSocket Connect)' in DG_KT
      and '연결 0건 = 과금 0원' in DG_KT)

# ======================================================================
print('\n[③ 첫 음절 보존 — 프리롤 플러시 → 현재 프레임 순서 · pending 큐 유지]')
# ======================================================================
FLUSH = 'while (preRoll.isNotEmpty()) {\n                            val chunk = preRoll.removeFirst()\n                            for (st in streams) sendAudio(s, st, chunk)\n                        }'
check('프리롤 플러시 블록 (while preRoll.isNotEmpty · removeFirst · sendAudio chunk) 유지',
      FLUSH in RS)
_g = RS.find('} else {\n                        // v234 일반 자동 대화 모드')
_gate = RS[_g:] if _g >= 0 else ''
check('게이트 분기 — gateOpen 이면 프리롤 플러시 먼저, 그다음 현재 프레임 bytes (첫 음절 보존)',
      _g > 0 and _gate.find('while (preRoll.isNotEmpty())') >= 0
      and _gate.find('for (st in streams) sendAudio(s, st, chunk)') < _gate.find('for (st in streams) sendAudio(s, st, bytes)'))
_a = RS.find('if (!softGateOn) {')
_b = RS.find('} else if (forceRaw) {', _a)
_c = RS.find('} else if (!warmedUp) {', _b)
sec_soft = RS[_a:_b] if _a >= 0 and _b > _a else ''
sec_raw = RS[_b:_c] if _b >= 0 and _c > _b else ''
check('이어폰 !softGateOn 분기 — 프리롤 플러시 뒤 실제 PCM 그대로 전송 (v232 유지)',
      sec_soft.count('while (preRoll.isNotEmpty())') == 1
      and sec_soft.find('while (preRoll.isNotEmpty())') < sec_soft.find('for (st in streams) sendAudio(s, st, bytes)')
      and 'for (st in streams) sendAudio(s, st, bytes)' in sec_soft)
check('forceRaw (SCO 무음 폴백 뒤) 분기 — 프리롤 플러시 뒤 실제 PCM 그대로 전송 (v241 유지)',
      sec_raw.count('while (preRoll.isNotEmpty())') == 1
      and sec_raw.find('while (preRoll.isNotEmpty())') < sec_raw.find('for (st in streams) sendAudio(s, st, bytes)')
      and 'for (st in streams) sendAudio(s, st, bytes)' in sec_raw)
_warm = RS[RS.find('} else if (!warmedUp) {'):RS.find('} else {\n                        // v234')]
check('워밍업 중에는 수동(즉시 연결)만 실제 PCM 전송 · 자동/켜놓기/핸즈프리는 프리롤에만 모은다 (v309)',
      '} else if (!warmedUp) {' in RS
      and 'if (s.manual) {' in _warm
      and _warm.find('if (s.manual) {') < _warm.find('for (st in streams) sendAudio(s, st, bytes)')
      and 'while (preRoll.size >= PREROLL_FRAMES) preRoll.removeFirst()' in _warm.split('} else {')[1])
check('게이트 닫힘 분기 — 프리롤(15프레임 300ms) 보관 + 0 PCM 무음 전송 유지',
      'val silence = ByteArray(bytes.size)' in RS and 'for (st in streams) sendAudio(s, st, silence)' in RS
      and 'while (preRoll.size >= PREROLL_FRAMES) preRoll.removeFirst()' in _gate)
SA = kt_fun(DG_KT, 'sendAudio')
check('sendAudio — 핸드셰이크 전에는 pending 에 순서대로 모아 두고(최대 5초), onOpen 에서 순서대로 전송',
      'if (st.socketOpen && ws != null && st.pending.isEmpty())' in SA
      and 'st.pending.add(bytes)' in SA and 'MAX_PENDING_BYTES = SAMPLE_RATE * 2 * 5' in DG_KT)
SL = brace_from(DG_KT, DG_KT.find('inner class StreamListener('))
check('StreamListener.onOpen — 연결되면 pending 을 순서대로 흘려보내고 비운다 (핸드셰이크 중 오디오 보존)',
      'for (chunk in st.pending)' in SL and 'webSocket.send(chunk.toByteString())' in SL
      and 'st.pending.clear()' in SL and 'st.socketOpen = true' in SL)
check('프리롤 최대 400ms — 발화 첫 감지 순간의 직전 20프레임(400ms)이 모두 보관 범위 안 (LAZY_PREROLL_MS ≥ 350)',
      'private const val LAZY_PREROLL_MS = LAZY_PREROLL_FRAMES * 20' in DG_KT
      and RS.count('while (preRoll.size >= LAZY_PREROLL_FRAMES) preRoll.removeFirst()') >= 1)

# ======================================================================
print('\n[④ Python 시뮬레이션 — 무음 대기 0연결 · 발화 순간 연결 · 프리롤 순서]')
# ======================================================================
WARMUP_MS = 60
FRAME_MS = 20
NO_SPEECH_MAX_MS = 8000
NOISE_FLOOR_MAX_DB = -50.0
NOISE_MARGIN_DB = 10.0
NOISE_GATE_MARGIN_DB = 6.0
NORMAL_FLOOR_DB = -48.0
EAR_VOICED_DB = -54.0
LAZY_EAR_MARGIN_DB = 4.0
LAZY_EAR_FLOOR_DB = -54.0
LAZY_PREROLL_FRAMES = 50
LAZY_TRIGGER_CEIL_DB = -44.0
LAZY_EAR_CEIL_DB = -40.0
CONNECT_FULL_PCM_MS = 1200
PREROLL_FRAMES = 15
GATE_HANGOVER_MS = 600
VOICED_DB = -40.0
NOISE_CLAMP_UNTIL_MS = WARMUP_MS + 1500


def simulate(dbs, earphone=False, soft_gate_on=True, ear_floor_cfg=-42.0, force_raw=False,
             stop_at=None):
    """DeepgramSpeech.kt v284 runSession 루프의 지연 연결 부분을 그대로 옮긴 모델.
    dbs: 프레임별 dB 리스트 (20ms). 반환: dict(connections, opened_frame, sent_stream, sent_stream_after_open, result)"""
    elapsed = 0
    noise_db = -62.0
    noise_seeded = False
    warmed_up = False
    warmup = []
    streams_opened = False
    opened_at = None
    pre_roll = []
    sent = []            # 실제로 sendAudio 로 나간 프레임 목록 (프레임 번호)
    gate_hold = -1
    speech_found = False
    voiced_run = 0
    last_voiced = 0
    gate_floor = 0.0
    trigger_db = 0.0
    conns = 0
    connect_hold = 0
    for idx, db in enumerate(dbs):
        if stop_at is not None and idx >= stop_at:
            return dict(connections=conns, opened_frame=opened_at, sent=sent, result='cancelled')
        elapsed += FRAME_MS
        gate_floor = ear_floor_cfg if earphone else max(noise_db + NOISE_GATE_MARGIN_DB, NORMAL_FLOOR_DB)
        loud_now = db > gate_floor
        if force_raw:
            trigger_db = min(max(noise_db + NOISE_GATE_MARGIN_DB, NORMAL_FLOOR_DB), LAZY_TRIGGER_CEIL_DB)
        elif soft_gate_on:
            trigger_db = gate_floor if earphone else min(gate_floor, LAZY_TRIGGER_CEIL_DB)
        elif earphone:
            trigger_db = min(max(noise_db + LAZY_EAR_MARGIN_DB, LAZY_EAR_FLOOR_DB), LAZY_EAR_CEIL_DB)
        else:
            trigger_db = min(gate_floor, LAZY_TRIGGER_CEIL_DB)
        # --- v284 lazy connect ---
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


# ① 무음 대기 8초 (조용한 방 -62dB) → WebSocket 0건
r = simulate([-62.0] * (8000 // 20))
check('시뮬: 무음 8초 대기 → WebSocket 연결 0건 · onNoSpeech (과금 0원)',
      r['connections'] == 0 and r['opened_frame'] is None and r['result'] == 'no_speech', str(r['result']))
# ② 방 소음 -48dB (시끄러운 길) 8초 → 0건
r = simulate([-48.0] * (8000 // 20))
check('시뮬: 시끄러운 길 소음(-48dB)에 속지 않음 — 게이트 문턱(-45dB) 아래라 8초 동안 연결 0건',
      r['connections'] == 0 and r['result'] == 'no_speech', str(r['result']))
# ③ cancel() 로 3초에 중단 (무음 중) → 0건
r = simulate([-62.0] * (8000 // 20), stop_at=150)
check('시뮬: 무음 대기 중 cancel()/maxMs 종료(3초) → WebSocket 연결 0건',
      r['connections'] == 0 and r['result'] == 'cancelled', str(r['result']))
# ④ 워밍업 뒤 첫 발화 → 그 프레임에서 즉시 연결, 프리롤부터 순서대로 전송
dbs = [-62.0] * 11 + [-25.0] * 60 + [-62.0] * 100
r = simulate(dbs)
check('시뮬: 워밍업(60ms) 뒤 첫 발화 프레임(11번)에 즉시 연결 — 그 전에는 연결 0건',
      r['connections'] == 1 and r['opened_frame'] == 11, 'opened=%s' % r['opened_frame'])
first_sent = r['sent'][0]
check('시뮬: 연결 순간 프리롤(직전 프레임들)을 먼저 보내고 현재 프레임을 마지막에 — 첫 음절 보존 · 중복 없음',
      first_sent == 0 and r['sent'][:12] == list(range(12)) and len(r['sent']) == len(set(r['sent'])),
      'first=%d sent[:14]=%s' % (first_sent, r['sent'][:14]))
# ⑤ 발화가 1.2초 뒤 시작 → 프리롤은 최대 20프레임(400ms)만 유지, 연결은 발화 순간
dbs = [-62.0] * 60 + [-25.0] * 60 + [-62.0] * 100
r = simulate(dbs)
check('시뮬: 1.2초 침묵 뒤 발화 → 그 순간(60번)에 연결 · 프리롤은 최근 1,000ms(50프레임, 10..59)만 보관 후 전송 (v309)',
      r['connections'] == 1 and r['opened_frame'] == 60 and r['sent'][0] == 10 and r['sent'][:51] == list(range(10, 61)),
      'opened=%s first=%s' % (r['opened_frame'], r['sent'][:2]))
# ⑥ 이어폰 모드 + 소프트 게이트 OFF(!softGateOn) → 최소 로컬 문턱(noiseDb+4, -54)으로 감지
dbs = [-62.0] * 11 + [-40.0] * 60 + [-62.0] * 100
r = simulate(dbs, earphone=True, soft_gate_on=False)
check('시뮬: 이어폰 !softGateOn — 작은 목소리(-40dB · 문턱 max(noiseDb+4,-54))에 연결되고 실제 PCM 전송',
      r['connections'] == 1 and r['opened_frame'] == 11 and r['sent'][:12] == list(range(12)),
      'opened=%s' % r['opened_frame'])
r = simulate([-62.0] * (8000 // 20), earphone=True, soft_gate_on=False)
check('시뮬: 이어폰 !softGateOn 무음 8초 → 연결 0건', r['connections'] == 0 and r['result'] == 'no_speech')
# ⑦ 이어폰 모드 + 소프트 게이트 ON (기본 -42dB) → 그 문턱을 넘어야 연결 (작은 -48dB 는 안 됨)
r = simulate([-62.0] * 11 + [-48.0] * 60 + [-62.0] * 100, earphone=True, soft_gate_on=True, ear_floor_cfg=-42.0)
check('시뮬: 이어폰 소프트 게이트 ON(-42dB) — -48dB 는 문턱 아래로 연결 안 됨', r['connections'] == 0)
r = simulate([-62.0] * 11 + [-30.0] * 60 + [-62.0] * 100, earphone=True, soft_gate_on=True, ear_floor_cfg=-42.0)
check('시뮬: 이어폰 소프트 게이트 ON(-42dB) — -30dB 말소리에 연결 · 실제 PCM 그대로 전송',
      r['connections'] == 1 and r['opened_frame'] == 11 and r['sent'][:12] == list(range(12)))
# ⑧ SCO 주머니 모드 (-26dB) → -30dB 는 연결 안 됨, -20dB 는 연결
r = simulate([-62.0] * 11 + [-30.0] * 60 + [-62.0] * 100, earphone=True, soft_gate_on=True, ear_floor_cfg=-26.0)
check('시뮬: 👖 주머니 모드(SCO 문턱 -26dB) — -30dB 는 연결 안 됨', r['connections'] == 0)
r = simulate([-62.0] * 11 + [-20.0] * 60 + [-62.0] * 100, earphone=True, soft_gate_on=True, ear_floor_cfg=-26.0)
check('시뮬: 👖 주머니 모드(SCO 문턱 -26dB) — -20dB 에 연결 · 게이트 유지',
      r['connections'] == 1 and r['opened_frame'] == 11)
# ⑨ SCO 무음 폴백 뒤 forceRaw → 폰 마이크 문턱(-38dB)
r = simulate([-62.0] * 11 + [-30.0] * 60 + [-62.0] * 100, earphone=True, soft_gate_on=True,
             ear_floor_cfg=-26.0, force_raw=True)
check('시뮬: SCO 무음 폴백 뒤(forceRaw) — 폰 마이크 문턱(-38dB)으로 -30dB 말소리에 연결',
      r['connections'] == 1 and r['opened_frame'] == 11)
check('시뮬 공통: 연결 0건 시나리오는 모두 opened_frame None · sent 비어 있음',
      all(x['connections'] == 0 and not x['sent'] for x in [simulate([-62.0] * 400), simulate([-62.0] * 400, stop_at=10)]))

# ======================================================================
print('\n[⑤ 이어폰 듀얼 스트림 · SCO · 기존 콜백 · v232~v254 호환]')
# ======================================================================
ESL = kt_fun(DG_KT, 'earphoneStreamLangs')
check('이어폰 듀얼 스트림 — 두 언어가 다르고 둘 다 지원이면 [a, b] · 아니면 단일 (earphoneStreamLangs 그대로)',
      'a != "multi" && b != "multi" && a != b -> listOf(a, b)' in ESL
      and 'a != "multi" -> listOf(a)' in ESL and 'b != "multi" -> listOf(b)' in ESL)
check('dgLangs — 이어폰이면 earphoneStreamLangs · 일반은 langFor 단일 · openStreamsNow 가 streams 전부를 한 번에 연다',
      'val dgLangs: List<String> = if (s.earphone) earphoneStreamLangs(s.langTag) else listOf(langFor(s.langTag))' in RS
      and OPEN.count('for (st in streams)') == 1 and 'StreamListener(s, st)' in OPEN
      and 'st.ws = ws' in OPEN and 'created++' in OPEN)
CB = brace_from(DG_KT, DG_KT.find('interface Callback {'))
cbs = ['fun onPartial(text: String)', 'fun onResult(text: String)', 'fun onNoSpeech()',
       'fun onError(code: String, message: String)', 'fun onEnd()',
       'fun onAmbient(db: Double) {}', 'fun onScoSilent() {}', 'fun onLevelDb(db: Double, src: String) {}',
       'fun onMicSource(src: String) {}', 'fun onInputDevice(name: String, type: Int) {}',
       'fun onScoSilentBlocked() {}', 'fun onMicStatus(code: String) {}', 'fun onScoStale() {}',
       'fun onConfidence(lowWords: List<String>) {}', 'fun onPitch(dir: String) {}']
check('Callback 인터페이스 15종 그대로 (기본 구현 포함) — 새 콜백·시그니처 변경 없음',
      len(CB) > 200 and all(c in CB for c in cbs), str(sum(c in CB for c in cbs)))
check('SCO 폴백·워치독 그대로 — onScoSilent · scoFallbackToPhone · forceRaw · onScoStale · scoWallClockTick 호출 유지',
      'callback.onScoSilent()' in RS and 'fun scoFallbackToPhone()' in RS
      and 'forceRaw = true' in RS and 'callback.onScoStale()' in RS
      and 'scoWallClockTick()' in RS and 'fun scoWallClockTick()' in RS
      and 'if (earBtOnlyOn) {' in RS and 'callback.onScoSilentBlocked()' in RS)
check('SCO 주머니 모드 고정값 유지 — SCO_FIXED_GAIN 1.0f · SCO_FIXED_FLOOR_DB -26.0 · SCO_FIXED_ENDPOINT_MS 700 · SCO_GAIN_MIN 2.4f',
      'private const val SCO_FIXED_GAIN = 1.0f' in DG_KT
      and 'private const val SCO_FIXED_FLOOR_DB = -26.0' in DG_KT
      and 'private const val SCO_FIXED_ENDPOINT_MS = 700' in DG_KT
      and 'private const val SCO_GAIN_MIN = 2.4f' in DG_KT
      and 'val scoPocket = btInput' in RS)
check('useBluetoothInput — 이어폰 + 테스트 토글(s.earphone && earBtMicTestOn)일 때만 SCO (그대로)',
      'if (!(s.earphone && earBtMicTestOn)) return false' in kt_fun(DG_KT, 'useBluetoothInput'))
check('v232~v254 이어폰 동작 그대로 — EAR_VOICED_DB -54 · EAR_PEAK_MARGIN_DB 8 · dgHeard 완화 · 프리롤 15 · 600ms 행오버 · 게이트',
      'private const val EAR_VOICED_DB = -54.0' in DG_KT and 'private const val EAR_PEAK_MARGIN_DB = 8.0' in DG_KT
      and 'val speechOk = strictSpeechOk || (s.earphone && dgHeard)' in RS
      and 'private const val PREROLL_FRAMES = 15' in DG_KT and 'private const val GATE_HANGOVER_MS = 600L' in DG_KT
      and 'if (loudNow) gateHoldUntilMs = elapsedMs + GATE_HANGOVER_MS' in RS
      and 'val gateOpen = speechFound || loudNow || elapsedMs <= gateHoldUntilMs' in RS
      and 'val softGateOn = if (s.earphone) earGateCfg else NOISE_GATE_ENABLED' in RS)
check('endpointing 규칙 그대로 — 일반 최소 1500 · 이어폰 700~2000 기본 1300 · KEEP 1300 · MAX 2500',
      'const val NORMAL_MIN_ENDPOINTING_MS = 1500L' in DG_KT
      and 'private const val EARPHONE_MIN_ENDPOINTING_MS = 1300L' in DG_KT
      and 'private const val EARPHONE_DEFAULT_ENDPOINTING_MS = 1600L' in DG_KT
      and 'private const val MAX_ENDPOINTING_MS = 2500L' in DG_KT
      and 'const val KEEP_ENDPOINT_DEFAULT_MS = 1300' in DG_KT
      and 'const val LOW_CONF_THRESHOLD = 0.60' in DG_KT and 'const val LOW_CONF_MAX_WORDS = 3' in DG_KT
      and 'val silenceBreakMs = if (s.earphone) endpointingMs' in RS)
check('v254 말하는 도중 끊김 방지(lastResultAtMs) · v278 피치(recentPcm · PitchTail) 그대로',
      's.lastResultAtMs = SystemClock.uptimeMillis()' in DG_KT
      and 'if (dgQuietFor >= silenceBreakMs) break' in RS
      and 'val recentPcm = ArrayDeque<ShortArray>()' in RS
      and 'PitchTail.directionFrames(recentPcm, SAMPLE_RATE)' in RS)
check('MainActivity 연결부 그대로 — ds.start(key, langTag, object : DeepgramSpeech.Callback',
      'ds.start(key, langTag, object : DeepgramSpeech.Callback' in MAIN_KT)

# ======================================================================
print('\n======================================================================')
print('v284 checks: %d / %d OK, %d failed' % (checks[0] - len(fails), checks[0], len(fails)))
if fails:
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('ALL v284 CHECKS PASSED')
