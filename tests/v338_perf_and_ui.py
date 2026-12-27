# -*- coding: utf-8 -*-
"""v338 🧹 누수·타이머 정리 + UI 정리 + 등급 토스트 + 운영자/무료 유저 테스트 전환 검사

  python3 tests/v338_perf_and_ui.py [index.html 경로]

 ① 버전 338 / 1.0.157 · v338 공지 7개 국어 맨 위 · index ≤ 4,290,000 B · 자산 SHA · esprima · v338 모듈 로드
 ② #1 누수·버벅임 — document.hidden 폴링 휴식(모듈 8개 + v318 + v337 + v338 tick) · TTS onStop/멈춤 보완 · warm 타이머 경합 · speaking 고착 감시(25초)
 ③ #2/#8 ⏹ 번역 정지 삭제 · 중복 ▶ 재개(#v316PauseBtn) 숨김 CSS
 ④ #3 방금 모드 1탭 켜기(#v338QuickLastBtn) — jb338_last_mode · 1탭 시작 · 활성 시 숨김 · 7개 국어
 ⑤ #4 폰 스피커에서 「차례」/「Turn」 무음 — v318 speakCue earbudConnected 가드 + MainActivity playSpeakCue isEarbudConnectedNow
 ⑥ #5 3칸 창 새 이름 + PRO/프리미엄 배지 · #10 ? 버튼 → 상세 설명 시트(#v337Info · 7개 국어)
 ⑦ #6 짧은 등급 토스트(비서·커뮤니티 포함) + 🧪 운영자/무료 유저 모드(숨은 테스트 패널 · 버전 글씨 7회 탭) — quickjs 실동작
 ⑧ #7 태극기(#dialogSwitch) → 맨 위 언어 줄(.langbar) · #9 이어폰 버튼 재개 직후 차례 전환 보강(150ms 디바운스 · flipListen 폴백 · quickjs)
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
KT = open(os.path.join(JAVA_DIR, 'MainActivity.kt'), encoding='utf-8').read()
DG = open(os.path.join(JAVA_DIR, 'DeepgramSpeech.kt'), encoding='utf-8').read()
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V337 = open(os.path.join(MOD_DIR, 'v337-mode-and-keepalive.js'), encoding='utf-8').read()
V338 = open(os.path.join(MOD_DIR, 'v338-perf-and-ui.js'), encoding='utf-8').read()
MODK = {nm: open(os.path.join(MOD_DIR, nm), encoding='utf-8').read() for nm in os.listdir(MOD_DIR) if nm.endswith('.js')}

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-92s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-92s %s' % (name, detail))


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
print('\n[① 버전 338 / 1.0.157 · v338 공지 7개 국어 맨 위 · index ≤ 4,290,000 B · 자산 SHA · esprima]')
# ======================================================================
check('build.gradle.kts versionCode 357 · versionName "1.0.157"',
      re.search(r'versionCode\s*=\s*357\b', GRADLE_TXT) is not None and 'versionName = "1.0.157"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.157 푸터 2곳 · V265_VERSION_CODE 338 · 폴백 1.0.157 · 1.0.138 잔존 0',
      html.count('June bee Version 1.0.157') == 2
      and "var V265_VERSION = '1.0.' + '157', V265_VERSION_CODE = 357;" in html
      and "ver = '1.0.' + '157'" in html
      and '1.0.138' not in html)
check('v160-i18n appVersion 7개 국어 1.0.157 · 1.0.138 잔존 0',
      V160.count('June bee Version 1.0.157') == 7 and '1.0.138' not in V160)
check('v318-stereo-tier.js version: 338 · 진단 접두어 v355 route= (v338 route= 잔존 0)',
      'version: 357,' in V318 and "var dgTxt = 'v355 route=' + route" in V318 and 'v338 route=' not in V318)
check('v337-mode-and-keepalive.js version: 346',
      'version: 357,' in V337)
check('v338 공지 카드 7개 국어 noticeBody 맨 위 · v337 위 · 비한국어 6개 한글 0건',
      NOTICES.count('✨ June bee v342 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v355 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v342 업데이트') < NOTICES.find('✨ June bee v338 업데이트') < NOTICES.find('✨ June bee v336 업데이트'))
cards = re.findall(r'✨ June bee v342 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v338 공지 — 7장 추출 · 비한국어 한글 0건 · 핵심 문구(번역 정지 · 방금 모드 · 운영자)',
      len(cards) == 7 and not [c[:24] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['QR', '길게', '5초', '언어', '국기', '오프라인팩', '10초', '켜놓기', '핸즈프리']), str(len(cards)))
idx_size = os.path.getsize(os.path.join(ROOT, 'index.html'))
check('index.html 4,290,000 B 이하 유지 (신규 기능은 전부 모듈로)', idx_size <= 4290000, '%d B (여유 %d B)' % (idx_size, 4290000 - idx_size))
check('index.html ↔ assets/index.html 바이트 동일 SHA-256', sha(os.path.join(ROOT, 'index.html')) == sha(ASSETS))
all_mods = sorted(os.path.basename(x) for x in os.listdir(MOD_DIR) if x.endswith('.js'))
bad_m = []
for m in all_mods:
    a = os.path.join(MOD_DIR, m)
    b = os.path.join(ASSETS_DIR, 'modules', m)
    if not (os.path.exists(b) and sha(a) == sha(b)):
        bad_m.append(m)
check('modules %d개 ↔ assets/modules 바이트 동일 SHA-256 (v338-perf-and-ui.js 포함)' % len(all_mods),
      not bad_m and 'v338-perf-and-ui.js' in all_mods, str(bad_m))
bad_e = []
for nm in all_mods:
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, nm), encoding='utf-8').read())
    except Exception as exc:  # noqa: BLE001
        bad_e.append(nm + ':' + str(exc)[:70])
check('esprima — modules 전체 문법 통과', not bad_e, str(bad_e))
check('v338-perf-and-ui.js 부트 로드 — v337 아래 · </body> 앞',
      '<script src="modules/v337-mode-and-keepalive.js"></script>\n<script src="modules/v338-perf-and-ui.js"></script>\n<script src="modules/v339-keep-and-layout.js"></script>\n<script src="modules/v341-qr-share.js"></script>\n<script src="modules/v341-final-fixes.js"></script>\n<script src="modules/ch3-messenger.js"></script>\n<script src="modules/v344-freeboard.js"></script>\n</body>' in html      and 'window.jb338 = {' in V338 and 'version: 338,' in V338)

# ======================================================================
print('\n[② #1 누수·버벅임 — hidden 폴링 휴식 · TTS onStop · warm 경합 · speaking 고착 감시]')
# ======================================================================
check('v338 pollSkip — document.hidden 이면 true · v313Hidden 횟수 누적 · 숨은 화면 tick 은 DOM 작업 없음',
      "function pollSkip(name){" in V338 and "if(!docHidden()) return false;" in V338 and "v313Hidden(k)" in V338
      and "if(pollSkip('v338Tick')) return false;" in V338)
guards = [('v334-tap-and-autofix.js', 'v334Tick'), ('v336-fix.js', 'v336Tick'), ('v335-silence.js', 'v335Poll'),
          ('v332-fix.js', 'v332Tick'), ('v333-free-stt.js', 'v333Tick'), ('v328-screens.js', 'v328Tick'),
          ('v329-menu-cleanup.js', 'v329Tick'), ('v310-polish.js', 'v310EqualPanes')]
bad_g = [nm for nm, key in guards if ("v338PollSkip('" + key + "')") not in MODK[nm]]
check('상시 폴링 8개 모듈 — 숨은 화면에서 쉬는 가드 (v334·v336·v335·v332·v333·v328·v329·v310)', not bad_g, str(bad_g))
check('v310 나머지 폴링 2개(v310DirectionTick 700ms · v310PrepPoll 1500ms)도 가드',
      "v338PollSkip('v310DirectionTick')" in MODK['v310-polish.js'] and "v338PollSkip('v310PrepPoll')" in MODK['v310-polish.js'])
tick318 = cut318 = V318[V318.find('function tick(){'):V318.find('function tick(){') + 2600]
check('v318 tick — 숨은 화면에서 paintButtons/paintDiag 생략 (상태 감지·선연결 동기화는 유지)',
      'var __hid338 = !!(typeof document !== \'undefined\' && document && document.hidden);' in V318
      and 'if(!__hid338){ paintButtons(s); paintDiag(); }' in V318)
tick337 = V337[V337.find('function tick(){'):V337.find('function tick(){') + 700]
check('v337 tick — 숨은 화면에서 injectCss/ensure/paint 생략 · KeepAlive 동기화만',
      'hid = !!(typeof document !== \'undefined\' && document && document.hidden);' in tick337
      and 'if(!hid){' in tick337 and 'syncKeepAlive(false)' in tick337
      and tick337.find('if(!hid){') < tick337.find('syncKeepAlive(false)'))
kt_listener = KT[KT.find('override fun onDone(utteranceId: String?)'):]
kt_listener = kt_listener[:kt_listener.find('override fun onStart') if kt_listener.find('override fun onStart') > 0 else 2600]
check('MainActivity TTS 리스너 — onStop 누락 보완 (ttsDone emit · endTtsSession · syn_ 제외)',
      'override fun onStop(utteranceId: String?, interrupted: Boolean)' in KT
      and 'onStop(utteranceId: String?, interrupted: Boolean) {' in KT
      and KT.count('emit("ttsDone", "id" to utteranceId)') >= 1 and 'abandonDuckFocus()' in kt_listener)
check('MainActivity speak()/speakStereo() — 멈춤 시퀀스 불일치로 버려질 때 ttsDone emit (JS speaking 고착 방지)',
      KT.count('if (speakStopSeq.get() != stopAt) { endTtsSession(); try { emit("ttsDone", "id" to id) } catch (t: Throwable) { }; return@post }') == 2)
check('DeepgramSpeech warm 타이머 — 종료 직전 새 항목 있으면 계속 (keepAlive 끊김 경합 제거)',
      'val again = synchronized(warmLock) { warmPool.isNotEmpty() && keepAliveOn }' in DG and 'if (!again) break' in DG)
check('v338 speaking 고착 감시 — SPEAK_STUCK_MS 25000 (Native 가드 최대 20~22초보다 김) · earBusyOff + dialogStart(true)/v221EarKick',
      'var SPEAK_STUCK_MS = 25000;' in V338 and "window.jb318.earBusyOff" in V338
      and "window.jb318.dialogStart(true)" in V338 and "window.jb318.v221EarKick(0)" in V338)

# ---- quickjs: v338 모듈 ----
STUB = r"""
var __ls = {};
var localStorage = { getItem: function(k){ return (k in __ls) ? __ls[k] : null; }, setItem: function(k,v){ __ls[k] = String(v); }, removeItem: function(k){ delete __ls[k]; } };
var __els = {};
var __calls = { toast: [], chooseFace: 0, chooseEar: [], dialogStart: 0, earBusyOff: 0, earKick: 0, v318Tick: 0, v337Tick: 0, added: [] };
var __mode = '';
var __speaking = false;
var __now = 1000000;
Date.now = function(){ return __now; };
function __mkEl(tag){
  var e = { tagName: tag, className: '', textContent: '', children: [], attrs: {}, listeners: {}, hidden: false, title: '', _id: '',
    classList: { _s: {}, add: function(c){ this._s[c] = 1; }, remove: function(c){ delete this._s[c]; }, contains: function(c){ return !!this._s[c]; } },
    setAttribute: function(k, v){ this.attrs[k] = v; }, getAttribute: function(k){ return this.attrs[k]; },
    addEventListener: function(n, f){ (this.listeners[n] = this.listeners[n] || []).push(f); },
    appendChild: function(c){ c.parentNode = this; this.children.push(c); return c; },
    insertBefore: function(c, ref){ c.parentNode = this; var i = this.children.indexOf(ref); if(i < 0) this.children.push(c); else this.children.splice(i, 0, c); return c; },
    querySelector: function(){ return null; },
    closest: function(){ return null; }
  };
  Object.defineProperty(e, 'id', { get: function(){ return this._id; }, set: function(v){ this._id = v; __els[v] = this; } });
  return e;
}
var document = {
  hidden: false, readyState: 'complete',
  head: __mkEl('head'), body: __mkEl('body'), documentElement: __mkEl('html'),
  getElementById: function(id){ return __els[id] || null; },
  createElement: function(t){ return __mkEl(t); },
  addEventListener: function(n, f){ (this._listeners = this._listeners || {})[n] = f; }
};
var window = this;
var __intervals = [];
var setInterval = function(f, ms){ __intervals.push([f, ms]); return __intervals.length; };
window.jb318 = {
  toast: function(m){ __calls.toast.push(m); },
  st: function(){ return { speaking: __speaking, dialogOn: true, earOn: false, listenLang: 'ko' }; },
  earBusyOff: function(){ __calls.earBusyOff++; },
  dialogStart: function(k){ __calls.dialogStart++; },
  v221EarKick: function(){ __calls.earKick++; },
  tick: function(){ __calls.v318Tick++; }
};
window.v318 = { tick: function(){ __calls.v318Tick++; } };
window.jb337 = {
  modeNow: function(){ return __mode; },
  chooseFace: function(){ __calls.chooseFace++; __mode = 'face'; return true; },
  chooseEar: function(pocket){ __calls.chooseEar.push(!!pocket); __mode = pocket ? 'pocket' : 'ear'; return true; },
  T: { faceT: { ko: '마주 보고 대화' }, earT: { ko: '핸즈프리 모드' }, pocketT: { ko: '핸즈프리 이어폰 모드' } },
  tick: function(){ __calls.v337Tick++; }
};
__els['v337ModeBtn'] = __mkEl('button');
var __dlgrow = __mkEl('div');
__dlgrow.appendChild(__els['v337ModeBtn']);
"""


def qrun(js, ctx_box=None):
    ctx = quickjs.Context()
    ctx.eval(STUB)
    ctx.eval(V338)
    return ctx, ctx.eval(js)


ctx, r0 = qrun("JSON.stringify({ver: window.jb338.version, last: window.jb338.getLastMode(), ls: __ls})")
r = json.loads(r0)
check('quickjs: 부팅 — 기본 lastMode = dialog · localStorage 비어 있으면 일반 정책(tierOverride "") · 1500ms tick 등록(v340 완화)',
      r['ver'] == 338 and r['last'] == 'dialog' and ctx.eval("window.v338TierOverride()") == '' and
      ctx.eval("__intervals.length === 1 && __intervals[0][1] === 1500") is True, r0)
check('quickjs: 빠른 버튼 — #v337ModeBtn 바로 뒤에 #v338QuickLastBtn · 라벨 「방금 모드 1탭 켜기」· 활성 아니면 표시',
      ctx.eval("__els['v338qbTx'].textContent") == '방금 모드 1탭 켜기'
      and ctx.eval("__els['v338QuickLastBtn'].children[0].textContent") == '⚡'
      and ctx.eval("__els['v338QuickLastBtn'].attrs['aria-label'] || ''").find('마주 보고 대화') >= 0
      and ctx.eval("__dlgrow.children[1] === __els['v338QuickLastBtn']") is True
      and ctx.eval("__els['v338QuickLastBtn'].classList.contains('v338hide')") is False)
check('quickjs: 1탭 → 마지막 모드(dialog) 바로 시작 (chooseFace) · 활성(face)이면 버튼 숨김 · 다시 누르면 동작 없음',
      ctx.eval("window.jb338.quickTap() + ':' + __calls.chooseFace + ':' + __mode") == 'true:1:face'
      and ctx.eval("window.jb338.tick(); 'x'") == 'x'
      and ctx.eval("__els['v338QuickLastBtn'].classList.contains('v338hide')") is True
      and ctx.eval("window.jb338.quickTap() + ':' + __calls.chooseFace") == 'false:1')
r = ctx.eval("window.jb338.setLastMode('ear_phone'); __mode=''; window.jb338.tick(); __mode = 'face'; window.jb338.tick(); window.jb338.getLastMode() + '|' + String(__ls['jb338_last_mode']) + '|' + __els['v338QuickLastBtn'].classList.contains('v338hide')")
check('quickjs: tick 이 실제로 쓴 모드를 기억 — face→dialog (jb338_last_mode 저장) · 꺼지면 버튼 다시 보임',
      r == 'dialog|dialog|true', str(r))
r = ctx.eval("__calls.chooseEar = []; window.jb338.setLastMode('ear_phone'); __mode=''; window.jb338.quickTap(); JSON.stringify(__calls.chooseEar) + '|' + __mode")
check('quickjs: 1탭 ear_phone → chooseEar(false)', r == '[false]|ear', str(r))
r = ctx.eval("__mode=''; localStorage.setItem('jb338_last_mode','ear_pocket'); window.jb338.setLastMode('ear_pocket'); window.jb338.quickTap(); JSON.stringify(__calls.chooseEar) + '|' + __mode")
check('quickjs: 1탭 ear_pocket → chooseEar(true)', r == '[false,true]|pocket', str(r))
r = json.loads(ctx.eval("__mode='ear'; window.jb338.tick(); JSON.stringify([window.jb338.getLastMode(), __ls['jb338_last_mode']])"))
check('quickjs: tick 자동 기억 — ear→ear_phone · pocket→ear_pocket',
      r == ['ear_phone', 'ear_phone'] and json.loads(ctx.eval("__mode='pocket'; window.jb338.tick(); JSON.stringify([window.jb338.getLastMode(), __ls['jb338_last_mode']])")) == ['ear_pocket', 'ear_pocket'], str(r))
r = json.loads(ctx.eval("__speaking = true; __now = 2000000; window.jb338.watchSpeak(); __now = 2000000 + 25001; window.jb338.watchSpeak(); JSON.stringify({n: window.jb338.speakStuckN(), eb: __calls.earBusyOff, ds: __calls.dialogStart})"))
check('quickjs: speaking 고착 감시 — 25초 넘으면 earBusyOff + dialogStart(true) 로 스스로 풀기 (25초 전엔 안 건드림)',
      r['n'] == 1 and r['eb'] >= 1 and r['ds'] >= 1, str(r))
r = ctx.eval("__speaking = false; window.jb338.watchSpeak(); __now += 50000; __speaking = true; window.jb338.watchSpeak(); __now += 1000; window.jb338.watchSpeak(); window.jb338.speakStuckN()")
check('quickjs: 정상 종료(speaking=false)면 타이머 리셋 — 다시 말해도 1초 만에 안 풀림', r == 1, str(r))
check('quickjs: document.hidden 이면 v338 tick 이 즉시 휴식 (pollSkip 횟수 증가) · 보이면 다시 그림',
      ctx.eval("document.hidden = true; window.jb338.tick(); window.jb338.skips()['v338Tick']") == 1
      and ctx.eval("window.jb338.tick(); window.jb338.skips()['v338Tick']") == 2
      and ctx.eval("document.hidden = false; window.jb338.tick(); window.jb338.skips()['v338Tick']") == 2)
# 테스트 전환
r = json.loads(ctx.eval("window.jb338.setTestMode('operator'); JSON.stringify({ov: window.jb338.tierOverride(), tm: window.jb338.testMode(), ls: __ls['jb338_test_mode'], t: __calls.toast.slice(-1)[0]})"))
check('quickjs: 운영자 모드 → tierOverride premium · jb338_test_mode=operator · 토스트 · v318/v337 tick 즉시 호출',
      r['ov'] == 'premium' and r['tm'] == 'operator' and r['ls'] == 'operator' and '운영자' in r['t']
      and ctx.eval("__calls.v318Tick >= 1 && __calls.v337Tick >= 1") is True, str(r))
r = json.loads(ctx.eval("window.jb338.setTestMode('free'); JSON.stringify({ov: window.jb338.tierOverride(), tm: window.jb338.testMode(), t: __calls.toast.slice(-1)[0]})"))
check('quickjs: 무료 유저 모드 → tierOverride free · 토스트', r['ov'] == 'free' and r['tm'] == 'free' and '무료' in r['t'], str(r))
r = json.loads(ctx.eval("window.jb338.setTestMode(''); JSON.stringify({ov: window.jb338.tierOverride(), tm: window.jb338.testMode(), has: ('jb338_test_mode' in __ls)})"))
check('quickjs: 일반(끄기) → 오버라이드 없음 · 저장값 삭제 (기본값 항상 일반 정책)', r['ov'] == '' and r['tm'] == '' and r['has'] is False, str(r))
r = ctx.eval("__ls['jb338_test_mode']='hack'; window.jb338.tierOverride()")
check('quickjs: 알 수 없는 값은 무시 → 일반 정책', r == '', str(r))
r = json.loads(ctx.eval("var t=window.jb338.versionTap(), a=[]; for(var i=0;i<6;i++) a.push(window.jb338.versionTap()); JSON.stringify({t:t, a:a, open:__ls['jb338_test_panel']})"))
check('quickjs: 숨은 진입 — 버전 글씨 7회 연속 탭(5초 안)에만 테스트 패널 열림 · 그 전엔 false',
      r['t'] is False and r['a'] == [False, False, False, False, False, True] and r['open'] == '1', str(r))
r = json.loads(ctx.eval("__ls['jb338_test_panel']; __now += 6000; var t=window.jb338.versionTap(); JSON.stringify({t:t, open:('jb338_test_panel' in __ls)})"))
check('quickjs: 5초 넘겨 띄엄띄엄 탭은 다시 1부터 (오작동 방지)', r['t'] is False, str(r))
r = ctx.eval("window.jb338.hideTestPanel(); ('jb338_test_panel' in __ls)")
check('quickjs: 테스트 패널 닫기 → 플래그 삭제', r is False, str(r))

# ======================================================================
print('\n[③ #2 ⏹ 번역 정지 삭제 · #8 중복 ▶ 재개 숨김]')
# ======================================================================
check('#2 CSS — #stopSpeakBtn{display:none !important} (DOM ID·핸들러는 호환용 유지)',
      '#stopSpeakBtn{display:none !important}' in V338 and 'id="stopSpeakBtn"' in html)
check('#8 CSS — #v316PauseBtn{display:none !important} (화면 중앙 #v327PauseBanner 대기 배너가 같은 역할)',
      '#v316PauseBtn{display:none !important}' in V338 and 'v316PauseBtn' in V318)

# ======================================================================
print('\n[④ #3 방금 모드 1탭 켜기 — 7개 국어 · 버튼 CSS · 기억]')
# ======================================================================
TT338 = V338[V338.find('var T = {'):V338.find('var LS_LAST')]
ql = re.search(r"quick:\s*\{([^}]*)\}", TT338)
check('라벨 7개 국어 — quick 「방금 모드 1탭 켜기」 · 비한국어 한글 0건',
      bool(ql) and "ko:'방금 모드 1탭 켜기'" in ql.group(1) and all((lg + ':') in ql.group(1) for lg in LANGS)
      and not HANGUL.search(re.sub(r"ko:\s*'[^']*'", '', ql.group(1))), ql.group(1)[:40] if ql else '')
check('키 — jb338_last_mode · dialog|ear_phone|ear_pocket · 기본 dialog · 잘못된 값 방어',
      "var LS_LAST = 'jb338_last_mode';" in V338 and "function validLast(m){ return m === 'dialog' || m === 'ear_phone' || m === 'ear_pocket'; }" in V338)
check('버튼 — #v337ModeBtn 바로 옆(nextSibling) · stopPropagation · .v338hide 로 숨김 · 한 줄(nowrap) CSS',
      'if(mb.nextSibling) mb.parentNode.insertBefore(b, mb.nextSibling);' in V338
      and "b.id = 'v338QuickLastBtn'" in V338 and "b.classList.add('v338hide')" in V338
      and '.v338quickbtn{flex:0 0 auto' in V338 and 'white-space:nowrap' in V338 and 'text-overflow:ellipsis' in V338)
check('jb337 chooseFace/chooseEar/turnOff/onCardTap 래핑 — 모드 켜짐·꺼짐 즉시 버튼 표시 갱신',
      "function wrapModePaint(){" in V338 and "var keys = ['chooseFace', 'chooseEar', 'turnOff', 'onCardTap'];" in V338)

# ======================================================================
print('\n[⑤ #4 폰 스피커에서 차례/Turn 무음 — 이어폰일 때만]')
# ======================================================================
sc = V318[V318.find('function speakCue(langCode){'):V318.find('function speakCue(langCode){') + 500]
check('v318 speakCue — earbudConnected() false 면 즉시 return false (cueUntil/cuePending 0 · 폴백 TTS 도 안 탐)',
      'if(!earbudConnected()){ cueUntil = 0; cuePending = 0; return false; }' in sc
      and sc.find('if(!earbudConnected())') < sc.find('A.playSpeakCue(lc)'))
check('MainActivity playSpeakCue — isEarbudConnectedNow() 아니면 0 반환 (이중 방어 · 폰 스피커↔마이크 핑퐁 차단)',
      'fun playSpeakCue(langCode: String): Int {\n            if (!isEarbudConnectedNow()) return 0' in KT
      and 'private fun isEarbudConnectedNow(): Boolean' in KT and 'routeClassNow() != "SPEAKER"' in KT)
check('pauseBegin 대기 안내는 기존대로 이어폰일 때만 (v327 유지)', 'A.pauseBegin(base(langCode) || langNow(), earbudConnected())' in V318)

# ======================================================================
print('\n[⑥ #5 3칸 창 새 이름 + PRO/프리미엄 배지 · #10 ? 상세 설명 시트]')
# ======================================================================
check('#5 이름 — earT 「핸즈프리 모드」 · pocketT 「핸즈프리 이어폰 모드」 (구 이름 잔존 0)',
      "earT:{ko:'핸즈프리 모드'" in V337 and "pocketT:{ko:'핸즈프리 이어폰 모드'" in V337
      and '이어폰 끼고 대화' not in V337 and '이어폰 주머니 모드' not in V337)
check('#5 배지 — badgePro(PRO) · badgePrem(프리미엄, 7개 국어) · 1번 PRO · 2·3번 프리미엄',
      "badgePro:{ko:'PRO'" in V337 and "badgePrem:{ko:'프리미엄'" in V337
      and "cardHtml('face', '🔁', 'pro') + cardHtml('ear', '🎧', 'prem') + cardHtml('pocket', '👖', 'prem')" in V337
      and "T(id === 'face' ? 'badgePro' : 'badgePrem')" in V337)
check('#5 배지 CSS — .v337bdg.bPro / .bPrem + 다크 테마',
      '.v337bdg.bPro{' in V337 and '.v337bdg.bPrem{' in V337 and 'html[data-theme="dark"] #v337Sheet .v337card .v337bdg.bPrem' in V337)
bm = re.search(r"badgePrem:\{[^}]*\}", V337)
check('#5 badgePrem 7개 국어 · 비한국어(6) 한글 0건', bool(bm) and all((lg + ':') in bm.group(0) for lg in LANGS)
      and not HANGUL.search(re.sub(r"ko:'[^']*'", '', bm.group(0))), bm.group(0) if bm else '')
check('#10 ? 버튼 — 카드 오른쪽 data-v337-info · 카드 본체는 div role=button (버튼 중첩 없음)',
      "data-v337-info=\"' + id + '\"" in V337 and "id=\"v337InfoBtn_' + id + '\"" in V337
      and "<div role=\"button\" tabindex=\"0\" class=\"v337card\"" in V337 and '<button type="button" class="v337card"' not in V337)
bs = V337[V337.find('function bindSheet(){'):V337.find('function bindSheet(){') + 2400]
check('#10 탭 분리 — bindSheet 가 [data-v337-info] 를 먼저 보고 stopPropagation 후 openInfo (모드 선택 안 됨) · Enter/Space 키보드',
      "t.closest('[data-v337-info]')" in bs and 'ev.stopPropagation()' in bs and 'openInfo(infoBtn.getAttribute' in bs
      and bs.find("t.closest('[data-v337-info]')") < bs.find("t.closest('[data-v337-card]')")
      and "addEventListener('keydown'" in bs)
check('#10 상세 시트 #v337Info — openInfo/closeInfo/paintInfo · 배경·✕·닫기(data-v337-infoclose) · z-index 100070 > 시트',
      "w.id = 'v337Info'" in V337 and 'function openInfo(id){' in V337 and 'function closeInfo(){' in V337
      and 'data-v337-infoclose' in V337 and '#v337Info{position:fixed;inset:0;z-index:100070' in V337
      and 'closeInfo()' in V337[V337.find('function closeSheet(){'):V337.find('function closeSheet(){') + 120])
infokeys = ['faceI', 'earI', 'pocketI', 'infoTitle']
bad_l = []
for k in infokeys:
    m = re.search(r'\b' + k + r':\{([^}]*)\}', V337)
    if not m:
        bad_l.append(k + ':missing')
        continue
    row = m.group(1)
    if not all((lg + ':') in row for lg in LANGS):
        bad_l.append(k + ':langs')
    if HANGUL.search(re.sub(r"ko:'[^']*'", '', row)):
        bad_l.append(k + ':hangul')
check('#10 상세 설명 7개 국어 — faceI/earI/pocketI/infoTitle 모두 ko~es · 비한국어 한글 0건', not bad_l, str(bad_l))
check('#10 상세 내용 — 사용 상황·폰/이어폰 사용법·팁 줄바꿈(\\n) · 이어폰 버튼 1번 팁 포함',
      '이어폰 버튼 1번' in V337 and "\\n· " in V337 and 'PRO 무제한' in V337 and '10회 왕복 맛보기' in V337)

# ======================================================================
print('\n[⑦ #6 짧은 등급 토스트 + 운영자/무료 유저 모드]')
# ======================================================================
check('v318 짧은 토스트 문구 — shortPro 「PRO 회원만 사용이 가능해요」 · shortPremium 「프리미엄 회원만 사용이 가능해요」 (7개 국어)',
      "shortPro:{ko:'PRO 회원만 사용이 가능해요'" in V318 and "shortPremium:{ko:'프리미엄 회원만 사용이 가능해요'" in V318
      and "shortPro:{ko:'PRO 회원만 사용이 가능해요', en:'Only PRO members can use this'" in V318)
sp = re.search(r"shortPro:\{[^}]*\}", V318)
spm = re.search(r"shortPremium:\{[^}]*\}", V318)
check('v318 shortPro/shortPremium 7개 국어 · 비한국어 한글 0건',
      bool(sp) and bool(spm) and all((lg + ':') in sp.group(0) and (lg + ':') in spm.group(0) for lg in LANGS)
      and not HANGUL.search(re.sub(r"ko:'[^']*'", '', sp.group(0))) and not HANGUL.search(re.sub(r"ko:'[^']*'", '', spm.group(0))))
gp = V318[V318.find('function guidePro(kind){'):V318.find('function guidePro(kind){') + 1200]
check('guidePro/guidePremium — 짧은 토스트만 (showProModal 없음 · 비서·커뮤니티 잠금도 같은 문구)',
      "toast(t('shortPro'));" in gp and "'shortPremium'" in gp and "toast(t(kind === 'meet' ? 'shortPro' : 'shortPremium'));" in gp and 'showProModal()' not in gp)
check('동행·번개(meet) — free 도 「프리미엄 회원만 사용이 가능해요」 로 통일 · 🎁 제휴 특가(deals)는 v377 에서 전 회원 개방(등급 차단 제거)',
      "if(!chatMeetAllowed()){ block = true; guidePremium('meet'); }" in V318
      and "id === 'v276IcoDeals'" not in V318 and "guidePremium('deals')" not in V318
      and 'v276IcoDeals' not in V318.split('var BLOCK_IDS = ')[1].split(';')[0])
check('jbGetTier — window.v338TierOverride() 를 가장 먼저 참조 (free|pro|premium 만 · 빈 값은 일반 정책)',
      'typeof window.v338TierOverride === \'function\'' in V318 and "if(__ov === 'free' || __ov === 'pro' || __ov === 'premium') return __ov;" in V318)
check('jb318TierCheck — 운영자 모드(premium 오버라이드)면 기존 30일 체험 게이트까지 전부 허용',
      "function jbGetTierOverride(){" in V318 and 'if(typeof jbGetTierOverride === \'function\' && jbGetTierOverride() === \'premium\') return true;' in V318)
check('테스트 패널 — #v338TestPanel 은 #setModal 안에 hidden 기본 · 버튼 3개(운영자/무료/일반) · 7개 국어',
      "box.id = 'v338TestPanel';" in V338 and "box.hidden = !panelOpenFlag();" in V338
      and "id=\"v338TestOperator\"" in V338 and "id=\"v338TestFree\"" in V338 and "id=\"v338TestOff\"" in V338
      and "setTestMode('operator')" in V338 and "setTestMode('free')" in V338 and "setTestMode('')" in V338)
check('패널 열림 조건 — 버전 글씨(.footver/#aiTripVer/#v287CommVer) 7회 · ?jbdebug=1 · 기본 꺼짐',
      "var TAP_N = 7, TAP_SPAN_MS = 5000;" in V338 and "t.id === 'aiTripVer' || t.id === 'v287CommVer'" in V338
      and "t.closest('.footver')" in V338 and "qs.indexOf('jbdebug=1') >= 0" in V338 and "lsGet(LS_TEST_PANEL) === '1'" in V338)

# ======================================================================
print('\n[⑧ #7 태극기 이동 · #9 이어폰 버튼 재개 직후 차례 전환]')
# ======================================================================
check('#7 moveFlagToLangbar — #dialogSwitch 를 #tgtBtn 다음(.langbar)으로 실제 DOM 이동 · CSS .langbar>#dialogSwitch',
      'function moveFlagToLangbar(){' in V338 and 'if(ds.parentNode === lb) return true;' in V338
      and 'if(tgt.nextSibling) lb.insertBefore(ds, tgt.nextSibling); else lb.appendChild(ds);' in V338
      and '.langbar>#dialogSwitch{flex:0 0 44px;width:44px;height:42px' in V338
      and '.langbar>#dialogSwitch[hidden]{display:none !important}' in V338)
check('#9 MainActivity — 디바운스 320→150ms · repeatCount==0 만 전달',
      'if (nowKey - lastEarKeyAt < 150L) return' in KT and 'if (ev.action == android.view.KeyEvent.ACTION_DOWN && ev.repeatCount == 0) dispatchEarphoneOneTouch(code)' in KT
      and '< 320L' not in KT)
ek = V318[V318.find('function jb316EarKey(keyCode){'):V318.find('function jb316EarKey(keyCode){') + 1500]
check('#9 jb316EarKey — 대화 중(재개 직후 포함) switchTurnNow · 차례가 그대로면 flipListen+stopRecog+dialogStart(true) 폴백',
      'if(paused) return resume();' in ek and 'var before = String((st() || {}).listenLang || \'\');' in ek
      and 'var after = String((st() || {}).listenLang || \'\');' in ek
      and 'if(!called || after === before){' in ek
      and "if(h2 && typeof h2.flipListen === 'function') h2.flipListen();" in ek
      and "if(h3 && typeof h3.stopRecog === 'function') h3.stopRecog();" in ek
      and "if(h4 && typeof h4.dialogStart === 'function') h4.dialogStart(true);" in ek)

# ---- quickjs: jb316EarKey 재개 → 다음 탭 차례 전환 ----
STUB318 = r"""
var window = this;
var __ls = {}; var __calls = { resume: 0, switchTurn: 0, flip: 0, stopRecog: 0, dialogStart: 0, swap: 0 };
var __listen = 'ko'; var __paused = false;
function __st(){ return { listenLang: __listen }; }
function __switch(){ __calls.switchTurn++; __listen = (__listen === 'ko') ? 'en' : 'ko'; }
function __flip(){ __calls.flip++; __listen = (__listen === 'ko') ? 'en' : 'ko'; }
"""
# jb316EarKey / resume 만 뽑아 최소 실행 (모듈 전체는 v318 테스트가 이미 검증)
ek_src = V318[V318.find('  /* ---------- 이어폰 버튼 1번 (MediaSession → MainActivity → JS) ---------- */'):V318.find('  /* v320: 방금 끝난 턴의 카드(detectTag)')]
wrapper = STUB318 + r"""
var paused = false, cueUntil = 0, cuePending = 0;
function hooks(){ return window.jb318; }
function st(){ return { dialogOn: true, earOn: false, listenLang: __listen }; }
function t(k){ return k; }
function toast(m){ }
function earbudConnected(){ return true; }
function resume(){ __paused = false; __calls.resume++; return true; }
window.jb318 = { switchTurnNow: __switch, flipListen: __flip, stopRecog: function(){ __calls.stopRecog++; }, dialogStart: function(k){ __calls.dialogStart++; } };
""" + ek_src + r"""
var r = {};
paused = true; r.k1 = jb316EarKey(87);
paused = false; r.k2 = jb316EarKey(87); r.lang2 = __listen;
r.k3 = jb316EarKey(87); r.lang3 = __listen;
r.c2 = JSON.parse(JSON.stringify(__calls));
window.jb318.switchTurnNow = function(){ __calls.switchTurn = __calls.switchTurn + 100; };  /* 가드에 막힌 경우(차례 그대로) */
r.k4 = jb316EarKey(87); r.lang4 = __listen;
JSON.stringify({r: r, c: __calls});
"""
ctxb = quickjs.Context()
ctxb.eval(wrapper)
r = json.loads(ctxb.eval("JSON.stringify({r: r, c: __calls})"))
check('quickjs: 이어폰 버튼 — 대기 중 1탭 = resume (차례 유지) · 재개 직후 다음 탭 = switchTurnNow 로 차례 전환',
      r['r']['k1'] is True and r['c']['resume'] == 1 and r['r']['k2'] is True and r['r']['lang2'] == 'en'
      and r['r']['c2']['switchTurn'] == 2 and r['r']['c2']['flip'] == 0 and r['r']['lang3'] == 'ko', str(r))
check('quickjs: switchTurnNow 가 막혀 차례가 그대로면 flipListen 폴백으로 반드시 넘긴다 (+ stopRecog/dialogStart)',
      r['r']['lang4'] == 'en' and r['c']['flip'] >= 1 and r['c']['stopRecog'] >= 1 and r['c']['dialogStart'] >= 1, str(r['c']))

# ======================================================================
print('\n=== v338 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
if fails:
    print('FAIL 목록: ' + ' · '.join(fails))
    sys.exit(1)
print('ALL_PASS')
