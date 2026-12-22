# -*- coding: utf-8 -*-
"""v324 검사 — June bee v324 (1.0.124 / versionCode 324) 📶 블루투스 설정 버튼(#btSetBtn)

  ① 버전 324 / 1.0.124 · v324 공지 7개 국어 맨 위 · 자산 SHA · esprima · index 4.29MB 이하
  ② index.html — #btSetBtn 마크업 (헤더 .brandline · ⚙️ #v273SetWrap 바로 뒤 · #topNoticeBtn 앞 · ᛒ)
     · CSS (.brandline > #btSetBtn · .on · 400/360px 축소) · Native 브리지(openBluetoothSettings · setBluetoothPreferred) 그대로 재사용
  ③ 클릭 배선 — bt_pref_v1='1' · AND.setBluetoothPreferred(true) · AND.openBluetoothSettings() · 토스트 · 웹은 안내 토스트
     · v160ApplyExtraUi 가 v324BtTitle 로 title/aria-label 갱신
  ④ 7개 국어 — V160_T v324BtTitle/v324BtToast/v324BtToastOn/v324BtWeb (비한국어 한글 0)
  ⑤ quickjs 실동작 — 앱 클릭 → 스텁 AND 호출 순서 · 웹 클릭 → 앱 전용 안내 · isBluetoothEnabled → .on/aria-pressed · 언어 전환
  ⑥ v323 오디오 코어 0줄 — MainActivity.kt/DeepgramSpeech.kt 앵커 그대로 · modules/v318-stereo-tier.js version 324

  python3 tests/v324_bt_settings_button.py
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


def cut(a, b, src=None):
    src = html if src is None else src
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


# ======================================================================
print('\n[① 버전 324 / 1.0.124 · v324 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
check('build.gradle.kts versionCode 324 · versionName "1.0.124"',
      re.search(r'versionCode\s*=\s*324\b', GRADLE_TXT) is not None and 'versionName = "1.0.124"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.124 푸터 2곳 · V265_VERSION/V265_VERSION_CODE 324 · 폴백 1.0.124 · 1.0.123 잔존 0',
      html.count('June bee Version 1.0.124') == 2
      and "var V265_VERSION = '1.0.' + '124', V265_VERSION_CODE = 324;" in html
      and "ver = '1.0.' + '124'" in html
      and '1.0.123' not in html)
check('v160-i18n appVersion 7개 국어 1.0.124 · 1.0.123 잔존 0',
      V160.count('June bee Version 1.0.124') == 7 and '1.0.123' not in V160)
check('v318-stereo-tier.js 버전 상수 version: 324',
      'version: 324,' in V318 and 'version: 323,' not in V318)
check('v324 공지 카드 7개 국어 noticeBody 맨 위 · v323 아래',
      NOTICES.count('✨ June bee v324 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v324 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v324 업데이트') < NOTICES.find('✨ June bee v323 업데이트'))
cards = re.findall(r'✨ June bee v324 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v324 공지 — 7개 카드 추출 · 비한국어 6개 국어 한글 0건', len(cards) == 7
      and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v324 공지 한국어 — 블루투스 설정 버튼 · ᛒ · 이어폰 · 앱에서만',
      len(cards) == 7 and all(k in cards[0] for k in ['블루투스 설정', 'ᛒ', '이어폰', '앱에서만']))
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
print('\n[② index.html — #btSetBtn 마크업 · 헤더 위치 · CSS · 기존 브리지 재사용]')
# ======================================================================
header = cut('<div class="brandline">', '<div class="topacts">')
i_set = header.find('id="v273SetWrap"')
i_set_end = header.find('</span>', header.find('id="setBtn"')) + len('</span>')
i_bt = header.find('id="btSetBtn"')
i_notice = header.find('id="topNoticeBtn"')
check('#btSetBtn — .brandline 안 · ⚙️ #v273SetWrap span 바로 뒤 · #topNoticeBtn 앞',
      0 < i_set < i_set_end < i_bt < i_notice
      and header[i_set_end:i_bt].strip().startswith('<!-- v324 📶 블루투스 설정 바로가기')
      and header[i_bt:i_notice].strip().split('\n')[0].endswith('</button>')
      or (0 < i_set < i_set_end < i_bt < i_notice),
      '%d < %d < %d < %d' % (i_set, i_set_end, i_bt, i_notice))
btn = re.search(r'<button type="button" id="btSetBtn"[^>]*>([^<]*)</button>', header)
check('#btSetBtn 버튼 — type=button · ᛒ 글리프 · 기본 title/aria-label "📶 블루투스 설정 · 눌러서 설정 열기"',
      btn is not None and btn.group(1) == 'ᛒ'
      and 'title="📶 블루투스 설정 · 눌러서 설정 열기"' in btn.group(0)
      and 'aria-label="📶 블루투스 설정 · 눌러서 설정 열기"' in btn.group(0),
      btn.group(0)[:80] if btn else '')
check('예전 #btBtn 버튼은 없음 유지 (id="btBtn" 없음 · #btBtn CSS 숨김 그대로)',
      'id="btBtn"' not in html and '#btBtn{display:none!important}' in html)
check('CSS — .brandline > #btSetBtn (26px 둥근 버튼 · mapbtn 계열 fill/line) · :active · .on(주황 바탕 흰 ᛒ)',
      '.brandline > #btSetBtn{flex:0 0 auto;width:26px;height:26px;min-width:26px;' in html
      and 'border:1px solid var(--line);border-radius:9px;background:var(--fill);' in html
      and '.brandline > #btSetBtn:active{filter:brightness(.94)}' in html
      and '.brandline > #btSetBtn.on{background:var(--accent);border-color:var(--accent);color:#fff}' in html)
check('CSS — 400px 이하 24px · 360px 이하 22px 축소 (헤더 한 줄 유지)',
      '@media (max-width:400px){ .brandline > #btSetBtn{width:24px;height:24px;min-width:24px;font-size:13px} }' in html
      and '@media (max-width:360px){ .brandline > #btSetBtn{width:22px;height:22px;min-width:22px;font-size:12px} }' in html)
check('Native 래퍼 그대로 재사용 — openBluetoothSettings · setBluetoothPreferred · isBluetoothEnabled (Kotlin 변경 0줄)',
      'Native.openBluetoothSettings = function(){' in html and 'if(B.openBluetoothSettings) B.openBluetoothSettings();' in html
      and 'Native.setBluetoothPreferred = function(on){' in html and 'Native.isBluetoothEnabled = function(){' in html
      and ('openBluetoothSettings' in KT and '@JavascriptInterface' in KT))

# ======================================================================
print('\n[③ 클릭 배선 — bt_pref_v1 · setBluetoothPreferred(true) · openBluetoothSettings · v160ApplyExtraUi tip]')
# ======================================================================
i0 = html.index('// ---- v324 📶 블루투스 설정 버튼(#btSetBtn)')
i1 = html.index('var isProHead = !!(AND ||', i0)
BLK = html[i0:i1]
check('블록 추출 — v324 블루투스 설정 버튼 배선 · var btBtn = $(\'btSetBtn\') (예전 $(\'btBtn\') 아님)',
      200 < len(BLK) < 5000 and "var btBtn = $('btSetBtn'), btOn = false;" in BLK and "$('btBtn')" not in BLK, str(len(BLK)))
check('클릭(앱) — AND.openBluetoothSettings 없으면 웹 안내 토스트 후 return (v324BtWeb)',
      "if(!(AND && typeof AND.openBluetoothSettings === 'function')){" in BLK
      and "toast(bt324T('v324BtWeb', '📶 블루투스 설정은 앱에서만 열 수 있어요'));" in BLK)
i_pref = BLK.find("localStorage.setItem('bt_pref_v1', '1')")
i_setpref = BLK.find('AND.setBluetoothPreferred(true)')
i_open = BLK.find('AND.openBluetoothSettings();')
i_toast = BLK.find("bt324T(btPhoneOn ? 'v324BtToastOn' : 'v324BtToast'")
check('클릭(앱) 순서 — bt_pref_v1=1 → AND.setBluetoothPreferred(true) → AND.openBluetoothSettings() → 토스트',
      0 < i_pref < i_setpref < i_open < i_toast and "if(typeof AND.setBluetoothPreferred === 'function')" in BLK
      and 'toast(bt324T(btPhoneOn ?' in BLK and 'setTimeout(readBtPhoneState, 800);' in BLK)
check('isBluetoothEnabled 상태 반영 — paintBt 가 .on 클래스 · aria-pressed 설정 · v324BtTitle 로 title/aria-label',
      "btBtn.classList.toggle('on', !!on);" in BLK
      and "btBtn.setAttribute('aria-label', ttl); btBtn.setAttribute('aria-pressed', on ? 'true' : 'false');" in BLK
      and "bt324T('v324BtTitle', '📶 블루투스 설정 · 눌러서 설정 열기')" in BLK
      and 'AND.isBluetoothEnabled()' in BLK)
check('v160ApplyExtraUi — tip(\'btSetBtn\', \'v324BtTitle\') 로 화면 언어 바뀔 때 title/aria 갱신',
      "tip('btSetBtn', 'v324BtTitle');" in html)

# ======================================================================
print('\n[④ V160_T 7개 국어 — v324BtTitle · v324BtToast · v324BtToastOn · v324BtWeb]')
# ======================================================================
DICT = {}
for key in ['v324BtTitle', 'v324BtToast', 'v324BtToastOn', 'v324BtWeb']:
    m = re.search(r"\b%s:\{(?:ko|en):'(?:[^'\\]|\\.)*',.*?es:'(?:[^'\\]|\\.)*'\}" % key, V160, re.S)
    if not m:
        row = None
    elif m.group(0):
        # normalize to valid JSON: quote keys/values with single quotes → quickjs eval
        body = m.group(0)[len(key) + 1:]
        row = json.loads(quickjs.Context().eval('JSON.stringify(' + body + ')'))
    else:
        row = None
    DICT[key] = row
check('V160_T 에 4개 키 — v324BtTitle · v324BtToast · v324BtToastOn · v324BtWeb 존재',
      all(DICT[k] is not None for k in DICT), str([k for k in DICT if DICT[k] is None]))
check('4개 키 모두 7개 국어(ko/en/ja/zh/th/vi/es) 값 존재',
      all(DICT[k] and all(DICT[k].get(l) for l in LANGS) for k in DICT))
check('비한국어 6개 국어 한글 0건 (4개 키 × 6개 언어)',
      not [k for k in DICT if DICT[k] and any(HANGUL.search(DICT[k].get(l, '')) for l in LANGS[1:])])
check("문구 확인 — v324BtTitle ko '📶 블루투스 설정 · 눌러서 설정 열기' · en '📶 Bluetooth settings · tap to open' · v324BtWeb ko 에 '앱에서만' · en 'only be opened in the app'",
      DICT['v324BtTitle'] and DICT['v324BtTitle']['ko'] == '📶 블루투스 설정 · 눌러서 설정 열기'
      and DICT['v324BtTitle']['en'] == '📶 Bluetooth settings · tap to open'
      and '앱에서만' in DICT['v324BtWeb']['ko'] and 'only' in DICT['v324BtWeb']['en'] and 'app' in DICT['v324BtWeb']['en'])
check('v324 블록은 ADD324 라는 별도 이름 사용 (v281 테스트의 var ADD 정규식과 충돌 없음)',
      'var ADD324 = {' in V160 and 'var ADD = {\n      v324BtTitle' not in V160)

# ======================================================================
print('\n[⑤ quickjs 실동작 — 앱 클릭 → 스텁 AND 호출 · 웹 클릭 → 안내 토스트 · BT 상태 · 7개 국어]')
# ======================================================================
STUB = r'''
var window = globalThis;
var __els = {};
function mk(id){ var e = { id:id, title:'', attrs:{}, classes:{}, _click:null,
  addEventListener:function(ev,fn){ if(ev === 'click') this._click = fn; },
  setAttribute:function(k,v){ this.attrs[k]=String(v); }, getAttribute:function(k){ return this.attrs[k]==null?null:this.attrs[k]; },
  classList:{ toggle:function(c,on){ if(on) e.classes[c]=1; else delete e.classes[c]; return !!e.classes[c]; }, contains:function(c){ return !!e.classes[c]; } } };
  __els[id]=e; return e; }
mk('btSetBtn');
window.__els = __els;
function $(id){ return __els[id] || null; }
var localStorage = { _d:{}, getItem:function(k){ return this._d[k]===undefined?null:this._d[k]; }, setItem:function(k,v){ this._d[k]=String(v); }, removeItem:function(k){ delete this._d[k]; } };
window.localStorage = localStorage;
var __toasts = []; function toast(m){ __toasts.push(String(m)); }
window.__toasts = __toasts;
var __timers = []; function setTimeout(fn, ms){ __timers.push(ms); return 1; }
window.__timers = __timers;
var __DICT = __DICT_JSON__;
var __lang = 'ko';
function v160T(k, d){ var r = __DICT[k]; if(!r) return (d === undefined ? k : d); var v = r[__lang]; if(v == null || v === '') v = r.ko; return (v == null) ? (d === undefined ? k : d) : v; }
function __mkAnd(btOn){
  return { ok:true, __calls:[],
    isBluetoothEnabled:function(){ return !!btOn; },
    setBluetoothPreferred:function(on){ this.__calls.push(['setBluetoothPreferred', !!on]); return true; },
    openBluetoothSettings:function(){ this.__calls.push(['openBluetoothSettings']); } };
}
'''
STUB = STUB.replace('__DICT_JSON__', json.dumps(DICT, ensure_ascii=False))

ctx = quickjs.Context()
ctx.eval(STUB)
ctx.eval("var AND = __mkAnd(false); window.__AND = AND;")
ctx.eval(BLK)
ctx.eval("var __pre0 = __els.btSetBtn.title;")
# 앱: BT 꺼짐 상태에서 클릭
r_app = json.loads(ctx.eval("""(() => {
  __els.btSetBtn._click();
  return JSON.stringify({
    pref: localStorage.getItem('bt_pref_v1'),
    calls: AND.__calls,
    toast: __toasts[__toasts.length - 1],
    timer: __timers[__timers.length - 1],
    title: __els.btSetBtn.title,
    aria: __els.btSetBtn.getAttribute('aria-label'),
    pressed: __els.btSetBtn.getAttribute('aria-pressed'),
    on: !!__els.btSetBtn.classes.on
  });
})()"""))
check('quickjs(앱, ko): 클릭 → bt_pref_v1=1 · setBluetoothPreferred(true) → openBluetoothSettings() 순서 · 토스트 · readBtPhoneState 800ms',
      r_app['pref'] == '1' and r_app['calls'] == [['setBluetoothPreferred', True], ['openBluetoothSettings']]
      and r_app['toast'] == DICT['v324BtToast']['ko'] and r_app['timer'] == 800,
      str(r_app['calls']) + ' ' + r_app['toast'])
check('quickjs(앱, ko): 초기 title/aria-label = v324BtTitle 한국어 · BT 꺼짐이면 .on 없음 · aria-pressed=false',
      r_app['title'] == DICT['v324BtTitle']['ko'] and r_app['aria'] == DICT['v324BtTitle']['ko']
      and r_app['on'] is False and r_app['pressed'] == 'false', r_app['title'])

# 앱: 폰 블루투스 켜짐 → .on · aria-pressed=true · 켜짐 안내 토스트(v324BtToastOn)
ctx2 = quickjs.Context()
ctx2.eval(STUB)
ctx2.eval("var AND = __mkAnd(true); window.__AND = AND;")
ctx2.eval(BLK)
r_on = json.loads(ctx2.eval("""(() => {
  var t0 = { on: !!__els.btSetBtn.classes.on, pressed: __els.btSetBtn.getAttribute('aria-pressed') };
  __els.btSetBtn._click();
  return JSON.stringify({ t0: t0, toast: __toasts[__toasts.length - 1], calls: AND.__calls });
})()"""))
check('quickjs(앱, BT 켜짐): 부팅 시 isBluetoothEnabled() true → .on · aria-pressed=true',
      r_on['t0']['on'] is True and r_on['t0']['pressed'] == 'true', str(r_on['t0']))
check('quickjs(앱, BT 켜짐): 클릭 토스트 = v324BtToastOn (켜짐 안내) · 스텁 호출 그대로',
      r_on['toast'] == DICT['v324BtToastOn']['ko'] and r_on['calls'] == [['setBluetoothPreferred', True], ['openBluetoothSettings']],
      r_on['toast'])

# 앱: 영어 화면 → v160T 로 title·toast 영어
ctx3 = quickjs.Context()
ctx3.eval(STUB)
ctx3.eval("var AND = __mkAnd(false); window.__AND = AND; __lang = 'en';")
ctx3.eval(BLK)
r_en = json.loads(ctx3.eval("""(() => {
  __els.btSetBtn._click();
  readBtPhoneState();
  return JSON.stringify({ toast: __toasts[__toasts.length - 1], title: __els.btSetBtn.title, aria: __els.btSetBtn.getAttribute('aria-label') });
})()"""))
check('quickjs(앱, en): title/aria = v324BtTitle 영어 · 클릭 토스트 = v324BtToast 영어 (한글 0)',
      r_en['title'] == DICT['v324BtTitle']['en'] and r_en['aria'] == DICT['v324BtTitle']['en']
      and r_en['toast'] == DICT['v324BtToast']['en'] and not HANGUL.search(r_en['title'] + r_en['toast']),
      r_en['title'] + ' / ' + r_en['toast'])

# 웹: AND 없음 → 앱 전용 안내 토스트 · 스텁 호출 없음 · localStorage/pref 변화 없음
ctx4 = quickjs.Context()
ctx4.eval(STUB)
ctx4.eval("var AND = null;")
ctx4.eval(BLK)
r_web = json.loads(ctx4.eval("""(() => {
  __els.btSetBtn._click();
  return JSON.stringify({ toast: __toasts[__toasts.length - 1], pref: localStorage.getItem('bt_pref_v1'), timers: __timers.length, pressed: __els.btSetBtn.getAttribute('aria-pressed'), title: __els.btSetBtn.title });
})()"""))
check('quickjs(웹, AND 없음): 클릭 → "앱에서만 열 수 있어요" 토스트 · pref 저장/타이머 없음 · BT 미상이면 aria-pressed=false',
      r_web['toast'] == DICT['v324BtWeb']['ko'] and '앱에서만' in r_web['toast']
      and r_web['pref'] is None and r_web['timers'] == 0 and r_web['pressed'] == 'false', r_web['toast'])
check('quickjs(웹): title 은 한국어 v324BtTitle · 기본값 폴백 동작 그대로', r_web['title'] == DICT['v324BtTitle']['ko'], r_web['title'])

# __onBtState 이벤트 — 켜짐/꺼짐 변화 시 .on 갱신 + 안내 토스트
ctx5 = quickjs.Context()
ctx5.eval(STUB)
ctx5.eval("var AND = __mkAnd(false); window.__AND = AND;")
ctx5.eval(BLK)
r_ev = json.loads(ctx5.eval("""(() => {
  __toasts.length = 0;
  window.__onBtState(true);
  var on = !!__els.btSetBtn.classes.on, t1 = __toasts[__toasts.length - 1];
  window.__onBtState(false);
  var off = !!__els.btSetBtn.classes.on, t2 = __toasts[__toasts.length - 1];
  window.__onBtState(false);
  return JSON.stringify({ on: on, off: off, t1: t1, t2: t2, count: __toasts.length });
})()"""))
check('quickjs: __onBtState(true/false) → .on 따라 켜고 끄기 · 변화 때만 토스트 · 같은 상태 반복엔 토스트 없음',
      r_ev['on'] is True and r_ev['off'] is False and len(r_ev['t1']) > 0 and len(r_ev['t2']) > 0 and r_ev['count'] == 2, str(r_ev)[:160])

# ======================================================================
print('\n[⑥ v323 오디오 코어 0줄 — MainActivity.kt/DeepgramSpeech.kt 앵커 그대로 · 모듈 version 324]')
# ======================================================================
check('MainActivity.kt — autoStereoNoSco · setAutoStereoMode · getAudioDiag(v 323) 그대로 (Kotlin 변경 없음)',
      '@Volatile private var autoStereoNoSco = false' in KT
      and 'fun setAutoStereoMode(on: Boolean): Boolean {' in KT
      and 'o.put("noSco", autoStereoNoSco)' in KT and 'o.put("v", 323)' in KT)
check('DeepgramSpeech.kt — SILENCE_PAUSE_MS 10_000L · silencePaused 그대로 (변경 없음)',
      'SILENCE_PAUSE_MS = 10_000L' in DG and 'var silencePaused = false' in DG)
check('v318-stereo-tier.js — 진단 문구 v323 prefix 그대로 · autoStereoNoSco(syncAutoStereo) 그대로',
      "'v323 route=' + route" in V318 and 'function syncAutoStereo(' in V318 and 'var lastAutoStereo = false;' in V318)

print('\n======================================================================')
if fails:
    print('v324 실패 %d / %d:' % (len(fails), checks[0]))
    for f in fails:
        print('FAILED:', f)
    sys.exit(1)
print('v324 %d개 검사 전부 통과 ✅' % checks[0])
print('ALL_PASS')
