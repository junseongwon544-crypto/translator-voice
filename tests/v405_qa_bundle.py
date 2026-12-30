#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v407 (1.0.209 / 405) QA — v404 실기기 피드백 9건: ① 읽어주기 WebView 폴백 ② 하단 창 토글+bringToFront ③ 3분할 BeeChat 닫기→2분할 ④ [미리 보기] 전환
  ⑤ 가로 4창/세로 3버튼 정리 ⑥ 핸즈프리 정중앙 투명 자막 ⑦ 오너 헤더 1줄 ⑧ 사진 전환 효과 실시간 미리 보기 ⑨ 가게 상세 섹션 사진 4:3 가운데 정렬
  ⓪ 정적 — 버전 1.0.209/404 · 미러 SHA-256 · esprima ES5 · v404 공지 7개 국어 · links/privacy diff 0 · v404 표식(P0 오버레이 z 100069 포함)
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
SHOTS = '/workspace/work/v405-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = '34f009351401dcce4902e15a9da983f1cb1ecf6b'   # v404 최종(= v405 출발점)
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
print('\n[⓪ 정적 — 버전 1.0.209/405 · 미러 SHA-256 · esprima ES5 · v406 공지 · links/privacy diff 0 · v405 표식]')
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

check('⓪-3 build.gradle.kts versionCode 404 · versionName "1.0.209"',
      re.search(r'versionCode\s*=\s*409\b', gradle) is not None and 'versionName = "1.0.209"' in gradle)
try:
    prev_idx_bytes = int(subprocess.run(['git', '-C', ROOT, 'cat-file', '-s', BASE_SHA + ':index.html'], capture_output=True, text=True, timeout=20).stdout.strip())
except Exception:
    prev_idx_bytes = -1
check('⓪-4 index.html 1.0.209 — 푸터 2곳 · V265_VERSION 204/404 · ver 폴백 204 · 1.0.203 0회 · 크기 변화 0 B (v403 그대로 %d B · 이전 %d B) · ≤ 4,300,000 B' % (idx_bytes, prev_idx_bytes),
      html.count('June bee Version 1.0.209') == 2 and "var V265_VERSION = '1.0.' + '209', V265_VERSION_CODE = 409;" in html
      and "if(!ver) ver = '1.0.' + '209';" in html and '1.0.203' not in html
      and idx_bytes == prev_idx_bytes and idx_bytes <= 4300000)
check('⓪-5 v160 1.0.209 (7) · v349 1.0.209 (7) · v342 1.0.209/404 · v397 fallback 1.0.209',
      v160.count('June bee Version 1.0.209') == 7 and v349.count('June bee Version 1.0.209') == 7
      and "var VERSION = '1.0.209', VERSION_CODE = 409;" in v342 and "return '1.0.209';" in v397)

EMOJI = re.compile('[\\U0001F000-\\U0001FAFF\\u2600-\\u26FF\\u2700-\\u27BF\\uFE0F\\u200D]')
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\s*\n", notices, re.S)
ttls = [('ko', 'June bee v409 업데이트'), ('en', 'June bee v409 Update'), ('ja', 'June bee v409 アップデート'),
        ('zh', 'June bee v409 更新'), ('th', 'June bee v409 อัปเดต'), ('vi', 'June bee v409 cập nhật'), ('es', 'June bee v409 actualización')]
ok_n = True; det_n = []; nb_ko = ''
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S)
    if not mm: ok_n = False; det_n.append(lg + ':missing'); continue
    v = mm.group(1); head = v.split('</div>', 1)[0]
    if not v.startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'): ok_n = False; det_n.append(lg + ':title')
    if EMOJI.search(head): ok_n = False; det_n.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok_n = False; det_n.append(lg + ':hangul')
    if not v.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v408'): ok_n = False; det_n.append(lg + ':2nd')
    if lg == 'ko': nb_ko = notices
check('⓪-6 notices.js 최상단 v406 공지 7개 국어 · 이모지 0 · 비한국어 한글 0 · 바로 아래 v403 카드', ok_n, det_n[:5])
check('⓪-7 v404 공지 핵심 항목 (한국어) — 2분할 · 3분할 · 예약 현황 · HoneyWay · BeeChat · 핸즈프리 · QR 스캔 · 읽어주기 · 포스 · 작업 표시줄 · 바로 예약 (v406 부터 notices 전체에서 확인)',
      all(x in notices for x in ['2분할', '3분할', '예약 현황', 'HoneyWay', 'BeeChat', '핸즈프리', 'QR 스캔', '읽어주기', '포스', '작업 표시줄', '바로 예약']))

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

check('⓪-10 v402-tablet-desktop.js VERSION 405 · v347-gems v402 로더 1회',
      'var VERSION = 405;' in V402 and V347.count('v402-tablet-desktop') >= 1)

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

def new_ctx(br, vw, vh, bridge_after=None):
    ctx = br.new_context(viewport={'width': vw, 'height': vh}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(BRIDGE); ctx.add_init_script(INIT_JS)
    if bridge_after: ctx.add_init_script(bridge_after)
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
  split: jb402TabletDesktop.isSplit(), preset: jb402TabletDesktop.preset(), stack: jb402TabletDesktop.isStacked(), posHome: jb402TabletDesktop.posHome(), chatPane: jb402TabletDesktop.chatPane(),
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
#  ⓪-b v405 정적 표식
# ============================================================================
V405UX = rd(os.path.join(ROOT, 'modules/v405-ux.js'))
V398 = rd(os.path.join(ROOT, 'modules/v398-ux.js'))
V381 = rd(os.path.join(ROOT, 'modules/v381-booking.js'))
print('\n[⓪-b v405 정적 표식 — v402 v405 부품 · v405-ux.js 사진 효과 미리 보기 · v381 [미리 보기] · v398 4:3]')
check('⓪-11 v402 v405 표식 — VERSION 405 · v405ChatPane · applyDockOrientation(v405Port/v405Land) · tryOpenChatPane · rearmPanesForSplit · jb405Caption/#v405Cap · bridgeTts/nativeTts · 탭·버튼 숨김 CSS',
      'var VERSION = 405;' in V402 and all(x in V402 for x in ['v405ChatPane', 'function applyDockOrientation', 'function tryOpenChatPane', 'function rearmPanesForSplit',
                                                              'jb405Caption', 'jb405CaptionHide', 'v405Cap', 'function captionShow', 'function captionHide', 'function bridgeTts', 'function nativeTts',
                                                              'v405Land', 'v405Port', '#ch3Tabs5 .ch3-tabAuto{display:none !important}', '.v400HwBtns{display:none !important}',
                                                              '.v381OwnerBar #v381OwnerPreviewBtn{display:none !important}', '#v389OpenWinBtn{white-space:nowrap !important', 'pointer-events:none']))
check('⓪-12 v405-ux.js 사진 전환 효과 미리 보기 — jb405Ux · #v405Hp · 12종 효과 CSS(data-fx) · 3종 속도 · 닫기(#v405HpClose) · v347 로더 등록 · assets 미러',
      len(V405UX) > 8000 and all(x in V405UX for x in ['window.jb405Ux', 'v405Hp', 'v405HpStage', 'v405HpClose', 'v397HeroEffect', 'v397HeroSpeed', 'fade_zoom', 'pan_kb', 'card_stack', 'blur_fade', 'flip',
                                                     'v405HpEmpty', 'data-fx']) and "files = ['v402-tablet-desktop.js', 'v405-ux.js', 'v406-ux.js', 'v407-ux.js', 'v408-ux.js']" in V347
      and os.path.exists(os.path.join(ASSETS, 'modules', 'v405-ux.js')))
check('⓪-13 v381 [미리 보기] 라벨 · v398 섹션 사진 4:3 가운데 정렬 CSS · v406 공지 핵심 항목(한국어)',
      "미리 보기" in V381 and 'ownerEnterPreview' in V381 and 'aspect-ratio:4/3' in V398 and 'object-fit:cover!important' in V398
      and all(x in notices for x in ['읽어주기', '핸즈프리', '자막', '미리 보기', '4:3', '2분할', '3분할', '작업 표시줄', '예약 대화', 'BeeChat', 'HoneyWay', 'QR 스캔', '바로 예약']), '')

# ============================================================================
#  Playwright QA
# ============================================================================
with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  ① 1280×800 오너 — 가로 3분할 기본(427×3) · 작업 표시줄 10버튼(중복 [예약 대화] 제거) · 중복 3버튼/탭 숨김
    # ========================================================================
    print('\n[① 1280×800 오너 — 가로 3분할 기본 · 작업 표시줄 10버튼(4창) · HoneyWay 내부 중복 3버튼·BeeChat HoneyWay 탭 숨김]')
    c1 = new_ctx(br, 1280, 800)
    pg, errs1, cerrs1 = boot(c1, owner=True)
    pg.wait_for_timeout(500)
    s0 = state(pg)
    r389 = rect(pg, '#v389Win'); rhw = rect(pg, '#v400HwWin'); rc = rect(pg, '#ch3App'); rdk = rect(pg, '#v402Dock')
    check('①-1 1280×800 오너 — 3분할 기본(preset 3 · v405Land) · 세 열 427/427/427 · 높이 744(작업 표시줄 56 위) · 0px 겹침 · 작업 표시줄 표시',
          s0['split'] is True and s0['preset'] == '3' and s0['stack'] is False and 'v405Land' in s0['cls'] and 'v405ChatPane' not in s0['cls']
          and rdk is not None and rdk['y'] == 744 and rdk['h'] == 56
          and r389 is not None and rhw is not None and rc is not None
          and r389['x'] == 0 and r389['w'] == 427 and rhw['x'] == 427 and rhw['w'] == 427 and rc['x'] in (853, 854) and abs(rc['w'] - 427) <= 1
          and r389['h'] == 744 and rhw['h'] == 744 and rc['h'] == 744 and rc['r'] == 1280
          and (not overlap(r389, rhw)) and (not overlap(rhw, rc)) and rc['b'] == rdk['y'], (s0, r389, rhw, rc, rdk))
    db = dock_btns(pg)
    ids = [b['id'] for b in db]; lbs = [b['lb'] for b in db]
    check('①-2 (v406) 가로 작업 표시줄 11버튼 — [← 홈] [메인] [HoneyWay] [예약 현황] [BeeChat] [오너 모드] [2분할] [3분할] [핸즈프리] [QR 스캔] [읽어주기] · 중복 [예약 대화] 버튼 없음(숨김)',
          ids == ['v402DockHome', 'v406DockMain', 'v402DockHw', 'v402DockV389', 'v402DockCh3', 'v402DockOwner', 'v402DockSplit2', 'v402DockSplit', 'v402DockHands', 'v402DockQr', 'v402DockTts']
          and lbs == ['← 홈', '메인', 'HoneyWay', '예약 현황', 'BeeChat', '오너 모드', '2분할', '3분할', '핸즈프리', 'QR 스캔', '읽어주기']
          and E(pg, "() => { var b=document.getElementById('v402DockChat'); return !b || b.hidden || getComputedStyle(b).display === 'none'; }"), lbs)
    xs = [b['x'] for b in db]
    inside = all(b['x'] >= 0 and b['r'] <= 1280 and b['y'] >= rdk['y'] and b['b'] <= 800 for b in db)
    noov = all(not overlap(db[i], db[i + 1]) for i in range(len(db) - 1))
    check('①-3 11버튼 모두 작업 표시줄 안 · 왼쪽→오른쪽 순서(x 증가) · 겹침 0 · [3분할] 활성(.on · aria-pressed true) · [2분할] 비활성',
          inside and noov and xs == sorted(xs) and len(set(xs)) == 11 and db[7]['on'] and (not db[6]['on']) and db[7]['pressed'] == 'true' and db[6]['pressed'] == 'false', (xs, inside, noov))
    ded = J(pg, r"""() => JSON.stringify({
      hwBtnsDisp: (function(){ var e=document.querySelector('#v400HwBody .v400HwBtns'); return e ? getComputedStyle(e).display : 'missing'; })(), hwBtnsN: document.querySelectorAll('#v400HwBody .v400HwBtns button').length,
      hwBtnsTxt: Array.from(document.querySelectorAll('#v400HwBody .v400HwBtns button')).map(function(b){ return b.textContent.trim(); }).join('|'),
      autoDisp: (function(){ var a=document.querySelector('#ch3Tabs5 .ch3-tabAuto'); return a ? getComputedStyle(a).display : 'missing'; })(), tabs5: document.querySelectorAll('#ch3Tabs5 .ch3-tab').length })""")
    check('①-4 가로 복스 중복 정리 — HoneyWay 창 내부 3버튼(.v400HwBtns: 오너 모드·예약 현황·예약 대화 — DOM 유지) 숨김 · BeeChat 하단 HoneyWay 탭(.ch3-tabAuto) 숨김',
          ded['hwBtnsDisp'] == 'none' and ded['hwBtnsN'] == 3 and ('오너 모드' in ded['hwBtnsTxt']) and ('예약 대화' in ded['hwBtnsTxt']) and ded['autoDisp'] == 'none' and ded['tabs5'] == 5, ded)
    shot(pg, 'v405_landscape_pos_dedup_1280x800.png')

    # ========================================================================
    #  ② 가로 [2분할] ↔ [3분할] · 3분할 BeeChat [—] → 2분할 · 작업 표시줄 창 토글 + bringToFront
    # ========================================================================
    print('\n[② 가로 [2분할]↔[3분할] · 3분할 BeeChat [—]→2분할 · 창 버튼 토글(열린 창 다시 누르면 그 창만 닫힘 · 가려진 창은 맨 앞으로)]')
    pg.click('#v402DockSplit2'); pg.wait_for_timeout(700)
    s1 = state(pg)
    v2 = rect(pg, '#v389Win'); h2 = rect(pg, '#v400HwWin'); c2r = rect(pg, '#ch3App')
    check('②-1 [2분할] → 예약 현황 640 | HoneyWay 640 · 높이 744 · 0px 겹침 · BeeChat 닫힘(작업 표시줄 [BeeChat] 비활성) · [2분할].on [3분할] off · preset 저장',
          s1['split'] is True and s1['preset'] == '2' and s1['ch3'] is False and v2 is not None and h2 is not None and c2r is None
          and v2['x'] == 0 and v2['w'] == 640 and h2['x'] == 640 and h2['w'] == 640 and h2['r'] == 1280 and v2['h'] == 744 and h2['h'] == 744
          and (not overlap(v2, h2)) and E(pg, "() => localStorage.getItem('jb404_pos_preset_v1')") == '2'
          and dock_btns(pg)[6]['on'] and (not dock_btns(pg)[7]['on']) and (not dock_btns(pg)[4]['on']), (s1, v2, h2, c2r))
    pg.click('#v402DockCh3'); pg.wait_for_timeout(800)
    s2 = state(pg)
    check('②-2 2분할에서 작업 표시줄 [BeeChat] → 3분할(예약 현황 427 | HoneyWay 427 | BeeChat 427) · preset 3 · [3분할].on',
          s2['split'] is True and s2['preset'] == '3' and s2['ch3'] is True and dock_btns(pg)[7]['on']
          and rect(pg, '#v389Win')['w'] == 427 and rect(pg, '#v400HwWin')['x'] == 427 and abs(rect(pg, '#ch3App')['w'] - 427) <= 1, s2)

    # 3분할에서 BeeChat [—] → BeeChat 만 닫히고 2분할로 자연 전환 (v403 항목 ③)
    pg.wait_for_timeout(2600)   # 분할 전환 유예(2.4s) 뒤
    pg.click('[data-v403-ch3="min"]'); pg.wait_for_timeout(800)
    s3 = state(pg); v3 = rect(pg, '#v389Win'); h3 = rect(pg, '#v400HwWin')
    check('③-1 3분할 BeeChat [—] → BeeChat 닫히고 2분할로 자연 전환 (분할 유지 · 예약 현황 640 | HoneyWay 640 · preset 2 · [2분할].on · [BeeChat] 비활성)',
          s3['split'] is True and s3['preset'] == '2' and s3['ch3'] is False and rect(pg, '#ch3App') is None
          and v3 is not None and h3 is not None and v3['w'] == 640 and h3['x'] == 640 and h3['w'] == 640
          and dock_btns(pg)[6]['on'] and (not dock_btns(pg)[4]['on']) and (not dock_btns(pg)[7]['on']), (s3, v3, h3))
    # 3분할에서 작업 표시줄 [BeeChat] 버튼 다시 누름 → BeeChat 칸만 닫히고 2분할로 자연 전환 (가로)
    pg.click('#v402DockSplit'); pg.wait_for_timeout(700)
    s3b = state(pg)
    pg.click('#v402DockCh3'); pg.wait_for_timeout(800)
    s3c = state(pg)
    check('③-2 3분할에서 작업 표시줄 [BeeChat] 버튼 다시 누름 → BeeChat 칸만 닫히고 2분할로 자연 전환 (분할 유지 · preset 2 · BeeChat 0 · 예약 현황 640 | HoneyWay 640 · [2분할].on [BeeChat] off)',
          s3b['split'] is True and s3b['preset'] == '3' and s3b['ch3'] is True
          and s3c['split'] is True and s3c['preset'] == '2' and s3c['ch3'] is False and rect(pg, '#ch3App') is None
          and rect(pg, '#v389Win')['w'] == 640 and rect(pg, '#v400HwWin')['x'] == 640
          and dock_btns(pg)[6]['on'] and (not dock_btns(pg)[4]['on']), (s3b, s3c))
    # 2분할에서 다시 [3분할] → 3분할 복귀
    pg.click('#v402DockSplit'); pg.wait_for_timeout(800)
    s4 = state(pg)
    check('②-3 [3분할] 다시 → 3분할 복귀 · BeeChat 열림 · 427/427/427', s4['split'] is True and s4['preset'] == '3' and s4['ch3'] is True and rect(pg, '#ch3App')['w'] >= 426 and dock_btns(pg)[7]['on'], s4)

    # v405 항목 2 — 3분할(가로)에서 열려 있는 [HoneyWay] 다시 누르면 그 항목만 단독 닫힘(최소화)
    pg.wait_for_timeout(600)
    pg.click('#v402DockHw'); pg.wait_for_timeout(800)
    s5 = state(pg); v5 = rect(pg, '#v389Win'); c5 = rect(pg, '#ch3App')
    check('②-4 3분할에서 열린 [HoneyWay] 버튼 다시 누름 → HoneyWay 만 최소화(min) · 분할 해제 · 예약 현황·BeeChat 창은 열린 채 유지 · [HoneyWay] 비활성',
          s5['split'] is False and s5['hw'] == 'min' and s5['v389'] == 'open' and s5['ch3'] is True and rect(pg, '#v400HwWin') is None
          and v5 is not None and c5 is not None and (not dock_btns(pg)[2]['on']), (s5, v5, c5))
    # 가려진 창 버튼 → 맨 앞으로 (bringToFront) · 앞에 있는 창 버튼 다시 → 최소화 · 최소화된 창 버튼 → 복원 + 맨 앞
    pg.evaluate("() => { try { jb402TabletDesktop.bringToFront('ch3'); } catch(e) {} }"); pg.wait_for_timeout(200)
    fr0 = E(pg, "() => jb402TabletDesktop.frontKind()")
    pg.click('#v402DockV389'); pg.wait_for_timeout(500)
    s6 = state(pg); fr1 = E(pg, "() => jb402TabletDesktop.frontKind()")
    check('②-5 ch3 가 맨 앞일 때 작업 표시줄 [예약 현황] → 뒤에 가려져 있던 예약 현황 창이 맨 위로 올라옴(bringToFront · frontKind v389 · 창 유지)',
          fr0 == 'ch3' and fr1 == 'v389' and s6['v389'] == 'open' and s6['split'] is False, (fr0, fr1, s6))
    pg.click('#v402DockV389'); pg.wait_for_timeout(600)
    s7 = state(pg)
    check('②-6 맨 앞의 [예약 현황] 다시 누름 → 그 창만 최소화(min · 창 숨김) · 다른 창 유지', s7['v389'] == 'min' and rect(pg, '#v389Win') is None and s7['ch3'] is True, s7)
    pg.click('#v402DockV389'); pg.wait_for_timeout(600)
    s8 = state(pg); fr2 = E(pg, "() => jb402TabletDesktop.frontKind()")
    check('②-7 최소화된 [예약 현황] 다시 누름 → 창 복원 + 맨 앞 (frontKind v389)', s8['v389'] == 'open' and rect(pg, '#v389Win') is not None and fr2 == 'v389', (s8, fr2))
    # 최소화된 [HoneyWay] 버튼 → 복원 + 맨 앞
    pg.click('#v402DockHw'); pg.wait_for_timeout(600)
    s9 = state(pg); fr3 = E(pg, "() => jb402TabletDesktop.frontKind()")
    check('②-8 최소화된 [HoneyWay] 다시 누름 → 창 복원 + 맨 앞 (frontKind hw)', s9['hw'] == 'open' and rect(pg, '#v400HwWin') is not None and fr3 == 'hw', (s9, fr3))
    # 2분할에서 열린 창(예약 현황) 버튼 다시 → 그 칸만 닫힘
    pg.click('#v402DockSplit2'); pg.wait_for_timeout(700)
    s10 = state(pg)
    pg.click('#v402DockV389'); pg.wait_for_timeout(800)
    s11 = state(pg)
    check('②-9 2분할에서 열린 [예약 현황] 다시 누름 → 예약 현황 칸만 최소화 · 분할 해제 · HoneyWay 창은 열린 채 유지 · [2분할] 비활성',
          s10['split'] is True and s10['preset'] == '2' and s11['split'] is False and s11['v389'] == 'min' and s11['hw'] == 'open'
          and rect(pg, '#v389Win') is None and rect(pg, '#v400HwWin') is not None, (s10, s11))

    # ========================================================================
    #  ⑥ [← 홈] ↔ [포스] (1280×800 · 3분할) — v404 그대로 유지
    # ========================================================================
    print('\n[⑥ [← 홈] ↔ [포스] (1280×800) — 포스 창 모두 접힘 · 번역기 홈 가림 0 · 버튼 [포스] · 다시 누르면 보던 분할 복귀]')
    pg.click('#v402DockSplit'); pg.wait_for_timeout(800)
    pg.wait_for_timeout(2600)
    pg.click('#v402DockHome'); pg.wait_for_timeout(800)
    pg.wait_for_timeout(2600)
    h1 = state(pg)
    hw1 = rect(pg, '#v400HwWin'); v1r = rect(pg, '#v389Win'); ch1 = rect(pg, '#ch3App'); om1 = rect(pg, '#v381OwnerModal'); tools1 = rect(pg, '#bottomToolsBar')
    check('⑥-1 [← 홈] → 분할 해제 · 포스 창 모두 숨김 · 번역기 홈 하단 도크(#bottomToolsBar) 가림 없이 보임 · 버튼 [포스]로',
          h1['split'] is False and h1['posHome'] is True and hw1 is None and v1r is None and ch1 is None and om1 is None and tools1 is not None
          and h1['home'] is not None and h1['home']['label'] == '포스' and h1['home']['ic'] == '▣', (h1, hw1, v1r, ch1, om1, tools1))
    pg.click('#v402DockHome'); pg.wait_for_timeout(900)
    h2 = state(pg)
    v2r = rect(pg, '#v389Win'); h2r = rect(pg, '#v400HwWin'); c2r2 = rect(pg, '#ch3App')
    check('⑥-2 [포스] → 보던 3분할 그대로 복귀(427/427/427 · 744 · BeeChat 열림) · 버튼 [← 홈]로 · posHome 해제',
          h2['split'] is True and h2['preset'] == '3' and h2['posHome'] is False and h2['ch3'] is True and h2['home']['label'] == '← 홈'
          and v2r is not None and h2r is not None and c2r2 is not None and v2r['w'] == 427 and h2r['x'] == 427 and abs(c2r2['w'] - 427) <= 1 and v2r['h'] == 744, (h2, v2r, h2r, c2r2))

    # ========================================================================
    #  ⑧ P0 — 1280 3분할 안에서 [바로 예약] → 예약 확인 모달이 화면 맨 위 (v404 그대로)
    # ========================================================================
    print('\n[⑧ P0 (1280 3분할) — HoneyWay 열에서 [바로 예약] → 예약 확인 모달이 분할 창 위(z 100069)에 맨 위로]')
    pg.wait_for_timeout(2600)
    pg.evaluate("() => { var R = jb381.book.state(); R.shops = window.__MOCK.index.map(function(id){ return window.__MOCK.shops[id]; }); }")
    if not E(pg, "() => { var m=JB_CH3_MESSENGER.getState(); return !!(m && m.open); }"):
        pg.evaluate("() => { try { window.jbOpenMessenger({ tab: 'chats' }); } catch(e) {} }"); pg.wait_for_timeout(800)
    pg.evaluate("() => { var t=document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]'); if (t) t.click(); }"); pg.wait_for_timeout(1500)
    pg.evaluate("() => { jb381.book.openShop('shp_bkk'); }"); pg.wait_for_timeout(2200)
    pg.evaluate(r"""() => { var R = jb381.book.state(); var s = R.shop; var it = s.sections[0].items[1] || s.sections[0].items[0]; R.itemId = it.id; R.sectionId = s.sections[0].id; R.detailSecId = s.sections[0].id; var d = new Date(); R.date = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); R.time = ''; R.party = 1; jb381.book.paintState(R); }"""); pg.wait_for_timeout(500)
    pg.evaluate("() => { var b = document.getElementById('v386CtaBook'); if (b) b.click(); }"); pg.wait_for_timeout(700)
    m1 = J(pg, r"""() => { var m = document.getElementById('v394SummaryModal'); if (!m) return JSON.stringify({ none: true }); var cs = getComputedStyle(m); var r = m.getBoundingClientRect(); var pts = [[r.left + r.width / 2, r.top + r.height / 2], [r.left + r.width / 2, r.top + 60]]; var hits = pts.map(function(p){ var e = document.elementFromPoint(p[0], p[1]); return e ? (e.closest('#v394SummaryModal') ? 'modal' : (e.id || String(e.className).slice(0, 30))) : 'null'; }); return JSON.stringify({ hidden: m.hidden, z: cs.zIndex, disp: cs.display, hits: hits, split: jb402TabletDesktop.isSplit(), hwz: getComputedStyle(document.getElementById('v400HwWin')).zIndex, ch3z: getComputedStyle(document.getElementById('ch3App')).zIndex }); }""")
    check('⑧-1 1280 3분할 — [바로 예약] → #v394SummaryModal 열림(z 100069 · 분할 창 위) · 모달 가운데·상단 elementFromPoint 모두 모달 내부(가려짐 0)',
          m1.get('hidden') is False and m1.get('z') == '100069' and m1.get('disp') == 'flex' and m1.get('hits') == ['modal', 'modal'] and m1.get('split') is True, m1)
    pg.evaluate("() => { var c = document.querySelector('#v394SummaryModal [data-v394=\"sumClose\"]'); if (c) c.click(); }"); pg.wait_for_timeout(300)

    # ========================================================================
    #  ⑥-b 핸즈프리 정중앙 큰 글씨 투명 자막 오버레이 (1280 · 3분할)
    # ========================================================================
    print('\n[⑥-b 핸즈프리 정중앙 큰 글씨 투명 자막 — pointer-events none 통과 · 큰 글씨 · 1~2줄 · OFF 즉시 숨김 · jb332EarTts 훅]')
    pg.evaluate("() => { try { if (!jb402TabletDesktop.isSplit()) { document.getElementById('v402DockSplit').click(); } } catch(e) {} }"); pg.wait_for_timeout(900)
    hands_before = E(pg, "() => ({ ear: jb221.earOn(), tts: jb402TabletDesktop.state().tts })")
    pg.click('#v402DockHands'); pg.wait_for_timeout(700)
    cap_on = J(pg, r"""() => { var r = window.jb405Caption('안녕하세요? 오늘 저녁 7시 예약 가능할까요?'); var c = document.getElementById('v405Cap'); if (!c) return JSON.stringify({ none: true }); var cs = getComputedStyle(c); var i = c.querySelector('i'); var ics = i ? getComputedStyle(i) : null; var rr = c.getBoundingClientRect(); var ir = i ? i.getBoundingClientRect() : null;
      var cy = rr.top + rr.height / 2; var mid = document.elementFromPoint(Math.round(window.innerWidth / 2), Math.round(window.innerHeight / 2));
      return JSON.stringify({ ret: r, cls: c.className, pe: cs.pointerEvents, z: parseInt(cs.zIndex, 10), cy: Math.round(cy), vh: window.innerHeight, fs: ics ? parseFloat(ics.fontSize) : 0, color: ics ? ics.color : '', shadow: ics ? ics.textShadow : '', bg: ics ? ics.backgroundColor : '', txt: i ? i.textContent : '', lh: ir ? Math.round(ir.height) : 0, lines: ics ? Math.round(ir.height / parseFloat(ics.lineHeight)) : 0, hit: mid ? (mid.closest('#v405Cap') ? 'CAP' : (mid.id || String(mid.className).slice(0, 24))) : 'null', ear: jb221.earOn() }); }""")
    check('⑥-b1 [핸즈프리] ON + jb405Caption(문장) → #v405Cap.on 정중앙(세로 중심 = 화면 중심 ±2px) · 큰 글씨(≥ 48px) · 투명 배경(rgba(0,0,0,0)) · text-shadow 있음 · 1~2줄',
          cap_on.get('cls') == 'on' and cap_on['pe'] == 'none' and cap_on['z'] >= 100066 and abs(cap_on['cy'] - cap_on['vh'] / 2) <= 2
          and cap_on['fs'] >= 48 and cap_on['bg'] in ('rgba(0, 0, 0, 0)', 'transparent') and cap_on['shadow'] not in ('none', '') and cap_on['txt'] == '안녕하세요? 오늘 저녁 7시 예약 가능할까요?' and 1 <= cap_on['lines'] <= 2 and cap_on['ear'] is True, cap_on)
    check('⑥-b2 터치 통과 — 화면 정중앙 elementFromPoint 가 자막이 아니라 뒤의 포스 창(예약 버튼 그대로 클릭 가능)', cap_on['hit'] != 'CAP' and cap_on['hit'] != 'null', cap_on['hit'])
    shot(pg, 'v405_caption_overlay_1280x800.png')
    pg.evaluate("() => { if (typeof window.jb332EarTts === 'function') window.jb332EarTts(true, '네, 2명 자리 가능합니다. 예약 도와드릴게요.'); }"); pg.wait_for_timeout(250)
    cap2 = J(pg, "() => JSON.stringify({ txt: (document.querySelector('#v405Cap i')||{}).textContent || '', cls: document.getElementById('v405Cap').className })")
    check('⑥-b3 핸즈프리 번역/안내 텍스트 파이프라인(jb332EarTts) → 자막이 그 문장으로 실시간 갱신', cap2['cls'] == 'on' and cap2['txt'] == '네, 2명 자리 가능합니다. 예약 도와드릴게요.', cap2)
    pg.click('#v402DockHands'); pg.wait_for_timeout(600)
    cap3 = J(pg, "() => { var c=document.getElementById('v405Cap'); var cs=getComputedStyle(c); return JSON.stringify({ cls: c.className, disp: cs.display, ear: jb221.earOn() }); }")
    check('⑥-b4 [핸즈프리] OFF → 자막 즉시 숨김(display none · .on 해제)', cap3['cls'] != 'on' and cap3['disp'] == 'none' and cap3['ear'] is False, cap3)

    # ========================================================================
    #  ⑦ 읽어주기 (web) — v404 그대로 + v405 상호 배타
    # ========================================================================
    print('\n[⑦ 읽어주기(웹 speechSynthesis) — 새 채팅 읽기 · speak() 기록 · 핸즈프리 ↔ 읽어주기 상호 배타]')
    pg.click('#v402DockTts'); pg.wait_for_timeout(600)
    t1 = J(pg, "() => JSON.stringify({ tts: jb402TabletDesktop.state().tts, tOn: document.getElementById('v402DockTts').classList.contains('on'), hOn: document.getElementById('v402DockHands').classList.contains('on'), ear: jb221.earOn(), supported: jb402TabletDesktop.ttsSupported(), toast: (document.getElementById('v397Toast')||{}).textContent||'' })")
    check('⑦-1 [읽어주기] 탭 → 읽어주기 ON · 버튼 .on · ttsSupported true · 지원하지 않는다는 토스트 없음 · 핸즈프리 꺼진 채',
          t1['tts'] is True and t1['tOn'] is True and t1['ear'] is False and t1['supported'] is True and '지원하지 않' not in t1['toast'], t1)
    pg.evaluate(r"""() => { var st = JB_CH3_MESSENGER.getState(); st.rooms = st.rooms || []; st.rooms.push({ roomId:'dm_v405qa', type:'dm', name:'테스트손님', lastMessage:{ from:'u_v405qa', type:'text', preview:'오늘 저녁 7시에 예약되고 싶어요', at: Date.now(), seq: 40501 }, lastAt: Date.now(), unread: 1, members:['ac_me','u_v405qa'], memberCount:2 }); }""")
    pg.wait_for_timeout(1500)
    t5 = J(pg, "() => JSON.stringify({ tts: jb402TabletDesktop.state().tts, log: jb402TabletDesktop.ttsLog(), ear: jb221.earOn() })")
    check('⑦-2 (v408) 읽어주기 ON 이어도 새 채팅 메시지 본문은 낭독하지 않음 — ttsLog 에 본문("테스트손님"·"예약되고 싶어요") 없음 · 핸즈프리는 꺼진 채',
          t5['tts'] is True and t5['ear'] is False and not any(('테스트손님' in x or '예약되고 싶어요' in x) for x in t5['log']), t5)
    pg.evaluate("() => { jb402TabletDesktop.speak('새 예약 요청이 도착했어요'); }")
    t6 = J(pg, "() => JSON.stringify({ log: jb402TabletDesktop.ttsLog(), speakLog: jb402TabletDesktop.speakLog() })")
    check('⑦-3 speak() 직접 호출 → ttsLog 기록 · speakLog 마지막 항목 via web', any('새 예약 요청' in x for x in t6['log']) and len(t6['speakLog']) >= 1 and t6['speakLog'][-1]['via'] == 'web', t6)
    pg.click('#v402DockHands'); pg.wait_for_timeout(700)
    t7 = J(pg, "() => JSON.stringify({ ear: jb221.earOn(), tts: jb402TabletDesktop.state().tts, hOn: document.getElementById('v402DockHands').classList.contains('on'), tOn: document.getElementById('v402DockTts').classList.contains('on') })")
    check('⑦-4 [핸즈프리] 탭 → 핸즈프리 ON · 읽어주기 자동 OFF(상호 배타 유지)', t7['ear'] is True and t7['tts'] is False and t7['hOn'] is True and t7['tOn'] is False, t7)
    pg.click('#v402DockHands'); pg.wait_for_timeout(500)
    check('①~⑦ 1280 공통 — pageerror 0 · console error 0', len(errs1) == 0 and len(cerrs1) == 0, (errs1[:4], cerrs1[:4]))
    c1.close()

    # ========================================================================
    #  ④ 읽어주기 — Android WebView 폴백 (speechSynthesis 없음 · AndroidBridge.speak 경로)
    # ========================================================================
    print('\n[④ 읽어주기(Android WebView) — speechSynthesis 없어도 AndroidBridge.speak 네이티브 TTS 로 읽음 · 지원 토스트 없음 · 상호 배타]')
    WV_BRIDGE = r"""
    (() => { try { Object.defineProperty(window, 'speechSynthesis', { value: undefined, configurable: true }); Object.defineProperty(window, 'SpeechSynthesisUtterance', { value: undefined, configurable: true }); } catch(e){}
      window.__ttsCalls = []; window.__stopCalls = 0;
      try { delete window.AndroidBridge; } catch(e){}
      window.AndroidBridge = { ping:function(){return 'ok';}, appToken:function(){return 'apptok_v405';}, isOnline:function(){return true;}, hasMicPermission:function(){return true;}, getAudioRoute:function(){return JSON.stringify({route:'SPEAKER'});}, isDebugBuild:function(){return true;}, isIgnoringBatteryOptimizations:function(){return true;}, loadAllPrefs:function(){return '{}';}, savePref:function(){return true;}, beechatNotifMode:function(){return 'sound';}, beechatNotifSound:function(){return 'clean';}, beechatAllNotify:function(){return true;}, beechatGoogleClientId:function(){return '';}, beechatFcmToken:function(){return '';}, beechatPushDrain:function(){return '[]';}, getAudioDiag:function(){return '{}';}, hasNotificationPermission:function(){return true;}, requestNotificationPermission:function(){return true;}, hapticFeedback:function(){return true;}, openExternal:function(){return true;}, openInAppBrowser:function(){return true;}, openInAppBrowserLang:function(){return true;}, startListening:function(){return true;}, stopListening:function(){return true;}, cancelListening:function(){return true;}, speechAvailable:function(){return true;}, hasDeepgramKey:function(){return false;}, setBeechatVoiceBasic:function(){return true;},
        speak:function(t,l,d){ window.__ttsCalls.push({ t:String(t), l:String(l), d:!!d }); return 'u' + window.__ttsCalls.length; }, stopSpeaking:function(){ window.__stopCalls++; } };
      window.AndroidNative = { ok:true, tts:true, sr:true, translate:true };
    })();
    """
    cT = new_ctx(br, 1280, 800, bridge_after=WV_BRIDGE)
    pgT, errsT, cerrsT = boot(cT, owner=True)
    pgT.wait_for_timeout(500)
    w0 = J(pgT, "() => JSON.stringify({ ss: typeof window.speechSynthesis, sup: jb402TabletDesktop.ttsSupported(), bridge: typeof (window.AndroidBridge && window.AndroidBridge.speak) })")
    check('④-1 WebView 시뮬레이션 — speechSynthesis undefined 여도 ttsSupported() true (AndroidBridge.speak 사용 가능)', w0['ss'] == 'undefined' and w0['sup'] is True and w0['bridge'] == 'function', w0)
    pgT.evaluate("() => { jb402TabletDesktop.setTts(false); }"); pgT.wait_for_timeout(300)
    pgT.click('#v402DockTts'); pgT.wait_for_timeout(700)
    w1 = J(pgT, "() => JSON.stringify({ tts: jb402TabletDesktop.state().tts, tOn: document.getElementById('v402DockTts').classList.contains('on'), toast: (document.getElementById('v397Toast')||{}).textContent||'', sup: jb402TabletDesktop.ttsSupported(), hOn: document.getElementById('v402DockHands').classList.contains('on') })")
    check('④-2 [읽어주기] 탭(WebView) → 읽어주기 ON · 버튼 .on · "이 기기에서는 읽어주기를 지원하지 않아요" 토스트 없음', w1['tts'] is True and w1['tOn'] is True and '지원하지 않' not in w1['toast'] and w1['sup'] is True, w1)
    pgT.evaluate("() => { jb402TabletDesktop.speak('새 예약 요청이 1건 도착했어요'); }")
    w2 = J(pgT, "() => JSON.stringify({ calls: window.__ttsCalls, speakLog: jb402TabletDesktop.speakLog(), ttsLog: jb402TabletDesktop.ttsLog() })")
    check('④-3 speak(문장) → AndroidBridge.speak(문장, "ko-KR", true) 네이티브 TTS 로 발화 · speakLog via bridge · ttsLog 기록',
          len(w2['calls']) >= 1 and w2['calls'][0]['t'] == '새 예약 요청이 1건 도착했어요' and w2['calls'][0]['l'] == 'ko-KR' and w2['calls'][0]['d'] is True
          and w2['speakLog'][-1]['via'] == 'bridge' and any('새 예약 요청' in x for x in w2['ttsLog']), w2)
    pgT.click('#v402DockTts'); pgT.wait_for_timeout(500)
    w3 = J(pgT, "() => JSON.stringify({ tts: jb402TabletDesktop.state().tts, tOn: document.getElementById('v402DockTts').classList.contains('on'), stops: window.__stopCalls })")
    check('④-4 [읽어주기] 다시 탭 → OFF · AndroidBridge.stopSpeaking 호출(발화 정지)', w3['tts'] is False and w3['tOn'] is False and w3['stops'] >= 1, w3)
    pgT.click('#v402DockHands'); pgT.wait_for_timeout(600)
    pgT.click('#v402DockTts'); pgT.wait_for_timeout(600)
    w4 = J(pgT, "() => JSON.stringify({ ear: jb221.earOn(), tts: jb402TabletDesktop.state().tts, hOn: document.getElementById('v402DockHands').classList.contains('on'), tOn: document.getElementById('v402DockTts').classList.contains('on') })")
    check('④-5 WebView 에서도 [핸즈프리] ↔ [읽어주기] 상호 배타 — 읽어주기를 켜면 핸즈프리 자동 OFF', w4['ear'] is False and w4['tts'] is True and w4['hOn'] is False and w4['tOn'] is True, w4)
    check('④ WebView TTS pageerror 0 · console error 0', len(errsT) == 0 and len(cerrsT) == 0, (errsT[:4], cerrsT[:4]))
    cT.close()

    # ========================================================================
    #  ③ 390×844 오너 — 세로 3버튼(예약 현황 · 예약 대화 · 오너 모드) · 2분할 스택: 위 예약 현황 | 아래 예약 대화
    # ========================================================================
    print('\n[③ 390×844 오너 — 세로 3버튼 유지(예약·대화·오너) · 2분할 스택: 위 예약 현황 | 아래 예약 대화 · 3분할: 예약|대화|BeeChat]')
    c3 = new_ctx(br, 390, 844)
    pg3, errs3, cerrs3 = boot(c3, owner=True)
    pg3.wait_for_timeout(600)
    s6 = state(pg3)
    rdk3 = rect(pg3, '#v402Dock'); v6 = rect(pg3, '#v389Win'); h6 = rect(pg3, '#v400HwWin'); c6 = rect(pg3, '#v400ChatWin'); k6 = rect(pg3, '#ch3App')
    check('③-1 390×844 오너 — 작업 표시줄(55px · 화면 맨 아래) · 2분할 세로 스택 기본(preset 2 · v404Stack · v404Split2 · v405Port · v405ChatPane) · 위 예약 현황 [0,0,390,~394] · 아래 예약 대화(#v400ChatWin) [0,~394,390,~394] · HoneyWay 창 숨김 · BeeChat 닫힘',
          s6['split'] is True and s6['preset'] == '2' and s6['stack'] is True and s6['chatPane'] is True and 'v404Stack' in s6['cls'] and 'v404Split2' in s6['cls'] and 'v405Port' in s6['cls'] and 'v405ChatPane' in s6['cls']
          and rdk3 is not None and rdk3['x'] == 0 and rdk3['w'] == 390 and rdk3['b'] == 844 and rdk3['h'] == 55
          and v6 is not None and c6 is not None and h6 is None and k6 is None
          and v6['x'] == 0 and v6['y'] == 0 and v6['w'] == 390 and abs(v6['h'] - 394) <= 1
          and c6['x'] == 0 and c6['y'] == v6['b'] and c6['w'] == 390 and abs(c6['h'] - 394) <= 1 and c6['b'] == rdk3['y'], (s6, rdk3, v6, c6, h6, k6))
    db3 = dock_btns(pg3)
    check('⑤-1 (v406) 폰 세로 작업 표시줄 10버튼 — [홈] [메인] [예약] [대화] [오너] [2분할] [3분할] [핸즈] [QR] [읽기] (예약 현황·예약 대화·오너 모드 3버튼 모두 유지 · HoneyWay·BeeChat 버튼 없음) · 한 줄(y 동일) · 8px 글씨',
          len(db3) == 10 and [b['id'] for b in db3] == ['v402DockHome', 'v406DockMain', 'v402DockV389', 'v402DockChat', 'v402DockOwner', 'v402DockSplit2', 'v402DockSplit', 'v402DockHands', 'v402DockQr', 'v402DockTts']
          and [b['lb'] for b in db3] == ['홈', '메인', '예약', '대화', '오너', '2분할', '3분할', '핸즈', 'QR', '읽기']
          and len(set(b['y'] for b in db3)) == 1 and [b['x'] for b in db3] == sorted(b['x'] for b in db3)
          and all(b['fs'] == '8px' for b in db3), [(b['lb'], b['x'], b['y']) for b in db3])
    inside3 = all(b['x'] >= 0 and b['r'] <= 390 and b['y'] >= rdk3['y'] and b['b'] <= 844 for b in db3)
    noov3 = all(not overlap(db3[i], db3[i + 1]) for i in range(len(db3) - 1))
    check('⑤-2 폰 390 — 10버튼 모두 화면 안 · 서로 겹침 0 · 최소 폭 ≥ 30 · [2분할] 활성(.on · aria-pressed true) · [3분할] 비활성 · [예약 현황]·[예약 대화] 활성',
          inside3 and noov3 and min(b['w'] for b in db3) >= 30 and db3[5]['on'] and (not db3[6]['on']) and db3[5]['pressed'] == 'true' and db3[2]['on'] and db3[3]['on'], [(b['id'], b['x'], b['w'], b['r'], b['on']) for b in db3])
    ic3 = J(pg3, "() => JSON.stringify(Array.from(document.querySelectorAll('#v402Dock .v402DockBtn')).filter(function(b){ return !b.hidden && getComputedStyle(b).display !== 'none'; }).map(function(b){ return getComputedStyle(b, '::before').content; }))")
    check('⑤-3 폰 작업 표시줄 아이콘(::before content attr(data-ic)) — 10개 모두 표시', len(ic3) == 10 and all(x not in ('none', 'normal', '\"\"', '') for x in ic3), ic3)
    shot(pg3, 'v405_phone_vertical_3btns_390x844.png')

    # 3분할 (폰 세로): 예약 현황 | 예약 대화 | BeeChat
    pg3.click('#v402DockSplit'); pg3.wait_for_timeout(800)
    s7 = state(pg3)
    v7 = rect(pg3, '#v389Win'); c7 = rect(pg3, '#v400ChatWin'); k7 = rect(pg3, '#ch3App')
    check('③-2 폰 [3분할] → 위 예약 현황 [0,0,390,~263] | 가운데 예약 대화 [0,~263,390,~263] | 아래 BeeChat [0,~526,390,~263] · 0px 겹침 · [3분할].on',
          s7['split'] is True and s7['preset'] == '3' and s7['ch3'] is True and s7['stack'] is True and s7['chatPane'] is True
          and v7 is not None and c7 is not None and k7 is not None
          and v7['x'] == 0 and v7['y'] == 0 and v7['w'] == 390 and abs(v7['h'] - 263) <= 1
          and c7['x'] == 0 and c7['y'] == v7['b'] and c7['w'] == 390 and abs(c7['h'] - 263) <= 1
          and k7['x'] == 0 and k7['y'] == c7['b'] and k7['w'] == 390 and abs(k7['h'] - 263) <= 1 and k7['b'] == rdk3['y']
          and (not overlap(v7, c7)) and (not overlap(c7, k7)) and (not overlap(v7, k7))
          and dock_btns(pg3)[6]['on'] and (not dock_btns(pg3)[5]['on']), (s7, v7, c7, k7, rdk3))
    # 3분할에서 BeeChat [—] → 2분할로 자연 전환 (폰)
    pg3.wait_for_timeout(2600)
    pg3.click('[data-v403-ch3="min"]'); pg3.wait_for_timeout(800)
    s8 = state(pg3)
    check('③-3 폰 3분할 BeeChat [—] → BeeChat 닫히고 2분할 전환(위 예약 현황 ~394 | 아래 예약 대화 ~394 · preset 2 · chatPane 유지)',
          s8['split'] is True and s8['preset'] == '2' and s8['ch3'] is False and rect(pg3, '#ch3App') is None
          and rect(pg3, '#v389Win') is not None and abs(rect(pg3, '#v389Win')['h'] - 394) <= 1
          and rect(pg3, '#v400ChatWin') is not None and abs(rect(pg3, '#v400ChatWin')['h'] - 394) <= 1, s8)

    # 항목 2 (폰 세로) — 열린 [예약 대화] 칸 버튼 다시 → 그 칸만 닫힘(최소화) · [예약 대화] 다시 → 복원 + 맨 앞 · 다시 → 최소화
    pg3.click('#v402DockChat'); pg3.wait_for_timeout(800)
    s9 = state(pg3); fr9 = E(pg3, "() => jb402TabletDesktop.frontKind()")
    check('②-10 폰 2분할에서 열린 [대화] 버튼 다시 누름 → 예약 대화 칸만 최소화(min) · 분할 해제 · 예약 현황 창은 자유 창으로 유지 · [대화] 비활성',
          s9['split'] is False and s9['chat'] == 'min' and s9['v389'] == 'open' and rect(pg3, '#v400ChatWin') is None and rect(pg3, '#v389Win') is not None
          and (not dock_btns(pg3)[3]['on']), (s9, fr9))
    pg3.click('#v402DockChat'); pg3.wait_for_timeout(800)
    s10 = state(pg3); fr10 = E(pg3, "() => jb402TabletDesktop.frontKind()")
    check('②-11 최소화된 [대화] 다시 누름 → 예약 대화 창 복원 + 맨 앞(frontKind chat)', s10['chat'] == 'open' and rect(pg3, '#v400ChatWin') is not None and fr10 == 'chat' and s10['split'] is False, (s10, fr10))
    pg3.click('#v402DockChat'); pg3.wait_for_timeout(700)
    s11 = state(pg3)
    check('②-12 맨 앞의 [대화] 다시 누름 → 최소화(min · 창 숨김) · 예약 현황 창 유지', s11['chat'] == 'min' and rect(pg3, '#v400ChatWin') is None and rect(pg3, '#v389Win') is not None, s11)
    pg3.click('#v402DockSplit2'); pg3.wait_for_timeout(1000)
    s12 = state(pg3)
    check('③-4 [2분할] 다시 → 폰 세로 2분할 스택 복귀(예약 현황 ~394 위 | 예약 대화 ~394 아래 · chatPane)',
          s12['split'] is True and s12['preset'] == '2' and s12['stack'] is True and s12['chatPane'] is True
          and abs(rect(pg3, '#v389Win')['h'] - 394) <= 1 and abs(rect(pg3, '#v400ChatWin')['h'] - 394) <= 1, s12)

    # ========================================================================
    #  ⑦ 오너 모드 [미리 보기] · 헤더 [예약 현황 창 열기] 1줄 · v405 항목 4·7
    # ========================================================================
    print('\n[⑦ 오너 모드 — [미리 보기]→유저 HoneyWay 미리 보기 전환(닫힘 X) · [예약 현황 창 열기] 1줄 · 중복 미리보기 버튼 숨김]')
    pg3.click('#v402DockOwner'); pg3.wait_for_timeout(900)
    om0 = J(pg3, r"""() => { var om=document.getElementById('v381OwnerModal'); var u=document.getElementById('v385SectorUser'); var o=document.getElementById('v385SectorOwner'); var owb=document.getElementById('v389OpenWinBtn'); var pb=document.getElementById('v381OwnerPreviewBtn');
      var r=owb?owb.getBoundingClientRect():null; var cs=owb?getComputedStyle(owb):null; var rr=owb?owb.querySelector('span')||owb:null;
      return JSON.stringify({ modal: !!om && !om.hidden, step: jb381.owner.state().step, split: jb402TabletDesktop.isSplit(), uTxt: u?u.textContent:'', oTxt: o?o.textContent:'', oOn: !!(o&&o.classList.contains('on')),
        prevDisp: pb?getComputedStyle(pb).display:'', prevExists: !!pb, owbTxt: owb?owb.textContent.replace(/\s+/g,' ').trim():'', owbH: r?Math.round(r.height):0, owbW: r?Math.round(r.width):0, ws: cs?cs.whiteSpace:'', owbRight: r?Math.round(r.right):0, owbLeft: r?Math.round(r.left):0, docW: document.documentElement.scrollWidth }); }""")
    check('⑦-1 오너 모드 모달 열림(step home · 분할 해제) · 섹터 [미리 보기 | 오너 모드] · 중복 미리보기 버튼(#v381OwnerPreviewBtn) 숨김 · [예약 현황 창 열기] 버튼 1줄(white-space nowrap · 높이 ≤ 46 · 390 화면 안) · 가로 넘침 0',
          om0['modal'] is True and om0['step'] == 'home' and om0['split'] is False and om0['uTxt'] == '미리 보기' and om0['oTxt'] == '오너 모드' and om0['oOn'] is True
          and om0['prevExists'] is True and om0['prevDisp'] == 'none' and om0['ws'] == 'nowrap' and '예약 현황 창 열기' in om0['owbTxt']
          and om0['owbH'] <= 46 and om0['owbLeft'] >= 0 and om0['owbRight'] <= 390 and om0['docW'] <= 390, om0)
    shot(pg3, 'v405_owner_header_1line_390.png')
    pg3.click('#v385SectorUser'); pg3.wait_for_timeout(800)
    om1 = J(pg3, r"""() => { var om=document.getElementById('v381OwnerModal'); var tag=document.querySelector('.v381PreviewTag'); var back=document.getElementById('v381OwnerBackBtn'); var sb=document.getElementById('v385SectorBar');
      return JSON.stringify({ modal: !!om && !om.hidden, step: jb381.owner.state().step, tag: !!tag, tagTxt: tag?tag.textContent.trim():'', back: !!back, backTxt: back?back.textContent.replace(/\s+/g,' ').trim():'', body: !!document.getElementById('v381OwnerBody'), sectorVisible: !!(sb && sb.getClientRects().length) }); }""")
    check('⑦-2 [미리 보기] 클릭 → 창이 닫히지 않고 유저 HoneyWay 미리 보기 화면으로 전환(step preview · 미리보기 태그 · [← 오너 모드로 돌아가기] · 본문 유지)',
          om1['modal'] is True and om1['step'] == 'preview' and om1['tag'] is True and '내 가게가 유저에게 이렇게 보여요' in om1['tagTxt'] and om1['back'] is True and '오너 모드로 돌아가기' in om1['backTxt'] and om1['body'] is True, om1)
    pg3.click('#v381OwnerBackBtn'); pg3.wait_for_timeout(600)
    om2 = J(pg3, "() => { var om=document.getElementById('v381OwnerModal'); var u=document.getElementById('v385SectorUser'); return JSON.stringify({ modal: !!om && !om.hidden, step: jb381.owner.state().step, uTxt: u?u.textContent:'' }); }")
    check('⑦-3 [← 오너 모드로 돌아가기] → 편집 홈 복귀(step home · 섹터 [미리 보기] 다시 보임)', om2['modal'] is True and om2['step'] == 'home' and om2['uTxt'] == '미리 보기', om2)
    pg3.evaluate("() => { var b=document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]'); if (b) b.click(); }"); pg3.wait_for_timeout(500)
    om3 = J(pg3, "() => JSON.stringify({ modal: !document.getElementById('v381OwnerModal').hidden, optOut: jb400OwnerPip.ownerMode.optOut() })")
    check('⑦-4 오너 모달 [✕] → 닫힘 · optOut true(일반 모드)', om3['modal'] is False and om3['optOut'] is True, om3)

    # ========================================================================
    #  ⑧ 사진 전환 효과 실시간 미리 보기 (v405 항목 8)
    # ========================================================================
    print('\n[⑧ 오너 모드 사진 전환 효과 — [기본 정보] 선택 바로 아래 미리 보기: 실제 사진 순환 · 12종 효과·3종 속도 즉시 반영 · 닫기/다시 열기 · 2장 미만 안내]')
    pg3.click('#v402DockOwner'); pg3.wait_for_timeout(900)
    pg3.evaluate("() => { try { window.__hpOrig = (jb381.owner.state().form.photos || []).slice(); } catch(e) {} }")
    hp0 = J(pg3, r"""() => { var box=document.getElementById('v405Hp'); var sel=document.getElementById('v397HeroSel'); var st=document.getElementById('v405HpStage');
      return JSON.stringify({ hp: !!box, sel: !!sel, nextIsHp: !!(sel && sel.nextElementSibling && sel.nextElementSibling.id === 'v405Hp'), n: document.querySelectorAll('#v405HpTrack .v405HpSl').length, on: document.querySelectorAll('#v405HpTrack .v405HpSl.on').length,
        imgs: Array.from(document.querySelectorAll('#v405HpTrack .v405HpImg')).map(function(i){ return i.src.slice(0, 30); }), fx: st?st.getAttribute('data-fx'):'', spd: st?st.getAttribute('data-spd'):'', tag: (document.getElementById('v405HpTag')||{}).textContent||'', noteHidden: document.getElementById('v405HpNote').hidden, boxRect: (function(){ var r=box?box.getBoundingClientRect():null; return r?[Math.round(r.left),Math.round(r.width)]:null; })(), stage: (function(){ var r=st?st.getBoundingClientRect():null; return r?[Math.round(r.width),Math.round(r.height)]:null; })() }); }""")
    check('⑧-1 사진 전환 효과 선택칸(#v397HeroSel) 바로 아래 미리 보기 박스(#v405Hp) — 실제 업로드 사진 3장 순환 · 1장만 활성(.on) · 기본 [페이드 + 줌 · 보통] · 390 화면 안 · 16:10 무대',
          hp0['hp'] is True and hp0['nextIsHp'] is True and hp0['n'] == 3 and hp0['on'] == 1 and all(s.startswith('data:image') for s in hp0['imgs'])
          and hp0['fx'] == 'fade_zoom' and hp0['spd'] == 'normal' and hp0['tag'] == '페이드 + 줌 · 보통 · 기본' and hp0['noteHidden'] is True
          and hp0['boxRect'][0] >= 0 and hp0['boxRect'][0] + hp0['boxRect'][1] <= 390 and hp0['stage'] is not None and abs(hp0['stage'][0] / hp0['stage'][1] - 1.6) <= 0.02, hp0)
    idx0 = int(E(pg3, "() => document.getElementById('v405HpStage').getAttribute('data-idx') || '0'"))
    # 효과 변경 → 즉시 반영 + 다음 사진으로 넘겨 전환 재생
    pg3.evaluate("() => { var e=document.getElementById('v397HeroEffect'); e.value='wipe'; e.dispatchEvent(new Event('change',{bubbles:true})); }"); pg3.wait_for_timeout(600)
    hp1 = J(pg3, "() => { var st=document.getElementById('v405HpStage'); return JSON.stringify({ fx: st.getAttribute('data-fx'), tag: document.getElementById('v405HpTag').textContent, idx: parseInt(st.getAttribute('data-idx')||'0',10), on: document.querySelectorAll('#v405HpTrack .v405HpSl.on').length, note: document.getElementById('v405HpNote').hidden }); }")
    check('⑧-2 전환 효과 [와이프]로 변경 → 미리 보기 즉시 반영(data-fx wipe · 태그 "와이프 · 보통") · 다음 사진으로 넘어가 전환 재생(활성 슬라이드 1장)',
          hp1['fx'] == 'wipe' and hp1['tag'].startswith('와이프 · 보통') and hp1['on'] == 1 and hp1['idx'] != idx0, (idx0, hp1))
    pg3.evaluate("() => { var s=document.getElementById('v397HeroSpeed'); s.value='fast'; s.dispatchEvent(new Event('change',{bubbles:true})); }"); pg3.wait_for_timeout(500)
    hp2 = J(pg3, "() => { var st=document.getElementById('v405HpStage'); return JSON.stringify({ fx: st.getAttribute('data-fx'), spd: st.getAttribute('data-spd'), tag: document.getElementById('v405HpTag').textContent, idx: parseInt(st.getAttribute('data-idx')||'0',10) }); }")
    check('⑧-3 속도 [빠르게]로 변경 → 즉시 반영(data-spd fast · 태그 "와이프 · 빠르게")', hp2['fx'] == 'wipe' and hp2['spd'] == 'fast' and hp2['tag'].startswith('와이프 · 빠르게'), hp2)
    pg3.wait_for_timeout(2600)   # 빠르게 = 3.8s × 0.62 ≈ 2.36s 마다 다음 사진
    hp2b = E(pg3, "() => document.getElementById('v405HpStage').getAttribute('data-idx')")
    check('⑧-4 빠른 속도(2.36초 간격) — 2.6초 뒤 다음 사진으로 자동 전환', str(hp2b) != str(hp2['idx']), (hp2['idx'], hp2b))
    # 닫기 → 숨김 → 효과 변경 시 다시 열려 재생
    pg3.click('#v405HpClose'); pg3.wait_for_timeout(300)
    hp3 = J(pg3, "() => JSON.stringify({ hidden: document.getElementById('v405Hp').hidden, rect: (function(){ var e=document.getElementById('v405Hp'); var cs=getComputedStyle(e); return cs.display; })() })")
    check('⑧-5 [닫기] → 미리 보기 박스 숨김(display none)', hp3['hidden'] is True and hp3['rect'] == 'none', hp3)
    pg3.evaluate("() => { var e=document.getElementById('v397HeroEffect'); e.value='flip'; e.dispatchEvent(new Event('change',{bubbles:true})); }"); pg3.wait_for_timeout(500)
    hp4 = J(pg3, "() => { var e=document.getElementById('v405Hp'); return JSON.stringify({ hidden: e.hidden, fx: document.getElementById('v405HpStage').getAttribute('data-fx'), tag: document.getElementById('v405HpTag').textContent }); }")
    check('⑧-6 닫힌 뒤 효과를 다시 바꾸면 미리 보기 자동으로 다시 열려 재생(flip)', hp4['hidden'] is False and hp4['fx'] == 'flip' and hp4['tag'].startswith('플립 · 빠르게'), hp4)
    # 사진 1장 → 안내 + 1장, 0장 → 플레이스홀더
    pg3.evaluate("() => { try { var f=jb381.owner.state().form; f.photos = [f.photos[0]]; jb405Ux.refresh(); } catch(e) {} }"); pg3.wait_for_timeout(500)
    hp5 = J(pg3, "() => JSON.stringify({ n: document.querySelectorAll('#v405HpTrack .v405HpSl').length, on: document.querySelectorAll('#v405HpTrack .v405HpSl.on').length, noteHidden: document.getElementById('v405HpNote').hidden, note: document.getElementById('v405HpNote').textContent })")
    check('⑧-7 사진 1장 — 전환 없이 사진 1장만 표시 + 안내 문구(사진을 2장 이상 올리면 효과가 재생돼요)',
          hp5['n'] == 1 and hp5['on'] == 1 and hp5['noteHidden'] is False and '1장' in hp5['note'] and '2장 이상' in hp5['note'], hp5)
    pg3.evaluate("() => { try { var f=jb381.owner.state().form; f.photos = []; jb405Ux.refresh(); } catch(e) {} }"); pg3.wait_for_timeout(500)
    hp6 = J(pg3, "() => JSON.stringify({ n: document.querySelectorAll('#v405HpTrack .v405HpSl').length, empty: !!document.getElementById('v405HpEmpty'), emptyTxt: (document.getElementById('v405HpEmpty')||{}).textContent||'', noteHidden: document.getElementById('v405HpNote').hidden, note: document.getElementById('v405HpNote').textContent })")
    check('⑧-8 사진 0장 — 플레이스홀더(#v405HpEmpty) + 안내 문구(사진을 올리면 여기에서 전환 효과를 바로 볼 수 있어요)',
          hp6['n'] == 0 and hp6['empty'] is True and '사진을 올리면' in hp6['emptyTxt'] and hp6['noteHidden'] is False and '등록된 사진이 없어요' in hp6['note'], hp6)
    pg3.evaluate("() => { try { var f=jb381.owner.state().form; f.photos = (window.__hpOrig || []).slice(); jb405Ux.refresh(); } catch(e) {} }"); pg3.wait_for_timeout(700)
    hp7 = J(pg3, "() => JSON.stringify({ n: document.querySelectorAll('#v405HpTrack .v405HpSl').length, noteHidden: document.getElementById('v405HpNote').hidden })")
    check('⑧-9 사진 3장 복원 → 미리 보기 다시 3장 순환 · 안내 숨김', hp7['n'] == 3 and hp7['noteHidden'] is True, hp7)
    shot(pg3, 'v405_hero_preview_390.png')

    # ========================================================================
    #  ⑨ 가게 상세 섹션 사진 4:3 가운데 정렬 (v405 항목 9)
    # ========================================================================
    print('\n[⑨ 가게 상세(v398) 섹션 사진 — 세로로 긴 사진도 4:3 통일 · 가운데 정렬(좌우 여백 같음) · object-fit cover]')
    def _png(w, h, col):
        b = io.BytesIO(); __import__('PIL.Image', fromlist=['Image']).new('RGB', (w, h), col).save(b, 'PNG')
        return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
    TALL = _png(120, 240, (190, 120, 40)); WIDE = _png(320, 120, (40, 150, 190))
    pg3.evaluate("() => { var b=document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]'); if (b) b.click(); }"); pg3.wait_for_timeout(400)
    pg3.evaluate("() => { try { if (jb402TabletDesktop.isSplit()) jb402TabletDesktop.exitSplit(true); } catch(e){} try { var rm=document.getElementById('v381RoomModal'); if (rm && !rm.hidden) { var x=rm.querySelector('[data-v381-act=\"closeRoom\"]'); if (x) x.click(); } } catch(e){} try { document.getElementById('v400ChatCloseBtn').click(); } catch(e){} }"); pg3.wait_for_timeout(600)
    pg3.evaluate("() => { try { jb402TabletDesktop.goHome(); } catch(e) {} }"); pg3.wait_for_timeout(500)
    pg3.evaluate("() => { try { window.jbOpenMessenger({ tab: 'autoreserve' }); } catch(e) {} }"); pg3.wait_for_timeout(900)
    pg3.evaluate("(args) => { var s = window.__MOCK.shops['shp_my']; s.sections[0].photos = args; s.sections[0].description = '타이 전통 마사지 아로마 오일 60분 90분'; }", [TALL, WIDE])
    pg3.evaluate("() => { var R = jb381.book.state(); R.shops = window.__MOCK.index.map(function(id){ return window.__MOCK.shops[id]; }); jb381.book.openShop('shp_my'); }"); pg3.wait_for_timeout(2500)
    pg3.evaluate("() => { var e = document.getElementById('v398SecShow'); if (e) e.scrollIntoView({ block: 'center' }); }"); pg3.wait_for_timeout(500)
    ph = J(pg3, r"""() => { var c=document.getElementById('v398SecPhotos'); if(!c) return JSON.stringify({none:true}); var cr=c.getBoundingClientRect(); var imgs=Array.from(document.querySelectorAll('#v398SecPhotos .v398SecPhoto')).map(function(e){ var r=e.getBoundingClientRect(); var cs=getComputedStyle(e); return { x:Math.round(r.left), r:Math.round(r.right), w:Math.round(r.width), h:Math.round(r.height), ar:cs.aspectRatio, of:cs.objectFit, op:cs.objectPosition, leftGap:Math.round(r.left-cr.left), rightGap:Math.round(cr.right-r.right) }; }); return JSON.stringify({ cw:Math.round(cr.width), n: imgs.length, imgs: imgs }); }""")
    ok_ph = (not ph.get('none')) and ph['n'] == 2 and all(abs(i['w'] - 344) <= 1 and abs(i['h'] - 258) <= 1 and abs(i['w'] / i['h'] - 4 / 3) <= 0.01 for i in ph['imgs'])
    check('⑨-1 섹션 사진 2장(세로로 긴 사진 포함) 모두 344×258 = 4:3 비율 통일 · object-fit cover · object-position 50% 50%', ok_ph and all(i['of'] == 'cover' and i['op'] == '50% 50%' for i in ph['imgs']), ph)
    check('⑨-2 좌우 여백 같음(가운데 정렬) — each |leftGap − rightGap| ≤ 1 · 컨테이너 안에 온전히', all(abs(i['leftGap'] - i['rightGap']) <= 1 and i['leftGap'] >= 0 and i['rightGap'] >= 0 for i in ph['imgs']), ph['imgs'])
    shot(pg3, 'v405_shop_detail_centered_390.png')
    check('③~⑨ 폰 오너 — pageerror 0 · console error 0', len(errs3) == 0 and len(cerrs3) == 0, (errs3[:4], cerrs3[:4]))
    c3.close()

    # ========================================================================
    #  ⑩ 일반 여행자 (390 · 1280) — 작업 표시줄·분할·3총사 없음 · BeeChat HoneyWay 탭은 그대로 보임
    # ========================================================================
    print('\n[⑩ 일반 여행자 (390×844 · 1280×800) — 작업 표시줄 없음 · 분할 없음 · 3총사 없음 · BeeChat HoneyWay 탭 그대로 보임]')
    for (vw, vh) in [(390, 844), (1280, 800)]:
        c9 = new_ctx(br, vw, vh)
        pg9, errs9, cerrs9 = boot(c9, owner=False)
        t0 = J(pg9, "() => JSON.stringify({ dock: !!document.getElementById('v402Dock'), cls: document.documentElement.classList.contains('v402DockOn'), split: jb402TabletDesktop.isSplit(), scls: document.documentElement.classList.contains('v403Split'), authed: jb402TabletDesktop.isAuthed(), trio: [!!document.getElementById('v402DockHands'), !!document.getElementById('v402DockQr'), !!document.getElementById('v402DockTts')] })")
        idx = 1 if vw == 390 else 2
        check('⑩-%d 일반 여행자 %d×%d — 작업 표시줄 미생성 · v402DockOn 없음 · 분할 없음 · 3총사 버튼 없음 · authed false' % (idx, vw, vh),
              (not t0['dock']) and (not t0['cls']) and (not t0['split']) and (not t0['scls']) and (t0['authed'] is False) and t0['trio'] == [False, False, False], t0)
        pg9.evaluate("() => { try { window.jbOpenMessenger({ tab: 'friends' }); } catch(e) {} }"); pg9.wait_for_timeout(1000)
        tv = J(pg9, "() => { var a=document.querySelector('#ch3Tabs5 .ch3-tabAuto'); return JSON.stringify({ auto: !!a, autoDisp: a?getComputedStyle(a).display:'', autoTxt: a?(a.innerText||'').replace(/\\s+/g,' ').trim():'', n: document.querySelectorAll('#ch3Tabs5 .ch3-tab').length }); }")
        check('⑩-%d 일반 여행자 %d×%d — BeeChat 하단 HoneyWay 탭이 그대로 보임(v405 숨김은 오너/직원 포스 창에서만)' % (idx, vw, vh), tv['auto'] is True and tv['autoDisp'] != 'none' and tv['autoTxt'] != '' and tv['n'] == 4, tv)
        check('⑩-%d 일반 여행자 %d×%d pageerror 0 · console error 0' % (idx, vw, vh), len(errs9) == 0 and len(cerrs9) == 0, (errs9[:3], cerrs9[:3]))
        c9.close()
    br.close()

print('\n============================================================')
print('v405 QA 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILS:
    print('FAIL 목록:')
    for x in FAILS: print(' - ' + x[:400])
print('============================================================')
sys.exit(1 if FAIL else 0)
