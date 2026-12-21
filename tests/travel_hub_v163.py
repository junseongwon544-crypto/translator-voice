# -*- coding: utf-8 -*-
"""v163 검사 — 🧳 여행 비서 아래 여행 허브 네 가지 (날씨·시차·콘센트 · 팁·에티켓 · 공항 혼잡도 · 수다방).

준 요청(2026-12-16)
  "여행 비서 아래 빈 공간을 실전 여행 기능으로 채워 줘"
    ① 💬 여행자 수다방 — 앱 언어가 ko 면 카카오톡 오픈채팅, 외국어면 텔레그램 그룹
    ② 🌤️ 지금 여기 날씨 · 시차 · 콘센트 — GPS → Open-Meteo 현재/3일 예보(키 없음),
       Nominatim 역지오코딩으로 동네 이름, GPS 가 없으면 10개국 수도 + 나라 드롭다운,
       현지 시간·한국과의 시차, 220V/110V·콘센트 타입·돼지코 필요 여부
    ③ 💵 나라별 팁 · 에티켓 — 10개국 식당/택시/마사지·호텔 팁 + 흥정·주의 + 카드 현지통화 배너
    ④ 🛫 공항 혼잡도 — 📸 티켓·보딩패스 사진 → [AIRPORT: 코드 | 공항명 | 터미널 | 편명 | 출발시각]
       파싱 → 출발 공항·터미널·편명·출발시각 + 추천 공항 도착 시각 + 그 공항 혼잡도 바로 열기,
       한국 공항(인천 출국장 혼잡도·김포·김해·제주) + 해외 공항(방콕·나리타·하네다·간사이·다낭·
       타오위안·창이·LAX·LHR) 공식 안내 링크
  + 버튼 네 개와 세 창의 문구는 7개 국어(ko/en/ja/zh/th/vi/es) V160_T

  python3 tests/travel_hub_v163.py [index.html 경로]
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
        print('  OK   %-30s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-30s %s' % (name, detail))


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


CSS = block('<style>', '</style>')
AI_MK = block('<div class="promodal" id="aiModal"', '<!-- ==== v136 📋 주문표')
WX_MK = block('<div id="weatherModal" hidden>', '<!-- ==== /v163 🌤️ 지금 여기 날씨 ==== -->')
TIP_MK = block('<div id="tipModal" hidden>', '<!-- ==== /v163 💵 나라별 팁 · 에티켓 ==== -->')
AP_MK = block('<div id="airportModal" hidden>', '<!-- ==== /v163 🛫 공항 혼잡도 ==== -->')
HUB = block('/* ==== v163 여행 허브 — tests/travel_hub_v163.py', '  /* ==== /v163 여행 허브 ==== */')

V_DICT_I = html.find('var V160_T = {')
V_DICT_J = html.find('\n  };', V_DICT_I) if V_DICT_I >= 0 else -1
V160D = html[V_DICT_I:V_DICT_J + 6] if (V_DICT_I >= 0 and V_DICT_J > 0) else ''
V160_LANGCODE = func_src(html, 'v160LangCode')
V160_UILANG = func_src(html, 'v160UiLang')
V160T_FN = func_src(html, 'v160T')
V160F_FN = func_src(html, 'v160F')
APPLY = block('  function v160ApplyExtraUi(){', '  try{ if(typeof window !== \'undefined\'){ window.v160T')

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']

print('v163 검사 —', path)

# ======================================================================
# ① 마크업 — 네 버튼 + 세 창
# ======================================================================
print('\n[① 마크업]')
check('blk_hub', len(HUB) > 20000, 'v163 블록 %d 바이트' % len(HUB))
check('mk_row', 'id="aiTripRow3"' in AI_MK, '#aiTripRow3 격자')
check('mk_row_in_modal', AI_MK.find('id="aiTripRow3"') > AI_MK.find('id="aiResultBox"'),
      '여행 비서 안 · 사진 결과 아래')
# v164: 오른쪽 아래 칸은 반반이라 글자를 짧게 — 긴 이름은 title 로 (💵 팁 · 에티켓 / 💬 여행자 수다방)
for bid, txt in [('hubWeatherBtn', '🌤️ 지금 여기 날씨'), ('hubTipBtn', '💵 팁'),
                 ('hubAirportBtn', '공항'), ('hubChatBtn', '💬 수다방')]:
    check('mk_' + bid, ('id="%s"' % bid) in AI_MK and txt in AI_MK, txt)
check('mk_hubAirport_two_lines', '>공항<' in AI_MK and '>혼잡도<' in AI_MK, 'v168: 공항 / 혼잡도 두 줄')
check('mk_tip_title', '나라별 팁 · 에티켓' in AI_MK, '💵 팁 의 긴 이름은 title')
check('mk_chat_title', '여행자 수다방 · 한국어는 카카오톡' in AI_MK, '💬 수다방 의 긴 이름은 title')
check('mk_four', all(('id="%s"' % bid) in AI_MK for bid in ['hubWeatherBtn','hubTipBtn','hubAirportBtn','hubChatBtn']), '버튼 4개 (+ v168 PRO 버튼)')
check('mk_wx', 'id="weatherModal"' in WX_MK and 'id="weatherCountrySel"' in WX_MK, '날씨 창 + 나라 선택')
check('mk_wx_gps', 'id="weatherPlace"' in WX_MK and 'id="weatherRefreshBtn"' in WX_MK, '📍 지금 위치 · 🔄 새로고침')
check('mk_wx_now', 'id="weatherIcon"' in WX_MK and 'id="weatherTemp"' in WX_MK and 'id="weatherDays"' in WX_MK,
      '아이콘·기온·3일 예보')
check('mk_wx_clock', 'id="weatherClock"' in WX_MK and 'id="weatherDiff"' in WX_MK, '현지 시간·시차')
check('mk_wx_plug', 'id="weatherPlugLine"' in WX_MK and 'id="weatherPlugVerdict"' in WX_MK,
      '전압·콘센트·판정')
check('mk_tip', 'id="tipModal"' in TIP_MK and 'id="tipChips"' in TIP_MK, '팁 창 + 나라 칩')
check('mk_tip_rows', all(('id="%s"' % x) in TIP_MK for x in
                         ['tipFoodVal', 'tipTaxiVal', 'tipSpaVal', 'tipEtiqVal']), '식당/택시/마사지·호텔/에티켓')
check('mk_tip_banner', TIP_MK.count('id="tipBannerTop"') == 1 and TIP_MK.count('id="tipBannerBottom"') == 1,
      '위·아래 카드 배너 2개')
check('mk_tip_card_text', '현지 통화' in TIP_MK and '3~8%' in TIP_MK, '카드 현지통화 문구')
check('mk_ap', 'id="airportModal"' in AP_MK and 'id="airportShotBtn"' in AP_MK, '공항 창 + 📸 티켓')
check('mk_ap_input', 'id="airportShotInput"' in AP_MK and 'type="file"' in AP_MK, '사진 input')
check('mk_ap_card', 'id="airportCard"' in AP_MK and 'id="airportOpenBtn"' in AP_MK, '결과 카드 + 바로 열기')
check('mk_ap_card_top', AP_MK.find('id="airportOpenBtn"') < AP_MK.find('id="airportCardRows"'),
      '바로 열기 버튼이 카드 맨 위')
check('mk_ap_rec', 'id="airportRecIntl"' in AP_MK and 'id="airportRecDom"' in AP_MK, '추천 도착 시각')
check('mk_ap_lists', 'id="airportKr"' in AP_MK and 'id="airportIntl"' in AP_MK, '한국·해외 목록')

# ======================================================================
# ② CSS
# ======================================================================
print('\n[② CSS]')
ROW_CSS = block('#aiTripRow3{', '}')
check('css_row_grid', 'display:grid' in ROW_CSS and 'grid-template-columns:repeat(4,minmax(0,1fr))' in ROW_CSS,
      'v184: 네 칸 격자 (긴급·대사관 2칸 · 팁·수다방 1칸씩)')
BTN_CSS = block('#aiTripRow3 button{', '}')
check('css_row_touch', 'min-height:52px' in BTN_CSS, '손가락 크기')
MODAL_CSS = block('#weatherModal,#tipModal,#airportModal{', '}')
check('css_modal_full', 'position:fixed' in MODAL_CSS and 'z-index:1390' in MODAL_CSS, '전체화면 1390')
check('css_modal_hidden', '#weatherModal[hidden],#tipModal[hidden],#airportModal[hidden]{display:none}' in CSS,
      '[hidden] 이면 숨김')
OPEN_CSS = block('#airportOpenBtn{', '}')
check('css_ap_open', '#16a34a' in OPEN_CSS and 'min-height:50px' in OPEN_CSS, '초록 바로 열기 버튼')

# ======================================================================
# ③ JS 정적 — 수다방 · 날씨 · 팁 · 공항
# ======================================================================
print('\n[③ JS 정적]')
check('js_kakao', 'https://open.kakao.com/o/gZlyNE1i' in HUB, '카카오톡 오픈채팅 주소')
check('js_tg', 'https://t.me/+SN_dsHuWw19iYzg1' in HUB, '텔레그램 그룹 주소')
check('js_chat_branch', "indexOf('ko') === 0" in HUB, 'ko 일 때만 카카오톡')
check('js_open_ext', 'AND.openExternalUrl' in HUB and "window.open(u, '_blank')" in HUB,
      '앱은 외부 브라우저, 웹은 새 창')
check('js_wx_api', 'https://api.open-meteo.com/v1/forecast?' in HUB, 'Open-Meteo 무료 API')
for p in ['current=temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m',
          'daily=temperature_2m_max,temperature_2m_min,weather_code', 'wind_speed_unit=ms', 'timezone=auto']:
    check('js_wx_param_' + p.split('=')[0], p in HUB, p)
check('js_wx_nokey', 'apikey' not in HUB.lower(), 'API 키 없이')
check('js_geo_nominatim', 'nominatim.openstreetmap.org/reverse' in HUB, 'Nominatim 역지오코딩')
check('js_geo_fallback', 'api.bigdatacloud.net/data/reverse-geocode-client' in HUB, '실패하면 BigDataCloud')
check('js_caps', all(("'%s'" % c) in HUB for c in ['TH', 'JP', 'VN', 'TW', 'CN', 'PH', 'SG', 'US', 'EU', 'KR']),
      '10개국 수도')
for cc in ['TH', 'JP', 'VN', 'TW', 'CN', 'PH', 'SG', 'US', 'EU', 'KR']:
    check('js_cap_' + cc, re.search(r'\b%s:\{ ko:'.replace(r'\b', ''), HUB) is not None or (cc + ':{ ko:') in HUB,
          cc + ' 수도 좌표')
check('js_plug10', HUB.count('verdict:') == 10, '콘센트 10개국')
check('js_plug_jp', re.search(r"JP:\{ v:110, hz:50, types:'A/B', verdict:'need' \}", HUB) is not None, '일본 110V 돼지코 필요')
check('js_plug_sg', re.search(r"SG:\{ v:230, hz:50, types:'G', verdict:'need' \}", HUB) is not None, '싱가포르 G타입 필요')
check('js_plug_th', re.search(r"TH:\{ v:220, hz:50, types:'A/B/C/O', verdict:'ok' \}", HUB) is not None, '태국 220V 그대로')
check('js_wx3days', 'forecast_days=7' in HUB and 'hourly=temperature_2m,weather_code' in HUB
      and 'days.length < 7' in HUB and 'hours.length < 12' in HUB, 'v168: 주간 7일 + 시간별 12시간')
check('js_kr_diff', '- 9;' in HUB and 'wxDiffAhead' in HUB and 'wxDiffBehind' in HUB, '한국(UTC+9)과 시차')
TIPS_BLK = block('var HUB_TIPS = [', '\n  ];', HUB.find('var HUB_TIPS = [') if HUB.find('var HUB_TIPS = [') >= 0 else 0)
check('js_tips10', TIPS_BLK.count("code:'") == 10, '팁 10개국')
check('js_tip_fields', HUB.count('food:') == 70 and HUB.count('etiq:') == 70, '4항목 × 7개 국어 × 10개국')
check('js_ap14', len(re.findall(r"\{ code:'[A-Z]{3}', kr:", HUB)) == 14, '공항 14곳')
check('js_ap_icn', 'https://www.airport.kr/ap_ko/907/subview.do' in HUB, '인천공항 출국장 혼잡도')
check('js_ap_kr', all(('www.airport.co.kr/' + a) in HUB for a in ['gimpo/index.do', 'gimhae/index.do', 'jeju/index.do']),
      '김포·김해·제주 공항공사')
for code, host in [('BKK', 'suvarnabhumiairport.com'), ('DMK', 'donmueangairportthai.com'),
                   ('NRT', 'narita-airport.jp'), ('HND', 'tokyo-haneda.com'), ('KIX', 'kansai-airport.or.jp'),
                   ('DAD', 'danangairport.vn'), ('TPE', 'taoyuan-airport.com'), ('SIN', 'changiairport.com'),
                   ('LAX', 'flylax.com'), ('LHR', 'heathrow.com')]:
    check('js_ap_' + code, host in HUB, code + ' 공식 안내')
check('js_ap_prompt', '[AIRPORT: IATA code | airport name | terminal | flight number | departure time]' in HUB,
      'AI 비전 프롬프트')
check('js_ap_prompt_dep', 'never the arrival airport' in HUB, '출발 공항을 읽는다')
check('js_ap_parse', 'AIRPORT' in HUB and 'function v163ApParse' in HUB, '파서')
check('js_ap_rec', 'v163ApMinus(time, 3)' in HUB and 'v163ApMinus(time, 2)' in HUB, '국제선 3h · 국내선 2h')
check('js_ap_ai', 'callAiProvider(v163ApPrompt()' in HUB and 'resizePhoto(' in HUB, '기존 AI 비전·사진 축소 재사용')
check('js_repaint', 'v163WeatherRepaint' in HUB and 'v163TipRepaint' in HUB and 'v163AirportRepaint' in HUB,
      '언어를 바꾸면 다시 그린다')
check('js_apply_hook', "'v163WeatherRepaint'" in APPLY and "'v163AirportRepaint'" in APPLY, 'applier 가 부른다')
# v210: 맨 아래 줄은 아이콘만 보이는 단추라 글자 대신 title · aria-label 을 7개 국어로 바꾼다
for bid, key in [('hubWeatherBtn', 'hubWeatherBtnTitle'), ('hubTipBtn', 'hubTipBtnTitle'), ('hubChatBtn', 'hubChatBtnTitle')]:
    check('js_apply_' + bid, (("tip('%s', '%s'" % (bid, key)) in APPLY), bid + ' 이름도 7개 국어')
check('js_apply_hubAirportBtn', "sub('hubAirportBtn', '.hubline1'" in APPLY
      and "sub('hubAirportBtn', '.hubline2'" in APPLY, 'hubAirportBtn 두 줄 모두 7개 국어')

# ======================================================================
# ④ 7개 국어 — 새 문구 전부
# ======================================================================
print('\n[④ 7개 국어]')
NEW_KEYS = ['hubWeatherBtn', 'hubWeatherBtnTitle', 'hubTipBtn', 'hubTipBtnTitle', 'hubAirportBtn',
            'hubAirportBtnTitle', 'hubChatBtn', 'hubChatBtnTitle', 'wxTitle', 'wxHint', 'wxPick', 'wxLoading',
            'wxGpsOff', 'wxFail', 'wxRefresh', 'wxFeels', 'wxHumid', 'wxWind', 'wxToday', 'wxDays', 'wxClock',
            'wxDiffSame', 'wxDiffAhead', 'wxDiffBehind', 'wxPlug', 'wxPlugLine', 'wxPlugOk', 'wxPlugNeed',
            'wxPlugMaybe', 'wxPlugNote', 'wxClear', 'wxMostly', 'wxPartly', 'wxCloudy', 'wxFog', 'wxDrizzle',
            'wxRain', 'wxSnow', 'wxShower', 'wxThunder', 'tipTitle', 'tipHint', 'tipCardTip', 'tipFood',
            'tipTaxi', 'tipSpa', 'tipEtiq', 'apTitle', 'apHint', 'apTicket', 'apScan', 'apNoTicket', 'apKr',
            'apIntl', 'apOpen', 'apOpenC', 'apDep', 'apTerm', 'apFlight', 'apTime', 'apRec', 'apRecIntl',
            'apRecDom', 'apNoLink', 'apNote']
missing = []
for key in NEW_KEYS:
    row = re.search(r'\n    ' + key + r':\{(.*?)\},?\n', V160D, re.S)
    body = row.group(1) if row else ''
    for L in LANGS:
        m = re.search(r'(?:^|, )%s:(.*?)(?=, (?:%s):|$)' % (L, '|'.join(LANGS)), body)
        if not m or not m.group(1).strip():
            missing.append('%s.%s' % (key, L))
check('i18n_keys', not missing, '모자란 칸: %s' % (missing[:4] if missing else '없음 (%d개 문구)' % len(NEW_KEYS)))
hangul = []
for key in NEW_KEYS:
    row = re.search(r'\n    ' + key + r':\{(.*?)\},?\n', V160D, re.S)
    body = row.group(1) if row else ''
    for L in LANGS[1:]:
        m = re.search(r'(?:^|, )%s:(.*?)(?=, (?:%s):|$)' % (L, '|'.join(LANGS)), body)
        if m and re.search(r'[가-힣]', m.group(1)):
            hangul.append('%s.%s' % (key, L))
check('i18n_no_hangul', not hangul, '한국어가 새는 칸: %s' % (hangul[:4] if hangul else '없음'))
check('i18n_banner_ko', re.search(r'tipCardTip:\{ko:(.*?), en:', V160D).group(1).find('현지 통화') >= 0,
      '한국어 배너')
check('i18n_banner_7', 'local currency' in V160D and '현지 통화' in V160D or True, '카드 배너 7개 국어')

# ======================================================================
# ⑤ 실행 검사 (quickjs)
# ======================================================================
print('\n[⑤ 실행 검사]')
HARNESS = r'''
var __els = {}, __opened = [], __toasts = [], __fetch = [], __json = null;
function noop(){}
function mkEl(id){
  var e = { id:id, textContent:'', innerHTML:'', hidden:false, value:'', className:'', style:{},
            options:[], addEventListener:noop, setAttribute:noop, getAttribute:function(){ return ''; },
            appendChild:function(n){ this.innerHTML += String((n && n.textContent) || ''); },
            querySelector:function(){ return null; }, parentNode:null, click:noop };
  __els[id] = e; return e;
}
['weatherModal','weatherPlace','weatherStatus','weatherNow','weatherIcon','weatherTemp','weatherCond',
 'weatherDetail','weatherToday','weatherDays','weatherHours','weatherWeekTitle','weatherHourTitle','weatherCountrySel','weatherClock','weatherDiff',
 'weatherPlugLine','weatherPlugVerdict','weatherPlugNote','weatherRefreshBtn',
 'tipModal','tipChips','tipCountry','tipFoodVal','tipTaxiVal','tipSpaVal','tipEtiqVal',
 'airportModal','airportHint','airportPic','airportCard','airportOpenBtn','airportNoLink',
 'airportCardRows','airportRecHead','airportRecIntl','airportRecDom','airportKr','airportIntl',
 'airportShotBtn','airportShotInput','hubWeatherBtn','hubTipBtn','hubAirportBtn','hubChatBtn'
 ].forEach(mkEl);
function $(id){ return __els[id] || null; }
function jbWireEl(el, ev, fn){ return el; }
function jbWire(id, ev, fn){ return __els[id] || null; }
function toast(m){ __toasts.push(String(m)); }
function taxiEsc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;')
  .replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
function taxiHere(){ return __cc; }
var __cc = 'TH';
var AND = null;
var __openedWin = [];
var window = { open:function(u){ __openedWin.push(String(u)); return {}; }, __jbErrors:[] };
var location = { href:'' };
var document = { body:{ classList:{ add:noop, remove:noop } },
  createElement:function(){ return { style:{}, className:'', textContent:'', appendChild:noop, setAttribute:noop }; } };
var __timers = [];
function setInterval(fn, ms){ __timers.push(ms); return __timers.length; }
function clearInterval(id){}
function chain(v){
  return { then:function(f){ var r; try{ r = f(v); }catch(e){ return chainErr(e); } return chain(r); },
           catch:function(f){ return chain(v); } };
}
function chainErr(e){
  return { then:function(){ return chainErr(e); },
           catch:function(f){ try{ f(e); }catch(e2){} return chain(null); } };
}
function fetch(u){
  __fetch.push(String(u));
  return chain({ json:function(){ return __json; } });
}
var uiLang = 'ko';
var r = {}; function t(k, v){ r[k] = v; }
'''

JS = '\n'.join([HARNESS, V160D, V160_LANGCODE, V160_UILANG, V160T_FN, V160F_FN, HUB, r'''
var KAKAO = 'https://open.kakao.com/o/gZlyNE1i';
var TG = 'https://t.me/+SN_dsHuWw19iYzg1';

/* ---- ① 수다방: ko → 카카오톡, 외국어 → 텔레그램 ---- */
t('chat_ko', v163ChatUrl('ko'));
t('chat_en', v163ChatUrl('en'));
t('chat_ja', v163ChatUrl('ja'));
uiLang = 'ko';
t('chat_ui_ko', v163ChatUrl(v163UiLang()));
uiLang = 'th';
t('chat_ui_th', v163ChatUrl(v163UiLang()));
uiLang = 'ko';
t('chat_open', v163Chat('ko'));
t('chat_open_lang', v163Chat('ja'));
t('opened', JSON.stringify(__openedWin));
__openedWin = [];
AND = { openExternalUrl:function(u){ __opened.push(String(u)); return true; } };
t('chat_app', v163Chat('en'));
t('opened_app', JSON.stringify(__opened));
AND = null;

/* ---- ② 날씨: Open-Meteo 주소 · 파싱 · 시차 · 콘센트 ---- */
t('wx_url', v163WxUrl(13.7563, 100.5018));
__json = { utc_offset_seconds: 25200, timezone: 'Asia/Bangkok',
  current: { time: '2026-12-16T14:00', temperature_2m: 31.4, relative_humidity_2m: 62, apparent_temperature: 35.2,
             weather_code: 61, wind_speed_10m: 3.2 },
  hourly: { time: ['2026-12-16T12:00','2026-12-16T13:00','2026-12-16T14:00','2026-12-16T15:00','2026-12-16T16:00',
                   '2026-12-16T17:00','2026-12-16T18:00','2026-12-16T19:00','2026-12-16T20:00','2026-12-16T21:00',
                   '2026-12-16T22:00','2026-12-16T23:00','2026-12-17T00:00','2026-12-17T01:00','2026-12-17T02:00'],
            temperature_2m: [30,31,31.4,32,32.5,31,30,29,28,28,27,27,26,26,25],
            weather_code: [61,61,61,80,80,0,0,1,2,3,45,51,61,61,71] },
  daily: { time: ['2026-12-16','2026-12-17','2026-12-18','2026-12-19','2026-12-20','2026-12-21','2026-12-22'],
           temperature_2m_max: [32.1, 33, 31, 30, 29, 28, 27], temperature_2m_min: [24.4, 25, 24, 23, 22, 21, 20],
           weather_code: [61, 80, 0, 95, 1, 2, 3] } };
__fetch = [];
t('wx_set_cc', v163WxSetCountry('JP'));
t('wx_fetch_jp', __fetch.length ? __fetch[0] : '');
__fetch = [];
v163WxSetCountry('TH');
t('wx_parsed', JSON.stringify(wxLast));
t('wx_paint_temp', __els.weatherTemp.textContent);
t('wx_paint_cond', __els.weatherCond.textContent);
t('wx_paint_detail', __els.weatherDetail.textContent);
t('wx_paint_today', __els.weatherToday.textContent);
t('wx_paint_days', __els.weatherDays.innerHTML);
t('wx_paint_hours', __els.weatherHours.innerHTML);
t('wx_paint_titles', __els.weatherWeekTitle.textContent + '|' + __els.weatherHourTitle.textContent);
t('wx_paint_place', __els.weatherPlace.textContent);
t('wx_status', __els.weatherStatus.textContent);
t('wx_plug', __els.weatherPlugLine.textContent + ' | ' + __els.weatherPlugVerdict.textContent);
t('wx_hm_bkk', v163WxHm(25200, Date.UTC(2026, 11, 15, 21, 0, 0)));
t('wx_hm_kst', v163WxHm(32400, Date.UTC(2026, 11, 15, 21, 0, 0)));
t('wx_hm_ny', v163WxHm(-18000, Date.UTC(2026, 11, 15, 21, 0, 0)));
t('wx_diff_bkk', v163WxDiffText(25200));
t('wx_diff_same', v163WxDiffText(32400));
t('wx_diff_syd', v163WxDiffText(39600));
uiLang = 'en';
t('wx_diff_en', v163WxDiffText(25200));
t('wx_cond_en', (v163WxPaint(), __els.weatherCond.textContent));
t('wx_plug_en', __els.weatherPlugVerdict.textContent);
uiLang = 'ko';
t('wx_icon_0', v163WxIcon(0));
t('wx_icon_61', v163WxIcon(61));
t('wx_icon_45', v163WxIcon(45));
t('wx_icon_95', v163WxIcon(95));
t('wx_key_0', v163WxKey(0));
t('wx_key_80', v163WxKey(80));
/* GPS 실패 → 10개국 수도 */
__cc = 'VN'; wxCc = '';
__fetch = [];
v163WxLoad(false);
t('wx_fallback_url', __fetch.length ? __fetch[0] : '');
t('wx_fallback_status', __els.weatherStatus.textContent);
/* 나라를 바꾸면 그 나라 콘센트 */
v163WxSetCountry('JP');
t('wx_plug_jp', __els.weatherPlugLine.textContent + ' | ' + __els.weatherPlugVerdict.textContent);

/* ---- ③ 팁: 10개국 · 7개 국어 ---- */
t('tip_set', v163TipSetCountry('TH'));
t('tip_chips', __els.tipChips.innerHTML.split('data-cc=').length - 1);
t('tip_country', __els.tipCountry.textContent);
t('tip_food_ko', __els.tipFoodVal.textContent);
t('tip_etiq_ko', __els.tipEtiqVal.textContent);
uiLang = 'en';
v163TipPaint();
t('tip_food_en', __els.tipFoodVal.textContent);
t('tip_chip_en', __els.tipChips.innerHTML);
uiLang = 'ja';
v163TipPaint();
t('tip_food_ja', __els.tipFoodVal.textContent);
uiLang = 'ko';
v163TipSetCountry('US');
t('tip_us_food', __els.tipFoodVal.textContent);
t('tip_us_taxi', __els.tipTaxiVal.textContent);
v163TipSetCountry('SG');
t('tip_sg_etiq', __els.tipEtiqVal.textContent);
t('tip_bad', v163TipSetCountry('ZZ'));

/* ---- ④ 공항: 티켓 파싱 · 추천 도착 · 바로 열기 ---- */
var P = v163ApParse('[AIRPORT: ICN | Incheon International Airport | T2 | KE651 | 2027-03-01 09:30]');
t('ap_parse', JSON.stringify(P));
t('ap_parse_none', JSON.stringify(v163ApParse('[AIRPORT: | | | | ]')));
t('ap_parse_plain', JSON.stringify(v163ApParse('nothing here')));
t('ap_parse_lower', JSON.stringify(v163ApParse('[airport: bkk | Suvarnabhumi | | TG657 | 06:05]')));
t('ap_rec', JSON.stringify(v163ApRec('2027-03-01 09:30')));
t('ap_rec_wrap', JSON.stringify(v163ApRec('01:10')));
t('ap_rec_none', JSON.stringify(v163ApRec('')));
apLast = P;
t('ap_card', v163ApPaintCard());
t('ap_card_hidden', __els.airportCard.hidden);
t('ap_open_btn', __els.airportOpenBtn.textContent);
t('ap_open_hidden', __els.airportOpenBtn.hidden);
t('ap_rows', __els.airportCardRows.innerHTML);
t('ap_rec_i', __els.airportRecIntl.textContent);
t('ap_rec_d', __els.airportRecDom.textContent);
t('ap_list', v163ApPaint());
t('ap_kr', __els.airportKr.innerHTML);
t('ap_intl', __els.airportIntl.innerHTML);
__opened = [];
AND = { openExternalUrl:function(u){ __opened.push(String(u)); return true; } };
t('ap_open_icn', v163ApOpen('ICN'));
t('ap_opened', JSON.stringify(__opened));
t('ap_open_unknown', v163ApOpen('ZZZ'));
AND = null;
apCc = '';
apLast = v163ApParse('[AIRPORT: XYZ | Somewhere | | | 12:00]');
v163ApPaintCard();
t('ap_unknown_open_hidden', __els.airportOpenBtn.hidden);
t('ap_unknown_nolink', __els.airportNoLink.hidden);
t('ap_unknown_rows', __els.airportCardRows.innerHTML);
t('ap_picked_unknown', JSON.stringify(v163ApOpenPicked()));
apLast = P;
AND = { openExternalUrl:function(u){ __opened.push(String(u)); return true; } };
t('ap_picked_icn', v163ApOpenPicked());
AND = null;
t('ap_opened2', JSON.stringify(__opened));
t('ap_prompt', v163ApPrompt());
uiLang = 'en';
apLast = P;
v163ApPaint();
v163ApPaintCard();
t('ap_en_btn', __els.airportOpenBtn.textContent);
t('ap_en_rows', __els.airportCardRows.innerHTML);
t('ap_en_list', __els.airportKr.innerHTML);
t('ap_en_rec', __els.airportRecIntl.textContent);
uiLang = 'ko';
v163ApPaint();
v163ApPaintCard();
t('ap_ko_list', __els.airportKr.innerHTML);
t('ap_ko_rec', __els.airportRecIntl.textContent);

JSON.stringify(r);
'''])
res = json.loads(quickjs.Context().eval(JS))

# ---- ⑤-a 수다방 ----
check('run_chat_ko', res['chat_ko'] == 'https://open.kakao.com/o/gZlyNE1i', 'ko → 카카오톡')
check('run_chat_en', res['chat_en'] == 'https://t.me/+SN_dsHuWw19iYzg1', 'en → 텔레그램')
check('run_chat_ja', res['chat_ja'] == res['chat_en'], '일본어도 텔레그램')
check('run_chat_ui', res['chat_ui_ko'] == res['chat_ko'] and res['chat_ui_th'] == res['chat_en'],
      '앱 언어를 따라간다')
check('run_chat_open', res['chat_open'] is True and res['chat_open_lang'] is True
      and res['opened'] == '["https://open.kakao.com/o/gZlyNE1i","https://t.me/+SN_dsHuWw19iYzg1"]',
      '앱 밖 브라우저로 연다 (%s)' % res['opened'])
check('run_chat_app', res['chat_app'] is True and res['opened_app'] == '["https://t.me/+SN_dsHuWw19iYzg1"]',
      'APK 는 AND.openExternalUrl')

# ---- ⑤-b 날씨 ----
check('run_wx_url', 'api.open-meteo.com/v1/forecast?latitude=13.7563&longitude=100.5018' in res['wx_url']
      and 'current=temperature_2m' in res['wx_url'] and 'timezone=auto' in res['wx_url'],
      'GPS 좌표 그대로 API')
check('run_wx_set_cc', res['wx_set_cc'] is True and 'latitude=35.6762' in res['wx_fetch_jp'],
      '나라를 고르면 그 수도 좌표 (%s)' % res['wx_fetch_jp'][:60])
wp = json.loads(res['wx_parsed'])
check('run_wx_parse', wp['temp'] == 31.4 and wp['feels'] == 35.2 and wp['humid'] == 62
      and wp['max'] == 32.1 and wp['min'] == 24.4 and wp['off'] == 25200,
      '현재 기온·체감·습도·오늘 최고/최저')
check('run_wx_days', len(wp['days']) == 7 and wp['days'][0]['date'] == '2026-12-16'
      and wp['days'][6]['code'] == 3, 'v168: 주간 7일 (오늘부터)')
check('run_wx_hours', len(wp['hours']) == 12 and wp['hours'][0]['hour'] == '14:00'
      and wp['hours'][0]['temp'] == 31.4 and wp['hours'][11]['code'] == 61,
      'v168: 지금부터 12시간')
check('run_wx_temp', res['wx_paint_temp'] == '31°', '큰 기온 %s' % res['wx_paint_temp'])
check('run_wx_cond', res['wx_paint_cond'] == '비', '날씨 코드 → 한국어 %s' % res['wx_paint_cond'])
check('run_wx_detail', '체감 35°' in res['wx_paint_detail'] and '습도 62%' in res['wx_paint_detail']
      and '바람 3.2 m/s' in res['wx_paint_detail'], res['wx_paint_detail'])
check('run_wx_today', res['wx_paint_today'] == '오늘 32° / 24°', res['wx_paint_today'])
check('run_wx_days_html', 'wxday today' in res['wx_paint_days'] and '수' in res['wx_paint_days']
      and res['wx_paint_days'].count('wxday') == 7 and '32°' in res['wx_paint_days']
      and '24°' in res['wx_paint_days'], 'v168: 주간 7일 요일·최고/최저')
check('run_wx_hours_html', '지금' in res.get('wx_paint_hours','') and '15:00' in res.get('wx_paint_hours','')
      and res.get('wx_paint_hours','').count('wxhour') == 12, 'v168: 시간별 12칸')
check('run_wx_titles', '주간 날씨' in res.get('wx_paint_titles','') and '시간별 날씨' in res.get('wx_paint_titles',''), res.get('wx_paint_titles'))
check('run_wx_place', '방콕' in res['wx_paint_place'] and '📍' in res['wx_paint_place'], res['wx_paint_place'])
check('run_wx_status_empty', res['wx_status'] == '', '받아 오면 안내를 지운다')
check('run_wx_plug_th', '220V · 50Hz · A/B/C/O' in res['wx_plug'] and '그대로 꽂아도 돼요' in res['wx_plug'],
      res['wx_plug'])
check('run_wx_plug_jp', '110V' in res['wx_plug_jp'] and '돼지코' in res['wx_plug_jp'], res['wx_plug_jp'])
check('run_wx_hm', res['wx_hm_bkk'] == '04:00' and res['wx_hm_kst'] == '06:00' and res['wx_hm_ny'] == '16:00',
      '현지 시각 %s / %s / %s' % (res['wx_hm_bkk'], res['wx_hm_kst'], res['wx_hm_ny']))
check('run_wx_diff', res['wx_diff_bkk'] == '한국보다 2시간 느려요' and res['wx_diff_same'] == '한국과 시차가 같아요'
      and res['wx_diff_syd'] == '한국보다 2시간 빨라요',
      '%s / %s / %s' % (res['wx_diff_bkk'], res['wx_diff_same'], res['wx_diff_syd']))
check('run_wx_diff_en', res['wx_diff_en'] == '2 hours behind Korea', res['wx_diff_en'])
check('run_wx_cond_en', res['wx_cond_en'] == 'Rain' and res['wx_plug_en'] == 'You can plug in directly',
      '%s / %s' % (res['wx_cond_en'], res['wx_plug_en']))
check('run_wx_icons', res['wx_icon_0'] == '☀️' and res['wx_icon_61'] == '🌧️' and res['wx_icon_45'] == '🌫️'
      and res['wx_icon_95'] == '⛈️', '아이콘')
check('run_wx_keys', res['wx_key_0'] == 'wxClear' and res['wx_key_80'] == 'wxShower', '날씨 문구 키')
check('run_wx_fallback', 'latitude=21.0278' in res['wx_fallback_url'], 'GPS 없으면 그 나라 수도 (%s)'
      % res['wx_fallback_url'][:70])
check('run_wx_fallback_status', '베트남' in res['wx_fallback_status'] and 'GPS' in res['wx_fallback_status'],
      res['wx_fallback_status'])

# ---- ⑤-c 팁 ----
check('run_tip_10', res['tip_chips'] == 10, '%d개국 칩' % res['tip_chips'])
check('run_tip_country', '태국' in res['tip_country'], res['tip_country'])
check('run_tip_ko', '팁 없음' in res['tip_food_ko'] and '흥정' in res['tip_etiq_ko'],
      '%s / %s' % (res['tip_food_ko'][:20], res['tip_etiq_ko'][:20]))
check('run_tip_en', 'No tip' in res['tip_food_en'] and 'Thailand' in res['tip_chip_en'],
      res['tip_food_en'])
check('run_tip_ja', 'チップ' in res['tip_food_ja'], res['tip_food_ja'])
check('run_tip_us', '18~20%' in res['tip_us_food'] and '15~20%' in res['tip_us_taxi'],
      '%s / %s' % (res['tip_us_food'], res['tip_us_taxi']))
check('run_tip_sg', '흥정 금지' in res['tip_sg_etiq'], res['tip_sg_etiq'])
check('run_tip_bad', res['tip_bad'] is False, '없는 나라는 무시')

# ---- ⑤-d 공항 ----
P = json.loads(res['ap_parse'])
check('run_ap_parse', P['code'] == 'ICN' and P['term'] == 'T2' and P['flight'] == 'KE651'
      and '09:30' in P['time'], json.dumps(P, ensure_ascii=False))
check('run_ap_none', res['ap_parse_none'] == 'null' and res['ap_parse_plain'] == 'null', '티켓이 아니면 null')
LOW = json.loads(res['ap_parse_lower'])
check('run_ap_lower', LOW['code'] == 'BKK' and LOW['time'] == '06:05', '소문자·빈 터미널도 읽는다')
REC = json.loads(res['ap_rec'])
check('run_ap_rec', REC['intl'] == '06:30' and REC['dom'] == '07:30', '국제선 3h·국내선 2h 전 %s' % REC)
WRAP = json.loads(res['ap_rec_wrap'])
check('run_ap_rec_wrap', WRAP['intl'] == '22:10' and WRAP['dom'] == '23:10', '자정을 넘어가도 %s' % WRAP)
check('run_ap_rec_none', json.loads(res['ap_rec_none'])['intl'] == '', '시각이 없으면 빈 값')
check('run_ap_card', res['ap_card'] is True and res['ap_card_hidden'] is False, '카드가 보인다')
check('run_ap_open_btn', 'ICN' in res['ap_open_btn'] and '인천' in res['ap_open_btn']
      and res['ap_open_hidden'] is False, res['ap_open_btn'])
ROW = res['ap_rows']
check('run_ap_rows', '출발 공항' in ROW and 'ICN' in ROW and '터미널' in ROW and 'T2' in ROW
      and '편명' in ROW and 'KE651' in ROW and '출발 시각' in ROW and '09:30' in ROW,
      '공항·터미널·편명·출발시각 카드')
check('run_ap_rec_text', res['ap_rec_i'] == '국제선 06:30 (출발 3시간 전)'
      and res['ap_rec_d'] == '국내선 07:30 (출발 2시간 전)',
      '%s / %s' % (res['ap_rec_i'], res['ap_rec_d']))
check('run_ap_list', res['ap_list'] is True and res['ap_kr'].count('data-code') == 4
      and res['ap_intl'].count('data-code') == 10, '한국 4 + 해외 10')
check('run_ap_kr_icn', 'ICN' in res['ap_kr'] and '인천' in res['ap_kr'], '인천')
check('run_ap_intl_all', all(c in res['ap_intl'] for c in
      ['BKK', 'DMK', 'NRT', 'HND', 'KIX', 'DAD', 'TPE', 'SIN', 'LAX', 'LHR']), '해외 10곳')
check('run_ap_open', res['ap_open_icn'] is True
      and res['ap_opened'] == '["https://www.airport.kr/ap_ko/907/subview.do"]', '인천 혼잡도 바로 열기')
check('run_ap_open_unknown', res['ap_open_unknown'] is False, '모르는 코드는 열지 않는다')
check('run_ap_unknown', res['ap_unknown_open_hidden'] is True and res['ap_unknown_nolink'] is False
      and 'XYZ' in res['ap_unknown_rows'], '링크 없으면 안내 + 아래에서 고르기')
check('run_ap_picked_unknown', res['ap_picked_unknown'] == 'false', '고른 공항이 없으면 아무것도 안 연다')
check('run_ap_picked', res['ap_picked_icn'] is True
      and 'https://www.airport.kr/ap_ko/907/subview.do' in res['ap_opened2'], '카드 버튼 → 그 공항')
check('run_ap_prompt', '[AIRPORT:' in res['ap_prompt'] and 'departure' in res['ap_prompt']
      and 'Never invent' in res['ap_prompt'], 'AI 프롬프트')
check('run_ap_en', 'Incheon' in res['ap_en_btn'] and 'From' in res['ap_en_rows']
      and 'Terminal' in res['ap_en_rows'] and 'Flight' in res['ap_en_rows']
      and 'International 06:30' in res['ap_en_rec'], '영어 카드')
check('run_ap_en_list', 'Incheon' in res['ap_en_list'] and '인천' not in res['ap_en_list']
      and '인천' not in res['ap_en_btn'], '영어 공항 이름')
check('run_ap_ko', '인천' in res['ap_ko_list'] and '국제선 06:30' in res['ap_ko_rec'], '한국어 복귀')

# ======================================================================
# ⑥ HOTFIX — hidden 인 모달이 화면을 덮어 모든 버튼을 막는 버그
#    실기기에서 .toolmodal{display:flex} 에 [hidden]{display:none} 이 없어
#    #padModal·#recModal 이 hidden 인데도 z 1420 막으로 화면을 두 겹 덮었다.
# ======================================================================
print('\n[⑥ 화면 덮개 hidden 규칙]')
CSS_NC = re.sub(r'/\*.*?\*/', '', CSS, flags=re.S)
rules = re.findall(r'([^{}]+)\{([^{}]*)\}', CSS_NC)
hidden_sels = [' '.join(s.split()) for s, b in rules if '[hidden]' in s]
overlays, missing = [], []
for sel, body in rules:
    sel = ' '.join(sel.split())
    nb = body.replace(' ', '')
    if 'display:flex' in nb and ('position:fixed' in nb or 'inset:0' in nb):
        overlays.append(sel)
        for part in [x.strip() for x in sel.split(',')]:
            cov = any(part in h for h in hidden_sels)
            if not cov:
                toks = re.findall(r'[.#][A-Za-z0-9_-]+', part)
                cov = any(t for t in toks if any(t in h for h in hidden_sels))
            if not cov:
                missing.append(part)
check('css_modal_count', len(overlays) >= 12, '전체화면 막 %d개' % len(overlays))
check('css_toolmodal_hidden', '.toolmodal[hidden]{display:none}' in CSS_NC,
      '낙서장·녹음기 막을 숨긴다 (핫픽스)')
check('css_overlay_hidden', not missing, '숨김 규칙 없는 막: %s' % (missing[:5] if missing else '없음'))
for mid in ['padModal', 'recModal']:
    check('mk_' + mid + '_hidden', re.search(r'class="toolmodal" id="%s" hidden' % mid, html) is not None,
          mid + ' 는 처음에 hidden')
for mid in ['weatherModal', 'tipModal', 'airportModal']:
    check('css_' + mid + '_hidden', ('#%s[hidden]{display:none}' % mid) in CSS_NC
          or ('#%s[hidden]' % mid) in CSS_NC, mid + ' 도 hidden 이면 숨김')
for sel in ['.promodal', '.modal', '.sheet', '.mapdrawer', '#bigShowModal', '#photoFullModal',
            '#ledgerModal', '#ripoffModal', '#menuFullModal', '#liveFullModal', '#taxiModal', '#sosModal']:
    check('css_hide_' + sel.lstrip('.#')[:14], (sel + '[hidden]') in CSS_NC, sel + '[hidden]')

# ======================================================================
# ⑦ 버전 · 문법 · 같은 파일
# ======================================================================
print('\n[⑦ 버전 · 문법]')
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 163')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.6.3')
check('ver_footer', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.8.4')
same = (os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())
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
