# -*- coding: utf-8 -*-
"""v147 검사 — 🔐 API 키 자동 유지(SharedPreferences) + 사진·라이브 AI 연결 수정 + 초록 진행 동그라미

준 신고(2026-12-16)
  ① "업데이트할 때마다 key를 재설정해 줘야 하는 것 같은데 자동으로 설정 안 돼?"
  ② "대화는 되는데 카메라 앨범 라이브 쪽으로 안 돼" / "메뉴판도 안 되"
  ③ "카메라 앨범 라이브 메뉴 AI 인식할 때 진행 과정을 동그랗게 초록색으로 채워 가는 마크를 달아 줄래?"

검사
  ① 키 영구 저장 — 앱 SharedPreferences("jb_ai_prefs") 에 savePref · loadAllPrefs · removePref,
     페이지 1번 블록이 부팅 때 localStorage 가 빈 칸만 기기 값으로 채운다 (jbPrefRestore).
     키를 저장·삭제하는 모든 자리(설정 화면 · 🔗 AI 연결 · AI 선택 · 안내 시각 · 라이선스)가 기기에도 같이 적는다.
  ② 사진 AI — data URL 접두어 제거, 사진은 1024px · 0.82 · base64 40만 자 이하로 축소,
     Gemini 는 사진일 때 '사진을 받는' 모델을 먼저 시도, 이미지 거절·혼잡이면 다음 모델,
     그래도 안 되면 앱에서만 중계 서버로 한 번 폴백, 중계가 502·503 이면 한 번 재시도.
  ③ 초록 동그라미 — #aiResultBox · #menuFullModal · #liveFullModal 세 곳에 같은 링(#16A34A · 라이브 #22C55E),
     기다리는 동안 채워지고 답이 오면 100% 로 채운 뒤 사라지며 오류 때는 바로 숨는다.

  python3 tests/key_persist_photo_v147.py [index.html 경로]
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
try:
    import v290_testlib as _v290tl
    html = _v290tl.inline_modules(html)
except Exception:
    pass

ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')
GRADLE = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')
KT = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                  'translatorvoice', 'MainActivity.kt')
gradle = open(GRADLE, encoding='utf-8').read()
kt = open(KT, encoding='utf-8').read()

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-24s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-24s %s' % (name, detail))


print('v147 검사 —', path)


# =====================================================================
#  index.html 에서 함수·블록을 그대로 떼어 온다
# =====================================================================
def block(start_mark, end_mark):
    i = html.index(start_mark)
    j = html.index(end_mark, i)
    return html[i:j + len(end_mark)]


def _skip_regex(s, k):
    """k 는 여는 '/' 위치. 정규식 끝 위치를 돌려준다 ([...] 문자클래스 안의 따옴표를 건드리지 않게)."""
    k += 1
    in_class = False
    n = len(s)
    while k < n:
        c = s[k]
        if c == '\\':
            k += 2
            continue
        if c == '[':
            in_class = True
        elif c == ']':
            in_class = False
        elif c == '/' and not in_class:
            return k
        elif c == '\n':
            return k
        k += 1
    return k


def grab_fn(name):
    m = re.search(r'^  function ' + re.escape(name) + r'\s*\(', html, re.M)
    if not m:
        raise ValueError('함수를 찾지 못함: ' + name)
    i = m.start()
    k = html.index('{', i)
    depth = 0
    n = len(html)
    while k < n:
        c = html[k]
        if c in '"\'':
            q = c
            k += 1
            while k < n and html[k] != q:
                if html[k] == '\\':
                    k += 1
                k += 1
        elif c == '/' and k + 1 < n and html[k + 1] == '/':
            k = html.index('\n', k)
        elif c == '/' and k + 1 < n and html[k + 1] == '*':
            k = html.index('*/', k) + 1
        elif c == '/':
            prev = html[:k].rstrip()[-1:] if k else ''
            if prev in '=(,:!&|?{;[+' or html[:k].rstrip().endswith('return'):
                k = _skip_regex(html, k)
        elif c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return html[i:k + 1]
        k += 1
    raise ValueError('괄호가 안 맞음: ' + name)


def grab_var(prefix):
    """'  var NAME ...' 한 덩어리(여러 줄로 이어진 값도)를 그대로 떼어 온다."""
    m = re.search(r'^  ' + re.escape(prefix), html, re.M)
    if not m:
        raise ValueError('변수를 찾지 못함: ' + prefix)
    lines = html[m.start():].splitlines()
    out = []
    for ln in lines:
        out.append(ln)
        if ln.rstrip().endswith(';'):
            break
    return '\n'.join(out)


PREFS_BLOCK = block('/* ==== v147 prefs', '/* ==== /v147 prefs ==== */')
AIPREFS_BLOCK = block('/* ==== v147 ai-prefs', '/* ==== /v147 ai-prefs ==== */')
FIT_BLOCK = block('/* ==== v147 photo-fit', '/* ==== /v147 photo-fit ==== */')
RING_BLOCK = block('/* ==== v147 ai-ring', '/* ==== /v147 ai-ring ==== */')
RING_CSS = block('/* ==== v147 green ring css', '/* ==== /v147 green ring css ==== */')
LIVE_JS = block('/* ==== v145 live fullscreen — tests/live_fullscreen_v145.py', '/* ==== /v145 live fullscreen ==== */')
NET_BLOCK = block('/* ==== v152 ai-net', '/* ==== /v152 ai-net ==== */')   # v152: 재시도·네이티브 POST (callAiProvider 가 쓴다)
FAST_BLOCK = block('/* ==== v153 fast-ai', '/* ==== /v153 fast-ai ==== */')   # v153: 사진 크기·답 길이 상수 + aiPlaceWait

AI_FNS = ['resizePhoto', 'aiTravelPhotoPrompt', 'askAi', 'liveFullVideoEl', 'liveFullSetText',
          'liveFullThinking', 'liveFullVisible', 'liveFullOpen', 'liveFullClose',
          'captureAiLiveFrame', 'stopAiLive', 'attachAiPhoto', 'aiPhotoPlace', 'readFileBytes',
          'exifGpsLatLon', 'jpegExifGps', '_exifGpsIfd', 'aiReverseGeocode', 'aiEnsureLocation',
          'aiPlaceLabel', 'callAiProvider', 'aiUsingProxyOf', 'aiUsingProxy', 'aiIsApp',
          'aiErrorText', 'aiFallbackNeeded', 'aiNoteProxyFallback', 'getAiProvider',
          'aiValidProvider', 'aiProviderIds', 'aiNormalizeProvider', 'getAiKey', 'getAiKeyRaw',
          'aiCfReady', 'getAiCfAccount', 'aiHasKey', 'aiLocked', 'aiUsableOf',
          'aiExtractMapTag', 'plainForDisplay']
AI_VARS = ['var AI_PROXY_URL', 'var GEMINI_MODELS', 'var GEMINI_VISION_MODELS', 'var AI_MAP_INSTRUCTION',
           'var aiProxyFallbackNoted', 'var aiPlaceName', 'var aiPlacePending',
           'var aiPhotoB64', 'var aiConnectFromSettings']

AI_SRC = '\n'.join([grab_fn(f) for f in AI_FNS] + [grab_var(v) for v in AI_VARS])

# =====================================================================
#  ① 앱(SharedPreferences) — 소스 확인
# =====================================================================
print('\n[① 앱 SharedPreferences — 키 영구 저장]')
check('kt_prefs_name', 'getSharedPreferences("jb_ai_prefs", Context.MODE_PRIVATE)' in kt,
      'SharedPreferences("jb_ai_prefs")')
for fn, sig in [('savePref', 'fun savePref(key: String?, value: String?)'),
                ('loadAllPrefs', 'fun loadAllPrefs(): String'),
                ('removePref', 'fun removePref(key: String?)')]:
    check('kt_' + fn, sig in kt and '@JavascriptInterface\n        ' in kt, '%s 브리지' % fn)
check('kt_save_writes', 'e.putString(k, value)' in kt and 'e.remove(k)' in kt,
      '빈 값이면 지우고, 값이 있으면 적는다')
check('kt_load_all', 'o.put(k, v)' in kt and 'aiPrefs.all' in kt, '기기에 적어 둔 전부를 JSON 으로')
check('kt_remove', 'aiPrefs.edit().remove(k).apply()' in kt, '한 칸 지우기')
check('kt_version', 'fun version(): Int = 4' in kt, '다리 버전 4')

check('js_pref_keys', 'JB_PREF_KEYS' in PREFS_BLOCK
      and "'gemini_key_v1'" in PREFS_BLOCK and "'ai_key_gemini'" in PREFS_BLOCK
      and "'ai_key_cloudflare'" in PREFS_BLOCK and "'ai_cf_account_v1'" in PREFS_BLOCK
      and "'ai_provider_v1'" in PREFS_BLOCK and "'ai_onboard_shown_at'" in PREFS_BLOCK,
      '키·Provider·Account·안내 시각을 되살릴 목록에')
check('js_restore_only_empty', 'if(!localStorage.getItem(k)){ localStorage.setItem(k, v); filled++; }' in PREFS_BLOCK,
      'localStorage 가 빈 칸만 채운다 (지금 값은 덮어쓰지 않는다)')
check('js_restore_at_boot', 'try{ if(jbPrefsReady) jbPrefRestore(); }catch(e){}   // AI 코드가 키를 읽기 전에 되살린다'
      in PREFS_BLOCK, '1번 블록(부팅)에서 되살린다')
check('js_native_exposed', 'Native.savePref = jbPrefSave;' in PREFS_BLOCK
      and 'Native.removePref = jbPrefRemove;' in PREFS_BLOCK
      and 'Native.restorePrefs = jbPrefRestore;' in PREFS_BLOCK, '페이지가 부를 수 있게 노출')

check('mirror_def', 'function aiPrefNative(k, v)' in AIPREFS_BLOCK
      and 'AND.savePref(key, val)' in AIPREFS_BLOCK
      and 'AND.removePref(key)' in AIPREFS_BLOCK, 'aiPrefNative — 기기 쪽에 같이 적기')
check('mirror_key_save', html.count("aiPrefNative('ai_key_' + p, k);") >= 1
      and "if(p === 'gemini') aiPrefNative('gemini_key_v1', k);" in html,
      '⚙️ 설정에서 키를 저장하면 기기에도')
check('mirror_key_clear', html.count("aiPrefNativeRemove('ai_key_' + p);") >= 1,
      '키를 지우면 기기에서도 지운다')
check('mirror_connect', "aiPrefNative('gemini_key_v1', k);" in html
      and "aiPrefNativeRemove('gemini_key_v1');" in html, '🔗 무료 AI 연결에서도 같이')
check('mirror_provider', "aiPrefNative('ai_provider_v1', this.value);" in html, 'AI 선택도 같이')
check('mirror_onboard', "aiPrefNative(AI_ONBOARD_AT, String(Date.now()));" in html, '안내 시각도 같이')
check('mirror_license', "aiPrefNative('ai_cf_license_v1', '1');" in html, 'Cloudflare 라이선스 표시도 같이')
check('mirror_clean', "aiPrefNative('ai_clean_ai_v1', aiCleanPref ? '1' : '0');" in html,
      '말 보정 토글도 같이')

HARNESS_PREFS = r'''
/* 가짜 저장소 + 가짜 앱 다리 */
var __store = {}, __dev = {
  'gemini_key_v1': 'AIzaFROMDEVICE', 'ai_provider_v1': 'cloudflare',
  'ai_onboard_shown_at': '111', 'ai_unknown_key': 'zzz'
};
var localStorage = {
  getItem: function(k){ return Object.prototype.hasOwnProperty.call(__store, k) ? __store[k] : null; },
  setItem: function(k, v){ __store[k] = String(v); },
  removeItem: function(k){ delete __store[k]; }
};
var __saved = [], __removed = [];
var B = {
  savePref: function(k, v){ __saved.push([k, v]); if(v) __dev[k] = String(v); else delete __dev[k]; },
  removePref: function(k){ __removed.push(k); delete __dev[k]; },
  loadAllPrefs: function(){ return JSON.stringify(__dev); }
};
var Native = {};
var r = {};
function t(k, v){ r[k] = v; }
'''
TESTS_PREFS = r'''
/* 부팅(블록이 평가될 때)에 이미 한 번 되살아 있다 — 빈 칸만 채워졌는지 본다 */
t('gemini', localStorage.getItem('gemini_key_v1'));
t('provider', localStorage.getItem('ai_provider_v1'));
t('onboard', localStorage.getItem('ai_onboard_shown_at'));
t('unknown_key', localStorage.getItem('ai_unknown_key'));       /* 목록에 없는 값은 안 채운다 */
t('ready', Native.prefsReady === true);
t('api', typeof Native.savePref === 'function' && typeof Native.removePref === 'function'
         && typeof Native.restorePrefs === 'function');

/* 이미 값이 있는 칸은 덮어쓰지 않고, 빈 칸만 채운다 */
localStorage.setItem('gemini_key_v1', 'MINE_NOW');
localStorage.removeItem('ai_provider_v1');
var filled = jbPrefRestore();
t('filled', filled);
t('kept', localStorage.getItem('gemini_key_v1'));
t('refilled', localStorage.getItem('ai_provider_v1'));

/* 저장·삭제는 기기에도 간다 */
jbPrefSave('gemini_key_v1', 'NEWKEY');
t('saved', JSON.stringify(__saved));
t('dev_after_save', __dev['gemini_key_v1']);
jbPrefRemove('gemini_key_v1');
t('removed', JSON.stringify(__removed));
t('dev_after_remove', __dev['gemini_key_v1'] === undefined ? 'gone' : __dev['gemini_key_v1']);
t('empty_key_ignored', jbPrefSave('', 'x') === false);
'''
ctx = quickjs.Context()
ctx.eval(HARNESS_PREFS)
ctx.eval(PREFS_BLOCK)
ctx.eval(TESTS_PREFS)
res = json.loads(ctx.eval('JSON.stringify(r)'))

check('run_restore_key', res['gemini'] == 'AIzaFROMDEVICE', '부팅 때 Gemini 키 복원 (%s)' % res['gemini'])
check('run_restore_provider', res['provider'] == 'cloudflare', 'Provider 복원 (%s)' % res['provider'])
check('run_restore_onboard', res['onboard'] == '111', '안내 시각 복원')
check('run_restore_unknown', res['unknown_key'] is None, '목록에 없는 값은 채우지 않는다')
check('run_prefs_ready', res['ready'] is True, '앱 다리가 준비됨')
check('run_prefs_api', res['api'] is True, 'savePref · removePref · restorePrefs 노출')
check('run_no_overwrite', res['filled'] == 1 and res['kept'] == 'MINE_NOW',
      '이미 있는 키는 그대로, 빈 칸 %s개만 채움' % res['filled'])
check('run_refill', res['refilled'] == 'cloudflare', '비운 칸은 기기 값으로 다시 채운다')
check('run_save', res['saved'] == '[["gemini_key_v1","NEWKEY"]]', '저장하면 기기에도 적힌다 %s' % res['saved'])
check('run_save_value', res['dev_after_save'] == 'NEWKEY', '기기 값 확인')
check('run_remove', res['removed'] == '["gemini_key_v1"]' and res['dev_after_remove'] == 'gone',
      '지우면 기기에서도 사라진다')
check('run_empty_key', res['empty_key_ignored'] is True, '빈 키는 무시')

# =====================================================================
#  ② 사진·라이브 AI — 실행
# =====================================================================
print('\n[② 사진·라이브 AI 연결]')
check('src_vision_models', "var GEMINI_VISION_MODELS = ['gemini-3.8-flash'," in html,
      '사진은 사진을 받는 모델을 먼저 (gemini-3.8-flash)')
check('src_models_pick', 'var models = hasImg ? GEMINI_VISION_MODELS : GEMINI_MODELS;' in html,
      '사진/글에 따라 모델 순서를 고른다')
check('src_image_trouble', 'function isImageTrouble(err){' in html
      and 'if(!hasImg || !err) return false;' in html, '사진일 때만 도는 이미지 오류 판정')
check('src_next_model', 'var next = isModelGone(err) || isImageTrouble(err) || aiBusyStatus(err.status, err.apiMessage);' in html,
      '모델 없음·이미지 거절·혼잡이면 다음 모델')
check('src_photo_fallback', 'if(hasImg) fallback = true;          // 사진 요청은 어떤 사유든 한 번은 중계로 (앱에서만)' in html,
      '사진이 실패하면 앱에서 중계로 한 번 폴백')
check('src_proxy_retry', 'if(n < 1 && aiBusyStatus(pe.status, pe.apiMessage)) return proxyReq(n + 1);' in html,
      '중계 502·503 이면 한 번 재시도')
check('src_strip_data_url', "img = img.replace(/^data:[^,]*,/, '').replace(/\\s+/g, '');" in html,
      'data URL 접두어를 떼고 보낸다')
check('src_photo_fast', 'resizePhoto(file, 0, aiPhotoResizeOpts(menuShot))' in html,
      '앨범·카메라 사진은 560px · 0.65 (메뉴판·영수증만 800px · 0.72) — v153')
check('src_live_fit', 'aiPhotoB64 = aiB64Of(aiJpegFit(c, AI_FAST_PHOTO_MAX_CHARS, AI_FAST_PHOTO_Q)) || \'\';' in html,
      '라이브 프레임도 560px · 0.65 로 줄인다 — v153')
check('src_fit_steps', 'var scales = [0.78, 0.62, 0.5, 0.42, 0.34];' in FIT_BLOCK,
      '넘치면 단계별로 더 작게 다시 그린다')
check('fit_max_chars', 'var AI_PHOTO_MAX_CHARS = 400000;' in FIT_BLOCK, 'base64 40만 자 상한')

HARNESS_AI = r'''
/* ==== v164 시험 도우미 — 화면 언어 사전(V160_T)은 이 시험에 넣지 않는다 (한국어 기본값 폴백) ==== */
function v164T(k, d){ try{ if(typeof v160T === 'function') return v160T(k, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164F(k, v, d){ try{ if(typeof v160F === 'function') return v160F(k, v, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164Online(){ return true; }
function v164OfflineText(){ return v164T('netOffline', '인터넷 연결을 확인해 주세요'); }
function v164OfflineToast(){ return v164OfflineText(); }
/* ---------- 가짜 DOM ---------- */
var __els = {}, __made = 0, __drawn = 0;
function mk(id){
  var e = {
    id: id, hidden: false, textContent: '', value: '', className: '', style: {}, attrs: {}, dataset: {},
    clicks: {}, scrollTop: 0, videoWidth: 0, videoHeight: 0, srcObject: null, src: '',
    classList: { _s: {},
      add: function(c){ this._s[c] = 1; }, remove: function(c){ delete this._s[c]; },
      contains: function(c){ return !!this._s[c]; } },
    setAttribute: function(k, v){ this.attrs[k] = String(v); },
    getAttribute: function(k){ return Object.prototype.hasOwnProperty.call(this.attrs, k) ? this.attrs[k] : null; },
    addEventListener: function(t, fn){ (this.clicks[t] = this.clicks[t] || []).push(fn); },
    fire: function(t){ var l = this.clicks[t] || []; for(var i = 0; i < l.length; i++){ l[i].call(this, { target: this }); } },
    click: function(){ this.fire('click'); },
    play: function(){ return { catch: function(){} }; },
    focus: function(){}, scrollIntoView: function(){}
  };
  __els[id] = e;
  return e;
}
var __canvasResponses = [];        /* toDataURL 이 돌려줄 값 (없으면 기본) */
var document = {
  body: mk('__body'),
  getElementById: function(id){ return __els[id] || null; },
  createElement: function(tag){
    __made++;
    var e = mk('__c' + __made);
    e.tag = tag;
    if(tag === 'canvas'){
      e.width = 0; e.height = 0;
      e.getContext = function(){ return { drawImage: function(){ __drawn++; }, translate: function(){}, rotate: function(){} }; };
      e.toDataURL = function(){
        if(__canvasResponses.length) return __canvasResponses.shift();
        return 'data:image/jpeg;base64,FRAME';
      };
    }
    return e;
  }
};
function $(id){ return document.getElementById(id); }

/* ---------- 동기 Promise (quickjs 는 마이크로태스크를 안 돌린다) ---------- */
var Promise = (function(){
  function P(exec){
    this.st = { ok: true, v: undefined, done: false };
    if(exec){
      var self = this;
      try{ exec(function(v){ self._set(true, v); }, function(e){ self._set(false, e); }); }
      catch(e){ this._set(false, e); }
    }
  }
  P.prototype._set = function(ok, v){
    if(this.st.done) return;
    this.st.done = true; this.st.ok = ok; this.st.v = v;
  };
  P.prototype.then = function(onOk, onErr){
    var s = this.st;
    if(!s.done) return this;
    if(s.ok){
      if(typeof onOk !== 'function') return this;
      try{ return P.resolve(onOk(s.v)); }catch(e){ return P.reject(e); }
    }
    if(typeof onErr !== 'function') return this;
    try{ return P.resolve(onErr(s.v)); }catch(e){ return P.reject(e); }
  };
  P.prototype.catch = function(onErr){ return this.then(null, onErr); };
  P.resolve = function(v){ if(v instanceof P) return v; return new P(function(ok){ ok(v); }); };
  P.reject = function(e){ return new P(function(ok, fail){ fail(e); }); };
  return P;
})();

/* ---------- 타이머 (손으로 돌린다) ---------- */
var __timers = {}, __tid = 0, __timeouts = [];
function setInterval(fn, ms){ __tid++; __timers[__tid] = fn; return __tid; }
function clearInterval(id){ delete __timers[id]; }
function setTimeout(fn, ms){ __timeouts.push(fn); return __timeouts.length; }
function __tick(n){ for(var i = 0; i < (n || 1); i++){ for(var k in __timers){ __timers[k](); } } }
function __flush(){ var l = __timeouts.slice(); __timeouts = []; for(var i = 0; i < l.length; i++) l[i](); }

/* ---------- 가짜 저장소·앱 ---------- */
var __store = {
  'ai_key_gemini': 'AIzaTESTKEY123', 'gemini_key_v1': 'AIzaTESTKEY123', 'ai_provider_v1': 'gemini'
};
var localStorage = {
  getItem: function(k){ return Object.prototype.hasOwnProperty.call(__store, k) ? __store[k] : null; },
  setItem: function(k, v){ __store[k] = String(v); },
  removeItem: function(k){ delete __store[k]; }
};
var __savedPrefs = [];
var AND = null;                      /* 앱(Pro) 인 척 하려면 테스트에서 켠다 */
var __appMode = true;
function isProMode(){ return __appMode; }

/* ---------- 화면 요소 ---------- */
var IDS = ['aiRing', 'aiRingFg', 'aiRingTx', 'liveFullRing', 'liveFullRingFg', 'liveFullRingTx',
  'menuFullRing', 'menuFullRingFg', 'menuFullRingTx', 'aiAns', 'aiResultBox', 'aiThumb',
  'aiModal', 'aiLangSel', 'liveFullModal', 'liveFullVideo', 'liveFullText', 'liveFullHint',
  'liveFullScroll', 'aiLiveVideo', 'aiLiveBox', 'aiMapRow', 'aiMapBtn', 'aiCfLicenseBtn',
  'aiMenuList'];
for(var mi = 0; mi < IDS.length; mi++) mk(IDS[mi]);
__els['liveFullModal'].hidden = true;
__els['liveFullText'].hidden = true;
__els['aiResultBox'].hidden = true;
__els['aiRing'].hidden = true;
__els['menuFullRing'].hidden = true;
__els['liveFullRing'].hidden = true;
__els['liveFullVideo'].videoWidth = 1280;
__els['liveFullVideo'].videoHeight = 960;

/* ---------- 바깥 변수·함수 흉내 ---------- */
var uiLang = 'ko';
var AI_PACKS = { ko: { thinking: '🤖 AI가 생각하고 있어요…' }, en: { thinking: 'Thinking…' } };
var input = { value: '' }, out = { classList: { contains: function(){ return true; } }, textContent: '' };
var aiAns = __els['aiAns'], speaking = false;
var toasts = [], spoke = [];
function toast(m){ toasts.push(String(m)); return String(m); }
function speakText(t, c){ spoke.push(String(t) + '|' + String(c)); }
function stopSpeak(){ speaking = false; }
function aiShowSettings(){ toasts.push('settings'); }
function aiConnectOpen(){ toasts.push('connect'); }
function langDisplayName(c, loc){ return 'Korean'; }
function tripTrackPos(){}
var __mapQ = [];
function paintAiMapBtn(q){ __mapQ.push(String(q || '')); }
var aiThumb = __els['aiThumb'], aiLiveStream = null;
var aiProviderSel = null, aiKeyInput = null, v136MenuPending = false, v136MenuRun = null;

/* ---------- 가짜 사진 파일 ---------- */
function makeFile(name){
  return {
    name: name || 'photo.jpg', type: 'image/jpeg', size: 200000,
    slice: function(){ return { fake: 1 }; }
  };
}
var FileReader = function(){
  var self = this;
  this.onload = null; this.onerror = null;
  this.readAsArrayBuffer = function(){ if(self.onload) self.onload(); };
};
var URL = { createObjectURL: function(){ return 'blob:fake'; }, revokeObjectURL: function(){} };
var __imgSize = [2000, 1500];
var Image = function(){
  var self = this;
  this.naturalWidth = 0; this.naturalHeight = 0;
  Object.defineProperty(this, 'src', {
    set: function(v){
      self.naturalWidth = __imgSize[0]; self.naturalHeight = __imgSize[1];
      if(self.onload) self.onload();
    },
    get: function(){ return 'blob:fake'; }
  });
};
var navigator = {};                 /* geolocation 없음 → 위치는 조용히 빈 값 */

/* ---------- 가짜 fetch (요청 본문을 그대로 모은다) ---------- */
var __calls = [], __plan = [];
function jsonRes(status, body){
  return { ok: status >= 200 && status < 300, status: status, text: function(){ return Promise.resolve(typeof body === 'string' ? body : JSON.stringify(body)); } };
}
function fetch(url, opt){
  var body = null;
  try{ body = opt && opt.body ? JSON.parse(opt.body) : null; }catch(e){ body = opt && opt.body; }
  __calls.push({ url: url, body: body, headers: (opt && opt.headers) || {} });
  var next = __plan.length ? __plan.shift() : { status: 200, body: { text: 'OK' } };
  if(next.throw) return Promise.reject(new Error(next.throw));
  return Promise.resolve(jsonRes(next.status, next.body));
}
function plan(){ __plan = Array.prototype.slice.call(arguments); }
function lastCall(){ return __calls[__calls.length - 1]; }

var r = {};
function t(k, v){ r[k] = v; }
function resetCalls(){ __calls = []; __plan = []; }
'''

TESTS_AI = r'''
/* ============ ① 앨범·카메라 사진 = 사진이 실제로 실려 나간다 ============ */
resetCalls();
plan({ status: 200, body: { candidates: [{ content: { parts: [{ text: '태국 똠얌꿍 가게예요 [MAP: 방콕 똠얌꿍]' }] } }] } });
attachAiPhoto(makeFile());
t('photo_b64_len', aiPhotoB64.length > 0);
t('photo_b64_raw', aiPhotoB64.indexOf('data:') !== 0);
t('photo_calls', __calls.length);
t('photo_url', __calls.length ? __calls[0].url : '');
t('photo_body_parts', __calls.length && __calls[0].body.contents[0].parts.length);
t('photo_inline', __calls.length && __calls[0].body.contents[0].parts[1]
   ? __calls[0].body.contents[0].parts[1].inlineData.mimeType + ':' + __calls[0].body.contents[0].parts[1].inlineData.data
   : '');
t('photo_prompt', __calls.length ? __calls[0].body.contents[0].parts[0].text.slice(0, 40) : '');
t('photo_ans', __els['aiAns'].textContent);
t('photo_ring_after', __els['aiRingTx'].textContent);
__flush();
t('photo_ring_off', __els['aiRing'].hidden);

/* 진행 동그라미 — 답을 기다리는 동안 채워진다 */
resetCalls();
plan({ status: 200, body: { text: '설명입니다' } });
__els['aiRing'].hidden = true;
__els['aiRingTx'].textContent = '';
__els['aiRingTx'].setAttribute('data-cap', '📷 사진을 읽고 있어요');
/* callAiProvider 를 잠깐 붙잡아 두는 대신: 보내기 직전 상태를 묻는다 */
var __savedProvider = callAiProvider;
callAiProvider = function(prompt, img, opts){
  t('ring_shown', __els['aiRing'].hidden === false);
  t('ring_text0', __els['aiRingTx'].textContent);
  __tick(3);
  t('ring_fg', __els['aiRingFg'].getAttribute('style') || '');
  t('ring_text3', __els['aiRingTx'].textContent);
  return __savedProvider(prompt, img, opts);
};
attachAiPhoto(makeFile());
callAiProvider = __savedProvider;
t('ring_after_done', __els['aiRingTx'].textContent);
__flush();                                  /* 260ms 뒤 숨김 */
t('ring_hidden', __els['aiRing'].hidden);

/* 사진이 실패하면 동그라미는 바로 숨는다 */
resetCalls();
plan({ status: 400, body: { error: { message: 'bad image' } } },
     { status: 400, body: { error: { message: 'bad image' } } },
     { status: 400, body: { error: { message: 'bad image' } } },
     { status: 400, body: { error: { message: 'no image support' } } },
     { status: 400, body: { error: { message: 'no image support' } } });
attachAiPhoto(makeFile());
t('ring_hide_on_error', __els['aiRing'].hidden);
t('err_text', __els['aiAns'].textContent);

/* ============ ② 라이브 = 지금 프레임도 크기 제한을 지난다 ============ */
resetCalls(); __made = 0; __drawn = 0;
var longUrl = 'data:image/jpeg;base64,' + new Array(500001).join('A');
__canvasResponses = [longUrl, 'data:image/jpeg;base64,SMALL'];
var ok = captureAiLiveFrame();
t('live_ok', ok);
t('live_b64', aiPhotoB64);
t('live_canvases', __made);

/* ============ ③ 모델 순서 — 사진은 사진을 받는 모델부터 ============ */
resetCalls();
plan({ status: 200, body: { candidates: [{ content: { parts: [{ text: '사진 답' }] } }] } });
var ans1 = '';
callAiProvider('설명해 줘', 'AAAA').then(function(v){ ans1 = v; });
t('img_model', __calls[0].url.indexOf('gemini-3.8-flash') >= 0);
t('img_ans', ans1);

resetCalls();
plan({ status: 200, body: { candidates: [{ content: { parts: [{ text: '글 답' }] } }] } });
var ans2 = '';
callAiProvider('질문', '').then(function(v){ ans2 = v; });
t('txt_model', __calls[0].url.indexOf('gemini-3.5-flash-lite') >= 0);
t('txt_ans', ans2);

/* ============ ④ 이미지를 거절하면 다음 모델 → 그래도 안 되면 중계 ============ */
resetCalls();
plan({ status: 400, body: { error: { message: 'Model does not support image input' } } },
     { status: 400, body: { error: { message: 'Model does not support image input' } } },
     { status: 200, body: { candidates: [{ content: { parts: [{ text: '두 번째 모델 답' }] } }] } });
var ans3 = '';
callAiProvider('사진', 'BBBB').then(function(v){ ans3 = v; });
t('img_try2', __calls.length === 3);
t('img_try2_ans', ans3);

resetCalls();
plan({ status: 400, body: { error: { message: 'Unable to process input image' } } },
     { status: 400, body: { error: { message: 'Unable to process input image' } } },
     { status: 400, body: { error: { message: 'Unable to process input image' } } },
     { status: 200, body: { text: '중계 답' } });
var ans4 = '';
callAiProvider('사진', 'CCCC').then(function(v){ ans4 = v; });
t('img_proxy_calls', __calls.length);
t('img_proxy_url', __calls.length ? __calls[__calls.length - 1].url : '');
t('img_proxy_body', __calls.length ? (__calls[__calls.length - 1].body.imageBase64 || '') : '');
t('img_proxy_ans', ans4);

/* ============ ⑤ 중계가 502(붐빔)면 한 번 다시 ============ */
__store = {};
AND = { savePref: function(){}, removePref: function(){}, ok: true };
resetCalls();
plan({ status: 502, body: { error: { code: 503, message: 'This model is currently experiencing high demand.' } } },
     { status: 200, body: { text: '재시도 답' } });
var ans5 = '';
callAiProvider('안녕', '').then(function(v){ ans5 = v; });
t('proxy_retry_calls', __calls.length);
t('proxy_retry_ans', ans5);
t('proxy_retry_img', __calls.length === 2 ? typeof __calls[0].body.imageBase64 : 'x');

/* ============ ⑥ 키가 없으면(웹) 중계를 쓰지 않는다 ============ */
__store = {};
AND = null; __appMode = false;
resetCalls();
var err6 = '';
callAiProvider('안녕', '').catch(function(e){ err6 = e && e.message; });
t('web_no_key', err6);
t('web_no_calls', __calls.length);
'''

ctx2 = quickjs.Context()
ctx2.eval(HARNESS_AI)
ctx2.eval(FIT_BLOCK)
ctx2.eval(RING_BLOCK)
ctx2.eval(AIPREFS_BLOCK)
ctx2.eval(NET_BLOCK)
ctx2.eval(FAST_BLOCK)
ctx2.eval(AI_SRC)
ctx2.eval(TESTS_AI)
res2 = json.loads(ctx2.eval('JSON.stringify(r)'))

check('run_photo_b64', res2['photo_b64_len'] is True and res2['photo_b64_raw'] is True,
      '사진이 base64 로 붙는다 (data URL 접두어 없이)')
check('run_photo_call', res2['photo_calls'] == 1, 'AI 요청 %s번' % res2['photo_calls'])
check('run_photo_model', 'gemini-3.8-flash' in (res2['photo_url'] or ''), '사진은 사진 모델로 (%s)' % (res2['photo_url'] or '')[-60:])
check('run_photo_parts', res2['photo_body_parts'] == 2, 'parts = 글 + 사진 (%s)' % res2['photo_body_parts'])
check('run_photo_inline', str(res2['photo_inline']).startswith('image/jpeg:') and len(str(res2['photo_inline'])) > 12,
      'inlineData(image/jpeg) 로 실린다')
check('run_photo_prompt', 'You are a friendly' in (res2['photo_prompt'] or ''), '여행 가이드 프롬프트 (%s)' % res2['photo_prompt'])
check('run_photo_ans', '똠얌꿍' in (res2['photo_ans'] or '') and 'MAP' not in (res2['photo_ans'] or ''),
      '설명이 화면에 온다 (%s)' % res2['photo_ans'])
check('run_photo_ring_100', '100%' in (res2['photo_ring_after'] or ''), '답이 오면 100%%')
check('run_photo_ring_off', res2['photo_ring_off'] is True, '그 뒤 동그라미는 사라진다')

check('run_ring_shown', res2['ring_shown'] is True, '사진 요청을 보내기 전에 동그라미가 보인다')
check('run_ring_text0', '0%' in (res2['ring_text0'] or ''), '처음엔 0%% (%s)' % res2['ring_text0'])
check('run_ring_fill', 'stroke-dashoffset:' in (res2['ring_fg'] or '')
      and 'stroke-dashoffset:113.1' not in (res2['ring_fg'] or ''), '채워진다 (%s)' % res2['ring_fg'])
check('run_ring_text3', '%' in (res2['ring_text3'] or '') and '0%' != (res2['ring_text3'] or ''),
      '퍼센트가 올라간다 (%s)' % res2['ring_text3'])
check('run_ring_100', '100%' in (res2['ring_after_done'] or ''), '답이 오면 100%% (%s)' % res2['ring_after_done'])
check('run_ring_hide', res2['ring_hidden'] is True, '잠시 뒤 숨는다')
check('run_ring_err_hide', res2['ring_hide_on_error'] is True, '오류면 바로 숨는다')
check('run_err_text', '연결에 실패했어요' in (res2['err_text'] or ''), '오류 문구 (%s)' % res2['err_text'])

check('run_live_ok', res2['live_ok'] is True, '라이브 프레임 캡처')
check('run_live_b64', res2['live_b64'] == 'SMALL', '큰 프레임은 더 작게 다시 그린다 (%s)' % res2['live_b64'])
check('run_live_canvases', res2['live_canvases'] >= 2, '다시 그린 canvas %s개' % res2['live_canvases'])

check('run_img_model', res2['img_model'] is True, '사진은 gemini-3.8-flash 부터')
check('run_img_ans', res2['img_ans'] == '사진 답', '사진 답 %s' % res2['img_ans'])
check('run_txt_model', res2['txt_model'] is True, '글은 gemini-3.5-flash-lite 부터 (예전 그대로)')
check('run_txt_ans', res2['txt_ans'] == '글 답', '글 답 %s' % res2['txt_ans'])

check('run_img_try2', res2['img_try2'] is True, '이미지 거절 → 다음 모델 (요청 %s번)' % res2['img_try2'])
check('run_img_try2_ans', res2['img_try2_ans'] == '두 번째 모델 답', '두 번째 모델 답 %s' % res2['img_try2_ans'])
check('run_img_proxy_calls', res2['img_proxy_calls'] == 4, '모델 3개 실패 → 중계 1번 (%s번)' % res2['img_proxy_calls'])
check('run_img_proxy_url', 'workers.dev' in (res2['img_proxy_url'] or ''), '중계 서버로 (%s)' % res2['img_proxy_url'])
check('run_img_proxy_body', res2['img_proxy_body'] == 'CCCC', '중계에도 사진이 실린다 (%s)' % res2['img_proxy_body'])
check('run_img_proxy_ans', res2['img_proxy_ans'] == '중계 답', '중계 답 %s' % res2['img_proxy_ans'])

check('run_proxy_retry', res2['proxy_retry_calls'] == 2, '502 면 한 번 더 (요청 %s번)' % res2['proxy_retry_calls'])
check('run_proxy_retry_ans', res2['proxy_retry_ans'] == '재시도 답', '재시도 답 %s' % res2['proxy_retry_ans'])
check('run_proxy_retry_body', res2['proxy_retry_img'] == 'string', '본문에 imageBase64 칸이 있다')
check('run_web_no_key', res2['web_no_key'] == 'no_key', '웹·키 없음 = no_key (%s)' % res2['web_no_key'])
check('run_web_no_calls', res2['web_no_calls'] == 0, '중계를 부르지 않는다')

# =====================================================================
#  ③ 초록 진행 동그라미 — 모양·자리
# =====================================================================
print('\n[③ 초록 진행 동그라미]')
check('css_ring_flex', '.aiRing{display:flex;align-items:center' in RING_CSS, '동그라미 + 퍼센트 한 줄')
check('css_ring_green', 'stroke:#16A34A' in RING_CSS, '초록 #16A34A')
check('css_ring_live_green', '.aiRing.rgLive .rgFg{stroke:#22C55E}' in RING_CSS, '라이브는 밝은 초록 #22C55E')
check('css_ring_track', 'stroke:rgba(22,163,74,.20)' in RING_CSS, '바탕 고리')
check('css_ring_dash', 'stroke-dasharray:113.1;stroke-dashoffset:113.1' in RING_CSS, '처음엔 비어 있다')
check('css_ring_transition', 'transition:stroke-dashoffset .16s linear' in RING_CSS, '스르륵 채워진다')
check('css_ring_rotate', '.aiRing svg{width:40px;height:40px' in RING_CSS and 'rotate(-90deg)' in RING_CSS,
      '12시 방향부터 채워진다')

AI_MODAL_MK = html[html.index('<div class="promodal" id="aiModal" hidden>'):]
check('mk_ai_ring', 'id="aiRing"' in AI_MODAL_MK[:12000] and 'id="aiRingFg"' in AI_MODAL_MK[:12000]
      and 'id="aiRingTx"' in AI_MODAL_MK[:12000], '#aiResultBox 안 (사진 설명 · v180 여행비서 격자 뒤)')
check('mk_ai_ring_inside', AI_MODAL_MK.index('id="aiResultBox"') < AI_MODAL_MK.index('id="aiRing"'),
      '#aiResultBox 안쪽에 있다')
MENU_MK = block('<div id="menuFullModal" hidden>', '<!-- ==== /v142 🍽️ 메뉴 번역판 전체화면 ==== -->')
check('mk_menu_ring', 'id="menuFullRing"' in MENU_MK and 'id="menuFullRingTx"' in MENU_MK,
      '#menuFullModal 안 (메뉴판 읽기)')
LIVE_MK = block('<div id="liveFullModal" hidden>', '<!-- ==== /v145 🎥 라이브 전체화면 ==== -->')
check('mk_live_ring', 'id="liveFullRing"' in LIVE_MK and 'class="aiRing rgLive"' in LIVE_MK,
      '#liveFullModal 안 (라이브 설명 대기)')
check('mk_caption', 'data-cap="📷 사진을 읽고 있어요"' in AI_MODAL_MK
      or '📷 사진을 읽고 있어요' in AI_MODAL_MK, '무엇을 읽는 중인지 함께 보여 준다')

check('hook_ask_photo', "if(typeof photoFullVisible === 'function' && photoFullVisible()) photoFullThinking();" in html
      and "else aiRingShow('aiRing');" in html, 'askAi — 사진일 때 시작 (v152: 전체화면이면 그 위에서)')
check('hook_ask_done', "aiRingDone('aiRing');" in html, 'askAi — 답이 오면 100%')
check('hook_ask_hide', "aiRingHide('aiRing');" in html, 'askAi — 실패하면 숨김')
check('hook_menu_show', "aiRingShow('menuFullRing');" in html, 'menuRun — 메뉴판 읽기 시작')
check('hook_menu_done', "aiRingDone('menuFullRing');" in html, 'menuRun — 다 읽으면 100%')
check('hook_menu_hide', "aiRingHide('menuFullRing');" in html, 'menuRun — 실패하면 숨김')
check('hook_live_show', "aiRingShow('liveFullRing');" in html, 'liveFullThinking — 라이브 대기')
check('hook_live_hide', html.count("aiRingHide('liveFullRing');") >= 2,
      'liveFullSetText · liveFullClose 에서 숨김')
check('ring_len_match', 'var AI_RING_LEN = 113.1;' in RING_BLOCK, '둘레 113.1 (반지름 18)')

# =====================================================================
#  ④ 버전 · 파일 동일 · 문법
# =====================================================================
print('\n[④ 버전·문법]')
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 147')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.4.7')
check('ver_footer', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.5.0')

blocks = re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', html, re.S)
bad = []
for i, b in enumerate(blocks):
    try:
        esprima.parseScript(b)
    except Exception as ex:                       # noqa: BLE001
        bad.append('block%d: %s' % (i, ex))
check('esprima', not bad, ('%d 블록 문법 통과' % len(blocks)) if not bad else '; '.join(bad))

sha_root = hashlib.sha256(open(path, 'rb').read()).hexdigest()
sha_asset = hashlib.sha256(open(ASSETS, 'rb').read()).hexdigest()
check('assets_same', sha_root == sha_asset, '%s / %s' % (sha_root[:16], sha_asset[:16]))

print()
print('index.html sha256 :', sha_root)
if fails:
    print('실패 %d / %d' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
