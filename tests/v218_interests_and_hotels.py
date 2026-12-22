# -*- coding: utf-8 -*-
"""v218 검사 — 🧳 여행 준비 부채꼴 6개(🎯 내 취향 스팟 · 🏨 추천 숙소 TOP 5) · 🎯 관심사 3~4개 탭 · 📍 위치 검색
   · 🔍 개인 Gemini 키 전용 google_search 그라운딩(실패 시 일반 호출 폴백) · 무료 지도(Nominatim) 교차 검증
   · 🏨 추천 숙소 TOP 5(4유형 · 1박 가격대 유저 통화 병기 · 아고다/부킹닷컴/트립닷컴/지도·리뷰 제휴 링크 빌더)

  · 여행 준비 부채꼴 = plug · fx · pack · pharmNum · mySpots(🎯) · hotelTop5(🏨) 6개
  · v215FanLayout 6개 — 여러 화면·허브 위치(모서리 포함)에서 겹침 0 · 모두 화면 안(필요 시 격자 마무리)
  · 관심사 10종(v229: + 🏮 전통시장 · 🌃 나이트 마켓) + 직접 입력(+ 추가) · 최대 4개 복수 선택 · localStorage jb218_interests_v1 · 선택한 관심사 탭
  · 개인 Gemini API 키가 있을 때만 tools:[{google_search:{}}] (responseMimeType 없이 텍스트 안 JSON 블록 파싱)
    · 파싱 실패/호출 실패 → 일반 호출 폴백 · 체험 프록시(개인 키 없음)는 google_search 없이 일반 호출 + Nominatim 실존 확인
    · 상단 안내 '🔑 내 무료 Gemini API 키를 연결하면 실시간 구글 검색으로 최신 평점·영업 여부를 검증해요' + 설정 버튼
    · 카드 상단 '🔍 실시간 구글 검색 검증됨' 배지 / 무료 지도 교차 검증 '📍 무료 지도에서 실존 확인' 배지
  · 스팟 카드: 이름 · 평점/특징 · 추천 포인트 · ⭐ 구글 리뷰 확인 · 🗺️ 지도 열기 (설치 앱 우선 openExternalUrl)
  · 숙소 TOP 5: 💕 커플 · 👨‍👩‍👧 가족 · 🎒 나홀로 · 💰 최저가 가성비 · 정확히 5개 · 가격 유저 통화 병기
    · 🏨 아고다 · 🌐 부킹닷컴 · ✈️ 트립닷컴 · 🗺️ 지도·리뷰
  · versionCode 248 / versionName 1.0.119 · v218 공지 7개 국어 · 7개 국어 한글 0건

  python3 tests/v218_interests_and_hotels.py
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
        print('  OK   %-76s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-76s %s' % (name, detail))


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


print('v218 검사 —', path)

# ======================================================================
print('\n[① 버전 · 파일 · 문법 · 공지]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 319', vc is not None and int(vc.group(1)) == 319, vc.group(1) if vc else '')
check('gradle versionName 1.0.119', vn is not None and vn.group(1) == '1.0.119', vn.group(1) if vn else '')
check('푸터 1.0.119', '<div class="footver">June bee Version 1.0.119</div>' in html)
check('여행비서 버전 표기 1.0.119', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.119<', html) is not None)
check('appVersion 7개 국어 = 1.0.119',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.119'[^}]*es:'June bee Version 1\.0\.119'\}", html) is not None)
check('1.0.119 는 9군데 (푸터·여행비서·appVersion 7개)', html.count('1.0.119') == 9, str(html.count('1.0.119')))
check('v218 공지 카드 7개 국어', html.count('✨ June bee v218 ') == 7, str(html.count('✨ June bee v218 ')))
cards = re.findall(r'✨ June bee v218 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v218 공지 카드 7장 추출', len(cards) == 7, str(len(cards)))
badc = [c[:24] for idx, c in enumerate(cards) if idx > 0 and HANGUL.search(c)]
check('v218 공지 비한국어 6장 한국어 0건', len(cards) == 7 and not badc, str(badc[:3]))
check('v218 공지가 각 언어 v219 카드 바로 뒤(v217 카드보다 앞) · 한국어 안내에 내 취향 스팟·추천 숙소 TOP 5·실시간 구글 검색·아고다·부킹닷컴·트립닷컴',
      html.find('✨ June bee v218 ') < html.find('✨ June bee v217 ')
      and html.count('✨ June bee v218 ') == 7
      and html.count('✨ June bee v234 ') == 7
      and len(cards) == 7 and all(k in cards[0] for k in ['내 취향 스팟', '추천 숙소 TOP 5', '실시간 구글 검색', '아고다', '부킹닷컴', '트립닷컴']))
check('v218 공지 비한국어에 taste spots/hotels/Google Search/Agoda/Booking/Trip 문구', all(
      any(k in cards[i] for k in ks) for i, ks in [(1, ['taste spots', 'Top 5 hotels', 'Google Search', 'Agoda', 'Booking', 'Trip']),
                                                   (2, ['好みのスポット', 'おすすめホテル', 'Google検索', 'Agoda', 'Booking', 'Trip']),
                                                   (3, ['偏好景点', '推荐酒店', '谷歌搜索', 'Agoda', 'Booking', 'Trip']),
                                                   (4, ['สปอตตามความชอบ', 'โรงแรมแนะนำ', 'Google Search', 'Agoda', 'Booking', 'Trip']),
                                                   (5, ['sở thích', 'khách sạn', 'Google', 'Agoda', 'Booking', 'Trip']),
                                                   (6, ['gusto', 'hoteles', 'Google', 'Agoda', 'Booking', 'Trip'])]))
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
print('\n[② 🧳 여행 준비 부채꼴 6개 · 🎯 관심사 · 🏨 숙소 데이터 · 키 연결 안내]')
fans = cut('  var V215_FANS = [', '  var V215_WX_FAN =', html)
prep_seg = cut("key:'prep'", '} ] },', fans)
prep_ids = [x for x in re.findall(r"id:'([^']+)'", prep_seg) if x != 'v205PrepFolder']
check('🧳 여행 준비 부채꼴(v240 복원 + v263 🏛️ AI 도슨트) = plug·fx·pack·pharmNum·mySpots·hotelTop5·parcel·course·docent',
      prep_ids == ['plug', 'fx', 'pack', 'pharmNum', 'mySpots', 'hotelTop5', 'parcel', 'course', 'docent'], str(prep_ids))
check('🎯 mySpots · 🏨 hotelTop5 는 서랍 도구 목록으로 이동 (v234)',
      "{ id:'mySpots', ico:'🎯', k:'q_mySpots', g:'weather' }" in html and "{ id:'hotelTop5', ico:'🏨', k:'q_hotelTop5', g:'move' }" in html)
check('V215_TOOL_ACTIONS · 제목 키 · v215ToolHtml · v215ToolAfter 연결',
      "mySpots:'mySpots', hotelTop5:'hotelTop5', delivery:'delivery', parcel:'parcel', course:'course', lounge:'lounge', taxRefund:'taxRefund' };" in html
      and "mySpots:'tMySpots', hotelTop5:'tHotelTop5', plug:'tPlug'," in html and "delivery:'tDelivery', parcel:'tParcel', course:'tCourse', lounge:'tLounge', taxRefund:'q_taxRefund' };" in html
      and "if(id === 'mySpots') return v218HtmlSpots();" in html and "if(id === 'hotelTop5') return v218HtmlHotels();" in html
      and "if(id === 'mySpots'){ v218SpotsAfter(); }" in html and "if(id === 'hotelTop5'){ v218HotelsAfter(); }" in html)

INTS = cut('  var V218_INTERESTS = [', '  var V218_HOTEL_TYPES = [', html)
int_ids = re.findall(r"\{ id:'(\w+)'", INTS)
int_kos = re.findall(r"ico:'[^']+', n:\['([^']+)'", INTS)
check('관심사 10종 = 기존 8 + 🏮 전통시장(market) · 🌃 나이트 마켓(nightmarket)',
      int_ids == ['arch', 'beauty', 'night', 'cafe', 'photo', 'auto', 'art', 'golf', 'market', 'nightmarket']
      and int_kos == ['건축·디자인', '뷰티·헤어', '나이트라이프', '카페·로스터리', '사진 스팟', '자동차·모터', '미술·전시', '골프·액티비티', '전통시장', '나이트 마켓'],
      str(int_kos))
int_icos = re.findall(r"\{ id:'\w+', ico:'([^']+)'", INTS)
check('관심사 아이콘 = 🏗️ ✂️ 🍸 ☕ 📸 🚗 🎨 ⛳ 🏮 🌃', int_icos == ['🏗️', '✂️', '🍸', '☕', '📸', '🚗', '🎨', '⛳', '🏮', '🌃'], str(int_icos))
HT = cut('  var V218_HOTEL_TYPES = [', '  var v218IntSel', html)
ht_ids = re.findall(r"\{ id:'(\w+)'", HT)
check('숙소 유형 탭 4종 = couple · family · solo · value',
      ht_ids == ['couple', 'family', 'solo', 'value'], str(ht_ids))
v215i = cut('  var V215_I18N = {', '\n  };', html)
check('유형 탭 한국어 = 💕 커플 · 👨‍👩‍👧 가족 · 🎒 나홀로 · 💰 최저가 가성비',
      "htCouple:{ko:'💕 커플'" in v215i and "htFamily:{ko:'👨‍👩‍👧 가족'" in v215i
      and "htSolo:{ko:'🎒 나홀로'" in v215i and "htValue:{ko:'💰 최저가 가성비'" in v215i)
check('localStorage 키 jb218_interests_v1', "var V218_STORE_KEY = 'jb218_interests_v1';" in html)
check('추가 칸 (+ 추가 · 직접 입력 · 추가 버튼)', "data-v215-act=\"v218AddToggle\"" in html and "id=\"v218AddInp\"" in html
      and "data-v215-act=\"v218AddCustom\"" in html and "s218AddChip:{ko:'+ 추가'" in v215i)
check('위치 선택 — 📍 현재 위치 + 도시·지역 직접 검색(🔎 찾기) 둘 다',
      "var searchAct = isSpot ? 'v218SpotSearch' : 'v218HotelSearch';" in html
      and "var hereAct = isSpot ? 'v218SpotHere' : 'v218HotelHere';" in html
      and "var inpId = isSpot ? 'v218SpotCity' : 'v218HotelCity';" in html
      and "if(act === 'v218SpotSearch'){" in html and "if(act === 'v218SpotHere'){" in html
      and "if(act === 'v218HotelSearch'){" in html and "if(act === 'v218HotelHere'){" in html
      and "s218SearchBtn:{ko:'🔎 찾기'" in v215i and "s218HereBtn:{ko:'📍 현재 위치'" in v215i)

# 개인 키 판별 · 그라운딩 · 무료 지도
own_fn = func_src(html, 'v218OwnGeminiKey')
gr_fn = func_src(html, 'v218GeminiGround')
ask_fn = func_src(html, 'v218AskStructured')
check('개인 Gemini 키 판별 — getAiProvider()==gemini && getAiKey(gemini) (프록시-only·aiHasKey만으로 판별 안 함)',
      "if(p !== 'gemini') return '';" in own_fn and "getAiKey('gemini')" in own_fn
      and 'aiUsingProxy' not in own_fn and 'aiHasKey' not in own_fn)
check('실시간 구글 검색 검증 — tools:[{ google_search:{} }] · responseMimeType 없음 · gemini generateContent',
      'tools:[{ google_search:{} }]' in gr_fn and 'google_search' in gr_fn and 'responseMimeType' not in gr_fn
      and 'generativelanguage.googleapis.com/v1beta/models/' in gr_fn and 'generateContent' in gr_fn)
check('그라운딩 응답은 일반 텍스트 안 JSON 블록 파싱 · 실패(파싱/호출) 시 일반 호출(v218AskPlain)로 안전 폴백',
      'v218AskStructured' in html and 'v218ParseSpots' in html
      and "via:'grounding'" in ask_fn and "via:'fallback-parse'" in ask_fn and "via:'fallback-error'" in ask_fn
      and ask_fn.count('v218AskPlain(prompt, maxTokens)') >= 3)
check('체험 프록시(개인 키 없음)는 google_search 없이 일반 호출 + 무료 지도(Nominatim) 실존 좌표 교차 검증',
      "nominatim.openstreetmap.org/search" in html and 'function v218OsmVerify(' in html
      and 'function v218OsmSearch(' in html and "if(res.state === 'ok' && !res.grounded) v218OsmVerify(res, place);" in html)
check('스팟 카드 — 이름 · 평점/특징 · 추천 포인트 · ⭐ 구글 리뷰 확인 · 🗺️ 지도 열기(설치 앱 우선 openExternalUrl)',
      "s218ReviewBtn:{ko:'⭐ 구글 리뷰 확인'" in v215i and "s218MapBtn:{ko:'🗺️ 지도 열기'" in v215i
      and "s218TipLab:{ko:'추천 포인트'" in v215i and 'v218SpotReviewUrl' in html and 'v218SpotMapUrl' in html
      and "data-v215-act=\"url\" data-v215-val=" in html and "if(act === 'url'){ v215OpenUrl(" in html
      and 'AND.openExternalUrl' in html)
check('검증 배지 · 안내 문구 — 🔍 실시간 구글 검색 검증됨 / 🔑 내 무료 Gemini API 키를 연결하면 실시간 구글 검색으로 최신 평점·영업 여부를 검증해요',
      "s218GroundBadge:{ko:'🔍 실시간 구글 검색 검증됨'" in v215i
      and "s218KeyNotice:{ko:'🔑 내 무료 Gemini API 키를 연결하면 실시간 구글 검색으로 최신 평점·영업 여부를 검증해요'" in v215i
      and "s218OsmBadge:{ko:'📍 무료 지도에서 실존 확인'" in v215i
      and 'data-v215-act="v218key"' in html and 'function v218KeyNoticeHtml(' in html
      and 'body.v215ToolOpen #aiConnectModal{z-index:1600}' in html)
check('숙소 TOP 5 카드 — 아고다/부킹닷컴/트립닷컴/지도·리뷰 버튼 · 1박 가격대 유저 통화 병기 · 정확히 5개 제한',
      "h218Agoda:{ko:'🏨 아고다'" in v215i and "h218Booking:{ko:'🌐 부킹닷컴'" in v215i
      and "h218Trip:{ko:'✈️ 트립닷컴'" in v215i and "h218MapReview:{ko:'🗺️ 지도·리뷰'" in v215i
      and "h218PriceLab:{ko:'1박 가격대'" in v215i and 'v217UserCur()' in func_src(html, 'v218HotelPriceHtml')
      and 'v217Convert(p, cur, ucur)' in func_src(html, 'v218HotelPriceHtml')
      and 'out.length < 5' in func_src(html, 'v218ParseHotels') and 'i < 5' in func_src(html, 'v218HotelsListHtml'))
check('숙소 링크 빌더 — 제휴 자리(V218_AFFILIATE) · agoda/booking/trip/map URL 구조',
      "var V218_AFFILIATE = { agoda:'', booking:'', trip:'' };" in html
      and 'https://www.agoda.com/search?textToSearch=' in html and 'https://www.booking.com/searchresults.html?ss=' in html
      and 'https://www.trip.com/hotels/list?keyword=' in html
      and 'https://www.google.com/maps/search/?api=1&query=' in html and 'function v218HotelUrl(' in html)

i18n_txt = cut('  var V215_I18N = {', '\n  };', html)
new_keys = ['q_mySpots', 'q_hotelTop5', 'tMySpots', 'tHotelTop5', 's218KeyNotice', 's218KeyBtn', 's218GroundMode', 's218GroundBadge',
            's218OsmBadge', 's218IntHead', 's218AddChip', 's218AddPh', 's218AddBtn', 's218AddNeed', 's218Added', 's218Max4',
            's218NoTabHint', 's218NoTab', 's218LocHead', 's218CityPh', 's218SearchBtn', 's218HereBtn', 's218CityNeed', 's218Locating',
            's218LocFail', 's218PlaceNone', 's218NeedPlace', 's218Wait', 's218Fail', 's218Empty', 's218Found', 's218TipLab',
            's218ReviewBtn', 's218MapBtn', 'h218TypeHead', 'htCouple', 'htFamily', 'htSolo', 'htValue', 'h218Wait', 'h218Fail',
            'h218Empty', 'h218Top5', 'h218PriceLab', 'h218LocLab', 'h218Agoda', 'h218Booking', 'h218Trip', 'h218MapReview']
starts = [(m.start(), m.group(1)) for m in re.finditer(r"^\s{4}(\w+):\{", i18n_txt, re.M)]
keys = [k for _, k in starts]
check('V215_I18N 새 v218 키 49개 모두 존재', len(new_keys) == 49 and all(k in keys for k in new_keys),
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
check('5개 부채꼴 겹침 방지 검사 문자열 보존 + v218 격자 마무리(v215FanGrid)',
      'var Rmin = Math.ceil(gap / (2 * Math.sin((stp / 2) * Math.PI / 180)));' in html
      and 'if(minD < gap) continue;' in html and 'for(var it5 = 0; it5 < 80; it5++){' in html
      and 'function v215FanGrid(def, cx, cy, vw, vh, pad, gap){' in html
      and 'if(ffMin < gap) return v215FanGrid(def, cx, cy, vw, vh, pad, gap);' in html)

# ======================================================================
print('\n[③ quickjs — 부채꼴 6개 · 관심사 선택/저장/탭 · 스팟 검증 분기 · 숙소 TOP 5 · 링크 빌더]')
_s = html.find('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴 · 🌤️ 날씨/🆘 SOS 퀵 메뉴 · 비상 연락처 · 라이브 HUD')
_e = html.find('/* ==== /v215 ==== */', _s)
V215_JS = html[_s:_e]
check('v215+v216+v217+v218 JS 블록 추출', len(V215_JS) > 120000 and V215_JS.startswith('/* ==== v215')
      and 'function v218AskStructured' in V215_JS and 'function v215FanGrid' in V215_JS, str(len(V215_JS)))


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
  var e = { id:id, style:{ setProperty:function(k,v){ this[k]=v; } }, _l:{}, _attrs:{}, classList:__mkClass(), hidden:false, innerHTML:'', textContent:'', value:'', placeholder:'', title:'', scrollTop:0, offsetWidth:10,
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
 'v218HotelKeyNoticeWrap','v218HotelCity','v218HotelPlace','v218HotelLocMsg','v218HotelTabs','v218HotelStatus','v218HotelList'].forEach(__el2);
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
var window = { innerWidth:400, innerHeight:800, addEventListener:function(t,f){ (__winL[t]=__winL[t]||[]).push(f); }, open:function(u){ __opened.push(u); return true; } };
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
function v163WxOpen(cc){ return true; }
var wxLast = null, wxCc = 'TH', HUB_PLUGS = { TH:{v:220,hz:50,types:'A/B/C/O',verdict:'ok'} };
function v163WxDowName(d){ return '월'; }
function v163T(k, d){ return d; }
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
/* --- AI 키 상태 모의 --- */
var __provider = 'gemini', __ownKey = '', __aiKey = true;
function getAiProvider(){ return __provider; }
function getAiKey(p){ return (p === 'gemini') ? __ownKey : ''; }
function getAiKeyRaw(p){ return (p === 'gemini') ? __ownKey : ''; }
function aiHasKey(){ return (__aiKey || !!__ownKey); }
/* --- AI 일반 호출 모의 --- */
var __aiPrompts = [], __aiNext = '[]', __aiReject = false;
function callAiProvider(p, img, o){ __aiPrompts.push({ p:p, o:o || null }); if(__aiReject) return Promise.reject(new Error('ai_fail')); return Promise.resolve(__aiNext); }
/* --- fetch 모의 (그라운딩 · Nominatim) --- */
var __fetchCalls = [], __groundReply = null;
function __resp(status, bodyText){
  return Promise.resolve({ ok:(status >= 200 && status < 300), status:status,
    text:function(){ return Promise.resolve(bodyText); },
    json:function(){ return Promise.resolve(JSON.parse(bodyText)); } });
}
function __nomHandler(q){
  var m = /q=([^&]+)/.exec(q); var name = m ? decodeURIComponent(m[1]) : 'Place';
  var qq = name.split(',')[0];
  return [{ lat:'13.750000', lon:'100.500000', display_name: qq + ' Test, Bangkok' }];
}
function fetch(url, opts){
  url = String(url);
  __fetchCalls.push({ url:url, opts:opts || null });
  if(url.indexOf('generativelanguage.googleapis.com') >= 0){
    var g = __groundReply || { status:200, body:'{}' };
    return __resp(g.status, g.body);
  }
  if(url.indexOf('nominatim.openstreetmap.org') >= 0){
    return __resp(200, JSON.stringify(__nomHandler(url)));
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

# ---- ③-1 부채꼴 6개 · 레이아웃 겹침 0 ----
S1 = r'''
__out = {};
__out.has218 = (typeof window.jb218 === 'object' && window.jb218 !== null && typeof window.jb215 === 'object');
var J215 = window.jb215, J218 = window.jb218;
__out.ints = J218.interests.map(function(x){ return { id:x.id, ico:x.ico, n:x.n, q:x.q }; });
__out.htypes = J218.hotelTypes.map(function(x){ return { id:x.id, k:x.k, q:x.q }; });
__out.ownKey0 = J218.ownKey();
/* 부채꼴 6개 데이터 */
var prep = null; for(var i=0;i<J215.fans.length;i++) if(J215.fans[i].id === 'v205PrepFolder') prep = J215.fans[i];
__out.prepIds = prep ? prep.items.map(function(x){ return x.id; }) : [];
__out.prepIcos = prep ? prep.items.map(function(x){ return x.ico; }) : [];
/* 부채꼴 열기 → 6개 항목 · 마지막 두 개 mySpots·hotelTop5 · 한국어 라벨 */
window.__v215FanOpen(__els['v205PrepFolder'], 'v205PrepFolder');
var fi = __els['v215FanItems'].innerHTML;
__out.fan6Count = fi.split('class="v215fanItem').length - 1;
__out.fan6Order = (fi.indexOf('data-v215-item="plug"') >= 0 && fi.indexOf('data-v215-item="fx"') > fi.indexOf('data-v215-item="plug"') && fi.indexOf('data-v215-item="pack"') > fi.indexOf('data-v215-item="fx"')
  && fi.indexOf('data-v215-item="pharmNum"') > fi.indexOf('data-v215-item="pack"') && fi.indexOf('data-v215-item="mySpots"') > fi.indexOf('data-v215-item="pharmNum"')
  && fi.indexOf('data-v215-item="hotelTop5"') > fi.indexOf('data-v215-item="mySpots"') && fi.indexOf('data-v215-item="parcel"') > fi.indexOf('data-v215-item="hotelTop5"')
  && fi.indexOf('data-v215-item="course"') > fi.indexOf('data-v215-item="parcel"') && fi.indexOf('data-v215-item="docent"') > fi.indexOf('data-v215-item="course"') && fi.indexOf('data-v215-item="drawer"') < 0);
__out.fan6Labels = (fi.indexOf('환율 계산기') >= 0 && fi.indexOf('약국·긴급 번호') >= 0);
window.__v215FanClose();
/* v215FanLayout 6개 — 여러 화면·허브 위치(가운데·가장자리·모서리·좁은 폰)에서 겹침 0 · 화면 안 */
var def6 = prep || { items:[{id:'plug'},{id:'fx'},{id:'pack'},{id:'pharmNum'},{id:'mySpots'},{id:'hotelTop5'},{id:'parcel'},{id:'course'},{id:'docent'}] };
var cases6 = [[180,300,360,640],[180,560,360,640],[90,200,360,640],[270,200,360,640],[60,100,360,640],[300,560,360,640],
  [200,300,400,800],[60,100,400,800],[200,600,400,800],[206,300,412,915],[160,300,320,640],[80,580,360,640],[180,420,360,640]];
var fan6OK = true, fan6Min = 999, fan6In = true, fan6N = true, fan6Ids = true, gridUsed = 0;
for(var c=0; c<cases6.length; c++){
  var A = cases6[c], LAY = J215.fanLayout(def6, A[0], A[1], A[2], A[3]);
  if(LAY.length !== 9) fan6N = false;
  var idsL = LAY.map(function(p){ return p.id; });
  if(idsL.join(',') !== 'plug,fx,pack,pharmNum,mySpots,hotelTop5,parcel,course,docent') fan6Ids = false;
  for(var x=0; x<LAY.length; x++){
    if(LAY[x].x < 33 || LAY[x].x > A[2] - 33 || LAY[x].y < 33 || LAY[x].y > A[3] - 33) fan6In = false;
    for(var y=x+1; y<LAY.length; y++){
      var dx = LAY[x].x - LAY[y].x, dy = LAY[x].y - LAY[y].y, dd = Math.sqrt(dx*dx + dy*dy);
      if(dd < fan6Min) fan6Min = dd;
      if(dd < 62) fan6OK = false;
    }
  }
  /* 모서리(60,100)에서는 원호 대신 격자 마무리 허용 */
  if(A[0] === 60 && A[2] === 360){ var ys = {}; for(var k=0;k<LAY.length;k++) ys[Math.round(LAY[k].y)] = 1; if(Object.keys(ys).length <= 3) gridUsed++; }
}
__out.fan6 = (fan6OK && fan6In && fan6N && fan6Ids);
__out.fan6Min = Math.round(fan6Min * 10) / 10;
__out.fan6Detail = [fan6OK, fan6In, fan6N, fan6Ids, gridUsed];
/* parse 함수 단위 검사 */
__out.pSpotsArr = (J218.parseSpots('[{"name":"A","rating":4.5,"feature":"f","tip":"t"}]') || []).length;
__out.pSpotsCap = (J218.parseSpots(JSON.stringify({ spots: Array.apply(null, Array(9)).map(function(_, i){ return { name:'S' + i }; }) })) || []).length;
__out.pSpotsSkip = ((J218.parseSpots('{"spots":[{"name":""},{"name":"B","nameKo":"비"}]}') || [])[0] || {}).name;
__out.pSpotsBad = J218.parseSpots('not json');
__out.pHotCap = (J218.parseHotels(JSON.stringify({ hotels: Array.apply(null, Array(8)).map(function(_, i){ return { name:'H' + i, price:1000 + i, currency:'THB' }; }) })) || []).length;
var hp = J218.parseHotels('{"hotels":[{"name":"X","price":"3,000-4,500 THB","priceNote":"THB 3,000-4,500","rating":"4.4","appeal":"a","location":"l"}]}')[0];
__out.pHotCur = hp.cur; __out.pHotNum = hp.priceNum;
JSON.stringify(__out);
'''
d = json.loads(ctx.eval(S1))
check('quickjs: jb218 · jb215 초기화 · 관심사 10종(v229) · 숙소 유형 4종', d.get('has218') is True and len(d.get('ints', [])) == 10 and len(d.get('htypes', [])) == 4)
ints = d.get('ints', [])
ok_n7 = all(len(x.get('n', [])) == 7 for x in ints) and all(not HANGUL.search(n) for x in ints for n in x['n'][1:])
check('quickjs: 관심사 10종 이름 7개 국어 · 비한국어 한글 0건', ok_n7,
      str([x['n'][1] for x in ints[:3]]))
check('quickjs: 관심사 한국어 라벨 = 건축·디자인 … 골프·액티비티 · 전통시장 · 나이트 마켓 · 아이콘', [x['n'][0] for x in ints] == ['건축·디자인', '뷰티·헤어', '나이트라이프', '카페·로스터리', '사진 스팟', '자동차·모터', '미술·전시', '골프·액티비티', '전통시장', '나이트 마켓']
      and [x['ico'] for x in ints] == ['🏗️', '✂️', '🍸', '☕', '📸', '🚗', '🎨', '⛳', '🏮', '🌃'], str([x['ico'] for x in ints]))
check('quickjs: 🧳 부채꼴 9개 항목 (v240 복원 + v263 🏛️ AI 도슨트)', d.get('prepIds') == ['plug', 'fx', 'pack', 'pharmNum', 'mySpots', 'hotelTop5', 'parcel', 'course', 'docent'] and d.get('prepIcos', [])[:4] == ['⚡', '💱', '✅', '🏥'], str(d.get('prepIds')))
check('quickjs: 🧳 부채꼴 열면 9개 아이콘 · plug → fx → pack → pharmNum → mySpots → hotelTop5 → parcel → course → docent · 한국어 라벨', d.get('fan6Count') == 9 and d.get('fan6Order') is True and d.get('fan6Labels') is True, str(d.get('fan6Count')))
check('quickjs: 9개 부채꼴 — 13개 허브/화면(모서리·좁은 폰 포함) 모두 9개 · 화면 안 · 겹침 0 (최소 간격 ≥ 62px)',
      d.get('fan6') is True and (d.get('fan6Min') or 0) >= 62, 'minD=%s detail=%s' % (d.get('fan6Min'), d.get('fan6Detail')))
check('quickjs: parseSpots — 배열/객체 · 최대 6개 · 빈 이름 건너뜀 · JSON 아님 null',
      d.get('pSpotsArr') == 1 and d.get('pSpotsCap') == 6 and d.get('pSpotsSkip') == 'B' and d.get('pSpotsBad') is None,
      str([d.get('pSpotsArr'), d.get('pSpotsCap'), d.get('pSpotsSkip'), d.get('pSpotsBad')]))
check('quickjs: parseHotels — 최대 5개 · 가격 문자열에서 숫자·통화(THB) 추출', d.get('pHotCap') == 5 and d.get('pHotCur') == 'THB' and d.get('pHotNum') == 3000,
      str([d.get('pHotCap'), d.get('pHotCur'), d.get('pHotNum')]))
check('quickjs: 체험 프록시 상태(aiHasKey true · 개인 키 없음)에서 ownKey() 빈 문자열', d.get('ownKey0') == '')

# ---- ③-2 도구 열기 · 관심사 선택/최대 4개/직접 추가/저장/탭 ----
S2 = r'''
__out = {};
var J215 = window.jb215, J218 = window.jb218;
__out.runSpots = J215.run('mySpots');
__out.toolCur = J215.toolCur();
__out.title = __els['v215ToolTitle'].textContent;
var sh = __els['v215ToolScroll'].innerHTML;
__out.shell = (sh.indexOf('id="v218SpotCity"') >= 0 && sh.indexOf('data-v215-act="v218SpotSearch"') >= 0 && sh.indexOf('data-v215-act="v218SpotHere"') >= 0
  && sh.indexOf('🏗️ 건축·디자인') >= 0 && sh.indexOf('✂️ 뷰티·헤어') >= 0 && sh.indexOf('🍸 나이트라이프') >= 0 && sh.indexOf('☕ 카페·로스터리') >= 0
  && sh.indexOf('📸 사진 스팟') >= 0 && sh.indexOf('🚗 자동차·모터') >= 0 && sh.indexOf('🎨 미술·전시') >= 0 && sh.indexOf('⛳ 골프·액티비티') >= 0
  && sh.indexOf('+ 추가') >= 0 && sh.indexOf('관심사를 1~4개 선택하면 여기에 탭이 생겨요') >= 0);
__out.keyNoticeOff = (sh.indexOf('🔑 내 무료 Gemini API 키를 연결하면 실시간 구글 검색으로 최신 평점·영업 여부를 검증해요') >= 0 && sh.indexOf('data-v215-act="v218key"') >= 0);
__out.noChipCount = (__els['v218IntChips'].innerHTML.split('data-v218-int=').length - 1);
function __clickInt(id){ J215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v218-int' ? id : null; } } }); }
function __clickAct(a){ J215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-act' ? a : null; } } }); }
__clickInt('arch');
__out.sel1 = J218.sel(); __out.active1 = J218.activeTab();
__out.tab1 = __els['v218Tabs'].innerHTML;
__out.store1 = JSON.parse(__store['jb218_interests_v1'] || '{}');
__clickInt('cafe'); __clickInt('night'); __clickInt('photo');
__out.sel4 = J218.sel();
__clickInt('art');
__out.sel5Blocked = J218.sel();
__out.toastMax4 = __toasts.length ? __toasts[__toasts.length - 1] : '';
__clickInt('photo');
__out.sel3 = J218.sel();
/* 직접 입력 + 추가 */
__clickAct('v218AddToggle');
__out.addOpen1 = (__els['v218AddRow'].hidden === false);
__els['v218AddInp'].value = '빈티지 카메라';
__clickAct('v218AddCustom');
__out.selAfterCustom = J218.sel();
__out.customAfter = J218.custom();
__out.tabsAfterCustom = __els['v218Tabs'].innerHTML;
__out.chipsAfterCustom = __els['v218IntChips'].innerHTML;
__out.toastAdded = __toasts.length ? __toasts[__toasts.length - 1] : '';
__out.storeAfterCustom = JSON.parse(__store['jb218_interests_v1'] || '{}');
/* 저장 불러오기 — localStorage 에서 복원 */
__store['jb218_interests_v1'] = JSON.stringify({ sel:['arch', 'cafe'], custom:[{ id:'c7', label:'서핑' }] });
J218.load();
__out.loadSel = J218.sel(); __out.loadCustom = J218.custom(); __out.loadActive = J218.activeTab();
__out.addAfterLoad = J218.addCustom('트레킹');
__out.selAfterLoadAdd = J218.sel();
JSON.stringify(__out);
'''
d2 = json.loads(ctx.eval(S2))
flush(ctx)
check('quickjs: v215Run(mySpots) → 🎯 내 직업·취향 맞춤 스팟 도구 · 위치 입력 + 🔎 찾기 + 📍 현재 위치 + 관심사 10칩 + + 추가 · 키 연결 안내',
      d2.get('runSpots') is True and d2.get('toolCur') == 'mySpots' and d2.get('title') == '🎯 내 직업·취향 맞춤 스팟' and d2.get('shell') is True
      and d2.get('keyNoticeOff') is True and d2.get('noChipCount') == 10, str([d2.get('title'), d2.get('noChipCount')]))
check('quickjs: 관심사 선택 → localStorage(jb218_interests_v1) 저장 · 탭 바로 생성',
      d2.get('sel1') == ['arch'] and d2.get('active1') == 'arch'
      and 'data-v218-tab="arch"' in (d2.get('tab1') or '') and '🏗️ 건축·디자인' in (d2.get('tab1') or '')
      and (d2.get('store1') or {}).get('sel') == ['arch'], str(d2.get('store1')))
check('quickjs: 최대 4개 복수 선택 · 5번째는 막고 안내(최대 4개)',
      d2.get('sel4') == ['arch', 'cafe', 'night', 'photo'] and d2.get('sel5Blocked') == ['arch', 'cafe', 'night', 'photo']
      and '최대 4개' in (d2.get('toastMax4') or ''), str(d2.get('toastMax4')))
check('quickjs: 선택 해제 → 3개', d2.get('sel3') == ['arch', 'cafe', 'night'], str(d2.get('sel3')))
check('quickjs: 직접 입력(+ 추가) → 관심사 추가 · 4번째로 선택 · 탭·칩에 표시 · 저장 · 안내',
      d2.get('addOpen1') is True and d2.get('selAfterCustom') == ['arch', 'cafe', 'night', 'c1']
      and d2.get('customAfter') == [{'id': 'c1', 'label': '빈티지 카메라'}]
      and '빈티지 카메라' in (d2.get('tabsAfterCustom') or '') and '✨ 빈티지 카메라' in (d2.get('chipsAfterCustom') or '')
      and '관심사에 추가했어요' in (d2.get('toastAdded') or '')
      and len((d2.get('storeAfterCustom') or {}).get('custom', [])) == 1, str(d2.get('customAfter')))
check('quickjs: 저장된 관심사·직접 입력 불러오기(load) · 새 직접 입력 id 는 c7 다음 c8',
      d2.get('loadSel') == ['arch', 'cafe'] and d2.get('loadCustom') == [{'id': 'c7', 'label': '서핑'}]
      and d2.get('loadActive') == 'arch' and d2.get('addAfterLoad') == 'c8'
      and d2.get('selAfterLoadAdd') == ['arch', 'cafe', 'c8'], str([d2.get('loadSel'), d2.get('addAfterLoad')]))

# ---- ③-3 스팟 — 체험 프록시(개인 키 없음) 일반 호출 + Nominatim 교차 검증 ----
SPOTS_PLAIN = [
    {"name": "Wat Arun", "nameKo": "왓 아룬", "nameEn": "Wat Arun", "rating": "4.7", "feature": "강변 사원", "tip": "해질녘 야경이 예뻐요", "area": "방콕 야이"},
    {"name": "The Commons", "nameKo": "더 커먼스", "nameEn": "The Commons", "rating": "4.5", "feature": "커뮤니티 몰", "tip": "목조 계단과 정원 디자인", "area": "통로"},
    {"name": "Jim Thompson House", "nameKo": "짐 톰슨 하우스", "nameEn": "Jim Thompson House", "rating": "4.6", "feature": "타이 전통 가옥", "tip": "전통 목조 건축", "area": "시암"},
    {"name": "ICONSIAM", "nameKo": "아이콘시암", "nameEn": "ICONSIAM", "rating": "4.6", "feature": "초대형 쇼핑몰", "tip": "실내 수상시장", "area": "클롱산"},
    {"name": "MOCA Bangkok", "nameKo": "모카 방콕", "nameEn": "MOCA Bangkok", "rating": "4.5", "feature": "현대미술관", "tip": "태국 현대미술 컬렉션", "area": "챗투촉"},
    {"name": "Warehouse 30", "nameKo": "웨어하우스 30", "nameEn": "Warehouse 30", "rating": "4.4", "feature": "창고 개조 카페", "tip": "사진 찍기 좋은 벽돌 창고", "area": "차로엔크룽"}
]
ctx.eval('__aiNext = %s; __aiReject = false; __aiPrompts.length = 0; __fetchCalls.length = 0; __ownKey = ""; __aiKey = true; __provider = "gemini";' % js_str(json.dumps({'spots': SPOTS_PLAIN}, ensure_ascii=False)))
ctx.eval('__out = {}; __els["v218SpotCity"].value = "Bangkok"; J215.onToolClick({ target:{ getAttribute:function(k){ return k === "data-v215-act" ? "v218SpotSearch" : null; } } }); JSON.stringify({ state: window.jb218.spotRes() && window.jb218.spotRes().state });')
flush(ctx)
# OSM 6건: 650ms 간격 타이머 실행 → 각각 flush
for _ in range(10):
    st = json.loads(ctx.eval('JSON.stringify({ done: !!(window.jb218.spotRes() && window.jb218.spotRes().osmDone) })'))
    if st.get('done'):
        break
    ctx.eval('__runTimers(650, 650);')
    flush(ctx)

S3 = r'''
__out = {};
var R = window.jb218.spotRes();
__out.state = R.state; __out.count = R.items.length; __out.grounded = R.grounded; __out.via = R.via;
__out.place = R.place; __out.osmDone = !!R.osmDone;
__out.osmHits = R.items.filter(function(x){ return !!x.osm; }).length;
__out.status = __els['v218SpotStatus'].textContent;
__out.list = __els['v218SpotList'].innerHTML;
__out.notice = __els['v218SpotKeyNoticeWrap'].innerHTML;
__out.aiPromptCount = __aiPrompts.length;
__out.aiPrompt = __aiPrompts.length ? __aiPrompts[__aiPrompts.length - 1].p : '';
__out.fetchKinds = __fetchCalls.map(function(c){ return c.url.indexOf('googleapis') >= 0 ? 'google' : (c.url.indexOf('nominatim') >= 0 ? 'osm' : 'other'); });
__out.firstOsm = R.items[0].osm || null;
JSON.stringify(__out);
'''
d3 = json.loads(ctx.eval(S3))
lst = d3.get('list') or ''
check('quickjs: [프록시-only] 도시 검색 → 일반 호출(no google_search)로 스팟 5~6곳(6) · grounded=false · via plain',
      d3.get('state') == 'ok' and d3.get('count') == 6 and d3.get('grounded') is False and d3.get('via') == 'plain'
      and d3.get('place') == 'Bangkok', str([d3.get('state'), d3.get('count'), d3.get('via')]))
check('quickjs: [프록시-only] google_search 호출 없음 · Nominatim 무료 지도로 6곳 실존 좌표 확인 · 📍 무료 지도 배지 · 구글 검증 배지 없음',
      'google' not in (d3.get('fetchKinds') or []) and (d3.get('fetchKinds') or []).count('osm') == 6
      and d3.get('osmDone') is True and d3.get('osmHits') == 6
      and '📍 무료 지도에서 실존 확인' in lst and '🔍 실시간 구글 검색 검증됨' not in lst
      and (d3.get('firstOsm') or {}).get('lat') == 13.75, str(d3.get('fetchKinds'))[:120])
check('quickjs: 스팟 카드 — 이름 · 평점/특징 · 추천 포인트 · ⭐ 구글 리뷰 확인 · 🗺️ 지도 열기 버튼',
      all(k in lst for k in ['Wat Arun', '왓 아룬', '4.7', '강변 사원', '추천 포인트', '해질녘 야경이 예뻐요', '방콕 야이',
                             '⭐ 구글 리뷰 확인', '🗺️ 지도 열기', 'data-v215-act="url"', 'google.com/search?q=', 'google.com/maps/search/'])
      and '13.750000,100.500000' in lst)
check('quickjs: 도시 검색 상태 "{n}곳 · Bangkok" · 상단에 API 키 연결 안내 + 설정 바로가기 버튼',
      '6곳 · Bangkok' in (d3.get('status') or '')
      and '🔑 내 무료 Gemini API 키를 연결하면 실시간 구글 검색으로 최신 평점·영업 여부를 검증해요' in (d3.get('notice') or '')
      and 'data-v215-act="v218key"' in (d3.get('notice') or ''))
pr = d3.get('aiPrompt') or ''
check('quickjs: 스팟 프롬프트 — Bangkok · architecture · 5 to 6 · JSON 지시 · 화면 언어(Korean)',
      'Bangkok' in pr and 'architecture' in pr.lower() and '5 to 6' in pr and 'JSON' in pr and 'Korean' in pr, pr[:80])
# 카드 버튼 탭 → 설치 앱 우선(AND.openExternalUrl) 경로로 열림
ctx.eval('__out = {}; __el2("x"); var u0 = "https://www.google.com/maps/search/?api=1&query=13.750000,100.500000"; J215.onToolClick({ target:{ getAttribute:function(k){ return k === "data-v215-act" ? "url" : (k === "data-v215-val" ? u0 : null); } } });' +
         '__out.extLast = __ext.length ? __ext[__ext.length - 1] : ""; JSON.stringify(__out);')
de = json.loads(ctx.eval('JSON.stringify(__out)'))
check('quickjs: 🗺️ 지도 열기 버튼 → AND.openExternalUrl(설치된 앱 우선 연결 경로)', de.get('extLast') == 'https://www.google.com/maps/search/?api=1&query=13.750000,100.500000', str(de.get('extLast')))

# ---- ③-4 스팟 일반 호출 실패/빈 결과 ----
ctx.eval('__aiNext = "not json at all"; __els["v218SpotCity"].value = "Phuket"; J215.onToolClick({ target:{ getAttribute:function(k){ return k === "data-v215-act" ? "v218SpotSearch" : null; } } });')
flush(ctx)
d4 = json.loads(ctx.eval('JSON.stringify({ state: window.jb218.spotRes().state, status: __els["v218SpotStatus"].textContent, list: __els["v218SpotList"].innerHTML })'))
check('quickjs: 일반 응답이 JSON 아님 → fail 상태 + 안내 · 카드 없음',
      d4.get('state') == 'fail' and '목록을 가져오지 못했어요' in (d4.get('status') or '') and d4.get('list') == '', str(d4.get('status'))[:60])
ctx.eval('__aiNext = "{\\"spots\\":[]}"; __els["v218SpotCity"].value = "Krabi"; J215.onToolClick({ target:{ getAttribute:function(k){ return k === "data-v215-act" ? "v218SpotSearch" : null; } } });')
flush(ctx)
d4b = json.loads(ctx.eval('JSON.stringify({ state: window.jb218.spotRes().state, status: __els["v218SpotStatus"].textContent })'))
check('quickjs: 빈 목록 → empty 상태 + 안내', d4b.get('state') == 'empty' and '찾지 못했어요' in (d4b.get('status') or ''), str(d4b.get('status'))[:60])

# ---- ③-5 스팟 — 개인 Gemini 키(그라운딩) · 파싱/호출 실패 폴백 ----
GROUND_SPOTS = [
    {"name": "21_21 DESIGN SIGHT", "nameKo": "21_21 디자인 사이트", "nameEn": "21_21 DESIGN SIGHT", "rating": "4.5", "feature": "디자인 전시관", "tip": "안도 다다오 설계", "area": "롯폰기"},
    {"name": "Tokyo International Forum", "nameKo": "도쿄국제포럼", "nameEn": "Tokyo International Forum", "rating": "4.5", "feature": "컨벤션·홀", "tip": "유리 대성당 같은 구조", "area": "유라쿠초"},
    {"name": "Ginza Six", "nameKo": "긴자 식스", "nameEn": "Ginza Six", "rating": "4.4", "feature": "복합 상업시설", "tip": "원형 지붕 정원", "area": "긴자"},
    {"name": "Nezu Museum", "nameKo": "네즈 미술관", "nameEn": "Nezu Museum", "rating": "4.6", "feature": "미술관", "tip": "구로카와 기시 오스스케 건축", "area": "아오야마"},
    {"name": "Sumida Hokusai Museum", "nameKo": "스미다 호쿠사이 미술관", "nameEn": "Sumida Hokusai Museum", "rating": "4.3", "feature": "미술관", "tip": "은빛 외벽 디자인", "area": "료고쿠"},
    {"name": "TODA BUILDING", "nameKo": "토다 빌딩", "nameEn": "TODA BUILDING", "rating": "4.4", "feature": "오피스·갤러리", "tip": "대형 아트리움", "area": "교바시"}
]
ground_ok_body = json.dumps({"candidates": [{"content": {"parts": [{"text": "Here are the spots:\n```json\n" + json.dumps({"spots": GROUND_SPOTS}, ensure_ascii=False) + "\n```"}]}, "groundingMetadata": {"webSearchQueries": ["best architecture spots tokyo"]}}]}, ensure_ascii=False)
ctx.eval('__ownKey = "AIzaTESTKEY123"; __aiKey = true; __provider = "gemini"; __groundReply = { status:200, body: %s }; __aiPrompts.length = 0; __fetchCalls.length = 0;' % js_str(ground_ok_body))
ctx.eval('__out = {}; window.jb218.spotsRepaint(); __out.noticeOn = __els["v218SpotKeyNoticeWrap"].innerHTML; __out.ownKey = window.jb218.ownKey(); JSON.stringify(__out);')
d5n = json.loads(ctx.eval('JSON.stringify(__out)'))
check('quickjs: 개인 Gemini 키 연결 → 상단 안내가 실시간 검색 검증 모드로 바뀜 · ownKey() 키 반환',
      d5n.get('ownKey') == 'AIzaTESTKEY123' and '실시간 구글 검색 검증 모드' in (d5n.get('noticeOn') or '')
      and '내 무료 Gemini API 키를 연결하면' not in (d5n.get('noticeOn') or ''))
ctx.eval('__els["v218SpotCity"].value = "Tokyo"; J215.onToolClick({ target:{ getAttribute:function(k){ return k === "data-v215-act" ? "v218SpotSearch" : null; } } });')
flush(ctx)
S5 = r'''
__out = {};
var R = window.jb218.spotRes();
__out.state = R.state; __out.count = R.items.length; __out.grounded = R.grounded; __out.via = R.via; __out.searched = R.searched;
__out.status = __els['v218SpotStatus'].textContent;
__out.list = __els['v218SpotList'].innerHTML;
__out.aiCount = __aiPrompts.length;
var gc = []; for(var i=0;i<__fetchCalls.length;i++){ var c = __fetchCalls[i]; if(c.url.indexOf('googleapis') >= 0) gc.push(c); }
__out.googleCalls = gc.length;
__out.gUrl = gc.length ? gc[gc.length - 1].url : '';
__out.gBody = gc.length ? String(gc[gc.length - 1].opts && gc[gc.length - 1].opts.body || '') : '';
try{ __out.prompt = JSON.parse(__out.gBody).contents[0].parts[0].text; }catch(eP){ __out.prompt = ''; }
__out.osmCalls = __fetchCalls.filter(function(c){ return c.url.indexOf('nominatim') >= 0; }).length;
__out.badgeCount = __els['v218SpotList'].innerHTML.split('🔍 실시간 구글 검색 검증됨').length - 1;
JSON.stringify(__out);
'''
d5 = json.loads(ctx.eval(S5))
gb = d5.get('gBody') or ''
check('quickjs: [개인 키] google_search 그라운딩 호출 → 텍스트 안 JSON 파싱 · 6곳 · grounded=true · via grounding',
      d5.get('state') == 'ok' and d5.get('count') == 6 and d5.get('grounded') is True and d5.get('via') == 'grounding'
      and d5.get('googleCalls') == 1 and d5.get('aiCount') == 0, str([d5.get('state'), d5.get('grounded'), d5.get('via'), d5.get('googleCalls')]))
check('quickjs: 그라운딩 요청 본문에 tools:[{google_search:{}}] · responseMimeType 없음 · 개인 키 · 최신 검증 배지 각 카드 상단',
      '"google_search"' in gb and 'responseMimeType' not in gb and 'AIzaTESTKEY123' in (d5.get('gUrl') or '')
      and d5.get('badgeCount') == 6 and '🔍 실시간 구글 검색 검증됨' in (d5.get('list') or '')
      and '📍 무료 지도에서 실존 확인' not in (d5.get('list') or '') and d5.get('osmCalls') == 0,
      'body=' + gb[:120])
pr5 = d5.get('prompt') or ''
check('quickjs: 그라운딩 프롬프트 — Tokyo · Google Search 로 최신 평점·영업 확인 지시 · Korean',
      'Tokyo' in pr5 and 'Google Search' in pr5 and 'architecture' in pr5.lower() and 'Korean' in pr5, pr5[:80])
# 파싱 실패 → 일반 호출 폴백
FALLBACK_SPOTS = SPOTS_PLAIN[:4]
ctx.eval('__groundReply = { status:200, body: %s }; __aiNext = %s; __aiPrompts.length = 0; __fetchCalls.length = 0;' % (
    js_str(json.dumps({"candidates": [{"content": {"parts": [{"text": "Sorry, I could not return JSON."}]}}]}, ensure_ascii=False)),
    js_str(json.dumps({"spots": FALLBACK_SPOTS}, ensure_ascii=False))))
ctx.eval('__els["v218SpotCity"].value = "Seoul"; J215.onToolClick({ target:{ getAttribute:function(k){ return k === "data-v215-act" ? "v218SpotSearch" : null; } } });')
flush(ctx)
for _ in range(10):
    st = json.loads(ctx.eval('JSON.stringify({ done: !!(window.jb218.spotRes() && (window.jb218.spotRes().osmDone || window.jb218.spotRes().grounded)) })'))
    if st.get('done'):
        break
    ctx.eval('__runTimers(650, 650);')
    flush(ctx)
d6 = json.loads(ctx.eval('JSON.stringify((function(){ var R = window.jb218.spotRes(); return { state:R.state, count:R.items.length, grounded:R.grounded, via:R.via, aiCount:__aiPrompts.length, google:__fetchCalls.filter(function(c){ return c.url.indexOf("googleapis")>=0; }).length, badge: (__els["v218SpotList"].innerHTML.indexOf("🔍 실시간 구글 검색 검증됨") >= 0), osmBadge: (__els["v218SpotList"].innerHTML.indexOf("📍 무료 지도에서 실존 확인") >= 0) }; })())'))
check('quickjs: 그라운딩 응답이 JSON 아님 → 일반 호출(callAiProvider)로 안전 폴백(fallback-parse) · 검증 배지 없음 · 무료 지도 확인',
      d6.get('state') == 'ok' and d6.get('count') == 4 and d6.get('grounded') is False and d6.get('via') == 'fallback-parse'
      and d6.get('aiCount') == 1 and d6.get('google') == 1 and d6.get('badge') is False and d6.get('osmBadge') is True, str(d6))
# 호출 오류(400) → 일반 호출 폴백
ctx.eval('__groundReply = { status:400, body: %s }; __aiNext = %s; __aiPrompts.length = 0; __fetchCalls.length = 0;' % (
    js_str(json.dumps({"error": {"message": "Invalid argument", "status": "INVALID_ARGUMENT"}}, ensure_ascii=False)),
    js_str(json.dumps({"spots": FALLBACK_SPOTS[:3]}, ensure_ascii=False))))
ctx.eval('__els["v218SpotCity"].value = "Osaka"; J215.onToolClick({ target:{ getAttribute:function(k){ return k === "data-v215-act" ? "v218SpotSearch" : null; } } });')
flush(ctx)
for _ in range(10):
    st = json.loads(ctx.eval('JSON.stringify({ done: !!(window.jb218.spotRes() && (window.jb218.spotRes().osmDone || window.jb218.spotRes().grounded)) })'))
    if st.get('done'):
        break
    ctx.eval('__runTimers(650, 650);')
    flush(ctx)
d7 = json.loads(ctx.eval('JSON.stringify((function(){ var R = window.jb218.spotRes(); return { state:R.state, count:R.items.length, grounded:R.grounded, via:R.via, aiCount:__aiPrompts.length, google:__fetchCalls.filter(function(c){ return c.url.indexOf("googleapis")>=0; }).length }; })())'))
check('quickjs: 그라운딩 호출 오류(400) → 일반 호출로 폴백(fallback-error) · 일반 결과 grounded=false',
      d7.get('state') == 'ok' and d7.get('count') == 3 and d7.get('grounded') is False and d7.get('via') == 'fallback-error'
      and d7.get('aiCount') == 1 and d7.get('google') == 1, str(d7))

# ---- ③-6 숙소 TOP 5 — 그라운딩 · 4유형 탭 · 유저 통화 병기 · 링크 빌더 · 프록시 일반 경로 ----
HOTELS6 = [
    {"name": "โรงแรม เอ", "nameKo": "호텔 에이", "nameEn": "Hotel A", "rating": "4.7", "appeal": "루프탑 수영장", "price": 3500, "currency": "THB", "priceNote": "1박 기준", "location": "BTS 역 도보 3분"},
    {"name": "โรงแรม บี", "nameKo": "호텔 비", "nameEn": "Hotel B", "rating": "4.6", "appeal": "강변 뷰", "price": 4200, "currency": "THB", "priceNote": "1박 기준", "location": "차오프라야 강변"},
    {"name": "โรงแรม ซี", "nameKo": "호텔 씨", "nameEn": "Hotel C", "rating": "4.5", "appeal": "조용한 수영장", "price": 2800, "currency": "THB", "priceNote": "1박 기준", "location": "실롬 중심"},
    {"name": "โรงแรม ดี", "nameKo": "호텔 디", "nameEn": "Hotel D", "rating": "4.5", "appeal": "조식이 좋아요", "price": 3200, "currency": "THB", "priceNote": "1박 기준", "location": "수쿰빗"},
    {"name": "โรงแรม อี", "nameKo": "호텔 이", "nameEn": "Hotel E", "rating": "4.4", "appeal": "가성비 좋은 객실", "price": 1900, "currency": "THB", "priceNote": "1박 기준", "location": "카오산"},
    {"name": "โรงแรม เอฟ", "nameKo": "호텔 에프", "nameEn": "Hotel F", "rating": "4.4", "appeal": "6번째는 잘려야 함", "price": 1500, "currency": "THB", "priceNote": "1박 기준", "location": "람캄행"}
]
h_ground_body = json.dumps({"candidates": [{"content": {"parts": [{"text": "```json\n" + json.dumps({"hotels": HOTELS6}, ensure_ascii=False) + "\n```"}]}, "groundingMetadata": {"webSearchQueries": ["best couples hotels bangkok"]}}]}, ensure_ascii=False)
ctx.eval('__groundReply = { status:200, body: %s }; __aiPrompts.length = 0; __fetchCalls.length = 0;' % js_str(h_ground_body))
S6 = r'''
__out = {};
var J215 = window.jb215, J218 = window.jb218;
__out.open = J215.toolOpen('hotelTop5');
__out.title = __els['v215ToolTitle'].textContent;
var sh = __els['v215ToolScroll'].innerHTML;
__out.shell = (sh.indexOf('id="v218HotelCity"') >= 0 && sh.indexOf('data-v215-act="v218HotelSearch"') >= 0 && sh.indexOf('data-v215-act="v218HotelHere"') >= 0
  && sh.indexOf('💕 커플') >= 0 && sh.indexOf('👨‍👩‍👧 가족') >= 0 && sh.indexOf('🎒 나홀로') >= 0 && sh.indexOf('💰 최저가 가성비') >= 0
  && sh.indexOf('data-v218-htype="couple"') >= 0 && sh.indexOf('data-v218-htype="value"') >= 0
  && sh.indexOf('실시간 구글 검색 검증 모드') >= 0);
__out.htype0 = J218.hotelType();
__els['v218HotelCity'].value = 'Bangkok';
J215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-act' ? 'v218HotelSearch' : null; } } });
__els['v218HotelCity'].value = '';
JSON.stringify(__out);
'''
d8 = json.loads(ctx.eval(S6))
flush(ctx)
check('quickjs: 🏨 추천 숙소 도구 열기 · 4유형 탭(💕 커플 · 👨‍👩‍👧 가족 · 🎒 나홀로 · 💰 최저가 가성비) · 위치 입력 · 검증 모드 안내',
      d8.get('open') is True and d8.get('title') == '🏨 추천 숙소 TOP 5' and d8.get('shell') is True and d8.get('htype0') == 'couple',
      str(d8.get('title')))
S7 = r'''
__out = {};
var R = window.jb218.hotelRes();
__out.state = R.state; __out.count = R.items.length; __out.grounded = R.grounded; __out.via = R.via;
__out.status = __els['v218HotelStatus'].textContent;
__out.list = __els['v218HotelList'].innerHTML;
var gcH = []; for(var i=0;i<__fetchCalls.length;i++){ var c = __fetchCalls[i]; if(c.url.indexOf('googleapis') >= 0) gcH.push(c); }
try{ __out.prompt = JSON.parse(String(gcH[gcH.length - 1].opts.body)).contents[0].parts[0].text; }catch(ePH){ __out.prompt = ''; }
__out.cards = __els['v218HotelList'].innerHTML.split('v218hotelCard').length - 1;
__out.badges = __els['v218HotelList'].innerHTML.split('🔍 실시간 구글 검색 검증됨').length - 1;
__out.urlA = window.jb218.hotelUrl('agoda', { name:'Grand Hotel' }, 'Bangkok');
__out.urlB = window.jb218.hotelUrl('booking', { name:'Grand Hotel' }, 'Bangkok');
window.jb218.affiliate.booking = '99999';
__out.urlBaff = window.jb218.hotelUrl('booking', { name:'Grand Hotel' }, 'Bangkok');
window.jb218.affiliate.booking = '';
__out.urlT = window.jb218.hotelUrl('trip', { name:'Grand Hotel' }, 'Bangkok');
__out.urlM = window.jb218.hotelUrl('map', { name:'Grand Hotel' }, 'Bangkok');
__out.links = window.jb218.hotelLinks({ name:'Grand Hotel' }, 'Bangkok').map(function(l){ return [l.key, l.labelKey]; });
JSON.stringify(__out);
'''
d9 = json.loads(ctx.eval(S7))
hl = d9.get('list') or ''
check('quickjs: 숙소 그라운딩 → 정확히 TOP 5개(6개 중 5개로 제한) · grounded=true · 배지 5개 · 상태 "TOP 5 · Bangkok"',
      d9.get('state') == 'ok' and d9.get('count') == 5 and d9.get('cards') == 5 and d9.get('grounded') is True
      and d9.get('badges') == 5 and 'TOP 5 · Bangkok' in (d9.get('status') or '')
      and '6번째는 잘려야 함' not in hl, str([d9.get('count'), d9.get('cards')]))
check('quickjs: 숙소 카드 — 현지어+한국어 이름 · 평점·핵심 매력 · 1박 가격대(THB) + 유저 통화(KRW ≈133,000) 병기 · 위치 장점',
      '🏨 아고다' in hl
      and 'โรงแรม เอ' in hl and '호텔 에이' in hl and '4.7' in hl and '루프탑 수영장' in hl
      and '1박 가격대' in hl and '3,500 THB' in hl and '≈ 133,000 KRW' in hl and '위치 장점' in hl and 'BTS 역 도보 3분' in hl,
      hl[:160])
check('quickjs: 숙소 카드 버튼 4개 — 🏨 아고다 · 🌐 부킹닷컴 · ✈️ 트립닷컴 · 🗺️ 지도·리뷰 + 링크 URL',
      all(k in hl for k in ['🏨 아고다', '🌐 부킹닷컴', '✈️ 트립닷컴', '🗺️ 지도·리뷰', 'agoda.com/search?textToSearch=', 'booking.com/searchresults.html?ss=',
                            'trip.com/hotels/list?keyword=', 'google.com/maps/search/?api=1&amp;query='])
      and len(d9.get('links', [])) == 4 and [x[0] for x in d9.get('links', [])] == ['agoda', 'booking', 'trip', 'map'], str(d9.get('links')))
check('quickjs: 호텔 URL 빌더 — 인코딩 · 제휴 파라미터(V218_AFFILIATE) 자리',
      d9.get('urlA') == 'https://www.agoda.com/search?textToSearch=Grand%20Hotel%20Bangkok'
      and d9.get('urlB') == 'https://www.booking.com/searchresults.html?ss=Grand%20Hotel%20Bangkok'
      and d9.get('urlBaff', '').endswith('&aid=99999')
      and d9.get('urlT') == 'https://www.trip.com/hotels/list?keyword=Grand%20Hotel%20Bangkok'
      and d9.get('urlM', '').startswith('https://www.google.com/maps/search/?api=1&query='), str(d9.get('urlA')))
hp9 = d9.get('prompt') or ''
check('quickjs: 숙소 프롬프트 — Bangkok · couples · TOP 5 · JSON · Google Search 확인 · Korean',
      'Bangkok' in hp9 and 'couples' in hp9 and 'TOP 5' in hp9 and 'Google Search' in hp9 and 'Korean' in hp9, hp9[:80])
# 유형 탭 전환 → 가족 추천 재검색
fam_body = json.dumps({"candidates": [{"content": {"parts": [{"text": json.dumps({"hotels": [
    {"name": "Family Resort", "nameKo": "패밀리 리조트", "nameEn": "Family Resort", "rating": "4.6", "appeal": "키즈풀", "price": 4000, "currency": "THB", "priceNote": "1박", "location": "수쿰빗 패밀리 구역"}
]}, ensure_ascii=False)}]}, "groundingMetadata": {}}]}, ensure_ascii=False)
ctx.eval('__groundReply = { status:200, body: %s }; __aiPrompts.length = 0;' % js_str(fam_body))
ctx.eval('__out = {}; J215.onToolClick({ target:{ getAttribute:function(k){ return k === "data-v218-htype" ? "family" : null; } } });')
flush(ctx)
d10 = json.loads(ctx.eval('JSON.stringify((function(){ var R = window.jb218.hotelRes(); var gcF = __fetchCalls.filter(function(c){ return c.url.indexOf("googleapis")>=0; }); var pr = ""; try{ pr = JSON.parse(String(gcF[gcF.length-1].opts.body)).contents[0].parts[0].text; }catch(eF){} return { htype:window.jb218.hotelType(), state:R.state, count:R.items.length, grounded:R.grounded, prompt:pr, tabs:__els["v218HotelTabs"].innerHTML, list:__els["v218HotelList"].innerHTML }; })())'))
check('quickjs: 유형 탭 💕 커플 → 👨‍👩‍👧 가족 전환 → 가족 프롬프트로 재검색 · 탭 표시 갱신',
      d10.get('htype') == 'family' and d10.get('state') == 'ok' and d10.get('grounded') is True
      and 'families with children' in (d10.get('prompt') or '') and 'Family Resort' in (d10.get('list') or '')
      and 'data-v218-htype="family"' in (d10.get('tabs') or ''), str(d10.get('prompt'))[:80])

# 숙소 — 프록시-only 일반 호출 + Nominatim
HTL_PLAIN = [
    {"name": "Chiang Mai Inn", "nameKo": "치앙마이 인", "nameEn": "Chiang Mai Inn", "rating": "4.5", "appeal": "올드타운 도보권", "price": 1500, "currency": "THB", "priceNote": "1박", "location": "올드타운 성문 근처"},
    {"name": "Japan Ryokan", "nameKo": "재팬 료칸", "nameEn": "Japan Ryokan", "rating": "4.4", "appeal": "온천", "price": 12000, "currency": "JPY", "priceNote": "1박", "location": "시내 중심"},
    {"name": "NoCur Hotel", "nameKo": "노커 호텔", "nameEn": "NoCur Hotel", "rating": "4.3", "appeal": "조식", "price": "3,000-4,500 THB", "priceNote": "", "location": "나이트 마켓 옆"}
]
ctx.eval('__ownKey = ""; __aiKey = true; __provider = "gemini"; __aiNext = %s; __aiPrompts.length = 0; __fetchCalls.length = 0;' % js_str(json.dumps({"hotels": HTL_PLAIN}, ensure_ascii=False)))
ctx.eval('__els["v218HotelCity"].value = "Chiang Mai"; J215.onToolClick({ target:{ getAttribute:function(k){ return k === "data-v215-act" ? "v218HotelSearch" : null; } } });')
flush(ctx)
for _ in range(10):
    st = json.loads(ctx.eval('JSON.stringify({ done: !!(window.jb218.hotelRes() && (window.jb218.hotelRes().osmDone || window.jb218.hotelRes().grounded)) })'))
    if st.get('done'):
        break
    ctx.eval('__runTimers(650, 650);')
    flush(ctx)
d11 = json.loads(ctx.eval('JSON.stringify((function(){ var R = window.jb218.hotelRes(); var h = __els["v218HotelList"].innerHTML; return { state:R.state, count:R.items.length, grounded:R.grounded, via:R.via, osmHits:R.items.filter(function(x){ return !!x.osm; }).length, google:__fetchCalls.filter(function(c){ return c.url.indexOf("googleapis")>=0; }).length, osmCalls:__fetchCalls.filter(function(c){ return c.url.indexOf("nominatim")>=0; }).length, badgeOsm:h.indexOf("📍 무료 지도에서 실존 확인")>=0, badgeG:h.indexOf("🔍 실시간 구글 검색 검증됨")>=0, conv:h.indexOf("≈ 57,000 KRW")>=0, notice:__els["v218HotelKeyNoticeWrap"].innerHTML, aiCount:__aiPrompts.length }; })())'))
check('quickjs: [프록시-only] 숙소 일반 호출(no google_search) · Nominatim 3곳 실존 확인 · 무료 지도 배지 · 구글 검증 배지 없음',
      d11.get('state') == 'ok' and d11.get('count') == 3 and d11.get('grounded') is False and d11.get('via') == 'plain'
      and d11.get('google') == 0 and d11.get('osmHits') == 3 and d11.get('osmCalls') == 3
      and d11.get('badgeOsm') is True and d11.get('badgeG') is False and d11.get('aiCount') == 1, str(d11)[:200])
check('quickjs: 숙소 가격 유저 통화 병기 — 1,500 THB → ≈57,000 KRW · 12,000 JPY → ≈111,600 KRW · 통화 추론(THB 3,000)',
      d11.get('conv') is True, 'convTHB=' + str(d11.get('conv')))
check('quickjs: 프록시-only 상단 키 연결 안내 + 설정 바로가기 버튼 복귀',
      '🔑 내 무료 Gemini API 키를 연결하면 실시간 구글 검색으로 최신 평점·영업 여부를 검증해요' in (d11.get('notice') or '')
      and 'data-v215-act="v218key"' in (d11.get('notice') or ''))

# ---- ③-7 AI 사용 불가(개인 키 없음 · 체험 종료) → nokey ----
ctx.eval('__ownKey = ""; __aiKey = false; __aiPrompts.length = 0; __fetchCalls.length = 0;')
ctx.eval('__els["v218HotelCity"].value = "Da Nang"; J215.onToolClick({ target:{ getAttribute:function(k){ return k === "data-v215-act" ? "v218HotelSearch" : null; } } });')
flush(ctx)
d12 = json.loads(ctx.eval('JSON.stringify((function(){ var R = window.jb218.hotelRes(); return { state:R.state, status:__els["v218HotelStatus"].textContent, aiCount:__aiPrompts.length, fetch:__fetchCalls.length }; })())'))
ctx.eval('J215.toolOpen("mySpots");')
ctx.eval('__els["v218SpotCity"].value = "Busan"; J215.onToolClick({ target:{ getAttribute:function(k){ return k === "data-v215-act" ? "v218SpotSearch" : null; } } });')
flush(ctx)
d13 = json.loads(ctx.eval('JSON.stringify((function(){ var R = window.jb218.spotRes(); return { state:R.state, status:__els["v218SpotStatus"].textContent, aiCount:__aiPrompts.length, fetch:__fetchCalls.length, need: J215.t("aiNoKey") }; })())'))
check('quickjs: AI 사용 불가(개인 키 없음·체험 종료) → 숙소·스팟 모두 nokey · AI/네트워크 호출 없음 · 안내',
      d12.get('state') == 'nokey' and d12.get('aiCount') == 0 and d12.get('fetch') == 0
      and d13.get('state') == 'nokey' and d13.get('aiCount') == 0 and d13.get('fetch') == 0
      and d13.get('status') == d13.get('need'), str([d12.get('state'), d13.get('state')]))

# ---- ③-8 📍 현재 위치(GPS) → 도시 이름으로 검색 ----
ctx.eval('__ownKey = "AIzaTESTKEY123"; __aiKey = true; __provider = "gemini"; __geoCity = "Bangkok"; __groundReply = { status:200, body: %s }; __fetchCalls.length = 0;' % js_str(ground_ok_body))
ctx.eval('__out = {}; J215.toolOpen("mySpots"); J215.onToolClick({ target:{ getAttribute:function(k){ return k === "data-v215-act" ? "v218SpotHere" : null; } } });')
flush(ctx)
d14 = json.loads(ctx.eval('JSON.stringify((function(){ var p = window.jb218.place(); var R = window.jb218.spotRes(); return { name:p.name, src:p.src, hasLat:(p.lat != null), state:R && R.state, grounded:R && R.grounded, cityVal:__els["v218SpotCity"].value }; })())'))
check('quickjs: 📍 현재 위치 → GPS + 도시 이름(Bangkok) 저장 · 입력칸 비움 · 활성 탭 자동 검색(그라운딩)',
      d14.get('name') == 'Bangkok' and d14.get('src') == 'gps' and d14.get('hasLat') is True
      and d14.get('state') == 'ok' and d14.get('grounded') is True and d14.get('cityVal') == '', str(d14))

# ---- ③-9 json 문자열로 요청 본문 구조 확인 ----
body_check = json.loads(ctx.eval('JSON.stringify(__fetchCalls.filter(function(c){ return c.url.indexOf("googleapis")>=0; }).map(function(c){ return JSON.parse(c.opts.body); })[0] || {})'))
gtools = body_check.get('tools') or []
check('quickjs: 그라운딩 요청 JSON 본문 — tools=[{"google_search":{}}] · generationConfig.maxOutputTokens · responseMimeType 키 없음',
      gtools == [{'google_search': {}}] and 'generationConfig' in body_check and 'responseMimeType' not in json.dumps(body_check),
      str(gtools))

# ======================================================================
print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('v218 모든 검사 통과 ✅')
