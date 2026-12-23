# -*- coding: utf-8 -*-
"""v219 검사 — 🌤️ 여행지 날씨 도시 검색(Open-Meteo Geocoding + 7일 예보) · 기온·날씨 맞춤 옷차림·신발 추천 카드
   · 🛍️ 쿠팡 · 💚 네이버 쇼핑 · 🖤 무신사 검색 바로가기(V219_AFFILIATE) · 알짜 여행 서비스 바로가기
   (🎒 짐 체크리스트 — eSIM·유심 / 여행자 보험 / 짐 보관, 🛫 공항 혼잡도 창 아래 — 공항 라운지 / 공항 픽업·투어)

  · 🌤️ 날씨 창 맨 위: 도시 검색 입력칸 + 🔎 찾기 + 📍 현재 위치
    → Open-Meteo Geocoding API(count=1, language=...) 로 좌표 → 기존 Open-Meteo 7일 예보
      (temperature_2m_max · temperature_2m_min · apparent_temperature_max · precipitation_probability_max · weather_code)
  · 기온·날씨별 추천 카드: 더운(25°C+) · 선선(15~24°C) · 쌀쌀(6~14°C) · 추운(5°C 이하) · ☔ 비 강조
  · 추천 카드 아래 🛍️ 쿠팡 · 💚 네이버 쇼핑 · 🖤 무신사 버튼(data-v215-act="url" → v215OpenUrl → AND.openExternalUrl)
  · 🎒 짐 체크리스트 카드: 📶 eSIM·유심(유심사·Airalo·말톡) · 🛡️ 여행자 보험(마이뱅크·카카오페이손해보험·어시스트카드) · 🧳 짐 보관(Bounce)
  · 🎒 짐 체크리스트 카드 아래: eSIM·보험·짐 보관 / 🛫 공항 혼잡도 창 아래: 🎫 공항 픽업·투어(클룩·마이리얼트립) — v229에서 🛋️ 공항 라운지는 ✈️ 공항 부채꼴로 이동
  · V219_AFFILIATE 구조로 제휴 링크 관리 · versionCode 248 / versionName 1.0.137 · v219 공지 7개 국어 · 7개 국어 한글 0건

  python3 tests/v219_travel_weather_gear.py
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
GRADLE_TXT = open(GRADLE, encoding='utf-8').read() if os.path.exists(GRADLE) else ''

NONKO = ['en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-78s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-78s %s' % (name, detail))


def cut(a, b, src):
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i)
    return src[i:j] if j >= 0 else src[i:]


def brace_src(src, header):
    i = src.find(header)
    if i < 0:
        return ''
    k = src.find('{', i)
    depth = 0
    q = ''
    while k < len(src):
        c = src[k]
        if q:
            if c == '\\':
                k += 2
                continue
            if c == q:
                q = ''
        else:
            if c in ('"', "'", '`'):
                q = c
            elif c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0:
                    return src[i:k + 1]
        k += 1
    return ''


def func_src(src, name):
    return brace_src(src, 'function ' + name + '(')


print('v219 검사 —', path)

# ======================================================================
print('\n[① 버전 · 파일 · 문법 · 공지]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 337', vc is not None and int(vc.group(1)) == 337, vc.group(1) if vc else '')
check('gradle versionName 1.0.137', vn is not None and vn.group(1) == '1.0.137', vn.group(1) if vn else '')
check('푸터 1.0.137', '<div class="footver">June bee Version 1.0.137</div>' in html)
check('여행비서 버전 표기 1.0.137', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.137<', html) is not None)
check('appVersion 7개 국어 = 1.0.137',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.137'[^}]*es:'June bee Version 1\.0\.137'\}", html) is not None)
check('1.0.137 는 9군데 (푸터·여행비서·appVersion 7개)', html.count('1.0.137') == 9, str(html.count('1.0.137')))
check('v219 공지 카드 7개 국어', html.count('✨ June bee v219 ') == 7, str(html.count('✨ June bee v219 ')))
cards = re.findall(r'✨ June bee v219 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v219 공지 카드 7장 추출', len(cards) == 7, str(len(cards)))
badc = [c[:24] for idx, c in enumerate(cards) if idx > 0 and HANGUL.search(c)]
check('v219 공지 비한국어 6장 한국어 0건', len(cards) == 7 and not badc, str(badc[:3]))
check('v219 공지가 각 언어 맨 위(v218 카드보다 앞) · 한국어 안내에 여행지 도시·옷차림·쿠팡·네이버·무신사·eSIM·라운지',
      html.find('✨ June bee v219 ') < html.find('✨ June bee v218 ')
      and html.count('✨ June bee v234 ') == 7
      and len(cards) == 7 and all(k in cards[0] for k in ['도시 검색', '옷차림·신발', '쿠팡', '네이버 쇼핑', '무신사', 'eSIM', '유심', '여행자 보험', '짐 보관', '라운지', '클룩', '마이리얼트립']))
check('v219 공지 비한국어에 city/weather/outfit/Coupang/Naver/Musinsa/eSIM/insurance/lounge 문구', all(
      any(k in cards[i] for k in ks) for i, ks in [(1, ['destination city', 'Weather', 'Outfit & shoes', 'Coupang', 'Naver Shopping', 'Musinsa', 'eSIM', 'Travel insurance', 'Luggage storage', 'lounge', 'Klook', 'MyRealTrip']),
                                                   (2, ['都市', '服装', 'Coupang', 'Naver', 'Musinsa', 'eSIM', '旅行保険', '手荷物預かり', 'ラウンジ', 'Klook', 'MyRealTrip']),
                                                   (3, ['城市', '穿搭', 'Coupang', 'Naver', 'Musinsa', 'eSIM', '旅行保险', '行李寄存', '休息室', 'Klook', 'MyRealTrip']),
                                                   (4, ['เมือง', 'ชุดและรองเท้า', 'Coupang', 'Naver Shopping', 'Musinsa', 'eSIM', 'ประกันการเดินทาง', 'ฝากสัมภาระ', 'เลานจ์', 'Klook', 'MyRealTrip']),
                                                   (5, ['thành phố', 'Trang phục', 'Coupang', 'Naver Shopping', 'Musinsa', 'eSIM', 'Bảo hiểm du lịch', 'Gửi hành lý', 'Phòng chờ', 'Klook', 'MyRealTrip']),
                                                   (6, ['ciudad', 'Ropa y calzado', 'Coupang', 'Naver Shopping', 'Musinsa', 'eSIM', 'Seguro de viaje', 'Consigna de equipaje', 'Sala VIP', 'Klook', 'MyRealTrip'])]))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js = True
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        print('     esprima block %d:' % bi, str(e)[:160])
check('esprima — 모든 <script>', ok_js, '스크립트 %d블록' % len(blocks_js))
if os.path.exists(ASSETS):
    check('assets/index.html 과 바이트 동일', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('assets/index.html 과 바이트 동일', False, '없음')

# ======================================================================
print('\n[② 🌤️ 날씨 도시 검색 · 옷차림·신발 카드 · 알짜 서비스 구조]')
wm = cut('<div id="weatherModal" hidden>', '<!-- ==== /v163 🌤️ 지금 여기 날씨 ==== -->', html) or cut('<div id="weatherModal" hidden>', '<div id="tipModal" hidden>', html)
check('날씨 창 맨 위에 도시 검색 + 🔎 찾기 + 📍 현재 위치 (weatherHint 보다 앞)',
      'id="v219WxSearch"' in html and 'id="v219WxCity"' in html and 'id="v219WxSearchBtn"' in html and 'id="v219WxHereBtn"' in html
      and 'id="v219WxMsg"' in html and html.find('id="v219WxSearch"') < html.find('id="weatherHint"')
      and '🔎 찾기' in wm and '📍 현재 위치' in wm and '도시 이름' in wm)
check('날씨 맞춤 옷차림·신발 카드 자리 (#v219WxGear) — weatherNow 뒤 · v215WxAdvice 앞',
      'id="v219WxGear"' in html and html.find('id="weatherNow"') < html.find('id="v219WxGear"') < html.find('id="v215WxAdvice"'))
check('Open-Meteo Geocoding API — https://geocoding-api.open-meteo.com/v1/search?name=...&count=1&language=...',
      'https://geocoding-api.open-meteo.com/v1/search?name=' in html and '&count=1&language=' in html)
wxurl = func_src(html, 'v163WxUrl')
check('기존 Open-Meteo 7일 예보 URL — temperature_2m_max · temperature_2m_min · apparent_temperature_max · precipitation_probability_max · weather_code',
      all(k in wxurl for k in ['api.open-meteo.com/v1/forecast', 'temperature_2m_max', 'temperature_2m_min', 'apparent_temperature_max', 'precipitation_probability_max', 'weather_code', 'forecast_days=7']))
wxparse = func_src(html, 'v163WxParse')
check('v163WxParse — apparent_temperature_max(days[].appMax · appMax) 파싱', 'apparent_temperature_max' in wxparse
      and 'appMax:dap[i]' in wxparse and 'appMax:dap[0]' in wxparse)
wxopen = func_src(html, 'v163WxOpen')
wxset = func_src(html, 'v163WxSetCountry')
check('v163WxOpen · v163WxSetCountry — 도시 검색 상태 초기화(v219WxReset) · v163WxRefresh — 도시 재조회',
      'v219WxReset' in wxopen and 'v219WxReset' in wxset
      and 'v219WxCityRefresh' in func_src(html, 'v163WxRefresh')
      and 'v219WxPaint' in func_src(html, 'v163WxPaint'))
check('도시 날씨가 도착하면 로딩 안내(v219Searching)도 지운다 — v163WxClearLoading',
      'v219Searching' in func_src(html, 'v163WxClearLoading'))
check('공항 혼잡도 창 아래 #v219AirSvc (airportScroll 안 · airportBar 앞)',
      'id="v219AirSvc"' in html and html.find('id="v202ApLists"') < html.find('id="v219AirSvc"') < html.find('id="airportBar"'))
check('공항 다시 칠하기(v163AirportRepaint) · 공항 열기(v163ApOpenModal) → v219AirSvcPaint',
      'v219AirSvcPaint' in func_src(html, 'v163AirportRepaint') and 'v219AirSvcPaint' in func_src(html, 'v163ApOpenModal'))
check('🎒 짐 체크리스트(v215HtmlPack) 에 v219SvcCardHtml(\'pack\')', "v219SvcCardHtml('pack')" in func_src(html, 'v215HtmlPack'))

i18n_txt = cut('  var V215_I18N = {', '\n  };', html)
check('V215_I18N v219 옷차림·신발 문구 — 더운/선선/쌀쌀/추운 4구간 + 비 소식',
      all(any(k in line for line in i18n_txt.split('\n')) for k in [
          "v219ClothHot:{ko:'린넨/반팔·반바지·통풍 원피스'",
          "v219ShoeHot:{ko:'아쿠아슈즈·스포츠 샌들·통풍 메쉬 운동화'",
          "v219ExtraHot:{ko:'선크림·선글라스·휴대용 선풍기'",
          "v219ClothMild:{ko:'긴팔·가디건/바람막이·얇은 겉옷'",
          "v219ShoeMild:{ko:'편한 워킹화·스니커즈'",
          "v219ClothChilly:{ko:'니트·경량 패딩·트렌치/자켓'",
          "v219ShoeChilly:{ko:'가죽 스니커즈·앵클부츠'",
          "v219ClothCold:{ko:'히트텍/발열내의·기모·두꺼운 롱패딩'",
          "v219ShoeCold:{ko:'방한부츠·털어그·미끄럼방지 워커'",
          "v219ExtraCold:{ko:'핫팩·목도리·장갑'",
          "v219RainCloth:{ko:'방수 자켓·접이식 우산'",
          "v219RainShoe:{ko:'방수 슈즈·레인부츠·여분 양말'"]))
check('V215_I18N v219 구간 라벨 — 25°C 이상 · 15~24°C · 6~14°C · 5°C 이하 + 비 소식',
      all(any(k in line for line in i18n_txt.split('\n')) for k in ["v219BandHot:{ko:'🔥 더운 지역 (25°C 이상)'",
          "v219BandMild:{ko:'🌤️ 선선한 지역 (15~24°C)'", "v219BandChilly:{ko:'🍂 쌀쌀한 지역 (6~14°C)'",
          "v219BandCold:{ko:'❄️ 추운 지역 (5°C 이하)'", "v219RainHead:{ko:'☔ 비 소식이 있어요!'"]))
check('V215_I18N 쇼핑 버튼 — 🛍️ 쿠팡 · 💚 네이버 쇼핑 · 🖤 무신사',
      "v219Coupang:{ko:'🛍️ 쿠팡'" in i18n_txt and "v219Naver:{ko:'💚 네이버 쇼핑'" in i18n_txt and "v219Musinsa:{ko:'🖤 무신사'" in i18n_txt)
new_keys = ['v219WxHead', 'v219CityPh', 'v219SearchBtn', 'v219HereBtn', 'v219CityNeed', 'v219Searching', 'v219CityNotFound', 'v219CityFail',
            'v219GearHead', 'v219BandHot', 'v219BandMild', 'v219BandChilly', 'v219BandCold', 'v219TodayTpl', 'v219FeelsTpl',
            'v219ClothLab', 'v219ShoeLab', 'v219ExtraLab', 'v219ClothHot', 'v219ShoeHot', 'v219ExtraHot', 'v219ClothMild', 'v219ShoeMild',
            'v219ClothChilly', 'v219ShoeChilly', 'v219ClothCold', 'v219ShoeCold', 'v219ExtraCold', 'v219RainHead', 'v219RainCloth', 'v219RainShoe',
            'v219ShopHead', 'v219Coupang', 'v219Naver', 'v219Musinsa', 'v219QHot', 'v219QMild', 'v219QChilly', 'v219QCold', 'v219QRain',
            'v219PackSvcHead', 'v219EsimHead', 'v219InsHead', 'v219BagHead', 'v219AirSvcHead', 'v219LoungeHead', 'v219TourHead',
            'v219Usimsa', 'v219Airalo', 'v219Maltok', 'v219Mybank', 'v219Kakaoins', 'v219Assistcard', 'v219Bounce', 'v219Thelounge', 'v219Klook', 'v219Myrealtrip']
starts = [(m.start(), m.group(1)) for m in re.finditer(r"^\s{4}(\w+):\{", i18n_txt, re.M)]
keys = [k for _, k in starts]
check('V215_I18N 새 v219 키 57개 모두 존재', len(new_keys) == 57 and all(k in keys for k in new_keys),
      str([k for k in new_keys if k not in keys][:6]))
bad7 = []
nohang = []
for idx, (pos, k) in enumerate(starts):
    end = starts[idx + 1][0] if idx + 1 < len(starts) else len(i18n_txt)
    body = i18n_txt[pos:end]
    for lg in ['ko'] + NONKO:
        mm = re.search(r"(?:^|[,{\s])%s:\s*'((?:[^'\\]|\\.)*)'" % lg, body, re.S)
        if not mm or not mm.group(1).strip():
            bad7.append((k, lg))
        elif lg != 'ko' and HANGUL.search(mm.group(1)):
            nohang.append((k, lg))
check('V215_I18N 모든 키 7개 국어 값 · 비한국어 한글 0건', not bad7 and not nohang, str((bad7[:3], nohang[:3])))
check('V219_AFFILIATE 구조 — 쇼핑 3 + 서비스 10개 제휴 자리',
      "var V219_AFFILIATE = { coupang:'', naver:'', musinsa:'', usimsa:'', airalo:'', maltok:'', mybank:'', kakaoins:'', assistcard:'', bounce:'', thelounge:'', klook:'', myrealtrip:'' };" in html)
check('V219_SERVICES · V219_SVC_GROUPS — pack(eSIM·보험·짐 보관) / air(라운지·픽업·투어)',
      "var V219_SERVICES = {" in html and "var V219_SVC_GROUPS = [" in html
      and "usimsa:{ grp:'esim'" in html and "airalo:{ grp:'esim'" in html and "maltok:{ grp:'esim'" in html
      and "mybank:{ grp:'ins'" in html and "kakaoins:{ grp:'ins'" in html and "assistcard:{ grp:'ins'" in html
      and "bounce:{ grp:'bag'" in html and "thelounge:{ grp:'lounge'" in html and "klook:{ grp:'tour'" in html and "myrealtrip:{ grp:'tour'" in html
      and "{ id:'pack', headKey:'v219PackSvcHead'" in html and "{ id:'air', headKey:'v219AirSvcHead'" in html)
check('서비스 URL — 유심사·Airalo·말톡 / 마이뱅크·카카오페이손해보험·어시스트카드 / Bounce / 더라운지·클룩·마이리얼트립',
      all(u in html for u in ['https://www.usimsa.com/', 'https://www.airalo.com/ko', 'https://www.maaltalk.com/',
                               'https://www.mibankins.com/travel', 'https://kakaopayinscorp.co.kr/products/FAA001', 'https://www.assistcard.co.kr/',
                               'https://bounce.com/', 'https://www.theloungemembers.com/', 'https://www.klook.com/ko/', 'https://www.myrealtrip.com/']))
check('모든 바로가기 버튼 — data-v215-act="url" → v215OpenUrl → AND.openExternalUrl · 날씨/공항 창 클릭 위임(v219OnModalClick)',
      'data-v215-act="url" data-v219-svc=' in html and 'data-v215-act="url" data-v219-shop=' in html
      and 'v215OpenUrl(u)' in func_src(html, 'v219OnModalClick')
      and "AND.openExternalUrl" in func_src(html, 'v215OpenUrl')
      and "addEventListener('click', v219OnModalClick)" in html)

# ---- v219 추가 지시: 🆘 SOS 와 여권 지문잠금 분리 · 🪪 입국심사 부채꼴에 🔒 여권 정보 ----
sos_m = cut('<div id="sosModal" hidden>', '<!-- ==== /v158 🆘 긴급·대사관 ==== -->', html)
check('🆘 #sosModal 안에 비상 연락처·SOS 문구 설정 카드(#v219SosEmerCard) — 입력칸 2개 + 💾 저장 · ↺ 기본 문구',
      'id="v215SosQuick"' in sos_m and 'id="v219SosEmerCard"' in sos_m and 'id="v219SosEmerContacts"' in sos_m
      and 'id="v219SosEmerMsg"' in sos_m and 'id="v219SosEmerSaveBtn"' in sos_m and 'id="v219SosEmerResetBtn"' in sos_m
      and sos_m.find('id="v215SosQuick"') < sos_m.find('id="v219SosEmerCard"') < sos_m.find('id="sosHint"'))
def nocomment(src):
    return re.sub(r'/\*.*?\*/', '', re.sub(r'(?m)^\s*//.*$', '', src or ''), flags=re.S)
sos_open_emer = nocomment(func_src(html, 'v215SosOpenEmer'))
check('v215SosOpenEmer — vaultOpen() 대신 #sosModal(sosOpen) + #v219SosEmerCard 로 안내 · vaultOpen 미호출',
      'vaultOpen' not in sos_open_emer and 'sosOpen' in sos_open_emer and 'v219SosEmerCard' in sos_open_emer and 'v219SosEmerContacts' in sos_open_emer,
      sos_open_emer[:90].replace('\n', ' '))
sos_hold = nocomment(func_src(html, 'v215SosHold'))
sos_open = nocomment(func_src(html, 'sosOpen'))
check('v215SosHold · sosOpen — 지문/여권 잠금(vaultOpen · v202LockGate · passportUnlock) 없음 · sosOpen 이 비상연락처 카드 칠함',
      'vaultOpen' not in sos_hold and 'v202LockGate' not in sos_hold and 'passportUnlock' not in sos_hold
      and 'v215SosOpenEmer' in sos_hold
      and 'vaultOpen' not in sos_open and 'v202LockGate' not in sos_open and 'passportUnlock' not in sos_open
      and 'v215EmerPaint' in sos_open)
emer_paint = func_src(html, 'v215EmerPaint')
check('v215EmerPaint — 여권 정보 카드와 SOS 창 카드(#v219SosEmer*)를 같은 저장소(jb215_sos_v1 · v215EmerGet)로 함께 칠한다',
      'v219SosEmerPaint' in emer_paint and "V215_EMERG_KEY = 'jb215_sos_v1'" in html
      and 'v219EmerSave' not in html and 'function v219SosEmerSave(' in html and 'function v219SosEmerPaint(' in html
      and 'v215EmerSave(' in func_src(html, 'v219SosEmerSave') and 'v215EmerGet()' in func_src(html, 'v219SosEmerPaint'))
imm_seg = cut("key:'imm'", '] },', cut('  var V215_FANS = [', '  var V215_WX_FAN =', html))
check('🔒 여권 정보(vault)는 v234 서랍 도구(v306 안전·스캠 그룹)로 이동 · q_vault',
      "{ id:'vault', ico:'🔒', k:'q_vault', g:'safe' }" in html and "q_vault:{ko:'🔒 여권 정보'" in i18n_txt)
v215run_src = func_src(html, 'v215Run')
check('부채꼴 여권 정보 항목 클릭(v215Run(\'vault\')) → vaultOpen()',
      "if(a === 'vault')" in v215run_src and 'vaultOpen()' in v215run_src)

# ======================================================================
print('\n[③ quickjs — 도시 검색 · 맞춤 옷차림·신발 카드 · 쇼핑/서비스 링크 · 클릭 경로]')
_s = html.find('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴 · 🌤️ 날씨/🆘 SOS 퀵 메뉴 · 비상 연락처 · 라이브 HUD')
_e = html.find('/* ==== /v215 ==== */', _s)
V215_JS = html[_s:_e]
check('v215+v216+v217+v218+v219 JS 블록 추출', len(V215_JS) > 120000 and V215_JS.startswith('/* ==== v215')
      and 'function v219WxSearch' in V215_JS and 'function v219GearHtml' in V215_JS and 'function v219SvcCardHtml' in V215_JS,
      str(len(V215_JS)))


def flush(ctx, n=400):
    for _ in range(n):
        try:
            if not ctx.execute_pending_job():
                break
        except Exception as e:
            print('   job err', str(e)[:160])
            break


def js_str(s):
    return json.dumps(s, ensure_ascii=False)


MOCK = r'''
var __mkClass = function(){ var set={}; return { add:function(c){ set[c]=1; }, remove:function(c){ delete set[c]; }, contains:function(c){ return !!set[c]; }, list:function(){ return Object.keys(set); } }; };
function __mkEl(id){
  var e = { id:id, style:{ setProperty:function(k,v){ this[k]=v; } }, _l:{}, _attrs:{}, classList:__mkClass(), hidden:false, innerHTML:'', textContent:'', value:'', placeholder:'', title:'', scrollTop:0, offsetWidth:10, disabled:false,
    addEventListener:function(t,f){ (this._l[t] = this._l[t] || []).push(f); },
    setAttribute:function(k,v){ this._attrs[k]=String(v); },
    getAttribute:function(k){ return this._attrs[k] != null ? this._attrs[k] : null; },
    querySelector:function(sel){ return null; },
    querySelectorAll:function(sel){ return []; },
    getBoundingClientRect:function(){ return { left:10, top:10, width:96, height:96, right:106, bottom:106 }; },
    scrollIntoView:function(){}, focus:function(){}
  };
  return e;
}
var __els = {};
function __el2(id){ if(!__els[id]) __els[id]=__mkEl(id); return __els[id]; }
['v215Fan','v215FanHub','v215FanItems','v215FanMask','v215Tool','v215ToolScroll','v215ToolTitle','v215ToolCloseBtn',
 'v217LiveCard','v217LiveToast','v215LiveModes','liveFullHint','liveFullVideo','liveFullText','liveFullScroll','liveFullCloseBtn',
 'v215EmerSaveBtn','v215EmerResetBtn','v215EmerContacts','v215SosMsg','v215EmerHead','v215EmerHint','v215EmerContactsLab','v215EmerMsgLab',
 'v215SosQuick','v215SosLocBtn','v215SosPoliceBtn','v215SosSymptomBtn','v215SosEmbBtn','aiLiveBtn','hubWeatherBtn','v210HubBtn','aiSosBtn',
 'hubVaultBtn','v215WxAdvice','v215EmerCard','weatherScroll','weatherPlugBox','v215FxIn','v215FxOut','v215FxRate','v215FxSrc','v215PackHead',
 'v215PackBar','v193TaxiHotelBtn','v205RestFolder','v205PrepFolder','v210AirFolder','hubViewerBtn','v210TransitBtn',
 'v216MichCity','v216MichStatus','v216MichList','v215SmokeQ','v215SmokeAiAns','aiConnectModal',
 'v218IntChips','v218AddRow','v218AddInp','v218Tabs','v218SpotPlace','v218SpotLocMsg','v218SpotKeyNoticeWrap','v218SpotStatus','v218SpotList','v218SpotCity',
 'v218HotelKeyNoticeWrap','v218HotelCity','v218HotelPlace','v218HotelLocMsg','v218HotelTabs','v218HotelStatus','v218HotelList',
 'weatherModal','airportModal','v219WxSearchHead','v219WxCity','v219WxSearchBtn','v219WxHereBtn','v219WxMsg','v219WxGear','v219AirSvc',
 'weatherPlace','weatherStatus',
 'sosModal','vaultModal','v219SosEmerCard','v219SosEmerHead','v219SosEmerHint','v219SosEmerContactsLab','v219SosEmerContacts',
 'v219SosEmerMsgLab','v219SosEmerMsg','v219SosEmerSaveBtn','v219SosEmerResetBtn'].forEach(__el2);
__els['v205PrepFolder'].getBoundingClientRect = function(){ return { left:24, top:180, width:96, height:110, right:120, bottom:290 }; };
var __store = {};
var localStorage = { getItem:function(k){ return __store[k]==null ? null : __store[k]; }, setItem:function(k,v){ __store[k]=String(v); }, removeItem:function(k){ delete __store[k]; } };
var __timers = [], __seq = 0;
function setTimeout(fn, ms){ var id=++__seq; __timers.push({id:id, fn:fn, ms:ms, dead:false}); return id; }
function clearTimeout(id){ for(var i=0;i<__timers.length;i++) if(__timers[i].id===id) __timers[i].dead=true; }
var __intervals = [];
function setInterval(fn, ms){ var id=++__seq; __intervals.push({id:id, fn:fn, dead:false}); return id; }
function clearInterval(id){ for(var i=0;i<__intervals.length;i++) if(__intervals[i].id===id) __intervals[i].dead=true; }
function __runTimers(minMs, maxMs){ var list=__timers.slice(); for(var i=0;i<list.length;i++){ var t=list[i]; if(t.dead) continue; if(t.ms>=minMs && t.ms<=maxMs){ t.dead=true; t.fn(); } } }
var document = { getElementById:function(id){ return __els[id] || null; }, body:{ classList:__mkClass() }, documentElement:{ clientWidth:400, clientHeight:800 }, activeElement:null, addEventListener:function(){}, querySelectorAll:function(){ return []; } };
var __winL = {};
var __opened = [], __vib = [], __copied = [], __toasts = [], __sms = [], __ext = [], __calls = [], __big = [], __spoke = [], __aiLive = 0;
var __vaultCalls = [], __bioCalls = [], __sosOpenCalls = [];
var window = { innerWidth:400, innerHeight:800, addEventListener:function(t,f){ (__winL[t]=__winL[t]||[]).push(f); }, open:function(u){ __opened.push(u); return true; },
  AndroidNative:{ passportUnlock:function(){ __bioCalls.push(1); return 'asked'; } } };
function vaultOpen(){ __vaultCalls.push(1); try{ __els['vaultModal'].hidden = false; }catch(e){} return true; }
function sosOpen(cc){ __sosOpenCalls.push(cc); try{ __els['sosModal'].hidden = false; }catch(e){} try{ if(typeof v215EmerPaint === 'function') v215EmerPaint(); }catch(e2){} return true; }
function sosClose(){ try{ __els['sosModal'].hidden = true; }catch(e){} return true; }
var __geoCity = 'Bangkok';
var navigator = { vibrate:function(ms){ __vib.push(ms); }, clipboard:{ writeText:function(t){ __copied.push(t); return Promise.resolve(); } },
  geolocation:{ getCurrentPosition:function(ok, err, o){ ok({coords:{latitude:35.8333, longitude:128.6199}}); } } };
var location = { href:'' };
function toast(m){ __toasts.push(m); }
var uiLang = 'ko';
var __cc = 'TH';
function v160UiLang(){ return uiLang; }
function v160T(k, d){ return d == null ? k : d; }
function v164T(k, d){ return d == null ? k : d; }
function v164F(k, vars, d){ return d == null ? k : d; }
function taxiHere(){ return __cc; }
var AND = { openExternalUrl:function(u){ __ext.push(u); return true; }, openSms:function(p,b){ __sms.push({p:p,b:b}); return true; } };
var SOS_CALL_CENTER = '+82-02-3210-0404';
var SOS_COUNTRIES = [{ code:'TH', flag:'🇹🇭', name:'태국', cards:[{ flag:'🇹🇭', title:'주태국 대한민국 대사관', tel:'+66-2-481-6000', urg:'+66-81-914-5803', local:[{lab:'경찰',tel:'191'},{lab:'구급',tel:'1669'}] }] }];
function sosFind(cc){ cc=String(cc||'').toUpperCase(); for(var i=0;i<SOS_COUNTRIES.length;i++) if(SOS_COUNTRIES[i].code===cc) return SOS_COUNTRIES[i]; return null; }
function sosCcName(code, ko){ return ko; }
function sosEmbKey(){ return 'sosTitle'; }
function sosLabKey(l){ return ''; }
function sosVt(k, d){ return d == null ? k : d; }
function sosHere(){ return __cc; }
function sosCardLang(){ return 'th'; }
function sosCall(n){ __calls.push(n); return true; }
function sosCopyLoc(){ return true; }
var __wxStatus = '', __wxFetch = [], __wxLoadCount = 0, __wxNext = null, __wxSelCc = [];
var wxLast = null, wxCc = 'TH', wxName = '';
var HUB_CAPITALS = { TH:{ko:'방콕', en:'Bangkok', flag:'🇹🇭', lat:13.7563, lon:100.5018, utc:7},
  JP:{ko:'도쿄', en:'Tokyo', flag:'🇯🇵', lat:35.6762, lon:139.6503, utc:9},
  KR:{ko:'서울', en:'Seoul', flag:'🇰🇷', lat:37.5665, lon:126.9780, utc:9} };
var HUB_PLUGS = { TH:{v:220,hz:50,types:'A/B/C/O',verdict:'ok'}, JP:{v:110,hz:50,types:'A/B',verdict:'need'}, KR:{v:220,hz:60,types:'C/F',verdict:'ok'} };
function v163WxDowName(d){ return '월'; }
function v163T(k, d){ return d == null ? k : d; }
function v163Cc(){ return __cc; }
function v163WxStatus(t){ __wxStatus = String(t == null ? '' : t); return true; }
function v163WxSelectPaint(){ __wxSelCc.push(wxCc); return true; }
function v163WxFetch(lat, lon, cc){
  __wxFetch.push({ lat:lat, lon:lon, cc:cc });
  if(cc) wxCc = cc;
  if(__wxNext){ wxLast = __wxNext; try{ v219WxPaint(); }catch(e){} }
  return 'https://api.open-meteo.com/v1/forecast';
}
function v163WxLoad(useGps){ __wxLoadCount++; return true; }
function v163WxOpen(cc){ return true; }
function v169PlacesOpen(k){ return true; }
function v163Chat(l){ return true; }
function jbTripOpen(){ return true; }
function taxiOpen(cc){ return true; }
function v163Open(u){ __opened.push(u); return true; }
function v210ForkClose(){ return true; }
function v169Geo(cb){ cb({lat:35.8, lon:128.6}); return true; }
function openBigShow(){}
function speakText(){}
function stopSpeak(){}
function v163WxGeoName(lat, lon, cb){ cb(__geoCity); }
function startAiLive(){ __aiLive++; }
function stopAiLive(){ __stopLive = (__stopLive||0)+1; }
var __stopLive = 0;
var GEMINI_MODELS = ['gemini-3.5-flash-lite', 'gemini-2.5-flash-lite', 'gemini-3.8-flash'];
function langDisplayName(code, loc){ return (code === 'ko') ? 'Korean' : 'English'; }
var __provider = 'gemini', __ownKey = '', __aiKey = true;
function getAiProvider(){ return __provider; }
function getAiKey(p){ return (p === 'gemini') ? __ownKey : ''; }
function getAiKeyRaw(p){ return (p === 'gemini') ? __ownKey : ''; }
function aiHasKey(){ return (__aiKey || !!__ownKey); }
var __aiPrompts = [], __aiNext = '[]', __aiReject = false;
function callAiProvider(p, img, o){ __aiPrompts.push({ p:p, o:o || null }); if(__aiReject) return Promise.reject(new Error('ai_fail')); return Promise.resolve(__aiNext); }
/* --- fetch 모의: 지오코딩(도시 검색) + 그라운딩 + Nominatim --- */
var __fetchCalls = [], __geoQueries = [], __geoMode = 'ok', __groundReply = null;
var __GEO_DB = {
  '방콕': { name:'Bangkok', latitude:13.75, longitude:100.5, country:'Thailand', country_code:'TH' },
  'bangkok': { name:'Bangkok', latitude:13.75, longitude:100.5, country:'Thailand', country_code:'TH' },
  '삿포로': { name:'Sapporo', latitude:43.06, longitude:141.35, country:'Japan', country_code:'JP' },
  'tokyo': { name:'Tokyo', latitude:35.68, longitude:139.65, country:'Japan', country_code:'JP' },
  'sydney': { name:'Sydney', latitude:-33.87, longitude:151.21, country:'Australia', country_code:'AU' }
};
function __resp(status, bodyText){
  return Promise.resolve({ ok:(status >= 200 && status < 300), status:status,
    text:function(){ return Promise.resolve(bodyText); },
    json:function(){ return Promise.resolve(JSON.parse(bodyText)); } });
}
function fetch(url, opts){
  url = String(url);
  __fetchCalls.push({ url:url, opts:opts || null });
  if(url.indexOf('geocoding-api.open-meteo.com') >= 0){
    var gm = /[?&]name=([^&]+)/.exec(url);
    var gq = gm ? decodeURIComponent(gm[1]) : '';
    __geoQueries.push({ url:url, q:gq });
    if(__geoMode === 'reject') return Promise.reject(new Error('net_fail'));
    if(__geoMode === 'none') return __resp(200, JSON.stringify({ results:[] }));
    var r = __GEO_DB[String(gq).trim().toLowerCase()] || __GEO_DB[String(gq).trim()] || null;
    return __resp(200, JSON.stringify({ results: r ? [r] : [] }));
  }
  if(url.indexOf('generativelanguage.googleapis.com') >= 0){
    var g = __groundReply || { status:200, body:'{}' };
    return __resp(g.status, g.body);
  }
  if(url.indexOf('nominatim.openstreetmap.org') >= 0){
    return __resp(200, '[]');
  }
  return __resp(200, '{}');
}
var JB136 = { FX_FALLBACK:{ THB:38, KRW:1, JPY:9.3, USD:1400, EUR:1500, CNY:195, VND:0.055, SGD:1050, TWD:43, AUD:900, GBP:1780, HKD:180, MYR:315 },
  fxConvert:function(v, from, to, rates, man){ var rf = rates[from] || 0, rt = rates[to] || 0; if(!(rf > 0) || !(rt > 0)) return null; return { amount:v * rf / rt, rate:rf / rt }; },
  fxMoney:function(n, cur){ return Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',') + cur; } };
window.jbFx = { home:function(){ return 'KRW'; }, local:function(){ return 'THB'; }, rates:function(){ return { THB:38, KRW:1 }; }, manual:function(){ return null; } };
var __out = {};
'''

ctx = quickjs.Context()
ctx.eval(MOCK)
ctx.eval(V215_JS)
flush(ctx)

# ---- ③-1 노출 · URL 빌더 · 서비스 카드 ----
S1 = r'''
__out = {};
var J219 = window.jb219;
__out.has = (typeof J219 === 'object' && J219 !== null && typeof window.jb215 === 'object');
__out.geo = J219.geoUrl('방콕');
__out.geoEn = (function(){ uiLang = 'en'; var u = J219.geoUrl('Tokyo'); uiLang = 'ko'; return u; })();
__out.shopC = J219.shopUrl('coupang', '반팔 린넨');
__out.shopN = J219.shopUrl('naver', '반팔 린넨');
__out.shopM = J219.shopUrl('musinsa', '반팔 린넨');
J219.AFFILIATE.coupang = 'aff123';
J219.AFFILIATE.airalo = 'https://partner.example/airalo';
__out.shopCaff = J219.shopUrl('coupang', '반팔');
__out.svcAiraloAff = J219.svcUrl('airalo');
J219.AFFILIATE.coupang = ''; J219.AFFILIATE.airalo = '';
__out.svc = {};
['usimsa','airalo','maltok','mybank','kakaoins','assistcard','bounce','thelounge','klook','myrealtrip'].forEach(function(id){ __out.svc[id] = J219.svcUrl(id); });
var pack = J219.svcCardHtml('pack');
var air = J219.svcCardHtml('air');
__out.pack = pack; __out.air = air;
__out.packBtns = pack.split('data-v215-act="url"').length - 1;
__out.airBtns = air.split('data-v215-act="url"').length - 1;
__out.toolPack = window.jb215.toolHtml('pack');
J219.airSvcPaint();
__out.airBox = __els['v219AirSvc'].innerHTML;
JSON.stringify(__out);
'''
d1 = json.loads(ctx.eval(S1))
check('quickjs: jb219 초기화 · 지오코딩 URL — geocoding-api.open-meteo.com/v1/search · name 인코딩 · count=1 · language',
      d1.get('has') is True
      and d1.get('geo', '').startswith('https://geocoding-api.open-meteo.com/v1/search?name=%EB%B0%A9%EC%BD%95&count=1&language=ko')
      and 'language=en' in d1.get('geoEn', ''), str(d1.get('geo'))[:120])
check('quickjs: 쇼핑 URL 빌더 — 쿠팡 · 네이버 쇼핑 · 무신사 검색어 인코딩',
      d1.get('shopC') == 'https://m.coupang.com/nm/search?q=' + '%EB%B0%98%ED%8C%94%20%EB%A6%B0%EB%84%A8'
      and d1.get('shopN') == 'https://msearch.shopping.naver.com/search/all?query=' + '%EB%B0%98%ED%8C%94%20%EB%A6%B0%EB%84%A8'
      and d1.get('shopM') == 'https://www.musinsa.com/search/goods?keyword=' + '%EB%B0%98%ED%8C%94%20%EB%A6%B0%EB%84%A8',
      str(d1.get('shopC'))[:80])
check('quickjs: V219_AFFILIATE — 추적값은 &aff= 로 붙고 전체 URL 은 그대로 대체',
      d1.get('shopCaff') == 'https://m.coupang.com/nm/search?q=%EB%B0%98%ED%8C%94&aff=aff123'
      and d1.get('svcAiraloAff') == 'https://partner.example/airalo', str(d1.get('shopCaff')))
svc = d1.get('svc', {})
check('quickjs: 서비스 10곳 URL — 유심사·Airalo·말톡 / 마이뱅크·카카오페이손해보험·어시스트카드 / Bounce / 더라운지·클룩·마이리얼트립',
      svc.get('usimsa') == 'https://www.usimsa.com/' and svc.get('airalo') == 'https://www.airalo.com/ko' and svc.get('maltok') == 'https://www.maaltalk.com/'
      and svc.get('mybank') == 'https://www.mibankins.com/travel' and svc.get('kakaoins') == 'https://kakaopayinscorp.co.kr/products/FAA001'
      and svc.get('assistcard') == 'https://www.assistcard.co.kr/' and svc.get('bounce') == 'https://bounce.com/'
      and svc.get('thelounge') == 'https://www.theloungemembers.com/' and svc.get('klook') == 'https://www.klook.com/ko/'
      and svc.get('myrealtrip') == 'https://www.myrealtrip.com/', str(svc))
pk = d1.get('pack') or ''
ai = d1.get('air') or ''
check('quickjs: 🎒 짐 체크리스트 카드 — 📶 해외 eSIM·유심(유심사·Airalo·말톡) · 🛡️ 여행자 보험(마이뱅크·카카오페이손해보험·어시스트카드) · 🧳 짐 보관(Bounce(바운스))',
      all(k in pk for k in ['🧳 여행 준비 알짜 서비스', '📶 해외 eSIM · 유심', '유심사', 'Airalo', '말톡', '🛡️ 여행자 보험', '마이뱅크', '카카오페이손해보험', '어시스트카드', '🧳 짐 보관', 'Bounce(바운스)'])
      and d1.get('packBtns') == 7 and 'id="v219Svc_pack"' in pk and 'https://www.usimsa.com/' in pk and 'https://bounce.com/' in pk,
      str(d1.get('packBtns')))
check('quickjs: 🛫 공항 혼잡도 카드 — v229 🛋️ 공항 라운지 제거 · v299 트립닷컴(Trip.com)·KKday·Airalo 추가(클룩·마이리얼트립·트립닷컴·KKday·Airalo 5곳) + 둥근 앱 아이콘 SVG',
      all(k in ai for k in ['🛫 알짜 공항 서비스', '🎫 공항 픽업 · 투어', '클룩(Klook)', '마이리얼트립', '트립닷컴(Trip.com)', 'KKday', 'Airalo'])
      and '🛋️ 공항 라운지' not in ai and 'https://www.theloungemembers.com/' not in ai
      and d1.get('airBtns') == 5 and 'id="v219Svc_air"' in ai
      and ai.count('v219appsvg') == 5 and 'https://www.trip.com/' in ai and 'https://www.kkday.com/ko/' in ai,
      str(d1.get('airBtns')))
check('quickjs: 모든 카드 버튼 data-v215-act="url" · v215HtmlPack 에 카드 포함 · v219AirSvcPaint 가 #v219AirSvc 채움',
      'data-v215-act="url"' in pk and 'data-v215-act="url"' in ai
      and 'id="v219Svc_pack"' in (d1.get('toolPack') or '')
      and 'id="v219Svc_air"' in (d1.get('airBox') or ''), '')

# ---- ③-2 옷차림·신발 모델 (임계값 · 비 소식) ----
S2 = r'''
__out = {};
var J = window.jb219;
function samples(max, min, appMax, code, pop, days){ return { max:max, min:min, appMax:appMax, code:code, days:(days || [{ max:max, min:min, appMax:appMax, code:code, pop:pop }]) }; }
__out.hot = J.gearBand(25); __out.hot2 = J.gearBand(31.4);
__out.mild = J.gearBand(24.9); __out.mild2 = J.gearBand(15);
__out.chilly = J.gearBand(14); __out.chilly2 = J.gearBand(6);
__out.cold = J.gearBand(5); __out.cold2 = J.gearBand(-3);
__out.m1 = J.gearModel(samples(31, 24, 35, 0, 10));
__out.m2 = J.gearModel(samples(20, 11, 20, 1, 20));
__out.m3 = J.gearModel(samples(10, 2, 8, 3, 30));
__out.m4 = J.gearModel(samples(2, -5, -4, 71, 60));
__out.m5 = J.gearModel(samples(22, 15, 22, 61, 10));
__out.m6 = J.gearModel(samples(22, 15, 22, 0, 55));
__out.m7 = J.gearModel({ max:18, min:9, appMax:17, code:0, days:[{max:18,min:9,code:0,pop:10},{max:18,min:9,code:0,pop:10},{max:17,min:8,code:80,pop:70}] });
__out.m8 = J.gearModel(null);
__out.qHot = J.gearQuery(__out.m1);
__out.qHotRain = J.gearQuery(J.gearModel(samples(30, 25, 34, 65, 80)));
JSON.stringify(__out);
'''
d2 = json.loads(ctx.eval(S2))
check('quickjs: 기온 구간 경계 — 25° 이상 hot · 24.9~15° mild · 14~6° chilly · 5° 이하 cold',
      d2.get('hot') == 'hot' and d2.get('hot2') == 'hot' and d2.get('mild') == 'mild' and d2.get('mild2') == 'mild'
      and d2.get('chilly') == 'chilly' and d2.get('chilly2') == 'chilly' and d2.get('cold') == 'cold' and d2.get('cold2') == 'cold')
check('quickjs: gearModel — band · max/min/appMax · 비 코드(61·71·80) · 강수확률 50%+ · 7일 앞 비 소식까지',
      d2['m1']['band'] == 'hot' and d2['m1']['rain'] is False and d2['m1']['appMax'] == 35
      and d2['m2']['band'] == 'mild' and d2['m3']['band'] == 'chilly' and d2['m4']['band'] == 'cold' and d2['m4']['rain'] is True
      and d2['m5']['rain'] is True and d2['m6']['rain'] is True and d2['m7']['rain'] is True and d2['m8'] is None
      and d2['m7']['wetDays'] == [2], str(d2.get('m7')))
check('quickjs: gearQuery — 구간별 키워드(+비 소식이면 우비·방수 키워드 추가)',
      '여름 린넨 반팔 반바지 아쿠아슈즈 샌들' == d2.get('qHot') and '우비' in (d2.get('qHotRain') or '')
      and '방수자켓' in (d2.get('qHotRain') or ''), str(d2.get('qHotRain')))

# ---- ③-3 옷차림·신발 카드 HTML (4구간 + 비) · 쇼핑 버튼 ----
S3 = r'''
__out = {};
var J = window.jb219;
function setWx(max, min, appMax, code, pop, days){ wxLast = { temp:max, feels:appMax, humid:50, wind:1, code:code, curTime:'', max:max, min:min, appMax:appMax, days:(days || [{ max:max, min:min, appMax:appMax, code:code, pop:pop }]), hours:[], uv:1, off:25200, tz:'' }; }
uiLang = 'ko';
setWx(31, 24, 35, 0, 10); __out.hot = J.gearHtml();
setWx(20, 11, 20, 1, 20); __out.mild = J.gearHtml();
setWx(10, 2, 8, 3, 30); __out.chilly = J.gearHtml();
setWx(2, -5, -4, 71, 60); __out.cold = J.gearHtml();
setWx(26, 20, 29, 61, 80); __out.rain = J.gearHtml();
setWx(22, 15, 22, 0, 10, [{max:22,min:15,code:0,pop:10},{max:22,min:15,code:0,pop:10},{max:21,min:14,code:80,pop:70}]); __out.rainLater = J.gearHtml();
/* 카드 색인 — 강조 표시 확인 */
wxLast = null; __out.none = J.gearHtml();
JSON.stringify(__out);
'''
d3 = json.loads(ctx.eval(S3))
hot = d3.get('hot') or ''
check('quickjs: 🔥 더운 지역(25°C 이상) 카드 — 린넨/반팔·반바지·통풍 원피스 · 아쿠아슈즈·스포츠 샌들·통풍 메쉬 운동화 · 선크림·선글라스·휴대용 선풍기',
      all(k in hot for k in ['👕 기온·날씨 맞춤 옷차림 · 신발', '🔥 더운 지역 (25°C 이상)', '최고 31°', '최저 24°', '체감 35°',
                             '린넨/반팔·반바지·통풍 원피스', '아쿠아슈즈·스포츠 샌들·통풍 메쉬 운동화', '선크림·선글라스·휴대용 선풍기'])
      and 'v219GearRain' not in hot, hot[:90])
mild = d3.get('mild') or ''
check('quickjs: 🌤️ 선선/일교차(15~24°C) 카드 — 긴팔·가디건/바람막이·얇은 겉옷 · 편한 워킹화·스니커즈',
      all(k in mild for k in ['🌤️ 선선한 지역 (15~24°C)', '긴팔·가디건/바람막이·얇은 겉옷', '편한 워킹화·스니커즈']) and 'v219ExtraLab' not in mild and '소품' not in mild)
chilly = d3.get('chilly') or ''
check('quickjs: 🍂 쌀쌀한(6~14°C) 카드 — 니트·경량 패딩·트렌치/자켓 · 가죽 스니커즈·앵클부츠',
      all(k in chilly for k in ['🍂 쌀쌀한 지역 (6~14°C)', '니트·경량 패딩·트렌치/자켓', '가죽 스니커즈·앵클부츠']) and '소품' not in chilly)
cold = d3.get('cold') or ''
check('quickjs: ❄️ 추운(5°C 이하) 카드 — 히트텍/발열내의·기모·두꺼운 롱패딩 · 방한부츠·털어그·미끄럼방지 워커 · 핫팩·목도리·장갑 + ☔ 비 강조',
      all(k in cold for k in ['❄️ 추운 지역 (5°C 이하)', '히트텍/발열내의·기모·두꺼운 롱패딩', '방한부츠·털어그·미끄럼방지 워커', '핫팩·목도리·장갑',
                              '☔ 비 소식이 있어요!', '방수 자켓·접이식 우산', '방수 슈즈·레인부츠·여분 양말', 'id="v219GearRain"']))
rain = d3.get('rain') or ''
check('quickjs: 비 코드(61)+강수 80% → 비 강조 · 7일 뒤 비 소식(80)도 강조 · 비 없으면 비 칸 없음 · wxLast 없으면 빈 카드',
      'id="v219GearRain"' in rain and '방수 자켓·접이식 우산' in rain
      and 'id="v219GearRain"' in (d3.get('rainLater') or '') and '☔ 비 소식이 있어요!' in (d3.get('rainLater') or '')
      and 'id="v219GearRain"' not in mild and d3.get('none') == '')
check('quickjs: 카드 아래 🛍️ 쿠팡 · 💚 네이버 쇼핑 · 🖤 무신사 — data-v215-act="url" · 구간 검색어(비 오면 우비 포함) URL',
      all(k in hot for k in ['data-v215-act="url" data-v219-shop="coupang"', 'data-v215-act="url" data-v219-shop="naver"', 'data-v215-act="url" data-v219-shop="musinsa"',
                             '🛍️ 쿠팡', '💚 네이버 쇼핑', '🖤 무신사',
                             'https://m.coupang.com/nm/search?q=', 'https://msearch.shopping.naver.com/search/all?query=', 'https://www.musinsa.com/search/goods?keyword='])
      and '%EC%97%AC%EB%A6%84' in hot and '%EC%9A%B0%EB%B9%84' in rain, '')

# ---- ③-4 도시 검색 → 지오코딩 → 기존 예보 조회 / 오류 / 빈 입력 ----
ctx.eval('''
__geoMode = 'ok'; __geoQueries.length = 0; __wxFetch.length = 0; __wxLoadCount = 0; __toasts.length = 0;
__wxNext = { temp:2, feels:-4, humid:60, wind:2, code:71, curTime:'', max:2, min:-5, appMax:-4,
  days:[{ max:2, min:-5, appMax:-4, code:71, pop:60 }, { max:1, min:-6, appMax:-5, code:0, pop:10 }], hours:[], uv:0, off:32400, tz:'Asia/Tokyo' };
__els['v219WxCity'].value = '삿포로';
__out = {};
__out.ret = window.jb219.wxSearch();
''')
flush(ctx)
S4 = r'''
__out.queries = __geoQueries.map(function(q){ return q.url; });
__out.city = window.jb219.city();
__out.msgKey = window.jb219.msgKey();
__out.wxName = wxName; __out.wxCc = wxCc;
__out.fetch = __wxFetch.slice();
__out.status = __wxStatus;
__out.msgHidden = __els['v219WxMsg'].hidden; __out.msgText = __els['v219WxMsg'].textContent;
__out.gear = __els['v219WxGear'].innerHTML; __out.gearHidden = __els['v219WxGear'].hidden;
__out.place = __els['weatherPlace'].textContent;
JSON.stringify(__out);
'''
d4 = json.loads(ctx.eval(S4))
check('quickjs: 도시 검색 → Open-Meteo Geocoding(count=1) 호출 · 좌표·국가 저장 · wxName "Sapporo, Japan" · wxCc JP 매핑',
      d4.get('ret') is True and len(d4.get('queries', [])) == 1
      and 'geocoding-api.open-meteo.com/v1/search?name=%EC%82%BF%ED%8F%AC%EB%A1%9C&count=1&language=ko' in d4['queries'][0]
      and (d4.get('city') or {}).get('lat') == 43.06 and (d4.get('city') or {}).get('lon') == 141.35
      and (d4.get('city') or {}).get('mapped') == 'JP' and d4.get('wxName') == 'Sapporo, Japan' and d4.get('wxCc') == 'JP',
      str(d4.get('city')))
check('quickjs: 찾은 좌표로 기존 Open-Meteo 예보 조회(v163WxFetch) · 응답 후 옷차림 카드(❄️ 추운 지역 + 비) 표시 · 안내 숨김',
      len(d4.get('fetch', [])) == 1 and d4['fetch'][0]['lat'] == 43.06 and d4['fetch'][0]['lon'] == 141.35 and d4['fetch'][0]['cc'] == 'JP'
      and '❄️ 추운 지역 (5°C 이하)' in (d4.get('gear') or '') and '방한부츠' in (d4.get('gear') or '')
      and d4.get('gearHidden') is False and d4.get('msgHidden') is True)
# 빈 입력
ctx.eval("__out = {}; __els['v219WxCity'].value = ''; __geoQueries.length = 0; __out.ret = window.jb219.wxSearch(); __out.toast = __toasts[__toasts.length-1]; __out.geoN = __geoQueries.length; __out.msgKey = window.jb219.msgKey(); JSON.stringify(__out);")
d5 = json.loads(ctx.eval('JSON.stringify(__out)'))
check('quickjs: 빈 도시 이름 → 요청 없음 · "여행지 도시 이름을 입력해 주세요" 안내',
      d5.get('ret') is False and d5.get('geoN') == 0 and '여행지 도시 이름을 입력해 주세요' in (d5.get('toast') or '')
      and d5.get('msgKey') == 'v219CityNeed', str(d5))
# 도시 못 찾음
ctx.eval("__out = {}; __geoMode = 'none'; __els['v219WxCity'].value = 'Atlantis'; window.jb219.wxSearch();")
flush(ctx)
d6 = json.loads(ctx.eval("JSON.stringify({ msgKey: window.jb219.msgKey(), city: window.jb219.city(), hidden: __els['v219WxMsg'].hidden, text: __els['v219WxMsg'].textContent, status: __wxStatus })"))
check('quickjs: 없는 도시 → v219CityNotFound · 상태 안내 · city 비움',
      d6.get('msgKey') == 'v219CityNotFound' and d6.get('city') is None and d6.get('hidden') is False
      and '도시를 찾지 못했어요' in (d6.get('text') or '') and '도시를 찾지 못했어요' in (d6.get('status') or ''), str(d6)[:120])
# 네트워크 오류
ctx.eval("__out = {}; __geoMode = 'reject'; __els['v219WxCity'].value = 'Bangkok'; window.jb219.wxSearch();")
flush(ctx)
d7 = json.loads(ctx.eval("JSON.stringify({ msgKey: window.jb219.msgKey(), text: __els['v219WxMsg'].textContent })"))
check('quickjs: 지오코딩 통신 오류 → v219CityFail 안내', d7.get('msgKey') == 'v219CityFail' and '도시 날씨를 가져오지 못했어요' in (d7.get('text') or ''), str(d7)[:80])
# 매핑 없는 나라(호주) — wxCc 유지 · mapped ''
ctx.eval("__geoMode = 'ok'; __els['v219WxCity'].value = 'Sydney'; __wxFetch.length = 0; wxCc = 'TH'; window.jb219.wxSearch();")
flush(ctx)
d8 = json.loads(ctx.eval("JSON.stringify({ city: window.jb219.city(), wxName: wxName, wxCc: wxCc, fetch: __wxFetch.slice() })"))
check('quickjs: HUB_CAPITALS 에 없는 나라(AU) → mapped \'\' · wxCc 유지 · 예보는 그 좌표로 조회',
      (d8.get('city') or {}).get('mapped') == '' and d8.get('wxName') == 'Sydney, Australia' and d8.get('wxCc') == 'TH'
      and len(d8.get('fetch', [])) == 1 and d8['fetch'][0]['lat'] == -33.87 and d8['fetch'][0]['cc'] == '', str(d8.get('city')))
# 새로고침(도시 유지) · 📍 현재 위치
ctx.eval("__out = {}; __wxFetch.length = 0; __out.refreshCity = window.jb219.wxCityRefresh(); __out.fetchN = __wxFetch.length; __out.fetchLat = __wxFetch[0] && __wxFetch[0].lat; __out.load0 = __wxLoadCount; __out.here = window.jb219.wxHere(); __out.load1 = __wxLoadCount; __out.cityAfter = window.jb219.city(); __out.inputVal = __els['v219WxCity'].value; __out.wxName = wxName; JSON.stringify(__out);")
d9 = json.loads(ctx.eval('JSON.stringify(__out)'))
check('quickjs: 🔄 새로고침은 고른 도시를 다시 조회 · 📍 현재 위치는 도시 해제 + GPS 재조회(v163WxLoad)',
      d9.get('refreshCity') is True and d9.get('fetchN') == 1 and d9.get('fetchLat') == -33.87
      and d9.get('here') is True and d9.get('load1') == d9.get('load0', 0) + 1
      and d9.get('cityAfter') is None and d9.get('inputVal') == '' and d9.get('wxName') == '', str(d9))
ctx.eval("__out = {}; __out.noCityRefresh = window.jb219.wxCityRefresh(); JSON.stringify(__out);")
check('quickjs: 도시 검색 상태가 아니면 v219WxCityRefresh false(기존 GPS 새로고침 경로)', json.loads(ctx.eval('JSON.stringify(__out)')).get('noCityRefresh') is False)

# ---- ③-5 v219WxPaint — 검색칸·버튼 문구, 카드 표시/숨김, 다른 언어(영어) 한글 0건 ----
S5 = r'''
__out = {};
uiLang = 'ko'; wxLast = null;
window.jb219.wxPaint();
__out.head = __els['v219WxSearchHead'].textContent;
__out.ph = __els['v219WxCity'].placeholder;
__out.btn = __els['v219WxSearchBtn'].textContent;
__out.here = __els['v219WxHereBtn'].textContent;
__out.gearHidden0 = __els['v219WxGear'].hidden; __out.gearHtml0 = __els['v219WxGear'].innerHTML;
window.jb219.msgKey && 0;
__els['v219WxMsg'].hidden = true;
wxLast = { temp:26, feels:29, humid:60, wind:1, code:0, curTime:'', max:26, min:20, appMax:29, days:[{ max:26, min:20, appMax:29, code:0, pop:10 }], hours:[], uv:5, off:25200, tz:'' };
window.jb219.wxPaint();
__out.gearHidden1 = __els['v219WxGear'].hidden; __out.hasHot = __els['v219WxGear'].innerHTML.indexOf('더운 지역') >= 0;
uiLang = 'en';
window.jb219.wxPaint();
__out.enHead = __els['v219WxSearchHead'].textContent; __out.enPh = __els['v219WxCity'].placeholder;
__out.enBtn = __els['v219WxSearchBtn'].textContent; __out.enHere = __els['v219WxHereBtn'].textContent;
__out.enGear = __els['v219WxGear'].innerHTML; __out.enPack = window.jb219.svcCardHtml('pack'); __out.enAir = window.jb219.svcCardHtml('air');
uiLang = 'ko';
JSON.stringify(__out);
'''
d10 = json.loads(ctx.eval(S5))
en_gear = d10.get('enGear') or ''
check('quickjs: v219WxPaint — 검색칸 머리말·안내문·🔎 찾기·📍 현재 위치 (한국어) · wxLast 없으면 카드 숨김 · 있으면 표시',
      d10.get('head') == '🌍 여행지 도시 날씨' and '도시 이름' in (d10.get('ph') or '') and d10.get('btn') == '🔎 찾기' and d10.get('here') == '📍 현재 위치'
      and d10.get('gearHidden0') is True and d10.get('gearHtml0') == '' and d10.get('gearHidden1') is False and d10.get('hasHot') is True)
check('quickjs: 영어 UI — 검색칸·카드·서비스 카드 모두 영어 · 한글 0건',
      d10.get('enHead') == '🌍 Destination city weather' and 'City name' in (d10.get('enPh') or '') and d10.get('enBtn') == '🔎 Search'
      and d10.get('enHere') == '📍 My location' and 'Hot (25°C or higher)' in en_gear and 'Linen' in en_gear
      and not HANGUL.search(en_gear) and not HANGUL.search(d10.get('enPack') or '') and not HANGUL.search(d10.get('enAir') or '')
      and 'Useful travel prep services' in (d10.get('enPack') or '') and 'Airport pickup · tours' in (d10.get('enAir') or '') and 'Klook' in (d10.get('enAir') or ''))

# ---- ③-6 버튼 클릭 → AND.openExternalUrl(설치 앱 우선 경로) ----
S6 = r'''
__out = {};
__ext.length = 0;
var u = 'https://m.coupang.com/nm/search?q=%EB%B0%98%ED%8C%94';
window.jb219.onModalClick({ target:{ getAttribute:function(k){ return k === 'data-v215-act' ? 'url' : (k === 'data-v215-val' ? u : null); }, parentNode:null } });
__out.ext1 = __ext[__ext.length - 1];
var child = { getAttribute:function(){ return null; } };
var par = { getAttribute:function(k){ return k === 'data-v215-act' ? 'url' : (k === 'data-v215-val' ? 'https://www.theloungemembers.com/' : null); }, parentNode:null };
child.parentNode = par;
window.jb219.onModalClick({ target:child });
__out.ext2 = __ext[__ext.length - 1];
__out.clicked = window.jb219.onModalClick({ target:{ getAttribute:function(){ return null; }, parentNode:null } });
JSON.stringify(__out);
'''
d11 = json.loads(ctx.eval(S6))
check('quickjs: data-v215-act="url" 버튼(중첩 자식 포함) → v215OpenUrl → AND.openExternalUrl · 그 밖 클릭은 false',
      d11.get('ext1') == 'https://m.coupang.com/nm/search?q=%EB%B0%98%ED%8C%94'
      and d11.get('ext2') == 'https://www.theloungemembers.com/' and d11.get('clicked') is False, str(d11))

# ---- ③-7 🆘 SOS ↔ 여권 지문잠금 분리 · SOS 창 비상 연락처 카드 · 🪪 부채꼴 여권 정보 ----
S7S = r'''
__out = {};
var J = window.jb215;
try{ localStorage.setItem('jb215_sos_v1', '{}'); }catch(e0){}
__els['sosModal'].hidden = true;
__vaultCalls.length = 0; __bioCalls.length = 0; __sosOpenCalls.length = 0; __sms.length = 0; __toasts.length = 0;
__out.hold1 = J.sosHold(false);
__out.vault0 = __vaultCalls.length; __out.bio0 = __bioCalls.length;
__out.sosOpenN = __sosOpenCalls.length; __out.sosHidden = __els['sosModal'].hidden;
__out.toast = __toasts.length ? __toasts[__toasts.length - 1] : '';
__out.head = __els['v219SosEmerHead'].textContent;
__out.contactsLab = __els['v219SosEmerContactsLab'].textContent;
__out.saveBtn = __els['v219SosEmerSaveBtn'].textContent;
__out.resetBtn = __els['v219SosEmerResetBtn'].textContent;
__out.cardContacts0 = __els['v219SosEmerContacts'].value;
__out.sms0 = __sms.length;
/* SOS 창 카드에서 연락처·문구 저장 → 같은 저장소(jb215_sos_v1) + 여권 정보 카드도 같이 바뀜 */
__els['v219SosEmerContacts'].value = '+82 10-1111-2222';
__els['v219SosEmerMsg'].value = '도와주세요 SOS';
__els['v219SosEmerSaveBtn']._l['click'][0]();
__out.stored = JSON.parse(__store['jb215_sos_v1'] || '{}');
__out.em = J.emergGet();
__out.vaultCardContacts = __els['v215EmerContacts'].value;
__out.vaultCardMsg = __els['v215SosMsg'].value;
__out.saveToast = __toasts[__toasts.length - 1];
/* 이제 🆘 꾹 → 위치·지도 링크·문구가 채워진 긴급 문자(sms) — 잠금 없음 */
__out.hold2 = J.sosHold(false);
__out.smsN = __sms.length; __out.smsP = __sms.length ? __sms[__sms.length - 1].p : ''; __out.smsB = __sms.length ? __sms[__sms.length - 1].b : '';
__out.vault1 = __vaultCalls.length; __out.bio1 = __bioCalls.length;
/* 위젯 🆘(jb215SosHoldFromWidget) → 연락처 없음 → SOS 창 카드로 · 잠금 0 */
try{ localStorage.setItem('jb215_sos_v1', '{}'); }catch(e1){}
__els['sosModal'].hidden = true;
__out.widgetHold = J.sosHoldFromWidget();
__out.vault2 = __vaultCalls.length; __out.bio2 = __bioCalls.length; __out.sosOpenN2 = __sosOpenCalls.length;
__out.widgetToast = __toasts.length ? __toasts[__toasts.length - 1] : '';
/* 여권 정보 카드 쪽에서 저장해도 SOS 창 카드와 동기화 — SOS 창을 열면(sosOpen → v215EmerPaint) 같은 값 */
J.emergSave('+82 10-9999-0000', '');
sosOpen('TH');
__out.syncContacts = __els['v219SosEmerContacts'].value;
__out.syncVault = __els['v215EmerContacts'].value;
/* 🪪 입국심사 부채꼴 — 🔒 여권 정보 항목 · 클릭 → vaultOpen() */
window.__v215FanOpen(__els['hubViewerBtn'], 'hubViewerBtn');
var fi = __els['v215FanItems'].innerHTML;
__out.immFanHasVault = fi.indexOf('data-v215-item="vault"') >= 0;
__out.immFanLabel = fi.indexOf('🔒 여권 정보') >= 0;
__out.immFanCount = fi.split('class="v215fanItem').length - 1;
window.__v215FanClose();
__vaultCalls.length = 0;
__out.runVault = J.run('vault');
__out.vaultRunN = __vaultCalls.length;
JSON.stringify(__out);
'''
d12s = json.loads(ctx.eval(S7S))
check('quickjs: 🆘 꾹 · 위젯 🆘 — 연락처 없으면 여권 지문잠금(vaultOpen·BiometricPrompt) 0회 · #sosModal 의 비상 연락처 카드 + 안내',
      d12s.get('hold1') is True and d12s.get('vault0') == 0 and d12s.get('bio0') == 0
      and d12s.get('sosOpenN') == 1 and d12s.get('sosHidden') is False and d12s.get('sms0') == 0
      and '비상 연락처' in (d12s.get('toast') or '')
      and d12s.get('head') == '🆘 비상 연락처 · SOS 문구' and '비상 연락처' in (d12s.get('contactsLab') or '')
      and d12s.get('saveBtn') == '💾 저장' and d12s.get('resetBtn') == '↺ 기본 문구',
      str([d12s.get('vault0'), d12s.get('bio0'), d12s.get('sosOpenN')]))
check('quickjs: SOS 창 카드에서 저장 → 같은 저장소(jb215_sos_v1) · 여권 정보 카드(#v215Emer*)도 값 동기화',
      (d12s.get('stored') or {}).get('contacts') == '+82 10-1111-2222' and (d12s.get('stored') or {}).get('msg') == '도와주세요 SOS'
      and (d12s.get('em') or {}).get('contacts') == '+82 10-1111-2222'
      and d12s.get('vaultCardContacts') == '+82 10-1111-2222' and d12s.get('vaultCardMsg') == '도와주세요 SOS'
      and '저장' in (d12s.get('saveToast') or ''), str(d12s.get('stored'))[:120])
check('quickjs: 연락처를 저장한 뒤 🆘 꾹 → 긴급 문자(sms) 열림 · 잠금 0회 · 위젯 🆘 연락처 없음 → SOS 카드 · 잠금 0회',
      d12s.get('hold2') is True and d12s.get('smsN') == 1 and d12s.get('smsP') == '+821011112222'
      and '도와주세요 SOS' in (d12s.get('smsB') or '') and 'https://www.google.com/maps?q=' in (d12s.get('smsB') or '')
      and d12s.get('vault1') == 0 and d12s.get('bio1') == 0
      and d12s.get('widgetHold') is True and d12s.get('sosOpenN2') == 2
      and d12s.get('vault2') == 0 and d12s.get('bio2') == 0, str([d12s.get('smsP'), d12s.get('vault2'), d12s.get('bio2')]))
check('quickjs: 여권 정보 쪽 저장 → SOS 창 카드도 같은 값으로 동기화 · SOS 창 카드 입력값 불러오기',
      d12s.get('syncContacts') == '+82 10-9999-0000' and d12s.get('syncVault') == '+82 10-9999-0000', str(d12s.get('syncContacts')))
check('quickjs: 🪪 입국심사 부채꼴(v240 복원) 6개 · 클릭(v215Run(\'vault\')) → vaultOpen() 호출', 
      d12s.get('immFanCount') == 6 and d12s.get('runVault') is True and d12s.get('vaultRunN') == 1,
      str([d12s.get('immFanCount'), d12s.get('vaultRunN')]))

# ---- ③-8 v163WxParse — apparent_temperature_max 파싱 (실제 파서 함수 소스 실행) ----
ctx2 = quickjs.Context()
ctx2.eval('function v163WxDateDow(dateStr){ var p = String(dateStr || "").split("-"); if(p.length < 3) return 0; var d = new Date(Number(p[0]), Number(p[1]) - 1, Number(p[2])); return isNaN(d.getTime()) ? 0 : d.getDay(); }')
ctx2.eval(func_src(html, 'v163WxParse'))
ctx2.eval(func_src(html, 'v163WxUrl'))
S7 = r'''
var d = { current:{ temperature_2m:2, apparent_temperature:-4, relative_humidity_2m:60, weather_code:71, wind_speed_10m:2, time:'2026-12-19T09:00' },
  utc_offset_seconds:32400, timezone:'Asia/Tokyo',
  daily:{ time:['2026-12-19','2026-12-20'], temperature_2m_max:[2,1], temperature_2m_min:[-5,-6], apparent_temperature_max:[-4,-5], weather_code:[71,0], uv_index_max:[1,1], precipitation_probability_max:[60,10], precipitation_sum:[3,0] },
  hourly:{ time:['2026-12-19T09:00'], temperature_2m:[2], weather_code:[71] } };
var p = v163WxParse(d);
JSON.stringify({ appMax:p.appMax, d0:p.days[0].appMax, d1:p.days[1].appMax, max:p.max, min:p.min, url:v163WxUrl(43.06, 141.35) });
'''
d12 = json.loads(ctx2.eval(S7))
check('quickjs: v163WxParse — apparent_temperature_max → appMax · days[].appMax · v163WxUrl 에 apparent_temperature_max 포함',
      d12.get('appMax') == -4 and d12.get('d0') == -4 and d12.get('d1') == -5 and d12.get('max') == 2 and d12.get('min') == -5
      and 'apparent_temperature_max' in (d12.get('url') or '') and 'temperature_2m_max' in (d12.get('url') or '')
      and 'precipitation_probability_max' in (d12.get('url') or '') and 'weather_code' in (d12.get('url') or ''), str(d12)[:120])

# ======================================================================
print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('v219 모든 검사 통과 ✅')
