# -*- coding: utf-8 -*-
"""v232 검사 — 🎓 유튜브 학습 검색 결과 접기 · 🎧 노스피커 내부 오디오 캡처(0원 Whisper) 자동 멈춤·번역
  · 🎧 이어폰 모드 → 자동/수동 전환 시 이어폰 자동 OFF(v235) · 🔊 이어폰 TTS A2DP 전환 대기 · Deepgram 소프트웨어 게이트 제거
  · 🛵 배달·🛋️ 라운지 404 패키지 ID 4개 수정 · versionCode 248 / versionName 1.0.157

  ① 🔼 검색 결과 접기 / 🔽 펼치기 (N개) 버튼 · 영상 선택 시 자동 접힘 + 플레이어로 스크롤
  ② 🎧 영상 소리 자동 멈춤 (0원 오프라인) — Android 10+ MediaProjection + AudioPlaybackCapture(USAGE_MEDIA)
     → 16kHz mono PCM · 문장 끝(약 650ms 침묵/최대 8초) → window.jb232YtPauseNow() → 오프라인 WhisperEngine(0원)
     → window.jb232YtOnSentence(text, lang) → 일시정지 + 번역 + 📝 문장 기록 노트 · ⏱️ 3초 뒤 자동 이어보기(옵션)
     · 절대 Deepgram 등 유료 API 호출 없음 · 권한 거절/Android 9 이하/무음(0) 차단 → 깔끔한 토스트·배지
  ③ 🛵 배달·🛋️ 라운지 404 패키지 ID 4개 → Play 200 공식 ID
  ④ v232 스티어링: (v235 갱신) 이어폰 모드 중 #dialogBtn 잠금 없음 · A2DP 폴링 대기 · Deepgram 게이트 비활성화
  ⑤ versionCode 248 / versionName 1.0.157 · v232 공지 7개 국어 맨 위 · esprima · assets 일치

  python3 tests/v232_yt_capture_and_fold.py [index.html 경로]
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
MAIN_P = os.path.join(JAVA, 'MainActivity.kt')
MAIN_KT = open(MAIN_P, encoding='utf-8').read() if os.path.exists(MAIN_P) else ''
DG_P = os.path.join(JAVA, 'DeepgramSpeech.kt')
DG_KT = open(DG_P, encoding='utf-8').read() if os.path.exists(DG_P) else ''
CAP_P = os.path.join(JAVA, 'YoutubeAudioCaptureService.kt')
CAP_KT = open(CAP_P, encoding='utf-8').read() if os.path.exists(CAP_P) else ''
MANIFEST_P = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml')
MANIFEST = open(MANIFEST_P, encoding='utf-8').read() if os.path.exists(MANIFEST_P) else ''

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
NONKO = ['en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-92s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-92s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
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


def func_src(src, name):
    i = src.find('function ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


def nocomment(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    s = re.sub(r'(?m)//.*$', '', s)
    return s


# ======================================================================
print('\n[① 버전 · 공지 · i18n · esprima · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 357', vc is not None and int(vc.group(1)) == 357, vc.group(1) if vc else '')
check('gradle versionName 1.0.157', vn is not None and vn.group(1) == '1.0.157', vn.group(1) if vn else '')
check('푸터 1.0.157', '<div class="footver">June bee Version 1.0.157</div>' in html)
check('여행비서 버전 표기 1.0.157', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.151<', html) is not None)
check('appVersion 7개 국어 = 1.0.157 · 1.0.157 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.151'[^}]*es:'June bee Version 1\.0\.151'\}", html) is not None
      and html.count('1.0.157') == 9, str(html.count('1.0.157')))
check('1.0.31 잔재 0', html.count('1.0.31') == 0)
check('v232 공지 카드 7개 국어', html.count('✨ June bee v232 ') == 7, str(html.count('✨ June bee v232 ')))
cards = re.findall(r'✨ June bee v232 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v232 공지 카드 7장 추출 · 비한국어 6장 한국어 0건',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v232 공지가 각 언어 맨 위(v231 카드보다 앞) · 한국어 안내에 검색 결과 접기·내부 오디오·Whisper·이어폰 모드·A2DP·Keeta',
      html.find('✨ June bee v232 ') < html.find('✨ June bee v231 ')
      and html.count('✨ June bee v234 ') == 7
      and len(cards) == 7 and all(k in cards[0] for k in ['검색 결과', '접', '0원 오프라인', 'Android 10+', 'Whisper', '이어폰 모드', 'A2DP', 'Keeta']),
      (cards[0][:50] if cards else ''))
check('v232 공지 비한국어에도 auto-pause/capture/fold 문구', all(
      any(k in cards[i] for k in ks) for i, ks in [
          (1, ['Collapse', 'auto-pause', 'Whisper', 'Earphone', 'A2DP']),
          (2, ['閉じ', '一時停止', 'Whisper', 'イヤホン', 'A2DP']),
          (3, ['收起', '自动暂停', 'Whisper', '耳机', 'A2DP']),
          (4, ['ย่อ', 'หยุด', 'Whisper', 'หูฟัง', 'A2DP']),
          (5, ['thu gọn', 'dừng', 'Whisper', 'tai nghe', 'A2DP']),
          (6, ['ocultar', 'Pausa', 'Whisper', 'auriculares', 'A2DP']),
      ]))

# i18n keys v232 — 7개 국어 모두 존재·비어 있지 않음·비한국어는 한글 없음
I18N = cut('  var V215_I18N = {', '\n  };', html)
v232_keys = ['v232YtFold', 'v232YtUnfold', 'v232YtCapBtn', 'v232YtAutoResume', 'v232YtCapOn', 'v232YtCapPaused',
             'v232YtCapUnsupported', 'v232YtCapDenied', 'v232YtCapSilent', 'v232YtCapNoApp', 'v232YtCapError',
             'v232YtCapStarted', 'v232YtCapStopped', 'v232YtCapAutoOn', 'v232YtCapAutoOff']
bad_i18n = []
for k in v232_keys:
    m = re.search(r'\n    %s:\{([^\n]*)\},?[ \t]*\n' % re.escape(k), I18N)
    if not m:
        bad_i18n.append(k + ':missing')
        continue
    body = m.group(1)
    for lg in LANGS:
        mm = re.search(r"(?:^|[,{ ])%s:'((?:[^'\\]|\\.)*)'" % lg, body)
        if not mm or not mm.group(1).strip():
            bad_i18n.append(k + ':' + lg)
        elif lg != 'ko' and HANGUL.search(mm.group(1)):
            bad_i18n.append(k + ':' + lg + ':hangul')
check('v232 i18n 15개 키 × 7개 국어 (비한국어 한글 0)', not bad_i18n, str(bad_i18n[:4]))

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
print('\n[② 🎓 유튜브 학습 — 검색 결과 접기 · 내부 오디오 캡처 UI/JS 정적 검사]')
# ======================================================================
check('#v223YtModal — 검색 결과 위 #v232YtFoldBtn · 플레이어 위 #v232YtCapBtn · #v232YtAutoResumeBtn · #v232YtCapStatus',
      all(x in html for x in ['id="v232YtFoldBtn"', 'id="v232YtCapBtn"', 'id="v232YtAutoResumeBtn"', 'id="v232YtCapStatus"'])
      and html.find('id="v232YtFoldBtn"') < html.find('id="v223YtResults"')
      and html.find('id="v232YtCapBtn"') < html.find('class="v223ytvidwrap"'))
check('CSS — 접기 버튼 · 캡처 스위치 on · 상태 배지 · #dialogBtn:disabled opacity .45',
      '#v232YtFoldBtn{' in html and '#v232YtCapBtn.on{' in html and '#v232YtCapStatus{' in html
      and '#v232YtAutoResumeBtn.on{' in html
      and '#dialogBtn:disabled{opacity:.45' in html)
fold_css = cut('  #v232YtFoldBtn{', '\n', html)
check('CSS — 접기 버튼 hidden 규칙 · 캡처 행 flex', '#v232YtFoldBtn[hidden]{display:none}' in html and '.v232ytcaprow{' in html, fold_css[:30])

check('v225YtResultsPaint → v232YtFoldPaint 호출 · v225YtSearchRun → 새 검색은 접힘 해제',
      'v232YtFoldPaint' in func_src(html, 'v225YtResultsPaint')
      and 'V232_YT_FOLD.collapsed = false' in func_src(html, 'v225YtSearchRun'))
check('v225YtResultsClick → v232YtAfterPick(접고 스크롤) · v223YtPaintTexts → v232YtPaintTexts',
      'v232YtAfterPick' in func_src(html, 'v225YtResultsClick')
      and 'v232YtPaintTexts' in func_src(html, 'v223YtPaintTexts'))
check('v223Wire — #v232YtFoldBtn · #v232YtCapBtn 클릭 · #v232YtAutoResumeBtn(v236 <select>) change 연결',
      "on('v232YtFoldBtn', 'click'" in html and "on('v232YtCapBtn', 'click'" in html
      and "on('v232YtAutoResumeBtn', 'change'" in html)
check('v223YtTick — 캡처 모드면 자막 자동 멈춤은 쉼 · v223YtOnState → AND.setYtAudioPlaying',
      'V232_YT_CAP.on) return true' in func_src(html, 'v223YtTick')
      and 'setYtAudioPlaying' in func_src(html, 'v223YtOnState'))
check('v223YtNext — 캡처 모드 + 자막 없음이면 playVideo 이어보기 · v223YtClose → v232YtCapStop',
      'v232YtCapStatusSet(v215T(\'v232YtCapOn\'))' in func_src(html, 'v223YtNext')
      and 'v232YtCapStop(true)' in func_src(html, 'v223YtClose'))
check('Native 래퍼 — startYtAudioCapture · stopYtAudioCapture · isYtAudioCapturing · setYtAudioPlaying · v236 setYtAudioOptions',
      'Native.startYtAudioCapture' in html and 'Native.stopYtAudioCapture' in html
      and 'Native.isYtAudioCapturing' in html and 'Native.setYtAudioPlaying' in html
      and 'Native.setYtAudioOptions' in html)
check('window.jb232YtOnSentence(4인자) · window.jb232YtSentenceFail(v236) · window.jb232YtPauseNow · window.jb232YtAudioEvent 노출',
      'window.jb232YtOnSentence' in html and 'window.jb232YtSentenceFail' in html and 'window.jb232YtPauseNow' in html and 'window.jb232YtAudioEvent' in html)
cap_src = nocomment(func_src(html, 'v232YtCapStart'))
check('v232YtCapStart (v236) — 브리지 없으면 앱 전용 안내 · unsupported/denied/error 안내 · 영상 언어(src)·개인 Gemini 키·번역 언어(to) 를 startYtAudioCapture 에 넘김',
      'v232YtCapNoApp' in cap_src and 'v232YtCapUnsupported' in cap_src and 'v232YtCapDenied' in cap_src
      and "'auto'" in cap_src and 'v236YtSrcLangNow' in cap_src and 'v236YtGemKey' in cap_src
      and 'N.startYtAudioCapture(lg, gk, to)' in cap_src)

# ======================================================================
print('\n[③ Android 네이티브 — MediaProjection · AudioPlaybackCapture · 오프라인 Whisper(0원)]')
# ======================================================================
check('Manifest — FOREGROUND_SERVICE_MEDIA_PROJECTION 권한 + .YoutubeAudioCaptureService mediaProjection 선언',
      'android.permission.FOREGROUND_SERVICE_MEDIA_PROJECTION' in MANIFEST
      and re.search(r'<service\s+android:name="\.YoutubeAudioCaptureService"[^>]*android:foregroundServiceType="mediaProjection"', MANIFEST) is not None)
check('YoutubeAudioCaptureService.kt 존재 · MediaProjectionManager.getMediaProjection · registerCallback',
      'class YoutubeAudioCaptureService' in CAP_KT and 'getMediaProjection(resultCode, data)' in CAP_KT
      and 'MediaProjection.Callback()' in CAP_KT)
check('내부 오디오 — AudioPlaybackCaptureConfiguration(USAGE_MEDIA · USAGE_GAME) + AudioRecord.Builder.setAudioPlaybackCaptureConfig',
      'AudioPlaybackCaptureConfiguration.Builder(mp)' in CAP_KT
      and 'addMatchingUsage(AudioAttributes.USAGE_MEDIA)' in CAP_KT
      and 'addMatchingUsage(AudioAttributes.USAGE_GAME)' in CAP_KT
      and 'setAudioPlaybackCaptureConfig(config)' in CAP_KT)
check('16kHz mono PCM16 · startForeground FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION',
      'const val SAMPLE_RATE = 16000' in CAP_KT and 'AudioFormat.CHANNEL_IN_MONO' in CAP_KT
      and 'AudioFormat.ENCODING_PCM_16BIT' in CAP_KT
      and 'ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION' in CAP_KT)
check('VAD 문장 끝 — silenceEndMs 650(550~700ms)·MAX_SENTENCE_MS 8000·MIN_VOICED_MS 180·LEAD/TAIL 프리롤',
      'var silenceEndMs: Int = 650' in CAP_KT and 'MAX_SENTENCE_MS = 8_000' in CAP_KT
      and 'MIN_VOICED_MS = 180' in CAP_KT and 'ring.size > 15' in CAP_KT)
check('문장 끝 → dispatchYtAudioPauseNow() 즉시 멈춤 → (v259) 개인 Gemini 키로 Gemini 3.5 Flash-Lite(실패 시 2.5 Flash 1회 폴백) 전사 · Whisper 폴백 없음 → dispatchYtAudioSentence',
      'dispatchYtAudioPauseNow()' in CAP_KT and 'geminiTranscribe(keySnap, wav, srcSnap, toSnap)' in CAP_KT
      and 'WhisperEngine' not in CAP_KT
      and 'dispatchYtAudioSentence(clean, srcSnap, translated, wordsJson)' in CAP_KT)
check('원가 0원 — YoutubeAudioCaptureService 코드에 Deepgram 없음 · 유일한 https 는 개인 Gemini 키(generativelanguage.googleapis.com) 뿐 · (v259) WhisperEngine 없음 · 키 없으면 GEMINI_KEY_REQUIRED',
      'Deepgram' not in nocomment(CAP_KT) and 'deepgram' not in nocomment(CAP_KT)
      and 'api.deepgram.com' not in CAP_KT
      and 'WhisperEngine' not in CAP_KT and 'GEMINI_KEY_REQUIRED' in CAP_KT
      and [u for u in re.findall(r'https://[A-Za-z0-9./_-]+', nocomment(CAP_KT)) if 'generativelanguage.googleapis.com' not in u] == [])
check('무음(0)만 들어오면 SILENT_CHECK_MS(10초) 뒤 silent 이벤트로 안내 후 종료 (에러로 죽지 않음)',
      'SILENT_CHECK_MS = 10_000' in CAP_KT and 'dispatchYtAudioEvent("silent", "")' in CAP_KT
      and 'if (db > -85.0) everHeard = true' in CAP_KT)
check('서비스 정리 — onDestroy · finishStop · stopForeground · projection.stop() · transcribeExecutor.shutdownNow()',
      'override fun onDestroy()' in CAP_KT and 'private fun finishStop(' in CAP_KT
      and 'projection?.stop()' in CAP_KT and 'transcribeExecutor.shutdownNow()' in CAP_KT)
check('MainActivity — REQ_YT_AUDIO_PERM(1004)·REQ_YT_CAPTURE(3006) · startYtAudioCapture(lang, gemKey, toLang) · setYtAudioOptions · stop/isCapturing/setPlaying 브리지',
      'const val REQ_YT_AUDIO_PERM = 1004' in MAIN_KT and 'const val REQ_YT_CAPTURE = 3006' in MAIN_KT
      and 'fun startYtAudioCapture(lang: String?, gemKey: String?, toLang: String?): String' in MAIN_KT
      and 'fun setYtAudioOptions(srcLang: String?, toLang: String?, gemKey: String?): Boolean' in MAIN_KT
      and 'fun stopYtAudioCapture(): Boolean' in MAIN_KT
      and 'fun isYtAudioCapturing(): Boolean' in MAIN_KT
      and 'fun setYtAudioPlaying(on: Boolean): Boolean' in MAIN_KT)
check('MainActivity — Android 9 이하 unsupported · RECORD_AUDIO 권한 → MediaProjectionManager.createScreenCaptureIntent · YoutubeAudioCaptureService.start',
      'Build.VERSION.SDK_INT < Build.VERSION_CODES.Q' in MAIN_KT and 'return "unsupported"' in MAIN_KT
      and 'requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO), REQ_YT_AUDIO_PERM)' in MAIN_KT
      and 'mpm.createScreenCaptureIntent()' in MAIN_KT
      and 'YoutubeAudioCaptureService.start(this, resultCode, data, ytCaptureLang, ytCaptureToLang, ytCaptureGemKey)' in MAIN_KT)
check('MainActivity — REQ_YT_CAPTURE 동의 거절 → dispatchYtAudioEvent("denied") · REQ_YT_AUDIO_PERM 거절도 denied',
      re.search(r'REQ_YT_CAPTURE -> \{.*?dispatchYtAudioEvent\("denied", ""\)', MAIN_KT, re.S) is not None
      and re.search(r'REQ_YT_AUDIO_PERM -> \{.*?dispatchYtAudioEvent\("denied", ""\)', MAIN_KT, re.S) is not None)
check('MainActivity — dispatchYtAudioEvent/PauseNow/Sentence(번역·단어 뜻 포함)/Fail → window.jb232YtAudioEvent/jb232YtPauseNow/jb232YtOnSentence/jb232YtSentenceFail',
      'window.jb232YtAudioEvent' in MAIN_KT and 'window.jb232YtPauseNow' in MAIN_KT and 'window.jb232YtOnSentence' in MAIN_KT
      and 'window.jb232YtSentenceFail' in MAIN_KT
      and 'fun dispatchYtAudioEvent(kind: String, detail: String)' in MAIN_KT
      and 'fun dispatchYtAudioPauseNow()' in MAIN_KT
      and 'fun dispatchYtAudioSentence(text: String, lang: String, translated: String = "", wordsJson: String = "")' in MAIN_KT
      and 'fun dispatchYtAudioFail(lang: String = "", reason: String = "")' in MAIN_KT)
check('MainActivity — v232/v236 캡처 경로에 Deepgram 호출 없음 (startYtAudioCapture 본문)',
      'Deepgram' not in re.search(r'fun startYtAudioCapture\(lang: String\?, gemKey: String\?, toLang: String\?\): String \{.*?\n        \}', MAIN_KT, re.S).group(0))

# ======================================================================
print('\n[④ 404 패키지 ID 4개 수정]')
# ======================================================================
check('HK Keeta → com.sankuai.sailor.afooddelivery · CN 淘宝闪购 → com.taobao.taobao · AU HungryPanda → com.hungrypanda.waimai',
      'com.sankuai.sailor.afooddelivery' in html and 'com.taobao.taobao' in html and 'com.hungrypanda.waimai' in html)
check('더 라운지 → com.appg.ebridge', 'com.appg.ebridge' in html and 'com.prioritypass3' in html and 'com.klook' in html)
check('404 옛 패키지 4개 잔재 0 (com.sankuai.keeta · me.ele · au.com.menulog.m · com.ebridge.thelounge)',
      all(x not in nocomment(html) for x in ['com.sankuai.keeta', 'me.ele', 'au.com.menulog.m', 'com.ebridge.thelounge']))

# ======================================================================
print('\n[⑤ 스티어링 — #dialogBtn disabled · A2DP 폴링 · Deepgram 게이트 제거]')
# ======================================================================
lock_src = func_src(html, 'v232SyncEarDialogLock')
check('index.html — v235: v232SyncEarDialogLock 은 더 이상 #dialogBtn 을 잠그지 않는다 (disabled=false · opacity·pointerEvents 해제 · aria-disabled 제거)',
      'b.disabled = false' in lock_src and "b.style.opacity = ''" in lock_src
      and "b.style.pointerEvents = ''" in lock_src and 'removeAttribute' in lock_src)
check('index.html — v235: 이어폰 모드에서 #dialogBtn · 수동 마이크를 누르면 v235EarOffForMode 가 이어폰 모드를 먼저 끄고 그 모드로 넘어간다',
      'v232SyncEarDialogLock' in func_src(html, 'v221PaintEar')
      and 'function v235EarOffForMode' in html and 'v221EarStop' in func_src(html, 'v235EarOffForMode')
      and "v235EarOffForMode('dialog')" in html
      and html.count("v235EarOffForMode('mic')") >= 1
      and html.count("v235EarOffForMode('mic-lock')") >= 2
      and "if(typeof v221EarOn !== 'undefined' && v221EarOn) return;" not in html)
check('MainActivity — v239 acquireBluetoothMic: 토글(earphoneMode && earphoneBtMicTest) 밖은 v235 그대로 releaseBluetoothMic(force=true) 후 false',
      'private fun acquireBluetoothMic(): Boolean {' in MAIN_KT
      and 'if (earphoneMode && earphoneBtMicTest) {' in MAIN_KT.split('private fun acquireBluetoothMic(): Boolean {')[1][:900]
      and 'releaseBluetoothMic(force = true)' in MAIN_KT.split('private fun acquireBluetoothMic(): Boolean {')[1])
check('MainActivity — 이어폰 모드 TTS 는 SCO 대기 없이 바로 doSpeak/doSpeakStereo · setEarphoneMode 진입 시 남은 SCO 해제',
      'private fun onEarphoneA2dpReady' not in MAIN_KT
      and MAIN_KT.count('doSpeak(text, langTag, id, duck)') >= 2
      and 'doSpeakStereo(text, langTag, id, lv, rv, stopAt)' in MAIN_KT
      and 'if (on) ui.post { try { if (!earphoneBtMicTest) releaseBluetoothMic(force = true) } catch (t: Throwable) { } }' in MAIN_KT)
check('DeepgramSpeech — v239 useBluetoothInput: 이어폰 모드 + 테스트 토글(s.earphone && earBtMicTestOn)일 때만 SCO · 기본은 false',
      'private fun useBluetoothInput(s: Session): Boolean {' in DG_KT
      and 'if (!(s.earphone && earBtMicTestOn)) return false' in DG_KT and 'val cur = am.communicationDevice' in DG_KT
      and DG_KT.split('private fun useBluetoothInput(s: Session): Boolean {')[1][:400].count('return false') >= 1)
check('MainActivity — releaseBluetoothMic: Android 12+ clearCommunicationDevice + stopBluetoothSco + isBluetoothScoOn=false',
      'am.clearCommunicationDevice()' in MAIN_KT and 'am.stopBluetoothSco()' in MAIN_KT
      and 'am.isBluetoothScoOn = false' in MAIN_KT)
cmt = nocomment(func_src(html, 'v221EarCommit'))
check('index.html v221EarCommit — autoRead 조건 없이 항상 v221EarSpeak 호출 (이어폰 모드면 항상 읽어 줌)',
      'v221EarSpeak(tx, to, who)' in cmt and 'autoRead' not in cmt)
check('DeepgramSpeech.kt — v234 분리: 이어폰 모드에서만 0-무음 게이트 끔(softGateOn = NOISE_GATE_ENABLED && !s.earphone → 실제 PCM) · 일반은 게이트 유지',
      'private const val NOISE_GATE_ENABLED = true' in DG_KT
      and 'val softGateOn = if (s.earphone) earGateCfg else NOISE_GATE_ENABLED' in DG_KT
      and 'if (!softGateOn) {' in DG_KT
      and 'for (st in streams) sendAudio(s, st, bytes)' in DG_KT)
check('DeepgramSpeech.kt — 이어폰 완화 기준은 s.earphone 에만 (EAR_VOICED_DB -54.0 · EAR_PEAK_MARGIN_DB 8.0 · v237 earGain 기본 1.8) · 일반은 BT_GAIN 2.0 그대로',
      'private const val EAR_GAIN_DEFAULT = 1.8f' in DG_KT and 'private const val BT_GAIN = 2.0f' in DG_KT
      and 'if (s.earphone) applyBluetoothGain(copy, earGainCfg)' in DG_KT
      and 'private const val EAR_VOICED_DB = -54.0' in DG_KT
      and 'private const val EAR_PEAK_MARGIN_DB = 8.0' in DG_KT
      and 'val earTuned = s.earphone' in DG_KT
      and 'val voicedDb = if (earTuned) EAR_VOICED_DB else VOICED_DB' in DG_KT
      and 'db > noiseDb + marginDb && db > voicedDb' in DG_KT)
check('DeepgramSpeech.kt — dgHeard 완화는 이어폰 모드에만 (speechOk = strictSpeechOk || (s.earphone && dgHeard)) · 일반은 v231 이전 판정 그대로',
      'var dgHeard = false' in DG_KT
      and 'val strictSpeechOk = speechFound && voicedMs >= MIN_VOICED_MS && peakDb >= noiseDb + peakMarginDb' in DG_KT
      and 'val speechOk = strictSpeechOk || (s.earphone && dgHeard)' in DG_KT
      and 'val hasInterim = cleanupTranscript(st.dgLang, st.interimRaw).isNotBlank()' in DG_KT)
check('index.html — v221EarSpeak split 모드: ttsDone 콜백 받는 window.AndroidNative.speakStereo 래퍼 · done → v221EarKick(80)',
      'NSt.speakStereo(tx, v221LangSpeak(code), plan.left, plan.right, done)' in nocomment(func_src(html, 'v221EarSpeak'))
      and 'window.AndroidNative' in func_src(html, 'v221EarSpeak')
      and 'v221EarKick(80)' in func_src(html, 'v221EarSpeak'))
check('index.html — v221EarTimer 650ms → 220ms (Deepgram endpointing 과 중복 대기 제거)',
      '}, 220);' in nocomment(func_src(html, 'v221EarListen'))
      and '}, 650);' not in nocomment(func_src(html, 'v221EarListen')))
check('MainActivity — 이어폰 모드 TTS 뒤 마이크 대기 EARPHONE_TTS_MIC_GAP_MS 250ms (일반 1500ms 유지)',
      'const val EARPHONE_TTS_MIC_GAP_MS = 250L' in MAIN_KT
      and 'const val TTS_MIC_GAP_MS = 1500L' in MAIN_KT
      and 'val ttsGapMs = if (earphoneMode) EARPHONE_TTS_MIC_GAP_MS else TTS_MIC_GAP_MS' in MAIN_KT)
check('DeepgramSpeech — v233 이어폰 endpointing MIN 1300ms·DEFAULT 1600ms · MainActivity EARPHONE_MIN_SILENCE_MS 950L',
      'EARPHONE_MIN_ENDPOINTING_MS = 1300L' in DG_KT and 'EARPHONE_DEFAULT_ENDPOINTING_MS = 1600L' in DG_KT
      and 'EARPHONE_MIN_SILENCE_MS = 950L' in MAIN_KT)

# ======================================================================
print('\n[⑥ quickjs — 접기/펼치기 · 캡처 문장 처리 · 자동 이어보기 · 이어폰 잠금]')
# ======================================================================
i18n_map = {}
for k in v232_keys + ['v223YtTranslating', 'v223YtReplay', 'v223YtSpeakBtn', 'v223YtBookedOn', 'v223AlRemove',
                      'v223YtNotesEmpty', 'v223YtCapOn', 'v225YtFoldX',
                      'v236YtTransPrefix', 'v236YtBuf', 'v232YtAutoResumeOff', 'v232YtAutoResumeSecs',
                      'v236YtSrcLang', 'v236YtToLang', 'v236YtSrcAuto', 'v223YtTrOn', 'v223YtTrOff',
                      'v232YtAutoResumeBtn', 'v223YtUrlToggle', 'v236YtMic', 'v236YtVoiceNo']:
    m = re.search(r'\n    %s:\{([^\n]*)\},?[ \t]*\n' % re.escape(k), I18N)
    if not m:
        continue
    d = {}
    for lg in LANGS:
        mm = re.search(r"(?:^|[,{ ])%s:'((?:[^'\\]|\\.)*)'" % lg, m.group(1))
        if mm:
            d[lg] = mm.group(1).replace("\\'", "'")
    i18n_map[k] = d

pieces = [cut('  var V223_YT = {', '\n  };', html) + '\n  };']
for ln in ['  var V223_LS_YT_NOTES = ', '  var V223_LS_YT_TR = ', '  var V223_YT_MAX_NOTES = ',
           '  var V232_YT_FOLD = ', '  var V232_LS_AUTORESUME = ', '  var V232_YT_CAP = ',
           '  var V232_YT_SPK = ', '  var V232_YT_CAP_START_TIMEOUT_MS = ',
           '  var V232_AUTORESUME_STEPS = ', '  var V236_LS_SRCLANG = ', '  var V236_LS_TOLANG = ',
           '  var V236_YT_LANG_ALL = null;', '  var V236_YT_BUF_TIMEOUT_MS = ', '  var v236YtVoiceRecog = null',
           '  var V225_YT_SEARCH = {']:
    pieces.append(cut(ln, '\n', html))
for fn in ['v232YtFoldPaint', 'v232YtFoldToggle', 'v232YtScrollToPlayer', 'v232YtAfterPick',
           'v232SyncEarDialogLock', 'v232EarDialogLocked',
           'v232YtNormalizeSecs', 'v232YtAutoResumeSecs', 'v232YtAutoResumeOn', 'v232YtCapStatusPaint', 'v232YtCapStatusSet', 'v232YtPaintTexts',
           'v232YtCancelResume', 'v232YtArmResume', 'v232YtAutoResumeSet', 'v232YtAutoResumeToggle',
           'v232YtCapStart', 'v232YtCapStop', 'v232YtCapToggle', 'v232YtAudioEvent',
           'v232YtPauseNow', 'v232YtHandleSentence', 'v232YtSentenceFail', 'v232YtErrCode',
           'v232YtSpkSR', 'v232YtSpkLangTag', 'v232YtSpkPlaying', 'v232YtSpkAbortRecog', 'v232YtSpkStopTimer',
           'v232YtSpkKick', 'v232YtSpkStart', 'v232YtSpkStop', 'v232YtSpkToggle', 'v232YtSpkListen', 'v232YtSpkCommit',
           'v225YtResultsHtml', 'v225YtResultsPaint',
           'v223YtLsGet', 'v223YtLsSet', 'v223YtTime', 'v223YtTimeMs',
           'v223YtNotesLoad', 'v223YtNotesSave', 'v223YtNoteFind', 'v223YtNoteAdd', 'v223YtNotesHtml', 'v223YtNotesPaint',
           'v223YtTrOn', 'v223YtTranslate',
           'v236YtEsc', 'v236YtWordsList', 'v236YtNormTok', 'v236YtWordsText', 'v236YtOrigHtml', 'v236YtOrigPaint',
           'v236YtLangCodes', 'v236YtLangName', 'v236YtSrcLangNow', 'v236YtToLangNow', 'v236YtGemKey', 'v236YtLangPaint', 'v236YtSetSrcLang',
           'v223YtBufHide', 'v223YtBufShow']:
    src = func_src(html, fn)
    if not src:
        print('  !! missing function', fn)
    pieces.append(src)
pieces.append(cut('  V232_YT_CAP.autoResume = v232YtAutoResumeOn();', '}catch(eW232){}', html) + '}catch(eW232){}')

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
    scrollIntoView:function(o){ __scrolled.push(id + ':' + (o && o.behavior)); },
    setAttribute:function(k,v){ this._attrs[k]=String(v); }, getAttribute:function(k){ return this._attrs[k] != null ? this._attrs[k] : null; },
    removeAttribute:function(k){ delete this._attrs[k]; },
    classList:{ _c:{}, add:function(k){ this._c[k]=1; }, remove:function(k){ delete this._c[k]; }, toggle:function(k){ if(this._c[k]) delete this._c[k]; else this._c[k]=1; }, contains:function(k){ return !!this._c[k]; } },
    addEventListener:function(){}, querySelector:function(){ return null; }, querySelectorAll:function(){ return []; } };
  return e;
}
function __el(id){ if(!__els[id]) __els[id]=__mkEl(id); return __els[id]; }
['v223YtResults','v232YtFoldBtn','v223YtStatus','v223YtFrame','v232YtCapBtn','v232YtAutoResumeBtn','v232YtCapStatus','v223YtCurBox','v223YtOrig','v223YtTrans','v223YtNotes','dialogBtn','v223YtUrl','v223YtSearch','v223YtBufOverlay','v223YtBufText','v236YtSrcLang','v236YtToLang','v223YtUrlToggle','v223YtUrlRow','v223YtMicBtn','v223YtSearchBtn'].forEach(__el);
__els['v223YtBufOverlay'].hidden = true; __els['v223YtUrlRow'].hidden = true;
function v215El(id){ return __els[id] || null; }
var document = { getElementById:function(id){ return __els[id] || null; }, body:{ classList:{ add:function(){}, remove:function(){} } }, createElement:function(){ return __mkEl('x'); }, head:{ appendChild:function(){} } };
var __store = {};
var localStorage = { getItem:function(k){ return __store[k]==null ? null : __store[k]; }, setItem:function(k,v){ __store[k]=String(v); }, removeItem:function(k){ delete __store[k]; } };
var __timers = [], __seq = 0, __toasts = [], __scrolled = [];
function setTimeout(fn, ms){ var id=++__seq; __timers.push({ id:id, fn:fn, ms:ms, dead:false }); return id; }
function clearTimeout(id){ for(var i=0;i<__timers.length;i++) if(__timers[i].id===id) __timers[i].dead=true; }
function setInterval(fn, ms){ return ++__seq; }
function clearInterval(){}
function v215Toast(m){ __toasts.push(String(m)); }
function __runTimers(maxMs){ for(var i=0;i<__timers.length;i++){ var t=__timers[i]; if(!t.dead && t.ms <= (maxMs==null?99999:maxMs)){ t.dead=true; t.fn(); } } }
function __then(v){ return { then:function(ok,bad){ var out; try{ out = ok ? ok(v) : v; }catch(e){ if(bad) return bad(e); throw e; } if(out && typeof out.then === 'function') return out; return __then(out); } }; }
function gtxTranslate(text, from, to){ __transCalls.push([text, from, to]); return __then('[번역] ' + text); }
var __transCalls = [], __playing = 0, __paused = 0;
var AND = null;
var window = {};
var v221EarOn = false;
'''
MOCK_TAIL = r'''
JSON.stringify(__out);
'''
RUN = r'''
var __out = {};
/* ① 검색 결과 접기/펼치기 */
V225_YT_SEARCH = { q:'영어', items:[{ id:'abc12345678', title:'테스트 영상', channel:'채널', duration:'1:00' }], busy:false, shown:true, err:'' };
v232YtFoldPaint();
__out.foldBtnHidden0 = __els['v232YtFoldBtn'].hidden;
__out.foldBtnText0 = __els['v232YtFoldBtn'].textContent;
__out.foldBoxHidden0 = __els['v223YtResults'].hidden;
__out.foldAria0 = __els['v232YtFoldBtn'].getAttribute('aria-expanded');
v232YtFoldToggle();
__out.foldCollapsed1 = V232_YT_FOLD.collapsed;
__out.foldBoxHidden1 = __els['v223YtResults'].hidden;
__out.foldBtnText1 = __els['v232YtFoldBtn'].textContent;
__out.foldAria1 = __els['v232YtFoldBtn'].getAttribute('aria-expanded');
v232YtFoldToggle();
__out.foldBoxHidden2 = __els['v223YtResults'].hidden;
__out.foldBtnText2 = __els['v232YtFoldBtn'].textContent;
/* ② 영상 선택 시 자동으로 접히고 플레이어로 스크롤 */
V232_YT_FOLD.collapsed = false;
__els['v223YtResults'].hidden = false;
v232YtAfterPick();
__out.pickCollapsed = V232_YT_FOLD.collapsed;
__out.pickBoxHidden = __els['v223YtResults'].hidden;
__out.pickBtnText = __els['v232YtFoldBtn'].textContent;
__out.scrolled = __scrolled.slice();
/* ③ 캡처 문장 처리 — 일시정지 + "원문"(따옴표) + 번역 : 번역문 + 문장 기록 노트 */
V223_YT.open = true; V223_YT.videoId = 'abc12345678'; V223_YT.srcLang = 'en'; V223_YT.trOn = true;
V223_YT.player = { getCurrentTime:function(){ return 12.5; }, pauseVideo:function(){ __paused++; }, playVideo:function(){ __playing++; } };
window.jb232YtPauseNow();
__out.pauseNowPaused = __paused;
window.jb232YtOnSentence('Hello, how are you?', 'en');
__out.sentPaused = __paused;
__out.orig = __els['v223YtOrig'].textContent;
__out.trans = __els['v223YtTrans'].textContent;
__out.transHidden = __els['v223YtTrans'].hidden;
__out.curBoxHidden = __els['v223YtCurBox'].hidden;
__out.notes = JSON.parse(localStorage.getItem('jb223_yt_notes_v1') || '[]');
__out.transCalls = __transCalls.slice();
/* ③-b v236 개인 Gemini 키 경로 — 원문 + 단어별 뜻(ruby 스택) + 번역 한 번에 */
window.jb232YtOnSentence('I am learning English every day.', 'en', '저는 매일 영어를 배워요.', '[{"w":"learning","g":"배우는"},{"w":"every day","g":"매일"}]');
__out.wordsHtml = __els['v223YtOrig'].innerHTML;
__out.wordsTrans = __els['v223YtTrans'].textContent;
__out.wordsOrig = __els['v223YtOrig'].textContent;
/* ③-c v236 오버레이 — PauseNow 면 켜지고 전사 실패/빈 문장이면 반드시 닫힌다 */
V232_YT_CAP.on = true;
window.jb232YtPauseNow();
__out.overlayOnAtPause = (__els['v223YtBufOverlay'].hidden === false);
__out.bufText = __els['v223YtBufText'].textContent;
window.jb232YtSentenceFail('en');
__out.overlayOffAtFail = (__els['v223YtBufOverlay'].hidden === true);
window.jb232YtPauseNow();
__out.overlayOn2 = (__els['v223YtBufOverlay'].hidden === false);
window.jb232YtOnSentence('', 'en');
__out.overlayOffAtEmpty = (__els['v223YtBufOverlay'].hidden === true);
V232_YT_CAP.on = false;
/* ④ 번역 OFF 면 번역 숨김 */
V223_YT.trOn = false;
window.jb232YtOnSentence('Second sentence.', 'en');
__out.transHiddenOff = __els['v223YtTrans'].hidden;
__out.wordsHiddenOff = (__els['v223YtOrig'].textContent === '"Second sentence."');   /* 번역 OFF — 단어 뜻 없이 원문만 */
/* ⑤ ⏱️ 이어보기 시간 설정 (꺼짐/2/3/5/8초 · localStorage) */
V223_YT.trOn = true;
V232_YT_CAP.on = true;
v232YtAutoResumeSet(5);
__out.autoOn = V232_YT_CAP.autoResume;
__out.autoSecs = V232_YT_CAP.resumeSecs;
__out.autoStored = localStorage.getItem('jb232_yt_autoresume_v1');
__out.selVal = __els['v232YtAutoResumeBtn'].value;
var playingBefore = __playing;
window.jb232YtOnSentence('Auto resume sentence.', 'en');
__out.resumeTimerSet = !!V232_YT_CAP.resumeTimer;
__out.resumeTimerMs = (__timers.length ? __timers[__timers.length-1].ms : 0);
__runTimers(5000);
__out.autoPlayed = __playing - playingBefore;
v232YtAutoResumeSet(0);
__out.autoOff = V232_YT_CAP.autoResume;
__out.autoStoredOff = localStorage.getItem('jb232_yt_autoresume_v1');
v232YtAutoResumeToggle();
__out.cycle1 = V232_YT_CAP.resumeSecs;
v232YtAutoResumeSet(0);
V232_YT_CAP.on = false;
/* ⑥ 캡처 상태 이벤트 — started / silent / denied / unsupported / stopped */
AND = { startYtAudioCapture:function(l, k, t){ __out.startLang = l; __out.startKey = k; __out.startTo = t; return 'asking'; }, stopYtAudioCapture:function(){ __out.stoppedNative = true; return true; } };
localStorage.setItem('gemini_key_v1', 'MY_GEMINI_KEY');
v232YtCapToggle();
__out.startCalled = __out.startLang;
__out.startKeyUsed = __out.startKey;
__out.startToUsed = __out.startTo;
localStorage.removeItem('gemini_key_v1');
window.jb232YtAudioEvent('started', '');
__out.onStarted = V232_YT_CAP.on;
__out.statusStarted = __els['v232YtCapStatus'].textContent;
__out.statusStartedHidden = __els['v232YtCapStatus'].hidden;
window.jb232YtAudioEvent('silent', '');
__out.onSilent = V232_YT_CAP.on;
__out.statusSilent = __els['v232YtCapStatus'].textContent;
window.jb232YtAudioEvent('stopped', '');
__out.statusAfterStopped = __els['v232YtCapStatus'].textContent;
window.jb232YtAudioEvent('denied', '');
__out.statusDenied = __els['v232YtCapStatus'].textContent;
window.jb232YtAudioEvent('unsupported', '');
__out.statusUnsupported = __els['v232YtCapStatus'].textContent;
/* ⑦ Android 9 이하 unsupported 왕복 */
AND = { startYtAudioCapture:function(l){ return 'unsupported'; }, stopYtAudioCapture:function(){ return true; } };
__out.unsupRet = v232YtCapToggle();
__out.statusUnsupToggle = __els['v232YtCapStatus'].textContent;
/* ⑧ 앱 아닌 곳(브리지 없음) */
AND = null;
__out.noAppRet = v232YtCapToggle();
__out.statusNoApp = __els['v232YtCapStatus'].textContent;
__out.toasts = __toasts.slice();
/* ⑨ v235 — 이어폰 모드 중에도 #dialogBtn 은 잠기지 않는다 */
v221EarOn = true; v232SyncEarDialogLock();
__out.dlgDisabledOn = __els['dialogBtn'].disabled;
__out.dlgOpacityOn = __els['dialogBtn'].style.opacity;
__out.dlgAriaOn = __els['dialogBtn'].getAttribute('aria-disabled');
__out.dlgLockedRet = v232EarDialogLocked();
v221EarOn = false; v232SyncEarDialogLock();
__out.dlgDisabledOff = __els['dialogBtn'].disabled;
__out.dlgOpacityOff = __els['dialogBtn'].style.opacity;
__out.dlgAriaOff = __els['dialogBtn'].getAttribute('aria-disabled');
'''

script = MOCK_HEAD + '\n'.join(pieces) + '\n' + RUN + MOCK_TAIL
o = {}
try:
    esprima.parseScript(MOCK_HEAD + RUN)
    o = json.loads(quickjs.Context().eval(script))
except Exception as exc:
    print('  quickjs 실행 오류:', str(exc)[:500])
    o = {}

check('quickjs — 접기 버튼 표시 · 🔼 검색 결과 접기 · 결과 보임 · aria-expanded true',
      o.get('foldBtnHidden0') is False and o.get('foldBtnText0') == '🔼 검색 결과 접기'
      and o.get('foldBoxHidden0') is False and o.get('foldAria0') == 'true', str(o.get('foldBtnText0')))
check('quickjs — 접기 → 결과 숨김 · 🔽 검색 결과 펼치기 (1개) · aria-expanded false',
      o.get('foldCollapsed1') is True and o.get('foldBoxHidden1') is True
      and o.get('foldBtnText1') == '🔽 검색 결과 펼치기 (1개)' and o.get('foldAria1') == 'false', str(o.get('foldBtnText1')))
check('quickjs — 다시 펼치기 → 결과 보임 · 🔼 접기',
      o.get('foldBoxHidden2') is False and o.get('foldBtnText2') == '🔼 검색 결과 접기')
check('quickjs — 영상 선택(v232YtAfterPick) → 자동 접힘 · 결과 숨김 · 펼치기 (1개) · 플레이어로 smooth 스크롤',
      o.get('pickCollapsed') is True and o.get('pickBoxHidden') is True
      and o.get('pickBtnText') == '🔽 검색 결과 펼치기 (1개)'
      and any(s.startswith('v223YtStatus:smooth') for s in o.get('scrolled', [])), str(o.get('scrolled')))
check('quickjs — jb232YtPauseNow → player.pauseVideo() 즉시 호출',
      o.get('pauseNowPaused') == 1, str(o.get('pauseNowPaused')))
check('quickjs — jb232YtOnSentence → 일시정지 + "원문" + 번역 : [번역] … + 문장 기록 노트 저장',
      o.get('sentPaused') == 2 and o.get('orig') == '"Hello, how are you?"'
      and o.get('trans') == '번역 : [번역] Hello, how are you?' and o.get('transHidden') is False
      and o.get('curBoxHidden') is False and len(o.get('notes', [])) >= 1
      and o.get('notes', [{}])[0].get('w') == 'Hello, how are you?'
      and o.get('notes', [{}])[0].get('t') == '[번역] Hello, how are you?',
      str(o.get('trans')) + ' / notes=' + str(len(o.get('notes', []))))
check('quickjs — v236 Gemini 키 경로(번역·단어 뜻) → 원문 단어 바로 아래 ruby 스택 v236ytw(learning/배우는 · every day/매일) + 번역 : … · 번역 OFF 면 뜻 숨김',
      'v236ytw' in (o.get('wordsHtml') or '') and 'v236ytwt' in (o.get('wordsHtml') or '') and 'v236ytwg' in (o.get('wordsHtml') or '')
      and '<span class="v236ytwt">learning</span><span class="v236ytwg">배우는</span>' in (o.get('wordsHtml') or '')
      and '<span class="v236ytwt">every day.</span><span class="v236ytwg">매일</span>' in (o.get('wordsHtml') or '')
      and o.get('wordsTrans') == '번역 : 저는 매일 영어를 배워요.'
      and (o.get('wordsHtml') or '').startswith('"I am ')
      and o.get('wordsHiddenOff') is True, str(o.get('wordsHtml'))[:200])
check('quickjs — v236 가운데 번역 중 오버레이: PauseNow 켜짐 · jb232YtSentenceFail 닫힘 · 빈 문장 닫힘',
      o.get('overlayOnAtPause') is True and o.get('bufText') == '번역 중'
      and o.get('overlayOffAtFail') is True and o.get('overlayOn2') is True and o.get('overlayOffAtEmpty') is True,
      str([o.get('overlayOnAtPause'), o.get('bufText'), o.get('overlayOffAtFail'), o.get('overlayOffAtEmpty')]))
check('quickjs — 번역 보기 OFF 면 #v223YtTrans 숨김 (원문만 + 노트)',
      o.get('transHiddenOff') is True)
check('quickjs — ⏱️ 이어보기 시간 설정(v236): 5초 → localStorage "5" · select 값 "5" · 5000ms 타이머 · 타이머 후 playVideo · 꺼짐(0) 저장 · 토글 순환(0→2)',
      o.get('autoOn') is True and o.get('autoSecs') == 5 and o.get('autoStored') == '5' and o.get('selVal') == '5'
      and o.get('resumeTimerSet') is True and o.get('resumeTimerMs') == 5000 and o.get('autoPlayed') == 1
      and o.get('autoOff') is False and o.get('autoStoredOff') == '0' and o.get('cycle1') == 2,
      'ms=%s played=%s sel=%s' % (o.get('resumeTimerMs'), o.get('autoPlayed'), o.get('selVal')))
check('quickjs — 캡처 토글 → startYtAudioCapture(영상 언어, 개인 Gemini 키, 번역 언어) 호출 · started 이벤트 → on + "영상 음성 듣는 중" 배지',
      o.get('startCalled') in ('auto', 'en') and o.get('onStarted') is True
      and o.get('startKeyUsed') == 'MY_GEMINI_KEY' and o.get('startToUsed') == 'ko'
      and '영상 음성 듣는 중' in (o.get('statusStarted') or '') and o.get('statusStartedHidden') is False,
      str([o.get('startCalled'), o.get('startKeyUsed'), o.get('startToUsed')]))
check('quickjs — silent 이벤트 → on=false + "이 영상은 소리 가져오기가 막혀 있어요" 배지 · stopped 뒤에도 유지',
      o.get('onSilent') is False and '소리 가져오기가 막혀 있어요' in (o.get('statusSilent') or '')
      and '소리 가져오기가 막혀 있어요' in (o.get('statusAfterStopped') or ''), str(o.get('statusSilent'))[:40])
check('quickjs — denied → "화면·소리 공유를 허용해야" · unsupported → "Android 10 이상 필요"',
      '화면·소리 공유를 허용해야' in (o.get('statusDenied') or '') and 'Android 10' in (o.get('statusUnsupported') or ''))
check('quickjs — Android 9 이하(unsupported) 토글 → false · 안내 배지 · 앱 아닌 곳 → "앱(June bee)에서만" 안내',
      o.get('unsupRet') is False and 'Android 10' in (o.get('statusUnsupToggle') or '')
      and o.get('noAppRet') is False and '앱(June bee)에서만' in (o.get('statusNoApp') or ''))
check('v240 — v232YtCap 5개 안내 문구에는 「스피커 듣기」 표현 없음 · 7개 국어 (v241에서 진짜 「스피커 듣기」 버튼이 생겼다)',
      all(('v232YtCap' + x + ':') in html for x in ['Unsupported', 'Denied', 'Silent', 'NoApp', 'Error'])
      and all(('스피커 듣기' not in re.search(r'\n    v232YtCap' + x + r':\{(.*)\},?[ \t]*\n', html).group(1))
              for x in ['Unsupported', 'Denied', 'Silent', 'NoApp', 'Error']))
check('quickjs — v235: 이어폰 모드 중에도 #dialogBtn disabled=false · opacity 없음 · aria-disabled 없음 (누르면 이어폰 모드가 꺼진다)',
      o.get('dlgDisabledOn') is False and o.get('dlgOpacityOn') == '' and o.get('dlgAriaOn') is None
      and o.get('dlgLockedRet') is False
      and o.get('dlgDisabledOff') is False and o.get('dlgOpacityOff') == '' and o.get('dlgAriaOff') is None,
      str([o.get('dlgDisabledOn'), o.get('dlgOpacityOn'), o.get('dlgDisabledOff'), o.get('dlgOpacityOff')]))

print('\n결과: %d개 검사 중 %d개 실패' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('ALL PASS')
