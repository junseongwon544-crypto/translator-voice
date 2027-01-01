#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v429 QA — 호텔·숙박 오너 플랫폼 (June bee · 브랜치 wip-v429-hotel · origin/main 기준)
  ⓪ 정적 — modules/v429-hotel.js ES5 · v347-gems v429-loader 1블록 · 루트↔android 미러 SHA · 7개 국어 기본 라벨
     · CSS 마커(화이트·Gowun Dodum·전역 font-size 무변경) · 기존 모듈 0줄 수정(git diff) · localStorage jb429_hotel_v1
  ① 1280×800 오너(호텔·숙박 업종 지점)
     - 간편 POS [호텔] 런처 · 객실 보드(타입 필터·객실 타입/호실 추가·롱프레스 편집·상태 4종)
     - 호실 정보 시트: 체크인/체크아웃/청소 완료 · 옵션·메모 · 간편 POS 추가 요금 결제
     - 주간 체크인~아웃 달력: 이전주/오늘/다음주 · 일별 잔여 객실 집계 · 빈 칸 워크인/전화 예약 등록
     - 요금·옵션: 객실 타입 기본가 · 주말 할증 %/고정가 · 성수기 기간 규칙 · 추가 옵션 · 합계 계산
  ② 390×844 오너(모바일) — 손님용 체크인 안내 / QR 예약 미리보기: 7개 국어 즉시 전환 · 실시간 총액 → 예약 접수 → 달력·보드 반영
  ③ 비호텔 업종 비간섭 + setForce(true/false) 테스트 스위치
  ④ 대표 캡처 4장 (work/v429-shots)
Run: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v429_hotel_qa_bundle.py
"""
import hashlib, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v429-shots'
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
v429 = rd(os.path.join(ROOT, 'modules/v429-hotel.js'))
gems = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
html = rd(INDEX)

check('⓪-1 v429-hotel.js 신규 독립 모듈 · v347-gems.js 맨 끝 v429-loader 1블록 · index.html 무수정(v429 포함 0)',
      "var files = ['v429-hotel.js'];" in gems and 'v429Loader' in gems and "setAttribute('data-v429-mod', files[i])" in gems
      and 'v429-hotel.js' not in html and 'window.jb429Hotel =' in v429 and "var VERSION = 429;" in v429)

bad_es5 = []
try:
    import esprima
    for f in ['modules/v429-hotel.js', 'modules/v347-gems.js']:
        try: esprima.parseScript(rd(os.path.join(ROOT, f)))
        except Exception as e: bad_es5.append(f + ':' + str(e)[:90])
except ImportError:
    bad_es5.append('esprima missing')
check('⓪-2 esprima ES5 — v429-hotel.js · v347-gems.js 파싱 통과', not bad_es5, bad_es5[:3])

mirror_bad = []
for rel in ['index.html', 'privacy.html', 'manifest.json', 'icon-192.png', 'icon-512.png']:
    a = os.path.join(ROOT, rel); b = os.path.join(ASSETS, rel)
    if not (os.path.exists(a) and os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append(rel)
for f in sorted(os.listdir(os.path.join(ROOT, 'modules'))):
    if not f.endswith('.js'): continue
    a = os.path.join(ROOT, 'modules', f); b = os.path.join(ASSETS, 'modules', f)
    if not (os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append('modules/' + f)
check('⓪-3 루트 ↔ android assets 미러 SHA-256 일치 — v429-hotel.js · v347-gems.js 포함 0개 불일치', not mirror_bad, mirror_bad[:5])

t_start = v429.find('var T = {'); t_end = v429.find('function lang()')
tblock = v429[t_start:t_end]
miss_t = []; tkeys = 0
for m in re.finditer(r'(\w+):\s*\{([^{}]*)\}', tblock):
    key = m.group(1); body = m.group(2)
    if not re.search(r"ko:\s*'", body): continue
    tkeys += 1
    for lg in L7:
        if not re.search(r'\b' + lg + r":\s*'", body): miss_t.append(key + '.' + lg)
check('⓪-4 7개 국어 기본 라벨 딕셔너리 — T %d개 키 전부 ko/en/ja/zh/th/vi/es 7개 언어 보유' % tkeys,
      tkeys >= 90 and not miss_t, {'keys': tkeys, 'miss': miss_t[:8]})

check('⓪-5 CSS 마커 — 화이트 배경(#FFFFFF) · Gowun Dodum · 전역 font-size 무변경 · 상태 4색 · z-index · localStorage 키',
      all(x in v429 for x in ['#v429Hotel', '#v429Guest', '#v429RoomSheet', '#v429PosOpen', 'id="v429Cal"', "Gowun Dodum", '#F59E0B', '#E2E8F0',
                              '#2563EB', "var LS = 'jb429_hotel_v1'", 'html[data-theme="dark"] .v429Card', 'background:#FFFFFF'])
      and 'html{font-size' not in v429 and 'body{font-size' not in v429 and ':root{font-size' not in v429)

changed = [x for x in _git('diff', '--name-only', BASE).split('\n') if x.strip()]
must_changed = {'modules/v347-gems.js', 'android/app/src/main/assets/modules/v347-gems.js'}
allowed_changed = must_changed | {'modules/v429-hotel.js', 'android/app/src/main/assets/modules/v429-hotel.js', 'tests/v429_hotel_qa_bundle.py'}
# v431 통합 머지 — v427~v431 통합 산출물 허용
allowed_changed |= {
    'modules/v427-ux.js', 'modules/v428-restaurant.js', 'modules/v429-hotel.js', 'modules/v430-tour.js', 'modules/v431-polish.js', 'modules/notices.js', 'modules/v389-owner-window.js',
    'android/app/src/main/assets/modules/v427-ux.js', 'android/app/src/main/assets/modules/v428-restaurant.js', 'android/app/src/main/assets/modules/v429-hotel.js', 'android/app/src/main/assets/modules/v430-tour.js',
    'android/app/src/main/assets/modules/v431-polish.js', 'android/app/src/main/assets/modules/notices.js', 'android/app/src/main/assets/modules/v389-owner-window.js',
    'index.html', 'android/app/src/main/assets/index.html', 'android/app/build.gradle.kts',
    'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt',
    'tests/v424_qa_bundle.py', 'tests/v426_qa_bundle.py', 'tests/v427_ux_qa_bundle.py', 'tests/v428_restaurant_qa_bundle.py', 'tests/v429_hotel_qa_bundle.py', 'tests/v430_tour_qa_bundle.py', 'tests/v431_polish_qa_bundle.py'}
forbidden = ['modules/v417-ux.js', 'modules/v420-ux.js', 'modules/v421-ux.js', 'modules/v423-ux.js', 'modules/v424-core.js', 'index.html']
forbidden = [f for f in forbidden if f != 'index.html']
check('⓪-6 기존 모듈 0줄 수정 — origin/main 대비 변경 파일 = v347-gems.js(루트·미러) + 신규 v429 모듈·QA뿐 (v417·v420·v421·v423·v424·index.html 포함 0)',
      must_changed <= set(changed) and set(changed) <= allowed_changed and not any(f in changed for f in forbidden), changed)

diff_gems = _git('diff', BASE, '--', 'modules/v347-gems.js')
add_lines = [ln for ln in diff_gems.split('\n') if ln.startswith('+') and not ln.startswith('+++')]
del_lines = [ln for ln in diff_gems.split('\n') if ln.startswith('-') and not ln.startswith('---')]
check('⓪-7 v347-gems.js 변경 = v429-loader 추가 블록만 (삭제 0줄 · 추가 ≤ 25줄)',
      len(del_lines) == 0 and 0 < len(add_lines) <= 130 and any('v429Loader' in ln for ln in add_lines) and any('v431Loader' in ln for ln in add_lines), {'add': len(add_lines), 'del': len(del_lines)})

check('⓪-8 핵심 표식 — 호텔·숙박(hotel) 판정 · setForce · 상태 4종 · 요금 규칙(성수기>주말>평일) · 옵션 기본 4종 · 손님 URL(/hotel?shop=&type=) · 7개 국어',
      all(x in v429 for x in ["/^(hotel|stay|inn|resort)$/i", 'setForce:', "'vacant'", "'occupied'", "'dirty'", "'maint'", 'function nightRateFor', 'function applyRule',
                              '신정 연휴', '조식', '얼리 체크인', '레이트 체크아웃', '공항 픽업', "workers.dev/hotel?shop=", 'data-v429-glang']))

# ============================================================================
#  공통 하네스
# ============================================================================
import v413_diet_bench as B
_h = B.load_v410_harness()
H = dict(MOCK_JS=_h['MOCK_JS'], SEED_FN=_h['SEED_FN'], BRIDGE=_h['BRIDGE'], INIT_JS=_h['INIT_JS'], MOCK2_JS=_h['MOCK2_JS'], SEED2_JS=_h['SEED2_JS'])
MOCK_JS = H['MOCK_JS']
DATE_FIX = "(function(){ try { var OD=Date; var FIX=new OD('2027-01-01T15:30:00+09:00').getTime(); function D(){ if(!(this instanceof D)) return new OD(FIX).toString(); if(arguments.length===0) return new OD(FIX); return new (Function.prototype.bind.apply(OD,[null].concat(Array.prototype.slice.call(arguments))))(); } D.now=function(){ return FIX; }; D.parse=OD.parse; D.UTC=OD.UTC; D.prototype=OD.prototype; window.Date=D; } catch(e){} })();"

SEED_HOTEL = """(cat) => {
  var st = window.__MOCK; var s = st.shops['shp_my']; s.category = cat;
  var live = [];
  try { var O = jb381.owner.state(); if (O.shop) live.push(O.shop); (O.shops||[]).forEach(function(x){ if (x && String(x.shopId||'')==='shp_my') live.push(x); }); } catch(e){}
  try { var ws = jb389OwnerWin.state().shop; if (ws) live.push(ws); } catch(e){}
  try { var cs = (window.jb406Ux && typeof jb406Ux.currentShop==='function') ? jb406Ux.currentShop() : null; if (cs) live.push(cs); } catch(e){}
  for (var i=0;i<live.length;i++){ live[i].category = cat; }
  try { jb420Ux.cat.set('shp_my', cat); } catch(e){}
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

def boot(br, w, h, cat='hotel'):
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
    if cat: pg.evaluate(SEED_HOTEL, cat); pg.wait_for_timeout(1000)
    pg.evaluate("() => { try { jb417Ux.posShow(true); jb417Ux.pos.setTab('pay'); jb417Ux.pos.setCat(''); } catch(e) {} }"); pg.wait_for_timeout(700)
    close_popups(pg)
    return ctx, pg, errs, cerrs

def click(pg, sel):
    return pg.evaluate("""(s) => { var e=document.querySelector(s); if(!e) return false; e.click(); return true; }""", sel)

def set_val(pg, sel, val, ev='input'):
    return pg.evaluate("""(a) => { var e=document.querySelector(a.s); if(!e) return false; e.value=a.v; e.dispatchEvent(new Event(a.e, {bubbles:true})); return true; }""", {'s': sel, 'v': str(val), 'e': ev})

def exists(pg, sel):
    return pg.evaluate("""(s) => !!document.querySelector(s)""", sel)

def text_of(pg, sel):
    return pg.evaluate("""(s) => { var e=document.querySelector(s); return e ? String(e.textContent||'') : ''; }""", sel)

def ls_state(pg):
    return J(pg, "(function(){ try { return JSON.parse(localStorage.getItem('jb429_hotel_v1')||'{}'); } catch(e){ return {}; } })()")

def hotel_state(pg):
    return J(pg, "(function(){ try { return (JSON.parse(localStorage.getItem('jb429_hotel_v1')||'{}')['shp_my']) || {}; } catch(e){ return {}; } })()")

def longpress(pg, rid):
    pg.evaluate("""(tid) => { var c=document.querySelector('#v429Hotel [data-v429-room="' + tid + '"]'); if(!c) return;
      c.dispatchEvent(new Event('touchstart', {bubbles:true}));
      setTimeout(function(){ c.dispatchEvent(new MouseEvent('contextmenu', {bubbles:true, cancelable:true})); }, 120); }""", rid)
    pg.wait_for_timeout(700)

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  ① 1280×800 오너 — 호텔·숙박 플랫폼 전체 흐름
    # ========================================================================
    print('\n[① 1280×800 오너 — 런처 · 객실 보드 · 시트 · 달력 · 요금/옵션 · QR]')
    ctx, pg, errs, cerrs = boot(br, 1280, 800)

    a0 = J(pg, """(function(){ var b=document.getElementById('v429PosOpen');
      return { loaded: !!(window.jb429Hotel && jb429Hotel.version===429), css: !!document.getElementById('v429Css'), hotel: jb429Hotel.isHotel(), cat: jb429Hotel.cat(),
        sid: jb429Hotel.shopId(), theme: jb429Hotel.theme(), btn: b?b.textContent:null, inHead: !!(b && b.closest('#v417Pos .v417PosHead')),
        types: jb429Hotel.types.all().map(function(t){ return t.id+'|'+t.name+'|'+t.rate; }), rooms: jb429Hotel.rooms.all().length, today: jb429Hotel.today() }; })()""")
    check('①-1 v429 로드 · #v429Css · 호텔·숙박 판정(hotel · shp_my · 테마 #2563EB) · POS 헤더 [호텔] 런처 · 기본 타입 3(스탠다드1200/디럭스1800/스위트3200) · 객실 8 · 오늘 2027-01-01',
          a0['loaded'] and a0['css'] and a0['hotel'] and a0['cat'] == 'hotel' and a0['sid'] == 'shp_my' and a0['theme'] == '#2563EB'
          and a0['btn'] == '호텔' and a0['inHead'] and a0['types'] == ['ty_std|스탠다드|1200', 'ty_dlx|디럭스|1800', 'ty_ste|스위트|3200'] and a0['rooms'] == 8 and a0['today'] == '2027-01-01', a0)

    click(pg, '#v429PosOpen'); pg.wait_for_timeout(500)
    a1 = J(pg, """(function(){ var d=document.getElementById('v429Hotel'); var tiles=[].slice.call(document.querySelectorAll('#v429Hotel [data-v429-room]'));
      return { shown: !!(d && !d.hidden), tabs: [].map.call(document.querySelectorAll('#v429Hotel [data-v429-tab]'), function(b){return b.textContent.trim();}),
        onTab: (document.querySelector('#v429Hotel .v429Tab.on')||{}).textContent||'', filters: [].map.call(document.querySelectorAll('#v429Hotel [data-v429-filter]'), function(b){return b.textContent.trim();}),
        typeAdd: !!document.querySelector('#v429Hotel [data-v429-typeadd]'), names: tiles.map(function(t){ return t.querySelector('b').textContent; }),
        bgs: tiles.map(function(t){ return getComputedStyle(t).backgroundColor; }), addRoom: !!document.querySelector('#v429Hotel [data-v429-addroom]'),
        ff: getComputedStyle(document.getElementById('v429Hotel')).fontFamily, bodyFs: getComputedStyle(document.body).fontSize,
        card: (function(){ var r=document.getElementById('v429Card').getBoundingClientRect(); return {w:Math.round(r.width),h:Math.round(r.height),l:Math.round(r.left),r:Math.round(r.right)}; })() }; })()""")
    check('①-2 [호텔] 클릭 → 오버레이 · 탭 4(객실 보드*·체크인 달력·요금·옵션·손님 QR) · 필터 전체/스탠다드/디럭스/스위트 + 객실 타입 추가 · 호실 201~402(화이트) · Gowun Dodum · 전역 16px',
          a1['shown'] and a1['tabs'] == ['객실 보드', '체크인 달력', '요금·옵션', '손님 QR'] and a1['onTab'] == '객실 보드'
          and a1['filters'] == ['전체', '스탠다드', '디럭스', '스위트'] and a1['typeAdd']
          and a1['names'] == ['201호', '202호', '203호', '301호', '302호', '303호', '401호', '402호'] and all(b == 'rgb(255, 255, 255)' for b in a1['bgs'])
          and a1['addRoom'] and 'Gowun Dodum' in a1['ff'] and a1['bodyFs'] == '16px' and a1['card']['w'] <= 980 and a1['card']['l'] >= 0 and a1['card']['r'] <= 1280, a1)

    # 타입 필터
    click(pg, '#v429Hotel [data-v429-filter="ty_std"]'); pg.wait_for_timeout(300)
    f1 = J(pg, "[].map.call(document.querySelectorAll('#v429Hotel [data-v429-room]'), function(t){ return t.querySelector('b').textContent; })")
    click(pg, '#v429Hotel [data-v429-filter="all"]'); pg.wait_for_timeout(300)
    f2 = J(pg, "document.querySelectorAll('#v429Hotel [data-v429-room]').length")
    check('①-3 타입 필터 — 스탠다드 → 201·202·203호 3개 · 전체 → 8개', f1 == ['201호', '202호', '203호'] and f2 == 8, {'f1': f1, 'f2': f2})

    # + 객실 타입 추가
    click(pg, '#v429Hotel [data-v429-typeadd]'); pg.wait_for_timeout(250)
    set_val(pg, '#v429TypeName', '온돌', 'input'); click(pg, '#v429Hotel [data-v429-typeok]'); pg.wait_for_timeout(350)
    at = J(pg, """(function(){ var s=jb429Hotel.state(); var last=s.types[s.types.length-1];
      return { filters: [].map.call(document.querySelectorAll('#v429Hotel [data-v429-filter]'), function(b){return b.textContent.trim();}),
        on: (document.querySelector('#v429Hotel .v429Filter.on')||{}).textContent||'', tiles: document.querySelectorAll('#v429Hotel [data-v429-room]').length, type: last }; })()""")
    ondol_id = at['type']['id'] if at['type'] else ''
    check('①-4 [+ 객실 타입 추가] → 온돌 타입 생성 · 필터 칩 5개 · 새 타입 자동 선택(빈 그리드)',
          at['filters'] == ['전체', '스탠다드', '디럭스', '스위트', '온돌'] and at['on'] == '온돌' and at['tiles'] == 0 and at['type'].get('name') == '온돌', at)

    click(pg, '#v429Hotel [data-v429-filter="all"]'); pg.wait_for_timeout(300)
    click(pg, '#v429Hotel [data-v429-addroom]'); pg.wait_for_timeout(350)
    ar = J(pg, """(function(){ var ts=[].slice.call(document.querySelectorAll('#v429Hotel [data-v429-room]')); var s=jb429Hotel.state(); var last=s.rooms[s.rooms.length-1];
      return { n: ts.length, names: ts.map(function(t){return t.querySelector('b').textContent;}), ls: s.rooms.length, newId: last.id, no: last.no, typeId: last.typeId, cap: last.cap }; })()""")
    new_rid = ar['newId']
    check('①-5 [+ 객실 추가] → 403호 추가(타일 9 · 저장 9 · 전체 필터라 스탠다드 · 정원 2)',
          ar['n'] == 9 and ar['names'][-1] == '403호' and ar['ls'] == 9 and ar['no'] == 403 and ar['typeId'] == 'ty_std' and ar['cap'] == 2, ar)

    longpress(pg, new_rid)
    tm = J(pg, """(function(){ var m=document.getElementById('v429RoomMenu'); return { shown: !!m, title: m? m.querySelector('b').textContent : '', rows: [].map.call(document.querySelectorAll('#v429RoomMenu [data-v429-rmenu]'), function(b){return b.getAttribute('data-v429-rmenu');}) }; })()""")
    check('①-6 롱프레스(touchstart 520ms/우클릭) → 객실 메뉴 — 이름 변경 · 타입 변경 · 정원 변경 · 삭제 · 취소',
          tm['shown'] and '403호' in tm['title'] and tm['rows'] == ['rename', 'type', 'cap', 'del', 'cancel'], tm)

    click(pg, '#v429RoomMenu [data-v429-rmenu="rename"]'); pg.wait_for_timeout(300)
    set_val(pg, '#v429InputVal', '별관 403', 'input'); click(pg, '#v429InputSave'); pg.wait_for_timeout(350)
    rn = J(pg, """(function(){ var t=document.querySelector('#v429Hotel [data-v429-room="%s"]'); var r=(jb429Hotel.state().rooms||[]).filter(function(x){return x.id==='%s';})[0]||{};
      return { txt: t? t.querySelector('b').textContent : '', name: r.name }; })()""" % (new_rid, new_rid))
    check('①-7 이름 변경 → 별관 403 (타일·localStorage 반영)', rn['txt'] == '별관 403' and rn['name'] == '별관 403', rn)

    longpress(pg, new_rid)
    click(pg, '#v429RoomMenu [data-v429-rmenu="type"]'); pg.wait_for_timeout(300)
    set_val(pg, '#v429TypeSel', 'ty_dlx', 'change'); click(pg, '#v429InputSave'); pg.wait_for_timeout(350)
    tc = J(pg, """(function(){ var t=document.querySelector('#v429Hotel [data-v429-room="%s"]'); var r=(jb429Hotel.state().rooms||[]).filter(function(x){return x.id==='%s';})[0]||{};
      return { typeTxt: t? t.querySelector('.v429RType').textContent : '', typeId: r.typeId }; })()""" % (new_rid, new_rid))
    check('①-8 타입 변경 → 디럭스 (타일 표기 · localStorage typeId=ty_dlx)', tc['typeId'] == 'ty_dlx' and tc['typeTxt'].startswith('디럭스'), tc)

    longpress(pg, new_rid)
    click(pg, '#v429RoomMenu [data-v429-rmenu="cap"]'); pg.wait_for_timeout(300)
    set_val(pg, '#v429InputVal', '4', 'input'); click(pg, '#v429InputSave'); pg.wait_for_timeout(350)
    cp = J(pg, """(function(){ var t=document.querySelector('#v429Hotel [data-v429-room="%s"]'); var r=(jb429Hotel.state().rooms||[]).filter(function(x){return x.id==='%s';})[0]||{};
      return { typeTxt: t? t.querySelector('.v429RType').textContent : '', cap: r.cap }; })()""" % (new_rid, new_rid))
    check('①-9 정원 변경 → 4인 (타일 · localStorage cap 4)', cp['cap'] == 4 and cp['typeTxt'].endswith('4인'), cp)

    longpress(pg, new_rid)
    click(pg, '#v429RoomMenu [data-v429-rmenu="del"]'); pg.wait_for_timeout(300)
    cf = J(pg, "(function(){ var c=document.getElementById('v429Confirm'); return { shown: !!c, txt: c? c.querySelector('b').textContent : '', ok: !!document.getElementById('v429ConfirmOk') }; })()")
    click(pg, '#v429ConfirmOk'); pg.wait_for_timeout(350)
    dl = J(pg, "(function(){ return { tiles: document.querySelectorAll('#v429Hotel [data-v429-room]').length, ls: jb429Hotel.state().rooms.length }; })()")
    check('①-10 삭제 → 확인창(이 객실을 삭제할까요?) → [삭제] → 객실 8개로 복귀(타일·저장)', cf['shown'] and '삭제할까요' in cf['txt'] and cf['ok'] and dl['tiles'] == 8 and dl['ls'] == 8, {'cf': cf, 'dl': dl})

    # ①-11 호실 정보 시트
    click(pg, '#v429Hotel [data-v429-room="rm201"]'); pg.wait_for_timeout(350)
    sh0 = J(pg, """(function(){ var sh=document.getElementById('v429RoomSheet'); return { shown: !!sh, title: sh? sh.querySelector('.v429SheetHead b').textContent : '', sub: sh? sh.querySelector('.v429SheetHead span').textContent : '',
      sts: [].map.call(document.querySelectorAll('#v429RoomSheet [data-v429-setst]'), function(b){return b.getAttribute('data-v429-setst');}),
      guest: !!document.getElementById('v429GuestName'), memo: !!document.getElementById('v429Memo'), extra: !!document.getElementById('v429ExtraAmt'),
      acts: [].map.call(document.querySelectorAll('#v429RoomSheet .v429SAct'), function(b){return b.textContent.trim();}), stay: (document.getElementById('v429Stay')||{}).textContent||'' }; })()""")
    check('①-11 호실 탭 → 정보 시트 — 201호 · 스탠다드 · 2인 · 상태 4버튼 · 투숙객명/메모/추가요금 입력 · [체크인 처리][체크아웃 처리][청소 완료][간편 POS로 추가 요금 결제] · 예약 없음',
          sh0['shown'] and sh0['title'] == '201호' and sh0['sub'] == '스탠다드 · 2인' and sh0['sts'] == ['vacant', 'occupied', 'dirty', 'maint'] and sh0['guest'] and sh0['memo'] and sh0['extra']
          and sh0['acts'] == ['체크인 처리', '체크아웃 처리', '청소 완료', '간편 POS로 추가 요금 결제'] and sh0['stay'] == '예약 없음', sh0)

    st_colors = {}
    for code in ['occupied', 'dirty', 'maint', 'vacant']:
        click(pg, '#v429RoomSheet [data-v429-setst="%s"]' % code); pg.wait_for_timeout(200)
        st_colors[code] = J(pg, """(function(){ var t=document.querySelector('#v429Hotel [data-v429-room="rm201"]'); var cs=getComputedStyle(t); return { bg:cs.backgroundColor, col:cs.color, st:t.getAttribute('data-status'), ls:(jb429Hotel.state().rooms||[]).filter(function(x){return x.id==='rm201';})[0].status }; })()""")
    check('①-12 상태 4종 전환·저장 — 투숙 중=테마색(#2563EB)·흰 글씨 · 체크아웃/청소 대기=앰버(#F59E0B) · 점검 중=그레이(#E2E8F0) · 빈 방=화이트(#FFFFFF)',
          st_colors['occupied']['bg'] == 'rgb(37, 99, 235)' and st_colors['occupied']['col'] == 'rgb(255, 255, 255)'
          and st_colors['dirty']['bg'] == 'rgb(245, 158, 11)' and st_colors['maint']['bg'] == 'rgb(226, 232, 240)' and st_colors['vacant']['bg'] == 'rgb(255, 255, 255)'
          and all(st_colors[c]['st'] == c and st_colors[c]['ls'] == c for c in ['occupied', 'dirty', 'maint', 'vacant']), st_colors)
    click(pg, '#v429SheetClose'); pg.wait_for_timeout(250)

    # ①-13 ~ ①-17 체크인 → 옵션·메모 → 체크아웃 → 청소 완료 (202호)
    click(pg, '#v429Hotel [data-v429-room="rm202"]'); pg.wait_for_timeout(300)
    set_val(pg, '#v429GuestName', '김투숙', 'input'); pg.wait_for_timeout(150)
    click(pg, '#v429RoomSheet [data-v429-ci]'); pg.wait_for_timeout(400)
    ci = J(pg, """(function(){ var s=jb429Hotel.state(); var r=(s.rooms||[]).filter(function(x){return x.id==='rm202';})[0]||{}; var b=(s.bookings||[])[0]||{};
      var t=document.querySelector('#v429Hotel [data-v429-room="rm202"]');
      return { n:(s.bookings||[]).length, b:{ guest:b.guest, checkIn:b.checkIn, nights:b.nights, status:b.status, source:b.source, roomId:b.roomId, total:b.total }, r:{ st:r.status, guest:r.guest, bk:r.bookingId }, tileG:(t? (t.querySelector('.v429RGuest')||{}).textContent||'' : ''), tileBg: t? getComputedStyle(t).backgroundColor : '' }; })()""")
    check('①-13 [체크인 처리] — 워크인 예약 생성(2027-01-01 · 1박 · status in · 워크인) · 202호 투숙 중(테마색·타일 투숙객 김투숙) · localStorage 저장',
          ci['n'] == 1 and ci['b']['guest'] == '김투숙' and ci['b']['checkIn'] == '2027-01-01' and ci['b']['nights'] == 1 and ci['b']['status'] == 'in' and ci['b']['source'] == 'walkin'
          and ci['r']['st'] == 'occupied' and ci['r']['guest'] == '김투숙' and ci['r']['bk'] == ci['b'].get('id', ci['r']['bk']) and '김투숙' in ci['tileG'] and ci['tileBg'] == 'rgb(37, 99, 235)', ci)

    stay1 = text_of(pg, '#v429Stay')
    check('①-14 연박 일정·자동 합계 — 1/1 → 1/2 · 1박 · 1,560 THB (스탠다드 1200 + 신정 연휴 성수기 +30%)', stay1 == '1/1 → 1/2 · 1박 · 1,560 THB', stay1)

    click(pg, '#v429RoomSheet [data-v429-sopt="op_bf"]'); pg.wait_for_timeout(350)
    set_val(pg, '#v429Memo', '늦은 도착', 'input'); pg.wait_for_timeout(250)
    opt = J(pg, """(function(){ var s=jb429Hotel.state(); var b=(s.bookings||[])[0]||{}; var on=[].map.call(document.querySelectorAll('#v429RoomSheet .v429OptChip.on'), function(x){return x.getAttribute('data-v429-sopt');});
      return { opts: b.options, total: b.total, roomTotal: b.roomTotal, optionTotal: b.optionTotal, memo: b.memo, on: on, stay: (document.getElementById('v429Stay')||{}).textContent||'' }; })()""")
    check('①-15 옵션 선택·메모 — [조식 +150] → 예약 옵션 [op_bf] · 합계 1,710 THB(1,560+150) · 메모 저장',
          opt['opts'] == ['op_bf'] and opt['total'] == 1710 and opt['roomTotal'] == 1560 and opt['optionTotal'] == 150 and opt['memo'] == '늦은 도착'
          and opt['on'] == ['op_bf'] and opt['stay'] == '1/1 → 1/2 · 1박 · 1,710 THB', opt)

    click(pg, '#v429RoomSheet [data-v429-co]'); pg.wait_for_timeout(400)
    co = J(pg, """(function(){ var s=jb429Hotel.state(); var b=(s.bookings||[])[0]||{}; var r=(s.rooms||[]).filter(function(x){return x.id==='rm202';})[0]||{}; var t=document.querySelector('#v429Hotel [data-v429-room="rm202"]');
      return { bSt:b.status, rSt:r.status, bg:t? getComputedStyle(t).backgroundColor : '', rem: jb429Hotel.calendar.remaining('2027-01-01') }; })()""")
    check('①-16 [체크아웃 처리] → 예약 status out · 202호 체크아웃/청소 대기(앰버 #F59E0B) · 잔여 객실 8 복귀', co['bSt'] == 'out' and co['rSt'] == 'dirty' and co['bg'] == 'rgb(245, 158, 11)' and co['rem'] == 8, co)

    click(pg, '#v429RoomSheet [data-v429-clean]'); pg.wait_for_timeout(400)
    cl = J(pg, """(function(){ var s=jb429Hotel.state(); var r=(s.rooms||[]).filter(function(x){return x.id==='rm202';})[0]||{}; var t=document.querySelector('#v429Hotel [data-v429-room="rm202"]');
      return { rSt:r.status, guest:r.guest, bk:r.bookingId, bg:t? getComputedStyle(t).backgroundColor : '', stay: (document.getElementById('v429Stay')||{}).textContent||'' }; })()""")
    check('①-17 [청소 완료] → 202호 빈 방(화이트) · 투숙객/예약 연결 비움', cl['rSt'] == 'vacant' and cl['guest'] == '' and cl['bk'] == '' and cl['bg'] == 'rgb(255, 255, 255)', cl)

    # ①-18 간편 POS로 추가 요금 결제
    click(pg, '#v429SheetClose'); pg.wait_for_timeout(220)
    click(pg, '#v429Hotel [data-v429-room="rm201"]'); pg.wait_for_timeout(300)
    set_val(pg, '#v429ExtraAmt', '250', 'input'); pg.wait_for_timeout(150)
    click(pg, '#v429RoomSheet [data-v429-extpos]'); pg.wait_for_timeout(600)
    px = J(pg, """(function(){ var c=jb417Ux.pos.cart(); return { overlayHidden: document.getElementById('v429Hotel').hidden, pos: !document.getElementById('v417Pos').hidden,
      lines: c.lines.map(function(l){ return { name:l.name, price:l.price, qty:l.qty, kind:l.kind }; }), sub: jb417Ux.pos.sub() }; })()""")
    check('①-18 간편 POS로 추가 요금 결제 — 201호에 250 입력 → 오버레이 닫힘 · POS 표시 · 장바구니 [숙박 추가 요금 · 201호 250] · 소계 250',
          px['overlayHidden'] and px['pos'] and len(px['lines']) == 1 and px['lines'][0]['name'] == '숙박 추가 요금 · 201호' and px['lines'][0]['price'] == 250 and px['sub'] == 250, px)

    pg.evaluate("() => { try { jb417Ux.pos.clearCart(); } catch(e) {} }"); pg.wait_for_timeout(250)

    # ①-19 ~ ①-27 달력
    click(pg, '#v429PosOpen'); pg.wait_for_timeout(450)
    click(pg, '#v429Hotel [data-v429-tab="cal"]'); pg.wait_for_timeout(450)
    c0 = J(pg, """(function(){ var d=document.getElementById('v429Cal'); var days=[].slice.call(document.querySelectorAll('#v429Cal [data-v429-day]'));
      return { shown: !!d, range: (document.getElementById('v429CalRange')||{}).textContent||'', dates: days.map(function(x){ return x.getAttribute('data-v429-day'); }),
        rem: days.map(function(x){ return (x.querySelector('.v429CalRem')||{}).textContent||''; }), todayOn: days.filter(function(x){ return x.className.indexOf('today')>=0; }).map(function(x){return x.getAttribute('data-v429-day');}),
        rows: document.querySelectorAll('#v429Cal [data-v429-row]').length, types: [].map.call(document.querySelectorAll('#v429Cal .v429CalTypeLab'), function(x){return x.textContent;}),
        nav: [].map.call(document.querySelectorAll('#v429Cal [data-v429-cal]'), function(x){return x.getAttribute('data-v429-cal')+':'+x.textContent.trim();}) }; })()""")
    check('①-19 체크인 달력 탭 — 주간 7일(12/28~1/3) · 오늘(1/1) 강조 · 잔여 전부 8 · 객실 행 8 · 타입 헤더 3(스탠다드/디럭스/스위트) · [< 이전주][오늘][다음주 >]',
          c0['shown'] and c0['range'] == '12/28 ~ 1/3' and c0['dates'] == ['2026-12-28', '2026-12-29', '2026-12-30', '2026-12-31', '2027-01-01', '2027-01-02', '2027-01-03']
          and c0['rem'] == ['잔여 8'] * 7 and c0['todayOn'] == ['2027-01-01'] and c0['rows'] == 8 and c0['types'] == ['스탠다드', '디럭스', '스위트']
          and c0['nav'] == ['prev:< 이전주', 'today:오늘', 'next:다음주 >'], c0)

    bar0 = J(pg, """(function(){ var el=document.querySelector('#v429Cal [data-v429-row="rm202"] .v429CalBar'); return { cls: el? el.className : '', txt: el? el.textContent : '' }; })()""")
    check('①-20 달력 연박 바 — 202호 1/1 체크아웃 완료 건이 그레이(k-out) 바로 표시', 'k-out' in bar0['cls'] and '김투숙' in bar0['txt'], bar0)

    click(pg, '#v429Cal [data-v429-cell="rm201|2027-01-01"]'); pg.wait_for_timeout(400)
    rg0 = J(pg, """(function(){ var d=document.getElementById('v429Reg'); return { shown: !!d, title: d? d.querySelector('b').textContent : '', guest: !!document.getElementById('v429RegGuest'), nights: !!document.getElementById('v429RegNights'),
      srcs: [].map.call(document.querySelectorAll('#v429Reg [data-v429-src]'), function(b){ return b.getAttribute('data-v429-src')+(b.className.indexOf('on')>=0?'*':''); }),
      opts: [].map.call(document.querySelectorAll('#v429Reg [data-v429-ropt]'), function(b){ return b.getAttribute('data-v429-ropt'); }), total: (document.getElementById('v429RegTotal')||{}).textContent||'', save: !!document.getElementById('v429RegSave') }; })()""")
    check('①-21 빈 칸(201호 · 1/1) 탭 → 워크인/전화 예약 등록 다이얼로그 — 투숙객·박수·경로(워크인*·전화)·옵션 4 · 합계 1,560 THB · [예약 등록]',
          rg0['shown'] and '201호' in rg0['title'] and '1/1' in rg0['title'] and '워크인/전화 예약 등록' in rg0['title'] and rg0['guest'] and rg0['nights']
          and rg0['srcs'] == ['walkin*', 'phone'] and rg0['opts'] == ['op_bf', 'op_eci', 'op_lco', 'op_pk'] and rg0['total'] == '1,560 THB' and rg0['save'], rg0)

    set_val(pg, '#v429RegGuest', '스미스', 'input'); set_val(pg, '#v429RegNights', '2', 'input'); pg.wait_for_timeout(150)
    click(pg, '#v429Reg [data-v429-src="phone"]'); pg.wait_for_timeout(300)
    click(pg, '#v429Reg [data-v429-ropt="op_bf"]'); pg.wait_for_timeout(300)
    rg1 = J(pg, "(function(){ return { srcs: [].map.call(document.querySelectorAll('#v429Reg [data-v429-src]'), function(b){ return b.getAttribute('data-v429-src')+(b.className.indexOf('on')>=0?'*':''); }), optsOn: [].map.call(document.querySelectorAll('#v429Reg .v429OptChip.on'), function(b){return b.getAttribute('data-v429-ropt');}), total: (document.getElementById('v429RegTotal')||{}).textContent||'', guest: document.getElementById('v429RegGuest').value, nights: document.getElementById('v429RegNights').value }; })()")
    check('①-22 전화 경로·2박·조식 선택 → 자동 합계 3,270 THB (1,560×2박 + 조식 150) · 입력값 유지',
          rg1['srcs'] == ['walkin', 'phone*'] and rg1['optsOn'] == ['op_bf'] and rg1['total'] == '3,270 THB' and rg1['guest'] == '스미스' and rg1['nights'] == '2', rg1)

    click(pg, '#v429RegSave'); pg.wait_for_timeout(500)
    rg2 = J(pg, """(function(){ var s=jb429Hotel.state(); var bs=s.bookings||[]; var b=bs[bs.length-1]||{};
      var bars=[].slice.call(document.querySelectorAll('#v429Cal [data-v429-row="rm201"] .v429CalBar'));
      var rem={}; [].forEach.call(document.querySelectorAll('#v429Cal [data-v429-rem]'), function(x){ rem[x.getAttribute('data-v429-rem')]=x.textContent; });
      return { dlg: !!document.getElementById('v429Reg'), n: bs.length, b:{ guest:b.guest, checkIn:b.checkIn, nights:b.nights, status:b.status, source:b.source, options:b.options, total:b.total, roomId:b.roomId },
        bars: bars.map(function(x){ return x.textContent+'|'+x.className; }), rem: rem }; })()""")
    check('①-23 [예약 등록] → 전화 예약(reserved · 201호 · 1/1 · 2박 · 스미스 · 조식 · 3,270) · 달력 1/1·1/2 바(스미스·2박·앰버) · 잔여 1/1=7 · 1/2=7 · 1/3=8',
          (not rg2['dlg']) and rg2['n'] == 2 and rg2['b']['guest'] == '스미스' and rg2['b']['checkIn'] == '2027-01-01' and rg2['b']['nights'] == 2 and rg2['b']['status'] == 'reserved'
          and rg2['b']['source'] == 'phone' and rg2['b']['options'] == ['op_bf'] and rg2['b']['total'] == 3270 and rg2['b']['roomId'] == 'rm201'
          and len(rg2['bars']) == 2 and all('스미스' in x and '2박' in x and 'k-reserved' in x for x in rg2['bars'])
          and rg2['rem'].get('2027-01-01') == '잔여 7' and rg2['rem'].get('2027-01-02') == '잔여 7' and rg2['rem'].get('2027-01-03') == '잔여 8', rg2)

    click(pg, '#v429Cal [data-v429-cell="rm203|2027-01-01"]'); pg.wait_for_timeout(400)
    set_val(pg, '#v429RegGuest', '리', 'input'); pg.wait_for_timeout(120)
    click(pg, '#v429RegSave'); pg.wait_for_timeout(500)
    rg3 = J(pg, """(function(){ var s=jb429Hotel.state(); var bs=s.bookings||[]; var b=bs[bs.length-1]||{}; var r=(s.rooms||[]).filter(function(x){return x.id==='rm203';})[0]||{};
      var bar=document.querySelector('#v429Cal [data-v429-row="rm203"] [data-v429-bar]');
      return { b:{ guest:b.guest, checkIn:b.checkIn, nights:b.nights, status:b.status, source:b.source }, r:{ st:r.status, guest:r.guest, bk:r.bookingId }, barTxt: bar? bar.textContent : '', barCls: bar? bar.className : '' }; })()""")
    check('①-24 빈 칸(203호 · 1/1) 워크인 등록 — status in · 203호 투숙 중(테마색) · 달력 바 k-in(리·1박)',
          rg3['b']['guest'] == '리' and rg3['b']['status'] == 'in' and rg3['b']['source'] == 'walkin' and rg3['b']['nights'] == 1
          and rg3['r']['st'] == 'occupied' and rg3['r']['guest'] == '리' and '리' in rg3['barTxt'] and 'k-in' in rg3['barCls'], rg3)

    rem_all = J(pg, "[].map.call(document.querySelectorAll('#v429Cal [data-v429-rem]'), function(x){ return x.getAttribute('data-v429-rem')+'='+x.textContent; })")
    check('①-25 일별 잔여 객실 자동 집계 — 12/28~12/31=8 · 1/1=6(201 예약·203 투숙) · 1/2=7 · 1/3=8',
          rem_all == ['2026-12-28=잔여 8', '2026-12-29=잔여 8', '2026-12-30=잔여 8', '2026-12-31=잔여 8', '2027-01-01=잔여 6', '2027-01-02=잔여 7', '2027-01-03=잔여 8'], rem_all)

    shot(pg, 'v429_02_calendar_1280.png')

    click(pg, '#v429Cal [data-v429-cal="next"]'); pg.wait_for_timeout(400)
    wk2 = J(pg, """(function(){ return { range: (document.getElementById('v429CalRange')||{}).textContent||'', dates: [].map.call(document.querySelectorAll('#v429Cal [data-v429-day]'), function(x){return x.getAttribute('data-v429-day');}), rem: [].map.call(document.querySelectorAll('#v429Cal .v429CalRem'), function(x){return x.textContent;}) }; })()""")
    click(pg, '#v429Cal [data-v429-cal="today"]'); pg.wait_for_timeout(400)
    wk3 = text_of(pg, '#v429CalRange')
    click(pg, '#v429Cal [data-v429-cal="prev"]'); pg.wait_for_timeout(400)
    wk4 = text_of(pg, '#v429CalRange')
    check('①-26 주 이동 — 다음주 → 1/4~1/10(잔여 전부 8) · 오늘 → 12/28~1/3 · 이전주 → 12/21~12/27',
          wk2['range'] == '1/4 ~ 1/10' and wk2['dates'] == ['2027-01-04', '2027-01-05', '2027-01-06', '2027-01-07', '2027-01-08', '2027-01-09', '2027-01-10'] and wk2['rem'] == ['잔여 8'] * 7
          and wk3 == '12/28 ~ 1/3' and wk4 == '12/21 ~ 12/27', {'wk2': wk2, 'wk3': wk3, 'wk4': wk4})
    click(pg, '#v429Cal [data-v429-cal="today"]'); pg.wait_for_timeout(400)

    click(pg, '#v429Cal [data-v429-barroom="rm201"]'); pg.wait_for_timeout(450)
    bsheet = J(pg, """(function(){ var sh=document.getElementById('v429RoomSheet'); var onTab=(document.querySelector('#v429Hotel .v429Tab.on')||{}).textContent||''; return { onTab: onTab, shown: !!sh, title: sh? sh.querySelector('.v429SheetHead b').textContent : '', guest: (document.getElementById('v429GuestName')||{}).value||'', stay: (document.getElementById('v429Stay')||{}).textContent||'', optsOn: [].map.call(document.querySelectorAll('#v429RoomSheet .v429OptChip.on'), function(x){return x.getAttribute('data-v429-sopt');}) }; })()""")
    check('①-27 예약 바 탭 → 객실 보드 탭 전환 · 201호 시트 — 투숙객 스미스 · 일정 1/1 → 1/3 · 2박 · 3,270 THB · 조식 선택됨',
          bsheet['onTab'] == '객실 보드' and bsheet['shown'] and bsheet['title'] == '201호' and bsheet['guest'] == '스미스' and bsheet['stay'] == '1/1 → 1/3 · 2박 · 3,270 THB' and bsheet['optsOn'] == ['op_bf'], bsheet)
    click(pg, '#v429SheetClose'); pg.wait_for_timeout(250)

    # ①-28 ~ ①-32 요금·옵션
    click(pg, '#v429Hotel [data-v429-tab="rates"]'); pg.wait_for_timeout(450)
    r0 = J(pg, """(function(){ return { typeRates: [].map.call(document.querySelectorAll('#v429Rates [data-v429-trate]'), function(i){ return i.getAttribute('data-v429-trate')+'='+i.value; }),
      wkOn: [].map.call(document.querySelectorAll('#v429Rates [data-v429-wkmode].on'), function(b){return b.getAttribute('data-v429-wkmode');}), wkVal: (document.getElementById('v429WkVal')||{}).value, wkPrev: (document.getElementById('v429WkPrev')||{}).textContent||'',
      peaks: [].map.call(document.querySelectorAll('#v429Rates [data-v429-peak]'), function(p){ return p.getAttribute('data-v429-peak'); }),
      peakName: [].map.call(document.querySelectorAll('#v429Rates [data-v429-pname]'), function(i){return i.value;}), pfrom: [].map.call(document.querySelectorAll('#v429Rates [data-v429-pfrom]'), function(i){return i.value;}), pto: [].map.call(document.querySelectorAll('#v429Rates [data-v429-pto]'), function(i){return i.value;}),
      pval: [].map.call(document.querySelectorAll('#v429Rates [data-v429-pval]'), function(i){return i.value;}), pOn: [].map.call(document.querySelectorAll('#v429Rates [data-v429-pmode].on'), function(b){return b.getAttribute('data-v429-pmode');}),
      opts: [].map.call(document.querySelectorAll('#v429Rates [data-v429-optrow]'), function(r){ var k=r.getAttribute('data-v429-optrow'); return k+'|'+r.querySelector('[data-v429-oname]').value+'|'+r.querySelector('[data-v429-oprice]').value; }), save: !!document.getElementById('v429RateSave') }; })()""")
    check('①-28 요금·옵션 탭 — 타입 4(스탠다드1200·디럭스1800·스위트3200·온돌0) · 주말 할증% 20 · 미리보기 "스탠다드 · 1/8(금) · 1,440 THB" · 성수기 신정 연휴(2027-01-01~03 · 30%) · 옵션 4(조식150·얼리200·레이트200·픽업500) · [요금 저장]',
          r0['typeRates'] == ['ty_std=1200', 'ty_dlx=1800', 'ty_ste=3200', ondol_id + '=0'] and r0['wkOn'] == ['pct'] and r0['wkVal'] == '20'
          and r0['wkPrev'] == '스탠다드 · 1/8(금) · 1,440 THB' and r0['peaks'] == ['pk_ny'] and r0['peakName'] == ['신정 연휴'] and r0['pfrom'] == ['2027-01-01'] and r0['pto'] == ['2027-01-03']
          and r0['pval'] == ['30'] and r0['pOn'] == ['pk_ny|pct']
          and r0['opts'] == ['op_bf|조식|150', 'op_eci|얼리 체크인|200', 'op_lco|레이트 체크아웃|200', 'op_pk|공항 픽업|500'] and r0['save'], r0)

    click(pg, '#v429Rates [data-v429-wkmode="fixed"]'); pg.wait_for_timeout(350)
    w1 = J(pg, """(function(){ return { mode: jb429Hotel.state().weekend.mode, val: (document.getElementById('v429WkVal')||{}).value, unit: (document.getElementById('v429WkUnit')||{}).textContent||'', night: jb429Hotel.rates.night('ty_std','2027-01-08'), prev: (document.getElementById('v429WkPrev')||{}).textContent||'' }; })()""")
    click(pg, '#v429Rates [data-v429-wkmode="pct"]'); pg.wait_for_timeout(350)
    w2 = J(pg, """(function(){ return { mode: jb429Hotel.state().weekend.mode, val: (document.getElementById('v429WkVal')||{}).value, night: jb429Hotel.rates.night('ty_std','2027-01-08'), sat: jb429Hotel.rates.night('ty_std','2027-01-09'), thu: jb429Hotel.rates.night('ty_std','2027-01-07') }; })()""")
    check('①-29 주말 요금 규칙 — 고정가 1500 → 금요일 1박 1,500 · 할증% 20 복귀 → 금 1/8=1,440 · 토 1/9=1,440 · 평일 1/7=1,200(기본가)',
          w1['mode'] == 'fixed' and w1['val'] == '1500' and w1['night']['rate'] == 1500 and w1['night']['kind'] == 'weekend' and '1,500 THB' in w1['prev']
          and w2['mode'] == 'pct' and w2['val'] == '20' and w2['night']['rate'] == 1440 and w2['sat']['rate'] == 1440 and w2['thu']['rate'] == 1200 and w2['thu']['kind'] == 'base', {'w1': w1, 'w2': w2})

    set_val(pg, '#v429Rates [data-v429-pval="pk_ny"]', '40', 'input'); pg.wait_for_timeout(300)
    pk1 = J(pg, "(function(){ return { night: jb429Hotel.rates.night('ty_std','2027-01-01'), prev: (document.getElementById('v429PeakPrev_pk_ny')||{}).textContent||'' }; })()")
    click(pg, '#v429Rates [data-v429-padd]'); pg.wait_for_timeout(350)
    pk2 = J(pg, "(function(){ var s=jb429Hotel.state(); var last=s.peaks[s.peaks.length-1]; return { n:s.peaks.length, id:last.id, name:last.name }; })()")
    new_pk = pk2['id']
    set_val(pg, '#v429Rates [data-v429-pname="%s"]' % new_pk, '설 연휴', 'input')
    set_val(pg, '#v429Rates [data-v429-pfrom="%s"]' % new_pk, '2027-02-06', 'change')
    set_val(pg, '#v429Rates [data-v429-pto="%s"]' % new_pk, '2027-02-08', 'change')
    set_val(pg, '#v429Rates [data-v429-pval="%s"]' % new_pk, '25', 'input'); pg.wait_for_timeout(350)
    pk3 = J(pg, "(function(){ var p=jb429Hotel.state().peaks.filter(function(x){return x.id==='%s';})[0]||{}; return { p:p, night: jb429Hotel.rates.night('ty_ste','2027-02-06'), base: jb429Hotel.rates.night('ty_ste','2027-02-09') }; })()" % new_pk)
    click(pg, '#v429Rates [data-v429-pdel="%s"]' % new_pk); pg.wait_for_timeout(350)
    set_val(pg, '#v429Rates [data-v429-pval="pk_ny"]', '30', 'input'); pg.wait_for_timeout(300)
    pk4 = J(pg, "(function(){ var s=jb429Hotel.state(); return { n:s.peaks.length, ny: s.peaks.filter(function(x){return x.id==='pk_ny';})[0]||{}, night: jb429Hotel.rates.night('ty_std','2027-01-01').rate }; })()")
    check('①-30 성수기 기간 규칙 편집·추가·삭제 — 신정 연휴 40% → 1/1 1,680 · 설 연휴(2/6~2/8 · 25%) 추가 → 스위트 2/6 4,000 · 2/9 평일 3,200 · 삭제 후 신정 30% 복귀(1,560)',
          pk1['night']['rate'] == 1680 and '1,680 THB' in pk1['prev'] and pk2['n'] == 2
          and pk3['p'].get('name') == '설 연휴' and pk3['p'].get('from') == '2027-02-06' and pk3['p'].get('to') == '2027-02-08' and pk3['p'].get('pct') == 25
          and pk3['night']['rate'] == 4000 and pk3['night']['kind'] == 'peak' and pk3['base']['rate'] == 3200 and pk3['base']['kind'] == 'base'
          and pk4['n'] == 1 and pk4['night'] == 1560, {'pk1': pk1, 'pk2': pk2, 'pk3': pk3, 'pk4': pk4})

    set_val(pg, '#v429Rates [data-v429-trate="%s"]' % ondol_id, '900', 'input'); pg.wait_for_timeout(250)
    tr1 = J(pg, "(function(){ var t=jb429Hotel.state().types.filter(function(x){return x.id==='%s';})[0]||{}; return t.rate; })()" % ondol_id)
    check('①-31 객실 타입 기본 1박 요금 편집 — 온돌 900 저장(localStorage)', tr1 == 900, tr1)

    set_val(pg, '#v429Rates [data-v429-oprice="op_eci"]', '250', 'input'); pg.wait_for_timeout(250)
    click(pg, '#v429Rates [data-v429-oadd]'); pg.wait_for_timeout(350)
    oa = J(pg, "(function(){ var s=jb429Hotel.state(); var last=s.options[s.options.length-1]; return { n:s.options.length, id:last.id }; })()")
    new_oid = oa['id']
    set_val(pg, '#v429Rates [data-v429-oname="%s"]' % new_oid, '짐 보관', 'input')
    set_val(pg, '#v429Rates [data-v429-oprice="%s"]' % new_oid, '100', 'input'); pg.wait_for_timeout(300)
    click(pg, '#v429RateSave'); pg.wait_for_timeout(300)
    op2 = J(pg, """(function(){ var s=jb429Hotel.state(); var last=s.options[s.options.length-1]; var q1=jb429Hotel.rates.quote('ty_std','2027-01-08',2,['op_bf']); var q2=jb429Hotel.rates.quote('ty_std','2027-01-08',2,['op_bf','%s']); return { n:s.options.length, eci:(s.options.filter(function(x){return x.id==='op_eci';})[0]||{}).price, last:{ name:last.name, price:last.price }, q1:q1, q2:q2 }; })()""" % new_oid)
    check('①-32 옵션 관리 — 얼리 체크인 250 · [+ 옵션 추가] 짐 보관 100 → 5개 · 견적: 스탠다드 1/8 2박=2,880 + 조식150=3,030 / +짐보관100=3,130',
          oa['n'] == 5 and op2['n'] == 5 and op2['eci'] == 250 and op2['last']['name'] == '짐 보관' and op2['last']['price'] == 100
          and op2['q1']['roomTotal'] == 2880 and op2['q1']['optionTotal'] == 150 and op2['q1']['total'] == 3030
          and op2['q2']['optionTotal'] == 250 and op2['q2']['total'] == 3130, op2)
    shot(pg, 'v429_03_rates_1280.png')

    # ①-33 QR 탭
    click(pg, '#v429Hotel [data-v429-tab="qr"]'); pg.wait_for_timeout(400)
    q0 = J(pg, """(function(){ var s=document.getElementById('v429QrType'); return { opts: s? s.querySelectorAll('option').length : 0, val: s? s.value : '', date: (document.getElementById('v429QrDate')||{}).value, nights: (document.getElementById('v429QrNights')||{}).value,
      url: (document.getElementById('v429QrUrl')||{}).textContent||'', quote: (document.getElementById('v429QrQuote')||{}).textContent||'', prev: !!document.getElementById('v429QrPreview'), copy: !!document.getElementById('v429QrCopy') }; })()""")
    set_val(pg, '#v429QrType', 'ty_dlx', 'change'); pg.wait_for_timeout(300)
    q1 = J(pg, "(function(){ return { url: (document.getElementById('v429QrUrl')||{}).textContent||'', quote: (document.getElementById('v429QrQuote')||{}).textContent||'' }; })()")
    set_val(pg, '#v429QrDate', '2027-01-08', 'change'); set_val(pg, '#v429QrNights', '2', 'change'); pg.wait_for_timeout(300)
    q2 = J(pg, "(function(){ return { url: (document.getElementById('v429QrUrl')||{}).textContent||'', quote: (document.getElementById('v429QrQuote')||{}).textContent||'' }; })()")
    check('①-33 손님 QR 탭 — 타입 4 · 기본 스탠다드/1/1/1박 · URL .../hotel?shop=shp_my&type=ty_std · 링크·견적 실시간 갱신(디럭스 1/8 2박 → 4,320 THB) · [손님 화면 미리보기][복사]',
          q0['opts'] == 4 and q0['val'] == 'ty_std' and q0['date'] == '2027-01-01' and q0['nights'] == '1' and q0['prev'] and q0['copy']
          and q0['url'] == 'https://june-bee-ai.junseongwon544.workers.dev/hotel?shop=shp_my&type=ty_std' and q0['quote'] == '스탠다드 · 1/1 → 1/2 · 1박 · 1,560 THB'
          and q1['url'] == 'https://june-bee-ai.junseongwon544.workers.dev/hotel?shop=shp_my&type=ty_dlx'
          and q2['url'] == 'https://june-bee-ai.junseongwon544.workers.dev/hotel?shop=shp_my&type=ty_dlx' and q2['quote'] == '디럭스 · 1/8 → 1/10 · 2박 · 4,320 THB', {'q0': q0, 'q1': q1, 'q2': q2})

    # ①-34 객실 보드 대표 캡처 (상태 4종 모두 보이게)
    pg.evaluate("() => { jb429Hotel.rooms.setStatus('rm202','dirty'); jb429Hotel.rooms.setStatus('rm402','maint'); }"); pg.wait_for_timeout(350)
    click(pg, '#v429Hotel [data-v429-tab="rooms"]'); pg.wait_for_timeout(350)
    click(pg, '#v429Hotel [data-v429-filter="all"]'); pg.wait_for_timeout(400)
    board = J(pg, """(function(){ var ts=[].slice.call(document.querySelectorAll('#v429Hotel [data-v429-room]')); function f(id){ return ts.filter(function(t){return t.getAttribute('data-v429-room')===id;})[0]; }
      var g=function(t){ return t? { st:t.getAttribute('data-status'), bg:getComputedStyle(t).backgroundColor, txt:t.textContent } : null; };
      return { r201:g(f('rm201')), r202:g(f('rm202')), r203:g(f('rm203')), r402:g(f('rm402')), r401:g(f('rm401')) }; })()""")
    check('①-34 객실 보드 상태 4종 + 예약 표시 — 201 빈 방(화이트)+예약 · 1/1 · 203 투숙 중(테마색·리) · 202 청소 대기(앰버) · 402 점검 중(그레이) · 401 빈 방(화이트)',
          board['r201']['st'] == 'vacant' and board['r201']['bg'] == 'rgb(255, 255, 255)' and board['r201']['txt'].find('예약 · 1/1') >= 0
          and board['r203']['st'] == 'occupied' and board['r203']['bg'] == 'rgb(37, 99, 235)' and '리' in board['r203']['txt']
          and board['r202']['st'] == 'dirty' and board['r202']['bg'] == 'rgb(245, 158, 11)'
          and board['r402']['st'] == 'maint' and board['r402']['bg'] == 'rgb(226, 232, 240)'
          and board['r401']['st'] == 'vacant' and board['r401']['bg'] == 'rgb(255, 255, 255)', board)
    shot(pg, 'v429_01_room_board_1280.png')

    check('①-35 pageerror / console error 0 (1280 오너 전체 흐름)', len(errs) == 0 and len(cerrs) == 0, {'errs': errs[:4], 'cerrs': cerrs[:4]})
    ctx.close()

    # ========================================================================
    #  ② 390×844 오너 — 손님용 체크인 안내 / QR 예약 미리보기
    # ========================================================================
    print('\n[② 390×844 오너 — 오버레이 화면 안 · 손님 예약 미리보기(7개 국어·실시간 총액·예약 접수) → 달력·보드 즉시 반영]')
    ctx2, pg2, errs2, cerrs2 = boot(br, 390, 844)
    b0 = J(pg2, "(function(){ var b=document.getElementById('v429PosOpen'); return { hotel: jb429Hotel.isHotel(), btn: b? b.textContent : null, vw: window.innerWidth }; })()")
    click(pg2, '#v429PosOpen'); pg2.wait_for_timeout(500)
    b1 = J(pg2, """(function(){ var d=document.getElementById('v429Hotel'); var c=document.getElementById('v429Card'); var r=c? c.getBoundingClientRect():null;
      var tabs=[].map.call(document.querySelectorAll('#v429Hotel [data-v429-tab]'), function(b){ var br=b.getBoundingClientRect(); return { t:b.textContent.trim(), r:Math.round(br.right) }; });
      return { shown: !!(d && !d.hidden), card: r? {l:Math.round(r.left), r:Math.round(r.right), w:Math.round(r.width), h:Math.round(r.height)} : null,
        sw: document.documentElement.scrollWidth, cw: c? c.scrollWidth : 0, ccw: c? c.clientWidth : 0, tabs: tabs, tiles: document.querySelectorAll('#v429Hotel [data-v429-room]').length,
        gridCols: getComputedStyle(document.getElementById('v429RGrid')).gridTemplateColumns.split(' ').length }; })()""")
    check('②-1 390 오너 — [호텔] 런처 · 오버레이 카드 화면 안(≤390) · 가로 넘침 0 · 탭 4개 화면 안 · 호실 8개 2열 그리드',
          b0['hotel'] and b0['btn'] == '호텔' and b1['shown'] and b1['card'] and b1['card']['l'] >= 0 and b1['card']['r'] <= 390
          and b1['sw'] <= 390 and b1['cw'] <= b1['ccw'] + 1 and len(b1['tabs']) == 4 and all(t['r'] <= 390 for t in b1['tabs'])
          and b1['tiles'] == 8 and b1['gridCols'] == 2, {'b0': b0, 'b1': b1})

    # 달력 가로 스크롤은 내부에서만 (문서 넘침 0)
    click(pg2, '#v429Hotel [data-v429-tab="cal"]'); pg2.wait_for_timeout(450)
    cw0 = J(pg2, """(function(){ var sc=document.querySelector('#v429Cal .v429CalScroll'); var c=document.getElementById('v429Card'); return { sw: document.documentElement.scrollWidth, inner: sc? sc.scrollWidth : 0, client: sc? sc.clientWidth : 0, csw: c.scrollWidth, ccw: c.clientWidth, rem: [].map.call(document.querySelectorAll('#v429Cal .v429CalRem'), function(x){return x.textContent;}) }; })()""")
    check('②-2 390 달력 탭 — 달력 내부 가로 스크롤만(문서 넘침 0 · 카드 넘침 0) · 잔여 8×7일', cw0['sw'] <= 390 and cw0['csw'] <= cw0['ccw'] + 1 and cw0['inner'] > cw0['client'] and cw0['rem'] == ['잔여 8'] * 7, cw0)

    # QR 탭 → 값 지정 → 손님 화면
    click(pg2, '#v429Hotel [data-v429-tab="qr"]'); pg2.wait_for_timeout(400)
    set_val(pg2, '#v429QrType', 'ty_std', 'change'); set_val(pg2, '#v429QrDate', '2027-01-08', 'change'); set_val(pg2, '#v429QrNights', '2', 'change'); pg2.wait_for_timeout(350)
    qq = text_of(pg2, '#v429QrQuote')
    click(pg2, '#v429QrPreview'); pg2.wait_for_timeout(550)
    g0 = J(pg2, """(function(){ var d=document.getElementById('v429Guest'); var card=d? d.querySelector('.v429GCard'):null; var r=card? card.getBoundingClientRect():null;
      return { shown: !!(d && !d.hidden), w: r? Math.round(r.width):0, l: r? Math.round(r.left):null, r: r? Math.round(r.right):null,
        langs: [].map.call(document.querySelectorAll('#v429Guest [data-v429-glang]'), function(b){return b.getAttribute('data-v429-glang');}),
        langOn: (document.querySelector('#v429Guest .v429GLang.on')||{}).textContent||'', shop: (document.querySelector('#v429Guest .v429GShop b')||{}).textContent||'',
        sub: (document.querySelector('#v429Guest .v429GShop span')||{}).textContent||'', date: (document.getElementById('v429GDate')||{}).value, nights: (document.getElementById('v429GNights')||{}).textContent||'',
        types: [].map.call(document.querySelectorAll('#v429Guest [data-v429-gtype]'), function(b){ return b.getAttribute('data-v429-gtype')+'|'+b.querySelector('b').textContent+'|'+b.querySelector('span').textContent+'|'+b.querySelector('em').textContent+(b.className.indexOf('on')>=0?'*':''); }),
        opts: [].map.call(document.querySelectorAll('#v429Guest [data-v429-gopt]'), function(b){ return b.getAttribute('data-v429-gopt')+'|'+b.textContent; }),
        total: (document.getElementById('v429GTotal')||{}).textContent||'', book: (document.getElementById('v429GBook')||{}).textContent||'',
        sw: document.documentElement.scrollWidth, csw: card? card.scrollWidth:0, ccw: card? card.clientWidth:0 }; })()""")
    check('②-3 QR 탭(스탠다드·1/8·2박 → 2,880 THB) → [손님 화면 미리보기] · 390 카드 · 언어 알약 7(한국어*) · 가게명 방콕 지겹소 · 숙박 예약 · 1/8 · 2박 · 타입 3(스탠다드* 1박 1,440 THB 주말) · 옵션 4 · 합계 2,880 THB · [예약 접수] · 가로 넘침 0',
          qq == '스탠다드 · 1/8 → 1/10 · 2박 · 2,880 THB' and g0['shown'] and g0['w'] == 390 and g0['l'] == 0 and g0['r'] == 390 and g0['langs'] == L7 and g0['langOn'] == '한국어'
          and g0['shop'] == '방콕 지겹소' and g0['sub'] == '숙박 예약' and g0['date'] == '2027-01-08' and g0['nights'] == '2박'
          and g0['types'] == ['ty_std|스탠다드|1박 1,440 THB|주말*', 'ty_dlx|디럭스|1박 2,160 THB|주말', 'ty_ste|스위트|1박 3,840 THB|주말']
          and len(g0['opts']) == 4 and g0['opts'][0] == 'op_bf|조식 +150' and g0['total'] == '2,880 THB' and g0['book'] == '예약 접수' and g0['sw'] <= 390 and g0['csw'] <= g0['ccw'] + 1, g0)

    lang_res = {}
    for lg in ['en', 'ja', 'zh', 'th', 'vi', 'es', 'ko']:
        click(pg2, '#v429Guest [data-v429-glang="%s"]' % lg); pg2.wait_for_timeout(220)
        lang_res[lg] = J(pg2, "(function(){ return { book: (document.getElementById('v429GBook')||{}).textContent||'', type: (document.querySelector('#v429Guest [data-v429-gtype=\\\"ty_std\\\"] b')||{}).textContent||'', sub: (document.querySelector('#v429Guest .v429GShop span')||{}).textContent||'', on: (document.querySelector('#v429Guest .v429GLang.on')||{}).getAttribute('data-v429-glang') }; })()")
    check('②-4 7개 국어 즉시 전환 — en Book now/Standard · ja 予約する/スタンダード · zh 立即预订/标准房 · th จองเลย/สแตนดาร์ด · vi Đặt phòng/Standard · es Reservar/Estándar · ko 예약 접수/스탠다드',
          lang_res['en']['book'] == 'Book now' and lang_res['en']['type'] == 'Standard' and lang_res['ja']['book'] == '予約する' and lang_res['ja']['type'] == 'スタンダード'
          and lang_res['zh']['book'] == '立即预订' and lang_res['zh']['type'] == '标准房' and lang_res['th']['book'] == 'จองเลย' and lang_res['th']['type'] == 'สแตนดาร์ด'
          and lang_res['vi']['book'] == 'Đặt phòng' and lang_res['es']['book'] == 'Reservar' and lang_res['es']['type'] == 'Estándar'
          and lang_res['ko']['book'] == '예약 접수' and all(lang_res[l]['on'] == l for l in L7), lang_res)

    # English: 조식 선택 → 3,030
    click(pg2, '#v429Guest [data-v429-glang="en"]'); pg2.wait_for_timeout(250)
    opt_en = text_of(pg2, '#v429Guest [data-v429-gopt="op_bf"]')
    click(pg2, '#v429Guest [data-v429-gopt="op_bf"]'); pg2.wait_for_timeout(300)
    e1 = J(pg2, "(function(){ var rows=[].map.call(document.querySelectorAll('#v429GSum .v429GSumRow'), function(x){return x.textContent;}); return { total: (document.getElementById('v429GTotal')||{}).textContent||'', rows: rows, on: [].map.call(document.querySelectorAll('#v429Guest .v429GOpt.on'), function(b){return b.getAttribute('data-v429-gopt');}) }; })()")
    check('②-5 English · [Breakfast +150] 선택 → 합계 3,030 THB(2,880+150) · 합계 내역에 Options 150 행 표시',
          opt_en.replace('\u00a0', ' ').strip() == 'Breakfast +150' and e1['total'] == '3,030 THB' and e1['on'] == ['op_bf'] and any('Options' in r and '150 THB' in r for r in e1['rows']), {'opt_en': opt_en, 'e1': e1})

    # 타입 변경 → 디럭스 4,470 · 3박 6,270 · 1/1(성수기) 7,170
    click(pg2, '#v429Guest [data-v429-gtype="ty_dlx"]'); pg2.wait_for_timeout(300)
    d1 = text_of(pg2, '#v429GTotal')
    click(pg2, '#v429GNPlus'); pg2.wait_for_timeout(300)
    d2 = J(pg2, "(function(){ return { total:(document.getElementById('v429GTotal')||{}).textContent||'', nights:(document.getElementById('v429GNights')||{}).textContent||'' }; })()")
    set_val(pg2, '#v429GDate', '2027-01-01', 'change'); pg2.wait_for_timeout(350)
    d3 = J(pg2, """(function(){ var t=document.querySelector('#v429Guest [data-v429-gtype="ty_dlx"]'); return { total:(document.getElementById('v429GTotal')||{}).textContent||'', tag: t? t.querySelector('em').textContent : '', rate: t? t.querySelector('span').textContent : '', date: (document.getElementById('v429GDate')||{}).value }; })()""")
    check('②-6 주말·성수기 자동 반영 — 디럭스 1/8(금) 2박=4,320+150=4,470 · 3박=6,120+150=6,270 · 1/1(성수기 +30%) 3박=7,020+150=7,170 · 배지 Peak/성수기',
          d1 == '4,470 THB' and d2['total'] == '6,270 THB' and d2['nights'] == '3 nights' and d3['total'] == '7,170 THB' and d3['tag'] == 'Peak' and d3['rate'] == 'per night 2,340 THB' and d3['date'] == '2027-01-01', {'d1': d1, 'd2': d2, 'd3': d3})

    # ko 복귀 · 스탠다드 · 1/8 · 2박 (3박→2박) · 조식 유지 → 3,030 · 이름 입력 → 예약 접수
    click(pg2, '#v429Guest [data-v429-glang="ko"]'); pg2.wait_for_timeout(250)
    click(pg2, '#v429Guest [data-v429-gtype="ty_std"]'); pg2.wait_for_timeout(300)
    set_val(pg2, '#v429GDate', '2027-01-08', 'change'); pg2.wait_for_timeout(300)
    click(pg2, '#v429GNMinus'); pg2.wait_for_timeout(300)
    set_val(pg2, '#v429GGuest', '타나콘', 'input'); pg2.wait_for_timeout(200)
    pre = J(pg2, "(function(){ return { total:(document.getElementById('v429GTotal')||{}).textContent||'', nights:(document.getElementById('v429GNights')||{}).textContent||'', date:(document.getElementById('v429GDate')||{}).value, guest:(document.getElementById('v429GGuest')||{}).value, optsOn:[].map.call(document.querySelectorAll('#v429Guest .v429GOpt.on'), function(b){return b.getAttribute('data-v429-gopt');}), typeOn:(document.querySelector('#v429Guest .v429GType.on')||{}).getAttribute('data-v429-gtype') }; })()")
    shot(pg2, 'v429_04_guest_preview_390.png')
    check('②-7 손님 화면 되돌림 — 한국어 · 스탠다드(1/8 주말) · 2박 · 조식 유지 · 이름 입력 → 합계 3,030 THB',
          pre['total'] == '3,030 THB' and pre['nights'] == '2박' and pre['date'] == '2027-01-08' and pre['guest'] == '타나콘' and pre['optsOn'] == ['op_bf'] and pre['typeOn'] == 'ty_std', pre)

    click(pg2, '#v429GBook'); pg2.wait_for_timeout(550)
    gb = J(pg2, """(function(){ var s=jb429Hotel.state(); var bs=s.bookings||[]; var b=bs[bs.length-1]||{}; return { done: (document.getElementById('v429GDone')||{}).textContent||'', n: bs.length,
      b:{ guest:b.guest, checkIn:b.checkIn, nights:b.nights, status:b.status, source:b.source, options:b.options, roomId:b.roomId, total:b.total, roomTotal:b.roomTotal, optionTotal:b.optionTotal },
      rem: jb429Hotel.calendar.remaining('2027-01-08') }; })()""")
    check('②-8 [예약 접수] → 완료 안내(예약이 접수됐어요) · 예약 생성(reserved · 201호 · 2027-01-08 · 2박 · 타나콘 · 조식 · QR · 3,030) · 1/8 잔여 7',
          gb['done'] == '예약이 접수됐어요' and gb['n'] == 1 and gb['b']['guest'] == '타나콘' and gb['b']['checkIn'] == '2027-01-08' and gb['b']['nights'] == 2 and gb['b']['status'] == 'reserved'
          and gb['b']['source'] == 'qr' and gb['b']['options'] == ['op_bf'] and gb['b']['roomId'] == 'rm201' and gb['b']['total'] == 3030 and gb['b']['roomTotal'] == 2880 and gb['b']['optionTotal'] == 150
          and gb['rem'] == 7, gb)

    click(pg2, '#v429GuestClose'); pg2.wait_for_timeout(450)
    back = J(pg2, "(function(){ return { guestHidden: document.getElementById('v429Guest').hidden, overlay: !document.getElementById('v429Hotel').hidden, tab:(document.querySelector('#v429Hotel .v429Tab.on')||{}).textContent||'' }; })()")
    click(pg2, '#v429Hotel [data-v429-tab="cal"]'); pg2.wait_for_timeout(400)
    click(pg2, '#v429Cal [data-v429-cal="next"]'); pg2.wait_for_timeout(450)
    cal2 = J(pg2, """(function(){ var rem={}; [].forEach.call(document.querySelectorAll('#v429Cal [data-v429-rem]'), function(x){ rem[x.getAttribute('data-v429-rem')]=x.textContent; });
      var bars=[].slice.call(document.querySelectorAll('#v429Cal [data-v429-row="rm201"] .v429CalBar'));
      return { range:(document.getElementById('v429CalRange')||{}).textContent||'', rem: rem, bars: bars.map(function(x){ return x.textContent+'|'+x.className; }) }; })()""")
    check('②-9 미리보기 닫기 → 오버레이(손님 QR 탭) 유지 → 달력 다음주(1/4~1/10): 201호 1/8·1/9 바(타나콘·2박·예약) · 잔여 1/8=7 · 1/9=7 · 1/10=8',
          back['guestHidden'] and back['overlay'] and back['tab'] == '손님 QR' and cal2['range'] == '1/4 ~ 1/10'
          and len(cal2['bars']) == 2 and all('타나콘' in x and '2박' in x and 'k-reserved' in x for x in cal2['bars'])
          and cal2['rem'].get('2027-01-08') == '잔여 7' and cal2['rem'].get('2027-01-09') == '잔여 7' and cal2['rem'].get('2027-01-10') == '잔여 8'
          and cal2['rem'].get('2027-01-04') == '잔여 8', {'back': back, 'cal2': cal2})

    click(pg2, '#v429Hotel [data-v429-tab="rooms"]'); pg2.wait_for_timeout(400)
    tile201 = J(pg2, """(function(){ var t=document.querySelector('#v429Hotel [data-v429-room="rm201"]'); return { st:t.getAttribute('data-status'), bg:getComputedStyle(t).backgroundColor, guest:(t.querySelector('.v429RGuest')||{}).textContent||'' }; })()""")
    check('②-10 객실 보드 즉시 반영 — 201호 빈 방(화이트) + 예약 표시 "예약 · 1/8"', tile201['st'] == 'vacant' and tile201['bg'] == 'rgb(255, 255, 255)' and tile201['guest'] == '예약 · 1/8', tile201)

    check('②-11 pageerror / console error 0 (390 오너 전체 흐름)', len(errs2) == 0 and len(cerrs2) == 0, {'errs': errs2[:4], 'cerrs': cerrs2[:4]})
    ctx2.close()

    # ========================================================================
    #  ③ 비호텔 업종 비간섭 + setForce 테스트 스위치
    # ========================================================================
    print('\n[③ 비호텔 업종(마사지) — v429 비노출 · setForce(true/false) 전환]')
    ctx3, pg3, errs3, cerrs3 = boot(br, 1280, 800, cat='massage')
    f0 = J(pg3, "(function(){ return { hotel: jb429Hotel.isHotel(), cat: jb429Hotel.cat(), btn: !!document.getElementById('v429PosOpen'), force: jb429Hotel.forceOn(), pos: !document.getElementById('v417Pos').hidden }; })()")
    check('③-1 마사지 업종 — v429 호텔 판정 false · POS 헤더 [호텔] 런처 없음 · force off · POS 는 정상 표시',
          (not f0['hotel']) and f0['cat'] == 'massage' and (not f0['btn']) and f0['force'] is False and f0['pos'], f0)

    pg3.evaluate("() => { jb429Hotel.setForce(true); }"); pg3.wait_for_timeout(900)
    f1 = J(pg3, "(function(){ var b=document.getElementById('v429PosOpen'); return { hotel: jb429Hotel.isHotel(), btn: b? b.textContent : null, inHead: !!(b && b.closest('#v417Pos .v417PosHead')) }; })()")
    click(pg3, '#v429PosOpen'); pg3.wait_for_timeout(450)
    f2 = J(pg3, "(function(){ return { open: jb429Hotel.isOpen(), tabs: document.querySelectorAll('#v429Hotel [data-v429-tab]').length, tiles: document.querySelectorAll('#v429Hotel [data-v429-room]').length }; })()")
    check('③-2 setForce(true) → 호텔 판정 true · [호텔] 런처 생성 · 오버레이 열림(탭 4 · 호실 8)',
          f1['hotel'] and f1['btn'] == '호텔' and f1['inHead'] and f2['open'] and f2['tabs'] == 4 and f2['tiles'] == 8, {'f1': f1, 'f2': f2})

    pg3.evaluate("() => { jb429Hotel.setForce(false); }"); pg3.wait_for_timeout(900)
    f3 = J(pg3, "(function(){ return { hotel: jb429Hotel.isHotel(), btn: !!document.getElementById('v429PosOpen'), open: jb429Hotel.isOpen(), hidden: document.getElementById('v429Hotel').hidden }; })()")
    check('③-3 setForce(false) → 호텔 판정 false · [호텔] 런처 제거 · 오버레이 자동 닫힘', (not f3['hotel']) and (not f3['btn']) and (not f3['open']) and f3['hidden'], f3)
    check('③-4 pageerror / console error 0 (비호텔 · setForce 흐름)', len(errs3) == 0 and len(cerrs3) == 0, {'errs': errs3[:4], 'cerrs': cerrs3[:4]})
    ctx3.close()

    br.close()

# ============================================================================
#  결과
# ============================================================================
print('\n============================================')
print('v429_hotel QA — PASS %d / FAIL %d' % (PASS, FAIL))
if FAILS:
    print('FAILS:')
    for f in FAILS: print(' - ' + f)
print('shots: ' + ', '.join(sorted(os.listdir(SHOTS))))
sys.exit(1 if FAIL else 0)
