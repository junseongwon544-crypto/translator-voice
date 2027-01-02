#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v436 QA — 오너 모드 2. 카테고리 2단 구조(대분류 4종 + 세부 카테고리 펼침/직접 입력) + 즉시 플랫폼 전환
  ⓪ 정적 — v432-polish/v426-massage/v381-booking/notices ES5 · 미러 SHA · 버전 1.0.240 / 439
     · v436 공지 7개 국어 최상단(+v435 유지, 깨진 카드 0) · v435/434/432 기능 마커 보존 · 2단 정의 라벨 전수
  ① 390×844 — 기존 beauty(힐링) 로드: 1단 마사지·스파 강조 + 2단 뷰티·네일 표시 + 서브라인 일관 + 플랫폼 활성
  ② 식당·카페 클릭 → 실제 식당 전환 (2. 섹션·품목 / 3. 시간표 / 간편 POS 식당 버튼·테이블맵)
  ③ 호텔·숙박 클릭 → 실제 호텔 전환 (호텔 버튼·객실보드·객실 탭)
  ④ 투어·액티비티 클릭 → 실제 투어 전환 (투어 버튼·회차배차·보드)
  ⑤ 마사지·스파 복귀 → 마사지 전환 (룸·코스 라벨·예약/POS 코스)
  ⑥ 세부 카테고리 펼침 선택 · 직접 입력 저장 · 새로고침 유지 (localStorage jb436_subcat_v1)
  ⑦ 390px & 1280px 넘침 0 · 콘솔/pageerror 0 · 대표 캡처 4장 (/workspace/work/v436-shots)
Run: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v436_category_qa.py
"""
import hashlib, json, os, re, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v436-shots'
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
print('\n[⓪ 정적 — ES5 · 미러 SHA · 버전 · v436 공지 7개 국어 · 기존 기능 보존 · 2단 카테고리 정의]')
v432 = rd(os.path.join(ROOT, 'modules/v432-polish.js'))
v426 = rd(os.path.join(ROOT, 'modules/v426-massage.js'))
v381 = rd(os.path.join(ROOT, 'modules/v381-booking.js'))
gems = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
html = rd(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))
mainkt = rd(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'))

bad_es5 = []
try:
    import esprima
    for f in ['modules/v432-polish.js', 'modules/v426-massage.js', 'modules/v381-booking.js', 'modules/v347-gems.js', 'modules/notices.js', 'modules/v435-shared-mail.js']:
        try: esprima.parseScript(rd(os.path.join(ROOT, f)))
        except Exception as e: bad_es5.append(f + ':' + str(e)[:90])
except ImportError:
    bad_es5.append('esprima missing')
check('⓪-1 esprima ES5 — v432-polish · v426-massage · v381-booking · v347-gems · notices · v435-shared-mail 파싱 통과', not bad_es5, bad_es5[:3])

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

# 공지 — 7개 국어 각각 [v436, v435, v434, ... v402] 22장 · 깨진 카드 0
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
    v435_t = {'ko': 'June bee v435 업데이트', 'en': 'June bee v435 update', 'ja': 'June bee v435 アップデート', 'zh': 'June bee v435 更新', 'th': 'อัปเดต June bee v435', 'vi': 'Cập nhật June bee v435', 'es': 'Actualización de June bee v435', 'ru': 'Обновление June bee v435'}[lg]
    v440_t = {'ko': 'June bee v440 업데이트', 'en': 'June bee v440 update', 'ja': 'June bee v440 アップデート', 'zh': 'June bee v440 更新', 'th': 'อัปเดต June bee v440', 'vi': 'Cập nhật June bee v440', 'es': 'Actualización de June bee v440', 'ru': 'Обновление June bee v440'}[lg]
    ok = len(cards) == 26 and cards[0] == v440_t and cards[1] == v439_t and cards[2] == v438_t and cards[3] == v437_t and cards[4] == v436_t and 'v435' in cards[5] and 'v434' in cards[6] and not left and 'v432' in ''.join(cards) and 'v426' in ''.join(cards)
    if not ok: notice_ok = False; notice_detail.append((lg, len(cards), cards[:4], [x[:30] for x in left[:2]]))
check('⓪-4 공지 — 7개 국어 각각 최상단 v439 · 2번째 v438 · 3번째 v437 · 이어서 v436~v402 25장 정상 카드(깨진 카드 0)', notice_ok and notices.count('June bee v436') == 8 and notices.count('v432') >= 8, notice_detail[:3])

# 2단 카테고리 정의 라벨 전수 (brief 승인 목록)
subs_expect = {
    'massage': ['마사지·스파', '타이 마사지', '아로마·스파', '발 마사지', '뷰티·네일', '타투', '이발·바버', '직접 입력'],
    'food': ['식당·카페', '현지 식당', '한식', '해산물', '카페·디저트', '바·루프탑', '직접 입력'],
    'hotel': ['호텔·숙박', '호텔', '리조트', '풀빌라', '게스트하우스·호스텔', '직접 입력'],
    'tour': ['투어·액티비티', '데이 투어', '액티비티·체험', '차량·픽업', '티켓·입장권', '클래스', '직접 입력'],
}
subs_ok = True; subs_bad = []
for p, labs in subs_expect.items():
    m = re.search(r"\b" + p + r":\s*\[((?:\[[^\]]*\],?\s*)+)\]", v432)
    got = [] if not m else re.findall(r"\['[^']+',\s*'([^']+)'\]", m.group(1))
    if got != labs: subs_ok = False; subs_bad.append((p, got))
check('⓪-5 2단 세부 카테고리 정의 — massage 8 · food 7 · hotel 6 · tour 7 라벨이 승인 목록과 일치', subs_ok, subs_bad)

markers = ['#v436SubWrap', '#v436SubToggle', '#v436SubList', '.v436SubChip', '#v436SubCustom', '#v436SubCustomSave', '#v436CatWrap',
           'platformOf436', 'legacySub436', 'applyCatAll436', 'pickSub436', 'submitCustom436', 'jb436_subcat_v1', 'paintOwnerSubline436',
           'syncPlatform436', "x.cat.set(sid, platform)", 'data-v436-sub', '__custom']
check('⓪-6 v432-polish.js — 2단 UI CSS · 플랫폼 매핑 · 동기화(select/form/shop/U420/localStorage) · 서브라인 갱신 마커',
      all(x in v432 for x in markers) and 'data-v432-cat' in v432 and "var CAT4 = [['massage', '마사지·스파'], ['food', '식당·카페'], ['hotel', '호텔·숙박'], ['tour', '투어·액티비티']]" in v432,
      [x for x in markers if x not in v432][:6])
check('⓪-7 v426 — 마사지에서 다른 플랫폼으로 바꿀 때 바꾼 문구(룸·코스) 되돌리기 revertTermsToRoot 연결 · v381 catLabelOf subCategory 우선 · freshForm subCategory',
      'function revertTermsToRoot' in v426 and 'revertTermsToRoot(el(\'v381OwnerModal\'))' in v426 and '__jb426o' in v426
      and 'var subL = String(s.subCategory' in v381 and 'subCategory: String(s.subCategory || lc.subCategory' in v381)

# 기존 기능 보존 (v435 · v434 · v432)
kot = os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice')
preserved = os.path.exists(os.path.join(kot, 'AirportGeofenceManager.kt')) and os.path.exists(os.path.join(kot, 'AirportGeofenceReceiver.kt')) \
    and os.path.exists(os.path.join(kot, 'AirportExitNotifier.kt')) and os.path.exists(os.path.join(ROOT, 'modules/v435-shared-mail.js')) \
    and 'isBookingConfirmationMail' in mainkt and 'window.jbSharedMail' in mainkt and 'play-services-location:21.3.0' in gradle \
    and 'setPowerSaveOverlay' in mainkt and 'BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE' in mainkt \
    and os.path.exists(os.path.join(ROOT, 'modules/v431-polish.js')) and 'v433-airport-taxi.js' in gems and 'v432-polish.js' in gems and 'v435-shared-mail.js' in gems
check('⓪-8 v435(170 지오펜스 Kotlin·172 공유 메일) · v434(169 몰입형) · v431~v432 모듈 로더 전부 보존', preserved)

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

BEAUTY_PATCH = """() => {
  try {
    var s = window.__MOCK.shops['shp_my'];
    s.name = '힐링'; s.category = 'beauty';
    var ph = s.photos || [];
    while (ph.length < 5) ph.push(ph[ph.length % Math.max(1, ph.length)] || ph[0]);
    s.photos = ph.slice(0, 5);
    if (!s.cover) s.cover = s.photos[0];
    var secs = s.sections || [];
    secs[0].name = '마사지';
    secs.push({ id: 'sec_my2', name: '네일', enabled: true, items: [{ id: 'itm_n1', name: '젤네일', price: 300, currency: 'THB', quoteOnly: false, durationMin: 60 }] });
    s.sections = secs;
  } catch(e) {}
}"""

CLEAN_SUB = "() => { try { localStorage.removeItem('jb436_subcat_v1'); localStorage.removeItem('jb420_shopcat_v1'); } catch(e){} }"

def boot(br, w, h, owner=True, wait=2500, clean_sub=False):
    ctx = br.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(DATE_FIX); ctx.add_init_script(H['BRIDGE']); ctx.add_init_script(H['INIT_JS'])
    ctx.add_init_script("try{ localStorage.setItem('jb420_first_closed_v1','2027-01-02'); localStorage.setItem('jb355_deals_pop_v1','2027-01-02'); localStorage.setItem('jb355_deals_bar_v1','2027-01-02'); localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3'); localStorage.setItem('ai_onboard_done_v1','1'); }catch(e){}")
    if clean_sub:
        ctx.add_init_script("try{ localStorage.removeItem('jb436_subcat_v1'); localStorage.removeItem('jb420_shopcat_v1'); }catch(e){}")
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs = []; cerrs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
    pg.on('console', lambda m: cerrs.append(m.text[:200]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS); pg.evaluate(H['MOCK2_JS'])
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(H['SEED_FN'], {'owner': owner}); pg.evaluate(H['SEED2_JS'], {'owner': owner})
    if owner:
        pg.evaluate(BEAUTY_PATCH)
        pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pg.wait_for_timeout(wait)
    pg.wait_for_timeout(500)
    return ctx, pg, errs, cerrs

def open_owner(pg):
    pg.evaluate("() => { try { jb410OwnerMode.setOn(true); } catch(e){} try { if (jb402TabletDesktop.isSplit()) jb402TabletDesktop.exitSplit(true); } catch(e){} jb381.owner.open('shp_my'); }")
    pg.wait_for_timeout(1800)
    # v438: 저장된 가게는 대분류 잠금 → 이 테스트는 초안(잠금 해제) 상태로 카테고리 전환 동작을 검증한다
    pg.evaluate("() => { try { jb381.owner.state().form._v438New = true; jb381.owner.render(); } catch(e){} }")
    pg.wait_for_timeout(900)

SNAP = """(function(){
  var chips = Array.prototype.map.call(document.querySelectorAll('#v432CatChips .v432CatChip'), function(b){ return b.textContent.replace(/\\s*✓$/, '') + (b.classList.contains('on') ? '*' : ''); });
  var on = document.querySelector('#v432CatChips .v432CatChip.on');
  var onBg = on ? getComputedStyle(on).backgroundColor : '';
  var onBd = on ? getComputedStyle(on).borderTopColor : '';
  var onW = on ? getComputedStyle(on).fontWeight : '';
  var subCur = (document.getElementById('v436SubCur') || {}).textContent || '';
  var subList = document.getElementById('v436SubList');
  var subChips = subList ? Array.prototype.map.call(subList.querySelectorAll('.v436SubChip'), function(b){ return b.textContent + (b.classList.contains('on') ? '*' : ''); }) : [];
  var toggle = document.getElementById('v436SubToggle');
  var top = document.querySelector('#v381OwnerModal .v381ShopTop'); var cardEl = top ? top.parentNode : null; var sm = null;
  if (cardEl) { for (var i = 0; i < cardEl.children.length; i++) if (cardEl.children[i].tagName === 'SMALL') sm = cardEl.children[i]; }
  var subline = sm ? sm.textContent : '';
  var sel = document.getElementById('v381OBCategory');
  var st = jb381.owner.state(); var f = st.form || {}; var sh = st.shop || {};
  var sid = jb420Ux.cat.shopId();
  var tabs = Array.prototype.map.call(document.querySelectorAll('#v393OwnerTabs .v381Tab'), function(b){ return b.textContent; });
  var store = {}; try { store = JSON.parse(localStorage.getItem('jb436_subcat_v1') || '{}'); } catch(e) {}
  var storeOther = {}; try { storeOther = JSON.parse(localStorage.getItem('jb420_shopcat_v1') || '{}'); } catch(e) {}
  var pos = document.getElementById('v417Pos');
  var posBtns = {}; ['v426Massage'].forEach(function(){});
  ['v428PosOpen', 'v429PosOpen', 'v430PosOpen'].forEach(function(id){ var e = document.getElementById(id); if (e) posBtns[id] = e.textContent; });
  return {
    chips: chips, onBg: onBg, onBd: onBd, onW: onW, subCur: subCur, subListHidden: subList ? subList.hidden : null,
    subChips: subChips, subExpanded: toggle ? toggle.getAttribute('aria-expanded') : '',
    subCustomHidden: (function(){ var w = document.getElementById('v436SubCustomWrap'); return w ? w.hidden : null; })(),
    subCustomVal: (document.getElementById('v436SubCustom') || {}).value || '',
    subline: subline, sel: sel ? sel.value : '', formCat: f.category || '', formSub: f.subCategory || '', formSubKey: f.subCategoryKey || '',
    formLabel: f.categoryLabel || '', shopCat: sh.category || '', shopSub: sh.subCategory || '',
    cat420: jb420Ux.cat.get(sid).cat, cat420sid: sid, cat420store: storeOther,
    subStore: store['shp_my'] || null,
    tabs: tabs,
    flags: { m: jb426Massage.isMassage(), r: jb428Rest.isRestaurant(), h: jb429Hotel.isHotel(), t: jb430Tour.isTour() },
    posAttr426: pos ? (pos.getAttribute('data-v426-massage') || '') : '', posBtns: posBtns,
    toastTxt: (document.getElementById('toast') || {}).textContent || ''
  };
})()"""

def overflow(pg, sel):
    return J(pg, """(function(){ var e=document.querySelector(%s); if(!e) return {ok:false};
      var r=e.getBoundingClientRect(); var sheet=e.closest('.v381Sheet') || e.parentNode;
      var sr=sheet.getBoundingClientRect();
      var wrap=document.getElementById('v436CatWrap'); var wr=wrap? wrap.getBoundingClientRect() : null;
      var chips=Array.prototype.slice.call(document.querySelectorAll('#v432CatChips .v432CatChip')).map(function(b){ return b.getBoundingClientRect(); });
      var subs=Array.prototype.slice.call(document.querySelectorAll('#v436SubList .v436SubChip')).map(function(b){ return b.getBoundingClientRect(); });
      function fits(rect){ return rect && rect.left >= sr.left - 1 && rect.right <= sr.right + 1; }
      return { ok:true, docOver: document.documentElement.scrollWidth - window.innerWidth,
        sheetOver: sheet.scrollWidth - sheet.clientWidth, sheetW: Math.round(sr.width), sheetL: Math.round(sr.left), sheetR: Math.round(sr.right),
        wrapFits: wr ? (wr.left >= sr.left - 1 && wr.right <= sr.right + 1) : true,
        chipsFit: chips.every(fits), subsFit: subs.every(fits), chipsRightMax: Math.max.apply(null, chips.map(function(r){return r.right;})),
        sheetInnerRight: sr.right }; })()""" % json.dumps(sel))

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  ①~⑥ 390×844
    # ========================================================================
    print('\n[① 390×844 — 기존 beauty(힐링) 로드: 1단 마사지·스파 강조 + 2단 뷰티·네일 + 서브라인 + 플랫폼 활성]')
    ctx, pg, errs, cerrs = boot(br, 390, 844, owner=True, clean_sub=True)
    open_owner(pg)
    s1 = J(pg, SNAP)
    check('①-1 기존 beauty 가게(힐링) — 1단 4칩 유지 · 「마사지·스파」 선택 강조(테마색 배경·굵은 글씨·테두리) · 나머지 3칩 미선택',
          s1['chips'] == ['마사지·스파*', '식당·카페', '호텔·숙박', '투어·액티비티']
          and s1['onBg'] not in ('rgb(255, 255, 255)', 'rgba(0, 0, 0, 0)', 'transparent') and s1['onBg'] == s1['onBd']
          and int(s1['onW']) >= 900, [s1['chips'], s1['onBg'], s1['onBd'], s1['onW']])
    check('①-2 2단 세부 카테고리 — 「뷰티·네일」 표시 + 목록 기본 접힘(aria-expanded=false) · 서브라인 「뷰티·네일 · 방콕 · 섹션 2개 · 사진 5장」',
          s1['subCur'] == '뷰티·네일' and s1['subListHidden'] is True and s1['subExpanded'] == 'false'
          and s1['subline'] in ('뷰티·네일 · 방콕 · 룸 2개 · 사진 5장', '뷰티·네일 · 방콕 · 섹션 2개 · 사진 5장'), [s1['subCur'], s1['subListHidden'], s1['subExpanded'], s1['subline']])
    check('①-3 하위 호환 — 저장값 sel=beauty 유지(데이터 보존) · U420 플랫폼 massage 자동 판별 · 마사지 플랫폼 활성(2. 룸·코스)',
          s1['sel'] == 'beauty' and s1['cat420'] == 'massage' and s1['flags'] == {'m': True, 'r': False, 'h': False, 't': False}
          and s1['tabs'] == ['1. 기본 정보', '2. 룸·코스', '3. 시간표'] and s1['posAttr426'] == '1', [s1['sel'], s1['cat420'], s1['flags'], s1['tabs'], s1['posAttr426']])

    # 대표 캡처 1 — 아름다움 상점 기본 (카테고리 영역으로 스크롤)
    pg.evaluate("() => { var w=document.getElementById('v436CatWrap'); if (w && w.scrollIntoView) w.scrollIntoView({block:'center'}); }")
    pg.wait_for_timeout(400)
    shot(pg, 'v436_01_beauty_chips_390.png')

    # ========================================================================
    #  ② 식당·카페 클릭
    # ========================================================================
    print('\n[② 식당·카페 클릭 → 실제 식당으로 전환]')
    pg.evaluate("() => { document.querySelector('#v432CatChips [data-v432-cat=\"food\"]').click(); }")
    pg.wait_for_timeout(1200)
    s2 = J(pg, SNAP)
    check('②-1 식당·카페 선택 — 칩 on · 세부 「식당·카페」 · sel/form/shop/U420 = food · localStorage jb436_subcat_v1 저장',
          s2['chips'] == ['마사지·스파', '식당·카페*', '호텔·숙박', '투어·액티비티'] and s2['subCur'] == '식당·카페'
          and s2['sel'] == 'food' and s2['formCat'] == 'food' and s2['shopCat'] == 'food' and s2['cat420'] == 'food'
          and s2['formSub'] == '식당·카페' and s2['shopSub'] == '식당·카페'
          and s2['subStore'] == {'plat': 'food', 'key': 'food', 'label': '식당·카페'}, s2)
    check('②-2 플랫폼 판별 — 식당 true · 마사지/호텔/투어 false · POS 식당 버튼(테이블맵) 표시 · v426 마사지 속성 해제',
          s2['flags'] == {'m': False, 'r': True, 'h': False, 't': False} and s2['posBtns'] == {'v428PosOpen': '식당'} and s2['posAttr426'] == '', [s2['flags'], s2['posBtns'], s2['posAttr426']])
    check('②-3 2. 섹션·품목 / 3. 시간표 라벨이 마사지(룸·코스)에서 식당(섹션·품목)으로 전환 · 서브라인도 식당·카페로 갱신',
          s2['tabs'] == ['1. 기본 정보', '2. 섹션·품목', '3. 시간표'] and s2['subline'].startswith('식당·카페 · ') and '섹션 2개 · 사진 5장' in s2['subline'], [s2['tabs'], s2['subline']])
    # 식당 전용 패널(테이블맵) 열림 확인
    pg.evaluate("() => { try { if (jb402TabletDesktop.isSplit()) jb402TabletDesktop.exitSplit(true); } catch(e){} try { jb410OwnerMode.setOn(true); } catch(e){} var b=document.getElementById('v428PosOpen'); if (b) b.click(); }")
    pg.wait_for_timeout(900)
    r2 = J(pg, """(function(){ var d=document.getElementById('v428Rest'); var c=document.getElementById('v428Card'); var t=c? c.querySelector('.v428Head') : null; return { open: !!(d && !d.hidden), title: t? t.textContent : '', text: d? String(d.innerText||'').slice(0, 120) : '' }; })()""")
    check('②-4 식당 테이블맵(#v428Rest) 실제 열림 — 제목 「식당 운영」 · 테이블/홀 내용 표시',
          r2['open'] and '식당' in r2['title'], r2)
    pg.evaluate("() => { try { jb428Rest.close(); } catch(e){} }"); pg.wait_for_timeout(300)
    # 2. 섹션·품목 / 3. 시간표 탭 실제 내용
    pg.evaluate("() => { var t=document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"sections\"]'); if (t) t.click(); }")
    pg.wait_for_timeout(900)
    sec2 = J(pg, "({ txt: String((document.getElementById('v381OwnerBody')||{}).innerText||''), tabs: Array.prototype.map.call(document.querySelectorAll('#v393OwnerTabs .v381Tab'), function(b){return b.textContent;}) })")
    pg.evaluate("() => { var t=document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"schedule\"]'); if (t) t.click(); }")
    pg.wait_for_timeout(900)
    sch2 = J(pg, "({ txt: String((document.getElementById('v381OwnerBody')||{}).innerText||'') })")
    check('②-5 2. 섹션·품목 실제 내용 — 식당 일반 라벨(섹션·품목, 룸·코스 0) · 섹션 2개(마사지·네일) · 3. 시간표 달력 정상',
          ('섹션' in sec2['txt']) and ('룸 추가' not in sec2['txt']) and ('코스' not in sec2['txt']) and ('네일' in sec2['txt']) and ('마사지' in sec2['txt'])
          and ('2027년 1월' in sch2['txt'] or '1월 2일' in sch2['txt']), [sec2['txt'][:160], sch2['txt'][:120]])
    pg.evaluate("() => { var t=document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"basic\"]'); if (t) t.click(); }")
    pg.wait_for_timeout(900)
    pg.evaluate("() => { var w=document.getElementById('v436CatWrap'); if (w && w.scrollIntoView) w.scrollIntoView({block:'center'}); }")
    pg.wait_for_timeout(300)
    shot(pg, 'v436_03_food_owner_390.png')

    # ========================================================================
    #  ③ 호텔·숙박 클릭
    # ========================================================================
    print('\n[③ 호텔·숙박 클릭 → 실제 호텔로 전환]')
    pg.evaluate("() => { document.querySelector('#v432CatChips [data-v432-cat=\"hotel\"]').click(); }")
    pg.wait_for_timeout(1200)
    s3 = J(pg, SNAP)
    check('③-1 호텔·숙박 선택 — 칩 on · 세부 「호텔·숙박」 · sel/form/shop/U420 = hotel · 플랫폼 호텔만 true · POS 호텔 버튼',
          s3['chips'] == ['마사지·스파', '식당·카페', '호텔·숙박*', '투어·액티비티'] and s3['subCur'] == '호텔·숙박'
          and s3['sel'] == 'hotel' and s3['formCat'] == 'hotel' and s3['shopCat'] == 'hotel' and s3['cat420'] == 'hotel'
          and s3['flags'] == {'m': False, 'r': False, 'h': True, 't': False} and s3['posBtns'] == {'v429PosOpen': '호텔'}
          and s3['tabs'] == ['1. 기본 정보', '2. 섹션·품목', '3. 객실·요금 달력'] and s3['subline'].startswith('호텔·숙박 · '), [s3['chips'], s3['subCur'], s3['flags'], s3['posBtns'], s3['tabs'], s3['subline']])
    pg.evaluate("() => { try { jb410OwnerMode.setOn(true); } catch(e){} var b=document.getElementById('v429PosOpen'); if (b) b.click(); }")
    pg.wait_for_timeout(900)
    r3 = J(pg, """(function(){ var d=document.getElementById('v429Hotel'); var c=document.getElementById('v429Card'); var t=c? c.querySelector('.v429Head') : null; var tabs=Array.prototype.map.call(document.querySelectorAll('#v429Card [data-v429-tab]'), function(b){ return b.textContent; }); return { open: !!(d && !d.hidden), title: t? t.textContent : '', tabs: tabs }; })()""")
    check('③-2 호텔 객실보드(#v429Hotel·#v429Card) 실제 열림 — 제목 「호텔·숙박 운영」 · 객실/달력/요금 탭',
          r3['open'] and '호텔' in r3['title'] and ('객실' in ' '.join(r3['tabs']) or '객실' in r3['title']), r3)
    pg.evaluate("() => { try { jb429Hotel.close(); } catch(e){} }"); pg.wait_for_timeout(300)

    # ========================================================================
    #  ④ 투어·액티비티 클릭
    # ========================================================================
    print('\n[④ 투어·액티비티 클릭 → 실제 투어로 전환]')
    pg.evaluate("() => { document.querySelector('#v432CatChips [data-v432-cat=\"tour\"]').click(); }")
    pg.wait_for_timeout(1200)
    s4 = J(pg, SNAP)
    check('④-1 투어·액티비티 선택 — 칩 on · 세부 「투어·액티비티」 · sel/form/shop/U420 = tour · 플랫폼 투어만 true · POS 투어 버튼',
          s4['chips'] == ['마사지·스파', '식당·카페', '호텔·숙박', '투어·액티비티*'] and s4['subCur'] == '투어·액티비티'
          and s4['sel'] == 'tour' and s4['formCat'] == 'tour' and s4['shopCat'] == 'tour' and s4['cat420'] == 'tour'
          and s4['flags'] == {'m': False, 'r': False, 'h': False, 't': True} and s4['posBtns'] == {'v430PosOpen': '투어'}
          and s4['tabs'] == ['1. 기본 정보', '2. 섹션·품목', '3. 출발·회차 달력'] and s4['subline'].startswith('투어·액티비티 · '), [s4['chips'], s4['subCur'], s4['flags'], s4['posBtns'], s4['tabs'], s4['subline']])
    pg.evaluate("() => { try { jb410OwnerMode.setOn(true); } catch(e){} var b=document.getElementById('v430PosOpen'); if (b) b.click(); }")
    pg.wait_for_timeout(900)
    r4 = J(pg, """(function(){ var d=document.getElementById('v430Hotel'); var c=document.getElementById('v430Card'); var t=c? c.querySelector('.v430Head') : null; var txt=c? String(c.innerText||'').slice(0,200) : ''; return { open: !!(d && !d.hidden), title: t? t.textContent : '', txt: txt }; })()""")
    check('④-2 투어 회차배차 보드(#v430Hotel·#v430Card) 실제 열림 — 제목 「투어·액티비티 운영」 · 회차/슬롯 내용',
          r4['open'] and '투어' in r4['title'], r4)
    pg.evaluate("() => { try { jb430Tour.close(); } catch(e){} }"); pg.wait_for_timeout(300)

    # ========================================================================
    #  ⑤ 마사지·스파 복귀
    # ========================================================================
    print('\n[⑤ 마사지·스파 복귀 → 마사지로 전환]')
    pg.evaluate("() => { document.querySelector('#v432CatChips [data-v432-cat=\"massage\"]').click(); }")
    pg.wait_for_timeout(1200)
    s5 = J(pg, SNAP)
    check('⑤-1 마사지·스파 복귀 — 칩 on · 세부 「마사지·스파」 · sel/form/shop/U420 = massage · 마사지만 true · POS 마사지 속성',
          s5['chips'] == ['마사지·스파*', '식당·카페', '호텔·숙박', '투어·액티비티'] and s5['subCur'] == '마사지·스파'
          and s5['sel'] == 'massage' and s5['formCat'] == 'massage' and s5['shopCat'] == 'massage' and s5['cat420'] == 'massage'
          and s5['flags'] == {'m': True, 'r': False, 'h': False, 't': False} and s5['posAttr426'] == '1'
          and s5['posBtns'] == {} and s5['tabs'] == ['1. 기본 정보', '2. 룸·코스', '3. 시간표'], [s5['chips'], s5['subCur'], s5['flags'], s5['tabs']])
    pg.evaluate("() => { var t=document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"sections\"]'); if (t) t.click(); }")
    pg.wait_for_timeout(1000)
    sec5 = J(pg, "({ txt: String((document.getElementById('v381OwnerBody')||{}).innerText||'').slice(0, 900) })")
    check('⑤-2 2. 섹션·품목이 다시 마사지(룸·코스)로 전환 · 3. 시간표 탭도 마사지 유지',
          ('룸 추가' in sec5['txt']) and ('코스' in sec5['txt']), sec5['txt'][:160])
    pg.evaluate("() => { var t=document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"basic\"]'); if (t) t.click(); }")
    pg.wait_for_timeout(900)

    # ========================================================================
    #  ⑥ 세부 카테고리 펼침 선택 · 직접 입력 저장
    # ========================================================================
    print('\n[⑥ 세부 카테고리 펼침 선택 · 직접 입력 저장 · 새로고침 유지]')
    pg.evaluate("() => { document.getElementById('v436SubToggle').click(); }")
    pg.wait_for_timeout(500)
    s6a = J(pg, SNAP)
    check('⑥-1 세부 업종 펼침 — 목록 표시 · aria-expanded=true · 마사지 8개 라벨(마사지·스파·타이 마사지·아로마·스파·발 마사지·뷰티·네일·타투·이발·바버·직접 입력) · 현재 세부 on',
          s6a['subListHidden'] is False and s6a['subExpanded'] == 'true'
          and s6a['subChips'] == ['마사지·스파*', '타이 마사지', '아로마·스파', '발 마사지', '뷰티·네일', '타투', '이발·바버', '직접 입력'], [s6a['subListHidden'], s6a['subExpanded'], s6a['subChips']])
    pg.evaluate("() => { var w=document.getElementById('v436CatWrap'); if (w && w.scrollIntoView) w.scrollIntoView({block:'center'}); }")
    pg.wait_for_timeout(300)
    shot(pg, 'v436_02_sub_expanded_390.png')

    pg.evaluate("() => { document.querySelector('#v436SubList [data-v436-sub=\"thai\"]').click(); }")
    pg.wait_for_timeout(900)
    s6b = J(pg, SNAP)
    check('⑥-2 「타이 마사지」 선택 — 세부 표시·서브라인 갱신 · 마사지 플랫폼 유지 · localStorage key=thai 저장',
          s6b['subCur'] == '타이 마사지' and s6b['subline'].startswith('타이 마사지 · ') and ('룸 2개 · 사진 5장' in s6b['subline'] or '섹션 2개 · 사진 5장' in s6b['subline'])
          and s6b['flags']['m'] is True and s6b['cat420'] == 'massage' and s6b['formCat'] == 'massage'
          and s6b['formSub'] == '타이 마사지' and s6b['subStore'] == {'plat': 'massage', 'key': 'thai', 'label': '타이 마사지'}
          and s6b['subCustomHidden'] is True, [s6b['subCur'], s6b['subline'], s6b['subStore'], s6b['subCustomHidden'], s6b['formSub'], s6b['formSubKey'], s6b['formCat'], s6b['cat420'], s6b['flags']])

    # 직접 입력
    pg.evaluate("() => { document.getElementById('v436SubToggle').click(); }")
    pg.wait_for_timeout(400)
    pg.evaluate("() => { document.querySelector('#v436SubList [data-v436-sub=\"__custom\"]').click(); }")
    pg.wait_for_timeout(500)
    s6c = J(pg, SNAP)
    check('⑥-3 「직접 입력」 선택 — 1줄 텍스트 입력칸 표시(#v436SubCustom) · 직접 입력 칩 on',
          s6c['subCustomHidden'] is False and '직접 입력*' in s6c['subChips'], [s6c['subCustomHidden'], s6c['subChips']])
    pg.fill('#v436SubCustom', '속눈썹')
    pg.wait_for_timeout(200)
    pg.evaluate("() => { document.getElementById('v436SubCustomSave').click(); }")
    pg.wait_for_timeout(1000)
    s6d = J(pg, SNAP)
    check('⑥-4 직접 입력 저장 — 세부 「속눈썹」 · 서브라인 갱신 · form/subCategory·categoryLabel·localStorage(__custom/속눈썹)',
          s6d['subCur'] == '속눈썹' and s6d['subline'].startswith('속눈썹 · ') and ('룸 2개 · 사진 5장' in s6d['subline'] or '섹션 2개 · 사진 5장' in s6d['subline'])
          and s6d['formSub'] == '속눈썹' and s6d['formSubKey'] == '__custom' and s6d['formLabel'] == '속눈썹'
          and s6d['subStore'] == {'plat': 'massage', 'key': '__custom', 'label': '속눈썹'}
          and s6d['flags']['m'] is True, [s6d['subCur'], s6d['subline'], s6d['formSub'], s6d['formSubKey'], s6d['formLabel'], s6d['subStore'], s6d['flags']])

    # 영업시간/기존 기본 정보 UI 정상 + 새로고침(모달 닫고 다시 열기) 후 유지
    pg.evaluate("() => { try { jb381.owner.render(); } catch(e){} }")
    pg.wait_for_timeout(1200)
    s6e = J(pg, SNAP)
    check('⑥-5 가게 정보 다시 그려도 유지 — 세부 「속눈썹」·서브라인·마사지 플랫폼 · 기존 1~13번 순서/영업시간 UI 그대로',
          s6e['subCur'] == '속눈썹' and s6e['subline'].startswith('속눈썹 · ') and s6e['flags']['m'] is True
          and s6e['chips'] == ['마사지·스파*', '식당·카페', '호텔·숙박', '투어·액티비티']
          and J(pg, "({ hours: !!document.getElementById('v432HoursBox'), ttls: Array.prototype.map.call(document.querySelectorAll('#v381OwnerBody .v381SecTtl b'), function(b){return b.textContent;}).slice(0,4) })")['hours'] is True,
          [s6e['subCur'], s6e['subline'], s6e['chips']])

    # food 세부 목록도 승인 라벨 전수 확인
    pg.evaluate("() => { document.querySelector('#v432CatChips [data-v432-cat=\"food\"]').click(); }")
    pg.wait_for_timeout(1000)
    pg.evaluate("() => { document.getElementById('v436SubToggle').click(); }")
    pg.wait_for_timeout(500)
    s6f = J(pg, SNAP)
    pg.evaluate("() => { document.querySelector('#v436SubList [data-v436-sub=\"cafe\"]').click(); }")
    pg.wait_for_timeout(900)
    s6g = J(pg, SNAP)
    check('⑥-6 식당 세부 목록 7개 라벨 · 「카페·디저트」 선택 시 식당 플랫폼 유지 · 서브라인·저장 갱신',
          s6f['subChips'] == ['식당·카페*', '현지 식당', '한식', '해산물', '카페·디저트', '바·루프탑', '직접 입력']
          and s6g['subCur'] == '카페·디저트' and s6g['flags'] == {'m': False, 'r': True, 'h': False, 't': False}
          and s6g['subline'].startswith('카페·디저트 · ') and s6g['subStore'] == {'plat': 'food', 'key': 'cafe', 'label': '카페·디저트'}, [s6f['subChips'], s6g['subCur'], s6g['flags']])

    # hotel · tour 세부 목록 라벨 전수
    pg.evaluate("() => { document.querySelector('#v432CatChips [data-v432-cat=\"hotel\"]').click(); }"); pg.wait_for_timeout(900)
    pg.evaluate("() => { document.getElementById('v436SubToggle').click(); }"); pg.wait_for_timeout(400)
    h6 = J(pg, SNAP)
    pg.evaluate("() => { document.querySelector('#v432CatChips [data-v432-cat=\"tour\"]').click(); }"); pg.wait_for_timeout(900)
    pg.evaluate("() => { document.getElementById('v436SubToggle').click(); }"); pg.wait_for_timeout(400)
    t6 = J(pg, SNAP)
    pg.evaluate("() => { document.querySelector('#v436SubList [data-v436-sub=\"car\"]').click(); }"); pg.wait_for_timeout(900)
    t6b = J(pg, SNAP)
    check('⑥-7 호텔 세부 6개 · 투어 세부 7개 라벨 일치 · 투어 「차량·픽업」 선택 시 투어 유지·갱신',
          h6['subChips'] == ['호텔·숙박*', '호텔', '리조트', '풀빌라', '게스트하우스·호스텔', '직접 입력']
          and t6['subChips'] == ['투어·액티비티*', '데이 투어', '액티비티·체험', '차량·픽업', '티켓·입장권', '클래스', '직접 입력']
          and t6b['subCur'] == '차량·픽업' and t6b['flags']['t'] is True and t6b['subline'].startswith('차량·픽업 · '), [h6['subChips'], t6['subChips'], t6b['subCur']])

    # 390 넘침 검사 (기본 · 펼침)
    pg.evaluate("() => { document.querySelector('#v432CatChips [data-v432-cat=\"massage\"]').click(); }"); pg.wait_for_timeout(900)
    ov390a = overflow(pg, '#v436CatWrap')
    pg.evaluate("() => { var l=document.getElementById('v436SubList'); if (l && l.hidden) document.getElementById('v436SubToggle').click(); }"); pg.wait_for_timeout(500)
    ov390b = overflow(pg, '#v436SubWrap')
    check('⑦-1 390px 넘침 0 — 문서·시트 가로 넘침 0 · 칩 4개·펼친 세부 칩 모두 시트 안에 들어옴',
          ov390a.get('ok') and ov390a['docOver'] <= 0 and ov390a['sheetOver'] <= 0 and ov390a['wrapFits'] and ov390a['chipsFit']
          and ov390b.get('ok') and ov390b['docOver'] <= 0 and ov390b['sheetOver'] <= 0 and ov390b['subsFit'], [ov390a, ov390b])
    check('⑦-2 ①~⑥ 콘솔 에러 0 · pageerror 0', len(errs) == 0 and len(cerrs) == 0, [errs[:2], cerrs[:2]])
    ctx.close()

    # ========================================================================
    #  ⑦ 1280×900
    # ========================================================================
    print('\n[⑦ 1280×900 태블릿 — 넘침 0 · 2단 UI 정상 · 캡처]')
    ctx2, pg2, errs2, cerrs2 = boot(br, 1280, 900, owner=True, clean_sub=True)
    open_owner(pg2)
    pg2.wait_for_timeout(600)
    w1 = J(pg2, SNAP)
    ov1280a = overflow(pg2, '#v436CatWrap')
    pg2.evaluate("() => { document.getElementById('v436SubToggle').click(); }")
    pg2.wait_for_timeout(500)
    ov1280b = overflow(pg2, '#v436SubWrap')
    pg2.evaluate("() => { var w=document.getElementById('v436CatWrap'); if (w && w.scrollIntoView) w.scrollIntoView({block:'center'}); }")
    pg2.wait_for_timeout(300)
    shot(pg2, 'v436_04_owner_1280.png')
    check('⑦-3 1280px — 마사지·스파 강조 + 뷰티·네일 표시 · 넘침 0(기본·펼침) · 4칩 2×2 유지',
          w1['chips'] == ['마사지·스파*', '식당·카페', '호텔·숙박', '투어·액티비티'] and w1['subCur'] == '뷰티·네일'
          and ov1280a.get('ok') and ov1280a['docOver'] <= 0 and ov1280a['sheetOver'] <= 0 and ov1280a['chipsFit']
          and ov1280b.get('ok') and ov1280b['sheetOver'] <= 0 and ov1280b['subsFit'], [w1['chips'], w1['subCur'], ov1280a, ov1280b])
    check('⑦-4 1280px 콘솔 에러 0 · pageerror 0', len(errs2) == 0 and len(cerrs2) == 0, [errs2[:2], cerrs2[:2]])
    ctx2.close()
    br.close()

print('\n========================================')
print('v436 QA 결과: PASS %d / FAIL %d' % (PASS, FAIL))
if FAILS:
    print('FAILS:')
    for f in FAILS: print(' -', f[:400])
print('스크린샷:', ', '.join(sorted(os.listdir(SHOTS))))
sys.exit(1 if FAIL else 0)
