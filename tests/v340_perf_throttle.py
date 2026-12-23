# -*- coding: utf-8 -*-
"""v340 ⚡ 성능 대수술 — 폴링 주기 완화 · DOM 중복 쓰기 차단 가드 · 10초 대기 정확도 · v338 P1/P2 핫픽스 검사

  python3 tests/v340_perf_throttle.py [index.html 경로]

  ① 버전 340 / 1.0.145 · v340 공지 7개 국어 맨 위 · index ≤ 4,290,000 B · 자산 SHA · esprima · v340 모듈 로드
  ② modules/v340-perf-throttle.js — 전역 DOM 중복 쓰기 가드(setAttribute/removeAttribute/classList/textContent/hidden/title/className) · 헬퍼(v340Vis/v340SetText/v340SetAttr/v340SetHidden/v340PerfStats)
  ③ P1 — window.v338PollSkip = pollSkip 노출(모듈 8곳 + v339Tick 가드가 실제로 동작) · quickjs typeof function
  ④ P2 #1 — watchSpeak() 가 pollSkip 보다 먼저 (숨은 화면에서도 25초 speaking 고착 감시 유지) · quickjs
  ⑤ P2 #2 — #v338TestPanel 닫기 버튼(#v338TestClose) · sessionStorage 우선(앱 재시작 시 자동 닫힘) · 기존 localStorage 계약 호환 · 챕터 3 유료 잔액 분리 주석
  ⑥ 폴링 주기 완화 — v334·v336·v337 1000ms · v328 1500 · v329/v333/v339 1200 · v332/v335/v338 1500 · v318 유휴 1500/대화 500/경계 타이머 · v310·v307·v311 완화 · v312 1200 유지
  ⑦ DOM 폭주 차단 — v318 queryRoute 완화·paintDiag 가시성/1초 스로틀 · v310 v291CommBaseBar hidden 왕복 제거 · v333 ensureSetBtn dirty check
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
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
V337 = open(os.path.join(MOD_DIR, 'v337-mode-and-keepalive.js'), encoding='utf-8').read()
V338 = open(os.path.join(MOD_DIR, 'v338-perf-and-ui.js'), encoding='utf-8').read()
V339 = open(os.path.join(MOD_DIR, 'v339-keep-and-layout.js'), encoding='utf-8').read()
V340 = open(os.path.join(MOD_DIR, 'v340-perf-throttle.js'), encoding='utf-8').read()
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


# ======================================================================
print('\n[① 버전 340 / 1.0.145 · v340 공지 7개 국어 맨 위 · index ≤ 4,290,000 B · 자산 SHA · esprima · 부트 로드]')
# ======================================================================
check('build.gradle.kts versionCode 345 · versionName "1.0.145"',
      re.search(r'versionCode\s*=\s*345\b', GRADLE_TXT) is not None and 'versionName = "1.0.145"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.145 푸터 2곳 · V265_VERSION_CODE 340 · 폴백 1.0.145 · 1.0.139 잔존 0',
      html.count('June bee Version 1.0.145') == 2
      and "var V265_VERSION = '1.0.' + '145', V265_VERSION_CODE = 345;" in html
      and "ver = '1.0.' + '145'" in html
      and '1.0.139' not in html)
check('v160-i18n appVersion 7개 국어 1.0.145 · 1.0.139 잔존 0',
      V160.count('June bee Version 1.0.145') == 7 and '1.0.139' not in V160)
check('v318 version 340 · 진단 접두어 v345 route= · v337 version 340 · v339 version 340',
      'version: 345,' in V318 and "var dgTxt = 'v345 route=' + route" in V318 and 'v339 route=' not in V318
      and 'version: 345,' in V337 and 'version: 345,' in V339)
check('v340 공지 카드 7개 국어 noticeBody 맨 위 · v339 위 · 비한국어 6개 한글 0건',
      NOTICES.count('✨ June bee v342 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v345 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v342 업데이트') < NOTICES.find('✨ June bee v339 업데이트'))
cards = re.findall(r'✨ June bee v342 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v340 공지 — 7장 추출 · 비한국어 한글 0건 · 핵심 문구(1~2초 · 스크롤 · 10초)',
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
check('modules %d개 ↔ assets/modules 바이트 동일 SHA-256 (v340-perf-throttle.js 포함)' % len(all_mods),
      not bad_m and 'v340-perf-throttle.js' in all_mods, str(bad_m))
bad_e = []
for nm in all_mods:
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, nm), encoding='utf-8').read())
    except Exception as exc:  # noqa: BLE001
        bad_e.append(nm + ':' + str(exc)[:70])
check('esprima — modules 전체 문법 통과', not bad_e, str(bad_e))
check('v340-perf-throttle.js 부트 로드 — v313-perf.js 다음 · v318 앞 · 기존 v339→</body> 앵커 유지',
      '<script src="modules/v313-perf.js"></script>\n<script src="modules/v340-perf-throttle.js"></script>\n' in html
      and html.find('<script src="modules/v340-perf-throttle.js"></script>') < html.find('<script src="modules/v318-stereo-tier.js"></script>')
      and '<script src="modules/v338-perf-and-ui.js"></script>\n<script src="modules/v339-keep-and-layout.js"></script>\n<script src="modules/v341-qr-share.js"></script>\n<script src="modules/v341-final-fixes.js"></script>\n<script src="modules/ch3-messenger.js"></script>\n<script src="modules/v344-freeboard.js"></script>\n</body>' in html)
# ======================================================================
print('\n[② modules/v340-perf-throttle.js — 전역 DOM 중복 쓰기 가드 · 헬퍼]')
# ======================================================================
check('v340 모듈 — window.v340Vis/v340SetText/v340SetAttr/v340SetHidden/v340PerfStats · window.jb340 version 340 · window.v340PollSkip',
      all(k in V340 for k in ['window.v340Vis = v340Vis;', 'window.v340SetText = v340SetText;', 'window.v340SetAttr = v340SetAttr;',
                              'window.v340SetHidden = v340SetHidden;', 'window.v340PerfStats = v340PerfStats;', 'window.v340PollSkip = v340PollSkip;'])
      and 'version: VERSION,' in V340 and 'var VERSION = 345;' in V340)
check('가드 7종 — setAttribute · removeAttribute · classList(add/remove/toggle) · textContent · hidden · title · className',
      all(k in V340 for k in ["E.setAttribute = function(name, value){", "E.removeAttribute = function(name){", "var oAdd = D.add, oRem = D.remove, oTog = D.toggle, oHas = D.contains;",
                              "Object.defineProperty(Node.prototype, 'textContent'", "Object.defineProperty(HTMLElement.prototype, 'hidden'",
                              "Object.defineProperty(HTMLElement.prototype, 'title'", "Object.defineProperty(E, 'className'"])
      and 'installed.setAttribute = true;' in V340 and 'installed.classList = true;')

# ---- quickjs: 전역 DOM 가드 ----
GSTUB = r"""
var window = this;
var __log = { sa: 0, ra: 0, add: 0, rem: 0, tog: 0, tc: 0, cls: 0 };
var Node = { prototype: {} };
Object.defineProperty(Node.prototype, 'textContent', { configurable:true, enumerable:true,
  get: function(){ return this._tc || ''; },
  set: function(v){ __log.tc++; this._tc = String(v); this.childNodes = (String(v) === '') ? [] : [{ nodeType: 3, data: String(v) }]; } });
var Element = { prototype: Object.create(Node.prototype) };
Element.prototype.setAttribute = function(k, v){ __log.sa++; this.attrs[k] = String(v); };
Element.prototype.removeAttribute = function(k){ __log.ra++; delete this.attrs[k]; };
Element.prototype.getAttribute = function(k){ return (k in this.attrs) ? this.attrs[k] : null; };
Element.prototype.hasAttribute = function(k){ return (k in this.attrs); };
Object.defineProperty(Element.prototype, 'className', { configurable:true, enumerable:true,
  get: function(){ return this.attrs['class'] || ''; },
  set: function(v){ __log.cls++; this.attrs['class'] = String(v); } });
var HTMLElement = { prototype: Object.create(Element.prototype) };
Object.defineProperty(HTMLElement.prototype, 'hidden', { configurable:true, enumerable:true,
  get: function(){ return this.hasAttribute('hidden'); },
  set: function(v){ if(v) this.attrs['hidden'] = ''; else delete this.attrs['hidden']; } });
Object.defineProperty(HTMLElement.prototype, 'title', { configurable:true, enumerable:true,
  get: function(){ return this.attrs['title'] || ''; },
  set: function(v){ this.attrs['title'] = String(v); } });
function DOMTokenList(){ this._s = {}; }
DOMTokenList.prototype = {
  contains: function(t){ return !!this._s[t]; },
  add: function(){ __log.add++; for(var i = 0; i < arguments.length; i++) this._s[arguments[i]] = 1; },
  remove: function(){ __log.rem++; for(var i = 0; i < arguments.length; i++) delete this._s[arguments[i]]; },
  toggle: function(t, f){ __log.tog++; var has = !!this._s[t]; var want = (arguments.length > 1) ? !!f : !has; if(want) this._s[t] = 1; else delete this._s[t]; return want; }
};
function mkEl(){ var e = Object.create(HTMLElement.prototype); e.attrs = {}; e.childNodes = []; e.classList = new DOMTokenList(); return e; }
"""
ctx = quickjs.Context()
ctx.eval(GSTUB)
ctx.eval(V340)
r = json.loads(ctx.eval("""(() => {
  var e = mkEl();
  e.setAttribute('aria-label', 'x'); e.setAttribute('aria-label', 'x'); var sa1 = __log.sa;
  e.setAttribute('aria-label', 'y'); var sa2 = __log.sa;
  e.removeAttribute('data-x'); var ra1 = __log.ra;
  e.attrs['data-x'] = '1'; e.removeAttribute('data-x'); e.removeAttribute('data-x'); var ra2 = __log.ra;
  e.classList.remove('on'); var rem1 = __log.rem;
  e.classList.add('on'); e.classList.add('on'); var add1 = __log.add;
  e.classList.toggle('on', true); var tog1 = __log.tog;
  e.classList.toggle('on', false); var tog2 = __log.tog;
  e.hidden = true; e.hidden = true;
  e.title = 'T'; e.title = 'T';
  e.textContent = ''; e.textContent = '';
  e.textContent = 'hi'; e.textContent = 'hi'; var tc1 = __log.tc;
  e.className = 'c1'; e.className = 'c1'; var cls1 = __log.cls;
  var st = window.v340PerfStats();
  return JSON.stringify({ sa1: sa1, sa2: sa2, ra1: ra1, ra2: ra2, rem1: rem1, add1: add1, tog1: tog1, tog2: tog2, tc1: tc1, cls1: cls1,
    hiddenAttr: e.hasAttribute('hidden'), title: e.attrs['title'], skipped: st.skipped, installed: st.installed, ver: st.version });
})()"""))
check('quickjs 가드 — setAttribute 같은 값 2회 → 원본 1회 · 다른 값은 통과 (2회)',
      r['sa1'] == 1 and r['sa2'] == 2, str((r['sa1'], r['sa2'])))
check('quickjs 가드 — removeAttribute 없는 속성은 건너뜀 · 있는 것은 1회만',
      r['ra1'] == 0 and r['ra2'] == 1, str((r['ra1'], r['ra2'])))
check('quickjs 가드 — classList.remove(없음) 0회 · add(이미 있음) 1회 · toggle(on,true) 0회 · toggle(on,false) 1회',
      r['rem1'] == 0 and r['add1'] == 1 and r['tog1'] == 0 and r['tog2'] == 1, str((r['rem1'], r['add1'], r['tog1'], r['tog2'])))
check('quickjs 가드 — textContent 같은 글자 1회만 · className 같은 값 1회만 · hidden/title 중복 스킵',
      r['tc1'] == 1 and r['cls1'] == 1 and r['hiddenAttr'] is True and r['title'] == 'T'
      and r['skipped'].get('textContent', 0) >= 2 and r['skipped'].get('className', 0) == 1
      and r['skipped'].get('hidden', 0) >= 1 and r['skipped'].get('title', 0) >= 1, str(r['skipped']))
check('quickjs v340PerfStats — version 340 · installed 7종 true · skipped 카운터',
      r['ver'] == 345 and all(r['installed'].get(k) for k in ['setAttribute', 'removeAttribute', 'classList', 'textContent', 'hidden', 'title', 'className'])
      and r['skipped'].get('setAttribute', 0) >= 1 and r['skipped'].get('classList.remove', 0) >= 1, str(r['installed']))
r = json.loads(ctx.eval("""(() => {
  var a = mkEl(); a.id = 'visA'; a.hidden = false; var b = mkEl(); b.id = 'visB'; b.hidden = true;
  window.document = { hidden: true, getElementById: function(id){ return id === 'visA' ? a : (id === 'visB' ? b : null); } };
  window.__skipN = 0; window.v313Hidden = function(n){ window.__skipN++; };
  var vA = window.v340Vis('visA'); var vB = window.v340Vis('visB'); var vN = window.v340Vis('nope');
  var hidden2 = window.v340Hidden(); var sk = window.v340PollSkip('x'); window.document.hidden = false; var sk2 = window.v340PollSkip('x');
  a.textContent = 'hello'; var t0 = window.v340SetText(a, 'hello'); a.textContent = 'other'; var t1 = window.v340SetText(a, 'hello'); var t2 = window.v340SetText(a, 'hello'); var t3 = window.v340SetText(a, 'bye');
  var at1 = window.v340SetAttr(a, 'aria-label', 'L'); var at2 = window.v340SetAttr(a, 'aria-label', 'L');
  var h1 = window.v340SetHidden(a, true); var h2 = window.v340SetHidden(a, true);
  return JSON.stringify({ visA: vA, visB: vB, visN: vN,
    hidden2: hidden2, sk: sk, sk2: sk2, t0: t0, t1: t1, t2: t2, t3: t3, txt: a.textContent, at1: at1, at2: at2, h1: h1, h2: h2 });
})()"""))
check('quickjs 헬퍼 — v340Vis(보임 true · hidden false · 없음 false) · v340PollSkip(숨김 true→보임 false)',
      r['visA'] is True and r['visB'] is False and r['visN'] is False and r['hidden2'] is True and r['sk'] is True and r['sk2'] is False, str(r)[:160])
check('quickjs 헬퍼 — v340SetText/SetAttr/SetHidden 은 값이 다를 때만 true (두 번째 호출 false)',
      r['t0'] is False and r['t1'] is True and r['t2'] is False and r['t3'] is True and r['txt'] == 'bye' and r['at1'] is True and r['at2'] is False
      and r['h1'] is True and r['h2'] is False, str(r)[:200])

# ======================================================================
print('\n[③ P1 — window.v338PollSkip = pollSkip 노출 (숨은 화면 가드 실제 동작)]')
# ======================================================================
check('v338-perf-and-ui.js — window.v338PollSkip = pollSkip; 할당 (jb338.pollSkip 만 있던 것 수정)',
      'window.v338PollSkip = pollSkip;' in V338)
guards = [('v334-tap-and-autofix.js', 'v334Tick'), ('v336-fix.js', 'v336Tick'), ('v335-silence.js', 'v335Poll'),
          ('v332-fix.js', 'v332Tick'), ('v333-free-stt.js', 'v333Tick'), ('v328-screens.js', 'v328Tick'),
          ('v329-menu-cleanup.js', 'v329Tick'), ('v310-polish.js', 'v310EqualPanes')]
bad_g = [nm for nm, key in guards if ("typeof window.v338PollSkip==='function'" not in MODK[nm] or ("v338PollSkip('" + key + "')") not in MODK[nm])]
check('상시 폴링 8개 모듈 — typeof window.v338PollSkip === "function" 으로 실제 스킵 (P1 누락 수정 확인)',
      not bad_g, str(bad_g))
check('v339 tick — typeof window.v338PollSkip === "function" && v338PollSkip("v339Tick") 가드 유지',
      "typeof window.v338PollSkip === 'function' && window.v338PollSkip('v339Tick')" in V339)

src338 = open(os.path.join(HERE, 'v338_perf_and_ui.py'), encoding='utf-8').read()
STUB338 = src338.split('STUB = r"""')[1].split('"""')[0]
c338 = quickjs.Context()
c338.eval(STUB338)
c338.eval(V338)
r = json.loads(c338.eval("""(() => {
  var t = typeof window.v338PollSkip;
  document.hidden = true; var a = window.v338PollSkip('probe'); var b = window.v338PollSkip('probe');
  document.hidden = false; var c = window.v338PollSkip('probe');
  return JSON.stringify({ t: t, a: a, b: b, c: c, skips: window.jb338.skips()['probe'] });
})()"""))
check('quickjs: typeof window.v338PollSkip === "function" · document.hidden 이면 true(2회 카운트) · 보이면 false',
      r['t'] == 'function' and r['a'] is True and r['b'] is True and r['c'] is False and r['skips'] == 2, str(r))

# ======================================================================
print('\n[④ P2 #1 — watchSpeak() 를 pollSkip 앞으로 (숨은 화면에서도 speaking 고착 감시)]')
# ======================================================================
tk = V338[V338.find('function tick(){'):]
tk = tk[:tk.find('var tickN = 0;')]
check('v338 tick — watchSpeak() 가 if(pollSkip(\'v338Tick\')) return false; 보다 먼저 · 뒤쪽 중복 호출 없음',
      tk.find('watchSpeak()') >= 0 and tk.find("if(pollSkip('v338Tick')) return false;") > tk.find('watchSpeak()')
      and tk.count('watchSpeak()') == 1)
r = json.loads(c338.eval("""(() => {
  __calls.earBusyOff = 0; __calls.dialogStart = 0; __speaking = false; window.jb338.watchSpeak();
  document.hidden = true; __now = 5000000; __speaking = true; window.jb338.tick();      /* 숨은 화면에서 speaking 시작 */
  __now = 5000000 + 25001; window.jb338.tick();                                          /* 숨은 화면이어도 25초 고착 감지 */
  var n = window.jb338.speakStuckN(); var eb = __calls.earBusyOff; var ds = __calls.dialogStart;
  document.hidden = false;
  return JSON.stringify({ n: n, eb: eb, ds: ds, skips: window.jb338.skips()['v338Tick'] });
})()"""))
check('quickjs: document.hidden 상태에서도 tick → 25초 speaking 고착 → earBusyOff + dialogStart (pollSkip 카운트 증가)',
      r['n'] >= 1 and r['eb'] >= 1 and r['ds'] >= 1 and r['skips'] >= 2, str(r))

# ======================================================================
print('\n[⑤ P2 #2 — #v338TestPanel 닫기 버튼 · sessionStorage 우선 · 기존 계약 호환]')
# ======================================================================
check('닫기 버튼 — #v338TestClose · 7개 국어(tpClose) · hideTestPanel 연결 · CSS .v338tpClose',
      'id="v338TestClose"' in V338 and 'tpClose: {' in V338 and 'hideTestPanel(); });' in V338
      and V338.count('tpClose') >= 5 and '#v338TestPanel .v338tpClose{' in V338)
check('패널 열림 저장 — panelStore() sessionStorage 우선 · 폴백 lsGet(LS_TEST_PANEL) === \'1\' 유지 · hideTestPanel 이 둘 다 삭제 · init 에서 옛 LS 플래그 정리',
      "function panelStore(){" in V338 and "__ss.getItem(LS_TEST_PANEL) === '1'" in V338
      and "return lsGet(LS_TEST_PANEL) === '1';" in V338
      and "__ssH.removeItem(LS_TEST_PANEL)" in V338 and "lsDel(LS_TEST_PANEL)" in V338
      and "if(panelStore()){ lsDel(LS_TEST_PANEL); }" in V338)
check('테스트 등급은 화면·잠금 판정(tierOverride)에만 — 챕터 3 유료 잔액 분리 주석 유지',
      '챕터 3 유료 통화 충전 잔액' in V338 and 'tierOverride' in V338)

# 세션 저장소가 있는 브라우저형 스텁
c2 = quickjs.Context()
c2.eval(STUB338 + r"""
var __ss = {};
var sessionStorage = { getItem: function(k){ return (k in __ss) ? __ss[k] : null; }, setItem: function(k, v){ __ss[k] = String(v); }, removeItem: function(k){ delete __ss[k]; } };
var __card = __mkEl('div'); __card.querySelector = function(){ return null; };
var __sm = __mkEl('div'); __sm.querySelector = function(sel){ return sel === '.procard' ? __card : null; };
__els['setModal'] = __sm; __els['setCloseBtn'] = __mkEl('button');
""")
c2.eval(V338)
r = json.loads(c2.eval("""(() => {
  for(var i = 0; i < 7; i++) window.jb338.versionTap();
  var ssOpen = __ss['jb338_test_panel']; var lsOpen = ('jb338_test_panel' in __ls);
  var box = document.getElementById('v338TestPanel');
  var hidden0 = box ? box.hidden : null;
  var closeHtml = box ? String(box.innerHTML || '') : '';
  window.jb338.hideTestPanel();
  var ssAfter = ('jb338_test_panel' in __ss); var hidden1 = box ? box.hidden : null;
  return JSON.stringify({ ssOpen: ssOpen, lsOpen: lsOpen, hidden0: hidden0, closeHtml: closeHtml, ssAfter: ssAfter, hidden1: hidden1 });
})()"""))
check('quickjs(세션 있음): 7회 탭 → sessionStorage 만 열림(localStorage 미사용) · 패널에 #v338TestClose 버튼 · hideTestPanel → 숨김 + 세션 플래그 삭제',
      r['ssOpen'] == '1' and r['lsOpen'] is False and r['hidden0'] is False and 'id=\"v338TestClose\"' in r['closeHtml']
      and r['ssAfter'] is False and r['hidden1'] is True, str(r)[:220])
check('quickjs(세션 없음 — v338 기존 스텁): versionTap 7회 → __ls[\'jb338_test_panel\'] == "1" (기존 계약 호환)',
      c338.eval("for(var i=0;i<7;i++) window.jb338.versionTap(); __ls['jb338_test_panel']") == '1'
      and c338.eval("window.jb338.hideTestPanel(); ('jb338_test_panel' in __ls)") is False)

# ======================================================================
print('\n[⑥ 폴링 주기 완화 — 150~600ms 상시 폴링 → 1000~2500ms · v318 적응형]')
# ======================================================================
periods = [
    ('v334-tap-and-autofix.js', 'try{ setInterval(tick, 1000); }catch(e7){}', 'setInterval(tick, 150)'),
    ('v336-fix.js', 'try{ setInterval(tick, 1000); }catch(e2){}', 'setInterval(tick, 150)'),
    ('v337-mode-and-keepalive.js', 'try{ setInterval(tick, 1000); }catch(e4){}', 'setInterval(tick, 200)'),
    ('v328-screens.js', 'try{ setInterval(tick, 1500); }catch(e1){}', 'setInterval(tick, 600)'),
    ('v329-menu-cleanup.js', 'try{ setInterval(tick, 1200); }catch(e1){}', 'setInterval(tick, 400)'),
    ('v332-fix.js', 'try{ setInterval(tick, 1500); }catch(e1){}', 'setInterval(tick, 400)'),
    ('v333-free-stt.js', 'try{ setInterval(tick, 1200); }catch(e1){}', 'setInterval(tick, 400)'),
    ('v338-perf-and-ui.js', 'try{ setInterval(function(){ tickN++; tick(); }, 1500); }catch(e8){}', '}, 600); }catch(e8)'),
    ('v339-keep-and-layout.js', 'try{ setInterval(function(){ tickN++; tick(); }, 1200); }catch(e7){}', '}, 400); }catch(e7)'),
]
bad_p = [f for f, new, old in periods if new not in MODK[f] or old in MODK[f]]
check('모듈 9개 tick 주기 — v334 1000 · v336 1000 · v337 1000 · v328 1500 · v329 1200 · v332 1500 · v333 1200 · v338 1500 · v339 1200',
      not bad_p, str(bad_p))
check('v335 silence 폴 1500ms (400 제거) · v335Poll 가드 유지',
      'wrapSilence(); hook(); }, 1500); }catch(eI){}' in MODK['v335-silence.js'] and "v338PollSkip('v335Poll')" in MODK['v335-silence.js'])
check('v318 부팅 — setInterval(tick, 1500) 유휴 · 대화 중에는 tick 이 500ms 보조 타이머 · 10초 대기 경계(setTimeout dueE) · 250ms 상시 폴링 제거',
      'try{ setInterval(tick, 1500); }catch(eT){}' in V318 and 'setInterval(tick, 250)' not in V318
      and "if(active && !v340FastTmr){ try{ v340FastTmr = setInterval(tick, 500); }catch(eF){} }" in V318
      and "else if(!active && v340FastTmr){ try{ clearInterval(v340FastTmr); }catch(eC){} v340FastTmr = 0; }" in V318
      and 'var dueE = PAUSE_SILENCE_MS - (nowMs() - lastActivityAt);' in V318
      and "if(dueE > 0 && dueE < 520){ try{ v340EdgeTmr = setTimeout(" in V318 and 'Math.max(8, dueE)' in V318)
check('v310 주기 완화 — EqualPanes 6000 · MeetPoll 2500 · CommPoll 2500 · IdEnsure 2500 · VisaPoll 1500 · VisaWrap 3000 · PrepPoll 2500 · ViewerPoll 800 · CartPoll 1500 · LangPoll 2500',
      all(k in MODK['v310-polish.js'] for k in [
          "v310EqualPanes(); }, 6000);", 'v310MeetFilterDom(); }\n    }, 2500);', 'v310SyncCommBar();\n        }catch(e0){}\n      }, 2500);',
          'v310IdEnsure();\n      }catch(e){}\n    }, 2500);', "v310VisaUploadCardPaint(); }\n      }catch(e){}\n    }, 1500);",
          'wrapLater();\n    }, 3000);', 'if(anyPrepVisible()) tick(); }, 2500);', '}, 800);\n    return true;\n  }\n\n  /* ===================== B13',
          'v310FixCartOrderNow();\n      }catch(e3){}\n    }, 1500);', '}catch(e18){}\n    }, 2500);'])
      and 'v310DirectionTick(); }, 700);' in MODK['v310-polish.js'])   # 방향 보정 폴은 700ms 유지
check('v307 QaPoll·LangPoll 2000ms · v311 폴 2500ms · v312 tick 1200ms 유지 · 가시성/숨김 가드 유지',
      'v307ApplyQaFilter(); }\n      }catch(e){}\n    }, 2000);' in MODK['v307-polish.js']
      and "v307ApplyLang(); }, 2000); }catch(e11){}" in MODK['v307-polish.js']
      and "v311DockRender(); }\n        }catch(e){}\n      }, 2500);" in MODK['v311-polish.js']
      and 'setInterval(v312Tick, 1200)' in MODK['v312-polish.js'])

# ======================================================================
print('\n[⑦ DOM 변경 폭주 차단 — v318 queryRoute·paintDiag 완화 · v310 hidden 왕복 제거 · v333 dirty check]')
# ======================================================================
check('v318 tick — queryRoute() 를 활성 3번째 tick 마다만(≈1.5초) · 꺼져 있으면 매 1.5초 tick · 기존 가드 앵커 유지',
      'if(!active || (v340TickSeq % 3) === 0) queryRoute();' in V318 and 'v340TickSeq++;' in V318
      and 'if(!__hid338){ paintButtons(s); paintDiag(); }' in V318 and 'paintPocketToggle();' in V318)
pd = V318[V318.find('function paintDiag(force){'):]
pd = pd[:pd.find('/* ---------- 등급 게이트')]
check('v318 paintDiag — 진단 바가 실제로 안 그려지면(getClientRects 0) Native.getAudioDiag() 호출 중단 · 글씨 갱신 900ms 스로틀 (force 는 통과)',
      'if(!force && chip.getClientRects && chip.getClientRects().length === 0) return true;' in pd
      and 'if(!force && v340DiagAt && (nowMs() - v340DiagAt) < 900) return true;' in pd
      and 'var show = !!s.dialogOn;' in pd and "chip.style.display = show ? 'block' : 'none';" in pd)
check('v310 v291CommBaseBar — v310SyncCommBar 가 hidden=false 로 되돌리지 않음(서로 false↔true 왕복 무한 연쇄 제거)',
      'if(box && hide && !box.hidden) box.hidden = hide;' in MODK['v310-polish.js']
      and 'if(box && box.hidden !== hide) box.hidden = hide;' not in MODK['v310-polish.js'])
check('v333 ensureSetBtn — hidden·style.display 값이 다를 때만 쓰기 (dirty check) · ensureFreeBtn b.hidden = !show 유지',
      "if(!!b.hidden !== !show) b.hidden = !show;" in MODK['v333-free-stt.js']
      and "if(b.style && b.style.display !== disp) b.style.display = disp;" in MODK['v333-free-stt.js']
      and 'b.hidden = !show;' in MODK['v333-free-stt.js'])

print('\n' + '=' * 70)
if fails:
    print('FAILED %d / %d:' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('ALL_PASS %d checks' % checks[0])
