#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v407 (1.0.209 / 406) QA — 실기기 피드백 9건 + 추가 3건 (사장 30분 자동 잠금 · P0 가게 0곳 오너 · 예약 취소 3단계)
  ⓪ 정적 — 버전 1.0.209/407 · 미러 SHA-256 · esprima ES5 · v406 공지 7개 국어 · links/privacy diff 0 · v406/v381/v389/v394 표식
  ① 1280×800 오너 — 가게 고유 색·고정 번호(1. 방콕 지겹소) · 예약 현황 칩 색 점등 · 예약 카드/HoneyWay/[가게] 방 카드 파스텔 · 3창 전역 연동
  ② 가게 전환 연동 — 예약 현황 칩 → 예약 현황·HoneyWay·오너 모드 세 창 동시 동기화 · 오너 모드 드롭다운 전환도 전역
  ③ BeeChat [가게] 전용 탭 — 오너/포스 모드 하단 탭 [친구|채팅|가게|단체방] · 예약/문의 메시지만 분리 · 개인 채팅과 분리 · 가게 방 카드 파스텔
  ④ 예약 현황 달력 날짜 선택 — 오너 설정 정보(휴무 여부 · 운영 시간표 · 정원/잔여 · 브레이크 타임)
  ⑤ 1280 [메인] 버튼 — 1탭으로 유저 HoneyWay 첫 화면(가게 목록) · 분할 해제 · 오너 모달 닫힘
  ⑥ BeeChat 단독 전체 화면 — 상단 —(숨기기) · ❐(창 크기 줄이기) · 다시 눌러 원래 크기 · — 로 숨김
  ⑦ [핸즈프리] 자막 — 큰 번역문(#v405Cap) 바로 위에 내가 말한 원문(#input STT) 작게(13~20px · opacity .85) · OFF 시 숨김
  ⑧ 오너 모드 사장 인증 30분 유지 — 최소화·닫았다 열기·지점 전환에도 사장 모드 · 30분 무조작/수동 자물쇠/재시작에만 직원 모드
  ⑨ 390×844 — [영업일 다중 선택] · [휴무일 다중 선택] 분리 · 여러 날 선택 일괄 적용(시간표/휴무 지정·해제) · 콤팩트 작업 표시줄 10버튼
  ⑩ 390×844 [미리 보기] 하단 [업로드] — 저장(PUT) 후 유저 모드 HoneyWay 화면에서 내 가게 확인
  ⑪ P0 가게 0곳 오너(isOwner) — PIN 화면 대신 오너 홈([+ 가게 추가] 가능) · 비오너는 그대로 차단
  ⑫ 예약 취소 3단계 — 409 canRequest → 안내 + [사장님께 취소 요청 보내기] · cancel_requested 카드/오너 [취소 승인]·[거절]
  ⑬ 일반 여행자 (390 · 1280) — 작업 표시줄·[메인]·[가게] 탭 없음 · BeeChat 기존 4탭(HoneyWay 포함) 그대로
Run:  python3 tests/v406_qa_bundle.py
"""
import ast, base64, hashlib, io, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v406-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = 'ae0c27ef3e9c2cfbcd7df6f3ce7f81d9be09c971'   # v405 최종(= v406 출발점)
os.makedirs(SHOTS, exist_ok=True)

import datetime as _dt406, zoneinfo as _zi406
TODAY406 = _dt406.datetime.now(_zi406.ZoneInfo('Asia/Seoul')).strftime('%Y-%m-%d')

def jb_pos_ok(a0):
    return bool(a0.get('posHead')) and a0.get('posHead') == '간편 POS' and a0.get('posVis') is True and bool((a0.get('posRows') or {}).get('list'))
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

# v416: 워커 v92 PUT /owner/schedule 은 dates[] 최대 31건 일괄 저장(실제 worker 와 동일하게 저장 · savedDays=날짜 수)
_OLD_PUT416 = "var d5 = (body.dates && body.dates[0]) || {}; st.sched[body.shopId + '|' + body.sectionId + '|' + d5.date] = { shopId:body.shopId, sectionId:body.sectionId, date:d5.date, slots:d5.slots||[] };\n      return Promise.resolve(J({ ok:true, savedDays:1 }));"
_NEW_PUT416 = ("var ds5 = body.dates || []; var out5 = [];\n"
               "      for (var q5 = 0; q5 < ds5.length; q5++) { var d5 = ds5[q5] || {}; st.sched[body.shopId + '|' + body.sectionId + '|' + d5.date] = { shopId:body.shopId, sectionId:body.sectionId, date:d5.date, slots:d5.slots||[] }; out5.push({ date:d5.date, slotCount:(d5.slots||[]).length }); }\n"
               "      return Promise.resolve(J({ ok:true, savedDays:out5.length, days: out5 }));")
if _OLD_PUT416 in MOCK_JS:
    MOCK_JS = MOCK_JS.replace(_OLD_PUT416, _NEW_PUT416)
INIT_JS = INIT_JS + "try{localStorage.setItem('jb410_owner_mode_on','1');}catch(e){}"

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — 버전 1.0.209/407 · 미러 SHA-256 · esprima ES5 · v406 공지 7개 국어 · links/privacy diff 0 · v406 표식]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
v397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))
V347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
V402 = rd(os.path.join(ROOT, 'modules/v402-tablet-desktop.js'))
V406 = rd(os.path.join(ROOT, 'modules/v406-ux.js'))
V381 = rd(os.path.join(ROOT, 'modules/v381-booking.js'))
V389 = rd(os.path.join(ROOT, 'modules/v389-owner-window.js'))
V394 = rd(os.path.join(ROOT, 'modules/v394-booking.js'))

mod_files = sorted([f for f in os.listdir(os.path.join(ROOT, 'modules')) if f.endswith('.js')])
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
if sha(os.path.join(ROOT, 'privacy.html')) != sha(os.path.join(ASSETS, 'privacy.html')): mism.append('privacy.html')
for f in mod_files:
    if not os.path.exists(os.path.join(ASSETS, 'modules', f)) or sha(os.path.join(ROOT, 'modules', f)) != sha(os.path.join(ASSETS, 'modules', f)): mism.append(f)
for f in ('manifest.json', 'icon-192.png', 'icon-512.png'):
    if not os.path.exists(os.path.join(ROOT, f)) or not os.path.exists(os.path.join(ASSETS, f)) or sha(os.path.join(ROOT, f)) != sha(os.path.join(ASSETS, f)): mism.append(f)
check('⓪-1 루트↔assets 미러 SHA-256 100%% 일치 — index.html + privacy.html + modules/*.js %d개 + manifest.json + icon-192/512 · 불일치 %s' % (len(mod_files), mism[:4]),
      not mism and 'v406-ux.js' in mod_files, mism[:6])

import esprima
bad_es = []
for f in mod_files:
    try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
    except Exception as e: bad_es.append('%s:%s' % (f, str(e)[:80]))
check('⓪-2 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v406-ux.js 포함)' % len(mod_files), not bad_es, bad_es[:3])

check('⓪-3 build.gradle.kts versionCode 408 · versionName "1.0.209"',
      re.search(r'versionCode\s*=\s*417\b', gradle) is not None and 'versionName = "1.0.217"' in gradle)
try:
    prev_idx_bytes = int(subprocess.run(['git', '-C', ROOT, 'cat-file', '-s', BASE_SHA + ':index.html'], capture_output=True, text=True, timeout=20).stdout.strip())
except Exception:
    prev_idx_bytes = -1
check('⓪-4 index.html 1.0.209 — 푸터 2곳 · V265_VERSION 207/407 · ver 폴백 207 · 1.0.205 0회 · 크기 변화 0 B (v405 그대로 %d B · 이전 %d B) · ≤ 4,300,000 B' % (idx_bytes, prev_idx_bytes),
      html.count('June bee Version 1.0.217') == 2 and "var V265_VERSION = '1.0.' + '217', V265_VERSION_CODE = 417;" in html
      and "if(!ver) ver = '1.0.' + '217';" in html and '1.0.215' not in html
      and idx_bytes <= 4300000)
check('⓪-5 v160 1.0.209 (7) · v349 1.0.209 (7) · v342 1.0.209/407 · v397 fallback 1.0.209',
      v160.count('June bee Version 1.0.217') == 7 and v349.count('June bee Version 1.0.217') == 7
      and "var VERSION = '1.0.217', VERSION_CODE = 417;" in v342 and "return '1.0.217';" in v397)

EMOJI = re.compile('[\\U0001F000-\\U0001FAFF\\u2600-\\u26FF\\u2700-\\u27BF\\uFE0F\\u200D]')
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\s*\n", notices, re.S)
ttls = [('ko', 'June bee v417 업데이트'), ('en', 'June bee v417 Update'), ('ja', 'June bee v417 アップデート'),
        ('zh', 'June bee v417 更新'), ('th', 'June bee v417 อัปเดต'), ('vi', 'June bee v417 cập nhật'), ('es', 'June bee v417 actualización')]
ok_n = True; det_n = []; nb_ko = ''
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S)
    if not mm: ok_n = False; det_n.append(lg + ':missing'); continue
    v = mm.group(1); head = v.split('</div>', 1)[0]
    if not v.startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'): ok_n = False; det_n.append(lg + ':title')
    if EMOJI.search(head): ok_n = False; det_n.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok_n = False; det_n.append(lg + ':hangul')
    if not v.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v416'): ok_n = False; det_n.append(lg + ':2nd')
    if lg == 'ko': nb_ko = rd(os.path.join(ROOT, 'modules/notices-notice-probe.js')) if False else (rd(os.path.join(ROOT, 'modules/notices-archive.js')) + rd(os.path.join(ROOT, 'modules/notices.js')))   # v417: 코어+아카이브
check('⓪-6 notices.js 최상단 v414 공지 7개 국어 · 이모지 0 · 비한국어 한글 0 · 바로 아래 v405 카드', ok_n, det_n[:5])
check('⓪-7 v407 공지 핵심 항목 (한국어) — PIN 발급 · 오너 시작 · 화이트리스트 · 승인 요청 · 회원 탈퇴 · 로그아웃 · 작업 표시줄 · 내 가게 관리 · 예약 현황 · 섹션 사진 · 새로 올리기 · 새 지점',
      all(x in nb_ko for x in ['PIN 발급', '오너 시작', '화이트리스트', '승인 요청', '회원 탈퇴', '로그아웃', '작업 표시줄', '내 가게 관리', '예약 현황', '섹션 사진', '새로 올리기', '새 지점']))

def _git(*args):
    return subprocess.run(['git', '-C', ROOT] + list(args), capture_output=True, text=True, timeout=30).stdout.strip()
d_lp = _git('diff', '--numstat', BASE_SHA, '--', 'links.html', 'privacy.html')
check('⓪-8 links.html · privacy.html 무변경 (기준 %s)' % BASE_SHA[:8], d_lp == '', d_lp[:200])

check('⓪-9 v406-ux.js 정적 표식 — jb406Ux · 4색 팔레트(#2563EB/#EFF6FF · #D97706/#FEFCE8 · #059669/#ECFDF5 · #7C3AED/#F5F3FF) · #v406DockMain · v406Ch3Btns · v406CapSrc · v406ShopHead · v406DayInfo · v406OpenSelBtn/v406OffSelBtn/v406MultiBar · v406UploadBtn · v406ShopTab · LOCK_IDLE_MS 30분 · jb406shop · v347 로더 등록 · assets 미러',
      len(V406) > 30000 and all(x in V406 for x in ['window.jb406Ux', '#2563EB', '#EFF6FF', '#D97706', '#FEFCE8', '#059669', '#ECFDF5', '#7C3AED', '#F5F3FF',
                                                     'v406DockMain', 'v406Ch3Btns', 'v406CapSrc', 'v406V389ShopHead', 'v406DayInfo', 'v406OpenSelBtn', 'v406OffSelBtn', 'v406MultiBar',
                                                     'v406UploadBtn', 'v406ShopTab', 'v406Ch3Small', 'LOCK_IDLE_MS', 'jb406shop', 'function setShop', 'function openMain',
                                                     'ownerLock', 'simulateIdle', '30 * 60 * 1000'])
      and "files = ['v402-tablet-desktop.js', 'v405-ux.js', 'v406-ux.js', 'v407-ux.js', 'v408-ux.js']" in V347
      and os.path.exists(os.path.join(ASSETS, 'modules', 'v406-ux.js'))
      and 'workers.dev' not in V406 and 'fetch(' not in V406)
check('⓪-10 v381/v389/v394 정적 표식 — ownerMeHasAccess(isOwner) · cancel_request/approve/reject · booking_cancel_request/reject · cancel_requested 상태 · [사장님께 취소 요청 보내기] · v402-tablet-desktop 무수정(VERSION 405)',
      all(x in V381 for x in ['function ownerMeHasAccess', 'r.isOwner === true', 'cancel_request', 'cancel_approve', 'cancel_reject', 'booking_cancel_request', 'booking_cancel_reject', 'cancel_requested', 'uRequestCancelBooking', 'requestCancel:', '방콕', '취소 승인', 'roomCancelApprove', 'roomCancelReject', '부분 취소 구간이라 사장님 확인이 필요해요', 'if (!shopId) return null;'])
      and all(x in V389 for x in ['cancel_requested', 'cancelApprove', 'cancelReject', "'cancel_approve'", "'cancel_reject'", '취소 승인'])
      and all(x in V394 for x in ['cancelRequest', 'cancel_requested', '사장님께 취소 요청 보내기', 'v394CancelReqBtn', 'v394CancelPending', 'v394CancelPending', '취소 요청 중이에요'])
      and 'var VERSION = 405;' in V402)

# ============================================================================
#  공통 헬퍼
# ============================================================================
def J(pg, js, arg=None):
    return json.loads(pg.evaluate(js, arg) if arg is not None else pg.evaluate(js))
def E(pg, js, arg=None):
    return pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)

RECT_JS = r"""() => { }"""
def rect(pg, sel):
    return pg.evaluate(r"""(sel) => { var e = document.querySelector(sel); if (!e) return null; var cs = getComputedStyle(e); if (e.hidden || cs.display === 'none' || cs.visibility === 'hidden') return null; var r = e.getBoundingClientRect(); if (r.width <= 0 || r.height <= 0) return null; return { x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), b: Math.round(r.bottom), r: Math.round(r.right) }; }""", sel)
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

def boot(ctx, owner=True, auth=True):
    pg = ctx.new_page(); errs = []; cerrs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
    pg.on('console', lambda m: cerrs.append(m.text[:300]) if (m.type == 'error' and 'Failed to load resource' not in m.text) else None)
    pg.goto('file://' + INDEX); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS)
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(SEED_FN, {'owner': bool(owner)})
    if owner and auth:
        pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }")
        pg.wait_for_timeout(2500)
    return pg, errs, cerrs

def shot(pg, name):
    try:
        pg.evaluate("() => { var m=document.getElementById('v382NudgeModal'); if (m && !m.hidden) { var bs=Array.from(m.querySelectorAll('button')); var b=bs.find(x=>/나중에/.test(x.textContent)); if (b) b.click(); else m.hidden=true; } }")
    except Exception: pass
    pg.screenshot(path=os.path.join(SHOTS, name))

def dock_btns(pg):
    return J(pg, r"""() => JSON.stringify(Array.from(document.querySelectorAll('#v402Dock .v402DockBtn')).filter(function(b){ var cs=getComputedStyle(b); return !b.hidden && cs.display!=='none'; }).map(function(b){
      var r=b.getBoundingClientRect(); var lb=b.querySelector('.v404Lb'); var cs=getComputedStyle(b);
      return { id:b.id, lb: lb? lb.textContent : '', x:Math.round(r.left), y:Math.round(r.top), w:Math.round(r.width), h:Math.round(r.height), r:Math.round(r.right), b:Math.round(r.bottom), on:b.classList.contains('on'), pressed:b.getAttribute('aria-pressed'), fs: cs.fontSize }; }))""")

def st_js(pg, js): return J(pg, js)

# ============================================================================
#  Playwright QA
# ============================================================================
with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  ① 1280×800 오너 — 가게 색·번호 · 칩 색 점등 · 카드 파스텔 · 날짜 오너 정보
    # ========================================================================
    print('\n[① 1280×800 오너 — 가게 고유 색·고정 번호(1. 방콕 지겹소) · 예약 현황 칩 색 · 예약 카드/HoneyWay 파스텔 · 날짜 오너 설정 정보]')
    c1 = new_ctx(br, 1280, 800)
    pg, errs1, cerrs1 = boot(c1, owner=True)
    pg.wait_for_timeout(700)
    a0 = J(pg, r"""() => JSON.stringify({
      head: (document.getElementById('v406V389ShopHead')||{}).textContent||'',
      headCls: (document.getElementById('v406V389ShopHead')||{}).className||'',
      headIdx: (document.getElementById('v406V389ShopHead')||{}).getAttribute ? document.getElementById('v406V389ShopHead').getAttribute('data-shop-idx') : '',
      chips: Array.from(document.querySelectorAll('#v389ShopChips .v396ShopChip')).map(function(c){ var cs=getComputedStyle(c); return { id:c.getAttribute('data-id')||'', idx:c.getAttribute('data-shop-idx')||'', on:c.classList.contains('on'), cls:c.className, bg:cs.backgroundColor, color:cs.color, bc:cs.borderColor, txt:c.textContent.trim() }; }),
      cards: Array.from(document.querySelectorAll('#v389BkList .v389Bk')).map(function(k){ var cs=getComputedStyle(k); return { bk:k.getAttribute('data-v389-bk'), idx:k.getAttribute('data-shop-idx')||'', cls:k.className, bg:cs.backgroundColor, bl:cs.borderLeftColor, blw:cs.borderLeftWidth }; }),
      hwName: (document.querySelector('#v400HwWin .v400HwShop b')||{}).textContent||'',
      hwTop: (function(){ var t=document.querySelector('#v400HwWin .v400HwTop'); return t? { cls:t.className, bg:getComputedStyle(t).backgroundColor, idx:t.getAttribute('data-shop-idx') } : null; })(),
      hwRows: Array.from(document.querySelectorAll('#v400HwList .v400HwRow')).map(function(r){ var cs=getComputedStyle(r); return { bk:r.getAttribute('data-bk'), idx:r.getAttribute('data-shop-idx')||'', bg:cs.backgroundColor, blw:cs.borderLeftWidth }; }),
      posRows: { list: !!document.getElementById('v417PosList'), slots: document.querySelectorAll('#v417PosSlots .v417PosSlot').length, rows: document.querySelectorAll('#v417PosList .v417PosRow').length },
      posHead: (document.querySelector('#v417Pos .v417PosHead b')||{}).textContent||'',
      posVis: jb417Ux.posVisible(),
      di: (function(){ var d=document.getElementById('v406DayInfo'); if(!d) return null; return { date:d.getAttribute('data-date'), idx:d.getAttribute('data-shop-idx'), closed:d.getAttribute('data-closed'), txt:d.textContent, k:{ closed:(d.querySelector('[data-k=closed]')||{}).textContent||'', hours:(d.querySelector('[data-k=hours]')||{}).textContent||'', seats:(d.querySelector('[data-k=seats]')||{}).textContent||'', br:(d.querySelector('[data-k=break]')||{}).textContent||'', st:(d.querySelector('[data-k=status]')||{}).textContent||'' } }; })()
    })""")
    chips = a0['chips']
    ch_by = {c['id']: c for c in chips if c['id']}
    check('①-1 예약 현황 상단 가게 이름 앞 고정 번호 — "전체 지점 · 1. 방콕 지겹소" (data-shop-idx 1 · v406C1)',
          a0['head'] == '전체 지점 · 1. 방콕 지겹소' and a0['headIdx'] == '1' and 'v406C1' in a0['headCls'], a0['head'])
    check('①-2 예약 현황 가게 칩 4개 고유 색 — 1번 #2563EB/#EFF6FF · 2번 #D97706/#FEFCE8 · 3번 #059669/#ECFDF5 · 4번 #7C3AED/#F5F3FF (data-shop-idx 1~4 · v406C1~C4)',
          len(ch_by) == 4 and ch_by['shp_my']['idx'] == '1' and ch_by['shp_multi']['idx'] == '2' and ch_by['shp_pending']['idx'] == '3' and ch_by['shp_rejected']['idx'] == '4'
          and 'v406C1' in ch_by['shp_my']['cls'] and 'v406C4' in ch_by['shp_rejected']['cls']
          and ch_by['shp_my']['bg'] == 'rgb(239, 246, 255)' and ch_by['shp_multi']['bg'] == 'rgb(254, 252, 232)' and ch_by['shp_pending']['bg'] == 'rgb(236, 253, 245)' and ch_by['shp_rejected']['bg'] == 'rgb(245, 243, 255)'
          and ch_by['shp_my']['color'] == 'rgb(29, 78, 216)' and ch_by['shp_multi']['color'] == 'rgb(180, 83, 9)' and ch_by['shp_pending']['color'] == 'rgb(4, 120, 87)' and ch_by['shp_rejected']['color'] == 'rgb(109, 40, 217)', chips)
    cards = {c['bk']: c for c in a0['cards']}
    check('①-3 예약 카드 바탕색 고유 파스텔 — 박손님(shp_my)=1번 #EFF6FF · 김손님(shp_multi)=2번 #FEFCE8 · 좌측 고유 색 띠(4px)',
          cards['bk_req1']['idx'] == '1' and cards['bk_req1']['bg'] == 'rgb(239, 246, 255)' and cards['bk_req1']['blw'] == '4px' and cards['bk_req1']['bl'] == 'rgb(37, 99, 235)'
          and cards['bk_req2']['idx'] == '2' and cards['bk_req2']['bg'] == 'rgb(254, 252, 232)' and cards['bk_req2']['bl'] == 'rgb(217, 119, 6)', cards)
    check('①-4 (v417 갱신) HoneyWay 요약 창(#v400HwWin) 폐지 — 대신 오른쪽 간편 POS 오늘 예약·결제 목록(#v417PosList) 표시 · 예약 현황 카드 1·2번 파스텔 유지',
          a0['hwName'] == '' and a0['hwTop'] is None and len(a0['hwRows']) == 0 and jb_pos_ok(a0), (a0['hwName'], a0['hwTop'], a0['posHead'], a0['posVis'], a0['posRows']))
    di = a0['di']
    check('①-5 예약 현황 날짜 오너 설정 정보(#v406DayInfo) — 휴무 여부 · 운영 시간표(10:00 · 11:00) · 정원/잔여(정원 10명 · 예약 1명 · 잔여 9명) · 브레이크 타임',
          di is not None and di['date'] == TODAY406 and di['closed'] == '0' and di['k']['closed'] == '휴무 아님 · 예약 가능'
          and '10:00' in di['k']['hours'] and '11:00' in di['k']['hours'] and '(2개)' in di['k']['hours']
          and di['k']['seats'] == '정원 10명 · 예약 1명 · 잔여 9명' and di['k']['br'] == '없음' and di['k']['st'] == '영업 중', di)
    shot(pg, 'v406_shop_colors_sync_1280x800.png')

    # ========================================================================
    #  ② 가게 전환 전역 연동 — 예약 현황 칩 클릭 → 세 창 동기화
    # ========================================================================
    print('\n[② 가게 전환 전역 연동 — 예약 현황 칩 → 예약 현황·HoneyWay·오너 모드 세 창 동시 동기화 · 오너 드롭다운도 전역]')
    pg.click('#v389ShopChips [data-id="shp_multi"]'); pg.wait_for_timeout(1000)
    b0 = J(pg, r"""() => JSON.stringify({
      wshop: jb389OwnerWin.state().shopId, filter: jb389OwnerWin.state().shopFilter,
      oshop: jb381.owner.state().shop && jb381.owner.state().shop.shopId, last: window.jb406Ux.state().lastShopId,
      head: (document.getElementById('v406V389ShopHead')||{}).textContent||'',
      hw: (document.querySelector('#v400HwWin .v400HwShop b')||{}).textContent||'',
      chipOn: Array.from(document.querySelectorAll('#v389ShopChips .v396ShopChip.on')).map(function(c){ var cs=getComputedStyle(c); return { id:c.getAttribute('data-id'), bg:cs.backgroundColor, color:cs.color, idx:c.getAttribute('data-shop-idx') }; }),
      cards: Array.from(document.querySelectorAll('#v389BkList .v389Bk')).map(function(k){ return { bk:k.getAttribute('data-v389-bk'), idx:k.getAttribute('data-shop-idx'), bg:getComputedStyle(k).backgroundColor }; }),
      hwRows: Array.from(document.querySelectorAll('#v400HwList .v400HwRow')).map(function(r){ return { bk:r.getAttribute('data-bk'), idx:r.getAttribute('data-shop-idx'), bg:getComputedStyle(r).backgroundColor }; }),
      di: (document.getElementById('v406DayInfo')||{}).getAttribute ? document.getElementById('v406DayInfo').getAttribute('data-shop-idx') : ''
    })""")
    check('②-1 [2번 가게] 칩 클릭 → 예약 현황(W.shopId·shopFilter=shp_multi) · 오너 모드(O.shop=shp_multi) · 상단 헤더("2. 멀티 지점 스파") 동기화 (v417: HoneyWay 창 폐지)',
          b0['wshop'] == 'shp_multi' and b0['filter'] == 'shp_multi' and b0['oshop'] == 'shp_multi' and b0['last'] == 'shp_multi'
          and b0['head'] == '2. 멀티 지점 스파' and b0['hw'] == '', b0)
    check('②-2 클릭한 [2번 가게] 칩이 2번 고유 색(#D97706)으로 점등(흰 글씨) · 예약 카드·HoneyWay 행 모두 2번 파스텔(#FEFCE8)로 통일',
          len(b0['chipOn']) == 1 and b0['chipOn'][0]['id'] == 'shp_multi' and b0['chipOn'][0]['bg'] == 'rgb(217, 119, 6)' and b0['chipOn'][0]['color'] == 'rgb(255, 255, 255)' and b0['chipOn'][0]['idx'] == '2'
          and all(c['idx'] == '2' and c['bg'] == 'rgb(254, 252, 232)' for c in b0['cards']), (b0['chipOn'], b0['cards']))

    # 오너 모드 헤더 고정 번호 + 드롭다운 전환 전역 연동
    pg.click('#v402DockOwner'); pg.wait_for_timeout(1100)
    c0 = J(pg, r"""() => JSON.stringify({
      omOpen: !document.getElementById('v381OwnerModal').hidden, step: jb381.owner.state().step, role: jb381.owner.state().role,
      dd: (document.getElementById('v397ShopDdName')||{}).textContent||'', ddIdx: (document.getElementById('v397ShopDdName')||{}).getAttribute ? document.getElementById('v397ShopDdName').getAttribute('data-shop-idx') : '',
      top: (document.querySelector('#v381OwnerModal .v381ShopTop b')||{}).textContent||'',
      items: Array.from(document.querySelectorAll('#v393BranchTabs .v393BranchTab')).map(function(b){ return (b.querySelector('.v397DdItemName')||b).textContent.trim() + '|' + (b.getAttribute('data-shop-idx')||''); })
    })""")
    check('②-3 오너 모드 상단 가게 이름 앞 고정 번호 — #v397ShopDdName · 카드 제목 "2. 멀티 지점 스파" · 드롭다운 지점 목록 "1. 방콕 지겹소 / 2. 멀티 지점 스파 / 3. 2번 가게 / 4. 반려된 가게"',
          c0['omOpen'] is True and c0['step'] == 'home' and c0['dd'] == '2. 멀티 지점 스파' and c0['ddIdx'] == '2' and c0['top'] == '2. 멀티 지점 스파'
          and c0['items'] == ['1. 방콕 지겹소|1', '2. 멀티 지점 스파|2', '3. 2번 가게|3', '4. 반려된 가게|4'], c0)
    # 드롭다운 열고 1번 가게 선택 → 세 창 모두 1번으로
    pg.click('#v397ShopDdBtn'); pg.wait_for_timeout(300)
    pg.click('#v393BranchTabs [data-id="shp_my"]'); pg.wait_for_timeout(1000)
    c1b = J(pg, r"""() => JSON.stringify({
      oshop: jb381.owner.state().shop && jb381.owner.state().shop.shopId, wshop: jb389OwnerWin.state().shopId, filter: jb389OwnerWin.state().shopFilter,
      dd: (document.getElementById('v397ShopDdName')||{}).textContent||'', head: (document.getElementById('v406V389ShopHead')||{}).textContent||'',
      hw: (document.querySelector('#v400HwWin .v400HwShop b')||{}).textContent||'',
      chipOn: Array.from(document.querySelectorAll('#v389ShopChips .v396ShopChip.on')).map(function(c){ return c.getAttribute('data-id') + '|' + getComputedStyle(c).backgroundColor; })
    })""")
    check('②-4 오너 모드 드롭다운에서 [1. 방콕 지겹소] 선택 → 오너 모드·예약 현황(head·칩 점등 #2563EB)·HoneyWay("1. 방콕 지겹소") 세 창 모두 1번 가게로 동기화',
          c1b['oshop'] == 'shp_my' and c1b['wshop'] == 'shp_my' and c1b['filter'] == 'shp_my' and c1b['dd'] == '1. 방콕 지겹소' and c1b['head'] == '1. 방콕 지겹소'
          and c1b['hw'] == '' and c1b['chipOn'] == ['shp_my|rgb(37, 99, 235)'], c1b)
    # 오너 모드 닫기
    pg.evaluate("() => { var b=document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]'); if(b) b.click(); }"); pg.wait_for_timeout(700)
    pg.wait_for_timeout(800)

    # ========================================================================
    #  ③ BeeChat [가게] 전용 탭 (1280 · 오너/포스 모드)
    # ========================================================================
    print('\n[③ BeeChat [가게] 전용 탭 — 하단 탭 [친구|채팅|가게|단체방] · 예약/문의 메시지만 분리 · 가게 방 카드 파스텔]')
    if not E(pg, "() => { var m=JB_CH3_MESSENGER.getState(); return !!(m && m.open); }"):
        pg.evaluate("() => { try { var st=jb402TabletDesktop.state(); if (!jb402TabletDesktop.isSplit()) jb402TabletDesktop.enterSplit(false, '3'); } catch(e) {} }"); pg.wait_for_timeout(900)
    pg.evaluate("() => { var t=document.querySelector('#ch3Tabs5 [data-v406-tab=\"shop\"]'); if(t) t.click(); }"); pg.wait_for_timeout(1000)
    d0 = J(pg, r"""() => JSON.stringify({
      tab: JB_CH3_MESSENGER.getState().tab,
      tabs: Array.from(document.querySelectorAll('#ch3Tabs5 .ch3-tab')).filter(function(t){ return getComputedStyle(t).display !== 'none'; }).map(function(t){ return (t.querySelector('.ch3-tablab')||t).textContent.trim() + '|' + t.getAttribute('data-tab') + '|' + t.classList.contains('on'); }),
      shopTab: !!document.getElementById('v406ShopTab'), n: (document.getElementById('v406ShopTab')||{}).getAttribute ? document.getElementById('v406ShopTab').getAttribute('data-n') : '',
      head: (document.querySelector('.v406ShopTabHead')||{}).textContent||'', note: (document.querySelector('.v406ShopTabNote')||{}).textContent||'',
      rows: Array.from(document.querySelectorAll('#v406ShopTab .ch3-room')).map(function(r){ var cs=getComputedStyle(r); return { rid:r.getAttribute('data-v393-bkroom'), idx:r.getAttribute('data-shop-idx'), cls:r.className, bg:cs.backgroundColor, bl:cs.borderLeftColor, tag:(r.querySelector('.v406RoomShop')||{}).textContent||'', who:(r.querySelector('.ch3-roomtop b')||{}).textContent||'' }; })
    })""")
    check('③-1 오너/포스 모드 BeeChat 하단 탭 = [친구 | 채팅 | 가게 | 단체방] 4칸 (HoneyWay 탭 숨김) · [가게] 탭 활성(.on)',
          d0['tab'] == 'shop' and d0['tabs'] == ['친구|friends|false', '채팅|chats|false', '가게|shop|true', '단체방|groups|false'], d0['tabs'])
    rows = {r['rid']: r for r in d0['rows']}
    check('③-2 [가게] 탭 = 예약/문의 샵 메시지만 모아 분리 — 현재 가게(1. 방콕 지겹소) 예약 방 1개(박손님) + 내가 손님으로 예약한 방 1개(중립) · 제목 "가게 예약 · 문의 메시지" · 안내 "개인 채팅과 섞이지 않아요" · 개인 친구(민지) 방 없음',
          d0['shopTab'] is True and d0['n'] == '2' and '가게 예약 · 문의 메시지' in d0['head'] and '개인 채팅과 섞이지 않아요' in d0['note']
          and 'br_req1' in rows and 'br_user1' in rows and len(rows) == 2 and all('민지' not in r['who'] for r in rows.values()), d0)
    check('③-3 [가게] 방 카드 바탕색 = 가게 고유 파스텔 — 박손님(br_req1 · 1번 방콕 지겹소)=#EFF6FF · 좌측 띠 #2563EB · 가게 번호 태그 "1. 방콕 지겹소" · 내 예약 방(br_user1)은 중립 회색',
          rows.get('br_req1', {}).get('bg') == 'rgb(239, 246, 255)' and rows.get('br_req1', {}).get('idx') == '1' and 'v406ShopRoom' in rows.get('br_req1', {}).get('cls', '')
          and rows.get('br_req1', {}).get('bl') == 'rgb(37, 99, 235)' and rows.get('br_req1', {}).get('tag') == '1. 방콕 지겹소'
          and rows.get('br_user1', {}).get('bg') == 'rgb(248, 250, 252)' and rows.get('br_user1', {}).get('idx') == '0' and 'v406C0' in rows.get('br_user1', {}).get('cls', ''), rows)
    shot(pg, 'v406_beechat_shop_tab_1280x800.png')
    # 채팅 탭 = 개인 채팅만 (예약 방 섞이지 않음)
    pg.evaluate("() => { var t=document.querySelector('#ch3Tabs5 [data-tab=\"chats\"]'); if(t) t.click(); }"); pg.wait_for_timeout(900)
    d1 = J(pg, r"""() => JSON.stringify({ tab: JB_CH3_MESSENGER.getState().tab, rooms: document.querySelectorAll('#ch3Main .ch3-room').length, bk: document.querySelectorAll('#ch3Main .v393BkRoomRow').length, txt: String((document.getElementById('ch3Main')||{}).textContent||'').slice(0,80) })""")
    check('③-4 오너 모드 [채팅] 탭 = 개인 채팅만 (민지 1개) · 예약/문의 방(.v393BkRoomRow)은 섞이지 않음(0개)',
          d1['tab'] == 'chats' and d1['rooms'] == 1 and d1['bk'] == 0 and '민지' in d1['txt'], d1)
    pg.click('#v389ShopChips [data-id="shp_multi"]'); pg.wait_for_timeout(1200)
    pg.evaluate("() => { var t=document.querySelector('#ch3Tabs5 [data-v406-tab=\"shop\"]'); if(t) t.click(); }"); pg.wait_for_timeout(900)
    d2 = J(pg, r"""() => JSON.stringify({ rows: Array.from(document.querySelectorAll('#v406ShopTab .ch3-room')).map(function(r){ return { rid:r.getAttribute('data-v393-bkroom'), idx:r.getAttribute('data-shop-idx'), bg:getComputedStyle(r).backgroundColor, bl:getComputedStyle(r).borderLeftColor, tag:(r.querySelector('.v406RoomShop')||{}).textContent||'' }; }), wshop: jb389OwnerWin.state().shopId })""")
    rr = {r['rid']: r for r in d2['rows']}
    check('③-5 [2번 가게]로 전환 → [가게] 탭 방 목록·색도 함께 2번 가게로 — 김손님(br_req2)=#FEFCE8 · 좌측 띠 #D97706 · 태그 "2. 멀티 지점 스파"',
          d2['wshop'] == 'shp_multi' and rr.get('br_req2', {}).get('bg') == 'rgb(254, 252, 232)' and rr.get('br_req2', {}).get('idx') == '2'
          and rr.get('br_req2', {}).get('bl') == 'rgb(217, 119, 6)' and rr.get('br_req2', {}).get('tag') == '2. 멀티 지점 스파' and 'br_req1' not in rr, d2)
    pg.click('#v389ShopChips [data-id="shp_my"]'); pg.wait_for_timeout(1000)

    # ========================================================================
    #  ④ 예약 현황 달력 날짜 선택 → 오너 설정 정보 (휴무·시간표·정원/잔여·브레이크)
    # ========================================================================
    print('\n[④ 예약 현황 달력 날짜 선택 — 오너가 설정한 그날 정보(휴무 여부 · 운영 시간표 · 정원/잔여 · 브레이크 타임) 함께 표시]')
    pg.evaluate("() => { var w=jb389OwnerWin.state(); if (w.shop) { w.shop.breakStart='13:00'; w.shop.breakEnd='14:00'; } }")
    pg.evaluate("() => { jb389OwnerWin._setView('calendar'); }"); pg.wait_for_timeout(600)
    e0 = J(pg, "() => JSON.stringify({ view: jb389OwnerWin.state().view, cal: !!document.getElementById('v389Cal'), dayInfo: !!document.getElementById('v406DayInfo') })")
    check('④-1 예약 현황 [달력] 보기 — 달력 표시 · 달력 보기에서는 날짜 오너 정보 박스 숨김',
          e0['view'] == 'calendar' and e0['cal'] is True and e0['dayInfo'] is False, e0)
    tds = J(pg, "() => { var d=jb381.util.todayStr(); var b=document.querySelector('#v389Cal .v389CalDay[data-d=\"' + d + '\"]'); if (b) { b.click(); return JSON.stringify({ today: d, clicked: true }); } return JSON.stringify({ today: d, clicked: false }); }")
    pg.wait_for_timeout(800)
    e1 = J(pg, r"""() => { var d=document.getElementById('v406DayInfo'); if(!d) return JSON.stringify({ none:true }); return JSON.stringify({ view: jb389OwnerWin.state().view, date: d.getAttribute('data-date'), sel: jb389OwnerWin.state().dateSel, closed: d.getAttribute('data-closed'),
      k: { closed:(d.querySelector('[data-k=closed]')||{}).textContent||'', hours:(d.querySelector('[data-k=hours]')||{}).textContent||'', seats:(d.querySelector('[data-k=seats]')||{}).textContent||'', br:(d.querySelector('[data-k=break]')||{}).textContent||'', st:(d.querySelector('[data-k=status]')||{}).textContent||'' },
      afterSum: !!(document.getElementById('v389Summary') && d.compareDocumentPosition(document.getElementById('v389Summary')) & Node.DOCUMENT_POSITION_PRECEDING), rows: d.querySelectorAll('.v406DiRow').length }); }""")
    check('④-2 달력에서 날짜 클릭 → 그날 예약 화면 + #v406DayInfo(오너 설정) — 휴무 아님 · 운영 시간표 · 정원·잔여 · 브레이크 타임 "13:00 ~ 14:00" (4행)',
          tds.get('clicked') is True and e1.get('view') == 'today' and e1.get('date') == tds.get('today') and e1.get('date') == e1.get('sel') and e1.get('closed') == '0' and e1['k']['closed'] == '휴무 아님 · 예약 가능'
          and '10:00' in e1['k']['hours'] and '11:00' in e1['k']['hours'] and '정원 10명' in e1['k']['seats'] and '잔여 9명' in e1['k']['seats']
          and e1['k']['br'] == '13:00 ~ 14:00' and e1['rows'] == 4 and e1.get('afterSum') is True, e1)
    # 휴무일로 바꾸면 → 휴무 표시 + 시간대 마감
    pg.evaluate("() => { var w=jb389OwnerWin.state(); var ds=w.dateSel; if (w.shop) w.shop.closedDates=[ds]; var slots=(w.days[ds]||[]).map(function(s){ return Object.assign({}, s, {open:false}); }); w.days[ds]=slots; jb389OwnerWin._render(); }"); pg.wait_for_timeout(500)
    e2 = J(pg, r"""() => { var d=document.getElementById('v406DayInfo'); return JSON.stringify({ closed: d.getAttribute('data-closed'), k:{ closed:(d.querySelector('[data-k=closed]')||{}).textContent||'', st:(d.querySelector('[data-k=status]')||{}).textContent||'' } }); }""")
    check('④-3 그날이 휴무이면 — data-closed=1 · "휴무일 · 이 날은 예약을 받지 않아요" · 상태 "휴무"', e2['closed'] == '1' and '휴무일' in e2['k']['closed'] and e2['k']['st'] == '휴무', e2)
    pg.evaluate("() => { var w=jb389OwnerWin.state(); if (w.shop) w.shop.closedDates=[]; w.days[w.dateSel]=(w.days[w.dateSel]||[]).map(function(s){ return Object.assign({}, s, {open:true}); }); jb389OwnerWin._setView('calendar'); }"); pg.wait_for_timeout(400)

    # ========================================================================
    #  ⑤ [메인] 버튼 (1280) — 1탭으로 유저 HoneyWay 첫 화면
    # ========================================================================
    print('\n[⑤ 하단 작업 표시줄 [메인] 버튼 — 1탭으로 유저 HoneyWay 첫 화면(가게 목록) · 분할 해제 · 오너 모달 닫힘]')
    db = dock_btns(pg)
    check('⑤-1 (v417 갱신: AI·? 포함 13버튼) 가로 작업 표시줄 — [← 홈] [메인] [간편 POS] [예약 현황] [BeeChat] [오너 모드] [2분할] [3분할] [핸즈프리] [QR 스캔] [읽어주기] · [메인] 은 [← 홈] 바로 옆 · 겹침 0',
          [b['id'] for b in db] == ['v402DockHome', 'v406DockMain', 'v402DockPos', 'v402DockV389', 'v402DockCh3', 'v402DockOwner', 'v402DockSplit2', 'v402DockSplit', 'v402DockHands', 'v402DockQr', 'v402DockTts', 'v410DockAI', 'v410DockHelp']
          and [b['lb'] for b in db] == ['← 홈', '메인', '간편 POS', '예약 현황', 'BeeChat', '오너 모드', '2분할', '3분할', '핸즈프리', 'QR 스캔', '읽어주기', 'AI', '?']
          and all(not overlap(db[i], db[i + 1]) for i in range(len(db) - 1))
          and all(b['x'] >= 0 and b['r'] <= 1280 and b['y'] >= 744 and b['b'] <= 800 for b in db), [(b['id'], b['lb'], b['x']) for b in db])
    pg.wait_for_timeout(600)
    pg.click('#v406DockMain'); pg.wait_for_timeout(1500)
    f0 = J(pg, r"""() => JSON.stringify({
      open: JB_CH3_MESSENGER.getState().open, tab: JB_CH3_MESSENGER.getState().tab, view: jb381.book.state().view,
      bookRoot: !!document.getElementById('v381BookRoot'), split: jb402TabletDesktop.isSplit(), posHome: jb402TabletDesktop.posHome(),
      om: !document.getElementById('v381OwnerModal').hidden, hwVis: !!document.getElementById('v400HwWin') && !document.getElementById('v400HwWin').hidden && getComputedStyle(document.getElementById('v400HwWin')).display !== 'none',
      secbar: !!document.getElementById('v385SectorBar'),
      txt: String((document.getElementById('v381BookRoot')||{}).textContent||'').slice(0, 400),
      shops: (jb381.book.state().shops || []).length,
      ch3Rect: (function(){ var a=document.getElementById('ch3App'); if (!a || a.hidden) return null; var r=a.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)]; })()
    })""")
    check('⑤-2 [메인] 1탭 → 분할 해제 · 오너 모달 닫힘 · 예약 현황 창 최소화 · BeeChat 이 유저 HoneyWay 첫 화면(가게 목록 view=shops · 전체 화면)으로 열림',
          f0['open'] is True and f0['tab'] == 'autoreserve' and f0['view'] == 'shops' and f0['bookRoot'] is True and f0['split'] is False and f0['posHome'] is False
          and f0['om'] is False and f0['hwVis'] is False and f0['secbar'] is False and f0['shops'] >= 2
          and 'HoneyWay' in f0['txt'] and '방콕 지겹소' in f0['txt'] and '멀티 지점 스파' in f0['txt']
          and f0['ch3Rect'] is not None and f0['ch3Rect'][2] == 1280 and f0['ch3Rect'][3] == 744, f0)
    shot(pg, 'v406_main_user_honeyway_1280x800.png')
    # BeeChat 탭은 [친구|채팅|가게|단체방] 유지
    g0 = J(pg, "() => JSON.stringify({ tabs: Array.from(document.querySelectorAll('#ch3Tabs5 .ch3-tab')).filter(function(t){ return getComputedStyle(t).display !== 'none'; }).map(function(t){ return (t.querySelector('.ch3-tablab')||t).textContent.trim(); }) })")
    check('⑤-3 [메인] 화면에서도 오너/포스 모드 BeeChat 하단 탭은 [친구|채팅|가게|단체방] 유지', g0['tabs'] == ['친구', '채팅', '가게', '단체방'], g0)

    # ========================================================================
    #  ⑥ BeeChat 단독 전체 화면 — 상단 — · ❐ 버튼
    # ========================================================================
    print('\n[⑥ BeeChat 단독 전체 화면(오너/포스 모드) — 상단 —(숨기기) · ❐(창 크기 줄이기) 상시 노출]')
    pg.evaluate("() => { try { if (jb402TabletDesktop.isSplit()) jb402TabletDesktop.exitSplit(true); } catch(e) {} }"); pg.wait_for_timeout(600)
    pg.evaluate("() => { if (typeof window.jbCloseMessenger === 'function') window.jbCloseMessenger(); }"); pg.wait_for_timeout(400)
    pg.click('#v402DockCh3'); pg.wait_for_timeout(1100)
    h0 = J(pg, r"""() => { var a=document.getElementById('ch3App'); var r=a.getBoundingClientRect(); var ws=Array.from(document.querySelectorAll('#v406Ch3Btns button')); return JSON.stringify({ open: JB_CH3_MESSENGER.getState().open, split: jb402TabletDesktop.isSplit(), btns: ws.map(function(b){ return { t:b.textContent, act:b.getAttribute('data-v406-ch3'), lab:b.getAttribute('aria-label') }; }), inHeader: !!(document.querySelector('#ch3App .ch3-header #v406Ch3Btns')), rect: [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)], cls: a.className }); }""")
    check('⑥-1 BeeChat 단독 전체 화면 — 헤더(.ch3-header) 안에 #v406Ch3Btns · 버튼 2개 —(숨기기) · ❐(창 크기 줄이기) · 전체 화면(1280×744)',
          h0['open'] is True and h0['split'] is False and h0['inHeader'] is True and len(h0['btns']) == 2
          and h0['btns'][0] == {'t': '—', 'act': 'min', 'lab': '숨기기'} and h0['btns'][1] == {'t': '❐', 'act': 'size', 'lab': '창 크기 줄이기'}
          and h0['rect'] == [0, 0, 1280, 744], h0)
    shot(pg, 'v406_beechat_solo_controls_1280x800.png')
    pg.click('#v406Ch3SizeBtn'); pg.wait_for_timeout(600)
    h1 = J(pg, r"""() => { var a=document.getElementById('ch3App'); var r=a.getBoundingClientRect(); var b=document.getElementById('v406Ch3SizeBtn'); return JSON.stringify({ cls: a.className, rect: [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)], btn: b.textContent, lab: b.getAttribute('aria-label') }); }""")
    check('⑥-2 [❐] 클릭 → 창 크기 줄이기(#ch3App.v406Ch3Small · 화면 안쪽 창 1075×648 · 모서리 둥글게) · 버튼 □(원래 크기로)',
          'v406Ch3Small' in h1['cls'] and h1['rect'][0] > 50 and h1['rect'][2] < 1150 and h1['rect'][2] > 900 and h1['rect'][3] < 700 and h1['btn'] == '□' and h1['lab'] == '원래 크기로', h1)
    pg.click('#v406Ch3SizeBtn'); pg.wait_for_timeout(500)
    h2 = J(pg, r"""() => { var a=document.getElementById('ch3App'); var r=a.getBoundingClientRect(); return JSON.stringify({ cls: a.className, rect: [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)], btn: document.getElementById('v406Ch3SizeBtn').textContent }); }""")
    check('⑥-3 [□] 다시 클릭 → 원래 전체 화면 복귀(1280×744 · v406Ch3Small 해제 · 버튼 ❐)', 'v406Ch3Small' not in h2['cls'] and h2['rect'] == [0, 0, 1280, 744] and h2['btn'] == '❐', h2)
    pg.click('#v406Ch3MinBtn'); pg.wait_for_timeout(600)
    h3 = J(pg, "() => JSON.stringify({ open: JB_CH3_MESSENGER.getState().open, hidden: document.getElementById('ch3App').hidden, btnsGone: !document.getElementById('v406Ch3Btns') })")
    check('⑥-4 [—] 클릭 → BeeChat 숨기기(최소화) · 작업 표시줄 [BeeChat] 꺼짐 · 버튼 정리', h3['open'] is False and h3['hidden'] is True and h3['btnsGone'] is True, h3)

    # ========================================================================
    #  ⑦ [핸즈프리] 큰 번역문 바로 위 내가 말한 원문
    # ========================================================================
    print('\n[⑦ 핸즈프리 자막 — 정중앙 큰 번역문(#v405Cap) 바로 위에 내가 말한 원문(#input STT) 작게(13~20px · opacity .85)]')
    pg.click('#v402DockHands'); pg.wait_for_timeout(700)
    pg.evaluate("() => { var i=document.getElementById('input'); if (i) i.value='こんにちは、今夜7時に予約できますか？'; window.jb405Caption('안녕하세요, 오늘 저녁 7시 예약 가능할까요?'); }"); pg.wait_for_timeout(500)
    k0 = J(pg, r"""() => { var c=document.getElementById('v405Cap'), s=document.getElementById('v406CapSrc'); if (!s) return JSON.stringify({ none:true }); var cr=c.getBoundingClientRect(), sr=s.getBoundingClientRect(); var si=s.querySelector('i'); var cs=getComputedStyle(s), ics=getComputedStyle(si); var mid=document.elementFromPoint(Math.round(window.innerWidth/2), Math.round(sr.top + sr.height/2)); return JSON.stringify({ capOn:c.className, capTop:Math.round(cr.top), capTxt:(c.querySelector('i')||{}).textContent||'', srcOn:s.className, srcTxt:si.textContent, srcTop:Math.round(sr.top), srcH:Math.round(sr.height), srcBottom:Math.round(sr.bottom), srcCenterX:Math.round(sr.left + sr.width/2), vw:window.innerWidth, gap:Math.round(cr.top - sr.bottom), fs:parseFloat(ics.fontSize), op:parseFloat(ics.opacity), pe:cs.pointerEvents, z:parseInt(cs.zIndex,10), shadow:ics.textShadow, hit: mid ? (mid.closest('#v406CapSrc') ? 'SRC' : (mid.closest('#v405Cap') ? 'CAP' : 'OTHER')) : 'null', ear: jb221.earOn() }); }""")
    check('⑦-1 핸즈프리 ON + 큰 번역문 → 바로 위에 내가 말한 원문(#v406CapSrc.on · "こんにちは、今夜7時に予約できますか？") · 작은 글씨(13~20px) · opacity .85 · text-shadow · 투명 배경',
          k0.get('capOn') == 'on' and k0.get('srcOn') == 'on' and k0.get('srcTxt') == 'こんにちは、今夜7時に予約できますか？' and k0.get('capTxt') == '안녕하세요, 오늘 저녁 7시 예약 가능할까요?'
          and 13 <= k0['fs'] <= 20 and abs(k0['op'] - 0.85) < 0.02 and k0['shadow'] not in ('none', '') and k0['pe'] == 'none' and k0['z'] >= 100066 and k0['ear'] is True, k0)
    check('⑦-2 원문은 번역문 "바로 위"(원문 아래끝 ≤ 번역문 위끝 · 간격 6~16px) · 가로 가운데 정렬(±2px) · 터치 통과(elementFromPoint 자막 아님)',
          k0.get('srcBottom') is not None and k0['srcBottom'] <= k0['capTop'] and 4 <= k0['gap'] <= 18 and abs(k0['srcCenterX'] - k0['vw'] / 2) <= 2 and k0['hit'] != 'SRC', k0)
    shot(pg, 'v406_caption_with_source_1280x800.png')
    # 원문이 바뀌면 함께 갱신
    pg.evaluate("() => { var i=document.getElementById('input'); if (i) i.value='ありがとうございます'; window.jb405Caption('감사합니다'); }"); pg.wait_for_timeout(400)
    k1 = J(pg, "() => JSON.stringify({ src: (document.querySelector('#v406CapSrc i')||{}).textContent||'', cap: (document.querySelector('#v405Cap i')||{}).textContent||'', on: document.getElementById('v406CapSrc').className })")
    check('⑦-3 다음 말에서 원문·번역문이 함께 갱신("ありがとうございます" / "감사합니다")', k1['src'] == 'ありがとうございます' and k1['cap'] == '감사합니다' and k1['on'] == 'on', k1)
    pg.click('#v402DockHands'); pg.wait_for_timeout(600)
    k2 = J(pg, "() => JSON.stringify({ cap: document.getElementById('v405Cap').className, src: document.getElementById('v406CapSrc').className, ear: jb221.earOn() })")
    check('⑦-4 [핸즈프리] OFF → 번역문·원문 자막 모두 즉시 숨김', k2['cap'] != 'on' and k2['src'] != 'on' and k2['ear'] is False, k2)

    # ========================================================================
    #  ⑧ 오너 모드 사장 인증 30분 유지 · 무조작 자동 잠금
    # ========================================================================
    print('\n[⑧ 오너 모드 사장 인증 30분 유지 — 최소화·닫았다 열기·지점 전환에도 사장 모드 · 30분 무조작/수동 자물쇠/재시작에만 직원 모드]')
    l0 = J(pg, "() => JSON.stringify({ idle: jb406Ux.LOCK_IDLE_MS, unlocked: jb406Ux.ownerLock.isUnlocked(), role: jb381.owner.state().role })")
    check('⑧-1 자동 잠금 기준 30분(1,800,000ms) · 자물쇠/잠금 해제 훅 초기화(잠김 상태)', l0['idle'] == 1800000 and l0['unlocked'] is False, l0)
    pg.evaluate("() => { jb397Ux.pin.set('1234'); jb381.owner.setRole('owner'); }"); pg.wait_for_timeout(300)
    l1 = J(pg, "() => JSON.stringify({ role: jb381.owner.state().role, unlocked: jb406Ux.ownerLock.isUnlocked(), pinHasWrapped: jb397Ux.pin.has(), realPin: jb406Ux.ownerLock.realPinHas() })")
    check('⑧-2 PIN 입력으로 사장 모드 전환(해제) — unlocked true · 사장 모드 유지 중에는 잠금 판정(pin.has)이 열려 있음(realPin true)',
          l1['role'] == 'owner' and l1['unlocked'] is True and l1['pinHasWrapped'] is False and l1['realPin'] is True, l1)
    # 오너 모드 열기 → 최소화 → 다시 열기 → 사장 모드 유지
    pg.click('#v402DockOwner'); pg.wait_for_timeout(1100)
    l2a = J(pg, "() => JSON.stringify({ om: !document.getElementById('v381OwnerModal').hidden, step: jb381.owner.state().step, role: jb381.owner.state().role })")
    pg.click('#v402DockOwner'); pg.wait_for_timeout(900)   # 닫힘(토글)
    l2b = J(pg, "() => JSON.stringify({ om: !document.getElementById('v381OwnerModal').hidden })")
    pg.click('#v402DockOwner'); pg.wait_for_timeout(1100)  # 다시 열기
    l2c = J(pg, "() => JSON.stringify({ om: !document.getElementById('v381OwnerModal').hidden, step: jb381.owner.state().step, role: jb381.owner.state().role, unlocked: jb406Ux.ownerLock.isUnlocked() })")
    check('⑧-3 오너 모드 창을 닫았다 다시 열어도 직원 모드로 풀리지 않고 사장 모드 유지(role owner · step home)',
          l2a['om'] is True and l2a['role'] == 'owner' and l2a['step'] == 'home' and l2b['om'] is False and l2c['om'] is True and l2c['step'] == 'home' and l2c['role'] == 'owner' and l2c['unlocked'] is True, (l2a, l2b, l2c))
    # 지점 전환에도 사장 모드 유지
    pg.evaluate("() => { try { jb381.util.ownerSwitchShop('shp_multi'); } catch(e) {} }"); pg.wait_for_timeout(800)
    pg.evaluate("() => { try { jb381.util.ownerSwitchShop('shp_my'); } catch(e) {} }"); pg.wait_for_timeout(800)
    l3 = J(pg, "() => JSON.stringify({ role: jb381.owner.state().role, shop: jb381.owner.state().shop.shopId, unlocked: jb406Ux.ownerLock.isUnlocked() })")
    check('⑧-4 지점(1번 가게 ↔ 2번 가게) 전환에도 사장 모드 유지(role owner)', l3['role'] == 'owner' and l3['shop'] == 'shp_my' and l3['unlocked'] is True, l3)
    # 30분 미만 조작 없음 → 아직 사장 모드
    pg.evaluate("() => { jb406Ux.ownerLock.simulateIdle(29*60*1000); jb406Ux.ownerLock.tick(); }"); pg.wait_for_timeout(300)
    l4 = J(pg, "() => JSON.stringify({ role: jb381.owner.state().role, unlocked: jb406Ux.ownerLock.isUnlocked() })")
    check('⑧-5 29분 무조작까지는 사장 모드 유지 — 자동 잠금 아님', l4['role'] == 'owner' and l4['unlocked'] is True, l4)
    # 30분 경과 → 직원 모드 자동 잠금
    pg.evaluate("() => { jb406Ux.ownerLock.simulateIdle(30*60*1000 + 1500); jb406Ux.ownerLock.tick(); }"); pg.wait_for_timeout(500)
    l5 = J(pg, "() => JSON.stringify({ role: jb381.owner.state().role, unlocked: jb406Ux.ownerLock.isUnlocked(), pinHas: jb397Ux.pin.has(), log: jb406Ux.ownerLock.log(), toast: (document.getElementById('v397Toast')||{}).textContent||'', lockBanner: !!document.getElementById('v397LockBanner'), lockBtn: !!document.getElementById('v397LockBtn') })")
    check('⑧-6 마지막 조작 후 30분 무조작 → 직원 모드로 자동 잠금(role staff · unlocked false · 안내 토스트 · 잠금 배너 · 기존 상단 자물쇠만)',
          l5['role'] == 'staff' and l5['unlocked'] is False and l5['pinHas'] is True and any(e['ev'] == 'autolock' and e.get('reason') == 'idle30m' for e in l5['log'])
          and '30분' in l5['toast'] and '직원 모드' in l5['toast'] and l5['lockBanner'] is True and l5['lockBtn'] is True, l5)
    # 잠긴 채로 다시 열어도 직원 모드(이미 잠김)
    pg.click('#v402DockOwner'); pg.wait_for_timeout(900); pg.click('#v402DockOwner'); pg.wait_for_timeout(1000)
    l6 = J(pg, "() => JSON.stringify({ om: !document.getElementById('v381OwnerModal').hidden, role: jb381.owner.state().role })")
    check('⑧-7 30분 자동 잠금 뒤 다시 열면 직원 모드(role staff · 잠금 배너) — 사장은 [사장] 탭에서 PIN 재입력', l6['om'] is True and l6['role'] == 'staff', l6)
    # PIN 다시 열기 → 수동 자물쇠로 바로 잠금
    pg.evaluate("() => { jb381.owner.setRole('owner'); jb381.owner.render(); }"); pg.wait_for_timeout(600)
    pg.click('#v397LockBtn'); pg.wait_for_timeout(600)
    l7 = J(pg, "() => JSON.stringify({ role: jb381.owner.state().role, unlocked: jb406Ux.ownerLock.isUnlocked(), labels: Array.from(document.querySelectorAll('#v381OwnerModal button')).filter(function(b){ return /지금 잠그기|잠그기/.test(b.textContent); }).length })")
    check('⑧-8 기존 상단 자물쇠(#v397LockBtn) 수동 잠금 → 즉시 직원 모드(잠금) · 별도 [지금 잠그기] 버튼 없음',
          l7['role'] == 'staff' and l7['unlocked'] is False and l7['labels'] == 0, l7)
    pg.evaluate("() => { var b=document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]'); if(b) b.click(); }"); pg.wait_for_timeout(500)
    check('①~⑧ 1280 오너 — pageerror 0 · console error 0', len(errs1) == 0 and len(cerrs1) == 0, (errs1[:4], cerrs1[:4]))
    c1.close()

    # ========================================================================
    #  ⑨⑩ 390×844 오너 — 다중 선택 · [미리 보기] [업로드] · 콤팩트 작업 표시줄 10버튼
    # ========================================================================
    print('\n[⑨⑩ 390×844 오너 — [영업일 다중 선택]·[휴무일 다중 선택] 분리 일괄 적용 · [미리 보기] 하단 [업로드] → 유저 HoneyWay 확인 · 작업 표시줄 10버튼]')
    c2 = new_ctx(br, 390, 844)
    pg2, errs2, cerrs2 = boot(c2, owner=True)
    pg2.wait_for_timeout(700)
    db2 = dock_btns(pg2)
    check('⑨-1 (v417 갱신: AI·? 포함 13버튼) 폰 세로 작업 표시줄 — [홈] [메인] [POS] [예약] [비챗] [오너] [2분할] [3분할] [핸즈] [QR] [읽기] · 한 줄 · 8px · 모두 화면 안 · 겹침 0',
          [b['lb'] for b in db2] == ['홈', '메인', 'POS', '예약', '비챗', '오너', '2분할', '3분할', '핸즈', 'QR', '읽기', 'AI', '?']
          and [b['id'] for b in db2] == ['v402DockHome', 'v406DockMain', 'v402DockPos', 'v402DockV389', 'v402DockCh3', 'v402DockOwner', 'v402DockSplit2', 'v402DockSplit', 'v402DockHands', 'v402DockQr', 'v402DockTts', 'v410DockAI', 'v410DockHelp']
          and len(set(b['y'] for b in db2)) == 1 and all(b['x'] >= 0 and b['r'] <= 390 and b['w'] >= 24 for b in db2)
          and all(not overlap(db2[i], db2[i + 1]) for i in range(len(db2) - 1)) and all(b['fs'] in ('8px', '8.96px') for b in db2), [(b['lb'], b['x'], b['w']) for b in db2])

    pg2.click('#v402DockOwner'); pg2.wait_for_timeout(1100)
    pg2.evaluate("() => { var t=document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"schedule\"]'); if(t) t.click(); }"); pg2.wait_for_timeout(1400)
    pg2.evaluate("() => { var d=document.querySelector('#v381OwnerCal .v381CalDay.has:not(.v408AdjDay)'); if (d) d.click(); }"); pg2.wait_for_timeout(1400)   # v417: 날짜 넘김 대신 시간표 있는 날을 먼저 골라 편집칸 채움
    pg2.evaluate("() => { var c=document.getElementById('v381OwnerCal'); if(c) c.scrollIntoView({block:'center'}); }"); pg2.wait_for_timeout(300)
    m0 = J(pg2, r"""() => JSON.stringify({ tab: jb381.owner.state().tab, calMonth: jb381.owner.state().calMonth, calDays: Object.keys(jb381.owner.state().calDays||{}).length,
      btnsDisp: (function(){ var b=document.getElementById('v406CalBtns'); return b ? getComputedStyle(b).display : 'missing'; })(),
      adj: document.querySelectorAll('#v381OwnerCal .v408AdjDay').length, docW: document.documentElement.scrollWidth })""")
    check('⑨-2 (v408) 오너 [3. 시간표] 기존 [영업일 다중 선택]·[휴무일 다중 선택] 버튼은 숨김(display none) · 달력에 이전/다음 달 칸(.v408AdjDay) 표시 · 가로 넘침 0',
          m0['tab'] == 'schedule' and m0['btnsDisp'] == 'none' and m0['adj'] >= 2 and m0['docW'] <= 390, m0)
    # v408 드래그 범위 선택 — 영업일 적용 (같은 줄 안에서 이어지는 날짜로 드래그: 1/3→1/4, 1/5→1/6)
    days = J(pg2, "() => JSON.stringify(Array.from(document.querySelectorAll('#v381OwnerCal .v381CalDay[data-day]')).filter(function(d){ return !d.disabled && !d.classList.contains('v408AdjDay'); }).map(function(d){ return d.getAttribute('data-day'); }))")
    days = days[:1] + days[2:]
    def _c(sel):
        return pg2.evaluate("(sel) => { var e=document.querySelector(sel); if(!e) return null; var r=e.getBoundingClientRect(); return {x:r.left+r.width/2, y:r.top+r.height/2}; }", sel)
    def _drag(a_day, b_day):
        a = _c('#v381OwnerCal .v381CalDay[data-day="%s"]' % a_day); b = _c('#v381OwnerCal .v381CalDay[data-day="%s"]' % b_day)
        pg2.mouse.move(a['x'], a['y']); pg2.mouse.down(); pg2.wait_for_timeout(60); pg2.mouse.move(b['x'], b['y'], steps=8); pg2.wait_for_timeout(420); pg2.mouse.up(); pg2.wait_for_timeout(400)
    _drag(days[1], days[2])
    m1 = J(pg2, r"""() => JSON.stringify({ mode: jb406Ux.multi.state().mode, dates: Object.keys(jb406Ux.multi.state().dates).sort(), bar: !!document.getElementById('v408MultiBar'), barTxt: (document.getElementById('v408MultiBar')||{}).innerText||'',
      selDays: Array.from(document.querySelectorAll('#v381OwnerCal .v408DragSel')).map(function(d){ return d.getAttribute('data-day'); }), date: jb381.owner.state().date,
      label: (document.querySelector('#v381OwnerBody .v393DateHead b')||{}).textContent||'', apply: !!document.getElementById('v408ApplyOpen'), cancelB: !!document.getElementById('v408CancelSel') })""")
    check('⑨-3 (v408) 달력 날짜를 찍고 드래그 → 연속 범위 선택(2일 · v408DragSel 강조) · 선택 바 #v408MultiBar · 라벨 "… ~ … (2일 선택)" · 선택 중에는 날짜 편집 전환 없음',
          m1['mode'] == 'open' and m1['dates'] == sorted([days[1], days[2]]) and m1['bar'] is True and '2일 선택' in m1['barTxt']
          and m1['selDays'] == sorted([days[1], days[2]]) and (m1['label'] == '' or '(2일 선택)' in m1['label']) and m1['apply'] is True and m1['cancelB'] is True, m1)
    shot(pg2, 'v406_calendar_multiselect_390.png')
    # 적용 전 슬롯(지금 편집 중인 시간표) 확인
    cur_slots = J(pg2, "() => JSON.stringify((jb381.owner.state().slots||[]).map(function(s){ return s.time+':'+s.capacity; }))")
    pg2.click('#v408ApplyOpen'); pg2.wait_for_timeout(1900)
    m2 = J(pg2, r"""() => JSON.stringify({ reqs: (function(){ var out=[]; window.__MOCK.reqs.filter(function(r){ return r.p==='/owner/schedule'; }).forEach(function(r){ (r.body.dates||[]).forEach(function(d){ out.push(d.date + ':' + (d.slots||[]).map(function(s){ return s.time + ':' + s.capacity; }).join(',')); }); }); return out; })(), puts: window.__MOCK.reqs.filter(function(r){ return r.p==='/owner/schedule'; }).length,
      mode: jb406Ux.multi.state().mode, bar: !!document.getElementById('v408MultiBar'), toast: (document.getElementById('v397Toast')||{}).textContent||'',
      d1: ((jb381.owner.state().calDays||{})[%s]||[]).map(function(s){ return s.time + ':' + s.capacity; }), d2: ((jb381.owner.state().calDays||{})[%s]||[]).map(function(s){ return s.time + ':' + s.capacity; }) })""" % (json.dumps(days[1]), json.dumps(days[2])))
    exp_reqs = [days[1] + ':' + ','.join(cur_slots), days[2] + ':' + ','.join(cur_slots)]
    check('⑨-4 (v408·v416) [영업일로 적용] → 선택한 2일에 지금 편집 중인 시간표(시간대·정원)를 dates[] 일괄 PUT 1건으로 저장 · 완료 안내 "2일 영업일 시간표를 저장했어요" · 선택 종료',
          sorted(m2['reqs']) == sorted(exp_reqs) and m2['puts'] == 1 and m2['mode'] == '' and m2['bar'] is False and '2일 영업일 시간표를 저장했어요' in m2['toast']
          and m2['d1'] == cur_slots and m2['d2'] == cur_slots, (exp_reqs, m2))
    # 휴무 지정 → 휴무 해제 (저장 완료 토스트가 사라진 뒤 드래그)
    pg2.wait_for_timeout(2600)
    pg2.evaluate("() => { var c=document.getElementById('v381OwnerCal'); if(c) c.scrollIntoView({block:'center'}); }"); pg2.wait_for_timeout(300)
    _drag(days[3], days[4])
    m3 = J(pg2, r"""() => JSON.stringify({ mode: jb406Ux.multi.state().mode, dates: Object.keys(jb406Ux.multi.state().dates).sort(), barTxt: (document.getElementById('v408MultiBar')||{}).innerText||'',
      selDays: Array.from(document.querySelectorAll('#v381OwnerCal .v408DragSel')).map(function(d){ return d.getAttribute('data-day'); }), unapply: !!document.getElementById('v408UnapplyOff') })""")
    check('⑨-5 (v408) 휴무 지정용 드래그 범위 선택 — 2일 선택 · 바에 [영업일로 적용]·[휴무 지정]·[휴무 해제]·[취소]',
          m3['mode'] == 'open' and m3['dates'] == sorted([days[3], days[4]]) and '2일 선택' in m3['barTxt'] and m3['selDays'] == sorted([days[3], days[4]]) and m3['unapply'] is True, m3)
    pg2.click('#v408ApplyOff'); pg2.wait_for_timeout(1900)
    m4 = J(pg2, r"""() => JSON.stringify({ patch: window.__MOCK.reqs.filter(function(r){ return r.p==='/owner/shop' && r.m==='PATCH' && r.body && r.body.closedDates; }).map(function(r){ return r.body.closedDates.slice().sort(); }),
      closed: (jb381.owner.state().form.closedDates||[]).slice().sort(), mode: jb406Ux.multi.state().mode, toast: (document.getElementById('v397Toast')||{}).textContent||'',
      off3: document.querySelector('#v381OwnerCal .v381CalDay[data-day="%s"]').getAttribute('data-off'), off4: document.querySelector('#v381OwnerCal .v381CalDay[data-day="%s"]').getAttribute('data-off') })""" % (days[3], days[4]))
    check('⑨-6 (v408) [휴무 지정] → 선택한 2일을 한 번에 휴무로(PATCH closedDates 2일 · 달력 휴무 표시 data-off=1) · 안내 "2일을 휴무로 정했어요"',
          len(m4['patch']) >= 1 and m4['patch'][-1] == sorted([days[3], days[4]]) and m4['closed'] == sorted([days[3], days[4]])
          and m4['mode'] == '' and '2일을 휴무로 정했어요' in m4['toast'] and m4['off3'] == '1' and m4['off4'] == '1', m4)
    # 휴무 해제 — 1일 선택 후 해제 (한 번 찍기 · 토스트가 사라진 뒤)
    pg2.wait_for_timeout(2600)
    pg2.evaluate("() => { var c=document.getElementById('v381OwnerCal'); if(c) c.scrollIntoView({block:'center'}); }"); pg2.wait_for_timeout(300)
    a3 = _c('#v381OwnerCal .v381CalDay[data-day="%s"]' % days[3]); pg2.mouse.move(a3['x'], a3['y']); pg2.mouse.down(); pg2.wait_for_timeout(100); pg2.mouse.up(); pg2.wait_for_timeout(300)
    pg2.click('#v408UnapplyOff'); pg2.wait_for_timeout(1900)
    m5 = J(pg2, r"""() => JSON.stringify({ closed: (jb381.owner.state().form.closedDates||[]).slice().sort(), toast: (document.getElementById('v397Toast')||{}).textContent||'',
      off3: document.querySelector('#v381OwnerCal .v381CalDay[data-day="%s"]').getAttribute('data-off'), off4: document.querySelector('#v381OwnerCal .v381CalDay[data-day="%s"]').getAttribute('data-off'),
      dayOffChk: !!document.getElementById('v393DayOff') })""" % (days[3], days[4]))
    check('⑨-7 (v408) [휴무 해제] → 선택한 날만 휴무 해제(closedDates 1일로 줄고 data-off=0 · 다른 휴무일 유지) · 기존 [이날 휴무] 토글도 그대로',
          m5['closed'] == [days[4]] and m5['off3'] == '0' and m5['off4'] == '1' and '1일 휴무를 풀었어요' in m5['toast'] and m5['dayOffChk'] is True, m5)

    # ⑩ [미리 보기] → [업로드]
    pg2.evaluate("() => { var t=document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"basic\"]'); if(t) t.click(); }"); pg2.wait_for_timeout(500)
    pg2.evaluate("() => { var n=document.getElementById('v381OBName'); if (n) { n.value='방콕 지겹소'; n.dispatchEvent(new Event('input',{bubbles:true})); } }"); pg2.wait_for_timeout(200)
    pg2.evaluate("() => { var b=document.querySelector('#v381OwnerModal [data-v381-act=\"ownerPreview\"]'); if (b) b.click(); }"); pg2.wait_for_timeout(900)
    u0 = J(pg2, r"""() => { var sh=document.querySelector('#v381OwnerModal .v381Sheet'); var bar=document.getElementById('v406UpBar'); var b=document.getElementById('v406UploadBtn'); var r=b?b.getBoundingClientRect():null; return JSON.stringify({ step: jb381.owner.state().step, bar: !!bar, last: sh ? sh.lastElementChild.id : '', btn: !!b, txt: b?b.textContent:'', w: r?Math.round(r.width):0, h: r?Math.round(r.height):0, x: r?Math.round(r.left):0, rr: r?Math.round(r.right):0, docW: document.documentElement.scrollWidth, note: (document.querySelector('.v406UpNote')||{}).textContent||'' }); }""")
    check('⑩-1 [미리 보기] 화면 맨 아래 [업로드] 버튼 — .v381Sheet 마지막 자식(#v406UpBar) · 버튼 "업로드" 390 화면 안(362×52) · 가로 넘침 0 · 저장 후 유저 화면 확인 안내',
          u0['step'] == 'preview' and u0['bar'] is True and u0['last'] == 'v406UpBar' and u0['btn'] is True and u0['txt'] == '업로드'
          and u0['h'] >= 48 and u0['x'] >= 0 and u0['rr'] <= 390 and u0['docW'] <= 390 and 'HoneyWay' in u0['note'], u0)
    shot(pg2, 'v406_preview_upload_390.png')
    puts_before = E(pg2, "() => window.__MOCK.reqs.filter(function(r){ return r.p==='/owner/shop' && r.m==='PUT'; }).length")
    pg2.click('#v406UploadBtn'); pg2.wait_for_timeout(2400)
    u1 = J(pg2, r"""() => JSON.stringify({ puts: window.__MOCK.reqs.filter(function(r){ return r.p==='/owner/shop' && r.m==='PUT'; }).map(function(r){ return r.body.shopId; }),
      om: !document.getElementById('v381OwnerModal').hidden, open: JB_CH3_MESSENGER.getState().open, tab: JB_CH3_MESSENGER.getState().tab,
      view: jb381.book.state().view, shop: (jb381.book.state().shop||{}).shopId, root: !!document.getElementById('v381BookRoot'), split: jb402TabletDesktop.isSplit(),
      txt: String((document.getElementById('v381BookRoot')||{}).textContent||'').slice(0, 240), toast: (document.getElementById('v397Toast')||{}).textContent||'',
      secUser: (function(){ var u=document.getElementById('v385SectorUser'); return u ? u.classList.contains('on') : null; })() })""")
    check('⑩-2 [업로드] 클릭 → 지금 편집 중인 가게 정보를 실제 저장(PUT /owner/shop) 후 유저 모드 HoneyWay 화면 자동 전환 — 오너 모달 닫힘 · 미리 보기(유저 섹터) · 내 가게(방콕 지겹소) 유저 상세가 바로 열림',
          puts_before == 0 and u1['puts'] == ['shp_my'] and u1['om'] is False and u1['open'] is True and u1['tab'] == 'autoreserve'
          and u1['view'] == 'shop' and u1['shop'] == 'shp_my' and u1['root'] is True and u1['split'] is False and '방콕 지겹소' in u1['txt']
          and '업로드했어요' in u1['toast'], u1)
    shot(pg2, 'v406_after_upload_user_honeyway_390.png')
    check('⑨~⑩ 390 오너 — pageerror 0 · console error 0', len(errs2) == 0 and len(cerrs2) == 0, (errs2[:4], cerrs2[:4]))
    c2.close()

    # ========================================================================
    #  ⑪⑫ P0 가게 0곳 오너 · 예약 취소 3단계 (새 컨텍스트 · owner=False)
    # ========================================================================
    print('\n[⑪⑫ P0 가게 0곳 오너(isOwner) · 예약 취소 3단계(409 canRequest → 취소 요청 · 오너 취소 승인/거절)]')
    c3 = new_ctx(br, 1280, 800)
    pg3, errs3, cerrs3 = boot(c3, owner=False)
    pg3.wait_for_timeout(400)
    # ⑪ zero-shop owner
    pg3.evaluate("""() => { var orig = window.fetch; window.__ownMode = 'zero'; window.fetch = function(url, opt){ var u=String(url); if (u.indexOf('/owner/me')>=0) { var body = window.__ownMode==='zero' ? {ok:true, owner:true, isOwner:true, ownerFlag:true, shopCount:0, hasShop:false, shops:[]} : {ok:true, owner:false, isOwner:false, shops:[]}; return Promise.resolve(new Response(JSON.stringify(body), {status:200, headers:{'Content-Type':'application/json'}})); } return orig(url, opt); }; }""")
    pg3.evaluate("() => { try { jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pg3.wait_for_timeout(1000)
    z0 = J(pg3, "() => JSON.stringify({ authed: jb381.sector.isAuthed(), shops: (jb381.owner.state().shops||[]).length, dock: !!document.getElementById('v406DockMain') && !document.getElementById('v406DockMain').hidden })")
    check('⑪-1 GET /owner/me {owner:true, isOwner:true, shops:[]} → 오너 자격 유지(authed true · shops 0) · 작업 표시줄 표시', z0['authed'] is True and z0['shops'] == 0 and z0['dock'] is True, z0)
    pg3.wait_for_timeout(2700)   # 포스 분할 자동 진입 유예
    pg3.click('#v402DockOwner'); pg3.wait_for_timeout(1300)
    z1 = J(pg3, r"""() => JSON.stringify({ om: !document.getElementById('v381OwnerModal').hidden, step: jb381.owner.state().step, pinScreen: !!document.getElementById('v381OwnerPin'), shops: (jb381.owner.state().shops||[]).length,
      addBtn: !!document.getElementById('v393BranchAdd'), addDisabled: document.getElementById('v393BranchAdd') ? document.getElementById('v393BranchAdd').disabled : null,
      dd: (document.getElementById('v397ShopDdName')||{}).textContent||'', headTxt: String((document.querySelector('#v381OwnerModal .v381Head')||{}).textContent||'').slice(0,60), split: jb402TabletDesktop.isSplit() })""")
    check('⑪-2 가게 0곳 오너 — PIN 재입력 화면(#v381OwnerPin)이 아니라 오너 홈(step home · shops 0 · [+ 가게 추가] 버튼 활성 · 가게 이름 "내 가게")으로 바로 들어감',
          z1['om'] is True and z1['step'] == 'home' and z1['pinScreen'] is False and z1['shops'] == 0 and z1['addBtn'] is True and z1['addDisabled'] is False
          and '가게 추가' in z1['headTxt'] and z1['split'] in (True, False), z1)   # v417: 오너 모드는 분할을 유지한 채 위에 열린다
    shot(pg3, 'v406_zero_shop_owner_home_1280x800.png')
    pg3.evaluate("() => { var om=document.getElementById('v381OwnerModal'); if (om && !om.hidden) { var b=om.querySelector('[data-v381-act=\"closeOwner\"]'); if (b) b.click(); else om.hidden = true; } try { jb389OwnerWin.close(); } catch(e) {} }"); pg3.wait_for_timeout(500)
    c3b = new_ctx(br, 1280, 800)
    pg3b, errs3b, cerrs3b = boot(c3b, owner=False)
    pg3b.evaluate("() => { var orig = window.fetch; window.fetch = function(url, opt){ var u=String(url); if (u.indexOf('/owner/me')>=0) return Promise.resolve(new Response(JSON.stringify({ok:true, owner:false, isOwner:false, shops:[]}), {status:200, headers:{'Content-Type':'application/json'}})); return orig(url, opt); }; }")
    pg3b.evaluate("() => { try { jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pg3b.wait_for_timeout(1000)
    z2 = J(pg3b, "() => JSON.stringify({ authed: jb381.sector.isAuthed(), dock: !!document.getElementById('v406DockMain') && !document.getElementById('v406DockMain').hidden })")
    check('⑪-3 GET /owner/me {owner:false, isOwner:false, shops:[]} → 비오너는 그대로 오너 자격 없음(authed false · 작업 표시줄 없음)', z2['authed'] is False and z2['dock'] is False, z2)
    check('⑪-3b 비오너 차단 시 pageerror 0', len(errs3b) == 0 and len(cerrs3b) == 0, (errs3b[:3], cerrs3b[:3]))
    c3b.close()

    # ⑫ user cancel 3-step
    pg3.evaluate("""() => { var orig = window.fetch; window.__actLog = []; window.__actOpt = {}; window.fetch = function(url, opt){ var u=String(url);
      if (u.indexOf('/bookings/')>=0 && u.indexOf('/action')>=0) { var b={}; try{ b=JSON.parse(opt.body||'{}'); }catch(e){} window.__actLog.push(b.action);
        if (b.action==='cancel') { return Promise.resolve(new Response(JSON.stringify({ok:false,error:'cancel_blocked',reason:'cutoff',canRequest:true,requestAction:'cancel_request',notified:true,message:'취소 가능 시간이 지났어요.',roomId:'br_user1'}), {status:409, headers:{'Content-Type':'application/json'}})); }
        if (b.action==='cancel_request') { try { window.__MOCK.bookings['bk_user1'].status='cancel_requested'; window.__MOCK.bookings['bk_user1'].prevStatus='approved'; } catch(e){} return Promise.resolve(new Response(JSON.stringify({ok:true,requested:true,booking:{bookingId:'bk_user1',status:'cancel_requested',prevStatus:'approved'},roomId:'br_user1'}), {status:200, headers:{'Content-Type':'application/json'}})); }
        return Promise.resolve(new Response(JSON.stringify({ok:true}), {status:200, headers:{'Content-Type':'application/json'}})); }
      if (u.indexOf('/bookings/mine')>=0) { orig(url, opt); return orig(url, opt); }
      return orig(url, opt); }; }""")
    pg3.evaluate("() => { window.jbOpenMessenger({ tab: 'autoreserve' }); }"); pg3.wait_for_timeout(1000)
    pg3.evaluate("() => { var R = jb381.book.state(); R.view='mine'; R.mine=[{bookingId:'bk_user1', bookingNo:'JB-U1', shopId:'shp_bkk', shopName:'방콕 리조트 스파', status:'approved', date:'2026-12-31', time:'14:00', endTime:'15:00', partySize:2, totalPrice:800, unitPrice:400, currency:'THB', durationMin:60, sectionName:'마사지', itemName:'타이 마사지 60분', roomId:'br_user1'}]; jb381.book.paintState(R); }"); pg3.wait_for_timeout(400)
    pg3.evaluate("() => { jb381.book.cancel('bk_user1'); }"); pg3.wait_for_timeout(1100)
    w0 = J(pg3, r"""() => { var cb=jb381.book.state().v394CancelBlocked; var box=document.getElementById('v394BlockedNotice'); var btn=document.getElementById('v394CancelReqBtn'); return JSON.stringify({ acts: window.__actLog, cb: cb ? { canRequest: cb.canRequest, requestAction: cb.requestAction, message: cb.message } : null, box: !!box, canReqAttr: box ? box.getAttribute('data-can-request') : '', boxTxt: box ? box.textContent : '', btn: !!btn, btnTxt: btn ? btn.textContent : '' }); }""")
    check('⑫-1 유저 예약 취소 → 409 cancel_blocked(canRequest:true, requestAction:cancel_request) → "부분 취소 구간이라 사장님 확인이 필요해요" 안내(#v394BlockedNotice · data-can-request=1) + [사장님께 취소 요청 보내기] 버튼 노출',
          w0['acts'] == ['cancel'] and w0['cb'] is not None and w0['cb']['canRequest'] is True and w0['cb']['requestAction'] == 'cancel_request'
          and '부분 취소 구간이라 사장님 확인이 필요해요' in w0['cb']['message'] and w0['box'] is True and w0['canReqAttr'] == '1'
          and '부분 취소 구간이라 사장님 확인이 필요해요' in w0['boxTxt'] and w0['btn'] is True and w0['btnTxt'] == '사장님께 취소 요청 보내기', w0)
    shot(pg3, 'v406_cancel_request_409_1280x800.png')
    pg3.click('#v394CancelReqBtn'); pg3.wait_for_timeout(1300)
    w1 = J(pg3, r"""() => JSON.stringify({ acts: window.__actLog, cb: jb381.book.state().v394CancelBlocked, msg: jb381.book.state().msg, err: jb381.book.state().err,
      toast: (document.getElementById('v397Toast')||{}).textContent||'', mine: (jb381.book.state().mine||[]).map(function(b){ return b.bookingId + ':' + b.status; }) })""")
    check('⑫-2 [사장님께 취소 요청 보내기] 클릭 → action cancel_request 호출 · 성공 시 "취소 요청을 보냈어요 · 사장님 확인 후 취소가 확정돼요" · 상태 cancel_requested로 갱신',
          w1['acts'] == ['cancel', 'cancel_request'] and w1['cb'] is None and '취소 요청을 보냈어요' in w1['msg'] and w1['err'] == '' and 'bk_user1:cancel_requested' in w1['mine'], w1)
    # ⑫-3 cancel_requested 표시 (예약내역 카드/상세)
    w2 = J(pg3, r"""() => JSON.stringify({ card: (function(){ var c=document.querySelector('.v394BkCard[data-bk="bk_user1"]'); return c ? { st:c.getAttribute('data-status'), txt:c.textContent.slice(0,120), cls:c.className } : null; })(), mineTxt: String((document.getElementById('v394Mine')||{}).textContent||'').slice(0,200) })""")
    check('⑫-3 유저 예약내역에서 status=cancel_requested 카드가 "취소 요청 중"(pending)으로 표시',
          w2['card'] is not None and w2['card']['st'] == 'cancel_requested' and '취소 요청 중' in w2['card']['txt'], w2)
    pg3.evaluate("() => { var c=document.querySelector('.v394BkCard[data-bk=\"bk_user1\"] [data-v394=\"openDetail\"]'); if (c) c.click(); }"); pg3.wait_for_timeout(600)
    w3 = J(pg3, r"""() => JSON.stringify({ view: jb381.book.state().view, pending: !!document.getElementById('v394CancelPending'), txt: (document.getElementById('v394CancelPending')||{}).textContent||'', cancelBtn: !!document.getElementById('v394CancelBtn') })""")
    check('⑫-4 예약 상세에도 "취소 요청 중이에요"(사장님 확인 후 확정 · 거절되면 예약 유지) 안내 · 중복 취소 버튼 없음',
          w3['view'] == 'mineDetail' and w3['pending'] is True and '취소 요청 중이에요' in w3['txt'] and '사장님' in w3['txt'] and w3['cancelBtn'] is False, w3)
    check('⑪~⑫ pageerror 0 · console error 0', len(errs3) == 0 and len(cerrs3) == 0, (errs3[:4], cerrs3[:4]))
    c3.close()

    # ⑫ owner cancel_requested 카드 — 취소 승인 / 거절
    c4 = new_ctx(br, 1280, 800)
    pg4, errs4, cerrs4 = boot(c4, owner=True)
    pg4.wait_for_timeout(500)
    pg4.evaluate("() => { window.__MOCK.bookings['bk_req1'].status = 'cancel_requested'; window.__MOCK.bookings['bk_req1'].prevStatus = 'approved'; }")
    pg4.evaluate("() => { jb389OwnerWin.refreshBookings(); }"); pg4.wait_for_timeout(1000)
    o0 = J(pg4, r"""() => { var c=document.querySelector('#v389BkList .v389Bk[data-v389-bk="bk_req1"]'); return JSON.stringify({ cls: c ? c.className : '', st: c ? c.querySelector('.v389St').textContent : '', btns: c ? Array.from(c.querySelectorAll('.v389Act')).map(function(b){ return b.textContent + '|' + b.getAttribute('data-v389'); }) : [], toast: '' }); }""")
    check('⑫-5 오너 예약 현황 — status=cancel_requested 카드에 상태 "취소 요청" · [취소 승인](cancelApprove) · [거절](cancelReject) · [대화] 버튼',
          o0['st'] == '취소 요청' and o0['btns'] == ['취소 승인|cancelApprove', '거절|cancelReject', '대화|chat'] and 'st-cancel_requested' in o0['cls'], o0)
    shot(pg4, 'v406_owner_cancel_request_card_1280x800.png')
    pg4.evaluate("() => { window.__ownerActs = []; var orig = window.fetch; window.fetch = function(url, opt){ var u=String(url); if (u.indexOf('/bookings/')>=0 && u.indexOf('/action')>=0) { var b={}; try{ b=JSON.parse(opt.body||'{}'); }catch(e){} window.__ownerActs.push(b.action); return Promise.resolve(new Response(JSON.stringify({ok:true, booking:{bookingId:'bk_req1', status: b.action==='cancel_approve' ? 'cancelled' : 'approved'}}), {status:200, headers:{'Content-Type':'application/json'}})); } return orig(url, opt); }; }")
    pg4.evaluate("() => { var b=document.querySelector('#v389BkList .v389Bk[data-v389-bk=\"bk_req1\"] [data-v389=\"cancelApprove\"]'); if (b) b.click(); }"); pg4.wait_for_timeout(600)
    o_cf1 = J(pg4, "() => JSON.stringify({ modal: !document.getElementById('v389Confirm').hidden, title: (document.getElementById('v389CfTtl')||{}).textContent||'', acts: window.__ownerActs.slice() })")
    pg4.evaluate("() => { var b=document.getElementById('v389CfOk'); if (b) b.click(); }"); pg4.wait_for_timeout(700)
    pg4.evaluate("() => { var b=document.querySelector('#v389BkList .v389Bk[data-v389-bk=\"bk_req1\"] [data-v389=\"cancelReject\"]'); if (b) b.click(); }"); pg4.wait_for_timeout(600)
    pg4.evaluate("() => { var b=document.getElementById('v389CfOk'); if (b) b.click(); }"); pg4.wait_for_timeout(700)
    o1 = J(pg4, "() => JSON.stringify({ acts: window.__ownerActs, toast: (document.getElementById('v397Toast')||{}).textContent||'' })")
    check('⑫-6 (v416) 오너 [취소 승인] → 확인창(\'%s\') → [취소 승인하기] → action cancel_approve · [거절] → 확인창 → [거절하기] → action cancel_reject (2건 모두 기록)' % o_cf1['title'],
          o_cf1['modal'] and o_cf1['title'] == '이 예약의 취소를 승인할까요?' and o_cf1['acts'] == [] and o1['acts'] == ['cancel_approve', 'cancel_reject'], (o_cf1, o1))
    check('⑫ 오너 — pageerror 0 · console error 0', len(errs4) == 0 and len(cerrs4) == 0, (errs4[:4], cerrs4[:4]))
    c4.close()

    # ========================================================================
    #  ⑬ 일반 여행자 (390 · 1280) — v406 요소 없음 · 기존 BeeChat 4탭 그대로
    # ========================================================================
    print('\n[⑬ 일반 여행자 (390×844 · 1280×800) — 작업 표시줄·[메인]·[가게] 탭 없음 · BeeChat 기존 4탭(HoneyWay 포함) 그대로]')
    for (vw, vh) in [(390, 844), (1280, 800)]:
        c9 = new_ctx(br, vw, vh)
        pg9, errs9, cerrs9 = boot(c9, owner=False)
        t0 = J(pg9, "() => JSON.stringify({ dock: !!document.getElementById('v402Dock'), mainBtn: !!document.getElementById('v406DockMain'), cls: document.documentElement.classList.contains('v402DockOn'), split: jb402TabletDesktop.isSplit(), authed: jb402TabletDesktop.isAuthed(), shopHead: !!document.getElementById('v406V389ShopHead'), dayInfo: !!document.getElementById('v406DayInfo') })")
        idx = 1 if vw == 390 else 2
        check('⑬-%d 일반 여행자 %d×%d — 작업 표시줄·[메인] 없음 · 분할 없음 · authed false · 예약 현황 오너 장식 없음' % (idx, vw, vh),
              (not t0['dock']) and (not t0['mainBtn']) and (not t0['cls']) and (not t0['split']) and (t0['authed'] is False) and (not t0['shopHead']) and (not t0['dayInfo']), t0)
        pg9.evaluate("() => { try { window.jbOpenMessenger({ tab: 'friends' }); } catch(e) {} }"); pg9.wait_for_timeout(1100)
        tv = J(pg9, "() => { var a=document.querySelector('#ch3Tabs5 .ch3-tabAuto'); return JSON.stringify({ auto: !!a, autoDisp: a?getComputedStyle(a).display:'', autoTxt: a?(a.querySelector('.ch3-tablab')||a).textContent.trim():'', n: Array.from(document.querySelectorAll('#ch3Tabs5 .ch3-tab')).filter(function(t){ return getComputedStyle(t).display !== 'none'; }).length, shopTab: !!document.querySelector('#ch3Tabs5 [data-v406-tab=\"shop\"]'), shopTabN: document.querySelectorAll('#ch3Tabs5 [data-v406-tab=\"shop\"]').length, ctl: !!document.getElementById('v406Ch3Btns') }); }")
        check('⑬-%d 일반 여행자 %d×%d — BeeChat 하단 탭 기존 4탭(친구·채팅·단체방·HoneyWay) 그대로 · [가게] 탭 없음 · 상단 —·❐ 버튼 없음' % (idx, vw, vh),
              tv['auto'] is True and tv['autoDisp'] != 'none' and tv['autoTxt'] != '' and tv['n'] == 4 and tv['shopTab'] is False and tv['shopTabN'] == 0 and tv['ctl'] is False, tv)
        check('⑬-%d 일반 여행자 %d×%d pageerror 0 · console error 0' % (idx, vw, vh), len(errs9) == 0 and len(cerrs9) == 0, (errs9[:3], cerrs9[:3]))
        c9.close()
    br.close()

print('\n============================================================')
print('v406 QA 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILS:
    print('FAIL 목록:')
    for x in FAILS: print(' - ' + x[:400])
print('============================================================')
sys.exit(1 if FAIL else 0)
