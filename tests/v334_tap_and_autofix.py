# -*- coding: utf-8 -*-
"""v334 🎤 한 번 눌러 말하기(1탭 1턴) · 일반 자동모드 에코 가드 · 진단 바 여백 · 이전 「EN ·」 라벨 정리 검사

  python3 tests/v334_tap_and_autofix.py [index.html 경로]

 ① 버전 334 / 1.0.134 · 진단 칩 v334 prefix · v334 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB · 모듈 로드
 ② 수동 1탭 말하기 — 「한 번 눌러 말하기」 버튼 2곳(위/아래) · 1회 탭 → ■ + 「듣고 있습니다…」 → 자동 종료(1턴) → 🎤 복귀
    · 다시 탭하면 즉시 종료 · PTT(누르고 말하기) 그대로 · 7개 국어 라벨
 ③ 일반 자동모드 에코 가드 — TTS 종료 3.5초 안 · 직전 TTS 문장 유사도(jb334Echo) · dialogHandle 필터에 연결
 ④ 하단 진단 바 — 하단 툴바에 도킹 + 본문/최근 목록 여백 · 최근 목록 추가 시 맨 아래 따라가기 · 이전 EN · 라벨 정리
 ⑤ 이어폰 자동모드 여유 — JS 안전망 3600ms → Deepgram 1400ms (폰 마이크 2500 → 1000 그대로)
 ⑥ MainActivity — kind 3(자동+이어폰 MediaSession) 포커스는 USAGE_MEDIA (SCO 재진입 차단)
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
GRADLE_PATH = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')
KT = open(KT_PATH, encoding='utf-8').read()
GRADLE_TXT = open(GRADLE_PATH, encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V334 = open(os.path.join(MOD_DIR, 'v334-tap-and-autofix.js'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-82s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-82s %s' % (name, detail))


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
print('\n[① 버전 334 / 1.0.134 · v334 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB · 모듈 로드]')
# ======================================================================
check('build.gradle.kts versionCode 334 · versionName "1.0.134"',
      re.search(r'versionCode\s*=\s*351\b', GRADLE_TXT) is not None and 'versionName = "1.0.151"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.151 푸터 2곳 · V265_VERSION_CODE 335 · 폴백 1.0.151 · 1.0.134 잔존 0',
      html.count('June bee Version 1.0.151') == 2
      and "var V265_VERSION = '1.0.' + '151', V265_VERSION_CODE = 351;" in html
      and "ver = '1.0.' + '151'" in html
      and '1.0.134' not in html)
check('v160-i18n appVersion 7개 국어 1.0.151 · 1.0.134 잔존 0',
      V160.count('June bee Version 1.0.151') == 7 and '1.0.134' not in V160)
check('v318-stereo-tier.js 버전 상수 version: 335 · 진단 칩 접두어 v351 route= (v334 route= 잔존 0)',
      'version: 351,' in V318 and "var dgTxt = 'v351 route=' + route" in V318 and 'v334 route=' not in V318)
check('v334 공지 카드 7개 국어 · v335 아래 · v333 위 · 비한국어 6개 한글 0건',
      NOTICES.count('✨ June bee v334 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v351 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v335 업데이트') < NOTICES.find('✨ June bee v334 업데이트') < NOTICES.find('✨ June bee v333 업데이트'))
cards = re.findall(r'✨ June bee v334 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v334 공지 — 7장 추출 · 비한국어 한글 0건 · 핵심 문구(한 번 눌러 말하기·에코·SCO·진단 바·EN)',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['한 번 눌러 말하기', '에코', 'SCO', '진단 바', 'EN ·']), str(len(cards)))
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
check('modules %d개 ↔ assets/modules 바이트 동일 SHA-256 (v334-tap-and-autofix.js 포함)' % len(all_mods), not bad_m, str(bad_m))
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
check('v334-tap-and-autofix.js 부트 로드 — v333-free-stt.js 아래 · </body> 앞',
      '<script src="modules/v333-free-stt.js"></script>\n<script src="modules/v334-tap-and-autofix.js"></script>\n<script src="modules/v335-silence.js"></script>\n<script src="modules/v336-fix.js"></script>\n<script src="modules/v337-mode-and-keepalive.js"></script>\n<script src="modules/v338-perf-and-ui.js"></script>\n<script src="modules/v339-keep-and-layout.js"></script>\n<script src="modules/v341-qr-share.js"></script>\n<script src="modules/v341-final-fixes.js"></script>\n<script src="modules/ch3-messenger.js"></script>\n<script src="modules/v344-freeboard.js"></script>\n</body>' in html      and 'window.jb334Echo = echoDrop;' in V334 and "window.jb334 = { version: 334" in V334)

# ======================================================================
print('\n[② 수동 1탭 말하기 — 한 번 눌러 말하기 버튼 · 자동 종료 1턴 · PTT 유지]')
# ======================================================================
check('index.html — V334Tap/V334Off 훅 · window.jb334Tap/jb334TW 노출 (V334W 상태)',
      'var V334W=null;' in html
      and 'function V334Off(){V334W=null}' in html
      and 'window.jb334Tap=V334Tap;window.jb334TW=function(){return V334W}' in html)
TAP = func_src(html, 'V334Tap')
check('V334Tap(w) — 같은 쪽을 다시 누르면 즉시 종료(pcCutNow/stopListen) · 새 탭이면 V334Off→clearMicLock→stopDialog→이어폰모드 끔→v156HoldAbortTimers→startListen(w,false,false)',
      'if(V334W===w){V334Off();pcCutNow(w)||stopListen();return 0}' in TAP
      and "clearMicLock();stopDialog();v235EarOffForMode('mic');v156HoldAbortTimers();V334W=w;startListen(w,false,false);return 1" in TAP)
HS = func_src(html, 'holdStart')
check('holdStart(누르고 말하기) — 누르면 1탭 상태 취소(V334Off) · PTT 동작 그대로',
      'if(e && e.preventDefault) e.preventDefault();\n    V334Off();\n    pointerHolding = true;' in HS
      and 'startListen(w, false, false);' in HS)
DS = func_src(html, 'dialogStart')
check('dialogStart(자동모드) — 켜면 1탭 상태 취소(V334Off)',
      'if(typeof window !== \'undefined\' && window.jb318Paused && window.jb318Paused()) return;\n    V334Off();' in DS)
# startListen 의 onend/onerror — 1탭 상태 자동 해제 (말 끝나면 자동 종료 → 🎤 복귀)
SL = func_src(html, 'startListen')
check('startListen r.onresult/r.onend/r.onerror — 1탭도 같은 수동 경로 · onend/onerror 에서 V334Off(자동 종료 → 대기 복귀)',
      SL.count("if(V334W===w)V334Off();") == 2
      and "listening = false; stateOf(w,'idle'); if(V334W===w)V334Off();\n        if(lockedListen){" in SL
      and "listening = false; stateOf(w,'idle'); if(V334W===w)V334Off();\n        var code = ev && ev.error;" in SL
      and 'pcCutNow(w)' in html and 'finishListenTranslation(w)' in SL)
check('1탭도 기존 침묵 대기·끝 신호 경로 그대로 — startListen 이 AND.setSilenceMs(holdSilMs) · pointerHolding 아니면 GATHER_MS(700)',
      'var holdSilMs = isLocked ? lockWaitMs(w) : ((w === \'tgt\') ? GATHER_MS_2 : GATHER_MS);' in SL
      and 'if(!isLocked && pointerHolding) holdSilMs = HOLD_SILENCE_MS;' in SL
      and 'GATHER_MS = jbWaitMs();' in html and 'var JB_WAIT_MS_V152 = 700;' in html)
check('v334 모듈 — 1탭 버튼 2곳(#v334TapSrc/#v334TapTgt)을 각 micBtn/micBtn2 뒤에 주입 · click → window.jb334Tap(w)',
      "'v334TapSrc', 'v334TapSrcIc', 'v334TapSrcLab', 'v334TapSrcSub', 'src'" in V334
      and "'v334TapTgt', 'v334TapTgtIc', 'v334TapTgtLab', 'v334TapTgtSub', 'tgt'" in V334
      and 'src.parentNode.insertBefore(b1, src.nextSibling);' in V334
      and 'tgt.parentNode.insertBefore(b2, tgt.nextSibling);' in V334
      and "if(typeof window.jb334Tap === 'function') window.jb334Tap(w);" in V334)
check('v334 모듈 — 활성 표시 ■ + 「듣고 있습니다…」(.on · aria-pressed · 아이콘 🎤↔■) · 25초 안전 상한',
      "var icx = on ? '■' : '🎤', l1 = on ? T('tapOn') : T('tap'), l2 = on ? T('tapOnSub') : T('tapSub');" in V334
      and "if(b.classList) b.classList.toggle('on', !!on);" in V334
      and 'var V334_TAP_MAX_MS = 25000;' in V334 and 'window.jb334Tap(a)' in V334)
for lg in LANGS:
    check('v334 7개 국어 라벨 — %s (tap · tapSub · tapOn · tapOnSub · tapAria · tapOnAria)' % lg,
          len(re.findall(r'(?:^|[,{\s])%s: ' % re.escape(lg), V334)) >= 6)

# --- quickjs: v334 모듈 실제 동작 (버튼 주입 · 클릭 · 활성 표시 · 진단 클래스 · setSilenceMs 래핑) ---
V334_STUB = r'''
var window = globalThis;
var __els = {}, __created = [];
function __cl(){ var s={}; return { add:function(c){s[c]=1}, remove:function(c){delete s[c]},
  contains:function(c){return !!s[c]}, toggle:function(c,on){ if(on) s[c]=1; else delete s[c]; return !!on; } }; }
function __node(tag, id){
  var n = { tagName:tag||'div', id:id||'', style:{}, textContent:'', innerHTML:'', className:'', title:'',
    children:[], classList:__cl(), _attrs:{}, _ls:{}, hidden:false,
    setAttribute:function(k,v){ this._attrs[k]=String(v); },
    getAttribute:function(k){ return (k in this._attrs)? this._attrs[k] : null; },
    addEventListener:function(t,f){ this._ls[t]=f; },
    click:function(){ if(this._ls.click) this._ls.click({ preventDefault:function(){}, stopPropagation:function(){} }); },
    appendChild:function(c){ this.children.push(c); if(c && c.id) __els[c.id]=c; if(c && c.innerHTML){ var re=/id="([^"]+)"/g, mm; while((mm=re.exec(c.innerHTML))){ if(!__els[mm[1]]) __els[mm[1]]=__node('span', mm[1]); } } return c; },
    insertBefore:function(c, ref){ this.children.push(c); if(c && c.id) __els[c.id]=c; if(c && c.innerHTML){ var re=/id="([^"]+)"/g, mm; while((mm=re.exec(c.innerHTML))){ if(!__els[mm[1]]) __els[mm[1]]=__node('span', mm[1]); } } return c; },
    querySelector:function(){ return null; } };
  if(id) __els[id]=n;
  return n;
}
var __row1 = __node('div','microw1'), __row2 = __node('div','microw2');
__els['micBtn'] = __node('button','micBtn'); __els['micBtn'].parentNode = __row1;
__els['micBtn2'] = __node('button','micBtn2'); __els['micBtn2'].parentNode = __row2;
__els['recent'] = __node('div','recent');
__els['v322Diag'] = __node('div','v322Diag');
var document = { readyState:'complete', documentElement: __node('html'), head: __node('head'), body: __node('body'),
  getElementById:function(id){ return __els[id] || null; },
  createElement:function(tag){ var n=__node(tag,''); __created.push(n); return n; },
  addEventListener:function(){}, querySelector:function(){ return null; } };
window.document = document;
window.setInterval = function(){ return 1; };
window.addEventListener = function(){};
window.scrollTo = function(){ window.__scrolled = (window.__scrolled||0)+1; };
window.innerHeight = 800; window.pageYOffset = 600;
window.AndroidNative = { setSilenceMs: function(ms){ (window.__sil=window.__sil||[]).push(ms); } };
window.__jbOn = function(){};
window.jb177 = { ttsOn:function(){ return !!window.__ttsOn; }, state:function(){ return { spokeText: window.__spoke || '' }; } };
window.jb334Tap = function(w){ window.__taps = window.__taps||[]; window.__taps.push(w); return 1; };
window.jb334TW = function(){ return window.__tw || null; };
var __now = 100000000; Date.now = function(){ return __now; };
'''
q = quickjs.Context()
q.eval(V334_STUB)
q.eval(V334)
r = json.loads(q.eval(r"""(() => {
  var o = {};
  o.btnSrc = !!__els['v334TapSrc'] && __els['v334TapSrc'].className.indexOf('v334tap') >= 0;
  o.btnTgt = !!__els['v334TapTgt'] && __els['v334TapTgt'].className.indexOf('v334tap') >= 0;
  o.css = __created.some(function(n){ return n.id === 'v334Style' && n.textContent.indexOf('html.jb334diagon #v322Diag') >= 0 && n.textContent.indexOf('.mic.v334tap') >= 0; });
  o.lab0 = __els['v334TapSrcLab'].textContent;
  o.sub0 = __els['v334TapSrcSub'].textContent;
  o.ic0 = __els['v334TapSrcIc'].textContent;
  __els['v334TapSrc'].click();
  __els['v334TapTgt'].click();
  o.taps = (window.__taps || []).join(',');
  window.__tw = 'src'; window.jb334.tick();
  o.onSrc = __els['v334TapSrc'].classList.contains('on');
  o.icOn = __els['v334TapSrcIc'].textContent;
  o.labOn = __els['v334TapSrcLab'].textContent;
  o.ariaOn = __els['v334TapSrc'].getAttribute('aria-pressed');
  o.tgtOff = !__els['v334TapTgt'].classList.contains('on') && __els['v334TapTgtIc'].textContent === '🎤';
  window.__tw = null; window.jb334.tick();
  o.back = __els['v334TapSrcIc'].textContent === '🎤' && __els['v334TapSrcLab'].textContent === o.lab0 && __els['v334TapSrc'].getAttribute('aria-pressed') === 'false';
  /* 소리 없는 TTS 상태에서 에코 가드 */
  o.echoNoTts = window.jb334Echo('Where is the airport');
  window.__ttsOn = true; window.__spoke = 'Where is the airport?'; window.jb334.tick();
  o.echoDuring = window.jb334Echo('Where is the airport');
  window.__ttsOn = false; window.jb334.tick();
  o.echoSame = window.jb334Echo('Where is the airport');
  o.echoOther = window.jb334Echo('Completely different sentence about dinner');
  __now += 2000;
  o.echoTail = window.jb334Echo('Where is the airport');
  __now += 2000;
  o.echoLate = window.jb334Echo('Where is the airport');
  /* 진단 바 클래스 */
  __els['v322Diag'].style.display = 'block'; window.jb334.tick();
  o.diagOn = document.documentElement.classList.contains('jb334diagon');
  __els['v322Diag'].style.display = 'none'; window.jb334.tick();
  o.diagOff = !document.documentElement.classList.contains('jb334diagon');
  /* setSilenceMs 래퍼: 3600 → 1400 · 그 밖 그대로 */
  window.AndroidNative.setSilenceMs(3600);
  window.AndroidNative.setSilenceMs(700);
  window.AndroidNative.setSilenceMs(2500);
  o.sil = (window.__sil || []).join(',');
  return JSON.stringify(o);
})()"""))
check('quickjs v334 — 버튼 2곳 주입(.v334tap) · CSS 주입 · 초기 라벨(한 번 눌러 말하기) · 아이콘 🎤',
      r['btnSrc'] is True and r['btnTgt'] is True and r['css'] is True and r['lab0'] == '한 번 눌러 말하기'
      and r['ic0'] == '🎤' and r['sub0'] == '1탭 · 자동으로 끝', str(r))
check('quickjs v334 — 클릭 → jb334Tap(src) · jb334Tap(tgt) · 활성 src = .on + ■ + 듣고 있습니다… + aria-pressed true',
      r['taps'] == 'src,tgt' and r['onSrc'] is True and r['icOn'] == '■'
      and r['labOn'] == '듣고 있습니다…' and r['ariaOn'] == 'true' and r['tgtOff'] is True, str(r))
check('quickjs v334 — 듣기 끝(null) → 🎤 · 라벨·aria 원복',
      r['back'] is True, str(r))
check('quickjs v334 — jb334Echo: TTS 중·끝난 직후 같은 문장(3.5초 안) 버림 · 다른 문장 통과 · 2초 뒤 꼬리도 버림 · 4초 뒤 통과',
      r['echoNoTts'] is False and r['echoDuring'] is True and r['echoSame'] is True and r['echoOther'] is False
      and r['echoTail'] is True and r['echoLate'] is False, str(r))
check('quickjs v334 — html.jb334diagon: #v322Diag 표시 중 true · 숨기면 false',
      r['diagOn'] is True and r['diagOff'] is True, str(r))
check('quickjs v334 — setSilenceMs 래퍼: 3600 → 1400 · 700 그대로 · 2500 그대로(v333 래퍼가 1000 으로)',
      r['sil'] == '1400,700,2500', str(r))

# ======================================================================
print('\n[③ 일반 자동모드 에코 가드 — TTS 종료 3.5초 · 직전 TTS 문장 유사도]')
# ======================================================================
DH = func_src(html, 'dialogHandle')
check('dialogHandle — 기존 에코 필터(v156IsSpeakerEcho · v180IsTtsEcho · v177IsEcho)에 window.jb334Echo(q) 추가',
      "|| (typeof window.jb334Echo === 'function' && window.jb334Echo(q))){" in DH
      and 'v156IsSpeakerEcho(q)' in DH and 'v180IsTtsEcho(q)' in DH and 'v177IsEcho(q)' in DH)
check('에코로 버리면 번역·읽기 없이 계속 듣기(restartTimer → dialogStart) — 기존 분기 그대로',
      'clearTimeout(restartTimer);\n      if(dialogOn) restartTimer = setTimeout(dialogStart, v327Gap(V156_SPEAK_GAP_MS));\n      return;' in DH)
check('v334 에코 가드 — VAR ECHO_TAIL_MS 3500 · TTS on/끝 시각(lastTtsEndAt)·문장(lastTtsText) 추적(pollTts)',
      'var ECHO_TAIL_MS = 3500;' in V334 and 'lastTtsEndAt = nowMs();' in V334 and 'lastTtsText = txt;' in V334
      and "window.jb177.ttsOn" in V334 and 'st.spokeText' in V334)
check('v334 에코 가드 — 정규화 일치 · 포함(0.45+) · 낱말 겹침(0.4+) · 2글자 유사도(0.58+) · 앞머리 유사(0.6+)',
      'if(t === s) return true;' in V334 and 'if(sh / lg >= 0.45) return true;' in V334
      and 'if(overlap(q, said) >= 0.4) return true;' in V334 and '>= 0.58) return true;' in V334
      and "(i / n) >= 0.6" in V334 and 'if(t.length < 2 || s.length < 2) return false;' in V334)

# ======================================================================
print('\n[④ 하단 진단 바 여백/위치 · 이전 「EN ·」 라벨 정리]')
# ======================================================================
check('v334 CSS — html.jb334diagon #v322Diag: 하단 툴바 꼭대기에 도킹(불투명 #0b1220 · 둥근 상단 · bottom = sab + 56px)',
      'html.jb334diagon #v322Diag{bottom:calc(var(--jb-sab,0px) + 56px) !important;background:#0b1220 !important;border-radius:10px 10px 0 0 !important' in V334)
check('v334 CSS — html.jb334diagon: body .pad +96px · #recentWrap padding-bottom 34px + scroll-margin +100px · scroll-padding-bottom',
      'html.jb334diagon body .pad{height:calc(var(--jb-barh,60px) + var(--jb-sab,0px) + 96px) !important}' in V334
      and 'html.jb334diagon #recentWrap{padding-bottom:34px !important;scroll-margin-bottom:calc(var(--jb-barh,60px) + var(--jb-sab,0px) + 100px) !important}' in V334
      and 'html.jb334diagon{scroll-padding-bottom:calc(var(--jb-barh,60px) + var(--jb-sab,0px) + 100px) !important}' in V334)
SYN = func_src(V334, 'syncDiag')
check('syncDiag — #v322Diag 표시 여부로 html.jb334diagon 동기화 · tick 1000ms(v340 완화)에서 매번',
      "var on = !!(chip && chip.style && chip.style.display && chip.style.display !== 'none');" in SYN
      and "root.classList.add('jb334diagon')" in SYN and 'setInterval(tick, 1000)' in V334)
check('watchRecent — 「방금 한 말」(#recent) 에 항목이 추가되고 화면이 맨 아래 근처면 맨 아래로 따라가 첫 줄이 가리지 않게',
      'var mo = new MutationObserver(' in V334 and 'mo.observe(rec, { childList: true });' in V334
      and 'window.scrollTo(0, Math.max(' in V334 and 'nearBottom = (y >= h - 140);' in V334)
TR = func_src(html, 'translate')
check('translate() 시작 — 새 번역이 시작되면 이전 「EN ·」 보조 라벨(roman)을 깨끗이 지운다',
      "errEl.hidden = true; roman.textContent='';" in TR)
check('startListen — 새 듣기 시작 때도 이전 「EN ·」 라벨(roman) 지움 (수동 PTT 진행 중 잔존 방지)',
      "stopRecog();\n    pcReset(); roman.textContent='';" in SL)

# ======================================================================
print('\n[⑤ 이어폰 자동모드 말 끝 여유 — JS 3600ms · Deepgram 1400ms]')
# ======================================================================
check('index.html — dialogSilenceMs 이어폰(dialogOn && v318.earbudConnected) 이면 JS 안전망 3600',
      'if(dialogOn&&window.v318.earbudConnected())return 3600;' in func_src(html, 'dialogSilenceMs'))
check('폰 마이크 자동모드 기본값 유지 — V234_DIALOG_SILENCE_MIN_MS 2500 · V326_EN_SILENCE_MIN_MS 2500 · v333 래퍼 2500→1000 그대로',
      'var V234_DIALOG_SILENCE_MIN_MS = 2500;' in html and 'var V326_EN_SILENCE_MIN_MS = 2500;' in html
      and 'if(v === 2500) v = V333_NATIVE_MS;' in open(os.path.join(MOD_DIR, 'v333-free-stt.js'), encoding='utf-8').read())
DSM = func_src(html, 'dialogSilenceMs')
q2 = quickjs.Context()
q2.eval(r'''
var listenLang = 'ko', GATHER_MS = 700, GATHER_MS_2 = 700, dialogOn = false;
var V234_DIALOG_SILENCE_MIN_MS = 2500, V326_EN_SILENCE_MIN_MS = 2500, V334_EAR_SILENCE_MS = 3600, v221EarOn = false;
function getDialogPair(){ return ['ko', 'en']; }
function dialogWaitMs(){ return 700; }
var __ear = false;
var window = { v318: { earbudConnected: function(){ return __ear; } } };
''' + DSM + r'''
;(function(){
  var o = {};
  listenLang = 'ko'; dialogOn = false; __ear = true; o.offEar = dialogSilenceMs();
  listenLang = 'ko'; dialogOn = true; __ear = false; o.onPhone = dialogSilenceMs();
  listenLang = 'ko'; dialogOn = true; __ear = true; o.onEar = dialogSilenceMs();
  listenLang = 'en'; dialogOn = true; __ear = true; o.enEar = dialogSilenceMs();
  listenLang = 'ko'; dialogOn = true; __ear = true; v221EarOn = true; o.handsfree = dialogSilenceMs();
  globalThis.__o = JSON.stringify(o);
})();
''')
r2 = json.loads(q2.eval('globalThis.__o'))
check('quickjs dialogSilenceMs — 자동모드+이어폰 3600(ko/en) · 폰 마이크 2500 · 자동모드 꺼짐 2500 · 핸즈프리(700) 그대로',
      r2 == {'offEar': 2500, 'onPhone': 2500, 'onEar': 3600, 'enEar': 3600, 'handsfree': 700}, str(r2))

# ======================================================================
print('\n[⑥ MainActivity — kind 3 MediaSession 포커스는 USAGE_MEDIA (SCO 재진입 차단)]')
# ======================================================================
RAF = func_src(KT, 'requestAudioFocus')
check('requestAudioFocus — kind 3(자동+이어폰 MediaSession)은 USAGE_MEDIA + STREAM_MUSIC (USAGE_VOICE_COMMUNICATION 은 kind 2 주머니 모드만)',
      'val isMediaFocus = (kind == 3)' in RAF
      and '.setUsage(if (isMediaFocus) AudioAttributes.USAGE_MEDIA else AudioAttributes.USAGE_VOICE_COMMUNICATION)' in RAF
      and 'if (isMediaFocus) AudioManager.STREAM_MUSIC else AudioManager.STREAM_VOICE_CALL' in RAF
      and 'AUDIOFOCUS_GAIN' in RAF and 'focusKind = if (ok) kind else 0' in RAF)
check('startAutoMediaSession / autoScoGuardTick — 포커스 호출(requestAudioFocus(3)) 그대로 · SCO 가드·차단(noSco) 유지',
      'if (!earphoneMode && !btKeepSession) requestAudioFocus(3)' in KT
      and 'autoMediaSession != null && focusKind != 3' in KT and 'requestAudioFocus(3)' in KT
      and 'if (autoStereoNoSco) { amTrack("kickBtSco", "blocked"); return }' in KT
      and 'autoScoGuardTick("speakCue")' in KT and 'autoScoGuardTick("pauseBegin")' in KT)

# ======================================================================
print('\n===== v334 결과: %d checks, %d FAIL =====' % (checks[0], len(fails)))
if fails:
    print('FAILED:')
    for f in fails:
        print('  - ' + f)
    sys.exit(1)
print('ALL PASS')
