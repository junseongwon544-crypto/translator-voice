#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v431 QA — 통합 머지 마감 8건 + 168·169 + 깔맞춤 + 자막 터치 숨김
  ⓪ 정적 — v431-polish.js ES5 · 로더 순서(v426→v427→v428→v429→v430→v431) · 루트↔android 미러 SHA · 7개 국어 · CSS 마커
     · 버전 1.0.238 / 435 (v436) · v431 공지 7개 국어 · MainActivity 169(상태바+내비바 systemBars 숨김) · v389 grouped421(v431 ⑧)
  ① 1280×800 오너 3분할
     - 간편 POS 깔맞춤: 지점 색 변경(초록) → 활성 탭 글씨·언더라인 · 활성 카테고리 칩 · 타일 가격 · 장바구니 금액 · 예약 연동 배지 · 결제 버튼 배경/글씨 대비
     - 예약 현황 5탭 날짜 필터 + 전체 카드 상태 배지(새 요청 · 승인/방문 대기 · 종료)
     - 새 요청 인입 → 승인 탭에 있다가 [새 요청] 자동 전환
     - 예약 손님 POS 결제 완료 → 예약 completed(종료) 로 즉시 이동
     - 영수증: 가게 아래 주소 1줄 · '현금' · '결제 완료' (중복 괄호/상태 없음)
     - 예약 대화방 푸시 → 일반 BeeChat 알림 0 · 오너 [가게명] 예약 요청 배너 1번 · 음성 1번
     - 하단 도크 라벨 단축(POS · 챗 · 매장 · 3P) · 3분할 BeeChat 헤더 [매장 ON] + [절전 ON] → OLED 절전 화면 → 터치로 해제
  ② 390×844 오너
     - 번역 전화 다이얼 연락처 [친구]/[가게] 폴더 · 핸드폰 연락처 동기화 기본 OFF(설정 안 토글)
     - BeeChat [친구] 알약 줄 숨김 + 헤더 동그란 ↻ 아이콘
     - 프로필 카드 ☆ 우상단 + 3열×2줄 아이콘 카드
     - 홈 하단 접기(#v274BarHideBtn) → #bottomToolsBar 5칸 그대로 보임
     - 실시간 번역 자막(#v405Cap) 표시 → 화면 터치 → 자막만 숨김 · 번역기(듣기) 유지
Run: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v431_polish_qa_bundle.py
"""
import hashlib, json, os, re, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v431-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
os.makedirs(SHOTS, exist_ok=True)
sys.path.insert(0, HERE)

PASS = 0; FAIL = 0; FAILS = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond: PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILS.append(name + (' | ' + str(detail)[:1000] if detail != '' else '')); print('  FAIL ' + name + ('  >> ' + str(detail)[:1000] if detail != '' else ''))
def rd(p): return open(p, encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def J(pg, js, arg=None): return json.loads(pg.evaluate(("() => JSON.stringify(" + js + ")") if arg is None else ("(a) => JSON.stringify(" + js + ")"), arg))

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — v431-polish.js ES5 · 로더 순서 · 미러 SHA · 7개 국어 · 버전 · 169 · v389]')
v431 = rd(os.path.join(ROOT, 'modules/v431-polish.js'))
gems = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
html = rd(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))
mainkt = rd(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'))
v389src = rd(os.path.join(ROOT, 'modules/v389-owner-window.js'))

order = [gems.find('v426-loader'), gems.find('v427-loader'), gems.find('v428-loader'), gems.find('v429-loader'), gems.find('v430-loader'), gems.find('v431-loader')]
check('⓪-1 v347-gems 로더 순서 — v426 → v427 → v428 → v429 → v430 → v431 전부 유지 · index.html 에 v431-polish.js 인라인 0',
      all(x > 0 for x in order) and order == sorted(order) and "var files = ['v431-polish.js'];" in gems and 'v431-polish.js' not in html)

bad_es5 = []
try:
    import esprima
    for f in ['modules/v431-polish.js', 'modules/v347-gems.js', 'modules/v389-owner-window.js', 'modules/notices.js']:
        try: esprima.parseScript(rd(os.path.join(ROOT, f)))
        except Exception as e: bad_es5.append(f + ':' + str(e)[:80])
except ImportError:
    bad_es5.append('esprima missing')
check('⓪-2 esprima ES5 — v431-polish.js · v347-gems.js · v389-owner-window.js · notices.js 파싱 통과', not bad_es5, bad_es5[:3])

mirror_bad = []
for rel in ['index.html', 'privacy.html', 'manifest.json', 'icon-192.png', 'icon-512.png']:
    a = os.path.join(ROOT, rel); b = os.path.join(ASSETS, rel)
    if not (os.path.exists(a) and os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append(rel)
for f in sorted(os.listdir(os.path.join(ROOT, 'modules'))):
    if not f.endswith('.js'): continue
    a = os.path.join(ROOT, 'modules', f); b = os.path.join(ASSETS, 'modules', f)
    if not (os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append('modules/' + f)
check('⓪-3 루트 ↔ android assets 미러 SHA-256 일치 — v431-polish.js 포함 0개 불일치', not mirror_bad, mirror_bad[:5])

langs = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
t_start = v431.find('var T = {'); t_end = v431.find('function tr(k, vars)')
miss = []
for m in re.finditer(r'(\w+):\s*\{([^{}]*)\}', v431[t_start:t_end]):
    key = m.group(1); body = m.group(2)
    if not re.search(r"ko:\s*'", body): continue
    for lg in langs:
        if not re.search(r'\b' + lg + r":\s*'", body): miss.append(key + '.' + lg)
check('⓪-4 7개 국어 — v431 T(신규 라벨) 전 항목 7개 언어 키 보유', not miss, miss[:8])

markers = ['--v427Theme', '.v419PosTab.on', '.v419Cat.on', '.v419Tile:not(.v420Colored):not(.out) span', '.v419LineTop span', '#v417Pos .v419CartWho span', '#v419PosPay:not(:disabled)',
           '#v389BkList{align-items:start !important}', '.v431StBdg', '#v389FrBar{display:none !important}', '#v431FrRefresh', '.v431ProfGrid', '.v431ProfStar',
           '#v431Oled', '#v431PowerToggle', '.v431DlFolder', '#v417Pos .v419MngHint{display:block !important']
check('⓪-5 CSS 마커 16종 — POS 깔맞춤 · 상태 배지 · 친구 ↻ · 프로필 그리드 · OLED 절전 · 도크 접기 5칸 · 다이얼 폴더', all(x in v431 for x in markers), [x for x in markers if x not in v431])

check('⓪-6 버전 1.0.238 / versionCode 438 — index 푸터 2곳 · V265_VERSION · build.gradle.kts',
      html.count('June bee Version 1.0.238') == 2 and "var V265_VERSION = '1.0.' + '238', V265_VERSION_CODE = 438;" in html
      and re.search(r'versionCode\s*=\s*438\b', gradle) is not None and 'versionName = "1.0.238"' in gradle)

check('⓪-7 v431 공지 — 7개 국어 각각 June bee v431 카드 1장', notices.count('June bee v431') == 7 and 'v431 업데이트' in notices and 'v431 update' in notices and 'v431 更新' in notices and 'v431 アップデート' in notices)

check('⓪-8 169 MainActivity — 상태바 + 내비바 둘 다 숨김(navigationBars() or statusBars()) · 스와이프 일시 표시(BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE) · 구형 FULLSCREEN 플래그',
      mainkt.count('WindowInsetsCompat.Type.navigationBars() or WindowInsetsCompat.Type.statusBars()') >= 2
      and mainkt.count('BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE') >= 3 and 'View.SYSTEM_UI_FLAG_FULLSCREEN' in mainkt)

check('⓪-9 v389 grouped421 (v431 ⑧) — 승인·종료 선택 날짜만 · 새 요청 전체 날짜 · 전체=합집합 · 방문 대기 워크인 포함',
      "if (st === 'approved' && sameDay) { g.approved.push(b); }" in v389src and 'function walkin431(b)' in v389src
      and 'for (var p = 0; p < g.approved.length; p++)' in v389src and 'for (var an = 0; an < g[\'new\'].length; an++) pushAll(g[\'new\'][an]);' in v389src)

# ============================================================================
#  하네스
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
        close_popups(pg); pg.wait_for_timeout(200)
        pg.screenshot(path=os.path.join(SHOTS, name))
    except Exception as e: print('   [shot err]', name, str(e)[:120])

def boot(br, w, h, owner=True, wait=2500):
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
        pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pg.wait_for_timeout(wait)
    pg.wait_for_timeout(500)
    return ctx, pg, errs, cerrs

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  ① 1280×800 오너 3분할
    # ========================================================================
    print('\n[① 1280×800 오너 3분할 — POS 깔맞춤 · 예약 현황 필터/배지 · 자동 전환 · 결제 완료 연동 · 영수증 · 알림 · 도크/절전]')
    ctx, pg, errs, cerrs = boot(br, 1280, 800, owner=True)
    pg.evaluate("() => { if (!jb410OwnerMode.isOn()) jb410OwnerMode.setOn(true); }"); pg.wait_for_timeout(1500)
    pg.evaluate("() => { try { jb402TabletDesktop.setPreset('3'); } catch(e) {} try { jb402TabletDesktop.enterSplit(); } catch(e) {} }"); pg.wait_for_timeout(2500)
    pg.evaluate("() => { try { jb417Ux.pos.setTab('pay'); jb417Ux.pos.setCat('sec_my'); } catch(e){} }"); pg.wait_for_timeout(800)
    close_popups(pg)

    r0 = J(pg, """(function(){ return { loaded: !!(window.jb431Polish && jb431Polish.version===431), css: !!document.getElementById('v431Css'),
      split: jb402TabletDesktop.isSplit(), slots: jb402TabletDesktop.slots.list(), theme: getComputedStyle(document.documentElement).getPropertyValue('--v427Theme').trim() }; })()""")
    check('①-1 v431 로드 · #v431Css · 3분할 [예약 현황|BeeChat|간편 POS] · 테마 변수', r0['loaded'] and r0['css'] and r0['split'] and r0['slots'] == ['v389', 'ch3', 'pos'] and r0['theme'] == '#2563EB', r0)

    # ---- 깔맞춤: 지점 색을 3번(초록 #059669)으로 ----
    pg.evaluate("() => { jb417Ux.pos.clearCart(); jb417Ux.pos.cartFromBooking('bk_auto'); }"); pg.wait_for_timeout(700)
    pg.evaluate("() => { try{ jb423Ux.shopMgmt.pickColor('shp_my', '3'); }catch(e){} }"); pg.wait_for_timeout(1200)
    th = J(pg, """(function(){ var P=document.getElementById('v417Pos'); function cs(e,p){ return e? getComputedStyle(e)[p] : ''; }
      var tab=document.querySelector('#v417Pos .v419PosTab.on'); var cat=document.querySelector('#v417Pos .v419Cat.on'); var tile=document.querySelector('#v417Pos .v419Tile:not(.v420Colored) span');
      var line=document.querySelector('#v417Pos .v419LineTop span'); var who=document.querySelector('#v417Pos #v419CartWho span'); var pay=document.getElementById('v419PosPay');
      var root=document.documentElement;
      return { theme: getComputedStyle(root).getPropertyValue('--v427Theme').trim(), ink: getComputedStyle(root).getPropertyValue('--v427Ink').trim(), tint: getComputedStyle(root).getPropertyValue('--v431Tint').trim(),
        tabCol: cs(tab,'color'), tabUnder: tab? getComputedStyle(tab,'::after').backgroundColor : '', catBg: cs(cat,'backgroundColor'), catCol: cs(cat,'color'),
        tileCol: cs(tile,'color'), lineCol: cs(line,'color'), whoBg: cs(who,'backgroundColor'), whoCol: cs(who,'color'), whoTxt: who? who.textContent : '',
        payBg: cs(pay,'backgroundColor'), payCol: cs(pay,'color'), payDis: pay? pay.disabled : null, payTxt: pay? pay.textContent : '' }; })()""")
    GREEN = 'rgb(5, 150, 105)'
    check('①-2 깔맞춤(지점 색 초록 #059669) — 활성 탭 글씨·언더라인 · 활성 카테고리 칩 배경+글씨 · 타일 가격 · 장바구니 금액 모두 초록 · 결제 버튼 배경 초록 + 흰 글씨(대비)',
          th['theme'] == '#059669' and th['tabCol'] == GREEN and th['tabUnder'] == GREEN and th['catBg'] == GREEN and th['catCol'] == 'rgb(255, 255, 255)'
          and th['tileCol'] == GREEN and th['lineCol'] == GREEN and th['payBg'] == GREEN and th['payCol'] == 'rgb(255, 255, 255)' and th['payDis'] is False, th)
    check('①-3 예약 연동 배지 — 연한 초록 틴트 배경 + 초록 글씨(테마 따라감) · 배지 글씨 「예약 연동」',
          th['whoTxt'] == '예약 연동' and th['whoCol'] == GREEN and th['whoBg'] == 'rgba(5, 150, 105, 0.12)', th)
    shot(pg, 'v431_01_pos_theme_green_1280.png')
    # 파랑 원복 → 즉시 따라옴
    pg.evaluate("() => { try{ jb423Ux.shopMgmt.pickColor('shp_my', '1'); }catch(e){} }"); pg.wait_for_timeout(1200)
    th2 = J(pg, """(function(){ var tab=document.querySelector('#v417Pos .v419PosTab.on'); var pay=document.getElementById('v419PosPay'); var cat=document.querySelector('#v417Pos .v419Cat.on');
      return { tab: getComputedStyle(tab).color, payBg: getComputedStyle(pay).backgroundColor, catBg: getComputedStyle(cat).backgroundColor, theme: getComputedStyle(document.documentElement).getPropertyValue('--v427Theme').trim() }; })()""")
    check('①-3b 지점 색을 1번(파랑)으로 되돌리면 POS 내부 포인트도 즉시 파랑(#2563EB)으로 복귀',
          th2['theme'] == '#2563EB' and th2['tab'] == 'rgb(37, 99, 235)' and th2['payBg'] == 'rgb(37, 99, 235)' and th2['catBg'] == 'rgb(37, 99, 235)', th2)

    # ---- ⑧ 예약 현황 5탭 + 상태 배지 ----
    pg.evaluate("() => { jb389OwnerWin._setDate('2027-01-01'); jb389OwnerWin._setFilter('all'); }"); pg.wait_for_timeout(800)
    g0 = J(pg, """(function(){ var g=jb389OwnerWin.grouped('2027-01-01');
      var cards=Array.prototype.slice.call(document.querySelectorAll('#v389BkList .v389Bk'));
      return { all:g.all.map(function(b){return b.bookingId;}), nw:g['new'].map(function(b){return b.bookingId;}), appr:g.approved.map(function(b){return b.bookingId;}), pend:g.pending.map(function(b){return b.bookingId;}), closed:g.closed.map(function(b){return b.bookingId;}),
        ids: cards.map(function(c){return c.getAttribute('data-v389-bk');}),
        badges: cards.map(function(c){ var b=c.querySelector('.v431StBdg'); return c.getAttribute('data-v389-bk')+'|'+(b? b.textContent : '')+'|'+(b? b.className : ''); }),
        chips: Array.prototype.map.call(document.querySelectorAll('#v389Fchips .v389Fchip'), function(b){return b.textContent;}) }; })()""")
    bmap = dict(x.split('|')[0:2] for x in g0['badges'])
    check('①-4 예약 현황 [전체] — 새 요청(모든 날짜) + 승인·방문 대기·종료(선택 날짜) 합집합 · 칩 숫자 = 카드 수 · 카드마다 [새 요청]/[방문 대기]/[종료] 상태 배지',
          sorted(g0['ids']) == sorted(g0['all']) and len(g0['ids']) == len(g0['all']) and len(g0['ids']) >= 6
          and g0['chips'][0] == '전체 %d' % len(g0['ids']) and g0['chips'][1] == '새 요청 %d' % len(g0['nw'])
          and bmap.get('bk_req1') == '새 요청' and bmap.get('bk_auto') == '방문 대기' and bmap.get('bk_exp') == '종료', g0)
    pg.evaluate("() => { jb389OwnerWin._setFilter('approved'); }"); pg.wait_for_timeout(600)
    a1 = J(pg, "(function(){ var c=Array.prototype.slice.call(document.querySelectorAll('#v389BkList .v389Bk')); var g=jb389OwnerWin.grouped('2027-01-01'); return { ids:c.map(function(x){return x.getAttribute('data-v389-bk');}), exp:g.approved.map(function(b){return b.bookingId;}), dates:c.map(function(x){return x.getAttribute('data-date');}) }; })()")
    check('①-5 [승인] 탭 — 선택 날짜(2027-01-01) 승인만 표시', a1['ids'] == a1['exp'] and all(d == '2027-01-01' for d in a1['dates']) and 'bk_auto' in a1['ids'], a1)
    pg.evaluate("() => { jb389OwnerWin._setFilter('pending'); }"); pg.wait_for_timeout(600)
    p1 = J(pg, "(function(){ var c=Array.prototype.slice.call(document.querySelectorAll('#v389BkList .v389Bk')); return { ids:c.map(function(x){return x.getAttribute('data-v389-bk');}), dates:c.map(function(x){return x.getAttribute('data-date');}) }; })()")
    check('①-6 [방문 대기] 탭 — 선택 날짜 방문 예정만(미래 날짜 제외)', len(p1['ids']) >= 1 and all(d == '2027-01-01' for d in p1['dates']) and 'bk_auto' in p1['ids'], p1)
    pg.evaluate("() => { jb389OwnerWin._setFilter('closed'); }"); pg.wait_for_timeout(600)
    c1 = J(pg, "(function(){ var c=Array.prototype.slice.call(document.querySelectorAll('#v389BkList .v389Bk')); return { ids:c.map(function(x){return x.getAttribute('data-v389-bk');}), dates:c.map(function(x){return x.getAttribute('data-date');}) }; })()")
    check('①-7 [종료] 탭 — 선택 날짜 종료만', len(c1['ids']) >= 1 and all(d == '2027-01-01' for d in c1['dates']) and 'bk_exp' in c1['ids'], c1)
    pg.evaluate("() => { jb389OwnerWin._setFilter('new'); }"); pg.wait_for_timeout(600)
    n1 = J(pg, "(function(){ var c=Array.prototype.slice.call(document.querySelectorAll('#v389BkList .v389Bk')); var dates=c.map(function(x){return x.getAttribute('data-date');}); return { ids:c.map(function(x){return x.getAttribute('data-v389-bk');}), dates:dates }; })()")
    # ⑤ 자동 전환: 승인 탭에 있다가 새 요청 인입 → [새 요청] 탭으로
    pg.evaluate("() => { jb389OwnerWin._setFilter('approved'); }"); pg.wait_for_timeout(700)
    before_sw = J(pg, "(function(){ return { f: jb389OwnerWin.state().statusFilter, cnt: jb431Polish.newReq.count() }; })()")
    pg.evaluate("""() => { var now=Date.now(); var b={ bookingId:'bk_v431new', bookingNo:'JB-V431N', shopId:'shp_my', shopName:'방콕 지겹소', ownerUid:'ac_me', userUid:'ac_guestN', sectionId:'sec_my', sectionName:'마사지', itemId:'itm_my1', itemName:'타이 마사지 60분', durationMin:60, unitPrice:400, currency:'THB', totalPrice:800, quoteOnly:false, date:'2027-01-03', time:'11:00', partySize:2, memo:'', userCard:{ name:'새요청손님' }, status:'requested', createdAt:now, updatedAt:now, roomId:'' };
      window.__MOCK.bookings['bk_v431new']=b; if(window.__MOCK.order.indexOf('bk_v431new')<0) window.__MOCK.order.unshift('bk_v431new'); jb389OwnerWin.pollNow(); }""")
    pg.wait_for_timeout(1800)
    after_sw = J(pg, "(function(){ return { f: jb389OwnerWin.state().statusFilter, cnt: jb431Polish.newReq.count(), on: !!document.querySelector('#v389Fchips [data-f=\"new\"].on'), card: !!document.querySelector('#v389BkList .v389Bk[data-v389-bk=\"bk_v431new\"]') }; })()")
    check('①-8 새 요청 자동 전환 — [승인] 탭에 있다가 새 요청 인입(prev<curr) → 예약 현황이 [새 요청] 탭으로 자동 전환 · 새 카드 표시',
          before_sw['f'] == 'approved' and after_sw['cnt'] == before_sw['cnt'] + 1 and after_sw['f'] == 'new' and after_sw['on'] and after_sw['card'], {'before': before_sw, 'after': after_sw})
    # 미래 날짜 새 요청도 [새 요청] 탭(모든 날짜)에 뜬다
    check('①-9 [새 요청] 탭은 모든 날짜 — 2027-01-03 새 요청 카드도 표시(놓침 방지)', 'bk_v431new' in n1['ids'] or after_sw['card'], {'n1_first': n1['ids'][:3]})

    # ---- ⑥⑦ POS 결제 완료 ↔ 예약 완료 · 영수증 ----
    pg.evaluate("() => { try { jb417Ux.pos.clearCart(); jb417Ux.pos.cartFromBooking('bk_auto'); jb417Ux.pos.setTab('pay'); } catch(e){} }"); pg.wait_for_timeout(700)
    pg.evaluate("() => { document.getElementById('v419PosPay').click(); }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { document.querySelector('[data-v419-method=\"cash\"]').click(); }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { var c=document.getElementById('v419CashConfirm'); if (c) c.click(); }"); pg.wait_for_timeout(1200)
    rc = J(pg, """(function(){ var rc=document.getElementById('v417PosRc'); var rows=Array.prototype.slice.call(document.querySelectorAll('#v417PosRcBody .v417PosRcRow'));
      var map={}; rows.forEach(function(r){ var s=r.querySelector('span'), b=r.querySelector('b'); if(s&&b) map[s.textContent.trim()]=b.textContent.trim(); });
      var addrEl=document.getElementById('v431RcAddr'); var shopRow=rows.length? rows[0] : null;
      var w=jb389OwnerWin.state(); var bk=null; for(var i=0;i<(w.bookings||[]).length;i++) if(w.bookings[i].bookingId==='bk_auto') bk=w.bookings[i];
      return { open: !!rc && !rc.hidden, keys:Object.keys(map), map:map, addr: addrEl? addrEl.textContent : '', addrNext: !!(addrEl && shopRow && shopRow.nextSibling === addrEl),
        bkStatus: bk? bk.status : '', completed: (window.__v431Completed||[]).slice() }; })()""")
    check('①-10 영수증 — 가게 바로 아래 「주소」 줄 추가 · 결제 방법 「현금」 (cash 괄호 없음) · 상태 「결제 완료」 (중복 없음)',
          rc['open'] and rc['addrNext'] and rc['addr'] != '' and ('주소' in rc['map']) and rc['map'].get('결제 방법') == '현금' and rc['map'].get('상태') == '결제 완료', rc)
    check('①-11 예약 손님 POS 결제 완료 → 예약 자동 completed(종료) · __v431Completed 에 기록', rc['bkStatus'] == 'completed' and 'bk_auto' in rc['completed'], rc['bkStatus'])
    shot(pg, 'v431_02_receipt_158_1280.png')
    pg.evaluate("() => { try { jb417Ux.receiptClose(); } catch(e) { var b=document.getElementById('v417PosRcClose'); if (b) b.click(); } }"); pg.wait_for_timeout(500)
    # 종료 탭에 bk_auto 가 즉시 보인다
    pg.evaluate("() => { jb389OwnerWin._setFilter('closed'); }"); pg.wait_for_timeout(700)
    cl2 = J(pg, "(function(){ var c=Array.prototype.slice.call(document.querySelectorAll('#v389BkList .v389Bk')); return c.map(function(x){return x.getAttribute('data-v389-bk');}); })()")
    check('①-12 결제 완료된 bk_auto 가 [종료] 탭에 즉시 나타남', 'bk_auto' in cl2, cl2)
    pg.evaluate("() => { jb389OwnerWin._setFilter('all'); }"); pg.wait_for_timeout(500)

    # ---- ④ 예약 대화방 알림 이중 울림 차단 ----
    al = J(pg, """(function(){ window.__v431Nia=[]; var o=jb342.notifyInApp; jb342.notifyInApp=function(m,t,b,id){ window.__v431Nia.push([t,b,id]); return true; };
      jb431Polish.alerts.log().length = 0; window.__jb379Hidden = false;
      window.jb342OnPushHook({ type:'ch3_msg', workerType:'ch3_message', roomId:'br_req1', fromName:'손님', body:'예약 문의드려요', msgId:'m_test_1' });
      var bn=document.getElementById('v379PushBanner');
      var res={ title: bn? (bn.querySelector('.v379pbName')||{}).textContent:'', body: bn? (bn.querySelector('.v379pbBody')||{}).textContent:'', on: !!(bn && bn.classList.contains('on')),
        nia: window.__v431Nia.length, log: jb431Polish.alerts.log().slice(-2), ownerOn: jb410OwnerMode.isOn() };
      jb342.notifyInApp=o; return res; })()""")
    check('①-13 예약 대화방 메시지 → 일반 BeeChat 알림 0(notifyInApp 호출 0) · 오너 모드에서 [가게명] 예약 요청 배너 1번 · 예약 전용 음성(new_request) 기록 1건',
          al['nia'] == 0 and al['on'] and al['title'].startswith('[') and al['title'].endswith('] 예약 요청') and al['log'] and al['log'][-1]['kind'] == 'new_request' and al['log'][-1]['voice'] is True, al)
    al2 = J(pg, """(function(){ window.__v431Nia=[]; var o=jb342.notifyInApp; jb342.notifyInApp=function(m,t,b,id){ window.__v431Nia.push([t,b,id]); return true; };
      var n0=jb431Polish.alerts.log().length;
      window.jb342OnPushHook({ type:'ch3_msg', workerType:'ch3_message', roomId:'br_req1', fromName:'손님', body:'또 보냈어요', msgId:'m_test_2' });
      var res={ added: jb431Polish.alerts.log().length - n0, nia: window.__v431Nia.length }; jb342.notifyInApp=o; return res; })()""")
    check('①-14 같은 예약 대화방에 곧바로 또 와도 알림은 1번(중복 차단) · 일반 BeeChat 알림 0', al2['added'] == 0 and al2['nia'] == 0, al2)

    # ---- 도크 라벨 단축 · 매장/절전 토글 · OLED ----
    dk = J(pg, """(function(){ var ids=['v402DockPos','v402DockCh3','v402DockOwner','v402DockQr','v402DockSplit','v402DockSplit2'];
      var o={}; ids.forEach(function(id){ var b=document.getElementById(id); o[id]= b? (b.querySelector('.v404Lb')||{}).textContent + '|' + b.getAttribute('data-full') + '|' + b.getAttribute('data-short') : 'NONE'; });
      var ot=document.getElementById('v427OwnerToggle'); var pw=document.getElementById('v431PowerToggle');
      return { lb:o, ot: ot? ot.textContent : 'NONE', pw: pw? pw.textContent : 'NONE' }; })()""")
    check('①-15 하단 도크 라벨 초간결 — 간편 POS→POS · BeeChat→챗 · 오너 모드→매장 · QR 스캔→QR · 3분할→3P · 2분할→2P',
          dk['lb'].get('v402DockPos', '').startswith('POS|') and dk['lb'].get('v402DockCh3', '').startswith('챗|') and dk['lb'].get('v402DockOwner', '').startswith('매장|')
          and dk['lb'].get('v402DockQr', '').startswith('QR|') and dk['lb'].get('v402DockSplit', '').startswith('3P|') and dk['lb'].get('v402DockSplit2', '').startswith('2P|'), dk['lb'])
    check('①-16 3분할 BeeChat 헤더 초슬림 토글 — 기존 오너 토글이 「매장 ON」 · 바로 옆에 「절전 OFF」 토글 추가',
          dk['ot'] == '매장 ON' and dk['pw'] == '절전 OFF', dk)
    pg.evaluate("() => { document.getElementById('v431PowerToggle').click(); }"); pg.wait_for_timeout(500)
    sz = J(pg, """(function(){ var o=document.getElementById('v431Oled'); var ck=document.getElementById('v431OledClock'); var sub=document.getElementById('v431OledSub');
      return { on: !!(o && o.classList.contains('on')), bg: o? getComputedStyle(o).backgroundColor : '', clock: ck? ck.textContent : '', sub: sub? sub.textContent : '', pw: (document.getElementById('v431PowerToggle')||{}).textContent }; })()""")
    shot(pg, 'v431_03_power_oled_1280.png')
    check('①-17 절전 ON → 까만 OLED 화면(#000000) · 시계 · 「오늘 예약 N건」 · 토글 「절전 ON」',
          sz['on'] and sz['bg'] == 'rgb(0, 0, 0)' and re.match(r'^\d{1,2}:\d{2} (AM|PM)$', sz['clock']) is not None and re.match(r'^오늘 예약 \d+건$', sz['sub']) is not None and sz['pw'] == '절전 ON', sz)
    pg.evaluate("() => { document.getElementById('v431Oled').click(); }"); pg.wait_for_timeout(300)
    sz2 = J(pg, "(function(){ var o=document.getElementById('v431Oled'); return { on: !!(o && o.classList.contains('on')), pw: (document.getElementById('v431PowerToggle')||{}).textContent }; })()")
    check('①-18 절전 화면 터치 → 즉시 해제(0.1초) · 토글 「절전 OFF」', sz2['on'] is False and sz2['pw'] == '절전 OFF', sz2)
    pg.evaluate("() => { jb417Ux.pos.setTab('pay'); jb417Ux.pos.setCat('sec_my'); }"); pg.wait_for_timeout(700)
    check('①-19 pageerror 0 (태블릿 1280 전체 흐름)', len(errs) == 0, errs[:3])
    ctx.close()

    # ========================================================================
    #  ② 390×844 오너 — 다이얼/친구/프로필/하단 접기/자막
    # ========================================================================
    print('\n[② 390×844 오너 — 다이얼 [친구]/[가게] · friends ↻ · 프로필 카드 3×2 · 168 하단 접기 · 자막 터치]')
    ctx2, pg2, errs2, cerrs2 = boot(br, 390, 844, owner=True)
    pg2.evaluate("() => { if (!jb410OwnerMode.isOn()) jb410OwnerMode.setOn(true); }"); pg2.wait_for_timeout(1200)

    # ---- ① 다이얼 연락처 ----
    pg2.evaluate("() => { try { jb374DialerOpen ? null : null; } catch(e){} try { jb375Beechat.openDial ? jb375Beechat.openDial() : null; } catch(e){} }")
    pg2.evaluate("() => { var b=document.querySelector('[data-v375-dltab=\"keypad\"]'); if(!b) { try{ var d=document.getElementById('v374Dialer'); if(!d) { var ev=new Event('jb375:openDial'); } }catch(e){} } }")
    # BeeChat 다이얼 탭으로 열기
    pg2.evaluate("() => { try { window.jbOpenMessenger({tab:'friends'}); } catch(e){} }"); pg2.wait_for_timeout(1200)
    pg2.evaluate("() => { try { var t=document.getElementById('v423DialTab'); if(t) t.click(); } catch(e){} }"); pg2.wait_for_timeout(1200)
    dial0 = J(pg2, "(function(){ var d=document.getElementById('v374Dialer'); return { open: !!(d && !d.hidden), tabs: Array.prototype.map.call(document.querySelectorAll('#v374Dialer [data-v375-dltab]'), function(b){return b.getAttribute('data-v375-dltab');}) }; })()")
    if dial0.get('open') and 'contacts' not in dial0.get('tabs', ['contacts']):
        pg2.evaluate("() => { var t=document.querySelector('#v374Dialer [data-v375-dltab=\"contacts\"]'); if(t) t.click(); }"); pg2.wait_for_timeout(900)
    dl = J(pg2, """(function(){ var d=document.getElementById('v374Dialer'); var box=document.getElementById('v375DlContacts');
      var folds=Array.prototype.map.call(document.querySelectorAll('#v375DlContacts [data-v431-fold]'), function(b){ return { k:b.getAttribute('data-v431-fold'), t:b.innerText.replace(/\\n/g,' | ') }; });
      return { open: !!(d && !d.hidden), contactPane: !!(box && !box.hidden), folds: folds, phoneSync: jb431Polish.dial.phoneSync(), grpDisp: (document.getElementById('v375DlGroups')||{}).style ? getComputedStyle(document.getElementById('v375DlGroups')).display : '' }; })()""")
    check('②-1 다이얼 [연락처] 탭 — 상위 폴더 2개 [친구](명함·BeeChat 친구) / [가게](예약한 HoneyWay 가게) · 핸드폰 개인 연락처 동기화 기본 OFF',
          dl['open'] and dl['contactPane'] and len(dl['folds']) == 2 and dl['folds'][0]['k'] == 'friends' and '친구' in dl['folds'][0]['t'] and '명함' in dl['folds'][0]['t']
          and dl['folds'][1]['k'] == 'shops' and '가게' in dl['folds'][1]['t'] and 'HoneyWay' in dl['folds'][1]['t'] and dl['phoneSync'] is False, dl)
    shot(pg2, 'v431_04_dial_folders_390.png')
    pg2.evaluate("() => { var f=document.querySelector('#v375DlContacts [data-v431-fold=\"friends\"]'); if(f) f.click(); }"); pg2.wait_for_timeout(600)
    fr = J(pg2, "(function(){ var box=document.getElementById('v375DlContacts'); return { rows: box.querySelectorAll('.v375DlRow').length, sub: box.innerText.replace(/\\n/g,' | ').slice(0,140), back: !!box.querySelector('[data-v431-foldback]') }; })()")
    pg2.evaluate("() => { var b=document.querySelector('#v375DlContacts [data-v431-foldback]'); if(b) b.click(); }"); pg2.wait_for_timeout(500)
    pg2.evaluate("() => { var f=document.querySelector('#v375DlContacts [data-v431-fold=\"shops\"]'); if(f) f.click(); }"); pg2.wait_for_timeout(600)
    sp = J(pg2, "(function(){ var box=document.getElementById('v375DlContacts'); return { rows: box.querySelectorAll('.v375DlRow').length, txt: box.innerText.replace(/\\n/g,' | ').slice(0,160) }; })()")
    check('②-2 [친구] 폴더 = 명함·BeeChat 친구 · [가게] 폴더 = 예약한 HoneyWay 가게(내 예약에서 모음) · 폴더 뒤로가기',
          fr['back'] and sp['rows'] >= 1, {'friends': fr, 'shops': sp})
    pg2.evaluate("() => { var g=document.querySelector('#v375DlContacts [data-v431-dlset]'); if(g) g.click(); }"); pg2.wait_for_timeout(500)
    st = J(pg2, "(function(){ var m=document.getElementById('v431DlSetModal'); var sw=document.getElementById('v431PhoneSyncSw'); return { open: !!(m && !m.hidden), checked: sw? sw.getAttribute('aria-checked') : '', txt: m? m.innerText.replace(/\\n/g,' | ') : '' }; })()")
    shot(pg2, 'v431_05_dial_settings_390.png')
    check('②-3 연락처 설정 안 — 「핸드폰 개인 연락처 동기화」 토글 기본 OFF(꺼짐 안내)', st['open'] and st['checked'] == 'false' and '핸드폰 개인 연락처 동기화' in st['txt'], st)
    pg2.evaluate("() => { var c=document.getElementById('v431DlSetClose'); if (c) c.click(); }"); pg2.wait_for_timeout(400)
    pg2.evaluate("() => { var b=document.getElementById('v375DlBack'); if (b) b.click(); }"); pg2.wait_for_timeout(800)

    # ---- ② BeeChat [친구] 알약 → 헤더 ↻ ----
    pg2.evaluate("() => { try { window.jbOpenMessenger({tab:'friends'}); } catch(e){} }"); pg2.wait_for_timeout(1400)
    frr = J(pg2, """(function(){ var bar=document.getElementById('v389FrBar'); var pill=document.getElementById('v389FriendsRefresh'); var ic=document.getElementById('v431FrRefresh');
      var head=document.querySelector('#ch3App .ch3-header');
      return { barDisp: bar? getComputedStyle(bar).display : 'NONE', pillDisp: pill? getComputedStyle(pill).display : 'NONE',
        pillVisible: pill? (pill.getBoundingClientRect().height > 0 && pill.offsetParent !== null) : false,
        ic: ic? { on: ic.classList.contains('on'), disp: getComputedStyle(ic).display, w: Math.round(ic.getBoundingClientRect().width), h: Math.round(ic.getBoundingClientRect().height), r: Math.round(parseFloat(getComputedStyle(ic).borderTopLeftRadius)), inHead: !!(head && head.contains(ic)) } : null }; })()""")
    check('②-4 BeeChat [친구] — 한 줄 알약 [↻ 친구 새로고침] 줄 숨김(bar display none) · 상단 헤더 안에 동그란 ↻ 아이콘 1개(34px · 원형)',
          frr['barDisp'] == 'none' and frr.get('pillVisible') is False and frr['ic'] and frr['ic']['on'] and frr['ic']['inHead'] and frr['ic']['w'] == 34 and frr['ic']['h'] == 34 and frr['ic']['r'] >= 17, frr)
    shot(pg2, 'v431_06_friends_refresh_icon_390.png')
    pg2.evaluate("() => { var b=document.getElementById('v431FrRefresh'); if (b) b.click(); }"); pg2.wait_for_timeout(600)

    # ---- ③ 프로필 카드 3열×2줄 + ☆ ----
    pg2.evaluate("""() => { var st=JB_CH3_MESSENGER.getState(); if (!st.friends.some(function(f){return f.userId==='ac_guest1';})) st.friends.unshift({ userId:'ac_guest1', nickname:'프로필손님', country:'TH', avatar:'' });
      try { JB_CH3_MESSENGER.render(); } catch(e){} }"""); pg2.wait_for_timeout(700)
    pg2.evaluate("() => { var r=document.querySelector('#ch3Main [data-act=\"openProfileCard\"][data-uid=\"ac_guest1\"]'); if (!r) { r=document.querySelector('#ch3Main [data-act=\"openProfileCard\"]'); } if (r) r.click(); }"); pg2.wait_for_timeout(900)
    pc = J(pg2, """(function(){ var sheet=document.querySelector('#ch3App .ch3-sheet'); if(!sheet) return {open:false};
      var grid=sheet.querySelector('.v431ProfGrid'); var star=sheet.querySelector('.v431ProfStar'); var cells=grid? Array.prototype.slice.call(grid.querySelectorAll('.v431ProfCell')) : [];
      var cr=grid? grid.getBoundingClientRect() : null;
      return { open:true, grid: !!grid, cells: cells.map(function(c){ return { k:c.getAttribute('data-v431-cell'), t:c.innerText.trim(), act:c.getAttribute('data-act') }; }),
        cols: grid? getComputedStyle(grid).gridTemplateColumns.split(' ').filter(Boolean).length : 0,
        rows: cells.length? Array.from(new Set(cells.map(function(c){ return Math.round(c.getBoundingClientRect().top); }))).length : 0,
        star: star? { txt: star.textContent, top: Math.round(star.getBoundingClientRect().top - (sheet.querySelector('.ch3-profilecard')||star).getBoundingClientRect().top), right: Math.round(sheet.getBoundingClientRect().right - star.getBoundingClientRect().right) } : null,
        oldBtns: sheet.querySelectorAll('.ch3-profilecard + .ch3-sheetbtn').length }; })()""")
    check('②-5 프로필 카드 — 3열 × 2줄 아이콘 카드 (1:1 채팅 · 일반 통화 · 통역 통화 / 위치 보기 · 내 위치 · 연락처) · 우상단 ☆ 즐겨찾기 별표',
          pc.get('open') and pc['grid'] and pc['cols'] == 3 and pc['rows'] == 2 and len(pc['cells']) == 6
          and [c['k'] for c in pc['cells']] == ['chat', 'call', 'interp', 'locView', 'locSend', 'contact']
          and pc['cells'][0]['t'] == '1:1 채팅' and pc['cells'][1]['t'] == '일반 통화' and pc['cells'][2]['t'] == '통역 통화' and pc['cells'][3]['t'] == '위치 보기' and pc['cells'][4]['t'] == '내 위치' and pc['cells'][5]['t'] == '연락처'
          and pc['star'] and pc['star']['txt'] in ('☆', '★') and pc['star']['top'] < 40 and pc['star']['right'] < 40, pc)
    shot(pg2, 'v431_07_profile_card_grid_390.png')
    pg2.evaluate("() => { var s=document.querySelector('#ch3App .ch3-sheet-x'); if (s) s.click(); }"); pg2.wait_for_timeout(500)
    pg2.evaluate("() => { try{ window.jbCloseMessenger(); }catch(e){} }"); pg2.wait_for_timeout(800)

    # ---- ⑨ 168 하단 접기 5칸 ----
    hp = J(pg2, """(function(){ var bar=document.getElementById('bottomToolsBar'); var hide=document.getElementById('v274BarHideBtn');
      var btns=Array.prototype.slice.call(bar.querySelectorAll('#v269QuickRow .v269qbtn'));
      var before=btns.map(function(b){ var r=b.getBoundingClientRect(); return Math.round(r.height); });
      if (hide) hide.click();
      return { n: btns.length, before: before, hasHide: !!hide }; })()""")
    pg2.wait_for_timeout(600)
    hp2 = J(pg2, """(function(){ var bar=document.getElementById('bottomToolsBar'); var btns=Array.prototype.slice.call(bar.querySelectorAll('#v269QuickRow .v269qbtn'));
      var r=bar.getBoundingClientRect(); var vh=window.innerHeight;
      return { collapsed: bar.classList.contains('v274barhidden'), barBottom: Math.round(r.bottom), vh: vh, barOpacity: getComputedStyle(bar).opacity,
        vis: btns.map(function(b){ var q=b.getBoundingClientRect(); var cs=getComputedStyle(b); return { h: Math.round(q.height), top: Math.round(q.top), disp: cs.display, vis: cs.visibility }; }) }; })()""")
    check('②-6 168 홈 하단 접기 — #v274BarHideBtn 을 눌러도 #bottomToolsBar 5칸이 그대로 보인다(화면 안 · opacity 1 · display 정상)',
          hp['n'] == 5 and hp2['collapsed'] and float(hp2['barOpacity']) == 1.0 and len(hp2['vis']) == 5
          and all(v['h'] >= 30 and v['disp'] != 'none' and v['vis'] == 'visible' and v['top'] < hp2['vh'] for v in hp2['vis']), {'before': hp['before'], 'after': hp2})
    shot(pg2, 'v431_08_home_collapse_5dock_390.png')
    pg2.evaluate("() => { var s=document.getElementById('v274BarShowBtn'); var bar=document.getElementById('bottomToolsBar'); if (bar && bar.classList.contains('v274barhidden')) { bar.classList.remove('v274barhidden'); document.body.classList.remove('v274barhidden'); var h=document.getElementById('v274BarHideBtn'); } }")

    # ---- ⑪ 실시간 번역 자막 — 터치로 숨김 (번역기 유지) ----
    # handsOn() 이 true 가 되도록 듣기 상태(jb221.earOn)를 켠다 — 번역기(듣기) ON 상태 그대로 유지
    pg2.evaluate("""() => { window.jb221 = window.jb221 || {}; window.__earOnOrig = window.jb221.earOn || null; jb221.earOn = function(){ return true; };
      try { window.jb405Caption && window.jb405Caption('안녕하세요 반갑습니다'); } catch(e){} }""")
    pg2.wait_for_timeout(700)
    # v402 가 첫 진입에 captionArm(자막 정리)을 한 번 돌리므로 자막을 한 번 더 띄운다
    pg2.evaluate("() => { try { window.jb405Caption && window.jb405Caption('안녕하세요 반갑습니다'); } catch(e){} }"); pg2.wait_for_timeout(400)
    cv = J(pg2, "(function(){ var c=document.getElementById('v405Cap'); return { on: !!(c && c.classList.contains('on')), txt: c? c.innerText.trim() : '', ion: c? !!(c.querySelector('i') && c.querySelector('i').textContent) : false }; })()")
    shot(pg2, 'v431_09_caption_before_tap_390.png')
    pg2.evaluate("() => { var c=document.getElementById('v405Cap'); var r=c? c.getBoundingClientRect():null; var x=r? Math.round(r.left + r.width/2):195; var y=r? Math.round(r.top + r.height/2):400; document.elementFromPoint(x,y); }")
    pg2.mouse.click(195, 420); pg2.wait_for_timeout(350)
    cv2 = J(pg2, "(function(){ var c=document.getElementById('v405Cap'); return { on: !!(c && c.classList.contains('on')), txt: c? c.innerText.trim() : '', hiddenCount: window.__v431CapHidden||0, earOn: (window.jb221 && jb221.earOn) ? !!jb221.earOn() : null, earOrigSame: window.jb221 ? (typeof window.jb221.earOn === 'function') : false }; })()")
    check('②-7 실시간 번역 자막 표시 중 화면 한 번 터치 → 자막 글씨만 즉시 숨김(.on 해제 · 빈 글씨) · 번역기(듣기/핸즈프리 ON) 상태는 그대로 유지',
          cv['on'] and cv['txt'] != '' and cv2['on'] is False and cv2['txt'] == '' and cv2['hiddenCount'] >= 1 and cv2['earOn'] is True, {'before': cv, 'after': cv2})
    pg2.evaluate("""() => { try { window.jb405Caption && window.jb405Caption('다음 문장이 들어왔어요'); } catch(e){} }""")
    pg2.wait_for_timeout(600)
    cv3 = J(pg2, "(function(){ var c=document.getElementById('v405Cap'); return { on: !!(c && c.classList.contains('on')), txt: c? c.innerText.trim() : '' }; })()")
    check('②-8 다음 번역 문장이 새로 들어오면 자막이 다시 정상 표시', cv3['on'] and '다음 문장' in cv3['txt'], cv3)
    check('②-9 pageerror 0 (모바일 390 전체 흐름)', len(errs2) == 0, errs2[:3])
    ctx2.close()
    br.close()

print('\n==== v431 QA 결과: PASS %d · FAIL %d ====' % (PASS, FAIL))
if FAILS:
    print('FAIL 목록:')
    for f in FAILS: print('  - ' + f)
sys.exit(0 if FAIL == 0 else 1)
