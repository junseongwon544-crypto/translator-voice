# -*- coding: utf-8 -*-
"""v240 검사 — 🧰 퀵 메뉴 복원 · 전체 도구 상위 아이콘 · 4열 그리드 · 퀵 메뉴 크기 업 · 💎 Pro 업그레이드 링크 · 유튜브 학습 오류 안내

  · V215_FANS 를 v234 이전(전체 목록)으로 복원 — 부채꼴에 🧰 drawer 항목 없음
    rest 5(delivery·restNearby·michelin·reviews·ledger) · prep 8(plug·fx·pack·pharmNum·mySpots·hotelTop5·parcel·course)
    air 6(smoke·transfer·lostbag·atm·cheapFlight·lounge) · live 5(aiShop·aiPharm·aiPrice·ytStudy·allergyScan)
    imm 6(immStrict·visa·immQA·customs·taxiHotel·vault) · transit 5(taxi·kick·rent·card·lastTrain)
  · 부채꼴 항목 크기 업 — CSS 74px(좁은 화면 68px) · 아이콘 25px · 글씨 9.4px · v215FanLayout 도 같은 크기로 계산
  · 여행 비서 상위 🧰 전체 도구 아이콘 타일(#v240AllToolsBtn) → window.v234DrawerOpen() · 7개 국어
  · #v214IconGrid 한 줄 4개 (repeat(4,minmax(0,1fr))) · 원 78px(좁은 화면 70px) · 긴 라벨 줄바꿈
  · 💎 Pro 업그레이드 링크 — 번역기 헤더(#v240TrProLink) · 여행 비서 헤더(#v240AiProLink) → proSubOpen('upgrade') · 7개 국어
  · 🎓 유튜브 학습 캡처 실패 안내 5종 — 「스피커 듣기」 표현 제거 · 7개 국어 · 쉬운 말
  · versionCode 248 / versionName 1.0.101 · 1.0.101 9군데 · v240 공지 카드 7개 국어 · esprima · assets 일치

  python3 tests/v240_fan_restore_grid4_drawer_icon.py [index.html 경로]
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
        print('  OK   %-72s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-72s %s' % (name, detail))


def cut(a, b, src):
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i)
    return src[i:j] if j >= 0 else src[i:]


def brace_src(src, needle):
    i = src.find(needle)
    if i < 0:
        return ''
    j = src.find('{', i)
    if j < 0:
        return ''
    depth, k, in_str = 0, j, None
    in_line = in_block = False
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


def func_src(src, name, kind='function '):
    return brace_src(src, kind + name + '(')


print('v240 검사 —', path)

# ======================================================================
print('\n[① 버전 · 파일 · 문법]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 301', vc is not None and int(vc.group(1)) == 301, vc.group(1) if vc else '')
check('gradle versionName 1.0.101', vn is not None and vn.group(1) == '1.0.101', vn.group(1) if vn else '')
check('푸터 1.0.101', '<div class="footver">June bee Version 1.0.101</div>' in html)
check('여행비서 버전 표기 1.0.101', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.101<', html) is not None)
check('appVersion 7개 국어 = 1.0.101',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.101'[^}]*es:'June bee Version 1\.0\.101'\}", html) is not None)
check('1.0.101 는 9군데 (푸터·여행비서·appVersion 7개)', html.count('1.0.101') == 9, str(html.count('1.0.101')))
check('1.0.39 잔재 없음', html.count('1.0.39') == 0, str(html.count('1.0.39')))

blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js, err = False, 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 모든 <script>', ok_js, err or ('%d블록' % len(blocks_js)))
check('assets/index.html 과 바이트 동일',
      os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# ======================================================================
print('\n[② v240 공지 카드 7개 국어]')
# ======================================================================
check('v240 공지 카드 7개 국어', html.count('✨ June bee v240 ') == 7, str(html.count('✨ June bee v240 ')))
cards = re.findall(r'✨ June bee v240 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v240 공지 카드 7장 추출', len(cards) == 7, str(len(cards)))
badc = [c[:24] for idx, c in enumerate(cards) if idx > 0 and HANGUL.search(c)]
check('v240 공지 비한국어 6장 한국어 0건', len(cards) == 7 and not badc, str(badc[:3]))
check('v240 공지가 각 언어 맨 위(v239 카드보다 앞)',
      len(cards) == 7 and html.find('✨ June bee v240 ') < html.find('✨ June bee v239 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v301 " % lg) in html for lg in LANGS))
ko_card = cards[0] if cards else ''
check('v240 공지 한국어 — 퀵 메뉴 복원 · 전체 도구 아이콘 · 4개씩 · 크게 · Pro 업그레이드 링크 · 유튜브 학습 오류 안내',
      all(k in ko_card for k in ['퀵 메뉴', '복원', '전체 도구', '4개', '크게', 'Pro 업그레이드', '유튜브 학습 오류']),
      ko_card[:60])

# ======================================================================
print('\n[③ V215_FANS — v234 이전 목록으로 복원]')
# ======================================================================
fans = cut('  var V215_FANS = [', '  var V215_WX_FAN =', html)
check('V215_FANS 블록 존재', len(fans) > 800, str(len(fans)))
check('부채꼴에 🧰 drawer 항목 없음 (v234 다이어트 제거)', "{ id:'drawer'" not in fans and 'q_drawer' not in fans)
check('부채꼴에 pretrip 없음 (여행 전 필수 등록 허브는 🧳 타일 펼침)', "id:'pretrip'" not in fans)


def items_of(key):
    m = re.search(r"key:'%s'.*?items:\[(.*?)\] \}" % key, fans, re.S)
    return re.findall(r"id:'([^']+)'", m.group(1)) if m else []


exp = {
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
check('부채꼴 항목 합계 37개 (5+9+6+6+6+5 · v263: prep docent · live webTr · imm taxRefund)', sum(len(items_of(k)) for k in exp) == 37)
check('v215Run drawer 핸들러는 남아 있음 (해도 무해) · 전체 도구 타일이 window.v234DrawerOpen() 호출',
      "if(a === 'drawer'){" in func_src(html, 'v215Run')
      and "on('v240AllToolsBtn', 'click'" in html and 'window.v234DrawerOpen();' in html)

# ======================================================================
print('\n[④ 부채꼴 항목 크기 업 — CSS · v215FanLayout]')
# ======================================================================
v215css = cut('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴', '/* 📄 v215 공통 퀵 도구 창', html)
check('CSS — .v215fanItem 74px×74px (66→74) · 아이콘 25px (22→25) · 글씨 9.4px · max-width 66px',
      '.v215fanItem{position:absolute' in v215css and 'width:74px;height:74px' in v215css
      and '.v215fanItem .v215fanIco{font-size:25px;line-height:1}' in v215css
      and '.v215fanItem .v215fanTxt{display:block;max-width:66px;font-size:9.4px' in v215css)
check('CSS — 좁은 화면(≤360px) 68px (60→68) · 아이콘 23px · 글씨 8.8px',
      '@media (max-width:360px){\n    .v215fanItem{width:68px;height:68px}' in v215css
      and '.v215fanItem .v215fanIco{font-size:23px}' in v215css
      and '.v215fanItem .v215fanTxt{max-width:60px;font-size:8.8px}' in v215css)
check('CSS — 허브 78px (항목보다 조금 작게 보이는 것 방지)', '#v215FanHub{position:absolute;left:0;top:0;width:78px;height:78px' in html)
lay_src = cut('  function v215FanGrid(', '  function v215FanBuild(', html)
check('JS v215FanLayout — narrow = vw <= 360 · size 68/74 · R 100/120 · pad = size/2 + 4',
      'var narrow = vw <= 360;' in lay_src and 'var size = narrow ? 68 : 74, R = narrow ? 100 : 120, pad = size / 2 + 4;' in lay_src)
check('JS — n >= 3 스마트 배치 (v234 의 n>=4 · n===4 step=48 되돌림 · 커진 항목에 맞춰 날씨 3개도 겹침 없는 배치)', 'if(n >= 3){' in lay_src and 'n === 4' not in lay_src and 'if(n >= 4){' not in lay_src)
check('JS — 날씨 3개 step 46 · 그 외 36',
      'var step = (n === 3) ? 46 : 36;' in lay_src and 'var gap = size + 2;' in lay_src)

# quickjs — 실제 부채꼴 목록으로 여러 허브 위치·화면 크기에서 겹침 0 · 화면 안
FAN_JS = lay_src.replace('  function v215FanLayout(', 'function v215FanLayout(').replace('  function v215FanGrid(', 'function v215FanGrid(')
fans_obj = '{' + cut("key:'rest'", '] }\n  ];', fans).rstrip()[:-0 or None]
# build defs straight from the html block text
defs_js = 'var DEFS = {' + '};' if False else ''
try:
    def_rest = cut("{ id:'v205RestFolder', key:'rest'", '] }', fans) + '] }'
    def_prep = cut("{ id:'v205PrepFolder', key:'prep'", '] }', fans) + '] }'
    def_air = cut("{ id:'v210AirFolder', key:'air'", '] }', fans) + '] }'
    def_live = cut("{ id:'aiLiveBtn', key:'live'", '] }', fans) + '] }'
    def_imm = cut("{ id:'hubViewerBtn', key:'imm'", '] }', fans) + '] }'
    def_transit = cut("{ id:'v210TransitBtn', key:'transit'", '] }', fans) + '] }'
    def_wx = cut('  var V215_WX_FAN = ', '};', html) + '}'
    def_wx = def_wx[def_wx.find('{'):]
    q_js = 'var window = globalThis;\n' + FAN_JS + r'''
var FANS = [__REST__, __PREP__, __AIR__, __LIVE__, __IMM__, __TRANSIT__, __WX__];
var cases = [[180,300,360,640],[180,560,360,640],[90,200,360,640],[270,200,360,640],[60,100,360,640],[300,560,360,640],
  [200,300,400,800],[60,100,400,800],[200,600,400,800],[206,300,412,915],[160,300,320,640],[80,580,360,640],[180,420,360,640],
  [180,150,360,740],[180,120,360,800],[60,150,360,740],[300,150,360,740]];
var bad = [], minAll = 999, checked = 0;
for(var f=0; f<FANS.length; f++){
  var def = FANS[f], n = def.items.length;
  for(var c=0; c<cases.length; c++){
    var A = cases[c], LAY = v215FanLayout(def, A[0], A[1], A[2], A[3]);
    checked++;
    if(LAY.length !== n){ bad.push(def.key + ':len'); continue; }
    var size = (A[2] <= 360) ? 68 : 74, pad = size/2 + 4;
    var ids = LAY.map(function(p){ return p.id; }).join(',');
    if(ids !== def.items.map(function(x){ return x.id; }).join(',')) bad.push(def.key + ':ids');
    for(var x=0; x<LAY.length; x++){
      if(LAY[x].x < pad - 0.01 || LAY[x].x > A[2] - pad + 0.01 || LAY[x].y < pad - 0.01 || LAY[x].y > A[3] - pad + 0.01) bad.push(def.key + ':oob@' + c + ':' + x);
      for(var y=x+1; y<LAY.length; y++){
        var dx = LAY[x].x - LAY[y].x, dy = LAY[x].y - LAY[y].y, dd = Math.sqrt(dx*dx + dy*dy);
        if(dd < minAll) minAll = dd;
        if(dd < size - 0.5) bad.push(def.key + ':ov@' + c + ':' + x + ',' + y + ':' + Math.round(dd));
      }
    }
  }
}
JSON.stringify({ checked:checked, bad:bad.slice(0,8), badN:bad.length, minD:Math.round(minAll*10)/10, fans:FANS.length });
'''.replace('__REST__', def_rest).replace('__PREP__', def_prep).replace('__AIR__', def_air).replace('__LIVE__', def_live) \
   .replace('__IMM__', def_imm).replace('__TRANSIT__', def_transit).replace('__WX__', def_wx)
    esprima.parseScript(q_js)
    lay = json.loads(quickjs.Context().eval(q_js))
except Exception as exc:
    lay = {}
    print('  fan layout 실행 실패:', str(exc)[:300])
check('quickjs — 7개 부채꼴 × 17개 허브/화면(360 좁은 폰 포함): 모두 같은 수 · 화면 안 · 겹침 0 (최소 간격 ≥ 항목 크기)',
      lay.get('fans') == 7 and lay.get('badN') == 0 and (lay.get('minD') or 0) >= 68,
      str({k: lay.get(k) for k in ('checked', 'badN', 'minD', 'bad')}))

# ======================================================================
print('\n[⑤ 🧰 전체 도구 상위 아이콘 타일 · 4열 그리드]')
# ======================================================================
grid = cut('<div id="v214IconGrid">', '</div><!-- /#v214IconGrid -->', html)
tile = cut('<div id="v240AllToolsCell">', '</div>', grid)
check('마크업 — #v214IconGrid 안 · #aiPhotoGrid 뒤에 #v240AllToolsCell · #v240AllToolsBtn (🧰 · 전체 도구)',
      'id="v240AllToolsCell"' in grid and 'id="v240AllToolsBtn"' in grid
      and grid.find('id="aiPhotoGrid"') < grid.find('id="v240AllToolsCell"')
      and 'aria-haspopup="dialog"' in tile and 'class="v240allico"' in tile and 'id="v240AllToolsLab">전체 도구<' in tile)
check('CSS — 4열 그리드: #v214IconGrid · #v205FolderHub · #aiPhotoGrid.v211circle 모두 repeat(4,minmax(0,1fr))',
      '#v214IconGrid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px' in html
      and '#v205FolderHub{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px' in html
      and '#aiPhotoGrid.v211circle{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px' in html)
check('CSS v240 — 원 78px/36px · 좁은 화면(≤380px) 70px/34px · 홈 라벨 12.5px → 10.5px · aiglab 11.5px → 10px',
      '#aiPhotoGrid.v211circle > button .aigicon,#aiPhotoGrid.v211circle .aigicon{width:78px;height:78px;font-size:36px}' in html
      and '#aiPhotoGrid.v211circle > button .aigicon,#aiPhotoGrid.v211circle .aigicon,.v240allico{width:70px;height:70px;font-size:34px}' in html
      and '#v214IconGrid .v205rflab,#v214IconGrid .v205pflab,#v214IconGrid .v205aflab{font-size:12.5px;line-height:1.18}' in html
      and '@media (max-width:380px){' in cut('/* ==== v240 🧰 전체 도구 상위 아이콘', '/* ==== /v240 ==== */', html))
check('CSS — 모서리 배지(PRO · 0/5 · PREP) 위치를 작아진 원에 맞춤 (47px · 좁은 화면 43px)',
      '#v214IconGrid .v210afpro{right:calc(50% - 47px)}' in html and '#v214IconGrid .v239prepbadge{right:calc(50% - 47px)}' in html
      and '#v214IconGrid .v210afpro{right:calc(50% - 43px)}' in html and '#v214IconGrid .v239prepbadge{right:calc(50% - 43px)}' in html)
check('CSS — #v240AllToolsCell order:6 (드래그 6칸 뒤 맨 끝, 저장된 순서와 안 부딪힘) · 타일 스타일',
      '#v240AllToolsCell{order:6;' in html and '#v240AllToolsBtn{' in html and '.v240allico{' in html and '.v240alllab{' in html
      and 'html[data-theme="dark"] .v240allico{' in html)
check('i18n v240AllTools 7개 국어 (라벨 · 비한국어 한글 0)',
      all(k in html for k in ["v240AllTools:{ko:'전체 도구', en:'All tools', ja:'すべてのツール', zh:'全部工具', th:'เครื่องมือทั้งหมด', vi:'Tất cả công cụ', es:'Todas las herramientas'}"])
      and "v240AllToolsTitle:{ko:'🧰 전체 도구" in html
      and not HANGUL.search(cut("v240AllTools:{", '},', html).split("ko:'")[1].split("', en:")[1]))
check('doLangApply — sub(v240AllToolsBtn .v240alllab v240AllTools) · tip(v240AllToolsBtn v240AllToolsTitle)',
      "sub('v240AllToolsBtn', '.v240alllab', 'v240AllTools'); tip('v240AllToolsBtn', 'v240AllToolsTitle');" in html)
check('드래그 IDS — v244 에서 🧰 전체 도구 · v283 여행 일기(#v265DiaryCell) · AI 튜터(#v265CallCell) · 🌤️(#v210HubBtn) 까지 10칸으로 확장 (🆘 제외) · 기존 6칸·패널 그대로',
      "var IDS = ['v205RestFolder','v205PrepFolder','v210AirFolder','aiLiveBtn','hubViewerBtn','v210TransitBtn','v240AllToolsCell','v265DiaryCell','v265CallCell','v210HubBtn'];" in html
      and '#v214IconPanels{grid-column:1 / -1;order:10' in html)

# ======================================================================
print('\n[⑥ 💎 Pro 업그레이드 링크 — 번역기 화면 · 여행 비서 화면]')
# ======================================================================
brand = cut('<div class="brandline">', '<span id="uiLangProbe"', html)
# v243: 💎 Pro 업그레이드 알약을 맨 위 줄 🚕 택시 바로 옆으로 옮겼다 (따로 서던 .v240probar 줄 제거)
check('번역기 화면 — 맨 위 줄(brandline) 안 #v240TrProLink · .v240prolink · aria-label "💎 Pro 업그레이드" · 🚕 택시 바로 옆 · .v240probar 줄 없음',
      'id="v240TrProLink"' in brand and 'class="v240prolink"' in brand
      and 'aria-label="💎 Pro"' in brand and '>💎 Pro</button>' in brand   # v256: 「업그레이드」 글씨 제거
      and brand.find('id="topTaxiBtn"') < brand.find('id="v240TrProLink"') < brand.find('id="v178FloatBtn"')
      and 'class="v240probar"' not in html and 'v240probar{' not in html)
aihead = cut('<div class="aihead">', '</div>', cut('<div class="promodal" id="aiModal" hidden>', '<div id="aiContext">', html))
check('여행 비서 화면 — .aihead 안 #v240AiProLink (제목과 ⚙️ 사이)',
      'id="v240AiProLink"' in aihead and 'class="v240prolink"' in aihead
      and aihead.find('id="aiModalTitle"') < aihead.find('id="v240AiProLink"') < aihead.find('id="aiSettingsBtn"'))
check('CSS — .v240prolink 금빛 알약 · 다크 모드 · #v240AiProLink · 맨 위 줄 컴팩트 알약(v243) · 좁은 화면 글씨',
      '.v240prolink{flex:0 0 auto;display:inline-flex' in html and 'html[data-theme="dark"] .v240prolink{' in html
      and '#v240AiProLink{min-height:32px;padding:0 10px;font-size:11px}' in html
      and '.brandline > #v240TrProLink{flex:0 0 auto;height:22px;min-height:0;padding:0 7px;font-size:9.5px' in html
      and '.brandline > #v240TrProLink{height:21px;padding:0 5px;font-size:8.5px}' in html)
w_tr = "if(v240TrProLink) v240TrProLink.addEventListener('click', function(){ if(proSubOpen('upgrade')) return; if(proModal) proModal.hidden = false; });"
w_ai = "if(v240AiProLink) v240AiProLink.addEventListener('click', function(){ if(proSubOpen('upgrade')) return; if(proModal) proModal.hidden = false; });"
check('클릭 연결 — 두 링크 모두 proSubOpen(\'upgrade\') → 폴백 proModal.hidden = false (푸터 💎 Pro 와 같은 동작)',
      w_tr in html and w_ai in html and "var v240TrProLink = $('v240TrProLink'), v240AiProLink = $('v240AiProLink');" in html
      and "function proSubOpen(reason){" in html and "if(reason === 'pack'" in html)
check('i18n v240ProUp 7개 국어 — v256: 「💎 Pro」 (업그레이드 글씨 제거)',
      "v240ProUp:{ko:'💎 Pro', en:'💎 Pro', ja:'💎 Pro', zh:'💎 Pro', th:'💎 Pro', vi:'💎 Pro', es:'💎 Pro'}" in html)
body_pro = cut('v240ProUp:{', '},', html).split('{', 1)[1]
bad_pro = [lg for lg in NONKO if HANGUL.search(re.search(r"(?:^|, )%s:'([^']*)'" % lg, body_pro).group(1))]
check('v240ProUp 비한국어 6개 국어 한글 0건 · 라벨 앞 💎', not bad_pro and all(('💎' in re.search(r"(?:^|, )%s:'([^']*)'" % lg, body_pro).group(1)) for lg in LANGS), str(bad_pro))
check('doLangApply — txt/tip(v240TrProLink · v240AiProLink → v240ProUp · v240ProUpTitle)',
      "txt('v240TrProLink', 'v240ProUp'); tip('v240TrProLink', 'v240ProUpTitle');" in html
      and "txt('v240AiProLink', 'v240ProUp'); tip('v240AiProLink', 'v240ProUpTitle');" in html)
check('v240ProUpTitle 7개 국어 (비한국어 한글 0)',
      all(k in html for k in ["v240ProUpTitle:{ko:'💎 Pro 요금제와 혜택 보기", "en:'💎 See Pro plans and benefits"])
      and not HANGUL.search(cut("v240ProUpTitle:{", '},', html).split("ko:'")[1].split("', en:")[1]))

# quickjs — v160T 7개 언어 전환 (추출한 키)
try:
    key_src = 'var V160_T = {' + cut('v240ProUp:{', '\n', html).rstrip().rstrip(',') + ',' + cut('v240ProUpTitle:{', '\n', html).rstrip().rstrip(',') + '};\n'
    key_src += 'function v160LangCode(c){ return c; }\nvar uiLang="ko";\nfunction v160UiLang(){ return v160LangCode(uiLang); }\n' + cut('  function v160T(key, dflt){', '  // {n} {c}', html) \
        .replace('  function v160T(', 'function v160T(')
    key_src += '''
var out = {};
["ko","en","ja","zh","th","vi","es"].forEach(function(l){ uiLang = l; out[l] = v160T("v240ProUp"); });
JSON.stringify(out);
'''
    esprima.parseScript(key_src)
    labs = json.loads(quickjs.Context().eval(key_src))
except Exception as exc:
    labs = {}
    print('  v160T 실행 실패:', str(exc)[:300])
check('quickjs — 화면 언어(uiLang)를 바꾸면 💎 Pro 라벨이 7개 국어로 그대로 유지된다 (v256)',
      all(labs.get(l) == '💎 Pro' for l in ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'])
      and not [l for l in NONKO if HANGUL.search(labs.get(l, ''))], str(labs))

# ======================================================================
print('\n[⑦ 🎓 유튜브 학습 캡처 실패 안내 — 쉬운 말로 · 「스피커 듣기」 제거]')
# ======================================================================
check('v240 안내 문구에는 「스피커 듣기」·「스피커 재생」·"listen on the speaker"·「스피커를 이용」 표현이 없음 (v241에서 진짜 「스피커 듣기」 버튼이 생겨 앱 전체 검사는 해제)',
      all(('스피커 듣기' not in re.search(r'\n    v232YtCap' + x + r':\{(.*)\},?[ \t]*\n', html).group(1))
          and ('스피커 재생' not in re.search(r'\n    v232YtCap' + x + r':\{(.*)\},?[ \t]*\n', html).group(1))
          and ('스피커를 이용' not in re.search(r'\n    v232YtCap' + x + r':\{(.*)\},?[ \t]*\n', html).group(1))
          for x in ['Unsupported', 'Denied', 'Silent', 'NoApp', 'Error']))
yt_keys = ['v232YtCapUnsupported', 'v232YtCapDenied', 'v232YtCapSilent', 'v232YtCapNoApp', 'v232YtCapError']
yt_bodies = {}
for k in yt_keys:
    m = re.search(r'\n    %s:\{(.*)\},?[ \t]*\n' % k, html)
    yt_bodies[k] = m.group(1) if m else ''
check('5개 키 모두 7개 국어 · 비한국어 한글 0건', all(yt_bodies[k] for k in yt_keys) and not [
    (k, lg) for k in yt_keys for lg in NONKO
    if not re.search(r"(?:^|, )%s:'([^']+)'" % lg, yt_bodies[k]) or HANGUL.search(re.search(r"(?:^|, )%s:'([^']+)'" % lg, yt_bodies[k]).group(1))])


def yt(lg, k):
    m = re.search(r"(?:^|, )%s:'([^']*)'" % lg, yt_bodies[k])
    return m.group(1) if m else ''


check('오류(Error) — 화면·소리 공유 창에서 허용 · 그래도 안 되면 자막 있는 영상으로',
      '화면·소리 공유' in yt('ko', 'v232YtCapError') and '허용' in yt('ko', 'v232YtCapError')
      and '자막이 있는 영상' in yt('ko', 'v232YtCapError') and 'Allow' in yt('en', 'v232YtCapError'))
check('권한 거부(Denied) — 화면·소리 공유를 허용해야 · 자막 있는 영상은 그대로 학습',
      '화면·소리 공유를 허용해야' in yt('ko', 'v232YtCapDenied') and '자막이 있는 영상은 그대로 학습' in yt('ko', 'v232YtCapDenied'))
check('지원 안 함(Unsupported) — Android 10 이상 필요 · 자막 있는 영상으로 학습',
      'Android 10' in yt('ko', 'v232YtCapUnsupported') and '자막이 있는 영상으로 학습' in yt('ko', 'v232YtCapUnsupported'))
check('소리 막힘(Silent) — 소리 가져오기가 막혀 있어요 · 자막 있는 영상으로 바꿔 주세요',
      '소리 가져오기가 막혀 있어요' in yt('ko', 'v232YtCapSilent') and '자막이 있는 영상으로 바꿔' in yt('ko', 'v232YtCapSilent'))
check('앱 전용(NoApp) — 앱(June bee)에서만 · 자막 있는 영상으로 학습',
      '앱(June bee)에서만' in yt('ko', 'v232YtCapNoApp') and '자막이 있는 영상으로 학습' in yt('ko', 'v232YtCapNoApp'))
check('한 줄 상태 알약용 — 한국어 5개 모두 80자 이내',
      all(len(yt('ko', k)) <= 80 for k in yt_keys), str({k: len(yt('ko', k)) for k in yt_keys}))

# ======================================================================
print('\n[⑧ 참고 — 기존 v234 서랍은 그대로]')
# ======================================================================
drawer = cut('<div id="v234DrawerModal" hidden', '<!-- ==== /v234 🧰 전체 여행 도구 ==== -->', html)
check('v234 서랍 마크업·검색·즐겨찾기·4 폴더 그대로 · 맨 아래 #v234DrawerBtn 유지',
      len(drawer) > 500 and 'id="v234DrawerSearch"' in drawer and 'id="v234FavGrid"' in drawer and 'id="v234Folders"' in drawer
      and 'id="v234DrawerBtn"' in html and 'window.v234DrawerOpen = function(){' in html)
check('v215Run(\'drawer\') → window.v234DrawerOpen() 그대로', "if(a === 'drawer'){" in html and 'return !!window.v234DrawerOpen();' in html)

print('\n' + '=' * 70)
if fails:
    print('FAILED: %d / %d — %s' % (len(fails), checks[0], ', '.join(fails[:8])))
    sys.exit(1)
print('ALL PASS (%d checks)' % checks[0])
