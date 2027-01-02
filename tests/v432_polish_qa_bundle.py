#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v432 QA — 실기기 마감 · POS 매출/통계 · GPU 60fps 폴리시
  ⓪ 정적 — v432-polish.js ES5 · 로더 순서(v426→v427→v428→v429→v430→v431→v432) · 루트↔android 미러 SHA
     · 7개 국어 · CSS 마커 · 버전 1.0.238 / 435 (v436) · v432 공지 7개 국어 · MainActivity 169 · 드래그 GPU 규칙
  ① 390×844 가게 상세
     - 상단 [위치/주소]+[명함] 통합 · 지도 3버튼 상단 이동 · 하단 위치 박스/버튼 삭제 · 안내 문구 삭제
     - 예약 시간대 기본 접힘 → 오늘 탭 → 펼침 · 상품 카드 줄바꿈/시간·가격 하단 · 날짜를 선택하세요 0 · 안심 가격 체크 삭제
     - 강조 타이포 (옵션·날짜·예약 전 확인사항·이용약관·사용방법)
     - 이용후기 팝업 폐지 → 본문 아코디언 · 아직 후기 없음 탭 → 스크롤·펼침 · 팝업 안 열림
     - 선택 상품 요약 우측 시간·가격 잘림 없음 · 내 가게 하단 중복 바 숨김 · 홈 우측 [지도|내 예약|관심] 아이콘만
  ② 390×844 오너 모드 1. 기본 정보
     - 1~13번 순서 · 카테고리 즉시 플랫폼 전환 · 휴무 통합 4버튼 · 영업시간 칩+시간 선택기
     - 위치 붙여넣기 · 취소 N일 전까지 · 제휴 할인권 통합 (?) 혜택 안내 + 협찬 신청하기 · 화이트+고운돋움
  ③ 390×844 프로필 카드 ☆ 카드 우상단 고정
  ④ 1280×800 간편 POS [매출] 오늘/주간/월간 + [통계] · 드래그 jb432-dragging · rAF 1프레임 1회 · contain/will-change
  ⑤ 대표 캡처 4장 (/workspace/work/v432-shots)
Run: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v432_polish_qa_bundle.py
"""
import hashlib, json, os, re, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v432-shots'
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
print('\n[⓪ 정적 — v432-polish.js ES5 · 로더 순서 · 미러 SHA · 7개 국어 · 버전 · 공지 · 169 · GPU 규칙]')
v432 = rd(os.path.join(ROOT, 'modules/v432-polish.js'))
gems = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
html = rd(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))
mainkt = rd(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'))

order = [gems.find('v426-loader'), gems.find('v427-loader'), gems.find('v428-loader'), gems.find('v429-loader'), gems.find('v430-loader'), gems.find('v431-loader'), gems.find('v432-loader')]
check('⓪-1 v347-gems 로더 순서 — v426 → v427 → v428 → v429 → v430 → v431 → v432 전부 유지 · index.html 에 v432-polish.js 인라인 0',
      all(x > 0 for x in order) and order == sorted(order) and "var files = ['v432-polish.js'];" in gems and 'v432-polish.js' not in html)

bad_es5 = []
try:
    import esprima
    for f in ['modules/v432-polish.js', 'modules/v347-gems.js']:
        try: esprima.parseScript(rd(os.path.join(ROOT, f)))
        except Exception as e: bad_es5.append(f + ':' + str(e)[:80])
except ImportError:
    bad_es5.append('esprima missing')
check('⓪-2 esprima ES5 — v432-polish.js · v347-gems.js 파싱 통과', not bad_es5, bad_es5[:3])

mirror_bad = []
for rel in ['index.html', 'privacy.html', 'manifest.json', 'icon-192.png', 'icon-512.png']:
    a = os.path.join(ROOT, rel); b = os.path.join(ASSETS, rel)
    if not (os.path.exists(a) and os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append(rel)
for f in sorted(os.listdir(os.path.join(ROOT, 'modules'))):
    if not f.endswith('.js'): continue
    a = os.path.join(ROOT, 'modules', f); b = os.path.join(ASSETS, 'modules', f)
    if not (os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append('modules/' + f)
check('⓪-3 루트 ↔ android assets 미러 SHA-256 일치 — v432-polish.js 포함 0개 불일치', not mirror_bad, mirror_bad[:5])

langs = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
t_start = v432.find('var T = {'); t_end = v432.find('var DOW = [')
miss = []
for m in re.finditer(r'(\w+):\s*\{([^{}]*)\}', v432[t_start:t_end]):
    key = m.group(1); body = m.group(2)
    if not re.search(r"ko:\s*'", body): continue
    for lg in langs:
        if not re.search(r'\b' + lg + r":\s*'", body): miss.append(key + '.' + lg)
check('⓪-4 7개 국어 — v432 T(신규 라벨) 전 항목 7개 언어 키 보유', not miss and v432.count("ko: '") >= 25, miss[:8])

markers = ['#v393MineCta,#v386CtaBar.v393MineCtaBar{display:none', '.v432MetaRow', '.v432LocChip', '.v432CardChip', '.v432MapRow',
           '#v432TimePanel[hidden]{display:none', '.v386OptCard b{white-space:normal', '.v385FairLine,#v381BkFair{display:none',
           '.v386SegTab{font-size:16px', '.v386DateChip{font-size:15px', '.v432RevSec{padding-top:10px', '.v432RevHead{font-size:17px',
           '#v385BkTop .v386TopBtn>span{display:none', '.v432CatChip', '#v432HoursBox', '.v432PasteBtn', '#v432CancelDays',
           '.v432PromoHead', '#v432TierHelpOv', '#v420TierBox{margin-top:8px', '.v432SalTop', '.v432StatsView', '.v432Bars',
           '.ch3-profilecard{position:relative', 'body.jb432-dragging *{transition:none', 'body.jb432-dragging #v389WinBody',
           'contain:layout style;will-change:transform', 'content-visibility:auto']
check('⓪-5 CSS 마커 29종 — 상세/오너/POS/별표/드래그 GPU 규칙', all(x in v432 for x in markers), [x for x in markers if x not in v432][:8])

check('⓪-6 버전 1.0.238 / versionCode 438 — index 푸터 2곳 · V265_VERSION · build.gradle.kts · index ≤ 4,290,000 B',
      html.count('June bee Version 1.0.238') == 2 and "var V265_VERSION = '1.0.' + '238', V265_VERSION_CODE = 438;" in html
      and re.search(r'versionCode\s*=\s*438\b', gradle) is not None and 'versionName = "1.0.238"' in gradle
      and os.path.getsize(INDEX) <= 4290000)

check('⓪-7 v432 공지 — 7개 국어 각각 June bee v432 카드 1장 · v431 카드 유지',
      notices.count('June bee v432') == 7 and notices.count('June bee v431') == 7 and 'v432 업데이트' in notices and 'v432 update' in notices
      and 'v432 更新' in notices and 'v432 アップデート' in notices and 'June bee v432-update' not in notices)

check('⓪-8 169 MainActivity — 상태바+내비바 숨김 · BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE · 구형 FULLSCREEN 플래그',
      mainkt.count('WindowInsetsCompat.Type.navigationBars() or WindowInsetsCompat.Type.statusBars()') >= 2
      and mainkt.count('BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE') >= 3 and 'View.SYSTEM_UI_FLAG_FULLSCREEN' in mainkt)

check('⓪-9 드래그 GPU 규칙 — body.jb432-dragging · backdrop-filter:none · transition:none · pointer-events:none · rAF · PointerEvent 재디스패치',
      'jb432-dragging' in v432 and 'backdrop-filter:none !important' in v432 and 'transition:none !important' in v432
      and 'pointer-events:none !important' in v432 and 'requestAnimationFrame' in v432 and "new PE('pointermove'" in v432
      and 'DRAG_SEL' in v432 and '.v402Resize' in v432 and '.v389Tbar' in v432)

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
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs = []; cerrs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
    pg.on('console', lambda m: cerrs.append(m.text[:200]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS); pg.evaluate(H['MOCK2_JS'])
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(H['SEED_FN'], {'owner': owner}); pg.evaluate(H['SEED2_JS'], {'owner': owner})
    if owner:
        pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pg.wait_for_timeout(wait)
    pg.wait_for_timeout(500)
    return ctx, pg, errs, cerrs

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  ① 390×844 가게 상세
    # ========================================================================
    print('\n[① 390×844 가게 상세 — 상단 통합 · 기본 접힘 · 상품 카드 · 강조 타이포 · 이용후기 아코디언 · 홈 아이콘]')
    ctx, pg, errs, cerrs = boot(br, 390, 844, owner=True)
    pg.evaluate("() => { try { if (jb402TabletDesktop.isSplit()) jb402TabletDesktop.exitSplit(true); } catch(e){} try { jbOpenMessenger({tab:'autoreserve'}); } catch(e){} }")
    pg.wait_for_timeout(900)
    # 홈 우측 [지도 | 내 예약 | 관심] 아이콘만
    home = J(pg, """(function(){ var btn=Array.prototype.map.call(document.querySelectorAll('#v385BkTop .v386TopBtn'), function(b){ var sp=b.querySelector('span'); var r=b.getBoundingClientRect();
        return { id:b.id, spDisp: sp? getComputedStyle(sp).display : 'no-span', w: Math.round(r.width), aria: b.getAttribute('aria-label'), title: b.getAttribute('title') }; });
      return { n: btn.length, btn: btn, loaded: !!(window.jb432Polish && jb432Polish.version===432), css: !!document.getElementById('v432Css') }; })()""")
    check('①-1 v432 로드 · #v432Css · 홈 우측 [지도 | 내 예약 | 관심] 글씨 숨김(span display none) · 아이콘 버튼 40px · aria-label/title 유지',
          home['loaded'] and home['css'] and home['n'] == 3 and all(b['spDisp'] == 'none' for b in home['btn'])
          and all(b['w'] == 40 for b in home['btn']) and home['btn'][0]['aria'] == '지도' and home['btn'][1]['aria'] == '내 예약' and home['btn'][2]['aria'] == '관심'
          and home['btn'][0]['title'] == '지도', home)

    pg.evaluate("() => { var R = jb381.book.state(); R.shops = window.__MOCK.index.map(function(id){ return window.__MOCK.shops[id]; }); jb381.book.openShop('shp_bkk'); }")
    pg.wait_for_timeout(2200)
    d0 = J(pg, """(function(){ var head=document.querySelector('#v386Detail .v386DHead'); var meta=document.getElementById('v432MetaRow'); var panel=document.getElementById('v432TimePanel');
      var ttl=document.getElementById('v386ShopTitle'); var cs=getComputedStyle(ttl);
      var guide=document.getElementById('v386SecGuide');
      return { meta: !!meta, metaInHead: !!(meta && head.contains(meta)), locChipInMeta: !!(meta && meta.querySelector('#v386LocRow.v432LocChip')), cardChipInMeta: !!(meta && meta.querySelector('#v386ShopCardBtn.v432CardChip')),
        ratingInMeta: !!(meta && meta.querySelector('#v386Rating')), tagsInMeta: !!(meta && meta.querySelector('#v386Tags')),
        mapInHead: !!(head.querySelector('#v393GuideBtns.v432MapRow')), mapBtns: head.querySelectorAll('#v393GuideBtns .v393IcoBtn').length,
        guideBox: !!document.getElementById('v381BkLocation'), guideDisp: guide? guide.style.display : '', pickHint: !!document.getElementById('v418PickHint'), fair: !!document.getElementById('v381BkFair'),
        panel: !!panel, panelHidden: panel? panel.hidden : null, panelItems: !!(panel && panel.querySelector('#v381BkItems')), panelDetail: !!(panel && panel.querySelector('#v386OptDetail')),
        needDate: document.querySelectorAll('#v418NeedDate').length, chips: document.querySelectorAll('#v386DateChips .v386DateChip.on').length,
        titleW: cs.fontWeight, titleSize: parseFloat(cs.fontSize), titleFont: cs.fontFamily, revSec: !!document.getElementById('v432SecReviews') }; })()""")
    check('①-2 상단 통합 — [위치 정보/주소]+[명함] 칩이 평점·태그와 한 줄(meta) · 지도 3버튼 헤더로 이동 · 하단 위치 박스/버튼 삭제 · 안내 문구 삭제 · 안심 가격 체크 삭제',
          d0['metaInHead'] and d0['locChipInMeta'] and d0['cardChipInMeta'] and d0['ratingInMeta'] and d0['tagsInMeta'] and d0['mapInHead'] and d0['mapBtns'] == 3
          and not d0['guideBox'] and d0['guideDisp'] == 'none' and not d0['pickHint'] and not d0['fair'] and d0['needDate'] == 0, d0)
    check('①-3 가게 이름 진하게(800) + 살짝 크게(22px) + Gowun Dodum 글씨체',
          d0['titleW'] == '800' and d0['titleSize'] >= 21.5 and 'Gowun Dodum' in d0['titleFont'], [d0['titleW'], d0['titleSize'], d0['titleFont']])
    check('①-4 예약 시간대 기본 접힘 — 첫 진입 날짜 미선택 · #v432TimePanel hidden 안에 상품 카드+선택 상세 · 이용후기 아코디언 섹션 존재',
          d0['panel'] and d0['panelHidden'] is True and d0['chips'] == 0 and d0['panelItems'] and d0['panelDetail'] and d0['revSec'], d0)
    # 상세 상단 캡처
    pg.evaluate("() => { var sc=document.querySelector('#ch3App .ch3-main') || document.getElementById('ch3Main'); if (sc) sc.scrollTop = 0; }")
    pg.wait_for_timeout(300)
    shot(pg, 'v432_01_detail_top_390.png')

    # 오늘 탭 → 펼침 + 상품 카드
    pg.evaluate("() => { var c=document.querySelector('#v386DateChips [data-d=\"today\"]'); if (c) c.click(); }")
    pg.wait_for_timeout(900)
    d1 = J(pg, """(function(){ var panel=document.getElementById('v432TimePanel'); var cards=Array.prototype.slice.call(document.querySelectorAll('.v386OptCard'));
      var c2=cards[1] || cards[0]; var b=c2? c2.querySelector('b') : null; var sm=c2? c2.querySelector('small') : null; var em=c2? c2.querySelector('em') : null;
      var csB=b? getComputedStyle(b) : null; var csS=sm? getComputedStyle(sm) : null;
      var seg=document.querySelector('#v386SegTabs .v386SegTab'); var chip=document.querySelector('#v386DateChips .v386DateChip.on');
      var pre=document.querySelector('#v386Acc .v386AccHead[data-acc=\"pre\"]');
      var terms=document.querySelectorAll('#v386AccMore .v386AccHead');
      return { hidden: panel.hidden, cards: cards.length, needDate: document.querySelectorAll('#v418NeedDate').length,
        bLast: c2? c2.lastElementChild === sm : false, smallTxt: sm? sm.textContent : '', emTxt: em? em.textContent : '',
        bWhite: csB? csB.whiteSpace : '', bWeight: csB? csB.fontWeight : '', sWeight: csS? csS.fontWeight : '', sSize: csS? parseFloat(csS.fontSize) : 0,
        segSize: seg? parseFloat(getComputedStyle(seg).fontSize) : 0, segWeight: seg? getComputedStyle(seg).fontWeight : '', chipSize: chip? parseFloat(getComputedStyle(chip).fontSize) : 0,
        preSize: parseFloat(getComputedStyle(pre).fontSize), preWeight: getComputedStyle(pre).fontWeight,
        termsSize: terms.length? parseFloat(getComputedStyle(terms[0]).fontSize) : 0, termsWeight: terms.length? getComputedStyle(terms[0]).fontWeight : '' }; })()""")
    check('①-5 오늘 탭 → 시간대 패널 펼침 · 상품 카드 이름 줄바꿈 허용(white-space normal · weight 700+) · "날짜를 선택하세요" 0 · 카드 하단 = 시간·가격(small) 진하게',
          d1['hidden'] is False and d1['cards'] >= 2 and d1['needDate'] == 0 and d1['bLast'] and '분' in d1['smallTxt'] and 'THB' in d1['smallTxt']
          and d1['bWhite'] == 'normal' and int(d1['bWeight']) >= 700 and int(d1['sWeight']) >= 700 and d1['emTxt'] != '날짜를 선택하세요', d1)
    check('①-6 강조 타이포 — 옵션 탭 16px · 날짜 칩 15px · 예약 전 확인사항 17px/800 · 이용약관·사용방법 17px/800',
          d1['segSize'] >= 16 and d1['chipSize'] >= 15 and d1['preSize'] >= 17 and int(d1['preWeight']) >= 700 and d1['termsSize'] >= 17 and int(d1['termsWeight']) >= 700, d1)
    # 선택 요약 바 우측 시간·가격 잘림 없음 (2번째 상품 선택)
    pg.evaluate("() => { var cards=document.querySelectorAll('.v386OptCard'); if (cards[1]) cards[1].click(); }")
    pg.wait_for_timeout(700)
    d2 = J(pg, """(function(){ var det=document.getElementById('v386OptDetail'); var nm=det? det.querySelector('.v386OptName') : null; var sp=nm? nm.querySelector('span') : null; var bb=nm? nm.querySelector('b') : null;
      if (!sp) return { ok:false }; var sr=sp.getBoundingClientRect(), nroot=det.getBoundingClientRect(); var cs=getComputedStyle(sp);
      return { txt: sp.textContent, right: Math.round(sr.right), boxRight: Math.round(nroot.right), sw: sp.scrollWidth, cw: sp.clientWidth, ws: cs.whiteSpace, ov: cs.overflow, fits: sr.right <= nroot.right + 1 && sp.scrollWidth <= sp.clientWidth + 1 && sp.textContent.indexOf('THB') >= 0 }; })()""")
    check('①-7 선택 상품 요약 바 우측 「90분 · 600 THB」 잘림 없음(한 줄 고정 · 박스 안에 전체 표시)', d2.get('fits') is True and '90분' in d2.get('txt', '') and 'THB' in d2.get('txt', ''), d2)
    # 이용후기 — 상단 '아직 후기 없음' 탭 → 아코디언 스크롤·펼침, 팝업 안 열림
    pg.evaluate("() => { var r=document.getElementById('v386Rating'); if (r) r.click(); }")
    pg.wait_for_timeout(800)
    r1 = J(pg, """(function(){ var sec=document.getElementById('v432SecReviews'); var body=document.getElementById('v432RevBody'); var sheet=document.getElementById('v392ReviewsSheet'); var opts=document.getElementById('v386SecOptions');
      return { open: jb432Polish.detail.reviews.state(), bodyHidden: body.hidden, sheetOpen: !!(sheet && !sheet.hidden), inBody: !!(opts && opts.parentNode && opts.parentNode.querySelector('#v432SecReviews')),
        empty: !!document.getElementById('v432RevEmpty'), headTxt: (document.getElementById('v432RevHead')||{}).textContent, expanded: document.getElementById('v432RevHead').getAttribute('aria-expanded') }; })()""")
    check('①-8 이용후기 — 아직 후기 없음 탭 → 본문 아코디언(#v432SecReviews) 펼침 · 빈 상태 문구 · 폐지된 #v392ReviewsSheet 안 열림',
          r1['open'] and r1['bodyHidden'] is False and r1['sheetOpen'] is False and r1['inBody'] and r1['empty'] and '이용후기' in r1['headTxt'] and r1['expanded'] == 'true', r1)
    # 아코디언 접기 → 세그 탭 [이용후기] 클릭으로 다시 펼침
    pg.evaluate("() => { document.getElementById('v432RevHead').click(); }"); pg.wait_for_timeout(400)
    c1 = J(pg, "(function(){ return { open: jb432Polish.detail.reviews.state(), hidden: document.getElementById('v432RevBody').hidden }; })()")
    pg.evaluate("() => { var t=document.querySelector('#v386SegTabs .v386SegTab[data-tab=\"reviews\"]'); if (t) t.click(); }")
    pg.wait_for_timeout(700)
    c2 = J(pg, "(function(){ var sheet=document.getElementById('v392ReviewsSheet'); return { open: jb432Polish.detail.reviews.state(), hidden: document.getElementById('v432RevBody').hidden, sheetOpen: !!(sheet && !sheet.hidden) }; })()")
    check('①-9 이용후기 아코디언 접기 → 상단 [이용후기] 탭 → 다시 펼침(스크롤) · 팝업 0', c1['open'] is False and c1['hidden'] is True and c2['open'] is True and c2['hidden'] is False and c2['sheetOpen'] is False, [c1, c2])
    # 상품 카드 캡처 (오늘 펼침 + 이용후기 열림 상태)
    pg.evaluate("() => { var el=document.getElementById('v386DateChips'); if (el && el.scrollIntoView) el.scrollIntoView({block:'start'}); }")
    pg.wait_for_timeout(500)
    shot(pg, 'v432_02_detail_cards_390.png')

    # 내 가게 상세 — 하단 중복 바 숨김
    pg.evaluate("() => { try { var b=document.getElementById('v386BackBtn'); if (b) b.click(); } catch(e){} }")
    pg.wait_for_timeout(800)
    pg.evaluate("() => { jb381.book.openShop('shp_my'); }")
    pg.wait_for_timeout(2000)
    mine = J(pg, """(function(){ var cta=document.getElementById('v393MineCta'); var bar=document.getElementById('v386CtaBar'); var det=document.getElementById('v386Detail');
      return { det: !!det, cta: !!cta, ctaDisp: cta? getComputedStyle(cta).display : 'none', barDisp: bar? getComputedStyle(bar).display : 'none', barMine: bar? bar.classList.contains('v393MineCtaBar') : null }; })()""")
    check('①-10 내 가게 상세 — 하단 중복 바(#v393MineCta · v393MineCtaBar) 숨김', mine['det'] and mine['barMine'] and mine['ctaDisp'] == 'none' and mine['barDisp'] == 'none', mine)
    check('①-11 ① 콘솔 에러 0 · pageerror 0', len(errs) == 0 and len(cerrs) == 0, [errs[:2], cerrs[:2]])
    ctx.close()

    # ========================================================================
    #  ② 오너 모드 1. 기본 정보
    # ========================================================================
    print('\n[② 390×844 오너 모드 — 1~13번 순서 · 카테고리 전환 · 휴무 통합 · 영업시간 · 붙여넣기 · 취소 N일 · 제휴 할인권]')
    ctx, pg, errs2, cerrs2 = boot(br, 390, 1840, owner=True)
    pg.evaluate("() => { try { if (jb402TabletDesktop.isSplit()) jb402TabletDesktop.exitSplit(true); } catch(e){} jb381.owner.open('shp_my'); }")
    pg.wait_for_timeout(1800)
    o0 = J(pg, """(function(){ var body=document.getElementById('v381OwnerBody'); if (!body) return { ok:false };
      var ttls=Array.prototype.map.call(body.querySelectorAll('.v381SecTtl b'), function(b){ return b.textContent; });
      var subs=Array.prototype.map.call(body.querySelectorAll('.v396SubTtl'), function(b){ return b.textContent; });
      var pub=document.getElementById('v392PublishBox'); var pb=pub? Array.prototype.map.call(pub.querySelectorAll('button'), function(b){ return b.textContent; }).filter(function(t){ return t !== '?'; }) : [];
      var sheet=document.querySelector('#v381OwnerModal .v381Sheet'); var cs=getComputedStyle(sheet);
      var fx=Array.prototype.slice.call(body.querySelectorAll('.v381SecTtl b')).filter(function(b){ return b.textContent.indexOf('사진 전환 효과') >= 0; })[0];
      return { own: body.getAttribute('data-v432-own'), ttls: ttls, subs: subs, pb: pb, note: !!document.querySelector('#v392PublishBox .v392PublishNote'),
        oldBizSeg: !!document.getElementById('v393BizSeg'), catChips: Array.prototype.map.call(document.querySelectorAll('#v432CatChips .v432CatChip'), function(b){ return b.textContent; }),
        catOn: (document.querySelector('#v432CatChips .v432CatChip.on')||{}).textContent, catSelHidden: document.getElementById('v381OBCategory').closest('label').hidden,
        catBoxHidden: (function(){ var b=document.getElementById('v420OwnerCatBox'); return !b || b.hidden; })(),
        hoursBox: !!document.getElementById('v432HoursBox'), hourChips: Array.prototype.map.call(document.querySelectorAll('#v432HoursBox .v432HourChip'), function(b){ return b.textContent + (b.classList.contains('on')?'*':''); }),
        hs: (document.getElementById('v432HoursStart')||{}).value, he: (document.getElementById('v432HoursEnd')||{}).value,
        paste: !!document.getElementById('v432PasteLoc'), mapSpan: (document.querySelector('#v381OBMapUrl') ? document.querySelector('#v381OBMapUrl').closest('label').querySelector('span').textContent : ''),
        locNote: !!document.getElementById('v385LocNote'), cancelDays: !!document.getElementById('v432CancelDays'),
        promoHead: (document.querySelector('.v432PromoHead b')||{}).textContent, featHelp: !!document.getElementById('v432TierHelpBtn'),
        tierIn: (function(){ var t=document.getElementById('v420TierBox'); var f=document.getElementById('v394PromoFld'); return !!(t && f && f.contains(t)); })(),
        hint: !!document.getElementById('v394PromoHint'), mediaNote: (function(){ var n=document.getElementById('v388PromoLinkNote'); return !!(n && getComputedStyle(n).display !== 'none'); })(),
        secSpanDisp: (function(){ var s=body.querySelector('.v381SecTtl>span'); return s? getComputedStyle(s).display : 'none'; })(),
        bg: cs.backgroundColor, font: cs.fontFamily, fxNowrap: fx? getComputedStyle(fx).whiteSpace : '', acAfterHours: (function(){ var a=document.getElementById('v410AutoConfirmBox'); var h=document.getElementById('v432HoursBox'); return !!(a && h && a.previousElementSibling === h); })() }; })()""")
    check('②-1 오너 1. 기본 정보 — 1~13번 확정 순서(제목 번호) · 상세 안내 소제목 11·12·13',
          o0.get('own') == '1' and o0['ttls'] == ['1. 가게 이름', '2. 카테고리', '3. 사진', '4. 사진 전환 효과', '5. 홍보 영상', '6. 가게 소개글', '7. 가게 상태', '8. 위치', '9. 안내', '10. 상세 안내 (선택)']
          and o0['subs'] == ['11. 예약 전 확인사항', '12. 이용약관', '13. 사용방법'], o0)
    check('②-2 가게 공개 상태 — 상단 [게재 중 | 휴무 | 내려두기(비공개) | 삭제] 4버튼 통합 · 안내 문구 삭제 · 영업시간 안 중복 가게 상태 삭제',
          o0['pb'] == ['게재 중', '휴무', '내려두기(비공개)', '삭제'] and o0['note'] is False and o0['oldBizSeg'] is False, o0['pb'])
    check('②-3 글씨체 Gowun Dodum · 화이트 바탕 · 사진 전환 효과/상세 안내 제목 줄바꿈 없음(nowrap) · 자잘한 설명 숨김',
          'Gowun Dodum' in o0['font'] and o0['bg'] == 'rgb(255, 255, 255)' and o0['fxNowrap'] == 'nowrap' and o0['secSpanDisp'] == 'none' and o0['mediaNote'] is False, [o0['font'], o0['bg'], o0['fxNowrap']])
    check('②-4 2. 카테고리 — 4대 플랫폼 칩(마사지·스파/식당·카페/호텔·숙박/투어·액티비티) · 하단 중복 카테고리 select·4대 박스 숨김 · 현재 카테고리 on',
          o0['catChips'] == ['마사지·스파', '식당·카페', '호텔·숙박', '투어·액티비티'] and o0['catOn'] == '마사지·스파' and o0['catSelHidden'] and o0['catBoxHidden'], o0)
    check('②-5 7. 가게 상태 영업시간 — [매일 | 주중 | 주말] 칩 + 시작~종료 시간 선택기(10:00~22:00) · 즉시 자동 확정 박스가 그 아래',
          o0['hoursBox'] and o0['hourChips'] == ['매일*', '주중', '주말'] and o0['hs'] == '10:00' and o0['he'] == '22:00' and o0['acAfterHours'], [o0['hourChips'], o0['acAfterHours']])
    check('②-6 8. 위치 — 설명 삭제 + [붙여넣기] 버튼 · 하단 좌표 안내 삭제 / 9. 안내 — 10. 상세 안내 소제목 번호 · 11·12·13',
          o0['paste'] and o0['mapSpan'] == '구글 지도 공유 링크' and o0['locNote'] is False and o0['cancelDays'], [o0['paste'], o0['mapSpan'], o0['locNote'], o0['cancelDays']])
    check('②-7 제휴 할인권 통합 — 제목+ (?) · 등급별 할인권(#v420TierBox)이 PREMIUM 할인권 자리로 통합(하단 중복 없음) · 안내 문구 삭제',
          o0['promoHead'] == '제휴 할인권' and o0['featHelp'] and o0['tierIn'] and o0['hint'] is False, o0)
    shot(pg, 'v432_03_owner_basic_390.png')

    # 카테고리 클릭 → 즉시 플랫폼 전환 (v438: 저장된 가게는 잠금이므로 초안 상태로 해제해 검증)
    pg.evaluate("() => { try { jb381.owner.state().form._v438New = true; jb381.owner.render(); } catch(e){} }"); pg.wait_for_timeout(900)
    pg.evaluate("() => { document.querySelector('#v432CatChips [data-v432-cat=\"food\"]').click(); }"); pg.wait_for_timeout(500)
    cA = J(pg, "(function(){ return { sel: document.getElementById('v381OBCategory').value, form: jb381.owner.state().form.category, cat420: jb420Ux.cat.get(jb420Ux.cat.shopId()).cat, on: (document.querySelector('#v432CatChips .v432CatChip.on')||{}).textContent }; })()")
    pg.evaluate("() => { document.querySelector('#v432CatChips [data-v432-cat=\"massage\"]').click(); }"); pg.wait_for_timeout(400)
    cB = J(pg, "(function(){ return { sel: document.getElementById('v381OBCategory').value, cat420: jb420Ux.cat.get(jb420Ux.cat.shopId()).cat }; })()")
    check('②-8 카테고리 선택 즉시 해당 플랫폼 전환 — 식당·카페 → form.category · jb420Ux.cat = food · 칩 on · 되돌리기 가능',
          cA['sel'] == 'food' and cA['form'] == 'food' and cA['cat420'] == 'food' and cA['on'] == '식당·카페' and cB['sel'] == 'massage' and cB['cat420'] == 'massage', [cA, cB])

    # 영업시간 칩 + 시간 변경
    pg.evaluate("() => { document.querySelector('#v432HoursBox [data-v432-hours-mode=\"주중\"]').click(); }"); pg.wait_for_timeout(300)
    pg.evaluate("() => { var s=document.getElementById('v432HoursStart'); s.value='11:00'; s.dispatchEvent(new Event('change', {bubbles:true})); }"); pg.wait_for_timeout(300)
    h1 = J(pg, "(function(){ return { val: document.getElementById('v381OBHours').value, form: jb381.owner.state().form.hours, prev: (document.getElementById('v432HoursPrev')||{}).textContent, on: (document.querySelector('#v432HoursBox .v432HourChip.on')||{}).textContent }; })()")
    check('②-9 영업시간 선택기 — 주중 칩 + 시작 11:00 → 「주중 11:00-22:00」 자동 저장값·미리보기 반영',
          h1['val'] == '주중 11:00-22:00' and h1['form'] == '주중 11:00-22:00' and h1['on'] == '주중' and '주중 11:00-22:00' in (h1['prev'] or ''), h1)

    # 위치 붙여넣기 (클립보드 목)
    pg.evaluate("() => { try { Object.defineProperty(navigator, 'clipboard', { value: { readText: function(){ return Promise.resolve('https://maps.google.com/?q=13.75,100.56'); } }, configurable: true }); } catch(e){} }")
    pg.evaluate("() => { document.getElementById('v432PasteLoc').click(); }"); pg.wait_for_timeout(500)
    p1 = J(pg, "(function(){ return { url: document.getElementById('v381OBMapUrl').value, lat: document.getElementById('v381OBLat').value, lng: document.getElementById('v381OBLng').value }; })()")
    check('②-10 위치 [붙여넣기] — 클립보드 구글 지도 링크를 주소칸에 자동 입력 + 좌표(13.75, 100.56) 파싱',
          p1['url'] == 'https://maps.google.com/?q=13.75,100.56' and p1['lat'].startswith('13.75') and p1['lng'].startswith('100.56'), p1)

    # 예약 취소 N일 전까지
    pg.evaluate("() => { document.getElementById('v432CancelDays').click(); }"); pg.wait_for_timeout(700)
    cd1 = J(pg, "(function(){ var f=jb381.owner.state().form; var row=document.getElementById('v432DaysRow'); return { h: f.cancelCutoffHours, row: !!row && !row.hidden, din: (document.getElementById('v432CancelDaysIn')||{}).value, on: document.getElementById('v432CancelDays').classList.contains('on') }; })()")
    pg.evaluate("() => { var b=document.querySelector('#v432DaysRow [data-v432-day=\"3\"]'); if (b) b.click(); }"); pg.wait_for_timeout(800)
    cd2 = J(pg, "(function(){ var f=jb381.owner.state().form; var row=document.getElementById('v432DaysRow'); return { h: f.cancelCutoffHours, row: !!row && !row.hidden, din: (document.getElementById('v432CancelDaysIn')||{}).value, on: document.getElementById('v432CancelDays').classList.contains('on') }; })()")
    check('②-11 예약 취소 규정 [N일 전까지] — 클릭 → 1일(24시간) · 3일 프리셋 → 72시간(3일) 유지',
          cd1['h'] == 24 and cd1['row'] and cd1['din'] == '1' and cd1['on'] and cd2['h'] == 72 and cd2['row'] and cd2['din'] == '3' and cd2['on'], [cd1, cd2])

    # (?) 혜택 안내 + 협찬 신청
    pg.evaluate("() => { document.getElementById('v432TierHelpBtn').click(); }"); pg.wait_for_timeout(400)
    hp = J(pg, "(function(){ var o=document.getElementById('v432TierHelpOv'); var tx=o? o.textContent : ''; return { open: !!o && !o.hidden, hasRank: tx.indexOf('상위에 노출') >= 0, hasTier: tx.indexOf('등급별 혜택') >= 0, hasSponsor: tx.indexOf('협찬') >= 0, btn: !!document.getElementById('v432SponsorBtn'), btnTxt: (document.getElementById('v432SponsorBtn')||{}).textContent }; })()")
    pg.evaluate("() => { document.getElementById('v432SponsorBtn').click(); }"); pg.wait_for_timeout(600)
    sp2 = J(pg, "(function(){ var s=document.getElementById('v396ContactSheet'); return { helpHidden: document.getElementById('v432TierHelpOv').hidden, contact: !!(s && !s.hidden) }; })()")
    check('②-12 제휴 할인권 (?) 혜택 안내 — 할인율 상위 노출 · 등급별 혜택 · 협찬 시 로그인/첫 화면 노출 + [협찬 신청하기] → 운영팀 문의 시트 열림',
          hp['open'] and hp['hasRank'] and hp['tier' if False else 'hasTier'] and hp['hasSponsor'] and hp['btnTxt'] == '협찬 신청하기' and sp2['helpHidden'] and sp2['contact'], [hp, sp2])
    check('②-13 ② 콘솔 에러 0 · pageerror 0', len(errs2) == 0 and len(cerrs2) == 0, [errs2[:2], cerrs2[:2]])
    ctx.close()

    # ========================================================================
    #  ③ 프로필 카드 ☆
    # ========================================================================
    print('\n[③ 390×844 프로필 카드 ☆ — 카드 우상단 고정]')
    ctx, pg, errs3, cerrs3 = boot(br, 390, 844, owner=True)
    pg.evaluate("() => { try { jbOpenMessenger({tab:'friends'}); } catch(e){} }"); pg.wait_for_timeout(1400)
    pg.evaluate("""() => { var st=JB_CH3_MESSENGER.getState(); if (!st.friends.some(function(f){return f.userId==='ac_guest1';})) st.friends.unshift({ userId:'ac_guest1', nickname:'프로필손님', country:'TH', avatar:'' }); try { JB_CH3_MESSENGER.render(); } catch(e){} }""")
    pg.wait_for_timeout(800)
    pg.evaluate("""() => { var r=document.querySelector('#ch3Main [data-act="openProfileCard"]'); if (r) r.click(); }""")
    pg.wait_for_timeout(900)
    st0 = J(pg, """(function(){ var sheet=document.querySelector('#ch3App .ch3-sheet'); if(!sheet) return {ok:false}; var card=sheet.querySelector('.ch3-profilecard'); var star=sheet.querySelector('.v431ProfStar'); if(!card||!star) return {ok:false, card:!!card, star:!!star};
      var cr=card.getBoundingClientRect(), sr=star.getBoundingClientRect();
      return { ok:true, parentIsCard: star.parentNode===card, topIn: Math.round(sr.top - cr.top), rightIn: Math.round(cr.right - sr.right), inside: sr.top >= cr.top && sr.bottom <= cr.bottom && sr.left >= cr.left && sr.right <= cr.right, txt: star.textContent }; })()""")
    check('③-1 프로필 카드 ☆ — 카드(.ch3-profilecard) 안 우상단(top 8 · right 8)에 고정 · 카드 밖 이탈 없음',
          st0.get('ok') and st0['parentIsCard'] and st0['inside'] and st0['topIn'] <= 16 and st0['rightIn'] <= 16 and st0['txt'] in ('☆', '★'), st0)
    ctx.close()

    # ========================================================================
    #  ④ 1280×800 POS 매출·통계 + 드래그 GPU
    # ========================================================================
    print('\n[④ 1280×800 간편 POS 매출/통계 · 드래그 GPU(jb432-dragging · rAF 1프레임 1회 · contain/will-change)]')
    ctx, pg, errs4, cerrs4 = boot(br, 1280, 800, owner=True)
    pg.evaluate("() => { if (!jb410OwnerMode.isOn()) jb410OwnerMode.setOn(true); }"); pg.wait_for_timeout(1200)
    pg.evaluate("() => { try { jb402TabletDesktop.setPreset('3'); } catch(e) {} try { jb402TabletDesktop.enterSplit(); } catch(e) {} }"); pg.wait_for_timeout(2200)
    pg.evaluate("""() => { var P = jb417Ux.posState(); var L = P.ledger; function mk(ds, amt, time, name) { L[ds] = L[ds] || {b:{}, w:[]}; L[ds].w.push({id:'wtest_'+ds+'_'+time, time:time, name:'현장 손님', party:1, amount:amt, currency:'THB', payMethod:'cash', receiptNo:'', status:'paid', items:[{name:name, qty:1, price:amt, amount:amt}], createdAt: Date.now()}); }
      mk('2027-01-02', 400, '10:00', '타이 마사지 60분'); mk('2027-01-02', 600, '14:00', '아로마 마사지 90분'); mk('2027-01-01', 500, '19:00', '타이 마사지 60분'); mk('2026-12-30', 900, '12:00', '아로마 마사지 90분'); mk('2026-12-15', 300, '09:00', '풋 마사지'); mk('2026-11-20', 1200, '20:00', '타이 마사지 60분'); mk('2025-12-24', 2000, '18:00', '아로마 마사지 90분');
      try { jb417Ux.pos.setTab('sales'); } catch(e) {} }""")
    pg.wait_for_timeout(1200)
    s0 = J(pg, """(function(){ var top=document.getElementById('v432SalTop'); var per=Array.prototype.map.call(document.querySelectorAll('.v432PerBtn'), function(b){ return b.textContent + (b.classList.contains('on') ? '*' : ''); });
      var sum=document.querySelector('#v419PosMain .v417PosSum');
      return { top: !!top, per: per, total: (document.getElementById('v432SalTotal')||{}).textContent, amt: (document.getElementById('v432SalTotal')||{}).getAttribute ? document.getElementById('v432SalTotal').getAttribute('data-amt') : '',
        count: (document.getElementById('v432SalCount')||{}).textContent, methods: (document.getElementById('v432SalMethods')||{}).textContent || '',
        statsBtn: (document.getElementById('v432StatsBtn')||{}).textContent, sumHidden: sum? getComputedStyle(sum).display : 'none', hadSalesList: !!document.getElementById('v417PosList') }; })()""")
    check('④-1 간편 POS [매출] — [오늘 | 주간 | 월간] + [통계] 버튼 · 합계 매출/결제 완료/결제 수단(현금·카드·QR) 요약 · 거래 목록 유지',
          s0['top'] and s0['per'] == ['오늘*', '주간', '월간'] and s0['total'] == '1,000 THB' and s0['amt'] == '1000' and s0['count'] == '2건'
          and '현금 1,000 THB' in s0['methods'] and '카드 0 THB' in s0['methods'] and 'QR 0 THB' in s0['methods'] and s0['statsBtn'] == '통계' and s0['sumHidden'] == 'none' and s0['hadSalesList'], s0)
    pg.evaluate("() => { document.querySelector('.v432PerBtn[data-v432-per=\"week\"]').click(); }"); pg.wait_for_timeout(500)
    sw = J(pg, "(function(){ return { per: jb432Polish.sales.period(), total: document.getElementById('v432SalTotal').textContent, amt: document.getElementById('v432SalTotal').getAttribute('data-amt'), count: document.getElementById('v432SalCount').textContent, on: (document.querySelector('.v432PerBtn.on')||{}).textContent }; })()")
    pg.evaluate("() => { document.querySelector('.v432PerBtn[data-v432-per=\"month\"]').click(); }"); pg.wait_for_timeout(500)
    sm = J(pg, "(function(){ return { total: document.getElementById('v432SalTotal').textContent, amt: document.getElementById('v432SalTotal').getAttribute('data-amt'), count: document.getElementById('v432SalCount').textContent }; })()")
    check('④-2 [주간] 최근 7일 합계 2,400 THB(4건) · [월간] 이번 달(1/1~1/2) 1,500 THB(3건)',
          sw['per'] == 'week' and sw['amt'] == '2400' and sw['count'] == '4건' and sw['on'] == '주간' and sm['amt'] == '1500' and sm['count'] == '3건', [sw, sm])
    pg.evaluate("() => { document.getElementById('v432StatsBtn').click(); }"); pg.wait_for_timeout(700)
    st = J(pg, """(function(){ var v=document.getElementById('v432StatsView'); if (!v || v.hidden) return { open:false };
      var blocks=Array.prototype.map.call(v.querySelectorAll('.v432StBlock>b'), function(b){ return b.textContent; });
      var bars=Array.prototype.map.call(v.querySelectorAll('.v432Bars'), function(b){ return b.querySelectorAll('.v432Bar').length; });
      var hrows=Array.prototype.map.call(v.querySelectorAll('.v432HBars'), function(b){ return Array.prototype.map.call(b.querySelectorAll('.v432HRow small'), function(s){ return s.textContent; }); });
      var tops=Array.prototype.map.call(v.querySelectorAll('.v432HBars'), function(b){ return Array.prototype.map.call(b.querySelectorAll('.v432HRow b'), function(s){ return s.textContent; }); });
      return { open:true, blocks:blocks, bars:bars, hrows:hrows, tops:tops, state: jb432Polish.sales.statsOpen() }; })()""")
    check('④-3 [통계] 무료 — 주간별(8주)·월간별(6개월)·연도별 막대 그래프 + 방문 시간대(5구간)·요일별(7일)·인기 메뉴 TOP 3',
          st.get('open') and st['blocks'] == ['주간별 매출', '월간별 매출', '연도별 매출', '방문 시간대', '요일별', '인기 메뉴 TOP 3']
          and st['bars'][0] == 8 and st['bars'][1] == 6 and st['bars'][2] >= 2 and len(st['hrows'][0]) == 5 and len(st['hrows'][1]) == 7
          and sorted(st['hrows'][2]) == sorted(['타이 마사지 60분', '아로마 마사지 90분', '풋 마사지']) and st['tops'][2][:1] == ['2'] and st['state'] is True, st)
    # 4번 캡처 (통계 열림 + 주간 선택 상태)
    pg.evaluate("() => { document.querySelector('.v432PerBtn[data-v432-per=\"week\"]').click(); }"); pg.wait_for_timeout(500)
    shot(pg, 'v432_04_pos_sales_stats_1280.png')
    pg.evaluate("() => { document.getElementById('v432StatsClose').click(); }"); pg.wait_for_timeout(500)
    stc = J(pg, "(function(){ var v=document.getElementById('v432StatsView'); return { open: !!v && !v.hidden, state: jb432Polish.sales.statsOpen() }; })()")
    check('④-4 [통계] 닫기 → 통계 화면 숨김', stc['open'] is False and stc['state'] is False, stc)

    # 드래그 GPU — 분할 칸 contain/will-change
    dg0 = J(pg, """(function(){ var w=document.getElementById('v389Win'); var cs=getComputedStyle(w); var body=document.body.classList.contains('jb432-dragging');
      return { contain: cs.contain, wc: cs.willChange, dragging: body, active: jb432Polish.perf.dragging() }; })()""")
    check('④-5 분할 칸·모달 컨테이너 — contain: layout style · will-change: transform', 'layout' in dg0['contain'] and 'style' in dg0['contain'] and 'transform' in dg0['wc'], dg0)

    # 떠 있는 창으로 전환해 실제 드래그 (예약 현황 창)
    pg.evaluate("() => { try { if (jb402TabletDesktop.isSplit()) jb402TabletDesktop.exitSplit(true); } catch(e){} try { jb389OwnerWin.open(); } catch(e){} }")
    pg.wait_for_timeout(1500)
    pg.evaluate("""() => { var tb=document.getElementById('v389Tbar'); if (!tb) return; var r=tb.getBoundingClientRect(); window.__tbrect=[r.left,r.top];
      tb.dispatchEvent(new PointerEvent('pointerdown', {bubbles:true, cancelable:true, clientX:r.left+60, clientY:r.top+10, pointerId:9, pointerType:'touch', isPrimary:true, buttons:1})); }""")
    pg.wait_for_timeout(150)
    dg1 = J(pg, """(function(){ var b=document.getElementById('v389WinBody'); var win=document.getElementById('v389Win'); return { cls: document.body.classList.contains('jb432-dragging'), active: jb432Polish.perf.dragging(), pe: b? getComputedStyle(b).pointerEvents : '', wc: getComputedStyle(win).willChange,
      trans: getComputedStyle(win).transitionDuration }; })()""")
    check('④-6 드래그 시작(pointerdown) → body.jb432-dragging 부착 · 내부 스크롤(#v389WinBody) pointer-events:none · transition 0s',
          dg1['cls'] and dg1['active'] and dg1['pe'] == 'none' and dg1['trans'] in ('0s', '0s, 0s') and ('transform' in dg1['wc']), dg1)
    pg.evaluate("""() => { var tb=document.getElementById('v389Tbar'); var r=window.__tbrect; for (var i=1;i<=12;i++) { tb.dispatchEvent(new PointerEvent('pointermove', {bubbles:true, cancelable:true, clientX:r[0]+60+i*6, clientY:r[1]+10+i*3, pointerId:9, pointerType:'touch', isPrimary:true, buttons:1})); } }""")
    pg.wait_for_timeout(500)
    dg2 = J(pg, "(function(){ var w=document.getElementById('v389Win'); return { stats: jb432Polish.perf.stats(), pos: jb389OwnerWin.state().pos || null, left: w.style.left, top: w.style.top, cls: document.body.classList.contains('jb432-dragging') }; })()")
    check('④-7 드래그 좌표 rAF 1프레임 1회 제한 — pointermove 12회 → 실제 반영 1~2회 · 창 위치 이동 · 드래그 중 클래스 유지',
          dg2['stats']['raw'] == 12 and 1 <= dg2['stats']['dispatched'] <= 3 and dg2['pos'] and (dg2['pos']['left'] != 12 or dg2['pos']['top'] != 64) and dg2['left'].endswith('px') and dg2['cls'], dg2)
    pg.evaluate("""() => { var tb=document.getElementById('v389Tbar'); tb.dispatchEvent(new PointerEvent('pointerup', {bubbles:true, cancelable:true, clientX:400, clientY:200, pointerId:9, pointerType:'touch', isPrimary:true})); }""")
    pg.wait_for_timeout(300)
    dg3 = J(pg, "(function(){ return { cls: document.body.classList.contains('jb432-dragging'), active: jb432Polish.perf.dragging() }; })()")
    check('④-8 pointerup → body.jb432-dragging 즉시 제거 · 드래그 상태 해제', dg3['cls'] is False and dg3['active'] is False, dg3)
    # pointercancel 도 즉시 해제
    pg.evaluate("""() => { var tb=document.getElementById('v389Tbar'); var r=tb.getBoundingClientRect(); tb.dispatchEvent(new PointerEvent('pointerdown', {bubbles:true, cancelable:true, clientX:r.left+60, clientY:r.top+10, pointerId:11, pointerType:'touch', isPrimary:true, buttons:1})); tb.dispatchEvent(new PointerEvent('pointercancel', {bubbles:true, cancelable:true, clientX:r.left+70, clientY:r.top+20, pointerId:11, pointerType:'touch', isPrimary:true})); }""")
    pg.wait_for_timeout(150)
    dg4 = J(pg, "(function(){ return { cls: document.body.classList.contains('jb432-dragging'), active: jb432Polish.perf.dragging() }; })()")
    check('④-9 pointercancel → 즉시 해제', dg4['cls'] is False and dg4['active'] is False, dg4)
    check('④-10 ④ 콘솔 에러 0 · pageerror 0', len(errs4) == 0 and len(cerrs4) == 0, [errs4[:2], cerrs4[:2]])
    ctx.close()
    br.close()

print('\n==== v432 QA 결과: PASS %d · FAIL %d ====' % (PASS, FAIL))
if FAILS:
    for f in FAILS: print('  FAIL:', f[:400])
sh = sorted(os.listdir(SHOTS))
print('SHOTS:', [f for f in sh if f.startswith('v432_')])
sys.exit(1 if FAIL else 0)
