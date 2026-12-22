# -*- coding: utf-8 -*-
"""v319 검사 — June bee v319 (1.0.130 / versionCode 330) P0 브리지 · P1 레이아웃 핫픽스

  ① 버전 319 / 1.0.130 · v319 공지 7개 국어 맨 위 · 자산 SHA · esprima · index 4.29MB 이하
  ② index.html Native 래퍼 3개 배선 (정적) — playTurnCueSide · getAudioRoute · setAutoMediaSession
  ③ quickjs 실제 Native 래퍼 표면 (index.html 의 Native IIFE 를 그대로 실행)
       · 새 AndroidBridge 메서드가 있으면 그대로 호출 (playTurnCueSide · getAudioRoute · setAutoMediaSession)
       · 옛 APK 처럼 메서드가 없으면 폴백 (playTurnCue)
  ④ quickjs 실제 Native 표면 위에 modules/v318-stereo-tier.js 를 얹어 실동작
       · 부팅 직후 getAudioRoute() 로 유선(WIRED) 이어폰 인식 → earbudConnected() true
       · 자동모드 시작 → 차례 쪽 귀 띵이 B.playTurnCueSide 로 실제 전달
       · 자동모드 MediaSession → B.setAutoMediaSession(true) 로 실제 전달
  ⑤ P1 레이아웃 — .dlgrow 4버튼 2줄 정렬 CSS · v318dlgrow/v318active 토글 (quickjs 실동작 포함)

  python3 tests/v319_bridge_layout_fix.py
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


def native_block():
    i = html.index('(function(){\n  var B = window.AndroidBridge;')
    j = html.index('\n})();', i) + len('\n})();')
    return html[i:j]


NATIVE = native_block()

# ======================================================================
print('\n[① 버전 319 / 1.0.130 · v319 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
check('build.gradle.kts versionCode 330 · versionName "1.0.130"',
      re.search(r'versionCode\s*=\s*330\b', GRADLE_TXT) is not None and 'versionName = "1.0.130"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.130 푸터 2곳 · V265_VERSION/V265_VERSION_CODE 319 · 폴백 1.0.130 · 1.0.118 잔존 0',
      html.count('June bee Version 1.0.130') == 2
      and "var V265_VERSION = '1.0.' + '130', V265_VERSION_CODE = 330;" in html
      and "ver = '1.0.' + '130'" in html
      and '1.0.118' not in html)
check('v160-i18n appVersion 7개 국어 1.0.130 · 1.0.118 잔존 0',
      V160.count('June bee Version 1.0.130') == 7 and '1.0.118' not in V160)
check('v318-stereo-tier.js 버전 상수 version: 320', 'version: 330,' in V318 and 'version: 318,' not in V318)
check('v320·v319 공지 카드 7개 국어 noticeBody 맨 위 · v318 아래',
      NOTICES.count('✨ June bee v319 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v330 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v321 업데이트') < NOTICES.find('✨ June bee v320 업데이트') < NOTICES.find('✨ June bee v319 업데이트'))
cards = re.findall(r'✨ June bee v319 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v319 공지 — 비한국어 6개 국어 한글 0건', len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v319 공지 한국어 — L/R 스테레오 배선 · 이어폰 버튼 재개 · 유선 인식 · 자동 대화 줄 2줄 정리',
      len(cards) == 7 and all(k in cards[0] for k in ['L/R 스테레오', '이어폰 버튼', '유선', '자동 대화 줄', '둘째 줄']))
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
print('\n[② index.html Native 래퍼 3개 배선 (정적)]')
# ======================================================================
check('v325 모노 — Native.playTurnCueSide 제거 · pauseBegin/pauseEnd/playSpeakCue/stopVoiceClip/preloadVoiceClips 래퍼',
      'Native.playTurnCueSide' not in NATIVE
      and 'Native.pauseBegin = function(lang, withEar){' in NATIVE and '!!B.pauseBegin(' in NATIVE
      and 'Native.pauseEnd = function(){' in NATIVE and 'Native.playSpeakCue = function(lang){' in NATIVE
      and 'Number(B.playSpeakCue(' in NATIVE and 'Native.stopVoiceClip = function(){' in NATIVE
      and 'Native.preloadVoiceClips = function(){' in NATIVE)
check('Native.getAudioRoute = function() — B.getAudioRoute() String 반환 · 없으면 ""',
      'Native.getAudioRoute = function(){' in NATIVE
      and "typeof B.getAudioRoute === 'function') return String(B.getAudioRoute() || '');" in NATIVE
      and "return '';" in NATIVE)
check('Native.setAutoMediaSession = function(on) — 가드 + !!B.setAutoMediaSession(!!on) · 없으면 false',
      'Native.setAutoMediaSession = function(on){' in NATIVE
      and "typeof B.setAutoMediaSession === 'function') return !!B.setAutoMediaSession(!!on);" in NATIVE)
check('배선 위치 — Native.playTurnCue 뒤 · pauseBegin/playSpeakCue 래퍼 · 사진 글자 인식 앞 · window.AndroidNative = Native 유지',
      NATIVE.find('Native.playTurnCue = function(kind)') < NATIVE.find('Native.pauseBegin = function(lang, withEar){')
      < NATIVE.find('Native.playSpeakCue = function(lang){')
      < NATIVE.find('/* ---------- 사진 글자 인식 (ML Kit) ---------- */')
      and 'window.AndroidNative = Native;' in NATIVE)
check('modules/v318-stereo-tier.js 가 부르는 이름과 일치 — AndroidNative.pauseBegin · playSpeakCue · getAudioRoute · setAutoMediaSession',
      all(k in V318 for k in ['A.pauseBegin(', 'A.playSpeakCue(lc)', 'A.getAudioRoute()', 'A.setAutoMediaSession(want)']))
check('Kotlin JsBridge 3개 @JavascriptInterface — playTurnCueSide · getAudioRoute · setAutoMediaSession',
      'fun playTurnCueSide(kind: String, side: String): Boolean' in open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'), encoding='utf-8').read()
      and 'fun getAudioRoute(): String' in open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'), encoding='utf-8').read()
      and 'fun setAutoMediaSession(on: Boolean): Boolean' in open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'), encoding='utf-8').read())

# ======================================================================
print('\n[③ quickjs 실제 Native 래퍼 표면 (index.html Native IIFE 그대로 실행)]')
# ======================================================================
BASE_STUB = r'''
var window = globalThis;
function setTimeout(fn, ms){ return 1; } function clearTimeout(){}
function setInterval(){ return 1; } function clearInterval(){}
window.addEventListener = function(){};
window.removeEventListener = function(){};
var localStorage = { _d:{}, getItem:function(k){ return this._d[k]===undefined?null:this._d[k]; }, setItem:function(k,v){ this._d[k]=String(v); }, removeItem:function(k){ delete this._d[k]; } };
window.localStorage = localStorage;
var document = {
  readyState:'complete',
  addEventListener:function(){},
  getElementById:function(id){ return (window.__els && window.__els[id]) || null; },
  createElement:function(tag){ return { tagName:tag, id:'', textContent:'', style:{}, classList:{ _s:{}, add:function(c){this._s[c]=1;}, remove:function(c){delete this._s[c];}, contains:function(c){return !!this._s[c];} }, appendChild:function(){}, setAttribute:function(){} }; },
  body:{ appendChild:function(){} }, head:{ appendChild:function(){} }, documentElement:{ style:{ setProperty:function(){} } }
};
var navigator = { userAgent:'TranslatorVoiceApp/1.0', clipboard:{} };
var location = { hostname:'appassets.androidplatform.net' };
var __bcalls = [];
window.__bcalls = __bcalls;
'''


def run_real_native(with_new_bridge):
    ctx = quickjs.Context()
    ctx.eval(BASE_STUB)
    bjs = r'''
window.AndroidBridge = {
  ping: function(){ return 'ok'; },
  ttsAvailable: function(){ return true; },
  speechAvailable: function(){ return true; },
  translateAvailable: function(){ return true; },
  playTurnCue: function(k){ __bcalls.push(['playTurnCue', String(k)]); return true; },
  speakStereo: function(t, lg, l, r){ __bcalls.push(['speakStereo', String(t).slice(0,8), String(lg), Number(l), Number(r)]); return 'sid' + (__bcalls.length); },
  speak: function(t, lg){ return ''; },
  stopSpeaking: function(){}, cancelListening: function(){ return true; },
  setSilenceMs: function(){}, savePref: function(){}, loadAllPrefs: function(){ return '{}'; }, removePref: function(){},
  isBluetoothHeadphoneOn: function(){ return false; }
};
'''
    if with_new_bridge:
        bjs += r'''
window.AndroidBridge.pauseBegin = function(l, e){ __bcalls.push(['pauseBegin', String(l), !!e]); return true; };
window.AndroidBridge.pauseEnd = function(){ __bcalls.push(['pauseEnd']); return true; };
window.AndroidBridge.playSpeakCue = function(l){ __bcalls.push(['playSpeakCue', String(l)]); return 440; };
window.AndroidBridge.stopVoiceClip = function(){ __bcalls.push(['stopVoiceClip']); return true; };
window.AndroidBridge.preloadVoiceClips = function(){ __bcalls.push(['preloadVoiceClips']); return true; };
window.AndroidBridge.getAudioRoute = function(){ return JSON.stringify({route:'WIRED', a2dp:false, wired:true, ble:false, sco:false, bt:false}); };
window.AndroidBridge.setAutoMediaSession = function(on){ __bcalls.push(['setAutoMediaSession', !!on]); return true; };
'''
    ctx.eval(bjs)
    ctx.eval(NATIVE)
    return ctx


ctx = run_real_native(True)
r = json.loads(ctx.eval("""JSON.stringify({
  cue325: typeof window.AndroidNative.playSpeakCue,
  pause: typeof window.AndroidNative.pauseBegin,
  side: typeof window.AndroidNative.playTurnCueSide,
  route: typeof window.AndroidNative.getAudioRoute,
  media: typeof window.AndroidNative.setAutoMediaSession,
  cue: typeof window.AndroidNative.playTurnCue,
  ok: window.AndroidNative.ok
})"""))
check('실제 Native 표면 — playSpeakCue · pauseBegin · getAudioRoute · setAutoMediaSession 모두 function (playTurnCueSide 없음 · ok=true)',
      r['cue325'] == 'function' and r['pause'] == 'function' and r['route'] == 'function' and r['media'] == 'function'
      and r['cue'] == 'function' and r['side'] == 'undefined' and r['ok'] is True, str(r))
r = json.loads(ctx.eval("""(() => {
  __bcalls.length = 0;
  var a = window.AndroidNative.playSpeakCue('ko');
  var p = window.AndroidNative.pauseBegin('ko', true);
  var b = window.AndroidNative.getAudioRoute();
  var c = window.AndroidNative.setAutoMediaSession(1);
  var d = window.AndroidNative.setAutoMediaSession(0);
  return JSON.stringify({a:a, p:p, b:b, c:c, d:d, calls:__bcalls.slice()});
})()"""))
check('실제 Native 호출 → AndroidBridge 로 전달 (playSpeakCue ko → 440 · pauseBegin ko,true · getAudioRoute WIRED JSON · setAutoMediaSession true/false)',
      r['a'] == 440 and r['p'] is True and '"route":"WIRED"' in r['b'] and r['c'] is True and r['d'] is True
      and r['calls'] == [['playSpeakCue', 'ko'], ['pauseBegin', 'ko', True], ['setAutoMediaSession', True], ['setAutoMediaSession', False]], str(r))

ctx_old = run_real_native(False)
r = json.loads(ctx_old.eval("""(() => {
  __bcalls.length = 0;
  var a = window.AndroidNative.playSpeakCue('ko');
  var p = window.AndroidNative.pauseBegin('ko', true);
  var b = window.AndroidNative.getAudioRoute();
  var c = window.AndroidNative.setAutoMediaSession(true);
  return JSON.stringify({a:a, p:p, b:b, c:c, calls:__bcalls.slice()});
})()"""))
check('옛 APK 폴백 — playSpeakCue 0(TTS 폴백) · pauseBegin false · getAudioRoute "" · setAutoMediaSession false',
      r['a'] == 0 and r['p'] is False and r['b'] == '' and r['c'] is False and r['calls'] == [], str(r))

# ======================================================================
print('\n[④ quickjs 실제 Native 표면 위에서 v318 모듈 실동작 — 부팅 WIRED 인식 · 띵/MediaSession 전달]')
# ======================================================================
DOM_STUB = r'''
var __els = {}; var __created = [];
function __mkEl(id){
  var e = { id:id||'', textContent:'', hidden:false, className:'', style:{}, title:'', attrs:{}, children:[],
    classList:{ _s:{}, add:function(c){this._s[c]=1;}, remove:function(c){delete this._s[c];}, contains:function(c){return !!this._s[c];}, toggle:function(c,v){ if(v===undefined) v=!this._s[c]; if(v) this._s[c]=1; else delete this._s[c]; return !!this._s[c]; } },
    listeners:{}, addEventListener:function(ev,fn){ this.listeners[ev]=fn; },
    setAttribute:function(k,v){ this.attrs[k]=String(v); }, getAttribute:function(k){ return this.attrs[k]; },
    appendChild:function(n){ this.children.push(n); n.parentNode=this; return n; },
    insertBefore:function(n){ this.children.push(n); n.parentNode=this; return n; },
    nextSibling:null, parentNode:null
  };
  __created.push(e);
  return e;
}
__els['dialogBtn'] = __mkEl('dialogBtn'); __els['dialogBtn'].parentNode = __mkEl('dlgrow');
__els['dialogSwitch'] = __mkEl('dialogSwitch'); __els['dialogSwitch'].parentNode = __els['dialogBtn'].parentNode;
__els['srcLabel'] = __mkEl('srcLabel'); __els['tgtLabel'] = __mkEl('tgtLabel'); __els['inTurnLang'] = __mkEl('inTurnLang');
__els['v265CallCell'] = __mkEl('v265CallCell'); __els['v265CallBtn'] = __mkEl('v265CallBtn');
__els['v276IcoMeet'] = __mkEl('v276IcoMeet');
window.__els = __els;
document.createElement = function(tag){ return __mkEl(''); };
document.getElementById = function(id){ if(__els[id]) return __els[id]; for(var i=0;i<__created.length;i++){ if(__created[i].id===id) return __created[i]; } return null; };
var __st = { dialogOn:false, earOn:false, listenLang:'ko', pair:['ko','en'], sl:'ko', tl:'en', speaking:false };
window.jb318 = {
  st: function(){ return { dialogOn:__st.dialogOn, earOn:__st.earOn, listenLang:__st.listenLang, pair:__st.pair.slice(), sl:__st.sl, tl:__st.tl, speaking:__st.speaking }; },
  dialogStart: function(){ __st.dialogOn = true; }, stopDialog: function(){ __st.dialogOn = false; },
  switchTurnNow: function(){}, v221EarKick: function(){}, v221EarStop: function(){ __st.earOn = false; },
  v221EarStopTimers: function(){}, v221EarStopRecog: function(){}, stopRecog: function(){},
  speakText: function(t,lg,done){ if(done) done(); },
  langSpeak: function(c){ return c==='ko'?'ko-KR':'en-US'; }, langLabel: function(c){ return c==='ko'?'한국어':'영어'; }, toast: function(m){},
  proUnlocked: function(){ return true; }, proModal: function(){ return true; }
};
window.jb222EarphoneSwapTurn = function(){ return true; };
'''
ctx2 = run_real_native(True)
ctx2.eval(DOM_STUB)
ctx2.eval("localStorage.setItem('jb318_tier','pro');")
ctx2.eval(V318)
r = json.loads(ctx2.eval("""JSON.stringify({
  version: window.v318.version,
  route: window.v318.route(),
  earbud: window.v318.earbudConnected(),
  rowCls: document.getElementById('dialogBtn').parentNode.classList.contains('v318dlgrow'),
  active0: document.getElementById('dialogBtn').parentNode.classList.contains('v318active'),
  hasStereo: !!document.getElementById('v318StereoBtn'),
  hasPause: !!document.getElementById('v316PauseBtn')
})"""))
check('부팅 직후 실제 Native.getAudioRoute() → WIRED 인식 · earbudConnected() true · version 321',
      r['version'] == 330 and r['route']['route'] == 'WIRED' and r['earbud'] is True, str(r))
check('v321 부트 버튼 주입 — 별도 #v318StereoBtn 없음 · #v316PauseBtn 만 · .dlgrow 에 v318dlgrow/v318active 클래스 없음',
      r['hasStereo'] is False and r['hasPause'] is True and r['rowCls'] is False and r['active0'] is False, str(r))
r = json.loads(ctx2.eval("""(() => {
  __bcalls.length = 0;
  window.v318.setNow(100000);
  __st.dialogOn = true; __st.listenLang = 'ko'; __st.sl = 'ko'; __st.tl = 'en'; __st.pair = ['ko','en'];
  window.v318.tick();
  return JSON.stringify({
    calls: __bcalls.slice(),
    active: document.getElementById('dialogBtn').parentNode.classList.contains('v318active'),
    stereoOn: window.v318.isStereoOn(),
    pauseHidden: document.getElementById('v316PauseBtn').hidden
  });
})()"""))
check('자동모드 시작 (v325 모노) — L/R 띵 없음 · preloadVoiceClips · MediaSession B.setAutoMediaSession(true) · ⏸ 대기 표시',
      ['setAutoMediaSession', True] in r['calls'] and ['preloadVoiceClips'] in r['calls']
      and not [c for c in r['calls'] if c[0] == 'playTurnCueSide'] and r['active'] is False
      and r['stereoOn'] is False and r['pauseHidden'] is False, str(r))
r = json.loads(ctx2.eval("""(() => {
  __st.dialogOn = false;
  window.v318.tick();
  return JSON.stringify({
    active: document.getElementById('dialogBtn').parentNode.classList.contains('v318active'),
    mediaOff: __bcalls.filter(function(c){ return c[0]==='setAutoMediaSession' && c[1]===false; }).length
  });
})()"""))
check('자동모드 종료 — B.setAutoMediaSession(false) 전달 · v318active 없음',
      r['active'] is False and r['mediaOff'] >= 1, str(r))

# ======================================================================
print('\n[⑤ P1 레이아웃 — v321 .dlgrow 한 줄 정렬 CSS (별도 스테레오 버튼·2줄 강제 래핑 제거)]')
# ======================================================================
check('CSS — v321 별도 스테레오 버튼·2줄 강제 래핑(v318dlgrow/v318active) 제거 · .dlgrow 기본 flex-wrap 없음',
      'v318dlgrow' not in V318 and 'v318active' not in V318
      and '.dlgrow #v318StereoBtn{' not in V318 and 'flex-wrap:wrap' not in V318
      and '.dlgrow{display:flex;gap:8px;margin-top:10px}' in html)
check('ensureButtons/paintButtons — v321 v318dlgrow·v318active 클래스 토글 없음 · ⏸ 대기 버튼 페인트 유지',
      'v318dlgrow' not in V318 and "pb.hidden === active" in V318 and "paintPocketToggle();" in V318)
check('CSS — .dlgrow 한 줄 정렬 유지 (#v316PauseBtn min-width:66px · .dlgswitch 54px · 활성 dialogBtn 압축)',
      '.dlgrow #v316PauseBtn{flex:0 0 auto;min-width:66px;' in V318 and '.dlgswitch{flex:0 0 54px;' in html
      and '.dlgrow #dialogBtn.on{padding:10px 6px;font-size:12px;line-height:1.25}' in V318)

print('\n' + '=' * 70)
if fails:
    print('FAILED %d / %d:' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('v319 %d개 검사 전부 통과 ✅' % checks[0])
print('ALL_PASS')
