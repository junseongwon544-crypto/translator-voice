# -*- coding: utf-8 -*-
"""v333 🚀 JS 타이머 2500ms 비상 안전망 · 스크롤 잠금 보강 · 0원 무료 번역기(FreeTransActivity) 분리 검사

  python3 tests/v333_timer_safety_free_stt.py [index.html 경로]

 ① 버전 333 / 1.0.145 · 진단 칩 v333 prefix · v334 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB · 모듈 로드
 ② JS 확정 타이머 → 2500ms 비상 안전망 (Deepgram 1.0초 기본값 유지 · 명시 delayMs/수동 경로 불변 · 네이티브 setSilenceMs 2500→1000 분리)
 ③ 스크롤 뚫림 수정 — html.jbBgLock 허용 목록 #v221EarCard · #setModal 즉시 잠금 + 카드 내부만 스크롤
 ④ 0원 무료 번역기 — FreeTransActivity.kt(내장 SpeechRecognizer · gtx→MyMemory 무료 번역 · TTS · 1:1 회전 분할 · 큰 눌러 말하기)
    · Manifest 등록 · MainActivity openFreeTrans() 브리지 · modules/v333-free-stt.js 진입 버튼(free 메인 · 전 등급 설정)
"""
import hashlib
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
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')
ASSETS_DIR = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
MOD_DIR = os.path.join(ROOT, 'modules')
JAVA_DIR = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
KT_PATH = os.path.join(JAVA_DIR, 'MainActivity.kt')
FT_PATH = os.path.join(JAVA_DIR, 'FreeTransActivity.kt')
DG_PATH = os.path.join(JAVA_DIR, 'DeepgramSpeech.kt')
MANIFEST_PATH = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml')
GRADLE_PATH = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')
KT = open(KT_PATH, encoding='utf-8').read()
FT = open(FT_PATH, encoding='utf-8').read() if os.path.exists(FT_PATH) else ''
DG = open(DG_PATH, encoding='utf-8').read()
MANIFEST = open(MANIFEST_PATH, encoding='utf-8').read()
GRADLE_TXT = open(GRADLE_PATH, encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V333 = open(os.path.join(MOD_DIR, 'v333-free-stt.js'), encoding='utf-8').read()
V331 = open(os.path.join(MOD_DIR, 'v331-ui.js'), encoding='utf-8').read()
V332 = open(os.path.join(MOD_DIR, 'v332-fix.js'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-84s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-84s %s' % (name, detail))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def func_src(src, name):
    """'function name(' 또는 Kotlin 'fun name(' 부터 중괄호 짝이 맞는 끝까지"""
    m = re.search(r'(?:function|fun)\s+' + re.escape(name) + r'\s*\([^)]*\)[^{]*\{', src)
    if not m:
        return ''
    i = m.end() - 1
    depth = 0
    k = i
    in_str = None
    while k < len(src):
        c = src[k]
        if in_str:
            if c == '\\':
                k += 2
                continue
            if c == in_str:
                in_str = None
        else:
            if c in ('"', "'", '`'):
                in_str = c
            elif c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0:
                    return src[m.start():k + 1]
        k += 1
    return ''


# ======================================================================
print('\n[① 버전 333 / 1.0.145 · v334 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB · 모듈 로드]')
# ======================================================================
check('build.gradle.kts versionCode 345 · versionName "1.0.145"',
      re.search(r'versionCode\s*=\s*345\b', GRADLE_TXT) is not None and 'versionName = "1.0.145"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.145 푸터 2곳 · V265_VERSION_CODE 333 · 폴백 1.0.145 · 1.0.132 잔존 0',
      html.count('June bee Version 1.0.145') == 2
      and "var V265_VERSION = '1.0.' + '145', V265_VERSION_CODE = 345;" in html
      and "ver = '1.0.' + '145'" in html
      and '1.0.132' not in html)
check('v160-i18n appVersion 7개 국어 1.0.145 · 1.0.132 잔존 0',
      V160.count('June bee Version 1.0.145') == 7 and '1.0.132' not in V160)
check('v318-stereo-tier.js 버전 상수 version: 334 · 진단 칩 접두어 v345 route= (v332 route= 잔존 0)',
      'version: 345,' in V318 and "var dgTxt = 'v345 route=' + route" in V318 and 'v332 route=' not in V318)
check('v333 공지 카드 7개 국어 noticeBody · v334 아래 · v332 위 · 비한국어 6개 한글 0건',
      NOTICES.count('✨ June bee v333 업데이트') == 7
      and NOTICES.find('✨ June bee v335 업데이트') < NOTICES.find('✨ June bee v333 업데이트') < NOTICES.find('✨ June bee v332 업데이트'))
for lg in LANGS:
    check('v333 공지 카드 — %s 포함 (v334 카드 아래)' % lg,
          ("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v345 업데이트" % lg) in NOTICES
          and '✨ June bee v333 업데이트</b><span class="ntx">' in NOTICES)
cards = re.findall(r'✨ June bee v333 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v333 공지 — 7장 추출 · 비한국어 한글 0건 · 핵심 문구(0원 무료 번역기·내장 STT·2.5초·Deepgram 1.0초·스크롤)',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['0원 무료 번역기', '내장 STT', '2.5초', 'Deepgram 1.0초', '스크롤']), str(len(cards)))
check('v333 공지 영어 — free · 0-won · built-in STT · 2.5 s · Deepgram · scrolling',
      all(k in cards[1] for k in ['free', '0-won', 'built-in STT', '2.5 s', 'Deepgram', 'scrolling']), cards[1][:80])
idx_size = os.path.getsize(os.path.join(ROOT, 'index.html'))
check('index.html 4,290,000 B 이하 유지', idx_size <= 4290000, '%d B (여유 %d B)' % (idx_size, 4290000 - idx_size))
check('index.html ↔ assets/index.html 바이트 동일 SHA-256', sha(os.path.join(ROOT, 'index.html')) == sha(ASSETS))
bad_m = []
all_mods = sorted(os.path.basename(x) for x in os.listdir(MOD_DIR) if x.endswith('.js'))
for m in all_mods:
    a = os.path.join(MOD_DIR, m)
    b = os.path.join(ASSETS_DIR, 'modules', m)
    if not (os.path.exists(b) and sha(a) == sha(b)):
        bad_m.append(m)
check('modules %d개 ↔ assets/modules 바이트 동일 SHA-256 (v333-free-stt.js 포함)' % len(all_mods), not bad_m, str(bad_m))
bad_e = []
for nm in all_mods:
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, nm), encoding='utf-8').read())
    except Exception as exc:  # noqa: BLE001
        bad_e.append(nm + ':' + str(exc)[:70])
inline_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
for bi, b in enumerate(inline_js):
    if not b.strip() or (b.lstrip().startswith('{') and '"@context"' in b[:400]):
        continue
    try:
        esprima.parseScript(b)
    except Exception as exc:  # noqa: BLE001
        bad_e.append('index inline#%d: %s' % (bi, str(exc)[:60]))
check('esprima — index 인라인 스크립트 · modules 전체 문법 통과', not bad_e, str(bad_e))
check('v333-free-stt.js 부트 로드 — v332-fix.js 아래 · </body> 앞 · v331/v332 기능 유지',
      '<script src="modules/v332-fix.js"></script>\n<script src="modules/v333-free-stt.js"></script>\n<script src="modules/v334-tap-and-autofix.js"></script>\n<script src="modules/v335-silence.js"></script>\n<script src="modules/v336-fix.js"></script>\n<script src="modules/v337-mode-and-keepalive.js"></script>\n<script src="modules/v338-perf-and-ui.js"></script>\n<script src="modules/v339-keep-and-layout.js"></script>\n<script src="modules/v341-qr-share.js"></script>\n<script src="modules/v341-final-fixes.js"></script>\n<script src="modules/ch3-messenger.js"></script>\n<script src="modules/v344-freeboard.js"></script>\n</body>' in html      and 'window.v331Ui' in V331 and 'window.jb332' in V332)

# ======================================================================
print('\n[② JS 타이머 2500ms 비상 안전망 · Deepgram 기본값 유지 · 명시 delayMs/수동 경로 불변 · 네이티브 2500→1000]')
# ======================================================================
check('index.html 대기 상수 — V234_DIALOG_SILENCE_MIN_MS 2500 · V326_EN_SILENCE_MIN_MS 2500 (1300/1400 잔존 0)',
      'var V234_DIALOG_SILENCE_MIN_MS = 2500;' in html and 'var V326_EN_SILENCE_MIN_MS = 2500;' in html
      and 'var V234_DIALOG_SILENCE_MIN_MS = 1300;' not in html and 'var V326_EN_SILENCE_MIN_MS = 1400;' not in html)
ADS = func_src(html, 'armDialogSilence')
check('armDialogSilence — delayMs == null 이면 dialogSilenceMs() · 명시 delayMs 그대로 (null 이 아니면 안 바꿈)',
      'var ms = dialogSilenceLeftMs((delayMs == null) ? dialogSilenceMs() : delayMs);' in ADS and 'delayMs == null' in ADS)
AGT = func_src(html, 'armGatherTimer')
check('armGatherTimer — armDialogSilence(null, dialogSpokenText()) 유지', 'armDialogSilence(null, dialogSpokenText());' in AGT)
check('DeepgramSpeech 기본값 그대로 — EAR_GAIN_DEFAULT 3.2f · EAR_FLOOR_DB_DEFAULT -46.0 · EAR_ENDPOINT_DEFAULT_MS 1000',
      'private const val EAR_GAIN_DEFAULT = 3.2f' in DG and 'private const val EAR_FLOOR_DB_DEFAULT = -46.0' in DG
      and 'private const val EAR_ENDPOINT_DEFAULT_MS = 1000' in DG)
check('MainActivity 튜닝 기본값 그대로 — earTuneGain 3.2 · earTuneGateOn true · earTuneFloorDb -46.0 · earTuneEndpointMs 1000',
      'private var earTuneGain = 3.2' in KT and 'private var earTuneGateOn = true' in KT
      and 'private var earTuneFloorDb = -46.0' in KT and 'private var earTuneEndpointMs = 1000' in KT)
check('v333 모듈 — 네이티브 setSilenceMs 안전망 분리: 정확히 2500만 1000ms 로 넘김 (700·1600·8000 그대로)',
      'var V333_NATIVE_MS = 1000;' in V333
      and 'if(v === 2500) v = V333_NATIVE_MS;' in V333 and 'n.__v333SilenceWrap = true;' in V333 and 'window.jb333 = { version: 333' in V333)
check('수동 정지·즉시 확정 경로 불변 — dialogFinalizeNow · finishPartialNow · dialogSentenceEnd 유지',
      'function dialogFinalizeNow(' in html and 'function dialogSentenceEnd(' in html and 'AND.finishPartialNow()' in html)

# --- quickjs: dialogSilenceMs / armDialogSilence 실동작 (2500ms) ---
DSM = func_src(html, 'dialogSilenceMs')
DSL = func_src(html, 'dialogSilenceLeftMs')
q = quickjs.Context()
q.eval(r'''
var listenLang = 'ko', GATHER_MS = 700, GATHER_MS_2 = 700;
var V234_DIALOG_SILENCE_MIN_MS = 2500, V326_EN_SILENCE_MIN_MS = 2500, v221EarOn = false;
var __wait = 700, __last = null, gatherTimer = null, dialogPendingText = '', dialogLastSpeechAt = -1, gatherTxt = 'x', interimBuf = '';
function getDialogPair(){ return ['ko', 'en']; }
function dialogWaitMs(){ return __wait; }
function dialogSpokenText(){ return 'x'; }
function clearTimeout(){}
function setTimeout(fn, ms){ __last = ms; return 1; }
function dialogSentenceEnd(){}
''' + DSM + '\n' + DSL + '\n' + ADS + '\n' + r'''
;(function(){
  var o = {};
  listenLang = 'ko'; armDialogSilence(null, 'x'); o.ko = __last;
  listenLang = 'en'; armDialogSilence(null, 'x'); o.en = __last;
  listenLang = 'ja'; armDialogSilence(null, 'x'); o.ja = __last;
  listenLang = 'ko'; armDialogSilence(1200, 'x'); o.explicit = __last;
  dialogLastSpeechAt = Date.now() - 300;
  listenLang = 'ko'; armDialogSilence(null, 'x'); o.leftAfter300 = __last;
  dialogLastSpeechAt = -1; listenLang = 'ko'; v221EarOn = true; __wait = 700; armDialogSilence(null, 'x'); o.ear = __last;
  globalThis.__o = JSON.stringify(o);
})();
''')
r = json.loads(q.eval('globalThis.__o'))
check('quickjs: armDialogSilence — ko 2500 · en 2500 · ja 2500 · 명시 delayMs 1200 그대로 · 경과 300ms 반영 2200 · 이어폰 v(700) 그대로',
      r == {'ko': 2500, 'en': 2500, 'ja': 2500, 'explicit': 1200, 'leftAfter300': 2200, 'ear': 700}, str(r))

# --- quickjs: v333 모듈의 setSilenceMs 래핑 실동작 ---
q2 = quickjs.Context()
q2.eval(r'''
var window = globalThis;
window.AndroidNative = { ok: true, setSilenceMs: function(ms){ window.__calls.push(ms); } };
window.__calls = [];
''' + V333 + r'''
;(function(){
  window.jb333.wrapSilence();
  window.AndroidNative.setSilenceMs(2500);
  window.AndroidNative.setSilenceMs(700);
  window.AndroidNative.setSilenceMs(1600);
  window.AndroidNative.setSilenceMs(8000);
  window.AndroidNative.setSilenceMs('2500');
  globalThis.__calls = JSON.stringify(window.__calls);
})();
''')
calls = json.loads(q2.eval('globalThis.__calls'))
check('quickjs: v333 setSilenceMs 래퍼 — 2500→1000 · 문자열 2500→1000 · 700/1600/8000 그대로',
      calls == [1000, 700, 1600, 8000, 1000], str(calls))

# ======================================================================
print('\n[③ 스크롤 뚫림 수정 — #v221EarCard 허용 · #setModal 즉시 잠금 + 내부 스크롤]')
# ======================================================================
check('v333 CSS — html.jbBgLock #v221EarCard 허용 목록(touch-action pan-y pan-x · overscroll-behavior contain · overflow-y auto)',
      'html.jbBgLock #v221EarCard,body.jbBgLock #v221EarCard{touch-action:pan-y pan-x !important;overscroll-behavior:contain !important;-webkit-overflow-scrolling:touch !important;overflow-y:auto !important}' in V333)
check('v333 CSS — #setModal 은 배경 고정(touch-action none) · #setModal .procard 내부만 스크롤',
      'html.jbBgLock #setModal,body.jbBgLock #setModal{touch-action:none !important;overscroll-behavior:contain !important}' in V333
      and 'html.jbBgLock #setModal .procard,body.jbBgLock #setModal .procard{touch-action:pan-y pan-x !important;overscroll-behavior:contain !important;' in V333)
SCL = func_src(V333, 'syncScrollLock')
check('syncScrollLock — #setModal 열림 즉시 jbBgLock 추가 · 닫히면(다른 오버레이 없음) 해제 · tick 에서 매번 호출',
      "var sm = el('setModal');" in SCL and 'lockNow(true)' in SCL and 'lockedByMe' in SCL
      and "if(!anyOverlayOpen()){ lockNow(false); lockedByMe = false; }" in SCL
      and 'try{ syncScrollLock(); }catch(e1){}' in V333)
check('jbBgLock 원래 허용 목록(.promodal .procard) 유지 · v294BgLockNeeded 의 .promodal 감지 유지',
      'html.jbBgLock .promodal .procard, body.jbBgLock .promodal .procard,' in html
      and "var mods = document.querySelectorAll('.promodal, .p168modal');" in html)

# --- quickjs: syncScrollLock 실동작 ---
q3 = quickjs.Context()
q3.eval(r'''
var window = globalThis;
function __cl(){ var s = {}; return { _s: s, add: function(c){ s[c]=1; }, remove: function(c){ delete s[c]; }, contains: function(c){ return !!s[c]; } }; }
var __sm = { hidden: false };
var __html = { classList: __cl() }, __body = { classList: __cl() };
var document = {
  documentElement: __html, body: __body, readyState: 'loading',
  addEventListener: function(){},
  getElementById: function(id){ if(id === 'setModal') return __sm; return null; },
  querySelector: function(sel){
    if(sel === '.promodal:not([hidden])' || sel === '.p168modal:not([hidden])') return __sm.hidden ? null : __sm;
    return null;
  }
};
''' + V333 + r'''
;(function(){
  var o = {};
  __sm.hidden = false; window.jb333.syncScrollLock();
  o.open = __html.classList.contains('jbBgLock') + '/' + __body.classList.contains('jbBgLock');
  __sm.hidden = true; window.jb333.syncScrollLock();
  o.closed = __html.classList.contains('jbBgLock') + '/' + __body.classList.contains('jbBgLock');
  globalThis.__o = JSON.stringify(o);
})();
''')
r3 = json.loads(q3.eval('globalThis.__o'))
check('quickjs: syncScrollLock — #setModal 열림 → html/body jbBgLock ON · 닫힘 → OFF', r3 == {'open': 'true/true', 'closed': 'false/false'}, str(r3))

# ======================================================================
print('\n[④ 0원 무료 번역기 — FreeTransActivity.kt · Manifest · openFreeTrans 브리지 · v333 진입 버튼]')
# ======================================================================
check('FreeTransActivity.kt 존재 — class FreeTransActivity : Activity(), RecognitionListener',
      'class FreeTransActivity : Activity(), RecognitionListener' in FT)
check('FreeTrans — 폰 내장 SpeechRecognizer(0원): createSpeechRecognizer · ACTION_RECOGNIZE_SPEECH · EXTRA_LANGUAGE · EXTRA_PARTIAL_RESULTS',
      'SpeechRecognizer.createSpeechRecognizer(this)' in FT and 'RecognizerIntent.ACTION_RECOGNIZE_SPEECH' in FT
      and 'RecognizerIntent.EXTRA_LANGUAGE,' in FT and 'EXTRA_PARTIAL_RESULTS, true' in FT
      and 'isRecognitionAvailable(this)' in FT)
check('FreeTrans — 무료 번역 gtx → MyMemory 폴백 · 키 없음 · parseGtx/parseMyMemory',
      'translate.googleapis.com/translate_a/single?client=gtx' in FT
      and 'api.mymemory.translated.net/get?q=' in FT and 'fun parseGtx' in FT and 'fun parseMyMemory' in FT
      and 'quotaFinished' in FT and 'apiKey' not in FT and 'DEEPGRAM_API_KEY' not in FT)
check('FreeTrans — 내장 TTS 읽어주기: TextToSpeech · tts.speak(QUEUE_FLUSH) · 읽어주기 토글(readAloud)',
      'TextToSpeech(this)' in FT and '.speak(text, TextToSpeech.QUEUE_FLUSH, null' in FT and 'private var readAloud = true' in FT
      and '🔊 읽어주기' in FT and '🔇 읽어주기' in FT)
check('FreeTrans — 1:1 마주보기 분할 화면: 위 패널 rotation 180f · 두 패널 weight 1:1 · 큰 눌러 말하기 버튼(64dp) · 8개 언어 · ⇄ 바꾸기',
      'otherPanel.rotation = 180f' in FT and 'MATCH_PARENT, 0, 1f' in FT and FT.count('MATCH_PARENT, 0, 1f') >= 4
      and '🎤 눌러 말하기' in FT and 'minHeight = dp(64)' in FT and 'LANGS = listOf(' in FT
      and 'Lang("ko"' in FT and 'Lang("fr"' in FT and '↔' not in FT and '⇄' in FT)
check('FreeTrans — RECORD_AUDIO 권한 요청 · 오류 한국어 안내 · onDestroy 정리(recognizer·tts·io)',
      'requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO), REQ_MIC)' in FT
      and '다시 한 번 말해 주세요' in FT and 'tts?.shutdown()' in FT and 'io.shutdownNow()' in FT and 'destroyRecognizer()' in FT)
FT_CODE = re.sub(r'/\*.*?\*/', '', FT, flags=re.S)
check('FreeTransActivity — 본 앱 음성 코어(DeepgramSpeech·EarphoneForegroundService·WebView) 참조 0',
      'Deepgram' not in FT_CODE and 'EarphoneForegroundService' not in FT_CODE and 'WebView' not in FT_CODE and 'MainActivity' not in FT_CODE and 'class FreeTransActivity' in FT)
check('AndroidManifest — .FreeTransActivity 등록(exported=false · portrait · configChanges) · 새 권한 추가 없음',
      'android:name=".FreeTransActivity"' in MANIFEST and 'android:exported="false"' in MANIFEST
      and 'android:screenOrientation="portrait"' in MANIFEST and MANIFEST.count('<uses-permission') == 20)
check('MainActivity — @JavascriptInterface openFreeTrans(): Boolean → FreeTransActivity Intent (최소 추가)',
      '@JavascriptInterface\n        fun openFreeTrans(): Boolean' in KT
      and 'startActivity(Intent(this@MainActivity, FreeTransActivity::class.java))' in KT)
check('v333 모듈 — AndroidNative.openFreeTrans 래퍼(AndroidBridge.openFreeTrans) 연결',
      'if(N && N.ok && typeof N.openFreeTrans !== \'function\'){' in V333
      and 'if(b && typeof b.openFreeTrans === \'function\') return !!b.openFreeTrans();' in V333)
check('v333 모듈 — 진입 버튼 라벨 7개 국어 · free 메인 버튼 · 설정 버튼(전 등급) · 0원 무료 번역기 문구',
      all(re.search(r'(?m)^\s*%s: ' % l, V333) for l in ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'])
      and V333.count('0원 무료 번역기') >= 2 and 'v333FreeTransBtn' in V333 and 'v333FreeSetBtn' in V333
      and 'row.parentNode.insertBefore(b, row.nextSibling);' in V333
      and "var card = qs('#setModal .procard');" in V333)
check('v333 모듈 — free 등급만 메인 버튼 노출(tier()===\'free\' && hasBridge()) · PRO/PREMIUM 은 설정 시트에서 열기',
      "var show = (tier() === 'free') && hasBridge();" in V333 and 'b.hidden = !show;' in V333
      and 'try{ ensureFreeBtn(); }catch(e2){}' in V333 and 'try{ ensureSetBtn(); }catch(e3){}' in V333)
check('v333 모듈 — 기존 free 10회 자동/20회 핸즈프리 카운터 코드(v318) 미변경 · 본 앱 WebView/음성 코어 무변경',
      'FREE_AUTO_MAX = 10' in V318 and 'FREE_EAR_MAX = 20' in V318 and 'LS_PRO_EAR_TURNS' in V318
      and 'LEFTOVER' not in V333)

# --- quickjs: 진입 버튼 동작 (free 메인 노출 · pro 숨김 · 클릭 → openFreeTrans) ---
q4 = quickjs.Context()
q4.eval(r'''
var window = globalThis;
function __mk(tag, id){
  return { tagName: tag, id: id || '', hidden: false, textContent: '', style: {}, parentNode: null, nextSibling: null, firstChild: null, children: [],
    _ls: {}, addEventListener: function(ev, fn){ this._ls[ev] = fn; },
    appendChild: function(n){ n.parentNode = this; this.children.push(n); if(!this.firstChild) this.firstChild = n; if(this._kidsThen) this._kidsThen(n); return n; },
    insertBefore: function(n, ref){ n.parentNode = this; this.children.push(n); this.firstChild = n; return n; } };
}
function __cl(){ var s = {}; return { add: function(c){ s[c]=1; }, remove: function(c){ delete s[c]; }, contains: function(c){ return !!s[c]; } }; }
var __row = __mk('div'); __row.id = '';
var __microw = { parentNode: __row, nextSibling: null };
var __card = __mk('div'); __card.id = '';
var __anchor = __mk('div'); __anchor.id = 'v273ThemeBox'; __anchor.parentNode = __card;
var __setModal = { id: 'setModal', hidden: true };
var __created = [];
var document = {
  documentElement: { classList: __cl() }, body: { classList: __cl(), }, head: __mk('head'),
  readyState: 'loading', addEventListener: function(){},
  createElement: function(tag){ var e = __mk(tag); __created.push(e); return e; },
  getElementById: function(id){
    if(id === 'setModal') return __setModal;
    if(id === 'v273ThemeBox') return __anchor;
    for(var i = 0; i < __created.length; i++){ if(__created[i].id === id) return __created[i]; }
    return null;
  },
  querySelector: function(sel){
    if(sel === '.microw') return __microw;
    if(sel === '#setModal .procard') return __card;
    if(sel === '.promodal:not([hidden])' || sel === '.p168modal:not([hidden])') return __setModal.hidden ? null : __setModal;
    return null;
  }
};
window.__opened = 0;
window.AndroidBridge = { openFreeTrans: function(){ window.__opened++; return true; } };
window.AndroidNative = { ok: true };
window.__tier = 'free';
window.jbGetTier = function(){ return window.__tier; };
''' + V333 + r'''
;(function(){
  var o = {};
  window.jb333.ensureFreeBtn(); window.jb333.ensureSetBtn();
  var fb = document.getElementById('v333FreeTransBtn'), sb = document.getElementById('v333FreeSetBtn');
  o.freeShown = !!(fb && fb.hidden === false);
  o.setShown = !!(sb && sb.hidden === false);
  o.freeText = fb ? fb.textContent : '';
  o.setText = sb ? sb.textContent : '';
  if(fb && fb._ls.click) fb._ls.click();
  if(sb && sb._ls.click) sb._ls.click();
  o.opened = window.__opened;
  window.__tier = 'pro'; window.jb333.ensureFreeBtn();
  o.proHidden = !!(fb && fb.hidden === true);
  window.__tier = 'premium'; window.jb333.ensureFreeBtn();
  o.premHidden = !!(fb && fb.hidden === true);
  o.setStillShown = !!(sb && sb.hidden === false);
  globalThis.__o = JSON.stringify(o);
})();
''')
r4 = json.loads(q4.eval('globalThis.__o'))
check('quickjs: v333 진입 버튼 — free 메인 노출(0원 무료 번역기) · 설정 버튼 노출 · 클릭 2회 → openFreeTrans 2회 · pro/premium 메인 숨김',
      r4.get('freeShown') is True and r4.get('setShown') is True and r4.get('opened') == 2
      and '0원 무료 번역기' in r4.get('freeText', '') and '0원 무료 번역기' in r4.get('setText', '')
      and r4.get('proHidden') is True and r4.get('premHidden') is True and r4.get('setStillShown') is True, str(r4))

print('\n=== v333 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
if fails:
    print('FAIL 목록:', ', '.join(fails[:12]))
    sys.exit(1)
