# -*- coding: utf-8 -*-
"""v145 검사 — 🎥 라이브 전체화면 카메라(바탕 없는 흰 글씨) + 🧳 여행 비서 전체화면

준 요청(2026-12-16)
  ① "라이브 실행하면 카메라가 전체화면으로 바뀌었으면 좋겠어. 맨 아래 이 화면 설명해 주게 버튼 넣고,
     글 설명은 카메라 화면 위에 바탕색 없이 흰색으로 나타낼 수 있을까?"
  ② "우리 이거(여행 비서) 전체화면으로 변경하기로 했지 참" / "이건 사진 찍기 해서 안내되는 건데 스크롤 기능 있어야겠다"
     / "설명 중에 맨 아래 음성 질문하기·글씨로 질문하기가 묻혀서 사용하기가 힘들어 스크롤하면 올라가게 만들어 줄래?"

검사
  ① 🎥 라이브 = #aiModal 의 작은 박스가 아니라 100vw × 100dvh 전체화면(#liveFullModal · z-index 1350 · #000),
     영상은 object-fit:cover 로 화면을 꽉 채운다 (마크업은 #aiModal 바깥)
  ② 설명 글 — 배경·박스 없이 투명(background:transparent) · 흰 글씨(#fff) · 검은 그림자(text-shadow)
       · 위아래 스크롤(overflow-y:auto) · 설명이 없으면 안내 한 줄만
  ③ 맨 아래 줄 — 👀 이 화면 설명 · 🔊 다시 듣기 · 🔇 멈추기 · ✕ 끄기 (반투명 최소 배경)
  ④ 동작 — 🎥 라이브를 누르면 전체화면이 열리고 옛 작은 박스는 숨는다
       · 👀 이 화면 설명 = 지금 프레임 캡처 → AI 설명 요청(kind live) → 흰 글씨로 표시
       · 🔊 다시 듣기 = 그 글을 읽는다 · 🔇 멈추기 = 읽기를 멈춘다
       · ✕ 끄기 = 카메라 스트림을 정리하고 닫아 여행 비서(#aiModal)로 돌아간다
       · 권한을 거절하면 전체화면은 열리지 않고 안내만
  ⑤ 🧳 여행 비서(#aiModal) 전체화면 — width 100vw · max-width none · height/max-height 100dvh · 모서리 0 · 여백 0
       · 안쪽 .procard 도 전체화면 + overflow-y:auto · 아래 여백 padding-bottom:max(56px, env(safe-area-inset-bottom) + 40px)
       · #aiModal[hidden]{display:none} (전체화면 규칙이 hidden 을 이기지 않게)
  ⑥ 버전 145 / 1.4.5 · 하단 표기 · index.html == assets/index.html · esprima 문법

  python3 tests/live_fullscreen_v145.py [index.html 경로]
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
gradle = open(GRADLE, encoding='utf-8').read()

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-26s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-26s %s' % (name, detail))


print('v145 검사 —', path)

CSS_START = '/* ==== v145 live fullscreen css ===='
CSS_END = '/* ==== /v145 live fullscreen css ==== */'
JS_START = '/* ==== v145 live fullscreen — tests/live_fullscreen_v145.py'
JS_END = '/* ==== /v145 live fullscreen ==== */'
MK_START = '<!-- ==== v145 🎥 라이브 전체화면 카메라'
MK_END = '<!-- ==== /v145 🎥 라이브 전체화면 ==== -->'

CSS = html[html.index(CSS_START):html.index(CSS_END)]
JSB = html[html.index(JS_START):html.index(JS_END)]
# v147: 라이브 프레임 캡처가 쓰는 사진 축소·진행 동그라미 블록 (index.html 에서 v145 블록보다 먼저 정의된다)
PHT = html[html.index('/* ==== v147 photo-fit'):html.index('/* ==== /v147 photo-fit ==== */')]
RING = html[html.index('/* ==== v147 ai-ring'):html.index('/* ==== /v147 ai-ring ==== */')]
FAST = html[html.index('/* ==== v153 fast-ai'):html.index('/* ==== /v153 fast-ai ==== */')]
MK = html[html.index(MK_START):html.index(MK_END)]
AI_OPEN = html.index('<div class="promodal" id="aiModal" hidden>')

# =====================================================================
# ① 마크업 — 화면 전체를 채우는 라이브 창
# =====================================================================
check('mk_modal', '<div id="liveFullModal" hidden>' in MK, '#liveFullModal (숨김으로 시작)')
check('mk_outside_ai', html.index('<div id="liveFullModal" hidden>') < AI_OPEN,
      '#aiModal 바깥에 따로 선다 (작은 박스에 갇히지 않는다)')
check('mk_video', '<video id="liveFullVideo" autoplay playsinline muted></video>' in MK,
      '카메라 영상 (#liveFullVideo)')
check('mk_scroll', 'id="liveFullScroll"' in MK, '설명이 올라가는 스크롤 영역')
check('mk_hint', 'id="liveFullHint"' in MK, '설명 전 안내 한 줄')
check('mk_text_hidden', '<p id="liveFullText" hidden></p>' in MK, '설명 글 (처음엔 숨김)')
check('mk_bar', 'id="liveFullBar"' in MK, '맨 아래 버튼 줄')
check('mk_btn_explain', 'id="liveFullExplainBtn">👀 이 화면 설명</button>' in MK, '👀 이 화면 설명')
check('mk_btn_speak', 'id="liveFullSpeakBtn">🔊 다시 듣기</button>' in MK, '🔊 다시 듣기')
check('mk_btn_stop', 'id="liveFullStopBtn">🔇 멈추기</button>' in MK, '🔇 멈추기')
check('mk_btn_close', 'id="liveFullCloseBtn">✕ 끄기</button>' in MK, '✕ 끄기')
check('mk_btn_order', MK.index('liveFullExplainBtn') < MK.index('liveFullSpeakBtn')
      < MK.index('liveFullStopBtn') < MK.index('liveFullCloseBtn'),
      '이 화면 설명 → 다시 듣기 → 멈추기 → 끄기 순서')
check('mk_bar_outside_scroll', '</div>\n  <div id="liveFullBar">' in MK,
      '버튼 줄은 스크롤 영역 밖에 고정')

# =====================================================================
# ② CSS — 전체화면 · object-fit:cover · 배경 없는 흰 글씨
# =====================================================================
check('css_fixed', '#liveFullModal{position:fixed;inset:0;' in CSS, '화면에 고정 (inset:0)')
check('css_full_w', 'width:100vw' in CSS, '폭 100vw — 화면 꽉')
check('css_full_h', 'height:100dvh' in CSS, '높이 100dvh — 주소창까지 꽉')
check('css_zindex', 'z-index:1350' in CSS, '#aiModal(90) 위 · 전체화면 메뉴판(1300) 위')
check('css_bg_black', 'background:#000' in CSS, '카메라 바탕 검정')
check('css_video_cover', '#liveFullVideo{position:absolute;inset:0;width:100%;height:100%;object-fit:cover' in CSS,
      '영상이 화면을 꽉 채운다 (object-fit:cover)')
check('css_scroll_area', '#liveFullScroll{position:relative;flex:1 1 auto;min-height:0;overflow-y:auto' in CSS,
      '설명 영역만 위아래 스크롤')
check('css_scroll_transparent', 'background:transparent' in CSS.split('#liveFullScroll{')[1][:260],
      '스크롤 영역도 바탕색 없음')
check('css_text_transparent', '#liveFullText{margin:0;background:transparent;color:#fff' in CSS,
      '설명 글 = 바탕 없이 흰 글씨')
check('css_text_shadow', 'text-shadow:0 1px 3px rgba(0,0,0,.95),0 0 8px rgba(0,0,0,.85)' in CSS,
      '선명한 검은 그림자 (밝은 곳에서도 읽히게)')
check('css_text_nowrap', 'white-space:pre-wrap' in CSS, '줄바꿈은 그대로 살린다')
check('css_hint', '#liveFullHint{margin:0;background:transparent;color:#fff' in CSS, '안내 한 줄도 같은 흰 글씨')
check('css_text_hidden', '#liveFullText[hidden]{display:none}' in CSS and '#liveFullHint[hidden]{display:none}' in CSS,
      '설명이 없으면 안내 / 있으면 설명만')
check('css_bar_bottom', '#liveFullBar{position:relative;flex:0 0 auto' in CSS, '버튼 줄은 맨 아래 붙박이')
check('css_bar_light', 'background:rgba(0,0,0,.42)' in CSS, '버튼 줄만 반투명 최소 배경')
check('css_bar_safe', 'calc(8px + env(safe-area-inset-bottom))' in CSS, '아래 안전 여백(제스처 바)')
check('css_explain_big', '#liveFullExplainBtn{min-height:56px' in CSS, '👀 이 화면 설명은 크게 56px')
check('css_btn_48', '#liveFullBar button{flex:1 1 0;min-width:0;min-height:48px' in CSS, '아래 버튼 48px')

# =====================================================================
# ③ CSS — 🧳 여행 비서 전체화면 + 하단 스크롤 여백
# =====================================================================
check('ai_full_w', '#aiModal{width:100vw;max-width:none;' in CSS, '#aiModal 폭 100vw · max-width 없음')
check('ai_full_h', 'height:100vh;height:100dvh;max-height:100dvh' in CSS, '#aiModal 높이 100dvh')
check('ai_no_round', 'margin:0;padding:0;border-radius:0' in CSS, '#aiModal 여백·모서리 0')
check('ai_card_full', '#aiModal .procard{width:100vw;max-width:none;height:100vh;height:100dvh;max-height:100dvh' in CSS,
      '안쪽 카드도 화면 전체')
check('ai_card_no_round', 'margin:0;border-radius:0;border:0;box-shadow:none' in CSS, '카드 모서리·테두리 없음')
check('ai_card_scroll', 'overflow-y:auto;-webkit-overflow-scrolling:touch' in CSS, '안에서 위아래 스크롤')
check('ai_hidden', '#aiModal[hidden]{display:none}' in CSS, '전체화면 규칙이 hidden 을 이기지 않게')

m = re.search(r'padding-bottom:max\((\d+)px, env\(safe-area-inset-bottom\) \+ (\d+)px\)', CSS)
pad = int(m.group(1)) if m else 0
check('ai_pad_56', pad >= 56, '맨 아래 여백 %spx (>= 56px · 음성·글씨 질문 줄이 내비게이션 바에 안 묻히게)' % pad)
check('ai_pad_safe', bool(m) and int(m.group(2)) >= 40, '안전 여백 %s px' % (m.group(2) if m else '-'))

# =====================================================================
# ④ 동작 — quickjs 로 그대로 실행
# =====================================================================
HARNESS = r'''
/* ==== v164 시험 도우미 — 이 시험은 화면 언어 사전(V160_T)을 넣지 않는다.
   실제 코드와 같은 폴백으로 한국어 기본값을 그대로 돌려준다 (v160T 가 있으면 그걸 쓴다) ==== */
function v164T(k, d){ try{ if(typeof v160T === 'function') return v160T(k, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164F(k, v, d){ try{ if(typeof v160F === 'function') return v160F(k, v, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164Online(){ return true; }
function v164OfflineText(){ return v164T('netOffline', '인터넷 연결을 확인해 주세요'); }
function v164OfflineToast(){ return v164OfflineText(); }

/* ---------- 가짜 DOM ---------- */
var __els = {}, __made = 0, __drawn = 0;
function mk(id){
  var e = {
    id: id, hidden: false, textContent: '', value: '', className: '', style: {}, attrs: {}, clicks: {},
    scrollTop: 0, videoWidth: 0, videoHeight: 0, srcObject: null,
    classList: {
      _s: {},
      add: function(c){ this._s[c] = 1; },
      remove: function(c){ delete this._s[c]; },
      contains: function(c){ return !!this._s[c]; }
    },
    setAttribute: function(k, v){ this.attrs[k] = String(v); },
    getAttribute: function(k){ return this.attrs[k]; },
    addEventListener: function(t, fn){ (this.clicks[t] = this.clicks[t] || []).push(fn); },
    fire: function(t){ var l = this.clicks[t] || []; for(var i = 0; i < l.length; i++){ l[i].call(this, { target: this }); } },
    click: function(){ this.fire('click'); },
    play: function(){ return { catch: function(){} }; },
    focus: function(){}, scrollIntoView: function(){}
  };
  __els[id] = e;
  return e;
}
var document = {
  body: mk('__body'),
  getElementById: function(id){ return __els[id] || null; },
  createElement: function(tag){
    __made++;
    var e = mk('__c' + __made);
    e.tag = tag;
    if(tag === 'canvas'){
      e.width = 0; e.height = 0;
      e.getContext = function(){ return { drawImage: function(){ __drawn++; } }; };
      e.toDataURL = function(){ return 'data:image/jpeg;base64,FRAME'; };
    }
    return e;
  }
};
function $(id){ return document.getElementById(id); }

/* ---------- 앱 바깥 변수·함수 흉내 ---------- */
var uiLang = 'ko';
var AI_PACKS = { ko:{ thinking:'🤖 AI가 생각하고 있어요…' }, en:{ thinking:'Thinking…' } };
var toasts = [];
function toast(m){ toasts.push(String(m)); return String(m); }
var __spoke = [], __stoppedOnce = false;
function speakText(t, c){ __spoke.push(String(t) + '|' + String(c)); }
function stopSpeak(){ __stoppedOnce = true; }
var __asked = [];
function askAi(q, o){ __asked.push({ q: q, o: o || {} }); return true; }
function aiEnsureLocation(){ return { then: function(cb){ cb(''); return { catch: function(){} }; } }; }
function paintAiMapBtn(){}

/* ---------- 화면 요소 ---------- */
var IDS = ['liveFullModal','liveFullVideo','liveFullScroll','liveFullHint','liveFullText','liveFullBar',
  'liveFullRow','liveFullExplainBtn','liveFullSpeakBtn','liveFullStopBtn','liveFullCloseBtn',
  'aiLiveBtn','aiLiveStopBtn','aiLiveExplainBtn','aiLiveVideo','aiLiveBox','aiModal','aiResultBox',
  'aiLangSel','aiAns','aiThumb'];
for(var mi = 0; mi < IDS.length; mi++) mk(IDS[mi]);
__els['liveFullModal'].hidden = true;
__els['liveFullText'].hidden = true;
__els['aiLiveBox'].hidden = true;
__els['aiModal'].hidden = false;            /* 여행 비서가 열린 채로 🎥 라이브를 누르는 상황 */
__els['aiResultBox'].hidden = true;
__els['aiLiveVideo'].hidden = true;
__els['liveFullVideo'].videoWidth = 640;
__els['liveFullVideo'].videoHeight = 480;

/* ---------- 카메라 ---------- */
var __trackStops = 0, __gumFail = false, __gumStream = null;
function makeStream(){
  return { getTracks: function(){ return [{ stop: function(){ __trackStops++; } }]; } };
}
var navigator = {
  mediaDevices: {
    getUserMedia: function(){
      return {
        then: function(ok){
          if(!__gumFail){
            __gumStream = makeStream();
            ok(__gumStream);
            return { catch: function(){} };
          }
          return { catch: function(er){ er(new Error('denied')); } };
        }
      };
    }
  }
};
var aiThumb = __els['aiThumb'], aiLiveStream = null, aiPhotoB64 = '';

var r = {};
function t(k, v){ r[k] = v; }
'''

TESTS = r'''
/* ==================== ① 🎥 라이브 = 화면 전체 ==================== */
t('before_hidden', __els['liveFullModal'].hidden === true);
__els['aiLiveBtn'].click();
t('open_shown', __els['liveFullModal'].hidden === false);
t('body_class', document.body.classList.contains('liveFullOpen'));
t('old_box_hidden', __els['aiLiveBox'].hidden === true);
t('video_stream', __els['liveFullVideo'].srcObject === __gumStream);
t('hint_visible', __els['liveFullHint'].hidden === false);
t('text_blank', __els['liveFullText'].hidden === true && __els['liveFullText'].textContent === '');
t('scroll_top', __els['liveFullScroll'].scrollTop === 0);
t('ai_still_open', __els['aiModal'].hidden === false);      /* 여행 비서는 뒤에 그대로 */

/* ==================== ② 👀 이 화면 설명 ==================== */
toasts.length = 0;
__els['liveFullExplainBtn'].click();
t('explain_calls', __asked.length);
t('explain_kind', __asked[0] ? __asked[0].o.kind : '');
t('explain_photo', __asked[0] ? (__asked[0].o.photo === true) : false);
t('explain_q', __asked[0] ? __asked[0].q : 'x');
t('frame_captured', aiPhotoB64 === 'FRAME');
t('frame_drawn', __drawn);
t('result_shown', __els['aiResultBox'].hidden === false);
t('thinking_text', __els['liveFullText'].textContent);
t('thinking_on_screen', __els['liveFullText'].hidden === false && __els['liveFullHint'].hidden === true);

/* ==================== ③ 설명은 카메라 위 흰 글씨 ==================== */
__els['liveFullScroll'].scrollTop = 120;               /* 스크롤을 내려 둔 상태에서 새 설명 */
liveFullSetText('똠얌꿍 국수 가게예요\n한 그릇 80밧이고, 새벽까지 해요');
t('ans_text', __els['liveFullText'].textContent);
t('ans_shown', __els['liveFullText'].hidden === false && __els['liveFullHint'].hidden === true);
t('ans_scroll_top', __els['liveFullScroll'].scrollTop === 0);

/* ==================== ④ 🔊 다시 듣기 · 🔇 멈추기 ==================== */
__spoke.length = 0; __stoppedOnce = false;
__els['liveFullSpeakBtn'].click();
t('speak_text', __spoke[0] || '');
t('speak_restart', __stoppedOnce === true);            /* 읽던 목소리를 끊고 처음부터 */
__stoppedOnce = false; toasts.length = 0;
__els['liveFullStopBtn'].click();
t('stop_speech', __stoppedOnce === true);
t('stop_toast', toasts[toasts.length - 1] || '');

/* ==================== ⑤ ✕ 끄기 = 여행 비서로 ==================== */
__trackStops = 0; toasts.length = 0; __stoppedOnce = false;
__els['liveFullCloseBtn'].click();
t('close_hidden', __els['liveFullModal'].hidden === true);
t('close_tracks', __trackStops);
t('close_speech', __stoppedOnce === true);
t('close_stream', __els['liveFullVideo'].srcObject === null);
t('close_body_class', document.body.classList.contains('liveFullOpen') === false);
t('close_back_ai', __els['aiModal'].hidden === false);
t('close_text_gone', __els['liveFullText'].hidden === true && __els['liveFullHint'].hidden === false);
t('close_toast', toasts[toasts.length - 1] || '');

/* ==================== ⑥ 다시 켜면 처음부터 (설명은 비어 있다) ==================== */
__els['aiLiveBtn'].click();
t('again_open', __els['liveFullModal'].hidden === false);
t('again_blank', __els['liveFullText'].hidden === true && __els['liveFullHint'].hidden === false);
__els['aiLiveStopBtn'].click();                          /* 옛 작은 박스의 끄기도 같은 정리 */
t('old_stop_closes', __els['liveFullModal'].hidden === true);

/* ==================== ⑦ 권한을 거절하면 창은 열리지 않는다 ==================== */
__gumFail = true; toasts.length = 0;
__els['aiLiveBtn'].click();
t('denied_hidden', __els['liveFullModal'].hidden === true);
t('denied_toast', toasts[toasts.length - 1] || '');
__gumFail = false;
'''

ctx = quickjs.Context()
ctx.eval(HARNESS)
ctx.eval(FAST)                          # v153: aiPlaceSoon · AI_FAST_PHOTO_* (라이브도 위치를 1.2초만 기다린다)
ctx.eval(PHT)
ctx.eval(RING)
ctx.eval(JSB)
ctx.eval(TESTS)
res = json.loads(ctx.eval('JSON.stringify(r)'))

check('run_open', res['open_shown'] is True, '🎥 라이브를 누르면 전체화면 창이 열린다')
check('run_body_class', res['body_class'] is True, 'body.liveFullOpen')
check('run_old_box', res['old_box_hidden'] is True, '옛 작은 박스(#aiLiveBox)는 숨긴다')
check('run_video', res['video_stream'] is True, '영상이 전체화면 <video> 로 간다')
check('run_hint', res['hint_visible'] is True, '설명이 없을 땐 안내 한 줄만')
check('run_text_blank', res['text_blank'] is True, '설명 글은 비어 있고 숨김')
check('run_ai_open', res['ai_still_open'] is True, '여행 비서는 뒤에 그대로 (✕ 끄면 그 화면)')
check('run_explain_calls', res['explain_calls'] == 1, '👀 이 화면 설명 → AI 설명 요청 %s번' % res['explain_calls'])
check('run_explain_kind', res['explain_kind'] == 'live', 'kind=%s (라이브 설명 프롬프트)' % res['explain_kind'])
check('run_explain_photo', res['explain_photo'] is True, 'photo:true 로 사진 설명 길을 탄다')
check('run_explain_q', res['explain_q'] == '', '질문 없이 지금 화면만 (빈 질문)')
check('run_frame', res['frame_captured'] is True and res['frame_drawn'] >= 1,
      '지금 프레임을 캡처해 넘긴다 (drawImage %s번)' % res['frame_drawn'])
check('run_result_box', res['result_shown'] is True, '결과 상자도 함께 연다')
check('run_thinking', '생각' in (res['thinking_text'] or ''), '기다리는 동안 안내 (%s)' % res['thinking_text'])
check('run_thinking_on', res['thinking_on_screen'] is True, '그 안내도 카메라 위 흰 글씨로')
check('run_ans', '똠얌꿍' in (res['ans_text'] or ''), '설명이 흰 글씨로 올라온다')
check('run_ans_shown', res['ans_shown'] is True, '설명이 오면 안내 줄은 숨는다')
check('run_ans_scroll', res['ans_scroll_top'] is True, '새 설명은 맨 위부터 (읽기 좋게)')
check('run_speak', (res['speak_text'] or '').startswith('똠얌꿍 국수'), '🔊 다시 듣기 = 지금 설명을 읽는다')
check('run_speak_restart', res['speak_restart'] is True, '읽던 목소리는 끊고 처음부터')
check('run_stop', res['stop_speech'] is True, '🔇 멈추기 = 읽기를 멈춘다')
check('run_stop_toast', '멈' in (res['stop_toast'] or ''), res['stop_toast'])
check('run_close', res['close_hidden'] is True, '✕ 끄기 = 창이 닫힌다')
check('run_close_tracks', res['close_tracks'] == 1, '카메라 스트림도 정리 (%s개 track 정지)' % res['close_tracks'])
check('run_close_speech', res['close_speech'] is True, '읽던 설명 목소리도 멈춘다')
check('run_close_stream', res['close_stream'] is True, '영상도 비운다')
check('run_close_class', res['close_body_class'] is True, 'body 클래스도 정리')
check('run_close_ai', res['close_back_ai'] is True, '여행 비서(#aiModal)로 돌아간다')
check('run_close_text', res['close_text_gone'] is True, '설명 글은 지우고 안내만 남긴다')
check('run_close_toast', '라이브' in (res['close_toast'] or ''), res['close_toast'])
check('run_again', res['again_open'] is True and res['again_blank'] is True,
      '다시 켜면 설명은 비어 있고 안내부터')
check('run_old_stop', res['old_stop_closes'] is True, '어디서 꺼도 카메라가 정리된다')
check('run_denied', res['denied_hidden'] is True, '권한을 거절하면 전체화면은 열리지 않는다')
check('run_denied_toast', '권한' in (res['denied_toast'] or ''), res['denied_toast'])

# =====================================================================
# ⑤ 소스 배선 (정적)
# =====================================================================
check('src_open', 'liveFullOpen();                    // v145: 작은 박스 대신 화면 전체로' in JSB,
      '🎥 라이브(카메라 스트림이 오면) 전체화면으로')
check('src_capture_first', "var vid = liveFullVideoEl() || $('aiLiveVideo');" in JSB,
      '캡처도 전체화면 영상에서 먼저')
check('src_stop_closes', 'if(box) box.hidden = true;\n    liveFullClose();' in JSB,
      '스트림을 정리하면 창도 닫는다')
check('src_explain', "if($('liveFullExplainBtn')) $('liveFullExplainBtn').addEventListener('click', liveFullExplain);" in JSB,
      '👀 이 화면 설명 버튼 배선')
check('src_close_btn', "if($('liveFullCloseBtn')){" in JSB, '✕ 끄기 버튼 배선')
check('src_ask_think', 'if(typeof liveFullVisible === \'function\' && liveFullVisible()) liveFullThinking();' in html,
      'askAi 가 기다리는 동안 전체화면에도 안내')
check('src_ask_ans', 'liveFullVisible()) liveFullSetText(cleanAns ||' in html,
      'askAi 의 답이 카메라 위 흰 글씨로도')
# v164: 실패 문구도 화면 언어 사전(V160_T connFailed)을 거친다
check('src_ask_err', "liveFullSetText(v164T('connFailed', '연결에 실패했어요 · ') + aiErrorText(err));" in html,
      '연결 실패도 화면에 남긴다')

# =====================================================================
# ⑥ 버전 · 파일 동일 · 문법
# =====================================================================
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
