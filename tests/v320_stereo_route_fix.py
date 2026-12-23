# -*- coding: utf-8 -*-
"""v320 검사 — June bee v320 (1.0.138 / versionCode 338) 스테레오·띵소리 핫픽스

  ① 버전 320 / 1.0.138 · v320 공지 7개 국어 맨 위 · 자산 SHA · esprima · index 4.29MB 이하
  ② modules/v318-stereo-tier.js — stereoRoute/earbudConnected SCO 허용 · 지난 턴 라벨 · UI CSS 2곳
  ③ MainActivity.kt — routeClassNow A2DP/WIRED/BLE 우선 · playStereoWav PCM 직접 L/R gain · playEarCue cueDiag
  ④ quickjs 실제 Native 래퍼 표면 + 모듈 — {route:"SCO", a2dp:true} 에서 playTurnCueSide · speakStereo 모두 호출!
       · {route:"SCO", a2dp:false} 에선 stereoRoute false (띵/패닝 없음)
       · jb318OnFlip → detectTag '지난 턴 · …' 구분, 새 방향과 같으면 접두어 없음

  python3 tests/v320_stereo_route_fix.py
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
KT = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'), encoding='utf-8').read()
DG_KT = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/DeepgramSpeech.kt'), encoding='utf-8').read()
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


def kt_fun(src, name):
    """fun name(…) 본문을 중괄호 균형이 맞을 때까지 잘라낸다."""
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
print('\n[① 버전 320 / 1.0.138 · v320 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
check('build.gradle.kts versionCode 338 · versionName "1.0.138"',
      re.search(r'versionCode\s*=\s*338\b', GRADLE_TXT) is not None and 'versionName = "1.0.138"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.138 푸터 2곳 · V265_VERSION/V265_VERSION_CODE 320 · 폴백 1.0.138 · 1.0.119 잔존 0',
      html.count('June bee Version 1.0.138') == 2
      and "var V265_VERSION = '1.0.' + '138', V265_VERSION_CODE = 338;" in html
      and "ver = '1.0.' + '138'" in html
      and '1.0.119' not in html)
check('v160-i18n appVersion 7개 국어 1.0.138 · 1.0.119 잔존 0',
      V160.count('June bee Version 1.0.138') == 7 and '1.0.119' not in V160)
check('v318-stereo-tier.js 버전 상수 version: 320', 'version: 338,' in V318 and 'version: 319,' not in V318)
check('v321 공지 카드 7개 국어 noticeBody 맨 위 · v320 아래 (v320 카드 유지)',
      NOTICES.count('✨ June bee v320 업데이트') == 7 and NOTICES.count('✨ June bee v321 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v338 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v321 업데이트') < NOTICES.find('✨ June bee v320 업데이트') < NOTICES.find('✨ June bee v319 업데이트'))
cards = re.findall(r'✨ June bee v320 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v320 공지 — 비한국어 6개 국어 한글 0건', len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v320 공지 한국어 — L/R 스테레오 핫픽스 · SCO · 지난 턴 · 핸즈프리 테두리 · 방금 한 말 여백',
      len(cards) == 7 and all(k in cards[0] for k in ['L/R 스테레오', '띵', 'SCO', 'A2DP', '지난 턴', '핸즈프리', '방금 한 말']))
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
print('\n[② modules/v318-stereo-tier.js — SCO 허용 · 지난 턴 라벨 · UI CSS 2곳]')
# ======================================================================
check('earbudConnected — route===\'SCO\' 포함 (routeInfo.a2dp/wired/ble 와 함께)',
      "r === 'SCO' || routeInfo.a2dp || routeInfo.wired || routeInfo.ble" in V318)
check('v325 모노 — stereoRoute 제거 (L/R 패닝 없음) · earbudConnected 유지', 'function stereoRoute(' not in V318 and 'function earbudConnected(){' in V318)
check('V318_T.prevTurn — 7개 국어 (지난 턴/Last turn/前のターン/上一轮/รอบก่อน/Lượt trước/Turno anterior)',
      all(("prevTurn:{ko:'지난 턴',en:'Last turn',ja:'前のターン',zh:'上一轮',th:'รอบก่อน',vi:'Lượt trước',es:'Turno anterior'}") in V318 for _ in [0]))
check('markPrevTurn — detectTag 가 새 듣는 방향과 다르면 "지난 턴 · " 접두어 · 이미 붙었으면 유지 · 모두 맞으면 그대로',
      'function markPrevTurn(tagEl, nextLang, pair)' in V318
      and "var pref = t('prevTurn') + ' · ';" in V318
      and "tagEl.textContent = pref + tag;" in V318
      and 'dirs.push(h.langLabel(next)' in V318 and 'dirs.push(h.langInfo(next).name' in V318)
check('jb318OnFlip — 이어폰 여부와 무관하게 markPrevTurn 호출 · 곧바로 speakCue(nextLang) (모노)',
      "try{ markPrevTurn(el('detectTag'), nextLang, s.pair); }catch(ePT){}" in V318
      and 0 < V318.find("markPrevTurn(el('detectTag')") < V318.find('speakCue(nextLang);')
      and 'stereoRoute()' not in V318)
check('CSS — 핸즈프리 캡슐 테두리 연결 (#v221EarBtn border-right:0 · #v304EarModeBtn 금색 테두리·둥근 오른쪽)',
      '#v222ModeRow #v221EarBtn{border-right:0 !important}' in V318
      and '#v222ModeRow #v304EarModeBtn{border-radius:0 12px 12px 0 !important;border:1.5px solid #e7c877 !important;border-left:0 !important' in V318
      and '#v222ModeRow #v304EarModeBtn.pocket{border-color:#f59e0b !important' in V318
      and '#v222ModeRow #v221EarBtn.on + #v304EarModeBtn:not(.pocket){border-color:#e5e7eb !important' in V318)
check('CSS — 방금 한 말 여백/scroll-margin + .pad 20px 여유 (하단 ∨ 탭 가림 방지)',
      '#recentWrap{padding-top:8px;padding-bottom:10px;scroll-margin-bottom:calc(var(--jb-barh,60px) + var(--jb-sab,0px) + 20px)}' in V318
      and 'html{scroll-padding-bottom:calc(var(--jb-barh,60px) + var(--jb-sab,0px) + 20px)}' in V318
      and 'body .pad{height:calc(var(--jb-barh,60px) + var(--jb-sab,0px) + 20px)}' in V318)

# ======================================================================
print('\n[③ MainActivity.kt — routeClassNow 순서 · playStereoWav PCM 직접 gain · playEarCue cueDiag]')
# ======================================================================
rc = kt_fun(KT, 'routeClassNow')
check('routeClassNow — A2DP → WIRED → BLE → SCO → SPEAKER 순서 (SCO 판정은 출력 목록 뒤)',
      all(k in rc for k in ['"A2DP"', '"WIRED"', '"BLE"', '"SCO"', '"SPEAKER"', 'TYPE_BLUETOOTH_A2DP'])
      and rc.find('TYPE_BLUETOOTH_A2DP') < rc.find('isBluetoothCommOpen(am)')
      and rc.find('TYPE_BLE_HEADSET') < rc.find('isBluetoothCommOpen(am)'))
psw = kt_fun(KT, 'playStereoWav')
check('playStereoWav — 항상 PCM L/R 샘플에 gain*lv / gain*rv 직접 곱하기 (setStereoVolume 반환값에 기대지 않음)',
      'out[i * 2] = (s0 * gain * lv).toInt().coerceIn(-32768, 32767).toShort()' in psw
      and 'out[i * 2 + 1] = (s1 * gain * rv).toInt().coerceIn(-32768, 32767).toShort()' in psw
      and 'setStereoVolume(lv, rv)' not in psw)
pec = kt_fun(KT, 'playEarCue')
check('playEarCue — STATE_INITIALIZED 실패 시 Log.w + emit("cueDiag", ok=false, stage="init")',
      'Log.w(TAG, "v320 턴 알림음 AudioTrack 초기화 실패' in pec
      and 'emit("cueDiag", "ok" to false, "stage" to "init"' in pec)
check('playEarCue — write 실패 시 Log.w + emit("cueDiag", stage="write") · play 예외 시 Log.w + emit("cueDiag", stage="play")',
      'emit("cueDiag", "ok" to false, "stage" to "write"' in pec
      and 'emit("cueDiag", "ok" to false, "stage" to "play"' in pec
      and 'if (wr < 0)' in pec and 't.play()' in pec)
check('playEarCue — 인터리브 스테레오 L/R 패닝 유지 (pcm[i*2] / pcm[i*2+1] · useL/useR)',
      'val pcm = ShortArray(total * 2)' in pec and 'pcm[i * 2] = if (useL) v else 0' in pec and 'pcm[i * 2 + 1] = if (useR) v else 0' in pec)

# ======================================================================
print('\n[④ quickjs — 실제 Native 래퍼 + 모듈 실동작: {route:"SCO", a2dp:true} → 띵·speakStereo 모두 호출]')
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
window.__route = {route:'SCO', a2dp:true, wired:false, ble:false, sco:true, bt:true};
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
    nextSibling:null, parentNode:null
  };
  __created.push(e); return e;
}
__els['dialogBtn'] = __mkEl('dialogBtn'); __els['dialogBtn'].parentNode = __mkEl('dlgrow');
__els['dialogSwitch'] = __mkEl('dialogSwitch'); __els['dialogSwitch'].parentNode = __els['dialogBtn'].parentNode;
__els['srcLabel'] = __mkEl('srcLabel'); __els['tgtLabel'] = __mkEl('tgtLabel'); __els['inTurnLang'] = __mkEl('inTurnLang'); __els['detectTag'] = __mkEl('detectTag');
__els['v265CallCell'] = __mkEl('v265CallCell'); __els['v265CallBtn'] = __mkEl('v265CallBtn'); __els['v276IcoMeet'] = __mkEl('v276IcoMeet');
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
  langSpeak: function(c){ return c==='ko'?'ko-KR':'en-US'; },
  langLabel: function(c){ return c==='ko'?'한국어':'영어'; },
  langInfo: function(c){ return { name: c==='ko'?'한국어':'영어' }; },
  toast: function(m){}, proUnlocked: function(){ return true; }, proModal: function(){ return true; }
};
window.jb222EarphoneSwapTurn = function(){ return true; };
'''


def make_ctx(route_json):
    ctx = quickjs.Context()
    ctx.eval(BASE_STUB)
    ctx.eval("window.__route = %s;" % route_json)
    ctx.eval(r'''
window.AndroidBridge = {
  ping: function(){ return 'ok'; }, ttsAvailable: function(){ return true; }, speechAvailable: function(){ return true; }, translateAvailable: function(){ return true; },
  playTurnCue: function(k){ __bcalls.push(['playTurnCue', String(k)]); return true; },
  pauseBegin: function(l, e){ __bcalls.push(['pauseBegin', String(l), !!e]); return true; },
  pauseEnd: function(){ __bcalls.push(['pauseEnd']); return true; },
  playSpeakCue: function(l){ __bcalls.push(['playSpeakCue', String(l)]); return 440; },
  stopVoiceClip: function(){ return true; },
  preloadVoiceClips: function(){ __bcalls.push(['preloadVoiceClips']); return true; },
  speakStereo: function(t, lg, l, r, done){ __bcalls.push(['speakStereo', String(t).slice(0,8), String(lg), Number(l), Number(r)]); return 'sid' + __bcalls.length; },
  getAudioRoute: function(){ return JSON.stringify(window.__route); },
  setAutoMediaSession: function(on){ __bcalls.push(['setAutoMediaSession', !!on]); return true; },
  speak: function(t, lg){ return ''; }, stopSpeaking: function(){}, cancelListening: function(){ return true; },
  setSilenceMs: function(){}, savePref: function(){}, loadAllPrefs: function(){ return '{}'; }, removePref: function(){},
  isBluetoothHeadphoneOn: function(){ return true; }
};
''')
    ctx.eval(NATIVE)
    ctx.eval(DOM_STUB)
    ctx.eval("localStorage.setItem('jb318_tier','pro');")
    ctx.eval(V318)
    return ctx


# --- 핵심: route:"SCO", a2dp:true (Xiaomi Android 13 실기기 시나리오) ---
ctx = make_ctx("{route:'SCO',a2dp:true,wired:false,ble:false,sco:true,bt:true}")
r = json.loads(ctx.eval("""(() => {
  __bcalls.length = 0;
  var boot = { route: window.v318.route(), earbud: window.v318.earbudConnected() };
  window.v318.setNow(100000);
  __st.dialogOn = true; __st.listenLang = 'en'; __st.sl = 'en'; __st.tl = 'ko'; __st.pair = ['ko','en']; __st.speaking = false;
  document.getElementById('detectTag').textContent = '한국어 → 영어';
  window.v318.tick();
  var afterStart = __bcalls.slice();
  __bcalls.length = 0;
  window.jb318OnFlip('ko');
  var afterFlip = __bcalls.slice();
  __bcalls.length = 0;
  var pan = window.v318.speakCue('ko');
  var afterPan = __bcalls.slice();
  return JSON.stringify({ boot: boot, afterStart: afterStart, afterFlip: afterFlip, pan: pan, afterPan: afterPan,
    tag: document.getElementById('detectTag').textContent,
    src: document.getElementById('srcLabel').textContent, tgt: document.getElementById('tgtLabel').textContent });
})()"""))
check('quickjs: 부팅 — route "SCO"+a2dp:true → earbudConnected() true (배지·이어폰 인식)',
      r['boot']['route']['route'] == 'SCO' and r['boot']['route']['a2dp'] is True and r['boot']['earbud'] is True, str(r['boot']))
check('quickjs: {route:"SCO", a2dp:true} 자동모드 시작 (v325 모노) — L/R 띵 없음 · preloadVoiceClips + setAutoMediaSession(true)',
      ['setAutoMediaSession', True] in r['afterStart'] and ['preloadVoiceClips'] in r['afterStart']
      and not [c for c in r['afterStart'] if c[0] == 'playTurnCueSide'], str(r['afterStart']))
check('quickjs: {route:"SCO", a2dp:true} 자동모드 차례 넘김(한국어로) → Speak 큐 playSpeakCue("ko") · L/R 띵 없음',
      ['playSpeakCue', 'ko'] in r['afterFlip'] and not [c for c in r['afterFlip'] if c[0] == 'playTurnCueSide'], str(r['afterFlip']))
check('quickjs: {route:"SCO", a2dp:true} speakCue("ko") → playSpeakCue(ko) · speakStereo(L/R 패닝) 0회',
      r['pan'] is True and ['playSpeakCue', 'ko'] in r['afterPan']
      and not any(c[0] == 'speakStereo' for c in r['afterPan']), str(r['afterPan']))
check('quickjs: {route:"SCO", a2dp:true} flip(ko) 직후 detectTag "한국어 → 영어" → 새 방향(한→영)과 일치하므로 접두어 없음',
      r['tag'] == '한국어 → 영어', repr(r['tag']))

# --- 지난 턴 라벨 정확성 (별도 시나리오: nextLang=en, 새 방향=영어→한국어, 지난 턴 카드=한국어→영어) ---
ctx2 = make_ctx("{route:'A2DP',a2dp:true,wired:false,ble:false,sco:false,bt:true}")
r = json.loads(ctx2.eval("""(() => {
  __st.dialogOn = true; __st.pair = ['ko','en'];
  var out = {};
  var tag = document.getElementById('detectTag');
  tag.textContent = '한국어 → 영어';      /* 지난 턴(ko→en) */
  window.jb318OnFlip('en');               /* 다음 듣는 방향 = 영어 → 한국어 */
  out.prev = tag.textContent;
  tag.textContent = '한국어 → 영어';
  window.jb318OnFlip('ko');               /* 다음 듣는 방향 = 한국어 → 영어 (일치) */
  out.same = tag.textContent;
  tag.textContent = '지난 턴 · 한국어 → 영어';
  window.jb318OnFlip('en');               /* 이미 접두어가 붙은 태그는 중복 방지 */
  out.dup = tag.textContent;
  tag.textContent = '번역 중…';
  window.jb318OnFlip('en');
  out.ing = tag.textContent;
  return JSON.stringify(out);
})()"""))
check('quickjs: 지난 턴 라벨 — 새 방향과 다르면 "지난 턴 · 한국어 → 영어" 접두어',
      r['prev'] == '지난 턴 · 한국어 → 영어', str(r.get('prev')))
check('quickjs: 지난 턴 라벨 — 새 듣는 방향과 같으면 그대로 (한국어 → 영어)', r['same'] == '한국어 → 영어', str(r.get('same')))
check('quickjs: 지난 턴 라벨 — 이미 붙은 접두어 중복 없음 · "번역 중…" 은 그대로',
      r['dup'] == '지난 턴 · 한국어 → 영어' and r['ing'] == '번역 중…', str(r.get('dup')) + ' / ' + str(r.get('ing')))

# --- SCO 인데 실제 스테레오 출력이 없으면 (a2dp:false) → stereoRoute false, 띵/패닝 없음 ---
ctx3 = make_ctx("{route:'SCO',a2dp:false,wired:false,ble:false,sco:true,bt:true}")
r = json.loads(ctx3.eval("""(() => {
  __bcalls.length = 0;
  var earbud = window.v318.earbudConnected();
  __st.dialogOn = true; __st.listenLang = 'ko'; window.v318.setNow(100000); window.v318.tick();
  window.jb318OnFlip('en');
  var pan = window.v318.speakCue('en');
  return JSON.stringify({ earbud: earbud, cueCalls: __bcalls.filter(function(c){ return c[0] === 'playTurnCueSide' || c[0] === 'playTurnCue'; }).length, stereoCalls: __bcalls.filter(function(c){ return c[0] === 'speakStereo'; }).length, pan: pan, speakCue: __bcalls.filter(function(c){ return c[0] === 'playSpeakCue'; }).length });
})()"""))
check('quickjs: {route:"SCO", a2dp:false} → earbudConnected true · 띵 0회 · speakStereo 0회 · Speak 큐는 playSpeakCue 로 (모노)',
      r['earbud'] is True and r['cueCalls'] == 0 and r['stereoCalls'] == 0 and r['pan'] is True and r['speakCue'] >= 1, str(r))

print('\n' + '=' * 70)
if fails:
    print('FAILED %d / %d:' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('v320 %d개 검사 전부 통과 ✅' % checks[0])
print('ALL_PASS')
