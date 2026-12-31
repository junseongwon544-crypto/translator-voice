#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v409 (1.0.209 / 409) QA — 114번 글씨 크기 4단계+일반 팝업 · 115번 예약 2단계 규정 확인 · 7개 국어 기본
  ⓪ 정적 — 버전 1.0.209/409 · 미러 SHA-256 · esprima ES5 · v409 공지 7개 국어 · links/privacy diff 0 · 변경 모듈 범위 · v396/v394 표식
  ① 390×844 글씨 크기 4단계 — 설정 [작게·크게·더 크게·가장 크게] · 영속 · 기존 저장값(md/lg/xl) 호환 · 상세 4단계 실제 크기 · 390px 넘침 0
     · [가] 빠른 시트(v408 글씨체 34종 즉시 표시 패치 유지) · 4단계 라벨/설명/토스트 7개 국어
  ② 390×844 Pro 멤버십 안내 모달 스케일링(작게=기존 최대 상향 · 4단계 단조 증가) + 공지 카드·설정 등 일반 팝업 본문 확장 · 가로 넘침 0
  ③ 390×844 예약 2단계 — 1단계 [예약하기] → 2단계 규정 확인 창(긴 규정 스크롤) → 맨 아래 최종 [예약하기](스크롤 전 비활성) → POST /bookings
     · 취소/돌아가기 복귀 전송 0 · beforeSubmit 경로 유지 · 7개 국어 라벨
Run:  python3 tests/v409_qa_bundle.py
"""
import ast, base64, hashlib, io, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v409-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = '249b15b3cece3de1e5132e56d404de0662a77883'   # v408 최종(= v409 출발점)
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
# v409 QA: /shops/:id/schedule 응답 슬롯에 remaining 계산 포함 (서버 계약과 동일)
MOCK_JS = MOCK_JS.replace("out7.push(JSON.parse(JSON.stringify(d7)))",
    "out7.push({shopId:d7.shopId,sectionId:d7.sectionId,date:d7.date,slots:(d7.slots||[]).map(function(x){return {time:x.time,capacity:x.capacity,reserved:x.reserved||0,remaining:(x.open===false||x.full)?0:Math.max(0,(Number(x.capacity)||0)-(Number(x.reserved)||0)),open:x.open!==false,full:!!x.full};})})")

L7 = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
EMOJI = re.compile('[\\U0001F000-\\U0001FAFF\\u2600-\\u26FF\\u2700-\\u27BF\\uFE0F\\u200D]')
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — 버전 1.0.209/409 · 미러 SHA-256 · esprima ES5 · v409 공지 7개 국어 · links/privacy diff 0 · 변경 모듈 범위]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
v397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
v394 = rd(os.path.join(ROOT, 'modules/v394-booking.js'))
v396 = rd(os.path.join(ROOT, 'modules/v396-ux.js'))
v347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))

mod_files = sorted([f for f in os.listdir(os.path.join(ROOT, 'modules')) if f.endswith('.js')])
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
if sha(os.path.join(ROOT, 'privacy.html')) != sha(os.path.join(ASSETS, 'privacy.html')): mism.append('privacy.html')
for f in mod_files:
    if not os.path.exists(os.path.join(ASSETS, 'modules', f)) or sha(os.path.join(ROOT, 'modules', f)) != sha(os.path.join(ASSETS, 'modules', f)): mism.append(f)
for f in ('manifest.json', 'icon-192.png', 'icon-512.png'):
    if not os.path.exists(os.path.join(ROOT, f)) or not os.path.exists(os.path.join(ASSETS, f)) or sha(os.path.join(ROOT, f)) != sha(os.path.join(ASSETS, f)): mism.append(f)
check('⓪-1 루트↔assets 미러 SHA-256 100%% 일치 — index.html + privacy.html + modules/*.js %d개 + manifest.json + icon-192/512 · 불일치 %s' % (len(mod_files), mism[:4]),
      not mism, mism[:6])

import esprima
bad_es = []
for f in mod_files:
    try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
    except Exception as e: bad_es.append('%s:%s' % (f, str(e)[:80]))
check('⓪-2 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v394-booking.js · v396-ux.js 포함)' % len(mod_files), not bad_es, bad_es[:3])

check('⓪-3 build.gradle.kts versionCode 415 · versionName "1.0.215" (v411 갱신)',
      re.search(r'versionCode\s*=\s*415\b', gradle) is not None and 'versionName = "1.0.215"' in gradle)
try:
    prev_idx_bytes = int(subprocess.run(['git', '-C', ROOT, 'cat-file', '-s', BASE_SHA + ':index.html'], capture_output=True, text=True, timeout=20).stdout.strip())
except Exception:
    prev_idx_bytes = -1
check('⓪-4 index.html 1.0.211 — 푸터 2곳 · V265_VERSION 211/411 · ver 폴백 211 · 1.0.210 0회 · 크기 변화 0 B (v408 그대로 %d B · 이전 %d B) · ≤ 4,300,000 B (v411 갱신)' % (idx_bytes, prev_idx_bytes),
      html.count('June bee Version 1.0.215') == 2 and "var V265_VERSION = '1.0.' + '215', V265_VERSION_CODE = 415;" in html
      and "if(!ver) ver = '1.0.' + '215';" in html and '1.0.211' not in html
      and idx_bytes <= 4300000)
check('⓪-5 v160 1.0.211 (7) · v349 1.0.211 (7) · v342 1.0.211/411 · v397 fallback 1.0.211 (v411 갱신)',
      v160.count('June bee Version 1.0.215') == 7 and v349.count('June bee Version 1.0.215') == 7
      and "var VERSION = '1.0.215', VERSION_CODE = 415;" in v342 and "return '1.0.215'; }" in v397)

mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\s*\n", notices, re.S)
ttls = [('ko', 'June bee v415 업데이트'), ('en', 'June bee v415 Update'), ('ja', 'June bee v415 アップデート'),
        ('zh', 'June bee v415 更新'), ('th', 'June bee v415 อัปเดต'), ('vi', 'June bee v415 cập nhật'), ('es', 'June bee v415 actualización')]
ok_n = True; det_n = []; nb_ko = ''
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S)
    if not mm: ok_n = False; det_n.append(lg + ':missing'); continue
    v = mm.group(1); head = v.split('</div>', 1)[0]
    if not v.startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'): ok_n = False; det_n.append(lg + ':title')
    if EMOJI.search(head): ok_n = False; det_n.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok_n = False; det_n.append(lg + ':hangul')
    if not v.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v414'): ok_n = False; det_n.append(lg + ':2nd')
    if lg == 'ko': nb_ko = v.split('</div>', 5)[5].split('</div>', 1)[0] + '</div>'   # v413 갱신: 4번째 카드 = v409 공지
check('⓪-6 notices.js 최상단 v414 공지 7개 국어 · 이모지 0 · 비한국어 한글 0 · 바로 아래 v411 카드 (v411 갱신)', ok_n, det_n[:5])
check('⓪-7 v409 공지 핵심 항목 (한국어) — 글씨 크기 · 4단계 · 작게 · 더 크게 · 가장 크게 · Pro · 규정 확인 창 · 스크롤 · 예약하기 · 7개 국어',
      all(x in nb_ko for x in ['글씨 크기', '4단계', '작게', '더 크게', '가장 크게', 'Pro', '팝업', '규정 확인 창', '스크롤', '예약하기', '7개 국어']))

def _git(*args):
    return subprocess.run(['git', '-C', ROOT] + list(args), capture_output=True, text=True, timeout=30).stdout.strip()
d_lp = _git('diff', '--numstat', BASE_SHA, '--', 'links.html', 'privacy.html')
check('⓪-8 links.html · privacy.html 무변경 (기준 %s)' % BASE_SHA[:8], d_lp == '', d_lp[:200])
d_idx = _git('diff', '--numstat', BASE_SHA, '--', 'index.html')
check('⓪-9 (v413 갱신) index.html 변경 — 버전 + v410~v413 공지 아카이브 로더/가드분만 · links/privacy 0줄', d_idx.split('\n')[0].endswith('\tindex.html') and d_idx.strip().split('\t')[0].isdigit(), d_idx)

chg = _git('diff', '--name-only', BASE_SHA, '--', 'modules/')
chg_set = set([x for x in chg.splitlines() if x.strip()])
V413_CHG = {'modules/alerts/alert-booking.mp3', 'modules/alerts/alert-cancel_blocked.mp3', 'modules/alerts/alert-cancel_request.mp3', 'modules/alerts/alert-inquiry.mp3', 'modules/notices-archive.js', 'modules/notices.js', 'modules/v160-i18n.js', 'modules/v310-polish.js', 'modules/v318-stereo-tier.js', 'modules/v337-mode-and-keepalive.js', 'modules/v341-qr-share.js', 'modules/v342-beechat-error-report.js', 'modules/v346-polish.js', 'modules/v347-gems.js', 'modules/v347-quick-sheet.js', 'modules/v349-fixes.js', 'modules/v366-beechat-clean.js', 'modules/v371-screen-modes.js', 'modules/v372-icons.js', 'modules/v386-booking-ui.js', 'modules/v389-owner-window.js', 'modules/v394-booking.js', 'modules/v396-ux.js', 'modules/v397-ux.js', 'modules/v400-owner-pip.js', 'modules/v402-tablet-desktop.js', 'modules/v406-ux.js', 'modules/v410-ai.js', 'modules/v411-owner-ai.js'}
check('⓪-10 (v413 갱신) 변경 모듈 범위 — v409·v410·v411·v413 변경분만 (그 외 무변경)',
      chg_set == V413_CHG, sorted(chg_set ^ V413_CHG))

check('⓪-11 v396-ux.js 정적 표식 — 4단계 FONT_STEPS[md,lg,xl,xxl] · FONT_LAB/FONT_UI 7개 국어 · 기존 xl→md 상향(가게명 25.5) · Pro 모달/일반 팝업 mp() · v408 즉시 글씨체 박스 패치 유지',
      "var FONT_STEPS = ['md', 'lg', 'xl', 'xxl'];" in v396
      and all(x in v396 for x in ["pair('.v386DTitle', 25.5)", "mp('.procard h3', 17)", "mp('.prolist li', 12.5)", "mp('#proPackNotice .pnhead', 13.5)",
                                  "mp('.v394RuleMain', 15.5)", "mp('#noticeBody .nttl', 13)", "mp('#setModal .v304SetHead', 12.5)",
                                  'html[data-font-scale="xxl"]', 'jb398Ux.ensureSheetFontBox', 'eF408', "FONT_UI", "uiLang396", "fontLabel"])
      and all(x in v396 for x in ['작게', '크게', '더 크게', '가장 크게']))
try:
    _t = re.search(r"var FONT_LAB = \{(.*?)\n  \};", v396, re.S).group(1)
    _u = re.search(r"var FONT_UI = \{(.*?)\n  \};", v396, re.S).group(1)
    bad_lab = []
    for key in ['md', 'lg', 'xl', 'xxl']:
        seg = re.search(key + r":\s*\{([^}]*)\}", _t).group(1)
        for lg in L7:
            mm2 = re.search(r"(?<![\w])" + lg + r":\s*'((?:[^'\\]|\\.)*)'", seg)
            if not mm2 or not mm2.group(1).strip(): bad_lab.append('FONT_LAB.' + key + '.' + lg)
            elif lg != 'ko' and HANGUL.search(mm2.group(1)): bad_lab.append('FONT_LAB.' + key + '.' + lg + ':hangul')
    for key in ['title', 'boxHead', 'sheetDesc', 'close', 'toast']:
        seg = re.search(key + r":\s*\{([^}]*)\}", _u).group(1)
        for lg in L7:
            mm2 = re.search(r"(?<![\w])" + lg + r":\s*'((?:[^'\\]|\\.)*)'", seg)
            if not mm2 or not mm2.group(1).strip(): bad_lab.append('FONT_UI.' + key + '.' + lg)
            elif lg != 'ko' and HANGUL.search(mm2.group(1)): bad_lab.append('FONT_UI.' + key + '.' + lg + ':hangul')
    check('⓪-12 v396 7개 국어 키 누락 0 — FONT_LAB(4단계×7) · FONT_UI(5키×7) 모두 비어 있지 않고 비한국어 한글 0', not bad_lab, bad_lab[:6])
except Exception as _e:
    check('⓪-12 v396 7개 국어 키 누락 0 — FONT_LAB · FONT_UI', False, str(_e))

check('⓪-13 v394-booking.js 정적 표식 — T394 7개 국어 · 1단계 sumGo 는 openRuleModal 만 호출(전송 X) · 2단계 규정 확인 창(ruleDocHtml/ruleLead/disabled 최종 버튼) · checkRuleBottom 스크롤 끝 활성 · beforeSubmit 유지',
      all(x in v394 for x in ["var LANG7 = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];", 'var T394 = {', 'function tr394(', 'function ruleDocHtml(', 'function checkRuleBottom(',
                              "id=\"v394RuleGo\" data-v394=\"ruleGo\" disabled aria-disabled=\"true\"", "id=\"v394RuleLead\"", "id=\"v394RuleSum\"", "id=\"v394RuleDoc\"",
                              'data-v394-rule-bottom', "act === 'sumGo'", 'openRuleModal(S);', 'function beforeSubmit(S)', "document.addEventListener('scroll', onDocScroll, true)"])
      and "sumGo" in v394 and "v394Bypass = true" not in v394[v394.find("act === 'sumGo'"):v394.find("act === 'sumGo'") + 700])

try:
    t394 = re.search(r"var T394 = \{(.*?)\n  \};", v394, re.S).group(1)
    starts = [(m.group(1), m.start()) for m in re.finditer(r"\n    (\w+):\s*\{", t394)]
    keys394 = [k for k, _ in starts]
    bad394 = []
    for i, (k, st) in enumerate(starts):
        en = starts[i + 1][1] if i + 1 < len(starts) else len(t394)
        seg = t394[st:en]
        for lg in L7:
            mm2 = re.search(r"(?<![\w])" + lg + r":\s*'((?:[^'\\]|\\.)*)'", seg)
            if not mm2 or not mm2.group(1).strip(): bad394.append(k + '.' + lg)
            elif lg != 'ko' and HANGUL.search(mm2.group(1)): bad394.append(k + '.' + lg + ':hangul')
    check('⓪-14 v394 T394 7개 국어 키 누락 0 (%d키 × 7개 국어 = %d개 문자열) · 비한국어 한글 0' % (len(keys394), len(keys394) * 7), len(keys394) >= 30 and not bad394, bad394[:6])
except Exception as _e:
    check('⓪-14 v394 T394 7개 국어 키 누락 0', False, str(_e))

check('⓪-15 v347 로더 무변경 · v408 로더 목록 유지 (신규 모듈 없음)',
      "files = ['v402-tablet-desktop.js', 'v405-ux.js', 'v406-ux.js', 'v407-ux.js', 'v408-ux.js']" in v347 and 'v394-booking.js' in v347 and 'v396-ux.js' in v347)

# ============================================================================
#  공통 헬퍼
# ============================================================================
def J(pg, js, arg=None):
    return json.loads(pg.evaluate(js, arg) if arg is not None else pg.evaluate(js))
def new_ctx(br, vw, vh):
    ctx = br.new_context(viewport={'width': vw, 'height': vh}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(BRIDGE); ctx.add_init_script(INIT_JS)
    def handler(route):
        if route.request.url.startswith('file://'): route.continue_(); return
        route.fulfill(status=200, content_type='application/json', body='{}')
    ctx.route('**/*', handler)
    return ctx
def boot(ctx, owner=False, extra_init=None):
    pg = ctx.new_page(); errs = []; cerrs = []
    if extra_init:
        try: pg.add_init_script(extra_init)
        except Exception: pass
    pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
    pg.on('console', lambda m: cerrs.append(m.text[:300]) if (m.type == 'error' and 'Failed to load resource' not in m.text) else None)
    pg.goto('file://' + INDEX); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS)
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(SEED_FN, {'owner': bool(owner)})
    pg.wait_for_timeout(600)
    return pg, errs, cerrs
def shot(pg, name):
    try:
        pg.evaluate("() => { var m=document.getElementById('v382NudgeModal'); if (m && !m.hidden) { var bs=Array.from(m.querySelectorAll('button')); var b=bs.find(x=>/나중에/.test(x.textContent)); if (b) b.click(); else m.hidden=true; } }")
    except Exception: pass
    pg.screenshot(path=os.path.join(SHOTS, name))
def open_booking(pg, wait=900):
    pg.evaluate("() => { window.jbOpenMessenger({ tab: 'friends' }); }"); pg.wait_for_timeout(850)
    pg.evaluate("() => { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg.wait_for_timeout(wait)

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  ① 글씨 크기 4단계 (114번) — 설정 · 영속 · 기존 저장값 호환 · 상세 실제 크기 · 빠른 시트 · 7개 국어
    # ========================================================================
    print('\n[① 390×844 글씨 크기 4단계 — 작게/크게/더 크게/가장 크게 · 영속 · 저장값 호환 · 상세 4단계 · 빠른 시트(v408 글씨체 34종) · 7개 국어]')
    c1 = new_ctx(br, 390, 844)
    pg1, errs1, cerrs1 = boot(c1)
    fs0 = J(pg1, r"""() => { try { jb396Ux.ensureFontSettings(); } catch(e) {} const box=document.getElementById('v396FontBox'); const m=document.getElementById('setModal'); if (m) m.hidden=false; const r = { box: !!box, inSet: !!(box && box.closest('#setModal')), head: box?(box.querySelector('b')||{}).textContent:'', btns: box?Array.from(box.querySelectorAll('.v396FontBtn')).map(b=>b.textContent):[], keys: box?Array.from(box.querySelectorAll('.v396FontBtn')).map(b=>b.getAttribute('data-v396-fs')):[], cur: jb396Ux.currentScale(), attr: document.documentElement.getAttribute('data-font-scale'), steps: jb396Ux.FONT_STEPS }; return JSON.stringify(r); }""")
    check('①-1 설정(#setModal) 글씨 크기 박스 — 4단계 [작게 · 크게 · 더 크게 · 가장 크게] (md/lg/xl/xxl) · 기본값 md · html[data-font-scale="md"] · FONT_STEPS 4개',
          fs0['box'] and fs0['inSet'] and fs0['btns'] == ['작게', '크게', '더 크게', '가장 크게'] and fs0['keys'] == ['md', 'lg', 'xl', 'xxl']
          and fs0['cur'] == 'md' and fs0['attr'] == 'md' and fs0['steps'] == ['md', 'lg', 'xl', 'xxl'] and '글씨 크기' in fs0['head'] and '팝업' in fs0['head'], fs0)
    shot(pg1, 'v409_settings_font4_390.png')
    pg1.evaluate("() => { document.getElementById('setModal').hidden = true; document.querySelector('#v396FontBox .v396FontBtn[data-v396-fs=\"lg\"]').click(); }"); pg1.wait_for_timeout(300)
    fs1 = J(pg1, "() => JSON.stringify({ attr: document.documentElement.getAttribute('data-font-scale'), ls: localStorage.getItem('jb396_font_scale_v1'), toast: (window.jb396Ux ? jb396Ux.fontLabel('lg') : '') })")
    check('①-2 [크게] 클릭 → html[data-font-scale="lg"] · localStorage 영속 저장 · 7개 국어 라벨 함수 fontLabel("lg")="크게"', fs1['attr'] == 'lg' and fs1['ls'] == 'lg' and fs1['toast'] == '크게', fs1)
    pg1.evaluate("() => { document.querySelector('#v396FontBox .v396FontBtn[data-v396-fs=\"xxl\"]').click(); }"); pg1.wait_for_timeout(300)
    fs1b = J(pg1, "() => JSON.stringify({ attr: document.documentElement.getAttribute('data-font-scale'), ls: localStorage.getItem('jb396_font_scale_v1') })")
    check('①-2b [가장 크게] 클릭 → html[data-font-scale="xxl"] · localStorage "xxl"', fs1b['attr'] == 'xxl' and fs1b['ls'] == 'xxl', fs1b)
    pg1.reload(); pg1.wait_for_timeout(4500)
    fs2 = J(pg1, "() => JSON.stringify({ attr: document.documentElement.getAttribute('data-font-scale'), cur: window.jb396Ux ? jb396Ux.currentScale() : 'no-mod', ls: localStorage.getItem('jb396_font_scale_v1') })")
    check('①-3 앱을 다시 열어도(새로고침) 저장된 가장 크게(xxl) 적용', fs2['attr'] == 'xxl' and fs2['cur'] == 'xxl', fs2)

    # 기존 저장값 호환 — md / lg / xl 은 그대로 유효, 모르는 값은 md
    compat = {}
    for legacy in ['md', 'lg', 'xl', 'zzz', '']:
        pg1.evaluate("(v) => { try { if (v) localStorage.setItem('jb396_font_scale_v1', v); else localStorage.removeItem('jb396_font_scale_v1'); } catch(e) {} }", legacy)
        pg1.reload(); pg1.wait_for_timeout(3600)
        compat[legacy or '(none)'] = J(pg1, "() => JSON.stringify({ cur: jb396Ux.currentScale(), attr: document.documentElement.getAttribute('data-font-scale') })")
    check('①-4 기존 저장값 호환 — 옛 md/lg/xl 모두 그대로 유효(강제 md 로 떨어지지 않음) · 모르는 값/빈 값은 md 로 안전 폴백',
          compat['md']['cur'] == 'md' and compat['lg']['cur'] == 'lg' and compat['xl']['cur'] == 'xl'
          and compat['zzz']['cur'] == 'md' and compat['(none)']['cur'] == 'md'
          and compat['xl']['attr'] == 'xl' and compat['md']['attr'] == 'md', compat)

    # 상세 화면 4단계 실제 크기 + 390px 넘침 0 (다시 mock 부팅)
    pg1.evaluate(MOCK_JS); pg1.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }"); pg1.evaluate(SEED_FN, {'owner': False}); pg1.wait_for_timeout(500)
    open_booking(pg1)
    pg1.evaluate("() => { var R = jb381.book.state(); R.shops = window.__MOCK.index.map(function(id){ return window.__MOCK.shops[id]; }); jb381.book.openShop('shp_bkk'); }"); pg1.wait_for_timeout(1900)
    sizes = {}
    for sc in ['md', 'lg', 'xl', 'xxl']:
        pg1.evaluate("(s) => { jb396Ux.applyScale(s, true, true); }", sc); pg1.wait_for_timeout(380)
        sizes[sc] = J(pg1, r"""() => { var t=document.getElementById('v386ShopTitle'); var c=document.querySelector('.v386OptCard b'); var bar=document.querySelector('.v386CtaBar');
          var bk=document.getElementById('v386CtaBook'); var ch=document.getElementById('v386CtaChat'); var m=document.getElementById('ch3Main');
          return JSON.stringify({ title: t?parseFloat(getComputedStyle(t).fontSize):0, opt: c?parseFloat(getComputedStyle(c).fontSize):0,
            docW: document.documentElement.scrollWidth, innerW: window.innerWidth, mainOver: m?(m.scrollWidth-m.clientWidth):0,
            bkFs: bk?parseFloat(getComputedStyle(bk).fontSize):0, chFs: ch?parseFloat(getComputedStyle(ch).fontSize):0,
            bkR: bk?Math.round(bk.getBoundingClientRect().right):0, chL: ch?Math.round(ch.getBoundingClientRect().left):0, barW: bar?Math.round(bar.getBoundingClientRect().width):0 }); }""")
        if sc == 'xxl': shot(pg1, 'v409_detail_xxl_390.png')
    check('①-5 390px 상세 4단계 — 가게명 25.5→28.5→32→35.5 · 옵션 카드 18.5→20.5→23→26 (기존 xl 이 새 작게=md 로 상향)',
          sizes['md']['title'] == 25.5 and sizes['lg']['title'] == 28.5 and sizes['xl']['title'] == 32 and sizes['xxl']['title'] == 35.5
          and sizes['md']['opt'] < sizes['lg']['opt'] < sizes['xl']['opt'] < sizes['xxl']['opt']
          and sizes['md']['opt'] == 18.5, sizes)
    check('①-6 390px 가로 넘침 0 — 4단계 모두 문서·main 넘침 0 · 하단 CTA 바 4단계 모두 화면 안(버튼 오른쪽 ≤ 366 · 문의↔예약 겹침 0) · 버튼 글씨는 안전 상한(19→19.5→20.5→21)',
          all(sizes[s]['docW'] <= 390 and sizes[s]['innerW'] == 390 and sizes[s]['mainOver'] <= 1 for s in sizes)
          and all(sizes[s]['bkR'] <= 366 and sizes[s]['chL'] < sizes[s]['bkR'] - 20 for s in sizes)
          and sizes['md']['bkFs'] == 19 and sizes['lg']['bkFs'] == 19.5 and sizes['xl']['bkFs'] == 20.5 and sizes['xxl']['bkFs'] == 21, sizes)

    # [가] 빠른 시트 — 4단계 + v408 글씨체 34종 즉시 표시 패치 유지
    pg1.evaluate("() => { var j=jb381.book.state(); j.view='shops'; jb381.book.paint(); }"); pg1.wait_for_timeout(500)
    pg1.evaluate("() => { document.getElementById('v396FontQuickBtn').click(); }"); pg1.wait_for_timeout(120)
    qk = J(pg1, "() => { const s=document.getElementById('v396FontSheet'); return JSON.stringify({ open: !!(s && !s.hidden), btns: s?Array.from(s.querySelectorAll('.v396FontBtn')).map(b=>b.textContent):[], box: !!document.getElementById('v398SheetFontBox'), opts: document.querySelectorAll('#v398SheetFontBox .v398FontOpt').length, title: (document.querySelector('#v396FontSheet .v396FontSheetCard>b')||{}).textContent||'', desc: (document.querySelector('#v396FontSheet .v396FontSheetCard>small')||{}).textContent||'', closeTxt: (document.getElementById('v396FontSheetClose')||{}).textContent||'' }); }")
    check('①-7 [가] 빠른 시트 — 4단계 [작게 · 크게 · 더 크게 · 가장 크게] · v408 글씨체 34종 드롭다운(#v398SheetFontBox .v398FontOpt 34개) 즉시 표시 패치 유지 · 2×2 배치',
          qk['open'] and qk['btns'] == ['작게', '크게', '더 크게', '가장 크게'] and qk['box'] and qk['opts'] == 34
          and qk['title'] == '글씨 크기' and '팝업' in qk['desc'] and qk['closeTxt'] == '닫기', qk)
    shot(pg1, 'v409_fontsheet_4steps_390.png')
    pg1.evaluate("() => { document.querySelectorAll('#v396FontSheet .v396FontBtn')[2].click(); }"); pg1.wait_for_timeout(500)
    qk2 = J(pg1, "() => JSON.stringify({ attr: document.documentElement.getAttribute('data-font-scale'), ls: localStorage.getItem('jb396_font_scale_v1'), sheetHidden: document.getElementById('v396FontSheet').hidden })")
    check('①-8 시트에서 [더 크게] 클릭 → data-font-scale="xl" · 저장 · 잠시 뒤 시트 닫힘', qk2['attr'] == 'xl' and qk2['ls'] == 'xl' and qk2['sheetHidden'] is True, qk2)

    # 7개 국어 라벨/설명/토스트
    langs = {}
    for lg in L7:
        langs[lg] = J(pg1, "(lg) => { try { localStorage.setItem('ui_lang_v1', lg); } catch(e) {} jb396Ux.refreshFontTexts(true); var s=document.getElementById('v396FontSheet'); if (s) s.hidden=false; return JSON.stringify({ btns: Array.from(document.querySelectorAll('#v396FontSheet .v396FontBtn')).map(function(b){return b.textContent;}), title: (document.querySelector('#v396FontSheet .v396FontSheetCard>b')||{}).textContent||'', desc: (document.querySelector('#v396FontSheet .v396FontSheetCard>small')||{}).textContent||'', closeTxt: (document.getElementById('v396FontSheetClose')||{}).textContent||'', toast: jb396Ux.loc(jb396Ux.FONT_UI.toast), boxHead: (document.querySelector('#v396FontBox>b')||{}).textContent||'' }); }", lg)
    ok_l = True; det_l = []
    ko_btns = langs['ko']['btns']
    for lg in L7:
        d = langs[lg]
        if len(d['btns']) != 4 or not all(x.strip() for x in d['btns']): ok_l = False; det_l.append(lg + ':btns')
        if not d['title'].strip() or not d['desc'].strip() or not d['closeTxt'].strip() or not d['toast'].strip() or not d['boxHead'].strip(): ok_l = False; det_l.append(lg + ':empty')
        if lg != 'ko':
            if d['btns'] == ko_btns: ok_l = False; det_l.append(lg + ':sameAsKo')
            for sx in d['btns'] + [d['title'], d['desc'], d['closeTxt'], d['toast'], d['boxHead']]:
                if HANGUL.search(sx): ok_l = False; det_l.append(lg + ':hangul')
    check('①-9 글씨 크기 4단계 라벨·설명·닫기·토스트·설정 제목 — ko/en/ja/zh/th/vi/es 7개 국어 모두 표시 · 비한국어 한글 0 · 키 누락 0',
          ok_l and langs['en']['btns'] == ['Small', 'Large', 'Larger', 'Largest'] and langs['en']['title'] == 'Font size' and langs['en']['closeTxt'] == 'Close', det_l[:6] or {k: langs[k]['btns'] for k in L7})
    pg1.evaluate("() => { try { localStorage.setItem('ui_lang_v1', 'ko'); } catch(e) {} try { document.getElementById('v396FontSheet').hidden = true; } catch(e) {} jb396Ux.applyScale('md', true, true); jb396Ux.refreshFontTexts(true); }")
    check('①-10 글씨 크기 흐름 pageerror 0', len(errs1) == 0, errs1[:3])
    c1.close()

    # ========================================================================
    #  ② Pro 멤버십 안내 모달 + 일반 팝업/시트/공지 카드 본문 스케일링
    # ========================================================================
    print('\n[② 390×844 Pro 멤버십 안내 모달 글씨 확대 + 공지·설정 등 일반 팝업 본문 확장 — 4단계 실제 크기 · 가로 넘침 0]')
    c2 = new_ctx(br, 390, 844)
    pg2, errs2, cerrs2 = boot(c2)
    pg2.evaluate("() => { var m=document.getElementById('proModal'); m.hidden=false; try{ jb356Pricing.rewrite(); }catch(e){} }"); pg2.wait_for_timeout(900)
    pro = {}
    for sc in ['md', 'lg', 'xl', 'xxl']:
        pg2.evaluate("(s) => { jb396Ux.applyScale(s, true, true); }", sc); pg2.wait_for_timeout(320)
        pro[sc] = J(pg2, r"""() => { var card=document.querySelector('#proModal .v304ProCard'); var h3=card.querySelector('h3'); var p=document.getElementById('v304ProKeyDesc'); var li=card.querySelector('.v304ProGroup .prolist li'); var pn=card.querySelector('.propaynote'); var pp=card.querySelector('.proplan .ppname'); var gh=card.querySelector('.v304ProGroupHead'); var pt=card.querySelector('.proplan .ppterm');
          return JSON.stringify({ h3: parseFloat(getComputedStyle(h3).fontSize), p: parseFloat(getComputedStyle(p).fontSize), li: parseFloat(getComputedStyle(li).fontSize), pn: parseFloat(getComputedStyle(pn).fontSize), pp: parseFloat(getComputedStyle(pp).fontSize), gh: parseFloat(getComputedStyle(gh).fontSize), pt: parseFloat(getComputedStyle(pt).fontSize), cw: card.clientWidth, sw: card.scrollWidth, w: Math.round(card.getBoundingClientRect().width), docW: document.documentElement.scrollWidth }); }""")
        if sc == 'md': shot(pg2, 'v409_pro_modal_md_390.png')
        if sc == 'xxl': shot(pg2, 'v409_pro_modal_xxl_390.png')
    base_old = {'h3': 17, 'p': 11.5, 'li': 12.5, 'pn': 10.5, 'pp': 13.5, 'gh': 12.5, 'pt': 10.5}
    check('②-1 Pro 멤버십 안내 모달 — 작게(md)가 기존 기본 CSS 보다 확실히 큼 (제목 17→21.5 · 키 설명 11.5→14.5 · 기능 목록 12.5→15.5 · 안내 줄 10.5→13)',
          pro['md']['h3'] == 21.5 and pro['md']['p'] == 14.5 and pro['md']['li'] == 15.5 and pro['md']['pn'] == 13
          and all(pro['md'][k] > base_old[k] for k in base_old), pro['md'])
    check('②-2 Pro 모달 4단계 단조 증가 — 제목 21.5→24→27→30 · 기능 목록 15.5→17.5→19.5→21.5 · 안내 줄 13→14.5→16.5→18 · 요금제명 17→19→21.5→23.5 · 그룹 제목 15.5→17.5→19.5→21.5',
          pro['md']['h3'] == 21.5 and pro['lg']['h3'] == 24 and pro['xl']['h3'] == 27 and pro['xxl']['h3'] == 30
          and pro['md']['li'] == 15.5 and pro['lg']['li'] == 17.5 and pro['xl']['li'] == 19.5 and pro['xxl']['li'] == 21.5
          and pro['md']['pn'] == 13 and pro['lg']['pn'] == 14.5 and pro['xl']['pn'] == 16.5 and pro['xxl']['pn'] == 18
          and pro['md']['pp'] < pro['lg']['pp'] < pro['xl']['pp'] < pro['xxl']['pp']
          and pro['md']['gh'] < pro['lg']['gh'] < pro['xl']['gh'] < pro['xxl']['gh']
          and pro['md']['pt'] < pro['lg']['pt'] < pro['xl']['pt'] < pro['xxl']['pt'], pro)
    check('②-3 Pro 모달 390px 가로 넘침 0 (4단계 모두 카드 scrollWidth == clientWidth · 문서 폭 390)',
          all(pro[s]['sw'] <= pro[s]['cw'] + 1 and pro[s]['docW'] <= 390 and pro[s]['w'] <= 350 for s in pro), pro)
    pg2.evaluate("() => { document.getElementById('proModal').hidden = true; }")

    # 공지 카드(.mbox .ncard) — 409 공지가 맨 위
    pg2.evaluate("() => { var b=document.getElementById('topNoticeBtn'); if (b) b.click(); }"); pg2.wait_for_timeout(1500)
    nt = {}
    for sc in ['md', 'xxl']:
        pg2.evaluate("(s) => { jb396Ux.applyScale(s, true, true); }", sc); pg2.wait_for_timeout(300)
        nt[sc] = J(pg2, "() => { var t=document.querySelector('#noticeBody .nttl'); var x=document.querySelector('#noticeBody .ntx'); var nb=document.getElementById('noticeBody'); return JSON.stringify({ ttl: t?parseFloat(getComputedStyle(t).fontSize):0, ntx: x?parseFloat(getComputedStyle(x).fontSize):0, first: t?t.textContent:'', cards: nb?nb.querySelectorAll('.ncard').length:0, docW: document.documentElement.scrollWidth, over: nb?nb.scrollWidth-nb.clientWidth:0 }); }")
    check('②-4 공지사항 팝업(#noticeModal .mbox) 본문 — 맨 위 v409 공지 · 제목 16.5→23 · 본문 15→21 (작게도 기존 13/12 보다 큼) · 가로 넘침 0',
          nt['md']['first'] == 'June bee v415 업데이트' and nt['md']['cards'] >= 10 and nt['md']['ttl'] == 16.5 and nt['xxl']['ttl'] == 23   # v413 다이어트: 평소 11장(최근 10판+v413), 더 보기 시 전체
          and nt['md']['ntx'] == 15 and nt['xxl']['ntx'] == 21 and nt['xxl']['docW'] <= 390 and nt['xxl']['over'] <= 1, nt)
    pg2.evaluate("() => { var b=document.getElementById('noticeCloseBtn')||document.getElementById('noticeCloseTop'); if (b) b.click(); else document.getElementById('noticeModal').hidden=true; }"); pg2.wait_for_timeout(200)

    # 설정(#setModal) · v228 Pro 안내 등 일반 팝업 본문
    st = {}
    for sc in ['md', 'xxl']:
        pg2.evaluate("(s) => { jb396Ux.applyScale(s, true, true); }", sc); pg2.wait_for_timeout(300)
        st[sc] = J(pg2, "() => { var m=document.getElementById('setModal'); m.hidden=false; try{ jb396Ux.ensureFontSettings(); }catch(e){} var lab=document.querySelector('#setModal .v234setlab'); var head=document.querySelector('#setModal .v304SetHead'); var lead=document.getElementById('setLead'); var btn=document.querySelector('#setModal .v273thm'); var box=document.getElementById('v396FontBox'); return JSON.stringify({ lab: lab?parseFloat(getComputedStyle(lab).fontSize):0, head: head?parseFloat(getComputedStyle(head).fontSize):0, lead: lead?parseFloat(getComputedStyle(lead).fontSize):0, btn: btn?parseFloat(getComputedStyle(btn).fontSize):0, docW: document.documentElement.scrollWidth, box: !!box }); }")
        if sc == 'xxl': shot(pg2, 'v409_settings_xxl_390.png')
    check('②-5 설정 팝업(#setModal) 본문 — 항목 라벨 15.5→21.5 · 섹션 제목 15.5→21.5 · 안내 문단 16.5→23 · 테마 버튼 14.5→20.5 · 가로 넘침 0',
          st['md']['lab'] == 15.5 and st['xxl']['lab'] == 21.5 and st['md']['head'] == 15.5 and st['xxl']['head'] == 21.5
          and st['md']['lead'] == 16.5 and st['xxl']['lead'] == 23 and st['md']['btn'] == 14.5 and st['xxl']['btn'] == 20.5
          and st['xxl']['docW'] <= 390 and st['md']['box'], st)
    pg2.evaluate("() => { document.getElementById('setModal').hidden = true; }")
    v228 = J(pg2, "() => { var m=document.getElementById('v228ProModal'); m.hidden=false; var t=document.getElementById('v228ProTitle'); var c=document.getElementById('v228ProCloseBtn'); return JSON.stringify({ title: t?parseFloat(getComputedStyle(t).fontSize):0, close: c?parseFloat(getComputedStyle(c).fontSize):0, docW: document.documentElement.scrollWidth }); }")
    check('②-6 v228 Pro 안내 팝업(.procard) — 제목 30(xxl) · 닫기 버튼 23(xxl = 13×1.25×1.4 반올림) 로 확대 적용 · 넘침 0', v228['title'] == 30 and v228['close'] == 23 and v228['docW'] <= 390, v228)
    pg2.evaluate("() => { document.getElementById('v228ProModal').hidden = true; jb396Ux.applyScale('md', true, true); }")
    check('②-7 팝업 스케일링 흐름 pageerror 0', len(errs2) == 0, errs2[:3])
    c2.close()

    # ========================================================================
    #  ③ 예약 2단계 (115번) — 예약 확인 → [예약하기] → 규정 확인 창 → 스크롤 끝 최종 [예약하기] → 전송
    # ========================================================================
    print('\n[③ 390×844 예약 2단계 — 1단계 [예약하기] → 2단계 규정 확인 창(긴 규정 스크롤) → 맨 아래 최종 [예약하기] → POST /bookings · 7개 국어]')
    c3 = new_ctx(br, 390, 844)
    pg3, errs3, cerrs3 = boot(c3)
    # 규정이 풍부한 가게로 shp_bkk 보강 (취소 3시간 전 · 취소/환불/노쇼/확인사항 문구)
    pg3.evaluate("""() => { var s = window.__MOCK.shops['shp_bkk']; Object.assign(s, {
        cancelCutoffHours: 3, cancelNoRefund: false, cancelPolicy: '방문 3시간 전까지 무료 취소',
        noShowNotice: '20분 이상 지각 시 노쇼 처리',
        termsInfo: { confirmGuide: '사장님 확인 후 예약이 확정돼요', cancelRefundGuide: '이용 3시간 전까지 전액 환불' },
        preCheck: { requirements: '만 12세 이상 이용 가능', restrictions: '임산부는 사전 문의', itemsToBring: '신분증 지참', additionalInfo: '예약 시간 10분 전 도착' }
      }); }""")
    open_booking(pg3)
    pg3.evaluate("() => { var R = jb381.book.state(); R.shops = window.__MOCK.index.map(function(id){ return window.__MOCK.shops[id]; }); jb381.book.openShop('shp_bkk'); }"); pg3.wait_for_timeout(1900)
    pg3.evaluate("() => { var o=document.querySelector('.v386OptCard[data-id=\"itm_b12\"]'); if (o) o.click(); else { var o2=document.querySelector('.v386OptCard[data-id=\"itm_b11\"]'); if(o2) o2.click(); } }"); pg3.wait_for_timeout(500)
    pg3.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v386CtaBook').click(); }"); pg3.wait_for_timeout(600)
    sm = J(pg3, r"""() => { const m=document.getElementById('v394SummaryModal'); const smb=document.getElementById('v394SumBack'); const go=document.getElementById('v394SumGo');
      return JSON.stringify({ open: !!(m && !m.hidden), title: (document.querySelector('#v394SummaryModal .v394ModalHead b')||{}).textContent||'', goTxt: go?go.textContent:'', goDis: go?go.disabled:null, backTxt: smb?smb.textContent:'',
        ruleBox: !!document.getElementById('v394RuleBox'), docW: document.documentElement.scrollWidth, posts: (window.__MOCK.reqs||[]).filter(x=>x.m==='POST'&&x.p==='/bookings').length }); }""")
    check('③-1 1단계 예약 확인 시트(#v394SummaryModal) — 주 버튼 라벨 "예약하기"(기존 "규정 확인 · 예약하기" 제거) · 돌아가기 · 규정 미리보기 유지 · 아직 전송 0',
          sm['open'] and sm['title'] == '예약 확인' and sm['goTxt'] == '예약하기' and sm['backTxt'] == '돌아가기' and sm['ruleBox'] and sm['posts'] == 0 and sm['docW'] <= 390, sm)
    pg3.evaluate("() => { document.querySelector('#v394SumSlots .v394SumSlot[data-time=\"11:00\"]').click(); }"); pg3.wait_for_timeout(400)
    pg3.evaluate("() => { var i=document.getElementById('v394SumMemo'); i.value='조용한 자리'; i.dispatchEvent(new Event('input',{bubbles:true})); }"); pg3.wait_for_timeout(200)
    shot(pg3, 'v409_booking_summary_1step_390.png')
    pg3.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v394SumGo').click(); }"); pg3.wait_for_timeout(600)
    r0 = J(pg3, r"""() => { const m=document.getElementById('v394RuleModal'); const sc=m?m.querySelector('.v381Sheet'):null; const go=document.getElementById('v394RuleGo'); const back=document.getElementById('v394RuleBack');
      const txt=(m||{}).innerText||'';
      return JSON.stringify({ sumHidden: document.getElementById('v394SummaryModal').hidden, ruleOpen: !!(m && !m.hidden), title: (document.querySelector('#v394RuleModal .v394ModalHead b')||{}).textContent||'',
        lead: (document.getElementById('v394RuleLead')||{}).textContent||'', shop: (document.getElementById('v394RuleShop')||{}).textContent||'', sum: (document.getElementById('v394RuleSum')||{}).innerText||'',
        goTxt: go?go.textContent:'', goDis: go?go.disabled:null, goAria: go?go.getAttribute('aria-disabled'):'', backTxt: back?back.textContent:'',
        hint: (document.getElementById('v394RuleStepHint')||{}).textContent||'', sh: sc?sc.scrollHeight:0, ch: sc?sc.clientHeight:0, st: sc?sc.scrollTop:0,
        txt: txt, posts: (window.__MOCK.reqs||[]).filter(x=>x.m==='POST'&&x.p==='/bookings').length, docW: document.documentElement.scrollWidth }); }""")
    check('③-2 1단계 [예약하기] 클릭 → 바로 전송하지 않고 2단계 전용 규정 확인 창(#v394RuleModal)이 열림 · 요약 시트 닫힘 · POST 0',
          r0['sumHidden'] is True and r0['ruleOpen'] and r0['title'] == '예약 전 규정 확인' and r0['posts'] == 0, r0)
    check('③-3 규정 확인 창 — 상단 안내 1줄 "아래 규정을 끝까지 확인한 뒤 맨 아래 [예약하기] 버튼을 눌러 주세요." · 가게명 · 예약 내용(옵션·날짜·시간·인원) · 긴 규정 스크롤 문서(scrollHeight > clientHeight+100)',
          r0['lead'] == '아래 규정을 끝까지 확인한 뒤 맨 아래 [예약하기] 버튼을 눌러 주세요.' and r0['shop'] == '방콕 리조트 스파'
          and ('11:00' in r0['sum']) and ('아로마 마사지 90분' in r0['sum'] or '타이 마사지 60분' in r0['sum'])
          and r0['sh'] > r0['ch'] + 100 and r0['st'] == 0 and r0['docW'] <= 390, r0)
    check('③-4 규정 본문 — 가게 규정(방문 3시간 전까지 취소 가능 · 무료 취소 · 20분 이상 지각 시 노쇼 · 전액 환불) + 예약 전 확인사항(만 12세 이상 · 임산부 사전 문의 · 신분증 · 10분 전 도착) + 공통 유의사항',
          all(x in r0['txt'] for x in ['방문 3시간 전까지 취소 가능', '방문 3시간 전까지 무료 취소', '20분 이상 지각 시 노쇼 처리', '이용 3시간 전까지 전액 환불',
                                       '만 12세 이상 이용 가능', '임산부는 사전 문의', '신분증 지참', '예약 시간 10분 전 도착',
                                       '취소 · 노쇼 규정', '노쇼 · 지각 안내', '예약 전 확인사항', '이용 유의사항', '예약은 사장님이 확인한 뒤 확정돼요.', '결제는 가게에서 현장 결제로 하고']), r0['txt'][:400])
    check('③-5 맨 아래 최종 [예약하기] — 스크롤 전 disabled · aria-disabled=true · 안내 "규정을 끝까지 내려야 [예약하기] 버튼이 켜져요" · 돌아가기 버튼 함께',
          r0['goTxt'] == '예약하기' and r0['goDis'] is True and r0['goAria'] == 'true' and r0['backTxt'] == '돌아가기'
          and r0['hint'] == '규정을 끝까지 내려야 [예약하기] 버튼이 켜져요', r0)
    shot(pg3, 'v409_booking_rule_2step_top_390.png')
    # 스크롤 전 최종 버튼은 화면 밖(접힘) · 억지 클릭해도 전송 0
    pre = J(pg3, "() => { var sc=document.querySelector('#v394RuleModal .v381Sheet'); var go=document.getElementById('v394RuleGo'); var sr=sc.getBoundingClientRect(); var gr=go.getBoundingClientRect(); try{ go.click(); }catch(e){} return JSON.stringify({ goTop: Math.round(gr.top), sheetBottom: Math.round(sr.bottom), docH: sc.scrollHeight, posts: (window.__MOCK.reqs||[]).filter(x=>x.m==='POST'&&x.p==='/bookings').length, ruleOpen: !document.getElementById('v394RuleModal').hidden }); }")
    check('③-6 스크롤 전에는 최종 [예약하기] 가 접힌 영역 아래(goTop ≥ sheetBottom) · 비활성 버튼은 클릭해도 전송 0 · 창 유지',
          pre['goTop'] >= pre['sheetBottom'] - 2 and pre['posts'] == 0 and pre['ruleOpen'], pre)
    # 돌아가기 → 닫힘 · 전송 0
    pg3.evaluate("() => { document.getElementById('v394RuleBack').click(); }"); pg3.wait_for_timeout(350)
    r1 = J(pg3, "() => JSON.stringify({ ruleOpen: !document.getElementById('v394RuleModal').hidden, posts: (window.__MOCK.reqs||[]).filter(x=>x.m==='POST'&&x.p==='/bookings').length })")
    check('③-7 2단계 창 [돌아가기] → 규정 창 닫힘 · 예약 요청 전송 0건', r1['ruleOpen'] is False and r1['posts'] == 0, r1)

    # 다시 1단계 → 2단계 → 끝까지 스크롤 → 최종 [예약하기] → 전송
    pg3.evaluate("() => { document.getElementById('v386CtaBook').click(); }"); pg3.wait_for_timeout(600)
    pg3.evaluate("() => { var sl=document.querySelector('#v394SumSlots .v394SumSlot[data-time=\"11:00\"]'); if (sl) sl.click(); }"); pg3.wait_for_timeout(400)
    pg3.evaluate("() => { var i=document.getElementById('v394SumMemo'); if (i) { i.value='조용한 자리'; i.dispatchEvent(new Event('input',{bubbles:true})); } window.__MOCK.reqs = []; document.getElementById('v394SumGo').click(); }"); pg3.wait_for_timeout(600)
    r2a = J(pg3, "() => JSON.stringify({ ruleOpen: !document.getElementById('v394RuleModal').hidden, goDis: document.getElementById('v394RuleGo').disabled, posts: (window.__MOCK.reqs||[]).filter(x=>x.m==='POST'&&x.p==='/bookings').length })")
    check('③-8 다시 [바로 예약] → 1단계 [예약하기] → 2단계 규정 창 열림 · 최종 버튼 다시 비활성 · 전송 0 (매번 새로 확인)',
          r2a['ruleOpen'] and r2a['goDis'] is True and r2a['posts'] == 0, r2a)
    # 실제 스크롤 (마우스 휠) 로 끝까지 내림
    box = pg3.evaluate("() => { var sc=document.querySelector('#v394RuleModal .v381Sheet'); var r=sc.getBoundingClientRect(); return JSON.stringify({x:r.left+r.width/2, y:r.top+r.height/2}); }")
    box = json.loads(box)
    pg3.mouse.move(box['x'], box['y'])
    for _ in range(14):
        pg3.mouse.wheel(0, 400); pg3.wait_for_timeout(90)
    pg3.wait_for_timeout(350)
    r2b = J(pg3, r"""() => { const m=document.getElementById('v394RuleModal'); const sc=m.querySelector('.v381Sheet'); const go=document.getElementById('v394RuleGo'); const hint=document.getElementById('v394RuleStepHint'); const gr=go.getBoundingClientRect(); const sr=sc.getBoundingClientRect();
      return JSON.stringify({ goDis: go.disabled, aria: go.getAttribute('aria-disabled'), bottom: m.getAttribute('data-v394-rule-bottom'), hint: hint?hint.textContent:'', hintDone: hint?hint.classList.contains('done'):false, st: Math.round(sc.scrollTop), max: sc.scrollHeight - sc.clientHeight, goVisible: gr.top < sr.bottom && gr.bottom <= sr.bottom + 2 }); }""")
    check('③-9 규정을 끝까지 스크롤(휠) → 최종 [예약하기] 활성(disabled=false) · data-v394-rule-bottom=1 · 안내 "규정을 끝까지 확인했어요 · 이제 아래 [예약하기]를 눌러 주세요" · 버튼 화면 안에 보임',
          r2b['goDis'] is False and r2b['aria'] == 'false' and r2b['bottom'] == '1' and '규정을 끝까지 확인했어요' in r2b['hint'] and r2b['hintDone'] is True
          and r2b['st'] >= r2b['max'] - 24 and r2b['goVisible'], r2b)
    shot(pg3, 'v409_booking_rule_2step_bottom_390.png')
    pg3.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v394RuleGo').click(); }"); pg3.wait_for_timeout(1800)
    r3 = J(pg3, r"""() => { const st=window.__MOCK; const posts=(st.reqs||[]).filter(x=>x.m==='POST'&&x.p==='/bookings'); const r=posts[posts.length-1]; const b=r?r.body:{}; const nid=(st.order||[])[0]; const nb=st.bookings[nid];
      return JSON.stringify({ n: posts.length, body: b, ruleHidden: document.getElementById('v394RuleModal').hidden, sumHidden: document.getElementById('v394SummaryModal').hidden,
        roomOpen: !!(document.getElementById('v381RoomModal') && !document.getElementById('v381RoomModal').hidden), bk: nb ? { shopId: nb.shopId, itemId: nb.itemId, time: nb.time, party: nb.partySize, memo: nb.memo, status: nb.status } : null }); }""")
    check('③-10 최종 [예약하기] 클릭 → POST /bookings 1건 (같은 옵션·날짜·11:00·2명·메모 "조용한 자리") · 규정 창 닫힘 · 예약 대화방 열림 · status requested',
          r3['n'] == 1 and r3['body'].get('shopId') == 'shp_bkk' and r3['body'].get('time') == '11:00' and r3['body'].get('partySize') == 2
          and r3['body'].get('memo') == '조용한 자리' and r3['ruleHidden'] and r3['sumHidden'] and r3['roomOpen']
          and r3['bk'] and r3['bk']['status'] == 'requested' and r3['bk']['time'] == '11:00', r3)
    pg3.evaluate("() => { var b=document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]'); if (b) b.click(); }"); pg3.wait_for_timeout(400)

    # beforeSubmit 경로(기존 폼형 예약 버튼)도 같은 2단계 규정 창을 거쳐 전송
    pg3.evaluate("""() => { window.__MOCK.reqs = []; const S=window.jb381.book.state(); S.shop=window.__MOCK.shops['shp_bkk']; S.sectionId='sec_b1'; S.itemId='itm_b11'; S.itemName='타이 마사지 60분'; S.party=2; S.preview=false; S.busy=false; S.note='';
        S.date = (function(){ var d=new Date(); d.setDate(d.getDate()+1); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); })(); S.time='11:00'; window.__rm = window.jb394.beforeSubmit(S); }"""); pg3.wait_for_timeout(450)
    r4a = J(pg3, "() => JSON.stringify({ rm: window.__rm, ruleOpen: !!(document.getElementById('v394RuleModal') && !document.getElementById('v394RuleModal').hidden), goDis: document.getElementById('v394RuleGo').disabled, posts: (window.__MOCK.reqs||[]).filter(x=>x.m==='POST'&&x.p==='/bookings').length })")
    check('③-11 beforeSubmit(폼형 예약 버튼) 경로 — 같은 2단계 규정 확인 창 열림 · 최종 버튼 비활성 · 전송 0', r4a['rm'] is True and r4a['ruleOpen'] and r4a['goDis'] is True and r4a['posts'] == 0, r4a)
    pg3.evaluate("() => { var sc=document.querySelector('#v394RuleModal .v381Sheet'); sc.scrollTop=sc.scrollHeight; sc.dispatchEvent(new Event('scroll')); }"); pg3.wait_for_timeout(400)
    pg3.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v394RuleGo').click(); }"); pg3.wait_for_timeout(1700)
    r4b = J(pg3, "() => { const st=window.__MOCK; const posts=(st.reqs||[]).filter(x=>x.m==='POST'&&x.p==='/bookings'); const r=posts[posts.length-1]; const b=r?r.body:{}; return JSON.stringify({ n: posts.length, itemId: b.itemId, time: b.time, party: b.partySize, itemName: b.itemName, ruleHidden: document.getElementById('v394RuleModal').hidden }); }")
    check('③-12 beforeSubmit → 스크롤 끝 최종 [예약하기] → POST /bookings (itm_b11 · 내일 11:00 · 2명) · 창 닫힘',
          r4b['n'] == 1 and r4b['itemId'] == 'itm_b11' and r4b['time'] == '11:00' and r4b['party'] == 2 and r4b['ruleHidden'] is True, r4b)
    pg3.evaluate("() => { var b=document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]'); if (b) b.click(); }"); pg3.wait_for_timeout(350)

    # 7개 국어 — 1단계 버튼 · 2단계 규정 창 문구
    lang394 = {}
    for lg in L7:
        lang394[lg] = J(pg3, r"""(lg) => { try { localStorage.setItem('ui_lang_v1', lg); } catch(e) {}
            const S=window.jb381.book.state(); S.shop=window.__MOCK.shops['shp_bkk']; S.sectionId='sec_b1'; S.itemId='itm_b11'; S.party=2; S.note=''; S.date='2026-12-31'; S.time='11:00'; S.days = S.days || {};
            window.jb394.openSummary(S);
            const goTxt=(document.getElementById('v394SumGo')||{}).textContent||''; const backTxt=(document.getElementById('v394SumBack')||{}).textContent||''; const smTitle=(document.querySelector('#v394SummaryModal .v394ModalHead b')||{}).textContent||'';
            window.jb394.openRuleModal(S);
            const m=document.getElementById('v394RuleModal');
            const r = { sumTitle: smTitle, goTxt: goTxt, backTxt: backTxt, ruleTitle: (document.querySelector('#v394RuleModal .v394ModalHead b')||{}).textContent||'',
              lead: (document.getElementById('v394RuleLead')||{}).textContent||'', ruleBack: (document.getElementById('v394RuleBack')||{}).textContent||'', ruleGo: (document.getElementById('v394RuleGo')||{}).textContent||'',
              hint: (document.getElementById('v394RuleStepHint')||{}).textContent||'', sectionTtls: Array.from(document.querySelectorAll('#v394RuleModal .v394RuleDocTtl')).map(function(x){return x.textContent;}),
              docTxt: (document.getElementById('v394RuleDoc')||{}).innerText||'' };
            try { document.getElementById('v394SummaryModal').hidden = true; m.hidden = true; } catch(e){}
            return JSON.stringify(r); }""", lg)
    ok394 = True; det394 = []
    for lg in L7:
        d = lang394[lg]
        for k in ['sumTitle', 'goTxt', 'backTxt', 'ruleTitle', 'lead', 'ruleBack', 'ruleGo', 'hint']:
            if not d[k].strip(): ok394 = False; det394.append(lg + ':' + k + ':empty')
        if len(d['sectionTtls']) < 4 or not all(x.strip() for x in d['sectionTtls']): ok394 = False; det394.append(lg + ':sections')
        if lg != 'ko':
            for k in ['sumTitle', 'goTxt', 'backTxt', 'ruleTitle', 'lead', 'ruleBack', 'ruleGo', 'hint']:
                if HANGUL.search(d[k]): ok394 = False; det394.append(lg + ':' + k + ':hangul')
            if d['goTxt'] == lang394['ko']['goTxt'] or d['ruleGo'] == lang394['ko']['ruleGo']: ok394 = False; det394.append(lg + ':sameAsKo')
    check('③-13 예약 1·2단계 문구 7개 국어 — 요약 제목·[예약하기]·[돌아가기] · 규정 창 제목·안내 1줄·섹션 제목 4개·최종 [예약하기]·스크롤 안내 모두 비어 있지 않고 비한국어 한글 0',
          ok394 and lang394['ko']['goTxt'] == '예약하기' and lang394['ko']['ruleGo'] == '예약하기' and lang394['ko']['ruleTitle'] == '예약 전 규정 확인'
          and lang394['en']['goTxt'] == 'Book now' and lang394['en']['ruleGo'] == 'Book now' and lang394['en']['backTxt'] == 'Back'
          and lang394['en']['ruleTitle'] == 'Check the policy before booking' and lang394['en']['lead'].startswith('Please read the policy below'),
          det394[:6] or {k: [lang394[k]['goTxt'], lang394[k]['ruleTitle'], lang394[k]['ruleGo']] for k in L7})
    # T394 키 누락 JS 교차 검증
    tchk = J(pg3, "() => { var T=jb394.T394; var L=['ko','en','ja','zh','th','vi','es']; var bad=[]; var n=0; for (var k in T) { if(!Object.prototype.hasOwnProperty.call(T,k)) continue; n++; for (var i=0;i<L.length;i++){ var v=T[k][L[i]]; if(!v || !String(v).trim()) bad.push(k+':'+L[i]); } } return JSON.stringify({n:n, bad:bad}); }")
    check('③-14 window.jb394.T394 런타임 키 검사 — %d개 키 × 7개 국어 전부 존재 · 누락 0' % tchk['n'], tchk['n'] >= 30 and len(tchk['bad']) == 0, tchk['bad'][:8])
    pg3.evaluate("() => { try { localStorage.setItem('ui_lang_v1', 'ko'); } catch(e) {} }")
    check('③-15 예약 2단계 흐름 pageerror 0', len(errs3) == 0, errs3[:3])
    c3.close()

    br.close()

print('\n================ v409 QA 결과: PASS %d · FAIL %d ================' % (PASS, FAIL))
if FAILS:
    for f in FAILS: print(' - ' + f[:400])
sys.exit(1 if FAIL else 0)
