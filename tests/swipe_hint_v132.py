# -*- coding: utf-8 -*-
"""v132 검사 — ① 3865줄 멈춤 버그(TypeError: ... reading 'off') ② 양쪽 화면 끝 동그라미 화살표 안내
③ 위쪽 오프라인팩 줄 한 줄 꽉 차게.

준 신고(2026-12-15, v131 APK 실기기)
  \"⚠️ 진단: boot=0 ok=1 diag=ok err=Uncaught TypeError: Cannot read properties of undefined
   (reading 'off')@3865\" — 무료판 화면에 버튼이 거의 다 먹통.
  → 2번 <script> 의 2810행 wireCleanSettings() 가 곧바로 paintCleanSettings() 를 부르고,
    그 안의 paintAiCleanChip → fitAiChip → aiChipLabels 가 3853행보다 **먼저** 불렸다.
    var AI_CHIP_LONG_KO 는 호이스팅만 된 상태(undefined)라 pack.off 에서 TypeError,
    그 뒤 renderPhrases·버튼 배선까지 통째로 건너뛰었다.

준 요청(2026-12-15)
  · \"오른쪽 왼쪽 양쪽화면 끝부분에 연하게 오른쪽 왼쪽으로 동그라미안에 화살표 모양 아이콘
     표시해줄래? Ai도우미랑 대화 기능 알려주는.\"
  · \"그리고 위에 오프라인팩 라인 한줄 꽉차게 만들어줘.\"

검사 항목
  ① 호이스팅 안전 — AI_CHIP_LONG_KO/EN 초기화가 아직 안 끝난 상태로 aiChipLabels 를 불러도
     터지지 않고 기본 라벨을 돌려준다 (v131 이면 TypeError)
  ② 순서 — v124 라벨 블록이 부트 초기화(wireCleanSettings)보다 위에 있다
  ③ 힌트 — 마크업(id·role·화살표·라벨) · CSS(z-index 30 · v137 디자인) · 탭하면 음성 대화/🚆 나라별 교통 ·
     창이 열려 있으면 숨김 · Enter/Space 도 동작

v137 재디자인(2026-12-15) — 준 요청
  \"Ai불러내는 오른쪽 왼쪽 버튼이 너무 안보이고 옆에 말하기 버튼이 눌릴거 같은데 위치를 조금만
   위로 올리고 사각형 모서리 라운드 모양으로 바꿔보자\"
  → 위치 top 50% → 31% (🎤 누르고 말하기 · 🔒 켜놓기 와 떨어짐) · 동그라미(radius 50%, opacity .42)
    → 모서리 둥근 세로 탭(radius 12px · 32×54 · padding 6px 2px · 주황 테두리 1.5px · 흰 바탕 .92
    · opacity .82 · 다크 모드 대응). 동작(탭·스와이프·모달 열리면 숨김)은 v132 그대로.
    ③의 CSS 검사를 새 디자인 값으로 갱신했다.
  ④ 상단 줄 — .topacts 가 좌우로 꽉 찬다 (space-between + 각 버튼 flex:1 0 auto)
  ⑤ index.html = assets/index.html · esprima · 버전 144 / 1.4.3

  python3 tests/swipe_hint_v132.py [index.html 경로]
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

ASSETS = os.path.join(ROOT, 'android/app/src/main/assets/index.html')
GRADLE = os.path.join(ROOT, 'android/app/build.gradle.kts')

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


print('v132 검사 —', path)

LABELS = grab('v124 top labels')
HINTS = grab('v132 swipe hints js')

# =====================================================================
# ① 호이스팅 안전 — 초기화 전에 불려도 죽지 않는다
# =====================================================================
LABELS_PRE = r'''
var uiLang = 'ko';
var UI_I18N = { ko: { offline: '오프라인팩', aiCleanChipOn: '🤖 켜짐', aiCleanChipOff: '🤖 꺼짐' },
                en: { offline: 'Offline', aiCleanChipOn: '🤖 On', aiCleanChipOff: '🤖 Off' } };
function uiT(k){ var p = UI_I18N[uiLang] || {}; return p[k] || UI_I18N.en[k] || UI_I18N.ko[k] || ''; }
function aiUiText(k, fb){ var s = uiT(k); return s || fb; }
var chip = { textContent: '', classList: { toggle: function(){}, remove: function(){}, contains: function(){ return false; } } };
function aiEl(id){ return (id === 'aiCleanChip') ? chip : null; }
var document = { querySelector: function(){ return null; } };
var R = {};
'''

# 호이스팅 상태 흉내 — var 선언만 남기고 초기화를 지운다 (v131 부트 순서가 이 상태로 함수를 불렀다)
HOISTED = re.sub(r"var (AI_CHIP_LONG_(?:KO|EN)) = \{[^}]*\};", r"var \1;", LABELS)
hoisted_js = LABELS_PRE + HOISTED + r'''
var err = '';
try{
  R.off_ko = aiChipLabels(false);
  R.on_ko = aiChipLabels(true);
  uiLang = 'en';
  R.off_en = aiChipLabels(false);
  uiLang = 'ko';
  R.fit = fitAiChip(false);
}catch(e){ err = String(e && e.message || e); }
R.err = err;
JSON.stringify(R);
'''
hoisted = json.loads(quickjs.Context().eval(hoisted_js))
check('hoist_no_error', hoisted.get('err') == '', '초기화 전 호출도 안 터진다 (%r)' % (hoisted.get('err'),))
off_ko = hoisted.get('off_ko') or {}
on_ko = hoisted.get('on_ko') or {}
off_en = hoisted.get('off_en') or {}
check('hoist_long_off', off_ko.get('long') == '🤖 말 보정 꺼짐', repr(off_ko.get('long')))
check('hoist_long_on', on_ko.get('long') == '🤖 말 보정 켜짐', repr(on_ko.get('long')))
check('hoist_short', off_ko.get('short') == '🤖 꺼짐', repr(off_ko.get('short')))
check('hoist_en', off_en.get('long') == '🤖 Fix off', repr(off_en.get('long')))
check('hoist_fit', hoisted.get('fit') == '🤖 말 보정 꺼짐', repr(hoisted.get('fit')))
check('hoist_fallback_src', 'AI_CHIP_LONG_KO || { on:' in LABELS and 'AI_CHIP_LONG_EN || { on:' in LABELS,
      '함수 안에 안전 폴백이 있다')

# 정상 순서(초기화 끝난 뒤)에는 지금까지처럼 긴 라벨
normal = json.loads(quickjs.Context().eval(
    LABELS_PRE + LABELS + "\nvar e2=''; try{ R.long = aiChipLabels(true).long; }catch(e){ e2=String(e); } R.err=e2; JSON.stringify(R);"))
check('normal_long', normal.get('long') == '🤖 말 보정 켜짐' and normal.get('err') == '', repr(normal.get('long')))

# =====================================================================
# ② 순서 — 라벨 블록이 부트 초기화보다 먼저 실행된다
# =====================================================================
i_labels = html.index('var AI_CHIP_LONG_KO')
i_labels_end = html.index('/* ==== /v124 top labels ==== */')
i_v118 = html.index('/* ==== v118 clean-settings')
i_wire = html.index('(function wireCleanSettings()')
i_paint_call = html.index('\n    paintCleanSettings();\n  })();')
check('order_labels_first', i_labels_end < i_v118,
      'v124 라벨 블록(%d) < v118 clean-settings(%d)' % (i_labels_end, i_v118))
check('order_vars_first', i_labels < i_wire,
      'AI_CHIP_LONG_KO(%d) < wireCleanSettings(%d)' % (i_labels, i_wire))
check('order_paint_call', i_labels < i_paint_call,
      '첫 paintCleanSettings 호출(%d) 보다 라벨 초기화가 앞선다' % i_paint_call)
check('order_src_paint_chip', 'paintAiCleanChip()' in html[html.index('function paintCleanSettings'):html.index('function paintCleanSettings') + 700],
      'paintCleanSettings 가 칩을 그린다 (그래서 순서가 중요)')
check('order_src_fit', 'var txt = fitAiChip(on);' in html[html.index('function paintAiCleanChip'):html.index('function paintAiCleanChip') + 900],
      'paintAiCleanChip → fitAiChip → aiChipLabels 경로')

# =====================================================================
# ③ 힌트 마크업 · CSS
# =====================================================================
check('html_swipeHintLeft', 'id="swipeHintLeft"' in html, '#swipeHintLeft')
check('html_no_swipeHintRight', 'class="v178assist" id="swipeHintRight"' in html
      and 'touch-action:none' in html, 'v178: 오른쪽 비서 책갈피는 얇은 드래그 탭 (누르면 안 열림)')
markup_left = html[html.index('id="swipeHintLeft"') - 200:html.index('id="swipeHintLeft"') + 400]
check('html_div_left', 'role="button"' in markup_left and 'tabindex="0"' in markup_left, '왼쪽: role=button · tabindex')
check('html_not_button_tag', re.search(r'<button[^>]*id="swipeHint(Left|Right)"', html) is None,
      '<button> 이 아니다 (손날 스와이프를 막지 않는다)')
check('html_arrow_left', '›' in markup_left, '왼쪽 동그라미 › (왼쪽→오른쪽)')
check('html_label_left', '>대화<' in markup_left, "왼쪽 라벨 '대화'")
check('html_aria_left', 'AI 음성 대화' in markup_left, '왼쪽 설명 = AI 음성 대화')
check('html_class', 'class="swipehint left"' in html, 'swipehint left')

hint_css = grab('v132 swipe hints css')
check('css_fixed', 'position:fixed' in hint_css, '화면에 고정')
# v137 준 요청: "위치를 조금만 위로 올리고 사각형 모서리 라운드 모양으로" — 50%(말하기 버튼 옆) → 31%
check('css_top_31', 'top:31%' in hint_css and 'top:50%' not in hint_css,
      '화면 위쪽 31% (말하기 버튼과 떨어짐)')
check('css_center_y', 'translateY(-50%)' in hint_css, '31% 지점이 탭의 세로 가운데')
check('css_sides', '.swipehint.left{left:' in hint_css and '.swipehint.right{right:' in hint_css, '좌우 끝')
check('css_visible', re.search(r'opacity:\s*\.8\d*', hint_css) is not None
      and re.search(r'opacity:\s*\.(?:4|5)\d*', hint_css) is None, '또렷하게 (opacity .82)')
check('css_radius_12', 'border-radius:12px' in hint_css and 'border-radius:50%' not in hint_css,
      '모서리 둥근 사각형 12px (동그라미 아님)')
check('css_size', re.search(r'width:\s*32px', hint_css) is not None
      and re.search(r'min-height:\s*54px', hint_css) is not None
      and 'padding:6px 2px' in hint_css, '세로로 살짝 긴 탭 32×54 · padding 6px 2px')
check('css_border_accent', 'border:1.5px solid rgba(232,98,42,.45)' in hint_css, '주황 테두리 1.5px 45%')
check('css_bg_white', 'background:rgba(255,255,255,.92)' in hint_css, '은은한 흰 바탕 .92')
check('css_dark_mode', 'prefers-color-scheme: dark' in hint_css and 'html[data-theme="dark"] .swipehint' in hint_css,
      '다크 모드 바탕·테두리')
check('css_circle_flat', re.search(r'\.swipehint \.shcircle\{[^}]*border:0[^}]*background:transparent', hint_css) is not None,
      'shcircle 은 테두리·배경 없는 화살표 자리')
check('css_tap_anywhere', 'cursor:pointer' in hint_css and 'box-sizing:border-box' in hint_css,
      '탭 전체가 눌리는 둥근 사각형')
check('css_hidden', '.swipehint[hidden]{display:none}' in hint_css, '숨김 처리')
check('css_z', re.search(r'z-index:\s*30', hint_css) is not None
      and '.promodal{position:fixed;inset:0;background:rgba(0,0,0,.45);z-index:90' in html,
      'z-index 30 < 모달 90 (창이 열리면 뒤로 간다)')

# =====================================================================
# ③' 힌트 동작 — 탭하면 열린다 · 창이 열려 있으면 숨는다
# =====================================================================
HINT_PRE = r'''
var __els = {}, __calls = { voice: 0, ai: 0, transit: 0 }, __modalOpen = false, __notes = [];
function __mk(id){
  return { id: id, hidden: false, textContent: '', nodeName: 'DIV', style: {},
           _h: {},
           addEventListener: function(ev, fn){ (this._h[ev] = this._h[ev] || []).push(fn); },
           fire: function(ev, arg){ (this._h[ev] || []).forEach(function(f){ f(arg); }); } };
}
/* v172: 진짜 화면과 같게 — 마크업에 있는 id 만 요소가 있고, 없는 id 는 null 이다.
   (예전 하네스는 무엇이든 만들어 줘서, v168 에서 지운 #swipeHintRight 에 배선해도
    'missing:click' 이 안 보였다 = 실기기에서만 빨간 진단 배지가 뜨던 이유) */
var __REAL = __REAL_IDS__;
function $(id){ if(!__REAL[id]) return null; if(!__els[id]) __els[id] = __mk(id); return __els[id]; }
function jbNote(msg){ __notes.push(String(msg)); }
function jbWireEl(el, ev, fn){
  if(!el || !el.addEventListener){ __notes.push('missing:' + ev); return null; }
  el.addEventListener(ev, fn); return el;
}
function aiSwipeModalOpen(){ return __modalOpen; }
function aiSwipeOpenVoice(){ __calls.voice++; __modalOpen = true; }
function aiSwipeOpenTransit(){ __calls.transit++; __modalOpen = true; }
function aiSwipeOpenAssistant(){ __calls.ai++; __modalOpen = true; return true; }   // v165: 오른쪽 = 🧳 여행 비서
var document = { body: null, getElementById: function(id){ return __els[id] || null; } };
function openAiModal(){ __calls.ai++; }
function openTransitModal(){ __calls.transit++; }
function openAiVoiceModal(){ __calls.voice++; }
var R = {};
'''
HINT_TEST = r'''
/* 부팅 때 — 있는 손잡이(왼쪽 위 대화 · 왼쪽 아래 대중교통)만 배선하고,
   v168 에서 지운 오른쪽 손잡이(#swipeHintRight)에는 아무 것도 걸지 않는다 */
R.listener_l = (__els['swipeHintLeft']._h['click'] || []).length;
R.listener_t = (__els['swipeHintTransit']._h['click'] || []).length;
R.listener_r = __els['swipeHintRight'] ? (__els['swipeHintRight']._h['click'] || []).length : null;
R.listener_key = (__els['swipeHintLeft']._h['keydown'] || []).length;
R.listener_key_t = (__els['swipeHintTransit']._h['keydown'] || []).length;
R.wired = R.listener_l === 1 && R.listener_t === 1 && R.listener_r === 0;   // v178: 오른쪽은 드래그 전용 = click 배선 0
/* v172 준 신고: err=missing:click; missing:keydown — 없는 요소에 배선하며 남긴 기록 */
R.notes = __notes.slice(0);

/* 왼쪽 동그라미 → 음성 대화 */
__modalOpen = false; __calls.voice = 0; __calls.transit = 0;
R.tap_left = swipeHintTap('left') === 'voice' && __calls.voice === 1 && __calls.transit === 0;
/* 오른쪽 동그라미 → AI 도우미 */
__modalOpen = false; __calls.voice = 0; __calls.transit = 0; __calls.ai = 0;
R.tap_right = swipeHintTap('right') === '' && __calls.ai === 0 && __calls.transit === 0 && __calls.voice === 0;   // v178: 탭으로는 안 열린다
/* 클릭 리스너로도 같은 일 (실제 탭 경로) */
__modalOpen = false; __calls.voice = 0; __calls.transit = 0; __calls.ai = 0;
__els['swipeHintLeft'].fire('click');
R.click_left = __calls.voice === 1;
__modalOpen = false; __calls.voice = 0; __calls.transit = 0; __calls.ai = 0;
__els['swipeHintTransit'].fire('click');
R.click_transit = __calls.transit === 1;
/* 창이 열려 있으면 아무 것도 열지 않고, 두 동그라미를 숨긴다 */
__modalOpen = true; __calls.voice = 0; __calls.transit = 0;
R.tap_modal = swipeHintTap('right') === '' && __calls.transit === 0 && __calls.voice === 0;
R.hidden_l = __els['swipeHintLeft'].hidden === true;
R.hidden_t = __els['swipeHintTransit'].hidden === true;
/* 창을 닫으면 다시 보인다 */
__modalOpen = false;
R.shown = paintSwipeHints() === false
          && __els['swipeHintLeft'].hidden === false && __els['swipeHintTransit'].hidden === false;
/* 없는 오른쪽 손잡이를 숨기려 해도 터지지 않는다 */
R.paint_ok = (typeof paintSwipeHints() === 'boolean');
/* 값이 같으면 hidden 을 다시 쓰지 않는다 (MutationObserver 무한 반복 방지) */
R.same_no_write = setSwipeHintHidden({ hidden: true }, true) === false;
R.same_no_write2 = setSwipeHintHidden({ hidden: false }, false) === false;
R.diff_writes = setSwipeHintHidden({ hidden: false }, true) === true;
/* Enter/Space 로도 열린다 (웹 접근성) */
__modalOpen = false; __calls.voice = 0;
var prevented = 0;
var ev = { key: 'Enter', preventDefault: function(){ prevented++; } };
swipeHintKey('left')(ev);
R.key_enter = __calls.voice === 1 && prevented === 1;
__modalOpen = false; __calls.voice = 0;
swipeHintKey('left')({ key: 'a' });
R.key_other = __calls.voice === 0;
JSON.stringify(R);
'''
REAL_IDS = {i: True for i in re.findall(r'id="([^"]+)"', html)}
HINT_PRE = HINT_PRE.replace('__REAL_IDS__', json.dumps(REAL_IDS))
hint = json.loads(quickjs.Context().eval(HINT_PRE + HINTS + HINT_TEST))
check('js_wired', hint.get('wired') is True, 'v178: 왼쪽 두 손잡이에만 배선 (오른쪽 책갈피는 드래그 전용)')
check('js_listener', hint.get('listener_l') == 1 and hint.get('listener_t') == 1, 'click 하나씩')
check('js_listener_none_right', hint.get('listener_r') == 0, 'v178: #swipeHintRight 에 click 배선 0 (밀어야 열린다)')
check('js_keylistener', hint.get('listener_key') == 1 and hint.get('listener_key_t') == 1, 'keydown 하나씩')
check('js_no_missing_notes', hint.get('notes') == [], 'v172: 부팅 배선에서 missing: 기록 0 (%s)' % (hint.get('notes'),))
check('js_tap_left', hint.get('tap_left') is True, '왼쪽 탭 → openAiVoiceModal')
check('js_tap_right', hint.get('tap_right') is True, 'v178: 오른쪽 탭으로는 비서가 열리지 않는다 (밀어야 열림)')
check('js_click', hint.get('click_left') is True and hint.get('click_transit') is True, '클릭 이벤트 경로')
check('js_modal_blocks', hint.get('tap_modal') is True, '창이 열려 있으면 열지 않는다')
check('js_hidden', hint.get('hidden_l') is True and hint.get('hidden_t') is True, '창이 열리면 숨긴다')
check('js_shown', hint.get('shown') is True, '창을 닫으면 다시 보인다')
check('js_no_loop', hint.get('same_no_write') is True and hint.get('diff_writes') is True,
      '같은 값이면 hidden 을 다시 쓰지 않는다')
check('js_key', hint.get('key_enter') is True and hint.get('key_other') is True, 'Enter 는 열고 다른 키는 무시')

check('src_uses_swipe_helpers', 'aiSwipeOpenVoice' in HINTS and 'aiSwipeOpenTransit' in HINTS,
      '스와이프와 같은 두 동작을 쓴다 (v141: 오른쪽 = 나라별 교통)')
check('src_mutation_watch', 'MutationObserver' in HINTS and "attributeFilter: ['hidden']" in HINTS,
      '모달 hidden 변화를 따라 숨김')
check('src_not_blocked', "'swipehint'" not in html[html.index('var AI_SWIPE_BLOCK_CLASSES'):html.index('var AI_SWIPE_BLOCK_CLASSES') + 200],
      'AI_SWIPE_BLOCK_CLASSES 에 없다 (스와이프 살아 있음)')
check('src_tap_wired', 'jbWireEl(h.el, \'click\'' in HINTS and 'if(!h.el) return;' in HINTS,
      'v172: 있는 손잡이만 jbWireEl 로 배선 (없는 것은 건너뛴다)')

# =====================================================================
# ④ 상단 줄 꽉 차게
# =====================================================================
topacts_css = re.search(r'\.topacts\{([^}]*)\}', html).group(1)
check('row_full_width', 'width:100%' in topacts_css, '폭 100%')
check('row_between', 'justify-content:space-between' in topacts_css, '남는 폭을 고르게 나눔')
check('row_not_right', 'justify-content:flex-end' not in topacts_css, '오른쪽 정렬을 쓰지 않는다')
check('row_grow', re.search(r'\.topacts > \*\{flex:1 0 auto', html) is not None, '버튼이 남는 폭을 나눠 가진다')
check('row_nowrap', 'flex-wrap:nowrap' in topacts_css, '한 줄 유지')
check('row_scroll', 'overflow-x:auto' in topacts_css, '좁은 폰은 가로 스크롤 폴백')
check('row_chip_grow', re.search(r'#aiCleanChip\{flex:1 0 auto', html) is not None, '🤖 칩도 같이 늘어난다')
check('row_block_marker', '/* ==== /v132 top full row ==== */' in html, 'v132 블록 경계')

# =====================================================================
# ⑤ 파일 · 문법 · 버전
# =====================================================================
blocks = re.findall(r'<script(?:\\s[^>]*)?>(.*?)</script>', html, re.S)
bad = []
for i, b in enumerate(blocks):
    try:
        esprima.parseScript(b)
    except Exception as ex:                       # noqa: BLE001
        bad.append('block%d: %s' % (i, ex))
check('esprima', not bad, ('%d 블록 통과' % len(blocks)) if not bad else '; '.join(bad))

sha_root = hashlib.sha256(open(path, 'rb').read()).hexdigest()
sha_asset = hashlib.sha256(open(ASSETS, 'rb').read()).hexdigest()
check('assets_same', sha_root == sha_asset, '%s / %s (%d bytes)' % (sha_root[:16], sha_asset[:16], len(open(path, 'rb').read())))

gradle = open(GRADLE, encoding='utf-8').read()
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 138')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.3.8')
check('boot_done', 'window.__bootDone = true;' in html, '부트 완료 표시는 그대로')

print()
print('index.html sha256 :', sha_root)
if fails:
    print('실패 %d / %d' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
