# -*- coding: utf-8 -*-
"""v212 검사 — 🍽️ 메뉴주문 3×3·스와이프·동그란 담기/주문·하단 도크 · 🧾 영수증 개편 · 뒤로가기 복귀

준 요청(2026-12-18)
  ① 메뉴주문 사진 등록 화면(#v209PagesView) — 메뉴판 사진 9장이 스크롤 없이 3×3 한 화면,
     아래 사진추가·앨범·새 식당·메뉴 보기 버튼은 한 줄 · 위쪽 총주문·닫기 버튼 삭제
     · 왼쪽으로 슬라이드하면 전체화면 번역 메뉴(#v209Stage)로 전환
  ② 전체화면 번역 메뉴 화면(#v209Stage) — 뭉툭한 ‹ [사진] 1장 / 3장 › 박스 삭제,
     메뉴 맨 위에 겹쳐 1/3 식 투명 글씨만 · 좌우 슬라이드로 창은 안 꺼지고 1↔2↔3 페이지 전환
     · 상단 총주문·닫기·장바구니 정리 → 하단 금액 줄 빈칸에 🛒 장바구니 · 📋 총주문 이동
     · 가로로 길던 초록 🛒 장바구니 담기 바 → 오른쪽 동그란 🛒 담기 원형 버튼
     · 그 바로 아래 같은 크기 동그란 📋 주문 원형 버튼 → 전체화면 총주문
  ③ 📋 총주문 전체화면에서 안드로이드 뒤로가기(v178HandleBack) → 직전 주문메뉴 화면으로 복귀
  ④ 🧾 영수증 화면 — 주문과 다른 품목은 영수증 번역 안에서 빨간색 강조 · 숨기기/보기 토글
     · 주문했는데 영수증에 빠진 메뉴는 카드 맨 아래 녹색 글씨
     · 영수확인 버튼을 영수증 번역 카드 바로 아래 오른쪽으로 이동
     · 영수증 화면에서 오른쪽으로 슬라이드 → 💸 바가지 판독기 화면으로 전환

  python3 tests/v212_menu_order_ux.py [index.html 경로]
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
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-62s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-62s %s' % (name, detail))


def block(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i)
    return src[i:] if j < 0 else src[i:j + len(b)]


def brace_src(src, needle):
    i = src.find(needle)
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


def func_src(src, name, kind='function '):
    i = src.find(kind + name + '(')
    return brace_src(src, kind + name + '(') if i >= 0 else ''


def iife_src(src, name):
    i = src.find('(function ' + name + '(){')
    return brace_src(src, '(function ' + name + '(){') if i >= 0 else ''


print('v212 검사 —', path)

# ======================================================================
# ① 버전 · 파일
# ======================================================================
print('\n[① 버전 · 파일]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 311', vc is not None and int(vc.group(1)) == 311, vc.group(1) if vc else '')
check('gradle versionName 1.0.111', vn is not None and vn.group(1) == '1.0.111', vn.group(1) if vn else '')
check('푸터 1.0.111', '<div class="footver">June bee Version 1.0.111</div>' in html)
check('여행비서 버전 표기 1.0.111', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.111<', html) is not None)
check('appVersion 7개 국어 = 1.0.111',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.111'[^}]*es:'June bee Version 1\.0\.111'\}", html) is not None)
check('v212 공지 카드 7개 국어', html.count('✨ June bee v212') == 7, str(html.count('✨ June bee v212')))
cards = re.findall(r'✨ June bee v212 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v212 공지 카드 7장 추출', len(cards) == 7, str(len(cards)))
badc = [c[:24] for idx, c in enumerate(cards) if idx > 0 and HANGUL.search(c)]
check('v212 공지 비한국어 6장 한국어 0건', len(cards) == 7 and not badc, str(badc[:3]))
check('v212 공지 한국어: 3×3·1/3·담기·주문·총주문 뒤로가기 안내', len(cards) == 7 and '3×3' in cards[0]
      and '1/3' in cards[0] and '주문' in cards[0] and '뒤로 가기' in cards[0])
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
# ② 7개 국어 i18n — v212 키
# ======================================================================
print('\n[② 7개 국어 i18n]')
V205_I18N = block('var V205_I18N = {', '\n};', html)
V212_KEYS = ['v212StagePageNum', 'v212AddShort', 'v212OrderShort', 'v212HideDiff',
             'v212ShowDiff', 'v212RcpMissingHead', 'v212RcpMissingLine']
dict_ok = {}
for k in V212_KEYS:
    m = re.search(r'\n  %s:\{([^\n]*)\}' % k, V205_I18N)
    dict_ok[k] = bool(m) and all(("%s:'" % L) in m.group(1) for L in LANGS)
check('v212 i18n 키 7개 × 7개 국어 완비', all(dict_ok.values()), str([k for k, v in dict_ok.items() if not v]))
bad_lang = []
for k in V212_KEYS:
    m = re.search(r'\n  %s:\{([^\n]*)\}' % k, V205_I18N)
    if not m:
        continue
    body = m.group(1)
    for L in NONKO:
        mm = re.search(r"%s:'([^']*)'" % L, body)
        if mm and HANGUL.search(mm.group(1)):
            bad_lang.append((k, L, mm.group(1)))
check('v212 i18n 비한국어 6개 국어 한국어 0건', not bad_lang, str(bad_lang[:3]))
check('v212StagePageNum = {n}/{m} (1/3 꼴)', bool(re.search(r"v212StagePageNum:\{ko:'\{n\}/\{m\}'", V205_I18N)))
check('v212AddShort ko 담기 · v212OrderShort ko 주문',
      "v212AddShort:{ko:'담기'" in V205_I18N and "v212OrderShort:{ko:'주문'" in V205_I18N)
m_hint = re.search(r'\n  v209StageHint:\{([^\n]*)\}', V205_I18N)
hint_ok = bool(m_hint) and all(("%s:'" % L) in m_hint.group(1) for L in LANGS)
hint_bad = bool(m_hint) and any(HANGUL.search(x) for x in
                                re.findall(r"(?:%s):'([^']*)'" % '|'.join(NONKO), m_hint.group(1)))
check('v209StageHint 새 안내 7개 국어 · 비한국어 한국어 0건', hint_ok and not hint_bad)

# quickjs: 실제 V205_I18N + v205T 로 7개 국어 값 확인
I18N_PRE = r"""
var window = {}; var document = { getElementById:function(){ return null; } };
var uiLang = 'ko';
""" + block('var V205_I18N = {', '\n};', html) + r"""
function v193UiLang(){ return uiLang; }
function v205UiLang(){ try{ if(typeof v193UiLang === 'function') return v193UiLang(); }catch(e){}
  try{ if(typeof uiLang === 'string' && uiLang) return uiLang; }catch(e2){} return 'ko'; }
function v205T(key, vars){
  var row = V205_I18N[key] || {}, l = v205UiLang(), s = row[l];
  if(s == null || s === '') s = row.ko;
  if(s == null) s = key;
  if(vars){ for(var k in vars){ if(Object.prototype.hasOwnProperty.call(vars, k)) s = s.split('{' + k + '}').join(String(vars[k])); } }
  return s;
}
var out = {};
var KL = ['v212StagePageNum','v212AddShort','v212OrderShort','v212HideDiff','v212ShowDiff','v212RcpMissingHead','v212RcpMissingLine'];
for(var i = 0; i < KL.length; i++){
  var per = {};
  for(var j = 0; j < 7; j++){ uiLang = ['ko','en','ja','zh','th','vi','es'][j]; per[uiLang] = v205T(KL[i]); }
  out[KL[i]] = per;
}
uiLang = 'ko';
out.page3 = v205T('v212StagePageNum', { n:1, m:3 });
out.pageFmt = v205T('v212StagePageNum').split('{n}').join('2').split('{m}').join('3');
out.miss = v205T('v212RcpMissingLine', { name:'망고밥', n:2 });
JSON.stringify(out);
"""
try:
    io = json.loads(quickjs.Context().eval(I18N_PRE))
    bad_q = []
    for k in V212_KEYS:
        per = io[k]
        if len(set(per.values())) < 1 or not all(per.get(L) for L in LANGS):
            bad_q.append(k)
        for L in NONKO:
            if HANGUL.search(per.get(L, '')):
                bad_q.append(k + ':' + L)
    check('quickjs v205T — v212 키 7개 국어 값 · 비한국어 한국어 0건', not bad_q, str(bad_q[:4]))
    check('quickjs 페이지 번호 서식 1/3 · 2/3', io.get('page3') == '1/3' and io.get('pageFmt') == '2/3',
          str([io.get('page3'), io.get('pageFmt')]))
    check('quickjs 빠진 메뉴 줄 서식 {name} ×{n}', io.get('miss') == '망고밥 ×2', str(io.get('miss')))
    check('quickjs 담기/주문 ko·en', io['v212AddShort']['ko'] == '담기' and io['v212AddShort']['en'] == 'Add'
          and io['v212OrderShort']['ko'] == '주문' and io['v212OrderShort']['en'] == 'Order')
except Exception as e:
    check('quickjs v205T — v212 키 실행', False, str(e)[:200])

# ======================================================================
# ③ 메뉴주문 — 사진 등록 화면 (3×3 · 한 줄 버튼 · 상단 정리 · 왼쪽 스와이프)
# ======================================================================
print('\n[③ 메뉴주문 사진 등록 화면 — 3×3 · 한 줄 · 상단 정리 · 왼쪽 스와이프]')
MENU_HTML = block('<div id="menuFullModal" hidden>', '<!-- ==== /v142')
_pv0 = MENU_HTML.find('id="v209PagesView"')
_st0 = MENU_HTML.find('id="v209Stage"')
_cv0 = MENU_HTML.find('id="v209CartView"')
_ca0 = MENU_HTML.find('id="menuFullCalc"')
PAGES_MK = MENU_HTML[_pv0:_st0] if 0 <= _pv0 < _st0 else ''
STAGE_MK = MENU_HTML[_st0:_cv0] if 0 <= _st0 < _cv0 else ''
HEAD_MK = MENU_HTML[:MENU_HTML.find('id="menuFullScroll"')] if 'id="menuFullScroll"' in MENU_HTML else ''
CSS = block('<style>', '</style>', html)
V212_CSS = block('/* ==== v212 🍽️ 메뉴주문', '/* ==== /v212 🧾 영수증 css ==== */', html)
V209_JS = block('    /* ==== v209 🍽️ 메뉴주문 전면 개편', '    /* ==== /v209 🍽️ 메뉴주문 장바구니 ==== */', html)
V205_JS = block('/* ==== v205 🍽️ 책자형 메뉴주문 · 📋 총주문 전체화면', '/* ==== /v205 ==== */', html)
V178_JS = block('  var V178_LAYERS = [', '  ];', html, html.find('  var V178_LAYERS = ['))
SWIPE_END = func_src(html, 'v178SwipeEnd')

check('mk 사진 등록 화면: #v205MenuPages · 도구 4버튼 · 빈 안내',
      'id="v205MenuPages"' in PAGES_MK and all(('id="%s"' % i) in PAGES_MK for i in
      ['v209MenuCamBtn', 'v205MenuAddAlbum', 'v205MenuNewBtn', 'v209MenuViewBtn', 'v205MenuEmpty']))
check('mk 사진 등록 화면 상단: #v205MenuTotalBtn · #menuFullTopClose 는 숨김 규칙으로 삭제',
      'id="v205MenuTotalBtn"' in HEAD_MK and 'id="menuFullTopClose"' in HEAD_MK
      and '#menuFullModal.v209ViewPages #v205MenuTotalBtn,#menuFullModal.v209ViewPages #menuFullTopClose{display:none}' in CSS)
check('css 3×3 컴팩트 썸네일 (3열 · gap 6px · 정사각 1/1 · 작은 라벨)',
      '#v205MenuPages{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px' in CSS
      and '.v205ptab{position:relative;display:flex;flex-direction:column;width:100%;height:auto;min-height:0;aspect-ratio:1/1;' in CSS
      and 'font-size:11px;font-weight:900;line-height:1.1;padding:3px 2px' in CSS)
check('css 아래 버튼 한 줄 (4열 그리드 · 작은 글씨 · 줄바꿈 허용)',
      '#v205MenuTools{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:5px' in CSS
      and 'font-size:11px;font-weight:900;line-height:1.15;\n    white-space:normal' in CSS
      and '#v209MenuViewBtn{border:0 !important;' in CSS)
check('js 사진 화면 왼쪽 스와이프 → v209StageOpen(null) · 메뉴 화면에선 v209StageGo',
      'touchstart' in func_src(V209_JS, 'v209MenuWire') and 'touchend' in func_src(V209_JS, 'v209MenuWire')
      and "if(v209MenuView === 'stage') v209StageGo(dx < 0 ? 1 : -1);" in func_src(V209_JS, 'v209MenuWire')
      and "else if(v209MenuView === 'pages' && dx < 0) v209StageOpen(null);" in func_src(V209_JS, 'v209MenuWire'))
check('js window.v212MenuSwipeGate — stage 좌우·pages 왼쪽 밀기는 창 닫기 스와이프를 막는다',
      'window.v212MenuSwipeGate = function(dx){' in V209_JS
      and "if(v209MenuView === 'stage') return true;" in func_src(V209_JS, 'window.v212MenuSwipeGate') if False else
      ('window.v212MenuSwipeGate = function(dx){' in V209_JS and "if(v209MenuView === 'stage') return true;" in V209_JS
       and "if(v209MenuView === 'pages' && Number(dx) < 0) return true;" in V209_JS))
check('js v178SwipeEnd — menuFullModal 은 v212MenuSwipeGate 를 먼저 본다',
      "L.id === 'menuFullModal' && typeof window.v212MenuSwipeGate === 'function' && window.v212MenuSwipeGate(dx)" in SWIPE_END)

# ======================================================================
# ④ 전체화면 번역 메뉴 — 1/3 겹침 · 동그란 담기/주문 · 하단 도크
# ======================================================================
print('\n[④ 전체화면 번역 메뉴 — 1/3 겹침 · 동그란 담기/주문 · 하단 도크]')
check('mk 뭉툭한 페이지 넘김 박스 삭제 (StageTop·Prev·Next·Photo·Dots·BuyRow 없음)',
      all(x not in MENU_HTML for x in ['id="v209StageTop"', 'id="v209StagePrev"', 'id="v209StageNext"',
                                       'id="v209StagePhoto"', 'id="v209StageDots"', 'id="v209StageBuyRow"']))
check('mk 메뉴 맨 위 겹친 페이지 번호 #v209StagePageLab (hint 보다 먼저)',
      'id="v209StagePageLab"' in STAGE_MK and STAGE_MK.find('id="v209StagePageLab"') < STAGE_MK.find('id="v209StageHint"'))
check('css 페이지 번호 — 메뉴 맨 위에 sticky · 투명 · 작은 글씨(11px) · 살짝(0.62)',
      '#v209StagePageLab{position:sticky;top:0;z-index:4;display:block;' in CSS
      and 'text-align:center;font-size:11px;font-weight:800' in CSS
      and 'opacity:.62;pointer-events:none;background:transparent}' in CSS)
FAB_MK = block('<div id="v212StageFab">', '</div>', MENU_HTML)
check('mk 오른쪽 동그란 버튼 줄 #v212StageFab — 🛒 담기 위 · 📋 주문 아래(같은 크기 원형)',
      'id="v212StageFab"' in MENU_HTML and 'id="v209CartAddBtn"' in FAB_MK and 'id="v212StageOrderBtn"' in FAB_MK
      and FAB_MK.find('id="v209CartAddBtn"') < FAB_MK.find('id="v212StageOrderBtn"')
      and 'id="v209CartAddLab"' in FAB_MK and '>담기<' in FAB_MK
      and 'id="v212StageOrderLab"' in FAB_MK and '>주문<' in FAB_MK)
check('mk 담기 버튼은 🛒 그림 + 담기 글씨만 (장바구니 담기 긴 글씨 없음)',
      '<span class="v212fabric">🛒</span><span class="v212fablab" id="v209CartAddLab">담기</span>' in FAB_MK
      and '<span class="v212fabric">📋</span><span class="v212fablab" id="v212StageOrderLab">주문</span>' in FAB_MK)
check('mk #v212StageFab 는 스크롤 영역 밖 (menuFullScroll 다음 · menuFullCalc 앞)',
      MENU_HTML.find('id="v209CartOrderBtn"') < MENU_HTML.find('id="v212StageFab"') < MENU_HTML.find('id="menuFullCalc"'))
check('css 오른쪽 원형 버튼 — 세로로 나란히(flex column) · 오른쪽 12px · 68px 원(50%)',
      '#v212StageFab{position:absolute;right:12px;bottom:var(--v212FabBottom,150px);z-index:6;\n    display:flex;flex-direction:column;align-items:center;gap:10px}' in CSS
      and '#v212StageFab button{width:68px;height:68px;padding:0;border:0;border-radius:50%' in CSS
      and 'gap:10px}' in CSS)
check('css 담기 초록 · 주문 파랑 · 사진/장바구니 화면에선 숨김',
      '#v209CartAddBtn{background:linear-gradient(135deg,#22c55e,#15803d)}' in CSS
      and '#v212StageOrderBtn{background:linear-gradient(135deg,#3b82f6,#1d4ed8)}' in CSS
      and '#menuFullModal.v209ViewPages #v212StageFab,#menuFullModal.v209ViewCart #v212StageFab{display:none}' in CSS)
DOCK_MK = block('<div id="v212StageDock">', 'id="menuFullBar"', MENU_HTML)
check('mk 하단 도크 #v212StageDock — 주문 금액 줄 + 🛒 장바구니 · 📋 총주문 버튼',
      'id="v212StageDock"' in MENU_HTML and 'id="menuFullOrderSum" hidden' in DOCK_MK
      and 'id="v212DockCartBtn"' in DOCK_MK and 'id="v212DockTotalBtn"' in DOCK_MK
      and DOCK_MK.find('id="v212DockCartBtn"') < DOCK_MK.find('id="v212DockTotalBtn"')
      and MENU_HTML.find('id="menuFullOrderSum"') < MENU_HTML.find('id="menuFullBar"'))
check('css 도크 — 메뉴 화면에만 · 금액 줄 빈 가운데(2열)에 버튼 · 라벨 1열 / 금액 3열',
      '#menuFullModal.v209ViewPages #v212StageDock,#menuFullModal.v209ViewCart #v212StageDock{display:none}' in CSS
      and '#v212StageDock.v212SumOn{display:grid;grid-template-columns:auto minmax(0,1fr) auto' in CSS
      and '#v212StageDock.v212SumOn #menuFullOrderSum{display:contents}' in CSS
      and '#v212StageDock.v212SumOn .mfosumRow:not(.mfosumTot) .mfosumVal{grid-column:3;grid-row:1}' in CSS
      and '#v212StageDock.v212SumOn #v212StageActs{grid-column:2;grid-row:1 / span 2' in CSS)
check('css 전체화면 메뉴 상단 정리 — 장바구니 · 총주문 · 닫기 숨김',
      '#menuFullModal.v209ViewStage #v209CartBtn,#menuFullModal.v209ViewStage #v205MenuTotalBtn,\n  #menuFullModal.v209ViewStage #menuFullTopClose{display:none}' in CSS)
check('js v209StagePaint — 1/3 번호 · 담기/주문 글씨 (v212StagePageNum·v212AddShort·v212OrderShort)',
      "T('v212StagePageNum')" in func_src(V209_JS, 'v209StagePaint')
      and "T('v212AddShort')" in func_src(V209_JS, 'v209StagePaint')
      and "T('v212OrderShort')" in func_src(V209_JS, 'v209StagePaint')
      and 'v209StagePrev' not in func_src(V209_JS, 'v209StagePaint')
      and 'v209StagePhoto' not in func_src(V209_JS, 'v209StagePaint'))
check('js v209CartButtonPaint — 상단 · 하단 도크 장바구니 (N) 모두 갱신',
      "q('v212DockCartBtn')" in func_src(V209_JS, 'v209CartButtonPaint'))
check('js v205PaintMenuLabels — v212AddShort · v212OrderShort · totalBtn · cartAdd(aria)',
      "T('v212AddShort')" in func_src(html, 'v205PaintMenuLabels') and "T('v212OrderShort')" in func_src(html, 'v205PaintMenuLabels')
      and "T('totalBtn')" in func_src(html, 'v205PaintMenuLabels') and "T('v209CartAdd')" in func_src(html, 'v205PaintMenuLabels'))
wire = func_src(V209_JS, 'v209MenuWire')
so = func_src(V209_JS, 'v298StageOrder')
check('js v209MenuWire — 📋 주문 → v298StageOrder(장바구니를 총주문에 연결) · 도크 총주문 → v205TotalOpen · 도크 장바구니 → v209CartOpen · v298StageOrder = 장바구니 있으면 v209CartOrder · 비면 v205TotalOpen',
      "q('v212StageOrderBtn')" in wire and 'v298StageOrder()' in wire and "q('v212DockTotalBtn')" in wire and 'window.v205TotalOpen()' in wire
      and "q('v212DockCartBtn')" in wire and 'v209CartOpen()' in wire
      and 'v209CartOrder()' in so and 'window.v205TotalOpen()' in so and 'v209Cart.length' in so)
check('js v212DockSync — 주문 금액이 보이면 v212SumOn 클래스로 가운데 끼워 넣기',
      'function v212DockSync(){' in V209_JS and "dock.classList.add('v212SumOn')" in func_src(V209_JS, 'v212DockSync')
      and "dock.classList.remove('v212SumOn')" in func_src(V209_JS, 'v212DockSync'))
op_src = func_src(html, 'v202OrderPaint')
check('js v202OrderPaint — 숨김/표시 양쪽에서 v212DockSync 호출', op_src.count('v212DockSync') >= 2, str(op_src.count('v212DockSync')))
check('js v212FabSync — 아래 막대 높이를 재어 동그란 버튼 bottom 맞춤',
      'function v212FabSync(){' in V209_JS and "--v212FabBottom" in func_src(V209_JS, 'v212FabSync'))

# ---- quickjs: 메뉴 화면 전환 · 페이지 1/3→2/3 · 스와이프 게이트 · 도크 ----
print('\n[④-2 quickjs — 메뉴 화면 전환 · 페이지 · 스와이프 · 도크]')
MENU_PRE = r"""
var store = {};
var localStorage = { getItem:function(k){ return store[k] == null ? null : store[k]; },
  setItem:function(k, v){ store[k] = String(v); }, removeItem:function(k){ delete store[k]; } };
var __el = {};
function mk(id){
  var e = { id:id, textContent:'', hidden:false, disabled:false, src:'', value:'', style:{ setProperty:function(k,v){ this[k]=v; } },
    offsetHeight:40, _cls:{}, children:[], _l:{},
    classList:{ add:function(c){ this._cls = this._cls || {}; this._cls[c]=true; }, remove:function(c){ if(this._cls) delete this._cls[c]; },
      contains:function(c){ return !!(this._cls && this._cls[c]); } },
    addEventListener:function(t,f){ (this._l=this._l||{})[t]=f; },
    setAttribute:function(k,v){ this['@'+k]=String(v); }, getAttribute:function(k){ return this['@'+k]||null; },
    appendChild:function(c){ this.children.push(c); return c; } };
  e.classList._cls = e._cls;
  var ih = '';
  try{ Object.defineProperty(e, 'innerHTML', { get:function(){ return ih; }, set:function(v){ ih = String(v); e.children = []; } }); }catch(err){}
  __el[id] = e; return e;
}
['v209PagesView','v209Stage','v209CartView','menuFullModal','v209CartBtn','v212DockCartBtn','v209CartTitle','v209CartOrderBtn',
 'v209CartList','v209CartEmpty','v209CartSum','v209StagePageLab','v209StageHint','v209CartAddBtn','v209CartAddLab','v212StageOrderBtn',
 'v212StageOrderLab','v212DockTotalBtn','v212StageDock','menuFullOrderSum','v212StageFab','menuFullScroll','v209CartPrevBtn',
 'v209StageSlide','v209MenuCamBtn','v209MenuViewBtn','v205MenuPages','v205MenuEmpty','menuFullCalc','menuFullBar'].forEach(mk);
var __tmpSeq = 0;
function q(id){ return __el[id] || null; }
var document = { getElementById:function(id){ return __el[id] || null; },
  createElement:function(){ return mk('tmp' + (++__tmpSeq)); } };
var window = { addEventListener:function(){} };
var toastLog = []; function toast(m){ toastLog.push(String(m)); }
function txt(k){ return k; }
var uiLang = 'ko';
var V205_TXT = { v209CartBtn:'🛒 장바구니 ({n})', v209CartPickFirst:'pick', v209CartAdded:'added', v209CartRemoved:'removed',
  v209CartEmpty:'empty', v209CartOrder:'✅ 주문하기', v209CartOrderAdd:'➕ 추가주문', v209CartOrdered:'ordered',
  v209CartPrev:'← 이전단계', v209CartTotalLab:'합계', v209StageView:'✓ 확인 · 메뉴 보기', v212StagePageNum:'{n}/{m}',
  v212AddShort:'담기', v212OrderShort:'주문', v209StageHint:'← → 넘기기', v209CartAdd:'🛒 장바구니 담기', v209CartAdd:'🛒 장바구니 담기',
  v209PrevPage:'이전', v209NextPage:'다음', menuEmpty:'메뉴판 사진을 찍어 주세요' };
function v205T(k){ return V205_TXT[k] || k; }
var JB136 = { fxParsePrice:function(raw, cur){ var n = Number(String(raw||'').replace(/[^0-9.]/g,'')); return n > 0 ? { amount:n, cur:cur || 'THB' } : null; },
  fxAmtLabel:function(a, c){ return String(c) + ' ' + Math.round(a); } };
var menuItems = [], menuOptKeys = [], v193QuickQty = {}, v205Pages = [], v205Cur = 0, v205BookReady = true;
var v202RoundItems = [], v202RoundOn = false, v202LastAddTx = '', mcTax = 0, mcTip = 0;
var __totalOpened = 0; window.v205TotalOpen = function(){ __totalOpened++; return true; };
function mfuLocalCur(){ return 'THB'; }
function mfuPicked(){ var p = []; for(var i=0;i<menuItems.length;i++){ if(menuItems[i].sel) p.push(menuItems[i]); } return p; }
function mfuPrice(it){ return { local: it.price, home: '' }; }
function v202ItemCal(items){ var s=0,i; for(i=0;i<items.length;i++){ s += items[i].price * items[i].qty; }
  return { ok:true, cur:'THB', sub:s, total:s, home:0, local:'THB ' + s }; }
function v202MergeItems(base, add){ return (base||[]).concat(add||[]); }
function v205PersistTotal(){ return true; }
function v205ZeroQuick(){ return { water:0, drink:0, beer:0, soju:0, whisky:0 }; }
function v193QuickMerge(){ return 0; }
function v205BookSaveSoon(){ return true; } function v205BookSave(){ return true; }
function v205BookSwitch(idx){ v205Cur = idx; return idx; }
function v205PaintPages(){ return true; } function v205PaintEmpty(){ return true; }
function menuFullPaint(){ return true; } function v202OrderPaint(){ return true; }
function mcPaintCalc(){ return true; } function v186MenuSnapshot(){ return true; }
function mfuTxt(k){ return k; }
function v205MenuPickCam(){ return true; }
function v209CartAdd(){ return 0; }
"""
MENU_BODY = ''.join([
    func_src(V209_JS, 'v209CartCount'), func_src(V209_JS, 'v209CartBtnLabel'), func_src(V209_JS, 'v209CartButtonPaint'),
    func_src(V209_JS, 'v209MenuSetView'), func_src(V209_JS, 'v209StagePaint'),
    func_src(V209_JS, 'v209StageOpen'), func_src(V209_JS, 'v209StageGo'),
    func_src(V209_JS, 'v212DockSync'), func_src(V209_JS, 'v212FabSync'),
    iife_src(V209_JS, 'v209MenuWire') + ')();',
    block('    /* v212: 전체 모달 좌우 스와이프 닫기(v178SwipeEnd)', '    /* ==== /v209 🍽️ 메뉴주문 장바구니 ==== */', V209_JS),
    'var v209Cart = [], v209CartReady = true, v209MenuView = \'pages\';\n',
    func_src(V209_JS, 'v209CartOpen'), func_src(V209_JS, 'v209CartPrev'), func_src(V209_JS, 'v209CartPaint'),
    func_src(V209_JS, 'v209CartLoad'), func_src(V209_JS, 'v209CartSave'),
    # v298: 📋 주문(장바구니 → 총주문 연결)
    func_src(V209_JS, 'v209CartOptsText'), func_src(V209_JS, 'v209CartToOrderItems'), func_src(V209_JS, 'v209CartOptsUnion'),
    func_src(V209_JS, 'v209CartOrder'), func_src(V209_JS, 'v298StageOrder'),
])
MENU_TAIL = r"""
var r = {};
__el.v212StageDock._cls.v212SumOn = false;
v205Pages = [ { photo:'data:A', items:[], quickQty:v205ZeroQuick() },
              { photo:'data:B', items:[], quickQty:v205ZeroQuick() },
              { photo:'data:C', items:[], quickQty:v205ZeroQuick() } ];
v205Cur = 0; v209MenuView = 'pages';
r.gate_pages_left = window.v212MenuSwipeGate(-70);
r.gate_pages_right = window.v212MenuSwipeGate(70);
// 사진 화면에서 왼쪽으로 밀기 → 전체화면 메뉴로
__el.menuFullModal._l.touchstart({ touches:[{ clientX:300, clientY:400 }] });
__el.menuFullModal._l.touchend({ changedTouches:[{ clientX:180, clientY:404 }] });
r.after_pages_swipe = [ v209MenuView, __el.v209PagesView.hidden, __el.v209Stage.hidden, __el.v209StagePageLab.textContent ];
// 메뉴 화면 좌우 밀기 → 창 안 닫고 페이지 전환
r.gate_stage_left = window.v212MenuSwipeGate(-70);
r.gate_stage_right = window.v212MenuSwipeGate(70);
__el.menuFullModal._l.touchstart({ touches:[{ clientX:300, clientY:400 }] });
__el.menuFullModal._l.touchend({ changedTouches:[{ clientX:170, clientY:404 }] });
r.after_stage_left = [ v209MenuView, v205Cur, __el.v209StagePageLab.textContent ];
__el.menuFullModal._l.touchstart({ touches:[{ clientX:150, clientY:400 }] });
__el.menuFullModal._l.touchend({ changedTouches:[{ clientX:300, clientY:404 }] });
r.after_stage_right = [ v209MenuView, v205Cur, __el.v209StagePageLab.textContent ];
// 첫 장에서 오른쪽 밀기 → 그대로 (창 안 닫힘)
v209StageGo(-1); v209StageGo(-1);
__el.menuFullModal._l.touchstart({ touches:[{ clientX:150, clientY:400 }] });
__el.menuFullModal._l.touchend({ changedTouches:[{ clientX:300, clientY:404 }] });
r.stage_oob = [ v209MenuView, v205Cur, __el.v209StagePageLab.textContent ];
// 🛒 담기 · 📋 주문 버튼 누르기
__el.v209CartAddBtn._l.click();
__el.v212StageOrderBtn._l.click();
__el.v212DockTotalBtn._l.click();
r.total_opened = __totalOpened;
// 하단 도크 — 장바구니 (N) 라벨 갱신
v209Cart = [ { ko:'팟타이', native:'ผัดไทย', qty:2, opts:[], price:90, priceText:'90' } ];
v209CartButtonPaint();
r.cart_labels = [ __el.v209CartBtn.textContent, __el.v212DockCartBtn.textContent ];
// v298: 장바구니에 담긴 메뉴가 있으면 📋 주문 → 총주문에 담고 연다 (v209CartOrder)
__el.v212StageOrderBtn._l.click();
r.order_from_cart = [ v202RoundOn, v202RoundItems.length, v209Cart.length, __totalOpened, v202RoundItems.length ? v202RoundItems[0].ko : '' ];
// 도크 금액 줄 표시 ↔ 숨김
__el.menuFullOrderSum.hidden = true; v212DockSync(); r.dock_off = __el.v212StageDock.classList.contains('v212SumOn');
__el.menuFullOrderSum.hidden = false; v212DockSync(); r.dock_on = __el.v212StageDock.classList.contains('v212SumOn');
// 담기 버튼 글씨 = 🛒 + 담기 (v209StagePaint)
v209StagePaint();
r.add_lab = __el.v209CartAddLab.textContent; r.order_lab = __el.v212StageOrderLab.textContent;
r.add_aria = __el.v209CartAddBtn['@aria-label'];
r.fab_bottom = __el.menuFullModal.style['--v212FabBottom'] || '';
JSON.stringify(r);
"""
try:
    js = MENU_PRE + MENU_BODY + MENU_TAIL
    esprima.parseScript(js)
    mo = json.loads(quickjs.Context().eval(js))
    check('run 사진 화면 왼쪽 스와이프 → 전체화면 메뉴로 (1/3)',
          mo['gate_pages_left'] is True and mo['gate_pages_right'] is False
          and mo['after_pages_swipe'] == ['stage', True, False, '1/3'], str(mo.get('after_pages_swipe')))
    check('run 메뉴 화면 좌우 스와이프 → 창 안 닫고 1/3 ↔ 2/3 ↔ 3/3',
          mo['gate_stage_left'] is True and mo['gate_stage_right'] is True
          and mo['after_stage_left'] == ['stage', 1, '2/3']
          and mo['after_stage_right'] == ['stage', 0, '1/3'], str([mo.get('after_stage_left'), mo.get('after_stage_right')]))
    check('run 첫 장에서 오른쪽 스와이프 → 그대로 1/3 (창 유지)', mo['stage_oob'] == ['stage', 0, '1/3'], str(mo.get('stage_oob')))
    check('run 📋 주문 · 도크 총주문 → 전체화면 총주문 열림 (2회)', mo['total_opened'] == 2, str(mo.get('total_opened')))
    check('run v298: 장바구니에 담은 메뉴가 있으면 📋 주문 → v209CartOrder 로 총주문에 담고 열기 (라운드 1 · 장바구니 비움 · 총주문 열림 3회)',
          mo.get('order_from_cart') == [True, 1, 0, 3, '팟타이'], str(mo.get('order_from_cart')))
    check('run 🛒 장바구니 (N) 라벨 — 상단·도크 모두 갱신', mo['cart_labels'] == ['🛒 장바구니 (2)', '🛒 장바구니 (2)'],
          str(mo.get('cart_labels')))
    check('run 도크 v212SumOn — 금액 줄 숨김↔표시에 따라', mo['dock_off'] is False and mo['dock_on'] is True,
          str([mo.get('dock_off'), mo.get('dock_on')]))
    check('run 동그란 담기/주문 글씨 담기·주문 · aria · bottom 계산',
          mo['add_lab'] == '담기' and mo['order_lab'] == '주문' and '🛒' in mo['add_aria']
          and mo['fab_bottom'].endswith('px'), str([mo.get('add_lab'), mo.get('order_lab'), mo.get('add_aria'), mo.get('fab_bottom')]))
except Exception as e:
    check('quickjs: 메뉴 화면 전환·스와이프·도크 실행', False, str(e)[:240])

# ======================================================================
# ⑤ 안드로이드 뒤로가기 — 총주문에서 주문메뉴로 복귀
# ======================================================================
print('\n[⑤ 안드로이드 뒤로가기 — 총주문 → 주문메뉴 복귀]')
check('V178_LAYERS — totalOrderModal 이 menuFullModal 보다 위(먼저) · receiptModal 도 포함',
      "{ id:'totalOrderModal', close:function(){" in V178_JS and "{ id:'receiptModal'," in V178_JS
      and (0 <= V178_JS.find("id:'totalOrderModal'") < V178_JS.find("id:'menuFullModal'") < V178_JS.find("id:'receiptModal'")
           or V178_JS.find("id:'totalOrderModal'") < V178_JS.find("id:'receiptModal'") < V178_JS.find("id:'menuFullModal'")))
check('V178_LAYERS totalOrderModal close → v205TotalClose', "v205TotalClose" in V178_JS.split("id:'totalOrderModal'")[1].split('}')[0] + V178_JS.split("id:'totalOrderModal'")[1][:160])
check('v178SwipeEnd — 영수증 오른쪽→왼쪽(dx < 0) 밀기 → v267ReceiptToLedger (창 안 닫힘) · 왼쪽→오른쪽(dx > 0)은 기본 닫기(v178CloseLayer)',
      "L.id === 'receiptModal' && dx < 0" in SWIPE_END and 'window.v267ReceiptToLedger' in SWIPE_END
      and "L.id === 'receiptModal' && dx > 0" not in SWIPE_END and 'window.v212ReceiptToRipoff' not in SWIPE_END)

BACK_JS = r"""
var window = globalThis;
var document = { body: { classList: { add:function(){}, remove:function(){} } } };
var __els = { totalOrderModal:{ hidden:false, id:'totalOrderModal' }, menuFullModal:{ hidden:false, id:'menuFullModal' },
              receiptModal:{ hidden:false, id:'receiptModal' }, v171Viewer:{hidden:true}, bigShowModal:{hidden:true},
              photoFullModal:{hidden:true}, liveFullModal:{hidden:true}, orderCardModal:{hidden:true}, rainQuickPop:{hidden:true},
              rainWhereModal:{hidden:true}, padModal:{hidden:true}, recModal:{hidden:true}, indoorModal:{hidden:true},
              sosModal:{hidden:true}, taxiModal:{hidden:true}, airportModal:{hidden:true}, stayModal:{hidden:true},
              entryModal:{hidden:true}, vaultAllModal:{hidden:true}, vaultModal:{hidden:true}, placesModal:{hidden:true},
              ledgerModal:{hidden:true}, ripoffModal:{hidden:true}, weatherModal:{hidden:true}, lastTrainModal:{hidden:true},
              tipModal:{hidden:true}, mapDrawer:{hidden:true}, mapModal:{hidden:true}, noticeModal:{hidden:true},
              helpModal:{hidden:true}, setModal:{hidden:true}, proModal:{hidden:true}, packModal:{hidden:true},
              aiConnectModal:{hidden:true}, aiGuideZoom:{hidden:true}, aiModal:{hidden:true}, aiVoiceModal:{hidden:true},
              transitModal:{hidden:true}, langPanel:{hidden:true}, photoBox:{hidden:true} };
function v178El(id){ return __els[id] || null; }
var log = [];
function v205TotalClose(){ log.push('totalClose'); __els.totalOrderModal.hidden = true; return true; }
function v205ReceiptClose(){ log.push('receiptClose'); __els.receiptModal.hidden = true; return true; }
function menuFullClose(){ log.push('menuClose'); __els.menuFullModal.hidden = true; return true; }
function v178BodyClass(){}
function v178AiInnerClose(){ return false; }
var v178SwStart = null;
function v212ReceiptToRipoff(){ log.push('toRipoff'); v205ReceiptClose(); return true; }
window.v212ReceiptToRipoff = v212ReceiptToRipoff;
function v267ReceiptToLedger(){ log.push('toLedger'); v205ReceiptClose(); return true; }
window.v267ReceiptToLedger = v267ReceiptToLedger;
window.v212MenuSwipeGate = function(dx){ return true; };
function v178SwipeBegin(){} function v178SwipeMove(){}
""" + V178_JS + r"""
  function closeV171ViewerSafe(){ return false; }
  function v178TopLayer(){
    for(var i = 0; i < V178_LAYERS.length; i++){
      var L = V178_LAYERS[i], el = null;
      try{ el = v178El(L.id); }catch(e){ el = null; }
      if(el && !el.hidden) return L;
    }
    return null;
  }
  function v178CloseLayer(L){
    if(!L) return false;
    try{ if(typeof L.close === 'function') L.close(); }catch(e){}
    try{ var el = v178El(L.id); if(el && !el.hidden) el.hidden = true; }catch(e3){}
    return true;
  }
  function v178HandleBack(){
    var L = v178TopLayer();
    if(!L) return false;
    return v178CloseLayer(L);
  }
""" + SWIPE_END.replace('try{\n      // v184', 'try{\n      // v184') + r"""
var out = {};
// ① 주문메뉴(stage) 위에 총주문이 떠 있는 상태에서 뒤로가기 → 총주문만 닫히고 주문메뉴는 그대로
__els.totalOrderModal.hidden = false; __els.menuFullModal.hidden = false; __els.receiptModal.hidden = true;
out.top0 = v178TopLayer().id;
out.back1 = v178HandleBack();
out.after1 = { total:__els.totalOrderModal.hidden, menu:__els.menuFullModal.hidden, log:log.slice(0) };
// ② 이번엔 주문메뉴만 열려 있을 때 뒤로가기 → 메뉴주문 창이 닫힌다 (기존 유지)
out.back2 = v178HandleBack();
out.after2 = { menu:__els.menuFullModal.hidden, log:log.slice(0) };
// ③ v269 영수증 화면에서 왼쪽→오른쪽(dx > 0)으로 밀기 → 창 닫기 (v178CloseLayer → v205ReceiptClose · 판독기 아님)
__els.receiptModal.hidden = false; log.length = 0;
v178SwStart = { x:100, y:300, ms:(new Date()).getTime(), id:'receiptModal' };
var _sw = v178SwipeEnd({ changedTouches:[{ clientX:240, clientY:302 }] });
out.swipeReceipt = [ _sw, __els.receiptModal.hidden, log.slice(0) ];
// ③-b v269 영수증 화면에서 오른쪽→왼쪽(dx < 0)으로 밀기 → 창을 닫지 않고 지출 합산으로 (v267ReceiptToLedger)
__els.receiptModal.hidden = false; log.length = 0;
v178SwStart = { x:240, y:300, ms:(new Date()).getTime(), id:'receiptModal' };
var _swL = v178SwipeEnd({ changedTouches:[{ clientX:100, clientY:302 }] });
out.swipeReceiptLeft = [ _swL, __els.receiptModal.hidden, log.slice(0) ];
// ④ 메뉴 화면(menuFullModal) 좌우 밀기 → 게이트가 막아 창이 안 닫힌다
__els.menuFullModal.hidden = false; log.length = 0;
v178SwStart = { x:100, y:300, ms:(new Date()).getTime(), id:'menuFullModal' };
var _sw2 = v178SwipeEnd({ changedTouches:[{ clientX:240, clientY:302 }] });
out.swipeMenu = [ _sw2, __els.menuFullModal.hidden, log.slice(0) ];
// ⑤ 총주문은 뒤로가기로만 닫힘 (스와이프는 기본 닫기)
JSON.stringify(out);
"""
try:
    esprima.parseScript(BACK_JS)
    bo = json.loads(quickjs.Context().eval(BACK_JS))
    check('run 총주문이 가장 위 — 뒤로가기 → totalOrderModal 만 닫고 v205TotalClose 호출',
          bo['top0'] == 'totalOrderModal' and bo['back1'] is True
          and bo['after1']['total'] is True and bo['after1']['menu'] is False
          and bo['after1']['log'] == ['totalClose'], str(bo.get('after1')))
    check('run 주문메뉴만 있을 때 뒤로가기 → 메뉴주문 창 닫힘 (기존 유지)',
          bo['after2']['menu'] is True and 'menuClose' in bo['after2']['log'], str(bo.get('after2')))
    check('run v269 영수증에서 왼쪽→오른쪽(dx > 0) 밀기 → 창 닫힘(receiptClose) · 판독기 전환 없음',
          bo['swipeReceipt'][0] == 'right' and bo['swipeReceipt'][1] is True and 'receiptClose' in bo['swipeReceipt'][2]
          and 'toRipoff' not in bo['swipeReceipt'][2], str(bo.get('swipeReceipt')))
    check('run v269 영수증에서 오른쪽→왼쪽(dx < 0) 밀기 → v267ReceiptToLedger · 영수증 닫힘 (창이 그냥 꺼지지 않음)',
          bo['swipeReceiptLeft'][0] == '' and bo['swipeReceiptLeft'][1] is True and 'toLedger' in bo['swipeReceiptLeft'][2],
          str(bo.get('swipeReceiptLeft')))
    check('run 메뉴 화면 좌우 밀기 → v212MenuSwipeGate 가 막아 창 유지 (menuClose 없음)',
          bo['swipeMenu'][1] is False and 'menuClose' not in bo['swipeMenu'][2], str(bo.get('swipeMenu')))
except Exception as e:
    check('quickjs: 뒤로가기 · 스와이프 게이트 실행', False, str(e)[:240])

# ======================================================================
# ⑥ 🧾 영수증 개편
# ======================================================================
print('\n[⑥ 🧾 영수증 — 다른 품목 빨간 강조 · 숨기기 토글 · 빠진 메뉴 초록 · 영수확인 이동 · 오른쪽 슬라이드]')
RCPT_HTML = block('<div id="receiptModal" hidden>', '<div class="promodal" id="aiModal" hidden>')
R_RES = block('<div id="v205RcpResult" hidden>', 'id="v212RcpCheckRow"', RCPT_HTML)
R_BAR = block('<div id="v205RcpBar">', '</div>', RCPT_HTML)
check('mk 영수증 번역 카드 — 숨기기 토글(#v212RcpDiffToggle) 이 품목 목록 앞',
      'id="v212RcpDiffToggle"' in R_RES and R_RES.find('id="v212RcpDiffToggle"') < R_RES.find('id="v205RcpList"'))
check('mk 빠진 메뉴 줄(#v212RcpMissing) 이 품목 목록 뒤 · 합계 앞',
      'id="v212RcpMissing"' in R_RES and R_RES.find('id="v205RcpList"') < R_RES.find('id="v212RcpMissing"')
      and R_RES.find('id="v212RcpMissing"') < R_RES.find('id="v205RcpTotalLab"'))
check('mk 영수확인 버튼 — 영수증 번역 카드 바로 아래 오른쪽(#v212RcpCheckRow), 하단 바에선 제거',
      'id="v212RcpCheckRow"' in RCPT_HTML and 'id="v205RcpCheckBtn">영수확인<' in RCPT_HTML
      and RCPT_HTML.find('</div>\n    <!-- v212: 영수확인') >= 0
      and 'v205RcpCheckBtn' not in R_BAR and 'v205RcpTotalBtn' in R_BAR)
check('css 다른 품목 빨간 강조(.v212rcpdiff) · 배지(.v212rcptag) · 초록 빠진 메뉴(#v212RcpMissing #15803d)',
      '#v205RcpList li.v212rcpdiff{background:rgba(220,38,38,.10);border:1px solid rgba(220,38,38,.45)' in CSS
      and '#v205RcpList .v212rcptag{' in CSS and '#15803d' in block('#v212RcpMissing{', '}', CSS)
      and 'color:#b91c1c}' in block('#v205RcpList li.v212rcpdiff{', '}', CSS) + '}')
check('css 영수확인 줄 오른쪽 정렬(#v212RcpCheckRow) · 토글 원형',
      '#v212RcpCheckRow{display:flex;justify-content:flex-end;margin:10px 0 0}' in CSS
      and '#v212RcpDiffToggle{display:inline-flex' in CSS)
check('js v212RcpClassify · v212RcpDiffKind — 품목별 ok/qty/price/extra 분류',
      'function v212RcpClassify(cr, arr){' in html and 'function v212RcpDiffKind(k){' in html
      and "kind = 'extra'" in func_src(html, 'v212RcpClassify') and "kind = rw.kind" in func_src(html, 'v212RcpClassify'))
rp = func_src(html, 'v205ReceiptPaint')
check('js v205ReceiptPaint — 다른 품목 빨간 클래스 · 숨기기 · 빠진 메뉴 · 토글 · 영수확인 줄',
      'v212rcpdiff' in rp and 'v212RcpHideDiff' in rp and "kind === 'missing'" in rp
      and 'v212RcpDiffToggle' in rp and 'v212RcpMissing' in rp and 'v212RcpCheckRow' in rp
      and 'v186RowText(kk)' in rp and 'v186CrossCheck(order0, r' in rp)
check('js 토글 버튼 → v212RcpHideDiff 반전 · v205ReceiptPaint',
      "on('v212RcpDiffToggle', 'click'" in V205_JS and 'v212RcpHideDiff = !v212RcpHideDiff;' in V205_JS)
check('js v212ReceiptToRipoff — 영수증 닫고 → ripoffOpen · v186Tab(check) · paint',
      all(x in func_src(html, 'v212ReceiptToRipoff') for x in
          ['v205ReceiptClose()', 'ripoffOpen()', "v186Tab('check')", 'v186PaintAll()', 'v193FlowPaint()']))
check('js v269 영수증 화면 오른쪽→왼쪽(dx < 0) 슬라이드 → v267ReceiptToLedger (전역과 같은 방향) · 왼쪽→오른쪽 닫기는 전역 v178SwipeEnd 가 맡는다',
      'function v212ReceiptSwipeWire(){' in V205_JS and 'touchstart' in iife_src(V205_JS, 'v212ReceiptSwipeWire')
      and 'touchend' in iife_src(V205_JS, 'v212ReceiptSwipeWire')
      and 'window.v267ReceiptToLedger' in iife_src(V205_JS, 'v212ReceiptSwipeWire')
      and 'v212ReceiptToRipoff' not in iife_src(V205_JS, 'v212ReceiptSwipeWire')
      and 'window.v212ReceiptToRipoff = v212ReceiptToRipoff' in V205_JS)
check('js v267ReceiptToLedger — 영수증 닫고 jbTripOpen() 으로 지출 합산(#ledgerModal) 화면 열기 · window 노출',
      all(x in func_src(html, 'v267ReceiptToLedger') for x in ['v205ReceiptClose()', 'jbTripOpen()'])
      and 'window.v267ReceiptToLedger = v267ReceiptToLedger' in html)
check('js 영수증 새로 열기/찍기/읽을 때 숨기기 상태 초기화', func_src(html, 'v205ReceiptOpen').count('v212RcpHideDiff = false') >= 1)

# ---- quickjs: 영수증 강조 · 숨기기 · 빠진 메뉴 · 판독기 전환 ----
print('\n[⑥-2 quickjs — 영수증 강조·숨기기·빠진 메뉴·판독기 전환]')
RC_PRE = r"""
var __el = {};
function mk(id){
  var e = { id:id, textContent:'', hidden:false, className:'', style:{}, children:[], _l:{},
    addEventListener:function(t,f){ (this._l=this._l||{})[t]=f; },
    setAttribute:function(k,v){ this['@'+k]=String(v); }, getAttribute:function(k){ return this['@'+k]||null; },
    appendChild:function(c){ this.children.push(c); return c; } };
  var ih = '';
  try{ Object.defineProperty(e, 'innerHTML', { get:function(){ return ih; }, set:function(v){ ih = String(v); e.children = []; } }); }catch(err){}
  __el[id] = e; return e;
}
['receiptModal','v205RcpEmpty','v205RcpResult','v205RcpCmp','v205RcpCmpNone','v205RcpResultHead','v205RcpTotalLab',
 'v205RcpWhen','v205RcpList','v212RcpDiffToggle','v212RcpMissing','v212RcpCheckRow','v205RcpTotalTx','v205RcpCmpBanner',
 'v205RcpCmpTx','v205RcpCmpCaret','v205RcpCmpBody','v205RcpRing','v205RcpRetry','v205RcpBusy'].forEach(mk);
var seq = 0;
function document_create(){ return mk('tmp' + (++seq)); }
var document = { getElementById:function(id){ return __el[id] || null; }, createElement:function(){ return document_create(); } };
var window = {};
function v205El(id){ return document.getElementById(id); }
function v205SetTxt(id, tx){ var el = v205El(id); if(el) el.textContent = tx; return el; }
var uiLang = 'ko';
var V205_TXT = { receiptEmpty:'empty', receiptHead:'영수증 번역', receiptTotal:'합계', compareOk:'✅ 주문 메뉴와 일치해요',
  compareBad:'⚠️ 주문 메뉴와 다른 내역이 있어요', compareNone:'none', cmpSummary:'다른 내역 {n}건',
  v212HideDiff:'🙈 다른 항목 숨기기', v212ShowDiff:'👁 다른 항목 보기', v212RcpMissingHead:'✅ 주문했는데 영수증에 빠진 메뉴',
  v212RcpMissingLine:'{name} ×{n}' };
function v205T(k, vars){ var s = V205_TXT[k] || k;
  if(vars){ for(var kk in vars){ if(Object.prototype.hasOwnProperty.call(vars, kk)) s = s.split('{' + kk + '}').join(String(vars[kk])); } }
  return s; }
function v186Money(n, cur){ return (cur || 'THB') + ' ' + n; }
function v205HomeText(t, cur, x){ return ''; }
function v186DateTx(ts){ return '12/18 13:07'; }
function v186NameHit(a, b){
  a = String(a || '').trim().toLowerCase(); b = String(b || '').trim().toLowerCase();
  if(!a || !b) return 0;
  if(a === b) return 1;
  return (a.indexOf(b) >= 0 || b.indexOf(a) >= 0) ? 0.8 : 0;
}
function v186ChargeKind(s){ return /tax|vat|service|팁|세금/i.test(String(s || '')) ? 'tax' : ''; }
function v186RowText(kind){ var m = { missing:'➖ 빠진 품목', extra:'➕ 주문에 없던 품목', price:'💰 가격 다름', qty:'🔢 수량 다름', ok:'✅ 일치' }; return m[kind] || kind; }
function v186RowClass(kind){ return 'v186' + kind; }
function v186RowNote(row, cur){ return ''; }
function v186RowPrice(row, cur){ return ''; }
function v186DiffText(cr){ return ''; }
function v186CrossCheck(order, receipt, opt){
  return { ok:true, exact:false, cur:'THB',
    rows:[ { kind:'ok', name:'ข้าวผัด', native:'ข้าวผัด', qty:1, recQty:1 },
           { kind:'qty', name:'팟타이', native:'ผัดไทย', qty:1, recQty:2 },
           { kind:'missing', name:'망고밥', native:'ข้าวเหนียวมะม่วง', qty:1, recQty:0 },
           { kind:'extra', name:'콜라', native:'โค้ก', qty:0, recQty:1 } ] };
}
var __rcpt = { ts:'2026-12-18T04:07:00Z', shop:'โบสรุเปช็คบิล', cur:'THB', total:295,
  items:[ { ko:'ข้าวผัด', native:'ข้าวผัด', price:75 },
          { ko:'팟타이', native:'ผัดไทย', price:180 },
          { ko:'콜라', native:'โค้ก', price:40 } ] };
var __order = { cur:'THB', total:285, items:[ { ko:'팟타이', native:'ผัดไทย', qty:1, price:90 },
  { ko:'망고밥', native:'ข้าวเหนียวมะม่วง', qty:1, price:120 }, { ko:'ข้าวผัด', native:'ข้าวผัด', qty:1, price:75 } ] };
window.jbOrderMenu = { rcptLoad:function(){ return __rcpt; }, load:function(){ return __order; } };
var v205CmpOpen = false, v205CmpBad = false, v205RcpBusy = false, v212RcpHideDiff = false;
var __ripLog = [];
function v205ReceiptClose(){ __ripLog.push('receiptClose'); __el.receiptModal.hidden = true; return true; }
function ripoffOpen(){ __ripLog.push('ripoffOpen'); return true; }
function v186Tab(t){ __ripLog.push('tab:' + t); return true; }
function v186PaintAll(){ __ripLog.push('paintAll'); return true; }
function v193FlowPaint(){ __ripLog.push('flow'); return true; }
"""
RC_BODY = (func_src(html, 'v212RcpClassify') + func_src(html, 'v212RcpDiffKind') + func_src(html, 'v205ReceiptPaint')
           + func_src(html, 'v212ReceiptToRipoff') + func_src(html, 'v205ReceiptOpen'))
RC_TAIL = r"""
var r = {};
// ① 강조 표시 (숨기기 전)
__el.receiptModal.hidden = false;
v205ReceiptPaint();
r.n_all = __el.v205RcpList.children.length;
r.cls = __el.v205RcpList.children.map(function(li){ return li.className || ''; });
r.tags = __el.v205RcpList.children.map(function(li){ return li.children[0] && li.children[0].children.length ? li.children[0].children[li.children[0].children.length - 1].textContent : ''; });
r.tog_hidden = __el.v212RcpDiffToggle.hidden; r.tog_tx = __el.v212RcpDiffToggle.textContent;
r.miss_hidden = __el.v212RcpMissing.hidden; r.miss_tx = __el.v212RcpMissing.textContent;
r.check_row_hidden = __el.v212RcpCheckRow.hidden;
// ② 숨기기 켜기 → 다른 품목 빠지고 일치하는 것만 남는다
v212RcpHideDiff = true;
v205ReceiptPaint();
r.n_hide = __el.v205RcpList.children.length;
r.hide_cls = __el.v205RcpList.children.map(function(li){ return li.className || ''; });
r.hide_tx = __el.v212RcpDiffToggle.textContent;
r.hide_miss_hidden = __el.v212RcpMissing.hidden;
// ③ 다시 보기
v212RcpHideDiff = false; v205ReceiptPaint();
r.n_show = __el.v205RcpList.children.length;
// ④ 영수확인 버튼 자리 — 영수증 없을 때 숨김
__rcpt = null; v205ReceiptPaint();
r.no_rcpt = [ __el.v205RcpResult.hidden, __el.v212RcpCheckRow.hidden, __el.v212RcpDiffToggle.hidden, __el.v212RcpMissing.hidden ];
// ⑤ v212ReceiptToRipoff — 영수증 닫고 판독기(주문·영수증 탭)
__rcpt = { ts:'2026-12-18T04:07:00Z', shop:'x', cur:'THB', total:295, items:[ { ko:'ข้าวผัด', native:'ข้าวผัด', price:75 } ] };
__el.receiptModal.hidden = false; __ripLog.length = 0;
v212ReceiptToRipoff();
r.rip_log = __ripLog.slice(0); r.rip_rcpt_hidden = __el.receiptModal.hidden;
JSON.stringify(r);
"""
try:
    js = RC_PRE + RC_BODY + RC_TAIL
    esprima.parseScript(js)
    ro = json.loads(quickjs.Context().eval(js))
    check('run 영수증 목록 — 일치 · 수량 다름 · 주문에 없던 품목 3줄', ro['n_all'] == 3, str(ro.get('n_all')))
    check('run 다른 품목 빨간 클래스 (v212rcpdiff v212rcpqty / v212rcpextra) · 일치 줄은 그대로',
          ro['cls'] == ['', 'v212rcpdiff v212rcpqty', 'v212rcpdiff v212rcpextra'], str(ro.get('cls')))
    check('run 다른 품목 배지 글씨 (수량 다름 · 주문에 없던 품목)', ro['tags'][1:] == ['🔢 수량 다름', '➕ 주문에 없던 품목'],
          str(ro.get('tags')))
    check('run 숨기기/보기 토글 보임 · 기본 🙈 다른 항목 숨기기', ro['tog_hidden'] is False and ro['tog_tx'] == '🙈 다른 항목 숨기기',
          str([ro.get('tog_hidden'), ro.get('tog_tx')]))
    check('run 빠진 메뉴 — 카드에 녹색 줄로 표시 (망고밥 ×1)',
          ro['miss_hidden'] is False and '빠진 메뉴' in ro['miss_tx'] and '망고밥 ×1' in ro['miss_tx'], str(ro.get('miss_tx')))
    check('run 영수확인 버튼 줄 — 영수증 있으면 보임', ro['check_row_hidden'] is False)
    check('run 숨기기 → 다른 품목 2개 빠지고 일치 줄 1개만 (v212rcpdiff 없음)',
          ro['n_hide'] == 1 and all('v212rcpdiff' not in c for c in ro['hide_cls']), str(ro.get('hide_cls')))
    check('run 숨긴 뒤 토글 글씨 👁 다른 항목 보기 · 빠진 메뉴는 그대로 보임',
          ro['hide_tx'] == '👁 다른 항목 보기' and ro['hide_miss_hidden'] is False, str(ro.get('hide_tx')))
    check('run 다시 보기 → 3줄 복귀', ro['n_show'] == 3, str(ro.get('n_show')))
    check('run 영수증 없으면 결과·토글·빠진 메뉴·영수확인 줄 모두 숨김', ro['no_rcpt'] == [True, True, True, True],
          str(ro.get('no_rcpt')))
    check('run v212ReceiptToRipoff — 영수증 닫기 → 판독기 열기 → 주문·영수증 탭',
          ro['rip_log'][:3] == ['receiptClose', 'ripoffOpen', 'tab:check'] and ro['rip_rcpt_hidden'] is True,
          str(ro.get('rip_log')))
except Exception as e:
    check('quickjs: 영수증 강조·숨기기·빠진 메뉴·판독기 전환 실행', False, str(e)[:240])

# ---- quickjs: 영수증 화면 오른쪽 스와이프 → 판독기 ----
print('\n[⑥-3 quickjs — 영수증 오른쪽 스와이프]')
RC_SWIPE = r"""
var window = {}; var document = { getElementById:function(id){ return __el[id] || null; } };
var __el = {};
function mkE(id){ var e = { id:id, hidden:false, _l:{}, addEventListener:function(t,f){ this._l[t]=f; },
  setAttribute:function(){}, style:{} }; __el[id] = e; return e; }
['receiptModal'].forEach(mkE);
var __to = 0, __led = 0;
function v205El(id){ return __el[id] || null; }
function v212ReceiptToRipoff(){ __to++; return true; }
window.v212ReceiptToRipoff = v212ReceiptToRipoff;
function v267ReceiptToLedger(){ __led++; return true; }
window.v267ReceiptToLedger = v267ReceiptToLedger;
""" + iife_src(V205_JS, 'v212ReceiptSwipeWire') + ')();' + r"""
var r = {};
__el.receiptModal._l.touchstart({ touches:[{ clientX:120, clientY:400 }] });
__el.receiptModal._l.touchend({ changedTouches:[{ clientX:270, clientY:404 }] });
r.right = __to; r.rightLed = __led;
__el.receiptModal._l.touchstart({ touches:[{ clientX:270, clientY:400 }] });
__el.receiptModal._l.touchend({ changedTouches:[{ clientX:120, clientY:404 }] });
r.leftLed = __led; r.left = __to;
__el.receiptModal._l.touchstart({ touches:[{ clientX:120, clientY:400 }] });
__el.receiptModal._l.touchend({ changedTouches:[{ clientX:130, clientY:520 }] });
r.verticalLed = __led;
JSON.stringify(r);
"""
try:
    esprima.parseScript(RC_SWIPE)
    so = json.loads(quickjs.Context().eval(RC_SWIPE))
    check('run v269 영수증 화면 오른쪽→왼쪽 스와이프 → v267ReceiptToLedger 1회 · 왼쪽→오른쪽 판독기 아님 · 세로 아님',
          so['right'] == 0 and so['rightLed'] == 0 and so['leftLed'] == 1 and so['left'] == 0 and so['verticalLed'] == 1, str(so))
except Exception as e:
    check('quickjs: 영수증 오른쪽 스와이프 실행', False, str(e)[:240])

# ======================================================================
# ⑦ 🧾 지출 합산 보기 정리 — 하단 배치 · 일자별/품목별 탭 · 언어별 환율 · 닫기 제거
# ======================================================================
print('\n[⑦ 🧾 지출 합산 — 하단 배치 · 일자별/품목별 · 언어별 환율 · 닫기 버튼 제거]')
LEDGER_MK = block('<div id="ledgerModal" hidden>', '<!-- ==== /v152 🧾 지출 합산 ==== -->').replace('<!-- ==== /v152 🧾 지출 합산 ==== -->', '')
V160_DICT = block('var V160_T = {', '\n\n\n  };', html)
V212_LEDGER_CSS = block('/* ==== v212 🧾 지출 합산 정리', '/* ==== /v212 🧾 지출 합산 css ==== */', html)

check('mk 지출 합산 하단 배치 — 목록 → 영수증/돌아가기 줄 → 합산 지출 요약 → 선택/모두 지우기(맨 아래)',
      'id="ledgerModal" hidden' in LEDGER_MK
      and LEDGER_MK.find('id="jbLedgerScroll"') < LEDGER_MK.find('id="jbLedgerBar"')
      < LEDGER_MK.find('id="jbLedgerSum"') < LEDGER_MK.find('id="jbLedgerActions"')
      and LEDGER_MK.rstrip().endswith('</div>'))
ACT_MK = block('<div id="jbLedgerActions">', '</div>', LEDGER_MK)
check('mk 맨 아래 삭제 버튼 줄 — 선택 지우기 · 모두 지우기', 'id="jbLedgerSelDelBtn"' in ACT_MK and 'id="jbLedgerAllDelBtn"' in ACT_MK)
check('mk ✕ 닫기 버튼 완전 제거 (jbLedgerCloseTop 없음 · ✕ 닫기 없음)',
      'jbLedgerCloseTop' not in LEDGER_MK and '✕ 닫기' not in LEDGER_MK and 'jbLedgerCloseTop' not in html)
check('mk 📅 일자별 | 🏷️ 품목별 보기 전환 탭이 목록 위에',
      'id="v212LedgerTabs"' in LEDGER_MK and 'id="v212LedgerTabDate"' in LEDGER_MK and 'id="v212LedgerTabItem"' in LEDGER_MK
      and LEDGER_MK.find('id="v212LedgerTabs"') < LEDGER_MK.find('id="jbLedgerScroll"'))
check('css 하단 도크 — 요약 위 테두리 · 삭제 줄 아래 safe-area · 탭 알약 · 날짜/품목 그룹 머리',
      '#jbLedgerSum{flex:0 0 auto;margin:0;padding:10px 12px;border-top:1.5px solid var(--line);border-radius:0;' in CSS
      and '#jbLedgerActions{flex:0 0 auto;display:flex;gap:8px;background:var(--card);\n    padding:8px 12px calc(8px + env(safe-area-inset-bottom));border-top:1px solid var(--line)}' in CSS
      and '#v212LedgerTabs{flex:0 0 auto;display:flex;gap:6px' in CSS
      and '#v212LedgerTabs button.on{border-color:#16a34a;background:rgba(22,163,74,.14);color:#15803d}' in CSS
      and '.jbledgerday{display:flex' in CSS and '.jbledgeritemgroup{' in CSS and '.jbledgeritemhd{' in CSS)
check('js 탭 전환 v212LedgerSetView · 탭 상태 v212LedgerTabPaint · 품목 묶음 v212LedgerItemGroups',
      'function v212LedgerSetView(v){' in html and 'function v212LedgerTabPaint(){' in html
      and 'function v212LedgerItemGroups(list){' in html and 'function v212LedgerDateText(d){' in html
      and "on('v212LedgerTabDate'" in html.replace("$('v212LedgerTabDate').addEventListener('click'", "on('v212LedgerTabDate'")
      or ("$('v212LedgerTabDate').addEventListener('click', function(){ v212LedgerSetView('date'); });" in html
          and "$('v212LedgerTabItem').addEventListener('click', function(){ v212LedgerSetView('item'); });" in html))
LPAINT = func_src(html, 'jbTripPaint')
check('js jbTripPaint — 날짜별(v193DayGroups · 📅 날짜 머리) · 품목별(v212LedgerItemGroups) · 언어 통화',
      'v193DayGroups(list)' in LPAINT and "dh.className = 'jbledgerday'" in LPAINT
      and 'v212LedgerItemGroups(list)' in LPAINT and "gh.className = 'jbledgeritemhd'" in LPAINT
      and 'v212LangTotal(' in LPAINT and 'v212LedgerDateText(' in LPAINT)
check('js 앱 언어 → 통화 매핑 v212LangCur (ko→KRW en→USD ja→JPY zh→CNY th→THB vi→VND es→EUR)',
      'function v212LangCur(){' in html and "ko:'KRW'" in html and "en:'USD'" in html and "ja:'JPY'" in html
      and "zh:'CNY'" in html and "th:'THB'" in html and "vi:'VND'" in html and "es:'EUR'" in html)
check('js v212LangMoney · v212LangTotal — 기존 jbFxConvert(환율 캐시) 재사용',
      'function v212LangMoney(amount, cur){' in html
      and 'jbFxConvert(a, c, lc)' in func_src(html, 'v212LangMoney')
      and 'jbFxConvert(a, cur, lc)' in func_src(html, 'v212LangTotal'))
check('js v178 뒤로가기 — ledgerModal 닫기(jbTripClose) 연결', "if(typeof jbTripClose === 'function') jbTripClose();" in V178_JS
      and V178_JS.find("id:'ledgerModal'") >= 0)
v160_ok = True
for k in ['v212LdTabDate', 'v212LdTabItem', 'v212LdDateFmt', 'v212LdItemSum', 'v212LdItemCount', 'v212LdOther', 'v212LdLangSum']:
    m = re.search(r'\n    %s:\{([^\n]*)\}' % k, V160_DICT)
    if not m or not all(('%s:' % L) in m.group(1) for L in LANGS):
        v160_ok = False
check('V160_T v212 지출 합산 키 7개 × 7개 국어 완비', v160_ok)
v160_bad = []
for k in ['v212LdTabDate', 'v212LdTabItem', 'v212LdDateFmt', 'v212LdItemSum', 'v212LdItemCount', 'v212LdOther', 'v212LdLangSum']:
    m = re.search(r'\n    %s:\{([^\n]*)\}' % k, V160_DICT)
    if not m:
        continue
    for L in NONKO:
        mm = re.search(r"%s:'([^']*)'" % L, m.group(1))
        if mm and HANGUL.search(mm.group(1)):
            v160_bad.append((k, L))
check('V160_T v212 지출 합산 비한국어 6개 국어 한국어 0건', not v160_bad, str(v160_bad[:3]))

# ---- quickjs: 지출 합산 — 언어별 통화 · 날짜/품목 그룹 · 탭 ----
print('\n[⑦-2 quickjs — 지출 합산 언어별 환율 · 일자별/품목별]')
fx_mock = r"""
var FXF = { KRW:1, THB:34, USD:1350, JPY:9, CNY:190, VND:0.055, EUR:1470 };
var FSYM = { KRW:'₩', USD:'$', JPY:'¥', CNY:'¥', THB:'฿', VND:'₫', EUR:'€' };
window.JB136 = {
  fxConvert:function(amount, from, to){ var f = String(from||'').toUpperCase(), t = String(to||'').toUpperCase();
    if(f === t) return { amount:amount, rate:1 }; var rf = FXF[f], rt = FXF[t];
    if(!(rf > 0) || !(rt > 0)) return null; return { amount:amount * rf / rt, rate:rf / rt }; },
  fxAmtLabel:function(n, c){ return (FSYM[c] || (c + ' ')) + (Math.round(n * 100) / 100); }
};
window.jbFx = { home:function(){ return 'KRW'; }, local:function(){ return 'THB'; }, rates:function(){ return null; }, manual:function(){ return null; } };
"""
LEDGER_PRE = r"""
var store = {};
var localStorage = { getItem:function(k){ return store[k] == null ? null : store[k]; },
  setItem:function(k, v){ store[k] = String(v); }, removeItem:function(k){ delete store[k]; } };
var window = {};
""" + fx_mock + r"""
var __el = {};
function mk(id){
  var e = { id:id, textContent:'', hidden:false, className:'', style:{}, children:[], _l:{}, checked:false, title:'', type:'',
    dataset:{},
    addEventListener:function(t,f){ (this._l=this._l||{})[t]=f; },
    setAttribute:function(k,v){ this['@'+k]=String(v); }, getAttribute:function(k){ return this['@'+k]||null; },
    appendChild:function(c){ this.children.push(c); return c; } };
  var ih = '';
  try{ Object.defineProperty(e, 'innerHTML', { get:function(){ return ih; }, set:function(v){ ih = String(v); e.children = []; } }); }catch(err){}
  __el[id] = e; return e;
}
['jbLedgerSum','jbLedgerList','jbLedgerScroll','jbLedgerHead','jbLedgerTitle','jbLedgerBar','jbLedgerActions',
 'v212LedgerTabs','v212LedgerTabDate','v212LedgerTabItem','ledgerModal','jbLedgerEmpty'].forEach(mk);
var seq = 0;
var document = { getElementById:function(id){ return __el[id] || null; },
  createElement:function(){ return mk('tmp' + (++seq)); } };
function $(id){ return __el[id] || null; }
var uiLang = 'ko';
function v193UiLang(){ return uiLang; }
var v157LedgerSel = {};
function toast(){}
function confirm(){ return true; }
__V160_DICT__
function v160UiLang(){ return uiLang; }
""" + func_src(html, 'v160T') + r"""
""" + ''.join(func_src(html, x) for x in [
    'jbFxApi', 'jbFxCall', 'jbHomeCur', 'jbLocalCur', 'jbFxRates', 'jbFxManual', 'jbFxJ', 'jbFxConvert', 'jbFxMoney',
    'jbTripNum', 'jbTripPad', 'jbTripToday', 'jbTripLoad', 'jbTripSaveList', 'jbTripHomeOf', 'jbTripTotals',
    'jbTripMoney', 'jbTripSumLine', 'jbTripDelete', 'v212LangCur', 'v212LangMoney', 'v212LangTotal',
    'v212LedgerDateText', 'v212LedgerItemGroups', 'v212LedgerMoneyParts', 'v212LedgerRow', 'v212LedgerTabPaint',
    'v212LedgerSetView', 'jbTripPaint', 'v193LedgerNum', 'v193DayGroups']) + r"""
__el.jbLedgerList.appendChild = function(c){ this.children.push(c); return c; };
var JB_TRIP_KEY = 'jb_trip_expenses_v1';
var __list = [
  { id:'a', at:1, date:'2026-12-18', from:'receipt', shop:'보트누들', cur:'THB', amount:280, items:'팟타이, 맥주', home:9520, homeCur:'KRW' },
  { id:'b', at:2, date:'2026-12-18', from:'receipt', shop:'카페', cur:'THB', amount:100, items:'망고 쉐이크', home:3400, homeCur:'KRW' },
  { id:'c', at:3, date:'2026-12-17', from:'menu', shop:'레스토랑', cur:'THB', amount:490, items:'팟타이, 물', home:16660, homeCur:'KRW' }
];
localStorage.setItem('jb_trip_expenses_v1', JSON.stringify(__list));
var r = {};
// ① 언어 → 통화
r.langCur = {};
var LL = ['ko','en','ja','zh','th','vi','es'];
for(var i = 0; i < LL.length; i++){ uiLang = LL[i]; r.langCur[LL[i]] = v212LangCur(); }
// ② 일자별 보기 (영어 → USD $ 환산 함께)
uiLang = 'en'; v212LedgerView = 'date'; jbTripPaint();
var kids = __el.jbLedgerList.children;
r.kinds = kids.map(function(c){ return c.className; });
r.kids_n = kids.length; r.k0 = kids[0] ? kids[0].children.length : -1;
r.day1_n = kids[0].children[0].textContent; r.day1_sum = kids[0].children[1].textContent;
r.day2_n = kids[3].children[0].textContent; r.day2_sum = kids[3].children[1].textContent;
r.sum_en = __el.jbLedgerSum.textContent;
r.row_lang = kids[1].children[2].children.map(function(c){ return c.textContent; });
// ③ 품목별 보기 (한국어 → KRW, 홈 통화와 같음)
uiLang = 'ko'; v212LedgerSetView('item');
var ik = __el.jbLedgerList.children;
r.item_n = ik.length;
r.item_names = ik.map(function(g){ return g.children[0].children[0].textContent; });
r.item_sums = ik.map(function(g){ return g.children[0].children[1].textContent; });
r.item_rows = ik.map(function(g){ return g.children.length - 1; });
r.tab_item = [ __el.v212LedgerTabDate.className, __el.v212LedgerTabItem.className,
               __el.v212LedgerTabDate['@aria-selected'], __el.v212LedgerTabItem['@aria-selected'] ];
// ④ 다시 일자별 — 한국어(₩, 홈 통화와 같아 중복 줄 없음)
v212LedgerSetView('date');
r.back_date = [ __el.v212LedgerTabDate.className, __el.v212LedgerTabItem.className, __el.jbLedgerList.children.length ];
r.day_ko_n = __el.jbLedgerList.children[0].children[0].textContent;
r.day_ko_sum = __el.jbLedgerList.children[0].children[1].textContent;
r.sum_ko_line = (__el.jbLedgerSum.textContent.split('\n').length);
// ⑤ 빈 장부
localStorage.setItem('jb_trip_expenses_v1', '[]');
jbTripPaint();
r.empty = [ __el.jbLedgerSum.textContent, __el.jbLedgerList.children.length, __el.jbLedgerList.children[0].className ];
JSON.stringify(r);
"""
LEDGER_PRE = LEDGER_PRE.replace('__V160_DICT__', V160_DICT)
try:
    esprima.parseScript(LEDGER_PRE)
    _ctxL = quickjs.Context()
    _sp = LEDGER_PRE.find('var r = {};')
    _ctxL.eval(LEDGER_PRE[:_sp])
    try:
        _ctxL.eval(LEDGER_PRE[_sp:])
    except Exception as _exL:
        print('   ledger partial:', _ctxL.eval('JSON.stringify(r)')[:400])
        raise
    lo = json.loads(_ctxL.eval('JSON.stringify(r)'))
    check('run 언어별 통화 — ko→KRW en→USD ja→JPY zh→CNY th→THB vi→VND es→EUR',
          lo['langCur'] == {'ko': 'KRW', 'en': 'USD', 'ja': 'JPY', 'zh': 'CNY', 'th': 'THB', 'vi': 'VND', 'es': 'EUR'},
          str(lo.get('langCur')))
    check('run 일자별 — 📅 날짜 머리 + 일별 소계 (최근 날짜가 위)',
          lo['kinds'][:3] == ['jbledgerday', 'jbledgerrow', 'jbledgerrow'] and lo['kinds'][3] == 'jbledgerday'
          and lo['kinds'][4] == 'jbledgerrow' and '📅 12/18' in lo['day1_n'] and '📅 12/17' in lo['day2_n'],
          str([lo.get('day1_n'), lo.get('kinds')]))
    check('run 영어(en→USD $) — 일별 소계·총 합산·줄 금액에 $ 환산 함께',
          '$' in lo['day1_sum'] and '≈ $' in lo['sum_en'] and any('≈ $' in x for x in lo['row_lang']),
          str([lo.get('day1_sum'), lo.get('sum_en')[:100]]))
    check('run 품목별 — 품목 머리 + 건수 + 품목 합계, 합 큰 품목부터 (팟타이·물·맥주·망고 쉐이크)',
          lo['item_n'] == 4 and all('🏷️ 팟타이' in x for x in lo['item_names'][:1])
          and ['팟타이', '물', '맥주', '망고 쉐이크'] == [re.sub(r'^🏷️ ', '', x).split(' · ')[0] for x in lo['item_names']]
          and lo['item_rows'][0] == 2 and '품목 합계' in lo['item_sums'][0],
          str([lo.get('item_names'), lo.get('item_rows')]))
    check('run 탭 상태 — 품목별 켜짐 (aria-selected)', lo['tab_item'] == ['', 'on', 'false', 'true'], str(lo.get('tab_item')))
    check('run 다시 일자별 — 탭 복귀 · ko 날짜 머리(📅 12월 18일) · 홈 통화와 같으면 중복 환산 줄 없음',
          lo['back_date'] == ['on', '', 5] and '📅 12월 18일' in lo['day_ko_n'] and '₩' in lo['day_ko_sum']
          and lo['sum_ko_line'] == 2, str([lo.get('back_date'), lo.get('day_ko_n'), lo.get('day_ko_sum'), lo.get('sum_ko_line')]))
    check('run 빈 장부 — 총 0건 · 안내 한 줄(jbledgerempty)',
          lo['empty'] == ['총 0건', 1, 'jbledgerempty'], str(lo.get('empty')))
except Exception as e:
    check('quickjs: 지출 합산 언어별 환율·일자별/품목별 실행', False, str(e)[:260])

# ---- 지출 합산 뒤로가기·스와이프 닫기 (BACK_JS 확장 검증) ----
print('\n[⑦-3 quickjs — 지출 합산 뒤로가기·스와이프로 닫기]')
LEDGER_BACK = r"""
var window = globalThis;
var __els = { ledgerModal:{ hidden:false, id:'ledgerModal' } };
var __closed = 0;
function v178El(id){ return __els[id] || null; }
function jbTripClose(){ __closed++; __els.ledgerModal.hidden = true; return true; }
var __body = [];
function v178BodyClass(n, on){ __body.push([n, on]); }
var v178SwStart = null;
""" + V178_JS + r"""
  function v178TopLayer(){
    for(var i = 0; i < V178_LAYERS.length; i++){
      var L = V178_LAYERS[i], el = null;
      try{ el = v178El(L.id); }catch(e){ el = null; }
      if(el && !el.hidden) return L;
    }
    return null;
  }
  function v178CloseLayer(L){
    if(!L) return false;
    try{ if(typeof L.close === 'function') L.close(); }catch(e){}
    try{ var el = v178El(L.id); if(el && !el.hidden) el.hidden = true; }catch(e3){}
    if(L.body) v178BodyClass(L.body, false);
    return true;
  }
  function v178HandleBack(){
    var L = v178TopLayer();
    if(!L) return false;
    return v178CloseLayer(L);
  }
""" + SWIPE_END + r"""
var out = {};
out.top = v178TopLayer().id;
// 뒤로가기 → 지출 합산 닫힘
out.back = v178HandleBack();
out.afterBack = [ __els.ledgerModal.hidden, __closed ];
// 스와이프 → 지출 합산 닫힘
__els.ledgerModal.hidden = false;
v178SwStart = { x:120, y:300, ms:(new Date()).getTime(), id:'ledgerModal' };
out.swipe = v178SwipeEnd({ changedTouches:[{ clientX:60, clientY:302 }] });
out.afterSwipe = [ __els.ledgerModal.hidden, __closed ];
JSON.stringify(out);
"""
try:
    esprima.parseScript(LEDGER_BACK)
    lb = json.loads(quickjs.Context().eval(LEDGER_BACK))
    check('run 지출 합산 — 뒤로가기로 닫힘 (jbTripClose)', lb['top'] == 'ledgerModal' and lb['back'] is True
          and lb['afterBack'] == [True, 1], str(lb.get('afterBack')))
    check('run 지출 합산 — 스와이프로 닫힘 (jbTripClose)', lb['afterSwipe'] == [True, 2], str(lb.get('afterSwipe')))
except Exception as e:
    check('quickjs: 지출 합산 뒤로가기·스와이프 실행', False, str(e)[:240])

# ======================================================================
# ⑧ 🛂 여권 정보 — 사진 저장 '✅ 저장되었어요' 토스트 · 여권번호 📋 복사 버튼/'📋 복사되었어요'
# ======================================================================
print('\n[⑧ 🛂 여권 정보 — 저장 토스트 · 여권번호 복사 버튼]')
VAULT_MK = block('<div id="vaultModal" class="p168modal" hidden>', '<!-- ==== /v169 🔒 오프라인 서류 금고 ==== -->')
VIEW_MK = block('<div id="v171Viewer"', '<!-- ==== /v171', html)
V160_VAULT_KEYS = ['v212SavedToast', 'v212CopiedToast', 'v212CopyFailToast', 'v212CopyEmpty', 'v212CopyBtn']
vault_ok = True
for k in V160_VAULT_KEYS:
    m = re.search(r'\n    %s:\{([^\n]*)\}' % k, V160_DICT)
    if not m or not all(('%s:' % L) in m.group(1) for L in LANGS):
        vault_ok = False
check('V160_T v212 여권 저장/복사 키 5개 × 7개 국어 완비', vault_ok)
vault_bad = []
for k in V160_VAULT_KEYS:
    m = re.search(r'\n    %s:\{([^\n]*)\}' % k, V160_DICT)
    if not m:
        continue
    for L in NONKO:
        mm = re.search(r"%s:'([^']*)'" % L, m.group(1))
        if mm and HANGUL.search(mm.group(1)):
            vault_bad.append((k, L))
check('V160_T v212 여권 키 비한국어 6개 국어 한국어 0건', not vault_bad, str(vault_bad[:3]))
check('V160_T v212SavedToast ko = ✅ 저장되었어요 · v212CopiedToast ko = 📋 복사되었어요',
      "v212SavedToast:{ko:'✅ 저장되었어요'" in V160_DICT and "v212CopiedToast:{ko:'📋 복사되었어요'" in V160_DICT)
PASS_NOROW = block('id="vaultPassNo"', '</div>', VAULT_MK)
check('mk 여권번호 칸 옆에 📋 복사 버튼 (#vaultPassNoCopyBtn)', 'id="vaultPassNo"' in VAULT_MK
      and 'id="vaultPassNoCopyBtn"' in PASS_NOROW and '>📋 복사<' in PASS_NOROW
      and PASS_NOROW.find('id="vaultPassNo"') < PASS_NOROW.find('id="vaultPassNoCopyBtn"'))
check('mk 한 번에 보기 여권 칸에도 📋 복사 버튼 (#v171PassCopyBtn)', 'id="v171Slide0"' in html
      and 'id="v171PassCopyBtn"' in block('id="v171Slide0"', '</div>\n    </div>', html)
      and '>📋 복사<' in html)
check('css 복사 버튼 — 기존 .p168copy 재사용 · 뷰어용 .v171copy 가운데 정렬',
      '.p168copy,.p168ghost{flex:0 0 auto;min-height:44px;border:1.5px solid var(--accent);border-radius:12px' in CSS
      and '.v171copy{display:inline-flex;align-items:center;justify-content:center;margin:8px auto 0' in CSS)
check('js 여권 사진 저장(v169ImgTaken) → 여권이면 ✅ 저장되었어요 토스트',
      "if(typeof v290SavedToast === 'function') v290SavedToast(); else v169Toast(v169T('v212SavedToast', '✅ 저장되었어요'));" in func_src(html, 'v169ImgTaken'))
check('js 여권 정보 저장 버튼 → ✅ 저장되었어요 토스트', "if(typeof v290SavedToast === 'function') v290SavedToast(); else v173bToast(v173bT('v212SavedToast', '✅ 저장되었어요'));" in html)
check('js 신분증 저장(v202IdSave) → ✅ 저장되었어요 토스트',
      "__T('v212SavedToast', '✅ 저장되었어요')" in func_src(html, 'v202IdSave'))
COPY_SRC = brace_src(html, 'function v212CopyPassportNo(){')
check('js v212CopyPassportNo — copyToClipboard 로 복사 · 📋 복사되었어요 / 실패 / 빈 값 안내',
      'function v212CopyPassportNo(){' in html and 'copyToClipboard(no)' in COPY_SRC
      and "v173bT(ok ? 'v212CopiedToast' : 'v212CopyFailToast'" in COPY_SRC and "v173bT('v212CopyEmpty'" in COPY_SRC)
check('js 여권번호 복사 버튼 두 곳 배선 · 화면 언어 라벨(txt)',
      "on('vaultPassNoCopyBtn', function(){ return v212CopyPassportNo(); });" in html
      and "on('v171PassCopyBtn', function(){ return v212CopyPassportNo(); });" in html
      and "txt('vaultPassNoCopyBtn', 'v212CopyBtn');" in html and "txt('v171PassCopyBtn', 'v212CopyBtn');" in html)
check('toast 는 잠깐 떴다 자동으로 사라진다 (1800ms setTimeout)', 'toastEl._t = setTimeout(function(){ toastEl.classList.remove(\'on\'); }, 1800);' in html)

COPY_PRE = r"""
var __els = { vaultPassNo:{ value:'' } };
function v173bEl(id){ return __els[id] || null; }
var __toasts = [];
function v173bToast(m){ __toasts.push(String(m)); }
var __T = { v212CopiedToast:'📋 복사되었어요', v212CopyFailToast:'복사하지 못했어요 · 길게 눌러 복사해 주세요',
  v212CopyEmpty:'먼저 여권번호를 넣어 주세요' };
function v173bT(k, d){ return __T[k] || d; }
var __saved = '', __pass = { no:'' };
function v173bPassGet(){ return __pass; }
function copyToClipboard(v){ __saved = String(v); return __pass.no !== 'NOCOPY'; }
""" + COPY_SRC + r"""
var out = {};
__pass.no = 'M 1234 5678';
out.c1 = v212CopyPassportNo(); out.saved1 = __saved; out.t1 = __toasts[__toasts.length - 1];
__pass.no = ''; __els.vaultPassNo.value = 'AB9876543';
out.c2 = v212CopyPassportNo(); out.saved2 = __saved; out.t2 = __toasts[__toasts.length - 1];
__pass.no = ''; __els.vaultPassNo.value = '';
out.c3 = v212CopyPassportNo(); out.t3 = __toasts[__toasts.length - 1];
__pass.no = 'NOCOPY';
out.c4 = v212CopyPassportNo(); out.t4 = __toasts[__toasts.length - 1];
JSON.stringify(out);
"""
try:
    esprima.parseScript(COPY_PRE)
    co = json.loads(quickjs.Context().eval(COPY_PRE))
    check('run 여권번호 📋 복사 — 공백 정리해 복사 · 📋 복사되었어요 토스트',
          co['c1'] is True and co['saved1'] == 'M 1234 5678' and co['t1'] == '📋 복사되었어요', str(co.get('t1')))
    check('run 저장 전 칸에 적은 번호도 복사 · 토스트', co['c2'] is True and co['saved2'] == 'AB9876543'
          and co['t2'] == '📋 복사되었어요', str(co.get('saved2')))
    check('run 번호가 비어 있으면 복사 안 하고 먼저 넣어 달라는 알림', co['c3'] is False and co['t3'] == '먼저 여권번호를 넣어 주세요',
          str(co.get('t3')))
    check('run 복사 실패 → 복사하지 못했어요 안내', co['c4'] is False and '복사하지 못했어요' in co['t4'], str(co.get('t4')))
except Exception as e:
    check('quickjs: 여권번호 복사 실행', False, str(e)[:240])

# ======================================================================
# ⑨ 🔒 여권 정보 잠금 해제 — 지문 우선 · 아래 투명 ‘비밀번호’ 글자를 누를 때만 PIN 칸
# ======================================================================
print('\n[⑨ 🔒 여권 정보 잠금 해제 — 지문 먼저 · 비밀번호는 눌렀을 때만]')
LOCK_MK = block('<div id="vaultLock" hidden>', '<div id="vaultLockCard">', VAULT_MK)
LOCK_CARD = block('<div id="vaultLockCard">', '</div>\n  </div>\n</div>', VAULT_MK)
PINBOX = block('<div id="vaultLockPinBox" hidden>', '</div>', LOCK_CARD)
check('mk 잠금 화면 — PIN 입력칸·열기 버튼은 #vaultLockPinBox(hidden) 안 (처음엔 숨김)',
      'id="vaultLockPinBox" hidden' in LOCK_CARD and 'id="vaultLockPin"' in PINBOX
      and 'id="vaultLockOk"' in PINBOX and 'id="vaultLockMsg"' in PINBOX)
check('mk 지문 안내(#vaultLockBioNote) · 지문 버튼(#vaultLockBio) 이 PIN 칸보다 먼저',
      'id="vaultLockBioNote"' in LOCK_CARD and 'id="vaultLockBio"' in LOCK_CARD
      and LOCK_CARD.find('id="vaultLockBioNote"') < LOCK_CARD.find('id="vaultLockBio"')
      < LOCK_CARD.find('id="vaultLockPinBox"'))
check('mk 화면 아래 투명 글자 버튼 #vaultLockPinLink = 비밀번호 열기 (PIN 칸 다음 · v216)',
      'id="vaultLockPinLink"' in LOCK_CARD and '>비밀번호 열기<' in LOCK_CARD
      and LOCK_CARD.find('id="vaultLockPinBox"') < LOCK_CARD.find('id="vaultLockPinLink"'))
check('css v216 — 투명 백드롭 위 글씨만(카드 투명 · 아이콘/설명/닫기 숨김) · 비밀번호 열기 글씨 버튼(테두리·배경 없음)',
      '#vaultLockCard{width:100%;max-width:340px;display:flex;flex-direction:column;gap:10px;align-items:center;\n    background:transparent;border:0;border-radius:0;padding:0;box-shadow:none}' in CSS
      and '#vaultLockIcon,#vaultLockTx,#vaultLockBioNote,#vaultLockClose{display:none}' in CSS
      and '#vaultLockPinLink{align-self:center;border:0;background:transparent;box-shadow:none;color:#fff;font-family:inherit;' in CSS
      and '#vaultLockPinBox[hidden]{display:none}' in CSS and '#vaultLockPinLink[hidden]{display:none}' in CSS
      and '#vaultLockBio[hidden]{display:none}' in CSS)
lock_keys = ['v212LockPinLink', 'v212LockBioNote', 'v212LockBioBtn']
lock_ok = True
for k in lock_keys:
    m = re.search(r'\n    %s:\{([^\n]*)\}' % k, V160_DICT)
    if not m or not all(('%s:' % L) in m.group(1) for L in LANGS):
        lock_ok = False
check('V160_T 잠금 화면 키 3개 × 7개 국어 완비', lock_ok)
lock_bad = []
for k in lock_keys:
    m = re.search(r'\n    %s:\{([^\n]*)\}' % k, V160_DICT)
    if not m:
        continue
    for L in NONKO:
        mm = re.search(r"%s:'([^']*)'" % L, m.group(1))
        if mm and HANGUL.search(mm.group(1)):
            lock_bad.append((k, L))
check('V160_T 잠금 화면 키 비한국어 6개 국어 한국어 0건', not lock_bad, str(lock_bad[:3]))
check('V160_T v212LockPinLink ko = 비밀번호 열기 · en = Unlock with Password (v216)',
      "v212LockPinLink:{ko:'비밀번호 열기', en:'Unlock with Password'" in V160_DICT)
check('js v212LockShowPin — PIN 칸 보이고 · 비밀번호 글자 숨기고 · 입력칸 포커스',
      'function v212LockShowPin(){' in html
      and "pb.hidden = false" in func_src(html, 'v212LockShowPin')
      and "lnk.hidden = true" in func_src(html, 'v212LockShowPin')
      and 'pin.focus()' in func_src(html, 'v212LockShowPin'))
GATE = func_src(html, 'v202LockGate')
check('js v202LockGate — 열 때 PIN 칸 숨김 · 비밀번호 열기 글씨 보임 · 잠금이면 지문·얼굴 인증을 바로 호출(v216)',
      "pb.hidden = true" in GATE and "lnk.hidden = false" in GATE and 'canBio' in GATE
      and "bio.hidden = true" in GATE and "bnote.hidden = true" in GATE
      and 'if(canBio){ try{ v202LockBio(); }catch(eAuto){} }' in GATE)
check('js v202LockFail(지문 실패 포함) → PIN 칸을 보여 주고 안내', 'v212LockShowPin()' in func_src(html, 'v202LockFail'))
check('js v202LockBio 웹 폴백 → PIN 칸 보여 주기', 'v212LockShowPin()' in func_src(html, 'v202LockBio'))
check('js #vaultLockPinLink 클릭 → v212LockShowPin · i18n 라벨 txt 배선',
      "on('vaultLockPinLink', 'click', function(){ v212LockShowPin(); });" in html
      and "txt('vaultLockPinLink', 'v212LockPinLink');" in html
      and "txt('vaultLockBioNote', 'v212LockBioNote');" in html and "txt('vaultLockBio', 'v212LockBioBtn');" in html)

LOCK_PRE = r"""
var JB202_PIN_KEY = 'jb202_pass_pin_v1';
var __el = {
  vaultLock:{ hidden:false }, vaultLockPinBox:{ hidden:true }, vaultLockPinLink:{ hidden:false, textContent:'' },
  vaultLockPin:{ value:'', focused:false, focus:function(){ this.focused = true; } },
  vaultLockTx:{ textContent:'' }, vaultLockMsg:{ hidden:true, textContent:'' }, vaultLockBio:{ hidden:false },
  vaultLockBioNote:{ hidden:false, textContent:'' }, vaultLockOk:{}
};
var document = { getElementById:function(id){ return __el[id] || null; } };
var window = {};
function v202LockEnabled(){ return true; }
function v202LockPaintBtn(){ return true; }
function v202LsGet(k){ return 'hash123'; }
function v206T(k, d){ var m = { v202LockTxHas:'여권·신분증을 열려면 잠금을 풀어 주세요', v202LockWrong:'비밀번호가 달라요' }; return m[k] || d; }
var v202Unlocked = false;
var navigator = {};
""" + func_src(html, 'v212LockShowPin') + func_src(html, 'v202LockGate') + func_src(html, 'v202LockFail') + r"""
var r = {};
v202LockGate();
r.gate = [ __el.vaultLock.hidden, __el.vaultLockPinBox.hidden, __el.vaultLockPinLink.hidden, __el.vaultLockBio.hidden, __el.vaultLockBioNote.hidden ];
v212LockShowPin();
r.after_link = [ __el.vaultLockPinBox.hidden, __el.vaultLockPinLink.hidden, __el.vaultLockPin.focused ];
v202LockGate();
r.gate_again = [ __el.vaultLockPinBox.hidden, __el.vaultLockPinLink.hidden ];
v202LockShowPin_check = 1;
v212LockShowPin();
v202LockFail('지문 인증 실패');
r.after_fail = [ __el.vaultLockPinBox.hidden, __el.vaultLockMsg.hidden, __el.vaultLockMsg.textContent ];
JSON.stringify(r);
"""
try:
    esprima.parseScript(LOCK_PRE)
    lk = json.loads(quickjs.Context().eval(LOCK_PRE))
    check('run 잠금 열 때 — 지문 화면만: PIN 칸 숨김 · 비밀번호 글자 보임 (웹: 지문 버튼/안내 숨김)',
          lk['gate'] == [False, True, False, True, True], str(lk.get('gate')))
    check('run 비밀번호 글자 누르면 PIN 칸 보이고 글자 숨김 · 입력칸 포커스',
          lk['after_link'] == [False, True, True], str(lk.get('after_link')))
    check('run 다시 잠그면 PIN 칸 숨김 · 비밀번호 글자 복귀', lk['gate_again'] == [True, False], str(lk.get('gate_again')))
    check('run 지문 실패 안내 때 PIN 칸을 보여 주고 메시지', lk['after_fail'] == [False, False, '지문 인증 실패'],
          str(lk.get('after_fail')))
except Exception as e:
    check('quickjs: 잠금 화면 지문 우선·비밀번호 글자 실행', False, str(e)[:240])

# ======================================================================
# ⑩ 🧳 여행 비서 하단 — 여자아이 애니메이션 삭제 · 메인 번역기와 같은 푸터 형식
# ======================================================================
print('\n[⑩ 🧳 여행 비서 하단 — 소녀 애니메이션 삭제 · 메인 번역기와 같은 푸터]')
AIFOOT = block('<div id="v210AiFooter">', '</div><!-- /#v210AiFooter -->', html)
MAINFOOT = block('<footer class="appfoot" id="appFooter">', '</footer>', html)
check('여행자 소녀 애니메이션 완전 제거 — 마크업·CSS·JS 모두 없음',
      'id="aiTravelWalker"' not in html and '#aiTravelWalker' not in CSS
      and '@keyframes wstep' not in html and 'class="wbg' not in html and 'class="wsvg' not in html
      and 'v164WalkNext' not in html and 'function v164WalkPaint' not in html)
# v214: 메인 번역기 .appfoot 과 똑같은 4줄(브랜드 · 문구 · 광고·Pro 링크 · 버전) 가운데 정렬
check('mk #v210AiFooter — 브랜드(🐝 Travel Voice) + 문구 + 링크 + 버전 표기 4줄 (v214)',
      'id="v210AiFooter"' in AIFOOT
      and 'class="footbrand aitripbrand"' in AIFOOT and 'class="footmark">🐝<' in AIFOOT
      and 'class="foottag">Travel Voice<' in AIFOOT and 'id="aiTripVer">June bee Version 1.0.111<' in AIFOOT
      and 'class="footline"' in AIFOOT and 'class="footlinks"' in AIFOOT
      and AIFOOT.find('footbrand') < AIFOOT.find('footline') < AIFOOT.find('footlinks') < AIFOOT.find('aiTripVer'))
check('메인 번역기 푸터와 똑같은 형식 — footbrand(footmark+foottag) · footver · Version 1.0.111',
      'class="footbrand"' in MAINFOOT and 'class="foottag">Travel Voice<' in MAINFOOT
      and 'class="footver">June bee Version 1.0.111<' in MAINFOOT
      and 'footbrand' in AIFOOT and 'foottag' in AIFOOT and 'footver' in AIFOOT
      and AIFOOT.find('footbrand') < AIFOOT.find('id="aiTripVer"'))
check('css 여행 비서 푸터 — 메인 footver 와 같은 작은 글씨(9.5px·letter-spacing .6px) · 가운데 정렬',
      '.aitripver{font-size:9.5px;font-weight:700;letter-spacing:.6px;color:var(--sub);opacity:.72;text-align:center;' in CSS
      and '#v210AiFooter .aitripbrand{justify-content:center' in CSS
      and '#v210AiFooter #aiTripVer{margin:0}' in CSS)
check('js v164Walk 제거 · i18n 버전 라벨(aiTripVer → appVersion) 유지',
      'v164Walk' not in html and "txt('aiTripVer', 'appVersion');" in html)

# ======================================================================
print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('v212 모든 검사 통과 ✅')
