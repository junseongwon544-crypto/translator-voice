# -*- coding: utf-8 -*-
"""v166 검사 — ① 🔍 내 비행기 지연 · 게이트 실시간 확인 (티켓 판독 편명 → Google · FlightAware)
② 편명을 못 읽었어도 직접 넣어 조회 (#airportFlightInput + 조회)
③ 홈 화면 위젯 ✈️ 공항 · 비행기 (EXTRA_WIDGET_ACTION="airport" → window.jbWidgetOpenAirport())

준 요청(2026-12-16)
  "오 그거 기억해서 나한테 말해줘 중요 기능으로 넣자. 그리고 위젯으로도"
    · 🛫 공항 혼잡도 결과 카드의 편명(KE651 · LJ003 · TW101 · 7C101 …)으로
      🔍 실시간 지연 · 게이트 확인 → https://www.google.com/search?q=<편명>+flight+status
      ✈️ FlightAware 상세 운항 보기 → https://www.flightaware.com/live/flight/<편명>
    · 위젯의 ✈️ 공항 · 비행기 를 누르면 앱이 열리자마자 #airportModal(공항 혼잡도 · 내 비행기)이 뜬다
    · 문구는 7개 국어(ko/en/ja/zh/th/vi/es)

  python3 tests/v166_flight_status_widget.py [index.html 경로]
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


print('v166 검사 —', path)

CSS = block('<style>', '</style>')
AP_MK = block('<div id="airportModal" hidden>', '<!-- ==== /v163 🛫 공항 혼잡도 ==== -->')
V166 = block('  /* ==== v166 🔍 내 비행기 지연', '/* ==== /v166 내 비행기 ==== */')
HUB = block('/* ==== v163 여행 허브 — tests/travel_hub_v163.py', '  /* ==== /v163 여행 허브 ==== */')

V_DICT_I = html.find('var V160_T = {')
V_DICT_J = html.find('\n  };', V_DICT_I) if V_DICT_I >= 0 else -1
V160D = html[V_DICT_I:V_DICT_J + 6] if (V_DICT_I >= 0 and V_DICT_J > 0) else ''
APPLY = block('  function v160ApplyExtraUi(){', "  try{ if(typeof window !== 'undefined'){ window.v160T")

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
NEW_KEYS = ['apFxTitle', 'apFxGoogle', 'apFxAware', 'apFxPh', 'apFxGo', 'apFxNote',
            'apFxLive', 'apFxBad', 'apFxTyped']

check('blk_v166', len(V166) > 4000, 'v166 블록 %d 바이트' % len(V166))
check('blk_ap_mk', len(AP_MK) > 1500, '공항 창 %d 바이트' % len(AP_MK))

# =====================================================================
# ① 마크업 — 내 비행기 칸 (입력 · 조회 · 두 바로가기)
# =====================================================================
print('\n[① 마크업]')
check('mk_box', 'id="airportFlightBox"' in AP_MK, '#airportFlightBox')
check('mk_in_modal', AP_MK.find('id="airportFlightBox"') > AP_MK.find('id="airportShotBtn"'),
      '📸 티켓 불러오기 아래')
check('mk_before_card', AP_MK.find('id="airportFlightBox"') < AP_MK.find('id="airportCard"'),
      '결과 카드 바로 위 (티켓을 읽으면 카드와 함께 보인다)')
check('mk_head', 'id="airportFlightHead"' in AP_MK and '지연 · 게이트 실시간 확인' in AP_MK,
      '🔍 내 비행기 지연 · 게이트 실시간 확인')
check('mk_input', 'id="airportFlightInput"' in AP_MK and 'type="text"' in AP_MK, '#airportFlightInput')
check('mk_input_ph', 'placeholder="편명 (예: KE651)"' in AP_MK, '예: KE651 안내')
check('mk_input_attrs', 'autocapitalize="characters"' in AP_MK and 'spellcheck="false"' in AP_MK
      and 'maxlength="8"' in AP_MK, '대문자 · 자동수정 끔 · 8자')
check('mk_input_aria', 'aria-label="편명 (예: KE651)"' in AP_MK, 'aria-label')
check('mk_go', 'id="airportFlightGoBtn"' in AP_MK and '>조회<' in AP_MK, '조회 버튼')
check('mk_go_after_input', AP_MK.find('id="airportFlightInput"') < AP_MK.find('id="airportFlightGoBtn"'),
      '입력 칸 오른쪽')
check('mk_google_btn', 'id="airportFlightGoogleBtn"' in AP_MK and '실시간 지연 · 게이트 확인' in AP_MK,
      '🔍 실시간 지연 · 게이트 확인')
check('mk_aware_btn', 'id="airportFlightAwareBtn"' in AP_MK and 'FlightAware 상세 운항 보기' in AP_MK,
      '✈️ FlightAware 상세 운항 보기')
check('mk_btn_hidden', re.search(r'id="airportFlightGoogleBtn"[^>]*hidden', AP_MK) is not None
      and re.search(r'id="airportFlightAwareBtn"[^>]*hidden', AP_MK) is not None,
      '편명을 알기 전엔 두 버튼 hidden')
check('mk_note', 'id="airportFlightNote"' in AP_MK and '편명을 넣으면' in AP_MK, '안내 한 줄')
check('mk_order', AP_MK.find('id="airportFlightInput"') < AP_MK.find('id="airportFlightNote"')
      < AP_MK.find('id="airportFlightGoogleBtn"') < AP_MK.find('id="airportFlightAwareBtn"'),
      '입력 → 안내 → 두 바로가기')
check('mk_title', '🛫 공항 혼잡도 · 내 비행기' in AP_MK, '창 제목에 내 비행기')
check('mk_kept', 'id="airportShotBtn"' in AP_MK and 'id="airportOpenBtn"' in AP_MK
      and 'id="airportKr"' in AP_MK and 'id="airportIntl"' in AP_MK, 'v163 기능 그대로')

# =====================================================================
# ② CSS
# =====================================================================
print('\n[② CSS]')
for sel in ['#airportFlightBox{', '#airportFlightHead{', '#airportFlightRow{', '#airportFlightInput{',
            '#airportFlightGoBtn{', '#airportFlightNote{', '#airportFlightGoogleBtn,#airportFlightAwareBtn{']:
    check('css_' + sel.strip('#{,').split(',')[0], sel in CSS, sel)
check('css_box_look', re.search(r'#airportFlightBox\{[^}]*border-radius:16px', CSS) is not None
      and 'rgba(37,99,235' in CSS, '파란 테두리 카드')
check('css_row_flex', re.search(r'#airportFlightRow\{[^}]*display:flex', CSS) is not None,
      '입력 + 조회 한 줄')
check('css_input_touch', re.search(r'#airportFlightInput\{[^}]*min-height:44px', CSS) is not None,
      '손가락 크기 44px')
check('css_input_upper', re.search(r'#airportFlightInput\{[^}]*text-transform:uppercase', CSS) is not None,
      '대문자로 보인다')
check('css_hidden', '#airportFlightGoogleBtn[hidden],#airportFlightAwareBtn[hidden]{display:none}' in CSS,
      '[hidden] 이면 숨김')
check('css_btn_touch', re.search(r'#airportFlightGoogleBtn,#airportFlightAwareBtn\{[^}]*min-height:46px', CSS)
      is not None, '바로가기 46px')

# =====================================================================
# ③ JS 정적 — 주소 · 편명 정리 · 카드 연결
# =====================================================================
print('\n[③ JS 정적]')
check('js_google_url', "'https://www.google.com/search?q=' + n + '+flight+status'" in V166,
      'Google: <편명>+flight+status')
check('js_aware_url', "'https://ko.flightaware.com/live/flight/' + v166FlightIcao(n)" in V166,
      'v168: FlightAware ICAO 직링크 (ko.flightaware.com)')
check('js_iata_icao', 'var V166_IATA_ICAO' in V166 and "KE:'KAL'" in V166 and "OZ:'AAR'" in V166
      and "TG:'THA'" in V166 and "'7C':'JJA'" in V166 and "'9C':'CQH'" in V166,
      'v168: IATA→ICAO 변환 테이블')
check('js_card_mk', 'id="airportFlightCard"' in AP_MK and 'id="afcOrigCode"' in AP_MK
      and 'id="afcDestCode"' in AP_MK and 'id="afcBadge"' in AP_MK
      and 'id="airportFlightAwareMapBtn"' in AP_MK, 'v168: 앱 안 항공편 다크 카드')
check('js_card_fetch', 'function v168FlightFetch(' in V166 and "'/?flight='" in V166
      and 'AI_PROXY_URL' in V166, 'v168: 워커 ?flight= 로 조회')
check('js_card_fallback', 'airportFlightGoogleBtn' in V166 and 'airportFlightAwareBtn' in V166,
      'v168: 실패 시 기존 링크 폴백 버튼')
check('js_norm_fn', 'function v166FlightNorm(raw)' in V166, '편명 정리 함수')
check('js_norm_strip', "replace(/[\\s\\-_.]/g, '')" in V166, '공백·하이픈 제거')
check('js_norm_upper', 'String(raw == null ? \'\' : raw).toUpperCase()' in V166, '대문자로')
check('js_norm_letters', '/[A-Z]/' in V166, '숫자만인 것은 편명이 아니다')
check('js_open_fn', 'function v166Open(url)' in V166 and 'AND.openExternalUrl' in V166
      and "window.open(u, '_blank')" in V166, '앱은 외부 브라우저 · 웹은 새 창')
check('js_open_https', "if(!/^https:\\/\\/[^\\s\"'<>]+$/i.test(u)) return false;" in V166, 'https 만 연다')
check('js_set_fn', 'function v166FlightSet(raw, typedHint)' in V166, '칸·버튼 상태 맞추기')
check('js_paint_fn', 'function v166FlightPaint(entry)' in V166, '티켓 판독 결과 → 칸')
check('js_entry_flight', "(entry && entry.flight) ? String(entry.flight) : ''" in V166, 'apLast.flight')
check('js_card_hook', 'if(typeof window.v166FlightPaint === \'function\') window.v166FlightPaint(e);' in HUB,
      'v163ApPaintCard 가 부른다')
check('js_repaint', 'function v166FlightRepaint()' in V166, '언어를 바꾸면 다시 칠한다')
check('js_repaint_listed', "'v166FlightRepaint'" in APPLY, 'applier 다시 그리기 목록')
check('js_wire_go', "v166Wire('airportFlightGoBtn', 'click'" in V166, '조회 버튼 배선')
check('js_wire_google', "v166Wire('airportFlightGoogleBtn', 'click'" in V166, 'Google 바로가기 배선')
check('js_wire_aware', "v166Wire('airportFlightAwareBtn', 'click'" in V166, 'FlightAware 배선')
check('js_enter', "if(k === 'Enter' || k === 13)" in V166, '키보드 Enter 로도 조회')
check('js_bad', 'function v166FlightBad()' in V166 and "toast(t)" in V166, '잘못된 편명은 안내만')
check('js_widget_fn', 'function v166WidgetOpenAirport(tries)' in V166
      and 'window.jbWidgetOpenAirport = function(){ return v166WidgetOpenAirport(0); }' in V166,
      'window.jbWidgetOpenAirport')
check('js_widget_tries', 'V166_WIDGET_TRIES = 24' in V166 and '250)' in V166, '250ms 씩 6초까지')
check('js_widget_hub', "hub.apOpenModal('')" in V166 and 'window.jbTravelHub' in V166,
      '여행 허브의 공항 창을 연다')
check('js_widget_fallback', "var m = v166El('airportModal')" in V166
      and 'm.hidden = false' in V166, '허브가 없으면 창만이라도')
check('js_widget_splash', "if(typeof jbSplashHide === 'function') jbSplashHide();" in V166,
      '스플래시를 기다리지 않는다')

# =====================================================================
# ④ 실행 검사 — 편명 정리 · 주소 · 칸/버튼 · 조회 (quickjs)
# =====================================================================
print('\n[④ 실행 — 편명 · 주소 · 칸]')
PRE = r'''
var __els = {}, __opened = [], __toasts = [], __timers = [];
function __mk(id){
  return { id: id, hidden: false, value: '', textContent: '', className: '', _h: {},
           setAttribute: function(k, v){ this['attr_' + k] = String(v); },
           addEventListener: function(ev, fn){ (this._h[ev] = this._h[ev] || []).push(fn); },
           fire: function(ev, arg){ (this._h[ev] || []).forEach(function(f){ f(arg); }); },
           focus: function(){ this.focused = true; } };
}
['airportModal','airportFlightInput','airportFlightGoBtn','airportFlightGoogleBtn',
 'airportFlightAwareBtn','airportFlightNote','airportFlightCard','airportFlightAwareMapBtn',
 'afcFlightNo','afcBadge','afcOrigCode','afcOrigName','afcDestCode','afcDestName',
 'afcDepSch','afcDepEst','afcDepActRow','afcDepAct','afcArrSch','afcArrEst','afcArrActRow','afcArrAct',
 'afcDepTg','afcDestTg','afcEte','afcStatusNote'].forEach(function(id){ __els[id] = __mk(id); });
var document = { getElementById: function(id){ return __els[id] || null; } };
var setTimeout = function(fn, ms){ __timers.push({ fn: fn, ms: ms }); return __timers.length; };
function __runTimers(){ var n = 0; while(__timers.length && n < 40){ __timers.shift().fn(); n++; } }
function toast(m){ __toasts.push(String(m)); }
function v160T(key, dflt){ return dflt; }
var AND = { openExternalUrl: function(u){ __opened.push(String(u)); return true; } };
var location = { href: '' };
var window = {};
var R = {};
'''
TEST = r'''
/* ---- 편명 정리 ---- */
R.n1 = v166FlightNorm('KE651');
R.n2 = v166FlightNorm('ke 651');
R.n3 = v166FlightNorm('KE-651');
R.n4 = v166FlightNorm('KE651/12A');
R.n5 = v166FlightNorm(' LJ003 ');
R.n6 = v166FlightNorm('tw101');
R.n7 = v166FlightNorm('7C101');
R.n8 = v166FlightNorm('OZ204');
R.n9 = v166FlightNorm('KAL651');
R.n10 = v166FlightNorm('9C8888');
R.bad1 = v166FlightNorm('');
R.bad2 = v166FlightNorm(null);
R.bad3 = v166FlightNorm('GATE12');
R.bad4 = v166FlightNorm('7312');
R.bad5 = v166FlightNorm('KE');
R.bad6 = v166FlightNorm('ABCDEFGHIJ');
/* ---- 주소 ---- */
R.g = v166FlightGoogleUrl('ke 651');
R.a = v166FlightAwareUrl('KE-651');
R.a2 = v166FlightAwareUrl('LJ003');
R.a3 = v166FlightAwareUrl('KAL651');
R.a4 = v166FlightAwareUrl('ZZ999');
R.gbad = v166FlightGoogleUrl('GATE12');
R.abad = v166FlightAwareUrl('');
/* ---- 칸·버튼 ---- */
__els['airportFlightInput'].value = 'ke 651';
R.set = v166FlightSet(__els['airportFlightInput'].value, false);
R.filled = __els['airportFlightInput'].value;
R.shown = __els['airportFlightGoogleBtn'].hidden === false && __els['airportFlightAwareBtn'].hidden === false;
R.labels = __els['airportFlightGoogleBtn'].textContent + '|' + __els['airportFlightAwareBtn'].textContent;
R.note = __els['airportFlightNote'].textContent;
R.clear = v166FlightSet('', false);
R.hidden_again = __els['airportFlightGoogleBtn'].hidden === true && __els['airportFlightAwareBtn'].hidden === true;
R.note_clear = __els['airportFlightNote'].textContent;
R.typed_hint = (v166FlightSet('GATE12', true), __els['airportFlightNote'].textContent);
/* ---- 조회 — v168: 외부 구글 웹으로 나가지 않고 앱 안 카드(fetch) ---- */
__els['airportFlightInput'].value = 'LJ003';
var opBeforeGo = __opened.length;
R.go = v166FlightGo() === true && __opened.length === opBeforeGo;
R.go_fallback = __els['airportFlightGoogleBtn'].hidden === false && __els['airportFlightAwareBtn'].hidden === false;
R.go_note = __els['airportFlightNote'].textContent;
/* ---- FlightAware — v168: ICAO 매핑 + ko.flightaware.com ---- */
R.aware = v166FlightAwareGo() === true
  && __opened[__opened.length - 1] === 'https://ko.flightaware.com/live/flight/JNA003';
/* ---- v168 카드 그리기 ---- */
R.card_ok = v168FlightRender({ ok:true, iata:'KE651', icao:'KAL651',
  flightAwareUrl:'https://ko.flightaware.com/live/flight/KAL651',
  origin:{ iata:'ICN', friendlyName:'Incheon Intl', terminal:'2', gate:'252', tz:'Asia/Seoul' },
  destination:{ iata:'BKK', friendlyName:'Suvarnabhumi', terminal:'1', gate:'D4', tz:'Asia/Bangkok' },
  gateDepartureTimes:{ scheduled:'2026-12-16T09:00:00+09:00', estimated:'2026-12-16T09:30:00+09:00' },
  gateArrivalTimes:{ scheduled:'2026-12-16T13:10:00+07:00', estimated:'2026-12-16T13:20:00+07:00' },
  cancelled:false, diverted:false, ete:19800 }, 'KE651');
R.card_shown = __els['airportFlightCard'].hidden === false;
R.card_route = __els['afcOrigCode'].textContent + '>' + __els['afcDestCode'].textContent;
R.card_badge = __els['afcBadge'].textContent + '|' + __els['afcBadge'].className;
R.card_tg = __els['afcDepTg'].textContent + '|' + __els['afcDestTg'].textContent;
R.card_ete = __els['afcEte'].textContent;
R.card_fa = v168FlightAwareUrl === 'https://ko.flightaware.com/live/flight/KAL651';
R.cancel_ok = (v168FlightRender({ ok:true, iata:'KE652', origin:{iata:'ICN'}, destination:{iata:'BKK'},
  gateDepartureTimes:{ scheduled:'2026-12-16T09:00:00+09:00' }, gateArrivalTimes:{ scheduled:'2026-12-16T13:00:00+07:00' },
  cancelled:true, diverted:false }, 'KE652'), __els['afcBadge'].textContent === '결함' || __els['afcBadge'].textContent === '결항');
/* ---- 칸이 비었을 때 조회 → 열지 않고 안내 ---- */
__els['airportFlightInput'].value = '';
var before = __opened.length, tbefore = __toasts.length;
R.go_bad = v166FlightGo() === false && __opened.length === before && __toasts.length === tbefore + 1
           && __els['airportFlightInput'].focused === true;
/* ---- 티켓 판독 결과가 칸을 채운다 ---- */
R.paint = v166FlightPaint({ flight: 'tw 101', code: 'ICN' }) === 'TW101'
          && __els['airportFlightInput'].value === 'TW101'
          && __els['airportFlightGoogleBtn'].hidden === false;
R.paint_none = v166FlightPaint({ code: 'ICN' }) === ''
               && __els['airportFlightInput'].value === 'TW101'
               && __els['airportFlightGoogleBtn'].hidden === false;
/* ---- 버튼 클릭 배선 ---- */
var b2 = __opened.length;
__els['airportFlightInput'].value = 'KE651';
__els['airportFlightGoBtn'].fire('click');
R.click_go = __opened.length === b2 && __els['airportFlightNote'].textContent.indexOf('KE651') >= 0;
__els['airportFlightAwareBtn'].fire('click');
R.click_aware = __opened[__opened.length - 1] === 'https://ko.flightaware.com/live/flight/KAL651';
__els['airportFlightGoogleBtn'].fire('click');
R.click_google = __opened[__opened.length - 1] === 'https://www.google.com/search?q=KE651+flight+status';
/* ---- 위젯 ✈️ 공항 · 비행기 → 이 창 ---- */
var opened_hub = 0;
window.jbTravelHub = { apOpenModal: function(cc){ opened_hub++; this.last = cc; } };
R.hub = v166WidgetOpenAirport(0) === 'airport' && opened_hub === 1 && window.jbTravelHub.last === '';
/* 허브가 아직 없고 창도 없으면 기다렸다 다시 (250ms) */
window.jbTravelHub = undefined;
delete __els['airportModal'];
var t0 = __timers.length;
R.wait = v166WidgetOpenAirport(0) === 'wait' && __timers.length === t0 + 1 && __timers[0].ms === 250;
R.wait_max = v166WidgetOpenAirport(24) === '';
/* 창 요소만 있으면 바로 연다 (허브 없이) */
__els['airportModal'] = __mk('airportModal');
__els['airportModal'].hidden = true;
R.fallback = v166WidgetOpenAirport(0) === 'airport' && __els['airportModal'].hidden === false;
/* 앱이 부른 이름 그대로 */
R.bridge = typeof window.jbWidgetOpenAirport === 'function' && window.jbWidgetOpenAirport() === 'airport';
JSON.stringify(R);
'''
r = json.loads(quickjs.Context().eval(PRE + V166 + TEST))
check('norm_basic', r.get('n1') == 'KE651' and r.get('n8') == 'OZ204', 'KE651 · OZ204')
check('norm_spaces', r.get('n2') == 'KE651' and r.get('n5') == 'LJ003', "'ke 651' · ' LJ003 '")
check('norm_hyphen', r.get('n3') == 'KE651' and r.get('n4') == 'KE651', "'KE-651' · 'KE651/12A' (좌석은 버린다)")
check('norm_lower', r.get('n6') == 'TW101', "'tw101' → TW101")
check('norm_digit_airline', r.get('n7') == '7C101' and r.get('n10') == '9C8888',
      '7C101 · 9C8888 (제주항공·춘추)')
check('norm_icao', r.get('n9') == 'KAL651', 'KAL651 (3글자 코드)')
check('norm_bad', all(r.get(k) == '' for k in ['bad1', 'bad2', 'bad3', 'bad4', 'bad5', 'bad6']),
      '빈 칸 · GATE12 · 7312 · KE · 너무 긴 것 거절')
check('url_google', r.get('g') == 'https://www.google.com/search?q=KE651+flight+status', r.get('g'))
check('url_aware', r.get('a') == 'https://ko.flightaware.com/live/flight/KAL651', r.get('a'))
check('url_aware_map2', r.get('a2') == 'https://ko.flightaware.com/live/flight/JNA003'
      and r.get('a3') == 'https://ko.flightaware.com/live/flight/KAL651', 'LJ003 → JNA003 · KAL651 유지')
check('url_aware_unmapped', r.get('a4') == 'https://ko.flightaware.com/live/flight/ZZ999',
      '매핑에 없으면 입력 그대로')
check('url_bad_empty', r.get('gbad') == '' and r.get('abad') == '', '편명이 없으면 주소도 없다')
check('set_fill', r.get('set') == 'KE651' and r.get('filled') == 'KE651', '정련한 편명을 칸에 채운다')
check('set_show', r.get('shown') is True, '두 바로가기가 나타난다')
check('set_labels', '실시간 지연' in (r.get('labels') or '') and 'FlightAware' in (r.get('labels') or ''),
      '버튼 글자')
check('set_note', 'KE651' in (r.get('note') or ''), '안내에 편명')
check('set_clear', r.get('clear') == '' and r.get('hidden_again') is True, '비우면 다시 숨긴다')
check('set_typed_hint', '직접 넣어' in (r.get('typed_hint') or ''), '못 읽은 편명은 직접 넣어 달라')
check('go_card', r.get('go') is True and r.get('go_fallback') is True, '조회 → 앱 안 카드(실패 시 링크 폴백 표시)')
check('go_aware', r.get('aware') is True, 'FlightAware ICAO 직링크')
check('card_ok', r.get('card_ok') is True and r.get('card_shown') is True, '항공편 카드 표시')
check('card_route', r.get('card_route') == 'ICN>BKK', r.get('card_route'))
check('card_badge', '지연' in (r.get('card_badge') or '') and 'delay' in (r.get('card_badge') or ''),
      r.get('card_badge'))
check('card_tg', r.get('card_tg') == 'T2 · 252|T1 · D4', r.get('card_tg'))
check('card_ete', '5h' in (r.get('card_ete') or '') or '5시간' in (r.get('card_ete') or ''),
      r.get('card_ete'))
check('card_fa', r.get('card_fa') is True, '카드의 FlightAware 직링크')
check('card_cancel', r.get('cancel_ok') is True, '결항 배지')
check('go_bad', r.get('go_bad') is True, '빈 칸이면 열지 않고 안내 + 칸으로 초점')
check('paint_fill', r.get('paint') is True, '티켓의 TW 101 → 칸·버튼')
check('paint_none', r.get('paint_none') is True, '편명이 없으면 칸·버튼을 건드리지 않는다')
check('click_go', r.get('click_go') is True, '조회 버튼 클릭 → 앱 안 카드(외부 이동 없음)')
check('click_aware', r.get('click_aware') is True, 'FlightAware 버튼 클릭 (ICAO 직링크)')
check('click_google', r.get('click_google') is True, 'Google 버튼 클릭')
check('widget_hub', r.get('hub') is True, '위젯 → 여행 허브의 공항 창(빈 코드 = 전체)')
check('widget_wait', r.get('wait') is True and r.get('wait_max') is True, '부팅 전이면 250ms 뒤 다시 · 6초 뒤 포기')
check('widget_fallback', r.get('fallback') is True, '허브가 없어도 창은 바로 연다')
check('widget_bridge', r.get('bridge') is True, 'window.jbWidgetOpenAirport()')

# =====================================================================
# ⑤ 7개 국어 — 새 문구 전부
# =====================================================================
print('\n[⑤ 7개 국어]')
missing = []
values = {}
for key in NEW_KEYS:
    m = re.search(r'\n    ' + key + r':\{(.*?)\},?\n', V160D, re.S)
    body = m.group(1) if m else ''
    if not body:
        missing.append(key + '(없음)')
        continue
    values[key] = {}
    for L in LANGS:
        mm = re.search(r'(?:^|, )%s:(.*?)(?=, (?:%s):|$)' % (L, '|'.join(LANGS)), body)
        if not mm or not mm.group(1).strip():
            missing.append('%s.%s' % (key, L))
        else:
            values[key][L] = mm.group(1).strip().strip("'")
check('i18n_keys', not missing, '모자란 칸: %s' % (missing[:4] if missing else '없음 (%d개 문구)' % len(NEW_KEYS)))
HANGUL = re.compile(r'[가-힣]')
leak = []
for key, per in values.items():
    for L in LANGS[1:]:
        if HANGUL.search(per.get(L, '')):
            leak.append('%s.%s=%s' % (key, L, per[L][:12]))
check('i18n_no_hangul', not leak, '다른 언어에 한글: %s' % (leak[:3] if leak else '없음'))
check('i18n_distinct', all(len(set(per.values())) >= 4 for per in values.values()),
      '언어끼리 서로 다른 글자')
check('i18n_ko', values.get('apFxTitle', {}).get('ko') == '🔍 내 비행기 지연 · 게이트 실시간 확인'
      and values.get('apFxAware', {}).get('ko') == '✈️ FlightAware 상세 운항 보기'
      and values.get('apFxGo', {}).get('ko') == '조회', '한국어 값이 마크업과 같다')
check('i18n_ph', 'KE651' in values.get('apFxPh', {}).get('ko', ''), '예: KE651')
check('i18n_applier', all(("txt('%s'" % i) in APPLY for i in
                          ['airportFlightHead', 'airportFlightGoBtn', 'airportFlightGoogleBtn',
                           'airportFlightAwareBtn', 'airportFlightNote']), 'applier 가 새 요소를 칠한다')
check('i18n_ph_applier', "ph('airportFlightInput', 'apFxPh')" in APPLY, 'placeholder 도 사전')
check('i18n_title', re.search(r"apTitle:\{ko:'🛫 공항 혼잡도 · 내 비행기'", V160D) is not None,
      'apTitle 에 내 비행기')

# =====================================================================
# ⑥ 홈 화면 위젯 — XML · Kotlin
# =====================================================================
print('\n[⑥ 홈 화면 위젯]')
check('xml_button', 'id="@+id/widgetAirportBtn"' in WIDGET_XML, 'widgetAirportBtn')
check('xml_text', 'android:text="@string/widget_quick_airport"' in WIDGET_XML, '글자는 strings.xml')
check('xml_bg', '@drawable/widget_airport_bg' in WIDGET_XML, '남색 둥근 바탕')
check('xml_after_mic', WIDGET_XML.find('widgetRightBtn') < WIDGET_XML.find('widgetAirportBtn'),
      '두 마이크 버튼 아래')
check('xml_small', re.search(r'id="@\+id/widgetAirportBtn"[\s\S]{0,400}?minHeight="38dp"', WIDGET_XML) is not None,
      '작은 줄 38dp')
check('xml_mic_kept', 'id="@+id/widgetLeftBtn"' in WIDGET_XML and 'id="@+id/widgetRightBtn"' in WIDGET_XML,
      '수동 모드 두 마이크 버튼 그대로')
check('res_drawable', os.path.exists(os.path.join(ANDROID, 'app/src/main/res/drawable/widget_airport_bg.xml')),
      'widget_airport_bg.xml')
check('res_string', 'widget_quick_airport' in STRINGS and '✈️ 공항 · 비행기' in STRINGS, '✈️ 공항 · 비행기')
check('info_layout', 'android:initialLayout="@layout/widget_quick_translate"' in WIDGET_INFO, '초기 레이아웃')
check('mf_receiver', 'android:name=".QuickTranslateWidget"' in MANIFEST, 'Manifest receiver')

check('kt_extra_action', 'const val EXTRA_WIDGET_ACTION = "widget_action"' in WIDGET_KT,
      'EXTRA_WIDGET_ACTION')
check('kt_airport_const', 'const val WIDGET_ACTION_AIRPORT = "airport"' in WIDGET_KT, '"airport"')
check('kt_action_name', 'ACTION_OPEN_AIRPORT' in WIDGET_KT, '액션 이름')
check('kt_airport_intent', 'private fun airportIntent(context: Context): PendingIntent' in WIDGET_KT,
      'airportIntent')
check('kt_puts_action', 'putExtra(EXTRA_WIDGET_ACTION, WIDGET_ACTION_AIRPORT)' in WIDGET_KT, 'extra 로 넘긴다')
check('kt_req', 'REQ_AIRPORT = 12' in WIDGET_KT, 'PendingIntent 번호 따로')
check('kt_flags', 'Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP' in WIDGET_KT
      and 'FLAG_IMMUTABLE' in WIDGET_KT, 'singleTop · IMMUTABLE')
check('kt_click', 'views.setOnClickPendingIntent(\n                R.id.widgetAirportBtn, airportIntent(context)' in WIDGET_KT,
      '위젯 클릭 → 공항')
check('kt_label', 'setTextViewText(\n                R.id.widgetAirportBtn, context.getString(R.string.widget_quick_airport)' in WIDGET_KT,
      '버튼 글자')
check('kt_mic_kept', 'micIntent(context, "left", REQ_LEFT)' in WIDGET_KT
      and 'micIntent(context, "right", REQ_RIGHT)' in WIDGET_KT, '두 마이크 버튼 그대로')

# =====================================================================
# ⑦ MainActivity — 위젯 intent → 페이지 함수
# =====================================================================
print('\n[⑦ MainActivity 연결]')
check('ma_fn', 'private fun widgetAirportFromIntent(intent: Intent?)' in MAIN_KT
      and 'getStringExtra(QuickTranslateWidget.EXTRA_WIDGET_ACTION)' in MAIN_KT, 'EXTRA_WIDGET_ACTION 읽기')
check('ma_value', 'act != QuickTranslateWidget.WIDGET_ACTION_AIRPORT' in MAIN_KT, '"airport" 만 받는다')
check('ma_once', 'intent.removeExtra(QuickTranslateWidget.EXTRA_WIDGET_ACTION)' in MAIN_KT,
      '같은 Intent 로 또 열리지 않게')
check('ma_oncreate', MAIN_KT.index('widgetAirportFromIntent(intent)') < MAIN_KT.index('webView = WebView(this)'),
      'onCreate 에서 화면 그리기 전')
check('ma_onnewintent', 'override fun onNewIntent(intent: Intent?)' in MAIN_KT
      and MAIN_KT.index('widgetMicFromIntent(intent)') < MAIN_KT.index('widgetAirportFromIntent(intent)'),
      'onNewIntent 에서도')
check('ma_pagefinished', 'ui.postDelayed({ deliverWidgetAirport() }, 650)' in MAIN_KT, 'onPageFinished 뒤 전달')
check('ma_js', "window.jbWidgetOpenAirport()" in MAIN_KT, 'window.jbWidgetOpenAirport 호출')
check('ma_retry', 'pendingWidgetAirport = true' in MAIN_KT and 'deliverWidgetAirport() }, 700)' in MAIN_KT,
      '페이지가 늦게 뜨면 한 번 더')
check('ma_mic_kept', 'private fun deliverWidgetMic()' in MAIN_KT and 'window.jbWidgetStartMic(' in MAIN_KT,
      'v165 마이크 경로 그대로')
check('ma_no_mic', 'pendingWidgetMic = ""' in MAIN_KT, '공항 버튼은 마이크를 켜지 않는다 (별도 칸)')

# =====================================================================
# ⑧ 버전 · 파일 · 문법
# =====================================================================
print('\n[⑧ 버전 · 파일]')
check('ver_code', 'versionCode = 184' in GRADLE, 'versionCode 166')
check('ver_name', 'versionName = "1.8.4"' in GRADLE, 'versionName 1.6.6')
check('ver_footer', '<div class="footver">June bee Version 1.8.4</div>' in html, '푸터 1.6.6')
trip_ver = html[html.index('id="aiTripVer"'):html.index('id="aiTripVer"') + 200]
check('ver_trip', 'June bee Version 1.8.4' in trip_ver, '여행 비서 하단 1.6.6')
check('ver_old_gone', 'June bee Version 1.6.6' not in html and 'versionCode = 166' not in GRADLE,
      '예전 165 표기 없음')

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
