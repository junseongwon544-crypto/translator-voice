# -*- coding: utf-8 -*-
"""v255 검사 — 🎓 June bee v255 (1.0.55) 유튜브 학습 보강

① 화면·소리 공유 허용 창 '전체 화면' 기본 유도 + 허용 창 전 안내
   · MainActivity.launchYtProjectionConsent — Android 14+ (API 34) MediaProjectionConfig.createConfigForDefaultDisplay()
     → '단일 앱' 선택 없이 '전체 화면'이 바로 뜬다 (Android 13 이하 mpm.createScreenCaptureIntent() 유지)
   · index.html #v255YtCapGuide — 「전체 화면을 선택하고 오디오 공유 스위치를 켠 뒤 확인(지금 시작)」 안내 카드
     (v232YtCapBtn → 안내 먼저 → ✅ 전체 화면으로 시작 → v232YtCapToggle)

② 영상 속 자막 읽기 + 문장 끝 자동 멈춤·번역
   · 유튜브 자막(CC) 트랙이 있는 영상(?ytcap= segs 있음) → 기존 자막 트랙 자동 멈춤 유지 · OCR 끔
   · 자막 트랙이 없는 영상 → MediaProjection VirtualDisplay + ImageReader(600ms 스로틀링) 하단 자막 크롭
     + ML Kit TextRecognition OCR → 문장부호 .?! · 자막 전환 · 무변화 구간 → pauseVideo() + 원문·번역(기존 번역 경로)

③ 검색 목록 「💬 자막 있음」 표시
   · Cloudflare 워커 june-bee-ai ?ytsearch= 응답 각 항목 hasCaptions(boolean) — videoRenderer.badges(CC·자막·Closed captions…)
   · index.html v225YtResultsHtml — hasCaptions === true 이면 💬 자막 있음 배지(.v255ytcc)

  python3 tests/v255_yt_study_captions_ocr.py [index.html 경로]
"""
import json
import os
import re
import sys

import esprima
import quickjs

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
WORK = os.path.abspath(os.path.join(ROOT, os.pardir))
DEFAULT = os.path.join(ROOT, 'index.html')
path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
html = open(path, encoding='utf-8').read()
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')
GRADLE = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')
GRADLE_TXT = open(GRADLE, encoding='utf-8').read() if os.path.exists(GRADLE) else ''
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
MAIN_KT = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()
CAP_KT = open(os.path.join(JAVA, 'YoutubeAudioCaptureService.kt'), encoding='utf-8').read()
WORKER_V255 = os.path.join(WORK, 'worker', 'june-bee-ai.v255.js')
WORKER_MOD = os.path.join(WORK, 'worker', 'v255_search_module.js')

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-100s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-100s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    if src is None:
        src = html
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


def kt_fun(src, name):
    i = src.find('fun ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


def nocomment(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    return re.sub(r'//[^\n]*', '', s)


print('v255 검사 — 유튜브 학습 보강 (전체 화면 유도 · 하드 자막 OCR · 💬 자막 있음) —', path)

# ======================================================================
print('\n[① 버전 · 공지 · 문법 · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 255', vc is not None and int(vc.group(1)) == 255, vc.group(1) if vc else '')
check('gradle versionName 1.0.55', vn is not None and vn.group(1) == '1.0.55', vn.group(1) if vn else '')
check('푸터 1.0.55', '<div class="footver">June bee Version 1.0.55</div>' in html)
check('여행비서 버전 표기 1.0.55', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.55<', html) is not None)
check('appVersion 7개 국어 = 1.0.55 · 1.0.55 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.55'[^}]*es:'June bee Version 1\.0\.55'\}", html) is not None
      and html.count('1.0.55') == 9, str(html.count('1.0.55')))
cards = re.findall(r'✨ June bee v255 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v255 공지 카드 7개 국어 · 비한국어 6장 한글 0건',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v255 공지가 각 언어 맨 위 (v254 카드보다 앞)',
      html.count('✨ June bee v255 ') == 7
      and html.find('✨ June bee v255 ') < html.find('✨ June bee v254 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v255 " % lg) in html for lg in LANGS))
ko_card = cards[0] if cards else ''
check('v255 공지 한국어 — 전체 화면 · 오디오 공유 · 하드 자막 · OCR · 자막 전환 · 💬 자막 있음',
      all(k in ko_card for k in ['전체 화면', '오디오 공유', '하드 자막', 'OCR', '자막 전환', '자막 있음']), ko_card[:80])
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        err = 'block %d: %s' % (bi, str(e)[:120])
        break
check('esprima — 모든 <script> 문법 통과 (%d블록)' % len(blocks_js), ok_js, err)
if os.path.exists(ASSETS):
    same = open(ASSETS, 'rb').read() == open(path, 'rb').read()
    check('assets/index.html 가 루트 index.html 과 바이트 동일', same)
else:
    check('assets/index.html 존재', False)

# ======================================================================
print('\n[② MainActivity.kt — 전체 화면 기본 유도 · OCR 브리지]')
# ======================================================================
check('import android.media.projection.MediaProjectionConfig', 'import android.media.projection.MediaProjectionConfig' in MAIN_KT)
lp = kt_fun(MAIN_KT, 'launchYtProjectionConsent')
check('launchYtProjectionConsent — Build.VERSION.SDK_INT >= 34 에서 MediaProjectionConfig.createConfigForDefaultDisplay()',
      'Build.VERSION.SDK_INT >= 34' in lp
      and 'mpm.createScreenCaptureIntent(MediaProjectionConfig.createConfigForDefaultDisplay())' in lp)
check('launchYtProjectionConsent — Android 13 이하 기존 mpm.createScreenCaptureIntent() 유지 · startActivityForResult(consentIntent, REQ_YT_CAPTURE)',
      'mpm.createScreenCaptureIntent()' in lp and 'startActivityForResult(consentIntent, REQ_YT_CAPTURE)' in lp)
check('setYtScreenOcr(enabled, srcLang) @JavascriptInterface → YoutubeAudioCaptureService.setOcrEnabled(enabled, srcLang)',
      'fun setYtScreenOcr(enabled: Boolean, srcLang: String?): Boolean' in MAIN_KT
      and 'YoutubeAudioCaptureService.setOcrEnabled(enabled, srcLang)' in MAIN_KT)
ocr_disp = kt_fun(MAIN_KT, 'dispatchYtAudioOcr')
check('dispatchYtAudioOcr(text, lang) → window.jb255YtOnOcrSentence(text, lang)',
      'fun dispatchYtAudioOcr(text: String, lang: String = "")' in MAIN_KT
      and 'window.jb255YtOnOcrSentence' in ocr_disp and 'org.json.JSONObject.quote(text)' in ocr_disp
      and 'org.json.JSONObject.quote(lang)' in ocr_disp)

# ======================================================================
print('\n[③ YoutubeAudioCaptureService.kt — VirtualDisplay + ImageReader + ML Kit OCR]')
# ======================================================================
check('import — VirtualDisplay · ImageReader · DisplayManager · Image · PixelFormat · Bitmap',
      all(x in CAP_KT for x in ['import android.hardware.display.VirtualDisplay', 'import android.media.ImageReader',
                                'import android.hardware.display.DisplayManager', 'import android.media.Image',
                                'import android.graphics.PixelFormat', 'import android.graphics.Bitmap']))
check('import — ML Kit TextRecognition/TextRecognizer · Korean/Japanese/Chinese/Latin 옵션 · InputImage · Tasks',
      all(x in CAP_KT for x in ['import com.google.mlkit.vision.text.TextRecognition', 'TextRecognizer',
                                'KoreanTextRecognizerOptions', 'JapaneseTextRecognizerOptions',
                                'ChineseTextRecognizerOptions', 'TextRecognizerOptions',
                                'import com.google.mlkit.vision.common.InputImage', 'import com.google.android.gms.tasks.Tasks']))
check('OCR_INTERVAL_MS = 600L (500~700ms 주기 스로틀링) · OCR_STABLE_SENTENCE_MS · OCR_PUNCT_STABLE_MS · OCR_MIN_HOLD_MS · OCR_DEDUPE_MS',
      'const val OCR_INTERVAL_MS = 600L' in CAP_KT and 'const val OCR_STABLE_SENTENCE_MS = 1800L' in CAP_KT
      and 'const val OCR_PUNCT_STABLE_MS = 500L' in CAP_KT and 'const val OCR_MIN_HOLD_MS = 600L' in CAP_KT
      and 'const val OCR_DEDUPE_MS = 8000L' in CAP_KT)
check('ocrEnabled 기본 true · setOcrEnabled(enabled, lang) · ocrLangHint',
      'var ocrEnabled: Boolean = true' in CAP_KT and 'fun setOcrEnabled(enabled: Boolean, lang: String?)' in CAP_KT
      and 'var ocrLangHint: String = "auto"' in CAP_KT)
osc = nocomment(kt_fun(CAP_KT, 'startScreenOcr'))
check('startScreenOcr — VirtualDisplay + ImageReader(RGBA_8888 · 2) · VIRTUAL_DISPLAY_FLAG_AUTO_MIRROR · thread yt-screen-ocr',
      'ImageReader.newInstance(w, h, PixelFormat.RGBA_8888, 2)' in osc
      and 'mp.createVirtualDisplay(' in osc and 'DisplayManager.VIRTUAL_DISPLAY_FLAG_AUTO_MIRROR' in osc
      and '"yt-screen-ocr"' in osc)
check('onStartCommand — startCapture(mp) 뒤 startScreenOcr(mp) (이미 허용된 MediaProjection 세션 재사용)',
      'startCapture(mp)\n            startScreenOcr(mp)' in CAP_KT)
rso = nocomment(kt_fun(CAP_KT, 'runScreenOcr'))
check('runScreenOcr — acquireLatestImage · OCR_INTERVAL_MS 스로틀 · crop → ocrBitmap → cleanOcrText',
      'reader.acquireLatestImage()' in rso and 'OCR_INTERVAL_MS' in rso and 'imageToSubtitleCrop(img, w, h)' in rso
      and 'ocrBitmap(crop)' in rso and 'cleanOcrText(raw)' in rso)
check('자막 하단 영역 크롭 — 가로 0.06~0.94 · 세로 0.62~0.97 (화면 하단 자막 영역 중심)',
      '0.06f' in kt_fun(CAP_KT, 'imageToSubtitleCrop') and '0.94f' in kt_fun(CAP_KT, 'imageToSubtitleCrop')
      and '0.62f' in kt_fun(CAP_KT, 'imageToSubtitleCrop') and '0.97f' in kt_fun(CAP_KT, 'imageToSubtitleCrop'))
ob = nocomment(kt_fun(CAP_KT, 'ocrBitmap'))
check('ocrBitmap — InputImage.fromBitmap · Tasks.await(rec.process(input), …) · textFromOcr',
      'InputImage.fromBitmap(bmp, 0)' in ob and 'Tasks.await(rec.process(input)' in ob and 'textFromOcr(result)' in ob)
rf = kt_fun(CAP_KT, 'recognizerFor')
check('recognizerFor — ko/ja/zh 별 ML Kit 인식기 · 그 외 Latin TextRecognizerOptions.DEFAULT_OPTIONS',
      'KoreanTextRecognizerOptions' in rf and 'JapaneseTextRecognizerOptions' in rf
      and 'ChineseTextRecognizerOptions' in rf and 'TextRecognizerOptions.DEFAULT_OPTIONS' in rf)
check('문장 끝 판정 — endsWithSentencePunct(. ? ! 。 ？ ！) · 자막 전환(OCR_MIN_HOLD_MS) · 무변화 구간(OCR_STABLE_SENTENCE_MS) · 문장부호(OCR_PUNCT_STABLE_MS)',
      all(x in kt_fun(CAP_KT, 'endsWithSentencePunct') for x in ["'.', '?', '!'", "'。', '？', '！'"])
      and 'endsWithSentencePunct(txt)' in rso and 'stable >= OCR_STABLE_SENTENCE_MS' in rso
      and 'punct && stable >= OCR_PUNCT_STABLE_MS' in rso and 'held >= OCR_MIN_HOLD_MS' in rso
      and 'txt == prevText' in rso and 'prevText = txt' in rso)
check('연속 동일 텍스트 중복 제거 — lastDispatched / lastDispatchedAt / OCR_DEDUPE_MS',
      'txt == lastDispatched && (tNow - lastDispatchedAt) < OCR_DEDUPE_MS' in rso
      and 'prevText == lastDispatched && (tNow - lastDispatchedAt) < OCR_DEDUPE_MS' in rso
      and 'lastDispatched = txt' in rso)
ds = nocomment(kt_fun(CAP_KT, 'dispatchOcrSentence'))
check('dispatchOcrSentence — 영상 일시정지(dispatchYtAudioPauseNow) + 원문·번역(dispatchYtAudioOcr)',
      'MainActivity.dispatchYtAudioPauseNow()' in ds and 'MainActivity.dispatchYtAudioOcr(txt, ocrLangHint)' in ds
      and 'ocrLastDispatchAt = SystemClock.elapsedRealtime()' in ds)
check('OCR 직후 같은 문장 오디오 전사 생략 — OCR_AUDIO_SUPPRESS_MS 10000L',
      'const val OCR_AUDIO_SUPPRESS_MS = 10000L' in CAP_KT
      and '(SystemClock.elapsedRealtime() - ocrLastDispatchAt) < OCR_AUDIO_SUPPRESS_MS' in CAP_KT)
check('정리 — finishStop · onDestroy 에서 stopScreenOcr() · release/close/close',
      CAP_KT.count('stopScreenOcr()') >= 4 and 'ocrVirtualDisplay?.release()' in CAP_KT
      and 'ocrReader?.close()' in CAP_KT and 'ocrRecognizer?.close()' in CAP_KT)

# ======================================================================
print('\n[④ index.html 정적 — 전체 화면 안내 · OCR 훅 · 💬 자막 있음 배지]')
# ======================================================================
yt_mk = cut('<div id="v223YtModal"', '<div id="v223YtSharePrompt"', html)
check('모달에 #v255YtCapGuide(hidden) · 전체 화면 · 오디오 공유 · 확인(지금 시작) 안내 · 버튼 #v255YtCapGo/#v255YtCapCancel',
      'id="v255YtCapGuide" hidden' in yt_mk and '전체 화면' in yt_mk and '오디오 공유' in yt_mk
      and '확인(지금 시작)' in yt_mk and 'id="v255YtCapGo"' in yt_mk and 'id="v255YtCapCancel"' in yt_mk)
check('안내 카드 위치 — #v232YtCapStatus 아래 · #v249YtTextOnly 위 · 영상(.v223ytvidwrap) 위',
      yt_mk.find('id="v232YtCapStatus"') < yt_mk.find('id="v255YtCapGuide"') < yt_mk.find('id="v249YtTextOnly"')
      < yt_mk.find('class="v223ytvidwrap"'))
check('CSS — #v255YtCapGuide · .v255ytcc 배지 · #v255YtCapGuide[hidden]{display:none}',
      '#v255YtCapGuide{' in html and '#v255YtCapGuide[hidden]{display:none}' in html
      and '.v255ytcc{' in html and '#v255YtCapGo{background:var(--accent);color:#fff}' in html)
I18N = cut('  var V215_I18N = {', '\n  };', html)
i18n_vals = {}
for line in I18N.split('\n'):
    m = re.match(r'^    ([A-Za-z0-9_]+):\{(.*)\},?[ \t]*$', line)
    if not m:
        continue
    k, body = m.group(1), m.group(2)
    d = {}
    for lg in LANGS:
        mm = re.search(r"(?:^|[,{ ])%s:'((?:[^'\\]|\\.)*)'" % lg, body)
        if mm:
            d[lg] = mm.group(1).replace("\\'", "'")
    if d:
        i18n_vals[k] = d
new_keys = ['v255YtCapGuide', 'v255YtCapGuideGo', 'v255YtCapGuideCancel', 'v255YtCaptions', 'v255YtOcrOn']
bad = [k for k in new_keys if not (all(i18n_vals.get(k, {}).get(lg, '').strip() for lg in LANGS))]
check('i18n 키 5개 × 7개 국어 — v255YtCapGuide/Go/Cancel · v255YtCaptions · v255YtOcrOn', not bad, str(bad))
check('i18n 한국어 — 안내(전체 화면 · 오디오 공유 · 확인(지금 시작)) · 💬 자막 있음 · OCR 안내',
      '전체 화면' in i18n_vals.get('v255YtCapGuide', {}).get('ko', '')
      and '오디오 공유' in i18n_vals.get('v255YtCapGuide', {}).get('ko', '')
      and '확인(지금 시작)' in i18n_vals.get('v255YtCapGuide', {}).get('ko', '')
      and i18n_vals.get('v255YtCaptions', {}).get('ko') == '💬 자막 있음'
      and '화면 자막' in i18n_vals.get('v255YtOcrOn', {}).get('ko', '')
      and '자동으로 멈춰' in i18n_vals.get('v255YtOcrOn', {}).get('ko', ''))
check('와이어 — #v232YtCapBtn → v255YtCapBtnClick · #v255YtCapGo → v255YtCapGuideGo · #v255YtCapCancel → v255YtCapGuideHide',
      "on('v232YtCapBtn', 'click', function(){ if(typeof v255YtCapBtnClick === 'function') return v255YtCapBtnClick();" in html
      and "on('v255YtCapGo', 'click', function(){ if(typeof v255YtCapGuideGo === 'function') return v255YtCapGuideGo();" in html
      and "on('v255YtCapCancel', 'click', function(){ if(typeof v255YtCapGuideHide === 'function') return v255YtCapGuideHide();" in html)
bc = nocomment(func_src(html, 'v255YtCapBtnClick'))
gg = nocomment(func_src(html, 'v255YtCapGuideGo'))
check('v255YtCapBtnClick — 이미 켜짐/시작 중이면 바로 토글 · 아니면 안내 카드(v255YtCapGuideShow) 먼저 (startYtAudioCapture 직접 호출 없음)',
      'v255YtCapGuideShow()' in bc and 'V232_YT_CAP.on || V232_YT_CAP.starting' in bc and 'v232YtCapToggle()' in bc
      and 'startYtAudioCapture' not in bc)
check('v255YtCapGuideGo — 안내 숨김 + v232YtCapToggle() (기존 시작 경로 그대로)',
      'v255YtCapGuideHide()' in gg and 'v232YtCapToggle()' in gg)
check('v232YtCapStart 는 그대로 — N.startYtAudioCapture(lg, gk, to) 직접 호출 (기존 빠른 시작 경로 유지)',
      'N.startYtAudioCapture(lg, gk, to)' in func_src(html, 'v232YtCapStart'))
rhtml = nocomment(func_src(html, 'v225YtResultsHtml'))
check('검색 결과 카드 — it.hasCaptions === true 이면 <span class="v255ytcc">💬 자막 있음</span> 배지',
      "it.hasCaptions === true" in rhtml and "v255ytcc" in rhtml and "v255YtCaptions" in rhtml
      and "v223ytresmeta" in rhtml)
ld = nocomment(func_src(html, 'v223YtLoad'))
check('v223YtLoad — 자막 트랙 없는 영상(v223YtNoCaption) → v255YtSetScreenOcr(true) · 자막 트랙(segs) 있으면 v255YtSetScreenOcr(false)',
      'v255YtSetScreenOcr(true)' in ld and 'v255YtSetScreenOcr(false)' in ld
      and ld.find('v255YtSetScreenOcr(true)') < ld.find('v255YtSetScreenOcr(false)'))
check('Native.setYtScreenOcr 래퍼 — B.setYtScreenOcr(on, srcLang)',
      'Native.setYtScreenOcr = function(on, srcLang){ try{ return !!B.setYtScreenOcr(!!on, String(srcLang == null ? \'\' : srcLang)); }' in html
      and 'Native.ytScreenOcr = true;' in html)
check('window.jb255YtOnOcrSentence · window.jb255.ocr 노출',
      'window.jb255YtOnOcrSentence = function(text, lang){ return v255YtOnOcrSentence(text, lang); };' in html
      and 'window.jb255 = {' in html and 'ocr: {' in html)
en = nocomment(func_src(html, 'v255YtOcrEnabledNow'))
check('v255YtOcrEnabledNow — on = want && V232_YT_CAP.on · N.setYtScreenOcr(on, v236YtSrcLangNow())',
      'V255_YT_OCR.want && (typeof V232_YT_CAP' in en and 'V232_YT_CAP.on' in en
      and 'N.setYtScreenOcr(on, lang)' in en and 'v236YtSrcLangNow' in en)
os_js = nocomment(func_src(html, 'v255YtOnOcrSentence'))
check("v255YtOnOcrSentence — 빈 값 무시 · 8초 중복 제거 · v232YtPauseNow + v232YtHandleSentence(t, sl, '', '') (기존 번역 경로)",
      "if(!t) return false;" in os_js and '< 8000' in os_js and 'V255_YT_OCR.lastText === t' in os_js
      and 'v232YtPauseNow()' in os_js and "v232YtHandleSentence(t, sl, '', '')" in os_js)
check('v232YtAudioEvent started — v255YtApplyScreenOcr() · v255YtOnCaptureStarted() · v236YtApplyAudioOptions → v255YtApplyScreenOcr',
      'v255YtApplyScreenOcr' in func_src(html, 'v232YtAudioEvent')
      and 'v255YtOnCaptureStarted' in func_src(html, 'v232YtAudioEvent')
      and 'v255YtApplyScreenOcr' in func_src(html, 'v236YtApplyAudioOptions'))

# ======================================================================
print('\n[⑤ quickjs — 안내 카드 · OCR 켜기/끄기 · OCR 문장 핸들러 · 💬 자막 있음 배지]')
# ======================================================================
pieces = []
pieces.append(func_src(html, 'v225YtResultsHtml'))
for fn in ['v255YtCapGuideShow', 'v255YtCapGuideHide', 'v255YtCapBtnClick', 'v255YtCapGuideGo',
           'v255YtOcrReset', 'v255YtOcrEnabledNow', 'v255YtApplyScreenOcr', 'v255YtSetScreenOcr',
           'v255YtOcrStatusPaint', 'v255YtOnCaptureStarted', 'v255YtOnOcrSentence']:
    src = func_src(html, fn)
    if not src:
        print('  !! missing function', fn)
    pieces.append(src)

MOCK_HEAD = r'''
var __I18N = {
  v255YtCapGuide:{ko:'A', en:'B'}, v255YtCapGuideGo:{ko:'GO', en:'GO'}, v255YtCapGuideCancel:{ko:'CANCEL', en:'CANCEL'},
  v255YtCaptions:{ko:'💬 자막 있음', en:'💬 CC available'}, v255YtOcrOn:{ko:'OCR-ON', en:'OCR-ON'},
  v223YtOpenVideo:{ko:'이 영상 학습하기', en:'Study'}
};
var uiLang = 'ko';
function v215T(k, p){ var m = __I18N[k]; return m ? (m[uiLang] || m.ko || m.en || k) : k; }
function v215Esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
var __els = {};
function __mkEl(id){
  var e = { id:id, hidden:false, innerHTML:'', textContent:'', value:'', _scrolled:0,
    scrollIntoView:function(){ this._scrolled++; },
    setAttribute:function(){}, getAttribute:function(){ return null; } };
  return e;
}
function __el(id){ if(!__els[id]) __els[id]=__mkEl(id); return __els[id]; }
['v255YtCapGuide','v255YtCapGuideText','v255YtCapGo','v255YtCapCancel','v232YtCapStatus','v223YtResults'].forEach(__el);
__els['v255YtCapGuide'].hidden = true;
function v215El(id){ return __els[id] || null; }
var V223_YT = { srcLang:'en', toLang:'ko', cur:-1, sents:[] };
var V232_YT_CAP = { on:false, starting:false };
var V225_YT_SEARCH = { q:'', items:[], busy:false, shown:false, err:'' };
var V255_YT_OCR = { want:true, lastText:'', lastAt:0 };
var __guideGo = 0, __pause = 0, __sent = [], __status = [], __ocrCalls = [], __handleRet = true;
function v232YtCapToggle(){ __guideGo++; return 'toggled'; }
function v232YtPauseNow(){ __pause++; return true; }
function v232YtHandleSentence(t, l, pt, w){ __sent.push([t, l, pt, w]); return __handleRet; }
function v232YtCapStatusSet(s){ __status.push(String(s)); return true; }
function v236YtSrcLangNow(){ return V223_YT.srcLang || 'auto'; }
var AND = { setYtScreenOcr: function(on, lang){ __ocrCalls.push([on, lang]); return true; } };
var window = {};
var Date = { now: function(){ return __now; } };
var __now = 1000000;
'''

RUN = r'''
var __out = {};
/* ① 카드가 뜨기 전에는 hidden · 버튼 누르면 안내 카드 먼저 (토글/네이티브 시작 없음) */
__out.guideHiddenBefore = __els['v255YtCapGuide'].hidden;
__out.clickRet = v255YtCapBtnClick();
__out.guideShown = (__els['v255YtCapGuide'].hidden === false);
__out.guideText = __els['v255YtCapGuideText'].textContent;
__out.goText = __els['v255YtCapGo'].textContent;
__out.cancelText = __els['v255YtCapCancel'].textContent;
__out.toggledAfterBtn = __guideGo;
__out.scrolled = __els['v255YtCapGuide']._scrolled;
/* ② ✅ 전체 화면으로 시작 → 안내 숨김 + 기존 토글 호출 */
__out.goRet = v255YtCapGuideGo();
__out.guideHiddenAfterGo = __els['v255YtCapGuide'].hidden;
__out.toggledAfterGo = __guideGo;
/* ③ 이미 켜져 있으면 안내 없이 바로 토글 */
V232_YT_CAP.on = true;
__out.clickWhenOn = v255YtCapBtnClick();
__out.guideHiddenWhenOn = __els['v255YtCapGuide'].hidden;
__out.toggledWhenOn = __guideGo;
/* ④ OCR 켜기/끄기 — on = want && CAP.on · 언어 = v236YtSrcLangNow() */
__ocrCalls.length = 0;
V223_YT.srcLang = 'ko';
v255YtSetScreenOcr(true);
__out.ocrHooks1 = __ocrCalls.slice();
v255YtSetScreenOcr(false);
__out.ocrHooks2 = __ocrCalls.slice();
V232_YT_CAP.on = false;
v255YtApplyScreenOcr();
__out.ocrHooks3 = __ocrCalls.slice();
/* ⑤ OCR 문장 → pauseVideo + 기존 번역 경로(v232YtHandleSentence(t, sl, '', '')) · 8초 중복 제거 */
V232_YT_CAP.on = true; V255_YT_OCR.want = true; __pause = 0; __sent = []; __status = [];
__out.ocr1 = window.jb255 ? 'no-window' : v255YtOnOcrSentence('Hello world.', 'en');
__out.pause1 = __pause; __out.sent1 = __sent.slice();
__now += 1000;
__out.ocrDup = v255YtOnOcrSentence('Hello world.', 'en');
__out.pauseDup = __pause; __out.sentCountDup = __sent.length;
__now += 9000;
__out.ocrAgainAfter9s = v255YtOnOcrSentence('Hello world.', 'en');
__out.sentCountAgain = __sent.length;
__now += 1000;
__out.ocr2 = v255YtOnOcrSentence('  How are you?  ', 'en');
__out.sent2 = __sent[__sent.length - 1];
__out.ocrEmpty = v255YtOnOcrSentence('   ', 'en');
__out.statusAfter = __status[__status.length - 1];
/* ⑥ 자막 있음 배지 — hasCaptions true 만 💬 자막 있음 */
V225_YT_SEARCH = { q:'q', shown:true, busy:false, err:'', items:[
  { id:'aaaaaaaaaaa', title:'Captioned', channel:'Ch', duration:'1:00', thumb:'t1', hasCaptions:true },
  { id:'bbbbbbbbbbb', title:'Plain', channel:'Ch', duration:'2:00', thumb:'t2', hasCaptions:false },
  { id:'ccccccccccc', title:'Unknown', channel:'Ch', duration:'3:00', thumb:'t3' }
] };
var h = v225YtResultsHtml();
__out.badgeCount = (h.match(/v255ytcc/g) || []).length;
__out.badgeText = (h.match(/💬 자막 있음/g) || []).length;
__out.badgeInCaptioned = h.indexOf('v255ytcc') > 0 && h.indexOf('Captioned') < h.indexOf('v255ytcc') && h.indexOf('v255ytcc') < h.indexOf('Plain');
'''

script = MOCK_HEAD + '\n'.join(pieces) + '\n' + RUN + '\nJSON.stringify(__out);'
o = {}
try:
    esprima.parseScript(MOCK_HEAD + RUN)
    o = json.loads(quickjs.Context().eval(script))
except Exception as exc:
    print('  quickjs 실행 오류:', str(exc)[:500])
    o = {}

check('quickjs — 처음엔 안내 숨김 · #v232YtCapBtn 누르면 안내 카드 먼저 표시 (토글 0회) · 문구 7개 국어',
      o.get('guideHiddenBefore') is True and o.get('guideShown') is True and o.get('toggledAfterBtn') == 0
      and o.get('goText') == 'GO' and o.get('cancelText') == 'CANCEL', str([o.get('guideShown'), o.get('toggledAfterBtn')]))
check('quickjs — ✅ 전체 화면으로 시작 → 안내 숨김 + v232YtCapToggle 1회 · 이미 켜져 있으면 안내 없이 바로 토글',
      o.get('guideHiddenAfterGo') is True and o.get('toggledAfterGo') == 1
      and o.get('guideHiddenWhenOn') is True and o.get('toggledWhenOn') == 2,
      str([o.get('toggledAfterGo'), o.get('toggledWhenOn')]))
check('quickjs — v255YtSetScreenOcr(true/false) → AND.setYtScreenOcr(on = want && CAP.on, lang=ko) · CAP.on=false 면 false',
      o.get('ocrHooks1') == [[True, 'ko']]
      and o.get('ocrHooks2') == [[True, 'ko'], [False, 'ko']]
      and o.get('ocrHooks3') == [[True, 'ko'], [False, 'ko'], [False, 'ko']],
      str([o.get('ocrHooks1'), o.get('ocrHooks2'), o.get('ocrHooks3')]))
check('quickjs — OCR 문장 → v232YtPauseNow 1회 + v232YtHandleSentence("Hello world.", "en", "", "") (기존 원문·번역 경로)',
      o.get('ocr1') is True and o.get('pause1') == 1
      and o.get('sent1') == [['Hello world.', 'en', '', '']], str(o.get('sent1')))
check('quickjs — 연속 같은 OCR 문장 중복 제거(8초) · 9초 뒤에는 다시 표시 · 다른 문장은 공백 정리 후 전달 · 빈 값 무시',
      o.get('ocrDup') is False and o.get('pauseDup') == 1 and o.get('sentCountDup') == 1
      and o.get('ocrAgainAfter9s') is True and o.get('sentCountAgain') == 2
      and o.get('ocr2') is True and o.get('sent2') == ['How are you?', 'en', '', '']
      and o.get('ocrEmpty') is False, str([o.get('ocrDup'), o.get('sentCountAgain'), o.get('sent2')]))
check('quickjs — v225YtResultsHtml: hasCaptions === true 인 카드에만 .v255ytcc 💬 자막 있음 배지 (2개 중 1개)',
      o.get('badgeCount') == 1 and o.get('badgeText') == 1 and o.get('badgeInCaptioned') is True,
      str([o.get('badgeCount'), o.get('badgeText'), o.get('badgeInCaptioned')]))

# ======================================================================
print('\n[⑥ Cloudflare 워커 june-bee-ai v255 — ?ytsearch= hasCaptions]')
# ======================================================================
w = open(WORKER_V255, encoding='utf-8').read() if os.path.exists(WORKER_V255) else ''
mod = open(WORKER_MOD, encoding='utf-8').read() if os.path.exists(WORKER_MOD) else ''
check('work/worker/june-bee-ai.v255.js · v255_search_module.js 존재', bool(w) and bool(mod))
check('워커 v255 — v225ytHasCaptions · videoRenderer.badges(metadataBadgeRenderer) label/accessibilityData 검사',
      'function v225ytHasCaptions(v)' in w and 'metadataBadgeRenderer' in w
      and 'accessibilityData' in w and 'arr = (v && Array.isArray(v.badges))' in w)
check('워커 v255 — ?ytsearch= 응답 각 항목 hasCaptions: v225ytHasCaptions(v) · Piped 폴백도 hasCaptions',
      'hasCaptions: v225ytHasCaptions(v)' in w and 'hasCaptions: !!(it.subtitles' in w
      and "if (url.searchParams.get('ytsearch')) return v225ytSearch(url, cors);" in w)
wctx = quickjs.Context()
worker_ok = True
worker_detail = ''
try:
    wctx.eval(mod)
    sample = [
        {'badges': [{'metadataBadgeRenderer': {'style': 'BADGE_STYLE_TYPE_MEDIA', 'label': '자막'}}]},
        {'badges': [{'metadataBadgeRenderer': {'style': 'BADGE_STYLE_TYPE_MEDIA', 'label': 'CC', 'accessibilityData': {'label': 'Closed captions'}}}]},
        {'badges': [{'metadataBadgeRenderer': {'style': 'BADGE_STYLE_TYPE_MEDIA', 'label': '4K'}}]},
        {'badges': [{'metadataBadgeRenderer': {'style': 'BADGE_STYLE_TYPE_LIVE_NOW', 'label': 'LIVE'}}]},
        {'badges': []},
    ]
    wctx.eval('var S = ' + json.dumps(sample, ensure_ascii=False) + ';')
    got_caps = json.loads(wctx.eval('JSON.stringify(S.map(v225ytHasCaptions))'))
    # videoRenderer HTML fixture
    fixture = {'contents': [{'videoRenderer': {'videoId': 'I3CMzFeb0Wc', 'title': {'runs': [{'text': 'Captioned'}]},
                                             'ownerText': {'runs': [{'text': 'Ch'}]}, 'lengthText': {'simpleText': '1:00'},
                                             'badges': [{'metadataBadgeRenderer': {'style': 'BADGE_STYLE_TYPE_MEDIA', 'label': '자막'}}]}},
                            {'videoRenderer': {'videoId': '1F04OEfZvhU', 'title': {'runs': [{'text': 'Plain'}]},
                                             'ownerText': {'runs': [{'text': 'Ch'}]}, 'lengthText': {'simpleText': '2:00'},
                                             'badges': []}}]}
    wctx.set('H', '<script>var ytInitialData = ' + json.dumps(fixture, ensure_ascii=False) + ';</script>')
    items = json.loads(wctx.eval('JSON.stringify(v225ytParseHtml(H))'))
    check('quickjs 워커 — CC · 자막 · Closed captions 배지 true · 4K/LIVE/배지없음 false', got_caps == [True, True, False, False, False], str(got_caps))
    check('quickjs 워커 — videoRenderer 파싱 결과 각 항목 hasCaptions 포함 (자막 true / 무자막 false)',
          len(items) == 2 and items[0].get('hasCaptions') is True and items[1].get('hasCaptions') is False
          and all('hasCaptions' in it for it in items), str([(it.get('id'), it.get('hasCaptions')) for it in items]))
except Exception as exc:
    worker_ok = False
    worker_detail = str(exc)[:200]
    check('quickjs 워커 — v255_search_module.js 실행', False, worker_detail)

# ======================================================================
print('\n결과: 통과 %d / %d' % (checks[0] - len(fails), checks[0]))
if fails:
    print('실패 %d개:' % len(fails))
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('ALL PASS')
