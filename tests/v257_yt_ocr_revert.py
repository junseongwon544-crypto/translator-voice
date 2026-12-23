# -*- coding: utf-8 -*-
"""v257 검사 — 🔧 June bee v257 (1.0.140) 유튜브 학습 화면 자막 OCR 제거 · 어제(오디오 캡처) 모드 복구

v255 에서 넣은 화면 속 자막(하드 자막) OCR 이 앱 화면 아래 번역 카드까지 다시 읽어
무한히 카드를 만들던 문제 → OCR 파이프라인만 제거하고 v256 기능은 그대로 둔다.

 ① 버전 257 / 1.0.140 · v257 공지 카드 7개 국어(비한국어 한글 0) · esprima · assets
 ② Kotlin — YoutubeAudioCaptureService: VirtualDisplay · ImageReader · ML Kit OCR 루프 · setOcrEnabled 제거 (v254 오디오 캡처 전용)
            MainActivity: setYtScreenOcr · dispatchYtAudioOcr 제거 · MediaProjectionConfig('전체 화면' 기본 유도)는 유지
 ③ index.html — OCR JS/UI(v255YtOnOcrSentence · v255YtSetScreenOcr · jb255YtOnOcrSentence · v255YtOcrOn …) 제거 · 훅 제거
              #v255YtCapGuide(전체 화면 안내) · 💬 자막 있음 배지(hasCaptions) · 오디오 캡처 경로는 유지
 ④ v256 기능 보존 — 책자 보기 · TTS 중 듣기 멈춤 · 이어폰 고정값(듣는 방법 카드) · 오류 로그 코드/보내기
 ⑤ quickjs — 안내 카드는 그대로 동작 · v255YtOnOcrSentence 는 정의되지 않음

  python3 tests/v257_yt_ocr_revert.py [index.html 경로]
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
CAP_KT = open(os.path.join(JAVA, 'YoutubeAudioCaptureService.kt'), encoding='utf-8').read()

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
        elif in_blk:
            if c == '*' and n == '/':
                in_blk = False
                k += 1
        elif in_str:
            if c == '\\':
                k += 1
            elif c == in_str:
                in_str = None
        else:
            if c == '/' and n == '/':
                in_line = True
                k += 1
            elif c == '/' and n == '*':
                in_blk = True
                k += 1
            elif c in ('"', "'", '`'):
                in_str = c
            elif c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0:
                    return src[i:k + 1]
        k += 1
    return src[i:k]


def func_src(src, name):
    m = re.search(r'function\s+' + re.escape(name) + r'\s*\(', src)
    if not m:
        return ''
    return brace_from(src, m.start())


def nocomment(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    return re.sub(r'//[^\n]*', '', s)


print('v257 검사 — 유튜브 학습 화면 자막 OCR 제거 · 어제 모드 복구 —', path)

# ======================================================================
print('\n[① 버전 · 공지 · 문법 · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 340', vc is not None and int(vc.group(1)) == 340, vc.group(1) if vc else '')
check('gradle versionName 1.0.140', vn is not None and vn.group(1) == '1.0.140', vn.group(1) if vn else '')
check('푸터 1.0.140', '<div class="footver">June bee Version 1.0.140</div>' in html)
check('여행비서 버전 표기 1.0.140', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.140<', html) is not None)
check('appVersion 7개 국어 = 1.0.140 · 1.0.140 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.140'[^}]*es:'June bee Version 1\.0\.140'\}", html) is not None
      and html.count('1.0.140') == 9, str(html.count('1.0.140')))
cards = re.findall(r'✨ June bee v257 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v257 공지 카드 7개 국어 · 비한국어 6장 한글 0건',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v257 공지 7개 국어 · v256 카드보다 앞 (v262 카드가 그 위에 붙는다)',
      html.count('✨ June bee v257 ') == 7
      and html.find('✨ June bee v257 ') < html.find('✨ June bee v256 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v340 " % lg) in html for lg in LANGS))
ko_card = cards[0] if cards else ''
check('v257 공지 한국어 — 화면 자막 OCR 제거 · 오디오 캡처(Whisper·Gemini) 복구 · v256 기능 유지',
      all(k in ko_card for k in ['화면 자막 OCR', '오디오 캡처', 'Whisper', 'Gemini', 'v256', '유튜브 학습']), ko_card[:90])
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js, err = False, 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 모든 <script> (%d블록)' % len(blocks_js), ok_js, err)
check('assets/index.html 과 바이트 동일', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())
check('1.0.56 잔존 0', '1.0.56' not in html)

# ======================================================================
print('\n[② Kotlin — YoutubeAudioCaptureService OCR 제거 · MainActivity 브리지 제거 (전체 화면 유도는 유지)]')
# ======================================================================
check('YoutubeAudioCaptureService — OCR imports 없음 (VirtualDisplay · ImageReader · DisplayManager · Image · ML Kit TextRecognition · Tasks)',
      all(x not in CAP_KT for x in ['import android.hardware.display.VirtualDisplay', 'import android.media.ImageReader',
                                     'import android.hardware.display.DisplayManager', 'import android.media.Image',
                                     'import com.google.mlkit.vision.text.TextRecognition', 'TextRecognizer',
                                     'KoreanTextRecognizerOptions', 'JapaneseTextRecognizerOptions',
                                     'ChineseTextRecognizerOptions', 'TextRecognizerOptions',
                                     'import com.google.mlkit.vision.common.InputImage', 'import com.google.android.gms.tasks.Tasks']))
check('YoutubeAudioCaptureService — OCR 상수/상태/함수 없음 (OCR_* · ocrEnabled · setOcrEnabled · startScreenOcr · stopScreenOcr · runScreenOcr · yt-screen-ocr · imageToSubtitleCrop · ocrBitmap · recognizerFor)',
      all(x not in CAP_KT for x in ['OCR_INTERVAL_MS', 'OCR_STABLE_SENTENCE_MS', 'OCR_PUNCT_STABLE_MS', 'OCR_MIN_HOLD_MS',
                                     'OCR_DEDUPE_MS', 'OCR_AUDIO_SUPPRESS_MS', 'ocrEnabled', 'setOcrEnabled', 'ocrLangHint',
                                     'ocrVirtualDisplay', 'ocrReader', 'ocrThread', 'ocrRecognizer', 'startScreenOcr', 'stopScreenOcr',
                                     'runScreenOcr', 'yt-screen-ocr', 'imageToSubtitleCrop', 'ocrBitmap', 'recognizerFor',
                                     'dispatchOcrSentence', 'dispatchYtAudioOcr', 'endsWithSentencePunct', 'isOcrNoise']))
check('YoutubeAudioCaptureService — v254 오디오 캡처 전용 그대로 (startCapture(mp) · AudioPlaybackCaptureConfiguration · MIN_VOICED_MS · transcribeExecutor · Whisper/Gemini 전사)',
      'startCapture(mp)' in CAP_KT and 'AudioPlaybackCaptureConfiguration' in CAP_KT
      and 'voicedSnapshot >= MIN_VOICED_MS && pcm.size >= SAMPLE_RATE / 3' in CAP_KT
      and 'transcribeExecutor' in CAP_KT and 'E16' in CAP_KT)
check('YoutubeAudioCaptureService — onStartCommand 에 startScreenOcr(mp) 없음 · finishStop/onDestroy 에 stopScreenOcr 없음',
      'startScreenOcr(mp)' not in CAP_KT and 'stopScreenOcr' not in CAP_KT)
check('MainActivity — setYtScreenOcr · dispatchYtAudioOcr · jb255YtOnOcrSentence 없음',
      'setYtScreenOcr' not in MAIN_KT and 'dispatchYtAudioOcr' not in MAIN_KT and 'jb255YtOnOcrSentence' not in MAIN_KT)
lp_i = MAIN_KT.find('fun launchYtProjectionConsent')
lp = brace_from(MAIN_KT, lp_i) if lp_i >= 0 else ''
check('MainActivity — MediaProjectionConfig import 유지 · Android 14+ createConfigForDefaultDisplay() · Android 13 이하 기존 호출',
      'import android.media.projection.MediaProjectionConfig' in MAIN_KT
      and 'Build.VERSION.SDK_INT >= 34' in lp
      and 'mpm.createScreenCaptureIntent(MediaProjectionConfig.createConfigForDefaultDisplay())' in lp
      and 'mpm.createScreenCaptureIntent()' in lp)
check('MainActivity — 오디오 캡처 브리지 유지 (startYtAudioCapture · stopYtAudioCapture · setYtAudioOptions · isYtAudioCapturing)',
      all(x in MAIN_KT for x in ['fun startYtAudioCapture(', 'fun stopYtAudioCapture(', 'fun setYtAudioOptions(', 'fun isYtAudioCapturing(']))

# ======================================================================
print('\n[③ index.html — OCR JS/UI 제거 · 안내 카드/배지/오디오 캡처 경로 유지]')
# ======================================================================
check('OCR JS/UI 모두 없음 — v255YtOnOcrSentence · v255YtSetScreenOcr · jb255YtOnOcrSentence · V255_YT_OCR · v255YtOcrOn · v255YtApplyScreenOcr · v255YtOnCaptureStarted · setYtScreenOcr',
      all(x not in html for x in ['v255YtOnOcrSentence', 'v255YtSetScreenOcr', 'jb255YtOnOcrSentence', 'V255_YT_OCR',
                                   'v255YtOcrOn', 'v255YtApplyScreenOcr', 'v255YtOnCaptureStarted', 'v255YtOcrReset',
                                   'v255YtOcrEnabledNow', 'v255YtOcrStatusPaint', 'setYtScreenOcr', 'Native.ytScreenOcr',
                                   'jb255.ocr', 'OCR_AUDIO_SUPPRESS', 'VirtualDisplay']))
check('OCR 상태 문구 없음 — 「화면 자막을 읽는 중 · 문장이 끝나면 자동으로 멈춰 번역해요」 i18n 키 제거',
      '화면 자막을 읽는 중' not in html and 'Reading on-screen subtitles' not in html)
check('v223YtLoad — 무자막 영상(v223YtNoCaption)은 안내만 · OCR 켜기 호출 없음 (기존 오디오 캡처 경로로만)',
      'v255YtSetScreenOcr' not in func_src(html, 'v223YtLoad')
      and "if(!segs.length || d.noCaption){" in func_src(html, 'v223YtLoad')
      and "if(!sents.length){ v223YtSetStatus(v215T('v223YtNoCaption')); return; }" in func_src(html, 'v223YtLoad'))
check('v232YtAudioEvent started — v255YtApplyScreenOcr / v255YtOnCaptureStarted 없음 · v232YtCapStatusSet(v232YtCapOn) 유지',
      'v255Yt' not in func_src(html, 'v232YtAudioEvent') and "v232YtCapStatusSet(v215T('v232YtCapOn'))" in func_src(html, 'v232YtAudioEvent'))
check('v236YtApplyAudioOptions — OCR 훅 없음 · N.setYtAudioOptions 유지',
      'v255Yt' not in func_src(html, 'v236YtApplyAudioOptions') and 'N.setYtAudioOptions(' in func_src(html, 'v236YtApplyAudioOptions'))
check('MK #v255YtCapGuide 카드 유지 — 전체 화면 · 오디오 공유 · 확인(지금 시작) · 버튼 #v255YtCapGo/#v255YtCapCancel',
      all(x in html for x in ['id="v255YtCapGuide" hidden', 'id="v255YtCapGuideText"', 'id="v255YtCapGo"', 'id="v255YtCapCancel"'])
      and '오디오 공유' in cut('id="v255YtCapGuide"', 'id="v249YtTextOnly"', html))
check('안내 카드 스크립트 유지 — v255YtCapGuideShow/Hide/BtnClick/Go · 와이어(#v232YtCapBtn/#v255YtCapGo/#v255YtCapCancel) · window.jb255.guide',
      all(('function ' + f + '(') in html for f in ['v255YtCapGuideShow', 'v255YtCapGuideHide', 'v255YtCapBtnClick', 'v255YtCapGuideGo'])
      and "on('v255YtCapGo', 'click'" in html and "on('v255YtCapCancel', 'click'" in html
      and 'window.jb255 = {' in html and 'guide: {' in html)
check('v255 i18n 유지 — v255YtCapGuide · v255YtCapGuideGo · v255YtCapGuideCancel · v255YtCaptions (7개 국어)',
      all(('%s:{' % k) in html for k in ['v255YtCapGuide', 'v255YtCapGuideGo', 'v255YtCapGuideCancel', 'v255YtCaptions'])
      and 'v255YtCaptions:{ko:\'💬 자막 있음\'' in html)
check('검색 결과 💬 자막 있음 배지 유지 — v225YtResultsHtml hasCaptions === true → .v255ytcc',
      'it.hasCaptions === true' in func_src(html, 'v225YtResultsHtml') and 'v255ytcc' in func_src(html, 'v225YtResultsHtml'))
check('오디오 캡처 경로 유지 — v232YtCapStart → N.startYtAudioCapture(lg, gk, to) · v232YtHandleSentence · v232YtPauseNow · v223YtTranslate',
      'N.startYtAudioCapture(lg, gk, to)' in func_src(html, 'v232YtCapStart')
      and ('function v232YtHandleSentence(' in html) and ('function v232YtPauseNow(' in html)
      and ('function v223YtTranslate(' in html))
check('v255 공지 카드는 기록으로 남음 (7개 국어)', html.count('✨ June bee v255 ') == 7)

# ======================================================================
print('\n[④ v256 기능 보존 — 책자 보기 · TTS 중 듣기 멈춤 · 이어폰 고정값 · 오류 로그]')
# ======================================================================
check('📖 책자 보기 — #v256BookOverlay · #v256BookPage · #v256BookNextDay · #v256EditSheet · v229CourseResultHtml 의 #v256BookBtn',
      all(x in html for x in ['id="v256BookOverlay"', 'id="v256BookPage"', 'id="v256BookNextDay"', 'id="v256EditSheet"', 'id="v256BookBtn"']))
check('🔇 TTS 읽는 중 듣기 멈춤 — V256_EAR_BUSY_MAX_MS 20000 · v256EarSpeaking · v256EarBusyNow · v256EarSetBusy',
      'var V256_EAR_BUSY_MAX_MS = 20000;' in html
      and all(('function ' + f + '(') in html for f in ['v256EarSpeaking', 'v256EarBusyNow', 'v256EarSetBusy']))
check('🎚️ 이어폰 고정값 — #v256MicModeBox / #v256MicPhone / #v256MicPocket · V256_FIXED_TUNE · v256FixedTune()',
      all(x in html for x in ['id="v256MicModeBox"', 'id="v256MicPhone"', 'id="v256MicPocket"', 'V256_FIXED_TUNE'])
      and 'function v256FixedTune(' in html)
check('🐛 오류 로그 코드·✉️ 로그 보내기 — sendErrorMail · v256ErrMailSend · jbTraceJs 유지',
      'fun sendErrorMail(' in MAIN_KT and 'sendErrorMail' in html and 'v256ErrMailSend' in html)
check('v256 테스트 튜닝 제거 상태 유지 — #v237TuneBox · #v237Gain 없음', 'id="v237TuneBox"' not in html and 'id="v237Gain"' not in html)

# ======================================================================
print('\n[⑤ quickjs — 안내 카드 동작 유지 · v255YtOnOcrSentence 미정의]')
# ======================================================================
MOCK_HEAD = r'''
var __I18N = {
  v255YtCapGuide:{ko:'A', en:'B'}, v255YtCapGuideGo:{ko:'GO', en:'GO'}, v255YtCapGuideCancel:{ko:'CANCEL', en:'CANCEL'}
};
var uiLang = 'ko';
function v215T(k, p){ var m = __I18N[k]; return m ? (m[uiLang] || m.ko || m.en || k) : k; }
var __els = {};
function __mkEl(id){ return { id:id, hidden:false, textContent:'', _scrolled:0,
  scrollIntoView:function(){ this._scrolled++; }, setAttribute:function(){}, getAttribute:function(){ return null; } }; }
function __el(id){ if(!__els[id]) __els[id]=__mkEl(id); return __els[id]; }
['v255YtCapGuide','v255YtCapGuideText','v255YtCapGo','v255YtCapCancel'].forEach(__el);
__els['v255YtCapGuide'].hidden = true;
function v215El(id){ return __els[id] || null; }
var V232_YT_CAP = { on:false, starting:false };
var __guideGo = 0;
function v232YtCapToggle(){ __guideGo++; return 'toggled'; }
var window = {};
'''
pieces = [func_src(html, fn) for fn in ['v255YtCapGuideShow', 'v255YtCapGuideHide', 'v255YtCapBtnClick', 'v255YtCapGuideGo']]
RUN = r'''
var __out = {};
__out.hiddenBefore = __els['v255YtCapGuide'].hidden;
__out.click1 = v255YtCapBtnClick();
__out.shown = (__els['v255YtCapGuide'].hidden === false);
__out.toggled1 = __guideGo;
__out.go = v255YtCapGuideGo();
__out.hiddenAfterGo = __els['v255YtCapGuide'].hidden;
__out.toggled2 = __guideGo;
__out.hasOcrFn = (typeof v255YtOnOcrSentence !== 'undefined') || (typeof v255YtSetScreenOcr !== 'undefined') || (typeof v255YtApplyScreenOcr !== 'undefined');
__out.bareWindowOcr = (typeof window.jb255YtOnOcrSentence !== 'undefined');
'''
script = MOCK_HEAD + '\n'.join(pieces) + '\n' + RUN + '\nJSON.stringify(__out);'
o = {}
try:
    esprima.parseScript(MOCK_HEAD + '\n'.join(pieces) + '\n' + RUN)
    o = json.loads(quickjs.Context().eval(script))
except Exception as exc:
    print('  quickjs 실행 오류:', str(exc)[:400])
    o = {}
check('quickjs — #v232YtCapBtn 누르면 안내 카드 먼저 (토글 0회) · ✅ 전체 화면으로 시작 → 숨김 + 토글 1회',
      o.get('hiddenBefore') is True and o.get('shown') is True and o.get('toggled1') == 0
      and o.get('hiddenAfterGo') is True and o.get('toggled2') == 1, str(o))
check('quickjs — OCR 함수(v255YtOnOcrSentence·v255YtSetScreenOcr·v255YtApplyScreenOcr·window.jb255YtOnOcrSentence) 모두 미정의',
      o.get('hasOcrFn') is False and o.get('bareWindowOcr') is False, str([o.get('hasOcrFn'), o.get('bareWindowOcr')]))

# ======================================================================
print('\n결과: 통과 %d / %d' % (checks[0] - len(fails), checks[0]))
if fails:
    print('실패 %d개:' % len(fails))
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('ALL PASS')
