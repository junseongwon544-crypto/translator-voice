# -*- coding: utf-8 -*-
"""v152 검사 — 🧳 여행 비서 개편 · 투명 사진 전체화면 · Failed to fetch 해결 · 지출 장부 · ✈️ 스플래시 · 새 아이콘

준 요청(2026-12-16)
  ① "여행 비서 첫 화면에 메뉴판·영수증은 반반 가로 바, 카메라·앨범·라이브는 큰 정사각 박스로 키워 줘"
  ② "카메라·앨범에서 사진 고르면 사진이 화면 전체에 깔리고, 맨 위 반반 투명 다시 찍기 | 되돌아가기,
     설명은 사진 위에 바탕 없이 흰 글씨, 맨 아래 다시 듣기·멈추기·추가 질문"
  ③ "사진·앨범·라이브·메뉴가 자꾸 Failed to fetch 로 실패해" → 네이티브 POST(postJson) + 재시도 + 800px 사진
  ④ "메뉴 계산 저장, 영수증 찍으면 지출이 합산되는 장부"
  ⑤ "앱 켜면 비행기가 1.2초 날아오는 스플래시"
  ⑥ "투박한 이모지 아이콘 대신 세련된 플랫 꿀벌 아이콘"
  + v151 실기기 뒤 추가: "대기시간 0.7초로 바꿔 줘 · 듣는 중 한국어가 두근두근, 다음 차례는 듣는 중 영어가"
  + 그 뒤 결정: "대기시간 지정 기능 없애고 다 0.7초로 통일"

  python3 tests/travel_suite_v152.py [index.html 경로]
"""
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
gradle = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
KT = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
kt = open(os.path.join(KT, 'MainActivity.kt'), encoding='utf-8').read()
kt_ws = open(os.path.join(KT, 'WhisperSpeech.kt'), encoding='utf-8').read()
MAN = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml')
manifest = open(MAN, encoding='utf-8').read()
RES = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'res')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-28s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-28s %s' % (name, detail))


def block(a, b, start=0):
    i = html.find(a, start)
    if i < 0:
        return ''
    j = html.find(b, i)
    if j < 0:
        return ''
    return html[i:j + len(b)]


def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        return ''
    k = src.find('{', i)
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


CSS = block('/* ==== v152 travel v2 css', '/* ==== /v152 travel v2 css ==== */')
NET = block('/* ==== v152 ai-net', '/* ==== /v152 ai-net ==== */')
PHOTO = block('/* ==== v152 photo fullscreen', '/* ==== /v152 photo fullscreen ==== */')
LEDGER = block('/* ==== v152 trip ledger', '/* ==== /v152 trip ledger ==== */')
SPLASH = block('/* ==== v152 splash', '/* ==== /v152 splash ==== */')
CUT = block('/* ==== v152 fast cut', '/* ==== /v152 fast cut ==== */')
BRIDGE = block('/* ==== v152 native http post', '/* ==== /v152 native http post ==== */')
AI_MODAL_MK = block('<div class="promodal" id="aiModal" hidden>', '<!-- ==== v136 📋 주문표 카드')

print('travel suite v152 검사 —', path)

# ======================================================================
# ① 🧳 여행 비서 첫 화면 — 반반 가로 바 + 큰 정사각 3버튼
# ======================================================================
print('\n[① 여행 비서 첫 화면]')
check('css_tripbar', '#aiTripBtns{display:flex;gap:8px' in CSS, '메뉴판·영수증 가로 바')
check('css_tripbar_half', '#aiTripBtns button{flex:1 1 0;min-width:0;min-height:52px' in CSS, '반반 나누기')
check('mk_tripbar', 'id="aiTripBtns"' in AI_MODAL_MK, '#aiTripBtns 안에 두 버튼')
check('mk_menu_btn', 'id="aiMenuOrderBtn"' in AI_MODAL_MK and '🍽️ 메뉴판 사진찍기' in AI_MODAL_MK, '🍽️ 메뉴판 사진찍기')
check('mk_receipt_btn', 'id="aiReceiptBtn"' in AI_MODAL_MK and '🧾 영수증 사진찍기' in AI_MODAL_MK, '🧾 영수증 사진찍기')
check('css_grid3', '#aiPhotoGrid{display:grid;grid-template-columns:repeat(3,1fr)' in CSS, '3열 그리드')
check('css_square', 'aspect-ratio:1/1' in CSS, '정사각 (aspect-ratio 1)')
check('css_square_big', '.aigridbtn .aigicon{font-size:32px' in CSS and 'min-height:92px' in CSS, '큰 아이콘 + 충분한 높이')
check('mk_grid', AI_MODAL_MK.count('class="aigridbtn"') == 1 and 'id="aiLiveBtn"' in AI_MODAL_MK,
      'v178: 여행비서 격자에는 🎥 라이브만 (카메라·앨범은 번역기 첫 화면으로 이동)')
for sym, lab in (('📷', '카메라 번역'), ('🖼️', '앨범 번역')):
    check('mk_' + lab.split()[0], '<span class="aigicon">%s</span><span class="aiglab">%s</span>' % (sym, lab) not in AI_MODAL_MK,
          'v178: 여행비서에서 %s 버튼 제거' % lab)
check('mk_라이브', '<span class="aigicon">🎥</span><span class="aiglab">라이브</span>' in AI_MODAL_MK,
      '🎥 라이브 (아이콘 + 라벨)')
check('mk_v178_buttons', 'id="v178CamBtn"' in html and 'id="v178AlbumBtn"' in html,
      'v178: 카메라 번역 · 앨범 번역은 번역기 첫 화면(자주 쓰는 말 위)')
check('mk_cam_id', 'id="aiCamBtn"' not in AI_MODAL_MK and 'id="aiAlbumBtn"' not in AI_MODAL_MK
      and 'id="aiLiveBtn"' in AI_MODAL_MK, 'v178: 여행비서 격자 id 는 aiLiveBtn 하나')
check('css_old_menu_full', '#aiTripBtns #aiMenuOrderBtn{flex:1 1 0;width:auto;margin:0' in CSS, '예전 100% 폭 덮어씀')

# ======================================================================
# ② 📷 사진 전체화면 — 사진 위 투명 오버레이
# ======================================================================
print('\n[② 사진 전체화면]')
PF = block('<div id="photoFullModal" hidden>', '<!-- ==== /v152 📷 사진 전체화면 ==== -->')
check('mk_photo_full', 'id="photoFullModal"' in html and bool(PF), '#photoFullModal')
check('mk_photo_img', 'id="photoFullImg"' in PF, '사진 자리')
check('css_fullscreen', '#photoFullModal{position:fixed;inset:0;z-index:1360' in CSS, '화면 전체 (100vw × 100dvh)')
check('css_contain', 'object-fit:contain' in CSS and 'background:#000' in CSS, 'object-fit:contain · 바탕 #000')
check('css_top_half', '#photoFullTop button{flex:1 1 0' in CSS, '맨 위 한 줄 반반')
check('css_top_38', 'background:rgba(0,0,0,.38);color:#fff' in CSS, '반투명 .38 + 흰 글씨')
check('mk_retake', 'id="photoFullRetakeBtn"' in PF and '📷 다시 찍기' in PF, '📷 다시 찍기')
check('mk_back', 'id="photoFullBackBtn"' in PF and '← 되돌아가기' in PF, '← 되돌아가기')
m = re.search(r'#photoFullText\{([^}]*)\}', CSS)
pt = m.group(1) if m else ''
check('css_text_clear', 'background:transparent' in pt, '바탕색 없이')
check('css_text_white', 'color:#fff' in pt, '흰 글씨')
check('css_text_shadow', 'text-shadow:0 1px 3px rgba(0,0,0,.95)' in pt, '검은 그림자')
check('css_text_scroll', 'overflow-y:auto' in block('#photoFullScroll{', '}'), '설명은 위아래 스크롤')
check('mk_ring', 'id="photoFullRing"' in PF and 'class="aiRing rgLive"' in PF, '🟢 초록 진행 링')
check('mk_speak', 'id="photoFullSpeakBtn"' in PF and '🔊 다시 듣기' in PF, '🔊 다시 듣기')
check('mk_stop', 'id="photoFullStopBtn"' in PF and '🔇 멈추기' in PF, '🔇 멈추기')
check('mk_ask', 'id="photoFullAskBtn"' in PF and '🎤 추가 질문' in PF, '🎤 추가 질문')
check('mk_input', 'id="photoFullInput"' in PF and 'id="photoFullSendBtn"' in PF, '짧은 텍스트 질문 입력칸')
check('js_fns', all(('function ' + f + '(') in PHOTO for f in
                    ['photoFullOpen', 'photoFullClose', 'photoFullSetText', 'photoFullThinking',
                     'photoFullRetake', 'photoFullBack', 'photoFullSpeak', 'photoFullStopSpeech',
                     'photoFullAskText', 'photoFullVoiceAsk', 'photoFullSend']), '동작 함수 모두 있음')
at = func_src(html, 'attachAiPhoto')
check('js_open_on_pick', 'photoFullOpen(r.dataUrl)' in at, '사진을 고르면 전체화면이 열린다')
check('js_ask_full_text', 'photoFullSetText(cleanAns' in func_src(html, 'askAi'), '답이 사진 위 흰 글씨로')
check('js_ask_full_think', 'photoFullThinking()' in func_src(html, 'askAi'), '기다리는 동안 링도 그 위에서')
check('js_retake_cam', "c.click()" in func_src(html, 'photoFullRetake'), '다시 찍기 = 카메라 다시')
check('js_ask_photo', "callAiProvider(photoFullAskPrompt(t, langName), photo, { maxTokens: AI_ASK_MAX_TOKENS })" in PHOTO,
      '추가 질문도 사진과 함께 · 답은 360 토큰으로 짧게 (v153)')

# ======================================================================
# ③ 🔗 Failed to fetch 해결 — 네이티브 postJson + 재시도 + 가벼운 사진
# ======================================================================
print('\n[③ Failed to fetch 해결]')
check('kt_post_json', 'fun postJson(url: String?, headersJson: String?, bodyJson: String?): String' in kt, 'JsBridge.postJson')
check('kt_http', 'HttpURLConnection' in kt and 'requestMethod = "POST"' in kt, 'HttpURLConnection POST')
check('kt_timeout', 'connectTimeout = 25000' in kt and 'readTimeout = 25000' in kt, '25초 타임아웃')
check('kt_status', 'o.put("status", status)' in kt and 'o.put("body", text)' in kt, '실제 HTTP status + 본문 반환')
check('kt_thread', 'Thread {' in kt and 'latch.await(27, TimeUnit.SECONDS)' in kt, '네트워크는 작업 스레드에서')
check('bridge_ready', "typeof B.postJson === 'function'" in BRIDGE, '다리에 postJson 이 있을 때만')
check('bridge_native', 'Native.postJson = jbPostReady ? jbPostNative : null;' in BRIDGE, 'AND.postJson 노출')
check('net_retries', re.search(r'var AI_POST_RETRIES = 2;', NET) is not None, '최대 2번 더 (모두 3번)')
check('net_busy', 'return st === 502 || st === 503 || st === 504;' in NET, '502·503·504 는 붐빔')
check('net_native_fallback', 'o = AND.postJson(String(url), JSON.stringify(headers || {}),' in NET, '앱이면 네이티브 POST 폴백')
check('net_response_like', 'ok: st >= 200 && st < 300,' in NET and 'text: function(){ return Promise.resolve(' in NET,
      'fetch Response 와 같은 모양(ok·status·text())')
cp = func_src(html, 'callAiProvider')
check('cp_uses_post', cp.count('aiPostFetch(') >= 5, '중계·Cloudflare·OpenAI·Claude·Gemini 모두 통과 (%d)' % cp.count('aiPostFetch('))
check('cp_no_raw_fetch', 'fetch(AI_PROXY_URL' not in cp and 'fetch(url, {' not in cp, 'CORS 타는 raw fetch 없음')
# v153: 사진 크기 상수는 v153 fast-ai 블록으로 옮겼다 (사진·라이브 560px·0.65 / 메뉴판·영수증 800px·0.72)
check('photo_dim', 'var AI_FAST_PHOTO_DIM = 560;' in html and 'var AI_MENU_PHOTO_DIM = 800;' in html, '사진 560px · 메뉴판 800px')
check('photo_quality', 'var AI_FAST_PHOTO_Q = 0.65;' in html and 'var AI_MENU_PHOTO_Q = 0.72;' in html, 'quality 0.65 · 메뉴판 0.72')
check('photo_chars', 'var AI_FAST_PHOTO_MAX_CHARS = 160000;' in html and 'var AI_MENU_PHOTO_MAX_CHARS = 220000;' in html,
      'base64 16만 자 · 메뉴판 22만 자 이하')
check('attach_uses_v153', 'resizePhoto(file, 0, aiPhotoResizeOpts(menuShot))' in html,
      '사진은 560px·0.65 (메뉴판·영수증만 800px·0.72)로')

# ---------- 실제 동작 (quickjs: 동기 Promise + 가짜 fetch) ----------
NET_HARNESS = r'''
var __calls = [], __plan = [], __native = null;
var Promise = (function(){
  function P(exec){
    this.st = { ok: true, v: undefined, done: false };
    if(exec){
      var self = this;
      try{ exec(function(v){ self._set(true, v); }, function(e){ self._set(false, e); }); }
      catch(e){ this._set(false, e); }
    }
  }
  P.prototype._set = function(ok, v){ if(this.st.done) return; this.st.done = true; this.st.ok = ok; this.st.v = v; };
  P.prototype.then = function(ok, err){
    var s = this.st;
    if(!s.done) return this;
    if(s.ok){
      if(typeof ok !== 'function') return this;
      try{ return P.resolve(ok(s.v)); }catch(e){ return P.reject(e); }
    }
    if(typeof err !== 'function') return this;
    try{ return P.resolve(err(s.v)); }catch(e){ return P.reject(e); }
  };
  P.prototype.catch = function(fn){ return this.then(null, fn); };
  P.resolve = function(v){ if(v instanceof P) return v; return new P(function(ok){ ok(v); }); };
  P.reject = function(e){ return new P(function(ok, fail){ fail(e); }); };
  return P;
})();
function jsonRes(status, body){
  return { ok: status >= 200 && status < 300, status: status,
           text: function(){ return Promise.resolve(typeof body === 'string' ? body : JSON.stringify(body)); } };
}
function fetch(url, opt){
  __calls.push({ url: url, body: opt && opt.body });
  if(!__plan.length) return Promise.reject(new Error('no plan'));
  var nx = __plan.shift();
  if(nx.throw) return Promise.reject(new Error(nx.throw));
  return Promise.resolve(jsonRes(nx.status, nx.body));
}
function plan(){ __plan = Array.prototype.slice.call(arguments); }
var AND = null;
var r = {};
function t(k, v){ r[k] = v; }
'''

NET_TESTS = r'''
/* ① 502 두 번 → 세 번째 200 : 재시도가 실제로 나간다 */
__calls = [];
plan({ status: 502, body: {} }, { status: 502, body: {} }, { status: 200, body: { text: 'OK' } });
var got1 = '', st1 = 0;
aiPostFetch('https://x.example/api', { 'Content-Type': 'application/json' }, '{}').then(function(res){
  st1 = res.status;
  return res.text().then(function(tx){ got1 = tx; });
});
t('retry_calls', __calls.length);
t('retry_status', st1);
t('retry_text', got1);

/* ② 계속 502 : 세 번에서 멈춘다 (더는 안 조른다) */
__calls = [];
plan({ status: 502, body: {} }, { status: 502, body: {} }, { status: 502, body: {} }, { status: 200, body: { text: 'X' } });
var st2 = 0;
aiPostFetch('https://x.example/api', {}, '{}').then(function(res){ st2 = res.status; });
t('retry_max_calls', __calls.length);
t('retry_max_status', st2);

/* ③ fetch 가 TypeError(CORS) → 앱이면 네이티브 POST 로 */
__calls = [];
plan({ throw: 'Failed to fetch' });
var __nativeCalls = [];
AND = { postJson: function(url, headersJson, bodyJson){
  __nativeCalls.push({ url: url, h: headersJson, b: bodyJson });
  return JSON.stringify({ ok: true, status: 200, body: '{"text":"네이티브 답"}' });
} };
var got3 = '', st3 = 0;
aiPostFetch('https://x.example/api', { 'Content-Type': 'application/json' }, '{"a":1}').then(function(res){
  st3 = res.status;
  return res.text().then(function(tx){ got3 = tx; });
});
t('native_used', __nativeCalls.length);
t('native_total_calls', __calls.length);
t('native_url', __nativeCalls.length ? __nativeCalls[0].url : '');
t('native_headers', __nativeCalls.length ? __nativeCalls[0].h : '');
t('native_body', __nativeCalls.length ? __nativeCalls[0].b : '');
t('native_status', st3);
t('native_text', got3);

/* ④ 웹(다리 없음)에서 계속 실패 : 세 번 시도하고 그대로 오류 */
__calls = [];
AND = null;
plan({ throw: 'Failed to fetch' }, { throw: 'Failed to fetch' }, { throw: 'Failed to fetch' }, { throw: 'Failed to fetch' });
var err4 = '';
aiPostFetch('https://x.example/api', {}, '{}').catch(function(e){ err4 = String(e && e.message || e); });
t('web_tries', __calls.length);
t('web_err', err4);

/* ⑤ 앱에서 502 → 네이티브 결과가 그대로 돌아온다 (CORS 를 아예 안 탄다) */
__calls = [];
AND = { postJson: function(){
  __calls.push('native');
  return JSON.stringify({ ok: true, status: 200, body: 'native-ok' });
} };
plan({ status: 502, body: {} });
var got5 = '';
aiPostFetch('https://x.example/api', {}, '{}').then(function(res){
  return res.text().then(function(tx){ got5 = res.status + '|' + tx; });
});
t('busy_native', got5);
t('busy_native_calls', __calls.length);
'''

ctx = quickjs.Context()
ctx.eval(NET_HARNESS)
ctx.eval(NET)
ctx.eval(NET_TESTS)
net = json.loads(ctx.eval('JSON.stringify(r)'))

check('run_retry_calls', net['retry_calls'] == 3, '502 → 다시 → 다시 (%s번)' % net['retry_calls'])
check('run_retry_status', net['retry_status'] == 200, '마지막 200 (%s)' % net['retry_status'])
check('run_retry_text', net['retry_text'] == '{"text":"OK"}', '본문 그대로 (%s)' % net['retry_text'])
check('run_retry_max', net['retry_max_calls'] == 3, '계속 502 면 3번에서 멈춘다 (%s)' % net['retry_max_calls'])
check('run_retry_max_status', net['retry_max_status'] == 502, '마지막 상태 502 (%s)' % net['retry_max_status'])
check('run_native_used', net['native_used'] == 1 and net['native_total_calls'] == 1, 'Failed to fetch → 네이티브 POST 한 번 (%s / 전체 %s)' % (net['native_used'], net['native_total_calls']))
check('run_native_url', net['native_url'] == 'https://x.example/api', '같은 주소로 (%s)' % net['native_url'])
check('run_native_headers', 'application/json' in (net['native_headers'] or ''), '헤더도 그대로')
check('run_native_body', net['native_body'] == '{"a":1}', '본문도 그대로')
check('run_native_status', net['native_status'] == 200, '네이티브 status 200 (%s)' % net['native_status'])
check('run_native_text', '네이티브 답' in (net['native_text'] or ''), '네이티브 본문 (%s)' % net['native_text'])
check('run_web_tries', net['web_tries'] == 3, '웹은 3번 시도 뒤 오류 (%s)' % net['web_tries'])
check('run_web_err', 'Failed to fetch' in (net['web_err'] or ''), '원래 오류를 그대로 알린다 (%s)' % net['web_err'])
check('run_busy_native', net['busy_native'] == '200|native-ok', '502 → 네이티브 답 (%s)' % net['busy_native'])

# ======================================================================
# ④ 🧾 지출 장부 (메뉴 저장 · 영수증 합산 · 항목 삭제)
# ======================================================================
print('\n[④ 지출 장부]')
# v202: 💾 이 내역 저장 단추는 없앴다 — ✅ 주문하기 / ➕ 추가주문이 주문을 남긴다
check('mk_save_menu', 'id="menuFullSaveBtn"' not in html and 'id="menuFullSaveWrap"' not in html
      and 'id="menuFullSaveHint"' not in html, '메뉴판 💾 저장 단추는 v202 에서 제거')
check('mk_save_wrap', 'id="menuFullOrderSum"' in html, 'v202: 주문 금액 줄 (➕ 추가 · 🧾 총액)')
check('src_menu_save', 'function v202OrderCommit()' in html and 'v186MenuSnapshot()' in html
      and 'window.jbOrderMenu.save(' in html, '주문 내역을 대조용으로 저장')
check('mk_receipt_box', 'id="aiReceiptBox"' in html and 'id="aircSaveBtn"' in html, '영수증 확인·수정 카드')
check('mk_receipt_save', '💾 지출 장부에 합산 저장' in html, '합산 저장 버튼')
check('mk_ledger', 'id="ledgerModal"' in html and 'id="jbLedgerList"' in html and 'id="jbLedgerSum"' in html, '🧾 지출 합산 창')
check('mk_ledger_btn', 'id="aiLedgerBtn"' in html and '🧾 지출 합산 보기' in html, '여행 비서에서 열기')
check('key', "var JB_TRIP_KEY = 'jb_trip_expenses_v1';" in LEDGER, "localStorage['jb_trip_expenses_v1']")
check('entry_shape', all(k in LEDGER for k in ['shop:', 'cur:', 'amount:', 'items:', 'home:', 'homeCur:']), '날짜·가게·통화·금액·품목·환산')
check('parse_tag', '[EXPENSE' in LEDGER and 'i' in LEDGER, '[EXPENSE: 가게 | 통화 | 금액 | 품목] 읽기')
check('parse_json', 'JSON.parse(j[0])' in LEDGER, 'JSON 읽기')
check('receipt_prompt', 'final total actually paid' in LEDGER, '총액을 읽으라고 시킨다')
check('delete', 'function jbTripDelete(' in LEDGER and '🗑' in LEDGER, '항목별 삭제')
check('total_line', "'총 ' + x.count + '건'" in LEDGER, '총 건수 + 합계')
# v136 여행 비서 블록 **바깥**이라 fxHomeCur·JB136 등은 직접 보이지 않는다 — window.jbFx 로 받아 써야 한다
for bad in ('fxHomeCur()', 'fxLocalCur()', 'fxRatesNow()', 'fxManualRate()', 'JB136.'):
    check('scope_' + bad.replace('(', '').replace(')', '').replace('.', ''),
          bad not in LEDGER, '장부는 %s 를 직접 쓰지 않는다' % bad)
check('scope_bridge', 'window.jbFx' in LEDGER and 'function jbFxConvert(amount, from, to)' in LEDGER, 'window.jbFx 로 환율 함수를 받는다')
check('scope_export', 'window.jbFx = { home: fxHomeCur, local: fxLocalCur, rates: fxRatesNow, manual: fxManualRate };' in html,
      'v136 이 fx 함수를 window.jbFx 로 넘긴다')
check('splash_before_ledger', html.find('/* ==== v152 splash') < html.find('/* ==== v152 trip ledger'),
      '스플래시 블록이 먼저 (뒤에서 오류가 나도 스플래시는 사라진다)')
check('load_guarded', 'try{ jbSplashStart(); }catch(e){}' in html and 'try{ jbTripPaint(); }catch(e){}' in html,
      '시작 호출은 try 로 감싼다')

LEDGER_HARNESS = r'''
var __store = {};
var localStorage = {
  getItem: function(k){ return Object.prototype.hasOwnProperty.call(__store, k) ? __store[k] : null; },
  setItem: function(k, v){ __store[k] = String(v); },
  removeItem: function(k){ delete __store[k]; }
};
var toasts = [];
function toast(m){ toasts.push(String(m)); return String(m); }
var uiLang = 'ko';
/* v152: 장부는 v136 블록 바깥이라 window.jbFx · window.JB136 으로만 환율을 본다 */
var window = {
  jbFx: {
    home: function(){ return 'KRW'; },
    local: function(){ return 'THB'; },
    rates: function(){ return { THB: 38 }; },
    manual: function(){ return 0; }
  },
  JB136: {
    fxConvert: function(a, from, to, rates, manual){
      if(String(from).toUpperCase() === String(to).toUpperCase()) return { amount: a, rate: 1 };
      if(String(from).toUpperCase() === 'THB' && String(to).toUpperCase() === 'KRW') return { amount: a * 38.2, rate: 38.2 };
      return null;
    },
    fxAmtLabel: function(a, c){ return String(c || '') + ' ' + (Math.round(a * 100) / 100); }
  }
};
function el(id){
  var e = { id: id, hidden: false, value: '', textContent: '', title: '', children: [],
            _ev: {}, className: '', src: '' };
  e.classList = { add: function(){}, remove: function(){}, contains: function(){ return false; }, toggle: function(){} };
  e.addEventListener = function(ev, fn){ (e._ev[ev] = e._ev[ev] || []).push(fn); };
  e.appendChild = function(c){ e.children.push(c); return c; };
  e.click = function(){ var l = e._ev.click || []; for(var i = 0; i < l.length; i++) l[i](); };
  return e;
}
var __els = {};
function $(id){ if(!__els[id]) __els[id] = el(id); return __els[id]; }
var document = {
  createElement: function(t){ var e = el(''); e.tag = t; return e; },
  createTextNode: function(t){ return { nodeType: 3, text: String(t) }; },
  body: { classList: { add: function(){}, remove: function(){}, contains: function(){ return false; } } }
};
var aiPhotoB64 = 'AAAA';
function aiHasKey(){ return true; }
function aiLocked(){ return false; }
function aiConnectOpen(){}
function aiShowSettings(){}
function aiRingShow(){}
function aiRingDone(){}
function aiRingHide(){}
function aiErrorText(err){ return String((err && err.message) || err || ''); }
function langDisplayName(c, d){ return 'Korean'; }
function callAiProvider(p, img, o){ __calls.push({ p: p, img: img }); return { then: function(){ return this; }, catch: function(){ return this; } }; }
var __calls = [];
var r = {};
function t(k, v){ r[k] = v; }
'''

LEDGER_TESTS = r'''
/* ① 메뉴 내역 저장 — 현지 통화 총액 + 내 통화 환산 */
var ok1 = jbTripAdd({ from:'menu', shop:'🍽️ 메뉴', cur:'THB', amount:585, items:'쏨땀 ×1, 팟타이 ×2', home:22347, homeCur:'KRW' });
var l1 = jbTripLoad();
var tot1 = jbTripTotals(l1);
t('add_ok', ok1);
t('add_len', l1.length);
t('add_cur', l1.length ? l1[0].cur : '');
t('add_amount', l1.length ? l1[0].amount : 0);
t('add_date', l1.length ? (l1[0].date || '') : '');
t('add_store', __store['jb_trip_expenses_v1'] || '');
t('total_count', tot1.count);
t('total_home', Math.round(tot1.home));
t('sum_line', jbTripSumLine(tot1));

/* ② 영수증 — [EXPENSE: ...] 태그 */
var e2 = v152ParseExpense('영수증이에요 [EXPENSE: 세븐일레븐 | THB | 129 | 물·과자] 감사합니다');
t('tag_shop', e2 && e2.shop);
t('tag_cur', e2 && e2.cur);
t('tag_amount', e2 && e2.amount);
t('tag_items', e2 && e2.items);

/* ③ 영수증 — JSON (설명이 섞여 있어도 첫 {...} 덩어리) */
var e3 = v152ParseExpense('읽었습니다.\n```json\n{"shop":"아마존카페","cur":"thb","amount":"1,250.50","items":"커피 2잔"}\n```');
t('json_shop', e3 && e3.shop);
t('json_cur', e3 && e3.cur);
t('json_amount', e3 && e3.amount);
t('json_items', e3 && e3.items);

/* ④ 영수증 저장 → 합산 (내 통화는 환율로 계산) */
var ok4 = jbTripAdd({ from:'receipt', shop:'세븐일레븐', cur:'THB', amount:129, items:'물·과자' });
var l4 = jbTripLoad();
var tot4 = jbTripTotals(l4);
t('rec_ok', ok4);
t('rec_home', Math.round(l4.length ? l4[1].home : 0));
t('rec_count', tot4.count);
t('rec_total_home', Math.round(tot4.home));
t('rec_by_thb', Math.round(tot4.byCur.THB));
t('no_amount', jbTripAdd({ from:'receipt', shop:'x', cur:'THB', amount:0 }) === false);

/* ⑤ 항목 삭제 */
var id5 = l4.length ? l4[0].id : '';
var del5 = jbTripDelete(id5);
var l5 = jbTripLoad();
t('del_ok', del5);
t('del_left', l5.length);

/* ⑥ 확인 카드에 채우고 저장 (화면 값 그대로) */
$('aircShop').value = '아마존카페';
$('aircCur').value = 'THB';
$('aircAmt').value = '1250.5';
$('aircItems').value = '커피 2잔';
$('aircDate').value = '2026-12-16';
var save6 = v152ReceiptSave();
var l6 = jbTripLoad();
t('save_ok', save6);
t('save_last_shop', l6.length ? l6[l6.length - 1].shop : '');
t('save_last_amount', l6.length ? l6[l6.length - 1].amount : 0);
t('save_box_hidden', $('aiReceiptBox').hidden);
'''

ctx2 = quickjs.Context()
ctx2.eval(LEDGER_HARNESS)
ctx2.eval(LEDGER)
ctx2.eval(LEDGER_TESTS)
led = json.loads(ctx2.eval('JSON.stringify(r)'))

check('run_add', led['add_ok'] is True and led['add_len'] == 1, '메뉴 한 건 저장')
check('run_add_amount', led['add_amount'] == 585 and led['add_cur'] == 'THB', '현지 통화 총액 그대로 (%s %s)' % (led['add_amount'], led['add_cur']))
check('run_add_date', re.match(r'^\d{4}-\d{2}-\d{2}$', led['add_date'] or '') is not None, '날짜 (%s)' % led['add_date'])
check('run_add_store', '"amount":585' in (led['add_store'] or ''), '저장 모양 (%s)' % (led['add_store'] or '')[:70])
check('run_total', led['total_count'] == 1 and led['total_home'] == 22347, '건수·내 통화 합계 (%s / %s)' % (led['total_count'], led['total_home']))
check('run_sum_line', '총 1건' in (led['sum_line'] or '') and '내 통화' in (led['sum_line'] or ''), '합계 줄 (%s)' % (led['sum_line'] or '').replace('\n', ' / '))
check('run_tag_shop', led['tag_shop'] == '세븐일레븐', '[EXPENSE] 가게 (%s)' % led['tag_shop'])
check('run_tag_cur', led['tag_cur'] == 'THB', '[EXPENSE] 통화 (%s)' % led['tag_cur'])
check('run_tag_amount', led['tag_amount'] == 129, '[EXPENSE] 금액 (%s)' % led['tag_amount'])
check('run_tag_items', led['tag_items'] == '물·과자', '[EXPENSE] 품목 (%s)' % led['tag_items'])
check('run_json_shop', led['json_shop'] == '아마존카페', 'JSON 가게 (%s)' % led['json_shop'])
check('run_json_cur', led['json_cur'] == 'THB', 'JSON 통화 소문자도 (%s)' % led['json_cur'])
check('run_json_amount', led['json_amount'] == 1250.5, 'JSON 쉼표 있는 금액 (%s)' % led['json_amount'])
check('run_json_items', led['json_items'] == '커피 2잔', 'JSON 품목 (%s)' % led['json_items'])
check('run_rec_home', led['rec_home'] == 4928, '영수증도 내 통화로 환산 (%s)' % led['rec_home'])
check('run_rec_count', led['rec_count'] == 2 and led['rec_total_home'] == 27275, '두 건 합산 (%s / %s)' % (led['rec_count'], led['rec_total_home']))
check('run_rec_by', led['rec_by_thb'] == 714, '통화별 합 (%s)' % led['rec_by_thb'])
check('run_no_amount', led['no_amount'] is True, '금액 없는 줄은 넣지 않는다')
check('run_del', led['del_ok'] is True and led['del_left'] == 1, '한 건 삭제')
check('run_save_card', led['save_ok'] is True and led['save_last_shop'] == '아마존카페' and led['save_box_hidden'] is True,
      '확인 카드에서 저장 + 접기')
check('run_save_amount', led['save_last_amount'] == 1250.5, '적은 금액 그대로 (%s)' % led['save_last_amount'])

# ======================================================================
# ⑤ ✈️ 1.2초 비행기 스플래시
# ======================================================================
print('\n[⑤ 비행기 스플래시]')
SP = block('<!-- ==== v152 ✈️ 첫 화면 비행기', '<!-- ==== /v152 ✈️ 비행기 스플래시 ==== -->')
check('mk_splash', '<div id="jbSplash"' in SP and 'id="jbSplashPlane"' in SP, '#jbSplash + 여객기 SVG')
check('mk_splash_body_top', html.find('<div id="jbSplash"') > html.find('<body>')
      and html.find('<div id="jbSplash"') < html.find('<div class="wrap">'), '<body> 맨 위')
check('mk_splash_text', '🐝 June bee' in SP and 'Travel Voice' in SP, '🐝 June bee · Travel Voice')
check('mk_splash_plane', '<path d="M60 9' in SP, '여객기 모양')
check('css_splash_top', 'top:33%' in CSS, '화면 위 1/3 지점')
check('css_splash_start', 'transform:scale(.25)' in CSS, '작게 시작 (scale .25)')
check('css_splash_end', 'transform:scale(1.22)' in CSS, '크게 날아온다 (scale 1.22)')
check('css_splash_09', 'animation:jbSplashFly .9s' in CSS, '0.9초')
check('css_splash_fade', '#jbSplash{position:fixed;inset:0;z-index:2000' in CSS and 'transition:opacity .3s ease' in CSS,
      '전체 화면 + 0.3초 페이드')
check('js_1200', 'var JB_SPLASH_MS = 1200, JB_SPLASH_FADE_MS = 300;' in SPLASH, '총 1.2초')
check('js_hide', 'function jbSplashHide()' in SPLASH and "sp.classList.add('jb-splash-out')" in SPLASH, '스르륵 사라짐')
check('js_skip', "sp.addEventListener('click', skip)" in SPLASH and "sp.addEventListener('touchstart', skip" in SPLASH,
      '화면을 한 번 탭하면 즉시 스킵')

SPLASH_HARNESS = r'''
var __timers = [];
function setTimeout(fn, ms){ __timers.push({ fn: fn, ms: ms, done: false }); return __timers.length; }
function clearTimeout(){}
function el(id){
  var e = { id: id, hidden: false, _ev: {}, cls: {} };
  e.classList = {
    add: function(c){ e.cls[c] = 1; },
    remove: function(c){ delete e.cls[c]; },
    contains: function(c){ return !!e.cls[c]; }
  };
  e.addEventListener = function(ev, fn){ (e._ev[ev] = e._ev[ev] || []).push(fn); };
  return e;
}
var __els = {};
function $(id){ if(!__els[id]) __els[id] = el(id); return __els[id]; }
function fire(ms){ for(var i = 0; i < __timers.length; i++){ if(__timers[i].ms === ms && !__timers[i].done){ __timers[i].done = true; __timers[i].fn(); return true; } } return false; }
var r = {};
function t(k, v){ r[k] = v; }
'''
SPLASH_TESTS = r'''
var sp = $('jbSplash');
t('start_hidden', sp.hidden);
t('timer_1200', __timers.length === 1 && __timers[0].ms === 1200);
fire(1200);                                   /* 1.2초 뒤 — 페이드아웃 시작 */
t('fading', sp.classList.contains('jb-splash-out'));
t('still_shown', sp.hidden);
t('fade_timer', __timers.length === 2 && __timers[1].ms === 300);
fire(300);                                    /* 0.3초 뒤 — 완전히 사라짐 */
t('gone', sp.hidden);
'''

# 화면을 한 번 탭하면 기다리지 않고 바로 (새로 켠 화면에서)
SPLASH_SKIP_TESTS = r'''
var sp = $('jbSplash');
var click = (sp._ev.click || [])[0];
t('has_click', typeof click === 'function');
click();
t('skip_fading', sp.classList.contains('jb-splash-out'));
t('skip_timer', __timers.length === 2 && __timers[1].ms === 300);
fire(300);
t('skip_gone', sp.hidden);
'''
ctx3 = quickjs.Context()
ctx3.eval(SPLASH_HARNESS)
ctx3.eval(SPLASH)
ctx3.eval(SPLASH_TESTS)
spl = json.loads(ctx3.eval('JSON.stringify(r)'))

check('run_splash_start', spl['start_hidden'] is False and spl['timer_1200'] is True, '처음엔 보이고 1.2초 타이머')
check('run_splash_fade', spl['fading'] is True and spl['still_shown'] is False, '1.2초 뒤 0.3초 페이드')
check('run_splash_gone', spl['gone'] is True, '0.3초 뒤 사라진다')
ctx3b = quickjs.Context()
ctx3b.eval(SPLASH_HARNESS)
ctx3b.eval(SPLASH)
ctx3b.eval(SPLASH_SKIP_TESTS)
skp = json.loads(ctx3b.eval('JSON.stringify(r)'))
check('run_splash_skip', skp['has_click'] is True and skp['skip_fading'] is True and skp['skip_gone'] is True,
      '탭하면 기다리지 않고 바로 (1.2초를 안 기다린다)')

# ======================================================================
# ⑥ 🐝 새 런처 아이콘
# ======================================================================
print('\n[⑥ 새 아이콘]')
mips = {'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}
for d, px in mips.items():
    p1 = os.path.join(RES, 'mipmap-' + d, 'ic_launcher.png')
    p2 = os.path.join(RES, 'mipmap-' + d, 'ic_launcher_round.png')
    check('png_' + d, os.path.isfile(p1) and os.path.isfile(p2), 'ic_launcher + round (%dpx)' % px)
try:
    from PIL import Image
    im = Image.open(os.path.join(RES, 'mipmap-xxxhdpi', 'ic_launcher.png'))
    check('png_size', im.size == (192, 192), 'xxxhdpi 192×192 (%s)' % (im.size,))
    rgba = im.convert('RGBA')
    px0 = rgba.getpixel((4, 4))
    px1 = rgba.getpixel((96, 96))
    check('png_corner_transparent', px0[3] < 40, '모서리는 둥글게 (투명 %s)' % (px0[3],))
    check('png_center_bee', abs(px1[0] - 255) < 40 and px1[2] < 110, '가운데는 벌 몸 (노랑·주황 계열 %s)' % (px1,))
except Exception as e:                                  # noqa: BLE001
    check('png_size', False, 'Pillow 로 읽기 실패: %s' % e)
fg = os.path.join(RES, 'drawable', 'ic_launcher_foreground.xml')
bg = os.path.join(RES, 'drawable', 'ic_launcher_background.xml')
ad = os.path.join(RES, 'mipmap-anydpi-v26', 'ic_launcher.xml')
adr = os.path.join(RES, 'mipmap-anydpi-v26', 'ic_launcher_round.xml')
check('fg_xml', os.path.isfile(fg) and 'FFD64A' in open(fg, encoding='utf-8').read(), 'drawable/ic_launcher_foreground.xml (꿀벌)')
check('bg_xml', os.path.isfile(bg) and '#FF8A2B' in open(bg, encoding='utf-8').read()
      and '#FF5A1F' in open(bg, encoding='utf-8').read(), '그라데이션 바탕 #FF8A2B → #FF5A1F')
check('adaptive', os.path.isfile(ad) and os.path.isfile(adr)
      and '<adaptive-icon' in open(ad, encoding='utf-8').read(), 'adaptive icon (anydpi-v26)')
check('manifest_icon', 'android:icon="@mipmap/ic_launcher"' in manifest, '매니페스트 = @mipmap/ic_launcher')
check('manifest_round', 'android:roundIcon="@mipmap/ic_launcher_round"' in manifest, 'roundIcon 도 새 아이콘')

# ======================================================================
# ⑦ ⏱ 대기시간 0.7초 통일 + 조각(partial) 즉시 끊기
# ======================================================================
print('\n[⑦ 0.7초 통일 · 조각 즉시 끊기]')
check('wait_const', 'var JB_WAIT_MS_V152 = 700;' in html and 'function jbWaitMs(){ return JB_WAIT_MS_V152; }' in html,
      'JB_WAIT_MS_V152 = 700')
check('wait_default', 'var WAIT_DEFAULT_MS = 700;' in html, '기본 대기 0.7초')
check('wait_init', 'var gatherTxt = \'\', interimBuf = \'\', gatherTimer = null, GATHER_MS = 700, GATHER_MS_2 = 700;' in html,
      'GATHER_MS·GATHER_MS_2 = 700')
check('wait_forced', 'GATHER_MS = jbWaitMs();' in html and 'GATHER_MS_2 = jbWaitMs();' in html, '저장값 무시하고 0.7초')
check('wait_mig_flag', 'jb_silence_07_v152' in html, '한 번 이행 플래그')
check('wait_select_hidden', 'id="waitSel" aria-label="대기속도" hidden' in html
      and 'id="waitSel2" aria-label="대기속도" hidden' in html, '대기시간 선택 박스 숨김 (id 유지)')
check('wait_select_css', '.lockwaitsel[hidden]{display:none}' in html, '숨김이 스타일을 이긴다')
check('wait_bridge', 'B.setSilenceMs(parseInt(ms, 10) || 700)' in html, '앱 브리지 기본도 0.7초')
check('kt_whisper', 'whisperSilenceMs = 700' in kt, 'whisperSilenceMs = 700')
check('kt_whisper_speech', 'silenceEndMs: Int = 700' in kt_ws, 'WhisperSpeech.silenceEndMs = 700')
check('cut_fn', 'function v152CutPartial(w){' in CUT and 'if(!lastPartialAt) return false;' in CUT, '조각이 있을 때만 끊는다')
check('cut_native', 'pcCloseRecognizer(w || null);' in CUT, 'finishPartialNow / stopRecog')
check('cut_dialog', 'if(dialogSessionInterim && typeof v152CutPartial' in func_src(html, 'dialogSentenceEnd'),
      '자동 대화: 조각 뒤 0.7초 → 즉시 끊고 번역')
check('cut_lock', 'if(lockSessionInterim && typeof v152CutPartial' in func_src(html, 'finishLockedTurn'),
      '🔒 켜놓기: 조각 뒤 0.7초 → 즉시 끊고 번역')
check('cut_manual', 'pcCutNow(w)' in html or 'function pcCutNow(' in html, '수동(누르고 말하기): 손 떼면 0초 즉시 확정')

CUT_HARNESS = r'''
var lastPartialAt = 0, closed = 0, which = null;
function pcCloseRecognizer(w){ closed++; which = w; }
var r = {};
function t(k, v){ r[k] = v; }
'''
CUT_TESTS = r'''
t('no_partial', v152CutPartial('src'));
t('no_partial_closed', closed);
lastPartialAt = 12345;
t('with_partial', v152CutPartial('src'));
t('with_partial_closed', closed);
t('which', String(which));
'''
ctx4 = quickjs.Context()
ctx4.eval(CUT_HARNESS)
ctx4.eval(CUT)
ctx4.eval(CUT_TESTS)
cu = json.loads(ctx4.eval('JSON.stringify(r)'))
check('run_cut_none', cu['no_partial'] is False and cu['no_partial_closed'] == 0, '조각 없으면 마무리를 기다린다')
check('run_cut_some', cu['with_partial'] is True and cu['with_partial_closed'] == 1 and cu['which'] == 'src',
      '조각이 있으면 그 자리에서 끊는다')

# ======================================================================
# ⑧ 💓 두근두근 — 지금 듣는 차례의 언어까지 함께 뛴다
# ======================================================================
print('\n[⑧ 듣는 중 · 언어 두근두근]')
dlg = func_src(html, 'dialogLabel')
check('dl_label_src', "jbLabel(dlgStatText, ' → ' + to)" in dlg and "var dlgStatText = ((typeof uiT === 'function') ? uiT('autoOn') : '🔁 자동모드(켜짐) 듣는중') + ' · ' + from;" in dlg,
      '상태 글씨 + 지금 듣는 언어가 한 span')

DLG_HARNESS = r'''
var speaking = false, dialogOn = true, listenLang = 'ko', lockedListen = false;
function fakeEl(id){
  var e = { id: id, hidden: false, style: {}, children: [], _cls: {} };
  var txt = '';
  e.classList = {
    add: function(c){ e._cls[c] = 1; },
    remove: function(c){ delete e._cls[c]; },
    toggle: function(c, on){ if(on) e._cls[c] = 1; else delete e._cls[c]; },
    contains: function(c){ return !!e._cls[c]; }
  };
  Object.defineProperty(e, 'textContent', {
    get: function(){
      if(e.children.length){
        var s = '';
        for(var i = 0; i < e.children.length; i++){
          var c = e.children[i];
          s += (c && c.nodeType === 3) ? String(c.text) : String((c && c.textContent) || '');
        }
        return s;
      }
      return txt;
    },
    set: function(v){ txt = String(v); e.children.length = 0; }
  });
  e.appendChild = function(c){ e.children.push(c); return c; };
  e.addEventListener = function(){};
  return e;
}
var dialogBtn = fakeEl('dialogBtn'), dialogSwitch = fakeEl('dialogSwitch');
var tgtMicRow = { hidden: false };
var __els = { dialogBtn: dialogBtn, dialogSwitch: dialogSwitch };
function $(id){ if(!__els[id]) __els[id] = fakeEl(id); return __els[id]; }
var document = {
  createElement: function(t){ var e = fakeEl(''); e.tag = t; return e; },
  createTextNode: function(t){ return { nodeType: 3, text: String(t) }; }
};
function btKeep(){}
function updateMicLangHint(){}
function paintStopBtns(){}
function paintTurnAuto(){}
function paintHeartbeat(){}
function uiT(k){ return k === 'autoOn' ? '🔁 자동모드(켜짐) 듣는중' : k; }
function langLabel(c){ return c === 'ko' ? '한국어' : (c === 'th' ? '태국어' : c); }
function langInfo(c){ return { fl: '🇰🇷', speak: c + '-KR', name: langLabel(c) }; }
function dialogOther(c){ return c === 'ko' ? 'th' : 'ko'; }
var r = {};
function t(k, v){ r[k] = v; }
'''
DLG_TESTS = r'''
dialogLabel();
t('btn_text', dialogBtn.textContent);
var span = dialogBtn.children[0];
t('span_text', span ? span.textContent : null);
t('span_class', span ? span.className : '');
listenLang = 'th';
dialogLabel();
t('span_after_flip', dialogBtn.children[0] ? dialogBtn.children[0].textContent : null);
t('btn_after_flip', dialogBtn.textContent);
'''
ctx5 = quickjs.Context()
ctx5.eval(DLG_HARNESS)
ctx5.eval(func_src(html, 'jbLabel'))
ctx5.eval(func_src(html, 'dialogLabel'))
ctx5.eval(DLG_TESTS)
dg = json.loads(ctx5.eval('JSON.stringify(r)'))
check('run_dlg_text', dg['btn_text'] == '🔁 자동모드(켜짐) 듣는중 · 한국어 → 태국어', '한국어 차례 (%s)' % dg['btn_text'])
check('run_dlg_span', dg['span_text'] == '🔁 자동모드(켜짐) 듣는중 · 한국어', '두근두근 span 에 언어까지 (%s)' % dg['span_text'])
check('run_dlg_class', dg['span_class'] == 'jb-dlgstat', 'span = .jb-dlgstat')
check('run_dlg_flip', dg['span_after_flip'] == '🔁 자동모드(켜짐) 듣는중 · 태국어', '차례가 바뀌면 새 언어가 뛴다 (%s)' % dg['span_after_flip'])
check('run_dlg_flip_text', dg['btn_after_flip'] == '🔁 자동모드(켜짐) 듣는중 · 태국어 → 한국어', '전체 글씨도 그대로')

# ======================================================================
# ⑧-b 🧭 길찾기 = 바로 내비게이션 모드 (dir_action=navigate)
# ======================================================================
print('\n[⑧-b 지도 길찾기 → 내비게이션]')
mou = func_src(html, 'mapOpenUrl')
check('nav_map_open_q', "'&dir_action=navigate'" in mou and '&destination=' in mou, '목적지가 있으면 destination + dir_action=navigate')
check('nav_map_open_empty', "'https://www.google.com/maps/dir/?api=1&dir_action=navigate'" in mou, '기본 링크에도 dir_action=navigate')
check('nav_ext_href', 'id="mapExtLink" href="https://www.google.com/maps/dir/?api=1&dir_action=navigate"' in html, '#mapExtLink 기본 href')
check('nav_load_map', "'&dir_action=navigate';" in html.split('function loadMap(')[1].split('function openMap(')[0], 'loadMap 이 만드는 길찾기 링크')
check('nav_trip', "return url + '&dir_action=navigate';" in html, '오늘 동선 링크도 내비게이션')
check('nav_mic_order', html.find('id="mapVoiceBtn"') < html.find('id="mapSearchBtn"')
      and html.find('id="mapVoiceBtn"') > html.find('id="mapQuery"'), '🎤 가 검색 바로 앞 (1줄)')

# ======================================================================
# ⑨ 버전 · 파일 동일 · JS 문법
# ======================================================================
print('\n[⑨ 버전 · 문법]')
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 152')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.5.5')
check('ver_code_old', 'versionCode = 151' not in gradle, '예전 151 아님')
check('ver_name_old', 'versionName = "1.5.1"' not in gradle, '예전 1.5.1 아님')
check('ver_footer', 'June bee Version 1.8.4' in html, '푸터 1.5.3')
check('ver_footer_old', 'June bee Version 1.5.1' not in html, '예전 1.5.1 표기 없음')

if os.path.exists(ASSETS):
    same = open(path, 'rb').read() == open(ASSETS, 'rb').read()
    check('same_asset', same, 'index.html = assets/index.html')
else:
    check('same_asset', False, 'assets/index.html 없음')

blocks = re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', html, re.S)
ok_js = True
for b in blocks:
    try:
        esprima.parseScript(b)
    except Exception as e:                              # noqa: BLE001
        ok_js = False
        print('     esprima:', e)
check('esprima', ok_js, '스크립트 %d블록 문법 통과' % len(blocks))

print()
if fails:
    print('실패 %d / %d' % (len(fails), checks[0]), fails)
    sys.exit(1)
print('ALL PASS (%d checks)' % checks[0])
