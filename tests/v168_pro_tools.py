# -*- coding: utf-8 -*-
"""v168 PRO 3종 검사 —
  14. 🛂 나라별 전자입국신고서 + 숙소 영문주소 1초 복사 (PRO)
  15. 🚇 내 위치 기준 숙소 가는 막차 카운트다운 (PRO)
  16. ⛈️ 비·스콜 예보 때만 5초 뜨는 투명 유리 배너 → 2km 안 실내 피신처 추천 (PRO)
  + 30일 체험 뒤 자동 잠금 (jbRequirePro) · localStorage + SharedPreferences 저장

  python3 tests/v168_pro_tools.py [index.html 경로]
"""
import os
import re
import sys
import json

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


print('\n[① 정적 — 마크업 · 저장 키 · 공식 링크 · 잠금]')
AI_MK = block('<div class="promodal" id="aiModal"', '<!-- ==== v136 📋 주문표')
PRO_BLK = block("var JB168_LODG_KEY = 'jb168_lodging_v1'", '/* ==== /v168 PRO 3종 ==== */')
ENTRY_MK = block('<div id="entryModal"', '<!-- ==== /v168 🛂 입국신고서 · 숙소복사 ==== -->')
STAY_MK = block('<div id="stayModal"', '<!-- ==== /v174 🏨 숙소 · 항공권 ==== -->')
LT_MK = block('<div id="lastTrainModal"', '<!-- ==== /v168 🚇 숙소 막차 ==== -->')
IND_MK = block('<div id="indoorModal"', '<!-- ==== /v168 ⛈️ 비 올 때 실내 ==== -->')
RAIN_MK = block('<button type="button" id="rainGlassBanner"', '</button>')

check('pro_block', len(PRO_BLK) > 5000, 'v168 PRO 스크립트 블록')
check('mk_entry_btn', 'id="hubEntryBtn"' in AI_MK and '🛂 입국심사' in AI_MK
      and 'class="p168pro">PRO' in AI_MK, '여행 비서 🛂 입국심사 PRO (v174)')
check('mk_lasttrain_btn', 'id="hubLastTrainBtn"' in AI_MK and '🚇 숙소 막차' in AI_MK, '여행 비서 🚇 숙소 막차 PRO')
check('no_permanent_indoor_btn', 'id="hubIndoorBtn"' not in AI_MK and 'id="hubIndoorBtn"' not in html,
      '⛈️ 비 올 때 실내 상시 버튼 없음 (유리 배너만)')
check('mk_entry_modal', 'id="entryModal"' in html and 'class="p168modal" hidden' in html, '입국신고서 모달')
check('mk_lasttrain_modal', 'id="lastTrainModal"' in html and 'id="ltCountdown"' in html, '숙소 막차 모달')
check('mk_indoor_modal', 'id="indoorModal"' in html and 'id="indoorList"' in html and 'id="indoorFallback"' in html,
      '비 올 때 실내 모달 + Google 폴백')
check('mk_rain_banner', 'id="rainGlassBanner"' in html and 'id="rainGlassBannerTx"' in html
      and '곧 비 예보 · 근처 실내 피신처 보기' in RAIN_MK, '비 예보 5초 유리 배너')
check('css_glass_banner', '#rainGlassBanner{' in CSS and 'backdrop-filter:blur(12px)' in CSS
      and 'transition:opacity .42s' in CSS and 'pointer-events:none' in block('#rainGlassBanner{', '}'),
      '반투명 유리 · 부드러운 페이드')
check('pref_keys', "'jb168_lodging_v1', 'jb168_lt_v1'" in html, 'SharedPreferences 복원 키 목록')
check('pro_modal_list', '🛂 전자입국신고 :' in html and '🚇 숙소 막차' in html and '⛈️ 비 올 때 실내' in html,
      'Pro 요금제 안내 목록 (v174)')

# 14 v176: 입국심사 모달의 '내 숙소 정보 · 복사' 카드는 없어졌다 (📋 복사는 숙소 등록 칸 #v176HotelCopyRow 로 통합)
check('entry_no_dup_card', 'id="vaultCardStayInfo"' not in STAY_MK and '내 숙소 정보 · 복사 <' not in STAY_MK
      and 'id="entrySavedNote"' not in STAY_MK, '중복 숙소 정보·복사 카드 없음 (v176)')
check('entry_no_lodg_fields', all(('id="%s"' % fid) not in ENTRY_MK for fid in
      ['lodgName', 'lodgAddr', 'lodgPhone', 'lodgCheckin', 'lodgCheckout', 'lodgResv', 'entrySaveBtn']),
      '입국심사 모달에 숙소 입력칸 없음')
for cid in ['v176CopyName', 'v176CopyAddr', 'v176CopyPhone', 'v176CopyAll']:
    check('hotel_copy_' + cid, ('id="%s"' % cid) in STAY_MK, cid + ' 숙소 등록 칸 안')

# 14 공식 링크 9개국
ENTRY_URLS = {
    'TH': 'https://tdac.immigration.go.th/',
    'JP': 'https://vjw-lp.digital.go.jp/',
    'TW': 'https://niaspeedy.immigration.gov.tw/webacard/',
    'SG': 'https://eservices.ica.gov.sg/sgarrivalcard/',
    'MY': 'https://imigresen-online.imi.gov.my/mdac/main',
    'PH': 'https://etravel.gov.ph/',
    'ID': 'https://ecd.beakukai.go.id/'.replace('beakukai', 'beacukai'),
    'VN': 'https://evisa.gov.vn/',
    'US': 'https://esta.cbp.dhs.gov/',
}
for cc, url in ENTRY_URLS.items():
    check('entry_link_' + cc, ("cc:'%s'" % cc) in PRO_BLK and ("url:'%s'" % url) in PRO_BLK, url)

# 15 도시 · 카운트다운
for k in ['KR', 'TH', 'JP', 'VN', 'TW', 'SG', 'MY', 'PH', 'ID', 'US', 'EU']:
    check('lt_city_' + k, (k + ':{') in PRO_BLK, k)
check('lt_timer_1s', 'setInterval(ltTick, 1000)' in PRO_BLK, '1초마다 실시간 카운트다운')
check('lt_clock_boundary', 'boundary = 4 * 3600' in PRO_BLK, '새벽 4시 기준 서비스 종료 처리')
check('lt_route', 'travelmode=transit' in PRO_BLK and 'transit_mode=bus' in PRO_BLK and 'transit_mode=subway' in PRO_BLK
      and '🚇 지하철 경로 (구글 지도)' in LT_MK and '🚌 버스 경로 (구글 지도)' in LT_MK, '지하철/버스 경로 버튼 두 개')
check('lt_subway_bus_split', 'id="ltCountdown"' in LT_MK and 'id="ltBusCountdown"' in LT_MK
      and 'id="ltRowSubway"' in LT_MK and 'id="ltRowBus"' in LT_MK and 'bus:\'23' in PRO_BLK, '지하철·버스 두 줄 막차 비교')
check('lt_origin_select', 'id="ltOriginHereBtn"' in LT_MK and 'id="ltOriginPickBtn"' in LT_MK and 'id="ltOriginInput"' in LT_MK
      and 'function ltOriginSearch(' in PRO_BLK and 'ltGetOrigin' in PRO_BLK, '출발지 기본 GPS · 직접 입력 선택')
check('lt_taxi', 'id="ltTaxiBtn"' in LT_MK and 'taxiOpen(ltCc)' in PRO_BLK, '🚕 택시 호출로 이동')

# 16 Overpass · 비 예보 감지 · 5초
check('indoor_overpass', 'https://overpass-api.de/api/interpreter' in PRO_BLK
      and 'around:\' + r + \',\'' in PRO_BLK and 'var ll = Number(lat).toFixed(6)' in PRO_BLK
      and '"amenity"="cafe"' in PRO_BLK and '"shop"="mall"' in PRO_BLK
      and '"shop"="department_store"' in PRO_BLK and '"tourism"="museum"' in PRO_BLK and 'r = 2000' in PRO_BLK,
      'Overpass 반경 2km · cafe/mall/department_store/museum')
check('indoor_sorted10', 'items.sort(function(a, b){ return a.dist - b.dist; })' in PRO_BLK
      and 'items.slice(0, 10)' in PRO_BLK, '거리순 최대 10곳')
check('indoor_fallback', 'www.google.com/maps/search/?api=1&query=' in PRO_BLK, '실패 시 Google Maps 폴백')
check('indoor_maps_dir', 'www.google.com/maps/dir/?api=1&destination=' in PRO_BLK, '카드 누르면 지도 길찾기')
check('rain_threshold', 'Number(probs[k] || 0) >= 50' in PRO_BLK and 'k < start + 2' in PRO_BLK
      and 'v168RainCode(hcodes[k])' in PRO_BLK, '현재 + 1~2시간 강수확률 50% 이상/비 코드')
check('rain_5s_autohide', 'rainBannerShow(5000)' in PRO_BLK and 'setTimeout(function(){' in PRO_BLK
      and '}, dur);' in PRO_BLK and '460' in PRO_BLK, '5초 뒤 자동으로 부드럽게 사라짐')
check('rain_banner_click', "v168El('rainGlassBanner')" in PRO_BLK and 'rainBannerHide(); try{ indoorOpen();' in PRO_BLK,
      '배너 탭 → 실내 피신처 모달')
check('weather_indoor_button_rain_only', 'id="weatherIndoorBtn" hidden' in html
      and 'weatherIndoorBtn' in func_src(html, 'v163WxPaint') and '_rainy' in func_src(html, 'v163WxPaint')
      and "_rainy = true" in func_src(html, 'v163WxPaint'), '날씨 위젯 보조 버튼은 비 예보 때만')
check('rain_check_on_open', 'rainBannerCheckAndShow' in func_src(html, 'openAiModal')
      and 'setTimeout(function(){ try{ rainBannerCheckAndShow();' in html, '앱 시작·여행 비서 열 때 자동 확인')

# 잠금 게이트
check('gate_entry', "jbRequirePro('entry')" in func_src(html, 'entryOpen'), 'entryOpen → jbRequirePro')
check('gate_lasttrain', "jbRequirePro('lasttrain')" in func_src(html, 'ltOpen'), 'ltOpen → jbRequirePro')
check('gate_indoor', "jbRequirePro('indoor')" in func_src(html, 'indoorOpen'), 'indoorOpen → jbRequirePro')

print('\n[② 실행 검사 (quickjs)]')
HARNESS = r'''
function noop(){}
var __els = {}, __toasts = [], __opened = [], __copied = [], __prefs = [], __proCalls = [], __taxiCalls = [];
var __timers = [], __tid = 1;
function mkEl(id){
  var e = { id:id, textContent:'', innerHTML:'', hidden:false, value:'', style:{}, offsetWidth:10,
    _cls:{}, _listeners:{},
    classList:{ add:function(c){ e._cls[c]=1; }, remove:function(c){ delete e._cls[c]; }, contains:function(c){ return !!e._cls[c]; } },
    addEventListener:function(t, fn){ (e._listeners[t] = e._listeners[t] || []).push(fn); },
    getAttribute:function(k){ return (e._attrs && e._attrs[k] != null) ? e._attrs[k] : null; },
    setAttribute:function(k, v){ e._attrs = e._attrs || {}; e._attrs[k] = String(v); },
    parentNode:null };
  __els[id] = e; return e;
}
var __hiddenDefault = ['entryModal','lastTrainModal','indoorModal','rainGlassBanner','indoorFallback','weatherIndoorBtn','aiGlassBanner'];
['hubEntryBtn','hubLastTrainBtn','entryCloseTop','entryCloseBtn','entryModal','entryCountries','entryLinkBtn',
 'entryTip','entryTitle',
 'ltCloseTop','ltCloseBtn','lastTrainModal','ltStayInfo','ltCitySel','ltCustomTime','ltBusCustomTime',
 'ltBusCountdown','ltBusSub','ltSubBase','ltBusBase','ltHint',
 'ltOriginHereBtn','ltOriginPickBtn','ltOriginFindRow','ltOriginInput','ltOriginSearchBtn','ltOriginInfo','ltOriginNote',
 'ltSubwayBtn','ltBusBtn','ltAlarmToggle','ltAlarmInfo','ltAlarmNote','ltCustomLabel','ltBusCustomLabel',
 'ltTaxiBtn','ltPlaceNote','ltCountdown','ltSub','ltTravel','ltCityNote','ltTitle',
 'indoorCloseTop','indoorCloseBtn','indoorModal','indoorRefreshBtn','indoorWx','indoorWxSub','indoorList',
 'indoorFallback','indoorNote','indoorTitle','weatherIndoorBtn','rainGlassBanner','rainGlassBannerTx',
 'aiGlassBanner','aiGlassBannerTx','photoBox','liveFullModal','photoFullModal','menuFullModal'
].forEach(function(id){ var e = mkEl(id); if(__hiddenDefault.indexOf(id) >= 0) e.hidden = true; });
function $(id){ return __els[id] || null; }
var document = { getElementById:function(id){ return __els[id] || null; },
  body:{ classList:{ add:function(){}, remove:function(){} } }, createElement:function(){ return mkEl('tmp'); } };
function v168El(id){ return document.getElementById(id); }
var window = {};
var navigator = { geolocation:null };
function toast(m){ __toasts.push(String(m)); return String(m); }
var __ls = {};
var localStorage = { getItem:function(k){ return Object.prototype.hasOwnProperty.call(__ls, k) ? __ls[k] : null; },
  setItem:function(k, v){ __ls[k] = String(v); }, removeItem:function(k){ delete __ls[k]; } };
function aiPrefNative(k, v){ __prefs.push([k, v]); return true; }
var __gate = { allow:true };
function jbRequirePro(f){ __proCalls.push(String(f)); return __gate.allow; }
function v157MuteSpeech(){ return true; }
function copyToClipboard(v){ __copied.push(String(v)); return true; }
function v163Open(u){ __opened.push(String(u)); return true; }
function taxiOpen(cc){ __taxiCalls.push(String(cc)); return true; }
var __origin = { lat:13.7563, lon:100.5018, src:'gps' };
function jbTaxiOrigin(cb){ cb(__origin); }
var __geo = { 'Suvarnabhumi Airport': { lat:13.6811, lon:100.7473, name:'Suvarnabhumi Airport' } };
function jbTaxiGeocode(q, cb){ cb(__geo[q] || null); }
function jbHaversineM(a, b, c, d){
  var R = 6371000, p = Math.PI / 180;
  var dLat = (c - a) * p, dLon = (d - b) * p;
  var x = Math.sin(dLat/2)*Math.sin(dLat/2) + Math.cos(a*p)*Math.cos(c*p)*Math.sin(dLon/2)*Math.sin(dLon/2);
  return 2 * R * Math.atan2(Math.sqrt(x), Math.sqrt(1 - x));
}
function jbDistText(m){ m = Number(m); if(!isFinite(m)) return '--'; return m < 1000 ? (Math.round(m) + 'm') : ((m/1000).toFixed(1) + 'km'); }
function v163Cc(){ return 'TH'; }
var wxCc = '';
var HUB_CAPITALS = { TH:{ lat:13.7563, lon:100.5018, ko:'방콕', en:'Bangkok', flag:'🇹🇭' } };
var __fakeTime = '23:00:00';
var Intl = { DateTimeFormat:function(){ return { formatToParts:function(){ var p = __fakeTime.split(':');
  return [{ type:'hour', value:p[0] }, { type:'minute', value:p[1] }, { type:'second', value:p[2] }]; } }; } };
function setTimeout(fn, ms){ __timers.push({ id:__tid, fn:fn, ms:Number(ms), type:'timeout', done:false }); return __tid++; }
function clearTimeout(id){ for(var i=0;i<__timers.length;i++) if(__timers[i].id===id) __timers[i].done=true; }
function setInterval(fn, ms){ __timers.push({ id:__tid, fn:fn, ms:Number(ms), type:'interval', done:false }); return __tid++; }
function clearInterval(id){ for(var i=0;i<__timers.length;i++) if(__timers[i].id===id) __timers[i].done=true; }
function __fireMs(ms){ var list = __timers.slice(); for(var i=0;i<list.length;i++){ var t=list[i]; if(!t.done && t.type==='timeout' && t.ms===ms){ t.done=true; t.fn(); } } }
function mkChain(v, err){
  return {
    then:function(f){ if(err) return mkChain(null, err); try{ var r = f(v); if(r && r.then) return r; return mkChain(r, null); }catch(e){ return mkChain(null, e); } },
    catch:function(f){ if(!err) return mkChain(v, null); try{ var r = f(err); return mkChain(r, null); }catch(e){ return mkChain(null, e); } }
  };
}
var __fetches = [], __fetchData = function(){ return null; };
function fetch(u, opts){ __fetches.push({ url:String(u), method:opts && opts.method, body:opts && opts.body }); var d = __fetchData(String(u), opts);
  if(d === null) return mkChain(null, new Error('fail'));
  return mkChain({ ok:true, status:200, json:function(){ return d; } }, null); }
function E(id){ return __els[id]; }
var out = {};
'''


TEST_JS = r'''
/* ---- ① 입국신고서 · 숙소복사 ---- */
__gate.allow = true;
out.entry_open = entryOpen();
out.entry_modal = E('entryModal').hidden === false;
/* v176: 숙소 · 항공권 카드가 저장한 숙소(jb168_lodging_v1)를, 입력 칸이 없는 입국심사 모달이 지우지 않는다 */
v168LodgingSave({ name:'Grande Centre Point Sukhumvit 55', addr:'300 Sukhumvit Rd, Khlong Tan, Bangkok',
                  phone:'+66 2 123 4567', checkin:'2027-03-10', checkout:'2027-03-14', resv:'ABC12345' });
var keep0 = JSON.parse(localStorage.getItem('jb168_lodging_v1'));
out.entry_saved = entrySaveForm(true);
out.lodg_ls = JSON.parse(localStorage.getItem('jb168_lodging_v1'));
out.prefs_has = __prefs.length > 0 && __prefs[__prefs.length - 1][0] === 'jb168_lodging_v1';
out.lodg_kept = out.lodg_ls.name === keep0.name && out.lodg_ls.addr === keep0.addr
  && out.lodg_ls.phone === keep0.phone && out.lodg_ls.resv === keep0.resv;
entryClose();
out.lodg_after_close = JSON.parse(localStorage.getItem('jb168_lodging_v1')).addr === keep0.addr;
entryCc = 'JP'; entryCountryPaint();
out.entry_countries_html = E('entryCountries').innerHTML;
out.entry_tip = E('entryTip').textContent;
entryOpenLink('JP');
out.opened_url = __opened[__opened.length - 1];
out.country_count = ENTRY_COUNTRIES.length;
/* v176: 입력 칸이 없어진 뒤에도 좌표·주소를 담은 저장값이 그대로 살아 있다 (숙소 막차가 쓰는 값) */
var d0 = JSON.parse(localStorage.getItem('jb168_lodging_v1')); d0.lat = 13.7; d0.lon = 100.6; v168LodgingSave(d0);
var d1 = entrySaveForm(true);
out.keep_coord = d1.lat === 13.7 && d1.lon === 100.6;
out.changed_no_coord = d1.addr === d0.addr;
/* 잠금 */
E('entryModal').hidden = true; __gate.allow = false;
out.entry_blocked = entryOpen();
out.entry_blocked_modal = E('entryModal').hidden;
out.entry_blocked_call = __proCalls[__proCalls.length - 1];
__gate.allow = true;

/* ---- ② 숙소 막차 ---- */
ltCc = 'TH';
E('ltCitySel').value = 'TH';
__fakeTime = '23:00:00';
out.remain_2300 = ltRemainSec();
out.fmt_3600 = ltFmtRemain(ltRemainSec());
__fakeTime = '23:20:00';
out.fmt_40 = ltFmtRemain(ltRemainSec());
__fakeTime = '00:30:00';
out.fmt_after = ltFmtRemain(ltRemainSec());
__fakeTime = '23:00:00';
E('ltCustomTime').value = '23:30';
out.remain_custom = ltRemainSec();
E('ltCustomTime').value = '';
/* 저장된 숙소 좌표로 거리·이동시간 — v179: 숙소 막차는 오늘의 숙소(jb168_lodging_v1) 자동 */
var dl = JSON.parse(localStorage.getItem('jb168_lodging_v1'));
dl.addr = 'Hotel A'; dl.name = 'Hotel A'; dl.lat = 13.75; dl.lon = 100.5; v168LodgingSave(dl);
out.lt_open = ltOpen();
out.lt_modal = E('lastTrainModal').hidden === false;
out.lt_countdown = E('ltCountdown').textContent;
out.lt_travel = E('ltTravel').textContent;
out.lt_sub = E('ltSub').textContent;
out.lt_route = ltRouteUrl();
out.lt_place_note = E('ltPlaceNote').textContent;
out.lt_stay_html = E('ltStayInfo').innerHTML;
ltClose();
out.lt_closed = E('lastTrainModal').hidden;
/* 잠금 */
__gate.allow = false;
out.lt_blocked = ltOpen();
out.lt_blocked_call = __proCalls[__proCalls.length - 1];
__gate.allow = true;

/* ---- ③ 비 올 때 실내 + 유리 배너 ---- */
__origin = { lat:13.7563, lon:100.5018, src:'gps' };
__fetchData = function(u){
  if(u.indexOf('api.open-meteo.com') >= 0) return { current:{ time:'2026-12-16T14:00', precipitation:2.1, rain:2.1, showers:0, weather_code:61, temperature_2m:29 },
    hourly:{ time:['2026-12-16T13:00','2026-12-16T14:00','2026-12-16T15:00','2026-12-16T16:00'], precipitation_probability:[40,80,70,60], weather_code:[3,61,80,80] } };
  if(u.indexOf('overpass-api.de') >= 0) return { elements:[
    { lat:13.7600, lon:100.5050, tags:{ name:'Mall A', shop:'mall' } },
    { lat:13.7570, lon:100.5020, tags:{ name:'Cafe B', amenity:'cafe' } },
    { lat:13.7572, lon:100.5022, tags:{ name:'Cafe B2', amenity:'cafe' } },
    { lat:13.9000, lon:100.6000, tags:{ name:'Far Cafe', amenity:'cafe' } }
  ] };
  return null;
};
out.indoor_open = indoorOpen();
out.indoor_modal = E('indoorModal').hidden === false;
out.indoor_wx = E('indoorWx').textContent;
out.indoor_list = E('indoorList').innerHTML;
out.indoor_note = E('indoorNote').textContent;
out.indoor_fallback_hidden_on_ok = E('indoorFallback').hidden;
out.overpass_fetch = __fetches[__fetches.length - 1];
out.overpass_query = indoorOverpassQuery(13.7563, 100.5018);
/* 실패 시 Google Maps 폴백 */
var savedFd = __fetchData; __fetchData = function(){ return null; };
indoorRun();
out.indoor_fb_hidden = E('indoorFallback').hidden;
out.indoor_fb_note = E('indoorNote').textContent;
out.indoor_fb_url = indoorFallbackUrl;
__fetchData = savedFd;
indoorClose();
out.indoor_closed = E('indoorModal').hidden;
/* 잠금 */
__gate.allow = false;
out.indoor_blocked = indoorOpen();
out.indoor_blocked_call = __proCalls[__proCalls.length - 1];
__gate.allow = true;

/* 비 예보 감지: 다음 시간 강수확률 60% */
__fetchData = function(u){ return { current:{ time:'2026-12-16T14:00', precipitation:0, rain:0, showers:0, weather_code:3 },
  hourly:{ time:['2026-12-16T14:00','2026-12-16T15:00','2026-12-16T16:00'], precipitation_probability:[10,60,20], weather_code:[3,61,3] } }; };
var rainy = null;
v168RainCheck(function(v){ rainy = v; });
out.rain_detect_prob = rainy;
/* 비 코드 없음 + 확률 낮음 → false */
__fetchData = function(u){ return { current:{ time:'2026-12-16T14:00', precipitation:0, rain:0, showers:0, weather_code:3 },
  hourly:{ time:['2026-12-16T14:00','2026-12-16T15:00','2026-12-16T16:00'], precipitation_probability:[10,20,30], weather_code:[3,3,2] } }; };
var rainy2 = null; v168RainCheck(function(v){ rainy2 = v; });
out.rain_detect_dry = rainy2;
/* 배너 5초 뒤 사라짐 */
out.banner_show = rainBannerShow(5000);
var rb = E('rainGlassBanner');
out.banner_on = rb.hidden === false && rb.classList.contains('on');
__fireMs(5000);
out.banner_fade = rb.classList.contains('on');
out.banner_still_visible_while_fading = rb.hidden;
__fireMs(460);
out.banner_hidden = rb.hidden;
/* 배너 탭 */
rb.addEventListener('click', function(){});
out.banner_click_ok = true;
JSON.stringify(out);
'''

ctx = quickjs.Context()
ctx.eval(HARNESS + '\n' + PRO_BLK + '\n' + TEST_JS)
res = json.loads(ctx.eval('JSON.stringify(out)'))

check('run_entry_open', res['entry_open'] is True and res['entry_modal'] is True, 'entryOpen 열림')
dd = res['lodg_ls']
check('run_entry_save', res['entry_saved'] and dd['name'] == 'Grande Centre Point Sukhumvit 55'
      and dd['addr'] == '300 Sukhumvit Rd, Khlong Tan, Bangkok' and dd['phone'] == '+66 2 123 4567'
      and dd['checkin'] == '2027-03-10' and dd['checkout'] == '2027-03-14' and dd['resv'] == 'ABC12345',
      '숙소 6필드 저장')
check('run_entry_persist', res['prefs_has'] is True, 'localStorage + SharedPreferences(jb168_lodging_v1)')
check('run_entry_countries', res['country_count'] == 9 and res['entry_countries_html'].count('data-cc=') == 9
      and 'TDAC' in res['entry_countries_html'] and 'Visit Japan' in res['entry_tip'], '9개국 · 팁 갱신')
check('run_entry_link', res['opened_url'] == 'https://vjw-lp.digital.go.jp/', res['opened_url'])
check('run_entry_coord', res['keep_coord'] is True and res['changed_no_coord'] is True,
      '좌표·주소 저장값 그대로 (v176 입력 칸 없음)')
check('run_entry_gate', res['entry_blocked'] is False and res['entry_blocked_modal'] is True
      and res['entry_blocked_call'] == 'entry', '30일 뒤 PRO 잠금')

check('run_lt_remain', res['remain_2300'] == 3600 and res['fmt_3600'] == '막차까지 1시간 남음'
      and res['fmt_40'] == '막차까지 40분 남음' and res['fmt_after'] == '막차 종료 · 택시 이용 추천'
      and res['remain_custom'] == 1800, '카운트다운 계산 · 표시')
check('run_lt_open', res['lt_open'] is True and res['lt_modal'] is True
      and '막차까지' in res['lt_countdown'] and res['lt_closed'] is True, '숙소 막차 모달')
check('run_lt_travel', '직선' in res['lt_travel'] and '대중교통 약' in res['lt_travel']
      and 'Hotel A' in res['lt_place_note'], res['lt_travel'])
# v179: 숙소 막차 목적지 = 오늘의 숙소 자동 · 수동 입력/현재 위치를 숙소로 버튼 없음
check('lt_v179_no_manual_ui', 'id="ltUseHereBtn"' not in LT_MK and 'id="ltPlace"' not in LT_MK
      and 'id="ltSavePlaceBtn"' not in LT_MK and 'id="ltGeoBtn"' not in LT_MK
      and 'id="ltStayInfo"' in LT_MK, '수동 숙소 입력·현재 위치를 숙소로 버튼 제거 · 오늘의 숙소 카드')
check('run_lt_stay_auto', 'Hotel A' in res['lt_stay_html'], res['lt_stay_html'][:80])
check('run_lt_route', 'travelmode=transit' in res['lt_route'] and 'origin=13.75630,100.50180' in res['lt_route']
      and 'destination=13.75000,100.50000' in res['lt_route'], res['lt_route'])
check('run_lt_gate', res['lt_blocked'] is False and res['lt_blocked_call'] == 'lasttrain', '30일 뒤 PRO 잠금')

check('run_indoor_wx', '비' in res['indoor_wx'] and '강수확률 80%' in res['indoor_wx'], res['indoor_wx'])
check('run_indoor_list', 'Cafe B' in res['indoor_list'] and 'Mall A' in res['indoor_list']
      and 'Far Cafe' not in res['indoor_list'] and res['indoor_list'].index('Cafe B') < res['indoor_list'].index('Mall A')
      and res['indoor_list'].count('p168indrow') == 3, '2km 안 거리순 카드')
check('run_indoor_query', 'around:2000,13.756300,100.501800' in res['overpass_query']
      and '"shop"="mall"' in res['overpass_query'] and '"tourism"="museum"' in res['overpass_query']
      and res['overpass_fetch']['method'] == 'POST' and 'data=' in res['overpass_fetch']['body'],
      'Overpass POST 2km 쿼리')
check('run_indoor_ok_note', '반경 2km' in res['indoor_note'] and res['indoor_fallback_hidden_on_ok'] is True,
      res['indoor_note'])
check('run_indoor_fallback', res['indoor_fb_hidden'] is False and 'Google Maps' in res['indoor_fb_note']
      and 'google.com/maps/search' in res['indoor_fb_url'], res['indoor_fb_note'])
check('run_indoor_gate', res['indoor_blocked'] is False and res['indoor_blocked_call'] == 'indoor', '30일 뒤 PRO 잠금')

check('run_rain_detect', res['rain_detect_prob'] is True and res['rain_detect_dry'] is False,
      '1~2시간 내 50%↑/비 코드만 감지')
check('run_banner_show', res['banner_show'] is True and res['banner_on'] is True, '배너 표시')
check('run_banner_hide', res['banner_fade'] is False and res['banner_still_visible_while_fading'] is False
      and res['banner_hidden'] is True, '5초 뒤 페이드아웃 → 숨김')

print('\n[③ 문법 · 동기화]')
src_js = re.findall(r'<script>(.*?)</script>', html, re.S)
ok = True
for i, js in enumerate(src_js):
    try:
        esprima.parseScript(js)
    except Exception as e:
        ok = False
        print('   esprima block', i, e)
check('esprima', ok, '스크립트 문법 통과 (%d블록)' % len(src_js))
check('same_asset', open(ASSETS, 'rb').read() == open(path, 'rb').read(), 'index.html == assets/index.html')

print('\n%d개 검사 · 실패 %d%s' % (checks[0], len(fails), (' — ' + ', '.join(fails)) if fails else ''))
if fails:
    sys.exit(1)
