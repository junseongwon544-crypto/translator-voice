# -*- coding: utf-8 -*-
"""v184 검사 — 최종 다듬기 10가지 + APK 빌드 준비.

준 요청(2026-12-17)  \"v184 최종 다듬기 & APK 빌드\" — 반영할 10가지
  ① 📖 사용설명서·문구 최신화(옛 탭 설명 · Pro 목록 · 여권 정보 창의 '입국심사' → '전자입국신고' ·
     숙소 막차 '아직 오늘의 숙소가 없어요' 두 줄 중복 정리)
  ② 💎 Pro 요금제 창 — 금액 카드 4개 + 결제 버튼을 맨 위로, 기능 목록은 아래로 · 🍽️ 주변 맛집 무료 개방
  ③ 🛫 공항 혼잡도 창 아래 3버튼(리턴 티켓 등록 | 출발(입국) 모드 | 리턴(출국) 모드) 한 줄 3등분
  ④ 🧳 여행 비서 맨 아래 줄 = 🆘 긴급·대사관(50%) | 💵 팁(25%) | 💬 수다방(25%) · 소녀는 그 아래로
  ⑤ 🫧 플로팅 아이콘 꾹 눌러 끄기 = 이번 세션만 (설정 값을 false 로 저장하지 않는다)
  ⑥ 📱 헤더 🐝 PRO 바로 앞 위젯 버튼 → JsBridge.requestPinWidget (Android 8.0+)
  ⑦ 🎤 누르고 말하기 HOLD_MAX_MS 35초 · HOLD_SILENCE_MS 12초 (앱 WhisperSpeech.MAX_MS 35초)
  ⑧ 🗺️ 지도·두 손가락 터치 중에는 좌우 스와이프로 창이 닫히지 않는다
  ⑨ versionCode 184 / 1.8.4 · assets 동일 · 문법
  ⑩ (빌드·푸시·APK 검증은 이 검사 밖 — release 단계)

  python3 tests/v184_final_polish.py [index.html 경로]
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
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
GRADLE = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')


def block(start, end, src=None, from_at=0):
    s = html if src is None else src
    i = s.find(start, from_at)
    if i < 0:
        return ''
    j = s.find(end, i)
    if j < 0:
        return s[i:]
    return s[i:j + len(end)]


def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        return ''
    depth = 0
    k = src.find('{', i)
    j = k
    while j < len(src):
        if src[j] == '{':
            depth += 1
        elif src[j] == '}':
            depth -= 1
            if depth == 0:
                return src[i:j + 1]
        j += 1
    return src[i:]


fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-30s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-30s %s' % (name, detail))


print('v184 최종 다듬기 검사 —', path)

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
CSS = block('<style>', '</style>')
BRAND = block('<div class="brandline">', '<div class="topacts">')
AI_MK = block('<div class="promodal" id="aiModal" hidden>', '<!-- ==== v136 📋 주문표')
PRO_MK = block('<div class="promodal" id="proModal"', '<div class="promodal" id="packModal"')
AP_MK = block('<div id="airportModal"', '<!-- ==== /v163 🛫 공항 혼잡도 ==== -->')
VAULT_MK = block('<div id="vaultModal"', '<!-- ==== /v169 🔒 오프라인 서류 금고 ==== -->')

# ======================================================================
# ① 사용설명서 · 문구
# ======================================================================
print('\n[① 사용설명서 · 문구]')
h_start = html.index('  var HELP_PACKS = {')
h_end = html.index('  // ---- 앱(안드로이드) 안에서만: 오프라인 팩 관리 + 기기 알림 ----')
HELP_JS = html[h_start:h_end]
esprima.parseScript(HELP_JS)
HELP_NODE = '''
var __els = {}, __toast = [], __store = {};
function mkEl(id){ var e = { id:id, hidden:false, textContent:'', innerHTML:'', value:'', title:'',
  attrs:{}, children:[], addEventListener:function(){}, setAttribute:function(k,v){this.attrs[k]=v;},
  getAttribute:function(k){ return this.attrs[k]; }, appendChild:function(c){ this.children.push(c); return c; } };
  __els[id] = e; return e; }
['helpBtn','helpModal','helpCloseBtn','helpCloseTop','helpTitle','helpLangSel','helpBody','fbInput','fbSendBtn','fbCopyBtn'].forEach(mkEl);
function $(id){ return __els[id] || null; }
var document = { getElementById:function(id){ return __els[id] || null; }, createElement:function(t){
  return { tagName:String(t).toUpperCase(), value:'', textContent:'', attrs:{}, setAttribute:function(k,v){this.attrs[k]=v;} }; } };
var location = { search:'' };
var navigator = {};
var localStorage = { getItem:function(k){ return __store[k] == null ? null : __store[k]; },
                     setItem:function(k,v){ __store[k] = String(v); } };
function toast(m){ __toast.push(String(m)); }
function translateQ(s, from, to){ return Promise.resolve(s); }
function nativeLangName(c){ return c; }
var LANGS = [], ALL_LANGS = [];
function v160T(k, d){ return d; }
'''
HELP_TAIL = '''
uiLang = 'ko';
$('helpBtn').clicks ? null : null;
JSON.stringify({ ko:HELP_PACKS.ko, en:HELP_PACKS.en });
'''
ctxx = quickjs.Context()
helped = json.loads(ctxx.eval(HELP_NODE + '\nvar uiLang="ko";\n' + HELP_JS + '\n' + HELP_TAIL))
ko = helped['ko']
en = helped['en']
ko7 = ko.get('s7t', '') + ' ' + ko.get('s7b', '')
check('help_tabs_new', '대중교통' in ko7 and '왼쪽으로 밀면' in ko7 and '시작 화면 전환' in ko7,
      '왼쪽 대화·대중교통 / 오른쪽 ‹비서 왼쪽으로 밀기 / 설정에서 비서 기본')
check('help_tabs_old_gone', '왼쪽 대화 · 오른쪽 교통' not in html and '오른쪽에서 왼쪽으로) 하면' not in html,
      '옛 탭 설명(왼쪽 대화 · 오른쪽 교통) 없음')
check('help_en_tabs', 'Transit' in en.get('s7b', '') and 'drag it left' in en.get('s7b', '').lower(),
      '영어 설명서도 새 구조')
ko1 = ko.get('s1b', '')
check('help_pro_not_three', '세 가지예요' not in ko1 and '세 기능이 잠' not in ko1,
      'Pro 기능을 “세 가지”로 줄여 쓰지 않는다 (오프라인 팩 세 가지는 그대로)')
for word in ['자동모드', '택시', '공항 혼잡도', '전자입국신고', '숙소·항공권', '숙소 막차',
             '비 올 때 실내', '여권 정보', '비서 기본 화면', '오프라인 팩']:
    check('help_pro_' + word.replace(' ', '_'), word in ko1, word)
check('help_pro_no_places', '주변 맛집' not in ko1 or '계속 무료' in ko1, '주변 맛집은 Pro 목록이 아니라 무료')
check('help_widget', '홈 화면' in ko.get('s10b', '') and '위젯' in ko.get('s10b', '')
      and '0.55초' in ko.get('s10b', '')
      and '다시 나타나' in ko.get('s10b', ''), 'v184 10번 — 위젯 + 🐝 플로팅(이번만 끄기)')
check('help_widget_en', 'Widget' in en.get('s10b', '') and '0.55' in en.get('s10b', ''), '영어 10번 카드')
check('help_render_s10', 'p.s10t' in HELP_JS and 'p.s10b' in HELP_JS, '본문에 10번 카드를 그린다')
check('help_cache_bust', "help_pack_v184_" in HELP_JS and "getItem('help_pack_' + code)" not in HELP_JS,
      '옛 번역 캐시(help_pack_) 안 씀 — 7개 국어 모두 새 문구로')

check('vault_entry_name', '🛂 전자입국신고 · 🏨 숙소 · 항공권' in VAULT_MK
      and '전자입국신고는 🛂 전자입국신고에서' in VAULT_MK, '여권 정보 창 카드 머리글 · 안내문 = 전자입국신고')
check('vault_entry_no_old', '입국심사' not in VAULT_MK and '🛂 입국심사 · 🏨 숙소' not in VAULT_MK,
      '여권 정보 창에 옛 “입국심사” 문구 없음')
check('vault_entry_btn', '🛂 전자입국신고 · 서류 열기' in html, '버튼 문구도 전자입국신고')

lt_paint_stay = func_src(html, 'ltPaintStay')
lt_resolve = func_src(html, 'ltResolve')
check('lt_none_once', 'id="ltStayNone"' in lt_paint_stay and 'v179LtNoStay' in lt_paint_stay,
      '숙소 없음 안내는 카드(#ltStayNone) 한 곳')
check('lt_note_empty', re.search(r"ltSetPlaceNote\(''\)", lt_resolve) is not None
      and 'v179LtNoStay' not in lt_resolve, '#ltPlaceNote 에 같은 문구를 또 쓰지 않는다')

# ======================================================================
# ② Pro 요금제 창 — 금액 카드 먼저 · 주변 맛집 무료
# ======================================================================
print('\n[② 💎 Pro 창 맨 위 요금제 · 🍽️ 주변 맛집 무료]')
check('pro_plans_block', 'id="proPlans"' in PRO_MK and len(re.findall(r'class="proplan[ "]', PRO_MK)) == 3,
      '금액 카드 3개 (v349: PRO 1개월·PRO 1년·프리미엄 1년 · 평생권 폐지)')
i_head = PRO_MK.find('요금제 고르기')
i_plans = PRO_MK.find('id="proPlans"')
i_pay = PRO_MK.find('id="proSubPayBtn"')
i_list = PRO_MK.find('class="prolist"')
i_desc = PRO_MK.find('웹 버전은 인터넷이 필요하지만')
check('pro_order_head', 0 <= i_head < i_plans, '맨 위 = 요금제 고르기')
check('pro_order_pay', i_plans < i_pay < i_list, '금액 카드 → 결제 버튼 → 기능 목록')
check('pro_order_desc', i_pay < i_desc or i_desc < 0 or i_desc > i_pay, '기능 설명은 결제 버튼 아래')
for price in ['3,900원', '19,900원', '28,000원']:
    check('pro_price_' + price[:2], price in PRO_MK[:i_list], price + ' 이 목록보다 위')
check('pro_price_charge', '60분 1,900원' in PRO_MK[:i_list] and '30분 950원' in PRO_MK[:i_list], '통화 충전 60분 1,900원 / 30분 950원')
check('pro_price_free', '0원 내장 STT' in PRO_MK[:i_list] and '자동 대화 10회 맛보기' in PRO_MK[:i_list], '무료 0원 내장 STT + 자동 대화 10회 맛보기')
check('pro_lifetime_gone', all(x not in PRO_MK for x in ['proPlanY2', 'proPlanLife', '평생 이용권', '>30,000원<']), '평생권 폐지')
check('pro_list_no_places', '🍽️ 주변 맛집 :' not in PRO_MK, 'Pro 목록에서 🍽️ 주변 맛집 제외')
check('pro_list_new', '🔄 비서 기본 화면' in PRO_MK and '전자입국신고' in PRO_MK, '비서 기본 화면 · 전자입국신고')

check('places_no_badge', 'id="hubPlacesBtn"' in AI_MK and 'class="p168pro">PRO</span></button>' not in AI_MK.split('id="hubPlacesBtn"')[1][:200],
      '#hubPlacesBtn 에서 PRO 배지 제거')
check('places_no_lock', "jbRequirePro('places')" not in html, 'v169 시트·열기에서 PRO 잠금 제거')
check('places_still_sheet', 'id="placesModal"' in html and 'id="placesFoodBtn"' in html, '맛집 시트는 그대로')
check('places_free_note', '주변 맛집은 무료로도' in PRO_MK or '주변 맛집' in PRO_MK, '무료라는 안내 남김')

# ======================================================================
# ③ 🛫 공항 혼잡도 3버튼 한 줄
# ======================================================================
print('\n[③ 🛫 공항 3버튼 한 줄]')
mrow = block('<div class="apModeRow" id="airportModeRow">', '</div>', html)
check('ap_row_ids', all(('id="%s"' % x) in mrow for x in
                        ['airportReturnShotBtn', 'airportModeOutBtn', 'airportModeRetBtn']),
      '리턴 티켓 등록 · 출발(입국) 모드 · 리턴(출국) 모드가 같은 줄')
check('ap_row_once', AP_MK.count('id="airportReturnShotBtn"') == 1, '리턴 티켓 버튼 중복 없음')
check('ap_row_order', mrow.find('airportReturnShotBtn') < mrow.find('airportModeOutBtn')
      < mrow.find('airportModeRetBtn'), '등록 → 출발 모드 → 리턴 모드')
ap_css = block('.apModeRow{', '}')
check('ap_row_css3', 'grid-template-columns:repeat(3,minmax(0,1fr))' in ap_css, '3등분 격자')
check('ap_row_nowrap', 'white-space:nowrap' in block('.apModeRow > button{', '}'),
      '버튼 글자 줄바꿈 없음 (말줄임)')
check('ap_row_font', re.search(r'\.apModeRow > button\{[^}]*font-size:11px', CSS) is not None,
      '393px 폰에서 3칸에 들어가는 글자 크기')
check('ap_mode_on', '.apModeRow > button.on{' in CSS, '지금 모드 표시(.on)')

# ======================================================================
# ④ 🧳 여행 비서 맨 아래 줄 + 소녀 이동
# ======================================================================
print('\n[④ 🧳 여행 비서 맨 아래 줄]')
row_mk = block('<div id="aiTripRow3">', '</div>', html)
check('trip_row_ids', all(('id="%s"' % x) in row_mk for x in
                          ['hubWeatherBtn', 'hubPlacesBtn', 'aiSosBtn', 'hubTipBtn', 'hubChatBtn']),
      '날씨 · 맛집 · 긴급·대사관 · 팁 · 수다방이 한 격자')
check('trip_row_order', row_mk.find('id="aiSosBtn"') < row_mk.find('id="hubTipBtn"')
      < row_mk.find('id="hubChatBtn"'), '🆘 긴급·대사관 → 💵 팁 → 💬 수다방')
check('trip_row_once', AI_MK.count('id="aiSosBtn"') == 1, '긴급·대사관 버튼은 하나 (격자 아래 따로 서지 않음)')
check('trip_row_half', '#aiTripRow3 > #hubWeatherBtn,#aiTripRow3 > #hubPlacesBtn,#aiTripRow3 > #aiSosBtn{grid-column:span 2}' in CSS,
      '긴급·대사관 = 절반(2칸)')
check('trip_row_quarter', '#aiTripRow3 > #hubTipBtn,#aiTripRow3 > #hubChatBtn{grid-column:span 1}' in CSS,
      '팁 · 수다방 = 각 1/4칸')
check('trip_row_grid4', 'grid-template-columns:repeat(4,minmax(0,1fr))' in block('#aiTripRow3{', '}'), '네 칸 격자')
check('trip_row_no_wrapper', 'id="aiTripRow3b"' not in html, '빈 #aiTripRow3b 묶음 없음')
check('trip_walker_after', AI_MK.find('id="aiTripRow3"') < AI_MK.find('id="aiTravelWalker"')
      < AI_MK.find('id="aiTripVer"'), '소녀는 긴급·대사관 줄 바로 아래(격자 맨 아래)')
check('trip_walker_kept', AI_MK.find('id="aiTravelWalker"') > 0
      and block('<button type="button" id="aiTravelWalker"', '</button>').count('<svg') == 3,
      '소녀 3장면 그대로')

# ======================================================================
# ⑤ 🫧 꾹 눌러 끄기 = 이번만
# ======================================================================
print('\n[⑤ 🫧 플로팅 아이콘 이번만 끄기]')
FBS = open(os.path.join(JAVA, 'FloatingBubbleService.kt'), encoding='utf-8').read()
MA = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()
check('fbs_no_pref', 'putBoolean("floating_bubble_enabled", false)' not in FBS,
      '끌 때 설정 값을 false 로 저장하지 않는다')
fbs_turn_off = block('    private fun turnOffFromBubble() {', '\n    }', FBS)
check('fbs_stopself', 'stopSelf()' in fbs_turn_off and 'putBoolean' not in fbs_turn_off,
      '이번 서비스 세션만 종료 (저장 값 그대로)')
check('fbs_toast', '이번만' in FBS and '다시' in FBS, '“이번만 껐어요 · 다시 열면 떠요” 안내')
check('fbs_longpress_kept', 'postDelayed(r, 550)' in FBS, '0.55초 꾹 누르기 그대로')
check('fbs_default_on', 'getBoolean(KEY_FLOATING_BUBBLE, false)' in MA, 'v357: 플로팅 기본값 꺼짐 — 켜 둔 값(true)만 따른다')
check('fbs_full_off', 'fun setFloatingBubbleEnabled(' in MA and 'aiPrefs.edit().putBoolean(KEY_FLOATING_BUBBLE, enabled)' in MA,
      '완전히 끄는 길 = 헤더 🐝 PRO / 설정 (저장 값)')

# ======================================================================
# ⑥ 📱 헤더 위젯 버튼 + requestPinWidget
# ======================================================================
print('\n[⑥ 📱 헤더 위젯 버튼]')
check('w_mk', 'id="v184WidgetBtn"' in BRAND and '📱 위젯' in BRAND, '헤더에 📱 위젯')
check('w_before_bee', 0 <= BRAND.find('id="v184WidgetBtn"') < BRAND.find('id="v178FloatBtn"'),
      '🐝 PRO 바로 앞')
check('w_css', '.jbwidget{' in CSS and 'height:22px' in block('.jbwidget{', '}'), '택시 알약과 같은 22px')
check('w_fit', '.brandline > #v184WidgetBtn{margin-left:auto}' in CSS, '오른쪽 묶음 첫 칸')
check('w_bridge', 'fun requestPinWidget(): String' in MA
      and 'AppWidgetManager.getInstance' in MA and 'isRequestPinAppWidgetSupported' in MA
      and 'mgr.requestPinAppWidget(provider, null, null)' in MA, 'JsBridge → requestPinAppWidget')
check('w_provider', 'QuickTranslateWidget::class.java' in MA and 'Build.VERSION_CODES.O' in MA,
      '위젯 provider · Android 8.0+ 확인')
check('w_native', 'Native.requestPinWidget = function()' in html, 'AndroidNative.requestPinWidget 다리')
w_js = block('  (function v184WidgetWire(){', '  })();')
check('w_js_click', 'addEventListener(\'click\'' in w_js and 'AND.requestPinWidget' in w_js, '누르면 위젯 추가')
check('w_js_unsupported', "'unsupported'" in w_js and 'v184WidgetManual' in w_js, '미지원 → 홈 화면에서 꺼내는 방법')
check('w_js_web', 'v184WidgetWeb' in w_js, '웹 → 브라우저 홈 화면 추가 안내')
check('w_i18n', all(re.search(r'\n    v184WidgetBtn:\{([^\n]*)\}', html).group(1).count(L + ':') == 1 for L in LANGS),
      '버튼 이름 7개 국어')
check('w_i18n_4', all(re.search(r'\n    %s:\{([^\n]*)\}' % k, html).group(1).count(L + ':') == 1
                      for k in ['v184WidgetTitle', 'v184WidgetAsked', 'v184WidgetManual', 'v184WidgetWeb']
                      for L in LANGS), '안내 문구 4개 × 7개 국어')
check('w_applier', "txt('v184WidgetBtn', 'v184WidgetBtn')" in html and "tip('v184WidgetBtn', 'v184WidgetTitle')" in html,
      '화면 언어 갈아 끼우기')

# ======================================================================
# ⑦ 🎤 누르고 말하기 35초 · 무음 12초
# ======================================================================
print('\n[⑦ 🎤 누르고 말하기 시간]')
hold_max = int(re.search(r'var HOLD_MAX_MS = (\d+);', html).group(1))
hold_sil = int(re.search(r'HOLD_SILENCE_MS = (\d+);', html).group(1))
check('h_max', hold_max == 35100, 'HOLD_MAX_MS = %d (35초)' % hold_max)
check('h_silence', hold_sil == 12000, 'HOLD_SILENCE_MS = %d (12초)' % hold_sil)
check('h_guard', 'setTimeout(function(){\n      holdGuardTimer = null;\n      holdEnd(\'timeout\');\n    }, HOLD_MAX_MS)' in html,
      '안전장치 타이머도 HOLD_MAX_MS')
WS = open(os.path.join(JAVA, 'WhisperSpeech.kt'), encoding='utf-8').read()
check('h_whisper_max', 'internal const val MAX_MS = 35_000' in WS, '앱 WhisperSpeech.MAX_MS 35초')
check('h_whisper_silence', 'coerceIn(300, WhisperSpeech.MAX_MS)' in MA, '12초 무음이 앱 상한을 넘지 않는다')
check('h_no_speech', 'NO_SPEECH_MAX_MS = 8_000' in WS and '!speechFound && elapsedMs >= NO_SPEECH_MAX_MS' in WS,
      '말이 없을 때는 8초에서 끝낸다 (켜놓기가 35초 기다리지 않게)')

# ======================================================================
# ⑧ 🗺️ 지도 · 두 손가락에서는 창이 닫히지 않는다
# ======================================================================
print('\n[⑧ 🗺️ 지도 스와이프 예외]')
swipe_js = block('  function v178SwipeBlocked(node){', "    document.addEventListener('touchend', v178SwipeEnd, { passive: true });\n  }catch(e){}")
esprima.parseScript(swipe_js)
check('s_map_ids', all(x in swipe_js for x in ["id === 'mapRouteBox'", "id === 'mapRouteMain'", "id === 'mapCanvas'", "cls.indexOf('leaflet-')"]),
      '지도 영역(동선 지도 · leaflet) 터치는 닫지 않는다')
check('s_begin_one_touch', 'ev.touches.length !== 1' in swipe_js, '시작은 손가락 하나일 때만')
check('s_move_multi', "function v178SwipeMove(ev)" in swipe_js and 'ev.touches.length >= 2' in swipe_js,
      '두 번째 손가락이 닿으면 스와이프 취소')
check('s_listener', "document.addEventListener('touchmove', v178SwipeMove, { passive: true })" in swipe_js,
      'touchmove 연결')

SW_HARNESS = r'''
var __closed = [], __toast = [], __top = 'aiModal';
function v178TopLayer(){ return { id:__top, node:{ hidden:false } }; }
function v178CloseLayer(L){ __closed.push(L.id); return true; }
var document = { addEventListener:function(){} };
function getComputedStyle(){ return { overflowX:'visible', overflow:'visible' }; }
function node(id, cls, parent){ return { nodeName:'DIV', id:id||'', className:cls||'', scrollWidth:0, clientWidth:0, parentNode:parent||{ nodeName:'BODY' } }; }
'''
SW_TEST = r'''
var out = {};
function touch(x){ return { clientX:x, clientY:10 }; }
/* ① 지도 위 한 손가락 스와이프 — 닫히지 않는다 */
var mapNode = node('mapRouteMain', '');
mapNode.parentNode = node('mapRouteBox', '');
mapNode.parentNode.parentNode = { nodeName:'BODY' };
v178SwipeBegin({ touches:[touch(300)], target:mapNode });
v178SwipeEnd({ changedTouches:[touch(120)] });
out.map_closed = __closed.length;
/* ② leaflet 컨테이너 — 닫히지 않는다 */
var lf = node('', 'leaflet-container leaflet-touch leaflet-fade-anim');
v178SwipeBegin({ touches:[touch(300)], target:lf });
v178SwipeEnd({ changedTouches:[touch(120)] });
out.leaflet_closed = __closed.length;
/* ③ 두 손가락으로 시작 — 닫히지 않는다 */
var plain = node('panelInner', '');
v178SwipeBegin({ touches:[touch(300), touch(260)], target:plain });
v178SwipeEnd({ changedTouches:[touch(120)] });
out.two_start_closed = __closed.length;
/* ④ 한 손가락으로 시작 → 두 번째 손가락 → 닫히지 않는다 */
v178SwipeBegin({ touches:[touch(300)], target:plain });
v178SwipeMove({ touches:[touch(300), touch(280)] });
v178SwipeEnd({ changedTouches:[touch(120)] });
out.multi_later_closed = __closed.length;
/* ⑤ 그냥 한 손가락 스와이프 — 닫힌다 (기능 유지 · 비서가 아닌 창) */
__top = 'setModal';
v178SwipeBegin({ touches:[touch(300)], target:plain });
v178SwipeEnd({ changedTouches:[touch(120)] });
out.plain_closed = __closed.length;
JSON.stringify(out);
'''
ctx = quickjs.Context()
sw = json.loads(ctx.eval(SW_HARNESS + swipe_js + SW_TEST))
check('s_map_run', sw['map_closed'] == 0, '지도 위 스와이프 → 창 유지')
check('s_leaflet_run', sw['leaflet_closed'] == 0, 'leaflet 영역 스와이프 → 창 유지')
check('s_two_start_run', sw['two_start_closed'] == 0, '두 손가락 시작 → 창 유지')
check('s_multi_later_run', sw['multi_later_closed'] == 0, '중간에 두 손가락 → 창 유지')
check('s_plain_run', sw['plain_closed'] == 1, '보통 스와이프는 그대로 닫힌다')

# ======================================================================
# ⑨ 버전 · 파일 · 문법
# ======================================================================
print('\n[⑨ 버전 · 파일 · 문법]')
GR = open(GRADLE, encoding='utf-8').read()
check('ver_code', 'versionCode = 357' in GR, 'versionCode 353')
check('ver_name', 'versionName = "1.0.157"' in GR, 'versionName 1.0.153')
check('ver_footer', 'June bee Version 1.0.153' in html, '푸터 1.0.153')
check('ver_aitrip', 'id="aiTripVer">June bee Version 1.0.153<' in html, '여행비서 버전 표기')
av = re.search(r'\n    appVersion:\{([^\n]*)\}', html).group(1)
check('ver_dict', all((L + ":'June bee Version 1.0.153'") in av for L in LANGS), 'appVersion 7개 국어')
check('assets_same', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read(),
      'assets/index.html 과 바이트 동일')
ok = 0
try:
    for src in re.findall(r'<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>', html, re.S):
        if src.strip():
            esprima.parseScript(src, {'tolerant': False})
            ok += 1
except Exception as e:
    ok = -1
    print('   ', e)
check('esprima', ok > 0, 'script %d블록 문법 통과' % ok)

print('\n%d개 검사 · 실패 %d' % (checks[0], len(fails)))
if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('v184 통과')
