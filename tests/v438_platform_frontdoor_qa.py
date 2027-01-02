#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v438 QA — 4대 오너 플랫폼 앞문 완성 + 카테고리 잠금 + 섹션·품목 업종별 전환 + 할인권 정리
  ⓪ 정적 — ES5 · 미러 SHA · 버전 1.0.240 / 439 · notices v438 7개 국어(24장) · 마커 · CSS 마커
  ① 390×844 — 저장된 가게: 대분류 잠금(선택 1개 강조 + 나머지 disabled + 안내 1줄 · 클릭 차단) · 세부 업종 변경 가능
     · [새로 쓰기] → 잠금 해제 → 대분류 변경 → 업종별 2. 섹션·품목 (바로가기 바 · 예시 문구 · 빈 화면 · 추천 예시)
  ② [+ 가게 추가] → 4대 플랫폼 2×2 우선 선택 화면 → 식당·카페 선택 → 전용 화면 · 바로가기 3종 실제 패널 오픈
  ③ 호텔·숙박 동일 확인 + 추천 섹션(디럭스 · 스위트 · 조식·옵션) + 기본 정보 저장 → 2. 섹션·품목 자동 이동
  ④ 투어·액티비티 동일 확인 + 추천 섹션(데이 투어 · 액티비티 · 픽업)
  ⑤ 마사지·스파 초안 [룸·코스 설정] → 간편 POS 코스 관리 · POS 직접 입력 품목 이름 플레이스홀더 4업종
  ⑥ 390/1280 잘림 0 ([+ 섹션 추가] · [이 섹션 삭제] · 0/10) · 1280 제휴 할인권 (옛 할인율 숨김 + 등급별 줄 밀착)
  ⑦ 콘솔/pageerror 0 · 대표 캡처 4장 (/workspace/work/v438-shots)
Run: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v438_platform_frontdoor_qa.py
"""
import hashlib, json, os, re, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v438-shots'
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
print('\n[⓪ 정적 — ES5 · 미러 SHA · 버전 1.0.240 / 439 · notices v438 7개 국어 · v438 마커]')
v381 = rd(os.path.join(ROOT, 'modules/v381-booking.js'))
v432 = rd(os.path.join(ROOT, 'modules/v432-polish.js'))
v426 = rd(os.path.join(ROOT, 'modules/v426-massage.js'))
v438 = rd(os.path.join(ROOT, 'modules/v438-platform-frontdoor.js'))
gems = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
html = rd(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))

bad_es5 = []
try:
    import esprima
    for f in ['modules/v381-booking.js', 'modules/v432-polish.js', 'modules/v438-platform-frontdoor.js', 'modules/v426-massage.js', 'modules/v347-gems.js', 'modules/notices.js']:
        try: esprima.parseScript(rd(os.path.join(ROOT, f)))
        except Exception as e: bad_es5.append(f + ':' + str(e)[:90])
except ImportError:
    bad_es5.append('esprima missing')
check('⓪-1 esprima ES5 — v381-booking · v432-polish · v438-platform-frontdoor · v426-massage · v347-gems · notices 파싱 통과', not bad_es5, bad_es5[:3])

mirror_bad = []
for rel in ['index.html', 'privacy.html', 'manifest.json', 'icon-192.png', 'icon-512.png']:
    a = os.path.join(ROOT, rel); b = os.path.join(ASSETS, rel)
    if not (os.path.exists(a) and os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append(rel)
for f in sorted(os.listdir(os.path.join(ROOT, 'modules'))):
    if not f.endswith('.js'): continue
    a = os.path.join(ROOT, 'modules', f); b = os.path.join(ASSETS, 'modules', f)
    if not (os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append('modules/' + f)
check('⓪-2 루트 ↔ android assets 미러 SHA-256 일치 — 0개 불일치', not mirror_bad, mirror_bad[:5])

check('⓪-3 버전 1.0.240 / versionCode 440 — index 푸터 2곳 · V265_VERSION · build.gradle.kts · index ≤ 4,290,000 B (%d B)' % os.path.getsize(INDEX),
      html.count('June bee Version 1.0.240') == 2 and "var V265_VERSION = '1.0.' + '240', V265_VERSION_CODE = 440;" in html
      and re.search(r'versionCode\s*=\s*440\b', gradle) is not None and 'versionName = "1.0.240"' in gradle
      and os.path.getsize(INDEX) <= 4290000)

# 공지 — 7개 국어 각각 [v438, v437, v436, v435, ... v402] 24장 · 깨진 카드 0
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
    v439_t = {'ko': 'June bee v439 업데이트', 'en': 'June bee v439 update', 'ja': 'June bee v439 アップデート', 'zh': 'June bee v439 更新', 'th': 'อัปเดต June bee v439', 'vi': 'Cập nhật June bee v439', 'es': 'Actualización de June bee v439', 'ru': 'Обновление June bee v439'}[lg]
    v438_t = {'ko': 'June bee v438 업데이트', 'en': 'June bee v438 update', 'ja': 'June bee v438 アップデート', 'zh': 'June bee v438 更新', 'th': 'อัปเดต June bee v438', 'vi': 'Cập nhật June bee v438', 'es': 'Actualización de June bee v438', 'ru': 'Обновление June bee v438'}[lg]
    v437_t = {'ko': 'June bee v437 업데이트', 'en': 'June bee v437 update', 'ja': 'June bee v437 アップデート', 'zh': 'June bee v437 更新', 'th': 'อัปเดต June bee v437', 'vi': 'Cập nhật June bee v437', 'es': 'Actualización de June bee v437', 'ru': 'Обновление June bee v437'}[lg]
    v436_t = {'ko': 'June bee v436 업데이트', 'en': 'June bee v436 update', 'ja': 'June bee v436 アップデート', 'zh': 'June bee v436 更新', 'th': 'อัปเดต June bee v436', 'vi': 'Cập nhật June bee v436', 'es': 'Actualización de June bee v436', 'ru': 'Обновление June bee v436'}[lg]
    v440_t = {'ko': 'June bee v440 업데이트', 'en': 'June bee v440 update', 'ja': 'June bee v440 アップデート', 'zh': 'June bee v440 更新', 'th': 'อัปเดต June bee v440', 'vi': 'Cập nhật June bee v440', 'es': 'Actualización de June bee v440', 'ru': 'Обновление June bee v440'}[lg]
    ok = len(cards) == 26 and cards[0] == v440_t and cards[1] == v439_t and cards[2] == v438_t and cards[3] == v437_t and cards[4] == v436_t and 'v435' in cards[5] and not left
    if not ok: notice_ok = False; notice_detail.append((lg, len(cards), cards[:4], [x[:30] for x in left[:2]]))
check('⓪-4 공지 — 7개 국어 각각 최상단 v439 · 2번째 v438 · 3번째 v437 · 이어서 v436~v402 25장 정상 카드(깨진 카드 0)', notice_ok, notice_detail[:3])

# v432 — 카테고리 잠금 규칙
lock_markers = ['v438CatLockNote', 'catLocked438', 'isDraft438', 'v438Locked', '업종을 바꾸려면 위 [새로 쓰기]를 눌러 주세요', '_v438New', "box438.classList.add('v438Locked')"]
check('⓪-5 v432-polish.js — 대분류 잠금(v438Locked · 안내 1줄 · disabled · pickCat432 가드 · _v438New 초안만 해제) 마커',
      all(x in v432 for x in lock_markers) and "if (catLocked438() && platform !== curP)" in v432
      and 'chips[i].disabled = true' in v432 and "noteL.textContent = '업종을 바꾸려면 위 [새로 쓰기]를 눌러 주세요'" in v432,
      [x for x in lock_markers if x not in v432][:5])

# v381 — 새 가게 4대 플랫폼 우선 선택 + 저장 후 자동 이동
v381_markers = ['ADD_PLAT438', 'v438PickGrid', 'v438PickCard', 'ownerShopAddPick', 'data-v381-act="ownerShopAddPick"', '_v438New: true', 'fromBasic438', 'window.__v438SavedToSections', "O.tab = 'sections'; O.secIdx = 0;"]
check('⓪-6 v381-booking.js — [+ 가게 추가] 4대 플랫폼 2×2 카드(ownerShopAddPick) · 새 초안 _v438New(shop·form 유지) · 기본 정보 저장 성공 → 2. 섹션·품목 자동 전환 + 맨 위 스크롤',
      all(x in v381 for x in v381_markers) and 'fromBasic438' in v381[v381.index('function ownerSaveAll'):v381.index('function ownerSaveAll') + 9000],
      [x for x in v381_markers if x not in v381][:5])
check('⓪-7 v381 — 새 가게 이름 기본값 · 4대 카드 한 줄 특징(룸·코스 설정 · 테이블 맵 · 객실 보드 · 회차·정원) · old #v393NewShopName 제거',
      "['massage', '마사지·스파', '룸·코스 설정 · 강도·팁']" in v381 and "['food', '식당·카페', '테이블 맵 · 주방 보드 · 테이블 QR']" in v381
      and "['hotel', '호텔·숙박', '객실 보드 · 주간 달력 · 체크인 QR']" in v381 and "['tour', '투어·액티비티', '회차·정원 · 픽업 배차 · 바우처 QR']" in v381
      and 'v393NewShopName' not in v381[v381.index('function openOwnerAddShop'):v381.index('function ownerShopAddGo')])

# v438 module markers
v438_markers = ['v438ShortBar', 'v438ShortBtn', '룸·코스 설정', '테이블 맵', '주방 보드', '테이블 QR', '객실 보드', '주간 달력', '체크인 QR',
                '회차·정원', '픽업 배차', '바우처 QR',
                '새 섹션 이름 (예: 메인 메뉴)', '예: 시그니처 팟타이 · 맵기 선택 가능', '예: 팟타이', '조리·대기(분, 선택)',
                '새 섹션 이름 (예: 디럭스 객실)', '예: 오션뷰 · 조식 포함', '예: 디럭스 트윈',
                '새 섹션 이름 (예: 데이 투어)', '예: 호텔 픽업 · 가이드 포함', '예: 산호섬 투어',
                '메인 메뉴 · 사이드 · 음료·디저트', '디럭스 · 스위트 · 조식·옵션', '데이 투어 · 액티비티 · 픽업', '마사지 · 스파 · 네일',
                '품목 이름 (예: 음료 추가)', '품목 이름 (예: 레이트 체크아웃)', '품목 이름 (예: 픽업 추가)', '품목 이름 (예: 추가 마사지)',
                '#v394PromoFld .v394PctRow{display:none !important}', '.v420TierRow{display:flex !important;align-items:center !important;justify-content:flex-start !important;gap:12px !important',
                '#v381OwnerBody #v381SecAddBtn{flex:0 0 auto !important', '#v381OwnerBody #v398SecPhotoCnt{flex:0 0 auto !important;white-space:nowrap !important']
check('⓪-8 v438-platform-frontdoor.js — 바로가기 바 4업종 · 예시 문구 4업종 · 추천 라벨 4업종 · POS 품목 이름 4업종 · 할인권 CSS · 잘림 CSS 마커',
      all(x in v438 for x in v438_markers), [x for x in v438_markers if x not in v438][:6])
check('⓪-9 v438 추천 섹션 데이터 — food 3종(메인 메뉴 · 사이드 · 음료·디저트 / 팟타이) · hotel 3종(디럭스 · 스위트 · 조식·옵션 / 레이트 체크아웃) · tour 3종(데이 투어 · 액티비티 · 픽업 / 산호섬 투어)',
      "{ name: '메인 메뉴'" in v438 and "{ name: '사이드'" in v438 and "{ name: '음료·디저트'" in v438 and "name: '팟타이'" in v438
      and "{ name: '디럭스'" in v438 and "{ name: '스위트'" in v438 and "{ name: '조식·옵션'" in v438 and "name: '레이트 체크아웃'" in v438
      and "{ name: '데이 투어'" in v438 and "{ name: '액티비티'" in v438 and "{ name: '픽업'" in v438 and "name: '산호섬 투어'" in v438)
check('⓪-10 v347-gems v438-loader(맨 뒤 · v435 뒤) + v426 shopId426 새 초안 id 우선 + v435/v434/v433/v432/v431 로더 보존',
      "var files = ['v438-platform-frontdoor.js'];" in gems and gems.index('v438-platform-frontdoor.js') > gems.index('v435-shared-mail.js')
      and "if (os.shop._draftId) return String(os.shop._draftId);" in v426
      and all(x in gems for x in ['v426-massage.js', 'v428-restaurant.js', 'v429-hotel.js', 'v430-tour.js', 'v433-airport-taxi.js', 'v435-shared-mail.js']))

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
    ctx.add_init_script("try{ localStorage.removeItem('jb436_subcat_v1'); localStorage.removeItem('jb420_shopcat_v1'); }catch(e){}")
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

def open_owner(pg, sid=None):
    if sid:
        pg.evaluate("(sid) => { try { jb410OwnerMode.setOn(true); } catch(e){} try { if (jb402TabletDesktop.isSplit()) jb402TabletDesktop.exitSplit(true); } catch(e){} jb381.owner.open(sid); }", sid)
    else:
        pg.evaluate("() => { try { if (jb402TabletDesktop.isSplit()) jb402TabletDesktop.exitSplit(true); } catch(e){} jb381.owner.open(); }")
    pg.wait_for_timeout(1500)

def resume_owner(pg):
    pg.evaluate("() => { var m=document.getElementById('v381OwnerModal'); if (m) m.hidden=false; try { jb381.owner.render(); } catch(e){} }")
    pg.wait_for_timeout(900)

def tab(pg, name):
    pg.evaluate("(t) => { var b=document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"'+t+'\"]'); if(b) b.click(); }", name)
    pg.wait_for_timeout(1000)

def add_shop_pick(pg, cat):
    pg.evaluate("() => { document.getElementById('v393BranchAdd').click(); }"); pg.wait_for_timeout(650)
    pg.evaluate("(c) => { document.querySelector('#v438PickGrid [data-cat=\"'+c+'\"]').click(); }", cat)
    pg.wait_for_timeout(1500)

def click_short(pg, key):
    pg.evaluate("(k) => { var b=document.querySelector('#v438ShortBar [data-v438-short=\"'+k+'\"]'); if(b) b.click(); }", key)
    pg.wait_for_timeout(900)

SNAP_CAT = """(function(){
  var O = jb381.owner.state(); var f = O.form || {}; var sh = O.shop || {};
  var chips = Array.prototype.map.call(document.querySelectorAll('#v432CatChips .v432CatChip'), function(b){ return { t: b.textContent, on: b.classList.contains('on'), d: !!b.disabled, ad: b.getAttribute('aria-disabled') }; });
  var note = document.getElementById('v438CatLockNote');
  var sel = document.getElementById('v381OBCategory');
  var sid = jb420Ux.cat.shopId();
  var ukey = (f._draftId && !f.shopId) ? String(f._draftId) : sid;
  var subToggle = document.getElementById('v436SubToggle');
  return { name: f.name || '', cat: f.category || '', sub: f.subCategory || '', subKey: f.subCategoryKey || '', shopCat: sh.category || '', shopId: f.shopId || '', draftId: f._draftId || '',
    newFlag: f._v438New === true, locked: jb432Polish.owner.locked(), draft: jb432Polish.owner.draft(),
    chips: chips, note: note ? { hidden: note.hidden, t: note.textContent } : null,
    sel: sel ? sel.value : '', cat420: jb420Ux.cat.get(ukey).cat, ukey: ukey,
    flags: { m: jb426Massage.isMassage(), r: jb428Rest.isRestaurant(), h: jb429Hotel.isHotel(), t: jb430Tour.isTour() },
    subCur: (document.getElementById('v436SubCur') || {}).textContent || '',
    tabs: Array.prototype.map.call(document.querySelectorAll('#v393OwnerTabs .v381Tab'), function(b){ return b.textContent; }),
    modalOpen: !document.getElementById('v381OwnerModal').hidden, tab: O.tab || '',
    toastTxt: (document.getElementById('v397Toast') || {}).textContent || '' };
})()"""

SNAP_SEC = """(function(){
  var b = document.getElementById('v381OwnerBody');
  var bar = document.getElementById('v438ShortBar');
  var rec = document.getElementById('v381RecFillBtn');
  var emp = b.querySelector('.v381Empty');
  var desc = document.getElementById('v398SecDesc');
  var item = b.querySelector('.v381ItemName');
  var dur = b.querySelector('.v381ItemDur');
  var durLb = dur ? (dur.closest('label') ? dur.closest('label').querySelector('span') : null) : null;
  var O = jb381.owner.state(); var f = O.form || {};
  var secs = f.sections || [];
  return { plat: window.jb438Front ? jb438Front.platform() : '',
    bar: bar ? { plat: bar.getAttribute('data-plat'), btns: Array.prototype.map.call(bar.querySelectorAll('.v438ShortBtn'), function(x){ return x.textContent; }), keys: Array.prototype.map.call(bar.querySelectorAll('.v438ShortBtn'), function(x){ return x.getAttribute('data-v438-short'); }) } : null,
    barFirst: !!(b.firstElementChild && b.firstElementChild.id === 'v438ShortBar'),
    newSecPh: (document.getElementById('v381NewSecName') || {}).placeholder || '',
    descPh: desc ? desc.placeholder : '', itemPh: item ? item.placeholder : '', durLab: durLb ? durLb.textContent : '',
    emptyTxt: emp ? emp.textContent : '', recTxt: rec ? rec.textContent : '',
    secN: secs.length, secNames: secs.map(function(x){ return x.name; }), secItems: secs.map(function(x){ return (x.items || []).map(function(i){ return i.name; }); }),
    hasToast: !!document.getElementById('toast') };
})()"""

CLIP_JS = """(function(){
  var sheet = document.querySelector('#v381OwnerModal .v381Sheet'); if (!sheet) return { ok: false };
  var sr = sheet.getBoundingClientRect();
  function fit(e) { if (!e) return null; var r = e.getBoundingClientRect(); return { l: Math.round(r.left), r: Math.round(r.right), fit: r.left >= sr.left - 1 && r.right <= sr.right + 1, sw: e.scrollWidth, cw: e.clientWidth, nowrap: getComputedStyle(e).whiteSpace }; }
  var del = document.querySelector('#v381OwnerBody [data-v381-act="ownerSecDel"]');
  return { ok: true, docOver: document.documentElement.scrollWidth - window.innerWidth, sheetOver: sheet.scrollWidth - sheet.clientWidth,
    sheetL: Math.round(sr.left), sheetR: Math.round(sr.right),
    addBtn: fit(document.getElementById('v381SecAddBtn')), delBtn: fit(del), cnt: fit(document.getElementById('v398SecPhotoCnt')),
    newSec: fit(document.getElementById('v381NewSecName')), editor: fit(document.querySelector('#v381OwnerBody .v381SecEditor')) };
})()"""

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  ① 390×844 — 잠금 · 세부 변경 · 새로 쓰기 해제
    # ========================================================================
    print('\n[① 390×844 — 저장된 가게 대분류 잠금 + 세부 업종 변경 + [새로 쓰기] 잠금 해제]')
    ctx, pg, errs, cerrs = boot(br, 390, 844, owner=True)
    open_owner(pg, 'shp_my')
    s0 = J(pg, SNAP_CAT)
    check('①-1 저장된 기존 가게 — 대분류 잠금: 선택 「마사지·스파」만 on·활성 · 나머지 3칩 disabled(true·aria-disabled) · 안내 1줄 「업종을 바꾸려면 위 [새로 쓰기]를 눌러 주세요」 표시',
          s0['locked'] is True and s0['draft'] is False and s0['newFlag'] is False
          and [c['t'] + ('*' if c['on'] else '') + ('(d)' if c['d'] else '') for c in s0['chips']] == ['마사지·스파*', '식당·카페(d)', '호텔·숙박(d)', '투어·액티비티(d)']
          and all(c['ad'] == 'true' for c in s0['chips'] if not c['on'])
          and s0['note'] and s0['note']['hidden'] is False and s0['note']['t'] == '업종을 바꾸려면 위 [새로 쓰기]를 눌러 주세요', s0)
    pg.evaluate("() => { var w=document.getElementById('v436CatWrap'); if (w && w.scrollIntoView) w.scrollIntoView({block:'center'}); }"); pg.wait_for_timeout(300)
    shot(pg, 'v438_01_owner_lock_390.png')
    # 잠금 중 대분류 변경 차단 (실제 클릭 + API 직접 호출 둘 다)
    pg.evaluate("() => { document.querySelector('#v432CatChips [data-v432-cat=\"food\"]').click(); }"); pg.wait_for_timeout(500)
    s0b = J(pg, SNAP_CAT)
    pg.evaluate("() => { try { jb432Polish.owner.cat('hotel'); } catch(e){} }"); pg.wait_for_timeout(500)
    s0c = J(pg, SNAP_CAT)
    check('①-2 잠금 중 대분류 변경 차단 — 식당·카페 칩 클릭(disabled) → 그대로 마사지·스파 · pickCat432 직접 호출도 차단 + 안내 토스트 · sel/form/U420 불변',
          s0b['cat'] == 'massage' and s0b['sel'] == 'massage' and s0b['cat420'] == 'massage'
          and s0c['cat'] == 'massage' and s0c['sel'] == 'massage' and s0c['cat420'] == 'massage'
          and '새로 쓰기' in s0c['toastTxt'], [s0b['cat'], s0c['cat'], s0c['toastTxt']])
    # 세부 업종 변경은 허용
    pg.evaluate("() => { document.getElementById('v436SubToggle').click(); }"); pg.wait_for_timeout(450)
    pg.evaluate("() => { document.querySelector('#v436SubList [data-v436-sub=\"thai\"]').click(); }"); pg.wait_for_timeout(800)
    s0d = J(pg, SNAP_CAT)
    check('①-3 잠금 상태에서도 세부 업종 변경 가능 — 「타이 마사지」 선택 → subCur·form subCategory 갱신 · 대분류는 마사지·스파 유지 · 잠금 유지',
          s0d['subCur'] == '타이 마사지' and s0d['sub'] == '타이 마사지' and s0d['subKey'] == 'thai' and s0d['cat'] == 'massage'
          and s0d['locked'] is True and s0d['flags'] == {'m': True, 'r': False, 'h': False, 't': False}, s0d)
    # POS 직접 입력 품목 이름 — 마사지
    pg.evaluate("() => { try{ jb417Ux.posShow(true); jb417Ux.pos.setCat('__manual'); }catch(e){} }"); pg.wait_for_timeout(900)
    posm = J(pg, "({ man: (document.getElementById('v419ManualName')||{}).placeholder||'', has: !!document.getElementById('v419ManualName'), plat: jb438Front.platformPos() })")
    pg.evaluate("() => { try{ jb417Ux.posShow(false); }catch(e){} }"); pg.wait_for_timeout(400)
    check('①-4 간편 POS 직접 입력 품목 이름 — 마사지 가게 「코스 이름 (예: 추가 마사지)」 (v426 용어 치환 포함)',
          posm['has'] and posm['plat'] == 'massage' and posm['man'] == '코스 이름 (예: 추가 마사지)', posm)

    # 새로 쓰기 → 잠금 해제 → 식당·카페 변경
    pg.evaluate("() => { document.getElementById('v437OwnerFreshBtn').click(); }"); pg.wait_for_timeout(1200)
    s1 = J(pg, SNAP_CAT)
    check('①-5 [새로 쓰기] → 미저장 초안 잠금 해제 — newFlag true · locked false · 안내 숨김 · 4칩 모두 활성 · 빈 초안(massage)',
          s1['newFlag'] is True and s1['draft'] is True and s1['locked'] is False and s1['note']['hidden'] is True
          and all(not c['d'] for c in s1['chips']) and s1['cat'] == 'massage', s1)
    pg.evaluate("() => { document.querySelector('#v432CatChips [data-v432-cat=\"food\"]').click(); }"); pg.wait_for_timeout(1300)
    s1b = J(pg, SNAP_CAT)
    check('①-6 해제 후 대분류 변경 — 「식당·카페」 클릭 → sel/form/shop/U420 food · 플랫폼 식당만 true · 탭 「2. 섹션·품목」 · 잠금은 저장 전까지 해제 유지',
          s1b['cat'] == 'food' and s1b['sel'] == 'food' and s1b['shopCat'] == 'food' and s1b['cat420'] == 'food'
          and s1b['flags'] == {'m': False, 'r': True, 'h': False, 't': False} and s1b['tabs'] == ['1. 기본 정보', '2. 섹션·품목', '3. 시간표']
          and s1b['locked'] is False and s1b['newFlag'] is True, s1b)

    # ========================================================================
    #  ② 식당·카페 — 2. 섹션·품목 전환 + 바로가기 3종
    # ========================================================================
    print('\n[② 식당·카페 — 2. 섹션·품목 업종 전환 · 바로가기 3종 실제 패널 · 추천 예시]')
    tab(pg, 'sections')
    sec = J(pg, SNAP_SEC)
    check('②-1 식당 2. 섹션·품목 — 맨 위 바로가기 바 [테이블 맵·주방 보드·테이블 QR](hall/kitchen/qr) · 새 섹션 이름 (예: 메인 메뉴) · 빈 화면 안내/버튼 「메인 메뉴 · 사이드 · 음료·디저트」',
          sec['bar'] is not None and sec['bar']['plat'] == 'food' and sec['bar']['btns'] == ['테이블 맵', '주방 보드', '테이블 QR']
          and sec['bar']['keys'] == ['hall', 'kitchen', 'qr'] and sec['barFirst']
          and sec['newSecPh'] == '새 섹션 이름 (예: 메인 메뉴)'
          and '메인 메뉴 · 사이드 · 음료·디저트' in sec['emptyTxt'] and '마사지' not in sec['emptyTxt']
          and sec['recTxt'] == '추천 섹션 1탭 채우기 (메인 메뉴 · 사이드 · 음료·디저트)', sec)
    pg.evaluate("() => { document.getElementById('v381RecFillBtn').click(); }"); pg.wait_for_timeout(1000)
    sec2 = J(pg, SNAP_SEC)
    check('②-2 식당 추천 섹션 1탭 채우기 — 실제 생성 3종 [메인 메뉴 · 사이드 · 음료·디저트] + 품목(팟타이 등) · 섹션 한줄 설명/품목명/소요 시간 라벨 예시 교체',
          sec2['secN'] == 3 and sec2['secNames'] == ['메인 메뉴', '사이드', '음료·디저트']
          and sec2['secItems'][0][:3] == ['팟타이', '팟씨유', '그린 커리'] and '스프링롤' in sec2['secItems'][1]
          and sec2['descPh'] == '예: 시그니처 팟타이 · 맵기 선택 가능' and sec2['itemPh'] == '예: 팟타이' and sec2['durLab'] == '조리·대기(분, 선택)', sec2)
    shot(pg, 'v438_02_food_sections_390.png')
    # 잘림 390 — 섹션 있는 화면
    clip390 = J(pg, CLIP_JS)
    check('②-3 390px 오른쪽 잘림 0 — [+ 섹션 추가] · [이 섹션 삭제] · 사진 카운트 0/10 · 새 섹션 입력칸 모두 시트 안 · 문서/시트 가로 넘침 0',
          clip390.get('ok') and clip390['docOver'] <= 0 and clip390['sheetOver'] <= 0
          and all(clip390[k] and clip390[k]['fit'] for k in ['addBtn', 'delBtn', 'cnt', 'newSec', 'editor'])
          and clip390['addBtn']['sw'] == clip390['addBtn']['cw'] and clip390['cnt']['sw'] == clip390['cnt']['cw'], clip390)
    # 바로가기 → 실제 패널
    click_short(pg, 'hall')
    r_hall = J(pg, "({ open: !!(document.getElementById('v428Rest') && !document.getElementById('v428Rest').hidden), tab: jb428Rest.tab(), ownerHidden: document.getElementById('v381OwnerModal').hidden })")
    check('②-4 [테이블 맵] 클릭 → #v428Rest 실제 열림(hall) · 오너 모달은 닫힘',
          r_hall['open'] and r_hall['tab'] == 'hall' and r_hall['ownerHidden'] is True, r_hall)
    pg.evaluate("() => { try{ jb428Rest.close(); }catch(e){} }"); pg.wait_for_timeout(500)
    resume_owner(pg); tab(pg, 'sections')
    click_short(pg, 'kitchen')
    r_kit = J(pg, "({ open: !!(document.getElementById('v428Rest') && !document.getElementById('v428Rest').hidden), tab: jb428Rest.tab() })")
    check('②-5 [주방 보드] 클릭 → #v428Rest kitchen 탭 열림', r_kit['open'] and r_kit['tab'] == 'kitchen', r_kit)
    pg.evaluate("() => { try{ jb428Rest.close(); }catch(e){} }"); pg.wait_for_timeout(500)
    resume_owner(pg); tab(pg, 'sections')
    click_short(pg, 'qr')
    r_qr = J(pg, "({ open: !!(document.getElementById('v428Rest') && !document.getElementById('v428Rest').hidden), tab: jb428Rest.tab(), txt: String((document.getElementById('v428Rest')||{}).innerText||'').slice(0,80) })")
    check('②-6 [테이블 QR] 클릭 → #v428Rest qr 탭 열림', r_qr['open'] and r_qr['tab'] == 'qr', r_qr)
    pg.evaluate("() => { try{ jb428Rest.close(); }catch(e){} }"); pg.wait_for_timeout(500)

    # ========================================================================
    #  ③ [+ 가게 추가] 4대 플랫폼 우선 선택 → 호텔·숙박
    # ========================================================================
    print('\n[③ [+ 가게 추가] 4대 플랫폼 우선 선택 화면 → 호텔·숙박 · 기본 정보 저장 → 2. 섹션·품목 자동 이동]')
    open_owner(pg)
    pg.evaluate("() => { document.getElementById('v393BranchAdd').click(); }"); pg.wait_for_timeout(700)
    addm = J(pg, """(function(){ var m=document.getElementById('v393AddShopModal'); var g=document.getElementById('v438PickGrid');
      var cards = g ? Array.prototype.map.call(g.querySelectorAll('.v438PickCard'), function(b){ var r=b.getBoundingClientRect(); return { cat:b.getAttribute('data-cat'), t:b.textContent, l:Math.round(r.left), top:Math.round(r.top), w:Math.round(r.width) }; }) : [];
      return { open: !!(m && !m.hidden), cards: cards, oldName: !!document.getElementById('v393NewShopName'), grid: !!g }; })()""")
    cards = addm['cards']
    two_by_two = (len(cards) == 4 and abs(cards[0]['top'] - cards[1]['top']) <= 2 and abs(cards[2]['top'] - cards[3]['top']) <= 2
                  and cards[2]['top'] > cards[0]['top'] + 20 and abs(cards[0]['l'] - cards[2]['l']) <= 2 and abs(cards[1]['l'] - cards[3]['l']) <= 2)
    check('③-1 [+ 가게 추가] 클릭 → 4대 플랫폼 우선 선택 화면 — 2×2 카드(마사지·스파 / 식당·카페 / 호텔·숙박 / 투어·액티비티) + 한 줄 특징 · 옛 이름 입력칸 없음',
          addm['open'] and addm['grid'] and addm['oldName'] is False and two_by_two
          and [c['cat'] for c in cards] == ['massage', 'food', 'hotel', 'tour']
          and all(k in cards[0]['t'] for k in ['마사지·스파', '룸·코스 설정']) and all(k in cards[1]['t'] for k in ['식당·카페', '테이블 맵 · 주방 보드 · 테이블 QR'])
          and all(k in cards[2]['t'] for k in ['호텔·숙박', '객실 보드 · 주간 달력 · 체크인 QR']) and all(k in cards[3]['t'] for k in ['투어·액티비티', '회차·정원 · 픽업 배차 · 바우처 QR']), addm)
    shot(pg, 'v438_03_addshop_pick_390.png')
    pg.evaluate("() => { document.querySelector('#v438PickGrid [data-cat=\"hotel\"]').click(); }"); pg.wait_for_timeout(1600)
    sH = J(pg, SNAP_CAT)
    check('③-2 [호텔·숙박] 카드 선택 순간 — 새 초안(이름 N번 가게 · shopId 없음 · _v438New) · category/sub 식당→호텔 · sel/form/shop/U420 hotel · 플래그 hotel 만 true · 잠금 해제 · 탭 2. 섹션·품목 라벨',
          sH['modalOpen'] and sH['newFlag'] is True and sH['shopId'] == '' and sH['name'].endswith('번 가게')
          and sH['cat'] == 'hotel' and sH['sub'] == '호텔·숙박' and sH['sel'] == 'hotel' and sH['shopCat'] == 'hotel' and sH['cat420'] == 'hotel'
          and sH['flags'] == {'m': False, 'r': False, 'h': True, 't': False} and sH['locked'] is False
          and sH['tabs'] == ['1. 기본 정보', '2. 섹션·품목', '3. 객실·요금 달력'], sH)
    tab(pg, 'sections')
    secH = J(pg, SNAP_SEC)
    check('③-3 호텔 2. 섹션·품목 — 바로가기 [객실 보드·주간 달력·체크인 QR] · 새 섹션 이름 (예: 디럭스 객실) · 빈 화면/버튼 「디럭스 · 스위트 · 조식·옵션」',
          secH['bar'] is not None and secH['bar']['btns'] == ['객실 보드', '주간 달력', '체크인 QR'] and secH['bar']['keys'] == ['rooms', 'cal', 'qr']
          and secH['newSecPh'] == '새 섹션 이름 (예: 디럭스 객실)'
          and '디럭스 · 스위트 · 조식·옵션' in secH['emptyTxt'] and secH['recTxt'] == '추천 섹션 1탭 채우기 (디럭스 · 스위트 · 조식·옵션)', secH)
    pg.evaluate("() => { document.getElementById('v381RecFillBtn').click(); }"); pg.wait_for_timeout(1000)
    secH2 = J(pg, SNAP_SEC)
    check('③-4 호텔 추천 섹션 1탭 채우기 — 생성 3종 [디럭스 · 스위트 · 조식·옵션] · 품목 [디럭스 트윈 / 풀빌라 스위트 / 조식 뷔페·레이트 체크아웃] · 예시 「예: 오션뷰 · 조식 포함」「예: 디럭스 트윈」',
          secH2['secN'] == 3 and secH2['secNames'] == ['디럭스', '스위트', '조식·옵션']
          and secH2['secItems'][0][:2] == ['디럭스 트윈', '디럭스 더블'] and secH2['secItems'][1] == ['풀빌라 스위트'] and '레이트 체크아웃' in secH2['secItems'][2]
          and secH2['descPh'] == '예: 오션뷰 · 조식 포함' and secH2['itemPh'] == '예: 디럭스 트윈', secH2)
    for key, tabname in [('rooms', 'rooms'), ('cal', 'cal'), ('qr', 'qr')]:
        click_short(pg, key)
        rr = J(pg, "({ open: !!(document.getElementById('v429Hotel') && !document.getElementById('v429Hotel').hidden), tab: jb429Hotel.tab() })")
        check('③-5 [%s] 클릭 → #v429Hotel %s 탭 열림' % ({'rooms': '객실 보드', 'cal': '주간 달력', 'qr': '체크인 QR'}[key], tabname), rr['open'] and rr['tab'] == tabname, rr)
        pg.evaluate("() => { try{ jb429Hotel.close(); }catch(e){} }"); pg.wait_for_timeout(500)
        if key != 'qr': resume_owner(pg); tab(pg, 'sections')
    # 기본 정보 저장 → 2. 섹션·품목 자동 이동
    resume_owner(pg); tab(pg, 'basic')
    pg.evaluate("() => { var n=document.getElementById('v381OBName'); if(n){ n.value='3번 호텔 가게'; n.dispatchEvent(new Event('input',{bubbles:true})); } }")
    pg.evaluate("() => { window.__MOCK.reqs=[]; document.getElementById('v381OBBasicSave').click(); }"); pg.wait_for_timeout(2200)
    svH = J(pg, """(function(){ var O=jb381.owner.state(); var m=document.getElementById('v381OwnerModal'); var sh=m?m.querySelector('.v381Sheet'):null;
      return { tab: O.tab, shopId: O.form.shopId, name: O.form.name, locked: jb432Polish.owner.locked(), note: jb432Polish.owner.draft(),
        savedFlag: !!window.__v438SavedToSections, scroll: m?m.scrollTop:null, sheetScroll: sh?sh.scrollTop:null,
        tabOn: (document.querySelector('#v393OwnerTabs .v381Tab.on')||{}).textContent || '', bodyTab: (document.getElementById('v381OwnerBody')||{}).getAttribute ? document.getElementById('v381OwnerBody').getAttribute('data-tab') : '' }; })()""")
    check('③-6 1. 기본 정보 저장 성공 → 2. 섹션·품목 자동 전환 + 맨 위 스크롤 · 저장 후 대분류 잠금 · 새 shopId 발급 · _v438New 해제',
          svH['tab'] == 'sections' and svH['savedFlag'] is True and svH['tabOn'] == '2. 섹션·품목' and svH['bodyTab'] == 'sections'
          and svH['shopId'] != '' and svH['name'] == '3번 호텔 가게' and svH['locked'] is True and svH['note'] is False
          and svH['scroll'] == 0 and svH['sheetScroll'] == 0, svH)
    # POS 직접 입력 품목 이름 — 호텔
    pg.evaluate("() => { try{ jb417Ux.posShow(true); jb417Ux.pos.setCat('__manual'); }catch(e){} }"); pg.wait_for_timeout(900)
    posh = J(pg, "({ man: (document.getElementById('v419ManualName')||{}).placeholder||'', has: !!document.getElementById('v419ManualName'), plat: jb438Front.platformPos() })")
    pg.evaluate("() => { try{ jb417Ux.posShow(false); }catch(e){} }"); pg.wait_for_timeout(400)
    check('③-7 간편 POS 직접 입력 품목 이름 — 호텔 가게 「품목 이름 (예: 레이트 체크아웃)」', posh['has'] and posh['plat'] == 'hotel' and posh['man'] == '품목 이름 (예: 레이트 체크아웃)', posh)

    # ========================================================================
    #  ④ 식당·카페 새 가게 + 투어·액티비티
    # ========================================================================
    print('\n[④ 식당·카페 · 투어·액티비티 새 가게 — 섹션·바로가기·추천·POS·저장]')
    add_shop_pick(pg, 'food')
    tab(pg, 'sections')
    secF = J(pg, SNAP_SEC)
    check('④-1 식당 새 가게 2. 섹션·품목 — 바로가기 [테이블 맵·주방 보드·테이블 QR] · 예시 메인 메뉴 · 추천 라벨 「메인 메뉴 · 사이드 · 음료·디저트」',
          secF['bar'] is not None and secF['bar']['plat'] == 'food' and secF['bar']['btns'] == ['테이블 맵', '주방 보드', '테이블 QR']
          and secF['newSecPh'] == '새 섹션 이름 (예: 메인 메뉴)' and '메인 메뉴 · 사이드 · 음료·디저트' in secF['recTxt'], secF)
    tab(pg, 'basic')
    pg.evaluate("() => { var n=document.getElementById('v381OBName'); if(n){ n.value='1번 식당 가게'; n.dispatchEvent(new Event('input',{bubbles:true})); } }")
    pg.evaluate("() => { document.getElementById('v381OBBasicSave').click(); }"); pg.wait_for_timeout(2200)
    svF = J(pg, "({ tab: jb381.owner.state().tab, shopId: jb381.owner.state().form.shopId, locked: jb432Polish.owner.locked(), saved: !!window.__v438SavedToSections })")
    pg.evaluate("() => { try{ jb417Ux.posShow(true); jb417Ux.pos.setCat('__manual'); }catch(e){} }"); pg.wait_for_timeout(900)
    posf = J(pg, "({ man: (document.getElementById('v419ManualName')||{}).placeholder||'', plat: jb438Front.platformPos() })")
    pg.evaluate("() => { try{ jb417Ux.posShow(false); }catch(e){} }"); pg.wait_for_timeout(400)
    check('④-2 식당 저장 → 2. 섹션·품목 자동 이동 · POS 직접 입력 「품목 이름 (예: 음료 추가)」 · 저장 후 잠금',
          svF['tab'] == 'sections' and svF['shopId'] != '' and svF['locked'] is True and svF['saved'] is True
          and posf['plat'] == 'food' and posf['man'] == '품목 이름 (예: 음료 추가)', [svF, posf])
    pg.evaluate("() => { document.getElementById('v381RecFillBtn').click(); }"); pg.wait_for_timeout(1000)
    secF2 = J(pg, SNAP_SEC)
    check('④-3 저장된 식당 가게에서 추천 섹션 채우기 — 3종 [메인 메뉴 · 사이드 · 음료·디저트] · 품목 팟타이·스프링롤·아이스 타이티',
          secF2['secNames'] == ['메인 메뉴', '사이드', '음료·디저트'] and '팟타이' in secF2['secItems'][0] and '스프링롤' in secF2['secItems'][1]
          and '아이스 타이티' in secF2['secItems'][2], secF2)

    add_shop_pick(pg, 'tour')
    tab(pg, 'sections')
    secT = J(pg, SNAP_SEC)
    check('④-4 투어·액티비티 새 가게 — 바로가기 [회차·정원·픽업 배차·바우처 QR] · 새 섹션 이름 (예: 데이 투어) · 빈 화면/버튼 「데이 투어 · 액티비티 · 픽업」',
          secT['bar'] is not None and secT['bar']['btns'] == ['회차·정원', '픽업 배차', '바우처 QR'] and secT['bar']['keys'] == ['board', 'pickup', 'qr']
          and secT['newSecPh'] == '새 섹션 이름 (예: 데이 투어)' and '데이 투어 · 액티비티 · 픽업' in secT['emptyTxt']
          and secT['recTxt'] == '추천 섹션 1탭 채우기 (데이 투어 · 액티비티 · 픽업)', secT)
    pg.evaluate("() => { document.getElementById('v381RecFillBtn').click(); }"); pg.wait_for_timeout(1000)
    secT2 = J(pg, SNAP_SEC)
    check('④-5 투어 추천 섹션 1탭 채우기 — 생성 3종 [데이 투어 · 액티비티 · 픽업] · 품목 산호섬 투어 · 예시 「예: 호텔 픽업 · 가이드 포함」「예: 산호섬 투어」',
          secT2['secN'] == 3 and secT2['secNames'] == ['데이 투어', '액티비티', '픽업']
          and secT2['secItems'][0][:1] == ['산호섬 투어'] and secT2['descPh'] == '예: 호텔 픽업 · 가이드 포함' and secT2['itemPh'] == '예: 산호섬 투어', secT2)
    for key, tabname in [('board', 'board'), ('pickup', 'pickup'), ('qr', 'qr')]:
        click_short(pg, key)
        rt = J(pg, "({ open: !!(document.getElementById('v430Hotel') && !document.getElementById('v430Hotel').hidden), tab: jb430Tour.tab() })")
        check('④-6 [%s] 클릭 → #v430Hotel %s 탭 열림' % ({'board': '회차·정원', 'pickup': '픽업 배차', 'qr': '바우처 QR'}[key], tabname), rt['open'] and rt['tab'] == tabname, rt)
        pg.evaluate("() => { try{ jb430Tour.close(); }catch(e){} }"); pg.wait_for_timeout(500)
        if key != 'qr': resume_owner(pg); tab(pg, 'sections')
    resume_owner(pg); tab(pg, 'basic')
    pg.evaluate("() => { var n=document.getElementById('v381OBName'); if(n){ n.value='2번 투어 가게'; n.dispatchEvent(new Event('input',{bubbles:true})); } }")
    pg.evaluate("() => { document.getElementById('v381OBBasicSave').click(); }"); pg.wait_for_timeout(2200)
    svT = J(pg, "({ tab: jb381.owner.state().tab, shopId: jb381.owner.state().form.shopId, locked: jb432Polish.owner.locked(), saved: !!window.__v438SavedToSections })")
    pg.evaluate("() => { try{ jb417Ux.posShow(true); jb417Ux.pos.setCat('__manual'); }catch(e){} }"); pg.wait_for_timeout(900)
    post = J(pg, "({ man: (document.getElementById('v419ManualName')||{}).placeholder||'', plat: jb438Front.platformPos() })")
    pg.evaluate("() => { try{ jb417Ux.posShow(false); }catch(e){} }"); pg.wait_for_timeout(400)
    check('④-7 투어 저장 → 2. 섹션·품목 자동 이동 · POS 직접 입력 「품목 이름 (예: 픽업 추가)」 · 저장 후 잠금',
          svT['tab'] == 'sections' and svT['shopId'] != '' and svT['locked'] is True and svT['saved'] is True
          and post['plat'] == 'tour' and post['man'] == '품목 이름 (예: 픽업 추가)', [svT, post])

    # ========================================================================
    #  ⑤ 마사지 초안 [룸·코스 설정] → 간편 POS 코스 관리
    # ========================================================================
    print('\n[⑤ 마사지·스파 새 가게 — [룸·코스 설정] → 간편 POS 코스 관리 · 마사지 예시 유지]')
    add_shop_pick(pg, 'massage')
    sM = J(pg, SNAP_CAT)
    tab(pg, 'sections')
    secM = J(pg, SNAP_SEC)
    check('⑤-1 마사지·스파 새 가게 — 바로가기 [룸·코스 설정] 1개 · 새 섹션 이름/추천 라벨은 기존 마사지 예시 유지(마사지 · 스파 · 네일)',
          sM['cat'] == 'massage' and sM['tabs'] == ['1. 기본 정보', '2. 룸·코스', '3. 시간표']
          and secM['bar'] is not None and secM['bar']['plat'] == 'massage' and secM['bar']['btns'] == ['룸·코스 설정']
          and '마사지' in secM['newSecPh'] and '마사지 · 스파 · 네일' in secM['recTxt'], [sM['tabs'], secM])
    click_short(pg, 'course')
    rm = J(pg, """(function(){ var p=document.getElementById('v417Pos'); return { posOpen: !!(p && !p.hidden), cat: jb417Ux.pos.catCur(), tab: jb417Ux.pos.tab(), ownerHidden: document.getElementById('v381OwnerModal').hidden,
      menuOn: (function(){ var b=document.getElementById('v421CatMenu'); return b? b.className : ''; })(), posTxt: p ? String(p.innerText||'').slice(0,120) : '' }; })()""")
    check('⑤-2 [룸·코스 설정] 클릭 → 오너 모달 닫고 간편 POS 열림 · 코스 관리(__menu) 탭 활성 · v426 마사지 용어(코스 관리) 적용',
          rm['posOpen'] and rm['ownerHidden'] and rm['cat'] == '__menu' and 'on' in rm['menuOn'] and ('코스' in rm['posTxt']), rm)
    pg.evaluate("() => { try{ jb417Ux.posShow(false); }catch(e){} }"); pg.wait_for_timeout(400)

    check('⑤-3 ①~⑤ 콘솔 에러 0 · pageerror 0', len(errs) == 0 and len(cerrs) == 0, [errs[:2], cerrs[:2]])
    ctx.close()

    # ========================================================================
    #  ⑥ 1280×900 — 제휴 할인권 정리 · 잘림 0 · 잠금 · 캡처
    # ========================================================================
    print('\n[⑥ 1280×900 태블릿 가로 — 제휴 할인권 정리 · 오른쪽 잘림 0 · 카테고리 잠금]')
    ctx2, pg2, errs2, cerrs2 = boot(br, 1280, 900, owner=True)
    open_owner(pg2, 'shp_my')
    lk2 = J(pg2, SNAP_CAT)
    check('⑥-1 1280 저장된 가게 — 대분류 칩 잠금 동일(선택 1개 강조 · 나머지 3칩 disabled · 안내 1줄)',
          lk2['locked'] is True and [c['t'] + ('*' if c['on'] else '') + ('(d)' if c['d'] else '') for c in lk2['chips']] == ['마사지·스파*', '식당·카페(d)', '호텔·숙박(d)', '투어·액티비티(d)']
          and lk2['note']['hidden'] is False, lk2)
    disc = J(pg2, """(function(){
      var fld=document.getElementById('v394PromoFld'); if(!fld) return {ok:false};
      var row=fld.querySelector('.v394PctRow'); var cs=row?getComputedStyle(row):null;
      var sel=document.getElementById('v381OBPromoPct');
      var rows=Array.prototype.slice.call(fld.querySelectorAll('.v420TierRow'));
      var detail=rows.map(function(tr){
        var lb=tr.querySelector('label'); var inp=tr.querySelector('input[type=number]'); var pc=tr.querySelector('span:last-child');
        var lr=lb?lb.getBoundingClientRect():null; var ir=inp?inp.getBoundingClientRect():null;
        var trr=tr.getBoundingClientRect();
        return { label: lb?lb.textContent:'' , lr: lr?Math.round(lr.left):null, labRight: lr?Math.round(lr.right):null, inpLeft: ir?Math.round(ir.left):null, inpRight: ir?Math.round(ir.right):null, gap: (lr&&ir)?Math.round(ir.left-lr.right):null, rowLeft: Math.round(trr.left), rowRight: Math.round(trr.right), jc: getComputedStyle(tr).justifyContent };
      });
      var tb=document.getElementById('v420TierBox');
      return { ok:true, pctRow: row?true:false, pctDisp: cs?cs.display:null, pctVis: row? (row.getBoundingClientRect().height>0 && cs.display!=='none') : false,
        selVal: sel?sel.value:null, selHidden: sel? sel.closest('.v394PctRow') && getComputedStyle(sel.closest('.v394PctRow')).display==='none' : null,
        tierRows: rows.length, detail: detail, tierInFld: !!(tb && fld.contains(tb)) }; })()""")
    gaps_ok = disc.get('ok') and disc['tierRows'] == 3 and all((d['gap'] is not None and 4 <= d['gap'] <= 16) for d in disc['detail'])
    check('⑥-2 제휴 할인권 — 옛 단일 「할인율 (%)」 드롭다운 행 숨김(display none · 저장값 select 호환 유지) · 등급별 3줄(일반·PRO·프리미엄) 라벨 바로 옆 12px 밀착(가로 벌어짐 0)',
          disc.get('ok') and disc['pctRow'] and disc['pctDisp'] == 'none' and disc['pctVis'] is False and disc['selVal'] is not None
          and disc['tierInFld'] and gaps_ok
          and all(d['jc'] in ('flex-start', 'start', 'flow-start', 'normal') for d in disc['detail']) and all(d['lr'] == d['rowLeft'] for d in disc['detail'])
          and [('일반' in d['label'], 'PRO' in d['label'], '프리미엄' in d['label']) for d in disc['detail']] == [(True, False, False), (False, True, False), (False, False, True)], disc)
    pg2.evaluate("() => { var f=document.getElementById('v394PromoFld'); if (f && f.scrollIntoView) f.scrollIntoView({block:'center'}); }"); pg2.wait_for_timeout(350)
    shot(pg2, 'v438_04_discount_1280.png')
    tab(pg2, 'sections')
    clip1280 = J(pg2, CLIP_JS)
    check('⑥-3 1280px 오른쪽 잘림 0 — [+ 섹션 추가] · [이 섹션 삭제] · 사진 카운트 0/10 · 입력칸 모두 시트 안 · 스크롤 넘침 0',
          clip1280.get('ok') and clip1280['docOver'] <= 0 and clip1280['sheetOver'] <= 0
          and all(clip1280[k] and clip1280[k]['fit'] for k in ['addBtn', 'delBtn', 'cnt', 'newSec', 'editor']), clip1280)
    check('⑥-4 1280 콘솔 에러 0 · pageerror 0', len(errs2) == 0 and len(cerrs2) == 0, [errs2[:2], cerrs2[:2]])
    ctx2.close()

    # ========================================================================
    #  ⑦ P0 — 1호점(마사지) · 2호점(마사지) · 새 3호점(식당) 저장/재조회 후
    #      순서·이름·메뉴·카테고리·간편 POS·테마 색 교차 섞임 0
    # ========================================================================
    print('\n[⑦ P0 — 1호점·3호점 뒤바뀜(배열 순서·인덱스 키) 원인 수정 검증 + 지점 테마 색 shopId 고정]')
    ctx3, pg3, errs3, cerrs3 = boot(br, 390, 844, owner=True)
    # 1호점(shp_my, 마사지) · 2호점(shp_multi, 마사지) 만 남긴다
    pg3.evaluate("""() => { var st=window.__MOCK; st.ownerShops=['shp_my','shp_multi']; st.shops['shp_my'].createdAt=1700000001000; st.shops['shp_multi'].createdAt=1700000002000;
      try { localStorage.removeItem('jb438_shop_order_v1'); localStorage.removeItem('jb423_shop_mgmt_v1'); } catch(e){} }""")
    pg3.evaluate("() => { try { if (jb389OwnerWin._render) jb389OwnerWin._render(); } catch(e){} }")
    open_owner(pg3, 'shp_my')
    o0 = J(pg3, "({ order: (jb381.owner.state().shops||[]).map(function(s){return String(s.shopId||s._draftId);}), names: (jb381.owner.state().shops||[]).map(function(s){return s.name;}) })")
    check('⑦-1 초기 고정 순서 — 1호점(shp_my · 방콕 지겹소 · 마사지) · 2호점(shp_multi · 멀티 지점 스파 · 마사지)',
          o0['order'] == ['shp_my', 'shp_multi'] and o0['names'] == ['방콕 지겹소', '멀티 지점 스파'], o0)
    # 지점 색 지정 — shopId 키로 저장되는지
    pg3.evaluate("() => { try { jb423Ux.shopMgmt.pickColor('shp_my', '4'); } catch(e){} }"); pg3.wait_for_timeout(400)
    mg0 = J(pg3, "({ store: JSON.parse(localStorage.getItem('jb423_shop_mgmt_v1')||'{}'), hex: (getComputedStyle(document.documentElement).getPropertyValue('--v427Theme')||'').trim() })")
    # 3호점(식당) 추가 → 추천 예시 채우고 저장
    add_shop_pick(pg3, 'food')
    tab(pg3, 'sections')
    pg3.evaluate("() => { document.getElementById('v381RecFillBtn').click(); }"); pg3.wait_for_timeout(1000)
    tab(pg3, 'basic')
    pg3.evaluate("() => { var n=document.getElementById('v381OBName'); if(n){ n.value='쏘이 식당'; n.dispatchEvent(new Event('input',{bubbles:true})); } }")
    pg3.evaluate("() => { document.getElementById('v381OBBasicSave').click(); }"); pg3.wait_for_timeout(2400)
    sv3 = J(pg3, """(function(){ var O=jb381.owner.state(); var st=window.__MOCK; var id=O.form.shopId;
      return { tab:O.tab, newId:id, name:O.form.name, locked:jb432Polish.owner.locked(), cat:O.form.category,
        mockCat:(st.shops[id]||{}).category||'', mockItems:(((st.shops[id]||{}).sections||[])[0]||{}).items ? ((st.shops[id].sections[0].items||[]).map(function(i){return i.name;})) : [] }; })()""")
    newId = sv3['newId']
    check('⑦-2 [+ 가게 추가] 3호점(식당) 저장 — 새 shopId 발급 · 서버 저장 category=food · 섹션 메인 메뉴(팟타이) · 저장 후 잠금',
          bool(newId) and newId not in ('shp_my', 'shp_multi') and sv3['name'] == '쏘이 식당' and sv3['cat'] == 'food' and sv3['locked'] is True
          and sv3['mockCat'] == 'food' and '팟타이' in sv3['mockItems'] and sv3['tab'] == 'sections', sv3)
    # 3호점 색 지정 (shopId 키)
    pg3.evaluate("(sid) => { try { jb423Ux.shopMgmt.pickColor(sid, '3'); } catch(e){} }", newId); pg3.wait_for_timeout(400)
    mg1 = J(pg3, "JSON.parse(localStorage.getItem('jb423_shop_mgmt_v1')||'{}')")
    check('⑦-3 지점 테마 색 저장이 shopId 키 — jb423_shop_mgmt_v1 에 shp_my(4·보라)·3호점(3·초록) 키만 있고 숫자 인덱스 키(0/1/2) 없음',
          mg0['store'].get('shp_my', {}).get('color') == '4' and mg1.get(newId, {}).get('color') == '3'
          and all(not str(k).isdigit() for k in mg1.keys()), [mg0, mg1])
    # 서버가 updatedAt 최신순(역순)으로 목록을 돌려주는 상황 재현 → 재조회
    pg3.evaluate("(nid) => { var st=window.__MOCK; st.ownerShops=[nid,'shp_my','shp_multi']; st.shops[nid].updatedAt = Date.now()+99999; st.shops['shp_my'].updatedAt = Date.now()-5000; }", newId)
    open_owner(pg3, 'shp_my')
    pg3.wait_for_timeout(1600)
    o1 = J(pg3, """(function(){ var sh=(jb381.owner.state().shops||[]); return sh.map(function(s){ return { id:String(s.shopId||s._draftId||''), name:s.name||'', cat:s.category||'', items:((s.sections||[])[0]&&((s.sections[0].items)||[]).map(function(i){return i.name;}))||[] }; }); })()""")
    check('⑦-4 서버가 역순([3호점, 1호점, 2호점])으로 돌려줘도 고정 순서 유지 — [shp_my(1호점·마사지·타이 마사지 60분), shp_multi(2호점·마사지), 3호점(식당·팟타이)] · 이름·카테고리·메뉴 불변',
          len(o1) == 3 and [x['id'] for x in o1] == ['shp_my', 'shp_multi', newId]
          and o1[0]['name'] == '방콕 지겹소' and o1[0]['cat'] == 'massage' and '타이 마사지 60분' in o1[0]['items']
          and o1[1]['id'] == 'shp_multi' and o1[1]['name'] == '멀티 지점 스파'
          and o1[2]['id'] == newId and o1[2]['name'] == '쏘이 식당' and o1[2]['cat'] == 'food' and '팟타이' in o1[2]['items'], o1)
    # 오너 모달 닫고 예약 현황 창 칩 확인
    pg3.evaluate("() => { try { document.getElementById('v381OwnerModal').hidden = true; } catch(e){} try { if (jb402TabletDesktop.isSplit()) jb402TabletDesktop.exitSplit(true); } catch(e){} jb389OwnerWin.openFull(); }")
    pg3.wait_for_timeout(1400)
    chips3 = J(pg3, "Array.prototype.map.call(document.querySelectorAll('#v389ShopChips [data-v389=\"shopchip\"]'), function(b){ return { id:b.getAttribute('data-id')||'', t:(b.getAttribute('data-v427-label') || String(b.textContent||'')).replace(/\\d+$/,'').trim() }; })")
    check('⑦-5 예약 현황 지점 칩 순서·번호 — [전체, 1호점→shp_my, 2호점→shp_multi, 3호점→3호점식당] (인덱스가 아니라 shopId 고정)',
          [c['id'] for c in chips3] == ['', 'shp_my', 'shp_multi', newId] and '1호점' in chips3[1]['t'] and '2호점' in chips3[2]['t'] and '3호점' in chips3[3]['t'], chips3)
    # 3호점(식당) 선택 → 간편 POS 100% 식당 데이터만
    pg3.evaluate("(sid) => { var b=document.querySelector('#v389ShopChips [data-v389=\"shopchip\"][data-id=\"'+sid+'\"]'); if (b) b.click(); }", newId)
    pg3.wait_for_timeout(1500)
    pg3.evaluate("() => { try { jb417Ux.posShow(true); jb417Ux.pos.setCat('__menu'); } catch(e){} }"); pg3.wait_for_timeout(1100)
    pos3 = J(pg3, """(function(){ var p=document.getElementById('v417Pos'); var txt=p?String(p.innerText||''):'';
      var W=jb389OwnerWin.state(); var osh=jb438CurrentShop()||{};
      return { shopName:(document.getElementById('v417PosShop')||{}).textContent||'', txt:txt.slice(0,260), flags:{ m:jb426Massage.isMassage(), r:jb428Rest.isRestaurant(), h:jb429Hotel.isHotel(), t:jb430Tour.isTour() },
        posShopId: String((jb406Ux.currentShop()||{}).shopId||''), curId:String(jb438CurrentShopId()||''), wFilter:String(W.shopFilter||''), wShopId:String(W.shopId||''),
        oShopId:String((jb381.owner.state().shop||{}).shopId||''), cat420:jb420Ux.cat.get(jb438CurrentShopId()).cat, platform: jb438Front.platformPos(),
        hasRestBtn: !!document.getElementById('v428PosOpen'), hasMsgBtn: !!document.getElementById('v429PosOpen'), hasTourBtn: !!document.getElementById('v430PosOpen'), posAttr426: p?(p.getAttribute('data-v426-massage')||''):'' }; })()""")
    check('⑦-6 3호점(식당) 선택 → 간편 POS 제목 「쏘이 식당」 · 메뉴 「팟타이/메인 메뉴」만(타이 마사지 0) · [식당] 버튼 · isRestaurant true(마사지/호텔/투어 false) · 모든 상태가 같은 shopId(3호점)',
          pos3['shopName'] == '쏘이 식당' and ('팟타이' in pos3['txt'] or '메인 메뉴' in pos3['txt']) and '타이 마사지' not in pos3['txt'] and '아로마 마사지' not in pos3['txt']
          and pos3['flags'] == {'m': False, 'r': True, 'h': False, 't': False} and pos3['hasRestBtn'] and pos3['hasMsgBtn'] is False and pos3['hasTourBtn'] is False
          and pos3['curId'] == newId and pos3['posShopId'] == newId and pos3['wFilter'] == newId and pos3['wShopId'] == newId and pos3['oShopId'] == newId
          and pos3['cat420'] == 'food' and pos3['platform'] == 'food' and pos3['posAttr426'] == '', pos3)
    pg3.evaluate("() => { try { jb417Ux.posShow(false); } catch(e){} }"); pg3.wait_for_timeout(400)
    # 1호점(마사지) 선택 → 간편 POS 100% 마사지 데이터만
    pg3.evaluate("() => { var b=document.querySelector('#v389ShopChips [data-v389=\"shopchip\"][data-id=\"shp_my\"]'); if (b) b.click(); }"); pg3.wait_for_timeout(1500)
    pg3.evaluate("() => { try { jb417Ux.posShow(true); jb417Ux.pos.setCat('__menu'); } catch(e){} }"); pg3.wait_for_timeout(1100)
    pos1 = J(pg3, """(function(){ var p=document.getElementById('v417Pos'); var txt=p?String(p.innerText||''):'';
      var W=jb389OwnerWin.state();
      return { shopName:(document.getElementById('v417PosShop')||{}).textContent||'', txt:txt.slice(0,260), flags:{ m:jb426Massage.isMassage(), r:jb428Rest.isRestaurant(), h:jb429Hotel.isHotel(), t:jb430Tour.isTour() },
        posShopId: String((jb406Ux.currentShop()||{}).shopId||''), curId:String(jb438CurrentShopId()||''), wFilter:String(W.shopFilter||''), wShopId:String(W.shopId||''),
        oShopId:String((jb381.owner.state().shop||{}).shopId||''), cat420:jb420Ux.cat.get(jb438CurrentShopId()).cat, platform: jb438Front.platformPos(),
        hasRestBtn: !!document.getElementById('v428PosOpen'), posAttr426: p?(p.getAttribute('data-v426-massage')||''):'' }; })()""")
    check('⑦-7 1호점(마사지) 선택 → 간편 POS 제목 「방콕 지겹소」 · 메뉴 「타이 마사지 60분/아로마 마사지」만(팟타이 0) · isRestaurant false · isMassage true · 모든 상태가 같은 shopId(shp_my) · 3호점 흔적 0',
          pos1['shopName'] == '방콕 지겹소' and ('타이 마사지' in pos1['txt'] or '아로마 마사지' in pos1['txt']) and '팟타이' not in pos1['txt'] and '메인 메뉴' not in pos1['txt']
          and pos1['flags'] == {'m': True, 'r': False, 'h': False, 't': False} and pos1['hasRestBtn'] is False and pos1['posAttr426'] == '1'
          and pos1['curId'] == 'shp_my' and pos1['posShopId'] == 'shp_my' and pos1['wFilter'] == 'shp_my' and pos1['wShopId'] == 'shp_my' and pos1['oShopId'] == 'shp_my'
          and pos1['cat420'] == 'massage' and pos1['platform'] == 'massage', pos1)
    # 테마 색 — 지점 선택마다 shopId 로 고정 (역순 재조회 후에도)
    pg3.evaluate("() => { try { jb427Ux.theme.apply(true); } catch(e){} }"); pg3.wait_for_timeout(500)
    th1 = J(pg3, "({ hex:(getComputedStyle(document.documentElement).getPropertyValue('--v427Theme')||'').trim().toUpperCase(), store: JSON.parse(localStorage.getItem('jb423_shop_mgmt_v1')||'{}') })")
    pg3.evaluate("() => { try { jb417Ux.posShow(false); } catch(e){} document.querySelector('#v389ShopChips [data-v389=\"shopchip\"][data-id=\"'+ '%s' +'\"]').click(); }" % newId)
    pg3.wait_for_timeout(1300)
    pg3.evaluate("() => { try { jb427Ux.theme.apply(true); } catch(e){} }"); pg3.wait_for_timeout(500)
    th3 = J(pg3, "({ hex:(getComputedStyle(document.documentElement).getPropertyValue('--v427Theme')||'').trim().toUpperCase(), cur:String(jb438CurrentShopId()||'') })")
    check('⑦-8 지점 테마 색 고정 — 역순 재조회·지점 전환 후에도 1호점=보라(#7C3AED) · 3호점=초록(#059669) 그대로 (shopId 키 저장값 유지 · 색 뒤바뀜 0)',
          th1['hex'] == '#7C3AED' and th3['hex'] == '#059669' and th3['cur'] == newId
          and th1['store'].get('shp_my', {}).get('color') == '4' and th1['store'].get(newId, {}).get('color') == '3', [th1, th3])
    check('⑦-9 ⑦ P0 콘솔 에러 0 · pageerror 0', len(errs3) == 0 and len(cerrs3) == 0, [errs3[:2], cerrs3[:2]])
    ctx3.close()
    br.close()

print('\n========================================')
print('v438 QA 결과: PASS %d / FAIL %d' % (PASS, FAIL))
if FAILS:
    print('FAILS:')
    for f in FAILS: print(' -', f[:400])
print('스크린샷:', ', '.join(sorted(os.listdir(SHOTS))))
sys.exit(1 if FAIL else 0)
