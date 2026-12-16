# -*- coding: utf-8 -*-
"""v173 검사 — 🚕 택시 '지도열기' 하면 오늘 동선을 따라 목적지까지 경로선 · 거리 · 시간이 지도에.

준 요청(2026-12-16) "택시에서 아래 지도 열기하면 오늘의동선을 목적지까지 거리 나오게는 할 수 없어??"
  · 지도열기(#taxiMapFullBtn) → 지도 드로어(#mapDrawer)에 '출발지 → 목적지' 경로 지도
    maps.google.com/maps?saddr=내위치&daddr=목적지&dirflg=d&output=embed
  · 카드(#mapDistBox) — 직선거리 · 도로 약 1.3배 추정 · 택시 약 25km/h + 🗺️ 오늘 동선 총 거리(#mapDistTrip)
  · 칩 — 🚕 지금 위치 → 목적지 / 🗺️ 오늘 동선 → 목적지 (오늘 GPS 지점을 경유지 +to: 로)
  · 택시 창 안 미리보기도 같은 경로 지도 + 머리줄 거리 배지(#taxiMapDist)
  · GPS 가 없으면 오늘 동선 마지막 지점 → 그것도 없으면 목적지만 + 길찾기 링크
  · 200km 넘게 멀면 운전 경로는 그리지 않는다

  python3 tests/v173_taxi_route_distance.py [index.html 경로]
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
gradle = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-32s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-32s %s' % (name, detail))


def block(a, b, start=0):
    i = html.find(a, start)
    if i < 0:
        return ''
    j = html.find(b, i)
    if j < 0:
        return ''
    return html[i:j + len(b)]


def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        return ''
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
    return ''


CSS = block('<style>', '</style>')
TAXI_MK = block('<div id="taxiModal" hidden>', '<!-- ==== /v158 🚕 택시 ==== -->')
DRAWER = block('<div class="mapdrawer" id="mapDrawer" hidden>', '<div class="promodal" id="proModal"')
V173 = block('/* ==== v173 🚕 지도열기 — 오늘 동선 · 목적지까지 거리 ====',
             '/* ==== /v173 🚕 지도열기 — 오늘 동선 · 목적지까지 거리 ==== */')
I18N_BLK = block('var V160_T = {', '  };\n  var V160_LANGS', html.find('var V160_T = {'))
APPLY = block('  function v160ApplyExtraUi(){', "  try{ if(typeof window !== 'undefined'){ window.v160T")
MAP_FULL = func_src(html, 'taxiMapFull')
PREVIEW = func_src(html, 'taxiMapPreview')
CLEAR = func_src(html, 'taxiMapClear')
DIST_FN = func_src(html, 'jbTaxiMapDistance')

print('v173 검사 —', path)

# ======================================================================
# ① 마크업 — 택시 창 머리줄 거리 배지 · 지도 드로어 오늘 동선 줄 · 칩
# ======================================================================
print('\n[① 마크업]')
check('blk_v173', len(V173) > 5000, '%d 바이트' % len(V173))
check('mk_badge', 'id="taxiMapDist" hidden' in TAXI_MK, '머리줄 거리 배지 #taxiMapDist')
check('mk_badge_after_label', TAXI_MK.find('id="taxiMapHeadLabel"') < TAXI_MK.find('id="taxiMapDist"')
      < TAXI_MK.find('id="taxiMapFullBtn"'), '🗺️ 목적지 위치 확인 → 거리 배지 → 지도열기')
check('mk_full_label', 'id="taxiMapFullBtn">지도열기<' in TAXI_MK, '지도열기 버튼 그대로')
check('mk_trip_line', 'id="mapDistTrip" hidden' in DRAWER, '카드에 오늘 동선 줄 #mapDistTrip')
check('mk_chip_gps', 'type="button" id="mapDistGpsBtn" class="on">🚕 지금 위치 → 목적지<' in DRAWER,
      '🚕 지금 위치 → 목적지 (처음 선택)')
check('mk_chip_trip', 'type="button" id="mapDistTripBtn">🗺️ 오늘 동선 → 목적지<' in DRAWER,
      '🗺️ 오늘 동선 → 목적지')
check('mk_order', DRAWER.find('id="mapDistMain"') < DRAWER.find('id="mapDistSub"')
      < DRAWER.find('id="mapDistTrip"') < DRAWER.find('id="mapDistBtns"')
      < DRAWER.find('id="mapHead"' if 'id="mapHead"' in DRAWER else 'class="maphead"'),
      '거리 → 도로 → 오늘 동선 → 칩 순서')

# ======================================================================
# ② CSS
# ======================================================================
print('\n[② 모양]')
check('css_badge', '#taxiMapDist{' in CSS and 'border-radius:999px' in block('#taxiMapDist{', '}'),
      '알약 모양 거리 배지')
check('css_badge_hidden', '#taxiMapDist[hidden]{display:none}' in CSS, '거리를 모르면 자리도 차지 않는다')
check('css_trip', '#mapDistTrip{' in CSS and '#mapDistTrip[hidden]{display:none}' in CSS, '오늘 동선 줄')
check('css_btns', '#mapDistBtns{display:flex' in CSS
      and 'min-height:36px' in block('#mapDistBtns button{', '}'), '손가락으로 누를 수 있는 칩')
check('css_btn_on', '#mapDistBtns button.on{background:var(--accent);color:#fff}' in CSS, '고른 칩은 채워진다')

# ======================================================================
# ③ JS — 경로 주소 · 오늘 동선 · 카드 · 배지 · 연결
# ======================================================================
print('\n[③ JS]')
check('js_url_fn', 'function jb173RouteUrl(' in V173, 'jb173RouteUrl')
check('js_url_embed', "'https://maps.google.com/maps?saddr='" in V173 and "'&dirflg=d&output=embed'" in V173,
      'saddr · dirflg=d · output=embed')
check('js_url_waypt', "destVal += '+to:' + mids.join('+to:')" in V173, '경유지는 daddr 안에 +to:')
check('js_url_dest_only', "'https://maps.google.com/maps?q=' + encodeURIComponent(d) + '&z=15&output=embed'" in V173,
      '출발지를 모르면 목적지만')
check('js_cap', 'JB173_MAX_WAYPTS = 8' in V173 and 'JB173_ROUTE_MAX_M = 200000' in V173,
      '경유지 8곳 · 200km 넘으면 경로 없음')
check('js_day_fn', 'function jb173Day(' in V173 and 'JB139.day()' in V173, '오늘 동선 지점')
check('js_day_total', 'function jb173DayTotal(' in V173 and 'jbHaversineM(prev.lat' in V173,
      '오늘 동선 총 거리')
check('js_map_for', 'function jb173RouteFor(' in V173 and "mode === 'trip'" in V173,
      '칩에 따라 지도 주소가 달라진다')
check('js_paint_far', 'function jb173Paint(' in V173 and 'mapDistFarF' in V173, '멀 때 안내')
check('js_badge_fn', 'function jb173Badge(' in V173 and "b.hidden = !s;" in V173, '거리 배지')
check('js_trip_line', 'function jb173TripLine(' in V173 and "'mapRouteSumF'" in V173, '오늘 동선 줄 그림')
check('js_ext_link', 'function jb173ExtLink(' in V173 and "'https://www.google.com/maps/dir/?api=1&origin='" in V173,
      '길찾기 링크에 출발지')
check('js_ext_dest_only', "'https://www.google.com/maps/dir/?api=1&destination='" in V173,
      '출발지를 모르면 목적지로')
check('js_cache', 'function jb173Geocode(' in V173 and 'jb173GeoCache[query]' in V173, '지오코딩 결과 재사용')
check('js_resolve', 'function jb173Resolve(' in V173 and 'info.road = st * 1.3' in V173
      and '/ 1000 / 25 * 60' in V173, '직선 → 도로 1.3배 → 택시 25km/h')
check('js_route_fn', 'function jb173Route(' in V173 and 'jb173SetMap(jb173RouteFor(info, jb173Mode))' in V173,
      '카드 + 경로 지도를 함께 그린다')
check('js_preview_fn', 'function jb173Preview(' in V173 and 'fr.src = url' in V173, '미리보기도 경로로')
check('js_chip_wire', "jb173El('mapDistGpsBtn')" in V173 and "jb173Route('', 'trip')" in V173, '칩 눌러 바꾸기')
check('js_origin_param', 'function jb173OriginParam(' in V173 and "q !== st.info.q" in V173,
      '다른 곳을 검색하면 출발지를 붙이지 않는다')
check('js_hook_dist', "return jb173Route(q, jb173Mode)" in DIST_FN, 'jbTaxiMapDistance → jb173Route')
check('js_hook_preview', 'jb173Preview(query)' in PREVIEW, '미리보기에서 경로 승격')
check('js_hook_clear', 'jb173Badge' in CLEAR, '닫으면 거리 배지도 지운다')
check('js_hook_full', 'jbTaxiMapDistance(q)' in MAP_FULL and 'aiOpenMap(q, 1500)' in MAP_FULL,
      '지도열기 → 지도 드로어 + 거리/경로')
check('js_nav_origin', "if(typeof jb173OriginParam === 'function') o = jb173OriginParam();" in html,
      '🧭 길찾기 버튼도 출발지부터')

# ======================================================================
# ④ 7개 국어
# ======================================================================
print('\n[④ 7개 국어]')
LANGS = ('ko', 'en', 'ja', 'zh', 'th', 'vi', 'es')
NEW = {
    'mapRouteGpsBtn': ('ko', '🚕 지금 위치 → 목적지'),
    'mapRouteTripBtn': ('ko', '🗺️ 오늘 동선 → 목적지'),
    'mapRouteSumF': ('ko', '🗺️ 오늘 동선 {n}곳 · {d} 이동'),
    'mapRouteBadgeF': ('ko', '🚕 {d} · 약 {t}분'),
    'mapRouteWait': ('ko', '📍 위치 확인 중'),
    'mapRouteWaitFail': ('ko', '📍 위치 확인 중 · 목적지 좌표 기준'),
    'mapDistFarF': ('ko', '🚕 너무 멀어서 길 경로는 지도에 그리지 않아요 · 직선 {d} · 목적지 위치만 보여 드려요'),
}
for key, (_, ko) in NEW.items():
    ent = block('    %s:{' % key, '},', I18N_BLK.find('    %s:{' % key))
    ok = bool(ent) and all((L + ':') in ent for L in LANGS)
    check('i18n_' + key, ok, key + ' 7개 국어')
    check('i18n_ko_' + key, ("%s:{ko:'%s'" % (key, ko)) in I18N_BLK, key + ' 한국어 그대로')
check('i18n_apply_gps', "txt('mapDistGpsBtn', 'mapRouteGpsBtn')" in APPLY, '칩 글씨도 화면 언어')
check('i18n_apply_trip', "txt('mapDistTripBtn', 'mapRouteTripBtn')" in APPLY, '칩 글씨도 화면 언어')
bad_hangul = []
for _k in NEW:
    _seg = block('    %s:{' % _k, '},', I18N_BLK.find('    %s:{' % _k))
    for _L in ('en', 'ja', 'zh', 'th', 'vi', 'es'):
        _m = re.search(r"(?:^|, )%s:'.*?'(?=, (?:ko|en|ja|zh|th|vi|es):|\},)" % _L, _seg)
        if _m and re.search(r'[가-힣]', _m.group(0)):
            bad_hangul.append(_k + '.' + _L)
check('i18n_no_hangul', not bad_hangul, '다른 언어에 한국어가 새지 않는다 %s' % (bad_hangul[:4] or ''))

# ======================================================================
# ⑤ 실행 (quickjs)
# ======================================================================
print('\n[⑤ 실행 검사]')
HARNESS = r'''
var __els = {}, __attrs = {};
function noop(){}
function mkEl(id){
  var e = { id:id, textContent:'', innerHTML:'', hidden:false, className:'', src:'', value:'',
            style:{}, title:'', placeholder:'',
            classList:{ _s:{}, add:function(c){ this._s[c]=1; }, remove:function(c){ delete this._s[c]; },
                        contains:function(c){ return !!this._s[c]; } },
            addEventListener:function(t, f){ this['on' + t] = f; },
            setAttribute:function(k, v){ __attrs[id + ':' + k] = String(v); if(k === 'src') this.src = String(v); },
            removeAttribute:function(k){ if(k === 'src') this.src = ''; },
            appendChild:noop, getAttribute:function(k){ return __attrs[id + ':' + k] || ''; },
            click:noop };
  __els[id] = e; return e;
}
['taxiModal','taxiMapWrap','taxiMapFrame','taxiMapDist','taxiMapFullBtn','mapDrawer','mapFrame','mapQuery',
 'mapExtLink','mapDistBox','mapDistHead','mapDistMain','mapDistSub','mapDistTrip','mapDistGpsBtn',
 'mapDistTripBtn','mapCloseBtn','toast'].forEach(mkEl);
function $(id){ return __els[id] || null; }
var document = { getElementById:function(id){ return __els[id] || null; }, body:{ classList:{ add:noop, remove:noop } } };
function setTimeout(fn, ms){ return 1; }
function clearTimeout(){}
function toast(m){ __els.toast.textContent = String(m); }
var localStorage = { _d:{}, getItem:function(k){ return (k in this._d) ? this._d[k] : null; },
  setItem:function(k,v){ this._d[k] = String(v); } };
var window = {};
var T160 = { mapDistCalc:'계산중', mapDistOriginFail:'위치없음', mapDistDestFail:'목적지없음',
             mapDistMainF:'직선 {d}', mapDistSubGpsF:'도로 {r} · {t}분 · 내 위치',
             mapDistSubTripF:'도로 {r} · {t}분 · 오늘 동선',
             mapDistFarF:'너무 멀다 {d}', mapRouteSumF:'오늘 동선 {n}곳 · {d}',
             mapRouteBadgeF:'{d} · {t}분', mapRouteWait:'위치 확인 중',
             mapRouteWaitFail:'위치 확인 중 · 목적지 기준', mapRouteGpsBtn:'지금 위치', mapRouteTripBtn:'오늘 동선' };
function v160T(k, d){ return (k in T160) ? T160[k] : (d == null ? k : d); }
function v160F(k, vars, d){ var s = v160T(k, d); for(var n in (vars||{})) s = s.split('{' + n + '}').join(String(vars[n])); return s; }
function jbDistText(m){ var x = Number(m); if(!isFinite(x)) return ''; return (x < 1000) ? ('약 ' + Math.round(x) + 'm') : ('약 ' + (x/1000).toFixed(1) + 'km'); }
function jbHaversineM(lat1, lon1, lat2, lon2){
  var R = 6371000, rad = Math.PI / 180;
  var dLat = (lat2 - lat1) * rad, dLon = (lon2 - lon1) * rad;
  var a = Math.sin(dLat/2) * Math.sin(dLat/2) + Math.cos(lat1*rad) * Math.cos(lat2*rad) * Math.sin(dLon/2) * Math.sin(dLon/2);
  return 2 * R * Math.asin(Math.min(1, Math.sqrt(a)));
}
var __dest = null, __origin = null, __geoQ = '', __paint = null;
var mapQuery = __els.mapQuery;
function jbTaxiGeocode(q, cb){ __geoQ = String(q || ''); cb(__dest); }
/* 실제 jbTaxiOrigin 과 같게 — GPS 가 없으면 오늘 동선 마지막 지점 */
function jbTaxiOrigin(cb){
  if(__origin) return cb(__origin);
  if(__day.length){ var p = __day[__day.length - 1]; return cb({ lat:p.lat, lon:p.lon, src:'trip' }); }
  cb(null);
}
function jbTaxiDistPaint(m, s){ __paint = [String(m || ''), String(s || '')]; return true; }
var __day = [];
var JB139 = { day:function(){ return __day.slice(); } };
var taxiMapQ = '', taxiLast = null, jb173Mode = 'gps';
function taxiMapTarget(e){ return e ? String(e.addr || e.place || '') : ''; }
var r = {}; function t(k, v){ r[k] = v; }
'''

BODY = r'''
function reset(){
  __els.taxiMapDist.textContent = ''; __els.taxiMapDist.hidden = true;
  __els.mapFrame.src = ''; __els.mapDistTrip.textContent = ''; __els.mapDistTrip.hidden = true;
  __attrs = {}; __paint = null;
}
function flush(){ return 1; }

/* ---- ① 경로 주소 그대로 ---- */
t('url_plain', jb173RouteUrl({ lat:35.86, lon:128.61 }, 'ABC Hotel', null));
t('url_waypts', jb173RouteUrl({ lat:35.86, lon:128.61 }, 'ABC Hotel',
    [{ lat:35.90, lon:128.50 }, { lat:35.95, lon:128.45 }]));
t('url_no_origin', jb173RouteUrl(null, 'ABC Hotel', null));
t('url_empty', jb173RouteUrl({ lat:35.86, lon:128.61 }, '   ', null));
t('url_cap', (function(){
  var wp = [];
  for(var i = 0; i < 20; i++) wp.push({ lat:35.80 + i * 0.01, lon:128.50 + i * 0.01 });
  var u = jb173RouteUrl({ lat:35.79, lon:128.49 }, 'Dest', wp);
  return (u.match(/\+to:/g) || []).length;
})());
t('url_dedupe', (function(){
  var u = jb173RouteUrl({ lat:35.86, lon:128.61 }, 'D', [{ lat:35.90, lon:128.50 }, { lat:35.90, lon:128.50 }]);
  return (u.match(/\+to:/g) || []).length;
})());

/* ---- ② 오늘 동선 총 거리 ---- */
t('total_empty', jb173DayTotal([]));
t('total_one', jb173DayTotal([{ lat:35.86, lon:128.61 }]));
t('total_two', Math.round(jb173DayTotal([{ lat:35.86, lon:128.61 }, { lat:35.87, lon:128.61 }])));

/* ---- ③ 지금 위치 → 목적지 ---- */
reset();
__day = [{ lat:35.8600, lon:128.6100 }, { lat:35.8650, lon:128.6150 }];
__dest = { lat:35.8700, lon:128.6200, name:'Daegu' };
__origin = { lat:35.8600, lon:128.6100, src:'gps' };
t('gps_ret', jb173Route('Hotel ABC', 'gps'));
t('gps_mode', jb173Mode);
t('gps_src', __els.mapFrame.src);
t('gps_main', __paint ? __paint[0] : '');
t('gps_sub', __paint ? __paint[1] : '');
t('gps_badge', __els.taxiMapDist.textContent);
t('gps_badge_hidden', __els.taxiMapDist.hidden);
t('gps_trip_line', __els.mapDistTrip.textContent);
t('gps_trip_hidden', __els.mapDistTrip.hidden);
t('gps_ext', __attrs['mapExtLink:href'] || '');

/* ---- ④ 🗺️ 오늘 동선 → 목적지 (첫 지점에서 출발 · 나머지는 경유지) ---- */
reset();
__day = [{ lat:35.8600, lon:128.6100 }, { lat:35.8700, lon:128.6000 }, { lat:35.8800, lon:128.6300 },
         { lat:35.8700, lon:128.6200 }];
t('trip_ret', jb173Route('Hotel ABC', 'trip'));
t('trip_mode', jb173Mode);
t('trip_src', __els.mapFrame.src);
t('trip_chip_on', __els.mapDistTripBtn.classList.contains('on') && !__els.mapDistGpsBtn.classList.contains('on'));

/* ---- ⑤ GPS 없음 → 오늘 동선 마지막 지점 ---- */
reset();
__origin = null;
t('tripFallback_ret', jb173Route('Hotel ABC', 'gps'));
t('tripFallback_src', __els.mapFrame.src);

/* ---- ⑥ 둘 다 없음 → 목적지만 + 안내 ---- */
reset();
__origin = null; __day = [];
t('none_ret', jb173Route('Hotel ABC', 'gps'));
t('none_src', __els.mapFrame.src);
t('none_main', __paint ? __paint[0] : '');
t('none_badge', __els.taxiMapDist.textContent);
t('none_ext', __attrs['mapExtLink:href'] || '');
t('none_trip_hidden', __els.mapDistTrip.hidden);

/* ---- ⑦ 너무 멀면(200km 초과) 운전 경로를 그리지 않는다 ---- */
reset();
__day = []; __origin = { lat:35.86, lon:128.61, src:'gps' };
__dest = { lat:13.75, lon:100.50, name:'Bangkok' };
t('far_ret', jb173Route('Bangkok Hotel', 'gps'));
t('far_src', __els.mapFrame.src);
t('far_sub', __paint ? __paint[1] : '');
t('far_ext', __attrs['mapExtLink:href'] || '');

/* ---- ⑧ 검색어가 없으면 아무것도 하지 않는다 ---- */
reset();
t('empty_ret', jb173Route('   ', 'gps'));

/* ---- ⑨ 미리보기 승격 ---- */
reset();
__day = []; __origin = { lat:35.86, lon:128.61, src:'gps' };
__dest = { lat:35.87, lon:128.62, name:'Daegu' };
__els.taxiMapWrap.hidden = false;
t('preview_ret', jb173Preview('Hotel ABC'));
t('preview_src', __els.taxiMapFrame.src);
t('preview_badge', __els.taxiMapDist.textContent);

/* ---- ⑩ 길찾기 출발지 (같은 목적지를 보고 있을 때만) ---- */
__els.mapQuery.value = 'Hotel ABC';
t('origin_param', jb173OriginParam());
__els.mapQuery.value = '다른 곳';
t('origin_param_other', jb173OriginParam());

/* ---- ⑪ 거리 배지 지우기 ---- */
jb173Badge('');
t('badge_cleared', __els.taxiMapDist.textContent === '' && __els.taxiMapDist.hidden === true);

JSON.stringify(r);
'''

JS = '\n'.join([HARNESS, V173, BODY])
res = json.loads(quickjs.Context().eval(JS))

check('run_url_plain', res['url_plain'] ==
      'https://maps.google.com/maps?saddr=35.86000%2C128.61000&daddr=ABC%20Hotel&dirflg=d&output=embed',
      res['url_plain'])
check('run_url_waypts', res['url_waypts'].endswith(
      '&daddr=ABC%20Hotel+to:35.90000,128.50000+to:35.95000,128.45000&dirflg=d&output=embed'),
      res['url_waypts'])
check('run_url_no_origin', res['url_no_origin'] ==
      'https://maps.google.com/maps?q=ABC%20Hotel&z=15&output=embed', res['url_no_origin'])
check('run_url_empty', res['url_empty'] == '', '빈 목적지는 주소 없음')
check('run_url_cap', res['url_cap'] == 8, '경유지 8곳까지만 (%s)' % res['url_cap'])
check('run_url_dedupe', res['url_dedupe'] == 1, '같은 자리 경유지는 한 번만 (%s)' % res['url_dedupe'])
check('run_total', res['total_empty'] == 0 and res['total_one'] == 0 and 1100 <= res['total_two'] <= 1120,
      '%s / %s / %sm' % (res['total_empty'], res['total_one'], res['total_two']))

check('run_gps_ret', res['gps_ret'] is True and res['gps_mode'] == 'gps', '지금 위치 모드')
check('run_gps_src', 'saddr=35.86000%2C128.61000' in res['gps_src']
      and 'daddr=Hotel%20ABC' in res['gps_src'] and '+to:' not in res['gps_src']
      and 'dirflg=d' in res['gps_src'] and 'output=embed' in res['gps_src'], res['gps_src'])
check('run_gps_main', res['gps_main'].startswith('직선 약 '), res['gps_main'])
check('run_gps_sub', res['gps_sub'].startswith('도로 약 ') and '내 위치' in res['gps_sub'], res['gps_sub'])
check('run_gps_badge', '약 ' in res['gps_badge'] and '분' in res['gps_badge']
      and res['gps_badge_hidden'] is False, res['gps_badge'])
check('run_gps_trip_line', res['gps_trip_line'].startswith('오늘 동선 2곳')
      and res['gps_trip_hidden'] is False, res['gps_trip_line'])
check('run_gps_ext', 'origin=35.86000,128.61000' in res['gps_ext']
      and 'destination=' in res['gps_ext'] and 'dir_action=navigate' in res['gps_ext'], res['gps_ext'])

check('run_trip_ret', res['trip_ret'] is True and res['trip_mode'] == 'trip', '오늘 동선 모드')
check('run_trip_src', 'saddr=35.86000%2C128.61000' in res['trip_src']
      and '+to:35.87000,128.60000' in res['trip_src']
      and '+to:35.88000,128.63000' in res['trip_src'], res['trip_src'])
check('run_trip_chip', res['trip_chip_on'] is True, '칩 표시가 🗺️ 로 바뀐다')

check('run_tripfallback', 'saddr=35.87000%2C128.62000' in res['tripFallback_src'],
      'GPS 가 없으면 오늘 동선 마지막 지점에서 출발 (%s)' % res['tripFallback_src'])
check('run_none_src', res['none_src'] == 'https://maps.google.com/maps?q=Hotel%20ABC&z=15&output=embed',
      res['none_src'])
check('run_none_main', res['none_main'] == '위치없음', res['none_main'])
check('run_none_badge', res['none_badge'] == '위치 확인 중', res['none_badge'])
check('run_none_ext', 'destination=' in res['none_ext'] and 'origin=' not in res['none_ext'],
      res['none_ext'])
check('run_none_trip_hidden', res['none_trip_hidden'] is True, '오늘 동선이 없으면 줄도 숨긴다')

check('run_far_src', res['far_src'] == 'https://maps.google.com/maps?q=Bangkok%20Hotel&z=15&output=embed',
      res['far_src'])
check('run_far_sub', '너무 멀다' in res['far_sub'], res['far_sub'])
check('run_far_ext', 'origin=' not in res['far_ext'], '멀면 길찾기에도 출발지를 붙이지 않는다')
check('run_empty_ret', res['empty_ret'] is False, '검색어가 없으면 아무것도 하지 않는다')

check('run_preview', res['preview_ret'] is True and 'saddr=35.86000' in res['preview_src']
      and '+to:' not in res['preview_src'], res['preview_src'])
check('run_preview_badge', '분' in res['preview_badge'], res['preview_badge'])
check('run_origin_param', res['origin_param'] == '35.86000,128.61000', res['origin_param'])
check('run_origin_param_other', res['origin_param_other'] == '', '다른 검색어면 빈 값')
check('run_badge_cleared', res['badge_cleared'] is True, '배지 지우기')

# ======================================================================
# ⑥ 버전 · 문법 · 같은 파일 · 공지
# ======================================================================
print('\n[⑥ 버전 · 문법]')
check('ver_code', 'versionCode = 173' in gradle, 'versionCode 173')
check('ver_name', 'versionName = "1.7.3"' in gradle, 'versionName 1.7.3')
check('ver_footer', 'June bee Version 1.7.3' in html, '하단 June bee Version 1.7.3')
check('ver_trip', 'id="aiTripVer">June bee Version 1.7.3' in html, '여행 비서 하단도 1.7.3')
check('ver_old_gone', 'June bee Version 1.7.2' not in html, '예전 1.7.2 표기 없음')
NB = block('    noticeBody:{', '\n', html.find('    noticeBody:{'))
check('notice_v173', 'June bee v173' in html, '공지사항에 v173 카드')
check('notice_i18n_7', len(re.findall(r'June bee v173', NB)) == 7,
      '7개 국어 공지 사전에도 v173 카드 (%d)' % len(re.findall(r'June bee v173', NB)))
check('notice_keeps_172', 'June bee v172 업데이트' in html, 'v172 카드도 남아 있다')
same = (os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())
check('same_asset', same, 'index.html == assets/index.html')

scripts = re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', html, re.S)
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
