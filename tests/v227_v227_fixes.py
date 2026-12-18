# -*- coding: utf-8 -*-
"""v227 검사 — 사용자 실기기 피드백 4대 개선 + 공항 흡연실 전수 검증
  ① 🎯 맞춤 스팟 UI(+ 추가 입력칸·버튼 한 줄) · 관심사 탭 ✕ 삭제 · Gemini 그라운딩 thinkingBudget:0/maxOutputTokens 4096/429 재시도/JSON 보강
  ② 🏨 추천 숙소 TOP 5 가격대 현실화(최저가 200~500바트 · 나홀로 500~1,200바트)
  ③ 🌐 비자·전자허가 — 내 여권 국적(여권 정보 자동 → 앱 언어 기본 → 칩으로 변경) 기준 필터
  ④ 🛴 공유 킥보드·바이크 — 패키지명·앱 열기/Play 스토어 버튼
  ⑤ 💊 약국(라이브·증상 카드) 안 🛡️ 여행자 보험 청구 팁 & 바로가기 + 짐 체크리스트에 삼성화재·현대해상·DB·KB 추가
  ⑥ 🚬 공항 흡연실 30곳+ — 돈므앙 실내·보안검색 후 전면 금연 · 인천/나리타/하네다/방콕/히드로 등 2025~2026 검증
  ⑦ versionCode 230 / versionName 1.0.30 · v227 공지 7개 국어 맨 위 · esprima · assets 일치

  python3 tests/v227_v227_fixes.py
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


def func_src(src, name):
    i = src.find('function ' + name + '(')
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
    return src[i:]


# ======================================================================
print('\n[① 버전 · 공지 · esprima · assets 일치]')
vc = re.search(r'versionCode\s*=\s*(\d+)', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 230', vc is not None and int(vc.group(1)) == 230, vc.group(1) if vc else '')
check('gradle versionName 1.0.30', vn is not None and vn.group(1) == '1.0.30', vn.group(1) if vn else '')
check('푸터 1.0.30', '<div class="footver">June bee Version 1.0.30</div>' in html)
check('여행비서 버전 표기 1.0.30', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.30<', html) is not None)
check('appVersion 7개 국어 = 1.0.30 · 1.0.30 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.30'[^}]*es:'June bee Version 1\.0\.30'\}", html) is not None
      and html.count('1.0.30') == 9, str(html.count('1.0.30')))

cards = re.findall(r'✨ June bee v227 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v227 공지 카드 7장 추출', len(cards) == 7, str(len(cards)))
badc = [c[:24] for idx, c in enumerate(cards) if idx > 0 and HANGUL.search(c)]
check('v227 공지 비한국어 6장 한국어 0건', len(cards) == 7 and not badc, str(badc[:3]))
check('v227 공지가 각 언어 맨 위(v226 카드보다 앞) · v226 카드 7개 국어 유지',
      html.find('✨ June bee v229 ') < html.find('✨ June bee v227 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v230 " % lg) in html for lg in LANGS)
      and html.count('✨ June bee v226 ') == 7)
check('v227 한국어 공지 — 맞춤 스팟·✕·thinking·200~500바트·500~1,200바트·여권 국적·바이크·여행자 보험·공항 흡연실',
      len(cards) == 7 and all(k in cards[0] for k in ['내 직업·취향 맞춤 스팟', '+ 추가 입력칸·버튼 한 줄', '✕로 바로 삭제', 'thinking',
                                                       '200~500바트', '500~1,200바트', '여권 국적', '플레이 스토어 설치 버튼',
                                                       '여행자 보험 청구 팁', '삼성화재·현대해상·DB손해보험·KB손해보험', '돈므앙(DMK)', '실내·보안검색 후 전면 금연']),
      (cards[0][:70] if cards else ''))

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
print('\n[② 🎯 맞춤 스팟 UI — + 추가 입력칸/버튼 한 줄 · 관심사 탭 ✕ 삭제]')
check('+ 추가 한 줄 CSS — 입력칸 flex:1 1 0% · min-width:0 · width:auto!important',
      '.v218addrow{display:flex' in html and 'max-width:100%' in html
      and '.v218addrow .v215inp{flex:1 1 0%;width:auto !important;min-width:0' in html)
css_btn = cut('.v218addrow .v215btn{', '\n', html)
check('+ 추가 버튼 CSS — flex:0 0 auto · width:auto !important · white-space:nowrap (카드 밖으로 안 튀어나감)',
      'flex:0 0 auto' in css_btn and 'width:auto !important' in css_btn and 'white-space:nowrap' in css_btn and 'min-width:72px' in css_btn,
      css_btn[:90])
check('탭 ✕ 삭제 CSS — .v218tabwrap · .v227tabx (30px 최소 터치)',
      '.v218tabwrap{' in html and '.v227tabx{' in html and 'min-width:30px' in cut('.v227tabx{', '}', html))
check('v218TabsHtml — 탭마다 data-v227-tabdel ✕ 버튼 · aria-label/ title 7개 국어(v227TabDel)',
      'data-v227-tabdel="' in func_src(html, 'v218TabsHtml')
      and "v215T('v227TabDel'" in func_src(html, 'v218TabsHtml')
      and "v227TabDel:{ko:'{name} 관심사 삭제'" in html)
check('v218RemoveInterest 함수 · 클릭 위임(data-v227-tabdel) · jb218 노출',
      'function v218RemoveInterest(' in html and "n.getAttribute('data-v227-tabdel')" in html
      and 'v218RemoveInterest(v227td)' in html and 'removeInterest:v218RemoveInterest' in html)

# ======================================================================
print('\n[③ 🤖 그라운딩 — thinkingBudget:0 · maxOutputTokens 4096 · 429 재시도 · JSON 보강]')
gr_fn = func_src(html, 'v218GeminiGround')
check('v218GeminiGround — maxOutputTokens 최소 4096 · gemini-2.5 에 thinkingConfig thinkingBudget 0',
      'Math.max(Number(maxTokens) || 0, 4096)' in gr_fn and '/gemini-2\\.5/i.test(model)' in gr_fn
      and 'thinkingBudget: 0' in gr_fn and 'tools:[{ google_search:{} }]' in gr_fn)
check('v218GeminiGround — thinking 미지원 400 이면 빼고 재시도 · 429/5xx/네트워크 700ms 후 1회 재시도 · 다음 모델',
      '/thinking/i.test(msg)' in gr_fn and 'return attempt(idx, true, retried)' in gr_fn
      and 'v218Sleep(700)' in gr_fn and 'status === 429 || status >= 500' in gr_fn
      and 'attempt(idx + 1, false, false)' in gr_fn)
check('v218AskPlain 4096 · v218AskStructured 호출 2048→4096',
      'Math.max(Number(maxTokens) || 0, 4096)' in func_src(html, 'v218AskPlain')
      and 'v218AskStructured(prompt, 4096, v218ParseSpots)' in html
      and 'v218AskStructured(prompt, 4096, v218ParseHotels)' in html and '2048, v218Parse' not in html)
ex_fn = func_src(html, 'v218ExtractJson')
check('v218ExtractJson 보강 — 끝 쉼표 제거 재시도 · 잘린 JSON 마무리(마지막 } 까지 + ] })',
      "replace(/,\\s*([}\\]])/g, '$1')" in ex_fn and 'lastIndexOf' in ex_fn and "t += ']'" in ex_fn)
tg = cut("function tryGemini(idx, noThink){", "var next = isModelGone", html)
check('callAiProvider — gemini-2.5 에 thinkingBudget 0 · thinking 미지원 400 이면 필드 빼고 재시도',
      '/^gemini-2\\.5/i.test(model)' in tg and 'gc.thinkingConfig' in tg and '/thinking/i.test(String(err.apiMessage' in tg
      and 'tryGemini(idx, true)' in tg)

# ======================================================================
print('\n[④ 🏨 추천 숙소 가격대 현실화 — 최저가 200~500바트 · 나홀로 500~1,200바트]')
guide = cut('  var V218_PRICE_GUIDE = {', '\n  };', html)
check('V218_PRICE_GUIDE — value 200~500 THB(8,000~20,000원) · solo 500~1,200 THB(20,000~48,000원) · couple/family 현실 시세',
      'value:' in guide and '200–500 THB' in guide and '8,000–20,000 KRW' in guide
      and 'solo:' in guide and '500–1,200 THB' in guide and '20,000–48,000 KRW' in guide
      and 'couple:' in guide and '1,200–2,500 THB' in guide and 'family:' in guide and '1,500–3,000 THB' in guide)
hp_fn = func_src(html, 'v218HotelsPrompt')
check('v218HotelsPrompt — 유형별 가격 안내(V218_PRICE_GUIDE[tid]) 를 프롬프트에 포함 · 과한 가격 금지 문구',
      'V218_PRICE_GUIDE[tid]' in hp_fn and 'far too high' in hp_fn and 'never inflate' in hp_fn)
check('V218_HOTEL_TYPES q — value=최저가 호스텔/게스트하우스 · solo=1인실/부티크',
      "id:'value'" in html and 'only the cheapest genuinely good budget stays' in html
      and "id:'solo'" in html and 'clean private single rooms or budget boutique hotels' in html)

# ======================================================================
print('\n[⑤ 🌐 비자·전자허가 — 내 여권 국적 필터]')
visa_js = cut('  /* ==== v227 🌐 비자·전자허가 — 내 여권 국적별 필터 ====', '  function v215OnToolClick', html)
check('V227_LANG_NAT 기본 국적 매핑 — ko→KR en→US ja→JP zh→CN th→TH vi→VN es→ES',
      "var V227_LANG_NAT = { ko:'KR', ja:'JP', en:'US', zh:'CN', th:'TH', vi:'VN', es:'ES' };" in html)
check('V227_NATS 18개 국적(국기·7개 국어 이름) · 국적 정규화 별칭(KOR/대한민국/USA 등)',
      html.count("{ code:'") >= 18 and 'function v227NormNat(' in html and "'대한민국'" in html and "'UNITED STATES OF AMERICA'" in html)
check('V227_VISA_NEED — 미 ESTA(US)·한국 K-ETA(KR)·영국 ETA(GB)·캐나다 eTA(CA)·호주 ETA(AU)·베트남 e-Visa(VN 조건부) 등 18개 목적지',
      all(k in visa_js for k in ['US:[', 'KR:[', 'GB:[', 'CA:[', 'AU:[', 'VN:[', 'JP:', 'TH:', 'IN:', 'LK:', 'KE:', 'NZ:[', 'SG:', 'MY:', 'ID:', 'PH:', 'EG:', 'EU:['])
      and "var V227_VISA_COND = { VN:{ key:'v227CondVn45', nat:['KR'" in html)
check('국적별 정확성 — 한국 여권은 K-ETA 제외·미국 ESTA 필요 / 미국 여권은 미 ESTA 제외·한국 K-ETA 필요',
      "US:['KR','JP','ES','GB','FR','DE','AU','TW','SG','MY']" in visa_js
      and "KR:['US','JP','ES','GB','FR','DE','CA','AU','TW','SG','MY']" in visa_js)
check('여권 정보 자동 인식(jb169_vault_meta_v1.passport.nat) → 없으면 앱 언어 기준 → 직접 고른 국적(jb227_visa_nat_v1) 우선',
      'v227PassportNat' in html and 'jb169_vault_meta_v1' in html and 'jb227_visa_nat_v1' in html
      and "if(ov) return { code:ov, src:'override' };" in html
      and "if(pn) return { code:pn, src:'passport' };" in html
      and "return { code:v227LangNat(), src:'lang' };" in html)
check('상단 국적 칩 카드 — 내 여권 국적: {flag} {name} (변경) · 칩 목록(자동 + 18개국) · 7개 국어',
      "v224VisaNatBtn:{ko:'내 여권 국적: {flag} {name} (변경)'" in html
      and 'function v227VisaNatCardHtml(' in html and 'v224visaNatBtn' in html and 'v224visaNatChip' in html
      and "data-v227-nattoggle" in html and "data-v227-nat" in html)
check('v224HtmlVisa — 국적 기준 필터 + 조건부 안내(v227CondVn45) + 없을 때 안내(v224VisaNone) · 카드 수 표시',
      "if(!v227VisaNeed(v.key, nat.code)) continue;" in func_src(html, 'v224HtmlVisa')
      and 'v224VisaFiltered' in func_src(html, 'v224HtmlVisa') and 'v224VisaNone' in func_src(html, 'v224HtmlVisa')
      and 'v227VisaCondKey(v && v.key, v227VisaNatNow().code)' in func_src(html, 'v224VisaRow'))
check('국적 칩 클릭 위임(data-v227-nat · data-v227-nattoggle) → localStorage 저장 · 즉시 다시 그리기',
      "n.getAttribute('data-v227-nat')" in html and 'v227VisaSetNat(v227nat)' in html
      and 'function v227VisaSetNat(' in html and 'function v227VisaRedraw(' in html)

# ======================================================================
print('\n[⑥ 🛴 공유 킥보드·바이크 — 패키지명 · 앱 열기/Play 스토어 버튼]')
bike = cut('  var V227_KICK_APPS = {', '  var V215_KICK = {', html)
need_pkgs = ['com.grabtaxi.passenger', 'ee.mtakso.client', 'com.limebike', 'sc.luup.luup', 'jp.hellocycling.hellocycling',
             'tw.com.youbike.plus', 'com.gogoro.goshare', 'com.wemoscooter', 'io.gbike.gcooter', 'com.co.swing',
             'com.escooterapp', 'com.dki.spb_android', 'com.kakao.taxi', 'com.ytyiot.ebike.anywheel', 'com.hellobike.anole',
             'co.bird.android', 'com.ridedott.rider', 'com.tier.app', 'com.gojek.app', 'xyz.be.customer', 'com.gsm.customer',
             'com.sankuai.meituan', 'com.eg.android.AlipayGphone', 'com.joyride.rider', 'com.angkas.customer', 'com.moveit.app.customer']
check('V227_KICK_APPS — 요청 앱 패키지명 모두 매핑 (%d개: Grab·Bolt·Lime·LUUP·HELLO CYCLING·YouBike·GoShare·WeMo·지쿠터·스윙·Beam·따릉이·카카오T·Anywheel·HelloRide·Bird·Dott·Tier·Gojek·Be·Xanh SM 등)' % len(need_pkgs),
      all(p in bike for p in need_pkgs), str([p for p in need_pkgs if p not in bike][:4]))
kick_fn = func_src(html, 'v215HtmlKick')
check('v215HtmlKick — 앱 열기(data-v215-act="app" data-v215-pkg) · Play 스토어(v224StoreUrl) 버튼 · 안내 문구',
      'data-v215-act="app"' in kick_fn and 'data-v215-pkg="' in kick_fn and 'v224StoreUrl(A.pkg)' in kick_fn
      and "v215T('v227OpenApp')" in kick_fn and "v215T('v227PlayStore')" in kick_fn and "v215T('v227KickHint')" in kick_fn)
check('V215_KICK 나라별 앱 키 — TH·JP·VN·TW·KR·SG·HK·MY·ID·PH·US·EU·AU·CN', all(k in cut('  var V215_KICK = {', '\n  };', html) for k in ['TH:', 'JP:', 'VN:', 'TW:', 'KR:', 'SG:', 'HK:', 'MY:', 'ID:', 'PH:', 'US:', 'EU:', 'AU:', 'CN:']))
check('기존 kick 문자열 유지 — LUUP·Anywheel·YouBike 2.0·GrabBike·V215_RENT_LINKS·SimplyGo·Octopus',
      all(x in html for x in ['LUUP', 'Anywheel', 'YouBike 2.0', 'GrabBike', 'V215_RENT_LINKS', 'SimplyGo', 'Octopus']))

# ======================================================================
print('\n[⑦ 💊 🛡️ 여행자 보험 — 약국 안 바로가기 + 주요 보험사 4곳 추가]')
ins = cut('  var V227_INSURERS = [', '  var V227_INS_GLOBAL = [', html)
need_ins = ['https://www.mibankins.com/travel', 'https://kakaopayinscorp.co.kr/products/FAA001', 'https://www.assistcard.co.kr/',
            'https://direct.samsungfire.com/m/fp/overseas.html', 'https://direct.hi.co.kr/service.do?m=e3a371efbe',
            'https://www.directdb.co.kr/product/gnrl/custinfoGnrl.do?pdcDvcd=g_ov_trvl&searchPdcCd=10543',
            'https://direct.kbinsure.co.kr/home/']
check('V227_INSURERS 7곳 — 마이뱅크·카카오페이손해보험·어시스트카드 + 삼성화재·현대해상·DB손해보험·KB손해보험 공식 링크',
      all(u in ins for u in need_ins) and len(need_ins) == 7, str([u for u in need_ins if u not in ins][:2]))
gl = cut('  var V227_INS_GLOBAL = [', '  ];', html)
check('V227_INS_GLOBAL — 외국어 유저용 글로벌 5곳(SafetyWing·World Nomads·Allianz Travel·AXA Travel·Heymondo)',
      all(x in gl for x in ['SafetyWing', 'World Nomads', 'Allianz Travel', 'AXA Travel', 'Heymondo'])
      and 'https://safetywing.com/nomad-insurance' in gl)
ins_fn = func_src(html, 'v227InsCardHtml')
check('v227InsCardHtml — live/pack/full 모드 · 제목(🛡️ 여행자 보험 청구 팁 & 바로가기) · 청구 팁 4개 · 보험 버튼(data-v215-act="url")',
      "mode === 'live'" in ins_fn and "mode === 'pack'" in ins_fn and "v215T('v227InsTitle')" in ins_fn
      and 'v227InsTipsBody' in ins_fn and "v215T('v227InsTip' + i)" in func_src(html, 'v227InsTipsBody')
      and 'data-v215-act="url"' in func_src(html, 'v227InsBtnHtml'))
check('약국 화면 연결 — 🎥 라이브 💊 약국 모드 카드(v227InsCardLive) · 🏥 약국·병원 증상 카드 도구(v227InsCardFull)',
      "if(lm0 === 'pharm' && !mode) h += v227InsCardHtml('live');" in func_src(html, 'v217LiveCardHtml')
      and "if(m === 'pharm'){ try{ v217LiveCardPaint(); }catch(eV217p){} }" in html
      and "if(mode === 'pharm'){ V217_LIVE = {" in func_src(html, 'v217LiveTake')
      and "v227InsCardHtml('full') + '<p class=\"v215sub\">' + v215Esc(v215T('symHint'))" in html)
check('짐 체크리스트에도 추가(v227InsCardPack — 삼성화재·현대해상·DB·KB 4곳을 v219 3곳 아래에) · v219 원본은 유지',
      "v219SvcCardHtml('pack') + '</div>' + v227InsCardHtml('pack') + v215Note()" in html
      and 'var list = pack ? V227_INSURERS.slice(3) : V227_INSURERS;' in ins_fn
      and "v227InsMoreH:{ko:'➕ 주요 국내 보험사 더보기" in html)
check('라이브 카드 클릭 위임 — data-v215-act="url" → v215OpenUrl · v217LiveCardClick',
      "getAttribute('data-v215-act')" in func_src(html, 'v217LiveCardClick')
      and "v215OpenUrl(String(n.getAttribute('data-v215-val') || ''))" in func_src(html, 'v217LiveCardClick'))
check('여행자 보험 i18n 7개 국어 키 — v227InsTitle·Sub·TipH·Tip1~4·KorH·MoreH·GlobalH·Note·삼성/현대/DB/KB',
      all(k in html for k in ['v227InsTitle', 'v227InsSub', 'v227InsTipH', 'v227InsTip1', 'v227InsTip2', 'v227InsTip3', 'v227InsTip4',
                              'v227InsKorH', 'v227InsMoreH', 'v227InsGlobalH', 'v227InsNote', 'v227InsSamsung', 'v227InsHyundai',
                              'v227InsDb', 'v227InsKb']))

# ======================================================================
print('\n[⑧ 🚬 공항 흡연실 전수 검증 — 돈므앙 실내·보안검색 후 전면 금연 · 30곳+ 7개 국어 메모]')
_air = cut('  var V215_AIRPORTS = [', '  /* ---- v215 데이터 ③', html)
air_ctx = quickjs.Context()
air_src = cut('  var V227_SM = {', '  /* ---- v215 데이터 ③', html)
air_ctx.eval('var V224_VISA = [];' + air_src)
airports = json.loads(air_ctx.eval('JSON.stringify(V215_AIRPORTS)'))
codes = [a['code'] for a in airports]
check('공항 흡연실 데이터 20~40곳 (v227 터미널별 분리)', 20 <= len(airports) <= 40, str(len(airports)))
need_codes = ['ICN', 'GMP', 'PUS', 'CJU', 'NRT', 'HND', 'KIX', 'FUK', 'CTS', 'BKK', 'DMK', 'HKT', 'CNX', 'DAD', 'HAN', 'SGN',
              'SIN', 'TPE', 'HKG', 'KUL', 'MNL', 'DPS', 'DXB', 'SYD', 'LAX', 'CDG', 'LHR', 'PVG']
check('주요 공항 코드 모두 포함', all(c in codes for c in need_codes), str([c for c in need_codes if c not in codes]))

dmk = [a for a in airports if a['code'] == 'DMK']
dmk_ok = False
if dmk and dmk[0].get('spots'):
    sp = dmk[0]['spots']
    none_sp = [x for x in sp if x.get('zone') == 'none']
    dmk_ok = (len(none_sp) >= 1 and '전면 금연' in (none_sp[0].get('zt') or {}).get('ko', '')
              and all(x.get('zone') != 'air' for x in sp)
              and any(x.get('zone') == 'land' and x.get('fl') == '3F' and 'Door 8' in (x.get('gates') or '') for x in sp)
              and any(x.get('zone') == 'land' and x.get('fl') == '1F' for x in sp)
              and any(x.get('zone') == 'land' and 'Door 10' in (x.get('gates') or '') for x in sp))
check('돈므앙(DMK) — 실내·보안검색 후 흡연실 없음(전면 금연) · 보안검색 전 실외 3F Door 8 · 1F · T2 1F Door 10 (zone air 0건)',
      dmk_ok, str([(x.get('zone'), x.get('fl'), x.get('gates')) for x in (dmk[0]['spots'] if dmk else [])]))

icn1 = [a for a in airports if a['code'] == 'ICN' and 'T1' in a['name']]
icn2 = [a for a in airports if a['code'] == 'ICN' and 'T2' in a['name']]
icn_ok = (icn1 and any(x.get('fl') == '3F' and x.get('gates') == '9 · 12 · 15 · 40 · 45' for x in icn1[0]['spots'])
          and any('108 · 112 · 127' == x.get('gates') for x in icn1[0]['spots'])
          and icn2 and any(x.get('fl') == '3F' and '208' in (x.get('gates') or '') and '291' in (x.get('gates') or '') for x in icn2[0]['spots'])
          and any(x.get('fl') == '2F' and x.get('gates') == '212 · 287' for x in icn2[0]['spots']))
check('인천 T1 3F 9·12·15·40·45 + 탑승동 108·112·127 · T2 3F 208~291 + 2F 212·287 (2025~2026 검증 · 4F 11·25·29·42 삭제)',
      bool(icn_ok) and '11 · 25 · 29 · 42' not in _air and '231 · 249 · 268' not in _air)

bad7, nohang, badzone = [], [], []
for a in airports:
    for x in a.get('spots', []):
        if x.get('zone') not in ('air', 'land', 'none'):
            badzone.append((a['code'], x.get('zone')))
        for key in ('note', 'zt'):
            o = x.get(key)
            if not o:
                continue
            for lg in LANGS:
                if not (o.get(lg) or '').strip():
                    bad7.append((a['code'], key, lg))
                elif lg != 'ko' and HANGUL.search(o[lg]):
                    nohang.append((a['code'], key, lg))
check('모든 공항 메모(note·zt) 7개 국어 값 · 비한국어 한글 0건 · zone 은 air/land/none 만',
      not bad7 and not nohang and not badzone, str((bad7[:3], nohang[:3], badzone[:3])))
zones_air = sum(1 for a in airports for x in a.get('spots', []) if x.get('zone') == 'air')
zones_land = sum(1 for a in airports for x in a.get('spots', []) if x.get('zone') == 'land')
zones_none = sum(1 for a in airports for x in a.get('spots', []) if x.get('zone') == 'none')
check('존 분포 — 보안검색 후(air) · 보안검색 전 실외(land) · 없음(none) 모두 존재',
      zones_air > 15 and zones_land > 8 and zones_none >= 5, 'air=%d land=%d none=%d' % (zones_air, zones_land, zones_none))
for code, kw in [('LHR', '금연'), ('SYD', '환승'), ('HKG', 'Sky Garden'), ('KUL', 'C11'), ('MNL', '113'), ('DXB', 'A2'),
                 ('SIN', 'Cactus'), ('PVG', '68~69'), ('CDG', 'K31'), ('LAX', '130'), ('BKK', 'Door 1'), ('NRT', 'Ploom')]:
    ok = False
    for a in airports:
        if a['code'] == code and kw in json.dumps(a, ensure_ascii=False):
            ok = True
    check('검증 데이터 %s — %s' % (code, kw), ok)
render = func_src(html, 'v215HtmlSmoke')
check('v215HtmlSmoke 렌더러 — zone none(빨간 태그) · zt/note 7개 국어(v224Pick) · 게이트 숫자일 때만 "게이트 " 접두',
      "s.zone === 'none'" in render and 'v227tagNo' in render and 'v224Pick(s.note)' in render
      and 'v224Pick(s.zt)' in render and '/^\\d/.test(s.gates)' in render)
check('공항 흡연실 주의 문구 — 전자담배·가열식 담배도 같은 규정(v227SmokeVape) 7개 국어', "v227SmokeVape:{ko:'전자담배·가열식 담배도 같은 규정" in html)

# ======================================================================
print('\n[⑨ quickjs — 탭 ✕ · 그라운딩 재시도/thinking · 비자 필터 · 바이크 버튼 · 약국 보험 카드]')
_s = html.find('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴 · 🌤️ 날씨/🆘 SOS 퀵 메뉴 · 비상 연락처 · 라이브 HUD')
_e = html.find('/* ==== /v215 ==== */', _s)
V215_JS = html[_s:_e]
check('v215~v227 JS 블록 추출', len(V215_JS) > 120000 and 'function v227InsCardHtml' in V215_JS
      and 'function v227VisaNatCardHtml' in V215_JS, str(len(V215_JS)))

v218src = open(os.path.join(HERE, 'v218_interests_and_hotels.py'), encoding='utf-8').read()
_a = v218src.index("MOCK = r'''") + len("MOCK = r'''")
_b = v218src.index("'''", _a)
MOCK = v218src[_a:_b]


def flush(ctx, n=800):
    for _ in range(n):
        try:
            if not ctx.execute_pending_job():
                break
        except Exception as e:
            print('   job err', str(e)[:160])
            break


ctx = quickjs.Context()
ctx.eval(MOCK)
ctx.eval(V215_JS)
flush(ctx)

S1 = r'''
__out = {};
var J215 = window.jb215, J218 = window.jb218, J227 = window.jb227;
__out.has227 = (typeof J227 === 'object' && J227 !== null && typeof J227.visaSetNat === 'function');
J218.toggleInterest('arch');
var t1 = J218.tabsHtml();
__out.tabHasX = t1.indexOf('data-v227-tabdel="arch"') >= 0 && t1.indexOf('aria-label="') >= 0;
__out.tabKeep = t1.indexOf('data-v218-tab="arch"') >= 0;
J218.setTab('arch');
J215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v227-tabdel' ? 'arch' : null; } } });
var t2 = J218.tabsHtml();
__out.tabRemoved = t2.indexOf('data-v227-tabdel="arch"') < 0;
__out.rm = J218.removeInterest('arch');
JSON.stringify(__out);
'''
d1 = json.loads(ctx.eval(S1))
check('quickjs: J227 초기화 · 탭에 data-v227-tabdel ✕ + aria-label · 클릭으로 arch 관심사 삭제',
      d1.get('has227') is True and d1.get('tabHasX') is True and d1.get('tabKeep') is True and d1.get('tabRemoved') is True and d1.get('rm') is False, str(d1))

S2a = r'''
__out = {};
GEMINI_MODELS = ['gemini-2.5-flash-lite'];
var __calls = [], __rseq = [];
fetch = function(u, o){ __calls.push({ u:String(u), body:JSON.parse(o.body) }); var r = __rseq.shift() || { status:200, body:'{}' }; return Promise.resolve({ ok:(r.status>=200&&r.status<300), status:r.status, text:function(){ return Promise.resolve(r.body); } }); };
function __ok(txt){ return { status:200, body:JSON.stringify({ candidates:[{ content:{ parts:[{ text:txt }] }, groundingMetadata:{} }] }) }; }
__rseq = [__ok('{"spots":[]}')];
v218GeminiGround('prompt', 'KEY', 2048).then(function(r){ __out.ok1 = r && r.text; }, function(e){ __out.err1 = String(e && e.message || e); });
JSON.stringify(__out);
'''
ctx.eval(S2a)
flush(ctx)
d2a = json.loads(ctx.eval('JSON.stringify(__out)'))
calls = json.loads(ctx.eval('JSON.stringify(__calls.map(function(c){ return c.body; }))'))
b0 = calls[0] if calls else {}
gc0 = b0.get('generationConfig', {})
check('quickjs: gemini-2.5 그라운딩 — maxOutputTokens 4096 · thinkingConfig.thinkingBudget 0 · tools google_search',
      d2a.get('ok1') == '{"spots":[]}' and gc0.get('maxOutputTokens') == 4096
      and gc0.get('thinkingConfig', {}).get('thinkingBudget') == 0
      and b0.get('tools') == [{'google_search': {}}], str(gc0))

S2b = r'''
__out = {}; __calls = [];
__rseq = [{ status:429, body:'{"error":{"message":"Resource exhausted"}}' }, __ok('{"spots":[{"name":"A"}]}')];
v218GeminiGround('prompt', 'KEY', 4096).then(function(r){ __out.ok2 = r && r.text; }, function(e){ __out.err2 = String(e && e.message || e); });
JSON.stringify(__out);
'''
ctx.eval(S2b)
flush(ctx)
ctx.eval('__runTimers(0, 5000);')
flush(ctx)
d2b = json.loads(ctx.eval('JSON.stringify(__out)'))
ncalls = ctx.eval('__calls.length')
check('quickjs: 429 일시 실패 → 700ms 백오프 1회 재시도 후 성공(2회 호출)', d2b.get('ok2') == '{"spots":[{"name":"A"}]}' and ncalls == 2, '%s calls=%s' % (d2b.get('ok2'), ncalls))

S2c = r'''
__out = {}; __calls = [];
__rseq = [{ status:400, body:'{"error":{"message":"Invalid JSON payload received. Unknown name \\"thinkingConfig\\""}}' }, __ok('{"spots":[]}')];
v218GeminiGround('prompt', 'KEY', 4096).then(function(r){ __out.ok3 = r && r.text; }, function(e){ __out.err3 = String(e && e.message || e); });
JSON.stringify(__out);
'''
ctx.eval(S2c)
flush(ctx)
d2c = json.loads(ctx.eval('JSON.stringify(__out)'))
c2 = json.loads(ctx.eval('JSON.stringify(__calls.map(function(c){ return c.body.generationConfig; }))'))
check('quickjs: thinkingConfig 미지원 400 → 필드 빼고 같은 모델 재시도 성공',
      d2c.get('ok3') == '{"spots":[]}' and len(c2) == 2 and 'thinkingConfig' in (c2[0] or {}) and 'thinkingConfig' not in (c2[1] or {}), str(c2))

S2d = r'''
__out = {}; __calls = [];
__rseq = [{ status:400, body:'{"error":{"message":"API key not valid. Please pass a valid API key."}}' }];
v218GeminiGround('prompt', 'KEY', 4096).then(function(r){ __out.ok4 = r && r.text; }, function(e){ __out.err4 = String(e && e.message || e); });
JSON.stringify(__out);
'''
ctx.eval(S2d)
flush(ctx)
d2d = json.loads(ctx.eval('JSON.stringify(__out)'))
nc4 = ctx.eval('__calls.length')
check('quickjs: 일반 400(키 오류)은 재시도 없이 즉시 실패(1회 호출)', ('err4' in d2d) and nc4 == 1, 'calls=%s err=%s' % (nc4, d2d.get('err4')))

S3 = r'''
__out = {};
__out.trail = v218ExtractJson('{"spots":[{"name":"A"},]}');
__out.trunc = v218ExtractJson('{"spots":[{"name":"A","rating":"4.5"},{"name":"B","rating":"4.2"}');
__out.bad = v218ExtractJson('not json');
__out.plain = v218ExtractJson('노이즈 {"spots":[{"name":"C"}]} 끝');
JSON.stringify(__out);
'''
d3 = json.loads(ctx.eval(S3))
check('quickjs: v218ExtractJson — 끝 쉼표 보정 · 중간에 잘린 JSON 마무리 · JSON 아님 null · 앞뒤 노이즈 무시',
      d3.get('trail') and len(d3['trail'].get('spots', [])) == 1 and d3.get('trunc') and len(d3['trunc'].get('spots', [])) == 2
      and d3.get('bad') is None and d3.get('plain', {}).get('spots', [{}])[0].get('name') == 'C', str(d3)[:200])

S4 = r'''
__out = {};
var K = J227;
localStorage.removeItem('jb169_vault_meta_v1'); localStorage.removeItem('jb227_visa_nat_v1'); uiLang = 'ko';
__out.langKo = K.visaNatNow();
uiLang = 'ja'; __out.langJa = K.visaNatNow(); uiLang = 'ko';
localStorage.setItem('jb169_vault_meta_v1', JSON.stringify({ passport:{ nat:'USA' } }));
__out.psUs = K.visaNatNow();
__out.norm1 = K.normNat('KOR'); __out.norm2 = K.normNat('Republic of Korea'); __out.norm3 = K.normNat('INDONESIA'); __out.norm4 = K.normNat('IND');
localStorage.setItem('jb227_visa_nat_v1', 'KR');
__out.ovKr = K.visaNatNow();
__out.need_kr_keta = K.visaNeed('KR', 'KR'); __out.need_us_esta_kr = K.visaNeed('US', 'KR'); __out.need_kr_esta_us = K.visaNeed('US', 'US');
__out.need_us_keta_us = K.visaNeed('KR', 'US'); __out.need_vn_kr = K.visaNeed('VN', 'KR'); __out.cond_vn_kr = K.visaCond.VN.nat.indexOf('KR') >= 0;
__out.need_vn_cn = K.visaNeed('VN', 'CN'); __out.need_eu_kr = K.visaNeed('EU', 'KR');
localStorage.removeItem('jb227_visa_nat_v1'); localStorage.removeItem('jb169_vault_meta_v1');
var hKr = v224HtmlVisa();
__out.htmlNat = hKr.indexOf('v224visaNat') >= 0 && hKr.indexOf('내 여권 국적: 🇰🇷 한국 (변경)') >= 0;
__out.cntKr = (hKr.match(/<div class="v224visaCard"/g) || []).length;
__out.hasKetaKr = hKr.indexOf('대한민국 (K-ETA)') >= 0;
__out.hasEstaKr = hKr.indexOf('ESTA') >= 0;
localStorage.setItem('jb169_vault_meta_v1', JSON.stringify({ passport:{ nat:'USA' } }));
var hUs = v224HtmlVisa();
__out.cntUs = (hUs.match(/<div class="v224visaCard"/g) || []).length;
__out.usNatBtn = hUs.indexOf('내 여권 국적: 🇺🇸 미국 (변경)') >= 0;
__out.usPassportNote = hUs.indexOf('여권 정보에 등록된 국적') >= 0;
K.visaSetNat('TH');
__out.ovTh = K.visaNatNow();
localStorage.removeItem('jb169_vault_meta_v1'); localStorage.removeItem('jb227_visa_nat_v1');
JSON.stringify(__out);
'''
d4 = json.loads(ctx.eval(S4))
check('quickjs: 기본 국적 — 앱 언어(ko→KR · ja→JP) · 여권 정보(USA→US) 자동 인식 · 직접 선택(jb227_visa_nat_v1) 우선',
      d4.get('langKo') == {'code': 'KR', 'src': 'lang'} and d4.get('langJa') == {'code': 'JP', 'src': 'lang'}
      and d4.get('psUs') == {'code': 'US', 'src': 'passport'} and d4.get('ovKr') == {'code': 'KR', 'src': 'override'}
      and d4.get('ovTh') == {'code': 'TH', 'src': 'override'}, str([d4.get('langKo'), d4.get('psUs'), d4.get('ovKr')]))
check('quickjs: 국적 정규화 — KOR·Republic of Korea→KR · INDONESIA→ID · IND→IN',
      d4.get('norm1') == 'KR' and d4.get('norm2') == 'KR' and d4.get('norm3') == 'ID' and d4.get('norm4') == 'IN',
      str([d4.get('norm1'), d4.get('norm2'), d4.get('norm3'), d4.get('norm4')]))
check('quickjs: 한국 여권 — K-ETA 제외 · 미국 ESTA 포함 · 베트남 조건부 · EU ETIAS 포함 / 미국 여권 — ESTA 제외 · 한국 K-ETA 포함',
      d4.get('need_kr_keta') is False and d4.get('need_us_esta_kr') is True and d4.get('need_kr_esta_us') is False
      and d4.get('need_us_keta_us') is True and d4.get('need_vn_kr') is True and d4.get('cond_vn_kr') is True
      and d4.get('need_vn_cn') is True and d4.get('need_eu_kr') is True)
check('quickjs: 비자 화면 렌더 — 상단 국적 카드(내 여권 국적: 🇰🇷 한국 (변경)) · 한국 여권 K-ETA 미표시·ESTA 표시 · 미국 여권 수/버튼/여권정보 문구',
      d4.get('htmlNat') is True and d4.get('hasKetaKr') is False and d4.get('hasEstaKr') is True
      and (d4.get('cntKr') or 0) >= 12 and d4.get('cntUs') != d4.get('cntKr') and d4.get('usNatBtn') is True and d4.get('usPassportNote') is True,
      'cntKr=%s cntUs=%s hasKeta=%s' % (d4.get('cntKr'), d4.get('cntUs'), d4.get('hasKetaKr')))

S5 = r'''
__out = {};
__cc = 'TH'; uiLang = 'ko';
v215ToolOpen('kick');
var kh = __els['v215ToolScroll'].innerHTML;
__out.kickGrab = kh.indexOf('data-v215-act="app"') >= 0 && kh.indexOf('data-v215-pkg="com.grabtaxi.passenger"') >= 0
  && kh.indexOf('https://play.google.com/store/apps/details?id=com.grabtaxi.passenger') >= 0;
__out.kickHint = kh.indexOf('📱 앱 열기') >= 0;
J215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-kickcc' ? 'JP' : null; } } });
var kj = __els['v215ToolScroll'].innerHTML;
__out.kickJp = kj.indexOf('data-v215-pkg="sc.luup.luup"') >= 0 && kj.indexOf('data-v215-pkg="jp.hellocycling.hellocycling"') >= 0;
J215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-kickcc' ? 'TW' : null; } } });
var kt = __els['v215ToolScroll'].innerHTML;
__out.kickTw = kt.indexOf('data-v215-pkg="tw.com.youbike.plus"') >= 0 && kt.indexOf('data-v215-pkg="com.gogoro.goshare"') >= 0;
J215.liveMode('pharm');
var lc = __els['v217LiveCard'].innerHTML;
__out.liveHasIns = lc.indexOf('v227InsCardLive') >= 0 && lc.indexOf('여행자 보험 청구 팁') >= 0
  && lc.indexOf('data-v227-ins="samsung"') >= 0 && lc.indexOf('data-v227-ins="hyundai"') >= 0
  && lc.indexOf('data-v227-ins="dbins"') >= 0 && lc.indexOf('data-v227-ins="kbins"') >= 0
  && lc.indexOf('data-v227-ins="mybank"') >= 0 && lc.indexOf('data-v227-ins="kakaoins"') >= 0 && lc.indexOf('data-v227-ins="assistcard"') >= 0;
__out.liveUrls = lc.indexOf('https://direct.samsungfire.com/m/fp/overseas.html') >= 0 && lc.indexOf('https://direct.kbinsure.co.kr/home/') >= 0;
__out.liveHidden = __els['v217LiveCard'].hidden;
J215.liveMode('');
v215ToolOpen('symptom');
var sy = __els['v215ToolScroll'].innerHTML;
__out.symIns = sy.indexOf('v227InsCardFull') >= 0 && sy.indexOf('data-v227-ins="samsung"') >= 0 && sy.indexOf('data-v227-ins="kbins"') >= 0;
v215ToolOpen('pack');
var pk = __els['v215ToolScroll'].innerHTML;
__out.packIns = pk.indexOf('v227InsCardPack') >= 0 && pk.indexOf('data-v227-ins="samsung"') >= 0
  && pk.indexOf('data-v227-ins="kbins"') >= 0 && pk.indexOf('v219PackSvcWrap') >= 0;
__out.packHasOld = pk.indexOf('v227InsCardPack') > pk.indexOf('v219PackSvcWrap');
uiLang = 'en';
var le = J227.insCardHtml('live');
__out.enGlobal = le.indexOf('SafetyWing') >= 0 && le.indexOf('World Nomads') >= 0 && le.indexOf('Claim tips') >= 0;
uiLang = 'ko';
JSON.stringify(__out);
'''
d5 = json.loads(ctx.eval(S5))
check('quickjs: 🛴 바이크 화면 — TH 기본 Grab 앱 버튼(pkg · Play 스토어 URL) · JP 칩 LUUP/HELLO CYCLING · TW 칩 YouBike/GoShare',
      d5.get('kickGrab') is True and d5.get('kickHint') is True and d5.get('kickJp') is True and d5.get('kickTw') is True, str(d5)[:220])
check('quickjs: 🎥 라이브 💊 약국 모드 — 🛡️ 여행자 보험 카드(청구 팁 · 7개 보험사 링크) 표시',
      d5.get('liveHasIns') is True and d5.get('liveUrls') is True and d5.get('liveHidden') is False, str([d5.get('liveHasIns'), d5.get('liveUrls'), d5.get('liveHidden')]))
check('quickjs: 🏥 약국·병원 증상 카드 도구 · 🎒 짐 체크리스트(v219 3곳 아래 v227InsCardPack) 모두에 보험 카드',
      d5.get('symIns') is True and d5.get('packIns') is True and d5.get('packHasOld') is True, str([d5.get('symIns'), d5.get('packIns'), d5.get('packHasOld')]))
check('quickjs: 외국어(en) — 글로벌 여행자 보험(SafetyWing·World Nomads) 함께 표시', d5.get('enGlobal') is True)

i18n_txt = cut('  var V215_I18N = {', '\n  };', html)
v227_keys = ['v227TabDel', 'v224VisaNatHead', 'v224VisaNatBtn', 'v224VisaNatPick', 'v224VisaNatAutoOpt', 'v224VisaNatFromPassport',
             'v224VisaNatFromLang', 'v224VisaNatOverride', 'v224VisaFiltered', 'v224VisaNone', 'v227CondVn45',
             'v227InsTitle', 'v227InsSub', 'v227InsTipH', 'v227InsTip1', 'v227InsTip2', 'v227InsTip3', 'v227InsTip4',
             'v227InsKorH', 'v227InsMoreH', 'v227InsGlobalH', 'v227InsNote', 'v227InsSamsung', 'v227InsHyundai', 'v227InsDb', 'v227InsKb',
             'v227OpenApp', 'v227PlayStore', 'v227KickHint', 'v227ZoneNo', 'v227ZoneOut', 'v227SmokeVape']
starts = [(m.start(), m.group(1)) for m in re.finditer(r'^\s{4}(\w+):\{', i18n_txt, re.M)]
allkeys = [k for _, k in starts]
missing = [k for k in v227_keys if k not in allkeys]
bad7k, nohangk = [], []
for idx, (pos, k) in enumerate(starts):
    if k not in v227_keys:
        continue
    end = starts[idx + 1][0] if idx + 1 < len(starts) else len(i18n_txt)
    body = i18n_txt[pos:end]
    for lg in LANGS:
        mm = re.search(r"(?:^|[,{\s])%s:\s*'((?:[^'\\]|\\.)*)'" % lg, body, re.S)
        if not mm or not mm.group(1).strip():
            bad7k.append((k, lg))
        elif lg != 'ko' and HANGUL.search(mm.group(1)):
            nohangk.append((k, lg))
check('V227 새 i18n 키 %d개 · 모든 키 7개 국어 값 · 비한국어 한글 0건' % len(v227_keys),
      not missing and not bad7k and not nohangk, str((missing[:3], bad7k[:3], nohangk[:3])))

# ======================================================================
print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('v227 모든 검사 통과 ✅')
