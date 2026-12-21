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
try:
    import v290_testlib as _v290tl
    html = _v290tl.inline_modules(html)
except Exception:
    pass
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
check('mk_route_box', 'id="mapRouteBox" hidden' in DRAWER and 'id="mapRouteMain"' in DRAWER,
      '드로어에 경로 지도 판 #mapRouteBox')
check('mk_route_note', 'id="mapRouteNote"' in DRAWER, '범례 한 줄')
check('mk_route_before_frame', DRAWER.find('id="mapRouteBox"') < DRAWER.find('id="mapFrame"'),
      '경로 지도는 구글 지도 임베드 위')
check('mk_preview_route', 'id="taxiMapRoute" hidden' in TAXI_MK, '미리보기 자리에도 경로 지도')
check('css_route_box', '#mapRouteBox{flex:1 1 auto' in CSS and '#mapRouteBox[hidden]{display:none}' in CSS,
      '드로어 남는 자리를 채운다')
check('css_route_main', '#mapRouteMain{flex:1 1 auto' in CSS, '지도 칸')
check('css_preview_route', '#taxiMapRoute{display:block;width:100%;height:240px' in CSS, '미리보기 240px')
check('css_pin', '.jb173pin span{' in CSS, '지도 위 거리 라벨 말풍선')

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
check('js_route_fn', 'function jb173Route(' in V173
      and "jb173ShowRoute(info, jb173Mode, 'mapRouteMain', 'mapFrame', 'mapRouteBox')" in V173,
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
check('js_leaflet', "'https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet'" in V173
      and 'function jb173LoadLeaflet(' in V173 and 'jb173Leaf.wait' in V173, 'Leaflet 지연 로드')
check('js_osrm', "'https://router.project-osrm.org/route/v1/driving/'" in V173
      and 'function jb173OsrmUrl(' in V173 and 'overview=full&geometries=geojson' in V173,
      'OSRM 도로 경로 (키 없음)')
check('js_pts_fn', 'function jb173RoutePts(' in V173, '그릴 점 목록')
check('js_draw', 'function jb173DrawRoute(' in V173 and "dashArray:'7 7'" in V173
      and "color:'#16a34a'" in V173, '오늘 동선 점선 + 목적지 초록 실선')
check('js_draw_label', "pin(mid, lab" in V173 and 'mapRouteBadgeF' in V173, '선 가운데 거리 라벨')
check('js_show_fallback', 'function jb173ShowRoute(' in V173 and 'function fallback(' in V173,
      '못 그리면 구글 지도로 물러난다')
check('js_leave', 'function jb173LeaveRoute(' in V173 and 'jb173LeaveRoute()' in html,
      '일반 지도로 가면 경로 지도를 접는다')
check('js_road_real', "info.roadDist = rt.distance;" in V173 and "info.routeLine = rt.line;" in V173,
      'OSRM 실측 거리·시간·선을 받아 쓴다')

# ======================================================================
# ④ 7개 국어
# ======================================================================
print('\n[④ 7개 국어]')
LANGS = ('ko', 'en', 'ja', 'zh', 'th', 'vi', 'es')
NEW = {
    'mapRouteGpsBtn': ('ko', '🚕 지금 위치 → 목적지'),
    'mapRouteTripBtn': ('ko', '🗺️ 오늘 동선 → 목적지'),
    'mapRouteSumF': ('ko', '🗺️ 오늘 동선 {n}곳 · {d} 이동'),
    'mapRouteBadgeF': ('ko', '🚕 {d} · {t}분'),
    'mapRouteWait': ('ko', '📍 위치 확인 중'),
    'mapRouteWaitFail': ('ko', '📍 위치 확인 중 · 목적지 좌표 기준'),
    'mapDistFarF': ('ko', '🚕 너무 멀어서 길 경로는 지도에 그리지 않아요 · 직선 {d} · 목적지 위치만 보여 드려요'),
    'mapDistSubRoadF': ('ko', '🚕 도로 {r} · 택시 약 {t}분 · 출발: 지금 내 위치'),
    'mapDistSubRoadTripF': ('ko', '🚕 도로 {r} · 택시 약 {t}분 · 출발: 오늘 동선 마지막 지점'),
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
 'mapDistTripBtn','mapCloseBtn','toast','mapRouteBox','mapRouteMain','mapRouteNote','taxiMapRoute'].forEach(mkEl);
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
             mapRouteWaitFail:'위치 확인 중 · 목적지 기준', mapRouteGpsBtn:'지금 위치', mapRouteTripBtn:'오늘 동선',
             mapDistSubRoadF:'도로 {r} · {t}분 · 내 위치', mapDistSubRoadTripF:'도로 {r} · {t}분 · 오늘 동선' };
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
/* ---- v173 경로 지도 — Leaflet·fetch 스텁 ---- */
var __L = { polys:[], dots:[], pins:[], bounds:null, maps:0, fits:0 };
var L = {
  map: function(box){ __L.maps++; return { _box:box, addLayer:noop, invalidateSize:noop,
    fitBounds:function(b){ __L.fits++; __L.bounds=b; }, remove:noop }; },
  tileLayer: function(u, o){ return { addTo:function(){ return this; } }; },
  layerGroup: function(){ return { addTo:function(){ return this; }, remove:noop }; },
  polyline: function(pts, o){ __L.polys.push({ pts:pts, opt:o||{} }); return { addTo:function(){ return this; } }; },
  circleMarker: function(p, o){ __L.dots.push(p); return { addTo:function(){ return this; } }; },
  marker: function(ll, o){ __L.pins.push({ ll:ll, html:(o && o.icon && o.icon.html) || '' }); return { addTo:function(){ return this; } }; },
  divIcon: function(o){ return o; },
  latLngBounds: function(all){ return { all:all }; }
};
var __osrm = null, __fetch = '';
function __p(v){ return { then:function(f){ var r2 = f(v); return (r2 && r2.then) ? r2 : __p(r2); }, catch:function(){ return this; } }; }
function fetch(u){ __fetch = String(u); return __p({ ok:true, json:function(){ return __p(__osrm); } }); }
var r = {}; function t(k, v){ r[k] = v; }
'''

BODY = r'''
function reset(){
  __els.taxiMapDist.textContent = ''; __els.taxiMapDist.hidden = true;
  __els.mapFrame.src = ''; __els.mapFrame.hidden = false;
  __els.mapDistTrip.textContent = ''; __els.mapDistTrip.hidden = true;
  __els.mapRouteBox.hidden = true; __els.mapRouteMain.innerHTML = '';
  __attrs = {}; __paint = null; __fetch = ''; __osrm = null;
  __L.polys = []; __L.dots = []; __L.pins = []; __L.fits = 0; __L.bounds = null; __L.maps = 0;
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
t('gps_for', jb173RouteFor(jb173State.info, 'gps'));
t('gps_route_box', __els.mapRouteBox.hidden);
t('gps_frame_hidden', __els.mapFrame.hidden);

/* ---- ④ 🗺️ 오늘 동선 → 목적지 (첫 지점에서 출발 · 나머지는 경유지) ---- */
reset();
__day = [{ lat:35.8600, lon:128.6100 }, { lat:35.8700, lon:128.6000 }, { lat:35.8800, lon:128.6300 },
         { lat:35.8700, lon:128.6200 }];
t('trip_ret', jb173Route('Hotel ABC', 'trip'));
t('trip_mode', jb173Mode);
t('trip_src', __els.mapFrame.src);
t('trip_chip_on', __els.mapDistTripBtn.classList.contains('on') && !__els.mapDistGpsBtn.classList.contains('on'));
t('trip_for', jb173RouteFor(jb173State.info, 'trip'));
t('trip_pts', JSON.stringify(jb173RoutePts(jb173State.info, 'trip')));

/* ---- ⑤ GPS 없음 → 오늘 동선 마지막 지점 ---- */
reset();
__origin = null;
t('tripFallback_ret', jb173Route('Hotel ABC', 'gps'));
t('tripFallback_pts', JSON.stringify(jb173RoutePts(jb173State.info, 'gps')));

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
t('preview_drawn', __els.taxiMapRoute.hidden);
t('preview_badge', __els.taxiMapDist.textContent);

/* ---- ⑩ 길찾기 출발지 (같은 목적지를 보고 있을 때만) ---- */
__els.mapQuery.value = 'Hotel ABC';
t('origin_param', jb173OriginParam());
__els.mapQuery.value = '다른 곳';
t('origin_param_other', jb173OriginParam());

/* ---- ⑪ 거리 배지 지우기 ---- */
jb173Badge('');
t('badge_cleared', __els.taxiMapDist.textContent === '' && __els.taxiMapDist.hidden === true);

/* ---- ⑫ 그릴 점 목록 · OSRM 주소 ---- */
__day = [{lat:35.86,lon:128.61},{lat:35.87,lon:128.60},{lat:35.875,lon:128.615}];
__origin = {lat:35.875,lon:128.615,src:'gps'};
__dest = {lat:35.88,lon:128.62,name:'X'};
var info = { q:'X', dest:'X', destPt:__dest, origin:__origin, day:__day,
             straight:600, road:780, mins:2, far:false, roadDist:null, roadMins:null, routeLine:null };
t('pts_gps', JSON.stringify(jb173RoutePts(info,'gps')));
t('pts_trip', JSON.stringify(jb173RoutePts(info,'trip')));
t('osrm_url', jb173OsrmUrl(jb173RoutePts(info,'gps')));
t('osrm_empty', jb173OsrmUrl([{ lat:35.86, lon:128.61 }]));

/* ---- ⑬ 그리기 — 오늘 동선 점선 · 목적지 초록 실선 · 거리 라벨 ---- */
reset();
t('draw_ret', jb173DrawRoute('mapRouteMain', info, 'gps'));
t('draw_polys', __L.polys.length);
t('draw_dash', __L.polys.filter(function(p){ return p.opt.dashArray === '7 7'; }).length);
t('draw_green', __L.polys.filter(function(p){ return p.opt.color === '#16a34a'; }).length);
t('draw_dots', __L.dots.length);
t('draw_pins', __L.pins.length);
t('draw_start', (__L.pins[0] && __L.pins[0].html) || '');
t('draw_end', (__L.pins[1] && __L.pins[1].html) || '');
t('draw_label', (__L.pins[2] && __L.pins[2].html) || '');
t('draw_fit', __L.fits);

/* ---- ⑭ OSRM 실측 → 지도 선 + 카드도 실제 도로 거리·시간 ---- */
reset();
__osrm = { code:'Ok', routes:[{ distance:2184.9, duration:193,
  geometry:{ coordinates:[[128.619,35.861],[128.62,35.87],[128.6238,35.8455]] } }] };
t('show_ret', jb173ShowRoute(info, 'gps', 'mapRouteMain', 'mapFrame', 'mapRouteBox'));
t('show_box', __els.mapRouteBox.hidden);
t('show_frame', __els.mapFrame.hidden);
t('show_fetch', __fetch.indexOf('router.project-osrm.org') >= 0);
t('show_road', info.roadDist);
t('show_mins', info.roadMins);
t('show_sub', __paint ? __paint[1] : '');
t('show_badge', __els.taxiMapDist.textContent);
t('show_line', __L.polys.filter(function(p){ return p.opt.color === '#16a34a'; }).length);

/* ---- ⑮ 목적지 좌표가 없으면 구글 지도로 물러난다 ---- */
reset();
jb173ShowRoute({ q:'어딘가', dest:'어딘가', destPt:null, origin:__origin, day:[], straight:null },
               'gps', 'mapRouteMain', 'mapFrame', 'mapRouteBox');
t('fb_box', __els.mapRouteBox.hidden);
t('fb_frame', __els.mapFrame.hidden);
t('fb_src', __els.mapFrame.src);

/* ---- ⑯ 경로 지도 접기 ---- */
__els.mapRouteBox.hidden = false; __els.mapFrame.hidden = true;
t('leave_ret', jb173LeaveRoute());
t('leave_box', __els.mapRouteBox.hidden);
t('leave_frame', __els.mapFrame.hidden);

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
check('run_gps_map', res['gps_for'].startswith('https://maps.google.com/maps?saddr=35.86000%2C128.61000')
      and 'dirflg=d' in res['gps_for'] and res['gps_route_box'] is False
      and res['gps_frame_hidden'] is True, '경로 지도를 펴고 구글 지도는 접는다 (%s)' % res['gps_for'])
check('run_gps_main', res['gps_main'].startswith('직선 약 '), res['gps_main'])
check('run_gps_sub', res['gps_sub'].startswith('도로 약 ') and '내 위치' in res['gps_sub'], res['gps_sub'])
check('run_gps_badge', 'km' in res['gps_badge'] and '분' in res['gps_badge']
      and res['gps_badge_hidden'] is False, res['gps_badge'])
check('run_gps_trip_line', res['gps_trip_line'].startswith('오늘 동선 2곳')
      and res['gps_trip_hidden'] is False, res['gps_trip_line'])
check('run_gps_ext', 'origin=35.86000,128.61000' in res['gps_ext']
      and 'destination=' in res['gps_ext'] and 'dir_action=navigate' in res['gps_ext'], res['gps_ext'])

check('run_trip_ret', res['trip_ret'] is True and res['trip_mode'] == 'trip', '오늘 동선 모드')
check('run_trip_pts', [p['lat'] for p in json.loads(res['trip_pts'])] == [35.86, 35.87, 35.88, 35.87],
      '오늘 동선 순서대로 + 목적지 (%s)' % res['trip_pts'])
check('run_trip_src', 'saddr=35.86000%2C128.61000' in res['trip_for']
      and '+to:' in res['trip_for'], res['trip_for'])
check('run_trip_chip', res['trip_chip_on'] is True, '칩 표시가 🗺️ 로 바뀐다')

check('run_tripfallback', json.loads(res['tripFallback_pts'])[0] == {'lat':35.87,'lon':128.62},
      'GPS 가 없으면 오늘 동선 마지막 지점에서 출발 (%s)' % res['tripFallback_pts'])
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

check('run_preview', res['preview_ret'] is True and res['preview_drawn'] is False,
      '미리보기 자리에도 경로 지도가 뜬다')
check('run_preview_badge', '분' in res['preview_badge'], res['preview_badge'])
check('run_origin_param', res['origin_param'] == '35.86000,128.61000', res['origin_param'])
check('run_origin_param_other', res['origin_param_other'] == '', '다른 검색어면 빈 값')
check('run_badge_cleared', res['badge_cleared'] is True, '배지 지우기')

check('run_pts_gps', json.loads(res['pts_gps']) == [{'lat':35.875,'lon':128.615},{'lat':35.88,'lon':128.62}],
      res['pts_gps'])
check('run_pts_trip', len(json.loads(res['pts_trip'])) == 4, '오늘 동선 3곳 + 목적지 (%s)' % res['pts_trip'])
check('run_osrm_url', res['osrm_url'] ==
      'https://router.project-osrm.org/route/v1/driving/128.61500,35.87500;128.62000,35.88000?overview=full&geometries=geojson',
      res['osrm_url'])
check('run_osrm_empty', res['osrm_empty'] == '', '점이 하나면 도로 경로 없음')
check('run_draw', res['draw_ret'] is True and res['draw_polys'] == 2 and res['draw_dash'] == 1
      and res['draw_green'] == 1, '점선 1 + 실선 1 (%s/%s)' % (res['draw_polys'], res['draw_green']))
check('run_draw_dots', res['draw_dots'] == 3, '오늘 동선 동그라미 3 (%s)' % res['draw_dots'])
check('run_draw_pins', res['draw_pins'] == 3 and '📍' in res['draw_start'] and '🚕' in res['draw_end'],
      '출발·도착·거리 라벨 (%s)' % res['draw_pins'])
check('run_draw_label', '약 ' in res['draw_label'] and '분' in res['draw_label'], res['draw_label'])
check('run_draw_fit', res['draw_fit'] == 1, '화면을 경로에 맞춘다')
check('run_show_box', res['show_ret'] is True and res['show_box'] is False and res['show_frame'] is True,
      '경로 지도를 펴고 구글 지도는 접는다')
check('run_show_fetch', res['show_fetch'] is True, 'OSRM 에 도로 경로를 묻는다')
check('run_show_road', abs(float(res['show_road']) - 2184.9) < 1, '실측 2.2km (%s)' % res['show_road'])
check('run_show_mins', res['show_mins'] == 3, '193초 → 약 3분')
check('run_show_sub', '도로 약 2.2km' in res['show_sub'] and '(추정)' not in res['show_sub'],
      '실측이면 (추정) 없이 (%s)' % res['show_sub'])
check('run_show_badge', '2.2km' in res['show_badge'], res['show_badge'])
check('run_show_line', res['show_line'] == 1, 'OSRM 선을 그린다')
check('run_fb', res['fb_box'] is True and res['fb_frame'] is False
      and res['fb_src'] == 'https://maps.google.com/maps?q=%EC%96%B4%EB%94%98%EA%B0%80&z=15&output=embed',
      '목적지 좌표가 없으면 구글 지도 (%s)' % res['fb_src'])
check('run_leave', res['leave_ret'] is True and res['leave_box'] is True and res['leave_frame'] is False,
      '일반 지도로 돌아간다')

# ======================================================================
# ⑥ 버전 · 문법 · 같은 파일 · 공지
# ======================================================================
print('\n[⑥ 버전 · 문법]')
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 173')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.7.6')
check('ver_footer', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.8.4')
check('ver_trip', 'id="aiTripVer">June bee Version 1.8.4' in html, '여행 비서 하단도 1.7.6')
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
