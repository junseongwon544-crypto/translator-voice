# -*- coding: utf-8 -*-
"""v217 검사 — 🎥 라이브 HUD 개편 · 🛍️/🏷️ 구조화 결과(환산·신호등·링크 열기) · 🧾 택스 리펀드(공항별 세관·환급)
   · 📱 설치된 앱 우선 연결(MainActivity) · 💳 나라별 결제·교통 앱 바로가기 · 💸 항공권 싼 시기 · 🛂 까다로운 입국 대비

  · 라이브 HUD: 타이핑 입력칸(#liveFullAskRow)과 ✕ 끄기(#liveFullCloseBtn) 숨김(CSS) · 스와이프/뒤로가기로 닫힘(v215LiveBackClose → stopAiLive + 모드 초기화)
  · 모드 칩 선택 → 아이콘 위 #v217LiveToast 반투명 안내가 4.5초 뒤 스르륵 사라짐
  · 🛍️ AI 쇼핑 · 🏷️ 가격·면세: AI JSON 구조화 → 유저 언어 통화(krw/usd/jpy/thb/cny/vnd/eur) 환산,
    🔴🟡🟢 신호등 배지, 투명 '링크 열기' 글씨 버튼 → 탭할 때만 유저 언어별 국민 쇼핑몰 2곳 검색 링크
  · 🧾 택스 리펀드: 국가(가격표 통화 기준 우선)별 면세 최소 구매 금액 + 3단계 + 주요 공항 세관·환급 카운터(ICN T1/T2·BKK·NRT·HND·KIX·CDG·SIN·TPE·LHR)
  · 📱 MainActivity openExternalUrl: FLAG_ACTIVITY_REQUIRE_NON_BROWSER(API 30+) / PackageManager(API 24~29) → 전용 앱 우선, 실패 시 기본 브라우저 폴백
  · 💳 v215HtmlCard: 나라별 결제·교통 앱(태국 GLN·Grab·트래블월렛 / 일본 모바일 Suica·PayPay·Google Maps / 한국 삼성페이·카카오페이·카카오T / 미국·유럽 Uber·Google Wallet)
  · 💸 🛫 공항 부채꼴 5번째 항공권 싼 시기 · 🛂 🪪 입국심사 부채꼴 4번째 까다로운 입국 대비(ESTA·K-ETA·태국·호주)
  · 5개 부채꼴 겹침 없음(간격·각도·반지름 탐색 + 밀어내기) · versionCode 248 / versionName 1.0.112 · v217 공지 7개 국어 · 7개 국어 한글 0건

  python3 tests/v217_live_shopping_apps_entry.py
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
MAIN_KT_PATH = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'MainActivity.kt')
MAIN_KT = open(MAIN_KT_PATH, encoding='utf-8').read() if os.path.exists(MAIN_KT_PATH) else ''

NONKO = ['en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-74s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-74s %s' % (name, detail))


def cut(a, b, src):
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i)
    return src[i:j] if j >= 0 else src[i:]


def block(a, b, src=None):
    src = html if src is None else src
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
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


print('v217 검사 —', path)

# ======================================================================
print('\n[① 버전 · 파일 · 문법 · 공지]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 312', vc is not None and int(vc.group(1)) == 312, vc.group(1) if vc else '')
check('gradle versionName 1.0.112', vn is not None and vn.group(1) == '1.0.112', vn.group(1) if vn else '')
check('푸터 1.0.112', '<div class="footver">June bee Version 1.0.112</div>' in html)
check('여행비서 버전 표기 1.0.112', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.112<', html) is not None)
check('appVersion 7개 국어 = 1.0.112',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.112'[^}]*es:'June bee Version 1\.0\.112'\}", html) is not None)
check('1.0.112 는 9군데 (푸터·여행비서·appVersion 7개)', html.count('1.0.112') == 9, str(html.count('1.0.112')))
check('v217 공지 카드 7개 국어', html.count('✨ June bee v217 ') == 7, str(html.count('✨ June bee v217 ')))
cards = re.findall(r'✨ June bee v217 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v217 공지 카드 7장 추출', len(cards) == 7, str(len(cards)))
badc = [c[:24] for idx, c in enumerate(cards) if idx > 0 and HANGUL.search(c)]
check('v217 공지 비한국어 6장 한국어 0건', len(cards) == 7 and not badc, str(badc[:3]))
check('v217 공지가 각 언어 v218 카드 바로 뒤(v216 카드보다 앞) · 한국어 안내에 라이브 HUD·신호등·택스 리펀드·설치된 앱·항공권 싼 시기·까다로운 입국',
      html.find('✨ June bee v217 ') < html.find('✨ June bee v216 ')
      and html.count('✨ June bee v217 ') == 7
      and len(cards) == 7 and all(k in cards[0] for k in ['라이브 HUD', '신호등', '택스 리펀드', '설치된 앱', '항공권 싼 시기', '까다로운 입국']))
check('v217 공지 비한국어에 Live/refund/Open links/Airport/immigration 문구', all(
      any(k in cards[i] for k in ks) for i, ks in [(1, ['Live HUD', 'tax refund', 'Open links', 'installed apps']),
                                                   (2, ['ライブHUD', 'タックスリファンド', 'リンクを開く', '入っているアプリ']),
                                                   (3, ['直播HUD', '退税', '打开链接', '已安装应用']),
                                                   (4, ['HUD ไลฟ์', 'คืนภาษี', 'เปิดลิงก์', 'ติดตั้งก่อน']),
                                                   (5, ['HUD Live', 'hoàn thuế', 'Mở liên kết', 'đã cài']),
                                                   (6, ['HUD en vivo', 'devolución', 'Abrir enlaces', 'app instalada'])]))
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
print('\n[② 🎥 라이브 HUD — 입력칸·끄기 숨김 · 모드 안내 토스트 · 구조화 카드]')
LIVE_MK = block('<div id="liveFullModal" hidden>', '<!-- ==== /v145 🎥 라이브 전체화면 ==== -->')
check('mk — 라이브 모드 칩 4개 그대로 (일반·🛍️ AI 쇼핑·💊 약국·화장품·🏷️ 가격·면세)',
      all(('data-v215mode="%s"' % m) in LIVE_MK for m in ['', 'shop', 'pharm', 'price']))
check('mk — #v217LiveToast 가 #v215LiveModes 바로 앞(아이콘 위 안내) · #v217LiveCard 가 #liveFullScroll 안 #liveFullText 뒤',
      LIVE_MK.find('id="v217LiveToast"') >= 0 and LIVE_MK.find('id="v217LiveToast"') < LIVE_MK.find('id="v215LiveModes"')
      and LIVE_MK.find('id="liveFullText"') < LIVE_MK.find('id="v217LiveCard"') < LIVE_MK.find('id="liveFullBar"'))
css = html[:html.find('</style>')]
v217css = cut('/* ==== v217 🎥 라이브 HUD 정리', '/* ==== /v217 ==== */', css)
check('CSS — 타이핑 입력칸(#liveFullAskRow) 숨김 · ✕ 끄기(#liveFullCloseBtn) 숨김 (마크업은 남겨 null 가드 유지)',
      '#liveFullModal #liveFullAskRow{display:none !important}' in v217css
      and '#liveFullModal #liveFullRow #liveFullCloseBtn{display:none !important}' in v217css
      and 'id="liveFullAskRow"' in LIVE_MK and 'id="liveFullCloseBtn"' in LIVE_MK)
check('CSS — 반투명 토스트(글래스 rgba·blur) · opacity/transform .28s · .show 로 표시 · hidden 숨김',
      '#v217LiveToast{position:absolute;left:50%;bottom:calc(100% + 8px)' in v217css
      and 'background:rgba(15,23,42,.66)' in v217css and 'backdrop-filter:blur(4px)' in v217css
      and 'opacity:0;pointer-events:none;transition:opacity .28s ease,transform .28s ease' in v217css
      and '#v217LiveToast.show{opacity:1;transform:translate(-50%,0)}' in v217css
      and '#v217LiveToast[hidden]{display:none}' in v217css)
check('CSS — 링크 열기 버튼은 투명 배경·테두리 없음(border:0 · background:transparent · box-shadow:none) 글씨만',
      '#v217LiveCard .v217linkbtn{border:0 !important;background:transparent !important;box-shadow:none !important' in v217css)
check('CSS — 신호등 배지 red/yellow/green · 링크·택스 리펀드 카드 다크 글래스 · 공항 칩',
      '.v217badge-red{background:rgba(220,38,38,.34)' in v217css and '.v217badge-yellow{background:rgba(234,179,8,.30)' in v217css
      and '.v217badge-green{background:rgba(22,163,74,.34)' in v217css
      and '#v217LiveCard .v217links{' in v217css and '#v217LiveCard .v217apchip{' in v217css)
TOAST_FN = func_src(html, 'v217LiveToastShow')
check('JS — 모드 칩 안내 토스트 4.5초 뒤 숨김(4500ms → 페이드아웃 320ms → hidden) · 칩 선택 시 호출',
      'el.textContent = v217LiveToastText(mode || \'\');' in TOAST_FN and 'el.hidden = false;' in TOAST_FN
      and 'el.classList.add(\'show\')' in TOAST_FN and '}, 4500);' in TOAST_FN and '}, 320);' in TOAST_FN
      and 'e3.hidden = true;' in TOAST_FN
      and 'v217LiveToastShow(m);' in func_src(html, 'v215LiveModeSet')
      and "v217LiveToastShow('');" in html)
check('JS — 뒤로가기·스와이프 닫기 = v215LiveBackClose(stopAiLive + 모드 초기화) · V178 레이어 연결',
      "if(typeof v215LiveBackClose === 'function') v215LiveBackClose(); else liveFullClose();" in html
      and 'if(typeof stopAiLive === \'function\') stopAiLive();' in func_src(html, 'v215LiveBackClose')
      and "try{ if(typeof v215LiveModeSet === 'function') v215LiveModeSet(''); }catch(e1){}" in func_src(html, 'v215LiveBackClose'))
check('프롬프트 — 🛍️ AI 쇼핑·🏷️ 가격·면세에 JSON 구조화 지시(product·price·currency·verdict red|yellow|green·text) · 기존 모드 문구 유지',
      'IMPORTANT output format for this mode: return ONLY one JSON object' in html
      and '"verdict":"red|yellow|green"' in html and "v217jsonMode = v215lm;" in html
      and "if(v215lm === 'shop' || v215lm === 'price') v217jsonMode = v215lm;" in html
      and 'Shopping mode: the traveler is looking at a product in a shop' in html
      and 'Price and tax-free check mode: read the price and currency on the label.' in html)
check('askAi — kind live 응답을 v217LiveTake 로 구조화(텍스트는 data.text 로 교체) · liveFullClose/Open 에서 카드 정리',
      'var v217lt = v217LiveTake(ans || \'\', cleanAns);' in html and 'if(v217lt && v217lt.text) cleanAns = v217lt.text;' in html
      and 'v217LiveCardClear();' in func_src(html, 'liveFullClose') and 'v217LiveCardClear();' in func_src(html, 'liveFullOpen'))

# ======================================================================
print('\n[③ 📱 설치된 앱 우선 연결 — MainActivity.kt]')
opfn = ''
i = MAIN_KT.find('private fun openWithInstalledAppFirst(')
if i >= 0:
    j = MAIN_KT.find('\n        }\n', i)
    opfn = MAIN_KT[i:j + 12] if j > 0 else MAIN_KT[i:i + 3500]
check('MainActivity — openExternalUrl 이 openWithInstalledAppFirst(u, i) 호출로 바뀜',
      'openWithInstalledAppFirst(u, i)' in MAIN_KT and 'private fun openWithInstalledAppFirst' in MAIN_KT)
check('API 30+ — FLAG_ACTIVITY_REQUIRE_NON_BROWSER 로 전용 앱 먼저 시도 · Build.VERSION_CODES.R',
      'Intent.FLAG_ACTIVITY_REQUIRE_NON_BROWSER' in opfn and 'Build.VERSION.SDK_INT >= Build.VERSION_CODES.R' in opfn
      and 'startActivity(appOnly)' in opfn)
check('API 24~29 — PackageManager.queryIntentActivities 로 브라우저 외 앱 찾아 setPackage 실행 · isBrowserPackage/defaultBrowserPackage',
      'packageManager.queryIntentActivities(i, PackageManager.MATCH_DEFAULT_ONLY)' in opfn and '.setPackage(pkg)' in opfn
      and 'isBrowserPackage(pkg)' in MAIN_KT and 'private fun isBrowserPackage' in MAIN_KT and 'private fun defaultBrowserPackage' in MAIN_KT)
check('폴백 — 전용 앱이 없거나 실패하면 기존 기본 브라우저 Intent(i) startActivity · ActivityNotFoundException → showOpenFailNotice/notifyWebOpenFailed',
      'startActivity(i)' in opfn and 'catch (t: ActivityNotFoundException)' in opfn
      and 'showOpenFailNotice()' in opfn and 'notifyWebOpenFailed(u.toString())' in opfn)
check('http/https 만 전용 앱 우선 (mailto·tel·geo 등은 기존 그대로)', 'if (scheme == "http" || scheme == "https") {' in opfn)

# ======================================================================
print('\n[④ 💳 나라별 결제·교통 앱 · 💸 항공권 싼 시기 · 🛂 까다로운 입국 대비 — 정적]')
v215js = cut('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴 · 🌤️ 날씨/🆘 SOS 퀵 메뉴 · 비상 연락처 · 라이브 HUD', '/* ==== /v215 ==== */', html)
check('V215_FANS(v234 다이어트) — 공항 부채꼴 = smoke·transfer·lounge·drawer · 입국심사 부채꼴은 immStrict(🛂)가 첫째 · 🧰 전체 도구가 마지막 · cheapFlight 는 서랍으로',
      "{ id:'smoke', ico:'🚬', k:'q_smoke' }" in v215js and "{ id:'lounge', ico:'🛋️', k:'q_lounge' }" in v215js and "{ id:'immStrict', ico:'🛂', k:'q_immStrict' }" in v215js
      and v215js.find("id:'smoke'") < v215js.find("id:'transfer'") < v215js.find("id:'lounge'") < v215js.find("id:'aiShop'")
      and v215js.find("id:'immStrict'") < v215js.find("id:'visa'") < v215js.find("id:'taxRefund'") < v215js.find("id:'v210TransitBtn'")
      and "{ id:'cheapFlight', ico:'💸', k:'q_cheapFlight', g:'air' }" in html and "{ id:'customs', ico:'🛃', k:'q_customs', g:'air' }" in html
      and "{ id:'vault', ico:'🔒', k:'q_vault', g:'safe' }" in html)
check('도구 연결 — cheapFlight → tCheapFlight / immStrict → tImmStrict · V215_TOOL_ACTIONS · v215Run',
      "cheapFlight:'cheapFlight', immStrict:'immStrict'" in html and "cheapFlight:'tCheapFlight'" in html and "immStrict:'tImmStrict'" in html
      and "if(id === 'cheapFlight') return v217HtmlCheapFlight();" in html and "if(id === 'immStrict') return v217HtmlImmStrict();" in html)
check('💳 v215HtmlCard 에 v217HtmlCardApps 추가 · 결제·교통 앱 4그룹(TH/JP/KR/GL) · 나라 칩 data-v217-cardcc',
      'var h = v217HtmlCardApps() +' in func_src(html, 'v215HtmlCard')
      and 'data-v217-cardcc="' in html and 'v217HtmlCardApps' in html)
check('💳 앱 URL — GLN(glninternational.com)·Grab·트래블월렛(travel-wallet.com) / 모바일 Suica(jreast)·PayPay·Google Maps / 삼성페이·카카오페이·카카오T / Uber(m.uber.com)·Google Wallet(wallet.google.com)',
      all(u in html for u in ['https://www.glninternational.com/', 'https://www.grab.com/th/', 'https://www.travel-wallet.com/',
                              'https://www.jreast.co.jp/e/pass/suica.html', 'https://paypay.ne.jp/', 'https://www.google.com/maps',
                              'https://www.samsung.com/sec/samsung-pay/', 'https://kakaopay.com/', 'https://kakaomobility.com/',
                              'https://m.uber.com/', 'https://wallet.google.com/']))
check('💳 나라 자동 감지(v215CcNow → TH/JP/KR/GL) · 칩 클릭 시 도구 다시 그림(v215OnToolClick data-v217-cardcc)',
      'function v217CardGroupKey(cc)' in html and 'v215CcNow()' in func_src(html, 'v217CardGroup')
      and "var ccc = n.getAttribute('data-v217-cardcc');" in html and "sc3.innerHTML = v215ToolHtml(v215ToolCur, {});" in html)
check('💸 항공권 싼 시기 — 5개 지역(동남아·태국/일본/유럽/미주/한국) 비수기·성수기 · 예매 시기·화/수 출발 팁 · 네이버 항공권·트립닷컴·스카이스캐너·구글 플라이트 링크',
      all(k in html for k in ['flight.naver.com', 'trip.com/flights', 'skyscanner.net', 'google.com/travel/flights'])
      and all(k in html for k in ["key:'sea'", "key:'jp'", "key:'eu'", "key:'us'", "key:'kr'"])
      and 'cfLow' in html and 'cfHigh' in html and 'cfTip1' in html and 'cfTip2' in html and 'cfTip3' in html)
check('🛂 까다로운 입국 대비 — 미국(ESTA·$21)·한국(K-ETA)·태국(TDAC)·호주(ETA) · 질문·원어·발음·뜻 · 증빙 체크리스트 · 실시간 통역 버튼(interp → startAiLive)',
      all(k in html for k in ["cc:'US'", "cc:'KR'", "cc:'TH'", "cc:'AU'", 'isChkUs', 'isChkKr', 'isChkTh', 'isChkAu'])
      and 'data-v215-act="interp"' in html and "if(act === 'interp'){" in html and 'startAiLive();' in html
      and "var scc = n.getAttribute('data-v217-strictcc');" in html)
check('5개 부채꼴 겹침 방지 — 간격·각도·반지름 탐색(최소 반지름 sin 계산) + 경계 밀어내기 반복',
      'var Rmin = Math.ceil(gap / (2 * Math.sin((stp / 2) * Math.PI / 180)));' in html
      and 'if(minD < gap) continue;' in html and 'for(var it5 = 0; it5 < 80; it5++){' in html)
check('V215_I18N 새 v217 키 72개 형식 · 모든 키 7개 국어 · 비한국어 한글 0건',
      all(k in html for k in ['liveToastGeneral', 'liveToastShop', 'liveToastPharm', 'liveToastPrice', 'liveLinkOpen', 'liveVerdictRed', 'liveVerdictYellow',
                              'liveVerdictGreen', 'liveConverted', 'liveTaxTitle', 'liveTaxMin', 'liveTaxStep1', 'liveTaxStep2', 'liveTaxStep3',
                              'liveTaxNone', 'liveTaxAirH', 'liveTaxAirCus', 'liveTaxAirCnt', 'cardPayH', 'cardPayTipTh', 'cardPayTipJp',
                              'cardPayTipKr', 'cardPayTipGl', 'q_cheapFlight', 'tCheapFlight', 'cfLow', 'cfHigh', 'cfAdvH', 'cfTip1', 'cfTip2',
                              'cfTip3', 'cfLinkH', 'q_immStrict', 'tImmStrict', 'isHint', 'isCheckH', 'isQH', 'isPron', 'isMeaning', 'isChk1',
                              'isChkUs', 'isChkKr', 'isChkTh', 'isChkAu', 'isInterpBtn', 'tfN_JP', 'tfN_TH', 'tfN_EU', 'tfN_KR', 'tfN_SG', 'tfN_US']))
i18n_txt = cut('  var V215_I18N = {', '\n  };', html)
starts = [(m.start(), m.group(1)) for m in re.finditer(r'^\s{4}(\w+):\{', i18n_txt, re.M)]
bad7, nohang = [], []
for idx, (pos, k) in enumerate(starts):
    end = starts[idx + 1][0] if idx + 1 < len(starts) else len(i18n_txt)
    body = i18n_txt[pos:end]
    for lg in ['ko'] + NONKO:
        mm = re.search(r"(?:^|[,{\s])%s:\s*'((?:[^'\\]|\\.)*)'" % lg, body, re.S)
        if not mm or not mm.group(1).strip():
            bad7.append((k, lg))
        elif lg != 'ko' and HANGUL.search(mm.group(1)):
            nohang.append((k, lg, mm.group(1)[:20]))
check('V215_I18N 모든 키(%d개) 7개 국어 완비' % len(starts), not bad7, str(bad7[:5]))
check('V215_I18N 비한국어 값에 한글 0건', not nohang, str(nohang[:3]))

# ======================================================================
print('\n[⑤ quickjs — 토스트·구조화 결과·환산·신호등·링크 열기·택스 리펀드·공항·도구·앱·5개 부채꼴]')
_s = html.find('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴 · 🌤️ 날씨/🆘 SOS 퀵 메뉴 · 비상 연락처 · 라이브 HUD')
_e = html.find('/* ==== /v215 ==== */', _s)
V215_JS = html[_s:_e]
check('v215+v217 JS 블록 추출', len(V215_JS) > 90000 and V215_JS.startswith('/* ==== v215') and 'function v217ParseStructured' in V215_JS, str(len(V215_JS)))

MOCK = r'''
var __mkClass = function(){ var set={}; return { add:function(c){ set[c]=1; }, remove:function(c){ delete set[c]; }, contains:function(c){ return !!set[c]; }, list:function(){ return Object.keys(set); } }; };
function __mkEl(id){
  var e = { id:id, style:{ setProperty:function(k,v){ this[k]=v; } }, _l:{}, _attrs:{}, classList:__mkClass(), hidden:false, innerHTML:'', textContent:'', value:'', placeholder:'', title:'', scrollTop:0, offsetWidth:10,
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
function __el2(id){ if(!__els[id]) __els[id]=__mkEl(id); return __els[id]; }
['v215Fan','v215FanHub','v215FanItems','v215FanMask','v215Tool','v215ToolScroll','v215ToolTitle','v215ToolCloseBtn',
 'v217LiveCard','v217LiveToast','v215LiveModes','liveFullHint','liveFullVideo','liveFullText','liveFullScroll','liveFullCloseBtn',
 'v215EmerSaveBtn','v215EmerResetBtn','v215EmerContacts','v215SosMsg','v215EmerHead','v215EmerHint','v215EmerContactsLab','v215EmerMsgLab',
 'v215SosQuick','v215SosLocBtn','v215SosPoliceBtn','v215SosSymptomBtn','v215SosEmbBtn','aiLiveBtn','hubWeatherBtn','v210HubBtn','aiSosBtn',
 'hubVaultBtn','v215WxAdvice','v215EmerCard','weatherScroll','weatherPlugBox','v215FxIn','v215FxOut','v215FxRate','v215FxSrc','v215PackHead',
 'v215PackBar','v193TaxiHotelBtn','v205RestFolder','v205PrepFolder','v210AirFolder','hubViewerBtn','v210TransitBtn',
 'v216MichCity','v216MichStatus','v216MichList','v215SmokeQ','v215SmokeAiAns'].forEach(__el2);
var __store = {};
var localStorage = { getItem:function(k){ return __store[k]==null ? null : __store[k]; }, setItem:function(k,v){ __store[k]=String(v); }, removeItem:function(k){ delete __store[k]; } };
var __timers = [], __seq = 0;
function setTimeout(fn, ms){ var id=++__seq; __timers.push({id:id, fn:fn, ms:ms, dead:false}); return id; }
function clearTimeout(id){ for(var i=0;i<__timers.length;i++) if(__timers[i].id===id) __timers[i].dead=true; }
function setInterval(fn, ms){ return ++__seq; }
function clearInterval(id){}
function __runTimers(minMs, maxMs){ var list=__timers.slice(); for(var i=0;i<list.length;i++){ var t=list[i]; if(t.dead) continue; if(t.ms>=minMs && t.ms<=maxMs){ t.dead=true; t.fn(); } } }
var document = { getElementById:function(id){ return __els[id] || null; }, body:{ classList:__mkClass() }, documentElement:{ clientWidth:400, clientHeight:800 }, activeElement:null, addEventListener:function(){}, querySelectorAll:function(){ return []; } };
var __winL = {};
var __opened = [], __vib = [], __copied = [], __toasts = [], __sms = [], __ext = [], __calls = [], __big = [], __spoke = [], __aiLive = 0;
var window = { innerWidth:400, innerHeight:800, addEventListener:function(t,f){ (__winL[t]=__winL[t]||[]).push(f); }, open:function(u){ __opened.push(u); return true; } };
var navigator = { vibrate:function(ms){ __vib.push(ms); }, clipboard:{ writeText:function(t){ __copied.push(t); return {then:function(){}}; } },
  geolocation:{ getCurrentPosition:function(ok, err, o){ ok({coords:{latitude:35.8333, longitude:128.6199}}); } } };
var location = { href:'' };
function toast(m){ __toasts.push(m); }
var uiLang = 'ko';
var __cc = 'TH';
function v160UiLang(){ return uiLang; }
function v160T(k, d){ return d == null ? k : d; }
function taxiHere(){ return __cc; }
var AND = { openExternalUrl:function(u){ __ext.push(u); return true; }, openSms:function(p,b){ __sms.push({p:p,b:b}); return true; } };
var SOS_CALL_CENTER = '+82-2-3210-0404';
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
function v163Open(u){ return true; }
function v210ForkClose(){ return true; }
function v169Geo(cb){ cb({lat:35.8, lon:128.6}); return true; }
function openBigShow(){}
function speakText(){}
function stopSpeak(){}
function v163WxGeoName(lat, lon, cb){ cb('Bangkok'); }
function callAiProvider(){ return { then:function(){} }; }
function aiHasKey(){ return true; }
var JB136 = { FX_FALLBACK:{ THB:38, KRW:1, JPY:9.3, USD:1400, EUR:1500, CNY:195, VND:0.055, SGD:1050, TWD:43, AUD:900, GBP:1780, HKD:180, MYR:315 } };
window.jbFx = { home:function(){ return 'KRW'; }, local:function(){ return 'THB'; }, rates:function(){ return { THB:38, KRW:1 }; }, manual:function(){ return null; } };
function startAiLive(){ __aiLive++; }
function stopAiLive(){ __stopLive = (__stopLive||0)+1; }
var __stopLive = 0;
__V215_JS__
var __out = {};
var J217 = window.jb217, J215 = window.jb215;
__out.has217 = !!J217 && !!J215;
/* ① 모드 칩 → 반투명 토스트 4.5초 뒤 사라짐 */
J215.liveMode('shop');
__out.toast1Hidden = __els['v217LiveToast'].hidden;
__out.toast1Text = __els['v217LiveToast'].textContent;
__out.toast1Show = __els['v217LiveToast'].classList.contains('show');
__runTimers(4500, 4500);
__out.toast1AfterFade = __els['v217LiveToast'].classList.contains('show');
__out.toast1StillShown = __els['v217LiveToast'].hidden;
__runTimers(320, 320);
__out.toast1Done = __els['v217LiveToast'].hidden;
J215.liveMode('');
__out.toastGeneral = __els['v217LiveToast'].textContent;
__runTimers(4500, 4540); __runTimers(320, 400);
/* ② 🛍️ AI 쇼핑 구조화 결과 — 환산·신호등·링크 열기 */
uiLang = 'ko'; __cc = 'TH'; J215.liveMode('shop');
var SHOP = JSON.stringify({ product:'보조배터리 10000mAh', price:350, currency:'THB', verdict:'green', text:'가성비가 좋은 보조배터리예요.' });
var r1 = J217.liveTake('```json\n' + SHOP + '\n```', 'fallback');
__out.shopText = r1 && r1.text;
__out.shopCardHidden = __els['v217LiveCard'].hidden;
var ch = __els['v217LiveCard'].innerHTML;
__out.shopHasProduct = ch.indexOf('보조배터리 10000mAh') >= 0;
__out.shopHasOrig = ch.indexOf('350 THB') >= 0;
__out.shopHasConv = ch.indexOf('13,300 KRW') >= 0 && ch.indexOf('유저 통화 환산') >= 0;
__out.shopBadgeGreen = ch.indexOf('🟢 온라인보다 저렴·괜찮음') >= 0 && ch.indexOf('v217badge-green') >= 0;
/* v231: 🛍️ AI 쇼핑은 링크가 기본 펼침(linksOpen=true) */
__out.shopLinkBtnOnly = ch.indexOf('링크 열기') >= 0 && ch.indexOf('aria-expanded="true"') >= 0 && ch.indexOf('v217mall') >= 0
  && ch.indexOf('msearch.shopping.naver.com') >= 0 && ch.indexOf('v217links') >= 0;
/* 링크 열기 탭 → 접힘 */
J217.liveCardClick({ target:{ getAttribute:function(k){ return k === 'data-v217-act' ? 'links' : null; } } });
var chClosed = __els['v217LiveCard'].innerHTML;
__out.shopClosedOnce = chClosed.indexOf('v217mall') < 0 && chClosed.indexOf('aria-expanded="false"') >= 0;
/* 다시 탭 → 펼침 (네이버 쇼핑·쿠팡 검색 링크) */
J217.liveCardClick({ target:{ getAttribute:function(k){ return k === 'data-v217-act' ? 'links' : null; } } });
var ch2 = __els['v217LiveCard'].innerHTML;
__out.linksKo = ch2.indexOf('네이버 쇼핑') >= 0 && ch2.indexOf('쿠팡') >= 0
  && ch2.indexOf('https://msearch.shopping.naver.com/search/all?query=' + encodeURIComponent('보조배터리 10000mAh')) >= 0
  && ch2.indexOf('https://m.coupang.com/nm/search?q=' + encodeURIComponent('보조배터리 10000mAh')) >= 0;
/* 링크 탭 → AND.openExternalUrl */
J217.liveCardClick({ target:{ getAttribute:function(k){ return k === 'data-v217-act' ? 'url' : (k === 'data-v217-url' ? 'https://m.coupang.com/nm/search?q=x' : null); } } });
__out.urlOpened = __ext.length ? __ext[__ext.length - 1] : '';
/* 다시 탭 → 접힘 */
J217.liveCardClick({ target:{ getAttribute:function(k){ return k === 'data-v217-act' ? 'links' : null; } } });
__out.linksClosed = __els['v217LiveCard'].innerHTML.indexOf('v217mall') < 0;
/* ③ 신호등 판정 정규화 */
__out.vRed = [J217.verdict('red'), J217.verdict('expensive')];
__out.vYellow = [J217.verdict('yellow'), J217.verdict('About normal')];
__out.vGreen = [J217.verdict('green'), J217.verdict('cheap deal')];
/* ④ 7개 언어 통화·쇼핑몰 링크 */
var __cur = {};
for(var L=0; L<7; L++){ uiLang = ['ko','en','ja','zh','th','vi','es'][L]; __cur[uiLang] = J217.userCur(); }
__out.curMap = __cur;
var __mall = {};
for(var L2=0; L2<7; L2++){ uiLang = ['ko','en','ja','zh','th','vi','es'][L2]; var LK = J217.mallLinks('테스트 상품'); __mall[uiLang] = [LK[0].url, LK[1].url]; }
__out.mall = __mall;
uiLang = 'en'; J215.liveMode('shop');
J217.liveTake(SHOP, 'x');
var che = __els['v217LiveCard'].innerHTML;
__out.enHasUsd = che.indexOf('9.5 USD') >= 0 && che.indexOf('In your currency') >= 0 && che.indexOf('Open links') >= 0 && che.indexOf('🔴') < 0 && che.indexOf('🟢 Cheaper than online') >= 0;
__out.enNoHangul = !/[\uac00-\ud7af]/.test(che.replace(/보조배터리 10000mAh/g, ''));
/* v231: shop 기본 펼침이라 바로 enLinks 가 보인다 (탭하면 접힘) */
var che2 = che;
__out.enLinks = che2.indexOf('https://www.amazon.com/s?k=') >= 0 && che2.indexOf('https://www.google.com/search?tbm=shop&amp;q=') >= 0;
uiLang = 'ja'; J217.liveTake(SHOP, 'x'); __out.jaConv = __els['v217LiveCard'].innerHTML.indexOf('1,430 JPY') >= 0;
uiLang = 'zh'; J217.liveTake(SHOP, 'x'); __out.zhConv = __els['v217LiveCard'].innerHTML.indexOf('68.21 CNY') >= 0;
uiLang = 'th'; J217.liveTake(SHOP, 'x'); __out.thSame = __els['v217LiveCard'].innerHTML.indexOf('350 THB') >= 0 && __els['v217LiveCard'].innerHTML.indexOf('≈') < 0;
uiLang = 'vi'; J217.liveTake(SHOP, 'x'); __out.viConv = __els['v217LiveCard'].innerHTML.indexOf('241,818 VND') >= 0;
uiLang = 'es'; J217.liveTake(SHOP, 'x'); __out.esConv = __els['v217LiveCard'].innerHTML.indexOf('8.87 EUR') >= 0;
uiLang = 'ko';
/* ⑤ 🏷️ 가격·면세 — 신호등 + 택스 리펀드 3단계 + 공항별 세관·환급 */
__cc = 'TH'; J215.liveMode('price');
var PRICE = JSON.stringify({ product:'선크림 SPF50', price:'1,250', currency:'THB', verdict:'yellow', text:'현지에서는 보통 가격이에요.' });
var r2 = J217.liveTake(PRICE, 'x');
var cp = __els['v217LiveCard'].innerHTML;
__out.priceText = r2 && r2.text;
__out.priceHas = cp.indexOf('1,250 THB') >= 0 && cp.indexOf('47,500 KRW') >= 0 && cp.indexOf('🟡 보통 수준') >= 0;
__out.priceTaxTh = cp.indexOf('🧾 택스 리펀드 받는 방법') >= 0 && cp.indexOf('2,000 THB') >= 0 && cp.indexOf('5,000바트') >= 0
  && cp.indexOf('P.P.10') >= 0 && cp.indexOf('①') >= 0 && cp.indexOf('②') >= 0 && cp.indexOf('③') >= 0;
__out.priceAirBkk = cp.indexOf('data-v217-ap="BKK"') >= 0 && cp.indexOf('v217apchip on" data-v217-act="taxap" data-v217-ap="BKK"') >= 0
  && cp.indexOf('VAT Refund') >= 0 && cp.indexOf('킹파워') >= 0 && cp.indexOf('BKK') >= 0;
__out.priceAirList = ['ICN1','ICN2','BKK','NRT','HND','KIX','CDG','SIN','TPE','LHR'].every(function(k){ return cp.indexOf('data-v217-ap="' + k + '"') >= 0; });
/* 공항 칩 탭 → KIX 세관·환급 위치 */
J217.liveCardClick({ target:{ getAttribute:function(k){ return k === 'data-v217-act' ? 'taxap' : (k === 'data-v217-ap' ? 'KIX' : null); } } });
var cp2 = __els['v217LiveCard'].innerHTML;
__out.priceAirKix = cp2.indexOf('v217apchip on" data-v217-act="taxap" data-v217-ap="KIX"') >= 0 && cp2.indexOf('간사이') >= 0 && cp2.indexOf('4층 출국장') >= 0;
/* 통화 기준 국가 우선: __cc 는 KR 이어도 가격표가 JPY면 일본 기준 */
__cc = 'KR';
J217.liveTake(JSON.stringify({ product:'과자', price:600, currency:'JPY', verdict:'red', text:'조금 비싸요.' }), 'x');
var cj = __els['v217LiveCard'].innerHTML;
__out.priceYen = cj.indexOf('5,000 JPY') >= 0 && cj.indexOf('🔴 온라인보다 많이 비쌈') >= 0 && cj.indexOf('data-v217-ap="NRT"') >= 0
  && cj.indexOf('v217apchip on" data-v217-act="taxap" data-v217-ap="NRT"') >= 0;
J217.liveTake(JSON.stringify({ product:'향수', price:120, currency:'EUR', verdict:'green', text:'괜찮아요.' }), 'x');
var ce = __els['v217LiveCard'].innerHTML;
__out.priceEur = ce.indexOf('100.01 EUR') >= 0 && ce.indexOf('data-v217-ap="CDG"') >= 0 && ce.indexOf('PABLO') >= 0;
J217.liveTake(JSON.stringify({ product:'가방', price:200, currency:'USD', verdict:'yellow', text:'보통이에요.' }), 'x');
var cu = __els['v217LiveCard'].innerHTML;
__out.priceUsd = cu.indexOf('세일즈택스 환급 제도가 없어요') >= 0 && cu.indexOf('v217apchip') < 0;
J217.liveTake(JSON.stringify({ product:'화장품', price:20000, currency:'KRW', verdict:'yellow', text:'보통이에요.' }), 'x');
var ck = __els['v217LiveCard'].innerHTML;
__out.priceKrw = ck.indexOf('15,000 KRW') >= 0 && ck.indexOf('data-v217-ap="ICN1"') >= 0 && ck.indexOf('CubeRefund') >= 0;
J217.liveTake(JSON.stringify({ product:'차', price:150, currency:'SGD', verdict:'green', text:'좋아요.' }), 'x');
__out.priceSgd = __els['v217LiveCard'].innerHTML.indexOf('100 SGD') >= 0 && __els['v217LiveCard'].innerHTML.indexOf('data-v217-ap="SIN"') >= 0;
J217.liveTake(JSON.stringify({ product:'과자', price:800, currency:'TWD', verdict:'green', text:'좋아요.' }), 'x');
__out.priceTwd = __els['v217LiveCard'].innerHTML.indexOf('2,000 TWD') >= 0 && __els['v217LiveCard'].innerHTML.indexOf('data-v217-ap="TPE"') >= 0;
J217.liveTake(JSON.stringify({ product:'차', price:20, currency:'GBP', verdict:'green', text:'좋아요.' }), 'x');
__out.priceGbp = __els['v217LiveCard'].innerHTML.indexOf('30 GBP') >= 0 && __els['v217LiveCard'].innerHTML.indexOf('data-v217-ap="LHR"') >= 0;
/* 현재 국가(가격표 통화 없음) 기준: 태국 → 2,000 THB */
__cc = 'TH';
var r3 = J217.liveTake('가격표가 잘 안 보여요', '가격표가 잘 안 보여요');
__out.pricePlainText = r3 && r3.text;
__out.pricePlainTax = __els['v217LiveCard'].innerHTML.indexOf('2,000 THB') >= 0 && __els['v217LiveCard'].innerHTML.indexOf('v217badge') < 0;
/* v231: AI 가 JSON 이 아닌 쇼핑 답 → 설명에서 상품명을 뽑아 폴백 카드+링크 (카드가 사라지지 않는다) */
J215.liveMode('shop');
J217.liveTake('그냥 평범한 답', '그냥 평범한 답');
var cplain = __els['v217LiveCard'].innerHTML;
__out.shopPlainNoCard = __els['v217LiveCard'].hidden === false && cplain.indexOf('그냥 평범한 답') >= 0 && cplain.indexOf('v217mall') >= 0
  && cplain.indexOf('aria-expanded="true"') >= 0;
/* 모드 바꾸면 카드 정리 (v227: 💊 약국 모드는 쇼핑·가격 카드를 지우고 🛡️ 여행자 보험 카드만 보여 준다) */
J215.liveMode('price'); J217.liveTake(PRICE, 'x');
J215.liveMode('pharm');
__out.pharmInsCard = __els['v217LiveCard'].hidden === false && __els['v217LiveCard'].innerHTML.indexOf('v227InsCardLive') >= 0 && __els['v217LiveCard'].innerHTML.indexOf('v217badge') < 0;
J215.liveMode('');
__out.switchClears = __els['v217LiveCard'].hidden === true;
/* ⑥ 💳 교통카드·패스 팁 도구 — 나라별 결제·교통 앱 */
__cc = 'JP'; v215ToolOpen('card');
var th = __els['v215ToolScroll'].innerHTML;
__out.cardTitle = th.indexOf('현지 결제·교통 앱 바로 열기') >= 0;
__out.cardChips = ['TH','JP','KR','GL'].every(function(k){ return th.indexOf('data-v217-cardcc="' + k + '"') >= 0; });
__out.cardJp = th.indexOf('v215chip on" data-v217-cardcc="JP"') >= 0 && th.indexOf('https://www.jreast.co.jp/e/pass/suica.html') >= 0
  && th.indexOf('https://paypay.ne.jp/') >= 0 && th.indexOf('https://www.google.com/maps') >= 0 && th.indexOf('모바일 Suica') >= 0 && th.indexOf('PayPay') >= 0 && th.indexOf('T-money') >= 0;
J215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v217-cardcc' ? 'TH' : null; } } });
var th2 = __els['v215ToolScroll'].innerHTML;
__out.cardTh = th2.indexOf('v215chip on" data-v217-cardcc="TH"') >= 0 && th2.indexOf('https://www.glninternational.com/') >= 0
  && th2.indexOf('https://www.grab.com/th/') >= 0 && th2.indexOf('https://www.travel-wallet.com/') >= 0 && th2.indexOf('GLN') >= 0
  && th2.indexOf('트래블월렛') >= 0 && th2.indexOf('BTS·MRT') >= 0;
J215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v217-cardcc' ? 'KR' : null; } } });
var th3 = __els['v215ToolScroll'].innerHTML;
__out.cardKr = th3.indexOf('https://www.samsung.com/sec/samsung-pay/') >= 0 && th3.indexOf('https://kakaopay.com/') >= 0
  && th3.indexOf('https://kakaomobility.com/') >= 0 && th3.indexOf('삼성페이') >= 0 && th3.indexOf('카카오T') >= 0;
J215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v217-cardcc' ? 'GL' : null; } } });
var th4 = __els['v215ToolScroll'].innerHTML;
__out.cardGl = th4.indexOf('https://m.uber.com/') >= 0 && th4.indexOf('https://wallet.google.com/') >= 0
  && th4.indexOf('Uber') >= 0 && th4.indexOf('Visa·Mastercard') >= 0;
__cc = 'FR'; v215CardCc = ''; v215ToolOpen('card');
__out.cardFrGl = __els['v215ToolScroll'].innerHTML.indexOf('v215chip on" data-v217-cardcc="GL"') >= 0;
__cc = 'TH';
/* ⑦ 💸 항공권 싼 시기 */
J215.run('cheapFlight');
var cf = __els['v215ToolScroll'].innerHTML;
__out.cfTitle = __els['v215ToolTitle'].textContent;
__out.cfCur = J215.toolCur();
__out.cfRegions = ['동남아·태국','일본','유럽','미주','한국'].every(function(x){ return cf.indexOf(x) >= 0; });
__out.cfTips = cf.indexOf('비수기') >= 0 && cf.indexOf('성수기') >= 0 && cf.indexOf('2~4개월') >= 0 && cf.indexOf('수요일') >= 0 && cf.indexOf('가격 알림') >= 0;
__out.cfLinks = cf.indexOf('https://flight.naver.com/') >= 0 && cf.indexOf('https://www.trip.com/flights/') >= 0 && cf.indexOf('https://www.skyscanner.net/') >= 0 && cf.indexOf('https://www.google.com/travel/flights') >= 0;
/* ⑧ 🛂 까다로운 입국 대비 */
J215.run('immStrict');
var im = __els['v215ToolScroll'].innerHTML;
__out.isTitle = __els['v215ToolTitle'].textContent;
__out.isTabs = ['US','KR','TH','AU'].every(function(k){ return im.indexOf('data-v217-strictcc="' + k + '"') >= 0; });
__out.isUs = im.indexOf('ESTA') >= 0 && im.indexOf('$21') >= 0 && im.indexOf('I am here for sightseeing.') >= 0
  && im.indexOf('ai æm hir for sait-si-ing') >= 0 && im.indexOf('관광하러 왔습니다') >= 0 && im.indexOf('isChk1') < 0
  && im.indexOf('왕복 항공권') >= 0 && im.indexOf('ESTA(전자 여행 허가) 승인 화면') >= 0 && im.indexOf('data-v215-act="interp"') >= 0;
J215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v217-strictcc' ? 'KR' : null; } } });
var im2 = __els['v215ToolScroll'].innerHTML;
__out.isKr = im2.indexOf('v215chip on" data-v217-strictcc="KR"') >= 0 && im2.indexOf('K-ETA') >= 0 && im2.indexOf('gwan-gwang-ha-reo wat-seum-ni-da') >= 0
  && im2.indexOf('관광하러 왔습니다') >= 0 && im2.indexOf('K-ETA(무비자 입국 사전 허가)') >= 0;
J215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v217-strictcc' ? 'TH' : null; } } });
var im3 = __els['v215ToolScroll'].innerHTML;
__out.isTh = im3.indexOf('TDAC') >= 0 && im3.indexOf('chan ma thiao khrap') >= 0 && im3.indexOf('ฉันมาเที่ยวครับ') >= 0;
J215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v217-strictcc' ? 'AU' : null; } } });
var im4 = __els['v215ToolScroll'].innerHTML;
__out.isAu = im4.indexOf('ETA') >= 0 && im4.indexOf('생물검역') >= 0 && im4.indexOf('nou, ai hæv nath-ing tu di-kler') >= 0 && im4.indexOf('I have nothing to declare.') >= 0;
/* 실시간 통역 버튼 → 도구 닫고 라이브 카메라 시작 */
var __aiBefore = __aiLive;
J215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-act' ? 'interp' : null; } } });
__out.interpOpenedLive = __aiLive === __aiBefore + 1 && __els['v215Tool'].hidden === true && J215.liveModeNow() === '';
/* ⑨ 5개 부채꼴 — 겹침 없음·화면 안 */
var def5 = { items:[{id:'a'},{id:'b'},{id:'c'},{id:'d'},{id:'e'}] };
var cases = [[200,650,400,800],[60,100,400,800],[340,700,400,800],[80,700,360,640],[300,520,360,640],[200,300,400,800]];
var fanOK = true, fanMin = 999, fanIn = true;
for(var c=0; c<cases.length; c++){
  var A = cases[c], LAY = J215.fanLayout(def5, A[0], A[1], A[2], A[3]);
  if(LAY.length !== 5) fanOK = false;
  for(var x=0; x<LAY.length; x++){
    if(LAY[x].x < 33 || LAY[x].x > A[2] - 33 || LAY[x].y < 33 || LAY[x].y > A[3] - 33) fanIn = false;
    for(var y=x+1; y<LAY.length; y++){
      var dx=LAY[x].x-LAY[y].x, dy=LAY[x].y-LAY[y].y, dd=Math.sqrt(dx*dx+dy*dy);
      if(dd < fanMin) fanMin = dd;
      if(dd < 62) fanOK = false;
    }
  }
}
__out.fan5 = fanOK && fanIn && fanMin >= 62;
__out.fanMin = Math.round(fanMin);
/* 실제 공항·입국심사 부채꼴 열기 — 5개/4개 아이콘 */
v215FanOpen(__els['v210AirFolder'], 'v210AirFolder');
var fi = __els['v215FanItems'].innerHTML;
__out.airFanN = fi.split('class="v215fanItem').length - 1;
__out.airFanCheap = fi.indexOf('data-v215-item="lounge"') >= 0 && fi.indexOf('data-v215-item="cheapFlight"') >= 0 && fi.indexOf('data-v215-item="lostbag"') >= 0 && fi.indexOf('data-v215-item="atm"') >= 0 && fi.indexOf('data-v215-item="drawer"') < 0;
v215FanClose();
v215FanOpen(__els['hubViewerBtn'], 'hubViewerBtn');
var fi2 = __els['v215FanItems'].innerHTML;
__out.immFanN = fi2.split('class="v215fanItem').length - 1;
__out.immFanStrict = fi2.indexOf('data-v215-item="immStrict"') >= 0 && fi2.indexOf('data-v215-item="customs"') >= 0 && fi2.indexOf('data-v215-item="vault"') >= 0 && fi2.indexOf('data-v215-item="drawer"') < 0 && fi2.indexOf('data-v215-item="immStrict"') < fi2.indexOf('data-v215-item="taxRefund"');
/* ⑩ 언어별 데이터 한글 0건 (비한국어) */
JSON.stringify(__out);
'''

MOCK = MOCK.replace('__V215_JS__', V215_JS).replace('__SAVED__', '{}')


def run():
    ctx = quickjs.Context()
    try:
        return json.loads(ctx.eval(MOCK))
    except Exception as e:
        check('quickjs 실행', False, str(e)[:500])
        return {}


o = run()
check('quickjs: 모드 칩 shop 선택 → 토스트 반투명 표시(.show) · 안내 문구 · 4.5초 뒤 페이드아웃 → 320ms 뒤 hidden',
      o.get('toast1Hidden') is False and o.get('toast1Text') == '제품·가격표를 비추고 셔터나 음성으로 물어보세요' and o.get('toast1Show') is True
      and o.get('toast1AfterFade') is False and o.get('toast1StillShown') is False and o.get('toast1Done') is True,
      str([o.get('toast1Hidden'), o.get('toast1AfterFade'), o.get('toast1Done')]))
check('quickjs: 일반 모드 토스트 문구 · liveToastShow', o.get('toastGeneral') == '비추는 화면을 셔터나 음성으로 물어보세요', str(o.get('toastGeneral')))
check('quickjs: 🛍️ AI 쇼핑 JSON → text 반환 · 카드 표시 · 제품명 · 350 THB → ≈ 13,300 KRW 환산 · 🟢 배지',
      o.get('shopText') == '가성비가 좋은 보조배터리예요.' and o.get('shopCardHidden') is False and o.get('shopHasProduct') is True
      and o.get('shopHasOrig') is True and o.get('shopHasConv') is True and o.get('shopBadgeGreen') is True,
      str([o.get('shopText'), o.get('shopHasConv'), o.get('shopBadgeGreen')]))
check('quickjs: v231 — 🛍️ AI 쇼핑은 링크가 기본 펼침(aria-expanded=true) · 네이버·쿠팡 URL 보임',
      o.get('shopLinkBtnOnly') is True)
check('quickjs: 「링크 열기」 탭 → 접힘 · 다시 탭 → ko 네이버 쇼핑+쿠팡 최저가 검색 링크 펼침(검색어 인코딩) · 링크 탭 → AND.openExternalUrl · 다시 탭 → 접힘',
      o.get('shopClosedOnce') is True and o.get('linksKo') is True and o.get('urlOpened') == 'https://m.coupang.com/nm/search?q=x' and o.get('linksClosed') is True,
      str([o.get('linksKo'), o.get('linksClosed')]))
check('quickjs: 신호등 판정 정규화 — red/expens → red · yellow/normal → yellow · green/cheap → green',
      o.get('vRed') == ['red', 'red'] and o.get('vYellow') == ['yellow', 'yellow'] and o.get('vGreen') == ['green', 'green'],
      str([o.get('vRed'), o.get('vYellow'), o.get('vGreen')]))
check('quickjs: 유저 언어별 통화 — ko KRW · en USD · ja JPY · zh CNY · th THB · vi VND · es EUR',
      o.get('curMap') == {'ko': 'KRW', 'en': 'USD', 'ja': 'JPY', 'zh': 'CNY', 'th': 'THB', 'vi': 'VND', 'es': 'EUR'}, str(o.get('curMap')))
mall = o.get('mall') or {}
exp_mall = {
    'ko': ['https://msearch.shopping.naver.com/search/all?query=', 'https://m.coupang.com/nm/search?q='],
    'en': ['https://www.amazon.com/s?k=', 'https://www.google.com/search?tbm=shop&q='],
    'ja': ['https://www.amazon.co.jp/s?k=', 'https://search.rakuten.co.jp/search/mall/'],
    'zh': ['https://so.m.jd.com/ware/search.action?keyword=', 'https://www.google.com/search?tbm=shop&q='],
    'th': ['https://www.lazada.co.th/catalog/?q=', 'https://shopee.co.th/search?keyword='],
    'vi': ['https://shopee.vn/search?keyword=', 'https://www.lazada.vn/catalog/?q='],
    'es': ['https://www.amazon.com/s?k=', 'https://listado.mercadolibre.com.mx/'],
}
check('quickjs: 7개 언어별 국민 쇼핑몰 2곳 링크 — 정확한 주소 + 검색어 인코딩',
      all(lg in mall and mall[lg][0].startswith(exp_mall[lg][0]) and mall[lg][1].startswith(exp_mall[lg][1])
          and (exp_mall[lg][0] + '%ED%85%8C%EC%8A%A4%ED%8A%B8%20%EC%83%81%ED%92%88') == mall[lg][0]
          and (exp_mall[lg][1] + '%ED%85%8C%EC%8A%A4%ED%8A%B8%20%EC%83%81%ED%92%88') == mall[lg][1] for lg in exp_mall),
      str(mall.get('ja')))
check('quickjs: en — 350 THB → 9.5 USD · English 라벨(Open links · In your currency · 🟢 Cheaper) · 카드 HTML 한글 0건 · Amazon+Google Shopping 펼침',
      o.get('enHasUsd') is True and o.get('enNoHangul') is True and o.get('enLinks') is True,
      str([o.get('enHasUsd'), o.get('enNoHangul'), o.get('enLinks')]))
check('quickjs: ja 1,430 JPY · zh 68.21 CNY · th 같으면 환산줄 없음 · vi 241,818 VND · es 8.87 EUR',
      o.get('jaConv') is True and o.get('zhConv') is True and o.get('thSame') is True and o.get('viConv') is True and o.get('esConv') is True,
      str([o.get('jaConv'), o.get('zhConv'), o.get('thSame'), o.get('viConv'), o.get('esConv')]))
check('quickjs: 🏷️ 가격·면세 JSON → 1,250 THB · 47,500 KRW · 🟡 보통 수준',
      o.get('priceText') == '현지에서는 보통 가격이에요.' and o.get('priceHas') is True)
check('quickjs: 🧾 택스 리펀드 — 태국 최소 2,000 THB·총 5,000 THB·P.P.10 + 3단계(①여권·서류 ②세관 도장·스캔 ③환급)',
      o.get('priceTaxTh') is True)
check('quickjs: 공항 기본값 — 태국 통화면 BKK 선택 · VAT Refund 세관·King Power 카운터 · 10개 공항 칩(ICN T1/T2·BKK·NRT·HND·KIX·CDG·SIN·TPE·LHR)',
      o.get('priceAirBkk') is True and o.get('priceAirList') is True)
check('quickjs: 공항 칩 KIX 탭 → KIX 세관(4층 출국장)·환급 위치로 바뀜',
      o.get('priceAirKix') is True)
check('quickjs: 가격표 통화 기준 국가 우선 — JPY → 일본 5,000 JPY·NRT·🔴 / EUR → 100.01 EUR·CDG·PABLO / USD → 미국 환급 없음·공항 없음',
      o.get('priceYen') is True and o.get('priceEur') is True and o.get('priceUsd') is True,
      str([o.get('priceYen'), o.get('priceEur'), o.get('priceUsd')]))
check('quickjs: KRW → 한국 15,000 KRW·ICN T1·CubeRefund / SGD → SIN / TWD → TPE / GBP → LHR',
      o.get('priceKrw') is True and o.get('priceSgd') is True and o.get('priceTwd') is True and o.get('priceGbp') is True,
      str([o.get('priceKrw'), o.get('priceSgd'), o.get('priceTwd'), o.get('priceGbp')]))
check('quickjs: 가격표 통화가 없으면 현재 국가(태국) 기준으로 택스 리펀드 카드 · JSON 아니어도 안내 · 신호등 없음',
      o.get('pricePlainText') == '가격표가 잘 안 보여요' and o.get('pricePlainTax') is True)
check('quickjs: v231 — 쇼핑 평문 답도 설명 속 상품명으로 폴백 카드+링크 · 모드 바꾸면 카드 정리 · v227 💊 약국 모드 = 🛡️ 여행자 보험 카드',
      o.get('shopPlainNoCard') is True and o.get('switchClears') is True and o.get('pharmInsCard') is True,
      str([o.get('shopPlainNoCard'), o.get('switchClears'), o.get('pharmInsCard')]))
check('quickjs: 💳 교통카드·패스 팁 — 제목 · 나라 칩 4개(TH/JP/KR/GL) · 현재 국가(JP) 자동 선택 · 모바일 Suica·PayPay·Google Maps·일본 팁',
      o.get('cardTitle') is True and o.get('cardChips') is True and o.get('cardJp') is True)
check('quickjs: 💳 태국 칩 → GLN·Grab·트래블월렛 + BTS·MRT 팁 / 한국 칩 → 삼성페이·카카오페이·카카오T / 미국·유럽 칩 → Uber·Google Wallet + Visa·Mastercard 팁 / FR 자동 → GL',
      o.get('cardTh') is True and o.get('cardKr') is True and o.get('cardGl') is True and o.get('cardFrGl') is True,
      str([o.get('cardTh'), o.get('cardKr'), o.get('cardGl'), o.get('cardFrGl')]))
check('quickjs: 💸 항공권 싼 시기 도구 — 제목 · 5개 지역 · 비수기/성수기 · 예매 시기·화/수 팁 · 네이버 항공권·트립닷컴·스카이스캐너·구글 플라이트',
      o.get('cfCur') == 'cheapFlight' and o.get('cfTitle') == '💸 항공권 싼 시기' and o.get('cfRegions') is True
      and o.get('cfTips') is True and o.get('cfLinks') is True,
      str([o.get('cfCur'), o.get('cfTitle'), o.get('cfRegions'), o.get('cfTips'), o.get('cfLinks')]))
check('quickjs: 🛂 까다로운 입국 대비 도구 — 제목 · US/KR/TH/AU 탭 · 미국 ESTA·$21·원어+발음+뜻·증빙 5개·실시간 통역 버튼',
      o.get('isTitle') == '🛂 까다로운 입국 대비' and o.get('isTabs') is True and o.get('isUs') is True,
      str([o.get('isTitle'), o.get('isTabs'), o.get('isUs')]))
check('quickjs: 입국 대비 탭 — 한국 K-ETA·한국어 원어+로마자 발음 / 태국 TDAC·태국어 원어+발음 / 호주 ETA·생물검역·영어 발음',
      o.get('isKr') is True and o.get('isTh') is True and o.get('isAu') is True,
      str([o.get('isKr'), o.get('isTh'), o.get('isAu')]))
check('quickjs: 🎤 현장 실시간 통역 버튼 → 도구 닫고 라이브 카메라 시작(startAiLive) · 모드 초기화',
      o.get('interpOpenedLive') is True)
check('quickjs: 5개 부채꼴 — 여러 허브 위치(가운데·모서리·좁은 폰)에서 겹침 없음(최소 간격 ≥ 62px) · 모두 화면 안',
      o.get('fan5') is True, 'minD=' + str(o.get('fanMin')))
check('quickjs: v234 다이어트 — 공항 부채꼴 4개(lounge·drawer 포함) / 입국심사 부채꼴 6개(immStrict → visa → taxRefund → …)',
      o.get('airFanN') == 6 and o.get('airFanCheap') is True and o.get('immFanN') == 6 and o.get('immFanStrict') is True,
      str([o.get('airFanN'), o.get('immFanN')]))

# ======================================================================
print('\n[⑥ 데이터 7개 국어 — 비한국어 한글 0건]')
DATA_JS = r'''
var __out = {};
var J = window.jb217;
function scan(arr){ var bad=[]; for(var i=0;i<arr.length;i++){ var a=arr[i]; var vals=[a.n, a.low, a.high, a.cus, a.cnt]; for(var j=0;j<vals.length;j++){ var v=vals[j]; if(v && v.length===7){ for(var k=1;k<7;k++){ if(/[\uac00-\ud7af]/.test(String(v[k]))) bad.push([a.key||a.cc||a.code, j, k]); } } } } return bad; }
__out.cheap = scan(J.cheap);
__out.pay = scan(J.pay);
__out.strict = scan(J.strict);
var taxBad=[]; for(var kk in J.taxFree){ var t=J.taxFree[kk]; if(!t || !t.n) continue; for(var k=1;k<7;k++){ if(/[\uac00-\ud7af]/.test(String(t.n[k]))) taxBad.push([kk,k]); } }
__out.tax = taxBad;
var apBad=[]; var aps=J.taxAirports; for(var i=0;i<aps.length;i++){ var a=aps[i]; var arr=[a.n,a.cus,a.cnt]; for(var j=0;j<arr.length;j++){ for(var k=1;k<7;k++){ if(/[\uac00-\ud7af]/.test(String(arr[j][k]))) apBad.push([a.key,j,k]); } } }
__out.air = apBad;
var payBad=[]; for(var i=0;i<J.pay.length;i++){ var a=J.pay[i]; for(var j=0;j<a.apps.length;j++){ if(/[\uac00-\ud7af]/.test(String(a.apps[j].n[1]))) payBad.push([a.key, a.apps[j].n[1]]); } }
__out.payApps = payBad;
__out.counts = [J.cheap.length, J.pay.length, J.strict.length, J.taxAirports.length, Object.keys(J.taxFree).length];
JSON.stringify(__out);
'''
try:
    dctx = quickjs.Context()
    dsrc = V215_JS + '\nvar window = {}; var document = {getElementById:function(){return null;}, body:{classList:{add:function(){},remove:function(){}}}}; var navigator={}; var localStorage={getItem:function(){return null;},setItem:function(){}}; var setTimeout=function(){return 1;}; var clearTimeout=function(){};\n' + DATA_JS
    # V215_JS 의 IIFE 는 null 가드라 괜찮지만 window/document 를 먼저 둬야 한다
    dsrc = 'var window = { addEventListener:function(){} }; var document = {getElementById:function(){return null;}, body:{classList:{add:function(){},remove:function(){}}}, documentElement:{clientWidth:400,clientHeight:800}}; var navigator={vibrate:function(){}}; var localStorage={getItem:function(){return null;},setItem:function(){}}; var setTimeout=function(){return 1;}; var clearTimeout=function(){}; var console={log:function(){}};\n' + V215_JS + '\n' + DATA_JS
    d = json.loads(dctx.eval(dsrc))
    check('데이터 크기 — 항공권 5개 지역 · 결제앱 4그룹 · 입국 7개국(v224 JP·EU·GB 추가) · 공항 10곳 · 택스리펀드 12개 국가/기타',
          d.get('counts') == [5, 4, 7, 10, 12], str(d.get('counts')))
    check('비한국어 데이터에 한글 0건 — 항공권·결제앱·입국 대비·택스 리펀드·공항',
          not any(d.get(k) for k in ['cheap', 'pay', 'strict', 'tax', 'air', 'payApps']),
          str([d.get('cheap'), d.get('pay'), d.get('strict'), d.get('tax'), d.get('air'), d.get('payApps')])[:200])
except Exception as e:
    check('데이터 한글 0건 quickjs', False, str(e)[:400])

# ======================================================================
print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('v217 모든 검사 통과 ✅')
