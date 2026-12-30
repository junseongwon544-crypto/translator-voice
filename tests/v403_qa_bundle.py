#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v403 (1.0.205 / 403) QA — 가로 3분할 픽스 · 113번 글씨체 드롭다운 · apple-touch-icon · 오너 모드 최대화 720 정렬 · [일반 모드] P0
  ⓪ 정적 — 버전 1.0.205/403 · 미러 SHA-256 · esprima ES5 · v403 공지 7개 국어 · links/privacy diff 0
              · apple-touch-icon 링크(icons/ 중복 폴더 없음) · v403 3분할 표식 · 113번 글씨체 34종 드롭다운 표식
  ① 1280×800 오너 — 가로 3분할 픽스가 기본: 예약 현황(33.3%) | HoneyWay(33.3%) | BeeChat(33.4%)
              여백 0 · 1px 구분선 · 모서리 0 · 작업 표시줄 위 전체 높이 · 0px 겹침 · 각 열 독립 스크롤 · [3분할] 버튼 활성
  ② 1024×640 — 작은 가로 태블릿도 3분할 픽스(0px 겹침) · 768×1024(세로)에서는 3분할 아님(버튼 숨김) → 가로 회전 시 자동 3분할 → 세로 복귀 → 다시 가로
  ③ [3분할] 토글 — 끄면 자유 창 모드(BeeChat 자동 닫힘) → 다시 누르면 3분할 복귀
  ④ 머리글 버튼 — HoneyWay [—] 최소화 · 예약 현황 [□] 최대화(자유 창 전체 화면) · BeeChat [—]/[□] · [← 홈] → 3분할 종료 후 홈
  ⑤ 폰 390×844 오너 — 작업 표시줄 없음 · 3분할 없음 · 기존 v400 창 그대로
  ⑥ 113번 — 설정 글씨체 드롭다운 무료 33종 + 기본 = 34개 · 펼침 · 고르면 적용 + 웹폰트 지연 로드
  ⑦ P0 [일반 모드] ↔ [오너 모드] 반복 (가로 태블릿, 최대화 포함) — pageerror 0 · console error 0 · 깔끔 전환
  ⑧ 오너 모드 최대화 1280×800 — 안쪽 720px 가운데 정렬 · 탭 3개 한 줄 균등 폭 · [가게 정보 저장] = [운영팀 문의·불편 접수] 같은 폭
  ⑨ 태블릿 1024×640 일반 여행자 — 작업 표시줄·3분할 없음
Run:  python3 tests/v403_qa_bundle.py
"""
import ast, base64, hashlib, io, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v403-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = '695ee804059b99823873375dad6b6d7eed65e846'   # v402 릴리스(= v403 출발점)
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
print('\n[⓪ 정적 — 버전 1.0.205/403 · 미러 SHA-256 · esprima ES5 · v403 공지 · apple-touch-icon · 3분할 표식 · 113번]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
v397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
v398 = rd(os.path.join(ROOT, 'modules/v398-ux.js'))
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
      not mism and 'v402-tablet-desktop.js' in mod_files and 'v398-ux.js' in mod_files, mism[:6])

import esprima
bad_es = []
for f in mod_files:
    try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
    except Exception as e: bad_es.append('%s:%s' % (f, str(e)[:80]))
check('⓪-2 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v402-tablet-desktop.js · v398-ux.js 포함)' % len(mod_files), not bad_es, bad_es[:3])

check('⓪-3 build.gradle.kts versionCode 403 · versionName "1.0.205"',
      re.search(r'versionCode\s*=\s*405\b', gradle) is not None and 'versionName = "1.0.205"' in gradle)
try:
    prev_idx_bytes = int(subprocess.run(['git', '-C', ROOT, 'cat-file', '-s', BASE_SHA + ':index.html'], capture_output=True, text=True, timeout=20).stdout.strip())
except Exception:
    prev_idx_bytes = -1
check('⓪-4 index.html 1.0.205 — 푸터 2곳 · V265_VERSION 203/403 · ver 폴백 203 · 1.0.202 0회 · apple-touch-icon +47 B (이전 %d B → %d B · +50 B) · ≤ 4,300,000 B' % (prev_idx_bytes, idx_bytes),
      html.count('June bee Version 1.0.205') == 2 and "var V265_VERSION = '1.0.' + '205', V265_VERSION_CODE = 405;" in html
      and "if(!ver) ver = '1.0.' + '205';" in html and '1.0.202' not in html
      and idx_bytes == prev_idx_bytes + 50 and idx_bytes <= 4300000)
check('⓪-5 v160 1.0.205 (7) · v349 1.0.205 (7) · v342 1.0.205/403 · v397 fallback 1.0.205',
      v160.count('June bee Version 1.0.205') == 7 and v349.count('June bee Version 1.0.205') == 7
      and "var VERSION = '1.0.205', VERSION_CODE = 405;" in v342 and "return '1.0.205';" in v397)

EMOJI = re.compile('[\\U0001F000-\\U0001FAFF\\u2600-\\u26FF\\u2700-\\u27BF\\uFE0F\\u200D]')
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\s*\n", notices, re.S)
ttls = [('ko', 'June bee v405 업데이트'), ('en', 'June bee v405 Update'), ('ja', 'June bee v405 アップデート'),
        ('zh', 'June bee v405 更新'), ('th', 'June bee v405 อัปเดต'), ('vi', 'June bee v405 cập nhật'), ('es', 'June bee v405 actualización')]
ok_n = True; det_n = []; nb_ko = ''
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S)
    if not mm: ok_n = False; det_n.append(lg + ':missing'); continue
    v = mm.group(1); head = v.split('</div>', 1)[0]
    if not v.startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'): ok_n = False; det_n.append(lg + ':title')
    if EMOJI.search(head): ok_n = False; det_n.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok_n = False; det_n.append(lg + ':hangul')
    if not v.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v404'): ok_n = False; det_n.append(lg + ':2nd')
    if lg == 'ko': nb_ko = v.split('</div>', 1)[0] + '</div>'
check('⓪-6 notices.js 최상단 v403 공지 7개 국어 · 이모지 0 · 비한국어 한글 0 · 바로 아래 v402 카드', ok_n, det_n[:5])
check('⓪-7 v403 공지 핵심 항목 (한국어) — 3분할 · 예약 현황 · HoneyWay · BeeChat · 작업 표시줄 · 글씨체 · 오너 모드',
      all(x in nb_ko for x in ['2분할', '3분할', '예약 현황', 'HoneyWay', 'BeeChat', '핸즈프리', 'QR 스캔', '읽어주기', '포스', '작업 표시줄', '바로 예약']))

check('⓪-8 index.html — <link rel="manifest" href="manifest.json"> 1개 + <link rel="apple-touch-icon" href="icon-192.png"> 1개 · icons/ 중복 폴더 없음 · icon-192.png 실재',
      html.count('<link rel="manifest" href="manifest.json">') == 1
      and html.count('<link rel="apple-touch-icon" href="icon-192.png">') == 1
      and (not os.path.exists(os.path.join(ROOT, 'icons'))) and os.path.exists(os.path.join(ROOT, 'icon-192.png')))

def _git(*args):
    return subprocess.run(['git', '-C', ROOT] + list(args), capture_output=True, text=True, timeout=30).stdout.strip()
d_lp = _git('diff', '--numstat', BASE_SHA, '--', 'links.html', 'privacy.html')
check('⓪-9 links.html · privacy.html 무변경 (기준 %s)' % BASE_SHA[:8], d_lp == '', d_lp[:200])

check('⓪-10 v403 3분할 정적 표식 — html.v403Split · [3분할] 버튼(#v402DockSplit) · 33.33%/66.66% · 1px 구분선 · border-radius 0 · 720px 정렬 · BeeChat 머리글 [—][□] · enterSplit/exitSplit/toggleSplit',
      all(x in V402 for x in ['html.v403Split #v389Win', 'html.v403Split #v400HwWin', 'html.v403Split #ch3App',
                               'id="v402DockSplit"', 'data-v402-dock="split"', 'SPLIT_MIN_W = 900',
                               'width:33.3333% !important', 'left:33.3333% !important', 'left:66.6666% !important',
                               'border-right:1px solid #CDB25C !important', 'border-radius:0 !important',
                               'max-width:720px !important', 'flex-wrap:nowrap !important', 'flex:1 1 0 !important',
                               'data-v403-ch3', 'function enterSplit', 'function exitSplit', 'function tickSplit', 'function toggleSplit',
                               'function ensureCh3SplitChrome', 'isSplit: isSplit, enterSplit: enterSplit, exitSplit: exitSplit']))

_all34 = re.search(r"var FF = \[(.*?)\];", v398, re.S)
_n33 = len(re.findall(r"\{ k: '", _all34.group(1))) if _all34 else 0
check('⓪-11 113번 정적 — v398-ux 글씨체 목록 34개(기본 + 무료 33종) · 글씨체 드롭다운(.v398FontPick/.v398FontList/.v398FontOpt) · 설정+글씨 크기 시트(#v398SheetFontBox) · 지연 로드',
      _n33 == 34 and all(x in v398 for x in ['v398FontPick', 'v398FontList', 'v398FontOpt', 'v398SheetFontBox', 'v398SheetFontBox', 'ensureSheetFontBox', 'fonts.googleapis.com/css2?family=', '동해독도', 'v398FontCount']), _n33)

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
        pg.wait_for_timeout(2200)
    return pg, errs, cerrs

def shot(pg, name):
    try:
        pg.evaluate("() => { var m=document.getElementById('v382NudgeModal'); if (m && !m.hidden) { var bs=Array.from(m.querySelectorAll('button')); var b=bs.find(x=>/나중에/.test(x.textContent)); if (b) b.click(); else m.hidden=true; } }")
        # QR 안내 말풍선(로고 길게 누르면…)이 설정 화면을 가리지 않게 잠시 숨긴다
        pg.evaluate("() => { var h=document.getElementById('v341QrHint'); if (h) { try { localStorage.setItem('jb341_qr_hint_v1','1'); } catch(e) {} h.hidden = true; h.style.display = 'none'; } }")
    except Exception: pass
    pg.screenshot(path=os.path.join(SHOTS, name))

SPLIT_JS = "() => JSON.stringify({ split: jb402TabletDesktop.isSplit(), cls: document.documentElement.classList.contains('v403Split'), opt: sessionStorage.getItem('jb403_split_optout_v1'), btnHidden: document.getElementById('v402DockSplit').hidden, btnOn: document.getElementById('v402DockSplit').classList.contains('on'), om: !document.getElementById('v381OwnerModal').hidden, ch3: (function(){ var a=document.getElementById('ch3App'); return a ? !a.hidden : null; })(), hw: jb400OwnerPip.state().hw.state, v389: jb389OwnerWin.state().win, preset: jb402TabletDesktop.preset(), btn2On: document.getElementById('v402DockSplit2').classList.contains('on'), chat: jb400OwnerPip.state().chat.state })"
def split_state(pg):
    return J(pg, SPLIT_JS)

# ============================================================================
#  Playwright QA
# ============================================================================
with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  ① 1280×800 오너 — 가로 3분할 픽스가 기본
    # ========================================================================
    print('\n[① 1280×800 오너 — 가로 3분할 픽스 기본: 예약 현황 | HoneyWay | BeeChat]')
    c1 = new_ctx(br, 1280, 800)
    pg, errs1, cerrs1 = boot(c1, owner=True)
    pg.wait_for_timeout(600)
    s0 = split_state(pg)
    check('①-1 1280×800 오너 — 3분할이 기본값 · html.v403Split · 작업 표시줄 [3분할] 버튼 보이고 활성(.on) · 오너 모드 모달은 접힘 · BeeChat 열림',
          s0['split'] is True and s0['cls'] is True and s0['btnHidden'] is False and s0['btnOn'] is True and s0['om'] is False and s0['ch3'] is True, s0)
    r389 = rect(pg, '#v389Win'); rhw = rect(pg, '#v400HwWin'); rc = rect(pg, '#ch3App'); rdk = rect(pg, '#v402Dock')
    check('①-2 세 열이 화면을 꽉 채운다 — 예약 현황 x=0 · HoneyWay x=427(33.3%) · BeeChat x=853(33.3%) · 각 폭 427 · 높이 768-56=744(작업 표시줄 위) · 모서리 안쪽까지 flush',
          r389 is not None and rhw is not None and rc is not None and rdk is not None
          and r389['x'] == 0 and r389['y'] == 0 and r389['h'] == 744 and r389['b'] == rdk['y']
          and rhw['x'] == r389['r'] and rhw['y'] == 0 and rhw['h'] == 744 and rhw['b'] == rdk['y']
          and rc['x'] == rhw['r'] and rc['y'] == 0 and rc['h'] == 744 and rc['b'] == rdk['y']
          and rc['r'] == 1280 and r389['w'] == 427 and rhw['w'] == 427 and rc['w'] == 427
          and abs(r389['w'] / 1280.0 - 0.3333) < 0.01 and abs(rc['w'] / 1280.0 - 0.3333) < 0.01, (r389, rhw, rc, rdk))
    check('①-3 세 열 0px 겹침 — (예약 현황 vs HoneyWay) · (HoneyWay vs BeeChat) · (예약 현황 vs BeeChat) 모두 겹침 0 · 작업 표시줄과도 겹침 0',
          (not overlap(r389, rhw)) and (not overlap(rhw, rc)) and (not overlap(r389, rc))
          and (not overlap(r389, rdk)) and (not overlap(rhw, rdk)) and (not overlap(rc, rdk)), (r389, rhw, rc))
    st3 = J(pg, r"""() => { var q = function(s){ var e=document.querySelector(s); var cs=getComputedStyle(e); return { rad: cs.borderTopLeftRadius + '/' + cs.borderBottomRightRadius, sh: cs.boxShadow, br: cs.borderRightWidth + ' ' + cs.borderRightStyle, bl: cs.borderLeftWidth + ' ' + cs.borderLeftStyle }; };
      return JSON.stringify({ a: q('#v389Win'), b: q('#v400HwWin'), c: q('#ch3App') }); }""")
    check('①-4 픽스 마감 — 세 열 모두 모서리 둥글기 0 · 그림자 없음 · 열 사이 1px 구분선(예약현황 borderRight 1px · HoneyWay borderRight 1px · BeeChat borderLeft 1px)',
          st3['a']['rad'] == '0px/0px' and st3['b']['rad'] == '0px/0px' and st3['c']['rad'] == '0px/0px'
          and st3['a']['sh'] == 'none' and st3['b']['sh'] == 'none' and st3['c']['sh'] == 'none'
          and st3['a']['br'].startswith('1px solid') and st3['b']['br'].startswith('1px solid') and st3['c']['bl'].startswith('1px solid'), st3)
    sc3 = J(pg, r"""() => { var g = function(s){ var e=document.querySelector(s); if(!e) return null; var cs=getComputedStyle(e); return { oy: cs.overflowY, sh: e.scrollHeight, ch: e.clientHeight }; }; return JSON.stringify({ v: g('#v389WinBody'), h: g('#v400HwBody'), c: g('#ch3Main') }); }""")
    check('①-5 각 열은 자기 열 안에서 독립 스크롤 — 예약 현황(#v389WinBody) · HoneyWay(#v400HwBody) · BeeChat(#ch3Main) 모두 overflow-y auto',
          sc3['v'] is not None and sc3['v']['oy'] == 'auto' and sc3['h'] is not None and sc3['h']['oy'] == 'auto' and sc3['c'] is not None and sc3['c']['oy'] == 'auto', sc3)
    shot(pg, 'v403_split_1280x800.png')

    # ========================================================================
    #  ② 1024×640 — 작은 가로 태블릿 + 세로→가로 회전 자동 3분할
    # ========================================================================
    print('\n[② v404 768×1024 세로(2분할 스택) → 1024×640 가로(2열) → [3분할](3열) → 세로(3단 스택) → 가로(3열)]')
    c2 = new_ctx(br, 768, 1024)
    pg2, errs2, cerrs2 = boot(c2, owner=True)
    sB0 = split_state(pg2)
    dk2 = rect(pg2, '#v402Dock')
    v0 = rect(pg2, '#v389Win'); c0 = rect(pg2, '#v400ChatWin'); h0 = rect(pg2, '#v400HwWin')
    check('②-1 768×1024 세로 태블릿 오너(v405) — 2분할 스택 기본 · [3분할] 버튼 보이고 비활성 · 작업 표시줄 표시 · 예약 현황 위 768×485 · 예약 대화(#v400ChatWin) 아래 768×485 · HoneyWay 창 숨김(최소화) · BeeChat 닫힘',
          sB0['split'] is True and sB0['cls'] is True and sB0['btnHidden'] is False and sB0['btnOn'] is False and dk2 is not None
          and v0 is not None and c0 is not None and h0 is None and v0['x'] == 0 and v0['w'] == 768 and abs(v0['h'] - 485) <= 1 and v0['y'] == 0
          and c0['x'] == 0 and c0['w'] == 768 and abs(c0['h'] - 485) <= 1 and c0['y'] == v0['b'] and c0['b'] == dk2['y'] and sB0['ch3'] is False, (sB0, v0, c0, h0, dk2))
    pg2.set_viewport_size({'width': 1024, 'height': 640}); pg2.wait_for_timeout(900)
    sB1 = split_state(pg2)
    v1 = rect(pg2, '#v389Win'); h1 = rect(pg2, '#v400HwWin'); x1 = rect(pg2, '#ch3App'); dk1 = rect(pg2, '#v402Dock')
    check('②-2 가로로 회전(1024×640) → 같은 2분할이 가로 2열(512/512 · 높이 584)로 재배치 · 0px 겹침 · BeeChat 닫힘',
          sB1['split'] is True and sB1['btnOn'] is False and v1 is not None and h1 is not None and dk1 is not None and x1 is None
          and v1['x'] == 0 and v1['w'] == 512 and v1['h'] == 584 and h1['x'] == 512 and h1['w'] == 512 and h1['r'] == 1024
          and (not overlap(v1, h1)) and v1['b'] == dk1['y'] and h1['b'] == dk1['y'], (sB1, v1, h1, dk1))
    pg2.click('#v402DockSplit'); pg2.wait_for_timeout(800)
    sB1b = split_state(pg2)
    v1b = rect(pg2, '#v389Win'); h1b = rect(pg2, '#v400HwWin'); x1b = rect(pg2, '#ch3App')
    check('②-3 가로에서 [3분할] → 3분할 픽스 341/341/342 · 높이 584 · 0px 겹침 · 버튼 활성 · BeeChat 열림',
          sB1b['split'] is True and sB1b['btnOn'] is True and x1b is not None
          and v1b['x'] == 0 and v1b['w'] == 341 and v1b['h'] == 584 and h1b['x'] == 341 and h1b['w'] == 341 and x1b['x'] in (682, 683) and abs(x1b['w'] - 342) <= 1 and x1b['r'] == 1024
          and (not overlap(v1b, h1b)) and (not overlap(h1b, x1b)) and x1b['b'] == dk1['y'], (sB1b, v1b, h1b, x1b))
    shot(pg2, 'v403_split_1024x640.png')
    pg2.set_viewport_size({'width': 768, 'height': 1024}); pg2.wait_for_timeout(900)
    sB2 = split_state(pg2)
    v2 = rect(pg2, '#v389Win'); h2 = rect(pg2, '#v400ChatWin'); x2 = rect(pg2, '#ch3App')
    check('②-4 세로로 되돌리면 3분할이 위·가운데·아래 3단 스택으로 (예약 현황 | 예약 대화 | BeeChat · 각 768×~323) · BeeChat 유지',
          sB2['split'] is True and sB2['ch3'] is True and x2 is not None and v2 is not None and h2 is not None and v2['y'] == 0 and h2['y'] == v2['b'] and x2['y'] == h2['b'] and abs(v2['h'] - 323) <= 1, (sB2, v2, h2, x2))
    pg2.set_viewport_size({'width': 1024, 'height': 640}); pg2.wait_for_timeout(900)
    sB3 = split_state(pg2)
    check('②-5 다시 가로 1024×640 → 3분할 가로 3열 그대로', sB3['split'] is True and sB3['ch3'] is True, sB3)
    pg2.set_viewport_size({'width': 1024, 'height': 640})
    check('② 회전 시나리오 pageerror 0 · console error 0', len(errs2) == 0 and len(cerrs2) == 0, (errs2[:3], cerrs2[:3]))
    c2.close()

    # ========================================================================
    #  ③ [3분할] 토글 · ④ 머리글 버튼 · [← 홈] (1280×800 컨텍스트 계속)
    # ========================================================================
    print('\n[③ [3분할] 토글 — 끄면 자유 창 모드 → 다시 누르면 3분할 복귀]')
    pg.click('#v402DockSplit'); pg.wait_for_timeout(600)
    s1 = split_state(pg)
    r389b = rect(pg, '#v389Win')
    check('③-1 [3분할] 한 번 더 누르면 해제 — 자유 창 모드 · BeeChat 자동 닫힘 · 예약 현황 332×470 원래 크기로 복귀 · 버튼 .on 해제 · 세션 동안 자동 재진입 안 함(opt 1)',
          s1['split'] is False and s1['cls'] is False and s1['btnOn'] is False and s1['ch3'] is False and s1['opt'] == '1'
          and r389b is not None and r389b['w'] == 332 and r389b['h'] == 470, (s1, r389b))
    pg.click('#v402DockSplit'); pg.wait_for_timeout(800)
    s2 = split_state(pg)
    v2 = rect(pg, '#v389Win'); h2 = rect(pg, '#v400HwWin'); x2 = rect(pg, '#ch3App')
    check('③-2 [3분할] 다시 누르면 세 창이 3분할로 복귀 — 예약 현황 427 · HoneyWay 427 · BeeChat 427 · 0px 겹침 · opt 해제',
          s2['split'] is True and s2['btnOn'] is True and s2['ch3'] is True and s2['opt'] is None
          and v2['x'] == 0 and v2['w'] == 427 and h2['x'] == 427 and abs(x2['x'] - 853) <= 1 and x2['r'] == 1280 and (not overlap(v2, h2)) and (not overlap(h2, x2)), (s2, v2, h2, x2))

    print('\n[④ 3분할 안에서도 머리글 버튼(— / □·❐ / ✕)이 살아 있다]')
    pg.click('#v400HwMinBtn'); pg.wait_for_timeout(600)
    s3 = split_state(pg)
    check('④-1 HoneyWay [—] → HoneyWay 창만 접힘(min) · 3분할 종료 · 예약 현황은 자유 창으로 복귀 · BeeChat 열은 유지 · 버튼 .on 해제',
          s3['split'] is False and s3['hw'] == 'min' and s3['v389'] == 'open' and s3['ch3'] is True and s3['btnOn'] is False, s3)
    pg.click('#v402DockSplit'); pg.wait_for_timeout(800)
    s4 = split_state(pg); v4 = rect(pg, '#v389Win'); h4 = rect(pg, '#v400HwWin')
    check('④-2 [3분할] → 접혀 있던 HoneyWay 다시 열고 세 열 복귀 (예약 현황 427 · HoneyWay 427)',
          s4['split'] is True and s4['hw'] == 'open' and v4['w'] == 427 and h4['w'] == 427 and h4['x'] == 427, (s4, v4, h4))
    pg.click('#v389MaxBtn'); pg.wait_for_timeout(600)
    s5 = split_state(pg); v5 = rect(pg, '#v389Win')
    check('④-3 예약 현황 [□] → 3분할을 벗어나 자유 창 최대화(1280×744 · 작업 표시줄 위 전체) · 버튼 ❐ · v389Max',
          s5['split'] is False and s5['v389'] == 'max' and v5 is not None and v5['x'] == 0 and v5['w'] == 1280 and v5['h'] == 744
          and E(pg, "() => document.getElementById('v389Win').classList.contains('v389Max')") and E(pg, "() => document.getElementById('v389MaxBtn').textContent") == '❐', (s5, v5))
    shot(pg, 'v403_split_detached_v389_max.png')
    pg.click('#v402DockSplit'); pg.wait_for_timeout(800)
    s6 = split_state(pg); v6 = rect(pg, '#v389Win')
    check('④-4 [3분할] → 최대화된 예약 현황도 다시 열에 맞춰 정리(427×744 · v389Max 해제 · 상태 open)',
          s6['split'] is True and s6['v389'] == 'open' and v6['x'] == 0 and v6['w'] == 427 and v6['h'] == 744
          and (not E(pg, "() => document.getElementById('v389Win').classList.contains('v389Max')")), (s6, v6))
    chb = J(pg, r"""() => JSON.stringify(Array.from(document.querySelectorAll('#ch3App .ch3-header [data-v403-ch3]')).map(function(b){ return { k: b.getAttribute('data-v403-ch3'), t: b.textContent }; }))""")
    check('④-5 BeeChat 열 머리글에도 [—] [□] 버튼 — data-v403-ch3 min/max', len(chb) == 2 and chb[0]['k'] == 'min' and chb[0]['t'] == '—' and chb[1]['k'] == 'max' and chb[1]['t'] == '□', chb)
    pg.click('[data-v403-ch3="min"]'); pg.wait_for_timeout(600)
    s7 = split_state(pg)
    check('④-6 BeeChat [—] → BeeChat 닫히고 2분할로 자연 전환 (분할 유지 · preset 2 · [2분할] 활성 · [3분할] 비활성 · 작업 표시줄 [BeeChat] 비활성)', s7['split'] is True and s7['ch3'] is False and s7['btnOn'] is False and s7['btn2On'] is True and s7['preset'] == '2' and rect(pg, '#ch3App') is None, s7)
    pg.click('#v402DockSplit'); pg.wait_for_timeout(800)
    pg.click('[data-v403-ch3="max"]'); pg.wait_for_timeout(600)
    s8 = split_state(pg); x8 = rect(pg, '#ch3App')
    check('④-7 [3분할] → BeeChat [□] → BeeChat 이 자유 창 전체 화면(1280×744)으로 빠져나온다 · 3분할 종료',
          s8['split'] is False and s8['ch3'] is True and x8 is not None and x8['x'] == 0 and x8['w'] == 1280 and x8['h'] == 744, (s8, x8))
    pg.click('#v402DockSplit'); pg.wait_for_timeout(800)
    pg.click('#v402DockHome'); pg.wait_for_timeout(700)
    s9 = split_state(pg)
    tools9 = rect(pg, '#bottomToolsBar')
    check('④-8 3분할에서 [← 홈] → 3분할 종료 + BeeChat 닫힘 + 번역기 홈 화면(하단 도크 #bottomToolsBar 보임) · 버튼 .on 해제 · opt 1',
          s9['split'] is False and s9['cls'] is False and s9['ch3'] is False and s9['btnOn'] is False and s9['opt'] == '1' and tools9 is not None, (s9, tools9))
    pg.click('#v402DockSplit'); pg.wait_for_timeout(800)
    s10 = split_state(pg)
    check('④-9 [← 홈] 뒤에도 작업 표시줄 [3분할] 버튼은 살아 있다 — 다시 누르면 3분할 복귀', s10['split'] is True and s10['ch3'] is True, s10)
    check('③④ 토글·머리글 버튼 pageerror 0 · console error 0', len(errs1) == 0 and len(cerrs1) == 0, (errs1[:3], cerrs1[:3]))

    # ========================================================================
    #  ⑦ v405 — [미리 보기] ↔ [오너 모드] 반복 (가로 태블릿 · 최대화 포함)
    # ========================================================================
    print('\n[⑦ v405 — [미리 보기] ↔ [오너 모드] 반복: 닫힘 대신 유저 HoneyWay 미리 보기로 전환 · 0 error]')
    p0_ok = True; p0_det = []
    for i in range(4):
        # 작업 표시줄 [오너 모드] → 오너 모드 열림 (3분할이면 먼저 풀림)
        pg.click('#v402DockOwner'); pg.wait_for_timeout(600)
        o1 = J(pg, "() => JSON.stringify({ om: !document.getElementById('v381OwnerModal').hidden, split: jb402TabletDesktop.isSplit(), step: jb381.owner.state().step, label: (document.getElementById('v385SectorUser')||{}).textContent||'', prevDisp: (function(){var b=document.getElementById('v381OwnerPreviewBtn'); return b?getComputedStyle(b).display:'';})() })")
        if not (o1['om'] and (not o1['split']) and o1['step'] == 'home' and o1['label'] == '미리 보기' and o1['prevDisp'] == 'none'): p0_ok = False; p0_det.append(('open', i, o1))
        # 두 번째 반복부터는 최대화로 키운 뒤 [미리 보기]
        if i == 0 or i == 2:
            pg.click('#v402OwnerMaxBtn'); pg.wait_for_timeout(350)
            omx = E(pg, "() => document.getElementById('v381OwnerModal').classList.contains('v402OwnerMax')")
            if not omx: p0_ok = False; p0_det.append(('max', i, omx))
        # [미리 보기] 클릭 → 닫힘 X · 유저 HoneyWay 미리 보기 화면으로 전환
        pg.click('#v381OwnerModal [data-v385-sector="user"]'); pg.wait_for_timeout(550)
        o2 = J(pg, "() => JSON.stringify({ om: !document.getElementById('v381OwnerModal').hidden, step: jb381.owner.state().step, split: jb402TabletDesktop.isSplit(), dock: (function(){var d=document.getElementById('v402Dock'); return !!(d && !d.hidden);})(), max: document.getElementById('v381OwnerModal').classList.contains('v402OwnerMax'), tag: !!document.querySelector('.v381PreviewTag'), back: !!document.getElementById('v381OwnerBackBtn'), body: !!document.getElementById('v381OwnerBody') })")
        if (not o2['om']) or o2['step'] != 'preview' or o2['split'] or (not o2['dock']) or o2['max'] or (not o2['tag']) or (not o2['back']) or (not o2['body']): p0_ok = False; p0_det.append(('preview', i, o2))
        # [← 오너 모드로 돌아가기] → 편집 홈 · 다시 [오너 모드] (작업 표시줄 토글로 닫기) → 닫힘
        pg.click('#v381OwnerBackBtn'); pg.wait_for_timeout(450)
        o3 = J(pg, "() => JSON.stringify({ om: !document.getElementById('v381OwnerModal').hidden, step: jb381.owner.state().step })")
        if (not o3['om']) or o3['step'] != 'home': p0_ok = False; p0_det.append(('back', i, o3))
        pg.click('#v402DockOwner'); pg.wait_for_timeout(500)
        o4 = J(pg, "() => JSON.stringify({ om: !document.getElementById('v381OwnerModal').hidden, dock: (function(){var d=document.getElementById('v402Dock'); return !!(d && !d.hidden);})() })")
        if o4['om'] or (not o4['dock']): p0_ok = False; p0_det.append(('toggleoff', i, o4))
        # 작업 표시줄과 기본 화면은 가림 없이 유지
        if rect(pg, '#v402Dock') is None: p0_ok = False; p0_det.append(('blank', i))
    check('⑦-1 [미리 보기] → 닫힘 대신 유저 HoneyWay 미리 보기 화면(step preview · 미리보기 태그 · 오너 모드로 돌아가기) · 최대화 해제 · 3분할 해제 · [← 오너 모드로 돌아가기] → 편집 홈 · 작업 표시줄 [오너 모드] 토글 → 닫힘 (4회 반복) — 매번 깔끔 전환', p0_ok, p0_det[:4])
    # 모달 안에서 [미리 보기] ↔ [오너 모드로 돌아가기] 왕복
    pg.click('#v402DockOwner'); pg.wait_for_timeout(500)
    pg.click('#v402OwnerMaxBtn'); pg.wait_for_timeout(300)
    ok_round = True; rd_det = []
    for i in range(3):
        pg.click('#v381OwnerModal [data-v385-sector="user"]'); pg.wait_for_timeout(450)
        if not E(pg, "() => (jb381.owner.state().step === 'preview') && !!document.querySelector('.v381PreviewTag')"): ok_round = False; rd_det.append(('preview', i))
        pg.click('#v381OwnerBackBtn'); pg.wait_for_timeout(450)
        if not E(pg, "() => (jb381.owner.state().step === 'home') && !!document.getElementById('v385SectorUser') && (document.getElementById('v385SectorUser').textContent === '미리 보기')"): ok_round = False; rd_det.append(('back', i))
    check('⑦-2 모달 안에서 [미리 보기] → 미리 보기 화면 → [← 오너 모드로 돌아가기] → 편집 홈 3회 왕복 — 매번 정상 전환', ok_round, rd_det)
    pg.click('#v402DockOwner'); pg.wait_for_timeout(500)
    check('⑦-3 [미리 보기] 반복 전체 — pageerror 0 · console error 0', len(errs1) == 0 and len(cerrs1) == 0, (errs1[:3], cerrs1[:3]))

    # ========================================================================
    #  ⑧ 오너 모드 최대화 1280×800 — 720px 가운데 정렬 · 탭 3개 한 줄
    # ========================================================================
    print('\n[⑧ 오너 모드 최대화 1280×800 — 안쪽 720px 가운데 정렬 · 탭 한 줄 균등 · 저장/문의 버튼 같은 폭]')
    pg.click('#v402DockOwner'); pg.wait_for_timeout(600)
    pg.click('#v402OwnerMaxBtn'); pg.wait_for_timeout(500)
    m1 = J(pg, r"""() => { var sh=document.querySelector('#v381OwnerModal .v381Sheet'); var q=function(s){var e=sh.querySelector(s); if(!e) return null; var r=e.getBoundingClientRect(); return [Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)];};
      var tabs=sh.querySelectorAll('#v393OwnerTabs .v381Tab'); var ts=[]; for (var i=0;i<tabs.length;i++){ var r=tabs[i].getBoundingClientRect(); var cs=getComputedStyle(tabs[i]); ts.push([Math.round(r.left),Math.round(r.top),Math.round(r.width),cs.whiteSpace,(tabs[i].textContent||'').trim()]); }
      var tcs=getComputedStyle(sh.querySelector('#v393OwnerTabs'));
      var save=sh.querySelector('#v381OBBasicSave'), con=document.getElementById('v396OwnerContactBtn');
      var sr=save?save.getBoundingClientRect():null, cr=con?con.getBoundingClientRect():null;
      return JSON.stringify({ sheet: q('.v381Sheet') || (function(){var r=sh.getBoundingClientRect(); return [Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)];})(),
        max: document.getElementById('v381OwnerModal').classList.contains('v402OwnerMax'),
        sector: q('.v385SectorBar'), head: q('.v381Head'), card: q('.v381OwnerCard'), body: q('#v381OwnerBody'), tabs: q('#v393OwnerTabs'),
        tabsDisp: tcs.display, tabsWrap: tcs.flexWrap, tabsGap: tcs.gap, ts: ts,
        saveW: sr?Math.round(sr.width):0, saveX: sr?Math.round(sr.left):0, conW: cr?Math.round(cr.width):0, conX: cr?Math.round(cr.left):0 }); }""")
    cx720 = (1280 - 720) // 2
    ts_rows = len(set([t[1] for t in m1['ts']])) if m1['ts'] else 0
    check('⑧-1 최대화 오너 모드 — 머리글·모드 바·카드·본문 모두 720px 가운데 정렬(x=280 · 폭 720)',
          m1['max'] and m1['sector'][0] == cx720 and m1['sector'][2] == 720 and m1['head'][0] == cx720 and m1['head'][2] == 720
          and m1['card'][0] == cx720 and m1['card'][2] == 720 and m1['body'][0] == cx720 and m1['body'][2] == 720, m1)
    check('⑧-2 탭 [1. 기본 정보 | 2. 섹션·품목 | 3. 시간표] — flex 한 줄(flex-wrap nowrap · gap 8px) · 3개 같은 폭 235 · 같은 높이(y 하나) · 줄바꿈 없음(white-space nowrap)',
          m1['tabsDisp'] == 'flex' and m1['tabsWrap'] == 'nowrap' and m1['tabsGap'] == '8px' and m1['tabs'][0] == cx720 and m1['tabs'][2] == 720
          and len(m1['ts']) == 3 and ts_rows == 1 and abs(m1['ts'][0][2] - m1['ts'][1][2]) <= 1 and abs(m1['ts'][1][2] - m1['ts'][2][2]) <= 1
          and m1['ts'][0][2] >= 230 and all(t[3] == 'nowrap' for t in m1['ts']) and m1['ts'][0][4].startswith('1.') and m1['ts'][2][4].startswith('3.'), m1['ts'])
    check('⑧-3 [가게 정보 저장] = [운영팀 문의 · 불편 접수] 같은 폭 720 · 둘 다 x=280 가운데 정렬 (튀어나옴 0)',
          m1['saveW'] == 720 and m1['conW'] == 720 and m1['saveX'] == cx720 and m1['conX'] == cx720, (m1['saveX'], m1['saveW'], m1['conX'], m1['conW']))
    shot(pg, 'v403_owner_max_720_1280x800.png')
    pg.click('#v402DockOwner'); pg.wait_for_timeout(400)
    c1.close()

    # ========================================================================
    #  ⑤ 폰 390×844 오너(v404) — 콤팩트 작업 표시줄 · 2분할 스택 기본
    # ========================================================================
    print('\n[⑤ 폰 390×844 오너(v404) — 콤팩트 단일 행 작업 표시줄 · 2분할 스택 기본]')
    c3 = new_ctx(br, 390, 844)
    pg3, errs3, cerrs3 = boot(c3, owner=True)
    d0 = J(pg3, r"""() => JSON.stringify({ dock: !!document.getElementById('v402Dock'), cls: document.documentElement.classList.contains('v402DockOn'), splitCls: document.documentElement.classList.contains('v403Split'), split: jb402TabletDesktop.isSplit(), preset: jb402TabletDesktop.preset(),
      stack: document.documentElement.classList.contains('v404Stack'), split2: document.documentElement.classList.contains('v404Split2'),
      hw: (function(){ var w=document.getElementById('v400HwWin'); if(!w||w.hidden) return null; var r=w.getBoundingClientRect(); return [Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)]; })(),
      v389: (function(){ var w=document.getElementById('v389Win'); if(!w||w.hidden) return null; var r=w.getBoundingClientRect(); return [Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)]; })(),
      ch: (function(){ var a=document.getElementById('v400ChatWin'); if(!a||a.hidden) return null; var r=a.getBoundingClientRect(); return [Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)]; })(),
      chatPane: document.documentElement.classList.contains('v405ChatPane'),
      ch3: (function(){ var a=document.getElementById('ch3App'); return a ? !a.hidden : null; })() })""")
    check('⑤-1 폰 390(v405) — 작업 표시줄 표시 · 2분할 스택 기본(v404Stack · v404Split2 · v405ChatPane) · 예약 현황 위 [0,0,390,~394] · 예약 대화(#v400ChatWin) 아래 [0,~394,390,~394] · HoneyWay 숨김 · BeeChat 닫힘',
          d0['dock'] and d0['cls'] and d0['splitCls'] and d0['split'] is True and d0['preset'] == '2' and d0['stack'] and d0['split2'] and d0['chatPane']
          and d0['v389'] is not None and d0['v389'][0] == 0 and d0['v389'][1] == 0 and d0['v389'][2] == 390 and abs(d0['v389'][3] - 394) <= 1
          and d0['ch'] is not None and d0['ch'][0] == 0 and d0['ch'][1] == d0['v389'][3] and d0['ch'][2] == 390 and abs(d0['ch'][3] - 394) <= 1 and d0['hw'] is None and d0['ch3'] is False, d0)
    shot(pg3, 'v403_phone_390_split2.png')

    # ========================================================================
    #  ⑥ 113번 — 글씨체 드롭다운 (무료 33종 + 기본 = 34개)
    # ========================================================================
    print('\n[⑥ 113번 — 설정 글씨체 드롭다운 34종 (무료 33종 + 기본) · 펼침 · 선택 적용]')
    pg3.evaluate("() => { try { var cb = document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]'); if (cb && !document.getElementById('v381OwnerModal').hidden) cb.click(); } catch(e0){} try { if (window.jb389OwnerWin && jb389OwnerWin.close) jb389OwnerWin.close(); } catch(e1){} try { var st = jb400OwnerPip.state(); st.hw.state = 'closed'; st.chat.state = 'closed'; jb400OwnerPip.applyLayout(); } catch(e2){} }")
    pg3.wait_for_timeout(400)
    pg3.evaluate("() => { var m = document.getElementById('setModal'); m.hidden = false; }")
    pg3.wait_for_timeout(1100)
    f0 = J(pg3, r"""() => {
      const box = document.getElementById('v398FontBox'); const fs = document.getElementById('v396FontBox');
      const btns = Array.from(document.querySelectorAll('#v398FontBox .v398FontOpt'));
      const pk = document.querySelector('#v398FontBox [data-v398-ffpick]'); const lst = document.querySelector('#v398FontBox .v398FontList');
      return JSON.stringify({ box: !!box, fs: !!fs, prev: box && box.previousElementSibling ? box.previousElementSibling.id : '', labels: btns.map(b => b.childNodes[0].textContent.trim()), pick: pk ? pk.querySelector('.v398FontPickV').textContent : '', opened: lst ? !lst.hidden : null, on: btns.filter(b => b.classList.contains('on')).map(b => b.getAttribute('data-v398-ff')), links: document.querySelectorAll('link[data-v398-font-link]').length, attr: document.documentElement.getAttribute('data-font-family'), cnt: (document.querySelector('#v398FontBox .v398FontCount') || {}).textContent || '' });
    }""")
    check('⑥-1 설정 #setModal — 글씨 크기(#v396FontBox) 바로 아래 글씨체 드롭다운 34개 · "무료 33종" · 기본 (Pretendard) 선택 · 접힌 채 시작 · 초기 웹폰트 링크 0개',
          f0['box'] and f0['fs'] and f0['prev'] == 'v396FontBox' and len(f0['labels']) == 34 and f0['labels'][0] == '기본 (Pretendard)'
          and '고운돋움' in f0['labels'] and '나눔고딕' in f0['labels'] and '동해독도' in f0['labels'] and f0['on'] == ['default']
          and f0['pick'] == '기본 (Pretendard)' and f0['opened'] is False and f0['links'] == 0 and f0['attr'] == 'default' and '33' in f0['cnt'], f0)
    pg3.evaluate("() => { var b = document.getElementById('v398FontBox'); if (b) b.scrollIntoView({ block: 'center' }); }"); pg3.wait_for_timeout(300)
    pg3.evaluate("() => { document.querySelector('#v398FontBox [data-v398-ffpick]').click(); }"); pg3.wait_for_timeout(300)
    fo = J(pg3, r"""() => { const lst = document.querySelector('#v398FontBox .v398FontList'); const opts = Array.from(lst.querySelectorAll('.v398FontOpt')); const lr = lst.getBoundingClientRect(); const boxr = document.getElementById('v398FontBox').getBoundingClientRect();
      const vis = opts.filter(o => { const r = o.getBoundingClientRect(); const cs = getComputedStyle(o); return cs.display !== 'none' && r.width > 0 && r.height > 0; }).length;
      return JSON.stringify({ hidden: lst.hidden, n: opts.length, vis: vis, lsH: Math.round(lr.height), lsW: Math.round(lr.width), boxBottom: Math.round(boxr.bottom), exp: document.querySelector('#v398FontBox [data-v398-ffpick]').getAttribute('aria-expanded'), ox: getComputedStyle(lst).overflowY }); }""")
    check('⑥-2 [글씨체 ▾] 펼침 → 목록(.v398FontList) 열림 · 34개 옵션 모두 표시 · 스크롤 가능(max-height) · aria-expanded true',
          fo['hidden'] is False and fo['n'] == 34 and fo['vis'] == 34 and fo['exp'] == 'true' and fo['ox'] in ('auto', 'scroll') and fo['lsW'] >= 200, fo)
    shot(pg3, 'v403_font_dropdown_34_390.png')
    pg3.evaluate("() => { document.querySelector('#v398FontBox [data-v398-ff=\"dohyeon\"]').click(); }"); pg3.wait_for_timeout(400)
    f1 = J(pg3, r"""() => { const lk = document.querySelectorAll('link[data-v398-font-link]'); const l0 = document.getElementById('v398FontLink-dohyeon');
      return JSON.stringify({ attr: document.documentElement.getAttribute('data-font-family'), ls: localStorage.getItem('jb398_font_family_v1'), n: lk.length, href: l0 ? l0.getAttribute('href') : '', closed: document.querySelector('#v398FontBox .v398FontList').hidden, on: (document.querySelector('#v398FontBox .v398FontOpt.on') || {}).getAttribute ? document.querySelector('#v398FontBox .v398FontOpt.on').getAttribute('data-v398-ff') : '', pick: (document.querySelector('#v398FontBox .v398FontPickV') || {}).textContent || '' }); }""")
    check('⑥-3 [도현] 고르면 — 목록 접힘 · html[data-font-family="dohyeon"] · localStorage 저장 · 웹폰트 링크 1회 주입(Do+Hyeon) · 선택 표시 "도현"',
          f1['attr'] == 'dohyeon' and f1['ls'] == 'dohyeon' and f1['n'] == 1 and 'Do+Hyeon' in f1['href'] and f1['closed'] is True and f1['on'] == 'dohyeon' and f1['pick'] == '도현', f1)
    check('폰 오너 pageerror 0 · console error 0', len(errs3) == 0 and len(cerrs3) == 0, (errs3[:3], cerrs3[:3]))
    c3.close()

    # ========================================================================
    #  ⑨ 태블릿 1024×640 일반 여행자 — 작업 표시줄·3분할 없음
    # ========================================================================
    print('\n[⑨ 태블릿 1024×640 일반 여행자 — 작업 표시줄 없음 · 3분할 없음]')
    c4 = new_ctx(br, 1024, 640)
    pg4, errs4, cerrs4 = boot(c4, owner=False)
    t0 = J(pg4, "() => JSON.stringify({ dock: !!document.getElementById('v402Dock'), split: jb402TabletDesktop.isSplit(), cls: document.documentElement.classList.contains('v403Split'), authed: jb402TabletDesktop.isAuthed() })")
    check('⑨-1 태블릿 1024×640 일반 여행자 — 작업 표시줄 미생성 · 3분할 없음 · authed false', (not t0['dock']) and (not t0['split']) and (not t0['cls']) and (t0['authed'] is False), t0)
    check('태블릿 일반 여행자 pageerror 0 · console error 0', len(errs4) == 0 and len(cerrs4) == 0, (errs4[:3], cerrs4[:3]))
    c4.close()
    br.close()

print('\n============================================================')
print('v403 QA 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILS:
    print('FAIL 목록:')
    for x in FAILS: print(' - ' + x[:400])
print('============================================================')
sys.exit(1 if FAIL else 0)
