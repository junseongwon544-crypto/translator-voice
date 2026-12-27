# -*- coding: utf-8 -*-
"""v331 검사 — June bee v331 (1.0.131 / versionCode 331) 🧭 AI 연결 화면 정리 + 헤더 2줄 로고

  ① 버전 331 / 1.0.131 · v331 공지 7개 국어 맨 위(비한국어 한글 0) · 자산 SHA · esprima · index 4.29MB 이하 · 앱 이름 그대로
  ② #8 AI 연결 화면 정리 — 키가 이미 있을 때 「1. 무료 키 받기」(#v286KeySecGet) · 「2. 붙여넣기」(#v286KeySecPaste) 숨김 ·
     초록 배너는 #aiKeyMine 한 개만(#aiConnStatus 중복 숨김) · 키 없을 때 기존 흐름 유지 · Cloudflare · 7개 국어
     + quickjs 실동작(ai238Paint · ai238Init · aiSyncAutoStatus)
  ③ #9 번역기 상단 헤더 로고 2줄 — .jblogo 안 위 June bee · 아래 TRAVEL VOICE(.jbtag) ·
     v310 .jbword::after VOICE 끔 · 360px 오버플로 0 · 아이콘 순서/제목 그대로 · android:label June bee 불변
     + quickjs 실동작(v331-ui.js CSS 주입)

  python3 tests/v331_ai_connect_header_logo.py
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
MOD_DIR = os.path.join(ROOT, 'modules')
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
MANIFEST = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml'), encoding='utf-8').read()
STRINGS = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'res', 'values', 'strings.xml'), encoding='utf-8').read()
html = open(HTML_PATH, encoding='utf-8').read()
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
V238 = open(os.path.join(MOD_DIR, 'v238-v279.js'), encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
V329 = open(os.path.join(MOD_DIR, 'v329-menu-cleanup.js'), encoding='utf-8').read()
V331 = open(os.path.join(MOD_DIR, 'v331-ui.js'), encoding='utf-8').read()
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
    s = src if src is not None else html
    i = s.find(a)
    if i < 0:
        return ''
    j = s.find(b, i)
    return s[i:j] if j >= 0 else s[i:]


def brace_from(src, i):
    if i < 0:
        return ''
    k = src.find('{', i)
    if k < 0:
        return ''
    depth, j = 0, k
    while j < len(src):
        ch = src[j]
        if ch == '{':
            depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0:
                return src[i:j + 1]
        j += 1
    return src[i:]


def func_src(src, name):
    i = src.find('\n  function ' + name + '(')
    if i >= 0:
        m = re.search(r'\n  (?:function |/\*|\(function|window\.|[A-Za-z_$][\w$]*\s*=)', src[i + 3:])
        j = (i + 3 + m.start()) if m else len(src)
        return src[i:j]
    i = src.find('function ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


def v331_row(key, lang):
    i = V160.find('\n    ' + key + ':{')
    if i < 0:
        i = V160.find(key + ':{')
    if i < 0:
        return ''
    j = V160.find('}', i)
    row = V160[i:j]
    m = re.search(r"(?:^|[{,\s])%s:'([^']*)'" % lang, row)
    return m.group(1) if m else ''


# ======================================================================
print('\n[① 버전 331 / 1.0.157 · v334 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
check('build.gradle.kts versionCode 357 · versionName "1.0.157"',
      re.search(r'versionCode\s*=\s*357\b', GRADLE_TXT) is not None and 'versionName = "1.0.157"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.157 푸터 2곳 · V265_VERSION/V265_VERSION_CODE 332 · 폴백 1.0.157 · 1.0.131 잔존 0',
      html.count('June bee Version 1.0.157') == 2
      and "var V265_VERSION = '1.0.' + '157', V265_VERSION_CODE = 357;" in html
      and "ver = '1.0.' + '157'" in html
      and '1.0.131' not in html)
check('v160-i18n appVersion 7개 국어 1.0.157 · 1.0.131 잔존 0',
      V160.count('June bee Version 1.0.157') == 7 and '1.0.131' not in V160)
check('v318-stereo-tier.js 버전 상수 version: 332 · 진단 칩 접두어 v355 route=',
      'version: 357,' in V318 and "var dgTxt = 'v355 route='" in V318 and 'v331 route=' not in V318)
check('v334 공지 카드 7개 국어 맨 위 · v331 공지 그 아래 · v330 위',
      NOTICES.count('✨ June bee v335 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v355 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v335 업데이트') < NOTICES.find('✨ June bee v331 업데이트') < NOTICES.find('✨ June bee v330 업데이트'))
cards = re.findall(r'✨ June bee v331 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v331 공지 — 7개 카드 추출 · 비한국어 6개 국어 본문 한글 0건 · AI 연결·2줄 로고 문구',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['AI 연결', '무료 키 받기', 'TRAVEL VOICE']), str(len(cards)))
idx_size = os.path.getsize(HTML_PATH)
check('index.html 4,290,000 B 이하 유지', idx_size <= 4290000,
      '%d B (여유 %d B)' % (idx_size, 4290000 - idx_size))
check('index.html ↔ assets/index.html 바이트 동일 SHA-256', sha(HTML_PATH) == sha(os.path.join(ASSETS, 'index.html')))
for m in ['notices.js', 'v160-i18n.js', 'v238-v279.js', 'v318-stereo-tier.js', 'v331-ui.js']:
    check('module %s ↔ assets 바이트 동일 SHA-256' % m,
          sha(os.path.join(MOD_DIR, m)) == sha(os.path.join(ASSETS, 'modules', m)))
bad_js = []
for bi, b in enumerate(re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)):
    if not b.strip():
        continue
    if b.lstrip().startswith('{') and '"@context"' in b[:400]:
        continue
    try:
        esprima.parseScript(b)
    except Exception as exc:  # noqa: BLE001
        bad_js.append('block %d: %s' % (bi, str(exc)[:100]))
check('esprima — index.html 인라인 <script> 문법 통과', not bad_js, str(bad_js[:3]))
bad_m = []
for nm, src in [('v238-v279.js', V238), ('v331-ui.js', V331), ('notices.js', NOTICES), ('v160-i18n.js', V160), ('v318-stereo-tier.js', V318)]:
    try:
        esprima.parseScript(src)
    except Exception as exc:  # noqa: BLE001
        bad_m.append(nm + ': ' + str(exc)[:80])
check('esprima — v238-v279 · v331-ui · notices · v160 · v318 문법 통과', not bad_m, str(bad_m))
check('앱 아이콘 이름(android:label · app_name) — [v376 준 확정] 홈 화면 2줄 TRAVEL\nVOICE · 매니페스트 라벨 참조 2곳 유지',
      re.search(r'android:label="@string/app_name"', MANIFEST) is not None
      and '<string name="app_name">TRAVEL\nVOICE</string>' in STRINGS
      and MANIFEST.count('android:label="@string/app_name"') == 2)

# ======================================================================
print('\n[② #8 AI 연결 화면 정리 — 키가 이미 있을 때]')
# ======================================================================
aibox = cut('<div id="aiSettingsBox" hidden', '<div id="v283CommTab"')
check('#aiSettingsBox 구조 유지 — #ai238Quick 두 카드 · #ai238KeyPane(기본 hidden) · 1·2단계 섹션 · #aiKeyMine · #aiKeyClearBtn · #aiConnStatus',
      all(x in aibox for x in ['id="ai238Quick"', 'id="ai238CardTrial"', 'id="ai238CardKey"', 'id="ai238KeyPane" hidden>',
                               'id="v286KeySecGet"', 'id="v286KeySecPaste"', 'id="aiKeyMine" hidden', 'id="aiKeyClearBtn" hidden', 'id="aiConnStatus"']))
check('문구 그대로 — 1. 무료 키 받기 · 2. 붙여넣기 · #v291KeyBtns · #aiSettingsDoneBtn',
      'id="v286KeyGetHead">1. 무료 키 받기<' in aibox and 'id="v286KeyPasteHead">2. 붙여넣기<' in aibox
      and 'id="v291KeyBtns"' in aibox and 'id="aiSettingsDoneBtn"' in aibox)
check('v238 모듈 — ai238ProviderKeyed(현재 provider 기준) · gemini=ai_key_gemini/gemini_key_v1 · cloudflare=ai_key_cloudflare+ai_cf_account_v1',
      'function ai238ProviderKeyed()' in V238
      and "p === 'cloudflare'" in V238 and "localStorage.getItem('ai_key_cloudflare')" in V238
      and "localStorage.getItem('ai_cf_account_v1')" in V238
      and "localStorage.getItem('ai_key_gemini') || localStorage.getItem('gemini_key_v1')" in V238)
paint = func_src(V238, 'ai238Paint')
check('ai238Paint — 키 있으면 #v286KeySecGet · #v286KeySecPaste 숨김 (keyed = ai238ProviderKeyed())',
      "var keyed = ai238ProviderKeyed();" in paint
      and "var secGet = gid('v286KeySecGet'); if(secGet) secGet.hidden = keyed;" in paint
      and "var secPaste = gid('v286KeySecPaste'); if(secPaste) secPaste.hidden = keyed;" in paint)
check('v265 앵커 그대로 — 키 모드에서 #aiSettingsDoneBtn 숨김 줄 유지 · v331: 키가 이미 있으면 닫기 길로 다시 보여 준다',
      "var doneBtn = gid('aiSettingsDoneBtn'); if(doneBtn) doneBtn.hidden = (ai238Mode === 'key');" in paint
      and "if(doneBtn && keyed && ai238Mode === 'key') doneBtn.hidden = false;" in paint)
check('ai238Paint — 키 모드에서 #aiConnStatus 숨김(중복 방지) · 키 있으면 window.aiSyncAutoStatus 동기',
      "var conn = gid('aiConnStatus');" in paint
      and "if(conn && keyed && ai238Mode === 'key') conn.hidden = true;" in paint
      and "if(keyed){ try{ if(typeof window.aiSyncAutoStatus === 'function') window.aiSyncAutoStatus(); }catch(e331s){} }" in paint)
sync = func_src(html, 'aiSyncAutoStatus')
check('index.html aiSyncAutoStatus — #aiKeyMine 배너가 보이면 #aiConnStatus 에 같은 초록 배너를 띄우지 않는다',
      "var _km = $('aiKeyMine'), _kp = $('ai238KeyPane');" in sync
      and "if(_km && !_km.hidden && (!_kp || !_kp.hidden)){ aiSetConnStatus('', null); return true; }" in sync
      and "aiConnMineDirect" in sync)
check('7개 국어 문구 유지 — aiKeyMine · aiMineBusy · aiSettingsDone (7개 국어 행 그대로)',
      all(re.search(r"\b%s:\{ko:'" % k, V160) is not None for k in ['aiKeyMine', 'aiMineBusy', 'aiSettingsDone'])
      and all(re.search(r"\b%s:\{[^\n]*es:'[^']+'" % k, V160) is not None for k in ['aiKeyMine', 'aiMineBusy', 'aiSettingsDone'])
      and not [lg for lg in LANGS if lg != 'ko' and HANGUL.search(v331_row('aiKeyMine', lg) + v331_row('aiSettingsDone', lg))])

# ---- quickjs: v238 모듈 실동작 ----
MOCK238 = r'''
var __mk = function(){
  var set = {};
  return { add:function(c){ set[c]=1; }, remove:function(c){ delete set[c]; },
    contains:function(c){ return !!set[c]; },
    toggle:function(c, on){ if(on === undefined){ on = !set[c]; } if(on) set[c]=1; else delete set[c]; return !!set[c]; } };
};
function __mkEl(id){
  return { id:id, style:{}, _l:{}, _attrs:{}, classList:__mk(), hidden:false, innerHTML:'', textContent:'', value:'', placeholder:'', title:'',
    _focused:0, _scrolled:0,
    addEventListener:function(t,f){ (this._l[t] = this._l[t] || []).push(f); },
    setAttribute:function(k,v){ this._attrs[k]=String(v); },
    getAttribute:function(k){ return this._attrs[k] != null ? this._attrs[k] : null; },
    focus:function(){ this._focused++; }, scrollIntoView:function(){ this._scrolled++; },
    querySelector:function(){ return null; }, querySelectorAll:function(){ return []; } };
}
var __els = {};
function __el(id){ if(!__els[id]) __els[id]=__mkEl(id); return __els[id]; }
['ai238CardTrial','ai238CardKey','ai238KeyPane','ai238AdvBox','ai238AdvToggle','ai238Head',
 'ai238TrialT','ai238TrialD','ai238KeyT','ai238KeyD','ai238GetKeyBtn','ai238GetKeyCancel','ai238Step1','ai238Step2','ai238Step3','ai238AdvHint',
 'aiProviderSel','aiKeyInput','aiKeySave','aiKeyClearBtn','v286KeySecGet','v286KeySecPaste','aiSettingsDoneBtn','aiConnStatus'].forEach(__el);
__els['ai238KeyPane'].hidden = true;
__els['ai238AdvBox'].hidden = true;
__els['aiSettingsDoneBtn'] = __els['aiSettingsDoneBtn'] || __mkEl('aiSettingsDoneBtn');
var __store = {};
var localStorage = { getItem:function(k){ return __store[k]==null ? null : __store[k]; }, setItem:function(k,v){ __store[k]=String(v); }, removeItem:function(k){ delete __store[k]; } };
var __bodyCls = __mk();
var document = { getElementById:function(id){ return __els[id] || null; }, body:{ classList:__bodyCls },
  addEventListener:function(t,f){ (this._l = this._l || {})[t] = f; }, _l:{} };
var __toasts = [], __ext = [], __opened = [];
function toast(m){ __toasts.push(String(m)); }
var window = { AndroidNative:{ openExternalUrl:function(u){ __ext.push(String(u)); return true; } }, open:function(u){ __opened.push(String(u)); return true; },
  jb215:{ i18n:{}, run:function(){ return true; } },
  jb169:{ open:function(){ return true; } }, jb174:{ stayOpen:function(){ return true; } },
  v193:{ ticketFoldSet:function(){ return true; } }, jb176:{ foldSet:function(){ return true; } },
  jb168:{ entryOpen:function(){ return true; } },
  jb238TrialLocked:function(){ return !!window.__locked; } };
window.__locked = false;
window.__toasts = __toasts; window.__ext = __ext; window.__opened = __opened;
window.__els = __els; window.__store = __store; window.__bodyCls = __bodyCls; window.__doc = document;
'''
ctx = quickjs.Context()
ctx.eval(MOCK238)
ctx.eval(V238)

A = r'''
var O = window.__els; var out = {};
function snap(tag){
  out[tag] = { mode: window.ai238GetMode(), pane: O.ai238KeyPane.hidden, get: O.v286KeySecGet.hidden, paste: O.v286KeySecPaste.hidden,
    done: O.aiSettingsDoneBtn.hidden, conn: O.aiConnStatus.hidden, keyOn: O.ai238CardKey.classList.contains('on') };
}
/* ① 키 없음 처음 → 체험 모드 · 1·2단계 대기(카드 클릭하면 보임) */
window.ai238Init(); snap('noKeyInit');
O.ai238CardKey._l['click'][0](); snap('noKeyKeyMode');
/* ② 키 있음(Gemini) → 키 모드 · 1·2단계 숨김 · 닫기 버튼 보임 · #aiConnStatus 숨김 */
O.ai238CardTrial._l['click'][0]();
window.__store['gemini_key_v1'] = 'AIzaTESTKEY123'; window.__store['ai_key_gemini'] = 'AIzaTESTKEY123';
window.ai238Init(); snap('geminiInit');
/* ③ 키 지우기 → 다시 단계 보임 */
delete window.__store['gemini_key_v1']; delete window.__store['ai_key_gemini'];
window.ai238Init(); snap('clearedInit');
O.ai238CardKey._l['click'][0](); snap('clearedKeyMode');
/* ④ Cloudflare — 토큰만 있으면(Account 없음) 단계 보임 · Account 까지 있으면 숨김 */
O.aiProviderSel.value = 'cloudflare';
try{ O.aiProviderSel._l['change'][0](); }catch(e0){}
window.__store['ai_key_cloudflare'] = 'cf-token-123';
window.ai238Init(); snap('cfTokenOnly');
window.__store['ai_cf_account_v1'] = 'acc-12345';
window.ai238Init(); snap('cfReady');
/* ⑤ Gemini 로 되돌리기(키 없음) → 단계 다시 보임 */
O.aiProviderSel.value = 'gemini';
window.ai238Init(); snap('backGeminiNoKey');
/* ⑥ 체험 잠김 + 키 없음 → 키 모드지만 단계는 그대로 보이고 닫기 버튼은 숨김(v265) */
window.__locked = true;
window.ai238Init(); snap('lockedNoKey');
JSON.stringify(out);
'''
a = json.loads(ctx.eval(A))
check('quickjs 키 없음 — 처음은 체험 모드 · 키 카드 누르면 key 모드 · 1. 무료 키 받기/2. 붙여넣기 보임 · 닫기 버튼 숨김(v265 그대로)',
      a['noKeyInit']['mode'] == 'trial' and a['noKeyInit']['pane'] is True
      and a['noKeyKeyMode']['mode'] == 'key' and a['noKeyKeyMode']['pane'] is False
      and a['noKeyKeyMode']['get'] is False and a['noKeyKeyMode']['paste'] is False
      and a['noKeyKeyMode']['done'] is True, str(a['noKeyKeyMode']))
check('quickjs Gemini 키 있음 — 키 모드 · #v286KeySecGet/#v286KeySecPaste 숨김 · #aiSettingsDoneBtn 보임 · #aiConnStatus 숨김(배너 1개)',
      a['geminiInit']['mode'] == 'key' and a['geminiInit']['pane'] is False and a['geminiInit']['keyOn'] is True
      and a['geminiInit']['get'] is True and a['geminiInit']['paste'] is True
      and a['geminiInit']['done'] is False and a['geminiInit']['conn'] is True, str(a['geminiInit']))
check('quickjs 키 지운 뒤 — 다시 1·2단계 보임(체험 모드) · 키 카드 누르면 key 모드에서 닫기 버튼 숨김(v265)',
      a['clearedInit']['get'] is False and a['clearedInit']['pane'] is True
      and a['clearedKeyMode']['get'] is False and a['clearedKeyMode']['paste'] is False
      and a['clearedKeyMode']['done'] is True, str(a['clearedKeyMode']))
check('quickjs Cloudflare — 토큰만 있으면(Account 없음) 단계 보임 · Account+Token 둘 다면 1·2단계 숨김 + 닫기 버튼 보임 + #aiConnStatus 숨김',
      a['cfTokenOnly']['get'] is False and a['cfTokenOnly']['paste'] is False and a['cfTokenOnly']['done'] is False
      and a['cfReady']['get'] is True and a['cfReady']['paste'] is True and a['cfReady']['done'] is False
      and a['cfReady']['conn'] is True, str(a['cfReady']))
check('quickjs Gemini 로 되돌리고 키 없음 → 단계 보임 · 체험 잠김+키 없음 → 키 모드지만 단계 보이고 닫기 버튼 숨김',
      a['backGeminiNoKey']['get'] is False and a['backGeminiNoKey']['done'] is True
      and a['lockedNoKey']['mode'] == 'key' and a['lockedNoKey']['get'] is False and a['lockedNoKey']['done'] is True,
      str(a['lockedNoKey']))

# ---- quickjs: index.html aiSyncAutoStatus 중복 방지 ----
SYNC_JS = sync
SYNC_HARNESS = r'''
var window = {};
var __els = {};
var __st = { shown:null, text:'', hidden:true };
function $(id){ return __els[id] || null; }
function aiUsingProxy(){ return !!__st.proxy; }
function getAiProvider(){ return __st.prov || 'gemini'; }
function getAiKey(p){ return __st.key || ''; }
function aiProviderName(p){ return p === 'cloudflare' ? 'Cloudflare Workers AI' : 'Gemini 3.5 Flash-Lite'; }
function v164F(k, vars, dflt){ return dflt; }
function v164T(k, dflt){ return dflt; }
function aiSetConnStatus(t, kind){ __st.shown = kind; __st.text = String(t || ''); __st.hidden = !t; }
window.__els = __els; window.__st = __st; window.aiUsingProxy = aiUsingProxy; window.getAiProvider = getAiProvider;
window.getAiKey = getAiKey; window.aiProviderName = aiProviderName; window.v164F = v164F; window.v164T = v164T;
window.aiSetConnStatus = aiSetConnStatus; window.$ = $;
'''
ctx2 = quickjs.Context()
ctx2.eval(SYNC_HARNESS)
ctx2.eval(SYNC_JS)
B = r'''
var out = {};
function reset(keyHidden, paneHidden, key, prov, proxy){
  __els = {}; window.__els = __els;
  __els.aiKeyMine = { hidden: !!keyHidden };
  __els.ai238KeyPane = { hidden: !!paneHidden };
  __st.key = key || ''; __st.prov = prov || 'gemini'; __st.proxy = !!proxy; __st.shown = null; __st.text = ''; __st.hidden = true;
}
reset(false, false, 'AIzaKEY', 'gemini', false);
out.r1 = aiSyncAutoStatus(); out.s1 = { shown: __st.shown, text: __st.text, hidden: __st.hidden };
reset(false, true, 'AIzaKEY', 'gemini', false);
out.r2 = aiSyncAutoStatus(); out.s2 = { shown: __st.shown, text: __st.text, hidden: __st.hidden };
reset(true, false, 'AIzaKEY', 'gemini', false);
out.r3 = aiSyncAutoStatus(); out.s3 = { shown: __st.shown, text: __st.text, hidden: __st.hidden };
reset(false, false, '', 'gemini', true);
out.r4 = aiSyncAutoStatus(); out.s4 = { shown: __st.shown, text: __st.text, hidden: __st.hidden };
reset(false, false, '', 'gemini', false);
out.r5 = aiSyncAutoStatus(); out.s5 = { shown: __st.shown, text: __st.text, hidden: __st.hidden };
JSON.stringify(out);
'''
b = json.loads(ctx2.eval(B))
check('quickjs aiSyncAutoStatus — #aiKeyMine 보이고 키 있음 → #aiConnStatus 숨김(빈 글자) · 중복 배너 0',
      b['r1'] is True and b['s1']['hidden'] is True and b['s1']['text'] == '', str(b['s1']))
check('quickjs aiSyncAutoStatus — 키 페인 숨김(체험 모드)이면 #aiConnStatus 에 「내 Gemini 키로 직접 연결 중」 한 개',
      b['r2'] is True and b['s2']['hidden'] is False and '내 Gemini 키로 직접 연결 중' in b['s2']['text'] and b['s2']['shown'] == 'ok', str(b['s2']))
check('quickjs aiSyncAutoStatus — #aiKeyMine 이 숨김이면 #aiConnStatus 로 연결 상태 표시 (한 개)',
      b['r3'] is True and b['s3']['hidden'] is False and '내 Gemini 키로 직접 연결 중' in b['s3']['text'], str(b['s3']))
check('quickjs aiSyncAutoStatus — 키 없음 + 자동 연결(체험) → 자동 연결 문구 · 키 없음(웹) → AI 연결 필요(잠금)',
      b['r4'] is True and b['s4']['hidden'] is False and '자동 연결' in b['s4']['text']
      and b['r5'] is False and b['s5']['hidden'] is False and 'AI 연결 필요' in b['s5']['text'], str(b['s5']))

# ======================================================================
print('\n[③ #9 번역기 상단 헤더 — 로고 2줄 (June bee / TRAVEL VOICE)]')
# ======================================================================
header = cut('<div class="brandline">', '<div class="topacts">')
LOGO = '<span class="jblogo"><span class="jbmark">🐝</span><span class="jbword">June <i>bee</i></span><span class="jbtag v234moved">Travel Voice</span></span>'
check('헤더 마크업 — .jblogo 안 2줄: 🐝 .jbmark + June bee .jbword + 아래 .jbtag Travel Voice',
      LOGO in header and 'class="jblogo"' in header)
check('.jbtag 는 헤더에 1개뿐 — .jblogo 안으로 들어가고 .brandline 바로 아래(옛 자리)에는 없음',
      header.count('class="jbtag') == 1 and '</button>\n        <span class="jbtag' not in header
      and header.find('class="jblogo"') < header.find('class="jbtag v234moved"') < header.find('id="proBtn"'))
check('아이콘 순서(v329) 그대로 — 🐝 June bee → 📥 오프라인팩(#proBtn) → 💎 Pro → 🐝 플로팅 → 🐝 PRO → ᛒ → ⚙️ → 📢 → #jbTail',
      0 < header.find('class="jblogo"') < header.find('id="proBtn"') < header.find('id="v240TrProLink"') < header.find('id="v178FloatBtn"')
      < header.find('id="v234TopPro"') < header.find('id="btSetBtn"') < header.find('id="v273SetWrap"') < header.find('id="topNoticeBtn"') < header.find('id="jbTail"'))
check('#jbTail(준비된 해외여행)·📢·📱 위젯 v234moved 유지 · #v178FloatBtn + #v234TopPro 인접 숨김 CSS 그대로',
      'class="jbtail v234moved" id="jbTail">준비된 해외여행<' in header
      and 'class="jbnotice v234moved" id="topNoticeBtn"' in header and 'class="jbwidget v234moved" id="v184WidgetBtn"' in header
      and '#v178FloatBtn:not([hidden]) + #v234TopPro{display:none}' in html)
check('워드마크 색·🐝 마크 그대로 — .jbword i var(--accent) · .jbmark 주황 그라데이션 · .jbword{ 규칙 2개 유지',
      '.jbword i{font-style:normal;color:var(--accent);font-weight:900}' in html
      and 'linear-gradient(140deg,#FFC24B 0%,#FF8A3D 55%,#FF6A18 100%)' in html and html.count('.jbword{') == 2)
check('v331-ui.js 부트 로드 — </body> 앞 <script src="modules/v331-ui.js"> (아래 v332-fix.js) · v310 의 VOICE ::after 는 헤더 로고 안에서 끔',
      '<script src="modules/v331-ui.js"></script>\n<script src="modules/v332-fix.js"></script>\n<script src="modules/v333-free-stt.js"></script>\n<script src="modules/v334-tap-and-autofix.js"></script>\n<script src="modules/v335-silence.js"></script>\n<script src="modules/v336-fix.js"></script>\n<script src="modules/v337-mode-and-keepalive.js"></script>\n<script src="modules/v338-perf-and-ui.js"></script>\n<script src="modules/v339-keep-and-layout.js"></script>\n<script src="modules/v341-qr-share.js"></script>\n<script src="modules/v341-final-fixes.js"></script>\n<script src="modules/ch3-messenger.js"></script>\n<script src="modules/v344-freeboard.js"></script>\n</body>' in html      and '.brandline .jblogo > .jbword::after{content:none!important}' in V331)
check('v331-ui.js CSS — 2줄 격자(grid-template-areas:"mark word" "mark tag") · .jbtag 아래줄 표시 · 대문자 태그 · 430px 컴팩트',
      'grid-template-areas:"mark word" "mark tag"' in V331
      and '.brandline .jblogo > .jbtag{grid-area:tag;display:inline-flex!important' in V331
      and 'text-transform:uppercase' in V331 and '.brandline .jblogo > .jbword::after{content:none!important}' in V331
      and '@media (max-width:430px){.brandline .jblogo{gap:1px 6px!important}' in V331)
check('v331-ui.js — #v331Style 한 번만 주입(injectCss) · window.v331Ui 노출 · DOMContentLoaded 재시도',
      "if(v331El('v331Style')) return true;" in V331 and "st.id = 'v331Style';" in V331
      and 'window.v331Ui = { injectCss: v331InjectCss };' in V331 and "document.readyState === 'loading'" in V331)

# ---- quickjs: v331-ui.js CSS 주입 ----
UI_MOCK = r'''
var __created = [];
var __head = { children:[], appendChild:function(c){ this.children.push(c); __created.push(c); if(c.id) document.getElementById.__map[c.id] = c; } };
var document = { head: __head, documentElement: __head, readyState: 'complete',
  createElement:function(tag){ return { tagName:tag, id:'', textContent:'', style:{} }; },
  getElementById:function(id){ var m = document.getElementById.__map; return m[id] || null; },
  addEventListener:function(){} };
document.getElementById.__map = {};
var window = {};
'''
ctx3 = quickjs.Context()
ctx3.eval(UI_MOCK)
ctx3.eval(V331)
C = r'''
var out = {};
var st = document.getElementById('v331Style');
out.created = __created.length;
out.tag = st ? st.tagName : '';
out.hasGrid = !!(st && st.textContent.indexOf('grid-template-areas:"mark word" "mark tag"') >= 0);
out.hasAfter = !!(st && st.textContent.indexOf('.jbword::after{content:none!important}') >= 0);
out.hasTag = !!(st && st.textContent.indexOf('display:inline-flex!important') >= 0 && st.textContent.indexOf('text-transform:uppercase') >= 0);
out.hasMedia = !!(st && st.textContent.indexOf('@media (max-width:430px)') >= 0);
window.v331Ui.injectCss();
out.created2 = __created.length;
JSON.stringify(out);
'''
c = json.loads(ctx3.eval(C))
check('quickjs v331-ui — style#v331Style 주입(1번) · 2줄 격자 · ::after VOICE 끔 · jbtag 대문자 · 430px 미디어',
      c['created'] == 1 and c['tag'] == 'style' and c['hasGrid'] and c['hasAfter'] and c['hasTag'] and c['hasMedia'], str(c))
check('quickjs v331-ui — injectCss 두 번째 호출은 같은 스타일을 다시 만들지 않는다 (idempotent)', c['created2'] == 1, str(c['created2']))

# ---- 360px 헤더 폭 예산 (오버플로 0) ----
# 360 - .wrap 좌우 16×2(32) - header 좌우 2×2(4) = 324px
WIDTH_BUDGET = 324
# v329 컴팩트 CSS 를 읽어 실제 값으로 예산을 계산한다 (보수적 글자 폭: 한글 1.0em · 라틴 대문자 0.62em)
m_gap = re.search(r'\.brandline\{gap:(\d+)px !important\}', V329)
gap_px = int(m_gap.group(1)) if m_gap else 2
logo_w = 27 + 6 + 70          # 🐝 27 + gap 6(≤430) + max(June bee 16px ≈ 66, TRAVEL VOICE 7px ≈ 62) → 보수 70
probtn_w = 60                 # 📥 오프라인팩 8px 5글자 + 패딩 6 + 테두리
pro_w = 40                    # 💎 Pro 8.5px
top_pro_w = 36                # 🐝 PRO 8px (앱에서는 🐝 플로팅 23px) → 둘 중 큰 값
bt_w = 22                     # v329 22px
set_w = 29                    # v329 29px
items = [logo_w, probtn_w, pro_w, top_pro_w, bt_w, set_w]
total_w = sum(items) + gap_px * (len(items) - 1)
check('360px 헤더 폭 예산 — 로고 2줄(아래 TRAVEL VOICE)은 가로 폭을 늘리지 않는다(같은 칸 위·아래) · 합계 ≤ 324px (오버플로 0)',
      'grid-template-areas:"mark word" "mark tag"' in V331
      and "'.brandline .jblogo > .jbtag{grid-area:tag;" in V331
      and total_w <= WIDTH_BUDGET,
      '합계 %dpx / 324px (여유 %dpx) · items=%s' % (total_w, WIDTH_BUDGET - total_w, items))
check('360px 컴팩트 값 유지 — v329 gap 2px · #btSetBtn 22px · #v178FloatBtn 23px · #setBtn 29px · #proBtn 22px',
      gap_px == 2 and '.brandline > #btSetBtn{width:22px !important' in V329
      and '.brandline > #v178FloatBtn{width:23px !important' in V329
      and '.brandline > #v273SetWrap > #setBtn{width:29px !important' in V329
      and '.brandline > #proBtn{height:22px !important' in V329)
check('로고 2줄 높이 — 격자 2행: .jbword 16-17px + 1px + .jbtag(7-7.5px) ≈ 27-29px ≤ 🐝 마크 27px·⚙️ 29px — 헤더 높이 안 무너짐',
      '.brandline .jblogo > .jbword{grid-area:word;align-self:end}' in V331
      and '.brandline .jblogo > .jbtag{grid-area:tag;' in V331
      and 'font-size:7px!important' in V331 and 'row-gap' not in V331.replace('gap:1px 8px', ''))

print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED: ' + ', '.join(fails[:20]))
    sys.exit(1)
print('v331 모든 검사 통과 ✅')
