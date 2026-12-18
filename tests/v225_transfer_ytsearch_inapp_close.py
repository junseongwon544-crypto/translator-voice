# -*- coding: utf-8 -*-
"""v225 검사 — 🔄 환승 플래너 업그레이드(자동 실시간 게이트 · 접이식 아코디언 카드 3개) ·
✕ 닫기 버튼 정리 + 좌우 스와이프 닫기 · 🎥 라이브 안내 4.5초 · 🎓 유튜브 학습 인앱 검색 + 추천 학습 칩 ·
🛍️ 라이브 쇼핑·약국·면세 인앱 팝업 브라우저 + 상품 미리보기 · 🍽️ 메뉴주문 검정 동그라미 ✕ 닫기

  python3 tests/v225_transfer_ytsearch_inapp_close.py [index.html 경로]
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
MAIN_P = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'MainActivity.kt')
MAIN_KT = open(MAIN_P, encoding='utf-8').read() if os.path.exists(MAIN_P) else ''

NONKO = ['en', 'ja', 'zh', 'th', 'vi', 'es']
LANGS = ['ko'] + NONKO
HANGUL = re.compile(r'[\uac00-\ud7af]')
checks = [0]
fails = []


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


def brace_from(src, i):
    if i < 0:
        return ''
    j = src.find('{', i)
    if j < 0:
        return ''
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


def func_src(src, name):
    i = src.find('function ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


def i18n_keys_ok(prefixes, names=None):
    block = cut('  var V215_I18N = {', '\n  };', html)
    missing, hang = [], []
    if names is None:
        names = [k for k in re.findall(r'\n    ([A-Za-z0-9_]+):\{', block) if k.startswith(tuple(prefixes))]
    for k in names:
        m = re.search(r'\n    %s:\{([^\n]*)\}' % re.escape(k), block)
        if not m:
            missing.append((k, 'missing'))
            continue
        body = m.group(1)
        for lg in LANGS:
            vv = re.search(r"(?:^|[,{ ])%s:'([^']*)'" % lg, body)
            if not vv or not vv.group(1).strip():
                missing.append((k, lg))
            elif lg != 'ko' and HANGUL.search(vv.group(1)):
                hang.append((k, lg, vv.group(1)[:20]))
    return missing, hang


print('v225 검사 —', path)

# ======================================================================
print('\n[① 버전 · 파일 · 문법 · 공지]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 234', vc is not None and int(vc.group(1)) == 234, vc.group(1) if vc else '')
check('gradle versionName 1.0.34', vn is not None and vn.group(1) == '1.0.34', vn.group(1) if vn else '')
check('푸터 1.0.34', '<div class="footver">June bee Version 1.0.34</div>' in html)
check('여행비서 버전 표기 1.0.34', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.34<', html) is not None)
check('appVersion 7개 국어 = 1.0.34',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.34'[^}]*es:'June bee Version 1\.0\.34'\}", html) is not None)
check('1.0.34 는 9군데 (푸터·여행비서·appVersion 7개)', html.count('1.0.34') == 9, str(html.count('1.0.34')))
check('v225 공지 카드 7개 국어', html.count('✨ June bee v225 ') == 7, str(html.count('✨ June bee v225 ')))
cards = re.findall(r'✨ June bee v225 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v225 공지 카드 7장 추출', len(cards) == 7, str(len(cards)))
badc = [c[:24] for idx, c in enumerate(cards) if idx > 0 and HANGUL.search(c)]
check('v225 공지 비한국어 6장 한국어 0건', len(cards) == 7 and not badc, str(badc[:3]))
check('v226 공지가 각 언어 맨 위(v225 카드보다 앞) · v224 카드도 7개 국어 유지',
      html.find('✨ June bee v229 ') < html.find('✨ June bee v227 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v234 " % lg) in html for lg in LANGS)
      and html.count('✨ June bee v224 ') == 7)
check('v225 공지 한국어 — 환승 플래너·실시간 게이트·접이식 3개·유튜브 검색·추천 학습 칩·인앱 브라우저·상품 미리보기·검정 동그라미 닫기·4.5초',
      len(cards) == 7 and all(k in cards[0] for k in ['환승 플래너', '실시간 게이트', '접이식 카드 3개', '유튜브 검색', '추천 학습 영상 칩', '인앱', '상품 미리보기', '검정 동그라미', '4.5초']),
      (cards[0][:90] if cards else ''))
check('v225 공지 비한국어에 transfer / gate / YouTube / browser / preview / 4.5 문구', len(cards) == 7 and all(
    any(k in cards[i] for k in ks) for i, ks in [
        (1, ['Transfer planner', 'live gate', 'YouTube study', 'in-app browser', 'Product preview', '4.5 seconds']),
        (2, ['乗継プランナー', 'リアルタイム搭乗口', 'YouTube学習', 'アプリ内ブラウザ', '商品プレビュー', '4.5秒']),
        (3, ['转机规划器', '实时登机口', 'YouTube学习', '应用内浏览器', '商品预览', '4.5秒']),
        (4, ['แผนเปลี่ยนเครื่อง', 'เกตเรียลไทม์', 'YouTube', 'เบราว์เซอร์ในแอป', 'ตัวอย่างสินค้า', '4.5 วินาที']),
        (5, ['Kế hoạch trung chuyển', 'cổng trực tiếp', 'YouTube', 'trình duyệt trong ứng dụng', 'xem trước sản phẩm', '4,5 giây']),
        (6, ['Planificador de transbordo', 'puerta en vivo', 'YouTube', 'navegador dentro de la app', 'vista previa del producto', '4,5 segundos'])]))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js = True
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        print('     esprima block %d:' % bi, str(e)[:160])
check('esprima — 모든 <script>', ok_js, '스크립트 %d블록' % len(blocks_js))
check('assets/index.html 과 바이트 동일', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# ======================================================================
print('\n[② 🔄 환승 플래너 — 자동 실시간 게이트 · 접이식 카드 3개]')
# ======================================================================
V225JS = cut('/* ==== v225 🔄 환승 플래너', '/* ==== /v215 ==== */', html)
check('v225 JS 블록 추출', V225JS.startswith('/* ==== v225') and len(V225JS) > 8000, str(len(V225JS)))
check('v215HtmlTransfer → v225TransferHtml()', 'function v215HtmlTransfer(){\n    /* v225: 맨 위 자동 실시간 게이트 카드 + 접이식 아코디언 카드 3개 (v225TransferHtml) */\n    return v225TransferHtml();\n  }' in html)
check('v215ToolAfter — transfer 면 v225TransferAfter(true)', "if(id === 'transfer'){ try{ v225TransferAfter(true); }catch(eTr225){} }" in html)

V225CSS = cut('  /* ==== v225 🔄 환승 플래너', '  /* ==== /v225 ==== */', html)
check('CSS — 게이트 카드(.v225gatecard) · 아코디언(details.v225acc) · 선택 버튼(.v225opt.on) · 결과 배지(.v225verdict.ok/.sep)',
      '.v225gatecard{' in V225CSS and 'details.v225acc{' in V225CSS and '.v225opt.on{' in V225CSS
      and '.v225verdict.sep{' in V225CSS and '.v225verdict.ok{' in V225CSS)
check('환승 도구 HTML — 맨 위 #v225TrGate · 접이식 details.v215acc.v225acc 3개(#v225TrAcc1~3)',
      "'<div id=\"v225TrGate\">' + v225TrGateCardHtml() + '</div>'" in V225JS
      and V225JS.count('<details class="v215acc v225acc" id="v225TrAcc') == 3
      and 'id="v225TrAcc1"' in V225JS and 'id="v225TrAcc2"' in V225JS and 'id="v225TrAcc3"' in V225JS)
check('아코디언 3개 제목 — 🧳 짐 찾아야 하나요? (수하물 판별) · ⏱️ 대기 시간별 행동 & 추천 코스 · 🧭 터미널 이동 & 환승 팁',
      "v225TrAcc1:{ko:'🧳 짐 찾아야 하나요? (수하물 판별)'" in html
      and "v225TrAcc2:{ko:'⏱️ 대기 시간별 행동 & 추천 코스'" in html
      and "v225TrAcc3:{ko:'🧭 터미널 이동 & 환승 팁'" in html)
check('자동 게이트 조회 — v225SavedFlights(jb179.tickets · jb173b.ticketGet · jb168_lodging_v1 · 입력칸 · jbFlightData)',
      'window.jb179.tickets' in V225JS and 'window.jb173b.ticketGet' in V225JS and "localStorage.getItem('jb168_lodging_v1')" in V225JS
      and "['v202QuickFlight', 'v203OutFlight', 'v203RetFlight', 'v173TicketNo', 'airportFlightInput']" in V225JS
      and 'window.jbFlightData' in V225JS)
check('자동 조회 — v225TrFetchGate 가 워커 ?flight=<code> 를 fetch (버튼 없이 v215ToolAfter→v225TransferAfter→v225TrFetchGate)',
      "base.replace(/\\/+$/, '') + '/?flight=' + encodeURIComponent(code)" in V225JS
      and 'V225_TR.pick = V225_TR.flights.length ? V225_TR.flights[0].flight' in V225JS)
check('게이트 미배정 안내 — "⏳ 아직 게이트가 배정되지 않았어요 (출발 2~3시간 전 다시 확인)"',
      "v225TrGateNone:{ko:'⏳ 아직 게이트가 배정되지 않았어요 (출발 2~3시간 전 다시 확인)'" in html)
check('게이트 카드 — 출발/도착 터미널·게이트 · 경로(→) · 게이트가 둘 다 비면 v225TrGateNone 표시',
      "v225TrDepGate" in V225JS and "v225TrArrGate" in V225JS and 'if(!og && !dg) h += ' in V225JS and "v215T('v225TrGateNone')" in V225JS)
check('짐 판별 — 연결발권(same)/별도 발권(sep) 선택 버튼 + 첫 입국지 US/CN/AU/OTHER 즉시 판별',
      'data-v225-tr-bag="\' + v + \'"' in V225JS and "opt('same', 'v225TrBagSame')" in V225JS and "opt('sep', 'v225TrBagSep')" in V225JS
      and "fopt('US', '🇺🇸', 'v225TrFirstUsS')" in V225JS and "fopt('CN', '🇨🇳', 'v225TrFirstCnS')" in V225JS
      and "fopt('AU', '🇦🇺', 'v225TrFirstAuS')" in V225JS and "fopt('OTHER', '🌏', 'v225TrFirstNoS')" in V225JS)
check('대기 시간 — 3시간 이하/4~6시간/6시간+ 선택 · 입국심사·보안 60분 + 왕복 60분(120분) 차감 · 실제 시간 + 추천 코스 3단계',
      "opt('1', 'v225TrTime1')" in V225JS and "opt('2', 'v225TrTime2')" in V225JS and "opt('3', 'v225TrTime3')" in V225JS
      and 'total - 120' in V225JS and "v225TrUsable', { h:hh, m:mm }" in V225JS
      and 'v225TrCourse1B' in V225JS and 'v225TrCourse2B' in V225JS and 'v225TrCourse3B' in V225JS)
check('터미널 이동 & 환승 팁 — v225TrTip1~3 + 기존 H2/H3(STEB) · 긴급 카드(data-v215-act="big") 유지',
      "['v225TrTip1', 'v225TrTip2', 'v225TrTip3']" in V225JS and "v215GuideCard('trH3', 'trB3')" in V225JS
      and 'V215_TR_CARDS.length' in V225JS and 'data-v215-act="big"' in html.split('function v215CardBtn')[1][:600])
check('v215OnToolClick — data-v225-tr-bag/first/time/flight/refresh 처리',
      "n.getAttribute('data-v225-tr-bag') != null" in html and "v225TrBagPick(v225bag)" in html
      and "v225TrFirstPick(v225first)" in html and "v225TrTimePick(v225time)" in html
      and "v225TrFlightPick(v225fl)" in html and "v225TransferAfter(true); return;" in html)

miss, hang = i18n_keys_ok(['v225Tr'], None)
check('V215_I18N v225 환승 키 전부 7개 국어 완비', not miss, str(miss[:4]))
check('V215_I18N v225 키 비한국어 값에 한글 0건', not hang, str(hang[:3]))

# ======================================================================
print('\n[③ ✕ 닫기 버튼 정리 · 좌우 스와이프 · 라이브 안내 4.5초 · 메뉴주문 검정 ✕]')
# ======================================================================
check('#v215Tool — 하단 ✕ 닫기 막대(#v215ToolBar/#v215ToolCloseBtn) 삭제 · 상단 ← 뒤로 가기(#v225ToolBack)',
      'id="v215ToolCloseBtn"' not in html and 'id="v215ToolBar"' not in html and 'v215ToolCloseBtn' not in html
      and 'id="v225ToolBack"' in html and 'on(\'v225ToolBack\', \'click\', v215ToolClose);' in html)
check('#v223YtModal · #v223AllergyModal — 상단 ✕ 닫기 버튼 삭제 (v223YtCloseBtn · v223AlCloseBtn)',
      'id="v223YtCloseBtn"' not in html and 'id="v223AlCloseBtn"' not in html
      and 'v223YtCloseBtn' not in html and 'v223AlCloseBtn' not in html)
check('V178_LAYERS 맨 앞 — v234 서랍 → v223YtModal · v223AllergyModal (좌우 스와이프·뒤로가기 닫기) → v215Tool 순서',
      "var V178_LAYERS = [\n"
      "    // v234: 🧰 전체 여행 도구 서랍 — 뒤로 가기로 가장 먼저 닫는다\n"
      "    { id:'v234DrawerModal', close:function(){ try{ if(typeof window.v234DrawerClose === 'function') window.v234DrawerClose(); }catch(e){} } },\n"
      in html
      and "    { id:'v223YtModal', close:function(){ try{ v223YtClose(); }catch(e){} } },\n"
      "    { id:'v223AllergyModal', close:function(){ try{ v223AllergyClose(); }catch(e){} } },\n" in html
      and html.find("id:'v223AllergyModal'") < html.find("id:'v215Tool', close"))
check('v178SwipeEnd — 좌우 50px 이상 밀면 v178CloseLayer(L) 로 닫힘 (유튜브·알레르기 공통)',
      'v178CloseLayer(L); return (dx < 0) ? \'left\' : \'right\';' in html and "function v178SwipeEnd(ev){" in html)
fe_toast = func_src(html, 'v217LiveToastShow')
check('🎥 #v217LiveToast — 4.5초(4500ms) 뒤 페이드아웃 320ms → hidden', '}, 4500);' in fe_toast and '}, 320);' in fe_toast and '}, 2400);' not in fe_toast)
check('🍽️ #v212StageFab — 🛒 담기(#v209CartAddBtn) 바로 위 검정 동그라미 ✕ 닫기(#v225MenuCloseFab) · 📋 주문은 그 아래',
      '<div id="v212StageFab">\n'
      '    <button type="button" id="v225MenuCloseFab" aria-label="✕ 닫기"><span class="v212fabric">✕</span><span class="v212fablab" id="v225MenuCloseLab">닫기</span></button>\n'
      '    <button type="button" id="v209CartAddBtn"' in html
      and html.find('id="v225MenuCloseFab"') < html.find('id="v209CartAddBtn"') < html.find('id="v212StageOrderBtn"'))
check('검정 동그라미 스타일 — #v225MenuCloseFab{background:#111827;color:#fff} · 같은 크기(#v212StageFab button 68px 원형)',
      '#v225MenuCloseFab{background:#111827;color:#fff}' in V225CSS
      and '#v212StageFab button{width:68px;height:68px;padding:0;border:0;border-radius:50%' in html)
check('메뉴 닫기 버튼 — 누르면 menuFullClose() (전체화면 메뉴만 닫고 주문 상태 유지) · 라벨 v225CloseShort 7개 국어',
      "var mcb = q('v225MenuCloseFab'); if(mcb) mcb.addEventListener('click', menuFullClose);" in html
      and "if(q('v225MenuCloseLab')) q('v225MenuCloseLab').textContent = T('v225CloseShort');" in html
      and "v225CloseShort:{ko:'닫기', en:'Close', ja:'閉じる', zh:'关闭', th:'ปิด', vi:'Đóng', es:'Cerrar'}" in html)

# ======================================================================
print('\n[④ 🎓 유튜브 학습 인앱 검색 + 추천 학습 영상 칩]')
# ======================================================================
check('#v223YtModal — 검색 입력칸(#v223YtSearch) · 검색 버튼(#v223YtSearchBtn) · 추천 칩(#v223YtRecChips) · 결과(#v223YtResults)',
      'id="v223YtSearch"' in html and 'id="v223YtSearchBtn"' in html
      and 'id="v223YtRecChips"' in html and 'id="v223YtResults"' in html
      and html.find('id="v223YtSearch"') < html.find('id="v223YtUrl"'))
check('검색 실행 — v225YtSearchRun → 워커 ?ytsearch=<query>&lang=<ui>', "base.replace(/\\/+$/, '') + '/?ytsearch=' + encodeURIComponent(q) + '&lang=' + encodeURIComponent(v215UiLang())" in V225JS)
check('검색 결과 항목 — 썸네일(img) · 제목 · 채널 · 길이 · data-v223-yt-pick (누르면 URL 채우고 v223YtLoad 로 자막 로드·재생)',
      'class="v223ytres"' in V225JS and '<img class="v223ytresthumb" src="' in V225JS
      and 'v223ytresttl' in V225JS and 'v223ytresmeta' in V225JS
      and "var url = 'https://www.youtube.com/watch?v=' + id;" in V225JS
      and 'return v223YtLoad(url, true);' in V225JS and "if(inp) inp.value = url;" in V225JS)
check('추천 학습 영상 칩 4개 × 7개 국어 — V225_YT_CHIPS · data-v223-yt-chip · 누르면 검색 실행',
      V225JS.count('V225_YT_CHIPS') >= 2 and "data-v223-yt-chip=\"' + v215Esc(arr[i])" in V225JS
      and "var inp = v215El('v223YtSearch'); if(inp) inp.value = String(q);" in V225JS)
check('유튜브 검색 배선 — 검색 버튼·Enter·추천 칩·결과 클릭', "on('v223YtSearchBtn', 'click'" in html and "on('v223YtSearch', 'keydown'" in html
      and "on('v223YtRecChips', 'click', v225YtChipsClick);" in html and "on('v223YtResults', 'click', v225YtResultsClick);" in html)
miss, hang = i18n_keys_ok(['v223YtSearch', 'v223YtRecHead', 'v223YtOpenVideo'], None)
check('V215_I18N 유튜브 검색 키 7개 국어 완비 · 비한국어 한글 0건', not miss and not hang, str(miss[:3]) + str(hang[:2]))

# ======================================================================
print('\n[⑤ 🛍️ 라이브 쇼핑·약국·면세 인앱 팝업 브라우저 + 상품 미리보기]')
# ======================================================================
check('MainActivity — JsBridge openInAppBrowser(url, title) · showAppBrowser · closeAppBrowser',
      '@JavascriptInterface\n        fun openInAppBrowser(url: String?, title: String?): Boolean' in MAIN_KT
      and 'private fun showAppBrowser(url: String, title: String)' in MAIN_KT
      and 'private fun closeAppBrowser()' in MAIN_KT and 'ui.post { showAppBrowser(u, t) }' in MAIN_KT)
check('MainActivity — Dialog + WebView 팝업(v233: 상단 ← · ✕ 닫기 · 뒤로 가기 한 번에 닫아 라이브 복귀: KEYCODE_BACK + canGoBack)',
      'val dlg = Dialog(this)' in MAIN_KT and 'text = "←"' in MAIN_KT and 'text = "✕"' in MAIN_KT
      and 'android.view.KeyEvent.KEYCODE_BACK' in MAIN_KT and 'w.canGoBack()' in MAIN_KT and 'closeAppBrowser(); true' in MAIN_KT)
check('MainActivity — 앱 종료(onDestroy) 때 closeAppBrowser() 정리', 'try { closeAppBrowser() } catch (e: Exception) { }' in MAIN_KT)
check('index — Native.openInAppBrowser → AndroidBridge.openInAppBrowser(url, title)', "Native.openInAppBrowser = function(url, title){" in html
      and "return !!B.openInAppBrowser(String(url == null ? '' : url), String(title == null ? '' : title));" in html)
check('v225OpenInApp — AND.openInAppBrowser 우선 → 없으면 v215OpenUrl 폴백 · 라이브 카드 링크(url/pvopen)가 사용',
      'function v225OpenInApp(url, title){' in V225JS and "if(AND.openInAppBrowser(u, String(title || ''))) return true;" in V225JS
      and "if(act === 'url'){ v225OpenInApp(String(n.getAttribute('data-v217-url') || ''), (V217_LIVE.data && V217_LIVE.data.product) || '🛍️'); return; }" in html
      and "if(act === 'pvopen'){ v225OpenInApp(String(n.getAttribute('data-v217-url') || ''), (V217_LIVE.data && V217_LIVE.data.product) || '🛍️'); return; }" in html)
check('🛍️ 상품 미리보기 — v217LiveTake 에서 v225ShopPreviewStart(product) · 워커 ?shop_preview=<query>',
      "if(d && (d.product || d.query)){ if(v225ShopPreviewStart(d.product || d.query)) v217LiveCardPaint(); }" in html
      and "base.replace(/\\/+$/, '') + '/?shop_preview=' + encodeURIComponent(s.slice(0, 80))" in V225JS)
check('미리보기 카드 — #v217LivePreview(썸네일 img · 제목 · 가격 요약 · 앱 안에서 보기 버튼) · 실패하면 깔끔히 생략(V217_LIVE.preview=null)',
      "id=\"v217LivePreview\"" in html and 'class="v217pvimg"' in html and 'livePreviewPrice' in html and 'livePreviewLook' in html
      and 'V217_LIVE.preview = data ? { state:\'ok\', data:data } : null;' in V225JS)
miss, hang = i18n_keys_ok(['livePreview'], None)
check('V215_I18N 상품 미리보기 키 7개 국어 완비 · 비한국어 한글 0건', not miss and not hang, str(miss[:3]) + str(hang[:2]))

# ======================================================================
print('\n[⑥ quickjs — 환승 자동 게이트 · 접이식 판별/시간 · 유튜브 검색 · 인앱/미리보기]')
# ======================================================================
# 필요한 조각만 추출
pieces = []
pieces.append(cut('  var V215_LANGS7 = ', '\n', html))
pieces.append(cut('  var V215_I18N = {', '\n  };', html) + '\n  };')
pieces.append(cut('  var V215_TR_CARDS = [', '\n  ];', html) + '\n  ];')
pieces.append(cut('  var V225_TR = {', '\n', html))
for _vl in ['  var v225GateSeq = 0;', '  var v225PvSeq = 0;', '  var v225YtSeq = 0;']:
    pieces.append(_vl)
pieces.append(cut('  var V225_YT_CHIPS = {', '\n  };', html) + '\n  };')
pieces.append(cut('  var V225_YT_SEARCH = {', '\n', html))
for fn in ['v215UiLang', 'v215LangIdx', 'v215Pick', 'v215T', 'v215Tr', 'v215DestLang', 'v215El', 'v215Toast', 'v215Note', 'v215GuideCard', 'v215CardBtn',
           'v225FlightNorm', 'v225FlightOk', 'v225FlightAdd', 'v225SavedFlights', 'v225TrGateCardHtml', 'v225TrPaintGate', 'v225TrFetchGate', 'v225TrFlightPick',
           'v225TransferAfter', 'v225TrBagOutHtml', 'v225TrFirstOutHtml', 'v225TrBagHtml', 'v225TrTimeOutHtml', 'v225TrTimeHtml', 'v225TrTipsHtml',
           'v225TransferHtml', 'v225TrBagPick', 'v225TrFirstPick', 'v225TrTimePick', 'v225OpenInApp', 'v225ShopPreviewStart',
           'v225YtChips', 'v225YtChipsPaint', 'v225YtResultsHtml', 'v225YtResultsPaint', 'v225YtSearchRun', 'v225YtChipsClick', 'v225YtResultsClick']:
    if fn == 'v225OpenInApp':
        # brace_from 은 /^https?:\/\//i 안의 '//' 를 한 줄 주석으로 잘못 읽는다 — 직접 잘라 낸다
        src = cut('  function v225OpenInApp(url, title){', '\n  }\n', html) + '\n  }'
    else:
        src = func_src(html, fn)
    if not src:
        print('  !! missing function', fn)
    pieces.append(src)
BUNDLE = '\n'.join(pieces)

MOCK_HEAD = r'''
function v215Esc(s){ return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
var __els = {};
function __mkEl(id){
  var e = { id:id, style:{ setProperty:function(k,v){ this[k]=v; } }, _attrs:{}, hidden:false, innerHTML:'', textContent:'', value:'', placeholder:'', title:'', scrollTop:0, className:'',
    setAttribute:function(k,v){ this._attrs[k]=String(v); }, getAttribute:function(k){ return this._attrs[k] != null ? this._attrs[k] : null; },
    classList:{ add:function(){}, remove:function(){}, contains:function(){ return false; } }, addEventListener:function(){}, querySelector:function(){ return null; }, querySelectorAll:function(){ return []; } };
  return e;
}
function __el(id){ if(!__els[id]) __els[id]=__mkEl(id); return __els[id]; }
['v225TrGate','v225TrBagBox','v225TrTimeBox','v215ToolScroll','v223YtRecChips','v223YtResults','v223YtSearch','v223YtUrl','v223YtSearchBtn'].forEach(__el);
var document = { getElementById:function(id){ return __els[id] || null; }, body:{ classList:{ add:function(){}, remove:function(){} } }, createElement:function(){ return __mkEl('x'); }, head:{ appendChild:function(){} } };
var __store = {};
var localStorage = { getItem:function(k){ return __store[k]==null ? null : __store[k]; }, setItem:function(k,v){ __store[k]=String(v); }, removeItem:function(k){ delete __store[k]; } };
var __timers = [], __seq = 0;
function setTimeout(fn, ms){ var id=++__seq; __timers.push({ id:id, fn:fn, ms:ms, dead:false }); return id; }
function clearTimeout(id){ for(var i=0;i<__timers.length;i++) if(__timers[i].id===id) __timers[i].dead=true; }
function setInterval(fn, ms){ return ++__seq; }
function clearInterval(){}
var uiLang = 'ko';
function v160UiLang(){ return uiLang; }
function v160T(k, d){ return d == null ? k : d; }
function toast(m){ __toasts.push(String(m)); }
var __toasts = [], __opened = [], __ext = [], __inapp = [], __fetchCalls = [], __ytLoaded = [], __painted = 0;
var AI_PROXY_URL = 'https://june-bee-ai.junseongwon544.workers.dev';
var V223_YT_WORKER = AI_PROXY_URL;
var window = { innerWidth:400, innerHeight:800, addEventListener:function(){}, open:function(u){ __opened.push(u); return true; },
  jb179:{ tickets:function(){ return { outbound:{ flight:'KE660', date:'2027-03-01' }, ret:{ flight:'KE661', date:'2027-03-10' } }; } },
  jb173b:{ ticketGet:function(){ return { flight:'KE662', date:'2027-03-02' }; } } };
var AND = { openExternalUrl:function(u){ __ext.push(u); return true; }, openInAppBrowser:function(u,t){ __inapp.push(String(u) + '|' + String(t)); return true; } };
var __flightReply = { ok:true, iata:'KE660', origin:{ iata:'ICN', terminal:'2', gate:'', friendlyName:'Incheon' }, destination:{ iata:'BKK', terminal:'', gate:'', friendlyName:'Bangkok' } };
var __shopReply = { ok:true, title:'Product Title', snippet:'Nice product summary', price:'12,900원', thumb:'https://img.example/p.jpg', url:'https://shop.example/p' };
var __ytReply = { ok:true, items:[ { id:'abc12345678', title:'Test English Video', channel:'Test Channel', duration:'12:34', thumb:'https://i.ytimg.com/vi/abc12345678/mqdefault.jpg' } ] };
function __thenable(v){ return { then:function(ok, bad){ var out; try{ out = ok ? ok(v) : v; }catch(e){ if(bad) return bad(e); throw e; } if(out && typeof out.then === 'function') return out; return __thenable(out); } }; }
function fetch(url, opts){
  url = String(url); __fetchCalls.push(url);
  var r = { ok:true };
  if(url.indexOf('flight=') >= 0) r = __flightReply;
  else if(url.indexOf('ytsearch=') >= 0) r = __ytReply;
  else if(url.indexOf('shop_preview=') >= 0) r = __shopReply;
  var resp = { ok:true, json:function(){ return __thenable(r); } };
  return __thenable(resp);
}
function v223YtLoad(url, auto){ __ytLoaded.push(String(url) + '|' + String(auto)); return true; }
var V217_LIVE = { mode:'shop', data:{ product:'보조배터리' }, linksOpen:false, taxAp:'', preview:null };
function v217LiveCardPaint(){ __painted++; return true; }
function v217LiveCardClear(){ return true; }
function v215OpenUrl(u){ __ext.push(String(u)); return true; }
var AND_BACKUP = AND;
'''

MOCK_TAIL = r'''
JSON.stringify(__out);
'''

RUN = r'''
var __out = {};
__out.saved = v225SavedFlights();
__out.savedIds = __out.saved.map(function(f){ return f.flight; });
/* ① 자동 게이트 조회 — 저장된 항공편(KE660) 이 버튼 없이 ?flight= 호출 */
v225TransferAfter(true);
__out.fetch1 = __fetchCalls[__fetchCalls.length - 1] || '';
__out.gateHtml1 = __els['v225TrGate'].innerHTML;
__out.gateState1 = JSON.stringify(V225_TR.gate.state);
/* ② 게이트가 비어 있으면 미배정 안내 */
__out.hasNone = __out.gateHtml1.indexOf('⏳ 아직 게이트가 배정되지 않았어요 (출발 2~3시간 전 다시 확인)') >= 0;
__out.hasRoute = __out.gateHtml1.indexOf('ICN → BKK') >= 0 && __out.gateHtml1.indexOf('KE660') >= 0;
/* ③ 게이트가 나오면 터미널·게이트 표시, 미배정 안내 사라짐 */
__flightReply = { ok:true, iata:'KE660', origin:{ iata:'ICN', terminal:'2', gate:'42' }, destination:{ iata:'BKK', terminal:'1', gate:'D5' } };
v225TrFlightPick('KE660');
__out.gateHtml2 = __els['v225TrGate'].innerHTML;
__out.hasGate = __out.gateHtml2.indexOf('T2 · 42') >= 0 && __out.gateHtml2.indexOf('T1 · D5') >= 0 && __out.gateHtml2.indexOf('아직 게이트가 배정되지') < 0;
/* ④ 저장된 항공편 없음 */
window.jb179 = { tickets:function(){ return {}; } };
window.jb173b = { ticketGet:function(){ return {}; } };
V225_TR.pick = '';
v225TransferAfter(true);
__out.hasNoFlight = __els['v225TrGate'].innerHTML.indexOf('저장된 항공편이 없어요') >= 0;
window.jb179 = { tickets:function(){ return { outbound:{ flight:'KE660' } }; } };
window.jb173b = { ticketGet:function(){ return {}; } };
/* ⑤ 접이식 카드 3개 HTML */
var th = v225TransferHtml();
__out.accDetails = (th.split('<details class="v215acc v225acc"').length - 1);
__out.accTitles = ['🧳 짐 찾아야 하나요? (수하물 판별)', '⏱️ 대기 시간별 행동', '🧭 터미널 이동'].every(function(t){ return th.indexOf(t) >= 0; });
__out.thHasSTEB = th.indexOf('STEB') >= 0 && th.indexOf('data-v215-act="big"') >= 0;
__out.thKeys = ['v225TrAcc1','v225TrAcc2','v225TrAcc3','v225TrGate'].every(function(id){ return th.indexOf('id="' + id + '"') >= 0; });
/* ⑥ 짐 판별 — 연결발권 / 별도 발권 · 첫 입국지 US */
v225TrBagPick('same'); __out.bagSame = __els['v225TrBagBox'].innerHTML.indexOf('짐 찾지 않아요') >= 0;
v225TrBagPick('sep');  __out.bagSep = __els['v225TrBagBox'].innerHTML.indexOf('짐을 찾아요') >= 0;
v225TrFirstPick('US'); __out.firstUs = __els['v225TrBagBox'].innerHTML.indexOf('미국 — 환승이라도') >= 0;
v225TrFirstPick('CN'); __out.firstCn = __els['v225TrBagBox'].innerHTML.indexOf('중국 — 국제선 환승') >= 0;
v225TrFirstPick('AU'); __out.firstAu = __els['v225TrBagBox'].innerHTML.indexOf('호주 — 국제선 환승') >= 0;
v225TrFirstPick('OTHER'); __out.firstOther = __els['v225TrBagBox'].innerHTML.indexOf('그 밖의 나라') >= 0;
/* ⑦ 대기 시간 — 실제 놀 수 있는 시간(총 - 120분) + 코스 */
v225TrTimePick('1'); __out.t1 = __els['v225TrTimeBox'].innerHTML;
v225TrTimePick('2'); __out.t2 = __els['v225TrTimeBox'].innerHTML;
v225TrTimePick('3'); __out.t3 = __els['v225TrTimeBox'].innerHTML;
__out.t1ok = __out.t1.indexOf('약 1시간 0분') >= 0 && __out.t1.indexOf('3시간 이하 — 공항 안에서만') >= 0;
__out.t2ok = __out.t2.indexOf('약 3시간 0분') >= 0 && __out.t2.indexOf('4~6시간 — 무료 환승 투어') >= 0;
__out.t3ok = __out.t3.indexOf('약 5시간 0분') >= 0 && __out.t3.indexOf('6시간+ — 근교 시내 반나절') >= 0;
/* ⑧ 유튜브 검색 — 추천 칩 · 검색 · 결과 클릭 시 URL 채우고 로드 */
v225YtChipsPaint();
__out.chipsKo = (__els['v223YtRecChips'].innerHTML.split('data-v223-yt-chip="').length - 1);
__out.chipLab = __els['v223YtRecChips'].innerHTML.indexOf('영어 회화 기초') >= 0;
uiLang = 'en'; v225YtChipsPaint();
__out.chipsEn = __els['v223YtRecChips'].innerHTML.indexOf('English conversation practice') >= 0;
uiLang = 'ko';
v225YtSearchRun('영어 회화');
__out.ytCall = __fetchCalls[__fetchCalls.length - 1] || '';
__out.ytResHtml = __els['v223YtResults'].innerHTML;
__out.ytHas = __out.ytResHtml.indexOf('Test English Video') >= 0 && __out.ytResHtml.indexOf('Test Channel') >= 0 && __out.ytResHtml.indexOf('https://i.ytimg.com/vi/abc12345678/mqdefault.jpg') >= 0 && __out.ytResHtml.indexOf('data-v223-yt-pick="abc12345678"') >= 0;
v225YtResultsClick({ target:{ getAttribute:function(k){ return k === 'data-v223-yt-pick' ? 'abc12345678' : null; } } });
__out.ytUrlVal = __els['v223YtUrl'].value;
__out.ytLoaded = __ytLoaded.length ? __ytLoaded[0] : '';
__out.ytResultsHidden = __els['v223YtResults'].hidden;
/* ⑨ 인앱 브라우저 우선 */
__out.inappRet = v225OpenInApp('https://m.coupang.com/nm/search?q=x', '보조배터리');
__out.inappRec = __inapp.length ? __inapp[0] : '';
__out.inappExt = __ext.length;
AND = { openExternalUrl:function(u){ __ext.push(u); return true; } };
v225OpenInApp('https://m.coupang.com/nm/search?q=y', '보조배터리');
__out.fallbackExt = __ext.length ? __ext[__ext.length - 1] : '';
AND = AND_BACKUP;
/* ⑩ 상품 미리보기 */
v225ShopPreviewStart('보조배터리 10000mAh');
__out.pvCall = __fetchCalls[__fetchCalls.length - 1] || '';
__out.pvState = V217_LIVE.preview ? V217_LIVE.preview.state : '';
__out.pvData = V217_LIVE.preview && V217_LIVE.preview.data ? V217_LIVE.preview.data : {};
__shopReply = { ok:false };
v225ShopPreviewStart('nothing');
__out.pvFailNull = (V217_LIVE.preview === null);
'''

script = MOCK_HEAD + BUNDLE + RUN + MOCK_TAIL
o = {}
try:
    esprima.parseScript(MOCK_HEAD + RUN)
    o = json.loads(quickjs.Context().eval(script))
except Exception as exc:
    print('  quickjs 실행 오류:', str(exc)[:400])
    _ln = re.search(r':(\d+)', str(exc))
    _ls = script.split('\n')
    print('  script lines:', len(_ls))
    if _ln:
        _n = int(_ln.group(1))
        for _i in range(max(0, _n - 4), min(len(_ls), _n + 3)):
            print('   %5d %s' % (_i + 1, _ls[_i][:200]))

check('quickjs: 저장된 항공편 — jb179.tickets(KE660·KE661) + jb173b.ticketGet(KE662) 수집',
      o.get('savedIds') == ['KE660', 'KE661', 'KE662'], str(o.get('savedIds')))
check('quickjs: 자동 게이트 조회 — 버튼 없이 v225TransferAfter → 워커 ?flight=KE660 호출 · 카드에 KE660 ICN → BKK',
      'flight=KE660' in (o.get('fetch1') or '') and o.get('gateState1') == '"ok"' and o.get('hasRoute') is True,
      str(o.get('fetch1')) + ' ' + str(o.get('gateState1')) + ' ' + str((o.get('gateHtml1') or '')[:120]))
check('quickjs: 게이트 미배정 → "⏳ 아직 게이트가 배정되지 않았어요 (출발 2~3시간 전 다시 확인)"',
      o.get('hasNone') is True)
check('quickjs: 게이트 배정되면 T2 · 42 / T1 · D5 표시 · 미배정 안내 사라짐', o.get('hasGate') is True)
check('quickjs: 저장된 항공편이 없으면 v225TrNoFlight 안내', o.get('hasNoFlight') is True)
check('quickjs: 접이식 details 카드 3개 · 제목 3개 · STEB/긴급 카드 유지 · id 4개(v225TrGate·Acc1~3)',
      o.get('accDetails') == 3 and o.get('accTitles') is True and o.get('thHasSTEB') is True and o.get('thKeys') is True,
      str([o.get('accDetails'), o.get('accTitles'), o.get('thHasSTEB'), o.get('thKeys')]))
check('quickjs: 짐 판별 — 연결발권 "짐 찾지 않아요" · 별도 발권 "짐을 찾아요" · 첫 입국지 US/CN/AU/OTHER 즉시 문구',
      o.get('bagSame') is True and o.get('bagSep') is True and o.get('firstUs') is True
      and o.get('firstCn') is True and o.get('firstAu') is True and o.get('firstOther') is True)
check('quickjs: 대기 시간 — 3시간 이하=1시간 0분/공항 안 · 4~6시간=3시간 0분/무료 환승 투어 · 6시간+=5시간 0분/근교 시내',
      o.get('t1ok') is True and o.get('t2ok') is True and o.get('t3ok') is True,
      str([o.get('t1ok'), o.get('t2ok'), o.get('t3ok')]))
check('quickjs: 유튜브 추천 칩 4개(ko/en) · v225YtSearchRun → ?ytsearch=영어 회화&lang=ko',
      o.get('chipsKo') == 4 and o.get('chipLab') is True and o.get('chipsEn') is True
      and ('ytsearch=' in (o.get('ytCall') or '') and 'lang=ko' in (o.get('ytCall') or '')), str(o.get('ytCall')))
check('quickjs: 유튜브 결과 — 썸네일·제목·채널·data-v223-yt-pick 항목 표시',
      o.get('ytHas') is True, str((o.get('ytResHtml') or '')[:160]))
check('quickjs: 결과 클릭 → 입력칸에 youtube.com/watch?v=abc12345678 채우고 v223YtLoad(url, true) 즉시 로드·재생',
      o.get('ytUrlVal') == 'https://www.youtube.com/watch?v=abc12345678'
      and o.get('ytLoaded') == 'https://www.youtube.com/watch?v=abc12345678|true' and o.get('ytResultsHidden') is True,
      str([o.get('ytUrlVal'), o.get('ytLoaded')]))
check('quickjs: 인앱 브라우저 — AND.openInAppBrowser 우선 호출(외부 브라우저 __ext 0) · 다리 없으면 openExternalUrl 폴백',
      o.get('inappRet') is True and o.get('inappRec') == 'https://m.coupang.com/nm/search?q=x|보조배터리'
      and o.get('inappExt') == 0 and o.get('fallbackExt') == 'https://m.coupang.com/nm/search?q=y',
      str([o.get('inappRec'), o.get('inappExt'), o.get('fallbackExt')]))
check('quickjs: 상품 미리보기 — ?shop_preview= 호출 → V217_LIVE.preview ok(제목·가격·썸네일) · 실패하면 null 로 조용히 생략',
      ('shop_preview=' in (o.get('pvCall') or '')) and o.get('pvState') == 'ok'
      and (o.get('pvData') or {}).get('title') == 'Product Title' and (o.get('pvData') or {}).get('price') == '12,900원'
      and (o.get('pvData') or {}).get('thumb') == 'https://img.example/p.jpg' and o.get('pvFailNull') is True,
      str(o.get('pvCall')) + ' ' + str(o.get('pvState')) + ' ' + str(o.get('pvData'))[:120])

print('\n' + '=' * 74)
print('%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패 목록:')
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('v225 모든 검사 통과 ✅')
