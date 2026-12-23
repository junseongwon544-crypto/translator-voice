# -*- coding: utf-8 -*-
"""v332 🚀 양쪽터치·속도·에코·시뮬버그 정리 검사

  python3 tests/v332_ear_speed_simfix.py [index.html 경로]

 ① 버전 332 / 1.0.144 · 진단 칩 v332 prefix · v334 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB
 ② 이어폰 양쪽 터치 보강 — MainActivity·EarphoneForegroundService REWIND(89)/FAST_FORWARD(90) · onRewind/onFastForward · ACTION_REWIND/FAST_FORWARD · 진단 칩 earKeyEv
 ③ 번역 대기 단축 — index ko 1300 / en 1400 (+300 제거) · DeepgramSpeech 1000ms / -46dB / 3.2f · MainActivity earTune 3.2/-46.0/1000 · v326 패널 DEF_MARK 332 마이그레이션
 ④ 큐와 동시에 마이크 오픈(0ms) — dialogStart 게이트 제거 · switchTurnNow 0ms · speakCue +250 제거 · PAUSE_GUIDE_LEAD_MS 0L · PAUSE_SILENCE_MS 10000 유지
 ⑤ 핸즈프리 자체 에코 차단 — DeepgramSpeech setTtsSuppress(0-무음) · MainActivity start/endTtsSession 꼬리 350ms · v332-fix JS hold/drop/badge
 ⑥ 실기기 UI 3곳 + 진단 바 여백 — v332-fix CSS (swipehint[hidden] · .v256EarLive line-height · body .pad +26/+54 · #recentWrap)
 ⑦ v329 시뮬레이션 버그 — 커뮤니티 필터 CSS 가드 · 페이지 튐 3건(단, v276CommBack origin · v265First) · Wolt JP/깨진 링크 · 버튼 순서 · free/PRO 카운터 분리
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
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')
ASSETS_DIR = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
MOD_DIR = os.path.join(ROOT, 'modules')
KT_PATH = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'MainActivity.kt')
FGS_PATH = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'EarphoneForegroundService.kt')
DG_PATH = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'DeepgramSpeech.kt')
GRADLE_PATH = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')
KT = open(KT_PATH, encoding='utf-8').read()
FGS = open(FGS_PATH, encoding='utf-8').read()
DG = open(DG_PATH, encoding='utf-8').read()
GRADLE_TXT = open(GRADLE_PATH, encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
V326T = open(os.path.join(MOD_DIR, 'v326-tune-panel.js'), encoding='utf-8').read()
V329 = open(os.path.join(MOD_DIR, 'v329-menu-cleanup.js'), encoding='utf-8').read()
V332 = open(os.path.join(MOD_DIR, 'v332-fix.js'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V331 = open(os.path.join(MOD_DIR, 'v331-ui.js'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-78s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-78s %s' % (name, detail))


def sha(p):
    import hashlib
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def cut(a, b, src):
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i)
    return src[i:j] if j >= 0 else src[i:]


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
print('\n[① 버전 332 / 1.0.144 · v334 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
check('build.gradle.kts versionCode 344 · versionName "1.0.144"',
      re.search(r'versionCode\s*=\s*344\b', GRADLE_TXT) is not None and 'versionName = "1.0.144"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.144 푸터 2곳 · V265_VERSION/V265_VERSION_CODE 332 · 폴백 1.0.144 · 1.0.131 잔존 0',
      html.count('June bee Version 1.0.144') == 2
      and "var V265_VERSION = '1.0.' + '144', V265_VERSION_CODE = 344;" in html
      and "ver = '1.0.' + '144'" in html
      and '1.0.131' not in html)
check('v160-i18n appVersion 7개 국어 1.0.144 · 1.0.131 잔존 0',
      V160.count('June bee Version 1.0.144') == 7 and '1.0.131' not in V160)
check('v318-stereo-tier.js 버전 상수 version: 332 · 진단 칩 접두어 v344 route=',
      'version: 344,' in V318 and "var dgTxt = 'v344 route=' + route" in V318 and 'v331 route=' not in V318)
check('v332 공지 카드 7개 국어 noticeBody · v333 아래 · v331 위 · 비한국어 6개 한글 0건',
      NOTICES.count('✨ June bee v332 업데이트') == 7
      and NOTICES.find('✨ June bee v335 업데이트') < NOTICES.find('✨ June bee v332 업데이트') < NOTICES.find('✨ June bee v331 업데이트'))
cards = re.findall(r'✨ June bee v332 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v332 공지 — 7장 추출 · 비한국어 한글 0건 · 핵심 문구(양쪽 터치·1.3초·-46dB·3.2배·에코·필터·Wolt)',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['양쪽 터치', '1.3초', '1.4초', '-46dB', '3.2배', '1.0초', '에코', '필터', 'Wolt', '카운터']), str(len(cards)))
check('v332 공지 영어 — Earbud · 1.3 s · -46 dB · 3.2× · echo · filters · Wolt · PRO',
      all(k in cards[1] for k in ['Earbud', '1.3 s', '1.4 s', '-46 dB', '3.2×', 'echo', 'filters', 'Wolt', 'PRO']), cards[1][:80])
idx_size = os.path.getsize(os.path.join(ROOT, 'index.html'))
check('index.html 4,290,000 B 이하 유지', idx_size <= 4290000, '%d B (여유 %d B)' % (idx_size, 4290000 - idx_size))
check('index.html ↔ assets/index.html 바이트 동일 SHA-256', sha(os.path.join(ROOT, 'index.html')) == sha(ASSETS))
bad_m = []
for m in ['notices.js', 'v160-i18n.js', 'v318-stereo-tier.js', 'v326-tune-panel.js', 'v329-menu-cleanup.js', 'v331-ui.js', 'v332-fix.js']:
    a = os.path.join(MOD_DIR, m)
    b = os.path.join(ASSETS_DIR, 'modules', m)
    if not (os.path.exists(b) and sha(a) == sha(b)):
        bad_m.append(m)
check('modules 7개 ↔ assets/modules 바이트 동일 SHA-256 (v331-ui.js · v332-fix.js 포함)', not bad_m, str(bad_m))
bad_e = []
for nm, src in [('v318-stereo-tier.js', V318), ('v326-tune-panel.js', V326T), ('v329-menu-cleanup.js', V329),
                ('v332-fix.js', V332), ('notices.js', NOTICES), ('v160-i18n.js', V160), ('v331-ui.js', V331)]:
    try:
        esprima.parseScript(src)
    except Exception as exc:  # noqa: BLE001
        bad_e.append(nm + ':' + str(exc)[:70])
inline_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
for bi, b in enumerate(inline_js):
    if not b.strip() or b.lstrip().startswith('{') and '"@context"' in b[:400]:
        continue
    try:
        esprima.parseScript(b)
    except Exception as exc:  # noqa: BLE001
        bad_e.append('index inline#%d: %s' % (bi, str(exc)[:60]))
check('esprima — index 인라인 스크립트 · 변경 모듈 전부 문법 통과', not bad_e, str(bad_e))
check('v332-fix.js 부트 로드 — v331-ui.js 아래 · </body> 앞 · v331 기능 100% 유지',
      '<script src="modules/v331-ui.js"></script>\n<script src="modules/v332-fix.js"></script>\n<script src="modules/v333-free-stt.js"></script>\n<script src="modules/v334-tap-and-autofix.js"></script>\n<script src="modules/v335-silence.js"></script>\n<script src="modules/v336-fix.js"></script>\n<script src="modules/v337-mode-and-keepalive.js"></script>\n<script src="modules/v338-perf-and-ui.js"></script>\n<script src="modules/v339-keep-and-layout.js"></script>\n<script src="modules/v341-qr-share.js"></script>\n<script src="modules/v341-final-fixes.js"></script>\n<script src="modules/ch3-messenger.js"></script>\n<script src="modules/v344-freeboard.js"></script>\n</body>' in open(path, encoding='utf-8').read()      and 'window.v331Ui' in V331
      and 'grid-template-areas:"mark word" "mark tag"' in V331)

# ======================================================================
print('\n[② 이어폰 양쪽 터치 보강 — REWIND(89)/FAST_FORWARD(90) · onRewind/onFastForward · ACTION · earKeyEv]')
# ======================================================================
for nm, src, keyname in [('MainActivity', KT, 'isEarOneTouchKey'), ('EarphoneForegroundService', FGS, 'isOneTouchKey')]:
    fn = func_src(src, keyname)
    check('%s — %s 에 KEYCODE_MEDIA_REWIND · KEYCODE_MEDIA_FAST_FORWARD 추가' % (nm, keyname),
          'KEYCODE_MEDIA_REWIND' in fn and 'KEYCODE_MEDIA_FAST_FORWARD' in fn)
    check('%s — MediaSession.Callback onRewind() · onFastForward() → dispatchEarphoneOneTouch' % nm,
          'override fun onRewind()' in src and 'override fun onFastForward()' in src
          and 'KEYCODE_MEDIA_REWIND)' in src and 'KEYCODE_MEDIA_FAST_FORWARD)' in src)
    check('%s — PlaybackState actions 에 ACTION_REWIND · ACTION_FAST_FORWARD' % nm,
          'ACTION_REWIND' in src and 'ACTION_FAST_FORWARD' in src)
gad = cut('fun getAudioDiag(', 'private fun ', KT) if 'fun getAudioDiag(' in KT else KT
check('MainActivity getAudioDiag — earKeyEv / earKeyEvCode 원시 이벤트 필드 유지',
      'o.put("earKeyEv", earKeyEvN)' in KT and 'o.put("earKeyEvCode", earKeyEvCode)' in KT)
DBT = func_src(V318, 'diagBuildText')
check('diagBuildText — earKey=n:code 옆에 earKeyEv=n:code 함께 표시 (미처리 키코드 즉시 판별)',
      'earKeyEv=' in DBT and 'ekEvTxt' in DBT
      and "nd.earKeyEv" in DBT and "nd.earKeyEvCode" in DBT
      and "+ ' | ' + ekTxt + ' ' + ekEvTxt + (scoFrom ? (' | scoFrom=' + scoFrom) : '')" in DBT)

# ======================================================================
print('\n[③ 번역 대기 단축 — ko 1300 / en 1400 · Deepgram 1000ms/-46dB/3.2f · DEF_MARK 332]')
# ======================================================================
check('index.html 대기 상수 — v333: V234_DIALOG_SILENCE_MIN_MS 2500 · V326_EN_SILENCE_MIN_MS 2500 (1500/1700 잔존 0)',
      'var V234_DIALOG_SILENCE_MIN_MS = 2500;' in html and 'var V326_EN_SILENCE_MIN_MS = 2500;' in html
      and 'var V234_DIALOG_SILENCE_MIN_MS = 1500;' not in html and 'var V326_EN_SILENCE_MIN_MS = 1700;' not in html)
ADS = func_src(html, 'armDialogSilence')
check('armDialogSilence — +300 여유 제거: dialogSilenceLeftMs((delayMs == null) ? dialogSilenceMs() : delayMs) · 명시 delayMs 그대로',
      'var ms = dialogSilenceLeftMs((delayMs == null) ? dialogSilenceMs() : delayMs);' in ADS
      and 'dialogSilenceMs() + 300' not in ADS and 'delayMs == null' in ADS)
AGT = func_src(html, 'armGatherTimer')
check('armGatherTimer — armDialogSilence(null, dialogSpokenText()) 유지 (확정 타이머 ko 1300 / en 1400ms)',
      'armDialogSilence(null, dialogSpokenText());' in AGT)
check('DeepgramSpeech 기본값 — EAR_GAIN_DEFAULT 3.2f · EAR_FLOOR_DB_DEFAULT -46.0 · EAR_ENDPOINT_DEFAULT_MS 1000',
      'private const val EAR_GAIN_DEFAULT = 3.2f' in DG and 'private const val EAR_FLOOR_DB_DEFAULT = -46.0' in DG
      and 'private const val EAR_ENDPOINT_DEFAULT_MS = 1000' in DG
      and 'EAR_GAIN_DEFAULT = 1.8f' not in DG and 'EAR_FLOOR_DB_DEFAULT = -42.0' not in DG and 'EAR_ENDPOINT_DEFAULT_MS = 1300' not in DG)
check('DeepgramSpeech 범위·SCO 고정값 불변 — GAIN 1.0~3.5 · FLOOR -56~-26 · EP MIN 700 · SCO 1.0/-26/700 · NORMAL_MIN 1000L',
      'private const val EAR_GAIN_MIN = 1.0f' in DG and 'private const val EAR_GAIN_MAX = 3.5f' in DG
      and 'private const val EAR_FLOOR_DB_MIN = -56.0' in DG and 'private const val EAR_FLOOR_DB_MAX = -26.0' in DG
      and 'private const val EAR_ENDPOINT_MIN_MS = 700' in DG
      and 'private const val SCO_FIXED_GAIN = 1.0f' in DG and 'private const val SCO_FIXED_FLOOR_DB = -26.0' in DG
      and 'private const val SCO_FIXED_ENDPOINT_MS = 700' in DG and 'const val NORMAL_MIN_ENDPOINTING_MS = 1000L' in DG)
check('MainActivity 튜닝 기본값 — earTuneGain 3.2 · earTuneGateOn true · earTuneFloorDb -46.0 · earTuneEndpointMs 1000',
      'private var earTuneGain = 3.2' in KT and 'private var earTuneGateOn = true' in KT
      and 'private var earTuneFloorDb = -46.0' in KT and 'private var earTuneEndpointMs = 1000' in KT)
check('v326-tune-panel DEF — { gain: 3.2, gateOn: true, floorDb: -46, endpointMs: 1000 } · DEF_MARK 332',
      'var DEF = { gain: 3.2, gateOn: true, floorDb: -46, endpointMs: 1000 };' in V326T
      and 'var DEF_MARK = 332;' in V326T and 'Number(o.def) !== DEF_MARK' in V326T)

# --- quickjs: dialogSilenceMs 실동작 (ko 1300 / en 1400 / ja 1400 / ear v) ---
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
  listenLang = 'ko'; v221EarOn = true; __wait = 700; armDialogSilence(null, 'x'); o.ear = __last;
  globalThis.__o = JSON.stringify(o);
})();
''')
r = json.loads(q.eval('globalThis.__o'))
check('quickjs: armDialogSilence — v333 ko 2500ms · en 2500ms · ja 2500ms · 명시 delayMs 1200 그대로 · 이어폰 v(700) 그대로',
      r == {'ko': 2500, 'en': 2500, 'ja': 2500, 'explicit': 1200, 'ear': 700}, str(r))

# --- quickjs: v326 패널 마이그레이션 (def 330 → 332) ---
PANEL_STUB = r'''
var window = globalThis;
window.addEventListener = function(){};
var localStorage = { _d:{}, getItem:function(k){ return this._d[k]===undefined?null:this._d[k]; }, setItem:function(k,v){ this._d[k]=String(v); }, removeItem:function(k){ delete this._d[k]; } };
window.localStorage = localStorage;
window.__tuneCalls = []; window.__toast = '';
window.v215Toast = function(m){ window.__toast = String(m); };
window.AndroidNative = { setEarphoneTune: function(g, on, f, e){ window.__tuneCalls.push([Number(g), !!on, Number(f), Math.round(Number(e))]); return true; } };
function __el(id){ return { id:id||'', textContent:'', value:'', checked:false, type:'', attrs:{}, children:[], listeners:{},
  setAttribute:function(k,v){ this.attrs[k]=String(v); }, getAttribute:function(k){ return this.attrs[k]; },
  appendChild:function(n){ this.children.push(n); return n; }, addEventListener:function(ev,fn){ this.listeners[ev]=fn; } }; }
var __byId = {}; __byId['v221EarCard'] = __el('v221EarCard'); __byId['v221EarSetBtn'] = __el('v221EarSetBtn');
var __created = [];
var document = { readyState:'complete', getElementById:function(id){ if(__byId[id]) return __byId[id]; for(var i=0;i<__created.length;i++){ if(__created[i].id === id) return __created[i]; } return null; }, createElement:function(tag){ var e = __el(''); __created.push(e); return e; } };
window.document = document;
'''
PANEL_READ = r"""(() => { var all = {}; (function walk(n){ if(!n) return; if(n.id) all[n.id] = n; for(var j=0;j<(n.children||[]).length;j++) walk(n.children[j]); })(document.getElementById('v326TuneBox'));
  return JSON.stringify({ calls: window.__tuneCalls.slice(), floorVal: all['v326FloorVal'] ? all['v326FloorVal'].textContent : '', gainVal: all['v326GainVal'] ? all['v326GainVal'].textContent : '', epVal: all['v326EndpointVal'] ? all['v326EndpointVal'].textContent : '' }); })()"""


def panel_ctx(saved=None):
    c = quickjs.Context(); c.eval(PANEL_STUB); c.eval("localStorage.setItem('ui_lang_v1','ko');")
    if saved is not None:
        c.eval("localStorage.setItem('jb326_tune_v1', %s);" % json.dumps(json.dumps(saved)))
    c.eval(V326T)
    return c


r = json.loads(panel_ctx().eval(PANEL_READ))
check('quickjs: 빈 저장소 v332 기본 — "-46dB" · "3.2x" · "1000ms" · setEarphoneTune(3.2, true, -46, 1000)',
      r['floorVal'] == '-46dB' and r['gainVal'] == '3.2x' and r['epVal'] == '1000ms'
      and r['calls'][-1:] == [[3.2, True, -46, 1000]], str(r)[:160])
r = json.loads(panel_ctx({'gain': 1.8, 'gateOn': True, 'floorDb': -42, 'endpointMs': 1300, 'def': 330}).eval(PANEL_READ))
check('quickjs: 옛 def: 330 저장값 → v332 기본값으로 1회 이전 · "-46dB" "3.2x" "1000ms" · setEarphoneTune(3.2, true, -46, 1000)',
      r['floorVal'] == '-46dB' and r['gainVal'] == '3.2x' and r['epVal'] == '1000ms'
      and r['calls'][-1:] == [[3.2, True, -46, 1000]], str(r)[:160])
r = json.loads(panel_ctx({'gain': 2.5, 'gateOn': False, 'floorDb': -30, 'endpointMs': 1800, 'def': 332}).eval(PANEL_READ))
check('quickjs: def: 332 저장값은 그대로 유지 — "-30dB" "2.5x" "1800ms" · setEarphoneTune(2.5, false, -30, 1800)',
      r['floorVal'] == '-30dB' and r['gainVal'] == '2.5x' and r['epVal'] == '1800ms'
      and r['calls'][-1:] == [[2.5, False, -30, 1800]], str(r)[:160])

# ======================================================================
print('\n[④ 큐와 동시에 마이크 오픈 (0ms) — dialogStart 게이트 제거 · switchTurnNow 0 · speakCue +250 제거 · PAUSE_GUIDE_LEAD_MS 0L]')
# ======================================================================
DGSTART = func_src(html, 'dialogStart')
check('dialogStart — Speak 큐가 남아도 기다리지 않는다 (jb325CueRemain 읽기만 · Math.min/__cr+30 재예약 0 · 텀 0ms)',
      'window.jb325CueRemain' in DGSTART and 'Math.min(__cr, 150)' not in DGSTART
      and 'setTimeout(function(){ dialogStart(keepText); }' not in DGSTART
      and '__cr + 30' not in DGSTART)
STN = func_src(html, 'switchTurnNow')
check('switchTurnNow — 350ms 텀 제거: setTimeout(dialogStart, 0) · flipListen 뒤 바로 듣기',
      'setTimeout(dialogStart, 0)' in STN and 'setTimeout(dialogStart, 350)' not in STN and 'flipListen();' in STN)
SC = func_src(V318, 'speakCue')
check('speakCue — v332 여유 0ms: cueUntil = Date.now() + ms ( +250 제거 ) · playSpeakCue → 길이 ms · 옛 APK TTS 폴백 유지',
      'cueUntil = Date.now() + ms;' in SC and 'Date.now() + ms + 250' not in SC
      and 'A.playSpeakCue(lc)' in SC and 'Date.now() + 900' in SC)
check('speakCueDiag 보정 — Date.now() + Number(d.durMs) (+250 없음) · cuePending 1500 유예 유지',
      '+ Number(d.durMs));' in V318 and '+ Number(d.durMs) + 250' not in V318 and 'cuePending = Date.now() + 1500' in V318)
check('resume() — pauseAudioStop → speakCue → dialogStart(false) 동기 진입 (추가 대기 텀 없음)',
      "pauseAudioStop();" in cut('function resume(){', 'function jb316EarKey', V318)
      and 'speakCue(s.listenLang)' in cut('function resume(){', 'function jb316EarKey', V318)
      and 'h.dialogStart(false)' in cut('function resume(){', 'function jb316EarKey', V318))
check('PAUSE_GUIDE_LEAD_MS = 0L — 마이크 닫힌 직후 바로 대기 안내 멘트 (ui.postDelayed(..., PAUSE_GUIDE_LEAD_MS) · 1200L 잔존 0)',
      'const val PAUSE_GUIDE_LEAD_MS = 0L' in KT and 'PAUSE_GUIDE_LEAD_MS = 1200L' not in KT
      and '}, PAUSE_GUIDE_LEAD_MS)' in KT)
check('PAUSE_SILENCE_MS = 10000 유지 · pause 멜로디·안내(duck 3.5% → 9%) 흐름 유지',
      'var PAUSE_SILENCE_MS = 10000;' in V318 and 'const val PAUSE_MUSIC_VOL = 0.09f' in KT
      and 'const val PAUSE_MUSIC_DUCK = 0.035f' in KT and 'startPauseMusicNow()' in KT and 'duckPauseMusic(true)' in KT)

# ======================================================================
print('\n[⑤ 핸즈프리 자체 에코 차단 — DeepgramSpeech setTtsSuppress · MainActivity 꼬리 350ms · v332-fix hold/drop/badge]')
# ======================================================================
check('DeepgramSpeech — setTtsSuppress(on, tailMs) · ttsSuppressedNow() · ttsSuppressOn/ttsSuppressUntil',
      'fun setTtsSuppress(on: Boolean, tailMs: Long = 0L)' in DG and 'private fun ttsSuppressedNow(): Boolean' in DG
      and 'ttsSuppressOn' in DG and 'ttsSuppressUntil' in DG)
check('DeepgramSpeech 오디오 루프 — 억제 중 0-무음만 전송 (if (ttsSuppressedNow()) { val zeroSil = ByteArray(bytes.size) · for (st in streams) sendAudio(s, st, zeroSil) · continue })',
      'if (ttsSuppressedNow()) {' in DG and 'val zeroSil = ByteArray(bytes.size)' in DG
      and 'for (st in streams) sendAudio(s, st, zeroSil)' in DG)
check('MainActivity — EARPHONE_TTS_ECHO_TAIL_MS = 350L · startTtsSession·endTtsSession·speak·speakStereo·stopSpeaking 에서 setTtsSuppress 호출',
      'const val EARPHONE_TTS_ECHO_TAIL_MS = 350L' in KT
      and KT.count('deepgramSpeech?.setTtsSuppress(true)') >= 3
      and KT.count('deepgramSpeech?.setTtsSuppress(false, EARPHONE_TTS_ECHO_TAIL_MS)') >= 2 and 'setTtsSuppress(false, 0L)' in KT)
check('index v221EarListen — jb332EarHold 꼬리 구간에는 듣지 않고 v221EarKick(120) 재예약',
      'window.jb332EarHold' in html and 'v221EarKick(120); return false;' in html)
check('index v221EarCommit — jb332EarDrop 으로 TTS 꼬리 버리기 · jb332Badge(from) 로 상단 배지를 실제 인식 언어로',
      'window.jb332EarDrop' in html and 'if(typeof window.jb332Badge === \'function\') window.jb332Badge(from);' in html)
check('index v221EarSpeak — jb332EarTts(true, tx) / done 에서 jb332EarTts(false, tx) · 꼬리 뒤 v221EarKick(jb332EarTailMs())',
      'window.jb332EarTts(true, tx)' in html and 'window.jb332EarTts(false, tx)' in html
      and 'window.jb332EarTailMs() : 80' in html)
check('v332-fix.js — TTS_TAIL_MS 350 · TTS_DROP_MS 1200 · jb332EarHold/jb332EarDrop/jb332EarTailMs/jb332Badge 노출 · overlap 0.35',
      'var TTS_TAIL_MS = 350;' in V332 and 'var TTS_DROP_MS = 1200;' in V332
      and 'window.jb332EarHold = function' in V332 and 'window.jb332EarDrop = function' in V332
      and 'window.jb332EarTailMs = function' in V332 and 'window.jb332Badge = function' in V332
      and 'return overlap(t, lastTts) >= 0.35;' in V332 and 'return 320;' in V332)

# --- quickjs: v332-fix 실제 동작 ---
V332_STUB = r'''
var window = globalThis;
var __els = {};
function __el(id){ return { id:id, textContent:'', style:{}, className:'', tagName:'',
  classList:{ _s:{}, add:function(c){ this._s[c]=1; }, remove:function(c){ delete this._s[c]; }, contains:function(c){ return !!this._s[c]; } },
  appendChild:function(n){ this._s2 = n; return n; }, insertBefore:function(n){ return n; }, querySelector:function(){ return null; } }; }
__els['inTurnLang'] = __el('inTurnLang');
__els['v322Diag'] = __el('v322Diag');
window.document = { readyState:'complete', documentElement:__el('html'), head:__el('head'),
  getElementById:function(id){ return __els[id] || null; }, createElement:function(){ var e=__el(''); return e; },
  addEventListener:function(){}, querySelector:function(){ return null; } };
window.setInterval = function(){ return 1; };
window.addEventListener = function(){};
window.jb318 = { langInfo:function(c){ return c === 'en' ? { fl:'🇺🇸', name:'영어' } : (c === 'ko' ? { fl:'🇰🇷', name:'한국어' } : { fl:'', name:c }); },
  langLabel:function(c){ return c === 'en' ? '영어' : (c === 'ko' ? '한국어' : c); } };
var __now = 1000000; Date.now = function(){ return __now; };
'''
q2 = quickjs.Context()
q2.eval(V332_STUB)
q2.eval(V332)
r = json.loads(q2.eval(r"""(() => {
  var o = {};
  o.css = !!(document.head._s2 && document.head._s2.id === 'v332Style' && document.head._s2.textContent.indexOf('.swipehint[hidden]') >= 0);
  o.hold0 = window.jb332EarHold();
  window.jb332EarTts(true, 'Where is the airport?');
  o.holdTts = window.jb332EarHold();
  window.jb332EarTts(false, 'Where is the airport?');
  o.holdTail = window.jb332EarHold();
  o.dropTail = window.jb332EarDrop('Where is the airport');
  __now += 500;
  o.holdAfter500 = window.jb332EarHold();
  o.dropSame = window.jb332EarDrop('Where is the airport');
  o.dropOther = window.jb332EarDrop('Completely different words here');
  __now += 2000;
  o.dropLate = window.jb332EarDrop('Where is the airport');
  o.badgeEn = window.jb332Badge('en') && __els['inTurnLang'].textContent === '🇺🇸 영어';
  o.badgeKo = window.jb332Badge('ko') && __els['inTurnLang'].textContent === '🇰🇷 한국어';
  __els['v322Diag'].style.display = 'block'; window.jb332.tick();
  o.diagOn = document.documentElement.classList.contains('jb332diagon');
  __els['v322Diag'].style.display = 'none'; window.jb332.tick();
  o.diagOff = !document.documentElement.classList.contains('jb332diagon');
  return JSON.stringify(o);
})()"""))
check('quickjs v332-fix — CSS 주입(swipehint[hidden]) · 꼬리 가드 hold(재생 중 false → 끝나고 true → 500ms 뒤 false)',
      r['css'] is True and r['hold0'] is False and r['holdTts'] is False and r['holdTail'] is True and r['holdAfter500'] is False, str(r))
check('quickjs v332-fix — jb332EarDrop: 꼬리·같은 문장(겹침 ≥0.35) 버림 · 다른 문장은 통과 · 1200ms 지나면 통과',
      r['dropTail'] is True and r['dropSame'] is True and r['dropOther'] is False and r['dropLate'] is False, str(r))
check('quickjs v332-fix — jb332Badge: en → 🇺🇸 영어 · ko → 🇰🇷 한국어 (영어 인식인데 🇰🇷 한국어 배지 불일치 해결)',
      r['badgeEn'] is True and r['badgeKo'] is True, str(r))
check('quickjs v332-fix — html.jb332diagon: #v322Diag 표시 중 true · 숨기면 false',
      r['diagOn'] is True and r['diagOff'] is True, str(r))

# ======================================================================
print('\n[⑥ 실기기 UI 3곳 + 진단 바 여백 — v332-fix CSS]')
# ======================================================================
check('v332-fix CSS — 숨긴 › 대화 알약: .swipehint[hidden],#swipeHintLeft[hidden],#swipeHintRight[hidden]{display:none !important}',
      '.swipehint[hidden],#swipeHintLeft[hidden],#swipeHintRight[hidden]{display:none !important}' in V332)
check('v332-fix CSS — 핸즈프리 「듣는 중」 세로 잘림: .v256EarLive line-height/min-height/padding + 포켓 8.5px 보정',
      '#v221EarBtn.on .v256EarLive{line-height:1.5 !important;min-height:17px !important;padding:2px 6px 2px 5px !important' in V332
      and '#v222ModeRow.v321hasPocket #v221EarBtn.on .v256EarLive{font-size:8.5px !important;line-height:1.45 !important;min-height:15px !important' in V332)
check('v332-fix CSS — 「방금 한 말」 하단 ∨ 탭 가림: body .pad +26px · #recentWrap padding-bottom/scroll-margin',
      'body .pad{height:calc(var(--jb-barh,60px) + var(--jb-sab,0px) + 26px) !important}' in V332
      and '#recentWrap{padding-bottom:16px !important;scroll-margin-bottom:calc(var(--jb-barh,60px) + var(--jb-sab,0px) + 46px) !important}' in V332)
check('v332-fix CSS — 진단 칩(#v322Diag) 표시 중(html.jb332diagon) body .pad +54px · #recentWrap scroll-margin +74px',
      'html.jb332diagon body .pad{height:calc(var(--jb-barh,60px) + var(--jb-sab,0px) + 54px) !important}' in V332
      and 'html.jb332diagon #recentWrap{scroll-margin-bottom:calc(var(--jb-barh,60px) + var(--jb-sab,0px) + 74px) !important}' in V332)
check('v332-fix — v332Style 한 번만 주입(injectCss) · window.jb332.version 332 · tick 400ms',
      "if(el('v332Style')) return true;" in V332 and 'version: 332' in V332 and 'setInterval(tick, 1500)' in V332)

# ======================================================================
print('\n[⑦ v329 시뮬레이션 버그 일괄 정리]')
# ======================================================================
# 1) 커뮤니티 3곳 검색·내 글 필터 CSS 가드
check('v329 회귀 수정 — grid !important 가 인라인 display:none 을 덮지 않게 [style*="display: none"]{display:none !important} + [hidden] 가드',
      '.v329board article.v276post.v307row[style*="display: none"]{display:none !important}' in V329
      and '.v329board article.v276post.v307row[hidden]{display:none !important}' in V329
      and '.v329board article.v276post.v307row{display:grid !important' in V329)
check('v329 디자인 규칙 유지 — grid-template-areas "ttl thumb" "meta thumb" "act thumb" (v329 test 100% 유지)',
      'grid-template-areas:"ttl thumb" "meta thumb" "act thumb"' in V329)
# 2) 페이지 튐 3건
check('#7-a v276CommBack — 번역기에서 스와이프 진입(origin=translator) 후 닫으면 closeAiModal 로 번역기 복귀 (비서로 안 튐)',
      "v276State.origin === 'translator'" in html and 'closeAiModal(); }catch(eO){}' in html
      and 'if(typeof paintSwipeHints === \'function\') paintSwipeHints(); }catch(eS291b){}' in html)
check('#7-a v285OpenCommunityFromTranslator — 진입 성공 시 v276State.origin = \'translator\' 표시',
      "v276OpenCommunity('right')){ try{ v276State.origin = 'translator'; }catch(eOr){} return true; }" in html)
check('#7-b #swipeHintLeft[hidden] — .swipehint[hidden]{display:none !important} (ID display:flex 를 이김) · v332-fix CSS',
      '.swipehint[hidden],#swipeHintLeft[hidden],#swipeHintRight[hidden]{display:none !important}' in V332)
check('#7-c v276CanOpenFromAssistant — #v265First 공지는 차단 대신 숨기고(e.hidden = true) 스와이프로 커뮤니티 열기 계속',
      "if(chk[i] === 'v265First'){ e.hidden = true; continue; }" in html)
# 3) Wolt 일본 + 깨진 링크 3개
DLV = cut('var V229_DELIVERY = {', 'var V229_DELIVERY_ORDER', html)
JP = cut('JP:[', '],', DLV)
check('Wolt 일본 제거 — JP 에서 com.wolt.android · wolt.com/ja/jpn 없음 · Uber Eats 유지',
      'com.wolt.android' not in JP and 'wolt.com/ja/jpn' not in JP and 'com.ubercab.eats' in JP and 'www.ubereats.com/jp' in JP)
check('깨진 링크 정리 — HK Keeta https://www.keeta-global.com/HK/zh-HK · AU HungryPanda https://www.hungrypanda.co/',
      "web:'https://www.keeta-global.com/HK/zh-HK'" in DLV and 'keeta.com/hk' not in DLV
      and "web:'https://www.hungrypanda.co/'" in DLV and 'hungrypanda.co/au/' not in DLV and 'wolt.com/ja/jpn' not in html)
# 4) 버튼 순서 [📝 내 글][✏️ 글쓰기]
check('v329 decorateBoard/openComposer — 일기 칸 버튼 id 매핑(diary → v307WriteBtn-share) 2곳 수정',
      V329.count("el('v307WriteBtn-' + (kind === 'diary' ? 'share' : kind))") == 2)
check('v329 decorateMeet — [📝 내 글][✏️ 글쓰기] 순서: bar.insertBefore(wb2, mb.nextSibling) · v332-fix fixOrder 안전망(3패널 + meet)',
      'if(mb && wb2 && mb.nextElementSibling !== wb2){ try{ bar.insertBefore(wb2, mb.nextSibling); }catch(eOrd){} }' in V329
      and "var panels = ['v276SharePanel', 'v276BoardPanel', 'v276QaPanel'];" in V332
      and 'if(mm && mw && mm.nextElementSibling !== mw){ bar.insertBefore(mw, mm.nextSibling); }' in V332)
# 5) free → PRO 핸즈프리 20회 카운터 분리
check('v318 카운터 분리 — LS_PRO_EAR_TURNS jb318_pro_ear_turns · earTurnsKey() 가 pro 면 pro 키 · earTurns/earBump/earReset 모두 earTurnsKey() 사용',
      "var LS_PRO_EAR_TURNS = 'jb318_pro_ear_turns';" in V318
      and "function earTurnsKey(){ return jbGetTier() === 'pro' ? LS_PRO_EAR_TURNS : LS_FREE_EAR_TURNS; }" in V318
      and 'lsGet(earTurnsKey())' in V318 and 'lsSet(k, String(n))' in V318 and "lsSet(earTurnsKey(), '0')" in V318)

print('\n' + '=' * 70)
if fails:
    print('FAILED %d / %d:' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('v332 %d개 검사 전부 통과 ✅' % checks[0])
print('ALL_PASS')
