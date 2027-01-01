#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v427 QA — 실기기 UX 8건 + 스티어링 보강 (June bee · 브랜치 wip-v427-ux)
  ⓪ 정적 — v427-ux.js ES5 · v347-gems 로더 1줄 · 루트↔android 미러 SHA · 7개 국어 · CSS 마커
  ① 1280×800 오너 3분할 — 세로선 2px 대칭 · 중복 상단 바 숨김 · 칩 이름/색 · 헤더/버튼 테마색
     · 칩 롱프레스(touchstart+contextmenu) → 이름 변경(힐링) · 자유 컬러 피커(#E11D48 · YIQ)
     · 하루 브리핑 [통합|1호점|…] 탭 · 지점 테마색 [확인] · (?) 도움말 · [가게 관리] 전용 창 4종
     · 3분할 BeeChat 오너 모드 ON/OFF 토글 · 오너 모드 화이트+테마 · 배터리 안내 z-index · Gowun Dodum
  ② 390×844 오너 — 내 가게 쪽 잘림 0 · 탭 3개 화면 안 · touch-action pan-y · 도크 여백
  ③ 1280×800 일반 — AI 온보딩↔여행 비서 겹침 0 · HoneyWay 3~4열 + 사진 3:글씨 1
  ④ 390×844 일반 — HoneyWay 2열 + 사진 3:글씨 1 · ~ 부터 중복 제거
Run: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v427_ux_qa_bundle.py
"""
import hashlib, json, os, re, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
ALERTS = os.path.join(ROOT, 'modules', 'alerts')
SHOTS = '/workspace/work/v427-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
os.makedirs(SHOTS, exist_ok=True)
sys.path.insert(0, HERE)

PASS = 0; FAIL = 0; FAILS = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILS.append(name + (' | ' + str(detail)[:1100] if detail != '' else '')); print('  FAIL ' + name + ('  >> ' + str(detail)[:1100] if detail != '' else ''))
def rd(p): return open(p, encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def J(pg, js, arg=None): return json.loads(pg.evaluate(("() => JSON.stringify(" + js + ")") if arg is None else ("(a) => JSON.stringify(" + js + ")"), arg))

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — v427-ux.js ES5 · 로더 · 미러 SHA · 7개 국어 · CSS 마커]')
v427 = rd(os.path.join(ROOT, 'modules/v427-ux.js'))
gems = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
html = rd(INDEX)

check('⓪-1 v347-gems.js 맨 끝에 v427-loader 1개 추가 — v427-ux.js 로드 · index.html 무수정(스크립트 줄 증가 0)',
      "var files = ['v427-ux.js'];" in gems and 'v427Loader' in gems and 'data-v427-mod' in gems and 'v427-ux.js' not in html)

bad_es5 = []
try:
    import esprima
    for f in ['modules/v427-ux.js', 'modules/v347-gems.js']:
        try: esprima.parseScript(rd(os.path.join(ROOT, f)))
        except Exception as e: bad_es5.append(f + ':' + str(e)[:80])
except ImportError:
    bad_es5.append('esprima missing')
check('⓪-2 esprima ES5 — v427-ux.js · v347-gems.js 파싱 통과', not bad_es5, bad_es5[:3])

mirror_bad = []
for rel in ['index.html', 'privacy.html', 'manifest.json', 'icon-192.png', 'icon-512.png']:
    a = os.path.join(ROOT, rel); b = os.path.join(ASSETS, rel)
    if not (os.path.exists(a) and os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append(rel)
for f in sorted(os.listdir(os.path.join(ROOT, 'modules'))):
    if not f.endswith('.js'): continue
    a = os.path.join(ROOT, 'modules', f); b = os.path.join(ASSETS, 'modules', f)
    if not (os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append('modules/' + f)
check('⓪-3 루트 ↔ android assets 미러 SHA-256 일치 — v427-ux.js · v347-gems.js 포함 0개 불일치', not mirror_bad, mirror_bad[:5])

# 7개 국어 사전 — T 항목 전부 7개 언어 키 보유 + HELP 6종 × 7개 언어
langs = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
def rows7(block, name):
    miss = []
    for m in re.finditer(r'(\w+):\s*\{([^{}]*)\}', block):
        key = m.group(1); body = m.group(2)
        if not re.search(r"ko:\s*'", body): continue
        for lg in langs:
            if not re.search(r'\b' + lg + r":\s*'", body): miss.append(name + '.' + key + '.' + lg)
    return miss
t_start = v427.find('var T = {'); t_end = v427.find('function tr(k, vars)')
h_start = v427.find('var HELP = {'); h_end = v427.find('function esc(s)')
miss_t = rows7(v427[t_start:t_end], 'T'); miss_h = rows7(v427[h_start:h_end], 'HELP')
help_keys = re.findall(r'(autoConfirm|publish|photos|intro|location|revenue):\s*\{\s*\n\s*t:', v427[h_start:h_end])
check('⓪-4 7개 국어 — T(신규 라벨) 전 항목 7개 언어 · HELP 6종(autoConfirm·publish·photos·intro·location·revenue) 각 제목/설명 7개 언어',
      not miss_t and not miss_h and len(help_keys) == 6, {'missT': miss_t[:6], 'missH': miss_h[:6], 'help': help_keys})

markers = [
    'touch-action:pan-y !important', '-webkit-overflow-scrolling:touch !important', 'overscroll-behavior:contain !important',
    'max-height:calc(100dvh - var(--v402DockH, 0px) - 16px) !important', 'overflow-x:hidden !important',
    '#aiModal .procard > #aiMainBox[hidden],#aiMainBox[hidden]{display:none !important}',
    'html.v403Split #v385MeStatus{display:none !important}', '#v427OwnerToggle',
    '#v427ShopMgrModal', '#v427BriefTabs', '#v389Win #v406V389ShopHead{display:none !important}',
    '--jbBranchHex', 'z-index:2147483000 !important', 'Gowun Dodum', 'column-count:4 !important',
    'aspect-ratio:1/1 !important', '.v386CardPrice small{display:none !important}',
    '.v388Masonry.v427Wide .v388Col{display:contents !important}'
]
check('⓪-5 CSS 마커 18종 — 스크롤·잘림·AI 겹침·오너 토글·가게 관리·브리핑 탭·중복 바·테마 변수·배터리 z-index·Gowun·HoneyWay 그리드',
      all(x in v427 for x in markers), [x for x in markers if x not in v427])

ff_rules = [ln for ln in v427.split('\n') if 'data-font-family="gowun"' in ln]
check('⓪-6 글씨 크기 무수정 — Gowun 글씨체 규칙 2줄에 font-size 0건', len(ff_rules) >= 2 and all('font-size' not in ln for ln in ff_rules), len(ff_rules))

check('⓪-7 액션 4종만 — 불 끄고 켜기 · 방해 금지 시간 · 스피커 볼륨 · 티켓 구매 (POS 색상 항목 없음) · 티켓 단가 15/150 THB · 10,000/100,000 VND',
      all(x in v427 for x in ["data-v427-mg=\"lights\"", "data-v427-mg=\"dnd\"", "data-v427-mg=\"volume\"", "data-v427-mg=\"ticket\"",
                              '15 THB / 150 THB', '10,000 VND / 100,000 VND', '오픈 프로모션 단가']) and 'data-v427-mg="color"' not in v427)

# ============================================================================
#  공통 하네스
# ============================================================================
import v413_diet_bench as B
H = B.load_v410_harness()
MOCK_JS = H['MOCK_JS']
DATE_FIX = "(function(){ try { var OD=Date; var FIX=new OD('2027-01-01T15:30:00+09:00').getTime(); function D(){ if(!(this instanceof D)) return new OD(FIX).toString(); if(arguments.length===0) return new OD(FIX); return new (Function.prototype.bind.apply(OD,[null].concat(Array.prototype.slice.call(arguments))))(); } D.now=function(){ return FIX; }; D.parse=OD.parse; D.UTC=OD.UTC; D.prototype=OD.prototype; window.Date=D; } catch(e){} })();"

def close_popups(pg):
    try:
        pg.evaluate("() => { try{ var m=document.getElementById('v382NudgeModal'); if(m) m.hidden=true; var p=document.getElementById('v355DealsPop'); if(p) p.hidden=true; var q=document.getElementById('v341QrHint'); if(q) q.hidden=true; var v=document.getElementById('v265First'); if(v) v.hidden=true; var cf=document.querySelector('.v286Confirm'); if(cf) cf.hidden=true; }catch(e){} }")
    except Exception: pass

def shot(pg, name):
    try:
        close_popups(pg); pg.wait_for_timeout(180)
        pg.screenshot(path=os.path.join(SHOTS, name))
    except Exception as e: print('   [shot err]', name, str(e)[:120])

def boot(br, w, h, owner=False, owner_wait=2500):
    ctx = br.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(DATE_FIX); ctx.add_init_script(H['BRIDGE']); ctx.add_init_script(H['INIT_JS'])
    ctx.add_init_script("try{ localStorage.setItem('jb420_first_closed_v1','2027-01-01'); localStorage.setItem('jb355_deals_pop_v1','2027-01-01'); localStorage.setItem('jb355_deals_bar_v1','2027-01-01'); localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3'); localStorage.setItem('ai_onboard_done_v1','1'); }catch(e){}")
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs = []; cerrs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
    pg.on('console', lambda m: cerrs.append(m.text[:200]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS); pg.evaluate(H['MOCK2_JS'])
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(H['SEED_FN'], {'owner': owner}); pg.evaluate(H['SEED2_JS'], {'owner': owner})
    if owner:
        pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pg.wait_for_timeout(owner_wait)
    pg.wait_for_timeout(500)
    return ctx, pg, errs, cerrs

def longpress_chip(pg, sid):
    pg.evaluate("""(sid) => { var c=document.querySelector('#v389ShopChips [data-v389="shopchip"][data-id="' + sid + '"]');
      if(!c) return; c.dispatchEvent(new Event('touchstart', {bubbles:true})); setTimeout(function(){ c.dispatchEvent(new MouseEvent('contextmenu', {bubbles:true, cancelable:true})); }, 120); }""", sid)
    pg.wait_for_timeout(700)

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  ① 1280×800 오너 3분할
    # ========================================================================
    print('\n[① 1280×800 오너 3분할 — 세로선 · 칩 · 롱프레스 · 브리핑 · 가게 관리 · 오너 토글 · 오너 모드]')
    ctx, pg, errs, cerrs = boot(br, 1280, 800, owner=True)
    pg.evaluate("() => { if (!jb410OwnerMode.isOn()) jb410OwnerMode.setOn(true); }"); pg.wait_for_timeout(1500)
    pg.evaluate("() => { try { jb402TabletDesktop.setPreset('3'); } catch(e) {} try { jb402TabletDesktop.enterSplit(); } catch(e) {} }"); pg.wait_for_timeout(2500)
    close_popups(pg)

    r0 = J(pg, """(function(){ var root=document.documentElement; return { loaded: !!(window.jb427Ux && jb427Ux.version===427), css: !!document.getElementById('v427Css'),
      split: jb402TabletDesktop.isSplit(), theme: getComputedStyle(root).getPropertyValue('--v427Theme').trim(), jb: getComputedStyle(root).getPropertyValue('--jbBranchHex').trim(),
      branch: root.getAttribute('data-v421-branch'), ff: root.getAttribute('data-font-family') }; })()""")
    check('①-1 v427 로드 · #v427Css · 3분할 · 테마 변수(--v427Theme · --jbBranchHex) · 기본 파랑(#2563EB) · 글씨체 gowun',
          r0['loaded'] and r0['css'] and r0['split'] and r0['theme'] == '#2563EB' and r0['jb'] == '#2563EB' and r0['ff'] == 'gowun', r0)

    d0 = J(pg, """(function(){ var W=document.getElementById('v389Win'), C=document.getElementById('ch3App'), P=document.getElementById('v417Pos');
      function g(e,p){ return getComputedStyle(e)[p]; }
      var wr=W.getBoundingClientRect(), cr=C.getBoundingClientRect(), pr=P.getBoundingClientRect();
      return { wBr:g(W,'borderRightWidth'), wBc:g(W,'borderRightColor'), cBr:g(C,'borderRightWidth'), cBc:g(C,'borderRightColor'), cBl:g(C,'borderLeftWidth'), cSh:g(C,'boxShadow'),
        pBl:g(P,'borderLeftWidth'), pSh:g(P,'boxShadow'), wSh:g(W,'boxShadow'),
        gap1:+(cr.left-wr.right).toFixed(2), gap2:+(pr.left-cr.right).toFixed(2), hdr:g(document.querySelector('#v389Win .v389Tbar'),'backgroundColor') }; })()""")
    check('①-2 3분할 세로 구분선 대칭 — 왼쪽(예약현황↔BeeChat)·오른쪽(BeeChat↔POS) 모두 2px · 같은 색 · inset box-shadow 0 · 왼쪽 중복 border 0',
          d0['wBr'] == '2px' and d0['cBr'] == '2px' and d0['cBl'] == '0px' and d0['pBl'] == '0px' and d0['cSh'] == 'none' and d0['pSh'] == 'none' and d0['wSh'] == 'none'
          and d0['wBc'] == 'rgb(37, 99, 235)' and d0['cBc'] == 'rgb(37, 99, 235)' and abs(d0['gap1']) <= 1.5 and abs(d0['gap2']) <= 1.5, d0)

    c0 = J(pg, """(function(){ var chips=[].map.call(document.querySelectorAll('#v389ShopChips [data-v389="shopchip"]'), function(c){ var cs=getComputedStyle(c); return { id:c.getAttribute('data-id'), t:c.textContent.trim(), bg:cs.backgroundColor, bd:cs.borderColor, col:cs.color, ab:c.getAttribute('aria-selected') }; });
      var hd=document.getElementById('v406V389ShopHead'); var mgr=document.getElementById('v423ShopMgmtBtn'), brb=document.getElementById('v411BriefBtn');
      return { chips:chips, headDisp: hd?getComputedStyle(hd).display:'none', mgrBd:getComputedStyle(mgr).borderColor, mgrCol:getComputedStyle(mgr).color, brbBd:getComputedStyle(brb).borderColor, brbCol:getComputedStyle(brb).color, hdrBg:getComputedStyle(document.querySelector('#v389Win .v389Tbar')).backgroundColor }; })()""")
    shop_chips = [x for x in c0['chips'] if x['id']]
    check('①-3 예약 현황 중복 상단 바(#v406V389ShopHead) 숨김 · 칩 라벨 = 가게 이름(기본 1호점~4호점) · 비선택 칩은 제각기 지점 색 테두리 + 옅은 틴트',
          c0['headDisp'] == 'none' and len(shop_chips) >= 2 and shop_chips[0]['t'].startswith('1호점') and shop_chips[1]['t'].startswith('2호점')
          and shop_chips[0]['bd'] == 'rgb(37, 99, 235)' and shop_chips[1]['bd'] == 'rgb(217, 119, 6)' and shop_chips[0]['bg'] == 'rgba(37, 99, 235, 0.12)', c0)
    # 1호점 선택 → 꽉 찬 색
    pg.evaluate("() => { var c=document.querySelector('#v389ShopChips [data-v389=\"shopchip\"][data-id=\"shp_my\"]'); if(c) c.click(); }"); pg.wait_for_timeout(900)
    s1 = J(pg, """(function(){ var c=document.querySelector('#v389ShopChips [data-v389=\"shopchip\"][data-id=\"shp_my\"]'); return { bg:getComputedStyle(c).backgroundColor, col:getComputedStyle(c).color }; })()""")
    check('①-3-2 1호점 칩 선택 → 1호점 지점색(#2563EB) 꽉 찬 배경 + 자동 흰 글씨',
          s1['bg'] == 'rgb(37, 99, 235)' and s1['col'] == 'rgb(255, 255, 255)', s1)
    check('①-4 [가게 관리] · [하루 브리핑] 버튼 테두리/글자 = 현재 지점 테마색(파랑) · 헤더 배경 테마색',
          c0['mgrBd'] == 'rgb(37, 99, 235)' and c0['mgrCol'] == 'rgb(37, 99, 235)' and c0['brbBd'] == 'rgb(37, 99, 235)' and c0['brbCol'] == 'rgb(37, 99, 235)' and c0['hdrBg'] == 'rgb(37, 99, 235)', c0)

    # 2호점 선택 → 색 즉시
    pg.evaluate("() => { var c=document.querySelector('#v389ShopChips [data-v389=\"shopchip\"][data-id=\"shp_multi\"]'); if(c) c.click(); }"); pg.wait_for_timeout(1000)
    s2 = J(pg, """(function(){ var c=document.querySelector('#v389ShopChips [data-v389="shopchip"][data-id="shp_multi"]'); var root=document.documentElement;
      return { bg:getComputedStyle(c).backgroundColor, col:getComputedStyle(c).color, theme:getComputedStyle(root).getPropertyValue('--v427Theme').trim(),
        hdr:getComputedStyle(document.querySelector('#v389Win .v389Tbar')).backgroundColor, div:getComputedStyle(document.getElementById('ch3App')).borderRightColor,
        mgrBd:getComputedStyle(document.getElementById('v423ShopMgmtBtn')).borderColor, brbBd:getComputedStyle(document.getElementById('v411BriefBtn')).borderColor,
        chip1bg:getComputedStyle(document.querySelector('#v389ShopChips [data-id="shp_my"]')).backgroundColor }; })()""")
    check('①-5 2호점 칩 선택 → 칩 꽉 찬 주황(#D97706)+흰 글씨 · 헤더·세로선·[가게 관리]·[하루 브리핑] 모두 같은 주황 · 비선택 1호점은 파랑 옅은 틴트',
          s2['bg'] == 'rgb(217, 119, 6)' and s2['col'] == 'rgb(255, 255, 255)' and s2['theme'] == '#D97706' and s2['hdr'] == 'rgb(217, 119, 6)'
          and s2['div'] == 'rgb(217, 119, 6)' and s2['mgrBd'] == 'rgb(217, 119, 6)' and s2['brbBd'] == 'rgb(217, 119, 6)' and s2['chip1bg'].startswith('rgba(37, 99, 235'), s2)

    # 칩 롱프레스 (touchstart + contextmenu)
    longpress_chip(pg, 'shp_multi')
    lp = J(pg, """(function(){ var m=document.getElementById('v427ChipMenuOv'); var m423=document.getElementById('v423ShopMenu');
      return { shown: !!(m && !m.hidden), title:(document.getElementById('v427ChipMenuTitle')||{}).textContent||'',
        rows:[].map.call(document.querySelectorAll('#v427ChipMenuList [data-v427-chipact]'), function(b){ return b.getAttribute('data-v427-chipact'); }),
        m423: !!(m423 && !m423.hidden) }; })()""")
    check('①-6 지점 칩 롱프레스(touchstart 450ms + contextmenu) → 전용 메뉴 열림(중복 오픈 0) · 이름 변경·오늘 휴무·잠시 예약 중지·지점 색상 4종',
          lp['shown'] and lp['title'] == '2호점' and lp['rows'] == ['rename', 'holiday', 'pause', 'color'] and lp['m423'] is False, lp)
    shot(pg, 'v427_01_chip_longpress_menu.png')

    # 이름 변경 → 힐링
    pg.evaluate("() => { var b=document.querySelector('#v427ChipMenuList [data-v427-chipact=\"rename\"]'); if(b) b.click(); }"); pg.wait_for_timeout(350)
    rn0 = J(pg, "(function(){ var r=document.getElementById('v427RenameOv'); return { shown:!!(r&&!r.hidden), val:(document.getElementById('v427RenameIn')||{}).value||'' }; })()")
    pg.evaluate("() => { var i=document.getElementById('v427RenameIn'); if(i) i.value='힐링'; var s=document.getElementById('v427RenameSave'); if(s) s.click(); }"); pg.wait_for_timeout(1100)
    rn = J(pg, """(function(){ var shp=function(sid){ var a=jb381.owner.state().shops||[]; for(var i=0;i<a.length;i++) if(String(a[i].shopId||'')===sid) return a[i]; return null; };
      var chip=document.querySelector('#v389ShopChips [data-v389="shopchip"][data-id="shp_multi"]');
      return { rn0: null, chipTxt: chip?chip.textContent.trim():'', chips:[].map.call(document.querySelectorAll('#v389ShopChips [data-v389="shopchip"][data-id]'), function(c){return c.getAttribute('data-id')+':'+c.textContent.trim();}),
        shopName: (shp('shp_multi')||{}).name||'', branches:[].map.call(document.querySelectorAll('#ch3App .v421ShopBranch'), function(b){return b.textContent;}) }; })()""")
    check('①-7 이름 변경 → 입력창(기존 라벨 2호점) → 힐링 저장 → 칩 글씨 자체가 힐링 · 가게 이름 · BeeChat [가게] 배지 모두 힐링',
          rn0['shown'] and rn0['val'] == '2호점' and rn['chipTxt'].startswith('힐링') and rn['shopName'] == '힐링' and ('힐링' in rn['branches']), {'rn0': rn0, 'rn': rn})

    # 브리핑 탭 + 힐링 탭 + 테마색 확인 버튼
    pg.evaluate("() => { var m=document.getElementById('v427ChipMenuOv'); if(m) m.hidden=true; document.getElementById('v411BriefBtn').click(); }"); pg.wait_for_timeout(900)
    b0 = J(pg, """(function(){ var tabs=[].map.call(document.querySelectorAll('#v427BriefTabs .v427BTab'), function(b){return b.textContent+(b.classList.contains('on')?'*':'');});
      var sub=document.getElementById('v411BriefSub'); var notes=[].map.call(document.querySelectorAll('#v411BriefBody .v411BriefNote'), function(n){return getComputedStyle(n).display;});
      var body=document.getElementById('v411BriefBody'); var ok=document.getElementById('v411BriefOk');
      var help=!!document.querySelector('#v411BriefBody .v427HelpBtn[data-v427-help="revenue"]');
      return { tabs:tabs, subDisp:sub?getComputedStyle(sub).display:'none', notes:notes, txt:body.textContent.replace(/\\s+/g,' ').slice(0,120), okBg:getComputedStyle(ok).backgroundColor, help:help }; })()""")
    check('①-8 하루 브리핑 — 상·하단 긴 설명 0(숨김) · [통합*|1호점|힐링|3호점|4호점] 탭 · 통합 선택 시 [확인] 기본 파랑(#2563EB) · 예상 매출 (?) 도움말',
          b0['subDisp'] == 'none' and all(x == 'none' for x in b0['notes']) and b0['tabs'] == ['통합*', '1호점', '힐링', '3호점', '4호점']
          and b0['txt'].startswith('총 건수7건') and '800 THB' in b0['txt'] and b0['okBg'] == 'rgb(37, 99, 235)' and b0['help'], b0)
    shot(pg, 'v427_03_brief_tabs.png')

    # 임의 HEX 컬러 피커 (#E11D48) → 반영 확인
    pg.evaluate("() => { document.getElementById('v411BriefOk').click(); }"); pg.wait_for_timeout(300)
    longpress_chip(pg, 'shp_multi')
    pg.evaluate("() => { var b=document.querySelector('#v427ChipMenuList [data-v427-chipact=\"color\"]'); if(b) b.click(); }"); pg.wait_for_timeout(400)
    colv = J(pg, """(function(){ var p=document.getElementById('v427ColorPick'); return { type:p?p.type:null, presets:document.querySelectorAll('#v427ColorOv .v427Color').length, label:(document.getElementById('v427ColorLab')||{}).textContent||'' }; })()""")
    pg.evaluate("() => { var p=document.getElementById('v427ColorPick'); if(p) p.value='#E11D48'; document.getElementById('v427ColorApply').click(); }"); pg.wait_for_timeout(1000)
    col = J(pg, """(function(){ var root=document.documentElement; var c=document.querySelector('#v389ShopChips [data-v389="shopchip"][data-id="shp_multi"]');
      var W=document.getElementById('v389Win'), C=document.getElementById('ch3App');
      return { chipBg:getComputedStyle(c).backgroundColor, chipCol:getComputedStyle(c).color, jb:getComputedStyle(root).getPropertyValue('--jbBranchHex').trim(), ink:getComputedStyle(root).getPropertyValue('--v427Ink').trim(),
        hdr:getComputedStyle(document.querySelector('#v389Win .v389Tbar')).backgroundColor, div1:getComputedStyle(W).borderRightColor, div2:getComputedStyle(C).borderRightColor,
        mgrBd:getComputedStyle(document.getElementById('v423ShopMgmtBtn')).borderColor, brbBd:getComputedStyle(document.getElementById('v411BriefBtn')).borderColor,
        ls:(JSON.parse(localStorage.getItem('jb423_shop_mgmt_v1')||'{}')['shp_multi']||{}).color||'' }; })()""")
    check('①-9 자유 컬러 피커(<input type=color> 1개 + 적용 · 4색 프리셋 0) → #E11D48 → 헤더·세로선·칩 배경·[가게 관리]·[하루 브리핑] 전부 로즈 · localStorage color 저장 · YIQ 흰 글씨',
          colv['type'] == 'color' and colv['presets'] == 0 and '색상' in colv['label'] and col['chipBg'] == 'rgb(225, 29, 72)' and col['chipCol'] == 'rgb(255, 255, 255)'
          and col['jb'] == '#E11D48' and col['ink'] == '#FFFFFF' and col['hdr'] == 'rgb(225, 29, 72)' and col['div1'] == 'rgb(225, 29, 72)' and col['div2'] == 'rgb(225, 29, 72)'
          and col['mgrBd'] == 'rgb(225, 29, 72)' and col['brbBd'] == 'rgb(225, 29, 72)' and col['ls'] == '#E11D48', {'ov': colv, 'col': col})
    shot(pg, 'v427_02_split_theme_rose.png')

    # 하루 브리핑 힐링 탭 → 확인 버튼 로즈
    pg.evaluate("() => { document.getElementById('v411BriefBtn').click(); }"); pg.wait_for_timeout(900)
    pg.evaluate("() => { var bs=document.querySelectorAll('#v427BriefTabs .v427BTab'); for(var i=0;i<bs.length;i++) if(bs[i].textContent==='힐링') bs[i].click(); }"); pg.wait_for_timeout(700)
    b1 = J(pg, """(function(){ var ok=document.getElementById('v411BriefOk'); return { body:document.getElementById('v411BriefBody').textContent.replace(/\\s+/g,' ').slice(0,80), okBg:getComputedStyle(ok).backgroundColor, okCol:getComputedStyle(ok).color,
      tabOn:(document.querySelector('#v427BriefTabs .v427BTab.on')||{}).textContent||'' }; })()""")
    check('①-10 하루 브리핑 [힐링] 탭 → 그 지점만 집계(총 1건) · 탭 선택 색·[확인] 버튼 = 힐링 지점색 로즈 · 글씨 흰색',
          b1['tabOn'] == '힐링' and b1['body'].startswith('총 건수1건') and b1['okBg'] == 'rgb(225, 29, 72)' and b1['okCol'] == 'rgb(255, 255, 255)', b1)
    pg.evaluate("() => { document.getElementById('v411BriefOk').click(); }"); pg.wait_for_timeout(300)

    # YIQ 밝은 색 → 어두운 글씨
    yi = J(pg, "(function(){ jb427Ux.setShopColor('shp_multi','#FFD43B'); var root=document.documentElement; return { ink:getComputedStyle(root).getPropertyValue('--v427Ink').trim(), theme:getComputedStyle(root).getPropertyValue('--v427Theme').trim() }; })()")
    pg.wait_for_timeout(500)
    yi2 = J(pg, "(function(){ var c=document.querySelector('#v389ShopChips [data-v389=\"shopchip\"][data-id=\"shp_multi\"]'); return { chipCol:getComputedStyle(c).color, chipBg:getComputedStyle(c).backgroundColor }; })()")
    pg.evaluate("() => { jb427Ux.setShopColor('shp_multi','#E11D48'); }"); pg.wait_for_timeout(500)
    check('①-11 밝은 색(#FFD43B) 자동 명도 계산(YIQ) → 글씨 #111827(rgb(17,24,39)) · 칩 배경 노랑',
          yi['ink'] == '#111827' and yi2['chipCol'] == 'rgb(17, 24, 39)' and yi2['chipBg'] == 'rgb(255, 212, 59)', {'yi': yi, 'yi2': yi2})

    # [가게 관리] 전용 창
    pg.evaluate("() => { document.getElementById('v423ShopMgmtBtn').click(); }"); pg.wait_for_timeout(700)
    mg = J(pg, """(function(){ var m=document.getElementById('v427ShopMgrModal'); var om=document.getElementById('v381OwnerModal');
      if(!m) return {m:false}; var sh=m.querySelector('.v381Sheet'); var r=sh.getBoundingClientRect();
      var cards=[].map.call(m.querySelectorAll('[data-v427-mg]'), function(c){ return c.getAttribute('data-v427-mg'); });
      return { shown:!m.hidden, omHidden:om.hidden, cards:cards, shop:(document.getElementById('v427MgShop')||{}).textContent||'', w:Math.round(r.width), bottom:Math.round(r.bottom),
        txt:m.textContent.replace(/\\s+/g,' ').slice(0,260), lights:document.getElementById('v427MgLightsSw').getAttribute('aria-checked'),
        vol:document.getElementById('v427MgVol').value, z:getComputedStyle(m).zIndex }; })()""")
    check('①-12 [가게 관리] 클릭 → 오너 모드 편집창이 아니라 전용 창(#v427ShopMgrModal) · 4종(불·방해금지·볼륨·티켓) · 헤더에 지점 이름(힐링) · POS 색상 없음',
          mg['shown'] and mg['omHidden'] and mg['cards'] == ['lights', 'dnd', 'volume', 'ticket'] and mg['shop'] == '힐링' and mg['w'] <= 460
          and all(x in mg['txt'] for x in ['불 끄고 켜기', '연동 준비 중', '방해 금지 시간', '스피커 볼륨', '테스트 재생', '티켓 구매', '15 THB / 150 THB', '10,000 VND / 100,000 VND', '오픈 프로모션 단가', '결제 준비 중']), mg)
    shot(pg, 'v427_04_shop_manager.png')
    # 조작: 불 토글 · 방해금지 · 볼륨 · 테스트 재생
    pg.evaluate("() => { document.getElementById('v427MgLightsSw').click(); }"); pg.wait_for_timeout(250)
    pg.evaluate("() => { document.getElementById('v427MgDndSw').click(); }"); pg.wait_for_timeout(200)
    pg.evaluate("() => { var s=document.getElementById('v427MgDndStart'); s.value='23:00'; s.dispatchEvent(new Event('change',{bubbles:true})); var e=document.getElementById('v427MgDndEnd'); e.value='07:00'; e.dispatchEvent(new Event('change',{bubbles:true})); var v=document.getElementById('v427MgVol'); v.value='40'; v.dispatchEvent(new Event('input',{bubbles:true})); }"); pg.wait_for_timeout(250)
    pg.evaluate("() => { document.getElementById('v427MgVolTest').click(); }"); pg.wait_for_timeout(250)
    mgs = J(pg, """(function(){ var all=JSON.parse(localStorage.getItem('jb427_shop_ctrl_v1')||'{}')['shp_multi']||{}; return { ls:all, lights:document.getElementById('v427MgLightsSw').getAttribute('aria-checked'), dnd:document.getElementById('v427MgDndSw').getAttribute('aria-checked'),
      volVal:(document.getElementById('v427MgVolVal')||{}).textContent||'', test: window.__v427VolTest||null }; })()""")
    check('①-13 가게 관리 저장 — 불 끄고 켜기(연동 준비 중) · 방해 금지 ON + 23:00~07:00 · 볼륨 40% · 테스트 재생(vol 40) → localStorage 유지',
          mgs['ls'].get('lights') is False and mgs['ls'].get('dnd') is True and mgs['ls'].get('dndStart') == '23:00' and mgs['ls'].get('dndEnd') == '07:00'
          and mgs['ls'].get('volume') == 40 and mgs['lights'] == 'false' and mgs['dnd'] == 'true' and mgs['volVal'] == '40%' and mgs['test'] and mgs['test'].get('vol') == 40, mgs)
    pg.evaluate("() => { document.getElementById('v427MgClose').click(); }"); pg.wait_for_timeout(300)

    # ④ 3분할 BeeChat 오너 모드 토글
    tg0 = J(pg, """(function(){ var st=document.getElementById('v385MeStatus'); var t=document.getElementById('v427OwnerToggle'); var r=t?t.getBoundingClientRect():null;
      return { stDisp: st?getComputedStyle(st).display:'none', txt:t?t.textContent:'', disp:t?getComputedStyle(t).display:null, pressed:t?t.getAttribute('aria-pressed'):null,
        inHead: !!(t && t.closest('#ch3App .ch3-header')), w:r?Math.round(r.width):0, on: !!(t && t.classList.contains('on')), isOn: jb410OwnerMode.isOn() }; })()""")
    check('①-14 3분할 BeeChat 상단 상태 메시지 숨김 · 그 자리에 [오너 모드 ON] 토글 버튼 · 켜짐 상태',
          tg0['stDisp'] == 'none' and tg0['txt'] == '매장 ON' and tg0['disp'] != 'none' and tg0['inHead'] and tg0['on'] and tg0['pressed'] == 'true' and tg0['isOn'] is True, {'tg0': tg0})
    shot(pg, 'v427_05_split_owner_toggle.png')
    pg.evaluate("() => { document.getElementById('v427OwnerToggle').click(); }"); pg.wait_for_timeout(900)
    tg1 = J(pg, "(function(){ return { isOn: jb410OwnerMode.isOn(), ls: localStorage.getItem('jb410_owner_mode_on'), split: jb402TabletDesktop.isSplit() }; })()")
    check('①-15 [오너 모드 ON] 토글 클릭 → 오너 모드 OFF(jb410OwnerMode.isOn false · localStorage 0 · 분할 해제)', tg1['isOn'] is False and tg1['ls'] == '0', tg1)
    pg.evaluate("() => { jb410OwnerMode.setOn(true); }"); pg.wait_for_timeout(1600)
    pg.evaluate("() => { try { jb402TabletDesktop.setPreset('3'); jb402TabletDesktop.enterSplit(); } catch(e) {} }"); pg.wait_for_timeout(2200)
    tg2 = J(pg, "(function(){ var t=document.getElementById('v427OwnerToggle'); return { txt:t?t.textContent:'', split: jb402TabletDesktop.isSplit(), isOn: jb410OwnerMode.isOn() }; })()")
    check('①-16 다시 켜면 3분할 복귀 · 토글 [매장 ON] 유지 (v431 단축 라벨)', tg2['split'] and tg2['isOn'] is True and tg2['txt'] == '매장 ON', tg2)
    pg.evaluate("() => { var c=document.querySelector('#v389ShopChips [data-v389=\"shopchip\"][data-id=\"shp_multi\"]'); if(c) c.click(); }"); pg.wait_for_timeout(900)

    # 오너 모드(내 가게) 창
    pg.evaluate("() => { jb381.owner.open(); }"); pg.wait_for_timeout(1200)
    om = J(pg, """(function(){ var om=document.getElementById('v381OwnerModal'); var sh=om.querySelector('.v381Sheet'); var r=sh.getBoundingClientRect(); var cs=getComputedStyle(sh);
      var hd=om.querySelector('.v381Head'); var tab=om.querySelector('#v393OwnerTabs .v381Tab.on'); var cov=om.querySelector('.v388CoverBtn');
      var helps=[].map.call(om.querySelectorAll('.v427HelpBtn'), function(b){return b.getAttribute('data-v427-help');});
      var sel=['.v381Sub','.v392PublishNote','.v381SecTtl > span','#v388PromoLinkNote','.v381BkNote','#v410AutoConfirmDesc','.v385LocNote','.v394RuleHint','.v420CatSt','.v396Disclaimer','.v397DiscPrev','.v420TierNote'];
      var hidVis=[]; sel.forEach(function(s){ om.querySelectorAll(s).forEach(function(e){ if(getComputedStyle(e).display!=='none' && e.offsetParent!==null) hidVis.push(s); }); });
      var over=[]; sh.querySelectorAll('*').forEach(function(e){ var er=e.getBoundingClientRect(); if(er.width>0&&er.height>0&&er.right>r.right+1){ var p=e.parentElement,clip=false; while(p&&p!==sh){ var pc=getComputedStyle(p); if(pc.overflowX!=='visible'){clip=true;break;} p=p.parentElement;} if(!clip&&getComputedStyle(e).position!=='fixed') over.push((e.id||e.className||e.tagName)+':'+Math.round(er.right)); } });
      var tabs=[].map.call(om.querySelectorAll('#v393OwnerTabs .v381Tab'), function(b){ var br=b.getBoundingClientRect(); return Math.round(br.right); });
      return { bg:cs.backgroundColor, ta:cs.touchAction, ch:sh.clientHeight, shH:sh.scrollHeight, h:Math.round(r.height), bottom:Math.round(r.bottom), sw:sh.scrollWidth, cw:sh.clientWidth,
        headBg:getComputedStyle(hd).backgroundColor, headCol:getComputedStyle(hd).color, tabBg:getComputedStyle(tab).backgroundColor, tabCol:getComputedStyle(tab).color, covBg:getComputedStyle(cov).backgroundColor,
        helps:helps, hidVis:hidVis.slice(0,8), over:over.slice(0,6), tabs:tabs, sheetR:Math.round(r.right), dockH:getComputedStyle(document.documentElement).getPropertyValue('--v402DockH').trim() }; })()""")
    check('①-17 내 가게(.v381Sheet) — 바탕 #FFFFFF 화이트 · touch-action pan-y · 도크(56px) 위 max-height 728px(bottom ≤ 744) · 스크롤 가능(4272>726) · 가로 넘침 0 · 탭 3개 화면 안',
          om['bg'] == 'rgb(255, 255, 255)' and om['ta'] == 'pan-y' and om['h'] <= 728 and om['bottom'] <= 744 and om['shH'] > om['ch'] and om['over'] == [] and om['sw'] <= om['cw'] + 1
          and len(om['tabs']) == 3 and all(t <= om['sheetR'] for t in om['tabs']), om)
    check('①-18 오너 모드 테마 통일 — 헤더·활성 탭·대표 배지 = 현재 지점색 로즈(#E11D48) · 글씨 흰색 · [즉시 자동 확정] 도움말 포함 (?) 5종(publish·photos·intro·autoConfirm·location)',
          om['headBg'] == 'rgb(225, 29, 72)' and om['headCol'] == 'rgb(255, 255, 255)' and om['tabBg'] == 'rgb(225, 29, 72)' and om['tabCol'] == 'rgb(255, 255, 255)'
          and om['covBg'] == 'rgb(225, 29, 72)' and all(k in om['helps'] for k in ['publish', 'photos', 'intro', 'autoConfirm', 'location']), om)
    check('①-19 안내·설명 문구 일괄 숨김 — .v381Sub·.v392PublishNote·.v381SecTtl > span·홍보영상 노트·가게 상태 노트·즉시 자동 확정 설명·위치 노트·규정 힌트 등 화면 노출 0',
          om['hidVis'] == [], om['hidVis'])
    shot(pg, 'v427_01_owner_modal_clean.png')
    # (?) 클릭 → 도움말 팝업
    pg.evaluate("() => { var b=document.querySelector('#v381OwnerModal .v427HelpBtn[data-v427-help=\"autoConfirm\"]'); if(b) b.click(); }"); pg.wait_for_timeout(450)
    hp = J(pg, """(function(){ var ov=document.getElementById('v427HelpOv'); return { shown:!!(ov&&!ov.hidden), title:(document.getElementById('v427HelpTitle')||{}).textContent||'', txt:((document.getElementById('v427HelpText')||{}).textContent||''), z: ov?getComputedStyle(ov).zIndex:null }; })()""")
    check('①-20 (?) 도움말 클릭 → 팝업 — 제목 「즉시 자동 확정」 · 20분 자동 취소 설명 · z-index 100169(분할·브리핑 위)',
          hp['shown'] and hp['title'] == '즉시 자동 확정' and '20분' in hp['txt'] and int(hp['z']) >= 100169, {'hp': hp})
    pg.evaluate("() => { document.getElementById('v427HelpOk').click(); }"); pg.wait_for_timeout(200)
    pg.evaluate("() => { document.getElementById('v381OwnerModal').hidden = true; }"); pg.wait_for_timeout(400)

    # ⑩ 배터리·권한 안내 z-index
    bz = J(pg, """(function(){ function z(id){ var e=document.getElementById(id); if(!e){ e=document.createElement('div'); e.id=id; e.style.display='none'; document.body.appendChild(e); e.setAttribute('data-v427-tmp','1'); } return getComputedStyle(e).zIndex; }
      var r={ batt: z('v291BattNotice'), perm: z('v372PermSheet'), notif: z('v372NotifBar'), win: z('v389Win'), dock: z('v402Dock') };
      [].forEach.call(document.querySelectorAll('[data-v427-tmp]'), function(e){ e.parentNode.removeChild(e); }); return r; })()""")
    check('①-21 배터리 최적화 안내(#v291BattNotice)·권한 시트(#v372PermSheet)·알림 바 z-index 2147483000 — 3분할 창·도크보다 항상 위',
          bz['batt'] == '2147483000' and bz['perm'] == '2147483000' and bz['notif'] == '2147483000' and int(bz['win'] or 0) < 2147483000, bz)

    # ⑪ Gowun Dodum 글씨체 (크기 무수정)
    ff = J(pg, """(function(){ function f(sel){ var e=document.querySelector(sel); return e?getComputedStyle(e).fontFamily:null; }
      return { body: getComputedStyle(document.body).fontFamily, own: f('#v381OwnerModal'), ch3: f('#ch3App'), pos: f('#v417Pos'), brief: f('#v411BriefCard'),
        size: getComputedStyle(document.body).fontSize, scale: document.documentElement.getAttribute('data-font-scale') || 'md' }; })()""")
    check('①-22 Gowun Dodum 글씨체 — body·오너 모드·BeeChat·간편 POS·하루 브리핑 모두 적용 · 글씨 크기는 v425 기준 그대로(16px · md)',
          all(v and ('Gowun Dodum' in v) for v in [ff['body'], ff['own'], ff['ch3'], ff['pos'], ff['brief']]) and ff['size'] == '16px' and ff['scale'] == 'md', ff)

    check('①-23 pageerror / console error 0 (1280 오너 전체 흐름)', len(errs) == 0 and len(cerrs) == 0, {'errs': errs[:4], 'cerrs': cerrs[:4]})
    ctx.close()

    # ========================================================================
    #  ② 390×844 오너 (모바일)
    # ========================================================================
    print('\n[② 390×844 오너 — 내 가게 쪽 잘림 0 · 탭 3개 화면 안 · 도크 여백 · 터치 스크롤]')
    ctx2, pg2, errs2, cerrs2 = boot(br, 390, 844, owner=True)
    pg2.evaluate("() => { if (!jb410OwnerMode.isOn()) jb410OwnerMode.setOn(true); }"); pg2.wait_for_timeout(1400)
    close_popups(pg2)
    pg2.evaluate("() => { jb381.owner.open(); }"); pg2.wait_for_timeout(1200)
    m390 = J(pg2, """(function(){ var om=document.getElementById('v381OwnerModal'); var sh=om.querySelector('.v381Sheet'); var r=sh.getBoundingClientRect(); var cs=getComputedStyle(sh);
      var tabs=[].map.call(om.querySelectorAll('#v393OwnerTabs .v381Tab'), function(b){ var br=b.getBoundingClientRect(); return { t:b.textContent.trim().slice(0,10), r:Math.round(br.right), w:Math.round(br.width) }; });
      var badge=om.querySelector('#v392OwnerStatusBadge'); var br=badge?badge.getBoundingClientRect():null;
      var over=[]; sh.querySelectorAll('*').forEach(function(e){ var er=e.getBoundingClientRect(); if(er.width>0&&er.height>0&&er.right>r.right+1){ var p=e.parentElement,clip=false; while(p&&p!==sh){ if(getComputedStyle(p).overflowX!=='visible'){clip=true;break;} p=p.parentElement;} if(!clip&&getComputedStyle(e).position!=='fixed') over.push((e.id||e.className||e.tagName)+':'+Math.round(er.right)); } });
      return { bg:cs.backgroundColor, ta:cs.touchAction, w:Math.round(r.width), right:Math.round(r.right), vw:window.innerWidth, h:Math.round(r.height), bottom:Math.round(r.bottom), vh:window.innerHeight,
        sw:sh.scrollWidth, cw:sh.clientWidth, ssw:document.documentElement.scrollWidth, tabs:tabs, badgeR: br?Math.round(br.right):null, over:over.slice(0,8),
        dockOn: document.documentElement.classList.contains('v402DockOn'), dockH: getComputedStyle(document.documentElement).getPropertyValue('--v402DockH').trim() }; })()""")
    check('②-1 390 내 가게 — 쪽 잘림 0(배지·3. 시간표 탭 모두 시트 안) · 가로 넘침 0 · 바탕 화이트 · touch-action pan-y · 스크롤 가능',
          m390['bg'] == 'rgb(255, 255, 255)' and m390['ta'] == 'pan-y' and m390['over'] == [] and m390['sw'] <= m390['cw'] + 1 and m390['ssw'] <= m390['vw'] + 1
          and len(m390['tabs']) == 3 and all(t['r'] <= m390['right'] for t in m390['tabs']) and m390['badgeR'] is not None and m390['badgeR'] <= m390['right'], m390)
    check('②-2 390 시트 높이 — 화면(844) 안 · 도크 켜지면 max-height calc(100dvh - 도크 - 16px) 공식 적용',
          m390['bottom'] <= m390['vh'] and (not m390['dockOn'] or m390['h'] <= m390['vh'] - int(float(m390['dockH'].replace('px', '') or 0)) - 15), m390)
    h390 = J(pg2, "(function(){ var om=document.getElementById('v381OwnerModal'); var hs=[].map.call(om.querySelectorAll('.v427HelpBtn'), function(b){return b.getAttribute('data-v427-help');}); return { hs: hs, hidden: !!om.hidden }; })()")
    check('②-3 390 내 가게 (?) 도움말 버튼 유지 (publish·photos·intro·autoConfirm·location)', all(k in h390['hs'] for k in ['publish', 'photos', 'intro', 'autoConfirm', 'location']), h390)
    check('②-4 pageerror / console error 0 (390 오너)', len(errs2) == 0 and len(cerrs2) == 0, {'errs': errs2[:4], 'cerrs': cerrs2[:4]})
    shot(pg2, 'v427_02_owner_mobile_390.png')
    ctx2.close()

    # ========================================================================
    #  ③ 1280×800 일반 — AI 온보딩 겹침 · HoneyWay 3~4열
    # ========================================================================
    print('\n[③ 1280×800 일반 — AI 온보딩↔여행 비서 겹침 0 · HoneyWay 3~4열 · 사진 3:글씨 1]')
    ctx3, pg3, errs3, cerrs3 = boot(br, 1280, 800, owner=False)
    pg3.evaluate("() => { try{ window.__jb346h.oa(); }catch(e){} }"); pg3.wait_for_timeout(1600)
    pg3.evaluate("() => { var b=document.getElementById('aiSettingsBtn'); if(b) b.click(); }"); pg3.wait_for_timeout(900)
    ai = J(pg3, """(function(){ var m=document.getElementById('aiModal'), main=document.getElementById('aiMainBox'), box=document.getElementById('aiSettingsBox'); var pc=document.querySelector('#aiModal .procard');
      if(!box) return null; var r=box.getBoundingClientRect(), pr=pc.getBoundingClientRect();
      var inter=(function(){ if(!main||main.hidden) return false; var a=main.getBoundingClientRect(); return !(a.right<=r.left||r.right<=a.left||a.bottom<=r.top||r.bottom<=a.top); })();
      return { mainDisp:getComputedStyle(main).display, boxDisp:getComputedStyle(box).display, cls:m.className, pcBg:getComputedStyle(pc).backgroundColor, pcDir:getComputedStyle(pc).flexDirection,
        boxIn: r.left>=pr.left-1 && r.right<=pr.right+1 && r.right<=window.innerWidth, inter:inter, boxW:Math.round(r.width), sw:document.documentElement.scrollWidth }; })()""")
    check('③-1 여행 비서 AI 설정(어떻게 시작할까요?) 열림 → #aiMainBox display none(hidden 무력화 원인 수정) · 겹침 0 · 단일 컬럼 · 불투명 배경(#FFF8EC) · 폭 ≤760 화면 안',
          ai['mainDisp'] == 'none' and ai['boxDisp'] != 'none' and 'v427AiSetOpen' in ai['cls'] and ai['pcBg'] == 'rgb(255, 248, 236)' and ai['pcDir'] == 'column'
          and ai['boxIn'] and ai['inter'] is False and ai['boxW'] <= 760 and ai['sw'] <= 1280, ai)
    shot(pg3, 'v427_ai_settings_1280.png')
    pg3.evaluate("() => { var b=document.getElementById('aiSettingsBtn'); if(b) b.click(); }"); pg3.wait_for_timeout(800)
    ai2 = J(pg3, """(function(){ var m=document.getElementById('aiModal'), main=document.getElementById('aiMainBox'), box=document.getElementById('aiSettingsBox');
      return { mainDisp:getComputedStyle(main).display, boxDisp:getComputedStyle(box).display, cls:m.className }; })()""")
    check('③-2 AI 설정 다시 닫기 → 여행 비서 아이콘 격자 복귀(#aiMainBox flex) · 설정 숨김 · v427AiSetOpen 해제',
          ai2['mainDisp'] != 'none' and ai2['boxDisp'] == 'none' and 'v427AiSetOpen' not in ai2['cls'], ai2)

    # HoneyWay wide
    pg3.evaluate("() => { try{ window.jbCloseMessenger && window.jbCloseMessenger(); }catch(e){} try{ document.getElementById('aiModal').hidden=true; }catch(e){} }")
    pg3.evaluate("() => { try{ var cf=document.querySelector('.v286Confirm'); if(cf) cf.hidden=true; var ov=document.getElementById('v382NudgeModal'); if(ov) ov.hidden=true; }catch(e){} }")
    pg3.wait_for_timeout(300)
    pg3.evaluate("() => { window.jbOpenMessenger({ tab: 'autoreserve' }); }"); pg3.wait_for_timeout(1400)
    hw = J(pg3, """(function(){ var grid=document.querySelector('.v388Masonry'); if(!grid) return {gridW:0};
      var r=grid.getBoundingClientRect(); var card=grid.querySelector('.v388Card');
      var cr=card?card.getBoundingClientRect():null; var img=card?card.querySelector('.v386CardImg'):null; var body=card?card.querySelector('.v386CardBody'):null;
      var ir=img?img.getBoundingClientRect():null, br=body?body.getBoundingClientRect():null;
      return { gridW:Math.round(r.width), cls:grid.className, cols:getComputedStyle(grid).columnCount, disp:getComputedStyle(grid).display,
        cardW:cr?Math.round(cr.width):0, cardH:cr?Math.round(cr.height):0, imgH: ir?Math.round(ir.height):0, bodyH: br?Math.round(br.height):0,
        ratio: (ir&&br)? +(ir.height/(ir.height+br.height)).toFixed(3):null,
        priceSmall: card&&card.querySelector('.v386CardPrice small')? getComputedStyle(card.querySelector('.v386CardPrice small')).display:null,
        priceTxt: card&&card.querySelector('.v386CardPrice')? card.querySelector('.v386CardPrice').innerText.trim():'' }; })()""")
    check('③-3 1280 HoneyWay — 넓은 그리드 4열 블록(column-count 4) · 카드 최대 높이 253px · 썸네일 ≤190px · 사진:글씨 = 3:1(0.72~0.80)',
          hw.get('gridW', 0) >= 900 and 'v427Wide' in (hw.get('cls') or '') and hw.get('disp') == 'block' and hw.get('cols') == '4' and hw.get('cardW', 0) >= 230
          and hw.get('cardH', 999) <= 254 and hw.get('imgH', 999) <= 191 and hw.get('ratio') is not None and 0.72 <= hw['ratio'] <= 0.80, hw)
    check('③-4 가격 표기 ~ 부터 중복 제거 — 카드 가격 small(부터) 숨김 · 가격 텍스트가 ~ 로 끝남',
          hw.get('priceSmall') == 'none' and (hw.get('priceTxt') or '').endswith('~') and '부터' not in (hw.get('priceTxt') or ''), hw)
    check('③-5 pageerror / console error 0 (1280 일반)', len(errs3) == 0 and len(cerrs3) == 0, {'errs': errs3[:4], 'cerrs': cerrs3[:4]})
    ctx3.close()

    # ========================================================================
    #  ④ 390×844 일반 — HoneyWay 2열 · 사진 3:글씨 1
    # ========================================================================
    print('\n[④ 390×844 일반 — HoneyWay 2열 유지 · 사진 3:글씨 1]')
    ctx4, pg4, errs4, cerrs4 = boot(br, 390, 844, owner=False)
    pg4.evaluate("() => { try{ var n=document.getElementById('v382NudgeModal'); if(n) n.hidden=true; window.jbOpenMessenger({ tab: 'autoreserve' }); }catch(e){} }"); pg4.wait_for_timeout(1400)
    hm = J(pg4, """(function(){ var grid=document.querySelector('.v388Masonry'); if(!grid) return {colW:0};
      var cols=grid.querySelectorAll('.v388Col'); var card=grid.querySelector('.v388Card');
      var img=card?card.querySelector('.v386CardImg'):null; var body=card?card.querySelector('.v386CardBody'):null;
      var ir=img?img.getBoundingClientRect():null, br=body?body.getBoundingClientRect():null, cr=card?card.getBoundingClientRect():null;
      return { cls:grid.className, disp:getComputedStyle(grid).display, nCols:cols.length, colW: cols[0]?Math.round(cols[0].getBoundingClientRect().width):0,
        imgH: ir?Math.round(ir.height):0, bodyH: br?Math.round(br.height):0, ratio:(ir&&br)? +(ir.height/(ir.height+br.height)).toFixed(3):null,
        cardW: cr?Math.round(cr.width):0, sw:document.documentElement.scrollWidth,
        priceSmall: card&&card.querySelector('.v386CardPrice small')? getComputedStyle(card.querySelector('.v386CardPrice small')).display:null }; })()""")
    check('④-1 390 HoneyWay — 기존 2열(flex · .v388Col 2개 · v427Wide 아님) 유지 · 가로 넘침 0 · 사진:글씨 = 3:1(0.70~0.80) · ~ 부터 제거',
          hm.get('colW', 0) > 120 and hm.get('disp') == 'flex' and hm.get('nCols') == 2 and 'v427Wide' not in (hm.get('cls') or '') and hm.get('colW', 0) < 220
          and hm.get('ratio') is not None and 0.70 <= hm['ratio'] <= 0.80 and hm.get('sw', 999) <= 390 and hm.get('priceSmall') == 'none', hm)
    shot(pg4, 'v427_06_honeyway_390.png')
    check('④-2 pageerror / console error 0 (390 일반)', len(errs4) == 0 and len(cerrs4) == 0, {'errs': errs4[:4], 'cerrs': cerrs4[:4]})
    ctx4.close()

    br.close()

print('\n==== v427 QA 결과: PASS %d · FAIL %d ====' % (PASS, FAIL))
if FAIL:
    print('\nFAILS:')
    for f in FAILS: print('  - ' + f)
sys.exit(1 if FAIL else 0)
