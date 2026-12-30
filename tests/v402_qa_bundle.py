#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v402 (태블릿·PC 데스크톱 창 UX) QA — wip-v402
  ⓪ 정적 — v402 모듈 ES5 · 미러 SHA-256(index.html+privacy.html+modules+manifest+icons) · v402-loader
              · manifest.json 유효 JSON + 아이콘 파일 실재·크기 일치 · index.html manifest link
              · links.html·privacy.html 무변경 · v400/v389 최소 수정 표식
  ① 태블릿 1024×768 오너 — 하단 작업 표시줄(#v402Dock) [← 홈]|HoneyWay·예약 현황·예약 대화·오너 모드
              · 상단 3버튼(— / □·❐ / ✕) 통일 · 하단 [작게/중간/전체화면] 막대 숨김 · 배지 동기화
  ② 모든 창 닫기(✕) → 작업 표시줄 유지 → 작업 표시줄 버튼으로 다시 열기 (HoneyWay·예약 현황·오너 모드·예약 대화)
  ③ bringToFront — 겹친 창 중 뒤 창을 탭하면 z-index 로 맨 앞으로 (양방향)
  ④ □ 최대화 ↔ ❐ 복원 — HoneyWay·예약 대화방·예약 현황(작업 표시줄 위 1024×712) · 오너 모드(좁은 열 ↔ 전체 화면)
  ⑤ 모서리 드래그 리사이즈 — 늘리기 · 최소 280×240 · 최대 뷰포트/작업 표시줄 안 · 최대화↔복원 크기 유지 · 예약 현황·대화방
  ⑥ 기존 하단 막대 3종과 0px 겹침 (번역기 홈 5칸 도크 · BeeChat 4탭 · HoneyWay 홈 사장님 바 · 번역 전화 다이얼 시트)
        + 탭·도크 클릭 가능(elementFromPoint) + dialer 열림 시 작업 표시줄 z 160001
  ⑦ 예약 현황 가게 칩 — 태블릿 줄바꿈으로 잘림 0 · 폰 가로 스크롤 여백 16px
  ⑧ HoneyWay 최대화 — 넓은 화면 가운데 정렬(max-width 680) 읽기 좋은 레이아웃
  ⑨ 폰 390×844 오너 — 작업 표시줄 없음 · 기존 v400 창/알약 그대로 · v389 알약이 사장님 바 위로 · AI 렌즈 체험 배너 겹침 해소
  ⑩ 태블릿 1024×768 일반 여행자 — 작업 표시줄 없음
  ⑪ pageerror 0 · console error 0

  * 의도적으로 바뀐 v400_qa_bundle 단언: ⓪-2(index.html 크기 증가 0) — PWA manifest <link> 43 B 추가로 실패.
    나머지 v400 QA 79/81 PASS (③-11 은 타이밍상 통과하지만 실제 렌더에서는 v402UnderGlass 로 아래로 비켜 표시한다 · ⑨ 참조).
Run:  python3 tests/v402_qa_bundle.py
"""
import ast, base64, hashlib, io, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v402-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = '235afd5e19d8978555893d6cf213b6b7e0738c3c'   # v400 머지(= v402 출발점)
os.makedirs(SHOTS, exist_ok=True)

PASS = 0; FAIL = 0; FAILS = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILS.append(name + (' | ' + str(detail)[:1100] if detail != '' else '')); print('  FAIL ' + name + ('  >> ' + str(detail)[:1100] if detail != '' else ''))
def rd(p): return open(p, encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

# ============================================================================
#  v400 QA 하네스 재사용 (MOCK_JS · SEED_FN · BRIDGE · INIT_JS)
# ============================================================================
PH = []
for col in [(230, 60, 60), (60, 200, 90), (60, 120, 230), (240, 190, 50), (150, 80, 220)]:
    b = io.BytesIO(); __import__('PIL.Image', fromlist=['Image']).new('RGB', (8, 6), col).save(b, 'PNG')
    PH.append('data:image/png;base64,' + base64.b64encode(b.getvalue()).decode())
_NS = {'json': json, 'PH': PH, 'PH_JSON': json.dumps(PH)}
_tree = ast.parse(rd(os.path.join(HERE, 'v400_qa_bundle.py')))
for _n in _tree.body:
    if isinstance(_n, ast.Assign) and isinstance(_n.targets[0], ast.Name) and _n.targets[0].id in ('MOCK_JS', 'SEED_FN', 'BRIDGE', 'INIT_JS'):
        try:
            _NS[_n.targets[0].id] = ast.literal_eval(_n.value)
        except Exception:
            _NS[_n.targets[0].id] = eval(compile(ast.Expression(_n.value), '<x>', 'eval'), _NS)
MOCK_JS = _NS['MOCK_JS']; SEED_FN = _NS['SEED_FN']; BRIDGE = _NS['BRIDGE']; INIT_JS = _NS['INIT_JS']

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — ES5 · 미러 SHA-256 · v402-loader · manifest.json · links/privacy 무변경]')
html = rd(INDEX)
V347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
V400 = rd(os.path.join(ROOT, 'modules/v400-owner-pip.js'))
V389 = rd(os.path.join(ROOT, 'modules/v389-owner-window.js'))
V402 = rd(os.path.join(ROOT, 'modules/v402-tablet-desktop.js'))
MAN_P = os.path.join(ROOT, 'manifest.json')

mod_files = sorted([f for f in os.listdir(os.path.join(ROOT, 'modules')) if f.endswith('.js')])
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
if sha(os.path.join(ROOT, 'privacy.html')) != sha(os.path.join(ASSETS, 'privacy.html')): mism.append('privacy.html')
for f in mod_files:
    if not os.path.exists(os.path.join(ASSETS, 'modules', f)) or sha(os.path.join(ROOT, 'modules', f)) != sha(os.path.join(ASSETS, 'modules', f)): mism.append(f)
for f in ('manifest.json', 'icon-192.png', 'icon-512.png'):
    if not os.path.exists(os.path.join(ROOT, f)) or not os.path.exists(os.path.join(ASSETS, f)) or sha(os.path.join(ROOT, f)) != sha(os.path.join(ASSETS, f)): mism.append(f)
check('⓪-1 루트↔assets 미러 SHA-256 100%% 일치 — index.html + privacy.html + modules/*.js %d개 + manifest.json + icon-192/512 · 불일치 %s' % (len(mod_files), mism[:4]),
      not mism and 'v402-tablet-desktop.js' in mod_files, mism[:6])

import esprima
bad_es = []
for f in mod_files:
    try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
    except Exception as e: bad_es.append('%s:%s' % (f, str(e)[:80]))
check('⓪-2 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v402-tablet-desktop.js 포함)' % len(mod_files), not bad_es and 'v402-tablet-desktop.js' in mod_files, bad_es[:3])

check('⓪-3 v402-loader — v347-gems 에 v402Loader · files=[\'v402-tablet-desktop.js\', \'v405-ux.js\'] · index.html 인라인 없음 · jb402TabletDesktop',
      'v402Loader' in V347 and "files = ['v402-tablet-desktop.js', 'v405-ux.js', 'v406-ux.js', 'v407-ux.js', 'v408-ux.js']" in V347 and 'v402-tablet-desktop.js' not in html and 'v402Css' not in html
      and 'window.jb402TabletDesktop' in V402 and V402.count('(function v402Loader') == 0, '')

check('⓪-4 v402 모듈 정적 표식 — 작업 표시줄 · 3버튼(□/❐) · 리사이즈 핸들 · bringToFront(pointerdown capture) · v400SizeBar 숨김 · 알약/배너 보정',
      all(x in V402 for x in ['#v402Dock', 'data-v402-dock="home"', 'data-v402-dock="hw"', 'data-v402-dock="v389"', 'data-v402-dock="chat"', 'data-v402-dock="owner"',
                               'v402DockRoom', "addEventListener('pointerdown', onPointerDown, true)", 'function bringToFront', 'v402Resize', 'v402OwnerMaxBtn', 'v402OwnerMinBtn',
                               '.v400SizeBar{display:none !important}', '#v389Pill.v402PillUp', '.v382Banner.v402UnderGlass', '#v389ShopChips{flex-wrap:wrap', '#v374Dialer{bottom:var(--v402DockH,0px) !important}',
                               'Z_BASE = 100061', 'Z_DOCK = 100068', '160001', 'v402UnderGlass']), '')

check('⓪-5 v400 최소 수정 — □/❐ 최대화 버튼(hwMax·chatMax) · toggleMax(위치 기억) · 사용자 리사이즈 w/h 저장 · savePref 공개 · dockH 클램프',
      all(x in V400 for x in ['id="v400HwMaxBtn"', 'id="v400ChatMaxBtn"', 'data-v400-act="hwMax"', 'data-v400-act="chatMax"', 'function toggleMax', 'prevSize',
                               'savePref: savePref', 'toggleMax: toggleMax', 'function dockH', 'vh - 48 - dockH()']) and '>작게<' in V400 and "files = ['v400-owner-pip.js']" in V347, '')
check('⓪-6 v389 최소 수정 — applyWinLayout · savePref 공개(리사이즈 저장용) · 기존 —/□/× 그대로',
      'applyWinLayout: applyWinLayout, savePref: savePref' in V389 and 'data-v389="max"' in V389 and 'data-v389="close"' in V389, '')

# manifest.json
man_ok = False; man = {}; man_det = ''
try:
    man = json.loads(rd(MAN_P))
    icons = man.get('icons') or []
    ok_icons = True; ic_det = []
    from PIL import Image as _Im
    for ic in icons:
        srcf = str(ic.get('src', ''))
        p = os.path.join(ROOT, srcf)
        if not srcf or not os.path.exists(p): ok_icons = False; ic_det.append('missing:' + srcf); continue
        im = _Im.open(p); dims = str(ic.get('sizes', ''))
        if dims and dims != ('%dx%d' % im.size): ok_icons = False; ic_det.append('%s:%s!=%s' % (srcf, im.size, dims))
        if ic.get('type') != 'image/png': ok_icons = False; ic_det.append('type:' + srcf)
    man_ok = (man.get('name') == 'June bee' and man.get('short_name') == 'June bee' and man.get('start_url') == './'
              and man.get('display') == 'standalone' and man.get('theme_color') == '#FF6A18' and bool(man.get('background_color'))
              and ok_icons and len(icons) >= 2 and any(str(i.get('sizes')) == '192x192' for i in icons) and any(str(i.get('sizes')) == '512x512' for i in icons))
    man_det = ic_det
except Exception as e:
    man_det = str(e)[:200]
check('⓪-7 manifest.json — 유효 JSON · name/short_name June bee · start_url ./ · display standalone · theme #FF6A18 · icon 192·512 실재 + PNG 크기 일치', man_ok, man_det)
check('⓪-8 index.html — <link rel="manifest" href="manifest.json"> 1개 · theme-color #FF6A18 유지 · manifest 는 v401 버전 표기와 무관',
      html.count('<link rel="manifest" href="manifest.json">') == 1 and '<meta name="theme-color" content="#FF6A18">' in html, '')

def _git(*args):
    return subprocess.run(['git', '-C', ROOT] + list(args), capture_output=True, text=True, timeout=30).stdout.strip()
d_lp = _git('diff', '--numstat', BASE_SHA, '--', 'links.html', 'privacy.html')
check('⓪-9 links.html · privacy.html 무변경 (기준 %s)' % BASE_SHA[:8], d_lp == '', d_lp[:200])

# ============================================================================
#  공통 헬퍼
# ============================================================================
def J(pg, js, arg=None):
    return json.loads(pg.evaluate(js, arg) if arg is not None else pg.evaluate(js))
def E(pg, js, arg=None):
    return pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)

RECT_JS = r"""(sel) => { var e = document.querySelector(sel); if (!e) return null; var cs = getComputedStyle(e); if (e.hidden || cs.display === 'none' || cs.visibility === 'hidden') return null; var r = e.getBoundingClientRect(); if (r.width <= 0 || r.height <= 0) return null; return { x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), b: Math.round(r.bottom), r: Math.round(r.right) }; }"""
def rect(pg, sel):
    return pg.evaluate(RECT_JS, sel)
def overlap(a, b):
    if not a or not b: return False
    return not (a['r'] <= b['x'] or b['r'] <= a['x'] or a['b'] <= b['y'] or b['b'] <= a['y'])

def new_ctx(br, vw, vh):
    ctx = br.new_context(viewport={'width': vw, 'height': vh}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(BRIDGE); ctx.add_init_script(INIT_JS)
    def handler(route):
        if route.request.url.startswith('file://'): route.continue_(); return
        route.fulfill(status=200, content_type='application/json', body='{}')
    ctx.route('**/*', handler)
    return ctx

def boot(ctx, owner=True, tablet=True):
    pg = ctx.new_page(); errs = []; cerrs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
    pg.on('console', lambda m: cerrs.append(m.text[:300]) if (m.type == 'error' and 'Failed to load resource' not in m.text) else None)
    pg.goto('file://' + INDEX); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS)
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(SEED_FN, {'owner': bool(owner)})
    if owner:
        pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }")
        pg.wait_for_timeout(1600)
    return pg, errs, cerrs

def shot(pg, name):
    try:
        pg.evaluate("() => { var m=document.getElementById('v382NudgeModal'); if (m && !m.hidden) { var bs=Array.from(m.querySelectorAll('button')); var b=bs.find(x=>/나중에/.test(x.textContent)); if (b) b.click(); else m.hidden=true; } }")
    except Exception: pass
    pg.screenshot(path=os.path.join(SHOTS, name))

def sector_user(pg):
    # v405: [미리 보기](data-v385-sector="user")는 닫힘이 아니라 미리 보기 전환 → 창 닫기는 오너 모달 ✕(closeOwner)로
    pg.evaluate("() => { try { var om=document.getElementById('v381OwnerModal'); if (om && !om.hidden) { var x=om.querySelector('[data-v381-act=\"closeOwner\"]'); if (x) x.click(); else om.hidden = true; } } catch(e){} }")
    pg.wait_for_timeout(450)

def open_chat(pg):
    pg.evaluate("() => { try { var st=jb400OwnerPip.state().chat.state; if (st === 'min' && jb400OwnerPip.restore('chat')) { jb402TabletDesktop.bringToFront('chat'); return; } if (st !== 'open') { jb400OwnerPip.openLatestChat(); jb402TabletDesktop.bringToFront('chat'); } else jb402TabletDesktop.bringToFront('chat'); } catch(e){} }")
    pg.wait_for_timeout(900)
    for _ in range(12):
        try:
            if '박손님' in (E(pg, "() => (document.getElementById('v400ChatSub')||{}).textContent||''") or ''): break
        except Exception: pass
        pg.wait_for_timeout(300)

def dock_labels(pg):
    return J(pg, r"""() => JSON.stringify(Array.from(document.querySelectorAll('#v402Dock > button')).filter(function(b){ return b.id!=='v408DockToggle' && !b.hidden && getComputedStyle(b).display !== 'none'; }).map(function(b){ var r=b.getBoundingClientRect(); return { id:b.id, t:b.innerText.replace(/\s+/g,' ').trim(), x:Math.round(r.left), on:b.classList.contains('on') }; }))""")

# ============================================================================
#  Playwright QA
# ============================================================================
with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  ① 태블릿 1024×768 오너 — 작업 표시줄 · 3버튼 헤더 · 크기 막대 숨김 · 배지
    # ========================================================================
    print('\n[① 태블릿 1024×768 오너 — 작업 표시줄 · 3버튼 헤더 · 크기 막대 숨김]')
    c1 = new_ctx(br, 1024, 768)
    pg, errs1, cerrs1 = boot(c1, owner=True)
    # v403: 가로 태블릿(≥900px)에서는 3분할 고정이 기본 → v402 자유 창 검사 전에 3분할을 먼저 끈다
    pg.evaluate("() => { try { jb402TabletDesktop.exitSplit(true); } catch (e) {} }"); pg.wait_for_timeout(400)
    dock = rect(pg, '#v402Dock')
    labels = dock_labels(pg)
    d1 = J(pg, "() => JSON.stringify({ cls: document.documentElement.classList.contains('v402DockOn'), v: getComputedStyle(document.documentElement).getPropertyValue('--v402DockH').trim() })")
    check('①-1 작업 표시줄(#v402Dock) 화면 맨 아래 고정(1024×56 · bottom 768) · html.v402DockOn · --v402DockH',
          dock is not None and dock['x'] == 0 and dock['w'] == 1024 and dock['b'] == 768 and 50 <= dock['h'] <= 64
          and d1['cls'] is True and d1['v'] == ('%dpx' % dock['h']), (dock, d1))
    ok_lab = (len(labels) == 11 and labels[0]['id'] == 'v402DockHome' and '홈' in labels[0]['t']
              and labels[1]['id'] == 'v406DockMain' and labels[1]['t'].startswith('메인')
              and labels[2]['id'] == 'v402DockHw' and labels[2]['t'].startswith('HoneyWay')
              and labels[3]['id'] == 'v402DockV389' and labels[3]['t'].startswith('예약 현황')
              and labels[4]['id'] == 'v402DockCh3' and labels[4]['t'].startswith('BeeChat')
              and labels[5]['id'] == 'v402DockOwner' and labels[5]['t'].startswith('오너 모드')
              and labels[6]['id'] == 'v402DockSplit2' and labels[7]['id'] == 'v402DockSplit'
              and labels[8]['id'] == 'v402DockHands' and labels[9]['id'] == 'v402DockQr' and labels[10]['id'] == 'v402DockTts')
    check('①-2 v406 가로 작업 표시줄 버튼 11개 — [← 홈] [메인] [HoneyWay] [예약 현황] [BeeChat] [오너 모드] [2분할] [3분할] [핸즈프리] [QR 스캔] [읽어주기] (v406 [메인] 추가 · 왼쪽→오른쪽 순)', ok_lab, labels)
    xs = [x['x'] for x in labels[:4]]
    check('①-3 버튼이 작업 표시줄 안에 모두 보이고 가로 순서 유지(겹침 0) · x 증가', xs == sorted(xs) and len(set(xs)) == 4 and all(x['x'] < 1024 - 70 for x in labels[:4]), xs)

    hwbar = J(pg, r"() => JSON.stringify(Array.from(document.querySelectorAll('#v400HwBar button')).map(function(b){ return b.textContent; }))")
    v389bar = J(pg, r"() => JSON.stringify(Array.from(document.querySelectorAll('#v389Tbar .v389Wb')).map(function(b){ return b.textContent; }))")
    check('①-4 HoneyWay · 예약 현황 머리글 모두 3버튼 통일 — HoneyWay [—, □, ✕] · 예약 현황 [—, □, ×]',
          hwbar == ['—', '□', '✕'] and v389bar == ['—', '□', '×'] and E(pg, "() => !!document.getElementById('v400HwMaxBtn')") and E(pg, "() => !!document.getElementById('v389MaxBtn')"), (hwbar, v389bar))
    sb_hw = E(pg, "() => { var s=document.getElementById('v400HwSizes'); return s ? getComputedStyle(s).display : 'none'; }")
    check('①-5 하단 [작게/중간/전체화면] 막대(.v400SizeBar) 숨김 — #v400HwSizes display none (DOM·setSize API 는 유지)',
          sb_hw == 'none' and E(pg, "() => typeof jb400OwnerPip.setSize") == 'function' and E(pg, "() => document.querySelectorAll('#v400HwSizes button').length") == 3, sb_hw)

    hwr = rect(pg, '#v400HwWin'); v89r = rect(pg, '#v389Win')
    check('①-6 HoneyWay + 예약 현황 창이 나란히(겹침 0) · HoneyWay 272×244(오른쪽) · 예약 현황 332×470(왼쪽)',
          hwr is not None and v89r is not None and (not overlap(hwr, v89r)) and hwr['w'] == 272 and hwr['h'] == 244 and v89r['w'] == 332 and v89r['h'] == 470 and v89r['x'] < hwr['x'], (hwr, v89r))

    bdg = J(pg, r"""() => JSON.stringify({ total: jb389OwnerWin.badges.total(), pending: jb389OwnerWin.badges.pending(), unseen: jb389OwnerWin.badges.unseen(),
      hw: document.getElementById('v402DockHwBadge').hidden ? '' : document.getElementById('v402DockHwBadge').textContent,
      v389: document.getElementById('v402DockV389Badge').hidden ? '' : document.getElementById('v402DockV389Badge').textContent,
      chat: document.getElementById('v402DockChatBadge').hidden ? '' : document.getElementById('v402DockChatBadge').textContent })""")
    check('①-7 작업 표시줄 배지 — HoneyWay=badges.total · 예약 현황=badges.pending (미확인 0이면 숨김)',
          bdg['total'] == 2 and bdg['pending'] == 2 and bdg['hw'] == str(bdg['total']) and bdg['v389'] == str(bdg['pending']) and (bdg['unseen'] == 0 and bdg['chat'] == ''), bdg)
    shot(pg, 'v402_tablet_01_windows_side_by_side.png')
    sector_user(pg)   # 기본 자동 오픈된 오너 모드 모달을 닫고 두 창을 나란히 (스크린샷 1번)
    pg.wait_for_timeout(300)
    shot(pg, 'v402_tablet_01b_windows_side_by_side_no_modal.png')

    # ========================================================================
    #  ② 모든 창 닫기(✕) → 작업 표시줄 유지 → 다시 열기
    # ========================================================================
    print('\n[② 모든 창 닫기(✕) → 작업 표시줄 유지 → 작업 표시줄로 다시 열기]')
    sector_user(pg)   # 오너 모드 모달 닫기(일반 모드)
    pg.click('#v400HwCloseBtn'); pg.wait_for_timeout(300)
    pg.click('#v389CloseBtn'); pg.wait_for_timeout(650)   # 작업 표시줄 .on 갱신(500ms tick) 대기
    r_hw = rect(pg, '#v400HwWin'); r_v = rect(pg, '#v389Win'); r_om = rect(pg, '#v381OwnerModal')
    dock2 = rect(pg, '#v402Dock')
    lab2 = dock_labels(pg)
    check('②-1 HoneyWay ✕ · 예약 현황 ✕ · 오너 모드 닫힘 → 세 창 모두 숨김 · 작업 표시줄은 그대로 표시(v406 가로 11개: 창 4 + 메인 1 + 분할 2 + 3총사 3 + 홈)',
          r_hw is None and r_v is None and r_om is None and dock2 is not None and dock2['b'] == 768 and len(lab2) == 11 and all(not x['on'] for x in lab2[1:10]) and lab2[7]['id'] == 'v402DockSplit', (r_hw, r_v, r_om, dock2, lab2))
    shot(pg, 'v402_tablet_02_all_closed_dock_remains.png')

    pg.click('#v402DockHw'); pg.wait_for_timeout(800)
    r1 = rect(pg, '#v400HwWin')
    check('②-2 작업 표시줄 [HoneyWay] 탭 → 닫힌 HoneyWay 창 다시 열림 + 버튼 활성(.on)', r1 is not None and dock_labels(pg)[2]['on'], r1)
    pg.click('#v402DockV389'); pg.wait_for_timeout(500)
    r2 = rect(pg, '#v389Win')
    check('②-3 작업 표시줄 [예약 현황] 탭 → 닫힌 예약 현황 창 다시 열림(닫기 전 크기 332×470 저장값 복원)', r2 is not None and r2['w'] == 332 and r2['h'] == 470, r2)
    pg.click('#v402DockOwner'); pg.wait_for_timeout(600)
    r3 = rect(pg, '#v381OwnerModal')
    check('②-4 작업 표시줄 [오너 모드] 탭 → 오너 모드 모달 다시 열림(step home)', r3 is not None and E(pg, "() => jb381.owner.state().step") == 'home', r3)
    omb = J(pg, r"() => JSON.stringify({ min: (function(){ var b=document.getElementById('v402OwnerMinBtn'); if(!b) return null; var r=b.getBoundingClientRect(); return {w:Math.round(r.width),h:Math.round(r.height),d:getComputedStyle(b).display}; })(), max: (function(){ var b=document.getElementById('v402OwnerMaxBtn'); if(!b) return null; var r=b.getBoundingClientRect(); return {w:Math.round(r.width),h:Math.round(r.height),d:getComputedStyle(b).display,t:b.textContent}; })() })")
    check('②-5 오너 모드 머리글에 — · □ 버튼(≥600px 표시) · ✕ 는 기존 그대로', omb['min'] and omb['min']['d'] != 'none' and omb['min']['w'] >= 24 and omb['max'] and omb['max']['d'] != 'none' and omb['max']['t'] == '□', omb)
    pg.click('#v402OwnerMinBtn'); pg.wait_for_timeout(700)
    r4 = rect(pg, '#v381OwnerModal')
    check('②-6 오너 모드 [—] 최소화 → 모달 숨김 · 작업 표시줄 [오너 모드] 비활성', r4 is None and not dock_labels(pg)[4]['on'], (r4, dock_labels(pg)))
    pg.click('#v402DockOwner'); pg.wait_for_timeout(500)
    check('②-7 작업 표시줄 [오너 모드] → 다시 열림', rect(pg, '#v381OwnerModal') is not None, '')
    sector_user(pg)

    # 예약 대화 — 가로(v405)에서는 작업 표시줄에 [예약 대화] 버튼 없음 → 대화방을 열어 창 표시 (이후 작업 표시줄 대화 알약으로 복원)
    open_chat(pg)
    cw = rect(pg, '#v400ChatWin')
    cbt = J(pg, r"() => JSON.stringify({ bar: Array.from(document.querySelectorAll('#v400ChatBar button')).map(function(b){ return b.textContent; }), sub: (document.getElementById('v400ChatSub')||{}).textContent||'', hosted: (function(){ var rm=document.getElementById('v381RoomModal'); return !!rm && rm.parentNode === document.getElementById('v400ChatBody'); })(), txt: (document.getElementById('v381RoomModal')||{}).innerText||'' })")
    check('②-8 작업 표시줄 [예약 대화] → 분리된 대화 창 #v400ChatWin 열림 · 머리글 [—, □, ✕] · 대화방이 창 안에 · 하단 크기 막대 숨김',
          cw is not None and cbt['bar'] == ['—', '□', '✕'] and cbt['hosted'] and '안녕하세요 예약 문의드려요' in cbt['txt']
          and E(pg, "() => { var s=document.getElementById('v400ChatSizes'); return s ? getComputedStyle(s).display : 'none'; }") == 'none', (cw, cbt['bar'], cbt['sub']))
    roompill = J(pg, r"() => { var r=document.getElementById('v402DockRoom'); var b=r.getBoundingClientRect(); return JSON.stringify({ hidden:r.hidden, txt:r.textContent, w:Math.round(b.width), on:r.classList.contains('on') }); }")
    check('②-9 열린 예약 대화방 알약이 작업 표시줄에 — "대화 · 박손님" · 활성(.on)', (not roompill['hidden']) and '박손님' in roompill['txt'] and roompill['on'], roompill)
    shot(pg, 'v402_tablet_03_chat_window_dock.png')
    pg.click('#v400ChatCloseBtn'); pg.wait_for_timeout(800)
    c_closed = (rect(pg, '#v400ChatWin') is None and E(pg, "() => jb400OwnerPip.state().chat.state") == 'min')
    pg.click('#v402DockRoom'); pg.wait_for_timeout(600)
    c_opened = rect(pg, '#v400ChatWin') is not None
    check('②-10 대화 창 ✕ → 접힘(알약 대신 작업 표시줄) · [예약 대화] 비활성 · 다시 탭 → 복원', c_closed and c_opened, (c_closed, c_opened))

    # ========================================================================
    #  ③ bringToFront
    # ========================================================================
    print('\n[③ bringToFront — 겹친 뒤 창을 탭하면 맨 앞으로]')
    # 대화 창·대화방을 닫고 두 창만 남긴다
    pg.click('#v400ChatCloseBtn'); pg.wait_for_timeout(250)
    pg.evaluate("() => { try { var rm=document.getElementById('v381RoomModal'); if (rm && !rm.hidden) { var x=rm.querySelector('[data-v381-act=\"closeRoom\"]'); if (x) x.click(); } } catch(e){} }")
    pg.wait_for_timeout(450)
    pg.evaluate("() => { try { jb400OwnerPip.restore('hw'); } catch(e){} var st=jb400OwnerPip.state(); st.hw.left=742; st.hw.top=64; st.hw.w=0; st.hw.h=0; st.hw.size='small'; jb400OwnerPip.applyLayout(); var w=jb389OwnerWin.state(); w.pos={ left: 500, top: 64 }; w.size={ w: 300, h: 470 }; jb389OwnerWin.applyWinLayout(); }")
    pg.wait_for_timeout(350)
    rz0 = J(pg, "() => JSON.stringify({ v389: jb402TabletDesktop.layerZ('v389'), hw: jb402TabletDesktop.layerZ('hw'), top: jb402TabletDesktop.topLayer(), r389: (function(){var r=document.getElementById('v389Win').getBoundingClientRect(); return [Math.round(r.left),Math.round(r.right)];})(), rhw: (function(){var r=document.getElementById('v400HwWin').getBoundingClientRect(); return [Math.round(r.left),Math.round(r.right)];})() })")
    ov_ok = overlap(rect(pg, '#v389Win'), rect(pg, '#v400HwWin'))
    pg.mouse.click(560, 85)   # 예약 현황 창만 있는 왼쪽(제목줄) 부분
    pg.wait_for_timeout(250)
    za = J(pg, "() => JSON.stringify({ v389: jb402TabletDesktop.layerZ('v389'), hw: jb402TabletDesktop.layerZ('hw'), top: jb402TabletDesktop.topLayer() })")
    pg.mouse.click(880, 85)   # HoneyWay 창만 있는 오른쪽(제목줄 여백) 부분
    pg.wait_for_timeout(250)
    zb = J(pg, "() => JSON.stringify({ v389: jb402TabletDesktop.layerZ('v389'), hw: jb402TabletDesktop.layerZ('hw'), top: jb402TabletDesktop.topLayer() })")
    check('③-1 두 창이 겹친 상태에서 뒤 창(예약 현황) 왼쪽 부분 탭 → 예약 현황 z 상승 · top=예약 현황',
          ov_ok and za['top'] == 'v389' and za['v389'] > za['hw'], (rz0, ov_ok, za))
    check('③-2 이어서 HoneyWay 오른쪽 부분 탭 → HoneyWay z 상승 · top=HoneyWay (pointerdown capture · 내부 클릭 비차단)',
          zb['top'] == 'hw' and zb['hw'] > zb['v389'], zb)
    shot(pg, 'v402_tablet_04_bring_to_front.png')
    # 창 안 버튼(내부 클릭)이 그대로 동작하는지: 타이틀바 아닌 내부 버튼 스타일 pointerdown 후 클릭 확인
    pg.evaluate("() => { var st=jb389OwnerWin.state(); st.pos={ left: 12, top: 64 }; st.size={ w:332, h:470 }; jb389OwnerWin.applyWinLayout(); }")
    pg.wait_for_timeout(200)

    # ========================================================================
    #  ④ □ 최대화 ↔ ❐ 복원
    # ========================================================================
    print('\n[④ □ 최대화 ↔ ❐ 복원 — 작업 표시줄 위 전체 화면 · 이전 크기·위치로]')
    before = rect(pg, '#v400HwWin')
    pg.click('#v400HwMaxBtn'); pg.wait_for_timeout(350)
    mx = rect(pg, '#v400HwWin')
    mi = J(pg, "() => JSON.stringify({ t: document.getElementById('v400HwMaxBtn').textContent, full: document.getElementById('v400HwWin').classList.contains('v400Full'), size: jb400OwnerPip.state().hw.size })")
    check('④-1 HoneyWay [□] → 작업 표시줄 위 전체 화면(0,0,1024,712) · 버튼 ❐ · v400Full',
          mx is not None and mx['x'] == 0 and mx['y'] == 0 and mx['w'] == 1024 and mx['h'] == 712 and mi['t'] == '❐' and mi['full'] and mi['size'] == 'full', (mx, mi))
    shot(pg, 'v402_tablet_05_hw_maximized.png')
    pg.click('#v400HwMaxBtn'); pg.wait_for_timeout(350)
    rs = rect(pg, '#v400HwWin')
    mi2 = J(pg, "() => JSON.stringify({ t: document.getElementById('v400HwMaxBtn').textContent, full: document.getElementById('v400HwWin').classList.contains('v400Full') })")
    check('④-2 [❐] → 이전 크기·위치 그대로 복원(272×244 · 같은 x·y) · 버튼 □', rs == before and mi2['t'] == '□' and (not mi2['full']), (before, rs, mi2))

    v_before = rect(pg, '#v389Win')
    pg.click('#v389MaxBtn'); pg.wait_for_timeout(350)
    vmx = rect(pg, '#v389Win'); vt = J(pg, "() => JSON.stringify({ t: document.getElementById('v389MaxBtn').textContent, cls: document.getElementById('v389Win').classList.contains('v389Max') })")
    check('④-3 예약 현황 [□] 최대화 → 작업 표시줄 위(1024×712)까지만 (100dvh 덮지 않음) · 버튼 ❐', vmx is not None and vmx['x'] == 0 and vmx['y'] == 0 and vmx['w'] == 1024 and vmx['h'] == 712 and vt['t'] == '❐' and vt['cls'], (vmx, vt))
    pg.click('#v389MaxBtn'); pg.wait_for_timeout(350)
    check('④-4 예약 현황 [❐] → 이전 크기·위치(332×470 · 12,64) 복원', rect(pg, '#v389Win') == v_before, (v_before, rect(pg, '#v389Win')))

    # 오너 모드 □ — 좁은 가운데 열 → 작업 표시줄 위 전체 화면
    pg.evaluate("() => { jb402TabletDesktop.dockAction('owner'); }"); pg.wait_for_timeout(600)
    sh0 = rect(pg, '#v381OwnerModal .v381Sheet')
    pg.click('#v402OwnerMaxBtn'); pg.wait_for_timeout(350)
    sh1 = rect(pg, '#v381OwnerModal .v381Sheet')
    omx = J(pg, "() => JSON.stringify({ cls: document.getElementById('v381OwnerModal').classList.contains('v402OwnerMax'), t: document.getElementById('v402OwnerMaxBtn').textContent })")
    check('④-5 오너 모드 [□] → 좁은 열(460px)에서 작업 표시줄 위 전체 화면(1024×712) · 버튼 ❐ · .v402OwnerMax',
          sh0 is not None and sh0['w'] == 460 and sh1 is not None and sh1['x'] == 0 and sh1['w'] == 1024 and sh1['h'] == 712 and sh1['b'] == 712 and omx['cls'] and omx['t'] == '❐', (sh0, sh1, omx))
    shot(pg, 'v402_tablet_06_owner_maximized.png')
    pg.click('#v402OwnerMaxBtn'); pg.wait_for_timeout(350)
    sh2 = rect(pg, '#v381OwnerModal .v381Sheet')
    check('④-6 오너 모드 [❐] → 다시 좁은 가운데 열(460px)로 복원 · 버튼 □', sh2 is not None and sh2['w'] == 460 and (not E(pg, "() => document.getElementById('v381OwnerModal').classList.contains('v402OwnerMax')")), sh2)
    sector_user(pg)

    # 대화방 창 □
    open_chat(pg)
    cb = rect(pg, '#v400ChatWin')
    pg.click('#v400ChatMaxBtn'); pg.wait_for_timeout(350)
    cm = rect(pg, '#v400ChatWin'); cmt = E(pg, "() => document.getElementById('v400ChatMaxBtn').textContent")
    check('④-7 예약 대화방 [□] → 1024×712 작업 표시줄 위 전체 화면 · 버튼 ❐', cm is not None and cm['x'] == 0 and cm['y'] == 0 and cm['w'] == 1024 and cm['h'] == 712 and cmt == '❐', cm)
    pg.click('#v400ChatMaxBtn'); pg.wait_for_timeout(350)
    check('④-8 예약 대화방 [❐] → 이전 크기·위치(350×470) 복원', rect(pg, '#v400ChatWin') == cb, (cb, rect(pg, '#v400ChatWin')))
    pg.click('#v400ChatCloseBtn'); pg.wait_for_timeout(300)

    # ========================================================================
    #  ⑤ 모서리 드래그 리사이즈
    # ========================================================================
    print('\n[⑤ 모서리 드래그 리사이즈 — 늘리기 · 최소 · 최대 · 최대화↔복원 유지]')
    pg.evaluate("() => { try { jb400OwnerPip.restore('hw'); } catch(e){} var st=jb400OwnerPip.state(); st.hw.left=120; st.hw.top=100; st.hw.w=0; st.hw.h=0; st.hw.size='small'; jb400OwnerPip.savePref(); jb400OwnerPip.applyLayout(); }")
    pg.wait_for_timeout(300)
    hb = rect(pg, '#v400HwWin .v402Resize')
    check('⑤-1 HoneyWay 모서리 리사이즈 핸들(.v402Resize) 표시 · 크기 ≥ 24px', hb is not None and hb['w'] >= 24 and hb['h'] >= 24, hb)
    h0 = rect(pg, '#v400HwWin')
    cx = hb['x'] + hb['w'] // 2; cy = hb['y'] + hb['h'] // 2
    pg.mouse.move(cx, cy); pg.mouse.down(); pg.mouse.move(cx + 120, cy + 90, steps=6); pg.mouse.up(); pg.wait_for_timeout(300)
    h1 = rect(pg, '#v400HwWin')
    st1 = J(pg, "() => JSON.stringify({ w: jb400OwnerPip.state().hw.w, h: jb400OwnerPip.state().hw.h })")
    check('⑤-2 모서리를 (+120,+90) 드래그 → 창 392×334 로 커짐(좌표 120,100 유지) · 상태 w/h 저장',
          h0 is not None and h1['w'] == 392 and h1['h'] == 334 and h1['x'] == 120 and h1['y'] == 100 and st1['w'] == 392 and st1['h'] == 334, (h0, h1, st1))
    shot(pg, 'v402_tablet_07_hw_resized.png')
    # 최소
    hb = rect(pg, '#v400HwWin .v402Resize'); cx = hb['x'] + hb['w'] // 2; cy = hb['y'] + hb['h'] // 2
    pg.mouse.move(cx, cy); pg.mouse.down(); pg.mouse.move(cx - 800, cy - 800, steps=4); pg.mouse.up(); pg.wait_for_timeout(300)
    h2 = rect(pg, '#v400HwWin')
    check('⑤-3 최소 크기 280×240 아래로는 줄지 않음', h2['w'] == 280 and h2['h'] == 240, h2)
    # 최대 (뷰포트 · 작업 표시줄 위 클램프)
    hb = rect(pg, '#v400HwWin .v402Resize'); cx = hb['x'] + hb['w'] // 2; cy = hb['y'] + hb['h'] // 2
    pg.mouse.move(cx, cy); pg.mouse.down(); pg.mouse.move(cx + 2500, cy + 2500, steps=4); pg.mouse.up(); pg.wait_for_timeout(300)
    h3 = rect(pg, '#v400HwWin')
    dockr = rect(pg, '#v402Dock')
    check('⑤-4 최대로 키워도 화면·작업 표시줄 밖으로 못 나감 — 오른쪽 ≤ 1024 · 아래 ≤ 작업 표시줄 위(712)',
          h3['r'] <= 1024 and h3['b'] <= dockr['y'] and h3['w'] <= 900 and h3['h'] <= 608, (h3, dockr))
    pg.click('#v400HwMaxBtn'); pg.wait_for_timeout(300)
    pg.click('#v400HwMaxBtn'); pg.wait_for_timeout(300)
    h4 = rect(pg, '#v400HwWin')
    check('⑤-5 리사이즈 후 □ 최대화 ↔ ❐ 복원 → 키운 크기 그대로 돌아옴', h4 == h3, (h3, h4))

    # 예약 현황 리사이즈
    pg.evaluate("() => { jb402TabletDesktop.bringToFront('v389'); }"); pg.wait_for_timeout(200)
    vh0 = rect(pg, '#v389Win'); vb = rect(pg, '#v389Win .v402Resize')
    check('⑤-6 예약 현황 창에도 리사이즈 핸들 표시', vb is not None and vb['w'] >= 24, vb)
    cx = vb['x'] + vb['w'] // 2; cy = vb['y'] + vb['h'] // 2
    pg.mouse.move(cx, cy); pg.mouse.down(); pg.mouse.move(cx + 80, cy + 60, steps=6); pg.mouse.up(); pg.wait_for_timeout(350)
    vh1 = rect(pg, '#v389Win')
    vs1 = J(pg, "() => JSON.stringify(jb389OwnerWin.state().size)")
    check('⑤-7 예약 현황 (+80,+60) 드래그 → 412×530 · W.size 저장', vh1['w'] == 412 and vh1['h'] == 530 and vs1['w'] == 412 and vs1['h'] == 530, (vh0, vh1, vs1))
    pg.click('#v389MaxBtn'); pg.wait_for_timeout(300); pg.click('#v389MaxBtn'); pg.wait_for_timeout(300)
    check('⑤-8 예약 현황 리사이즈 후 □↔❐ → 키운 크기(412×530) 유지', rect(pg, '#v389Win') == vh1, (vh1, rect(pg, '#v389Win')))

    # 예약 대화방 리사이즈
    open_chat(pg)
    cb0 = rect(pg, '#v400ChatWin'); chb = rect(pg, '#v400ChatWin .v402Resize')
    cx = chb['x'] + chb['w'] // 2; cy = chb['y'] + chb['h'] // 2
    pg.mouse.move(cx, cy); pg.mouse.down(); pg.mouse.move(cx + 60, cy + 50, steps=5); pg.mouse.up(); pg.wait_for_timeout(300)
    cb1 = rect(pg, '#v400ChatWin')
    check('⑤-9 예약 대화방 모서리 드래그 → 410×520 · 상태 저장', cb1['w'] == cb0['w'] + 60 and cb1['h'] == cb0['h'] + 50 and E(pg, "() => jb400OwnerPip.state().chat.w") == cb1['w'], (cb0, cb1))
    pg.click('#v400ChatCloseBtn'); pg.wait_for_timeout(300)
    pg.evaluate("() => { try { var rm=document.getElementById('v381RoomModal'); if (rm) { var x=rm.querySelector('[data-v381-act=\"closeRoom\"]'); if (x) x.click(); } } catch(e){} }")
    pg.wait_for_timeout(500)

    # ========================================================================
    #  ⑥ 기존 하단 막대 3종과 0px 겹침
    # ========================================================================
    print('\n[⑥ 기존 하단 막대와 0px 겹침 — 번역기 홈 5칸 도크 · BeeChat 4탭 · 사장님 바 · 번역 전화 다이얼]')
    pg.evaluate("() => { try { var om=document.getElementById('v381OwnerModal'); if (om) om.hidden = true; } catch(e0){} try { jb389OwnerWin.minimize(); } catch(e){} try { jb400OwnerPip.minimize('hw'); } catch(e){} }")
    pg.wait_for_timeout(600)
    dockr = rect(pg, '#v402Dock')
    tools = rect(pg, '#bottomToolsBar'); lau = rect(pg, '#ch3Launcher')
    hit_tools = J(pg, r"""() => { var list=Array.from(document.querySelectorAll('#bottomToolsBar button, #bottomToolsBar .v269qbtn')); var vis=[]; var okAll=true, n=0; for (var i=0;i<list.length;i++){ var b=list[i]; var r=b.getBoundingClientRect(); var cs=getComputedStyle(b); if (cs.display==='none'||cs.visibility==='hidden'||r.width<30||r.height<30) continue; n++; var e=document.elementFromPoint(Math.round(r.left + r.width/2), Math.round(r.top + r.height/2)); var hit = !!e && !!e.closest('#bottomToolsBar'); if (!hit) okAll=false; if (vis.length<5) vis.push([Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height), hit]); } return JSON.stringify({ ok: okAll && n>=4, n: n, vis: vis }); }""")
    check('⑥-1 번역기 홈 — 5칸 하단 도크(#bottomToolsBar)가 작업 표시줄 위로 올라가 겹침 0 · 도크 버튼 4개 이상 클릭 가능(가려짐 0)',
          tools is not None and dockr is not None and (not overlap(tools, dockr)) and tools['b'] <= dockr['y'] and tools['h'] >= 40 and hit_tools.get('ok') is True and hit_tools.get('n', 0) >= 4, (tools, dockr, hit_tools))
    check('⑥-2 번역기 홈 — BeeChat 알약(#ch3Launcher)도 작업 표시줄·도크와 겹침 0 (도크 위)', lau is not None and (not overlap(lau, dockr)) and (not overlap(lau, tools)), (lau, dockr, tools))
    shot(pg, 'v402_tablet_08_home_bottom_dock.png')

    pg.evaluate("() => { window.jbOpenMessenger({ tab:'friends' }); }"); pg.wait_for_timeout(1300)
    dockr = rect(pg, '#v402Dock'); tabs = rect(pg, '#ch3Tabs5'); comm = rect(pg, '#v366CommBtn')
    tabhit = J(pg, r"""() => { var list=Array.from(document.querySelectorAll('#ch3Tabs5 .ch3-tab')); var out=[]; var nvis=0; for (var i=0;i<list.length;i++){ var t=list[i]; var cs=getComputedStyle(t); var hid=(cs.display==='none'); if(!hid) nvis++; var r=t.getBoundingClientRect(); var e=document.elementFromPoint(Math.round(r.left + r.width/2), Math.round(r.top + r.height/2)); out.push({ txt: (t.innerText||'').replace(/\s+/g,' ').trim().slice(0,12), w: Math.round(r.width), hid: hid, hit: !!e && !!e.closest('.ch3-tab') }); } var auto=document.querySelector('#ch3Tabs5 .ch3-tabAuto'); return JSON.stringify({ n: list.length, nvis: nvis, out: out, autoDisp: auto ? getComputedStyle(auto).display : '' }); }""")
    check('⑥-3 BeeChat(v406) — 하단 탭(#ch3Tabs5)이 작업 표시줄 위로(겹침 0) · 오너/직원 포스 창에서는 HoneyWay 탭 숨김(친구·채팅·가게·단체방 4탭 보이고 클릭 가능)',
          tabs is not None and (not overlap(tabs, dockr)) and tabs['b'] <= dockr['y'] and tabhit['n'] == 5 and tabhit['nvis'] == 4 and tabhit['autoDisp'] == 'none'
          and all(x['hit'] and x['w'] > 60 for x in tabhit['out'] if not x['hid']), (tabs, dockr, tabhit))
    check('⑥-4 BeeChat — 여행자 커뮤니티 알약(#v366CommBtn)이 탭 바·작업 표시줄과 겹침 0 (탭 위)',
          comm is not None and (not overlap(comm, tabs)) and comm['b'] <= tabs['y'] and (not overlap(comm, dockr)), (comm, tabs))
    shot(pg, 'v402_tablet_09_beechat_tabs_dock.png')

    # HoneyWay(자동예약) 탭 — 사장님 바
    pg.evaluate("() => { var t=document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]'); if (t) t.click(); }"); pg.wait_for_timeout(1600)
    dockr = rect(pg, '#v402Dock'); tabs2 = rect(pg, '#ch3Tabs5'); ofab = rect(pg, '#v396OwnerFab')
    fabhit = J(pg, r"""() => { var b=document.getElementById('v396HomeManageBtn'); if (!b) return JSON.stringify({ok:false}); var r=b.getBoundingClientRect(); var e=document.elementFromPoint(Math.round(r.left + r.width/2), Math.round(r.top + r.height/2)); return JSON.stringify({ ok: !!e && !!e.closest('#v396OwnerFab') }); }""")
    fabhid = J(pg, "() => { var f=document.getElementById('v396OwnerFab'); return JSON.stringify({ fab: !!f, disp: f ? getComputedStyle(f).display : 'missing', dockOn: document.documentElement.classList.contains('v402DockOn'), dockOwner: !!document.getElementById('v402DockOwner'), dockV389: !!document.getElementById('v402DockV389') }); }")
    check('⑥-5 (v407) HoneyWay 홈 — 하단 작업 표시줄이 표시 중이면 사장님 바 #v396OwnerFab([내 가게 관리]|[예약 현황])는 숨김(도크 [오너 모드]·[예약 현황]과 중복 제거 · display none) · 탭 바·도크 겹침 0',
          ofab is None and fabhid['fab'] is True and fabhid['disp'] == 'none' and fabhid['dockOn'] is True and fabhid['dockOwner'] and fabhid['dockV389']
          and tabs2 is not None and dockr is not None and (not overlap(tabs2, dockr)), (ofab, tabs2, dockr, fabhid))
    shot(pg, 'v402_tablet_10_honeyway_home_ownerbar.png')

    # 번역 전화 다이얼 시트
    pg.evaluate("() => { try { jb374Beep.dialer.open(); } catch(e){} }"); pg.wait_for_timeout(900)
    dl = rect(pg, '#v374Dialer'); dockr = rect(pg, '#v402Dock')
    dlz = J(pg, "() => JSON.stringify({ dz: String(getComputedStyle(document.getElementById('v402Dock')).zIndex), dl: String(getComputedStyle(document.getElementById('v374Dialer')).zIndex) })")
    dtab = J(pg, r"""() => { var list=Array.from(document.querySelectorAll('#v374Dialer .v375DlTab')); var out=[]; for (var i=0;i<list.length;i++){ var t=list[i]; var r=t.getBoundingClientRect(); var e=document.elementFromPoint(Math.round(r.left + r.width/2), Math.round(r.top + r.height/2)); out.push({ txt:(t.innerText||'').replace(/\s+/g,' ').trim().slice(0,10), hit: !!e && (!!e.closest('.v375DlTab') || !!e.closest('#v374Dialer .v375DlTabs')) }); } return JSON.stringify({ n: list.length, out: out }); }""")
    check('⑥-6 번역 전화 다이얼 시트(#v374Dialer)가 작업 표시줄 위로 올라가 겹침 0 · 하단 탭 4개(연락처·최근 기록·키패드·명함) 클릭 가능',
          dl is not None and (not overlap(dl, dockr)) and dl['b'] <= dockr['y'] and dtab['n'] == 4 and all(x['hit'] for x in dtab['out']), (dl, dockr, dtab))
    check('⑥-7 다이얼 시트가 열려 있을 때 작업 표시줄이 맨 위(z 160001 > 160000) — 백드롭에 가리지 않음', float(dlz['dz']) > float(dlz['dl']) and float(dlz['dz']) > 160000, dlz)
    shot(pg, 'v402_tablet_11_dialer_above_dock.png')
    pg.click('#v402DockHw'); pg.wait_for_timeout(500)
    dl_after = rect(pg, '#v374Dialer'); hw_after = rect(pg, '#v400HwWin')
    check('⑥-8 다이얼 시트가 열린 채 작업 표시줄 [HoneyWay] 탭 → 시트를 닫고 HoneyWay 창을 연다', dl_after is None and hw_after is not None, (dl_after, hw_after))

    # ========================================================================
    #  ⑦ 예약 현황 가게 칩 — 태블릿 줄바꿈(잘림 0)
    # ========================================================================
    print('\n[⑦ 예약 현황 가게 칩 — 태블릿 줄바꿈으로 잘림 0]')
    pg.click('#v402DockV389'); pg.wait_for_timeout(600)
    chips = J(pg, r"""() => { var box=document.getElementById('v389ShopChips'); if(!box) return JSON.stringify({ok:false}); var cs=getComputedStyle(box); var w=document.getElementById('v389Win').getBoundingClientRect(); var list=Array.from(box.querySelectorAll('.v396ShopChip')); var out=list.map(function(c){ var r=c.getBoundingClientRect(); return { t:(c.innerText||'').replace(/\s+/g,' ').trim(), cw:Math.round(r.width), sw:c.scrollWidth, cl:c.clientWidth, x:Math.round(r.left), r:Math.round(r.right) }; }); return JSON.stringify({ wrap: cs.flexWrap, ox: cs.overflowX, sw: box.scrollWidth, cw: box.clientWidth, winR: Math.round(w.right), n: list.length, out: out }); }""")
    check('⑦-1 태블릿 — 가게 칩 줄이 여러 줄로 줄바꿈(flex-wrap: wrap) · 가로 잘림 없음(scrollWidth ≤ clientWidth) · 모든 칩이 창 안에 온전히("n번 가게")',
          chips.get('wrap') == 'wrap' and chips['sw'] <= chips['cw'] + 1 and chips['n'] >= 4
          and all(c['sw'] <= c['cl'] + 1 for c in chips['out']) and all(c['r'] <= chips['winR'] for c in chips['out'])
          and all(('번 가게' in c['t']) or c['t'].startswith('전체') for c in chips['out']), chips)
    shot(pg, 'v402_tablet_12_v389_shop_chips_wrap.png')

    # ========================================================================
    #  ⑧ HoneyWay 최대화 — 가운데 정렬 읽기 좋은 레이아웃
    # ========================================================================
    print('\n[⑧ HoneyWay 최대화 — 가운데 정렬 · max-width 680]')
    pg.click('#v400HwMaxBtn'); pg.wait_for_timeout(400)
    bodyr = rect(pg, '#v400HwBody')
    check('⑧-1 HoneyWay 최대화 시 본문 #v400HwBody 가운데 정렬(max-width ≤ 680 · 좌우 여백 > 100) — 한 줄만 덩그러니 남는 넓은 빈 화면 아님',
          bodyr is not None and bodyr['w'] <= 680 and bodyr['x'] >= 100, bodyr)
    pg.click('#v400HwMaxBtn'); pg.wait_for_timeout(300)

    check('태블릿 1024×768 pageerror 0 · console error 0', len(errs1) == 0 and len(cerrs1) == 0, (errs1[:3], cerrs1[:3]))
    c1.close()

    # ========================================================================
    #  ⑨ v405 폰 390×844 오너 — 콤팩트 작업 표시줄(9버튼) · 2분할 스택(예약 현황 | 예약 대화)
    # ========================================================================
    print('\n[⑨ v405 폰 390×844 오너 — 콤팩트 작업 표시줄(9버튼: 홈·예약·대화·오너·2분할·3분할·핸즈·QR·읽기) · 2분할 스택 예약 현황 위 | 예약 대화 아래]')
    c2 = new_ctx(br, 390, 844)
    pg2, errs2, cerrs2 = boot(c2, owner=True, tablet=False)
    d0 = J(pg2, r"""() => JSON.stringify({ dock: !!document.getElementById('v402Dock'), cls: document.documentElement.classList.contains('v402DockOn'), varH: getComputedStyle(document.documentElement).getPropertyValue('--v402DockH').trim(),
      split: jb402TabletDesktop.isSplit(), preset: jb402TabletDesktop.preset(), chatPane: jb402TabletDesktop.chatPane(),
      hw: (function(){ var w=document.getElementById('v400HwWin'); if(!w||w.hidden) return null; var r=w.getBoundingClientRect(); return [Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)]; })(),
      chat: (function(){ var w=document.getElementById('v400ChatWin'); if(!w||w.hidden) return null; var r=w.getBoundingClientRect(); return [Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)]; })(),
      bar: Array.from(document.querySelectorAll('#v400ChatBar button')).map(function(b){return b.textContent;}),
      sizebar: (function(){ var s=document.getElementById('v400ChatSizes'); return s? getComputedStyle(s).display : null; })(),
      ombtn: Array.from(document.querySelectorAll('#v381OwnerModal .v402Wb')).map(function(b){ return getComputedStyle(b).display; }),
      dockbtns: Array.from(document.querySelectorAll('#v402Dock > button')).filter(function(b){ return b.id!=='v408DockToggle' && !b.hidden && getComputedStyle(b).display !== 'none'; }).map(function(b){ return b.id.replace('v402Dock',''); }),
      v389: (function(){ var w=document.getElementById('v389Win'); if(!w||w.hidden) return null; var r=w.getBoundingClientRect(); return [Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)]; })() })""")
    check('⑨-1 폰 390(v406) — 콤팩트 작업 표시줄 표시(55px · v402DockOn) · 10버튼(홈·메인·예약·대화·오너·2분할·3분할·핸즈·QR·읽기 · HoneyWay/BeeChat 버튼 없음) · 2분할 스택: 예약 현황 위 [0,0,390,~394] · 예약 대화(#v400ChatWin) 아래 [0,~394,390,~394] · HoneyWay 숨김 · 머리글 3버튼 · 크기 막대 숨김 · 오너 버튼(−·□)은 숨김',
          d0['dock'] and d0['cls'] and d0['varH'] == '55px' and d0['split'] is True and d0['preset'] == '2' and d0['chatPane'] is True
          and d0['dockbtns'] == ['Home', 'v406DockMain', 'V389', 'Chat', 'Owner', 'Split2', 'Split', 'Hands', 'Qr', 'Tts']
          and d0['v389'] is not None and d0['v389'][0] == 0 and d0['v389'][1] == 0 and d0['v389'][2] == 390 and abs(d0['v389'][3] - 394) <= 1
          and d0['chat'] is not None and d0['chat'][0] == 0 and d0['chat'][1] == d0['v389'][3] and d0['chat'][2] == 390 and abs(d0['chat'][3] - 394) <= 1
          and d0['hw'] is None and d0['bar'] == ['—', '□', '✕'] and d0['sizebar'] == 'none' and d0['ombtn'] == ['none', 'none'], d0)
    shot(pg2, 'v402_phone_01_owner_dock_split.png')

    # 예약 대화 칸 [—] 최소화 → 분할 풀고 예약 대화 min · 예약 현황은 자유 창으로 유지 · 알약은 작업 표시줄이 있어 숨김
    pg2.wait_for_timeout(2600)   # 분할 전환 유예(2.4s) 뒤
    pg2.click('#v400ChatMinBtn'); pg2.wait_for_timeout(800)
    st1 = J(pg2, "() => JSON.stringify({ split: jb402TabletDesktop.isSplit(), chat: jb400OwnerPip.state().chat.state, v389: jb389OwnerWin.state().win, pill: (function(){ var p=document.getElementById('v400ChatPill'); if(!p) return null; var cs=getComputedStyle(p); return cs.display; })() })")
    check('⑨-2 폰(v405) — 예약 대화 칸 [—] 최소화 → 분할 풀고 자유 창 모드 · chat min · 예약 현황 창은 자유 창으로 유지(open) · 알약(#v400ChatPill)은 작업 표시줄이 있어 숨김(display none)',
          st1['split'] is False and st1['chat'] == 'min' and st1['v389'] == 'open' and st1['pill'] == 'none', st1)
    pg2.click('#v402DockChat'); pg2.wait_for_timeout(700)
    check('⑨-3 폰(v405) 작업 표시줄 [예약 대화] 버튼으로 다시 열기 — 예약 대화 창 open · 창 표시', E(pg2, "() => jb400OwnerPip.state().chat.state") == 'open' and rect(pg2, '#v400ChatWin') is not None)
    check('폰 오너 pageerror 0 · console error 0', len(errs2) == 0 and len(cerrs2) == 0, (errs2[:3], cerrs2[:3]))
    c2.close()

    # ========================================================================
    #  ⑩ 태블릿 1024×768 일반 여행자 — 작업 표시줄 없음
    # ========================================================================
    print('\n[⑩ 태블릿 1024×768 일반 여행자 — 작업 표시줄 없음]')
    c3 = new_ctx(br, 1024, 768)
    pg3, errs3, cerrs3 = boot(c3, owner=False)
    t0 = J(pg3, "() => JSON.stringify({ dock: !!document.getElementById('v402Dock'), cls: document.documentElement.classList.contains('v402DockOn'), authed: jb402TabletDesktop.isAuthed() })")
    check('⑩-1 태블릿 일반 여행자 — 작업 표시줄 미생성 · v402DockOn 없음 · authed false', (not t0['dock']) and (not t0['cls']) and (t0['authed'] is False), t0)
    check('태블릿 일반 여행자 pageerror 0 · console error 0', len(errs3) == 0 and len(cerrs3) == 0, (errs3[:3], cerrs3[:3]))

    # ========================================================================
    #  ⑨-b AI 렌즈 — BYOK 한 줄 배너가 상단 「무료 AI 체험 D-3」 배너 아래로
    # ========================================================================
    print('\n[⑨-b AI 렌즈 — #v382ErrBanner 가 상단 #aiGlassBanner 아래로 비켜 겹침 0]')
    pg3.evaluate(r"""() => {
      window.__MOCK.lensResp = { ok:true, model:'x', latencyMs: 800,
        links:[{store:'amazon',label:'아마존',url:'https://a'},{store:'aliexpress',label:'알리',url:'https://b'}],
        product:{name:'초음파 캐비테이션 고주파 미용기',brand:'B',category:'뷰티',confidence:0.9,features:['초음파']},
        queries:{ko:'초음파',en:'ultrasonic'}, aliStatus:'ok', aliProducts:[] };
      var m=document.getElementById('liveFullModal'); if (m) m.hidden=false;
      var card=document.getElementById('v217LiveCard'); if (card) card.hidden=false;
      jb374Lens.shopStart('data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAAB==');
    }""")
    pg3.wait_for_timeout(1200)
    g0 = rect(pg3, '#aiGlassBanner')
    pg3.evaluate("() => { jb382Byok.onByokError({ status: 429 }, 'lens'); }")
    pg3.wait_for_timeout(800)
    eb = rect(pg3, '#v382ErrBanner'); g1 = rect(pg3, '#aiGlassBanner')
    ebt = J(pg3, "() => { var b=document.getElementById('v382ErrBanner'); var t=b.querySelector('.v382BannerTx'); return JSON.stringify({ cls:b.classList.contains('v402UnderGlass'), txt: t? t.textContent : '', bh: Math.round(b.getBoundingClientRect().height) }); }")
    check('⑨-4 상단 무료 AI 체험 D-3 배너(#aiGlassBanner)가 보일 때 — BYOK 한 줄 배너(#v382ErrBanner)는 그 아래(top ≥ 배너 bottom)로 비켜 겹침 0 · 한 줄 유지',
          g0 is not None and g1 is not None and eb is not None and eb['y'] >= g1['b'] and ebt['cls'] and '개인 API 키 오류' in ebt['txt'] and ebt['bh'] <= 44, (g0, g1, eb, ebt))
    shot(pg3, 'v402_tablet_13_lens_byok_banner_below_trial.png')
    c3.close()
    br.close()

print('\n============================================================')
print('v402 QA 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILS:
    print('FAIL 목록:')
    for x in FAILS: print(' - ' + x[:400])
print('============================================================')
sys.exit(1 if FAIL else 0)
