# -*- coding: utf-8 -*-
"""v136 검사 — 여행 현장 3종 세트
  ① 🔍 크게   : 번역문을 화면 가득 큰 글씨로 · 닫기는 ✕ 버튼으로만 · 읽기 버튼 없음
                · 아래 옅은 언어 버튼 2개(출발/도착) = 그 언어로 켜놓기(수동 듣기) · 듣는 쪽만 은은한 강조
                · 켜놓기로 번역이 끝나면 큰 글씨가 바로 새 번역문으로 갱신
  ② 💱 환산   : 번역 결과 아래 배지 · 모국 통화(uiLang 기본) / 현지 통화(GPS → 도착 언어) · 공식+수동 환율
  ③ 🍽️ 주문표 : AI 도우미에서 메뉴판 사진 → 체크·수량·옵션 → 현지어 주문표 → 🔍 크게

준 요청(2026-12-15)
  "쓸 수밖에 없는 이유를 만들 수 있을까?" → 3가지 승인 "와 굿 아이디어!!!! 추가하자 ㅋㅋㅋ"
  (+추가) "한국인만 쓰는 어플이 아니니까 gps 기반으로 상대국가가 잡히고 모국은 선택할 수 있게(도착국도 선택 가능)
          환율은 디폴트 공식환율에 수동으로 변경도 할 수 있게"
  (+추가) "큰화면으로 전환되었을때도 글씨가 보일 수 있게 옅은 색상으로 켜놓기 버튼으로 한국어 - 태국어 이렇게
          표시되게 만들자. 닫기 버튼 누르면 원래 화면으로 돌아가고. 큰화면일땐 읽기 기능은 빼자"
  (+정정) "켜놓기 글씨는 없이 한국어를 누르면 그냥 켜놓기 기능 태국어 누르면 켜놓기 기능. 그냥 수동 모드지"

  python3 tests/travel_killer_v136.py [index.html 경로]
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

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-30s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-30s %s' % (name, detail))


def grab(tag):
    start = html.index('/* ==== ' + tag)
    end = html.index('/* ==== /' + tag)
    end = html.index('*/', end) + 2
    return html[start:end]


logic_block = grab('v136 fx + menu logic')
wire_block = grab('v136 travel killer wiring')

HARNESS = r'''
/* ---------- 가짜 DOM ---------- */
var __els = {};
function mk(id){
  var e = {
    id: id, hidden: false, textContent: '', innerHTML: '', className: '', value: '', placeholder: '',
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
  __els[id] = e;
  return e;
}
var __made = 0;
var document = {
  getElementById: function(id){ return __els[id] || null; },
  createElement: function(tag){
    __made++;
    var e = mk('__made' + __made);
    e.tag = tag;
    e.checked = false;
    return e;
  }
};
var __mo = null;
function MutationObserver(cb){ this.observe = function(){}; __mo = cb; }
var __winEvents = {};
var window = {
  innerWidth: 360,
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
var __aiReply = '', __aiPrompt = '', __albumClicks = 0, __camClicks = 0;
function callAiProvider(prompt, img, opts){
  __aiPrompt = String(prompt || '');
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

/* ---------- 화면 요소 만들기 ---------- */
var IDS = ['bigShowModal','bigShowStage','bigShowText','bigShowSrc','bigShowHint','bigShowBtn',
  'bigShowCloseBtn','bigSrcMicBtn','bigTgtMicBtn',
  'fxBadge','setModal','setBtn','fxSection','fxTitle','fxHomeLab','fxLocalLab','fxHomeSel','fxLocalSel',
  'fxManualInput','fxManualSave','fxManualReset','fxRateNote',
  'aiModal','aiBtn','aiMainBox','aiResultBox','aiMenuOrderBtn','aiMenuBox','aiMenuHead','aiMenuList',
  'aiMenuOpts','aiMenuMakeBtn','aiMenuNote','aiAlbumInput','aiAlbumBtn','aiCamInput','aiCamBtn',
  'orderCardModal','orderCardCard','orderCardTitle','orderCardForeign','orderCardHome','orderCardTotal',
  'orderCardBigBtn','orderCardSpeakBtn','orderCardBackBtn','orderCardCloseBtn','aiAns'];
for(var mi = 0; mi < IDS.length; mi++) mk(IDS[mi]);
__els['bigShowModal'].hidden = true;
__els['orderCardModal'].hidden = true;
__els['aiModal'].hidden = true;
__els['setModal'].hidden = true;
__els['fxBadge'].hidden = true;
__els['aiMenuBox'].hidden = true;
__els['aiAlbumInput'].addEventListener('click', function(){ __albumClicks++; });
__els['aiCamInput'].addEventListener('click', function(){ __camClicks++; });
var r = {};
function t(k, v){ r[k] = v; }
'''

TESTS = r'''
/* ==================== ① 🔍 크게 — 열기 ==================== */
input.value = '안녕하세요, 이거 얼마예요?';
out.textContent = 'สวัสดีครับ อันนี้เท่าไหร่';
out.classList.remove('empty');
__els['bigShowBtn'].click();
t('bs_open', __els['bigShowModal'].hidden === false);
t('bs_text', __els['bigShowText'].textContent);
t('bs_src', __els['bigShowSrc'].textContent);
t('bs_font', __els['bigShowText'].style.fontSize);
t('bs_hint', __els['bigShowHint'].textContent);
t('bs_no_speak', __els['bigShowBar'] === undefined);

/* 번역이 비어 있으면 토스트만 · 창은 안 열린다 */
__els['bigShowModal'].hidden = true;
out.textContent = '번역이 여기에 나와요';
out.classList.add('empty');
toasts.length = 0;
__els['bigShowBtn'].click();
t('bs_empty_toast', toasts.length && toasts[toasts.length - 1]);
t('bs_empty_closed', __els['bigShowModal'].hidden === true);

/* ==================== ② 언어 버튼 2개 = 언어 이름 표시 전용 (v317: 켜놓기 삭제) ==================== */
input.value = '안녕하세요'; out.textContent = 'สวัสดีครับ'; out.classList.remove('empty');
__els['bigShowBtn'].click();
t('src_label', __els['bigSrcMicBtn'].textContent);
t('tgt_label', __els['bigTgtMicBtn'].textContent);
lockedListen = false; which = null;
__els['bigSrcMicBtn'].click();
t('src_lock_on', lockedListen === false && which === null);
t('src_btn_on', __els['bigSrcMicBtn'].className);
t('tgt_btn_off', __els['bigTgtMicBtn'].className);
__els['bigSrcMicBtn'].click();
t('src_lock_off', lockedListen === false);

__els['bigTgtMicBtn'].click();
t('tgt_lock_on', lockedListen === false && which === null);
t('tgt_btn_on', __els['bigTgtMicBtn'].className);
t('src_btn_off2', __els['bigSrcMicBtn'].className);

__els['bigShowCloseBtn'].click();
t('close_hidden', __els['bigShowModal'].hidden === true);
t('close_release', lockedListen === false);

lockedListen = true; which = 'src';
__els['bigShowBtn'].click();
__els['bigShowCloseBtn'].click();
t('close_keep_prev', lockedListen === true && which === 'src');
lockedListen = false; which = null;

/* 화면(배경)을 눌러도 닫히지 않는다 */
__els['bigShowBtn'].click();
var wasOpen = __els['bigShowModal'].hidden === false;
__els['bigShowStage'].fire('click');
t('stage_click_keeps', wasOpen && __els['bigShowModal'].hidden === false);

/* ==================== ③ 큰 화면에서 켜놓기 → 새 번역이 바로 갱신 ==================== */
t('mo_hooked', typeof __mo === 'function');
out.textContent = 'ขอสองที่ครับ';
out.classList.remove('empty');
if(__mo) __mo();
t('bs_live_update', __els['bigShowText'].textContent);

/* 주문표에서 연 큰 화면은 번역문을 따라가지 않는다 (live=false) */
__els['bigShowCloseBtn'].click();
lockedListen = false; which = null;

/* ==================== ④ 💱 환산 배지 ==================== */
input.value = '이거 300바트예요';
out.textContent = 'อันนี้ 300 บาท';
out.classList.remove('empty');
__els['input'].fire('input');
t('fx_shown', __els['fxBadge'].hidden === false);
t('fx_html', __els['fxBadge'].innerHTML);
t('fx_has_krw', __els['fxBadge'].innerHTML.indexOf('12,000원') !== -1);
t('fx_has_amt', __els['fxBadge'].innerHTML.indexOf('฿300') !== -1);
t('fx_offline_mark', __els['fxBadge'].innerHTML.indexOf('대략') !== -1);
t('fx_home_default', localStorage.getItem('fx_home_v1'));

/* 배지를 누르면 ⚙️ 설정의 환율·통화가 열린다 */
__els['fxBadge'].click();
t('fx_open_set', __els['setModal'].hidden === false);
t('fx_section_scrolled', __els['fxSection'].scrolled === true);

/* ==================== ⑤ 수동 환율 ==================== */
t('fx_local_default', __els['fxLocalSel'].value);
t('fx_options', __els['fxHomeSel'].options.length > 60);
__els['fxManualInput'].value = '41';
__els['fxManualSave'].click();
t('manual_saved', localStorage.getItem('fx_manual_v2'));
t('manual_badge', __els['fxBadge'].innerHTML.indexOf('12,300원') !== -1);
t('manual_mark', __els['fxBadge'].innerHTML.indexOf('수동 환율') !== -1);
t('manual_note', __els['fxRateNote'].textContent);

/* 공식 환율로 되돌리기 */
__els['fxManualReset'].click();
t('manual_cleared', localStorage.getItem('fx_manual_v2'));
t('manual_off_badge', __els['fxBadge'].innerHTML.indexOf('수동 환율') === -1);

/* 모국 통화를 직접 바꾸면 그 통화로 환산 (일본어 UI 사용자 → 엔) */
__els['fxHomeSel'].value = 'JPY';
__els['fxHomeSel'].fire('change');
t('home_saved', localStorage.getItem('fx_home_v1'));
t('home_badge', __els['fxBadge'].innerHTML);

/* 현지 통화를 직접 고르면 GPS 가 덮지 않는다 */
__els['fxLocalSel'].value = 'THB';
__els['fxLocalSel'].fire('change');
t('local_saved', localStorage.getItem('fx_local_v1'));

/* 배지가 아닌 곳(입력)에서도 다시 계산 · 한국어 원 (되돌리기) */
__els['fxHomeSel'].value = 'KRW';
__els['fxHomeSel'].fire('change');
t('fx_back_krw', __els['fxBadge'].innerHTML.indexOf('원') !== -1);

/* ==================== ⑥ 🍽️ 메뉴판 주문표 ==================== */
aiPhotoB64 = '';
toasts.length = 0;
__albumClicks = 0; __camClicks = 0;
__els['aiMenuOrderBtn'].click();
t('menu_need_photo', toasts.length && toasts[toasts.length - 1]);
/* v138: "🍽️ 메뉴판 사진찍기" 원스텝 — 앨범이 아니라 카메라가 바로 열린다 */
t('menu_cam_opened', __camClicks === 1 && __albumClicks === 0);

aiPhotoB64 = 'AAA';
__aiReply = '```json\n[{"native":"ต้มยำกุ้ง","ko":"똠얌꿍","price":"฿180"},'
          + '{"native":"ผัดไทย","ko":"팟타이","price":"120"},'
          + '{"native":"ส้มตำ","ko":"쏨땀","price":""}]\n```';
__els['aiMenuOrderBtn'].click();
t('menu_box_open', __els['aiMenuBox'].hidden === false);
t('menu_rows', __els['aiMenuList'].children.length);
t('menu_row_has_check', __els['aiMenuList'].children[0].children.length >= 4);
t('menu_first_checked', __els['aiMenuList'].children[0].children[0].checked === true);
t('menu_opts', __els['aiMenuOpts'].children.length);
t('menu_prompt_lang', __aiPrompt);
t('menu_prompt_json', __aiPrompt.indexOf('[MENU]') !== -1);   /* v153: [MENU] 줄 형식 */

/* 두 번째 메뉴도 체크 + 수량 2 + 옵션 2개 */
var row1 = __els['aiMenuList'].children[1];
var cb1 = row1.children[0];
cb1.checked = true; cb1.fire('change');
var qty = row1.children[3];
qty.children[2].click();                 /* + */
t('qty_up', qty.children[1].textContent);
qty.children[0].click();                 /* − */
t('qty_down', qty.children[1].textContent);
__els['aiMenuOpts'].children[0].click(); /* 덜 맵게 */
__els['aiMenuOpts'].children[1].click(); /* 고수 빼고 */
t('opt_on', __els['aiMenuOpts'].children[0].className);

/* 주문표 만들기 */
__els['aiMenuMakeBtn'].click();
t('order_open', __els['orderCardModal'].hidden === false);
t('order_foreign', __els['orderCardForeign'].textContent);
t('order_home', __els['orderCardHome'].textContent);
t('order_total', __els['orderCardTotal'].textContent);
t('order_foreign_head', __els['orderCardForeign'].textContent.indexOf('สั่งอาหาร') === 0);
t('order_foreign_opt', __els['orderCardForeign'].textContent.indexOf('ไม่เผ็ด') !== -1);
t('order_home_opt', __els['orderCardHome'].textContent.indexOf('덜 맵게') !== -1);
t('order_has_native', __els['orderCardForeign'].textContent.indexOf('ต้มยำกุ้ง') !== -1);

/* 주문표 → 🔍 크게 (이 창은 번역문을 따라가지 않는다) */
__els['orderCardBigBtn'].click();
t('order_big_open', __els['bigShowModal'].hidden === false);
t('order_big_text', __els['bigShowText'].textContent);
t('order_big_is_order', __els['bigShowText'].textContent.indexOf('สั่งอาหาร') === 0);
out.textContent = 'อย่างอื่น';
if(__mo) __mo();
t('order_big_static', __els['bigShowText'].textContent.indexOf('สั่งอาหาร') === 0);
__els['bigShowCloseBtn'].click();

/* 체크한 메뉴가 없으면 토스트만 */
for(var i2 = 0; i2 < __els['aiMenuList'].children.length; i2++){
  var c2 = __els['aiMenuList'].children[i2].children[0];
  c2.checked = false; c2.fire('change');
}
__els['orderCardModal'].hidden = true;
toasts.length = 0;
__els['aiMenuMakeBtn'].click();
t('order_pick_toast', toasts.length && toasts[toasts.length - 1]);
t('order_pick_keeps_closed', __els['orderCardModal'].hidden === true);
'''

ctx = quickjs.Context()
ctx.eval(HARNESS)
ctx.eval(grab('v153 fast-ai'))          # v153: 사진·메뉴 상수(AI_MENU_MAX_TOKENS · aiPhotoResizeOpts)
ctx.eval(logic_block)
ctx.eval(wire_block)
ctx.eval(TESTS)
res = json.loads(ctx.eval('JSON.stringify(r)'))

print('v136 여행 현장 3종 세트 검사 —', path)

# ======================================================================
# 마크업 — ①🔍 크게 · ②💱 배지 · ③🍽️ 주문표 · 환율 설정
# ======================================================================
check('mk_big_btn', 'id="bigShowBtn"' in html and '📺 전체화면' in html, '결과 패널에 📺 전체화면 (v140 라벨)')
check('mk_big_btn_acts', re.search(r'<button id="bigShowBtn"[^>]*>', html) is not None,
      '결과 패널 버튼 줄(.acts) 안')
acts = html[html.index('<div class="acts">'):html.index('<div class="out empty"')]
check('mk_big_btn_in_acts', 'bigShowBtn' in acts, '가- · 가+ 옆 (레이아웃 유지)')
check('mk_big_modal', 'id="bigShowModal"' in html and 'id="bigShowText"' in html, '#bigShowModal')
check('mk_big_src', 'id="bigShowSrc"' in html, '원문(내가 한 말) 작은 글씨')
check('mk_big_no_speak', 'bigShowSpeakBtn' not in html, '큰 화면에는 읽기 버튼 없음')
check('mk_big_close', 'id="bigShowCloseBtn"' in html, '✕ 닫기')
check('mk_big_src_mic', 'id="bigSrcMicBtn"' in html, '왼쪽 = 출발 언어 버튼')
check('mk_big_tgt_mic', 'id="bigTgtMicBtn"' in html, '오른쪽 = 도착 언어 버튼')
check('mk_big_no_lock_word', 'bigShowLockBtn' not in html, '"켜놓기" 글씨 버튼 없음')
check('css_big_faint', '#bigSrcMicBtn,#bigTgtMicBtn{pointer-events:none}' in html, 'v317: 언어 이름 표시 전용')
check('css_big_full', '#bigShowModal{position:fixed;inset:0;z-index:1000' in html, '화면 전체 덮기')

check('mk_fx_badge', 'id="fxBadge"' in html, '결과 패널 아래 환산 배지')
check('mk_fx_badge_after_roman', html.index('id="roman"') < html.index('id="fxBadge"'), 'roman 아래')
check('mk_fx_section', 'id="fxSection"' in html and 'id="fxHomeSel"' in html and 'id="fxLocalSel"' in html,
      '⚙️ 설정 안 환율·통화')
check('mk_fx_manual', 'id="fxManualInput"' in html and 'id="fxManualSave"' in html and 'id="fxManualReset"' in html,
      '수동 환율 입력 · 저장 · 공식 환율')
check('mk_fx_in_settings', html.index('id="setModal"') < html.index('id="fxSection"'), '설정 모달 안')

check('mk_menu_btn', 'id="aiMenuOrderBtn"' in html, '🍽️ 메뉴판 주문표 만들기')
check('mk_menu_in_ai', html.index('id="aiModal"') < html.index('id="aiMenuOrderBtn"'), 'AI 도우미 안')
check('mk_menu_box', 'id="aiMenuList"' in html and 'id="aiMenuOpts"' in html and 'id="aiMenuMakeBtn"' in html,
      '메뉴 목록 · 옵션 · 주문표 버튼')
check('mk_order_card', 'id="orderCardModal"' in html and 'id="orderCardForeign"' in html, '주문표 카드')
check('mk_order_big', 'id="orderCardBigBtn"' in html, '주문표 🔍 크게')

# ======================================================================
# JS 배선 (정적)
# ======================================================================
check('js_jb136', 'window.JB136 = JB136' in html, 'JB136 창구')
check('js_toggle_mic', 'function toggleMicLock(' in html, 'toggleMicLock(src|tgt)')
check('js_big_lock_src', 'bsMicClick' not in html and "q('bigSrcMicBtn').addEventListener('click'" not in html,
      'v317: 출발 언어 버튼 → 켜놓기 배선 제거')
check('js_big_lock_tgt', "q('bigTgtMicBtn').addEventListener('click'" not in html,
      'v317: 도착 언어 버튼 → 켜놓기 배선 제거')
check('js_big_no_bg_close', "bigShowStage').addEventListener('click'" not in html, '배경 탭으로 닫지 않음')
check('js_big_follow', 'function bsFollow(' in html, '켜놓기 번역 → 큰 글씨 갱신')
check('js_big_close_only', "bigShowCloseBtn').addEventListener('click', closeBigShow)" in html, '✕ 로만 닫기')
check('js_er_api', 'https://open.er-api.com/v6/latest/KRW' in html, '공식 환율 API')
check('js_rates_cache', 'fx_rates_v2' in html and '86400000' in html, '환율 1일 캐시')
check('js_geo_currency', 'FX_COUNTRY_CUR' in html and 'bigdatacloud.net/data/reverse-geocode-client' in html,
      'GPS 나라 → 현지 통화')
check('js_home_ui_lang', 'JB136.FX_LANG_CUR[uiLang]' in html, '모국 통화 기본 = uiLang 통화')
check('js_manual_store', 'fx_manual_v2' in html, '수동 환율 저장')
check('js_badge_tap', "q('fxBadge').addEventListener('click', fxOpenSettings)" in html, '배지 탭 → 환율 설정')
check('js_menu_ai', 'callAiProvider(prompt, photo' in html, '메뉴판 읽기 = 설정된 AI')
check('js_menu_attach', 'v136MenuPending' in html and 'v136MenuRun' in html, '사진 고르면 메뉴 읽기로 이어짐')

# ======================================================================
# 순수 계산 (quickjs 실행 결과)
# ======================================================================
check('calc_big_open', res['bs_open'] is True, '큰 화면 열림')
check('calc_big_text', res['bs_text'] == 'สวัสดีครับ อันนี้เท่าไหร่', '번역문이 큰 글씨로')
check('calc_big_src', res['bs_src'] == '안녕하세요, 이거 얼마예요?', '내가 한 말이 작은 글씨로')
check('calc_big_font', bool(res['bs_font']) and res['bs_font'].endswith('px'), '글씨 크기 자동 (%s)' % res['bs_font'])
check('calc_big_hint', '닫기' in (res['bs_hint'] or ''), '닫기 안내 문구')
check('calc_big_empty_toast', '먼저 번역할 말을 입력해 주세요' in (res['bs_empty_toast'] or ''),
      '번역이 비면 토스트만')
check('calc_big_empty_closed', res['bs_empty_closed'] is True, '빈 번역이면 창을 열지 않음')
check('calc_src_label', res['src_label'] == '한국어', '왼쪽 버튼 = 출발 언어 이름')
check('calc_tgt_label', res['tgt_label'] == '태국어', '오른쪽 버튼 = 도착 언어 이름')
check('calc_src_lock', res['src_lock_on'] is True, '누르면 src 켜놓기')
check('calc_src_btn_on', 'on' in (res['src_btn_on'] or ''), '듣는 쪽 강조')
check('calc_tgt_btn_off', 'on' not in (res['tgt_btn_off'] or ''), '안 듣는 쪽은 옅은 그대로')
check('calc_src_unlock', res['src_lock_off'] is True, '다시 누르면 멈춤')
check('calc_tgt_lock', res['tgt_lock_on'] is True, '누르면 tgt 켜놓기')
check('calc_tgt_btn_on', 'on' in (res['tgt_btn_on'] or ''), '도착 쪽 강조')
check('calc_close_hidden', res['close_hidden'] is True, '✕ 닫기로 닫힘')
check('calc_close_release', res['close_release'] is True, '이 창에서 켠 켜놓기는 정리')
check('calc_close_keep', res['close_keep_prev'] is True, '원래 켜져 있던 것은 그대로')
check('calc_stage_click', res['stage_click_keeps'] is True, '화면을 눌러도 안 닫힘')
check('calc_live', res['bs_live_update'] == 'ขอสองที่ครับ', '켜놓기로 번역되면 큰 글씨 즉시 갱신')
check('calc_order_static', res['order_big_static'] is True, '주문표 큰 화면은 주문표 그대로')

check('calc_fx_shown', res['fx_shown'] is True, '배지가 뜬다')
check('calc_fx_krw', res['fx_has_krw'] is True, '300바트 → 약 12,000원')
check('calc_fx_amt', res['fx_has_amt'] is True, '감지한 금액(฿300) 표시')
check('calc_fx_offline', res['fx_offline_mark'] is True, '오프라인/첫 로드엔 대략')
check('calc_fx_home_store', res['fx_home_default'] is None, '모국 통화 기본값은 저장 전 (uiLang 통화)')
check('calc_fx_open_set', res['fx_open_set'] is True, '배지 탭 → 설정')
check('calc_fx_scroll', res['fx_section_scrolled'] is True, '환율·통화 영역으로 스크롤')
check('calc_fx_local', res['fx_local_default'] == 'THB', '현지 통화 = 도착 언어(태국어→THB)')
check('calc_fx_options', res['fx_options'] is True, '통화 목록 채움')
check('calc_manual_saved', bool(res['manual_saved']) and '41' in (res['manual_saved'] or ''), '수동 환율 저장')
check('calc_manual_badge', res['manual_badge'] is True, '수동 환율로 12,300원')
check('calc_manual_mark', res['manual_mark'] is True, '(수동 환율) 표시')
check('calc_manual_note', '수동' in (res['manual_note'] or ''), '설정에 수동 환율 안내')
check('calc_manual_clear', res['manual_cleared'] is None, '공식 환율로 복귀')
check('calc_manual_off', res['manual_off_badge'] is True, '복귀하면 수동 표시 없음')
check('calc_home_saved', res['home_saved'] == 'JPY', '모국 통화 변경 저장')
check('calc_home_badge', '엔' in (res['home_badge'] or ''), '모국 통화(엔)로 환산: %s' % (res['home_badge'] or '')[:90])
check('calc_local_saved', res['local_saved'] == 'THB', '현지 통화 직접 선택 저장')
check('calc_fx_krw_back', res['fx_back_krw'] is True, '원으로 되돌리기')

check('calc_menu_need_photo', '메뉴판을 찍어' in (res['menu_need_photo'] or ''), '사진 없으면 안내')
check('calc_menu_cam', res['menu_cam_opened'] is True, '카메라가 바로 열린다 (v138 원스텝)')
check('calc_menu_box', res['menu_box_open'] is True, '메뉴 상자 열림')
check('calc_menu_rows', res['menu_rows'] == 3, '메뉴 3개 파싱 (%s)' % res['menu_rows'])
check('calc_menu_row', res['menu_row_has_check'] is True, '행 = 체크 · 이름 · 가격 · 수량')
check('calc_menu_opts', res['menu_opts'] == 4, '여행자 옵션 4개')
check('calc_menu_prompt_json', res['menu_prompt_json'] is True, '[MENU] 줄 형식으로 달라고 요청 (v153)')
check('calc_qty_up', res['qty_up'] == '2', '수량 +')
check('calc_qty_down', res['qty_down'] == '1', '수량 −')
check('calc_opt_on', 'on' in (res['opt_on'] or ''), '옵션 켜짐 표시')
check('calc_order_open', res['order_open'] is True, '주문표 카드')
check('calc_order_head', res['order_foreign_head'] is True, '현지어 인사말로 시작')
check('calc_order_native', res['order_has_native'] is True, '현지어 메뉴 이름')
check('calc_order_foreign_opt', res['order_foreign_opt'] is True, '옵션도 현지어 문장')
check('calc_order_home_opt', res['order_home_opt'] is True, '작은 글씨는 모국어')
check('calc_order_total', ('합계' in (res['order_total'] or '')) and ('원' in (res['order_total'] or '')),
      '합계 + 모국 통화: %s' % (res['order_total'] or ''))
check('calc_order_big', res['order_big_open'] is True and res['order_big_is_order'] is True, '주문표 → 🔍 크게')
check('calc_order_pick', '주문할 메뉴를 먼저 체크' in (res['order_pick_toast'] or ''), '체크 없으면 안내')
check('calc_order_pick_closed', res['order_pick_keeps_closed'] is True, '빈 주문표는 안 열림')

# ======================================================================
# 버전 · 파일 동일 · 문법
# ======================================================================
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 138')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.3.8')
check('ver_code_old', 'versionCode = 135' not in gradle, '예전 135 아님')
check('js_footer_version', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.4.3')

assets = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')
if os.path.exists(assets):
    same = open(assets, 'rb').read() == open(path, 'rb').read()
    check('bytes_same', same, 'index.html = assets/index.html')
else:
    check('bytes_same', False, 'assets/index.html 없음')

blocks = re.findall(r'<script>(.*?)</script>', html, re.S)
ok_js = True
for b in blocks:
    try:
        esprima.parseScript(b)
    except Exception as e:                      # noqa: BLE001
        ok_js = False
        print('     esprima:', e)
check('esprima', ok_js, '스크립트 %d블록 문법 통과' % len(blocks))

print()
if fails:
    print('FAILED %d/%d — %s' % (len(fails), checks[0], ', '.join(fails)))
    sys.exit(1)
print('ALL PASS (%d checks)' % checks[0])
