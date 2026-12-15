# -*- coding: utf-8 -*-
"""v165 검사 — ① 왼쪽 두 탭(대중교통·대화) + 오른쪽 비서 탭 + 여행 비서 오른쪽 슬라이드 + 첫 화면 peek
② 홈 화면(안드로이드) 수동 모드 위젯 🐝 June bee 빠른 번역
③ 낙서장 ↩️ 이전 · ↪️ 앞으로 (실행 검사)

준 요청(2026-12-16)
  · "번역 칸 안에 있던 🧳 여행 비서 버튼 삭제 — 메인 화면을 더 넓고 깔끔하게"
  · "왼쪽 가장자리 탭 2개(위아래로 한 칸 정도 간격): › 대화 · › 대중교통"
  · "오른쪽 ‹ 비서 — 누르거나 오른쪽→왼쪽 스와이프하면 여행 비서(#aiModal)가 오른쪽에서
     왼쪽으로 부드럽게 슬라이드돼서 열림"
  · "앱 첫 실행 때 오른쪽에서 여행 비서 페이지 가장자리가 살짝(48~64px) 나왔다가 0.8초 뒤
     다시 쏙 들어가는 애니메이션 1회"
  · "7개 국어(ko/en/ja/zh/th/vi/es) 대응"
  · "홈 화면 위젯: 🎤 내 말(수동) = EXTRA_WIDGET_MIC 'left' · 🎤 상대 말 = 'right' —
     앱이 열리자마자 그쪽 수동 모드 마이크가 즉시 켜지고, 버튼 글자는 앱의 지금 언어를 따른다"
  · "낙서장 도구 줄에 ↩️ 이전(Undo) · ↪️ 앞으로(Redo) — 획마다 스냅샷, 더 갈 곳이 없으면 흐리게"

  python3 tests/v165_widget_and_swipe.py [index.html 경로]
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
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets/index.html')
ANDROID = os.path.join(ROOT, 'android')
GRADLE = open(os.path.join(ANDROID, 'app/build.gradle.kts'), encoding='utf-8').read()
MANIFEST = open(os.path.join(ANDROID, 'app/src/main/AndroidManifest.xml'), encoding='utf-8').read()
KT = os.path.join(ANDROID, 'app/src/main/java/com/junseongwon/translatorvoice')
MAIN_KT = open(os.path.join(KT, 'MainActivity.kt'), encoding='utf-8').read()
WIDGET_KT_PATH = os.path.join(KT, 'QuickTranslateWidget.kt')
WIDGET_KT = open(WIDGET_KT_PATH, encoding='utf-8').read() if os.path.exists(WIDGET_KT_PATH) else ''
WIDGET_XML = open(os.path.join(ANDROID, 'app/src/main/res/layout/widget_quick_translate.xml'),
                  encoding='utf-8').read()
WIDGET_INFO = open(os.path.join(ANDROID, 'app/src/main/res/xml/quick_translate_widget_info.xml'),
                   encoding='utf-8').read()
STRINGS = open(os.path.join(ANDROID, 'app/src/main/res/values/strings.xml'), encoding='utf-8').read()

fails = []
checks = [0]


def check(name, condition, detail=''):
    checks[0] += 1
    if condition:
        print('  OK   %-34s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-34s %s' % (name, detail))


def block(a, b, start=0):
    i = html.find(a, start)
    if i < 0:
        return ''
    j = html.find(b, i)
    if j < 0:
        return ''
    return html[i:j + len(b)]


print('v165 검사 —', path)

SWIPE = block('/* ==== v130 swipe gesture', '/* ==== /v130 swipe gesture ==== */')
HINTS = block('/* ==== v132 swipe hints js', '/* ==== /v132 swipe hints js ==== */')
WIDGET = block('/* ==== v165 오른쪽 비서 슬라이드', '/* ==== /v165 widget + swipe ==== */')
PADJS = block('/* ==== v165 낙서장', '/* ==== /v165 pad undo/redo ==== */')
PADMK = block('<div class="toolmodal" id="padModal" hidden>', '<!-- ==== /v159 ✏️ 낙서장 + 🎙️ 녹음기 ==== -->')
HINTMK = block('<!-- ==== v132 swipe hints markup', '<!-- ==== /v132 swipe hints markup ==== -->')
HINTCSS = block('/* ==== v165 왼쪽 탭 두 칸', '/* ==== /v165 swipe layout css ==== */')

check('blk_swipe', len(SWIPE) > 3000, '%d 바이트' % len(SWIPE))
check('blk_hints', len(HINTS) > 2500, '%d 바이트' % len(HINTS))
check('blk_widget_js', len(WIDGET) > 2500, '%d 바이트' % len(WIDGET))
check('blk_pad_js', len(PADJS) > 2000, '%d 바이트' % len(PADJS))
check('blk_pad_mk', len(PADMK) > 1000, '%d 바이트' % len(PADMK))
check('blk_hint_mk', len(HINTMK) > 400, '%d 바이트' % len(HINTMK))
check('blk_hint_css', len(HINTCSS) > 500, '%d 바이트' % len(HINTCSS))

# =====================================================================
# ① 번역 칸 안 🧳 여행 비서 버튼은 화면에서 빠졌다
# =====================================================================
print('\n[① 번역 칸 여행 비서 버튼 제거]')
check('main_no_ai_reveal', 'aiBtn.hidden = false' not in html,
      'aiBtn 을 다시 보이게 하는 코드가 없다')
check('main_ai_stays_hidden',
      re.search(r'if\(aiBtn\)\s*\{\s*aiBtn\.hidden = true;\s*\}', html) is not None
      or 'aiBtn.hidden = true;' in html, '미리보기에서도 hidden 유지')
check('main_ai_btn_hidden_mk', re.search(r'<button[^>]*id="aiBtn"[^>]*hidden', html) is not None,
      '#aiBtn 마크업은 hidden (옛 테스트가 찾으므로 ID 유지)')
check('main_photorow_guard', 'syncPhotoRow()' in html, '사진 줄은 보이는 버튼이 있을 때만 나온다')

# =====================================================================
# ② 왼쪽 탭 두 칸 — › 대중교통(위) · › 대화(아래)
# =====================================================================
print('\n[② 왼쪽 탭 두 칸]')
transit_mk = HINTMK[HINTMK.index('id="swipeHintTransit"'):]
check('mk_transit_tab', 'id="swipeHintTransit"' in HINTMK, '#swipeHintTransit')
check('mk_transit_label', '>대중교통<' in transit_mk, '라벨 대중교통')
check('mk_transit_arrow', '›' in transit_mk, '화살표 › (왼쪽→오른쪽)')
check('mk_transit_aria', '대중교통' in transit_mk and 'role="button"' in transit_mk
      and 'tabindex="0"' in transit_mk, 'role·tabindex·aria')
check('mk_transit_not_button', re.search(r'<button[^>]*id="swipeHintTransit"', html) is None,
      '<button> 이 아니다 (스와이프를 막지 않는다)')
left_mk = HINTMK[HINTMK.index('id="swipeHintLeft"'):HINTMK.index('id="swipeHintTransit"')]
check('mk_left_label_kept', '>대화<' in left_mk and 'AI 음성 대화' in left_mk,
      '› 대화 + AI 음성 대화 (v132 그대로)')
check('mk_left_class', re.search(r'class="swipehint left"', HINTMK) is not None, '기본 왼쪽 자리 그대로')
check('mk_left_lb_class', re.search(r'class="swipehint left lb"', HINTMK) is not None,
      '아래 탭은 .lb (한 칸 아래)')
check('css_gap', 'margin-top:90px' in HINTCSS,
      '두 탭 중심 간격 90px (탭 높이 54 → 36px 틈)')
check('css_gap_enough', 90 - 54 >= 30, '오터치 방지 틈 %dpx' % (90 - 54))
check('css_talk_kept_31', 'top:31%' in HINTCSS, '› 대화는 v137 자리(31%) 그대로')
check('css_transit_width', 'width:36px' in HINTCSS, '대중교통 탭은 36px (4글자 들어가게)')
check('css_transit_font', '.swipehint.left.lb .shlabel{font-size:7px' in HINTCSS, '라벨 7px')
check('css_label_wrap', 'word-break:break-word' in HINTCSS and 'white-space:normal' in HINTCSS,
      '긴 이름표는 좁은 탭 안에서 접힌다')

# =====================================================================
# ③ 오른쪽 ‹ 비서 — 여행 비서가 오른쪽에서 미끄러져 열린다
# =====================================================================
print('\n[③ 오른쪽 비서 탭 · 슬라이드]')
right_mk = HINTMK[HINTMK.index('id="swipeHintRight"'):]
check('mk_right_label', '>비서<' in right_mk, '라벨 비서')
check('mk_right_arrow', '‹' in right_mk, '화살표 ‹ (오른쪽→왼쪽)')
check('mk_right_aria', '여행 비서' in right_mk, 'aria·title = 여행 비서')
check('css_slide_keyframes', '@keyframes v165AiSlideIn{from{transform:translateX(100%)}to{transform:translateX(0)}}'
      in HINTCSS, '오른쪽(100%) → 제자리(0)')
check('css_slide_apply', '#aiModal.aiSlideIn{animation:v165AiSlideIn' in HINTCSS,
      '#aiModal.aiSlideIn 애니메이션')
check('css_slide_ease', re.search(r'#aiModal\.aiSlideIn\{animation:v165AiSlideIn \.28s cubic-bezier', HINTCSS) is not None,
      '0.28s 부드러운 곡선')
check('js_slide_fn', 'function v165AiSlideIn()' in WIDGET and "m.classList.add('aiSlideIn')" in WIDGET,
      'v165AiSlideIn — 열 때마다 처음부터')
check('js_slide_reflow', 'void m.offsetWidth' in WIDGET, '애니메이션 재시작(reflow)')
check('js_assistant_open', 'function aiSwipeOpenAssistant()' in WIDGET
      and 'openAiModal()' in WIDGET and 'v165AiSlideIn()' in WIDGET,
      '여행 비서를 열고 슬라이드')
check('js_tap_right', "if(which === 'right')" in HINTS and 'aiSwipeOpenAssistant' in HINTS,
      '오른쪽 탭 → aiSwipeOpenAssistant')
check('js_fire_left', "aiSwipeOpenAssistant()" in SWIPE, '오른쪽→왼쪽 스와이프 → 여행 비서')
check('js_fire_left_guarded', "typeof aiSwipeOpenAssistant === 'function'" in SWIPE,
      '블록만 떼어 실행해도 터지지 않는다')

# =====================================================================
# ④ 첫 화면 peek — 오른쪽에서 56px 살짝 나왔다 0.8초 뒤 들어간다 (1회)
# =====================================================================
print('\n[④ 첫 화면 peek]')
check('mk_peek', 'id="aiPeek"' in html, '#aiPeek')
peek_mk = html[html.index('id="aiPeek"') - 700:html.index('id="aiPeek"') + 260]
check('mk_peek_hidden', re.search(r'<div id="aiPeek" hidden', html) is not None, '처음엔 hidden')
check('mk_peek_aria', 'aria-hidden="true"' in peek_mk and 'pointer-events:none' in html[
    html.index('#aiPeek{'):html.index('#aiPeek{') + 700], '안내일 뿐 — 눌리지 않는다')
check('css_peek_width', re.search(r'#aiPeek\{[^}]*width:56px', HINTCSS) is not None, '56px (48~64px)')
check('css_peek_hidden_pos', 'transform:translateX(100%)' in HINTCSS
      and '#aiPeek.on{transform:translateX(0)}' in HINTCSS, '들어가 있음 → .on 이면 56px 나옴')
check('css_peek_transition', re.search(r'#aiPeek\{[^}]*transition:transform \.26s', HINTCSS) is not None,
      '0.26s 미끄러짐')
check('css_peek_z', re.search(r'#aiPeek\{[^}]*z-index:88', HINTCSS) is not None,
      'z 88 (모달 90 아래 · 시트 40 위)')
check('css_peek_dark_safe', 'var(--card)' in HINTCSS, '다크 모드에서도 카드색')
check('js_peek_fn', 'function v165Peek()' in WIDGET, 'v165Peek()')
check('js_peek_once', 'var v165PeekDone = false' in WIDGET and 'if(v165PeekDone) return false;' in WIDGET,
      '한 번만')
check('js_peek_800', 'V165_PEEK_MS = 800' in WIDGET, '0.8초 나와 있다가')
check('js_peek_hide', 'V165_PEEK_MS + 320' in WIDGET, '들어간 뒤 hidden')
splash_fn = html[html.index('function jbSplashHide()'):html.index('function jbSplashStart()')]
check('js_peek_after_splash', "if(typeof v165Peek === 'function') v165Peek();" in splash_fn,
      '스플래시가 사라진 직후 1회')
check('css_peek_reduced', 'prefers-reduced-motion' in HINTCSS, '움직임 줄이기 설정 존중')

# =====================================================================
# ⑤ 스와이프 높이 분기 — 위 대중교통 · 아래 대화 (실행)
# =====================================================================
print('\n[⑤ 스와이프 높이 분기]')
SWIPE_PRE = r'''
var __calls = { ai: 0, voice: 0, transit: 0 };
function openAiModal(){ __calls.ai++; }
function aiSwipeOpenAssistant(){ __calls.ai++; return true; }
function openTransitModal(){ __calls.transit++; }
function openAiVoiceModal(){ __calls.voice++; }
function $(id){ return null; }
var document = { getElementById: function(){ return null; }, addEventListener: function(){} };
var window = { innerWidth: 360, innerHeight: 800 };
var R = {};
'''
SWIPE_TEST = r'''
aiSwipeFired = false; aiSwipeArmed = false; aiSwipeStartY = 120;
aiSwipeFire('right'); R.top = __calls.voice === 1 && __calls.transit === 0;
aiSwipeFired = false; aiSwipeArmed = false; aiSwipeStartY = 700;
aiSwipeFire('right'); R.bottom = __calls.voice === 2 && __calls.transit === 0;
aiSwipeFired = false; aiSwipeArmed = false; aiSwipeStartY = 300;
aiSwipeFire('right'); R.mid = __calls.voice === 3 && __calls.transit === 0;
R.no_branch = (typeof aiSwipeStartSide === 'undefined');
aiSwipeFired = false; aiSwipeArmed = false;
R.left = aiSwipeFire('left') === 'left' && __calls.ai === 1;
JSON.stringify(R);
'''
sw = json.loads(quickjs.Context().eval(SWIPE_PRE + SWIPE + SWIPE_TEST))
check('sw_top_talk', sw.get('top') is True, '위에서 왼쪽→오른쪽 = › 대화 (v130 그대로)')
check('sw_bottom_talk', sw.get('bottom') is True, '아래에서 왼쪽→오른쪽 = › 대화')
check('sw_mid_talk', sw.get('mid') is True, '가운데에서도 › 대화')
check('sw_no_height_branch', sw.get('no_branch') is True, '높이로 갈라 열지 않는다 (대화가 안 열려 헷갈리지 않게)')
check('sw_left_assistant', sw.get('left') is True, '오른쪽→왼쪽 = 여행 비서')

# =====================================================================
# ⑥ 탭 세 개 — 각각 제 창을 열고, 창이 열려 있으면 셋 다 숨는다 (실행)
# =====================================================================
print('\n[⑥ 탭 세 개]')
HINT_PRE = r'''
var __els = {}, __calls = { voice: 0, transit: 0, ai: 0 }, __modalOpen = false;
function __mk(id){
  return { id: id, hidden: false, textContent: '', nodeName: 'DIV', style: {}, _h: {},
           addEventListener: function(ev, fn){ (this._h[ev] = this._h[ev] || []).push(fn); },
           fire: function(ev, arg){ (this._h[ev] || []).forEach(function(f){ f(arg); }); } };
}
function $(id){ if(!__els[id]) __els[id] = __mk(id); return __els[id]; }
function jbWireEl(el, ev, fn){ if(!el || !el.addEventListener) return null; el.addEventListener(ev, fn); return el; }
function aiSwipeModalOpen(){ return __modalOpen; }
function aiSwipeOpenVoice(){ __calls.voice++; __modalOpen = true; }
function aiSwipeOpenTransit(){ __calls.transit++; __modalOpen = true; }
function aiSwipeOpenAssistant(){ __calls.ai++; __modalOpen = true; return true; }
var document = { body: null, getElementById: function(id){ return __els[id] || null; } };
var R = {};
'''
HINT_TEST = r'''
R.wired_t = (__els['swipeHintTransit']._h['click'] || []).length;
R.wired_l = (__els['swipeHintLeft']._h['click'] || []).length;
R.wired_r = (__els['swipeHintRight']._h['click'] || []).length;
__modalOpen = false; __calls.voice = 0; __calls.transit = 0; __calls.ai = 0;
R.tap_t = swipeHintTap('transit') === 'transit' && __calls.transit === 1;
__modalOpen = false; __calls.voice = 0; __calls.transit = 0; __calls.ai = 0;
R.tap_l = swipeHintTap('left') === 'voice' && __calls.voice === 1;
__modalOpen = false; __calls.voice = 0; __calls.transit = 0; __calls.ai = 0;
R.tap_r = swipeHintTap('right') === 'assistant' && __calls.ai === 1;
__modalOpen = false; __calls.voice = 0; __calls.transit = 0; __calls.ai = 0;
__els['swipeHintTransit'].fire('click');
R.click_t = __calls.transit === 1;
__modalOpen = true; __calls.voice = 0; __calls.transit = 0; __calls.ai = 0;
R.blocked = swipeHintTap('transit') === '' && swipeHintTap('left') === '' && swipeHintTap('right') === ''
             && __calls.transit === 0 && __calls.voice === 0 && __calls.ai === 0;
R.hidden_all = __els['swipeHintTransit'].hidden === true && __els['swipeHintLeft'].hidden === true
               && __els['swipeHintRight'].hidden === true;
__modalOpen = false;
R.shown_all = paintSwipeHints() === false && __els['swipeHintTransit'].hidden === false
              && __els['swipeHintLeft'].hidden === false && __els['swipeHintRight'].hidden === false;
JSON.stringify(R);
'''
hint = json.loads(quickjs.Context().eval(HINT_PRE + HINTS + HINT_TEST))
check('hint_wired', hint.get('wired_t') == 1 and hint.get('wired_l') == 1 and hint.get('wired_r') == 1,
      '세 탭 모두 배선')
check('hint_tap_transit', hint.get('tap_t') is True, '› 대중교통 → 대중교통 창')
check('hint_tap_left', hint.get('tap_l') is True, '› 대화 → AI 음성 대화')
check('hint_tap_right', hint.get('tap_r') is True, '‹ 비서 → 여행 비서')
check('hint_click', hint.get('click_t') is True, '클릭 경로도 같다')
check('hint_blocked', hint.get('blocked') is True, '창이 열려 있으면 셋 다 열지 않는다')
check('hint_hidden', hint.get('hidden_all') is True, '창이 열리면 셋 다 숨는다')
check('hint_shown', hint.get('shown_all') is True, '창을 닫으면 셋 다 다시 보인다')

# =====================================================================
# ⑦ 홈 화면 위젯 — Kotlin · XML · Manifest
# =====================================================================
print('\n[⑦ 홈 화면 위젯]')
check('kt_file', os.path.exists(WIDGET_KT_PATH), 'QuickTranslateWidget.kt')
check('kt_provider', 'class QuickTranslateWidget : AppWidgetProvider()' in WIDGET_KT,
      'AppWidgetProvider')
check('kt_onupdate', 'override fun onUpdate(' in WIDGET_KT and 'updateAppWidget' in WIDGET_KT,
      'onUpdate → 위젯 다시 그리기')
check('kt_extra', 'const val EXTRA_WIDGET_MIC = "widget_mic_side"' in WIDGET_KT,
      'EXTRA_WIDGET_MIC 상수')
check('kt_left_right', 'micIntent(context, "left", REQ_LEFT)' in WIDGET_KT
      and 'micIntent(context, "right", REQ_RIGHT)' in WIDGET_KT, '버튼마다 left/right PendingIntent')
check('kt_flags', 'FLAG_ACTIVITY_SINGLE_TOP' in WIDGET_KT and 'FLAG_IMMUTABLE' in WIDGET_KT,
      'singleTop · IMMUTABLE (Android 12+)')
check('kt_langs_save', 'fun saveLangs(' in WIDGET_KT and 'KEY_LEFT' in WIDGET_KT
      and 'KEY_RIGHT' in WIDGET_KT, '좌·우 이름표 저장')
check('kt_langs_refresh', 'fun refresh(' in WIDGET_KT and 'getAppWidgetIds' in WIDGET_KT,
      '놓인 모든 위젯 다시 그리기')
check('kt_label_text', 'setTextViewText(R.id.widgetLeftBtn' in WIDGET_KT
      and 'setTextViewText(R.id.widgetRightBtn' in WIDGET_KT, '버튼 글자 = 지금 언어')
check('kt_title', 'setTextViewText(R.id.widgetTitle' in WIDGET_KT, '카드 제목 🐝 June bee')
check('xml_layout', 'id="@+id/widgetLeftBtn"' in WIDGET_XML and 'id="@+id/widgetRightBtn"' in WIDGET_XML,
      'widget_quick_translate.xml 두 버튼')
check('xml_layout_title', 'id="@+id/widgetTitle"' in WIDGET_XML, '제목 줄')
check('xml_card_bg', '@drawable/widget_card_bg' in WIDGET_XML, '둥근 카드 바탕')
check('xml_info', 'android:initialLayout="@layout/widget_quick_translate"' in WIDGET_INFO,
      'quick_translate_widget_info.xml')
check('xml_info_home', 'home_screen' in WIDGET_INFO and 'updatePeriodMillis="0"' in WIDGET_INFO,
      '홈 화면 · 스스로 갱신하지 않음')
check('res_drawables', os.path.exists(os.path.join(ANDROID, 'app/src/main/res/drawable/widget_card_bg.xml'))
      and os.path.exists(os.path.join(ANDROID, 'app/src/main/res/drawable/widget_btn_bg.xml')),
      '카드·버튼 drawable')
check('res_strings', 'widget_quick_title' in STRINGS and 'widget_quick_desc' in STRINGS,
      '위젯 이름·설명')
check('mf_receiver', '<receiver' in MANIFEST and 'android:name=".QuickTranslateWidget"' in MANIFEST,
      'Manifest receiver')
check('mf_action', 'android.appwidget.action.APPWIDGET_UPDATE' in MANIFEST, 'APPWIDGET_UPDATE')
check('mf_meta', 'android.appwidget.provider' in MANIFEST
      and '@xml/quick_translate_widget_info' in MANIFEST, 'provider meta-data')

# =====================================================================
# ⑧ MainActivity — 위젯 intent → 페이지 수동 모드 마이크
# =====================================================================
print('\n[⑧ MainActivity 연결]')
check('ma_intent_read', 'private fun widgetMicFromIntent(intent: Intent?)' in MAIN_KT
      and 'getStringExtra(QuickTranslateWidget.EXTRA_WIDGET_MIC)' in MAIN_KT,
      'EXTRA_WIDGET_MIC 읽기')
check('ma_oncreate', MAIN_KT.index('widgetMicFromIntent(intent)') < MAIN_KT.index('webView = WebView(this)'),
      'onCreate 에서 가장 먼저 (화면 그리기 전)')
check('ma_onnewintent', 'override fun onNewIntent(intent: Intent?)' in MAIN_KT
      and 'widgetMicFromIntent(intent)' in MAIN_KT, 'onNewIntent (이미 떠 있는 앱)')
check('ma_pagefinished', 'deliverWidgetMic()' in MAIN_KT, 'onPageFinished 뒤 전달')
check('ma_js_call', 'window.jbWidgetStartMic(' in MAIN_KT, 'window.jbWidgetStartMic 호출')
check('ma_retry', "contains(\"no\")" in MAIN_KT and 'pendingWidgetMic = side' in MAIN_KT,
      '페이지가 늦게 뜨면 한 번 더')
check('ma_bridge', 'fun updateWidgetLangs(leftLabel: String?, rightLabel: String?)' in MAIN_KT,
      'JsBridge.updateWidgetLangs')
check('ma_bridge_calls', 'QuickTranslateWidget.saveLangs(this@MainActivity' in MAIN_KT,
      '다리 → 위젯 이름표')

# =====================================================================
# ⑨ 페이지 쪽 — 위젯 요청 처리 · 언어 이름표 동기화
# =====================================================================
print('\n[⑨ 페이지 위젯 JS]')
check('js_widget_fn', 'function v165WidgetStartMic(side, tries)' in WIDGET
      and 'window.jbWidgetStartMic = function(side)' in WIDGET, 'window.jbWidgetStartMic')
check('js_widget_wait', 'V165_WIDGET_TRIES' in WIDGET and 'setTimeout(function(){ v165WidgetStartMic(s, n + 1); }, 250)' in WIDGET,
      '부팅을 6초까지 기다린다')
check('js_widget_manual', 'startListen(v165WidgetMicSide(s), false, false)' in WIDGET,
      '수동 모드로 바로 듣기 시작')
check('js_widget_sides', "return (String(side) === 'right') ? 'tgt' : 'src';" in WIDGET,
      'left = 내 말(src) · right = 상대 말(tgt)')
check('js_widget_autooff', "typeof dialogOn !== 'undefined' && dialogOn) stopDialog()" in WIDGET,
      '자동 대화 모드가 켜져 있으면 끈다')
check('js_widget_lockoff', 'clearMicLock()' in WIDGET, '🔒 켜놓기도 끈다 (한 번만)')
check('js_widget_splash', "if(typeof jbSplashHide === 'function') jbSplashHide();" in WIDGET,
      '스플래시를 기다리지 않는다')
check('js_widget_sync', 'function v165WidgetSync()' in WIDGET
      and 'AND.updateWidgetLangs(' in WIDGET, 'AND.updateWidgetLangs 로 이름표 전달')
check('js_widget_langname', "String(info.fl || '🌐') + ' ' + String(info.name || c)" in WIDGET,
      '🇰🇷 한국어 모양')
check('js_widget_on_langchange', 'if(typeof v165WidgetSync === \'function\') v165WidgetSync();' in html,
      'paintLangs(언어 변경)마다 동기화')
check('js_native_bridge', 'Native.updateWidgetLangs = function(leftLabel, rightLabel)' in html
      and 'B.updateWidgetLangs(' in html, 'Native → AndroidBridge.updateWidgetLangs')

# ---- 위젯 JS 실행 — 부팅 기다리기 · 수동 모드 시작 · 이름표 · peek ----
WG_PRE = r'''
var __calls = { splash: 0, dialog: 0, lock: 0, hold: 0, speak: 0, start: [], sync: [] };
var __timers = [];
function setTimeout(fn, ms){ __timers.push({ fn: fn, ms: ms }); return __timers.length; }
function clearTimeout(){}
function __runTimers(){ while(__timers.length){ var t = __timers.shift(); t.fn(); } }
var __pk = { hidden: true, _cls: {}, classList: { add: function(c){ __pk._cls[c] = 1; },
             remove: function(c){ delete __pk._cls[c]; }, contains: function(c){ return !!__pk._cls[c]; } } };
var __modal = { hidden: true, _cls: {}, offsetWidth: 10,
                classList: { add: function(c){ __modal._cls[c] = 1; }, remove: function(c){ delete __modal._cls[c]; },
                             contains: function(c){ return !!__modal._cls[c]; } } };
var __els = { aiPeek: __pk, aiModal: __modal };
var document = { getElementById: function(id){ return __els[id] || null; } };
var window = { innerWidth: 360, innerHeight: 800, __jbWidgetSide: '', SpeechRecognition: function(){} };
function requestAnimationFrame(fn){ fn(); return 1; }
function jbSplashHide(){ __calls.splash++; return true; }
function stopSpeak(){ __calls.speak++; }
var dialogOn = true;
function stopDialog(){ __calls.dialog++; dialogOn = false; }
function clearMicLock(){ __calls.lock++; }
function holdEnd(why){ __calls.hold++; }
var sl = 'ko', tl = 'th';
function bottomLang(){ return 'th'; }
function langInfo(c){ var t = { ko: { fl: '🇰🇷', name: '한국어' }, th: { fl: '🇹🇭', name: '태국어' } };
  return t[c] || { fl: '🌐', name: c }; }
var AND = { updateWidgetLangs: function(l, r){ __calls.sync = [l, r]; return true; } };
function startListen(w, locked, keep){ __calls.start.push([w, locked, keep]); return true; }
var R = {};
'''
WG_TEST = r'''
/* 위젯 → 그쪽 수동 모드 마이크 (자동 모드·켜놓기는 먼저 끈다) */
R.side = v165WidgetStartMic('right', 0) === 'right';
R.manual = __calls.start.length === 1 && __calls.start[0][0] === 'tgt' && __calls.start[0][1] === false && __calls.start[0][2] === false;
R.turned_off = __calls.dialog === 1 && __calls.lock === 1 && __calls.hold === 1 && __calls.splash === 1;
R.left_side = v165WidgetStartMic('left', 0) === 'left' && __calls.start[1][0] === 'src';
/* 페이지가 아직 부팅 전이면 기다렸다 다시 (250ms) */
var savedSR = window.SpeechRecognition; window.SpeechRecognition = undefined;
delete window.jbWidgetStartMic;
var before = __calls.start.length;
R.waits = v165WidgetStartMic('right', 0) === 'wait' && __calls.start.length === before && __timers.length >= 1;
window.SpeechRecognition = savedSR;
__runTimers();
R.waits_then = __calls.start.length === before + 1;
/* 이름표 — 🇰🇷 한국어 / 🇹🇭 태국어 */
R.sync = v165WidgetSync() === true && __calls.sync[0] === '🇰🇷 한국어' && __calls.sync[1] === '🇹🇭 태국어';
R.langname = v165WidgetLangName('auto') === '🇰🇷 한국어' || v165WidgetLangName('ko') === '🇰🇷 한국어';
/* peek — 0.8초 나왔다가 들어간다 (한 번만) */
R.peek = v165Peek() === true && __pk.hidden === false && __pk.classList.contains('on') === true;
R.peek_once = v165Peek() === false;
__runTimers();
R.peek_hidden = __pk.hidden === true && __pk.classList.contains('on') === false;
/* 여행 비서 슬라이드 클래스 */
__modal.hidden = false;
R.slide = v165AiSlideIn() === true && __modal.classList.contains('aiSlideIn') === true;
JSON.stringify(R);
'''
wg = json.loads(quickjs.Context().eval(WG_PRE + WIDGET + WG_TEST))
check('wg_side', wg.get('side') is True and wg.get('left_side') is True, 'left = 내 말 · right = 상대 말')
check('wg_manual', wg.get('manual') is True, 'startListen(수동 · 잠그지 않음 · 새로 듣기)')
check('wg_turned_off', wg.get('turned_off') is True,
      '자동 모드·켜놓기·듣던 것·스플래시를 먼저 정리')
check('wg_waits', wg.get('waits') is True and wg.get('waits_then') is True,
      '부팅 전이면 250ms 뒤 다시 시도')
check('wg_sync', wg.get('sync') is True, '지금 언어를 위젯에 전달 (🇰🇷 한국어 / 🇹🇭 태국어)')
check('wg_langname', wg.get('langname') is True, 'auto 는 한국어로')
check('wg_peek', wg.get('peek') is True and wg.get('peek_once') is True and wg.get('peek_hidden') is True,
      '56px 나왔다가 0.8초 뒤 들어간다 · 한 번만')
check('wg_slide', wg.get('slide') is True, 'aiSlideIn 클래스가 붙는다')

# =====================================================================
# ⑩ 7개 국어 — 새 이름표 전부
# =====================================================================
print('\n[⑩ 7개 국어]')
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
dict_part = block('var V160_T = {', '  };\n  var V160_LANGS', html.find('var V160_T = {'))
entries = dict_part
need = ['shTransit', 'shTransitAria', 'shRight', 'shRightAria',
        'padUndo', 'padUndoAria', 'padRedo', 'padRedoAria']
missing = []
values = {}
for key in need:
    m = re.search(r'\n    %s:\{([^\n]*)\}' % key, entries)
    if not m:
        missing.append(key + '(없음)')
        continue
    body = m.group(1)
    values[key] = {}
    for L in LANGS:
        mm = re.search(r'(?:^|, )%s:(.*?)(?=, (?:%s):|$)' % (L, '|'.join(LANGS)), body)
        if not mm or not mm.group(1).strip():
            missing.append('%s.%s' % (key, L))
        else:
            values[key][L] = mm.group(1).strip().strip("'")
check('i18n_keys', not missing, '모자란 칸: %s' % (missing[:4] if missing else '없음'))
HANGUL = re.compile(r'[가-힣]')
leak = []
for key, per in values.items():
    for L in LANGS[1:]:
        if HANGUL.search(per.get(L, '')):
            leak.append('%s.%s=%s' % (key, L, per[L][:12]))
check('i18n_no_hangul', not leak, '다른 언어에 한글: %s' % (leak[:3] if leak else '없음'))
check('i18n_distinct', all(len(set(per.values())) >= 4 for per in values.values()),
      '언어끼리 서로 다른 글자')
check('i18n_ko', values.get('shTransit', {}).get('ko') == '대중교통'
      and values.get('shRight', {}).get('ko') == '비서'
      and values.get('padUndo', {}).get('ko') == '↩️ 이전'
      and values.get('padRedo', {}).get('ko') == '↪️ 앞으로', '한국어 값이 마크업과 같다')
check('i18n_applier', "sub('swipeHintTransit', '.shlabel', 'shTransit')" in html
      and "txt('padUndoBtn', 'padUndo')" in html and "txt('padRedoBtn', 'padRedo')" in html,
      'applier 가 새 요소를 칠한다')
check('i18n_tips', "tip('padUndoBtn', 'padUndoAria')" in html and "tip('padRedoBtn', 'padRedoAria')" in html
      and "tip('swipeHintTransit', 'shTransitAria')" in html, 'title·aria 도 사전')

# =====================================================================
# ⑪ 낙서장 ↩️ 이전 · ↪️ 앞으로 (실행)
# =====================================================================
print('\n[⑪ 낙서장 되돌리기]')
check('mk_undo_btn', 'id="padUndoBtn"' in PADMK and '↩️ 이전' in PADMK, '#padUndoBtn')
check('mk_redo_btn', 'id="padRedoBtn"' in PADMK and '↪️ 앞으로' in PADMK, '#padRedoBtn')
check('mk_disabled_first', re.search(r'id="padUndoBtn"[^>]*disabled', PADMK) is not None
      and re.search(r'id="padRedoBtn"[^>]*disabled', PADMK) is not None, '처음엔 둘 다 disabled')
check('mk_order', PADMK.index('padEraseBtn') < PADMK.index('padUndoBtn') < PADMK.index('padRedoBtn')
      < PADMK.index('padClearBtn'), '지우개 · ↩️ · ↪️ · 전체 지우기 순서')
check('css_disabled', '.padtool[disabled]{opacity' in html, '흐리게 (disabled)')
check('js_hist_cap', 'PAD_HIST_MAX = 20' in PADJS, '20단계까지만')
check('js_snap', "cv.toDataURL('image/png')" in PADJS, 'PNG 스냅샷')
check('js_stroke_hook', 'padHistPush()' in html[html.index('padBegin'):html.index('function padSetInk')],
      '획이 끝날 때마다(padEnd) 스냅샷')
check('js_clear_hook', html.count('padHistPush()') >= 2, '전체 지우기도 한 단계')
check('js_open_reset', 'padHistReset()' in html[html.index('function padOpen()'):html.index('function padClose()')],
      '낙서장을 열 때 히스토리 시작')

PAD_PRE = r'''
var __calls = { draw: 0, clear: 0 };
function __cls(){ return { _s: {}, add: function(c){ this._s[c] = 1; }, remove: function(c){ delete this._s[c]; },
                           contains: function(c){ return !!this._s[c]; } }; }
var __cv = { width: 200, height: 400, toDataURL: function(){ return 'data:image/png;base64,' + (++__calls.snap); } };
var __els = {};
['padUndoBtn', 'padRedoBtn'].forEach(function(id){
  __els[id] = { id: id, disabled: false, classList: __cls(), _h: {},
                addEventListener: function(ev, fn){ (this._h[ev] = this._h[ev] || []).push(fn); },
                fire: function(ev){ (this._h[ev] || []).forEach(function(f){ f(); }); } };
});
function v159El(id){ return __els[id] || null; }
function padCanvasEl(){ return __cv; }
var padDpr = 1;
function padCtxGet(){ return { save: function(){}, restore: function(){}, setTransform: function(){},
                              clearRect: function(){ __calls.clear++; },
                              drawImage: function(){ __calls.draw++; } }; }
function Image(){ var self = this; this.onload = null; this._src = '';
  Object.defineProperty(this, 'src', { set: function(v){ self._src = v; if(self.onload) self.onload(); } }); }
var __calls = { snap: 0, draw: 0, clear: 0 };
var document = { getElementById: function(id){ return __els[id] || null; } };
var R = {};
'''
PAD_TEST = r'''
/* 처음 — 아직 아무 것도 안 쌓였다 */
R.zero = padHist.length === 0 && __els['padUndoBtn'].disabled === true && __els['padRedoBtn'].disabled === true;
/* 낙서장을 열면 그 종이가 0번째 */
padHistReset();
R.reset = padHist.length === 1 && padHistIdx === 0 && __els['padUndoBtn'].disabled === true;
/* 한 획 → 한 단계 */
padHistPush();
R.pushed = padHist.length === 2 && padHistIdx === 1 && __els['padUndoBtn'].disabled === false;
padHistPush();
R.pushed2 = padHist.length === 3 && padHistIdx === 2;
/* ↩️ 이전 → 앞 단계로 복원 (그림을 실제로 다시 그린다) */
var d0 = __calls.draw;
R.undo = padUndo() === true && padHistIdx === 1 && __calls.draw === d0 + 1 && __els['padRedoBtn'].disabled === false;
R.undo2 = padUndo() === true && padHistIdx === 0 && __els['padUndoBtn'].disabled === true;
R.undo_stop = padUndo() === false && padHistIdx === 0;
/* ↪️ 앞으로 → 되돌린 것을 다시 */
R.redo = padRedo() === true && padHistIdx === 1 && __els['padUndoBtn'].disabled === false;
R.redo_stop = padRedo() === true && padRedo() === false && padHistIdx === 2;
/* 되돌린 뒤 새로 그리면 앞으로 갈 가지는 버린다 */
padUndo();
padHistPush();
R.branch = padHist.length === 3 && padHistIdx === 2 && __els['padRedoBtn'].disabled === true;
/* 같은 그림이면 쌓지 않는다 (전체 지우기를 두 번 눌러도 한 단계) */
var n = padHist.length;
var fixedSnap = __cv.toDataURL;
__cv.toDataURL = function(){ return 'data:image/png;base64,SAME'; };
padHistPush(); padHistPush(); padHistPush();
__cv.toDataURL = fixedSnap;
R.same_no_stack = padHist.length === n + 1;
/* 20단계 상한 */
for(var i = 0; i < 60; i++) padHistPush();
R.cap = padHist.length <= 20 && padHistIdx === padHist.length - 1;
/* 버튼 클릭으로도 동작 */
padHistReset(); padHistPush(); padHistPush();
var idx0 = padHistIdx;
R.click = (__els['padUndoBtn'].fire('click'), padHistIdx === idx0 - 1);
JSON.stringify(R);
'''
pad = json.loads(quickjs.Context().eval(PAD_PRE + PADJS + PAD_TEST))
check('pad_zero', pad.get('zero') is True, '처음엔 둘 다 흐리게')
check('pad_reset', pad.get('reset') is True, '낙서장을 열면 0번째 = 빈 종이')
check('pad_push', pad.get('pushed') is True and pad.get('pushed2') is True, '획마다 한 단계')
check('pad_undo', pad.get('undo') is True, '↩️ 이전 → 직전 그림 복원')
check('pad_undo_stop', pad.get('undo2') is True and pad.get('undo_stop') is True,
      '더 갈 곳이 없으면 멈추고 흐려진다')
check('pad_redo', pad.get('redo') is True, '↪️ 앞으로 → 되돌린 것 복원')
check('pad_redo_stop', pad.get('redo_stop') is True, '끝이면 앞으로도 멈춘다')
check('pad_branch', pad.get('branch') is True, '되돌린 뒤 새 획 → 앞으로 갈 곳 버림')
check('pad_same', pad.get('same_no_stack') is True, '같은 그림은 쌓지 않는다')
check('pad_cap', pad.get('cap') is True, '20단계 상한')
check('pad_click', pad.get('click') is True, '버튼 클릭으로도 되돌린다')

# =====================================================================
# ⑫ 버전 · 파일 · 문법
# =====================================================================
print('\n[⑫ 버전 · 파일]')
check('ver_code', 'versionCode = 165' in GRADLE, 'versionCode 165')
check('ver_name', 'versionName = "1.6.5"' in GRADLE, 'versionName 1.6.5')
check('ver_footer', 'June bee Version 1.6.5' in html, '푸터 1.6.5')
trip_ver = html[html.index('id="aiTripVer"'):html.index('id="aiTripVer"') + 200]
check('ver_trip', 'June bee Version 1.6.5' in trip_ver, '여행 비서 하단 1.6.5')
check('ver_old_gone', 'June bee Version 1.6.4' not in html and 'versionCode = 164' not in GRADLE,
      '예전 164 표기 없음')

same = False
try:
    same = open(ASSETS, 'rb').read() == open(path, 'rb').read()
except Exception:
    same = False
check('assets_same', same, 'assets/index.html 과 바이트 동일')

blocks = re.findall(r'<script>(.*?)</script>', html, re.S)
ok_all = True
for b in blocks:
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_all = False
        print('    esprima:', e)
check('esprima', ok_all, 'script %d블록 문법 통과' % len(blocks))

print('\n%d개 검사 · 실패 %d' % (checks[0], len(fails)))
if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('전부 통과 ✅')
