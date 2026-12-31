#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v420 (1.0.220 / versionCode 420) QA — 꿀단지 · 특가 · 홍보 게시판 · POS 고급 옵션 · 4대 카테고리 · 142/145/146
  ⓪ 정적 — 버전 1.0.220/420 · 미러 SHA-256 · esprima ES5 · links/privacy 무변경 · index.html 4,289,843 B · v420-loader · Google/FCM 정적
  ① 커뮤니티 — 꿀단지(HoneyWay) 아이콘 · PREMIUM 제거 · 실제 HoneyWay 오픈 · 업체 홍보 아이콘 복구 · 「제휴 특가」→「특가」 개명
        · 2열 사진 카드형 + 직접 글쓰기 없음 · 오너 [특가 신청] (안내 [확인] → 할인율·기간·자동 계산 미리보기 → 운영자 승인 대기)
        · 승인 시 HoneyWay + 특가 탭 + 현지 첫 화면 슬라이드 3곳 게시 · 위치 기반 첫 화면 특가(모국 항공 특가 / 해외 로컬 제휴 특가)
        · 등급별 할인권(일반/PRO/프리미엄) + 상위 호환 + 노출 순위 프리미엄>PRO>일반 + 프리미엄 ON 토스트 "상위 노출이 제공됩니다"
        · 업체 홍보 게시판 단순화(공식 제휴 문의 · [← 돌아가기] 제목 [작은 검색창] [글쓰기] · 준수사항 확인창 내부 · 연락처 4택 1 · 2열 카드 + 대형 제휴사 지그재그)
  ② POS 메뉴 추가 고급 옵션 — soldOut · hidden · tileColor(10색 대문자) · showCustomer · imageUrl(검증) · durationMin → ownerShopPatch
        · 타일 색상 반영 · showCustomer=false / hidden=true 고객 공개 메뉴 숨김 · 편집
  ③ 4대 카테고리별 오너 플랫폼 — 투어·액티비티 / 마사지 / 호텔 중소형 / 식당 · 카테고리별 특화 필드 · 식당 ESC/POS 80mm stub · 다중 테이블 태블릿 준비
  ④ 142번 — 오너 계정 최초 자동 ON · 수동 '1'/'0' 기억 · 오너 모드 ON 상단 프로필 사진 자리 → ON/OFF 토글 · OFF 아바타 탭 → [오너 모드 켜기]
     145번 — 도크 ON 내부 ch3 하단 밀착 · #v402Dock env(safe-area-inset-bottom) 이중 여백 정리
     146번 — [하루 브리핑 ▸] 파란 제목줄 옆 이동(1줄 삭제) · BeeChat [가게] 1호점 배지를 아바타 쪽으로
  ⑤ (긴급) 3열 세로형 노트 카드 — 간편 POS 메뉴 타일 · 예약 현황 미니 카드 (전체 화면은 더 넓은 열 수)
  ⑥ (긴급) BeeChat [가게] 상단 제목·안내 삭제 + 상태 필터 칩 [전체|새 요청|승인|종료] · 종료 자동 분리
Run:  python3 tests/v420_qa_bundle.py
"""
import hashlib, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
ALERTS = os.path.join(ROOT, 'modules', 'alerts')
SHOTS = '/workspace/work/v420-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = '8a01c2c396bc8ea6f43f74955276c33990873234'   # v419 (main) — v420 출발점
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
def _git(*args): return subprocess.run(['git', '-C', ROOT] + list(args), capture_output=True, text=True, timeout=30).stdout.strip()
def J(pg, js): return json.loads(pg.evaluate("() => JSON.stringify(" + js + ")"))

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — 버전 1.0.220/420 · 미러 SHA · esprima ES5 · links/privacy 무변경 · index.html 4,289,843 B · v420-loader]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
v397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
v347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
v417 = rd(os.path.join(ROOT, 'modules/v417-ux.js'))
v420 = rd(os.path.join(ROOT, 'modules/v420-ux.js'))
v419 = rd(os.path.join(ROOT, 'modules/v419-ux.js'))
v402 = rd(os.path.join(ROOT, 'modules/v402-tablet-desktop.js'))
v410 = rd(os.path.join(ROOT, 'modules/v410-ai.js'))
v411 = rd(os.path.join(ROOT, 'modules/v411-owner-ai.js'))
v389 = rd(os.path.join(ROOT, 'modules/v389-owner-window.js'))

mod_files = sorted([f for f in os.listdir(os.path.join(ROOT, 'modules')) if f.endswith('.js')])
mp3_files = sorted([f for f in os.listdir(ALERTS) if f.endswith('.mp3')])
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
if sha(os.path.join(ROOT, 'privacy.html')) != sha(os.path.join(ASSETS, 'privacy.html')): mism.append('privacy.html')
for f in mod_files:
    if not os.path.exists(os.path.join(ASSETS, 'modules', f)) or sha(os.path.join(ROOT, 'modules', f)) != sha(os.path.join(ASSETS, 'modules', f)): mism.append(f)
for f in mp3_files:
    q = os.path.join(ASSETS, 'modules', 'alerts', f)
    if not os.path.exists(q) or sha(os.path.join(ALERTS, f)) != sha(q): mism.append('alerts/' + f)
for f in ('manifest.json', 'icon-192.png', 'icon-512.png'):
    if not os.path.exists(os.path.join(ASSETS, f)) or sha(os.path.join(ROOT, f)) != sha(os.path.join(ASSETS, f)): mism.append(f)
check('⓪-1 루트↔assets 미러 SHA-256 100%% 일치 — index · privacy · modules/*.js %d개(v420-ux.js 포함) · alerts mp3 %d개 · 불일치 %s' % (len(mod_files), len(mp3_files), mism[:4]),
      not mism and 'v420-ux.js' in mod_files and mp3_files == ['alert-booking.mp3', 'alert-cancel_blocked.mp3', 'alert-cancel_request.mp3', 'alert-inquiry.mp3'], mism[:6])

import esprima
bad_es = []
for f in mod_files:
    try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
    except Exception as e: bad_es.append('%s:%s' % (f, str(e)[:80]))
check('⓪-2 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v420-ux.js 포함 · index.html 인라인에 v420 없음)' % len(mod_files), not bad_es and 'v420-ux.js' not in html, bad_es[:3])
bad_inline = []
for i, b in enumerate(re.findall(r'<script(?![^>]*\bsrc=)(?![^>]*type="text/plain")[^>]*>(.*?)</script>', html, re.S)):
    try: esprima.parseScript(b)
    except Exception as e: bad_inline.append('%d:%s' % (i, str(e)[:80]))
check('⓪-3 index.html 인라인 스크립트 esprima ES5 OK', not bad_inline, bad_inline[:3])

check('⓪-4 build.gradle.kts versionCode 420 · versionName "1.0.220"',
      re.search(r'versionCode\s*=\s*421\b', gradle) is not None and 'versionName = "1.0.221"' in gradle)
check('⓪-5 index.html 1.0.220 — 푸터 2곳 · V265_VERSION 220/420 · ver 폴백 220 · 1.0.219 0회 · 용량 무증가 4,289,843 B (%d B)' % idx_bytes,
      html.count('June bee Version 1.0.221') == 2 and "var V265_VERSION = '1.0.' + '221', V265_VERSION_CODE = 421;" in html
      and "if(!ver) ver = '1.0.' + '221';" in html and '1.0.220' not in html and idx_bytes == 4289843 and idx_bytes <= 4300000)
check('⓪-6 v160 1.0.220 (7) · v349 1.0.220 (7) · v342 1.0.220/420 · v397 fallback 1.0.220',
      v160.count('June bee Version 1.0.221') == 7 and v349.count('June bee Version 1.0.221') == 7
      and "var VERSION = '1.0.221', VERSION_CODE = 421;" in v342 and "return '1.0.221'; }" in v397)
check('⓪-7 v347 v420-loader — v420-ux.js 추가 (index.html 스크립트 줄 무증가)',
      "var files = ['v420-ux.js'];" in v347 and "setAttribute('data-v420-mod', files[i])" in v347)
check('⓪-8 정적 표식 — v420(jb420Ux · HONEYPOT · v420Deals · v420FirstDeal · v420ApplyWarn · jb420PrinterAdapter · TIER_KEYS · v420ShopChips · v366ProfileLine) · v417(tileColor · showCustomer · imageUrl · durationMin · V419_PALETTE · repeat(3) · repeat(4)) · v402(var(--jb-sab) · ch3-tabs padding 4px) · v410(autoOwnerOn) · v411(v420BriefInBar) · v389(v420AvBranch)',
      all(x in v420 for x in ['window.jb420Ux', 'data-v420-honeypot', 'v420Deals', 'v420FirstDeal', 'v420ApplyWarn', 'jb420PrinterAdapter', 'jb420TabletSync', 'v420TierBox', 'v420CatBar', 'v420ShopChips', 'junbeesupport@gmail.com', '선택 사항 (운영자 전용)', '예약 시 예약 요청 문자가 날아가요', '할인율 높은 순 현지 첫 화면 노출', '상위 노출이 제공됩니다'])
      and all(x in v417 for x in ['tileColor', 'showCustomer', 'imageUrl', 'durationMin', 'V419_PALETTE', 'grid-template-columns:repeat(3,minmax(0,1fr))', 'repeat(4,minmax(0,1fr))', 'v419PalBtn', 'data-v419-edit', 'imgUrlOk419', 'normColor419'])
      and 'var(--jb-sab' in v402 and 'html.v402DockOn #ch3App .ch3-tabs{padding-bottom:4px !important}' in v402
      and 'function autoOwnerOn()' in v410 and 'autoOwnerOn();' in v410
      and 'v420BriefInBar' in v411 and 'v389Tbar' in v411
      and 'v420AvBranch' in v389 and "var brChip = (W.owner && it.branch) ? '<em class=\"v396BranchChip v420AvBranch\"" in v389
      and len(re.findall(r'#EF4444.*#F97316.*#F59E0B.*#EAB308.*#22C55E.*#14B8A6.*#3B82F6.*#8B5CF6.*#EC4899.*#64748B', v417)) >= 1)
check('⓪-9 links.html · privacy.html 무변경 (기준 %s)' % BASE_SHA[:8], _git('diff', '--numstat', BASE_SHA, '--', 'links.html', 'privacy.html') == '')
check('⓪-10 Google 로그인/FCM 정적 — v342·v367 beechatGoogleSignIn · MainActivity.kt 브리지 · build.gradle google-services 플러그인 조건부 적용 · 메시징 서비스 선언',
      'beechatGoogleSignIn' in rd(os.path.join(ROOT, 'modules/v367-beechat-auth.js')) and 'beechatGoogleSignIn' in rd(os.path.join(ROOT, 'modules/v342-beechat-native-bridge.js'))
      and 'beechatGoogleSignIn' in rd(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'))
      and 'com.google.gms.google-services' in gradle and 'google-services.json' in gradle and 'com.google.firebase.MESSAGING_EVENT' in rd(os.path.join(ROOT, 'android/app/src/main/AndroidManifest.xml')))
check('⓪-11 v420-ux CSS·코드 표식 — 3열 노트/필터/142/145/146/QR·리셋',
      all(x in v420 for x in ['v420ShopChip', 'v420Filtered', 'CLOSED_ST', '#ch3App .ch3-tabs{padding-bottom:4px !important}', 'v406ShopTabHead', 'v420OwnerToggleBtn', '오너 모드 켜기']) and all(x in v417 for x in ['grid-template-columns:repeat(3,minmax(0,1fr))', 'v419ActReset', 'resetWalkin419', 'v419QrSheet', 'v419CashSheet', 'v419CardNotice', 'onQrWebhookStatus', '카드 단말기 연동 준비 중입니다', '영수증 보내기']))

# ============================================================================
#  공통 하네스 (v419 QA 와 동일 + 영수증 메시지 POST 목)
# ============================================================================
import v413_diet_bench as B
H = B.load_v410_harness()
MOCK_JS = H['MOCK_JS']
POST_OLD = "var mms = p.match(/^\\/booking-rooms\\/([^\\/]+)\\/messages$/);\n    return Promise.resolve(J({ ok:true }));"
POST_NEW = ("var mms = p.match(/^\\/booking-rooms\\/([^\\/]+)\\/messages$/);\n"
            "    if (mms && method === 'POST') {\n"
            "      st.reqs.push({ m:'POST', p:p, body: body });\n"
            "      var rid2 = decodeURIComponent(mms[1]); var rm2 = st.broom[rid2] || (st.broom[rid2] = { seq:0, messages:[] });\n"
            "      rm2.seq = (rm2.seq || 0) + 1;\n"
            "      var msg2 = { id:'bm_post_' + rm2.seq, seq: rm2.seq, at: Date.now(), role:'owner', type:'text', text: String((body && body.text) || '') };\n"
            "      rm2.messages.push(msg2);\n"
            "      return Promise.resolve(J({ ok:true, message: msg2, seq: rm2.seq }));\n"
            "    }\n"
            "    return Promise.resolve(J({ ok:true }));")
if POST_OLD in MOCK_JS:
    MOCK_JS = MOCK_JS.replace(POST_OLD, POST_NEW)

DATE_FIX = "(function(){ try { var OD=Date; var FIX=new OD('2027-01-01T15:30:00+09:00').getTime(); function D(){ if(!(this instanceof D)) return new OD(FIX).toString(); if(arguments.length===0) return new OD(FIX); return new (Function.prototype.bind.apply(OD,[null].concat(Array.prototype.slice.call(arguments))))(); } D.now=function(){ return FIX; }; D.parse=OD.parse; D.UTC=OD.UTC; D.prototype=OD.prototype; window.Date=D; } catch(e){} })();"
BRIDGE_REC = H['BRIDGE'].replace("setBeechatVoiceBasic:()=>true };", "setBeechatVoiceBasic:()=>true, beechatGoogleClientId:()=>'', beechatGoogleSignIn:(c)=>{ window.__signCalls=(window.__signCalls||[]).concat([c]); return true; } };")

def shot(pg, name):
    try: pg.screenshot(path=os.path.join(SHOTS, name))
    except Exception: pass

def boot_ctx(br, w, h, owner=True, date_fix=True, bridge=None):
    ctx = br.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul', color_scheme='light')
    if date_fix: ctx.add_init_script(DATE_FIX)
    ctx.add_init_script(bridge if bridge else H['BRIDGE']); ctx.add_init_script(H['INIT_JS'])
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS); pg.evaluate(H['MOCK2_JS'])
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(H['SEED_FN'], {'owner': owner}); pg.evaluate(H['SEED2_JS'], {'owner': owner})
    if owner:
        pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pg.wait_for_timeout(2500)
    return ctx, pg, errs

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  Context A — 오너 태블릿 1280×800 · 고정 시각 2027-01-01 15:30 KST
    # ========================================================================
    print('\n[⓪-런타임 v420 로드 · 142 자동 ON · 3분할]')
    ctx, pg, errs = boot_ctx(br, 1280, 800, owner=True)
    pg.evaluate("() => { try { if (!jb410OwnerMode.isOn()) jb410OwnerMode.setOn(true); } catch(e) {} }"); pg.wait_for_timeout(3400)
    r0 = J(pg, """(function(){ var o={ v420: !!(window.jb420Ux && jb420Ux.version === 420), css: !!document.getElementById('v420Css'),
        split: jb402TabletDesktop.isSplit(), preset: jb402TabletDesktop.preset(), slots: jb402TabletDesktop.slots.list(), ch3: JB_CH3_MESSENGER.getState().tab, posVis: jb417Ux.posVisible(),
        ownerOn: jb410OwnerMode.isOn(), lsOwner: (function(){ try{ return localStorage.getItem('jb410_owner_mode_on'); }catch(e){ return 'ERR'; } })() };
      return o; })()""")
    check('⓪-런타임 v420-ux 로드 · #v420Css · 오너 3분할 [예약 현황|BeeChat|간편 POS] · BeeChat [가게] · POS 표시 · 오너 모드 ON 유지',
          r0['v420'] and r0['css'] and r0['split'] and r0['preset'] == '3' and r0['slots'] == ['v389', 'ch3', 'pos'] and r0['ch3'] == 'shop' and r0['posVis'] and r0['ownerOn'] is True, r0)

    # ========================================================================
    print('\n[①-a 커뮤니티 아이콘 — 꿀단지(HoneyWay) · 업체 홍보 복구 · 특가 개명]')
    pg.evaluate("""() => { var cm=document.getElementById('v276CommModal'); if (cm) { cm.hidden=false; }
      var g=document.getElementById('v276Grid'); if (g) g.hidden=false; jb420Ux.decorateIcons(); }""")
    pg.wait_for_timeout(300)
    ic0 = J(pg, """(function(){
      var a=document.getElementById('v276IcoAutoReserve'); var p=document.getElementById('v276IcoPromo'); var d=document.getElementById('v276IcoDeals');
      return { pot: !!(a && a.querySelector('[data-v420-honeypot]')), potSvg: !!(a && a.querySelector('svg.v420PotSvg')), prem: !!(a && a.querySelector('.v366commPrem')),
        lab: a ? (a.querySelector('.v276lab')||{}).textContent : '', aria: a ? a.getAttribute('aria-label') : '',
        promo: !!(p && p.querySelector('svg.v420PromoSvg')), promoTxt: p ? p.innerText : '', promoEmoji: p ? (p.querySelector('.v276ico')||{}).textContent.indexOf('🏪') >= 0 : false,
        dealsLab: d ? (d.querySelector('.v276lab')||{}).textContent : '', dealsBadge: (function(){ var sb=d? d.querySelector('.v276soonBadge') : null; return sb? sb.style.display : ''; })() }; })()""")
    check('①-1 #v276IcoAutoReserve — 다크 미니멀 골드 꿀단지 SVG · PREMIUM 배지 제거 · 라벨 HoneyWay · aria "HoneyWay 꿀단지"', ic0['pot'] and ic0['potSvg'] and ic0['prem'] is False and ic0['lab'] == 'HoneyWay' and '꿀단지' in ic0['aria'], ic0)
    check('①-2 업체 홍보 아이콘 정상 복구 — 매장 SVG · 빈 이모지(🏪) 제거 · 라벨 "업체 홍보" · 특가 아이콘 라벨 "특가"(제휴 특가 개명) · 준비 중 배지 숨김',
          ic0['promo'] and ic0['promoEmoji'] is False and '업체 홍보' in ic0['promoTxt'] and ic0['dealsLab'] == '특가' and ic0.get('dealsBadge') == 'none', ic0)
    # 클릭 → 실제 HoneyWay 오픈 (autoReserveSoon 토스트 아님)
    pg.evaluate("() => { try { localStorage.removeItem('jb420_test'); } catch(e){} window.__toastTxt=''; }")
    pg.evaluate("() => { var a=document.getElementById('v276IcoAutoReserve'); if (a) a.click(); }"); pg.wait_for_timeout(1200)
    hw = J(pg, """(function(){ var t=(document.getElementById('v397Toast')||{}).textContent||''; var ch=JB_CH3_MESSENGER.getState(); var p400=null; try { p400=jb400OwnerPip.state(); }catch(e){} return { toast:t, tab:ch.tab, chOpen:ch.open, hw: p400&&p400.hw? p400.hw.state : '', hwWin: !!(window.jb400OwnerPip && jb400OwnerPip.openHoney) }; })()""")
    check('①-3 꿀단지 아이콘 클릭 → 실제 HoneyWay 오픈 (옛 autoReserveSoon 토스트 없음) — tab autoreserve 또는 오너 HoneyWay 창',
          ('자동 예약' not in (hw['toast'] or '') and '업데이트' not in (hw['toast'] or '')) and (hw['tab'] == 'autoreserve' or hw['hw'] == 'open' or hw['hwWin'] is True), hw)
    pg.evaluate("() => { try { jb420Ux.openHoneyWay(); } catch(e){} }"); pg.wait_for_timeout(300)

    print('\n[①-b 특가 탭 — 2열 사진 카드 · 직접 글쓰기 없음 · 위치 기반 첫 화면 전환 · 오너 [특가 신청] · 승인 3곳 게시]')
    pg.evaluate("""() => { var cm=document.getElementById('v276CommModal'); if (cm) cm.hidden=false; window.__MOCK.reqs.length=0;
      try { jb355Deals._setDeals([ {destination:'DAD', price:189000, currency:'krw'}, {destination:'NRT', price:219000, currency:'krw'}, {destination:'BKK', price:265000, currency:'krw'} ]); } catch(e){} }""")
    pg.evaluate("() => { var d=document.getElementById('v276IcoDeals'); if (d) d.click(); }"); pg.wait_for_timeout(700)
    d0 = J(pg, """(function(){ var box=document.getElementById('v420Deals'); var v310=document.getElementById('v310Deals');
      var h4=box? box.querySelector('.v420dHead h4') : null; var txt=box? box.innerText : '';
      return { open: !!(box && !box.hidden), v310hidden: !v310 || v310.hidden, title: h4? h4.textContent : '', mode: (document.getElementById('v420DealSlide')||{}).getAttribute ? document.getElementById('v420DealSlide').getAttribute('data-mode') : '',
        tag: (document.getElementById('v420SlideTag')||{}).textContent||'', txt: txt.slice(0,300), hasWrite: Array.prototype.some.call(box? box.querySelectorAll('button') : [], function(b){ return /글쓰기|작성하기|특가 쓰기/.test(b.textContent||''); }), applyBtn: !!document.getElementById('v420ApplyBtn'),
        gridCols: (function(){ var e=box? box.querySelector('#v420LocalGrid') : null; if(!e) return -1; var g=getComputedStyle(e).gridTemplateColumns||''; var m=g.match(/^repeat\((\d+),/); return m? Number(m[1]) : g.split(' ').filter(Boolean).length; })() }; })()""")
    check('①-4 [특가] 탭 — 제목 "특가" · v310Deals 숨김 · 직접 글쓰기 버튼 없음 · 오너 모드 [특가 신청] 버튼 표시',
          d0['open'] and d0['v310hidden'] and d0['title'] == '특가' and d0['hasWrite'] is False and d0['applyBtn'] is True, d0)
    check('①-5 모국(기본값) 첫 화면 특가 — data-mode="home" · "항공 특가 (오늘 땡처리)" 슬라이드 · 항공 특가 카드 3개',
          d0['mode'] == 'home' and d0['tag'] == '항공 특가 (오늘 땡처리)' and J(pg, "document.querySelectorAll('#v420FlightGrid [data-v420-flight]').length") == 3, d0)
    shot(pg, 'v420_01_deals_home_1280.png')
    _sync = None

    # 오너 [특가 신청] 흐름
    pg.evaluate("() => { var b=document.getElementById('v420ApplyBtn'); if (b) b.click(); }"); pg.wait_for_timeout(450)
    ap0 = J(pg, "(function(){ var w=document.getElementById('v420ApplyWarn'); return { open: !!(w && !w.hidden), txt: w? w.innerText : '' }; })()")
    check('①-6 [특가 신청] 클릭 → 안내 문구 "할인율 높은 순 현지 첫 화면 노출 · 승인 후 게시 · 허위 할인 금지" + [확인] 버튼',
          ap0['open'] and '할인율 높은 순 현지 첫 화면 노출 · 승인 후 게시 · 허위 할인 금지' in ap0['txt'] and '확인' in ap0['txt'], ap0['txt'][:200])
    pg.evaluate("() => { document.getElementById('v420ApplyWarnOk').click(); }"); pg.wait_for_timeout(450)
    ap1 = J(pg, """(function(){ var f=document.getElementById('v420ApplyForm'); if(!f || f.hidden) return { open:false };
      var pct=document.getElementById('v420ApPct'); var per=document.getElementById('v420ApPeriod'); var pv=document.getElementById('v420ApPreview');
      return { open:true, pct: pct? pct.value : '', period: per? per.value : '', periodOpts: per? Array.prototype.map.call(per.options, function(o){ return o.value; }) : [], pv: pv? pv.innerText : '', shop: !!document.getElementById('v420ApShop'), item: !!document.getElementById('v420ApItem'), tier: (document.getElementById('v420ApTierInfo')||{}).innerText||'' }; })()""")
    check('①-7 [확인] → 할인율(%) · 기간 선택 · 기존 가게 메뉴 금액에서 자동 계산 미리보기 (400 THB → 360 THB · 10% · 40 절약)',
          ap1['open'] and ap1.get('pct') == '10' and ap1.get('period') == '7' and '400 THB' in ap1.get('pv', '') and '360 THB' in ap1.get('pv', '') and '40 절약' in ap1.get('pv', '') and ap1.get('shop') and ap1.get('item'), ap1)
    pg.evaluate("() => { document.querySelector('#v420ApPctChips [data-v=\"20\"]').click(); var pe=document.getElementById('v420ApPeriod'); pe.value='14'; pe.dispatchEvent(new Event('change', {bubbles:true})); }"); pg.wait_for_timeout(350)
    ap2 = J(pg, "(function(){ return { pv:(document.getElementById('v420ApPreview')||{}).innerText||'', pct:(document.getElementById('v420ApPct')||{}).value||'', period:(document.getElementById('v420ApPeriod')||{}).value||'' }; })()")
    check('①-8 할인율 20% · 기간 14일 선택 → 미리보기 자동 재계산 (400 → 320 THB · 80 절약 · 2027-01-01 ~ 2027-01-15)',
          '320 THB' in ap2['pv'] and '80 절약' in ap2['pv'] and '2027-01-15' in ap2['pv'] and ap2['pct'] == '20' and ap2['period'] == '14', ap2)
    shot(pg, 'v420_02_apply_form_1280.png')
    pg.evaluate("() => { window.__MOCK.reqs.length=0; document.getElementById('v420ApSubmit').click(); }"); pg.wait_for_timeout(600)
    ap3 = J(pg, """(function(){ var list=jb420Ux.deals.list(); var last=list[0]||{}; var f=document.getElementById('v420ApplyForm');
      var toast=(document.getElementById('v397Toast')||{}).textContent||'';
      return { n:list.length, st:last.status, pct:last.discountPct, sale:last.salePrice, orig:last.origPrice, end:last.endDate, tier:last.tier, formHidden: !f || f.hidden, toast:toast, approvedN: jb420Ux.deals.approved('').length }; })()""")
    check('①-9 신청 → 운영자 승인 대기(pending) · 할인율 20% · 400→320 · 14일 만료일 · 승인 전에는 특가 목록에 없음 · 안내 토스트',
          ap3['n'] >= 1 and ap3['st'] == 'pending' and ap3['pct'] == 20 and ap3['sale'] == 320 and ap3['orig'] == 400 and ap3['end'] == '2027-01-15' and ap3['formHidden'] and ap3['approvedN'] == 0 and '운영자 승인 대기' in ap3['toast'], ap3)
    # 운영자 승인 → 3곳 동시 게시
    pg.evaluate("() => { var l=jb420Ux.deals.list(); window.__dlId=l[0].id; jb420Ux.deals.approve(window.__dlId); }"); pg.wait_for_timeout(700)
    pg.evaluate("() => { var st=JB_CH3_MESSENGER.getState(); st.tab='autoreserve'; st.view='tabs'; JB_CH3_MESSENGER.render(); }"); pg.wait_for_timeout(1100)
    ap4 = J(pg, """(function(){ var l=jb420Ux.deals.list(); var box=document.getElementById('v420Deals');
      var cards=document.querySelectorAll('#v420LocalGrid .v420DealCard').length;
      var onHoney=false; try{ onHoney = jb420Ux.syncHoneyDeals() === true; }catch(e){}
      var strip=!!document.getElementById('v420HoneyStrip');
      var lc=box? box.querySelector('#v420LocalGrid') : null; var gc=0; if(lc){ var g=getComputedStyle(lc).gridTemplateColumns||''; var m=g.match(/^repeat\\((\\d+),/); gc = m? Number(m[1]) : g.split(' ').filter(Boolean).length; }
      return { st:l[0].status, cards:cards, gridCols: gc, strip: strip, onHoney: onHoney, home: !!document.getElementById('v386Home'), cardTxt: (document.querySelector('#v420LocalGrid .v420DealCard')||{}).innerText||'' }; })()""")
    check('①-10 운영자 승인 → status approved · 특가 탭 2열 사진 카드 + 할인 배지(-20%) · HoneyWay 홈 특가 스트립 표시',
          ap4['st'] == 'approved' and ap4['cards'] == 1 and ap4['gridCols'] == 2 and ap4['onHoney'] is True and '-20%' in ap4['cardTxt'], ap4)
    shot(pg, 'v420_03_deals_approved_1280.png')
    pg.evaluate("() => { var st=JB_CH3_MESSENGER.getState(); st.tab='shop'; st.view='tabs'; JB_CH3_MESSENGER.render(); }"); pg.wait_for_timeout(700)

    # 위치 기반 — 해외/지역 시뮬 → 로컬 제휴 특가 슬라이드 + 할인율 높은 순
    pg.evaluate("""() => { jb420Ux.setCity('방콕');
      jb420Ux.deals.add({shopId:'shp_my', shopName:'방콕 지겹소', city:'방콕', tier:'general', discountPct:30, itemName:'발 마사지 45분', origPrice:300, currency:'THB', photos:['data:image/png;base64,iVBOR'], startDate:'2027-01-01', endDate:'2027-01-31', status:'approved'});
      jb420Ux.deals.add({shopId:'shp_2', shopName:'방콕 리조트 스파', city:'방콕', tier:'premium', discountPct:10, itemName:'아로마 90분', origPrice:600, currency:'THB', photos:['data:image/png;base64,iVBOR'], startDate:'2027-01-01', endDate:'2027-01-31', status:'approved'});
      jb420Ux.deals.add({shopId:'shp_3', shopName:'방콕 카페', city:'방콕', tier:'pro', discountPct:25, itemName:'세트', origPrice:200, currency:'THB', photos:['data:image/png;base64,iVBOR'], startDate:'2027-01-01', endDate:'2027-01-31', status:'approved'});
      jb420Ux.deals.paint(); }"""); pg.wait_for_timeout(500)
    loc0 = J(pg, """(function(){ var sl=document.getElementById('v420DealSlide'); var cards=Array.prototype.map.call(document.querySelectorAll('#v420LocalGrid .v420DealCard'), function(c){ return { name:(c.querySelector('.v420DealName')||{}).textContent||'', disc:(c.querySelector('.v420DealDisc')||{}).textContent||'', tier:(c.querySelector('.v420DealTier')||{}).textContent||'' }; });
      return { mode: jb420Ux.mode().mode, city: jb420Ux.mode().city, dm: sl? sl.getAttribute('data-mode') : '', tag:(document.getElementById('v420SlideTag')||{}).textContent||'', imgs: document.querySelectorAll('#v420DealSlide .v420dSlideImg').length, cards:cards }; })()""")
    order = [c['name'] for c in loc0['cards']]
    check('①-11 지역 시뮬(방콕) → 해외 모드 · 슬라이드 제목 "방콕 로컬 제휴 특가" · 사진 전환 슬라이드(이미지 %d장) · 노출 순위 프리미엄 > PRO > 일반 (할인율 순 아님: %s)' % (loc0['imgs'], order),
          loc0['mode'] == 'abroad' and loc0['city'] == '방콕' and loc0['dm'] == 'abroad' and loc0['tag'] == '방콕 로컬 제휴 특가' and loc0['imgs'] >= 3
          and [c['tier'] for c in loc0['cards']].index('프리미엄') < [c['tier'] for c in loc0['cards']].index('PRO') < [c['tier'] for c in loc0['cards']].index('일반'), loc0)
    # 슬라이드 자동 전환 (다음 슬라이드)
    pg.evaluate("() => { jb420Ux.deals.slideNext(1); }"); pg.wait_for_timeout(300)
    sl1 = J(pg, "(function(){ var imgs=document.querySelectorAll('#v420DealSlide .v420dSlideImg'); var on=-1; for(var i=0;i<imgs.length;i++) if(imgs[i].classList.contains('on')) on=i; return { on:on, tx:(document.getElementById('v420SlideTx')||{}).innerText||'' }; })()")
    check('①-12 사진 전환 슬라이드 — 다음 슬라이드로 교체(on=%d) · 문구·가격 갱신' % sl1['on'], sl1['on'] == 1 and '할인' in sl1['tx'], sl1)

    # 첫 화면 특가 (자동 전환 · 닫아도 특가 탭에서 재열람)
    pg.evaluate("() => { jb420Ux.first.show(); }"); pg.wait_for_timeout(400)
    f0 = J(pg, """(function(){ var b=document.getElementById('v420FirstDeal'); return { open: !!(b && !b.hidden), title:(document.getElementById('v420FirstTitle')||{}).textContent||'', mode:(document.getElementById('v420FirstStage')||{}).getAttribute('data-mode'), n:(document.getElementById('v420FirstStage')||{}).getAttribute('data-n'), slides: document.querySelectorAll('#v420FirstDeal .v420FirstSlide').length, dots: document.querySelectorAll('#v420FirstDeal .v420FirstDot').length }; })()""")
    check('①-13 첫 화면 특가(해외) — "방콕 로컬 제휴 특가" · 사진 전환 슬라이드 %s장 · 도트 %s개' % (f0.get('n'), f0.get('dots')),
          f0['open'] and f0['title'] == '방콕 로컬 제휴 특가' and f0['mode'] == 'abroad' and int(f0.get('n') or 0) >= 3 and f0['slides'] == int(f0.get('n') or -1) and f0['dots'] == int(f0.get('n') or -1), f0)
    shot(pg, 'v420_04_first_deal_abroad_1280.png')
    pg.evaluate("() => { jb420Ux.first.next(1); }"); pg.wait_for_timeout(250)
    f1 = J(pg, "jb420Ux.first.state().idx")
    pg.evaluate("() => { document.getElementById('v420FirstClose').click(); }"); pg.wait_for_timeout(300)
    f2 = J(pg, """(function(){ var b=document.getElementById('v420FirstDeal'); var ls=''; try{ ls=localStorage.getItem('jb420_first_closed_v1'); }catch(e){}
      jb420Ux.mode(); jb420Ux.setCity(''); jb420Ux.deals.open(); var box=document.getElementById('v420Deals');
      return { hidden: !b || b.hidden, ls: ls, reopened: !!(box && !box.hidden), gridCards: document.querySelectorAll('#v420Deals .v420DealCard').length, flightCards: document.querySelectorAll('#v420FlightGrid [data-v420-flight]').length }; })()""")
    check('①-14 첫 화면 특가 자동 전환(idx %s) · 닫기 → 숨김(오늘 닫음 기억) · 닫아도 [특가] 탭에서 로컬·항공 특가 모두 재열람' % f1,
          f1 == 1 and f2['hidden'] is True and f2['ls'] == '2027-01-01' and f2['reopened'] and f2['gridCards'] >= 4 and f2['flightCards'] == 3, f2)

    # 등급별 할인권
    print('\n[①-c 등급별 할인권 + 상위 호환 + 프리미엄 ON 토스트]')
    t0 = J(pg, """(function(){ var sid='shp_my'; jb420Ux.tiers.setOne(sid,'general',true,5); jb420Ux.tiers.setOne(sid,'pro',true,10); jb420Ux.tiers.setOne(sid,'premium',true,20);
      var t=jb420Ux.tiers.get(sid);
      return { t:t, cPrem: jb420Ux.tiers.coupon(sid,'premium',400), cPro: jb420Ux.tiers.coupon(sid,'pro',400), cGen: jb420Ux.tiers.coupon(sid,'general',400),
        canPremPro: jb420Ux.tiers.canUse('premium','pro'), canProPrem: jb420Ux.tiers.canUse('pro','premium'), canGenPro: jb420Ux.tiers.canUse('general','pro'), canProGen: jb420Ux.tiers.canUse('pro','general'),
        ord: jb420Ux.deals.rank([{tier:'general',discountPct:30},{tier:'pro',discountPct:20},{tier:'premium',discountPct:5}]).map(function(x){ return x.tier; }) }; })()""")
    check('①-15 등급별 할인 설정(일반 5% · PRO 10% · 프리미엄 20%) · 상위 등급은 하위 할인 가게 사용 가능(프리미엄→PRO·일반, PRO→일반) · 반대(일반→PRO) 불가',
          t0['t']['premium']['on'] is True and t0['t']['premium']['pct'] == 20 and t0['canPremPro'] is True and t0['canGenPro'] is False and t0['canProGen'] is True and t0['canProPrem'] is False, t0)
    check('①-16 자동 할인 금액 미리보기 — 프리미엄 회원 400 THB → 320 THB(20%) · PRO → 360 THB(10%) · 일반 → 380 THB(5%) · 노출 순위 프리미엄>PRO>일반',
          t0['cPrem']['final'] == 320 and t0['cPrem']['pct'] == 20 and t0['cPro']['final'] == 360 and t0['cGen']['final'] == 380 and t0['ord'] == ['premium', 'pro', 'general'], (t0['cPrem'], t0['cPro'], t0['cGen'], t0['ord']))
    # 프리미엄 스위치 ON 토스트 — 오너 설정 PREMIUM 할인권 칸 아래 등급 박스
    pg.evaluate("""() => { var d=document.createElement('div'); d.id='v394PromoFld'; d.style.display='none'; (document.getElementById('v381OwnerBody')||document.body).appendChild(d); jb420Ux.tick(); }"""); pg.wait_for_timeout(300)
    pg.evaluate("""() => { var cb=document.getElementById('v420TierOn_premium'); if (cb) { cb.checked = true; cb.dispatchEvent(new Event('change', {bubbles:true})); }
      }"""); pg.wait_for_timeout(500)
    t1 = J(pg, """(function(){ var box=document.getElementById('v420TierBox'); var toast=(document.getElementById('v397Toast')||{}).textContent||'';
      jb420Ux.tiers.setOne('shp_my','premium',false,20); var cb=document.getElementById('v420TierOn_premium'); if (cb) { cb.checked = true; cb.dispatchEvent(new Event('change', {bubbles:true})); }
      return { box: !!box, rows: box? box.querySelectorAll('.v420TierRow').length : 0, txt: box? box.innerText.slice(0,220) : '', toast: toast }; })()""")
    check('①-17 오너 할인 설정에 등급별 할인권 박스(3줄: 일반·PRO·프리미엄) · 프리미엄 할인 스위치 ON → 토스트 "상위 노출이 제공됩니다" · 초반 무료 입점 조건 안내',
          t1['box'] and t1['rows'] == 3 and '상위 노출이 제공됩니다' in t1['toast'] and '수수료 0%' in t1['txt'] and '최소 5% 이상' in t1['txt'], t1)
    # 특가 상세 — 등급별 할인권 미리보기 (등급 설정된 shp_my 특가)
    pg.evaluate("() => { jb420Ux.deals.detail(window.__dlId); }"); pg.wait_for_timeout(400)
    dd0 = J(pg, "(function(){ var b=document.getElementById('v420DealDetail'); return { open: !!(b && !b.hidden), txt: b? b.innerText : '', hlen: b? b.innerHTML.length : 0, html: b? b.innerHTML.slice(0,600) : '' }; })()")
    check('①-18 특가 카드 클릭 → 상세에 상위 등급 하위 호환 자동 할인 미리보기(프리미엄 → 320 THB · PRO → 360 THB · 일반 → 380 THB)',
          dd0['open'] and '프리미엄 회원 자동 할인 미리보기 · 400 → 320' in dd0['txt'] and 'PRO 회원 자동 할인 미리보기 · 400 → 360' in dd0['txt'] and '일반 회원 자동 할인 미리보기 · 400 → 380' in dd0['txt'], (dd0.get('hlen'), dd0['txt'][:400], dd0.get('html','')[:300]))
    pg.evaluate("() => { var b=document.querySelector('#v420DealDetail [data-v420-act=sheetClose]'); if (b) b.click(); }"); pg.wait_for_timeout(200)

    # 업체 홍보 게시판 단순화
    print('\n[①-d 업체 홍보 게시판 단순화]')
    pg.evaluate("() => { jb420Ux.promo.open(); }"); pg.wait_for_timeout(600)
    pg.evaluate("() => { try { jb420Ux.promo.paint(); } catch(e) {} }"); pg.wait_for_timeout(1300)
    pg.evaluate("() => { try { jb420Ux.promo.paint(); } catch(e) {} }"); pg.wait_for_timeout(250)
    pr0 = J(pg, """(function(){ var p=document.getElementById('v381PromoPanel'); var txt=p? p.innerText : '';
      var cards=Array.prototype.map.call(document.querySelectorAll('#v381PromoPanel .v420PrCard'), function(c){ return { big:c.classList.contains('v420PrBig'), name:(c.querySelector('.v420PrName')||{}).textContent||'', left: Math.round(c.getBoundingClientRect().left) }; });
      return { shown: !!(p && !p.hidden), cls: p? p.className : '', txt: txt.slice(0,400), search: !!document.getElementById('v420PrSearch'), write: (document.getElementById('v420PrWrite')||{}).textContent||'',
        back: (document.getElementById('v420PrBack')||{}).textContent||'', mail: (document.getElementById('v420PrMail')||{}).textContent||'', h4: (p? p.querySelector('h4') : null) ? p.querySelector('h4').textContent : '',
        gridCols: (function(){ var e=document.querySelector('#v381PromoPanel .v420PrGrid'); if(!e) return 0; var g=getComputedStyle(e).gridTemplateColumns||''; var m=g.match(/^repeat\((\d+),/); return m? Number(m[1]) : g.split(' ').filter(Boolean).length; })(),
        cards: cards, hasLong: /사진 1~3장 · 업체당 글 1개 · 외부 연락처/.test(txt) || /공식 제휴사와 무료 홍보 업체 소식을/.test(txt), hasTel: /전화번호/.test(txt) }; })()""")
    check('①-19 홍보 게시판 상단 — [← 돌아가기] 업체 홍보 게시판 [작은 검색창] [글쓰기] 한 줄 + 공식 제휴 문의 junbeesupport@gmail.com · 긴 설명/반복 힌트 삭제',
          pr0['shown'] and pr0['cls'].find('v420Promo') >= 0 and pr0['h4'] == '업체 홍보 게시판' and pr0['back'] == '← 돌아가기' and pr0['search'] and pr0['write'] == '글쓰기'
          and pr0['mail'] == '공식 제휴 문의: junbeesupport@gmail.com' and pr0['hasLong'] is False and pr0['hasTel'] is False, pr0['txt'][:260])
    big_cards = [c for c in pr0['cards'] if c['big']]
    check('①-20 유저 목록 2열 사진 카드형 + 대형 제휴사(클룩·eSIM·아고다) 지그재그 교차 배치 (2열=%d · 대형 %d곳 · 좌측 위치 %d종)' % (pr0['gridCols'], len(big_cards), len(set(c['left'] for c in pr0['cards']))),
          pr0['gridCols'] == 2 and len(big_cards) == 3 and [c['name'] for c in big_cards][:3] == ['클룩', 'eSIM', '아고다'] and len(pr0['cards']) >= 3, pr0['cards'][:6])
    shot(pg, 'v420_05_promo_board_1280.png')
    # [글쓰기] 확인창 — 준수사항은 확인창 내부에만 · 연락처 4택 1
    pg.evaluate("() => { document.getElementById('v420PrWrite').click(); }"); pg.wait_for_timeout(400)
    w0 = J(pg, "(function(){ var w=document.getElementById('v420PromoWarn'); return { open: !!(w && !w.hidden), txt: w? w.innerText : '' }; })()")
    check('①-21 [글쓰기] → 확인창 안에만 업체 준수 사항 표시 + [동의하고 글쓰기]', w0['open'] and '디지털 명함' in w0['txt'] and '동의하고 글쓰기' in w0['txt'], w0['txt'][:200])
    pg.evaluate("() => { document.getElementById('v420PromoWarnOk').click(); }"); pg.wait_for_timeout(400)
    fm0 = J(pg, """(function(){ var f=document.getElementById('v420PromoForm'); if(!f || f.hidden) return { open:false }; var t=f.innerText;
      var typs=Array.prototype.map.call(document.querySelectorAll('#v420PrivType button'), function(b){ return b.textContent; });
      var sec=document.getElementById('v420PrivSec');
      return { open:true, privHead: sec? sec.innerText.split('\\n')[0] : '', privNote: sec? sec.innerText : '', inputs: sec? sec.querySelectorAll('input').length : 0, types: typs,
        hasPhone: /전화번호/.test(t), hasPrivateRepeat: (t.match(/비공개/g)||[]).length, txt: t.slice(0,260) }; })()""")
    check('①-22 입력창 — 연락처 섹션 "선택 사항 (운영자 전용)" + "예약 시 예약 요청 문자가 날아가요" · 전화번호 삭제 · [인스타|카톡|위챗|WhatsApp] 4택 1 입력칸 1개',
          fm0['open'] and fm0['privHead'] == '선택 사항 (운영자 전용)' and '예약 시 예약 요청 문자가 날아가요' in fm0['privNote'] and fm0['inputs'] == 1
          and fm0['types'] == ['인스타', '카톡', '위챗', 'WhatsApp'] and fm0['hasPhone'] is False and fm0['hasPrivateRepeat'] == 0, fm0)
    # 4택 1 — 위챗 선택 후 값 입력 → privateContact {wechat: ...}
    pg.evaluate("""() => { document.querySelector('#v420PrivType [data-k=wechat]').click(); var v=document.getElementById('v420PrivVal'); v.value='wechat_bkk01'; v.dispatchEvent(new Event('input', {bubbles:true})); }"""); pg.wait_for_timeout(300)
    pg.evaluate("() => { document.getElementById('v420PrivVal').value='wechat_bkk01'; }")
    fm1 = J(pg, "(function(){ var c=jb420Ux.promo.contact(); return { c:c, val: document.getElementById('v420PrivVal')? document.getElementById('v420PrivVal').value : '', ph: document.getElementById('v420PrivVal')? document.getElementById('v420PrivVal').getAttribute('placeholder') : '' }; })()")
    check('①-23 위챗 선택 → 입력칸 1개(위챗 ID)로 전환 · 비공개 연락처 {wechat} 만 추출', fm1['c'] == {'wechat': 'wechat_bkk01'} or (list(fm1['c'].keys()) == ['wechat']), fm1)
    pg.evaluate("() => { var b=document.querySelector('#v420PromoForm [data-v420-act=sheetClose]'); if (b) b.click(); }"); pg.wait_for_timeout(200)

    # ========================================================================
    print('\n[⑤-a (긴급) 예약 현황 미니 카드 — 3열 세로형 노트 카드]')
    bk0 = J(pg, """(function(){ var g=document.getElementById('v389BkList'); var cs=g? getComputedStyle(g) : null;
      var cards=Array.prototype.map.call(document.querySelectorAll('#v389BkList .v389Bk'), function(c){ var r=c.getBoundingClientRect(); var sum=c.querySelector('.v419BkSum'); var scs=sum? getComputedStyle(sum) : null; var it=c.querySelector('.v419BkItem'); var ir=it? it.getBoundingClientRect() : null; var tm=c.querySelector('.v419BkTime'); var tr=tm? tm.getBoundingClientRect() : null;
        return { id:c.getAttribute('data-v389-bk'), w:Math.round(r.width), h:Math.round(r.height), left:Math.round(r.left), wrap: scs? scs.flexWrap : '', fd: scs? scs.flexDirection : '', itemW: ir? Math.round(ir.width) : 0, itemTop: ir? Math.round(ir.top) : 0, timeTop: tr? Math.round(tr.top) : 0, sumH: sum? Math.round(sum.getBoundingClientRect().height):0 }; });
      var gcs = cs? cs.gridTemplateColumns||'' : ''; var m=gcs.match(/^repeat\((\d+),/); var ncol = m? Number(m[1]) : gcs.split(' ').filter(Boolean).length;
      return { cols: ncol, cards: cards, n: cards.length }; })()""")
    check('⑤-a1 #v389BkList 3열 격자 · 미니 카드 %d장이 3개 열에 나뉨 · 상하로 긴 노트 비율(품목명 100%% 위상단 · 시간 아래 하단 · 높이 ≥ 70px · 폭 < 220px)' % bk0['n'],
          bk0['cols'] == 3 and bk0['n'] >= 3 and len(set(c['left'] for c in bk0['cards'])) == 3 and all(c['wrap'] == 'wrap' for c in bk0['cards'])
          and all(c['itemW'] >= c['w'] - 24 and c['itemTop'] < c['timeTop'] and c['h'] >= 70 and c['w'] < 220 for c in bk0['cards']), bk0['cards'][:4])
    pg.evaluate("() => { var c=document.querySelector('#v389BkList .v389Bk[data-v389-bk] .v419BkSum'); if (c) c.click(); }"); pg.wait_for_timeout(600)
    bk1 = J(pg, """(function(){ var c=document.querySelector('#v389BkList .v389Bk.v419Open'); if(!c) return { open:false }; var r=c.getBoundingClientRect(); var g=document.getElementById('v389BkList');
      return { open:true, w:Math.round(r.width), gw:Math.round(g.getBoundingClientRect().width), bg:getComputedStyle(c).backgroundColor, det: !!c.querySelector('.v419BkDet') && getComputedStyle(c.querySelector('.v419BkDet')).display !== 'none' }; })()""")
    check('⑤-a2 미니 카드 클릭 → 3열 전체 폭 펼침 + 골드 강조 유지', bk1['open'] and bk1['det'] and bk1['w'] >= bk1['gw'] - 4 and bk1['bg'] == 'rgb(255, 249, 230)', bk1)
    shot(pg, 'v420_06_booking_3col_notes_1280.png')
    pg.evaluate("() => { var c=document.querySelector('#v389BkList .v389Bk.v419Open .v419BkSum'); if (c) c.click(); }"); pg.wait_for_timeout(400)

    print('\n[⑥ BeeChat [가게] — 제목·안내 삭제 + [전체|새 요청|승인|종료] 필터 칩 · 종료 자동 분리 · 1호점 배지 아바타 이동]')
    sp0 = J(pg, """(function(){ var tab=document.getElementById('v406ShopTab'); if(!tab) return { tab:false };
      var head=tab.querySelector('.v406ShopTabHead'), note=tab.querySelector('.v406ShopTabNote');
      var chips=Array.prototype.map.call(document.querySelectorAll('#v420ShopChips .v420ShopChip'), function(b){ return { f:b.getAttribute('data-f'), t:b.textContent, on:b.classList.contains('on') }; });
      return { tab:true, head: head? getComputedStyle(head).display : 'none', note: note? getComputedStyle(note).display : 'none', txt: tab.innerText.slice(0,160), chips: chips }; })()""")
    check('⑥-1 [가게] 상단 제목("가게 예약·문의 메시지") · 안내("개인 채팅과 섞이지 않아요") 완전 삭제',
          sp0.get('tab') is True and sp0['head'] == 'none' and sp0['note'] == 'none' and '가게 예약 · 문의 메시지' not in sp0['txt'] and '섞이지 않아요' not in sp0['txt'], sp0.get('txt'))
    # v421 ②③: 상태 칩 5종(전체·새 요청·승인·대기·종료) 통일
    sp0['chips'] = J(pg, "Array.prototype.map.call(document.querySelectorAll('#v420ShopChips .v420ShopChip'), function(b){ return { f:b.getAttribute('data-f'), t:b.textContent, on:b.classList.contains('on') }; })")
    check('⑥-2 상태 필터 칩 [전체|새 요청|승인|대기|종료] (v421 5칩 통일) · 칩 라벨에 건수 표시',
          [c['f'] for c in sp0.get('chips', [])] == ['all', 'new', 'approved', 'pending', 'closed'] and [c['t'].split(' ')[0] for c in sp0.get('chips', [])] == ['전체', '새', '승인', '대기', '종료']
          and sum(1 for c in sp0.get('chips', []) if c['on']) == 1, sp0.get('chips'))
    # v421 ③: 예약 현황 칩 클릭이 [가게] 필터를 자동 전환할 수 있으므로 [전체]로 되돌린 뒤 확인
    pg.evaluate("() => { document.querySelector('#v420ShopChips [data-f=all]').click(); }"); pg.wait_for_timeout(500)
    v_all = J(pg, """(function(){ var items=jb389OwnerWin.chatRooms.items(); var by={}; for(var i=0;i<items.length;i++) by[items[i].roomId]=String(items[i].status||'');
      var rows=Array.prototype.slice.call(document.querySelectorAll('#v406ShopList .ch3-room')).filter(function(r){ return getComputedStyle(r).display!=='none'; });
      return { vis: rows.map(function(r){ return r.getAttribute('data-v393-bkroom')+'|'+by[r.getAttribute('data-v393-bkroom')]; }), items: items.map(function(x){ return x.roomId+'|'+x.status; }) }; })()""")
    closed = ('rejected', 'canceled', 'cancelled', 'expired', 'completed', 'done')
    check('⑥-3 기본 [전체] 뷰 — 종료(rejected·canceled·cancelled·expired·completed) 방은 위로 끼지 않고 제외 (%d건 표시: %s)' % (len(v_all['vis']), v_all['vis'][:5]),
          len(v_all['vis']) >= 2 and all(x.split('|')[1] not in closed for x in v_all['vis']), v_all['vis'])
    pg.evaluate("() => { document.querySelector('#v420ShopChips [data-f=closed]').click(); }"); pg.wait_for_timeout(500)
    v_cls = J(pg, """(function(){ var rows=Array.prototype.slice.call(document.querySelectorAll('#v406ShopList .ch3-room')).filter(function(r){ return getComputedStyle(r).display!=='none'; }); var items=jb389OwnerWin.chatRooms.items(); var by={}; for(var i=0;i<items.length;i++) by[items[i].roomId]=String(items[i].status||'');
      return rows.map(function(r){ return by[r.getAttribute('data-v393-bkroom')]; }); })()""")
    check('⑥-4 [종료] 칩 → 종료 상태(거절·취소·만료·완료) 방만 표시 (%s)' % v_cls, len(v_cls) >= 1 and all(x in closed for x in v_cls), v_cls)
    shot(pg, 'v420_07_shop_tab_chips_1280.png')
    pg.evaluate("() => { document.querySelector('#v420ShopChips [data-f=new]').click(); }"); pg.wait_for_timeout(400)
    v_new = J(pg, """(function(){ var rows=Array.prototype.slice.call(document.querySelectorAll('#v406ShopList .ch3-room')).filter(function(r){ return getComputedStyle(r).display!=='none'; }); var items=jb389OwnerWin.chatRooms.items(); var by={}; for(var i=0;i<items.length;i++) by[items[i].roomId]=String(items[i].status||'');
      return rows.map(function(r){ return by[r.getAttribute('data-v393-bkroom')]; }); })()""")
    check('⑥-5 [새 요청] 칩 → 미처리(requested·counter_proposed·cancel_requested)만 표시 (%s)' % v_new,
          len(v_new) >= 1 and all(x in ('requested', 'counter_proposed', 'cancel_requested') for x in v_new), v_new)
    pg.evaluate("() => { document.querySelector('#v420ShopChips [data-f=all]').click(); }"); pg.wait_for_timeout(300)

    br0 = J(pg, """(function(){ var rows=Array.prototype.slice.call(document.querySelectorAll('#v406ShopList .ch3-room'));
      var inTop = rows.filter(function(r){ return !!r.querySelector('.ch3-roomtop .v396BranchChip'); }).length;
      var inAv = rows.filter(function(r){ return !!r.querySelector('.v393BkAvWrap .v420AvBranch'); }).length;
      var txts = rows.map(function(r){ var b=r.querySelector('.v421ShopBranch'); return b? b.textContent : ''; }).filter(Boolean);
      var items = rows.filter(function(r){ return !!r.querySelector('.v421ShopItem'); }).length;
      var avs = rows.filter(function(r){ return !!r.querySelector('.ch3-av'); }).length;
      var h = rows.length? Math.round(rows[0].getBoundingClientRect().height) : 0;
      return { rows: rows.length, wrap: false, inTop: inTop, inAv: inAv, txts: txts, items: items, avs: avs, h: h }; })()""")
    check('⑥-6 (v421 ④) [가게] 3열 작은 노트 카드 — 1호점/2호점 배지(.v421ShopBranch) + 품목(.v421ShopItem)만 표시 · 손님 이름·아바타·날짜 숨김 (배지 %d개 · 품목 %d · 아바타 %d · 높이 %dpx)' % (len(br0['txts']), br0['items'], br0['avs'], br0['h']),
          br0['rows'] >= 1 and len(br0['txts']) >= 1 and any('호점' in x for x in br0['txts']) and br0['items'] >= 1 and br0['avs'] == 0 and br0['h'] <= 92, br0)
    shot(pg, 'v420_08_shop_avatar_badge_1280.png')

    print('\n[④-146 예약 현황 — [하루 브리핑 ▸] 파란 제목줄 옆으로 올려 1줄 삭제]')
    pf0 = J(pg, """(function(){ var b=document.getElementById('v411BriefBtn'); var row=document.getElementById('v411BriefRow'); var tbar=document.getElementById('v389Tbar');
      return { btn: !!b, txt: b? b.textContent : '', parent: b && b.parentNode ? (b.parentNode.id||'') : '', inBar: !!(b && tbar && tbar.contains(b)), row: !!row, barTxt: tbar? tbar.innerText.replace(/\\n/g,' ').slice(0,80) : '' }; })()""")
    check('④-146-1 [하루 브리핑 ▸] 버튼이 #v389Tbar 제목줄 안으로 · 별도 한 줄(#v411BriefRow) 삭제', pf0['btn'] and pf0['txt'] == '하루 브리핑 ▸' and pf0['inBar'] is True and pf0['row'] is False, pf0)
    pg.evaluate("() => { document.getElementById('v411BriefBtn').click(); }"); pg.wait_for_timeout(500)
    pf1 = J(pg, "(function(){ var w=document.getElementById('v411BriefSheet'); return { open: !!(w && !w.hidden), title:(document.getElementById('v411BriefTitle')||{}).textContent||'' }; })()")
    check('④-146-2 옮긴 [하루 브리핑] 버튼 클릭 → 브리핑 시트 정상 열림', pf1['open'] and pf1['title'] == '하루 브리핑', pf1)
    pg.evaluate("() => { var b=document.getElementById('v411BriefClose'); if (b) b.click(); }"); pg.wait_for_timeout(250)
    shot(pg, 'v420_09_brief_in_tbar_1280.png')

    print('\n[② POS 메뉴 추가 고급 옵션 — tileColor 10색 · showCustomer · imageUrl 검증 · durationMin · soldOut · hidden · 편집 · 3열 노트 타일]')
    pg.evaluate("() => { document.querySelector('#v419PosCats [data-v419-cat=\"__menu\"]').click(); }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { var b=document.getElementById('v419MenuAddBtn'); if (b) b.click(); }"); pg.wait_for_timeout(500)
    f0 = J(pg, """(function(){ var form=document.getElementById('v419MenuAdd'); if(!form) return { open:false };
      return { open:true, dur: !!document.getElementById('v419MenuDur'), img: !!document.getElementById('v419MenuImg'), show: !!document.getElementById('v419MenuShowCust'), showChecked: (document.getElementById('v419MenuShowCust')||{}).checked,
        sold: !!document.getElementById('v419MenuSoldOut'), hid: !!document.getElementById('v419MenuHidden'), pal: document.querySelectorAll('#v419PalRow .v419PalBtn').length, none: !!document.querySelector('#v419PalRow .v419PalNone'),
        colors: Array.prototype.map.call(document.querySelectorAll('#v419PalRow .v419PalBtn'), function(b){ return b.getAttribute('data-v419-mcolor'); }), save: (document.querySelector('[data-v419-menu-save]')||{}).textContent||'' }; })()""")
    check('②-1 [메뉴 추가] 폼 — 소요 시간 · 이미지 URL · 고객 채널 노출(기본 ON) · 품절 · 숨김 · 10색 팔레트(+없음) · [메뉴 추가]',
          f0['open'] and f0['dur'] and f0['img'] and f0['show'] and f0['showChecked'] is True and f0['sold'] and f0['hid'] and f0['pal'] == 10 and f0['none'] and f0['save'] == '메뉴 추가'
          and f0['colors'] == ['#EF4444', '#F97316', '#F59E0B', '#EAB308', '#22C55E', '#14B8A6', '#3B82F6', '#8B5CF6', '#EC4899', '#64748B'], f0)
    # 잘못된 URL 차단
    v0 = J(pg, "(function(){ return { js: jb417Ux.pos.menuImgOk('javascript:alert(1)'), data: jb417Ux.pos.menuImgOk('data:image/png;base64,AAA'), http: jb417Ux.pos.menuImgOk('http://x.com/a.png'), rel2: jb417Ux.pos.menuImgOk('//evil.com/a.png'), space: jb417Ux.pos.menuImgOk('https://x.com/a b.png'), okHttps: jb417Ux.pos.menuImgOk('https://cdn.example.com/menu/a.png?w=1'), okR2: jb417Ux.pos.menuImgOk('/media/shops/shp_my/m_abc.webp'), okRel: jb417Ux.pos.menuImgOk('/menu/a.png'), empty: jb417Ux.pos.menuImgOk('') }; })()")
    check('②-2 imageUrl 검증 — https:// · R2(/media/shops/..webp) · /상대경로 · 빈값 허용 / javascript: · data: · http: · // · 공백 차단',
          v0 == {'js': False, 'data': False, 'http': False, 'rel2': False, 'space': False, 'okHttps': True, 'okR2': True, 'okRel': True, 'empty': True}, v0)
    # 잘못된 URL 입력 후 저장 → 차단
    pg.evaluate("""() => { window.__MOCK.reqs.length=0; var it0=jb417Ux.pos.sections()[0].items.length;
      document.getElementById('v419MenuName').value='잘못된 주소'; document.getElementById('v419MenuPrice').value='500'; document.getElementById('v419MenuImg').value='javascript:alert(1)';
      window.__it0 = it0; document.querySelector('[data-v419-menu-save]').click(); }"""); pg.wait_for_timeout(450)
    inv0 = J(pg, "(function(){ var toast=(document.getElementById('v397Toast')||{}).textContent||''; return { n: jb417Ux.pos.sections()[0].items.length, was: window.__it0, toast: toast, form: !!document.getElementById('v419MenuAdd') }; })()")
    check('②-3 잘못된 URL 로 저장 → 차단(품목 수 그대로 · 폼 유지 · 안내)', inv0['n'] == inv0['was'] and inv0['form'] and '이미지' in inv0['toast'], inv0)
    # 정상 저장 — 고급 옵션 전부
    pg.evaluate("""() => { window.__MOCK.reqs.length=0; document.getElementById('v419MenuName').value='스파 세트 90분'; document.getElementById('v419MenuPrice').value='800'; document.getElementById('v419MenuDur').value='90';
      document.getElementById('v419MenuImg').value='https://cdn.example.com/menu/set.png'; document.querySelector('#v419PalRow [data-v419-mcolor="#3B82F6"]').click();
      var sc=document.getElementById('v419MenuShowCust'); sc.checked=false; document.querySelector('[data-v419-menu-save]').click(); }"""); pg.wait_for_timeout(700)
    a1 = J(pg, """(function(){ var secs=jb417Ux.pos.sections(); var last=secs[0].items[secs[0].items.length-1];
      var reqs=(window.__MOCK.reqs||[]).filter(function(r){ return r.m==='PATCH' && r.p==='/owner/shop'; }); var sent=null; try { sent = reqs[reqs.length-1].body.sections[0].items[reqs[reqs.length-1].body.sections[0].items.length-1]; } catch(e){}
      return { last:last, sent:sent, reqN: reqs.length, toast:(document.getElementById('v397Toast')||{}).textContent||'', formOpen: !!document.getElementById('v419MenuAdd') }; })()""")
    ls_, ss_ = a1.get('last') or {}, a1.get('sent') or {}
    check('②-4 [메뉴 추가] 스파 세트 90분 · 800 · 타일 #3B82F6(대문자) · 고객 채널 노출 OFF · imageUrl https · durationMin 90 → 메뉴판 저장 + PATCH 전송',
          ls_.get('name') == '스파 세트 90분' and ls_.get('price') == 800 and ls_.get('durationMin') == 90 and ls_.get('tileColor') == '#3B82F6' and ls_.get('showCustomer') is False
          and ls_.get('imageUrl') == 'https://cdn.example.com/menu/set.png' and ls_.get('soldOut') is False and ls_.get('hidden') is False
          and ss_.get('tileColor') == '#3B82F6' and ss_.get('showCustomer') is False and ss_.get('durationMin') == 90 and a1['reqN'] >= 1 and a1['formOpen'] is False, a1)
    # tileColor 반영 + 3열 노트 타일 (스파 세트 포함 3개)
    pg.evaluate("() => { document.querySelector('#v419PosCats [data-v419-cat=\"sec_my\"]').click(); }"); pg.wait_for_timeout(600)
    tl0 = J(pg, """(function(){ var g=document.getElementById('v419PosGrid'); var tiles=Array.prototype.map.call(g.querySelectorAll('.v419Tile'), function(t){ var r=t.getBoundingClientRect(); var cs=getComputedStyle(t); return { txt:t.innerText.replace(/\\n/g,' '), w:Math.round(r.width), h:Math.round(r.height), left:Math.round(r.left), fd: cs.flexDirection, bg: cs.backgroundColor, color:t.getAttribute('data-v420-color'), cls:t.className, img: t.querySelectorAll('.v420TileImg').length }; });
      var gc=getComputedStyle(g).gridTemplateColumns||''; var gm=gc.match(/^repeat\((\d+),/); return { cols: gm? Number(gm[1]) : gc.split(' ').filter(Boolean).length, tiles: tiles }; })()""")
    sp_tile = [t for t in tl0['tiles'] if '스파 세트' in t['txt']]
    check('②-5 간편 POS 메뉴 타일 3열 세로형 노트 카드 — 3개 열 · 세로 flex · 높이 ≥ 80px · 폭 < 160px',
          tl0['cols'] == 3 and len(tl0['tiles']) == 3 and len(set(t['left'] for t in tl0['tiles'])) == 3 and all(t['fd'] == 'column' and t['h'] >= 80 and t['w'] < 160 for t in tl0['tiles']), tl0['tiles'])
    check('②-6 tileColor(#3B82F6) 품목 타일 배경 반영(rgb(59,130,246)) + 흰 글씨 클래스 + 이미지 썸네일',
          len(sp_tile) == 1 and sp_tile[0]['bg'] == 'rgb(59, 130, 246)' and sp_tile[0]['color'] == '#3B82F6' and 'v420Colored' in sp_tile[0]['cls'] and sp_tile[0]['img'] == 1, sp_tile)
    shot(pg, 'v420_10_pos_3col_notes_1280.png')
    # [□] 전체 화면 — 더 넓은 열 수 유지
    pg.evaluate("() => { document.getElementById('v417PosMax').click(); }"); pg.wait_for_timeout(700)
    mx0 = J(pg, "(function(){ var g=document.getElementById('v419PosGrid'); return { max: jb417Ux.pos.isMax(), cols: (function(){ if(!g) return 0; var gc=getComputedStyle(g).gridTemplateColumns||''; var gm=gc.match(/^repeat\((\d+),/); return gm? Number(gm[1]) : gc.split(' ').filter(Boolean).length; })(), w: Math.round(document.getElementById('v417Pos').getBoundingClientRect().width) }; })()")
    check('②-7 [□] 전체 화면 — 메뉴 타일이 슬롯(3열)보다 더 넓은 열 수(4열) · 전체 폭 %dpx' % mx0['w'], mx0['max'] is True and mx0['cols'] == 4 and mx0['w'] == 1280, mx0)
    pg.evaluate("() => { document.getElementById('v417PosMax').click(); }"); pg.wait_for_timeout(700)
    # 편집 — 기존 품목 고급 옵션 수정
    pg.evaluate("() => { document.querySelector('#v419PosCats [data-v419-cat=\"__menu\"]').click(); }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { var b=document.querySelector('[data-v419-edit]'); if (b) b.click(); }"); pg.wait_for_timeout(500)
    e0 = J(pg, "(function(){ var f=document.getElementById('v419MenuEdit'); return { open: !!f, name: (document.getElementById('v419MenuName')||{}).value||'', price: (document.getElementById('v419MenuPrice')||{}).value||'', saveTxt: (document.querySelector('[data-v419-menu-edit-save]')||{}).textContent||'', pal: document.querySelectorAll('#v419PalRow .v419PalBtn').length }; })()")
    check('②-8 [편집] 클릭 → 기존 품목 값으로 편집 폼(이름·가격·10색 팔레트·[메뉴 저장])', e0['open'] and e0['name'] == '타이 마사지 60분' and e0['price'] == '400' and e0['saveTxt'] == '메뉴 저장' and e0['pal'] == 10, e0)
    pg.evaluate("""() => { window.__MOCK.reqs.length=0; document.getElementById('v419MenuPrice').value='450'; document.getElementById('v419MenuDur').value='60';
      document.querySelector('#v419PalRow [data-v419-mcolor="#22C55E"]').click(); var so=document.getElementById('v419MenuSoldOut'); so.checked=true; document.querySelector('[data-v419-menu-edit-save]').click(); }"""); pg.wait_for_timeout(700)
    e1 = J(pg, """(function(){ var it=jb417Ux.pos.sections()[0].items[0]; var reqs=(window.__MOCK.reqs||[]).filter(function(r){ return r.m==='PATCH' && r.p==='/owner/shop'; }); var sent=null; try { sent = reqs[reqs.length-1].body.sections[0].items[0]; } catch(e){}
      return { it: it, sent: sent, editOpen: !!document.getElementById('v419MenuEdit'), toast:(document.getElementById('v397Toast')||{}).textContent||'' }; })()""")
    check('②-9 편집 저장 — 가격 450 · 소요 60분 · 타일 #22C55E · 품절 ON → 메뉴판 갱신 + PATCH · 편집 폼 닫힘',
          e1['it']['price'] == 450 and e1['it']['durationMin'] == 60 and e1['it']['tileColor'] == '#22C55E' and e1['it']['soldOut'] is True
          and (e1.get('sent') or {}).get('tileColor') == '#22C55E' and (e1.get('sent') or {}).get('soldOut') is True and e1['editOpen'] is False, e1)
    # 고객 공개 메뉴 숨김 필터
    cust0 = J(pg, """(function(){ var secs=jb417Ux.pos.sections(); var sh={ shopId:'shp_my', name:'방콕 지겹소', sections: JSON.parse(JSON.stringify(secs)) };
      var sh2={ shopId:'shp_my', name:'방콕 지겹소', sections: JSON.parse(JSON.stringify(secs)) }; sh2.sections[0].items[0].hidden=true; sh2.sections[0].items[0].showCustomer=true;
      var f1=jb420Ux.customer.filterShop(sh); var names1=(f1.sections[0].items||[]).map(function(x){ return x.name; });
      var f2=jb420Ux.customer.filterShop(sh2); var names2=(f2.sections[0].items||[]).map(function(x){ return x.name; });
      return { names1: names1, names2: names2, wrapped: !!(window.jb386Booking && jb386Booking.__v420wrapped) }; })()""")
    check('②-10 고객 공개 메뉴 — showCustomer=false 품목 숨김 · hidden=true 품목도 숨김 · jb386Booking.detailHtml/homeHtml 래퍼 적용',
          '스파 세트 90분' not in cust0['names1'] and '타이 마사지 60분' in cust0['names1'] and '타이 마사지 60분' not in cust0['names2'] and cust0['wrapped'] is True, cust0)

    print('\n[③ 4대 카테고리별 오너 플랫폼 · 식당 ESC/POS 80mm 어댑터 stub]')
    pg.evaluate("() => { var b=document.querySelector('#v419PosCats [data-v419-cat=\"__menu\"]'); if (b) b.click(); }"); pg.wait_for_timeout(600)
    c0 = J(pg, """(function(){ var bar=document.getElementById('v420CatBar'); var bts=bar? Array.prototype.map.call(bar.querySelectorAll('.v420CatBtn'), function(b){ return b.textContent; }) : [];
      return { bar: !!bar, bts: bts, fields: !!document.getElementById('v420CatFields') }; })()""")
    check('③-1 [메뉴 등록] 탭에 4대 카테고리 선택 바 — 투어·액티비티 | 마사지 | 호텔 중소형 | 식당', c0['bar'] and c0['bts'] == ['투어·액티비티', '마사지', '호텔 중소형', '식당'], c0)
    pg.evaluate("() => { document.querySelector('#v420CatBar [data-k=massage]').click(); }"); pg.wait_for_timeout(400)
    c1 = J(pg, "(function(){ var f=document.getElementById('v420CatFields'); return { cat: f? f.getAttribute('data-cat') : '', labels: Array.prototype.map.call(document.querySelectorAll('#v420CatFields .v420CatRow label'), function(l){ return l.textContent; }), stored: jb420Ux.cat.get(jb420Ux.cat.shopId()).cat }; })()")
    check('③-2 마사지 선택 → 특화 필드(소요 시간(분) · 강도 선택 · 팁 안내) · 저장', c1['cat'] == 'massage' and '소요 시간(분)' in c1['labels'] and '강도 선택' in c1['labels'] and c1['stored'] == 'massage', c1)
    pg.evaluate("() => { document.querySelector('#v420CatBar [data-k=tour]').click(); }"); pg.wait_for_timeout(350)
    c2 = J(pg, "Array.prototype.map.call(document.querySelectorAll('#v420CatFields .v420CatRow label'), function(l){ return l.textContent; })")
    check('③-3 투어·액티비티 → 집합 시간 · 집합 장소 · 픽업 여부 · 포함 인원·옵션', c2 == ['집합 시간', '집합 장소', '픽업 여부', '포함 인원·옵션'], c2)
    pg.evaluate("() => { document.querySelector('#v420CatBar [data-k=hotel]').click(); }"); pg.wait_for_timeout(350)
    c3 = J(pg, "Array.prototype.map.call(document.querySelectorAll('#v420CatFields .v420CatRow label'), function(l){ return l.textContent; })")
    check('③-4 호텔 중소형 → 체크인 시간 · 체크아웃 시간 · 객실 수 · 조식 포함', c3 == ['체크인 시간', '체크아웃 시간', '객실 수', '조식 포함'], c3)
    pg.evaluate("() => { document.querySelector('#v420CatBar [data-k=food]').click(); }"); pg.wait_for_timeout(400)
    c4 = J(pg, """(function(){ var f=document.getElementById('v420CatFields'); var st=document.getElementById('v420FoodStatus');
      var inp=f? f.querySelector('[data-v420-catfield=tables]') : null; if (inp) { inp.value='12'; inp.dispatchEvent(new Event('change', {bubbles:true})); }
      var fld=jb420Ux.cat.get(jb420Ux.cat.shopId()).fields;
      var ad=window.jb420PrinterAdapter; var ts=window.jb420TabletSync;
      return { cat: f? f.getAttribute('data-cat') : '', labels: Array.prototype.map.call(f.querySelectorAll('.v420CatRow label'), function(l){ return l.textContent; }), st: st? st.textContent : '',
        tables: fld.tables, adapter: ad? { std:ad.standard, mm:ad.widthMm, dots:ad.dotsPerLine, raster:ad.raster, state:ad.status().state } : null, tablet: ts? ts.status(4) : null, testBtn: !!document.getElementById('v420PrinterTest') }; })()""")
    check('③-5 식당 — 테이블 수·프린터·태블릿 연동 필드 · 테이블 수 저장(12) · ESC/POS 80mm 이미지 출력 어댑터 stub · 다중 테이블 태블릿 준비 상태',
          c4['cat'] == 'food' and c4['labels'] == ['테이블 수', 'ESC/POS 80mm 프린터', '다중 테이블 태블릿 연동', '결제 QR 이미지 URL'] and 'ESC/POS 80mm' in c4['st'] and '태블릿' in c4['st'] and c4['tables'] == '12'
          and c4['adapter'] == {'std': 'ESC/POS', 'mm': 80, 'dots': 576, 'raster': True, 'state': 'stub'} and c4['tablet']['state'] == 'ready_stub' and c4['tablet']['tables'] == 4 and c4['testBtn'], c4)
    shot(pg, 'v420_11_pos_category_food_1280.png')
    pp = pg.evaluate("() => window.jb420PrinterAdapter.connect().then(function(r){ return JSON.stringify(r); })")
    check('③-6 jb420PrinterAdapter.connect() → stub 응답(ok:false · not_configured · ESC/POS 80mm · 576dots)', 'not_configured' in pp and '"widthMm":80' in pp and '"dotsPerLine":576' in pp, pp)

    print('\n[②-b (긴급) 간편 POS [리셋] → 워크인 모드 (1회성) · [현금]/[QR]/[카드] 확인 시트]')
    pg.evaluate("""() => { jb417Ux.pos.setTab('pay'); jb417Ux.pos.setCat('sec_my'); }"""); pg.wait_for_timeout(500)
    pg.evaluate("() => { jb417Ux.pos.cartFromBooking('bk_auto'); }"); pg.wait_for_timeout(400)
    rn0 = J(pg, "(function(){ var c=jb417Ux.pos.cart(); var who=document.getElementById('v419CartWho'); return { bk:c.bookingId, name:c.name, act:(document.getElementById('v419ActReset')||{}).textContent||'', hasMemo: !!document.getElementById('v419ActMemo'), acts: Array.prototype.map.call(document.querySelectorAll('.v419PosActs button'), function(b){ return b.textContent; }), who: who? who.innerText : '' }; })()")
    check('②-b1 장바구니 하단 [리셋] 버튼(기존 [메모] 자리, [할인] · [분할 결제] 왼쪽) — [메모] 버튼 사라짐',
          rn0['bk'] == 'bk_auto' and rn0['hasMemo'] is False and rn0['acts'] == ['리셋', '팁', '할인', '보류'] and rn0['act'] == '리셋', rn0)
    pg.evaluate("() => { document.getElementById('v419ActReset').click(); }"); pg.wait_for_timeout(500)
    rn1 = J(pg, """(function(){ var c=jb417Ux.pos.cart(); var who=document.getElementById('v419CartWho'); var b=document.getElementById('v419ActReset');
      return { bk:c.bookingId, name:c.name, lines:c.lines.length, disc:c.discount, split:c.split, memo:c.memo, walkin:c.walkin, who: who? who.innerText : '', whoWalkin: !!(who && who.getAttribute('data-v420-walkin')), btnOn: !!(b && b.classList.contains('on')), toast:(document.getElementById('v397Toast')||{}).textContent||'' }; })()""")
    check('②-b2 [리셋] 1탭 → 예약 손님 연동·장바구니·할인·분할·메모 즉시 초기화 + 워크인 모드 배지("워크인 손님 · 메뉴를 눌러 담으세요") · 토스트',
          rn1['bk'] == '' and rn1['lines'] == 0 and rn1['disc'] == 0 and rn1['split'] == 0 and rn1['memo'] == '' and rn1['walkin'] is True and rn1['whoWalkin'] is True and '워크인 손님' in rn1['who'] and '메뉴를 눌러 담으세요' in rn1['who'] and rn1['btnOn'] is True and '워크인 모드' in rn1['toast'], rn1)
    # 워크인 모드에서 메뉴 타일 직접 탭 → 담김
    pg.evaluate("() => { var t=document.querySelector('#v419PosGrid .v419Tile:not(.out)'); if (t) t.click(); }"); pg.wait_for_timeout(400)
    rn2 = J(pg, "(function(){ var c=jb417Ux.pos.cart(); return { lines:c.lines.length, walkin:c.walkin, qty: jb417Ux.pos.qty(), pay:(document.getElementById('v419PosPay')||{}).textContent||'' }; })()")
    check('②-b3 워크인 모드에서 메뉴 타일을 직접 눌러 바로 담기 가능 (줄 %d · 수량 %d · %s)' % (rn2['lines'], rn2['qty'], rn2['pay']), rn2['lines'] == 1 and rn2['qty'] == 1 and rn2['walkin'] is True and rn2['pay'].startswith('[1] '), rn2)
    # 현금 → 확인 시트 (즉시 완료 X)
    tx_before = J(pg, "jb417Ux.posTxns('2027-01-01').length")
    pg.evaluate("() => { document.getElementById('v419PosPay').click(); }"); pg.wait_for_timeout(400)
    pg.evaluate("() => { document.querySelector('[data-v419-method=\"cash\"]').click(); }"); pg.wait_for_timeout(500)
    cs0 = J(pg, """(function(){ var s=document.getElementById('v419CashSheet'); var rc=document.getElementById('v417PosRc'); return { open: !!(s && !s.hidden), amt:(document.getElementById('v419CashAmt')||{}).textContent||'', confirm:(document.getElementById('v419CashConfirm')||{}).textContent||'', send:(document.getElementById('v419CashSend')||{}).textContent||'', sendDis:(document.getElementById('v419CashSend')||{}).disabled, back:(document.getElementById('v419CashCancel')||{}).textContent||'', receiptHidden: !rc || rc.hidden, txN: jb417Ux.posTxns('2027-01-01').length }; })()""")
    check('②-b4 [현금] 탭 → 즉시 완료 X · 확인 시트(금액 %s · [확인 · 결제 완료] · [영수증 보내기] · [취소/뒤로]) · 워크인은 영수증 보내기 비활성' % cs0.get('amt'),
          cs0['open'] and cs0['confirm'] == '확인 · 결제 완료' and cs0['send'] == '영수증 보내기' and cs0['sendDis'] is True and cs0['back'] == '취소/뒤로' and cs0['receiptHidden'] is True and cs0['txN'] == tx_before, cs0)
    shot(pg, 'v420_14_pos_cash_confirm_1280.png')
    pg.evaluate("() => { document.getElementById('v419CashConfirm').click(); }"); pg.wait_for_timeout(800)
    cs1 = J(pg, """(function(){ var rc=document.getElementById('v417PosRc'); var tx=jb417Ux.posTxns('2027-01-01'); var w=tx.filter(function(t){ return String(t.key||'').indexOf('w:')===0; }); var last=w[w.length-1]||{}; var c=jb417Ux.pos.cart(); return { txN: tx.length, rcOpen: !!(rc && !rc.hidden), name:last.name, pay:last.payMethod, rcTxt: rc? rc.innerText.replace(/\\n/g,' ').slice(0,80) : '', walkin: c.walkin, cartLines: c.lines.length, resetOn: !!document.getElementById('v419ActReset').classList.contains('on'), toast:(document.getElementById('v397Toast')||{}).textContent||'' }; })()""")
    cs1['before'] = tx_before
    check('②-b5 [확인 · 결제 완료] → 그때만 결제 완료 · 영수증 발행 · 매출 기록(고객명 "워크인" · 현금) · 워크인 모드 1회성 자동 OFF',
          cs1['txN'] == cs1['before'] + 1 and cs1['rcOpen'] and ('워크인' in cs1.get('rcTxt', '') or cs1['name'] == '워크인') and cs1['name'] == '워크인' and cs1['pay'] == 'cash' and cs1['walkin'] is False and cs1['cartLines'] == 0 and cs1['resetOn'] is False and '결제 완료' in cs1['toast'], cs1)
    pg.evaluate("() => { try { jb417Ux.receiptClose(); } catch(e) {} }"); pg.wait_for_timeout(300)
    # 워크인 모드 OFF 후에는 다시 [리셋]을 눌러야 켜짐
    rn3 = J(pg, "(function(){ var c=jb417Ux.pos.cart(); return { walkin: c.walkin, who: !!document.getElementById('v419CartWho') }; })()")
    check('②-b6 워크인 결제 1건 완료 후 워크인 모드 OFF(일반 예약 연동 대기 상태) — 다시 하려면 [리셋] 재탭 필요', rn3['walkin'] is False and rn3['who'] is False, rn3)
    # QR → 확인 시트 (3버튼 + QR 보기)
    pg.evaluate("() => { var t=document.querySelector('#v419PosGrid .v419Tile:not(.out)'); if (t) t.click(); }"); pg.wait_for_timeout(400)
    tx_before2 = J(pg, "jb417Ux.posTxns('2027-01-01').length")
    pg.evaluate("() => { document.getElementById('v419PosPay').click(); }"); pg.wait_for_timeout(350)
    pg.evaluate("() => { document.querySelector('[data-v419-method=\"qr\"]').click(); }"); pg.wait_for_timeout(500)
    qr0 = J(pg, """(function(){ var s=document.getElementById('v419QrSheet'); var rc=document.getElementById('v417PosRc'); var w=document.getElementById('v419QrWrap'); return { open: !!(s && !s.hidden), amt:(document.getElementById('v419QrAmt')||{}).textContent||'', view:(document.getElementById('v419QrView')||{}).textContent||'', confirm:(document.getElementById('v419QrConfirm')||{}).textContent||'', send:(document.getElementById('v419QrSend')||{}).textContent||'', back:(document.getElementById('v419QrCancel')||{}).textContent||'', wrapHidden: !w || w.hidden, rcHidden: !rc || rc.hidden, txN: jb417Ux.posTxns('2027-01-01').length, ph:(document.getElementById('v419QrPlaceholder')||{}).innerText||'' }; })()""")
    check('②-b7 [QR] 탭 → 즉시 완료 X · QR 확인 시트(금액 %s · [QR 보기] · [확인 · 결제 완료] · [영수증 보내기] · [취소/뒤로])' % qr0.get('amt'),
          qr0['open'] and qr0['view'] == 'QR 보기' and qr0['confirm'] == '확인 · 결제 완료' and qr0['send'] == '영수증 보내기' and qr0['back'] == '취소/뒤로' and qr0['wrapHidden'] is True and qr0['rcHidden'] is True and qr0['txN'] == tx_before2, qr0)
    pg.evaluate("() => { document.getElementById('v419QrView').click(); }"); pg.wait_for_timeout(400)
    qr1 = J(pg, "(function(){ var w=document.getElementById('v419QrWrap'); return { hidden: !w || w.hidden, view:(document.getElementById('v419QrView')||{}).textContent||'', ph:(document.getElementById('v419QrPlaceholder')||{}).innerText||'', expanded:(document.getElementById('v419QrView')||{}).getAttribute('aria-expanded') }; })()")
    check('②-b8 [QR 보기] → QR 자리 크게 열림(미등록 안내 "가게 설정/메뉴 등록에서 결제 QR 이미지를 등록해 주세요") · 버튼 "QR 닫기"',
          qr1['hidden'] is False and qr1['view'] == 'QR 닫기' and '결제 QR 이미지를 등록해 주세요' in qr1['ph'] and qr1['expanded'] == 'true', qr1)
    shot(pg, 'v420_15_pos_qr_confirm_1280.png')
    pg.evaluate("() => { document.getElementById('v419QrView').click(); }"); pg.wait_for_timeout(350)
    qr2 = J(pg, "(function(){ var w=document.getElementById('v419QrWrap'); return { hidden: !w || w.hidden, view:(document.getElementById('v419QrView')||{}).textContent||'' }; })()")
    check('②-b9 [QR 닫기] 다시 탭 → QR 영역 닫힘 · 버튼 "QR 보기"', qr2['hidden'] is True and qr2['view'] == 'QR 보기', qr2)
    pg.evaluate("() => { document.getElementById('v419QrConfirm').click(); }"); pg.wait_for_timeout(800)
    qr3 = J(pg, "(function(){ var rc=document.getElementById('v417PosRc'); var tx=jb417Ux.posTxns('2027-01-01'); var q=tx.filter(function(t){ return t.payMethod==='qr'; }); return { txN: tx.length, rcOpen: !!(rc && !rc.hidden), qrN: q.length, rcTxt: rc? rc.innerText.replace(/\\n/g,' ').slice(0,80) : '' }; })()")
    check('②-b10 QR [확인 · 결제 완료] → 그때만 결제 완료 · 영수증 · QR 결제로 기록', qr3['txN'] == tx_before2 + 1 and qr3['rcOpen'] and qr3['qrN'] >= 1, qr3)
    pg.evaluate("() => { try { jb417Ux.receiptClose(); } catch(e) {} }"); pg.wait_for_timeout(300)
    # 카드 → 준비 중 안내
    pg.evaluate("() => { var t=document.querySelector('#v419PosGrid .v419Tile:not(.out)'); if (t) t.click(); }"); pg.wait_for_timeout(400)
    tx_before3 = J(pg, "jb417Ux.posTxns('2027-01-01').length")
    pg.evaluate("() => { document.getElementById('v419PosPay').click(); }"); pg.wait_for_timeout(350)
    pg.evaluate("() => { document.querySelector('[data-v419-method=\"card\"]').click(); }"); pg.wait_for_timeout(500)
    cd0 = J(pg, """(function(){ var s=document.getElementById('v419CardSheet'); var rc=document.getElementById('v417PosRc'); return { open: !!(s && !s.hidden), notice:(document.getElementById('v419CardNotice')||{}).textContent||'', ok:(document.getElementById('v419CardOk')||{}).textContent||'', back:(document.getElementById('v419CardBack')||{}).textContent||'', rcHidden: !rc || rc.hidden, txN: jb417Ux.posTxns('2027-01-01').length }; })()""")
    check('②-b11 [카드] 탭 → 즉시 완료 X · "카드 단말기 연동 준비 중입니다" 안내 + [확인]/[뒤로]',
          cd0['open'] and cd0['notice'] == '카드 단말기 연동 준비 중입니다' and cd0['ok'] == '확인' and cd0['back'] == '뒤로' and cd0['rcHidden'] is True and cd0['txN'] == tx_before3, cd0)
    pg.evaluate("() => { document.getElementById('v419CardOk').click(); }"); pg.wait_for_timeout(400)
    cd1 = J(pg, "(function(){ var s=document.getElementById('v419CardSheet'); var c=jb417Ux.pos.cart(); return { hidden: !s || s.hidden, lines: c.lines.length }; })()")
    check('②-b12 카드 [확인] → 안내 닫힘 · 장바구니 유지(결제 처리 안 함)', cd1['hidden'] is True and cd1['lines'] >= 1, cd1)
    ad0 = J(pg, "(function(){ var ad=window.jb417PosAdapter; var st=ad.onQrWebhookStatus(function(){}); return { fn: typeof ad.onQrWebhookStatus, st: st }; })()")
    check('②-b13 jb417PosAdapter.onQrWebhookStatus stub 자리 — 외부 호출 없이 state stub 반환', ad0['fn'] == 'function' and ad0['st']['state'] == 'stub' and ad0['st']['error'] == 'not_configured', ad0)
    # 예약 손님 [영수증 보내기] → 결제 완료 + 손님 BeeChat 영수증 전송 확인창
    pg.evaluate("() => { jb417Ux.pos.clearCart(); jb417Ux.pos.cartFromBooking('bk_auto'); }"); pg.wait_for_timeout(400)
    pg.evaluate("() => { document.getElementById('v419PosPay').click(); }"); pg.wait_for_timeout(350)
    pg.evaluate("() => { document.querySelector('[data-v419-method=\"cash\"]').click(); }"); pg.wait_for_timeout(450)
    rs0 = J(pg, "(function(){ var s=document.getElementById('v419CashSend'); return { dis: s? s.disabled : null, txt: s? s.textContent : '' }; })()")
    check('②-b14 예약 손님 장바구니 → 현금 확인 시트 [영수증 보내기] 활성', rs0['dis'] is False and rs0['txt'] == '영수증 보내기', rs0)
    pg.evaluate("() => { window.__MOCK.reqs.length=0; document.getElementById('v419CashSend').click(); }"); pg.wait_for_timeout(900)
    rs1 = J(pg, "(function(){ var c=document.getElementById('v418Confirm'); var rc=document.getElementById('v417PosRc'); var tx=jb417Ux.posTxns('2027-01-01'); var last=tx[tx.length-1]||{}; return { cfm: !!(c && !c.hidden), msg:(document.getElementById('v418CfmTtl')||{}).textContent||'', rcOpen: !!(rc && !rc.hidden), pay:last.payMethod, name:last.name }; })()")
    check('②-b15 [영수증 보내기] → 결제 완료 + 영수증 발행 + 손님 BeeChat 영수증 전송 확인창("%s")' % rs1.get('msg'),
          rs1['cfm'] is True and rs1['rcOpen'] and rs1['pay'] == 'cash' and rs1['msg'] == '윤손님께 800 THB 영수증을 보낼까요?', rs1)
    pg.evaluate("() => { var y=document.getElementById('v418CfmYes'); if (y) y.click(); }"); pg.wait_for_timeout(800)
    rs2 = J(pg, "(function(){ var reqs=(window.__MOCK.reqs||[]).filter(function(r){ return r.m==='POST' && r.p==='/booking-rooms/br_auto/messages'; }); return { n: reqs.length, body: reqs.length? String(reqs[0].body.text||'').slice(0,40) : '' }; })()")
    check('②-b16 [보내기] → POST /booking-rooms/br_auto/messages 영수증 카드 전송', rs2['n'] >= 1 and rs2['body'].startswith('[영수증] 윤손님'), rs2)
    pg.evaluate("() => { try { jb417Ux.receiptClose(); } catch(e) {} try { jb418Ux.closeConfirm(); } catch(e) {} jb417Ux.pos.clearCart(); }"); pg.wait_for_timeout(400)

    print('\n[④ 142번 — 오너 계정 최초 자동 ON · 수동 기억 · 오너 모드 ON/OFF 토글 · OFF 아바타 탭 → [오너 모드 켜기]]')
    pg.evaluate("() => { try { JB_CH3_MESSENGER.open({tab:'friends'}); } catch(e){} }"); pg.wait_for_timeout(900)
    o0 = J(pg, """(function(){ var st=JB_CH3_MESSENGER.getState(); var line=document.getElementById('v366ProfileLine'); var av=line? line.querySelector('.ch3-av') : null; var btn=document.getElementById('v420OwnerToggleBtn');
      return { tab: st.tab, line: !!line, btn: !!btn, btnTxt: btn? btn.textContent : '', avDisplay: av? getComputedStyle(av).display : '', ownerOn: jb410OwnerMode.isOn(), ls:(function(){ try{ return localStorage.getItem('jb410_owner_mode_on'); }catch(e){ return ''; } })() }; })()""")
    if o0.get('tab') != 'friends' or not o0.get('line'):
        pg.evaluate("() => { var b=document.querySelector('#ch3Tabs5 [data-act=\"tab\"][data-tab=\"friends\"]'); if (b) b.click(); }"); pg.wait_for_timeout(900)
        o0 = J(pg, """(function(){ var st=JB_CH3_MESSENGER.getState(); var line=document.getElementById('v366ProfileLine'); var av=line? line.querySelector('.ch3-av') : null; var btn=document.getElementById('v420OwnerToggleBtn');
          return { tab: st.tab, line: !!line, btn: !!btn, btnTxt: btn? btn.textContent : '', avDisplay: av? getComputedStyle(av).display : '', ownerOn: jb410OwnerMode.isOn(), ls:(function(){ try{ return localStorage.getItem('jb410_owner_mode_on'); }catch(e){ return ''; } })() }; })()""")
    check('④-142-1 오너 모드 ON — 상단 내 프로필(#v366ProfileLine) 자기 프로필 사진 자리 숨김 + 그 자리에 ON/OFF 토글 버튼("오너 모드 ON")',
          o0['line'] and o0['btn'] and o0['btnTxt'] == '오너 모드 ON' and o0['avDisplay'] == 'none' and o0['ownerOn'] is True, o0)
    check('④-142-2 오너 계정 최초 접속(localStorage null) → 자동 ON 으로 시작 (값 \'1\' 기억)', o0['ls'] == '1' and o0['ownerOn'] is True, o0)
    shot(pg, 'v420_12_owner_header_toggle_1280.png')
    # 토글 버튼 클릭 → OFF (수동 '0' 기억)
    pg.evaluate("() => { var b=document.getElementById('v420OwnerToggleBtn'); if (b) b.click(); }"); pg.wait_for_timeout(1500)
    o1 = J(pg, """(function(){ var line=document.getElementById('v366ProfileLine'); var av=line? line.querySelector('.ch3-av') : null; var btn=document.getElementById('v420OwnerToggleBtn');
      return { ownerOn: jb410OwnerMode.isOn(), ls:(function(){ try{ return localStorage.getItem('jb410_owner_mode_on'); }catch(e){ return ''; } })(), btn: !!btn, avDisplay: av? getComputedStyle(av).display : '', tab: JB_CH3_MESSENGER.getState().tab }; })()""")
    check('④-142-3 ON/OFF 토글 클릭 → 오너 모드 OFF · 수동 \'0\' 기억 · 프로필 사진 복귀', o1['ownerOn'] is False and o1['ls'] == '0' and o1['btn'] is False and o1['avDisplay'] != 'none', o1)
    pg.wait_for_timeout(1200)
    o2 = J(pg, "({ on: jb410OwnerMode.isOn(), ls:(function(){ try{ return localStorage.getItem('jb410_owner_mode_on'); }catch(e){ return ''; } })() })")
    check('④-142-4 수동 OFF(\'0\') 는 자동 ON 재평가에서 되돌아가지 않음 (자정·재접속에도 OFF 기억)', o2['on'] is False and o2['ls'] == '0', o2)
    # OFF 상태 — 프로필 사진 탭 → [오너 모드 켜기]
    pg.evaluate("() => { try { JB_CH3_MESSENGER.open({tab:'friends'}); } catch(e){} var b=document.querySelector('#ch3Tabs5 [data-act=\"tab\"][data-tab=\"friends\"]'); if (b) b.click(); }"); pg.wait_for_timeout(1000)
    pg.evaluate("() => { var av=document.querySelector('#v366ProfileLine .ch3-av'); if (av) av.click(); }"); pg.wait_for_timeout(500)
    o3 = J(pg, """(function(){ var s=document.getElementById('v420OwnerSheet'); var btn=document.getElementById('v420OwnerOnBtn'); return { open: !!(s && !s.hidden), btn: btn? btn.textContent : '', sheetTxt: s? s.innerText.slice(0,120) : '' }; })()""")
    check('④-142-5 오너 모드 OFF — 자기 프로필 사진 탭 → 바로 [오너 모드 켜기] 표시', o3['open'] and o3['btn'] == '오너 모드 켜기', o3)
    shot(pg, 'v420_13_owner_off_avatar_tap_1280.png')
    pg.evaluate("() => { document.getElementById('v420OwnerOnBtn').click(); }"); pg.wait_for_timeout(1500)
    o4 = J(pg, "({ on: jb410OwnerMode.isOn(), ls:(function(){ try{ return localStorage.getItem('jb410_owner_mode_on'); }catch(e){ return ''; } })(), sheetHidden: (function(){ var s=document.getElementById('v420OwnerSheet'); return !s || s.hidden; })() })")
    check('④-142-6 [오너 모드 켜기] 클릭 → 오너 모드 ON (\'1\' 기억) · 시트 닫힘', o4['on'] is True and o4['ls'] == '1' and o4['sheetHidden'] is True, o4)
    pg.evaluate("() => { try { jb410OwnerMode.setOn(true); } catch(e){} if (!jb402TabletDesktop.isSplit()) { try { jb402TabletDesktop.preset3(); } catch(e){} } }"); pg.wait_for_timeout(1500)

    print('\n[④-145 도크 ON 내부 ch3 하단 밀착 · #v402Dock env(safe-area-inset-bottom) 이중 여백 정리]')
    h0 = J(pg, """(function(){ var dock=document.getElementById('v402Dock'); var root=document.documentElement; var tabs=document.querySelector('#ch3App .ch3-tabs');
      var old = root.style.getPropertyValue('--jb-sab'); root.style.setProperty('--jb-sab','24px');
      var cs=getComputedStyle(dock); var pb=cs.paddingBottom;
      root.style.removeProperty('--jb-sab'); if (old) root.style.setProperty('--jb-sab', old);
      var dk=dock.getBoundingClientRect(); var app=document.getElementById('ch3App'); var ar=app? app.getBoundingClientRect() : null;
      return { pbWhenSab24: pb, tabsPb: tabs? getComputedStyle(tabs).paddingBottom : '', dockTop: Math.round(dk.top), appBottom: ar? Math.round(ar.bottom) : 0, appBottomCss: app? getComputedStyle(app).bottom : '' }; })()""")
    check('④-145-1 #v402Dock 아래 패딩이 --jb-sab(앱 네이티브 인셋 0) 를 따라 env(safe-area-inset-bottom) 이중 여백 제거 — --jb-sab 24px 실험 시 padding-bottom %s · 도크 ON 시 내부 ch3 탭 아래 여백 4px 고정' % h0.get('pbWhenSab24'),
          h0['pbWhenSab24'] == '30px' and h0['tabsPb'] == '4px' and abs(h0['dockTop'] - h0['appBottom']) <= 2, h0)

    print('\n[⑩ Google 로그인 하네스 · pageerror 0]')
    check('⑩-1 AndroidBridge.beechatGoogleSignIn 패치 존재(Google 로그인 창 호출 경로 정상)', J(pg, "typeof AndroidBridge !== 'undefined' && typeof AndroidBridge.beechatGoogleSignIn === 'function'") is True)
    check('①~④, ⑤, ⑥, 142/145/146 오너 흐름 pageerror 0', errs == [], errs[:4])
    ctx.close()

    # ========================================================================
    #  Context B — 일반 유저 390×844 : 오너 모드 기본 OFF · 오너 계정 아님
    # ========================================================================
    print('\n[④-142-7 일반 유저 계정 — 오너 모드 최소 기본 OFF 유지 · 145 세로 2분할 밀착 · Google 로그인]')
    ctxm, pgm, errsm = boot_ctx(br, 390, 844, owner=False, bridge=BRIDGE_REC)
    pgm.wait_for_timeout(1200)
    g0 = J(pgm, """(function(){ return { on: jb410OwnerMode.isOn(), ls:(function(){ try{ return localStorage.getItem('jb410_owner_mode_on'); }catch(e){ return ''; } })(), acct: jb410OwnerMode.isOwnerAccount(), hasBtn: !!document.getElementById('v420OwnerToggleBtn') }; })()""")
    check('④-142-7 일반 유저 계정 — localStorage 값 없음 · 오너 모드 OFF 유지 · 토글 버튼 없음', g0['on'] is False and (g0['ls'] is None or g0['ls'] == '') and g0['acct'] is False and g0['hasBtn'] is False, g0)
    check('④-일반 유저 흐름 pageerror 0', errsm == [], errsm[:4])
    ctxm.close()
    br.close()

print('\n==== v420 QA 결과: PASS %d · FAIL %d ====' % (PASS, FAIL))
if FAILS:
    print('FAIL 목록:')
    for f in FAILS: print('  - ' + f)
sys.exit(1 if FAIL else 0)
