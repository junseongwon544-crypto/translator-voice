# -*- coding: utf-8 -*-
"""v321 검사 — June bee v321 (1.0.121 / versionCode 321) 버튼 단순화 UX + 대기 안내 분기

  ① 버전 321 / 1.0.121 · v321 공지 7개 국어 맨 위 · 자산 SHA · esprima · index 4.29MB 이하
  ② 별도 🎧 이어폰 (L/R 스테레오) 버튼(#v318StereoBtn) 제거 — 자동 대화 모드 1개만
       · v318dlgrow / v318active 2줄 강제 래핑 CSS·클래스 제거 → .dlgrow 한 줄 정렬
       · 이어폰 연결 시 자동 L/R 스테레오(badges · 차례 쪽 띵 · speakStereo) 유지
  ③ 핸즈프리 📱 일반 칩 제거 → earbudConnected() 일 때만 「👖 주머니 모드」 ON/OFF 토글 1개
       · 미연결: #v304EarModeBtn 숨김(v321hide) + #v222ModeRow.v321noPocket (핸즈프리 버튼 둥근 원래 테두리)
       · 연결: 토글 표시 · 라벨 「👖 주머니 모드」 · aria-pressed ON/OFF · 👑 PREMIUM·20회 무료 체험 게이트 유지
  ④ 10초 무음 자동 대기 안내 분기 — 이어폰 연결: 기존 pauseGuide / 미연결: pauseGuideNoEar(7개 국어)
  ⑤ quickjs 실동작 — {route:"SCO", a2dp:true} 포함 자동 L/R · 주머니 토글 표시/숨김 · guideText 분기

  python3 tests/v321_ux_simplify.py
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
print('\n[① 버전 321 / 1.0.121 · v321 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
check('build.gradle.kts versionCode 321 · versionName "1.0.121"',
      re.search(r'versionCode\s*=\s*321\b', GRADLE_TXT) is not None and 'versionName = "1.0.121"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.121 푸터 2곳 · V265_VERSION/V265_VERSION_CODE 321 · 폴백 1.0.121 · 1.0.120 잔존 0',
      html.count('June bee Version 1.0.121') == 2
      and "var V265_VERSION = '1.0.' + '121', V265_VERSION_CODE = 321;" in html
      and "ver = '1.0.' + '121'" in html
      and '1.0.120' not in html)
check('v160-i18n appVersion 7개 국어 1.0.121 · 1.0.120 잔존 0',
      V160.count('June bee Version 1.0.121') == 7 and '1.0.120' not in V160)
check('v318-stereo-tier.js 버전 상수 version: 321', 'version: 321,' in V318 and 'version: 320,' not in V318)
check('v321 공지 카드 7개 국어 noticeBody 맨 위 · v320 아래',
      NOTICES.count('✨ June bee v321 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v321 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v321 업데이트') < NOTICES.find('✨ June bee v320 업데이트'))
cards = re.findall(r'✨ June bee v321 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v321 공지 — 비한국어 6개 국어 한글 0건', len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v321 공지 한국어 — 이어폰/자동 대화/주머니 모드/L/R/재개 버튼/프리미엄 20회',
      len(cards) == 7 and all(k in cards[0] for k in ['이어폰', '자동 대화 모드', '주머니 모드', 'L/R', '재개 버튼', '20회']))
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
print('\n[② 별도 스테레오 버튼 제거 — 자동 대화 모드 1개 · .dlgrow 한 줄 CSS]')
# ======================================================================
check('v321 별도 #v318StereoBtn 버튼 주입 제거 (createElement 버튼·insertBefore(sb) 없음)',
      "sb.id = 'v318StereoBtn'" not in V318 and 'dialogBtn.parentNode.insertBefore(sb' not in V318
      and "var sb = document.createElement('button')" not in V318)
check('v321 2줄 강제 래핑 제거 — v318dlgrow / v318active CSS·클래스 토글 없음 · flex-wrap:wrap 없음',
      'v318dlgrow' not in V318 and 'v318active' not in V318 and 'flex-wrap:wrap' not in V318
      and '.dlgrow #v318StereoBtn{' not in V318)
check('#v316PauseBtn 주입 유지 — dialogSwitch.nextSibling · ⏸ 대기/▶ 재개 페인트 유지',
      "pb.id = 'v316PauseBtn'" in V318 and 'ds.parentNode.insertBefore(pb, ds.nextSibling)' in V318
      and 'pb.hidden === active' in V318 and "paused ? t('resumeBtn') : t('pauseBtn')" in V318)
check('CSS .dlgrow 한 줄 정렬 — 기본 .dlgrow flex-wrap 없음 · #v316PauseBtn min-width 66px · 활성 dialogBtn 압축',
      '.dlgrow{display:flex;gap:8px;margin-top:10px}' in html
      and '.dlgrow #v316PauseBtn{flex:0 0 auto;min-width:66px;' in V318
      and '.dlgrow #dialogBtn.on{padding:10px 6px;font-size:12px;line-height:1.25}' in V318
      and '.dlgswitch{flex:0 0 54px;' in html)
check('자동 L/R 스테레오 유지 — onDialogStarted/jb318OnFlip/jb318SpeakPan 이 earbudConnected()+stereoRoute() 로 동작(버튼·stereoOn 무관)',
      "if(earbudConnected() && stereoRoute()){\n      stereoOn = true;" in V318
      and 'if(!earbudConnected() || !stereoRoute()) return false;' in V318
      and "if(!earbudConnected() || !stereoRoute()) return false;\n    var A = (typeof window !== 'undefined') ? window.AndroidNative : null;" in V318)
check('stereoRoute/earbudConnected v320 핫픽스 앵커 유지 (SCO + 실제 a2dp/wired/ble 플래그)',
      "return !!(routeInfo.a2dp || routeInfo.wired || routeInfo.ble) || r === 'A2DP' || r === 'WIRED' || r === 'BLE';" in V318
      and "return !!(r === 'A2DP' || r === 'WIRED' || r === 'BLE' || r === 'SCO' || routeInfo.a2dp || routeInfo.wired || routeInfo.ble);" in V318)

# ======================================================================
print('\n[③ 핸즈프리 📱 일반 칩 제거 → 이어폰 연결 때만 「👖 주머니 모드」 ON/OFF 토글 1개]')
# ======================================================================
check('주머니 토글 CSS — 미연결 숨김(v321hide) · 행(v321noPocket) 핸즈프리 버튼 원래 둥근 테두리 · 연결(v321hasPocket) 압축',
      '#v222ModeRow #v304EarModeBtn.v321hide{display:none !important}' in V318
      and '#v222ModeRow.v321noPocket #v221EarBtn{border-right:1.5px solid #e7c877 !important;border-radius:12px !important}' in V318
      and '#v222ModeRow.v321noPocket #v221EarBtn.on{border-right-color:#ffe08a !important}' in V318
      and '#v222ModeRow.v321hasPocket #v304EarModeBtn{margin-left:-8px !important;padding:5px 4px !important;gap:2px !important;min-width:0 !important}' in V318
      and '#v222ModeRow.v321hasPocket #v304EarModeLab{font-size:10px !important}' in V318)
check('v320 핸즈프리 금색 캡슐 CSS 유지 (연결 때만 두 버튼 한 테두리)',
      '#v222ModeRow #v221EarBtn{border-right:0 !important}' in V318
      and '#v222ModeRow #v304EarModeBtn{border-radius:0 12px 12px 0 !important;border:1.5px solid #e7c877 !important;border-left:0 !important' in V318
      and '#v222ModeRow #v304EarModeBtn.pocket{border-color:#f59e0b !important' in V318)
check('paintPocketToggle — earbudConnected() 로 숨김/표시 · 라벨 「👖 주머니 모드」(t(pocketBtn)) · aria-pressed ON/OFF',
      'function paintPocketToggle(){' in V318 and 'var conn = earbudConnected();' in V318
      and "btn.classList.add('v321hide')" in V318 and "btn.classList.remove('v321hide')" in V318
      and "row.classList.add('v321noPocket')" in V318 and "row.classList.add('v321hasPocket')" in V318
      and "var pt = t('pocketBtn');" in V318 and "btn.setAttribute('aria-pressed', ar)" in V318)
check('paintButtons → paintPocketToggle 호출 · tick 은 queryRoute() 후 paintButtons · btState 이벤트도 재페인트 · v297PaintEarMode 래핑',
      'paintPocketToggle();' in V318 and 'queryRoute();\n      paintButtons(s);' in V318
      and "window.__jbOn('btState', function(){ queryRoute(); paintBadges(true); paintButtons(st()); });" in V318
      and 'function wrapEarModePaint(){' in V318 and 'window.v297PaintEarMode = w;' in V318
      and 'wrapEarModePaint();' in V318)
check('ON/OFF 토글 — 켜는 것은 premium 전용(차단) · 이미 켜져 있으면 끄는 탭은 항상 허용',
      "if(!pocketOnNow() && tier !== 'premium'){ block = true; guidePremium('handsfreeDual'); }" in V318
      and 'function pocketOnNow(){' in V318)
check('👑 PREMIUM 마크·핸즈프리 20회 무료 체험 게이트 그대로 — FREE_EAR_MAX=20 · premiumNeedHandsfree · v221EarBtn 잠금/체험',
      'var FREE_EAR_MAX = 20;' in V318
      and "premiumNeedHandsfree:{ko:'👑 핸즈프리 모드는 프리미엄 기능이에요'" in V318
      and "if(earTurns() >= FREE_EAR_MAX){ block = true; guidePremium('handsfree'); }" in V318
      and "mk.textContent = '👑 PREMIUM'" in V318
      and "if(kind === 'handsfree') key = 'premiumNeedHandsfree';" in V318)
check('V318_T.pocketBtn / pocketAria 7개 국어 · 비한국어 한글 0건',
      all(("pocketBtn:{ko:'👖 주머니 모드'" in V318, "pocketAria:{ko:'주머니 모드 켜기/끄기" in V318)),
      '')
pbtn_m = re.search(r"pocketBtn:\{([^}]*)\}", V318)
paria_m = re.search(r"pocketAria:\{([^}]*)\}", V318)
def _langs(block):
    return dict(re.findall(r"(\w+):'([^']*)'", block or ''))
_pb = _langs(pbtn_m.group(1) if pbtn_m else '')
_pa = _langs(paria_m.group(1) if paria_m else '')
check('pocketBtn/pocketAria — 7개 국어 모두 채움 · ko 「👖 주머니 모드」 · 비한국어 한글 0건',
      all(l in _pb and _pb[l].startswith('👖') and _pb[l].strip() for l in LANGS)
      and all(l in _pa and _pa[l].strip() for l in LANGS)
      and _pb.get('ko') == '👖 주머니 모드'
      and not [l for l in LANGS if l != 'ko' and (HANGUL.search(_pb.get(l, '')) or HANGUL.search(_pa.get(l, '')))])

# ======================================================================
print('\n[④ 10초 무음 자동 대기 안내 — 이어폰 미연결이면 「재개 버튼」 분기 (7개 국어)]')
# ======================================================================
check('V318_T.pauseGuideNoEar — 7개 국어 · ko 「대기 중이에요. 재개 버튼을 누르면 대화가 시작돼요.」',
      all(("pauseGuideNoEar:{" in V318, "ko:'대기 중이에요. 재개 버튼을 누르면 대화가 시작돼요.'" in V318)))
pg = _langs((re.search(r"pauseGuide:\{([^}]*)\}", V318) or [None, ''])[1])
pgn = _langs((re.search(r"pauseGuideNoEar:\{([^}]*)\}", V318) or [None, ''])[1])
check('pauseGuide(연결) 7개 국어 유지 — ko 「잠시 쉬는 중이에요. 이어폰 버튼을 한 번 누르면 다시 시작해요.」 · 재개버튼 문구 0',
      all(l in pg and pg[l].strip() for l in LANGS)
      and pg.get('ko') == '잠시 쉬는 중이에요. 이어폰 버튼을 한 번 누르면 다시 시작해요.'
      and not [l for l in LANGS if '재개' in pg.get(l, '')])
check('pauseGuideNoEar(미연결) 7개 국어 모두 채움 · 연결판과 전부 다름 · 비한국어 한글 0건 · ko 에 「재개 버튼」·「대화가 시작」',
      all(l in pgn and pgn[l].strip() and pgn[l] != pg.get(l) for l in LANGS)
      and all(k in pgn.get('ko', '') for k in ['재개 버튼', '대화가 시작'])
      and not [l for l in LANGS if l != 'ko' and HANGUL.search(pgn.get(l, ''))])
check('guideTextFor — earbudConnected() 로 pauseGuide / pauseGuideNoEar 분기',
      "var table = earbudConnected() ? V318_T.pauseGuide : V318_T.pauseGuideNoEar;" in V318
      and 'if(table[cLow]) return table[cLow];' in V318 and 'return table.en;' in V318)
check('MainActivity.kt · DeepgramSpeech.kt 는 v320 스테로 코드 유지 + v321 오디오 핵심 수정',
      'fun playTurnCueSide(kind: String, side: String): Boolean' in KT
      and 'fun setAutoMediaSession(on: Boolean): Boolean' in KT
      and 'fun routeClassNow' in KT and 'fun playStereoWav' in KT and 'fun playEarCue' in KT)

# ======================================================================
print('\n[⑥ v321 오디오 핵심 — 자동 모드는 btKeep(false) · 주머니 모드만 true · 스테레오 재생 전 SCO 정리]')
# ======================================================================
DLG = js_fun(html, 'dialogLabel')
check('dialogLabel — btKeep(v321NeedBtKeep(!!dialogOn)) · 옛 btKeep(!!dialogOn) 직접 호출 0',
      'btKeep(v321NeedBtKeep(!!dialogOn));' in DLG and 'btKeep(!!dialogOn)' not in DLG)
NBK = js_fun(html, 'v321NeedBtKeep')
check('v321NeedBtKeep — dialogNow && !earOn → false · earOn+주머니 모드만 true (v221EarActive/v239BtMicOn 사용)',
      'function v321NeedBtKeep(dialogNow)' in NBK
      and 'if(dialogNow && !earOn) return false;' in NBK
      and "typeof v221EarActive === 'function'" in NBK and "typeof v239BtMicOn === 'function'" in NBK
      and 'return pocket;' in NBK)
check('v239SetBtMic — 핸즈프리 중 주머니 모드 켜고 끌 때 btKeep(on && v221EarActive()) 동기화',
      'typeof btKeep === \'function\') btKeep(!!(on && (typeof v221EarActive === \'function\' && v221EarActive())));' in html)
check('MainActivity.kt — STEREO_SOFT_GAIN 1.35f → 1.0f (클리핑·깨짐 방지)',
      'const val STEREO_SOFT_GAIN = 1.0f' in KT and 'const val STEREO_SOFT_GAIN = 1.35f' not in KT)
CCS = js_fun(KT, 'clearCommAudioForStereo')
check('MainActivity.kt — clearCommAudioForStereo(): btKeepSession/earScoKeep 면 건너뜀 · isBluetoothCommOpen/MODE_IN_COMMUNICATION 이면 clearCommunicationDevice + stopBluetoothSco + MODE_NORMAL',
      'fun clearCommAudioForStereo()' in CCS and 'if (btKeepSession || earScoKeep()) return' in CCS
      and 'isBluetoothCommOpen(am)' in CCS and 'MODE_IN_COMMUNICATION' in CCS
      and 'am.clearCommunicationDevice()' in CCS and 'am.stopBluetoothSco()' in CCS
      and 'am.mode = AudioManager.MODE_NORMAL' in CCS)
PSW = js_fun(KT, 'playStereoWav')
PEC = js_fun(KT, 'playEarCue')
check('playStereoWav · playEarCue — 재생 직전 clearCommAudioForStereo() 호출 · USAGE_MEDIA 유지',
      PSW.find('clearCommAudioForStereo()') >= 0 and PSW.find('clearCommAudioForStereo()') < PSW.find('AudioTrack.Builder()')
      and PEC.find('clearCommAudioForStereo()') >= 0 and PEC.find('clearCommAudioForStereo()') < PEC.find('AudioTrack.Builder()')
      and PSW.count('AudioAttributes.USAGE_MEDIA') >= 1 and PEC.count('AudioAttributes.USAGE_MEDIA') >= 1)
SBK = js_fun(KT, 'setBluetoothKeep')
check('setBluetoothKeep — v198 원칙 그대로 (MODE_IN_COMMUNICATION 전환 코드 없음 · requestAudioFocus 는 canUseBluetoothMic 조건부)',
      'fun setBluetoothKeep(on: Boolean)' in SBK
      and 'am.mode = AudioManager.MODE_IN_COMMUNICATION' not in SBK
      and 'if (canUseBluetoothMic()) requestAudioFocus() else abandonAudioFocus()' in SBK)

# ======================================================================
print('\n[⑤ quickjs 실동작 — DOM 스텁 위 v318 모듈: 자동 L/R · 주머니 토글 표시/숨김 · guideText 분기]')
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
window.__route = {route:'SPEAKER', a2dp:false, wired:false, ble:false, sco:false, bt:false};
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
__els['srcLabel'] = __mkEl('srcLabel'); __els['srcLabel'].textContent = '한국어'; __els['tgtLabel'] = __mkEl('tgtLabel'); __els['tgtLabel'].textContent = '영어'; __els['inTurnLang'] = __mkEl('inTurnLang'); __els['detectTag'] = __mkEl('detectTag');
__els['v265CallCell'] = __mkEl('v265CallCell'); __els['v265CallBtn'] = __mkEl('v265CallBtn'); __els['v276IcoMeet'] = __mkEl('v276IcoMeet');
__els['v222ModeRow'] = __mkEl('v222ModeRow'); __els['v221EarBtn'] = __mkEl('v221EarBtn');
__els['v304EarModeBtn'] = __mkEl('v304EarModeBtn'); __els['v304EarModeLab'] = __mkEl('v304EarModeLab');
__els['v304EarModeLab'].textContent = '📱 일반';
window.__els = __els;
window.__created = __created;
window.__pocket = false;
window.jb239 = { btMicOn: function(){ return !!window.__pocket; }, setBtMic: function(v){ window.__pocket = !!v; return !!v; }, syncBtMic: function(){} };
window.__speakText = [];
document.createElement = function(tag){ return __mkEl(''); };
document.getElementById = function(id){ if(__els[id]) return __els[id]; for(var i=0;i<__created.length;i++){ if(__created[i].id===id) return __created[i]; } return null; };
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
document.head = { appendChild:function(){} }; document.body = { appendChild:function(){} };
'''


def make_ctx(route_json):
    ctx = quickjs.Context()
    ctx.eval(BASE_STUB)
    ctx.eval("window.__route = %s;" % route_json)
    ctx.eval(r'''
window.AndroidBridge = {
  ping: function(){ return 'ok'; }, ttsAvailable: function(){ return true; }, speechAvailable: function(){ return true; }, translateAvailable: function(){ return true; },
  playTurnCue: function(k){ __bcalls.push(['playTurnCue', String(k)]); return true; },
  playTurnCueSide: function(k, s){ __bcalls.push(['playTurnCueSide', String(k), String(s)]); return true; },
  speakStereo: function(t, lg, l, r, done){ __bcalls.push(['speakStereo', String(t), String(lg), Number(l), Number(r)]); return 'sid' + __bcalls.length; },
  getAudioRoute: function(){ return JSON.stringify(window.__route); },
  setAutoMediaSession: function(on){ __bcalls.push(['setAutoMediaSession', !!on]); return true; },
  speak: function(t, lg){ return ''; }, stopSpeaking: function(){}, cancelListening: function(){ return true; },
  setSilenceMs: function(){}, savePref: function(){}, loadAllPrefs: function(){ return '{}'; }, removePref: function(){},
  isBluetoothHeadphoneOn: function(){ return !!window.__route.a2dp; }
};
''')
    ctx.eval(NATIVE)
    ctx.eval(DOM_STUB)
    ctx.eval("localStorage.setItem('jb318_tier','pro');")
    ctx.eval(V318)
    return ctx


# --- 1) SPEAKER(이어폰 미연결) 부팅: 별도 스테레오 버튼 없음 · 주머니 토글 숨김 · 안내는 재개 버튼 ---
ctx = make_ctx("{route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}")
r = json.loads(ctx.eval("""(() => {
  var row = document.getElementById('v222ModeRow'), btn = document.getElementById('v304EarModeBtn'), lab = document.getElementById('v304EarModeLab');
  var pause = document.getElementById('v316PauseBtn');
  __bcalls.length = 0;
  window.v318.setNow(100000);
  __st.dialogOn = true; __st.listenLang = 'ko'; __st.sl = 'ko'; __st.tl = 'en'; __st.pair = ['ko','en']; __st.speaking = false;
  window.v318.tick();
  var afterStart = { calls: __bcalls.slice(), src: document.getElementById('srcLabel').textContent, tgt: document.getElementById('tgtLabel').textContent, stereoOn: window.v318.isStereoOn() };
  var gKo = window.v318.guideText('ko'), gEn = window.v318.guideText('en');
  __bcalls.length = 0; window.__speakText.length = 0;
  window.v318.setNow(110001); window.v318.tick();          /* 10초 무음 → 자동 대기 */
  return JSON.stringify({
    version: window.v318.version,
    stereoBtn: !!document.getElementById('v318StereoBtn'),
    createdStereo: __created.filter(function(e){ return e.id === 'v318StereoBtn'; }).length,
    pauseInjected: !!pause, pauseHidden0: pause ? pause.hidden : null,
    rowCls: row.className, btnCls: btn.className, btnDisp: btn.style.display,
    rowHasNoPocket: row.classList.contains('v321noPocket'), rowHasPocket: row.classList.contains('v321hasPocket'),
    btnHasHide: btn.classList.contains('v321hide'),
    lab: lab.textContent,
    afterStart: afterStart,
    gKo: gKo, gEn: gEn,
    paused: window.v318.isPaused(), pauseSpeech: window.__speakText.slice(), pauseCue: __bcalls.slice()
  });
})()"""))
check('quickjs: 부팅 SPEAKER — version 321 · #v318StereoBtn DOM 에 없음 · #v316PauseBtn 만 주입',
      r['version'] == 321 and r['stereoBtn'] is False and r['createdStereo'] == 0 and r['pauseInjected'] is True, str({k: r[k] for k in ['version', 'stereoBtn', 'createdStereo', 'pauseInjected']}))
check('quickjs: 이어폰 미연결 — 주머니 토글 숨김(v321hide·display:none) + 행 v321noPocket (핸즈프리 버튼 둥근 테두리)',
      r['rowHasNoPocket'] is True and r['rowHasPocket'] is False and r['btnHasHide'] is True and r['btnDisp'] == 'none', str({k: r[k] for k in ['rowHasNoPocket', 'btnHasHide', 'btnDisp']}))
check('quickjs: 이어폰 미연결 자동모드 — L/R 배지 없음(평범한 라벨) · speakStereo 0회 · 차례 쪽 띵 0회',
      r['afterStart']['src'] == '한국어' and r['afterStart']['tgt'] == '영어' and r['afterStart']['stereoOn'] is False
      and not [c for c in r['afterStart']['calls'] if c[0] in ('speakStereo', 'playTurnCueSide', 'playTurnCue')], str(r['afterStart']))
check('quickjs: 이어폰 미연결 10초 무음 → 안내가 「대기 중이에요. 재개 버튼을 누르면 대화가 시작돼요.」(ko) · speakStereo 0회',
      r['paused'] is True and r['gKo'] == '대기 중이에요. 재개 버튼을 누르면 대화가 시작돼요.'
      and r['pauseSpeech'] and r['pauseSpeech'][-1][0] == '대기 중이에요. 재개 버튼을 누르면 대화가 시작돼요.'
      and not [c for c in r['pauseCue'] if c[0] == 'speakStereo'], str(r['pauseSpeech'])[:160])
check('quickjs: 이어폰 미연결 guideText(en) = "Waiting. Tap the Resume button to start the conversation again."',
      r['gEn'] == 'Waiting. Tap the Resume button to start the conversation again.', str(r['gEn']))

# --- 2) SPEAKER 상태에서 핸즈프리(earOn) 10초 무음도 같은 재개 버튼 안내 ---
r = json.loads(ctx.eval("""(() => {
  window.v318.resetState(); __st.dialogOn = false; __st.earOn = true; window.__speakText.length = 0; __bcalls.length = 0;
  window.v318.setNow(200000); window.v318.tick();
  window.v318.setNow(210001); window.v318.tick();
  return JSON.stringify({ paused: window.v318.isPaused(), sp: window.__speakText.slice(), cue: __bcalls.slice() });
})()"""))
check('quickjs: 이어폰 미연결 핸즈프리 10초 무음 → 공용 안내도 「재개 버튼…」 문구 · 양쪽 공용 띵 1회',
      r['paused'] is True and r['sp'] and r['sp'][-1][0] == '대기 중이에요. 재개 버튼을 누르면 대화가 시작돼요.'
      and ['playTurnCue', 'my'] in r['cue'], str(r['sp'])[:160])

# --- 3) A2DP(이어폰 연결) 부팅: 주머니 토글 표시 · 라벨 「👖 주머니 모드」 · 자동 L/R 스테레오(버튼 없이) ---
ctx2 = make_ctx("{route:'A2DP',a2dp:true,wired:false,ble:false,sco:false,bt:true}")
r = json.loads(ctx2.eval("""(() => {
  var row = document.getElementById('v222ModeRow'), btn = document.getElementById('v304EarModeBtn'), lab = document.getElementById('v304EarModeLab');
  var boot = { rowCls: row.className, btnCls: btn.className, btnDisp: btn.style.display, lab: lab.textContent,
               hasPocket: row.classList.contains('v321hasPocket'), hasNoPocket: row.classList.contains('v321noPocket'),
               pressed0: btn.getAttribute('aria-pressed'), earbud: window.v318.earbudConnected() };
  window.__pocket = true; window.v318.paintPocket();
  var on = { pressed: btn.getAttribute('aria-pressed'), lab: lab.textContent };
  window.__pocket = false; window.v318.paintPocket();
  var off = { pressed: btn.getAttribute('aria-pressed'), lab: lab.textContent };
  window.v318.setNow(300000); __bcalls.length = 0;
  __st.dialogOn = true; __st.listenLang = 'ko'; __st.sl = 'ko'; __st.tl = 'en'; __st.pair = ['ko','en']; __st.speaking = false;
  window.v318.tick();
  var start = { calls: __bcalls.slice(), src: document.getElementById('srcLabel').textContent, tgt: document.getElementById('tgtLabel').textContent, stereoOn: window.v318.isStereoOn() };
  __bcalls.length = 0;
  __st.listenLang = 'en'; __st.sl = 'en'; __st.tl = 'ko';
  window.jb318OnFlip('en');
  var flip = __bcalls.slice();
  __bcalls.length = 0;
  var pan = window.jb318SpeakPan('안녕하세요', 'ko', function(){}, false);
  var panCalls = __bcalls.slice();
  var gKo = window.v318.guideText('ko');
  __bcalls.length = 0; window.__speakText.length = 0;
  __st.listenLang = 'ko'; __st.sl = 'ko'; __st.tl = 'en';
  window.v318.setNow(310001); window.v318.tick();
  return JSON.stringify({ boot: boot, on: on, off: off, start: start, flip: flip, pan: pan, panCalls: panCalls, gKo: gKo,
    pauseCue: __bcalls.slice(), paused: window.v318.isPaused() });
})()"""))
check('quickjs: 이어폰 연결(A2DP) — 주머니 토글 표시 · 행 v321hasPocket · 라벨 「👖 주머니 모드」 · v321hide 없음',
      r['boot']['hasPocket'] is True and r['boot']['hasNoPocket'] is False and not any(k == 'v321hide' for k in [r['boot'].get('btnCls') or ''])
      and r['boot']['btnDisp'] == '' and r['boot']['lab'] == '👖 주머니 모드' and r['boot']['earbud'] is True, str(r['boot']))
check('quickjs: 주머니 토글 ON/OFF — btMicOn true → aria-pressed true, false → false · 라벨은 항상 「👖 주머니 모드」 하나',
      r['on']['pressed'] == 'true' and r['off']['pressed'] == 'false'
      and r['on']['lab'] == '👖 주머니 모드' and r['off']['lab'] == '👖 주머니 모드', str([r['on'], r['off']]))
check('quickjs: 이어폰 연결 + 자동 대화 모드 1탭(별도 스테레오 버튼 없이) → 자동 L/R — 차례 쪽 띵(my,L) · MediaSession · 배지 L · 한국어 / R · 영어',
      ['playTurnCueSide', 'my', 'L'] in r['start']['calls'] and ['setAutoMediaSession', True] in r['start']['calls']
      and r['start']['src'] == 'L · 한국어' and r['start']['tgt'] == 'R · 영어' and r['start']['stereoOn'] is True, str(r['start']))
check('quickjs: 차례 넘김(en) → playTurnCueSide(other,R) · SpeakPan(ko) → speakStereo(안녕하세요, ko-KR, 1, 0) L/R 분리',
      ['playTurnCueSide', 'other', 'R'] in r['flip'] and r['pan'] is True
      and any(c[0] == 'speakStereo' and c[1] == '안녕하세요' and c[2] == 'ko-KR' and c[3] == 1 and c[4] == 0 for c in r['panCalls']), str(r['panCalls']))
check('quickjs: 이어폰 연결 10초 무음 → 기존 안내 「잠시 쉬는 중이에요. 이어폰 버튼을 한 번 누르면 다시 시작해요.」 가 차례 쪽 귀(L) speakStereo 로',
      r['gKo'] == '잠시 쉬는 중이에요. 이어폰 버튼을 한 번 누르면 다시 시작해요.' and r['paused'] is True
      and any(c[0] == 'speakStereo' and c[1] == '잠시 쉬는 중이에요. 이어폰 버튼을 한 번 누르면 다시 시작해요.' and c[3] == 1 and c[4] == 0 for c in r['pauseCue']),
      str(r['pauseCue'])[:220])

# --- 4) v320 핫픽스 유지: {route:"SCO", a2dp:true} (실기기 안드로이드 13 BT) ---
ctx3 = make_ctx("{route:'SCO',a2dp:true,wired:false,ble:false,sco:true,bt:true}")
r = json.loads(ctx3.eval("""(() => {
  __bcalls.length = 0; window.v318.setNow(400000);
  __st.dialogOn = true; __st.listenLang = 'en'; __st.sl = 'en'; __st.tl = 'ko'; __st.pair = ['ko','en']; __st.speaking = false;
  window.v318.tick();
  var start = __bcalls.slice(); __bcalls.length = 0;
  window.jb318OnFlip('ko');
  var flip = __bcalls.slice(); __bcalls.length = 0;
  var pan = window.jb318SpeakPan('안녕하세요', 'ko', function(){}, false);
  var pocketShown = !document.getElementById('v304EarModeBtn').classList.contains('v321hide');
  return JSON.stringify({ earbud: window.v318.earbudConnected(), stereoRoute: window.v318.route(), start: start, flip: flip, pan: pan, panCalls: __bcalls.slice(), pocketShown: pocketShown });
})()"""))
check('quickjs: {route:"SCO", a2dp:true} — earbudConnected 유지 · 띵(my/other) · speakStereo L/R 모두 호출 · 주머니 토글도 표시',
      r['earbud'] is True and ['playTurnCueSide', 'other', 'R'] in r['start'] and ['playTurnCueSide', 'my', 'L'] in r['flip']
      and r['pan'] is True and any(c[0] == 'speakStereo' and c[2] == 'ko-KR' and c[3] == 1 and c[4] == 0 for c in r['panCalls'])
      and r['pocketShown'] is True, str(r['panCalls']))
ctx4 = make_ctx("{route:'SCO',a2dp:false,wired:false,ble:false,sco:true,bt:true}")
r = json.loads(ctx4.eval("""(() => {
  __bcalls.length = 0; window.v318.setNow(500000);
  __st.dialogOn = true; __st.listenLang = 'ko'; __st.sl = 'ko'; __st.tl = 'en'; __st.pair = ['ko','en']; window.v318.tick();
  window.jb318OnFlip('en');
  var pan = window.jb318SpeakPan('Hello', 'en', function(){}, false);
  var gKo = window.v318.guideText('ko');
  return JSON.stringify({ earbud: window.v318.earbudConnected(), cues: __bcalls.filter(function(c){ return c[0] === 'playTurnCueSide' || c[0] === 'playTurnCue'; }).length,
    stereo: __bcalls.filter(function(c){ return c[0] === 'speakStereo'; }).length, pan: pan, gKo: gKo,
    pocketShown: !document.getElementById('v304EarModeBtn').classList.contains('v321hide') });
})()"""))
check('quickjs: {route:"SCO", a2dp:false} — earbudConnected true 지만 stereoRoute false → 띵 0·speakStereo 0 · 안내는 이어폰 연결판',
      r['earbud'] is True and r['cues'] == 0 and r['stereo'] == 0 and r['pan'] is False
      and r['gKo'] == '잠시 쉬는 중이에요. 이어폰 버튼을 한 번 누르면 다시 시작해요.' and r['pocketShown'] is True, str(r))

# --- 5) 주머니 모드 클릭 가로채기 — premium 켜기 허용 / free 꺼짐 차단 · 켜져 있으면 끄기 허용 ---
r = json.loads(ctx2.eval("""(() => {
  window.__pocket = false; window.v318.setTier('free');
  var ev = { target:{ id:'v304EarModeBtn', parentNode:null }, preventDefault:function(){ this.p = true; }, stopImmediatePropagation:function(){}, stopPropagation:function(){} };
  window.v318.clickCapture(ev);
  var freeOnBlocked = !!ev.p;
  window.__pocket = true;
  var ev2 = { target:{ id:'v304EarModeBtn', parentNode:null }, preventDefault:function(){ this.p = true; }, stopImmediatePropagation:function(){}, stopPropagation:function(){} };
  window.v318.clickCapture(ev2);
  var freeOffBlocked = !!ev2.p;
  window.__pocket = false; window.v318.setTier('premium');
  var ev3 = { target:{ id:'v304EarModeBtn', parentNode:null }, preventDefault:function(){ this.p = true; }, stopImmediatePropagation:function(){}, stopPropagation:function(){} };
  window.v318.clickCapture(ev3);
  return JSON.stringify({ freeOnBlocked: freeOnBlocked, freeOffBlocked: freeOffBlocked, premOnBlocked: !!ev3.p });
})()"""))
check('quickjs: 주머니 토글 가로채기 — free 꺼짐 상태에서 켜기 차단(PREMIUM 안내) · 켜져 있으면 끄기 허용 · premium 켜기 허용',
      r['freeOnBlocked'] is True and r['freeOffBlocked'] is False and r['premOnBlocked'] is False, str(r))

# --- 6) 7개 국어 guideText 분기 (연결/미연결) ---
r = json.loads(ctx2.eval("""(() => {
  var LANGS = ['ko','en','ja','zh','th','vi','es'], out = {};
  window.v318.setRoute('SPEAKER', {route:'SPEAKER', a2dp:false, wired:false, ble:false, sco:false, bt:false});
  LANGS.forEach(function(l){ out[l] = { noEar: window.v318.guideText(l) }; });
  window.v318.setRoute('A2DP', {route:'A2DP', a2dp:true, wired:false, ble:false, sco:false, bt:true});
  LANGS.forEach(function(l){ out[l].ear = window.v318.guideText(l); });
  return JSON.stringify(out);
})()"""))
HANGUL_PY = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
check('quickjs: guideText 7개 국어 — 미연결 ≠ 연결 · 미연결 ko 「재개 버튼…」/ ja·zh·th·vi·es 비한국어 한글 0건',
      all(r[l]['noEar'] and r[l]['ear'] and r[l]['noEar'] != r[l]['ear'] for l in LANGS)
      and r['ko']['noEar'] == '대기 중이에요. 재개 버튼을 누르면 대화가 시작돼요.'
      and not [l for l in LANGS if l != 'ko' and HANGUL_PY.search(r[l]['noEar'])])

# --- 7) btKeep 판단 — 자동 모드(dialogOn) btKeep(false) vs 주머니 모드 btKeep(true) ---
ctx5 = quickjs.Context()
ctx5.eval(r'''
var __earOn = false, __pocket = false, __btCalls = [];
function v221EarActive(){ return !!__earOn; }
function v239BtMicOn(){ return !!__pocket; }
function btKeep(on){ __btCalls.push(!!on); return !!on; }
var dialogOn = false;
''' + NBK + r'''
var out = {};
/* A. 자동 모드 — dialogOn=true · 이어폰 모드 아님 → btKeep(false) */
__earOn = false; __pocket = false; out.auto = v321NeedBtKeep(true);
/* B. 자동 모드가 아니고 아무것도 안 함 → false */
__earOn = false; out.idle = v321NeedBtKeep(false);
/* C. 핸즈프리 주머니 모드(SCO 이어폰 마이크) → btKeep(true) */
__earOn = true; __pocket = true; out.pocket = v321NeedBtKeep(false);
/* D. 핸즈프리 일반(폰 마이크) — 주머니 아님 → false */
__earOn = true; __pocket = false; out.handsfreePhone = v321NeedBtKeep(false);
/* E. dialogOn 을 강제로 켜도 주머니 모드(SCO)면 true 유지 */
__earOn = true; __pocket = true; out.pocketDialog = v321NeedBtKeep(true);
/* F. 실제 dialogLabel 과 같은 식 — btKeep(v321NeedBtKeep(!!dialogOn)) */
__earOn = false; __pocket = false; dialogOn = true; __btCalls.length = 0; btKeep(v321NeedBtKeep(!!dialogOn)); out.autoCall = __btCalls.slice();
__earOn = true; __pocket = true; dialogOn = false; __btCalls.length = 0; btKeep(v321NeedBtKeep(!!dialogOn)); out.pocketCall = __btCalls.slice();
JSON.stringify(out);
''')
r = json.loads(ctx5.eval("JSON.stringify(out)"))
check('quickjs btKeep 판단 — 자동 모드(dialogOn) → false · 핸즈프리 주머니 모드(earOn+pocket) → true · 핸즈프리 일반/유휴 → false',
      r['auto'] is False and r['idle'] is False and r['pocket'] is True and r['handsfreePhone'] is False and r['pocketDialog'] is True, str(r))
check('quickjs btKeep 실제 호출 결론 — dialogOn=true 자동 모드 [false] vs 주머니 모드 [true]',
      r['autoCall'] == [False] and r['pocketCall'] == [True], str([r['autoCall'], r['pocketCall']]))

print('\n' + '=' * 70)
if fails:
    print('FAILED %d / %d:' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('v321 %d개 검사 전부 통과 ✅' % checks[0])
print('ALL_PASS')
