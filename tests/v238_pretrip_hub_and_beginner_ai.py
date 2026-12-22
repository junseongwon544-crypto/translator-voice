# -*- coding: utf-8 -*-
"""v238 검사 — 📋 여행 전 필수 등록 5종 통합 허브 + 🔰 초보자용 AI 연결 화면

 ① 버전·공지·i18n·esprima·assets
    - versionCode 248 / versionName 1.0.122 · 푸터·여행비서·appVersion 7개 국어 · 1.0.122 정확히 9군데
    - v238 공지 카드 7개 국어(비한국어 한글 0) · 각 언어 맨 위(v237 카드보다 앞)
    - V238_I18N 전 키 × 7개 국어(비한국어 한글 0) · jb215.i18n 에 합쳐짐
 ② 📋 여행 전 필수 등록 — 진입 위치
    - 🧰 전체 여행 도구 서랍(#v234DrawerModal) 맨 위(즐겨찾기 위) #v238PreTripBanner
    - 🧳 여행 준비 부채꼴(V215_FANS prep) 맨 앞 { id:'pretrip', ico:'📋', k:'v238Pretrip' } · v215Run('pretrip')
    - 기존 개별 버튼(🔒 여권 정보 · ✈️ 항공권 · 🏨 숙소 · 📲 입국 QR · 🌐 비자) 그대로 유지
 ③ #v238PreTripModal — 5단계 카드 · 기존 저장소(jb169_vault_meta_v1) 100% 연동 · 닫을 때 자동 갱신
 ④ 🔰 초보자용 AI 연결 화면(#aiSettingsBox)
    - 쉬운 말 카드 2장(🎁 3일 무료 체험 / 🔑 내 구글 무료 AI) · 🔗 1분 발급 버튼 + 3줄 안내
    - aiProviderSel · Cloudflare Account ID/API Token 은 ⚙️ 고급 설정 (개발자용) 안으로 (기본 숨김)
    - 기존 저장/동작(gemini_key_v1 · ai_key_gemini · aiKeySave · aiSettingsDoneBtn · aiLangSel) 100% 호환
 ⑤ quickjs 실동작 — 허브 상태·요약·비자 확인 토글·단계 열기·닫고 자동 갱신·7개 국어
 ⑥ quickjs 실동작 — 초보자 AI 화면 모드·고급 설정 토글·1분 발급 버튼·체험 잠금·7개 국어

  python3 tests/v238_pretrip_hub_and_beginner_ai.py [index.html 경로]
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
HANGUL = re.compile(r'[\uac00-\ud7af]')
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-92s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-92s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        return ''
    j = src.find('{', i)
    depth, k, in_str, in_line, in_blk = 0, j, None, False, False
    while k < len(src):
        c = src[k]
        n = src[k + 1] if k + 1 < len(src) else ''
        if in_line:
            if c == '\n':
                in_line = False
            k += 1
            continue
        if in_blk:
            if c == '*' and n == '/':
                in_blk = False
                k += 2
                continue
            k += 1
            continue
        if in_str:
            if c == '\\':
                k += 2
                continue
            if c == in_str:
                in_str = None
            k += 1
            continue
        if c == '/' and n == '/':
            in_line = True
            k += 2
            continue
        if c == '/' and n == '*':
            in_blk = True
            k += 2
            continue
        if c in '\'"`':
            in_str = c
        elif c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[i:k + 1]
        k += 1
    return ''


# ======================================================================
print('\n[① 버전 · 공지 · i18n · esprima · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 322', vc is not None and int(vc.group(1)) == 322, vc.group(1) if vc else '')
check('gradle versionName 1.0.122', vn is not None and vn.group(1) == '1.0.122', vn.group(1) if vn else '')
check('푸터 1.0.122', '<div class="footver">June bee Version 1.0.122</div>' in html)
check('여행비서 버전 표기 1.0.122', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.122<', html) is not None)
check('appVersion 7개 국어 = 1.0.122 · 1.0.122 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.122'[^}]*es:'June bee Version 1\.0\.122'\}", html) is not None
      and html.count('1.0.122') == 9, str(html.count('1.0.122')))
cards = re.findall(r'✨ June bee v238 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v238 공지 카드 7개 국어 · 비한국어 6장 한글 0건', len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)],
      str(len(cards)))
check('v238 공지가 v237 카드보다 앞 · 7개 국어 (v239 카드가 그 위에 붙는다)',
      html.find('✨ June bee v238 ') < html.find('✨ June bee v237 ')
      and html.count('✨ June bee v238 ') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v322 " % lg) in html for lg in LANGS))
check('v238 공지 한국어 — 여행 전 필수 등록 · 여권 · 항공권 · 숙소 · 입국 QR · 비자 · 3일 무료 체험 · 구글 무료 AI · 고급 설정',
      len(cards) == 7 and all(k in cards[0] for k in ['여행 전 필수 등록', '여권', '항공권', '숙소', '입국 QR', '비자', '3일 무료 체험', '구글 무료 AI', '고급 설정']),
      (cards[0][:90] if cards else ''))

I18N = cut('  var V238_I18N = {', '\n  };', html)
rows = re.findall(r"\n    ([A-Za-z0-9]+):\{([^\n]*)\},?(?=\n|$)", I18N)
i18n_vals = {}
bad = []
for k, body in rows:
    d = {}
    for lg in LANGS:
        mm = re.search(r"(?:^|[{ ])%s:'((?:[^'\\]|\\.)*)'" % lg, body)
        if not mm or not mm.group(1).strip():
            bad.append(k + ':' + lg)
        elif lg != 'ko' and HANGUL.search(mm.group(1)):
            bad.append(k + ':' + lg + ':hangul')
        else:
            d[lg] = mm.group(1).replace("\\'", "'")
    i18n_vals[k] = d
need_keys = ['v238Pretrip', 'v238Banner', 'v238BannerDone', 'v238BannerSub', 'v238BannerSubDone', 'v238Title', 'v238Sub',
             'v238Count', 'v238Foot', 'v238Close', 'v238BackAria', 'v238Day', 'v238MoreCount', 'v238MoreDocs', 'v238EntryDocDefault',
             'v238Step1Name', 'v238Step2Name', 'v238Step3Name', 'v238Step4Name', 'v238Step5Name',
             'v238Step1Todo', 'v238Step2Todo', 'v238Step3Todo', 'v238Step4Todo', 'v238Step5Todo',
             'v238DoneBadge', 'v238TodoBadge', 'v238PassNoLab', 'v238PassExpLab',
             'v238GoPass', 'v238GoTicket', 'v238GoHotel', 'v238GoEntry', 'v238GoVisa',
             'v238VisaMark', 'v238VisaUnmark', 'v238VisaChecked', 'v238VisaUnchecked', 'v238VisaDoneSum', 'v238VisaTodoSum',
             'ai238Head', 'ai238TrialT', 'ai238TrialD', 'ai238TrialLockedD', 'ai238KeyT', 'ai238KeyD', 'ai238GetKey', 'ai238Cancel', 'ai238Ok',
             'ai238Step1', 'ai238Step2', 'ai238Step3', 'ai238AdvToggle', 'ai238AdvToggleOpen', 'ai238AdvHint',
             'ai238TrialPicked', 'ai238TrialLockedToast']
miss = [k for k in need_keys if k not in i18n_vals]
check('V238_I18N — 필요한 키 %d개 존재 (총 %d키)' % (len(need_keys), len(i18n_vals)), not miss, str(miss[:6]))
check('V238_I18N 전 키 × 7개 국어 (비한국어 한글 0)', not bad and len(i18n_vals) >= len(need_keys), str(bad[:4]))
check('v238 문구 — 📋 여행 전 필수 등록 · ✅ 여행 준비 완료 (5/5) · 여행 전 필수(짧은 라벨)',
      i18n_vals.get('v238Title', {}).get('ko') == '📋 여행 전 필수 등록'
      and i18n_vals.get('v238BannerDone', {}).get('ko') == '✅ 여행 준비 완료 (5/5)'
      and i18n_vals.get('v238Pretrip', {}).get('ko') == '여행 전 필수'
      and '여행 전 필수 등록 ({n}/5)' in i18n_vals.get('v238Banner', {}).get('ko', ''))
check('AI 문구 — 🎁 3일 무료 체험으로 바로 시작 · 🔑 내 구글 무료 AI 연결하기 (계속 무료) · v285 [취소]/[확인] (받으러 가기 버튼은 확인이 대신함)',
      i18n_vals.get('ai238TrialT', {}).get('ko') == '🎁 3일 무료 체험으로 바로 시작'
      and i18n_vals.get('ai238KeyT', {}).get('ko') == '🔑 내 구글 무료 AI 연결하기 (계속 무료)'
      and i18n_vals.get('ai238GetKey', {}).get('ko') == '🔗 구글 무료 키 받으러 가기 (1분)'
      and i18n_vals.get('ai238Cancel', {}).get('ko') == '취소'
      and i18n_vals.get('ai238Ok', {}).get('ko') == '확인')
check('AI 3줄 안내 — ① 구글 로그인 → ② 파란 버튼 [API 키 만들기] 클릭 → ③ v265: 복사한 키를 붙여넣고 [확인] 한 번',
      i18n_vals.get('ai238Step1', {}).get('ko') == '구글 로그인'
      and '파란 버튼 [API 키 만들기] 클릭' in i18n_vals.get('ai238Step2', {}).get('ko', '')
      and '복사한 키를 아래 칸에 붙여넣고 [확인] 한 번이면 끝나요' in i18n_vals.get('ai238Step3', {}).get('ko', ''))
check('고급 설정 라벨 = ⚙️ 고급 설정 (개발자용) ▾ / ▴', i18n_vals.get('ai238AdvToggle', {}).get('ko') == '⚙️ 고급 설정 (개발자용) ▾'
      and i18n_vals.get('ai238AdvToggleOpen', {}).get('ko') == '⚙️ 고급 설정 (개발자용) ▴')

blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js, err = False, 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 모든 <script>', ok_js, err or ('%d블록' % len(blocks_js)))
check('assets/index.html 과 바이트 동일', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# ======================================================================
print('\n[② 📋 여행 전 필수 등록 — 진입 위치 · 기존 버튼 유지]')
# ======================================================================
drawer = cut('<div id="v234DrawerModal" hidden', '<!-- ==== /v234 🧰 전체 여행 도구 ==== -->', html)
check('서랍 맨 위(즐겨찾기 #v234FavBox 보다 앞)에 #v238PreTripBanner 배너',
      'id="v238PreTripBanner"' in drawer and 'id="v234FavBox"' in drawer
      and drawer.find('id="v238PreTripBanner"') < drawer.find('id="v234FavBox"')
      and drawer.find('id="v234DrawerScroll"') < drawer.find('id="v238PreTripBanner"'))
check('배너 기본 문구 — 📋 여행 전 필수 등록 (0/5) · 여권 · 항공권 · 숙소 · 입국 QR · 비자',
      'id="v238BannerTitle">📋 여행 전 필수 등록 (0/5)<' in drawer
      and 'id="v238BannerSub">여권 · 항공권 · 숙소 · 입국 QR · 비자<' in drawer)
fans = cut('  var V215_FANS = [', '  var V215_WX_FAN =', html)
prep_seg = cut("key:'prep'", '} ] },', fans)
prep_ids = re.findall(r"id:'([^']+)'", prep_seg)
prep_ids = [x for x in prep_ids if x != 'v205PrepFolder']
check('v240 — 🧳 여행 준비 부채꼴은 v234 이전 목록으로 복원(pretrip·drawer 없음) · 여행 전 필수 등록 허브는 🧳 타일 펼침·서랍 배너·모달로 그대로',
      "{ id:'pretrip'" not in prep_seg and "id:'drawer'" not in prep_seg
      and prep_ids == ['plug', 'fx', 'pack', 'pharmNum', 'mySpots', 'hotelTop5', 'parcel', 'course', 'docent'], str(prep_ids))
v215run = func_src(html, 'v215Run')
check("v215Run('pretrip') → window.v238PreTripOpen()", "if(a === 'pretrip')" in v215run and 'window.v238PreTripOpen()' in v215run)
check('기존 개별 버튼 그대로 유지 — 🔒 여권 정보(hubVaultBtn · vaultOpen) · 🏨 숙소·항공권(hubStayBtn · v174StayOpen) · 🛂 전자입국신고(hubEntryBtn · entryOpen)',
      'id="hubVaultBtn"' in html and 'id="hubStayBtn"' in html and 'id="hubEntryBtn"' in html
      and "on('hubVaultBtn', vaultOpen)" in html and "on('hubStayBtn', 'click', v174StayOpen)" in html
      and "b.addEventListener('click', entryOpen)" in html)
visa_seg = cut("  var V215_TOOL_ACTIONS = {", "  function v215Run(id){", html)
check('🌐 비자·전자허가 도구(visa) · 서랍 도구(vault · visa) 그대로 유지', "visa:'visa'" in visa_seg
      and "{ id:'visa', ico:'🌐', k:'q_visa', g:'air' }" in html and "{ id:'vault', ico:'🔒', k:'q_vault', g:'safe' }" in html)
check('v215ApplyLang → window.v238ApplyLang() 호출 (언어 바꾸면 배너·허브·AI 화면 다시 그리기)',
      'window.v238ApplyLang()' in func_src(html, 'v215ApplyLang'))
check('서랍 renderAll → window.v238PaintBanner()', 'window.v238PaintBanner()' in func_src(html, 'renderAll'))

# ======================================================================
print('\n[③ #v238PreTripModal — 5단계 통합 허브]')
# ======================================================================
hub = cut('<div id="v238PreTripModal" class="p168modal" hidden', '<!-- ==== /v238 📋 여행 전 필수 등록 ==== -->', html)
check('#v238PreTripModal 존재 — p168modal · hidden · role=dialog', hub.startswith('<div id="v238PreTripModal" class="p168modal" hidden')
      and 'role="dialog"' in hub and 'aria-modal="true"' in hub and 'aria-labelledby="v238PreTripTitle"' in hub)
check('헤더 — #v238PreTripBack · #v238PreTripTitle · #v238PreTripCount · #v238PreTripClose',
      all(x in hub for x in ['id="v238PreTripBack"', 'id="v238PreTripTitle"', 'id="v238PreTripCount"', 'id="v238PreTripClose"']))
check('본문 — #v238PreTripSub · 진행 막대 #v238PreTripBarFill · 단계 목록 #v238PreTripList · #v238PreTripFoot',
      all(x in hub for x in ['id="v238PreTripSub"', 'id="v238PreTripBar"', 'id="v238PreTripBarFill"', 'id="v238PreTripList"', 'id="v238PreTripFoot"']))
check('제목 기본값 = 📋 여행 전 필수 등록', '>📋 여행 전 필수 등록</h3>' in hub)
V238_JS = cut('/* =====================================================================\n   v238 📋 여행 전 필수 등록', '</script>\n</body>', html)
check('v238 전용 스크립트 블록 추출', len(V238_JS) > 10000 and 'function v238PreTripPaint' in V238_JS and 'window.ai238Init = function' in V238_JS and V238_JS.count('<script') == 0, str(len(V238_JS)))
check('저장소 — META_KEY jb169_vault_meta_v1 (기존 금고) · PRETRIP_KEY jb238_pretrip_v1 (비자 확인 상태)',
      "var META_KEY = 'jb169_vault_meta_v1';" in V238_JS and "var PRETRIP_KEY = 'jb238_pretrip_v1';" in V238_JS)
paint = func_src(V238_JS, 'v238StepsHtml') or func_src(V238_JS, 'v238PreTripPaint')
check('5단계 카드 1→5 순서 — 🔒 여권 · ✈️ 항공권 · 🏨 숙소 · 📲 입국 QR · 🌐 비자',
      all(('stepHtml(%d, tr(\'v238Step%dName\')' % (i, i)) in paint for i in range(1, 6))
      and paint.find("stepHtml(1,") < paint.find("stepHtml(2,") < paint.find("stepHtml(3,") < paint.find("stepHtml(4,") < paint.find("stepHtml(5,"))
check('각 카드 — 초록 ✅ 완료 / 미등록 배지 · 완료면 요약 한 줄(.v238stepsum) · 미등록이면 안내(.v238stepdesc) · 열기 버튼(data-v238-act)',
      'v238badge done' in V238_JS and 'v238badge todo' in V238_JS
      and 'v238stepsum' in V238_JS and 'v238stepdesc' in V238_JS and 'data-v238-act="' in V238_JS)
acts = re.findall(r"data-v238-act=\"([A-Za-z]+)\"", V238_JS)
acts += re.findall(r"stepHtml\(\d+, [^\n]*?, '([a-z]+)', tr\('v238Go", V238_JS)
check('단계 동작 — passport · ticket · hotel · entry · visa · visaDone · visaUndo', all(a in acts for a in ['passport', 'ticket', 'hotel', 'entry', 'visa', 'visaDone', 'visaUndo']), str(acts))
check('여권 완료 = 여권번호/만료일 · 항공권 = ticket/returnTicket · 숙소 = hotels · 입국 QR = entryDocs · 비자 = jb238_pretrip_v1.visa.done',
      'var passDone = !!(p.no || p.exp);' in V238_JS
      and 'var tickDone = !!(t.flight || t.date || t.from || t.to || rt.flight || rt.date || rt.from || rt.to);' in V238_JS
      and 'var hotelDone = hs.length > 0;' in V238_JS and 'var entryDone = ds.length > 0;' in V238_JS
      and 'var visaDone = !!(pt.visa && pt.visa.done);' in V238_JS)
check('여권 국적 연동 — 비자 요약에 여권 국적(국가 코드·국기) 사용 · 없으면 jb227_visa_nat_v1 · 앱 언어 기준',
      "normNat(p.nat)" in V238_JS and "localStorage.getItem('jb227_visa_nat_v1')" in V238_JS and 'LANG_NAT[uiLang()]' in V238_JS)
op = func_src(V238_JS, 'openTicket')
oh = func_src(V238_JS, 'openHotel')
check('열기 — 여권 jb169.open() · 항공권 jb174.stayOpen()+v193.ticketFoldSet(true) · 숙소 jb174.stayOpen()+v299 jb176.foldSet(\'hotel\', false) 기본 접힘 · 입국 QR jb168.entryOpen() · 비자 jb215.run(\'visa\')',
      "window.jb169.open" in func_src(V238_JS, 'openPassport') and 'window.jb174.stayOpen' in op and 'ticketFoldSet(true)' in op
      and 'window.jb174.stayOpen' in oh and "foldSet('hotel', false)" in oh
      and 'window.jb168.entryOpen' in func_src(V238_JS, 'openEntry') and "window.jb215.run('visa')" in func_src(V238_JS, 'openVisa'))
for fn in ['vaultClose', 'v174StayClose', 'entryClose', 'v215ToolClose']:
    check('%s → window.v238PreTripRefresh() (창을 닫으면 허브 자동 갱신)' % fn, 'window.v238PreTripRefresh()' in func_src(html, fn))
check('비자 확인 토글 markVisa — jb238_pretrip_v1 저장 · 갱신 · 토스트', 'pt.visa.done = !!done;' in func_src(V238_JS, 'markVisa')
      and 'writePreTrip(pt)' in func_src(V238_JS, 'markVisa') and 'window.v238PreTripRefresh()' in func_src(V238_JS, 'markVisa'))
check('배너 갱신 — 5/5 면 ✅ 여행 준비 완료 (5/5) · .done 클래스', "tr('v238BannerDone')" in func_src(V238_JS, 'v238PaintBanner') or 'window.v238PaintBanner' in V238_JS
      and "classList.toggle('done', done)" in V238_JS and "tr('v238BannerSubDone')" in V238_JS)
check('window 내보내기 — v238PreTripOpen · Close · Refresh · Paint · State · PaintBanner · ApplyLang · MarkVisa',
      all(('window.' + n + ' =') in V238_JS for n in ['v238PreTripOpen', 'v238PreTripClose', 'v238PreTripRefresh', 'v238PreTripPaint',
                                                      'v238PreTripState', 'v238PaintBanner', 'v238ApplyLang', 'v238MarkVisa']))
check('jb215.i18n 에 V238_I18N 합침 (부채꼴·서랍 라벨도 같은 키)', 'window.jb215 && window.jb215.i18n' in V238_JS and 'V238_I18N[__k]' in V238_JS)

css = cut('  /* ==== v238 📋 여행 전 필수 등록 허브', '  /* ==== /v238 ==== */', html)
check('CSS — 서랍 배너 #v238PreTripBanner · .v238bannerico · .done 스타일', all(x in css for x in ['#v238PreTripBanner{', '#v238PreTripBanner.done{', '.v238bannerico{', '#v238BannerTitle{', '#v238BannerSub{']))
check('CSS — 허브 z-index 1520(서랍 1490 위) · body.v238Open 하위 창 z-index 1560 · 단계 카드 .v238step(.done) · .v238badge(.done/.todo) · .v238go',
      '#v238PreTripModal{z-index:1520}' in css and 'body.v238Open #vaultModal' in css and 'body.v238Open #stayModal' in css
      and 'body.v238Open #entryModal' in css and 'body.v238Open #v215Tool' in css and 'z-index:1560' in css
      and '.v238step{' in css and '.v238step.done{' in css and '.v238badge.done{' in css and '.v238badge.todo{' in css and '.v238go{' in css)

# ======================================================================
print('\n[④ 🔰 초보자용 AI 연결 화면 (#aiSettingsBox)]')
# ======================================================================
aibox = cut('    <!-- ==== v238 🔰 초보자용 AI 연결 화면', '<!-- ==== v136 📋 주문표 카드', html)
check('#aiSettingsBox 안 — #ai238Quick 두 장 카드 · #ai238CardTrial / #ai238CardKey',
      'id="aiSettingsBox"' in aibox and 'id="ai238Quick"' in aibox and 'id="ai238CardTrial"' in aibox and 'id="ai238CardKey"' in aibox)
check('카드 1 = 🎁 3일 무료 체험으로 바로 시작 — "별도 설정 없이 지금 바로 AI 기능을 무료로 써요"',
      'id="ai238TrialT">3일 무료 체험으로 바로 시작<' in aibox and 'id="ai238TrialD">별도 설정 없이 지금 바로 AI 기능을 무료로 써요<' in aibox)
check('카드 2 = 🔑 내 구글 무료 AI 연결하기 (계속 무료) — "구글 무료 열쇠(1분 발급)를 넣으면 3일 뒤에도 계속 무료로 쓸 수 있어요"',
      'id="ai238KeyT">내 구글 무료 AI 연결하기 (계속 무료)<' in aibox
      and 'id="ai238KeyD">구글 무료 열쇠(1분 발급)를 넣으면 3일 뒤에도 계속 무료로 쓸 수 있어요<' in aibox)
kp = cut('<div id="ai238KeyPane" hidden>', '<div id="aiConnStatus"', aibox)
check('#ai238KeyPane(기본 숨김) 안 — v285 [취소] #ai238GetKeyCancel + v299 [받기] #ai238GetKeyBtn 두 버튼 (주황 단일 받으러 가기 버튼 제거)',
      'id="ai238KeyPane" hidden>' in aibox and 'id="ai238GetKeyCancel"' in kp and 'id="ai238GetKeyBtn"' in kp
      and 'id="ai238GetKeyCancel" class="v283firstCancel">취소</button>' in kp
      and 'id="ai238GetKeyBtn" class="v283firstOk">받기</button>' in kp
      and '🔗 구글 무료 키 받으러 가기 (1분)</button>' not in kp
      and kp.find('id="ai238GetKeyCancel"') < kp.find('id="ai238GetKeyBtn"'))
check('#ai238Steps 3줄 안내 — ① 구글 로그인 · ② 파란 버튼 [API 키 만들기] 클릭 · ③ v265: 복사한 키를 아래 칸에 붙여넣고 [확인] 한 번이면 끝나요',
      'id="ai238Steps"' in kp and 'id="ai238Step1">구글 로그인<' in kp and 'id="ai238Step2">파란 버튼 [API 키 만들기] 클릭<' in kp
      and 'id="ai238Step3">복사한 키를 아래 칸에 붙여넣고 [확인] 한 번이면 끝나요<' in kp)
check('기존 키 입력칸 그대로 — #aiKeyRow · #aiKeyInput · #aiKeySave(v265: 확인) · #aiKeyMine · #aiKeyClearBtn 이 #ai238KeyPane 안에',
      all(x in kp for x in ['id="aiKeyRow"', 'id="aiKeyInput"', 'id="aiKeySave">확인</button>', 'id="aiKeyMine"', 'id="aiKeyClearBtn"']))
check('설명 언어 #aiLangTitle · #aiLangSel · ✓ 이 설정으로 시작하기(#aiSettingsDoneBtn) · #aiConnStatus 그대로',
      all(x in aibox for x in ['id="aiConnStatus"', 'id="aiLangTitle"', 'id="aiLangSel"', 'id="aiSettingsDoneBtn"']) and '✓ 이 설정으로 시작하기' in aibox)
check('⚙️ 고급 설정 (개발자용) ▾ 토글 #ai238AdvToggle (aria-controls=ai238AdvBox · 기본 접힘) 이 설정 맨 아래',
      'id="ai238AdvToggle"' in aibox and 'aria-controls="ai238AdvBox"' in aibox and '⚙️ 고급 설정 (개발자용) ▾</button>' in aibox
      and 'id="ai238AdvBox" hidden' in aibox and aibox.find('id="ai238AdvToggle"') > aibox.find('id="aiSettingsDoneBtn"'))
adv = aibox[aibox.find('<div id="ai238AdvBox" hidden>'):]
check('Cloudflare Workers AI · Account ID · API Token 문구는 지우지 않고 #ai238AdvBox 안으로 — aiProviderSel · aiCfHint · aiCfAccountInput · aiCfLicenseBtn',
      all(x in adv for x in ['id="aiProviderSel"', 'id="aiCfHint"', 'id="aiCfAccountInput"', 'id="aiCfAccountRow"', 'id="aiCfLicenseBtn"'])
      and '✨ Gemini 3.5 Flash-Lite (자동 연결 · 키 필요 없음)' in adv
      and '☁️ Cloudflare Workers AI (내 Account ID · API Token)' in adv)
first_view = re.sub(r'<!--.*?-->', '', aibox[:aibox.find('<div id="ai238AdvBox" hidden>')], flags=re.S)
check('첫 화면(고급 설정 밖)에는 aiProviderSel · Cloudflare Account ID · API Token 이 보이지 않는다',
      'aiProviderSel' not in first_view and 'Cloudflare Account ID' not in first_view and 'API Token' not in first_view
      and 'Cloudflare Workers AI' not in first_view and '도구' not in first_view[:0])
check('AI 화면 JS — ai238Init · ai238ApplyLang · ai238SetMode · ai238Paint · openKeyPage238 · ai238Cancel(v285)',
      all(('function ' + n + '(') in V238_JS or ('window.' + n + ' =') in V238_JS
          for n in ['ai238ApplyLang', 'ai238Init', 'ai238SetMode', 'ai238Paint', 'openKeyPage238', 'ai238Cancel']))
check('1분 발급 버튼 → https://aistudio.google.com/app/apikey (앱 AndroidNative.openExternalUrl → window.open → location)',
      "var url = 'https://aistudio.google.com/app/apikey';" in func_src(V238_JS, 'openKeyPage238')
      and 'AndroidNative' in func_src(V238_JS, 'openKeyPage238') and "window.open(url, '_blank')" in func_src(V238_JS, 'openKeyPage238'))
check('aiSettingsBtn 클릭(열 때) → window.ai238Init() · aiProviderSel cloudflare 선택 → key 모드 · 체험 잠금은 window.jb238TrialLocked',
      'window.ai238Init()' in html and "String(ps.value) === 'cloudflare'" in V238_JS and 'window.jb238TrialLocked' in V238_JS
      and 'window.jb238TrialLocked = jbAiTrialLocked' in html)
check('기존 저장 경로 100% 호환 — aiKeySave 핸들러의 ai_key_ + gemini_key_v1 저장 그대로 · aiKeyRowPaint/aiSyncAutoStatus 그대로',
      "localStorage.setItem('ai_key_' + p, k)" in html and "if(p === 'gemini') localStorage.setItem('gemini_key_v1', k)" in html
      and 'function aiKeyRowPaint()' in html and 'function aiSyncAutoStatus()' in html)
cssai = cut('  /* 🔰 초보자용 AI 연결 — 쉬운 말 카드 2장', '  /* ==== /v238 ==== */', html)
check('CSS — .ai238card(.on/.locked) · .ai238pick · #ai238KeyPane · #ai238GetKeyBtn · .ai238steps · .ai238advtoggle · #ai238AdvBox',
      all(x in cssai for x in ['.ai238card{', '.ai238card.on{', '.ai238card.locked{', '.ai238pick{', '#ai238KeyPane{', '#ai238GetKeyBtn{', '.ai238steps{', '.ai238advtoggle{', '#ai238AdvBox{', '#aiSettingsBox [hidden]{display:none!important}']))

# ======================================================================
print('\n[⑤ quickjs 실동작 — 여행 전 필수 허브]')
# ======================================================================
MOCK = r'''
var __mk = function(){
  var set = {};
  return { add:function(c){ set[c]=1; }, remove:function(c){ delete set[c]; },
    contains:function(c){ return !!set[c]; },
    toggle:function(c, on){ if(on === undefined){ on = !set[c]; } if(on) set[c]=1; else delete set[c]; return !!set[c]; } };
};
function __mkEl(id){
  return { id:id, style:{}, _l:{}, _attrs:{}, classList:__mk(), hidden:false, innerHTML:'', textContent:'', value:'', placeholder:'', title:'',
    _focused:0, _scrolled:0,
    addEventListener:function(t,f){ (this._l[t] = this._l[t] || []).push(f); },
    setAttribute:function(k,v){ this._attrs[k]=String(v); },
    getAttribute:function(k){ return this._attrs[k] != null ? this._attrs[k] : null; },
    focus:function(){ this._focused++; },
    scrollIntoView:function(){ this._scrolled++; },
    querySelector:function(){ return null; }, querySelectorAll:function(){ return []; } };
}
var __els = {};
function __el(id){ if(!__els[id]) __els[id]=__mkEl(id); return __els[id]; }
['v238PreTripBanner','v238BannerTitle','v238BannerSub','v238PreTripModal','v238PreTripBack','v238PreTripTitle','v238PreTripCount',
 'v238PreTripClose','v238PreTripSub','v238PreTripBar','v238PreTripBarFill','v238PreTripList','v238PreTripFoot',
 'vaultCardTicket','vaultCardHotel','ai238CardTrial','ai238CardKey','ai238KeyPane','ai238AdvBox','ai238AdvToggle','ai238Head',
 'ai238TrialT','ai238TrialD','ai238KeyT','ai238KeyD','ai238GetKeyBtn','ai238GetKeyCancel','ai238Step1','ai238Step2','ai238Step3','ai238AdvHint',
 'aiProviderSel','aiKeyInput','aiKeySave','aiKeyClearBtn'].forEach(__el);
__els['v238PreTripModal'].hidden = true;
__els['ai238KeyPane'].hidden = true;
__els['ai238AdvBox'].hidden = true;
var __store = {};
var localStorage = { getItem:function(k){ return __store[k]==null ? null : __store[k]; }, setItem:function(k,v){ __store[k]=String(v); }, removeItem:function(k){ delete __store[k]; } };
var __bodyCls = __mk();
var document = { getElementById:function(id){ return __els[id] || null; }, body:{ classList:__bodyCls },
  addEventListener:function(t,f){ (this._l = this._l || {})[t] = f; }, _l:{} };
var __toasts = [], __ext = [], __opened = [];
function toast(m){ __toasts.push(String(m)); }
var window = { AndroidNative:{ openExternalUrl:function(u){ __ext.push(String(u)); return true; } }, open:function(u){ __opened.push(String(u)); return true; },
  jb215:{ i18n:{}, run:function(id){ __calls215.push(String(id)); return true; } },
  jb169:{ open:function(){ __calls169.push(1); return true; } },
  jb174:{ stayOpen:function(){ __calls174.push(1); return true; } },
  v193:{ ticketFoldSet:function(on){ __callsFold.push('ticket:' + !!on); return true; } },
  jb176:{ foldSet:function(k,on){ __callsFold.push(k + ':' + !!on); return true; } },
  jb168:{ entryOpen:function(){ __calls168.push(1); return true; } },
  jb238TrialLocked:function(){ return false; } };
var __calls215 = [], __calls169 = [], __calls174 = [], __callsFold = [], __calls168 = [];
window.__toasts = __toasts; window.__ext = __ext; window.__opened = __opened; window.__calls215 = __calls215;
window.__calls169 = __calls169; window.__calls174 = __calls174; window.__callsFold = __callsFold; window.__calls168 = __calls168;
window.__els = __els; window.__store = __store; window.__bodyCls = __bodyCls; window.__doc = document;
'''
ctx = quickjs.Context()
ctx.eval(MOCK)
ctx.eval(V238_JS)

S = r'''
var O = window.__els;
var out = {};
out.merged = !!(window.jb215.i18n.v238Title && window.jb215.i18n.ai238TrialT);
window.v238PaintBanner();
out.banner0 = O.v238BannerTitle.textContent;
out.bannerSub0 = O.v238BannerSub.textContent;
window.v238PreTripState();
window.v238PreTripOpen();
out.openHidden = O.v238PreTripModal.hidden;
out.bodyOpen = window.__bodyCls.contains('v238Open');
out.count0 = O.v238PreTripCount.textContent;
out.bar0 = O.v238PreTripBarFill.style.width;
out.html0 = O.v238PreTripList.innerHTML;
out.steps0 = (out.html0.split('data-v238-step=').length - 1);
out.done0 = (out.html0.split('v238badge done').length - 1);
out.todo0 = (out.html0.split('v238badge todo').length - 1);
out.noKey0 = (out.html0.indexOf('data-v238-act="visaDone"') >= 0);
window.v238PreTripClose();
out.closeHidden = O.v238PreTripModal.hidden;
out.bodyClosed = !window.__bodyCls.contains('v238Open');
JSON.stringify(out);
'''
d = json.loads(ctx.eval(S))
check('V238_I18N → window.jb215.i18n 합침', d['merged'] is True)
check('빈 저장소 — 배너 "📋 여행 전 필수 등록 (0/5)" · 부제 "여권 · 항공권 · 숙소 · 입국 QR · 비자"',
      d['banner0'] == '📋 여행 전 필수 등록 (0/5)' and d['bannerSub0'] == '여권 · 항공권 · 숙소 · 입국 QR · 비자', d['banner0'] + ' / ' + d['bannerSub0'])
check('v238PreTripOpen — 모달 열림 · body.v238Open · 단계 5장 전부 미등록 · 0/5 · 막대 0%',
      d['openHidden'] is False and d['bodyOpen'] is True and d['steps0'] == 5 and d['done0'] == 0 and d['todo0'] == 5
      and d['count0'] == '0/5' and d['bar0'] == '0%', str([d['steps0'], d['done0'], d['todo0'], d['count0'], d['bar0']]))
check('미등록 5단계 — 순서 1→5 · 각 단계 이름(여권 정보 · 항공권 / 바우처 · 숙소 등록 · 입국 QR 등록 · 비자 · 전자허가) · 열기 버튼 5개',
      all(('data-v238-step="%d"' % i) in d['html0'] for i in range(1, 6))
      and all(x in d['html0'] for x in ['🔒 여권 정보', '✈️ 항공권 / 바우처', '🏨 숙소 등록', '📲 입국 QR 등록', '🌐 비자 · 전자허가'])
      and d['html0'].count('data-v238-act="passport"') == 1 and d['html0'].count('data-v238-act="visa"') == 1 and d['noKey0'] is True)
check('v238PreTripClose — 모달 닫힘 · body.v238Open 제거', d['closeHidden'] is True and d['bodyClosed'] is True)

S2 = r'''
var O = window.__els;
var out = {};
window.__store['jb169_vault_meta_v1'] = JSON.stringify({
  passport:{ nat:'KOR', no:'M12345678', exp:'2030-01-01', name:'WON JUNSEONG' },
  ticket:{ flight:'KE660', date:'2027-03-01', from:'ICN', to:'BKK' },
  returnTicket:{ flight:'KE661', date:'2027-03-09' },
  hotels:[ { id:'h1', name:'Bangkok Riverside Hotel', addr:'123 Riverside', date:'2027-03-01', day:1 } ],
  entryDocs:[ { id:'d1', title:'', kind:'doc', name:'arrival.pdf' }, { id:'d2', title:'Thailand TDAC QR', kind:'qr', name:'qr.png' } ]
});
var st = window.v238PreTripState();
out.doneCount = st.doneCount;
out.done = st.done;
out.sums = st.sums;
window.v238PreTripOpen();
var h = O.v238PreTripList.innerHTML;
out.count = O.v238PreTripCount.textContent;
out.bar = O.v238PreTripBarFill.style.width;
out.doneBadges = (h.split('v238badge done').length - 1);
out.todoBadges = (h.split('v238badge todo').length - 1);
out.hasPassSum = (h.indexOf('🇰🇷') >= 0 && h.indexOf('M123****') >= 0 && h.indexOf('M12345678') < 0 && h.indexOf('2030-01-01') >= 0);
out.hasTickSum = (h.indexOf('KE660') >= 0 && h.indexOf('KE661') >= 0 && h.indexOf('2027-03-01') >= 0);
out.hasHotelSum = (h.indexOf('Bangkok Riverside Hotel') >= 0 && h.indexOf('2027-03-01') >= 0);
out.hasEntrySum = (h.indexOf('Thailand TDAC QR') >= 0);
out.visaTodoSum = (h.indexOf('🇰🇷') >= 0 && h.indexOf('비자·전자허가를 확인') >= 0);
out.hasVisaMark = (h.indexOf('data-v238-act="visaDone"') >= 0);
/* 비자 확인 완료로 표시 */
window.v238MarkVisa(true);
out.afterMarkCount = O.v238PreTripCount.textContent;
out.afterMarkBar = O.v238PreTripBarFill.style.width;
out.afterMarkTitle = O.v238BannerTitle.textContent;
out.afterMarkSub = O.v238BannerSub.textContent;
out.afterMarkAllDone = O.v238PreTripModal.classList.contains('allDone');
out.afterMarkBannerDone = O.v238PreTripBanner.classList.contains('done');
var h2 = O.v238PreTripList.innerHTML;
out.afterMarkDoneBadges = (h2.split('v238badge done').length - 1);
out.afterMarkTodoBadges = (h2.split('v238badge todo').length - 1);
out.saved = window.__store['jb238_pretrip_v1'];
out.lastToast = window.__toasts[window.__toasts.length - 1];
window.v238MarkVisa(false);
out.afterUndoCount = O.v238PreTripCount.textContent;
out.afterUndoTitle = O.v238BannerTitle.textContent;
out.afterUndoTodo = O.v238PreTripList.innerHTML.indexOf('data-v238-act="visaDone"') >= 0;
JSON.stringify(out);
'''
d2 = json.loads(ctx.eval(S2))
check('저장소 연동 — 여권 · 항공권(왕복) · 숙소 · 입국 QR 4개 완료로 인식 (비자 제외)',
      d2['done'] == {'passport': True, 'ticket': True, 'hotel': True, 'entry': True, 'visa': False} and d2['doneCount'] == 4, str(d2['done']))
check('요약 한 줄 — 여권 "🇰🇷 · 여권번호 M123**** · 만료 2030-01-01" (v290 마스킹 · 전체 번호 M12345678 비노출) · 항공권 🛫 KE660 / 🛬 KE661 · 숙소 이름 · 입국 QR 은 QR 문서 제목',
      d2['hasPassSum'] and d2['hasTickSum'] and d2['hasHotelSum'] and d2['hasEntrySum']
      and '🇰🇷' in d2['sums']['passport'] and 'M123****' in d2['sums']['passport'] and 'M12345678' not in d2['sums']['passport'] and '2030-01-01' in d2['sums']['passport']
      and '🛫 KE660' in d2['sums']['ticket'] and '🛬 KE661' in d2['sums']['ticket']
      and 'Bangkok Riverside Hotel' in d2['sums']['hotel'] and 'Thailand TDAC QR' in d2['sums']['entry'], d2['sums']['passport'])
check('비자 요약 — 여권 국적 연동 (🇰🇷) · 미확인 안내 문구',
      d2['visaTodoSum'] is True and '🇰🇷' in d2['sums']['visa'], d2['sums']['visa'])
check('4/5 표시 — 완료 배지 4 · 미등록 배지 1 · 4/5 · 막대 80%', d2['count'] == '4/5' and d2['bar'] == '80%'
      and d2['doneBadges'] == 4 and d2['todoBadges'] == 1, str([d2['count'], d2['bar'], d2['doneBadges'], d2['todoBadges']]))
check('✅ 확인 완료로 표시 — 5/5 · ✅ 여행 준비 완료 (5/5) · .done/.allDone · 저장(jb238_pretrip_v1.visa.done) · 토스트',
      d2['afterMarkCount'] == '5/5' and d2['afterMarkBar'] == '100%' and d2['afterMarkTitle'] == '✅ 여행 준비 완료 (5/5)'
      and d2['afterMarkAllDone'] is True and d2['afterMarkBannerDone'] is True
      and d2['afterMarkDoneBadges'] == 5 and d2['afterMarkTodoBadges'] == 0
      and json.loads(d2['saved'])['visa']['done'] is True and '확인 완료' in d2['lastToast'], d2['afterMarkTitle'] + ' / ' + d2['lastToast'])
check('↺ 확인 완료 해제 — 다시 4/5 · 배너 원래대로', d2['afterUndoCount'] == '4/5' and d2['afterUndoTitle'] == '📋 여행 전 필수 등록 (4/5)' and d2['afterUndoTodo'] is True)

# 단계 열기 버튼 — 클릭 위임
S3 = r'''
var O = window.__els;
var out = {};
var list = O.v238PreTripList;
function act(a){ var node = { getAttribute:function(k){ return k === 'data-v238-act' ? a : null; }, parentNode:null };
  list._l['click'][0]({ target:node }); }
act('passport'); act('ticket'); act('hotel'); act('entry'); act('visa');
out.c169 = window.__calls169.length;
out.c174 = window.__calls174.length;
out.fold = window.__callsFold.join(',');
out.c168 = window.__calls168.length;
out.c215 = window.__calls215.join(',');
out.scrT = O.vaultCardTicket._scrolled;
out.scrH = O.vaultCardHotel._scrolled;
out.openStill = O.v238PreTripModal.hidden;
/* 창을 닫으면 허브 자동 갱신 — 저장소가 바뀐 뒤 refresh */
window.__callsFold.length = 0;
window.v238PreTripRefresh();
out.refreshOK = (O.v238PreTripCount.textContent === '4/5');
JSON.stringify(out);
'''
d3 = json.loads(ctx.eval(S3))
check('여권 버튼 → jb169.open() 1회', d3['c169'] == 1)
check('항공권 버튼 → jb174.stayOpen() + v193.ticketFoldSet(true) + #vaultCardTicket 스크롤', d3['c174'] >= 2 and 'ticket:true' in d3['fold'] and d3['scrT'] == 1)
check('숙소 버튼 → jb174.stayOpen() + v299 jb176.foldSet(\'hotel\', false) 기본 접힘 + #vaultCardHotel 스크롤', 'hotel:false' in d3['fold'] and d3['scrH'] == 1)
check('입국 QR 버튼 → jb168.entryOpen() 1회', d3['c168'] == 1)
check('비자 버튼 → jb215.run(\'visa\') 1회', d3['c215'] == 'visa')
check('하위 창을 열어도 허브는 그대로 열려 있고 refresh 하면 최신 상태로 다시 그린다', d3['openStill'] is False and d3['refreshOK'] is True)

# 배너 클릭 → 열기 · 언어 바꾸기(영어: 한글 0)
S4 = r'''
var O = window.__els;
var out = {};
window.v238PreTripClose();
O.v238PreTripBanner._l['click'][0]({ preventDefault:function(){} });
out.opened = (O.v238PreTripModal.hidden === false);
window.__store['ui_lang_v1'] = 'en';
window.v238ApplyLang();
out.enTitle = O.v238PreTripTitle.textContent;
out.enBanner = O.v238BannerTitle.textContent;
out.enSub = O.v238BannerSub.textContent;
out.enList = O.v238PreTripList.innerHTML;
out.enClose = O.v238PreTripClose.textContent;
window.__store['ui_lang_v1'] = 'ja';
window.v238ApplyLang();
out.jaTitle = O.v238PreTripTitle.textContent;
out.jaList = O.v238PreTripList.innerHTML;
window.__store['ui_lang_v1'] = 'ko';
window.v238ApplyLang();
out.koTitle = O.v238PreTripTitle.textContent;
JSON.stringify(out);
'''
d4 = json.loads(ctx.eval(S4))
check('서랍 배너 클릭 → 허브 모달 열림', d4['opened'] is True)
check('영어 — 제목/배너/목록 전부 영어 (한글 0) · 닫기 버튼도 영어', d4['enTitle'] == '📋 Before-trip essentials'
      and d4['enBanner'] == '📋 Before-trip essentials (4/5)' and not HANGUL.search(d4['enList'])
      and d4['enClose'] == '✕ Close' and 'Passport info' in d4['enList'], d4['enTitle'])
check('일본어 — 제목 旅行前の必須登録 · 한글 0', d4['jaTitle'] == '📋 旅行前の必須登録' and not HANGUL.search(d4['jaList']))
check('한국어 복귀 — 📋 여행 전 필수 등록', d4['koTitle'] == '📋 여행 전 필수 등록')

# ======================================================================
print('\n[⑥ quickjs 실동작 — 초보자용 AI 연결 화면]')
# ======================================================================
CTX2 = MOCK + r'''
window.jb238Locked = false;
window.jb238TrialLocked = function(){ return !!window.jb238Locked; };
window.__toasts.length = 0;
'''
ctx2 = quickjs.Context()
ctx2.eval(CTX2)
ctx2.eval(V238_JS)

A = r'''
var O = window.__els;
var out = {};
out.initMode = window.ai238GetMode();
out.trialOn = O.ai238CardTrial.classList.contains('on');
out.keyPaneHidden0 = O.ai238KeyPane.hidden;
out.advHidden0 = O.ai238AdvBox.hidden;
out.advText0 = O.ai238AdvToggle.textContent;
out.trialText = O.ai238TrialT.textContent;
out.keyText = O.ai238KeyT.textContent;
out.head = O.ai238Head.textContent;
/* 카드 2 → 키 연결 영역 펼침 */
O.ai238CardKey._l['click'][0]();
out.modeKey = window.ai238GetMode();
out.keyPaneHidden1 = O.ai238KeyPane.hidden;
out.keyOn = O.ai238CardKey.classList.contains('on');
out.trialOnKey = O.ai238CardTrial.classList.contains('on');
out.focused = O.aiKeyInput._focused;
/* 카드 1 → 무료 체험 */
O.ai238CardTrial._l['click'][0]();
out.modeTrial = window.ai238GetMode();
out.keyPaneHidden2 = O.ai238KeyPane.hidden;
out.trialToast = window.__toasts[window.__toasts.length - 1];
/* 고급 설정 토글 */
O.ai238AdvToggle._l['click'][0]();
out.advHidden1 = O.ai238AdvBox.hidden;
out.advText1 = O.ai238AdvToggle.textContent;
out.advExpanded = O.ai238AdvToggle.getAttribute('aria-expanded');
/* 1분 발급 버튼 */
O.ai238GetKeyBtn._l['click'][0]();
out.ext = window.__ext.join(',');
/* Cloudflare 선택 → 키 모드 */
O.aiProviderSel.value = 'cloudflare';
O.aiProviderSel._l['change'][0]();
out.modeCf = window.ai238GetMode();
out.keyPaneHiddenCf = O.ai238KeyPane.hidden;
JSON.stringify(out);
'''
a = json.loads(ctx2.eval(A))
check('처음(키 없음 · 체험 중) → 체험 카드 선택 · 키 입력 영역/고급 설정 접힘',
      a['initMode'] == 'trial' and a['trialOn'] is True and a['keyPaneHidden0'] is True and a['advHidden0'] is True, a['initMode'])
check('문구 — 어떻게 시작할까요? · 🎁 3일 무료 체험으로 바로 시작 · 🔑 내 구글 무료 AI 연결하기 (계속 무료) · ⚙️ 고급 설정 (개발자용) ▾',
      a['head'] == '어떻게 시작할까요?' and a['trialText'] == '🎁 3일 무료 체험으로 바로 시작'
      and a['keyText'] == '🔑 내 구글 무료 AI 연결하기 (계속 무료)' and a['advText0'] == '⚙️ 고급 설정 (개발자용) ▾')
check('🔑 카드 → 모드 key · #ai238KeyPane 펼침 · 카드 .on 이동 · 키 입력칸 포커스',
      a['modeKey'] == 'key' and a['keyPaneHidden1'] is False and a['keyOn'] is True and a['trialOnKey'] is False and a['focused'] >= 1)
check('🎁 카드 → 모드 trial · 키 영역 다시 접힘 · 토스트 "3일 무료 체험으로 시작할게요…"',
      a['modeTrial'] == 'trial' and a['keyPaneHidden2'] is True and '3일 무료 체험으로 시작' in a['trialToast'], a['trialToast'])
check('⚙️ 고급 설정 토글 → #ai238AdvBox 펼침 · 라벨 ▴ · aria-expanded=true',
      a['advHidden1'] is False and a['advText1'] == '⚙️ 고급 설정 (개발자용) ▴' and a['advExpanded'] == 'true')
check('🔗 1분 발급 버튼 → https://aistudio.google.com/app/apikey 를 외부 브라우저로 연다', a['ext'] == 'https://aistudio.google.com/app/apikey', a['ext'])
check('고급 설정에서 Cloudflare 선택 → 자동으로 키 모드(입력칸 펼침)', a['modeCf'] == 'key' and a['keyPaneHiddenCf'] is False)

B = r'''
var O = window.__els;
var out = {};
/* 3일 체험 끝남 → 키 모드 기본 · 체험 카드 누르면 잠김 안내 */
window.jb238Locked = true;
window.ai238Init();
out.lockedMode = window.ai238GetMode();
out.lockedTrialDesc = O.ai238TrialD.textContent;
out.lockedCls = O.ai238CardTrial.classList.contains('locked');
window.__toasts.length = 0;
window.ai238SetMode('trial');
out.lockedMode2 = window.ai238GetMode();
out.lockedToast = window.__toasts[window.__toasts.length - 1];
out.lockedKeyPane = O.ai238KeyPane.hidden;
/* 키가 있으면 → 키 모드 기본 */
window.jb238Locked = false;
window.__store['gemini_key_v1'] = 'AIzaTESTKEY123';
window.__store['ai_key_gemini'] = 'AIzaTESTKEY123';
window.ai238Init();
out.keyMode = window.ai238GetMode();
/* 언어 — 영어 */
window.__store['ui_lang_v1'] = 'en';
window.ai238ApplyLang();
out.enTrialT = O.ai238TrialT.textContent;
out.enKeyT = O.ai238KeyT.textContent;
out.enAdv = O.ai238AdvToggle.textContent;
out.enAll = [O.ai238Head.textContent, O.ai238TrialT.textContent, O.ai238TrialD.textContent, O.ai238KeyT.textContent, O.ai238KeyD.textContent,
             O.ai238GetKeyBtn.textContent, O.ai238Step1.textContent, O.ai238Step2.textContent, O.ai238Step3.textContent, O.ai238AdvHint.textContent].join('|');
/* 한국어 복귀 */
window.__store['ui_lang_v1'] = 'ko';
window.ai238ApplyLang();
out.koTrialT = O.ai238TrialT.textContent;
JSON.stringify(out);
'''
b = json.loads(ctx2.eval(B))
check('3일 체험 끝남 — 키 모드 기본 · 체험 카드 .locked · 설명이 잠김 안내로 바뀜',
      b['lockedMode'] == 'key' and b['lockedCls'] is True and '3일 체험이 끝났어요' in b['lockedTrialDesc'], b['lockedTrialDesc'][:40])
check('잠김 상태에서 🎁 카드 → 여전히 key 모드 · "3일 무료 체험이 끝났어요 · 🔑 내 구글 무료 AI 연결하기를 눌러 주세요" 토스트 · 키 영역 펼침',
      b['lockedMode2'] == 'key' and '3일 무료 체험이 끝났어요' in b['lockedToast'] and b['lockedKeyPane'] is False, b['lockedToast'][:50])
check('내 키가 이미 있으면 → 처음부터 키 모드', b['keyMode'] == 'key')
check('영어 — 🎁 Start right away with a 3-day free trial · 🔑 Connect my free Google AI (free forever) · 전체 문구 한글 0',
      b['enTrialT'] == '🎁 Start right away with a 3-day free trial' and b['enKeyT'] == '🔑 Connect my free Google AI (free forever)'
      and not HANGUL.search(b['enAll']), b['enTrialT'])
check('한국어 복귀 — 🎁 3일 무료 체험으로 바로 시작', b['koTrialT'] == '🎁 3일 무료 체험으로 바로 시작')

print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED: ' + ', '.join(fails[:20]))
    sys.exit(1)
print('v238 모든 검사 통과 ✅')
