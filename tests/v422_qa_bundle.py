#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v422 검사 — June bee v422 (1.0.222 / versionCode 422)
  ① 번역기 홈 좌우 잘림/밀림 원복 — 100% 폭 · 1줄 버튼(누르고 말하기 nowrap)
  ② BeeChat 유저(오너 모드 OFF) 헤더 정리 — 프로필 · 닫기 · 깔끔한 버튼(QR/핀 숨김) · 프로필 시트 [오너 모드 켜기]
  ③ HoneyWay 탭 진입 시 최상단 프로필 줄 숨김 · 바로 HoneyWay [음성 예약]
  ④ 전 화면 배경 단일 통일 — 라이트 #FFFFFF / 다크 #111318 (번역기 · BeeChat · HoneyWay)
  ⑤ HoneyWay 가게 카드 황금 비율 — 사진 4:3(≈65%) : 글씨 ≈35% · 광고 카드 균형
  ⑥ 감성 글씨체(Gowun Dodum) 전 화면 고정 · HoneyWay [가] 삭제 · 제목/부제 작고 단정
  ⑦ 빈 슬롯 자동 도킹 — 오너 모드 · 핸즈프리 · AI (+ 예약 현황 · BeeChat · 간편 POS) · 드롭다운 옵션
  ⑧ 읽어주기 기본 ON · 핸즈프리 ON → 읽어주기 자동 OFF · OFF → 직전 상태 복구
  ⑨ 하단 도크 [메인] 직접 클릭 → [메인] 단독 점등
  ⑩ 3분할 3칸 상단 헤더 48px 동일 · 지점 테마 프레임(헤더·구분선·슬롯 바·도크) · 헤더 흰 글씨 · theme-color
  ⑪ 예약 현황 3열 접힘 미니 카드 동일 높이 (배지 유/무 혼합 0px 오차)
  ⑫ '방문 대기' 칩 라벨(7개 국어) · 'N호점' 지점 칩 · [가게] 지점 배지 테마색
  ⓪ 정적 — 버전 1.0.222/422 · 미러 SHA · esprima ES5 · links/privacy 무변경 · index.html 4,289,843 B · v422-loader · Google/FCM
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v422_qa_bundle.py
"""
import hashlib, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
ALERTS = os.path.join(ROOT, 'modules', 'alerts')
SHOTS = '/workspace/work/v422-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = '55ca27d00da8e45460315b3b08ac69893018621d'   # v421 (main) — v422 출발점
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
print('\n[⓪ 정적 — 버전 1.0.222/422 · 미러 SHA · esprima ES5 · links/privacy 무변경 · index.html 4,289,843 B · v422-loader]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
v397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
v347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
v395 = rd(os.path.join(ROOT, 'modules/v395-booking-chrome.js'))
v402 = rd(os.path.join(ROOT, 'modules/v402-tablet-desktop.js'))
v406 = rd(os.path.join(ROOT, 'modules/v406-ux.js'))
v389 = rd(os.path.join(ROOT, 'modules/v389-owner-window.js'))
v421 = rd(os.path.join(ROOT, 'modules/v421-ux.js'))
v422 = rd(os.path.join(ROOT, 'modules/v422-ux.js'))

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
check('⓪-1 루트↔assets 미러 SHA-256 100%% 일치 — index · privacy · modules/*.js %d개(v422-ux.js 포함) · alerts mp3 %d개 · 불일치 %s' % (len(mod_files), len(mp3_files), mism[:4]),
      not mism and 'v422-ux.js' in mod_files and mp3_files == ['alert-booking.mp3', 'alert-cancel_blocked.mp3', 'alert-cancel_request.mp3', 'alert-inquiry.mp3'], mism[:6])

import esprima
bad_es = []
for f in mod_files:
    try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
    except Exception as e: bad_es.append('%s:%s' % (f, str(e)[:80]))
check('⓪-2 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v422-ux.js 포함 · index.html 인라인에 v422 없음)' % len(mod_files), not bad_es and 'v422-ux.js' not in html, bad_es[:3])
bad_inline = []
for i, b in enumerate(re.findall(r'<script(?![^>]*\bsrc=)(?![^>]*type="text/plain")[^>]*>(.*?)</script>', html, re.S)):
    try: esprima.parseScript(b)
    except Exception as e: bad_inline.append('%d:%s' % (i, str(e)[:80]))
check('⓪-3 index.html 인라인 스크립트 esprima ES5 OK', not bad_inline, bad_inline[:3])

check('⓪-4 build.gradle.kts versionCode 422 · versionName "1.0.222"',
      re.search(r'versionCode\s*=\s*422\b', gradle) is not None and 'versionName = "1.0.222"' in gradle)
check('⓪-5 index.html 1.0.222 — 푸터 2곳 · V265_VERSION 222/422 · ver 폴백 222 · 1.0.221 0회 · 용량 무증가 4,289,843 B (%d B)' % idx_bytes,
      html.count('June bee Version 1.0.222') == 2 and "var V265_VERSION = '1.0.' + '222', V265_VERSION_CODE = 422;" in html
      and "if(!ver) ver = '1.0.' + '222';" in html and '1.0.221' not in html and idx_bytes == 4289843 and idx_bytes <= 4300000)
check('⓪-6 v160 1.0.222 (7) · v349 1.0.222 (7) · v342 1.0.222/422 · v397 fallback 1.0.222',
      v160.count('June bee Version 1.0.222') == 7 and v349.count('June bee Version 1.0.222') == 7
      and "var VERSION = '1.0.222', VERSION_CODE = 422;" in v342 and "return '1.0.222'; }" in v397)
check('⓪-7 v347 v422-loader — v422-ux.js 추가 (index.html 스크립트 줄 무증가)',
      "var files = ['v422-ux.js'];" in v347 and "setAttribute('data-v422-mod', files[i])" in v347)
check('⓪-8 정적 표식 — v422(jb422Ux · v422Css · v422HandsWin · v422AiWin · v422UserHead · v422Honey · --v422theme · v422MainOnly · Gowun Dodum) · v402(핸즈프리/AI 슬롯 · dockKindToEmpty417 · handsTtsPrev · mainOnly417) · v395(isOwner 오너모드 OFF) · v389(방문 대기 · 호점) · v421(방문 대기 · T421) · v406(호점)',
      all(x in v422 for x in ['window.jb422Ux', 'v422Css', 'v422HandsWin', 'v422AiWin', 'v422UserHead', 'v422Honey', '--v422theme', '__v422MainOnly', 'Gowun', 'v422ShopBranch' if False else 'v421ShopBranch', 'v422HandsWin.v417InSlot'])
      and all(x in v402 for x in ['function dockKindToEmpty417', "kind === 'hands'", "kind === 'ai'", 'handsTtsPrev', 'window.__v422MainOnly', "hands: '핸즈프리'"])
      and 'jb410OwnerMode.isOn()' in v395 and 'v422' in v395
      and ">방문 대기 ' + pN" in v389 and "(i + 1) + '호점'" in v389
      and "'방문 대기': { en: 'Visiting'" in v421 and "['pending', '방문 대기']" in v421
      and "(idx + '호점')" in v406)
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

def boot_ctx(br, w, h, owner=True, dark=False):
    ctx = br.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul', color_scheme='dark' if dark else 'light')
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
    #  Context A — 오너 태블릿 1280×800 · 3분할
    # ========================================================================
    ctx, pg, errs = boot_ctx(br, 1280, 800, owner=True)
    pg.evaluate("() => { if (!jb410OwnerMode.isOn()) jb410OwnerMode.setOn(true); }"); pg.wait_for_timeout(2500)
    pg.evaluate("() => { try { jb402TabletDesktop.setPreset('3'); } catch(e) {} try { jb402TabletDesktop.enterSplit(); } catch(e) {} }"); pg.wait_for_timeout(2800)

    print('\n[⓪-런타임 v422 로드 · #v422Css · 감성 글씨체 고정 · [가] 삭제]')
    r0 = J(pg, """(function(){ var q=document.getElementById('v396FontQuickBtn'); return { v422: !!(window.jb422Ux && jb422Ux.version===422), css: !!document.getElementById('v422Css'),
        split: jb402TabletDesktop.isSplit(), preset: jb402TabletDesktop.preset(), slots: jb402TabletDesktop.slots.list(),
        ff: document.documentElement.getAttribute('data-font-family'), link: !!document.getElementById('v398FontLink-gowun'),
        quickDisp: q? getComputedStyle(q).display : 'none', quickExists: !!q,
        bodyFF: getComputedStyle(document.body).fontFamily, ch3FF: getComputedStyle(document.getElementById('ch3App')).fontFamily,
        v389FF: getComputedStyle(document.querySelector('#v389Win .v389Body')||document.getElementById('v389Win')).fontFamily }; })()""")
    check('⓪-런타임 v422-ux 로드 · #v422Css · 오너 3분할 [예약 현황|BeeChat|간편 POS]',
          r0['v422'] and r0['css'] and r0['split'] and r0['preset'] == '3' and r0['slots'] == ['v389', 'ch3', 'pos'], r0)
    check('⑥-1 감성 글씨체(Gowun Dodum) 고정 — data-font-family=gowun · Google Fonts 링크 · 번역기/BeeChat/예약 현황 모두 Gowun Dodum 상속',
          r0['ff'] == 'gowun' and r0['link'] and 'Gowun Dodum' in r0['bodyFF'] and 'Gowun Dodum' in r0['ch3FF'] and 'Gowun Dodum' in r0['v389FF'], r0)
    check('⑥-2 HoneyWay 헤더 [가] 버튼 삭제 — DOM 은 호환 유지하되 화면에서 완전히 숨김(display none)', r0['quickDisp'] == 'none', r0)

    # ========================================================================
    print('\n[⑩ 3분할 3칸 상단 헤더 48px 동일 · 지점 테마 프레임 · 헤더 흰 글씨]')
    t0 = J(pg, """(function(){ function R(s){ var e=document.querySelector(s); if(!e) return null; var r=e.getBoundingClientRect(); return {t:Math.round(r.top), b:r.bottom, h:Math.round(r.height)}; }
      function bg(s){ var e=document.querySelector(s); return e?getComputedStyle(e).backgroundColor:null; }
      var hs=[R('#v389Win .v389Tbar'), R('#ch3App .ch3-header'), R('#v417Pos .v417PosHead')];
      return { hs: hs, hdrs: [bg('#v389Win .v389Tbar'), bg('#ch3App .ch3-header'), bg('#v417Pos .v417PosHead')],
        dockBg: bg('#v402Dock'), bars: [bg('#v417BarA'), bg('#v417BarB'), bg('#v417BarC')],
        nameCol: getComputedStyle(document.querySelector('#ch3App .v385MeTxt b, #ch3App #v385MeStatus')).color,
        statusCol: (function(){ var e=document.getElementById('v385MeStatus'); return e? getComputedStyle(e).color:null; })(),
        shadow: getComputedStyle(document.getElementById('ch3App')).boxShadow,
        theme: (document.querySelector('meta[name=theme-color]')||{}).content,
        branch: document.documentElement.getAttribute('data-v421-branch') }; })()""")
    hs = t0['hs']
    bot_err = max(h['b'] for h in hs) - min(h['b'] for h in hs)
    check('⑩-1 3분할 3칸 상단 헤더 높이 48px 완전 동일 (h=%s) · 아래 경계선 rect.bottom 오차 %.2fpx ≤ 1px' % ([h['h'] for h in hs], bot_err),
          all(h['h'] == 48 for h in hs) and bot_err <= 1, hs)
    check('⑩-2 지점 테마 프레임(1번/전체 #2563EB) — 3칸 헤더 + 슬롯 선택 바 3개 + 하단 도크 배경 모두 #2563EB · BeeChat 좌우 2px 구분선(inset shadow)',
          t0['branch'] == '1' and t0['hdrs'] == ['rgb(37, 99, 235)'] * 3 and t0['dockBg'] == 'rgb(37, 99, 235)' and t0['bars'] == ['rgb(37, 99, 235)'] * 3
          and 'rgb(37, 99, 235) 2px 0px 0px 0px inset' in t0['shadow'] and 'rgb(37, 99, 235) -2px 0px 0px 0px inset' in t0['shadow'] and t0['theme'] == '#2563EB', t0)
    check('⑩-3 헤더 글씨 명암 — 오너 지점 테마 헤더 안 이름 #FFFFFF · 상태 메시지 rgba(255,255,255,0.88)',
          t0['nameCol'] == 'rgb(255, 255, 255)' and t0['statusCol'] == 'rgba(255, 255, 255, 0.88)', (t0['nameCol'], t0['statusCol']))
    # 도크 버튼 대비
    dk0 = J(pg, """(function(){ var b=document.getElementById('v406DockMain'); var b2=document.getElementById('v402DockV389'); var cs=getComputedStyle(b); var cs2=getComputedStyle(b2); return { mainBg: cs.backgroundColor, mainCol: cs.color, onBgImg: cs2.backgroundImage, onCol: cs2.color }; })()""")
    check('⑩-4 하단 도크 버튼 명암 — 비활성 흰 칩(rgba(255,255,255,0.94)) + 어두운 글씨 · 활성 버튼 골드 그라데이션 + 진한 글씨(#2B1D00)',
          dk0['mainBg'] == 'rgba(255, 255, 255, 0.94)' and dk0['mainCol'] == 'rgb(17, 19, 24)' and 'gradient' in dk0['onBgImg'] and dk0['onCol'] == 'rgb(43, 29, 0)', dk0)
    shot(pg, 'v422_10_split_branch1_theme_1280.png')

    # ========================================================================
    print('\n[⑦ 빈 슬롯 자동 도킹 — 오너 모드 · 핸즈프리 · AI · 드롭다운 옵션]')
    opts0 = J(pg, "Array.prototype.map.call(document.querySelectorAll('#v417BarA option'), function(o){ return o.value; })")
    check('⑦-1 슬롯 드롭다운 선택 목록에 오너 모드·핸즈프리·AI 옵션 포함 (7종: v389·ch3·pos·trans·owner·hands·ai)',
          opts0 == ['v389', 'ch3', 'pos', 'trans', 'owner', 'hands', 'ai'], opts0)
    # 칸 B 끄기 (BeeChat) → 빈 슬롯
    pg.evaluate("() => { document.querySelector('[data-v417-off=\"B\"]').click(); }"); pg.wait_for_timeout(1100)
    off0 = J(pg, "(function(){ return { offB: jb402TabletDesktop.slots.off('B'), emptyShown: !document.getElementById('v417EmptyB').hidden }; })()")
    check('⑦-2 가운데 칸 끄기 → 빈 슬롯 안내 표시(이 칸을 꺼 두었어요)', off0['offB'] and off0['emptyShown'], off0)
    # [오너 모드] 도크 → 빈 슬롯 B 에 도킹
    pg.evaluate("() => { document.getElementById('v402DockOwner').click(); }"); pg.wait_for_timeout(1400)
    od = J(pg, """(function(){ var om=document.getElementById('v381OwnerModal'); var r=om.getBoundingClientRect(); var b=document.getElementById('v417BarB').getBoundingClientRect();
      return { slots: jb402TabletDesktop.slots.list(), offB: jb402TabletDesktop.slots.off('B'), omHidden: om.hidden, inSlot: om.classList.contains('v417InSlot'),
        rl: Math.round(r.left), rt: Math.round(r.top), rw: Math.round(r.width), renderH: Math.round(r.height), bl: Math.round(b.left), bw: Math.round(b.width) }; })()""")
    check('⑦-3 빈 슬롯에서 [오너 모드] 누름 → 그 자리(가운데 B)에 오너 모드가 바로 도킹 (slots %s · inSlot %s · 칸 위치 %s/%s)' % (od['slots'], od['inSlot'], od['rl'], od['bl']),
          od['slots'] == ['v389', 'owner', 'pos'] and od['offB'] is False and od['omHidden'] is False and od['inSlot'] and abs(od['rl'] - od['bl']) <= 2 and od['rw'] == od['bw'], od)
    shot(pg, 'v422_05_split_slot_owner_dock_1280.png')
    # 다시 B 끄기 → [핸즈프리] → 핸즈프리 창 도킹 + 핸즈프리 ON + 읽어주기 자동 OFF
    pg.evaluate("() => { document.querySelector('[data-v417-off=\"B\"]').click(); }"); pg.wait_for_timeout(1000)
    pg.evaluate("() => { document.getElementById('v402DockHands').click(); }"); pg.wait_for_timeout(1400)
    hd = J(pg, """(function(){ var w=document.getElementById('v422HandsWin'); var r=w? w.getBoundingClientRect():null; return { slots: jb402TabletDesktop.slots.list(), offB: jb402TabletDesktop.slots.off('B'),
      exists: !!w, hidden: w? w.hidden : null, inSlot: w? w.classList.contains('v417InSlot'):false, w: r? Math.round(r.width):0, l: r? Math.round(r.left):0,
      hands: jb402TabletDesktop.handsOn(), tts: jb402TabletDesktop.state().tts, stateTxt: (document.getElementById('v422HandsState')||{}).textContent||'' }; })()""")
    check('⑦-4 빈 슬롯에서 [핸즈프리] 누름 → 핸즈프리 창이 그 자리에 도킹 · 핸즈프리 ON · 상태 "켜짐" · 읽어주기 자동 OFF',
          hd['slots'] == ['v389', 'hands', 'pos'] and hd['offB'] is False and hd['exists'] and hd['hidden'] is False and hd['inSlot'] and hd['w'] > 300 and hd['hands'] and hd['tts'] is False and hd['stateTxt'] == '켜짐', hd)
    shot(pg, 'v422_06_split_slot_hands_dock_1280.png')
    # 핸즈프리 OFF → 읽어주기 복구 (직전 ON 이었음) · 다시 [핸즈프리] 로 끄기
    pg.evaluate("() => { document.getElementById('v402DockHands').click(); }"); pg.wait_for_timeout(1100)
    hd2 = J(pg, "(function(){ return { hands: jb402TabletDesktop.handsOn(), tts: jb402TabletDesktop.state().tts, offB: jb402TabletDesktop.slots.off('B') }; })()")
    check('⑧-1 [핸즈프리] OFF → 읽어주기 자동 ON 복구 (직전 ON 기억) · 핸즈프리 슬롯은 빈 칸으로', hd2['hands'] is False and hd2['tts'] is True, hd2)
    # [AI] 도크 → 빈 슬롯 B 에 AI 창 도킹
    pg.evaluate("() => { document.getElementById('v410DockAI').click(); }"); pg.wait_for_timeout(1500)
    ad = J(pg, """(function(){ var w=document.getElementById('v422AiWin'); var r=w? w.getBoundingClientRect():null; var b=document.getElementById('v417BarB').getBoundingClientRect(); return { slots: jb402TabletDesktop.slots.list(), offB: jb402TabletDesktop.slots.off('B'),
      hidden: w? w.hidden : null, inSlot: w? w.classList.contains('v417InSlot'):false, card: !!(w && w.querySelector('.v410Card')), sheetHidden: document.getElementById('v410AiSheet').hidden,
      l: r? Math.round(r.left):0, w: r? Math.round(r.width):0, bl: Math.round(b.left), bw: Math.round(b.width) }; })()""")
    check('⑦-5 빈 슬롯에서 [AI] 누름 → AI 창(사장님 음성 비서 카드)이 그 자리에 도킹 · 시트 오버레이 숨김 (slots %s)' % ad['slots'],
          ad['slots'] == ['v389', 'ai', 'pos'] and ad['offB'] is False and ad['hidden'] is False and ad['inSlot'] and ad['card'] and ad['sheetHidden'] and abs(ad['l'] - ad['bl']) <= 2 and ad['w'] == ad['bw'], ad)
    shot(pg, 'v422_07_split_slot_ai_dock_1280.png')
    # AI 창 닫기 ✕ → 슬롯 비워짐
    pg.evaluate("() => { var c=document.querySelector('#v422AiWin [data-v410=\"aiClose\"]'); if (c) c.click(); }"); pg.wait_for_timeout(1000)
    ad2 = J(pg, "(function(){ return { slots: jb402TabletDesktop.slots.list(), offB: jb402TabletDesktop.slots.off('B'), aiHidden: document.getElementById('v422AiWin').hidden, empty: !document.getElementById('v417EmptyB').hidden }; })()")
    check('⑦-6 AI 창 ✕ 닫기 → AI 슬롯 꺼짐(빈 칸 안내 복귀)', ad2['aiHidden'] and ad2['empty'], ad2)
    # [BeeChat] 도크 → 빈 슬롯 B 복귀
    pg.evaluate("() => { document.getElementById('v402DockCh3').click(); }"); pg.wait_for_timeout(1400)
    cd = J(pg, "(function(){ return { slots: jb402TabletDesktop.slots.list(), offB: jb402TabletDesktop.slots.off('B'), ch3: JB_CH3_MESSENGER.getState().open }; })()")
    check('⑦-7 빈 슬롯에서 [BeeChat] 누름 → BeeChat 이 그 자리에 도킹 · 기본 탭 [가게]', cd['slots'] == ['v389', 'ch3', 'pos'] and cd['offB'] is False and cd['ch3'], cd)
    # 드롭다운으로 [AI] 선택 → 도킹 창 열림
    pg.evaluate("() => { var s=document.querySelector('[data-v417-sel=\"C\"]'); s.value='ai'; s.dispatchEvent(new Event('change',{bubbles:true})); }"); pg.wait_for_timeout(1400)
    dd = J(pg, "(function(){ return { slots: jb402TabletDesktop.slots.list(), aiVis: !document.getElementById('v422AiWin').hidden, posVis: jb417Ux.posVisible() }; })()")
    check('⑦-8 슬롯 드롭다운에서 [AI] 선택 → 3번째 칸에 AI 창 도킹 · 간편 POS 내려감', dd['slots'] == ['v389', 'ch3', 'ai'] and dd['aiVis'] and dd['posVis'] is False, dd)
    # 원복: C → pos
    pg.evaluate("() => { var s=document.querySelector('[data-v417-sel=\"C\"]'); s.value='pos'; s.dispatchEvent(new Event('change',{bubbles:true})); }"); pg.wait_for_timeout(1400)
    dd2 = J(pg, "(function(){ return { slots: jb402TabletDesktop.slots.list(), aiHidden: document.getElementById('v422AiWin').hidden, posVis: jb417Ux.posVisible(), cardBack: !!document.querySelector('#v410AiSheet .v410Card') }; })()")
    check('⑦-9 C 칸을 다시 [간편 POS] 로 — AI 창 닫힘 · AI 카드 원래 시트로 복귀 · POS 표시',
          dd2['slots'] == ['v389', 'ch3', 'pos'] and dd2['aiHidden'] and dd2['posVis'] and dd2['cardBack'], dd2)

    # ========================================================================
    print('\n[⑪ 예약 현황 3열 접힘 미니 카드 동일 높이 — 배지 유/무 혼합 0px 오차]')
    pg.evaluate("() => { document.querySelector('#v389Fchips [data-f=\"all\"]').click(); }"); pg.wait_for_timeout(900)
    pg.evaluate("() => { var c=document.querySelector('#v389BkList .v389Bk .v419BkSum'); if (c) c.click(); }"); pg.wait_for_timeout(600)
    pg.evaluate("() => { try { jb419Ux.clear(); } catch(e) {} }"); pg.wait_for_timeout(700)
    bk0 = J(pg, """(function(){ var list=document.getElementById('v389BkList'); var cards=Array.prototype.slice.call(list.querySelectorAll('.v389Bk'));
      var byRow={}; cards.forEach(function(c){ var r=c.getBoundingClientRect(); var key=Math.round(r.top); (byRow[key]=byRow[key]||[]).push(c); });
      var row = cards.slice(0,3); var rtop = Math.round(row[0].getBoundingClientRect().top);
      /* 같은 행(맨 윗줄) 3장 중 1장은 배지 제거하고 1장은 배지 유지 — 배지 유/무 혼합 */
      var box = row[0].querySelector('.v410BkBadges'); if (box && box.parentNode) box.parentNode.removeChild(box);
      var hb = row[1].querySelector('.v410BkBadges'); if (!hb) { row[1].insertBefore(document.createElement('div'), row[1].firstChild); var nb=document.createElement('div'); nb.className='v410BkBadges'; nb.innerHTML='<span class=\"v410Bdg hold\">20분 무응답 자동 취소</span>'; row[1].insertBefore(nb, row[1].firstChild); }
      var hs = row.map(function(c){ var r=c.getBoundingClientRect(); return r.height; });
      var dots = row.map(function(c){ var d=c.querySelector('.v419BkDot'); return d? Math.round(d.getBoundingClientRect().bottom*10)/10 : -1; });
      var times = row.map(function(c){ var d=c.querySelector('.v419BkTime'); return d? Math.round(d.getBoundingClientRect().bottom*10)/10 : -1; });
      return { n: cards.length, cols: getComputedStyle(list).gridTemplateColumns.split(' ').length, align: getComputedStyle(list).alignItems, rowTop: rtop,
        heights: hs, hErr: Math.max.apply(null, hs)-Math.min.apply(null, hs), dots: dots, dErr: Math.max.apply(null, dots)-Math.min.apply(null, dots), times: times,
        isFlex: row.every(function(c){ var cs=getComputedStyle(c); return cs.display==='flex' && cs.flexDirection==='column'; }),
        justify: row.map(function(c){ var s=c.querySelector('.v419BkSum'); var cs=getComputedStyle(s); return cs.justifyContent + '|' + cs.alignContent; }) }; })()""")
    check('⑪-1 예약 미니 카드 3열 그리드 align-items: stretch · 접힘 카드 display:flex column · 같은 행 3장(배지 유/무 혼합) 높이 오차 %.2fpx === 0' % bk0['hErr'],
          bk0['cols'] == 3 and bk0['align'] == 'stretch' and bk0['isFlex'] and bk0['hErr'] <= 0.01 and 'space-between' in bk0['justify'][0], bk0)
    check('⑪-2 하단 시간·상태 점 위치 완벽 일직선 — 점 bottom 오차 %.2fpx · 시간 bottom 오차 %.2fpx (≤ 0.5px)' % (bk0['dErr'], max(bk0['times']) - min(bk0['times'])),
          bk0['dErr'] <= 0.5 and (max(bk0['times']) - min(bk0['times'])) <= 0.5 and all(x > 0 for x in bk0['dots']), bk0)
    shot(pg, 'v422_09_book_cards_equal_1280.png')
    # 펼친 카드는 자유 높이 (grid-column 1/-1)
    pg.evaluate("() => { var c=document.querySelector('#v389BkList .v389Bk .v419BkSum'); if (c) c.click(); }"); pg.wait_for_timeout(900)
    op0 = J(pg, """(function(){ var c=document.querySelector('#v389BkList .v389Bk.v419Open'); if(!c) return {open:false}; var cs=getComputedStyle(c); var r=c.getBoundingClientRect(); var n=document.querySelector('#v389BkList .v389Bk:not(.v419Open)'); var nr=n? n.getBoundingClientRect():null; return { open:true, col:cs.gridColumnStart+' / '+cs.gridColumnEnd, h:Math.round(r.height), otherH: nr? Math.round(nr.height):0 }; })()""")
    check('⑪-3 클릭해 펼친 카드(expanded)는 grid-column 1/-1 · 내용만큼 자유 높이 유지 (펼침 %spx > 접힘 %spx)' % (op0.get('h'), op0.get('otherH')),
          op0.get('open') and op0['col'] == '1 / -1' and op0['h'] > op0['otherH'] + 10, op0)
    pg.evaluate("() => { var c=document.querySelector('#v389BkList .v389Bk.v419Open .v419BkSum'); if (c) c.click(); }"); pg.wait_for_timeout(500)

    # ========================================================================
    print('\n[⑫ 방문 대기 칩 · N호점 지점 칩 · [가게] 지점 배지 테마색]')
    ch = J(pg, """(function(){ var chips=Array.prototype.map.call(document.querySelectorAll('#v389Fchips .v419Chip'), function(b){ return b.textContent; });
      var shop=Array.prototype.map.call(document.querySelectorAll('#v389ShopChips .v396ShopChip'), function(b){ return b.textContent.replace(/\\d+$/,'').trim(); });
      return { chips: chips, shop: shop }; })()""")
    check('⑫-1 예약 현황 상태 칩 — "방문 대기 N" 라벨 (기존 waiting 필터 로직 유지)',
          len(ch['chips']) == 5 and ch['chips'][0].startswith('전체 ') and ch['chips'][1].startswith('새 요청 ') and ch['chips'][2].startswith('승인 ') and ch['chips'][3].startswith('방문 대기 ') and ch['chips'][4].startswith('종료 '), ch['chips'])
    check('⑫-2 예약 현황 지점 칩 — [전체 · 1호점 · 2호점 · 3호점 · 4호점] 용어 통일', ch['shop'][:5] == ['전체', '1호점', '2호점', '3호점', '4호점'], ch['shop'])
    # [가게] 탭 칩 + 지점 배지 색
    pg.evaluate("() => { var app=document.getElementById('ch3App'); var b=document.querySelector('#ch3Tabs5 [data-v406-tab=\"shop\"]'); if (b) b.click(); }"); pg.wait_for_timeout(1400)
    sc = J(pg, """(function(){ var chips=Array.prototype.map.call(document.querySelectorAll('#v420ShopChips .v420ShopChip'), function(b){ return b.textContent; });
      var badges={}; document.querySelectorAll('#ch3App #v406ShopList .v421ShopBranch').forEach(function(e){ var br=e.getAttribute('data-branch')||''; if (badges[br]) return; var cs=getComputedStyle(e); badges[br]={bg:cs.backgroundColor, col:cs.color, txt:e.textContent}; });
      return { chips: chips, badges: badges }; })()""")
    check('⑫-3 BeeChat [가게] 상태 칩 — "방문 대기 N" 라벨 · 5칩', sc['chips'][3].startswith('방문 대기 ') and len(sc['chips']) == 5, sc['chips'])
    bvals = sc['badges']
    okb = True
    for bname, bcol in (('1호점', 'rgb(37, 99, 235)'), ('2호점', 'rgb(217, 119, 6)'), ('3호점', 'rgb(5, 150, 105)'), ('4호점', 'rgb(124, 58, 237)')):
        if bname in bvals and (bvals[bname]['bg'] != bcol or bvals[bname]['col'] != 'rgb(255, 255, 255)'): okb = False
    check('⑫-4 [가게] 3열 노트 카드 지점 배지 — 지점 테마색 일치(1 #2563EB · 2 #D97706 · 3 #059669 · 4 #7C3AED) + 흰 글씨 (%s)' % list(bvals.keys())[:6], okb and len(bvals) >= 1, bvals)

    # ========================================================================
    print('\n[⑨ 하단 도크 [메인] 직접 클릭 → [메인] 단독 점등]')
    pg.evaluate("() => { document.getElementById('v406DockMain').click(); }"); pg.wait_for_timeout(2300)
    mc = J(pg, """(function(){ var on={}; ['v406DockMain','v402DockV389','v402DockCh3','v402DockPos','v402DockOwner','v402DockSplit','v402DockSplit2'].forEach(function(id){ var b=document.getElementById(id); on[id]=b? b.classList.contains('on'):null; });
      return { split: jb402TabletDesktop.isSplit(), on: on, mainOnly: jb402TabletDesktop.slots.mainOnly(), flag: !!window.__v422MainOnly }; })()""")
    check('⑨-1 [메인] 직접 클릭 → 분할 해제 · [메인] 버튼만 단독 점등 (예약현황·BeeChat·POS·2분할·3분할 모두 소등)',
          mc['split'] is False and mc['on'] == {'v406DockMain': True, 'v402DockV389': False, 'v402DockCh3': False, 'v402DockPos': False, 'v402DockOwner': False, 'v402DockSplit': False, 'v402DockSplit2': False} and mc['mainOnly'], mc)
    shot(pg, 'v422_08_main_only_1280.png')
    # 다시 포스(3분할) 진입 → mainOnly 해제
    pg.evaluate("() => { try { jb402TabletDesktop.enterPos(); } catch(e) {} }"); pg.wait_for_timeout(1800)
    mc2 = J(pg, "(function(){ var t=jb402TabletDesktop; if(!t.isSplit()){ t.enterSplit(true,'3'); } return null; })()")
    pg.wait_for_timeout(1500)
    mc3 = J(pg, "(function(){ return { split: jb402TabletDesktop.isSplit(), flag: !!window.__v422MainOnly, mainOn: document.getElementById('v406DockMain').classList.contains('on'), v389On: document.getElementById('v402DockV389').classList.contains('on') }; })()")
    check('⑨-2 다시 포스(3분할) 진입 → [메인] 단독 점등 해제 · 창 버튼(예약 현황 등) 정상 점등', mc3['split'] and mc3['flag'] is False and mc3['mainOn'] is False and mc3['v389On'], mc3)

    # 지점 2번 선택 → 테마 프레임 앰버(#D97706) 일괄 확인
    pg.wait_for_timeout(800)
    pg.evaluate("() => { var bs=document.querySelectorAll('#v389ShopChips [data-id]:not([data-id=\"\"])'); if (bs.length > 1) bs[1].click(); }"); pg.wait_for_timeout(1700)
    t2 = J(pg, """(function(){ function bg(s){ var e=document.querySelector(s); return e?getComputedStyle(e).backgroundColor:null; }
      return { branch: document.documentElement.getAttribute('data-v421-branch'), hdr: [bg('#v389Win .v389Tbar'), bg('#ch3App .ch3-header'), bg('#v417Pos .v417PosHead')], dock: bg('#v402Dock'),
        bars: [bg('#v417BarA'), bg('#v417BarB'), bg('#v417BarC')], shadow: getComputedStyle(document.getElementById('ch3App')).boxShadow,
        theme: (document.querySelector('meta[name=theme-color]')||{}).content,
        nameCol: getComputedStyle(document.querySelector('#ch3App .v385MeTxt b')||document.getElementById('v385MeStatus')).color }; })()""")
    check('⑩-5 2번 지점 선택 → 3칸 헤더·슬롯 바·하단 도크 모두 앰버(#D97706) · BeeChat 좌우 구분선도 앰버 · theme-color #D97706',
          t2['branch'] == '2' and t2['hdr'] == ['rgb(217, 119, 6)'] * 3 and t2['dock'] == 'rgb(217, 119, 6)' and t2['bars'] == ['rgb(217, 119, 6)'] * 3
          and 'rgb(217, 119, 6) 2px 0px 0px 0px inset' in t2['shadow'] and t2['theme'] == '#D97706' and t2['nameCol'] == 'rgb(255, 255, 255)', t2)
    shot(pg, 'v422_11_split_branch2_amber_1280.png')
    pg.evaluate("() => { var b=document.querySelector('#v389ShopChips [data-id=\"\"]'); if (b) b.click(); }"); pg.wait_for_timeout(1300)

    # ========================================================================
    print('\n[⑤ HoneyWay 카드 황금 비율 (1280 3분할 [가게]→HoneyWay 는 ⑬에서 390 으로 검증 · 여기선 헤더 타이틀/부제)]')
    check('⑩-A pageerror 0 (오너 1280 3분할 전 흐름)', len(errs) == 0, errs[:4])
    ctx.close()

    # ========================================================================
    #  Context B — 모바일 390×844 · 오너 계정 + 오너 모드 OFF (실기기와 같은 상태)
    # ========================================================================
    print('\n[① ② ③ ④ ⑤ ⑥ 390×844 — 번역기 홈 복구 · 유저 헤더 · HoneyWay 프로필 숨김 · 카드 비율 · 배경 통일]')
    ctxb, pgb, errsb = boot_ctx(br, 390, 844, owner=True)
    pgb.evaluate("() => { try { jb410OwnerMode.setOn(false); } catch(e) { try { localStorage.setItem('jb410_owner_mode_on','0'); } catch(e2) {} } }"); pgb.wait_for_timeout(1800)
    # ① 번역기 홈 (홈 화면이 보이는 상태)
    pgb.evaluate("() => { try { if (typeof jb402TabletDesktop.goHome === 'function') jb402TabletDesktop.goHome(); } catch(e) {} }"); pgb.wait_for_timeout(900)
    hm = J(pgb, """(function(){ function R(e){ if(!e) return null; var r=e.getBoundingClientRect(); return {l:Math.round(r.left), r:Math.round(r.right), w:Math.round(r.width), h:Math.round(r.height)}; }
      var w=document.querySelector('body > .wrap'); var mic=document.getElementById('micBtn'); var lab=document.getElementById('micLabel');
      var lang=document.querySelector('.langbar'); var brand=document.querySelector('.brandline'); var over=[];
      document.querySelectorAll('body > .wrap *').forEach(function(e){ var r=e.getBoundingClientRect(); if (r.width>0 && (r.left < -1 || r.right > window.innerWidth+1) && e.id !== 'uiLangProbe' && (e.tagName||'') !== 'I') over.push((e.id||e.className||e.tagName)+':'+Math.round(r.left)+'~'+Math.round(r.right)); });
      var lr = lab? lab.getBoundingClientRect():null;
      return { wrap: R(w), brand: R(brand), lang: R(lang), mic: mic? R(mic):null, labH: lr? Math.round(lr.height):0, labWS: lab? getComputedStyle(lab).whiteSpace:null,
        overflow: over.slice(0,5), sw: document.documentElement.scrollWidth, vw: window.innerWidth, bodyBg: getComputedStyle(document.body).backgroundColor, bodyImg: getComputedStyle(document.body).backgroundImage }; })()""")
    check('①-1 번역기 홈 100%% 폭 복구 — .wrap 폭 %s(=390) · 좌우 0 · 로고/언어 바 폭 %s/%s(≥ 350) · 가로 넘침 0' % (hm['wrap']['w'] if hm['wrap'] else None, hm['brand']['w'] if hm['brand'] else None, hm['lang']['w'] if hm['lang'] else None),
          hm['wrap'] and hm['wrap']['w'] == 390 and hm['wrap']['l'] == 0 and hm['brand']['w'] >= 350 and hm['lang']['w'] >= 350 and hm['sw'] <= 390 and hm['overflow'] == [], hm)
    check('①-2 [누르고 말하기] 버튼 1줄 복구 — 라벨 nowrap · 한 줄 높이(≤ 30px) · 버튼 높이 정상(%s px)' % (hm['mic']['h'] if hm['mic'] else None),
          hm['labWS'] == 'nowrap' and 0 < hm['labH'] <= 30 and hm['mic'] and hm['mic']['h'] <= 72, hm)
    shot(pgb, 'v422_01_translator_home_390.png')
    check('④-1 라이트 모드 번역기 홈 배경 순백(#FFFFFF) · 그라데이션 제거', hm['bodyBg'] == 'rgb(255, 255, 255)' and hm['bodyImg'] == 'none', (hm['bodyBg'], hm['bodyImg']))

    # ② BeeChat 유저 헤더 (오너 모드 OFF)
    pgb.evaluate("() => { try { window.jbOpenMessenger({tab:'friends'}); } catch(e) {} }"); pgb.wait_for_timeout(2000)
    uh = J(pgb, """(function(){ var head=document.querySelector('#ch3App .ch3-header'); var cs=head? getComputedStyle(head):null; if(!head) return {none:true};
      var vis = Array.prototype.filter.call(head.children, function(c){ return getComputedStyle(c).display !== 'none'; }).map(function(c){ return c.id || c.getAttribute('data-act') || c.className; });
      return { cls: head.className, bg: cs.backgroundColor, h: Math.round(head.getBoundingClientRect().height), vis: vis,
        qr: getComputedStyle(document.getElementById('v366QrBtn')).display, pin: getComputedStyle(document.getElementById('ch3PinShortcutBtn')).display,
        add: getComputedStyle(document.getElementById('ch3AddFriendBtn')).display, close: getComputedStyle(head.querySelector('[data-act=\"close\"]')).display,
        avatar: !!document.querySelector('#v385MeBtn .ch3-av'), name: !!document.getElementById('v385MeName'),
        appBg: getComputedStyle(document.getElementById('ch3App')).backgroundColor, mainBg: getComputedStyle(document.getElementById('ch3Main')).backgroundColor, tabsBg: getComputedStyle(document.querySelector('#ch3App .ch3-tabs')).backgroundColor }; })()""")
    check('②-1 오너 모드 OFF 유저 헤더 — 순백(#FFFFFF) 헤더 · 프로필(아바타+이름) + [친구 추가] + [설정] + [✕ 닫기] 만 표시 · QR·핀 바로가기 아이콘 숨김',
          'v422UserHead' in uh['cls'] and uh['bg'] == 'rgb(255, 255, 255)' and uh['qr'] == 'none' and uh['pin'] == 'none' and uh['add'] != 'none' and uh['close'] != 'none'
          and uh['avatar'] and uh['name'] and len(uh['vis']) == 4, uh)
    check('④-2 BeeChat 라이트 배경 단일 통일 — 앱/본문/하단 탭/헤더 모두 #FFFFFF',
          uh['appBg'] == 'rgb(255, 255, 255)' and uh['mainBg'] == 'rgb(255, 255, 255)' and uh['tabsBg'] == 'rgb(255, 255, 255)' and uh['bg'] == 'rgb(255, 255, 255)', uh)
    shot(pgb, 'v422_03_beechat_user_header_white_390.png')
    # 프로필 탭 → 시트 오픈 · [오너 모드 켜기] 진입 경로 유지
    pgb.evaluate("() => { var b=document.getElementById('v385MeBtn'); if (b) b.click(); }"); pgb.wait_for_timeout(800)
    ps = J(pgb, "(function(){ var sw=document.getElementById('v422OwnerEntrySw'); var sheet=document.querySelector('#ch3App .ch3-sheet'); return { sheet: !!sheet, sw: !!sw, checked: sw? sw.getAttribute('aria-checked'):null, disabled: sw? sw.disabled:null }; })()")
    check('②-2 프로필 탭 → 프로필 시트 오픈 · 시트 안에 [오너 모드 켜기] 스위치(v422OwnerEntrySw · 오프 상태) — 오너 계정 진입 경로 유지',
          ps['sheet'] and ps['sw'] and ps['checked'] == 'false' and ps['disabled'] is False, ps)
    pgb.evaluate("() => { var c=document.querySelector('#ch3App .ch3-sheet [data-act=\"sheetClose\"]'); if (c) c.click(); }"); pgb.wait_for_timeout(500)

    # ③ HoneyWay 탭 — 프로필 줄 숨김 + 바로 HoneyWay [음성 예약]
    pgb.evaluate("() => { var t=document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]'); if (t) t.click(); }"); pgb.wait_for_timeout(2200)
    hw = J(pgb, """(function(){ var head=document.querySelector('#ch3App .ch3-header'); var app=document.getElementById('ch3App'); var main=document.getElementById('ch3Main');
      var first=main? main.firstElementChild:null; var home=document.getElementById('v386Home'); var title=document.getElementById('v392HomeTitle'); var sub=document.querySelector('#v392HomeHead small'); var voice=document.getElementById('v410VoiceBookBtn'); var x=document.getElementById('v395CloseBtn');
      var quick=document.getElementById('v396FontQuickBtn');
      function R(e){ if(!e) return null; var r=e.getBoundingClientRect(); return [Math.round(r.left),Math.round(r.right),Math.round(r.top),Math.round(r.bottom),Math.round(r.width)]; }
      return { tab: JB_CH3_MESSENGER.getState().tab, honeyCls: app.classList.contains('v422Honey'), headDisp: head? getComputedStyle(head).display:null,
        home: !!home, title: title? title.textContent:'', tfs: title? getComputedStyle(title).fontSize:null, subDisp: sub? getComputedStyle(sub).display:null, sfs: sub? getComputedStyle(sub).fontSize:null,
        voice: voice? voice.textContent:'', quickDisp: quick? getComputedStyle(quick).display:null, x: R(x), head: R(document.getElementById('v392HomeHead')),
        mainBg: getComputedStyle(main).backgroundColor, appBg: getComputedStyle(app).backgroundColor, tabsBg: getComputedStyle(document.querySelector('#ch3App .ch3-tabs')).backgroundColor,
        firstTop: first? Math.round(first.getBoundingClientRect().top):0, homeTop: home? Math.round(home.getBoundingClientRect().top):0 }; })()""")
    check('③-1 HoneyWay 탭 진입 → 최상단 프로필 줄(.ch3-header) 숨김 · 바로 HoneyWay 홈(#v386Home) 시작 · [음성 예약] 버튼',
          hw['tab'] == 'autoreserve' and hw['honeyCls'] and hw['headDisp'] == 'none' and hw['home'] and hw['title'] == 'HoneyWay' and hw['voice'] == '음성 예약', hw)
    check('⑥-3 HoneyWay 제목·부제 작고 단정 — 제목 %s(21px) · 부제 %s 표시(11px) · [가] 버튼 숨김' % (hw['tfs'], hw['sfs']),
          hw['tfs'] == '21px' and hw['subDisp'] != 'none' and hw['sfs'] == '11px' and hw['quickDisp'] == 'none', hw)
    check('④-3 HoneyWay 라이트 배경 #FFFFFF — 앱/본문/탭 바 모두 동일', hw['appBg'] == 'rgb(255, 255, 255)' and hw['mainBg'] == 'rgb(255, 255, 255)' and hw['tabsBg'] == 'rgb(255, 255, 255)', hw)
    shot(pgb, 'v422_02_honeyway_profile_hidden_cards_390.png')
    # ⑤ 가게 카드 비율 · 광고 카드 균형
    cd0 = J(pgb, """(function(){ var cols=document.querySelectorAll('#v381BkShops .v388Col'); var out=[];
      cols.forEach(function(col){ var c=col.querySelector('.v386Card'); var ad=col.querySelector('.v388Ad');
        if (c) { var cr=c.getBoundingClientRect(); var ir=c.querySelector('.v386CardImg').getBoundingClientRect(); var br=c.querySelector('.v386CardBody').getBoundingClientRect(); var nm=c.querySelector('.v386CardName');
          out.push({ kind:'card', cardH:cr.height, imgH:ir.height, bodyH:br.height, ratio: ir.height/cr.height, nameClip: nm? nm.scrollHeight > nm.clientHeight + 2 : false, nameH: nm? Math.round(nm.getBoundingClientRect().height):0 }); }
        if (ad) { out.push({ kind:'ad', h: ad.getBoundingClientRect().height, title: (ad.querySelector('.v388AdTitle')||{}).textContent||'' }); } });
      return out; })()""")
    cards0 = [x for x in cd0 if x['kind'] == 'card'][0]
    ads0 = [x for x in cd0 if x['kind'] == 'ad'][0]
    check('⑤-1 가게 카드 황금 비율 — 사진 %s%% (4:3) · 글씨 %s%% · 사진 높이 %spx / 카드 %spx' % (round(cards0['ratio'] * 100), round(100 - cards0['ratio'] * 100, 1), round(cards0['imgH']), round(cards0['cardH'])),
          0.58 <= cards0['ratio'] <= 0.70 and cards0['bodyH'] < cards0['imgH'], cards0)
    check('⑤-2 옆 제휴·특가·광고 카드 높이 균형 — 광고 %spx ≈ 가게 카드 %spx (±15px)' % (round(ads0['h']), round(cards0['cardH'])),
          abs(ads0['h'] - cards0['cardH']) <= 15, (ads0, cards0['cardH']))
    check('⑥-4 가게 이름 잘림 없음(줄꺾임/overflow 없이 2줄 이내 컴팩트)', cards0['nameClip'] is False, cards0)

    # ④ 다크 모드 단일 통일
    pgb.evaluate("() => { document.documentElement.setAttribute('data-theme','dark'); }"); pgb.wait_for_timeout(700)
    dk = J(pgb, """(function(){ function bg(s){ var e=document.querySelector(s); return e?getComputedStyle(e).backgroundColor:null; }
      return { body: bg('body'), wrap: bg('body > .wrap'), tools: bg('#bottomToolsBar'), ch3: bg('#ch3App'), main: bg('#ch3Main'), tabs: bg('#ch3App .ch3-tabs'), home: bg('#v386Home') }; })()""")
    DARK = 'rgb(17, 19, 24)'
    check('④-4 다크 모드 단일 통일 — 번역기 body/wrap/하단 바 · BeeChat 앱/본문/탭 · HoneyWay 모두 #111318 (rgb(17,19,24))',
          all(v == DARK for v in dk.values()), dk)
    shot(pgb, 'v422_04_dark_honey_unified_390.png')
    pgb.evaluate("() => { document.querySelector('#ch3Tabs5 [data-tab=\"friends\"]').click(); }"); pgb.wait_for_timeout(1500)
    dkc = J(pgb, """(function(){ function bg(s){ var e=document.querySelector(s); return e?getComputedStyle(e).backgroundColor:null; }
      return { ch3: bg('#ch3App'), header: bg('#ch3App .ch3-header'), main: bg('#ch3Main'), tabs: bg('#ch3App .ch3-tabs') }; })()""")
    check('④-5 다크 모드 BeeChat — 헤더/본문/탭 바 모두 #111318 동일', all(v == DARK for v in dkc.values()), dkc)
    pgb.evaluate("() => { document.documentElement.setAttribute('data-theme','light'); }"); pgb.wait_for_timeout(500)

    # ⑫ 7개 국어 사전 — 방문 대기 (T421 · T422) 7개 국어 모두 채움
    import re as _re
    m421 = _re.search(r"'방문 대기': \{([^}]*)\}", v421)
    m422t = _re.search(r"'방문 대기': \{([^}]*)\}", v422)
    langs = ['en:', 'ja:', 'zh:', 'th:', 'vi:', 'es:']
    check('⑫-5 7개 국어 사전 — "방문 대기" T421·T422 에 en/ja/zh/th/vi/es 번역 모두 채움 (en=Visiting)',
          m421 is not None and m422t is not None and all(l in m421.group(1) for l in langs) and all(l in m422t.group(1) for l in langs) and "en: 'Visiting'" in m421.group(1), (m421.group(1) if m421 else None))
    check('⓪-B pageerror 0 (모바일 390)', len(errsb) == 0, errsb[:4])
    ctxb.close()

    # ========================================================================
    #  Context C — 다크 모드 일반 유저 390 · ⑧ 읽어주기 기본 ON (저장값 없는 새 컨텍스트)
    # ========================================================================
    print('\n[⑧ 읽어주기 기본 ON + 핸즈프리 연동 · 기본값 검증]')
    ctxc, pgc, errsc = boot_ctx(br, 1280, 800, owner=True)
    # 저장값 없는 새 컨텍스트 — 하단 도크 표시(오너 세션) 위해 checkAuth 후 도크
    pgc.wait_for_timeout(800)
    tts0 = J(pgc, "(function(){ var b=document.getElementById('v402DockTts'); return { tts: jb402TabletDesktop.state().tts, ls: localStorage.getItem('jb404_tts_read_v1'), on: b? b.classList.contains('on'):null, dock: jb402TabletDesktop.isDockVisible() }; })()")
    check('⑧-2 저장값 없는 첫 실행 — 읽어주기 기본값 ON (tts true · ls null) · 하단 도크 [읽어주기] 불 켜짐',
          tts0['tts'] is True and tts0['ls'] is None and tts0['on'] is True and tts0['dock'], tts0)
    # 3분할 진입 → 핸즈프리 ON → 읽어주기 자동 OFF, OFF → 다시 ON 복구
    pgc.evaluate("() => { if (!jb410OwnerMode.isOn()) jb410OwnerMode.setOn(true); }"); pgc.wait_for_timeout(2200)
    pgc.evaluate("() => { try { jb402TabletDesktop.setPreset('3'); } catch(e) {} try { jb402TabletDesktop.enterSplit(); } catch(e) {} }"); pgc.wait_for_timeout(2000)
    pgc.evaluate("() => { document.getElementById('v402DockHands').click(); }"); pgc.wait_for_timeout(1200)
    s1 = J(pgc, "(function(){ return { hands: jb402TabletDesktop.handsOn(), tts: jb402TabletDesktop.state().tts, prev: jb402TabletDesktop.state().handsTtsPrev }; })()")
    pgc.evaluate("() => { document.getElementById('v402DockHands').click(); }"); pgc.wait_for_timeout(1200)
    s2 = J(pgc, "(function(){ return { hands: jb402TabletDesktop.handsOn(), tts: jb402TabletDesktop.state().tts }; })()")
    check('⑧-3 핸즈프리 ON → 읽어주기 자동 OFF (prev=1 기억) · 핸즈프리 OFF → 읽어주기 자동 ON 복구',
          s1['hands'] is True and s1['tts'] is False and s1['prev'] == 1 and s2['hands'] is False and s2['tts'] is True, (s1, s2))
    # 켜기 직전 수동 OFF 상태 기억 → 핸즈프리 OFF 시 OFF 유지
    pgc.evaluate("() => { jb402TabletDesktop.setTts(false, true); }"); pgc.wait_for_timeout(500)
    pgc.evaluate("() => { document.getElementById('v402DockHands').click(); }"); pgc.wait_for_timeout(900)
    m1 = J(pgc, "(function(){ return { hands: jb402TabletDesktop.handsOn(), tts: jb402TabletDesktop.state().tts, prev: jb402TabletDesktop.state().handsTtsPrev }; })()")
    pgc.evaluate("() => { document.getElementById('v402DockHands').click(); }"); pgc.wait_for_timeout(1000)
    m2 = J(pgc, "(function(){ return { hands: jb402TabletDesktop.handsOn(), tts: jb402TabletDesktop.state().tts }; })()")
    check('⑧-4 핸즈프리 켜기 직전 수동으로 꺼 둔 읽어주기(OFF)는 핸즈프리 OFF 뒤에도 OFF 유지 (수동 상태 기억)',
          m1['prev'] == 0 and m1['tts'] is False and m2['hands'] is False and m2['tts'] is False, (m1, m2))
    # ④ 다크 모드 1280 3분할 — 본문 3칸 #FFFFFF 대신 다크 통일 + 헤더 테마
    pgc.evaluate("() => { document.documentElement.setAttribute('data-theme','dark'); }"); pgc.wait_for_timeout(800)
    dks = J(pgc, """(function(){ function bg(s){ var e=document.querySelector(s); return e?getComputedStyle(e).backgroundColor:null; }
      return { v389: bg('#v389Win'), ch3: bg('#ch3App'), main: bg('#ch3Main'), pos: bg('#v417Pos'), tabs: bg('#ch3App .ch3-tabs'), hdr: [bg('#v389Win .v389Tbar'), bg('#ch3App .ch3-header'), bg('#v417Pos .v417PosHead')], dock: bg('#v402Dock') }; })()""")
    check('④-6 다크 3분할 — 3칸 본문·BeeChat 본문/탭 모두 #111318 · 헤더 3칸·하단 도크는 지점 테마색 유지',
          all(dks[k] == 'rgb(17, 19, 24)' for k in ('v389', 'ch3', 'main', 'pos', 'tabs')) and dks['hdr'] == ['rgb(37, 99, 235)'] * 3 and dks['dock'] == 'rgb(37, 99, 235)', dks)
    pgc.evaluate("() => { document.documentElement.setAttribute('data-theme','light'); }"); pgc.wait_for_timeout(400)
    check('⓪-C pageerror 0 (오너 1280 · 읽어주기/다크)', len(errsc) == 0, errsc[:4])
    ctxc.close()

    br.close()

print('\n==== v422 QA 결과: PASS %d · FAIL %d ====' % (PASS, FAIL))
if FAIL:
    print('FAIL 목록:')
    for f in FAILS: print('  - ' + f)
sys.exit(1 if FAIL else 0)
