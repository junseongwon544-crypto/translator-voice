# -*- coding: utf-8 -*-
"""v138 검사 — 🔍 크게(확대) 화면 네 가지 손질 + 🍽️ 메뉴판 사진찍기 원스텝

준 요청(2026-12-15 22:46, v137 APK 를 받고 바로)
  "1 확대를 전체화면으로 변경하자."
  "2. 한국어 - 영어 / 닫기  이렇게 두줄로 변경"
  "3. 전체화면에서 90도 돌리기 기능 추가"
  "4. 말할때 인식되는 언어가 실시간으로 화면에 적혀지도록 할 수 있니?"

  (+추가) "Ai 도우미에 메뉴판 찍기로 변경하고 사진 찍으면 자동으로 체크 할수 있게 만들자"
        → 버튼 이름은 "🍽️ 메뉴판 사진찍기" · 누르면 카메라가 바로 열리고, 찍은 사진이 붙으면
          추가 버튼 없이 곧바로 메뉴를 읽어 체크리스트가 뜬다 (사진이 이미 있으면 바로 읽기)

검사
  ① 진짜 100% 전체화면 — 카드·여백 없이 100vw · 100dvh · radius 0
  ② 아래 컨트롤 2줄 — 1줄 출발·도착 언어 / 2줄 🔄 90° · ✕ 닫기
  ③ 90° 회전 — 0 → 90 → 180 → 270 → 0 · 글씨 상자만 돌고 버튼은 정방향 · 가로일 땐 폭/높이를 맞바꿈
     · 열 때/닫을 때 0° 로 리셋 · 돌릴 때마다 글씨 크기 재계산(fitBigShowFont)
  ④ 실시간 자막 — 말하는 중 조각(interim)이 오면 큰 화면 원문 자리에 "🎙️ …" 로 즉시 표시
  ⑤ 🍽️ 메뉴판 사진찍기 — 라벨 · 카메라 직행 · 사진이 붙으면 자동 메뉴 읽기(체크리스트)

  python3 tests/bigshow_v138.py [index.html 경로]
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
  innerHeight: 640,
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
var IDS = ['bigShowModal','bigShowStage','bigShowWrap','bigShowText','bigShowSrc','bigShowHint','bigShowBtn',
  'bigShowCloseBtn','bigLangRow','bigCtlRow','bigRotateBtn','bigSrcMicBtn','bigTgtMicBtn','micLockBtn','micLockBtn2',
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

/* ---------- 큰 화면 상자의 실제 크기 흉내 (회전하면 폭·높이가 바뀐다) ---------- */
__els['bigShowStage'].clientWidth = 360;
__els['bigShowStage'].clientHeight = 600;
Object.defineProperty(__els['bigShowText'], 'clientWidth', { get: function(){
  var w = parseFloat(__els['bigShowWrap'].style.width);
  return (w > 0) ? w : 340;
}});
Object.defineProperty(__els['bigShowText'], 'clientHeight', { get: function(){
  var h = parseFloat(__els['bigShowWrap'].style.height);
  return (h > 0) ? (h - 80) : 500;
}});
Object.defineProperty(__els['bigShowText'], 'scrollHeight', { get: function(){
  var size = parseFloat(this.style.fontSize) || 40;
  var per = Math.max(1, Math.floor(((this.clientWidth || 340) - 8) / (size * 0.58)));
  var lines = Math.ceil((String(this.textContent || '').length || 1) / per);
  return Math.round(lines * size * 1.2);
}});
var r = {};
function t(k, v){ r[k] = v; }
'''

TESTS = r'''
/* ==================== ① 전체화면으로 열기 = 0° ==================== */
input.value = '안녕하세요, 이거 얼마예요?';
out.textContent = 'สวัสดีครับ อันนี้เท่าไหร่';
out.classList.remove('empty');
__els['bigShowBtn'].click();
t('open', __els['bigShowModal'].hidden === false);
t('open_rot', __els['bigShowWrap'].attrs['data-rot']);
t('open_tf', __els['bigShowWrap'].style.transform);
t('open_w', __els['bigShowWrap'].style.width);
t('open_h', __els['bigShowWrap'].style.height);
t('open_maxh', __els['bigShowWrap'].style.maxHeight);
t('open_font0', __els['bigShowText'].style.fontSize);

/* ==================== ② 90° → 180° → 270° → 0° ==================== */
__els['bigRotateBtn'].click();
t('rot90', __els['bigShowWrap'].attrs['data-rot']);
t('rot90_tf', __els['bigShowWrap'].style.transform);
t('rot90_w', __els['bigShowWrap'].style.width);
t('rot90_h', __els['bigShowWrap'].style.height);
t('rot90_maxh', __els['bigShowWrap'].style.maxHeight);
t('rot90_font', __els['bigShowText'].style.fontSize);
t('rot90_btn_fixed', __els['bigRotateBtn'].style.transform === undefined);
t('rot90_btn_attr', __els['bigRotateBtn'].attrs['data-rot']);

__els['bigRotateBtn'].click();
t('rot180', __els['bigShowWrap'].attrs['data-rot']);
t('rot180_w', __els['bigShowWrap'].style.width);
t('rot180_h', __els['bigShowWrap'].style.height);

__els['bigRotateBtn'].click();
t('rot270', __els['bigShowWrap'].attrs['data-rot']);
t('rot270_w', __els['bigShowWrap'].style.width);

__els['bigRotateBtn'].click();
t('rot360', __els['bigShowWrap'].attrs['data-rot']);
t('rot360_w', __els['bigShowWrap'].style.width);

/* 닫았다가 다시 열면 언제나 0° */
__els['bigRotateBtn'].click();
t('rot_again90', __els['bigShowWrap'].attrs['data-rot']);
__els['bigShowCloseBtn'].click();
t('closed_rot', __els['bigShowWrap'].attrs['data-rot']);
t('closed_maxh', __els['bigShowWrap'].style.maxHeight);
__els['bigShowBtn'].click();
t('reopen_rot', __els['bigShowWrap'].attrs['data-rot']);
t('reopen_tf', __els['bigShowWrap'].style.transform);

/* ==================== ③ 말하는 중 실시간 글씨 (interim) ==================== */
t('jb138', typeof window.JB138 === 'object' && window.JB138 !== null);
t('interim_src_ret', window.JB138.interim('src', '안녕하세요  이거'));
t('interim_src', __els['bigShowSrc'].textContent);
t('interim_tgt_ret', window.JB138.interim('tgt', 'สวัสดี'));
t('interim_tgt_kept', __els['bigShowSrc'].textContent);
window.JB138.interim('src', '안녕하세요 이거 얼마예요');
t('interim_grow', __els['bigShowSrc'].textContent);
window.JB138.interim('src', '');
t('interim_clear', __els['bigShowSrc'].textContent);
/* 닫혀 있으면 아무것도 건드리지 않는다 */
__els['bigShowCloseBtn'].click();
t('interim_closed_ret', window.JB138.interim('src', '안녕'));
t('interim_closed_text', __els['bigShowSrc'].textContent);
/* 회전 상태에서도 실시간 글씨가 그대로 보인다 */
__els['bigShowBtn'].click();
__els['bigRotateBtn'].click();
window.JB138.interim('src', '가로로 눕혀도 실시간');
t('interim_rot', __els['bigShowSrc'].textContent);
__els['bigShowCloseBtn'].click();

/* ==================== ④ 🍽️ 메뉴판 사진찍기 = 원스텝 ==================== */
aiPhotoB64 = '';
toasts.length = 0;
__albumClicks = 0; __camClicks = 0;
__els['aiMenuBtn'] = __els['aiMenuBtn'] || null;
__els['aiMenuOrderBtn'].click();
t('menu_toast', toasts.length && toasts[toasts.length - 1]);
t('menu_cam', __camClicks === 1 && __albumClicks === 0);
t('menu_pending', v136MenuPending === true);
t('menu_box_closed', __els['aiMenuBox'].hidden === true);

/* 사진이 붙으면 (attachAiPhoto 가 v136MenuPending 을 보고 부르는 길) 추가 버튼 없이 체크리스트 */
aiPhotoB64 = 'AAA';
__aiReply = '```json\n[{"native":"ต้มยำกุ้ง","ko":"똠얌꿍","price":"฿180"},'
          + '{"native":"ผัดไทย","ko":"팟타이","price":"120"}]\n```';
v136MenuRun();                       /* attachAiPhoto 가 사진을 붙이자마자 부르는 것과 같은 호출 */
t('menu_auto_box', __els['aiMenuBox'].hidden === false);
t('menu_auto_rows', __els['aiMenuList'].children.length);
t('menu_auto_first_check', __els['aiMenuList'].children[0].children[0].checked === true);
t('menu_pending_cleared', v136MenuPending === false);

/* 사진이 이미 있으면 누르는 즉시 읽는다 (카메라를 다시 열지 않는다) */
__camClicks = 0; __albumClicks = 0;
__els['aiMenuList'].children = [];
__els['aiMenuOrderBtn'].click();
t('menu_instant_cam', __camClicks === 0);
t('menu_instant_rows', __els['aiMenuList'].children.length);
'''


def run_quickjs():
    ctx = quickjs.Context()
    ctx.eval(HARNESS)
    ctx.eval(grab('v153 fast-ai'))          # v153: 사진·메뉴 상수(AI_MENU_MAX_TOKENS · aiPhotoResizeOpts)
    ctx.eval(logic_block)
    ctx.eval(wire_block)
    ctx.eval(TESTS)
    return json.loads(ctx.eval('JSON.stringify(r)'))


res = run_quickjs()

print('v138 🔍 크게 네 가지 + 🍽️ 메뉴판 사진찍기 검사 —', path)

# ======================================================================
# ① 마크업 — 진짜 전체화면 · 2줄 버튼 · 🔄 90°
# ======================================================================
big_css = html[html.index('/* 🔍 크게 — 화면 전체를 채우는 큰 글씨'):html.index('#bigShowBar button:active')]
bar_mod = html[html.index('<div id="bigShowModal" hidden>'):html.index('<!-- ==== /v136 🔍 크게 ==== -->')]

check('mk_modal_full_w', 'width:100vw' in big_css, '폭 100vw — 화면 꽉')
check('mk_modal_full_h', 'height:100dvh' in big_css, '높이 100dvh — 주소창까지 꽉')
check('mk_modal_pad', 'padding:12px' in big_css, '안쪽 여백 12px 만')
check('mk_modal_radius', 'border-radius:0' in big_css, '카드 모서리 없이 (전체화면)')
check('mk_stage_nopad', '#bigShowStage{flex:1 1 auto;min-height:0;display:flex;align-items:center;justify-content:center;\n    padding:0;' in html,
      '가운데 단 여백 0')
check('mk_bar_column', '#bigShowBar{flex:0 0 auto;display:flex;flex-direction:column;gap:8px;' in html,
      '아래 컨트롤이 세로 2줄')
check('mk_lang_row', 'id="bigLangRow"' in html and 'id="bigCtlRow"' in html, '1줄 #bigLangRow · 2줄 #bigCtlRow')
check('mk_row_order', big_css.index('#bigLangRow,#bigCtlRow') > 0 and
      bar_mod.index('bigLangRow') < bar_mod.index('bigCtlRow'), '언어 줄이 위, 버튼 줄이 아래')
check('mk_src_in_lang_row', bar_mod.index('bigLangRow') < bar_mod.index('bigSrcMicBtn') < bar_mod.index('bigTgtMicBtn')
      < bar_mod.index('bigCtlRow'), '1줄 = 한국어 · 태국어')
check('mk_rotate_btn', 'id="bigRotateBtn"' in html and '🔄 90°' in html, '🔄 90° 버튼')
check('mk_rotate_in_ctl_row', bar_mod.index('bigCtlRow') < bar_mod.index('bigRotateBtn') < bar_mod.index('bigShowCloseBtn'),
      '2줄 = 🔄 90° 옆에 ✕ 닫기 (닫기와 분리)')
check('mk_rotate_after_close', bar_mod.index('bigRotateBtn') < bar_mod.index('bigShowCloseBtn'), '닫기 버튼이 오른쪽')
check('mk_bar_outside_stage', bar_mod.index('</div>\n  <div id="bigShowHint"') < bar_mod.index('id="bigShowBar"'),
      '버튼 줄은 회전 상자(#bigShowWrap) 밖에 있다 — 누르기 편하게 정방향')
check('css_wrap_rotate', 'transform-origin:center center' in big_css, '#bigShowWrap 이 회전 중심')
check('css_rotate_btn', '#bigRotateBtn{flex:1 1 0;background:rgba(255,106,24,.14)' in html, '회전 버튼 색 구분')
check('mk_no_lock_word', 'bigShowLockBtn' not in html, '"켜놓기" 글씨 버튼 없음 (v136 그대로)')

# ======================================================================
# ② JS 배선 (정적)
# ======================================================================
check('js_fit', 'function fitBigShowFont(' in html, '글씨 크기 재계산 fitBigShowFont')
check('js_fit_avail', "var avail = bsText.clientWidth || window.innerWidth || 360;" in html,
      '회전한 폭으로 글씨 크기를 계산')
check('js_apply_rot', 'function bsApplyRot(' in html, '회전 적용 bsApplyRot')
check('js_rot_swap', 'var w = sideways ? vh : vw, h = sideways ? vw : vh;' in html,
      '90°/270° 는 폭·높이를 맞바꾼다')
check('js_rot_transform', "wrap.style.transform = 'rotate(' + bsRot + 'deg)';" in html, '글씨 상자만 회전')
check('js_rot_cycle', 'bsRot = (bsRot + 90) % 360;' in html, '0→90→180→270→0 순환')
check('js_rot_reset_open', 'bsResetRot();          // v138: 열 때는 언제나 0° (정방향)' in html, '열 때 0° 로')
check('js_rot_reset_close', 'bsResetRot();          // v138: 닫을 때도 0° 로 되돌려 둔다' in html, '닫을 때 0° 로')
check('js_rot_click', "q('bigRotateBtn').addEventListener('click', function(){ bsRotate(); })" in html,
      '🔄 90° 누르면 회전')
check('js_resize_rot', 'if(bsModal && !bsModal.hidden) bsApplyRot();' in html, '화면이 바뀌면 다시 맞춘다')
check('js_jb138', 'window.JB138 = { VERSION:138,' in html, 'window.JB138 창구')
check('js_interim_fn', 'function bsInterimPaint(' in html, '실시간 조각 그리기 bsInterimPaint')
check('js_interim_mark', "bsSrc.textContent = t ? ('🎙️ ' + t) : '';" in html, '"🎙️ …" 로 원문 자리에')
check('js_interim_src_only', "if(w === 'tgt') return false;" in html, '도착어 조각은 큰 글씨 쪽이 맡는다')
check('js_interim_hook_main', html.count('window.JB138.interim(w, curTxt)') >= 1, '켜놓기·수동 듣기 조각 → 큰 화면')
check('js_interim_hook_dialog', "window.JB138.interim('src', input.value)" in html, '자동 대화 조각 → 큰 화면')
check('js_interim_live_only', 'if(!bsModal || bsModal.hidden || !bsLive || !bsSrc) return false;' in html,
      '주문표 큰 화면(live=false)은 건드리지 않는다')

# ======================================================================
# ③ 🍽️ 메뉴판 사진찍기 (정적)
# ======================================================================
check('menu_label', '>🍽️ 메뉴판 사진찍기</button>' in html, '버튼 이름 = 🍽️ 메뉴판 사진찍기')
check('menu_label_pack_ko', "menuBtn:'🍽️ 메뉴판 사진찍기'" in html, '한국어 라벨 팩도 같은 이름')
check('menu_label_no_old', '🍽️ 메뉴판 주문표 만들기' not in html, '예전 이름은 남기지 않음')
check('menu_label_all_langs', html.count('menuBtn:') == 6 and
      sum(1 for m in re.findall(r"menuBtn:'([^']*)'", html) if '🍽️' in m) == 6, '6개 언어 모두 🍽️ 라벨')
check('menu_cam_open', "if(camIn){ camIn.value = ''; camIn.click(); }" in html, '누르면 카메라가 바로 열린다')
check('menu_auto_read', 'if(v136MenuPending && typeof v136MenuRun === \'function\'){ v136MenuPending = false; v136MenuRun(); return; }' in html,
      '사진이 붙으면 곧바로 메뉴 읽기 (추가 버튼 없음)')
check('menu_keep_photo_flow', "$('aiCamBtn').addEventListener('click'" in html and
      "$('aiAlbumBtn').addEventListener('click'" in html, '일반 📷 사진·🖼️ 앨범 설명 흐름은 그대로')

# ======================================================================
# ④ 회전 · 실시간 글씨 (quickjs 실행)
# ======================================================================
check('calc_open', res['open'] is True, '큰 화면 열림')
check('calc_open_rot', res['open_rot'] == '0', '열면 0°')
check('calc_open_tf', res['open_tf'] == 'rotate(0deg)', '처음엔 돌리지 않음 (%s)' % res['open_tf'])
check('calc_open_size', res['open_w'] == '360px' and res['open_h'] == '600px', '화면 크기 그대로 (%s × %s)' % (res['open_w'], res['open_h']))
check('calc_open_font', bool(res['open_font0']) and res['open_font0'].endswith('px'), '글씨 크기 자동 (%s)' % res['open_font0'])

check('calc_rot90', res['rot90'] == '90', '한 번 누르면 90°')
check('calc_rot90_tf', res['rot90_tf'] == 'rotate(90deg)', '글씨 상자가 90° (%s)' % res['rot90_tf'])
check('calc_rot90_swap', res['rot90_w'] == '600px' and res['rot90_h'] == '360px',
      '가로로 눕히면 폭·높이를 맞바꿔 화면을 꽉 (%s × %s)' % (res['rot90_w'], res['rot90_h']))
check('calc_rot90_maxh', res['rot90_maxh'] == '360px',
      'CSS max-height:100%% 에 막히지 않게 높이 상한도 px 로 (%s)' % res['rot90_maxh'])
check('calc_rot0_maxh', res['open_maxh'] == '600px', '0° 에서도 상한을 화면 높이로')
check('calc_reset_maxh', res['closed_maxh'] == '', '닫으면 높이 상한도 원래대로')
check('calc_rot90_btn', res['rot90_btn_fixed'] is True, '🔄 버튼은 정방향 그대로')
check('calc_rot90_attr', res['rot90_btn_attr'] == '90', '버튼에 지금 각도 표시')


def px(v):
    return float(re.sub(r'[^0-9.]', '', v)) if v else 0.0


# v140: 글씨 크기를 "상자에 들어오는 가장 큰 크기" 로 고르면서(최대 140px) 회전 뒤 높이가 낮아진 만큼
#   긴 문장은 몇 % 작아질 수 있다 — 같은 값을 고정하지 않고 "다시 계산되고, 0° 크기와 크게 다르지 않다" 를 본다.
check('calc_rot90_font', px(res['rot90_font']) > 0 and
      px(res['rot90_font']) >= px(res['open_font0']) * 0.9 and
      px(res['rot90_font']) <= px(res['open_font0']) * 1.2,
      '눕히면 바뀐 폭·높이로 글씨를 다시 계산 (%s → %s)' % (res['open_font0'], res['rot90_font']))
check('calc_rot180', res['rot180'] == '180' and res['rot180_w'] == '360px' and res['rot180_h'] == '600px',
      '두 번 = 180° (거꾸로 · 세로 그대로)')
check('calc_rot270', res['rot270'] == '270' and res['rot270_w'] == '600px', '세 번 = 270° (반대 가로)')
check('calc_rot360', res['rot360'] == '0' and res['rot360_w'] == '360px', '네 번 = 0° 로 돌아온다')
check('calc_rot_again', res['rot_again90'] == '90', '닫기 전에 돌려 두고')
check('calc_closed_rot', res['closed_rot'] == '0', '닫으면 0° 로 정리')
check('calc_reopen_rot', res['reopen_rot'] == '0' and res['reopen_tf'] == 'rotate(0deg)', '다시 열면 정방향 0°')

check('calc_jb138', res['jb138'] is True, 'window.JB138')
check('calc_interim_ret', res['interim_src_ret'] is True, '말하는 중 조각을 그린다')
check('calc_interim_text', res['interim_src'] == '🎙️ 안녕하세요 이거', '원문 자리에 "🎙️ …" (%s)' % res['interim_src'])
check('calc_interim_tgt', res['interim_tgt_ret'] is False and res['interim_tgt_kept'] == '🎙️ 안녕하세요 이거',
      '도착어 조각은 원문 자리를 건드리지 않는다')
check('calc_interim_grow', res['interim_grow'] == '🎙️ 안녕하세요 이거 얼마예요', '말이 이어지면 글씨도 이어진다')
check('calc_interim_clear', res['interim_clear'] == '', '조각이 비면 지운다')
check('calc_interim_closed', res['interim_closed_ret'] is False and res['interim_closed_text'] == '',
      '닫힌 뒤에는 그리지 않는다')
check('calc_interim_rot', res['interim_rot'] == '🎙️ 가로로 눕혀도 실시간', '가로로 눕혀도 실시간 글씨')

check('calc_menu_toast', '메뉴판을 찍어' in (res['menu_toast'] or ''), '먼저 찍으라고 알린다')
check('calc_menu_cam', res['menu_cam'] is True, '카메라가 바로 열린다 (앨범 아님)')
check('calc_menu_pending', res['menu_pending'] is True, '찍은 사진을 기다린다')
check('calc_menu_box_closed', res['menu_box_closed'] is True, '사진 전에는 체크리스트를 열지 않는다')
check('calc_menu_auto_box', res['menu_auto_box'] is True, '사진이 붙으면 체크리스트가 바로 뜬다')
check('calc_menu_auto_rows', res['menu_auto_rows'] == 2, '메뉴 %s개 읽음' % res['menu_auto_rows'])
check('calc_menu_auto_check', res['menu_auto_first_check'] is True, '첫 메뉴는 체크된 채로')
check('calc_menu_pending_clear', res['menu_pending_cleared'] is True, '읽고 나면 대기 상태 해제')
check('calc_menu_instant_cam', res['menu_instant_cam'] is True, '사진이 이미 있으면 카메라를 다시 열지 않는다')
check('calc_menu_instant_rows', res['menu_instant_rows'] == 2, '누르는 즉시 메뉴를 읽는다')

# ======================================================================
# ⑤ 버전 · 파일 동일 · 문법
# ======================================================================
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 138')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.3.8')
check('ver_footer', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.4.3')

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
