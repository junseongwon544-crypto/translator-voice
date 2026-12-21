# -*- coding: utf-8 -*-
"""v139 검사 — 여행 비서 · 말하기 순서 바꾸기 · GPS 오늘 동선

준 요청(2026-12-15)
  ① "여행 도우미를 여행 비서로 바꾸고"
     → `🤖 AI 도우미` / `AI 여행 도우미` / `여행 도우미` 를 모두 `🧳 여행 비서` 로
       (모달 제목 · 힌트 탭 툴팁 · 사용설명서 · Pro 안내까지. #aiBtn / openAiModal 같은 ID·함수명은 그대로)
  ② "혹시 GPS 기반으로 이동 동선을 구글맵에 저장되는 기능을 넣을까?" → "응 너 말대로 해 보자"
     → 앱을 쓰는 동안 GPS 가 잡힌 지점을 날짜별로 남기고(localStorage trip_track_v1),
        `🗺️ 오늘 동선 구글 지도로 보기`(#todayRouteBtn) 한 번에 구글 지도 경로로 연다
        · 새 지점은 마지막 지점에서 150m 이상 움직였거나 10분 이상 지났을 때만
        · 하루 최대 25곳 · 최근 7일치만 보관 · 백그라운드 추적 없음
        · https://www.google.com/maps/dir/?api=1&origin=lat1,lon1&destination=latN,lonN&waypoints=lat2,lon2|...
        · 기록이 1곳뿐이면 "아직 이동 기록이 1곳뿐이라 지도로만 열게요"
  ③ "턴 바꾸기를 말하기 순서 바꾸기로 변경하자" → 자동 대화 모드 바 버튼 · 설명서 문구

  python3 tests/trip_route_v139.py [index.html 경로]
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


logic_block = grab('v139 trip track logic')
wire_block = grab('v139 trip track wiring')

HARNESS = r'''
/* ---------- 가짜 DOM ---------- */
var __els = {};
function mk(id){
  var e = {
    id: id, hidden: false, textContent: '', innerHTML: '', className: '', value: '',
    style: {}, dataset: {}, children: [], attrs: {}, clicks: {},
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
    focus: function(){}
  };
  __els[id] = e;
  return e;
}
var document = {
  getElementById: function(id){ return __els[id] || null; },
  createElement: function(tag){ var e = mk('__made' + (++__made)); e.tag = tag; return e; }
};
var __made = 0;
var localStorage = {
  store: {},
  getItem: function(k){ return Object.prototype.hasOwnProperty.call(this.store, k) ? this.store[k] : null; },
  setItem: function(k, v){ this.store[k] = String(v); },
  removeItem: function(k){ delete this.store[k]; }
};
var __geoCb = null, __geoErr = null, __geoOpts = null, __geoCalls = 0;
var navigator = {
  geolocation: {
    getCurrentPosition: function(ok, err, opt){
      __geoCalls++; __geoCb = ok; __geoErr = err; __geoOpts = opt;
    }
  }
};
var __opened = [];
var window = {
  open: function(u, t){ __opened.push(String(u) + '|' + String(t)); return true; }
};
var location = { href: '' };
var AND = null;
var toasts = [];
function toast(m){ toasts.push(String(m)); return String(m); }
function $(id){ return document.getElementById(id); }
var aiPlaceName = '대전 중구';

/* ---------- 화면 요소 ---------- */
var IDS = ['todayRouteBtn', 'tripClearBtn', 'tripCount', 'mapDrawer', 'mapFrame', 'mapExtLink',
           'mapToggleBtn', 'mapQuery', 'mapCloseBtn', 'mapSearchBtn'];
for(var mi = 0; mi < IDS.length; mi++) mk(IDS[mi]);
__els['mapDrawer'].hidden = true;

var r = {};
function t(k, v){ r[k] = v; }
'''

TESTS = r'''
t('initial_count', __els['tripCount'].textContent);
t('saved_empty', localStorage.getItem('trip_track_v1'));

/* ==================== ① 날짜 키 ==================== */
var T0 = new Date(2026, 11, 15, 10, 0, 0).getTime();       // 2026-12-15 10:00 (로컬)
var DAY = 86400000;
t('daykey', JB139.dayKey(T0));
t('daykey_ts0', JB139.dayKey(new Date(2026, 0, 5, 23, 59, 0).getTime()));

/* ==================== ② 거리 · 시간 필터 ==================== */
var r1 = JB139.add(35.8714, 128.6014, T0, '대전역');
t('first_add', r1.ok);
t('first_count', r1.count);
t('first_day', r1.day);
t('first_label', JB139.day(T0)[0].label);
t('stored_key', localStorage.getItem('trip_track_v1'));

var r2 = JB139.add(35.8714, 128.6014, T0 + 3 * 60000);      // 같은 자리 3분 뒤 = 중복
t('same_spot_near', r2.ok === false && r2.why === 'near');
t('same_spot_count', r2.count);

var r3 = JB139.add(35.8722, 128.6014, T0 + 4 * 60000);      // 약 89m = 아직 안 남긴다
t('under_150m_skip', r3.ok === false && r3.why === 'near');

var r4 = JB139.add(35.8734, 128.6014, T0 + 6 * 60000);      // 약 222m = 새 지점
t('over_150m_add', r4.ok === true);
t('over_150m_count', r4.count);

var r5 = JB139.add(35.8734, 128.6014, T0 + 15 * 60000);     // 같은 자리 9분 = 중복
t('under_10min_skip', r5.ok === false && r5.why === 'near');

var r6 = JB139.add(35.8734, 128.6014, T0 + 17 * 60000);     // 같은 자리 11분 = 새 지점
t('over_10min_add', r6.ok === true);
t('over_10min_count', r6.count);

t('dist_89m', Math.round(JB139.distM({lat:35.8714, lon:128.6014}, {lat:35.8722, lon:128.6014})));
t('dist_0', Math.round(JB139.distM({lat:35.8714, lon:128.6014}, {lat:35.8714, lon:128.6014})));

/* 잘못된 좌표는 남기지 않는다 */
t('bad_lat', JB139.add('abc', 128.6, T0).why);
t('bad_range', JB139.add(95, 0, T0).why);
t('bad_keeps_count', JB139.day(T0).length);

/* ==================== ③ 날짜별로 나뉜다 ==================== */
var r7 = JB139.add(35.90, 128.70, T0 + DAY, '다음 날');
t('next_day_add', r7.ok);
t('next_day_key', r7.day);
t('next_day_count', r7.count);
t('day1_count', JB139.day(T0).length);
t('day2_count', JB139.day(T0 + DAY).length);
t('days_len2', JB139.days().length);

/* ==================== ④ 하루 25곳 상한 ==================== */
JB139.clearAll();
var added = 0, lastWhy = '';
for(var i = 0; i < 26; i++){
  var rr = JB139.add(35.0 + i * 0.01, 129.0, T0 + i * 60000, 'p' + i);   // 약 1.1km 씩
  if(rr.ok) added++;
  lastWhy = rr.why;
}
t('cap_added', added);
t('cap_reason', lastWhy);
t('cap_day', JB139.day(T0).length);

/* ==================== ⑤ 최근 7일만 보관 ==================== */
JB139.clearAll();
for(var d = 9; d >= 0; d--){ JB139.add(35.5, 129.0 + d * 0.01, T0 - d * DAY, 'd' + d); }
t('keep_days_count', JB139.days().length);
t('keep_days_first', JB139.days()[0]);
t('keep_days_last', JB139.days()[JB139.days().length - 1]);
t('keep_old_gone', JB139.day(T0 - 9 * DAY).length);

/* ==================== ⑥ 구글 지도 경로 URL ==================== */
JB139.clearAll();
var P = [{ lat: 35.8714, lon: 128.6014 }, { lat: 35.8800, lon: 128.6100 }, { lat: 35.8900, lon: 128.6200 }];
var u3 = JB139.routeUrl(P);
t('url3', u3);
t('url3_head', u3.indexOf('https://www.google.com/maps/dir/?api=1&origin=35.8714,128.6014&destination=35.89,128.62&waypoints=35.88,128.61') === 0);
var u2 = JB139.routeUrl([P[0], P[2]]);
t('url2', u2);
t('url2_nowp', u2.indexOf('waypoints') === -1);
var u1 = JB139.routeUrl([P[0]]);
t('url1', u1);
t('url0', JB139.routeUrl([]));

/* 깨진 저장값도 살아난다 */
localStorage.setItem('trip_track_v1', 'not-json');
t('broken_json', JB139.day(T0).length);
localStorage.setItem('trip_track_v1', '[1,2,3]');
t('array_json', JB139.day(T0).length);
JB139.clearAll();

/* ==================== ⑦ 버튼 — 기록 0곳 → 지금 위치 먼저 ==================== */
toasts.length = 0; __opened.length = 0; __geoCalls = 0;
__els['todayRouteBtn'].click();
t('empty_toast', toasts[toasts.length - 1]);
t('empty_geo_asked', __geoCalls);
t('empty_nothing_opened', __opened.length);
if(__geoCb){
  __geoCb({ coords: { latitude: 35.8714, longitude: 128.6014 } });
}
t('empty_then_recorded', JB139.day().length);
t('empty_then_count_text', __els['tripCount'].textContent);
t('empty_then_open', __opened[__opened.length - 1]);
t('empty_then_single_map', (__opened[__opened.length - 1] || '').indexOf('maps/search/?api=1&query=35.8714,128.6014') !== -1);

/* ==================== ⑧ 버튼 — 3곳 → 구글 지도 경로 ==================== */
toasts.length = 0; __opened.length = 0;
JB139.add(35.8800, 128.6100, Date.now() + 0);
JB139.add(35.8900, 128.6200, Date.now() + 0);
__els['todayRouteBtn'].click();
var lastUrl = __opened[__opened.length - 1] || '';
t('route_points', JB139.day().length);
t('route_open', lastUrl);
t('route_dir', lastUrl.indexOf('google.com/maps/dir/?api=1&origin=') !== -1);
t('route_waypoints', lastUrl.indexOf('&waypoints=') !== -1);
t('route_no_1toast', toasts.length);
t('route_count_text', __els['tripCount'].textContent);

/* ==================== ⑨ 버튼 — 1곳뿐 → 지도로만 ==================== */
JB139.clearAll(); toasts.length = 0; __opened.length = 0;
JB139.add(35.8714, 128.6014, Date.now());
__els['todayRouteBtn'].click();
t('one_toast', toasts[toasts.length - 1]);
t('one_opened', __opened[__opened.length - 1]);

/* ==================== ⑩ 지우기 ==================== */
toasts.length = 0;
__els['tripClearBtn'].click();
t('clear_count', JB139.day().length);
t('clear_text', __els['tripCount'].textContent);
t('clear_toast', toasts[toasts.length - 1]);

/* ==================== ⑪ GPS 훅 ==================== */
toasts.length = 0; __geoCalls = 0;
tripTrackNow(function(){});
t('hook_geo_calls', __geoCalls);
if(__geoCb){ __geoCb({ coords: { latitude: 36.35, longitude: 127.38 } }); }
t('hook_recorded', JB139.day().length);
t('hook_count_text', __els['tripCount'].textContent);
t('hook_place_label', JB139.day()[0].label);
'''

ctx = quickjs.Context()
ctx.eval(HARNESS)
ctx.eval(logic_block)
ctx.eval(wire_block)
ctx.eval(TESTS)
res = json.loads(ctx.eval('JSON.stringify(r)'))

print('v139 여행 비서 · 말하기 순서 바꾸기 · GPS 오늘 동선 검사 —', path)

# ======================================================================
# 마크업 — 이름 변경 2종
# ======================================================================
ai_head = html[html.index('<div class="promodal" id="aiModal"'):html.index('<div class="promodal" id="proModal"')]
check('mk_ai_title', '<h3 id="aiModalTitle">🧳 여행 비서</h3>' in html, '#aiModalTitle = 🧳 여행 비서')
check('mk_ai_btn', '<button type="button" class="photobtn" id="aiBtn" hidden>🧳 여행 비서</button>' in html,
      '#aiBtn 라벨 (ID 는 그대로)')
check('mk_swipe_hint', 'class="v178assist" id="swipeHintRight"' in html and '잡아서 왼쪽으로 밀면 여행 비서' in html,
      'v178: 오른쪽 책갈피는 잡아서 왼쪽으로 밀어 연다 — 눌러서는 안 열림')
check('mk_no_old_ai_word', 'AI 도우미' not in html and 'AI 여행 도우미' not in html and '여행 도우미' not in html,
      'AI 도우미 · AI 여행 도우미 · 여행 도우미 문구 없음')
check('mk_ai_pack_title', "title: '🧳 여행 비서'" in html, 'AI_PACKS 부트 값도 여행 비서')
check('mk_ai_in_help', '🧳 여행 비서에서' in html and '5. 🧳 여행 비서' in html,
      '사용설명서 5번 = 여행 비서')
check('mk_ai_in_pro', '여행 비서 미리보기' in html, 'Pro 안내도 여행 비서')

check('mk_mid_label', '<button type="button" class="midturn" id="midTurnBtn" hidden>🔄 말하기 순서 바꾸기</button>' in html,
      '#midTurnBtn = 🔄 말하기 순서 바꾸기')
check('js_mid_i18n', "mid:'🔄 말하기 순서 바꾸기'" in html, 'UI_I18N ko mid')
check('mk_no_turn_word', '턴 바꾸기' not in html, '"턴 바꾸기" 문구 없음')
check('mk_help_mid', '말하기 순서 바꾸기 버튼으로 언제든 말할 사람을 바꿀 수 있어요' in html,
      '사용설명서 3번 자동 대화 문구')
check('js_fn_kept', 'function openAiModal(' in html and "'aiBtn'" in html and 'midTurnBtn' in html,
      'ID·함수명 유지 (#aiBtn · openAiModal · midTurnBtn)')

# ======================================================================
# 마크업 — 🗺️ 오늘 동선
# ======================================================================
drawer = html[html.index('<div class="mapdrawer" id="mapDrawer"'):html.index('<div class="promodal" id="proModal"')]
check('mk_route_btn', 'id="todayRouteBtn"' in drawer and '🗺️ 오늘 동선 구글 지도로 보기' in drawer,
      '지도 드로어 안 🗺️ 오늘 동선 구글 지도로 보기')
check('mk_route_btn_before_frame', drawer.index('id="todayRouteBtn"') < drawer.index('id="mapFrame"'),
      '지도(iframe) 위 · 검색줄 아래')
check('mk_route_count', 'id="tripCount"' in drawer and '오늘 기록 0곳' in drawer, '오늘 기록 N곳 표시')
check('mk_route_clear', 'id="tripClearBtn"' in drawer and '>지우기<' in drawer, '지우기 버튼')
check('css_route_row', '.triproute{display:flex' in html and '.triproute .triprun' in html, '.triproute CSS')
check('mk_route_only_map', html.count('id="todayRouteBtn"') == 1, '버튼은 한 곳에만')

# ======================================================================
# JS 배선 (정적)
# ======================================================================
check('js_jb139', 'var JB139 = (function(){' in html, 'JB139 창구')
check('js_store_key', "var KEY = 'trip_track_v1';" in html, "localStorage['trip_track_v1']")
check('js_limits', 'MAX_DAY = 25' in html and 'KEEP_DAYS = 7' in html and 'MIN_M = 150' in html
      and 'MIN_MS = 10 * 60 * 1000' in html, '25곳 · 7일 · 150m · 10분')
check('js_haversine', 'function distM(' in html and '6371000' in html, '거리 계산(하버사인)')
check('js_dir_url', "'https://www.google.com/maps/dir/?api=1&origin='" in html
      and "'&destination='" in html and "'&waypoints='" in html, '구글 지도 dir URL')
check('js_single_url', "'https://www.google.com/maps/search/?api=1&query='" in html, '한 곳뿐이면 지도만')
check('js_hook_detect', re.search(r'try\{ tripTrackPos\(pos\); \}catch\(e\)\{\}\s+// v139: 오늘 동선에 지점 남기기\n',
                                  html) is not None, 'detectLocalLanguage → 기록')
check('js_hooks_count', html.count('try{ tripTrackPos(pos); }catch(e){}') >= 4, 'GPS 성공 4곳에서 기록')
check('js_hook_ai', '// v139: 여행 비서 사진·질문 때도 동선에 남긴다' in html, '여행 비서 위치 → 기록')
check('js_hook_resume', 'try{ tripTrackNow(); }catch(e){}' in html, '앱으로 돌아오면 지금 위치')
check('js_open_paint', '// v139: 오늘 기록 N곳 새로 그리기' in html, '지도 열 때 기록 수 갱신')
check('js_ext_app', 'AND.openExternalUrl(url)' in html, '앱에서는 구글 지도 앱으로')
check('js_clear_today', 'JB139.clearDay();' in html, '지우기 = 오늘 것만')

# ======================================================================
# 순수 계산 (quickjs 실행 결과)
# ======================================================================
check('calc_initial_count', res['initial_count'] == '오늘 기록 0곳', '처음엔 오늘 기록 0곳')
check('calc_saved_empty', res['saved_empty'] in (None, ''), '처음엔 저장값 없음')
check('calc_daykey', res['daykey'] == '2026-12-15', '날짜 키 YYYY-MM-DD (%s)' % res['daykey'])
check('calc_daykey_pad', res['daykey_ts0'] == '2026-01-05', '한 자리 달·일 0 채움 (%s)' % res['daykey_ts0'])
check('calc_first_add', res['first_add'] is True and res['first_count'] == 1, '첫 지점 기록')
check('calc_first_day', res['first_day'] == '2026-12-15', '오늘 날짜로 저장')
check('calc_first_label', res['first_label'] == '대전역', '장소 이름도 함께')
check('calc_stored', bool(res['stored_key']) and '35.8714' in (res['stored_key'] or ''),
      'trip_track_v1 에 좌표 저장')
check('calc_same_near', res['same_spot_near'] is True, '같은 자리 3분 = 건너뜀')
check('calc_same_count', res['same_spot_count'] == 1, '중복은 안 늘어난다')
check('calc_89m_skip', res['under_150m_skip'] is True, '89m 이동은 아직 안 남긴다')
check('calc_222m_add', res['over_150m_add'] is True and res['over_150m_count'] == 2, '222m 이동은 새 지점')
check('calc_9min_skip', res['under_10min_skip'] is True, '같은 자리 9분은 건너뜀')
check('calc_11min_add', res['over_10min_add'] is True and res['over_10min_count'] == 3, '같은 자리 11분은 새 지점')
check('calc_dist_89', res['dist_89m'] == 89, '위도 0.0008° ≈ 89m (%s)' % res['dist_89m'])
check('calc_dist_0', res['dist_0'] == 0, '같은 점 거리 0')
check('calc_bad', res['bad_lat'] == 'bad' and res['bad_range'] == 'bad', '잘못된 좌표 거부')
check('calc_bad_keep', res['bad_keeps_count'] == 3, '거부해도 기존 기록 그대로')
check('calc_next_day', res['next_day_add'] is True and res['next_day_key'] == '2026-12-16'
      and res['next_day_count'] == 1, '다음 날은 따로 1곳부터')
check('calc_days', res['day1_count'] == 3 and res['day2_count'] == 1 and res['days_len2'] == 2,
      '날짜별로 나뉜다')
check('calc_cap_added', res['cap_added'] == 25, '하루 25곳까지만 (%s)' % res['cap_added'])
check('calc_cap_reason', res['cap_reason'] == 'full', '26번째는 full')
check('calc_cap_day', res['cap_day'] == 25, '저장도 25곳')
check('calc_keep_days', res['keep_days_count'] == 7, '최근 7일치만 (%s)' % res['keep_days_count'])
check('calc_keep_first', res['keep_days_first'] == '2026-12-09', '가장 오래된 날 = 6일 전 (%s)' % res['keep_days_first'])
check('calc_keep_last', res['keep_days_last'] == '2026-12-15', '가장 최근 = 오늘')
check('calc_keep_gone', res['keep_old_gone'] == 0, '7일 넘은 날은 지운다')
check('calc_url3', res['url3_head'] is True, '3곳 = origin · waypoints · destination 순서: %s' % (res['url3'] or ''))
check('calc_url2', res['url2_nowp'] is True and '&destination=35.89,128.62' in (res['url2'] or ''),
      '2곳 = waypoints 없이 origin→destination (v152: 뒤에 dir_action=navigate)')
check('calc_url1', (res['url1'] or '').startswith('https://www.google.com/maps/search/?api=1&query=35.8714,128.6014'),
      '1곳 = 단일 좌표 지도')
check('calc_url0', res['url0'] == '', '기록 0곳 = URL 없음')
check('calc_broken_json', res['broken_json'] == 0, '깨진 저장값은 무시')
check('calc_array_json', res['array_json'] == 0, '배열 저장값도 무시')
check('calc_empty_toast', '아직 오늘 동선 기록이 없어요' in (res['empty_toast'] or ''), '0곳이면 안내 후 위치부터')
check('calc_empty_geo', res['empty_geo_asked'] == 1, '지금 위치를 먼저 물어본다')
check('calc_empty_no_open', res['empty_nothing_opened'] == 0, '위치 없이는 지도를 열지 않는다')
check('calc_empty_then', res['empty_then_recorded'] == 1, '위치를 받으면 오늘 1곳')
check('calc_empty_text', res['empty_then_count_text'] == '오늘 기록 1곳', '표시도 1곳')
check('calc_empty_map', res['empty_then_single_map'] is True, '받은 위치를 단일 좌표 지도로')
check('calc_route_points', res['route_points'] == 3, '3곳 모이면')
check('calc_route_dir', res['route_dir'] is True and res['route_waypoints'] is True,
      '경로 URL(waypoints 포함): %s' % (res['route_open'] or ''))
check('calc_route_no_toast', res['route_no_1toast'] == 0, '2곳 이상이면 1곳 안내 없음')
check('calc_route_text', res['route_count_text'] == '오늘 기록 3곳', '표시 3곳')
check('calc_one_toast', ('아직 이동 기록이 1곳뿐이라' in (res['one_toast'] or '')),
      '1곳뿐이면 지도로만 연다')
check('calc_one_open', 'maps/search/?api=1&query=35.8714,128.6014' in (res['one_opened'] or ''), '단일 좌표 지도')
check('calc_clear', res['clear_count'] == 0 and res['clear_text'] == '오늘 기록 0곳', '지우기 = 오늘 기록 0곳')
check('calc_clear_toast', '오늘 동선 기록을 지웠어요' in (res['clear_toast'] or ''), '지웠어요 안내')
check('calc_hook', res['hook_geo_calls'] == 1 and res['hook_recorded'] == 1, 'GPS 한 번 = 1곳')
check('calc_hook_text', res['hook_count_text'] == '오늘 기록 1곳', '기록하면 표시 갱신')
check('calc_hook_label', res['hook_place_label'] == '대전 중구', '알고 있는 동네 이름을 붙인다')

# ======================================================================
# 버전 · 파일 동일 · 문법
# ======================================================================
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 139')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.3.9')
check('ver_code_old', 'versionCode = 138' not in gradle, '예전 138 아님')
check('js_footer_version', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.3.9')
check('footer_version_old', 'June bee Version 1.3.8' not in html, '예전 1.3.8 표기 없음')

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
