#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v426 검사 — June bee v426 (1.0.226 / versionCode 426) — 4대 카테고리별 오너 플랫폼 1차: 마사지·스파(massage) 전용 UX
  ① 업종별 쉬운 용어 치환 (massage 전용, 7개 국어): 섹션→룸 · 품목→코스 · 메뉴 등록→코스 등록 · 메뉴 추가→코스 추가 · 메뉴판 관리→코스 관리
  ② 마사지·스파 코스 속성 & 등록/수정 UI: 소요 시간 칩 30/45/60/90/120 + 직접 입력 · 강도 약하게/보통/강하게 · 팁 안내 자유 팁/포함됨/권장 팁 + 직접 입력 · 오일 메모
     · durationMin 은 기존 허용 필드(item.durationMin)로 PATCH, 강도·팁·오일은 localStorage(jb426_course_meta_v1) 보조 저장 (알 수 없는 필드 PATCH 0)
  ③ 예약 현황 컴팩트 표시: 소요 시간 · 요청 강도 배지(약/보통/강) · 종료 예상 시각(10:00~11:00) 1줄
  ④ 간편 POS: 헤더 날짜 컴팩트(01-01 잘림 0) · 코스 타일 소요 시간 + 가격 · [팁] 통화별 빠른 팁 프리셋 시트 즉시 합계 반영 · 예약 강도/오일 요청 1줄 요약
  ⑤ BeeChat [가게] 예약 카드: 코스명 · 소요 시간 · 강도 1줄 요약 칩
  ⑥ 비마사지 업종(tour/hotel/food) 비간섭 · 버전 1.0.226/426 · 미러 SHA · ES5 · 7개 국어 사전 누락 0
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v426_qa_bundle.py
"""
import hashlib, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
ALERTS = os.path.join(ROOT, 'modules', 'alerts')
SHOTS = '/workspace/work/v426-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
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
def J(pg, js): return json.loads(pg.evaluate("() => JSON.stringify(" + js + ")"))

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — 버전 1.0.226/426 · 미러 SHA · esprima ES5 · index.html 4289858 B · v426-loader · 7개 국어 사전 · 공지]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
v397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
v347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
v426 = rd(os.path.join(ROOT, 'modules/v426-massage.js'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))
v318 = rd(os.path.join(ROOT, 'modules/v318-stereo-tier.js'))
v326 = rd(os.path.join(ROOT, 'modules/v326-tune-panel.js'))
v417 = rd(os.path.join(ROOT, 'modules/v417-ux.js'))
v422 = rd(os.path.join(ROOT, 'modules/v422-ux.js'))

check('⓪-1 build.gradle.kts versionCode 426 · versionName "1.0.226"',
      re.search(r'versionCode\s*=\s*426\b', gradle) is not None and 'versionName = "1.0.226"' in gradle)
check('⓪-2 index.html 1.0.226 — 푸터 2곳 · V265_VERSION 226/426 · ver 폴백 226 · 1.0.225 0회 · %d B == 4,289,858 B(무증가)' % idx_bytes,
      html.count('June bee Version 1.0.226') == 2 and "var V265_VERSION = '1.0.' + '226', V265_VERSION_CODE = 426;" in html
      and "if(!ver) ver = '1.0.' + '226';" in html and '1.0.225' not in html and idx_bytes == 4289858, idx_bytes)
check('⓪-3 v160 1.0.226 (7) · v349 1.0.226 (7) · v342 1.0.226/426 · v397 fallback 1.0.226',
      v160.count('June bee Version 1.0.226') == 7 and v349.count('June bee Version 1.0.226') == 7
      and "var VERSION = '1.0.226', VERSION_CODE = 426;" in v342 and "return '1.0.226'; }" in v397)
check('⓪-4 v426-loader — v347-gems 에 v426Loader · v426-massage.js 로드 · v424Loader 뒤 · index.html 에 v426-massage.js/jb426Massage 인라인 0',
      'v426Loader' in v347 and "files = ['v426-massage.js']" in v347 and v347.find('v426Loader') > v347.find('v424Loader')
      and 'v426-massage.js' not in html and 'jb426Massage' not in html)
# 미러 SHA
mirror_bad = []
for rel in ['index.html', 'privacy.html', 'manifest.json', 'icon-192.png', 'icon-512.png']:
    a = os.path.join(ROOT, rel); b = os.path.join(ASSETS, rel)
    if not (os.path.exists(a) and os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append(rel)
for f in sorted(os.listdir(os.path.join(ROOT, 'modules'))):
    if not f.endswith('.js'): continue
    a = os.path.join(ROOT, 'modules', f); b = os.path.join(ASSETS, 'modules', f)
    if not (os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append('modules/' + f)
if os.path.isdir(ALERTS):
    for f in sorted(os.listdir(ALERTS)):
        a = os.path.join(ALERTS, f); b = os.path.join(ASSETS, 'modules', 'alerts', f)
        if not (os.path.exists(a) and os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append('modules/alerts/' + f)
check('⓪-5 루트 ↔ android assets 미러 SHA-256 일치 — index · privacy · manifest · 아이콘 · modules/*.js(v426-massage.js 포함) · alerts (0개 불일치)', not mirror_bad, mirror_bad[:6])
# ES5
bad_es5 = []
try:
    import esprima
    for f in sorted(os.listdir(os.path.join(ROOT, 'modules'))):
        if not f.endswith('.js'): continue
        try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
        except Exception as e: bad_es5.append(f + ':' + str(e)[:60])
    for i, b in enumerate(re.findall(r'<script(?![^>]*\bsrc=)(?![^>]*type="text/plain")[^>]*>(.*?)</script>', html, re.S)):
        try: esprima.parseScript(b)
        except Exception as e: bad_es5.append('index_inline_' + str(i) + ':' + str(e)[:60])
except ImportError:
    bad_es5.append('esprima missing')
check('⓪-6 esprima ES5 — modules/*.js 전체(v426-massage.js 포함) + index.html 인라인 스크립트 파싱 통과', not bad_es5, bad_es5[:5])
check('⓪-7 v426-massage.js 정적 표식 — jb426Massage · LS 메타 · 룸/코스 용어 · 코스 속성 · 통화별 팁 프리셋 · 날짜 컴팩트 · 가게 카드 칩',
      all(x in v426 for x in ['window.jb426Massage', "LS_META = 'jb426_course_meta_v1'", 'DUR_CHIPS = [30, 45, 60, 90, 120]', "STR_CODES = ['light', 'medium', 'strong']",
                              "TIP_CODES = ['free', 'included', 'recommend']", "if (cur === 'THB') return [50, 100, 200];", "if (cur === 'KRW') return [3000, 5000, 10000];",
                              "if (cur === 'USD') return [3, 5, 10];", 'return [5, 10, 20];', 'data-v426-massage', 'v426CourseAttr', 'v426BkMeta', 'v426ShopChip', 'v426TileDur',
                              'v426CartReq', 'v426TipSheet', "cur.slice(5)", "['메뉴 등록', t426('courseReg', l), 0]", "['섹션', t426('room', l), 0]", "['품목', t426('course', l), 0]"]))
# 7개 국어 사전 — T 객체 키마다 ko/en/ja/zh/th/vi/es 모두 존재 + t426() 참조 키 누락 0
t_missing = []
try:
    ti = v426.find('var T = {'); tj = v426.find('\n  };', ti)
    tblock = v426[ti:tj]
    keys = re.findall(r"^    ([a-zA-Z0-9_]+): \{ (.*) \},?$", tblock, re.M)
    defined = set(k for k, _ in keys)
    for k, body in keys:
        for lg in ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']:
            if not re.search(r"(^|[,{]\s*)" + lg + r":\s*'", body): t_missing.append(k + ':' + lg)
    used = set(re.findall(r"t426\('([a-zA-Z0-9_]+)'", v426))
    missing_used = sorted(used - defined)
except Exception as e:
    t_missing.append('parse:' + str(e)); missing_used = ['parse']; defined = set()
check('⓪-8 v426 7개 국어 사전 — %d개 키 전부 ko/en/ja/zh/th/vi/es 누락 0 · t426() 참조 키 누락 0' % len(defined), not t_missing and len(defined) >= 35 and not missing_used, (t_missing[:5], missing_used, len(defined)))
# 공지 — v426 카드가 맨 위 1장(7개 국어) · 바로 아래 v425 카드 유지
n_ok = True; n_det = []
try:
    nbody_i = notices.find('noticeBody:{')
    ko_part = notices[nbody_i:nbody_i + 9000]
    ttls = [('ko', 'June bee v426 업데이트'), ('en', 'June bee v426 update'), ('ja', 'June bee v426 アップデート'),
            ('zh', 'June bee v426 更新'), ('th', 'อัปเดต June bee v426'), ('vi', 'Cập nhật June bee v426'), ('es', 'Actualización June bee v426')]
    v425s = {'ko': 'June bee v425 업데이트', 'en': 'June bee v425 update', 'ja': 'June bee v425 アップデート', 'zh': 'June bee v425 更新',
             'th': 'อัปเดต June bee v425', 'vi': 'Cập nhật June bee v425', 'es': 'Actualización June bee v425'}
    esc_hdr = '<div class="ncard"><b class="nttl">'
    for lg, ttl in ttls:
        if notices.count(ttl) != 1: n_ok = False; n_det.append(lg + ':count')
        if (esc_hdr + ttl) not in notices: n_ok = False; n_det.append(lg + ':title')
        if notices.count(v425s[lg]) != 1: n_ok = False; n_det.append(lg + ':v425')
    n_ok = n_ok and ko_part.find('June bee v426 업데이트') < ko_part.find('June bee v425 업데이트') < ko_part.find('June bee v424 업데이트')
except Exception as e:
    n_ok = False; n_det.append(str(e))
check('⓪-9 notices.js — 맨 위에 v426 공지 카드 1장(7개 국어) 추가 · 바로 아래 v425·v424 카드 유지', n_ok and notices.count('June bee v426 업데이트') == 1 and notices.count('June bee v425 업데이트') == 1, n_det)
check('⓪-10 핵심 불변식 — 소음 문턱 -46dB · 증폭 3.2x · 일반 핸즈프리 무음 6초(6000ms) · 오너 5분(300000ms) · v425 글씨 크기 md 1.00/lg 1.12/xl 1.24/xxl 1.36 그대로',
      'gain: 3.2' in v326 and 'floorDb: -46' in v326 and 'var PAUSE_SILENCE_MS = 6000;' in v318 and 'var OWNER_PAUSE_SILENCE_MS = 300000;' in v318
      and 'html[data-font-scale="md"]{--v417fz:1.00}' in v417 and 'html[data-font-scale="xxl"]{--v417fz:1.36}' in v417
      and 'html[data-font-scale="md"] body > .wrap{width:100% !important' in v422)
# 변경 범위 — 비밀/구글 서비스/안드로이드 소스 무변경
def _git(*args): return subprocess.run(['git', '-C', ROOT] + list(args), capture_output=True, text=True, timeout=30).stdout.strip()
chg = _git('diff', '--name-only', '8f4551abaede61c8949d8c18ceb511967ed3e66c')
chg_set = set(x for x in chg.splitlines() if x.strip())
ALLOW = {'index.html', 'android/app/build.gradle.kts', 'android/app/src/main/assets/index.html',
         'modules/notices.js', 'modules/v160-i18n.js', 'modules/v342-beechat-error-report.js', 'modules/v347-gems.js', 'modules/v349-fixes.js', 'modules/v397-ux.js',
         'android/app/src/main/assets/modules/notices.js', 'android/app/src/main/assets/modules/v160-i18n.js', 'android/app/src/main/assets/modules/v342-beechat-error-report.js',
         'android/app/src/main/assets/modules/v347-gems.js', 'android/app/src/main/assets/modules/v349-fixes.js', 'android/app/src/main/assets/modules/v397-ux.js',
         'tests/v424_qa_bundle.py', 'tests/v425_qa_bundle.py'}
check('⓪-11 변경 범위 — 버전·공지·로더·테스트만 (google-services.json · MainActivity.kt · v417/v420/v421 · 시크릿 무변경)',
      chg_set <= ALLOW, sorted(chg_set - ALLOW))

# ============================================================================
#  공통 하네스
# ============================================================================
import v413_diet_bench as B
H = B.load_v410_harness()
MOCK_JS = H['MOCK_JS']
DATE_FIX = "(function(){ try { var OD=Date; var FIX=new OD('2027-01-01T15:30:00+09:00').getTime(); function D(){ if(!(this instanceof D)) return new OD(FIX).toString(); if(arguments.length===0) return new OD(FIX); return new (Function.prototype.bind.apply(OD,[null].concat(Array.prototype.slice.call(arguments))))(); } D.now=function(){ return FIX; }; D.parse=OD.parse; D.UTC=OD.UTC; D.prototype=OD.prototype; window.Date=D; } catch(e){} })();"

def close_popups(pg):
    try:
        pg.evaluate("() => { try{ localStorage.setItem('jb355_deals_pop_v1','2027-01-01'); localStorage.setItem('jb355_deals_bar_v1','2027-01-01'); var p=document.getElementById('v355DealsPop'); if(p) p.hidden=true; var n=document.getElementById('v382NudgeModal'); if(n) n.hidden=true; var q=document.getElementById('v341QrHint'); if(q) q.hidden=true; var hints=document.querySelectorAll('.v341qrHint,.v272logoHint'); for(var i=0;i<hints.length;i++) hints[i].style.display='none'; var sh=document.querySelectorAll('.v420Sheet'); for(var j=0;j<sh.length;j++) sh[j].hidden=true; var fd=document.querySelectorAll('.v420FirstDeal'); for(var k=0;k<fd.length;k++) fd[k].hidden=true; try{ if(window.jb420Ux && jb420Ux.first && typeof jb420Ux.first.close === 'function') jb420Ux.first.close(); }catch(eF){} }catch(e){} }")
    except Exception: pass

def shot(pg, name):
    try:
        close_popups(pg); pg.wait_for_timeout(220)
        pg.screenshot(path=os.path.join(SHOTS, name))
    except Exception as e: print('   [shot err]', name, str(e)[:120])

def boot_ctx(br, w, h, owner=True):
    ctx = br.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(DATE_FIX); ctx.add_init_script(H['BRIDGE']); ctx.add_init_script(H['INIT_JS'])
    ctx.add_init_script("try{ localStorage.setItem('jb420_first_closed_v1','2027-01-01'); localStorage.setItem('jb355_deals_pop_v1','2027-01-01'); localStorage.setItem('jb355_deals_bar_v1','2027-01-01'); }catch(e){}")
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS); pg.evaluate(H['MOCK2_JS'])
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(H['SEED_FN'], {'owner': owner}); pg.evaluate(H['SEED2_JS'], {'owner': owner})
    if owner:
        pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pg.wait_for_timeout(2500)
    close_popups(pg)
    return ctx, pg, errs

def set_cat(pg, cat, wait=800):
    pg.evaluate("(c) => { try { jb420Ux.cat.set(jb420Ux.cat.shopId(), c); } catch(e){} try { jb426Massage.tick(); } catch(e){} }", cat)
    pg.wait_for_timeout(wait); close_popups(pg)

def set_lang(pg, lg, wait=1500):
    pg.evaluate("(l) => { localStorage.setItem('ui_lang_v1', l); try { jb426Massage.tick(); } catch(e){} }", lg)
    pg.wait_for_timeout(wait)

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  A. 오너 태블릿 1280×800 · 3분할 (예약 현황 | BeeChat | 간편 POS)
    # ========================================================================
    print('\n[A. 오너 태블릿 1280×800 3분할 — v426 로드 · 비마사지 비간섭 · 마사지 용어/속성/카드/POS/팁/가게 카드]')
    ctx, pg, errs = boot_ctx(br, 1280, 800, owner=True)
    pg.evaluate("() => { try { if (!jb410OwnerMode.isOn()) jb410OwnerMode.setOn(true); } catch(e) {} }"); pg.wait_for_timeout(3400)
    r0 = J(pg, """(function(){ var p=document.getElementById('v417Pos'); return { v426: !!(window.jb426Massage && jb426Massage.version===426), css: !!document.getElementById('v426Css'),
        split: jb402TabletDesktop.isSplit(), preset: jb402TabletDesktop.preset(), slots: jb402TabletDesktop.slots.list(), posVis: jb417Ux.posVisible(), ownerOn: jb410OwnerMode.isOn(),
        cat: jb426Massage.cat(), massage: jb426Massage.isMassage(), chips: Array.prototype.map.call(p.querySelectorAll('#v419PosCats .v419Cat'), function(b){return b.textContent;}),
        date: (document.getElementById('v417PosDate')||{}).textContent||'', bkMeta: document.querySelectorAll('.v426BkMeta').length, shopChip: document.querySelectorAll('.v426ShopChip').length,
        tileDur: document.querySelectorAll('.v426TileDur').length, idxBytes: %d }; })()""" % idx_bytes)
    check('A-0 v426-massage 로드(version 426) · #v426Css · 오너 3분할 [예약 현황|BeeChat|간편 POS] · 카테고리 미선택 = 비마사지(변화 0) · pageerror 0',
          r0['v426'] and r0['css'] and r0['split'] and r0['preset'] == '3' and r0['slots'] == ['v389', 'ch3', 'pos'] and r0['posVis'] and r0['ownerOn'] is True
          and r0['cat'] == '' and r0['massage'] is False and '메뉴 등록' in r0['chips'] and '코스 등록' not in r0['chips'] and r0['date'] == '2027-01-01'
          and r0['bkMeta'] == 0 and r0['shopChip'] == 0 and r0['tileDur'] == 0 and len(errs) == 0, (r0, errs[:3]))
    # 비마사지 baseline 카드 높이 · 2열
    base0 = J(pg, """(function(){ var g=document.getElementById('v389BkList'); var hs={}; if (g) Array.prototype.forEach.call(g.querySelectorAll('.v389Bk'), function(c){ hs[c.getAttribute('data-v389-bk')] = Math.round(c.getBoundingClientRect().height); }); var c=g? g.querySelector('.v389Bk'):null; var gc=g? getComputedStyle(g).gridTemplateColumns:''; var cols=gc.split(' ').filter(Boolean).length;
      return { h: c? Math.round(c.getBoundingClientRect().height):0, hs: hs, cols: cols, n: g? g.querySelectorAll('.v389Bk').length:0 }; })()""")
    # 비마사지 업종 3종 비간섭
    ni_bad = []
    for cat in ['tour', 'hotel', 'food']:
        set_cat(pg, cat, 850)
        r = J(pg, """(function(){ var p=document.getElementById('v417Pos'); return { chips: Array.prototype.map.call(p.querySelectorAll('#v419PosCats .v419Cat'), function(b){return b.textContent;}),
            attr: p.getAttribute('data-v426-massage'), date: (document.getElementById('v417PosDate')||{}).textContent||'',
            bkMeta: document.querySelectorAll('.v426BkMeta').length, shopChip: document.querySelectorAll('.v426ShopChip').length, tileDur: document.querySelectorAll('.v426TileDur').length,
            cartReq: !!document.getElementById('v426CartReq'), sheet: !!(document.getElementById('v426TipSheet') && !document.getElementById('v426TipSheet').hidden) }; })()""")
        if not ('메뉴 등록' in r['chips'] and '코스 등록' not in r['chips'] and r['attr'] is None and r['date'] == '2027-01-01'
                and r['bkMeta'] == 0 and r['shopChip'] == 0 and r['tileDur'] == 0 and r['cartReq'] is False and r['sheet'] is False):
            ni_bad.append((cat, r))
    check('A-1 비마사지 업종(tour·hotel·food) 비간섭 — POS 「메뉴 등록」 유지 · 날짜 원문 그대로 · 예약 메타/가게 칩/타일 시간/장바구니 요약/팁 시트 0', not ni_bad, ni_bad[:2])
    pg.evaluate("() => { document.querySelector('#v419PosCats [data-v419-cat=\"__menu\"]').click(); }"); pg.wait_for_timeout(450)
    pg.evaluate("() => { var b=document.getElementById('v419MenuAddBtn'); if (b) b.click(); }"); pg.wait_for_timeout(450)
    tour_form = J(pg, """(function(){ return { attr: !!document.getElementById('v426CourseAttr'), add: (document.getElementById('v419MenuAddBtn')||{}).textContent||'', save: Array.prototype.map.call(document.querySelectorAll('#v419MenuAdd .v419MenuAddSave'), function(b){return b.textContent;}) }; })()""")
    check('A-2 비마사지(tour) 코스 등록 폼 — #v426CourseAttr 없음 · 버튼 「메뉴 추가」 그대로 ([메뉴 추가] 저장 버튼)', tour_form['attr'] is False and tour_form['add'] == '메뉴 추가' and tour_form['save'] == ['메뉴 추가'], tour_form)
    pg.evaluate("() => { var b=document.getElementById('v419MenuAddBtn'); if (b) b.click(); document.querySelector('#v419PosCats [data-v419-cat=\"sec_my\"]').click(); }"); pg.wait_for_timeout(500)

    # ---- 마사지 전환 ----
    print('\n[A-3 마사지 용어 치환 — 섹션→룸 · 품목→코스 · 메뉴 등록→코스 등록]')
    set_cat(pg, 'massage', 900)
    t0 = J(pg, """(function(){ var p=document.getElementById('v417Pos'); var chip=p.querySelector('#v421CatMenu'); var plus=document.getElementById('v421SecAddBtn');
      return { chips: Array.prototype.map.call(p.querySelectorAll('#v419PosCats .v419Cat'), function(b){return b.textContent;}), chipMenu: chip? chip.textContent:'', plusTitle: plus? plus.getAttribute('title'):'', plusAria: plus? plus.getAttribute('aria-label'):'',
        date: (document.getElementById('v417PosDate')||{}).textContent||'', dateTitle: (document.getElementById('v417PosDate')||{}).getAttribute('title')||'' }; })()""")
    check('A-3-1 마사지 전환 — POS 칩 「메뉴 등록」→「코스 등록」 · [+] title/aria 「새 룸 추가」 · 헤더 날짜 01-01 컴팩트(title 2027-01-01)',
          t0['chipMenu'] == '코스 등록' and '메뉴 등록' not in t0['chips'] and t0['plusTitle'] == '새 룸 추가' and t0['plusAria'] == '새 룸 추가' and t0['date'] == '01-01' and t0['dateTitle'] == '2027-01-01', t0)
    pg.evaluate("() => { document.querySelector('#v419PosCats [data-v419-cat=\"__menu\"]').click(); }"); pg.wait_for_timeout(550)
    t1 = J(pg, """(function(){ var p=document.getElementById('v417Pos'); var h=p.querySelector('.v419MngHead'); var hint=p.querySelector('.v419MngHint');
      return { head: h? h.innerText.replace(/\\n/g,' | '):'', add: (document.getElementById('v419MenuAddBtn')||{}).textContent||'', hint: hint? hint.textContent:'' }; })()""")
    check('A-3-2 [코스 등록] 탭 — 「코스 관리」 · 버튼 「코스 추가」', t1['head'].startswith('코스 관리') and t1['add'] == '코스 추가', t1)
    pg.evaluate("() => { document.getElementById('v421SecAddBtn').click(); }"); pg.wait_for_timeout(400)
    t2 = J(pg, """(function(){ var i=document.getElementById('v421SecName'); var g=document.getElementById('v421SecAddGo'); return { ph: i? i.getAttribute('placeholder'):'', go: g? g.textContent:'' }; })()""")
    check('A-3-3 [+] 새 섹션 폼 — 「새 룸 이름」 · 「룸 추가」', '새 룸 이름' in t2['ph'] and '섹션' not in t2['ph'] and t2['go'] == '룸 추가', t2)
    pg.evaluate("() => { var c=document.querySelector('#v421SecAdd [data-v421-sec-cancel]'); if (c) c.click(); }"); pg.wait_for_timeout(350)

    # ---- 7개 국어 용어 치환 (실시간 언어 전환) ----
    print('\n[A-4 7개 국어 실시간 전환 — 코스 등록 라벨 · 예약 강도/시간 라벨]')
    exp_reg = {'ko': '코스 등록', 'en': 'Courses', 'ja': 'コース登録', 'zh': '疗程登记', 'th': 'ลงทะเบียนคอร์ส', 'vi': 'Đăng ký gói', 'es': 'Cursos'}
    lang_bad = []
    for lg, exp in exp_reg.items():
        set_lang(pg, lg, 1500)
        r = J(pg, """(function(){ var chip=document.getElementById('v421CatMenu'); var m=document.querySelector('#v389BkList .v426BkMeta'); return { chip: chip? chip.textContent:'', meta: m? m.innerText.replace(/\\n/g,' '):'' }; })()""")
        if r['chip'] != exp: lang_bad.append((lg, r['chip'], exp))
    check('A-4-1 7개 국어 용어 치환 — [메뉴 등록] 칩이 언어별 코스 등록(ko/en/ja/zh/th/vi/es)으로 실시간 전환', not lang_bad, lang_bad)
    set_lang(pg, 'en', 1500)
    en_meta = J(pg, "(function(){ var m=document.querySelector('#v389BkList .v426BkMeta'); return m? m.innerText.replace(/\\n/g,' '):''; })()")
    check('A-4-2 영어 모드 예약 카드 메타 — 소요 시간 min 표기 · 강도 배지 · 종료 시각(예: 60 min Med 10:00~11:00)',
          ('60 min' in en_meta) and ('Med' in en_meta or 'Strong' in en_meta or 'Soft' in en_meta) and '~' in en_meta, en_meta)
    set_lang(pg, 'ja', 1500)
    ja_meta = J(pg, "(function(){ var m=document.querySelector('#v389BkList .v426BkMeta'); return m? m.innerText.replace(/\\n/g,' '):''; })()")
    check('A-4-3 일본어 모드 예약 카드 메타 — 60分 · 強さ 배지(中/強/弱) · 종료 시각', ('60分' in ja_meta) and ('~' in ja_meta) and any(x in ja_meta for x in ['中', '強', '弱']), ja_meta)
    set_lang(pg, 'ko', 1500)

    # ---- ② 코스 속성 등록/수정 ----
    print('\n[A-5 코스 속성 등록/수정 — 소요 시간 칩 · 강도 · 팁 안내 · 오일 메모 · 저장/재조회]')
    pg.evaluate("() => { document.querySelector('#v419PosCats [data-v419-cat=\"__menu\"]').click(); }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { var b=document.getElementById('v419MenuAddBtn'); if (b) b.click(); }"); pg.wait_for_timeout(500)
    f0 = J(pg, """(function(){ var f=document.getElementById('v419MenuAdd'); if(!f) return {open:false}; var a=document.getElementById('v426CourseAttr');
      return { open:true, attr: !!a, inForm: !!(a && f.contains(a)), namePh: (document.getElementById('v419MenuName')||{}).getAttribute('placeholder')||'', durPh: (document.getElementById('v419MenuDur')||{}).getAttribute('placeholder')||'',
        durChips: Array.prototype.map.call(f.querySelectorAll('.v426DurChip'), function(b){return b.textContent;}), strChips: Array.prototype.map.call(f.querySelectorAll('.v426StrChip'), function(b){return b.textContent+(b.classList.contains('on')?'*':'');}),
        tipChips: Array.prototype.map.call(f.querySelectorAll('.v426TipChip'), function(b){return b.textContent+(b.classList.contains('on')?'*':'');}), oil: !!document.getElementById('v426OilNote'), custom: !!document.getElementById('v426TipGuideCustom'),
        save: Array.prototype.map.call(f.querySelectorAll('.v419MenuAddSave'), function(b){return b.textContent;}), selAria: (document.getElementById('v419MenuSec')||{}).getAttribute('aria-label')||'' }; })()""")
    check('A-5-1 [코스 추가] 폼 — 이름 placeholder 「코스 이름…」 · #v426CourseAttr(폼 내부) · 소요 시간 칩 30/45/60/90/120분 · 직접 입력(분) · 강도 3칩(기본 보통) · 팁 안내 3프리셋(기본 자유 팁) + 직접 입력 · 오일 메모 · [코스 추가] · 룸 라벨',
          f0['open'] and f0['attr'] and f0['inForm'] and '코스 이름' in f0['namePh'] and '메뉴 이름' not in f0['namePh'] and f0['durPh'] == '직접 입력 (분)'
          and f0['durChips'] == ['30분', '45분', '60분', '90분', '120분'] and f0['strChips'] == ['약하게', '보통*', '강하게'] and f0['tipChips'] == ['자유 팁*', '포함됨', '권장 팁']
          and f0['oil'] and f0['custom'] and f0['save'] == ['코스 추가'] and f0['selAria'] == '룸', f0)
    pg.evaluate("""() => { window.__MOCK.reqs.length=0;
      document.querySelector('[data-v426-dur="90"]').click(); document.querySelector('[data-v426-str="strong"]').click(); document.querySelector('[data-v426-tipg="recommend"]').click();
      var oi=document.getElementById('v426OilNote'); oi.value='아로마 오일 선택 가능'; oi.dispatchEvent(new Event('input', {bubbles:true}));
      document.getElementById('v419MenuName').value='아로마 오일 90분'; document.getElementById('v419MenuPrice').value='700';
      window.__before = jb417Ux.pos.sections()[0].items.length; document.querySelector('[data-v419-menu-save]').click(); }""")
    pg.wait_for_timeout(900)
    a1 = J(pg, """(function(){ var its=jb417Ux.pos.sections()[0].items; var last=its[its.length-1]; var reqs=(window.__MOCK.reqs||[]).filter(function(r){ return r.m==='PATCH' && r.p==='/owner/shop'; }); var sent=null; try{ var its2=reqs[reqs.length-1].body.sections[0].items; sent=its2[its2.length-1]; }catch(e){}
      window.__newId = last? String(last.id||last.name):'';
      return { n: its.length, before: window.__before, name:last.name, price:last.price, dur:last.durationMin, sentDur: sent? sent.durationMin : null, sentKeys: sent? Object.keys(sent): [],
        formOpen: !!document.getElementById('v419MenuAdd'), meta: jb426Massage.meta.get('shp_my', last? (last.id||last.name):''), ls: localStorage.getItem('jb426_course_meta_v1') }; })()""")
    check('A-5-2 저장 — 소요 90분(item.durationMin=90 · PATCH에 durationMin 90) · 가격 700 · 강도 강하게 · 팁 권장 팁 · 오일 메모 → localStorage(jb426_course_meta_v1) 보조 저장 · 강도/팁/오일은 PATCH 미전송',
          a1['n'] == a1['before'] + 1 and a1['name'] == '아로마 오일 90분' and a1['price'] == 700 and a1['dur'] == 90 and a1['sentDur'] == 90
          and ('strength' not in a1['sentKeys']) and ('tipGuide' not in a1['sentKeys']) and ('oilNote' not in a1['sentKeys'])
          and a1['formOpen'] is False and a1['meta'] == {'durationMin': 90, 'strength': 'strong', 'tipGuide': 'recommend', 'oilNote': '아로마 오일 선택 가능'} and a1['ls'] and a1['meta']['strength'] == 'strong', a1)
    mng = J(pg, """(function(){ var row=document.querySelector('.v419MngRow[data-v419-mng*=\"'+window.__newId+'\"] .v426MngMeta426'); return row? row.textContent:''; })()""")
    check('A-5-3 [코스 관리] 목록 속성 요약 — 「강도 강 · 팁 안내 권장 팁 · 아로마 오일 선택 가능」', '강도 강' in mng and '권장 팁' in mng and '아로마 오일 선택 가능' in mng, mng)
    # 재조회 — 편집 열기
    pg.evaluate("() => { var row=document.querySelector('.v419MngRow[data-v419-mng*=\"'+window.__newId+'\"]'); var b=row? row.querySelector('[data-v419-edit]'):null; if (b) b.click(); }"); pg.wait_for_timeout(600)
    e0 = J(pg, """(function(){ var f=document.getElementById('v419MenuEdit'); var a=document.getElementById('v426CourseAttr'); if(!f) return {open:false};
      var onDur=Array.prototype.map.call(f.querySelectorAll('.v426DurChip.on'), function(b){return b.textContent;});
      return { open:true, name:(document.getElementById('v419MenuName')||{}).value||'', dur:(document.getElementById('v419MenuDur')||{}).value||'', onDur:onDur,
        onStr:Array.prototype.map.call(f.querySelectorAll('.v426StrChip.on'), function(b){return b.textContent;}), onTip:Array.prototype.map.call(f.querySelectorAll('.v426TipChip.on'), function(b){return b.textContent;}),
        oil:(document.getElementById('v426OilNote')||{}).value||'', save:Array.prototype.map.call(f.querySelectorAll('.v419MenuAddSave'), function(b){return b.textContent;}).slice(0,1) }; })()""")
    check('A-5-4 재조회(편집) — 이름·90분 칩·강하게·권장 팁·오일 메모가 그대로 채워짐 · [코스 저장]',
          e0['open'] and e0['name'] == '아로마 오일 90분' and e0['dur'] == '90' and e0['onDur'] == ['90분'] and e0['onStr'] == ['강하게'] and e0['onTip'] == ['권장 팁']
          and e0['oil'] == '아로마 오일 선택 가능' and e0['save'] == ['코스 저장'], e0)
    # 수정 저장
    pg.evaluate("""() => { window.__MOCK.reqs.length=0; document.querySelector('[data-v426-dur="60"]').click(); document.querySelector('[data-v426-str="light"]').click(); document.querySelector('[data-v426-tipg="free"]').click();
      var oi=document.getElementById('v426OilNote'); oi.value='라벤더 오일 선택 가능'; oi.dispatchEvent(new Event('input', {bubbles:true}));
      document.querySelector('[data-v419-menu-edit-save]').click(); }""")
    pg.wait_for_timeout(900)
    e1 = J(pg, """(function(){ var it=jb426Massage.course.findById(window.__newId); var reqs=(window.__MOCK.reqs||[]).filter(function(r){ return r.m==='PATCH' && r.p==='/owner/shop'; }); var sent=null; try{ var its2=reqs[reqs.length-1].body.sections[0].items; for(var i=0;i<its2.length;i++) if(String(its2[i].id)===window.__newId) sent=its2[i]; }catch(e){}
      return { dur: it? it.durationMin:null, sentDur: sent? sent.durationMin:null, sentKeys: sent? Object.keys(sent): [], meta: jb426Massage.meta.get('shp_my', window.__newId), editOpen: !!document.getElementById('v419MenuEdit') }; })()""")
    check('A-5-5 수정 저장 — 60분 · 약하게 · 자유 팁 · 라벤더 오일 메모로 갱신 · item.durationMin 60(PATCH) · 편집 폼 닫힘',
          e1['dur'] == 60 and e1['sentDur'] == 60 and ('strength' not in e1['sentKeys']) and e1['meta'] == {'durationMin': 60, 'strength': 'light', 'tipGuide': 'free', 'oilNote': '라벤더 오일 선택 가능'} and e1['editOpen'] is False, e1)
    # 직접 입력 (소요 시간 40분 · 팁 안내 직접 입력)
    pg.evaluate("() => { var b=document.getElementById('v419MenuAddBtn'); if (b) b.click(); }"); pg.wait_for_timeout(500)
    pg.evaluate("""() => { window.__MOCK.reqs.length=0; var di=document.getElementById('v419MenuDur'); di.value='40'; di.dispatchEvent(new Event('input', {bubbles:true}));
      var ci=document.getElementById('v426TipGuideCustom'); ci.value='팁은 자유롭게'; ci.dispatchEvent(new Event('input', {bubbles:true}));
      document.getElementById('v419MenuName').value='커스텀 코스'; document.getElementById('v419MenuPrice').value='500'; document.querySelector('[data-v419-menu-save]').click(); }""")
    pg.wait_for_timeout(900)
    c1 = J(pg, """(function(){ var s=jb417Ux.pos.sections()[0].items; var last=s[s.length-1]; window.__custId=String(last.id||last.name);
      return { name:last.name, dur:last.durationMin, meta: jb426Massage.meta.get('shp_my', last.id||last.name), formOpen: !!document.getElementById('v419MenuAdd') }; })()""")
    check('A-5-6 직접 입력 — 소요 시간 40분(직접 입력) · 팁 안내 직접 입력(custom:팁은 자유롭게) · 강도 기본 보통',
          c1['name'] == '커스텀 코스' and c1['dur'] == 40 and c1['formOpen'] is False
          and c1['meta'].get('durationMin') == 40 and c1['meta'].get('strength') == 'medium' and c1['meta'].get('tipGuide') == 'custom:팁은 자유롭게', c1)

    # ---- ④ 코스 타일 소요 시간 + 가격 ----
    print('\n[A-6 간편 POS — 코스 타일 소요 시간 · 헤더 날짜 안 잘림 · 장바구니 요청 1줄]')
    pg.evaluate("() => { jb417Ux.pos.setTab('pay'); jb417Ux.pos.setCat('sec_my'); }"); pg.wait_for_timeout(650)
    tl = J(pg, """(function(){ var p=document.getElementById('v417Pos'); var tiles=Array.prototype.map.call(p.querySelectorAll('.v419Tile'), function(t){ var d=t.querySelector('.v426TileDur'); return { txt:t.innerText.replace(/\\n/g,' | '), dur:d? d.textContent:'' }; });
      var d=document.getElementById('v417PosDate'); var head=p.querySelector('.v417PosHead'); var hr=d? d.getBoundingClientRect():null; var tr=null; try{ var hb=head.getBoundingClientRect(); }catch(e){}
      return { tiles: tiles, date: d? d.textContent:'', dateClipped: d? (d.scrollWidth > d.clientWidth+1):true, dateRight: hr? Math.round(hr.right):0, headRight: head? Math.round(head.getBoundingClientRect().right):0, posRight: Math.round(p.getBoundingClientRect().right), headTxt: head? head.innerText.replace(/\\n/g,' '):'' }; })()""")
    tmap = {t['txt'].split(' | ')[0]: t for t in tl['tiles']}
    check('A-6-1 코스 타일 — 소요 시간 배지(60분/90분/40분)와 가격이 함께 표시 (타이 마사지 60분 · 아로마 마사지 90분 · 커스텀 코스 40분)',
          any('400 THB' in t['txt'] and t['dur'] == '60분' for t in tl['tiles']) and any('600 THB' in t['txt'] and t['dur'] == '90분' for t in tl['tiles'])
          and any('500 THB' in t['txt'] and t['dur'] == '40분' for t in tl['tiles']), tl['tiles'])
    check('A-6-2 헤더 날짜 잘림 0 — 「%s」(01-01) · scrollWidth ≤ clientWidth · 헤더 오른쪽 ≤ POS 오른쪽 · 「2027-0」 미발생' % tl['date'],
          tl['date'] == '01-01' and tl['dateClipped'] is False and tl['dateRight'] <= tl['posRight'] and '2027-0' not in tl['headTxt'], tl)
    # 예약 손님 강도·오일 요청 메모 → 장바구니 상단 1줄
    pg.evaluate("() => { var b=null; var arr=jb389OwnerWin.state().bookings; for (var i=0;i<arr.length;i++) if (arr[i].bookingId==='bk_req1') b=arr[i]; if (b) b.memo='아로마 오일로 부탁해요 · 강하게 해주세요'; jb417Ux.pos.clearCart(); jb417Ux.pos.cartFromBooking('bk_req1'); }")
    pg.wait_for_timeout(700)
    cr = J(pg, """(function(){ var r=document.getElementById('v426CartReq'); var cart=document.getElementById('v419PosCart'); var card=document.querySelector('#v389BkList .v389Bk[data-v389-bk=\"bk_req1\"] .v426BkMeta');
      return { txt: r? r.textContent:'', first: !!(r && cart && r===cart.firstElementChild), h: r? Math.round(r.getBoundingClientRect().height):0,
        lines: r? r.innerText.split('\\n').length:0, bk: card? card.innerText.replace(/\\n/g,' '):'', sw: r? r.scrollWidth:0, cw: r? r.clientWidth:0 }; })()""")
    check('A-6-3 예약 손님 강도·오일 요청 메모 — 장바구니 맨 위 1줄 요약(「요청 · 강하게 · 아로마 오일로 부탁해요」) · 한 줄(높이 ≤ 22px) · 줄 수 증가 0',
          cr['first'] and ('요청' in cr['txt']) and ('강하게' in cr['txt']) and ('아로마' in cr['txt']) and cr['h'] <= 22 and cr['lines'] == 1, cr)
    check('A-6-4 예약 카드 요청 강도 배지 — bk_req1 메모(강하게) 반영 「강」(s-strong) · 60분 · 종료 10:00~11:00 한 줄',
          ('강' in cr['bk']) and ('60분' in cr['bk']) and ('10:00~11:00' in cr['bk']), cr['bk'])

    # ---- ③ 예약 카드 컴팩트 ----
    print('\n[A-7 예약 현황 컴팩트 표시 — 소요 시간 · 강도 배지 · 종료 예상 시각]')
    bk0 = J(pg, """(function(){ var g=document.getElementById('v389BkList'); var cards=Array.prototype.map.call(g.querySelectorAll('.v389Bk'), function(c){ var m=c.querySelector('.v426BkMeta'); var chips=m? m.querySelectorAll('.v426BkChip'):[];
        return { id:c.getAttribute('data-v389-bk'), h:Math.round(c.getBoundingClientRect().height), metaH:m? Math.round(m.getBoundingClientRect().height):-1, n:chips.length,
          dur:!!c.querySelector('.v426BkDur'), str:!!c.querySelector('.v426BkStr'), end:!!c.querySelector('.v426BkEnd'), txt:m? m.innerText.replace(/\\n/g,' '):'', sw:m? m.scrollWidth:0, cw:m? m.clientWidth:0 }; });
      var gc=getComputedStyle(g).gridTemplateColumns; return { cards: cards, cols: gc.split(' ').filter(Boolean).length, over: cards.filter(function(c){ return c.sw > c.cw+1; }).length }; })()""")
    check('A-7-1 모든 예약 카드에 1줄 메타 — 소요 시간(.v426BkDur) + 강도 배지(.v426BkStr) + 종료 예상 시각(.v426BkEnd) · 메타 높이 10~18px · 가로 넘침 0 · 3열 유지',
          len(bk0['cards']) >= 5 and all(c['dur'] and c['str'] and c['end'] and c['n'] == 3 and c['metaH'] >= 10 and c['metaH'] <= 18 and c['sw'] <= c['cw'] + 1 for c in bk0['cards'])
          and bk0['cols'] == 3 and bk0['over'] == 0, bk0)
    hmap = {c['id']: c['h'] for c in bk0['cards']}
    plain = ['bk_auto', 'bk_exp', 'bk_t3']
    deltas = [hmap[k] - base0['hs'][k] for k in plain if k in hmap and k in base0['hs']]
    check('A-7-2 카드 높이 증가 억제 — 메타 1줄 추가 후에도 카드 높이 증가 ≤ 24px (일반 카드 최대 +%dpx · 메타 높이 %dpx)' % (max(deltas) if deltas else -1, bk0['cards'][0]['metaH'] if bk0['cards'] else -1),
          len(deltas) == 3 and all(0 <= d <= 24 for d in deltas), (deltas, base0['hs'], hmap))
    s_auto = [c for c in bk0['cards'] if c['id'] == 'bk_auto']
    check('A-7-3 승인 예약(bk_auto 16:00) — 「60분 · 보통 · 16:00~17:00」 표기', len(s_auto) == 1 and '60분' in s_auto[0]['txt'] and '보통' in s_auto[0]['txt'] and '16:00~17:00' in s_auto[0]['txt'], s_auto)

    # ---- ④ [팁] 프리셋 시트 ----
    print('\n[A-8 간편 POS [팁] — 통화별 빠른 팁 프리셋 시트 · 즉시 합계 반영')
    pg.evaluate("() => { jb417Ux.pos.tipSet(0); jb417Ux.pos.clearCart(); jb417Ux.pos.cartFromBooking('bk_auto'); }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { document.getElementById('v419ActTip').click(); }"); pg.wait_for_timeout(500)
    ts0 = J(pg, """(function(){ var s=document.getElementById('v426TipSheet'); var c=document.getElementById('v419PosCart');
      var btns=Array.prototype.map.call(s? s.querySelectorAll('.v426TipBtn'): [], function(b){return b.textContent;});
      return { open: !!(s && !s.hidden), title: (s? (s.querySelector('.v426TipHead b')||{}).textContent:'')||'', cur: (s? (s.querySelector('.v426TipCur')||{}).textContent:'')||'',
        btns: btns, oldPanel: !!document.getElementById('v421TipPanel'), tipOpenC: jb417Ux.pos.C.tipOpen, input: !!document.getElementById('v426TipInput'), now: (document.getElementById('v426TipNow')||{}).textContent||'',
        sub: jb417Ux.pos.sub(), total: jb417Ux.pos.total(), cardW: s? Math.round(s.querySelector('.v426TipCard').getBoundingClientRect().width):0, vw: window.innerWidth }; })()""")
    check('A-8-1 [팁] 탭 → 빠른 팁 시트 열림(THB 50/100/200/없음 + 직접 입력) · v417 옛 인라인 팁 패널 안 열림 · 합계 800',
          ts0['open'] and ts0['title'] == '빠른 팁' and ts0['cur'] == 'THB' and ts0['btns'] == ['+50', '+100', '+200', '없음'] and ts0['oldPanel'] is False and ts0['tipOpenC'] is False
          and ts0['input'] and ts0['total'] == 800 and ts0['cardW'] <= ts0['vw'], ts0)
    pg.evaluate("() => { document.querySelector('#v426TipSheet [data-v426-tip=\"100\"]').click(); }"); pg.wait_for_timeout(500)
    ts1 = J(pg, """(function(){ var s=document.getElementById('v426TipSheet'); return { tip: jb417Ux.pos.tip(), total: jb417Ux.pos.total(), act: (document.getElementById('v419ActTip')||{}).textContent||'', pay: (document.getElementById('v419PosPay')||{}).textContent||'',
        now: (document.getElementById('v426TipNow')||{}).textContent||'', on: (s.querySelector('.v426TipBtn.on')||{}).textContent||'' }; })()""")
    check('A-8-2 프리셋 +100 탭 → 팁 100 · 합계 900 즉시 반영 · [팁] 버튼 +100 표시 · 결제 버튼 900 · 시트 현재 팁/합계 문구 갱신',
          ts1['tip'] == 100 and ts1['total'] == 900 and '+100' in ts1['act'] and '900' in ts1['pay'] and ('+100 THB' in ts1['now']) and ('900 THB' in ts1['now']) and ts1['on'] == '+100', ts1)
    pg.evaluate("() => { var i=document.getElementById('v426TipInput'); i.value='150'; document.getElementById('v426TipApply').click(); }"); pg.wait_for_timeout(450)
    ts2 = J(pg, "(function(){ return { tip: jb417Ux.pos.tip(), total: jb417Ux.pos.total(), now: (document.getElementById('v426TipNow')||{}).textContent||'' }; })()")
    check('A-8-3 직접 입력 150 + [적용] → 팁 150 · 합계 950', ts2['tip'] == 150 and ts2['total'] == 950 and '950 THB' in ts2['now'], ts2)
    pg.evaluate("() => { document.querySelector('#v426TipSheet [data-v426-tip=\"0\"]').click(); }"); pg.wait_for_timeout(450)
    ts3 = J(pg, "(function(){ return { tip: jb417Ux.pos.tip(), total: jb417Ux.pos.total() }; })()")
    check('A-8-4 「없음」 탭 → 팁 0 · 합계 800', ts3['tip'] == 0 and ts3['total'] == 800, ts3)
    # 통화별 프리셋 KRW · USD · 기타
    cur_res = {}
    for cur, exp in [('KRW', ['+3,000', '+5,000', '+10,000', '없음']), ('USD', ['+3', '+5', '+10', '없음']), ('JPY', ['+5', '+10', '+20', '없음'])]:
        pg.evaluate("(c) => { var w=jb389OwnerWin.state(); if (w && w.shop) w.shop.currency = c; jb426Massage.tip.close(); document.getElementById('v419ActTip').click(); }", cur)
        pg.wait_for_timeout(450)
        cur_res[cur] = J(pg, """(function(){ var s=document.getElementById('v426TipSheet'); return { cur:(s.querySelector('.v426TipCur')||{}).textContent||'', btns: Array.prototype.map.call(s.querySelectorAll('.v426TipBtn'), function(b){return b.textContent;}) }; })()""")
    pg.evaluate("() => { var w=jb389OwnerWin.state(); if (w && w.shop) delete w.shop.currency; }")
    okc = all(cur_res[c]['cur'] == c and cur_res[c]['btns'] == e for c, e in [('KRW', ['+3,000', '+5,000', '+10,000', '없음']), ('USD', ['+3', '+5', '+10', '없음']), ('JPY', ['+5', '+10', '+20', '없음'])])
    check('A-8-5 통화별 프리셋 — KRW 3,000/5,000/10,000 · USD 3/5/10 · 기타 통화(JPY) 기본 5/10/20 + 없음', okc, cur_res)
    pg.evaluate("() => { var b=document.querySelector('#v426TipSheet [data-v426-tip=\"5000\"]'); }")
    pg.evaluate("() => { jb426Massage.tip.close(); jb417Ux.pos.tipSet(0); }"); pg.wait_for_timeout(400)
    ts4 = J(pg, "(function(){ var s=document.getElementById('v426TipSheet'); return { hidden: !s || s.hidden, tip: jb417Ux.pos.tip() }; })()")
    check('A-8-6 시트 닫기 · 팁 0 복귀', ts4['hidden'] and ts4['tip'] == 0, ts4)

    # ---- ⑤ BeeChat [가게] 카드 ----
    print('\n[A-9 BeeChat [가게] 예약 카드 — 코스명 · 소요 시간 · 강도 1줄 칩]')
    sc = J(pg, """(function(){ var bks=jb389OwnerWin.state().bookings||[]; var bkRooms={}; for (var b=0;b<bks.length;b++) if (bks[b] && bks[b].roomId) bkRooms[String(bks[b].roomId)]=1;
      var rows=Array.prototype.slice.call(document.querySelectorAll('#v406ShopList .ch3-room')); var out=rows.map(function(r){ var c=r.querySelector('.v426ShopChip'); return { rid:r.getAttribute('data-v393-bkroom')||'', bk: !!bkRooms[r.getAttribute('data-v393-bkroom')||''], txt:c? c.textContent:'', h: c? Math.round(c.getBoundingClientRect().height):-1, sw:c? c.scrollWidth:0, cw:c? c.clientWidth:0, rh: Math.round(r.getBoundingClientRect().height) }; });
      var t3=null; for (var i=0;i<out.length;i++) if (out[i].rid==='br_t3') t3=out[i];
      var bkRows=out.filter(function(x){ return x.bk; });
      return { n: out.length, bkRows: bkRows.length, withChip: bkRows.filter(function(x){return x.txt;}).length, t3: t3, badH: out.filter(function(x){ return x.txt && (x.h > 16 || x.sw > x.cw+1); }).length, maxRh: Math.max.apply(null, out.map(function(x){return x.rh;})) }; })()""")
    check('A-9-1 모든 [가게] 예약 카드에 1줄 요약 칩 — 예: br_t3 「타이 마사지 60분 · 60분 · 보통」 · 높이 ≤ 16px · 넘침 0',
          sc['n'] >= 5 and sc['bkRows'] >= 5 and sc['withChip'] == sc['bkRows'] and sc['t3'] and sc['t3']['txt'] == '타이 마사지 60분 · 60분 · 보통' and sc['badH'] == 0, sc)
    sc2 = J(pg, "(function(){ var r=document.querySelector('#v406ShopList .ch3-room[data-v393-bkroom=\"br_req1\"] .v426ShopChip'); return r? r.textContent:''; })()")
    check('A-9-2 요청 메모(강하게) 반영 — br_req1 칩 「타이 마사지 60분 · 60분 · 강」', sc2 == '타이 마사지 60분 · 60분 · 강', sc2)

    # ---- 대표 스크린샷 (태블릿 3분할) ----
    pg.evaluate("() => { try{ var arr=jb389OwnerWin.state().bookings; for (var i=0;i<arr.length;i++) if (arr[i].bookingId==='bk_req1') arr[i].memo=''; jb389OwnerWin._render(); jb417Ux.pos.clearCart(); jb417Ux.pos.setTab('pay'); jb417Ux.pos.setCat('sec_my'); }catch(e){} }")
    pg.wait_for_timeout(700); close_popups(pg)
    shot(pg, 'v426_01_tablet_3split_1280.png')
    ss1 = J(pg, """(function(){ var p=document.getElementById('v417Pos'), w=document.getElementById('v389Win'), c=document.getElementById('ch3App'); function R(e){ if(!e) return null; var r=e.getBoundingClientRect(); return {l:Math.round(r.left), r:Math.round(r.right), t:Math.round(r.top), b:Math.round(r.bottom)}; }
      return { pos:R(p), win:R(w), ch3:R(c), date:(document.getElementById('v417PosDate')||{}).textContent||'', sw:document.documentElement.scrollWidth, vw:window.innerWidth }; })()""")
    check('A-10 태블릿 3분할 전체 화면 — POS·예약현황·BeeChat 세 칸 모두 화면 안 · 날짜 01-01 · 가로 넘침 0',
          ss1['pos'] and ss1['win'] and ss1['ch3'] and ss1['pos']['r'] <= 1280 and ss1['win']['l'] >= 0 and ss1['date'] == '01-01' and ss1['sw'] <= 1280, ss1)

    # ---- 마지막: 비마사지로 되돌리면 모두 제거 ----
    print('\n[A-11 마사지 → 비마사지 전환 정리(누수 0)')
    pg.evaluate("() => { try{ jb417Ux.pos.clearCart(); }catch(e){} }")
    set_cat(pg, 'tour', 1000)
    cl = J(pg, """(function(){ var p=document.getElementById('v417Pos'); return { attr:p.getAttribute('data-v426-massage'), date:(document.getElementById('v417PosDate')||{}).textContent||'', chips: Array.prototype.map.call(p.querySelectorAll('#v419PosCats .v419Cat'), function(b){return b.textContent;}),
      bkMeta: document.querySelectorAll('.v426BkMeta').length, shopChip: document.querySelectorAll('.v426ShopChip').length, tileDur: document.querySelectorAll('.v426TileDur').length, cartReq: !!document.getElementById('v426CartReq'),
      sheet: !!(document.getElementById('v426TipSheet') && !document.getElementById('v426TipSheet').hidden) }; })()""")
    check('A-11 비마사지 전환 후 — data-v426-massage 제거 · 날짜 원문 복귀 · POS 칩 「메뉴 등록」 · 메타/가게칩/타일시간/요청요약/팁시트 0',
          cl['attr'] is None and cl['date'] == '2027-01-01' and '메뉴 등록' in cl['chips'] and '코스 등록' not in cl['chips']
          and cl['bkMeta'] == 0 and cl['shopChip'] == 0 and cl['tileDur'] == 0 and cl['cartReq'] is False and cl['sheet'] is False, cl)
    check('A-12 pageerror 0 (태블릿 1280 전체 흐름)', len(errs) == 0, errs[:3])
    ctx.close()

    # ========================================================================
    #  B. 모바일 390×844 — 코스 등록 폼 · 빠른 팁 시트 스크린샷 + 넘침 0
    # ========================================================================
    print('\n[B. 모바일 390×844 — 코스 등록(소요 시간/강도/팁 안내) · 빠른 팁 시트 화면 확인]')
    ctxm, pgm, errsm = boot_ctx(br, 390, 844, owner=True)
    pgm.evaluate("() => { try { if (!jb410OwnerMode.isOn()) jb410OwnerMode.setOn(true); } catch(e) {} }"); pgm.wait_for_timeout(3000)
    pgm.evaluate("() => { try{ jb417Ux.posShow(true); }catch(e){} }"); pgm.wait_for_timeout(700)
    pgm.evaluate("() => { try{ if (!jb417Ux.pos.isMax()) jb417Ux.pos.maximize(); }catch(e){} }"); pgm.wait_for_timeout(800)
    set_cat(pgm, 'massage', 900)
    pgm.evaluate("() => { try{ jb417Ux.pos.setTab('pay'); }catch(e){} var b=document.querySelector('#v419PosCats [data-v419-cat=\"__menu\"]'); if (b) b.click(); }"); pgm.wait_for_timeout(600)
    pgm.evaluate("() => { var b=document.getElementById('v419MenuAddBtn'); if (b) b.click(); }"); pgm.wait_for_timeout(600)
    pgm.evaluate("() => { var b=document.querySelector('[data-v426-dur=\"60\"]'); if (b) b.click(); window.scrollTo(0,0); }"); pgm.wait_for_timeout(400)
    m0 = J(pgm, """(function(){ var f=document.getElementById('v419MenuAdd'); var a=document.getElementById('v426CourseAttr'); var pos=document.getElementById('v417Pos'); var q=function(s){ return document.querySelector(s); };
      function R(e){ if(!e) return null; var r=e.getBoundingClientRect(); return {l:Math.round(r.left), r:Math.round(r.right), t:Math.round(r.top), b:Math.round(r.bottom), w:Math.round(r.width)}; }
      return { open: !!f && !!a, vw: window.innerWidth, pos:R(pos), attr:R(a), attrSw: a? a.scrollWidth:0, attrCw: a? a.clientWidth:0,
        dur: Array.prototype.map.call(f.querySelectorAll('.v426DurChip'), function(b){ return {t:b.textContent, on:b.classList.contains('on'), r:R(b)}; }),
        str: Array.prototype.map.call(f.querySelectorAll('.v426StrChip'), function(b){ return b.textContent; }), tip: Array.prototype.map.call(f.querySelectorAll('.v426TipChip'), function(b){ return b.textContent; }),
        oil: !!document.getElementById('v426OilNote'), save: (q('#v419MenuAdd .v419MenuAddSave')||{}).textContent||'', sw: document.documentElement.scrollWidth }; })()""")
    chips_in = all(c['r'] and c['r']['l'] >= 0 and c['r']['r'] <= m0['vw'] for c in m0['dur'])
    check('B-1 390 모바일 코스 등록 — 속성 블록 표시 · 소요 시간 60분 칩 선택 · 칩 화면 안 · 가로 넘침 0(attr scrollWidth ≤ clientWidth) · [코스 추가]',
          m0['open'] and m0['attr'] and any(c['t'] == '60분' and c['on'] for c in m0['dur']) and chips_in and m0['attrSw'] <= m0['attrCw'] + 1 and m0['str'] == ['약하게', '보통', '강하게'] and m0['tip'] == ['자유 팁', '포함됨', '권장 팁'] and m0['oil'] and m0['save'] == '코스 추가' and m0['sw'] <= 390, m0)
    # 폼 스크롤 위치를 속성 블록이 보이게
    pgm.evaluate("() => { var a=document.getElementById('v426CourseAttr'); if (a && a.scrollIntoView) a.scrollIntoView({block:'center'}); }"); pgm.wait_for_timeout(300)
    shot(pgm, 'v426_02_course_modal_390.png')
    # 빠른 팁 시트
    pgm.evaluate("() => { try{ jb417Ux.pos.setTab('pay'); jb417Ux.pos.setCat('sec_my'); jb417Ux.pos.cartFromBooking('bk_auto'); }catch(e){} }"); pgm.wait_for_timeout(700)
    pgm.evaluate("() => { var t=document.getElementById('v419ActTip'); if (t) t.click(); }"); pgm.wait_for_timeout(600)
    pgm.evaluate("() => { var b=document.querySelector('#v426TipSheet [data-v426-tip=\"100\"]'); if (b) b.click(); }"); pgm.wait_for_timeout(500)
    m1 = J(pgm, """(function(){ var s=document.getElementById('v426TipSheet'); var card=s? s.querySelector('.v426TipCard'):null; function R(e){ if(!e) return null; var r=e.getBoundingClientRect(); return {l:Math.round(r.left), r:Math.round(r.right), t:Math.round(r.top), b:Math.round(r.bottom), w:Math.round(r.width)}; }
      var btns=Array.prototype.map.call(s? s.querySelectorAll('.v426TipBtn'): [], function(b){ return {t:b.textContent, r:R(b)}; });
      return { open: !!(s && !s.hidden), card:R(card), btns:btns, tip: jb417Ux.pos.tip(), total: jb417Ux.pos.total(), now:(document.getElementById('v426TipNow')||{}).textContent||'', sw: document.documentElement.scrollWidth, vw: window.innerWidth }; })()""")
    check('B-2 390 모바일 빠른 팁 시트 — THB 50/100/200/없음 · +100 선택 후 팁 100 · 합계 900 · 카드/버튼 화면 안 · 가로 넘침 0',
          m1['open'] and [b['t'] for b in m1['btns']] == ['+50', '+100', '+200', '없음'] and m1['tip'] == 100 and m1['total'] == 900 and '900 THB' in m1['now']
          and m1['card'] and m1['card']['l'] >= 0 and m1['card']['r'] <= 390 and all(b['r']['l'] >= 0 and b['r']['r'] <= 390 for b in m1['btns']) and m1['sw'] <= 390, m1)
    shot(pgm, 'v426_03_tip_preset_390.png')
    check('B-3 pageerror 0 (모바일 390 흐름)', len(errsm) == 0, errsm[:3])
    ctxm.close()
    br.close()

print('\n==== v426 QA 결과: PASS %d · FAIL %d ====' % (PASS, FAIL))
if FAIL:
    print('\nFAILS:')
    for f in FAILS: print('  - ' + f)
sys.exit(1 if FAIL else 0)
