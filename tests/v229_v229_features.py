# -*- coding: utf-8 -*-
"""v229 검사 — 🛵 현지 배달 앱 · 📦 현지 택배·퀵 · 🛋️ 공항 라운지 퀵 메뉴 · 🗺️ AI 여행 코스 · 🏮 전통시장/🌃 나이트 마켓 · 하단 주변맛집 제거

  ① 🛵 현지 배달 앱 — 🍽️ 레스토랑 부채꼴 delivery · 나라별 인기 배달 앱(패키지명) · GPS 현재 국가 기본 · 나라 칩 ·
       앱 열기(v224OpenApp) · Play 스토어(v224StoreUrl) · 오늘의 숙소 주소 원탭 복사
  ② 📦 현지 택배 · 퀵 — 🧳 여행 준비 부채꼴 parcel · GPS 현재 국가의 택배·퀵 앱 · 앱 열기 · Play 스토어 · 배송조회/예약 웹
  ③ 🛋️ 공항 라운지 — ✈️ 공항 부채꼴 lounge · 공항 혼잡도 창 아래(v219 air)에서 라운지 제거 ·
       무료 라운지 카드 꿀팁 · 출발 2~3일 전 더 라운지 앱 확인 · 반값 이용권 대안 · 앱/웹 열기
  ④ 🗺️ AI 여행 코스 — 🧳 여행 준비 부채꼴 course · 일정/스타일 칩(복수 선택) → 7개 국어 완성 멘트 자동 입력 · 음성 입력 ·
       저장된 항공편·숙소 자동 반영 · callAiProvider → 1일차~N일차 (🌅 오전 · 🍜 점심 맛집 2~3곳 · ☀️ 오후 · 🍽️ 저녁 맛집 2~3곳 · 🌙 밤)
       · 장소별 🚕 택시(목적지 자동 복사+택시 열기) · 🚇 대중교통(travelmode=transit) · 🗺️ 지도 · 하루 전체 동선(다중 경유지)
       · ✅ 확정 · 추가 요청으로 다시 짜기 · localStorage jb229_course_v1 저장
  ⑤ 🏮 전통시장 · 🌃 나이트 마켓 — V218_INTERESTS 10종
  ⑥ 하단 🍽️ 주변 맛집(#hubPlacesBtn) 제거 — 🍽️ 레스토랑 부채꼴 restNearby 로 이동
  ⑦ versionCode 248 / versionName 1.0.129 · v229 공지 7개 국어 맨 위 · esprima · assets 일치

  python3 tests/v229_v229_features.py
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

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
NONKO = ['en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-82s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-82s %s' % (name, detail))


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
    j = src.find('{', i)
    depth, k, q = 0, j, None
    while k < len(src):
        c = src[k]
        if q:
            if c == '\\':
                k += 2
                continue
            if c == q:
                q = None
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
    return src[i:]


def func_src(src, name):
    return brace_src(src, 'function ' + name + '(')


def flush(ctx, n=500):
    for _ in range(n):
        try:
            if not ctx.execute_pending_job():
                break
        except Exception as e:
            print('   job err', str(e)[:160])
            break


# ======================================================================
print('\n[① 버전 · 공지 · esprima · assets 일치]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 329', vc is not None and int(vc.group(1)) == 329, vc.group(1) if vc else '')
check('gradle versionName 1.0.129', vn is not None and vn.group(1) == '1.0.129', vn.group(1) if vn else '')
check('푸터 1.0.129', '<div class="footver">June bee Version 1.0.129</div>' in html)
check('여행비서 버전 표기 1.0.129', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.129<', html) is not None)
check('appVersion 7개 국어 = 1.0.129 · 1.0.129 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.129'[^}]*es:'June bee Version 1\.0\.129'\}", html) is not None
      and html.count('1.0.129') == 9, str(html.count('1.0.129')))
check('1.0.28 잔재 0', html.count('1.0.28') == 0)
cards = re.findall(r'✨ June bee v229 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v229 공지 카드 7장 추출', len(cards) == 7, str(len(cards)))
badc = [c[:24] for idx, c in enumerate(cards) if idx > 0 and HANGUL.search(c)]
check('v229 공지 비한국어 6장 한국어 0건', len(cards) == 7 and not badc, str(badc[:3]))
check('v229 공지가 각 언어 맨 위(v228 카드보다 앞)',
      html.find('✨ June bee v229 ') < html.find('✨ June bee v228 ')
      and html.count('✨ June bee v234 ') == 7)
check('v229 한국어 공지 — 배달 앱·택배·AI 여행 코스·점심/저녁 맛집 2~3곳·택시·대중교통·전통시장·나이트 마켓·라운지·주변 맛집 정리',
      len(cards) == 7 and all(k in cards[0] for k in ['현지 배달 앱', '현지 택배', 'AI 여행 코스', '점심 맛집', '저녁 맛집', '택시', '대중교통',
                                                     '전통시장', '나이트 마켓', '공항 라운지', '주변 맛집']),
      (cards[0][:60] if cards else ''))
scripts = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
parse_ok = True
for s in scripts:
    if not s.strip():
        continue
    try:
        esprima.parseScript(s)
    except Exception as e:
        parse_ok = False
        print('   esprima err', str(e)[:200])
check('esprima — 모든 script 블록 문법 통과', parse_ok)
check('assets/index.html 과 바이트 동일',
      os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# ======================================================================
print('\n[② 부채꼴 구성 — 배달(rest) · 택배·코스(prep) · 라운지(air)]')
# ======================================================================
fans = cut('  var V215_FANS = [', '  var V215_WX_FAN', html)
rest_fan = cut("{ id:'v205RestFolder'", "{ id:'v205PrepFolder'", fans)
prep_fan = cut("{ id:'v205PrepFolder'", "{ id:'v210AirFolder'", fans)
air_fan = cut("{ id:'v210AirFolder'", "{ id:'aiLiveBtn'", fans)
check('🍽️ 레스토랑 부채꼴 맨 첫 번째(index 0)에 delivery(🛵, q_delivery) — v231',
      "{ id:'delivery', ico:'🛵', k:'q_delivery' }" in rest_fan
      and rest_fan.find("id:'delivery'") < rest_fan.find("id:'restNearby'"))
check('📦 parcel · 🏨 hotelTop5 는 v234 서랍 도구(move 그룹) · 🗺️ course 는 출발 준비(prep 그룹) · ✈️ 🛃 customs 는 공항·출입국(air) (v306 7폴더)',
      "{ id:'parcel', ico:'📦', k:'q_parcel', g:'move' }" in html and "{ id:'course', ico:'🗺️', k:'q_course', g:'prep' }" in html
      and "{ id:'hotelTop5', ico:'🏨', k:'q_hotelTop5', g:'move' }" in html and "{ id:'customs', ico:'🛃', k:'q_customs', g:'air' }" in html)
check('✈️ 공항 부채꼴에 lounge(🛋️, q_lounge) — cheapFlight 뒤',
      "{ id:'lounge', ico:'🛋️', k:'q_lounge' }" in air_fan
      and air_fan.find("id:'cheapFlight'") < air_fan.find("id:'lounge'"))
check('V215_TOOL_ACTIONS · 제목 키 · v215ToolHtml 연결',
      "delivery:'delivery', parcel:'parcel', course:'course', lounge:'lounge', taxRefund:'taxRefund' };" in html
      and "delivery:'tDelivery', parcel:'tParcel', course:'tCourse', lounge:'tLounge', taxRefund:'q_taxRefund' };" in html
      and "if(id === 'delivery') return v215HtmlDelivery();" in html and "if(id === 'parcel') return v215HtmlParcel();" in html
      and "if(id === 'lounge') return v215HtmlLounge();" in html and "if(id === 'course') return v215HtmlCourse();" in html)

# ======================================================================
print('\n[③ 🛵 현지 배달 앱 데이터 · 📦 현지 택배 데이터 · 🛋️ 라운지 · 🏮 전통시장]')
# ======================================================================
DLV = cut('  var V229_DELIVERY = {', '  var v229DelCc = ', html)
need_dlv = {
    'TH': ['com.grabtaxi.passenger', 'com.global.foodpanda.android'],
    'JP': ['com.ubercab.eats', 'com.wolt.android'],
    'VN': ['com.grabtaxi.passenger', 'com.deliverynow', 'xyz.be.customer'],
    'TW': ['com.global.foodpanda.android', 'com.ubercab.eats'],
    'KR': ['com.sampleapp', 'com.coupang.mobile.eats', 'com.fineapp.yogiyo'],
    'SG': ['com.grabtaxi.passenger', 'com.global.foodpanda.android'],
    'HK': ['com.global.foodpanda.android', 'com.sankuai.sailor.afooddelivery'],
    'US': ['com.ubercab.eats', 'com.dd.doordash', 'com.grubhub.android'],
    'EU': ['com.ubercab.eats', 'com.deliveroo.orderapp', 'com.wolt.android', 'com.glovo'],
    'PH': ['com.grabtaxi.passenger', 'com.global.foodpanda.android'],
    'ID': ['com.gojek.app', 'com.grabtaxi.passenger'],
    'MY': ['com.grabtaxi.passenger', 'com.global.foodpanda.android'],
    'CN': ['com.sankuai.meituan', 'com.taobao.taobao'],
    'AU': ['com.ubercab.eats', 'com.dd.doordash', 'com.hungrypanda.waimai'],
}
miss = []
for cc, pkgs in need_dlv.items():
    seg = cut("    %s:[" % cc, '],', DLV) if ('    %s:[' % cc) in DLV else ''
    if not seg:
        miss.append(cc)
        continue
    for pk in pkgs:
        if pk not in seg:
            miss.append(cc + ':' + pk)
check('V229_DELIVERY 14개국 · 나라별 배달 앱 패키지명 모두 포함 (태국~호주) · v329 제거 3종(LINE MAN·Demae-can·Deliveroo SG) 없음', not miss and 'com.linecorp.linemanth' not in DLV and 'com.demaecan.androidapp' not in DLV and 'com.deliveroo.orderapp' not in cut('    SG:[', '],', DLV), str(miss[:5]))
check('V229_DELIVERY_ORDER 14개국 · GPS 현재 국가 기본(없으면 TH)',
      "var V229_DELIVERY_ORDER = ['TH','JP','VN','TW','KR','SG','HK','US','EU','PH','ID','MY','CN','AU'];" in html
      and "return c || 'TH';" in func_src(html, 'v229DelCcNow') and 'V229_EU_CC' in html)
check('v215HtmlDelivery — 오늘의 숙소 주소 카드 · 나라 칩(data-v229-delcc) · 앱 카드마다 앱 열기(app)·Play 스토어(storeUrl)·주소 복사(copy)',
      "data-v229-delcc=\"" in func_src(html, 'v215HtmlDelivery')
      and "data-v215-act=\"app\" data-v215-pkg=" in html and 'v224StoreUrl(A.pkg)' in func_src(html, 'v215HtmlDelivery')
      and "data-v215-act=\"copy\" data-v215-val=\"' + v215Esc(addr)" in html and "v215T('dlvCopyAddr')" in html
      and "v215T('v227OpenApp')" in func_src(html, 'v215HtmlDelivery') and "v215T('v227PlayStore')" in func_src(html, 'v215HtmlDelivery'))

PRC = cut('  var V229_PARCEL_APPS = {', '  function v215HtmlParcel()', html)
need_prc = [('KR', 'com.cjkoreaexpress'), ('KR', 'kr.go.epost.app.findZip'), ('KR', 'com.hanjintransportation.oneclick'), ('KR', 'com.kakao.taxi'),
            ('TH', 'com.grabtaxi.passenger'), ('TH', 'hk.easyvan.app.client'),
            ('US', 'com.ups.mobile.android'), ('US', 'com.fedex.ida.android'), ('US', 'com.usps.app'),
            ('EU', 'com.dhl.exp.dhlmobile'), ('CN', 'com.sf.iapp')]
missp = [pk for cc, pk in need_prc if pk not in PRC]
check('V229_PARCEL_APPS — 여행자가 쓸 수 있는 한국·태국·미국·유럽·중국 앱 패키지명 포함', not missp, str(missp[:5]))
old_local = ['jp.co.kuronekoyamato.KuronekoyamatoOfficialApp', 'jp.co.sagawa.SagawaOfficialApp', 'jp.jppost.pfapp',
             'kerry.express.th.mobile.tracking', 'com.flashexpress.express', 'th.co.thailandpost.superapp',
             'com.viettel.ViettelPost', 'vn.giaohangtietkiem.ghtk_pro', 'com.lomrt.blackcat']
check('V229_PARCEL_APPS — 현지 번호·신분증이 필요한 로컬 전용 앱 9개 제거(v308)', not [p for p in old_local if p in PRC], str([p for p in old_local if p in PRC]))
V308MOD = open(os.path.join(ROOT, 'modules', 'v308-fix.js'), encoding='utf-8').read() if os.path.exists(os.path.join(ROOT, 'modules', 'v308-fix.js')) else ''
check('v308-fix.js — 일본 여행자용 Airporter · Bounce · LuggAgent · Yamato Hands-Free(영문 웹) + JP/TH/VN/TW 목록',
      all(k in V308MOD for k in ['Airporter', 'Bounce', 'LuggAgent', 'Yamato Hands-Free', 'airporter.co.jp', 'bounce.com', 'luggagent.com/japan', 'global-yamato.com/en/hands-free-travel'])
      and "PC.JP = ['airporter','bounce','luggagent','yamatohf'];" in V308MOD
      and "PC.TH = ['grabex','lalamove'];" in V308MOD and "PC.VN = ['grabex','lalamove'];" in V308MOD and "PC.TW = ['lalamove'];" in V308MOD)
check('V229_PARCEL — JP 는 여행자용 4개 웹 서비스, TH/VN 은 Grab·Lalamove, TW 는 Lalamove',
      "JP:['airporter','bounce','luggagent','yamatohf']" in html and "TH:['grabex','lalamove']" in html
      and "VN:['grabex','lalamove']" in html and "TW:['lalamove']" in html)
check('V229_PARCEL_ORDER 13개국 · GPS 현재 국가 기본 · 택배/빠른배송 앱 + track(배송조회/예약 웹)',
      "var V229_PARCEL_ORDER = ['KR','JP','TH','VN','TW','US','EU','SG','HK','MY','PH','ID','CN'];" in html
      and "return c || 'TH';" in func_src(html, 'v229ParCcNow') and PRC.count('track:') >= 12)
check('v215HtmlParcel — 나라 칩(data-v229-parcc) · 📱 앱 열기 · ▶️ Play 스토어 · 🔎 배송조회/예약 웹(prcTrackBtn)',
      "data-v229-parcc=\"" in func_src(html, 'v215HtmlParcel') and "prcTrackBtn" in func_src(html, 'v215HtmlParcel')
      and "v215T('v227PlayStore')" in func_src(html, 'v215HtmlParcel') and "v215T('v227OpenApp')" in func_src(html, 'v215HtmlParcel'))

LOU = cut('  var V229_LOUNGE_APPS = [', '  /* ---- 🗺️ AI 여행 코스 ---- */', html)
check('V229_LOUNGE_APPS — 더 라운지(com.appg.ebridge) · Priority Pass(com.prioritypass3) · 클룩(com.klook)',
      'com.appg.ebridge' in LOU and 'com.prioritypass3' in LOU and 'com.klook' in LOU)
check('v215HtmlLounge — 무료 라운지 카드 꿀팁 · 출발 2~3일 전 체크 · 반값 대안 · 앱 열기/Play 스토어 · 글로벌 브랜드 웹',
      all(k in func_src(html, 'v215HtmlLounge') for k in ['louCardsH', 'louCheckH', 'louAltH', 'louAppsH', 'louWebH', 'v227OpenApp', 'v227PlayStore'])
      and 'LoungeKey' in LOU and 'DragonPass' in LOU)
check('라운지 문구에 무료 카드(하나 트래블로그·우리 DA@·삼성/신한/현대/KB·스카이패스·30~50만 원·연 2~3회) · 더 라운지 앱 바코드 · 클룩/마이리얼트립/더 라운지 사전 이용권',
      all(k in html for k in ['하나 트래블로그', 'DA@카드의정석', '스카이패스', '30~50만 원', '연 2~3회', '더 라운지(The Lounge)',
                              '무료 바코드', '클룩(Klook)', '마이리얼트립', 'Priority Pass', 'LoungeKey', 'DragonPass']))
check('공항 혼잡도 창 아래(v219 air) 🛋️ 공항 라운지 제거 — 투어(klook·myrealtrip)만 남김',
      "  var V219_SVC_GROUPS = [" in html
      and re.search(r"id:'air', headKey:'v219AirSvcHead', groups:\[\s*/\*[^*]*\*/\s*\{ headKey:'v219TourHead', ids:\['klook', 'myrealtrip', 'tripcom', 'kkday', 'airalo'\] \} \]", html) is not None
      and "ids:['thelounge']" not in html)

INTS = cut('  var V218_INTERESTS = [', '  var V218_HOTEL_TYPES = [', html)
int_ids = re.findall(r"\{ id:'(\w+)'", INTS)
check('🏮 전통시장(market) · 🌃 나이트 마켓(nightmarket) — V218_INTERESTS 에 추가 (10종)',
      int_ids == ['arch', 'beauty', 'night', 'cafe', 'photo', 'auto', 'art', 'golf', 'market', 'nightmarket'], str(int_ids))
check('전통시장·나이트 마켓 — 7개 국어 라벨 + 검색 쿼리 힌트',
      "{ id:'market', ico:'🏮', n:['전통시장','Traditional markets','伝統市場','传统市场','ตลาดดั้งเดิม','Chợ truyền thống','Mercados tradicionales'], q:'traditional local markets" in INTS
      and "{ id:'nightmarket', ico:'🌃', n:['나이트 마켓','Night markets','ナイトマーケット','夜市','ตลาดกลางคืน','Chợ đêm','Mercados nocturnos'], q:'night markets" in INTS)

# ======================================================================
print('\n[④ 하단 🍽️ 주변 맛집 제거 — 🍽️ 레스토랑 부채꼴로 이동]')
# ======================================================================
BOTTOM = html[html.find('<div id="aiTripRow3"'):html.find('<!-- ==== v164', html.find('<div id="aiTripRow3"'))]
check('하단 #aiTripRow3 안에 #hubPlacesBtn 없음 — 🌤️ 허브 · 날씨 · 팁 · 수다방 · 🆘만',
      'id="hubPlacesBtn"' not in BOTTOM
      and re.findall(r'id="(v210HubBtn|hubWeatherBtn|hubPlacesBtn|hubTipBtn|hubChatBtn|aiSosBtn)"', BOTTOM) == ['v210HubBtn', 'hubWeatherBtn', 'hubTipBtn', 'aiSosBtn'])
check('#hubPlacesBtn 버튼 마크업 · 클릭 핸들러(v169PlacesSheet) · v205BottomRowPaint 목록에서 제거',
      '<button type="button" id="hubPlacesBtn"' not in html and "on('hubPlacesBtn', v169PlacesSheet)" not in html
      and "['hubPlacesBtn', '🍽️']" not in html)
check('🍽️ 레스토랑 부채꼴 restNearby → v169PlacesOpen(\'food\') 그대로 · V215_TOOL_ACTIONS 는 v215Run 경유',
      "if(a === 'restNearby')" in html and "v169PlacesOpen('food')" in func_src(html, 'v215Run')
      and "{ id:'restNearby', ico:'🍽️', k:'q_restNearby' }" in rest_fan
      and "if(id === 'delivery') return v215HtmlDelivery();" in html)

# ======================================================================
print('\n[⑤ 🗺️ AI 여행 코스 — 구조 · 프롬프트 · 칩 · 저장 · 택시 · 대중교통 · 지도]')
# ======================================================================
CO = cut('  /* ---- 🗺️ AI 여행 코스 ---- */', '  /* ==== /v229 ==== */', html)
check('일정 칩 5개(당일치기·1박2일·2박3일·3박4일·4박5일) · 스타일 칩 7개(힐링·마사지·맛집·야시장·쇼핑·카페·랜드마크·유적·나이트라이프·가족·아이·비 오는 날 실내)',
      all(k in CO for k in ['c229DurDay', 'c229Dur1n2d', 'c229Dur2n3d', 'c229Dur3n4d', 'c229Dur4n5d',
                            'c229StyHeal', 'c229StyFood', 'c229StyShop', 'c229StyLand', 'c229StyNight', 'c229StyFamily', 'c229StyRain'])
      and "data-v229-dur=" in func_src(html, 'v215HtmlCourse') and "data-v229-sty=" in func_src(html, 'v215HtmlCourse'))
HC = func_src(html, 'v215HtmlCourse')
check('v215HtmlCourse (v261) — 입력칸(#v229CourseIn) · 🎤 음성(v229CourseVoice) · 🗺️ 코스 짜기(v229CourseGo)만 · 안내 문단/결과/추가요청/지우기 없음 · 📚 저장한 코스 버튼',
      'id="v229CourseIn"' in HC and 'data-v215-act="v229CourseVoice"' in HC and 'data-v215-act="v229CourseGo"' in HC
      and 'c229Intro' not in HC and 'v229CourseResultHtml(cur)' not in HC and 'id="v229CourseMod"' not in HC
      and 'data-v215-act="v229CourseRevise"' not in HC and 'id="v229CourseClear"' not in HC and 'id="v261SavedBtn"' in HC)
check('저장 키 jb229_course_v1 · localStorage 저장/불러오기 · v229CourseLoad 는 v229CourseGet',
      "var V229_COURSE_KEY = 'jb229_course_v1';" in CO and 'localStorage.setItem(V229_COURSE_KEY' in CO
      and 'localStorage.getItem(V229_COURSE_KEY)' in CO)
prompt = func_src(html, 'v229CoursePrompt')
check('프롬프트 — 5슬롯(morning·lunch·afternoon·dinner·night) · 점심·저녁 2~3곳 옵션(options) · 식사 시각 12:00~13:30 / 18:00~19:30 · 도보·차 5~10분 · 동선 겹침 0 · 실존 장소만',
      all(k in prompt for k in ['"morning"', '"lunch"', '"afternoon"', '"dinner"', '"night"', 'options', '2 to 3', '12:00~13:30', '18:00~19:30',
                                'Google Maps', 'Never invent', 'neighborhood']))
check('프롬프트 — 저장된 항공편(v179Tickets)·일자별 숙소(v169MetaGet)·도시(v218PlaceName) 자동 포함 · 추가 요청(Revision request) 포함',
      'v179Tickets()' in func_src(html, 'v229CourseCtxLines') and 'v169MetaGet()' in func_src(html, 'v229CourseCtxLines')
      and 'v218PlaceName()' in func_src(html, 'v229CourseDest') and 'Revision request' in prompt and 'Previous itinerary JSON' in prompt)
check("생성 호출 — callAiProvider(prompt, null, { maxTokens: 4096, models: ['gemini-2.5-flash'] }) · v218GeminiGround(prompt, ownKey, 8192) (v261·v307 45초 가드) · 실패/무료체험 만료 안내",
      "callAiProvider(prompt, null, { maxTokens: 4096, models: ['gemini-2.5-flash'] })" in func_src(html, 'v229CourseGo')
      and 'v218GeminiGround(prompt, ownKey, 8192)' in func_src(html, 'v229CourseGo')
      and 'ai_trial_expired' in func_src(html, 'v229CourseGo') and "c229NoAi" in func_src(html, 'v229CourseGo'))
check('파서 — 슬롯 정렬(morning→lunch→afternoon→dinner→night) · options 2~3곳 · meal 은 name 없어도 options 로 유효',
      'function v229ParseCourse(ans){' in html and 'function v229SlotKey(s){' in html
      and 'stops.sort(function(x, y){ return V229_SLOTS.indexOf(x.slot) - V229_SLOTS.indexOf(y.slot); });' in CO
      and 'o.options || o.restaurants || o.choices || o.places' in CO)
check('결과 카드 — ✅ 확정(v229CourseConfirm) · 슬롯 라벨 · ⏰ 시간 · 🍽️ 대표 메뉴 · 💡 한줄 팁 · 🚕 택시(v229Taxi) · 🚇 대중교통(travelmode=transit) · 🗺️ 지도 · 🗺️ 오늘 전체 동선 보기(waypoints)',
      all(k in CO for k in ['v229CourseConfirm', 'c229Slot', 's.time', 'op.menu', 'op.tip', 'c229Taxi', 'c229Transit', 'c229DayMap',
                            "https://www.google.com/maps/dir/?api=1&origin=", 'waypoints=', 'travelmode=transit']))
check('🚕 택시 — 목적지 클립보드 자동 복사 + 토스트(📋 목적지가 복사됐어요) + v215ToolClose → taxiOpen(\'\') → v193TaxiApply({name, addr})',
      'function v229CourseTaxi(name, addr){' in html and 'copyToClipboard(copyVal)' in func_src(html, 'v229CourseTaxi')
      and "v215Toast(v215T('c229TaxiCopied'))" in func_src(html, 'v229CourseTaxi')
      and "v215ToolClose();" in func_src(html, 'v229CourseTaxi') and "taxiOpen('');" in func_src(html, 'v229CourseTaxi')
      and 'ap({ name:nm, addr:ad })' in func_src(html, 'v229CourseTaxi') and 'v193TaxiApply({ name:nm, addr:ad })' not in func_src(html, 'v229CourseTaxi'))
check('v229CourseCompose — 칩 선택으로 7개 국어 완성 멘트 · 머리말에 여행지(도시) · 직접 입력도 가능(input 이벤트 v229CourseText)',
      'function v229CourseCompose(){' in html and "v215T('c229Phrase'" in func_src(html, 'v229CourseCompose')
      and "t.id === 'v229CourseIn'" in html and "v229CourseText = String(t.value" in html)
i18n_txt = cut('  var V215_I18N = {', '\n  };', html)
new_keys = ['q_delivery', 'q_parcel', 'q_lounge', 'q_course', 'tDelivery', 'tParcel', 'tLounge', 'tCourse', 'c229Eu', 'c229PickCountry',
            'dlvIntro', 'dlvAddrH', 'dlvAddrNone', 'dlvCopyAddr', 'prcIntro', 'prcTrackBtn', 'prcNote',
            'louIntro', 'louCardsH', 'louCards', 'louCheckH', 'louCheck1', 'louCheck2', 'louAltH', 'louAlt1', 'louAlt2', 'louAppsH', 'louWebH',
            'c229Intro', 'c229DurH', 'c229StyleH', 'c229DurDay', 'c229Dur1n2d', 'c229Dur2n3d', 'c229Dur3n4d', 'c229Dur4n5d',
            'c229StyHeal', 'c229StyFood', 'c229StyShop', 'c229StyLand', 'c229StyNight', 'c229StyFamily', 'c229StyRain',
            'c229Phrase', 'c229PhraseNoStyle', 'c229PhraseStyleOnly', 'c229InputH', 'c229StylePh', 'c229Voice', 'c229Go', 'c229Wait',
            'c229Fail', 'c229NoAi', 'c229NeedText', 'c229NeedMod', 'c229NeedFirst', 'c229CtxH', 'c229CtxOut', 'c229CtxRet', 'c229CtxNone',
            'c229Confirm', 'c229Confirmed', 'c229ReviseH', 'c229RevisePh', 'c229Revise', 'c229Clear', 'c229Cleared', 'c229Day', 'c229DayMap',
            'c229Map', 'c229Taxi', 'c229Transit', 'c229TaxiCopied', 'c229SlotMorning', 'c229SlotLunch', 'c229SlotAfternoon',
            'c229SlotDinner', 'c229SlotNight', 'c229RawNote', 'c229VoiceFail']
starts = [(m.start(), m.group(1)) for m in re.finditer(r"^\s{4}(\w+):\{", i18n_txt, re.M)]
keys = [k for _, k in starts]
missing_keys = [k for k in new_keys if k not in keys]
check('V215_I18N 새 v229 키 %d개 모두 존재' % len(new_keys), not missing_keys, str(missing_keys[:6]))
bad7, nohang = [], []
for idx, (pos, k) in enumerate(starts):
    if k not in new_keys:
        continue
    end = starts[idx + 1][0] if idx + 1 < len(starts) else len(i18n_txt)
    body = i18n_txt[pos:end]
    for lg in ['ko'] + NONKO:
        mm = re.search(r"(?:^|[,{\s])%s:\s*'((?:[^'\\]|\\.)*)'" % lg, body, re.S)
        if not mm or not mm.group(1).strip():
            bad7.append((k, lg))
        elif lg != 'ko' and HANGUL.search(mm.group(1)):
            nohang.append((k, lg))
check('v229 새 키 7개 국어 값 · 비한국어 한글 0건', not bad7 and not nohang, str((bad7[:3], nohang[:3])))
check('완성 멘트 7개 국어 — {dur}·{styles} 자리표시자 · 예시(방콕 3박 4일) 7개 국어',
      all("c229Phrase:{ko:'{dur}, {styles}" in i18n_txt for _ in [0])
      and all(('{dur}' in i18n_txt.split('c229Phrase:')[1].split('\n')[0]) for _ in [0])
      and i18n_txt.count('{dur}') >= 6 and i18n_txt.count('{styles}') >= 12)

# ======================================================================
print('\n[⑥ quickjs — 배달·택배·라운지·코스 칩/생성/확정/택시]')
# ======================================================================
_s = html.find('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴 · 🌤️ 날씨/🆘 SOS 퀵 메뉴 · 비상 연락처 · 라이브 HUD')
_e = html.find('/* ==== /v215 ==== */', _s)
V215_JS = html[_s:_e]
check('v215+v229 JS 블록 추출', len(V215_JS) > 120000 and 'function v215HtmlDelivery' in V215_JS and 'function v229ParseCourse' in V215_JS, str(len(V215_JS)))

PRE_JS = r'''
var __mkClass = function(){ var set={}; return { add:function(c){ set[c]=1; }, remove:function(c){ delete set[c]; }, contains:function(c){ return !!set[c]; }, toggle:function(c, f){ if(f){ set[c]=1 } else { delete set[c]; } } }; };
function __mkEl(id){
  var e = { id:id, style:{ setProperty:function(k,v){ this[k]=v; } }, _l:{}, _attrs:{}, classList:__mkClass(), hidden:false, innerHTML:'', textContent:'', value:'', placeholder:'', title:'', scrollTop:0, offsetWidth:10,
    addEventListener:function(t,f){ (this._l[t] = this._l[t] || []).push(f); },
    setAttribute:function(k,v){ this._attrs[k]=String(v); }, getAttribute:function(k){ return this._attrs[k] != null ? this._attrs[k] : null; },
    querySelector:function(sel){ return null; }, querySelectorAll:function(sel){ return []; },
    getBoundingClientRect:function(){ return { left:10, top:10, width:96, height:96, right:106, bottom:106 }; },
    scrollIntoView:function(){}, focus:function(){} };
  return e;
}
var __els = {};
function __el(id){ if(!__els[id]) __els[id]=__mkEl(id); return __els[id]; }
var __store = {};
var localStorage = { getItem:function(k){ return __store[k]==null ? null : __store[k]; }, setItem:function(k,v){ __store[k]=String(v); }, removeItem:function(k){ delete __store[k]; } };
var __timers = [], __seq = 0;
function setTimeout(fn, ms){ var id=++__seq; __timers.push({id:id, fn:fn, ms:ms, dead:false}); return id; }
function clearTimeout(id){ for(var i=0;i<__timers.length;i++) if(__timers[i].id===id) __timers[i].dead=true; }
function setInterval(fn, ms){ return ++__seq; }
function clearInterval(id){}
var document = { getElementById:function(id){ return __el(id); }, body:{ classList:__mkClass() }, documentElement:{ clientWidth:400, clientHeight:800 }, activeElement:null,
  addEventListener:function(){}, querySelectorAll:function(){ return []; }, createElement:function(){ return __mkEl('x'); } };
var __opened = [], __toasts = [], __copied = [], __taxiOpened = 0, __taxiApplied = null;
var window = { innerWidth:400, innerHeight:800, addEventListener:function(){}, open:function(u){ __opened.push(u); return true; } };
var navigator = { vibrate:function(){}, clipboard:{ writeText:function(t){ __copied.push(t); return {then:function(){}}; } },
  geolocation:{ getCurrentPosition:function(ok){ ok({coords:{latitude:35.8333, longitude:128.6199}}); } } };
var location = { href:'' };
function toast(m){ __toasts.push(m); }
var uiLang = 'ko';
function v160UiLang(){ return uiLang; }
function v160T(k, d){ return d == null ? k : d; }
var sosCc = 'TH', wxCc = 'TH', wxLast = null;
var AND = {};
var SOS_CALL_CENTER = '+82-2-3210-0404';
var SOS_COUNTRIES = [{ code:'TH', flag:'🇹🇭', name:'태국', cards:[{ flag:'🇹🇭', title:'주태국 대한민국 대사관', tel:'+66-2-481-6000', urg:'+66-81-914-5803', local:[{lab:'경찰',tel:'191'},{lab:'구급',tel:'1669'}] }] },
  { code:'JP', flag:'🇯🇵', name:'일본', cards:[{ flag:'🇯🇵', title:'주일본 대한민국 대사관', tel:'+81-3-3455-2601', urg:'+81-70-2153-5454', local:[{lab:'경찰',tel:'110'},{lab:'구급·화재',tel:'119'}] }] }];
function sosFind(cc){ cc=String(cc||'').toUpperCase(); for(var i=0;i<SOS_COUNTRIES.length;i++) if(SOS_COUNTRIES[i].code===cc) return SOS_COUNTRIES[i]; return null; }
function sosCcName(code, ko){ return ko; }
function sosEmbKey(){ return 'sosTitle'; }
function sosLabKey(l){ return ''; }
function sosVt(k, d){ return d == null ? k : d; }
function sosHere(){ return 'TH'; }
function sosCardLang(){ return 'th'; }
function sosCall(n){ return true; }
function sosCopyLoc(){ return true; }
function v163WxOpen(cc){ return true; }
function v163WxDowName(d){ return ['일','월','화','수','목','금','토'][d]; }
function v163T(k, d){ return d; }
function v169PlacesOpen(k){ __toasts.push('places:' + k); return true; }
function v169PlacesSheet(k){ __toasts.push('placesSheet:' + k); return true; }
function v163Chat(l){ return true; }
function jbTripOpen(){ return true; }
function taxiOpen(cc){ __taxiOpened++; return true; }
function v193TaxiApply(h){ __taxiApplied = h; return true; }
function ltOpen(){ return true; }
function v163Open(u){ __opened.push(u); return true; }
function v169Geo(cb){ cb({lat:35.8, lon:128.6}); return true; }
function openBigShow(){}
function speakText(){}
function stopSpeak(){}
var __aiQueue = [];
function callAiProvider(p, img, o){ if(__aiQueue.length) return Promise.resolve(__aiQueue.shift()); return Promise.resolve('AI answer'); }
function aiHasKey(){ return true; }
function plainForDisplay(t){ return t; }
function langDisplayName(){ return 'English'; }
function copyToClipboard(v){ __copied.push(String(v)); return true; }
function v179Tickets(){ return { outbound:{ date:'2027-03-05', flight:'LJ001', from:'PUS', to:'BKK' }, ret:{ date:'2027-03-08', flight:'LJ002', from:'BKK', to:'PUS' } }; }
function v169MetaGet(){ return { hotels:[ { day:1, date:'2027-03-05', name:'시암 호텔', addr:'123 Sukhumvit Rd' }, { day:2, date:'2027-03-06', name:'시암 호텔', addr:'123 Sukhumvit Rd' } ] }; }
function v169TodayHotel(){ return { hotel:{ name:'시암 호텔', addr:'123 Sukhumvit Rd' } }; }
function v168LodgingGet(){ return null; }
function v218PlaceName(){ return '방콕'; }
function taxiHere(){ return 'JP'; }
var HUB_PLUGS = { TH:{v:220,hz:50,types:'A/B/C/O',verdict:'ok'}, JP:{v:110,hz:50,types:'A/B',verdict:'need'}, KR:{v:220,hz:60,types:'C/F',verdict:'ok'} };
var JB136 = { fxConvert:function(v, from, to, rates, man){ return null; }, fxMoney:function(n){ return String(n); }, FX_FALLBACK:{} };
window.jbFx = { home:function(){ return 'KRW'; }, local:function(){ return 'THB'; }, rates:function(){ return {}; }, manual:function(){ return null; } };
'''
S1 = PRE_JS + V215_JS + "\n" + open(os.path.join(ROOT, 'modules', 'v308-fix.js'), encoding='utf-8').read() + r'''
var __out = {};
window.jb215.toolOpen('delivery');
var h = __els['v215ToolScroll'].innerHTML;
__out.dlvTitle = __els['v215ToolTitle'].textContent;
__out.dlvJp = h.indexOf('Uber Eats') >= 0 && h.indexOf('Wolt') >= 0 && h.indexOf('Demae-can') < 0 && h.indexOf('123 Sukhumvit Rd') >= 0
  && h.indexOf('com.ubercab.eats') >= 0 && h.indexOf('data-v215-act="app"') >= 0 && h.indexOf('com.wolt.android') >= 0;
__out.dlvStore = h.indexOf('https://play.google.com/store/apps/details?id=com.ubercab.eats') >= 0;
__out.dlvCopyBtns = h.split('data-v215-act="copy"').length - 1;
__out.dlvCopyVal = h.indexOf('data-v215-val="123 Sukhumvit Rd"') >= 0;
__out.dlvChips = h.split('data-v229-delcc="').length - 1;
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v229-delcc' ? 'TH' : null; } } });
var h2 = __els['v215ToolScroll'].innerHTML;
__out.dlvTh = h2.indexOf('GrabFood') >= 0 && h2.indexOf('com.linecorp.linemanth') < 0 && h2.indexOf('foodpanda') >= 0 && h2.indexOf('com.grabtaxi.passenger') >= 0;
window.jb215.toolOpen('parcel');
var p1 = __els['v215ToolScroll'].innerHTML;
__out.parJp = p1.indexOf('Airporter') >= 0 && p1.indexOf('Bounce') >= 0 && p1.indexOf('LuggAgent') >= 0 && p1.indexOf('Yamato Hands-Free') >= 0
  && p1.indexOf('https://airporter.co.jp/') >= 0 && p1.indexOf('data-v215-act="url"') >= 0 && p1.indexOf('Yamato Transport') < 0 && p1.indexOf('Sagawa') < 0 && p1.indexOf('Japan Post') < 0;
__out.parPkg = p1.indexOf('data-v215-act="app"') < 0 && p1.indexOf('play.google.com/store') < 0;
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v229-parcc' ? 'KR' : null; } } });
var p2 = __els['v215ToolScroll'].innerHTML;
__out.parKr = p2.indexOf('CJ대한통운') >= 0 && p2.indexOf('com.cjkoreaexpress') >= 0 && p2.indexOf('kr.go.epost.app.findZip') >= 0 && p2.indexOf('com.hanjintransportation.oneclick') >= 0 && p2.indexOf('com.kakao.taxi') >= 0 && p2.indexOf('cjlogistics.com/ko/tool/parcel/tracking') >= 0;
window.jb215.toolOpen('lounge');
var l1 = __els['v215ToolScroll'].innerHTML;
__out.lounge = l1.indexOf('하나 트래블로그') >= 0 && l1.indexOf('더 라운지') >= 0 && l1.indexOf('com.appg.ebridge') >= 0 && l1.indexOf('com.prioritypass3') >= 0
  && l1.indexOf('com.klook') >= 0 && l1.indexOf('LoungeKey') >= 0 && l1.indexOf('DragonPass') >= 0 && l1.indexOf('2~3일 전') >= 0;
window.jb215.toolOpen('course');
var c0 = __els['v215ToolScroll'].innerHTML;
__out.course0 = c0.indexOf('id="v229CourseIn"') >= 0 && c0.indexOf('data-v229-dur="3n4d"') >= 0 && c0.indexOf('data-v229-sty="heal"') >= 0
  && c0.indexOf('v229CourseVoice') >= 0 && c0.indexOf('LJ001') >= 0 && c0.indexOf('시암 호텔') >= 0 && c0.indexOf('123 Sukhumvit Rd') >= 0;
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v229-dur' ? '3n4d' : null; } } });
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v229-sty' ? 'heal' : null; } } });
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v229-sty' ? 'food' : null; } } });
var c1 = __els['v215ToolScroll'].innerHTML;
__out.composed = window.jb215.v229.courseText();
__out.composedInHtml = c1.indexOf('방콕 3박 4일, 힐링·마사지, 맛집·야시장 위주로') >= 0;
__out.durOn = c1.indexOf('class="v215chip on" data-v229-dur="3n4d"') >= 0;
__out.styOn = c1.indexOf('class="v215chip on" data-v229-sty="heal"') >= 0 && c1.indexOf('class="v215chip on" data-v229-sty="food"') >= 0;
var COURSE = JSON.stringify({ title:'방콕 힐링 여행', days:[
  { day:1, title:'올드시티', area:'라차나다', stops:[
    { slot:'morning', time:'09:30~11:30', name:'왓 아룬', desc:'아침 사원', tip:'이른 시간' },
    { slot:'lunch', time:'12:00~13:30', options:[ { name:'탐나하우스', menu:'똠얌꿍', tip:'강가 분위기', addr:'1 Maharat Rd' }, { name:'Jay Fai', menu:'게살 오믈렛', tip:'미슐랭', addr:'328 Maha Chai Rd' } ] },
    { slot:'afternoon', time:'14:00~17:00', name:'왓 포', desc:'대불', tip:'편한 신발' },
    { slot:'dinner', time:'18:00~19:30', options:[ { name:'쭐라롱껀 대학교 야시장', menu:'태국 음식', tip:'저렴', addr:'Chula Soi 9' }, { name:'Somtum Der', menu:'솜땀', tip:'현지인 인기', addr:'5 Sala Daeng' } ] },
    { slot:'night', time:'20:00~22:00', name:'아시아티크', desc:'야시장', tip:'보트 이용' } ] } ] });
__aiQueue.push('```json\n' + COURSE + '\n```');
window.jb215.toolOpen('course');
__el('v229CourseIn').value = window.jb215.v229.courseText();
__out.goRet = window.jb215.v229.courseGo(false);
JSON.stringify(__out);
'''
ctx = quickjs.Context()
try:
    o = json.loads(ctx.eval(S1))
except Exception as e:
    check('quickjs v215+v229 1단계 실행', False, str(e)[:300])
    o = {}
flush(ctx)
S2 = r'''
var __out = {};
__out.busyAfter = window.jb215.v229.courseBusy();
/* v261: 결과 화면 없이 바로 책자(#v256BookOverlay) — 1일차 책자 페이지 */
__out.bookOpen = __els['v256BookOverlay'].hidden === false;
var bp = __els['v256BookPage'].innerHTML || '';
__out.bookDay1 = bp.indexOf('올드시티') >= 0 && bp.indexOf('왓 아룬') >= 0 && bp.indexOf('탐나하우스') >= 0 && bp.indexOf('왓 포') >= 0
  && bp.indexOf('쭐라롱껀 대학교 야시장') >= 0 && bp.indexOf('아시아티크') >= 0 && bp.indexOf('12:00~13:30') >= 0
  && bp.indexOf('🍜 점심 맛집') >= 0 && bp.indexOf('🍽️ 저녁 맛집') >= 0 && bp.indexOf('🌅 오전') >= 0
  && bp.indexOf('☀️ 오후') >= 0 && bp.indexOf('🌙 밤') >= 0 && bp.indexOf('⏰ 12:00~13:30') >= 0;
var toolH = __els['v215ToolScroll'].innerHTML || '';
__out.toolInputOnly = toolH.indexOf('id="v229CourseIn"') >= 0 && toolH.indexOf('v229CourseConfirm') < 0 && toolH.indexOf('v229CourseRevise') < 0;
/* v229 결과 빌더는 그대로 (v256 책자 기능이 얹혀 있음) */
var c2 = v229CourseResultHtml(v229CourseGet());
__out.courseResult = c2.indexOf('방콕 힐링 여행') >= 0 && c2.indexOf('왓 아룬') >= 0 && c2.indexOf('탐나하우스') >= 0 && c2.indexOf('Jay Fai') >= 0
  && c2.indexOf('12:00~13:30') >= 0 && c2.indexOf('🍜 점심 맛집') >= 0 && c2.indexOf('🍽️ 저녁 맛집') >= 0 && c2.indexOf('똠얌꿍') >= 0
  && c2.indexOf('🌅 오전') >= 0 && c2.indexOf('☀️ 오후') >= 0 && c2.indexOf('🌙 밤') >= 0 && c2.indexOf('⏰ 12:00~13:30') >= 0;
__out.dayMap = c2.indexOf('https://www.google.com/maps/dir/?api=1&amp;origin=') >= 0 && c2.indexOf('waypoints=') >= 0
  && c2.indexOf('destination=') >= 0;
__out.beforeConfirm = c2.indexOf('v229CourseConfirm') >= 0 && c2.indexOf('확정된 코스') < 0;
__out.mealOptBtns = (c2.split('data-v215-act="v229Taxi"').length - 1);
__out.savedLS = (__store['jb229_course_v1'] || '').length;
__out.courseId = window.jb215.v229.courseData().title;
__out.confirmRet = window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-act' ? 'v229CourseConfirm' : null; } } });
var c3 = v229CourseResultHtml(v229CourseGet());
__out.afterConfirm = c3.indexOf('data-v215-act="v229Taxi"') >= 0 && c3.indexOf('travelmode=transit') >= 0 && c3.indexOf('확정된 코스') >= 0;
__out.taxiCount = c3.split('data-v215-act="v229Taxi"').length - 1;
__out.transitCount = c3.split('travelmode=transit').length - 1;
window.jb215.onToolClick({ target:{ getAttribute:function(k){ if(k === 'data-v215-act') return 'v229Taxi'; if(k === 'data-v229-name') return '왓 아룬'; if(k === 'data-v229-addr') return '158 Wang Doem Rd'; return null; } } });
__out.taxiOpened = __taxiOpened;
__out.taxiApplied = __taxiApplied;
__out.copied = __copied.slice();
__out.toastCopied = __toasts.indexOf('📋 목적지가 복사됐어요') >= 0;
__out.toolClosed = __els['v215Tool'].hidden;
__out.lsObj = JSON.parse(__store['jb229_course_v1'] || '{}');
JSON.stringify(__out);
'''
try:
    o2 = json.loads(ctx.eval(S2))
except Exception as e:
    check('quickjs v229 코스 2단계 실행', False, str(e)[:300])
    o2 = {}
o.update(o2)

check('quickjs: 🛵 배달 앱 — GPS(JP) 기본 → Uber Eats·Wolt(v329 Demae-can 제거) · 패키지명·Play 스토어 URL · 앱 열기 · 주소 복사 버튼 2개', o.get('dlvJp') is True and o.get('dlvStore') is True and o.get('dlvCopyBtns') == 2 and o.get('dlvCopyVal') is True and o.get('dlvTitle') == '🛵 현지 배달 앱', '%s/%s' % (o.get('dlvCopyBtns'), o.get('dlvTitle')))
check('quickjs: 🛵 나라 칩 14개 · TH 선택 → GrabFood·foodpanda(v329 LINE MAN 제거)', o.get('dlvChips') == 14 and o.get('dlvTh') is True, str(o.get('dlvChips')))
check('quickjs: 📦 택배 앱 — GPS(JP) 기본 → 여행자용 Airporter·Bounce·LuggAgent·Yamato Hands-Free 웹(앱/Play 버튼 없음) · KR 선택 → CJ대한통운·우체국·한진·카카오T 퀵', o.get('parJp') is True and o.get('parPkg') is True and o.get('parKr') is True)
check('quickjs: 🛋️ 공항 라운지 — 무료 카드 꿀팁 · 출발 2~3일 전 체크 · 앱 3종(더 라운지·Priority Pass·클룩) · LoungeKey/DragonPass', o.get('lounge') is True)
check('quickjs: 🗺️ 코스 뷰 — 입력칸·일정/스타일 칩·음성 입력 · 저장된 항공편(LJ001)·숙소(시암 호텔) 자동 표시', o.get('course0') is True)
check('quickjs: 칩 선택(3박4일·힐링·마사지·맛집·야시장) → 완성 멘트 "BKK 3박 4일, 힐링·마사지, 맛집·야시장 위주로 …" 자동 입력 · 선택 칩 on', o.get('composedInHtml') is True and o.get('durOn') is True and o.get('styOn') is True and (o.get('composed') or '').startswith('방콕 3박 4일, 힐링·마사지, 맛집·야시장 위주로'), str(o.get('composed'))[:60])
check('quickjs(v261): 코스 짜기 → 결과 화면 없이 바로 📖 책자 열림 — 1일차 5슬롯(오전·점심 맛집·오후·저녁 맛집·밤) · 시각 12:00~13:30 · 입력 화면은 입력칸만',
      o.get('bookOpen') is True and o.get('bookDay1') is True and o.get('toolInputOnly') is True, str((o.get('bookOpen'), o.get('bookDay1'), o.get('toolInputOnly'))))
check('quickjs: v229 결과 빌더 — 1일차 카드 · 5슬롯 · 점심·저녁 맛집 옵션(대표 메뉴·팁) · 제목', o.get('courseResult') is True and o.get('courseId') == '방콕 힐링 여행', str(o.get('courseId')))
check('quickjs: 하루 전체 동선 — 다중 경유지 URL(origin·destination·waypoints) · 확정 전에는 이동 바 5 + 점심·저녁 옵션 4 + 숙소 복귀 1 = 🚕 택시 10개', o.get('dayMap') is True and o.get('beforeConfirm') is True and o.get('mealOptBtns') == 10, '%s %s' % (o.get('dayMap'), o.get('mealOptBtns')))
check('quickjs: localStorage jb229_course_v1 저장', (o.get('savedLS') or 0) > 100 and (o.get('lsObj') or {}).get('title') == '방콕 힐링 여행', str(o.get('savedLS')))
check('quickjs: ✅ 확정 → 확정 배지 · 장소마다 🚕 택시 · 🚇 대중교통(travelmode=transit) · 🗺️ 지도 (v231 이동 바·복귀 포함 택시 13개, 대중교통 13개)',
      o.get('afterConfirm') is True and o.get('taxiCount') == 13 and o.get('transitCount') == 13, '%s/%s' % (o.get('taxiCount'), o.get('transitCount')))
check('quickjs: 🚕 택시 — 목적지 자동 복사 · "📋 목적지가 복사됐어요" 토스트 · v215ToolClose → taxiOpen() → v193TaxiApply({왓 아룬, 158 Wang Doem Rd})',
      o.get('taxiOpened') == 1 and isinstance(o.get('taxiApplied'), dict) and o.get('taxiApplied', {}).get('name') == '왓 아룬'
      and o.get('taxiApplied', {}).get('addr') == '158 Wang Doem Rd' and o.get('toastCopied') is True
      and o.get('toolClosed') is True and any('왓 아룬' in c for c in (o.get('copied') or [])), str(o.get('taxiApplied')))
check('quickjs: 확정 저장 — localStorage 의 confirmed=true', (o.get('lsObj') or {}).get('confirmed') is True)

# ---- 따로: 수정 요청(다시 짜기) · 파서 · 7개 국어 멘트 · 무료 체험 만료 ----
S3 = r'''
var __out = {};
/* 추가 요청: 비 와서 실내 위주로 → 이전 코스 JSON + Revision request 가 프롬프트에 포함 */
var prev = window.jb215.v229.courseData();
__out.oldDays = prev.days.length;
var MOD = JSON.stringify({ title:'방콕 비 오는 날', days:[ { day:1, title:'실내 위주', area:'시암', stops:[
  { slot:'morning', name:'시암 파라곤', desc:'실내', tip:'에어컨' },
  { slot:'lunch', time:'12:00~13:30', options:[ { name:'Baan Ice', menu:'남부 타이', tip:'실내', addr:'Siam Paragon' }, { name:'Nara', menu:'타이', tip:'쇼핑몰', addr:'Siam Paragon' } ] },
  { slot:'afternoon', name:'아트 인 파라다이스', desc:'실내 미술관', tip:'주차' },
  { slot:'dinner', time:'18:00~19:30', options:[ { name:'Somtum Der', menu:'솜땀', tip:'실내', addr:'Sala Daeng' }, { name:'Supanniga', menu:'태국', tip:'강변', addr:'Thonglor' } ] },
  { slot:'night', name:'아이콘시암', desc:'야간', tip:'실내' } ] } ] });
__el('v229CourseMod').value = '비 와서 실내 위주로 수정해 줘';
__el('v229CourseIn').value = window.jb215.v229.courseText();
__aiQueue.push(MOD);
__out.rev = window.jb215.v229.courseGo(true);
JSON.stringify(__out);
'''
o3 = json.loads(ctx.eval(S3))
flush(ctx)
S3b = r'''
var __out = {};
var c4 = v229CourseResultHtml(v229CourseGet());
__out.revised = c4.indexOf('방콕 비 오는 날') >= 0 && c4.indexOf('시암 파라곤') >= 0 && c4.indexOf('Baan Ice') >= 0;
var bp4 = __els['v256BookPage'].innerHTML || '';
__out.revisedBook = bp4.indexOf('시암 파라곤') >= 0 && bp4.indexOf('Baan Ice') >= 0;
__out.confirmReset = c4.indexOf('v229CourseConfirm') >= 0 && c4.indexOf('확정된 코스') < 0;
/* 파서 단위 */
var P = window.jb215.v229;
var arr = P.courseParse('[{"day":1,"stops":[{"slot":"dinner","name":"D"},{"slot":"morning","name":"M"},{"slot":"lunch","options":[{"name":"L1"},{"name":"L2"},{"name":"L3"}]}]}]');
var arrD = (arr && arr.days) ? arr.days[0] : null;
__out.parsedRaw = arr;
__out.parsedOrder = arrD ? arrD.stops.map(function(s){ return s.slot; }).join(',') : '';
__out.parsedOpts = arrD ? arrD.stops.filter(function(s){ return s.slot === 'lunch'; })[0].options.length : -1;
__out.parsedBad = P.courseParse('not json at all');
__out.parsedDay = arrD ? arrD.day : -1;
/* 지도/대중교통 URL */
__out.mapUrl = P.courseMapUrl('왓 아룬', '방콕');
__out.transitUrl = P.courseTransitUrl('왓 아룬', '왓 포', '방콕');
__out.dayUrl = P.courseDayMapUrl({ stops:[ {name:'A'}, {name:'B'}, {name:'C'} ] }, '방콕');
/* 7개 국어 완성 멘트 */
var langs = ['ko','en','ja','zh','th','vi','es']; var out7 = {};
uiLang = 'ko';
P.courseCompose();
for(var i=0;i<langs.length;i++){ uiLang = langs[i]; out7[langs[i]] = P.courseCompose(); }
uiLang = 'ko';
__out.lang7 = out7;
JSON.stringify(__out);
'''
o4 = json.loads(ctx.eval(S3b))
o.update(o4)
check('quickjs: 🔁 추가 요청 다시 짜기 → 이전 코스 + 요청 반영한 새 코스로 교체 · 확정 해제 · 책자에도 새 코스', o3.get('rev') is True and o.get('revised') is True and o.get('confirmReset') is True and o.get('revisedBook') is True)
check('quickjs: 파서 — 슬롯 순서 정렬(morning→lunch→dinner) · lunch 옵션 3곳 · JSON 아님 null', o.get('parsedOrder') == 'morning,lunch,dinner' and o.get('parsedOpts') == 3 and o.get('parsedBad') is None, str(o.get('parsedOrder')) + ' raw=' + str(o.get('parsedRaw'))[:80])
check('quickjs: 지도 URL — search?api=1&query= · 대중교통 URL — dir + origin + destination + travelmode=transit · 하루 동선 — v231 저장 숙소가 origin·destination, 장소 A·B·C 가 waypoints',
      str(o.get('mapUrl') or '').startswith('https://www.google.com/maps/search/?api=1&query=')
      and 'origin=' in (o.get('transitUrl') or '') and 'travelmode=transit' in (o.get('transitUrl') or '')
      and ('waypoints=' in (o.get('dayUrl') or '')) and ('A%20%EB%B0%A9%EC%BD%95%7CB' in (o.get('dayUrl') or ''))
      and (o.get('dayUrl') or '').count('123%20Sukhumvit%20Rd') >= 2, str(o.get('dayUrl'))[:120])
L7 = o.get('lang7') or {}
check('quickjs: 7개 국어 완성 멘트 — 각 언어 일정+스타일 문장 (ko 3박 4일 / en 3 nights 4 days / ja 3泊4日 / zh 3晚4天 / th 3 คืน 4 วัน / vi 3 đêm 4 ngày / es 3 noches 4 días)',
      all(any(k in (L7.get(lg) or '') for k in ks) for lg, ks in [
          ('ko', ['3박 4일', '힐링·마사지', '맛집·야시장']), ('en', ['Bangkok 3 nights 4 days', 'Healing·massage', 'Food·night markets']),
          ('ja', ['3泊4日', '癒し・マッサージ', 'グルメ・ナイトマーケット']), ('zh', ['3晚4天', '放松·按摩', '美食·夜市']),
          ('th', ['3 คืน 4 วัน']), ('vi', ['3 đêm 4 ngày']), ('es', ['3 noches 4 días'])])
      and all(not (lg != 'ko' and HANGUL.search(L7.get(lg) or '')) for lg in L7), str((L7.get('en') or '')[:70]))

# ---- 7개 국어 멘트 · 무료 체험 만료 · 빈 입력 ----
S4 = r'''
var __out = {};
window.jb215.toolOpen('course');
window.jb215.v229.courseClear();
var c0 = __els['v215ToolScroll'].innerHTML;
__out.cleared = c0.indexOf('v229CourseConfirm') < 0 && c0.indexOf('id="v229CourseIn"') >= 0 && c0.indexOf('v229CourseRevise') < 0;
/* 빈 입력으로 코스 짜기 → 토스트 c229NeedText */
try{ __el('v229CourseIn').value = ''; }catch(e0){}
__toasts.length = 0;
window.jb215.v229.courseGo(false);
__out.needToast = __toasts.length > 0;
JSON.stringify(__out);
'''
o5 = json.loads(ctx.eval(S4))
check('quickjs: 저장 코스 지우기 → 확정/결과 사라지고 입력칸만 · 빈 입력 코스 짜기 → 안내 토스트', o5.get('cleared') is True and o5.get('needToast') is True)

print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('ALL PASS')
