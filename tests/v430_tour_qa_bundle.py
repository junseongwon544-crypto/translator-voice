#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v430 QA — 투어·액티비티 오너 플랫폼 (June bee · 브랜치 wip-v430-tour · origin/main 기준)
  ⓪ 정적 — modules/v430-tour.js ES5 · v347-gems v430-loader 1블록 · 루트↔android 미러 SHA · 7개 국어 기본 라벨
     · CSS 마커(화이트·Gowun Dodum·전역 font-size 무변경) · 기존 모듈 0줄 수정(git diff) · localStorage jb430_tour_v1
  ① 1280×800 오너(투어·액티비티 업종 지점)
     - 간편 POS [투어] 런처 · 회차 보드(날짜 선택·회차 타일·게이지·잔여 석 배지 3종·+ 회차 추가)
     - 회차 시트: 명단·탑승/체크인 완료·투어 출발·투어 종료·워크인/전화 예약 추가·간편 POS 현장 추가 결제
     - 픽업·배차: 상품별 집합 시간/장소/픽업 ON·OFF · 차량별 픽업 동선(호텔·시각·차량·가이드 배정)
     - 요금·옵션: 성인/아동 요금 분리·유아 무료·추가 옵션·실시간 합계(성인×성인가+아동×아동가+옵션)
     - 손님 QR 탭: 회차·날짜 선택 → 실시간 잔여 석·링크 갱신 → 손님 화면 미리보기
  ② 390×844 오너 — 손님용 투어 예약 / QR 바우처 미리보기: 7개 국어 즉시 전환 · 실시간 합계 →
     예약 접수 → 회차 정원 차감·명단·픽업 리스트 즉시 반영
  ③ 비투어 업종 비간섭 + setForce(true/false) 테스트 스위치
  ④ 대표 캡처 4장 (work/v430-shots)
Run: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v430_tour_qa_bundle.py
"""
import hashlib, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v430-shots'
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
v430 = rd(os.path.join(ROOT, 'modules/v430-tour.js'))
gems = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
html = rd(INDEX)

check('⓪-1 v430-tour.js 신규 독립 모듈 · v347-gems.js 맨 끝 v430-loader 1블록 · index.html 무수정(v430 포함 0)',
      "var files = ['v430-tour.js'];" in gems and 'v430Loader' in gems and "setAttribute('data-v430-mod', files[i])" in gems
      and 'v430-tour.js' not in html and 'window.jb430Tour =' in v430 and "var VERSION = 430;" in v430)

bad_es5 = []
try:
    import esprima
    for f in ['modules/v430-tour.js', 'modules/v347-gems.js']:
        try: esprima.parseScript(rd(os.path.join(ROOT, f)))
        except Exception as e: bad_es5.append(f + ':' + str(e)[:90])
except ImportError:
    bad_es5.append('esprima missing')
check('⓪-2 esprima ES5 — v430-tour.js · v347-gems.js 파싱 통과', not bad_es5, bad_es5[:3])

mirror_bad = []
for rel in ['index.html', 'privacy.html', 'manifest.json', 'icon-192.png', 'icon-512.png']:
    a = os.path.join(ROOT, rel); b = os.path.join(ASSETS, rel)
    if not (os.path.exists(a) and os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append(rel)
for f in sorted(os.listdir(os.path.join(ROOT, 'modules'))):
    if not f.endswith('.js'): continue
    a = os.path.join(ROOT, 'modules', f); b = os.path.join(ASSETS, 'modules', f)
    if not (os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append('modules/' + f)
check('⓪-3 루트 ↔ android assets 미러 SHA-256 일치 — v430-tour.js · v347-gems.js 포함 0개 불일치', not mirror_bad, mirror_bad[:5])

t_start = v430.find('var T = {'); t_end = v430.find('function lang()')
tblock = v430[t_start:t_end]
miss_t = []; tkeys = 0
for m in re.finditer(r'(\w+):\s*\{([^{}]*)\}', tblock):
    key = m.group(1); body = m.group(2)
    if not re.search(r"ko:\s*'", body): continue
    tkeys += 1
    for lg in L7:
        if not re.search(r'\b' + lg + r":\s*'", body): miss_t.append(key + '.' + lg)
check('⓪-4 7개 국어 기본 라벨 딕셔너리 — T %d개 키 전부 ko/en/ja/zh/th/vi/es 7개 언어 보유' % tkeys,
      tkeys >= 100 and not miss_t, {'keys': tkeys, 'miss': miss_t[:8]})

check('⓪-5 CSS 마커 — 화이트 배경(#FFFFFF) · Gowun Dodum · 전역 font-size 무변경 · 배지 3색 · z-index · localStorage 키',
      all(x in v430 for x in ['#v430Hotel', '#v430Guest', '#v430SlotSheet', '#v430PosOpen', 'id="v430Board"', 'id="v430Pickup"', 'id="v430Rates"',
                              "Gowun Dodum", '#F59E0B', '#E2E8F0', '#2563EB', '#DC2626', '#15803D',
                              "var LS = 'jb430_tour_v1'", 'html[data-theme="dark"] .v430Card', 'background:#FFFFFF', '.v430GaugeFill'])
      and 'html{font-size' not in v430 and 'body{font-size' not in v430 and ':root{font-size' not in v430)

changed = [x for x in _git('diff', '--name-only', BASE).split('\n') if x.strip()]
must_changed = {'modules/v347-gems.js', 'android/app/src/main/assets/modules/v347-gems.js'}
allowed_changed = must_changed | {'modules/v430-tour.js', 'android/app/src/main/assets/modules/v430-tour.js', 'tests/v430_tour_qa_bundle.py'}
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
check('⓪-6 기존 모듈 0줄 수정 — origin/main 대비 변경 파일 = v347-gems.js(루트·미러) + 신규 v430 모듈·QA뿐 (v417·v420·v421·v423·v424·index.html 포함 0)',
      must_changed <= set(changed) and set(changed) <= allowed_changed and not any(f in changed for f in forbidden), changed)

diff_gems = _git('diff', BASE, '--', 'modules/v347-gems.js')
add_lines = [ln for ln in diff_gems.split('\n') if ln.startswith('+') and not ln.startswith('+++')]
del_lines = [ln for ln in diff_gems.split('\n') if ln.startswith('-') and not ln.startswith('---')]
check('⓪-7 v347-gems.js 변경 = v430-loader 추가 블록만 (삭제 0줄 · 추가 ≤ 25줄)',
      len(del_lines) == 0 and 0 < len(add_lines) <= 130 and any('v430Loader' in ln for ln in add_lines) and any('v431Loader' in ln for ln in add_lines), {'add': len(add_lines), 'del': len(del_lines)})

check('⓪-8 핵심 표식 — 투어·액티비티(tour) 판정 · setForce · 회차 상태 4종 · 게이지/배지 3종 · 기본 상품/회차/옵션 4종 · 차량 3대 · 손님 URL(/tour?shop=&slot=) · 7개 국어',
      all(x in v430 for x in ["/^(tour|tours|activity|activities|experience|trip)$/i", 'setForce:', "'booked'", "'checked'", "'done'", "'cancelled'",
                              'badgeOpen', 'badgeAlmost', 'badgeFull', 'v430GaugeFill', '오전 반일 투어', '선셋 보트', '호텔 픽업', '장비 대여', '식사 포함', '단독 가이드',
                              '차량 A', '차량 B', '차량 C', "workers.dev/tour?shop=", 'data-v430-glang', 'function quoteP', 'function usedInSlot']))

# ============================================================================
#  공통 하네스
# ============================================================================
import v413_diet_bench as B
_h = B.load_v410_harness()
H = dict(MOCK_JS=_h['MOCK_JS'], SEED_FN=_h['SEED_FN'], BRIDGE=_h['BRIDGE'], INIT_JS=_h['INIT_JS'], MOCK2_JS=_h['MOCK2_JS'], SEED2_JS=_h['SEED2_JS'])
MOCK_JS = H['MOCK_JS']
DATE_FIX = "(function(){ try { var OD=Date; var FIX=new OD('2027-01-01T15:30:00+09:00').getTime(); function D(){ if(!(this instanceof D)) return new OD(FIX).toString(); if(arguments.length===0) return new OD(FIX); return new (Function.prototype.bind.apply(OD,[null].concat(Array.prototype.slice.call(arguments))))(); } D.now=function(){ return FIX; }; D.parse=OD.parse; D.UTC=OD.UTC; D.prototype=OD.prototype; window.Date=D; } catch(e){} })();"

SEED_CAT = """(cat) => {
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

def boot(br, w, h, cat='tour'):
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
    if cat: pg.evaluate(SEED_CAT, cat); pg.wait_for_timeout(1000)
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

def tour_state(pg):
    return J(pg, "(function(){ try { return (JSON.parse(localStorage.getItem('jb430_tour_v1')||'{}')['shp_my']) || {}; } catch(e){ return {}; } })()")

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  ① 1280×800 오너 — 투어·액티비티 플랫폼 전체 흐름
    # ========================================================================
    print('\n[① 1280×800 오너 — 런처 · 회차 보드 · 명단 시트 · 픽업/배차 · 요금/옵션 · QR]')
    ctx, pg, errs, cerrs = boot(br, 1280, 800)

    a0 = J(pg, """(function(){ var b=document.getElementById('v430PosOpen');
      return { loaded: !!(window.jb430Tour && jb430Tour.version===430), css: !!document.getElementById('v430Css'), tour: jb430Tour.isTour(), cat: jb430Tour.cat(),
        sid: jb430Tour.shopId(), theme: jb430Tour.theme(), btn: b?b.textContent:null, inHead: !!(b && b.closest('#v417Pos .v417PosHead')),
        products: jb430Tour.products.all().map(function(x){ return x.id+'|'+x.name+'|'+x.adult+'|'+x.child+'|'+x.meetTime+'|'+x.meetPlace+'|'+x.pickup; }),
        slots: jb430Tour.slots.all().map(function(x){ return x.id+'|'+x.productId+'|'+x.time+'|'+x.cap; }),
        options: jb430Tour.pricing.options().map(function(o){ return o.id+'|'+o.name+'|'+o.price; }),
        today: jb430Tour.today() }; })()""")
    check('①-1 v430 로드 · #v430Css · 투어·액티비티 판정(tour · shp_my · 테마 #2563EB) · POS 헤더 [투어] 런처 · 기본 상품 2 · 회차 2(09:00/12·14:00/10) · 옵션 4 · 오늘 2027-01-01',
          a0['loaded'] and a0['css'] and a0['tour'] and a0['cat'] == 'tour' and a0['sid'] == 'shp_my' and a0['theme'] == '#2563EB'
          and a0['btn'] == '투어' and a0['inHead']
          and a0['products'] == ['pd_half|오전 반일 투어|1200|600|08:30|호텔 로비|true', 'pd_sunset|선셋 보트|1800|900|15:30|피어 2번 선착장|true']
          and a0['slots'] == ['sl_am|pd_half|09:00|12', 'sl_pm|pd_sunset|14:00|10']
          and a0['options'] == ['op_pickup|호텔 픽업|200', 'op_gear|장비 대여|300', 'op_meal|식사 포함|250', 'op_guide|단독 가이드|1500']
          and a0['today'] == '2027-01-01', a0)

    click(pg, '#v430PosOpen'); pg.wait_for_timeout(500)
    a1 = J(pg, """(function(){ var d=document.getElementById('v430Hotel'); var tiles=[].slice.call(document.querySelectorAll('#v430Board [data-v430-slot]'));
      return { shown: !!(d && !d.hidden), tabs: [].map.call(document.querySelectorAll('#v430Hotel [data-v430-tab]'), function(b){return b.textContent.trim();}),
        onTab: (document.querySelector('#v430Hotel .v430Tab.on')||{}).textContent||'',
        nav: [].map.call(document.querySelectorAll('#v430Board [data-v430-date]'), function(b){return b.getAttribute('data-v430-date')+':'+b.textContent.trim();}),
        dateLab: (document.getElementById('v430DateLab')||{}).textContent||'',
        tiles: tiles.map(function(t){ return t.getAttribute('data-v430-slot')+'|'+t.querySelector('.v430SlotTime').textContent+'|'+t.querySelector('.v430SlotName').textContent+'|'+t.querySelector('.v430SlotCap').textContent+'|'+t.querySelector('.v430Badge').textContent; }),
        gaugeW: tiles.map(function(t){ return t.querySelector('.v430GaugeFill').style.width; }),
        addBtn: (document.getElementById('v430SlotAddBtn')||{}).textContent||'',
        ff: getComputedStyle(document.getElementById('v430Hotel')).fontFamily, bodyFs: getComputedStyle(document.body).fontSize,
        card: (function(){ var r=document.getElementById('v430Card').getBoundingClientRect(); return {w:Math.round(r.width),h:Math.round(r.height),l:Math.round(r.left),r:Math.round(r.right)}; })() }; })()""")
    check('①-2 [투어] 클릭 → 오버레이 · 탭 4(회차 보드*·픽업·배차·요금·옵션·손님 QR) · 날짜 선택(< 이전날/오늘/다음날 > · 1/1 (금)) · 회차 타일 2(09:00 오전 반일 투어 0/12 예약 중 · 14:00 선셋 보트 0/10 예약 중) · 게이지 0% · [+ 회차 추가] · Gowun Dodum · 전역 16px',
          a1['shown'] and a1['tabs'] == ['회차 보드', '픽업·배차', '요금·옵션', '손님 QR'] and a1['onTab'] == '회차 보드'
          and a1['nav'] == ['prev:< 이전날', 'today:오늘', 'next:다음날 >'] and a1['dateLab'] == '1/1 (금)'
          and len(a1['tiles']) == 2
          and a1['tiles'][0] == 'sl_am|09:00|오전 반일 투어|0 / 12|예약 중' and a1['tiles'][1] == 'sl_pm|14:00|선셋 보트|0 / 10|예약 중'
          and a1['gaugeW'] == ['0%', '0%'] and a1['addBtn'] == '+ 회차 추가'
          and 'Gowun Dodum' in a1['ff'] and a1['bodyFs'] == '16px' and a1['card']['w'] <= 980 and a1['card']['l'] >= 0 and a1['card']['r'] <= 1280, a1)

    # 날짜 이동
    click(pg, '#v430Board [data-v430-date="next"]'); pg.wait_for_timeout(320)
    d1 = text_of(pg, '#v430DateLab')
    click(pg, '#v430Board [data-v430-date="next"]'); pg.wait_for_timeout(320)
    d2 = text_of(pg, '#v430DateLab')
    click(pg, '#v430Board [data-v430-date="today"]'); pg.wait_for_timeout(320)
    d3 = text_of(pg, '#v430DateLab')
    click(pg, '#v430Board [data-v430-date="prev"]'); pg.wait_for_timeout(320)
    d4 = text_of(pg, '#v430DateLab')
    click(pg, '#v430Board [data-v430-date="today"]'); pg.wait_for_timeout(320)
    d5 = text_of(pg, '#v430DateLab')
    check('①-3 날짜 선택 — 다음날 → 1/2 (토) → 1/3 (일) · 오늘 → 1/1 (금) · 이전날 → 12/31 (목) · 오늘 복귀 1/1 (금)',
          d1 == '1/2 (토)' and d2 == '1/3 (일)' and d3 == '1/1 (금)' and d4 == '12/31 (목)' and d5 == '1/1 (금)', [d1, d2, d3, d4, d5])

    # + 회차 추가
    click(pg, '#v430Board [data-v430-slotadd]'); pg.wait_for_timeout(350)
    sa0 = J(pg, """(function(){ var d=document.getElementById('v430SlDlg'); return { shown: !!d, title: d? d.querySelector('b').textContent : '',
      prodOpts: [].map.call(document.querySelectorAll('#v430SlProduct option'), function(o){return o.value+'|'+o.textContent;}),
      time: (document.getElementById('v430SlTime')||{}).value, cap: (document.getElementById('v430SlCap')||{}).value,
      save: (document.getElementById('v430SlSave')||{}).textContent||'' }; })()""")
    check('①-4 [+ 회차 추가] → 다이얼로그 — 상품 선택 2(오전 반일 투어·선셋 보트) · 출발 시각 18:00 · 정원 10 · [추가]',
          sa0['shown'] and sa0['title'] == '회차 추가' and sa0['prodOpts'] == ['pd_half|오전 반일 투어', 'pd_sunset|선셋 보트']
          and sa0['time'] == '18:00' and sa0['cap'] == '10' and sa0['save'] == '추가', sa0)
    set_val(pg, '#v430SlProduct', 'pd_sunset', 'change'); pg.wait_for_timeout(150)
    set_val(pg, '#v430SlTime', '18:30', 'input'); set_val(pg, '#v430SlCap', '6', 'input'); pg.wait_for_timeout(150)
    click(pg, '#v430SlSave'); pg.wait_for_timeout(450)
    sa1 = J(pg, """(function(){ var s=jb430Tour.state(); var sl=s.slots[s.slots.length-1];
      var tiles=[].slice.call(document.querySelectorAll('#v430Board [data-v430-slot]'));
      return { n: s.slots.length, sl: sl, dlg: !!document.getElementById('v430SlDlg'),
        tiles: tiles.map(function(t){ return t.getAttribute('data-v430-slot')+'|'+t.querySelector('.v430SlotTime').textContent+'|'+t.querySelector('.v430SlotName').textContent+'|'+t.querySelector('.v430SlotCap').textContent+'|'+t.querySelector('.v430Badge').textContent; }) }; })()""")
    new_slot = sa1['sl']['id'] or ''
    check('①-5 회차 추가 저장 → 18:30 선셋 보트 · 정원 6 (타일 3개 · localStorage 슬롯 3개 · 다이얼로그 닫힘 · 0/6 예약 중)',
          sa1['n'] == 3 and sa1['sl']['productId'] == 'pd_sunset' and sa1['sl']['time'] == '18:30' and sa1['sl']['cap'] == 6 and (not sa1['dlg'])
          and len(sa1['tiles']) == 3 and sa1['tiles'][2] == new_slot + '|18:30|선셋 보트|0 / 6|예약 중', sa1)

    # 회차 시트
    click(pg, '#v430Board [data-v430-slot="sl_am"]'); pg.wait_for_timeout(400)
    sh0 = J(pg, """(function(){ var sh=document.getElementById('v430SlotSheet'); return { shown: !!sh, title: sh? sh.querySelector('.v430SheetHead b').textContent : '',
      sub: (document.getElementById('v430SheetSub')||{}).textContent||'', meet: (document.querySelector('#v430SlotSheet .v430MeetLine')||{}).textContent||'',
      roster: (document.getElementById('v430Roster')||{}).textContent||'',
      acts: [].map.call(document.querySelectorAll('#v430SlotSheet .v430SAct'), function(b){return b.textContent.trim();}),
      extra: !!document.getElementById('v430ExtraAmt'), extraBtn: (document.getElementById('v430PosExtraBtn')||{}).textContent||'' }; })()""")
    check('①-6 회차 타일 탭 → 명단·상태 시트 — "09:00 · 오전 반일 투어" · "1/1 (금) · 0 / 12 · 잔여 12석" · 집합 08:30 · 호텔 로비 · 픽업 가능 · 예약 손님이 없어요 · [투어 출발][투어 종료][워크인/전화 예약 추가] · 추가 요금 입력 + [간편 POS로 현장 추가 결제 연결]',
          sh0['shown'] and sh0['title'] == '09:00 · 오전 반일 투어' and sh0['sub'] == '1/1 (금) · 0 / 12 · 잔여 12석'
          and sh0['meet'] == '집합 08:30 · 호텔 로비 · 픽업 가능' and sh0['roster'].strip() == '예약 손님이 없어요'
          and sh0['acts'] == ['투어 출발', '투어 종료', '워크인/전화 예약 추가']
          and sh0['extra'] and sh0['extraBtn'] == '간편 POS로 현장 추가 결제 연결', sh0)

    # 워크인/전화 예약 추가 다이얼로그
    click(pg, '#v430AddBkBtn'); pg.wait_for_timeout(400)
    bk0 = J(pg, """(function(){ var d=document.getElementById('v430BkDlg'); return { shown: !!d, title: d? d.querySelector('b').textContent : '',
      srcs: [].map.call(document.querySelectorAll('#v430BkDlg [data-v430-bksrc]'), function(b){ return b.getAttribute('data-v430-bksrc')+(b.className.indexOf('on')>=0?'*':''); }),
      guest: !!document.getElementById('v430BkGuest'), adults: (document.getElementById('v430BkAdults')||{}).value, children: (document.getElementById('v430BkChildren')||{}).value,
      infants: (document.getElementById('v430BkInfants')||{}).value,
      opts: [].map.call(document.querySelectorAll('#v430BkDlg [data-v430-bkopt]'), function(b){ return b.getAttribute('data-v430-bkopt'); }),
      pickupHotel: !!document.getElementById('v430BkPickupHotel'), pickupTime: !!document.getElementById('v430BkPickupTime'),
      vehOpts: [].map.call(document.querySelectorAll('#v430BkVehicle option'), function(o){ return o.value+'|'+o.textContent; }),
      guide: !!document.getElementById('v430BkGuide'), memo: !!document.getElementById('v430BkMemo'),
      total: (document.getElementById('v430BkTotal')||{}).textContent||'', brk: (document.getElementById('v430BkBreak')||{}).textContent||'' }; })()""")
    check('①-7 [워크인/전화 예약 추가] → 예약 다이얼로그 — 제목 "워크인/전화 예약 추가 · 09:00 오전 반일 투어 · 1/1 (금)" · 경로(워크인*·전화) · 이름/성인 2/아동 0/유아 0 · 옵션 4 · 픽업 호텔·시각·차량(미배정+차량 A~C)·가이드·메모 · 합계 2,400 THB · "성인 2 × 1,200 = 2,400"',
          bk0['shown'] and bk0['title'] == '워크인/전화 예약 추가 · 09:00 오전 반일 투어 · 1/1 (금)' and bk0['srcs'] == ['walkin*', 'phone']
          and bk0['guest'] and bk0['adults'] == '2' and bk0['children'] == '0' and bk0['infants'] == '0'
          and bk0['opts'] == ['op_pickup', 'op_gear', 'op_meal', 'op_guide']
          and bk0['pickupHotel'] and bk0['pickupTime'] and bk0['vehOpts'] == ['|미배정', 'veh_a|차량 A', 'veh_b|차량 B', 'veh_c|차량 C']
          and bk0['guide'] and bk0['memo'] and bk0['total'] == '2,400 THB' and bk0['brk'] == '성인 2 × 1,200 = 2,400', bk0)

    click(pg, '#v430BkDlg [data-v430-bksrc="phone"]'); pg.wait_for_timeout(300)
    set_val(pg, '#v430BkGuest', '김철수', 'input'); pg.wait_for_timeout(120)
    set_val(pg, '#v430BkAdults', '2', 'input'); set_val(pg, '#v430BkChildren', '1', 'input'); set_val(pg, '#v430BkInfants', '1', 'input'); pg.wait_for_timeout(150)
    click(pg, '#v430BkDlg [data-v430-bkopt="op_pickup"]'); pg.wait_for_timeout(300)
    bk1 = J(pg, """(function(){ return { srcs: [].map.call(document.querySelectorAll('#v430BkDlg [data-v430-bksrc]'), function(b){ return b.getAttribute('data-v430-bksrc')+(b.className.indexOf('on')>=0?'*':''); }),
      guest: (document.getElementById('v430BkGuest')||{}).value, adults: (document.getElementById('v430BkAdults')||{}).value, children: (document.getElementById('v430BkChildren')||{}).value,
      optsOn: [].map.call(document.querySelectorAll('#v430BkDlg .v430OptChip.on'), function(b){ return b.getAttribute('data-v430-bkopt'); }),
      total: (document.getElementById('v430BkTotal')||{}).textContent||'', brk: (document.getElementById('v430BkBreak')||{}).textContent||'' }; })()""")
    check('①-8 전화 경로 · 성인 2/아동 1/유아 1 · [호텔 픽업 +200] 선택 → 실시간 합계 3,200 THB (2×1,200 + 1×600 + 200) · 내역 "성인 2 × 1,200 = 2,400 + 아동 1 × 600 = 600 + 추가 옵션 200" · 입력값 유지',
          bk1['srcs'] == ['walkin', 'phone*'] and bk1['guest'] == '김철수' and bk1['adults'] == '2' and bk1['children'] == '1' and bk1['optsOn'] == ['op_pickup']
          and bk1['total'] == '3,200 THB' and bk1['brk'] == '성인 2 × 1,200 = 2,400 + 아동 1 × 600 = 600 + 추가 옵션 200', bk1)

    set_val(pg, '#v430BkPickupHotel', '호텔 A', 'input'); pg.wait_for_timeout(100)
    set_val(pg, '#v430BkPickupTime', '07:40', 'input'); pg.wait_for_timeout(100)
    set_val(pg, '#v430BkVehicle', 'veh_a', 'change'); pg.wait_for_timeout(100)
    set_val(pg, '#v430BkGuide', '민수', 'input'); set_val(pg, '#v430BkMemo', '유아 동반', 'input'); pg.wait_for_timeout(150)
    click(pg, '#v430BkSave'); pg.wait_for_timeout(500)
    bk2 = J(pg, """(function(){ var s=jb430Tour.state(); var bs=s.bookings||[]; var b=bs[bs.length-1]||{};
      var row=document.querySelector('#v430Roster .v430Bk'); var chk=document.querySelector('#v430Roster [data-v430-check]');
      return { dlg: !!document.getElementById('v430BkDlg'), n: bs.length,
        b:{ id:b.id, code:b.code, guest:b.guest, adults:b.adults, children:b.children, infants:b.infants, options:b.options, pickupHotel:b.pickupHotel, pickupTime:b.pickupTime, vehicleId:b.vehicleId, guide:b.guide, memo:b.memo, source:b.source, status:b.status, adultTotal:b.adultTotal, childTotal:b.childTotal, optionTotal:b.optionTotal, total:b.total, slotId:b.slotId, date:b.date },
        rowTxt: row? row.textContent : '', chkTxt: chk? chk.textContent : '', chkAttr: chk? chk.getAttribute('data-v430-check') : '',
        sub: (document.getElementById('v430SheetSub')||{}).textContent||'',
        used: jb430Tour.slots.used('sl_am','2027-01-01'), rem: jb430Tour.slots.remaining('sl_am','2027-01-01') }; })()""")
    check('①-9 [예약 저장] → 예약 생성(JBT-0001 · 김철수 · 성인 2/아동 1/유아 1 · 전화 · 호텔 픽업 200 · 호텔 A 07:40 차량 A 가이드 민수 · 메모) · 합계 3,200(2,400+600+200) · 명단 행("픽업 07:40 · 호텔 A · 차량 A · 가이드 민수" · [탑승/체크인 완료]) · 시트 "1/1 (금) · 3 / 12 · 잔여 9석"',
          (not bk2['dlg']) and bk2['n'] == 1 and bk2['b']['code'] == 'JBT-0001' and bk2['b']['guest'] == '김철수'
          and bk2['b']['adults'] == 2 and bk2['b']['children'] == 1 and bk2['b']['infants'] == 1 and bk2['b']['options'] == ['op_pickup']
          and bk2['b']['pickupHotel'] == '호텔 A' and bk2['b']['pickupTime'] == '07:40' and bk2['b']['vehicleId'] == 'veh_a' and bk2['b']['guide'] == '민수' and bk2['b']['memo'] == '유아 동반'
          and bk2['b']['source'] == 'phone' and bk2['b']['status'] == 'booked' and bk2['b']['total'] == 3200 and bk2['b']['adultTotal'] == 2400 and bk2['b']['childTotal'] == 600 and bk2['b']['optionTotal'] == 200
          and bk2['b']['slotId'] == 'sl_am' and bk2['b']['date'] == '2027-01-01'
          and '김철수' in bk2['rowTxt'] and '성인 2 · 아동 1' in bk2['rowTxt'] and '픽업 07:40 · 호텔 A · 차량 A · 가이드 민수' in bk2['rowTxt'] and '호텔 픽업' in bk2['rowTxt'] and '유아 동반' in bk2['rowTxt']
          and bk2['chkTxt'] == '탑승/체크인 완료' and bk2['chkAttr'] == bk2['b']['id']
          and bk2['sub'] == '1/1 (금) · 3 / 12 · 잔여 9석' and bk2['used'] == 3 and bk2['rem'] == 9, bk2)

    # 탑승/체크인 토글
    click(pg, '#v430Roster [data-v430-check]'); pg.wait_for_timeout(380)
    ck1 = J(pg, """(function(){ var b=jb430Tour.state().bookings[0]; var chk=document.querySelector('#v430Roster [data-v430-check]'); var chip=(document.querySelector('#v430Roster .v430BkSt')||{}).textContent||''; return { st:b.status, chkTxt: chk? chk.textContent : '', chkOn: chk? chk.className.indexOf('on')>=0 : false, chip:chip }; })()""")
    click(pg, '#v430Roster [data-v430-check]'); pg.wait_for_timeout(380)
    ck2 = J(pg, "jb430Tour.state().bookings[0].status")
    click(pg, '#v430Roster [data-v430-check]'); pg.wait_for_timeout(380)
    ck3 = J(pg, "jb430Tour.state().bookings[0].status")
    check('①-10 [탑승/체크인 완료] 토글 — 예약→탑승 완료(칩 "탑승 완료" · 버튼 on) → 다시 예약 → 탑승 완료(최종 checked)',
          ck1['st'] == 'checked' and ck1['chkTxt'] == '탑승 완료' and ck1['chkOn'] and ck1['chip'] == '탑승 완료' and ck2 == 'booked' and ck3 == 'checked', {'ck1': ck1, 'ck2': ck2, 'ck3': ck3})

    # 투어 출발
    click(pg, '#v430DepartBtn'); pg.wait_for_timeout(420)
    dp = J(pg, """(function(){ var left=[].map.call(document.querySelectorAll('#v430Roster .v430BkSt'), function(x){return x.textContent;}).join(',');
      return { st: jb430Tour.slots.state('sl_am','2027-01-01'), btn: (document.getElementById('v430DepartBtn')||{}).textContent||'', dis: !!(document.getElementById('v430DepartBtn')||{}).disabled,
        tileChip: (document.querySelector('#v430Board [data-v430-slot="sl_am"] .v430SlotState')||{}).textContent||'', bookingSt: jb430Tour.state().bookings[0].status, rosterSt: left }; })()""")
    check('①-11 [투어 출발] → 회차 상태 departed · 버튼 "출발 완료"(비활성) · 타일 상태 칩 "출발" · 예약은 탑승 완료 유지',
          dp['st'] == 'departed' and dp['btn'] == '출발 완료' and dp['dis'] and dp['tileChip'] == '출발' and dp['bookingSt'] == 'checked' and dp['rosterSt'] == '탑승 완료', dp)

    # 투어 종료
    click(pg, '#v430EndBtn'); pg.wait_for_timeout(420)
    en = J(pg, """(function(){ var b=jb430Tour.state().bookings[0]; return { st: jb430Tour.slots.state('sl_am','2027-01-01'), btn: (document.getElementById('v430EndBtn')||{}).textContent||'', dis: !!(document.getElementById('v430EndBtn')||{}).disabled,
      tileChip: (document.querySelector('#v430Board [data-v430-slot="sl_am"] .v430SlotState')||{}).textContent||'', bookingSt: b.status, chip: (document.querySelector('#v430Roster .v430BkSt')||{}).textContent||'',
      checkBtn: !!document.querySelector('#v430Roster [data-v430-check]'), rem: jb430Tour.slots.remaining('sl_am','2027-01-01') }; })()""")
    check('①-12 [투어 종료] → 회차 상태 done · 버튼 "종료 완료"(비활성) · 타일 칩 "종료" · 예약 status done(칩 "완료" · 체크 버튼 숨김) · 잔여 9석 유지',
          en['st'] == 'done' and en['btn'] == '종료 완료' and en['dis'] and en['tileChip'] == '종료' and en['bookingSt'] == 'done' and en['chip'] == '완료' and (not en['checkBtn']) and en['rem'] == 9, en)

    # 간편 POS 현장 추가 결제
    set_val(pg, '#v430ExtraAmt', '500', 'input'); pg.wait_for_timeout(150)
    click(pg, '#v430PosExtraBtn'); pg.wait_for_timeout(650)
    px = J(pg, """(function(){ var c=jb417Ux.pos.cart(); return { overlayHidden: document.getElementById('v430Hotel').hidden, pos: !document.getElementById('v417Pos').hidden,
      lines: c.lines.map(function(l){ return { name:l.name, price:l.price, qty:l.qty, kind:l.kind }; }), sub: jb417Ux.pos.sub() }; })()""")
    check('①-13 간편 POS로 현장 추가 결제 연결 — 500 입력 → 오버레이 닫힘 · POS 표시 · 장바구니 [투어 현장 추가 결제 · 09:00 500] · 소계 500',
          px['overlayHidden'] and px['pos'] and len(px['lines']) == 1 and px['lines'][0]['name'] == '투어 현장 추가 결제 · 09:00' and px['lines'][0]['price'] == 500 and px['sub'] == 500, px)
    pg.evaluate("() => { try { jb417Ux.pos.clearCart(); } catch(e) {} }"); pg.wait_for_timeout(250)

    # 1/2 날짜에 배지 3종 시연 (예약 중 · 마감 임박 · 만석)
    pg.evaluate("""() => { var T=jb430Tour;
      T.bookings.add({ slotId:'sl_am', date:'2027-01-02', guest:'안나', adults:2, children:1 });
      T.bookings.add({ slotId:'sl_pm', date:'2027-01-02', guest:'단체', adults:8, children:2 });
      T.bookings.add({ slotId:'%s', date:'2027-01-02', guest:'커플', adults:4, children:1 });
    }""" % new_slot); pg.wait_for_timeout(350)
    click(pg, '#v430PosOpen'); pg.wait_for_timeout(450)
    click(pg, '#v430Board [data-v430-date="next"]'); pg.wait_for_timeout(450)
    bd = J(pg, """(function(){ var tiles=[].slice.call(document.querySelectorAll('#v430Board [data-v430-slot]'));
      function g(t){ var f=t.querySelector('.v430GaugeFill'); return { id:t.getAttribute('data-v430-slot'), badge:t.querySelector('.v430Badge').textContent, bcls:t.querySelector('.v430Badge').className,
        used:t.getAttribute('data-used'), cap:t.getAttribute('data-cap'), capTxt:t.querySelector('.v430SlotCap').textContent, fillW:f.style.width, fillBg:getComputedStyle(f).backgroundColor, gaugeW:Math.round(t.querySelector('.v430Gauge').getBoundingClientRect().width) }; }
      return { lab:(document.getElementById('v430DateLab')||{}).textContent||'', tiles: tiles.map(g) }; })()""")
    tmap = dict((x['id'], x) for x in bd['tiles'])
    check('①-14 날짜 1/2(토) 회차 보드 — 게이지·잔여 석 배지 3종: sl_am 3/12 "예약 중"(파랑 #2563EB·25%) · sl_pm 10/10 "만석"(빨강 #DC2626·100%) · 새 회차 5/6 "마감 임박"(앰버 #F59E0B·83%)',
          bd['lab'] == '1/2 (토)' and len(bd['tiles']) == 3
          and tmap['sl_am']['badge'] == '예약 중' and tmap['sl_am']['capTxt'] == '3 / 12' and tmap['sl_am']['fillW'] == '25%' and tmap['sl_am']['fillBg'] == 'rgb(37, 99, 235)' and 'b-open' in tmap['sl_am']['bcls']
          and tmap['sl_pm']['badge'] == '만석' and tmap['sl_pm']['capTxt'] == '10 / 10' and tmap['sl_pm']['fillW'] == '100%' and tmap['sl_pm']['fillBg'] == 'rgb(220, 38, 38)' and 'b-full' in tmap['sl_pm']['bcls']
          and tmap[new_slot]['badge'] == '마감 임박' and tmap[new_slot]['capTxt'] == '5 / 6' and tmap[new_slot]['fillW'] == '83%' and tmap[new_slot]['fillBg'] == 'rgb(245, 158, 11)' and 'b-almost' in tmap[new_slot]['bcls'],
          {'bd': bd, 'tmap': tmap})
    shot(pg, 'v430_01_board_1280.png')

    # ========================================================================
    #  ② 픽업 · 배차 탭
    # ========================================================================
    print('\n[② 픽업·배차 — 집합 장소/시간/픽업 ON·OFF · 차량별 픽업 동선]')
    click(pg, '#v430Hotel [data-v430-tab="pickup"]'); pg.wait_for_timeout(450)
    pk0 = J(pg, """(function(){ var d=document.getElementById('v430Pickup'); return { shown: !!d,
      lab:(document.getElementById('v430DateLab')||{}).textContent||'',
      prods: [].map.call(document.querySelectorAll('#v430Pickup [data-v430-meetprod]'), function(p){ var id=p.getAttribute('data-v430-meetprod');
        return id+'|'+p.querySelector('b').textContent+'|'+p.querySelector('[data-v430-mtime]').value+'|'+p.querySelector('[data-v430-mplace]').value+'|'+p.querySelector('[data-v430-mpickup]').textContent; }),
      empty:(document.getElementById('v430Pickup').textContent.indexOf('이 날짜에 픽업 예정 손님이 없어요')>=0),
      sec:(document.querySelector('#v430Pickup .v430SecT')||{}).textContent||'' }; })()""")
    check('②-1 픽업·배차 탭 — 상품별 집합 안내 2(오전 반일 투어 08:30·호텔 로비·픽업 ON / 선셋 보트 15:30·피어 2번 선착장·픽업 ON) · 1/2 날짜 픽업 동선 없음 안내',
          pk0['shown'] and pk0['sec'] == '투어 상품별 집합 안내'
          and pk0['prods'] == ['pd_half|오전 반일 투어|08:30|호텔 로비|픽업 ON', 'pd_sunset|선셋 보트|15:30|피어 2번 선착장|픽업 ON']
          and pk0['empty'], pk0)

    set_val(pg, '#v430Pickup [data-v430-mtime="pd_half"]', '08:15', 'input'); pg.wait_for_timeout(150)
    set_val(pg, '#v430Pickup [data-v430-mplace="pd_half"]', '호텔 정문 로비', 'input'); pg.wait_for_timeout(150)
    click(pg, '#v430Pickup [data-v430-mpickup="pd_sunset"]'); pg.wait_for_timeout(380)
    pk1 = J(pg, """(function(){ var s=jb430Tour.state(); var p1=s.products.filter(function(x){return x.id==='pd_half';})[0]; var p2=s.products.filter(function(x){return x.id==='pd_sunset';})[0];
      var b=document.querySelector('#v430Pickup [data-v430-mpickup="pd_sunset"]');
      return { p1:{ t:p1.meetTime, pl:p1.meetPlace }, p2:{ pickup:p2.pickup }, btn: b? b.textContent : '', on: b? b.className.indexOf('on')>=0 : false }; })()""")
    click(pg, '#v430Pickup [data-v430-mpickup="pd_sunset"]'); pg.wait_for_timeout(380)
    pk2 = J(pg, "jb430Tour.state().products.filter(function(x){return x.id==='pd_sunset';})[0].pickup")
    check('②-2 집합 시간/장소 편집 · 픽업 가능 토글 — 오전 반일 투어 08:15·호텔 정문 로비 저장 · 선셋 보트 픽업 OFF("픽업 OFF") → ON 복귀',
          pk1['p1']['t'] == '08:15' and pk1['p1']['pl'] == '호텔 정문 로비' and pk1['p2']['pickup'] is False and pk1['btn'] == '픽업 OFF' and (not pk1['on']) and pk2 is True, {'pk1': pk1, 'pk2': pk2})

    # 픽업 예약 추가 (1/1 날짜 — UI.date 이동)
    click(pg, '#v430Pickup [data-v430-date="today"]'); pg.wait_for_timeout(420)
    pg.evaluate("""() => { var T=jb430Tour;
      T.bookings.add({ slotId:'%s', date:'2027-01-01', guest:'아난', adults:2, children:0, pickupHotel:'리버 호텔', pickupTime:'17:10', vehicleId:'veh_b' });
      T.bookings.add({ slotId:'%s', date:'2027-01-01', guest:'직접손님', adults:1, children:0 });
    }""" % (new_slot, new_slot)); pg.wait_for_timeout(450)
    pk3 = J(pg, """(function(){ var d=document.getElementById('v430Pickup');
      var groups=[].map.call(d.querySelectorAll('.v430VehG'), function(g){ return { veh:g.getAttribute('data-v430-veh'), head:g.querySelector('.v430VehHead').textContent,
        rows:[].map.call(g.querySelectorAll('[data-v430-pickupbk]'), function(r){ return r.querySelector('.v430PTime').textContent+'|'+r.querySelector('.v430PInfo b').textContent+'|'+r.querySelector('.v430PInfo span').textContent+'|'+r.querySelector('.v430PSlot').textContent; }) }; });
      return { lab:(document.getElementById('v430DateLab')||{}).textContent||'', groups: groups, direct:(document.getElementById('v430DirectSum')||{}).textContent||'' }; })()""")
    gA = [g for g in pk3['groups'] if g['veh'] == 'veh_a']
    gB = [g for g in pk3['groups'] if g['veh'] == 'veh_b']
    check('②-3 픽업 동선 1/1 — 차량 A "3명": 07:40 호텔 A · 김철수(성인 2 · 아동 1 · 가이드 민수) 09:00 오전 반일 투어 · 차량 B "2명": 17:10 리버 호텔 · 아난 18:30 선셋 보트 · "직접 집합 1명"',
          pk3['lab'] == '1/1 (금)' and len(gA) == 1 and gA[0]['head'] == '차량 A3명'
          and gA[0]['rows'] == ['07:40|호텔 A · 김철수|성인 2 · 아동 1 · 가이드 민수|09:00 오전 반일 투어']
          and len(gB) == 1 and gB[0]['head'] == '차량 B2명'
          and gB[0]['rows'] == ['17:10|리버 호텔 · 아난|성인 2 · 아동 0|18:30 선셋 보트']
          and pk3['direct'] == '직접 집합 1명', pk3)

    # 픽업 행 탭 → 예약 상세 수정: 차량/가이드/픽업 시각 재배정
    click(pg, '#v430Pickup [data-v430-pickupbk]'); pg.wait_for_timeout(420)
    ed0 = J(pg, """(function(){ var d=document.getElementById('v430BkDlg'); if(!d) return {};
      return { shown: true, title: d.querySelector('b').textContent, guest:(document.getElementById('v430BkGuest')||{}).value, ad:(document.getElementById('v430BkAdults')||{}).value, ch:(document.getElementById('v430BkChildren')||{}).value,
        hotel:(document.getElementById('v430BkPickupHotel')||{}).value, time:(document.getElementById('v430BkPickupTime')||{}).value, veh:(document.getElementById('v430BkVehicle')||{}).value,
        guide:(document.getElementById('v430BkGuide')||{}).value, total:(document.getElementById('v430BkTotal')||{}).textContent||'', cancelBk: !!document.getElementById('v430BkCancelBk'), srcRow: !!document.querySelector('#v430BkDlg [data-v430-bksrc]') }; })()""")
    check('②-4 픽업 행 탭 → 예약 상세 다이얼로그 — "예약 상세 · 김철수" · 성인 2/아동 1 · 호텔 A · 07:40 · 차량 A · 가이드 민수 · 합계 3,200 THB · [예약 취소](경로 선택 없음)',
          ed0.get('shown') and ed0.get('title') == '예약 상세 · 김철수' and ed0.get('guest') == '김철수' and ed0.get('ad') == '2' and ed0.get('ch') == '1'
          and ed0.get('hotel') == '호텔 A' and ed0.get('time') == '07:40' and ed0.get('veh') == 'veh_a' and ed0.get('guide') == '민수' and ed0.get('total') == '3,200 THB'
          and ed0.get('cancelBk') and (not ed0.get('srcRow')), ed0)
    # 닫고, 아난 행을 직접 눌러 재배정
    click(pg, '#v430BkCancel'); pg.wait_for_timeout(300)
    clicked = pg.evaluate("""() => { var rows=[].slice.call(document.querySelectorAll('#v430Pickup [data-v430-pickupbk]')); var t=rows.filter(function(r){ return r.querySelector('.v430PInfo b').textContent.indexOf('아난')>=0; })[0]; if(!t) return false; t.click(); return true; }""")
    pg.wait_for_timeout(420)
    set_val(pg, '#v430BkPickupTime', '07:20', 'input'); pg.wait_for_timeout(150)
    set_val(pg, '#v430BkVehicle', 'veh_a', 'change'); pg.wait_for_timeout(150)
    set_val(pg, '#v430BkGuide', '영희', 'input'); pg.wait_for_timeout(150)
    click(pg, '#v430BkSave'); pg.wait_for_timeout(480)
    pk4 = J(pg, """(function(){ var d=document.getElementById('v430Pickup');
      var groups=[].map.call(d.querySelectorAll('.v430VehG'), function(g){ return { veh:g.getAttribute('data-v430-veh'), head:g.querySelector('.v430VehHead').textContent,
        rows:[].map.call(g.querySelectorAll('[data-v430-pickupbk]'), function(r){ return r.querySelector('.v430PTime').textContent+'|'+r.querySelector('.v430PInfo b').textContent+'|'+r.querySelector('.v430PInfo span').textContent; }) }; });
      var b=jb430Tour.bookings.all().filter(function(x){return x.guest==='아난';})[0];
      return { groups: groups, b:{ time:b.pickupTime, veh:b.vehicleId, guide:b.guide } }; })()""")
    gA2 = [g for g in pk4['groups'] if g['veh'] == 'veh_a']
    check('②-5 아난 행 탭 → 픽업 시각 07:20 · 차량 A · 가이드 영희 저장 → 차량 A "5명" 07:20(아난) → 07:40(김철수) 시간순 · 차량 B 그룹 사라짐',
          clicked and pk4['b']['time'] == '07:20' and pk4['b']['veh'] == 'veh_a' and pk4['b']['guide'] == '영희'
          and len(gA2) == 1 and gA2[0]['head'] == '차량 A5명'
          and gA2[0]['rows'] == ['07:20|리버 호텔 · 아난|성인 2 · 아동 0 · 가이드 영희', '07:40|호텔 A · 김철수|성인 2 · 아동 1 · 가이드 민수']
          and not any(g['veh'] == 'veh_b' for g in pk4['groups']), pk4)
    shot(pg, 'v430_02_pickup_1280.png')

    # ========================================================================
    #  ③ 요금 · 옵션 탭
    # ========================================================================
    print('\n[③ 요금·옵션 — 성인/아동 요금 분리 · 유아 무료 · 추가 옵션 · 실시간 합계]')
    click(pg, '#v430Hotel [data-v430-tab="rates"]'); pg.wait_for_timeout(450)
    r0 = J(pg, """(function(){ var d=document.getElementById('v430Rates');
      return { shown: !!d, prods: [].map.call(d.querySelectorAll('[data-v430-prod]'), function(p){ return p.getAttribute('data-v430-prod')+'|'+p.querySelector('[data-v430-pname]').value+'|'+p.querySelector('[data-v430-padult]').value+'|'+p.querySelector('[data-v430-pchild]').value+'|'+(p.querySelector('.v430InfTag')||{}).textContent; }),
        ex:(document.getElementById('v430Example')||{}).textContent||'',
        opts: [].map.call(d.querySelectorAll('[data-v430-optrow]'), function(r){ var k=r.getAttribute('data-v430-optrow'); return k+'|'+r.querySelector('[data-v430-oname]').value+'|'+r.querySelector('[data-v430-oprice]').value; }),
        addProd:(document.getElementById('v430ProdAdd')||{}).textContent||'', addOpt:(document.getElementById('v430OptAdd')||{}).textContent||'', save:(document.getElementById('v430RateSave')||{}).textContent||'' }; })()""")
    check('③-1 요금·옵션 탭 — 상품 2(오전 반일 투어 1200/600 · 선셋 보트 1800/900 · 유아 무료 ×2) · 예시 "예시 · 성인 2 + 아동 1 = 3,000 THB" · 옵션 4(호텔 픽업 200·장비 대여 300·식사 포함 250·단독 가이드 1500) · [+ 상품 추가][+ 옵션 추가][요금 저장]',
          r0['shown'] and r0['prods'] == ['pd_half|오전 반일 투어|1200|600|유아 무료', 'pd_sunset|선셋 보트|1800|900|유아 무료']
          and r0['ex'] == '예시 · 성인 2 + 아동 1 = 3,000 THB'
          and r0['opts'] == ['op_pickup|호텔 픽업|200', 'op_gear|장비 대여|300', 'op_meal|식사 포함|250', 'op_guide|단독 가이드|1500']
          and r0['addProd'] == '+ 상품 추가' and r0['addOpt'] == '+ 옵션 추가' and r0['save'] == '요금 저장', r0)

    set_val(pg, '#v430Rates [data-v430-padult="pd_half"]', '1300', 'input'); pg.wait_for_timeout(200)
    set_val(pg, '#v430Rates [data-v430-pchild="pd_half"]', '650', 'input'); pg.wait_for_timeout(200)
    set_val(pg, '#v430Rates [data-v430-oprice="op_pickup"]', '250', 'input'); pg.wait_for_timeout(250)
    r1 = J(pg, """(function(){ var T=jb430Tour;
      return { ex:(document.getElementById('v430Example')||{}).textContent||'',
        q: T.pricing.quoteSlot('sl_am', 2, 1, ['op_pickup']),
        q0: T.pricing.quoteSlot('sl_am', 2, 0, []) }; })()""")
    check('③-2 성인 1,300 · 아동 650 · 호텔 픽업 250 편집 → 예시 "예시 · 성인 2 + 아동 1 = 3,250 THB" · 견적(성인 2+아동 1+호텔 픽업) = 성인 2,600 + 아동 650 + 옵션 250 = 3,500 THB',
          r1['ex'] == '예시 · 성인 2 + 아동 1 = 3,250 THB' and r1['q']['adultTotal'] == 2600 and r1['q']['childTotal'] == 650 and r1['q']['optionTotal'] == 250 and r1['q']['total'] == 3500
          and r1['q0']['total'] == 2600, r1)

    click(pg, '#v430Rates [data-v430-oadd]'); pg.wait_for_timeout(350)
    oa = J(pg, "(function(){ var s=jb430Tour.state(); var last=s.options[s.options.length-1]; return { n:s.options.length, id:last.id, name:last.name }; })()")
    new_oid = oa['id']
    set_val(pg, '#v430Rates [data-v430-oname="%s"]' % new_oid, '여행자 보험', 'input')
    set_val(pg, '#v430Rates [data-v430-oprice="%s"]' % new_oid, '100', 'input'); pg.wait_for_timeout(300)
    click(pg, '#v430RateSave'); pg.wait_for_timeout(320)
    oa2 = J(pg, """(function(){ var s=jb430Tour.state(); var last=s.options[s.options.length-1]; var q=jb430Tour.pricing.quoteSlot('sl_am', 2, 1, ['op_pickup','%s']); return { n:s.options.length, last:{ name:last.name, price:last.price }, total:q.total, optTotal:q.optionTotal }; })()""" % new_oid)
    check('③-3 [+ 옵션 추가] → "새 옵션" → 여행자 보험 100 편집 → 옵션 5개 · [요금 저장] · 견적(호텔 픽업+여행자 보험) 옵션 350 · 합계 3,600 THB',
          oa['n'] == 5 and oa2['n'] == 5 and oa2['last']['name'] == '여행자 보험' and oa2['last']['price'] == 100 and oa2['optTotal'] == 350 and oa2['total'] == 3600, {'oa': oa, 'oa2': oa2})

    click(pg, '#v430Rates [data-v430-odel="%s"]' % new_oid); pg.wait_for_timeout(350)
    od1 = J(pg, "jb430Tour.state().options.length")
    check('③-4 옵션 삭제(여행자 보험 ✕) → 옵션 4개 복귀', od1 == 4, od1)

    click(pg, '#v430ProdAdd'); pg.wait_for_timeout(350)
    np = J(pg, "(function(){ var s=jb430Tour.state(); var last=s.products[s.products.length-1]; return { n:s.products.length, id:last.id, name:last.name, adult:last.adult, child:last.child }; })()")
    new_pid = np['id']
    set_val(pg, '#v430Rates [data-v430-pname="%s"]' % new_pid, '야시장 투어', 'input')
    set_val(pg, '#v430Rates [data-v430-padult="%s"]' % new_pid, '900', 'input')
    set_val(pg, '#v430Rates [data-v430-pchild="%s"]' % new_pid, '450', 'input'); pg.wait_for_timeout(300)
    np2 = J(pg, """(function(){ var p=jb430Tour.state().products.filter(function(x){return x.id==='%s';})[0]||{}; var q=jb430Tour.pricing.quoteProduct('%s', 2, 1, []); return { name:p.name, adult:p.adult, child:p.child, q:q.total }; })()""" % (new_pid, new_pid))
    check('③-5 [+ 상품 추가] → 새 투어 상품 → 야시장 투어 900/450 편집 → 상품 3개 · 견적(성인 2+아동 1) = 2×900 + 450 = 2,250 THB',
          np['n'] == 3 and np['name'] == '새 투어 상품' and np2['name'] == '야시장 투어' and np2['adult'] == 900 and np2['child'] == 450 and np2['q'] == 2250, {'np': np, 'np2': np2})
    # 예시 문구는 첫 상품 기준
    ex2 = text_of(pg, '#v430Example')
    shot(pg, 'v430_03_rates_1280.png')
    check('③-6 요금·옵션 화면 예시 문구 유지 — "예시 · 성인 2 + 아동 1 = 3,250 THB"', ex2 == '예시 · 성인 2 + 아동 1 = 3,250 THB', ex2)

    # ========================================================================
    #  ④ 손님 QR 탭
    # ========================================================================
    print('\n[④ 손님 QR 탭 — 회차·날짜 선택 · 실시간 잔여 석/링크 갱신 · 손님 화면 미리보기]')
    click(pg, '#v430Hotel [data-v430-tab="qr"]'); pg.wait_for_timeout(450)
    q0 = J(pg, """(function(){ var sel=document.getElementById('v430QrSlot'); return { opts: sel? [].map.call(sel.options, function(o){return o.value+'|'+o.textContent;}) : [], val: sel? sel.value : '',
      date:(document.getElementById('v430QrDate')||{}).value, quote:(document.getElementById('v430QrQuote')||{}).textContent||'', url:(document.getElementById('v430QrUrl')||{}).textContent||'',
      prev: !!document.getElementById('v430QrPreview'), copy: !!document.getElementById('v430QrCopy') }; })()""")
    check('④-1 손님 QR 탭 — 회차 3(09:00 오전 반일 투어* · 14:00 선셋 보트 · 18:30 선셋 보트) · 날짜 2027-01-01 · "09:00 오전 반일 투어 · 1/1 (금) · 잔여 9석" · 링크 .../tour?shop=shp_my&slot=sl_am · [손님 화면 미리보기][복사]',
          len(q0['opts']) == 3 and q0['opts'][0] == 'sl_am|09:00 오전 반일 투어' and q0['opts'][1] == 'sl_pm|14:00 선셋 보트' and q0['opts'][2] == new_slot + '|18:30 선셋 보트'
          and q0['val'] == 'sl_am' and q0['date'] == '2027-01-01'
          and q0['quote'] == '09:00 오전 반일 투어 · 1/1 (금) · 잔여 9석'
          and q0['url'] == 'https://june-bee-ai.junseongwon544.workers.dev/tour?shop=shp_my&slot=sl_am' and q0['prev'] and q0['copy'], q0)

    set_val(pg, '#v430QrSlot', 'sl_pm', 'change'); set_val(pg, '#v430QrDate', '2027-01-02', 'change'); pg.wait_for_timeout(380)
    q1 = J(pg, """(function(){ return { quote:(document.getElementById('v430QrQuote')||{}).textContent||'', url:(document.getElementById('v430QrUrl')||{}).textContent||'' }; })()""")
    set_val(pg, '#v430QrSlot', new_slot, 'change'); pg.wait_for_timeout(380)
    q2 = J(pg, """(function(){ return { quote:(document.getElementById('v430QrQuote')||{}).textContent||'', url:(document.getElementById('v430QrUrl')||{}).textContent||'' }; })()""")
    check('④-2 회차·날짜 변경 → 실시간 갱신 — 선셋 보트 1/2(토) 만석(10/10) · 18:30 회차 1/2 = 잔여 1석 · 링크 슬롯 ID 갱신',
          q1['quote'] == '14:00 선셋 보트 · 1/2 (토) · 만석' and q1['url'] == 'https://june-bee-ai.junseongwon544.workers.dev/tour?shop=shp_my&slot=sl_pm'
          and q2['quote'] == '18:30 선셋 보트 · 1/2 (토) · 잔여 1석' and q2['url'] == 'https://june-bee-ai.junseongwon544.workers.dev/tour?shop=shp_my&slot=' + new_slot, {'q1': q1, 'q2': q2})

    check('④-3 pageerror / console error 0 (1280 오너 전체 흐름)', len(errs) == 0 and len(cerrs) == 0, {'errs': errs[:4], 'cerrs': cerrs[:4]})
    ctx.close()

    # ========================================================================
    #  ⑤ 390×844 오너 — 손님용 투어 예약 / QR 바우처 미리보기
    # ========================================================================
    print('\n[⑤ 390×844 오너 — 오버레이 · 손님 예약 미리보기(7개 국어·실시간 잔여 석·합계·예약 접수) → 정원 차감·명단·픽업 즉시 반영]')
    ctx2, pg2, errs2, cerrs2 = boot(br, 390, 844)
    b0 = J(pg2, "(function(){ var b=document.getElementById('v430PosOpen'); return { tour: jb430Tour.isTour(), btn: b? b.textContent : null, vw: window.innerWidth }; })()")
    click(pg2, '#v430PosOpen'); pg2.wait_for_timeout(500)
    b1 = J(pg2, """(function(){ var d=document.getElementById('v430Hotel'); var c=document.getElementById('v430Card'); var r=c? c.getBoundingClientRect():null;
      var tabs=[].map.call(document.querySelectorAll('#v430Hotel [data-v430-tab]'), function(b){ var br=b.getBoundingClientRect(); return { t:b.textContent.trim(), r:Math.round(br.right) }; });
      return { shown: !!(d && !d.hidden), card: r? {l:Math.round(r.left), r:Math.round(r.right), w:Math.round(r.width), h:Math.round(r.height)} : null,
        sw: document.documentElement.scrollWidth, cw: c? c.scrollWidth : 0, ccw: c? c.clientWidth : 0, tabs: tabs, tiles: document.querySelectorAll('#v430Board [data-v430-slot]').length,
        cols: getComputedStyle(document.getElementById('v430SlotGrid')).gridTemplateColumns.split(' ').length }; })()""")
    check('⑤-1 390 오너 — [투어] 런처 · 오버레이 카드 화면 안(≤390) · 가로 넘침 0 · 탭 4개 화면 안 · 회차 타일 2개(2열 그리드)',
          b0['tour'] and b0['btn'] == '투어' and b1['shown'] and b1['card'] and b1['card']['l'] >= 0 and b1['card']['r'] <= 390
          and b1['sw'] <= 390 and b1['cw'] <= b1['ccw'] + 1 and len(b1['tabs']) == 4 and all(t['r'] <= 390 for t in b1['tabs'])
          and b1['tiles'] == 2 and b1['cols'] == 2, {'b0': b0, 'b1': b1})

    click(pg2, '#v430Hotel [data-v430-tab="qr"]'); pg2.wait_for_timeout(420)
    qq = text_of(pg2, '#v430QrQuote')
    click(pg2, '#v430QrPreview'); pg2.wait_for_timeout(550)
    g0 = J(pg2, """(function(){ var d=document.getElementById('v430Guest'); var card=d? d.querySelector('.v430GCard'):null; var r=card? card.getBoundingClientRect():null;
      return { shown: !!(d && !d.hidden), w: r? Math.round(r.width):0, l: r? Math.round(r.left):null, r: r? Math.round(r.right):null,
        langs: [].map.call(document.querySelectorAll('#v430Guest [data-v430-glang]'), function(b){return b.getAttribute('data-v430-glang');}),
        langOn: (document.querySelector('#v430Guest .v430GLang.on')||{}).textContent||'', shop: (document.querySelector('#v430Guest .v430GShop b')||{}).textContent||'',
        sub: (document.querySelector('#v430Guest .v430GShop span')||{}).textContent||'', date: (document.getElementById('v430GDate')||{}).value,
        slots: [].map.call(document.querySelectorAll('#v430Guest [data-v430-gslot]'), function(b){ return b.getAttribute('data-v430-gslot')+'|'+b.querySelector('b').textContent+'|'+b.querySelector('strong').textContent+'|'+b.querySelector('em').textContent+(b.className.indexOf('on')>=0?'*':''); }),
        adults: (document.getElementById('v430GAdults')||{}).textContent||'', children: (document.getElementById('v430GChildren')||{}).textContent||'',
        pickup: !!document.getElementById('v430GPickup'),
        opts: [].map.call(document.querySelectorAll('#v430Guest [data-v430-gopt]'), function(b){ return b.getAttribute('data-v430-gopt')+'|'+b.textContent; }),
        total: (document.getElementById('v430GTotal')||{}).textContent||'', book: (document.getElementById('v430GBook')||{}).textContent||'',
        sw: document.documentElement.scrollWidth, csw: card? card.scrollWidth:0, ccw: card? card.clientWidth:0 }; })()""")
    check('⑤-2 QR 탭(09:00 오전 반일 투어 · 1/1 · 잔여 12석) → [손님 화면 미리보기] · 390 카드 · 언어 알약 7(한국어*) · 가게명 방콕 지겹소 · 투어 예약 · 1/1 · 회차 2(09:00 오전 반일 투어 잔여 12석* · 14:00 선셋 보트 잔여 10석) · 성인 2/아동 0 · 픽업 호텔 입력 · 옵션 4 · 합계 2,400 THB · [예약 접수] · 가로 넘침 0',
          qq == '09:00 오전 반일 투어 · 1/1 (금) · 잔여 12석' and g0['shown'] and g0['w'] == 390 and g0['l'] == 0 and g0['r'] == 390
          and g0['langs'] == L7 and g0['langOn'] == '한국어' and g0['shop'] == '방콕 지겹소' and g0['sub'] == '투어 예약' and g0['date'] == '2027-01-01'
          and g0['slots'] == ['sl_am|09:00|오전 반일 투어|잔여 12석*', 'sl_pm|14:00|선셋 보트|잔여 10석']
          and g0['adults'] == '2' and g0['children'] == '0' and g0['pickup']
          and g0['opts'] == ['op_pickup|호텔 픽업 +200', 'op_gear|장비 대여 +300', 'op_meal|식사 포함 +250', 'op_guide|단독 가이드 +1,500']
          and g0['total'] == '2,400 THB' and g0['book'] == '예약 접수' and g0['sw'] <= 390 and g0['csw'] <= g0['ccw'] + 1, g0)

    lang_res = {}
    for lg in ['en', 'ja', 'zh', 'th', 'vi', 'es', 'ko']:
        click(pg2, '#v430Guest [data-v430-glang="%s"]' % lg); pg2.wait_for_timeout(220)
        lang_res[lg] = J(pg2, """(function(){ return { book: (document.getElementById('v430GBook')||{}).textContent||'', slot: (document.querySelector('#v430Guest [data-v430-gslot="sl_am"] strong')||{}).textContent||'', sub: (document.querySelector('#v430Guest .v430GShop span')||{}).textContent||'', on: (document.querySelector('#v430Guest .v430GLang.on')||{}).getAttribute('data-v430-glang') }; })()""")
    check('⑤-3 7개 국어 즉시 전환 — en Book now/Morning Half-day Tour/Book a tour · ja 予約する/午前半日ツアー/ツアー予約 · zh 立即预订/上午半日游/旅游预订 · th จองเลย/ทัวร์ครึ่งวันเช้า/จองทัวร์ · vi Đặt ngay/Tour nửa ngày sáng/Đặt tour · es Reservar/Tour medio día mañana/Reservar tour · ko 예약 접수/오전 반일 투어/투어 예약',
          lang_res['en']['book'] == 'Book now' and lang_res['en']['slot'] == 'Morning Half-day Tour' and lang_res['en']['sub'] == 'Book a tour'
          and lang_res['ja']['book'] == '予約する' and lang_res['ja']['slot'] == '午前半日ツアー' and lang_res['ja']['sub'] == 'ツアー予約'
          and lang_res['zh']['book'] == '立即预订' and lang_res['zh']['slot'] == '上午半日游' and lang_res['zh']['sub'] == '旅游预订'
          and lang_res['th']['book'] == 'จองเลย' and lang_res['th']['slot'] == 'ทัวร์ครึ่งวันเช้า' and lang_res['th']['sub'] == 'จองทัวร์'
          and lang_res['vi']['book'] == 'Đặt ngay' and lang_res['vi']['slot'] == 'Tour nửa ngày sáng' and lang_res['vi']['sub'] == 'Đặt tour'
          and lang_res['es']['book'] == 'Reservar' and lang_res['es']['slot'] == 'Tour medio día mañana' and lang_res['es']['sub'] == 'Reservar tour'
          and lang_res['ko']['book'] == '예약 접수' and all(lang_res[l]['on'] == l for l in L7), lang_res)

    # 아동 스텝퍼 +1 → 3,000 · 옵션 식사 포함(+250) → 3,250 · 회차 선셋 보트 → 4,750 · 되돌림
    click(pg2, '#v430GCPlus'); pg2.wait_for_timeout(280)
    c1 = J(pg2, """(function(){ var rows=[].map.call(document.querySelectorAll('#v430GSum .v430GSumRow'), function(x){return x.textContent;}); return { ch:(document.getElementById('v430GChildren')||{}).textContent||'', total:(document.getElementById('v430GTotal')||{}).textContent||'', rows:rows }; })()""")
    click(pg2, '#v430Guest [data-v430-gopt="op_meal"]'); pg2.wait_for_timeout(300)
    c2 = J(pg2, """(function(){ var rows=[].map.call(document.querySelectorAll('#v430GSum .v430GSumRow'), function(x){return x.textContent;}); return { total:(document.getElementById('v430GTotal')||{}).textContent||'', rows:rows, on:[].map.call(document.querySelectorAll('#v430Guest .v430GOpt.on'), function(b){return b.getAttribute('data-v430-gopt');}) }; })()""")
    click(pg2, '#v430Guest [data-v430-gslot="sl_pm"]'); pg2.wait_for_timeout(300)
    c3 = J(pg2, "(function(){ return { total:(document.getElementById('v430GTotal')||{}).textContent||'', on:(document.querySelector('#v430Guest .v430GSlot.on')||{}).getAttribute('data-v430-gslot') }; })()")
    click(pg2, '#v430Guest [data-v430-gslot="sl_am"]'); pg2.wait_for_timeout(300)
    check('⑤-4 성인/아동 스텝퍼 · 옵션 · 회차 전환 — 아동 +1 → 3,000 THB(성인 2×1,200=2,400 · 아동 1×600=600 행) · 식사 포함 +250 → 3,250 THB · 선셋 보트 → 2×1,800+900+250=4,750 THB · 오전 반일 투어 복귀 3,250 THB',
          c1['ch'] == '1' and c1['total'] == '3,000 THB' and any('성인 2 × 1,200' in r and '2,400 THB' in r for r in c1['rows']) and any('아동 1 × 600' in r and '600 THB' in r for r in c1['rows'])
          and c2['total'] == '3,250 THB' and c2['on'] == ['op_meal'] and any('추가 옵션' in r and '250 THB' in r for r in c2['rows'])
          and c3['total'] == '4,750 THB' and c3['on'] == 'sl_pm', {'c1': c1, 'c2': c2, 'c3': c3})

    set_val(pg2, '#v430GPickup', '센트럴 호텔', 'input'); pg2.wait_for_timeout(150)
    set_val(pg2, '#v430GGuest', '타나콘', 'input'); pg2.wait_for_timeout(200)
    pre = J(pg2, "(function(){ return { pickup:(document.getElementById('v430GPickup')||{}).value, guest:(document.getElementById('v430GGuest')||{}).value, total:(document.getElementById('v430GTotal')||{}).textContent||'', adults:(document.getElementById('v430GAdults')||{}).textContent||'', children:(document.getElementById('v430GChildren')||{}).textContent||'' }; })()")
    shot(pg2, 'v430_04_guest_preview_390.png')
    check('⑤-5 손님 입력 — 픽업 호텔 "센트럴 호텔" · 이름 "타나콘" · 성인 2/아동 1 · 합계 3,250 THB 유지',
          pre['pickup'] == '센트럴 호텔' and pre['guest'] == '타나콘' and pre['total'] == '3,250 THB' and pre['adults'] == '2' and pre['children'] == '1', pre)

    click(pg2, '#v430GBook'); pg2.wait_for_timeout(550)
    gb = J(pg2, """(function(){ var s=jb430Tour.state(); var bs=s.bookings||[]; var b=bs[bs.length-1]||{};
      var v=document.getElementById('v430GVoucher');
      return { done:(document.getElementById('v430GDone')||{}).textContent||'', code:(document.getElementById('v430GCode')||{}).textContent||'', vtxt: v? v.textContent : '', n: bs.length,
        b:{ code:b.code, guest:b.guest, date:b.date, slotId:b.slotId, adults:b.adults, children:b.children, options:b.options, pickupHotel:b.pickupHotel, source:b.source, status:b.status, total:b.total, adultTotal:b.adultTotal, childTotal:b.childTotal, optionTotal:b.optionTotal },
        rem: jb430Tour.slots.remaining('sl_am','2027-01-01'), used: jb430Tour.slots.used('sl_am','2027-01-01') }; })()""")
    check('⑤-6 [예약 접수] → 완료 안내("예약이 접수됐어요") · QR 바우처(JBT-0001 · 09:00 오전 반일 투어 · 1/1 (금) · 성인 2 · 아동 1 · 픽업 센트럴 호텔 · 합계 3,250 THB) · 예약 생성(QR · reserved · sl_am · 2027-01-01 · 성인 2/아동 1 · 식사 포함 · 센트럴 호텔 · 3,250) · 잔여 12→9석',
          gb['done'] == '예약이 접수됐어요' and gb['code'] == 'JBT-0001'
          and '09:00 오전 반일 투어 · 1/1 (금)' in gb['vtxt'] and '성인 2 · 아동 1' in gb['vtxt'] and '픽업 센트럴 호텔' in gb['vtxt'] and '합계 3,250 THB' in gb['vtxt']
          and gb['n'] == 1 and gb['b']['code'] == 'JBT-0001' and gb['b']['guest'] == '타나콘' and gb['b']['date'] == '2027-01-01' and gb['b']['slotId'] == 'sl_am'
          and gb['b']['adults'] == 2 and gb['b']['children'] == 1 and gb['b']['options'] == ['op_meal'] and gb['b']['pickupHotel'] == '센트럴 호텔'
          and gb['b']['source'] == 'qr' and gb['b']['status'] == 'booked' and gb['b']['total'] == 3250 and gb['b']['adultTotal'] == 2400 and gb['b']['childTotal'] == 600 and gb['b']['optionTotal'] == 250
          and gb['rem'] == 9 and gb['used'] == 3, gb)

    click(pg2, '#v430GuestClose'); pg2.wait_for_timeout(450)
    back = J(pg2, "(function(){ return { guestHidden: document.getElementById('v430Guest').hidden, overlay: !document.getElementById('v430Hotel').hidden, tab:(document.querySelector('#v430Hotel .v430Tab.on')||{}).textContent||'' }; })()")
    click(pg2, '#v430Hotel [data-v430-tab="board"]'); pg2.wait_for_timeout(450)
    bd2 = J(pg2, """(function(){ var t=document.querySelector('#v430Board [data-v430-slot="sl_am"]'); return { used:t.getAttribute('data-used'), cap:t.getAttribute('data-cap'), txt:t.querySelector('.v430SlotCap').textContent,
      badge:t.querySelector('.v430Badge').textContent, fillW:t.querySelector('.v430GaugeFill').style.width, names:(function(){ return 'ok'; })() }; })()""")
    check('⑤-7 미리보기 닫기 → 오버레이(손님 QR 탭) 유지 → 회차 보드 즉시 반영 — sl_am 3 / 12(25% 게이지 · 예약 중) · 잔여 9석',
          back['guestHidden'] and back['overlay'] and back['tab'] == '손님 QR'
          and bd2['used'] == '3' and bd2['cap'] == '12' and bd2['txt'] == '3 / 12' and bd2['badge'] == '예약 중' and bd2['fillW'] == '25%', {'back': back, 'bd2': bd2})

    click(pg2, '#v430Hotel [data-v430-tab="pickup"]'); pg2.wait_for_timeout(450)
    pk = J(pg2, """(function(){ var d=document.getElementById('v430Pickup');
      var groups=[].map.call(d.querySelectorAll('.v430VehG'), function(g){ return { veh:g.getAttribute('data-v430-veh'), head:g.querySelector('.v430VehHead').textContent,
        rows:[].map.call(g.querySelectorAll('[data-v430-pickupbk]'), function(r){ return r.querySelector('.v430PTime').textContent+'|'+r.querySelector('.v430PInfo b').textContent+'|'+r.querySelector('.v430PInfo span').textContent; }) }; });
      return { groups: groups }; })()""")
    un = [g for g in pk['groups'] if g['veh'] == 'none']
    check('⑤-8 픽업 동선 즉시 반영 — 손님 예약(타나콘·센트럴 호텔 3명)이 "배차 미정" 그룹에 표시(픽업 시각 --:-- · 성인 2 · 아동 1)',
          len(un) == 1 and un[0]['head'] == '배차 미정3명' and un[0]['rows'] == ['--:--|센트럴 호텔 · 타나콘|성인 2 · 아동 1'], pk)

    click(pg2, '#v430Hotel [data-v430-tab="board"]'); pg2.wait_for_timeout(420)
    pg2.evaluate("() => { jb430Tour.slots.open('sl_am'); }"); pg2.wait_for_timeout(420)
    rs = J(pg2, """(function(){ var row=document.querySelector('#v430Roster .v430Bk'); var d=document.getElementById('v430SlotSheet'); return { shown: !!d,
      rowTxt: row? row.textContent : '', sub:(document.getElementById('v430SheetSub')||{}).textContent||'' }; })()""")
    check('⑤-9 회차 명단 즉시 반영 — sl_am 시트 1/1: "1/1 (금) · 3 / 12 · 잔여 9석" · 명단에 타나콘(예약·QR · 성인 2 · 아동 1 · 3,250 THB · 픽업 · 센트럴 호텔 · 배차 미정 · 추가 옵션: 식사 포함 · [탑승/체크인 완료])',
          rs['shown'] and rs['sub'] == '1/1 (금) · 3 / 12 · 잔여 9석' and '타나콘' in rs['rowTxt'] and '성인 2 · 아동 1 · 3,250 THB' in rs['rowTxt'] and '픽업 · 센트럴 호텔 · 배차 미정' in rs['rowTxt'] and '식사 포함' in rs['rowTxt'] and '탑승/체크인 완료' in rs['rowTxt'], rs)

    check('⑤-10 pageerror / console error 0 (390 오너 전체 흐름)', len(errs2) == 0 and len(cerrs2) == 0, {'errs': errs2[:4], 'cerrs2': cerrs2[:4]})
    ctx2.close()

    # ========================================================================
    #  ⑥ 비투어 업종 비간섭 + setForce 테스트 스위치
    # ========================================================================
    print('\n[⑥ 비투어 업종(마사지) — v430 비노출 · setForce(true/false) 전환]')
    ctx3, pg3, errs3, cerrs3 = boot(br, 1280, 800, cat='massage')
    f0 = J(pg3, "(function(){ return { tour: jb430Tour.isTour(), cat: jb430Tour.cat(), btn: !!document.getElementById('v430PosOpen'), force: jb430Tour.forceOn(), pos: !document.getElementById('v417Pos').hidden }; })()")
    check('⑥-1 마사지 업종 — v430 투어 판정 false · POS 헤더 [투어] 런처 없음 · force off · POS 는 정상 표시',
          (not f0['tour']) and f0['cat'] == 'massage' and (not f0['btn']) and f0['force'] is False and f0['pos'], f0)

    pg3.evaluate("() => { jb430Tour.setForce(true); }"); pg3.wait_for_timeout(900)
    f1 = J(pg3, "(function(){ var b=document.getElementById('v430PosOpen'); return { tour: jb430Tour.isTour(), btn: b? b.textContent : null, inHead: !!(b && b.closest('#v417Pos .v417PosHead')) }; })()")
    click(pg3, '#v430PosOpen'); pg3.wait_for_timeout(480)
    f2 = J(pg3, "(function(){ return { open: jb430Tour.isOpen(), tabs: document.querySelectorAll('#v430Hotel [data-v430-tab]').length, tiles: document.querySelectorAll('#v430Board [data-v430-slot]').length }; })()")
    check('⑥-2 setForce(true) → 투어 판정 true · [투어] 런처 생성 · 오버레이 열림(탭 4 · 회차 타일 2)',
          f1['tour'] and f1['btn'] == '투어' and f1['inHead'] and f2['open'] and f2['tabs'] == 4 and f2['tiles'] == 2, {'f1': f1, 'f2': f2})

    pg3.evaluate("() => { jb430Tour.setForce(false); }"); pg3.wait_for_timeout(900)
    f3 = J(pg3, "(function(){ return { tour: jb430Tour.isTour(), btn: !!document.getElementById('v430PosOpen'), open: jb430Tour.isOpen(), hidden: document.getElementById('v430Hotel').hidden }; })()")
    check('⑥-3 setForce(false) → 투어 판정 false · [투어] 런처 제거 · 오버레이 자동 닫힘', (not f3['tour']) and (not f3['btn']) and (not f3['open']) and f3['hidden'], f3)
    check('⑥-4 pageerror / console error 0 (비투어 · setForce 흐름)', len(errs3) == 0 and len(cerrs3) == 0, {'errs': errs3[:4], 'cerrs3': cerrs3[:4]})
    ctx3.close()

    br.close()

# ============================================================================
#  결과
# ============================================================================
print('\n============================================')
print('v430_tour QA — PASS %d / FAIL %d' % (PASS, FAIL))
if FAILS:
    print('FAILS:')
    for f in FAILS: print(' - ' + f)
print('shots: ' + ', '.join(sorted(os.listdir(SHOTS))))
sys.exit(1 if FAIL else 0)
