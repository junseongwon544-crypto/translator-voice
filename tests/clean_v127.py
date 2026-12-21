# -*- coding: utf-8 -*-
"""v127 검사 — AI 말 보정 기본 꺼짐 · AI 키 자동 공유 · 대기속도 기본 1초.

준 요청(2026-12-15):
  ① "말 보정(AI 보정) 기본을 꺼짐으로" — AI 사용량이 드는 기능이라 기본은 꺼 두고, 켜는 사람만 쓴다.
  ② "AI 키를 넣으면 자동으로 AI 도우미에도 등록" — 무료 키 연결 화면/⚙️ AI 연결에서 넣은 키를
     AI 도우미가 그대로 쓰고, 키가 있으면 도우미는 키를 새로 받지 않고 '내 키로 연결 중'만 보여 준다.
  ③ 키가 없으면 앱은 지금처럼 중계(자동 연결), 웹(무료)은 AI 잠금.
  ④ "켜놓기 대기속도 1초를 디폴트 값으로" — 저장값이 없으면 1초, v126까지 2초였던 사람도 한 번만 1초.

index.html 안의 블록·함수를 그대로 떼어 QuickJS 로 실행한다.
  · v118 clean-settings : 기본값·한 번 이행(ai_clean_off_v127)
  · v118 speech-clean   : 말 보정이 꺼져도 번역에 넘길 문장이 그대로 나오는지
  · v119 ai-connect     : aiUsingProxyOf / aiLocked / aiConnectSaveKey / aiKeyRowPaint
  · v127 wait-default   : waitMigrateV127 / waitSavedMs / #waitSel·#waitSel2 초기값

  python3 tests/clean_v127.py [index.html 경로]
"""
import hashlib
import json
import os
import re
import sys

import quickjs

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
DEFAULT = os.path.join(ROOT, 'index.html')
path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
html = open(path, encoding='utf-8').read()
try:
    import v290_testlib as _v290tl
    html = _v290tl.inline_modules(html)
except Exception:
    pass


def grab(tag):
    start = html.index('/* ==== ' + tag)
    end = html.index('/* ==== /' + tag)
    end = html.index('*/', end) + 2
    return html[start:end]


def block_between(a, b):
    i = html.index(a)
    j = html.index(b, i)
    return html[i:j]


def func_src(src, name):
    i = src.index('function ' + name + '(')
    k = src.index('{', i)
    depth, j, in_str = 0, k, None
    while j < len(src):
        c = src[j]
        if in_str:
            if c == '\\':
                j += 2
                continue
            if c == in_str:
                in_str = None
        elif c in '\'"`':
            in_str = c
        elif c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[i:j + 1]
        j += 1
    raise SystemExit('unbalanced: ' + name)


settings_block = grab('v118 clean-settings')
clean_block = grab('v118 speech-clean helpers')
wait_block = grab('v127 wait-default')
providers_block = grab('v127 providers')
wait_init = block_between("  var gatherTxt = '',", "  // v116: 대기속도를 바꾸면 자동 대화 모드에도")

# 실제 함수 본체를 떼어 온다 (사본을 검사하지 않는다)
HELPERS = '\n'.join([
    'var AI_PROXY_URL = "https://june-bee-ai.example.workers.dev";',
    'var AND = null;',
    'var aiProviderSel = null;',
    providers_block,
    func_src(html, 'aiUsingProxyOf'),
    func_src(html, 'aiIsApp'),
    func_src(html, 'aiUsableOf'),
    func_src(html, 'aiLocked'),
    func_src(html, 'aiUsingProxy'),
    func_src(html, 'aiProviderName'),
    func_src(html, 'aiCfMask'),
    func_src(html, 'aiKeyRowPaint'),
    func_src(html, 'aiConnectSaveKey'),
    func_src(html, 'aiConnectForget'),
])

HARNESS = r'''
/* ==== v164 시험 도우미 — 이 시험은 화면 언어 사전(V160_T)을 넣지 않는다.
   실제 코드와 같은 폴백으로 한국어 기본값을 그대로 돌려준다 (v160T 가 있으면 그걸 쓴다) ==== */
function v164T(k, d){ try{ if(typeof v160T === 'function') return v160T(k, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164F(k, v, d){ try{ if(typeof v160F === 'function') return v160F(k, v, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164Online(){ return true; }
function v164OfflineText(){ return v164T('netOffline', '인터넷 연결을 확인해 주세요'); }
function v164OfflineToast(){ return v164OfflineText(); }

/* ---------------- 가짜 localStorage ---------------- */
var __store = {};
var localStorage = {
  getItem: function(k){ return Object.prototype.hasOwnProperty.call(__store, k) ? __store[k] : null; },
  setItem: function(k, v){ __store[k] = String(v); },
  removeItem: function(k){ delete __store[k]; }
};
function seed(k, v){ __store[k] = String(v); }
function clearStore(){ for(var k in __store){ delete __store[k]; } }

/* ---------------- 가짜 화면 (id 로 만드는 가짜 버튼·입력칸) ---------------- */
function El(id){
  var self = this;
  this.id = id; this.hidden = false; this.textContent = ''; this.value = '';
  this.title = ''; this.placeholder = ''; this.style = {}; this._ev = {};
  this.classList = {
    _s: {},
    add: function(c){ self.classList._s[c] = true; },
    remove: function(c){ delete self.classList._s[c]; },
    toggle: function(c, on){
      if(on === undefined) on = !self.classList._s[c];
      if(on) self.classList._s[c] = true; else delete self.classList._s[c];
      return !!on;
    },
    contains: function(c){ return !!self.classList._s[c]; }
  };
}
El.prototype.addEventListener = function(ev, fn){ (this._ev[ev] = this._ev[ev] || []).push(fn); };
var els = {};
function $(id){ if(!els[id]) els[id] = new El(id); return els[id]; }

/* ---------------- 가짜 알림·부속 함수 ---------------- */
var toasts = [];
function toast(m){ toasts.push(String(m)); }
function updateLockWaitLabel(){}
function syncWaitNow(){}
function aiSetConnStatus(t){ return t; }
function aiProviderName(p){ return p === 'openai' ? 'ChatGPT' : (p === 'claude' ? 'Claude' : 'Gemini 3.5 Flash-Lite'); }
function aiOnboardMarked(){}
function aiOnboardPaint(){}
function aiConnectRowPaint(){ return ''; }
function aiSyncAutoStatus(){ return false; }
function paintAiCleanChip(){ return ''; }
function aiCleanFirstLine(s){ return String(s || '').split('\n')[0]; }
function aiCleanPrompt(t){ return 'clean: ' + t; }

/* ---------------- 가짜 타이머·AI ---------------- */
var __timers = [];
function setTimeout(fn, ms){ var id = __timers.length + 1; __timers.push({ id: id, fn: fn, ms: (ms === undefined ? 0 : ms) }); return id; }
function clearTimeout(id){ for(var i = __timers.length - 1; i >= 0; i--){ if(__timers[i].id === id) __timers.splice(i, 1); } }
function runTimers(){ var n = 0; while(__timers.length && n < 20){ var j = __timers.shift(); j.fn(); n++; } return n; }
var aiCalls = [];
function callAiProvider(prompt, img, opts){
  aiCalls.push({ prompt: prompt, img: img, opts: opts });
  return { then: function(ok){ if(typeof ok === 'function') ok('고친 문장'); return this; } };
}

var r = {};
function t(n, g){ r[n] = g; }
'''


def run_clean(seeds):
    """clean-settings 블록을 새 저장소로 한 번 실행한다 (앱을 새로 켠 것과 같다)."""
    ctx = quickjs.Context()
    js = HARNESS
    for k, v in seeds.items():
        js += 'seed(%s, %s);\n' % (json.dumps(k), json.dumps(v))
    js += settings_block
    js += r'''
paintCleanSettings();
JSON.stringify({
  pref: aiSpeechCleanOn(),
  speech: speechCleanOn(),
  store: localStorage.getItem('ai_clean_ai_v1'),
  flag: localStorage.getItem('ai_clean_off_v127'),
  btn: $('aiCleanBtn').textContent,
  speechBtn: $('cleanSpeechBtn').textContent
});
'''
    return ctx, json.loads(ctx.eval(js))


def run_wait(seeds):
    """v127 wait-default 블록 + 실제 초기화 코드를 그대로 실행한다."""
    ctx = quickjs.Context()
    js = HARNESS
    for k, v in seeds.items():
        js += 'seed(%s, %s);\n' % (json.dumps(k), json.dumps(v))
    js += wait_block + '\n' + wait_init
    js += r'''
JSON.stringify({
  ms: GATHER_MS, ms2: GATHER_MS_2,
  sel: $('waitSel').value, sel2: $('waitSel2').value,
  s1: localStorage.getItem('gather_ms_v1'),
  s2: localStorage.getItem('gather_ms2_v1'),
  flag: localStorage.getItem('wait_default_v127'),
  moved: (typeof waitMigrateV127 === 'function') ? waitMigrateV127() : null
});
'''
    return ctx, json.loads(ctx.eval(js))


fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-24s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-24s %s' % (name, detail))


print('clean v127 검사 —', path)

# ================================================================ ① AI 말 보정 기본값
ctx, a = run_clean({})
check('def_ai_off', a['pref'] is False, '저장값 없음 → AI 말 보정 꺼짐')
check('def_ai_store_none', a['store'] is None, '기본값을 저장소에 새로 쓰지 않는다 (없음 = 꺼짐)')
check('def_ai_flag', a['flag'] == '1', '이행 완료 표시 ai_clean_off_v127 = 1')
check('def_ai_btn', '꺼짐' in (a['btn'] or ''), repr(a['btn']))
check('def_speech_on', a['speech'] is True, '기기 안 말 보정은 그대로 기본 켜짐')
check('def_speech_btn', '켜짐' in (a['speechBtn'] or ''), repr(a['speechBtn']))

# ② 이미 이행한 뒤 사용자가 켠 사람 ('1' + 플래그) → 켜짐
ctx, b = run_clean({'ai_clean_ai_v1': '1', 'ai_clean_off_v127': '1'})
check('one_is_on', b['pref'] is True, "저장값 '1' → 켜짐")
check('one_btn', '켜짐' in (b['btn'] or ''), repr(b['btn']))

# ③ '0' → 꺼짐
ctx, c = run_clean({'ai_clean_ai_v1': '0'})
check('zero_is_off', c['pref'] is False, "저장값 '0' → 꺼짐")
check('zero_store', c['store'] == '0', '꺼짐은 그대로 둔다')

# ④ v126 까지 '1' 로 쓰던 사람 → 이번 버전에서 한 번만 꺼짐
ctx, d = run_clean({'ai_clean_ai_v1': '1'})
check('mig_off', d['pref'] is False, "기존 '1' 사용자도 v127 이행 후 꺼짐")
check('mig_store', d['store'] == '0', "저장값을 '0' 으로 옮긴다")
check('mig_flag', d['flag'] == '1', '플래그를 남긴다')

# ④-b 이행은 한 번만 — 켜 둔 사람은 다시 켜도 앱을 다시 열어도 켜짐
ctx.eval('setAiSpeechCleanOn(true);')
again = json.loads(ctx.eval(settings_block + r'''
JSON.stringify({ pref: aiSpeechCleanOn(), store: localStorage.getItem('ai_clean_ai_v1'),
                 flag: localStorage.getItem('ai_clean_off_v127') });
'''))
check('mig_once_on', again['pref'] is True, '이행 뒤 켜면 다시 켜진다')
check('mig_once_store', again['store'] == '1', "켜면 '1' 로 저장")
check('mig_once_reload', again['pref'] is True, '앱을 다시 열어도 켜짐 유지')

ctx.eval('setAiSpeechCleanOn(false);')
off = json.loads(ctx.eval(r'''JSON.stringify({ pref: aiSpeechCleanOn(), store: localStorage.getItem('ai_clean_ai_v1') });'''))
check('set_off_store', off['store'] == '0' and off['pref'] is False, "끄면 '0'")

# ================================================================ ② 키 자동 공유
ctx = quickjs.Context()
js = HARNESS + HELPERS + r'''
clearStore();
var k0 = getAiKey('gemini');                       // 처음엔 키 없음
var saved0 = aiConnectSaveKey('AIzaMINE');          // 무료 키 연결 화면에서 키를 넣고 '연결 확인'
var gk0 = localStorage.getItem('gemini_key_v1'), ak0 = localStorage.getItem('ai_key_gemini');
var k1 = getAiKey('gemini');                        // AI 도우미가 보는 키
var rowKey = (function(){
  var row = $('aiKeyRow'), mine = $('aiKeyMine');
  aiKeyRowPaint();
  return { rowHidden: !!row.hidden, mineHidden: !!mine.hidden, mine: mine.textContent };
})();
// 웹 모드
AND = null;
var webProxy = aiUsingProxy('gemini');
var webLocked = aiLocked();
AND = { ok: true };
var appProxy = aiUsingProxy('gemini');
aiConnectForget();
var k2 = getAiKey('gemini');
var afterForget = (function(){ aiKeyRowPaint(); return { rowHidden: !!$('aiKeyRow').hidden, mineHidden: !!$('aiKeyMine').hidden }; })();
AND = null;
JSON.stringify({
  k0: k0, saved0: saved0, k1: k1, gk: gk0,
  ak: ak0,
  webProxy: webProxy, webLocked: webLocked, appProxy: appProxy,
  rowKey: rowKey, k2: k2, afterForget: afterForget
});
'''
got = json.loads(ctx.eval(js))
check('key_none_first', got['k0'] == '', '처음엔 키가 없다')
check('key_saved', got['saved0'] is True and got['k1'] == 'AIzaMINE', '연결 화면에서 넣은 키를 AI 도우미가 그대로 쓴다')
check('key_both_store', got['gk'] == 'AIzaMINE' and got['ak'] == 'AIzaMINE',
      'gemini_key_v1 · ai_key_gemini 둘 다 저장 (한 키 공유)')
check('key_direct_web', got['webProxy'] is False, '키가 있으면 직접 호출 (중계 아님)')
check('key_unlocked_web', got['webLocked'] is False, '키가 있으면 웹에서도 AI 잠금 아님')
check('key_direct_app', got['appProxy'] is False, '앱에서도 키가 있으면 내 키로')
check('key_row_hidden', got['rowKey']['rowHidden'] is True, '키가 있으면 키 입력칸을 보이지 않게')
check('key_row_mine', got['rowKey']['mineHidden'] is False
      and '내 Gemini 키로 연결 중' in (got['rowKey']['mine'] or ''),
      repr(got['rowKey']['mine']))
check('key_forget', got['k2'] == '', '키를 지우면 비고')
check('key_row_back', got['afterForget']['rowHidden'] is False and got['afterForget']['mineHidden'] is True,
      '키를 지우면 다시 키 입력칸')

# ================================================================ ③ 키 없으면 중계 (앱) / 잠금 (웹)
ctx = quickjs.Context()
got = json.loads(ctx.eval(HARNESS + HELPERS + r'''
clearStore();
AND = { ok: true };
var appProxy = aiUsingProxy('gemini');
var appHas = aiUsableOf(AI_PROXY_URL, 'gemini', '', aiIsApp());
var appLocked = aiLocked();
AND = null;
var webProxy = aiUsingProxy('gemini');
var webHad = aiUsableOf(AI_PROXY_URL, 'gemini', '', aiIsApp());
var webLocked = aiLocked();
var noKey = getAiKey('gemini');
JSON.stringify({ appProxy: appProxy, appHas: appHas, appLocked: appLocked,
                 webProxy: webProxy, webHad: webHad, webLocked: webLocked, noKey: noKey });
'''))
check('nokey_app_proxy', got['appProxy'] is True and got['appHas'] is True,
      '키 없고 앱 → 자동 연결(중계)')
check('nokey_app_unlocked', got['appLocked'] is False, '앱은 키 없이도 AI 사용')
check('nokey_web_off', got['webProxy'] is False and got['webHad'] is False, '웹은 중계를 쓰지 않는다')
check('nokey_web_locked', got['webLocked'] is True, '키 없고 웹 → AI 잠금')
check('nokey_empty', got['noKey'] == '', '키 없음')

# ================================================================ ④ 말 보정이 꺼져도 번역은 그대로
ctx = quickjs.Context()
got = json.loads(ctx.eval(HARNESS + clean_block + settings_block + r'''
clearStore();
aiCalls.length = 0;
var done1 = null;
polishSpeech('음 어 오늘 날씨 좋네요', 'ko', true, function(v){ done1 = v; });
JSON.stringify({ off: aiSpeechCleanOn(), text: done1, calls: aiCalls.length,
                 speech: speechCleanOn() });
'''))
check('off_translate_text', (got['text'] or '').strip() != '', '말 보정이 꺼져도 번역할 문장은 나온다')
check('off_translate_calls', got['calls'] == 0, '꺼져 있으면 AI 를 부르지 않는다')
check('off_translate_pref', got['off'] is False, 'AI 말 보정은 꺼짐')
check('off_translate_speech', got['speech'] is True, '기기 안 보정은 살아 있다')

# ================================================================ ⑤ 대기속도 기본 1초
_, w0 = run_wait({})
check('wait_def_fresh', w0['ms'] == 700 and w0['ms2'] == 700, '저장값 없음 → 0.7초 (v152)')
check('wait_sel_fresh', w0['sel'] == '700' and w0['sel2'] == '700', '두 select 모두 0.7초가 골라져 있다 (v152)')
check('wait_flag_fresh', w0['flag'] == '1', 'wait_default_v127 = 1')

_, w1 = run_wait({'gather_ms_v1': '2000', 'gather_ms2_v1': '2000'})
check('wait_mig_2s', w1['ms'] == 700 and w1['ms2'] == 700, 'v126 에서 2초였던 사람 → 0.7초로 이행')
check('wait_mig_store', w1['s1'] == '700' and w1['s2'] == '700', '저장값도 0.7초로 바꾼다')
check('wait_mig_sel', w1['sel'] == '700' and w1['sel2'] == '700', '화면도 0.7초')

_, w2 = run_wait({'gather_ms_v1': '1000', 'gather_ms2_v1': '700', 'wait_default_v127': '1'})
check('wait_keep_1s', w2['ms'] == 700, '예전 기본 1초는 한 번 0.7초로 (v152 jb_silence_07_v152)')
check('wait_keep_07', w2['ms2'] == 700 and w2['sel2'] == '700', '골라 둔 0.7초는 그대로')
check('wait_no_mig', w2['moved'] is False, '플래그가 있으면 다시 이행하지 않는다')

_, w3 = run_wait({'gather_ms_v1': '2000', 'gather_ms2_v1': '500', 'wait_default_v127': '1'})
check('wait_after_2s', w3['ms'] == 700 and w3['sel'] == '700', 'v152: 저장값 2초여도 세 모드 모두 0.7초로 통일')
check('wait_after_05', w3['ms2'] == 700 and w3['sel2'] == '700', 'v152: 아래 패널도 0.7초')

_, w4 = run_wait({'gather_ms_v1': '500', 'wait_default_v127': '1'})
check('wait_keep_05', w4['ms'] == 700 and w4['sel'] == '700', 'v152: 저장값 0.5초여도 0.7초 (선택 기능 없앰)')
check('wait_other_default', w4['ms2'] == 700, '아래 패널에 저장값이 없으면 0.7초')

# ================================================================ ⑥ AI 제공자: Gemini · Cloudflare
ctx = quickjs.Context()
got = json.loads(ctx.eval(HARNESS + HELPERS + r'''
clearStore();
var ids = aiProviderIds();
/* 예전 저장값(openai) → Gemini 로 복구 */
seed('ai_provider_v1', 'openai');
var p1 = getAiProvider();
var stored1 = localStorage.getItem('ai_provider_v1');
var name1 = aiProviderName('openai');
seed('ai_provider_v1', 'claude');
var p2 = getAiProvider();
var stored2 = localStorage.getItem('ai_provider_v1');
/* 목록에 있는 값은 그대로 */
seed('ai_provider_v1', 'cloudflare');
var p3 = getAiProvider();
var stored3 = localStorage.getItem('ai_provider_v1');
clearStore();
/* Cloudflare 는 Account ID + Token 둘 다 있어야 내 키로 부른다 */
seed('ai_provider_v1', 'cloudflare');
seed('ai_key_cloudflare', 'cf-token-1234');
var tokOnly = getAiKey('cloudflare');
AND = { ok: true };
var tokOnlyApp = aiUsingProxy('cloudflare');
AND = null;
var tokOnlyWeb = aiUsingProxy('cloudflare');
var tokOnlyLocked = aiLocked();
seed('ai_cf_account_v1', 'acc-0123456789');
var both = getAiKey('cloudflare');
var bothProxy = aiUsingProxy('cloudflare');
var bothLocked = aiLocked();
var paintBoth = (function(){ aiKeyRowPaint(); return { row: !!$('aiKeyRow').hidden, cf: !!$('aiCfAccountRow').hidden, hint: !!$('aiCfHint').hidden, clear: !!$('aiKeyClearBtn').hidden, mine: $('aiKeyMine').textContent }; })();
clearStore();
seed('ai_provider_v1', 'cloudflare');
var paintNone = (function(){ aiKeyRowPaint(); return { row: !!$('aiKeyRow').hidden, cf: !!$('aiCfAccountRow').hidden, hint: !!$('aiCfHint').hidden, clear: !!$('aiKeyClearBtn').hidden }; })();
JSON.stringify({ ids: ids, p1: p1, stored1: stored1, name1: name1, p2: p2, stored2: stored2, p3: p3, stored3: stored3,
                 tokOnly: tokOnly, tokOnlyApp: tokOnlyApp, tokOnlyWeb: tokOnlyWeb, tokOnlyLocked: tokOnlyLocked,
                 both: both, bothProxy: bothProxy, bothLocked: bothLocked, paintBoth: paintBoth, paintNone: paintNone });
'''))
check('prov_ids', got['ids'] == ['gemini', 'cloudflare'], repr(got['ids']))
check('prov_mig_openai', got['p1'] == 'gemini' and got['stored1'] == 'gemini', '저장값 openai → Gemini 복구')
check('prov_name_old', got['name1'] == 'Gemini 3.5 Flash-Lite', '예전 이름은 Gemini 로')
check('prov_mig_claude', got['p2'] == 'gemini' and got['stored2'] == 'gemini', '저장값 claude → Gemini 복구')
check('prov_keep_cf', got['p3'] == 'cloudflare' and got['stored3'] == 'cloudflare', 'cloudflare 는 그대로')
check('cf_token_only', got['tokOnly'] == '' and got['tokOnlyApp'] is True and got['tokOnlyWeb'] is False,
      '토큰만 있으면 내 키로 안 부른다 — 앱은 중계')
check('cf_token_only_lock', got['tokOnlyLocked'] is True, '웹은 잠금')
check('cf_both_key', got['both'] == 'cf-token-1234' and got['bothProxy'] is False, '둘 다 있으면 직접 호출')
check('cf_both_unlocked', got['bothLocked'] is False, '둘 다 있으면 잠금 아님')
check('cf_paint_both', got['paintBoth']['row'] is True and got['paintBoth']['cf'] is True
      and got['paintBoth']['hint'] is True and got['paintBoth']['clear'] is False,
      '저장되면 입력칸을 닫고 지우기 버튼')
check('cf_masked', '내 Cloudflare Workers AI 키로 연결 중' in (got['paintBoth']['mine'] or '')
      and 'cf-token-1234' not in (got['paintBoth']['mine'] or '')
      and '••••1234' in (got['paintBoth']['mine'] or ''), repr(got['paintBoth']['mine']))
check('cf_paint_none', got['paintNone']['row'] is False and got['paintNone']['cf'] is False
      and got['paintNone']['hint'] is False and got['paintNone']['clear'] is True,
      '값이 없으면 두 칸 + 안내를 보여 준다')

# ================================================================ 정적 검사
check('src_clean_once', "localStorage.getItem('ai_clean_ai_v1') === '1'" in settings_block,
      "기본값 판정은 '1' 일 때만 켜짐")
check('src_clean_flag', 'ai_clean_off_v127' in settings_block, '한 번 이행 플래그')
check('src_set_store', "localStorage.setItem('ai_clean_ai_v1', aiCleanPref ? '1' : '0')" in settings_block,
      '토글은 1/0 을 그대로 저장')
check('src_chip_off_html', '>🤖 꺼짐</button>' in html, '메인 칩 초기 글자도 꺼짐')
check('src_btn_off_html', '🤖 AI로 말 고쳐서 번역 · 꺼짐' in html, '⚙️ 설정 토글 초기 글자도 꺼짐')
check('src_key_row_html', 'id="aiKeyRow"' in html and 'id="aiKeyMine"' in html,
      'AI 도우미에 키 입력칸 ↔ 내 키 줄')
check('src_key_share', "localStorage.setItem('ai_key_gemini', k)" in html
      and "localStorage.getItem('gemini_key_v1') || localStorage.getItem('ai_key_gemini')" in html,
      '연결 화면 키 = 도우미 키 (한 저장 키)')
check('src_wait_default', 'var WAIT_DEFAULT_MS = 700;' in html, '기본 대기 0.7초 (v152)')
check('src_wait_flag', 'wait_default_v127' in html, '대기속도 한 번 이행 플래그')
check('src_wait_bridge', "B.setSilenceMs(parseInt(ms, 10) || 700)" in html, '앱 브리지 기본도 0.7초 (v152)')
check('src_wait_selected', html.count('<option value="700" selected>') == 2, '두 select 의 0.7초가 기본 선택 (v152)')
check('src_no_openai_opt', '<option value="openai"' not in html and '<option value="claude"' not in html,
      '선택칸에 ChatGPT·Claude 항목 없음')
check('src_cf_opt', '<option value="cloudflare">' in html and '<option value="gemini">' in html, 'Gemini · Cloudflare 둘')
check('src_no_gpt_words', 'ChatGPT (' not in html and 'OpenAI GPT' not in html and 'Anthropic Haiku' not in html,
      '문구에서 ChatGPT 언급 제거')
check('src_cf_fields', 'id="aiCfAccountInput"' in html and 'id="aiKeyClearBtn"' in html,
      'Account ID 칸 · 지우기 버튼')
check('src_cf_both_required', "p === 'cloudflare' && (k || acc) && !(k && acc)" in html,
      '하나라도 비면 저장하지 않는다')
check('src_cf_url', "'/ai/run/' + AI_CF_MODEL" in html
      and "'https://api.cloudflare.com/client/v4/accounts/'" in html,
      'Account · Token 으로 실제 호출 주소')
check('src_cf_model', "var AI_CF_MODEL = '@cf/meta/llama-3.2-11b-vision-instruct';" in html,
      '무료 등급 기본 글·사진 모델')
check('src_prov_lists', "{ id: 'gemini'" in providers_block and "{ id: 'cloudflare'" in providers_block,
      'AI_PROVIDERS = Gemini · Cloudflare')
check('src_prov_options', "aiProviderSel.appendChild(opt)" in html and 'AI_PROVIDERS[pi].label' in html,
      '선택칸 옵션도 AI_PROVIDERS 에서 만든다 (목록 한 곳)')
check('src_prov_migrate', "localStorage.setItem('ai_provider_v1', 'gemini')" in providers_block,
      '예전 저장값은 Gemini 로 되돌린다')

# ---------- 상단 줄: 오른쪽 정렬 · 다크 아이콘을 지도 오른쪽으로 ----------
row = re.search(r'<div class="topacts">(.*?)\n      </div>', html, re.S).group(1)
order = re.findall(r'id="([A-Za-z0-9_]+)"', row)
check('top_order', order == ['proBtn', 'uiLangSel', 'mapToggleBtn', 'themeBtn', 'helpBtn', 'setBtn', 'aiCleanChip'],
      repr(order))
check('top_dark_after_map', order.index('themeBtn') == order.index('mapToggleBtn') + 1,
      '다크모드 아이콘이 지도 바로 오른쪽 (DOM·탭 순서)')
topacts_rule = re.search(r'\.topacts\{([^}]*)\}', html).group(1)
# v132: 준 요청("위에 오프라인팩 라인 한줄 꽉차게")으로 오른쪽 정렬을 버리고 한 줄을 좌우로 꽉 채운다
check('top_right_aligned', 'justify-content:flex-end' in topacts_rule
      or re.search(r'\.topacts > :first-child\{margin-left:auto\}', html) is not None
      or ('justify-content:space-between' in topacts_rule
          and re.search(r'\.topacts > \*\{flex:1 0 auto', html) is not None),
      '남는 폭은 버튼들이 나눠 가진다 (v132: 한 줄 꽉 차게 · 예전 v127 오른쪽 정렬도 인정)')
check('top_scroll_kept', 'overflow-x:auto' in topacts_rule and 'flex-wrap:nowrap' in topacts_rule,
      '넘치면 그대로 가로 스크롤')

gradle = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
check('src_ver_code', 'versionCode = 184' in gradle, 'v140 (versionCode 140)')
check('src_ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.3.8')

asset = os.path.join(ROOT, 'android/app/src/main/assets/index.html')
h1 = hashlib.sha256(open(DEFAULT, 'rb').read()).hexdigest()
h2 = hashlib.sha256(open(asset, 'rb').read()).hexdigest()
check('src_same_asset', h1 == h2, h1[:16] + ' / ' + h2[:16])
print('  index.html sha256 =', h1)

print()
if fails:
    print('실패 %d / %d' % (len(fails), checks[0]), fails)
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
