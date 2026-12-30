#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v404 (1.0.204 / 404) QA — 가로·세로 포스 창 [2분할] ↔ [3분할] · [← 홈] ↔ [포스] · 하단 3총사(핸즈프리 · QR 스캔 · 읽어주기 · 상호 배타)
  ⓪ 정적 — 버전 1.0.204/404 · 미러 SHA-256 · esprima ES5 · v404 공지 7개 국어 · links/privacy diff 0 · v404 표식(P0 오버레이 z 100069 포함)
  ① 1280×800 오너 — 가로 3분할 기본(427/427/427) · 작업 표시줄 11버튼(2분할·3분할·3총사 추가)
  ② 1280×800 [2분할] — 예약 현황 50% | HoneyWay 50% · BeeChat 닫힘(작업 표시줄 버튼으로 최소화) · [2분할].on · 0px 겹침
  ③ 390×844 오너(모바일 퍼스트) — 콤팩트 단일 행 작업 표시줄(아이콘+짧은 이름 · 잘림·겹침 0) · 2분할 세로 스택(위 50% 예약 현황 | 아래 50% HoneyWay)
  ④ 390×844 [3분할] — 위 33.33% 예약 현황 | 가운데 33.33% HoneyWay | 아래 33.34% BeeChat · 머리글 버튼(— □ ✕) 살아 있음
  ⑤ 화면 회전(390×844 ↔ 844×390) — 세로 스택 ↔ 가로 2열 재배치
  ⑥ [← 홈] ↔ [포스] (1280×800) — 포스 창(예약 현황·HoneyWay·BeeChat·오너 모드) 모두 접힘 · 번역기 홈 가림 0 · 버튼 [포스] · 다시 누르면 보던 분할(3분할/2분할) 그대로 복귀
  ⑦ 하단 3총사 — [핸즈프리] ON/OFF(기존 핸즈프리 토글 · 포스 창 유지) · [읽어주기] ON/OFF + 새 채팅 읽기 · [QR 스캔] 1탭 호출/토스트 폴백 · 핸즈프리 ↔ 읽어주기 자동 상호 배타(토스트)
  ⑧ P0 [바로 예약] — BeeChat 시트를 연 뒤에도 예약 확인 모달(#v394SummaryModal)이 화면 맨 위(z 100069 · elementFromPoint가 모달 내부) · 390 폰·1280 3분할 둘 다 · pageerror 0
  ⑨ 일반 여행자(390 · 1280) — 작업 표시줄·분할·3총사 없음
Run:  python3 tests/v404_qa_bundle.py
"""
import ast, base64, hashlib, io, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v404-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = 'ad01bec9e7d0d36e616ea6d81650d359ea72703b'   # v403 최종(= v404 출발점)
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
print('\n[⓪ 정적 — 버전 1.0.204/404 · 미러 SHA-256 · esprima ES5 · v404 공지 · links/privacy diff 0 · v404 표식]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
v397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))
V347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
V402 = rd(os.path.join(ROOT, 'modules/v402-tablet-desktop.js'))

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
check('⓪-2 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v402-tablet-desktop.js 포함)' % len(mod_files), not bad_es, bad_es[:3])

check('⓪-3 build.gradle.kts versionCode 404 · versionName "1.0.204"',
      re.search(r'versionCode\s*=\s*404\b', gradle) is not None and 'versionName = "1.0.204"' in gradle)
try:
    prev_idx_bytes = int(subprocess.run(['git', '-C', ROOT, 'cat-file', '-s', BASE_SHA + ':index.html'], capture_output=True, text=True, timeout=20).stdout.strip())
except Exception:
    prev_idx_bytes = -1
check('⓪-4 index.html 1.0.204 — 푸터 2곳 · V265_VERSION 204/404 · ver 폴백 204 · 1.0.203 0회 · 크기 변화 0 B (v403 그대로 %d B · 이전 %d B) · ≤ 4,300,000 B' % (idx_bytes, prev_idx_bytes),
      html.count('June bee Version 1.0.204') == 2 and "var V265_VERSION = '1.0.' + '204', V265_VERSION_CODE = 404;" in html
      and "if(!ver) ver = '1.0.' + '204';" in html and '1.0.203' not in html
      and idx_bytes == prev_idx_bytes and idx_bytes <= 4300000)
check('⓪-5 v160 1.0.204 (7) · v349 1.0.204 (7) · v342 1.0.204/404 · v397 fallback 1.0.204',
      v160.count('June bee Version 1.0.204') == 7 and v349.count('June bee Version 1.0.204') == 7
      and "var VERSION = '1.0.204', VERSION_CODE = 404;" in v342 and "return '1.0.204';" in v397)

EMOJI = re.compile('[\\U0001F000-\\U0001FAFF\\u2600-\\u26FF\\u2700-\\u27BF\\uFE0F\\u200D]')
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\s*\n", notices, re.S)
ttls = [('ko', 'June bee v404 업데이트'), ('en', 'June bee v404 Update'), ('ja', 'June bee v404 アップデート'),
        ('zh', 'June bee v404 更新'), ('th', 'June bee v404 อัปเดต'), ('vi', 'June bee v404 cập nhật'), ('es', 'June bee v404 actualización')]
ok_n = True; det_n = []; nb_ko = ''
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S)
    if not mm: ok_n = False; det_n.append(lg + ':missing'); continue
    v = mm.group(1); head = v.split('</div>', 1)[0]
    if not v.startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'): ok_n = False; det_n.append(lg + ':title')
    if EMOJI.search(head): ok_n = False; det_n.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok_n = False; det_n.append(lg + ':hangul')
    if not v.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v403'): ok_n = False; det_n.append(lg + ':2nd')
    if lg == 'ko': nb_ko = v.split('</div>', 1)[0] + '</div>'
check('⓪-6 notices.js 최상단 v404 공지 7개 국어 · 이모지 0 · 비한국어 한글 0 · 바로 아래 v403 카드', ok_n, det_n[:5])
check('⓪-7 v404 공지 핵심 항목 (한국어) — 2분할 · 3분할 · 예약 현황 · HoneyWay · BeeChat · 핸즈프리 · QR 스캔 · 읽어주기 · 포스 · 작업 표시줄 · 바로 예약',
      all(x in nb_ko for x in ['2분할', '3분할', '예약 현황', 'HoneyWay', 'BeeChat', '핸즈프리', 'QR 스캔', '읽어주기', '포스', '작업 표시줄', '바로 예약']))

def _git(*args):
    return subprocess.run(['git', '-C', ROOT] + list(args), capture_output=True, text=True, timeout=30).stdout.strip()
d_lp = _git('diff', '--numstat', BASE_SHA, '--', 'links.html', 'privacy.html')
check('⓪-8 links.html · privacy.html 무변경 (기준 %s)' % BASE_SHA[:8], d_lp == '', d_lp[:200])

check('⓪-9 v404 정적 표식 — v404Stack · v404Split2 · 50% 분할 · 100069 오버레이 z · data-ic · jb404_pos_preset_v1 · jb404_tts_read_v1 · v404DockAct · 2분할/3분할 버튼 · toggleHands/toggleTts/qrScanOpen/speak · 사이드 이펙트 없음(Worker URL 없음)',
      all(x in V402 for x in ['html.v403Split.v404Stack', 'html.v403Split.v404Split2', '--v404Unit', 'width:50% !important', '.v381Overlay{z-index:100069 !important}',
                               'jb404_pos_preset_v1', 'jb404_tts_read_v1', 'v404DockAct', 'data-ic', 'v402DockSplit2', 'v402DockCh3', 'v402DockHands', 'v402DockQr', 'v402DockTts',
                               'data-full', 'data-short', 'function toggleHands', 'function toggleTts', 'function qrScanOpen', 'function speak', 'function ttsPoll',
                               'function enterPos', 'function posWinHideAll', 'function setPreset', 'function toggleSplit2', 'function applySplitClasses',
                               'COMPACT_PX = 950', 'max-width:949px', 'scanInviteQr', 'SpeechSynthesisUtterance'])
      and 'workers.dev' not in V402 and 'fetch(' not in V402 and V402.count('version: VERSION') == 1)

check('⓪-10 v402-tablet-desktop.js VERSION 404 · v347-gems v402 로더 1회',
      'var VERSION = 404;' in V402 and V347.count('v402-tablet-desktop') >= 1)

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

def boot(ctx, owner=True):
    pg = ctx.new_page(); errs = []; cerrs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
    pg.on('console', lambda m: cerrs.append(m.text[:300]) if (m.type == 'error' and 'Failed to load resource' not in m.text) else None)
    pg.goto('file://' + INDEX); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS)
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(SEED_FN, {'owner': bool(owner)})
    if owner:
        pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }")
        pg.wait_for_timeout(2500)
    return pg, errs, cerrs

def shot(pg, name):
    try:
        pg.evaluate("() => { var m=document.getElementById('v382NudgeModal'); if (m && !m.hidden) { var bs=Array.from(m.querySelectorAll('button')); var b=bs.find(x=>/나중에/.test(x.textContent)); if (b) b.click(); else m.hidden=true; } }")
        pg.evaluate("() => { var h=document.getElementById('v341QrHint'); if (h) { try { localStorage.setItem('jb341_qr_hint_v1','1'); } catch(e) {} h.hidden = true; h.style.display = 'none'; } }")
    except Exception: pass
    pg.screenshot(path=os.path.join(SHOTS, name))

STATE_JS = r"""() => JSON.stringify({
  split: jb402TabletDesktop.isSplit(), preset: jb402TabletDesktop.preset(), stack: jb402TabletDesktop.isStacked(), posHome: jb402TabletDesktop.posHome(),
  cls: document.documentElement.className,
  dock: (function(){ var d=document.getElementById('v402Dock'); if(!d) return null; var cs=getComputedStyle(d); return { hidden: d.hidden, disp: cs.display, h: Math.round(d.getBoundingClientRect().height), y: Math.round(d.getBoundingClientRect().top) }; })(),
  dockH: jb402TabletDesktop.dockHeight(),
  home: (function(){ var b=document.getElementById('v402DockHome'); if(!b) return null; var lb=b.querySelector('.v404Lb'); return { label: lb? lb.textContent : '', ic: b.getAttribute('data-ic'), on: b.classList.contains('on') }; })(),
  hw: jb400OwnerPip.state().hw.state, chat: jb400OwnerPip.state().chat.state, v389: jb389OwnerWin.state().win,
  ch3: (function(){ var a=document.getElementById('ch3App'); return a ? !a.hidden : null; })(),
  om: (function(){ var a=document.getElementById('v381OwnerModal'); return a ? !a.hidden : null; })()
})"""
def state(pg):
    return J(pg, STATE_JS)

DOCK_JS = r"""() => JSON.stringify(Array.from(document.querySelectorAll('#v402Dock .v402DockBtn')).filter(function(b){ var cs=getComputedStyle(b); return !b.hidden && cs.display!=='none'; }).map(function(b){
  var r=b.getBoundingClientRect(); var lb=b.querySelector('.v404Lb'); var cs=getComputedStyle(b);
  return { id:b.id, lb: lb? lb.textContent : '', x:Math.round(r.left), y:Math.round(r.top), w:Math.round(r.width), h:Math.round(r.height), r:Math.round(r.right), b:Math.round(r.bottom), on:b.classList.contains('on'), pressed:b.getAttribute('aria-pressed'), fs: cs.fontSize }; }))"""
def dock_btns(pg):
    return J(pg, DOCK_JS)

# ============================================================================
#  Playwright QA
# ============================================================================
with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  ① 1280×800 오너 — 가로 3분할 기본 · 작업 표시줄 11버튼
    # ========================================================================
    print('\n[① 1280×800 오너 — 가로 3분할 기본 · 작업 표시줄 11버튼(2분할·3분할·3총사 추가)]')
    c1 = new_ctx(br, 1280, 800)
    pg, errs1, cerrs1 = boot(c1, owner=True)
    pg.wait_for_timeout(500)
    s0 = state(pg)
    r389 = rect(pg, '#v389Win'); rhw = rect(pg, '#v400HwWin'); rc = rect(pg, '#ch3App'); rdk = rect(pg, '#v402Dock')
    check('①-1 1280×800 오너 — 3분할이 기본(preset 3) · 세 열 427/427/427 · 높이 744(작업 표시줄 56 위) · 0px 겹침 · 작업 표시줄 표시',
          s0['split'] is True and s0['preset'] == '3' and s0['stack'] is False and rdk is not None and rdk['y'] == 744 and rdk['h'] == 56
          and r389 is not None and rhw is not None and rc is not None
          and r389['x'] == 0 and r389['w'] == 427 and rhw['x'] == 427 and rhw['w'] == 427 and rc['x'] in (853, 854) and abs(rc['w'] - 427) <= 1
          and r389['h'] == 744 and rhw['h'] == 744 and rc['h'] == 744 and rc['r'] == 1280
          and (not overlap(r389, rhw)) and (not overlap(rhw, rc)) and rc['b'] == rdk['y'], (s0, r389, rhw, rc, rdk))
    db = dock_btns(pg)
    ids = [b['id'] for b in db]
    lbs = [b['lb'] for b in db]
    check('①-2 작업 표시줄 버튼 11개 — [← 홈] [HoneyWay] [예약 현황] [예약 대화] [BeeChat] [오너 모드] [2분할] [3분할] [핸즈프리] [QR 스캔] [읽어주기] · 넓은 화면은 전체 이름',
          ids == ['v402DockHome', 'v402DockHw', 'v402DockV389', 'v402DockChat', 'v402DockCh3', 'v402DockOwner', 'v402DockSplit2', 'v402DockSplit', 'v402DockHands', 'v402DockQr', 'v402DockTts']
          and lbs[0] == '← 홈' and lbs[1] == 'HoneyWay' and lbs[2] == '예약 현황' and lbs[3] == '예약 대화' and lbs[4] == 'BeeChat' and lbs[5] == '오너 모드'
          and lbs[6] == '2분할' and lbs[7] == '3분할' and lbs[8] == '핸즈프리' and lbs[9] == 'QR 스캔' and lbs[10] == '읽어주기', lbs)
    xs = [b['x'] for b in db]
    inside = all(b['x'] >= 0 and b['r'] <= 1280 and b['y'] >= rdk['y'] and b['b'] <= 800 for b in db)
    noov = all(not overlap(db[i], db[i + 1]) for i in range(len(db) - 1))
    check('①-3 11버튼 모두 작업 표시줄 안에 · 왼쪽→오른쪽 순서(x 증가) · 서로·화면 밖 겹침 0 · [3분할] 활성(.on · aria-pressed true) · [2분할] 비활성',
          inside and noov and xs == sorted(xs) and len(set(xs)) == 11 and db[7]['on'] and (not db[6]['on']) and db[7]['pressed'] == 'true' and db[6]['pressed'] == 'false', (xs, inside, noov))
    shot(pg, 'v404_landscape_3split_1280x800.png')

    # ========================================================================
    #  ② 1280×800 [2분할] — 예약 현황 50% | HoneyWay 50% · BeeChat 닫힘
    # ========================================================================
    print('\n[② 1280×800 [2분할] — 예약 현황 50% | HoneyWay 50% · BeeChat 최소화(작업 표시줄 버튼)]')
    pg.click('#v402DockSplit2'); pg.wait_for_timeout(700)
    s1 = state(pg)
    v2 = rect(pg, '#v389Win'); h2 = rect(pg, '#v400HwWin'); c2r = rect(pg, '#ch3App')
    check('②-1 [2분할] → 예약 현황 640(왼쪽 50%) | HoneyWay 640(오른쪽 50%) · 높이 744 · 0px 겹침 · BeeChat 닫힘(작업 표시줄 [BeeChat] 버튼 비활성) · [2분할].on [3분할] off · preset 저장',
          s1['split'] is True and s1['preset'] == '2' and s1['ch3'] is False and v2 is not None and h2 is not None and c2r is None
          and v2['x'] == 0 and v2['w'] == 640 and h2['x'] == 640 and h2['w'] == 640 and h2['r'] == 1280 and v2['h'] == 744 and h2['h'] == 744
          and (not overlap(v2, h2)) and E(pg, "() => localStorage.getItem('jb404_pos_preset_v1')") == '2'
          and dock_btns(pg)[6]['on'] and (not dock_btns(pg)[7]['on']) and (not dock_btns(pg)[4]['on']), (s1, v2, h2, c2r))
    st2 = J(pg, r"""() => { var q=function(s){ var e=document.querySelector(s); var cs=getComputedStyle(e); return { rad: cs.borderTopLeftRadius, br: cs.borderRightWidth + ' ' + cs.borderRightStyle, bl: cs.borderLeftWidth + ' ' + cs.borderLeftStyle, sh: cs.boxShadow }; }; return JSON.stringify({ a: q('#v389Win'), b: q('#v400HwWin') }); }""")
    check('②-2 2분할 마감 — 모서리 0 · 그림자 없음 · 예약 현황 오른쪽 1px 구분선 · HoneyWay 왼쪽 1px 구분선',
          st2['a']['rad'] == '0px' and st2['b']['rad'] == '0px' and st2['a']['sh'] == 'none' and st2['b']['sh'] == 'none'
          and st2['a']['br'].startswith('1px solid') and st2['b']['bl'].startswith('1px solid'), st2)
    shot(pg, 'v404_landscape_2split_1280x800.png')

    # 2분할에서 BeeChat 버튼 → 3분할로 (2분할 + BeeChat = 3분할)
    pg.click('#v402DockCh3'); pg.wait_for_timeout(800)
    s2 = state(pg)
    check('②-3 2분할에서 작업 표시줄 [BeeChat] → 3분할로 전환(예약 현황 427 | HoneyWay 427 | BeeChat 427) · preset 3',
          s2['split'] is True and s2['preset'] == '3' and s2['ch3'] is True and dock_btns(pg)[7]['on']
          and rect(pg, '#v389Win')['w'] == 427 and rect(pg, '#v400HwWin')['x'] == 427 and abs(rect(pg, '#ch3App')['w'] - 427) <= 1, s2)

    # [3분할] 한 번 더 → 자유 창 모드 (v403 그대로) → [3분할] 다시 → 3분할 복귀
    pg.click('#v402DockSplit'); pg.wait_for_timeout(600)
    s3 = state(pg)
    check('②-4 [3분할] 한 번 더 누르면 자유 창 모드(분할 해제 · BeeChat 닫힘 · 세션 opt-out) → 다시 누르면 3분할 복귀',
          s3['split'] is False and s3['ch3'] is False and E(pg, "() => sessionStorage.getItem('jb403_split_optout_v1')") == '1', s3)
    pg.click('#v402DockSplit'); pg.wait_for_timeout(700)
    s4 = state(pg)
    check('②-5 [3분할] 다시 → 3분할 복귀 · BeeChat 열림', s4['split'] is True and s4['preset'] == '3' and s4['ch3'] is True and dock_btns(pg)[7]['on'], s4)

    # ========================================================================
    #  ⑥ [← 홈] ↔ [포스] (1280×800) — 3분할 상태에서
    # ========================================================================
    print('\n[⑥ [← 홈] ↔ [포스] (1280×800 · 3분할) — 포스 창 모두 접힘 · 번역기 홈 가림 0 · 버튼 [포스] · 다시 누르면 3분할 복귀]')
    pg.wait_for_timeout(2600)   # 전환 유예(2.4s) 뒤 홈 토글이 분할에 되돌려지지 않는지 함께 본다
    pg.click('#v402DockHome'); pg.wait_for_timeout(800)
    pg.wait_for_timeout(2600)   # 잠시 뒤에도 홈 모드 유지(자동 재진입 없음)
    h1 = state(pg)
    hw1 = rect(pg, '#v400HwWin'); v1r = rect(pg, '#v389Win'); ch1 = rect(pg, '#ch3App'); om1 = rect(pg, '#v381OwnerModal')
    tools1 = rect(pg, '#bottomToolsBar')
    check('⑥-1 [← 홈] → 분할 해제 · 예약 현황·HoneyWay·BeeChat·오너 모드 모두 숨김(창 없음) · 번역기 홈 하단 도크(#bottomToolsBar) 가림 없이 보임 · 버튼 [포스]로 바뀜',
          h1['split'] is False and h1['posHome'] is True and hw1 is None and v1r is None and ch1 is None and om1 is None and tools1 is not None
          and h1['home'] is not None and h1['home']['label'] == '포스' and h1['home']['ic'] == '▣', (h1, hw1, v1r, ch1, om1, tools1))
    check('⑥-2 [← 홈] 뒤 잠시 기다려도(2.6s) 홈 모드 유지 — 분할 자동 재진입 없음 · 예약 현황·HoneyWay 접힘 상태(min/closed)',
          state(pg)['split'] is False and state(pg)['posHome'] is True and state(pg)['hw'] in ('min', 'closed') and state(pg)['v389'] in ('min', 'closed'), state(pg))
    shot(pg, 'v404_home_toggle_back_1280x800.png')
    pg.click('#v402DockHome'); pg.wait_for_timeout(900)
    h2 = state(pg)
    v2r = rect(pg, '#v389Win'); h2r = rect(pg, '#v400HwWin'); c2r2 = rect(pg, '#ch3App')
    check('⑥-3 [포스] → 보던 3분할 그대로 복귀(427/427/427 · 744 · BeeChat 열림) · 버튼 [← 홈]로 · posHome 해제',
          h2['split'] is True and h2['preset'] == '3' and h2['posHome'] is False and h2['ch3'] is True and h2['home']['label'] == '← 홈'
          and v2r is not None and h2r is not None and c2r2 is not None and v2r['w'] == 427 and h2r['x'] == 427 and abs(c2r2['w'] - 427) <= 1 and v2r['h'] == 744, (h2, v2r, h2r, c2r2))

    # 2분할 → 홈 → 포스 → 2분할 복귀
    pg.click('#v402DockSplit2'); pg.wait_for_timeout(600)
    pg.click('#v402DockHome'); pg.wait_for_timeout(700)
    check('⑥-4 2분할에서 [← 홈] → 홈 · [포스] → 2분할 그대로 복귀(BeeChat 닫힘 유지 · 640/640)',
          state(pg)['posHome'] is True and state(pg)['split'] is False, state(pg))
    pg.click('#v402DockHome'); pg.wait_for_timeout(800)
    s5 = state(pg)
    r5a = rect(pg, '#v389Win'); r5b = rect(pg, '#v400HwWin'); r5c = rect(pg, '#ch3App')
    check('⑥-5 [포스] → 2분할 복귀 — 예약 현황 640 | HoneyWay 640 · BeeChat 닫힘 · preset 2',
          s5['split'] is True and s5['preset'] == '2' and s5['ch3'] is False and r5a is not None and r5a['w'] == 640 and r5b is not None and r5b['x'] == 640 and r5b['w'] == 640 and r5c is None, (s5, r5a, r5b))

    # 오너 모드가 떠 있을 때 [← 홈] — 오너 모드까지 접힘
    pg.wait_for_timeout(2600)   # 유예 뒤 [오너 모드] 버튼은 분할을 풀고 오너 모달을 연다
    pg.click('#v402DockOwner'); pg.wait_for_timeout(600)
    omA = state(pg)
    check('⑥-6 작업 표시줄 [오너 모드] → 분할을 풀고 오너 모드 모달 열림', omA['om'] is True and omA['split'] is False, omA)
    pg.click('#v402DockHome'); pg.wait_for_timeout(700)
    omB = state(pg)
    check('⑥-7 오너 모드가 떠 있어도 [← 홈] → 오너 모드·창 모두 접힘 · posHome · [포스]',
          omB['om'] is False and omB['posHome'] is True and rect(pg, '#v381OwnerModal') is None and rect(pg, '#bottomToolsBar') is not None and omB['home']['label'] == '포스', omB)
    pg.click('#v402DockHome'); pg.wait_for_timeout(800)
    check('⑥-8 [포스] → 2분할 복귀', state(pg)['split'] is True and state(pg)['preset'] == '2' and state(pg)['ch3'] is False, state(pg))

    # ========================================================================
    #  ⑦ 하단 3총사 — 핸즈프리 · 읽어주기 (상호 배타) · QR 스캔  (1280 컨텍스트 계속, 2분할 상태)
    # ========================================================================
    print('\n[⑦ 하단 3총사 — [핸즈프리] ON/OFF · [읽어주기] ON/OFF + 새 채팅 읽기 · [QR 스캔] · 핸즈프리 ↔ 읽어주기 자동 상호 배타]')
    pg.click('#v402DockHands'); pg.wait_for_timeout(700)
    t1 = J(pg, "() => JSON.stringify({ ear: jb221.earOn(), tts: jb402TabletDesktop.state().tts, hOn: document.getElementById('v402DockHands').classList.contains('on'), tOn: document.getElementById('v402DockTts').classList.contains('on'), hP: document.getElementById('v402DockHands').getAttribute('aria-pressed'), split: jb402TabletDesktop.isSplit(), ch3: (function(){var a=document.getElementById('ch3App'); return a? !a.hidden : null;})(), om: !document.getElementById('v381OwnerModal').hidden })")
    check('⑦-1 [핸즈프리] 탭 → 기존 핸즈프리 모드 ON(jb221.earOn() true · 번역기 #v221EarBtn .on) · 버튼 .on·aria-pressed true · 포스 창(2분할) 그대로 유지(닫히지 않음)',
          t1['ear'] is True and t1['tts'] is False and t1['hOn'] is True and t1['hP'] == 'true' and t1['tOn'] is False and t1['split'] is True, t1)
    pg.click('#v402DockTts'); pg.wait_for_timeout(700)
    t2 = J(pg, "() => JSON.stringify({ ear: jb221.earOn(), tts: jb402TabletDesktop.state().tts, hOn: document.getElementById('v402DockHands').classList.contains('on'), tOn: document.getElementById('v402DockTts').classList.contains('on'), toast: (document.getElementById('v397Toast')||{}).textContent||'', ls: localStorage.getItem('jb404_tts_read_v1') })")
    check('⑦-2 [읽어주기] 탭 → 읽어주기 ON · 핸즈프리 자동 OFF(earOn false · 버튼 .on 해제) · 토스트 "핸즈프리를 껐어요" · localStorage 저장 · 동시에 켜짐 없음',
          t2['ear'] is False and t2['tts'] is True and t2['hOn'] is False and t2['tOn'] is True and '핸즈프리를 껐어요' in t2['toast'] and t2['ls'] == '1' and (not (t2['ear'] and t2['tts'])), t2)
    pg.click('#v402DockHands'); pg.wait_for_timeout(700)
    t3 = J(pg, "() => JSON.stringify({ ear: jb221.earOn(), tts: jb402TabletDesktop.state().tts, hOn: document.getElementById('v402DockHands').classList.contains('on'), tOn: document.getElementById('v402DockTts').classList.contains('on'), toast: (document.getElementById('v397Toast')||{}).textContent||'', ls: localStorage.getItem('jb404_tts_read_v1') })")
    check('⑦-3 [핸즈프리] 다시 탭 → 핸즈프리 ON · 읽어주기 자동 OFF · 토스트 "읽어주기를 껐어요" · localStorage 0 · 둘 다 켜진 상태 없음',
          t3['ear'] is True and t3['tts'] is False and t3['hOn'] is True and t3['tOn'] is False and '읽어주기를 껐어요' in t3['toast'] and t3['ls'] == '0' and (not (t3['ear'] and t3['tts'])), t3)
    pg.click('#v402DockHands'); pg.wait_for_timeout(600)
    t4 = J(pg, "() => JSON.stringify({ ear: jb221.earOn(), tts: jb402TabletDesktop.state().tts, toast: (document.getElementById('v397Toast')||{}).textContent||'' })")
    check('⑦-4 [핸즈프리] 끄기 → 핸즈프리 OFF(earOn false) · 읽어주기는 꺼진 채 유지', t4['ear'] is False and t4['tts'] is False, t4)

    # 읽어주기 — 새 채팅이 오면 speechSynthesis 로 읽는다 (ttsLog 기록)
    pg.click('#v402DockTts'); pg.wait_for_timeout(600)
    pg.evaluate(r"""() => { var st = JB_CH3_MESSENGER.getState(); st.rooms = st.rooms || []; st.rooms.push({ roomId:'dm_v404qa', type:'dm', name:'테스트손님', lastMessage:{ from:'u_v404qa', type:'text', preview:'오늘 저녁 7시에 예약되고 싶어요', at: Date.now(), seq: 40401 }, lastAt: Date.now(), unread: 1, members:['ac_me','u_v404qa'], memberCount:2 }); }""")
    pg.wait_for_timeout(1500)
    t5 = J(pg, "() => JSON.stringify({ tts: jb402TabletDesktop.state().tts, log: jb402TabletDesktop.ttsLog(), ear: jb221.earOn() })")
    check('⑦-5 읽어주기 ON 상태에서 새 채팅 도착 → speechSynthesis 로 읽음(ttsLog에 "테스트손님" · "예약되고 싶어요") · 핸즈프리는 꺼진 채',
          t5['tts'] is True and t5['ear'] is False and any(('테스트손님' in x and '예약되고 싶어요' in x) for x in t5['log']), t5)
    pg.evaluate("() => { jb402TabletDesktop.speak('새 예약 요청이 도착했어요'); }")
    t6 = J(pg, "() => JSON.stringify({ log: jb402TabletDesktop.ttsLog() })")
    check('⑦-6 speak() 직접 호출도 ttsLog에 기록(읽어주기 문장 큐)', any('새 예약 요청' in x for x in t6['log']), t6)
    pg.click('#v402DockTts'); pg.wait_for_timeout(400)
    check('⑦-7 [읽어주기] 다시 탭 → OFF', J(pg, "() => JSON.stringify({ tts: jb402TabletDesktop.state().tts, tOn: document.getElementById('v402DockTts').classList.contains('on') })") == {'tts': False, 'tOn': False})

    # QR 스캔 — 기존 QR 스캐너(jb347Ch3.scanInviteQr) 호출 · 웹/카메라 없는 환경은 토스트 폴백(예외 0)
    qr0 = J(pg, "() => JSON.stringify({ has: !!(window.jb347Ch3 && typeof window.jb347Ch3.scanInviteQr === 'function'), bd: typeof window.BarcodeDetector })")
    pg.click('#v402DockQr'); pg.wait_for_timeout(500)
    q1 = J(pg, "() => JSON.stringify({ toast: (document.getElementById('v397Toast')||{}).textContent||'', ov: (function(){ var o=document.getElementById('v357QrScan'); return !!o && !o.hidden; })(), split: jb402TabletDesktop.isSplit() })")
    check('⑦-8 [QR 스캔] 탭 → 1탭으로 기존 QR 스캐너 호출(없으면 깔끔한 토스트 폴백 · 예외 0) · 포스 창 유지',
          qr0['has'] and q1['split'] is True and (q1['ov'] or ('QR 스캔' in q1['toast'])), (qr0, q1))
    if E(pg, "() => { var o=document.getElementById('v357QrScan'); return !!(o && !o.hidden); }"):
        pg.evaluate("() => { var b=document.getElementById('v357QrScanCancel'); if (b) b.click(); }"); pg.wait_for_timeout(200)

    check('①~⑦ 1280 공통 — pageerror 0 · console error 0', len(errs1) == 0 and len(cerrs1) == 0, (errs1[:4], cerrs1[:4]))

    # ========================================================================
    #  P0 — 1280 3분할 안에서 [바로 예약] → 예약 확인 모달이 화면 맨 위
    # ========================================================================
    print('\n[⑧ P0 (1280 3분할) — HoneyWay 열에서 [바로 예약] → 예약 확인 모달이 분할 창 위(z 100069)에 맨 위로]')
    pg.click('#v402DockSplit'); pg.wait_for_timeout(800)   # 3분할 복귀
    pg.wait_for_timeout(2600)
    pg.evaluate("() => { var R = jb381.book.state(); R.shops = window.__MOCK.index.map(function(id){ return window.__MOCK.shops[id]; }); }")
    if not E(pg, "() => { var m=JB_CH3_MESSENGER.getState(); return !!(m && m.open); }"):
        pg.evaluate("() => { try { window.jbOpenMessenger({ tab: 'chats' }); } catch(e) {} }"); pg.wait_for_timeout(800)
    pg.evaluate("() => { var t=document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]'); if (t) t.click(); }"); pg.wait_for_timeout(1500)
    pg.evaluate("() => { jb381.book.openShop('shp_bkk'); }"); pg.wait_for_timeout(2200)
    pg.evaluate(r"""() => { var R = jb381.book.state(); var s = R.shop; var it = s.sections[0].items[1] || s.sections[0].items[0]; R.itemId = it.id; R.sectionId = s.sections[0].id; R.detailSecId = s.sections[0].id; var d = new Date(); R.date = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); R.time = ''; R.party = 1; jb381.book.paintState(R); }"""); pg.wait_for_timeout(500)
    pg.evaluate("() => { var b = document.getElementById('v386CtaBook'); if (b) b.click(); }"); pg.wait_for_timeout(700)
    m1 = J(pg, r"""() => { var m = document.getElementById('v394SummaryModal'); if (!m) return JSON.stringify({ none: true }); var cs = getComputedStyle(m); var r = m.getBoundingClientRect(); var pts = [[r.left + r.width / 2, r.top + r.height / 2], [r.left + r.width / 2, r.top + 60]]; var hits = pts.map(function(p){ var e = document.elementFromPoint(p[0], p[1]); return e ? (e.closest('#v394SummaryModal') ? 'modal' : (e.id || String(e.className).slice(0, 30))) : 'null'; }); return JSON.stringify({ hidden: m.hidden, z: cs.zIndex, disp: cs.display, hits: hits, split: jb402TabletDesktop.isSplit(), hwz: getComputedStyle(document.getElementById('v400HwWin')).zIndex, ch3z: getComputedStyle(document.getElementById('ch3App')).zIndex }); }""")
    check('⑧-1 1280 3분할 — [바로 예약] → #v394SummaryModal 열림(z 100069 · 분할 창 100062/100063 위) · 모달 가운데·상단 elementFromPoint 가 모두 모달 내부(가려짐 0)',
          m1.get('hidden') is False and m1.get('z') == '100069' and m1.get('disp') == 'flex' and m1.get('hits') == ['modal', 'modal'] and m1.get('split') is True, m1)
    pg.evaluate("() => { var c = document.querySelector('#v394SummaryModal [data-v394=\"sumClose\"]'); if (c) c.click(); }"); pg.wait_for_timeout(300)
    c1.close()

    # ========================================================================
    #  ③ 390×844 오너(모바일 퍼스트) — 콤팩트 작업 표시줄 · 2분할 세로 스택
    # ========================================================================
    print('\n[③ 390×844 오너(모바일 퍼스트) — 콤팩트 단일 행 작업 표시줄 · 2분할 세로 스택(위 예약 현황 | 아래 HoneyWay)]')
    c3 = new_ctx(br, 390, 844)
    pg3, errs3, cerrs3 = boot(c3, owner=True)
    pg3.wait_for_timeout(500)
    s6 = state(pg3)
    rdk3 = rect(pg3, '#v402Dock'); v6 = rect(pg3, '#v389Win'); h6 = rect(pg3, '#v400HwWin'); c6 = rect(pg3, '#ch3App')
    check('③-1 390×844 오너 — 작업 표시줄 표시(55px · 화면 맨 아래) · 2분할 세로 스택 기본(preset 2 · v404Stack · v404Split2) · 위 예약 현황 [0,0,390,~394] · 아래 HoneyWay [0,~394,390,~394] · BeeChat 닫힘',
          s6['split'] is True and s6['preset'] == '2' and s6['stack'] is True and 'v404Stack' in s6['cls'] and 'v404Split2' in s6['cls']
          and rdk3 is not None and rdk3['x'] == 0 and rdk3['w'] == 390 and rdk3['b'] == 844 and rdk3['h'] == 55
          and v6 is not None and h6 is not None and c6 is None
          and v6['x'] == 0 and v6['y'] == 0 and v6['w'] == 390 and abs(v6['h'] - 394) <= 1
          and h6['x'] == 0 and h6['y'] == v6['b'] and h6['w'] == 390 and abs(h6['h'] - 394) <= 1 and h6['b'] == rdk3['y'], (s6, rdk3, v6, h6, c6))
    db3 = dock_btns(pg3)
    check('③-2 폰 작업 표시줄 — 콤팩트 단일 행: 11버튼 모두 한 줄(x 증가 · y 동일) · 아이콘+짧은 이름(홈·허니·예약·대화·비챗·오너·2분할·3분할·핸즈·QR·읽기) · 8px 글씨',
          len(db3) == 11 and [b['lb'] for b in db3] == ['홈', '허니', '예약', '대화', '비챗', '오너', '2분할', '3분할', '핸즈', 'QR', '읽기']
          and len(set(b['y'] for b in db3)) == 1 and [b['x'] for b in db3] == sorted(b['x'] for b in db3)
          and all(b['fs'] == '8px' for b in db3), [(b['lb'], b['x'], b['y'], b['fs']) for b in db3])
    inside3 = all(b['x'] >= 0 and b['r'] <= 390 and b['y'] >= rdk3['y'] and b['b'] <= 844 for b in db3)
    noov3 = all(not overlap(db3[i], db3[i + 1]) for i in range(len(db3) - 1))
    check('③-3 폰 390 — 11버튼 모두 화면 안 · 서로 겹침 0 · 잘림 없음(버튼 오른쪽 ≤ 390) · 최소 폭 ≥ 30 · [2분할] 활성 · [3분할] 비활성',
          inside3 and noov3 and min(b['w'] for b in db3) >= 30 and db3[6]['on'] and (not db3[7]['on']) and db3[6]['pressed'] == 'true', [(b['id'], b['x'], b['w'], b['r']) for b in db3])
    ic3 = J(pg3, "() => JSON.stringify(Array.from(document.querySelectorAll('#v402Dock .v402DockBtn')).filter(function(b){ return !b.hidden; }).map(function(b){ return getComputedStyle(b, '::before').content; }))")
    check('③-4 폰 작업 표시줄 아이콘(::before content attr(data-ic)) — 11개 모두 표시(빈 값·none 아님)', len(ic3) == 11 and all(x not in ('none', 'normal', '""', '') for x in ic3), ic3)
    shot(pg3, 'v404_phone_2split_390x844.png')

    # ========================================================================
    #  ④ 390×844 [3분할] — 위 33.33% 예약 현황 | 가운데 33.33% HoneyWay | 아래 33.34% BeeChat
    # ========================================================================
    print('\n[④ 390×844 [3분할] — 위·가운데·아래 3단 스택 · 머리글 버튼(— □ ✕) 살아 있음]')
    pg3.click('#v402DockSplit'); pg3.wait_for_timeout(700)
    s7 = state(pg3)
    v7 = rect(pg3, '#v389Win'); h7 = rect(pg3, '#v400HwWin'); c7 = rect(pg3, '#ch3App')
    check('④-1 폰 [3분할] → 위 예약 현황 [0,0,390,~263] | 가운데 HoneyWay [0,~263,390,~263] | 아래 BeeChat [0,~526,390,~263] · 0px 겹침 · [3분할].on',
          s7['split'] is True and s7['preset'] == '3' and s7['ch3'] is True and s7['stack'] is True and db3 is not None
          and v7 is not None and h7 is not None and c7 is not None
          and v7['x'] == 0 and v7['y'] == 0 and v7['w'] == 390 and abs(v7['h'] - 263) <= 1
          and h7['x'] == 0 and h7['y'] == v7['b'] and h7['w'] == 390 and abs(h7['h'] - 263) <= 1
          and c7['x'] == 0 and c7['y'] == h7['b'] and c7['w'] == 390 and abs(c7['h'] - 263) <= 1 and c7['b'] == rdk3['y']
          and (not overlap(v7, h7)) and (not overlap(h7, c7)) and (not overlap(v7, c7))
          and dock_btns(pg3)[7]['on'] and (not dock_btns(pg3)[6]['on']), (s7, v7, h7, c7, rdk3))
    st7 = J(pg3, r"""() => { var q=function(s){ var e=document.querySelector(s); var cs=getComputedStyle(e); return { rad: cs.borderTopLeftRadius, bb: cs.borderBottomWidth + ' ' + cs.borderBottomStyle, br: cs.borderRightWidth, sh: cs.boxShadow }; }; return JSON.stringify({ a: q('#v389Win'), b: q('#v400HwWin'), c: q('#ch3App') }); }""")
    check('④-2 폰 세로 3분할 마감 — 모서리 0 · 그림자 없음 · 위 두 칸 아래쪽 1px 구분선 · 가로 구분선 없음(border-right 0)',
          st7['a']['rad'] == '0px' and st7['b']['rad'] == '0px' and st7['c']['rad'] == '0px' and st7['a']['sh'] == 'none' and st7['b']['sh'] == 'none' and st7['c']['sh'] == 'none'
          and st7['a']['bb'].startswith('1px solid') and st7['b']['bb'].startswith('1px solid') and st7['a']['br'] == '0px' and st7['b']['br'] == '0px', st7)
    sc7 = J(pg3, r"""() => { var g = function(s){ var e = document.querySelector(s); if(!e) return null; var cs = getComputedStyle(e); return { oy: cs.overflowY }; }; return JSON.stringify({ v: g('#v389WinBody'), h: g('#v400HwBody'), c: g('#ch3Main') }); }""")
    check('④-3 각 창은 자기 칸 안에서 독립 스크롤(예약 현황 #v389WinBody · HoneyWay #v400HwBody · BeeChat #ch3Main 모두 overflow-y auto)',
          sc7['v'] is not None and sc7['v']['oy'] == 'auto' and sc7['h'] is not None and sc7['h']['oy'] == 'auto' and sc7['c'] is not None and sc7['c']['oy'] == 'auto', sc7)
    hd3 = J(pg3, r"""() => JSON.stringify({ hw: Array.from(document.querySelectorAll('#v400HwBar button')).map(function(b){ return b.textContent.trim(); }), v389: Array.from(document.querySelectorAll('#v389Tbar .v389Wb')).map(function(b){ return b.textContent.trim(); }), ch3: Array.from(document.querySelectorAll('#ch3App [data-v403-ch3]')).map(function(b){ return b.textContent.trim(); }) })""")
    check('④-4 3분할 안에서도 머리글 버튼 살아 있음 — HoneyWay [—,□,✕] · 예약 현황 [—,□,×] · BeeChat [—,□]',
          hd3['hw'] == ['—', '□', '✕'] and hd3['v389'] == ['—', '□', '×'] and hd3['ch3'] == ['—', '□'], hd3)
    shot(pg3, 'v404_phone_3split_390x844.png')

    # 3분할에서 HoneyWay [□] 최대화 → 분할 풀고 자유 창 최대화(작업 표시줄 위 789)
    pg3.click('#v400HwMaxBtn'); pg3.wait_for_timeout(600)
    s8 = state(pg3); h8 = rect(pg3, '#v400HwWin')
    check('④-5 폰 3분할에서 HoneyWay [□] → 분할 풀고 자유 창 최대화(390×789 · 작업 표시줄 위) · [3분할] 비활성',
          s8['split'] is False and h8 is not None and h8['x'] == 0 and h8['w'] == 390 and h8['h'] == 789 and E(pg3, "() => document.getElementById('v400HwMaxBtn').textContent") == '❐', (s8, h8))
    pg3.click('#v402DockSplit2'); pg3.wait_for_timeout(800)
    s9 = state(pg3)
    check('④-6 [2분할] → 다시 2분할 스택 복귀(예약 현황 390×~394 위 · HoneyWay ~394 아래)', s9['split'] is True and s9['preset'] == '2' and rect(pg3, '#v389Win')['w'] == 390 and abs(rect(pg3, '#v389Win')['h'] - 394) <= 1, s9)

    # ========================================================================
    #  ⑤ 화면 회전 390×844 ↔ 844×390
    # ========================================================================
    print('\n[⑤ 회전 390×844 (세로 스택 2분할) → 844×390 (가로 2열) → 세로 복귀]')
    pg3.set_viewport_size({'width': 844, 'height': 390}); pg3.wait_for_timeout(900)
    s10 = state(pg3); v10 = rect(pg3, '#v389Win'); h10 = rect(pg3, '#v400HwWin'); d10 = rect(pg3, '#v402Dock')
    check('⑤-1 844×390 가로로 회전 → 같은 2분할이 가로 2열(422/422 · 높이 335 = 390−55) · 0px 겹침 · [2분할].on',
          s10['split'] is True and s10['stack'] is False and 'v404Stack' not in s10['cls'] and v10 is not None and h10 is not None and d10 is not None
          and v10['x'] == 0 and v10['w'] == 422 and h10['x'] == 422 and h10['w'] == 422 and h10['r'] == 844
          and v10['h'] == 335 and h10['h'] == 335 and (not overlap(v10, h10)) and v10['b'] == d10['y'] and dock_btns(pg3)[6]['on'], (s10, v10, h10, d10))
    pg3.set_viewport_size({'width': 390, 'height': 844}); pg3.wait_for_timeout(900)
    s11 = state(pg3); v11 = rect(pg3, '#v389Win'); h11 = rect(pg3, '#v400HwWin')
    check('⑤-2 390×844 세로로 복귀 → 다시 세로 스택 2분할(위 390×~394 | 아래 390×~394)',
          s11['split'] is True and s11['stack'] is True and v11 is not None and h11 is not None and v11['w'] == 390 and abs(v11['h'] - 394) <= 1 and h11['y'] == v11['b'] and h11['w'] == 390, (s11, v11, h11))

    check('③~⑤ 폰 오너 — pageerror 0 · console error 0', len(errs3) == 0 and len(cerrs3) == 0, (errs3[:4], cerrs3[:4]))

    # ========================================================================
    #  ⑦-폰 + ⑧ P0 — 폰 390: BeeChat 시트를 연 뒤(pointerdown → ch3 z 100061) HoneyWay 상세 [바로 예약]
    # ========================================================================
    print('\n[⑧ P0 (폰 390) — BeeChat 시트를 연 뒤에도 [바로 예약] → 예약 확인 모달이 BeeChat 위(z 100069)에 맨 위로]')
    pg3.evaluate("() => { try { window.jb402TabletDesktop.goHome(); } catch(e) {} }"); pg3.wait_for_timeout(600)
    hh = state(pg3)
    check('⑧-0 폰에서도 [← 홈] → 홈 모드(포스 창 모두 접힘 · BeeChat 닫힘) · 버튼 [포스] (HoneyWay·예약 현황 min/closed)',
          hh['split'] is False and hh['posHome'] is True and hh['ch3'] is False and hh['hw'] in ('min', 'closed') and hh['v389'] in ('min', 'closed') and hh['home']['label'] == '포스', hh)
    pg3.evaluate("() => { try { window.jbOpenMessenger({ tab: 'friends' }); } catch(e) {} }"); pg3.wait_for_timeout(900)
    # 진짜 포인터로 BeeChat 설정 시트 열고 닫기 → v402 bringToFront('ch3') 로 #ch3App z-index 100061
    pg3.click('#ch3App [data-act="openSettings"]'); pg3.wait_for_timeout(500)
    sheet_open = E(pg3, "() => !!document.querySelector('.ch3-sheet-wrap')")
    pg3.click('#ch3App .ch3-sheet-wrap [data-act="sheetClose"]'); pg3.wait_for_timeout(500)
    zc = J(pg3, "() => JSON.stringify({ z: document.getElementById('ch3App').style.zIndex, layers: jb402TabletDesktop.state().layers })")
    check('⑧-A 폰 — BeeChat 시트를 실제 포인터로 열고 닫으면 #ch3App 인라인 z ≥ 100061 (v402 bringToFront · P0 재현 조건)',
          sheet_open and zc['z'] != '' and int(zc['z']) >= 100061 and 'ch3' in zc['layers'], zc)
    pg3.evaluate("() => { var t=document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]'); if (t) t.click(); }"); pg3.wait_for_timeout(1500)
    pg3.evaluate("() => { var R = jb381.book.state(); R.shops = window.__MOCK.index.map(function(id){ return window.__MOCK.shops[id]; }); jb381.book.openShop('shp_bkk'); }"); pg3.wait_for_timeout(2200)
    pg3.evaluate(r"""() => { var R = jb381.book.state(); var s = R.shop; var it = s.sections[0].items[1] || s.sections[0].items[0]; R.itemId = it.id; R.sectionId = s.sections[0].id; R.detailSecId = s.sections[0].id; var d = new Date(); R.date = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); R.time = ''; R.party = 1; jb381.book.paintState(R); }"""); pg3.wait_for_timeout(600)
    cta3 = rect(pg3, '#v386CtaBook')
    pg3.click('#v386CtaBook'); pg3.wait_for_timeout(700)
    m3 = J(pg3, r"""() => { var m = document.getElementById('v394SummaryModal'); if (!m) return JSON.stringify({ none: true }); var cs = getComputedStyle(m); var r = m.getBoundingClientRect(); var pts = [[r.left + r.width / 2, r.top + r.height / 2], [r.left + r.width / 2, r.top + 56], [r.left + r.width / 2, r.bottom - 40]]; var hits = pts.map(function(p){ var e = document.elementFromPoint(p[0], p[1]); return e ? (e.closest('#v394SummaryModal') ? 'modal' : (e.id || String(e.className).slice(0, 30))) : 'null'; }); var go = document.getElementById('v394SumGo'); return JSON.stringify({ hidden: m.hidden, z: cs.zIndex, disp: cs.display, hits: hits, ch3z: document.getElementById('ch3App').style.zIndex, go: !!go, sumGoTxt: go ? go.textContent.trim() : '', ch3open: !!JB_CH3_MESSENGER.getState().open }); }""")
    check('⑧-B 폰 390 — [바로 예약] 탭(실제 포인터) → #v394SummaryModal 열림 · z 100069(BeeChat 100061 위) · 모달 가운데·상단·하단 elementFromPoint 모두 모달 내부(가려짐 0) · [규정 확인 · 예약하기] 버튼 존재',
          cta3 is not None and m3.get('hidden') is False and m3.get('z') == '100069' and m3.get('hits') == ['modal', 'modal', 'modal'] and int(m3.get('ch3z') or 0) >= 100061 and m3.get('go') and '예약하기' in m3.get('sumGoTxt', ''), (cta3, m3))
    shot(pg3, 'v404_p0_booking_modal_on_top_390.png')
    check('⑧-C 폰 P0 — pageerror 0 · console error 0', len(errs3) == 0 and len(cerrs3) == 0, (errs3[:4], cerrs3[:4]))
    c3.close()

    # ========================================================================
    #  ⑨ 일반 여행자 (390 · 1280) — 작업 표시줄·분할·3총사 없음
    # ========================================================================
    print('\n[⑨ 일반 여행자 (390×844 · 1280×800) — 작업 표시줄 없음 · 분할 없음 · 3총사 없음]')
    for (vw, vh) in [(390, 844), (1280, 800)]:
        c9 = new_ctx(br, vw, vh)
        pg9, errs9, cerrs9 = boot(c9, owner=False)
        t0 = J(pg9, "() => JSON.stringify({ dock: !!document.getElementById('v402Dock'), cls: document.documentElement.classList.contains('v402DockOn'), split: jb402TabletDesktop.isSplit(), scls: document.documentElement.classList.contains('v403Split'), authed: jb402TabletDesktop.isAuthed(), trio: [!!document.getElementById('v402DockHands'), !!document.getElementById('v402DockQr'), !!document.getElementById('v402DockTts')] })")
        check('⑨-%d 일반 여행자 %d×%d — 작업 표시줄 미생성 · v402DockOn 없음 · 분할 없음 · 3총사 버튼 없음 · authed false' % (1 if vw == 390 else 2, vw, vh),
              (not t0['dock']) and (not t0['cls']) and (not t0['split']) and (not t0['scls']) and (t0['authed'] is False) and t0['trio'] == [False, False, False], t0)
        check('⑨-%d 일반 여행자 %d×%d pageerror 0 · console error 0' % (1 if vw == 390 else 2, vw, vh), len(errs9) == 0 and len(cerrs9) == 0, (errs9[:3], cerrs9[:3]))
        c9.close()
    br.close()

print('\n============================================================')
print('v404 QA 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILS:
    print('FAIL 목록:')
    for x in FAILS: print(' - ' + x[:400])
print('============================================================')
sys.exit(1 if FAIL else 0)
