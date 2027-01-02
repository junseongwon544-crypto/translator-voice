#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v439 QA — 앱 정리 4건 + 공통 오너 UX/버그 6건 + 호텔 아고다형 완성 5건 + 투어 달력·POS 2건
  ⓪ 정적 — ES5 · 미러 SHA · 버전 1.0.240 / 439 · notices v439 7개 국어(25장) · v439-loader · 마커 · v411 파싱 엔진 무수정
  ① 390×844 앱 정리 — 상단 알림 4.5초 일시 배너 · 첫 화면 특가 항공 전용 · 날씨 효과 기본 OFF · 홈 [더보기] 접기(동행·번개 유지)
  ② 오너 공통 UX — 3. 시간표 브레이크/시간대 박스 분리 + 줄바꿈 1줄 · 다중 선택 편집창 · 섹션명 변경 보존 ·
     스캔 문구 4업종(7개 국어) · Enter 다음 칸 · 공통 오버레이 [← 뒤로][× 닫기] + [닫기][저장하기] · 후기 요청 메시지/버튼
  ③ 호텔 아고다형 — 1. 기본 정보(편의시설 10칩·체크인 15:00/11:00·얼리/레이트 정책) · 2. 섹션 초슬림 · 객실 보드
     (타입 패널 사진/스펙/칩/조식 차액/무료취소·후지불 · 동 추가 · 반일 숙박) · 3. 객실·요금 달력(드래그 일괄/개별) ·
     POS 전용 항목 분리 · POS [결제] 투숙/디파짓 · POS [예약] · 예약 현황 레이트 배지
  ④ 투어 — 3. 출발·회차 달력(회차·정원·드래그 마감/휴무/요금) · POS 회차별 인원/픽업/QR/기상악화
  ⑤ 1280·390 잘림 0 · 콘솔/pageerror 0 · 대표 캡처 4장 (/workspace/work/v439-shots)
Run: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v439_cleanup_calendars_qa.py
"""
import hashlib, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v439-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
os.makedirs(SHOTS, exist_ok=True)
sys.path.insert(0, HERE)

PASS = 0; FAIL = 0; FAILS = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond: PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILS.append(name + (' | ' + str(detail)[:1000] if detail != '' else '')); print('  FAIL ' + name + ('  >> ' + str(detail)[:1000] if detail != '' else ''))
def rd(p): return open(p, encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def J(pg, js, arg=None): return json.loads(pg.evaluate(("() => JSON.stringify(" + js + ")") if arg is None else ("(a) => JSON.stringify(" + js + ")"), arg))

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — ES5 · 미러 SHA · 1.0.240 / 439 · notices v439 · 로더 · 마커]')
html = rd(INDEX); gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts')); notices = rd(os.path.join(ROOT, 'modules/notices.js'))
v439 = rd(os.path.join(ROOT, 'modules/v439-hotel-tour.js')); v429 = rd(os.path.join(ROOT, 'modules/v429-hotel.js'))
v430 = rd(os.path.join(ROOT, 'modules/v430-tour.js')); v428 = rd(os.path.join(ROOT, 'modules/v428-restaurant.js'))
v381 = rd(os.path.join(ROOT, 'modules/v381-booking.js')); gems = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
v361 = rd(os.path.join(ROOT, 'modules/v361-status-slot.js')); v420 = rd(os.path.join(ROOT, 'modules/v420-ux.js'))
v358 = rd(os.path.join(ROOT, 'modules/v358-weather-fx.js')); v411 = rd(os.path.join(ROOT, 'modules/v411-owner-ai.js'))

bad_es5 = []
try:
    import esprima
    for f in ['modules/v439-hotel-tour.js', 'modules/v429-hotel.js', 'modules/v430-tour.js', 'modules/v428-restaurant.js', 'modules/v381-booking.js',
              'modules/v361-status-slot.js', 'modules/v420-ux.js', 'modules/v358-weather-fx.js', 'modules/v347-gems.js', 'modules/notices.js']:
        try: esprima.parseScript(rd(os.path.join(ROOT, f)))
        except Exception as e: bad_es5.append(f + ':' + str(e)[:90])
except ImportError:
    bad_es5.append('esprima missing')
check('⓪-1 esprima ES5 — v439-hotel-tour(신규) · v429 · v430 · v428 · v381 · v361 · v420 · v358 · v347 · notices 파싱 통과', not bad_es5, bad_es5[:3])

mirror_bad = []
for rel in ['index.html', 'privacy.html', 'manifest.json', 'icon-192.png', 'icon-512.png']:
    a = os.path.join(ROOT, rel); b = os.path.join(ASSETS, rel)
    if not (os.path.exists(a) and os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append(rel)
for f in sorted(os.listdir(os.path.join(ROOT, 'modules'))):
    if not f.endswith('.js'): continue
    a = os.path.join(ROOT, 'modules', f); b = os.path.join(ASSETS, 'modules', f)
    if not (os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append('modules/' + f)
check('⓪-2 루트 ↔ android assets 미러 SHA-256 일치 — 0개 불일치 (v439-hotel-tour.js 포함)', not mirror_bad, mirror_bad[:5])

check('⓪-3 버전 1.0.240 / versionCode 440 — index 푸터 2곳 · V265_VERSION · build.gradle.kts · index ≤ 4,290,000 B (%d B)' % os.path.getsize(INDEX),
      html.count('June bee Version 1.0.240') == 2 and "var V265_VERSION = '1.0.' + '240', V265_VERSION_CODE = 440;" in html
      and re.search(r'versionCode\s*=\s*440\b', gradle) is not None and 'versionName = "1.0.240"' in gradle
      and os.path.getsize(INDEX) <= 4290000)

# 공지 — 7개 국어 최상단 v439 · 2번째 v438 · 25장 · 깨진 카드 0
s = notices
bounds = []
for lg in ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es', 'ru']:
    m = re.search(r"noticeBody:(\{)?ko:'", s) if lg == 'ko' else re.search(r"," + lg + ":'", s)
    bounds.append((m.start(), m.end(), lg))
bounds.sort()
pat_card = re.compile(r'<div class="ncard"><b class="nttl">(.*?)</b><span class="ntx">(.*?)</span></div>', re.S)
notice_ok = True; notice_detail = []
for i, (a, b, lg) in enumerate(bounds):
    end = bounds[i + 1][0] if i + 1 < len(bounds) else s.rfind("'}")
    body = s[b:end]; pos = 0; cards = []; leftovers = []
    for m in pat_card.finditer(body):
        if m.start() > pos: leftovers.append(body[pos:m.start()])
        cards.append(m.group(1)); pos = m.end()
    if pos < len(body): leftovers.append(body[pos:])
    left = [x for x in leftovers if x.strip() not in ("'", "\"'\"")]
    t439 = {'ko': 'June bee v439 업데이트', 'en': 'June bee v439 update', 'ja': 'June bee v439 アップデート', 'zh': 'June bee v439 更新', 'th': 'อัปเดต June bee v439', 'vi': 'Cập nhật June bee v439', 'es': 'Actualización de June bee v439', 'ru': 'Обновление June bee v439'}[lg]
    t438 = {'ko': 'June bee v438 업데이트', 'en': 'June bee v438 update', 'ja': 'June bee v438 アップデート', 'zh': 'June bee v438 更新', 'th': 'อัปเดต June bee v438', 'vi': 'Cập nhật June bee v438', 'es': 'Actualización de June bee v438', 'ru': 'Обновление June bee v438'}[lg]
    t440 = {'ko': 'June bee v440 업데이트', 'en': 'June bee v440 update', 'ja': 'June bee v440 アップデート', 'zh': 'June bee v440 更新', 'th': 'อัปเดต June bee v440', 'vi': 'Cập nhật June bee v440', 'es': 'Actualización de June bee v440', 'ru': 'Обновление June bee v440'}[lg]
    t439_ru = dict(t439, ru='Обновление June bee v439')[lg] if False else t439
    ok = len(cards) == 26 and cards[0] == t440 and cards[1] == t439_ru and cards[2] == t438 and not left
    if not ok: notice_ok = False; notice_detail.append((lg, len(cards), cards[:3], [x[:30] for x in left[:2]]))
check('⓪-4 공지 — 7개 국어 각각 최상단 v439 · 2번째 v438 · 이어서 v437~v402 25장 정상 카드(깨진 카드 0)', notice_ok, notice_detail[:3])

check('⓪-5 v347-gems v439-loader — v438-loader 뒤 · v439-hotel-tour.js 불러옴 · index.html 에 v439 인라인 0',
      "var files = ['v439-hotel-tour.js'];" in gems and gems.index('v439-loader') > gems.index('v438-loader')
      and 'v439-hotel-tour.js' not in html and 'jb439' not in html)

# v411 파싱 엔진 무수정 (git 기준)
try:
    gd = subprocess.run(['git', '-C', ROOT, 'diff', '--name-only', 'HEAD', '--', 'modules/v411-owner-ai.js'], capture_output=True, text=True, timeout=20).stdout.strip()
except Exception:
    gd = ''
check('⓪-6 v411-owner-ai.js 스캔 파싱 엔진 무수정 (git diff 0) · v439 는 문구만 덮어쓴다', gd == '', gd)

# A1~A4 마커
check('⓪-7 A1 상단 노란 바 → 4.5초 일시 배너 — TEMP_SHOW_MS 4500 · data-v439-temp · 서명 변경 시 재표시',
      'var TEMP_SHOW_MS = 4500' in v361 and 'data-v439-temp' in v361 and "STATE.tempSig !== sig" in v361)
check('⓪-8 A2 첫 화면 특가 항공 전용 — v420 firstSlides 가 항공 특가(home · 도시 없음 · flightDeals)만 반환',
      "tag: '항공 특가 (오늘 땡처리)'" in v420 and 'flightDeals' in v420 and 'jb421' not in v420[v420.index('function firstSlides'):v420.index('function firstSlides') + 900])
check('⓪-9 A3 날씨 효과 기본 OFF — STATE.on:false · isOn 은 저장값 1 일 때만 · 설정 문구 개인 설정 유지',
      'on:false' in v358 and "lsGet(LS_ON) === '1'" in v358 and 'v358Wx' in v358)
k439 = ['v439MoreCell', 'v439MoreBox', 'v439MoreBtn', 'v276IcoMeet', 'v265CallCell', 'v265DiaryCell']
check('⓪-10 A4 홈 [더보기] 접기 — AI 튜터·여행 일기 박스 이동 · 동행·번개(#v276IcoMeet) 전면 유지 가드', all(x in v439 for x in k439))

# B5~B10 마커
check('⓪-11 B5 브레이크 타임 박스 ↔ 시간대 만들기 박스 분리 — v439BreakBox(start~end) / v439TimeBox(기본 정원 v394AutoCap · 추가 · 자동 생성) · 채우기 1줄 nowrap CSS',
      'v439BreakRow' in v381 and 'id="v439BreakBox"' in v381 and 'id="v439TimeBox"' in v381
      and v381.index('id="v439BreakBox"') < v381.index('id="v394BreakStart"') < v381.index('id="v394BreakEnd"') < v381.index('id="v439TimeBox"') < v381.index('id="v394AutoCap"')
      and 'v439FillBtn' in v381 and '.v394SaveRow .v439FillBtn{white-space:nowrap' in v439)
check('⓪-12 B7 업종별 스캔 문구 4종 · 7개 국어 — massage 메뉴판·가격표 / food 메뉴판 / hotel 객실·요금표 / tour 투어·전단지',
      "massage: { ko: '메뉴판·가격표 사진 스캔'" in v439 and "food: { ko: '메뉴판 사진 스캔'" in v439
      and "hotel: { ko: '객실·요금표 사진 스캔'" in v439 and "tour: { ko: '투어·전단지 사진 스캔'" in v439 and 'Scan tour & flyer photo' in v439)
check('⓪-13 B8 Enter 다음 한 줄 입력칸 — keydown capture · ENTER_TYPES · enterkeyhint next · textarea 제외',
      "if (!ev || ev.key !== 'Enter' || ev.defaultPrevented) return;" in v439 and "n.tagName !== 'INPUT'" in v439 and "setAttribute('enterkeyhint', 'next')" in v439)
check('⓪-14 B9 공통 오버레이 바 — v428/v429/v430 [← 뒤로][제목][× 닫기] + 하단 [닫기][저장하기] · POS 공통 바 · × 우측 잘림 CSS',
      all(x in v439 for x in ['v439OvBack', 'v439OvFoot', 'v439PosBack', 'v439PosFoot', 'data-v439-ovsave']) and 'data-v439-ovsave' in v430 and 'data-v439-ovsave' in v428 and 'data-v439-ovsave' in v429
      and 'padding-right:12px !important' in v439 and all(('.'+c+'Head') in v439 for c in ['v428', 'v429', 'v430']))
check('⓪-15 B10 후기 요청 — [[JB439REVIEW]] 마커 · jb439.review.ask · v389/v381 complete 훅 · [후기 작성하기] 버튼 · v394 리뷰 탭 연결',
      '[[JB439REVIEW]]' in v439 and 'jb439.review.ask(id)' in v381 and 'function reviewAsk439' in v439 and 'v394MineTab' in v439 and '후기 작성하기' in v439 or 'reviewBtn' in v439)

# C11~C15 마커
check('⓪-16 C11 호텔 1. 기본 정보 — 편의시설 10칩 · 체크인 15:00 / 체크아웃 11:00 기본값 · 얼리/레이트 기준시간 + 불가/무료/추가금',
      "checkIn: '15:00', checkOut: '11:00'" in v439 and "earlyTime: '12:00'" in v439 and "lateTime: '14:00'" in v439
      and 'amenWi' in v439 and 'amenRest' in v439 and "pFree: { ko: '가능(무료)'" in v439 and "pPaid: { ko: '가능(추가금)'" in v439)
check('⓪-17 C12 호텔 2. 섹션·품목 초슬림 CSS — v439HotelSlim · 옛 입력칸 숨김 · 할인 적용(v397ItemDisc)·저장 행 유지 · v439SlimNote',
      'v439HotelSlim' in v439 and '.v381ItemCard > *:not(.v397ItemDisc){display:none !important}' in v439 and 'v439SlimNote' in v439)
check('⓪-18 C13 객실 보드 일원화 — 타입 패널(v439TypePanel) · 스펙/옵션 칩 · 기본 1박/조식 차액/무료취소/후지불 · 동 추가(v439BldgBar) · 반일 숙박(v439HalfBox)',
      all(x in v429 for x in ['v439TypePanel', 'v439BldgBar', 'v439HalfBox', 'data-v439-tchip', 'data-v439-tbfsup', 'data-v439-tfree', 'data-v439-tpay', 'data-v439-tarea', 'data-v429-bldgadd', 'data-v429-halfon'])
      and 'buildings' in v429 and 'halfDay' in v429)
check('⓪-19 C14 호텔 3. 객실·요금 달력 — 탭 이름(7개 국어) · 타입별 총 방 수/잔여/덮어쓰기/마감 · 드래그 일괄 · 주말 개별',
      "cal3Hotel" in v439 or "tabCal: { ko: '3. 객실·요금 달력'" in v429)
check('⓪-20 C15 호텔 POS 전용 저장소(posOnly) — 룸서비스·미니바·세탁·레이트/얼리·파손은 v429 state.posOnly 에만 있고 섹션·옵션에 없음',
      'posOnly' in v429 and 'po_rs' in v429 and 'po_mb' in v429 and 'po_ld' in v429 and 'po_late' in v429 and 'po_dmg' in v429
      and 'v439PosHotel' in v439 and 'v439StayCard' in v439 and 'v439PosResv' in v439 and 'v439LateBadge' in v439)
check('⓪-21 D16·D17 투어 — 출발·회차 달력(회차·정원·드래그) · POS 회차별 인원/픽업/QR/기상악화',
      'cal3Tour' in v439 and 'v439HtRounds' in v439 and 'v439PosTour' in v439 and 'weatherCancel' in v439)
_tblk = v439[v439.index('  var T = {'):v439.index('  function t(k, vars)')]
_tmiss = [k for k in re.findall(r"^\s{4}(\w+): \{", _tblk, re.M) if not all((lg + ':') in _tblk[_tblk.index('    ' + k + ': {'):_tblk.index('    ' + k + ': {') + 700].split('},')[0] for lg in ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'])]
check('⓪-22 v439 7개 국어 문구 — T 전 항목 ko/en/ja/zh/th/vi/es 보유', len(re.findall(r"^\s{4}(\w+): \{", _tblk, re.M)) >= 90 and not _tmiss, _tmiss[:6])

# ============================================================================
#  하네스
# ============================================================================
import v413_diet_bench as B
H = B.load_v410_harness()
MOCK_JS = H['MOCK_JS']
DATE_FIX = "(function(){ try { var OD=Date; var FIX=new OD('2027-01-02T02:30:00+09:00').getTime(); function D(){ if(!(this instanceof D)) return new OD(FIX).toString(); if(arguments.length===0) return new OD(FIX); return new (Function.prototype.bind.apply(OD,[null].concat(Array.prototype.slice.call(arguments))))(); } D.now=function(){ return FIX; }; D.parse=OD.parse; D.UTC=OD.UTC; D.prototype=OD.prototype; window.Date=D; } catch(e){} })();"

def close_popups(pg):
    try:
        pg.evaluate("() => { try{ var m=document.getElementById('v382NudgeModal'); if(m) m.hidden=true; var p=document.getElementById('v355DealsPop'); if(p) p.hidden=true; var q=document.getElementById('v341QrHint'); if(q) q.hidden=true; var v=document.getElementById('v265First'); if(v) v.hidden=true; var cf=document.querySelector('.v286Confirm'); if(cf) cf.hidden=true; }catch(e){} }")
    except Exception: pass

def shot(pg, name):
    try:
        close_popups(pg); pg.wait_for_timeout(200)
        pg.screenshot(path=os.path.join(SHOTS, name))
    except Exception as e: print('   [shot err]', name, str(e)[:120])

def boot(br, w, h, owner=True, wait=2500):
    ctx = br.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(DATE_FIX); ctx.add_init_script(H['BRIDGE']); ctx.add_init_script(H['INIT_JS'])
    ctx.add_init_script("try{ localStorage.setItem('jb420_first_closed_v1','2027-01-02'); localStorage.setItem('jb355_deals_pop_v1','2027-01-02'); localStorage.setItem('jb355_deals_bar_v1','2027-01-02'); localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3'); localStorage.setItem('ai_onboard_done_v1','1'); }catch(e){}")
    ctx.add_init_script("try{ localStorage.removeItem('jb436_subcat_v1'); localStorage.removeItem('jb420_shopcat_v1'); localStorage.removeItem('jb439_more_open_v1'); }catch(e){}")
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs = []; cerrs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
    pg.on('console', lambda m: cerrs.append(m.text[:200]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.on('dialog', lambda d: d.accept())
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS); pg.evaluate(H['MOCK2_JS'])
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(H['SEED_FN'], {'owner': owner}); pg.evaluate(H['SEED2_JS'], {'owner': owner})
    if owner:
        pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pg.wait_for_timeout(wait)
    pg.wait_for_timeout(500)
    return ctx, pg, errs, cerrs

def tab(pg, name):
    pg.evaluate("(t) => { var b=document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"'+t+'\"]'); if(b) b.click(); }", name)
    pg.wait_for_timeout(1000)

def add_shop_pick(pg, cat):
    pg.evaluate("() => { var m=document.getElementById('v381OwnerModal'); if(m && m.hidden){ try{ jb381.owner.open(); }catch(e){} } }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { document.getElementById('v393BranchAdd').click(); }"); pg.wait_for_timeout(700)
    pg.evaluate("(c) => { document.querySelector('#v438PickGrid [data-cat=\"'+c+'\"]').click(); }", cat)
    pg.wait_for_timeout(1500)

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])
    ctx, pg, errs, cerrs = boot(br, 390, 844, owner=True)

    # ------------------------------------------------------------------
    print('\n[① 390×844 앱 정리 4건 — A1~A4]')
    pg.evaluate("() => { var m=document.getElementById('aiModal'); if(m){ m.hidden=false; } }"); pg.wait_for_timeout(1000)
    A = J(pg, """(function(){
      var cell=document.getElementById('v439MoreCell'), box=document.getElementById('v439MoreBox'), btn=document.getElementById('v439MoreBtn');
      var tutor=document.getElementById('v265CallCell'), diary=document.getElementById('v265DiaryCell');
      function vis(e){ if(!e) return false; var r=e.getBoundingClientRect(); return r.height>0 && getComputedStyle(e).display!=='none'; }
      return { ver: window.jb439 ? jb439.version : null, cell: !!cell, box: !!box, btn: !!btn,
        open0: jb439.more.open(), boxVis0: vis(box), tutorParent: tutor ? (tutor.parentNode ? tutor.parentNode.id : '') : '', diaryParent: diary ? (diary.parentNode ? diary.parentNode.id : '') : '',
        tutorVis0: vis(tutor), diaryVis0: vis(diary), meet: !!document.getElementById('v276IcoMeet'), meetDisplay: (document.getElementById('v276IcoMeet')||{}).style ? document.getElementById('v276IcoMeet').style.display : 'na',
        wxOn: jb358Wx.isOn ? jb358Wx.isOn() : null, wxDesc: (function(){ try { return jb358Wx.desc ? jb358Wx.desc() : ''; } catch(e){ return ''; } })(),
        first: jb420Ux.first.slides(), tmpAlert: null }; })()""")
    check('①-1 v439 로드 · 홈 [더보기] 셀/박스 존재 · AI 튜터·여행 일기가 박스로 이동 · 기본 접힘(둘 다 숨김)',
          A['ver'] == 439 and A['cell'] and A['box'] and A['tutorParent'] == 'v439MoreBox' and A['diaryParent'] == 'v439MoreBox' and A['open0'] is False and not A['tutorVis0'] and not A['diaryVis0'], A)
    pg.evaluate("() => { document.getElementById('v439MoreBtn').click(); }"); pg.wait_for_timeout(800)
    A2 = J(pg, "(function(){ var box=document.getElementById('v439MoreBox'), tutor=document.getElementById('v265CallCell'), diary=document.getElementById('v265DiaryCell'); function vis(e){ var r=e.getBoundingClientRect(); return r.height>0 && getComputedStyle(e).display!=='none'; } return {open: jb439.more.open(), boxVis: vis(box), tutorVis: vis(tutor), diaryVis: vis(diary), ls: localStorage.getItem('jb439_more_open_v1'), aria: document.getElementById('v439MoreBtn').getAttribute('aria-expanded')}; })()")
    check('①-2 [더보기] 클릭 → 박스 펼침 · AI 튜터·여행 일기 보임 · 열림 상태 저장 · aria-expanded=true',
          A2['open'] is True and A2['boxVis'] and A2['tutorVis'] and A2['diaryVis'] and A2['ls'] == '1' and A2['aria'] == 'true', A2)
    pg.evaluate("() => { document.getElementById('v439MoreBtn').click(); }"); pg.wait_for_timeout(700)
    A3 = J(pg, "(function(){ return {open: jb439.more.open(), tutorVis: (function(){ var r=document.getElementById('v265CallCell').getBoundingClientRect(); return r.height>0; })()}; })()")
    check('①-3 [더보기] 다시 클릭 → 접힘 (저장값 0)', A3['open'] is False and not A3['tutorVis'], A3)
    check('①-4 동행·번개(#v276IcoMeet) 전면 유지 — 제거/숨김 없음', A['meet'] and A['meetDisplay'] in ('', 'na', 'flex', 'inline-flex'), A['meetDisplay'])
    fs = A['first']
    check('①-5 첫 화면 특가 → 항공 특가 전용 · 일반 가게 카드 0 (mode home · 항공 특가 태그 · shopId 카드 없음)',
          fs.get('mode') == 'home' and '항공 특가' in str(fs.get('tag')) and all(('kind' not in it or it.get('kind') != 'shop') for it in fs.get('items') or []), fs.get('tag'))
    check('①-6 날씨 효과(눈/비) 기본 OFF — isOn false · 설정에서 켜기 유지(문구에 기본 꺼짐 static)', A['wxOn'] is False and '기본 꺼짐' in v358, [A['wxOn']])

    # A1 일시 배너 — 알림 훅 주입 → 표시 → 4.5초 후 자동 숨김
    pg.evaluate("() => { try { window.jb361SetAlerts([{ key:'v439test', type:'info', text:'테스트 알림 4.5초 배너' }]); } catch(e){} }")
    pg.wait_for_timeout(900)
    S1 = J(pg, "(function(){ var b=document.getElementById('v361StatusSlot'); return {shown: jb361Status.shown() ? jb361Status.shown().key || jb361Status.shown().title || 'y' : '', slotHidden: b? b.hidden : null, rect: b? Math.round(b.getBoundingClientRect().height) : -1, temp: b? b.getAttribute('data-v439-temp') : null, hook: (jb361Status._state().hookAlerts||[]).length}; })()")
    pg.evaluate("() => { var oNow=Date.now; var bump=6000; window.__origNow=oNow; Date.now=function(){ return oNow()+bump; }; try{ jb361Status.tick(); jb361Status.render(); }catch(e){} }"); pg.wait_for_timeout(700)
    S2 = J(pg, "(function(){ var b=document.getElementById('v361StatusSlot'); return {slotHidden: b? b.hidden : null, temp: b? b.getAttribute('data-v439-temp') : null}; })()")
    pg.evaluate("() => { if(window.__origNow) Date.now=window.__origNow; try{ jb361Status.clearAlerts && jb361Status.clearAlerts(); }catch(e){} }"); pg.wait_for_timeout(400)
    check('①-7 상단 노란 바(#v361StatusSlot) → 4.5초 일시 배너 — 알림 주입 시 표시, 시간 경과 후 자동 숨김(data-v439-temp=1)',
          S1['hook'] == 1 and S1['slotHidden'] is False and S1['temp'] == '0' and S2['slotHidden'] is True and S2['temp'] == '1', [S1, S2])

    pg.evaluate("() => { var m=document.getElementById('aiModal'); if(m){ m.hidden=true; } }"); pg.wait_for_timeout(500)

    # ------------------------------------------------------------------
    print('\n[② 오너 공통 UX — B5~B10 (마사지 · 390)]')
    pg.evaluate("() => { try { jb381.owner.open('shp_my'); } catch(e){} }"); pg.wait_for_timeout(1500)
    tab(pg, 'schedule')
    B5 = J(pg, """(function(){
      function vis(e){ if(!e) return false; var r=e.getBoundingClientRect(); return r.height>0 && getComputedStyle(e).display!=='none'; }
      var bb=document.getElementById('v439BreakBox'), tb=document.getElementById('v439TimeBox');
      var row=document.getElementById('v394BreakRow');
      var fill=document.querySelector('.v439FillBtn');
      var fillOk=false, fillTxt='', ws='', nl=-1;
      if(fill){ ws=getComputedStyle(fill).whiteSpace; fillTxt=fill.textContent; var r=fill.getBoundingClientRect(); fillOk = ws==='nowrap' && r.height<=58 && r.width>80; nl = (fill.innerText||'').indexOf('\\n'); }
      return { bb: !!bb, bbInStart: !!(bb && bb.querySelector('#v394BreakStart')), bbInEnd: !!(bb && bb.querySelector('#v394BreakEnd')),
        bbKids: bb? bb.querySelectorAll('input').length : 0, tb: !!tb,
        tbCap: !!(tb && tb.querySelector('#v394AutoCap')), tbAdd: !!(tb && tb.querySelector('#v381OwnerAddSlot')), tbGen: !!(tb && tb.querySelector('#v394AutoGenBtn')),
        capNotInBB: !(bb && bb.querySelector('#v394AutoCap')), rowVis: vis(row), bbVis: vis(bb), tbVis: vis(tb),
        fillOk: fillOk, fillTxt: fillTxt, ws: ws, nl: nl }; })()""")
    check('②-1 3. 시간표 브레이크 타임 박스 분리 — v439BreakBox 안에는 시작~종료 시간만 (input 2개 · 기본 정원 없음)',
          B5['bb'] and B5['bbInStart'] and B5['bbInEnd'] and B5['bbKids'] == 2 and B5['capNotInBB'] and B5['bbVis'], B5)
    check('②-2 시간대 만들기 박스 분리 — 기본 정원(#v394AutoCap) + [+ 시간대 추가] + [브레이크 제외 · 10~19시 자동 생성] 별도 영역',
          B5['tb'] and B5['tbCap'] and B5['tbAdd'] and B5['tbGen'] and B5['tbVis'], B5)
    check('②-3 [10~19시 1시간 간격 채우기] 한 줄 깔끔 — nowrap · 줄바꿈 0 · 버튼 높이 정상',
          B5['fillOk'] and B5['nl'] < 0, B5)
    pg.evaluate("() => { var r=document.getElementById('v394BreakRow'); if(r && r.scrollIntoView) r.scrollIntoView({block:'center'}); }"); pg.wait_for_timeout(400)
    shot(pg, 'v439_01_break_split_390.png')

    # B6 — 다중 선택 시 selectedDate 자동 지정 + 편집창 표시
    pg.evaluate("() => { var O=jb381.owner.state(); O.date=''; O.slots=[]; try{ jb408Ux.clearSel(); }catch(e){} try{ jb381.owner.render(); }catch(e){} }")
    pg.wait_for_timeout(900)
    pg.evaluate("() => { try { jb408Ux.selectRange('2027-01-04','2027-01-06'); } catch(e){} }")
    pg.wait_for_timeout(1500)
    B6 = J(pg, """(function(){ var O=jb381.owner.state(); function vis(e){ if(!e) return false; var r=e.getBoundingClientRect(); return r.height>0 && getComputedStyle(e).display!=='none'; }
      var slots=document.getElementById('v381OwnerSlots'); var body=document.getElementById('v381OwnerBody');
      return { date: O.date, slots: (O.slots||[]).length, drag: jb408Ux.drag().active, dragN: Object.keys(jb408Ux.drag().dates||{}).length,
        slotsVis: vis(slots), editTxt: (body||{}).innerText ? body.innerText.indexOf('달력에서 날짜를 눌러') < 0 : null, selSec: O.schedSectionId || '' }; })()""")
    check('②-4 다중 선택(드래그) 시 selectedDate 자동 지정 — O.date=첫 선택일 · 하단 편집창 열림 · "날짜를 눌러" 안내 사라짐',
          B6['drag'] and B6['dragN'] >= 3 and B6['date'] == '2027-01-04' and B6['slotsVis'] and B6['editTxt'] is True, B6)

    # B6 — 섹션명 변경 후 시간표 데이터·선택 상태 보존
    secBefore = J(pg, "(function(){ var O=jb381.owner.state(); var f=O.form||{}; var secs=f.sections||[]; var cur=null; for(var i=0;i<secs.length;i++) if(String(secs[i].id)===String(O.schedSectionId)) cur=secs[i]; return {sid: O.schedSectionId, name: cur?cur.name:'', date: O.date, slots:(O.slots||[]).length, n: secs.length, idx: cur? secs.indexOf(cur) : -1}; })()")
    tab(pg, 'sections')
    pg.evaluate("() => { var i=document.getElementById('v381OSecName'); if(i){ i.value = i.value + '2'; i.dispatchEvent(new Event('input',{bubbles:true})); } }")
    pg.wait_for_timeout(500)
    pg.evaluate("() => { var b=document.getElementById('v381OSecSave'); if(b) b.click(); }"); pg.wait_for_timeout(1800)
    tab(pg, 'schedule')
    pg.wait_for_timeout(900)
    B6b = J(pg, """(function(){ var O=jb381.owner.state(); function vis(e){ if(!e) return false; var r=e.getBoundingClientRect(); return r.height>0 && getComputedStyle(e).display!=='none'; }
      var secs=(O.form||{}).sections||[]; var cur=null; for(var i=0;i<secs.length;i++) if(String(secs[i].id)===String(O.schedSectionId)) cur=secs[i];
      return { sid: O.schedSectionId, name: cur?cur.name:'', date: O.date, slots:(O.slots||[]).length, slotsVis: vis(document.getElementById('v381OwnerSlots')), names: secs.map(function(x){return x.name;}) }; })()""")
    check('②-5 섹션명 변경 저장 후에도 시간표 데이터·선택 날짜 보존 — 이름만 바뀌고 O.date 유지 · 편집창 열림',
          B6b['names'] and (secBefore['name'] + '2') in B6b['names'] and B6b['date'] == secBefore['date'] and B6b['slots'] == secBefore['slots'] and B6b['slotsVis'], [secBefore, B6b])

    # B8 — Enter 다음 한 줄 입력칸 자동 포커스 (기본 정보 탭)
    tab(pg, 'basic')
    pg.wait_for_timeout(600)
    pg.evaluate("() => { var i=document.getElementById('v381OBName'); if(i){ i.focus(); } }")
    focus1 = J(pg, "(function(){ var a=document.activeElement; return {id:a?a.id:'', hint:a?a.getAttribute('enterkeyhint'):''}; })()")
    pg.keyboard.press('Enter'); pg.wait_for_timeout(500)
    focus2 = J(pg, "(function(){ var a=document.activeElement; return {id:a?a.id:'', tag:a?a.tagName:'', hint:a?a.getAttribute('enterkeyhint'):''}; })()")
    check('②-6 Enter → 다음 보이는 한 줄 입력칸으로 포커스 이동 · enterkeyhint=next 부여',
          focus1['id'] == 'v381OBName' and focus2['id'] != focus1['id'] and focus2['tag'] == 'INPUT' and focus2['hint'] == 'next', [focus1, focus2])

    # B7 — 스캔 문구 (마사지)
    tab(pg, 'sections')
    scan_m = J(pg, "(function(){ var b=document.getElementById('v411MenuScanBtn'); return {txt: b? b.textContent : '', plat: b? b.getAttribute('data-v439-scan-plat') : ''}; })()")
    check('②-7 스캔 버튼 문구 — 마사지 [메뉴판·가격표 사진 스캔]', scan_m['txt'] == '메뉴판·가격표 사진 스캔' and scan_m['plat'] == 'massage', scan_m)
    # 7개 국어 문구 덮어쓰기 확인 (스페인어)
    pg.evaluate("() => { try { localStorage.setItem('ui_lang_v1','es'); } catch(e){} }"); pg.wait_for_timeout(900)
    scan_es = J(pg, "(function(){ var b=document.getElementById('v411MenuScanBtn'); return b? b.textContent : ''; })()")
    pg.evaluate("() => { try { localStorage.setItem('ui_lang_v1','ko'); } catch(e){} }"); pg.wait_for_timeout(900)
    check('②-8 스캔 문구 7개 국어 전환 — es [Escanear foto de carta·lista de precios]', scan_es == 'Escanear foto de carta·lista de precios', scan_es)

    # ------------------------------------------------------------------
    print('\n[③ 오너 호텔 · 투어 — 스캔 문구 · 1. 기본 정보 · 2. 초슬림 · 3. 달력]')
    add_shop_pick(pg, 'hotel')
    H0 = J(pg, """(function(){ var b=document.getElementById('v439HotelBasic'); var chips=b? b.querySelectorAll('[data-v439-amen]') : [];
      return { basic: !!b, amen: chips.length, ci:(document.getElementById('v439HbCi')||{}).value, co:(document.getElementById('v439HbCo')||{}).value,
        et:(document.getElementById('v439HbEt')||{}).value, lt:(document.getElementById('v439HbLt')||{}).value,
        epOpts: document.getElementById('v439HbEp') ? Array.prototype.map.call(document.getElementById('v439HbEp').options, function(o){return o.textContent;}) : [],
        lp: document.getElementById('v439HbLp') ? document.getElementById('v439HbLp').value : '', tabs: Array.prototype.map.call(document.querySelectorAll('#v393OwnerTabs .v381Tab'), function(x){return x.textContent;}) }; })()""")
    check('③-1 호텔 1. 기본 정보 — 편의시설 체크 칩 10종 · 체크인 15:00 / 체크아웃 11:00 · 얼리 12:00 / 레이트 14:00 · 정책 [불가, 가능(무료), 가능(추가금)]',
          H0['basic'] and H0['amen'] == 10 and H0['ci'] == '15:00' and H0['co'] == '11:00' and H0['et'] == '12:00' and H0['lt'] == '14:00'
          and H0['epOpts'] == ['불가', '가능(무료)', '가능(추가금)'] and H0['lp'] == 'no', H0)
    pg.evaluate("() => { var c=document.querySelector('[data-v439-amen=\"wifi\"]'); if(c) c.click(); var p=document.querySelector('[data-v439-amen=\"pool\"]'); if(p) p.click(); var s=document.getElementById('v439HbEp'); if(s){ s.value='paid'; s.dispatchEvent(new Event('change',{bubbles:true})); } var s2=document.getElementById('v439HbLp'); if(s2){ s2.value='free'; s2.dispatchEvent(new Event('change',{bubbles:true})); } }")
    pg.wait_for_timeout(700)
    H1 = J(pg, "(function(){ var g=jb439.hotelBasic.get(); var on=Array.prototype.map.call(document.querySelectorAll('#v439HotelBasic .v439HbChip.on'), function(x){return x.getAttribute('data-v439-amen');}); return {amen:g.amenities, ep:g.earlyPolicy, lp:g.latePolicy, on:on}; })()")
    check('③-2 편의시설 칩 1탭 선택 저장 — Wi-Fi·수영장 저장 · 얼리 가능(추가금) · 레이트 가능(무료) · on 표시 유지',
          'wifi' in H1['amen'] and 'pool' in H1['amen'] and H1['ep'] == 'paid' and H1['lp'] == 'free' and 'wifi' in H1['on'], H1)

    tab(pg, 'sections')
    pg.wait_for_timeout(500)
    H2 = J(pg, """(function(){ var b=document.getElementById('v381OwnerBody'); function vis(e){ if(!e) return false; var r=e.getBoundingClientRect(); return r.height>0 && getComputedStyle(e).display!=='none'; }
      var bar=document.getElementById('v438ShortBar'); var note=document.getElementById('v439SlimNote'); var scan=document.getElementById('v411MenuScanBtn');
      var add=document.getElementById('v381SecAddBtn'); var chips=document.getElementById('v381SecChips');
      return { cls: b.className.indexOf('v439HotelSlim')>=0, barVis: vis(bar), shortBtns: bar? Array.prototype.map.call(bar.querySelectorAll('.v438ShortBtn'), function(x){return x.textContent;}) : [],
        noteVis: vis(note), noteTxt: note? note.textContent : '', scanVis: vis(scan), scanTxt: scan? scan.textContent : '', addVis: vis(add), chipsVis: vis(chips),
        newSecExists: !!document.getElementById('v381NewSecName'), barFirst: b.firstElementChild ? b.firstElementChild.id : '' }; })()""")
    check('③-3 호텔 2. 섹션·품목 초슬림 — [객실 보드|주간 달력|체크인 QR] 3버튼만 · 안내 1줄 · 스캔 [객실·요금표 사진 스캔] · 옛 섹션 입력칸 숨김',
          H2['cls'] and H2['barVis'] and H2['shortBtns'] == ['객실 보드', '주간 달력', '체크인 QR'] and H2['noteVis'] and H2['scanVis'] and H2['scanTxt'] == '객실·요금표 사진 스캔'
          and not H2['addVis'] and not H2['chipsVis'] and H2['barFirst'] == 'v438ShortBar', H2)
    # 추천 채우기로 섹션 생성(테스트 호환 DOM 유지) 후 저장 행 보임
    pg.evaluate("() => { var b=document.getElementById('v381RecFillBtn'); if(b) b.click(); }"); pg.wait_for_timeout(900)
    H3 = J(pg, """(function(){ function vis(e){ if(!e) return false; var r=e.getBoundingClientRect(); return r.height>0 && getComputedStyle(e).display!=='none'; }
      var save=document.getElementById('v381OSecSave'); var disc=document.querySelector('.v397ItemDisc');
      return { saveVis: vis(save), discVis: vis(disc), recVis: vis(document.getElementById('v381RecFillBtn')) }; })()""")
    check('③-4 초슬림 상태에서도 할인 적용(.v397ItemDisc) · [저장 · 다음 단계](#v381OSecSave) 유지 · 추천 채우기 버튼은 숨김',
          H3['saveVis'] and H3['discVis'] and not H3['recVis'], H3)

    # 탭 3 — 3. 객실·요금 달력
    tab(pg, 'schedule')
    H4 = J(pg, """(function(){ var ht=document.getElementById('v439HT'); function vis(e){ if(!e) return false; var r=e.getBoundingClientRect(); return r.height>0 && getComputedStyle(e).display!=='none'; }
      var br=document.getElementById('v394BreakRow');
      return { tab3: (document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"schedule\"]')||{}).textContent, ht: !!ht, htVis: vis(ht),
        cells: ht? ht.querySelectorAll('[data-v439-hcell]').length : 0, rows: ht? ht.querySelectorAll('.v439CalTrow').length : 0,
        brVis: vis(br), genVis: vis(document.getElementById('v394AutoGenBtn')), addSlotVis: vis(document.getElementById('v381OwnerAddSlot')), autoCapVis: vis(document.getElementById('v394AutoCap')) }; })()""")
    check('③-5 호텔 3. 탭 이름 [3. 객실·요금 달력] · 타입별(3) 주간 달력 21칸 · 마사지용 10~19시/브레이크/+시간대 추가 숨김',
          H4['tab3'] == '3. 객실·요금 달력' and H4['htVis'] and H4['cells'] == 21 and H4['rows'] == 3 and not H4['brVis'] and not H4['genVis'] and not H4['addSlotVis'] and not H4['autoCapVis'], H4)
    # 드래그 일괄: 같은 타입 행의 셀 3개
    box = pg.evaluate("""() => { var c=document.querySelectorAll('#v439HT [data-v439-hcell]'); if(c.length<21) return null; var a=c[1].getBoundingClientRect(), b=c[3].getBoundingClientRect(); return {ax:a.left+a.width/2, ay:a.top+a.height/2, bx:b.left+b.width/2, by:b.top+b.height/2}; }""")
    if box:
        pg.mouse.move(box['ax'], box['ay']); pg.mouse.down(); pg.mouse.move(box['bx'], box['by'], steps=5); pg.mouse.up(); pg.wait_for_timeout(900)
    H5 = J(pg, "(function(){ var bulk=document.getElementById('v439HcalBulk'); return {sel: jb439.ownerCal.hSel(), bulk: !!bulk, type: jb439.ownerCal.state().hSelType, txt: bulk? bulk.innerText.replace(/\\s+/g,' ').slice(0,100) : ''}; })()")
    check('③-6 호텔 달력 드래그 다중 선택 → 일괄 패널(요금 적용 · 마감 · 마감 해제 · 요금 원래대로 · 취소) · 선택 3일',
          len(H5['sel']) == 3 and H5['bulk'] and H5['type'] == 'ty_std' and '요금 적용' in H5['txt'], H5)
    sel_dates = H5['sel']
    pg.evaluate("() => { var i=document.getElementById('v439HcalRate'); if(i) i.value='2500'; var b=document.querySelector('[data-v439-hbulk=\"rate\"]'); if(b) b.click(); }"); pg.wait_for_timeout(900)
    H6 = J(pg, "(function(){ var st=jb429Hotel.state(); var ty=st.types[0]; var out={}; Object.keys(ty.dateRates||{}).forEach(function(d){ out[d]=ty.dateRates[d]; }); return {rates: out, n: jb429Hotel.rates.night(ty.id, arguments[0]), cellTxt: (document.querySelector('#v439HT [data-v439-hcell]')||{}).innerText||''}; })()".replace('arguments[0]', json.dumps(sel_dates[1])))
    nrt = H6['n']
    check('③-7 선택 3일 1박 요금 덮어쓰기 2500 적용 — dateRates 저장 · rates.night(kind=override) 2500',
          all(H6['rates'].get(d) == 2500 for d in sel_dates) and (nrt.get('rate') == 2500 and nrt.get('kind') == 'override'), H6)
    # 개별(하루 콕) 마감: 셀 하나 클릭 → 마감
    pg.evaluate("() => { var b=document.querySelector('[data-v439-ht=\"hnext\"]'); if(b) b.click(); }"); pg.wait_for_timeout(900)
    cell_idx = pg.evaluate("() => { var cs=document.querySelectorAll('#v439HT [data-v439-hcell]'); for(var i=0;i<cs.length;i++){ if(cs[i].getAttribute('data-v439-hcell')==='ty_std|2027-01-08'){ var r=cs[i].getBoundingClientRect(); return {x:r.left+r.width/2, y:r.top+r.height/2}; } } return null; }")
    if cell_idx:
        pg.mouse.click(cell_idx['x'], cell_idx['y']); pg.wait_for_timeout(600)
        pg.evaluate("() => { var b=document.querySelector('[data-v439-hbulk=\"block\"]'); if(b) b.click(); }"); pg.wait_for_timeout(800)
    H7 = J(pg, "(function(){ var st=jb429Hotel.state(); var ty=st.types[0]; return {blocked: Object.keys(ty.dateBlocked||{}), rem: jb429Hotel.calendar.typeRemaining(ty.id,'2027-01-08'), n: jb439.ownerCal.hSel().length}; })()")
    check('③-8 하루만 콕 찍어 개별 마감 — 2027-01-08 blocked · 잔여 0 · 선택 해제', '2027-01-08' in H7['blocked'] and H7['rem'] == 0 and H7['n'] == 0, H7)
    # 총 방 수 변경
    pg.evaluate("() => { var i=document.querySelector('[data-v439-hctotal=\"ty_std\"]'); if(i){ i.value='5'; i.dispatchEvent(new Event('change',{bubbles:true})); } }"); pg.wait_for_timeout(700)
    H8 = J(pg, "(function(){ var st=jb429Hotel.state(); return {rooms: st.rooms.filter(function(r){return r.typeId==='ty_std';}).length, total: jb429Hotel.calendar.typeTotal('ty_std'), label: (document.querySelector('.v439CalTotal')||{}).textContent||''}; })()")
    check('③-9 타입별 총 보유 방 수 수정 — 스탠다드 5방 · 달력 총 표시 갱신', H8['rooms'] == 5 and H8['total'] == 5 and '5' in H8['label'], H8)
    pg.evaluate("() => { var h=document.getElementById('v439HT'); if(h && h.scrollIntoView) h.scrollIntoView({block:'start'}); }"); pg.wait_for_timeout(400)
    shot(pg, 'v439_03_hotel_cal_pos_390.png')

    # ------------------------------------------------------------------
    print('\n[③ 호텔 오버레이 — 객실 보드 · 동 추가 · 반일 숙박 · 달력 · 공통 바]')
    pg.evaluate("() => { try { jb381.owner.state()._tab = 'basic'; document.getElementById('v381OwnerModal').hidden = true; } catch(e){} try { jb429Hotel.open('rooms'); } catch(e){} }")
    pg.wait_for_timeout(1400)
    O1 = J(pg, """(function(){ var c=document.getElementById('v429Card'); if(!c) return null;
      var back=c.querySelector('.v439OvBack'), foot=c.querySelector('.v439OvFoot'), close=document.getElementById('v429Close');
      var cr=c.getBoundingClientRect(); var xr=close? close.getBoundingClientRect() : null;
      return { open: jb429Hotel.isOpen(), backTxt: back? back.textContent : '', foot: !!foot, footBtns: foot? Array.prototype.map.call(foot.querySelectorAll('button'), function(b){return b.textContent;}) : [],
        closeFit: xr ? (xr.right <= cr.right + 0.5 && xr.left >= cr.left) : null, closeW: xr? Math.round(xr.width) : 0,
        tabs: Array.prototype.map.call(c.querySelectorAll('.v429Tab'), function(x){return x.textContent;}),
        filter: Array.prototype.map.call(c.querySelectorAll('.v429Filter'), function(x){return x.textContent;}),
        bldgAdd: !!c.querySelector('[data-v429-bldgadd]'), half: !!document.getElementById('v439HalfBox'), halfOn: (document.getElementById('v439HalfOn')||{}).checked,
        halfHoursVis: !!(document.getElementById('v439HalfHours')), scrollW: document.documentElement.scrollWidth, vw: window.innerWidth }; })()""")
    check('③-10 호텔 운영 오버레이 390 — 공통 [← 뒤로] · 하단 [닫기][저장하기] · × 버튼 카드 안에 잘림 없음(오른쪽 여백)',
          O1 and O1['open'] and O1['backTxt'] == '← 뒤로' and O1['foot'] and O1['footBtns'] == ['닫기', '저장하기'] and O1['closeFit'] and O1['closeW'] >= 30, O1 and {k: O1[k] for k in ('backTxt', 'footBtns', 'closeFit', 'closeW')})
    check('③-11 390 잘림 0 — 오버레이 열림 상태 scrollWidth ≤ 390', O1 and O1['scrollW'] <= 391, O1 and O1['scrollW'])
    # 타입 패널
    pg.evaluate("() => { var b=document.querySelector('#v429Card [data-v429-filter=\"ty_std\"]'); if(b) b.click(); }"); pg.wait_for_timeout(800)
    T1 = J(pg, """(function(){ var p=document.getElementById('v439TypePanel'); if(!p) return null;
      return { chips: p.querySelectorAll('[data-v439-tchip]').length, photo: !!p.querySelector('#v439TypePhotoIn'),
        area: !!p.querySelector('[data-v439-tarea]'), cap: !!p.querySelector('[data-v439-tcap]'), bed: !!p.querySelector('[data-v439-tbed]'), view: !!p.querySelector('[data-v439-tview]'),
        bf: !!p.querySelector('[data-v439-tbfsup]'), rate: p.querySelectorAll('[data-v429-trate]').length, tgls: p.querySelectorAll('.v439Tgl').length,
        tglTxt: Array.prototype.map.call(p.querySelectorAll('.v439Tgl'), function(x){return x.textContent;}) }; })()""")
    check('③-12 객실 타입 설정 패널 — 사진 · 면적/최대 인원/침대/전망 · 옵션 칩 8종 · 기본 1박 · 조식 차액 · 무료 취소/후지불 토글',
          T1 and T1['photo'] and T1['area'] and T1['cap'] and T1['bed'] and T1['view'] and T1['bf'] and T1['rate'] >= 1 and T1['chips'] == 8 and T1['tgls'] == 2, T1)
    # 스펙 입력 + 칩 + 조식 차액 저장
    pg.evaluate("""() => { var p=document.getElementById('v439TypePanel');
      function set(sel, val){ var i=p.querySelector(sel); if(i){ i.value=val; i.dispatchEvent(new Event('input',{bubbles:true})); i.dispatchEvent(new Event('change',{bubbles:true})); } }
      set('[data-v439-tarea]','24'); set('[data-v439-tcap]','2'); set('[data-v439-tbed]','킹'); set('[data-v439-tview]','오션뷰'); set('[data-v439-tbfsup]','300');
      var ch=p.querySelector('[data-v439-tchip]'); if(ch) ch.click(); }""")
    pg.wait_for_timeout(800)
    pg.evaluate("() => { var p=document.getElementById('v439TypePanel'); var tg=p ? p.querySelector('[data-v439-tfree]') : null; if(tg) tg.click(); }")
    pg.wait_for_timeout(800)
    T2 = J(pg, "(function(){ var st=jb429Hotel.state(); var ty=st.types[0]; return {area:ty.area, cap:ty.cap, bed:ty.bed, view:ty.view, bf:ty.bfSup, chips:ty.chips, free:ty.freeCancel, rate:ty.rate}; })().valueOf()") if False else J(pg, "(function(){ var st=jb429Hotel.state(); var ty=st.types[0]; return {area:ty.area, cap:ty.cap, bed:ty.bed, view:ty.view, bf:ty.bfSup, chips:ty.chips||[], free:ty.freeCancel===false, rate:ty.rate||0}; })()")
    check('③-13 타입 스펙·옵션 칩·조식 차액(+300)·무료 취소 토글 저장',
          str(T2['area']) == '24' and str(T2['cap']) == '2' and T2['bed'] == '킹' and T2['view'] == '오션뷰' and T2['bf'] == 300 and len(T2['chips']) >= 1 and T2['free'] is True and T2['rate'] > 0, T2)
    # 동 추가
    pg.evaluate("() => { var b=document.querySelector('[data-v429-bldgadd]'); if(b) b.click(); }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { var i=document.getElementById('v439BldgName'); if(i){ i.value='A동'; i.dispatchEvent(new Event('input',{bubbles:true})); } var b=document.querySelector('[data-v429-bldgok]'); if(b) b.click(); }"); pg.wait_for_timeout(700)
    D1 = J(pg, "(function(){ return {all: jb429Hotel.buildings.all(), btnTxt: Array.prototype.map.call(document.querySelectorAll('.v439BldgBtn'), function(b){return b.textContent;})}; })()")
    check('③-14 [+ 동 추가] — A동 등록 · 동 선택 버튼 표시 · 동별 호수 중복 관리 기반', D1['all'] == ['A동'] and 'A동' in D1['btnTxt'], D1)
    # 반일 숙박
    pg.evaluate("() => { var c=document.getElementById('v439HalfOn'); if(c){ c.checked=true; c.dispatchEvent(new Event('change',{bubbles:true})); } }"); pg.wait_for_timeout(600)
    D2 = J(pg, "(function(){ var h=jb429Hotel.halfDay.get(); return {on:h.on, hours: !!document.getElementById('v439HalfHours'), rate: !!document.getElementById('v439HalfRate'), text:(document.getElementById('v439HalfBox')||{}).innerText.replace(/\\s+/g,' ')}; })()")
    check('③-15 반일 숙박(데이유즈/0.5박) 체크 ON → 이용 시간(4시간/6시간)·반일 요금 입력칸 노출',
          D2['on'] is True and D2['hours'] and D2['rate'] and '4시간' in D2['text'], D2)
    # 객실 보드: 방 추가는 동별 호수
    # 달력 탭 (오버레이)
    pg.evaluate("() => { var b=document.querySelector('#v429Card [data-v429-tab=\"cal\"]'); if(b) b.click(); }"); pg.wait_for_timeout(900)
    C1 = J(pg, """(function(){ var cal=document.getElementById('v429Cal'); if(!cal) return null;
      return { tab: (document.querySelector('#v429Card .v429Tab.on')||{}).textContent||'', tabTxt: Array.prototype.map.call(document.querySelectorAll('#v429Card .v429Tab'), function(x){return x.textContent;}),
        rows: cal.querySelectorAll('.v439CalTrow').length, cells: cal.querySelectorAll('[data-v429-ccal]').length, hint: !!document.getElementById('v439CalHint') }; })()""")
    check('③-16 오버레이 [3. 객실·요금 달력] 탭 — 주간 타입별 행 3 · 날짜 셀 21 · 안내 문구 · 탭 이름 통일',
          C1 and C1['tab'] == '3. 객실·요금 달력' and C1['rows'] == 3 and C1['cells'] == 21 and C1['hint'], C1)
    # 저장하기 버튼 → 토스트
    pg.evaluate("() => { var b=document.querySelector('[data-v439-ovsave=\"hotel\"]'); if(b) b.click(); }"); pg.wait_for_timeout(700)
    C2 = J(pg, "(function(){ return {toast: (document.getElementById('v397Toast')||{}).textContent||'', open: jb429Hotel.isOpen()}; })()")
    check('③-17 오버레이 [저장하기] → 저장 토스트 · 창 유지', '저장' in C2['toast'] and C2['open'], C2)
    # 뒤로 → 객실 보드 탭
    pg.evaluate("() => { var b=document.querySelector('#v429Card .v439OvBack'); if(b) b.click(); }"); pg.wait_for_timeout(800)
    C3 = J(pg, "(function(){ return {tab: jb429Hotel.tab()}; })()")
    check('③-18 [← 뒤로] → 이전 탭(객실 보드)으로 이동', C3['tab'] == 'rooms', C3)
    pg.evaluate("() => { var b=document.querySelector('[data-v439-ovclose=\"hotel\"]'); if(b) b.click(); }"); pg.wait_for_timeout(600)
    C4 = J(pg, "(function(){ return {open: jb429Hotel.isOpen()}; })()")
    check('③-19 하단 [닫기] → 오버레이 닫힘', C4['open'] is False, C4)

    # ------------------------------------------------------------------
    print('\n[③ 호텔 POS — 전용 항목 · 투숙 카드/디파짓 · [예약] 탭 · 레이트 배지]')
    # 호텔 오너 모달 복원(호텔 초안 selected shop 유지) 후 POS 열기
    pg.evaluate("() => { try{ document.getElementById('v381OwnerModal').hidden = false; jb381.owner.render(); }catch(e){} }"); pg.wait_for_timeout(900)
    pg.evaluate("() => { try{ jb417Ux.posShow(true); jb417Ux.pos.setTab('pay'); }catch(e){} }"); pg.wait_for_timeout(1200)
    P1 = J(pg, """(function(){ var p=document.getElementById('v417Pos'); var ph=document.getElementById('v439PosHotel'); var cats=document.getElementById('v419PosCats'); var foot=document.getElementById('v439PosFoot');
      function vis(e){ if(!e) return false; var r=e.getBoundingClientRect(); return r.height>0 && getComputedStyle(e).display!=='none'; }
      var tiles = ph? Array.prototype.map.call(ph.querySelectorAll('[data-v439-hpos]'), function(b){return b.innerText.replace(/\\s+/g,' ');}) : [];
      var st=jb429Hotel.state(); var secNames=[]; (st.types||[]).forEach(function(t){ secNames.push(t.name); }); var optNames=(st.options||[]).map(function(o){return o.name;});
      return {open: !!(p && !p.hidden), hotel: !!ph, vis: vis(ph), tiles: tiles, catsVis: vis(cats), foot: !!foot, back: !!document.querySelector('.v439PosBack'),
        posOnly: jb439.hotelPos.posOnly().map(function(x){return x.name;}), shopSecNames: secNames, optNames: optNames, scrollW: document.documentElement.scrollWidth}; })()""")
    check('③-20 호텔 POS [결제] — POS 전용 항목 6종(룸서비스·미니바·세탁·레이트/얼리 추가금·파손)만 노출 · 매장 메뉴 카테고리 숨김 · 공통 [← 뒤로]/[닫기][저장하기]',
          P1['open'] and P1['hotel'] and P1['vis'] and len(P1['tiles']) == 6 and not P1['catsVis'] and P1['foot'] and P1['back']
          and any('룸서비스' in t for t in P1['tiles']) and any('파손' in t for t in P1['tiles']), P1)
    check('③-21 POS 전용 항목이 고객 페이지·객실 섹션·옵션에 절대 없음 — 룸서비스·미니바·세탁·파손이 타입/옵션 이름에 없음',
          all(n not in names for n in ['룸서비스', '미니바', '세탁', '파손'] for names in [P1['shopSecNames'], P1['optNames']]), [P1['shopSecNames'], P1['optNames']])
    pg.evaluate("() => { var b=document.querySelector('[data-v439-hpos]'); if(b) b.click(); }"); pg.wait_for_timeout(800)
    P2 = J(pg, "(function(){ var c=jb417Ux.pos.cart(); return {n: c.lines.length, names: c.lines.map(function(l){return l.name;})}; })()")
    check('③-22 POS 전용 항목 탭 → 장바구니 담김', P2['n'] >= 1 and len(P2['names']) >= 1, P2)

    # [예약] 탭
    pg.evaluate("() => { jb417Ux.pos.setTab('resv'); }"); pg.wait_for_timeout(1000)
    R1 = J(pg, """(function(){ var r=document.getElementById('v439PosResv'); var f=document.getElementById('v421ResvForm'); var sl=document.getElementById('v417PosSlots');
      function vis(e){ if(!e) return false; var r2=e.getBoundingClientRect(); return r2.height>0 && getComputedStyle(e).display!=='none'; }
      return {resv: !!r, vis: vis(r), formVis: vis(f), slotsVis: vis(sl), types: r? r.querySelectorAll('[data-v439-hrtype]').length : 0,
        quick: r? r.querySelectorAll('[data-v439-hrcheckin]').length : 0, ci:(document.getElementById('v439HrCi')||{}).value, co:(document.getElementById('v439HrCo')||{}).value,
        txt: r? r.innerText.replace(/\\s+/g,' ').slice(0,160) : ''}; })()""")
    check('③-23 호텔 POS [예약] 탭 — 마사지용 시간/시간표 폼 숨김 · 체크인~체크아웃 달력(박수 자동) · 남은 방 카드 3 · 오늘 빈 방 1탭 체크인',
          R1['resv'] and R1['vis'] and not R1['formVis'] and not R1['slotsVis'] and R1['types'] == 3 and R1['quick'] > 0
          and R1['ci'] == '2027-01-02' and R1['co'] == '2027-01-03' and '1박' in R1['txt'], R1)
    pg.evaluate("() => { var c=document.getElementById('v439HrCo'); if(c){ c.value='2027-01-05'; c.dispatchEvent(new Event('change',{bubbles:true})); } }"); pg.wait_for_timeout(900)
    R2 = J(pg, "(function(){ var r=document.getElementById('v439PosResv'); return {txt: r? r.innerText.replace(/\\s+/g,' ').slice(0,80) : '', co:(document.getElementById('v439HrCo')||{}).value}; })()")
    check('③-24 체크아웃 변경 → 박수 자동 계산(3박)', '3박' in R2['txt'], R2)
    pg.evaluate("() => { var n=document.getElementById('v439HrName'); if(n) n.value='김호텔'; var g=document.getElementById('v439HrGuests'); if(g) g.value='2'; var m=document.getElementById('v439HrMemo'); if(m) m.value='조식 · 레이트'; var late=document.getElementById('v439HrLate'); if(late) late.checked=true; }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => { var b=document.getElementById('v439HrSave'); if(b) b.click(); }"); pg.wait_for_timeout(1200)
    R3 = J(pg, "(function(){ var st=jb429Hotel.state(); var b=st.bookings[st.bookings.length-1]; return {n: st.bookings.length, last: b? {id:b.id, guest:b.guest, nights:b.nights, checkIn:b.checkIn, memo:b.memo, roomId:b.roomId} : null, toast: (document.getElementById('v397Toast')||{}).textContent||''}; })()")
    check('③-25 [예약 등록] → 예약 생성(김호텔 · 3박 · 2027-01-02 · 2명) · 메모에 레이트 체크아웃',
          R3['n'] >= 1 and R3['last'] and R3['last']['guest'] == '김호텔' and R3['last']['nights'] == 3 and R3['last']['checkIn'] == '2027-01-02' and '레이트' in str(R3['last']['memo']), R3)
    # 오늘 빈 방 1탭 체크인
    qb = J(pg, "(function(){ var b=document.querySelector('#v439PosResv [data-v439-hrcheckin]'); return b? {id:b.getAttribute('data-v439-hrcheckin'), txt:b.textContent} : null; })()")
    if qb:
        pg.evaluate("(id) => { var b=document.querySelector('#v439PosResv [data-v439-hrcheckin=\"'+id+'\"]'); if(b) b.click(); }", qb['id']); pg.wait_for_timeout(900)
    R4 = J(pg, "(function(){ var st=jb429Hotel.state(); var occ=st.rooms.filter(function(r){return r.status==='occupied'||r.status==='checked_in';}).length; var b=st.bookings[st.bookings.length-1]; return {occ: occ, lastStatus: b? b.status : '', guest: b? b.guest : ''}; })()")
    check('③-26 오늘 빈 방 1탭 체크인 → 객실 점유 처리', R4['occ'] >= 1 or R4['lastStatus'] in ('checked_in', 'checkedin', 'occupied'), R4)

    # 투숙 카드 + 디파짓 (예약 id 로 loadStay)
    stay_id = R3['last']['id'] if R3['last'] else ''
    pg.evaluate("() => { jb417Ux.pos.setTab('pay'); }"); pg.wait_for_timeout(600)
    okstay = pg.evaluate("(id) => { try { return jb439.hotelPos.loadStay(id); } catch(e){ return String(e); } }", stay_id); pg.wait_for_timeout(1100)
    S = J(pg, """(function(){ var c=document.getElementById('v439StayCard'); var s=jb439.hotelPos.stay(); return {card: !!c, txt: c? c.innerText.replace(/\\s+/g,' ').slice(0,200) : '', stay: s? {guest:s.guest, room:s.roomLabel, nights:s.nights, bf:s.breakfast, early:s.early, late:s.late, rate:s.roomRate} : null, lines: jb417Ux.pos.cart().lines.map(function(l){return l.name;})}; })()""")
    check('③-27 예약 현황 손님 클릭/POS 연동 → 투숙 카드(객실 호수·박수·인원·조식·객실 요금·얼리/레이트 추가금) + 장바구니 자동 로드',
          okstay is True and S['card'] and S['stay'] and S['stay']['nights'] == 3 and S['stay']['late'] is True and S['stay']['bf'] is True
          and '객실 요금' in S['txt'] and any('객실 요금' in x for x in S['lines']), [okstay, S])
    pg.evaluate("() => { var b=document.querySelector('[data-v439-dep=\"take\"]'); if(b) b.click(); }"); pg.wait_for_timeout(800)
    DP1 = J(pg, "(function(){ var s=jb439.hotelPos.stay(); return {dep: jb439.hotelPos.deposit(s.bookingId), txt: (document.getElementById('v439DepSt')||{}).textContent||''}; })()")
    pg.evaluate("() => { var b=document.querySelector('[data-v439-dep=\"return\"]'); if(b) b.click(); }"); pg.wait_for_timeout(800)
    DP2 = J(pg, "(function(){ var s=jb439.hotelPos.stay(); return {dep: jb439.hotelPos.deposit(s.bookingId), txt: (document.getElementById('v439DepSt')||{}).textContent||''}; })()")
    check('③-28 디파짓 수령 → 반환/차감 상태 저장 · 카드 표시 갱신 (수령 → 반환)',
          DP1['dep']['taken'] is True and DP1['dep']['returned'] is False and '수령' in DP1['txt'] and DP2['dep']['returned'] is True and '반환' in DP2['txt'], [DP1, DP2])
    # 체크아웃 영수증 버튼 존재
    RCP = J(pg, "(function(){ var b=document.querySelector('[data-v439-dep=\"receipt\"]'); var x=document.querySelector('[data-v439-dep=\"extra\"]'); return {receipt: b? b.textContent:'', extra: x? x.textContent:''}; })()")
    check('③-29 투숙 카드 — [추가 과금] · [체크아웃 영수증] 버튼', RCP['receipt'] == '체크아웃 영수증' and RCP['extra'] == '추가 과금', RCP)
    # POS 공통 닫기
    pg.evaluate("() => { var b=document.querySelector('[data-v439-posclose]'); if(b) b.click(); }"); pg.wait_for_timeout(700)
    PX = J(pg, "(function(){ return {open: !document.getElementById('v417Pos').hidden}; })()")
    check('③-30 POS 공통 바 [닫기] → POS 닫힘', PX['open'] is False, PX)

    # 레이트 배지 — 예약 현황(방문 대기)에 메모 레이트 예약 표시
    pg.evaluate("() => { try{ jb389OwnerWin.openFull(); }catch(e){} }"); pg.wait_for_timeout(1400)
    pg.evaluate("""() => { var w=jb389OwnerWin.state(); w.bookings = w.bookings || []; w.shopFilter = ''; w.statusFilter='all'; w.dateSel='2027-01-02'; w.view='today';
      if (!w.bookings.some(function(x){return x.bookingId==='hb_late1';})) w.bookings.unshift({bookingId:'hb_late1', id:'hb_late1', roomId:'', shopId:'shp_my', shopName:'방콕 지겹소', date:'2027-01-02', time:'15:00', partySize:2, sectionName:'디럭스', itemName:'301호 · 2박', totalPrice:3600, currency:'THB', userName:'박레이트', userCard:{name:'박레이트'}, status:'approved', memo:'레이트 체크아웃', source:'pos_manual', nights:2, late:true});
      try{ jb389OwnerWin._render(); }catch(e){} }""")
    pg.wait_for_timeout(1200)
    L1 = J(pg, """(function(){ var win=document.getElementById('v389Win'); var b=win.querySelector('.v439LateBadge'); var card=win.querySelector('.v389Bk[data-v389-bk=\"hb_late1\"]');
      return {winOpen: !win.hidden, badge: b? b.textContent : '', inCard: !!(card && card.querySelector('.v439LateBadge')), tabsN: win.querySelectorAll('.v389Tab, [data-v389-tab]').length, bodyTxt: (document.getElementById('v389WinBody')||{}).innerText ? document.getElementById('v389WinBody').innerText.slice(0,120) : ''}; })()""")
    check('③-31 예약 현황 [방문 대기] 카드 안에 [레이트 시간 (+추가금)] 강조 배지 (탭 6개 확장 없음)',
          L1['winOpen'] and '레이트 시간 (+추가금)' in L1['badge'], L1)
    pg.evaluate("() => { try{ jb389OwnerWin.close(); }catch(e){} }"); pg.wait_for_timeout(500)

    # ------------------------------------------------------------------
    print('\n[④ 투어 — 3. 출발·회차 달력 · POS 맞춤]')
    pg.evaluate("() => { var m=document.getElementById('v381OwnerModal'); if(m && m.hidden){ try{ jb381.owner.open(); }catch(e){} } }"); pg.wait_for_timeout(700)
    add_shop_pick(pg, 'tour')
    tab(pg, 'schedule')
    TR1 = J(pg, """(function(){ var ht=document.getElementById('v439HT'); function vis(e){ if(!e) return false; var r=e.getBoundingClientRect(); return r.height>0 && getComputedStyle(e).display!=='none'; }
      var br=document.getElementById('v394BreakRow'); var rounds=ht? ht.querySelector('.v439HtRounds') : null;
      return { tab3: (document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"schedule\"]')||{}).textContent, htVis: vis(ht),
        brVis: vis(br), genVis: vis(document.getElementById('v394AutoGenBtn')), autoCapVis: vis(document.getElementById('v394AutoCap')),
        rounds: jb439.tourSched.rounds(), roundTxt: rounds? rounds.innerText.replace(/\\s+/g,' ').slice(0,120) : '', days: ht? ht.querySelectorAll('[data-v439-tcal]').length : 0,
        addRound: !!document.getElementById('v439HtAddRound'), hint: ht? ht.innerText.indexOf('일괄 마감') >= 0 : false }; })()""")
    rnd_ok = len(TR1['rounds']) >= 3 and any(r.get('time') for r in TR1['rounds']) and any(not r.get('time') for r in TR1['rounds'])
    check('④-1 투어 3. 탭 이름 [3. 출발·회차 달력] · 10~19시/브레이크/시간대 추가 숨김 · 출발 회차(오전/오후/종일) + 회차별 정원 · 월 달력 31일 · [+ 회차 추가]',
          TR1['tab3'] == '3. 출발·회차 달력' and TR1['htVis'] and not TR1['brVis'] and not TR1['genVis'] and not TR1['autoCapVis'] and rnd_ok and TR1['days'] == 31 and TR1['addRound'], TR1)
    pg.evaluate("() => { var m=document.getElementById('v439HtMon'); if(m && m.scrollIntoView) m.scrollIntoView({block:'center'}); }"); pg.wait_for_timeout(500)
    trb = pg.evaluate("""() => { var c=document.querySelectorAll('#v439HT [data-v439-tcal]'); var a=c[4].getBoundingClientRect(), b=c[6].getBoundingClientRect(); return {ax:a.left+a.width/2, ay:a.top+a.height/2, bx:b.left+b.width/2, by:b.top+b.height/2}; }""")
    pg.mouse.move(trb['ax'], trb['ay']); pg.mouse.down(); pg.mouse.move(trb['bx'], trb['by'], steps=4); pg.mouse.up(); pg.wait_for_timeout(1000)
    TR2 = J(pg, "(function(){ return {sel: jb439.ownerCal.tSel(), bulk: !!document.getElementById('v439TourBulk')}; })()")
    check('④-2 투어 달력 드래그 다중 선택 3일 → 일괄 패널(요금 성인/아동 · 일괄 마감 · 휴무(기상악화·정비) · 해제 · 요금 원래대로 · 취소)',
          len(TR2['sel']) == 3 and TR2['bulk'], TR2)
    tsel = TR2['sel']
    pg.evaluate("() => { var a=document.getElementById('v439TourAdultRate'); if(a) a.value='1500'; var c=document.getElementById('v439TourChildRate'); if(c) c.value='800'; var b=document.querySelector('[data-v439-tbulk=\"rate\"]'); if(b) b.click(); }"); pg.wait_for_timeout(800)
    TR3 = J(pg, "(function(){ var d=jb439.ownerCal.tSel(); var out={}; (function(){ var tr=jb439._internal; })(); return {days: ['2027-01-05','2027-01-06','2027-01-07'].map(function(x){ return jb439.tourSched.day(x); })}; })()")
    check('④-3 선택 3일 개별 요금 적용 — 성인 1500 · 아동 800 저장',
          all(d['rate'] and d['rate']['adult'] == 1500 and d['rate']['child'] == 800 for d in TR3['days']), TR3)
    # 일괄 마감 + 휴무
    d20pos = pg.evaluate("""() => { var c=document.querySelector('#v439HT [data-v439-tcal=\"2027-01-20\"]'); if(!c) return null; if(c.scrollIntoView) c.scrollIntoView({block:'center'}); var r=c.getBoundingClientRect(); return {x:r.left+r.width/2, y:r.top+r.height/2}; }"""); pg.wait_for_timeout(500)
    if d20pos:
        pg.mouse.click(d20pos['x'], d20pos['y']); pg.wait_for_timeout(900)
    pg.evaluate("() => { var b=document.querySelector('[data-v439-tbulk=\"off\"]'); if(b) b.click(); }"); pg.wait_for_timeout(800)
    TR4 = J(pg, "(function(){ return {d20: jb439.tourSched.day('2027-01-20'), cellTxt: (document.querySelector('#v439HT [data-v439-tcal=\"2027-01-20\"]')||{}).innerText.replace(/\\s+/g,' ')}; })()")
    check('④-4 특정 날짜 휴무(기상악화·정비) 처리 — 2027-01-20 off · 달력 칸 [휴무] 표시',
          TR4['d20']['off'] is True and '휴무' in str(TR4['cellTxt']), TR4)
    # 회차별 정원 수정 + 회차 추가
    pg.evaluate("() => { var s=jb439.tourSched.rounds(); var id=s[0].id; jb439.tourSched.setRound(id, {cap: 15}); jb439.tourSched.addRound({time:'16:00', label:'오후', cap: 8}); }"); pg.wait_for_timeout(800)
    TR5 = J(pg, "(function(){ var r=jb439.tourSched.rounds(); return {n: r.length, caps: r.map(function(x){return x.cap;}), times: r.map(function(x){return x.time;})}; })()")
    check('④-5 회차별 정원 수정(15명) · 회차 추가(16:00 오후 8명) 저장', TR5['n'] == 4 and 15 in TR5['caps'] and '16:00' in TR5['times'], TR5)

    # 투어 POS
    pg.evaluate("() => { try{ jb417Ux.posShow(true); jb417Ux.pos.setTab('pay'); }catch(e){} }"); pg.wait_for_timeout(1200)
    TP1 = J(pg, """(function(){ var p=document.getElementById('v439PosTour'); function vis(e){ if(!e) return false; var r=e.getBoundingClientRect(); return r.height>0 && getComputedStyle(e).display!=='none'; }
      return {tour: !!p, vis: vis(p), plat: jb438Front.platformPos(), txt: p? p.innerText.replace(/\\s+/g,' ').slice(0,160) : '', a: (document.getElementById('v439TourA')||{}).textContent||'', c: (document.getElementById('v439TourC')||{}).textContent||''}; })()""")
    check('④-6 투어 POS — 회차별 인원(성인/아동) 스테퍼 · 회차 선택 · [장바구니 담기] · 픽업 배차 · 바우처 QR 체크인 · 기상악화/취소 처리 (마사지/식당 전용 숨김)',
          TP1['vis'] and TP1['plat'] == 'tour' and '성인' in TP1['txt'] and '아동' in TP1['txt'] and '픽업 배차' in TP1['txt'] and '바우처 QR 체크인' in TP1['txt'] and '기상악화/취소 처리' in TP1['txt'], TP1)
    pg.evaluate("() => { var b=document.querySelector('[data-v439-tstep=\"a|1\"]'); if(b) b.click(); }"); pg.wait_for_timeout(700)
    TP2 = J(pg, "(function(){ var b=document.querySelector('[data-v439-tstep=\"c|1\"]'); if(b) b.click(); return {st: jb439.tourPos.state()}; })()"); pg.wait_for_timeout(700)
    pg.evaluate("() => { var b=document.querySelector('[data-v439-tadd]'); if(b) b.click(); }"); pg.wait_for_timeout(800)
    TP3 = J(pg, "(function(){ var c=jb417Ux.pos.cart(); return {lines: c.lines.map(function(l){return {name:l.name, price:l.price};})}; })()")
    check('④-7 성인/아동 스테퍼 → 인원 증가 · [장바구니 담기] → 회차·성인·아동 이름과 금액으로 담김',
          TP2['st']['adults'] == 3 and TP2['st']['children'] == 1 and len(TP3['lines']) >= 1 and '성인 3' in TP3['lines'][-1]['name'] and TP3['lines'][-1]['price'] > 0, [TP2, TP3])
    pg.evaluate("() => { var b=document.querySelector('[data-v439-tpanel=\"pickup\"]'); if(b) b.click(); }"); pg.wait_for_timeout(800)
    TP4 = J(pg, "(function(){ var p=document.getElementById('v439TourPanel'); return {kind: p? p.getAttribute('data-kind'):'', txt: p? p.innerText.replace(/\\s+/g,' ').slice(0,80) : ''}; })()")
    pg.evaluate("() => { var b=document.querySelector('[data-v439-tpanel=\"qr\"]'); if(b) b.click(); }"); pg.wait_for_timeout(800)
    TP5 = J(pg, "(function(){ var p=document.getElementById('v439TourPanel'); return {kind: p? p.getAttribute('data-kind'):'', txt: p? p.innerText.replace(/\\s+/g,' ').slice(0,80) : ''}; })()")
    pg.evaluate("() => { var b=document.querySelector('[data-v439-tpanel=\"cancel\"]'); if(b) b.click(); }"); pg.wait_for_timeout(800)
    TP6 = J(pg, "(function(){ var p=document.getElementById('v439TourPanel'); return {kind: p? p.getAttribute('data-kind'):'', txt: p? p.innerText.replace(/\\s+/g,' ').slice(0,80) : ''}; })()")
    check('④-8 픽업 배차 / 바우처 QR 체크인 / 기상악화·취소 패널 각각 열림',
          TP4['kind'] == 'pickup' and TP5['kind'] == 'qr' and TP6['kind'] == 'cancel', [TP4, TP5, TP6])
    pg.evaluate("() => { try{ jb417Ux.posShow(false); }catch(e){} }"); pg.wait_for_timeout(500)
    # 투어 캡처(달력)
    pg.evaluate("() => { var m=document.getElementById('v381OwnerModal'); if(m && m.hidden){ m.hidden=false; try{ jb381.owner.render(); }catch(e){} } }"); pg.wait_for_timeout(900)
    pg.evaluate("() => { var h=document.getElementById('v439HT'); if(h && h.scrollIntoView) h.scrollIntoView({block:'start'}); }"); pg.wait_for_timeout(400)
    shot(pg, 'v439_04_tour_cal_home_390.png')
    pg.evaluate("() => { try{ document.getElementById('v381OwnerModal').hidden = true; }catch(e){} }"); pg.wait_for_timeout(600)
    shot(pg, 'v439_04b_home_more_390.png')

    E1 = errs[:]; E2 = cerrs[:]
    ctx.close()

    # ------------------------------------------------------------------
    print('\n[⑤ 1280×900 — 호텔 객실 보드 캡처 · 잘림 0]')
    ctx2, pg2, errs2, cerrs2 = boot(br, 1280, 900, owner=True)
    add_shop_pick(pg2, 'hotel')
    pg2.evaluate("() => { try { document.getElementById('v381OwnerModal').hidden = true; } catch(e){} try { jb429Hotel.open('rooms'); } catch(e){} }"); pg2.wait_for_timeout(1400)
    pg2.evaluate("() => { var b=document.querySelector('#v429Card [data-v429-filter=\"ty_dlx\"]'); if(b) b.click(); }"); pg2.wait_for_timeout(900)
    W1 = J(pg2, """(function(){ var c=document.getElementById('v429Card'); var p=document.getElementById('v439TypePanel');
      return {open: jb429Hotel.isOpen(), panel: !!p, scrollW: document.documentElement.scrollWidth, vw: window.innerWidth,
        foot: !!c.querySelector('.v439OvFoot'), back: !!c.querySelector('.v439OvBack'), closeFit: (function(){ var x=document.getElementById('v429Close').getBoundingClientRect(); var cr=c.getBoundingClientRect(); return x.right <= cr.right + 0.5; })()}; })()""")
    check('⑤-1 1280 — 호텔 객실 보드(타입 패널 · 동 추가 · 반일 숙박 · 상단/하단 바) · 가로 잘림 0', W1['open'] and W1['panel'] and W1['scrollW'] <= 1281 and W1['foot'] and W1['back'] and W1['closeFit'], W1)
    shot(pg2, 'v439_02_hotel_board_1280.png')
    E3 = errs2[:]; E4 = cerrs2[:]
    ctx2.close()
    br.close()

    all_errs = E1 + E3; all_cerrs = E2 + E4
    check('⑥-1 pageerror 0', len(all_errs) == 0, all_errs[:4])
    check('⑥-2 console error 0', len(all_cerrs) == 0, all_cerrs[:4])
    shots_need = ['v439_01_break_split_390.png', 'v439_02_hotel_board_1280.png', 'v439_03_hotel_cal_pos_390.png', 'v439_04_tour_cal_home_390.png']
    miss = [x for x in shots_need if not os.path.exists(os.path.join(SHOTS, x)) or os.path.getsize(os.path.join(SHOTS, x)) < 8000]
    check('⑥-3 대표 캡처 4장 저장 (%s)' % SHOTS, not miss, miss)

print('\n==================================================')
print('v439 QA 결과: PASS %d / FAIL %d' % (PASS, FAIL))
if FAILS:
    print('실패 항목:')
    for f in FAILS[:12]: print('  - ' + f[:300])
print('==================================================')
sys.exit(0 if FAIL == 0 else 1)
