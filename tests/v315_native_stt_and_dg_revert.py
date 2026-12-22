# -*- coding: utf-8 -*-
"""v315 검사 — June bee v315 (1.0.115 / versionCode 315)
   🎤 기본 말 인식 = 폰 내장 실시간 SpeechRecognizer (무료 · 서버비 0원) · ⚡ 정밀 = Deepgram 1탭 스위치
   🔁 DeepgramSpeech.kt v309 문턱 완화 원복 · ⇄ 자동모드 방향 라벨 불일치 보정

  ① 버전 315 / 1.0.115 · v315 공지 7개 국어 맨 위 · 자산 SHA · esprima · index 4.29MB 이하
  ② DeepgramSpeech.kt — v309 완화 원복 (220ms · 12dB/-38dB · -42dB · 400ms 프리롤 · CONNECT_FULL_PCM_MS 0L · 상한 제거)
     · 수동(manual) 0초 즉시 연결 유지 · 워밍업 중에는 프리롤에만 모으고 게이트 적용
  ③ MainActivity.kt — setSttEngine/getSttEngine (SharedPreferences, 기본 "native")
     · native = Deepgram 건너뛰고 SpeechRecognizer(EXTRA_PARTIAL_RESULTS=true) 실시간 경로
     · deepgram = 기존 Deepgram 경로 · 핸즈프리(earphoneMode) BT/SCO 가드 · Whisper 오프라인 경로 유지
  ④ modules/v315-stt.js — localStorage jb315_stt_engine(기본 native) · 1탭 토글 칩 + 설정 행 + 7개 국어 토스트
     · 방향 라벨 보정(자동 감지 · 한국어 → 영어 · 턴 전환 시 지난 턴 비움) · MutationObserver disconnect/180ms/값 비교 가드
  ⑤ quickjs 실동작 — 기본 native · 1탭 전환 · 브리지 동기화 · 토스트 · 방향 보정 · 관찰자 가드 · 설정 행 복구
  ⑥ 회귀 앵커 — v313/v314 가드·기능 유지

  python3 tests/v315_native_stt_and_dg_revert.py
"""
import hashlib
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
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
KT = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()
DG_KT = open(os.path.join(JAVA, 'DeepgramSpeech.kt'), encoding='utf-8').read()
html = open(HTML_PATH, encoding='utf-8').read()
MOD_DIR = os.path.join(ROOT, 'modules')


def mod(name):
    return open(os.path.join(MOD_DIR, name), encoding='utf-8').read()


V315 = mod('v315-stt.js')
V314 = mod('v314-voice.js')
V310 = mod('v310-polish.js')
NOTICES = mod('notices.js')
V160 = mod('v160-i18n.js')
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-72s %s' % (name[:72], detail))
    else:
        fails.append(name)
        print('  FAIL %-72s %s' % (name[:72], detail))


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def kt_fun(src, name):
    i = src.find('fun ' + name + '(')
    if i < 0:
        return ''
    j = src.find('{', i)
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


# ======================================================================
print('\n[① 버전 315 / 1.0.115 · v315 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
check('build.gradle.kts versionCode 315 · versionName "1.0.115"',
      re.search(r'versionCode\s*=\s*315\b', GRADLE_TXT) is not None and 'versionName = "1.0.115"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.115 푸터 2곳 + 상수 2곳 + V265_VERSION_CODE = 315 · 1.0.114 잔존 0',
      html.count('June bee Version 1.0.115') == 2 and html.count("'1.0.' + '115'") == 2
      and 'V265_VERSION_CODE = 315' in html and '1.0.114' not in html, str(html.count('1.0.115')))
check('v160-i18n appVersion 7개 국어 1.0.115 · 1.0.114 잔존 0',
      V160.count('June bee Version 1.0.115') == 7 and '1.0.114' not in V160)
check('v315 공지 카드 7개 국어 noticeBody 맨 위 · v314 아래',
      NOTICES.count('✨ June bee v315 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v315 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v315 업데이트') < NOTICES.find('✨ June bee v314 업데이트'))
cards315 = re.findall(r'✨ June bee v315 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v315 공지 — 비한국어 6개 국어 한글 0건 · 한국어에 기본·폰 내장·Deepgram·1탭·원복·자동 감지',
      len(cards315) == 7
      and not [c[:20] for i, c in enumerate(cards315) if i > 0 and HANGUL.search(c)]
      and all(k in cards315[0] for k in ['기본', '폰 내장', 'Deepgram', '1탭', '원복', '자동 감지']),
      str(len(cards315)))
size_b = os.path.getsize(HTML_PATH)
check('index.html 4,290,000 B 이하 (상한 유지)', size_b <= 4290000, '%d B (여유 %d B)' % (size_b, 4290000 - size_b))
check('index.html v315 스크립트 훅 — v314-voice 다음 마지막',
      html.find('<script src="modules/v314-voice.js"></script>') >= 0
      and html.find('<script src="modules/v314-voice.js"></script>') < html.find('<script src="modules/v315-stt.js"></script>')
      and html.rfind('<script src="modules/v315-stt.js"></script>') > html.find('<script src="modules/v314-voice.js"></script>')
      and html.count('<script src="modules/v315-stt.js"></script>') == 1)
mods = sorted(f for f in os.listdir(MOD_DIR) if f.endswith('.js'))
missing = [f for f in mods if not os.path.exists(os.path.join(ASSETS, 'modules', f))]
diff = [f for f in mods if f not in missing and sha(os.path.join(MOD_DIR, f)) != sha(os.path.join(ASSETS, 'modules', f))]
check('modules/*.js 전부(%d개) assets 동일 SHA-256' % len(mods), not missing and not diff, str(missing + diff))
check('index.html ↔ assets/index.html 동일 SHA-256',
      sha(HTML_PATH) == sha(os.path.join(ASSETS, 'index.html')))
bad_m = []
for f in mods:
    if f == 'notices.js':
        continue
    try:
        esprima.parseScript(mod(f))
    except Exception as exc:  # noqa: BLE001
        bad_m.append((f, str(exc)[:60]))
check('esprima — notices.js 외 %d개 모듈 문법 통과' % (len(mods) - 1), not bad_m, str(bad_m))
check('v315-stt.js — ES5 문법(=> · const · let 없음)', '=>' not in V315 and 'const ' not in V315 and 'let ' not in V315)
ctxn = quickjs.Context()
ctxn.eval("var window={};")
ctxn.eval(NOTICES)
nb = ctxn.eval("Object.keys(window.JB290_NOTICES.noticeBody).length")
check('quickjs: notices.js 실행 OK · noticeBody 7개 언어', nb == 7, str(nb))

# ======================================================================
print('\n[② DeepgramSpeech.kt — v309 문턱 완화 원복]')
# ======================================================================
RS = kt_fun(DG_KT, 'runSession')
check('runSession 추출', len(RS) > 5000, '%d' % len(RS))
check('상수 원복 — WARMUP_MS 220L · NOISE_GATE_MARGIN_DB 12.0 · NORMAL_FLOOR_DB -38.0 · EAR_FLOOR_DB_DEFAULT -42.0',
      'private const val WARMUP_MS = 220L' in DG_KT
      and 'private const val NOISE_GATE_MARGIN_DB = 12.0' in DG_KT
      and 'private const val NORMAL_FLOOR_DB = -38.0' in DG_KT
      and 'private const val EAR_FLOOR_DB_DEFAULT = -42.0' in DG_KT
      and 'private const val WARMUP_MS = 60L' not in DG_KT
      and 'private const val NOISE_GATE_MARGIN_DB = 6.0' not in DG_KT
      and 'private const val NORMAL_FLOOR_DB = -48.0' not in DG_KT
      and 'private const val EAR_FLOOR_DB_DEFAULT = -48.0' not in DG_KT)
check('프리롤 20(400ms) · CONNECT_FULL_PCM_MS 0L · 완화 상한 상수 제거',
      'private const val LAZY_PREROLL_FRAMES = 20' in DG_KT
      and 'private const val LAZY_PREROLL_MS = LAZY_PREROLL_FRAMES * 20' in DG_KT
      and 'private const val CONNECT_FULL_PCM_MS = 0L' in DG_KT
      and 'private const val LAZY_PREROLL_FRAMES = 50' not in DG_KT
      and 'private const val CONNECT_FULL_PCM_MS = 1_200L' not in DG_KT
      and 'private const val LAZY_TRIGGER_CEIL_DB' not in DG_KT
      and 'private const val LAZY_EAR_CEIL_DB' not in DG_KT)
check('gateFloorDb — 이어폰 earFloorCfg / 일반 max(noiseDb+12, -38) · loudNow 유지',
      'val gateFloorDb = if (s.earphone) earFloorCfg\n                                  else maxOf(noiseDb + NOISE_GATE_MARGIN_DB, NORMAL_FLOOR_DB)' in RS
      and 'val loudNow = db > gateFloorDb' in RS)
check('lazyTriggerDb — v284 이전 4분기 원복 (forceRaw/일반 gateFloorDb · softGateOn gateFloorDb · !softGateOn max(noiseDb+4,-54))',
      'val lazyTriggerDb = when {' in RS
      and 'forceRaw -> maxOf(noiseDb + NOISE_GATE_MARGIN_DB, NORMAL_FLOOR_DB)' in RS
      and 'softGateOn -> gateFloorDb' in RS
      and 's.earphone -> maxOf(noiseDb + LAZY_EAR_MARGIN_DB, LAZY_EAR_FLOOR_DB)' in RS
      and 'else -> gateFloorDb' in RS
      and 'minOf(maxOf(noiseDb + NOISE_GATE_MARGIN_DB, NORMAL_FLOOR_DB), LAZY_TRIGGER_CEIL_DB)' not in RS)
check('수동(manual) 0초 즉시 연결 블록은 유지 (v314 앵커 그대로)',
      'if (s.manual) {\n            streamsOpened = true\n            connectStarted = System.currentTimeMillis()\n            connectHoldUntilMs = CONNECT_FULL_PCM_MS\n            val created = openStreamsNow()' in DG_KT)
warm_blk = RS[RS.find('} else if (!warmedUp) {'):RS.find('} else {\n                        // v234')]
check('워밍업 중에는 수동 포함 프리롤에만 모은다 — !warmedUp 안 s.manual PCM 전송 제거 · 220ms 뒤 게이트(-38dB/12dB) 적용',
      '} else if (!warmedUp) {' in RS
      and 'if (s.manual) {' not in warm_blk
      and 'while (preRoll.size >= PREROLL_FRAMES) preRoll.removeFirst()' in warm_blk
      and 'for (st in streams) sendAudio(s, st, bytes)' not in warm_blk
      and 'gateOpen = speechFound || loudNow || elapsedMs <= gateHoldUntilMs || elapsedMs <= connectHoldUntilMs' in RS
      and 'connectHoldUntilMs = elapsedMs + CONNECT_FULL_PCM_MS' in RS)
check('MainActivity earTuneFloorDb -42.0 원복 (v309 문턱 완화 -48.0 원복 · 이어폰 폰 마이크 기본 문턱)',
      '@Volatile private var earTuneFloorDb = -42.0' in KT
      and '@Volatile private var earTuneFloorDb = -48.0' not in KT)
check('헤더 주석 v315 원복 명시 · 기존 v284 Lazy Connect 설명 유지',
      'v315: 🔁 v309 문턱 완화 원복' in DG_KT
      and 'v284: ⚡ 무음 대기 과금 차단 (Lazy WebSocket Connect)' in DG_KT
      and '연결 0건 = 과금 0원' in DG_KT)

# ======================================================================
print('\n[③ MainActivity.kt — sttEngine native/deepgram + SpeechRecognizer 실시간 경로]')
# ======================================================================
check('KEY_STT_ENGINE = "stt_engine_v315" 상수',
      'const val KEY_STT_ENGINE = "stt_engine_v315"' in KT)
check('JsBridge @JavascriptInterface setSttEngine(mode): String / getSttEngine(): String + SharedPreferences 저장',
      '@JavascriptInterface\n        fun setSttEngine(mode: String): String {' in KT
      and 'aiPrefs.edit().putString(KEY_STT_ENGINE, m).apply()' in KT
      and 'if (sttEngineMode() != m)' in KT
      and '@JavascriptInterface\n        fun getSttEngine(): String = sttEngineMode()' in KT)
check('normalizeSttEngine — "deepgram" 만 정밀 · 기본 "native" · sttEngineMode 기본값 "native"',
      'private fun normalizeSttEngine(mode: String?): String {' in KT
      and 'val m = (mode ?: "").trim().lowercase()' in KT
      and 'return if (m == "deepgram") "deepgram" else "native"' in KT
      and 'aiPrefs.getString(KEY_STT_ENGINE, "native")' in KT)
sl = kt_fun(KT, 'startListenNow')
check('startListenNow — engineAllowsDeepgram = (sttEngineMode() != "native") || earphoneMode || tutorListenActive',
      'val engineAllowsDeepgram = (sttEngineMode() != "native") || earphoneMode || tutorListenActive' in sl)
check('native 기본이면 Deepgram 건너뜀 · deepgram/핸즈프리/튜터만 startDeepgram · 조건에 engineAllowsDeepgram 포함',
      'if (!tutorBasicActive && (deepgramFirstOn() || tutorListenActive) && engineAllowsDeepgram && activeDeepgramKey().isNotBlank() && isNetworkAvailable()) {\n            startDeepgram(gen, langTag)\n            return\n        }' in sl
      and sl.find('engineAllowsDeepgram') < sl.find('if (whisperFirstOn()) {')
      and sl.find('if (whisperFirstOn()) {') < sl.find('listenWithRecognizer(gen, langTag, continuing, wantInterim)'))
check('오프라인 Whisper 경로 유지 — whisperFirstOn · startWhisper · 인터넷 없음/인식기 없음 → Whisper 폴백 그대로',
      'if (whisperFirstOn()) {' in sl and 'startWhisper(gen, langTag)' in sl
      and 'if (!recognizerUnavailable && isNetworkAvailable() && isRecognizerAvailable()) {' in sl
      and 'if (whisperReady()) {\n            startWhisper(gen, langTag)' in sl)
lwr = kt_fun(KT, 'listenWithRecognizer')
check('listenWithRecognizer — EXTRA_PARTIAL_RESULTS 를 native 엔진(비 핸즈프리)일 때 항상 true (실시간 글자)',
      'putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, wantInterim || continuing || ((sttEngineMode() != "deepgram") && !earphoneMode))' in lwr)
check('핸즈프리 가드 유지 — startDeepgram 이 earphoneMode 듀얼 스트림·SCO·주머니 설정을 그대로 넘긴다',
      'if (earphoneMode) {\n            try { ds.setEarphoneLangs(earphoneSl, earphoneTl) } catch (t: Throwable) { }' in KT
      and 'try { ds.setEarphoneBtMic(WhisperSpeech.bluetoothMic) } catch (t: Throwable) { }' in KT
      and 'private fun btHeadphonesConnected(): Boolean {' in KT)
check('기존 v314 TTS 보호 유지 — autoTtsActive · beginListen ttsBusy 재시도 · stopSpeakingForce 그대로',
      '@Volatile private var autoTtsActive = false' in KT
      and 'fun stopSpeakingForce() {\n            stopSpeakingNow()\n        }' in KT
      and 'v314 🔊 자동모드 TTS 보호' in kt_fun(KT, 'beginListen'))

# ======================================================================
print('\n[④ modules/v315-stt.js — 구조 · 1탭 스위치 · 방향 보정 · 관찰자 안전 가드]')
# ======================================================================
check('localStorage 키 jb315_stt_engine(기본 native) · AndroidBridge.setSttEngine 동기화',
      "var STORE_KEY = 'jb315_stt_engine';" in V315
      and "return (m === 'deepgram') ? 'deepgram' : 'native';" in V315
      and "localStorage.setItem(STORE_KEY, m);" in V315
      and "async" not in V315 and "syncNative" in V315)
check('1탭 토글 칩 #v315SttChip — 자동모드 줄(.dlgrow) 안 · 📱 기본 ↔ ⚡ 정밀 · 클릭 toggleEngine',
      "chip.id = 'v315SttChip';" in V315
      and "chip.className = 'v315SttChip';" in V315
      and "var db = byId('dialogBtn');" in V315
      and "chip.addEventListener('click', function(){ toggleEngine(); });" in V315)
check('⚙️ 설정 맨 위 같은 토글 행 #v315SetRow (기본/정밀 버튼 + 설명) — setLead 다음 · setModal 관찰자로 복구',
      "row.id = 'v315SetRow';" in V315 and "bn.id = 'v315SetNative';" in V315 and "bd.id = 'v315SetDeepgram';" in V315
      and "var lead = byId('setLead');" in V315
      and "bn.addEventListener('click', function(){ setEngine('native'); });" in V315
      and "bd.addEventListener('click', function(){ setEngine('deepgram'); });" in V315)
check('토스트 문구 7개 국어 — 비한국어 6개 국어 한글 0건',
      all(lg + ':' in V315 for lg in LANGS)
      and not [lg for lg in LANGS[1:] if HANGUL.search(V315.split("toNative: {")[1].split("toDeepgram: {")[0].split(lg + ": '")[1].split("'")[0])]
      and not [lg for lg in LANGS[1:] if HANGUL.search(V315.split("toDeepgram: {")[1].split("chipNative: {")[0].split(lg + ": '")[1].split("'")[0])])
check('방향 보정 — 자동 감지 · 접두 · parsePair · v314ClearStaleTurn 호출 · 턴 전환 시 지난 턴 비움',
      "function autoPrefix(){ return T_('autoDetect') + ' · '; }" in V315
      and 'function parsePair(txt){' in V315
      and "if(stale){" in V315
      and "if(typeof window.v314ClearStaleTurn === 'function'){" in V315
      and "_lastCommit = pairLabel;" in V315
      and "autoPrefix() + pairLabel" in V315)
check('MutationObserver 안전 가드 — disconnect() + 180ms 디바운스(DIR_DEBOUNCE_MS) + 값 비교(setTextGuarded) + 재진입(_inDir)',
      'var DIR_DEBOUNCE_MS = 180;' in V315
      and "_dirMo.disconnect()" in V315
      and "}, DIR_DEBOUNCE_MS);" in V315
      and 'function setTextGuarded(el, txt){' in V315
      and 'String(el.textContent || \'\') === want' in V315
      and 'var _inDir = false;' in V315
      and "if(_inDir) return false;" in V315
      and '_setMo.disconnect()' in V315
      and '}, 180);' in V315)
check('v314-voice.js 최소 보정 — "자동 감지 · …" 구분 표기를 v314AutoDirPaint 가 덮어쓰지 않는다 (P0 가드 유지)',
      "String(tag.textContent || '').indexOf(' · ') < 0) tag.textContent = want;" in V314
      and 'var _inDirPaint = false, _origDialogLabel = null;' in V314
      and 'if(_inDirPaint) return false;' in V314)

# ======================================================================
print('\n[⑤ quickjs 실동작 — 기본 native · 1탭 전환 · 토스트 · 방향 보정 · 관찰자 가드]')
# ======================================================================
HARNESS = r'''
var window = this; var __lastErr = '';
var __clock = 1000000; var __timers = []; var __tid = 0;
function setTimeout(fn, ms){ __tid++; __timers.push({id:__tid, at:__clock + (ms || 0), fn:fn, dead:false}); return __tid; }
function clearTimeout(id){ for(var i=0;i<__timers.length;i++){ if(__timers[i].id === id) __timers[i].dead = true; } }
function __tick(ms){ var end=__clock+ms; for(var g=0;g<200;g++){ var best=null; for(var i=0;i<__timers.length;i++){ var t=__timers[i]; if(!t.dead&&t.at<=end&&(!best||t.at<best.at)) best=t; } if(!best) break; __clock=best.at; best.dead=true; try{best.fn();}catch(e){__lastErr=String(e);} } __clock=end; }
var setInterval = function(){ return 0; };
var localStorage = { _s:{}, getItem:function(k){ return this._s[k]===undefined?null:this._s[k]; }, setItem:function(k,v){ this._s[k]=String(v); }, removeItem:function(k){ delete this._s[k]; } };
var __all = [];
function __mkEl(id, tag){
  var el = { id:id||'', tagName:tag||'DIV', type:'', textContent:'', value:'', title:'', className:'', hidden:false,
    children:[], parentNode:null, nextSibling:null, _attrs:{}, _ev:{},
    classList:{ _el:null, toggle:function(){} },
    setAttribute:function(k,v){ this._attrs[k]=v; }, getAttribute:function(k){ return this._attrs[k]||''; },
    addEventListener:function(ev,fn){ this._ev[ev]=this._ev[ev]||[]; this._ev[ev].push(fn); },
    click:function(){ var a=this._ev.click||[]; for(var i=0;i<a.length;i++) a[i].call(this); },
    appendChild:function(c){ c.parentNode=this; c.nextSibling=null; this.children.push(c); return c; },
    insertBefore:function(c,ref){ c.parentNode=this; var idx=ref?this.children.indexOf(ref):-1; if(idx<0){this.children.push(c);c.nextSibling=null;} else {this.children.splice(idx,0,c);c.nextSibling=ref;} return c; } };
  el.classList._el = el;
  el.classList.toggle = function(c, on){ var parts=String(el.className||'').split(/\s+/).filter(function(x){return x;}); var has=parts.indexOf(c)>=0; var want=(on===undefined)?!has:!!on; if(want&&!has)parts.push(c); if(!want&&has)parts.splice(parts.indexOf(c),1); el.className=parts.join(' ').trim(); return want; };
  __all.push(el); return el;
}
var __els = {};
function __el(id){ if(!__els[id]) __els[id]=__mkEl(id); return __els[id]; }
function __byId(id){ for(var i=0;i<__all.length;i++){ if(__all[i].id===id) return __all[i]; } return null; }
var __dlgrow=__mkEl('dlgrow'); __dlgrow.appendChild(__el('dialogBtn')); __dlgrow.appendChild(__el('dialogSwitch'));
var __procard=__mkEl('procard'); var __setModal=__el('setModal'); __setModal.firstElementChild=__procard; __procard.parentNode=__setModal; __procard.appendChild(__el('setLead'));
__el('detectTag'); __el('srcLabel'); __el('tgtLabel'); __el('outLang'); __el('inTurnLang'); __el('input'); __el('out'); __el('micLangHint');
var document = { hidden:false, head:{appendChild:function(){}}, addEventListener:function(){}, getElementById:function(id){ return __byId(id)||__els[id]||null; }, createElement:function(tag){ return __mkEl('', tag.toUpperCase()); } };
var __mos=[]; function MutationObserver(cb){ this.cb=cb; this.on=false; __mos.push(this); }
MutationObserver.prototype.observe=function(el){ this.el=el; this.on=true; }; MutationObserver.prototype.disconnect=function(){ this.on=false; };
var __toasts=[]; var __bridge=[]; var __cleared=0;
window.uiLang='ko'; window.listenLang='ko'; window.dialogOn=false;
window.langLabel=function(c){ return c==='en'?'영어':'한국어'; };
window.dialogOther=function(l){ return l==='en'?'ko':'en'; };
window.v215Toast=function(m){ __toasts.push(m); }; window.v313Hidden=function(){ return false; };
window.AndroidBridge={ setSttEngine:function(m){ __bridge.push(String(m)); return m; } };
window.v314ClearStaleTurn=function(){ __cleared++; __el('input').value=''; __el('detectTag').textContent=''; };
window.updateMicLangHint=function(){ __el('micLangHint').textContent = (window.listenLang==='en'?'영어':'한국어') + '로 말씀하세요'; };
'''
ctx = quickjs.Context()
ctx.eval(HARNESS)
ctx.eval(V315)


def J(code):
    return ctx.eval('JSON.stringify((function(){ ' + code + ' })())')


def JS(code):
    return ctx.eval(code)


check('q: 시작 — 기본 엔진 native · 브리지 setSttEngine("native") 동기화 · 칩 "📱 기본" · 설정 행 생성',
      J("return [window.v315.getEngine(), __bridge.slice(), __byId('v315SttChip').textContent, __byId('v315SetRow')?1:0];") == '["native",["native"],"📱 기본",1]')
check('q: 관찰자 2개(dir + setModal) 생성 · 디바운스 180ms 타이머 사용',
      JS("__mos.length") == 2)
JS("__toasts.length=0; __byId('v315SttChip').click();")
check('q: 칩 1탭 → deepgram · localStorage 저장 · 브리지 동기화 · 칩 "⚡ 정밀" · 7개 국어 토스트',
      J("return [window.v315.getEngine(), localStorage.getItem('jb315_stt_engine'), __bridge.slice(), __byId('v315SttChip').textContent, __toasts.length, __toasts[0].indexOf('Deepgram')>=0];")
      == '["deepgram","deepgram",["native","deepgram"],"⚡ 정밀",1,true]')
JS("__byId('v315SetNative').click();")
check('q: 설정 행 📱 기본 버튼 → native 복귀 · 칩 "📱 기본" · 설정 버튼 on 상태 · 한국어 토스트',
      J("return [window.v315.getEngine(), __byId('v315SttChip').textContent, __byId('v315SetNative').className.indexOf('on')>=0, __toasts.length];")
      == '["native","📱 기본",true,2]')
JS("window.uiLang='en'; window.v315.setEngine('deepgram'); __toasts.length=0; window.v315.setEngine('native');")
check('q: 영어 UI — 칩/토스트 현지화(한글 0건)',
      J("return [__byId('v315SttChip').textContent, __toasts[0]];").find('\\u') < 0
      and not HANGUL.search(JS("__toasts[0]"))
      and JS("__byId('v315SttChip').textContent").startswith('📱'))
JS("window.uiLang='ko';")

# 방향 보정 — 자동모드 정상 상태
JS("window.dialogOn=true; window.listenLang='ko'; __el('detectTag').textContent='한국어 → 영어'; __el('input').value='삼성 AI'; __el('srcLabel').textContent='한국어'; __el('tgtLabel').textContent='영어'; __el('outLang').textContent='영어'; __el('micLangHint').textContent='한국어로 말씀하세요';")
check('q: 자동모드 정상 — 듣는 차례(한국어 → 영어)와 같으면 라벨 그대로 (변경 없음)',
      JS("window.v315.dirFix()") is False and JS("__el('detectTag').textContent") == '한국어 → 영어')
# 화면 엇갈림 (스샷: 상단 영어 → 한국어, 입력 한국어, 하단 한국어 → 영어)
JS("window.listenLang='en'; __el('srcLabel').textContent='영어'; __el('tgtLabel').textContent='한국어'; __el('outLang').textContent='한국어'; __el('input').value='삼성 간 AI 시각 능력 빠르게 향상.'; __el('detectTag').textContent='한국어 → 영어';")
check('q: 턴 전환 — 지난 턴 입력·라벨 남아 있으면 v314ClearStaleTurn 호출로 비우고 새 듣는 차례(영어 → 한국어)로 칠한다',
      JS("window.v315.dirFix()") is True and JS("__cleared") == 1
      and JS("__el('input').value") == '' and JS("__el('detectTag').textContent") == '영어 → 한국어'
      and JS("__el('srcLabel').textContent") == '영어' and JS("__el('tgtLabel').textContent") == '한국어')
# 실제 번역 방향이 듣는 차례와 다른데 화면에 남은 경우 → 자동 감지 · 구분 표기
JS("__el('input').value='삼성 AI 시각 능력 빠르게 향상.'; __el('detectTag').textContent='한국어 → 영어';")
check('q: 실제 번역 방향이 듣는 차례와 다르면 하단 라벨을 "자동 감지 · 한국어 → 영어"로 명확히 구분',
      JS("window.v315.dirFix()") is True and JS("__el('detectTag').textContent") == '자동 감지 · 한국어 → 영어')
# v314AutoDirPaint 가 cur 로 덮어쓴 경우 다시 구분 표기 재적용
JS("__el('detectTag').textContent='영어 → 한국어';")
check('q: v314AutoDirPaint 가 현재 차례로 덮어써도 실제 번역 방향 기억(_lastCommit)으로 구분 표기를 다시 입힌다',
      JS("window.v315.dirFix()") is True and JS("__el('detectTag').textContent") == '자동 감지 · 한국어 → 영어')
# 번역 중… 은 건드리지 않는다
JS("__el('detectTag').textContent='번역 중…';")
check('q: "번역 중…" 표시는 건드리지 않는다',
      JS("window.v315.dirFix()") is False and JS("__el('detectTag').textContent") == '번역 중…')
# 자동모드 아님 → 아무것도 안 바꾼다
JS("window.dialogOn=false; window.listenLang='en'; __el('srcLabel').textContent='한국어'; __el('detectTag').textContent='한국어 → 영어';")
check('q: 수동 모드(dialogOn=false)에서는 방향 보정을 하지 않는다',
      JS("window.v315.dirFix()") is False and JS("__el('srcLabel').textContent") == '한국어')
# 관찰자 — 값 변경 시 디바운스(180ms) 뒤 한 번만 실행 · disconnect 후 재연결
JS("window.dialogOn=true; window.listenLang='ko'; __el('srcLabel').textContent='영어'; __el('tgtLabel').textContent='한국어'; __el('detectTag').textContent='한국어 → 영어'; __el('input').value='안녕'; __el('outLang').textContent='한국어';")
JS("__mos[0].cb();")
check('q: 관찰자 콜백 직후에는 아직 실행 안 함(디바운스 대기) · 관찰 중 상태',
      JS("__el('srcLabel').textContent") == '영어' and JS("__mos[0].on") is True)
JS("__tick(200);")
check('q: 180ms 뒤 디바운스 실행 — 라벨 보정 + disconnect/재observe · 타이머 중복 없음',
      JS("__el('srcLabel').textContent") == '한국어' and JS("__el('tgtLabel').textContent") == '영어'
      and JS("__el('outLang').textContent") == '영어' and JS("__mos[0].on") is True and JS("__lastErr") == '')
JS("var __c0 = window.v315.paint();")
check('q: 값 비교 가드 — 이미 같은 값이면 DOM 쓰기·변경 없음 (paint/재진입 안전)',
      JS("window.v315.dirFix()") is False and JS("window.v315.paint()") is None)
# 설정 행이 사라졌으면 setModal 관찰자가 복구
JS("var old=__byId('v315SetRow'); old.parentNode.children.splice(old.parentNode.children.indexOf(old),1); old.id='gone'; __mos[1].cb(); __tick(220);")
check('q: 설정 행이 다시 그려져 사라지면 setModal 관찰자(180ms)가 같은 행을 복구한다',
      JS("!!__byId('v315SetRow')") is True and JS("__byId('v315SetNative') != null") is True and JS("__lastErr") == '')

# ======================================================================
print('\n[⑥ 회귀 앵커 — v313/v314 기능 유지]')
# ======================================================================
check('v313Hidden 폴링 skip · v314 자동모드 TTS 보호 · 주머니 격리 앵커 유지',
      "window.v313Hidden === 'function' && window.v313Hidden('v315SttPoll')" in V315
      and 'function v314PocketWatch(){' in V314 and 'function v314ClearStaleTurn(){' in V314
      and 'window.v314AutoDirPaint = v314AutoDirPaint;' in V314)
check('v310DirectionTick 자동모드 위임 · Deepgram Lazy Connect 앵커 유지',
      "if(typeof window.dialogOn !== 'undefined' && window.dialogOn && typeof window.v314AutoDirPaint === 'function'){" in V310
      and 'if (!streamsOpened) {' in DG_KT and 'openStreamsNow()' in DG_KT)
check('v205~v314 기존 테스트 파일 유지 + v315 테스트 추가',
      all(os.path.exists(os.path.join(ROOT, 'tests', f)) for f in
          ['v205_menu_booklet_total_order.py', 'v284_deepgram_lazy_connect.py', 'v309_deepgram_sensitivity_and_tts_pad.py',
           'v313_perf_and_tts_fix.py', 'v314_auto_tts_pocket_direction.py', 'v315_native_stt_and_dg_revert.py']))

print('\n' + '=' * 70)
if fails:
    print('FAILED %d / %d:' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('v315 %d개 검사 전부 통과 ✅' % checks[0])
print('ALL_PASS')
