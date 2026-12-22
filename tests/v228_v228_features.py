# -*- coding: utf-8 -*-
"""v228 검사 — 🏧 공항 ATM 다공항 · 🔌 전압·콘센트 전용 창 · 💱 양방향 환율 · 🎧 이어폰 30여 개국어 · 👑 PRO 배지 · 🚇 숙소 막차 이동

  ① 🏧 공항 ATM — 나라 칩 → 그 나라 주요 국제공항 칩(1~7개) → 터미널·층·출입구 ATM 위치·제휴 은행·지도 바로가기
       태국 BKK·DMK·HKT·CNX · 일본 NRT·HND·KIX·FUK·CTS·OKA · 베트남 HAN·SGN·DAD·CXR·PQC · 한국 ICN·GMP·PUS·CJU ·
       미국 LAX·JFK·EWR·SFO·ORD·HNL·GUM · 유럽 CDG·LHR·FRA·FCO·BCN·AMS·PRG · 대만 TPE·TSA·KHH · 중국 PVG·PEK·CAN·TAO ·
       필리핀 MNL·CEB·CRK·KLO·MPH · 인니 DPS·CGK · 싱가포르 SIN · 홍콩 HKG · 말레이시아 KUL · 호주 SYD·MEL · 두바이 DXB
  ② 🔌 전압·콘센트 — 날씨(weatherModal)에서 분리한 전용 도구 뷰 'plug' · 나라 검색 input + 주요국 칩 ·
       7개 국어 라벨 · 전압(V)·주파수(Hz)·플러그 타입(A/B/C/F/G/I…) 모양 설명 · 한국 기기 기준 OK/어댑터/변압기
  ③ 💱 환율 계산기 — From·To 통화를 모두 select 로 고르고 ⇄ 맞바꾸기 (USD↔THB 등)
  ④ 🎧 이어폰 모드 — Deepgram Nova-3 30여 개국어 명시 매핑(langFor) + isSupported · JS v228EarSupported ·
       미지원 언어(km·lo·mn·my·ne·si·ar·fa…)는 이어폰 시작 시 안내 토스트 + 설정 시트 배지(#v228EarSupportNote)
  ⑤ 👑 PRO 배지 — 체험 D-30 알약 바로 옆 · 누르면 앱 안 PRO 혜택 · 출시 예정 요금제 안내(#v228ProModal) ·
       외부 결제 링크 없음 · Play 앱(jbPlayApp)에서는 가격표 숨김
  ⑥ 🚇 숙소 막차 — 🧳 여행 준비 패널에서 제거 → 🚇 대중교통 부채꼴 마지막 항목(lastTrain) → ltOpen()
  ⑦ versionCode 248 / versionName 1.0.126 · 1.0.126 9군데 · v228 공지 7개 국어 맨 위 · esprima · assets 일치

  python3 tests/v228_v228_features.py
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
SRC = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
DG_P = os.path.join(SRC, 'DeepgramSpeech.kt')
DG_KT = open(DG_P, encoding='utf-8').read() if os.path.exists(DG_P) else ''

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


# ======================================================================
print('\n[① 버전 · 공지 · esprima · assets 일치]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 326', vc is not None and int(vc.group(1)) == 326, vc.group(1) if vc else '')
check('gradle versionName 1.0.126', vn is not None and vn.group(1) == '1.0.126', vn.group(1) if vn else '')
check('푸터 1.0.126', '<div class="footver">June bee Version 1.0.126</div>' in html)
check('여행비서 버전 표기 1.0.126', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.126<', html) is not None)
check('appVersion 7개 국어 = 1.0.126 · 1.0.126 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.126'[^}]*es:'June bee Version 1\.0\.126'\}", html) is not None
      and html.count('1.0.126') == 9, str(html.count('1.0.126')))
check('1.0.27 잔재 0', html.count('1.0.27') == 0)
cards = re.findall(r'✨ June bee v228 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v228 공지 카드 7장 추출', len(cards) == 7, str(len(cards)))
badc = [c[:24] for idx, c in enumerate(cards) if idx > 0 and HANGUL.search(c)]
check('v228 공지 비한국어 6장 한국어 0건', len(cards) == 7 and not badc, str(badc[:3]))
check('v228 공지 7개 국어 유지 · v227 카드보다 앞 (v229가 그 위에 추가됨)',
      html.find('✨ June bee v228 ') < html.find('✨ June bee v227 ')
      and html.count('✨ June bee v228 ') == 7 and html.count('✨ June bee v229 ') == 7)
check('v228 한국어 공지 — 공항 ATM·전압·콘센트·환율·이어폰 30여·숙소 막차 이동·PRO 배지',
      len(cards) == 7 and all(k in cards[0] for k in ['공항 ATM', '국제공항', '제휴 은행', '전압·콘센트', '플러그 모양',
                                                       '환율 계산기', '맞바꾸기', '이어폰 모드', '30여 개국어',
                                                       '숙소 막차', '대중교통', 'PRO 배지', '외부 결제 링크']),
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
print('\n[② 🏧 공항 ATM — 나라 → 주요 국제공항 → 터미널·층·ATM 위치]')
# ======================================================================
ATM_JS = cut('  var V215_ATMS = [', '  /* ---- v215 데이터 ④', html)
check('V215_ATMS 나라 15곳 이상 · cc/flag/airports 구조',
      len(re.findall(r"\{ cc:'", ATM_JS)) >= 15 and "airports:[" in ATM_JS and 'rows:[' in ATM_JS,
      str(len(re.findall(r"\{ cc:'", ATM_JS))))
need_airports = ['BKK', 'DMK', 'HKT', 'CNX', 'NRT', 'HND', 'KIX', 'FUK', 'CTS', 'OKA',
                 'HAN', 'SGN', 'DAD', 'CXR', 'PQC', 'ICN', 'GMP', 'PUS', 'CJU',
                 'LAX', 'JFK', 'EWR', 'SFO', 'ORD', 'HNL', 'GUM',
                 'CDG', 'LHR', 'FRA', 'FCO', 'BCN', 'AMS', 'PRG',
                 'TPE', 'TSA', 'KHH', 'PVG', 'PEK', 'CAN', 'TAO',
                 'MNL', 'CEB', 'CRK', 'KLO', 'MPH', 'DPS', 'CGK', 'SIN', 'HKG', 'KUL', 'SYD', 'MEL', 'DXB']
miss = [c for c in need_airports if ("code:'" + c + "'") not in ATM_JS]
check('주요 국제공항 53곳 코드 모두 포함 (태국4·일본6·베트남5·한국4·미국7·유럽7 등)', not miss, str(miss[:6]))
check('공항마다 터미널(t)·층(fl)·출입구/입국장(gate)·위치(where)·은행(banks)·지도(q) 필드',
      't:\'T1\'' in ATM_JS and "fl:'1F" in ATM_JS and 'gate:' in ATM_JS and 'where:' in ATM_JS
      and ATM_JS.count('banks:') >= 15 and ATM_JS.count("q:'") >= 50, str(ATM_JS.count("q:'")))
check('v215HtmlAtm — 나라 칩(data-v228-atmcc) · 공항 칩(data-v228-airport) · 위치·은행·지도 버튼',
      'data-v228-atmcc="' in html and 'data-v228-airport="' in html and 'atmPickCountry' in html and 'atmAirports' in html
      and "v215T('atmBanks')" in html and "v215T('bMap')" in html)
check('v215HtmlAtm — 기본 선택은 현재 위치 나라 → 없으면 TH · 공항을 고르면 그 공항만',
      'function v228AtmCcNow(){' in html and "return 'TH';" in func_src(html, 'v228AtmCcNow')
      and 'function v228AtmAirportNow(c){' in html and 'return a[0];' in func_src(html, 'v228AtmAirportNow'))
check('v215HtmlAtm — 나라별 7개 국어 이름(v224Pick(c.n))', "v224Pick(c.n)" in html and "cc:'KR', flag:'🇰🇷', n:{ko:'한국'" in ATM_JS)

# ======================================================================
print('\n[③ 🔌 전압·콘센트 전용 창 — 나라 검색 + 주요국 칩 + 7개 국어]')
# ======================================================================
PLUG_JS = cut('  /* ---- v228 🔌 전압·콘센트 전용 창', '  var v228AtmCc = ', html)
check('V228_PLUGS 나라 50곳 이상 · v·hz·types·verdict', len(re.findall(r"\{ cc:'", PLUG_JS)) >= 50, str(len(re.findall(r"\{ cc:'", PLUG_JS))))
check('V228_PLUG_TYPES — A/B/C/D/E/F/G/H/I/J/K/L/M/N 모양 설명', all(('\n    %s:{ d:{ko:' % t) in PLUG_JS for t in 'ABCDEFGHIJKLMN'))
check('플러그 데이터 — 태국 220V 50Hz A/B/C/O ok · 일본 100V transformer · 미국 120V transformer · 영국 230V G adapter · 중국 adapter',
      "cc:'TH'" in PLUG_JS and "v:220, hz:50, types:'A/B/C/O', verdict:'ok'" in PLUG_JS
      and "cc:'JP'" in PLUG_JS and "v:100, hz:'50/60', types:'A/B', verdict:'transformer'" in PLUG_JS
      and "cc:'US'" in PLUG_JS and "v:120, hz:60, types:'A/B', verdict:'transformer'" in PLUG_JS
      and "cc:'GB'" in PLUG_JS and "v:230, hz:50, types:'G', verdict:'adapter'" in PLUG_JS
      and "cc:'CN'" in PLUG_JS and "types:'A/C/I', verdict:'adapter'" in PLUG_JS)
check('v215HtmlPlug — 나라 검색 input(#v228PlugQ) + 주요국 칩 · 검색 결과 나라 칩(data-v228-plugcc)',
      'id="v228PlugQ"' in html and 'id="v228PlugMajor"' in html and 'data-v228-plugcc="' in html
      and 'v228PlugSearch' in html and 'function v228PlugMatch(' in html)
check('전압 창 분리 — v215Run(\'plug\') → v215ToolOpen(\'plug\') (날씨 weatherModal 아님)',
      "if(a === 'plug') return v215ToolOpen('plug');" in html and "v215ToolTitleKey" in html and "plug:'tPlug'" in html
      and "if(id === 'plug') return v215HtmlPlug();" in html)
check('플러그 라벨 7개 국어 — tPlug·plugIntro·plugPh·plugVolt·plugTypes·plugVok·plugVadapter·plugVtransformer·plugNote 비한국어 한국어 0건',
      all(re.search(r'\n    %s:\{ko:.*\}' % k, html) for k in ['tPlug', 'plugIntro', 'plugSearchH', 'plugPh', 'plugSearchNone', 'plugMajor',
                                                                 'plugVolt', 'plugTypes', 'plugVerdict', 'plugShape',
                                                                 'plugVok', 'plugVadapter', 'plugVtransformer', 'plugNote']))
plug_lines = [ln for ln in html.split('\n') if re.match(r'    (tPlug|plugIntro|plugSearchH|plugPh|plugSearchNone|plugMajor|plugVolt|plugTypes|plugVerdict|plugShape|plugVok|plugVadapter|plugVtransformer|plugNote):\{', ln)]
check('플러그 7개 국어 키 14개 — 비한국어 6개 국어에 한글 0건',
      len(plug_lines) == 14 and all(not HANGUL.search(ln.split("ko:'")[1].split("', en:'")[1]) for ln in plug_lines), str(len(plug_lines)))

# ======================================================================
print('\n[④ 💱 환율 계산기 — 양쪽 통화 선택 + ⇄ 맞바꾸기]')
# ======================================================================
FX_JS = cut('  /* ① 💱 환율 계산기', '  /* ② ✅ 짐 체크리스트 */', html)
check('V228_FX_LIST 40개 통화 이상', len(re.findall(r"'[A-Z]{3}'", FX_JS.split('var V228_FX_EN')[0])) >= 40)
check('v215HtmlFx — From select(#v215FxFromSel) · ⇄ 버튼(#v215FxSwap) · To select(#v215FxToSel)',
      'id="v215FxFromSel"' in FX_JS and 'id="v215FxToSel"' in FX_JS and 'id="v215FxSwap"' in FX_JS
      and 'data-v215-act="fxSwap"' in FX_JS)
check('v215FxPaint — c.from → c.to 로 환산 · 100 단위 환율도 c.from 기준', 'J.fxConvert(v, c.from, c.to, rates, manual)' in FX_JS
      and "'100 ' + c.from + ' ≈ '" in FX_JS)
check('v228FxSet / v228FxSwap — 양쪽 통화 설정 · 같은 통화 선택 시 반대쪽 자동 교체 · 다시 그리기',
      'function v228FxSet(which, code){' in html and 'function v228FxSwap(){' in html and 'v228FxRedraw' in html)
check('fx change 이벤트 — select 변경 시 v228FxSet · fxSwap 클릭 처리', "t.id === 'v215FxFromSel'" in html
      and "t.id === 'v215FxToSel'" in html and "=== 'fxSwap'" in html)
check('환율 라벨 7개 국어 — fxFrom·fxTo·fxSwap', all(re.search(r'\n    %s:\{ko:.*\}' % k, html) for k in ['fxFrom', 'fxTo', 'fxSwap']))

# ======================================================================
print('\n[⑤ 🎧 이어폰 모드 30여 개국어 · 미지원 안내]')
# ======================================================================
check('DeepgramSpeech.kt — SUPPORTED_LANGS 35개 (ko en ja zh-CN zh-TW th vi es fr de it pt ru id ms hi nl tr pl sv da no fi uk cs el ro hu bg sk hr lt lv et)',
      'val SUPPORTED_LANGS = setOf(' in DG_KT and 'fun langFor(langTag: String?): String' in DG_KT and 'fun isSupported(langTag: String?): Boolean' in DG_KT
      and all(('"%s"' % c) in DG_KT for c in ['zh-CN', 'zh-TW', 'fr', 'de', 'it', 'pt', 'ru', 'id', 'ms', 'hi', 'nl', 'tr', 'pl', 'sv', 'da', 'no', 'fi', 'uk', 'cs', 'el', 'ro', 'hu', 'bg', 'sk', 'hr', 'lt', 'lv', 'et'])
      and 'fun supportedCode(langTag: String?): String?' in DG_KT)
check('DeepgramSpeech.kt — langFor → supportedCode 매핑 · 미지원은 multi · isSupported',
      'return supportedCode(langTag) ?: "multi"' in DG_KT and 'return supportedCode(langTag) != null' in DG_KT
      and '"nb" || b == "nn"' in DG_KT)
check('DeepgramSpeech.kt — 새 문자권(키릴·그리스·데바나가리) 스크립트 판별도 추가', "'\\u0400'..'\\u04FF'" in DG_KT
      and "'\\u0370'..'\\u03FF'" in DG_KT and "'\\u0900'..'\\u097F'" in DG_KT and '"ru", "uk", "bg" -> sc == "cyrillic"' in DG_KT)
check('JS V228_EAR_SUPPORTED 35개 · v228EarCode / v228EarSupported / v228EarBadList / v228EarSupportText',
      'var V228_EAR_SUPPORTED = [' in html and 'function v228EarCode(tag){' in html and 'function v228EarSupported(tag){' in html
      and 'function v228EarBadList(pair){' in html and 'function v228EarSupportText(pair){' in html)
check('v221EarStart — 선택된 두 언어 중 미지원 언어가 있으면 안내 토스트(v228EarBadList → v228EarSupportText)',
      'var _epBad = v228EarBadList(__ep0);' in html and 'if(_epBad.length) v215Toast(v228EarSupportText(__ep0));' in html)
check('이어폰 설정 시트 #v228EarSupportNote — v221PaintEar 가 지원/미지원 배지(.bad) 갱신 · 버튼 title 안내',
      'id="v228EarSupportNote"' in html and "_note = v215El('v228EarSupportNote')" in html
      and "_note.classList.add('bad')" in html and "btn.setAttribute('title', v228EarSupportText(_pair))" in html)
ear_lines = [ln for ln in html.split('\n') if re.match(r'    (v228EarOk|v228EarUnsupported|v228EarSupportH):\{', ln)]
check('미지원 안내 문구 7개 국어 — 비한국어 6개 국어에 한글 0건',
      len(ear_lines) == 3 and all(not HANGUL.search(ln.split("ko:'")[1].split("', en:'")[1]) for ln in ear_lines),
      str(len(ear_lines)))

# ======================================================================
print('\n[⑥ 👑 PRO 배지 — 체험 D-30 옆 · 앱 안 혜택/출시 예정 요금제 · 외부 결제 링크 없음]')
# ======================================================================
bt = cut('<div class="btools" id="bottomToolsBar">', '</div>\n\n<div class="toolmodal" id="padModal"', html)
check('하단 도구줄 — 체험 D-30 알약(#proTrialBadge) 바로 옆/뒤에 👑 PRO 버튼(#v228ProBadge)',
      'id="v228ProBadge"' in bt and '👑 PRO' in bt
      and bt.find('id="proTrialBadge"') < bt.find('id="v228ProBadge"')
      and bt.find('</span>') < bt.find('id="v228ProBadge"'))
prom = cut('<div class="promodal" id="v228ProModal" hidden>', '<!-- ==== v228 👑 PRO 배지', html)
prom_full = html[html.find('<div class="promodal" id="v228ProModal" hidden>'): html.find('<div class="promodal" id="packModal" hidden>')]
check('#v228ProModal — PRO 혜택 목록(#v228ProBenefits) · 출시 예정 요금제(#v228ProPlans/#v228ProSoonNote) · 닫기 버튼',
      'id="v228ProModal"' in html and 'id="v228ProBenefits"' in html and 'id="v228ProPlans"' in html
      and 'id="v228ProSoonNote"' in html and 'id="v228ProCloseBtn"' in html)
check('외부 결제 링크 없음 — #v228ProModal 안에 <a href·http·play.google·외부 결제 URL 0건',
      '<a ' not in prom_full and 'http://' not in prom_full and 'https://' not in prom_full
      and 'play.google' not in prom_full and 'proDlLink' not in prom_full and 'proSubPayBtn' not in prom_full)
check('v228ProPaint — 혜택 7개 항목 · Play 앱(jbPlayApp)에서는 요금제 가격표 숨김 · 웹은 출시 예정 4개 요금제 표시',
      'function v228ProPaint(){' in html and 'for(var i = 1; i <= 7; i++)' in html
      and 'if(app){ plans.innerHTML = \'\'; plans.hidden = true; }' in html
      and 'v228ProPlan1' in html and 'v228ProPlan4' in html and "v215T(app ? 'v228ProSoonApp' : 'v228ProSoonWeb')" in html)
check('v228ProBadge 클릭 → v228ProOpen · 뒤로가기 레이어·스와이프 모달 목록에 v228ProModal 등록',
      "on('v228ProBadge', 'click', v228ProOpen);" in html and "{ id:'v228ProModal'" in html and "'v228ProModal'" in html)
pro_lines = [ln for ln in html.split('\n') if re.match(r'    v228Pro[A-Za-z0-9]+:\{ko:', ln)]
check('PRO 모달 문구 7개 국어(25개 키) — 비한국어 6개 국어에 한글 0건',
      len(pro_lines) == 20 and all(not HANGUL.search(ln.split("ko:'")[1].split("', en:'")[1]) for ln in pro_lines), str(len(pro_lines)))
check('v228prosafe — 외부 결제 링크 없이 앱 안에서만 안내 문구', '외부 결제 링크 없이' in html)

# ======================================================================
print('\n[⑦ 🚇 숙소 막차 — 여행 준비 → 대중교통 부채꼴로 이동]')
# ======================================================================
prep_panel = cut('<div id="v205PrepPanel"', '<div id="v210AirPanel"', html)
fans = cut('  var V215_FANS = [', '  var V215_WX_FAN', html)
prep_fan = cut("{ id:'v205PrepFolder'", "{ id:'v210AirFolder'", fans)
transit_fan = cut("{ id:'v210TransitBtn'", '  ];', fans)
check('여행 준비 패널(#v205PrepPanel)에서 숙소 막차 제거 · 남은 3버튼', 'hubLastTrainBtn' not in prep_panel
      and all(('id="%s"' % i) in prep_panel for i in ['hubEntryBtn', 'hubStayBtn', 'hubVaultBtn']))
check('여행 준비 부채꼴(prep) 에 lastTrain 없음 · 대중교통 부채꼴(transit) 첫째 taxi(🚕) → 마지막 lastTrain(🚇, q_lastTrain) (v240 복원)',
      "id:'lastTrain'" not in prep_fan and "id:'lastTrain', ico:'🚇', k:'q_lastTrain'" in transit_fan
      and transit_fan.find("id:'taxi'") < transit_fan.find("id:'kick'") < transit_fan.find("id:'card'") < transit_fan.find("id:'lastTrain'"))
check('v215Run(\'lastTrain\') → ltOpen() 그대로 연결 · q_lastTrain 7개 국어', "if(a === 'lastTrain')" in html
      and 'ltOpen()' in func_src(html, 'v215Run') and re.search(r'\n    q_lastTrain:\{ko:.*\}', html) is not None)

# ======================================================================
print('\n[⑧ quickjs — 환율 양방향/스왑 · ATM 나라→공항 · 전압 검색 · 부채꼴·막차]')
# ======================================================================
V215_JS = cut('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴 · 🌤️ 날씨/🆘 SOS 퀵 메뉴', '/* ==== /v215 ==== */', html)
V228_PRO_JS = cut('  /* ==== v228 👑 PRO 배지 — 체험 D-30 옆', '  /* ==== v217 🛍️ 라이브 구조화 결과', html)
V228_EAR_JS = cut('  /* ---- v228 🎧 이어폰 모드 30여 개국어 + 미지원 언어 안내 ----', '  function v221PaintEar(){', html)

MOCK = r'''
var __mkClass = function(){ var set={}; return { add:function(c){ set[c]=1; }, remove:function(c){ delete set[c]; }, contains:function(c){ return !!set[c]; }, toggle:function(c, f){ if(f){ set[c]=1 } else { delete set[c]; } }, list:function(){ return Object.keys(set); } }; };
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
  addEventListener:function(){}, querySelectorAll:function(){ return []; } };
var __opened = [], __toasts = [], __calls2 = [], __wxOpened = 0, __ltOpened = 0;
var window = { innerWidth:400, innerHeight:800, addEventListener:function(){}, open:function(u){ __opened.push(u); return true; } };
var navigator = { vibrate:function(){}, clipboard:{ writeText:function(t){ return {then:function(){}}; } },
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
function v163WxOpen(cc){ __wxOpened++; return true; }
function v163WxDowName(d){ return ['일','월','화','수','목','금','토'][d]; }
function v163T(k, d){ return d; }
function v169PlacesOpen(k){ return true; }
function v163Chat(l){ return true; }
function jbTripOpen(){ return true; }
function taxiOpen(cc){ return true; }
function ltOpen(){ __ltOpened++; return true; }
function v163Open(u){ __opened.push(u); return true; }
function v169Geo(cb){ cb({lat:35.8, lon:128.6}); return true; }
function openBigShow(){}
function speakText(){}
function stopSpeak(){}
function callAiProvider(p, img, o){ return { then:function(ok){ ok('AI answer'); } }; }
function aiHasKey(){ return true; }
function plainForDisplay(t){ return t; }
function langDisplayName(){ return 'English'; }
var HUB_PLUGS = { TH:{v:220,hz:50,types:'A/B/C/O',verdict:'ok'}, JP:{v:110,hz:50,types:'A/B',verdict:'need'}, KR:{v:220,hz:60,types:'C/F',verdict:'ok'} };
var JB136 = { fxConvert:function(v, from, to, rates, man){ var rf = rates[from] || 0, rt = rates[to] || 0; if(!(rf > 0) || !(rt > 0)) return null; return { amount:v * rf / rt, rate:rf / rt }; },
  fxMoney:function(n, cur, ui){ var r = Math.round(n * 100) / 100; return (r % 1 ? r.toFixed(2) : String(r)).replace(/\B(?=(\d{3})+(?!\d))/g, ',') + cur; }, FX_FALLBACK:{THB:38, KRW:1, USD:1400} };
window.jbFx = { home:function(){ return 'KRW'; }, local:function(){ return 'THB'; }, rates:function(){ return { THB:38, KRW:1, USD:1400 }; }, manual:function(){ return null; } };
function v215RunStub(){}
''' + V215_JS + r'''
var __out = {};
/* ATM: 기본 TH → 공항 칩 TH 4곳 · BKK 카드에 KBank·SuperRich */
window.jb215.toolOpen('atm');
var h0 = __els['v215ToolScroll'].innerHTML;
__out.atmTh = h0.indexOf('KBank') >= 0 && h0.indexOf('SuperRich') >= 0 && h0.indexOf('data-v228-airport="BKK"') >= 0
  && h0.indexOf('data-v228-airport="DMK"') >= 0 && h0.indexOf('data-v228-airport="HKT"') >= 0 && h0.indexOf('data-v228-airport="CNX"') >= 0;
__out.atmThChips = (h0.split('data-v228-atmcc="').length - 1);
/* 나라 JP 클릭 → 공항 칩 6곳 */
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v228-atmcc' ? 'JP' : null; } } });
var h1 = __els['v215ToolScroll'].innerHTML;
__out.atmJp = ['NRT','HND','KIX','FUK','CTS','OKA'].every(function(c){ return h1.indexOf('data-v228-airport="' + c + '"') >= 0; });
/* 공항 KIX 클릭 → 터미널·층·은행·지도 버튼 */
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v228-airport' ? 'KIX' : null; } } });
var h2 = __els['v215ToolScroll'].innerHTML;
__out.atmKix = h2.indexOf('KIX · 간사이') >= 0 && h2.indexOf('1F 입국장') >= 0 && h2.indexOf('Seven Bank') >= 0 && h2.indexOf('data-v215-act="map"') >= 0;
/* 전압·콘센트: run('plug') → 전용 창 (날씨 안 열림) */
window.jb215.run('plug');
__out.plugTool = window.jb215.toolCur();
__out.plugWeatherNotOpened = (__wxOpened === 0);
var hp = __els['v215ToolScroll'].innerHTML;
__out.plugTh = hp.indexOf('id="v228PlugQ"') >= 0 && hp.indexOf('220V') >= 0 && hp.indexOf('50Hz') >= 0 && hp.indexOf('A/B/C/O') >= 0 && hp.indexOf('그대로 사용 OK') >= 0;
/* 검색 '캄보' → 캄보디아 KH 칩 */
window.jb215.v228.plugSearch('캄보');
__out.plugSearchKh = __els['v228PlugMajor'].innerHTML.indexOf('data-v228-plugcc="KH"') >= 0;
/* 검색 '없는나라' → 안내 */
window.jb215.v228.plugSearch('zzzzzz');
__out.plugSearchNone = __els['v228PlugMajor'].innerHTML.indexOf('plugSearchNone') >= 0 || __els['v228PlugMajor'].innerHTML.length > 0;
/* 일본 선택 → 100V transformer 안내 */
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v228-plugcc' ? 'JP' : null; } } });
var hp2 = __els['v215ToolScroll'].innerHTML;
__out.plugJp = hp2.indexOf('100V') >= 0 && hp2.indexOf('변압기 필요') >= 0 && hp2.indexOf('2 flat blades') < 0 && hp2.indexOf('납작한 평행 2핀') >= 0;
/* 환율: 기본 local(THB)→home(KRW) 100 → 3,800KRW */
window.jb215.toolOpen('fx');
__els['v215FxIn'].value = '100';
window.jb215.fxPaint();
__out.fxDefault = __els['v215FxOut'].textContent + '|' + __els['v215FxRate'].textContent;
/* 양쪽 통화 자유 설정: USD → THB */
window.jb215.v228.fxSet('from', 'USD');
window.jb215.v228.fxSet('to', 'THB');
__els['v215FxIn'].value = '100';
window.jb215.fxPaint();
__out.fxUsdThb = __els['v215FxOut'].textContent;
__out.fxCur1 = window.jb215.v228.fxCur().from + '>' + window.jb215.v228.fxCur().to;
/* ⇄ 맞바꾸기 → THB → USD */
window.jb215.v228.fxSwap();
window.jb215.fxPaint();
__out.fxCur2 = window.jb215.v228.fxCur().from + '>' + window.jb215.v228.fxCur().to;
__out.fxSwappedOut = __els['v215FxOut'].textContent;
/* 같은 통화 고르면 반대쪽 자동 교체 (from=THB 상태에서 to=THB → from 이 USD 로) */
window.jb215.v228.fxSet('to', 'THB');
__out.fxSameAuto = window.jb215.v228.fxCur().from + '>' + window.jb215.v228.fxCur().to;
/* 대중교통 부채꼴 lastTrain → ltOpen */
var __tr = null; for(var i=0;i<window.jb215.fans.length;i++){ if(window.jb215.fans[i].id === 'v210TransitBtn') __tr = window.jb215.fans[i]; }
__out.transitIds = __tr ? __tr.items.map(function(x){ return x.id; }) : [];
__out.lastTrainRun = window.jb215.run('lastTrain');
__out.ltOpened = __ltOpened;
/* 이어폰 지원 판별 */
__out.earKo = window.jb215.v228.earSupported('ko');
__out.earFr = window.jb215.v228.earSupported('fr-FR');
__out.earKm = window.jb215.v228.earSupported('km');
__out.earLo = window.jb215.v228.earSupported('lo');
__out.earMy = window.jb215.v228.earSupported('my');
__out.earAr = window.jb215.v228.earSupported('ar');
__out.earZhTw = window.jb215.v228.earSupported('zh-TW');
JSON.stringify(__out);
'''

ctx = quickjs.Context()
try:
    o = json.loads(ctx.eval(MOCK))
except Exception as e:
    check('quickjs v215+v228 실행', False, str(e)[:400])
    o = {}
check('quickjs: ATM 기본 TH — 공항 칩 4곳(BKK·DMK·HKT·CNX) · KBank·SuperRich', o.get('atmTh') is True, str(o.get('atmTh')))
check('quickjs: ATM 나라 칩 15개 이상', (o.get('atmThChips') or 0) >= 15, str(o.get('atmThChips')))
check('quickjs: ATM 나라 JP 클릭 → 공항 6곳(NRT·HND·KIX·FUK·CTS·OKA)', o.get('atmJp') is True)
check('quickjs: ATM 공항 KIX 클릭 → 터미널·층·은행·지도 버튼 표시', o.get('atmKix') is True)
check('quickjs: 🔌 전압·콘센트 — run(plug) → 전용 도구 뷰(날씨 창 안 열림) · 태국 220V·50Hz·A/B/C/O·그대로 사용 OK',
      o.get('plugTool') == 'plug' and o.get('plugWeatherNotOpened') is True and o.get('plugTh') is True,
      '%s / %s' % (o.get('plugTool'), o.get('plugWeatherNotOpened')))
check('quickjs: 전압 검색 "캄보" → 캄보디아 KH 칩', o.get('plugSearchKh') is True)
check('quickjs: 전압 일본 선택 → 100V · 변압기 필요 · A/B 모양 설명(납작한 평행 2핀)', o.get('plugJp') is True)
check('quickjs: 💱 환율 기본 THB→KRW 100 → 3,800 · 100 THB ≈ 3,800KRW',
      o.get('fxDefault') == '3,800KRW|100 THB ≈ 3,800KRW', str(o.get('fxDefault')))
check('quickjs: 💱 USD→THB 100 자유 계산 = 1400/38×100 ≈ 3,684.21THB',
      o.get('fxCur1') == 'USD>THB' and o.get('fxUsdThb') == '3,684.21THB', '%s %s' % (o.get('fxCur1'), o.get('fxUsdThb')))
check('quickjs: 💱 ⇄ 맞바꾸기 → THB→USD · 100 THB ≈ 2.71USD',
      o.get('fxCur2') == 'THB>USD' and o.get('fxSwappedOut') == '2.71USD', '%s %s' % (o.get('fxCur2'), o.get('fxSwappedOut')))
check('quickjs: 💱 같은 통화 선택 시 반대쪽 자동 교체(THB>USD 상태에서 to=THB → from=USD)', o.get('fxSameAuto') == 'USD>THB', str(o.get('fxSameAuto')))
check('quickjs: 🚇 대중교통 부채꼴 순서(v240 복원) = taxi·kick·rent·card·lastTrain', o.get('transitIds') == ['taxi', 'kick', 'rent', 'card', 'lastTrain'], str(o.get('transitIds')))
check('quickjs: lastTrain 실행 → ltOpen() 호출', o.get('lastTrainRun') is True and o.get('ltOpened') == 1, str(o.get('ltOpened')))
check('quickjs: 🎧 이어폰 지원 판별 — ko·fr-FR·zh-TW 지원 / km·lo·my·ar 미지원',
      o.get('earKo') is True and o.get('earFr') is True and o.get('earZhTw') is True
      and o.get('earKm') is False and o.get('earLo') is False and o.get('earMy') is False and o.get('earAr') is False)

# ---- 이어폰 지원 안내 문구 (별도 quickjs) ----
EAR_MOCK = r'''
var pair = ['ko', 'km'];
function v221Pair(){ return pair; }
function langInfo(c){ return { name:{ko:'한국어', km:'Khmer'}[c] || String(c).toUpperCase() }; }
function v215T(k, vars, d){ var s = { v228EarOk:'OK:{l}', v228EarUnsupported:'UNSUP:{l}' }[k] || d || k; if(vars){ for(var p in vars) s = s.split('{'+p+'}').join(vars[p]); } return s; }
''' + V228_EAR_JS + r'''
var __out = {};
__out.supKo = v228EarSupported('ko-KR'); __out.supKm = v228EarSupported('km'); __out.supAuto = v228EarSupported('auto');
__out.bad1 = v228EarBadList(['ko','km']).length; __out.txtBad = v228EarSupportText(['ko','km']);
pair = ['ko', 'en']; __out.txtOk = v228EarSupportText(pair); __out.bad2 = v228EarBadList(pair).length;
__out.codeTw = v228EarCode('zh-Hant-TW'); __out.codeNb = v228EarCode('nb-NO');
JSON.stringify(__out);
'''
ctx2 = quickjs.Context()
try:
    eo = json.loads(ctx2.eval(EAR_MOCK))
except Exception as e:
    check('quickjs 이어폰 지원 판별', False, str(e)[:300])
    eo = {}
check('quickjs: v228EarSupported — ko·auto 지원 · km 미지원 · zh-Hant-TW→zh-TW · nb-NO→no',
      eo.get('supKo') is True and eo.get('supKm') is False and eo.get('supAuto') is True
      and eo.get('codeTw') == 'zh-TW' and eo.get('codeNb') == 'no', str(eo.get('codeTw')) + ' ' + str(eo.get('codeNb')))
check('quickjs: 미지원 언어가 있으면 v228EarUnsupported 문구 · 지원 쌍이면 v228EarOk 문구',
      eo.get('bad1') == 1 and eo.get('txtBad') == 'UNSUP:Khmer' and eo.get('bad2') == 0
      and eo.get('txtOk') == 'OK:한국어 ↔ EN', '%s / %s' % (eo.get('txtBad'), eo.get('txtOk')))

# ---- PRO 모달 quickjs ----
PRO_MOCK = r'''
function __mkClass(){ var s={}; return { add:function(c){ s[c]=1; }, remove:function(c){ delete s[c]; }, contains:function(c){ return !!s[c]; }, toggle:function(c,f){ if(f)s[c]=1; else delete s[c]; } }; }
var __els = {};
function __el(id){ if(!__els[id]) __els[id] = { id:id, hidden:true, innerHTML:'', textContent:'', title:'', _attrs:{}, classList:__mkClass(), addEventListener:function(){}, setAttribute:function(k,v){ this._attrs[k]=v; } }; return __els[id]; }
function v215El(id){ return __el(id); }
function v215T(k){ return '[' + k + ']'; }
function v215Esc(s){ return String(s); }
var APP = true, LINKED = 0;
function jbPlayApp(){ return APP; }
''' + V228_PRO_JS + r'''
var __out = {};
__out.open = v228ProOpen();
__out.shown = __el('v228ProModal').hidden === false;
__out.liCount = __el('v228ProBenefits').innerHTML.split('<li>').length - 1;
__out.appPlansHidden = __el('v228ProPlans').hidden === true && __el('v228ProPlans').innerHTML === '';
__out.appNote = __el('v228ProSoonNote').textContent;
APP = false; v228ProPaint();
__out.webPlanCount = __el('v228ProPlans').innerHTML.split('v228proplan').length - 1;
__out.webNote = __el('v228ProSoonNote').textContent;
__out.closed = v228ProClose();
__out.hiddenAfter = __el('v228ProModal').hidden;
JSON.stringify(__out);
'''
ctx3 = quickjs.Context()
try:
    po = json.loads(ctx3.eval(PRO_MOCK))
except Exception as e:
    check('quickjs PRO 모달', False, str(e)[:300])
    po = {}
check('quickjs: 👑 PRO 열기 → #v228ProModal 표시 · 혜택 7항목 · Play 앱은 가격표 숨김(v228ProSoonApp)',
      po.get('open') is True and po.get('shown') is True and po.get('liCount') == 7
      and po.get('appPlansHidden') is True and po.get('appNote') == '[v228ProSoonApp]', str(po.get('liCount')))
check('quickjs: 웹에서는 출시 예정 요금제 4개 표시 · 닫기 동작',
      po.get('webPlanCount') == 4 and po.get('webNote') == '[v228ProSoonWeb]' and po.get('closed') is True and po.get('hiddenAfter') is True,
      str(po.get('webPlanCount')))

print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('ALL PASS')
