# -*- coding: utf-8 -*-
"""v255 검사 — 🎓 June bee v255 유튜브 학습 보강 (v257 화면 자막 OCR 제거 반영)

v257 (1.0.152) 에서 v255 의 화면 속 자막(하드 자막) OCR 파이프라인을 제거했다.
(앱 화면 아래 번역 카드·버튼 글씨까지 다시 읽어 카드를 무한히 만들던 문제)
이 파일은 v255 에서 지금도 남아 있는 것과, OCR 이 완전히 빠졌는지를 검사한다:

① 화면·소리 공유 허용 창 '전체 화면' 기본 유도 + 허용 창 전 안내
   · MainActivity.launchYtProjectionConsent — Android 14+ (API 34) MediaProjectionConfig.createConfigForDefaultDisplay()
   · index.html #v255YtCapGuide — 「전체 화면을 선택하고 오디오 공유 스위치를 켠 뒤 확인(지금 시작)」 안내 카드
     (v232YtCapBtn → 안내 먼저 → ✅ 전체 화면으로 시작 → v232YtCapToggle)

② 검색 목록 「💬 자막 있음」 표시
   · Cloudflare 워커 june-bee-ai ?ytsearch= 응답 각 항목 hasCaptions(boolean)
   · index.html v225YtResultsHtml — hasCaptions === true 이면 💬 자막 있음 배지(.v255ytcc)

③ v257 확인 — 화면 자막 OCR 코드(서비스 VirtualDisplay·ImageReader·ML Kit / 브리지 / JS) 모두 제거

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


print('v255 검사 — 유튜브 학습 보강 (전체 화면 유도 · 💬 자막 있음 · v257 OCR 제거) —', path)

# ======================================================================
print('\n[① 버전 · 공지 · 문법 · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 352', vc is not None and int(vc.group(1)) == 352, vc.group(1) if vc else '')
check('gradle versionName 1.0.152', vn is not None and vn.group(1) == '1.0.152', vn.group(1) if vn else '')
check('푸터 1.0.152', '<div class="footver">June bee Version 1.0.152</div>' in html)
check('여행비서 버전 표기 1.0.152', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.151<', html) is not None)
check('appVersion 7개 국어 = 1.0.152 · 1.0.152 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.151'[^}]*es:'June bee Version 1\.0\.151'\}", html) is not None
      and html.count('1.0.152') == 9, str(html.count('1.0.152')))
cards = re.findall(r'✨ June bee v255 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v255 공지 카드 7개 국어 · 비한국어 6장 한글 0건',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v255 공지가 각 언어 v254 카드보다 앞 · 맨 위는 v257 카드',
      html.count('✨ June bee v255 ') == 7
      and html.find('✨ June bee v255 ') < html.find('✨ June bee v254 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v352 " % lg) in html for lg in LANGS))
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
print('\n[② MainActivity.kt — 전체 화면 기본 유도 (유지) · OCR 브리지 없음]')
# ======================================================================
check('import android.media.projection.MediaProjectionConfig', 'import android.media.projection.MediaProjectionConfig' in MAIN_KT)
lp = kt_fun(MAIN_KT, 'launchYtProjectionConsent')
check('launchYtProjectionConsent — Build.VERSION.SDK_INT >= 34 에서 MediaProjectionConfig.createConfigForDefaultDisplay()',
      'Build.VERSION.SDK_INT >= 34' in lp
      and 'mpm.createScreenCaptureIntent(MediaProjectionConfig.createConfigForDefaultDisplay())' in lp)
check('launchYtProjectionConsent — Android 13 이하 기존 mpm.createScreenCaptureIntent() 유지 · startActivityForResult(consentIntent, REQ_YT_CAPTURE)',
      'mpm.createScreenCaptureIntent()' in lp and 'startActivityForResult(consentIntent, REQ_YT_CAPTURE)' in lp)
check('v257 OCR 브리지 제거 — setYtScreenOcr · dispatchYtAudioOcr · jb255YtOnOcrSentence 없음',
      'setYtScreenOcr' not in MAIN_KT and 'dispatchYtAudioOcr' not in MAIN_KT
      and 'jb255YtOnOcrSentence' not in MAIN_KT)

# ======================================================================
print('\n[③ YoutubeAudioCaptureService.kt — v255 화면 자막 OCR 파이프라인 제거 (v254 오디오 캡처 전용)]')
# ======================================================================
check('OCR imports 없음 — VirtualDisplay · ImageReader · DisplayManager · Image · ML Kit TextRecognition',
      all(x not in CAP_KT for x in ['import android.hardware.display.VirtualDisplay', 'import android.media.ImageReader',
                                     'import android.hardware.display.DisplayManager', 'import android.media.Image',
                                     'import com.google.mlkit.vision.text.TextRecognition', 'TextRecognizer',
                                     'KoreanTextRecognizerOptions', 'JapaneseTextRecognizerOptions',
                                     'ChineseTextRecognizerOptions', 'import com.google.mlkit.vision.common.InputImage',
                                     'import com.google.android.gms.tasks.Tasks']))
check('OCR 상수·상태 없음 — OCR_INTERVAL_MS · OCR_STABLE_SENTENCE_MS · OCR_AUDIO_SUPPRESS_MS · ocrEnabled · setOcrEnabled · ocrLangHint',
      all(x not in CAP_KT for x in ['OCR_INTERVAL_MS', 'OCR_STABLE_SENTENCE_MS', 'OCR_PUNCT_STABLE_MS', 'OCR_MIN_HOLD_MS',
                                     'OCR_DEDUPE_MS', 'OCR_AUDIO_SUPPRESS_MS', 'ocrEnabled', 'setOcrEnabled', 'ocrLangHint',
                                     'ocrVirtualDisplay', 'ocrReader', 'ocrThread', 'ocrRecognizer']))
check('OCR 함수 없음 — startScreenOcr · stopScreenOcr · runScreenOcr · dispatchOcrSentence · imageToSubtitleCrop · ocrBitmap · recognizerFor · yt-screen-ocr',
      all(x not in CAP_KT for x in ['fun startScreenOcr', 'fun stopScreenOcr', 'fun runScreenOcr', 'fun dispatchOcrSentence',
                                     'fun imageToSubtitleCrop', 'fun ocrBitmap', 'fun recognizerFor', 'yt-screen-ocr',
                                     'startScreenOcr(mp)', 'dispatchYtAudioOcr']))
check('v254 오디오 캡처 전용으로 복구 — startCapture(mp) · AudioPlaybackCaptureConfiguration · transcribeExecutor 유지',
      'startCapture(mp)' in CAP_KT and 'AudioPlaybackCaptureConfiguration' in CAP_KT
      and 'transcribeExecutor' in CAP_KT and 'MIN_VOICED_MS' in CAP_KT
      and 'voicedSnapshot >= MIN_VOICED_MS && pcm.size >= SAMPLE_RATE / 3' in CAP_KT)

# ======================================================================
print('\n[④ index.html 정적 — 전체 화면 안내 · 💬 자막 있음 배지 (유지) · OCR 훅 제거]')
# ======================================================================
yt_mk = cut('<div id="v223YtModal"', '<div id="v223YtSharePrompt"', html)
check('모달에 #v255YtCapGuide(hidden) · 전체 화면 · 오디오 공유 · 확인(지금 시작) 안내 · 버튼 #v255YtCapGo/#v255YtCapCancel',
      'id="v255YtCapGuide" hidden' in yt_mk and '전체 화면' in yt_mk and '오디오 공유' in yt_mk
      and '확인(지금 시작)' in yt_mk and 'id="v255YtCapGo"' in yt_mk and 'id="v255YtCapCancel"' in yt_mk)
check('안내 카드 위치 — #v232YtCapStatus 아래 · #v249YtTextOnly 위 · 영상(.v223ytvidwrap) 위',
      yt_mk.find('id="v232YtCapStatus"') < yt_mk.find('id="v255YtCapGuide"') < yt_mk.find('id="v249YtTextOnly"')
      < yt_mk.find('class="v223ytvidwrap"'))
check('안내 문구에 OCR 언급 없음 — 전체 화면 + 오디오 공유 기준',
      'OCR' not in cut('id="v255YtCapGuide"', 'id="v249YtTextOnly"', html))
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
new_keys = ['v255YtCapGuide', 'v255YtCapGuideGo', 'v255YtCapGuideCancel', 'v255YtCaptions']
bad = [k for k in new_keys if not (all(i18n_vals.get(k, {}).get(lg, '').strip() for lg in LANGS))]
check('i18n 키 4개 × 7개 국어 — v255YtCapGuide/Go/Cancel · v255YtCaptions (v255YtOcrOn 없음)', not bad and 'v255YtOcrOn' not in html, str(bad))
check('i18n 한국어 — 안내(전체 화면 · 오디오 공유 · 확인(지금 시작)) · 💬 자막 있음',
      '전체 화면' in i18n_vals.get('v255YtCapGuide', {}).get('ko', '')
      and '오디오 공유' in i18n_vals.get('v255YtCapGuide', {}).get('ko', '')
      and '확인(지금 시작)' in i18n_vals.get('v255YtCapGuide', {}).get('ko', '')
      and i18n_vals.get('v255YtCaptions', {}).get('ko') == '💬 자막 있음')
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
check('v257 OCR 훅 제거 — v223YtLoad 에 v255YtSetScreenOcr 없음 · 자막 트랙 없으면 안내만 (오디오 캡처는 기존 경로)',
      'v255YtSetScreenOcr' not in ld and 'v255YtApplyScreenOcr' not in ld
      and "if(!segs.length || d.noCaption){" in ld and "v223YtSetStatus(v215T('v223YtNoCaption'))" in ld)
check('v257 OCR 훅 제거 — Native.setYtScreenOcr 래퍼 · Native.ytScreenOcr · window.jb255YtOnOcrSentence · window.jb255.ocr 모두 없음',
      'setYtScreenOcr' not in html and 'Native.ytScreenOcr' not in html
      and 'jb255YtOnOcrSentence' not in html and 'v255YtOnOcrSentence' not in html
      and 'v255YtApplyScreenOcr' not in html and 'v255YtSetScreenOcr' not in html
      and 'v255YtOnCaptureStarted' not in html and 'V255_YT_OCR' not in html and 'jb255.ocr' not in html)
check('v257 OCR 훅 제거 — v232YtAudioEvent started · v236YtApplyAudioOptions 에 OCR 훅 없음',
      'v255YtApplyScreenOcr' not in func_src(html, 'v232YtAudioEvent')
      and 'v255YtOnCaptureStarted' not in func_src(html, 'v232YtAudioEvent')
      and 'v255YtApplyScreenOcr' not in func_src(html, 'v236YtApplyAudioOptions'))
check('v257 안내 카드 유지 — v223YtOpen → v255YtCapGuideHide · window.jb255.guide 노출',
      'v255YtCapGuideHide()' in func_src(html, 'v223YtOpen') and 'window.jb255 = {' in html and 'guide: {' in html)

# ======================================================================
print('\n[⑤ quickjs — 안내 카드 · 💬 자막 있음 배지]')
# ======================================================================
pieces = []
pieces.append(func_src(html, 'v225YtResultsHtml'))
for fn in ['v255YtCapGuideShow', 'v255YtCapGuideHide', 'v255YtCapBtnClick', 'v255YtCapGuideGo']:
    src = func_src(html, fn)
    if not src:
        print('  !! missing function', fn)
    pieces.append(src)

MOCK_HEAD = r'''
var __I18N = {
  v255YtCapGuide:{ko:'A', en:'B'}, v255YtCapGuideGo:{ko:'GO', en:'GO'}, v255YtCapGuideCancel:{ko:'CANCEL', en:'CANCEL'},
  v255YtCaptions:{ko:'💬 자막 있음', en:'💬 CC available'},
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
var __guideGo = 0;
function v232YtCapToggle(){ __guideGo++; return 'toggled'; }
var window = {};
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
/* ④ 자막 있음 배지 — hasCaptions true 만 💬 자막 있음 */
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
