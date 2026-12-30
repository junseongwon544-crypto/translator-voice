#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v407 (1.0.207 / 407) QA — PIN 자동 개통 화이트리스트 · 즉시 회원 탈퇴 · 도크 표시 중 중복 2버튼 숨김 · 섹션 사진 [새로 올리기] 수정
  ⓪ 정적 — 버전 1.0.207/407 · 미러 SHA-256 · esprima ES5 · v407 공지 7개 국어 · links/privacy diff 0 · 변경 모듈 범위
  ① 390×844 PIN 화면 — [PIN 발급 · 오너 시작] 버튼(#v407PinAutoBtn) 한 줄 라벨 · 겹침 0 · 캡처 v407_pin_auto_btn_390.png
  ② 390×844 미등록 계정 클릭 → POST /owner/request-pin (Bearer 세션 · 본문 이메일 없음) → "승인 요청이 접수됐어요. 운영자 확인 후 알려 드려요" · PIN 유지
  ③ 1280×800 화이트리스트 승인 → 자동 개통 → 오너 홈(step home · shops 0 · [+ 가게 추가]) 캡처 v407_pin_auto_opened_1280x800.png
  ④ 401 오류 → 안내 문구 · 버튼 복구
  ⑤ 1280×800 하단 도크 표시 중 HoneyWay 홈 #v396OwnerFab([내 가게 관리]·[예약 현황]) display none · 도크 없으면 기존 유지
  ⑥ 1280×800 회원 탈퇴 — window.jb397WithdrawApi → DELETE /ch3/auth/account(Authorization Bearer) → 로컬 세션 정리 · "탈퇴가 완료됐어요" · 로그아웃
  ⑦ 회원 탈퇴 API 실패 → 기존 메일 안내 폴백(세션 유지 · [메일 앱 다시 열기] · 자동 mailto 없음)
  ⑧ 섹션 사진 [새로 올리기] — 실제 파일 선택창 · POST /owner/media(shp_my) · 사진 추가
  ⑨ shopId 폴백 체인(O.form.shopId → O.shop.shopId → O.shopId → O.activeShopId → O.shops[].shopId → __jb406ShopId) · secIdx 보정(data-idx) · 초안은 빈 값
  ⑩ 새 지점 초안(shopId 없음) [새로 올리기] → 가게 자동 저장(PUT createNew) → 새 shopId 로 POST /owner/media → 섹션 사진 추가
Run:  python3 tests/v407_qa_bundle.py
"""
import ast, base64, hashlib, io, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v407-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = '8e818d33bcc64345758f78561b070243f8fb48ff'   # v406 최종(= v407 출발점)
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
print('\n[⓪ 정적 — 버전 1.0.207/407 · 미러 SHA-256 · esprima ES5 · v407 공지 7개 국어 · links/privacy diff 0 · 변경 모듈 범위]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
v397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
v398 = rd(os.path.join(ROOT, 'modules/v398-ux.js'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))
V347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
V407 = rd(os.path.join(ROOT, 'modules/v407-ux.js'))
V406 = rd(os.path.join(ROOT, 'modules/v406-ux.js'))

mod_files = sorted([f for f in os.listdir(os.path.join(ROOT, 'modules')) if f.endswith('.js')])
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
if sha(os.path.join(ROOT, 'privacy.html')) != sha(os.path.join(ASSETS, 'privacy.html')): mism.append('privacy.html')
for f in mod_files:
    if not os.path.exists(os.path.join(ASSETS, 'modules', f)) or sha(os.path.join(ROOT, 'modules', f)) != sha(os.path.join(ASSETS, 'modules', f)): mism.append(f)
for f in ('manifest.json', 'icon-192.png', 'icon-512.png'):
    if not os.path.exists(os.path.join(ROOT, f)) or not os.path.exists(os.path.join(ASSETS, f)) or sha(os.path.join(ROOT, f)) != sha(os.path.join(ASSETS, f)): mism.append(f)
check('⓪-1 루트↔assets 미러 SHA-256 100%% 일치 — index.html + privacy.html + modules/*.js %d개 + manifest.json + icon-192/512 · 불일치 %s' % (len(mod_files), mism[:4]),
      not mism and 'v407-ux.js' in mod_files, mism[:6])

import esprima
bad_es = []
for f in mod_files:
    try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
    except Exception as e: bad_es.append('%s:%s' % (f, str(e)[:80]))
check('⓪-2 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v407-ux.js 포함)' % len(mod_files), not bad_es, bad_es[:3])

check('⓪-3 build.gradle.kts versionCode 407 · versionName "1.0.207"',
      re.search(r'versionCode\s*=\s*407\b', gradle) is not None and 'versionName = "1.0.207"' in gradle)
try:
    prev_idx_bytes = int(subprocess.run(['git', '-C', ROOT, 'cat-file', '-s', BASE_SHA + ':index.html'], capture_output=True, text=True, timeout=20).stdout.strip())
except Exception:
    prev_idx_bytes = -1
check('⓪-4 index.html 1.0.207 — 푸터 2곳 · V265_VERSION 207/407 · ver 폴백 207 · 1.0.206 0회 · 크기 변화 0 B (v406 그대로 %d B · 이전 %d B) · ≤ 4,300,000 B' % (idx_bytes, prev_idx_bytes),
      html.count('June bee Version 1.0.207') == 2 and "var V265_VERSION = '1.0.' + '207', V265_VERSION_CODE = 407;" in html
      and "if(!ver) ver = '1.0.' + '207';" in html and '1.0.206' not in html
      and idx_bytes == prev_idx_bytes and idx_bytes <= 4300000)
check('⓪-5 v160 1.0.207 (7) · v349 1.0.207 (7) · v342 1.0.207/407 · v397 fallback 1.0.207',
      v160.count('June bee Version 1.0.207') == 7 and v349.count('June bee Version 1.0.207') == 7
      and "var VERSION = '1.0.207', VERSION_CODE = 407;" in v342 and "return '1.0.207'; }" in v397)

EMOJI = re.compile('[\\U0001F000-\\U0001FAFF\\u2600-\\u26FF\\u2700-\\u27BF\\uFE0F\\u200D]')
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\s*\n", notices, re.S)
ttls = [('ko', 'June bee v407 업데이트'), ('en', 'June bee v407 Update'), ('ja', 'June bee v407 アップデート'),
        ('zh', 'June bee v407 更新'), ('th', 'June bee v407 อัปเดต'), ('vi', 'June bee v407 cập nhật'), ('es', 'June bee v407 actualización')]
ok_n = True; det_n = []; nb_ko = ''
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S)
    if not mm: ok_n = False; det_n.append(lg + ':missing'); continue
    v = mm.group(1); head = v.split('</div>', 1)[0]
    if not v.startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'): ok_n = False; det_n.append(lg + ':title')
    if EMOJI.search(head): ok_n = False; det_n.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok_n = False; det_n.append(lg + ':hangul')
    if not v.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v406'): ok_n = False; det_n.append(lg + ':2nd')
    if lg == 'ko': nb_ko = v.split('</div>', 1)[0] + '</div>'
check('⓪-6 notices.js 최상단 v407 공지 7개 국어 · 이모지 0 · 비한국어 한글 0 · 바로 아래 v406 카드', ok_n, det_n[:5])
check('⓪-7 v407 공지 핵심 항목 (한국어) — PIN 발급 · 오너 시작 · 화이트리스트 · 승인 요청 · 회원 탈퇴 · 로그아웃 · 작업 표시줄 · 내 가게 관리 · 예약 현황 · 섹션 사진 · 새로 올리기 · 새 지점',
      all(x in nb_ko for x in ['PIN 발급', '오너 시작', '화이트리스트', '승인 요청', '회원 탈퇴', '로그아웃', '작업 표시줄', '내 가게 관리', '예약 현황', '섹션 사진', '새로 올리기', '새 지점']))

def _git(*args):
    return subprocess.run(['git', '-C', ROOT] + list(args), capture_output=True, text=True, timeout=30).stdout.strip()
d_lp = _git('diff', '--numstat', BASE_SHA, '--', 'links.html', 'privacy.html')
check('⓪-8 links.html · privacy.html 무변경 (기준 %s)' % BASE_SHA[:8], d_lp == '', d_lp[:200])

check('⓪-9 v407-ux.js 정적 표식 — jb407Ux · [PIN 발급 · 오너 시작] · #v407PinAutoBtn · /owner/request-pin · jb397WithdrawApi · /ch3/auth/account · 운영자 확인 후 알려 드려요 · html.v402DockOn #v396OwnerFab display none · v347 로더 등록',
      len(V407) > 8000 and all(x in V407 for x in ['window.jb407Ux', 'PIN 발급 · 오너 시작', 'v407PinAutoBtn', 'v407PinAutoHint', '/owner/request-pin',
                                                   'window.jb397WithdrawApi = withdrawApi', '/ch3/auth/account', '승인 요청이 접수됐어요. 운영자 확인 후 알려 드려요',
                                                   "html.v402DockOn #v396OwnerFab{display:none !important}", 'function clearLocalSession', 'jb367Auth',
                                                   'j381.owner', 'owner.open', 'function withdrawApi'])
      and "files = ['v402-tablet-desktop.js', 'v405-ux.js', 'v406-ux.js', 'v407-ux.js']" in V347
      and os.path.exists(os.path.join(ASSETS, 'modules', 'v407-ux.js')))
check('⓪-10 v398-ux.js 수정 표식 — ownerShopIdNow 폴백 체인(O.form.shopId · O.shop.shopId · O.shopId · O.activeShopId · O.shops[].shopId · __jb406ShopId · jb406Ux) · saveAll 자동 저장 · curOwnerSec data-idx 보정 · 초안(draft)은 빈 값',
      all(x in v398 for x in ['function ownerShopIdNow', 'clean(f.shopId)', 'clean(O.shop && O.shop.shopId)', 'clean(O.shopId)', 'clean(O.activeShopId)',
                              'O.shops[i] && O.shops[i].shopId', 'clean(window.__jb406ShopId)', 'u.currentShop()', 'st.lastShopId',
                              'var isDraft = !!(f._draftId', 'j0.owner.saveAll(', 'uploadSectionFiles(list, true)',
                              "el('v398SecExtra')", 'data-idx', 'getAttribute(\'data-idx\')', 'O.secIdx = 0; return ss[0] || null;',
                              'curOwnerSec: curOwnerSec, ownerShopIdNow: ownerShopIdNow, uploadSectionFiles: uploadSectionFiles']))
check('⓪-11 v397-ux.js 회원 탈퇴 · v407 훅 연결 — WD.step === 4 · 탈퇴가 완료됐어요 · 로그아웃되었어요 · openWithdrawMailto · 메일 앱 다시 열기(openWithdrawMailto) · v407-ux 로더 뒤에 v406 무수정',
      all(x in v397 for x in ['WD.step === 4', '탈퇴가 완료됐어요', '로그아웃되었어요', 'function openWithdrawMailto', 'window.jb397WithdrawApi',
                              "openWithdrawMailto(); toast('탈퇴 요청 메일을 열었어요", 'window.jb397WithdrawApi(function (ok) {'])
      and 'var VERSION = 406;' in V406)
chg = _git('diff', '--name-only', BASE_SHA, '--', 'modules/')
chg_set = set([x for x in chg.splitlines() if x.strip()])
expect_chg = {'modules/v160-i18n.js', 'modules/v349-fixes.js', 'modules/v342-beechat-error-report.js', 'modules/v397-ux.js', 'modules/v398-ux.js', 'modules/v347-gems.js', 'modules/notices.js'}
check('⓪-12 변경 모듈 범위 — v407-ux.js 신규 + %s 만 변경(그 외 모듈 무변경)' % sorted(x.split('/')[-1] for x in expect_chg),
      expect_chg.issubset(chg_set) and (chg_set - expect_chg) <= {'modules/v407-ux.js'} and 'modules/v406-ux.js' not in chg_set and 'modules/v381-booking.js' not in chg_set, sorted(chg_set))

# ============================================================================
#  공통 헬퍼
# ============================================================================
def J(pg, js, arg=None):
    return json.loads(pg.evaluate(js, arg) if arg is not None else pg.evaluate(js))
def E(pg, js, arg=None):
    return pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)
def rect(pg, sel):
    return pg.evaluate(r"""(sel) => { var e = document.querySelector(sel); if (!e) return null; var cs = getComputedStyle(e); if (e.hidden || cs.display === 'none' || cs.visibility === 'hidden') return null; var r = e.getBoundingClientRect(); if (r.width <= 0 || r.height <= 0) return null; return { x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), r: Math.round(r.right), b: Math.round(r.bottom) }; }""", sel)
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

PIN_WRAP = r"""() => {
  window.__v407 = { mode: 'pending', reqs: [], me: 0 };
  var orig = window.fetch;
  window.fetch = function (url, opt) {
    var u = String(url); var m = ((opt && opt.method) || 'GET').toUpperCase();
    var H = { 'Content-Type': 'application/json' };
    if (u.indexOf('/owner/request-pin') >= 0) {
      var h = (opt && opt.headers) || {};
      window.__v407.reqs.push({ m: m, u: u, auth: String(h.Authorization || h.authorization || ''), body: String((opt && opt.body) || ''), apptok: String(h['X-JB-App-Token'] || h['x-jb-app-token'] || '') });
      if (window.__v407.mode === 'error401') return Promise.resolve(new Response(JSON.stringify({ ok:false, error:'unauthorized' }), { status:401, headers:H }));
      if (window.__v407.mode === 'pending') return Promise.resolve(new Response(JSON.stringify({ ok:true, approved:false, pending:true, auto:false, owner:false, isOwner:false, message:'운영자 승인 대기 중이에요' }), { status:200, headers:H }));
      window.__v407.mode = 'approved';
      return Promise.resolve(new Response(JSON.stringify({ ok:true, approved:true, auto:true, owner:true, isOwner:true, ownerFlag:true, message:'화이트리스트 계정이에요 · 오너 모드가 바로 열려요' }), { status:200, headers:H }));
    }
    if (u.indexOf('/owner/me') >= 0) {
      window.__v407.me++;
      if (window.__v407.mode === 'approved') return Promise.resolve(new Response(JSON.stringify({ ok:true, owner:true, isOwner:true, ownerFlag:true, shopCount:0, hasShop:false, shops:[] }), { status:200, headers:H }));
      return Promise.resolve(new Response(JSON.stringify({ ok:true, owner:false, isOwner:false, ownerFlag:false, shopCount:0, hasShop:false, shops:[] }), { status:200, headers:H }));
    }
    return orig(url, opt);
  };
}"""

_WD_JS_ADD = r"""() => {
  window.__wd = { calls: [], mode: 'ok' };
  var orig = window.fetch;
  window.fetch = function (url, opt) {
    var u = String(url); var m = ((opt && opt.method) || 'GET').toUpperCase();
    if (u.indexOf('/ch3/auth/account') >= 0) {
      var h = (opt && opt.headers) || {};
      window.__wd.calls.push({ m: m, u: u, auth: String(h.Authorization || h.authorization || ''), apptok: String(h['X-JB-App-Token'] || h['x-jb-app-token'] || '') });
      if (window.__wd.mode === 'fail') return Promise.resolve(new Response(JSON.stringify({ ok:false, error:'server_error' }), { status:500, headers:{'Content-Type':'application/json'} }));
      return Promise.resolve(new Response(JSON.stringify({ ok:true, deleted:true, acctId:'ac_me' }), { status:200, headers:{'Content-Type':'application/json'} }));
    }
    return orig(url, opt);
  };
}"""

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  ① 390×844 PIN 화면 — [PIN 발급 · 오너 시작] 버튼
    # ========================================================================
    print('\n[① 390×844 PIN 화면 — [PIN 발급 · 오너 시작] 버튼 · 한 줄 라벨 · 겹침 0]')
    c1 = new_ctx(br, 390, 844)
    pg1, errs1, cerrs1 = boot(c1, owner=False)
    pg1.evaluate(PIN_WRAP)
    pg1.evaluate("() => { jb381.owner.open(); }"); pg1.wait_for_timeout(1300)
    a0 = J(pg1, r"""() => { var b = document.getElementById('v407PinAutoBtn'); var g = document.getElementById('v381OwnerPinGo'); var h = document.getElementById('v407PinAutoHint'); var om = document.getElementById('v381OwnerModal'); var cs = b ? getComputedStyle(b) : null; var r = b ? b.getBoundingClientRect() : null;
      return JSON.stringify({ pin: !!document.getElementById('v381OwnerPin'), btn: !!b, txt: b ? b.textContent : '', w: r ? Math.round(r.width) : 0, h: r ? Math.round(r.height) : 0, x: r ? Math.round(r.left) : 0, rr: r ? Math.round(r.right) : 0, y: r ? Math.round(r.top) : 0, bb: r ? Math.round(r.bottom) : 0,
        lh: cs ? Math.round(parseFloat(cs.lineHeight) || 0) : 0, fs: cs ? parseFloat(cs.fontSize) : 0, va: cs ? cs.whiteSpace : '', hint: !!h, hintTxt: h ? h.textContent : '', omOpen: !!om && !om.hidden, step: jb381.owner.state().step }); }""")
    g0 = rect(pg1, '#v381OwnerPinGo')
    b0 = rect(pg1, '#v407PinAutoBtn')
    check('①-1 PIN 화면(#v381OwnerPin)에 [PIN 발급 · 오너 시작] 버튼(#v407PinAutoBtn) 주입 — 라벨 정확히 "PIN 발급 · 오너 시작" · 390 안에 들어옴 · 높이 48px 이상',
          a0['pin'] and a0['btn'] and a0['txt'] == 'PIN 발급 · 오너 시작' and a0['h'] >= 48 and a0['x'] >= 0 and a0['rr'] <= 390 and b0 is not None, a0)
    check('①-2 한 줄 라벨(white-space nowrap · 줄바꿈 없음) · [오너 모드 시작](#v381OwnerPinGo) 바로 아래 · 두 버튼 겹침 0 · 안내 자리(#v407PinAutoHint)',
          a0['va'] == 'nowrap' and a0['h'] <= 64 and g0 is not None and b0 is not None and (not overlap(g0, b0)) and b0['y'] >= g0['b'] and a0['hint'] and a0['omOpen'] and a0['step'] == 'pin', (a0, g0, b0))
    shot(pg1, 'v407_pin_auto_btn_390.png')

    # ========================================================================
    #  ② 390 미등록 계정 클릭 → 대기 요청
    # ========================================================================
    print('\n[② 390 미등록 계정 [PIN 발급 · 오너 시작] → POST /owner/request-pin → 운영자 승인 대기 안내]')
    pg1.click('#v407PinAutoBtn'); pg1.wait_for_timeout(1200)
    b0r = J(pg1, r"""() => { var rq = window.__v407.reqs.slice(); var b = document.getElementById('v407PinAutoBtn'); var h = document.getElementById('v407PinAutoHint'); return JSON.stringify({ n: rq.length, r: rq[0] || null, hint: h ? h.textContent : '', hintCls: h ? h.className : '', btnTxt: b ? b.textContent : '', disabled: b ? b.disabled : null, last: window.jb407Ux.state().lastResult, step: jb381.owner.state().step, pin: !!document.getElementById('v381OwnerPin'), authed: jb381.sector.isAuthed() }); }""")
    rr = b0r['r'] or {}
    check('②-1 클릭 → POST …/owner/request-pin · Authorization Bearer sess_… · X-JB-App-Token · 본문 {} (이메일 없음)',
          b0r['n'] == 1 and rr.get('m') == 'POST' and rr.get('u', '').endswith('/owner/request-pin') and rr.get('auth', '').startswith('Bearer sess_') and len(rr.get('apptok', '')) >= 8 and rr.get('body') == '{}', b0r)
    check('②-2 미등록(pending:true) → "승인 요청이 접수됐어요. 운영자 확인 후 알려 드려요" 안내 · 버튼 복구("PIN 발급 · 오너 시작") · PIN 화면 유지(오너 모드 안 열림)',
          b0r['hint'] == '승인 요청이 접수됐어요. 운영자 확인 후 알려 드려요' and 'err' not in b0r['hintCls'] and b0r['btnTxt'] == 'PIN 발급 · 오너 시작' and b0r['disabled'] is False
          and b0r['last'] and b0r['last']['pending'] is True and b0r['last']['approved'] is False and b0r['step'] == 'pin' and b0r['pin'] and (b0r['authed'] is False), b0r)

    # 401 오류 안내
    pg1.evaluate("() => { window.__v407.mode = 'error401'; window.__v407.reqs = []; }")
    pg1.click('#v407PinAutoBtn'); pg1.wait_for_timeout(900)
    e1 = J(pg1, r"""() => { var b = document.getElementById('v407PinAutoBtn'); var h = document.getElementById('v407PinAutoHint'); return JSON.stringify({ hint: h ? h.textContent : '', cls: h ? h.className : '', btnTxt: b ? b.textContent : '', disabled: b ? b.disabled : null, last: window.jb407Ux.state().lastResult }); }""")
    check('②-3 401 unauthorized → "BeeChat 로그인이 필요해요"(err 표시) · 버튼 복구 · PIN 화면 유지', e1['hint'] == 'BeeChat 로그인이 필요해요' and 'err' in e1['cls'] and e1['disabled'] is False and e1['btnTxt'] == 'PIN 발급 · 오너 시작' and e1['last'] and e1['last'].get('error') == 'unauthorized', e1)
    check('②-4 PIN 흐름 중 pageerror 0', len(errs1) == 0, errs1[:3])
    c1.close()

    # ========================================================================
    #  ③ 1280×800 화이트리스트 승인 → 자동 개통 → 오너 홈
    # ========================================================================
    print('\n[③ 1280×800 화이트리스트 승인 → 1초 자동 개통 → 오너 홈(step home · shops 0 · [+ 가게 추가])]')
    c2 = new_ctx(br, 1280, 800)
    pg2, errs2, cerrs2 = boot(c2, owner=False)
    pg2.evaluate(PIN_WRAP)
    pg2.wait_for_timeout(500)
    # 화면: 도크 없음(비오너) → 오너 모드 열기(PIN)
    pg2.evaluate("() => { jb381.owner.open(); }"); pg2.wait_for_timeout(1300)
    p0 = J(pg2, "() => JSON.stringify({ pin: !!document.getElementById('v381OwnerPin'), btn: !!document.getElementById('v407PinAutoBtn'), txt: (document.getElementById('v407PinAutoBtn')||{}).textContent||'', step: jb381.owner.state().step })")
    check('③-1 1280×800 PIN 화면에 [PIN 발급 · 오너 시작] 버튼 존재 · step pin', p0['pin'] and p0['btn'] and p0['txt'] == 'PIN 발급 · 오너 시작' and p0['step'] == 'pin', p0)
    # 승인 모드로 전환 후 클릭 → 자동 개통
    pg2.evaluate("() => { window.__v407.mode = 'approve'; }")
    pg2.click('#v407PinAutoBtn'); pg2.wait_for_timeout(2200)
    p1 = J(pg2, r"""() => { var om = document.getElementById('v381OwnerModal'); var rq = window.__v407.reqs.slice(); var O = jb381.owner.state();
      return JSON.stringify({ omOpen: !!om && !om.hidden, step: O.step, shops: (O.shops || []).length, pin: !!document.getElementById('v381OwnerPin'), pinBtn: !!document.getElementById('v407PinAutoBtn'),
        addBtn: !!document.getElementById('v393BranchAdd'), addDisabled: document.getElementById('v393BranchAdd') ? document.getElementById('v393BranchAdd').disabled : null,
        head: String((om ? om.innerText : '')).slice(0, 160), reqN: rq.length, me: window.__v407.me, last: window.jb407Ux.state().lastResult, authed: jb381.sector.isAuthed() }); }""")
    check('③-2 승인 클릭 → POST /owner/request-pin(approved·auto) → jb381.owner.open() 이 GET /owner/me(isOwner) 재확인 → PIN 화면 사라지고 오너 홈(step home · shops 0 · [+ 가게 추가] 활성 · 포스 모드라 모달은 접힘)',
          p1['reqN'] == 1 and p1['last'] and p1['last']['approved'] is True and p1['step'] == 'home' and p1['shops'] == 0 and p1['pin'] is False and p1['pinBtn'] is False
          and p1['addBtn'] is True and p1['addDisabled'] is False and p1['me'] >= 2 and p1['authed'] is True and '가게 추가' in p1['head'], p1)
    shot(pg2, 'v407_pin_auto_opened_1280x800.png')
    check('③-3 승인 뒤 [PIN 발급 · 오너 시작] 버튼 제거(PIN 화면 아님) · pageerror 0', p1['pinBtn'] is False and len(errs2) == 0, (errs2[:3], p1))

    # ========================================================================
    #  ⑤ 하단 도크 표시 중 HoneyWay 중복 2버튼(#v396OwnerFab) 숨김
    # ========================================================================
    print('\n[⑤ 1280×800 — 하단 작업 표시줄 표시 중 HoneyWay 홈 [내 가게 관리]·[예약 현황](#v396OwnerFab) 숨김 · 도크 없으면 기존 유지]')
    pg2.evaluate("() => { try { jb381.owner.open('shp_my'); } catch(e) {} }")
    # ③ 의 승인 상태(owner:true,isOwner:true,shops:[]) 에서는 가게가 없어 HoneyWay 홈이 비므로, 이 시나리오는 별도 오너 페이지에서
    c3 = new_ctx(br, 1280, 800)
    pg3, errs3, cerrs3 = boot(c3, owner=True)
    pg3.wait_for_timeout(800)
    d0 = J(pg3, "() => JSON.stringify({ dockOn: document.documentElement.classList.contains('v402DockOn'), dock: !!document.getElementById('v402Dock') && !document.getElementById('v402Dock').hidden })")
    check('⑤-1 오너/포스 모드 1280×800 — html.v402DockOn · 하단 작업 표시줄 표시', d0['dockOn'] is True and d0['dock'] is True, d0)
    pg3.click('#v406DockMain'); pg3.wait_for_timeout(1500)
    f0 = J(pg3, r"""() => { var f = document.getElementById('v396OwnerFab'); var cs = f ? getComputedStyle(f) : null; var r = f ? f.getBoundingClientRect() : null;
      return JSON.stringify({ view: jb381.book.state().view, fab: !!f, disp: cs ? cs.display : 'missing', w: r ? Math.round(r.width) : 0, dockOn: document.documentElement.classList.contains('v402DockOn'),
        btnManage: !!document.getElementById('v396HomeManageBtn'), btnWin: !!document.getElementById('v396HomeWinBtn'), dockOwner: !!document.getElementById('v402DockOwner'), dockV389: !!document.getElementById('v402DockV389') }); }""")
    check('⑤-2 HoneyWay 홈(사용자 화면)에 #v396OwnerFab 존재([내 가게 관리]·[예약 현황]) — 하단 도크(v402DockOn) 표시 중이라 display:none 으로 숨김',
          f0['view'] == 'shops' and f0['fab'] is True and f0['disp'] == 'none' and f0['btnManage'] and f0['btnWin'] and f0['dockOwner'] and f0['dockV389'] and f0['dockOn'] is True, f0)
    shot(pg3, 'v407_dock_hide_fab_1280x800.png')
    # 도크가 없는 상태(일반 화면)에서는 기존 동작 유지 — v402DockOn 클래스를 같은 순간에 뗐다 붙여 규칙 적용 범위를 확인(주기 tick 이 다시 붙기 전 동기 평가)
    f1 = J(pg3, r"""() => { var de = document.documentElement; var f = document.getElementById('v396OwnerFab'); if (!f) return JSON.stringify({ disp: 'missing' });
      de.classList.remove('v402DockOn'); var dOff = getComputedStyle(f).display; de.classList.add('v402DockOn'); var dOn = getComputedStyle(f).display;
      var css = (document.getElementById('v407Css') || {}).textContent || ''; return JSON.stringify({ off: dOff, on: dOn, rule: css.indexOf('html.v402DockOn #v396OwnerFab{display:none !important}') >= 0 }); }""")
    check('⑤-3 도크가 없는 화면(v402DockOn 없음)에서는 #v396OwnerFab 기존처럼 보임 · 도크가 뜨면 display:none — 규칙은 html.v402DockOn 일 때만(#v407Css)',
          f1['off'] != 'none' and f1['off'] != 'missing' and f1['on'] == 'none' and f1['rule'] is True, f1)

    # ========================================================================
    #  ⑥ 회원 탈퇴 API 성공 → 로컬 세션 정리 · 완료 안내
    # ========================================================================
    print('\n[⑥ 1280×800 회원 탈퇴 — window.jb397WithdrawApi → DELETE /ch3/auth/account → 로컬 세션 정리 · "탈퇴가 완료됐어요"]')
    pg3.evaluate(_WD_JS_ADD)
    pg3.wait_for_timeout(500)
    w_pre = J(pg3, "() => JSON.stringify({ btn: !!document.getElementById('v397WithdrawBtn'), sess: String(localStorage.getItem('jb_ch3_session')||''), hook: typeof window.jb397WithdrawApi })")
    check('⑥-1 설정 회원 탈퇴 버튼(#v397WithdrawBtn) · 훅 window.jb397WithdrawApi 함수 · 세션 있음', w_pre['btn'] is True and w_pre['hook'] == 'function' and w_pre['sess'].startswith('sess_'), w_pre)
    pg3.evaluate("() => { document.getElementById('v397WithdrawBtn').click(); }"); pg3.wait_for_timeout(350)
    pg3.evaluate("() => { document.getElementById('v397WdNext').click(); }"); pg3.wait_for_timeout(350)
    w2 = J(pg3, "() => { var m = document.getElementById('v397WithdrawModal'); return JSON.stringify({ txt: m ? m.innerText : '', go: !!document.getElementById('v397WdGo') }); }")
    pg3.evaluate("() => { document.getElementById('v397WdGo').click(); }"); pg3.wait_for_timeout(1200)
    w3 = J(pg3, r"""() => { var m = document.getElementById('v397WithdrawModal'); var c = window.__wd.calls.slice(); return JSON.stringify({ n: c.length, c: c[0] || null, txt: m ? m.innerText : '', toast: (document.getElementById('v397Toast')||{}).textContent||'', sess: String(localStorage.getItem('jb_ch3_session')||''), at: String(localStorage.getItem('jb_ch3_session_at')||''), email: String(localStorage.getItem('jb_ch3_session_email')||''), winSess: String(window.JB_CH3_SESSION||''), inapp: (function(){ try { return jb367Auth.isLoggedIn(); } catch(e) { return null; } })(), openMail: !!document.getElementById('v397WdOpenMail') }); }""")
    cc = w3['c'] or {}
    check('⑥-2 2단계 [탈퇴 요청 보내기] → DELETE …/ch3/auth/account · Authorization Bearer sess_… · X-JB-App-Token 1회 호출',
          w3['n'] == 1 and cc.get('m') == 'DELETE' and cc.get('u', '').endswith('/ch3/auth/account') and cc.get('auth', '').startswith('Bearer sess_') and len(cc.get('apptok', '')) >= 8, w3)
    check('⑥-3 성공 → 모달 "탈퇴가 완료됐어요" · "로그아웃되었어요" · 토스트 · [메일 앱 다시 열기] 없음',
          '탈퇴가 완료됐어요' in w3['txt'] and '로그아웃되었어요' in w3['txt'] and '탈퇴가 완료됐어요' in w3['toast'] and w3['openMail'] is False, w3)
    check('⑥-4 로컬 토큰/세션 정리 — localStorage jb_ch3_session·_at·_email 비움 · window.JB_CH3_SESSION 빈 값 · jb367Auth.isLoggedIn() false',
          w3['sess'] == '' and w3['at'] == '' and w3['email'] == '' and w3['winSess'] == '' and w3['inapp'] is False, w3)
    shot(pg3, 'v407_withdraw_done_1280x800.png')

    # ========================================================================
    #  ⑦ 회원 탈퇴 API 실패 → 메일 안내 폴백 · 세션 유지
    # ========================================================================
    print('\n[⑦ 회원 탈퇴 API 실패(500) → 기존 메일 안내 폴백 · 세션 유지 · 자동 mailto 없음]')
    c4 = new_ctx(br, 1280, 800)
    pg4, errs4, cerrs4 = boot(c4, owner=True)
    pg4.evaluate(_WD_JS_ADD)
    pg4.evaluate("() => { window.__wd.mode = 'fail'; window.__opened = []; }")
    pg4.wait_for_timeout(400)
    pg4.evaluate("() => { document.getElementById('v397WithdrawBtn').click(); }"); pg4.wait_for_timeout(300)
    pg4.evaluate("() => { document.getElementById('v397WdNext').click(); }"); pg4.wait_for_timeout(300)
    pg4.evaluate("() => { document.getElementById('v397WdGo').click(); }"); pg4.wait_for_timeout(1000)
    w4 = J(pg4, r"""() => { var m = document.getElementById('v397WithdrawModal'); return JSON.stringify({ n: window.__wd.calls.length, txt: m ? m.innerText : '', opened: (window.__opened||[]).slice(), openMail: !!document.getElementById('v397WdOpenMail'), sess: String(localStorage.getItem('jb_ch3_session')||'') }); }""")
    check('⑦-1 API 500 실패 → "탈퇴 요청을 보내지 못했어요" + junbeesupport@gmail.com 안내 · [메일 앱 다시 열기](#v397WdOpenMail) · 자동 mailto 없음 · 세션 유지',
          w4['n'] == 1 and '탈퇴 요청을 보내지 못했어요' in w4['txt'] and 'junbeesupport@gmail.com' in w4['txt'] and w4['openMail'] is True and len(w4['opened']) == 0 and w4['sess'].startswith('sess_'), w4)
    pg4.evaluate("() => { window.__opened = []; document.getElementById('v397WdOpenMail').click(); }"); pg4.wait_for_timeout(450)
    w5 = J(pg4, "() => JSON.stringify({ opened: (window.__opened||[]).slice() })")
    check('⑦-2 [메일 앱 다시 열기] → mailto:junbeesupport@gmail.com?subject=… 폴백 동작(세션 유지)', len(w5['opened']) >= 1 and w5['opened'][0].startswith('mailto:junbeesupport@gmail.com?subject='), w5)
    pg4.evaluate("() => { var m=document.getElementById('v397WithdrawModal'); if (m) m.hidden = true; var s=document.getElementById('setModal'); if (s) s.hidden = true; }")
    c4.close()

    # ========================================================================
    #  ⑧⑨ 기존 가게 섹션 — [새로 올리기] 파일 선택창 → POST /owner/media · 폴백 체인 · secIdx 보정
    # ========================================================================
    print('\n[⑧⑨ 1280×800 기존 가게 — [새로 올리기] 파일 선택창 → POST /owner/media(shp_my) · shopId 폴백 체인 · secIdx data-idx 보정]')
    c6 = new_ctx(br, 1280, 800)
    pg3, errs6, cerrs6 = boot(c6, owner=True)
    pg3.wait_for_timeout(2400)
    pg3.click('#v402DockOwner'); pg3.wait_for_timeout(1400)
    pg3.evaluate("() => { var t = document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"sections\"]'); if (t) t.click(); }"); pg3.wait_for_timeout(900)
    s0 = J(pg3, r"""() => { var O = jb381.owner.state(); var sec = O.form && O.form.sections && O.form.sections[0]; return JSON.stringify({ step: O.step, tab: O.tab, secIdx: O.secIdx, secName: sec ? sec.name : '', shopId: O.form ? String(O.form.shopId || '') : '',
      upBtn: !!document.getElementById('v398SecPhotoUpload'), fileInput: !!document.getElementById('v398SecPhotoFile'), before: sec && sec.photos ? sec.photos.length : 0 }); }""")
    check('⑧-1 오너 모드 2. 섹션·품목 — 기존 가게(shp_my) 섹션 "마사지" 편집 · [새로 올리기](#v398SecPhotoUpload) · 파일 입력(#v398SecPhotoFile) 존재',
          s0['step'] == 'home' and s0['tab'] == 'sections' and s0['secName'] == '마사지' and s0['shopId'] == 'shp_my' and s0['upBtn'] and s0['fileInput'], s0)
    from PIL import Image as _Img
    png_path = os.path.join(SHOTS, '_v407_sec_upload.png')
    _Img.new('RGB', (96, 72), (60, 150, 220)).save(png_path, 'PNG')
    pg3.evaluate("() => { window.__MOCK.reqs = []; window.__MOCK.mediaSeq = 0; }")
    chooser_ok = False; chooser_name = ''
    try:
        with pg3.expect_file_chooser(timeout=4000) as fc:
            pg3.click('#v398SecPhotoUpload')
        chooser_name = fc.value.element.get_attribute('id') or ''
        fc.value.set_files(png_path)
        chooser_ok = True
    except Exception as ex:
        chooser_name = 'ERR:' + str(ex)[:120]
    pg3.wait_for_timeout(2400)
    u1 = J(pg3, r"""() => { var sec = jb381.owner.state().form.sections[0]; var rs = (window.__MOCK.reqs || []).filter(x => x.m === 'POST' && x.p === '/owner/media'); var r = rs[0] || null;
      return JSON.stringify({ media: rs.length, shopId: r ? r.body.shopId : '', dataLen: r ? r.body.dataLen : 0, n: sec && sec.photos ? sec.photos.length : -1, last: (sec && sec.photos && sec.photos.length) ? String(sec.photos[sec.photos.length-1]).slice(-40) : '', thumbs: document.querySelectorAll('#v398SecThumbs .v398Thumb').length, progHidden: (document.getElementById('v398SecPhotoProg')||{}).hidden, toast: (document.getElementById('v397Toast')||{}).textContent||'' }); }""")
    check('⑧-2 [새로 올리기] 클릭 → 실제 파일 선택창(#v398SecPhotoFile) 열림 · PNG 선택 → POST /owner/media {shopId:shp_my} 1회 · 사진 +1 · 썸네일 갱신 · 진행 문구 숨김',
          chooser_ok and chooser_name == 'v398SecPhotoFile' and u1['media'] == 1 and u1['shopId'] == 'shp_my' and u1['dataLen'] > 100 and u1['n'] == s0['before'] + 1 and '/media/shops/shp_my/m' in u1['last'] and u1['thumbs'] == u1['n'] and u1['progHidden'] is True and '가게를 먼저 저장한 뒤' not in u1['toast'], (chooser_name, u1, s0))

    # ⑨ 폴백 체인 · secIdx 보정
    f9 = J(pg3, r"""() => { var O = jb381.owner.state(); var out = {}; var keep = { f: O.form.shopId, d: O.form._draftId, s: O.shop, si: O.shopId, ai: O.activeShopId, shops: O.shops, x: window.__jb406ShopId, idx: O.secIdx };
      try {
        O.form.shopId = ''; out.a = jb398Ux.ownerShopIdNow();                       /* O.shop.shopId → shp_my */
        var savedShop = O.shop; O.shop = null;
        O.shopId = 'shp_via_shopId'; out.b = jb398Ux.ownerShopIdNow();              /* O.shopId */
        delete O.shopId; O.activeShopId = 'shp_via_active'; out.c = jb398Ux.ownerShopIdNow();   /* O.activeShopId */
        delete O.activeShopId; out.d = jb398Ux.ownerShopIdNow();                   /* O.shops[0].shopId → shp_my */
        var savedShops = O.shops; O.shops = []; window.__jb406ShopId = 'shp_via_406'; out.e = jb398Ux.ownerShopIdNow();
        O.shops = savedShops; delete window.__jb406ShopId;
        O.form._draftId = 'draft_t'; O.shop = { shopId: '', _draftId: 'draft_t' }; out.f = jb398Ux.ownerShopIdNow();   /* 초안 → '' */
        O.shop = savedShop; O.form._draftId = ''; O.form.shopId = 'shp_primary'; out.g = jb398Ux.ownerShopIdNow();    /* O.form.shopId 최우선 */
        O.form.shopId = keep.f; O.form._draftId = keep.d; O.shop = keep.s; O.shops = keep.shops;
        /* secIdx 보정 — 두 섹션(shp_multi)에서 data-idx=1 */
        O.secIdx = 99; out.h = (jb398Ux.curOwnerSec() || {}).name || ''; out.hIdx = O.secIdx;
        O.secIdx = -5; var ex = document.getElementById('v398SecExtra'); out.ex = !!ex; out.h2 = (jb398Ux.curOwnerSec() || {}).name || '';
      } catch (e) { out.err = String(e); }
      out.secNow = (jb398Ux.curOwnerSec() || {}).name || ''; out.secIdxAfter = O.secIdx;
      return JSON.stringify(out); }""")
    pg3.evaluate("() => { var O = jb381.owner.state(); O.form.shopId = 'shp_my'; O.form._draftId = ''; }")
    check('⑨-1 shopId 폴백 체인 — O.form.shopId 우선 · 비었으면 O.shop.shopId → O.shopId → O.activeShopId → O.shops[0].shopId → window.__jb406ShopId · 초안(_draftId)은 빈 값(다른 가게 id 를 가져오지 않음)',
          f9.get('a') == 'shp_my' and f9.get('b') == 'shp_via_shopId' and f9.get('c') == 'shp_via_active' and f9.get('d') == 'shp_my' and f9.get('e') == 'shp_via_406' and f9.get('f') == '' and f9.get('g') == 'shp_primary', f9)
    check('⑨-2 curOwnerSec — secIdx 범위 밖이면 화면에 열린 섹션(#v398SecExtra data-idx) → 첫 섹션 순으로 보정(첫 섹션 "마사지" 반환)',
          f9.get('h') == '마사지' and f9.get('secNow') == '마사지' and f9.get('hIdx') == 0, f9)
    # data-idx=1 보정 — 두 섹션(shp_multi: 마사지 · 스파)에서 secIdx 를 범위 밖으로 두면 data-idx 가 가리키는 2번째 섹션을 잡는다
    pg3.evaluate("() => { try { jb406Ux.setShop('shp_multi'); } catch(e) {} }"); pg3.wait_for_timeout(1200)
    pg3.evaluate("() => { var t = document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"sections\"]'); if (t) t.click(); }"); pg3.wait_for_timeout(900)
    f9b = J(pg3, r"""() => { var O = jb381.owner.state(); var r0 = document.querySelector('#v398SecChips .v381SecChip.on'); var out = {};
      try { out.shop = String(O.form.shopId || ''); out.n = (O.form.sections || []).length; out.names = (O.form.sections || []).map(function(s){ return s.name; });
        out.onIdx = r0 ? r0.getAttribute('data-i') : '';
        O.secIdx = 77; var ex = document.getElementById('v398SecExtra'); out.exIdx = ex ? ex.getAttribute('data-idx') : '';
        if (ex) ex.setAttribute('data-idx', '1');
        out.pick = (jb398Ux.curOwnerSec() || {}).name || ''; out.after = O.secIdx;
      } catch (e) { out.err = String(e); } return JSON.stringify(out); }""")
    check('⑨-3 data-idx 보정 — 2섹션(shp_multi: 마사지·스파)에서 secIdx 77(범위 밖)이면 열린 섹션 data-idx=1 → "스파" 선택 · O.secIdx=1 로 동기화',
          f9b.get('shop') == 'shp_multi' and f9b.get('n') == 2 and f9b.get('names') == ['마사지', '스파'] and f9b.get('pick') == '스파' and f9b.get('after') == 1, f9b)

    # ========================================================================
    #  ⑩ 새 지점 초안(shopId 없음) [새로 올리기] → 가게 자동 저장(PUT createNew) → 새 shopId 로 업로드
    # ========================================================================
    print('\n[⑩ 1280×800 새 지점 초안(shopId 없음 · 섹션 있음) [새로 올리기] → 가게 자동 저장(createNew) → 새 shopId 로 POST /owner/media]')
    c5 = new_ctx(br, 1280, 800)
    pg5, errs5, cerrs5 = boot(c5, owner=True)
    pg5.wait_for_timeout(2400)
    pg5.click('#v402DockOwner'); pg5.wait_for_timeout(1400)
    pg5.click('#v393BranchAdd'); pg5.wait_for_timeout(500)
    pg5.evaluate("() => { var i = document.getElementById('v393NewShopName'); if (i) i.value = 'v407 새 지점'; }")
    pg5.click('#v393AddShopGo'); pg5.wait_for_timeout(800)
    d1 = J(pg5, "() => { var O = jb381.owner.state(); return JSON.stringify({ shopId: O.form ? String(O.form.shopId||'') : 'x', draft: O.form ? String(O.form._draftId||'') : '', shopDraft: O.shop ? String(O.shop._draftId||'') : '', secs: O.form && O.form.sections ? O.form.sections.length : -1 }); }")
    check('⑩-1 [+ 가게 추가] → 새 지점 초안(shopId 없음 · _draftId 있음 · 섹션 0)', d1['shopId'] == '' and d1['draft'].startswith('draft_') and d1['secs'] == 0, d1)
    pg5.evaluate("() => { var t = document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"sections\"]'); if (t) t.click(); }"); pg5.wait_for_timeout(700)
    pg5.evaluate("() => { var i = document.getElementById('v381NewSecName'); if (i) i.value = '마사지'; var b = document.getElementById('v381SecAddBtn'); if (b) b.click(); }"); pg5.wait_for_timeout(800)
    d2 = J(pg5, "() => { var O = jb381.owner.state(); return JSON.stringify({ secs: O.form.sections.length, name: (O.form.sections[0]||{}).name||'', upBtn: !!document.getElementById('v398SecPhotoUpload'), shopId: String(O.form.shopId||'') }); }")
    check('⑩-2 초안 2. 섹션·품목 — [＋ 섹션 추가] "마사지" → 섹션 1개 · [새로 올리기] 버튼 등장 · 아직 shopId 없음', d2['secs'] == 1 and d2['name'] == '마사지' and d2['upBtn'] and d2['shopId'] == '', d2)
    pg5.evaluate("() => { window.__MOCK.reqs = []; window.__MOCK.mediaSeq = 0; }")
    ch2 = False; ch2id = ''
    try:
        with pg5.expect_file_chooser(timeout=4000) as fc2:
            pg5.click('#v398SecPhotoUpload')
        ch2id = fc2.value.element.get_attribute('id') or ''
        fc2.value.set_files(png_path)
        ch2 = True
    except Exception as ex:
        ch2id = 'ERR:' + str(ex)[:120]
    pg5.wait_for_timeout(4200)
    u2 = J(pg5, r"""() => { var O = jb381.owner.state(); var reqs = window.__MOCK.reqs || []; var puts = reqs.filter(x => x.m === 'PUT' && x.p === '/owner/shop'); var put = puts[0] || null;
      var med = reqs.filter(x => x.m === 'POST' && x.p === '/owner/media'); var m0 = med[0] || null; var sec = O.form && O.form.sections && O.form.sections[0];
      return JSON.stringify({ puts: puts.length, createNew: !!(put && put.body && put.body.createNew), putName: put && put.body ? put.body.name : '', media: med.length, mediaShopId: m0 ? m0.body.shopId : '', formShopId: O.form ? String(O.form.shopId||'') : '', draft: O.form ? String(O.form._draftId||'') : '',
        photos: sec && sec.photos ? sec.photos.slice() : [], thumbs: document.querySelectorAll('#v398SecThumbs .v398Thumb').length, prog: (document.getElementById('v398SecPhotoProg')||{}).textContent||'', progHidden: (document.getElementById('v398SecPhotoProg')||{}).hidden, toast: (document.getElementById('v397Toast')||{}).textContent||'' }); }""")
    check('⑩-3 초안에서 [새로 올리기] → 가게 먼저 자동 저장(PUT /owner/shop createNew:true · name "v407 새 지점") → 새 shopId 고정 → POST /owner/media 가 그 새 shopId 로 1회 · 섹션 사진 추가 · "가게를 먼저 저장한 뒤" 안내 없음',
          ch2 and ch2id == 'v398SecPhotoFile' and u2['puts'] == 1 and u2['createNew'] is True and u2['putName'] == 'v407 새 지점' and u2['media'] == 1 and u2['mediaShopId'].startswith('shp_new_') and u2['mediaShopId'] == u2['formShopId'] and u2['draft'] == ''
          and len(u2['photos']) == 1 and ('/media/shops/' + u2['mediaShopId'] + '/m') in u2['photos'][0] and u2['thumbs'] == 1 and u2['progHidden'] is True and '가게를 먼저 저장한 뒤' not in u2['toast'], (ch2id, u2, d1, d2))
    shot(pg5, 'v407_sec_upload_draft_1280x800.png')
    check('⑩-4 초안 업로드 중 pageerror 0 (⑧⑨ 페이지 pageerror 0 포함)', len(errs5) == 0 and len(errs6) == 0, (errs5[:3], errs6[:3]))
    c6.close()
    c5.close()

    c3.close(); c2.close(); br.close()

print('\n============================================================')
print('v407 QA 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILS:
    print('FAIL 목록:')
    for f in FAILS: print(' - ' + f[:300])
sys.exit(0 if FAIL == 0 else 1)
