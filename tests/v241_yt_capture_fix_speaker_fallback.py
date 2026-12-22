# -*- coding: utf-8 -*-
"""v241 검사 — 🎓 유튜브 학습 🎧 영상 자동 멈춤 캡처 수리 + 🔊 스피커 듣기 폴백

  ① 내부 소리 캡처 실패 원인을 코드로 — fgs-perm / fgs-other / mp-null / mp-exc / ar-init / ar-exc / rec-exc / svc-start / act-exc / consent-exc / cap-exc
     → JS 상태 배지에 「· E1」~「· E11」로 작게 붙는다 · 로그 Log.w(TAG, …)
  ② 시작 순서·견고성 — startForeground(MEDIA_PROJECTION) → getMediaProjection → registerCallback → AudioRecord
     · Android 12+ ForegroundServiceStartNotAllowedException 은 180ms 뒤 1회 재시도 · 최소 버퍼 0/음수 방어 · 버퍼 400ms 여유
  ③ JS 시작 타임아웃 20초 — 응답이 없으면 starting 을 풀고 안내 · 두 번째 탭도 깨끗하게
  ④ 🔊 스피커 듣기 폴백 — error/denied/unsupported/silent 이면 「#v232YtSpkBtn」 (🔊 스피커 듣기로 계속) 표시
     · 영상은 폰 스피커로 두고 폰 마이크(SpeechRecognition 브리지 = 앱 직접 마이크·Deepgram 스택)로 듣는다
     · 한 문장이 끝나면 v232YtPauseNow → v232YtHandleSentence → 번역·단어 뜻·📝 문장 기록 노트 (내부 캡처와 같은 경로)
     · 앱이 읽어 줄 때(speaking)·멈춘 영상에서는 마이크를 열지 않는다 · ⏱️ 자동 이어보기·▶️ 다음 문장·재생 시작이면 다시 듣는다
  ⑤ versionCode 248 / versionName 1.0.119 · 1.0.119 9군데 · v241 공지 카드 7개 국어(맨 위) · i18n 7개 국어 · esprima · assets 일치

  python3 tests/v241_yt_capture_fix_speaker_fallback.py [index.html 경로]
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
CAP_KT = open(os.path.join(JAVA, 'YoutubeAudioCaptureService.kt'), encoding='utf-8').read()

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


def brace_src(src, needle):
    i = src.find(needle)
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


def func_src(src, name):
    return brace_src(src, 'function ' + name + '(')


print('v241 검사 —', path)

# ======================================================================
print('\n[① 버전 · 공지 · 문법]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 319', vc is not None and int(vc.group(1)) == 319, vc.group(1) if vc else '')
check('gradle versionName 1.0.119', vn is not None and vn.group(1) == '1.0.119', vn.group(1) if vn else '')
check('푸터 1.0.119', '<div class="footver">June bee Version 1.0.119</div>' in html)
check('여행비서 버전 표기 1.0.119', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.119<', html) is not None)
check('appVersion 7개 국어 = 1.0.119 · 1.0.119 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.119'[^}]*es:'June bee Version 1\.0\.119'\}", html) is not None
      and html.count('1.0.119') == 9, str(html.count('1.0.119')))
check('v241 공지 카드 7개 국어', html.count('✨ June bee v241 ') == 7, str(html.count('✨ June bee v241 ')))
cards = re.findall(r'✨ June bee v241 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v241 공지 카드 7장 추출 · 비한국어 6장 한글 0건',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v241 공지가 v240 카드보다 앞 · 한국어 안내에 캡처 수리·원인 코드·스피커 듣기·이어폰 마이크·자동 전환',
      html.find('✨ June bee v241 ') < html.find('✨ June bee v240 ')
      and len(cards) == 7 and all(k in cards[0] for k in ['캡처', 'E1~E11', '스피커 듣기', '이어폰 마이크', '자동 전환']),
      cards[0][:40] if cards else '')
check('v241 공지 비한국어에도 speaker listening·capture·earphone 문구',
      all(any(k in cards[i] for k in ks) for i, ks in [
          (1, ['speaker listening', 'capture', 'earphone mic']),
          (2, ['スピーカー', 'キャプチャ', 'イヤホンマイク']),
          (3, ['扬声器', '采集', '耳机麦克风']),
          (4, ['ลำโพง', 'จับเสียง', 'ไมค์หูฟัง']),
          (5, ['loa', 'thu âm', 'mic tai nghe']),
          (6, ['altavoz', 'captura', 'auricular']),
      ]))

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
print('\n[② Kotlin — 실패 코드 · 시작 순서 · 견고성]')
# ======================================================================
check('YoutubeAudioCaptureService — codeOf(base, t) · lastStartCode (start 실패 코드 svc-start:… + 예외 클래스)',
      'fun codeOf(base: String, t: Throwable? = null): String' in CAP_KT
      and '@Volatile var lastStartCode: String = ""' in CAP_KT
      and 'lastStartCode = codeOf("svc-start", e)' in CAP_KT
      and 'Log.w(TAG, "v241 start 실패($lastStartCode)' in CAP_KT)
for code in ['"fgs-perm"', '"fgs-other"', '"mp-null"', '"mp-exc"', '"ar-init"', '"ar-exc"', '"rec-exc"', '"cap-exc"']:
    assert ('codeOf(' in CAP_KT)
check('실패 코드 8종 — fgs-perm · fgs-other · mp-null · mp-exc · ar-init · ar-exc · rec-exc · cap-exc 가 모두 error 디스패치에 쓰인다',
      all(x in CAP_KT for x in ['codeOf("fgs-perm", e)', 'codeOf("fgs-other", e)', '"mp-null"', 'codeOf("mp-exc", t)',
                                 '"ar-init"', 'codeOf("ar-exc", t)', 'codeOf("rec-exc", t)', 'codeOf("cap-exc", t)'])
      and CAP_KT.count('MainActivity.dispatchYtAudioEvent("error",') >= 7)
sgf = brace_src(CAP_KT, 'private fun startForegroundCompat(')
check('startForegroundCompat — 성공 null · 실패 코드 반환 · SecurityException=fgs-perm · 그 밖=fgs-other · 평문 폴백도 실패 코드',
      'startForegroundCompat(): String?' in CAP_KT and 'return null' in sgf
      and 'catch (e: SecurityException)' in sgf and 'codeOf("fgs-perm", e)' in sgf and 'codeOf("fgs-other", e)' in sgf
      and 'startForeground(NOTIF_ID, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION)' in sgf)
osc = CAP_KT.split('override fun onStartCommand(')[1]
check('시작 순서 — startForegroundCompat() → getMediaProjection(resultCode, data) → registerCallback → startCapture',
      osc.find('val fgsCode = startForegroundCompat()') >= 0
      and osc.find('val fgsCode = startForegroundCompat()') < osc.find('mpm.getMediaProjection(resultCode, data)')
      < osc.find('mp.registerCallback(') < osc.find('startCapture(mp)'))
check('fgs 실패 → dispatchYtAudioEvent("error", fgsCode) · mp null → "mp-null" · 예외 → codeOf("mp-exc", t)',
      'MainActivity.dispatchYtAudioEvent("error", fgsCode)' in osc
      and 'MainActivity.dispatchYtAudioEvent("error", "mp-null")' in osc
      and 'codeOf("mp-exc", t)' in osc and 'val c = codeOf("mp-exc", t)' in osc)
rcp = brace_src(CAP_KT, 'private fun runCapture(')
check('runCapture — 최소 버퍼 0/음수 방어(if (minBuf > 0) minBuf * 4 else 0) + 400ms 여유(FRAME * 2 * 20) · ar-init/ar-exc/rec-exc 코드',
      'max(if (minBuf > 0) minBuf * 4 else 0, FRAME * 2 * 20)' in rcp
      and 'dispatchYtAudioEvent("error", "ar-init")' in rcp
      and 'codeOf("ar-exc", t)' in rcp and 'codeOf("rec-exc", t)' in rcp)
check('캡처 루프 예외도 error 코드(cap-exc:…)로 알린다 · stopRequested/finishing 이면 안 보냄',
      'codeOf("cap-exc", t)' in CAP_KT and 'if (!stopRequested && !finishing.get())' in CAP_KT
      and 'MainActivity.dispatchYtAudioEvent("error", c)' in CAP_KT)
check('v232 불변식 유지 — USAGE_MEDIA/GAME/UNKNOWN · 16kHz mono PCM16 · SILENT_CHECK_MS 10_000 · dispatchYtAudioEvent("silent", "")',
      'addMatchingUsage(AudioAttributes.USAGE_MEDIA)' in CAP_KT and 'addMatchingUsage(AudioAttributes.USAGE_UNKNOWN)' in CAP_KT
      and 'const val SAMPLE_RATE = 16000' in CAP_KT and 'SILENT_CHECK_MS = 10_000' in CAP_KT
      and 'dispatchYtAudioEvent("silent", "")' in CAP_KT)
check('MainActivity — startYtCaptureService(resultCode, data, attempt) · NotAllowed 는 180ms 뒤 1회 재시도 · 실패 코드 dispatch',
      'private fun startYtCaptureService(resultCode: Int, data: Intent, attempt: Int)' in MAIN_KT
      and 'YoutubeAudioCaptureService.lastStartCode.ifBlank { "svc-start" }' in MAIN_KT
      and 'if (code.contains("NotAllowed") && attempt < 2)' in MAIN_KT
      and 'startYtCaptureService(resultCode, data, 1)' in MAIN_KT
      and 'dispatchYtAudioEvent("error", code)' in MAIN_KT)
check('MainActivity — act-exc / consent-exc / svc-start 코드 · launchYtProjectionConsent 실패도 코드',
      'dispatchYtAudioEvent("error", "act-exc:" + t.javaClass.simpleName)' in MAIN_KT
      and 'dispatchYtAudioEvent("error", "consent-exc:" + t.javaClass.simpleName)' in MAIN_KT
      and 'dispatchYtAudioEvent("error", "svc-start:" + t.javaClass.simpleName)' in MAIN_KT)

# ======================================================================
print('\n[③ JS — 오류 코드 · 시작 타임아웃 · 🔊 스피커 듣기]')
# ======================================================================
check('#v232YtSpkBtn — 상태 배지 아래 버튼 · CSS(숨김/켬) · click 연결 v232YtSpkToggle',
      'id="v232YtSpkBtn"' in html and '#v232YtSpkBtn{' in html and '#v232YtSpkBtn[hidden]{display:none}' in html
      and '#v232YtSpkBtn.on{' in html and "on('v232YtSpkBtn', 'click'" in html and 'v232YtSpkToggle()' in html)
check('V232_YT_SPK 상태 · V232_YT_CAP_START_TIMEOUT_MS 20000 · V232_YT_CAP.startTimer/lastDetail',
      'var V232_YT_SPK = { on:false, offer:false' in html
      and 'var V232_YT_CAP_START_TIMEOUT_MS = 20000;' in html
      and 'startTimer:0' in html and 'lastDetail' in html)
ecs = func_src(html, 'v232YtErrCode')
check('v232YtErrCode — fgs-perm E1 · fgs-other E2 · mp-null E3 · mp-exc E4 · ar-init E5 · ar-exc E6 · rec-exc E7 · svc-start E8 · consent-exc E9 · act-exc E10 · cap-exc E11',
      all(x in ecs for x in ["'fgs-perm':'E1'", "'fgs-other':'E2'", "'mp-null':'E3'", "'mp-exc':'E4'", "'ar-init':'E5'",
                             "'ar-exc':'E6'", "'rec-exc':'E7'", "'svc-start':'E8'", "'consent-exc':'E9'", "'act-exc':'E10'",
                             "'cap-exc':'E11'"]) and "return 'E8'" in ecs)
aes = func_src(html, 'v232YtAudioEvent')
check('v232YtAudioEvent — error 이면 배지에 「 · E코드」 붙임 · V232_YT_CAP.lastDetail 저장 · 실패(silent/denied/unsupported/error)면 스피커 듣기 offer=true · started 면 offer=false',
      "var ec = (kind === 'error') ? v232YtErrCode(detail) : ''" in aes
      and "if(ec) msg = msg + ' · ' + ec;" in aes
      and 'V232_YT_CAP.lastDetail = String(detail == null' in aes
      and 'V232_YT_SPK.offer = true;' in aes and 'V232_YT_SPK.offer = false;' in aes
      and aes.count('V232_YT_SPK.offer = true') >= 1)
cas = func_src(html, 'v232YtCapStart')
check('v232YtCapStart — 20초 시작 타임아웃(starting 풀고 v232YtCapTimeout 배지·토스트·offer=true) · unsupported/error/denied 에서 타이머 해제 · 스피커 듣기 중이면 먼저 끔',
      'V232_YT_CAP_START_TIMEOUT_MS' in cas and 'v232YtCapTimeout' in cas
      and 'if(!V232_YT_CAP.starting) return;' in cas and 'V232_YT_SPK.offer = true;' in cas
      and 'v232YtSpkStop(true)' in cas
      and cas.count('clearTimeout(V232_YT_CAP.startTimer)') >= 3)
cst = func_src(html, 'v232YtCapStop')
check('v232YtCapStop — 시작 타이머도 해제', 'clearTimeout(V232_YT_CAP.startTimer)' in cst)
check('v232YtPaintTexts — #v232YtSpkBtn 표시(on||offer) · 라벨 v232YtSpkBtn/v232YtSpkOffBtn · .on · aria-pressed',
      "var sb = v215El('v232YtSpkBtn');" in func_src(html, 'v232YtPaintTexts')
      and 'sb.hidden = !(V232_YT_SPK.on || V232_YT_SPK.offer)' in func_src(html, 'v232YtPaintTexts')
      and "V232_YT_SPK.on ? 'v232YtSpkOffBtn' : 'v232YtSpkBtn'" in html
      and "sb.setAttribute('aria-pressed'" in html)
spk = func_src(html, 'v232YtSpkStart')
check('v232YtSpkStart — 내부 캡처 끄고 시작 · 영상 소리 스피커로(unMute·setVolume(100)·playVideo) · 상태 v232YtSpkOn · v232YtSpkKick(150)',
      'v232YtCapStop(true)' in spk and 'P.unMute()' in spk and 'P.setVolume(100)' in spk
      and 'P.playVideo()' in spk and "v232YtCapStatusSet(v215T('v232YtSpkOn'))" in spk
      and 'v232YtSpkKick(150)' in spk and 'V232_YT_SPK.offer = false' in spk)
stp = func_src(html, 'v232YtSpkStop')
check('v232YtSpkStop — 상태 정리 · 타이머·인식기 중지 · v232YtCapStatusCleared · 토스트 v232YtSpkStopped(조용한 호출 제외)',
      'V232_YT_SPK.on = false' in stp and 'v232YtSpkStopTimer()' in stp and 'v232YtSpkAbortRecog()' in stp
      and "V232_YT_CAP.status = ''" in stp and "v215Toast(v215T('v232YtSpkStopped'))" in stp)
lis = func_src(html, 'v232YtSpkListen')
check('v232YtSpkListen — speaking(읽어 주는 중)이면 거름 · 멈춘 영상이면 거름 · continuous/interim · onend → v232YtSpkKick · onerror not-allowed → v232YtSpkNoMic 안내',
      "typeof speaking !== 'undefined' && speaking" in lis and 'v232YtSpkPlaying()' in lis
      and 'r.continuous = true; r.interimResults = true' in lis
      and 'v232YtSpkKick(150)' in lis and "code === 'not-allowed'" in lis and "v215T('v232YtSpkNoMic')" in lis)
com = func_src(html, 'v232YtSpkCommit')
check('v232YtSpkCommit — 마이크 먼저 닫고(v232YtSpkAbortRecog) → v232YtPauseNow → v232YtHandleSentence(번역·단어 뜻·📝 노트 같은 경로)',
      'v232YtSpkAbortRecog()' in com and 'v232YtPauseNow()' in com and 'v232YtHandleSentence(text, src' in com
      and "src = String(v236YtSrcLangNow()" in com)
check('같은 경로 재사용 — v232YtHandleSentence 가 스피커 모드에서도 상태(v232YtSpkOn)·자동 이어보기·빈 문장 재시작 처리 · v232YtSentenceFail 도',
      "if(V232_YT_SPK.on) v232YtCapStatusSet(v215T('v232YtSpkOn'));" in func_src(html, 'v232YtHandleSentence')
      and 'V232_YT_SPK.on' in func_src(html, 'v232YtHandleSentence') and 'V232_YT_SPK.on' in func_src(html, 'v232YtSentenceFail'))
arm = func_src(html, 'v232YtArmResume')
check('v232YtArmResume — 내부 캡처·스피커 듣기 둘 다 · 스피커면 다시 재생 뒤 v232YtSpkKick(350)',
      'V232_YT_CAP.on || V232_YT_SPK.on' in arm and 'v232YtSpkKick(350)' in arm)
check('v232YtPauseNow — 스피커 듣기에서도 가운데 번역 중 오버레이 · v223YtOnState 재생(1)이면 v232YtSpkKick(350) · v223YtTick 은 스피커 모드에서 자막 자동멈춤 쉼',
      'if(V232_YT_CAP.on || V232_YT_SPK.on){ try{ v223YtBufShow(true); }' in func_src(html, 'v232YtPauseNow')
      and 'v232YtSpkKick(350)' in func_src(html, 'v223YtOnState')
      and 'V232_YT_SPK.on) return true;' in func_src(html, 'v223YtTick'))
check('v223YtNext — 스피커 듣기 중 다음 문장은 playVideo + v232YtSpkKick(350) · v223YtClose → v232YtSpkStop(true) · v223YtLoad → 새 영상이면 스피커 듣기 끔',
      'v232YtSpkKick(350)' in func_src(html, 'v223YtNext') and "v232YtSpkOn" in func_src(html, 'v223YtNext')
      and 'v232YtSpkStop(true)' in func_src(html, 'v223YtClose')
      and 'v232YtSpkStop(true)' in func_src(html, 'v223YtLoad'))
check('window.jb232.cap 에 spk/spkStart/spkStop/spkToggle/spkKick/spkListen/spkCommit/errCode 노출',
      all(x in html for x in ['spk: V232_YT_SPK', 'spkStart: v232YtSpkStart', 'spkStop: v232YtSpkStop', 'spkToggle: v232YtSpkToggle',
                               'spkKick: v232YtSpkKick', 'spkListen: v232YtSpkListen', 'spkCommit: v232YtSpkCommit', 'errCode: v232YtErrCode']))

# i18n
I18N = html[html.find('  var V215_I18N = {'):]
I18N = I18N[:I18N.find('\n  };')]
new_keys = ['v232YtCapTimeout', 'v232YtSpkBtn', 'v232YtSpkOffBtn', 'v232YtSpkOn', 'v232YtSpkStopped', 'v232YtSpkNoMic', 'v241ScoFallback']
i18n_map = {}
bad = []
for m in re.finditer(r'\n    ([A-Za-z0-9_]+):\{([^\n]*)\},?[ \t]*(?=\n)', I18N):
    k = m.group(1); d = {}
    for lg in LANGS:
        mm = re.search(r"(?:^|[,{ ])%s:'((?:[^'\\]|\\.)*)'" % lg, m.group(2))
        if mm:
            d[lg] = mm.group(1).replace("\\'", "'")
    i18n_map[k] = d
for k in new_keys:
    d = i18n_map.get(k)
    if not d:
        bad.append(k + ':missing')
        continue
    for lg in LANGS:
        if not d.get(lg, '').strip():
            bad.append(k + ':' + lg)
        elif lg != 'ko' and HANGUL.search(d[lg]):
            bad.append(k + ':' + lg + ':hangul')
check('v241 i18n 7개 키 × 7개 국어 (비한국어 한글 0)', not bad, str(bad[:4]))
check('문구 — v232YtSpkBtn ko = "🔊 스피커 듣기로 계속" · v232YtSpkOn ko 에 "스피커"·"영상 소리" · v241ScoFallback ko 에 "이어폰 마이크"·"폰 마이크"',
      i18n_map.get('v232YtSpkBtn', {}).get('ko') == '🔊 스피커 듣기로 계속'
      and '스피커' in i18n_map.get('v232YtSpkOn', {}).get('ko', '') and '영상 소리' in i18n_map.get('v232YtSpkOn', {}).get('ko', '')
      and '이어폰 마이크' in i18n_map.get('v241ScoFallback', {}).get('ko', '') and '폰 마이크' in i18n_map.get('v241ScoFallback', {}).get('ko', ''))

# ======================================================================
print('\n[④ quickjs — 오류 코드 · 타임아웃 · 스피커 듣기 실동작]')
# ======================================================================
pieces = [html[html.find('  var V223_YT = {'):html.find('  var V223_YT = {') + html[html.find('  var V223_YT = {'):].find('\n  };') + 5]]
for ln in ['  var V223_LS_YT_NOTES = ', '  var V223_LS_YT_TR = ', '  var V223_YT_MAX_NOTES = ',
           '  var V232_YT_FOLD = ', '  var V232_LS_AUTORESUME = ', '  var V232_YT_CAP = ', '  var V232_YT_SPK = ',
           '  var V232_YT_CAP_START_TIMEOUT_MS = ', '  var V232_AUTORESUME_STEPS = ',
           '  var V236_LS_SRCLANG = ', '  var V236_LS_TOLANG = ', '  var V236_YT_LANG_ALL = null;',
           '  var V236_YT_BUF_TIMEOUT_MS = ']:
    i = html.find(ln)
    if i >= 0:
        j = html.find('\n', i)
        pieces.append(html[i:j])
for fn in ['v232YtFoldPaint', 'v232YtFoldToggle', 'v232YtScrollToPlayer', 'v232YtAfterPick',
           'v232YtNormalizeSecs', 'v232YtAutoResumeSecs', 'v232YtAutoResumeOn', 'v232YtCapStatusPaint', 'v232YtCapStatusSet',
           'v232YtPaintTexts', 'v232YtCancelResume', 'v232YtArmResume', 'v232YtAutoResumeSet', 'v232YtAutoResumeToggle',
           'v232YtCapStart', 'v232YtCapStop', 'v232YtCapToggle', 'v232YtErrCode', 'v232YtAudioEvent',
           'v232YtPauseNow', 'v232YtHandleSentence', 'v232YtSentenceFail',
           'v232YtSpkSR', 'v232YtSpkLangTag', 'v232YtSpkPlaying', 'v232YtSpkAbortRecog', 'v232YtSpkStopTimer',
           'v232YtSpkKick', 'v232YtSpkStart', 'v232YtSpkStop', 'v232YtSpkToggle', 'v232YtSpkListen', 'v232YtSpkCommit',
           'v223YtLsGet', 'v223YtLsSet', 'v223YtTime', 'v223YtTimeMs', 'v223YtNotesLoad', 'v223YtNotesSave', 'v223YtNoteFind', 'v223YtNoteAdd', 'v223YtNotesHtml', 'v223YtNotesPaint',
           'v223YtTrOn', 'v223YtTranslate', 'v236YtEsc', 'v236YtWordsList', 'v236YtNormTok', 'v236YtWordsText', 'v236YtOrigHtml', 'v236YtOrigPaint',
           'v236YtLangCodes', 'v236YtLangName', 'v236YtSrcLangNow', 'v236YtToLangNow', 'v236YtLangPaint', 'v223YtBufHide', 'v223YtBufShow',
           'v225YtResultsHtml', 'v225YtResultsPaint']:
    src = func_src(html, fn)
    if not src:
        print('  !! missing function', fn)
    pieces.append(src)
_i = html.find('  V232_YT_CAP.autoResume = v232YtAutoResumeOn();')
_j = html.find('}catch(eW232){}', _i)
pieces.append(html[_i:_j + len('}catch(eW232){}')])

MOCK_HEAD = r'''
var __I18N = ''' + json.dumps(i18n_map, ensure_ascii=False) + r''';
var uiLang = 'ko';
function v215T(k, p){
  var m = __I18N[k];
  var s = m ? (m[uiLang] || m.ko || m.en || k) : k;
  if(p){ for(var q in p){ s = s.split('{' + q + '}').join(String(p[q])); } }
  return s;
}
function v215Esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
function v215UiLang(){ return uiLang; }
var __els = {};
function __mkEl(id){
  var e = { id:id, style:{ setProperty:function(k,v){ this[k]=v; } }, _attrs:{}, hidden:false, innerHTML:'', textContent:'', value:'', placeholder:'', title:'', scrollTop:0, disabled:false,
    scrollIntoView:function(){},
    setAttribute:function(k,v){ this._attrs[k]=String(v); }, getAttribute:function(k){ return this._attrs[k] != null ? this._attrs[k] : null; },
    removeAttribute:function(k){ delete this._attrs[k]; },
    classList:{ _c:{}, add:function(k){ this._c[k]=1; }, remove:function(k){ delete this._c[k]; }, toggle:function(k){ if(this._c[k]) delete this._c[k]; else this._c[k]=1; }, contains:function(k){ return !!this._c[k]; } },
    addEventListener:function(){}, querySelector:function(){ return null; }, querySelectorAll:function(){ return []; } };
  return e;
}
function __el(id){ if(!__els[id]) __els[id]=__mkEl(id); return __els[id]; }
['v223YtResults','v232YtFoldBtn','v223YtStatus','v223YtFrame','v232YtCapBtn','v232YtAutoResumeBtn','v232YtCapStatus','v232YtSpkBtn','v223YtCurBox','v223YtOrig','v223YtTrans','v223YtNotes','v223YtBufOverlay','v223YtBufText','v236YtSrcLang','v236YtToLang'].forEach(__el);
__els['v223YtBufOverlay'].hidden = true; __els['v232YtSpkBtn'].hidden = true;
function v215El(id){ return __els[id] || null; }
var document = { getElementById:function(id){ return __els[id] || null; }, body:{ classList:{ add:function(){}, remove:function(){} } }, createElement:function(){ return __mkEl('x'); }, head:{ appendChild:function(){} } };
var __store = {};
var localStorage = { getItem:function(k){ return __store[k]==null ? null : __store[k]; }, setItem:function(k,v){ __store[k]=String(v); }, removeItem:function(k){ delete __store[k]; } };
var __timers = [], __seq = 0, __toasts = [];
function setTimeout(fn, ms){ var id=++__seq; __timers.push({ id:id, fn:fn, ms:ms, dead:false }); return id; }
function clearTimeout(id){ for(var i=0;i<__timers.length;i++) if(__timers[i].id===id) __timers[i].dead=true; }
function setInterval(fn, ms){ return ++__seq; }
function clearInterval(){}
function v215Toast(m){ __toasts.push(String(m)); }
function __runTimers(maxMs){ for(var i=0;i<__timers.length;i++){ var t=__timers[i]; if(!t.dead && t.ms <= (maxMs==null?99999:maxMs)){ t.dead=true; t.fn(); } } }
function __then(v){ return { then:function(ok,bad){ var out; try{ out = ok ? ok(v) : v; }catch(e){ if(bad) return bad(e); throw e; } if(out && typeof out.then === 'function') return out; return __then(out); } }; }
var __transCalls = [], __paused = 0, __played = 0, __speaking = false;
function gtxTranslate(text, from, to){ __transCalls.push([text, from, to]); return __then('[번역] ' + text); }
var AND = null;
var window = {};
var speaking = false;
function FakeSR(){ this.started = 0; this.aborted = 0; }
FakeSR.prototype.start = function(){ this.started++; if(this.onstart) this.onstart(); };
FakeSR.prototype.abort = function(){ this.aborted++; };
FakeSR.prototype.stop = function(){};
var SpeechRecognition = FakeSR;
'''
RUN = r'''
var __out = {};
/* 코드 매핑 */
__out.e1 = v232YtErrCode('fgs-perm:SecurityException');
__out.e3 = v232YtErrCode('mp-null');
__out.e8 = v232YtErrCode('svc-start:ForegroundServiceStartNotAllowedException');
__out.e6 = v232YtErrCode('ar-exc:IllegalStateException');
__out.e10 = v232YtErrCode('act-exc:RuntimeException');
__out.eEmpty = v232YtErrCode('');
/* 실패 → 코드 배지 + 스피커 듣기 버튼 */
V223_YT.open = true; V223_YT.videoId = 'abc12345678'; V223_YT.srcLang = 'ko'; V223_YT.toLang = 'en'; V223_YT.trOn = true;
var __pstate = 2;
V223_YT.player = { getCurrentTime:function(){ return 5.0; }, pauseVideo:function(){ __pstate = 2; __paused++; }, playVideo:function(){ __pstate = 1; __played++; },
  getPlayerState:function(){ return __pstate; }, unMute:function(){ __out.unmuted = true; }, setVolume:function(v){ __out.vol = v; } };
AND = { startYtAudioCapture:function(){ return 'asking'; }, stopYtAudioCapture:function(){ return true; } };
v232YtCapStart();
__out.starting0 = V232_YT_CAP.starting;
window.jb232YtAudioEvent('error', 'fgs-perm:SecurityException');
__out.statusErr = __els['v232YtCapStatus'].textContent;
__out.spkVisible1 = __els['v232YtSpkBtn'].hidden === false;
__out.spkLabel1 = __els['v232YtSpkBtn'].textContent;
__out.onAfterErr = V232_YT_CAP.on;
__out.offer1 = V232_YT_SPK.offer;
/* 스피커 듣기 시작 */
v232YtSpkToggle();
__out.spkOn = V232_YT_SPK.on;
__out.statusSpk = __els['v232YtCapStatus'].textContent;
__out.spkVisible2 = __els['v232YtSpkBtn'].hidden === false;
__out.spkLabel2 = __els['v232YtSpkBtn'].textContent;
__out.spkPlaying = __played;
__out.unmuted = __out.unmuted;
__out.vol = __out.vol;
/* 타이머 → v232YtSpkListen 이 FakeSR 시작 */
__runTimers(200);
var r1 = V232_YT_SPK.recog;
__out.recStarted = !!(r1 && r1.started === 1);
__out.recLang = r1 ? r1.lang : '';
/* 최종 결과 → 220ms 뒤 commit → pause + 번역 + 노트 */
r1.onresult({ resultIndex:0, results:[{ isFinal:true, 0:{ transcript:'안녕하세요' } }] });
__runTimers(300);
__out.pausedAfterCommit = __paused;
__out.origAfter = __els['v223YtOrig'].textContent;
__out.transAfter = __els['v223YtTrans'].textContent;
__out.notesCount = JSON.parse(localStorage.getItem('jb223_yt_notes_v1') || '[]').length;
__out.recClosed = (V232_YT_SPK.recog === null);
/* 읽어 주는 중에는 마이크를 열지 않는다 */
speaking = true;
v232YtSpkListen();
__out.noRecWhileSpeaking = (V232_YT_SPK.recog === null);
speaking = false;
/* 멈춘 영상에서는 열지 않는다 */
V223_YT.player.getPlayerState = function(){ return 2; };
v232YtSpkListen();
__out.noRecWhilePausedVideo = (V232_YT_SPK.recog === null);
V223_YT.player.getPlayerState = function(){ return 1; };
/* 끄기 */
v232YtSpkStop(false);
__out.spkOff = V232_YT_SPK.on;
__out.statusStopped = V232_YT_CAP.status;
/* 20초 시작 타임아웃 */
AND = { startYtAudioCapture:function(){ return 'asking'; }, stopYtAudioCapture:function(){ return true; } };
v232YtCapStart();
__out.starting1 = V232_YT_CAP.starting;
__runTimers(20000);
__out.startingAfterTimeout = V232_YT_CAP.starting;
__out.statusTimeout = __els['v232YtCapStatus'].textContent;
__out.offerAfterTimeout = V232_YT_SPK.offer;
__out.spkVisibleAfterTimeout = __els['v232YtSpkBtn'].hidden === false;
'''
script = MOCK_HEAD + '\n'.join(pieces) + '\n' + RUN + '\nJSON.stringify(__out);'
o = {}
try:
    esprima.parseScript(MOCK_HEAD + RUN)
    o = json.loads(quickjs.Context().eval(script))
except Exception as exc:
    print('  quickjs 실행 오류:', str(exc)[:500])
    import traceback
    try:
        m = re.search(r'<(?:input|eval)>:(\d+)', str(exc))
        if m:
            ls = script.splitlines(); ln = int(m.group(1))
            print('  line', ln, ':', ls[ln-1][:200] if 0 < ln <= len(ls) else '')
    except Exception:
        pass
    o = {}

check('quickjs — 오류 코드 매핑 E1/E3/E8/E6/E10 · 빈 detail 은 코드 없음',
      o.get('e1') == 'E1' and o.get('e3') == 'E3' and o.get('e8') == 'E8' and o.get('e6') == 'E6'
      and o.get('e10') == 'E10' and o.get('eEmpty') == '', str([o.get('e1'), o.get('e3'), o.get('e8'), o.get('e6'), o.get('e10')]))
check('quickjs — error 이벤트(fgs-perm) → 상태 배지에 원인 안내 + " · E1" · on=false · 🔊 버튼 보임("🔊 스피커 듣기로 계속") · offer=true',
      '영상 소리를 직접 가져오지 못했어요' in (o.get('statusErr') or '') and (o.get('statusErr') or '').endswith('· E1')
      and o.get('onAfterErr') is False and o.get('spkVisible1') is True
      and o.get('spkLabel1') == '🔊 스피커 듣기로 계속' and o.get('offer1') is True, str(o.get('statusErr'))[-30:])
check('quickjs — v232YtSpkToggle → 스피커 듣기 on · 상태 "🔊 스피커 듣기 중 …" · 버튼 라벨 "🔊 스피커 듣기 끄기" · 영상 음소거 해제·vol 100·재생',
      o.get('spkOn') is True and '스피커 듣기 중' in (o.get('statusSpk') or '')
      and o.get('spkLabel2') == '🔊 스피커 듣기 끄기' and o.get('spkVisible2') is True
      and o.get('unmuted') is True and o.get('vol') == 100 and (o.get('spkPlaying') or 0) >= 1, str(o.get('statusSpk'))[:30])
check('quickjs — 타이머 뒤 v232YtSpkListen → SpeechRecognition 시작 · lang 은 영상 언어(ko → ko-KR)',
      o.get('recStarted') is True and o.get('recLang') == 'ko-KR', str(o.get('recLang')))
check('quickjs — 최종 결과 → 마이크 닫고 영상 즉시 멈춤 · "원문" + 번역 : [번역] … · 📝 문장 기록 노트 저장 (내부 캡처와 같은 경로)',
      o.get('recClosed') is True and (o.get('pausedAfterCommit') or 0) >= 1
      and o.get('origAfter') == '"안녕하세요"' and o.get('transAfter') == '번역 : [번역] 안녕하세요'
      and o.get('notesCount') == 1, str([o.get('origAfter'), o.get('transAfter'), o.get('notesCount')]))
check('quickjs — 읽어 주는 중(speaking)에는 마이크를 열지 않는다 · 멈춘 영상에서도 열지 않는다',
      o.get('noRecWhileSpeaking') is True and o.get('noRecWhilePausedVideo') is True)
check('quickjs — v232YtSpkStop → off · 상태 비움 · 라벨 토스트',
      o.get('spkOff') is False and o.get('statusStopped') == '')
check('quickjs — 시작 20초 타임아웃 → starting=false · 상태 "소리 캡처 응답이 없어요 …" · offer=true · 🔊 버튼 보임',
      o.get('starting1') is True and o.get('startingAfterTimeout') is False
      and '소리 캡처 응답이 없어요' in (o.get('statusTimeout') or '')
      and o.get('offerAfterTimeout') is True and o.get('spkVisibleAfterTimeout') is True, str(o.get('statusTimeout'))[:40])

print('\n결과: %d개 검사 중 %d개 실패' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('ALL PASS')
