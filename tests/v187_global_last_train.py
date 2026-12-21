# -*- coding: utf-8 -*-
"""v187 검사 — 🌍 글로벌 막차: 같은 도시(🚇 지하철·🚌 시내버스) / 다른 도시(🚆 기차·🚌 시외버스) 자동 판단

준 요청(2026-12-17 17:21 KST)
  "막차가 내 생각과는 달라. 내가 부산에 숙소를 잡고 대구에서 놀다가 막차시간을 확인해 보니
   어떻게 가야 하는 문제를 모르겠어. 버스 기차를 중심으로 하고 같은 도시나 지하철이 있으면
   지하철까지 안내해 주고 택시도 뜨면 좋겠는데 시외버스랑 기차 정보도 불러올 수 있어?"
  "한국에서만 쓰는 게 아니니까 각 나라 버스 기차 지하철 정보가 나와야 하는데 불가능 하겠지?"
  → "응, 좋아!" 뒤 v187 로 진행

  ① 지금 위치 ↔ 오늘의 숙소 직선 거리(Haversine)로 같은 도시(25km 미만) / 다른 도시(25km 이상) 자동 판단
     · 같은 도시 = 🚇 지하철 · 🚌 버스 경로(구글 지도) + 🚕 택시 (+ 한국은 🗺️ 네이버 지도 대중교통)
     · 다른 도시 = "기차 · 시외버스 막차 확인 필요" 카드 + 🚆 구글 지도 대중교통(전 세계)
                   + 나라별 기차·시외버스 시간표·예매 + 🚕 택시(숙소 목적지 미리 채움)
     · 거리를 모르면 두 갈래를 모두 보여 주고 숙소·위치 설정을 안내
  ② 장거리에서는 도시 평균 막차 시각을 쓰지 않는다 — 직접 지정한 시각으로 카운트다운·알림
  ③ 7개 국어 · 라이트/다크 · versionCode 187 / versionName 1.8.7 · assets 동일

  python3 tests/v187_global_last_train.py [index.html 경로]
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
GRADLE = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')

fails = []
checks = [0]
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-40s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-40s %s' % (name, detail))


def block(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i)
    if j < 0:
        return src[i:]
    return src[i:j + len(b)]


def cut(a, b, src=None):
    src = html if src is None else src
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i)
    return src[i:j] if j >= 0 else src[i:]


LT_MK = block('<div id="lastTrainModal"', '<!-- ==== /v168 🚇 숙소 막차 ==== -->')
LT_JS = cut('  /* ---- 15 🚇 숙소 막차 카운트다운 ---- */', '  /* ---- 16 ⛈️ 비 올 때 실내 피신처')
V187 = block('  /* ==== v187 🌍 글로벌 막차', '  /* ==== /v187 🌍 글로벌 막차 ==== */')
CSS187 = block('  /* ==== v187 css', '  /* ==== /v187 css ==== */')
DICT_PART = cut('var V160_T = {', '  };\n  var V160_LANGS')

print('v187 글로벌 막차 검사 —', path)

# ======================================================================
# ① 마크업 — 같은 도시 / 다른 도시 두 갈래
# ======================================================================
print('\n[① 마크업]')
for i in ['ltKindCard', 'ltKindBadge', 'ltKindNote', 'ltKindEst', 'ltProvBox',
          'ltSameBox', 'ltSubwayBtn', 'ltBusBtn', 'ltInterBox', 'ltInterBtn', 'ltTaxiBtn',
          'ltSubName', 'ltBusName']:
    check('id ' + i, ('id="%s"' % i) in LT_MK)
check('이동 종류 카드는 출발지 카드 뒤', LT_MK.find('id="ltOriginCard"') < LT_MK.find('id="ltKindCard"') < LT_MK.find('id="ltTransitCard"'))
check('같은 도시 갈래 = 지하철 + 버스', LT_MK.find('id="ltSameBox"') < LT_MK.find('id="ltSubwayBtn"') < LT_MK.find('id="ltBusBtn"') < LT_MK.find('</div>', LT_MK.find('id="ltBusBtn"')))
check('다른 도시 갈래 = 기차·시외버스 버튼', 'id="ltInterBox"' in LT_MK and 'id="ltInterBtn"' in LT_MK)
check('다른 도시 갈래는 처음엔 숨김', re.search(r'<div id="ltInterBox" hidden>', LT_MK) is not None)
check('택시 버튼은 맨 아래 공통', LT_MK.rfind('id="ltTaxiBtn"') > LT_MK.find('id="ltInterBox"'))
check('나라별 예매처 칸', 'id="ltProvBox"' in LT_MK)
check('이동 종류 카드 처음엔 숨김', re.search(r'<div class="p168card" id="ltKindCard" hidden>', LT_MK) is not None)
check('v179 지하철/버스 막차 줄은 그대로', 'id="ltCountdown"' in LT_MK and 'id="ltBusCountdown"' in LT_MK)

# ======================================================================
# ② CSS — 배지 3가지 · 예매처 버튼
# ======================================================================
print('\n[② CSS]')
check('배지 css', '.ltkind_badge' in CSS187 and '.ltkind_badge.inter' in CSS187 and '.ltkind_badge.same' in CSS187)
check('다크 모드 배지', 'html[data-theme="dark"] .ltkind_badge.same' in CSS187
      and 'html[data-theme="dark"] .ltkind_badge.inter' in CSS187)
check('예매처 버튼 css', '.ltprovbtn' in CSS187 and '.ltprov_head' in CSS187)
check('기차 버튼 색', '.ltinterbtn' in CSS187)
check('높이 44px 이상', 'min-height:48px' in CSS187)

# ======================================================================
# ③ 스크립트 — 판단 · 예상 시간 · 나라별 예매처
# ======================================================================
print('\n[③ 스크립트]')
check('25km 기준 상수', 'var LT_INTER_M = 25000;' in V187)
check('ltKindOf 있음', 'function ltKindOf(' in V187)
check('ltInterEstMins 있음', 'function ltInterEstMins(' in V187)
check('ltTravelMinFor 있음', 'function ltTravelMinFor(' in V187)
check('ltDestCc 있음', 'function ltDestCc(' in V187 and 'taxiCountryFromText' in V187)
check('나라 글자 판별은 단어 경계', 'function ltCcFromText(' in V187 and 'function ltCcHasWord(' in V187
      and "'(^|[^a-z0-9])'" in V187)
check('ltProvHTML 있음', 'function ltProvHTML(' in V187 and 'function ltProvList(' in V187)
check('ltPaintKind 있음', 'function ltPaintKind(' in V187)
check('ltNaverUrl 있음', 'function ltNaverUrl(' in V187 and 'map.naver.com/p/directions/' in V187)
for cc, name in [('KR', '코레일 KTX · ITX'), ('KR', '버스타고 시외버스'), ('KR', '코버스 고속버스'),
                 ('JP', 'NAVITIME 乗換案内'), ('TH', '12Go Asia'), ('TW', '대만고속철 THSR'),
                 ('CN', '12306 중국철도'), ('US', 'Amtrak'), ('US', 'Greyhound'),
                 ('EU', 'Omio'), ('EU', 'Trainline'), ('WORLD', 'Omio')]:
    seg = block('    %s:[' % cc, '],', V187, V187.find('var LT_PROVIDERS = {'))
    check('prov %s · %s' % (cc, name), name in seg)
check('네이버 지도는 같은 도시에서도 (same:true)', "'naver', same:true" in V187)
check('같은 도시면 same 만', "if(kind !== 'same') return list;" in V187)
# ltResolve 가 거리로 종류를 정한다
check('거리 → 종류', 'var kind = ltKindOf(dist)' in LT_JS and 'kind:kind' in LT_JS)
# ltPaint 가 장거리에서 도시 평균을 쓰지 않는다
PAINT = cut('  function ltPaint(){', '  function ltTick(){')
check('장거리 카운트다운 대체', 'v187NeedTimeCd' in PAINT and "ltState.kind === 'inter'" in PAINT)
check('장거리 기차/시외버스 소요', 'v187TrainTakes' in PAINT and 'v187CoachTakes' in PAINT)
check('장거리 안내 문구', 'v187CityNoteInter' in PAINT)
check('장거리 여행 줄', 'v187InterTravelFmt' in PAINT)
check('그림에서 이동 종류도 그린다', 'ltPaintKind();' in PAINT)
# 알림 — 장거리는 직접 지정한 시각만
ALARM = cut('  function ltAlarmPlan(){', '  function ltAlarmInfoText(')
check('알림 장거리 = 직접 지정 필요', "why:'needtime'" in ALARM)
check('알림 안내 문구', 'v187AlarmNeedTime' in block('  function ltAlarmInfoText(', '  function ltAlarmSave('))
# 지도 링크 — all 은 transit_mode 없이
check('구글 지도 all 모드', "var bus = (mode === 'bus'), all = (mode === 'all');" in LT_JS and 'if(!all)' in LT_JS)
# 택시 — 숙소를 목적지로 미리 채운다
TAXI = cut('  function ltOpenTaxi(){', '  /* ---- v179 🔔 출발 1시간 전 알림 ---- */')
check('택시 숙소 미리 채움', 'jbTaxi.setLast' in TAXI and 'ltDestCc()' in TAXI)
check('택시 나라 = 숙소 나라', 'taxiOpen(cc)' in TAXI)
# 연결
WIRE = block('  (function ltWire(){', '    try{ ltAlarmResume(); }catch(eR){}')
check('기차 버튼 연결', "v168El('ltInterBtn')" in WIRE and 'ltOpenTransitAll' in WIRE)
check('예매처 버튼 연결', "v168El('ltProvBox')" in WIRE and 'data-url' in WIRE)
check('ltApplyLang 기차 버튼', "txt('ltInterBtn', 'v187InterBtn'" in LT_JS)

# ======================================================================
# ④ 7개 국어
# ======================================================================
print('\n[④ 7개 국어]')
KEYS = ['v187SameCity', 'v187InterCity', 'v187KindUnknown', 'v187SameNote', 'v187InterNote',
        'v187UnknownNote', 'v187InterEstFmt', 'v187TrainName', 'v187SubwayName', 'v187BusName',
        'v187CoachName', 'v187TrainTakes', 'v187CoachTakes', 'v187CheckProvider', 'v187MayMiss',
        'v187NeedTimeCd', 'v187SetTimeTag', 'v187CityNoteInter', 'v187InterTravelFmt', 'v187InterBtn',
        'v187ProvHead', 'v187ProvHeadSame', 'v187ProvTransit', 'v187ProvTrain', 'v187ProvBus', 'v187ProvInter',
        'v187TaxiSame', 'v187TaxiInter', 'v187AlarmNeedTime', 'v187FarNote', 'v187FarSub', 'v187FarTravelFmt']
bad = []
for k in KEYS:
    seg = block('    %s:{' % k, '},', DICT_PART, DICT_PART.find('    %s:{' % k))
    ok = bool(seg) and all((L + ':') in seg for L in LANGS)
    check('i18n ' + k, ok, '7개 국어')
    for L in ('en', 'ja', 'zh', 'th', 'vi', 'es'):
        m = re.search(r"(?:^|\{)%s:'(.*?)'(?=, (?:ko|en|ja|zh|th|vi|es):|\})" % L, seg)
        if m and re.search(r'[가-힣]', m.group(1)):
            bad.append(k + '.' + L)
check('다른 언어에 한국어 없음', not bad, str(bad[:4]))
check('영어도 한 가지 문장', "v187TrainName:{ko:" in DICT_PART and "en:'🚆 Train'" in DICT_PART)

# ======================================================================
# ⑤ 실행 (quickjs) — 판단 · 그리기 · 링크 · 택시
# ======================================================================
print('\n[⑤ 실행 검사]')
HARNESS = r'''
var __els = {}, __attrs = {}, __opened = '', __taxi = null, __taxiLast = null;
function noop(){}
function mkEl(id){
  var e = { id:id, textContent:'', innerHTML:'', hidden:false, className:'', src:'', value:'',
            style:{}, placeholder:'',
            classList:{ _s:{}, add:function(c){ this._s[c]=1; }, remove:function(c){ delete this._s[c]; },
                        contains:function(c){ return !!this._s[c]; } },
            addEventListener:function(t, f){ this['on' + t] = f; },
            setAttribute:function(k, v){ __attrs[id + ':' + k] = String(v); },
            getAttribute:function(k){ return __attrs[id + ':' + k] || ''; },
            appendChild:noop, click:noop };
  __els[id] = e; return e;
}
['lastTrainModal','ltKindCard','ltKindBadge','ltKindNote','ltKindEst','ltProvBox','ltSameBox','ltInterBox',
 'ltSubwayBtn','ltBusBtn','ltInterBtn','ltTaxiBtn','ltSubName','ltBusName','ltCountdown','ltBusCountdown',
 'ltSub','ltBusSub','ltSubBase','ltBusBase','ltCityNote','ltTravel','ltPlaceNote','ltStayInfo',
 'ltOriginInfo','ltOriginNote','ltOriginHereBtn','ltOriginPickBtn','ltOriginFindRow','ltOriginInput',
 'ltOriginSearchBtn','ltCitySel','ltCustomTime','ltBusCustomTime','ltAlarmToggle','ltAlarmInfo',
 'ltAlarmNote','ltHint','ltTitle','ltCloseTop','ltCloseBtn','hubLastTrainBtn','toast'].forEach(mkEl);
function v168El(id){ return __els[id] || null; }
var document = { getElementById:function(id){ return __els[id] || null; },
  body:{ classList:{ add:noop, remove:noop } }, addEventListener:noop, createElement:function(){ return mkEl('tmp' + Math.random()); } };
var localStorage = { _d:{}, getItem:function(k){ return (k in this._d) ? this._d[k] : null; },
  setItem:function(k, v){ this._d[k] = String(v); } };
var window = {};
var navigator = {};
var Notification = undefined;
function setTimeout(){ return 1; } function clearTimeout(){} function setInterval(){ return 1; } function clearInterval(){}
/* ---- 사전 ---- */
function v160T(k, d){ return (d == null) ? String(k) : d; }
function v160F(k, vars, d){ var s = v160T(k, d); for(var n in (vars || {})) s = s.split('{' + n + '}').join(String(vars[n])); return s; }
function v169T(k, d){ return v160T(k, d); }
/* ---- 거리 ---- */
function jbHaversineM(lat1, lon1, lat2, lon2){
  var R = 6371000, rad = Math.PI / 180;
  var dLat = (lat2 - lat1) * rad, dLon = (lon2 - lon1) * rad;
  var a = Math.sin(dLat/2) * Math.sin(dLat/2) + Math.cos(lat1*rad) * Math.cos(lat2*rad) * Math.sin(dLon/2) * Math.sin(dLon/2);
  return 2 * R * Math.asin(Math.min(1, Math.sqrt(a)));
}
function jbDistText(m){ var x = Number(m); if(!isFinite(x)) return ''; return (x < 1000) ? ('약 ' + Math.round(x) + 'm') : ('약 ' + (x/1000).toFixed(1) + 'km'); }
/* ---- 저장 ---- */
var JB168_LT_KEY = 'jb168_lt_v1', JB168_LODG_KEY = 'jb168_lodging_v1';
var __ss = {};
function v168SGet(k, d){ return (k in __ss) ? __ss[k] : d; }
function v168SSet(k, v){ __ss[k] = v; return true; }
function v168LodgingGet(){ return __lodg; }
function v168LodgingSave(d){ __lodg = d; return true; }
var __lodg = {}, __hotel = null;
function v169TodayHotel(){ return __hotel ? { hotel:__hotel, why:'today' } : null; }
function v169ApplyToday(){ return true; }
function v169HotelSave(){ return true; }
function v169DayLabel(){ return ''; }
function v169WhyTag(w){ return String(w || ''); }
function v168Toast(m){ __els.toast.textContent = String(m); }
function v157MuteSpeech(){ return true; }
function jbRequirePro(){ return true; }
function jbTaxiGeocode(q, cb){ cb(__geo); }
var __geo = null;
function jbTaxiOrigin(cb){ cb(__origin); }
var __origin = { lat:35.8617, lon:128.6100, src:'gps' };
/* ---- 나라 알아보기 (v186 taxiCountryFromText 의 한국·일본·태국 부분만 흉내) ---- */
function taxiCountryFromText(txt, opt){
  var t = String(txt == null ? '' : txt), o = opt || {}, loc = String((o.place || '') + ' ' + (o.addr || ''));
  if(/[\u0E00-\u0E7F]/.test(t)) return 'TH';
  if(/[\u3040-\u30FF]/.test(t)) return 'JP';
  if(/[가-힣]/.test(loc)) return 'KR';
  return '';
}
var __geoCc = 'TH';
function taxiGeoRead(){ return __geoCc; }
function taxiNormalizeCc(cc){ var c = String(cc || '').toUpperCase(); return (['KR','JP','TH','VN','TW','CN','PH','SG','US','EU'].indexOf(c) >= 0) ? c : ''; }
/* ---- 열기 ---- */
function v163Open(u){ __opened = String(u); return true; }
function taxiWeb(u){ __opened = String(u); return true; }
function taxiOpen(cc){ __taxi = String(cc); return true; }
window.jbTaxi = { setLast:function(e){ __taxiLast = e; return true; } };
'''

BODY = r'''
var r = {};
function t(k, v){ r[k] = v; }
/* ---- ① 거리로 가른다 ---- */
t('same_short', ltKindOf(3000));
t('same_edge', ltKindOf(24999));
t('inter_edge', ltKindOf(25000));
t('inter_daegu_busan', ltKindOf(jbHaversineM(35.8617, 128.6100, 35.1796, 129.0756)));
t('unknown_null', ltKindOf(null));
t('unknown_zero', ltKindOf(0));
var e1 = ltInterEstMins(104000);
t('est_train', e1.train); t('est_coach', e1.coach);
var e2 = ltInterEstMins(0);
t('est_zero', [e2.train, e2.coach]);
/* ---- ② 같은 도시 ---- */
__hotel = { id:'d2', day:2, name:'부산 호텔', addr:'부산 해운대구 우동 123', lat:35.1796, lon:129.0756 };
ltState = { distM:3000, kind:'same', trainMin:0, coachMin:0, subMin:20, busMin:25, travelMin:20,
            origin:__origin, dest:{ lat:35.8617, lon:128.6100, name:'부산 호텔' }, place:'부산 해운대구 우동 123' };
ltKindKey = '';
ltPaintKind();
t('same_badge', __els.ltKindBadge.textContent);
t('same_badge_cls', __els.ltKindBadge.className);
t('same_box', __els.ltSameBox.hidden);
t('same_inter_box', __els.ltInterBox.hidden);
t('same_subname', __els.ltSubName.textContent);
t('same_busname', __els.ltBusName.textContent);
t('same_taxi', __els.ltTaxiBtn.textContent);
t('same_prov', __els.ltProvBox.innerHTML);
t('same_est_hidden', __els.ltKindEst.hidden);
t('same_note', __els.ltKindNote.textContent);
t('same_destcc', ltDestCc());
/* ---- ③ 다른 도시 (대구 → 부산) ---- */
ltState = { distM:104000, kind:'inter', trainMin:92, coachMin:119, subMin:400, busMin:500, travelMin:92,
            origin:__origin, dest:{ lat:35.1796, lon:129.0756, name:'부산 호텔' }, place:'부산 해운대구 우동 123' };
ltKindKey = '';
ltPaintKind();
t('inter_badge', __els.ltKindBadge.textContent);
t('inter_badge_cls', __els.ltKindBadge.className);
t('inter_box', __els.ltInterBox.hidden);
t('inter_same_box', __els.ltSameBox.hidden);
t('inter_subname', __els.ltSubName.textContent);
t('inter_busname', __els.ltBusName.textContent);
t('inter_taxi', __els.ltTaxiBtn.textContent);
t('inter_prov', __els.ltProvBox.innerHTML);
t('inter_est', __els.ltKindEst.textContent);
t('inter_est_hidden', __els.ltKindEst.hidden);
t('inter_note', __els.ltKindNote.textContent);
/* ---- ④ 거리를 모를 때 ---- */
ltState = null; ltKindKey = '';
ltPaintKind();
t('unk_badge', __els.ltKindBadge.textContent);
t('unk_box', __els.ltSameBox.hidden);
t('unk_inter_box', __els.ltInterBox.hidden);
t('unk_taxi', __els.ltTaxiBtn.textContent);
/* ---- ⑤ 나라별 예매처 ---- */
t('prov_kr', ltProvList('KR', 'inter').map(function(x){ return x.name; }).join('|'));
t('prov_kr_same', ltProvList('KR', 'same').map(function(x){ return x.name; }).join('|'));
t('prov_us', ltProvList('US', 'inter').map(function(x){ return x.name; }).join('|'));
t('prov_eu', ltProvList('EU', 'inter').map(function(x){ return x.name; }).join('|'));
t('prov_world', ltProvList('ZZ', 'inter').map(function(x){ return x.name; }).join('|'));
t('prov_jp_same', ltProvList('JP', 'same').map(function(x){ return x.name; }).join('|'));
/* ---- ⑤-2 숙소 주소 글자로 나라 — Busan 이 USA 가 되면 안 된다 ---- */
t('cc_busan', ltCcFromText('651 Haeundaehaebyeon-ro, U-dong, Haeundae-gu, Busan'));
t('cc_bangkok', ltCcFromText('300 Sukhumvit Rd, Khlong Tan, Bangkok'));
t('cc_usa', ltCcFromText('Seattle, WA, USA'));
t('cc_paris', ltCcFromText('12 Rue de Rivoli, Paris, France'));
t('cc_empty', ltCcFromText(''));
t('cc_kr_ko', ltCcFromText('부산 해운대구 우동 123'));
/* ---- ⑥ 네이버 지도 · 구글 지도 ---- */
ltState = { distM:104000, kind:'inter', trainMin:92, coachMin:119, subMin:1, busMin:1, travelMin:92,
            origin:{ lat:35.8617, lon:128.6100, src:'gps' }, dest:{ lat:35.1796, lon:129.0756, name:'부산 호텔' },
            place:'부산 해운대구 우동 123' };
t('naver', ltNaverUrl());
ltState.dest = { name:'부산 호텔' };
t('naver_search', ltNaverUrl());
ltState = { distM:104000, kind:'inter', trainMin:92, coachMin:119, subMin:1, busMin:1, travelMin:92,
            origin:{ lat:35.8617, lon:128.6100, src:'gps' }, dest:{ lat:35.1796, lon:129.0756, name:'부산 호텔' },
            place:'부산 해운대구 우동 123' };
t('g_all', ltRouteUrl('all'));
t('g_bus', ltRouteUrl('bus'));
t('g_metro', ltRouteUrl('metro'));
/* ---- ⑦ 택시 — 숙소를 목적지로 ---- */
__taxi = null; __taxiLast = null;
ltOpenTaxi();
t('taxi_cc', __taxi);
t('taxi_last', __taxiLast);
/* ---- ⑧ 장거리 카운트다운 · 안내 ---- */
ltState = { distM:104000, kind:'inter', trainMin:92, coachMin:119, subMin:400, busMin:500, travelMin:92,
            origin:{ lat:35.8617, lon:128.6100, src:'gps' }, dest:{ lat:35.1796, lon:129.0756, name:'부산 호텔' },
            place:'부산 해운대구 우동 123' };
ltKindKey = '';
ltPaint();
t('paint_inter_cd', __els.ltCountdown.textContent);
t('paint_inter_cd_cls', __els.ltCountdown.className);
t('paint_inter_sub', __els.ltSub.textContent);
t('paint_inter_bus_sub', __els.ltBusSub.textContent);
t('paint_inter_note', __els.ltCityNote.textContent);
t('paint_inter_travel', __els.ltTravel.textContent);
/* ---- ⑨ 장거리에서 직접 지정하면 카운트다운 ---- */
__els.ltCustomTime.value = '22:30';
__els.ltBusCustomTime.value = '23:00';
ltPaint();
t('paint_custom_cd', __els.ltCountdown.textContent);
t('paint_custom_base', __els.ltSubBase.textContent);
/* ---- ⑩ 같은 도시는 도시 평균 그대로 ---- */
__els.ltCustomTime.value = '';
__els.ltBusCustomTime.value = '';
ltState = { distM:3000, kind:'same', trainMin:0, coachMin:0, subMin:20, busMin:25, travelMin:20,
            origin:{ lat:35.8617, lon:128.6100, src:'gps' }, dest:{ lat:35.8617, lon:128.6050, name:'부산 호텔' },
            place:'부산 해운대구 우동 123' };
ltKindKey = '';
ltPaint();
t('paint_same_cd', __els.ltCountdown.textContent);
t('paint_same_cd_cls', __els.ltCountdown.className);
t('paint_same_base', __els.ltSubBase.textContent);
t('paint_same_sub', __els.ltSub.textContent);
t('paint_same_travel', __els.ltTravel.textContent);
/* ---- ⑪ 장거리 알림은 직접 지정한 시각만 ---- */
ltState = { distM:104000, kind:'inter', trainMin:92, coachMin:119, subMin:400, busMin:500, travelMin:92,
            origin:__origin, dest:{ lat:35.1796, lon:129.0756, name:'부산 호텔' }, place:'부산 해운대구 우동 123' };
t('alarm_needtime', ltAlarmPlan().why);
t('alarm_needtime_text', ltAlarmInfoText({ ok:false, why:'needtime' }, true));
/* ---- ⑫ 예매처 버튼 누르면 그 링크가 열린다 ---- */
ltState = { distM:104000, kind:'inter', trainMin:92, coachMin:119, subMin:1, busMin:1, travelMin:92,
            origin:__origin, dest:{ lat:35.1796, lon:129.0756, name:'부산 호텔' }, place:'부산 해운대구 우동 123' };
ltKindKey = '';
ltPaintKind();
t('open_korail', ltProvOpen('https://www.letskorail.com/'));
t('open_bad', ltProvOpen('javascript:alert(1)'));
t('opened_url', __opened);
/* ---- ⑬ 1,500km 넘는 터무니없는 거리는 예상 시간을 보여 주지 않는다 ---- */
ltState = { distM:16953500, kind:'inter', far:true, trainMin:8517, coachMin:14562, subMin:1, busMin:1, travelMin:8517,
            origin:{ lat:-34.6, lon:-58.4, src:'manual', name:'해운대해수욕장' }, dest:{ lat:35.1587, lon:129.1604, name:'부산 호텔' },
            place:'부산 해운대구 우동 123' };
ltKindKey = '';
ltPaintKind(); ltPaint();
t('far_est_hidden', __els.ltKindEst.hidden);
t('far_note', __els.ltKindNote.textContent);
t('far_sub', __els.ltSub.textContent);
t('far_travel', __els.ltTravel.textContent);
JSON.stringify(r);
'''

JS = '\n'.join([HARNESS, LT_JS, BODY])
try:
    esprima.parseScript(JS)
    res = json.loads(quickjs.Context().eval(JS))
except Exception as exc:  # pragma: no cover
    print('  실행 실패:', exc)
    res = {}

# ① 거리
check('3km = 같은 도시', res.get('same_short') == 'same', res.get('same_short'))
check('24,999m = 같은 도시', res.get('same_edge') == 'same', res.get('same_edge'))
check('25,000m = 다른 도시', res.get('inter_edge') == 'inter', res.get('inter_edge'))
check('대구 → 부산 = 다른 도시', res.get('inter_daegu_busan') == 'inter', res.get('inter_daegu_busan'))
check('거리 없으면 unknown', res.get('unknown_null') == 'unknown' and res.get('unknown_zero') == 'unknown',
      '%s / %s' % (res.get('unknown_null'), res.get('unknown_zero')))
check('104km 기차 92분', res.get('est_train') == 92, res.get('est_train'))
check('104km 시외버스 119분', res.get('est_coach') == 119, res.get('est_coach'))
check('거리 0이면 0분', res.get('est_zero') == [0, 0], res.get('est_zero'))

# ② 같은 도시
print('')
check('같은 도시 배지', '같은 도시' in str(res.get('same_badge')) and '3.0km' in str(res.get('same_badge')), res.get('same_badge'))
check('같은 도시 배지 색', res.get('same_badge_cls') == 'ltkind_badge same', res.get('same_badge_cls'))
check('같은 도시 = 지하철·버스 보임', res.get('same_box') is False and res.get('same_inter_box') is True,
      '%s / %s' % (res.get('same_box'), res.get('same_inter_box')))
check('같은 도시 줄 이름', res.get('same_subname') == '🚇 지하철' and res.get('same_busname') == '🚌 버스',
      '%s / %s' % (res.get('same_subname'), res.get('same_busname')))
check('같은 도시 택시', res.get('same_taxi') == '🚕 택시 부르기', res.get('same_taxi'))
check('같은 도시 = 네이버 지도만', '네이버 지도' in str(res.get('same_prov')) and '코레일' not in str(res.get('same_prov')))
check('같은 도시 예매처 제목 = 시내 길찾기', '같은 도시 대중교통 길찾기' in str(res.get('same_prov')), str(res.get('same_prov'))[:60])
check('다른 도시 예매처 제목', '나라별 기차' in str(res.get('inter_prov')))
check('같은 도시엔 예상 줄 없음', res.get('same_est_hidden') is True)
check('숙소 주소로 나라 = 한국', res.get('same_destcc') == 'KR', res.get('same_destcc'))

# ③ 다른 도시
check('다른 도시 배지', '다른 도시' in str(res.get('inter_badge')) and '104.0km' in str(res.get('inter_badge')),
      str(res.get('inter_badge'))[:80])
check('다른 도시 배지에 기차·시외버스', '기차' in str(res.get('inter_badge')) and '시외버스' in str(res.get('inter_badge')))
check('다른 도시 배지 색', res.get('inter_badge_cls') == 'ltkind_badge inter', res.get('inter_badge_cls'))
check('다른 도시 = 기차 갈래 보임', res.get('inter_box') is False and res.get('inter_same_box') is True,
      '%s / %s' % (res.get('inter_box'), res.get('inter_same_box')))
check('다른 도시 줄 이름', res.get('inter_subname') == '🚆 기차' and res.get('inter_busname') == '🚌 시외버스',
      '%s / %s' % (res.get('inter_subname'), res.get('inter_busname')))
check('다른 도시 택시 = 역·터미널', '역' in str(res.get('inter_taxi')) and '숙소' in str(res.get('inter_taxi')),
      res.get('inter_taxi'))
check('다른 도시 예매처 = 코레일·버스타고·코버스·네이버',
      all(x in str(res.get('inter_prov')) for x in ['코레일', '버스타고', '코버스', '네이버 지도']))
check('예매처 버튼에 링크', 'data-url="https://www.letskorail.com/"' in str(res.get('inter_prov')))
check('다른 도시 예상 소요', '기차 약 92분' in str(res.get('inter_est')) and '시외버스 약 119분' in str(res.get('inter_est')),
      res.get('inter_est'))
check('다른 도시 예상 줄 보임', res.get('inter_est_hidden') is False)
check('다른 도시 안내 문구', '다른 도시' in str(res.get('inter_note')) and '터미널' in str(res.get('inter_note')))

# ④ 거리를 모를 때
check('모를 때 배지', '이동 거리' in str(res.get('unk_badge')), res.get('unk_badge'))
check('모를 때 둘 다 보임', res.get('unk_box') is False and res.get('unk_inter_box') is False,
      '%s / %s' % (res.get('unk_box'), res.get('unk_inter_box')))
check('모를 때 택시도 보임', '택시' in str(res.get('unk_taxi')))

# ⑤ 예매처 목록
check('KR 목록', res.get('prov_kr') == '네이버 지도 대중교통|코레일 KTX · ITX|버스타고 시외버스|코버스 고속버스', res.get('prov_kr'))
check('KR 같은 도시 = 네이버만', res.get('prov_kr_same') == '네이버 지도 대중교통', res.get('prov_kr_same'))
check('US 목록', res.get('prov_us') == 'Amtrak|Greyhound', res.get('prov_us'))
check('EU 목록', res.get('prov_eu') == 'Omio|Trainline', res.get('prov_eu'))
check('모르는 나라 = 12Go·Omio', res.get('prov_world') == '12Go Asia|Omio', res.get('prov_world'))
check('JP 같은 도시 = NAVITIME', res.get('prov_jp_same') == 'NAVITIME 乗換案内', res.get('prov_jp_same'))
check('Busan = 한국 (USA 아님)', res.get('cc_busan') == 'KR', res.get('cc_busan'))
check('Bangkok = 태국', res.get('cc_bangkok') == 'TH', res.get('cc_bangkok'))
check('Seattle USA = 미국', res.get('cc_usa') == 'US', res.get('cc_usa'))
check('Paris = 유럽', res.get('cc_paris') == 'EU', res.get('cc_paris'))
check('빈 글자 = 모름', res.get('cc_empty') == '', res.get('cc_empty'))
check('한글 부산 = 한국', res.get('cc_kr_ko') == 'KR', res.get('cc_kr_ko'))

# ⑥ 링크
check('네이버 길찾기 좌표 순서', str(res.get('naver', '')).startswith(
    'https://map.naver.com/p/directions/128.610000,35.861700,129.075600,35.179600/-/transit'), res.get('naver'))
check('좌표 없으면 네이버 검색', str(res.get('naver_search', '')).startswith('https://map.naver.com/p/search/'), res.get('naver_search'))
check('구글 지도 all = transit_mode 없음', 'travelmode=transit' in str(res.get('g_all')) and 'transit_mode' not in str(res.get('g_all')),
      str(res.get('g_all'))[:110])
check('구글 지도 버스', 'transit_mode=bus' in str(res.get('g_bus')))
check('구글 지도 지하철', 'transit_mode=subway' in str(res.get('g_metro')))
check('구글 지도 좌표', 'origin=35.86170,128.61000' in str(res.get('g_all')) and 'destination=35.17960,129.07560' in str(res.get('g_all')))

# ⑦ 택시
tl = res.get('taxi_last') or {}
check('택시 나라 = 숙소 나라 (KR)', res.get('taxi_cc') == 'KR', res.get('taxi_cc'))
check('택시 목적지 = 숙소 이름', tl.get('place') == '부산 호텔', tl.get('place'))
check('택시 주소 = 숙소 주소', tl.get('addr') == '부산 해운대구 우동 123', tl.get('addr'))

# ⑧ 장거리 그리기
check('장거리 카운트다운 = 직접 넣기 안내', '직접 넣으면' in str(res.get('paint_inter_cd')), res.get('paint_inter_cd'))
check('장거리 안내는 작은 글씨(hint)', res.get('paint_inter_cd_cls') == 'ltmode_cd hint', res.get('paint_inter_cd_cls'))
check('장거리 지하철 줄 = 기차 92분', '기차 약 92분' in str(res.get('paint_inter_sub')), res.get('paint_inter_sub'))
check('장거리 버스 줄 = 시외버스 119분', '시외버스 약 119분' in str(res.get('paint_inter_bus_sub')), res.get('paint_inter_bus_sub'))
check('장거리 안내 = 도시 평균 안 씀', '도시 평균 막차 시각은 쓰지 않아요' in str(res.get('paint_inter_note')),
      str(res.get('paint_inter_note'))[:60])
check('장거리 여행 줄', '기차 약 92분' in str(res.get('paint_inter_travel')) and '시외버스 약 119분' in str(res.get('paint_inter_travel')),
      str(res.get('paint_inter_travel'))[:110])
check('장거리 도시 평균 표시 안 함', '도시 평균' not in str(res.get('paint_inter_cd')))

# ⑨ 직접 지정
check('직접 지정하면 카운트다운', '막차까지' in str(res.get('paint_custom_cd')) or '막차 종료' in str(res.get('paint_custom_cd')),
      res.get('paint_custom_cd'))
check('직접 지정 표시', '직접 지정' in str(res.get('paint_custom_base')), res.get('paint_custom_base'))

# ⑩ 같은 도시 그리기
check('같은 도시는 도시 평균 카운트다운', '도시 평균' not in str(res.get('paint_same_cd')) and '막차' in str(res.get('paint_same_cd')),
      res.get('paint_same_cd'))
check('같은 도시 카운트다운 색 = 보통', res.get('paint_same_cd_cls') == 'ltmode_cd', res.get('paint_same_cd_cls'))
check('같은 도시 = 도시 평균 표시', '도시 평균' in str(res.get('paint_same_base')), res.get('paint_same_base'))
check('같은 도시 지하철 줄', '지하철' in str(res.get('paint_same_sub')) and '도시 평균 막차' in str(res.get('paint_same_sub')),
      str(res.get('paint_same_sub'))[:70])
check('같은 도시 여행 줄', '대중교통' in str(res.get('paint_same_travel')) and '도로' in str(res.get('paint_same_travel')),
      str(res.get('paint_same_travel'))[:70])

# ⑪ 알림
check('장거리 알림 = needtime', res.get('alarm_needtime') == 'needtime', res.get('alarm_needtime'))
check('장거리 알림 안내', '직접 넣어 주세요' in str(res.get('alarm_needtime_text')), res.get('alarm_needtime_text'))

# ⑫ 예매처 열기
check('코레일 링크 열기', res.get('open_korail') is True)
check('이상한 링크는 막는다', res.get('open_bad') is False)
check('연 링크 = 코레일', res.get('opened_url') == 'https://www.letskorail.com/', res.get('opened_url'))

# ⑬ 너무 먼 거리
check('너무 멀면 예상 시간 숨김', res.get('far_est_hidden') is True)
check('너무 멀면 확인 안내', '너무 멀' in str(res.get('far_note')), res.get('far_note'))
check('너무 멀면 줄 안내', '예상 시간은 보여 드리지 않아요' in str(res.get('far_sub')), str(res.get('far_sub'))[:60])
check('너무 멀면 여행 줄', '너무 먼 거리' in str(res.get('far_travel')) and '8517' not in str(res.get('far_travel')), str(res.get('far_travel'))[:70])

# ======================================================================
# ⑥ 버전 · assets
# ======================================================================
print('\n[⑥ 버전 · assets]')
g = open(GRADLE, encoding='utf-8').read() if os.path.exists(GRADLE) else ''
check('versionCode 187', re.search(r'versionCode\s*=\s*187\b', g) is not None)
check('versionName 1.8.7', 'versionName = "1.8.7"' in g)
if os.path.exists(ASSETS):
    check('assets 동일', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('assets 동일', False, 'assets/index.html 없음')

print('\n%d checks · %d failed' % (checks[0], len(fails)))
if fails:
    print('실패:', fails)
    sys.exit(1)
print('v187 검사 통과')
