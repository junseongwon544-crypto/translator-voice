#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v428 QA — 식당·카페 오너 플랫폼 (June bee · 브랜치 wip-v428-restaurant · origin/main 기준)
  ⓪ 정적 — modules/v428-restaurant.js ES5 · v347-gems v428-loader 1블록 · 루트↔android 미러 SHA · 7개 국어 기본 라벨
     · CSS 마커(화이트·Gowun Dodum·전역 font-size 무변경) · 기존 모듈 0줄 수정(git diff) · localStorage jb428_rest_v1
  ① 1280×800 오너(식당·카페 업종 지점)
     - 간편 POS [식당] 런처 · 테이블 선택 바 · 옵션 시트 추가금 자동 합산(라지 +150 · 치즈 +50 · 떡 +40)
     - 홀·테이블 맵: 구역(홀/테라스/룸)+구역 추가 · 테이블 추가 · 롱프레스 이름 변경/정원/삭제
     - 상태 4종: 빈 자리(화이트) · 이용 중(테마색) · 예약석(앰버) · 정리 중(그레이)
     - 자리 이동 / 합석(주문·메모 자동 합산) · 주방 접수
     - 주방 조리 상태 보드: 접수→조리 중→서빙 완료 · 경과 시간 · 예약/워크인/포장 배지 · 포장 접수
     - QR 주문: 테이블 번호 선택 · shopId+tableNo 주문 URL 문자열
  ② 390×844 오너(모바일)
     - 오버레이 화면 안 · 손님용 테이블 QR 주문 미리보기: 7개 국어 즉시 전환 · 옵션 선택 · 장바구니 담기
     - 주문하기 → 카운터 주방 큐 즉시 반영(티켓 · 접수 · 테이블 이용 중)
  ③ 대표 캡처 4장 (work/v428-shots)
Run: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v428_restaurant_qa_bundle.py
"""
import hashlib, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
ALERTS = os.path.join(ROOT, 'modules', 'alerts')
SHOTS = '/workspace/work/v428-shots'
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
def J(pg, js): return json.loads(pg.evaluate("() => JSON.stringify(" + js + ")"))
def _git(*args): return subprocess.run(['git', '-C', ROOT] + list(args), capture_output=True, text=True, timeout=30).stdout.strip()

L7 = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
BASE = 'origin/main'

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — ES5 · 로더 1블록 · 미러 SHA · 7개 국어 · CSS 마커 · 기존 모듈 무수정]')
v428 = rd(os.path.join(ROOT, 'modules/v428-restaurant.js'))
gems = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
html = rd(INDEX)

check('⓪-1 v428-restaurant.js 신규 독립 모듈 · v347-gems.js 맨 끝 v428-loader 1블록 · index.html 무수정(v428 포함 0)',
      "var files = ['v428-restaurant.js'];" in gems and 'v428Loader' in gems and "setAttribute('data-v428-mod', files[i])" in gems
      and 'v428-restaurant.js' not in html and 'window.jb428Rest =' in v428 and "var VERSION = 428;" in v428)

bad_es5 = []
try:
    import esprima
    for f in ['modules/v428-restaurant.js', 'modules/v347-gems.js']:
        try: esprima.parseScript(rd(os.path.join(ROOT, f)))
        except Exception as e: bad_es5.append(f + ':' + str(e)[:90])
except ImportError:
    bad_es5.append('esprima missing')
check('⓪-2 esprima ES5 — v428-restaurant.js · v347-gems.js 파싱 통과', not bad_es5, bad_es5[:3])

mirror_bad = []
for rel in ['index.html', 'privacy.html', 'manifest.json', 'icon-192.png', 'icon-512.png']:
    a = os.path.join(ROOT, rel); b = os.path.join(ASSETS, rel)
    if not (os.path.exists(a) and os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append(rel)
for f in sorted(os.listdir(os.path.join(ROOT, 'modules'))):
    if not f.endswith('.js'): continue
    a = os.path.join(ROOT, 'modules', f); b = os.path.join(ASSETS, 'modules', f)
    if not (os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append('modules/' + f)
check('⓪-3 루트 ↔ android assets 미러 SHA-256 일치 — v428-restaurant.js · v347-gems.js 포함 0개 불일치', not mirror_bad, mirror_bad[:5])

t_start = v428.find('var T = {'); t_end = v428.find('function lang()')
tblock = v428[t_start:t_end]
miss_t = []; tkeys = 0
for m in re.finditer(r'(\w+):\s*\{([^{}]*)\}', tblock):
    key = m.group(1); body = m.group(2)
    if not re.search(r"ko:\s*'", body): continue
    tkeys += 1
    for lg in L7:
        if not re.search(r'\b' + lg + r":\s*'", body): miss_t.append(key + '.' + lg)
check('⓪-4 7개 국어 기본 라벨 딕셔너리 — T %d개 키 전부 ko/en/ja/zh/th/vi/es 7개 언어 보유' % tkeys,
      tkeys >= 60 and not miss_t, {'keys': tkeys, 'miss': miss_t[:8]})

check('⓪-5 CSS 마커 — 화이트 배경(#FFFFFF) · Gowun Dodum · 전역 font-size 무변경 · 상태 4색 · z-index · localStorage 키',
      all(x in v428 for x in ['#v428Rest', '#v428OptSheet', '#v428Cust', '#v428PosBar', 'id="v428Kitchen"', "Gowun Dodum", '#F59E0B', '#E2E8F0',
                              '#2563EB', "var LS = 'jb428_rest_v1'", 'html[data-theme="dark"] .v428Card', 'background:#FFFFFF'])
      and 'html{font-size' not in v428 and 'body{font-size' not in v428 and ':root{font-size' not in v428)

changed = [x for x in _git('diff', '--name-only', BASE).split('\n') if x.strip()]
must_changed = {'modules/v347-gems.js', 'android/app/src/main/assets/modules/v347-gems.js'}
allowed_changed = must_changed | {'modules/v428-restaurant.js', 'android/app/src/main/assets/modules/v428-restaurant.js', 'tests/v428_restaurant_qa_bundle.py'}
forbidden = ['modules/v417-ux.js', 'modules/v420-ux.js', 'modules/v421-ux.js', 'modules/v423-ux.js', 'modules/v424-core.js', 'index.html']
# v431 통합 머지 — 변경 범위에 v427~v431 통합 산출물(신규 모듈·테스트·버전·공지·MainActivity)을 허용한다.
allowed_changed |= {
    'modules/v427-ux.js', 'modules/v429-hotel.js', 'modules/v430-tour.js', 'modules/v431-polish.js', 'modules/notices.js', 'modules/v389-owner-window.js',
    'android/app/src/main/assets/modules/v427-ux.js', 'android/app/src/main/assets/modules/v429-hotel.js', 'android/app/src/main/assets/modules/v430-tour.js',
    'android/app/src/main/assets/modules/v431-polish.js', 'android/app/src/main/assets/modules/notices.js', 'android/app/src/main/assets/modules/v389-owner-window.js',
    'index.html', 'android/app/src/main/assets/index.html', 'android/app/build.gradle.kts', 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt',
    'tests/v424_qa_bundle.py', 'tests/v426_qa_bundle.py', 'tests/v427_ux_qa_bundle.py', 'tests/v429_hotel_qa_bundle.py', 'tests/v430_tour_qa_bundle.py', 'tests/v431_polish_qa_bundle.py'}
forbidden = ['modules/v417-ux.js', 'modules/v420-ux.js', 'modules/v421-ux.js', 'modules/v423-ux.js', 'modules/v424-core.js', 'modules/v419-ux.js']
check('⓪-6 기존 모듈 0줄 수정 — v428 모듈·로더·QA 포함 변경 파일 전부 통합 허용 범위 안 (v417·v420·v421·v423·v424·v419 포함 0)',
      must_changed <= set(changed) and set(changed) <= allowed_changed and not any(f in changed for f in forbidden), sorted(set(changed) - allowed_changed))

diff_gems = _git('diff', BASE, '--', 'modules/v347-gems.js')
add_lines = [ln for ln in diff_gems.split('\n') if ln.startswith('+') and not ln.startswith('+++')]
del_lines = [ln for ln in diff_gems.split('\n') if ln.startswith('-') and not ln.startswith('---')]
check('⓪-7 v347-gems.js 변경 = 로더 추가 블록만 (삭제 0줄 · v428-loader 포함 · v431 통합으로 추가 ≤ 130줄)',
      len(del_lines) == 0 and 0 < len(add_lines) <= 130 and any('v428Loader' in ln for ln in add_lines) and any('v431Loader' in ln for ln in add_lines), {'add': len(add_lines), 'del': len(del_lines)})

check('⓪-8 핵심 표식 — localStorage jb428_rest_v1 · 손님 URL(shop=·table=) · 7개 국어 customer lang pills · 라벨 키(사이즈/맵기/토핑 기본 옵션)',
      "localStorage.setItem(LS" in v428 and 'shop=' in v428 and "&table=" in v428.replace('&amp;', '&')
      and all(x in v428 for x in ['g_size', 'g_spice', 'g_top', '라지', '치즈', '계란', '안 맵게', '맵게']))

# ============================================================================
#  공통 하네스
# ============================================================================
import v413_diet_bench as B
H = B.load_v410_harness()
MOCK_JS = H['MOCK_JS']
DATE_FIX = "(function(){ try { var OD=Date; var FIX=new OD('2027-01-01T15:30:00+09:00').getTime(); function D(){ if(!(this instanceof D)) return new OD(FIX).toString(); if(arguments.length===0) return new OD(FIX); return new (Function.prototype.bind.apply(OD,[null].concat(Array.prototype.slice.call(arguments))))(); } D.now=function(){ return FIX; }; D.parse=OD.parse; D.UTC=OD.UTC; D.prototype=OD.prototype; window.Date=D; } catch(e){} })();"

SEED_REST = """() => {
  var st = window.__MOCK; var s = st.shops['shp_my']; s.category = 'food';
  var secs = [
    { id:'sec_food', name:'식사', enabled:true, items:[
      { id:'itm_ramen', name:'라멘', price:300, currency:'THB', quoteOnly:false },
      { id:'itm_padthai', name:'팟타이', price:250, currency:'THB', quoteOnly:false },
      { id:'itm_curry', name:'카레라이스', price:280, currency:'THB', quoteOnly:false },
      { id:'itm_tea', name:'타이 밀크티', price:80, currency:'THB', quoteOnly:false }
    ]}
  ];
  s.sections = JSON.parse(JSON.stringify(secs));
  /* 목 데이터를 수정한 뒤 이미 로드된 오너 상태·POS 가게 객체에도 반영 */
  var live = [];
  try { var O = jb381.owner.state(); if (O.shop) live.push(O.shop); (O.shops||[]).forEach(function(x){ if (x && String(x.shopId||'')==='shp_my') live.push(x); }); } catch(e){}
  try { var ws = jb389OwnerWin.state().shop; if (ws) live.push(ws); } catch(e){}
  try { var cs = (window.jb406Ux && typeof jb406Ux.currentShop==='function') ? jb406Ux.currentShop() : null; if (cs) live.push(cs); } catch(e){}
  for (var i=0;i<live.length;i++){ live[i].category = 'food'; live[i].sections = JSON.parse(JSON.stringify(secs)); }
  try { jb420Ux.cat.set('shp_my','food'); } catch(e){}
  return live.length;
}"""

def close_popups(pg):
    try:
        pg.evaluate("() => { try{ var m=document.getElementById('v382NudgeModal'); if(m) m.hidden=true; var p=document.getElementById('v355DealsPop'); if(p) p.hidden=true; var q=document.getElementById('v341QrHint'); if(q) q.hidden=true; var v=document.getElementById('v265First'); if(v) v.hidden=true; var cf=document.querySelector('.v286Confirm'); if(cf) cf.hidden=true; }catch(e){} }")
    except Exception: pass

def shot(pg, name):
    try:
        close_popups(pg)
        pg.evaluate("() => { try { var t=document.getElementById('v397Toast'); if(t){ t.classList.remove('show'); t.style.display='none'; } } catch(e){} }")
        pg.wait_for_timeout(220)
        pg.screenshot(path=os.path.join(SHOTS, name))
    except Exception as e: print('   [shot err]', name, str(e)[:120])

def boot(br, w, h):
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
    pg.evaluate(H['SEED_FN'], {'owner': True}); pg.evaluate(H['SEED2_JS'], {'owner': True})
    pg.wait_for_timeout(500)
    pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pg.wait_for_timeout(2500)
    pg.evaluate("() => { if (!jb410OwnerMode.isOn()) jb410OwnerMode.setOn(true); }"); pg.wait_for_timeout(1400)
    pg.evaluate("() => { try { jb417Ux.posShow(true); } catch(e) {} }"); pg.wait_for_timeout(500)
    pg.evaluate(SEED_REST); pg.wait_for_timeout(1000)
    pg.evaluate("() => { try { jb417Ux.posShow(true); jb417Ux.pos.setTab('pay'); jb417Ux.pos.setCat(''); } catch(e) {} }"); pg.wait_for_timeout(700)
    close_popups(pg)
    return ctx, pg, errs, cerrs

def click(pg, sel):
    return pg.evaluate("""(s) => { var e=document.querySelector(s); if(!e) return false; e.click(); return true; }""", sel)

def click_all_index(pg, sel, idx):
    return pg.evaluate("""(a) => { var l=document.querySelectorAll(a.s); var e=l[a.i]; if(!e) return false; e.click(); return true; }""", {'s': sel, 'i': idx})

def set_val(pg, sel, val, ev='input'):
    return pg.evaluate("""(a) => { var e=document.querySelector(a.s); if(!e) return false; e.value=a.v; e.dispatchEvent(new Event(a.e, {bubbles:true})); return true; }""", {'s': sel, 'v': str(val), 'e': ev})

def exists(pg, sel):
    return pg.evaluate("""(s) => !!document.querySelector(s)""", sel)

def text_of(pg, sel):
    return pg.evaluate("""(s) => { var e=document.querySelector(s); return e ? String(e.textContent||'') : ''; }""", sel)

def ls_state(pg):
    return J(pg, "(function(){ try { return JSON.parse(localStorage.getItem('jb428_rest_v1')||'{}'); } catch(e){ return {}; } })()")

def longpress(pg, tableId):
    pg.evaluate("""(tid) => { var c=document.querySelector('#v428Rest [data-v428-table="' + tid + '"]'); if(!c) return;
      c.dispatchEvent(new Event('touchstart', {bubbles:true}));
      setTimeout(function(){ c.dispatchEvent(new MouseEvent('contextmenu', {bubbles:true, cancelable:true})); }, 120); }""", tableId)
    pg.wait_for_timeout(700)

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  ① 1280×800 오너 — 식당·카페 플랫폼 전체 흐름
    # ========================================================================
    print('\n[① 1280×800 오너 — 런처 · 옵션 시트 · 홀 맵 · 자리 이동/합석 · 주방 · QR]')
    ctx, pg, errs, cerrs = boot(br, 1280, 800)

    a0 = J(pg, """(function(){ var b=document.getElementById('v428PosOpen'); var bar=document.getElementById('v428PosBar'); var sel=document.getElementById('v428PosTable');
      return { loaded: !!(window.jb428Rest && jb428Rest.version===428), css: !!document.getElementById('v428Css'), rest: jb428Rest.isRestaurant(), cat: jb428Rest.cat(),
        sid: jb428Rest.shopId(), theme: jb428Rest.theme(), btn: b?b.textContent:null, inHead: !!(b && b.closest('#v417Pos .v417PosHead')), bar: !!bar,
        opts: sel ? sel.querySelectorAll('option').length : 0, selVal: sel ? sel.value : null, ls: Object.keys(JSON.parse(localStorage.getItem('jb428_rest_v1')||'{}')),
        tiles: document.querySelectorAll('#v417Pos .v419Tile').length }; })()""")
    check('①-1 v428 로드 · #v428Css · 식당·카페 판정(food · shp_my · 테마 #2563EB) · POS 헤더 [식당] 런처 · 테이블 선택 바(없음+8개) · 잠금아님',
          a0['loaded'] and a0['css'] and a0['rest'] and a0['cat'] == 'food' and a0['sid'] == 'shp_my' and a0['theme'] == '#2563EB'
          and a0['btn'] == '식당' and a0['inHead'] and a0['bar'] and a0['opts'] == 9 and a0['selVal'] == '' and 'shp_my' in a0['ls'] and a0['tiles'] == 4, a0)

    click(pg, '#v428PosOpen'); pg.wait_for_timeout(500)
    a1 = J(pg, """(function(){ var d=document.getElementById('v428Rest'); var tiles=[].slice.call(document.querySelectorAll('#v428Rest [data-v428-table]'));
      return { shown: !!(d && !d.hidden), tabs: [].map.call(document.querySelectorAll('#v428Rest [data-v428-tab]'), function(b){return b.textContent.trim();}),
        onTab: (document.querySelector('#v428Rest .v428Tab.on')||{}).textContent||'', zones: [].map.call(document.querySelectorAll('#v428Rest [data-v428-zone]'), function(b){return b.textContent.trim();}),
        zoneAdd: !!document.querySelector('#v428Rest [data-v428-zoneadd]'), tiles: tiles.map(function(t){ return t.querySelector('b').textContent; }),
        bgs: tiles.map(function(t){ return getComputedStyle(t).backgroundColor; }), addTable: !!document.querySelector('#v428Rest [data-v428-addtable]'),
        ff: getComputedStyle(document.getElementById('v428Rest')).fontFamily, bodyFs: getComputedStyle(document.body).fontSize,
        card: (function(){ var r=document.getElementById('v428Card').getBoundingClientRect(); return {w:Math.round(r.width),h:Math.round(r.height),l:Math.round(r.left),r:Math.round(r.right)}; })() }; })()""")
    check('①-2 [식당] 클릭 → 오버레이 · 탭 4개(홀 맵*·주방·메뉴 옵션·QR 주문) · 구역 홀/테라스/룸 + 구역 추가 · 홀 테이블 1번~4번(화이트) · Gowun Dodum · 전역 16px 유지',
          a1['shown'] and a1['tabs'] == ['홀 맵', '주방', '메뉴 옵션', 'QR 주문'] and a1['onTab'] == '홀 맵'
          and a1['zones'] == ['홀', '테라스', '룸'] and a1['zoneAdd'] and a1['tiles'] == ['1번', '2번', '3번', '4번']
          and all(b == 'rgb(255, 255, 255)' for b in a1['bgs']) and a1['addTable'] and 'Gowun Dodum' in a1['ff']
          and a1['bodyFs'] == '16px' and a1['card']['w'] <= 980 and a1['card']['l'] >= 0 and a1['card']['r'] <= 1280, a1)

    # 상태 4종 — 테이블 2번 시트에서 전환
    click(pg, '#v428Rest [data-v428-table="tb2"]'); pg.wait_for_timeout(350)
    sh0 = J(pg, """(function(){ var sh=document.getElementById('v428TableSheet'); return { shown: !!sh, title: sh? sh.querySelector('.v428SheetHead b').textContent : '',
      sts: [].map.call(document.querySelectorAll('#v428TableSheet [data-v428-setst]'), function(b){return b.getAttribute('data-v428-setst');}), memo: !!document.getElementById('v428TableMemo'),
      acts: [].map.call(document.querySelectorAll('#v428TableSheet .v428SAct'), function(b){return b.textContent.trim();}) }; })()""")
    check('①-3 테이블 탭 → 테이블 정보 시트 — 상태 4종 버튼 · 메모 입력칸 · [간편 POS로 주문] [자리 이동] [합석]',
          sh0['shown'] and sh0['title'] == '2번' and sh0['sts'] == ['empty', 'busy', 'reserved', 'clean'] and sh0['memo']
          and sh0['acts'] == ['간편 POS로 주문', '자리 이동', '합석'], sh0)
    st_colors = {}
    for code in ['busy', 'reserved', 'clean', 'empty']:
        click(pg, '#v428TableSheet [data-v428-setst="%s"]' % code); pg.wait_for_timeout(220)
        st_colors[code] = J(pg, """(function(){ var t=document.querySelector('#v428Rest [data-v428-table="tb2"]'); var cs=getComputedStyle(t); return { bg:cs.backgroundColor, col:cs.color, st:t.getAttribute('data-status'), ls:((JSON.parse(localStorage.getItem('jb428_rest_v1')||'{}')['shp_my']||{}).tables||[]).filter(function(x){return x.id==='tb2';})[0].status }; })()""")
    check('①-4 상태 4종 전환·저장 — 이용 중=테마색(#2563EB)·흰 글씨 · 예약석=앰버(#F59E0B) · 정리 중=그레이(#E2E8F0) · 빈 자리=화이트(#FFFFFF)',
          st_colors['busy']['bg'] == 'rgb(37, 99, 235)' and st_colors['busy']['col'] == 'rgb(255, 255, 255)'
          and st_colors['reserved']['bg'] == 'rgb(245, 158, 11)' and st_colors['clean']['bg'] == 'rgb(226, 232, 240)'
          and st_colors['empty']['bg'] == 'rgb(255, 255, 255)'
          and all(st_colors[c]['st'] == c and st_colors[c]['ls'] == c for c in ['busy', 'reserved', 'clean', 'empty']), st_colors)
    # 메모 저장
    set_val(pg, '#v428TableMemo', '창가 자리', 'input'); pg.wait_for_timeout(200)
    memo_ls = J(pg, "(function(){ return (((JSON.parse(localStorage.getItem('jb428_rest_v1')||'{}')['shp_my']||{}).tables||[]).filter(function(x){return x.id==='tb2';})[0]||{}).memo; })()")
    click(pg, '#v428SheetClose'); pg.wait_for_timeout(250)

    # 테이블 추가 → 롱프레스 이름 변경/정원/삭제
    click(pg, '#v428Rest [data-v428-addtable]'); pg.wait_for_timeout(350)
    at1 = J(pg, """(function(){ var ts=[].slice.call(document.querySelectorAll('#v428Rest [data-v428-table]')); return { n: ts.length, names: ts.map(function(t){return t.querySelector('b').textContent;}),
      ls: ((JSON.parse(localStorage.getItem('jb428_rest_v1')||'{}')['shp_my']||{}).tables||[]).length, newId: ts[ts.length-1].getAttribute('data-v428-table') }; })()""")
    check('①-5 [+ 테이블 추가] → 홀에 9번 테이블 추가(타일 5개 · 저장 9개)', at1['n'] == 5 and at1['names'] == ['1번', '2번', '3번', '4번', '9번'] and at1['ls'] == 9, at1)
    nid = at1['newId']
    longpress(pg, nid)
    tm = J(pg, """(function(){ var m=document.getElementById('v428TableMenu'); return { shown: !!m, title: m? m.querySelector('b').textContent : '', rows: [].map.call(document.querySelectorAll('#v428TableMenu [data-v428-tmenu]'), function(b){return b.getAttribute('data-v428-tmenu');}) }; })()""")
    check('①-6 롱프레스(touchstart 520ms/우클릭) → 테이블 메뉴 — 이름 변경 · 정원 설정 · 삭제 · 취소', tm['shown'] and '9번' in tm['title'] and tm['rows'] == ['rename', 'seats', 'del', 'cancel'], tm)
    click(pg, '#v428TableMenu [data-v428-tmenu="rename"]'); pg.wait_for_timeout(300)
    set_val(pg, '#v428InputVal', '창가B', 'input'); click(pg, '#v428InputSave'); pg.wait_for_timeout(350)
    rn = J(pg, """(function(){ var t=document.querySelector('#v428Rest [data-v428-table="%s"]'); var tb=((JSON.parse(localStorage.getItem('jb428_rest_v1')||'{}')['shp_my']||{}).tables||[]).filter(function(x){return x.id==='%s';})[0]||{};
      return { txt: t? t.querySelector('b').textContent : '', name: tb.name }; })()""" % (nid, nid))
    check('①-7 이름 변경 → 창가B (타일·localStorage 반영)', rn['txt'] == '창가B' and rn['name'] == '창가B', rn)
    longpress(pg, nid)
    click(pg, '#v428TableMenu [data-v428-tmenu="seats"]'); pg.wait_for_timeout(300)
    set_val(pg, '#v428InputVal', '6', 'input'); click(pg, '#v428InputSave'); pg.wait_for_timeout(350)
    ss = J(pg, """(function(){ var t=document.querySelector('#v428Rest [data-v428-table="%s"]'); var tb=((JSON.parse(localStorage.getItem('jb428_rest_v1')||'{}')['shp_my']||{}).tables||[]).filter(function(x){return x.id==='%s';})[0]||{};
      return { seats: t? t.querySelector('.v428Seats').textContent : '', ls: tb.seats }; })()""" % (nid, nid))
    check('①-8 정원 설정 → 6인 (타일·localStorage 반영)', ss['seats'] == '6인' and ss['ls'] == 6, ss)
    longpress(pg, nid)
    click(pg, '#v428TableMenu [data-v428-tmenu="del"]'); pg.wait_for_timeout(300)
    cf = J(pg, "(function(){ var c=document.getElementById('v428Confirm'); return { shown: !!c, txt: c? c.querySelector('b').textContent : '', ok: !!document.getElementById('v428ConfirmOk') }; })()")
    click(pg, '#v428ConfirmOk'); pg.wait_for_timeout(350)
    dl = J(pg, """(function(){ return { tiles: document.querySelectorAll('#v428Rest [data-v428-table]').length, ls: ((JSON.parse(localStorage.getItem('jb428_rest_v1')||'{}')['shp_my']||{}).tables||[]).length }; })()""")
    check('①-9 삭제 → 확인창(이 테이블을 삭제할까요?) → [삭제] → 테이블 8개로 복귀(타일·저장)', cf['shown'] and '삭제할까요' in cf['txt'] and cf['ok'] and dl['tiles'] == 4 and dl['ls'] == 8, {'cf': cf, 'dl': dl})

    # 구역 추가
    click(pg, '#v428Rest [data-v428-zoneadd]'); pg.wait_for_timeout(250)
    set_val(pg, '#v428ZoneName', '바', 'input'); click(pg, '#v428Rest [data-v428-zoneok]'); pg.wait_for_timeout(350)
    z_add = J(pg, """(function(){ return { zones: [].map.call(document.querySelectorAll('#v428Rest [data-v428-zone]'), function(b){return b.textContent;}),
      on: (document.querySelector('#v428Rest .v428Zone.on')||{}).textContent||'', tiles: document.querySelectorAll('#v428Rest [data-v428-table]').length }; })()""")
    click(pg, '#v428Rest [data-v428-zone="z_hall"]'); pg.wait_for_timeout(300)
    check('①-10 [+ 구역 추가] → 바 구역 추가·선택(빈 그리드) → 홀 복귀 시 테이블 4개', z_add['zones'] == ['홀', '테라스', '룸', '바'] and z_add['on'] == '바' and z_add['tiles'] == 0, z_add)

    # 메뉴 옵션 관리
    click(pg, '#v428Rest [data-v428-tab="menu"]'); pg.wait_for_timeout(400)
    m0 = J(pg, """(function(){ return { groups: document.querySelectorAll('#v428Rest .v428Grp').length, gnames: [].map.call(document.querySelectorAll('#v428Rest [data-v428-gname]'), function(i){return i.value;}),
      opts: [].map.call(document.querySelectorAll('#v428Rest [data-v428-oprice]'), function(i){return i.getAttribute('data-v428-oprice')+'='+i.value;}),
      asg: document.querySelectorAll('#v428Rest .v428Asg').length, asgRamen: [].map.call(document.querySelectorAll('#v428Rest [data-v428-assign^="itm_ramen|"]'), function(b){return b.textContent+(b.getAttribute('aria-pressed')==='true'?'*':'');}),
      save: !!document.getElementById('v428OptSave') }; })()""")
    check('①-11 메뉴 옵션 탭 — 그룹 3종(사이즈/맵기/토핑) · 기본 추가금(라지 100 · 치즈 50 · 계란 30) · 메뉴별 적용 4개(라멘=사이즈*/맵기*/토핑*) · [옵션 저장]',
          m0['groups'] == 3 and m0['gnames'] == ['사이즈', '맵기', '토핑'] and 'g_size|o_s2=100' in m0['opts'] and 'g_top|o_t1=50' in m0['opts'] and 'g_top|o_t2=30' in m0['opts']
          and m0['asg'] == 4 and m0['asgRamen'] == ['사이즈*', '맵기*', '토핑*'] and m0['save'], m0)
    set_val(pg, '#v428Rest [data-v428-oprice="g_size|o_s2"]', '150', 'input'); pg.wait_for_timeout(150)
    click(pg, '#v428Rest [data-v428-oadd="g_top"]'); pg.wait_for_timeout(300)
    new_opts = J(pg, """(function(){ var rows=document.querySelectorAll('#v428Rest [data-v428-orow^="g_top|"]'); var last=rows[rows.length-1]; return { n: rows.length, key: last.getAttribute('data-v428-orow') }; })()""")
    nk = new_opts['key']
    set_val(pg, '#v428Rest [data-v428-oname="%s"]' % nk, '떡', 'input'); set_val(pg, '#v428Rest [data-v428-oprice="%s"]' % nk, '40', 'input'); pg.wait_for_timeout(200)
    click(pg, '#v428Rest [data-v428-assign="itm_padthai|g_size"]'); pg.wait_for_timeout(300)
    click(pg, '#v428Rest [data-v428-gmulti="g_top"]'); pg.wait_for_timeout(200)
    click(pg, '#v428Rest [data-v428-gmulti="g_top"]'); pg.wait_for_timeout(200)
    click(pg, '#v428OptSave'); pg.wait_for_timeout(300)
    m1 = ls_state(pg).get('shp_my', {})
    grps = m1.get('groups', [])
    g_top = next((g for g in grps if g.get('id') == 'g_top'), {})
    g_size = next((g for g in grps if g.get('id') == 'g_size'), {})
    size_large = next((o for o in g_size.get('opts', []) if o.get('id') == 'o_s2'), {})
    pad_groups = (m1.get('itemGroups', {}) or {}).get('itm_padthai', [])
    check('①-12 옵션 편집·저장 → jb428_rest_v1 에 라지 150 · 토핑 [떡 +40] 추가 · 토핑 복수선택 유지 · 팟타이 사이즈 해제 · [옵션 저장]',
          new_opts['n'] == 3 and size_large.get('price') == 150 and g_top.get('multi') is True and len(g_top.get('opts', [])) == 3
          and g_top['opts'][-1].get('name') == '떡' and g_top['opts'][-1].get('price') == 40 and 'g_size' not in pad_groups and 'g_top' in pad_groups, {'gtop': g_top, 'pad': pad_groups})

    # 옵션 시트 + 추가금 자동 합산 (POS)
    click(pg, '#v428Close'); pg.wait_for_timeout(450)
    set_val(pg, '#v428PosTable', 'tb1', 'change'); pg.wait_for_timeout(300)
    pt = J(pg, "(function(){ return { val: (document.getElementById('v428PosTable')||{}).value, ls: ((JSON.parse(localStorage.getItem('jb428_rest_v1')||'{}')['shp_my']||{}).posTableId) }; })()")
    click(pg, '#v417Pos .v419Tile[data-v419-tile="itm_ramen"]'); pg.wait_for_timeout(450)
    o0 = J(pg, """(function(){ var d=document.getElementById('v428OptSheet'); return { shown: !!(d && !d.hidden), item: d? d.querySelector('.v428OptHead b').textContent : '',
      groups: [].map.call(document.querySelectorAll('#v428OptSheet .v428OGrpT b'), function(b){return b.textContent;}),
      total: (document.getElementById('v428OptTotal')||{}).textContent||'', on: [].map.call(document.querySelectorAll('#v428OptSheet .v428OptBtn.on'), function(b){return b.getAttribute('data-v428-opt');}),
      dropped: !document.getElementById('v428OptSheet') }; })()""")
    check('①-13 간편 POS 메뉴 타일(라멘 300) 클릭 → 옵션 선택 시트(사이즈·맵기·토핑) · 기본 선택(기본/안 맵게) · 합계 300 THB',
          o0['shown'] and o0['item'] == '라멘' and o0['groups'] == ['사이즈', '맵기', '토핑'] and o0['total'] == '300 THB' and o0['on'] == ['g_size|o_s1', 'g_spice|o_p1'], o0)
    click(pg, '#v428OptSheet [data-v428-opt="g_size|o_s2"]'); pg.wait_for_timeout(220)
    click(pg, '#v428OptSheet [data-v428-opt="g_top|o_t1"]'); pg.wait_for_timeout(260)
    o1 = J(pg, "(function(){ return { total: (document.getElementById('v428OptTotal')||{}).textContent||'', on: [].map.call(document.querySelectorAll('#v428OptSheet .v428OptBtn.on'), function(b){return b.getAttribute('data-v428-opt');}) }; })()")
    check('①-14 옵션 선택 → 추가금 자동 합산: 라지 +150 · 치즈 +50 → 합계 500 THB (300+150+50)', o1['total'] == '500 THB' and 'g_size|o_s2' in o1['on'] and 'g_top|o_t1' in o1['on'], o1)
    shot(pg, 'v428_02_option_sheet_1280.png')
    click(pg, '#v428OptAdd'); pg.wait_for_timeout(450)
    c1 = J(pg, """(function(){ var c=jb417Ux.pos.cart(); return { sheet: !document.getElementById('v428OptSheet') || document.getElementById('v428OptSheet').hidden,
      lines: c.lines.map(function(l){ return { id:l.id, name:l.name, price:l.price, qty:l.qty, opts:(l.options||[]).length }; }), sub: jb417Ux.pos.sub(),
      cartTxt: (document.getElementById('v419PosCart')||{}).textContent||'' }; })()""")
    check('①-15 [담기] → 장바구니 직결 — 라인 가격 500(추가금 포함) · 옵션 3개 기록 · POS 소계 500 THB · 시트 닫힘',
          c1['sheet'] and len(c1['lines']) == 1 and c1['lines'][0]['price'] == 500 and c1['lines'][0]['opts'] == 3 and c1['sub'] == 500 and '라지' in c1['lines'][0]['name'] and '치즈' in c1['lines'][0]['name'], c1)

    # 팟타이: 사이즈 해제된 메뉴는 사이즈 옵션이 뜨지 않는다
    click(pg, '#v417Pos .v419Tile[data-v419-tile="itm_padthai"]'); pg.wait_for_timeout(400)
    o2 = J(pg, """(function(){ var d=document.getElementById('v428OptSheet'); return { shown: !!(d && !d.hidden), groups: [].map.call(document.querySelectorAll('#v428OptSheet .v428OGrpT b'), function(b){return b.textContent;}), total: (document.getElementById('v428OptTotal')||{}).textContent||'' }; })()""")
    check('①-16 팟타이(250) — 사이즈 그룹 해제 반영 → 옵션 시트에 맵기·토핑만 · 합계 250 THB', o2['shown'] and o2['groups'] == ['맵기', '토핑'] and o2['total'] == '250 THB', o2)
    click(pg, '#v428OptSheet [data-v428-opt="g_spice|o_p3"]'); pg.wait_for_timeout(180)
    click(pg, '#v428OptSheet [data-v428-opt="g_top|%s"]' % nk.split('|')[1]); pg.wait_for_timeout(220)
    o3 = text_of(pg, '#v428OptTotal')
    click(pg, '#v428OptAdd'); pg.wait_for_timeout(400)
    c2 = J(pg, "(function(){ var c=jb417Ux.pos.cart(); return { n: c.lines.length, sub: jb417Ux.pos.sub(), last: c.lines[c.lines.length-1].price, lastName: c.lines[c.lines.length-1].name, txt: (document.getElementById('v419PosCart')||{}).textContent||'' }; })()")
    check('①-17 팟타이 + 맵게 + 떡(+40) → 합계 290 THB · 장바구니 2줄 · 소계 790 THB(500+290)', o3 == '290 THB' and c2['n'] == 2 and c2['last'] == 290 and c2['sub'] == 790 and '떡' in c2['lastName'], {'o3': o3, 'c2': c2})

    # 주방 접수 (테이블 1)
    click(pg, '#v428PosKitchen'); pg.wait_for_timeout(450)
    k1 = J(pg, """(function(){ var st=JSON.parse(localStorage.getItem('jb428_rest_v1')||'{}')['shp_my']||{}; var tb=(st.tables||[]).filter(function(x){return x.id==='tb1';})[0]||{};
      return { n: (st.tickets||[]).length, tk: (st.tickets||[])[0]||null, tbStatus: tb.status, tbTk: tb.ticketId }; })()""")
    check('①-18 [주방 접수] → 테이블 1 티켓 생성(접수 · 워크인) · 메뉴 2종(라멘 500 · 팟타이 290) · 테이블 1 이용 중',
          k1['n'] == 1 and k1['tk'] and k1['tk']['status'] == 'received' and k1['tk']['badge'] == 'walkin' and len(k1['tk']['items']) == 2
          and k1['tk']['tableId'] == 'tb1' and k1['tbStatus'] == 'busy' and k1['tbTk'] == k1['tk']['id'], k1)

    # 테이블 2 · 3 주문 (자리 이동/합석 검증용)
    pg.evaluate("() => { jb417Ux.pos.clearCart(); jb417Ux.pos.setCat(''); jb428Rest.pos.enhance(); }"); pg.wait_for_timeout(300)
    set_val(pg, '#v428PosTable', 'tb2', 'change'); pg.wait_for_timeout(220)
    click(pg, '#v417Pos .v419Tile[data-v419-tile="itm_tea"]'); pg.wait_for_timeout(350)
    click(pg, '#v428OptAdd'); pg.wait_for_timeout(350)
    click(pg, '#v428PosKitchen'); pg.wait_for_timeout(350)
    pg.evaluate("() => { jb417Ux.pos.clearCart(); jb417Ux.pos.setCat(''); jb428Rest.pos.enhance(); }"); pg.wait_for_timeout(250)
    set_val(pg, '#v428PosTable', 'tb3', 'change'); pg.wait_for_timeout(220)
    click(pg, '#v417Pos .v419Tile[data-v419-tile="itm_curry"]'); pg.wait_for_timeout(350)
    click(pg, '#v428OptAdd'); pg.wait_for_timeout(350)
    click(pg, '#v428PosKitchen'); pg.wait_for_timeout(400)
    k2 = J(pg, """(function(){ var st=JSON.parse(localStorage.getItem('jb428_rest_v1')||'{}')['shp_my']||{}; var tbs={}; (st.tables||[]).forEach(function(t){ tbs[t.id]=t.status; });
      return { n: (st.tickets||[]).length, tks: (st.tickets||[]).map(function(t){ return { id:t.id, tb:t.tableId, n:(t.items||[]).length, sum:(t.items||[]).reduce(function(a,i){return a+i.price*i.qty;},0) }; }), tbs: tbs }; })()""")
    check('①-19 테이블 2(밀크티 80) · 테이블 3(카레 280) 주문 → 티켓 3장 · 각 테이블 이용 중',
          k2['n'] == 3 and len([t for t in k2['tks'] if t['tb'] == 'tb2']) == 1 and len([t for t in k2['tks'] if t['tb'] == 'tb3']) == 1
          and k2['tbs']['tb2'] == 'busy' and k2['tbs']['tb3'] == 'busy', k2)

    # 홀 맵 → 자리 이동(1→2) · 합석(3→2)
    click(pg, '#v428PosOpen'); pg.wait_for_timeout(450)
    click(pg, '#v428Rest [data-v428-tab="hall"]'); pg.wait_for_timeout(350)
    click(pg, '#v428Rest [data-v428-table="tb1"]'); pg.wait_for_timeout(300)
    set_val(pg, '#v428TableMemo', '덜 맵게', 'input'); pg.wait_for_timeout(180)
    mvb = J(pg, """(function(){ var sh=document.getElementById('v428TableSheet'); return { lines: sh? sh.querySelectorAll('.v428TkLine').length : 0, txt: sh? sh.textContent : '' }; })()""")
    click(pg, '#v428TableSheet [data-v428-move]'); pg.wait_for_timeout(350)
    hint = J(pg, "(function(){ var h=document.getElementById('v428MoveHint'); return { shown: !!h, mode: h? h.getAttribute('data-mode') : '', txt: h? h.textContent : '' }; })()")
    check('①-20 테이블 1 정보 시트 — 주문 2줄·메모 저장 · [자리 이동] → 대상 선택 안내(1번) 표시',
          mvb['lines'] == 2 and hint['shown'] and hint['mode'] == 'move' and '1번' in hint['txt'], {'mvb': mvb, 'hint': hint})
    click(pg, '#v428Rest [data-v428-table="tb2"]'); pg.wait_for_timeout(500)
    mv = J(pg, """(function(){ var st=JSON.parse(localStorage.getItem('jb428_rest_v1')||'{}')['shp_my']||{}; var tb=function(id){ return (st.tables||[]).filter(function(x){return x.id===id;})[0]||{}; };
      var t2=tb('tb2'); var tk=(st.tickets||[]).filter(function(x){return x.id===t2.ticketId;})[0]||{};
      return { tb1: { st: tb('tb1').status, tk: tb('tb1').ticketId, memo: tb('tb1').memo }, tb2: { st: t2.status, memo: t2.memo, items: (tk.items||[]).length, sum: (tk.items||[]).reduce(function(a,i){return a+i.price*i.qty;},0) },
        tickets: (st.tickets||[]).length, hintGone: !document.getElementById('v428MoveHint') }; })()""")
    check('①-21 자리 이동(1번→2번) → 1번 빈 자리·티켓/메모 비움 · 2번 티켓에 주문 3줄 합산(500+290+80=870) · 메모 이동 · 티켓 2장',
          mv['tb1']['st'] == 'empty' and mv['tb1']['tk'] == '' and mv['tb1']['memo'] == '' and mv['tb2']['st'] == 'busy' and mv['tb2']['items'] == 3
          and mv['tb2']['sum'] == 870 and '덜 맵게' in mv['tb2']['memo'] and mv['tickets'] == 2 and mv['hintGone'], mv)
    click(pg, '#v428Rest [data-v428-table="tb3"]'); pg.wait_for_timeout(300)
    click(pg, '#v428TableSheet [data-v428-merge]'); pg.wait_for_timeout(300)
    click(pg, '#v428Rest [data-v428-table="tb2"]'); pg.wait_for_timeout(500)
    mg = J(pg, """(function(){ var st=JSON.parse(localStorage.getItem('jb428_rest_v1')||'{}')['shp_my']||{}; var tb=function(id){ return (st.tables||[]).filter(function(x){return x.id===id;})[0]||{}; };
      var t2=tb('tb2'); var tk=(st.tickets||[]).filter(function(x){return x.id===t2.ticketId;})[0]||{};
      return { tb3: { st: tb('tb3').status, tk: tb('tb3').ticketId }, tb2: { st: t2.status, items: (tk.items||[]).length, sum: (tk.items||[]).reduce(function(a,i){return a+i.price*i.qty;},0) }, tickets: (st.tickets||[]).length }; })()""")
    check('①-22 합석(3번→2번) → 3번 빈 자리 · 2번 티켓에 주문 4줄 합산(870+280=1,150) · 티켓 1장',
          mg['tb3']['st'] == 'empty' and mg['tb3']['tk'] == '' and mg['tb2']['st'] == 'busy' and mg['tb2']['items'] == 4 and mg['tb2']['sum'] == 1150 and mg['tickets'] == 1, mg)

    # 예약석 테이블(5번) + 예약 배지 티켓
    click(pg, '#v428Rest [data-v428-zone="z_terrace"]'); pg.wait_for_timeout(300)
    click(pg, '#v428Rest [data-v428-table="tb5"]'); pg.wait_for_timeout(300)
    click(pg, '#v428TableSheet [data-v428-setst="reserved"]'); pg.wait_for_timeout(250)
    click(pg, '#v428SheetClose'); pg.wait_for_timeout(200)
    click(pg, '#v428Close'); pg.wait_for_timeout(300)
    pg.evaluate("() => { jb417Ux.pos.clearCart(); jb417Ux.pos.setCat(''); jb428Rest.pos.enhance(); }"); pg.wait_for_timeout(250)
    set_val(pg, '#v428PosTable', 'tb5', 'change'); pg.wait_for_timeout(220)
    click(pg, '#v417Pos .v419Tile[data-v419-tile="itm_ramen"]'); pg.wait_for_timeout(350)
    click(pg, '#v428OptAdd'); pg.wait_for_timeout(350)
    click(pg, '#v428PosKitchen'); pg.wait_for_timeout(400)
    rs = J(pg, """(function(){ var st=JSON.parse(localStorage.getItem('jb428_rest_v1')||'{}')['shp_my']||{}; var tk=(st.tickets||[]).filter(function(x){return x.tableId==='tb5';})[0]||{};
      var t5=(st.tables||[]).filter(function(x){return x.id==='tb5';})[0]||{}; return { badge: tk.badge, status: tk.status, tb5: t5.status, n: (st.tickets||[]).length }; })()""")
    check('①-23 예약석 테이블 5번에서 주문 → 티켓 배지 [예약] · 테이블 5번 이용 중', rs['badge'] == 'reserve' and rs['status'] == 'received' and rs['tb5'] == 'busy' and rs['n'] == 2, rs)

    # 주방 보드 — 포장 접수 + 상태 전환 + 경과 시간
    click(pg, '#v428PosOpen'); pg.wait_for_timeout(400)
    click(pg, '#v428Rest [data-v428-tab="kitchen"]'); pg.wait_for_timeout(450)
    click(pg, '#v428Rest [data-v428-takeaway]'); pg.wait_for_timeout(350)
    set_val(pg, '#v428TkItem', 'itm_tea', 'change'); set_val(pg, '#v428TkQty', '2', 'input'); pg.wait_for_timeout(150)
    click(pg, '#v428TkSave'); pg.wait_for_timeout(450)
    kk0 = J(pg, """(function(){ var st=JSON.parse(localStorage.getItem('jb428_rest_v1')||'{}')['shp_my']||{}; var tk=(st.tickets||[]).filter(function(x){return x.badge==='takeaway';})[0]||{};
      return { cards: document.querySelectorAll('#v428Kitchen [data-v428-ticket]').length, badge: tk.badge, n: (st.tickets||[]).length,
        badges: [].map.call(document.querySelectorAll('#v428Kitchen .v428Badge'), function(b){return b.textContent;}), sum: (document.getElementById('v428KSum')||{}).textContent||'' }; })()""")
    check('①-24 주방 탭 — 티켓 카드 3장(워크인·예약·포장) · [+ 포장 접수] → 택2개 포장 티켓 추가 · 배지 예약/워크인/포장 표시',
          kk0['cards'] == 3 and kk0['badge'] == 'takeaway' and kk0['n'] == 3 and '예약' in kk0['badges'] and '워크인' in kk0['badges'] and '포장' in kk0['badges'], kk0)

    # 상태 전환: tb2 티켓 received→cooking→served / tb5 cooking
    t2id = J(pg, "((JSON.parse(localStorage.getItem('jb428_rest_v1')||'{}')['shp_my']||{}).tickets||[]).filter(function(x){return x.tableId==='tb2';})[0].id")
    t5id = J(pg, "((JSON.parse(localStorage.getItem('jb428_rest_v1')||'{}')['shp_my']||{}).tickets||[]).filter(function(x){return x.tableId==='tb5';})[0].id")
    tkid = J(pg, "((JSON.parse(localStorage.getItem('jb428_rest_v1')||'{}')['shp_my']||{}).tickets||[]).filter(function(x){return x.badge==='takeaway';})[0].id")
    click(pg, '#v428Kitchen [data-v428-next="%s"]' % t2id); pg.wait_for_timeout(350)
    s_cook = J(pg, "(function(){ var st=JSON.parse(localStorage.getItem('jb428_rest_v1')||'{}')['shp_my']||{}; var tk=(st.tickets||[]).filter(function(x){return x.id==='%s';})[0]||{}; var c=document.querySelector('#v428Kitchen [data-v428-ticket=\"%s\"]'); return { st: tk.status, label: c? c.querySelector('.v428KtStatus').textContent : '', btn: c? c.querySelector('.v428Next').textContent : '' }; })()" % (t2id, t2id))
    click(pg, '#v428Kitchen [data-v428-next="%s"]' % t2id); pg.wait_for_timeout(350)
    s_serv = J(pg, "(function(){ var st=JSON.parse(localStorage.getItem('jb428_rest_v1')||'{}')['shp_my']||{}; var tk=(st.tickets||[]).filter(function(x){return x.id==='%s';})[0]||{}; var c=document.querySelector('#v428Kitchen [data-v428-ticket=\"%s\"]'); return { st: tk.status, label: c? c.querySelector('.v428KtStatus').textContent : '', btn: c? c.querySelector('.v428Next').textContent : '', disabled: c? c.querySelector('.v428Next').disabled : null }; })()" % (t2id, t2id))
    check('①-25 주방 원탭 상태 전환 — 접수 → [조리 시작] → 조리 중 → [서빙 완료] → 서빙 완료(버튼 완료됨·비활성)',
          s_cook['st'] == 'cooking' and s_cook['label'] == '조리 중' and s_cook['btn'] == '서빙 완료'
          and s_serv['st'] == 'served' and s_serv['label'] == '서빙 완료' and s_serv['btn'] == '완료됨' and s_serv['disabled'] is True, {'c': s_cook, 's': s_serv})
    click(pg, '#v428Kitchen [data-v428-next="%s"]' % t5id); pg.wait_for_timeout(350)

    # 경과 시간 (티켓 나이 조정 후 확인)
    pg.evaluate("() => { jb428Rest._setTicketAge('%s', 4); jb428Rest._setTicketAge('%s', 1); }" % (t2id, tkid)); pg.wait_for_timeout(500)
    el_txt = J(pg, "(function(){ return { served: (document.querySelector('#v428Kitchen [data-v428-ticket=\"%s\"] .v428Elapsed')||{}).textContent||'', take: (document.querySelector('#v428Kitchen [data-v428-ticket=\"%s\"] .v428Elapsed')||{}).textContent||'', sum: (document.getElementById('v428KSum')||{}).textContent||'' }; })()" % (t2id, tkid))
    check('①-26 경과 시간 표시 — 4분 경과 티켓 · 1분 경과 티켓 · 요약(접수 1 · 조리 중 1 · 서빙 완료 1)',
          el_txt['served'] == '4분 경과' and el_txt['take'] == '1분 경과' and el_txt['sum'] == '접수 1 · 조리 중 1 · 서빙 완료 1', el_txt)
    shot(pg, 'v428_03_kitchen_board_1280.png')

    # QR 탭 — 테이블 선택 · URL 문자열
    click(pg, '#v428Rest [data-v428-tab="qr"]'); pg.wait_for_timeout(400)
    q0 = J(pg, """(function(){ var s=document.getElementById('v428QrTable'); return { opts: s? s.querySelectorAll('option').length : 0, url0: (document.getElementById('v428QrUrl')||{}).textContent||'', prev: !!document.getElementById('v428QrPreview'), copy: !!document.getElementById('v428QrCopy') }; })()""")
    set_val(pg, '#v428QrTable', 'tb3', 'change'); pg.wait_for_timeout(300)
    q1 = J(pg, """(function(){ var s=document.getElementById('v428QrTable'); return { val: s.value, url: (document.getElementById('v428QrUrl')||{}).textContent||'' }; })()""")
    check('①-27 QR 주문 탭 — [테이블 번호 선택] 8개 · shopId+tableNo 주문 URL 문자열(shop=shp_my&table=3) · [손님 화면 미리보기] · [복사]',
          q0['opts'] == 8 and q0['prev'] and q0['copy'] and q0['url0'].startswith('https://june-bee-ai.junseongwon544.workers.dev/order?shop=shp_my&table=1')
          and q1['val'] == 'tb3' and q1['url'] == 'https://june-bee-ai.junseongwon544.workers.dev/order?shop=shp_my&table=3', {'q0': q0, 'q1': q1})

    # 홀 맵 대표 캡처 — 상태 4종이 모두 보이게 정리
    pg.evaluate("() => { jb428Rest.tables.setStatus('tb3','clean'); jb428Rest.tables.setStatus('tb4','reserved'); }"); pg.wait_for_timeout(300)
    click(pg, '#v428Rest [data-v428-tab="hall"]'); pg.wait_for_timeout(300)
    click(pg, '#v428Rest [data-v428-zone="z_hall"]'); pg.wait_for_timeout(500)
    hall_shot = J(pg, """(function(){ var ts=[].slice.call(document.querySelectorAll('#v428Rest [data-v428-table]')); return ts.map(function(t){ return { no:t.querySelector('b').textContent, st:t.getAttribute('data-status'), bg:getComputedStyle(t).backgroundColor, tk:(t.querySelector('.v428Tk')||{}).textContent||'' }; }); })()""")
    check('①-28 홀 맵 캡처 상태 — 1번 빈 자리 · 2번 이용 중(테마색·주문 4개·1,150 THB) · 3번 정리 중 · 4번 예약석',
          hall_shot[0]['st'] == 'empty' and hall_shot[1]['st'] == 'busy' and hall_shot[1]['bg'] == 'rgb(37, 99, 235)' and '4개' in hall_shot[1]['tk'] and '1,150 THB' in hall_shot[1]['tk']
          and hall_shot[2]['st'] == 'clean' and hall_shot[3]['st'] == 'reserved' and hall_shot[3]['bg'] == 'rgb(245, 158, 11)', hall_shot)
    shot(pg, 'v428_01_hall_map_1280.png')

    check('①-29 pageerror / console error 0 (1280 오너 전체 흐름)', len(errs) == 0 and len(cerrs) == 0, {'errs': errs[:4], 'cerrs': cerrs[:4]})
    ctx.close()

    # ========================================================================
    #  ② 390×844 오너 — 손님 QR 주문 미리보기 · 주방 큐 즉시 반영
    # ========================================================================
    print('\n[② 390×844 오너 — 오버레이 화면 안 · 손님 QR 미리보기(7개 국어·옵션·주문) · 주방 큐 즉시 반영]')
    ctx2, pg2, errs2, cerrs2 = boot(br, 390, 844)
    b0 = J(pg2, "(function(){ var b=document.getElementById('v428PosOpen'); return { rest: jb428Rest.isRestaurant(), btn: b? b.textContent : null, bar: !!document.getElementById('v428PosBar'), vw: window.innerWidth }; })()")
    click(pg2, '#v428PosOpen'); pg2.wait_for_timeout(500)
    b1 = J(pg2, """(function(){ var d=document.getElementById('v428Rest'); var c=document.getElementById('v428Card'); var r=c? c.getBoundingClientRect():null;
      var tabs=[].map.call(document.querySelectorAll('#v428Rest [data-v428-tab]'), function(b){ var br=b.getBoundingClientRect(); return { t:b.textContent.trim(), r:Math.round(br.right) }; });
      return { shown: d && !d.hidden, card: r? {l:Math.round(r.left), r:Math.round(r.right), w:Math.round(r.width), h:Math.round(r.height)} : null,
        sw: document.documentElement.scrollWidth, cw: c? c.scrollWidth : 0, ccw: c? c.clientWidth : 0, tabs: tabs,
        tiles: document.querySelectorAll('#v428Rest [data-v428-table]').length }; })()""")
    check('②-1 390 오너 — [식당] 런처·테이블 바 · 오버레이 카드 화면 안(≤390) · 가로 넘침 0 · 탭 4개 화면 안 · 홀 타일 4개',
          b0['rest'] and b0['btn'] == '식당' and b0['bar'] and b1['shown'] and b1['card'] and b1['card']['l'] >= 0 and b1['card']['r'] <= 390
          and b1['sw'] <= 390 and b1['cw'] <= b1['ccw'] + 1 and len(b1['tabs']) == 4 and all(t['r'] <= 390 for t in b1['tabs']) and b1['tiles'] == 4, {'b0': b0, 'b1': b1})

    # QR 탭 → 테이블 3 → 손님 화면 미리보기
    click(pg2, '#v428Rest [data-v428-tab="qr"]'); pg2.wait_for_timeout(350)
    set_val(pg2, '#v428QrTable', 'tb3', 'change'); pg2.wait_for_timeout(250)
    click(pg2, '#v428QrPreview'); pg2.wait_for_timeout(500)
    c0 = J(pg2, """(function(){ var d=document.getElementById('v428Cust'); var card=d? d.querySelector('.v428CustCard'):null; var r=card? card.getBoundingClientRect():null;
      return { shown: !!(d && !d.hidden), w: r? Math.round(r.width):0, l: r? Math.round(r.left):null, r: r? Math.round(r.right):null,
        langs: [].map.call(document.querySelectorAll('#v428Cust [data-v428-clang]'), function(b){return b.getAttribute('data-v428-clang');}),
        langOn: (document.querySelector('#v428Cust .v428CLang.on')||{}).textContent||'', menu: document.querySelectorAll('#v428Cust [data-v428-citem]').length,
        shop: (document.querySelector('#v428Cust .v428CustShop b')||{}).textContent||'', tbl: (document.querySelector('#v428Cust .v428CustShop span')||{}).textContent||'',
        order: (document.getElementById('v428COrder')||{}).textContent||'', sw: document.documentElement.scrollWidth, csw: card? card.scrollWidth:0, ccw: card? card.clientWidth:0 }; })()""")
    check('②-2 [손님 화면 미리보기] → 390 손님 화면 · 가게명/3번 테이블 · 언어 알약 7개(한국어*) · 메뉴 4개 · [주문하기] · 가로 넘침 0',
          c0['shown'] and c0['w'] == 390 and c0['l'] == 0 and c0['r'] == 390 and c0['langs'] == L7 and c0['langOn'] == '한국어'
          and c0['menu'] == 4 and c0['tbl'].startswith('3번') and c0['order'] == '주문하기' and c0['sw'] <= 390 and c0['csw'] <= c0['ccw'] + 1, c0)

    # 7개 국어 즉시 전환 — English / 日本語 / ไทย / Tiếng Việt / Español / 中文
    lang_res = {}
    for lg in ['en', 'ja', 'zh', 'th', 'vi', 'es', 'ko']:
        click(pg2, '#v428Cust [data-v428-clang="%s"]' % lg); pg2.wait_for_timeout(220)
        lang_res[lg] = J(pg2, "(function(){ return { order: (document.getElementById('v428COrder')||{}).textContent||'', cart: (document.getElementById('v428CCartBtn')||{}).textContent||'', on: (document.querySelector('#v428Cust .v428CLang.on')||{}).getAttribute('data-v428-clang') }; })()")
    check('②-3 7개 국어 즉시 전환 — en Place order/Cart · ja 注文する/カート · zh 下单 · th สั่งอาหาร · vi Đặt món · es Pedir · ko 주문하기',
          lang_res['en']['order'] == 'Place order' and lang_res['en']['cart'] == 'Cart' and lang_res['ja']['order'] == '注文する' and lang_res['zh']['order'] == '下单'
          and lang_res['th']['order'] == 'สั่งอาหาร' and lang_res['vi']['order'] == 'Đặt món' and lang_res['es']['order'] == 'Pedir' and lang_res['ko']['order'] == '주문하기', lang_res)

    # English 로 라멘 옵션 선택 → 담기 → 주문하기
    click(pg2, '#v428Cust [data-v428-clang="en"]'); pg2.wait_for_timeout(250)
    click(pg2, '#v428Cust [data-v428-citem="itm_ramen"]'); pg2.wait_for_timeout(350)
    co0 = J(pg2, """(function(){ var p=document.getElementById('v428CustOpt'); return { shown: !!p, title: p? p.querySelector('.v428COvHead b').textContent : '',
      groups: [].map.call(document.querySelectorAll('#v428CustOpt .v428OGrpT b'), function(b){return b.textContent;}), total: (document.getElementById('v428COptTotal')||{}).textContent||'',
      add: (document.getElementById('v428CAdd')||{}).textContent||'', on: [].map.call(document.querySelectorAll('#v428CustOpt .v428OptBtn.on'), function(b){return b.getAttribute('data-v428-copt');}) }; })()""")
    check('②-4 라멘 탭 → 손님 옵션 패널(Choose options) · 사이즈/맵기/토핑 · 기본 선택 · 합계 300 THB · [Add to cart]',
          co0['shown'] and co0['groups'] == ['사이즈', '맵기', '토핑'] and co0['total'] == '300 THB' and co0['add'] == 'Add to cart'
          and co0['on'] == ['g_size|o_s1', 'g_spice|o_p1'], co0)
    click(pg2, '#v428CustOpt [data-v428-copt="g_size|o_s2"]'); pg2.wait_for_timeout(220)
    click(pg2, '#v428CustOpt [data-v428-copt="g_top|o_t1"]'); pg2.wait_for_timeout(300)
    co1 = J(pg2, "(function(){ return { total: (document.getElementById('v428COptTotal')||{}).textContent||'' }; })()")
    check('②-5 손님 옵션 선택 → 추가금 합산 300+100(라지)+50(치즈) = 450 THB', co1['total'] == '450 THB', co1)
    shot(pg2, 'v428_04_customer_qr_390.png')
    click(pg2, '#v428CAdd'); pg2.wait_for_timeout(350)
    ca = J(pg2, """(function(){ var d=document.getElementById('v428Cust'); return { optGone: !document.getElementById('v428CustOpt'), info: (document.getElementById('v428CInfo')||{}).textContent||'',
      art: (document.getElementById('v428CArt')||{}).textContent||'', cart: jb428Rest.customer.cart().map(function(x){return { name:x.name, price:x.price, qty:x.qty, opts:(x.options||[]).length }; }) }; })()""")
    check('②-6 [Add to cart] → 장바구니 1줄(라멘 · 라지/안 맵게/치즈 · 450 THB · 옵션 3개) · 하단 1 · 450 THB · 옵션 패널 닫힘',
          ca['optGone'] and '라지' in ca['cart'][0]['name'] and '치즈' in ca['cart'][0]['name'] and ca['cart'][0]['price'] == 450 and ca['cart'][0]['opts'] == 3
          and '450 THB' in ca['info'] and '1' in ca['info'], ca)

    # 주문하기 → 주방 큐 즉시 반영
    click(pg2, '#v428COrder'); pg2.wait_for_timeout(550)
    od = J(pg2, """(function(){ var st=JSON.parse(localStorage.getItem('jb428_rest_v1')||'{}')['shp_my']||{}; var tks=st.tickets||[]; var tk=tks[0]||{};
      var t3=(st.tables||[]).filter(function(x){return x.id==='tb3';})[0]||{};
      return { done: (document.getElementById('v428CDone')||{}).textContent||'', doneEn: 'Order sent to kitchen', n: tks.length, tk: { id: tk.id, status: tk.status, badge: tk.badge, tableId: tk.tableId, items: (tk.items||[]).map(function(i){return { name:i.name, qty:i.qty, price:i.price }; }) },
        t3: { st: t3.status, tk: t3.ticketId }, cart: jb428Rest.customer.cart().length, pending: jb428Rest.kitchen.pending() }; })()""")
    check('②-7 [Place order] → 완료 안내(Order sent to kitchen) · 주방 티켓 즉시 생성(테이블 3 · 접수 · 워크인 · 라멘 450) · 테이블 3 이용 중 · 장바구니 비움',
          od['done'] == 'Order sent to kitchen' and od['n'] == 1 and od['tk']['status'] == 'received' and od['tk']['badge'] == 'walkin' and od['tk']['tableId'] == 'tb3'
          and len(od['tk']['items']) == 1 and od['tk']['items'][0]['price'] == 450 and od['t3']['st'] == 'busy' and od['t3']['tk'] == od['tk']['id']
          and od['cart'] == 0 and od['pending'] == 1, od)

    # 미리보기 닫기 → 주방 탭에서 그 티켓이 보인다
    click(pg2, '#v428CustClose'); pg2.wait_for_timeout(400)
    back = J(pg2, "(function(){ return { custHidden: document.getElementById('v428Cust').hidden, overlay: !document.getElementById('v428Rest').hidden }; })()")
    click(pg2, '#v428Rest [data-v428-tab="kitchen"]'); pg2.wait_for_timeout(450)
    kd = J(pg2, """(function(){ var cards=[].slice.call(document.querySelectorAll('#v428Kitchen [data-v428-ticket]')); return { n: cards.length,
      txt: cards[0]? cards[0].textContent : '', title: cards[0]? cards[0].querySelector('.v428KtTop b').textContent : '', status: cards[0]? cards[0].getAttribute('data-v428-tkstatus') : '',
      badge: cards[0]? cards[0].querySelector('.v428Badge').textContent : '', sum: cards[0]? cards[0].querySelector('.v428KtSum').textContent : '' }; })()""")
    check('②-8 미리보기 닫기 → 주방 탭에 손님 QR 주문이 즉시 표시 — 3번 · 워크인 · 접수 · 라멘(라지/치즈) 450 THB · 1장',
          back['custHidden'] and back['overlay'] and kd['n'] == 1 and kd['title'] == '3번' and kd['badge'] == '워크인' and kd['status'] == 'received'
          and '라지' in kd['txt'] and '치즈' in kd['txt'] and kd['sum'] == '450 THB', {'back': back, 'kd': kd})

    # 390 오버레이 메뉴 옵션 탭 가로 넘침 0
    click(pg2, '#v428Rest [data-v428-tab="menu"]'); pg2.wait_for_timeout(350)
    ov2 = J(pg2, "(function(){ var c=document.getElementById('v428Card'); return { sw: c.scrollWidth, cw: c.clientWidth, groups: document.querySelectorAll('#v428Rest .v428Grp').length, save: !!document.getElementById('v428OptSave') }; })()")
    check('②-9 390 메뉴 옵션 탭 — 그룹 3개·저장 버튼 · 가로 넘침 0', ov2['sw'] <= ov2['cw'] + 1 and ov2['groups'] == 3 and ov2['save'], ov2)

    check('②-10 pageerror / console error 0 (390 오너 전체 흐름)', len(errs2) == 0 and len(cerrs2) == 0, {'errs': errs2[:4], 'cerrs': cerrs2[:4]})
    ctx2.close()
    br.close()

# ============================================================================
#  결과
# ============================================================================
print('\n============================================')
print('v428_restaurant QA — PASS %d / FAIL %d' % (PASS, FAIL))
if FAILS:
    print('FAILS:')
    for f in FAILS: print(' - ' + f)
print('shots: ' + ', '.join(sorted(os.listdir(SHOTS))))
sys.exit(1 if FAIL else 0)
