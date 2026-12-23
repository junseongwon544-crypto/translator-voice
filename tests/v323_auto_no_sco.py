# -*- coding: utf-8 -*-
"""v323 검사 — June bee v323 (1.0.136 / versionCode 336) 자동 모드 SCO 완전 차단 핫픽스

  ① 버전 323 / 1.0.136 · v323 공지 7개 국어 맨 위 · 자산 SHA · esprima · index 4.29MB 이하
  ② index.html — Native.setAutoStereoMode 래퍼 · dialogLabel 자동 모드 SCO 차단 호출 (btKeep(false) 보장)
  ③ MainActivity.kt — autoStereoNoSco 필드 · setAutoStereoMode @JavascriptInterface (즉시 정리 · 주머니 모드 유지)
     · canUseBluetoothMic()/acquireBluetoothMic()/beginListen(waitForBluetoothCommLink 스킵) 가드 · getAudioDiag().noSco
  ④ modules/v318-stereo-tier.js — syncAutoStereo · tick 호출 · #v322Diag 문구 v323 + noSco1/noSco0 · version 323
  ⑤ quickjs 실동작 — 자동 모드 진입/유지/종료 시 setAutoStereoMode(true/false) · btKeep(false) 선행 · noSco1/0 문구
     · dialogLabel v323 블록 단독 실행 (이어폰 연결 true / 미연결 false / Off)
  ⑥ v284/v313/DeepgramSpeech 코어 미수정 · 주머니 모드(earScoKeep) 보존 확인

  python3 tests/v323_auto_no_sco.py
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
KT_PATH = os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt')
KT = open(KT_PATH, encoding='utf-8').read()
DG = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/DeepgramSpeech.kt'), encoding='utf-8').read()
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
print('\n[① 버전 323 / 1.0.136 · v323 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
check('build.gradle.kts versionCode 336 · versionName "1.0.136"',
      re.search(r'versionCode\s*=\s*336\b', GRADLE_TXT) is not None and 'versionName = "1.0.136"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.136 푸터 2곳 · V265_VERSION/V265_VERSION_CODE 323 · 폴백 1.0.136 · 1.0.122 잔존 0',
      html.count('June bee Version 1.0.136') == 2
      and "var V265_VERSION = '1.0.' + '136', V265_VERSION_CODE = 336;" in html
      and "ver = '1.0.' + '136'" in html
      and '1.0.122' not in html)
check('v160-i18n appVersion 7개 국어 1.0.136 · 1.0.122 잔존 0',
      V160.count('June bee Version 1.0.136') == 7 and '1.0.122' not in V160)
check('v318-stereo-tier.js 버전 상수 version: 323',
      'version: 336,' in V318 and 'version: 322,' not in V318 and 'version: 321,' not in V318)
check('v323 공지 카드 7개 국어 noticeBody 맨 위 · v322 아래',
      NOTICES.count('✨ June bee v323 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v336 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v323 업데이트') < NOTICES.find('✨ June bee v322 업데이트'))
cards = re.findall(r'✨ June bee v323 업데이트</b><span class=\"ntx\">([^<]*)</span>', NOTICES)
check('v323 공지 — 7개 카드 추출 · 비한국어 6개 국어 한글 0건', len(cards) == 7
      and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v323 공지 한국어 — 자동 모드/SCO/스테레오/noSco/주머니',
      len(cards) == 7 and all(k in cards[0] for k in ['자동', 'SCO', '스테레오', 'noSco', '주머니']))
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
bad_m = []
for m, src in [('v318-stereo-tier.js', V318), ('notices.js', NOTICES), ('v160-i18n.js', V160)]:
    try:
        esprima.parseScript(src)
    except Exception as exc:  # noqa: BLE001
        bad_m.append(m + ':' + str(exc)[:80])
check('esprima — v318 module · notices · v160 문법 통과', not bad_m, str(bad_m))

# ======================================================================
print('\n[② index.html — Native.setAutoStereoMode 래퍼 · dialogLabel SCO 차단 호출]')
# ======================================================================
i_as = NATIVE.find('Native.setAutoStereoMode = function(')
i_as_end = NATIVE.find('};', i_as) + 2 if i_as >= 0 else -1
ASW = NATIVE[i_as:i_as_end] if i_as >= 0 else ''
check('Native.setAutoStereoMode — B.setAutoStereoMode 래퍼 · 옛 APK/웹이면 false',
      'Native.setAutoStereoMode = function(on){' in ASW
      and "typeof B.setAutoStereoMode === 'function'" in ASW
      and 'return !!B.setAutoStereoMode(!!on);' in ASW and 'return false;' in ASW)
check('Native.getAudioDiag 바로 뒤 · Native.setAutoMediaSession 앞에 배치 (v319 브리지 블록 안)',
      0 < i_as and NATIVE.find('Native.getAudioDiag = function(){') < i_as < NATIVE.find('Native.setAutoMediaSession = function('))
DLG = js_fun(html, 'dialogLabel')
check('dialogLabel — btKeep(v321NeedBtKeep(!!dialogOn)) 유지 · v323 autoStereoNoSco 호출 추가',
      'btKeep(v321NeedBtKeep(!!dialogOn));' in DLG and 'Native.setAutoStereoMode(__as323)' in DLG)
check('dialogLabel v323 — dialogOn && window.v318.earbudConnected() 일 때만 __as323=true',
      "var __as323 = !!(dialogOn && typeof window !== 'undefined' && window.v318 && typeof window.v318.earbudConnected === 'function' && window.v318.earbudConnected());" in DLG)
i_if = DLG.find('if(Native.setAutoStereoMode && __as323 !== window.__jb325AutoStereo)')
i_snip = DLG.find('if(__as323) btKeep(false);', i_if)
i_call = DLG.find('Native.setAutoStereoMode(__as323);', i_if)
check('dialogLabel v325 — v318 syncAutoStereo(lastAutoStereo 가드)에 위임 · 모듈 없을 때만 __jb325AutoStereo 상태 가드로 직접 호출 (변화 때만)',
      "window.v318.syncAutoStereo({ dialogOn: __as323 });" in DLG
      and 0 < i_if < i_snip < i_call and '}catch(eAS323){}' in DLG
      and 'window.__jb325AutoStereo = __as323;' in DLG)

# ======================================================================
print('\n[③ MainActivity.kt — autoStereoNoSco · setAutoStereoMode · 가드 3곳 · noSco]')
# ======================================================================
check('autoStereoNoSco @Volatile 필드 선언', '@Volatile private var autoStereoNoSco = false' in KT)
check('@JavascriptInterface fun setAutoStereoMode(on: Boolean): Boolean 존재',
      '@JavascriptInterface\n        fun setAutoStereoMode(on: Boolean): Boolean {' in KT)
SAM = js_fun(KT, 'setAutoStereoMode')
check('setAutoStereoMode — autoStereoNoSco = on · if (on) 이면 조건 없이 무조건 정리 (!earScoKeep() 조건 제거)',
      'autoStereoNoSco = on' in SAM and 'if (on) {' in SAM and '!earScoKeep()' not in SAM and '\n                true\n' in SAM)
check('setAutoStereoMode — btColdStart=false · bluetoothMic=false · setEarphoneBtMic(false) · releaseBluetoothMic(force = true) · clearCommAudioForStereo()',
      'btColdStart = false' in SAM and 'WhisperSpeech.bluetoothMic = false' in SAM
      and 'deepgramSpeech?.setEarphoneBtMic(false)' in SAM
      and 'releaseBluetoothMic(force = true)' in SAM and 'clearCommAudioForStereo()' in SAM)
RB = js_fun(KT, 'releaseBluetoothMic')
check('releaseBluetoothMic(force = true) 는 주머니 모드 유지 규칙 그대로 (force=false 일 때만 btKeepSession || earScoKeep)',
      'if (!force && (btKeepSession || earScoKeep())) {' in RB)
CAN = js_fun(KT, 'canUseBluetoothMic')
i_can_guard = CAN.find('if (autoStereoNoSco) { btColdStart = false; return false }')
i_can_orig = CAN.find('if (!btPreferred || !bluetoothEnabled()) return false')
check('canUseBluetoothMic — 맨 위 가드: if (autoStereoNoSco) → btColdStart=false · false (최우선 · SCO/HFP 금지)',
      0 < i_can_guard < i_can_orig and 'return hasBluetoothCommDevice(am)' in CAN)
ACQ = js_fun(KT, 'acquireBluetoothMic')
i_acq_head = ACQ.find('btColdStart = false')
i_acq_guard = ACQ.find('if (autoStereoNoSco) {')
i_acq_ear = ACQ.find('if (earphoneMode && earphoneBtMicTest) {')
check('acquireBluetoothMic — 최상단(btColdStart=false 직후 · earphoneBtMicTest 가지보다 앞) SCO/HFP 진입 차단 가드',
      0 < i_acq_head < i_acq_guard < i_acq_ear)
GUARD = ACQ[i_acq_guard:ACQ.find('/* ==== v239', i_acq_guard)] if i_acq_guard >= 0 else ''
check('acquireBluetoothMic 가드 — bluetoothMic=false · setEarphoneBtMic(false) · releaseBluetoothMic(force = true) · return false',
      'WhisperSpeech.bluetoothMic = false' in GUARD and 'deepgramSpeech?.setEarphoneBtMic(false)' in GUARD
      and 'releaseBluetoothMic(force = true)' in GUARD and 'return false' in GUARD)
check('acquireBluetoothMic — 주머니 모드(earphoneMode && earphoneBtMicTest) SCO 경로 그대로 보존',
      'am.setCommunicationDevice(dev)' in ACQ and 'am.startBluetoothSco()' in ACQ and 'earScoKeep()' in ACQ)
BEGIN = js_fun(KT, 'beginListen')
i_ns = BEGIN.find('val autoNoScoNow = autoStereoNoSco')
i_acq_call = BEGIN.find('acquireBluetoothMic()')
i_wait = BEGIN.find('if (!autoNoScoNow && btColdStart && WhisperSpeech.bluetoothMic) {')
i_sleep = BEGIN.find('waitForBluetoothCommLink(BT_SCO_WAIT_MS)')
check('beginListen — autoNoScoNow 계산 뒤 acquireBluetoothMic() · waitForBluetoothCommLink 는 autoNoScoNow 면 건너뛰고 즉시 startListenNow',
      0 < i_ns < i_acq_call < i_wait < i_sleep and 'startListenNow(gen, langTag, continuing, wantInterim)' in BEGIN)
GAD = js_fun(KT, 'getAudioDiag')
check('getAudioDiag — noSco(autoStereoNoSco) · earM(earphoneMode) · btMic(earphoneBtMicTest) 플래그 추가 · v 323',
      'o.put("noSco", autoStereoNoSco)' in GAD and 'o.put("earM", earphoneMode)' in GAD
      and 'o.put("btMic", earphoneBtMicTest)' in GAD and 'o.put("v", 323)' in GAD)
check('getAudioDiag 는 읽기 전용 유지 — 오디오 설정 변경 호출 없음',
      'stopBluetoothSco' not in GAD and 'clearCommunicationDevice' not in GAD and 'am.mode =' not in GAD
      and 'startBluetoothSco' not in GAD and 'setCommunicationDevice' not in GAD)
CCS = js_fun(KT, 'clearCommAudioForStereo')
check('clearCommAudioForStereo() 기존 그대로 — btKeepSession || earScoKeep() 면 건너뜀 · MODE_NORMAL 정리',
      'if (btKeepSession || earScoKeep()) return' in CCS and 'am.mode = AudioManager.MODE_NORMAL' in CCS)
ESK = js_fun(KT, 'earScoKeep')
check('earScoKeep() — 최상단 if (autoStereoNoSco) return false (자동 모드 최우선) · 아래 기존 조건 그대로',
      0 <= ESK.find('if (autoStereoNoSco) return false') < ESK.find('earphoneMode && earphoneBtMicTest && !scoBlockedNow() && bluetoothEnabled()')
      and 'earphoneMode && earphoneBtMicTest && !scoBlockedNow() && bluetoothEnabled()' in ESK)
check('v284/v313 · DeepgramSpeech.kt 미수정 확인 — SILENCE_PAUSE_MS 10_000L · STEREO_SOFT_GAIN 1.0f',
      'SILENCE_PAUSE_MS = 10_000L' in DG and 'var silencePaused = false' in DG
      and 'const val STEREO_SOFT_GAIN = 1.0f' in KT)
i_moc = KT.find('private fun canUseBluetoothMic(): Boolean {')
i_amoc = KT.find('private fun acquireBluetoothMic(): Boolean {')
check('canUseBluetoothMic 가드는 acquireBluetoothMic 안이 아니라 canUseBluetoothMic 맨 위에도 존재',
      KT.find('if (autoStereoNoSco) { btColdStart = false; return false }', i_moc) > 0)

# ======================================================================
print('\n[④ modules/v318-stereo-tier.js — syncAutoStereo · tick · 진단 칩 v323 noSco1/0]')
# ======================================================================
SAS = js_fun(V318, 'syncAutoStereo')
check('syncAutoStereo — want = dialogOn && earbudConnected() · 상태 바뀔 때만 AndroidNative.setAutoStereoMode(want)',
      "var want = !!(s && s.dialogOn && earbudConnected());" in SAS
      and 'if(want === lastAutoStereo) return want;' in SAS
      and 'A.setAutoStereoMode(want);' in SAS)
check('syncAutoStereo — true 일 때 Native.setBluetoothKeep(false) 를 먼저 보장 (btKeep(false))',
      0 < SAS.find("typeof A.setBluetoothKeep === 'function'") < SAS.find('A.setAutoStereoMode(want);')
      and 'if(want){' in SAS)
TICK = js_fun(V318, 'tick')
check('tick — paintDiag(); 뒤에 syncAutoStereo(s); · paintButtons(s); paintDiag(); 순서 유지',
      'paintButtons(s);\n      paintDiag();\n      syncAutoStereo(s);' in TICK and 'queryRoute();\n      paintButtons(s);' in TICK)
DBT = js_fun(V318, 'diagBuildText')
check('diagBuildText — v325 prefix + em/bm/noSco 표시 (em0 bm0 noSco1)', "'v336 route=' + route" in DBT
      and "+ ' em' + em + ' bm' + bm + ' noSco' + (noSco ? 1 : 0)" in DBT and "' noSco' + (noSco ? 1 : 0)" in DBT)
check('diagBuildText — noSco 는 Native noSco 우선 · 없으면 화면 상태(dialogOn && earbudConnected) 폴백',
      'var noSco = (nd.noSco != null) ? !!nd.noSco : !!(st().dialogOn && earbudConnected());' in DBT)
check('lastAutoStereo 상태 · resetState 초기화 · api.syncAutoStereo 노출',
      'var lastAutoStereo = false;' in V318 and 'lastAutoStereo = false;' in V318.split('resetState: function(){')[1][:220]
      and 'syncAutoStereo: syncAutoStereo,' in V318)
check('v322 #v322Diag 진단 칩 유지 — CSS · 탭 복사 · paste/cue/stereo/pause 표시 그대로',
      '#v322Diag{position:fixed;' in V318 and "chip.id = 'v322Diag'" in V318 and 'diagCopyText();' in V318
      and "cueTxt = 'cue#' + cueN" in DBT and "stTxt = (stg.ok == null) ? 'stereo -'" in DBT)

# ======================================================================
print('\n[⑤ quickjs 실동작 — 자동 모드 진입/유지/종료 setAutoStereoMode · btKeep 선행 · noSco 문구]')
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
  setBluetoothKeep: function(on){ __bcalls.push(['setBluetoothKeep', !!on]); return true; },
  setAutoStereoMode: function(on){ __bcalls.push(['setAutoStereoMode', !!on]); return true; },
  speak: function(t, lg){ return ''; }, stopSpeaking: function(){}, cancelListening: function(){ return true; },
  setSilenceMs: function(){}, savePref: function(){}, loadAllPrefs: function(){ return '{}'; }, removePref: function(){},
  isBluetoothHeadphoneOn: function(){ return !!window.__route.a2dp; }
};
'''


def make_ctx(route_json, diag=None, with_stereo=True):
    ctx = quickjs.Context()
    ctx.eval(BASE_STUB)
    ctx.eval("window.__route = %s;" % route_json)
    ctx.eval("window.__diag = %s;" % (json.dumps(diag) if diag is not None else 'null'))
    ctx.eval(BRIDGE_STUB)
    ctx.eval(NATIVE)
    ctx.eval(DOM_STUB)
    ctx.eval("localStorage.setItem('jb318_tier','pro');")
    if with_stereo:
        ctx.eval(V318)
    return ctx


DIAG_323 = {
    'v': 323, 'route': 'A2DP', 'a2dp': True, 'wired': False, 'ble': False, 'sco': False, 'bt': True,
    'commDev': -1, 'mode': 0, 'scoOn': False, 'noSco': True, 'earM': True, 'btMic': True,
    'cue': {}, 'cueCount': 0, 'stereo': {}, 'pauseMs': -1,
}

# --- 1) 자동 모드 진입 → btKeep(false) → setAutoStereoMode(true) 1회 · noSco1 문구 · 종료 시 false ---
ctx = make_ctx("{route:'A2DP',a2dp:true,wired:false,ble:false,sco:false,bt:true}", DIAG_323)
r = json.loads(ctx.eval("""(() => {
  window.v318.setNow(100000);
  __st.dialogOn = true; __st.listenLang = 'ko'; __st.sl = 'ko'; __st.tl = 'en'; __st.pair = ['ko','en']; __st.speaking = false;
  __bcalls.length = 0;
  window.v318.tick(); window.v318.tick();
  var chip = document.getElementById('v322Diag');
  var on = { calls: __bcalls.filter(function(c){ return c[0] === 'setBluetoothKeep' || c[0] === 'setAutoStereoMode'; }), txt: chip.textContent, disp: chip.style.display };
  /* 유지 — tick 반복해도 중복 호출 없음 */
  window.v318.tick(); window.v318.tick();
  var keep = __bcalls.filter(function(c){ return c[0] === 'setAutoStereoMode'; }).map(function(c){ return c[1]; });
  /* 자동 모드 끄기 → setAutoStereoMode(false) 1회 · 칩 숨김 */
  __st.dialogOn = false; window.v318.tick();
  var off = { calls: __bcalls.filter(function(c){ return c[0] === 'setAutoStereoMode'; }).map(function(c){ return c[1]; }), disp: document.getElementById('v322Diag').style.display };
  /* 다시 켜기 → true 한 번 더 */
  __st.dialogOn = true; window.v318.tick();
  var again = __bcalls.filter(function(c){ return c[0] === 'setAutoStereoMode'; }).map(function(c){ return c[1]; });
  return JSON.stringify({ version: window.v318.version, on: on, keep: keep, off: off, again: again });
})()"""))
check('quickjs: 부팅 후 자동 모드 진입 tick → setAutoStereoMode(true) 1회 · btKeep(false) 가 그보다 먼저 호출',
      r['version'] == 336 and r['on']['calls'] == [['setBluetoothKeep', False], ['setAutoStereoMode', True]],
      str(r['on']['calls']))
check('quickjs: 자동 모드 유지 tick 반복 → setAutoStereoMode 중복 호출 없음 ([true] 1개)', r['keep'] == [True], str(r['keep']))
check('quickjs: 자동 모드 종료 → setAutoStereoMode(false) · #v322Diag 숨김', r['off']['calls'] == [True, False] and r['off']['disp'] == 'none', str(r['off']))
check('quickjs: 자동 모드 재진입 → setAutoStereoMode(true) 다시 1회', r['again'] == [True, False, True], str(r['again']))
check('quickjs: 진단 칩 v325 문구 — route=A2DP a2dp1 sco0 w0 ble0 em1 bm1 noSco1 | commDev=-1 mode=0 scoOn0',
      'v336 route=A2DP a2dp1 sco0 w0 ble0 em1 bm1 noSco1 | commDev=-1 mode=0 scoOn0' in r['on']['txt'], r['on']['txt'][:140])

# --- 2) Native noSco=false → noSco0 / 옛 APK(필드 없음) → JS lastAutoStereo 폴백 ---
d0 = dict(DIAG_323); d0['noSco'] = False
ctx2 = make_ctx("{route:'A2DP',a2dp:true,wired:false,ble:false,sco:false,bt:true}", d0)
r2 = json.loads(ctx2.eval("""(() => {
  window.v318.setNow(100000);
  __st.dialogOn = true; window.v318.tick();
  var t0 = document.getElementById('v322Diag').textContent;
  window.__diag = { v:323, route:'A2DP', a2dp:true, sco:false, wired:false, ble:false, commDev:7, mode:3, scoOn:true };
  window.v318.paintDiag(true);
  var t1 = document.getElementById('v322Diag').textContent;
  return JSON.stringify({ t0: t0, t1: t1 });
})()"""))
check('quickjs: Native noSco=false → noSco0 표시', 'v336 route=A2DP a2dp1 sco0 w0 ble0 em1 bm1 noSco0 | ' in r2['t0'], r2['t0'][:140])
check('quickjs: 옛 APK(noSco 필드 없음) → JS lastAutoStereo 폴백으로 noSco1 · commDev=7 mode=3 scoOn1 그대로 표시',
      'em- bm- noSco1 | commDev=7 mode=3 scoOn1' in r2['t1'], r2['t1'][:160])

# --- 3) 이어폰 없음(SPEAKER) + 자동 모드 → setAutoStereoMode(true) 호출 없음 · noSco0 ---
ctx3 = make_ctx("{route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:true}", dict(DIAG_323, route='SPEAKER', a2dp=False, noSco=False))
r3 = json.loads(ctx3.eval("""(() => {
  window.v318.setNow(100000);
  __st.dialogOn = true; __bcalls.length = 0; window.v318.tick();
  var calls = __bcalls.filter(function(c){ return c[0] === 'setAutoStereoMode' || c[0] === 'setBluetoothKeep'; });
  var txt = document.getElementById('v322Diag').textContent;
  return JSON.stringify({ calls: calls, txt: txt });
})()"""))
check('quickjs: 이어폰 미연결 자동 모드 → setAutoStereoMode 미호출 · 칩 noSco0',
      r3['calls'] == [] and 'v336 route=SPEAKER a2dp0 sco0 w0 ble0 em1 bm1 noSco0 | ' in r3['txt'], str(r3['calls']) + ' ' + r3['txt'][:120])

# --- 4) 이어폰 연결(유선/WIRED) 자동 모드 → setAutoStereoMode(true) ---
ctx4 = make_ctx("{route:'WIRED',a2dp:false,wired:true,ble:false,sco:false,bt:true}", None)
r4 = json.loads(ctx4.eval("""(() => {
  window.v318.setNow(100000);
  __st.dialogOn = true; __bcalls.length = 0; window.v318.tick(); window.v318.tick();
  var calls = __bcalls.filter(function(c){ return c[0] === 'setAutoStereoMode' || c[0] === 'setBluetoothKeep'; });
  var txt = document.getElementById('v322Diag').textContent;
  return JSON.stringify({ calls: calls, txt: txt });
})()"""))
check('quickjs: 유선 이어폰(WIRED) 자동 모드 → btKeep(false)+setAutoStereoMode(true) · 옛 APK 폴백 noSco1',
      r4['calls'] == [['setBluetoothKeep', False], ['setAutoStereoMode', True]] and 'em- bm- noSco1' in r4['txt'], str(r4['calls']) + ' ' + r4['txt'][:120])

# --- 5) dialogLabel v323 블록 단독 실행 — 이어폰 연결/미연결/Off ---
m = re.search(r"(/\* v323 🎧.*?catch\(eAS323\)\{\})", DLG, re.S)
SNIP = m.group(1) if m else ''
check('dialogLabel 에서 v323 try/catch 블록 추출', bool(SNIP) and 'Native.setAutoStereoMode(__as323)' in SNIP, str(len(SNIP)))
ctx5 = quickjs.Context()
ctx5.eval("var __out = {}; var __asCalls = []; var __btCalls = []; function btKeep(v){ __btCalls.push(v); return v; }")
ctx5.eval("var Native = { setAutoStereoMode: function(v){ __asCalls.push(v); return true; } };")
ctx5.eval("var __ctx = { conn:true, dialogOn:true }; var window = { v318: { earbudConnected: function(){ return __ctx.conn; } } };")
ctx5.eval("function runDlg(dlg, conn){ var dialogOn = dlg; __ctx.dialogOn = dlg; __ctx.conn = conn; var __as323; " + SNIP + " }")
r5 = json.loads(ctx5.eval("""(() => {
  var out = {};
  __asCalls.length = 0; __btCalls.length = 0; runDlg(true, true); out.autoConn = { as: __asCalls.slice(), bt: __btCalls.slice() };
  /* v325: 같은 상태로 반복 호출 → setAutoStereoMode 다시 안 불림 (라우트 흔들림 방지) */
  __asCalls.length = 0; __btCalls.length = 0; runDlg(true, true); out.sameAgain = { as: __asCalls.slice(), bt: __btCalls.slice() };
  __asCalls.length = 0; __btCalls.length = 0; runDlg(true, false); out.autoNoConn = { as: __asCalls.slice(), bt: __btCalls.slice() };
  __asCalls.length = 0; __btCalls.length = 0; runDlg(false, true); out.off = { as: __asCalls.slice(), bt: __btCalls.slice() };
  return JSON.stringify(out);
})()"""))
check('quickjs dialogLabel 블록: 자동 모드 + 이어폰 → btKeep(false) 먼저 · setAutoStereoMode(true)',
      r5['autoConn']['as'] == [True] and r5['autoConn']['bt'] == [False], str(r5['autoConn']))
check('quickjs dialogLabel 블록 v325: 같은 상태(자동모드+이어폰) 반복 호출 → setAutoStereoMode 다시 호출 안 함 (변화 가드)',
      r5['sameAgain']['as'] == [] and r5['sameAgain']['bt'] == [], str(r5['sameAgain']))
check('quickjs dialogLabel 블록: 자동 모드 + 이어폰 없음 → setAutoStereoMode(false) · btKeep 미호출',
      r5['autoNoConn']['as'] == [False] and r5['autoNoConn']['bt'] == [], str(r5['autoNoConn']))
check('quickjs dialogLabel 블록: 그 뒤 자동 모드 꺼짐(false 유지) → 중복 호출 없음 · btKeep 미호출',
      r5['off']['as'] == [] and r5['off']['bt'] == [], str(r5['off']))
# v325: 모듈이 있으면 syncAutoStereo({dialogOn}) 위임 (모듈 lastAutoStereo 가드)
ctx6 = quickjs.Context()
ctx6.eval("var __out = {}; var __asCalls = []; var __btCalls = []; function btKeep(v){ __btCalls.push(v); return v; }")
ctx6.eval("var Native = { setAutoStereoMode: function(v){ __asCalls.push(v); return true; } };")
ctx6.eval("var __sync = []; var __ctx = { conn:true, dialogOn:true }; var window = { v318: { earbudConnected: function(){ return __ctx.conn; }, syncAutoStereo: function(s){ __sync.push(s.dialogOn); return true; } } };")
ctx6.eval("function runDlg6(dlg, conn){ var dialogOn = dlg; __ctx.dialogOn = dlg; __ctx.conn = conn; var __as323; " + SNIP + " }")
r6 = json.loads(ctx6.eval("""(() => { runDlg6(true, true); runDlg6(false, false); return JSON.stringify({ sync: __sync.slice(), as: __asCalls.slice(), bt: __btCalls.slice() }); })()"""))
check('quickjs dialogLabel v325: 모듈 있으면 syncAutoStereo({dialogOn:true/false}) 에 위임 · Native 직접 호출 0',
      r6['sync'] == [True, False] and r6['as'] == [] and r6['bt'] == [], str(r6))


# ======================================================================
print('\n[⑥ 잔존 플래그(earphoneMode=true && earphoneBtMicTest=true) + autoStereoNoSco=true 정책 모델]')
# ======================================================================
check('정적: setAutoStereoMode(on=true) 는 !earScoKeep() 없이 releaseBluetoothMic(force = true) + clearCommAudioForStereo()',
      'if (on) {' in SAM and '!earScoKeep()' not in SAM
      and 0 < SAM.find('if (on) {') < SAM.find('releaseBluetoothMic(force = true)') < SAM.find('clearCommAudioForStereo()'))
check('정적: canUseBluetoothMic·acquireBluetoothMic 가드에 !earScoKeep() 조건 없음 (autoStereoNoSco 단독 최우선)',
      'if (autoStereoNoSco) { btColdStart = false; return false }' in CAN
      and 'if (autoStereoNoSco) {' in ACQ and 'autoStereoNoSco && !earScoKeep()' not in KT)
check('정적: beginListen autoNoScoNow = autoStereoNoSco (단독) · waitForBluetoothCommLink 스킵 조건',
      'val autoNoScoNow = autoStereoNoSco\n' in KT and 'if (!autoNoScoNow && btColdStart && WhisperSpeech.bluetoothMic) {' in KT)

# Kotlin v323 정책 미러 — earScoKeep / canUseBluetoothMic / acquireBluetoothMic / setAutoStereoMode / releaseBluetoothMic / clearCommAudioForStereo
POLICY = r"""
function mkPolicy(f){
  f = f || {};
  var am = { commDev: (f.commDev != null) ? f.commDev : 7, mode: (f.mode != null) ? f.mode : 3, scoOn: (f.scoOn != null) ? f.scoOn : true };
  var st = { autoStereoNoSco: !!f.auto, earphoneMode: !!f.earM, earphoneBtMicTest: !!f.btMic, scoBlockedUntil: f.blocked ? 9e15 : 0,
             bt: f.bt !== false, btColdStart: false, btKeepSession: !!f.keep, btSessionActive: true, bluetoothMic: true,
             releaseCalls: 0, clearCalls: 0, releaseArgs: [] };
  function scoBlockedNow(){ return st.scoBlockedUntil > 1000; }
  function earScoKeep(){ if (st.autoStereoNoSco) return false; return st.earphoneMode && st.earphoneBtMicTest && !scoBlockedNow() && st.bt; }
  function clearComm(){ if (st.btKeepSession || earScoKeep()) return false; if (!(am.commDev === 7 || am.mode === 3)) return false; am.commDev = -1; am.mode = 0; am.scoOn = false; st.clearCalls++; return true; }
  function release(force){ st.releaseCalls++; st.releaseArgs.push(!!force); if (!force && (st.btKeepSession || earScoKeep())) return false; st.btSessionActive = false; st.bluetoothMic = false; am.commDev = -1; am.mode = 0; am.scoOn = false; return true; }
  function canUse(){ if (st.autoStereoNoSco) { st.btColdStart = false; return false; } return true; }
  function acquire(){ st.btColdStart = false; if (st.autoStereoNoSco) { st.bluetoothMic = false; release(true); return false; } return true; }
  function setAuto(on){ st.autoStereoNoSco = !!on; if (on) { st.btColdStart = false; st.bluetoothMic = false; release(true); clearComm(); } return true; }
  return { st:st, am:am, earScoKeep:earScoKeep, canUse:canUse, acquire:acquire, setAuto:setAuto, release:release, clearComm:clearComm };
}
"""
ctxp = quickjs.Context()
ctxp.eval(POLICY)
rp = json.loads(ctxp.eval("""(() => {
  var out = {};
  /* A. 잔존 earphoneMode=true && earphoneBtMicTest=true + autoStereoNoSco=true — SCO 라우팅이 열려 있던 상태 */
  var p = mkPolicy({ auto:true, earM:true, btMic:true, commDev:7, mode:3, scoOn:true });
  out.a = { keep: p.earScoKeep(), canUse: p.canUse(), cold: p.st.btColdStart };
  out.acq = { ret: p.acquire(), cold: p.st.btColdStart, mic: p.st.bluetoothMic, commDev: p.am.commDev, mode: p.am.mode, scoOn: p.am.scoOn, rel: p.st.releaseArgs.slice() };
  /* B. setAutoStereoMode(true) 진입 즉시 정리 — 잔존 플래그가 있어도 mode=0 · commDev=-1 · scoOn=false */
  var p2 = mkPolicy({ auto:false, earM:true, btMic:true, commDev:7, mode:3, scoOn:true });
  var keepBefore = p2.earScoKeep();
  p2.setAuto(true);
  out.b = { keepBefore: keepBefore, keepAfter: p2.earScoKeep(), commDev: p2.am.commDev, mode: p2.am.mode, scoOn: p2.am.scoOn, rel: p2.st.releaseArgs.slice(), clears: p2.st.clearCalls };
  /* C. btKeepSession=true 가 남아 있어도 force 해제로 mode=0 정리 */
  var p3 = mkPolicy({ auto:false, earM:true, btMic:true, commDev:7, mode:3, scoOn:true, keep:true });
  p3.setAuto(true);
  out.c = { commDev: p3.am.commDev, mode: p3.am.mode, scoOn: p3.am.scoOn, rel: p3.st.releaseArgs.slice() };
  /* D. 핸즈프리 주머니 모드(자동 모드 아님: auto=false) — 기존 동작 그대로 SCO 유지 */
  var p4 = mkPolicy({ auto:false, earM:true, btMic:true });
  out.d = { keep: p4.earScoKeep(), canUse: p4.canUse(), acq: p4.acquire() };
  /* E. 자동 모드 종료(false) — 이후 주머니 모드는 다시 SCO 유지 가능 */
  var p5 = mkPolicy({ auto:true, earM:true, btMic:true });
  p5.setAuto(false);
  out.e = { auto: p5.st.autoStereoNoSco, keep: p5.earScoKeep() };
  return JSON.stringify(out);
})()"""))
check('A. 잔존 earM=true·btMic=true + autoStereoNoSco=true → earScoKeep()=false · canUseBluetoothMic()=false · btColdStart=false',
      rp['a']['keep'] is False and rp['a']['canUse'] is False and rp['a']['cold'] is False, str(rp['a']))
check('A. acquireBluetoothMic() 즉시 return false · releaseBluetoothMic(force=true) · bluetoothMic=false · mode=0 · commDev≠7 · scoOn=false',
      rp['acq']['ret'] is False and rp['acq']['cold'] is False and rp['acq']['mic'] is False
      and rp['acq']['commDev'] == -1 and rp['acq']['mode'] == 0 and rp['acq']['scoOn'] is False and rp['acq']['rel'] == [True], str(rp['acq']))
check('B. setAutoStereoMode(true) 진입 즉시 정리 — 잔존 플래그로 earScoKeep() 이 true 였어도 mode=0 · commDev=-1 · scoOn=false · force 해제 1회',
      rp['b']['keepBefore'] is True and rp['b']['keepAfter'] is False and rp['b']['commDev'] == -1
      and rp['b']['mode'] == 0 and rp['b']['scoOn'] is False and rp['b']['rel'] == [True], str(rp['b']))
check('C. btKeepSession=true 잔재가 있어도 force 해제가 mode=0 · commDev=-1 · scoOn=false 로 강제 정리',
      rp['c']['commDev'] == -1 and rp['c']['mode'] == 0 and rp['c']['scoOn'] is False and rp['c']['rel'] == [True], str(rp['c']))
check('D. 핸즈프리 주머니 모드(auto=false · earM=true · btMic=true) — 기존 SCO 유지 동작 그대로 (earScoKeep=true · acquire=true)',
      rp['d']['keep'] is True and rp['d']['canUse'] is True and rp['d']['acq'] is True, str(rp['d']))
check('E. 자동 모드 종료(setAutoStereoMode(false)) → autoStereoNoSco=false · 주머니 모드 earScoKeep() 다시 true',
      rp['e']['auto'] is False and rp['e']['keep'] is True, str(rp['e']))

print('\n' + '=' * 70)
if fails:
    print('FAILED %d / %d:' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('v323 %d개 검사 전부 통과 ✅' % checks[0])
print('ALL_PASS')
