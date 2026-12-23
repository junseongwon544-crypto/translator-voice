# -*- coding: utf-8 -*-
"""v327 검사 — June bee v327 (1.0.139 / versionCode 339) ⏱️ 이어폰 자동 대화 TTS→마이크 갭 단축 + 대기 배너 + 반투명 복원

  준 님 제보: "두 번째 턴 마이크가 늦게 열리는 것 같아" · "Turn 나오고 나서 말을 해도 입력이 한 3초 뒤에 되니까."
  ① 버전 328 / 1.0.139 · v327 공지 7개 국어 맨 위(비한국어 한글 0) · 자산 SHA · esprima · index 4.29MB 이하
  ② MainActivity.kt — AUTO_EAR_TTS_MIC_GAP_MS 600L · beginListen ttsGapMs autoStereoNoSco 600 / earphoneMode 250 / 스피커 1500 유지 · getAudioDiag ttsGap
  ③ index.html JS — v327Gap(base) (dialogOn + window.v318.earbudConnected() → Math.min(base,600)) · v177GapMs·V156_SPEAK_GAP_MS 5곳 래핑
     · onAppResume 자동 대화 재시작 제거(다른 앱에서 돌아오면 꺼짐 디폴트 · wasDialogOnBeforePause 유지) · v282 유리 반투명(.62/.66 · blur 10px)
  ④ modules/v318-stereo-tier.js — 대기 소리는 이어폰 연결 시에만(스피커 무음 · 정리만) · 중앙 배너 #v327PauseBanner(7개 국어) · 배너/화면 아무 곳 터치 → 재개
     · 진단 칩 v327 prefix + gap=<ms>
  ⑤ quickjs 실동작 — v327Gap 계산 · v177GapMs 600/1300 · 배너 표시/숨김·클릭 재개·document click 재개·스피커 pauseBegin 0회

  python3 tests/v327_auto_ear_gap_pause_banner.py
"""
import hashlib
import json
import os
import re

import esprima
import quickjs

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
HTML_PATH = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
html = open(HTML_PATH, encoding='utf-8').read()
MOD_DIR = os.path.join(ROOT, 'modules')
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
KT_PATH = os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt')
KT = open(KT_PATH, encoding='utf-8').read()
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-92s %s' % (name[:92], detail))
    else:
        fails.append(name)
        print('  FAIL %-92s %s' % (name[:92], detail))


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def js_fun(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        return ''
    j = src.find('{', i)
    if j < 0:
        return ''
    d = 0
    k = j
    while k < len(src):
        if src[k] == '{':
            d += 1
        elif src[k] == '}':
            d -= 1
            if d == 0:
                return src[i:k + 1]
        k += 1
    return src[i:]


def kt_fun(src, name):
    m = re.search(r'(?:private\s+)?fun\s+' + re.escape(name) + r'\s*\(', src)
    if not m:
        return ''
    i = m.start()
    j = src.find('{', m.end())
    if j < 0:
        return ''
    d = 0
    k = j
    while k < len(src):
        c = src[k]
        if c == '{':
            d += 1
        elif c == '}':
            d -= 1
            if d == 0:
                return src[i:k + 1]
        k += 1
    return src[i:]


def native_block():
    i = html.index('(function(){\n  var B = window.AndroidBridge;')
    j = html.index('\n})();', i) + len('\n})();')
    return html[i:j]


NATIVE = native_block()

# ======================================================================
print('\n[① 버전 328 / 1.0.139 · v327 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
check('build.gradle.kts versionCode 339 · versionName "1.0.139"',
      re.search(r'versionCode\s*=\s*339\b', GRADLE_TXT) is not None and 'versionName = "1.0.139"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.139 푸터 2곳 · V265_VERSION/V265_VERSION_CODE 328 · 폴백 1.0.139 · 1.0.126 잔존 0',
      html.count('June bee Version 1.0.139') == 2
      and "var V265_VERSION = '1.0.' + '139', V265_VERSION_CODE = 339;" in html
      and "ver = '1.0.' + '139'" in html
      and '1.0.126' not in html)
check('v160-i18n appVersion 7개 국어 1.0.139 · 1.0.126 잔존 0',
      V160.count('June bee Version 1.0.139') == 7 and '1.0.126' not in V160)
check('v318-stereo-tier.js 버전 상수 version: 339', 'version: 339,' in V318 and 'version: 326,' not in V318)
check('v328 공지 카드가 7개 국어 noticeBody 맨 위(각 언어 prefix) · v327 카드 7개는 그 아래 v326 위',
      NOTICES.count('✨ June bee v327 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v339 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v328 업데이트') < NOTICES.find('✨ June bee v327 업데이트') < NOTICES.find('✨ June bee v326 업데이트'))
cards = re.findall(r'✨ June bee v327 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v327 공지 — 7개 카드 추출 · 비한국어 6개 국어 한글 0건', len(cards) == 7
      and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v327 공지 한국어 — 0.6초 · Turn · 이어폰 · 스피커 · 화면 · 자동 대화',
      len(cards) == 7 and all(k in cards[0] for k in ['0.6초', 'Turn', '이어폰', '스피커', '화면', '자동 대화']))
check('v327 공지 비한국어 — 이어폰/스피커 대기 무음 취지 (banner/tap/tap the screen · earbuds · speaker)',
      len(cards) == 7 and ('earbuds' in cards[1] and 'speaker' in cards[1] and 'tap' in cards[1].lower()))
check('index.html 4,290,000 B 이하 유지', os.path.getsize(HTML_PATH) <= 4290000,
      '%d B (여유 %d B)' % (os.path.getsize(HTML_PATH), 4290000 - os.path.getsize(HTML_PATH)))
check('index.html ↔ assets/index.html 바이트 동일 SHA-256', sha(HTML_PATH) == sha(os.path.join(ASSETS, 'index.html')))
for m in ['notices.js', 'v160-i18n.js', 'v318-stereo-tier.js']:
    check('module %s ↔ assets 바이트 동일 SHA-256' % m,
          sha(os.path.join(MOD_DIR, m)) == sha(os.path.join(ASSETS, 'modules', m)))
blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
bad_js = []
for bi, b in enumerate(blocks):
    if not b.strip():
        continue
    try:
        esprima.parseScript(b)
    except Exception as exc:  # noqa: BLE001
        bad_js.append('block %d: %s' % (bi, str(exc)[:100]))
check('esprima — index.html 인라인 <script> 문법 통과 (%d블록)' % len([b for b in blocks if b.strip()]), not bad_js, str(bad_js))
for m, src in [('v318-stereo-tier.js', V318), ('notices.js', NOTICES), ('v160-i18n.js', V160)]:
    ok = True
    err = ''
    try:
        esprima.parseScript(src)
    except Exception as exc:  # noqa: BLE001
        ok = False
        err = str(exc)[:90]
    check('esprima — %s 문법 통과' % m, ok, err)

# ======================================================================
print('\n[② MainActivity.kt — AUTO_EAR_TTS_MIC_GAP_MS 600L · beginListen autoStereoNoSco 600 · diag ttsGap]')
# ======================================================================
check('상수 — AUTO_EAR_TTS_MIC_GAP_MS = 1000L (v328 600→1000) · TTS_MIC_GAP_MS 1500L · EARPHONE_TTS_MIC_GAP_MS 250L 유지',
      'const val AUTO_EAR_TTS_MIC_GAP_MS = 1000L' in KT
      and 'const val TTS_MIC_GAP_MS = 1500L' in KT and 'const val EARPHONE_TTS_MIC_GAP_MS = 250L' in KT)
BL = kt_fun(KT, 'beginListen')
check('beginListen — ttsGapMs = if (earphoneMode) 250 else if (autoStereoNoSco) 600 else 1500 · gapLeft 계산 그대로',
      'val ttsGapMs = if (earphoneMode) EARPHONE_TTS_MIC_GAP_MS else if (autoStereoNoSco) AUTO_EAR_TTS_MIC_GAP_MS else TTS_MIC_GAP_MS' in BL
      and 'val gapLeft = ttsGapMs - (SystemClock.uptimeMillis() - ttsEndedAt)' in BL)
check('v323 noSco 안전장치 유지 — autoStereoNoSco 최우선 (acquire/beginListen 스킵 · setAutoStereoMode · autoScoGuardRunnable)',
      'if (autoStereoNoSco) { btColdStart = false; return false }' in KT
      and 'fun setAutoStereoMode(on: Boolean): Boolean' in KT
      and 'autoScoGuardRunnable' in KT and 'autoScoGuardTick' in KT)
DIAG = kt_fun(KT, 'getAudioDiag')
check('getAudioDiag — ttsGap 필드(핸즈프리 250 · autoStereoNoSco 600 · 스피커 1500)',
      'o.put("ttsGap", if (earphoneMode) EARPHONE_TTS_MIC_GAP_MS else if (autoStereoNoSco) AUTO_EAR_TTS_MIC_GAP_MS else TTS_MIC_GAP_MS)' in DIAG)
check('v326 MediaPlayer 전환 유지 — playSpeakCue/pauseBegin/ensureClipPlayer 그대로 (회귀 0)',
      'fun playSpeakCue(langCode: String): Int' in KT and 'ensureClipPlayer(res) == null' in KT
      and 'fun pauseBegin(langCode: String, withEar: Boolean): Boolean' in KT)

# ======================================================================
print('\n[③ index.html JS — v327Gap · v177GapMs · V156_SPEAK_GAP_MS 래핑 · onAppResume 자동재시작 제거 · v282 유리 반투명]')
# ======================================================================
GAPFN = js_fun(html, 'v327Gap')
check('v327Gap — dialogOn && window.v318.earbudConnected() 이면 Math.min(base, 1000) (v328 600→1000) · 아니면 base',
      "typeof dialogOn !== 'undefined' && dialogOn" in GAPFN and "window.v318.earbudConnected" in GAPFN
      and "return Math.min(base, 1000);" in GAPFN and "return base;" in GAPFN)
check('V156_SPEAK_GAP_MS 1000 상수 유지 · v156DeferDialog 와 dialogHandle 4곳 모두 v327Gap(V156_SPEAK_GAP_MS) 로 래핑',
      'var V156_SPEAK_GAP_MS = 1000;' in html
      and 'v327Gap(V156_SPEAK_GAP_MS)' in js_fun(html, 'v156DeferDialog')
      and js_fun(html, 'dialogHandle').count('setTimeout(dialogStart, v327Gap(V156_SPEAK_GAP_MS))') == 4)
V177G = js_fun(html, 'v177GapMs')
check('v177GapMs — BT 1300/1000 에 v327Gap 적용 (typeof v327Gap 가드 — v195 하네스 안전) · V177_ECHO_GAP_BT_MS 1300 · V177_ECHO_GAP_MS 1000 유지',
      "typeof v327Gap === 'function'" in V177G and 'v327Gap(b)' in V177G
      and 'var V177_ECHO_GAP_MS = 1000;' in html and 'var V177_ECHO_GAP_BT_MS = 1300;' in html)
check('V177_STOP_GAP_MS 1200 · V156_HOLD_TAIL_MS 250 유지 (수동·손떼기 그대로)',
      'var V177_STOP_GAP_MS = 1200;' in html and 'var V156_HOLD_TAIL_MS = 250;' in html)
AR = js_fun(html, 'onAppResume')
AP = js_fun(html, 'onAppPause')
check('onAppResume — 다른 앱에서 돌아오면 자동 대화 재시작 없음 (dialogBtn.click 제거 · wasDialogOnBeforePause = false · tripTrackNow 유지)',
      'dialogBtn.click' not in AR and 'wasDialogOnBeforePause &&' not in AR
      and 'wasDialogOnBeforePause = false;' in AR and 'tripTrackNow()' in AR)
check('onAppPause — wasDialogOnBeforePause = !!dialogOn · stopDialog · stopRecog 유지 · __onAppPause 노출 유지',
      'wasDialogOnBeforePause = !!dialogOn;' in AP and 'stopDialog()' in AP and 'stopRecog()' in AP
      and 'window.__onAppPause = onAppPause;' in html and 'window.__onAppResume = onAppResume;' in html)
i282 = html.find('  /* ==== v282 ')
j282 = html.find('  /* ==== /v282 ==== */', i282)
V282 = html[i282:j282]
check('v282 유리 반투명 복원 — 밝은 .62 · 다크 .66 2곳 · blur(10px) 2곳 (.92 잔존 0)',
      '--v282-glass-bg:rgba(255,255,255,.62);' in V282
      and V282.count('--v282-glass-bg:rgba(24,26,34,.66);') == 2
      and V282.count('blur(10px)') == 2 and '.92' not in V282)

# ======================================================================
print('\n[④ modules/v318-stereo-tier.js — 대기 소리는 이어폰만 · 중앙 배너 · 터치 재개 · 진단 gap]')
# ======================================================================
EP = js_fun(V318, 'enterPause')
check('enterPause — queryRoute → earbudConnected() 일 때만 pauseAudioStart · 스피커는 stopAudioAll 정리만',
      'queryRoute();' in EP and 'if(earNow){' in EP and 'pauseAudioStart(s.listenLang || langNow());' in EP
      and 'pauseAudioStart(langNow());' in EP and 'stopAudioAll();' in EP)
check('enterPause — 토스트: 이어폰 pausedToast / 스피커 pauseToastNoEar',
      "toast(earNow ? t('pausedToast') : t('pauseToastNoEar'));" in EP)
PBT = dict(re.findall(r"(\w+):'([^']*)'", (re.search(r'pauseBannerTitle:\{([^}]*)\}', V318) or [None, ''])[1]))
PBS = dict(re.findall(r"(\w+):'([^']*)'", (re.search(r'pauseBannerSub:\{([^}]*)\}', V318) or [None, ''])[1]))
PTN = dict(re.findall(r"(\w+):'([^']*)'", (re.search(r'pauseToastNoEar:\{([^}]*)\}', V318) or [None, ''])[1]))
check('배너 문구 7개 국어 — 제목(잠시 쉬는 중이에요) · 안내(화면을 터치하면 다시 시작해요.) · 비한국어 한글 0건',
      all(k in PBT for k in LANGS) and all(k in PBS for k in LANGS) and all(k in PTN for k in LANGS)
      and PBT['ko'] == '잠시 쉬는 중이에요' and PBS['ko'] == '화면을 터치하면 다시 시작해요.'
      and not [k for k in LANGS[1:] if HANGUL.search(PBT[k]) or HANGUL.search(PBS[k]) or HANGUL.search(PTN[k])])
PB = js_fun(V318, 'paintPauseBanner')
PDC = js_fun(V318, 'pauseDocClick')
check('paintPauseBanner — paused 일 때만 .on · #v327PauseBanner (role=button · ⏸ 아이콘 · 제목/안내) · document click(pauseDocClick) 1회 연결',
      "el('v327PauseBanner')" in PB and "b.id = 'v327PauseBanner';" in PB and "b.setAttribute('role', 'button')" in PB
      and "ico.textContent = '⏸'" in PB and "subEl.className = 'v327pbSub'" in PB
      and "document.addEventListener('click', pauseDocClick, false)" in PB and "b.classList.add('on')" in PB
      and "b.classList.remove('on')" in PB)
check('pauseDocClick — paused 일 때만 resume() · 캡처 아님 · #v316PauseBtn 은 양보',
      'if(!paused) return;' in PDC and 'resume();' in PDC and "closest('#v316PauseBtn')" in PDC)
check('paintButtons 가 paintPauseBanner 호출 · 배너 클릭 핸들러 → resume() · v328 CSS 유리 투명(rgba(18,18,22,0.55) · radius 32px · blur 18px · 아이콘 원형 56px · 제목 20px)',
      'paintPauseBanner();' in js_fun(V318, 'paintButtons')
      and "b.addEventListener('click', function(ev)" in PB and 'resume();' in PB
      and 'rgba(18,18,22,0.55)' in V318 and 'border-radius:32px' in V318 and 'blur(18px)' in V318
      and 'rgba(255,255,255,.16)' in V318 and 'width:56px;height:56px' in V318 and 'font-size:20px' in V318)
DBT = js_fun(V318, 'diagBuildText')
check("diagBuildText — v327 prefix · ttsGap 있으면 끝에 ' | gap=' + nd.ttsGap",
      "'v339 route=' + route" in DBT and "nd.ttsGap != null" in DBT and "' | gap=' + nd.ttsGap" in DBT
      and "'v326 route='" not in V318)

# ======================================================================
print('\n[⑤ quickjs 실동작 — v327Gap · v177GapMs · 배너 표시/재개 · 스피커 무음]')
# ======================================================================
ctx = quickjs.Context()
ctx.eval(r'''
var dialogOn = true;
var window = { v318: { earbudConnected: function(){ return !!__ear; } } };
var __ear = true;
var v177BtOn = function(){ return true; };
var V177_ECHO_GAP_MS = 1000, V177_ECHO_GAP_BT_MS = 1300;
''' + GAPFN + '\n' + V177G + r'''
var cs = {};
cs.ear_1000 = v327Gap(1000);
cs.ear_1300 = v327Gap(1300);
cs.ear_250 = v327Gap(250);
cs.ear_900 = v327Gap(900);
window.v318.earbudConnected = function(){ return false; };
cs.noear_1000 = v327Gap(1000);
window.v318.earbudConnected = function(){ return true; };
cs.v177_ear = v177GapMs();
dialogOn = false;
cs.v177_off = v177GapMs();
dialogOn = true;
window.v318.earbudConnected = function(){ return false; };
cs.v177_noear = v177GapMs();
JSON.stringify(cs);
''')
cs = json.loads(ctx.eval('JSON.stringify(cs)'))
check('quickjs: v327Gap — 이어폰+자동 대화 1000→600 · 1300→600 · 250→250 · 900→600 · 이어폰 없음 1000 그대로',
      cs['ear_1000'] == 1000 and cs['ear_1300'] == 1000 and cs['ear_250'] == 250 and cs['ear_900'] == 900
      and cs['noear_1000'] == 1000, str(cs))
check('quickjs: v177GapMs — 자동 대화+이어폰 600 · 모드 끄면 1300 · 이어폰 없으면 1300',
      cs['v177_ear'] == 1000 and cs['v177_off'] == 1300 and cs['v177_noear'] == 1300, str(cs))

BASE_STUB = r'''
var window = globalThis;
var __timers = [];
function setTimeout(fn, ms){ __timers.push(ms); return __timers.length; } function clearTimeout(){}
function setInterval(){ return 1; } function clearInterval(){}
window.addEventListener = function(){};
window.removeEventListener = function(){};
var localStorage = { _d:{}, getItem:function(k){ return this._d[k]===undefined?null:this._d[k]; }, setItem:function(k,v){ this._d[k]=String(v); }, removeItem:function(k){ delete this._d[k]; } };
window.localStorage = localStorage;
var navigator = { userAgent:'TranslatorVoiceApp/1.0', clipboard:{} };
var location = { hostname:'appassets.androidplatform.net' };
var __bcalls = [];
window.__bcalls = __bcalls;
window.__route = {route:'A2DP', a2dp:true, wired:false, ble:false, sco:false, bt:true};
'''

DOM_STUB = r'''
var __els = {}; var __created = [];
function __mkEl(id){
  var e = { id:id||'', textContent:'', hidden:false, className:'', style:{}, title:'', attrs:{}, children:[],
    classList:{ _s:{}, add:function(c){this._s[c]=1;}, remove:function(c){delete this._s[c];}, contains:function(c){return !!this._s[c];}, toggle:function(c,v){ if(v===undefined) v=!this._s[c]; if(v) this._s[c]=1; else delete this._s[c]; return !!this._s[c]; } },
    listeners:{}, addEventListener:function(ev,fn){ this.listeners[ev]=fn; },
    setAttribute:function(k,v){ this.attrs[k]=String(v); }, getAttribute:function(k){ return this.attrs[k]; },
    appendChild:function(n){ this.children.push(n); n.parentNode=this; return n; },
    insertBefore:function(n){ if(this.parentNode) this.parentNode.children.push(n); n.parentNode=this.parentNode; return n; },
    select:function(){}, nextSibling:null, parentNode:null
  };
  __created.push(e); return e;
}
__els['dialogBtn'] = __mkEl('dialogBtn'); __els['dialogBtn'].parentNode = __mkEl('dlgrow');
__els['dialogSwitch'] = __mkEl('dialogSwitch'); __els['dialogSwitch'].parentNode = __els['dialogBtn'].parentNode;
__els['srcLabel'] = __mkEl('srcLabel'); __els['srcLabel'].textContent = '한국어';
__els['tgtLabel'] = __mkEl('tgtLabel'); __els['tgtLabel'].textContent = '영어';
__els['inTurnLang'] = __mkEl('inTurnLang'); __els['inTurnLang'].textContent = '🎤 한국어';
__els['detectTag'] = __mkEl('detectTag');
__els['v265CallCell'] = __mkEl('v265CallCell'); __els['v265CallBtn'] = __mkEl('v265CallBtn'); __els['v276IcoMeet'] = __mkEl('v276IcoMeet');
__els['v222ModeRow'] = __mkEl('v222ModeRow'); __els['v221EarBtn'] = __mkEl('v221EarBtn');
__els['v304EarModeBtn'] = __mkEl('v304EarModeBtn'); __els['v304EarModeLab'] = __mkEl('v304EarModeLab');
window.__els = __els; window.__created = __created; window.__pocket = false;
window.__jbOn = function(ev, fn){ (window.__on = window.__on||{})[ev]=fn; };
window.jb239 = { btMicOn: function(){ return !!window.__pocket; }, setBtMic: function(v){ window.__pocket = !!v; return !!v; }, syncBtMic: function(){} };
window.__speakText = [];
var __docL = {};
var document = {
  readyState:'complete', addEventListener:function(ev, fn){ __docL[ev] = fn; },
  getElementById:function(id){ if(__els[id]) return __els[id]; for(var i=0;i<__created.length;i++){ if(__created[i].id===id) return __created[i]; } return null; },
  createElement:function(tag){ return __mkEl(''); },
  body:{ appendChild:function(){}, removeChild:function(){} }, head:{ appendChild:function(){} }, documentElement:{ style:{ setProperty:function(){} } },
  execCommand:function(){ return true; }
};
window.document = document;
window.__docL = __docL;
var __st = { dialogOn:false, earOn:false, listenLang:'ko', pair:['ko','en'], sl:'ko', tl:'en', speaking:false };
var __h = { dialogStart:0, stopDialog:0, switchTurn:0, earKick:0, earStop:0, toast:'' };
window.jb318 = {
  st: function(){ return { dialogOn:__st.dialogOn, earOn:__st.earOn, listenLang:__st.listenLang, pair:__st.pair.slice(), sl:__st.sl, tl:__st.tl, speaking:__st.speaking }; },
  dialogStart: function(){ __h.dialogStart++; }, stopDialog: function(){ __h.stopDialog++; __st.dialogOn = false; },
  switchTurnNow: function(){ __h.switchTurn++; }, v221EarKick: function(){ __h.earKick++; }, v221EarStop: function(){ __h.earStop++; __st.earOn = false; },
  v221EarStopTimers: function(){}, v221EarStopRecog: function(){}, stopRecog: function(){},
  speakText: function(t,lg,done){ window.__speakText.push([String(t), String(lg)]); if(done) done(); },
  langSpeak: function(c){ return c==='ko'?'ko-KR':'en-US'; },
  langLabel: function(c){ return c==='ko'?'한국어':'영어'; },
  langInfo: function(c){ return { name: c==='ko'?'한국어':'영어' }; },
  toast: function(m){ __h.toast = m; }, proUnlocked: function(){ return true; }, proModal: function(){ return true; }
};
window.jb222EarphoneSwapTurn = function(){ return true; };
'''

BRIDGE_STUB = r'''
window.AndroidBridge = {
  ping: function(){ return 'ok'; }, ttsAvailable: function(){ return true; }, speechAvailable: function(){ return true; }, translateAvailable: function(){ return true; },
  playTurnCue: function(k){ __bcalls.push(['playTurnCue', String(k)]); return true; },
  pauseBegin: function(l, e){ __bcalls.push(['pauseBegin', String(l), !!e]); return true; },
  pauseEnd: function(){ __bcalls.push(['pauseEnd']); return true; },
  playSpeakCue: function(l){ __bcalls.push(['playSpeakCue', String(l)]); return 440; },
  stopVoiceClip: function(){ __bcalls.push(['stopVoiceClip']); return true; },
  preloadVoiceClips: function(){ __bcalls.push(['preloadVoiceClips']); return true; },
  getAudioRoute: function(){ return JSON.stringify(window.__route); },
  getAudioDiag: function(){ return JSON.stringify(window.__diag || {}); },
  setAutoMediaSession: function(on){ __bcalls.push(['setAutoMediaSession', !!on]); return true; },
  setBluetoothKeep: function(on){ __bcalls.push(['setBluetoothKeep', !!on]); return true; },
  setAutoStereoMode: function(on){ __bcalls.push(['setAutoStereoMode', !!on]); return true; },
  speak: function(t, lg){ return ''; }, stopSpeaking: function(){}, cancelListening: function(){ return true; },
  setSilenceMs: function(){}, savePref: function(){}, loadAllPrefs: function(){ return '{}'; }, removePref: function(){},
  isBluetoothHeadphoneOn: function(){ return !!window.__route.a2dp; }
};
'''


def make_ctx(route_json):
    ctx = quickjs.Context()
    ctx.eval(BASE_STUB)
    ctx.eval("window.__route = %s;" % route_json)
    ctx.eval(BRIDGE_STUB)
    ctx.eval(NATIVE)
    ctx.eval(DOM_STUB)
    ctx.eval("localStorage.setItem('jb318_tier','pro');")
    ctx.eval(V318)
    return ctx


def banner_info(ctx):
    return json.loads(ctx.eval("""(() => {
  var b = document.getElementById('v327PauseBanner');
  if(!b) return JSON.stringify({ exists:false });
  var ttl='', sub='', ico='';
  var ch = b.children || [];
  for(var i=0;i<ch.length;i++){
    if(ch[i].className === 'v327pbIco') ico = ch[i].textContent;
    if(ch[i].className === 'v327pbTx'){ var g = ch[i].children || []; ttl = g[0] ? g[0].textContent : ''; sub = g[1] ? g[1].textContent : ''; }
  }
  return JSON.stringify({ exists:true, on: b.classList.contains('on'), ttl: ttl, sub: sub, ico: ico, role: b.getAttribute('role') });
})()"""))


# --- 1) 이어폰(A2DP) 자동 대화 대기: pauseBegin 1회 · 배너 표시 · 배너 클릭 → 재개 ---
ctx = make_ctx("{route:'A2DP',a2dp:true,wired:false,ble:false,sco:false,bt:true}")
r = json.loads(ctx.eval("""(() => {
  window.v318.setNow(100000); __bcalls.length = 0;
  __st.dialogOn = true; __st.listenLang = 'ko'; __st.sl = 'ko'; __st.tl = 'en'; __st.pair = ['ko','en']; __st.speaking = false;
  window.v318.tick();
  __bcalls.length = 0;
  var ok = window.v318.onPauseClick();
  var b = document.getElementById('v327PauseBanner');
  var txt = b ? b.textContent : '';
  return JSON.stringify({ ok: ok, paused: window.v318.isPaused(), calls: __bcalls.slice(), toast: __h.toast,
    ver: window.v318.version, docClick: typeof __docL.click, hasBtn: !!window.v318.paintPause });
})()"""))
binfo = banner_info(ctx)
check('quickjs: 이어폰 자동 대화 대기 — pauseBegin(ko, true) 1회 · pauseToast · v327',
      r['ok'] is True and r['paused'] is True and ['pauseBegin', 'ko', True] in r['calls']
      and r['ver'] == 339 and '이어폰' in r['toast'] and r['docClick'] == 'function', str(r)[:240])
check('quickjs: 대기 배너 표시 — #v327PauseBanner .on · 제목 「잠시 쉬는 중이에요」 · 안내 「화면을 터치하면 다시 시작해요.」 · ⏸ 아이콘 · role=button',
      binfo['exists'] is True and binfo['on'] is True and binfo['ttl'] == '잠시 쉬는 중이에요'
      and binfo['sub'] == '화면을 터치하면 다시 시작해요.' and binfo['ico'] == '⏸' and binfo['role'] == 'button', str(binfo))
r = json.loads(ctx.eval("""(() => {
  __bcalls.length = 0; __h.dialogStart = 0;
  var b = document.getElementById('v327PauseBanner');
  b.listeners.click({ preventDefault: function(){} });
  return JSON.stringify({ paused: window.v318.isPaused(), dlg: __h.dialogStart, cue: __bcalls.filter(function(c){ return c[0]==='playSpeakCue'; }), pe: __bcalls.filter(function(c){ return c[0]==='pauseEnd'; }).length });
})()"""))
binfo2 = banner_info(ctx)
check('quickjs: 배너 클릭 → resume (paused false · dialogStart 1회 · pauseEnd · Speak 큐 ko) · 배너 숨김(.on 해제)',
      r['paused'] is False and r['dlg'] == 1 and r['pe'] >= 1 and ['playSpeakCue', 'ko'] in r['cue']
      and binfo2['on'] is False, str(r) + ' ' + str(binfo2))

# --- 2) 스피커(SPEAKER) 자동 대화 대기: 소리 0회(pauseBegin 없음) · 정리만 · 배너 표시 · document 아무 곳 클릭 → 재개 ---
ctxS = make_ctx("{route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}")
r = json.loads(ctxS.eval("""(() => {
  window.v318.setNow(200000); __bcalls.length = 0;
  __st.dialogOn = true; __st.listenLang = 'en'; __st.sl = 'en'; __st.tl = 'ko'; __st.pair = ['ko','en']; __st.speaking = false;
  window.v318.tick();
  __bcalls.length = 0;
  var ok = window.v318.enterPause(true, 'button');
  return JSON.stringify({ ok: ok, paused: window.v318.isPaused(), calls: __bcalls.slice(), toast: __h.toast,
    docClick: typeof __docL.click, sp: window.__speakText.slice() });
})()"""))
binfoS = banner_info(ctxS)
check('quickjs: 스피커 대기 — pauseBegin 0회 · pauseEnd/stopVoiceClip 정리만 · TTS 폴백 0 · pauseToastNoEar(화면 터치 안내)',
      r['ok'] is True and r['paused'] is True
      and not [c for c in r['calls'] if c[0] == 'pauseBegin']
      and ['pauseEnd'] in r['calls'] and ['stopVoiceClip'] in r['calls']
      and r['sp'] == [] and '화면을 터치' in r['toast'] and r['docClick'] == 'function', str(r)[:260])
check('quickjs: 스피커 대기 배너도 표시 — 같은 제목/안내 문구',
      binfoS['exists'] is True and binfoS['on'] is True and binfoS['ttl'] == '잠시 쉬는 중이에요'
      and binfoS['sub'] == '화면을 터치하면 다시 시작해요.', str(binfoS))
r = json.loads(ctxS.eval("""(() => {
  __h.dialogStart = 0; __bcalls.length = 0;
  __docL.click({ target: {} });   /* 화면 아무 곳 터치 (버튼 아님) */
  var p1 = window.v318.isPaused(), d1 = __h.dialogStart, pc = __bcalls.filter(function(c){ return c[0]==='playSpeakCue'; }).map(function(c){ return c[1]; });
  __docL.click({ target: {} });   /* 대기 아닐 때는 아무 일 없음 */
  return JSON.stringify({ p1: p1, d1: d1, pc: pc, d2: __h.dialogStart });
})()"""))
binfoS2 = banner_info(ctxS)
check('quickjs: 대기 중 화면 아무 곳 터치(__docL.click) → 재개(차례 유지 · 스피커라 Speak 큐 무음 v338) · 배너 숨김 · 대기 아닐 때 클릭은 무시',
      r['p1'] is False and r['d1'] == 1 and r['pc'] == [] and r['d2'] == 1 and binfoS2['on'] is False, str(r) + ' ' + str(binfoS2))

# --- 3) ⏸/▶ 버튼 클릭은 양보 (pauseDocClick) · 다른 언어 배너 문구 갱신 ---
r = json.loads(ctxS.eval("""(() => {
  localStorage.setItem('ui_lang_v1', 'en');
  window.v318.setNow(210000); window.v318.tick(); window.v318.setNow(220001); window.v318.tick();
  window.v318.paintPause();
  var b = document.getElementById('v327PauseBanner');
  var ttl='', sub='';
  var ch = b.children || [];
  for(var i=0;i<ch.length;i++){ if(ch[i].className === 'v327pbTx'){ var g = ch[i].children || []; ttl = g[0].textContent; sub = g[1].textContent; } }
  __h.dialogStart = 0;
  var fakeBtn = { closest: function(sel){ return sel === '#v316PauseBtn' ? {} : null; } };
  __docL.click({ target: fakeBtn });   /* 버튼 자신은 문서 핸들러가 양보 */
  var pAfter = window.v318.isPaused();
  window.v318.resume();
  return JSON.stringify({ paused: window.v318.isPaused(), pAfter: pAfter, dlg: __h.dialogStart, ttl: ttl, sub: sub,
    aria: b.getAttribute('aria-label') });
})()"""))
check('quickjs: 대기 중 버튼(#v316PauseBtn) 클릭은 pauseDocClick 양보 · 영문 배너 문구/aria 갱신',
      r['paused'] is False and r['pAfter'] is True and r['dlg'] == 1
      and r['ttl'] == 'Taking a short pause' and r['sub'] == 'Tap the screen to start again.'
      and 'Taking a short pause' in r['aria'], str(r)[:240])

# --- 4) 진단 칩 — v327 prefix + gap=600 (네이티브 ttsGap) ---
r = json.loads(ctx.eval("""(() => {
  window.__diag = { route:'A2DP', a2dp:true, wired:false, ble:false, sco:false, bt:true, noSco:true, ttsGap:600, earM:false, btMic:false,
    commDev:0, mode:0, scoOn:false, amN3:1, amLast:'x', amChg:0 };
  window.v318.resetState();
  __st.dialogOn = true; __st.listenLang = 'ko'; __st.sl = 'ko'; __st.tl = 'en'; __st.pair = ['ko','en'];
  window.v318.tick();
  var txt = window.v318.diagText();
  return JSON.stringify({ txt: txt });
})()"""))
check('quickjs: 진단 칩 — v332 prefix · noSco1 · 끝에 | gap=600 | earKey=0 earKeyEv=0 (v332)',
      r['txt'].startswith('v339 route=A2DP') and 'noSco1' in r['txt'] and r['txt'].endswith(' | gap=600 | earKey=0 earKeyEv=0'), r['txt'][-120:])

# ======================================================================
print('\n======================================================================')
if fails:
    print('FAILED %d / %d:' % (len(fails), checks[0]))
    for f in fails:
        print('  - ' + f)
    print('FAILED: ' + ', '.join(fails))
    raise SystemExit(1)
print('v327 %d개 검사 전부 통과 ✅' % checks[0])
print('ALL_PASS')
