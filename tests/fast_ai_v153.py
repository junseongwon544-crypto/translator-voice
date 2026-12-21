# -*- coding: utf-8 -*-
"""v153 검사 — ⚡ 사진·메뉴판·영수증·라이브 AI 응답을 앞당기는 경량화·프롬프트 압축.

준 요청(2026-12-16)
  "메뉴판이나 사진·앨범 사진 선택하고 AI가 읽는 데 시간이 많이 걸리는데 이건 더 빨리 할 수 있는 방법이 없지?"
  "응 속도가 더 빨라야 해 아니면 이 기능을 사람들이 안 쓸 거 같아"

v152 까지 느렸던 이유
  ① 사진을 800px · 0.75 · base64 30만 자까지로 올렸다 (라이브는 1024px · 0.84 · 40만 자)
  ② 답 길이 상한이 기본 900 토큰 — 사진 설명은 8문장 이상, 메뉴판은 JSON 40개(1500 토큰)까지 생성했다
  ③ 사진을 보내기 전에 '지금 위치' 이름을 최대 8초(geolocation 6초 + 역지오코딩)까지 기다렸다

v153 에서 바꾼 것
  · 사진(photo)·라이브(live) : AI_FAST_PHOTO_DIM 560px · AI_FAST_PHOTO_Q 0.65 · base64 16만 자 이하
  · 메뉴판(menu)·영수증(receipt) : AI_MENU_PHOTO_DIM 800px · AI_MENU_PHOTO_Q 0.72 · base64 22만 자 이하
  · 답 길이 상한 : 사진·라이브 320 · 추가 질문 360 · 메뉴판·영수증 550
  · 프롬프트 : 사진·라이브는 "핵심만 2~3줄(최대 3문장)" · 메뉴판은 [MENU] 줄 형식 · 영수증은 [EXPENSE: …] 한 줄
  · 위치 이름은 AI_PLACE_GRACE_MS(1.2초)만 기다리고 사진부터 보낸다 (aiPlaceWait)
    → v155: 그 1.2초도 없앴다 (사진·라이브는 위치를 아예 찾지 않는다 · tests/photo_source_nogps_v155.py)

  python3 tests/fast_ai_v153.py [index.html 경로]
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

ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')
GRADLE = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')
gradle = open(GRADLE, encoding='utf-8').read()

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-24s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-24s %s' % (name, detail))


def grab(tag):
    start = html.index('/* ==== ' + tag)
    end = html.index('/* ==== /' + tag)
    end = html.index('*/', end) + 2
    return html[start:end]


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


print('v153 검사 —', path)

FAST = grab('v153 fast-ai')
FIT = grab('v147 photo-fit')

# ======================================================================
# ① 상수 — 사진 560px · 0.65 / 메뉴판 800px · 0.72 / 답 길이 320·360·550
# ======================================================================
check('dim_fast', 'var AI_FAST_PHOTO_DIM = 560;' in FAST, '사진·라이브 560px')
check('q_fast', 'var AI_FAST_PHOTO_Q = 0.65;' in FAST, '사진·라이브 quality 0.65')
check('chars_fast', 'var AI_FAST_PHOTO_MAX_CHARS = 160000;' in FAST, 'base64 16만 자 이하 (≈120KB)')
check('dim_menu', 'var AI_MENU_PHOTO_DIM = 800;' in FAST, '메뉴판·영수증 800px')
check('q_menu', 'var AI_MENU_PHOTO_Q = 0.72;' in FAST, '메뉴판·영수증 quality 0.72')
check('chars_menu', 'var AI_MENU_PHOTO_MAX_CHARS = 220000;' in FAST, 'base64 22만 자 이하')
check('tok_photo', 'var AI_PHOTO_MAX_TOKENS = 320;' in FAST, '사진·라이브 320 토큰')
check('tok_ask', 'var AI_ASK_MAX_TOKENS = 360;' in FAST, '추가 질문 360 토큰')
check('tok_menu', 'var AI_MENU_MAX_TOKENS = 550;' in FAST, '메뉴판·영수증 550 토큰')
check('place_grace', 'var AI_PLACE_GRACE_MS = 1200;' in FAST,
      '위치 대기 상수는 남아 있다 (v155 부터 사진·라이브 설명은 쓰지 않는다)')

# 예전(느린) 크기가 남아 있지 않은가
check('old_800_gone', 'AI_PHOTO_DIM_V152' not in html and 'AI_PHOTO_QUALITY_V152' not in html,
      'v152 의 800px·0.75 상수를 걷어냈다')

# ======================================================================
# ② 소스 — 어디에 무엇을 넘기는가
# ======================================================================
check('src_attach_opts', 'resizePhoto(file, 0, aiPhotoResizeOpts(menuShot))' in html,
      '사진은 메뉴판인지에 따라 크기를 고른다')
check('src_live_dim', 'maxD = AI_FAST_PHOTO_DIM;' in func_src(html, 'captureAiLiveFrame'),
      '라이브 프레임도 560px')
check('src_live_q', 'aiJpegFit(c, AI_FAST_PHOTO_MAX_CHARS, AI_FAST_PHOTO_Q)' in func_src(html, 'captureAiLiveFrame'),
      '라이브 프레임 quality 0.65 · 16만 자')
check('src_no_promise_all', 'Promise.all' not in func_src(html, 'attachAiPhoto'),
      '위치·사진 줄이기를 각각 끝나는 대로 (마이크로태스크에 기대지 않는다)')
ask = func_src(html, 'askAi')
check('src_ask_tok', 'callAiProvider(prompt, aiPhotoB64, { maxTokens: aiMaxTok })' in ask,
      '사진·질문 모두 답 길이 상한을 넘긴다')
check('src_ask_menu_tok', "(o.kind === 'menu' || o.kind === 'receipt') ? AI_MENU_MAX_TOKENS : AI_PHOTO_MAX_TOKENS" in ask,
      '메뉴판·영수증은 550')
check('src_live_place_wait', 'aiPlaceWait' not in func_src(html, 'liveFullExplain')
      and 'aiEnsureLocation' not in func_src(html, 'liveFullExplain'),
      'v155: 라이브는 위치를 찾지 않고 바로 보낸다 (0ms)')
check('src_prompt_places_wait', 'aiPlaceWait' not in func_src(html, 'attachAiPhoto')
      and 'aiPhotoPlace' not in func_src(html, 'attachAiPhoto'),
      'v155: 사진도 위치를 찾지 않고 바로 보낸다 (0ms)')

# 프롬프트 문구
pt = func_src(html, 'aiTravelPhotoPrompt')
check('prompt_short', 'in 2 to 3 short lines (at most 3 sentences)' in pt, '핵심만 2~3줄(최대 3문장)')
check('prompt_no_preamble', 'No greeting, no introduction' in pt, '인사·서론 없이')
check('prompt_no_8sent', 'Write at least 8 sentences' not in pt, 'v152 의 8문장 지시 없음')
check('prompt_live_first', "if(kind === 'live') s += '\\nLive camera view:" in pt, '라이브는 가운데 피사체부터')
check('prompt_map_kept', "s += '\\n\\n' + AI_MAP_INSTRUCTION;" in pt, '지도 한 줄은 그대로')

rf = func_src(html, 'v152ReceiptPrompt')
check('receipt_expense_line', '[EXPENSE: shop | cur | amount | items]' in rf, '영수증은 [EXPENSE: …] 한 줄')
check('receipt_no_json', 'JSON object' not in rf, '영수증도 JSON 울타리를 걷어냈다')
check('menu_prompt_tag', "' First line exactly: [MENU]'" in html, '메뉴판은 [MENU] 줄 형식')
check('menu_tok', 'callAiProvider(prompt, photo, { maxTokens: AI_MENU_MAX_TOKENS })' in html, '메뉴판 550 토큰')
check('menu_no_1500', 'maxTokens:1500' not in html, 'v152 의 1500 토큰 없음')

# ======================================================================
# ③ 실제 동작 — quickjs 에 블록을 그대로 넣어 돌린다
# ======================================================================
HARNESS = r'''
/* ==== v164 시험 도우미 — 이 시험은 화면 언어 사전(V160_T)을 넣지 않는다.
   실제 코드와 같은 폴백으로 한국어 기본값을 그대로 돌려준다 (v160T 가 있으면 그걸 쓴다) ==== */
function v164T(k, d){ try{ if(typeof v160T === 'function') return v160T(k, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164F(k, v, d){ try{ if(typeof v160F === 'function') return v160F(k, v, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164Online(){ return true; }
function v164OfflineText(){ return v164T('netOffline', '인터넷 연결을 확인해 주세요'); }
function v164OfflineToast(){ return v164OfflineText(); }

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
  P.prototype.catch = function(err){ return this.then(null, err); };
  P.resolve = function(v){ if(v instanceof P) return v; return new P(function(ok){ ok(v); }); };
  P.reject = function(e){ return new P(function(ok, fail){ fail(e); }); };
  return P;
})();

/* ---------- 손으로 돌리는 타이머 ---------- */
var __timeouts = [];
function setTimeout(fn, ms){ __timeouts.push(fn); return __timeouts.length; }
function __flush(){ var l = __timeouts.slice(); __timeouts = []; for(var i = 0; i < l.length; i++) l[i](); }

/* ---------- 가짜 사진·캔버스 ---------- */
var __jpeg = [], __imgW = 2000, __imgH = 1500, __payload = 'A';
var __els = {};
function mk(id){
  return { id:id, hidden:false, textContent:'', value:'', dataset:{}, style:{}, attrs:{},
           videoWidth:0, videoHeight:0, srcObject:null,
           setAttribute:function(k,v){ this.attrs[k]=String(v); },
           getAttribute:function(k){ return this.attrs[k]; },
           addEventListener:function(){}, play:function(){ return { catch:function(){} }; },
           classList:{ contains:function(){ return true; }, add:function(){}, remove:function(){} } };
}
function $(id){ return __els[id] || null; }
function el(id, o){ var e = mk(id); for(var k in (o||{})) e[k] = o[k]; __els[id] = e; return e; }
var document = {
  body: mk('__body'),
  getElementById: function(id){ return __els[id] || null; },
  createElement: function(tag){
    var e = mk('__c' + Math.random());
    if(tag === 'canvas'){
      e.getContext = function(){ return { drawImage:function(){}, translate:function(){}, rotate:function(){} }; };
      e.toDataURL = function(t, q){ __jpeg.push({ w:e.width, h:e.height, q:q, t:t }); return 'data:image/jpeg;base64,' + __payload; };
    }
    return e;
  }
};
var URL = { createObjectURL:function(){ return 'blob:fake'; }, revokeObjectURL:function(){} };
var Image = function(){
  var self = this;
  self.naturalWidth = __imgW; self.naturalHeight = __imgH;
  Object.defineProperty(self, 'src', { set:function(){ if(self.onload) self.onload(); } });
};

/* ---------- 앱 바깥 것 흉내 ---------- */
var uiLang = 'ko';
var toasts = [];
function toast(m){ toasts.push(String(m)); return String(m); }
var AI_PACKS = { ko:{ thinking:'🤖 AI가 생각하고 있어요…' }, en:{ thinking:'Thinking…' } };
var AI_MAP_INSTRUCTION = '\n\nAt the very end add one line: [MAP: search words].';
var speaking = false;
var aiLiveStream = null;
var aiPhotoB64 = '';
var aiThumb = null;
var aiAns = el('aiAns');
var input = { value:'' };
var out = { classList:{ contains:function(){ return true; } }, textContent:'' };
var __calls = [];
function callAiProvider(prompt, img, opts){
  __calls.push({ prompt:String(prompt || ''), img:img, opts:opts || null });
  return { then:function(cb){ try{ cb('답'); }catch(e){} return { catch:function(){} }; }, catch:function(){} };
}
function getAiProvider(){ return 'gemini'; }
function getAiKey(){ return 'AIzaTESTKEY123'; }
function aiHasKey(){ return true; }
function aiShowSettings(){}
function langDisplayName(c){ return (c === 'ko') ? 'Korean' : 'English'; }
function stopSpeak(){}
function speakText(){}
function plainForDisplay(s){ return String(s == null ? '' : s); }
function aiExtractMapTag(s){ return { text:String(s == null ? '' : s), query:'' }; }
function paintAiMapBtn(){}
function aiRingShow(){} function aiRingDone(){} function aiRingHide(){}
function photoFullVisible(){ return false; }
function liveFullVisible(){ return false; }
function aiB64Of(u){ var s = String(u == null ? '' : u), i = s.indexOf(','); return i >= 0 ? s.slice(i + 1) : s; }
'''

JS = '\n'.join([
    HARNESS,
    FAST,
    FIT,
    func_src(html, 'resizePhoto'),
    func_src(html, 'liveFullVideoEl'),
    func_src(html, 'captureAiLiveFrame'),
    func_src(html, 'aiTravelPhotoPrompt'),
    func_src(html, 'askAi'),
    func_src(html, 'menuParseLines'),
    func_src(html, 'menuParseJson'),
    r'''
var r = {};

/* ---- 크기 고르기 ---- */
var fast = aiPhotoResizeOpts(false), menu = aiPhotoResizeOpts(true);
r.fast_dim = fast.maxDim; r.fast_q = fast.quality; r.fast_chars = fast.maxChars;
r.menu_dim = menu.maxDim; r.menu_q = menu.quality; r.menu_chars = menu.maxChars;

/* ---- 사진 줄이기 (2000×1500 → 560×420 · 0.65) ---- */
__jpeg = []; __payload = 'A'.repeat(1000);
var res = null;
resizePhoto({ name:'a.jpg' }, 0, aiPhotoResizeOpts(false)).then(function(x){ res = x; });
r.resize_w = res ? res.w : 0; r.resize_h = res ? res.h : 0;
r.resize_q = __jpeg.length ? __jpeg[0].q : null;
r.resize_b64 = aiB64Of(res ? res.dataUrl : '').length;

/* ---- 메뉴판 줄이기 (같은 사진 → 800×600 · 0.72) ---- */
__jpeg = [];
var res2 = null;
resizePhoto({ name:'m.jpg' }, 0, aiPhotoResizeOpts(true)).then(function(x){ res2 = x; });
r.menu_w = res2 ? res2.w : 0; r.menu_h = res2 ? res2.h : 0;
r.menu_q = __jpeg.length ? __jpeg[0].q : null;

/* ---- 라이브 프레임 (1920×1080 → 560×315 · 0.65) ---- */
__jpeg = [];
var vid = el('aiLiveVideo', { videoWidth:1920, videoHeight:1080 });
r.live_ok = captureAiLiveFrame();
r.live_w = __jpeg.length ? __jpeg[0].w : 0;
r.live_h = __jpeg.length ? __jpeg[0].h : 0;
r.live_q = __jpeg.length ? __jpeg[0].q : null;

/* ---- askAi 가 넘기는 답 길이 상한 ---- */
function askOnce(o){ __calls = []; askAi('', o); return __calls.length ? __calls[0] : null; }
var cPhoto = askOnce({ photo:true, kind:'photo' });
var cLive  = askOnce({ photo:true, kind:'live' });
var cMenu  = askOnce({ photo:true, kind:'menu' });
var cRcpt  = askOnce({ photo:true, kind:'receipt' });
__calls = []; askAi('여기서 뭐 먹지?', {});
var cAsk = __calls.length ? __calls[0] : null;
r.tok_photo = cPhoto && cPhoto.opts ? cPhoto.opts.maxTokens : null;
r.tok_live  = cLive && cLive.opts ? cLive.opts.maxTokens : null;
r.tok_menu  = cMenu && cMenu.opts ? cMenu.opts.maxTokens : null;
r.tok_rcpt  = cRcpt && cRcpt.opts ? cRcpt.opts.maxTokens : null;
r.tok_ask   = cAsk && cAsk.opts ? cAsk.opts.maxTokens : null;
r.photo_prompt = cPhoto ? cPhoto.prompt : '';
r.live_prompt  = cLive ? cLive.prompt : '';
r.photo_has_map = cPhoto ? (cPhoto.prompt.indexOf('[MAP:') >= 0) : false;

/* ---- 메뉴 [MENU] 줄 형식 파싱 (JSON 답도 그대로 받는다) ---- */
var lines = '[MENU]\n팟타이|볶음 쌀국수|80\n톰얌꿍 | 새콤한 새우 수프 | 120\n가짜 메뉴\n[MAP: 방콕 실롬]';
var it1 = menuParseJson(lines);
r.menu_lines = it1.length;
r.menu_first = it1.length ? (it1[0].native + '/' + it1[0].ko + '/' + it1[0].price) : '';
r.menu_second = it1.length > 1 ? (it1[1].native + '/' + it1[1].price) : '';
r.menu_third_qty = it1.length > 2 ? it1[2].qty : null;
var it2 = menuParseJson('[{"native":"팟타이","ko":"볶음 쌀국수","price":"80"}]');
r.menu_json = it2.length === 1 ? it2[0].native : '';

JSON.stringify(r);
''',
])

ctx = quickjs.Context()
res = json.loads(ctx.eval(JS))

print('\n[③ 실제 동작]')
check('run_fast_opts', res['fast_dim'] == 560 and abs(res['fast_q'] - 0.65) < 1e-9 and res['fast_chars'] == 160000,
      '560px · 0.65 · 16만 자')
check('run_menu_opts', res['menu_dim'] == 800 and abs(res['menu_q'] - 0.72) < 1e-9 and res['menu_chars'] == 220000,
      '800px · 0.72 · 22만 자')
check('run_resize_w', res['resize_w'] == 560 and res['resize_h'] == 420, '2000×1500 → %s×%s' % (res['resize_w'], res['resize_h']))
check('run_resize_q', res['resize_q'] is not None and abs(res['resize_q'] - 0.65) < 1e-9, 'toDataURL quality %s' % res['resize_q'])
check('run_menu_w', res['menu_w'] == 800 and res['menu_h'] == 600, '메뉴판은 %s×%s' % (res['menu_w'], res['menu_h']))
check('run_menu_q', res['menu_q'] is not None and abs(res['menu_q'] - 0.72) < 1e-9, '메뉴판 quality %s' % res['menu_q'])
check('run_live_ok', res['live_ok'] is True, '라이브 한 장 캡처')
check('run_live_w', res['live_w'] == 560 and res['live_h'] == 315, '1920×1080 → %s×%s' % (res['live_w'], res['live_h']))
check('run_live_q', res['live_q'] is not None and abs(res['live_q'] - 0.65) < 1e-9, '라이브 quality %s' % res['live_q'])
check('run_tok_photo', res['tok_photo'] == 320, '사진 설명 maxTokens %s' % res['tok_photo'])
check('run_tok_live', res['tok_live'] == 320, '라이브 설명 maxTokens %s' % res['tok_live'])
check('run_tok_menu', res['tok_menu'] == 550, '메뉴판 maxTokens %s' % res['tok_menu'])
check('run_tok_rcpt', res['tok_rcpt'] == 550, '영수증 maxTokens %s' % res['tok_rcpt'])
check('run_tok_ask', res['tok_ask'] == 360, '추가 질문 maxTokens %s' % res['tok_ask'])
check('run_photo_prompt', '2 to 3 short lines' in (res['photo_prompt'] or '')
      and 'Current location' not in (res['photo_prompt'] or ''), '사진 프롬프트 = 2~3줄 · 위치 없음 (v155)')
check('run_photo_map', res['photo_has_map'] is True, '지도 한 줄도 남아 있다')
check('run_live_prompt', 'Live camera view' in (res['live_prompt'] or ''), '라이브는 피사체부터')
check('run_menu_lines', res['menu_lines'] == 2, '[MENU] 줄 형식 %s개' % res['menu_lines'])
check('run_menu_first', res['menu_first'] == '팟타이/볶음 쌀국수/80', '%s' % res['menu_first'])
check('run_menu_second', res['menu_second'] == '톰얌꿍/120', '%s (공백 정리 · [MAP] 줄은 건너뛴다)' % res['menu_second'])
check('run_menu_json', res['menu_json'] == '팟타이', 'JSON 답도 그대로 받는다')

# ======================================================================
# ④ 버전 · 파일 · 문법
# ======================================================================
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 155')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.5.5')
check('ver_footer', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.5.3')
check('same_asset', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read(),
      'index.html == assets/index.html')
scripts = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
bad = 0
for b in scripts:
    try:
        esprima.parseScript(b)
    except Exception:
        bad += 1
check('esprima', bad == 0, '스크립트 %d블록 문법 통과' % len(scripts))

print('')
if fails:
    print('실패 %d / %d — %s' % (len(fails), checks[0], ', '.join(fails)))
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
