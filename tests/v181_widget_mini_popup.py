# -*- coding: utf-8 -*-
"""v181 검사 — 🐝 홈 위젯(한 카드 안 최근 한국어/영어 함께 표기 + 수동 버튼) · 바탕화면 위 미니 번역 팝업 카드

준 요청(2026-12-17)
  "위젯은 한 칸 안에 수동 모드로 한국어 영어 같이 표기되고 밑에 버튼을 만들 수 있게 해줘.
   어플로 연동되는 게 아니고 화면에서 바로 사용할 수 있게"

  · QuickTranslateWidget.kt / widget_quick_translate.xml
      - 한 카드 안에 최근 번역 원문(위) / 번역문(아래)을 위아래로 같이 표기 (widgetSrcText / widgetTgtText)
      - 그 아래 🎤 한국어 / 🎤 영어 수동 버튼 (지금 설정된 언어 쌍 반영, 기본 한국어/영어)
      - 버튼을 누르면 MainActivity 가 아니라 WidgetMiniTranslateActivity(바탕화면 위 미니 팝업)로
      - ✈️ 공항 · 비행기 바로가기는 그대로 유지
  · WidgetMiniTranslateActivity.kt / dialog_widget_mini_translate.xml / themes.xml
      - 투명 다이얼로그 테마(Theme.WidgetMiniTranslate) · excludeFromRecents · 바깥 터치로 닫기
      - 열리자마자 누른 쪽 언어로 SpeechRecognizer 수동 듣기 → 구글 번역 API → TextToSpeech 읽기
      - 카드 안 다른 쪽 언어 버튼으로 바로 이어 말하기 · ✕ 닫기 · 인식 결과 실시간 표시
      - 번역이 끝나면 QuickTranslateWidget.saveRecent() 로 위젯 카드 최근 텍스트 업데이트
  · index.html / MainActivity: 언어 코드 동기화(updateWidgetCodes) · 앱 번역 결과도 위젯에 반영(updateWidgetRecent)
  · versionCode 181 / versionName 1.8.1 · 3파일 동일 · 문법

  python3 tests/v181_widget_mini_popup.py [index.html 경로]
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
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets/index.html')
ANDROID = os.path.join(ROOT, 'android')
GRADLE = open(os.path.join(ANDROID, 'app/build.gradle.kts'), encoding='utf-8').read()
MANIFEST = open(os.path.join(ANDROID, 'app/src/main/AndroidManifest.xml'), encoding='utf-8').read()
KT = os.path.join(ANDROID, 'app/src/main/java/com/junseongwon/translatorvoice')
MAIN_KT = open(os.path.join(KT, 'MainActivity.kt'), encoding='utf-8').read()
WIDGET_KT = open(os.path.join(KT, 'QuickTranslateWidget.kt'), encoding='utf-8').read()
MINI_PATH = os.path.join(KT, 'WidgetMiniTranslateActivity.kt')
MINI_KT = open(MINI_PATH, encoding='utf-8').read() if os.path.exists(MINI_PATH) else ''
RES = os.path.join(ANDROID, 'app/src/main/res')
WIDGET_XML = open(os.path.join(RES, 'layout/widget_quick_translate.xml'), encoding='utf-8').read()
MINI_XML_PATH = os.path.join(RES, 'layout/dialog_widget_mini_translate.xml')
MINI_XML = open(MINI_XML_PATH, encoding='utf-8').read() if os.path.exists(MINI_XML_PATH) else ''
STRINGS = open(os.path.join(RES, 'values/strings.xml'), encoding='utf-8').read()
THEMES_PATH = os.path.join(RES, 'values/themes.xml')
THEMES = open(THEMES_PATH, encoding='utf-8').read() if os.path.exists(THEMES_PATH) else ''
WIDGET_INFO = open(os.path.join(RES, 'xml/quick_translate_widget_info.xml'), encoding='utf-8').read()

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


print('v181 검사 —', path)

# =====================================================================
# ① 홈 위젯 — 한 카드 안 최근 원문/번역문 함께 표기
# =====================================================================
print('\n[① 위젯 카드 — 원문/번역문 함께 표기]')
check('xml_src_text', 'id="@+id/widgetSrcText"' in WIDGET_XML, 'widgetSrcText (원문)')
check('xml_tgt_text', 'id="@+id/widgetTgtText"' in WIDGET_XML, 'widgetTgtText (번역문)')
check('xml_src_lang', 'id="@+id/widgetSrcLang"' in WIDGET_XML, 'widgetSrcLang')
check('xml_tgt_lang', 'id="@+id/widgetTgtLang"' in WIDGET_XML, 'widgetTgtLang')
check('xml_result_box', 'id="@+id/widgetResultBox"' in WIDGET_XML
      and '@drawable/widget_result_bg' in WIDGET_XML, '연한 회색 결과 상자')
check('xml_result_order', WIDGET_XML.find('widgetSrcText') < WIDGET_XML.find('widgetTgtText'),
      '원문이 위 · 번역문이 아래')
check('xml_above_buttons', WIDGET_XML.find('widgetTgtText') < WIDGET_XML.find('widgetLeftBtn'),
      '번역문 아래에 버튼')
check('xml_buttons_below', WIDGET_XML.find('widgetLeftBtn') < WIDGET_XML.find('widgetRightBtn')
      < WIDGET_XML.find('widgetAirportBtn'), '🎤 두 버튼 → ✈️ 공항 줄 순서')
check('xml_one_card', WIDGET_XML.count('@drawable/widget_card_bg') == 1, '카드 하나 안에')
check('xml_empty_guide', 'android:text="@string/widget_quick_empty_src"' in WIDGET_XML
      and 'android:text="@string/widget_quick_empty_tgt"' in WIDGET_XML, '안내 문구 기본값')
check('res_result_bg', os.path.exists(os.path.join(RES, 'drawable/widget_result_bg.xml')),
      'widget_result_bg.xml')

check('kt_recent_keys', 'const val KEY_RECENT_SRC = "recent_src"' in WIDGET_KT
      and 'const val KEY_RECENT_TGT = "recent_tgt"' in WIDGET_KT, '최근 번역 저장 키')
check('kt_recent_labels', 'KEY_RECENT_SRC_LABEL' in WIDGET_KT and 'KEY_RECENT_TGT_LABEL' in WIDGET_KT,
      '최근 번역 언어 이름표 키')
check('kt_save_recent', 'fun saveRecent(context: Context, src: String?, tgt: String?, srcLabel: String?, tgtLabel: String?)' in WIDGET_KT,
      'saveRecent() → 저장 + 위젯 다시 그리기')
check('kt_build_src', 'setTextViewText(\n                R.id.widgetSrcText,' in WIDGET_KT,
      'buildViews → widgetSrcText')
check('kt_build_tgt', 'setTextViewText(\n                R.id.widgetTgtText,' in WIDGET_KT,
      'buildViews → widgetTgtText')
check('kt_build_langs', 'setTextViewText(R.id.widgetSrcLang, srcLabel)' in WIDGET_KT
      and 'setTextViewText(R.id.widgetTgtLang, tgtLabel)' in WIDGET_KT, '언어 이름표도 최신으로')
check('kt_empty_fallback', 'src ?: context.getString(R.string.widget_quick_empty_src)' in WIDGET_KT
      and 'tgt ?: context.getString(R.string.widget_quick_empty_tgt)' in WIDGET_KT, '결과 없으면 안내 문구')
check('kt_btn_mic_prefix', 'val left = "🎤 " + leftLabel(context)' in WIDGET_KT
      and 'val right = "🎤 " + rightLabel(context)' in WIDGET_KT, '🎤 한국어 / 🎤 영어 버튼 글자')

# =====================================================================
# ② 위젯 버튼 → 메인 앱이 아니라 바탕화면 위 미니 팝업 카드
# =====================================================================
print('\n[② 위젯 버튼 → 미니 번역 팝업 카드]')
check('kt_mic_mini', 'Intent(context, WidgetMiniTranslateActivity::class.java)' in WIDGET_KT,
      'micIntent → WidgetMiniTranslateActivity')
check('kt_mic_not_main', 'Intent(context, MainActivity::class.java).apply {\n                action = ACTION_QUICK_MIC' not in WIDGET_KT,
      '마이크 버튼은 MainActivity 를 열지 않는다')
check('kt_extra_side', 'const val EXTRA_MINI_SIDE = "widget_mic_side"' in WIDGET_KT
      and 'putExtra(EXTRA_MINI_SIDE, side)' in WIDGET_KT, '어느 쪽 언어인지 extra 로')
check('kt_airport_main_kept', 'Intent(context, MainActivity::class.java).apply {\n                action = ACTION_OPEN_AIRPORT' in WIDGET_KT,
      '✈️ 공항 버튼은 그대로 MainActivity')
check('kt_default_ko_en', 'const val DEFAULT_LEFT = "🇰🇷 한국어"' in WIDGET_KT
      and 'const val DEFAULT_RIGHT = "🇺🇸 영어"' in WIDGET_KT, '기본 언어쌍 한국어 / 영어')
check('kt_default_codes', 'const val DEFAULT_LEFT_CODE = "ko"' in WIDGET_KT
      and 'const val DEFAULT_RIGHT_CODE = "en"' in WIDGET_KT, '기본 코드 ko / en')
check('kt_code_getters', 'fun leftCode(context: Context): String' in WIDGET_KT
      and 'fun rightCode(context: Context): String' in WIDGET_KT
      and 'fun saveCodes(context: Context, left: String?, right: String?)' in WIDGET_KT, '언어 코드 저장·읽기')
check('str_defaults', '<string name="widget_quick_left">🎤 한국어</string>' in STRINGS
      and '<string name="widget_quick_right">🎤 영어</string>' in STRINGS, '기본 버튼 글자')
check('str_empty', 'name="widget_quick_empty_src"' in STRINGS
      and 'name="widget_quick_empty_tgt"' in STRINGS, '빈 카드 안내 문구')
check('info_size', 'android:minHeight="180dp"' in WIDGET_INFO and 'android:targetCellHeight="3"' in WIDGET_INFO,
      '카드가 커진 만큼 위젯 최소 크기 조정')

# =====================================================================
# ③ 미니 번역 팝업 카드 — Manifest · 테마 · 레이아웃
# =====================================================================
print('\n[③ 미니 번역 팝업 카드 등록]')
check('mini_file', os.path.exists(MINI_PATH) and len(MINI_KT) > 3000, 'WidgetMiniTranslateActivity.kt')
check('mf_activity', 'android:name=".WidgetMiniTranslateActivity"' in MANIFEST, 'Manifest activity')
mf_block = MANIFEST[MANIFEST.find('.WidgetMiniTranslateActivity'):MANIFEST.find('.WidgetMiniTranslateActivity') + 600]
check('mf_exported_false', 'android:exported="false"' in mf_block, 'exported=false')
check('mf_exclude_recents', 'android:excludeFromRecents="true"' in mf_block, '최근 앱 목록에 남지 않는다')
check('mf_single_top', 'android:launchMode="singleTop"' in mf_block, 'singleTop')
check('mf_theme', 'android:theme="@style/Theme.WidgetMiniTranslate"' in mf_block, '투명 다이얼로그 테마')
check('theme_file', os.path.exists(THEMES_PATH) and 'Theme.WidgetMiniTranslate' in THEMES, 'themes.xml')
check('theme_translucent', 'android:windowIsTranslucent' in THEMES and 'android:windowIsFloating' in THEMES
      and 'android:windowBackground' in THEMES, '투명·플로팅 창')
check('theme_outside_close', 'android:windowCloseOnTouchOutside' in THEMES, '바깥 터치 닫기')

check('mini_xml', os.path.exists(MINI_XML_PATH), 'dialog_widget_mini_translate.xml')
check('mini_xml_ids', all(('id="@+id/%s"' % i) in MINI_XML for i in
      ['miniTitle', 'miniCloseBtn', 'miniStatus', 'miniSrcText',
       'miniTgtText', 'miniLeftBtn', 'miniRightBtn', 'miniLangHint']), '카드 안 모든 요소 (v208: 위 언어 줄 대신 miniLangHint)')
check('mini_xml_order', MINI_XML.find('miniSrcText') < MINI_XML.find('miniTgtText')
      < MINI_XML.find('miniLeftBtn') < MINI_XML.find('miniRightBtn'), '원문 → 번역문 → 언어 버튼')
check('mini_xml_bg', '@drawable/widget_mini_bg' in MINI_XML, '둥근 흰 카드 바탕')
check('mini_xml_btns', '@drawable/widget_mini_btn_idle' in MINI_XML
      and 'widget_mini_btn_active' in MINI_KT, '듣는 쪽 버튼 강조')
for d in ['widget_mini_bg', 'widget_mini_btn_idle', 'widget_mini_btn_active']:
    check('drawable_' + d, os.path.exists(os.path.join(RES, 'drawable/%s.xml' % d)), d + '.xml')
check('str_mini', all(('name="%s"' % k) in STRINGS for k in
      ['widget_mini_title', 'widget_mini_close', 'widget_mini_listening', 'widget_mini_translating',
       'widget_mini_ready', 'widget_mini_no_match', 'widget_mini_fail']), '미니 팝업 문자열')

# =====================================================================
# ④ 미니 번역 팝업 동작 — 수동 듣기 → 번역 → TTS → 위젯 최근 반영
# =====================================================================
print('\n[④ 미니 번역 팝업 동작]')
check('mini_class', 'class WidgetMiniTranslateActivity : Activity()' in MINI_KT, 'Activity')
check('mini_outside', 'setFinishOnTouchOutside(true)' in MINI_KT, '바깥 터치 → 닫기')
check('mini_close', 'closeBtn.setOnClickListener { finish() }' in MINI_KT, '✕ 닫기 → 바탕화면')
check('mini_reads_side', 'getStringExtra(QuickTranslateWidget.EXTRA_WIDGET_MIC)' in MINI_KT
      and 'getStringExtra(QuickTranslateWidget.EXTRA_MINI_SIDE)' in MINI_KT, '누른 쪽 언어 extra 읽기')
check('mini_reads_langs', 'QuickTranslateWidget.leftCode(this)' in MINI_KT
      and 'QuickTranslateWidget.rightCode(this)' in MINI_KT, '저장된 언어 코드 사용')
check('mini_btn_labels', 'leftBtn.text = "🎤 " + leftLabel' in MINI_KT
      and 'rightBtn.text = "🎤 " + rightLabel' in MINI_KT, '🎤 언어 버튼 글자')
check('mini_btn_listen', 'leftBtn.setOnClickListener { startListening("left") }' in MINI_KT
      and 'rightBtn.setOnClickListener { startListening("right") }' in MINI_KT, '다른 쪽 버튼 → 그 언어로 바로 듣기')
check('mini_auto_start', 'startListening(if (side == "right") "right" else "left")' in MINI_KT
      and MINI_KT.index('startListening(if (side == "right")') > MINI_KT.index('initTts()'),
      '열리자마자 누른 쪽 언어로 바로 듣기')
check('mini_speech_rec', 'SpeechRecognizer.createSpeechRecognizer(this)' in MINI_KT
      and 'RecognizerIntent.ACTION_RECOGNIZE_SPEECH' in MINI_KT, 'SpeechRecognizer 수동 듣기')
check('mini_partial', 'override fun onPartialResults' in MINI_KT, '말하는 중 실시간 표시')
check('mini_results', 'override fun onResults' in MINI_KT
      and 'SpeechRecognizer.RESULTS_RECOGNITION' in MINI_KT, '인식 결과 받기')
check('mini_error', 'SpeechRecognizer.ERROR_NO_MATCH' in MINI_KT, '못 들었을 때 안내')
check('mini_perm', 'Manifest.permission.RECORD_AUDIO' in MINI_KT
      and 'onRequestPermissionsResult' in MINI_KT, '마이크 권한 요청·재개')
check('mini_translate_chain', 'https://translate.googleapis.com/translate_a/single?client=gtx' in MINI_KT
      and 'clients5.google.com/translate_a/t' in MINI_KT
      and 'api.mymemory.translated.net' in MINI_KT, '빠른 구글 번역 API 사슬')
check('mini_gtx_parse', 'private fun gtxParse(raw: String): String' in MINI_KT
      and 'JSONTokener(raw).nextValue()' in MINI_KT, '구글 번역 응답 파싱')
check('mini_shows_both', 'srcView.text = heard' in MINI_KT and 'tgtView.text = out' in MINI_KT,
      '카드 안에 원문 + 번역문 크게')
check('mini_tts', 'TextToSpeech(applicationContext)' in MINI_KT and 'e.speak(text, TextToSpeech.QUEUE_FLUSH' in MINI_KT,
      'TextToSpeech 로 즉시 읽기')
check('mini_tts_after_translate', MINI_KT.index('speak(out, to)') > MINI_KT.index('tgtView.text = out'),
      '번역이 나오면 바로 읽는다')
check('mini_speak_tag', '"ko" -> "ko-KR"' in MINI_KT and '"en" -> "en-US"' in MINI_KT, '한국어·영어 발음 코드')
check('mini_widget_recent', 'QuickTranslateWidget.saveRecent(applicationContext, text, out, srcLabel, tgtLabel)' in MINI_KT,
      '번역 완료 → 위젯 최근 텍스트 업데이트')
check('mini_gen_guard', 'if (destroyed || token != gen)' in MINI_KT, '늦게 온 옛 결과는 버림')
check('mini_destroy', 'override fun onDestroy()' in MINI_KT and 'recognizer?.destroy()' in MINI_KT
      and 'tts?.shutdown()' in MINI_KT, '닫을 때 정리')
check('mini_active_btn', 'widget_mini_btn_active' in MINI_KT, '지금 듣는 쪽 버튼 강조')

# =====================================================================
# ⑤ MainActivity · index.html 연결
# =====================================================================
print('\n[⑤ MainActivity · 페이지 연결]')
check('ma_codes_bridge', 'fun updateWidgetCodes(leftCode: String?, rightCode: String?): Boolean' in MAIN_KT
      and 'QuickTranslateWidget.saveCodes(this@MainActivity' in MAIN_KT, 'JsBridge.updateWidgetCodes')
check('ma_recent_bridge', 'fun updateWidgetRecent(src: String?, tgt: String?, srcLabel: String?, tgtLabel: String?): Boolean' in MAIN_KT
      and 'QuickTranslateWidget.saveRecent(this@MainActivity' in MAIN_KT, 'JsBridge.updateWidgetRecent')
check('js_native_codes', 'Native.updateWidgetCodes = function(leftCode, rightCode)' in html
      and 'B.updateWidgetCodes' in html, 'Native.updateWidgetCodes → AndroidBridge')
check('js_native_recent', 'Native.updateWidgetRecent = function(src, tgt, srcLabel, tgtLabel)' in html
      and 'B.updateWidgetRecent' in html, 'Native.updateWidgetRecent → AndroidBridge')

WIDGET = block('/* ==== v165 오른쪽 비서 슬라이드', '/* ==== /v165 widget + swipe ==== */')
check('js_widget_blk', len(WIDGET) > 2500, '%d 바이트' % len(WIDGET))
check('js_sync_codes', "if(typeof AND.updateWidgetCodes === 'function') AND.updateWidgetCodes(leftCode, rightCode);" in WIDGET,
      'v165WidgetSync → 언어 코드도 저장')
check('js_recent_fn', 'function v165WidgetRecent(src, tgt, from, to)' in WIDGET
      and 'AND.updateWidgetRecent(s, t, v165WidgetLangName(from' in WIDGET, 'v165WidgetRecent')
check('js_push_recent_hook', 'function pushRecent(q, text, from, to)' in html
      and 'if(typeof v165WidgetRecent === \'function\') v165WidgetRecent(q, text, from, to);' in html,
      'pushRecent → 위젯 최근 텍스트')
check('js_push_call_sites', 'pushRecent(q, text, from, to);' in html and 'pushRecent(say, text, from, to);' in html,
      '번역이 끝나는 두 곳 모두 언어와 함께 넘긴다')

PRE = r'''
var __calls = { sync: [], codes: [], recent: [], start: [] };
var __els = {};
function $(id){ return __els[id] || null; }
var document = { getElementById: function(id){ return __els[id] || null; } };
var window = { innerWidth: 360, innerHeight: 800 };
function setTimeout(fn, ms){ return 1; }
function langInfo(c){ var t = { ko: { fl: '🇰🇷', name: '한국어' }, en: { fl: '🇺🇸', name: '영어' }, th: { fl: '🇹🇭', name: '태국어' } };
  return t[c] || { fl: '🌐', name: c }; }
var sl = 'ko', tl = 'en';
function bottomLang(){ return 'en'; }
function stopSpeak(){}
function stopDialog(){}
function clearMicLock(){}
function holdEnd(){}
function jbSplashHide(){}
function startListen(w, l, k){ __calls.start.push(w); return true; }
window.SpeechRecognition = function(){};
var AND = {
  updateWidgetLangs: function(l, r){ __calls.sync = [l, r]; return true; },
  updateWidgetCodes: function(l, r){ __calls.codes = [l, r]; return true; },
  updateWidgetRecent: function(s, t, sl, tl){ __calls.recent = [s, t, sl, tl]; return true; }
};
var R = {};
'''
TEST = r'''
/* v165WidgetSync — 이름표 + 언어 코드 함께 */
R.sync = v165WidgetSync() === true && __calls.sync[0] === '🇰🇷 한국어' && __calls.sync[1] === '🇺🇸 영어';
R.codes = __calls.codes[0] === 'ko' && __calls.codes[1] === 'en';
/* v165WidgetRecent — 앱 번역 결과가 위젯 카드로 */
R.recent = v165WidgetRecent('안녕하세요', 'Hello', 'ko', 'en') === true
  && __calls.recent[0] === '안녕하세요' && __calls.recent[1] === 'Hello'
  && __calls.recent[2] === '🇰🇷 한국어' && __calls.recent[3] === '🇺🇸 영어';
R.recent_empty = v165WidgetRecent('', 'Hello', 'ko', 'en') === false;
/* 옛 앱(다리 함수 없음)이어도 sync 는 그대로 true */
var savedCodes = AND.updateWidgetCodes, savedRecent = AND.updateWidgetRecent;
AND.updateWidgetCodes = undefined; AND.updateWidgetRecent = undefined;
R.old_sync = v165WidgetSync() === true;
R.old_recent_safe = v165WidgetRecent('a', 'b', 'ko', 'en') === false;
AND.updateWidgetCodes = savedCodes; AND.updateWidgetRecent = savedRecent;
/* 위젯 버튼 → 미니 팝업에서 그 쪽 언어로 듣기 */
window.jbWidgetStartMic('right');
R.mic_right = __calls.start[__calls.start.length - 1] === 'tgt';
window.jbWidgetStartMic('left');
R.mic_left = __calls.start[__calls.start.length - 1] === 'src';
JSON.stringify(R);
'''
res = json.loads(quickjs.Context().eval(PRE + WIDGET + TEST))
check('run_sync', res.get('sync') is True, '지금 언어 이름표 동기화')
check('run_codes', res.get('codes') is True, '언어 코드 ko / en 저장')
check('run_recent', res.get('recent') is True, '앱 번역 결과 → 위젯 최근 한국어/영어')
check('run_recent_empty', res.get('recent_empty') is True, '빈 번역은 안 보낸다')
check('run_old_sync', res.get('old_sync') is True, '옛 앱이어도 sync 는 true')
check('run_old_recent', res.get('old_recent_safe') is True, '옛 앱이면 조용히 false')
check('run_mic_side', res.get('mic_right') is True and res.get('mic_left') is True,
      'left = 내 말(src) · right = 상대 말(tgt)')

# =====================================================================
# ⑥ 버전 · 파일 · 문법
# =====================================================================
print('\n[⑥ 버전 · 파일]')
check('ver_code', 'versionCode = 184' in GRADLE, 'versionCode 181')
check('ver_name', 'versionName = "1.8.4"' in GRADLE, 'versionName 1.8.1')
check('ver_footer', '<div class="footver">June bee Version 1.8.4</div>' in html
      and 'June bee Version 1.8.0' not in html, '푸터 1.8.1')
check('ver_aitrip', 'id="aiTripVer">June bee Version 1.8.4' in html, '여행비서 버전 표기')
check('ver_dict', "appVersion:{ko:'June bee Version 1.8.4'" in html, 'appVersion 사전')

same = False
try:
    same = open(ASSETS, 'rb').read() == open(path, 'rb').read()
except Exception:
    same = False
check('assets_same', same, 'assets/index.html 과 바이트 동일')

blocks = re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', html, re.S)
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
print('v181 모든 검사 통과 ✅')
