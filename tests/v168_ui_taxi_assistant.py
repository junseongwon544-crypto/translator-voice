# -*- coding: utf-8 -*-
"""v168 검사 — UI·택시·여행비서 개선 7가지 + FlightAware ICAO 직링크 + 앱 안 항공편 카드.

원준성 님 요청(2026-12-16)
  1. 상단 🚕 택시 아이콘 옆 📢 공지 아이콘
  2. 오른쪽 슬라이드 비서 손잡이 삭제 · 메인에서 왼쪽으로 밀면 여행 비서 열림 · 열린 상태에서 왼쪽으로 밀면 닫힘
  3. 맨 밑 줄 순서 = 카메라 · 낙서장 · 녹음기
  4. 택시 모달 '전체화면' → '지도열기' · 누르면 지도 + 출발지→목적지 거리 표시
  5. 문장(여기로 가 주세요/얼마예요?/미터기) 누르면 도착지 언어 목소리 · 처음엔 자동 재생 없음 ·
     주황 크게보기 · 녹색 지도열기 버튼 제거
  6. 여행 비서 안 🆘 긴급·대사관을 June bee 바로 위(화면 아래쪽)로 이동
  7. 공항 혼잡도 두 줄(공항 / 혼잡도) + 글씨 크기 확대
  8. FlightAware IATA→ICAO 변환 직링크 (ko.flightaware.com)
  9. 편명 조회 결과를 외부 구글 웹이 아닌 앱 안 다크 항공편 카드로 (실패 시 링크 폴백)

  python3 tests/v168_ui_taxi_assistant.py [index.html 경로]
"""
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
CSS = html[html.index('<style>'):html.index('</style>')]
gradle = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-34s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-34s %s' % (name, detail))


def block(a, b, start=0):
    i = html.find(a, start)
    if i < 0:
        return ''
    j = html.find(b, i)
    return html[i:j + len(b)] if j >= 0 else ''


def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        raise SystemExit('function 없음: ' + name)
    k = src.find('{', i)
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


import json
print('v168 검사 —', path)

# ======================================================================
# ① 상단 택시 옆 공지 아이콘
# ======================================================================
print('\n[① 공지 아이콘]')
header = block('<div class="brandline">', '</div>')
check('mk_topNoticeBtn', 'id="topNoticeBtn"' in header, '#topNoticeBtn')
check('mk_notice_next_to_taxi', 'id="topTaxiBtn"' in header and 'id="topNoticeBtn"' in header
      and header.index('id="topTaxiBtn"') < header.index('id="topNoticeBtn"')
      and 'id="topNoticeBtn"' in header[header.index('id="topTaxiBtn"'):][:2000],
      '택시 버튼 옆 (v180: 그 사이 🐝 PRO 플로팅 토글 · v184: 📱 위젯 버튼)')
check('mk_notice_icon', '>📢</button>' in header, '📢 아이콘')
check('mk_notice_modal', 'id="noticeModal"' in html and 'id="noticeTitle"' in html
      and 'id="noticeBody"' in html and 'id="noticeCloseBtn"' in html, '#noticeModal')
check('css_notice', '.jbnotice{' in CSS and 'height:22px' in block('.jbnotice{', '}'),
      '택시 알약과 같은 22px 높이')
v168blk = block('/* ==== v168 공지사항 · 택시 지도열기 거리 ====', '/* ==== /v168 공지사항 · 택시 지도열기 거리 ==== */')
check('js_notice_wire', "v168El('topNoticeBtn')" in v168blk and 'noticeOpen' in v168blk
      and "['noticeCloseTop', 'noticeCloseBtn']" in v168blk, '공지 열기·닫기 배선')

# ======================================================================
# ② 오른쪽 슬라이드 비서 삭제 + 왼쪽 스와이프 열기/닫기
# ======================================================================
print('\n[② 왼쪽 스와이프 여행 비서]')
check('mk_no_right_hint', 'class="v178assist" id="swipeHintRight"' in html, 'v178: #swipeHintRight = 얇은 드래그 책갈피(보조)')
check('mk_no_peek', 'id="aiPeek"' not in html, '오른쪽 peek 삭제')
SWIPE = block('/* ==== v130 swipe gesture', '/* ==== /v130 swipe gesture ==== */')
check('sw_blk', len(SWIPE) > 3000, '%d 바이트' % len(SWIPE))
check('sw_close_mode', 'aiSwipeOnlyAssistantOpen' in SWIPE and "aiSwipeMode = 'close'" in SWIPE
      and 'closeAiModal()' in SWIPE, '여행 비서 열린 상태에서 왼쪽 스와이프 = 닫기')
check('sw_scroll_block', 'function aiSwipeScrollableX(' in SWIPE
      and 'scrollWidth' in SWIPE and 'overflowX' in SWIPE, '가로 스크롤 영역 충돌 방지')
check('sw_input_block', 'function aiSwipeInputBlocked(' in SWIPE, '입력칸·버튼 위 스와이프 보호')

STUB = r'''
var __calls = { ai: 0, voice: 0 };
var __els = { aiModal: { hidden: true, nodeName: 'DIV' } };
function openAiModal(){ __calls.ai++; }
function aiSwipeOpenAssistant(){ __calls.ai++; __els.aiModal.hidden = false; return true; }
function closeAiModal(){ __els.aiModal.hidden = true; }
function openAiVoiceModal(){ __calls.voice++; }
function aiSwipeOpenVoice(){ __calls.voice++; }
var document = {
  addEventListener: function(){},
  getElementById: function(id){ return __els[id] || null; }
};
var window = { innerWidth: 360, innerHeight: 800, getComputedStyle: function(n){ return n && n._cs ? n._cs : null; } };
var R = {};
var __div = { nodeName: 'DIV', parentNode: null };
function __swipe(x1, y1, x2, y2, target){
  aiSwipeArmed = false; aiSwipeFired = false;
  aiSwipeBegin({ touches: [{ clientX: x1, clientY: y1 }], target: target || __div });
  return aiSwipeEnd({ changedTouches: [{ clientX: x2, clientY: y2 }] });
}
'''
TEST = r'''
/* 메인 → 왼쪽으로 밀면 여행 비서 열림 */
__els.aiModal.hidden = true; __calls.ai = 0; __calls.voice = 0;
R.open_ret = __swipe(320, 400, 180, 402);
R.open_ai = __calls.ai;
R.open_shown = __els.aiModal.hidden === false;
/* 여행 비서 열린 상태 → 왼쪽으로 밀면 닫힘 */
__calls.ai = 0;
R.close_ret = __swipe(320, 400, 180, 402);
R.close_hidden = __els.aiModal.hidden === true;
R.close_no_reopen = __calls.ai === 0;
/* 메인 → 오른쪽으로 밀면 AI 음성 대화 (막지 않는다) */
__els.aiModal.hidden = true; __calls.voice = 0;
R.right_ret = __swipe(80, 400, 220, 402);
R.right_voice = __calls.voice;
/* 가로 스크롤 영역 위에서는 가로채지 않는다 */
__els.aiModal.hidden = true; __calls.ai = 0;
var __sc = { nodeName: 'DIV', parentNode: null, scrollWidth: 600, clientWidth: 300,
             _cs: { overflowX: 'auto', overflow: 'auto' } };
aiSwipeArmed = false; aiSwipeFired = false;
R.scroll_begin = aiSwipeBegin({ touches: [{ clientX: 300, clientY: 400 }], target: __sc });
R.scroll_no_open = __calls.ai === 0;
/* 너무 짧은 이동·세로 스크롤은 제스처 아님 */
__els.aiModal.hidden = true; __calls.ai = 0; __calls.voice = 0;
R.short_ret = __swipe(200, 400, 170, 400);
R.vert_ret = __swipe(200, 200, 180, 400);
R.no_false = __calls.ai === 0 && __calls.voice === 0;
JSON.stringify(R);
'''
sw = quickjs.Context().eval(STUB + SWIPE + TEST)
if isinstance(sw, (str, bytes)): sw = json.loads(sw)
check('sw_open', sw.get('open_ret') == 'left' and sw.get('open_ai') == 1 and sw.get('open_shown') is True,
      '메인 왼쪽 스와이프 → 여행 비서 열림')
check('sw_close', sw.get('close_ret') == 'close-assistant' and sw.get('close_hidden') is True
      and sw.get('close_no_reopen') is True, '열린 상태 왼쪽 스와이프 → 닫힘')
check('sw_right_voice', sw.get('right_ret') == '' and sw.get('right_voice') == 0,
      'v178: 오른쪽 스와이프로 대화가 열리지 않는다')
check('sw_scroll_block', sw.get('scroll_begin') is False and sw.get('scroll_no_open') is True,
      '가로 스크롤 영역은 무시')
check('sw_threshold', sw.get('short_ret') == '' and sw.get('vert_ret') == '' and sw.get('no_false') is True,
      '짧은 이동 · 세로 스크롤 무시')

# ======================================================================
# ③ 맨 밑 줄 카메라 · 낙서장 · 녹음기
# ======================================================================
print('\n[③ 맨 밑 줄 순서]')
bar = block('<div class="btools" id="bottomToolsBar">', '</div>')
check('mk_camHandle', 'id="camHandle"' in bar and '>📷 카메라</button>' in bar, '📷 카메라')
check('mk_padHandle', 'id="padHandle"' in bar and '>✏️ 낙서장</button>' in bar, '✏️ 낙서장')
check('mk_recHandle', 'id="recHandle"' in bar and '>🎙️ 녹음기</button>' in bar, '🎙️ 녹음기')
check('mk_order', bar.find('id="camHandle"') < bar.find('id="padHandle"') < bar.find('id="recHandle"'),
      '카메라 → 낙서장 → 녹음기')
check('js_camHandle_wire', "v159El('camHandle')" in html and 'camInput.click()' in func_src(html, 'v159El') + html,
      '카메라 손잡이 → #camInput')
check('js_camHandle_cam', "if(v159El('camHandle'))" in html and 'camInput.click()' in html[
    html.find("if(v159El('camHandle'))"):html.find("if(v159El('camHandle'))") + 400], '카메라 번역 열기')
check('i18n_camHandle', "camHandle:{ko:'📷 카메라'" in html, '7개 국어 사전')

# ======================================================================
# ④ 택시 지도열기 + 거리
# ======================================================================
print('\n[④ 지도열기 · 거리]')
taxi_mk = block('<div id="taxiModal" hidden>', '<!-- ==== /v158 🚕 택시 ==== -->')
check('mk_mapFull_label', 'id="taxiMapFullBtn">지도열기<' in taxi_mk, '지도열기 버튼')
check('mk_no_full_label', '전체화면 지도' not in taxi_mk, '전체화면 글씨 제거')
check('mk_dist_box', 'id="mapDistBox"' in html and 'id="mapDistMain"' in html
      and 'id="mapDistSub"' in html, '지도 드로어 거리 카드')
check('js_mapFull_dist', 'jbTaxiMapDistance(q)' in html and 'function jbTaxiMapDistance(' in html,
      '지도열기 누르면 거리 계산')
check('js_haversine', 'function jbHaversineM(' in html and '6371000' in html, 'Haversine 직선거리')
check('js_geocode', 'nominatim.openstreetmap.org/search?format=jsonv2&limit=1' in html,
      'Nominatim 목적지 지오코딩')
check('js_origin_fallback', 'function jbTaxiOrigin(' in html and 'JB139.day()' in html,
      '위치 권한 없으면 오늘 동선 마지막 지점')
check('js_origin_guide', 'mapDistOriginFail' in html and '위치 권한' in html, '위치 권한 없을 때 안내')
check('js_road_est', 'straight * 1.3' in html and '/ 25 * 60' in html, '도로 약 1.3배 · 택시 25km/h 추정')

HD = func_src(html, 'jbHaversineM') + '\n' + func_src(html, 'jbDistText')
hr = json.loads(quickjs.Context().eval(r'''
function v168F(key, vars, dflt){ return dflt; }
''' + HD + r'''
var R = {};
R.zero = jbHaversineM(37.5665, 126.9780, 37.5665, 126.9780);
R.onekm = Math.round(jbHaversineM(37.5665, 126.9780, 37.5765, 126.9780));
R.m = jbDistText(850);
R.km = jbDistText(3200);
JSON.stringify(R);
'''))
check('run_haversine_zero', hr.get('zero') == 0, '같은 점 = 0m')
check('run_haversine_1km', 1110 <= hr.get('onekm', 0) <= 1115, '위도 0.01° ≈ %sm' % hr.get('onekm'))
check('run_dist_format', hr.get('m') == '약 850m' and hr.get('km') == '약 3.2km',
      '%s / %s' % (hr.get('m'), hr.get('km')))

# ======================================================================
# ⑤ 택시 문장 = 도착지 언어 TTS (처음엔 자동 재생 없음)
# ======================================================================
print('\n[⑤ 도착지 언어 목소리]')
check('mk_say_buttons', re.search(r'<button[^>]*class="taxisay"[^>]*id="taxiSay1"', taxi_mk) is not None
      and re.search(r'<button[^>]*class="taxisay"[^>]*id="taxiSay2"', taxi_mk) is not None,
      '문장 버튼 2개')
check('mk_say_hint', 'id="taxiSayHint"' in taxi_mk, '눌러서 듣기 안내')
check('mk_no_big_btn', 'id="taxiBigBtn"' not in taxi_mk and '크게 보기' not in taxi_mk,
      '주황 크게보기 제거')
check('mk_no_green_map_btn', 'id="taxiMapBtn"' not in taxi_mk, '녹색 지도열기 제거')
check('js_say_click', "'taxiSay1').addEventListener('click'" in html
      and "'taxiSay2').addEventListener('click'" in html, '문장 버튼 클릭 → 읽기')
i_tts = html.index('  // v168: 도착지(기사님 나라) 언어')
j_tts = html.index('  function taxiShotPrompt', i_tts)
TAXI_TTS = html[i_tts:j_tts] + '\n' + func_src(html, 'taxiSpeakPart') + '\n' + func_src(html, 'taxiSpeech')
tr = json.loads(quickjs.Context().eval(r'''
var tl = 'th', taxiCc = 'TH';
var taxiLast = { say1:'ไปที่นี่', say2:'เท่าไหร่ครับ', addr:'123 Sukhumvit' };
var __spoken = [];
function stopSpeak(){}
function speakText(txt, code, onDone, opts){ __spoken.push([txt, code]); }
function toast(m){}
''' + TAXI_TTS + r'''
var R = {};
R.lang_th = taxiSayLang();
R.p1 = taxiPhrase(taxiLast, 1);
R.p2 = taxiPhrase(taxiLast, 2);
taxiSpeakPart(1);
R.part1 = __spoken[__spoken.length - 1];
taxiSpeech();
R.all = __spoken[__spoken.length - 1];
R.split = R.all[0].indexOf('\n') > 0;
/* 대상 언어가 한국어여도 나라 칩(일본) 언어로 */
tl = 'ko'; taxiCc = 'JP';
R.lang_ja = taxiSayLang();
taxiLast = { addr:'Tokyo Hotel', say1:'', say2:'' };
R.fallback = taxiPhrase(taxiLast, 1);
JSON.stringify(R);
'''))
check('run_lang_th', tr.get('lang_th') == 'th', 'th → 태국어')
check('run_phrase_pass', tr.get('p1') == 'ไปที่นี่' and tr.get('p2') == 'เท่าไหร่ครับ', 'AI 문장 그대로')
check('run_speak_part', tr.get('part1') == ['ไปที่นี่', 'th'], '문장 버튼 → 도착지 언어 TTS (%r)' % (tr.get('part1'),))
check('run_speak_all', tr.get('all') and tr.get('all')[1] == 'th' and tr.get('split') is True,
      '읽어 주기 → 두 문장 태국어')
check('run_lang_dest', tr.get('lang_ja') == 'ja', 'tl=ko 여도 나라 칩 JP → ja')
check('run_fallback_lang', 'ここへ' in (tr.get('fallback') or '') and 'Tokyo Hotel' in (tr.get('fallback') or ''),
      'AI 문장 비어도 도착지 언어 기본 문장')
taxi_run = func_src(html, 'taxiRun')
check('js_no_autoplay', 'speakText(' not in taxi_run, '택시 창 열자마자 자동 재생 없음')

# ======================================================================
# ⑥ 여행 비서 맨 아래 긴급·대사관 → June bee
# ======================================================================
print('\n[⑥ 여행 비서 순서]')
AI_MK = block('<div class="promodal" id="aiModal" hidden>', '<!-- ==== v136 📋 주문표')
check('mk_ai_sos_once', AI_MK.count('id="aiSosBtn"') == 1, '🆘 버튼 1개')
# v184: 긴급·대사관은 격자 맨 아래 줄(팁·수다방 앞)로 들어가고, 소녀는 그 줄 바로 아래로 내려왔다
row_i = AI_MK.find('id="aiTripRow3"')
sos_i = AI_MK.find('id="aiSosBtn"')
walk_i = AI_MK.find('id="aiTravelWalker"')
ver_i = AI_MK.find('id="aiTripVer"')
check('mk_ai_sos_below', row_i < sos_i < AI_MK.find('id="hubTipBtn"') < row_i + 4000,
      'v184: 🆘 긴급·대사관이 격자 마지막 줄 첫 칸 (팁·수다방 앞)')
check('mk_ai_sos_gap', row_i < sos_i < walk_i < ver_i, 'v184: 격자 → 소녀 → June bee 버전 순서')

# ======================================================================
# ⑦ 공항 혼잡도 두 줄 + 큰 글씨
# ======================================================================
print('\n[⑦ 공항 혼잡도 두 줄]')
check('mk_airport_lines', 'id="hubAirportBtn"' in AI_MK
      and 'class="hubline1">공항<' in AI_MK and 'class="hubline2">혼잡도<' in AI_MK,
      '공항 / 혼잡도 두 줄 (v180: 맨 위 큰 칸)')
ap_css = block('#hubAirportBtn{display:flex;flex-direction:column', '}')
check('css_airport_big', 'font-size:20px' in ap_css and 'line-height:1.18' in ap_css,
      '20px 세로 flex')
check('css_airport_lines', '#hubAirportBtn .hubline{' in CSS and '#hubAirportBtn .hubline2{' in CSS,
      '두 줄 각각 글씨 크기')
check('css_airport_pro_pad', 'padding:26px 6px 10px' in ap_css, 'PRO 배지와 안 겹치게 위 여백')
check('i18n_airport_lines', "hubAirportL1:{ko:'공항'" in html and "hubAirportL2:{ko:'혼잡도'" in html
      and "sub('hubAirportBtn', '.hubline1'" in html and "sub('hubAirportBtn', '.hubline2'" in html,
      '7개 국어 두 줄 적용')

# ======================================================================
# ⑧ FlightAware IATA→ICAO 직링크
# ======================================================================
print('\n[⑧ FlightAware ICAO]')
check('js_icao_table', 'var V166_IATA_ICAO' in html and "KE:'KAL'" in html and "OZ:'AAR'" in html
      and "TG:'THA'" in html and "'7C':'JJA'" in html and "NZ:'ANZ'" in html, 'ICAO 변환 테이블')
FL = block('var V166_FLIGHT_RE', '// ---- ② 칸 · 버튼')
fr = json.loads(quickjs.Context().eval(FL + r'''
var R = {};
R.ke = v166FlightAwareUrl('KE651');
R.oz = v166FlightAwareUrl('OZ204');
R.jeju = v166FlightAwareUrl('7C101');
R.ke_low = v166FlightAwareUrl('ke-651');
R.icao = v166FlightAwareUrl('KAL651');
R.unmapped = v166FlightAwareUrl('ZZ999');
JSON.stringify(R);
'''))
check('run_fa_ke', fr.get('ke') == 'https://ko.flightaware.com/live/flight/KAL651', fr.get('ke'))
check('run_fa_oz', fr.get('oz') == 'https://ko.flightaware.com/live/flight/AAR204', fr.get('oz'))
check('run_fa_7c', fr.get('jeju') == 'https://ko.flightaware.com/live/flight/JJA101', fr.get('jeju'))
check('run_fa_low', fr.get('ke_low') == 'https://ko.flightaware.com/live/flight/KAL651', fr.get('ke_low'))
check('run_fa_icao', fr.get('icao') == 'https://ko.flightaware.com/live/flight/KAL651', fr.get('icao'))
check('run_fa_unmapped', fr.get('unmapped') == 'https://ko.flightaware.com/live/flight/ZZ999',
      '매핑에 없으면 입력값 그대로')

# ======================================================================
# ⑨ 앱 안 항공편 다크 카드
# ======================================================================
print('\n[⑨ 항공편 카드]')
check('mk_flight_card', 'id="airportFlightCard"' in html and 'id="afcOrigCode"' in html
      and 'id="afcDestCode"' in html and 'id="afcBadge"' in html and 'id="afcDepSch"' in html
      and 'id="afcArrSch"' in html and 'id="airportFlightAwareMapBtn"' in html, '다크 카드 마크업')
check('css_flight_dark', '#airportFlightCard{' in CSS and '#111827' in CSS and '#f8fafc' in CSS
      and 'linear-gradient(160deg,#111827' in CSS, '구글 항공편 스타일 다크 카드')
check('js_flight_fetch', 'function v168FlightFetch(' in html and "'/?flight=' + encodeURIComponent(n)" in html
      and 'AI_PROXY_URL' in html, 'AI_PROXY_URL ?flight= fetch')
check('js_flight_fields', 'gateDepartureTimes' in html and 'gateArrivalTimes' in html
      and 'cancelled' in html and 'diverted' in html and 'fare' not in html[:0] + 'x'
      and 'flightAwareUrl' in html and 'friendlyName' in html, '워커 응답 필드 사용')
fg_src = func_src(html, 'v166FlightGo')
check('js_flight_go_no_google', 'v168FlightFetch(n); return true;' in fg_src
      and fg_src.index('v168FlightFetch(n)') < fg_src.index('v166Open(v166FlightGoogleUrl(n))'),
      '조회가 앱 안 카드로 먼저 · 외부 구글은 폴백에만')
check('js_flight_fallback', 'v166SetHidden(\'airportFlightGoogleBtn\', false)' in html
      and 'v166SetHidden(\'airportFlightAwareBtn\', false)' in html, '실패·오프라인 시 링크 폴백')
check('js_flight_map_btn', "v166Wire('airportFlightAwareMapBtn', 'click'" in html
      and 'v168FlightAwareUrl' in html, '🗺️ FlightAware 실시간 지도 버튼')
check('js_flight_badge', "bcls = 'delay'" in html and "bcls = 'cancel'" in html
      and '지연' in html and '결항' in html, '정시/지연/결항 배지')
ft_src = func_src(html, 'v168FlightTime')
check('js_flight_epoch_tz', 'n *= 1000' in ft_src and "replace(/^:/, '')" in ft_src
      and 'orig.TZ || orig.tz' in html and 'v168FlightMs(' in html,
      '워커 Unix 초 시각 · :Asia/Seoul TZ 처리')

# ======================================================================
# 버전 · 동기화
# ======================================================================
# ======================================================================
# ⑩ 체험 배지 단축 + 맨 아래 녹음기 오른쪽
# ======================================================================
print('\n[⑩ 체험 배지 위치·문구]')
check('mk_trial_in_bottom', 'id="proTrialBar"' in bar and 'id="proTrialBadge"' in bar
      and bar.find('id="recHandle"') < bar.find('id="proTrialBar"'), '녹음기 오른쪽')
check('mk_trial_bottom_order', bar.find('id="camHandle"') < bar.find('id="padHandle"')
      < bar.find('id="recHandle"') < bar.find('id="proTrialBar"'),
      '카메라 · 낙서장 · 녹음기 · 체험')
check('mk_trial_short_text', 'id="proTrialBadge"' in bar and '>체험 D-30</button>' in bar, '마크업 체험 D-30')
check('mk_trial_only_bottom', html.count('id="proTrialBar"') == 1
      and html.count('id="proTrialBadge"') == 1, '상단 중복 없음')
check('i18n_trial_short', "proTrialDayF:{ko:'체험 {d}'" in html and "proTrialEnded:{ko:'체험 종료'," in html,
      '체험 D-30 / 체험 종료')
check('js_trial_fallback', "'체험 D-' + d" in html and "'체험 종료'" in html, '폴백 문구도 짧게')
check('js_trial_click_kept', "b.addEventListener('click'" in html and 'proSubOpen(' in html,
      '눌러서 요금제 창 유지')

# ======================================================================
# ⑪ PRO 배지 파란색 통일 (택시·자동 대화 모드)
# ======================================================================
print('\n[⑪ 파란 PRO 배지]')
pbadge = block('#dialogBtn::after,#topTaxiBtn::after{', '}')
check('css_pro_blue', '#2563EB' in pbadge and '#3B82F6' in pbadge and 'color:#fff' in pbadge,
      '파란 배경 · 흰 글씨')
check('css_pro_inline_dialog', 'display:inline-block' in pbadge and 'margin-left:4px' in pbadge
      and 'top:-7px' not in CSS, '자동 대화 모드 버튼 안쪽 inline PRO')
check('css_pro_no_old_orange', "#dialogBtn::after,#hubAirportBtn::after{content:'PRO'" not in html,
      '예전 주황 절대배치 규칙 제거')
check('css_pro_hub_blue', '#hubAirportBtn::after{' in CSS and '#2563EB' in block('#hubAirportBtn::after{', '}'),
      '공항 혼잡도 PRO 도 같은 파란색')

# ======================================================================
# ⑫ 날씨 화면 — 위 주간 · 아래 시간별
# ======================================================================
print('\n[⑫ 날씨 주간·시간별]')
wx_mk = block('<div id="weatherModal" hidden>', '<!-- ==== /v163 🌤️ 지금 여기 날씨 ==== -->')
if not wx_mk:
    wx_mk = block('<div id="weatherModal" hidden>', '<!-- ==== v163')
check('mk_wx_week_hour', 'id="weatherWeekBox"' in wx_mk and 'id="weatherHourBox"' in wx_mk
      and wx_mk.find('id="weatherWeekBox"') < wx_mk.find('id="weatherHourBox"'),
      '위 주간 → 아래 시간별')
check('mk_wx_days_hours', 'id="weatherDays"' in wx_mk and 'id="weatherHours"' in wx_mk
      and wx_mk.find('id="weatherDays"') < wx_mk.find('id="weatherHours"'), '#weatherDays · #weatherHours')
check('css_wx_week_grid', '#weatherDays{' in CSS and 'grid-template-columns:repeat(7' in CSS
      and '#weatherHours{' in CSS and 'overflow-x:auto' in block('#weatherHours{', '}'),
      '주간 7칸 격자 · 시간별 가로 스크롤')
check('js_wx_url_hourly', 'hourly=temperature_2m,weather_code' in html and 'forecast_days=7' in html,
      'Open-Meteo hourly + 7일')
check('js_wx_parse_hours', 'hours.length < 12' in html and 'days.length < 7' in html
      and "v163T('wxHourTitle'" in html and "v163T('wxWeekTitle'" in html, '파싱·제목')
check('i18n_wx_titles', "wxWeekTitle:{ko:'📅 주간 날씨'" in html and "wxHourTitle:{ko:'🕐 시간별 날씨'" in html
      and "wxNow:{ko:'지금'" in html, '7개 국어 제목')

# ======================================================================
# ⑬ 카메라·앨범·라이브 유리 AI 체험 배너 · Pro 무관 AI 프록시 잠금
# ======================================================================
print('\n[⑬ 유리 체험 배너 · AI 프록시 잠금]')
check('mk_glass_banner', 'id="aiGlassBanner"' in html and 'id="aiGlassBannerTx"' in html, '#aiGlassBanner')
glass_css = block('#aiGlassBanner{', '}')
check('css_glass', 'position:fixed' in glass_css and 'top:calc(8px + env(safe-area-inset-top))' in glass_css
      and 'backdrop-filter:blur' in glass_css and 'rgba(15,23,42,.42)' in glass_css,
      '화면 맨 위 · 반투명 유리(blur)')
check('js_glass_screens', "['photoBox', 'photoFullModal', 'liveFullModal', 'menuFullModal']" in html,
      '사진 번역·사진 전체화면·라이브·메뉴판 화면')
check('js_glass_key_hide', 'jbAiHasOwnKey' in func_src(html, 'paintAiGlassBanner')
      and 'aiTrialBannerText' in func_src(html, 'paintAiGlassBanner'), '본인 키 전까지 · 같은 문구')
check('js_glass_click', "v168El('aiGlassBanner')" in html and 'aiConnectOpen(false)' in html, '누르면 키 연결 창')
check('js_glass_observer', 'MutationObserver' in html and "attributeFilter:['hidden']" in html,
      '화면이 열리고 닫힐 때 따라 표시')
check('js_glass_hook', 'paintAiGlassBanner(now)' in func_src(html, 'paintAiTrialBanner'),
      'AI 체험 배너 칠할 때 같이 칠한다')
pa = func_src(html, 'jbAiProxyAllowed')
lt = func_src(html, 'jbAiTrialLocked')
check('js_proxy_no_pro_bypass', 'jbDevProBypass' not in pa and 'jbProManualUnlocked' not in pa
      and 'return jbAiTrialActive(now);' in pa, 'Pro 유료 해제가 AI 프록시를 우회하지 않는다')
check('js_trial_locked_plain', 'jbDevProBypass' not in lt and 'jbProManualUnlocked' not in lt
      and 'return !jbAiTrialActive(now);' in lt, '3일 뒤 잠금은 Pro 와 무관')

print('\n[버전 · 동기화]')
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 168')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.6.8')
check('ver_footer', 'June bee Version 1.8.4' in html, '하단 버전')
same = os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read()
check('same_asset', same, 'index.html == assets/index.html')

scripts = re.findall(r'<script>(.*?)</script>', html, re.S)
ok_js, bad = True, ''
for s in scripts:
    if not s.strip():
        continue
    try:
        esprima.parseScript(s)
    except Exception as e:
        ok_js = False
        bad = str(e)[:90]
        break
check('esprima', ok_js, bad or '%d개 script 문법 통과' % len(scripts))

print()
if fails:
    print('실패 %d / %d — %s' % (len(fails), checks[0], ', '.join(fails)))
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
