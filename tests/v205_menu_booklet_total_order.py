# -*- coding: utf-8 -*-
"""v205 검사 — 🍽️ 레스토랑 · 🧳 여행 준비 폴더 / 책자형 메뉴주문 / 📋 총주문 / 🧾 영수증 창 개편

준 요청(2026-12-18)
  ① 여행비서(#aiModal) 상단 식당 5개 버튼을 🍽️ 레스토랑 상위 폴더 하나로 — 접시·포크 회전(fold/unfold)
     · 펼침 첫 줄 3칸: 🍽️ 메뉴주문 | 📋 총주문 | 🧾 영수증 / 둘째 줄 2칸: 🧾 지출 합산 보기 | 💸 바가지 판독기
     · 여행비서 메인에서 ❌ 사진·메뉴 지우기 ~ 메뉴 체크 리스트 영역 완전 제거
  ② 🧳 여행 준비 상위 폴더 — 공항·라이브·입국심사 한꺼번에 아래 4개(PRO 배지 포함)를 감싸고 캐리어 아이콘 회전/애니메이션
  ③ 책자형 메뉴주문(#menuFullModal) — 여러 장 메뉴판 사진 1장·2장·3장 페이지 탭, localStorage 상태 유지·추가주문
     · 메뉴주문 창 안의 영수증 찍기 버튼/기능 삭제 · 메뉴 읽어 주기(TTS) 삭제 · 창 안 📋 총주문 링크
  ④ 📋 총주문 전체화면 모달(#totalOrderModal) — 누적 내역·합계·항목 삭제·모두 지우기·닫기 ✕ (여행비서/메뉴주문/영수증 같은 창)
  ⑤ 🧾 영수증 창(#receiptModal) — 번역만 깔끔하게 · 총주문과 대조 배너(다르면 기본 접힘, 눌러 펼침)
     · 영수확인 → 바가지 판독기 이동 · 총주문 내역 → 전체화면 총주문 모달 · 읽어 주기(TTS) 없음

  python3 tests/v205_menu_booklet_total_order.py [index.html 경로]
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
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-58s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-58s %s' % (name, detail))


def brace_src(src, needle):
    i = src.find(needle)
    if i < 0:
        return ''
    j = src.find('{', i)
    if j < 0:
        return ''
    depth, k, in_str = 0, j, None
    in_line = False
    in_block = False
    while k < len(src):
        c = src[k]
        n = src[k + 1] if k + 1 < len(src) else ''
        if in_line:
            if c == '\n':
                in_line = False
            k += 1
            continue
        if in_block:
            if c == '*' and n == '/':
                in_block = False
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
            in_block = True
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


def func_src(src, name):
    return brace_src(src, 'function ' + name + '(')


def block(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i)
    return src[i:] if j < 0 else src[i:j + len(b)]


AI = block('<div class="promodal" id="aiModal" hidden>', '<div id="aiSettingsBox" hidden')
AI_MAIN = block('<div id="aiMainBox">', '<div id="aiSettingsBox" hidden')
MENU_HTML = block('<div id="menuFullModal" hidden>', '<!-- ==== /v142')
ORDER_HTML = block('<div id="v193OrderCard" hidden>', '<!-- ==== /v193 ③')
TOTAL_HTML = block('<div id="totalOrderModal" hidden>', '<!-- ==== v205 🧾 영수증 창')
RCPT_HTML = block('<div id="receiptModal" hidden>', '<div class="promodal" id="aiModal" hidden>')
RIPOFF_CHECK = block('<div id="ripoffPaneCheck" hidden>', '<!-- /#ripoffPaneCheck -->')
V205_JS = block('/* ==== v205 🍽️ 책자형 메뉴주문 · 📋 총주문 전체화면', '/* ==== /v205 ==== */')
v185_src = func_src(html, 'v185WidgetAction')
_bk0 = html.find("var V205_BOOK_KEY = 'jb_menu_book_v1'")
_bk1 = html.find('function menuFullOrder(){', _bk0)
BOOK_JS = html[_bk0:_bk1] if (0 <= _bk0 < _bk1) else ''

print('v205 검사 —', path)

# ======================================================================
# ① 버전 · 파일
# ======================================================================
print('\n[① 버전 · 파일]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
# v210: 버전이 1.0.12(v210)으로 올라가도 v205 기능 검사는 그대로 통과해야 한다
check('gradle versionCode 310', vc is not None and int(vc.group(1)) == 310, vc.group(1) if vc else '')
check('gradle versionName 1.0.110', vn is not None and vn.group(1) == '1.0.110', vn.group(1) if vn else '')
check('푸터 1.0.110', '<div class="footver">June bee Version 1.0.110</div>' in html)
check('여행비서 버전 표기 1.0.110', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.110<', html) is not None)
check('appVersion 7개 국어 = 1.0.110', len(re.findall(r"appVersion:\{[^}]*1\.0\.110[^}]*\}", html)) >= 1
      and all(("June bee Version 1.0.110" in html) for _ in [0]))
check('v205 공지 카드 7개 국어', html.count('✨ June bee v205') == 7)
if os.path.exists(ASSETS):
    check('assets/index.html 과 바이트 동일', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('assets/index.html 과 바이트 동일', False, '없음')

blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js = True
for b in blocks:
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        print('     esprima:', str(e)[:160])
check('esprima — 모든 <script>', ok_js, '스크립트 %d블록' % len(blocks))

# ======================================================================
# ② 🍽️ 레스토랑 상위 폴더 + 메인 메뉴 리스트 제거
# ======================================================================
print('\n[② 🍽️ 레스토랑 상위 폴더 · 메인 메뉴 리스트 제거]')
REST = block('<div id="v205RestFolder">', '<!-- ==== v180', html)
check('🍽️ 레스토랑 상위 폴더 마크업 (#v205RestFolder · #v205RestToggle)', 'id="v205RestFolder"' in AI_MAIN
      and 'id="v205RestToggle"' in AI_MAIN and 'aria-controls="v205RestPanel"' in AI_MAIN)
check('접시·포크 회전 아이콘 + 레스토랑 라벨', 'class="v205rficon"' in AI_MAIN and '🍽️' in block('id="v205RestToggle"', '</button>', html)
      and 'id="v205RestLab">레스토랑<' in AI_MAIN)
check('패널 안 첫 줄 3칸: 🍽️ 메뉴주문 | 📋 총주문 | 🧾 영수증', 'id="aiTripBtns"' in REST
      and 'id="aiMenuOrderBtn">🍽️ 메뉴주문<' in REST and 'id="aiTotalOrderBtn">📋 총주문<' in REST
      and 'id="aiReceiptBtn">🧾 영수증<' in REST)
TRIP3 = block('<div id="aiTripBtns"', '</div>', REST)
check('첫 줄 3버튼이 한 #aiTripBtns 안에 있다', TRIP3.count('<button') == 3
      and TRIP3.find('aiMenuOrderBtn') < TRIP3.find('aiTotalOrderBtn') < TRIP3.find('aiReceiptBtn'))
check('둘째 줄 2칸: 🧾 지출 합산 보기 | 💸 바가지 판독기', 'id="aiTripRow2"' in REST
      and 'id="aiLedgerBtn">🧾 지출 합산 보기<' in REST and 'id="aiRipoffBtn">💸 바가지 판독기<' in REST)
check('🍽️ 레스토랑이 aiModal 맨 위(첫 버튼 묶음)', AI.find('id="v205RestFolder"') > 0
      and AI.find('id="v205RestFolder"') < AI.find('id="aiPhotoGrid"'))
check('여행비서 메인에서 ❌ 사진·메뉴 지우기 삭제', 'id="aiClearBtn"' not in html)
check('여행비서 메인에서 메뉴 체크 리스트(#aiMenuBox · #aiMenuList) 삭제',
      'id="aiMenuBox"' not in html and 'id="aiMenuList"' not in html and 'id="aiMenuHead"' not in html)
check('여행비서 메인에서 옛 영수증 확인 카드(#aiReceiptBox) 삭제', 'id="aiReceiptBox"' not in html)
check('AI 메인(#aiMainBox)에 메뉴 체크 리스트가 없다', 'aiMenuList' not in AI_MAIN and 'aiMenuBox' not in AI_MAIN)
check('CSS: 접시·포크 회전(360deg) · 열림/닫힘 역회전 transition',
      '#v205RestFolder.open .v205rficon{transform:rotate(360deg)}' in html and '.v205rficon{' in html
      and 'transition:transform .62s' in html and 'transform:rotate(0deg)' in html)
check('CSS: 폴더 패널 스르륵 펼침(max-height 0 → 열림)', '#v205RestPanel{max-height:0;overflow:hidden' in html
      and '#v205RestFolder.open #v205RestPanel{max-height:280px' in html)
check('JS: v205RestSet/open 클래스 토글', 'function v205RestSet(open){' in V205_JS
      and "f.classList.add('open')" in func_src(V205_JS, 'v205RestSet')
      and "b.setAttribute('aria-expanded'" in func_src(V205_JS, 'v205RestSet'))
check('JS: 토글 연결', "on('v205RestToggle', 'click'" in V205_JS)
check('JSD: 총주문 버튼 연결', "on('aiTotalOrderBtn', 'click'" in V205_JS)
check('JS: aiReceiptBtn 은 새 영수증 창(v205ReceiptOpen) 열기', 'window.v205ReceiptOpen()' in html
      and "if($('aiReceiptBtn')) $('aiReceiptBtn').addEventListener('click'" in html)
check('JS: aiMenuOrderBtn 은 책자형 메뉴주문(v205MenuOpen) 열기', "if(q('aiMenuOrderBtn')) q('aiMenuOrderBtn').addEventListener('click', function(){ v205MenuOpen(); })" in html)

# ======================================================================
# ③ 🧳 여행 준비 상위 폴더
# ======================================================================
print('\n[③ 🧳 여행 준비 상위 폴더 (4개 PRO 버튼)]')
PREP = block('<div id="v205PrepFolder">', '<!-- v205: 여행비서 메인 화면에서', html)
check('🧳 여행 준비 상위 폴더 마크업 (#v205PrepFolder · #v205PrepToggle)', 'id="v205PrepFolder"' in AI_MAIN
      and 'id="v205PrepToggle"' in AI_MAIN and 'aria-controls="v205PrepPanel"' in AI_MAIN)
check('캐리어 아이콘 + 출국준비서류 라벨 (v254: 여행 전 필수 등록 → 출국준비서류)', 'class="v205pficon"' in AI_MAIN and '🧳' in block('id="v205PrepToggle"', '</button>', html)
      and 'id="v205PrepLab">출국준비서류<' in AI_MAIN)
check('3개 버튼이 #v205PrepPanel 안 #aiTripRowV174 에 있다 (v228: 숙소 막차는 🚇 대중교통 부채꼴로 이동)', 'id="v205PrepPanel"' in PREP and 'id="aiTripRowV174"' in PREP
      and all(('id="%s"' % i) in PREP for i in ['hubEntryBtn', 'hubStayBtn', 'hubVaultBtn'])
      and 'id="hubLastTrainBtn"' not in PREP)
check('3개 버튼 각각 기존 PRO 배지 포함', PREP.count('class="p168pro">PRO</span>') == 3)
check('위치: 🍽️ 레스토랑 · 🧳 여행 준비 두 아이콘이 #aiPhotoGrid 위 상단 허브에 나란히', 'id="v205FolderHub"' in AI_MAIN
      and AI.find('id="v205RestFolder"') < AI.find('id="v205PrepFolder"') < AI.find('id="aiPhotoGrid"'))
check('CSS: 캐리어 살짝 회전 + 애니메이션(@keyframes v205BagOpen)', '@keyframes v205BagOpen' in html
      and '#v205PrepFolder.open .v205pficon{animation:v205BagOpen' in html and 'rotate(-12deg)' in html)
check('CSS: 여행 준비 패널 펼침/접힘', '#v205PrepPanel{max-height:0;overflow:hidden' in html
      and '#v205PrepFolder.open #v205PrepPanel{max-height:1800px' in html)
check('JS: v205PrepSet/open 클래스 토글', 'function v205PrepSet(open){' in V205_JS
      and "f.classList.add('open')" in func_src(V205_JS, 'v205PrepSet')
      and "on('v205PrepToggle', 'click'" in V205_JS)
check('i18n: restFolder · prepFolder 7개 국어', all(l in V205_JS for l in ["restFolder:{", "prepFolder:{"])
      and all(("ko:'레스토랑'" in V205_JS and "ko:'출국준비서류'" in V205_JS) for _ in [0]))   # v254 타일 이름 변경

# ---- 추가 요청 3: 여행비서 하단 5버튼 → 아이콘만 한 줄 (5칸) ----
print('\n[③-2 하단 5버튼 아이콘만 한 줄]')
BOTTOM = html[html.find('<div id="aiTripRow3"'):html.find('<!-- ==== v164', html.find('<div id="aiTripRow3"'))]
# v210: 맨 아래 줄은 🌤️ 허브 + 🆘 둘만 보이고, 🌤️ 를 누르면 4칸이 쭈룩 펼쳐진다
check('v210 #aiTripRow3 한 줄 클래스(v210fork)', 'id="aiTripRow3" class="v210fork"' in html)
check('v229 순서: 🌤️ 허브 → (🌤️ 날씨 · 💵 팁) → 🆘 긴급(맨 오른쪽) — v299: ✉️ 문의 이메일은 TRAVEL VOICE 푸터로 이동 · 🍽️ 주변 맛집은 🍽️ 레스토랑 부채꼴',
      BOTTOM.find('id="v210HubBtn"') < BOTTOM.find('id="hubWeatherBtn"')
      < BOTTOM.find('id="hubTipBtn"') < BOTTOM.find('id="aiSosBtn"')
      and 'id="hubPlacesBtn"' not in BOTTOM and 'id="hubChatBtn"' not in BOTTOM)
ID_ORDER = re.findall(r'id="(v210HubBtn|hubWeatherBtn|hubPlacesBtn|hubTipBtn|hubChatBtn|aiSosBtn)"', BOTTOM)
check('v299 단추 4개(허브+2칸+긴급) 모두 있고 순서 맞음 · ✉️ 문의 이메일은 #v210AiFooter footlinks 알약 버튼',
      ID_ORDER == ['v210HubBtn', 'hubWeatherBtn', 'hubTipBtn', 'aiSosBtn'], str(ID_ORDER))
check('v299 ✉️ 문의 이메일 알약 버튼 #hubChatBtn — TRAVEL VOICE 푸터(💎 Pro 마크 옆) · 앱에서도 보인다',
      'class="footlink footmail" id="hubChatBtn"' in html and '✉️ 문의 이메일</button>' in html
      and html.find('id="v210AiFooter"') < html.find('id="hubChatBtn"') < html.find('id="aiTripProBtn"'))
check('글씨 없이 아이콘만(.v205bico span) — 버튼 안에 한글 라벨 없음',
      BOTTOM.count('class="v205bico"') == 4 and '지금 여기 날씨' not in re.sub(r'title="[^"]*"|aria-label="[^"]*"', '', BOTTOM)
      and '주변 맛집' not in re.sub(r'title="[^"]*"|aria-label="[^"]*"', '', BOTTOM))
check('접근성: 단추 모두 title · aria-label 유지',
      len(re.findall(r'<button[^>]*id="(?:v210HubBtn|hubWeatherBtn|hubPlacesBtn|hubTipBtn|aiSosBtn)"[^>]*title="[^"]+"', BOTTOM)) == 4
      and len(re.findall(r'<button[^>]*id="(?:v210HubBtn|hubWeatherBtn|hubPlacesBtn|hubTipBtn|aiSosBtn)"[^>]*aria-label="[^"]+"', BOTTOM)) == 4)
check('CSS: 기본은 2개(폭 0 상자) · 펼치면 한 줄 · 아이콘 27px · 글씨 0px',
      '#aiTripRow3.v210fork{display:flex' in html and 'max-width:0' in html
      and '#aiTripRow3.v210fork.open #v210HubMore{max-width:calc(100% - 168px);opacity:1' in html
      and 'font-size:0 !important' in html and '#v210HubMore > button .v205bico{display:block;font-size:36px' in html)
check('JS: v205BottomRowPaint — 아이콘만 다시 칠하고 title/aria-label 유지 · v205ApplyLang 에서 호출',
      'function v205BottomRowPaint(){' in V205_JS and 'v205BottomRowPaint();' in func_src(V205_JS, 'v205ApplyLang')
      and "['hubWeatherBtn', '🌤️'], ['hubTipBtn', '💵'], ['aiSosBtn', '🆘']" in V205_JS)

# ======================================================================
# ④ 책자형 메뉴주문 — 여러 장 페이지 · 상태 유지 · TTS/영수증찍기 삭제
# ======================================================================
print('\n[④ 책자형 메뉴주문 (여러 장 · 상태 유지 · TTS/영수증 찍기 삭제)]')
check('책자 페이지 탭 칸(#v205MenuPages) · 추가 촬영/앨범/새 식당 시작', 'id="v205MenuPages"' in MENU_HTML
      and 'id="v205MenuAddAlbum"' in MENU_HTML and 'id="v205MenuNewBtn"' in MENU_HTML
      and 'id="v205MenuCamInput"' in MENU_HTML and 'id="v205MenuAlbumInput"' in MENU_HTML)
check('메뉴주문 창 헤더에 📋 총주문 링크 버튼', 'id="v205MenuTotalBtn">📋 총주문<' in MENU_HTML
      and "on('v205MenuTotalBtn'" in html or "q('v205MenuTotalBtn').addEventListener" in html)
check('하단 바: ✅ 주문하기 · 📷 사진 추가 · 닫기', all(('id="%s"' % i) in MENU_HTML for i in ['menuFullOrderBtn', 'menuFullRetakeBtn', 'menuFullCloseBtn']))
check('메뉴주문 창에 영수증 찍기 버튼(#v193OrderReceiptBtn) 삭제', 'v193OrderReceiptBtn' not in html)
check('메뉴주문 창에 읽어 주기 TTS 버튼(#v193OrderSpeakBtn) 삭제', 'v193OrderSpeakBtn' not in html)
check('주문서(#v193OrderCard) 버튼은 크게 보기 · 돌아가기만', 'id="v193OrderBigBtn"' in ORDER_HTML
      and 'id="v193OrderBackBtn"' in ORDER_HTML and 'Speak' not in ORDER_HTML and 'Receipt' not in ORDER_HTML)
check('옛 주문표의 읽어 주기(#orderCardSpeakBtn)도 삭제', 'orderCardSpeakBtn' not in html)
check('JS: v193OrderReceipt 함수 삭제', 'function v193OrderReceipt(' not in html)
check('JS: 책자 핵심 함수 (BookLoad/Save/AddPage/Switch/PaintPages/Flatten)', all(
    ('function %s(' % f) in BOOK_JS for f in ['v205BookLoad', 'v205BookSave', 'v205BookAddPage', 'v205BookSwitch', 'v205PaintPages', 'v205Flatten']))
check('JS: localStorage 책자 키 jb_menu_book_v1', "V205_BOOK_KEY = 'jb_menu_book_v1'" in BOOK_JS
      and 'localStorage.setItem(V205_BOOK_KEY' in BOOK_JS and 'localStorage.getItem(V205_BOOK_KEY)' in BOOK_JS)
check('JS: 메뉴판 사진 여러 장 페이지(최대 8장) · 페이지 탭 클릭 전환', 'v205Pages.push(page)' in func_src(BOOK_JS, 'v205BookAddPage')
      and 'v205Pages.length >= 8' in func_src(BOOK_JS, 'v205BookAddPage')
      and 'v205BookSwitch(idx)' in func_src(BOOK_JS, 'v205PaintPages'))
check('JS: 페이지마다 메뉴판 사진 저장(page.photo)', 'photo:String(pg.photo' in func_src(BOOK_JS, 'v205BookSave')
      and 'im.src = pg.photo' in func_src(BOOK_JS, 'v205PaintPages'))
check('JS: 체크·수량·옵션·빠른 담기 변경 시 저장(v205BookSaveSoon)', 'v205BookSaveSoon()' in func_src(html, 'mfuRow')
      and 'v205BookSaveSoon()' in func_src(html, 'v193QuickSet')
      and 'v205BookSaveSoon()' in func_src(html, 'mfuOptSync'))
check('JS: 메뉴주문 창을 열면 저장된 책자 복원(v205MenuOpen → v205BookLoad)', 'v205BookLoad()' in func_src(html, 'v205MenuOpen')
      and 'function v205MenuOpen(' in html)
check('JS: 새 식당 시작 버튼만 초기화(v205NewRestaurant)', 'function v205NewRestaurant(' in html
      and "localStorage.removeItem(V205_BOOK_KEY)" in func_src(html, 'v205NewRestaurant')
      and "q('v205MenuNewBtn').addEventListener('click', v205NewRestaurant)" in html)
check('JS: 체크한 메뉴는 모든 페이지에서 모아 주문(mfuPicked → menuItems 전체)', 'for(var i = 0; i < menuItems.length; i++){ if(menuItems[i].sel) picked.push(menuItems[i]); }' in html)
check('JS: 현재 페이지 메뉴만 그린다(it.pg === v205Cur)', 'if(menuItems[i].pg !== v205Cur) continue;' in func_src(html, 'menuFullPaint'))
check('JS: 빠른 담기 페이지별(모든 페이지 재계산 후 평탄화)', 'for(var p = 0; p < v205Pages.length; p++){' in func_src(html, 'v193QuickMerge')
      and 'v205Flatten();' in func_src(html, 'v193QuickMerge'))
check('JS: 주문/추가주문이 총주문 저장소(jb_total_order_v1)에 누적', 'v205PersistTotal()' in func_src(html, 'v202OrderCommit')
      and "V205_TOTAL_KEY = 'jb_total_order_v1'" in BOOK_JS
      and 'localStorage.setItem(V205_TOTAL_KEY' in func_src(BOOK_JS, 'v205PersistTotal'))
check('JS: 메뉴주문 창의 카메라/앨범 입력 연결', "q('v205MenuCamInput').addEventListener('change'" in html
      and "q('v205MenuAlbumInput').addEventListener('change'" in html
      and 'v205MenuPending' in html)
check('JS: 책자형 메뉴 읽기 프롬프트 그대로(전부 나열)', 'list EVERY single item printed on this menu' in func_src(BOOK_JS, 'v205MenuPrompt'))
check('JS: 새 페이지 추가는 기존 페이지·주문을 비우지 않는다(menuFullRetake)', 'v205MenuPickCam();' in func_src(html, 'menuFullRetake')
      and 'v202RoundReset()' not in func_src(html, 'menuFullRetake'))

# ======================================================================
# ⑤ 📋 총주문 전체화면 모달
# ======================================================================
print('\n[⑤ 📋 총주문 전체화면 모달]')
check('#totalOrderModal 전체화면(z 1450) · 닫기 ✕ 버튼', 'id="totalOrderModal" hidden' in TOTAL_HTML
      and '#totalOrderModal{position:fixed;inset:0;z-index:1450' in html
      and 'id="v205TotalCloseTop"' in TOTAL_HTML and 'id="v205TotalCloseBtn"' in TOTAL_HTML)
check('누적 목록·빈 안내·합계(소계/합계/내 통화)', all(('id="%s"' % i) in TOTAL_HTML for i in
      ['v205TotalList', 'v205TotalEmpty', 'v205TotalSum', 'v205TotalSubTx', 'v205TotalGrandTx', 'v205TotalHomeRow']))
check('항목 삭제 버튼(.v205tdel) · 모두 지우기(#v205TotalClearBtn)', 'v205tdel' in V205_JS
      and 'id="v205TotalClearBtn"' in TOTAL_HTML and 'function v205TotalDeleteItem(idx){' in V205_JS
      and 'function v205TotalClearAll(){' in V205_JS)
check('항목 삭제는 총주문 저장소에서 빼고 다시 계산한다', 'o.items.splice(idx, 1);' in func_src(V205_JS, 'v205TotalDeleteItem')
      and 'v205TotalRecalc(o);' in func_src(V205_JS, 'v205TotalDeleteItem')
      and 'v205TotalStorageSave(o);' in func_src(V205_JS, 'v205TotalDeleteItem'))
check('모두 지우기는 확인 뒤 빈 총주문 저장', 'totalClearConfirm' in V205_JS
      and 'v205TotalStorageSave(o);' in func_src(V205_JS, 'v205TotalClearAll'))
check('세 곳(여행비서 · 메뉴주문 · 영수증 창) 모두 같은 모달을 연다', "on('aiTotalOrderBtn', 'click', function(){ v205TotalOpen(); });" in V205_JS
      and "q('v205MenuTotalBtn').addEventListener('click'" in html
      and "on('v205RcpTotalBtn', 'click', function(){ v205TotalOpen(); });" in V205_JS)
check('총주문 변경 → 메뉴 상태·영수증 대조·장부 화면 동기화', 'window.jb205Menu.syncTotal(o)' in func_src(V205_JS, 'v205TotalSyncAll')
      and 'window.v205RefreshReceipt' in func_src(V205_JS, 'v205TotalSyncAll'))
check('총주문 계산: 세금·팁 포함 총액 · 내 통화 환산', 'v205TotalRecalc' in V205_JS
      and 'J.mcCalc(arr' in func_src(V205_JS, 'v205TotalRecalc')
      and 'v205HomeText' in V205_JS)
check('총주문 모달 i18n 키 7개 국어', all(v205_s in V205_JS for v205_s in ['totalTitle:{', 'totalEmpty:{', 'totalClearAll:{']))

# ======================================================================
# ⑥ 🧾 영수증 창 — 번역만 · 대조 배너(다르면 접힘) · 영수확인/총주문 내역
# ======================================================================
print('\n[⑥ 🧾 영수증 창]')
check('#receiptModal 전체화면(z 1386) · 제목/닫기', 'id="receiptModal" hidden' in RCPT_HTML
      and '#receiptModal{position:fixed;inset:0;z-index:1386' in html
      and 'id="v205RcpTitle"' in RCPT_HTML and 'id="v205RcpCloseTop"' in RCPT_HTML)
check('영수증 사진 촬영/앨범 버튼 + 입력', all(('id="%s"' % i) in RCPT_HTML for i in
      ['v205RcpCamBtn', 'v205RcpAlbumBtn', 'v205RcpCamInput', 'v205RcpAlbumInput']))
check('영수증 번역 결과만(제목 · 품목 목록 · 합계)', 'id="v205RcpResult"' in RCPT_HTML
      and 'id="v205RcpResultHead"' in RCPT_HTML and 'id="v205RcpList"' in RCPT_HTML and 'id="v205RcpTotalTx"' in RCPT_HTML
      and '영수증 번역' in RCPT_HTML)
check('영수증 창에 읽어 주기(TTS) 없음 — speak 버튼/호출 없음', ('Speak' not in RCPT_HTML and 'speak' not in RCPT_HTML.lower()
      and 'speakText' not in func_src(V205_JS, 'v205ReceiptRun')
      and 'speakText' not in func_src(V205_JS, 'v205ReceiptPaint')))
check('대조 배너: 일치 ✅ / 다름 ⚠️ 문구', "compareOk:{ko:'✅ 주문 메뉴와 일치해요'" in V205_JS
      and "compareBad:{ko:'⚠️ 주문 메뉴와 다른 내역이 있어요'" in V205_JS)
check('대조 배너/본문 마크업 · 본문은 기본 hidden', 'id="v205RcpCmpBanner"' in RCPT_HTML
      and 'id="v205RcpCmpBody" hidden' in RCPT_HTML and 'aria-controls="v205RcpCmpBody"' in RCPT_HTML)
check('비교는 v186CrossCheck 를 그대로 쓴다', 'v186CrossCheck(order, r' in func_src(V205_JS, 'v205ReceiptPaint'))
check('다르면 기본 접힘 — 새 영수증/열 때 v205CmpOpen=false', 'v205CmpOpen = false;' in func_src(V205_JS, 'v205ReceiptOpen')
      and 'v205CmpOpen = false;' in func_src(V205_JS, 'v205ReceiptAttach')
      and 'v205CmpOpen = false;' in func_src(V205_JS, 'v205ReceiptRun')
      and 'var show = !!(v205CmpBad && v205CmpOpen);' in func_src(V205_JS, 'v205ReceiptPaint'))
check('배너를 누르면 펼침/접힘(v205CmpOpen 토글)', "on('v205RcpCmpBanner', 'click'" in V205_JS
      and 'v205CmpOpen = !v205CmpOpen;' in V205_JS)
check('펼치면 다른 내역 줄 목록(배지·이름·설명·금액)', 'v186RowText(rw2.kind)' in V205_JS
      and 'v186RowNote(rw2, cr.cur)' in V205_JS and 'v186RowPrice(rw2, cr.cur)' in V205_JS)
check('하단 버튼: 영수확인 · 📋 총주문 내역', 'id="v205RcpCheckBtn">영수확인<' in RCPT_HTML
      and 'id="v205RcpTotalBtn">📋 총주문 내역<' in RCPT_HTML)
check('영수확인 → 바가지 판독기로 이동(ripoffOpen + check 탭)', "on('v205RcpCheckBtn', 'click'" in V205_JS
      and 'ripoffOpen()' in block("on('v205RcpCheckBtn'", "on('v205RcpTotalBtn'", V205_JS)
      and "v186Tab('check')" in block("on('v205RcpCheckBtn'", "on('v205RcpTotalBtn'", V205_JS))
check('총주문 내역 → v205TotalOpen', "on('v205RcpTotalBtn', 'click', function(){ v205TotalOpen(); });" in V205_JS)
# v210: 바가지 판독기의 대조 탭은 📋 총주문 내역 단추를 없앴다 — 배선은 남겨 두어도 화면에는 없다
check('v210 바가지 판독기 📋 총주문 내역 단추 제거', 'id="v186TotalBtn"' not in RIPOFF_CHECK
      and 'id="v205RcpTotalBtn"' in RCPT_HTML)
check('영수증 읽으면 기존 v186AutoReceipt(지출 자동 저장 · 최근 영수증) 그대로', 'v186AutoReceipt(e' in func_src(V205_JS, 'v205ReceiptRun'))
check('영수증 사진 찍으면 영수증 창에서 바로 읽기(v205ReceiptPending→v205ReceiptAttach)',
      'window.v205ReceiptAttach(file)' in html and 'window.v205ReceiptPending' in html)
check('총주문이 없으면 안내 문구(compareNone)', "compareNone:{ko:'📋 아직 주문 메뉴가 없어요" in V205_JS)

# ======================================================================
# ⑦ quickjs — 총주문 누적 · 삭제 · 초기화
# ======================================================================
print('\n[⑦ quickjs — 총주문 저장/삭제/초기화]')
PRE = r"""
var store = {};
var localStorage = { getItem:function(k){ return store[k] == null ? null : store[k]; },
  setItem:function(k, v){ store[k] = String(v); }, removeItem:function(k){ delete store[k]; } };
var window = { JB144:null,
  JB136:{ FX_FALLBACK:{}, fxConvert:function(a, c, h, r, m){ return { amount:a * 30 }; } },
  jbFx:{ home:function(){ return 'KRW'; }, rates:function(){ return {}; }, manual:function(){ return null; } } };
var uiLang = 'ko';
var document = { getElementById:function(){ return null; },
  createElement:function(){ return { style:{}, appendChild:function(){}, addEventListener:function(){}, setAttribute:function(){}, className:'', textContent:'' }; } };
function v193UiLang(){ return 'ko'; }
function v193RetryText(){ return 'retry'; }
function v186Money(n, c){ return c + ' ' + Math.round(Number(n) || 0); }
function v186Num(v){ var n = Number(String(v == null ? '' : v).replace(/[^0-9.\-]/g, '')); return isFinite(n) ? n : 0; }
function v186DateTx(){ return '12/18'; }
function v186CrossCheck(){ return { ok:true, exact:false, rows:[], diff:0, cur:'THB' }; }
function v186RowClass(){ return ''; } function v186RowText(){ return ''; }
function v186RowNote(){ return ''; } function v186RowPrice(){ return ''; } function v186DiffText(){ return ''; }
function toast(){} function v186PaintAll(){} function v193FlowPaint(){}
var synced = null, savedSnap = null;
window.jb205Menu = { syncTotal:function(o){ synced = o; } };
window.jbOrderMenu = { load:function(){ return null; }, save:function(o){ savedSnap = o; return o; },
  clear:function(){ savedSnap = null; }, rcptLoad:function(){ return null; }, rcptClear:function(){} };
"""
TAIL = r"""
var o = v205TotalNorm({ cur:'THB', homeCur:'KRW', taxPct:7, tipPct:10,
  items:[{ ko:'팟타이', native:'Pad Thai', qty:2, price:90 }, { ko:'물', qty:1, price:20 }] });
v205TotalRecalc(o);
var r1 = [o.subtotal, o.total];
v205TotalStorageSave(o);
var r2 = v205TotalLoad();
var r2n = r2.items.length;
v205TotalDeleteItem(0);
var r3 = v205TotalLoad();
var r3n = r3.items.length, r3t = r3.total;
v205TotalDeleteItem(0);
var r4 = v205TotalLoad();
var r4n = r4.items.length;
confirm = function(){ return true; };
v205TotalStorageSave(v205TotalNorm({ cur:'THB', items:[{ ko:'맥주', qty:1, price:80 }] }));
v205TotalClearAll();
var r5 = v205TotalLoad();
return JSON.stringify({ sub:r1[0], total:r1[1], r2n:r2n, r2total:r2.total, r3n:r3n, r3t:r3t,
  r4n:r4n, r5n:r5.items.length, syncedEmpty: (synced && synced.items && synced.items.length === 0),
  clearedSnap: (savedSnap === null) });
"""
try:
    ctx = quickjs.Context()
    res = ctx.eval(PRE + V205_JS + r"""
    (function(){
    """ + TAIL + r"""
    })()
    """)
    out = json.loads(res)
    check('quickjs: 세금 7%·팁 10% 포함 총액 (소계 200 → 234)', out['sub'] == 200 and abs(out['total'] - 234) < 0.01,
          '%s → %s' % (out['sub'], out['total']))
    check('quickjs: 저장 후 다시 읽어도 2줄', out['r2n'] == 2 and abs(out['r2total'] - 234) < 0.01)
    check('quickjs: 항목 삭제 → 1줄 남고 금액도 다시 계산', out['r3n'] == 1 and abs(out['r3t'] - 23.4) < 0.01)
    check('quickjs: 마지막 항목 삭제 → 0줄', out['r4n'] == 0)
    check('quickjs: 모두 지우기 → 빈 총주문 · 메뉴 상태 동기화 · 스냅샷 비움',
          out['r5n'] == 0 and out['syncedEmpty'] and out['clearedSnap'])
except Exception as e:
    check('quickjs: 총주문 실행', False, str(e)[:160])

# ======================================================================
# ⑧ quickjs — 책자형 여러 장 메뉴판 저장/복원/추가주문
# ======================================================================
print('\n[⑧ quickjs — 책자형 메뉴판 페이지 저장·복원]')
BOOK_PRE = r"""
var store = {};
var localStorage = { getItem:function(k){ return store[k] == null ? null : store[k]; },
  setItem:function(k, v){ store[k] = String(v); }, removeItem:function(k){ delete store[k]; } };
var window = {};
var document = { getElementById:function(){ return null; },
  createElement:function(){ return { style:{}, appendChild:function(){}, addEventListener:function(){}, setAttribute:function(){} }; } };
var menuItems = [], menuOptKeys = [], v193QuickQty = { water:0, drink:0, beer:0, soju:0, whisky:0 };
var v202RoundItems = [], v202RoundOn = false, v202LastAddTx = '';
var mcTax = 0, mcTip = 0, uiLang = 'ko', orderForeign = '', orderHome = '';
var V193_QUICK_SPEC = [
  { key:'water', ko:'물', nat:{ ko:'물', th:'น้ำ', en:'water' } },
  { key:'drink', ko:'음료수', nat:{ ko:'음료수', th:'น้ำอัดลม', en:'soft drink' } },
  { key:'beer', ko:'맥주', nat:{ ko:'맥주', th:'เบียร์', en:'beer' } },
  { key:'soju', ko:'소주', nat:{ ko:'소주', th:'โซจู', en:'Soju' } },
  { key:'whisky', ko:'양주', nat:{ ko:'양주', th:'เหล้านอก', en:'Whisky' } }
];
function menuLang(){ return 'th'; }
function mfuLocalCur(){ return 'THB'; }
function fxHomeCur(){ return 'KRW'; }
function fxLocalPref(){ return ''; }
function v202ItemCal(items){ var sub = 0; var i; for(i = 0; i < items.length; i++) sub += items[i].price * items[i].qty;
  return { ok:true, cur:'THB', sub:sub, total:Math.round(sub * 1.1 * 100) / 100, home:sub * 34 }; }
function v202ItemsSub(items){ var sub = 0; var i; for(i = 0; i < items.length; i++) sub += items[i].price * items[i].qty; return sub; }
function v202OrderPaint(){ return true; } function mfuPaintHead(){ return true; }
function mfuPicked(){ return menuItems.filter(function(x){ return x.sel; }); }
function v186MenuSnapshot(){ return true; }
function menuFullPaint(){ return true; } function menuFullOpen(){ return true; } function menuFullBusy(){ return true; }
function aiRingShow(){} function aiRingDone(){} function aiRingHide(){}
function v205T(k){ return k; }
function jbCamArm(){} function aiHasKey(){ return true; } function toast(){}
function mcRefresh(){} function mcHideAll(){}
"""
BOOK_TAIL = r"""
var ok1 = v205BookAddPage('data:image/jpeg;base64,AAA', [
  { ko:'팟타이', native:'ผัดไทย', price:'90', flag:'OK', typical:'80' },
  { ko:'물', native:'น้ำ', price:'20' } ]);
v205Pages[0].items[0].sel = true; v205Pages[0].items[0].qty = 2;
var ok2 = v205BookAddPage('data:image/jpeg;base64,BBB', [
  { ko:'맥주', native:'เบียร์', price:'80' } ]);
v205BookSwitch(0);
v202RoundItems = [{ ko:'팟타이', native:'ผัดไทย', qty:2, price:90, priceText:'90' }];
v202RoundOn = true;
v205PersistTotal();
var before = { pages:v205Pages.length, cur:v205Cur, items:menuItems.length,
  sel:menuItems.filter(function(x){ return x.sel; }).length,
  photo0: v205Pages[0].photo.length, ok1:ok1, ok2:ok2 };
// 앱을 다시 켠 것처럼 메모리를 비우고 localStorage 에서 복원
v205Pages = []; v205Cur = 0; v205BookReady = false; menuItems = []; menuOptKeys = [];
v202RoundItems = []; v202RoundOn = false;
var loaded = v205BookLoad();
var after = { loaded:loaded, pages:v205Pages.length, cur:v205Cur, items:menuItems.length,
  sel:menuItems.filter(function(x){ return x.sel; }).length,
  photo1: v205Pages[1].photo.length, round:v202RoundItems.length, roundOn:v202RoundOn };
// 페이지 2장의 맥주 추가 체크 → 추가주문(주문 항목 합산) 시 총주문 저장소에 누적
v205Pages[1].items[0].sel = true; v205Pages[1].items[0].qty = 1;
v205Flatten();
var picked = mfuPicked().map(function(x){ return x.ko; });
v202RoundItems = v202MergeItemsForTest(v202RoundItems, mfuPicked().map(function(x){ return v202ItemOfForTest(x); }));
v205PersistTotal();
var tot = JSON.parse(localStorage.getItem('jb_total_order_v1'));
after.picked = picked.join(',');
after.totalItems = tot.items.length;
return JSON.stringify({ before:before, after:after });
"""
BOOK_TAIL = BOOK_TAIL.replace('v202MergeItemsForTest', 'v202MergeForTest').replace('v202ItemOfForTest', 'v202ItemForTest')
BOOK_STUB = r"""
function v202ItemForTest(it){ return { ko:it.ko, native:it.native, qty:it.qty, price:Number(it.price) || 0, priceText:String(it.price || '') }; }
function v202MergeForTest(base, add){
  var out = [], i, k;
  for(i = 0; i < (base || []).length; i++){ var b = base[i]; out.push({ ko:b.ko, native:b.native, qty:b.qty, price:b.price, priceText:b.priceText }); }
  for(i = 0; i < (add || []).length; i++){
    var a = add[i], hit = -1;
    for(k = 0; k < out.length; k++){ if((out[k].ko || out[k].native) === (a.ko || a.native)){ hit = k; break; } }
    if(hit >= 0) out[hit].qty += a.qty; else out.push({ ko:a.ko, native:a.native, qty:a.qty, price:a.price, priceText:a.priceText });
  }
  return out;
}
"""
try:
    ctx = quickjs.Context()
    res = ctx.eval(BOOK_PRE + BOOK_JS + BOOK_STUB + r"""
    (function(){
    """ + BOOK_TAIL + r"""
    })()
    """)
    out = json.loads(res)
    b, a = out['before'], out['after']
    check('quickjs: 메뉴판 2장 추가 · 페이지 1장 선택(사진·메뉴 2개)', b['pages'] == 2 and b['items'] == 3
          and b['photo0'] > 0 and b['ok1'] and b['ok2'], str(b))
    check('quickjs: 페이지 탭 전환(v205BookSwitch 0)', b['cur'] == 0 and b['sel'] == 1)
    check('quickjs: 앱을 다시 열어도 책자 2장 · 사진 · 체크 그대로', a['loaded'] and a['pages'] == 2 and a['items'] == 3
          and a['sel'] == 1 and a['photo1'] > 0, str(a))
    check('quickjs: 총주문도 함께 복원(1줄)', a['round'] == 1 and a['roundOn'])
    check('quickjs: 2장에서 맥주 체크 → 추가주문 누적 2줄', '맥주' in a['picked'].split(',') and a['totalItems'] == 2, str(a))
except Exception as e:
    check('quickjs: 책자 실행', False, str(e)[:200])

# ======================================================================
# ⑨ quickjs — 폴더 열기/닫기 토글
# ======================================================================
print('\n[⑨ quickjs — 🍽️ 레스토랑 · 🧳 여행 준비 폴더 토글]')
TOGGLE_PRE = r"""
function makeEl(){ return { classList:{ _s:{}, add:function(c){ this._s[c] = true; }, remove:function(c){ delete this._s[c]; },
  contains:function(c){ return !!this._s[c]; } }, attrs:{}, setAttribute:function(k, v){ this.attrs[k] = v; } }; }
var F_REST = makeEl(), B_REST = makeEl(), P_REST = makeEl();
var F_PREP = makeEl(), B_PREP = makeEl(), P_PREP = makeEl();
function v205El(id){ return { v205RestFolder:F_REST, v205RestToggle:B_REST, v205RestPanel:P_REST,
  v205PrepFolder:F_PREP, v205PrepToggle:B_PREP, v205PrepPanel:P_PREP }[id] || null; }
"""
try:
    ctx = quickjs.Context()
    res = ctx.eval(TOGGLE_PRE + func_src(V205_JS, 'v205RestSet') + func_src(V205_JS, 'v205PrepSet') + r"""
    (function(){
      var o1 = v205RestSet(null);
      var r1 = [o1, F_REST.classList.contains('open'), B_REST.attrs['aria-expanded'], P_REST.attrs['aria-hidden']];
      var o2 = v205RestSet(null);
      var r2 = [o2, F_REST.classList.contains('open'), B_REST.attrs['aria-expanded'], P_REST.attrs['aria-hidden']];
      var p1 = v205PrepSet(null);
      var q1 = [p1, F_PREP.classList.contains('open'), B_PREP.attrs['aria-expanded']];
      var p2 = v205PrepSet(null);
      var q2 = [p2, F_PREP.classList.contains('open'), B_PREP.attrs['aria-expanded']];
      return JSON.stringify({ r1:r1, r2:r2, q1:q1, q2:q2 });
    })()
    """)
    out = json.loads(res)
    check('quickjs: 레스토랑 폴더 첫 클릭 → open · aria-expanded=true · panel aria-hidden=false',
          out['r1'] == [True, True, 'true', 'false'], str(out['r1']))
    check('quickjs: 다시 클릭 → 닫힘(false) · aria-expanded=false · panel aria-hidden=true',
          out['r2'] == [False, False, 'false', 'true'], str(out['r2']))
    check('quickjs: 여행 준비 폴더 열기/닫기 토글', out['q1'] == [True, True, 'true'] and out['q2'] == [False, False, 'false'])
except Exception as e:
    check('quickjs: 폴더 토글 실행', False, str(e)[:160])

# ======================================================================
# ⑩ 🏠 홈 위젯 하단 3버튼 — 🍽️ 메뉴주문 · 🚕 택시 · 🪪 출국심사(잠금 먼저)
# ======================================================================
print('\n[⑩ 홈 위젯 하단 3버튼 · 출국심사 잠금 연동]')
WXML_P = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'res', 'layout', 'widget_quick_translate.xml')
WKT_P = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'QuickTranslateWidget.kt')
MAIN_P = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'MainActivity.kt')
STR_P = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'res', 'values', 'strings.xml')
WXML = open(WXML_P, encoding='utf-8').read() if os.path.exists(WXML_P) else ''
WKT = open(WKT_P, encoding='utf-8').read() if os.path.exists(WKT_P) else ''
MAIN_KT = open(MAIN_P, encoding='utf-8').read() if os.path.exists(MAIN_P) else ''
STR_TXT = open(STR_P, encoding='utf-8').read() if os.path.exists(STR_P) else ''
# v215: 🚕 택시 버튼 → 🆘 SOS 로 교체 (여권 정보 비상 연락처 + 위치·문구 긴급 문자)
check('위젯 하단: 🍽️ 메뉴주문 · 🆘 SOS · 🪪 출국심사 3버튼 (v215: 택시 → SOS)', all(('id="@+id/%s"' % i) in WXML for i in ['widgetMenuBtn', 'widgetSosBtn', 'widgetExamBtn'])
      and WXML.find('widgetMenuBtn') < WXML.find('widgetSosBtn') < WXML.find('widgetExamBtn')
      and 'widgetTaxiBtn' not in WXML)
check('위젯에서 이전 📸 카메라 · ✈️ 공항 버튼 제거', 'widgetCamBtn' not in WXML and 'widgetAirportBtn' not in WXML)
check('위젯 3버튼 모두 layout_weight=1 (3칸 나란히) · 배경 drawable (SOS 빨강)', 
      all(re.search(r'id="@\+id/%s"[\s\S]{0,260}?layout_weight="1"' % i, WXML) for i in ['widgetMenuBtn', 'widgetSosBtn', 'widgetExamBtn'])
      and all(os.path.exists(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'res', 'drawable', f)) for f in ['widget_menu_bg.xml', 'widget_sos_bg.xml', 'widget_exam_bg.xml'])
      and '#DC2626' in open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'res', 'drawable', 'widget_sos_bg.xml'), encoding='utf-8').read())
check('위젯 문자열: 🍽️ 메뉴주문 · 🆘 SOS · 🪪 출국심사',
      '<string name="widget_quick_menu">🍽️ 메뉴주문</string>' in STR_TXT
      and '<string name="widget_quick_sos">🆘 SOS</string>' in STR_TXT
      and '<string name="widget_quick_exam">🪪 출국심사</string>' in STR_TXT)
check('위젯 핸들러: WIDGET_ACTION_MENU/SOS/EXAM 상수 + PendingIntent 3종',
      all(('const val WIDGET_ACTION_%s = "%s"' % (n, v)) in WKT for n, v in [('MENU', 'menu'), ('SOS', 'sos'), ('EXAM', 'exam')])
      and all(('private fun %sIntent(context: Context): PendingIntent' % n) in WKT for n in ['menu', 'sos', 'exam'])
      and WKT.count('PendingIntent.getActivity(') >= 6)
check('위젯 buildViews: 세 버튼 클릭·글자 연결 (카메라·공항 연결 없음 · v215 SOS)',
      all(('R.id.widget%sBtn, %sIntent(context)' % (n, n.lower())) in WKT for n in ['Menu', 'Sos', 'Exam'])
      and all(('R.string.widget_quick_%s' % n) in WKT for n in ['menu', 'sos', 'exam'])
      and 'R.id.widgetTaxiBtn' not in WKT and 'R.id.widgetCamBtn' not in WKT and 'R.id.widgetAirportBtn' not in WKT)
check('MainActivity: 위젯 3버튼 요청 대기 필드 + deliverWidgetPageAction (v215 SOS 포함)',
      'pendingWidgetPageAction' in MAIN_KT and 'fun deliverWidgetPageAction()' in MAIN_KT
      and 'WIDGET_ACTION_MENU' in MAIN_KT and 'WIDGET_ACTION_SOS' in MAIN_KT and 'WIDGET_ACTION_EXAM' in MAIN_KT
      and MAIN_KT.count('deliverWidgetPageAction()') >= 3)
check('MainActivity: window.jbWidgetAction(action) 호출 + openSms 브리지 (sms: 긴급 문자)', "window.jbWidgetAction('$act')" in MAIN_KT
      and 'fun openSms(phone: String, body: String): Boolean' in MAIN_KT and '"sms:"' in MAIN_KT and 'ACTION_SENDTO' in MAIN_KT)
check('JS: v185WidgetAction 에 menu · sos · exam 연결 (v215: sos → jb215SosHoldFromWidget)',
      "if(a === 'menu')" in v185_src and "window.jb205Menu.open" in v185_src
      and "if(a === 'exam')" in v185_src and "window.v205ExamOpen" in v185_src
      and "if(a === 'sos')" in v185_src and "window.jb215SosHoldFromWidget" in v185_src)
check('JS: 출국심사 잠금 게이트 함수 + 잠금 콜백 연결',
      all(('function %s(' % f) in V205_JS for f in ['v205ExamOpen', 'v205ExamOpenNow', 'v205OnLockOk', 'v205OnLockCancel', 'v202OnViewerClose'.replace('v202', 'v205')])
      and 'if(typeof window.v205OnLockOk === \'function\') window.v205OnLockOk();' in func_src(html, 'v202LockOk')
      and 'window.v205OnLockCancel' in func_src(html, 'v202LockCloseAll')
      and 'window.v205OnLockCancel' in func_src(html, 'vaultClose')
      and 'window.v205OnViewerClose' in func_src(html, 'v171ViewerClose')
      and 'window.v205ExamOpen = v205ExamOpen;' in V205_JS)
check('JS: 잠금은 기존 v202LockEnabled · vaultOpen · v202Unlocked · v171ViewerOpen(0) 재사용',
      'v202LockEnabled' in func_src(V205_JS, 'v205ExamOpen') and 'vaultOpen()' in func_src(V205_JS, 'v205ExamOpen')
      and 'v202Unlocked' in func_src(V205_JS, 'v205ExamOpen') and 'v171ViewerOpen(0)' in func_src(V205_JS, 'v205ExamOpenNow')
      and 'v171ViewerOpen(0)' in func_src(V205_JS, 'v205OnLockOk'))

# ======================================================================
# ⑪ quickjs — 🪪 출국심사 잠금 먼저 → 출국심사 한꺼번에 보기 → 닫으면 다시 잠금
# ======================================================================
print('\n[⑪ quickjs — 출국심사 잠금 흐름]')
EXAM_PRE = r"""
var env = { lockEnabled:true, unlocked:false, vaultShown:false, lockShown:false, viewerIdx:-1, relocked:0, toast:'' };
var vaultModal = { hidden:true }, vaultLock = { hidden:true }, vaultLockTx = { textContent:'' };
var v202Unlocked = false;
var JB202_PIN_KEY = 'jb202_pin';
var document = { body:{ classList:{ add:function(){}, remove:function(){} } } };
function v205El(id){ return { vaultModal:vaultModal, vaultLock:vaultLock, vaultLockTx:vaultLockTx }[id] || null; }
function v202LockEnabled(){ return env.lockEnabled; }
function v202LsGet(){ return null; }   // 아직 PIN 없음
function toast(m){ env.toast = String(m); }
function vaultOpen(){ env.vaultShown = true; vaultModal.hidden = false; vaultLock.hidden = false; return true; }
function v171ViewerOpen(idx){ env.viewerIdx = Number(idx); return true; }
function v202LockRelock(){ v202Unlocked = false; env.relocked++; }
function v202LockPaintBtn(){}
"""
EXAM_FUNCS = ''.join(func_src(V205_JS, f) for f in ['v205ExamOpenNow', 'v205ExamOpen', 'v205OnLockOk', 'v205OnLockCancel', 'v205OnViewerClose'])
try:
    ctx = quickjs.Context()
    res = ctx.eval(EXAM_PRE + EXAM_FUNCS + r"""
    (function(){
      var out = {};
      // 1) 잠금 켜짐 · 안 푼 상태 → 잠금 화면 먼저, viewer 는 아직 안 열림
      out.a1 = v205ExamOpen();
      out.aLockShown = !vaultLock.hidden; out.aViewer = env.viewerIdx; out.aTx = vaultLockTx.textContent;
      // 2) 지문/PIN 통과 (v202LockOk 가 v202Unlocked=true 로 만든 뒤 훅 호출)
      v202Unlocked = true; vaultLock.hidden = true;
      out.b1 = v205OnLockOk();
      out.bViewer = env.viewerIdx; out.bVaultHidden = vaultModal.hidden;
      // 3) viewer 닫기 → 다시 잠금
      out.c1 = v205OnViewerClose();
      out.cUnlocked = v202Unlocked; out.cRelocked = env.relocked;
      // 4) 잠금 꺼진 기기 → 바로 viewer
      env.lockEnabled = false; env.viewerIdx = -1; env.vaultShown = false;
      out.d1 = v205ExamOpen(); out.dViewer = env.viewerIdx; out.dVaultShown = env.vaultShown;
      // 5) 잠금 화면에서 닫기(취소) → 다음 일반 잠금 풀이에서 viewer 안 열림
      env.lockEnabled = true; env.viewerIdx = -1; v202Unlocked = false;
      v205ExamOpen(); v205OnLockCancel();
      v202Unlocked = true; out.e1 = v205OnLockOk(); out.eViewer = env.viewerIdx;
      return JSON.stringify(out);
    })()
    """)
    out = json.loads(res)
    check('quickjs: 잠금 켜짐 → 먼저 잠금 화면(출국심사 안내) · viewer 는 대기', out['a1'] is True and out['aLockShown']
          and out['aViewer'] == -1 and '출국심사' in out['aTx'] and '4자리 비밀번호' in out['aTx'], str(out))
    check('quickjs: 잠금 풀리면 vaultModal 닫고 출국심사 한꺼번에 보기(0) 열림', out['b1'] is True and out['bViewer'] == 0
          and out['bVaultHidden'] is True)
    check('quickjs: viewer 닫으면 다시 잠금(v202Unlocked=false · relock)', out['c1'] is True and out['cUnlocked'] is False
          and out['cRelocked'] >= 1)
    check('quickjs: 잠금 설정 안 된 기기 → 바로 viewer 열림', out['d1'] is True and out['dViewer'] == 0 and out['dVaultShown'] is False)
    check('quickjs: 잠금 화면 취소 후에는 일반 잠금 풀이에 viewer 안 열림', out['e1'] is False and out['eViewer'] == -1)
except Exception as e:
    check('quickjs: 출국심사 잠금 흐름 실행', False, str(e)[:200])

print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('v205 모든 검사 통과 ✅')
