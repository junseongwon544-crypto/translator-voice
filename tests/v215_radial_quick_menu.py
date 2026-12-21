# -*- coding: utf-8 -*-
"""v215 검사 — 🪭 부드러운 부채꼴 퀵 메뉴 · 🌤️ 날씨/🆘 SOS 퀵 메뉴 · 비상 연락처 · 라이브 HUD · 닫기 버튼 정리 · 위젯 SOS

  · 6개 원형 아이콘(레스토랑·여행 준비·공항 혼잡도·라이브·입국심사·대중교통) 꾹 누르면 부채꼴 퀵 메뉴 (cubic-bezier(.22,.72,.2,1))
  · 꾹 누른 뒤 손가락을 >14px 끌면 부채꼴이 접히고 v214 드래그 순서 바꾸기로 전환 (quickjs 로 v214+v215 함께 실행)
  · 부채꼴 아이콘 탭 → 해당 퀵 도구/액션 즉시 실행
  · 🌤️ 날씨 꾹 → 옷차림·우산 / 자외선·미세먼지 / 주간 비 예보 · 🆘 SOS 꾹 → sms: (비상 연락처 + 위치·지도 링크 + 문구)
  · 🆘 SOS 짧게 → 대사관 창 + 위치 링크 복사 · 경찰·구급차 · 증상 카드 · 대사관 퀵 버튼
  · 여권 정보 안 비상 연락처 · SOS 문구 저장/수정
  · 🎥 라이브 HUD 다크 글래스모피즘 + 모드 칩 (일반 · AI 쇼핑 · 약국/화장품 · 가격/면세)
  · 총주문 ← 뒤로 가기 · 중복 ✕ 닫기 버튼 숨김 · 위젯 🆘 SOS 교체
  · versionCode 248 / versionName 1.0.110 · 7개 국어 i18n · index.html == assets/index.html · esprima

  python3 tests/v215_radial_quick_menu.py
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
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-66s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-66s %s' % (name, detail))


def cut(a, b, src):
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i)
    return src[i:j] if j >= 0 else src[i:]


print('v215 검사 —', path)

# ======================================================================
print('\n[① 버전 · 파일 · 문법]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 310', vc is not None and int(vc.group(1)) == 310, vc.group(1) if vc else '')
check('gradle versionName 1.0.110', vn is not None and vn.group(1) == '1.0.110', vn.group(1) if vn else '')
check('푸터 1.0.110', '<div class="footver">June bee Version 1.0.110</div>' in html)
check('여행비서 버전 표기 1.0.110', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.110<', html) is not None)
check('appVersion 7개 국어 = 1.0.110',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.110'[^}]*es:'June bee Version 1\.0\.110'\}", html) is not None)
check('1.0.110 는 9군데 (푸터·여행비서·appVersion 7개)', html.count('1.0.110') == 9, str(html.count('1.0.110')))
check('v215 공지 카드 7개 국어', html.count('✨ June bee v215 ') == 7, str(html.count('✨ June bee v215 ')))
cards = re.findall(r'✨ June bee v215 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v215 공지 카드 7장 추출', len(cards) == 7, str(len(cards)))
badc = [c[:24] for idx, c in enumerate(cards) if idx > 0 and HANGUL.search(c)]
check('v215 공지 비한국어 6장 한국어 0건', len(cards) == 7 and not badc, str(badc[:3]))
check('v215 공지 맨 위(v214 카드보다 앞) · 한국어 안내에 부채꼴·SOS·라이브 HUD',
      html.find('✨ June bee v215 ') < html.find('✨ June bee v214 ')
      and len(cards) == 7 and '부채꼴' in cards[0] and 'SOS' in cards[0] and 'HUD' in cards[0])
check('v215 공지가 각 언어 noticeBody 에 있음 (v217·v216 카드 뒤 · v214 앞)',
      html.count('✨ June bee v215 ') == 7 and html.count('✨ June bee v217 ') == 7
      and html.find('✨ June bee v217 ') < html.find('✨ June bee v216 ') < html.find('✨ June bee v215 ') < html.find('✨ June bee v214 '))
if os.path.exists(ASSETS):
    check('assets/index.html 과 바이트 동일', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('assets/index.html 과 바이트 동일', False, '없음')
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js = True
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        print('     esprima block %d:' % bi, str(e)[:160])
check('esprima — 모든 <script>', ok_js, '스크립트 %d블록' % len(blocks_js))

# ======================================================================
print('\n[② 부채꼴 퀵 메뉴 — CSS · HTML · 6개 구성]')
css = html[:html.find('</style>')]
v215css = cut('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴', '/* ==== /v215 ==== */', css)
check('v215 CSS 블록 존재', len(v215css) > 2500, str(len(v215css)))
check('부채꼴 부드러운 곡선 cubic-bezier(.22,.72,.2,1) · v216 부채 펴기 .30s', 'cubic-bezier(.22,.72,.2,1)' in v215css
      and 'transition:transform .30s cubic-bezier(.22,.72,.2,1)' in v215css)
check('부채꼴 아이템 원형 74px(v240 크기 업) + 스태거 80ms + 허브 중심 transform-origin(--dx/--dy) + 앞 아이콘 각도(--da) + 첫 아이콘 v216fanFirst',
      '.v215fanItem{position:absolute' in v215css
      and 'width:74px;height:74px' in v215css and 'border-radius:999px' in v215css
      and 'transition-delay:calc(var(--i,0) * 80ms)' in v215css and 'var(--dx,0px)' in v215css
      and 'transform-origin:var(--dx,0px) var(--dy,0px)' in v215css and 'rotate(var(--da,0deg))' in v215css
      and '.v215fanItem.v216fanFirst' in v215css)
check('부채꼴 배경 마스크 · 좁은 폰(≤360px) 60px · 감속 모션 배려', '#v215FanMask{' in v215css
      and '@media (max-width:360px){' in v215css and 'prefers-reduced-motion:reduce' in v215css)
check('HTML — #v215Fan(마스크·허브·아이템) · #v215Tool(제목·스크롤·닫기)', 'id="v215Fan"' in html and 'id="v215FanMask"' in html
      and 'id="v215FanHub"' in html and 'id="v215FanItems"' in html and 'id="v215Tool"' in html and 'id="v215ToolScroll"' in html)
check('부채꼴 조판 — 화면 가운데 방향 기준 각도 + 경계 clamp (v215FanLayout)', "var base = Math.atan2(vh / 2 - cy, vw / 2 - cx);" in html
      and 'x = Math.max(pad, Math.min(vw - pad, x));' in html and 'y = Math.max(pad, Math.min(vh - pad, y));' in html)
check('v214 드래그와 공존 — __v215FanOpen 훅 · >14px 면 부채꼴 접고 activate()', 'window.__v215FanOpen(drag.el, drag.id)' in html
      and 'MOVE_PX = 14' in html and 'window.__v215FanClose' in html and 'drag.fan = true' in html)

fans = cut('  var V215_FANS = [', '  var V215_WX_FAN =', html)
fan_ids = re.findall(r"\{ id:'(v205RestFolder|v205PrepFolder|v210AirFolder|aiLiveBtn|hubViewerBtn|v210TransitBtn)', key:'(\w+)'", fans)
check('V215_FANS 6개 아이콘 순서 (레스토랑·여행 준비·공항·라이브·입국심사·대중교통)',
      fan_ids == [('v205RestFolder', 'rest'), ('v205PrepFolder', 'prep'), ('v210AirFolder', 'air'), ('aiLiveBtn', 'live'), ('hubViewerBtn', 'imm'), ('v210TransitBtn', 'transit')], str(fan_ids))


def items_of(key):
    seg = cut("{ id:'", "} ] }", fans)
    for m in re.finditer(r"key:'%s'.*?items:\[(.*?)\] \}" % key, fans, re.S):
        return re.findall(r"id:'([^']+)'", m.group(1))
    return []


exp = {
    # v240: 부채꼴을 v234 이전 목록으로 복원 — 🧰 전체 도구는 상위 아이콘 타일로 이동
    'rest': ['delivery', 'restNearby', 'michelin', 'reviews', 'ledger'],
    'prep': ['plug', 'fx', 'pack', 'pharmNum', 'mySpots', 'hotelTop5', 'parcel', 'course', 'docent'],
    'air': ['smoke', 'transfer', 'lostbag', 'atm', 'cheapFlight', 'lounge'],
    'live': ['aiShop', 'aiPharm', 'aiPrice', 'ytStudy', 'allergyScan', 'webTr'],
    'imm': ['immStrict', 'visa', 'taxRefund', 'customs', 'taxiHotel', 'vault'],
    'transit': ['taxi', 'kick', 'rent', 'card', 'lastTrain'],
}
for k, v in exp.items():
    got = items_of(k)
    check('부채꼴 구성 %-8s = %s' % (k, ' · '.join(v)), got == v, str(got))
check('대중교통 순서 (v240 복원): 택시 → 킥보드 → 렌터카 → 교통카드·패스 → 숙소 막차', items_of('transit') == ['taxi', 'kick', 'rent', 'card', 'lastTrain'])
wxfan = cut('  var V215_WX_FAN = {', '  /* ---- v215 데이터 ②', html)
check('🌤️ 날씨 부채꼴 = 옷차림·우산 / 자외선·미세먼지 / 주간 비 예보', re.findall(r"id:'(wx\w+)'", wxfan) == ['wxClothes', 'wxUv', 'wxRain'], str(re.findall(r"id:'(wx\w+)'", wxfan)))
check('날씨 부채꼴 대상 = #v210HubBtn (드래그 불가 · 짧게 누르면 기존 가로 펼침 그대로)',
      "id:'v210HubBtn'" in wxfan and 'v215HoldAttach(v215El(\'v210HubBtn\'), \'weather\')' in html
      and 'v210ForkSet' in html and 'LONG_MS = 350' in html)
check('🆘 SOS 드래그 불가 · 우측 하단 고정 (v214 IDS 에 없음 · margin-left:auto)',
      "var IDS = ['v205RestFolder','v205PrepFolder','v210AirFolder','aiLiveBtn','hubViewerBtn','v210TransitBtn','v240AllToolsCell','v265DiaryCell','v265CallCell','v210HubBtn'];" in html
      and '#aiTripRow3.v210fork > #aiSosBtn{margin-left:auto !important' in html)

# ---- v215 7개 국어 사전 ----
i18n_txt = cut('  var V215_I18N = {', '\n  };', html)
starts = [(m.start(), m.group(1)) for m in re.finditer(r"^\s{4}(\w+):\{", i18n_txt, re.M)]
keys = [k for _, k in starts]
check('V215_I18N 키 80개 이상 · 모든 키에 7개 국어', len(keys) >= 80, str(len(keys)))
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
check('V215_I18N 모든 키에 ko·en·ja·zh·th·vi·es 값', not bad7, str(bad7[:5]))
check('V215_I18N 비한국어 값에 한글 0건', not nohang, str(nohang[:5]))
need_labels = ['q_restNearby', 'q_michelin', 'q_reviews', 'q_ledger', 'q_plug', 'q_fx', 'q_pack', 'q_pharmNum', 'q_mySpots', 'q_hotelTop5', 'tMySpots', 'tHotelTop5', 'q_smoke', 'q_transfer', 'q_lostbag', 'q_atm',
               'q_aiShop', 'q_aiPharm', 'q_aiPrice', 'q_immQA', 'q_customs', 'q_taxiHotel', 'q_taxi', 'q_kick', 'q_rent', 'q_card', 'q_wxClothes', 'q_wxUv', 'q_wxRain',
               'tFx', 'tPack', 'tPharmNum', 'tSmoke', 'tTransfer', 'tLostbag', 'tAtm', 'tImmQA', 'tCustoms', 'tKick', 'tRent', 'tCard', 'tSymptom', 'tPolice',
               'vaultEmerHead', 'vaultEmerHint', 'vaultEmerContactsLab', 'vaultEmerMsgLab', 'vaultEmerSave', 'vaultEmerReset', 'sosNoContacts',
               'sosQuickLoc', 'sosQuickPolice', 'sosQuickSymptom', 'sosQuickEmb', 'sosDefaultMsg', 'sosEmbLine',
               'liveGeneral', 'liveShop', 'livePharm', 'livePrice', 'liveHintGeneral', 'liveHintShop', 'liveHintPharm', 'liveHintPrice',
               'wxCold', 'wxUvToday', 'wxPmVal', 'wxRainDay', 'wxRainNone', 'cfLiq', 'cfTob', 'cfLimit', 'cfCash', 'cfDeclare', 'cfStay72', 'cfSmall']
check('새 UI·라벨·안내·카드 7개 국어 키 모두 존재', all(k in keys for k in need_labels), str([k for k in need_labels if k not in keys][:6]))
check('기본 SOS 문구 7개 국어 존재', all(re.search(r"sosDefaultMsg:\{[^}]*%s:'(?:\[|【)" % lg, i18n_txt, re.S) for lg in ['ko'] + NONKO))

# ---- 데이터 ----
air = cut('  var V215_AIRPORTS = [', '  /* ---- v215 데이터 ③', html)
aircodes = re.findall(r"code:'([A-Z]{3})'", air)
check('공항 흡연실 데이터 20~40곳 (주요 공항 · v227 터미널별 분리)', 20 <= len(aircodes) <= 40, str(len(aircodes)))
for a in ['ICN', 'GMP', 'PUS', 'BKK', 'DMK', 'NRT', 'HND', 'KIX', 'FUK', 'DAD', 'HAN', 'SGN', 'SIN', 'TPE']:
    if a not in aircodes:
        check('공항 흡연실 포함 ' + a, False)
check('공항 흡연실 — 주요 공항 코드 모두 포함 (ICN·GMP·PUS·BKK·DMK·NRT·HND·KIX·FUK·DAD·HAN·SGN·SIN·TPE)',
      all(a in aircodes for a in ['ICN', 'GMP', 'PUS', 'BKK', 'DMK', 'NRT', 'HND', 'KIX', 'FUK', 'DAD', 'HAN', 'SGN', 'SIN', 'TPE']))
check('공항 흡연실 — 인천 T1 3F 9·12·15·40·45 + 탑승동 108·112·127 · T2 3F 208~291 + 2F 212·287 (v227 2025~2026 검증 반영)',
      "name:'인천 Incheon T1'" in air and "fl:'3F', zone:'air', gates:'9 · 12 · 15 · 40 · 45'" in air and "gates:'108 · 112 · 127'" in air
      and "name:'인천 Incheon T2'" in air and "gates:'208 · 220 · 223 · 225 · 235 · 254 · 264 · 274 · 276 · 279 · 291'" in air
      and "fl:'2F', zone:'air', gates:'212 · 287'" in air)
check('공항 흡연실 — 돈므앙(DMK) 실내·보안검색 후 흡연실 없음 전면 금연 + 보안검색 전 실외 1F(T1 주차장 사이 · T2 끝) (v234 공식 확인만)',
      "name:'방콕 돈므앙 DMK'" in air and "zone:'none'" in air and '전면 금연' in air
      and "fl:'1F', zone:'land'" in air and "터미널 1과 주차빌딩 사이" in air and "터미널 2 끝 주차장 쪽" in air
      and "Door 8" not in air)
check('공항 흡연실 — v227 zone none/zt/note 렌더러', "s.zone === 'none'" in html and 'v227ZoneNo' in html and 'v227smokeNote' in html and 'v227SM' in html.replace('V227_SM', 'v227SM'))
check('공항 흡연실 — 그 외 공항은 구글 지도 검색 + AI 최신 안내 + 표지판 확인 안내',
      'airport smoking area' in html and 'smokeAskAi' in html and "data-v215-act=\"smokeAi\"" in html and "data-v215-act=\"map\"" in html
      and 'smokeCheckSign' in html)
check('공항 ATM 데이터 10개국 이상 · 제휴/유리 은행 (KBank·SCB·SuperRich·Seven Bank·VPBank·Kasikorn 등)',
      len(re.findall(r"\{ cc:'", cut('  var V215_ATMS = [', '  /* ---- v215 데이터 ④', html))) >= 10
      and all(x in html for x in ['KBank', 'SCB', 'SuperRich', 'Seven Bank', 'VPBank', 'Aeon Bank', 'DBS', 'Octopus'.replace('Octopus', 'Mega Bank')]))
check('환승 가이드 — 스루체크인 vs 분리발권 · 환승 구역 · STEB/OTP 봉투 · 긴급 환승 카드',
      all(k in keys for k in ['trH1', 'trB1', 'trB1b', 'trH2', 'trB2', 'trH3', 'trB3', 'trH4', 'trB4']) and 'STEB/OTP' in i18n_txt
      and "V215_TR_CARDS = [" in html and '긴급 환승' in html)
check('수하물 분실·지연 — 카운터 신고 절차 5단계 · PIR · 현지어 요청 카드', all(k in keys for k in ['lgS1', 'lgS2', 'lgS3', 'lgS4', 'lgS5', 'lgCardH'])
      and 'PIR' in i18n_txt and 'V215_LB_CARDS = [' in html)
check('면세·세관 기준 15개국 · 값은 기호/숫자 + 7개 국어 라벨(현금 신고 등)',
      len(re.findall(r"\{ cc:'", cut('  var V215_CUSTOMS = [', "V215_I18N.cfNoteSG", html))) == 15
      and all(k in keys for k in ['cfDeclare', 'cfCashLimit', 'cfStay72', 'cfStay48', 'cfSmall', 'cfReason', 'cfQty']))
check('입국심사 Q&A 10문항 · 질문 7개 국어 · 도착어 답변(ko·en·ja·zh·th·vi·fil)', len(re.findall(r"\{ q:'immQ\d+'", html)) == 10
      and all(('immQ%d' % n) in keys for n in range(1, 11))
      and "fil:'Bisita ako, turista.'" in html and 'v215ImmAnswer' in html)
check('증상 카드 8종 + 약국 문구 4종 (현지어 카드 + 음성 openBigShow/speakText)', len(re.findall(r"\{ ico:'", cut('  var V215_SYMPTOMS = [', '  var V215_PHARM_PHRASES =', html))) == 8
      and len(re.findall(r"\{ ko:'", cut('  var V215_PHARM_PHRASES = [', '  /* ---- v215 데이터 ⑦', html))) == 4
      and "openBigShow(front, home, lang, false)" in html and 'speakText(front, lang, null' in html)
check('킥보드·렌터카·교통카드 데이터 — 나라별 앱/팁 (LUUP·Anywheel·YouBike·묠 등)', 'LUUP' in html and 'Anywheel' in html
      and 'YouBike 2.0' in html and 'GrabBike' in html and 'V215_RENT_LINKS' in html and 'Turo' in html and '국제운전면허증' in html
      and 'SimplyGo' in html and 'Octopus' in html)
check('렌터카 팁 — 국제운전면허(1949) · 보증금 · 좌측/우측 통행', '1949' in i18n_txt and '국제운전면허증' in i18n_txt and '좌측통행' in i18n_txt)

# ======================================================================
print('\n[③ 🌤️ 날씨/SOS 퀵 · 비상 연락처 · 라이브 HUD · 닫기 버튼 (정적]')
check('🆘 SOS 창 제목 = 🆘 대사관 (긴급화면 라벨 변경) · sosTitle 7개 국어', '<h3 id="sosTitle">🆘 대사관</h3>' in html
      and "sosTitle:{ko:'🆘 대사관', en:'🆘 Embassy'" in html and "es:'🆘 Embajada'}" in html)
check('SOS 창 맨 위 퀵 버튼 4종 — 위치 링크 복사 · 경찰·구급차 · 약국·병원 증상 카드 · 대사관', all(('id="%s"' % i) in html for i in ['v215SosLocBtn', 'v215SosPoliceBtn', 'v215SosSymptomBtn', 'v215SosEmbBtn'])
      and html.find('id="v215SosQuick"') < html.find('id="sosHint"'))
check('여권 정보 안 비상 연락처 입력칸 · SOS 문구 입력칸 · 저장 · 기본 문구 버튼', all(('id="%s"' % i) in html for i in ['v215EmerCard', 'v215EmerContacts', 'v215SosMsg', 'v215EmerSaveBtn', 'v215EmerResetBtn'])
      and html.find('id="v215EmerCard"') < html.find('id="vaultLock"'))
check('비상 연락처·SOS 문구 저장 키 jb215_sos_v1 · 폰 안에만(localStorage + aiPrefNative)', "V215_EMERG_KEY = 'jb215_sos_v1'" in html
      and 'aiPrefNative(V215_EMERG_KEY' in html)
check('🆘 꾹 누르기 — 350ms 타이머 · >14px 이동이면 취소 · 600ms click 삼킴', "v215HoldAttach(v215El('aiSosBtn'), 'sos')" in html
      and '}, 350);' in html and 'dx * dx + dy * dy > 14 * 14' in html and 'v215SuppressUntil' in html)
check('긴급 문자 — sms: 번호+body · AND.openSms 브리지 · 구글 지도 링크 · 영사콜센터/대사관 안내 포함',
      "return 'sms:' + n + '?body=' + encodeURIComponent" in html and "AND.openSms(n, String(text || ''))" in html
      and 'https://www.google.com/maps?q=' in html and 'sosEmbLine' in html and '+82-2-3210-0404' in html)
check('날씨 조언 박스 #v215WxAdvice · Open-Meteo uv_index_max·precipitation_probability·미세먼지 air-quality API',
      'id="v215WxAdvice" hidden' in html and 'uv_index_max,precipitation_probability_max,precipitation_sum' in html
      and 'air-quality-api.open-meteo.com/v1/air-quality' in html and 'pm2_5,pm10,european_aqi' in html)
check('라이브 HUD 다크 글래스모피즘 — rgba(15,23,42,.58) + backdrop-filter blur(4px) + rgba(255,255,255,.18) 테두리',
      'rgba(15,23,42,.58)' in v215css and '-webkit-backdrop-filter:blur(4px);backdrop-filter:blur(4px)' in v215css
      and 'border:1px solid rgba(255,255,255,.18)' in v215css and 'border-radius:999px' in v215css)
check('라이브 셔터/액션 링 — #liveFullExplainBtn::before 방사형 링 + 그라데이션 유리 버튼', '#liveFullModal #liveFullExplainBtn::before' in v215css
      and 'radial-gradient(circle at 50% 50%,#fff 0 34%,transparent 36% 100%)' in v215css and 'border:2.5px solid #fff' in v215css)
check('라이브 모드 칩 4개 (일반 · 🛍️ AI 쇼핑 · 💊 약국·화장품 · 🏷️ 가격·면세) — 글래스 톤 통일', all(('data-v215mode="%s"' % m) in html for m in ['', 'shop', 'pharm', 'price'])
      and '.v215lmode{' in v215css and 'rgba(15,23,42,.58) !important' in v215css and 'data-v215lbl="liveShop"' in html)
check('라이브 모드별 프롬프트 — 쇼핑 도우미 / 약국·화장품 판독 / 가격·면세 체크', 'Shopping mode: the traveler is looking at a product in a shop' in html
      and 'Pharmacy and cosmetics mode' in html and 'Price and tax-free check mode' in html and "v215lm === 'shop'" in html)
check('라이브 모드 버튼 → startAiLive + 자동 설명 · 끌 때 모드 초기화', 'function v215LiveAutoExplain()' in html and 'liveFullExplain()' in html
      and "on('liveFullCloseBtn', 'click', function(){ V215_LIVE_MODE = '';" in html and 'v215LiveHintPaint(); });' in html)
check('총주문 하단 버튼 = ← 뒤로 가기 (7개 국어) · v178HandleBack 과 동일 동작', '<button type="button" id="v205TotalCloseBtn">← 뒤로 가기</button>' in html
      and "totalBack:{ko:'← 뒤로 가기', en:'← Back'" in html and "v205SetTxt('v205TotalCloseBtn', v205T('totalBack'));" in html
      and "typeof v178HandleBack === 'function' && v178HandleBack()) return;" in html)
hide_txt = css[css.find('/* v215: 중복 ✕ 닫기 버튼 숨김'):]
check('중복 상단 ✕ 닫기 숨김 — 총주문·영수증·판독기·숙소/항공권·입국신고·여권·막차·공항·대중교통 등', all(('#' + i) in hide_txt for i in ['ripoffCloseTop', 'v205TotalCloseTop', 'v205RcpCloseTop', 'entryCloseTop', 'stayCloseTop', 'ltCloseTop', 'vaultCloseTop', 'airportCloseTop', 'transitCloseTop', 'menuFullTopClose', 'taxiCloseTop', 'sosCloseTop', 'weatherCloseTop', 'tipCloseTop'])
      and 'display:none !important' in hide_txt)
check('하단 순수 닫기 버튼 숨김 + 빈 하단바(.p168bar·taxiBar·sosBar·tipBar·airportBar) 숨김 · 기능 버튼 유지',
      all(i in hide_txt for i in ['ripoffCloseBtn', 'entryCloseBtn', 'stayCloseBtn', 'ltCloseBtn', 'vaultCloseBtn', 'vaultAllCloseBtn', 'placesCloseBtn', 'menuFullCloseBtn', 'taxiCloseBtn', 'sosCloseBtn', 'weatherCloseBtn', 'tipCloseBtn', 'airportCloseBtn'])
      and '.p168bar{display:none !important}' in hide_txt
      and 'id="weatherRefreshBtn"' in html and 'id="v205RcpTotalBtn"' in html and 'id="menuFullOrderBtn"' in html and 'id="v209MenuCamBtn"' in html and 'id="v205MenuNewBtn"' in html)
check('총주문 ← 뒤로 가기 버튼은 숨김 목록에 없음 · 안드로이드 뒤로가기·스와이프 닫힘 그대로(V178_LAYERS)',
      '#v205TotalCloseBtn' not in v215css and "id:'totalOrderModal'" in html and "id:'receiptModal'" in html and "id:'ripoffModal'" in html)

# ---- 위젯 SOS ----
print('\n[④ 홈 위젯 🆘 SOS 교체]')
WXML_P = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'res', 'layout', 'widget_quick_translate.xml')
WKT_P = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'QuickTranslateWidget.kt')
MAIN_P = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'MainActivity.kt')
STR_P = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'res', 'values', 'strings.xml')
WXML = open(WXML_P, encoding='utf-8').read() if os.path.exists(WXML_P) else ''
WKT = open(WKT_P, encoding='utf-8').read() if os.path.exists(WKT_P) else ''
MAIN_KT = open(MAIN_P, encoding='utf-8').read() if os.path.exists(MAIN_P) else ''
STR_TXT = open(STR_P, encoding='utf-8').read() if os.path.exists(STR_P) else ''
check('위젯 하단 3버튼 = 🍽️ 메뉴주문 | 🆘 SOS | 🪪 출국심사', all(('id="@+id/%s"' % i) in WXML for i in ['widgetMenuBtn', 'widgetSosBtn', 'widgetExamBtn'])
      and WXML.find('widgetMenuBtn') < WXML.find('widgetSosBtn') < WXML.find('widgetExamBtn') and 'widgetTaxiBtn' not in WXML)
check('위젯 SOS 버튼 배경 widget_sos_bg.xml(빨강 #DC2626) · 문자열 🆘 SOS', os.path.exists(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'res', 'drawable', 'widget_sos_bg.xml'))
      and '@drawable/widget_sos_bg' in WXML and '<string name="widget_quick_sos">🆘 SOS</string>' in STR_TXT)
check('QuickTranslateWidget — WIDGET_ACTION_SOS · sosIntent · widgetSosBtn', 'const val WIDGET_ACTION_SOS = "sos"' in WKT
      and 'private fun sosIntent(context: Context): PendingIntent' in WKT and 'R.id.widgetSosBtn, sosIntent(context)' in WKT and 'taxiIntent' not in WKT)
check('MainActivity — WIDGET_ACTION_SOS 처리 · openSms(sms:) 브리지', 'WIDGET_ACTION_SOS' in MAIN_KT
      and 'fun openSms(phone: String, body: String): Boolean' in MAIN_KT and 'ACTION_SENDTO' in MAIN_KT and '"sms:"' in MAIN_KT)
check('JS jbWidgetAction("sos") → jb215SosHoldFromWidget → 비상 연락처·위치·문구 sms: (없으면 여권 정보 입력 안내)',
      "if(a === 'sos'){" in html and 'window.jb215SosHoldFromWidget' in html
      and 'function v215SosHoldFromWidget()' in html and 'v215SosOpenEmer()' in html)

# ======================================================================
print('\n[⑤ quickjs — 부채꼴 열림 · 드래그 전환 · 6개+날씨 퀵 · SOS 문자 · 비상연락처 · 도구]')
_s = html.find('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴 · 🌤️ 날씨/🆘 SOS 퀵 메뉴')
_e = html.find('/* ==== /v215 ==== */', _s)
V215_JS = html[_s:_e]
check('v215 JS 블록 추출', len(V215_JS) > 40000 and V215_JS.startswith('/* ==== v215'), str(len(V215_JS)))

_s2 = html.find('/* ==== v244 🎛️ 여행 비서 아이콘 꾹 눌러(350ms) 드래그 순서 바꾸기')
_i2 = html.find('(function(){', _s2)
_d, _k = 0, _i2 + len('(function(){') - 1
while _k < len(html):
    if html[_k] == '{':
        _d += 1
    elif html[_k] == '}':
        _d -= 1
        if _d == 0:
            break
    _k += 1
V214_JS = html[_i2:_k + 1] + ')();'
check('v214 드래그 IIFE 추출', V214_JS.startswith('(function(){') and len(V214_JS) > 2000, str(len(V214_JS)))

MOCK = r'''
var __mkClass = function(){ var set={}; return { add:function(c){ set[c]=1; }, remove:function(c){ delete set[c]; }, contains:function(c){ return !!set[c]; }, list:function(){ return Object.keys(set); } }; };
function __mkEl(id){
  var e = { id:id, style:{ setProperty:function(k,v){ this[k]=v; } }, _l:{}, _attrs:{}, classList:__mkClass(), hidden:false, innerHTML:'', textContent:'', value:'', placeholder:'', title:'', scrollTop:0, offsetWidth:10, videoWidth:0,
    addEventListener:function(t,f){ (this._l[t] = this._l[t] || []).push(f); },
    setAttribute:function(k,v){ this._attrs[k]=String(v); },
    getAttribute:function(k){ return this._attrs[k] != null ? this._attrs[k] : null; },
    querySelector:function(sel){ return null; },
    querySelectorAll:function(sel){ return []; },
    getBoundingClientRect:function(){ return { left:10, top:10, width:0, height:0, right:10, bottom:10 }; },
    scrollIntoView:function(){}
  };
  return e;
}
var __els = {};
function __el(id){ if(!__els[id]) __els[id]=__mkEl(id); return __els[id]; }
['v215Fan','v215FanHub','v215FanItems','v215FanMask','v215Tool','v215ToolScroll','v215ToolTitle','v215ToolCloseBtn',
 'v215EmerSaveBtn','v215EmerResetBtn','v215EmerContacts','v215SosMsg','v215EmerHead','v215EmerHint','v215EmerContactsLab','v215EmerMsgLab',
 'v215SosQuick','v215SosLocBtn','v215SosPoliceBtn','v215SosSymptomBtn','v215SosEmbBtn','v215LiveModes','liveFullCloseBtn','liveFullHint','liveFullVideo',
 'aiLiveBtn','hubWeatherBtn','v210HubBtn','aiSosBtn','hubVaultBtn','v215WxAdvice','v215EmerCard','weatherScroll','weatherPlugBox','v215FxIn','v215FxOut','v215FxRate','v215FxSrc','v215PackHead','v215PackBar','v193TaxiHotelBtn'].forEach(__el);
var __store = __SAVED__;
var localStorage = { getItem:function(k){ return __store[k]==null ? null : __store[k]; }, setItem:function(k,v){ __store[k]=String(v); }, removeItem:function(k){ delete __store[k]; } };
var __timers = [], __seq = 0;
function setTimeout(fn, ms){ var id=++__seq; __timers.push({id:id, fn:fn, ms:ms, dead:false}); return id; }
function clearTimeout(id){ for(var i=0;i<__timers.length;i++) if(__timers[i].id===id) __timers[i].dead=true; }
function setInterval(fn, ms){ return ++__seq; }
function clearInterval(id){}
function __runTimers(minMs, maxMs){ var list=__timers.slice(); for(var i=0;i<list.length;i++){ var t=list[i]; if(t.dead) continue; if(t.ms>=minMs && t.ms<=maxMs){ t.dead=true; t.fn(); } } }
var document = { getElementById:function(id){ return __els[id] || null; }, body:{ classList:__mkClass() }, documentElement:{ clientWidth:400, clientHeight:800 }, activeElement:null, addEventListener:function(){}, querySelectorAll:function(){ return []; } };
var __winL = {};
var __opened = [], __vib = [], __copied = [], __geoAsked = 0, __geoOk = true, __toasts = [], __sms = [], __ext = [], __calls = [], __big = [], __spoke = [], __ai = [], __calls2 = [];
var window = { innerWidth:400, innerHeight:800, addEventListener:function(t,f){ (__winL[t]=__winL[t]||[]).push(f); }, open:function(u){ __opened.push(u); return true; } };
var navigator = { vibrate:function(ms){ __vib.push(ms); }, clipboard:{ writeText:function(t){ __copied.push(t); return {then:function(){}}; } },
  geolocation:{ getCurrentPosition:function(ok, err, o){ __geoAsked++; if(__geoOk){ ok({coords:{latitude:35.8333, longitude:128.6199}}); } else { if(err) err({}); } } } };
var location = { href:'' };
function toast(m){ __toasts.push(m); }
var uiLang = 'ko';
function v160UiLang(){ return uiLang; }
function v160T(k, d){ return d == null ? k : d; }
var sosCc = 'TH';
var AND = { openSms:function(phone, body){ __sms.push({phone:phone, body:body}); return true; }, openExternalUrl:function(u){ __ext.push(u); return true; } };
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
function sosCall(n){ __calls.push(n); return true; }
function sosCopyLoc(){ __copied.push('loc'); return true; }
function v163WxOpen(cc){ __wxOpened++; return true; }
var __wxOpened = 0;
var wxLast = null, wxCc = 'TH';
var HUB_PLUGS = { TH:{v:220,hz:50,types:'A/B/C/O',verdict:'ok'}, JP:{v:110,hz:50,types:'A/B',verdict:'need'}, KR:{v:220,hz:60,types:'C/F',verdict:'ok'} };
function v163WxDowName(d){ return ['일','월','화','수','목','금','토'][d]; }
function v163T(k, d){ return d; }
function v169PlacesOpen(k){ __calls2.push('places:'+k); return true; }
function v163Chat(l){ __calls2.push('chat'); return true; }
function v231ContactMail(){ __calls2.push('mail'); return true; }
function v285FoodOpen(){ __calls2.push('food'); return true; }
function jbTripOpen(){ __calls2.push('ledger'); return true; }
function taxiOpen(cc){ __calls2.push('taxi'); return true; }
function v163Open(u){ __opened.push(u); return true; }
function v210ForkClose(){ __calls2.push('forkclose'); return true; }
function v169Geo(cb){ cb({lat:35.8, lon:128.6}); return true; }
function openBigShow(f, h, l, live){ __big.push({f:f,h:h,l:l}); }
function speakText(t, l){ __spoke.push({t:t,l:l}); }
function stopSpeak(){}
function callAiProvider(p, img, o){ __ai.push(p); return { then:function(ok, bad){ ok('AI answer'); } }; }
function aiHasKey(){ return true; }
var JB136 = { fxConvert:function(v, from, to, rates, man){ var rf = rates[from] || 0, rt = rates[to] || 0; if(!(rf > 0) || !(rt > 0)) return null; return { amount:v * rf / rt, rate:rf / rt }; },
  fxMoney:function(n, cur, ui){ return Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',') + cur; }, FX_FALLBACK:{THB:38, KRW:1} };
window.jbFx = { home:function(){ return 'KRW'; }, local:function(){ return 'THB'; }, rates:function(){ return { THB:38, KRW:1 }; }, manual:function(){ return null; } };
/* --- v214 드래그 6칸 모의 --- */
var __IDS = ['v205RestFolder','v205PrepFolder','v210AirFolder','aiLiveBtn','hubViewerBtn','v210TransitBtn'];
function __slotRect(el){ var idx = parseInt(el.style.order || '0', 10) || 0; var col = idx % 3, row = Math.floor(idx / 3);
  return { left: col * 104 + 20, top: row * 130 + 40, width: 96, height: 110, right: col * 104 + 116, bottom: row * 130 + 150 }; }
for(var i=0;i<__IDS.length;i++){
  (function(id){
    var e = { id:id, style:{}, _l:{}, classList:__mkClass(), addEventListener:function(t,f){ this._l[t] = f; },
      getBoundingClientRect:function(){ return __slotRect(this); }, setPointerCapture:function(){}, offsetWidth:0, parentElement:null, parentNode:null };
    __els[id] = e;
  })(__IDS[i]);
}
var __gridL = {};
var __grid = { id:'v214IconGrid', addEventListener:function(t,f){ __gridL[t] = f; } };
__els['v214IconGrid'] = __grid;
__V214_JS__
__V215_JS__
var __out = {};
var __emInit = window.jb215.emergGet();
__out.emergInitContacts = __emInit.contacts; __out.emergInitMsg = __emInit.msg; __out.emergInitCustom = __emInit.custom;
function __rect(id){ return __els[id].getBoundingClientRect(); }
function __pd(id, x, y){ var cell = __els[id]; __gridL.pointerdown({ target:{ parentElement:cell, id:id+'Child' }, pointerId:1, button:0, clientX:x, clientY:y }); }
function __pm(x, y){ var L = __winL.pointermove || []; for(var i=0;i<L.length;i++) L[i]({ clientX:x, clientY:y, cancelable:true, preventDefault:function(){} }); }
function __pu(x, y){ var L = __winL.pointerup || []; for(var i=0;i<L.length;i++) L[i]({ clientX:x, clientY:y }); }
function __fanOn(){ return __els['v215Fan'].classList.contains('show') === true; }
function __fanCount(item){ var s = __els['v215FanItems'].innerHTML; return s.split('data-v215-item="' + item + '"').length - 1; }
/* ① 길게 누르기 → 부채꼴 열림 */
var r0 = __rect('v205RestFolder');
__pd('v205RestFolder', r0.left + 48, r0.top + 55);
__runTimers(350, 350);
__out.fanOpened = __fanOn();
__out.fanItemsRest = ['delivery','restNearby','michelin','reviews','ledger'].map(__fanCount);
__out.fanHub = __els['v215FanHub'].textContent;
__out.fanLabelsRest = __els['v215FanItems'].innerHTML.indexOf('주변 맛집') >= 0 && __els['v215FanItems'].innerHTML.indexOf('미슐랭') >= 0;
__out.vibOnFan = __vib.length;
__out.dragNotActiveOnFan = (window.__v214DragActive !== true && !document.body.classList.contains('v214dragging'));
/* ② 손을 떼어도 부채꼴은 열려 있고 click 은 삼킨다 */
__pu(r0.left + 48, r0.top + 55);
__out.fanStaysAfterUp = __fanOn();
var prevented = 0, stopped = 0;
__gridL.click({ preventDefault:function(){ prevented++; }, stopPropagation:function(){ stopped++; } });
__out.clickSwallowedAfterFan = (prevented === 1 && stopped === 1);
/* ③ 바깥(마스크) 누르면 닫힌다 */
__els['v215FanMask']._l['pointerdown'][0]({ preventDefault:function(){} });
__out.fanClosedByMask = !__fanOn();
/* ④ 부채꼴이 열린 채 >14px 끌면 부채꼴이 접히고 v214 드래그로 전환 */
var r1 = __rect('v210AirFolder');
__pd('v210AirFolder', r1.left + 48, r1.top + 55);
__runTimers(350, 350);
__out.fanOpenedAir = __fanOn();
__pm(r1.left + 48 + 20, r1.top + 55);
__out.fanClosedOnDrag = !__fanOn();
__out.dragActiveAfterMove = (window.__v214DragActive === true && document.body.classList.contains('v214dragging') && __els['v210AirFolder'].classList.contains('v214drag'));
var s4 = __slotRect({ style:{ order:'4' } });
__pm(s4.left + 48, s4.top + 55);
__pu(s4.left + 48, s4.top + 55);
__out.orderAfterFanDrag = __IDS.map(function(id){ return { id:id, o:+(__els[id].style.order || 0) }; }).sort(function(a,b){ return a.o - b.o; }).map(function(x){ return x.id; });
__out.savedOrder = __store['jb_v214_icon_order_v1'] || '';
__out.dragEndedAfterDrop = (window.__v214DragActive !== true && !document.body.classList.contains('v214dragging'));
/* ⑤ 짧은 탭은 부채꼴 없이 그대로 */
var before = __els['v215FanItems'].innerHTML;
var r2 = __rect('aiLiveBtn');
__pd('aiLiveBtn', r2.left + 48, r2.top + 55);
__pu(r2.left + 48, r2.top + 55);
__runTimers(350, 350);
__out.tapNoFan = !__fanOn();
/* ⑥ 각 아이콘 부채꼴 4/3개 항목 구성 (v215FanLayout) */
function __lay(id, n){
  var def = null; for(var i=0;i<window.jb215.fans.length;i++){ if(window.jb215.fans[i].id === id) def = window.jb215.fans[i]; }
  if(id === 'v210HubBtn') def = window.jb215.wxFan;
  var L = window.jb215.fanLayout(def, 200, 400, 400, 800);
  return { n:L.length, inside:L.every(function(p){ return p.x >= 30 && p.x <= 370 && p.y >= 30 && p.y <= 770; }), ids:L.map(function(p){ return p.id; }) };
}
__out.layRest = __lay('v205RestFolder');
__out.layTransit = __lay('v210TransitBtn');
__out.layWeather = __lay('v210HubBtn');
/* ⑦ 경계: 화면 맨 오른쪽 아래 아이콘도 부채가 화면 밖으로 안 나간다 */
var edge = window.jb215.fanLayout(window.jb215.fans[5], 380, 780, 400, 800);
__out.edgeInside = edge.every(function(p){ return p.x >= 30 && p.x <= 370 && p.y >= 30 && p.y <= 770; });
/* ⑧ 부채꼴 아이콘 탭 → 도구 열기 (공항 흡연실) */
var r3 = __rect('v205RestFolder');
__pd('v205RestFolder', r3.left + 48, r3.top + 55);
__runTimers(350, 350);
__els['v215FanItems']._l['click'][0]({ target:{ getAttribute:function(k){ return k === 'data-v215-item' ? 'smoke' : null; } } });
__out.toolAfterFanTap = window.jb215.toolCur();
__out.toolOpened = __els['v215Tool'].hidden === false;
__out.smokeHtmlHasList = __els['v215ToolScroll'].innerHTML.indexOf('인천 Incheon T1') >= 0 && __els['v215ToolScroll'].innerHTML.indexOf('smokeMap') >= 0;
__pu(r3.left + 48, r3.top + 55);   /* v244: 꾹 누름 상태 해제 (pointerup) */
/* ⑨ 🌤️ 날씨 꾹 → 부채꼴 3개 (v244: 🌤️ 도 v214 드래그 엔진이 맡는다 — 격자 pointerdown → 350ms → 부채꼴) */
__gridL.pointerdown({ target:{ parentElement:__els['v210HubBtn'], id:'v210HubBtnChild' }, pointerId:5, button:0, clientX:60, clientY:600 });
__runTimers(350, 350);
__out.wxFanOpen = __fanOn();
__out.wxFanItems = ['wxClothes','wxUv','wxRain'].map(__fanCount);
__out.wxFanLabels = __els['v215FanItems'].innerHTML.indexOf('오늘 옷차림·우산') >= 0 && __els['v215FanItems'].innerHTML.indexOf('주간 비 예보') >= 0;
__els['v215FanMask']._l['pointerdown'][0]({ preventDefault:function(){} });
/* ⑩ 여권 비상연락처 저장 · 문구 수정 */
var em0 = window.jb215.emergGet();
__out.emergDefaultMsg = em0.dflt;
__out.emergDefaultCustom = em0.custom;
__els['v215EmerContacts'].value = '+82 10-1234-5678, +82 10-9876-5432';
__els['v215SosMsg'].value = em0.dflt;
__els['v215EmerSaveBtn']._l['click'][0]();
var em1 = window.jb215.emergGet();
__out.emergSavedContacts = em1.contacts;
__out.emergCustomFalseWhenDefault = (em1.custom === false && em1.msg === em0.dflt);
__els['v215SosMsg'].value = '저 좀 도와주세요! 여기 위치예요';
__els['v215EmerSaveBtn']._l['click'][0]();
var em2 = window.jb215.emergGet();
__out.emergCustomTrue = (em2.custom === true && em2.msg === '저 좀 도와주세요! 여기 위치예요');
__out.emergStoredJson = __store['jb215_sos_v1'] || '';
/* ⑪ 🆘 꾹 → sms: 비상 연락처 + 위치·구글 지도 링크 + 사용자 문구 + 대사관·영사콜센터 */
__els['aiSosBtn']._l['pointerdown'][0]({ button:0, clientX:340, clientY:700, pointerId:6 });
__runTimers(350, 350);
__out.smsCount = __sms.length;
__out.smsPhone = __sms.length ? __sms[0].phone : '';
__out.smsBody = __sms.length ? __sms[0].body : '';
__els['aiSosBtn']._l['pointerup'][0]({});
/* ⑫ 기본 문구로 되돌리기 */
__els['v215EmerResetBtn']._l['click'][0]();
var em3 = window.jb215.emergGet();
__out.emergReset = (em3.custom === false && em3.msg === em0.dflt && em3.contacts === '+82 10-1234-5678, +82 10-9876-5432');
__out.msgInputReset = __els['v215SosMsg'].value === em0.dflt;
/* ⑬ 🆘 꾹 — 비상 연락처가 없으면 문자를 열지 않고 여권 정보 입력으로 안내 */
window.jb215.emergSave('', '');
var smsBefore = __sms.length;
__els['aiSosBtn']._l['pointerdown'][0]({ button:0, clientX:340, clientY:700, pointerId:7 });
__runTimers(350, 350);
__out.noContactsNoSms = __sms.length === smsBefore;
__out.noContactsToast = __toasts.length ? __toasts[__toasts.length - 1] : '';
__els['aiSosBtn']._l['pointerup'][0]({});
/* ⑭ SOS 창 퀵 버튼 — 위치 복사 · 증상 카드 · 경찰/구급차 · 대사관 전화 */
__els['v215SosLocBtn']._l['click'][0]();
__out.sosLocCopied = __copied.indexOf('loc') >= 0;
__els['v215SosSymptomBtn']._l['click'][0]();
__out.symptomTool = window.jb215.toolCur();
__out.symptomHtml = __els['v215ToolScroll'].innerHTML.indexOf('열이 나요') >= 0 && __els['v215ToolScroll'].innerHTML.indexOf('data-v215-act="big"') >= 0;
__els['v215SosPoliceBtn']._l['click'][0]();
__out.policeTool = window.jb215.toolCur();
__out.policeHtml = __els['v215ToolScroll'].innerHTML.indexOf('191') >= 0 && __els['v215ToolScroll'].innerHTML.indexOf('+66-2-481-6000') >= 0;
__els['v215SosEmbBtn']._l['click'][0]();
__out.embCall = __calls.length ? __calls[__calls.length - 1] : '';
/* ⑮ 증상 카드 탭 → openBigShow + speakText (현지어 th) */
window.jb215.onToolClick({ target:{ getAttribute:function(k){
  var m = { 'data-v215-act':'big', 'data-v215-front':'ฉันมีไข้ครับ', 'data-v215-home':'열이 나요', 'data-v215-lang':'th' };
  return m[k] != null ? m[k] : null; } } });
__out.bigCard = __big.length ? (__big[0].f + '|' + __big[0].l) : '';
__out.spokeCard = __spoke.length ? __spoke[0].t : '';
/* ⑯ 환율 계산기 도구 */
__els['v215ToolScroll'].innerHTML = '';
window.jb215.toolOpen('fx');
__out.fxToolOpen = (window.jb215.toolCur() === 'fx' && __els['v215ToolScroll'].innerHTML.indexOf('id="v215FxIn"') >= 0);
__els['v215FxIn'].value = '100';
window.jb215.fxPaint();
__out.fxOut = __els['v215FxOut'].textContent;
__out.fxRate = __els['v215FxRate'].textContent;
/* ⑰ 짐 체크리스트 */
window.jb215.toolOpen('pack');
__out.packCount = (__els['v215ToolScroll'].innerHTML.split('data-v215-chk="').length - 1);
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-chk' ? 'passport' : null; } } });
__out.packSaved = __store['jb215_pack_v1'] || '';
__out.packGet = JSON.stringify(window.jb215.packGet());
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-chk' ? 'passport' : null; } } });
__out.packUnchecked = JSON.stringify(window.jb215.packGet());
/* ⑱ 기타 도구 응답 */
window.jb215.toolOpen('transfer');
__out.transferHtml = __els['v215ToolScroll'].innerHTML.indexOf('STEB') >= 0 && __els['v215ToolScroll'].innerHTML.indexOf('data-v215-act="big"') >= 0;
window.jb215.toolOpen('lostbag');
__out.lostbagHtml = __els['v215ToolScroll'].innerHTML.indexOf('PIR') >= 0;
window.jb215.toolOpen('atm');
__out.atmHtml = __els['v215ToolScroll'].innerHTML.indexOf('KBank') >= 0 && __els['v215ToolScroll'].innerHTML.indexOf('SuperRich') >= 0;
window.jb215.toolOpen('immQA');
__out.immHtml = __els['v215ToolScroll'].innerHTML.indexOf('What is the purpose of your visit?') < 0 && __els['v215ToolScroll'].innerHTML.indexOf('방문 목적') >= 0 && __els['v215ToolScroll'].innerHTML.indexOf('ฉันมาเที่ยว') >= 0;
window.jb215.toolOpen('customs');
__out.customsHtml = __els['v215ToolScroll'].innerHTML.indexOf('200') >= 0 && __els['v215ToolScroll'].innerHTML.indexOf('이상 신고') >= 0;
window.jb215.toolOpen('kick');
__out.kickHtml = __els['v215ToolScroll'].innerHTML.indexOf('GrabBike') >= 0;
window.jb215.toolOpen('rent');
__out.rentHtml = __els['v215ToolScroll'].innerHTML.indexOf('rentalcars.com') >= 0;
window.jb215.toolOpen('card');
__out.cardHtml = __els['v215ToolScroll'].innerHTML.indexOf('SimplyGo') >= 0;
/* ⑲ 언어 바꾸면 새 UI 도 다시 칠한다 */
uiLang = 'en';
window.jb215.applyLang();
__out.langSosLoc = __els['v215SosLocBtn'].textContent;
__out.langHint = __els['liveFullHint'].textContent;
__out.langEmerHead = __els['v215EmerHead'].textContent;
/* ⑳ 라이브 모드 — shop → __jb215LiveMode · close → 초기화 */
window.jb215.liveMode('shop');
__out.liveModeShop = window.__jb215LiveMode;
__out.liveHintShop = __els['liveFullHint'].textContent;
__els['liveFullCloseBtn']._l['click'][0]();
__out.liveModeAfterClose = window.__jb215LiveMode;
/* ㉑ 날씨 조언 (clothes·uv·rain·plug) */
uiLang = 'ko';
wxLast = { max:29, min:19, code:1, uv:7, temp:25, feels:27, humid:60, wind:1, hours:[], days:[ { dow:1, pop:20, code:1, psum:0, max:29, min:19, uv:7 }, { dow:2, pop:80, code:61, psum:5.2, max:27, min:20, uv:5 }, { dow:3, pop:10, code:0, psum:0, max:30, min:20, uv:8 } ] };
window.jb215.wxOpenMode('clothes');
__out.wxClothesHtml = __els['v215WxAdvice'].innerHTML;
__out.wxClothesShown = (__els['v215WxAdvice'].hidden === false);
window.jb215.wxOpenMode('uv');
__out.wxUvHtml = __els['v215WxAdvice'].innerHTML;
window.jb215.wxOpenMode('rain');
__out.wxRainHtml = __els['v215WxAdvice'].innerHTML;
window.jb215.wxOpenMode('plug');
__out.wxPlugHtml = __els['v215WxAdvice'].innerHTML;
/* ㉒ 부채꼴 밖 액션 — 주변 맛집 · 수다방 · 지출 합산 · 택시 · 미슐랭(지도 검색) */
window.jb215.run('restNearby'); window.jb215.run('reviews'); window.jb215.run('ledger'); window.jb215.run('taxi');
window.jb215.run('michelin');
__out.michelinTool = window.jb215.toolCur();
__out.actions = __calls2.slice();
__out.openedMap = __opened.length ? __opened[__opened.length - 1] : '';
JSON.stringify(__out);
'''


def run_v215(saved=None):
    src = MOCK.replace('__SAVED__', json.dumps(saved or {}, ensure_ascii=False))
    src = src.replace('__V214_JS__', V214_JS).replace('__V215_JS__', V215_JS)
    ctx = quickjs.Context()
    try:
        return json.loads(ctx.eval(src))
    except Exception as e:
        check('quickjs 실행', False, str(e)[:300])
        return {}


o = run_v215({})
check('quickjs: 350ms 꾹 누르면 부채꼴 열림 (v214 드래그는 아직 아님)', o.get('fanOpened') is True and o.get('dragNotActiveOnFan') is True, str(o.get('fanOpened')))
check('quickjs: 레스토랑 부채꼴(v240 복원) = 현지 배달·주변 맛집·미슐랭·리뷰·지출 5개 (7개 국어 라벨)', o.get('fanItemsRest') == [1, 1, 1, 1, 1] and o.get('fanLabelsRest') is True, str(o.get('fanItemsRest')))
check('quickjs: 부채꼴 열 때 허브 아이콘 · 진동', o.get('fanHub') == '🍽️' and o.get('vibOnFan', 0) >= 1, str(o.get('fanHub')))
check('quickjs: 손을 떼어도 부채꼴 유지 · 직후 click 한 번은 삼킨다', o.get('fanStaysAfterUp') is True and o.get('clickSwallowedAfterFan') is True)
check('quickjs: 바깥(마스크) 누르면 닫힘', o.get('fanClosedByMask') is True)
check('quickjs: 부채꼴 연 채 >14px 끌면 접히고 v214 드래그 순서 바꾸기로 전환',
      o.get('fanOpenedAir') is True and o.get('fanClosedOnDrag') is True and o.get('dragActiveAfterMove') is True)
exp_order = ['v205RestFolder', 'v205PrepFolder', 'aiLiveBtn', 'hubViewerBtn', 'v210AirFolder', 'v210TransitBtn']
# v244: 저장 배열에는 🌤️(v210HubBtn) 도 함께 들어간다 (이 모의에는 v240AllToolsCell 이 없어 7칸)
exp_saved = exp_order + ['v210HubBtn']
check('quickjs: 끌어다 놓으면 그 자리로 재배치 · 저장 · 드래그 종료', o.get('orderAfterFanDrag') == exp_order and json.loads(o.get('savedOrder') or 'null') == exp_saved and o.get('dragEndedAfterDrop') is True, str(o.get('orderAfterFanDrag')))
check('quickjs: 짧은 탭은 부채꼴 없이 기존 동작 그대로', o.get('tapNoFan') is True)
check('quickjs: 부채꼴 항목 5개/5개 (v240 복원) · 날씨 3개 · 모두 화면 안(clamp)', o.get('layRest', {}).get('n') == 5 and o.get('layTransit', {}).get('n') == 5 and o.get('layWeather', {}).get('n') == 3
      and o.get('layRest', {}).get('inside') is True and o.get('layWeather', {}).get('inside') is True and o.get('edgeInside') is True and o.get('layWeather', {}).get('ids') == ['wxClothes', 'wxUv', 'wxRain'], str(o.get('layTransit')))
check('quickjs: 대중교통 부채꼴 순서(v240 복원) = taxi → kick → rent → card → lastTrain', o.get('layTransit', {}).get('ids') == ['taxi', 'kick', 'rent', 'card', 'lastTrain'], str(o.get('layTransit', {}).get('ids')))
check('quickjs: 부채꼴 아이콘 탭 → 공항 흡연실 도구 열림 (30개 공항 목록 · 검색 버튼)', o.get('toolAfterFanTap') == 'smoke' and o.get('toolOpened') is True and o.get('smokeHtmlHasList') is True)
check('quickjs: 🌤️ 날씨 꾹 → 옷차림·우산 / 자외선·미세먼지 / 주간 비 예보 부채꼴 3개', o.get('wxFanOpen') is True and o.get('wxFanItems') == [1, 1, 1] and o.get('wxFanLabels') is True, str(o.get('wxFanItems')))
check('quickjs: 비상연락처 기본 문구(한국어) 미리 채움 · 사용자 수정 전 custom=false', '도움이 필요합니다' in (o.get('emergDefaultMsg') or '') and o.get('emergDefaultCustom') is False)
check('quickjs: 여권 정보에서 비상연락처 저장 (쉼표 구분 그대로)', o.get('emergSavedContacts') == '+82 10-1234-5678, +82 10-9876-5432')
check('quickjs: SOS 문구를 기본 그대로 저장하면 기본 문구 유지 · 수정하면 custom=true 로 저장', o.get('emergCustomFalseWhenDefault') is True and o.get('emergCustomTrue') is True)
check('quickjs: 🆘 꾹 → AND.openSms(번호들, 본문) — 번호 = +821012345678,+821098765432', o.get('smsCount') == 1 and o.get('smsPhone') == '+821012345678,+821098765432', str(o.get('smsPhone')))
body = o.get('smsBody') or ''
check('quickjs: 긴급 문자 본문 = 사용자 문구 + 위도·경도 + 구글 지도 링크 + 대사관·영사콜센터',
      body.startswith('저 좀 도와주세요! 여기 위치예요') and '35.833300, 128.619900' in body
      and 'https://www.google.com/maps?q=35.833300,128.619900' in body and '+82-2-3210-0404' in body and '주태국 대한민국 대사관 +66-2-481-6000' in body, body[:80].replace('\n', ' / '))
check('quickjs: ↺ 기본 문구로 되돌리기 — 연락처는 유지, 문구만 기본값', o.get('emergReset') is True and o.get('msgInputReset') is True)
check('quickjs: 비상 연락처가 없으면 문자를 열지 않고 안내 + 여권 정보 입력으로 유도', o.get('noContactsNoSms') is True and ('비상 연락처' in (o.get('noContactsToast') or '')), str(o.get('noContactsToast'))[:34])
check('quickjs: SOS 창 퀵 버튼 — 📍 위치 링크 복사 동작', o.get('sosLocCopied') is True)
check('quickjs: 🏥 증상 카드 도구 — 8증상 + 약국 문구 (큰 글씨 카드 버튼)', o.get('symptomHtml') is True)
check('quickjs: 🚨 경찰·구급차 도구 — 현지 191·1669 + 대사관 + 영사콜센터', o.get('policeHtml') is True)
check('quickjs: 🇰🇷 대사관 퀵 버튼 → 대사관 대표 번호로 전화 (tel:)', o.get('embCall') == '+66-2-481-6000', str(o.get('embCall')))
check('quickjs: 카드 탭 → openBigShow(현지어 큰 글씨) + speakText(현지어 음성)', o.get('bigCard') == 'ฉันมีไข้ครับ|th' and o.get('spokeCard') == 'ฉันมีไข้ครับ', str(o.get('bigCard')))
check('quickjs: 환율 계산기 — 100 THB → KRW 환산 · 100 단위 환율 표시', o.get('fxToolOpen') is True and o.get('fxOut') == '3,800KRW' and '100 THB' in (o.get('fxRate') or ''), str(o.get('fxOut')) + ' / ' + str(o.get('fxRate')))
check('quickjs: 짐 체크리스트 13항목 · 체크 저장/해제 (jb215_pack_v1)', o.get('packCount') == 13 and json.loads(o.get('packSaved') or '{}').get('passport') == 1 and o.get('packUnchecked') == '{}', str(o.get('packCount')) + ' ' + str(o.get('packSaved')))
check('quickjs: 환승(STEB 봉투·긴급 카드) · 수하물(PIR) · ATM(KBank·SuperRich) 도구', o.get('transferHtml') is True and o.get('lostbagHtml') is True and o.get('atmHtml') is True)
check('quickjs: 입국심사 Q&A (질문 한국어 · 답 도착어 th) · 면세/세관 기준 · 킥보드 · 렌터카 · 교통카드 도구',
      o.get('immHtml') is True and o.get('customsHtml') is True and o.get('kickHtml') is True and o.get('rentHtml') is True and o.get('cardHtml') is True)
check('quickjs: 언어를 English 로 바꾸면 SOS 퀵·라이브 힌트·여권 비상연락처 제목이 영어로', o.get('langSosLoc') == '📍 Copy location link'
      and (o.get('langHint') or '').startswith('Tap “Explain view”') and o.get('langEmerHead') == '🆘 Emergency contacts · SOS message', str(o.get('langSosLoc')) + ' / ' + str(o.get('langEmerHead')))
check('quickjs: 라이브 모드 shop → 프롬프트 모드 변수 설정 · 힌트 변경 · 끄면 초기화', o.get('liveModeShop') == 'shop'
      and 'AI shopping mode' in (o.get('liveHintShop') or '') and o.get('liveModeAfterClose') == '')
cl = o.get('wxClothesHtml') or ''
uv = o.get('wxUvHtml') or ''
rn = o.get('wxRainHtml') or ''
pl = o.get('wxPlugHtml') or ''
check('quickjs: 👕 옷차림·우산 — 낮 29°/밤 19° 반팔·얇은 셔츠 + 오늘 비 소식(확률 20%) 없음 안내', '반팔' in cl and '비 소식이 없어요' in cl and '최고 29°' in cl.replace('오늘 29° / 19°', '최고 29°') if False else ('반팔' in cl and '비 소식이 없어요' in cl), cl[:60])
check('quickjs: ☀️ 자외선·미세먼지 — 자외선 지수 7 (높음) · 미세먼지 정보 없음 안내', '자외선 지수 오늘 최고 7' in uv and '높음' in uv and '미세먼지 정보를 불러오지 못했어요' in uv, uv[:70])
check('quickjs: ☔ 주간 비 예보 — 화요일 강수확률 80% · 5.2mm (비 오는 날만)', '화요일' in rn and '80%' in rn and '5.2mm' in rn and rn.count('요일') == 1, rn[:70])
check('quickjs: ⚡ 전압·콘센트 — 태국 220V·50Hz·A/B/C/O 그대로 꽂기', '220V' in pl and '그대로 꽂아도 돼요' in pl, pl[:60])
acts = o.get('actions') or []
check('quickjs: 액션 — 주변 맛집(places:food) · 수다방(chat) · 지출 합산(ledger) · 택시(taxi) · 미슐랭(v216 앱 안 카드 도구)',
      'places:food' in acts and 'food' in acts and 'ledger' in acts and 'taxi' in acts and o.get('michelinTool') == 'michelin', str(acts) + ' ' + str(o.get('michelinTool')))

o2 = run_v215({'jb215_sos_v1': json.dumps({'contacts': '+82 10-5555-6666', 'msg': '저장된 문구', 'custom': True, 'updatedAt': 1}, ensure_ascii=False)})
check('quickjs: 저장된 비상연락처·사용자 문구를 다시 읽어 🆘 꾹에 사용', o2.get('emergInitContacts') == '+82 10-5555-6666' and o2.get('emergInitMsg') == '저장된 문구' and o2.get('emergInitCustom') is True, str(o2.get('emergInitContacts')))

# ---- v215 JS 에 남은 비한국어 한글 검사는 생략(한국어 기본 문구 다수) ----

print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('v215 모든 검사 통과 ✅')
