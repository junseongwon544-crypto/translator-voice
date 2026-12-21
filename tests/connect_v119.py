# -*- coding: utf-8 -*-
"""v119 검사 — 각자 Gemini 키 직접 사용 / 무료 AI 연결 화면 / AI 보정 칩.

준 결정(2026-12-15):
  ① 내 키가 있으면 그 키로 직접 호출, 없으면 앱(Pro)만 중계 서버.
     웹(무료)에서 키가 없으면 중계 서버를 쓰지 않고 **AI 기능만 잠금** (번역은 그대로).
  ② 첫 실행에 '🔗 무료 AI 연결' 화면 (키 없음 + 아직 안 누름). '나중에'를 눌러도 앱은 그대로 쓰고 AI만 잠긴다.
  ③ 메인 화면 '🤖 AI 보정' 칩 — ⚙️ 설정의 AI 보정 토글과 같은 저장 키(ai_clean_ai_v1).
     v127: AI 말 보정은 기본 꺼짐 — 아래 ⑤·⑥ 은 '켜짐' 상태를 만들어 놓고 토글을 본다.

index.html 안의 두 블록을 그대로 떼어 QuickJS 로 실행한다.
  1) v118 clean-settings : speechCleanOn / aiSpeechCleanOn / set... / paintCleanSettings
  2) v119 ai-connect     : aiUsingProxyOf / aiUsableOf / aiLocked / aiOnboardNeeded /
                           aiConnectCheck / aiConnectPaste / paintAiCleanChip / toggleAiCleanChip ...

  python3 tests/connect_v119.py [index.html 경로]
"""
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


settings_block = grab('v118 clean-settings')
connect_block = grab('v119 ai-connect')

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
function seed(k, v){ __store[k] = v; }
function clearStore(){ for(var k in __store){ delete __store[k]; } }

/* ---------------- 가짜 화면 (id 로 만드는 가짜 버튼·입력칸) ---------------- */
function El(id){
  var self = this;
  this.id = id;
  this.hidden = false;
  this.textContent = '';
  this.value = '';
  this.title = '';
  this.placeholder = '';
  this.style = {};
  this._ev = {};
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
El.prototype.fire = function(ev, arg){ var l = this._ev[ev] || []; for(var i = 0; i < l.length; i++){ l[i](arg || {}); } };
El.prototype.focus = function(){};
var els = {};
function $(id){
  if(!els[id]){
    var e = new El(id);
    if(/Modal$/.test(id) || id === 'aiConnectStatus' || id === 'aiConnectClearBtn') e.hidden = true;
    els[id] = e;
  }
  return els[id];
}

/* ---------------- 가짜 타이머 ---------------- */
var timers = [];
function setTimeout(fn, ms){ var id = timers.length + 1; timers.push({ id:id, fn:fn, ms:(ms === undefined ? 0 : ms) }); return id; }
function clearTimeout(id){ for(var i = timers.length - 1; i >= 0; i--){ if(timers[i].id === id) timers.splice(i, 1); } }
function delays(){ var a = []; for(var i = 0; i < timers.length; i++) a.push(timers[i].ms); return a; }
function runTimers(){ var n = 0; while(timers.length && n < 20){ var j = timers.shift(); try{ j.fn(); }catch(e){} n++; } return n; }

/* ---------------- 가짜 알림·상태·AI ---------------- */
var toasts = [];
function toast(m){ toasts.push(String(m)); }
var connStatus = '';
function aiSetConnStatus(t, s){ connStatus = t || ''; return t; }
var provider = 'gemini';
function getAiProvider(){ return provider; }
function getAiKey(p){
  var q = p || provider;
  var k = localStorage.getItem('ai_key_' + q) || (q === 'gemini' ? localStorage.getItem('gemini_key_v1') : '') || '';
  return String(k).trim();
}

/* ---------------- 가짜 네트워크 (Gemini 모델 목록 확인) ---------------- */
var fetchCalls = [], fetchReply = { ok: true, status: 200 };
function fetch(url, opts){
  fetchCalls.push({ url: String(url), opts: opts || null });
  var r = fetchReply;
  return { then: function(ok, bad){ if(typeof ok === 'function'){ ok(r); } return this; } };
}

/* ---------------- 웹/앱 구분 (AND 가 있으면 앱) ---------------- */
var AND = null;
var AI_PROXY_URL = 'https://june-bee-ai.example.workers.dev';

function webMode(){ AND = null; }
function appMode(){ AND = { ok: true }; }

/* 앱의 aiUsingProxy 와 같은 얇은 껍데기 (본체는 index.html 쪽, 테스트는 aiUsingProxyOf 를 직접 본다) */
function aiUsingProxy(prov, key){
  var p = prov || getAiProvider();
  var k = (key == null) ? getAiKey(p) : key;
  return aiUsingProxyOf(AI_PROXY_URL, p, k, aiIsApp());
}

var r = {};
function t(name, got){ r[name] = got; }
'''

TESTS = r'''
/* ================= ① 3분기: 키 있음 / 앱+키없음 / 웹+키없음 ================= */
webMode();
t('b_key_direct', aiUsingProxyOf('https://p', 'gemini', 'KEY123', false));     // 내 키 → 직접
t('b_app_nokey_proxy', aiUsingProxyOf('https://p', 'gemini', '', true));       // 앱+키없음 → 중계
t('b_web_nokey_noproxy', aiUsingProxyOf('https://p', 'gemini', '', false));    // 웹+키없음 → 중계 안 씀
t('b_nourl_app', aiUsingProxyOf('', 'gemini', '', true));                      // 중계 주소 없으면 직접
t('b_usable_key', aiUsableOf('https://p', 'gemini', 'KEY123', false));
t('b_usable_app', aiUsableOf('https://p', 'gemini', '', true));
t('b_usable_web', aiUsableOf('https://p', 'gemini', '', false));
t('b_locked_web', aiLocked());
t('b_using_web', aiUsingProxy('gemini'));
seed('gemini_key_v1', 'KEY123');
t('b_locked_web_key', aiLocked());
t('b_using_web_key', aiUsingProxy('gemini'));
t('b_usable_web_key', aiUsableOf('https://p', 'gemini', 'KEY123', false));
clearStore();
appMode();
t('b_using_app_nokey', aiUsingProxy('gemini'));
t('b_usable_app_nokey', aiUsableOf('https://p', 'gemini', '', true));
webMode();

/* ================= ② 온보딩 표시 조건 (웹·첫 실행) ================= */
clearStore();
t('on_fresh', aiOnboardNeeded());                       // 키 없음 + 미완료 → 띄운다
t('on_chip_locked', paintAiCleanChip());                // 잠금 표시
t('on_row_web', aiConnectRowPaint());                   // 설정 줄도 '연결 필요'
t('on_start_timer', delays());                          // 시작 1.5초 뒤
runTimers();
t('on_modal_open', $('aiConnectModal').hidden);         // false = 열림
t('on_key_empty', $('aiConnectKeyInput').value);
/* '나중에' → 다시 안 뜨고, 앱은 그대로 쓰되 AI 만 잠금 */
$('aiConnectLaterBtn').fire('click');
t('on_later_flag', localStorage.getItem('ai_onboard_done_v1'));
t('on_later_closed', $('aiConnectModal').hidden);
t('on_after_later', aiOnboardNeeded());                 // v123: '나중에' 뒤 7일은 다시 안 뜬다
t('on_after_later_locked', aiLocked());                 // AI 는 여전히 잠금
/* 잠긴 칩을 누르면 토글 대신 무료 키 연결 화면 */
paintAiCleanChip();
t('on_chip_locked_again', $('aiCleanChip').textContent);
t('on_chip_click_ret', toggleAiCleanChip());
t('on_chip_click_modal', $('aiConnectModal').hidden);
t('on_chip_click_toast', toasts[toasts.length - 1]);
t('on_chip_click_store', localStorage.getItem('ai_clean_ai_v1'));

/* ================= ③ 연결 확인 — 실패 ================= */
clearStore();
$('aiConnectModal').hidden = true;
fetchCalls.length = 0;
fetchReply = { ok: false, status: 403 };
t('cf_bad_ret', aiConnectCheck('badkey'));
t('cf_bad_url', fetchCalls.length ? fetchCalls[0].url : '');
t('cf_bad_get', fetchCalls.length && fetchCalls[0].opts ? fetchCalls[0].opts.method : null);
t('cf_bad_saved', localStorage.getItem('gemini_key_v1'));
t('cf_bad_status', $('aiConnectStatus').textContent);
t('cf_bad_status_shown', $('aiConnectStatus').hidden);
t('cf_bad_flag', localStorage.getItem('ai_onboard_done_v1'));

/* ================= ④ 연결 확인 — 성공 ================= */
clearStore();
fetchCalls.length = 0;
fetchReply = { ok: true, status: 200 };
$('aiConnectKeyInput').value = 'AIzaGOODKEY';
t('cf_ok_ret', aiConnectCheck(null));
t('cf_ok_url', fetchCalls.length ? fetchCalls[0].url : '');
t('cf_ok_saved', localStorage.getItem('gemini_key_v1'));
t('cf_ok_alias', localStorage.getItem('ai_key_gemini'));
t('cf_ok_flag', localStorage.getItem('ai_onboard_done_v1'));
t('cf_ok_status', $('aiConnectStatus').textContent);
t('cf_ok_needed', aiOnboardNeeded());
runTimers();                                     // 성공 문구 잠깐 보여 주고 닫기
t('cf_ok_closed', $('aiConnectModal').hidden);
t('cf_ok_chip', $('aiCleanChip').textContent);   // 이제 'AI 보정 켜짐'
t('cf_ok_row', aiConnectRowPaint());             // '내 키로 연결 중'
t('cf_ok_locked', aiLocked());

/* ================= ⑤ AI 보정 칩 ↔ ⚙️ 설정 토글 (같은 저장 키) ================= */
/* v127: 기본이 꺼짐이라 토글을 보기 전에 '켜짐' 상태를 만든다 */
setAiSpeechCleanOn(true);
t('chip_on_text', paintAiCleanChip());
t('chip_off_ret', toggleAiCleanChip());
t('chip_off_store', localStorage.getItem('ai_clean_ai_v1'));
t('chip_off_text', $('aiCleanChip').textContent);
t('chip_off_settings', $('aiCleanBtn').textContent);
t('chip_off_pref', aiSpeechCleanOn());
t('chip_on_ret2', toggleAiCleanChip());
t('chip_on_store2', localStorage.getItem('ai_clean_ai_v1'));
t('chip_on_text2', $('aiCleanChip').textContent);
t('chip_on_settings2', $('aiCleanBtn').textContent);
/* 설정에서 꺼도 칩이 따라 바뀐다 */
setAiSpeechCleanOn(false);
t('chip_sync_from_settings', $('aiCleanChip').textContent);
setAiSpeechCleanOn(true);

/* ================= ⑤-b 폴백 판단 (401·403·429 · Gemini 400 키 오류) ================= */
t('fb_401', aiFallbackNeeded(401, 'Unauthorized'));
t('fb_403', aiFallbackNeeded(403, 'Forbidden'));
t('fb_429', aiFallbackNeeded(429, 'quota'));
t('fb_400_key', aiFallbackNeeded(400, 'API key not valid. Please pass a valid API key.'));
t('fb_400_other', aiFallbackNeeded(400, 'Invalid image data'));
t('fb_500', aiFallbackNeeded(500, 'internal'));
t('fb_none', aiFallbackNeeded(0, ''));

/* ================= ⑥ 앱(Pro) + 키 없음 ================= */
clearStore();
appMode();
setAiSpeechCleanOn(false);                      // v127 기본값(꺼짐)에서 시작
t('app_locked', aiLocked());
t('app_chip', paintAiCleanChip());
t('app_row', aiConnectRowPaint());
t('app_needed', aiOnboardNeeded());              // 앱도 첫 실행엔 안내를 띄운다
t('app_toggle_ret', toggleAiCleanChip());        // 앱은 AI 가 되니 그대로 토글
t('app_toggle_store', localStorage.getItem('ai_clean_ai_v1'));
webMode();

JSON.stringify(r);
'''

top_labels_block = grab('v124 top labels')
js = 'var uiLang = "ko";\n' + HARNESS + '\n' + settings_block + '\n' + connect_block + '\n' + top_labels_block + '\n' + TESTS

if os.environ.get('CONNECT_V119_DUMP'):
    open(os.environ['CONNECT_V119_DUMP'], 'w', encoding='utf-8').write(js)

ctx = quickjs.Context()
raw = ctx.eval(js)
got = json.loads(raw)

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-24s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-24s %s' % (name, detail))


print('connect v119 검사 —', path)

# ---------- ① 3분기 ----------
check('b_key_direct', got.get('b_key_direct') is False, '내 키가 있으면 직접 호출')
check('b_app_nokey_proxy', got.get('b_app_nokey_proxy') is True, '앱(Pro)+키 없음 → 중계 서버')
check('b_web_nokey_noproxy', got.get('b_web_nokey_noproxy') is False, '웹(무료)+키 없음 → 중계 서버 안 씀')
check('b_nourl_app', got.get('b_nourl_app') is False, '중계 주소 없으면 직접')
check('b_usable_key', got.get('b_usable_key') is True)
check('b_usable_app', got.get('b_usable_app') is True)
check('b_usable_web', got.get('b_usable_web') is False, '웹+키 없음 → AI 잠금')
check('b_locked_web', got.get('b_locked_web') is True, '웹+키 없음 → 잠금')
check('b_using_web', got.get('b_using_web') is False)
check('b_locked_web_key', got.get('b_locked_web_key') is False, '키를 넣으면 잠금 풀림')
check('b_using_web_key', got.get('b_using_web_key') is False, '키가 있으면 직접')
check('b_usable_web_key', got.get('b_usable_web_key') is True)
check('b_using_app_nokey', got.get('b_using_app_nokey') is True, '앱은 키 없이 중계')
check('b_usable_app_nokey', got.get('b_usable_app_nokey') is True)

# ---------- ② 온보딩 ----------
check('on_fresh', got.get('on_fresh') is True, '첫 실행 → 안내를 띄운다')
check('on_chip_locked', '키 필요' in (got.get('on_chip_locked') or ''), repr(got.get('on_chip_locked')))
check('on_row_web', 'AI 연결' in (got.get('on_row_web') or ''), repr(got.get('on_row_web')))
check('on_start_timer', 1500 in (got.get('on_start_timer') or []), repr(got.get('on_start_timer')))
check('on_modal_open', got.get('on_modal_open') is False, '1.5초 뒤 모달이 열린다')
check('on_key_empty', got.get('on_key_empty') == '', '빈 입력칸')
check('on_later_flag', got.get('on_later_flag') == '1', "('나중에') 완료 표시")
check('on_later_closed', got.get('on_later_closed') is True)
check('on_after_later', got.get('on_after_later') is False, 'v123: 나중에를 누르면 7일 뒤에 다시 뜬다')
check('on_after_later_locked', got.get('on_after_later_locked') is True, '나중에를 눌러도 AI 만 잠금')
check('on_chip_locked_again', '키 필요' in (got.get('on_chip_locked_again') or ''))
check('on_chip_click_ret', got.get('on_chip_click_ret') is False, '잠긴 칩은 토글하지 않는다')
check('on_chip_click_modal', got.get('on_chip_click_modal') is False, '잠긴 칩 → 무료 키 연결 화면')
check('on_chip_click_toast', '무료 키' in (got.get('on_chip_click_toast') or ''), repr(got.get('on_chip_click_toast')))
check('on_chip_click_store', got.get('on_chip_click_store') is None, '저장 키를 건드리지 않는다')

# ---------- ③ 연결 확인 실패 ----------
check('cf_bad_ret', got.get('cf_bad_ret') is True, '확인을 시작한다')
check('cf_bad_url', '/v1beta/models?key=badkey' in (got.get('cf_bad_url') or ''), repr(got.get('cf_bad_url')))
check('cf_bad_get', got.get('cf_bad_get') == 'GET', '모델 목록 GET 으로 확인')
check('cf_bad_saved', got.get('cf_bad_saved') is None, '실패하면 저장하지 않는다')
check('cf_bad_status', '확인해 주세요' in (got.get('cf_bad_status') or ''), repr(got.get('cf_bad_status')))
check('cf_bad_status_shown', got.get('cf_bad_status_shown') is False)
check('cf_bad_flag', got.get('cf_bad_flag') is None, '실패는 완료로 치지 않는다')

# ---------- ④ 연결 확인 성공 ----------
check('cf_ok_ret', got.get('cf_ok_ret') is True)
check('cf_ok_url', '/v1beta/models?key=AIzaGOODKEY' in (got.get('cf_ok_url') or ''), repr(got.get('cf_ok_url')))
check('cf_ok_saved', got.get('cf_ok_saved') == 'AIzaGOODKEY', 'gemini_key_v1 에 저장')
check('cf_ok_alias', got.get('cf_ok_alias') == 'AIzaGOODKEY', 'ai_key_gemini 도 같이')
check('cf_ok_flag', got.get('cf_ok_flag') == '1', 'ai_onboard_done_v1 = 1')
check('cf_ok_status', '연결' in (got.get('cf_ok_status') or ''), repr(got.get('cf_ok_status')))
check('cf_ok_needed', got.get('cf_ok_needed') is False, '연결하면 다시 안 뜬다')
check('cf_ok_closed', got.get('cf_ok_closed') is True, '모달이 닫힌다')
check('cf_ok_chip', '키 필요' not in (got.get('cf_ok_chip') or '') and '꺼짐' in (got.get('cf_ok_chip') or ''),
      'v127: 키를 넣으면 칩이 잠금에서 벗어난다 (AI 보정 기본은 꺼짐) %r' % (got.get('cf_ok_chip'),))
check('cf_ok_row', '내 키로 연결 중' in (got.get('cf_ok_row') or ''), repr(got.get('cf_ok_row')))
check('cf_ok_locked', got.get('cf_ok_locked') is False)

# ---------- ⑤ 칩 ↔ 설정 토글 ----------
check('chip_on_text', '켜짐' in (got.get('chip_on_text') or ''), repr(got.get('chip_on_text')))
check('chip_off_ret', got.get('chip_off_ret') is False)
check('chip_off_store', got.get('chip_off_store') == '0', "ai_clean_ai_v1 = '0'")
check('chip_off_text', '꺼짐' in (got.get('chip_off_text') or ''), repr(got.get('chip_off_text')))
check('chip_off_settings', '꺼짐' in (got.get('chip_off_settings') or ''), '설정 토글도 같이 꺼짐')
check('chip_off_pref', got.get('chip_off_pref') is False)
check('chip_on_ret2', got.get('chip_on_ret2') is True)
check('chip_on_store2', got.get('chip_on_store2') == '1', "v127: 켜면 '1' 로 저장")
check('chip_on_text2', '켜짐' in (got.get('chip_on_text2') or ''))
check('chip_on_settings2', '켜짐' in (got.get('chip_on_settings2') or ''))
check('chip_sync_from_settings', '꺼짐' in (got.get('chip_sync_from_settings') or ''), '설정에서 끄면 칩도 따라간다')

# ---------- ⑤-b 폴백 판단 ----------
check('fb_401', got.get('fb_401') is True)
check('fb_403', got.get('fb_403') is True)
check('fb_429', got.get('fb_429') is True, '한도 초과')
check('fb_400_key', got.get('fb_400_key') is True, 'Gemini 400 + 키 오류 문구')
check('fb_400_other', got.get('fb_400_other') is False, '다른 400 은 폴백하지 않는다')
check('fb_500', got.get('fb_500') is False)
check('fb_none', got.get('fb_none') is False, '네트워크 오류는 그대로 알린다')

# ---------- ⑥ 앱(Pro) ----------
check('app_locked', got.get('app_locked') is False, '앱은 키 없이도 AI 사용')
check('app_chip', '꺼짐' in (got.get('app_chip') or ''), 'v127: 앱도 기본은 꺼짐 %r' % (got.get('app_chip'),))
check('app_row', '자동 연결' in (got.get('app_row') or ''), repr(got.get('app_row')))
check('app_needed', got.get('app_needed') is True, '앱도 첫 실행엔 무료 키 안내')
check('app_toggle_ret', got.get('app_toggle_ret') is True, '꺼짐 → 누르면 켜짐')
check('app_toggle_store', got.get('app_toggle_store') == '1', '앱에서는 칩이 그대로 토글')

# ---------- 소스 확인 ----------
check('src_proxy_branch', 'return !!(proxyUrl && isApp);' in html, '키 없으면 앱에서만 중계')
check('src_delegate', 'return aiUsingProxyOf(AI_PROXY_URL, p, k, aiIsApp());' in html)
# v147: 폴백 호출은 proxyReq(0) 로 바뀌었고, 사진 요청이면 어떤 사유든 앱에서 한 번 중계로 넘어간다
check('src_fallback', 'aiFallbackNeeded(err && err.status, err && (err.apiMessage || err.message))' in html
      and ('return proxyReq(0);' in html or 'return proxyReq();' in html), '키 오류·한도면 한 번만 중계로 폴백')
check('src_fallback_codes', 'status === 401 || status === 403 || status === 429' in html)
check('src_fallback_key400', '/api[ _-]?key/i.test' in html, 'Gemini 400(키 오류)도 폴백')
check('src_fallback_app_only', 'if(!useProxy && AI_PROXY_URL && aiIsApp())' in html,
      '웹(무료)은 키가 틀렸다고 중계로 넘어가지 않는다')
check('src_ready_lock', 'return !!(typeof aiHasKey === \'function\' && aiHasKey());' in html,
      'aiReady 가 웹 잠금을 따른다')
check('src_no_global_lock', 'AI 기능만' in html or 'AI 기능을 쓰려면' in html)
check('src_chip_html', 'id="aiCleanChip"' in html)
check('src_onboard_html', 'id="aiConnectModal"' in html and 'id="aiConnectRow"' in html)
check('src_open_ext', 'aistudio.google.com/apikey' in html)
check('src_verify', 'generativelanguage.googleapis.com/v1beta/models?key=' in html)
check('src_clip_js', 'AND.readClipboard' in html and 'Native.readClipboard = function' in html)

kt = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'),
          encoding='utf-8').read()
check('src_clip_kt', '@JavascriptInterface\n        fun readClipboard(): String' in kt, 'MainActivity.readClipboard')
check('src_clip_import', 'import android.content.ClipboardManager' in kt)

gradle = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
check('src_ver_code', 'versionCode = 184' in gradle, 'v140 (versionCode 140)')
check('src_ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.3.8')

import hashlib
root_html = open(DEFAULT, 'rb').read()
asset = os.path.join(ROOT, 'android/app/src/main/assets/index.html')
asset_html = open(asset, 'rb').read()
h1 = hashlib.sha256(root_html).hexdigest()
h2 = hashlib.sha256(asset_html).hexdigest()
check('src_same_asset', h1[:16] == h2[:16] and len(root_html) == len(asset_html), '%s / %s' % (h1[:16], h2[:16]))
print('  index.html sha256 =', h1, '(%d bytes)' % len(root_html))

print()
if fails:
    print('실패 %d / %d' % (len(fails), checks[0]), fails)
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
