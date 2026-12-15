# -*- coding: utf-8 -*-
"""v124 검사 — 앨범 사진의 촬영 지역(역지오코딩) + '○○에서 찍은 사진이군요' + 종류별 지역 소개 + 지도 핀.

준 요청(2026-12-15)
  · "앨범 선택하면 AI가 '어디에서 찍은 사진이군요. 지금 사진은 ~ 설명(찍은 지역 위주)' 이렇게 나오게"
  · 사진 종류에 따라 — 음식이면 그 지역 유명한 음식·맛집, 건물이면 역사·주변 관광지, 풍경이면 자연·산책,
    글씨·메뉴판이면 번역 + 지식(메뉴는 '원문 — 뜻 — 설명'), 그 밖이면 지역 문화·생활
  · "어디서 찍은 건지 구글 지도에서도 표시돼" — 좌표가 있으면 그 지점(lat,lon)을 핀으로, 지명은 함께 보여 준다

v124 동작
  ① 앱(native)이 EXIF GPS 를 android.location.Geocoder 로 지명(place·admin·country)으로 바꿔 함께 보낸다
  ② JS 는 그 지명을 프롬프트에 넣고 첫 문장을 '○○에서 찍은 사진이군요.'로 못박는다
     (지명이 없고 좌표만 있으면 '위도 … 경도 … 근처에서 찍은 사진이군요.')
  ③ 지도 검색어는 좌표 우선 ('lat,lon' → maps?q=lat,lon), 좌표가 없으면 지명
  ④ 모르는 상호·영업 여부는 '확인 필요' — 지어내지 않는다

  python3 tests/album_v124.py [index.html 경로]
"""
import json
import os
import sys

import quickjs

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
DEFAULT = os.path.join(ROOT, 'index.html')
path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
html = open(path, encoding='utf-8').read()


def grab(tag):
    start = html.index('/* ==== ' + tag)
    end = html.index('/* ==== /' + tag)
    end = html.index('*/', end) + 2
    return html[start:end]


def func_src(src, name):
    i = src.index('function ' + name + '(')
    k = src.index('{', i)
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


album_block = grab('v123 album-gps')
map_block = grab('v124 map target')
prompt_fn = func_src(html, 'aiTravelPhotoPrompt')

HARNESS = r'''
/* ---------------- 동기 Promise (테스트용: then 이 곧바로 실행된다) ---------------- */
function MyPromise(exec){
  var state = 'pending', value, handlers = [], done = false;
  function flush(){
    while(state !== 'pending' && handlers.length){
      var h = handlers.shift();
      var cb = state === 'fulfilled' ? h.onF : h.onR;
      if(!cb){ (state === 'fulfilled' ? h.resolve : h.reject)(value); continue; }
      try{
        var res = cb(value);
        if(res && typeof res.then === 'function') res.then(h.resolve, h.reject);
        else h.resolve(res);
      }catch(e){ h.reject(e); }
    }
  }
  function settle(st, v){ if(done) return; done = true; state = st; value = v; flush(); }
  this.then = function(onF, onR){
    return new MyPromise(function(res, rej){ handlers.push({ onF:onF, onR:onR, resolve:res, reject:rej }); flush(); });
  };
  this.catch = function(onR){ return this.then(null, onR); };
  try{ exec(function(v){ settle('fulfilled', v); }, function(e){ settle('rejected', e); }); }
  catch(e){ settle('rejected', e); }
}
MyPromise.resolve = function(v){ return new MyPromise(function(res){ res(v); }); };
MyPromise.reject = function(e){ return new MyPromise(function(res, rej){ rej(e); }); };
var Promise = MyPromise;

/* ---------------- 가짜 타이머·화면·앱 ---------------- */
var timers = [];
function setTimeout(fn, ms){ var id = timers.length + 1; timers.push({ id:id, fn:fn, ms:ms }); return id; }
function clearTimeout(id){ for(var i = timers.length - 1; i >= 0; i--){ if(timers[i].id === id) timers.splice(i, 1); } }
function delays(){ var a = []; for(var i = 0; i < timers.length; i++) a.push(timers[i].ms); return a; }
function El(id){ this.id = id; this.hidden = true; this.src = ''; this.value = ''; this.textContent = ''; this.style = {}; }
var els = {};
function $(id){ if(!els[id]) els[id] = new El(id); return els[id]; }
var window = {
  _l: {},
  addEventListener: function(ev, fn){ (this._l[ev] = this._l[ev] || []).push(fn); },
  removeEventListener: function(ev, fn){ var l = this._l[ev] || [], i = l.indexOf(fn); if(i >= 0) l.splice(i, 1); },
  fire: function(ev, detail){ var l = (this._l[ev] || []).slice(); for(var i = 0; i < l.length; i++) l[i]({ detail: detail }); },
  listeners: function(ev){ return (this._l[ev] || []).length; }
};
var AND = null;
var toasts = [];
function toast(m){ toasts.push(String(m)); }
var geoCalls = 0, geoResult = '지금 내 위치';
function aiEnsureLocation(){ geoCalls++; return Promise.resolve(geoResult); }
var rcCalls = [], rcName = 'Daegu, Jung-gu';
function aiReverseGeocode(lat, lon, remember){ rcCalls.push([lat, lon]); return Promise.resolve(rcName); }
function stopAiLive(){}
var asked = [];
function askAi(q, o){ asked.push(o || {}); }
var aiPhotoB64 = '', aiThumb = null;
var uiLang = 'ko';

/* 지도 주소 (loadMap 이 쓰는 두 함수) */
var mapFrame = { src: '' }, mapExtLink = { href: '' };
var mapQueryVar = { value: '' };
function loadMapForTest(q){
  mapFrame.src = mapEmbedUrl(q);
  mapExtLink.href = mapOpenUrl(q);
  return mapFrame.src;
}

var r = {};
function t(name, got){ r[name] = got; }
function resetAll(){
  geoCalls = 0; geoResult = '지금 내 위치'; rcCalls = []; rcName = 'Daegu, Jung-gu';
  asked = []; toasts = []; timers.length = 0; AND = null; window._l = {};
  aiPhotoB64 = ''; els = {};
}
'''

TESTS_A = r'''
/* ============ ① 지명 + 좌표 — 첫 문장·지역 설명·지도 핀 ============ */
var p1 = aiTravelPhotoPrompt('photo', '경상남도 창원시', 'exif', 'Korean', 35.22810, 128.68110);
t('p1', p1);
t('p1_first', p1.indexOf('경상남도 창원시에서 찍은 사진이군요.'));
t('p1_first_at', p1.indexOf('Your answer must begin with exactly this first sentence'));
t('p1_area', p1.indexOf('3 to 5 sentences about that area'));
t('p1_photo', p1.indexOf('1 or 2 sentences about what is actually visible in the photo'));
t('p1_latlon', p1.indexOf('latitude 35.22810') >= 0 && p1.indexOf('longitude 128.68110') >= 0);
t('p1_map', p1.indexOf('[MAP: 35.22810,128.68110]'));
t('p1_need_check', p1.indexOf('확인 필요'));
t('p1_no_old8', p1.indexOf('Write at least 8 sentences'));

/* ============ ② 좌표만 — '위도 … 경도 … 근처에서 찍은 사진이군요' ============ */
var p2 = aiTravelPhotoPrompt('photo', '', '', 'Korean', 35.22810, 128.68110);
t('p2', p2);
t('p2_first', p2.indexOf('근처에서 찍은 사진이군요.'));
t('p2_lat', p2.indexOf('위도 35.23, 경도 128.68'));
t('p2_map', p2.indexOf('[MAP: 35.22810,128.68110]'));

/* ============ ③ 위치 없음 — 첫 문장 없음, 기존 8문장 안내 ============ */
var p3 = aiTravelPhotoPrompt('photo', '', '', 'Korean', null, null);
t('p3', p3);
t('p3_no_first', p3.indexOf('찍은 사진이군요'));
t('p3_no_lat', p3.indexOf('latitude'));
t('p3_old8', p3.indexOf('Write at least 8 sentences'));
t('p3_map_instr', p3.indexOf('MAPINSTR'));

/* ============ ④ 사진 종류별 갈래 ============ */
var pf = aiTravelPhotoPrompt('food', '태국 파타야', 'exif', 'Korean', null, null);
var pb = aiTravelPhotoPrompt('building', '경복궁', 'exif', 'Korean', null, null);
var ps = aiTravelPhotoPrompt('scenery', '제주 서귀포', 'exif', 'Korean', null, null);
var pt = aiTravelPhotoPrompt('text', '태국 방콕', 'exif', 'Korean', null, null);
var pm = aiTravelPhotoPrompt('menu', '태국 방콕', 'exif', 'Korean', null, null);
var po = aiTravelPhotoPrompt('other', '일본 오사카', 'exif', 'Korean', null, null);
t('food_has', pf.indexOf('signature dishes or local menu of this area'));
t('food_places', pf.indexOf('2 or 3 places nearby that are known for that food'));
t('food_not_building', pf.indexOf('why this building or neighbourhood is famous'));
t('building_has', pb.indexOf('why this building or neighbourhood is famous'));
t('building_sights', pb.indexOf('2 or 3 sights near it'));
t('building_not_food', pb.indexOf('signature dishes or local menu'));
t('scenery_has', ps.indexOf('signature nature or walking course'));
t('text_has', pt.indexOf('read the letters in the photo'));
t('text_translate', pt.indexOf('translate them into the answer language'));
t('text_menu_layout', pt.indexOf('original text — meaning — short explanation'));
t('text_blurry', pt.indexOf('blurry'));
t('menu_alias', pm.indexOf('read the letters in the photo') >= 0
      && pm.indexOf('why this building or neighbourhood is famous') < 0);
t('other_has', po.indexOf('local culture and everyday life'));
t('other_not_scenery', po.indexOf('signature nature or walking course'));

/* 종류를 모르면(photo) 모델이 보고 고르도록 다섯 갈래를 다 적는다 */
t('photo_all_food', p1.indexOf('signature dishes or local menu'));
t('photo_all_building', p1.indexOf('why this building or neighbourhood is famous'));
t('photo_all_scenery', p1.indexOf('signature nature or walking course'));
t('photo_all_text', p1.indexOf('read the letters in the photo'));
t('photo_all_other', p1.indexOf('local culture and everyday life'));
t('photo_menu_items', p1.indexOf('2 to 4 items'));

/* ============ ⑤ 지도 검색어 — 좌표 우선, 없으면 지명 ============ */
t('map_coords', photoMapQuery(photoCoordsText(35.2281, 128.6811), '경상남도 창원시', '모델검색어'));
t('map_place', photoMapQuery('', '태국 파타야', '모델검색어'));
t('map_model', photoMapQuery('', '', '모델검색어'));
t('map_no_coords', photoCoordsText(null, null));
var embed = loadMapForTest(photoMapQuery(photoCoordsText(35.2281, 128.6811), '경상남도 창원시', ''));
t('map_embed', embed);
t('map_embed_decoded', decodeURIComponent(embed));
var embed2 = loadMapForTest(photoMapQuery('', '태국 파타야', ''));
t('map_embed_place', decodeURIComponent(embed2));

/* ============ ⑥ 앱이 찾은 지명을 그대로 쓴다 (인터넷 역지오코딩 생략) ============ */
resetAll();
var g = null;
aiPlaceAtGps(35.2281, 128.6811, '경상남도 창원시').then(function(x){ g = x; });
t('g_place', g);
t('g_no_rc', rcCalls.length);
t('g_no_geo', geoCalls);

/* 지명이 없으면 지금처럼 인터넷 역지오코딩 */
resetAll();
var h = null;
aiPlaceAtGps(35.8714, 129.0915).then(function(x){ h = x; });
t('h_place', h);
t('h_rc', rcCalls.length ? rcCalls[0] : null);

/* ============ ⑦ 앨범 이벤트의 place·admin·country + askAi 로 좌표·지명 전달 ============ */
resetAll();
AND = { pickAlbum: function(){
  var ev = { ok: true, dataUrl: 'data:image/jpeg;base64,QUJD',
             lat: 12.9333, lon: 100.8833,
             place: '태국 촌부리(Bang Phra)', admin: '촌부리', country: '태국' };
  window.fire('android:album', ev);
  return true;
} };
aiAttachAlbumNative();

JSON.stringify(r);
'''

TESTS_B = r'''
var out = {};
for(var k in r) out[k] = r[k];
out.i_asked = asked.length;
out.i_photo = asked.length ? asked[0].photo : null;
out.i_place = asked.length ? asked[0].place : null;
out.i_from = asked.length ? asked[0].placeFrom : null;
out.i_lat = asked.length ? asked[0].placeLat : null;
out.i_lon = asked.length ? asked[0].placeLon : null;
out.i_b64 = aiPhotoB64;
out.i_geo = geoCalls;
out.i_rc = rcCalls.length;
JSON.stringify(out);
'''

ctx = quickjs.Context()
ctx.eval(HARNESS + '\nvar AI_MAP_INSTRUCTION = "MAPINSTR";\n'
         + func_src(html, 'mapEmbedUrl') + '\n' + func_src(html, 'mapOpenUrl') + '\n'
         + map_block + '\n' + prompt_fn + '\n' + album_block + '\n' + TESTS_A)
got = json.loads(ctx.eval(TESTS_B))

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-22s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-22s %s' % (name, detail))


print('album v124 검사 —', path)

p1 = got.get('p1') or ''
p2 = got.get('p2') or ''
p3 = got.get('p3') or ''

# ①
check('p1_first', got.get('p1_first', -1) >= 0, "'경상남도 창원시에서 찍은 사진이군요.'")
check('p1_first_at', got.get('p1_first_at', -1) >= 0, '첫 문장으로 못박는다')
check('p1_area', got.get('p1_area', -1) >= 0, '지역 3~5문장')
check('p1_photo', got.get('p1_photo', -1) >= 0, '사진 1~2문장')
check('p1_latlon', got.get('p1_latlon') is True, '좌표 문장 유지')
check('p1_map', got.get('p1_map', -1) >= 0, '[MAP: 좌표]')
check('p1_need_check', got.get('p1_need_check', -1) >= 0, "'확인 필요' 지시")
check('p1_no_old8', got.get('p1_no_old8', -1) < 0, '지역을 알면 8문장 지시는 쓰지 않는다')

# ②
check('p2_first', got.get('p2_first', -1) >= 0, '좌표만: 근처에서 찍은 사진이군요')
check('p2_lat', got.get('p2_lat', -1) >= 0, '위도·경도 표기')
check('p2_map', got.get('p2_map', -1) >= 0, '[MAP: 좌표]')

# ③
check('p3_no_first', got.get('p3_no_first', -1) < 0, '위치를 모르면 첫 문장 지시 없음')
check('p3_no_lat', got.get('p3_no_lat', -1) < 0, "좌표 없으면 'latitude' 없음")
check('p3_old8', got.get('p3_old8', -1) >= 0, '기존 8문장 안내 유지')
check('p3_map_instr', got.get('p3_map_instr', -1) >= 0, '지도 지시(검색어) 유지')

# ④
check('food_has', got.get('food_has', -1) >= 0, '음식 갈래')
check('food_places', got.get('food_places', -1) >= 0, '맛집 2~3곳')
check('food_not_building', got.get('food_not_building', -1) < 0, '음식일 때 건물 갈래는 빠진다')
check('building_has', got.get('building_has', -1) >= 0, '건물 갈래')
check('building_sights', got.get('building_sights', -1) >= 0, '주변 관광지 2~3곳')
check('building_not_food', got.get('building_not_food', -1) < 0, '건물일 때 음식 갈래는 빠진다')
check('scenery_has', got.get('scenery_has', -1) >= 0, '풍경 갈래')
check('text_has', got.get('text_has', -1) >= 0, '글씨·간판 갈래 — 글자를 읽는다')
check('text_translate', got.get('text_translate', -1) >= 0, '번역 + 지식')
check('text_menu_layout', got.get('text_menu_layout', -1) >= 0, '메뉴는 원문—뜻—설명')
check('text_blurry', got.get('text_blurry', -1) >= 0, '흐린 글자는 추측하지 않는다')
check('menu_alias', got.get('menu_alias') is True, "kind='menu' 도 글씨 갈래")
check('other_has', got.get('other_has', -1) >= 0, '그 밖 = 지역 문화·생활')
check('other_not_scenery', got.get('other_not_scenery', -1) < 0, '그 밖일 때 풍경 갈래는 빠진다')
check('photo_all_food', got.get('photo_all_food', -1) >= 0 and got.get('photo_all_building', -1) >= 0
      and got.get('photo_all_scenery', -1) >= 0 and got.get('photo_all_text', -1) >= 0
      and got.get('photo_all_other', -1) >= 0, '종류를 모르면 다섯 갈래를 다 적는다')
check('photo_menu_items', got.get('photo_menu_items', -1) >= 0, '메뉴 항목 2~4개 지시')

# ⑤
check('map_coords', got.get('map_coords') == '35.22810,128.68110', repr(got.get('map_coords')))
check('map_place', got.get('map_place') == '태국 파타야', repr(got.get('map_place')))
check('map_model', got.get('map_model') == '모델검색어', repr(got.get('map_model')))
check('map_no_coords', got.get('map_no_coords') == '', repr(got.get('map_no_coords')))
check('map_embed', 'q=35.22810%2C128.68110' in (got.get('map_embed') or '')
      and (got.get('map_embed') or '').startswith('https://maps.google.com/maps?q='), got.get('map_embed'))
check('map_embed_decoded', 'q=35.22810,128.68110' in (got.get('map_embed_decoded') or ''),
      got.get('map_embed_decoded'))
check('map_embed_place', 'q=태국 파타야' in (got.get('map_embed_place') or ''), got.get('map_embed_place'))

# ⑥
g_place = got.get('g_place') or {}
check('g_place', g_place.get('name') == '경상남도 창원시' and g_place.get('from') == 'exif',
      repr(g_place))
check('g_no_rc', got.get('g_no_rc') == 0, '앱 지명이 있으면 인터넷 역지오코딩 안 함 (%r)' % (got.get('g_no_rc'),))
check('g_no_geo', got.get('g_no_geo') == 0, '현재 위치도 묻지 않는다 (%r)' % (got.get('g_no_geo'),))
h_place = got.get('h_place') or {}
check('h_place', h_place.get('name') == 'Daegu, Jung-gu' and h_place.get('from') == 'exif', repr(h_place))
check('h_rc', got.get('h_rc') == [35.8714, 129.0915], repr(got.get('h_rc')))

# ⑦
check('i_asked', got.get('i_asked') == 1, 'askAi %r회' % (got.get('i_asked'),))
check('i_photo', got.get('i_photo') is True and got.get('i_place') == '태국 촌부리(Bang Phra)',
      '사진 모드 + 앱이 찾은 지명 %r' % (got.get('i_place'),))
check('i_from', got.get('i_from') == 'exif', 'placeFrom=%r' % (got.get('i_from'),))
check('i_coords', got.get('i_lat') == 12.9333 and got.get('i_lon') == 100.8833,
      '좌표 %r' % ((got.get('i_lat'), got.get('i_lon')),))
check('i_b64', got.get('i_b64') == 'QUJD', repr(got.get('i_b64')))
check('i_no_rc', got.get('i_rc') == 0, '인터넷 없이도 지명이 붙는다')

# ---------- 소스 ----------
kt = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'),
          encoding='utf-8').read()
check('kt_geocoder', 'import android.location.Geocoder' in kt and 'fun albumPlaceName' in kt,
      'Geocoder 역지오코딩')
check('kt_async33', 'Build.VERSION.SDK_INT >= 33' in kt and 'getFromLocation(lat, lon, 1) {' in kt,
      'API 33+ 비동기 오버로드')
check('kt_emit_place', '"place" to nm?.first' in kt and '"admin" to nm?.second' in kt
      and '"country" to nm?.third,', "'album' 이벤트에 place·admin·country")
check('kt_place_korea', 'adminArea' in kt and 'locality' in kt, '시·도 + 시·군·구')
check('js_reads_place', "place: String(d.place || '').trim()" in album_block, 'JS 가 place 를 받는다')
check('js_place_first', 'aiPlaceAtGps(r.lat, r.lon, r.place)' in album_block, '지명 먼저')
check('js_map_override', 'photoMapQuery(photoCoords, photoPlace, parsed.query)' in html,
      '응답 뒤 지도 검색어를 좌표로')
check('js_map_label', 'paintAiMapBtn(mapQ, photoPlace)' in html, '지명은 버튼에 함께')

print()
if fails:
    print('실패 %d / %d' % (len(fails), checks[0]), fails)
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
