# -*- coding: utf-8 -*-
"""v322 검사 — June bee v322 (1.0.138 / versionCode 338) BT/오디오 진단 칩 + Sure 오역 교정

  ① 버전 322 / 1.0.138 · v322 공지 7개 국어 맨 위 · 자산 SHA · esprima · index 4.29MB 이하
  ② index.html Native.getAudioDiag 래퍼 (AndroidBridge.getAudioDiag → JSON · 옛 APK 면 '')
  ③ MainActivity.kt — getAudioDiag @JavascriptInterface (읽기 전용) · cueDiag · stereoDiag · pauseMs
  ④ modules/v318-stereo-tier.js — #v322Diag 1줄 진단 칩 (자동모드 활성 시 · 탭하면 복사) · 7개 국어 문구
  ⑤ quickjs 실동작 — Native.getAudioDiag → 진단 칩 문구 · 탭 복사 · cueDiag/stereoDiag/silencePause
  ⑥ modules/v308-fix.js — 영어 → 한국어 단독 "Sure." → 「네, 물론이죠.」 (직역 「확신하는.」 교정)

  python3 tests/v322_audio_diag_and_sure.py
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
HTML_PATH = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
html = open(HTML_PATH, encoding='utf-8').read()
MOD_DIR = os.path.join(ROOT, 'modules')
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
V308 = open(os.path.join(MOD_DIR, 'v308-fix.js'), encoding='utf-8').read()
KT = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'), encoding='utf-8').read()
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-88s %s' % (name[:88], detail))
    else:
        fails.append(name)
        print('  FAIL %-88s %s' % (name[:88], detail))


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def js_fun(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        i = src.find('fun ' + name + '(')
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


def native_block():
    i = html.index('(function(){\n  var B = window.AndroidBridge;')
    j = html.index('\n})();', i) + len('\n})();')
    return html[i:j]


NATIVE = native_block()

# ======================================================================
print('\n[① 버전 322 / 1.0.138 · v322 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
check('build.gradle.kts versionCode 338 · versionName "1.0.138"',
      re.search(r'versionCode\s*=\s*338\b', GRADLE_TXT) is not None and 'versionName = "1.0.138"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.138 푸터 2곳 · V265_VERSION/V265_VERSION_CODE 322 · 폴백 1.0.138 · 1.0.121 잔존 0',
      html.count('June bee Version 1.0.138') == 2
      and "var V265_VERSION = '1.0.' + '138', V265_VERSION_CODE = 338;" in html
      and "ver = '1.0.' + '138'" in html
      and '1.0.121' not in html)
check('v160-i18n appVersion 7개 국어 1.0.138 · 1.0.121 잔존 0',
      V160.count('June bee Version 1.0.138') == 7 and '1.0.121' not in V160)
check('v318-stereo-tier.js 버전 상수 version: 322',
      'version: 338,' in V318 and 'version: 321,' not in V318 and 'version: 320,' not in V318)
check('v322 공지 카드 7개 국어 noticeBody 맨 위 · v321 아래',
      NOTICES.count('✨ June bee v322 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v338 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v322 업데이트') < NOTICES.find('✨ June bee v321 업데이트'))
cards = re.findall(r'✨ June bee v322 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v322 공지 — 비한국어 6개 국어 한글 0건', len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v322 공지 한국어 — 진단 칩/복사/Sure/네, 물론이죠',
      len(cards) == 7 and all(k in cards[0] for k in ['진단 칩', '복사', 'Sure.', '네, 물론이죠.']))
check('index.html 4,290,000 B 이하 유지', os.path.getsize(HTML_PATH) <= 4290000,
      '%d B (여유 %d B)' % (os.path.getsize(HTML_PATH), 4290000 - os.path.getsize(HTML_PATH)))
check('index.html ↔ assets/index.html 바이트 동일 SHA-256', sha(HTML_PATH) == sha(os.path.join(ASSETS, 'index.html')))
for m in ['notices.js', 'v160-i18n.js', 'v318-stereo-tier.js', 'v308-fix.js']:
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
bad_m = []
for m, src in [('v318-stereo-tier.js', V318), ('v308-fix.js', V308), ('notices.js', NOTICES), ('v160-i18n.js', V160)]:
    try:
        esprima.parseScript(src)
    except Exception as exc:  # noqa: BLE001
        bad_m.append(m + ':' + str(exc)[:80])
check('esprima — v318 module · v308 · notices · v160 문법 통과', not bad_m, str(bad_m))

# ======================================================================
print('\n[② index.html Native.getAudioDiag 래퍼]')
# ======================================================================
NA = js_fun(NATIVE, '')  # noop
i_rap = NATIVE.find('Native.getAudioDiag = function(){')
i_rap_end = NATIVE.find('};', i_rap) + 2 if i_rap >= 0 else -1
RAP = NATIVE[i_rap:i_rap_end] if i_rap >= 0 else ''
check('Native.getAudioDiag — B.getAudioDiag 읽기 전용 래퍼 · 옛 APK/웹이면 \'\' 폴백',
      'Native.getAudioDiag = function(){' in RAP and "typeof B.getAudioDiag === 'function'" in RAP
      and "String(B.getAudioDiag() || '')" in RAP and "return '';" in RAP)
check('Native.getAudioRoute 바로 뒤에 배치 (v319 브리지 블록 안)', 0 < i_rap and NATIVE.find('Native.getAudioRoute = function(){') < i_rap)
check('index.html 이 modules/v308-fix.js · v318-stereo-tier.js 를 읽는다',
      '<script src="modules/v308-fix.js"></script>' in html and '<script src="modules/v318-stereo-tier.js"></script>' in html)

# ======================================================================
print('\n[③ MainActivity.kt — getAudioDiag @JavascriptInterface (읽기 전용) · cueDiag · stereoDiag · pauseMs]')
# ======================================================================
GAD = js_fun(KT, 'getAudioDiag')
check('@JavascriptInterface fun getAudioDiag(): String 존재', 'fun getAudioDiag(): String' in KT and '@JavascriptInterface\n        fun getAudioDiag(): String' in KT)
check('getAudioDiag — route(routeClassNow) · a2dp/wired/ble/sco/bt 플래그',
      'routeClassNow()' in GAD and 'TYPE_BLUETOOTH_A2DP' in GAD and 'TYPE_WIRED_HEADSET' in GAD
      and 'TYPE_BLE_HEADSET' in GAD and 'isBluetoothCommOpen(am)' in GAD and 'bluetoothEnabled()' in GAD)
check('getAudioDiag — commDev(communicationDevice?.type) · mode(am.mode) · scoOn(isBluetoothScoOn)',
      'communicationDevice' in GAD and '"commDev"' in GAD and '"mode"' in GAD and 'isBluetoothScoOn' in GAD and '"scoOn"' in GAD)
check('getAudioDiag — cue(diagCue) · cueCount · stereo(diagStereo) · pauseMs(diagPauseDelayMs)',
      '"cue"' in GAD and 'diagCue' in GAD and '"cueCount"' in GAD and '"stereo"' in GAD and 'diagStereo' in GAD
      and '"pauseMs"' in GAD and 'diagPauseDelayMs' in GAD)
check('getAudioDiag 는 읽기 전용 — 오디오 설정 변경 호출 없음 (mode= / stopBluetoothSco / clearCommunicationDevice / play 없음)',
      'stopBluetoothSco' not in GAD and 'clearCommunicationDevice' not in GAD and 'am.mode =' not in GAD
      and 'startBluetoothSco' not in GAD and 'setBluetoothKeep' not in GAD)
check('v322 진단 필드 선언 — diagCueCount · diagCue · diagStereo · diagSilencePauseAt · diagPauseDelayMs · diagLastClearMs · diagSpeakT0 · diagPlayMs',
      all(k in KT for k in ['private var diagCueCount = 0', 'private var diagCue:', 'private var diagStereo:',
                            'private var diagSilencePauseAt = 0L', 'private var diagPauseDelayMs = -1L',
                            'private var diagLastClearMs = -1L', 'private var diagSpeakT0 = 0L', 'private var diagPlayMs = -1L']))
EM = js_fun(KT, 'emit')
check('emit() — cueDiag 내용을 diagCue JSONObject 로 저장(n=diagCueCount) · silencePause 시각 diagSilencePauseAt 기록',
      'if (event == "cueDiag")' in EM and 'diagCue = d' in EM and 'd.put("n", diagCueCount)' in EM
      and 'else if (event == "silencePause")' in EM and 'diagSilencePauseAt = SystemClock.uptimeMillis()' in EM)
PEC = js_fun(KT, 'playEarCue')
check('playEarCue — 호출 횟수 diagCueCount++ · 재생 성공 시 cueDiag ok=true emit (v320 실패 cueDiag 유지)',
      'diagCueCount++' in PEC and 'emit("cueDiag", "ok" to true, "side" to side)' in PEC
      and 'emit("cueDiag", "ok" to false, "stage" to "init"' in PEC
      and 'emit("cueDiag", "ok" to false, "stage" to "write"' in PEC
      and 'emit("cueDiag", "ok" to false, "stage" to "play"' in PEC)
DSS = js_fun(KT, 'doSpeakStereo')
check('doSpeakStereo — 시작 시각 tDiag0 · synthMs(대기~WAV 준비) · emitStereoDiag(ok · synthMs · playMs)',
      'val tDiag0 = SystemClock.uptimeMillis()' in DSS and 'diagSpeakT0 = tDiag0' in DSS
      and 'val synthMs = SystemClock.uptimeMillis() - tDiag0' in DSS and 'emitStereoDiag(ok, leftVol, rightVol, synthMs, diagPlayMs)' in DSS
      and 'emitStereoDiag(false, leftVol, rightVol, SystemClock.uptimeMillis() - tDiag0, -1L)' in DSS)
PSW = js_fun(KT, 'playStereoWav')
check('playStereoWav — track.play() 직전 diagNotePauseDelay() · diagPlayMs = play 직전까지 경과',
      'diagNotePauseDelay()' in PSW and PSW.find('diagNotePauseDelay()') < PSW.find('track.play()')
      and 'diagPlayMs = SystemClock.uptimeMillis() - diagSpeakT0' in PSW
      and PSW.find('diagPlayMs = SystemClock.uptimeMillis() - diagSpeakT0') < PSW.find('track.play()'))
CCS = js_fun(KT, 'clearCommAudioForStereo')
check('clearCommAudioForStereo — 소요 ms diagLastClearMs 기록 · 기존 v321 정리 로직 유지 (finally)',
      'val tDiag0 = SystemClock.uptimeMillis()' in CCS and 'diagLastClearMs = SystemClock.uptimeMillis() - tDiag0' in CCS
      and 'finally {' in CCS and 'if (btKeepSession || earScoKeep()) return' in CCS and 'am.mode = AudioManager.MODE_NORMAL' in CCS)
NDP = js_fun(KT, 'diagNotePauseDelay')
check('diagNotePauseDelay — diagSilencePauseAt 소비 · 0~20,000ms 만 diagPauseDelayMs 로 기록',
      'diagSilencePauseAt = 0L' in NDP and '<= 20000L' in NDP and 'diagPauseDelayMs = d' in NDP)
ESD = js_fun(KT, 'emitStereoDiag')
check('emitStereoDiag — ok · mode · gain(STEREO_SOFT_GAIN) · lv · rv · ms · synthMs · clearMs 저장 + stereoDiag 이벤트',
      all(k in ESD for k in ['"ok"', '"mode"', '"gain"', 'STEREO_SOFT_GAIN.toDouble()', '"lv"', '"rv"', '"ms"', '"synthMs"', '"clearMs"',
                             'diagStereo = o', 'emit("stereoDiag"']))
DE = js_fun(KT, 'doSpeakStereo')
check('v284/v313 코어 미수정 확인 — DeepgramSpeech.kt untouched anchors · STEREO_SOFT_GAIN 1.0f 유지',
      'const val STEREO_SOFT_GAIN = 1.0f' in KT and 'fun clearCommAudioForStereo()' in KT)
DG = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/DeepgramSpeech.kt'), encoding='utf-8').read()
check('DeepgramSpeech.kt — SILENCE_PAUSE_MS 10_000L · silencePaused 흐름 그대로 (진단 때문에 안 바꿈)',
      'SILENCE_PAUSE_MS = 10_000L' in DG and 'var silencePaused = false' in DG and 'override fun onSilencePause()' in KT)

# ======================================================================
print('\n[④ modules/v318-stereo-tier.js — #v322Diag 1줄 진단 칩 (자동모드 활성 시 · 탭하면 복사)]')
# ======================================================================
check('CSS #v322Diag — position:fixed · 1줄 nowrap/ellipsis · 9.5px 모노 · display:none 기본',
      '#v322Diag{position:fixed;' in V318 and 'white-space:nowrap;overflow:hidden;text-overflow:ellipsis' in V318
      and 'font:9.5px/1.35 ui-monospace' in V318 and 'display:none' in V318 and 'bottom:calc(var(--jb-barh,60px)' in V318)
check('diagSt 상태 — v325 sp(Speak 큐)·pg(대기 안내) 실측 필드 추가 · speakCueDiag·pauseGuideDiag 구독',
      'var diagSt = { cue:null, stereo:null, cueCalls:0,' in V318
      and "sp:{ lang:'', dur:0, lat:-1 }, pg:{ lang:'', ear:0, leadMs:-1, dur:0 }" in V318
      and "window.__jbOn('speakCueDiag'" in V318 and "window.__jbOn('pauseGuideDiag'" in V318)
DBT = js_fun(V318, 'diagBuildText')
check('diagBuildText — route + a2dp/sco/wired/ble 플래그', "route=' + route + ' a2dp'" in DBT and "sco'" in DBT and "' w'" in DBT and "' ble'" in DBT)
check('diagBuildText — commDev · mode · scoOn', "' | commDev=' + comm" in DBT and "' mode=' + mode" in DBT and "' scoOn'" in DBT)
check('diagBuildText — cue ok/stage/state/wr/side/err + 호출 횟수 (#n)', "cueTxt = 'cue#' + cueN" in DBT and "' stage=' + cue.stage" in DBT
      and "' state=' + cue.state" in DBT and "' wr=' + cue.wr" in DBT and "' err='" in DBT and 'cue.side' in DBT)
check('diagBuildText — stereo ok/mode/gain/lv/rv/ms/synthMs/clearMs', "stTxt = (stg.ok == null) ? 'stereo -'" in DBT and "' ms=' + diagF(stg.ms)" in DBT
      and "' synth=' + diagF(stg.synthMs)" in DBT and "' clear=' + diagF(stg.clearMs)" in DBT and "diagF(stg.gain)" in DBT)
check('diagBuildText — pauseMs (Native pauseMs 우선 · 없으면 JS pauseJs)', "if(nd.pauseMs != null && Number(nd.pauseMs) >= 0) pauseMs = Number(nd.pauseMs);" in DBT
      and "else if(diagSt.pauseJs >= 0) pauseMs = diagSt.pauseJs;" in DBT and "' | pause='" in DBT)
check('diagNative — window.AndroidNative.getAudioDiag() JSON 파싱 · 없으면 null', 'function diagNative(){' in V318 and "typeof A.getAudioDiag === 'function'" in V318 and 'JSON.parse(raw)' in V318)
PD = js_fun(V318, 'paintDiag')
check('paintDiag — #v322Diag 생성 · 자동모드(dialogOn)일 때만 display:block · 탭하면 diagCopyText',
      "chip.id = 'v322Diag'" in PD and 'var show = !!s.dialogOn;' in PD and "chip.style.display = show ? 'block' : 'none';" in PD
      and 'diagCopyText();' in PD and "chip.addEventListener('click'" in PD)
DCT = js_fun(V318, 'diagCopyText')
check('diagCopyText — window.copyToClipboard → AndroidNative.copyText → navigator.clipboard → execCommand 순서 · 복사되면 「📋 복사됨」',
      "typeof window.copyToClipboard === 'function'" in DCT and "A.copyText(txt)" in DCT and 'navigator.clipboard' in DCT
      and "document.execCommand('copy')" in DCT and "t('diagCopied')" in DCT)
check('tick · paintAll 에서 paintDiag 호출 · hookEvents 가 cueDiag/stereoDiag 구독 · silencePause 에 pauseAt 기록',
      'if(!__hid338){ paintButtons(s); paintDiag(); }' in V318 and 'paintBadges(true);\n    paintDiag();' in V318
      and "window.__jbOn('cueDiag'" in V318 and "window.__jbOn('stereoDiag'" in V318
      and "window.__jbOn('silencePause', function(){\n          diagSt.pauseAt = nowMs();" in V318)
check('enterPause — silencePause → 안내 호출 JS 지연 pauseJs 계산', 'diagSt.pauseJs = Math.max(0, nowMs() - diagSt.pauseAt); diagSt.pauseAt = 0;' in V318)
check('진단 API 노출 — diagText · diagCopy · paintDiag',
      'diagText: function(){ return diagBuildText(); },' in V318 and 'diagCopy: diagCopyText,' in V318 and 'paintDiag: paintDiag,' in V318)
_da = (re.search(r"diagAria:\{([^}]*)\}", V318) or [None, ''])[1]
_dc = (re.search(r"diagCopied:\{([^}]*)\}", V318) or [None, ''])[1]
_dl = dict(re.findall(r"(\w+):'([^']*)'", _da))
_cl = dict(re.findall(r"(\w+):'([^']*)'", _dc))
check('diagAria/diagCopied 7개 국어 채움 · 비한국어 한글 0건',
      all(l in _dl and _dl[l].strip() for l in LANGS) and all(l in _cl and _cl[l].strip() for l in LANGS)
      and not [l for l in LANGS if l != 'ko' and (HANGUL.search(_dl[l]) or HANGUL.search(_cl[l]))]
      and _cl.get('ko') == '📋 복사됨', str(len(_dl)) + '/' + str(len(_cl)))

# ======================================================================
print('\n[⑤ quickjs 실동작 — Native.getAudioDiag → #v322Diag 문구 · 탭 복사 · cueDiag/stereoDiag/silencePause]')
# ======================================================================
BASE_STUB = r'''
var window = globalThis;
function setTimeout(fn, ms){ return 1; } function clearTimeout(){}
function setInterval(){ return 1; } function clearInterval(){}
window.addEventListener = function(){};
window.removeEventListener = function(){};
var localStorage = { _d:{}, getItem:function(k){ return this._d[k]===undefined?null:this._d[k]; }, setItem:function(k,v){ this._d[k]=String(v); }, removeItem:function(k){ delete this._d[k]; } };
window.localStorage = localStorage;
var navigator = { userAgent:'TranslatorVoiceApp/1.0', clipboard:{} };
var location = { hostname:'appassets.androidplatform.net' };
var __bcalls = [];
window.__bcalls = __bcalls;
window.__route = {route:'SPEAKER', a2dp:false, wired:false, ble:false, sco:false, bt:false};
window.__diag = null;
window.__copied = '';
'''

DOM_STUB = r'''
var __els = {}; var __created = [];
function __mkEl(id){
  var e = { id:id||'', textContent:'', hidden:false, className:'', style:{}, title:'', attrs:{}, children:[], value:'',
    classList:{ _s:{}, add:function(c){this._s[c]=1;}, remove:function(c){delete this._s[c];}, contains:function(c){return !!this._s[c];}, toggle:function(c,v){ if(v===undefined) v=!this._s[c]; if(v) this._s[c]=1; else delete this._s[c]; return !!this._s[c]; } },
    listeners:{}, addEventListener:function(ev,fn){ this.listeners[ev]=fn; },
    setAttribute:function(k,v){ this.attrs[k]=String(v); }, getAttribute:function(k){ return this.attrs[k]; },
    appendChild:function(n){ this.children.push(n); n.parentNode=this; return n; },
    removeChild:function(n){ return n; },
    insertBefore:function(n){ if(this.parentNode) this.parentNode.children.push(n); n.parentNode=this.parentNode; return n; },
    select:function(){}, nextSibling:null, parentNode:null
  };
  __created.push(e); return e;
}
__els['dialogBtn'] = __mkEl('dialogBtn'); __els['dialogBtn'].parentNode = __mkEl('dlgrow');
__els['dialogSwitch'] = __mkEl('dialogSwitch'); __els['dialogSwitch'].parentNode = __els['dialogBtn'].parentNode;
__els['srcLabel'] = __mkEl('srcLabel'); __els['srcLabel'].textContent = '한국어'; __els['tgtLabel'] = __mkEl('tgtLabel'); __els['tgtLabel'].textContent = '영어'; __els['inTurnLang'] = __mkEl('inTurnLang'); __els['detectTag'] = __mkEl('detectTag');
__els['v265CallCell'] = __mkEl('v265CallCell'); __els['v265CallBtn'] = __mkEl('v265CallBtn'); __els['v276IcoMeet'] = __mkEl('v276IcoMeet');
__els['v222ModeRow'] = __mkEl('v222ModeRow'); __els['v221EarBtn'] = __mkEl('v221EarBtn');
__els['v304EarModeBtn'] = __mkEl('v304EarModeBtn'); __els['v304EarModeLab'] = __mkEl('v304EarModeLab');
window.__els = __els;
window.__created = __created;
window.__pocket = false;
window.__jbOn = function(ev, fn){ (window.__on = window.__on||{})[ev]=fn; };
window.jb239 = { btMicOn: function(){ return !!window.__pocket; }, setBtMic: function(v){ window.__pocket = !!v; return !!v; }, syncBtMic: function(){} };
window.__speakText = [];
var document = {
  readyState:'complete', addEventListener:function(){},
  getElementById:function(id){ if(__els[id]) return __els[id]; for(var i=0;i<__created.length;i++){ if(__created[i].id===id) return __created[i]; } return null; },
  createElement:function(tag){ return __mkEl(''); },
  body:{ appendChild:function(){}, removeChild:function(){} }, head:{ appendChild:function(){} }, documentElement:{ style:{ setProperty:function(){} } },
  execCommand:function(){ return true; }
};
window.document = document;
var __st = { dialogOn:false, earOn:false, listenLang:'ko', pair:['ko','en'], sl:'ko', tl:'en', speaking:false };
window.jb318 = {
  st: function(){ return { dialogOn:__st.dialogOn, earOn:__st.earOn, listenLang:__st.listenLang, pair:__st.pair.slice(), sl:__st.sl, tl:__st.tl, speaking:__st.speaking }; },
  dialogStart: function(){ __st.dialogOn = true; }, stopDialog: function(){ __st.dialogOn = false; },
  switchTurnNow: function(){}, v221EarKick: function(){}, v221EarStop: function(){ __st.earOn = false; },
  v221EarStopTimers: function(){}, v221EarStopRecog: function(){}, stopRecog: function(){},
  speakText: function(t,lg,done){ window.__speakText.push([String(t), String(lg)]); if(done) done(); },
  langSpeak: function(c){ return c==='ko'?'ko-KR':'en-US'; },
  langLabel: function(c){ return c==='ko'?'한국어':'영어'; },
  langInfo: function(c){ return { name: c==='ko'?'한국어':'영어' }; },
  toast: function(m){}, proUnlocked: function(){ return true; }, proModal: function(){ return true; }
};
window.jb222EarphoneSwapTurn = function(){ return true; };
'''

BRIDGE_STUB = r'''
window.AndroidBridge = {
  ping: function(){ return 'ok'; }, ttsAvailable: function(){ return true; }, speechAvailable: function(){ return true; }, translateAvailable: function(){ return true; },
  playTurnCue: function(k){ __bcalls.push(['playTurnCue', String(k)]); return true; },
  playTurnCueSide: function(k, s){ __bcalls.push(['playTurnCueSide', String(k), String(s)]); return true; },
  speakStereo: function(t, lg, l, r, done){ __bcalls.push(['speakStereo', String(t), String(lg), Number(l), Number(r)]); return 'sid' + __bcalls.length; },
  getAudioRoute: function(){ return JSON.stringify(window.__route); },
  getAudioDiag: function(){ return window.__diag ? JSON.stringify(window.__diag) : ''; },
  copyText: function(s){ window.__copied = String(s); __bcalls.push(['copyText', String(s).length]); return true; },
  setAutoMediaSession: function(on){ __bcalls.push(['setAutoMediaSession', !!on]); return true; },
  speak: function(t, lg){ return ''; }, stopSpeaking: function(){}, cancelListening: function(){ return true; },
  setSilenceMs: function(){}, savePref: function(){}, loadAllPrefs: function(){ return '{}'; }, removePref: function(){},
  isBluetoothHeadphoneOn: function(){ return !!window.__route.a2dp; }
};
'''

DIAG_SAMPLE = {
    'v': 322, 'route': 'A2DP', 'a2dp': True, 'wired': False, 'ble': False, 'sco': False, 'bt': True,
    'commDev': 7, 'mode': 0, 'scoOn': False,
    'cue': {'ok': True, 'side': 'L', 'n': 3}, 'cueCount': 3,
    'stereo': {'ok': True, 'mode': 0, 'gain': 1.0, 'lv': 1.0, 'rv': 0.0, 'ms': 412, 'synthMs': 380, 'clearMs': 12},
    'pauseMs': 3456,
}


def make_ctx(route_json, diag=None):
    ctx = quickjs.Context()
    ctx.eval(BASE_STUB)
    ctx.eval("window.__route = %s;" % route_json)
    ctx.eval("window.__diag = %s;" % (json.dumps(diag) if diag is not None else 'null'))
    ctx.eval(BRIDGE_STUB)
    ctx.eval(NATIVE)
    ctx.eval(DOM_STUB)
    ctx.eval("localStorage.setItem('jb318_tier','pro');")
    ctx.eval(V318)
    return ctx


# --- 1) Native.getAudioDiag → 진단 칩 문구 (route · commDev · cue · stereo · pause) ---
ctx = make_ctx("{route:'A2DP',a2dp:true,wired:false,ble:false,sco:false,bt:true}", DIAG_SAMPLE)
r = json.loads(ctx.eval("""(() => {
  var chip0 = document.getElementById('v322Diag');
  var raw = window.AndroidNative.getAudioDiag();
  var boot = { hasChip: !!chip0, disp0: chip0 ? chip0.style.display : '', hasFn: (typeof window.AndroidNative.getAudioDiag === 'function'), raw: raw };
  window.v318.setNow(100000);
  __st.dialogOn = true; __st.listenLang = 'ko'; __st.sl = 'ko'; __st.tl = 'en'; __st.pair = ['ko','en']; __st.speaking = false;
  window.v318.tick();
  var chip = document.getElementById('v322Diag');
  var active = { disp: chip.style.display, txt: chip.textContent, role: chip.getAttribute('role'), aria: chip.getAttribute('aria-label') };
  var txt0 = chip.textContent;
  /* 칩 탭 → 클립보드 복사 */
  chip.listeners['click']({ preventDefault:function(){}, stopPropagation:function(){} });
  var copied = window.__copied;
  var afterTap = { txt: chip.textContent, copyCalls: __bcalls.filter(function(c){ return c[0] === 'copyText'; }).length };
  /* 자동모드 끄면 칩 숨김 */
  __st.dialogOn = false; window.v318.tick();
  var off = { disp: document.getElementById('v322Diag').style.display };
  return JSON.stringify({ version: window.v318.version, boot: boot, active: active, txt0: txt0, copied: copied, afterTap: afterTap, off: off });
})()"""))
check('quickjs: 부팅 시 #v322Diag 존재 · 자동모드 꺼짐이면 display none · AndroidNative.getAudioDiag → B.getAudioDiag JSON 그대로',
      r['version'] == 338 and r['boot']['hasChip'] is True and r['boot']['disp0'] == 'none' and r['boot']['hasFn'] is True
      and json.loads(r['boot']['raw'])['route'] == 'A2DP' and json.loads(r['boot']['raw'])['pauseMs'] == 3456, str(r['boot'])[:180])
check('quickjs: 자동모드 켜면 #v322Diag 1줄 표시 — v330 route=A2DP a2dp1 sco0 w0 ble0',
      r['active']['disp'] == 'block' and 'v338 route=A2DP a2dp1 sco0 w0 ble0 em- bm- noSco1' in r['txt0'], r['active']['txt'][:120])
check('quickjs: commDev=7 mode=0 scoOn0', 'commDev=7 mode=0 scoOn0' in r['txt0'], r['active']['txt'][:160])
check('quickjs: cue#3 ok1 L · stereo ok1 m=0 g=1 lv=1 rv=0 ms=412 synth=380 clear=12 · pause=3456ms',
      'cue#3 ok1 L' in r['txt0'] and 'stereo ok1 m=0 g=1 lv=1 rv=0 ms=412 synth=380 clear=12' in r['txt0']
      and 'pause=3456ms' in r['txt0'], r['active']['txt'][-160:])
check('quickjs: #v322Diag role=button · aria-label(한국어)', r['active']['role'] == 'button' and '진단' in r['active']['aria'], r['active']['aria'])
check('quickjs: 칩 탭 → 클립보드로 진단 문구 복사(Native.copyText) · 칩에 「📋 복사됨」 표시',
      r['copied'] == r['txt0'] and r['afterTap']['copyCalls'] == 1 and r['afterTap']['txt'].startswith('📋 복사됨 · '), r['afterTap']['txt'][:80])
check('quickjs: 자동모드 끄면 #v322Diag 숨김(display none)', r['off']['disp'] == 'none', str(r['off']))

# --- 2) Native diag 없음(옛 APK/웹) → routeInfo + 이벤트(cueDiag/stereoDiag/silencePause) 폴백 ---
ctx2 = make_ctx("{route:'SCO',a2dp:true,wired:false,ble:false,sco:true,bt:true}", None)
r = json.loads(ctx2.eval("""(() => {
  window.v318.setNow(200000);
  __st.dialogOn = true; __st.listenLang = 'ko'; __st.sl = 'ko'; __st.tl = 'en'; __st.pair = ['ko','en']; __st.speaking = false;
  window.v318.tick();
  var chip = document.getElementById('v322Diag');
  var start = { raw: window.AndroidNative.getAudioDiag(), txt: chip.textContent, disp: chip.style.display };
  window.__on.cueDiag({ ok:false, stage:'init', state:-2, side:'L' });
  window.__on.stereoDiag({ ok:false, mode:3, gain:1, lv:1, rv:0, ms:-1, synthMs:3500, clearMs:41 });
  window.v318.paintDiag(true);
  var afterEv = chip.textContent;
  /* silencePause → JS 지연(pauseJs) 기록 → pause=0ms 표시 */
  window.v318.resetState(); window.v318.setNow(300000); __st.dialogOn = true; window.v318.tick();
  window.v318.setNow(310001); window.__on.silencePause({});
  var afterPause = { paused: window.v318.isPaused(), txt: document.getElementById('v322Diag').textContent };
  return JSON.stringify({ start: start, afterEv: afterEv, afterPause: afterPause });
})()"""))
check('quickjs: 옛 APK(Native.getAudioDiag \'\') → routeInfo 폴백 · {route:SCO, a2dp:true} → route=SCO a2dp1 sco1 · 자동모드 시작 시 cue 호출 수 증가',
      r['start']['raw'] == '' and r['start']['disp'] == 'block' and 'v338 route=SCO a2dp1 sco1 w0 ble0 em- bm- noSco1' in r['start']['txt']
      and re.search(r'cue#\d+ ', r['start']['txt']) is not None, r['start']['txt'][:140])
check('quickjs: cueDiag 실패 이벤트 → ok0 L stage=init state=-2 표시', 'ok0 L stage=init state=-2' in r['afterEv'], r['afterEv'][:200])
check('quickjs: stereoDiag 실패 이벤트 → stereo ok0 m=3 g=1 lv=1 rv=0 ms=-1 synth=3500 clear=41 표시',
      'stereo ok0 m=3 g=1 lv=1 rv=0 ms=-1 synth=3500 clear=41' in r['afterEv'], r['afterEv'][-140:])
check('quickjs: silencePause 이벤트 → 10초 무음 대기 진입 · 칩에 pause=0ms(JS 지연) 표시',
      r['afterPause']['paused'] is True and 'pause=0ms' in r['afterPause']['txt'], r['afterPause']['txt'][-100:])

# --- 3) 진단 칩 문구를 다른 UI 언어(en)에서도 표시 ---
r3 = json.loads(ctx.eval("""(() => {
  localStorage.setItem('ui_lang_v1','en');
  var chip = document.getElementById('v322Diag');
  return JSON.stringify({ aria: (function(){ var c = document.getElementById('v322Diag'); return c ? c.getAttribute('aria-label') : ''; })(), lang: localStorage.getItem('ui_lang_v1') });
})()"""))
check('quickjs: UI 언어 en — localStorage 반영 확인용(칩 문구는 숫자·영문 키라 언어 무관)', r3['lang'] == 'en')

# ======================================================================
print('\n[⑥ modules/v308-fix.js — 영어 → 한국어 단독 "Sure." → 「네, 물론이죠.」]')
# ======================================================================
check('v308-fix.js — v322SureEnKo 정의 · v308PhraseLookup 이 en/auto → ko 에서 먼저 호출',
      'function v322SureEnKo(q){' in V308 and "s === 'sure' ? '네, 물론이죠.' : ''" in V308
      and "if((src === 'en' || srcRaw === 'auto') && (tgt === 'ko' || tgt.indexOf('ko-') === 0)){" in V308
      and 'var v322sure = v322SureEnKo(q);' in V308 and 'if(v322sure) return v322sure;' in V308)
check('window.v308 에 sureEnKo 노출', 'sureEnKo:v322SureEnKo' in V308)

ctxs = quickjs.Context()
ctxs.eval("var window = globalThis; window.localStorage = { getItem:function(){ return null; }, setItem:function(){} };")
ctxs.eval(V308)
r = json.loads(ctxs.eval("""(() => {
  var f = window.v308PhraseLookup, out = {};
  var cases = [['Sure.','en','ko'], ['sure','en','ko'], ['Sure!','en','ko'], ['  Sure.  ','en','ko'], ['"Sure."','en','ko'], ['Sure?','en','ko'],
               ['sure.','en-US','ko-KR'], ['Sure.','auto','ko'],
               ['Sure, no problem.','en','ko'], ['I am sure.','en','ko'], ['Not sure.','en','ko'], ['Are you sure?','en','ko'],
               ['Sure.','en','en'], ['Sure.','ko','en'], ['','en','ko'], ['땅콩 빼 주세요','ko','fr']];
  cases.forEach(function(c, i){ out['c' + i] = f(c[0], c[1], c[2]); });
  out.detectKo = window.v308Detect('안녕하세요');
  out.detectEn = window.v308Detect('Sure.');
  out.sureFn = window.v308.sureEnKo('Sure!');
  return JSON.stringify(out);
})()"""))
check('quickjs: v308PhraseLookup("Sure.", "en", "ko") = 「네, 물론이죠.」 (직역 「확신하는.」 아님)',
      r['c0'] == '네, 물론이죠.' and '확신' not in r['c0'], repr(r['c0']))
check('quickjs: sure / Sure! / 공백·따옴표·물음표 변형 · en-US→ko-KR · auto→ko 모두 「네, 물론이죠.」',
      all(r['c%d' % i] == '네, 물론이죠.' for i in [1, 2, 3, 4, 5, 6, 7]), str([r['c%d' % i] for i in [1, 2, 3, 4, 5, 6, 7]]))
check('quickjs: 문장 속 sure(Sure, no problem. / I am sure. / Not sure. / Are you sure?) 는 건드리지 않음 — \'\' 반환',
      all(r['c%d' % i] == '' for i in [8, 9, 10, 11]), str([r['c%d' % i] for i in [8, 9, 10, 11]]))
check('quickjs: 다른 방향(en→en · ko→en) · 빈 문자열은 기존대로 \'\' · 기존 v308 안전문장(ko→fr) 회귀 없음',
      r['c12'] == '' and r['c13'] == '' and r['c14'] == '' and r['c15'] == "S'il vous plaît, n'ajoutez pas de cacahuètes", repr(r['c15']))
check('quickjs: v308Detect 그대로 (한글 → ko · 라틴 → auto) · window.v308.sureEnKo("Sure!") = 「네, 물론이죠.」',
      r['detectKo'] == 'ko' and r['detectEn'] == 'auto' and r['sureFn'] == '네, 물론이죠.', str([r['detectKo'], r['detectEn'], r['sureFn']]))
PHR = js_fun(html, 'v278PhraseLookup')
check('index.html v278PhraseLookup — v308PhraseLookup 결과를 먼저 반환 (온라인·오프라인 번역 앞단)', 'window.v308PhraseLookup(q, from, to)' in PHR and 'if(v308h) return v308h;' in PHR)

print('\n' + '=' * 70)
if fails:
    print('FAILED %d / %d:' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('v322 %d개 검사 전부 통과 ✅' % checks[0])
print('ALL_PASS')
