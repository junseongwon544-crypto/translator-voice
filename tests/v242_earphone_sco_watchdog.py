# -*- coding: utf-8 -*-
"""v242 검사 — 🎧 이어폰 마이크(SCO) 무음 감시를 벽시계로 수정 · 소리 dB 표시 · 말 보정 칩/AI 보정 제거 · 주머니 모드 기본값 조정

준 제보(2026-12-19 ~22:00, 순서대로)
  ① "이어폰 마이크로 듣기. 아예 소리 인식이 안 돼." → ② "글자가 하나도 안떠" → ③ "아무 알림도 뜨는 게 없어"
     → ④ "이어폰 모드 누르고 설정 들어가서 자동 모드 누르고 밑에 버튼 체크했는데 자동 모드에 데시벨 변화가 없어."
  원인: v241 무음 감시가 '읽은 프레임 시간(elapsedMs)' 기준이라, SCO AudioRecord 의 blocking read 가 아예 안 돌아오거나
        n<=0 만 돌려주면 3초가 지나지 않아 onScoSilent(폰 마이크 자동 전환·토스트)가 영영 안 불린다.
  고침(DeepgramSpeech.kt)
    · SCO 세션은 논블로킹 read(READ_NON_BLOCKING) + 10ms 쉼 → read 가 0 을 돌려줘도 매 바퀴 벽시계 감시(scoWallClockTick)
    · 벽시계(scoStartWall = uptimeMillis): 1.2초 소리 없음 → MIC 소스로 한 번 더 시도(scoRetryWithMicSource)
      · 3초 소리 없음 → 폰 본체 마이크로 갈아끼움(scoFallbackToPhone → onScoSilent → 코드 S2 · forceRaw)
    · '들렸다' 기준 db > SCO_HEARD_DB(-70) · read 오류 허용 25 → btInput 이면 150
    · onLevelDb(db) — 약 10번/초 → MainActivity emit("micLevelDb", db)
  화면(index.html)
    · 🎚️ 이어폰 설정 시트: 「🎧 이어폰 마이크로 듣기 (테스트)」 아래 「🎚️ 지금 마이크 소리: -42 dB」 실시간 표시
      1.5초 동안 프레임이 없으면 「— (소리가 안 들어와요)」 · srStart 때 비움 · 시트 열려 있을 때만 250ms 타이머
  준 추가 요청(2026-12-19 ~22:05)
    · 🤖 말 보정 칩(#aiCleanChip) · ⚙️ 설정의 말 보정 토글 2개(#cleanSpeechBtn · #aiCleanBtn) 제거
    · polishSpeech 는 AI 보정(aiCleanSpeech · 2.5초 대기)을 더 이상 부르지 않고 기기 안 보정(cleanSpeech)만 항상·즉시
  준 추가 요청(2026-12-19 ~22:20)
    · 👖 주머니 모드 기본값 조정: 3.2x · -56dB(문턱 최저 = 게이트 사실상 전부 통과) · 1100ms

  python3 tests/v242_earphone_sco_watchdog.py [index.html 경로]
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
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
MAIN_KT = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()
DG_KT = open(os.path.join(JAVA, 'DeepgramSpeech.kt'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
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


def func_src(src, name):
    i = src.find('function ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


def kt_fun(src, name):
    i = src.find('fun ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


print('v242 이어폰 SCO 무음 감시 · 소리 dB · 말 보정 제거 검사 —', path)

# ======================================================================
print('\n[① 버전 · 공지 · assets · esprima]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 307', vc is not None and int(vc.group(1)) == 307, vc.group(1) if vc else '')
check('gradle versionName 1.0.107', vn is not None and vn.group(1) == '1.0.107', vn.group(1) if vn else '')
check('푸터 1.0.107', '<div class="footver">June bee Version 1.0.107</div>' in html)
check('여행비서 버전 표기 1.0.107', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.107<', html) is not None)
check('appVersion 7개 국어 = 1.0.107 · 1.0.107 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.107'[^}]*es:'June bee Version 1\.0\.107'\}", html) is not None
      and html.count('1.0.107') == 9, str(html.count('1.0.107')))
cards = re.findall(r'✨ June bee v242 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v242 공지 카드 7개 국어 · 비한국어 6장 한글 0건',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v242 공지가 각 언어 맨 위 (v241 카드보다 앞 · lang:\'<div class="ncard">…v242)',
      html.count('✨ June bee v242 ') == 7
      and html.find('✨ June bee v242 ') < html.find('✨ June bee v241 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v307 " % lg) in html for lg in LANGS))
ko_card = cards[0] if cards else ''
check('v242 공지 한국어 — SCO 1.2초 MIC 재시도 · 3초 폰 마이크 · dB 표시 · 말 보정 칩/AI 보정 제거 · 주머니 모드 3.2x·-56dB·1100ms',
      all(k in ko_card for k in ['이어폰 마이크', '1.2초', 'MIC', '3초', '폰 본체 마이크', 'dB', '말 보정 칩', 'AI 말 보정', '주머니 모드', '3.2x', '-56dB', '1100ms']),
      ko_card[:60])
check('v239 공지의 주머니 모드 숫자도 새 값(3.2x · -56dB · 1100ms)으로 갱신 · 옛 값(2.8x · -50dB · 1500ms) 잔재 0',
      html.count('2.8x · -50dB · 1500ms') == 0 and html.count('3.2x · -56dB · 1100ms') >= 7)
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

# ======================================================================
print('\n[② DeepgramSpeech.kt — 벽시계 SCO 무음 감시 · 논블로킹 read · MIC 소스 재시도 · onLevelDb]')
# ======================================================================
cb = cut('interface Callback {', '\n    }', DG_KT)
check('Callback — fun onLevelDb(db: Double, src: String) {} · fun onMicSource(src: String) {} 기본 구현 (v244: 어느 마이크인지 함께) (onAmbient · onScoSilent 유지)',
      'fun onLevelDb(db: Double, src: String) {}' in cb and 'fun onMicSource(src: String) {}' in cb and 'fun onAmbient(db: Double) {}' in cb and 'fun onScoSilent() {}' in cb)
check('상수 — BT_SILENCE_CHECK_MS 3_000 · SCO_SOURCE_RETRY_MS 1_200 · SCO_HEARD_DB -70 · LEVEL_EMIT_INTERVAL_MS 100 · SCO_READ_IDLE_MS 10',
      'private const val BT_SILENCE_CHECK_MS = 3_000L' in DG_KT
      and 'private const val SCO_SOURCE_RETRY_MS = 1_200L' in DG_KT
      and 'private const val SCO_HEARD_DB = -70.0' in DG_KT
      and 'private const val LEVEL_EMIT_INTERVAL_MS = 100L' in DG_KT
      and 'private const val SCO_READ_IDLE_MS = 10L' in DG_KT
      and 'import android.os.SystemClock' in DG_KT)
run = kt_fun(DG_KT, 'runSession')
check('벽시계 기준 시각 — rec.startRecording() 뒤 val scoStartWall = if (btInput) SystemClock.uptimeMillis() else 0L',
      'val scoStartWall = if (btInput) SystemClock.uptimeMillis() else 0L' in run
      and run.find('rec.startRecording()') < run.find('val scoStartWall'))
check('SCO 논블로킹 read — if (btInput) rec.read(shorts, 0, FRAME, AudioRecord.READ_NON_BLOCKING) else rec.read(shorts, 0, FRAME) · n == 0 이면 Thread.sleep(SCO_READ_IDLE_MS)',
      'if (btInput) rec.read(shorts, 0, FRAME, AudioRecord.READ_NON_BLOCKING)' in run
      and 'else rec.read(shorts, 0, FRAME)' in run
      and 'if (n == 0) { Thread.sleep(SCO_READ_IDLE_MS); continue }' in run)
check('n<=0 경로에서도 벽시계 감시 — continue 전에 scoWallClockTick() · read 오류 허용은 btInput 이면 150 (else 25)',
      run.find('if (n <= 0) {') < run.find('scoWallClockTick()', run.find('if (n <= 0) {')) < run.find('if (n == 0) { Thread.sleep(SCO_READ_IDLE_MS); continue }')
      and 'if (readErrors > (if (btInput) 150 else 25)) {' in run)
# v243: 헤드셋(SCO) 자동 증폭이 들어오며 scoHeard 판정은 '소음 바닥보다 말소리' 기준으로 바뀌었다 (v243 은 tests/v243_screen_off_pipeline.py 가 확인)
check('n>0 경로 — scoHeard 판정(v243: 소음 바닥보다 SCO_AGC_SPEECH_MARGIN_DB 이상 큰 말소리) · callback.onLevelDb(db) 약 10번/초(LEVEL_EMIT_INTERVAL_MS) · scoWallClockTick()',
      ('if (btInput && db > SCO_HEARD_DB) scoHeard = true' in run
       or 'if (btInput && scoHeardNow) scoHeard = true' in run)
      and 'if (nowWall - lastLevelWall >= LEVEL_EMIT_INTERVAL_MS) {' in run
      and 'try { callback.onLevelDb(db, if (micOnSco) "sco" else "phone") } catch (t: Throwable) { }' in run
      and run.count('scoWallClockTick()') >= 2)
check('옛 elapsedMs 기준 3초 감시 제거 — elapsedMs >= BT_SILENCE_CHECK_MS · db > -78.0 잔재 없음',
      'elapsedMs >= BT_SILENCE_CHECK_MS' not in DG_KT and 'db > -78.0' not in DG_KT)
tick = kt_fun(DG_KT, 'scoWallClockTick')
check('scoWallClockTick — (v248 재구성) scoHeard 면 scoChecked=true · wall >= SCO_SOURCE_RETRY_MS && !scoRetried → MIC 재시도 · wall >= BT_SILENCE_CHECK_MS → 폰 마이크 전환 · 4초 프레임 0 이면 유지 세션 폐기(onScoStale)',
      'if (!btInput) return' in tick and 'if (!scoChecked) {' in tick and 'if (scoHeard) { scoChecked = true }' in tick
      and 'val wall = SystemClock.uptimeMillis() - scoStartWall' in tick
      and 'if (wall >= SCO_SOURCE_RETRY_MS && !scoRetried) {' in tick
      and 'scoRetryWithMicSource()' in tick
      and 'if (wall >= BT_SILENCE_CHECK_MS) {' in tick and 'scoFallbackToPhone()' in tick
      and 'if (!scoStaleDone && micOnSco && !scoGotFrame && wall >= SCO_STALE_MS)' in tick
      and 'callback.onScoStale()' in tick and 'streamFail(s, st, "sco-stale", "stale")' in tick)
retry = kt_fun(DG_KT, 'scoRetryWithMicSource')
check('scoRetryWithMicSource — openRecord(true, s, MediaRecorder.AudioSource.MIC) → preferBluetoothInput(alt) → alt.startRecording() → 옛 rec 닫고 rec = alt · record = alt',
      'openRecord(true, s, MediaRecorder.AudioSource.MIC)' in retry
      and 'preferBluetoothInput(alt)' in retry and 'alt.startRecording()' in retry
      and 'rec = alt' in retry and 'record = alt' in retry
      and 'closeRecorder(rec)' in retry)
fb = kt_fun(DG_KT, 'scoFallbackToPhone')
check('scoFallbackToPhone — onScoSilent() 를 먼저 부른 뒤(라우팅 해제) openRecord(false, s) → rec/record = phoneRec · startRecording · forceRaw = true',
      'callback.onScoSilent()' in fb and 'val phoneRec = openRecord(false, s)' in fb
      and fb.find('callback.onScoSilent()') < fb.find('openRecord(false, s)')
      and 'rec = phoneRec' in fb and 'record = phoneRec' in fb and 'phoneRec.startRecording()' in fb
      and 'forceRaw = true' in fb)
op = kt_fun(DG_KT, 'openRecord')
check('openRecord(btInput, s, source: Int = 0) — source > 0 이면 그 소스 · 아니면 VOICE_COMMUNICATION/VOICE_RECOGNITION (기본값 유지)',
      'private fun openRecord(btInput: Boolean, s: Session, source: Int = 0): AudioRecord?' in DG_KT
      and 'source > 0 -> source' in op
      and 'btInput || s.earphone || s.noiseGate -> MediaRecorder.AudioSource.VOICE_COMMUNICATION' in op
      and 'else -> MediaRecorder.AudioSource.VOICE_RECOGNITION' in op)
check('btInput 판정 로그 — 이어폰 테스트 중일 때 btInput · commDevType 을 Log.i 로 남긴다',
      'Log.i(TAG, "v242 이어폰 마이크 테스트: btInput=$btInput commDevType=$commType")' in run)

# ======================================================================
print('\n[③ MainActivity.kt — micLevelDb emit · onScoSilent 순서]')
# ======================================================================
sd = MAIN_KT[MAIN_KT.find('private fun startDeepgram(gen: Int, langTag: String)'):]
sd = sd[:sd.find('private fun listenWithRecognizer(')]
check('startDeepgram Callback — override fun onLevelDb(db: Double, src: String): 세대 확인 뒤 emit("micLevelDb", "db" to db, "src" to src) · override fun onMicSource(src: String) → emit("micSource", "src" to src)',
      'override fun onLevelDb(db: Double, src: String) {' in sd
      and 'if (gen != srGeneration) return' in sd.split('override fun onLevelDb(db: Double, src: String) {')[1][:120]
      and 'emit("micLevelDb", "db" to db, "src" to src)' in sd
      and 'override fun onMicSource(src: String) {' in sd and 'emit("micSource", "src" to src)' in sd)
check('onScoSilent 유지 — scoBlockedUntil = now + SCO_FALLBACK_MS · releaseBluetoothMic(force = true) · emit("scoFallback", "code" to "S2") · v242 로그',
      'scoBlockedUntil = SystemClock.uptimeMillis() + SCO_FALLBACK_MS' in sd
      and 'releaseBluetoothMic(force = true)' in sd and 'emit("scoFallback", "code" to "S2")' in sd
      and 'v242 이어폰 마이크(SCO) 무음 감지' in sd)

# ======================================================================
print('\n[④ index.html — 이어폰 설정 시트의 실시간 dB 표시 · i18n · quickjs 실동작]')
# ======================================================================
sheet = cut('<div id="v221EarSheet" hidden>', '<!-- ==== v163', html)
check('시트 HTML — v265: v256 🎙️ 듣는 방법 카드(#v256MicPocket) 아래 dB 줄(#v242MicLevel) 제거 · JS 함수·i18n 은 그대로',
      'id="v256MicPocket"' in sheet and 'id="v242MicLevel"' not in sheet
      and 'function v242MicLevelText' in html)
check('CSS — #v242MicLevel 규칙 (.v242quiet 포함)', '#v242MicLevel{' in html and '#v242MicLevel.v242quiet{' in html)
wire = cut('(function v242WireMicLevel(){', '})();', html)
check('v242WireMicLevel — __jbOn(\'micLevelDb\', onLv) + android:micLevelDb 폴백 + srStart → v242ResetMicLevel · 시트 열 때 v242MicTimerStart(250ms) · 닫을 때 Stop',
      "__jbOn('micLevelDb', onLv)" in wire and 'android:micLevelDb' in wire
      and "__jbOn('srStart', function(){ v242ResetMicLevel(); })" in wire
      and 'function v242MicTimerStart(){' in html and 'function v242MicTimerStop(){' in html
      and 'v242MicTimerStart();' in cut('function v221EarSheetOpen(){', '\n', html)
      and 'v242MicTimerStop();' in cut('function v221EarSheetClose(){', '\n', html)
      and '}, 250);' in func_src(html, 'v242MicTimerStart'))
mlt = func_src(html, 'v242MicLevelText')
check('v242MicLevelText — 1.5초(V242_MIC_STALE_MS) 안에 dB 가 오면 {db} dB · 턴 시작 뒤 1.5초 안이면 … · 그 밖엔 소리가 안 들어와요',
      'var V242_MIC_STALE_MS = 1500;' in html
      and "return v244WithMicSrc(v215T('v242MicLevel', { db: String(Math.round(v242MicDb)) }));" in mlt
      and "if(since > 0 && (now - since) < V242_MIC_STALE_MS) return v244WithMicSrc(v215T('v242MicWait'));" in mlt
      and "return v244WithMicSrc(v215T('v242MicNoFrames'));" in mlt)
check('v221EarSheetOpen · v221ApplyLang — v242PaintMicLevel 호출 · 테스트 API 에 micDb · micLevelText · resetMicLevel 노출',
      'v242PaintMicLevel()' in cut('function v221EarSheetOpen(){', '\n', html)
      and 'v242PaintMicLevel()' in func_src(html, 'v221ApplyLang')
      and 'micDb:function(){ return v242MicDb; }, micSrc:function(){ return v244MicSrc; }, micSrcText:v244MicSrcText, micLevelText:v242MicLevelText, resetMicLevel:v242ResetMicLevel,' in html)

I18N = html[html.find('  var V215_I18N = {'):]
I18N = I18N[:I18N.find('\n  };')]
for key in ['v242MicLevel', 'v242MicWait', 'v242MicNoFrames']:
    m = re.search(r'\n    ' + key + r':\{([^\n]*)\},?[ \t]*(?=\n)', I18N)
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
    if key == 'v242MicLevel' and m and '{db}' not in m.group(1):
        bad.append('no-{db}')
    check('%s i18n 7개 국어 (비한국어 한글 0%s)' % (key, ' · {db} 자리표시' if key == 'v242MicLevel' else ''), not bad, str(bad))

# ---- quickjs: dB 표시 로직 실동작 ----
s0 = html.find('  /* v242 🎚️ 지금 마이크 소리(dB) — 네이티브 emit')
s1 = html.find('(function v242WireMicLevel(){', s0)
e1 = html.find('  })();\n', s1) + len('  })();\n')
MIC_JS = html[s0:e1]
check('v242 dB 표시 JS 블록 추출', len(MIC_JS) > 1000 and 'function v242MicLevelText' in MIC_JS, str(len(MIC_JS)))
MIC_HARNESS = r'''
var __now = 100000;
var Date = { now: function(){ return __now; } };
var __T = {
  v242MicLevel:{ko:'🎚️ 지금 마이크 소리: {db} dB'},
  v242MicWait:{ko:'🎚️ 지금 마이크 소리: …'},
  v242MicNoFrames:{ko:'🎚️ 지금 마이크 소리: — (소리가 안 들어와요)'}
};
function v215T(k, vars){ var s = (__T[k] && __T[k].ko) || k; if(vars){ for(var p in vars){ s = s.split('{'+p+'}').join(String(vars[p])); } } return s; }
var __mkCls = function(){ var set={}; return { add:function(c){ set[c]=1; }, remove:function(c){ delete set[c]; }, contains:function(c){ return !!set[c]; } }; };
var __els = { v242MicLevel:{ textContent:'', classList:__mkCls() }, v221EarSheet:{ hidden:false } };
function v215El(id){ return __els[id] || null; }
var __ons = {};
var window = { __jbOn: function(ev, fn){ __ons[ev] = fn; return true; } };
var __tms = { seq:0 };
function setInterval(fn, ms){ var id = ++__tms.seq; __tms[id] = { fn:fn, ms:ms, dead:false }; return id; }
function clearInterval(id){ if(__tms[id]) __tms[id].dead = true; }
var __out = {};
'''
MIC_TESTS = r'''
/* 1) srStart → 1.5초 안에는 「…」, 지나면 「소리가 안 들어와요」 */
__now = 1000; __ons['srStart']({});
__out.t_wait = __els['v242MicLevel'].textContent;
__now = 2600; v242PaintMicLevel();
__out.t_noframes = __els['v242MicLevel'].textContent;
__out.quiet_after_start = __els['v242MicLevel'].classList.contains('v242quiet');
/* 2) micLevelDb → -42.4 → 반올림 -42 dB */
__now = 3000; __ons['micLevelDb']({ db: -42.4 });
__out.t_db = __els['v242MicLevel'].textContent;
__out.db = v242MicDb;
__out.quiet_after_db = __els['v242MicLevel'].classList.contains('v242quiet');
/* 3) 1.4초 뒤엔 아직 dB 유지, 1.6초 뒤엔 소리 없음 */
__now = 4400; v242PaintMicLevel(); __out.t_fresh = __els['v242MicLevel'].textContent;
__now = 4600; v242PaintMicLevel(); __out.t_stale = __els['v242MicLevel'].textContent;
/* 4) 타이머는 시트가 열렸을 때만 시작 · 두 번 불러도 하나 · Stop 이면 dead */
__out.tm1 = v242MicTimerStart(); __out.tm2 = v242MicTimerStart();
__out.tm_n = __tms.seq; __out.tm_ms = __tms[__tms.seq].ms;
__out.tm_stop = v242MicTimerStop(); __out.tm_dead = __tms[__tms.seq].dead;
__out.tm_stop2 = v242MicTimerStop();
JSON.stringify(__out);
'''
ctx = quickjs.Context()
ctx.eval(MIC_HARNESS)
ctx.eval(MIC_JS)
out = {}
try:
    out = json.loads(ctx.eval(MIC_TESTS))
except Exception as e:
    check('quickjs: v242 dB 표시 로직 실행', False, str(e)[:200])
check('quickjs: srStart 직후 「…」 → 1.5초 지나면 「— (소리가 안 들어와요)」 · v242quiet 클래스',
      out.get('t_wait') == '🎚️ 지금 마이크 소리: …'
      and out.get('t_noframes') == '🎚️ 지금 마이크 소리: — (소리가 안 들어와요)'
      and out.get('quiet_after_start') is True, str(out.get('t_noframes')))
check('quickjs: micLevelDb(-42.4) → 「지금 마이크 소리: -42 dB」(반올림) · quiet 해제',
      out.get('t_db') == '🎚️ 지금 마이크 소리: -42 dB' and out.get('db') == -42.4
      and out.get('quiet_after_db') is False, str(out.get('t_db')))
check('quickjs: 1.4초 뒤엔 아직 dB · 1.6초 뒤엔 「소리가 안 들어와요」',
      out.get('t_fresh') == '🎚️ 지금 마이크 소리: -42 dB'
      and out.get('t_stale') == '🎚️ 지금 마이크 소리: — (소리가 안 들어와요)', str(out.get('t_stale')))
check('quickjs: v242MicTimerStart — 250ms 타이머 하나만 · 두 번 불러도 추가 없음 · Stop → clearInterval',
      out.get('tm1') is True and out.get('tm2') is False and out.get('tm_n') == 1
      and out.get('tm_ms') == 250 and out.get('tm_stop') is True
      and out.get('tm_dead') is True and out.get('tm_stop2') is False, str(out))

# ======================================================================
print('\n[⑤ 🤖 말 보정 칩 · AI 보정 제거 — polishSpeech 는 기기 안 보정만 (quickjs 실동작)]')
# ======================================================================
check('메인 화면 🤖 말 보정 칩 제거 — #aiCleanChip 버튼 · CSS · paintAiCleanChip/toggleAiCleanChip 함수 없음',
      'id="aiCleanChip"' not in html and '#aiCleanChip' not in html
      and 'function paintAiCleanChip' not in html and 'function toggleAiCleanChip' not in html)
check('⚙️ 설정 토글 2개 제거 — #cleanSpeechBtn · #aiCleanBtn · cleanDesc · aiCleanDesc 없음',
      'id="cleanSpeechBtn"' not in html and 'id="aiCleanBtn"' not in html
      and 'id="cleanDesc"' not in html and 'id="aiCleanDesc"' not in html)
check('AI 보정 코드 제거 — aiCleanSpeech · aiCleanPrompt · aiCleanFirstLine · AI_CLEAN_MS · aiSpeechCleanOn · setAiSpeechCleanOn · aiCleanPref 없음',
      all(x not in html for x in ['aiCleanSpeech', 'aiCleanPrompt', 'aiCleanFirstLine', 'AI_CLEAN_MS', 'aiSpeechCleanOn', 'setAiSpeechCleanOn', 'aiCleanPref', 'cleanSpeechPref']))
check('저장 키 의존 제거 — localStorage getItem/setItem 에 ai_clean_v1 · ai_clean_ai_v1 없음 · speechCleanOn() 은 항상 true',
      "getItem('ai_clean" not in html and "setItem('ai_clean" not in html
      and 'function speechCleanOn(){ return true; }' in html)
check('상단 라벨 정리 — aiChipLabels · fitAiChip · AI_CHIP_LONG 없음 · packTopLabel(📥 오프라인팩) 유지',
      'aiChipLabels' not in html and 'fitAiChip' not in html and 'AI_CHIP_LONG' not in html
      and 'function packTopLabel(){' in html)
pol = func_src(html, 'polishSpeech')
check('polishSpeech — 기기 안 cleanSpeech 만 항상 실행 · AI 경로(aiCleanSpeech · aiSpeechCleanOn · callAiProvider · wantAi · allowAi &&) 없음',
      'cleanSpeech(raw, lang)' in pol and 'done(base)' in pol
      and all(x not in pol for x in ['aiCleanSpeech', 'aiSpeechCleanOn', 'callAiProvider', 'wantAi', 'AI_CLEAN_MS'])
      and 'allowAi' in pol)

POL_HARNESS = r'''
var aiCalls = 0, timers = 0;
function callAiProvider(){ aiCalls++; return { then:function(){} }; }
function setTimeout(){ timers++; return 1; }
function cleanSpeech(t, l){ return 'C:' + t + ':' + l; }
'''
POL_TESTS = r'''
var o1 = null, o2 = null, o3 = null;
polishSpeech(' 안녕 ', 'ko', true, function(v){ o1 = v; });
var sync1 = o1;                         /* done 은 즉시 (AI 대기 없음) */
polishSpeech('안녕', 'ko', false, function(v){ o2 = v; });
polishSpeech(null, 'en', true, function(v){ o3 = v; });
JSON.stringify({ o1:o1, sync1:sync1, o2:o2, o3:o3, ai:aiCalls, timers:timers });
'''
ctxp = quickjs.Context()
ctxp.eval(POL_HARNESS)
ctxp.eval(pol)
po = {}
try:
    po = json.loads(ctxp.eval(POL_TESTS))
except Exception as e:
    check('quickjs: polishSpeech 실행', False, str(e)[:200])
check('quickjs: polishSpeech 는 AI 를 부르지 않고(0회 · 타이머 0) cleanSpeech 결과를 즉시 done 으로 (allowAi=true 여도)',
      po.get('ai') == 0 and po.get('timers') == 0
      and po.get('o1') == 'C: 안녕 :ko' and po.get('sync1') == 'C: 안녕 :ko'
      and po.get('o2') == 'C:안녕:ko' and po.get('o3') == 'C::en', str(po))

# ======================================================================
print('\n[⑥ 👖 주머니 모드 기본값 3.2x · -56dB · 1100ms]')
# ======================================================================
check('v256 고정값 — V256_FIXED_TUNE = { gain: 1.0, gateOn: true, floorDb: -26, endpointMs: 700 } (👖 주머니 모드 = 이어폰 마이크 SCO 전용) · 옛 v239 프리셋 표는 제거',
      'var V256_FIXED_TUNE = { gain: 1.0, gateOn: true, floorDb: -26, endpointMs: 700 };' in html
      and 'function v256FixedTune(){' in html
      and 'V239_EAR_PRESETS' not in html and 'V239_AUTO_POCKET_DB' not in html)
check('폰 마이크(기본) 기본값은 그대로 — DeepgramSpeech EAR_GAIN_DEFAULT 1.8f · EAR_FLOOR_DB_DEFAULT -42.0 · EAR_ENDPOINT_DEFAULT_MS 1300 · SCO 고정값 SCO_FIXED_FLOOR_DB -26.0 / SCO_FIXED_ENDPOINT_MS 700',
      'private const val EAR_GAIN_DEFAULT = 1.8f' in DG_KT
      and 'private const val EAR_FLOOR_DB_DEFAULT = -42.0' in DG_KT
      and 'private const val SCO_FIXED_FLOOR_DB = -26.0' in DG_KT
      and 'private const val SCO_FIXED_ENDPOINT_MS = 700' in DG_KT)

print('\n결과: %d개 검사 중 %d개 실패' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('ALL PASS')
