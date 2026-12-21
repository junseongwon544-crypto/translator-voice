# -*- coding: utf-8 -*-
"""v142 검사 — 🍽️ 메뉴 번역판 전체화면 · 큰 글씨

준 요청(2026-12-15 23:47)
  "메뉴 사진 찍으면 메뉴 번역판이 전체화면으로 보이면 좋을 것 같아 글씨가 넘 작아"

  (+ 같은 날 정정) "확대에서 전체화면 바뀐 글씨가 너무 커. 처음이 좋아"
     → 📺 전체화면(#bigShowModal) 글씨는 v138/v139 처음 크기(JB136.bigFontPx · 최대 64px)로 되돌린다
       (라벨 📺 전체화면 은 그대로) — 자세한 검사는 tests/cam_bigfont_v140.py 가 맡는다

검사
  ① 전체화면 — 메뉴 체크리스트가 #aiModal 의 작은 상자에 갇히지 않고 #menuFullModal 로
     100vw × 100dvh · 여백 최소 · 모서리 0 으로 열린다 (마크업은 #aiModal 바깥)
  ② 큰 글씨 CSS — 한국어 이름 20px 800 · 현지어 원문 15px · 가격 15px 900 (+ 모국 통화 어림)
     · 줄 터치 56px · 체크박스 26px · 수량 −/+ 44px · 아래 고정 줄 버튼 56px
  ③ 아래 고정 줄 — 📋 주문표 크게 보기 · 📷 다시 찍기 · ✕ 닫기
  ④ 동작 — 메뉴를 읽으면 큰 창이 열리고(처음엔 읽는 중 안내) · 첫 메뉴는 체크된 채로
     · 📋 주문표 크게 보기 = 📺 전체화면 주문표(#bigShowModal)로 전환
     · 📷 다시 찍기 = 사진을 비우고 카메라를 다시 연다
     · ✕ 닫기 = 창을 닫고 여행 비서(#aiModal)로 돌아간다 · 실패해도 창은 열려 있어 바로 다시 찍는다
  ⑤ 가격 — 현지 통화 그대로 + 모국 통화 어림값 두 줄
  ⑥ 버전 143 / 1.4.3 · 하단 표기 · index.html == assets/index.html · esprima 문법

  python3 tests/menu_fullscreen_v142.py [index.html 경로]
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


def grab(tag):
    start = html.index('/* ==== ' + tag)
    end = html.index('/* ==== /' + tag)
    end = html.index('*/', end) + 2
    return html[start:end]


print('v142 검사 —', path)

LOGIC = grab('v136 fx + menu logic')
WIRE = grab('v136 travel killer wiring')
V142 = html[html.index('/* ==== v142 menu fullscreen — tests'):html.index('/* ==== /v142 menu fullscreen ==== */')]
CSS = html[html.index('/* ==== v142 menu fullscreen css ===='):html.index('/* ==== /v142 menu fullscreen css ==== */')]

# =====================================================================
# ① 마크업 — 진짜 전체화면 창 · 아래 고정 줄 세 버튼
# =====================================================================
MODAL = html[html.index('<div id="menuFullModal" hidden>'):html.index('<!-- ==== /v142 🍽️ 메뉴 번역판 전체화면 ==== -->')]
AI_OPEN = html.index('<div class="promodal" id="aiModal" hidden>')

check('mk_modal', '<div id="menuFullModal" hidden>' in html, '#menuFullModal (숨김으로 시작)')
check('mk_outside_ai', html.index('<div id="menuFullModal" hidden>') < AI_OPEN,
      '#aiModal 바깥에 따로 선다 (작은 상자에 갇히지 않는다)')
check('mk_not_in_menu_box', MODAL.count('aiMenuBox') == 0, '작은 상자(#aiMenuBox)를 옮겨 담지 않았다')
check('mk_head', 'id="menuFullHead"' in MODAL and 'id="menuFullTitle"' in MODAL, '제목 줄')
check('mk_sub', 'id="menuFullSub"' in MODAL, '안내 줄')
check('mk_count', 'id="menuFullCount"' in MODAL, '읽은 메뉴 수 배지')
check('mk_scroll', 'id="menuFullScroll"' in MODAL, '가운데 스크롤 영역')
check('mk_list', 'id="menuFullList"' in MODAL, '큰 체크리스트')
check('mk_opts', 'id="menuFullOpts"' in MODAL, '큰 옵션 칩')
check('mk_note', 'id="menuFullNote"' in MODAL, '가격 안내')
check('mk_bar', 'id="menuFullBar"' in MODAL, '아래 고정 줄')
check('mk_btn_order', 'id="menuFullOrderBtn">📋 주문표 크게 보기</button>' in MODAL, '📋 주문표 크게 보기')
check('mk_btn_retake', 'id="menuFullRetakeBtn">📷 다시 찍기</button>' in MODAL, '📷 다시 찍기')
check('mk_btn_close', 'id="menuFullCloseBtn">✕ 닫기</button>' in MODAL, '✕ 닫기')
check('mk_bar_order_first', MODAL.index('menuFullOrderBtn') < MODAL.index('menuFullRetakeBtn')
      < MODAL.index('menuFullCloseBtn'), '주문표 → 다시 찍기 → 닫기 순서')
check('mk_bar_outside_scroll', MODAL.index('</div>\n  <div id="menuFullBar">') > 0,
      '아래 줄은 스크롤 영역 밖에 고정')

# =====================================================================
# ② CSS — 전체화면 · 큰 글씨 · 큰 터치 영역
# =====================================================================
check('css_fixed', '#menuFullModal{position:fixed;inset:0;' in CSS, '화면에 고정 (inset:0)')
check('css_full_w', 'width:100vw' in CSS, '폭 100vw — 화면 꽉')
check('css_full_h', 'height:100dvh' in CSS, '높이 100dvh — 주소창까지 꽉')
check('css_no_pad', 'padding:0;border-radius:0;' in CSS, '창 자체 여백·모서리 없음 (여백 최소)')
check('css_zindex', 'z-index:1300' in CSS, '#aiModal(90)·주문표(120) 위')
check('css_lift_bigshow', 'body.menuFullOpen #bigShowModal{z-index:1400}' in CSS,
      '이 창 위로 📺 전체화면 주문표가 온다')
check('css_column', 'display:flex;flex-direction:column' in CSS, '위·가운데·아래 세로 배치')
check('css_scroll_flex', '#menuFullScroll{flex:1 1 auto;min-height:0;overflow-y:auto' in CSS,
      '가운데만 스크롤 (아래 줄은 그대로)')
check('css_ko_20_800', '.mfrow .mfko{display:block;font-size:20px;font-weight:800' in CSS,
      '한국어 메뉴 이름 20px 800')
check('css_native_15', '.mfrow .mfnat{display:block;margin-top:2px;font-size:15px;font-weight:700' in CSS,
      '현지어 원문 15px 700')
check('css_price_15', '.mfrow .mfloc{font-size:15px;font-weight:900' in CSS, '가격(현지 통화) 15px 900')
check('css_price_home', '.mfrow .mfhome{font-size:14px;font-weight:700' in CSS, '모국 통화 어림값 14px')
check('css_row_56', '.mfrow{display:flex;align-items:center;gap:10px;min-height:56px' in CSS,
      '한 줄 터치 높이 56px')
check('css_checkbox_26', '.mfrow .mfk{flex:0 0 auto;width:26px;height:26px' in CSS, '체크박스 26px')
check('css_qty_44', '.mfqty button{width:44px;height:44px' in CSS, '수량 −/+ 44px')
check('css_opt_big', '#menuFullOpts button{min-height:48px' in CSS, '옵션 칩 48px')
check('css_bar_56', '#menuFullBar button{flex:1 1 0;min-width:0;min-height:56px' in CSS,
      '아래 고정 줄 버튼 56px')
check('css_bar_font', 'font-size:15px;font-weight:900' in CSS.split('#menuFullBar button{')[1][:400],
      '아래 버튼 글씨 15px 900')
check('css_order_color', '#menuFullOrderBtn{flex:1.5 1 0;' in CSS, '주문표 버튼이 가장 넓고 눈에 띈다')
check('css_safe_area', 'env(safe-area-inset-bottom)' in CSS, '아래 안전 여백(제스처 바)')
check('css_load_big', '.mfload{padding:34px 8px;text-align:center;font-size:18px' in CSS,
      '읽는 중·실패 안내도 큰 글씨')

# =====================================================================
# ③ 동작 — quickjs 로 그대로 실행
# =====================================================================
HARNESS = r'''
/* ---------- 가짜 DOM ---------- */
var __els = {};
function mk(id){
  var e = {
    id: id, hidden: false, textContent: '', className: '', value: '', placeholder: '',
    style: {}, dataset: {}, options: [], children: [], attrs: {}, clicks: {},
    classList: {
      _s: {},
      add: function(c){ this._s[c] = 1; },
      remove: function(c){ delete this._s[c]; },
      contains: function(c){ return !!this._s[c]; }
    },
    setAttribute: function(k, v){ this.attrs[k] = String(v); },
    getAttribute: function(k){ return this.attrs[k]; },
    appendChild: function(c){ this.children.push(c); if(c.tag === 'option') this.options.push(c); return c; },
    addEventListener: function(t, fn){ (this.clicks[t] = this.clicks[t] || []).push(fn); },
    fire: function(t){ var l = this.clicks[t] || []; for(var i = 0; i < l.length; i++){ l[i].call(this, { target: this }); } },
    click: function(){ this.fire('click'); },
    scrollIntoView: function(){ this.scrolled = true; },
    focus: function(){}
  };
  /* 실제 화면처럼 innerHTML = '' 이면 자식도 사라진다 */
  var _html = '';
  Object.defineProperty(e, 'innerHTML', {
    get: function(){ return _html; },
    set: function(v){ _html = String(v); if(_html === '') e.children = []; }
  });
  __els[id] = e;
  return e;
}
var __made = 0;
var __body = mk('__body');
var document = {
  body: __body,
  getElementById: function(id){ return __els[id] || null; },
  createElement: function(tag){ __made++; var e = mk('__made' + __made); e.tag = tag; e.checked = false; return e; }
};
var __mo = null;
function MutationObserver(cb){ this.observe = function(){}; __mo = cb; }
var __winEvents = {};
var window = {
  innerWidth: 360, innerHeight: 640,
  addEventListener: function(t, fn){ (__winEvents[t] = __winEvents[t] || []).push(fn); }
};
var __timers = 0;
function setTimeout(fn, ms){ __timers++; try{ fn(); }catch(e){} return __timers; }
function clearTimeout(){}
var localStorage = {
  store: {},
  getItem: function(k){ return Object.prototype.hasOwnProperty.call(this.store, k) ? this.store[k] : null; },
  setItem: function(k, v){ this.store[k] = String(v); },
  removeItem: function(k){ delete this.store[k]; }
};
var navigator = { onLine: false, geolocation: { getCurrentPosition: function(){} } };
var fetch = function(){ return { then: function(){ return this; }, catch: function(){ return this; } }; };

/* ---------- 앱 바깥 변수·함수 흉내 ---------- */
var uiLang = 'ko', sl = 'ko', tl = 'th', lastForeign = 'th';
var last = { q:'', text:'', to:'th' };
var out = mk('out'); out.classList.add('empty');
var input = mk('input');
var toasts = [];
function toast(m){ toasts.push(String(m)); return String(m); }
function langLabel(c){ return ({ ko:'한국어', th:'태국어', en:'영어', ja:'일본어', zh:'중국어', vi:'베트남어' })[c] || c; }
function findLangCode(c){ return c; }
function effectiveForeign(){ return tl; }
function resolvedTarget(f){ return tl; }
var lockedListen = false, which = null;
function clearMicLock(){ lockedListen = false; }
function stopListen(){}
function stopDialog(){}
function startLockedListen(w){ lockedListen = true; which = w; }
function paintCleanSettings(){}
function aiHasKey(){ return true; }
function aiLocked(){ return false; }
function aiConnectOpen(){}
function aiShowSettings(){}
var aiPhotoB64 = '';
var __aiReply = '', __albumClicks = 0, __camClicks = 0;
function callAiProvider(prompt, img, opts){
  var chain = {
    then: function(ok){ try{ ok(__aiReply); }catch(e){ __aiErr = e; } return chain; },
    catch: function(){ return chain; }
  };
  return chain;
}
function aiErrorText(e){ return 'err'; }
function langDisplayName(c, l){ return langLabel(c); }
function stopSpeak(){}
var __spoke = [];
function speakText(t, c){ __spoke.push(String(t) + '|' + String(c)); }

/* ---------- 화면 요소 ---------- */
var IDS = ['bigShowModal','bigShowStage','bigShowWrap','bigShowText','bigShowSrc','bigShowHint','bigShowBtn',
  'bigShowCloseBtn','bigLangRow','bigCtlRow','bigRotateBtn','bigSrcMicBtn','bigTgtMicBtn','micLockBtn','micLockBtn2',
  'fxBadge','setModal','setBtn','fxSection','fxTitle','fxHomeLab','fxLocalLab','fxHomeSel','fxLocalSel',
  'fxManualInput','fxManualSave','fxManualReset','fxRateNote',
  'aiModal','aiBtn','aiMainBox','aiResultBox','aiMenuOrderBtn','aiMenuBox','aiMenuHead','aiMenuList',
  'aiMenuOpts','aiMenuMakeBtn','aiMenuNote','aiAlbumInput','aiAlbumBtn','aiCamInput','aiCamBtn',
  'orderCardModal','orderCardCard','orderCardTitle','orderCardForeign','orderCardHome','orderCardTotal',
  'orderCardBigBtn','orderCardSpeakBtn','orderCardBackBtn','orderCardCloseBtn','aiAns',
  'menuFullModal','menuFullHead','menuFullHeadTx','menuFullTitle','menuFullSub','menuFullCount',
  'menuFullScroll','menuFullList','menuFullOpts','menuFullNote','menuFullBar',
  'menuFullOrderBtn','menuFullRetakeBtn','menuFullCloseBtn','aiThumb'];
for(var mi = 0; mi < IDS.length; mi++) mk(IDS[mi]);
__els['bigShowModal'].hidden = true;
__els['orderCardModal'].hidden = true;
__els['aiMenuBox'].hidden = true;
__els['aiModal'].hidden = false;                  /* 여행 비서가 열린 채로 메뉴판을 찍는 상황 */
__els['setModal'].hidden = true;
__els['fxBadge'].hidden = true;
__els['aiAlbumInput'].addEventListener('click', function(){ __albumClicks++; });
__els['aiCamInput'].addEventListener('click', function(){ __camClicks++; });

/* ---------- 큰 화면 상자의 실제 크기 흉내 ---------- */
__els['bigShowStage'].clientWidth = 360;
__els['bigShowStage'].clientHeight = 600;
Object.defineProperty(__els['bigShowText'], 'clientWidth', { get: function(){
  var w = parseFloat(__els['bigShowWrap'].style.width);
  return (w > 0) ? w : 340;
}});
var r = {};
function t(k, v){ r[k] = v; }
'''

TESTS = r'''
/* ==================== ① 메뉴를 읽기 시작하면 큰 창이 열린다 ==================== */
aiPhotoB64 = 'AAA';
__aiReply = '```json\n[{"native":"ต้มยำกุ้ง","ko":"똠얌꿍","price":"฿180"},'
          + '{"native":"ผัดไทย","ko":"팟타이","price":"120"}]';
v136MenuRun();
t('open_after_read', __els['menuFullModal'].hidden === false);
t('body_class', document.body.classList.contains('menuFullOpen'));
t('count', __els['menuFullCount'].textContent);
t('title', __els['menuFullTitle'].textContent);
t('btn_order_label', __els['menuFullOrderBtn'].textContent);
t('btn_retake_label', __els['menuFullRetakeBtn'].textContent);
t('btn_close_label', __els['menuFullCloseBtn'].textContent);
t('rows', __els['menuFullList'].children.length);
var row0 = __els['menuFullList'].children[0];
t('row_class', row0.className);
t('row_kids', row0.children.length);
t('row_check', row0.children[0].checked === true);
t('row_ko', row0.children[1].children[0].textContent);
t('row_native', row0.children[1].children[1].textContent);
t('row_price_local', row0.children[2].children[0].textContent);
t('row_price_home', row0.children[2].children.length > 1 ? row0.children[2].children[1].textContent : '');
t('row_qty', row0.children[3].children[1].textContent);
t('small_box_kept', __els['aiMenuBox'].hidden === false);        /* 여행 비서의 작은 목록도 그대로 */

/* ==================== ② 큰 창 안에서 체크 · 수량 · 옵션 ==================== */
var cb1 = __els['menuFullList'].children[1].children[0];
cb1.checked = true; cb1.fire('change');
t('check_kept', cb1.checked === true);
cb1.checked = false; cb1.fire('change');
t('uncheck_kept', cb1.checked === false);

var plus = row0.children[3].children[2];
plus.click();
t('qty_text', row0.children[3].children[1].textContent);
row0.children[3].children[0].click();
row0.children[3].children[0].click();
t('qty_floor', row0.children[3].children[1].textContent);
plus.click();

var optBtn = __els['menuFullOpts'].children[0];
t('opt_chips', __els['menuFullOpts'].children.length);
optBtn.click();
t('opt_on', optBtn.className === 'on');
t('opt_sync_small', __els['aiMenuOpts'].children[0].className === 'on');
optBtn.click();
t('opt_off', optBtn.className === '' && __els['aiMenuOpts'].children[0].className === '');

/* ==================== ③ 📋 주문표 크게 보기 = 📺 전체화면 주문표 ==================== */
__els['menuFullOrderBtn'].click();
t('order_bigshow', __els['bigShowModal'].hidden === false);
t('order_card_skipped', __els['orderCardModal'].hidden === true);
t('order_foreign', __els['bigShowText'].textContent);
t('order_home', __els['bigShowSrc'].textContent);
t('order_live_off', window.JB138.interim('src', '가로 채는 말'));
t('order_interim_quiet', __els['bigShowSrc'].textContent);
t('order_overlay_kept', __els['menuFullModal'].hidden === false);   /* 닫으면 메뉴판으로 돌아온다 */
t('order_body_class', document.body.classList.contains('menuFullOpen'));
__els['bigShowCloseBtn'].click();
t('order_back_to_menu', __els['menuFullModal'].hidden === false);

/* ==================== ④ ✕ 닫기 = 여행 비서로 ==================== */
__els['menuFullCloseBtn'].click();
t('close_hidden', __els['menuFullModal'].hidden === true);
t('close_body_class', document.body.classList.contains('menuFullOpen') === false);
t('close_ai_visible', __els['aiModal'].hidden === false);
t('close_keeps_items', __els['aiMenuList'].children.length);

/* ==================== ⑤ 📷 다시 찍기 = 사진 비우고 카메라 다시 ==================== */
__camClicks = 0; __albumClicks = 0; toasts.length = 0;
__els['menuFullRetakeBtn'].click();
t('retake_closed', __els['menuFullModal'].hidden === true);
t('retake_photo_cleared', aiPhotoB64 === '');
t('retake_items_cleared', __els['aiMenuList'].children.length === 0);
t('retake_cam', __camClicks === 1 && __albumClicks === 0);
t('retake_pending', v136MenuPending === true);
t('retake_toast', toasts.length ? toasts[toasts.length - 1] : '');
t('retake_big_list', __els['menuFullList'].children.length === 0);

/* 새 사진이 붙으면 다시 읽고 큰 창이 또 열린다 */
__aiReply = '[{"native":"ส้มตำ","ko":"솜땀(파파야 샐러드)","price":"60"}]';
aiPhotoB64 = 'BBB';
v136MenuRun();
t('again_open', __els['menuFullModal'].hidden === false);
t('again_rows', __els['menuFullList'].children.length);
t('again_first_checked', __els['menuFullList'].children[0].children[0].checked === true);

/* ==================== ⑥ 못 읽었을 때도 큰 창은 열려 있다 (바로 다시 찍기) ==================== */
__els['menuFullCloseBtn'].click();
__aiReply = '';
aiPhotoB64 = 'CCC';
v136MenuRun();
t('fail_open', __els['menuFullModal'].hidden === false);
t('fail_msg', __els['menuFullList'].innerHTML);

/* ==================== ⑦ 읽는 중에는 큰 창에 안내가 먼저 뜬다 ==================== */
__els['menuFullCloseBtn'].click();
__els['menuFullList'].innerHTML = '';
var __pending = null;
var __realCall = callAiProvider;
callAiProvider = function(prompt, img, opts){
  __pending = __els['menuFullModal'].hidden === false && __els['menuFullList'].innerHTML;
  var chain = { then: function(){ return chain; }, catch: function(){ return chain; } };
  return chain;
};
aiPhotoB64 = 'DDD';
v136MenuRun();
t('busy_open_before', __pending);
callAiProvider = __realCall;
'''

ctx = quickjs.Context()
ctx.eval(HARNESS)
ctx.eval(grab('v153 fast-ai'))          # v153: 사진·메뉴 상수(AI_MENU_MAX_TOKENS · aiPhotoResizeOpts)
ctx.eval(LOGIC)
ctx.eval(WIRE)
ctx.eval(TESTS)
res = json.loads(ctx.eval('JSON.stringify(r)'))

check('run_open', res['open_after_read'] is True, '메뉴를 읽으면 전체화면 창이 열린다')
check('run_body_class', res['body_class'] is True, 'body.menuFullOpen (전체화면 주문표가 위로)')
check('run_count', res['count'] == '2', '읽은 메뉴 수 %s' % res['count'])
check('run_title', '🍽️' in (res['title'] or '') and '메뉴' in (res['title'] or ''), res['title'])
check('run_rows', res['rows'] == 2, '큰 목록 %s줄' % res['rows'])
check('run_btn_labels', res['btn_order_label'] == '📋 주문표 크게 보기'
      and res['btn_retake_label'] == '📷 다시 찍기' and res['btn_close_label'] == '✕ 닫기',
      '%s · %s · %s' % (res['btn_order_label'], res['btn_retake_label'], res['btn_close_label']))
check('run_row_class', res['row_class'] == 'mfrow', '한 줄 = .mfrow')
check('run_row_children', res['row_kids'] == 4, '체크 · 글자 · 가격 · 수량 네 칸')
check('run_first_checked', res['row_check'] is True, '첫 메뉴는 체크된 채로')
check('run_row_ko', res['row_ko'] == '똠얌꿍', '한국어 이름 = 첫 줄 (%s)' % res['row_ko'])
check('run_row_native', res['row_native'] == 'ต้มยำกุ้ง', '현지어 원문 = 둘째 줄 (%s)' % res['row_native'])
check('run_price_local', '180' in (res['row_price_local'] or ''), '현지 통화 그대로 (%s)' % res['row_price_local'])
check('run_price_home', res['row_price_home'] != '', '모국 통화 어림값도 함께 (%s)' % res['row_price_home'])
check('run_qty', res['row_qty'] == '1', '수량 1')
check('run_small_box_kept', res['small_box_kept'] is True, '여행 비서의 작은 목록도 그대로 (닫으면 그 화면)')

check('run_check_kept', res['check_kept'] is True, '큰 목록에서 체크할 수 있다')
check('run_uncheck_kept', res['uncheck_kept'] is True, '체크를 풀 수 있다')
check('run_qty_plus', res['qty_text'] == '2', '＋ 누르면 수량 2 (%s)' % res['qty_text'])
check('run_qty_floor', res['qty_floor'] == '1', '− 는 1 아래로 안 내려간다 (%s)' % res['qty_floor'])
check('run_opt_chips', res['opt_chips'] == 4, '옵션 칩 %s개' % res['opt_chips'])
check('run_opt_on', res['opt_on'] is True, '옵션 누르면 켜진다')
check('run_opt_sync', res['opt_sync_small'] is True, '작은 상자의 같은 옵션도 같이 켜진다')
check('run_opt_off', res['opt_off'] is True, '다시 누르면 꺼진다')

check('run_order_bigshow', res['order_bigshow'] is True, '📋 주문표 크게 보기 → 📺 전체화면(#bigShowModal)')
check('run_order_card_skipped', res['order_card_skipped'] is True, '주문표 카드는 건너뛴다 (바로 전체화면)')
check('run_order_foreign', 'ต้มยำกุ้ง' in (res['order_foreign'] or '') and 'ผัดไทย' not in (res['order_foreign'] or ''),
      '고른 메뉴만 현지어로 (%s)' % (res['order_foreign'] or '').replace('\n', ' / '))
check('run_order_home', '똠얌꿍' in (res['order_home'] or ''), '모국어 줄도 함께')
check('run_order_live_off', res['order_live_off'] is False,
      '주문표 큰 화면은 듣는 화면이 아니다 (interim 무시)')
check('run_order_quiet', '똠얌꿍' in (res['order_interim_quiet'] or ''),
      '말하는 중 글씨가 주문표 줄을 덮지 않는다')
check('run_order_overlay_kept', res['order_overlay_kept'] is True, '주문표를 닫으면 메뉴판으로 돌아온다')
check('run_order_back', res['order_back_to_menu'] is True, '📺 닫기 → 메뉴판 그대로')

check('run_close', res['close_hidden'] is True, '✕ 닫기 = 창이 닫힌다')
check('run_close_class', res['close_body_class'] is True, 'body 클래스도 정리')
check('run_close_ai', res['close_ai_visible'] is True, '여행 비서 화면으로 돌아간다')
check('run_close_items', res['close_keeps_items'] == 2,
      '닫아도 읽은 메뉴는 남아 있다 (다시 쓰기 좋게, %s줄)' % res['close_keeps_items'])

check('run_retake_closed', res['retake_closed'] is True, '📷 다시 찍기 = 창을 닫고')
check('run_retake_photo', res['retake_photo_cleared'] is True, '찍은 사진을 비운다')
check('run_retake_items', res['retake_items_cleared'] is True, '읽은 메뉴도 비운다')
check('run_retake_cam', res['retake_cam'] is True, '카메라가 바로 열린다 (앨범 아님)')
check('run_retake_pending', res['retake_pending'] is True, '찍은 사진을 기다린다')
check('run_retake_toast', '메뉴판을 찍어' in (res['retake_toast'] or ''), res['retake_toast'])
check('run_retake_list', res['retake_big_list'] is True, '큰 목록도 비운다')

check('run_again_open', res['again_open'] is True, '새 사진으로 읽으면 다시 전체화면')
check('run_again_rows', res['again_rows'] == 1, '새 메뉴 %s개' % res['again_rows'])
check('run_again_checked', res['again_first_checked'] is True, '첫 메뉴는 체크된 채로')

check('run_fail_open', res['fail_open'] is True, '못 읽어도 큰 창은 열려 있다')
check('run_fail_msg', '메뉴를 못 읽었어요' in (res['fail_msg'] or ''), '큰 글씨로 안내 + 📷 다시 찍기')

check('run_busy', bool(res['busy_open_before']) and '읽고 있어요' in res['busy_open_before'],
      '읽는 동안부터 큰 창에 안내')

# =====================================================================
# ④ 소스 배선 (정적)
# =====================================================================
check('src_block', 'function menuFullOpen(' in V142 and 'function menuFullClose(' in V142,
      'menuFullOpen / menuFullClose')
check('src_paint', 'function menuFullPaint(' in V142, '큰 목록 그리기 menuFullPaint')
check('src_row_ko', "kk.textContent = it.ko || it.native || '';" in V142,
      '한국어 이름이 없으면 현지어로 대신 (빈 줄 없음)')
check('src_price_convert', "JB136.fxConvert(pr.amount, pr.cur, hc, fxRatesNow(), fxManualRate())" in V142,
      '가격을 모국 통화로 환산해 함께')
check('src_price_nofx', "var local = raw, home = '';" in V142, '환산이 안 되면 적힌 값만 (지어내지 않는다)')
check('src_retake_photo', "try{ aiPhotoB64 = ''; }catch(e){}" in V142, '다시 찍기는 사진을 비운다')
check('src_retake_run', 'menuRun();                       // 사진이 비었으니 카메라가 바로 열린다' in V142,
      '다시 찍기 → 카메라 원스텝 (v138 그대로)')
check('src_order', 'openBigShow(orderForeign, orderHome, orderLang, false);' in V142,
      '📋 주문표 크게 보기 → openBigShow')
check('src_order_skip_card', 'if(oc) oc.hidden = true;' in V142, '주문표 카드는 건너뛴다')
check('src_body_class', "document.body.classList.add('menuFullOpen')" in V142
      and "document.body.classList.remove('menuFullOpen')" in V142, 'body 클래스로 z-index 를 올리고 내린다')
check('src_ai_return', 'if(ai && ai.hidden) ai.hidden = false;' in V142, '닫으면 여행 비서로')
check('src_wired_paint', "if(typeof menuFullPaint === 'function') menuFullPaint();" in WIRE,
      'menuPaint 가 큰 목록도 함께 그린다')
check('src_wired_open', "if(typeof menuFullOpen === 'function') menuFullOpen();" in WIRE,
      '메뉴를 읽으면 큰 창이 열린다')
check('src_wired_busy', "if(typeof menuFullBusy === 'function') menuFullBusy();" in WIRE, '읽는 동안 안내')
check('src_wired_fail', WIRE.count("if(typeof menuFullFail === 'function') menuFullFail();") == 2,
      '못 읽었을 때(빈 결과·오류) 두 길 모두 큰 창 안내')
check('src_wired_guard', "if(typeof menuFullPaint === 'function')" in WIRE,
      '큰 창이 없는 화면(옛 테스트)에서도 안전하게')

# =====================================================================
# ⑤ v142 정정 — 📺 전체화면 글씨는 처음 크기로 (라벨은 그대로)
# =====================================================================
check('fnt_max64', 'var BS_MAX_FONT = 64' in html, '최대 64px (140px 왕큰 글씨 되돌림)')
check('fnt_bigfontpx', "var size = JB136.bigFontPx(bsText.textContent || '', box.w);" in html,
      'v138/v139 처럼 글자 수·폭으로 고른다')
check('fnt_label_kept', '>📺 전체화면</button>' in html and "bigLabel:'📺 전체화면'" in html,
      '📺 전체화면 라벨은 그대로')

# =====================================================================
# ⑥ 버전 · 파일 동일 · 문법
# =====================================================================
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 142')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.4.3')
check('ver_footer', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.4.3')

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
