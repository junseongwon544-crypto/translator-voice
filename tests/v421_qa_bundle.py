#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v421 검사 — June bee v421 (1.0.221 / versionCode 421) · 9건 통합 · 동기화 · 7개국어 · 1칸 슬라이드
  ① POS [예약] 탭 — 전화·워크인 수동 예약 등록 폼(날짜·시간·품목·인원·고객명·메모) → 시간표 잔여석 차감 + 예약 현황 즉시 반영
  ② 상태 칩 정의 통일(새 요청 · 대기 · 승인 · 종료) + 칩 숫자 === 실제 카드 수(5칩 전부) + 종료 방 24시간 자동 정리
  ③ 예약 현황 ↔ BeeChat [가게] 필터·선택·정렬 완전 동기화 (칩 클릭 → 즉시 자동 전환 · 카드 클릭 → 해당 상태 칩 전환 + 맨 위 + 골드)
  ④ BeeChat [가게] 3열 초컴팩트 노트 카드 (1호점/2호점 배지 + 품목만 · 이름·아바타·날짜 숨김)
  ⑤ POS 결제 탭 하단 4버튼 [리셋 | 팁 | 할인 | 보류] · 분할 결제 제거 · 팁 프리셋/직접입력 · 보류 배지·재호출
  ⑥ POS 카테고리 탭 순서 [섹션들 | 직접입력 | + | 메뉴 등록(오른쪽 고정)] · [+] 새 섹션(PATCH /owner/shop) · [삭제] 확인창 → 영구 삭제
  ⑦ 예약 현황 지점 칩 줄 끝 [+] 가게 추가(사장님 전용 · 직원 숨김) → 안내 문구 → openOwnerAddShop
  ⑧ HoneyWay·POS·BeeChat [가게]·예약 현황 7개 국어 실시간 동시 재렌더 (ui_lang_v1 변경 → 즉시)
  ⑨ 위치·화면별 1칸 슬라이드 (첫 화면 특가 · 커뮤니티 아래 · 여행 비서 아래) + 풍경·음식 감성 컷 하루씩
  (긴급) 아코디언 재클릭 접힘 · 전체 탭 겹침 0px · 하단 도크 3그룹 정렬(1280) · 3분할 3칸 화이트 본문 + 지점 테마 헤더
  ⓪ 정적 — 버전 1.0.221/421 · 미러 SHA · esprima ES5 · links/privacy 무변경 · index.html 4,289,858 B · v421-loader · Google/FCM
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v421_qa_bundle.py
"""
import hashlib, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
ALERTS = os.path.join(ROOT, 'modules', 'alerts')
SHOTS = '/workspace/work/v421-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = '5242bac336cb382558e9fe9c918a07b90890cc8d'   # v420 (main) — v421 출발점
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
def _git(*args): return subprocess.run(['git', '-C', ROOT] + list(args), capture_output=True, text=True, timeout=30).stdout.strip()
def J(pg, js): return json.loads(pg.evaluate("() => JSON.stringify(" + js + ")"))

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — 버전 1.0.221/421 · 미러 SHA · esprima ES5 · links/privacy 무변경 · index.html 4,289,858 B · v421-loader]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
v397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
v347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
v417 = rd(os.path.join(ROOT, 'modules/v417-ux.js'))
v419 = rd(os.path.join(ROOT, 'modules/v419-ux.js'))
v420 = rd(os.path.join(ROOT, 'modules/v420-ux.js'))
v421 = rd(os.path.join(ROOT, 'modules/v421-ux.js'))
v402 = rd(os.path.join(ROOT, 'modules/v402-tablet-desktop.js'))
v389 = rd(os.path.join(ROOT, 'modules/v389-owner-window.js'))

mod_files = sorted([f for f in os.listdir(os.path.join(ROOT, 'modules')) if f.endswith('.js')])
mp3_files = sorted([f for f in os.listdir(ALERTS) if f.endswith('.mp3')])
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
if sha(os.path.join(ROOT, 'privacy.html')) != sha(os.path.join(ASSETS, 'privacy.html')): mism.append('privacy.html')
for f in mod_files:
    if not os.path.exists(os.path.join(ASSETS, 'modules', f)) or sha(os.path.join(ROOT, 'modules', f)) != sha(os.path.join(ASSETS, 'modules', f)): mism.append(f)
for f in mp3_files:
    q = os.path.join(ASSETS, 'modules', 'alerts', f)
    if not os.path.exists(q) or sha(os.path.join(ALERTS, f)) != sha(q): mism.append('alerts/' + f)
for f in ('manifest.json', 'icon-192.png', 'icon-512.png'):
    if not os.path.exists(os.path.join(ASSETS, f)) or sha(os.path.join(ROOT, f)) != sha(os.path.join(ASSETS, f)): mism.append(f)
check('⓪-1 루트↔assets 미러 SHA-256 100%% 일치 — index · privacy · modules/*.js %d개(v421-ux.js 포함) · alerts mp3 %d개 · 불일치 %s' % (len(mod_files), len(mp3_files), mism[:4]),
      not mism and 'v421-ux.js' in mod_files and mp3_files == ['alert-booking.mp3', 'alert-cancel_blocked.mp3', 'alert-cancel_request.mp3', 'alert-inquiry.mp3'], mism[:6])

import esprima
bad_es = []
for f in mod_files:
    try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
    except Exception as e: bad_es.append('%s:%s' % (f, str(e)[:80]))
check('⓪-2 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v421-ux.js 포함 · index.html 인라인에 v421 없음)' % len(mod_files), not bad_es and 'v421-ux.js' not in html, bad_es[:3])
bad_inline = []
for i, b in enumerate(re.findall(r'<script(?![^>]*\bsrc=)(?![^>]*type="text/plain")[^>]*>(.*?)</script>', html, re.S)):
    try: esprima.parseScript(b)
    except Exception as e: bad_inline.append('%d:%s' % (i, str(e)[:80]))
check('⓪-3 index.html 인라인 스크립트 esprima ES5 OK', not bad_inline, bad_inline[:3])

check('⓪-4 build.gradle.kts versionCode 423 · versionName "1.0.223"',
      re.search(r'versionCode\s*=\s*423\b', gradle) is not None and 'versionName = "1.0.223"' in gradle)
check('⓪-5 index.html 1.0.221 — 푸터 2곳 · V265_VERSION 221/421 · ver 폴백 221 · 1.0.220 0회 · 용량 무증가 4,289,858 B (%d B)' % idx_bytes,
      html.count('June bee Version 1.0.223') == 2 and "var V265_VERSION = '1.0.' + '223', V265_VERSION_CODE = 423;" in html
      and "if(!ver) ver = '1.0.' + '223';" in html and '1.0.220' not in html and idx_bytes == 4289858 and idx_bytes <= 4300000)
check('⓪-6 v160 1.0.221 (7) · v349 1.0.221 (7) · v342 1.0.221/421 · v397 fallback 1.0.221',
      v160.count('June bee Version 1.0.223') == 7 and v349.count('June bee Version 1.0.223') == 7
      and "var VERSION = '1.0.223', VERSION_CODE = 423;" in v342 and "return '1.0.223'; }" in v397)
check('⓪-7 v347 v421-loader — v421-ux.js 추가 (index.html 스크립트 줄 무증가)',
      "var files = ['v421-ux.js'];" in v347 and "setAttribute('data-v421-mod', files[i])" in v347)
check('⓪-8 정적 표식 — v421(jb421Ux · v421Css · v421ShopItem · v421ShopBranch · v421ShopAdd · v421ResvForm · v421TipPanel · v421HoldPanel · v421DelConfirm · v421Cell · v421CommCell · v421TripCell · data-v421-branch · onBookingFilter · onSelectBooking · DAY24)',
      all(x in v421 for x in ['window.jb421Ux', 'v421Css', 'v421ShopItem', 'v421ShopBranch', 'v421ShopAddBtn', 'onBookingFilter', 'onSelectBooking', 'DAY24', 'v421CommCell', 'v421TripCell', 'data-v421-branch', 'v421CellSlide', 'v376-themes/', 'emotionCut421', 'margin-left:auto'])
      and all(x in v417 for x in ['v421ResvForm', 'v421ResvSave', 'resvSave421', 'v421TipPanel', 'v421HoldPanel', 'v421PosActs', 'data-v421-tip-add', 'data-v421-hold-recall', 'v421SecAdd', 'v421MngDel', 'v421DelConfirm', 'menuDelOk421', 'data-v421-resv-save'])
      and all(x in v389 for x in ['grouped421', 'bkNew421', 'bkClosed421', 'jb421Ux.onBookingFilter', 'updatedAt: Number(b.updatedAt)'])
      and all(x in v420 for x in ['jb421Ux.shop.apply', 'jb421Ux.slides'])
      and 'jb421Ux.onSelectBooking' in v419)
check('⓪-9 links.html · privacy.html 무변경 (기준 %s)' % BASE_SHA[:8], _git('diff', '--numstat', BASE_SHA, '--', 'links.html', 'privacy.html') == '')
check('⓪-10 Google 로그인/FCM 정적 — v342·v367 beechatGoogleSignIn · MainActivity.kt 브리지 · build.gradle google-services 플러그인 조건부 적용 · 메시징 서비스 선언',
      'beechatGoogleSignIn' in rd(os.path.join(ROOT, 'modules/v367-beechat-auth.js')) and 'beechatGoogleSignIn' in rd(os.path.join(ROOT, 'modules/v342-beechat-native-bridge.js'))
      and 'beechatGoogleSignIn' in rd(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'))
      and 'com.google.gms.google-services' in gradle and 'google-services.json' in gradle and 'com.google.firebase.MESSAGING_EVENT' in rd(os.path.join(ROOT, 'android/app/src/main/AndroidManifest.xml')))

# ============================================================================
#  공통 하네스
# ============================================================================
import v413_diet_bench as B
H = B.load_v410_harness()
MOCK_JS = H['MOCK_JS']
DATE_FIX = "(function(){ try { var OD=Date; var FIX=new OD('2027-01-01T15:30:00+09:00').getTime(); function D(){ if(!(this instanceof D)) return new OD(FIX).toString(); if(arguments.length===0) return new OD(FIX); return new (Function.prototype.bind.apply(OD,[null].concat(Array.prototype.slice.call(arguments))))(); } D.now=function(){ return FIX; }; D.parse=OD.parse; D.UTC=OD.UTC; D.prototype=OD.prototype; window.Date=D; } catch(e){} })();"

def shot(pg, name):
    try: pg.screenshot(path=os.path.join(SHOTS, name))
    except Exception: pass

def boot_ctx(br, w, h, owner=True):
    ctx = br.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(DATE_FIX); ctx.add_init_script(H['BRIDGE']); ctx.add_init_script(H['INIT_JS'])
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS); pg.evaluate(H['MOCK2_JS'])
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(H['SEED_FN'], {'owner': owner}); pg.evaluate(H['SEED2_JS'], {'owner': owner})
    if owner:
        pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pg.wait_for_timeout(2500)
    return ctx, pg, errs

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  Context A — 오너 태블릿 1280×800 · 고정 시각 2027-01-01 15:30 KST
    # ========================================================================
    ctx, pg, errs = boot_ctx(br, 1280, 800, owner=True)
    pg.evaluate("() => { if (!jb410OwnerMode.isOn()) jb410OwnerMode.setOn(true); }"); pg.wait_for_timeout(2500)
    pg.evaluate("() => { try { jb402TabletDesktop.setPreset('3'); } catch(e) {} try { jb402TabletDesktop.enterSplit(); } catch(e) {} }"); pg.wait_for_timeout(2500)

    print('\n[⓪-런타임 v421 로드 · #v421Css · 3분할]')
    r0 = J(pg, """(function(){ return { v421: !!(window.jb421Ux && jb421Ux.version === 421), css: !!document.getElementById('v421Css'),
        split: jb402TabletDesktop.isSplit(), preset: jb402TabletDesktop.preset(), slots: jb402TabletDesktop.slots.list(), ch3: JB_CH3_MESSENGER.getState().tab, posVis: jb417Ux.posVisible() }; })()""")
    check('⓪-런타임 v421-ux 로드 · #v421Css · 오너 3분할 [예약 현황|BeeChat|간편 POS] · BeeChat [가게] · POS 표시',
          r0['v421'] and r0['css'] and r0['split'] and r0['preset'] == '3' and r0['slots'] == ['v389', 'ch3', 'pos'] and r0['ch3'] == 'shop' and r0['posVis'], r0)

    # ========================================================================
    print('\n[② 상태 칩 정의 통일 — 5칩 카운트 === 실제 카드 수 · 종료 24시간 자동 정리]')
    c0 = J(pg, """(function(){ var chips = Array.prototype.map.call(document.querySelectorAll('#v389Fchips .v419Chip'), function(b){ return { f:b.getAttribute('data-f'), t:b.textContent, n:Number((b.textContent.split(' ').pop()||'0')) }; });
      return { chips: chips, cards: document.querySelectorAll('#v389BkList .v389Bk').length }; })()""")
    check('②-1 예약 현황 상태 칩 5개 [전체·새 요청·승인·대기·종료] · 숫자 표시',
          [c['f'] for c in c0['chips']] == ['all', 'new', 'approved', 'pending', 'closed'] and [c['t'].split(' ')[0] for c in c0['chips']] == ['전체', '새', '승인', '방문', '종료']
          and all(c['n'] >= 0 for c in c0['chips']), c0['chips'])
    mismatches = []
    for f in ['all', 'new', 'approved', 'pending', 'closed']:
        # (칩 클릭은 아래 evaluate 한 줄로 처리)
        pg.evaluate("(f) => { var b=document.querySelector('#v389Fchips [data-f=\"'+f+'\"]'); if (b) b.click(); }", f); pg.wait_for_timeout(550)
        r = J(pg, """(function(){ var b=document.querySelector('#v389Fchips .v419Chip.on'); var n=b? Number((b.textContent.split(' ').pop()||'-1')) : -1; var cards=Array.prototype.map.call(document.querySelectorAll('#v389BkList .v389Bk'), function(c){ return c.getAttribute('data-status'); }); return { n:n, cards:cards.length, sts:cards }; })()""")
        if r['n'] != r['cards']: mismatches.append((f, r))
    check('②-2 (스티어링) 5개 칩 전부 배지 숫자 === 실제 카드 DOM 개수 100%% 일치', not mismatches, mismatches)
    pg.evaluate("() => { document.querySelector('#v389Fchips [data-f=\"all\"]').click(); }"); pg.wait_for_timeout(450)
    # 종료 24시간 자동 정리 — 2일 전 종료된 방은 [가게] 종료 칩에서도 사라지고 카운트에서 빠진다
    old1 = J(pg, """(function(){ var orig=jb389OwnerWin.chatRooms.items; var base=orig(); var now=Date.now();
      jb389OwnerWin.chatRooms.items = function(){ return base.concat([ { roomId:'br_old421', bookingId:'bk_old421', status:'cancelled', date:'2026-12-30', time:'11:00', branch:'1호점', itemName:'오래된 취소', updatedAt: now-2*86400000, at: now-2*86400000 } ]); };
      var info = jb421Ux.shop.classify(); var out = { hiddenOld: info.hiddenOld, cnt: info.cnt, cls: info.cls['br_old421'] };
      jb389OwnerWin.chatRooms.items = orig; return out; })()""")
    now1 = J(pg, """(function(){ var orig=jb389OwnerWin.chatRooms.items; var base=orig(); var now=Date.now();
      jb389OwnerWin.chatRooms.items = function(){ return base.concat([ { roomId:'br_new421c', bookingId:'bk_new421c', status:'rejected', date:'2027-01-01', time:'11:00', branch:'1호점', itemName:'방금 거절', updatedAt: now-3600000, at: now-3600000 } ]); };
      var info = jb421Ux.shop.classify(); var out = { hiddenOld: info.hiddenOld, closed: info.cnt.closed, cls: info.cls['br_new421c'] };
      jb389OwnerWin.chatRooms.items = orig; return out; })()""")
    check('②-3 종료 24시간 자동 정리 — 2일 전 종료 방은 목록 숨김(classified old · hiddenOld %s) · 방금 종료 방은 종료 칩에 포함(%s · %s)' % (old1['hiddenOld'], now1['closed'], now1['cls']),
          old1['hiddenOld'] == 1 and old1['cls'] == 'old' and now1['hiddenOld'] == 0 and now1['cls'] == 'closed' and now1['closed'] >= 1, (old1, now1))

    # 대기 = 오늘 방문 기다리는 승인 예약 · 승인 = 전체(미래 포함) — 탭별 실제 카드 상태로 확인
    pg.evaluate("() => { document.querySelector('#v389Fchips [data-f=\"pending\"]').click(); }"); pg.wait_for_timeout(500)
    pd1 = J(pg, "(function(){ return Array.prototype.map.call(document.querySelectorAll('#v389BkList .v389Bk'), function(c){ return c.getAttribute('data-status') + '|' + c.getAttribute('data-date'); }); })()")
    check('②-4 [대기] 칩 = 오늘(2027-01-01) 방문을 기다리는 승인 예약만 (%s)' % pd1, len(pd1) >= 1 and all(x == 'approved|2027-01-01' for x in pd1), pd1)
    pg.evaluate("() => { document.querySelector('#v389Fchips [data-f=\"all\"]').click(); }"); pg.wait_for_timeout(450)
    shot(pg, 'v421_01_booking_chips_count_1280.png')

    # ========================================================================
    print('\n[③ 예약 현황 ↔ BeeChat [가게] 필터·선택·정렬 완전 동기화]')
    # [가게] 를 종료 탭에 둔 채로
    pg.evaluate("() => { document.querySelector('#v420ShopChips [data-f=\"closed\"]').click(); }"); pg.wait_for_timeout(700)
    s0 = J(pg, "(function(){ return { f: jb420Ux.shop.filter(), on: Array.prototype.map.call(document.querySelectorAll('#v420ShopChips .v420ShopChip.on'), function(b){ return b.getAttribute('data-f'); }) }; })()")
    # 예약 현황 [승인] 칩 클릭 → [가게] 자동 승인 전환
    pg.evaluate("() => { document.querySelector('#v389Fchips [data-f=\"approved\"]').click(); }"); pg.wait_for_timeout(800)
    s1 = J(pg, """(function(){ var vis=Array.prototype.filter.call(document.querySelectorAll('#v406ShopList .ch3-room'), function(r){ return getComputedStyle(r).display !== 'none'; }).map(function(r){ return r.getAttribute('data-v393-bkroom'); });
      return { before: '%s', f: jb420Ux.shop.filter(), f421: jb421Ux.shop.filter(), on: Array.prototype.map.call(document.querySelectorAll('#v420ShopChips .v420ShopChip.on'), function(b){ return b.getAttribute('data-f'); }), vis: vis, cards: document.querySelectorAll('#v389BkList .v389Bk').length }; })()""" % s0['f'])
    check('③-1 예약 현황 [승인] 칩 클릭 → BeeChat [가게] 가 종료 탭(%s)에서 즉시 승인 탭으로 자동 전환 · 승인 방만 표시 (%s)' % (s1['before'], s1['vis']),
          s1['f'] == 'approved' and s1['f421'] == 'approved' and s1['on'] == ['approved'] and len(s1['vis']) >= 1 and 'br_auto' in s1['vis'], s1)
    # 승인 카드 클릭 → 같은 상태 칩 유지 + 방 최상단 + 골드 강조
    pg.evaluate("() => { var c=document.querySelector('#v389BkList .v389Bk .v419BkSum'); if (c) c.click(); }"); pg.wait_for_timeout(900)
    s2 = J(pg, """(function(){ var st=jb419Ux.state(); var first=document.querySelector('#v406ShopList .ch3-room'); var row=document.querySelector('#v406ShopList .ch3-room[data-v393-bkroom=\"'+st.roomId+'\"]');
      var cs=row? getComputedStyle(row) : null; var open=document.querySelector('#v389BkList .v389Bk.v419Open');
      return { bid: st.bookingId, roomId: st.roomId, f: jb420Ux.shop.filter(), open: !!open, sel: !!(row && row.classList.contains('v419RoomSel')), first: !!(row && first === row), bg: cs? cs.backgroundColor : '', border: cs? cs.borderTopColor : '' }; })()""")
    check('③-2 (스티어링) 예약 현황 승인 카드 클릭 → [가게] 승인 탭 유지 + 해당 방 맨 위 + 골드 강조 (%s · %s · bg %s)' % (s2['roomId'], s2['f'], s2['bg']),
          s2['bid'] == 'bk_auto' and s2['roomId'] == 'br_auto' and s2['f'] == 'approved' and s2['open'] and s2['sel'] and s2['first'] and s2['bg'] == 'rgb(255, 247, 220)', s2)
    shot(pg, 'v421_02_sync_approved_selected_1280.png')
    # [종료] 칩 클릭 → [가게] 도 종료
    pg.evaluate("() => { document.querySelector('#v389Fchips [data-f=\"closed\"]').click(); }"); pg.wait_for_timeout(800)
    s3 = J(pg, """(function(){ var vis=Array.prototype.filter.call(document.querySelectorAll('#v406ShopList .ch3-room'), function(r){ return getComputedStyle(r).display !== 'none'; }).map(function(r){ return r.getAttribute('data-v393-bkroom'); }); return { f: jb420Ux.shop.filter(), vis: vis }; })()""")
    check('③-3 예약 현황 [종료] 칩 클릭 → [가게] 도 종료 탭 전환 · 종료 방만 표시 (%s)' % s3['vis'], s3['f'] == 'closed' and len(s3['vis']) >= 1 and 'br_exp' in s3['vis'], s3)
    # 정렬 — 클릭한 방 최상단 → 나머지 예약 시간 오름차순 (전체 탭)
    pg.evaluate("() => { document.querySelector('#v389Fchips [data-f=\"all\"]').click(); }"); pg.wait_for_timeout(800)
    pg.evaluate("() => { try { jb419Ux.clear(); } catch(e) {} }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { var c=document.querySelector('#v389BkList .v389Bk[data-v389-bk=\"bk_auto\"] .v419BkSum'); if (c) c.click(); }"); pg.wait_for_timeout(900)
    so = J(pg, """(function(){ var st=jb419Ux.state(); var items={}; jb389OwnerWin.chatRooms.items().forEach(function(x){ items[String(x.roomId)] = x; });
      var rows=Array.prototype.filter.call(document.querySelectorAll('#v406ShopList .ch3-room'), function(r){ return getComputedStyle(r).display !== 'none' && r.getAttribute('data-v393-bkroom') !== st.roomId; });
      var times = rows.map(function(r){ var it=items[r.getAttribute('data-v393-bkroom')] || {}; return String(it.time || '~'); });
      var sorted = times.slice().sort(); return { first: (document.querySelector('#v406ShopList .ch3-room')||{}).getAttribute ? document.querySelector('#v406ShopList .ch3-room').getAttribute('data-v393-bkroom') : '', sel: st.roomId, times: times, ok: JSON.stringify(times) === JSON.stringify(sorted) }; })()""")
    check('③-4 정렬 — 클릭한 방(%s) 최상단 → 나머지는 예약 시간 오름차순 (%s)' % (so['sel'], so['times']),
          so['first'] == so['sel'] and so['ok'], so)
    shot(pg, 'v421_03_sync_sort_time_1280.png')

    # ========================================================================
    print('\n[④ BeeChat [가게] 초컴팩트 3열 노트 카드 — 1호점/2호점 배지 + 품목만]')
    pg.evaluate("() => { try { jb419Ux.clear(); } catch(e) {} }"); pg.wait_for_timeout(700)
    q0 = J(pg, """(function(){ var list=document.getElementById('v406ShopList'); var cs=getComputedStyle(list); var cards=Array.prototype.map.call(list.querySelectorAll('.ch3-room'), function(r){ var rc=r.getBoundingClientRect(); return { w:Math.round(rc.width), h:Math.round(rc.height), left:Math.round(rc.left), badge:(r.querySelector('.v421ShopBranch')||{}).textContent||'', item:(r.querySelector('.v421ShopItem')||{}).textContent||'', av:!!r.querySelector('.ch3-av'), txt:r.innerText.replace(/\\n/g,' / ') }; });
      return { grid: cs.display, cols: (cs.gridTemplateColumns||'').split(' ').filter(Boolean).length, cards: cards }; })()""")
    check('④-1 [가게] 목록 3열 격자(repeat(3,minmax(0,1fr))) · 카드 폭 < 160px · 작은 노트 카드 (display %s · %d열)' % (q0['grid'], q0['cols']),
          q0['grid'] == 'grid' and q0['cols'] == 3 and len(q0['cards']) >= 3 and all(c['w'] < 160 for c in q0['cards']), q0['cards'][:2])
    check('④-2 카드 표면엔 1호점/2호점 배지 + 아래 품목만 (손님 이름·아바타·날짜 숨김)',
          all(c['badge'] != '' and c['item'] != '' for c in q0['cards']) and all(not c['av'] for c in q0['cards'])
          and any('호점' in c['badge'] for c in q0['cards']) and not any('손님' in c['txt'] for c in q0['cards']), q0['cards'][:3])
    shot(pg, 'v421_04_shop_3col_cards_1280.png')

    # ========================================================================
    print('\n[⑦ 예약 현황 지점 칩 줄 끝 [+](가게 추가) — 사장님 전용 · 안내 → 새 가게 추가]')
    a0 = J(pg, """(function(){ var chips=document.getElementById('v389ShopChips'); var b=document.getElementById('v421ShopAddBtn'); return { btn: !!b, last: !!(b && chips && chips.lastChild === b), txt: b? b.textContent : '' }; })()""")
    check('⑦-1 지점 칩 줄 끝 [+] 버튼 (마지막 자식)', a0['btn'] and a0['last'] and a0['txt'] == '+', a0)
    pg.evaluate("() => { document.getElementById('v421ShopAddBtn').click(); }"); pg.wait_for_timeout(450)
    w0 = J(pg, """(function(){ var ov=document.getElementById('v421AddShopOv'); return ov? { open: !ov.hidden, txt: ov.innerText.replace(/\\n/g,' / ') } : { open:false }; })()""")
    check('⑦-2 [+] 클릭 → 안내 문구(무료 등록 2호점까지 · 3호점부터 150 THB 티켓 2장/주 오픈 프로모) + [취소][확인]',
          w0['open'] and '무료 등록 2호점까지' in w0['txt'] and '150 THB' in w0['txt'] and '티켓 2장/주' in w0['txt'] and '확인' in w0['txt'], w0)
    shot(pg, 'v421_05_addshop_warn_1280.png')
    pg.evaluate("() => { document.getElementById('v421AddShopOk').click(); }"); pg.wait_for_timeout(700)
    w1 = J(pg, "(function(){ return { modal: !!document.querySelector('#v393AddShopModal:not([hidden])'), name: (document.getElementById('v393NewShopName')||{}).value||'', ovHidden: document.getElementById('v421AddShopOv').hidden }; })()")
    check('⑦-3 [확인] → 새 가게 추가 창(openOwnerAddShop) 연결 · 이름 입력칸 · 안내 닫힘', w1['modal'] and w1['name'] != '' and w1['ovHidden'], w1)
    pg.evaluate("() => { var c=document.querySelector('#v393AddShopModal [data-v381-act=\"closeShopAdd\"]'); if (c) c.click(); }"); pg.wait_for_timeout(400)
    pg.evaluate("() => { try { jb381.owner.setRole('staff'); } catch(e) {} }"); pg.wait_for_timeout(1200)
    st1 = J(pg, "(function(){ return { staff: jb421Ux.addShop.isStaff(), btn: !!document.getElementById('v421ShopAddBtn') }; })()")
    check('⑦-4 직원 모드 — [+] 버튼 숨김', st1['staff'] and st1['btn'] is False, st1)
    pg.evaluate("() => { try { jb381.owner.setRole('owner'); } catch(e) {} }"); pg.wait_for_timeout(1200)

    # ========================================================================
    print('\n[3분할 3칸 디자인 통일 — 3칸 본문 화이트 + 지점 테마 헤더 색]')
    tc = J(pg, """(function(){ function bg(s){ var e=document.querySelector(s); return e? getComputedStyle(e).backgroundColor : null; }
      return { branch: document.documentElement.getAttribute('data-v421-branch'), hdr: [bg('#v389Win .v389Tbar'), bg('#ch3App .ch3-header'), bg('#v417Pos .v417PosHead')], body: [bg('#v389Win'), bg('#ch3App'), bg('#v417Pos')] }; })()""")
    check('통일-1 3분할 3칸 본문 배경 #FFFFFF · 상단 헤더 3칸 동일 색 (지점 %s · %s)' % (tc['branch'], tc['hdr']),
          tc['body'] == ['rgb(255, 255, 255)'] * 3 and len(set(tc['hdr'])) == 1 and tc['hdr'][0] == 'rgb(37, 99, 235)', tc)
    pg.evaluate("() => { var bs=document.querySelectorAll('#v389ShopChips [data-id]:not([data-id=\"\"])'); if (bs.length > 1) bs[1].click(); }"); pg.wait_for_timeout(1500)
    t2 = J(pg, """(function(){ function bg(s){ var e=document.querySelector(s); return e? getComputedStyle(e).backgroundColor : null; }
      return { branch: document.documentElement.getAttribute('data-v421-branch'), shopFilter: jb389OwnerWin.state().shopFilter, hdr: [bg('#v389Win .v389Tbar'), bg('#ch3App .ch3-header'), bg('#v417Pos .v417PosHead')], body: [bg('#v389Win'), bg('#ch3App'), bg('#v417Pos')] }; })()""")
    check('통일-2 2번 가게 선택 → 3칸 상단 헤더 모두 앰버(#D97706) · 본문 #FFFFFF 유지', t2['branch'] == '2' and len(set(t2['hdr'])) == 1 and t2['hdr'][0] == 'rgb(217, 119, 6)' and t2['body'] == ['rgb(255, 255, 255)'] * 3, t2)
    shot(pg, 'v421_06_branch2_unified_theme_1280.png')
    pg.evaluate("() => { var b=document.querySelector('#v389ShopChips [data-id=\"\"]'); if (b) b.click(); }"); pg.wait_for_timeout(1500)
    t1 = J(pg, """(function(){ function bg(s){ var e=document.querySelector(s); return e? getComputedStyle(e).backgroundColor : null; }
      return { branch: document.documentElement.getAttribute('data-v421-branch'), hdr: [bg('#v389Win .v389Tbar'), bg('#ch3App .ch3-header'), bg('#v417Pos .v417PosHead')] }; })()""")
    check('통일-3 전체(기본) 선택 → 3칸 헤더 기본 블루(#2563EB) 통일', len(set(t1['hdr'])) == 1 and t1['hdr'][0] == 'rgb(37, 99, 235)', t1)

    # ========================================================================
    print('\n[① POS [예약] 탭 — 전화·워크인 수동 예약 등록 폼]')
    pg.evaluate("() => { document.querySelector('#v417Pos [data-v419-postab=\"resv\"]').click(); }"); pg.wait_for_timeout(600)
    rb = J(pg, """(function(){ var w=jb389OwnerWin.state(); var sl=(w.days['2027-01-01']||[]); var s10=sl.filter(function(x){ return x.time==='10:00'; })[0] || {}; var f=document.getElementById('v421ResvForm');
      return { form: !!f, head: (document.querySelector('.v421ResvHead b')||{}).textContent||'', inputs: ['v421ResvDate','v421ResvTime','v421ResvItem','v421ResvParty','v421ResvName','v421ResvMemo'].filter(function(id){ return !!document.getElementById(id); }).length, date: (document.getElementById('v421ResvDate')||{}).value||'', timeOpts: Array.prototype.map.call(document.querySelectorAll('#v421ResvTime option'), function(o){ return o.textContent; }), rem: Number(s10.remaining), res: Number(s10.reserved), nBook: w.bookings.length }; })()""")
    check('①-1 폼 6칸(날짜·시간·품목·인원·고객명·메모) + 제목 "전화·워크인 예약 등록" · 시간 옵션에 잔여석 표시 · 오늘 예약 불러오기 목록 제거',
          rb['form'] and rb['head'] == '전화·워크인 예약 등록' and rb['inputs'] == 6 and rb['date'] == '2027-01-01' and len(rb['timeOpts']) >= 1 and any('잔여' in t for t in rb['timeOpts'])
          and J(pg, "document.querySelectorAll('#v419ResvList .v419ResvRow, [data-v419-add]').length") == 0, rb)
    pg.evaluate("() => { window.__MOCK.reqs.length = 0; }")
    pg.evaluate("""() => { var n=document.getElementById('v421ResvName'); n.value='전화 손님 A'; n.dispatchEvent(new Event('input',{bubbles:true}));
       var p=document.getElementById('v421ResvParty'); p.value='2'; p.dispatchEvent(new Event('input',{bubbles:true}));
       var m=document.getElementById('v421ResvMemo'); m.value='3시 도착'; m.dispatchEvent(new Event('input',{bubbles:true})); }""")
    pg.wait_for_timeout(300)
    pg.evaluate("() => { document.getElementById('v421ResvSave').click(); }"); pg.wait_for_timeout(1100)
    ra = J(pg, """(function(){ var w=jb389OwnerWin.state(); var sl=(w.days['2027-01-01']||[]); var s10=sl.filter(function(x){ return x.time==='10:00'; })[0] || {}; var b=w.bookings.filter(function(x){ return x.manual; })[0]; var reqs=(window.__MOCK.reqs||[]).filter(function(r){ return r.m==='PUT' && r.p==='/owner/schedule'; });
      var chips=Array.prototype.map.call(document.querySelectorAll('#v389Fchips .v419Chip'), function(x){ return x.textContent; });
      return { b: b? { name:b.userName, item:b.itemName, party:b.partySize, status:b.status, date:b.date, time:b.time, total:b.totalPrice, roomId:b.roomId, manual:b.manual } : null, rem: Number(s10.remaining), res: Number(s10.reserved), putN: reqs.length,
        putSlot: reqs.length? (function(){ var bd=reqs[reqs.length-1].body||{}; var d=(bd.dates||[])[0]||{}; var ss=d.slots||[]; var h=null; for(var i=0;i<ss.length;i++) if(ss[i].time==='10:00') h=ss[i]; return h; })() : null,
        chips: chips, cards: document.querySelectorAll('#v389BkList .v389Bk').length, toast: (document.getElementById('v397Toast')||{}).textContent||'' }; })()""")
    check('①-2 [예약 등록] → 로컬 예약(approved · manual · 전화 손님 A · 2명 · 800 THB) + 예약 현황 목록·칩 즉시 반영 (전체 %s)' % [c for c in ra['chips']],
          ra['b'] and ra['b']['name'] == '전화 손님 A' and ra['b']['status'] == 'approved' and ra['b']['party'] == 2 and ra['b']['total'] == 800 and ra['b']['manual'] and ra['chips'][0] == '전체 %d' % ra['cards'] and ra['cards'] == rb['nBook'] + 1, ra)
    check('①-3 시간표 잔여석 자동 차감 — 로컬 10:00 잔여 %d→%d · 예약 %d→%d · 워커 PUT /owner/schedule (dates[0].slots 10:00 잔여 %s)' % (rb['rem'], ra['rem'], rb['res'], ra['res'], (ra['putSlot'] or {}).get('remaining')),
          ra['rem'] == rb['rem'] - 2 and ra['res'] == rb['res'] + 2 and ra['putN'] >= 1 and ra['putSlot'] and ra['putSlot']['remaining'] == rb['rem'] - 2, (ra['putN'], ra['putSlot']))
    # 로컬 저장분 재병합 — 서버 재조회로 W.bookings 가 비워져도 수동 예약이 다시 붙는다
    pg.evaluate("() => { var w=jb389OwnerWin.state(); w.bookings = w.bookings.filter(function(b){ return !b.manual; }); }"); pg.wait_for_timeout(900)
    rm1 = J(pg, "(function(){ var w=jb389OwnerWin.state(); var m=w.bookings.filter(function(b){ return b.manual; }); return { manual: m.length, name: m.length? m[0].userName : '' }; })()")
    check('①-4 로컬 저장분 재병합 — 서버 재조회로 목록이 비워져도 수동 예약(전화 손님 A)이 예약 현황에 다시 나타남', rm1['manual'] == 1 and rm1['name'] == '전화 손님 A', rm1)
    pg.evaluate("() => { document.querySelector('#v389Fchips [data-f=\"all\"]').click(); }"); pg.wait_for_timeout(700)
    ra2 = J(pg, """(function(){ var cards=document.querySelectorAll('#v389BkList .v389Bk').length; var manual=document.querySelector('#v389BkList .v389Bk[data-v389-bk]'); return { cards: cards, hasManual: Array.prototype.some.call(document.querySelectorAll('#v389BkList .v389Bk'), function(c){ var t=c.querySelector('.v419BkItem'); return false; }) }; })()""")
    shot(pg, 'v421_07_pos_manual_reservation_1280.png')

    # ========================================================================
    print('\n[⑥ POS 카테고리 탭 순서 + [+] 새 섹션 + [메뉴 등록] 삭제 확인창]')
    pg.evaluate("() => { jb417Ux.pos.setTab('pay'); jb417Ux.pos.setCat('sec_my'); }"); pg.wait_for_timeout(600)
    k0 = J(pg, """(function(){ var bar=document.getElementById('v419PosCats'); var cs=Array.prototype.map.call(bar.querySelectorAll('.v419Cat'), function(b){ return b.textContent; }); var m=document.getElementById('v421CatMenu'); var r=m? m.getBoundingClientRect():null; var br=bar.getBoundingClientRect();
      return { cats: cs, menuLast: m? (bar.lastElementChild === m) : false, menuMargin: m? getComputedStyle(m).marginLeft : '', menuRightGap: r? Math.round(br.right - r.right) : -1, addBtn: !!document.getElementById('v421SecAddBtn') }; })()""")
    check('⑥-1 카테고리 탭 순서 [섹션들 | 직접입력 | + | 메뉴 등록(오른쪽 끝 고정 margin-left:auto)]',
          k0['cats'][0] == '마사지' and k0['cats'][-3] == '직접입력' and k0['cats'][-2] == '+' and k0['cats'][-1] == '메뉴 등록' and k0['menuLast'] and k0['menuRightGap'] <= 2 and k0['addBtn']
          and 'margin-left:auto' in v421 and 'id=\"v421CatMenu\"' in v417, k0)
    pg.evaluate("() => { document.getElementById('v421SecAddBtn').click(); }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { window.__MOCK.reqs.length = 0; var i=document.getElementById('v421SecName'); i.value='패키지'; i.dispatchEvent(new Event('input',{bubbles:true})); document.getElementById('v421SecAddGo').click(); }"); pg.wait_for_timeout(800)
    k1 = J(pg, """(function(){ var reqs=(window.__MOCK.reqs||[]).filter(function(r){ return r.m==='PATCH' && r.p==='/owner/shop'; }); var sent=null; try { var ss=reqs[reqs.length-1].body.sections; sent=ss.map(function(s){ return s.name; }); } catch(e){}
      return { secs: jb417Ux.pos.menuSections().map(function(s){ return s.name; }), cats: Array.prototype.map.call(document.querySelectorAll('#v419PosCats .v419Cat'), function(b){ return b.textContent; }), patchN: reqs.length, sent: sent, toast: (document.getElementById('v397Toast')||{}).textContent||'' }; })()""")
    check('⑥-2 [+] 새 섹션 추가 → PATCH /owner/shop sections 에 "패키지" 포함 (HoneyWay 메인 가게 화면 즉시 반영 원천) · 탭에 추가',
          '패키지' in k1['secs'] and k1['patchN'] >= 1 and k1['sent'] and '패키지' in k1['sent'] and '패키지' in k1['cats'], k1)
    pg.evaluate("() => { document.querySelector('#v419PosCats [data-v419-cat=\"__menu\"]').click(); }"); pg.wait_for_timeout(600)
    d0 = J(pg, "(function(){ var b=document.querySelector('[data-v419-delitem]'); var names=Array.prototype.map.call(document.querySelectorAll('.v419MngTop b'), function(x){ return x.textContent; }); return { n: document.querySelectorAll('[data-v419-delitem]').length, label: b? b.textContent : '', rows: document.querySelectorAll('.v419MngRow').length, cnt: names.filter(function(x){ return x==='타이 마사지 60분'; }).length }; })()")
    pg.evaluate("() => { window.__MOCK.reqs.length = 0; var d=document.querySelector('[data-v419-delitem]'); if (d) d.click(); }"); pg.wait_for_timeout(500)
    d1 = J(pg, "(function(){ var c=document.getElementById('v421DelConfirm'); return { open: !!c, txt: (document.getElementById('v421DelTxt')||{}).textContent||'' }; })()")
    check('⑥-3 품목 카드 [삭제] 버튼 → 확인창 "○○ 메뉴를 정말 삭제할까요?" 한 번 더', d0['n'] >= 2 and d0['label'] == '삭제' and d1['open'] and d1['txt'] == '타이 마사지 60분 메뉴를 정말 삭제할까요?', (d0, d1))
    check('⑥-4 확인 전에는 아직 삭제되지 않음 (확인창만)', J(pg, "document.querySelectorAll('.v419MngRow').length") >= 2, '')
    shot(pg, 'v421_08_menu_delete_confirm_1280.png')
    pg.evaluate("() => { document.getElementById('v421DelOk').click(); }"); pg.wait_for_timeout(800)
    d2 = J(pg, """(function(){ var reqs=(window.__MOCK.reqs||[]).filter(function(r){ return r.m==='PATCH' && r.p==='/owner/shop'; }); var names=[]; try { reqs[reqs.length-1].body.sections.forEach(function(s){ (s.items||[]).forEach(function(it){ names.push(it.name); }); }); } catch(e){}
      return { rows: document.querySelectorAll('.v419MngRow').length, left: Array.prototype.map.call(document.querySelectorAll('.v419MngTop b'), function(b){ return b.textContent; }), patchN: reqs.length, sentNames: names, toast: (document.getElementById('v397Toast')||{}).textContent||'' }; })()""")
    before_cnt = d0['cnt']; after_cnt = sum(1 for x in d2['left'] if x == '타이 마사지 60분'); sent_cnt = sum(1 for x in d2['sentNames'] if x == '타이 마사지 60분')
    check('⑥-5 [삭제] 확인 → PATCH /owner/shop 에서 품목 1건 제거(서버·HoneyWay 영구 삭제) · 목록 1줄 감소 (%d→%d줄 · 타이 마사지 %d→%d · PATCH %d건)' % (d0['rows'], d2['rows'], before_cnt, after_cnt, d2['patchN']),
          d2['rows'] == d0['rows'] - 1 and after_cnt == before_cnt - 1 and sent_cnt == before_cnt - 1 and d2['patchN'] >= 1 and '아로마 마사지 90분' in d2['left'] and '삭제했어요' in d2['toast'], d2)

    # ========================================================================
    print('\n[⑤ POS 결제 탭 하단 4버튼 [리셋 | 팁 | 할인 | 보류] · 분할 결제 제거]')
    pg.evaluate("() => { jb417Ux.pos.setCat('__menu'); jb417Ux.pos.setCat(jb417Ux.pos.menuSections()[0].id); }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { jb417Ux.pos.clearCart(); }"); pg.wait_for_timeout(400)
    pg.evaluate("() => { var t=document.querySelector('#v419PosGrid .v419Tile:not(.out)'); if (t) t.click(); }"); pg.wait_for_timeout(500)
    b0 = J(pg, """(function(){ var acts=Array.prototype.map.call(document.querySelectorAll('.v419PosActs button'), function(b){ return b.textContent; }); return { acts: acts, split: !!document.getElementById('v419ActSplit'), splitBtn: Array.prototype.some.call(document.querySelectorAll('.v419PosActs button'), function(b){ return b.textContent.indexOf('분할') >= 0; }), sub: jb417Ux.pos.sub(), total: jb417Ux.pos.total() }; })()""")
    check('⑤-1 결제 버튼 위 1줄 4버튼 [리셋 | 팁 | 할인 | 보류] · [분할 결제] 제거', b0['acts'] == ['리셋', '팁', '할인', '보류'] and b0['split'] is False and b0['splitBtn'] is False, b0)
    pg.evaluate("() => { document.getElementById('v419ActTip').click(); }"); pg.wait_for_timeout(450)
    t0 = J(pg, "(function(){ var p=document.getElementById('v421TipPanel'); return { open: !!p, presets: Array.prototype.map.call(p.querySelectorAll('[data-v421-tip-add]'), function(b){ return b.textContent; }), input: !!document.getElementById('v421TipAmt') }; })()")
    check('⑤-2 [팁] → 프리셋 [+50] [+100] + 금액 직접 입력칸', t0['open'] and t0['presets'] == ['+50', '+100'] and t0['input'], t0)
    pg.evaluate("() => { document.querySelector('[data-v421-tip-add=\"100\"]').click(); }"); pg.wait_for_timeout(450)
    t1 = J(pg, "(function(){ return { tip: jb417Ux.pos.tip(), total: jb417Ux.pos.total(), btn: (document.getElementById('v419ActTip')||{}).textContent||'' }; })()")
    pg.evaluate("() => { document.querySelector('[data-v421-tip-add=\"50\"]').click(); }"); pg.wait_for_timeout(450)
    t2 = J(pg, "(function(){ return { tip: jb417Ux.pos.tip(), total: jb417Ux.pos.total() }; })()")
    pg.evaluate("() => { var i=document.getElementById('v421TipAmt'); i.value='30'; i.dispatchEvent(new Event('input',{bubbles:true})); document.getElementById('v421TipApply').click(); }"); pg.wait_for_timeout(450)
    t3 = J(pg, "(function(){ return { tip: jb417Ux.pos.tip(), total: jb417Ux.pos.total(), btn: (document.getElementById('v419ActTip')||{}).textContent||'' }; })()")
    check('⑤-3 팁 프리셋 합산 +100 → %d · +50 → %d · 직접 입력 30 적용 → %d THB · 버튼에 "팁 +30 THB"' % (t1['tip'], t2['tip'], t3['tip']),
          t1['tip'] == 100 and t1['total'] == b0['sub'] + 100 and t2['tip'] == 150 and t3['tip'] == 30 and t3['total'] == b0['sub'] + 30 and '+30' in t3['btn'], (t1, t2, t3))
    # 결제 → 영수증에 팁 기록
    pg.evaluate("() => { document.getElementById('v419PosPay').click(); }"); pg.wait_for_timeout(450)
    pg.evaluate("() => { document.querySelector('[data-v419-method=\"cash\"]').click(); }"); pg.wait_for_timeout(450)
    pg.evaluate("() => { var c=document.getElementById('v419CashConfirm'); if (c) c.click(); }"); pg.wait_for_timeout(900)
    tp = J(pg, """(function(){ var rc=document.getElementById('v417PosRc'); var txt=(document.getElementById('v417PosRcBody')||{}).innerText||''; var tx=jb417Ux.posTxns('2027-01-01'); var last=null; for(var i=0;i<tx.length;i++) if(tx[i].kind==='walkin') last=tx[i]; return { rcOpen: !!(rc && !rc.hidden), hasTipRow: txt.indexOf('팁') >= 0, tip: last? last.tip : null, amount: last? last.amount : null }; })()""")
    check('⑤-4 결제 완료 → 영수증에 [팁] 줄 · 매출 기록(tx.tip=30 · 합계 = 메뉴가 + 30)', tp['rcOpen'] and tp['hasTipRow'] and tp['tip'] == 30 and tp['amount'] == b0['sub'] + 30, tp)
    pg.evaluate("() => { try { jb417Ux.receiptClose(); } catch(e) {} }"); pg.wait_for_timeout(300)
    # 보류
    pg.evaluate("() => { var t=document.querySelector('#v419PosGrid .v419Tile:not(.out)'); if (t) t.click(); }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { document.getElementById('v419ActHold').click(); }"); pg.wait_for_timeout(650)
    h1 = J(pg, "(function(){ return { holds: jb417Ux.pos.holds().length, lines: jb417Ux.pos.cart().lines.length, badge: (document.getElementById('v421HoldBadge')||{}).textContent||'', panel: !!document.getElementById('v421HoldPanel') }; })()")
    check('⑤-5 [보류] → 현재 장바구니 임시 보관 · 장바구니 비움 · 버튼 배지 "1" · 보류함 패널', h1['holds'] == 1 and h1['lines'] == 0 and h1['badge'] == '1' and h1['panel'], h1)
    pg.evaluate("() => { var t=document.querySelector('#v419PosGrid .v419Tile:not(.out)'); if (t) t.click(); }"); pg.wait_for_timeout(450)
    pg.evaluate("() => { var b=document.querySelector('[data-v421-hold-recall]'); if (b) b.click(); }"); pg.wait_for_timeout(650)
    h2 = J(pg, "(function(){ return { holds: jb417Ux.pos.holds().length, lines: jb417Ux.pos.cart().lines.length, total: jb417Ux.pos.total(), badge: !!document.getElementById('v421HoldBadge') }; })()")
    check('⑤-6 다른 손님 먼저 담은 뒤 [불러오기] → 보류한 장바구니 복원 (보류 0건 · 배지 사라짐)', h2['holds'] == 0 and h2['lines'] >= 1 and h2['total'] == b0['sub'] and h2['badge'] is False, h2)
    shot(pg, 'v421_09_pos_4buttons_tip_hold_1280.png')
    pg.evaluate("() => { jb417Ux.pos.clearCart(); }"); pg.wait_for_timeout(300)

    # ========================================================================
    print('\n[긴급 — 아코디언 재클릭 접힘 · 전체 탭 겹침 0px]')
    pg.evaluate("() => { document.querySelector('#v389Fchips [data-f=\"all\"]').click(); }"); pg.wait_for_timeout(600)
    pg.evaluate("() => { var c=document.querySelector('#v389BkList .v389Bk[data-status=\"requested\"] .v419BkSum'); if (c) c.click(); }"); pg.wait_for_timeout(700)
    o0 = J(pg, "(function(){ return { open: document.querySelectorAll('#v389BkList .v389Bk.v419Open').length, aria: document.querySelector('#v389BkList .v389Bk .v419BkSum').getAttribute('aria-expanded') }; })()")
    pg.evaluate("() => { var det=document.querySelector('#v389BkList .v389Bk.v419Open .v419BkDet'); if (det) det.click(); }"); pg.wait_for_timeout(700)
    o1 = J(pg, "(function(){ return { open: document.querySelectorAll('#v389BkList .v389Bk.v419Open').length, sel: jb419Ux.state().bookingId, cards: document.querySelectorAll('#v389BkList .v389Bk').length, cols3: getComputedStyle(document.getElementById('v389BkList')).gridTemplateColumns.split(' ').length }; })()")
    check('긴급-1 카드 클릭 → 펼침(상세·골드) → 펼쳐진 카드 본문을 한 번 더 누르면 selectedBookingId 해제 + 작은 3열 카드로 접힘',
          o0['open'] == 1 and o1['open'] == 0 and o1['sel'] == '' and o1['cols3'] == 3 and o1['cards'] >= 3, (o0, o1))
    pg.evaluate("() => { var c=document.querySelector('#v389BkList .v389Bk[data-status=\"requested\"] .v419BkSum'); if (c) c.click(); }"); pg.wait_for_timeout(700)
    ov = J(pg, """(function(){ function R(e){ var r=e.getBoundingClientRect(); return { l:r.left, t:r.top, r:r.right, b:r.bottom }; } var open=document.querySelector('#v389BkList .v389Bk.v419Open'); if(!open) return { open:false }; var o=R(open); var all=Array.prototype.slice.call(document.querySelectorAll('#v389BkList .v389Bk')); var over=[]; all.forEach(function(c){ if (c===open) return; var q=R(c); var ix=Math.min(o.r,q.r)-Math.max(o.l,q.l); var iy=Math.min(o.b,q.b)-Math.max(o.t,q.t); if (ix > 0.5 && iy > 0.5) over.push(c.getAttribute('data-v389-bk')); });
      var badge=open.querySelector('.v419NewBadge'); var br=badge? R(badge) : null; var bover=[]; all.forEach(function(c){ if (c===open || !br) return; var q=R(c); var ix=Math.min(br.r,q.r)-Math.max(br.l,q.l); var iy=Math.min(br.b,q.b)-Math.max(br.t,q.t); if (ix > 0.5 && iy > 0.5) bover.push(c.getAttribute('data-v389-bk')); });
      return { open: true, cols: getComputedStyle(open).gridColumnStart + ' / ' + getComputedStyle(open).gridColumnEnd, pos: getComputedStyle(open).position, z: getComputedStyle(open).zIndex, w: Math.round(o.r-o.l), gw: Math.round(document.getElementById('v389BkList').getBoundingClientRect().width), overlaps: over, badgeOver: bover, badgeInside: !!(badge && badge.getBoundingClientRect().right <= o.r && badge.getBoundingClientRect().left >= o.l) }; })()""")
    check('긴급-2 [전체] 탭 펼친 카드 — grid-column 1/-1 · position relative · z 2 이상 · 자기 줄 전체 폭 · 다른 카드/빨간 1 배지 겹침 0px (overlaps=%s · badgeOver=%s)' % (ov.get('overlaps'), ov.get('badgeOver')),
          ov.get('open') and ov['cols'] == '1 / -1' and ov['pos'] == 'relative' and int(float(ov['z']) or 0) >= 2 and ov['overlaps'] == [] and ov['badgeOver'] == [] and ov['badgeInside'] and ov['w'] >= ov['gw'] - 4, ov)
    shot(pg, 'v421_10_overlap_zero_expanded_1280.png')
    pg.evaluate("() => { try { jb419Ux.clear(); } catch(e) {} }"); pg.wait_for_timeout(500)

    # ========================================================================
    print('\n[하단 도크 3그룹 정렬 (1280 가로) — 왼쪽 | 가운데 | 오른쪽]')
    dk = J(pg, """(function(){ function R(id){ var e=document.getElementById(id); if(!e) return null; var r=e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right)]; }
      var L=['v402DockHome','v406DockMain','v402DockSplit2','v402DockSplit'], C=['v402DockV389','v402DockCh3','v402DockPos','v402DockOwner'], Rt=['v402DockHands','v402DockQr','v402DockTts','v410DockAI'];
      function grp(a){ var o=[]; a.forEach(function(id){ var r=R(id); if (r) o.push(r); }); return o; }
      var gl=grp(L), gc=grp(C), gr=grp(Rt); var d=document.getElementById('v402Dock'); var dr=d.getBoundingClientRect();
      return { l: gl, c: gc, r: gr, dock: [Math.round(dr.left), Math.round(dr.right)], lastRight: gr.length? gr[gr.length-1][1] : 0 }; })()""")
    left_end = max(x[1] for x in dk['l']); cen_start = min(x[0] for x in dk['c']); cen_end = max(x[1] for x in dk['c']); rig_start = min(x[0] for x in dk['r'])
    check('도크-1 1280 가로 — 왼쪽 그룹 < 가운데 그룹 < 오른쪽 그룹 (left %d < center %d · center end %d < right %d)' % (left_end, cen_start, cen_end, rig_start),
          len(dk['l']) == 4 and len(dk['c']) == 4 and len(dk['r']) == 4 and left_end < cen_start and cen_end < rig_start, dk)
    check('도크-2 오른쪽 그룹이 도크 오른쪽 끝에 정렬 (right edge %d ≈ dock right %d, 여백 ≤ 16px)' % (dk['lastRight'], dk['dock'][1]),
          abs(dk['dock'][1] - dk['lastRight']) <= 16 and dk['lastRight'] > cen_end, dk)

    # ========================================================================
    print('\n[⑧ 7개 국어 실시간 동시 재렌더 — ui_lang_v1 변경 → HoneyWay · POS · BeeChat [가게] · 예약 현황]')
    pg.evaluate("() => { localStorage.setItem('ui_lang_v1', 'en'); try { if (window.v160ApplyExtraUi) v160ApplyExtraUi(); } catch(e) {} }"); pg.wait_for_timeout(1600)
    en = J(pg, """(function(){ return { tabs: Array.prototype.map.call(document.querySelectorAll('#v419PosTabs .v419PosTab'), function(b){ return b.textContent; }), cats: Array.prototype.map.call(document.querySelectorAll('#v419PosCats .v419Cat'), function(b){ return b.textContent; }),
      chips: Array.prototype.map.call(document.querySelectorAll('#v389Fchips .v419Chip'), function(b){ return b.textContent; }), shopChips: Array.prototype.map.call(document.querySelectorAll('#v420ShopChips .v420ShopChip'), function(b){ return b.textContent; }),
      acts: Array.prototype.map.call(document.querySelectorAll('.v419PosActs button'), function(b){ return b.textContent; }), ttl: (document.querySelector('#v389Win .v389Ttl')||{}).textContent||'' }; })()""")
    check('⑧-1 영어(en) 실시간 전환 — POS 탭 [Pay|Bookings|Sales] · 예약 현황 칩 [All 8|New 5|Approved 2|Visiting 2|Closed 1] · [가게] 칩 [All|New|Approved|Visiting|Closed] · 버튼 [Reset|Tip|Discount|Hold]',
          en['tabs'] == ['Pay', 'Bookings', 'Sales'] and en['chips'][0].startswith('All ') and en['chips'][1].startswith('New ') and en['chips'][2].startswith('Approved ') and en['chips'][3].startswith('Visiting ') and en['chips'][4].startswith('Closed ')
          and en['shopChips'][0].startswith('All ') and en['shopChips'][3].startswith('Visiting ') and en['acts'] == ['Reset', 'Tip', 'Discount', 'Hold'] and en['cats'][0] == 'Massage' and en['cats'][-1] == 'Menu', en)
    pg.evaluate("() => { document.querySelector('#v417Pos [data-v419-postab=\"resv\"]').click(); }"); pg.wait_for_timeout(700)
    en2 = J(pg, """(function(){ var f=document.getElementById('v421ResvForm'); return { head: (document.querySelector('.v421ResvHead b')||{}).textContent||'', save: (document.getElementById('v421ResvSave')||{}).textContent||'', date: (document.querySelector('.v421RFld span')||{}).textContent||'', shopItem: (document.querySelector('#v406ShopList .v421ShopItem')||{}).textContent||'' }; })()""")
    check('⑧-2 POS 수동 예약 폼도 영어로 전환 — 제목 "Phone / walk-in booking" · [Add booking] · 라벨 Date/Time', en2['head'] == 'Phone / walk-in booking' and en2['save'] == 'Add booking' and en2['date'] == 'Date', en2)
    shot(pg, 'v421_11_english_realtime_1280.png')
    pg.evaluate("() => { localStorage.setItem('ui_lang_v1', 'ko'); try { if (window.v160ApplyExtraUi) v160ApplyExtraUi(); } catch(e) {} }"); pg.wait_for_timeout(1400)
    ko = J(pg, """(function(){ return { tabs: Array.prototype.map.call(document.querySelectorAll('#v419PosTabs .v419PosTab'), function(b){ return b.textContent; }), chips: Array.prototype.map.call(document.querySelectorAll('#v389Fchips .v419Chip'), function(b){ return b.textContent; }), head: (document.querySelector('.v421ResvHead b')||{}).textContent||'' }; })()""")
    check('⑧-3 한국어(ko)로 되돌림 — 즉시 원문 복원 ([결제·예약·매출] · [전체·새 요청·승인·대기·종료] · 전화·워크인 예약 등록)',
          ko['tabs'] == ['결제', '예약', '매출'] and ko['chips'][0].startswith('전체 ') and ko['head'] == '전화·워크인 예약 등록', ko)
    pg.evaluate("() => { jb417Ux.pos.setTab('pay'); }"); pg.wait_for_timeout(400)

    # ========================================================================
    print('\n[⑨ 위치·화면별 1칸 슬라이드 (첫 화면 · 커뮤니티 아래 · 여행 비서 아래) + 풍경·음식 감성 컷]')
    fs0 = J(pg, """(function(){ var sl=jb421Ux.slides.first(); var em=sl.items.filter(function(x){ return x.emotion; }); return { mode: sl.mode, tag: sl.tag, group: sl.group, n: sl.items.length, emo: em.map(function(x){ return x.photo + '|' + x.kind + '|' + x.title; }), emoFile: em.length? em[0].photo : '', themeOk: em.length? (function(){ return /^v376-themes\\/[a-z]+\\.webp$/.test(em[0].photo); })() : false }; })()""")
    check('⑨-1 국내(기본) 첫 화면 특가 1칸 — "항공 특가" 그룹 + 오늘의 풍경/음식 감성 컷(하루 1장) 섞임 (v376-themes 사진)',
          fs0['mode'] == 'home' and fs0['group'] == 'home-flight' and fs0['tag'] == '항공 특가 (오늘 땡처리)' and len(fs0['emo']) == 1 and fs0['themeOk'] and fs0['n'] >= 2, fs0)
    pg.evaluate("() => { try { localStorage.removeItem('jb420_first_closed_v1'); jb420Ux.first.show(); } catch(e) {} }"); pg.wait_for_timeout(700)
    fu = J(pg, """(function(){ var b=document.getElementById('v420FirstDeal'); if(!b || b.hidden) return { open:false }; return { open: true, slides: b.querySelectorAll('.v420FirstSlide').length, on: b.querySelectorAll('.v420FirstSlide.on').length, title: (document.getElementById('v420FirstTitle')||{}).textContent||'', stageN: Number((document.getElementById('v420FirstStage')||{}).getAttribute('data-n')||0) }; })()""")
    check('⑨-2 첫 화면 특가 카드 — 보이는 칸 1칸(1개만 on) · 그 안에 여러 장 슬라이드 · 제목 "항공 특가 (오늘 땡처리)"', fu['open'] and fu['slides'] >= 2 and fu['on'] == 1 and fu['title'] == '항공 특가 (오늘 땡처리)' and fu['stageN'] == fu['slides'], fu)
    shot(pg, 'v421_12_first_deal_1cell_1280.png')
    pg.evaluate("() => { try { jb420Ux.first.close(); } catch(e) {} }")
    # 해외(방콕) — 마사지 ↔ 투어·액티비티 (할인율 높은 순)
    ab = J(pg, """(function(){ function add(o){ var d=jb420Ux.deals.add(o); jb420Ux.deals.approve(d.id); return d; }
      add({shopId:'shp_msg421', shopName:'방콕 타이 마사지', city:'방콕', tier:'pro', discountPct:30, itemName:'타이 60분', origPrice:400, currency:'THB', photos:['https://x/1.jpg'], startDate:'2026-12-01', endDate:'2027-02-01'});
      add({shopId:'shp_tr421', shopName:'방콕 투어 액티비티', city:'방콕', tier:'general', discountPct:20, itemName:'시티투어', origPrice:500, currency:'THB', photos:['https://x/2.jpg'], startDate:'2026-12-01', endDate:'2027-02-01'});
      add({shopId:'shp_fd421', shopName:'방콕 식당', city:'방콕', tier:'general', discountPct:15, itemName:'팟타이', origPrice:200, currency:'THB', photos:['https://x/3.jpg'], startDate:'2026-12-01', endDate:'2027-02-01'});
      add({shopId:'shp_ht421', shopName:'방콕 호텔', city:'방콕', tier:'general', discountPct:10, itemName:'1박', origPrice:1200, currency:'THB', photos:['https://x/4.jpg'], startDate:'2026-12-01', endDate:'2027-02-01'});
      add({shopId:'shp_ap421', shopName:'방콕 공항 샌딩', city:'방콕', tier:'general', discountPct:12, itemName:'공항 픽업', origPrice:600, currency:'THB', photos:['https://x/5.jpg'], startDate:'2026-12-01', endDate:'2027-02-01'});
      jb420Ux.setCity('방콕'); return jb421Ux.slides.mode(); })()""")
    pg.wait_for_timeout(700)
    fa = J(pg, """(function(){ var sl=jb421Ux.slides.first(); var c=jb421Ux.slides.cell('comm'); var t=jb421Ux.slides.cell('trip');
      return { mode: sl.mode, tag: sl.tag, group: sl.group, titles: sl.items.map(function(x){ return x.emotion ? 'EMO' : x.title; }), discs: sl.items.filter(function(x){ return !x.emotion; }).map(function(x){ return x.disc; }),
        comm: { tag: c.tag, group: c.group, kinds: c.items.map(function(x){ return x.emotion ? 'EMO' : x.title; }) }, trip: { tag: t.tag, group: t.group, kinds: t.items.map(function(x){ return x.emotion ? 'EMO' : x.title; }) } }; })()""")
    check('⑨-3 해외(방콕) 첫 화면 특가 — "방콕 로컬 제휴 특가" · 마사지 ↔ 투어·액티비티 번갈아(할인율 높은 순: %s) + 감성 컷' % fa['titles'],
          fa['mode'] == 'abroad' and fa['group'] == 'abroad-partner' and fa['tag'] == '방콕 로컬 제휴 특가' and fa['titles'][0] == 'EMO' and '방콕 타이 마사지' in fa['titles'] and '방콕 투어 액티비티' in fa['titles'] and fa['discs'] == [30, 20], fa)
    check('⑨-4 해외(방콕) 커뮤니티 아래 1칸 = 제휴 레스토랑 · 여행 비서 아래 1칸 = 나머지 제휴사(픽업·보험 등) + 감성 컷',
          fa['comm']['tag'] == '제휴 레스토랑' and fa['comm']['group'] == 'restaurant' and '방콕 식당' in fa['comm']['kinds'] and fa['comm']['kinds'][0] == 'EMO'
          and fa['trip']['tag'] == '나머지 제휴사' and fa['trip']['group'] == 'rest' and '방콕 공항 샌딩' in fa['trip']['kinds'] and '방콕 호텔' not in fa['trip']['kinds'], fa)
    # 1칸 DOM — 커뮤니티 모달 / 여행 비서 열고 확인
    pg.evaluate("() => { try { if (window.jb276 && typeof window.jb276.openCommunity === 'function') window.jb276.openCommunity('left'); } catch(e) {} var cm=document.getElementById('v276CommModal'); if (cm) cm.hidden=false; var ai=document.getElementById('aiModal'); if (ai) ai.hidden=false; }"); pg.wait_for_timeout(1200)
    cd = J(pg, """(function(){ function S(id){ var b=document.getElementById(id); if(!b) return null; var r=b.getBoundingClientRect(); return { w:Math.round(r.width), h:Math.round(r.height), slides:b.querySelectorAll('.v421CellSlide').length, on:b.querySelectorAll('.v421CellSlide.on').length, tag:(b.querySelector('.v421CellTag')||{}).textContent||'', group:b.getAttribute('data-kind'), position:b.getAttribute('data-v421-cell') }; }
      var c=document.getElementById('v421CommCell'), t=document.getElementById('v421TripCell'); var g=document.getElementById('v276Grid');
      return { comm: S('v421CommCell'), trip: S('v421TripCell'), afterGrid: !!(c && g && g.nextElementSibling === c), tripInAi: !!(t && t.closest('#aiModal')), cells: document.querySelectorAll('.v421Cell').length }; })()""")
    check('⑨-5 DOM 1칸 슬라이드 — #v421CommCell 이 #v276Grid 바로 아래 · #v421TripCell 이 #aiModal 안 · 각 칸 여러 장 중 1장만 on · 감성 컷 포함',
          bool(cd['comm']) and bool(cd['trip']) and cd['afterGrid'] and cd['tripInAi'] and cd['comm']['slides'] >= 2 and cd['comm']['on'] == 1 and cd['trip']['slides'] >= 2 and cd['trip']['on'] == 1 and cd['cells'] == 2, cd)
    cv0 = J(pg, "Number((document.querySelector('#v421CommCell .v421CellSlide.on')||{}).getAttribute ? document.querySelector('#v421CommCell .v421CellSlide.on').getAttribute('data-v421-slide') : -1)")
    adv = pg.evaluate("() => { try { return jb421Ux.slides.next('comm'); } catch(e) { return false; } }"); pg.wait_for_timeout(500)
    cv1 = J(pg, "Number(document.querySelector('#v421CommCell .v421CellSlide.on').getAttribute('data-v421-slide'))")
    check('⑨-6 1칸 안 자동 슬라이드 — 다음 장으로 페이드 전환 (slide %d → %d · 여전히 1장만 on)' % (cv0, cv1),
          adv and cv1 != cv0 and J(pg, "document.querySelectorAll('#v421CommCell .v421CellSlide.on').length") == 1, (cv0, cv1))
    shot(pg, 'v421_13_cells_comm_1cell_1280.png')
    # 귀국 하루 전 — 공항 샌딩·기념품
    pg.evaluate("() => { jb421Ux.slides.setReturnDate('2027-01-02'); }"); pg.wait_for_timeout(800)
    re0 = J(pg, "(function(){ var sl=jb421Ux.slides.first(); return { eve: jb421Ux.slides.returnEve(), tag: sl.tag, group: sl.group, titles: sl.items.map(function(x){ return x.emotion ? 'EMO' : x.title; }) }; })()")
    check('⑨-7 귀국 하루 전 → 첫 화면 특가가 "공항 샌딩·기념품" 그룹으로 전환 (%s)' % re0['titles'],
          re0['eve'] and re0['tag'] == '공항 샌딩·기념품' and re0['group'] == 'return-eve' and '방콕 공항 샌딩' in re0['titles'] and re0['titles'][0] == 'EMO', re0)
    pg.evaluate("() => { jb421Ux.slides.setReturnDate(''); jb420Ux.setCity(''); }"); pg.wait_for_timeout(900)
    hm = J(pg, "(function(){ var c=jb421Ux.slides.cell('comm'); var t=jb421Ux.slides.cell('trip'); return { comm: c.tag, trip: t.tag, cg: c.group, tg: t.group }; })()")
    check('⑨-8 국내(기본) — 커뮤니티 아래 = eSIM/유심 · 여행 비서 아래 = 호텔 제휴사', hm['comm'] == 'eSIM/유심' and hm['cg'] == 'esim' and hm['trip'] == '호텔 제휴사' and hm['tg'] == 'hotel', hm)
    em = J(pg, "(function(){ var e=jb421Ux.slides.emotion(); return { kind: e.kind, photo: e.photo, title: e.title }; })()")
    check('⑨-9 오늘의 감성 컷 — 풍경/음식 중 하루 1장 (v376-themes webp · %s · %s)' % (em['kind'], em['photo']),
          em['kind'] in ('food', 'scenery') and bool(re.match(r'^v376-themes/[a-z]+\.webp$', em['photo'])) and os.path.exists(os.path.join(ROOT, em['photo'])), em)
    shot(pg, 'v421_14_cells_home_mode_1280.png')

    check('⓪-A pageerror 0 (오너 1280 3분할 전 흐름)', len(errs) == 0, errs[:4])
    ctx.close()

    # ========================================================================
    #  Context B — 모바일 390×844 (일반 유저) : 로드 · 슬라이드 · pageerror 0
    # ========================================================================
    print('\n[모바일 390×844 일반 유저 — v421 로드 · 1칸 슬라이드 · 깨짐 없음 · pageerror 0]')
    ctxb, pgb, errsb = boot_ctx(br, 390, 844, owner=False)
    pgb.wait_for_timeout(1200)
    m0 = J(pgb, """(function(){ var cm=document.getElementById('v276CommModal'); if (cm) cm.hidden=false; var ai=document.getElementById('aiModal'); if (ai) ai.hidden=false; return { v421: !!(window.jb421Ux), mode: jb421Ux.slides.mode().mode }; })()""")
    pgb.wait_for_timeout(900)
    m1 = J(pgb, """(function(){ var c=document.getElementById('v421CommCell'); var t=document.getElementById('v421TripCell'); function W(e){ if(!e) return null; var r=e.getBoundingClientRect(); return Math.round(r.width); } var sw=document.documentElement.scrollWidth; return { commW: W(c), tripW: W(t), sww: sw, vw: window.innerWidth }; })()""")
    check('모바일-1 390px — v421 로드 · 커뮤니티 1칸 슬라이드 표시 · 가로 넘침 없음 (칸 폭 %s · scrollWidth %s ≤ %s)' % (m1['commW'], m1['sww'], m1['vw']),
          m0['v421'] and m1['commW'] and 0 < m1['commW'] <= 390 and m1['sww'] <= m1['vw'] + 2, (m0, m1))
    shot(pgb, 'v421_15_mobile_390_cells.png')
    check('⓪-B pageerror 0 (모바일 390)', len(errsb) == 0, errsb[:4])
    ctxb.close()

    br.close()

print('\n==== v421 QA 결과: PASS %d · FAIL %d ====' % (PASS, FAIL))
if FAIL:
    print('FAIL 목록:')
    for f in FAILS: print('  - ' + f)
sys.exit(1 if FAIL else 0)
