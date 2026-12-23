# -*- coding: utf-8 -*-
"""v245 검사 — 🪭 퀵 메뉴 ↔ 격자 꺼내기/다시 넣기 · 빈 화면 눌러 열린 메뉴 닫기 · 🆘 오른쪽 아래 고정 + 🎧 이어폰 마이크 후속(S1 · 재열기)

  ① 버전: versionCode 248 / versionName 1.0.137 · 1.0.137 9군데 · v245 공지 7개 국어 맨 위 (+ 비한국어 한글 0) · esprima · assets 일치
  ② 🪭 퀵 메뉴 ↔ 격자 꺼내기 (index.html v245 블록)
     · 부채꼴 항목을 꾹 누르면(350ms) #v245Sheet 「📌 격자로 꺼내기」 → #v245FanOutWrap 격자 칸(.v245outcell.v214cell)으로
       · 원래 부채꼴 목록(v245FanItems)에서 빠진다 · localStorage jb245_fan_out_v1 · v244 드래그 엔진 addCell/removeCell/reload
     · 꺼낸 격자 아이콘을 꾹 누르면(v244 엔진 __v215FanOpen → v245OpenReturnSheet) 「↩ 퀵 메뉴로 다시 넣기」 → 원래 부채꼴로
     · 격자 아이콘 짧은 탭 → v215Run(항목) · 꾹 누른 뒤 끌면 시트가 닫히고 v244 드래그 순서 바꾸기 (v215FanClose → v245SheetHide)
     · 저장값 검증 norm (모르는 팬·항목 버림 · 팬 교정 · 같은 항목 중복은 하나만) · 부채꼴이 비면 v245FanEmpty 안내
  ③ 🖱️ 여행 비서(#aiModal)에서 열린 폴더 패널(레스토랑·여행 준비·공항) 밖 빈 화면을 누르면 닫힌다 (v205RestSet/v205PrepSet/v210AirSet false)
     · 패널 안 버튼 · 폴더 토글은 건드리지 않는다
  ④ 🆘 SOS — #aiModal #aiTripRow3.v210fork > #aiSosBtn{position:fixed !important; right:16px !important; bottom:16px !important}
     · 78px (≤380px 70px) · #aiModal 안이라 비서를 닫으면 같이 사라진다 · #aiModal .procard 아래 여백 확대
  ⑤ 🎧 이어폰 마이크 후속 (v245)
     · 📵 이어폰 마이크만 사용 ON + 이어폰 모드 + 이어폰 마이크로 듣기: SCO 라우팅 실패(btInput=false)면 폰 마이크로 듣지 않는다
       (DeepgramSpeech runSession guard → onMicStatus("S1") · onError("sco-route","s1") · onEnd · MainActivity onError sco-route 는 구글 인식기 폴백 없이 srError+srFinish)
       · acquireBluetoothMic: startBluetoothSco kick(kickBluetoothSco) · setCommunicationDevice 재시도 1회 · S1 이면 emit micStatus S1 · scoBlockedNow 도 earphoneBtOnly 면 무시
     · SCO 는 열렸는데 프레임 0 → 1.8초(SCO_REOPEN_MS) 뒤 AudioRecord 한 번 닫았다 다시 연다(scoReopenRecord · openRecord(true) · preferBluetoothInput)
     · JS: micStatus 이벤트 → v245MicStatus 'S1' · v242MicLevelText → v245EarScoFail · 토스트 10초에 한 번 · micLevelDb/micSource 오면 지움
       · v244WithMicSrc: 📱 폰 마이크인데 📵 이어폰만 ON 이면 v245PhoneWhileBtOnly 라벨 · i18n 7개 국어 · quickjs 실동작

  python3 tests/v245_fan_out_grid_empty_close_sos.py [index.html 경로]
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
DG_KT = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                          'translatorvoice', 'DeepgramSpeech.kt'), encoding='utf-8').read()
MAIN_KT = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                            'translatorvoice', 'MainActivity.kt'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
NONKO = ['en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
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
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def kt_fun(src, name):
    i = src.find('fun ' + name + '(')
    if i < 0:
        return ''
    j = src.find('{', i)
    d, k = 0, j
    while k < len(src):
        if src[k] == '{':
            d += 1
        elif src[k] == '}':
            d -= 1
            if d == 0:
                return src[i:k + 1]
        k += 1
    return src[i:]


def func_src(src, name):
    i = src.find('function %s(' % name)
    if i < 0:
        return ''
    j = src.find('{', i)
    d = 0
    k = j
    while k < len(src):
        if src[k] == '{':
            d += 1
        elif src[k] == '}':
            d -= 1
            if d == 0:
                return src[i:k + 1]
        k += 1
    return src[i:]


print('v245 퀵 메뉴↔격자 · 빈 화면 닫기 · SOS 고정 · 이어폰 마이크 후속 검사 —', path)

# ======================================================================
print('\n[① 버전 · 공지 · esprima · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 337', vc is not None and int(vc.group(1)) == 337, vc.group(1) if vc else '')
check('gradle versionName 1.0.137', vn is not None and vn.group(1) == '1.0.137', vn.group(1) if vn else '')
check('푸터 1.0.137', '<div class="footver">June bee Version 1.0.137</div>' in html)
check('여행비서 버전 표기 1.0.137', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.137<', html) is not None)
check('appVersion 7개 국어 = 1.0.137 · 1.0.137 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.137'[^}]*es:'June bee Version 1\.0\.137'\}", html) is not None
      and html.count('1.0.137') == 9, str(html.count('1.0.137')))
cards = re.findall(r'✨ June bee v245 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v245 공지 카드 7개 국어 · 비한국어 6장 한글 0건',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v245 공지가 각 언어 맨 위 (v244 카드보다 앞)',
      html.count('✨ June bee v245 ') == 7
      and html.find('✨ June bee v245 ') < html.find('✨ June bee v244 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v337 " % lg) in html for lg in LANGS))
ko_card = cards[0] if cards else ''
check('v245 공지 한국어 — 퀵 메뉴↔격자 꺼내기·다시 넣기 · 빈 화면 눌러 닫기 · SOS 오른쪽 아래 고정 · S1 · 1.8초',
      all(k in ko_card for k in ['퀵 메뉴', '격자로 꺼내기', '퀵 메뉴로 다시 넣기', '빈 화면', '오른쪽 아래', '고정', '라우팅 실패(S1)', '1.8초']),
      ko_card[:80])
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
print('\n[② 🪭 퀵 메뉴 ↔ 격자 꺼내기 — HTML · CSS · JS]')
# ======================================================================
grid = cut('<div id="v214IconGrid">', '</div><!-- /#v214IconGrid -->', html)
check('HTML — #v214IconGrid 안에 #v245FanOutWrap (꺼낸 아이콘 들어오는 자리) · 닫는 주석 앞',
      'id="v245FanOutWrap"' in grid and grid.find('id="v245FanOutWrap"') < grid.find('#aiTripRow3') if '#aiTripRow3' in grid else 'id="v245FanOutWrap"' in grid)
check('HTML — #v245FanOutWrap 은 비어 있다 (아이콘은 JS 가 그린다)', '<div id="v245FanOutWrap"></div>' in html)
sheet = cut('<div id="v245Sheet"', '<!-- ==== v215 📄', html) if '<div id="v245Sheet"' in html else ''
if not sheet:
    i = html.find('<div id="v245Sheet"')
    sheet = html[i:i + 1200]
check('HTML — #v245Sheet (마스크 · 아이콘 · 이름 · 실행 버튼 · 취소 버튼) · 처음엔 hidden',
      all(('id="%s"' % i) in sheet for i in ['v245Sheet', 'v245SheetMask', 'v245SheetCard', 'v245SheetIco', 'v245SheetName', 'v245SheetAct', 'v245SheetCancel'])
      and 'hidden' in sheet[:200] and 'role="dialog"' in sheet and 'aria-modal="true"' in sheet)
check('HTML — #aiSosBtn 은 예전처럼 격자 닫는 주석 뒤 (markup 그대로)',
      html.find('id="aiSosBtn"') > html.find('</div><!-- /#v214IconGrid -->'))
check('HTML — 🆘 ⚠️ 꾹~ 주의 배지(#v223SosHoldBadge) 그대로', 'id="v223SosHoldBadge"' in html and '⚠️ 꾹~ 주의' in html)

css245 = cut('/* ==== v245 🪭 퀵 메뉴 ↔ 격자 꺼내기', '/* ==== /v245 ==== */', html)
check('CSS v245 블록 존재', len(css245) > 1500, str(len(css245)))
check('CSS — #v245FanOutWrap display:contents · .v245outcell/.v245outbtn/.v245outico/.v245outlab 원형 타일 모양',
      '#v245FanOutWrap{display:contents}' in css245 and '#v245FanOutWrap .v245outcell{' in css245
      and '#v245FanOutWrap .v245outbtn{' in css245 and '.v245outico{' in css245 and '.v245outlab{' in css245)
check('CSS — 꺼낸 아이콘 원 78px/36px · 좁은 화면(≤380px) 70px/34px · 다크 테마',
      '.v245outico{display:flex;align-items:center;justify-content:center;width:78px;height:78px;border:2.5px solid var(--accent);border-radius:999px;font-size:36px' in css245
      and '.v245outico{width:70px;height:70px;font-size:34px}' in css245 and 'html[data-theme="dark"] .v245outico{' in css245)
check('CSS — #v245Sheet fixed inset 0 · z-index 1500 (부채꼴 1490 보다 위) · [hidden] display:none',
      '#v245Sheet{position:fixed;inset:0;z-index:1500' in css245 and '#v245Sheet[hidden]{display:none}' in css245)
check('CSS — 🆘 오른쪽 아래 고정: #aiModal #aiTripRow3.v210fork > #aiSosBtn{position:fixed !important;right:16px !important;bottom:16px !important;left:auto !important;top:auto !important',
      '#aiModal #aiTripRow3.v210fork > #aiSosBtn{position:fixed !important;right:16px !important;bottom:16px !important;left:auto !important;top:auto !important;' in css245)
check('CSS — 🆘 78px · 좁은 화면(≤380px) 70px · border-radius 999px · margin 0 · z-index 6',
      'width:78px !important;min-width:78px !important;height:78px !important;min-height:78px !important;margin:0 !important;border-radius:999px !important' in css245
      and '#aiModal #aiTripRow3.v210fork > #aiSosBtn{width:70px !important;min-width:70px !important;height:70px !important;min-height:70px !important}' in css245
      and 'z-index:6 !important' in css245)
check('CSS — 여행 비서 스크롤 아래 여백 확대 (🆘 가 푸터·맨 아래 내용을 가리지 않게)',
      '#aiModal .procard{padding-bottom:max(124px, env(safe-area-inset-bottom) + 108px)}' in css245)
check('기존 v244 CSS 그대로 (격자 안 #aiTripRow3 · 🌤️ --v244o · 🆘 order 999)',
      '#v214IconGrid > #aiTripRow3.v210fork{display:contents !important}' in html
      and '#v214IconGrid #aiTripRow3.v210fork > #aiSosBtn{order:999 !important;grid-column:4 !important;justify-self:end;margin-left:0 !important}' in html)

# v244 드래그 엔진에 동적 칸 API
_m = '/* ==== v244 🎛️ 여행 비서 아이콘 꾹 눌러(350ms) 드래그 순서 바꾸기'
_s = html.find(_m)
_i = html.find('(function(){', _s)
_depth, _k = 0, _i + len('(function(){') - 1
while _k < len(html):
    if html[_k] == '{':
        _depth += 1
    elif html[_k] == '}':
        _depth -= 1
        if _depth == 0:
            break
    _k += 1
V244_JS = html[_i:_k + 1] + ')();' if _s >= 0 and _i >= 0 else ''
check('v244 드래그 엔진 — addCell(id, el) · removeCell(id) · reload() · save() · has() 추가',
      'addCell:function(id, el){' in V244_JS and 'removeCell:function(id){' in V244_JS
      and 'reload:function(){ load(); }' in V244_JS and 'save:function(){ save(); }' in V244_JS and 'has:function(id){' in V244_JS)
check('v244 addCell — IDS·DEFAULT·byId·cells 에 넣고 .v214cell (기본 순서는 기준 8칸 뒤) · removeCell — 목록에서 빼고 다시 칠하고 저장',
      'IDS.push(id); DEFAULT.push(id); byId[id] = el; cells.push(el);' in V244_JS
      and "el.classList.add('v214cell')" in V244_JS
      and 'var k = order.indexOf(id); if(k >= 0) order.splice(k, 1);' in V244_JS
      and 'paint(order.slice());\n          save();' in V244_JS)
check('v244 예전 기대값 그대로 (reset · order · key · norm)',
      'reset:function(){ paint(DEFAULT.slice()); save(); }' in V244_JS and 'order:function(){ return order.slice(); }' in V244_JS
      and 'key:KEY' in V244_JS and 'function norm(a){' in V244_JS)

# v215 부채꼴 엔진 연동
fb = func_src(html, 'v215FanBuild')
fo = func_src(html, 'v215FanOpen')
fc = func_src(html, 'v215FanClose')
check('v215FanBuild — v245FanItems 로 거른 항목(eff)으로 부채꼴을 만든다',
      "if(typeof v245FanItems === 'function') items = v245FanItems(def);" in fb
      and 'var eff = { id:def.id, key:def.key, icon:def.icon, color:def.color, items:items };' in fb
      and 'var layout = v215FanLayout(eff, c.x, c.y, vw, vh);' in fb and 'var p = layout[i], it = items[i];' in fb
      and 'v215Fan = { def:eff, el:el,' in fb)
check('v215FanOpen — 꺼낸 격자 아이콘이면 v245OpenReturnSheet → true · 남은 항목 0이면 v245FanEmpty 안내만 하고 true (빈 부채꼴 안 엶)',
      "if(typeof v245OpenReturnSheet === 'function' && v245OpenReturnSheet(el, id)) return true;" in fo
      and "if(typeof v245FanItems === 'function') nLeft = v245FanItems(def).length;" in fo
      and "if(nLeft <= 0){ try{ v215Toast(v215T('v245FanEmpty')); }catch(eT245){} return true; }" in fo)
check('v215FanClose — v245SheetHide 도 함께 (꾹 누른 뒤 끌면 시트가 닫히고 드래그)',
      "try{ if(typeof v245SheetHide === 'function') v245SheetHide(); }catch(eS245){}" in fc
      and fc.find('v245SheetHide') < fc.find('var root = v215El(\'v215Fan\')'))
check('v215Wire 클릭 — 꾹 누름 직후의 click 은 v245FanClickSuppressed 로 v215Run 하지 않는다',
      "if(typeof v245FanClickSuppressed === 'function' && v245FanClickSuppressed()) return;" in html)
check('v215ApplyLang — v245ApplyLang 호출 (꺼낸 아이콘·시트 라벨 7개 국어 다시 칠하기)',
      "try{ if(typeof v245ApplyLang === 'function') v245ApplyLang(); }catch(e245L){}" in html)

# v245 JS 블록
_s2 = html.find('  /* ==== v245 🪭 퀵 메뉴 ↔ 격자 꺼내기', html.find('</style>'))
_e2 = html.find('/* ==== /v245 ==== */', _s2)
V245_JS = html[_s2:_e2] if _s2 >= 0 and _e2 > _s2 else ''
check('v245 JS 블록 추출', len(V245_JS) > 6000 and 'window.jb245 = {' in V245_JS, str(len(V245_JS)))
check('저장 키 jb245_fan_out_v1 · v245OutNorm (아는 항목만 · 팬 교정 · 중복 1개) · v245FanItems (꺼낸 항목 제외)',
      "var V245_OUT_KEY = 'jb245_fan_out_v1';" in V245_JS and 'function v245OutNorm(a){' in V245_JS
      and 'function v245FanItems(def){' in V245_JS and 'if(v245IsOut(def.items[i].id)) continue; if(v245YtHidden(def.items[i].id)) continue; out.push(def.items[i]);' in V245_JS)
check('꺼내기/넣기 — v245Extract · v245PutBack · v245SyncGrid (addCell · reload · removeCell · cell id v245out_)',
      'function v245Extract(itemId){' in V245_JS and 'function v245PutBack(itemId){' in V245_JS
      and "function v245CellId(itemId){ return 'v245out_' + String(itemId || ''); }" in V245_JS
      and "if(eng && typeof eng.addCell === 'function') eng.addCell(cid, cell);" in V245_JS
      and "if(eng && typeof eng.reload === 'function') eng.reload();" in V245_JS
      and "if(eng && typeof eng.removeCell === 'function') eng.removeCell(cid);" in V245_JS)
check('꺼낸 격자 아이콘 마크업 — cell(.v245outcell v214cell) + button.v245outbtn(data-v245-run) + .v245outico/.v245outlab',
      "cell.className = 'v245outcell v214cell';" in V245_JS and 'data-v245-run="' in V245_JS
      and "'<span class=\"v245outico\" aria-hidden=\"true\">'" in V245_JS and "'<span class=\"v245outlab\">'" in V245_JS)
check('부채꼴 항목 꾹 누르기 — pointerdown 350ms → v215FanClose · v245SheetShow(\'out\') · 800ms click 억제 · >14px 이동이면 취소',
      "items.addEventListener('pointerdown', function(ev){" in V245_JS
      and 'v245FanSuppressUntil = (new Date()).getTime() + 800;' in V245_JS
      and "v245SheetShow('out', id);" in V245_JS and '}, 350);' in V245_JS and 'dx * dx + dy * dy > 14 * 14' in V245_JS)
check('꺼낸 아이콘 짧은 탭 → v215Run(item) · v245OpenReturnSheet → v245SheetShow(\'back\') · v245SheetTap → extract/putBack',
      "try{ if(typeof v215Run === 'function') v215Run(itemId); }catch(e1){}" in V245_JS
      and "if(!info) return false;\n    return v245SheetShow('back', info.id);" in V245_JS
      and "if(st.kind === 'back') return v245PutBack(st.itemId);\n    return v245Extract(st.itemId);" in V245_JS)
check('빈 화면 클릭 — v245OnAiModalClick 이 열린 패널 밖일 때만 v205RestSet/v205PrepSet/v210AirSet(false) · 패널·토글은 제외 · #aiModal 에 click 연결',
      'function v245OnAiModalClick(ev){' in V245_JS and "if(!v245AnyFolderOpen()) return false;" in V245_JS
      and "'v205RestPanel','v205PrepPanel','v210AirPanel','v205RestFolder','v205PrepFolder','v210AirFolder','v205RestToggle','v205PrepToggle','v210AirToggle'" in V245_JS
      and "if(typeof v205RestSet === 'function') v205RestSet(false);" in V245_JS
      and "if(typeof v205PrepSet === 'function') v205PrepSet(false);" in V245_JS
      and "if(typeof v210AirSet === 'function') v210AirSet(false);" in V245_JS
      and "if(modal && modal.addEventListener) modal.addEventListener('click', v245OnAiModalClick);" in V245_JS)
check('v245ApplyLang — 꺼낸 아이콘 라벨·title/aria-label 다시 (v215ApplyLang 에서 호출) · 시트 글자 다시',
      'function v245ApplyLang(){' in V245_JS and 'function v245SheetPaintText(){' in V245_JS
      and 'if(v245SheetState) v245SheetPaintText();' in V245_JS)

# ======================================================================
print('\n[③ i18n — v245 키 8개 7개 국어 (비한국어 한글 0)]')
# ======================================================================
I18N = html[html.find('  var V215_I18N = {'):]
I18N = I18N[:I18N.find('\n  };')]
for key in ['v245OutToGrid', 'v245BackToFan', 'v245Cancel', 'v245OutDone', 'v245BackDone', 'v245FanEmpty', 'v245EarScoFail', 'v245PhoneWhileBtOnly']:
    m = re.search(r'\n    ' + key + r':\{([^\n]*)\},?[ \t]*(?=\n)', I18N)
    bad = []
    if not m:
        bad.append('missing')
    else:
        for lg in LANGS:
            mm = re.search(r"(?:^|[,{ ])%s:'((?:[^'\\]|\\.)*)'" % lg, m.group(1))
            if not mm or not mm.group(1).strip():
                bad.append(lg)
            elif lg != 'ko' and HANGUL.search(mm.group(1)):
                bad.append(lg + ':hangul')
    check('%s i18n 7개 국어 (비한국어 한글 0)' % key, not bad, str(bad))
keys_txt = cut('    v245OutToGrid:{', '\n', I18N) + cut('    v245BackToFan:{', '\n', I18N) + cut('    v245EarScoFail:{', '\n', I18N)
check('문구 — 📌 격자로 꺼내기 · ↩ 퀵 메뉴로 다시 넣기 · 라우팅 실패(S1) (한국어)',
      "ko:'📌 격자로 꺼내기'" in keys_txt and "ko:'↩ 퀵 메뉴로 다시 넣기'" in keys_txt and '라우팅 실패(S1)' in keys_txt)

# ======================================================================
print('\n[④ quickjs — v245 꺼내기/다시 넣기 · 검증 · 빈 화면 닫기]')
# ======================================================================
fi = html.find('  var V215_FANS = [')
fj = html.find('  /* ---- v215 데이터 ②', fi)
FANS_JS = html[fi:fj] if fi >= 0 else ''
check('V215_FANS · V215_WX_FAN 데이터 추출', 'var V215_FANS = [' in FANS_JS and 'var V215_WX_FAN = {' in FANS_JS, str(len(FANS_JS)))

MOCK = r'''
var __mkCls = function(){ var set={}; return { add:function(c){ set[c]=1; }, remove:function(c){ delete set[c]; }, contains:function(c){ return !!set[c]; } }; };
function __mkEl(id, tag){
  var e = { id:id||'', tagName:tag||'DIV', style:{ setProperty:function(k,v){ this[k]=v; } }, _l:{}, classList:__mkCls(), hidden:false, textContent:'', _html:'',
    _attrs:{}, parentNode:null, children:[], _isWrap:false,
    addEventListener:function(t,f){ (this._l[t]=this._l[t]||[]).push(f); },
    setAttribute:function(k,v){ this._attrs[k]=String(v); },
    getAttribute:function(k){ return this._attrs[k]!=null ? this._attrs[k] : null; },
    appendChild:function(n){
      this.children.push(n); n.parentNode=this;
      if(this._isWrap && n.id){ __els[n.id]=n; }
      if(this.id==='v214IconGrid' || this.id==='aiTripRow3'){ }
      return n;
    },
    removeChild:function(n){ var i=this.children.indexOf(n); if(i>=0) this.children.splice(i,1); n.parentNode=null; try{ delete __els[n.id]; }catch(e0){} return n; },
    getBoundingClientRect:function(){ return {left:0,top:0,width:78,height:78,right:78,bottom:78}; }
  };
  var h='';
  Object.defineProperty(e, 'innerHTML', { get:function(){ return h; }, set:function(v){ h=String(v); if(v==='') { e.children=[]; } } });
  return e;
}
var __els = {};
function __mk(id){ var e=__mkEl(id); __els[id]=e; return e; }
['v215FanItems','v245Sheet','v245SheetMask','v245SheetAct','v245SheetCancel','v245SheetIco','v245SheetName','v245FanOutWrap','aiModal',
 'v205RestPanel','v205RestFolder','v205PrepPanel','v205PrepFolder','v210AirPanel','v210AirFolder','v205RestToggle','v205PrepToggle','v210AirToggle'].forEach(__mk);
__els['v245FanOutWrap']._isWrap = true;
__els['v245Sheet'].hidden = true;
var __store = __SAVED__;
var localStorage = { getItem:function(k){ return __store[k]==null?null:__store[k]; }, setItem:function(k,v){ __store[k]=String(v); }, removeItem:function(k){ delete __store[k]; } };
var __timers=[], __seq=0;
function setTimeout(fn,ms){ var id=++__seq; __timers.push({id:id,fn:fn,ms:ms,dead:false}); return id; }
function clearTimeout(id){ for(var i=0;i<__timers.length;i++) if(__timers[i].id===id) __timers[i].dead=true; }
function setInterval(fn,ms){ return ++__seq; }
function clearInterval(id){}
function __runTimers(minMs,maxMs){ var list=__timers.slice(); for(var i=0;i<list.length;i++){ var t=list[i]; if(t.dead) continue; if(t.ms>=minMs&&t.ms<=maxMs){ t.dead=true; t.fn(); } } }
var __NOW = 1000000;
var Date = function(){ this.getTime = function(){ return __NOW; }; };
Date.now = function(){ return __NOW; };
var document = { getElementById:function(id){ return __els[id] || null; },
  createElement:function(tag){ return __mkEl('', tag); } };
var __winL = {};
var navigator = { vibrate:function(){} };
var window = { addEventListener:function(t,f){ (__winL[t]=__winL[t]||[]).push(f); },
  jb214IconSort:{ cells:{}, added:[], removed:[], reloads:0, saves:0,
    addCell:function(id, el){ this.cells[id]=1; this.added.push(id); el.classList.add('v214cell'); return true; },
    removeCell:function(id){ delete this.cells[id]; this.removed.push(id); return true; },
    reload:function(){ this.reloads++; }, save:function(){ this.saves++; } } };
var __T = { v245OutToGrid:'📌 격자로 꺼내기', v245BackToFan:'↩ 퀵 메뉴로 다시 넣기', v245Cancel:'취소',
  v245OutDone:'📌 {name} — 격자로 꺼냈어요', v245BackDone:'↩ {name} — 퀵 메뉴로 다시 넣었어요', v245FanEmpty:'이 퀵 메뉴는 비었어요',
  q_delivery:'현지 배달 앱', q_restNearby:'주변 맛집', q_michelin:'미슐랭', q_reviews:'유저 후기', q_ledger:'지출 합산', q_wxUv:'자외선·미세먼지' };
function v215T(k, vars){ var s = (__T[k] && __T[k] !== undefined) ? __T[k] : k; if(vars){ for(var p in vars){ s = s.split('{'+p+'}').join(String(vars[p])); } } return s; }
function v215Esc(s){ return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
var __toasts = [];
function v215Toast(m){ __toasts.push(String(m)); }
var __fanClosed = 0;
function v215FanClose(){ __fanClosed++; return true; }
var __ran = [];
function v215Run(id){ __ran.push(String(id)); return true; }
var __setCalls = { rest:0, prep:0, air:0 };
function v205RestSet(o){ __setCalls.rest++; if(!o){ __els['v205RestPanel'].classList.remove('open'); __els['v205RestFolder'].classList.remove('open'); } return !!o; }
function v205PrepSet(o){ __setCalls.prep++; if(!o){ __els['v205PrepPanel'].classList.remove('open'); __els['v205PrepFolder'].classList.remove('open'); } return !!o; }
function v210AirSet(o){ __setCalls.air++; if(!o){ __els['v210AirPanel'].classList.remove('open'); __els['v210AirFolder'].classList.remove('open'); } return !!o; }
__FANS__
__J__
var __out = {};
__out.initOut = window.jb245.out();
__out.fanAll = window.jb245.fanItems('v205RestFolder');
/* --- 꺼내기 --- */
__out.extractOk = window.jb245.extract('delivery');
__out.outAfter = window.jb245.out();
__out.store = JSON.parse(__store['jb245_fan_out_v1'] || 'null');
__out.fanAfter = window.jb245.fanItems('v205RestFolder');
__out.cells = __els['v245FanOutWrap'].children.map(function(c){ return c.id; });
__out.cellClass = __els['v245FanOutWrap'].children[0] ? __els['v245FanOutWrap'].children[0].className : '';
__out.cellHtml = __els['v245FanOutWrap'].children[0] ? __els['v245FanOutWrap'].children[0].innerHTML : '';
__out.added = window.jb214IconSort.added.slice();
__out.reloads = window.jb214IconSort.reloads;
__out.flag214 = window.jb214IconSort.cells['v245out_delivery'] === 1;
__out.dup = window.jb245.extract('delivery');
__out.storeAfterDup = JSON.parse(__store['jb245_fan_out_v1'] || '[]').length;
/* --- 부채꼴 항목 꾹 누르기 → 시트 --- */
function __itemNode(item){ return { getAttribute:function(k){ return k==='data-v215-item' ? item : null; }, parentNode:null }; }
__els['v215FanItems']._l['pointerdown'][0]({ target:__itemNode('restNearby'), pointerId:1, button:0, clientX:10, clientY:10 });
__out.holdBefore350 = window.jb245.sheetState();
__runTimers(350,350);
__out.holdState = window.jb245.sheetState();
__out.sheetHiddenAfterHold = __els['v245Sheet'].hidden;
__out.holdAct = __els['v245SheetAct'].textContent;
__out.holdName = __els['v245SheetName'].textContent;
__out.fanClosedOnHold = __fanClosed;
__out.suppressedNow = window.jb245.fanClickSuppressed();
__els['v245SheetAct']._l['click'][0]({ preventDefault:function(){} });
__out.outAfterHoldAct = window.jb245.out();
__out.fanAfterHoldAct = window.jb245.fanItems('v205RestFolder');
__out.sheetHiddenAfterAct = __els['v245Sheet'].hidden;
/* --- 800ms 지나면 click 억제 해제 → 꺼낸 아이콘 탭 → v215Run --- */
__NOW += 900;
__out.suppressedLater = window.jb245.fanClickSuppressed();
function __runNode(item){ return { getAttribute:function(k){ return k==='data-v245-run' ? item : null; }, parentNode:null }; }
__els['v245FanOutWrap']._l['click'][0]({ target:__runNode('delivery') });
__out.ran = __ran.slice();
/* --- 다시 넣기 시트 (꺼낸 격자 아이콘 꾹 → v244 엔진이 __v215FanOpen 대신 이 함수) --- */
__out.retFalse = window.jb245.openReturnSheet(null, 'not_a_cell');
__out.retTrue = window.jb245.openReturnSheet(null, 'v245out_delivery');
__out.retState = window.jb245.sheetState();
__out.retAct = __els['v245SheetAct'].textContent;
__els['v245SheetAct']._l['click'][0]({ preventDefault:function(){} });
__out.outAfterBack = window.jb245.out();
__out.removed = window.jb214IconSort.removed.slice();
__out.fanBack = window.jb245.fanItems('v205RestFolder');
__out.cellsAfterBack = __els['v245FanOutWrap'].children.map(function(c){ return c.id; });
/* --- 취소 버튼 · 마스크 --- */
window.jb245.sheetShow('out', 'michelin');
__out.sheetShown = __els['v245Sheet'].hidden === false;
__els['v245SheetCancel']._l['click'][0]({ preventDefault:function(){} });
__out.cancelHides = __els['v245Sheet'].hidden === true && window.jb245.sheetState() === null;
window.jb245.sheetShow('out', 'michelin');
__els['v245SheetMask']._l['click'][0]({ preventDefault:function(){} });
__out.maskHides = __els['v245Sheet'].hidden === true;
/* --- 부채꼴이 비면 fanItems 0 --- */
window.jb245.extract('delivery'); window.jb245.extract('michelin'); window.jb245.extract('reviews'); window.jb245.extract('ledger');
__out.fanEmpty = window.jb245.fanItems('v205RestFolder');
__out.outCount = window.jb245.out().length;
/* --- 🌤️ 날씨 부채꼴 항목도 꺼낼 수 있다 --- */
__out.extractWx = window.jb245.extract('wxUv');
__out.wxFan = window.jb245.fanItems('v210HubBtn');
/* --- 빈 화면 클릭으로 열린 폴더 닫기 --- */
__els['v205RestPanel'].classList.add('open'); __els['v205RestFolder'].classList.add('open');
__out.anyOpen0 = window.jb245.anyFolderOpen();
var box = __mkEl('aiMainBox'); var modalEl = __mkEl('aiModal'); box.parentNode = modalEl;
var c0 = __setCalls.rest;
__out.emptyClickRes = window.jb245.onAiModalClick({ target: box });
__out.afterEmptyClick = { any: window.jb245.anyFolderOpen(), rest: __setCalls.rest - c0, prep: __setCalls.prep, air: __setCalls.air };
/* 패널 안 버튼 — 닫지 않는다 */
__els['v205RestPanel'].classList.add('open'); __els['v205RestFolder'].classList.add('open');
var innerBtn = __mkEl('aiMenuOrderBtn'); innerBtn.parentNode = __els['v205RestPanel'];
var c1 = __setCalls.rest;
__out.insideRes = window.jb245.onAiModalClick({ target: innerBtn });
__out.insideKeeps = window.jb245.anyFolderOpen() && (__setCalls.rest - c1) === 0;
/* 폴더 토글 — 손대지 않는다 (토글 자신이 열고 닫는다) */
var c2 = __setCalls.rest;
__out.toggleRes = window.jb245.onAiModalClick({ target: __els['v205RestToggle'] });
__out.toggleKeeps = window.jb245.anyFolderOpen() && (__setCalls.rest - c2) === 0;
/* 다른 폴더(여행 준비) 패널만 열려 있을 때도 빈 화면 → 닫힘 */
__els['v205RestFolder'].classList.remove('open'); __els['v205RestHolder'] = null;
__els['v205PrepPanel'].classList.add('open'); __els['v205PrepFolder'].classList.add('open');
__out.prepCloseRes = window.jb245.onAiModalClick({ target: box });
__out.prepClosed = !window.jb245.anyFolderOpen();
/* aiModal click 리스너 연결 확인 — 실제로 불러 닫힘 */
__els['v205RestPanel'].classList.add('open'); __els['v205RestFolder'].classList.add('open');
__out.modalHasListener = !!(__els['aiModal']._l['click'] && __els['aiModal']._l['click'].length);
__els['aiModal']._l['click'][0]({ target: box });
__out.modalClosed = !window.jb245.anyFolderOpen();
JSON.stringify(__out);
'''


def run_q(saved):
    src = MOCK.replace('__SAVED__', json.dumps(saved)).replace('__FANS__', FANS_JS).replace('__J__', V245_JS)
    ctx = quickjs.Context()
    return json.loads(ctx.eval(src))


try:
    o = run_q({})
    REST = ['delivery', 'restNearby', 'michelin', 'reviews', 'ledger']
    check('quickjs: 처음엔 꺼낸 것 없음 · 부채꼴 그대로 5개', o.get('initOut') == [] and o.get('fanAll') == REST, str(o.get('fanAll')))
    check('quickjs: 격자로 꺼내기 — 저장 [{id:delivery, fan:v205RestFolder}] · 부채꼴에서 빠진다',
          o.get('extractOk') is True and o.get('outAfter') == [{'id': 'delivery', 'fan': 'v205RestFolder'}]
          and o.get('store') == [{'id': 'delivery', 'fan': 'v205RestFolder'}]
          and o.get('fanAfter') == ['restNearby', 'michelin', 'reviews', 'ledger'], str(o.get('fanAfter')))
    check('quickjs: 격자 칸 v245out_delivery (.v245outcell v214cell) · 아이콘/라벨 마크업 · v244 엔진 addCell + reload',
          o.get('cells') == ['v245out_delivery'] and o.get('cellClass') == 'v245outcell v214cell'
          and 'v245outico' in (o.get('cellHtml') or '') and '현지 배달 앱' in (o.get('cellHtml') or '')
          and 'data-v245-run="delivery"' in (o.get('cellHtml') or '')
          and o.get('added') == ['v245out_delivery'] and o.get('reloads') == 2 and o.get('flag214') is True,
          str(o.get('cells')))
    check('quickjs: 같은 항목은 두 번 꺼낼 수 없다 (중복 NaN 없음)', o.get('dup') is False and o.get('storeAfterDup') == 1)
    check('quickjs: 꾹 누르기 350ms 전엔 시트 없음 → 350ms 뒤 「📌 격자로 꺼내기」 시트(restNearby) · 부채꼴 닫힘 · click 억제',
          o.get('holdBefore350') is None and o.get('holdState') == {'kind': 'out', 'itemId': 'restNearby'}
          and o.get('sheetHiddenAfterHold') is False and o.get('holdAct') == '📌 격자로 꺼내기'
          and o.get('holdName') == '주변 맛집' and o.get('fanClosedOnHold', 0) >= 1 and o.get('suppressedNow') is True,
          str(o.get('holdState')))
    check('quickjs: 시트 실행 버튼 → restNearby 격자로 · 시트 닫힘 · 부채꼴 3개 남음',
          len(o.get('outAfterHoldAct') or []) == 2 and o.get('sheetHiddenAfterAct') is True
          and o.get('fanAfterHoldAct') == ['michelin', 'reviews', 'ledger'], str(o.get('fanAfterHoldAct')))
    check('quickjs: 800ms 지나면 억제 해제 · 꺼낸 격자 아이콘 탭 → v215Run(delivery)',
          o.get('suppressedLater') is False and o.get('ran') == ['delivery'], str(o.get('ran')))
    check('quickjs: 꺼낸 격자 아이콘 꾹 → openReturnSheet (모르는 칸은 false · v245out_delivery 는 「↩ 퀵 메뉴로 다시 넣기」 시트)',
          o.get('retFalse') is False and o.get('retTrue') is True and o.get('retState') == {'kind': 'back', 'itemId': 'delivery'}
          and o.get('retAct') == '↩ 퀵 메뉴로 다시 넣기', str(o.get('retState')))
    check('quickjs: 다시 넣기 실행 → 목록에서 빠지고 저장 · removeCell · 칸 사라짐 · 부채꼴에 delivery 복귀',
          o.get('outAfterBack') == [{'id': 'restNearby', 'fan': 'v205RestFolder'}]
          and o.get('removed') == ['v245out_delivery'] and o.get('cellsAfterBack') == ['v245out_restNearby']
          and o.get('fanBack') == ['delivery', 'michelin', 'reviews', 'ledger'], str(o.get('fanBack')))
    check('quickjs: 시트 취소 버튼 · 마스크 클릭 → 시트 닫힘', o.get('sheetShown') is True and o.get('cancelHides') is True and o.get('maskHides') is True)
    check('quickjs: 부채꼴 5개를 다 꺼내면 fanItems 0 (빈 부채꼴 — v215FanOpen 이 v245FanEmpty 안내) · 날씨 부채꼴도 꺼내기 가능',
          o.get('fanEmpty') == [] and o.get('outCount') == 5 and o.get('extractWx') is True and o.get('wxFan') == ['wxClothes', 'wxRain'],
          str(o.get('wxFan')))
    check('quickjs: 빈 화면 클릭 → 열린 패널 닫힘 (rest·prep·air 세 Set 모두 false 호출)',
          o.get('anyOpen0') is True and o.get('emptyClickRes') is True
          and o.get('afterEmptyClick') == {'any': False, 'rest': 1, 'prep': 1, 'air': 1}, str(o.get('afterEmptyClick')))
    check('quickjs: 패널 안 버튼 클릭은 닫지 않는다', o.get('insideRes') is False and o.get('insideKeeps') is True)
    check('quickjs: 폴더 토글 클릭은 건드리지 않는다 (토글 자체가 열고 닫음)', o.get('toggleRes') is False and o.get('toggleKeeps') is True)
    check('quickjs: 여행 준비 패널만 열려 있어도 빈 화면 클릭 → 닫힘 · #aiModal click 리스너로도 닫힘',
          o.get('prepCloseRes') is True and o.get('prepClosed') is True
          and o.get('modalHasListener') is True and o.get('modalClosed') is True)

    # 저장값 검증 (모르는 항목 · 팬 교정 · 중복)
    saved = [{'id': 'delivery', 'fan': 'v205RestFolder'}, {'id': 'bogus', 'fan': 'v205RestFolder'},
             {'id': 'fx', 'fan': 'nope'}, {'id': 'delivery', 'fan': 'v205PrepFolder'},
             {'id': 'wxUv', 'fan': 'v210HubBtn'}, 'x', {'id': 'michelin'}]
    o2 = run_q({'jb245_fan_out_v1': json.dumps(saved)})
    exp2 = [{'id': 'delivery', 'fan': 'v205RestFolder'}, {'id': 'fx', 'fan': 'v205PrepFolder'}, {'id': 'wxUv', 'fan': 'v210HubBtn'}, {'id': 'michelin', 'fan': 'v205RestFolder'}]
    check('quickjs: 저장값 검증 — 모르는 항목·이상한 값 버림 · 팬 틀리면 원래 팬으로 교정 · 중복은 하나만',
          o2.get('initOut') == exp2, str(o2.get('initOut')))
    check('quickjs: 저장된 꺼낸 아이콘을 다시 그린다 (칸 4개 · addCell 4번)',
          o2.get('cells') == ['v245out_delivery', 'v245out_fx', 'v245out_wxUv', 'v245out_michelin']
          and o2.get('added') == ['v245out_delivery', 'v245out_fx', 'v245out_wxUv', 'v245out_michelin']
          and o2.get('fanAll') == ['restNearby', 'reviews', 'ledger'], str(o2.get('cells')))
    o3 = run_q({'jb245_fan_out_v1': 'not json'})
    check('quickjs: 깨진 저장값이면 처음 상태 (꺼낸 것 없음)', o3.get('initOut') == [] and o3.get('fanAll') == REST)
except Exception as e:
    check('quickjs: v245 블록 실행', False, str(e)[:300])

# ======================================================================
print('\n[⑤ 🆘 SOS 오른쪽 아래 고정 — 꾹 누르기 SOS 연결 그대로]')
# ======================================================================
check('🆘 꾹 누르기(v215HoldAttach) 그대로 · .v214cell 아님 (드래그 대상 제외)',
      "v215HoldAttach(v215El('aiSosBtn'), 'sos');" in html
      and 'aiSosBtn' not in cut('var IDS = [', '];', V244_JS))
check('SOS 버튼은 #aiModal 안 #aiTripRow3 안에 있다 (비서를 닫으면 같이 사라진다) · 닫기/열기 기존 그대로',
      html.find('id="aiModal"') < html.find('id="aiSosBtn"') < html.find('id="v210AiFooter"')
      and "if($('aiSosBtn')) $('aiSosBtn').addEventListener('click', function(){ sosOpen(''); });" in html)
check('v244 드래그 CSS order 999 유지 · v245 fixed 규칙이 나중에 와서 덮는다 (v245 블록이 </style> 앞)',
      html.find('/* ==== v245 🪭 퀵 메뉴 ↔ 격자 꺼내기') > html.find('/* ==== /v244 ==== */')
      and html.find('/* ==== /v245 ==== */') < html.find('</style>'))

# ======================================================================
print('\n[⑥ 🎧 이어폰 마이크 후속 — Kotlin (S1 폰 마이크 차단 · SCO 재열기 · kick)')
# ======================================================================
cb = cut('interface Callback {', '\n    }', DG_KT)
check('DeepgramSpeech Callback — fun onMicStatus(code: String) {} 기본 구현',
      'fun onMicStatus(code: String) {}' in cb and 'v245' in cb)
check('상수 SCO_REOPEN_MS = 1_800L (1.5~3초 사이)',
      'private const val SCO_REOPEN_MS = 1_800L' in DG_KT)
run = cut('private fun runSession(s: Session)', '\n    /** 한 문장 듣는다', DG_KT)
check('runSession guard — 📵 이어폰 마이크만 사용 ON + 이어폰 모드 + 이어폰 마이크로 듣기 중인데 btInput=false 면 폰 마이크로 듣지 않는다',
      'if (s.earphone && earBtMicTestOn && earBtOnlyOn && !btInput) {' in run
      and run.find('if (s.earphone && earBtMicTestOn && earBtOnlyOn && !btInput) {') < run.find('if (btInput) waitForBluetoothLink(s)')
      and 'try { callback.onMicStatus("S1") } catch (t: Throwable) { }' in cut('if (s.earphone && earBtMicTestOn && earBtOnlyOn && !btInput) {', 'return\n        }', run)
      and 'callback.onError("sco-route", "s1")' in cut('if (s.earphone && earBtMicTestOn && earBtOnlyOn && !btInput) {', 'return\n        }', run)
      and 'callback.onEnd()' in cut('if (s.earphone && earBtMicTestOn && earBtOnlyOn && !btInput) {', 'return\n        }', run)
      and 'v245 이어폰 마이크만 사용 — SCO 라우팅 실패(S1) · 폰 마이크로 듣지 않는다' in run)
check('runSession — scoReopened/scoGotFrame 변수 · 프레임이 들어오면 scoGotFrame = true',
      'var scoReopened = !btInput' in run and 'var scoGotFrame = false' in run and 'if (btInput) scoGotFrame = true' in run)
tick = kt_fun(DG_KT, 'scoWallClockTick')
check('scoWallClockTick — 1.8초 프레임 0 이면 scoReopenRecord() 한 번 (wall >= SCO_REOPEN_MS && !scoReopened && !scoGotFrame) · v242/v243 동작 유지',
      'if (wall >= SCO_REOPEN_MS && !scoReopened && !scoGotFrame) {' in tick and 'scoReopenRecord()' in tick
      and tick.find('scoReopenRecord()') < tick.find('scoFallbackToPhone()')
      and 'if (wall >= SCO_SOURCE_RETRY_MS && !scoRetried) {' in tick and 'if (earBtOnlyOn) {' in tick
      and re.search(r'else \{\s*scoFallbackToPhone\(\)\s*\}', tick) is not None)
reopen = kt_fun(DG_KT, 'scoReopenRecord')
check('scoReopenRecord — openRecord(true, s) 같은 SCO 경로로 다시 열고 preferBluetoothInput · startRecording · 옛 rec 닫고 rec/record 교체',
      'val alt = openRecord(true, s)' in reopen and 'preferBluetoothInput(alt)' in reopen and 'alt.startRecording()' in reopen
      and 'closeRecorder(rec)' in reopen and 'rec = alt' in reopen and 'record = alt' in reopen
      and 'v245 이어폰 마이크(SCO) 프레임 0' in reopen)

acq = kt_fun(MAIN_KT, 'acquireBluetoothMic')
kick = kt_fun(MAIN_KT, 'kickBluetoothSco')
check('MainActivity kickBluetoothSco — deprecated startBluetoothSco() 로 SCO 링크를 한 번 밀어 준다 (실패 무시) · release 는 기존 stopBluetoothSco 그대로',
      '@Suppress("DEPRECATION")\n    private fun kickBluetoothSco(am: AudioManager)' in MAIN_KT and 'am.startBluetoothSco()' in kick
      and 'am.stopBluetoothSco()' in kt_fun(MAIN_KT, 'releaseBluetoothMic'))
check('acquireBluetoothMic — setCommunicationDevice 앞에 kickBluetoothSco · 실패하면 kick + setCommunicationDevice 한 번 더 시도(okRetry)',
      acq.find('kickBluetoothSco(am)') < acq.find('val ok = am.setCommunicationDevice(dev)')
      and 'val okRetry = try {' in acq
      and acq.count('am.setCommunicationDevice(dev)') >= 2
      and 'if (okRetry) {' in acq and 'btColdStart = true' in acq)
check('acquireBluetoothMic — 📵 이어폰 마이크만 사용 ON 이면 scoBlockedNow 기록 무시 (SCO 다시 연다) · 실패(dev 없음 · S1) 때 emit("micStatus","code" to "S1")',
      'if (scoBlockedNow()) {' in acq and 'if (!earphoneBtOnly) {' in acq
      and acq.count('emit("micStatus", "code" to "S1")') >= 2
      and 'v245 📵 이어폰 마이크만 사용' in acq)
sd = MAIN_KT[MAIN_KT.find('private fun startDeepgram(gen: Int, langTag: String)'):]
sd = sd[:sd.find('private fun listenWithRecognizer(')]
check('startDeepgram Callback — onMicStatus(code) → emit("micStatus","code" to code)',
      'override fun onMicStatus(code: String) {' in sd and 'emit("micStatus", "code" to code)' in sd)
check('startDeepgram onError — sco-route 면 구글 인식기(폰 마이크)로 폴백하지 않고 emit("srError","code" to "sco-route") + srFinish() 로 끝낸다',
      'if (code == "sco-route") {' in sd
      and 'emit("srError", "code" to "sco-route", "message" to message)' in sd
      and sd.find('if (code == "sco-route") {') < sd.find('listenWithRecognizer(gen, srLangTag, srContinuing, srWantInterim)', sd.find('if (code == "sco-route") {'))
      and sd.find('srFinish()', sd.find('if (code == "sco-route") {')) > 0
      and 'v245 이어폰 마이크만 사용 — SCO 라우팅 실패(S1) · 폰 마이크로 안 넘어감 · 잠시 뒤 다시 시도' in sd)

# ======================================================================
print('\n[⑦ 🎧 JS 마이크 상태 — micStatus(S1) · 📱+📵 라벨 · quickjs]')
# ======================================================================
s0 = html.find('  /* v242 🎚️ 지금 마이크 소리(dB) — 네이티브 emit')
s1 = html.find('(function v242WireMicLevel(){', s0)
e1 = html.find('  })();\n', s1) + len('  })();\n')
MIC_JS = html[s0:e1]
check('JS 블록 추출 · v245MicStatus · v245ScoFailNotice · micStatus 이벤트(__jbOn + android:micStatus)',
      len(MIC_JS) > 2000 and "var v245MicStatus = '';" in MIC_JS and 'function v245ScoFailNotice(){' in MIC_JS
      and "__jbOn('micStatus', onStatus)" in MIC_JS and "addEventListener('android:micStatus'" in MIC_JS)
check('v242MicLevelText — S1 이면 v245EarScoFail 문구 (db 가 신선하면 db 문구 먼저) · micLevelDb/micSource 오면 S1 지움',
      "if(v245MicStatus === 'S1') return v215T('v245EarScoFail');" in MIC_JS
      and "if(isFinite(n)){ v242MicDb = n; v242MicDbAt = Date.now(); v245MicStatus = ''; }" in MIC_JS
      and "if(v244MicSrc) v245MicStatus = '';" in MIC_JS
      and MIC_JS.find("if(v245MicStatus === 'S1') return v215T('v245EarScoFail');") < MIC_JS.find('if(v242MicLevelSco())'))
check('v245ScoFailNotice — 토스트는 10초에 한 번 · v244WithMicSrc — 📱 폰 마이크 + 📵 ON 이면 v245PhoneWhileBtOnly',
      "if(now - v245ScoFailToastAt < 10000) return false;" in MIC_JS
      and "try{ if(v244MicSrc === 'phone' && typeof v243BtOnlyOn === 'function' && v243BtOnlyOn() && v242MicLevelSco()) src = v215T('v245PhoneWhileBtOnly'); }catch(e0){}" in MIC_JS)

MIC_HARNESS = r'''
var __now = 100000;
var Date = { now: function(){ return __now; } };
var __T = {
  v242MicLevel:{ko:'🎚️ 지금 마이크 소리: {db} dB'},
  v242MicWait:{ko:'🎚️ 지금 마이크 소리: …'},
  v242MicNoFrames:{ko:'🎚️ 지금 마이크 소리: — (소리가 안 들어와요)'},
  v243MicScoWait:{ko:'🎧 이어폰 마이크 연결 중… (마지막 {db} dB)'},
  v244MicSrcSco:{ko:'🎧 이어폰 마이크(SCO)'},
  v244MicSrcPhone:{ko:'📱 폰 마이크'},
  v245EarScoFail:{ko:'🎧 이어폰 마이크를 열지 못했어요 · 라우팅 실패(S1) — 잠시 뒤 다시 시도할게요'},
  v245PhoneWhileBtOnly:{ko:'📱 폰 마이크 — 📵 이어폰 마이크만 사용 ON 인데 폰 마이크로 들려요'},
  v246InputDev:{ko:'입력: {n}'},
  v246InputUnknown:{ko:'알 수 없음'}
};
function v215T(k, vars){ var s = (__T[k] && __T[k].ko) || k; if(vars){ for(var p in vars){ s = s.split('{'+p+'}').join(String(vars[p])); } } return s; }
var __mkCls = function(){ var set={}; return { add:function(c){ set[c]=1; }, remove:function(c){ delete set[c]; }, contains:function(c){ return !!set[c]; } }; };
var __els = { v242MicLevel:{ textContent:'', classList:__mkCls() }, v221EarSheet:{ hidden:false } };
function v215El(id){ return __els[id] || null; }
var __ons = {};
var window = { __jbOn: function(ev, fn){ __ons[ev] = fn; return true; }, addEventListener:function(){} };
var __tms = { seq:0 };
function setInterval(fn, ms){ var id = ++__tms.seq; __tms[id] = { fn:fn, ms:ms, dead:false }; return id; }
function clearInterval(id){ if(__tms[id]) __tms[id].dead = true; }
var v221EarOn = true;
var __btOnly = false;
function v243BtOnlyOn(){ return __btOnly; }
function v239BtMicOn(){ return true; }
var __toasts = [];
function v215Toast(m){ __toasts.push(String(m)); }
var __out = {};
'''
MIC_TESTS = r'''
__now = 1000000;
__ons['micSource']({ src:'sco' });
__ons['micStatus']({ code:'S1' });
__out.s1Text = __els['v242MicLevel'].textContent;
__out.s1ToastN = __toasts.length;
__out.s1ToastMsg = __toasts.length ? __toasts[0] : '';
__ons['micStatus']({ code:'S1' });
__out.s1ToastThrottled = __toasts.length;
__ons['micLevelDb']({ db:-50.2, src:'sco' });
__out.afterDbText = __els['v242MicLevel'].textContent;
__out.s1Cleared = v245MicStatus;
__ons['micSource']({ src:'phone' });
__btOnly = true; __now = 1000100; v242PaintMicLevel();
__out.phoneBtOnly = __els['v242MicLevel'].textContent;
__btOnly = false; v242PaintMicLevel();
__out.phoneNormal = __els['v242MicLevel'].textContent;
__ons['micStatus']({ code:'S1' });
__now = 1001000; v242PaintMicLevel();
__out.freshDbWins = __els['v242MicLevel'].textContent;
__now = 1020000; v242PaintMicLevel();
__out.s1Later = __els['v242MicLevel'].textContent;
__ons['micStatus']({ code:'S1' });
__out.s1ToastAgain = __toasts.length;
__ons['micStatus']({ code:'' });
__out.clearedByEmpty = v245MicStatus;
JSON.stringify(__out);
'''
ctx = quickjs.Context()
ctx.eval(MIC_HARNESS)
ctx.eval(MIC_JS)
mo = {}
try:
    mo = json.loads(ctx.eval(MIC_TESTS))
except Exception as e:
    check('quickjs: v245 마이크 상태 실행', False, str(e)[:200])
check('quickjs: micStatus S1 → dB 줄 「🎧 이어폰 마이크를 열지 못했어요 · 라우팅 실패(S1) — 잠시 뒤 다시 시도할게요」 · 토스트 1번',
      mo.get('s1Text') == '🎧 이어폰 마이크를 열지 못했어요 · 라우팅 실패(S1) — 잠시 뒤 다시 시도할게요'
      and mo.get('s1ToastN') == 1 and mo.get('s1ToastMsg') == mo.get('s1Text'), str(mo.get('s1Text')))
check('quickjs: S1 토스트는 10초에 한 번 (같은 S1 이 또 와도 토스트 안 늘어남)', mo.get('s1ToastThrottled') == 1)
check('quickjs: dB 가 들어오면 S1 지우고 「-50 dB · 🎧 이어폰 마이크(SCO) · 입력: 알 수 없음」 (v247)',
      mo.get('afterDbText') == '🎚️ 지금 마이크 소리: -50 dB · 🎧 이어폰 마이크(SCO) · 입력: 알 수 없음' and mo.get('s1Cleared') == '',
      str(mo.get('afterDbText')))
check('quickjs: 📱 폰 마이크 + 📵 이어폰 마이크만 사용 ON 이면 「📱 폰 마이크 — 📵 이어폰 마이크만 사용 ON 인데 폰 마이크로 들려요」 · OFF 면 원래 라벨 (v247: 끝에 입력 줄)',
      mo.get('phoneBtOnly') == '🎚️ 지금 마이크 소리: -50 dB · 📱 폰 마이크 — 📵 이어폰 마이크만 사용 ON 인데 폰 마이크로 들려요 · 입력: 알 수 없음'
      and mo.get('phoneNormal') == '🎚️ 지금 마이크 소리: -50 dB · 📱 폰 마이크 · 입력: 알 수 없음',
      str(mo.get('phoneBtOnly')))
check('quickjs: 신선한 dB 가 있으면 S1 보다 dB 문구 먼저 · 1.5초 지나면 S1 문구 · 10초 지난 뒤 새 S1 은 토스트 다시',
      mo.get('freshDbWins') == '🎚️ 지금 마이크 소리: -50 dB · 📱 폰 마이크 · 입력: 알 수 없음'
      and mo.get('s1Later') == '🎧 이어폰 마이크를 열지 못했어요 · 라우팅 실패(S1) — 잠시 뒤 다시 시도할게요'
      and mo.get('s1ToastAgain') == 2 and mo.get('clearedByEmpty') == '', str(mo.get('s1Later')))

# ======================================================================
print('\n결과: %d개 검사 중 %d개 실패' % (checks[0], len(fails)))
if fails:
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('ALL PASS')
