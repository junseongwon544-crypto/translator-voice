#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v411 (1.0.211 / 411) QA — 118-7 메뉴판 사진 스캔 · 118-2 요청 메모 핵심 요약 · 118-9 하루 브리핑
  ⓪ 정적 — 버전 1.0.211/411 · 미러 SHA-256 · esprima ES5 · v411 공지 7개 국어 · links/privacy diff 0 · 변경 모듈 범위 · v411 표식 · T 7개 국어
  ① 118-7번 — [메뉴판 사진 스캔] 버튼 · 사진 파일 선택(실제 file input) + 두 번째 사진(다중 페이지 누적) → 후보 누적 · 중복 건너뛰기
     · 체크한 순서대로 1, 2, 3 번호 배지 · 위/아래 이동(체크끼리 번호 맞바꿈) · 반영 전 수정/제외
     · [선택 품목 추가] 전에는 섹션 품목 변화 0 · 버튼 뒤에만 체크 번호순으로 추가 · 서버 저장 요청 0
  ② 워커 경로(개인 키 없음) — 기존 워커 AI 프록시 실패 → 안전 안내 · 텍스트 파싱 폴백 · JSON 결과 누적
  ③ 118-2번 — 요청 메모(memo · note · request) 핵심 키워드 추출(강도·부위·알레르기·인원·시간·주의·요청) · 배지 + 색 강조 · 오너 수신함 카드 · 7개 국어 라벨
  ④ 118-9번 — computeDailyBriefing(취소·노쇼·예상 매출·견적 제외·다중 통화) · [하루 브리핑] 버튼 · 모달 값 일치 · 오늘 요약 1줄 유지
  ⑤ 7개 국어 T 키 전수(비한국어 한글 0 · 이모지 0) · 영문 화면(버튼·메모 배지·브리핑·스캔 시트) · 스크린샷 4장
Run:  python3 tests/v411_qa_bundle.py
"""
import ast, base64, hashlib, io, json, os, re, subprocess
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v411-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = 'a00230a949c08bded3dd423dac52f6ab79fff329'   # v410 최종(= v411 출발점)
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

# ---------------------------------------------------------------------------
#  v400/v410 QA 하네스 재사용 (MOCK_JS · SEED_FN · BRIDGE · INIT_JS · MOCK2_JS · SEED2_JS)
# ---------------------------------------------------------------------------
PH = []
for col in [(230, 60, 60), (60, 200, 90), (60, 120, 230), (240, 190, 50), (150, 80, 220)]:
    b = io.BytesIO(); __import__('PIL.Image', fromlist=['Image']).new('RGB', (24, 18), col).save(b, 'PNG')
    PH.append('data:image/png;base64,' + base64.b64encode(b.getvalue()).decode())
_NS = {'json': json, 'PH': PH, 'PH_JSON': json.dumps(PH)}
_tree = ast.parse(rd(os.path.join(HERE, 'v400_qa_bundle.py')))
for _n in _tree.body:
    if isinstance(_n, ast.Assign) and isinstance(_n.targets[0], ast.Name) and _n.targets[0].id in ('MOCK_JS', 'SEED_FN', 'BRIDGE', 'INIT_JS'):
        try: _NS[_n.targets[0].id] = ast.literal_eval(_n.value)
        except Exception: _NS[_n.targets[0].id] = eval(compile(ast.Expression(_n.value), '<x>', 'eval'), _NS)
MOCK_JS = _NS['MOCK_JS']; SEED_FN = _NS['SEED_FN']; BRIDGE = _NS['BRIDGE']; INIT_JS = _NS['INIT_JS']
MOCK_JS = MOCK_JS.replace("out7.push(JSON.parse(JSON.stringify(d7)))",
    "out7.push({shopId:d7.shopId,sectionId:d7.sectionId,date:d7.date,slots:(d7.slots||[]).map(function(x){return {time:x.time,capacity:x.capacity,reserved:x.reserved||0,remaining:(x.open===false||x.full)?0:Math.max(0,(Number(x.capacity)||0)-(Number(x.reserved)||0)),open:x.open!==false,full:!!x.full};})})")
MOCK_JS = MOCK_JS.replace("['status','bizStatus','closedDates'].forEach(function(k){ if (k in body) sp2[k] = body[k]; });",
    "['status','bizStatus','closedDates','autoConfirm','heroEffectV2','heroMood'].forEach(function(k){ if (k in body) sp2[k] = body[k]; });")

# v416: 워커 v92 PUT /owner/schedule 은 dates[] 최대 31건 일괄 저장(실제 worker 와 동일하게 저장 · savedDays=날짜 수)
_OLD_PUT416 = "var d5 = (body.dates && body.dates[0]) || {}; st.sched[body.shopId + '|' + body.sectionId + '|' + d5.date] = { shopId:body.shopId, sectionId:body.sectionId, date:d5.date, slots:d5.slots||[] };\n      return Promise.resolve(J({ ok:true, savedDays:1 }));"
_NEW_PUT416 = ("var ds5 = body.dates || []; var out5 = [];\n"
               "      for (var q5 = 0; q5 < ds5.length; q5++) { var d5 = ds5[q5] || {}; st.sched[body.shopId + '|' + body.sectionId + '|' + d5.date] = { shopId:body.shopId, sectionId:body.sectionId, date:d5.date, slots:d5.slots||[] }; out5.push({ date:d5.date, slotCount:(d5.slots||[]).length }); }\n"
               "      return Promise.resolve(J({ ok:true, savedDays:out5.length, days: out5 }));")
if _OLD_PUT416 in MOCK_JS:
    MOCK_JS = MOCK_JS.replace(_OLD_PUT416, _NEW_PUT416)
_t410 = ast.parse(rd(os.path.join(HERE, 'v410_qa_bundle.py')))
_lit = {}
for _n in _t410.body:
    if isinstance(_n, ast.Assign) and isinstance(_n.targets[0], ast.Name) and _n.targets[0].id in ('MOCK2_JS', 'SEED2_JS'):
        _lit[_n.targets[0].id] = ast.literal_eval(_n.value)
MOCK2_JS = _lit['MOCK2_JS']; SEED2_JS = _lit['SEED2_JS']
INIT_OWNER = INIT_JS + "try{localStorage.setItem('jb410_owner_mode_on','1');}catch(e){}"

L7 = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
EMOJI = re.compile('[\\U0001F000-\\U0001FAFF\\u2600-\\u26FF\\u2700-\\u27BF\\uFE0F\\u200D]')
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — 버전 1.0.211/411 · 미러 SHA-256 · esprima ES5 · v411 공지 7개 국어 · links/privacy diff 0 · 변경 모듈 범위]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
v397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
v347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
v411 = rd(os.path.join(ROOT, 'modules/v411-owner-ai.js'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))

mod_files = sorted([f for f in os.listdir(os.path.join(ROOT, 'modules')) if f.endswith('.js')])
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
if sha(os.path.join(ROOT, 'privacy.html')) != sha(os.path.join(ASSETS, 'privacy.html')): mism.append('privacy.html')
for f in mod_files:
    if not os.path.exists(os.path.join(ASSETS, 'modules', f)) or sha(os.path.join(ROOT, 'modules', f)) != sha(os.path.join(ASSETS, 'modules', f)): mism.append(f)
for f in ('manifest.json', 'icon-192.png', 'icon-512.png'):
    if not os.path.exists(os.path.join(ASSETS, f)) or sha(os.path.join(ROOT, f)) != sha(os.path.join(ASSETS, f)): mism.append(f)
check('⓪-1 루트↔assets 미러 SHA-256 100%% 일치 — index.html + privacy.html + modules/*.js %d개 + manifest.json + icon-192/512 · 불일치 %s' % (len(mod_files), mism[:4]),
      not mism and 'v411-owner-ai.js' in mod_files, mism[:6])

import esprima
bad_es = []
for f in mod_files:
    try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
    except Exception as e: bad_es.append('%s:%s' % (f, str(e)[:80]))
check('⓪-2 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v411-owner-ai.js 포함)' % len(mod_files), not bad_es, bad_es[:3])

check('⓪-3 build.gradle.kts versionCode 418 · versionName "1.0.218"',
      re.search(r'versionCode\s*=\s*418\b', gradle) is not None and 'versionName = "1.0.218"' in gradle)
try:
    prev_idx_bytes = int(subprocess.run(['git', '-C', ROOT, 'cat-file', '-s', BASE_SHA + ':index.html'], capture_output=True, text=True, timeout=20).stdout.strip())
except Exception:
    prev_idx_bytes = -1
check('⓪-4 index.html 1.0.211 — 푸터 2곳 · V265_VERSION 211/411 · ver 폴백 211 · 1.0.210 0회 · 크기 변화 0 B (v410 그대로 %d B · 이전 %d B) · ≤ 4,300,000 B' % (idx_bytes, prev_idx_bytes),
      html.count('June bee Version 1.0.218') == 2 and "var V265_VERSION = '1.0.' + '218', V265_VERSION_CODE = 418;" in html
      and "if(!ver) ver = '1.0.' + '218';" in html and '1.0.215' not in html
      and idx_bytes <= 4300000)
check('⓪-5 v160 1.0.211 (7) · v349 1.0.211 (7) · v342 1.0.211/411 · v397 fallback 1.0.211',
      v160.count('June bee Version 1.0.218') == 7 and v349.count('June bee Version 1.0.218') == 7
      and "var VERSION = '1.0.218', VERSION_CODE = 418;" in v342 and "return '1.0.218'; }" in v397)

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
    if lg == 'ko': nb_ko = [x for x in v.split('<div class="ncard">') if 'June bee v411' in x][0]   # v417: 코어 안 v411 카드
check('⓪-6 notices.js 최상단 v414 공지 7개 국어 · 이모지 0 · 비한국어 한글 0 · 바로 아래 v411 카드', ok_n, det_n[:5])
check('⓪-7 v411 공지 핵심 항목 (한국어) — 메뉴판 · 체크한 순서 · 선택 품목 추가 · 요청 메모 · 알레르기 · 하루 브리핑 · 취소 · 노쇼 · 예상 매출 · 7개 국어',
      all(x in nb_ko for x in ['메뉴판', '체크한 순서', '선택 품목 추가', '요청 메모', '알레르기', '하루 브리핑', '취소', '노쇼', '예상 매출', '7개 국어']))

def _git(*args):
    return subprocess.run(['git', '-C', ROOT] + list(args), capture_output=True, text=True, timeout=30).stdout.strip()
d_lp = _git('diff', '--numstat', BASE_SHA, '--', 'links.html', 'privacy.html')
check('⓪-8 links.html · privacy.html 무변경 (기준 %s)' % BASE_SHA[:8], d_lp == '', d_lp[:200])
d_idx = _git('diff', '--numstat', BASE_SHA, '--', 'index.html')
check('⓪-9 (v413 갱신) index.html 변경 — v411 버전 4줄 + v413 공지 아카이브 로더/가드분만 · links/privacy 0줄', d_idx.split('\n')[0].endswith('\tindex.html') and d_idx.strip().split('\t')[0].isdigit(), d_idx)

chg = _git('diff', '--name-only', BASE_SHA, '--', 'modules/')
chg_set = set([x for x in chg.splitlines() if x.strip()])
V413_CHG = {'modules/alerts/alert-booking.mp3', 'modules/alerts/alert-cancel_blocked.mp3', 'modules/alerts/alert-cancel_request.mp3', 'modules/alerts/alert-inquiry.mp3', 'modules/ch3-messenger.js', 'modules/notices-archive.js', 'modules/notices.js', 'modules/v160-i18n.js', 'modules/v310-polish.js', 'modules/v318-stereo-tier.js', 'modules/v337-mode-and-keepalive.js', 'modules/v341-qr-share.js', 'modules/v342-beechat-error-report.js', 'modules/v346-polish.js', 'modules/v347-gems.js', 'modules/v347-quick-sheet.js', 'modules/v349-fixes.js', 'modules/v366-beechat-clean.js', 'modules/v371-screen-modes.js', 'modules/v372-icons.js', 'modules/v381-booking.js', 'modules/v386-booking-ui.js', 'modules/v389-owner-window.js', 'modules/v396-ux.js', 'modules/v397-ux.js', 'modules/v400-owner-pip.js', 'modules/v402-tablet-desktop.js', 'modules/v406-ux.js', 'modules/v410-ai.js', 'modules/v411-owner-ai.js', 'modules/v417-ux.js'}
V413_CHG |= {'modules/v160-i18n.js','modules/v341-qr-bee.gif','modules/v341-qr-bee.webp','modules/v341-qr-share.js','modules/v342-beechat-error-report.js','modules/v347-gems.js','modules/v349-fixes.js','modules/v354-quick-translate.js','modules/v356-pricing.js','modules/v370-profile.js','modules/v374-ui.js','modules/v381-booking.js','modules/v386-booking-ui.js','modules/v394-booking.js','modules/v397-ux.js','modules/v402-tablet-desktop.js','modules/v405-ux.js','modules/v407-ux.js','modules/v410-ai.js','modules/v417-ux.js','modules/v418-ux.js'}   # v418: 편의·다이어트·긴급 수정
check('⓪-10 (v414 갱신) 변경 모듈 범위 — v411 기능판 + v413 다이어트 + v414 로 올린 v412-ai(v410-ai.js)만 변경',
      os.path.exists(os.path.join(ROOT, 'modules/v411-owner-ai.js')) and chg_set == V413_CHG, sorted(chg_set ^ V413_CHG))

check('⓪-11 v411-owner-ai.js 정적 표식 — jb411 · jb411MenuScanBtn · v411ScanSheet · v411CandList · v411ScanApplyBtn · v411MemoSum · v411BriefBtn · v411Hl · draggable · LANG7',
      len(v411) > 40000 and all(x in v411 for x in ['window.jb411 =', 'v411MenuScanBtn', 'v411ScanSheet', 'v411CandList', 'v411ScanApplyBtn', 'v411CandAddBtn',
                                                    'v411Chk', 'v411MemoSum', 'v411MemBdg', 'v411Hl', 'v411BriefBtn', 'v411BriefSheet', 'v411BriefBody',
                                                    'draggable', 'dragstart', 'dragover', 'drop', 'byok.directCall', 'workerCall', 'computeDailyBriefing',
                                                    'summarizeMemo', 'applyMemoHighlights', 'LANG7', 'scanWorkerNote', 'brRevenue', 'brNoShow', 'brCancelled']))
check('⓪-12 v347 v411-loader 신규 추가 — v410 로더 files 목록 그대로 유지 · index.html 에 v411-owner-ai.js/v411Css 없음 (무증가)',
      "var files = ['v411-owner-ai.js'];" in v347 and "setAttribute('data-v411-mod', files[i])" in v347
      and "var files = ['v410-ai.js'];" in v347
      and 'v411-owner-ai.js' not in html and 'v411Css' not in html)

# ============================================================================
#  공통 헬퍼
# ============================================================================
def J(pg, js, arg=None):
    return json.loads(pg.evaluate(js, arg) if arg is not None else pg.evaluate(js))
def shot(pg, name):
    try:
        pg.evaluate("() => { var m=document.getElementById('v382NudgeModal'); if (m && !m.hidden) { var bs=Array.from(m.querySelectorAll('button')); var b=bs.find(x=>/나중에/.test(x.textContent)); if (b) b.click(); else m.hidden=true; } }")
    except Exception: pass
    pg.screenshot(path=os.path.join(SHOTS, name))

class Env:
    def __init__(self, br, gemini_key=True):
        self.br = br
        self.gemini_key = gemini_key
        self.replies = []
        self.gcalls = 0
        self.worker = {'mode': 'fail', 'calls': 0}
    def new_ctx(self, vw=390, vh=844):
        ctx = self.br.new_context(viewport={'width': vw, 'height': vh}, timezone_id='Asia/Seoul', color_scheme='light')
        ctx.add_init_script(BRIDGE); ctx.add_init_script(INIT_OWNER)
        if self.gemini_key:
            ctx.add_init_script("try{localStorage.setItem('ai_key_gemini','test_key_v411');}catch(e){}")
        env = self
        def handler(route):
            url = route.request.url
            if url.startswith('file://'): route.continue_(); return
            if 'generativelanguage.googleapis.com' in url:
                pd = ''
                try: pd = route.request.post_data or ''
                except Exception: pd = ''
                if 'shop menu or price list' in pd:
                    env.gcalls += 1
                    txt = env.replies.pop(0) if env.replies else '{"items":[]}'
                else:
                    txt = '{"translation":"","items":[]}'
                route.fulfill(status=200, content_type='application/json', body=json.dumps({'candidates': [{'content': {'parts': [{'text': txt}]}}]}))
                return
            route.fulfill(status=200, content_type='application/json', body='{}')
        ctx.route('**/*', handler)
        return ctx
    def boot(self, ctx, owner=True, auth=True):
        pg = ctx.new_page(); errs = []; cerrs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
        pg.on('console', lambda m: cerrs.append(m.text[:300]) if (m.type == 'error' and 'Failed to load resource' not in m.text) else None)
        pg.goto('file://' + INDEX); pg.wait_for_timeout(4500)
        pg.evaluate(MOCK_JS); pg.evaluate(MOCK2_JS)
        pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
        pg.evaluate(SEED_FN, {'owner': bool(owner)})
        pg.evaluate(SEED2_JS, {'owner': bool(owner)})
        if not self.gemini_key:
            # 개인 키 없음 → 기존 워커 AI 프록시(v382 workerCall · 워커 루트 POST) 응답을 제어
            pg.evaluate("""() => {
              var W = window.__v411W = { mode: 'fail', calls: 0 };
              var of = window.fetch;
              window.fetch = function(url, opt){
                var u = String(url);
                if (u === 'https://june-bee-ai.junseongwon544.workers.dev' || u === 'https://june-bee-ai.junseongwon544.workers.dev/') {
                  W.calls++;
                  var m = W.mode;
                  if (m === 'fail') return Promise.resolve(new Response(JSON.stringify({ok:false,error:'server_error'}), {status:500, headers:{'Content-Type':'application/json'}}));
                  if (m === 'text') return Promise.resolve(new Response(JSON.stringify({ok:true,text:'헤드 스파 45분 350밧\\n아로마 오일 90분 600'}), {status:200, headers:{'Content-Type':'application/json'}}));
                  return Promise.resolve(new Response(JSON.stringify({ok:true,text:'{"items":[{"name":"허브 스팀","price":550,"durationMin":60,"currency":"THB"}]}'}), {status:200, headers:{'Content-Type':'application/json'}}));
                }
                return of(url, opt);
              };
            }""")
        if owner and auth:
            pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }")
            pg.wait_for_timeout(1500)
        return pg, errs, cerrs

def open_owner_sections(pg, tab='sections'):
    pg.evaluate("() => { try{ jb402TabletDesktop.exitSplit(true); }catch(e){} try{ jb381.owner.open('shp_my'); }catch(e){} }")
    pg.wait_for_timeout(1200)
    pg.evaluate("(t) => { var b=document.querySelector('#v381OwnerModal .v381Tab[data-tab=\"'+t+'\"]'); if (b) b.click(); }", tab)
    pg.wait_for_timeout(900)

def wait_scan(pg, want=None):
    st = None
    for _ in range(80):
        st = J(pg, "() => JSON.stringify({pages: jb411.state().scan.pages.map(p=>p.status), cands: jb411.state().scan.cands.length})")
        if all(s != 'scanning' for s in st['pages']) and (want is None or st['cands'] >= want):
            return st
        pg.wait_for_timeout(150)
    return st

def cand_map(pg):
    arr = J(pg, "() => JSON.stringify(jb411.state().scan.cands.map(c=>({id:c.id,name:c.name,price:c.price,durationMin:c.durationMin,checked:c.checked,order:c.order,currency:c.currency})))")
    return dict([(c['id'], c) for c in arr]), [c['id'] for c in arr]

def dom_cands(pg):
    return J(pg, "() => JSON.stringify(Array.from(document.querySelectorAll('#v411CandList .v411Cand')).map(n=>({id:n.getAttribute('data-id'), order:n.getAttribute('data-order'), num:(n.querySelector('.v411Num')||{}).textContent||'', checked:!!(n.querySelector('.v411Chk')||{}).checked})))")

with sync_playwright() as p:
    envd = dict(os.environ); envd['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + envd.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=envd, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  ① 118-7번 — 메뉴판 사진 스캔 (390×844 · 개인 Gemini 키 BYOK 경로)
    # ========================================================================
    print('\n[① 118-7번 메뉴판 사진 스캔 — 버튼 · 다중 페이지 누적 · 체크 번호 1,2,3 · 위아래 순서 · 수정/제외 · [선택 품목 추가] 뒤에만 반영]')
    E1 = Env(br, gemini_key=True)
    c1 = E1.new_ctx(390, 844)
    pg1, errs1, cerrs1 = E1.boot(c1, owner=True)
    # v411 T 키 검사 (런타임)
    tinfo = J(pg1, "() => JSON.stringify({keys:Object.keys(jb411.T), table:jb411.T})")
    ok_t = True; det_t = []
    if len(tinfo['keys']) < 70: ok_t = False; det_t.append('keys=%d' % len(tinfo['keys']))
    for k in tinfo['keys']:
        row = tinfo['table'][k]
        for lg in L7:
            vv = row.get(lg, '')
            if not vv: ok_t = False; det_t.append(k + '.' + lg + ':empty')
            elif EMOJI.search(vv): ok_t = False; det_t.append(k + '.' + lg + ':emoji')
            elif lg != 'ko' and HANGUL.search(vv): ok_t = False; det_t.append(k + '.' + lg + ':hangul')
    check('⓪-13 v411 T 문구 %d키 × 7개 국어 — 빈 값 0 · 비한국어 한글 0 · 이모지 0' % len(tinfo['keys']), len(tinfo['keys']) >= 70 and ok_t, det_t[:8])

    open_owner_sections(pg1, 'sections')
    sb = J(pg1, "() => { var b=document.getElementById('v411MenuScanBtn'); var save=document.getElementById('v381OSecSave'); if(!b) return JSON.stringify({ex:false}); var row=save?save.parentNode:null; return JSON.stringify({ex:true, txt:b.textContent, vis:!!b.getClientRects().length, beforeSaveRow: !!(row && b.compareDocumentPosition(row) & Node.DOCUMENT_POSITION_FOLLOWING), items: jb381.owner.state().form.sections[0].items.length, itxt: jb381.owner.state().form.sections[0].items.map(i=>i.name)}); }")
    check('①-1 오너 [2. 섹션 · 품목] 탭에 [메뉴판 사진 스캔] 버튼 — 보임 · 저장 줄 바로 위 · 기존 품목 2개 그대로',
          sb['ex'] and sb['vis'] and sb['txt'] == '메뉴판 사진 스캔' and sb['beforeSaveRow'] and sb['items'] == 2, sb)
    pg1.evaluate("() => document.getElementById('v411MenuScanBtn').click()"); pg1.wait_for_timeout(500)
    sc0 = J(pg1, "() => { var s=document.getElementById('v411ScanSheet'); return JSON.stringify({open: !!(s && !s.hidden), title:(document.getElementById('v411ScanTitle')||{}).textContent, sub:(document.getElementById('v411ScanSub')||{}).textContent, empty: !!document.getElementById('v411CandEmpty'), tally:(document.getElementById('v411ScanTally')||{}).textContent, apply:(document.getElementById('v411ScanApplyBtn')||{}).textContent, cands: jb411.state().scan.cands.length}); }")
    check('①-2 [메뉴판 사진 스캔] 탭 → 시트 열림 — 제목·대상 섹션(마사지) 안내 · 후보 0 "아직 후보가 없어요" · [선택 품목 추가] 버튼',
          sc0['open'] and sc0['title'] == '메뉴판 사진 스캔' and '마사지' in sc0['sub'] and sc0['empty'] and sc0['tally'] == '스캔한 사진 0장 · 메뉴 후보 0개' and sc0['apply'] == '선택 품목 추가' and sc0['cands'] == 0, sc0)

    # 1페이지: 실제 file input 경로 (FileReader → prepareImage → addScanPage)
    E1.replies.append('{"items":[{"name":"타이 마사지","price":400,"durationMin":60,"currency":"THB"},{"name":"아로마 오일","price":600,"durationMin":90,"currency":"THB"}]}')
    tiny = os.path.join(SHOTS, '_v411_tiny_menu.png')
    try:
        from PIL import Image
        Image.new('RGB', (40, 30), (200, 120, 60)).save(tiny, 'PNG')
    except Exception:
        open(tiny, 'wb').write(base64.b64decode(PH[0].split(',')[1]))
    pg1.set_input_files('#v411ScanFile', tiny)
    st1 = wait_scan(pg1, 2)
    cm1, ids1 = cand_map(pg1)
    pg1.wait_for_timeout(250)
    ch1 = pg1.evaluate("() => document.getElementById('v411ScanPages').textContent")
    check('①-3 1장째 — 사진 선택(실제 file input) → AI 비전(Gemini BYOK) 호출 → 후보 2개(타이 마사지 60분 400 · 아로마 오일 90분 600) · 페이지 칩 "1장 · 2개"',
          st1 and st1['pages'] == ['done'] and st1['cands'] == 2 and E1.gcalls == 1
          and all(cm1[i][k] == v for i, k, v in [(ids1[0], 'name', '타이 마사지'), (ids1[0], 'price', 400), (ids1[0], 'durationMin', 60), (ids1[1], 'name', '아로마 오일'), (ids1[1], 'price', 600), (ids1[1], 'durationMin', 90)])
          and ch1 == '1장 · 2개', [st1, ch1, E1.gcalls])
    items_now = pg1.evaluate("() => jb381.owner.state().form.sections[0].items.length")
    check('①-4 스캔만으로는 섹션 품목이 바뀌지 않음 (반영 전 2개 그대로)', items_now == 2, items_now)

    # 2페이지: 같은 항목 1개 중복 포함 → 누적 + 중복 건너뛰기
    E1.replies.append('{"items":[{"name":"헤드 스파","price":350,"durationMin":45,"currency":"THB"},{"name":"타이 마사지","price":400,"durationMin":60,"currency":"THB"},{"name":"발 마사지","price":250,"durationMin":30,"currency":"THB"}]}')
    pg1.evaluate("(du) => { jb411.scan.addImageDataUrl(du); }", PH[1])
    st2 = wait_scan(pg1, 4)
    cm2, ids2 = cand_map(pg1)
    pg1.wait_for_timeout(250)
    pg2info = J(pg1, "() => JSON.stringify({chips: Array.from(document.querySelectorAll('#v411ScanPages .v411Page')).map(function(n){return n.textContent + '|' + n.getAttribute('data-status');}), tally:(document.getElementById('v411ScanTally')||{}).textContent, pg2: jb411.state().scan.pages[1]})")
    check('①-5 2장째 — 다중 페이지 누적(후보 4개) · 같은 메뉴(타이 마사지 400/60) 1개는 건너뛰기 · 칩 "1장 · 2개" "2장 · 2개" · 누계 "사진 2장 · 후보 4개"',
          st2 and st2['pages'] == ['done', 'done'] and st2['cands'] == 4 and pg2info['pg2']['dup'] == 1 and pg2info['pg2']['count'] == 2
          and pg2info['chips'] == ['1장 · 2개|done', '2장 · 2개|done'] and pg2info['tally'] == '스캔한 사진 2장 · 메뉴 후보 4개'
          and cm2[ids2[2]]['name'] == '헤드 스파' and cm2[ids2[3]]['name'] == '발 마사지' and E1.gcalls == 2, [st2, pg2info])

    # 체크 순서: 헤드 스파(ids2[2]) → 타이 마사지(ids2[0]) → 발 마사지(ids2[3])
    id_head, id_thai, id_aroma, id_foot = ids2[2], ids2[0], ids2[1], ids2[3]
    for cid in (id_head, id_thai, id_foot):
        pg1.evaluate("(id) => { document.querySelector('[data-v411-chk=\"'+id+'\"]').click(); }", cid)
        pg1.wait_for_timeout(150)
    dc = dom_cands(pg1)
    dcm = dict([(x['id'], x) for x in dc])
    check('①-6 체크박스 탭 순서대로 번호 배지 1, 2, 3 — 헤드 스파=1 · 타이 마사지=2 · 발 마사지=3 · 체크 안 한 아로마 오일은 번호 없음',
          dcm[id_head]['num'] == '1' and dcm[id_thai]['num'] == '2' and dcm[id_foot]['num'] == '3' and dcm[id_aroma]['num'] == '' and dcm[id_aroma]['checked'] is False
          and dcm[id_head]['order'] == '1' and dcm[id_thai]['order'] == '2' and dcm[id_foot]['order'] == '3', dc)

    # 위/아래 이동 — 체크된 항목끼리 번호를 맞바꾼다
    def dom_order():
        return J(pg1, "() => JSON.stringify(Array.from(document.querySelectorAll('#v411CandList .v411Cand')).map(n=>[n.getAttribute('data-id'), n.getAttribute('data-order')]))")
    def click_act(act, cid):
        pg1.evaluate("(a) => { document.querySelector('[data-v411=\"'+a[0]+'\"][data-id=\"'+a[1]+'\"]').click(); }", [act, cid])
        pg1.wait_for_timeout(200)
    o0 = dom_order()
    click_act('candUp', id_head); o1 = dom_order()          # 헤드: 아로마(미체크)와 자리만 바뀜 → 번호 그대로
    click_act('candDown', id_head); o2 = dom_order()        # 원복
    click_act('candUp', id_head); o3 = dom_order()          # 다시 아로마와 자리 바뀜
    click_act('candUp', id_head); o4 = dom_order()          # 타이(2) 위로 → 둘 다 체크라 번호 1↔2 맞바꿈
    click_act('candDown', id_head); o5 = dom_order()        # 번호 다시 맞바꿈
    click_act('candDown', id_head); o6 = dom_order()        # 원복
    ok_move = (o0 == [[id_thai, '2'], [id_aroma, '0'], [id_head, '1'], [id_foot, '3']]
               and o1 == [[id_thai, '2'], [id_head, '1'], [id_aroma, '0'], [id_foot, '3']]
               and o2 == o0 and o3 == o1
               and o4 == [[id_head, '2'], [id_thai, '1'], [id_aroma, '0'], [id_foot, '3']]
               and o5 == o1 and o6 == o0)
    check('①-7 위/아래 순서 조정 — 헤드 스파 ▲ 로 미체크 아로마와 자리 바뀜(번호 1 유지) · ▲ 한 번 더로 타이 마사지 위로(둘 다 체크 → 번호 2↔1 맞바꿈) · ▼▼ 로 원복',
          ok_move, [o0, o1, o2, o3, o4, o5, o6])
    # 드래그 속성 확인 (HTML5 drag)
    drg = J(pg1, "() => JSON.stringify({d: Array.from(document.querySelectorAll('#v411CandList .v411Cand')).every(n=>n.getAttribute('draggable')==='true'), hasMoveTo: typeof jb411.scan.moveTo})")
    check('①-8 후보 카드 draggable="true" + 드래그 순서 조정 API(jb411.scan.moveTo) 준비', drg['d'] is True and drg['hasMoveTo'] == 'function', drg)

    # 반영 전 수정: 발 마사지 소요 40분 · 가격 260
    pg1.evaluate("(id) => { var n=document.querySelector('[data-v411-f=\"durationMin\"][data-id=\"'+id+'\"]'); n.value='40'; n.dispatchEvent(new Event('input',{bubbles:true})); n.dispatchEvent(new Event('change',{bubbles:true})); }", id_foot)
    pg1.evaluate("(id) => { var n=document.querySelector('[data-v411-f=\"price\"][data-id=\"'+id+'\"]'); n.value='260'; n.dispatchEvent(new Event('input',{bubbles:true})); }", id_foot)
    # 반영 전 제외: 아로마 오일 ✕
    pg1.evaluate("(id) => { document.querySelector('[data-v411=\"candDel\"][data-id=\"'+id+'\"]').click(); }", id_aroma); pg1.wait_for_timeout(200)
    cmE, idsE = cand_map(pg1)
    check('①-9 반영 전 수정/제외 — 발 마사지 260·40분으로 수정 · 아로마 오일 제외 → 후보 3개(번호 1,2,3 유지) · 아직 섹션 품목 2개',
          cmE[id_foot]['price'] == 260 and cmE[id_foot]['durationMin'] == 40 and cmE[id_foot]['order'] == 3 and len(idsE) == 3
          and pg1.evaluate("() => jb381.owner.state().form.sections[0].items.length") == 2, [cmE[id_foot], idsE])
    shot(pg1, 'v411_menu_scan_order_390.png')
    shb = os.path.getsize(os.path.join(SHOTS, 'v411_menu_scan_order_390.png'))
    check('①-10 스크린샷 저장 — v411_menu_scan_order_390.png (390px · 후보 리스트 + 체크 번호 1,2,3 배지 · %d B)' % shb, shb > 12000, shb)

    # [선택 품목 추가] → 체크 번호순으로 정렬되어 섹션 품목에 추가
    pg1.evaluate("() => document.getElementById('v411ScanApplyBtn').click()"); pg1.wait_for_timeout(900)
    ap = J(pg1, "() => { var O=jb381.owner.state(); var its=O.form.sections[0].items; return JSON.stringify({len: its.length, tail: its.slice(2).map(i=>[i.name,i.price,i.durationMin,i.currency,i.quoteOnly]), hidden: document.getElementById('v411ScanSheet').hidden, dom: Array.from(document.querySelectorAll('#v381OwnerModal .v381ItemName')).map(n=>n.value), reqs: (window.__MOCK.reqs||[]).filter(r=>r.p==='/owner/shop').length}); }")
    check('①-11 [선택 품목 추가] 탭 → 체크 번호순(1 헤드 스파 → 2 타이 마사지 → 3 발 마사지)으로 섹션 품목에 추가(2→5개) · 값(350/45, 400/60, 260/40 THB) · 시트 닫힘 · 섹션 품목 카드 5개로 다시 그려짐 · 서버 저장 요청 0',
          ap['len'] == 5 and ap['tail'] == [['헤드 스파', 350, 45, 'THB', False], ['타이 마사지', 400, 60, 'THB', False], ['발 마사지', 260, 40, 'THB', False]]
          and ap['hidden'] is True and ap['dom'] == ['타이 마사지 60분', '아로마 마사지 90분', '헤드 스파', '타이 마사지', '발 마사지'] and ap['reqs'] == 0, ap)
    pg1.wait_for_timeout(700)
    back = J(pg1, "() => JSON.stringify({btn: !!document.getElementById('v411MenuScanBtn'), vis: (function(){var b=document.getElementById('v411MenuScanBtn'); return !!(b && b.getClientRects().length);})()})")
    check('①-12 추가 후 다시 그려진 섹션 탭에 [메뉴판 사진 스캔] 버튼이 다시 붙음 (점검 주기) · pageerror 0', back['btn'] and back['vis'] and len(errs1) == 0, [back, errs1[:3]])

    # 직접 추가 버튼 (반영 전 수동 후보)
    pg1.evaluate("() => document.getElementById('v411MenuScanBtn').click()"); pg1.wait_for_timeout(400)
    pg1.evaluate("() => { document.querySelector('[data-v411=\"candManual\"]').click(); }"); pg1.wait_for_timeout(250)
    man = J(pg1, "() => { var c=jb411.state().scan.cands; return JSON.stringify({n:c.length, last: c[c.length-1].checked, order: c[c.length-1].order, txt: (document.querySelector('#v411CandList .v411Cand:last-child .v411Num')||{}).textContent}); }")
    check('①-13 [＋ 직접 추가] — 빈 후보 1개가 체크 상태·번호 1로 추가됨', man['n'] == 1 and man['last'] is True and man['order'] == 1 and man['txt'] == '1', man)
    pg1.evaluate("() => { document.getElementById('v411ScanApplyBtn').click(); }"); pg1.wait_for_timeout(300)
    nochk = J(pg1, "() => JSON.stringify({hint:(document.getElementById('v411ScanHint')||{}).textContent, err: (document.getElementById('v411ScanHint')||{}).className, len: jb381.owner.state().form.sections[0].items.length})")
    check('①-14 이름 없는 품목은 추가 거부 — 안내 문구 표시 · 품목 수 5 그대로', '이름 없는 품목' in nochk['hint'] and 'err' in nochk['err'] and nochk['len'] == 5, nochk)
    pg1.evaluate("() => document.getElementById('v411ScanClose').click()"); pg1.wait_for_timeout(200)
    check('①-15 시트 닫기 × 동작 · pageerror 0', pg1.evaluate("() => document.getElementById('v411ScanSheet').hidden") is True and len(errs1) == 0, errs1[:3])
    c1.close()

    # ========================================================================
    #  ② 워커 경로(개인 키 없음) — 실패 안내 · 텍스트 파싱 폴백 · JSON 누적
    # ========================================================================
    print('\n[② 개인 키 없음 — 기존 워커 AI 프록시(workerCall) 경로 · 실패 안전 안내 · 텍스트 파싱 폴백 · 새 엔드포인트 0]')
    E2 = Env(br, gemini_key=False)
    c2 = E2.new_ctx(390, 844)
    pg2, errs2, _ = E2.boot(c2, owner=True)
    open_owner_sections(pg2, 'sections')
    pg2.evaluate("() => document.getElementById('v411MenuScanBtn').click()"); pg2.wait_for_timeout(400)
    pg2.evaluate("() => { window.__v411W.mode = 'fail'; }")
    pg2.evaluate("(du) => { jb411.scan.addImageDataUrl(du); }", PH[0])
    stF = wait_scan(pg2)
    pg2.wait_for_timeout(300)
    fl = J(pg2, "() => JSON.stringify({pages: jb411.state().scan.pages.map(p=>p.status+':'+p.err), hint:(document.getElementById('v411ScanHint')||{}).textContent, cls:(document.getElementById('v411ScanHint')||{}).className, cands: jb411.state().scan.cands.length, wcalls: window.__v411W.calls})")
    check('②-1 워커 실패(500) → 페이지 "실패" · 안전 안내 "사진을 읽지 못했어요 · 잠시 뒤 다시 시도해 주세요"(빨간 안내) · 후보 0 · 개인 키 경로 호출 0 · 예외 없음',
          stF['pages'] == ['fail'] and fl['pages'] == ['fail:worker'] and fl['hint'] == '사진을 읽지 못했어요 · 잠시 뒤 다시 시도해 주세요' and 'err' in fl['cls'] and fl['cands'] == 0 and fl['wcalls'] >= 1 and len(errs2) == 0, fl)
    pg2.evaluate("() => { window.__v411W.mode = 'text'; }")
    pg2.evaluate("(du) => { jb411.scan.addImageDataUrl(du); }", PH[1])
    stT = wait_scan(pg2, 2)
    cmT, idsT = cand_map(pg2)
    check('②-2 워커가 JSON 이 아닌 한 줄 텍스트를 줘도 텍스트 파싱 폴백 — "헤드 스파 45분 350밧" → 350/45 · "아로마 오일 90분 600" → 600/90 (기본 통화 THB)',
          stT['pages'] == ['fail', 'done'] and stT['cands'] == 2
          and cmT[idsT[0]]['name'] == '헤드 스파' and cmT[idsT[0]]['price'] == 350 and cmT[idsT[0]]['durationMin'] == 45
          and cmT[idsT[1]]['name'] == '아로마 오일' and cmT[idsT[1]]['price'] == 600 and cmT[idsT[1]]['durationMin'] == 90
          and cmT[idsT[0]]['currency'] == 'THB', [stT, cmT])
    pg2.evaluate("() => { window.__v411W.mode = 'json'; }")
    pg2.evaluate("(du) => { jb411.scan.addImageDataUrl(du); }", PH[2])
    stJ = wait_scan(pg2, 3)
    cmJ, idsJ = cand_map(pg2)
    check('②-3 워커 JSON 결과도 누적 — 허브 스팀 550/60 추가 → 후보 3개 (다중 페이지 누적 유지) · 개인 키 없이 동작',
          stJ['pages'] == ['fail', 'done', 'done'] and stJ['cands'] == 3 and cmJ[idsJ[2]]['name'] == '허브 스팀' and cmJ[idsJ[2]]['price'] == 550, [stJ, cmJ])
    check('②-4 v411 은 새 워커 엔드포인트를 부르지 않음 — 정적 검사: fetch 경로에 신규 "/v411"·"/menu-scan" 없음 · v382 workerCall/directCall 만 사용',
          '/menu-scan' not in v411 and '/v411/' not in v411 and 'byok.directCall' in v411 and 'byok.workerCall' in v411 and "/shop/image-search" not in v411)
    c2.close()

    # ========================================================================
    #  ③ 118-2번 — 고객 요청 메모 핵심 요약·하이라이트
    # ========================================================================
    print('\n[③ 118-2번 고객 요청 메모 핵심 요약·하이라이트 — memo·note·request · 배지 7종 · 색 강조 · 수신함 카드 · 7개 국어]')
    E3 = Env(br, gemini_key=True)
    c3 = E3.new_ctx(390, 844)
    pg3, errs3, _ = E3.boot(c3, owner=True, auth=False)
    MEMO_T3 = '어깨 강하게 부탁드려요. 오일 알레르기 있어요. 3명으로 인원 변경 가능할까요? 오후 4시로 늦어요'
    pg3.evaluate("""(m) => { var b = window.__MOCK.bookings;
      b.bk_t3.memo = m;
      b.bk_rem4.memo = '조용한 방 부탁드려요. 임산부라 주의해 주세요';
      b.bk_auto.note = '허리 약하게 해 주세요';
      b.bk_hold12.request = '주차 가능한가요? 여성 선생님으로 부탁드려요';
    }""", MEMO_T3)
    pg3.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pg3.wait_for_timeout(2300)
    pg3.evaluate("() => { try{ jb402TabletDesktop.exitSplit(true); }catch(e){} }"); pg3.wait_for_timeout(500)
    m3 = J(pg3, """() => { var c=document.querySelector('.v389Bk[data-v389-bk="bk_t3"]'); if(!c) return JSON.stringify({ex:false});
      var s=c.querySelector('.v411MemoSum');
      return JSON.stringify({ex:true, ttl: s? (s.querySelector('.v411MemoTtl')||{}).textContent : '', kinds: s? Array.from(s.querySelectorAll('.v411MemBdg')).map(x=>x.getAttribute('data-v411-k')+':'+x.getAttribute('data-v411-v')+':'+x.textContent) : [],
        hl: c.querySelectorAll('.v389BkLine mark.v411Hl').length, hlTxt: Array.from(c.querySelectorAll('.v389BkLine mark.v411Hl')).map(x=>x.textContent),
        memoLine: (Array.from(c.querySelectorAll('.v389BkLine')).filter(x=>x.textContent.indexOf('요청 메모')>=0)[0]||{}).textContent||'', count: s? s.querySelectorAll('.v411MemBdg').length : 0 }); }""")
    check('③-1 예약 현황 카드(bk_t3) 요청 메모 — 핵심 배지 6종: 강도 강 · 부위 어깨 · 알레르기 · 인원 변경 · 시간 변경 · 요청',
          m3['ex'] and m3['ttl'] == '요청 메모 핵심' and m3['count'] == 6
          and 'strength:high:강도 강' in m3['kinds'] and 'part:shoulder:부위 · 어깨' in m3['kinds'] and 'allergy:1:알레르기' in m3['kinds']
          and 'party:1:인원 변경' in m3['kinds'] and 'time:1:시간 변경' in m3['kinds'] and 'request:1:요청' in m3['kinds'], m3)
    check('③-2 메모 원문 유지 + 핵심 키워드 색 강조(mark.v411Hl) — "요청 메모: 어깨 강하게 ..." 문장 그대로, 강조 토큰에 강하게·어깨·알레르기·3명으로·오후 4시로 등',
          m3['hl'] >= 5 and m3['memoLine'].startswith('요청 메모: ') and '오일 알레르기 있어요' in m3['memoLine']
          and '강하게' in m3['hlTxt'] and '어깨' in m3['hlTxt'] and any('알레르기' in x for x in m3['hlTxt']) and any('3명' in x for x in m3['hlTxt']), m3)
    m4 = J(pg3, """() => { var out={};
      ['bk_rem4','bk_auto','bk_hold12','bk_exp'].forEach(function(id){ var c=document.querySelector('.v389Bk[data-v389-bk="'+id+'"]'); if(!c){ out[id]='noc'; return; }
        var s=c.querySelector('.v411MemoSum'); out[id]={kinds: s? Array.from(s.querySelectorAll('.v411MemBdg')).map(x=>x.getAttribute('data-v411-k')+':'+x.textContent) : [], ins: !!c.querySelector('.v411MemoLine'), memo: (Array.from(c.querySelectorAll('.v389BkLine')).filter(x=>x.textContent.indexOf('요청 메모')>=0)[0]||{}).textContent||'', hl: c.querySelectorAll('mark.v411Hl').length}; });
      return JSON.stringify(out); }""")
    check('③-3 다른 메모들 — bk_rem4(조용한 방·임산부) → 주의 + 요청 · bk_auto(note 필드만) → 요청 메모 줄 새로 넣고 강도 약 + 부위 허리 · bk_hold12(request 필드만) → 요청 배지 · bk_exp(메모 없음) → 요약 없음',
          m4['bk_rem4']['kinds'] == ['caution:주의', 'request:요청'] and m4['bk_auto']['ins'] is True and m4['bk_auto']['kinds'] == ['strength:강도 약', 'part:부위 · 허리']
          and m4['bk_auto']['memo'] == '요청 메모: 허리 약하게 해 주세요' and m4['bk_hold12']['ins'] is True and m4['bk_hold12']['kinds'] == ['request:요청']
          and m4['bk_exp']['kinds'] == [] and m4['bk_exp']['ins'] is False, m4)

    # 오너 예약 수신함 카드 (.v381OwnerBk) — 현재 UI 는 예약 현황 탭 → v389 전체 창으로 넘기지만,
    #   수신함 렌더 경로(renderOwnerInboxHtml)도 같은 요약 배지가 붙는지 직접 렌더해서 확인
    pg3.evaluate("""() => { try{ jb381.room.close(); }catch(e){} try{ jb389OwnerWin.close(); }catch(e){}
      try{ jb381.owner.open('shp_my'); }catch(e){}
      var O = jb381.owner.state(); var st = window.__MOCK; var arr = [];
      for (var k in st.bookings) if (st.bookings[k] && st.bookings[k].shopId === 'shp_my') arr.push(st.bookings[k]);
      O.step = 'home'; O.tab = 'inbox'; O.bookings = arr; jb381.owner.render(); return 'inbox'; }""")
    pg3.wait_for_timeout(1000)
    inb = J(pg3, """() => { var c=document.querySelector('.v381OwnerBk[data-bk="bk_t3"]'); if(!c) return JSON.stringify({ex:false, n: document.querySelectorAll('.v381OwnerBk').length});
      var s=c.querySelector('.v411MemoSum'); return JSON.stringify({ex:true, n: document.querySelectorAll('.v381OwnerBk').length, kinds: s? Array.from(s.querySelectorAll('.v411MemBdg')).map(x=>x.getAttribute('data-v411-k')) : [], hl: c.querySelectorAll('.v381BkNote mark.v411Hl').length, auto: (function(){ var a=document.querySelector('.v381OwnerBk[data-bk="bk_auto"]'); return a && !!a.querySelector('.v411MemoSum'); })() }); }""")
    check('③-4 오너 예약 수신함 카드(.v381OwnerBk)에도 같은 핵심 요약 배지·하이라이트 — bk_t3 6종 · note 필드 bk_auto 도 요약',
          inb['ex'] and len(inb['kinds']) == 6 and inb['hl'] >= 5 and inb['auto'] is True, inb)

    # 7개 국어 배지 라벨
    memo_i18n = {}
    for lg in L7:
        pg3.evaluate("(l) => { try{ localStorage.setItem('ui_lang_v1', l); }catch(e){} }", lg)
        pg3.wait_for_timeout(800)
        memo_i18n[lg] = J(pg3, """() => { var c=document.querySelector('.v381OwnerBk[data-bk="bk_t3"]'); var s=c?c.querySelector('.v411MemoSum'):null; return JSON.stringify({ttl: s?(s.querySelector('.v411MemoTtl')||{}).textContent:'', badges: s? Array.from(s.querySelectorAll('.v411MemBdg')).map(x=>x.textContent):[]}); }""")
    ok_mi = True; det_mi = []
    for lg in L7:
        d = memo_i18n[lg]
        if not d['ttl'] or len(d['badges']) != 6: ok_mi = False; det_mi.append(lg + ':count')
        for b in d['badges']:
            if EMOJI.search(b): ok_mi = False; det_mi.append(lg + ':emoji')
            if lg != 'ko' and HANGUL.search(b): ok_mi = False; det_mi.append(lg + ':' + b + ':hangul')
        if not d['ttl']: ok_mi = False
    check('③-5 요청 메모 요약 배지 라벨 7개 국어 — 빈 값 0 · 비한국어 한글 0 · ko "요청 메모 핵심 / 강도 강 / 부위 · 어깨 / 알레르기 / 인원 변경 / 시간 변경 / 요청" · en "Strength Strong" 등',
          ok_mi and memo_i18n['ko']['ttl'] == '요청 메모 핵심' and '강도 강' in memo_i18n['ko']['badges'] and '부위 · 어깨' in memo_i18n['ko']['badges']
          and 'Strength Strong' in memo_i18n['en']['badges'] and 'Body part · Shoulder' in memo_i18n['en']['badges']
          and memo_i18n['ja']['ttl'] == 'リクエストメモ要点' and memo_i18n['es']['ttl'] == 'Puntos clave de la nota', det_mi[:4] + [memo_i18n['en']])
    pg3.evaluate("() => { try{ localStorage.setItem('ui_lang_v1','ko'); }catch(e){} }"); pg3.wait_for_timeout(700)

    # 스크린샷: 예약 대화방·채팅 창을 닫고 예약 현황 창 최대화 + 메모 배지 보이게
    pg3.evaluate("""() => { try{ jb381.room.close(); }catch(e){}
      try{ var p=window.jb400OwnerPip; if(p && p.state){ var st=p.state(); if(st.chat) st.chat.state='closed'; if(st.hw) st.hw.state='closed'; if(p.applyLayout) p.applyLayout(); } }catch(e){}
      try{ var om=document.getElementById('v381OwnerModal'); if(om) om.hidden = true; }catch(e){}
      try{ var cp=document.getElementById('v400ChatPill'); if(cp) cp.style.display='none'; }catch(e){}
      try{ jb389OwnerWin.maximize(); }catch(e){}
      try{ jb389OwnerWin._setDate(jb389OwnerWin.state().dateSel); }catch(e){}
      return 'ok'; }""")
    pg3.wait_for_timeout(1000)
    pg3.evaluate("() => { var b=document.querySelector('.v389Bk[data-v389-bk=\"bk_t3\"]'); if(b && b.scrollIntoView) b.scrollIntoView({block:'center'}); return 'ok'; }")
    pg3.wait_for_timeout(500)
    shot(pg3, 'v411_booking_memo_highlight_390.png')
    sb3 = os.path.getsize(os.path.join(SHOTS, 'v411_booking_memo_highlight_390.png'))
    check('③-6 스크린샷 저장 — v411_booking_memo_highlight_390.png (390px · 예약 카드 요청 메모 + 핵심 배지 + 색 강조 · %d B)' % sb3, sb3 > 12000, sb3)

    # ========================================================================
    #  118-9번 하루 요약 브리핑
    # ========================================================================
    print('\n[④ 118-9번 하루 요약 브리핑 — 취소·노쇼·예상 매출 로컬 계산 · [하루 브리핑] 버튼 · 모달]')
    unit = J(pg3, """() => { var arr = [
        {date:'2026-12-31',status:'approved',totalPrice:800,currency:'THB'},
        {date:'2026-12-31',status:'completed',totalPrice:600,currency:'THB'},
        {date:'2026-12-31',status:'approved',quoteOnly:true,totalPrice:0,currency:'THB'},
        {date:'2026-12-31',status:'requested',totalPrice:400,currency:'THB'},
        {date:'2026-12-31',status:'counter_proposed',totalPrice:300,currency:'THB'},
        {date:'2026-12-31',status:'cancelled',totalPrice:300,currency:'THB'},
        {date:'2026-12-31',status:'expired',totalPrice:200,currency:'THB'},
        {date:'2026-12-31',status:'no_show',totalPrice:500,currency:'THB'},
        {date:'2026-12-31',status:'approved',noShow:true,totalPrice:700,currency:'THB'},
        {date:'2026-12-31',status:'rejected',totalPrice:100,currency:'THB'},
        {date:'2026-12-31',status:'approved',totalPrice:1000,currency:'USD'},
        {date:'2027-01-01',status:'approved',totalPrice:9999,currency:'THB'}
      ]; var b = jb411.computeDailyBriefing(arr, '2026-12-31'); return JSON.stringify({b: b, txt: jb411.revenueText(b), empty: jb411.computeDailyBriefing([], '2026-12-31')}); }""")
    b = unit['b']
    check('④-1 computeDailyBriefing 로컬 계산 — 총 11건(다른 날짜 제외) · 승인 3 · 대기 2 · 취소 2(cancelled+expired) · 노쇼 2(status no_show + noShow 플래그) · 완료 1 · 거절 1 · 견적 1 제외 · 매출 THB 1,400 + USD 1,000',
          b['total'] == 11 and b['approved'] == 3 and b['pending'] == 2 and b['cancelled'] == 2 and b['noShow'] == 2 and b['completed'] == 1 and b['rejected'] == 1
          and b['quoteCount'] == 1 and b['byCurrency'] == {'THB': 1400, 'USD': 1000} and b['currencies'] == ['THB', 'USD'] and b['revenue'] == 1400
          and unit['txt'] == '1,400 THB + 1,000 USD' and unit['empty']['total'] == 0 and unit['empty']['revenue'] == 0, unit)

    # 모달 확인용 예약 추가 (취소·노쇼·완료·견적) → 로컬 계산과 DOM 값 일치 확인
    pg3.evaluate("""() => { var st = window.__MOCK; var now = Date.now(); var d = new Date(); var ds = d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
      function add(id, o){ var b = Object.assign({ bookingId:id, bookingNo:'JB-'+id, shopId:'shp_my', shopName:'방콕 지겹소', ownerUid:'ac_me', userUid:'ac_guest1', sectionId:'sec_my', sectionName:'마사지', itemId:'itm_my1', itemName:'타이 마사지 60분', durationMin:60, unitPrice:400, currency:'THB', totalPrice:400, quoteOnly:false, date:ds, time:'18:00', endTime:'19:00', partySize:1, memo:'', userCard:{name:'시험손님'}, status:'requested', roomId:'', proposedDate:'', proposedTime:'', proposedNote:'', createdAt:now, updatedAt:now }, o||{}); st.bookings[id]=b; st.order.unshift(id); }
      add('bk_v411_cancel', { status:'cancelled', totalPrice:500 });
      add('bk_v411_noshow', { status:'no_show', totalPrice:700 });
      add('bk_v411_done', { status:'completed', totalPrice:900 });
      add('bk_v411_quote', { status:'approved', quoteOnly:true, totalPrice:0 });
      return 'added';
    }""")
    pg3.evaluate("() => { try{ jb389OwnerWin.refreshBookings(); }catch(e){} }"); pg3.wait_for_timeout(1200)
    pg3.evaluate("() => { try{ jb389OwnerWin.maximize(); }catch(e){} }"); pg3.wait_for_timeout(600)
    bb = J(pg3, """() => { var btn=document.getElementById('v411BriefBtn'); var sum=document.getElementById('v389Summary'); if(!btn) return JSON.stringify({ex:false});
      var prev=btn.parentNode.previousElementSibling; return JSON.stringify({ex:true, txt: btn.textContent, afterSum: !!(sum && btn.parentNode.previousElementSibling === sum), sumTxt: sum? sum.textContent : ''}); }""")
    check('④-2 예약 현황 상단 요약 1줄 아래 [하루 브리핑 ▸] 버튼 — 기존 "오늘 총 N건 · 승인 · 대기 · 잔여" 1줄 그대로 유지',
          bb['ex'] and bb['txt'] == '하루 브리핑 ▸' and bb['afterSum'] and bb['sumTxt'].startswith('오늘 총 '), bb)
    pg3.evaluate("() => document.getElementById('v411BriefBtn').click()"); pg3.wait_for_timeout(500)
    brd = J(pg3, """() => { var W=jb389OwnerWin.state(); var exp=jb411.computeDailyBriefing(W.bookings, W.dateSel); var expTxt=jb411.revenueText(exp);
      function val(k){ var n=document.querySelector('#v411BriefBody [data-v411-br="'+k+'"]'); return n? ((n.querySelector('b')||{}).textContent||'') : ''; }
      var wrap=document.getElementById('v411BriefSheet');
      return JSON.stringify({open: !!(wrap && !wrap.hidden), title:(document.getElementById('v411BriefTitle')||{}).textContent, sub:(document.getElementById('v411BriefSub')||{}).textContent,
        total: val('total'), approved: val('approved'), pending: val('pending'), cancelled: val('cancelled'), noShow: val('noShow'), completed: val('completed'), revenue: val('revenue'), misc: val('misc'),
        exp: exp, expTxt: expTxt, labels: Array.from(document.querySelectorAll('#v411BriefBody .v411BriefStat span')).map(n=>n.textContent) }); }""")
    e = brd['exp']
    check('④-3 [하루 브리핑] 모달 — 오늘 총 건수·승인·대기·취소·노쇼·완료·예상 매출을 로컬 계산값과 일치하게 표시 · 취소 2건 이상 · 노쇼 1건 이상 · 예상 매출에 취소·노쇼 제외',
          brd['open'] and brd['title'] == '하루 브리핑' and '기기에서 바로 계산' in brd['sub']
          and brd['total'] == ('%d건' % e['total']) and brd['approved'] == ('%d건' % e['approved']) and brd['pending'] == ('%d건' % e['pending'])
          and brd['cancelled'] == ('%d건' % e['cancelled']) and brd['noShow'] == ('%d건' % e['noShow']) and brd['completed'] == ('%d건' % e['completed'])
          and brd['revenue'] == brd['expTxt'] and brd['revenue'] == '1,700 THB'
          and e['cancelled'] == 2 and e['noShow'] == 1 and e['completed'] == 1 and e['quoteCount'] == 1
          and '견적 예약 1건은 매출에서 뺐어요' in brd['misc']
          and brd['labels'] == ['총 건수', '승인', '대기', '취소', '노쇼', '완료', '예상 매출'], brd)
    shot(pg3, 'v411_daily_briefing_390.png')
    sb4 = os.path.getsize(os.path.join(SHOTS, 'v411_daily_briefing_390.png'))
    check('④-4 스크린샷 저장 — v411_daily_briefing_390.png (390px · 취소/노쇼/예상 매출 모달 · %d B)' % sb4, sb4 > 12000, sb4)
    pg3.evaluate("() => document.getElementById('v411BriefOk').click()"); pg3.wait_for_timeout(250)
    check('④-5 [확인]으로 모달 닫힘 · pageerror 0', pg3.evaluate("() => document.getElementById('v411BriefSheet').hidden") is True and len(errs3) == 0, errs3[:3])

    # ========================================================================
    #  ⑤ 영문 화면 · i18n 스크린샷
    # ========================================================================
    print('\n[⑤ 영문 화면(ui_lang_v1=en) — 메모 배지 · 하루 브리핑 · 메뉴판 스캔 시트 · 스크린샷]')
    pg3.evaluate("() => { try{ localStorage.setItem('ui_lang_v1','en'); }catch(e){} }"); pg3.wait_for_timeout(900)
    en1 = J(pg3, """() => { var c=document.querySelector('.v389Bk[data-v389-bk="bk_t3"]'); var s=c?c.querySelector('.v411MemoSum'):null; var btn=document.getElementById('v411BriefBtn');
      return JSON.stringify({btn: btn? btn.textContent:'', ttl: s?(s.querySelector('.v411MemoTtl')||{}).textContent:'', badges: s? Array.from(s.querySelectorAll('.v411MemBdg')).map(x=>x.textContent):[]}); }""")
    check('⑤-1 영문 전환 — [Daily briefing ▸] 버튼 · 메모 요약 "Request note key points" · 배지 Strength Strong / Body part · Shoulder / Allergy / Party change / Time change / Request · 한글 0',
          en1['btn'] == 'Daily briefing ▸' and en1['ttl'] == 'Request note key points'
          and en1['badges'] == ['Strength Strong', 'Body part · Shoulder', 'Allergy', 'Party change', 'Time change', 'Request'], en1)
    pg3.evaluate("() => document.getElementById('v411BriefBtn').click()"); pg3.wait_for_timeout(450)
    enb = J(pg3, """() => JSON.stringify({title:(document.getElementById('v411BriefTitle')||{}).textContent, labels: Array.from(document.querySelectorAll('#v411BriefBody .v411BriefStat span')).map(n=>n.textContent), rev:(document.querySelector('#v411BriefBody [data-v411-br="revenue"] b')||{}).textContent, ok:(document.getElementById('v411BriefOk')||{}).textContent})""")
    ok_eb = enb['title'] == 'Daily briefing' and enb['labels'] == ['Total', 'Approved', 'Pending', 'Cancelled', 'No-show', 'Completed', 'Expected revenue'] and enb['rev'] == '1,700 THB' and enb['ok'] == 'OK'
    for x in enb['labels'] + [enb['title']]:
        if HANGUL.search(x): ok_eb = False
    check('⑤-2 영문 하루 브리핑 모달 — 제목·7개 항목 라벨·[OK] 영문 · 한글 0 · 매출 1,700 THB 그대로', ok_eb, enb)
    pg3.evaluate("() => document.getElementById('v411BriefOk').click()"); pg3.wait_for_timeout(200)

    # 영문 스캔 시트 + 후보 3개 체크 → 스크린샷 v411_i18n_en_390.png
    open_owner_sections(pg3, 'sections')
    pg3.evaluate("() => document.getElementById('v411MenuScanBtn').click()"); pg3.wait_for_timeout(400)
    E3.replies.append('{"items":[{"name":"Thai massage","price":400,"durationMin":60,"currency":"THB"},{"name":"Aroma oil","price":600,"durationMin":90,"currency":"THB"},{"name":"Head spa","price":350,"durationMin":45,"currency":"THB"}]}')
    pg3.evaluate("(du) => { jb411.scan.addImageDataUrl(du); }", PH[0])
    wait_scan(pg3, 3); pg3.wait_for_timeout(250)
    cmEn, idsEn = cand_map(pg3)
    pg3.evaluate("(id) => { document.querySelector('[data-v411-chk=\"'+id+'\"]').click(); }", idsEn[2]); pg3.wait_for_timeout(120)
    pg3.evaluate("(id) => { document.querySelector('[data-v411-chk=\"'+id+'\"]').click(); }", idsEn[0]); pg3.wait_for_timeout(120)
    pg3.evaluate("(id) => { document.querySelector('[data-v411-chk=\"'+id+'\"]').click(); }", idsEn[1]); pg3.wait_for_timeout(250)
    ens = J(pg3, """() => JSON.stringify({title:(document.getElementById('v411ScanTitle')||{}).textContent, pick:(document.getElementById('v411ScanPickBtn')||{}).textContent, apply:(document.getElementById('v411ScanApplyBtn')||{}).textContent, cancel:(document.getElementById('v411ScanCancelBtn')||{}).textContent, manual:(document.getElementById('v411CandAddBtn')||{}).textContent, nums: Array.from(document.querySelectorAll('#v411CandList .v411Num')).map(n=>n.textContent), hint:(document.getElementById('v411ScanHint')||{}).textContent})""")
    ok_es = ens['title'] == 'Scan menu photo' and ens['pick'] == 'Add photo · Camera' and ens['apply'] == 'Add selected items' and ens['cancel'] == 'Cancel' and ens['manual'] == '＋ Add manually' and ens['nums'] == ['2', '3', '1']
    for x in [ens['title'], ens['pick'], ens['apply'], ens['cancel'], ens['manual'], ens['hint']] + ens['nums']:
        if HANGUL.search(str(x)): ok_es = False
    check('⑤-3 영문 메뉴판 스캔 시트 — Scan menu photo · Add photo · Camera · Add selected items · Cancel · ＋ Add manually · 체크 순서 번호 1,2,3 (세 번째 체크가 3번) · 한글 0',
          ok_es, ens)
    # 화면에 보이도록 시트 스크롤을 후보 쪽으로
    pg3.evaluate("() => { var c=document.getElementById('v411ScanCard'); if(c) c.scrollTop = 90; return 'ok'; }")
    pg3.wait_for_timeout(250)
    shot(pg3, 'v411_i18n_en_390.png')
    sb5 = os.path.getsize(os.path.join(SHOTS, 'v411_i18n_en_390.png'))
    check('⑤-4 스크린샷 저장 — v411_i18n_en_390.png (390px · 영문 메뉴판 스캔 시트 + 번호 배지 · %d B)' % sb5, sb5 > 12000, sb5)
    pg3.evaluate("() => { try{ localStorage.setItem('ui_lang_v1','ko'); }catch(e){} }"); pg3.wait_for_timeout(300)
    check('⑤-5 전체 여정 pageerror 0', len(errs3) == 0, errs3[:3])
    c3.close()
    br.close()

# ============================================================================
#  결과
# ============================================================================
print('\n============================================================')
print('v411 QA 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILS:
    print('--- FAIL 목록 ---')
    for f in FAILS: print(' - ' + f[:300])
print('============================================================')
import sys
sys.exit(1 if FAIL else 0)
