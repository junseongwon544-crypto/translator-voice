# -*- coding: utf-8 -*-
"""v335 🎙 자동모드 JS 타이머 OFF(Deepgram) · 8초 비상 안전망 · 0원 무료 STT 속도 튜닝 검사

  python3 tests/v335_js_timer_off_free_stt_speed.py [index.html 경로]

 ① 버전 335 / 1.0.144 · 진단 칩 v335 prefix · v335 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB
 ② 자동모드 JS 타이머 OFF — Deepgram 연결 중 armDialogSilence 타이머 없음
    · 오프라인/비상/웹 8000ms 안전망 · 네이티브 setSilenceMs(8000) → 1000/1400 보호
    · MainActivity srEngine(deepgram|whisper|google) 알림
 ③ FreeTransActivity(0원 무료 내장 STT) — EXTRA_PARTIAL_RESULTS true · 말 끝 대기 800L/600L
 ④ 진단 바 v344 route= · 에코 가드 창 그대로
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
ASSETS_DIR = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
ASSETS = os.path.join(ASSETS_DIR, 'index.html')
MOD_DIR = os.path.join(ROOT, 'modules')
JAVA_DIR = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
KT_PATH = os.path.join(JAVA_DIR, 'MainActivity.kt')
FT_PATH = os.path.join(JAVA_DIR, 'FreeTransActivity.kt')
DG_PATH = os.path.join(JAVA_DIR, 'DeepgramSpeech.kt')
GRADLE_PATH = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')
KT = open(KT_PATH, encoding='utf-8').read()
FT = open(FT_PATH, encoding='utf-8').read()
DG = open(DG_PATH, encoding='utf-8').read()
GRADLE_TXT = open(GRADLE_PATH, encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V333 = open(os.path.join(MOD_DIR, 'v333-free-stt.js'), encoding='utf-8').read()
V334 = open(os.path.join(MOD_DIR, 'v334-tap-and-autofix.js'), encoding='utf-8').read()
V335 = open(os.path.join(MOD_DIR, 'v335-silence.js'), encoding='utf-8').read()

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
print('\n[① 버전 335 / 1.0.144 · v335 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB · 모듈 로드]')
# ======================================================================
check('build.gradle.kts versionCode 344 · versionName "1.0.144"',
      re.search(r'versionCode\s*=\s*344\b', GRADLE_TXT) is not None and 'versionName = "1.0.144"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.144 푸터 2곳 · V265_VERSION_CODE 335 · 폴백 1.0.144 · 1.0.134 잔존 0',
      html.count('June bee Version 1.0.144') == 2
      and "var V265_VERSION = '1.0.' + '144', V265_VERSION_CODE = 344;" in html
      and "ver = '1.0.' + '144'" in html
      and '1.0.134' not in html)
check('v160-i18n appVersion 7개 국어 1.0.144 · 1.0.134 잔존 0',
      V160.count('June bee Version 1.0.144') == 7 and '1.0.134' not in V160)
check('v318-stereo-tier.js 버전 상수 version: 335 · 진단 칩 접두어 v344 route= (v334 route= 잔존 0)',
      'version: 344,' in V318 and "var dgTxt = 'v344 route=' + route" in V318 and 'v334 route=' not in V318)
check('v335 공지 카드 7개 국어 noticeBody 맨 위 · v334 위 · 비한국어 6개 한글 0건',
      NOTICES.count('✨ June bee v335 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v344 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v335 업데이트') < NOTICES.find('✨ June bee v334 업데이트'))
cards = re.findall(r'✨ June bee v335 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v335 공지 — 7장 추출 · 비한국어 한글 0건 · 핵심 문구(자동모드·JS 타이머·Deepgram·8초·0원 무료 번역기·0.8)',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['자동모드', 'JS 타이머', 'Deepgram', '8초', '0원 무료 번역기', '0.8']), str(len(cards)))
check('v335 공지 영어 — auto mode · JS timer · Deepgram · 8 s · free 0-won translator',
      all(k in cards[1] for k in ['Auto mode', 'JS timer', 'Deepgram', '8 s', 'Free 0-won translator']), cards[1][:80])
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
check('modules %d개 ↔ assets/modules 바이트 동일 SHA-256 (v335-silence.js 포함)' % len(all_mods), not bad_m, str(bad_m))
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
check('v335-silence.js 부트 로드 — v334-tap-and-autofix.js 아래 · </body> 앞',
      '<script src="modules/v334-tap-and-autofix.js"></script>\n<script src="modules/v335-silence.js"></script>\n<script src="modules/v336-fix.js"></script>\n<script src="modules/v337-mode-and-keepalive.js"></script>\n<script src="modules/v338-perf-and-ui.js"></script>\n<script src="modules/v339-keep-and-layout.js"></script>\n<script src="modules/v341-qr-share.js"></script>\n<script src="modules/v341-final-fixes.js"></script>\n<script src="modules/ch3-messenger.js"></script>\n<script src="modules/v344-freeboard.js"></script>\n</body>' in html      and 'window.v335Ms = function(){ return SAFETY_MS; };' in V335
      and 'window.v335Off = function(){ return isDeepgram(); };' in V335
      and 'window.jb335 = {' in V335 and 'version: 335,' in V335)
check('v335 모듈 — SAFETY_MS 8000 · DG_PHONE_MS 1000 · DG_EAR_MS 1400 · srEngine 훅',
      'var SAFETY_MS = 8000;' in V335 and 'var DG_PHONE_MS = 1000;' in V335 and 'var DG_EAR_MS = 1400;' in V335
      and "window.__jbOn('srEngine'" in V335 and 'if(v === SAFETY_MS) v = earbud() ? DG_EAR_MS : DG_PHONE_MS;' in V335)

# ======================================================================
print('\n[② 자동모드 JS 타이머 OFF(Deepgram) · 8000ms 비상 안전망 · setSilenceMs(8000) → 1000/1400]')
# ======================================================================
DSM = func_src(html, 'dialogSilenceMs')
check('index.html dialogSilenceMs — v336: window.v335Ms 훅이 핸즈프리(v221EarOn)보다 먼저 · 이어폰 3600 앞 (옛 2500/3600 유지)',
      "if((dialogOn||(typeof v221EarOn !== 'undefined' && v221EarOn))&&window.v335Ms)return window.v335Ms();" in DSM
      and "if(typeof v221EarOn !== 'undefined' && v221EarOn) return v;" in DSM
      and "if(dialogOn&&window.v318.earbudConnected())return 3600;" in DSM
      and DSM.find('window.v335Ms)return') < DSM.find('if(typeof v221EarOn') < DSM.find('earbudConnected')
      and 'var V234_DIALOG_SILENCE_MIN_MS = 2500;' in html and 'var V326_EN_SILENCE_MIN_MS = 2500;' in html)
ADS = func_src(html, 'armDialogSilence')
check('index.html armDialogSilence — window.v335Off() 가 true 면 gatherTimer=null 후 바로 return (타이머 없음)',
      "try{ if(window.v335Off&&window.v335Off()){gatherTimer=null;return;} }catch(e335o){}" in ADS
      and ADS.find('window.v335Off') < ADS.find('var ms = dialogSilenceLeftMs((delayMs == null) ? dialogSilenceMs() : delayMs);')
      and 'gatherTimer = setTimeout(dialogSentenceEnd, ms);' in ADS)
check('index.html v211 안전 — window.jb* 새 참조 없음 (v335Ms · v335Off 는 v 접두어)',
      'window.jb335Ms' not in html and 'window.jb335Off' not in html)

DSL = func_src(html, 'dialogSilenceLeftMs')
q = quickjs.Context()
q.eval(r'''
var listenLang = 'ko', GATHER_MS = 700, GATHER_MS_2 = 700, dialogOn = true;
var V234_DIALOG_SILENCE_MIN_MS = 2500, V326_EN_SILENCE_MIN_MS = 2500, v221EarOn = false;
var __wait = 700, __last = null, __n = 0, gatherTimer = null, dialogPendingText = '', dialogLastSpeechAt = -1, gatherTxt = 'x', interimBuf = '';
function getDialogPair(){ return ['ko', 'en']; }
function dialogWaitMs(){ return __wait; }
function dialogSpokenText(){ return 'x'; }
function clearTimeout(){}
function setTimeout(fn, ms){ __last = ms; __n++; return 1; }
function dialogSentenceEnd(){}
var window = { v318: { earbudConnected: function(){ return false; } } };
globalThis.__off = false; globalThis.__ms = 8000;
window.v335Ms = function(){ return globalThis.__ms; };
window.v335Off = function(){ return globalThis.__off; };
''' + DSM + '\n' + DSL + '\n' + ADS + r'''
;(function(){
  var o = {};
  globalThis.__off = false; globalThis.__ms = 8000;
  listenLang = 'ko'; armDialogSilence(null, 'x'); o.ko = __last; o.n1 = __n;
  listenLang = 'en'; armDialogSilence(null, 'x'); o.en = __last;
  listenLang = 'ja'; armDialogSilence(null, 'x'); o.ja = __last;
  armDialogSilence(1200, 'x'); o.explicit = __last;
  dialogLastSpeechAt = Date.now() - 300; armDialogSilence(null, 'x'); o.left = __last; dialogLastSpeechAt = -1;
  v221EarOn = true; armDialogSilence(null, 'x'); o.handfree = __last; v221EarOn = false;
  /* Deepgram 연결 — 타이머 완전 OFF */
  globalThis.__off = true; __n = 0; __last = 'none'; gatherTimer = 99; armDialogSilence(null, 'x');
  o.offN = __n; o.offLast = __last; o.offGt = gatherTimer; o.offPending = dialogPendingText;
  /* 오프라인 Whisper/비상 — 8000ms 안전망 */
  globalThis.__off = false; __n = 0; __last = null; armDialogSilence(null, 'x'); o.netN = __n; o.netMs = __last;
  /* 자동모드 꺼짐 — 옛 2500 */
  dialogOn = false; globalThis.__ms = undefined; globalThis.__off = false; armDialogSilence(null, 'x'); o.offDialog = __last;
  globalThis.__o = JSON.stringify(o);
})();
''')
r = json.loads(q.eval('globalThis.__o'))
check('quickjs: dialogSilenceMs — 자동모드 8000(ko/en/ja) · 명시 delayMs 1200 그대로 · 경과 300ms 반영 7700 · v336 핸즈프리도 8000',
      r['ko'] == 8000 and r['en'] == 8000 and r['ja'] == 8000 and r['explicit'] == 1200
      and r['left'] == 7700 and r['handfree'] == 8000, str(r))
check('quickjs: armDialogSilence — Deepgram(v335Off=true) 이면 setTimeout 0회 · gatherTimer null · 오프라인(v335Off=false) 8000ms 안전망',
      r['offN'] == 0 and r['offLast'] == 'none' and r['offGt'] is None
      and r['netN'] == 1 and r['netMs'] == 8000, str(r))
check('quickjs: 자동모드 꺼짐(dialogOn=false)이면 v335Ms 훅을 타지 않고 옛 2500 유지', r['offDialog'] == 2500, str(r))

q2 = quickjs.Context()
q2.eval(r'''
var window = globalThis;
window.AndroidNative = { ok: true, setSilenceMs: function(ms){ window.__calls.push(ms); }, isDeepgramFirst: function(){ return true; }, hasDeepgramKey: function(){ return true; } };
window.AndroidBridge = { isOnline: function(){ return window.__online; } };
window.__calls = []; window.__online = true; window.__handlers = {};
window.__jbOn = function(ev, fn){ (window.__handlers[ev] = window.__handlers[ev] || []).push(fn); };
var __ear = false; window.v318 = { earbudConnected: function(){ return __ear; } };
var document;
''' + V333 + '\n' + V334 + '\n' + V335 + r'''
;(function(){
  var o = {};
  o.ms = window.v335Ms();
  o.offOnline = window.v335Off();
  window.__online = false; o.offOffline = window.v335Off(); window.__online = true;
  function fire(ev, d){ (window.__handlers[ev] || []).forEach(function(f){ f(d); }); }
  fire('srEngine', { engine: 'whisper' }); o.engW = window.jb335.engine(); o.offW = window.v335Off();
  fire('srEngine', { engine: 'google' }); o.offG = window.v335Off();
  fire('srEngine', { engine: 'deepgram' }); o.engD = window.jb335.engine(); o.offD = window.v335Off();
  window.jb333.wrapSilence(); window.jb334.wrapSilence(); window.jb335.wrapSilence();
  window.AndroidNative.setSilenceMs(8000);
  window.AndroidNative.setSilenceMs(2500);
  window.AndroidNative.setSilenceMs(3600);
  window.AndroidNative.setSilenceMs(700);
  window.AndroidNative.setSilenceMs('8000');
  __ear = true; window.AndroidNative.setSilenceMs(8000); __ear = false;
  o.calls = window.__calls.join(',');
  globalThis.__o = JSON.stringify(o);
})();
''')
r2 = json.loads(q2.eval('globalThis.__o'))
check('quickjs: v335 — v335Ms() 8000 · 추정 Deepgram 온라인 true / 오프라인 false · srEngine whisper/google → OFF 아님 · deepgram → OFF',
      r2['ms'] == 8000 and r2['offOnline'] is True and r2['offOffline'] is False
      and r2['engW'] == 'whisper' and r2['offW'] is False and r2['offG'] is False
      and r2['engD'] == 'deepgram' and r2['offD'] is True, str(r2))
check('quickjs: setSilenceMs 체인(v333→v334→v335) — 8000·2500→1000 · 3600→1400 · 700 그대로 · 문자열 8000→1000 · 이어폰 8000→1400',
      r2['calls'] == '1000,1000,1400,700,1000,1400', r2['calls'])
check('DeepgramSpeech — endpointing 기본/최소 1000ms 그대로 · 표준 클램프 450~2000ms (8000 넘어가지 않음)',
      'private const val EAR_ENDPOINT_DEFAULT_MS = 1000' in DG
      and 'const val NORMAL_MIN_ENDPOINTING_MS = 1000L' in DG
      and 'whisperSilenceMs.toLong().coerceIn(450L, 2000L).toInt()' in KT
      and 's.silenceMs.coerceIn(NORMAL_MIN_ENDPOINTING_MS, MAX_ENDPOINTING_MS)' in DG)
check('MainActivity — srEngine 알림 3곳 (startDeepgram deepgram · startWhisper whisper · listenWithRecognizer google)',
      'emit("srEngine", "engine" to "deepgram")' in func_src(KT, 'startDeepgram')
      and 'emit("srEngine", "engine" to "whisper")' in func_src(KT, 'startWhisper')
      and 'emit("srEngine", "engine" to "google")' in func_src(KT, 'listenWithRecognizer'))

# ======================================================================
print('\n[③ FreeTransActivity(0원 무료 내장 STT) 받아쓰기 속도 튜닝 — 실시간 중간 글자 · 말 끝 대기 800/600ms]')
# ======================================================================
check('FreeTrans — EXTRA_PARTIAL_RESULTS true 유지 · COMPLETE_SILENCE 800L · POSSIBLY_COMPLETE 600L (옛 1200L 제거)',
      'RecognizerIntent.EXTRA_PARTIAL_RESULTS, true' in FT
      and 'RecognizerIntent.EXTRA_SPEECH_INPUT_COMPLETE_SILENCE_LENGTH_MILLIS, 800L' in FT
      and 'RecognizerIntent.EXTRA_SPEECH_INPUT_POSSIBLY_COMPLETE_SILENCE_LENGTH_MILLIS, 600L' in FT
      and 'SILENCE_LENGTH_MILLIS, 1200L' not in FT)
check('FreeTrans — onPartialResults 가 말하는 동안 mainOf(s).text 를 바로 갱신 · onResults → translateAndShow',
      'override fun onPartialResults(partialResults: Bundle?)' in FT
      and 'mainOf(s).text = t' in FT and 'translateAndShow(s, heard)' in FT)
check('FreeTrans — 번역·TTS 흐름 · 1:1 마주보기 분할(rotation 180f) · 0원(키 없음) 원칙 유지',
      'translate.googleapis.com/translate_a/single?client=gtx' in FT and 'api.mymemory.translated.net/get?q=' in FT
      and 'otherPanel.rotation = 180f' in FT and FT.count('MATCH_PARENT, 0, 1f') >= 4
      and 'TextToSpeech(this)' in FT and 'apiKey' not in FT and 'DEEPGRAM_API_KEY' not in FT)
FT_CODE = re.sub(r'/\*.*?\*/', '', FT, flags=re.S)
check('FreeTransActivity — 본 앱 음성 코어(DeepgramSpeech·EarphoneForegroundService·WebView) 참조 0 유지',
      'Deepgram' not in FT_CODE and 'EarphoneForegroundService' not in FT_CODE and 'WebView' not in FT_CODE
      and 'MainActivity' not in FT_CODE and 'class FreeTransActivity' in FT)

# ======================================================================
print('\n[④ 진단 바 v335 · 에코 가드 창 유지]')
# ======================================================================
DBT = func_src(V318, 'diagBuildText')
check("diagBuildText — 'v344 route=' + route · version 335 · v334 prefix 잔존 0",
      "'v344 route=' + route" in DBT and 'version: 344,' in V318 and "var dgTxt = 'v334 route='" not in V318)
check('v334 에코 가드 — ECHO_TAIL_MS 3500 · jb334Echo 유지 (3.6초 타이머 확정으로 창을 넘겼던 문제는 v335 타이머 OFF 로 확정이 1.0~1.4초 안에 온다)',
      'var ECHO_TAIL_MS = 3500;' in V334 and 'window.jb334Echo = echoDrop;' in V334
      and 'window.jb334Echo(q))){' in html)

print('\n=== v335 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
if fails:
    print('FAIL 목록:', ', '.join(fails[:12]))
    sys.exit(1)
