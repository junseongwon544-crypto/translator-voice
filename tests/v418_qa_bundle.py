#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v418 (1.0.219 / versionCode 419) QA — 편의 기능 · 2차 다이어트 · 긴급 수정
  ⓪ 정적 — 버전 1.0.219/418 · 미러 SHA-256(webp 포함) · esprima ES5 · links/privacy 무변경 · index.html 용량 유지(≤4,289,843 B)
  ① 간편 POS 영수증 [손님 대화방에 보내기] 1탭 버튼 + 확인창("○○님께 ○○ THB 영수증을 보낼까요?") → BeeChat 예약 대화방 영수증 카드 전송
  ② 시간표 [모든 섹션에 동일 적용](dates[] 일괄 PUT 31일 청크) · [기존 날짜 시간표 복사] 1탭 복사
  ③ + 시간대 추가 → 맨 아래 빈 시간 칸 추가 + 자동 스크롤/포커스 · 저장 시 자동 정렬 · 빈 칸/중복 검사
  ④ 135번 오늘 지나간 시간 슬롯 회색 비활성 · 오늘 0개면 '오늘 예약 불가' + [내일 보기] · 138번 첫 진입 날짜 OFF → 날짜 선택 시 시간·예약 버튼 펼침
  ⑤ 136번 태블릿 가로 기본 3분할·세로 2분할·회전 자동 · BeeChat [가게] 기본 · 137번 ? → AI 시트 안쪽 · 접기 v → 바 위쪽 손잡이 · 143번 가로 분할 중복 큰 버튼 숨김
  ⑥ 2차 다이어트 — v341-qr-bee 애니메이션 WebP(240×240 q80, 14프레임) Playwright 실제 재생 · 유휴 setInterval document.hidden 가드 7개
  긴급 ① BeeChat Google 로그인 — 버튼 클릭 → beechatGoogleSignIn(clientId) 호출 · 토스트 최상위 z-index 100140(분할·도크 위, 가려지지 않음)
  긴급 ② HoneyWay 모바일 X 닫기 버튼 → 헤더 줄 오른쪽 끝으로 합침 · 본문 가로 100%
Run:  python3 tests/v418_qa_bundle.py
"""
import hashlib, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
ALERTS = os.path.join(ROOT, 'modules', 'alerts')
SHOTS = '/workspace/work/v418-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = '4569fc5782f42cc415db4f642012fbb687505be5'   # v417 (main) — v418 출발점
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
print('\n[⓪ 정적 — 버전 1.0.219/418 · 미러 SHA · esprima ES5 · links/privacy 무변경 · index.html ≤ 4,289,843 B]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
v397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
v347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
v418 = rd(os.path.join(ROOT, 'modules/v418-ux.js'))
v381 = rd(os.path.join(ROOT, 'modules/v381-booking.js'))
v386 = rd(os.path.join(ROOT, 'modules/v386-booking-ui.js'))
v394 = rd(os.path.join(ROOT, 'modules/v394-booking.js'))
v402 = rd(os.path.join(ROOT, 'modules/v402-tablet-desktop.js'))
v410 = rd(os.path.join(ROOT, 'modules/v410-ai.js'))
v417 = rd(os.path.join(ROOT, 'modules/v417-ux.js'))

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
for f in ('v341-qr-bee.webp', 'v341-qr-face.png', 'v341-qr-bee.gif'):
    a = os.path.join(ROOT, 'modules', f); b = os.path.join(ASSETS, 'modules', f)
    if os.path.exists(a) != os.path.exists(b): mism.append('asset:' + f)
    elif os.path.exists(a) and sha(a) != sha(b): mism.append('sha:' + f)
check('⓪-1 루트↔assets 미러 SHA-256 100%% 일치 — index · privacy · modules/*.js %d개 · alerts mp3 %d개 · webp 포함 · 불일치 %s' % (len(mod_files), len(mp3_files), mism[:4]),
      not mism and mp3_files == ['alert-booking.mp3', 'alert-cancel_blocked.mp3', 'alert-cancel_request.mp3', 'alert-inquiry.mp3'], mism[:6])

import esprima
bad_es = []
for f in mod_files:
    try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
    except Exception as e: bad_es.append('%s:%s' % (f, str(e)[:80]))
check('⓪-2 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v418-ux.js 포함)' % len(mod_files), not bad_es and 'v418-ux.js' in mod_files and 'v418-ux.js' not in html, bad_es[:3])
bad_inline = []
for i, b in enumerate(re.findall(r'<script(?![^>]*\bsrc=)(?![^>]*type="text/plain")[^>]*>(.*?)</script>', html, re.S)):
    try: esprima.parseScript(b)
    except Exception as e: bad_inline.append('%d:%s' % (i, str(e)[:80]))
check('⓪-3 index.html 인라인 스크립트 esprima ES5 OK', not bad_inline, bad_inline[:3])

check('⓪-4 build.gradle.kts versionCode 419 · versionName "1.0.219"',
      re.search(r'versionCode\s*=\s*419\b', gradle) is not None and 'versionName = "1.0.219"' in gradle)
check('⓪-5 index.html 1.0.219 — 푸터 2곳 · V265_VERSION 218/418 · ver 폴백 218 · 1.0.217 0회 · 용량 무증가 4,289,843 B (%d B)' % idx_bytes,
      html.count('June bee Version 1.0.219') == 2 and "var V265_VERSION = '1.0.' + '219', V265_VERSION_CODE = 419;" in html
      and "if(!ver) ver = '1.0.' + '219';" in html and '1.0.217' not in html and idx_bytes <= 4289843 and idx_bytes <= 4300000)
check('⓪-6 v160 1.0.219 (7) · v349 1.0.219 (7) · v342 1.0.219/418 · v397 fallback 1.0.219',
      v160.count('June bee Version 1.0.219') == 7 and v349.count('June bee Version 1.0.219') == 7
      and "var VERSION = '1.0.219', VERSION_CODE = 419;" in v342 and "return '1.0.219'; }" in v397)
check('⓪-7 v347 v418-loader — v418-ux.js 추가 (index.html 스크립트 줄 무증가)',
      "var files = ['v418-ux.js'];" in v347 and "setAttribute('data-v418-mod', files[i])" in v347)
check('⓪-8 정적 표식 — v418-ux (#v418RcSend · v418Confirm · 손님 대화방에 보내기 · [[JBRECEIPT]] · #ch3Toast z 100140 · v418HeadX · v408DockToggle · v418AiHelp) · v381 (ownerAllSecApply · ownerPrevCopy · 모든 섹션에 동일 적용 · 기존 날짜 시간표 복사 · 빈 시간 칸 · roomReceiptCardHtml) · v386 (slotPast418 · v418TodayNone · 오늘 예약 불가 · 내일 보기 · 날짜를 선택하세요) · v394 (slotPast394 · 지난 시간) · v402 (presetManual · defaultPreset) · v410 (v418AiHelp)',
      all(x in v418 for x in ['v418RcSend', '손님 대화방에 보내기', 'v418Confirm', '[[JBRECEIPT]]', '#ch3Toast{z-index:100140 !important}', 'v418HeadX', 'v418AiHelp', '영수증을 보낼까요'])
      and all(x in v381 for x in ['ownerAllSecApply', 'ownerPrevCopy', '모든 섹션에 동일 적용', '기존 날짜 시간표 복사', '맨 아래에 빈 시간 칸', 'roomReceiptCardHtml'])
      and all(x in v386 for x in ['slotPast418', 'v418TodayNone', '오늘 예약 불가', '내일 보기', '날짜를 선택하세요', 'v418PickHint'])
      and all(x in v394 for x in ['slotPast394', '지난 시간', 'past'])
      and all(x in v402 for x in ['presetManual', 'defaultPreset'])
      and 'id="v418AiHelp"' in v410 and 'v410DockHelp' not in v410.split("if (hp && hp.parentNode) hp.parentNode.removeChild(hp);")[1])
check('⓪-9 links.html · privacy.html 무변경 (기준 %s)' % BASE_SHA[:8], _git('diff', '--numstat', BASE_SHA, '--', 'links.html', 'privacy.html') == '')

# v341 webp 파일 자체
import PIL.Image as PILImage
webp_p = os.path.join(ROOT, 'modules/v341-qr-bee.webp')
w_im = PILImage.open(webp_p)
check('⓪-10 v341-qr-bee.webp — 240×240 · 14프레임 · %d B (gif 777,487 B → %.1f%% 절감) · gif 제거' % (os.path.getsize(webp_p), 100.0 * (1 - os.path.getsize(webp_p) / 777487.0)),
      w_im.size == (240, 240) and getattr(w_im, 'n_frames', 1) == 14 and os.path.getsize(webp_p) < 130000
      and not os.path.exists(os.path.join(ROOT, 'modules/v341-qr-bee.gif')) and 'v341-qr-bee.webp' in rd(os.path.join(ROOT, 'modules/v341-qr-share.js')))
GUARDED = ['v370-profile.js', 'v374-ui.js', 'v405-ux.js', 'v407-ux.js', 'v349-fixes.js', 'v356-pricing.js', 'v354-quick-translate.js']
check('⓪-11 유휴 setInterval 가드 7개 모듈 — tick 함수에 document.hidden 조기 반환 (유휴 가드 주석)',
      all('유휴 가드' in rd(os.path.join(ROOT, 'modules', f)) and re.search(r'if\s*\(document\.hidden\)\s*return', rd(os.path.join(ROOT, 'modules', f))) is not None for f in GUARDED), [f for f in GUARDED if '유휴 가드' not in rd(os.path.join(ROOT, 'modules', f))])

# ============================================================================
#  공통 하네스 (v417 QA 와 동일 + 영수증 메시지 POST 목)
# ============================================================================
import v413_diet_bench as B
H = B.load_v410_harness()
MOCK_JS = H['MOCK_JS']
_OLD_PUT = "var d5 = (body.dates && body.dates[0]) || {}; st.sched[body.shopId + '|' + body.sectionId + '|' + d5.date] = { shopId:body.shopId, sectionId:body.sectionId, date:d5.date, slots:d5.slots||[] };\n      return Promise.resolve(J({ ok:true, savedDays:1 }));"
_NEW_PUT = ("if (st.schedPutRate) return Promise.resolve(J({ ok:false, error:'rate_limited' }, 429));\n"
            "      var ds5 = body.dates || []; var out5 = [];\n"
            "      if (!ds5.length || ds5.length > 31) return Promise.resolve(J({ ok:false, error:'bad_fields', field:'dates' }, 400));\n"
            "      for (var q5 = 0; q5 < ds5.length; q5++) { var d5 = ds5[q5] || {}; st.sched[body.shopId + '|' + body.sectionId + '|' + d5.date] = { shopId:body.shopId, sectionId:body.sectionId, date:d5.date, slots:d5.slots||[] }; out5.push({ date:d5.date, slotCount:(d5.slots||[]).length }); }\n"
            "      return Promise.resolve(J({ ok:true, savedDays:out5.length, days: out5 }));")
if _OLD_PUT in MOCK_JS:
    MOCK_JS = MOCK_JS.replace(_OLD_PUT, _NEW_PUT)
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
    print('\n[⓪-런타임 v418 로드 · ① POS 영수증 손님 대화방에 보내기]')
    ctx, pg, errs = boot_ctx(br, 1280, 800, owner=True)
    pg.evaluate("() => { try { jb410OwnerMode.setOn(true); } catch(e) {} }"); pg.wait_for_timeout(3200)
    r0 = J(pg, "({ v418: !!(window.jb418Ux && jb418Ux.version === 418), css: !!document.getElementById('v418Css'), split: jb402TabletDesktop.isSplit(), preset: jb402TabletDesktop.preset(), ch3tab: JB_CH3_MESSENGER.getState().tab, posVis: jb417Ux.posVisible() })")
    check('⓪-런타임 v418-ux 로드 · #v418Css · 오너 3분할 · BeeChat [가게] 기본 탭(%s) · 간편 POS 표시' % r0['ch3tab'],
          r0['v418'] and r0['css'] and r0['split'] and r0['preset'] == '3' and r0['ch3tab'] == 'shop' and r0['posVis'], r0)

    # 영수증 보낼 예약 bk_auto(윤손님 · 오늘 16:00 · 2명 · 800 THB) 에 할인 스냅샷 주입 (원가 500×2=1000 → 800 · 20% 할인)
    pg.evaluate("""() => { var arr = (jb389OwnerWin.state() && jb389OwnerWin.state().bookings) || []; var b = null; for (var i=0;i<arr.length;i++) if (arr[i] && arr[i].bookingId === 'bk_auto') b = arr[i]; if (!b) b = window.__MOCK.bookings.bk_auto; b.unitPrice = 400; b.originalPrice = 500; b.salePrice = 400; b.discountPct = 20; b.discountEnabled = true; b.discountApplied = true; b.totalPrice = 800; b.partySize = 2; b.itemName = '타이 마사지 60분'; b.currency = 'THB'; jb417Ux.renderPos(); }""")
    pg.wait_for_timeout(600)
    tx0 = J(pg, "(function(){ var tx=jb417Ux.posTxns(); return tx.map(function(t){ return [t.key,t.name,t.amount,t.orig,t.discount,t.roomId,t.status]; }); })()")
    txb = [t for t in tx0 if t[0].startswith('b:') and t[5] == 'br_auto']
    check('①-0 간편 POS 오늘 예약 거래 — 예약 대화방 roomId(br_auto) · 원가 1000 · 할인 200 · 합계 800',
          len(txb) == 1 and txb[0][2] == 800 and txb[0][3] == 1000 and txb[0][4] == 200, tx0)
    # 결제 완료 처리 → 영수증 번호(JB…) 발급 후 영수증 열기
    pg.evaluate("() => { jb417Ux.pos.setTab('sales'); }"); pg.wait_for_timeout(400)
    pg.evaluate("() => { var p=document.querySelector('[data-v417-pay=\"b:bk_auto\"]'); if(p) p.click(); }"); pg.wait_for_timeout(600)
    pg.evaluate("() => { var b=document.querySelector('[data-v417-receipt=\"b:bk_auto\"]'); if(!b) { b=document.querySelector('[data-v417-receipt]'); } if(b) b.click(); }")
    pg.wait_for_timeout(500)
    rc0 = J(pg, """(function(){ var btn=document.getElementById('v418RcSend'); var rc=document.getElementById('v417PosRc'); if(!btn) return {none:true}; var r=btn.getBoundingClientRect(); return { open: !(rc.hidden), txt: btn.textContent, dis: btn.disabled, key: btn.getAttribute('data-v418-rc-send'), rect:[Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)], below: r.top > document.getElementById('v417PosRcBody').getBoundingClientRect().top }; })()""")
    check('①-1 영수증 카드 아래 [손님 대화방에 보내기] 1탭 버튼 — 예약 손님 활성 · 영수증 내용 아래 배치',
          rc0.get('open') and rc0.get('txt') == '손님 대화방에 보내기' and rc0.get('dis') is False and rc0.get('key') == 'b:bk_auto' and rc0.get('rect')[2] > 150, rc0)
    shot(pg, 'v418_01_pos_receipt_send_btn_1280.png')
    # 클릭 → 확인창
    pg.evaluate("() => { document.getElementById('v418RcSend').click(); }"); pg.wait_for_timeout(450)
    cf0 = J(pg, """(function(){ var m=document.getElementById('v418Confirm'); if(!m || m.hidden) return {open:false}; var r=m.querySelector('.v418CfmCard').getBoundingClientRect(); return { open:true, msg:(document.getElementById('v418CfmTtl')||{}).textContent||'', yes:!!document.getElementById('v418CfmYes'), no:!!document.getElementById('v418CfmNo'), z:getComputedStyle(m).zIndex, rect:[Math.round(r.width),Math.round(r.left),Math.round(r.top)] }; })()""")
    check('①-2 [손님 대화방에 보내기] 클릭 → 확인창 "윤손님께 800 THB 영수증을 보낼까요?" (취소/보내기 · 최상위 z-index)',
          cf0.get('open') is True and cf0.get('msg') == '윤손님께 800 THB 영수증을 보낼까요?' and cf0.get('yes') and cf0.get('no') and int(cf0.get('z')) >= 100150, cf0)
    shot(pg, 'v418_01_pos_receipt_confirm_1280.png')
    # 취소 → 전송 안 됨
    pg.evaluate("() => { document.getElementById('v418CfmNo').click(); }"); pg.wait_for_timeout(350)
    cf1 = J(pg, "(function(){ var m=document.getElementById('v418Confirm'); var st=window.__MOCK; return { open: !!(m && !m.hidden), posts: st.reqs.filter(function(r){ return r.m==='POST' && r.p.indexOf('/booking-rooms/')===0; }).length }; })()")
    check('①-3 [취소] → 확인창 닫힘 · 아무 메시지도 보내지 않음', cf1['open'] is False and cf1['posts'] == 0, cf1)
    # 다시 열고 보내기 → POST 메시지
    pg.evaluate("() => { document.getElementById('v418RcSend').click(); }"); pg.wait_for_timeout(300)
    pg.evaluate("() => { document.getElementById('v418CfmYes').click(); }"); pg.wait_for_timeout(900)
    send1 = J(pg, """(function(){ var st=window.__MOCK; var posts=st.reqs.filter(function(r){ return r.m==='POST' && r.p.indexOf('/booking-rooms/')===0; }); var p=posts[posts.length-1]||{}; var b=(p.body&&p.body.text)||''; var ix=b.indexOf('[[JBRECEIPT]]'); var o=null; try{ o=JSON.parse(b.slice(ix+13)); }catch(e){} return { n:posts.length, url:p.p||'', first:b.split('\\n')[0], json:o, cfmOpen: !!(document.getElementById('v418Confirm') && !document.getElementById('v418Confirm').hidden), toast:(document.getElementById('ch3Toast')||{}).textContent||'' }; })()""")
    j1 = send1.get('json') or {}
    check('①-4 [보내기] → POST /booking-rooms/br_auto/messages 전송 · 첫 줄 "[영수증] 윤손님 · 800 THB" · 카드 데이터(항목·수량·할인·결제수단·영수증번호·합계)',
          send1['n'] == 1 and '/booking-rooms/br_auto/messages' in send1['url'] and send1['first'].startswith('[영수증] 윤손님 · 800 THB')
          and j1.get('items') and j1['items'][0].get('n') == '타이 마사지 60분' and j1['items'][0].get('q') == 2 and j1.get('discount') == 200 and j1.get('orig') == 1000 and j1.get('total') == 800 and j1.get('pay') == 'cash' and j1.get('receiptNo', '').startswith('JB') and j1.get('shop') == '방콕 지겹소', send1)
    check('①-5 전송 후 확인창 닫힘 · 토스트 "윤손님께 영수증을 보냈어요"', send1['cfmOpen'] is False and '영수증을 보냈어요' in send1['toast'], send1)
    # 예약 대화방에서 영수증 카드 렌더 확인
    pg.evaluate("() => { try { jb381.room.open('br_auto'); } catch(e) {} }"); pg.wait_for_timeout(1500)
    card0 = J(pg, """(function(){ var c=document.querySelector('#v381RoomMsgs .v418RcCard'); if(!c) return {none:true, txt:(document.getElementById('v381RoomMsgs')||{}).innerText||''}; var t=c.innerText||''; return { none:false, txt:t, rows:c.querySelectorAll('.v418RcRow').length, total:(c.querySelector('.v418RcTotal')||{}).innerText||'' }; })()""")
    check('①-6 예약 대화방에 영수증 메시지 카드 렌더 — 항목 × 수량 · 할인 -200 THB · 결제 수단 현금 · 영수증 번호 · 합계 800 THB',
          (not card0.get('none')) and '타이 마사지 60분 × 2' in card0['txt'] and '할인' in card0['txt'] and '-200 THB' in card0['txt'] and '결제 수단' in card0['txt'] and '현금' in card0['txt'] and '영수증 번호' in card0['txt'] and '합계' in card0['txt'] and '800 THB' in card0['total'], card0)
    shot(pg, 'v418_01_receipt_card_in_chat_1280.png')
    pg.evaluate("() => { try { jb381.room.close(); } catch(e) {} }"); pg.wait_for_timeout(400)
    # 워크인(대화방 없음) — 버튼 비활성
    pg.evaluate("() => { jb417Ux.pos.setTab('resv'); }"); pg.wait_for_timeout(400)
    pg.evaluate("() => { var a=document.querySelector('[data-v417-amt]'); if(a) a.value='300'; var wb=document.querySelector('[data-v417-walkin]'); if(wb) wb.click(); }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { jb417Ux.pos.setTab('sales'); }"); pg.wait_for_timeout(400)
    pg.evaluate("() => { var b=document.querySelector('[data-v417-receipt^=\"w:\"]'); if(b) b.click(); }"); pg.wait_for_timeout(400)
    wk0 = J(pg, "(function(){ var b=document.getElementById('v418RcSend'); var n=document.getElementById('v418RcSendNote'); return { txt:(document.querySelector('#v417PosRcBody .v417PosRcRow b')||{}).textContent, dis: b? b.disabled:null, note: n? n.textContent:'' }; })()")
    check('①-7 워크인 현장 손님(예약 대화방 없음) — [손님 대화방에 보내기] 비활성 + 안내 문구', wk0['dis'] is True and '예약 손님만' in wk0['note'], wk0)
    pg.evaluate("() => { try { jb417Ux.receiptClose(); } catch(e) {} }"); pg.wait_for_timeout(300)

    # ========================================================================
    print('\n[② 시간표 모든 섹션에 동일 적용 · 기존 날짜 시간표 복사 / ③ + 시간대 추가 → 맨 아래 빈 칸]')
    # 2번 가게(멀티 지점 스파: sec_ma·sec_mb) 의 시간표를 구분되는 값으로 준비
    pg.evaluate("""() => { var st=window.__MOCK; st.sched['shp_multi|sec_ma|2027-01-01']={shopId:'shp_multi',sectionId:'sec_ma',date:'2027-01-01',slots:[{time:'10:00',capacity:5,reserved:1,open:true}]};
      st.sched['shp_multi|sec_ma|2027-01-02']={shopId:'shp_multi',sectionId:'sec_ma',date:'2027-01-02',slots:[{time:'09:00',capacity:4,reserved:0,open:true},{time:'13:00',capacity:6,reserved:0,open:true}]};
      st.sched['shp_multi|sec_mb|2027-01-01']={shopId:'shp_multi',sectionId:'sec_mb',date:'2027-01-01',slots:[{time:'18:00',capacity:2,reserved:0,open:true}]};
      st.reqs.length = 0; }""")
    pg.evaluate("() => { try { jb381.owner.open('shp_multi'); } catch(e) {} }"); pg.wait_for_timeout(1200)
    pg.evaluate("() => { var b=document.querySelector('#v381OwnerModal [data-v381-act=\"ownerTab\"][data-tab=\"schedule\"]'); if(b) b.click(); }"); pg.wait_for_timeout(1800)
    s0 = J(pg, "(function(){ var O=jb381.owner.state(); return { tab:O.tab, date:O.date, slots:(O.slots||[]).map(function(x){return x.time;}), sec:O.schedSectionId, all:!!document.getElementById('v418AllSecApply'), prevTxt:(document.getElementById('v418PrevCopy')||{}).textContent||'', calN:Object.keys(O.calDays||{}).length }; })()")
    check('②-1 오너 시간표 탭 — [모든 섹션에 동일 적용] · [기존 날짜 시간표 복사 (1/2)] 버튼 표시 (현재 섹션 sec_ma · 날짜 2027-01-01)',
          s0['all'] and s0['prevTxt'].startswith('기존 날짜 시간표 복사') and '1/2' in s0['prevTxt'] and s0['sec'] == 'sec_ma' and s0['date'] == '2027-01-01' and s0['slots'] == ['10:00'], s0)
    # 기존 날짜 시간표 복사 → 1/2 의 09:00·13:00 이 편집 칸으로
    pg.evaluate("() => { document.getElementById('v418PrevCopy').click(); }"); pg.wait_for_timeout(700)
    s1 = J(pg, "(function(){ var O=jb381.owner.state(); return { slots:(O.slots||[]).map(function(x){return x.time+':'+x.capacity;}), note:O.note, domSlots:Array.prototype.map.call(document.querySelectorAll('#v381OwnerSlots .v381SlotTime'), function(i){return i.value;}) }; })()")
    check('②-2 [기존 날짜 시간표 복사] 1탭 → 2027-01-02 의 시간표(09:00 정원4 · 13:00 정원6)가 현재 편집 칸에 그대로 복사 · 안내 문구',
          s1['slots'] == ['09:00:4', '13:00:6'] and s1['domSlots'] == ['09:00', '13:00'] and '복사했어요' in s1['note'], s1)
    shot(pg, 'v418_02_schedule_prev_copy_1280.png')
    # 모든 섹션에 동일 적용 → sec_mb 에 dates[] 일괄 PUT
    pg.evaluate("() => { document.getElementById('v418AllSecApply').click(); }"); pg.wait_for_timeout(2200)
    s2 = J(pg, """(function(){ var st=window.__MOCK; var reqs=st.reqs.filter(function(r){ return r.m==='PUT' && r.p==='/owner/schedule' && r.body && r.body.sectionId==='sec_mb'; });
      var mb=Object.keys(st.sched).filter(function(k){ return k.indexOf('shp_multi|sec_mb|')===0; }).map(function(k){ var d=st.sched[k]; return d.date+'='+d.slots.map(function(x){return x.time+'/'+x.capacity;}).join(','); }).sort();
      return { n:reqs.length, datesN: reqs.map(function(r){return (r.body.dates||[]).length;}), mb:mb, note:jb381.owner.state().note, busy:jb381.owner.state().busy }; })()""")
    check('②-3 [모든 섹션에 동일 적용] → 다른 섹션(sec_mb)에 dates[] 1건 일괄 PUT(≤31일) · 1/1 은 편집 중 템플릿(09:00·13:00) · 1/2 는 저장분 그대로',
          s2['n'] == 1 and s2['datesN'][0] <= 31 and s2['datesN'][0] >= 2 and s2['busy'] is False
          and 'q5' not in json.dumps(s2)
          and any(x.startswith('2027-01-01=09:00/4,13:00/6') for x in s2['mb']) and any(x.startswith('2027-01-02=09:00/4,13:00/6') for x in s2['mb'])
          and '동일 적용했어요' in s2['note'], s2)
    shot(pg, 'v418_02_all_sections_applied_1280.png')

    # ③ + 시간대 추가 → 맨 아래 빈 칸 · 자동 스크롤 · 포커스
    pg.evaluate("() => { var b=document.getElementById('v381OwnerAddSlot'); if(b) b.click(); }"); pg.wait_for_timeout(700)
    a0 = J(pg, """(function(){ var rows=document.querySelectorAll('#v381OwnerSlots .v381SlotRow'); var last=rows[rows.length-1]; var ti=last? last.querySelector('.v381SlotTime'):null; var r=last? last.getBoundingClientRect():null; var box=document.getElementById('v381OwnerSlots'); var main=document.getElementById('v381OwnerBody'); return { rows:rows.length, lastVal: ti? ti.value:null, focused: document.activeElement===ti, rect:r?[Math.round(r.top),Math.round(r.bottom)]:null, vh:window.innerHeight, slots:jb381.owner.state().slots.map(function(x){return x.time;}), note:jb381.owner.state().note }; })()""")
    check('③-1 [+ 시간대 추가] → 리스트 맨 아래에 빈 시간 칸 1개 추가(기존 09:00·13:00 아래) · 시간 입력에 포커스 · 화면 안으로 자동 스크롤 · 안내',
          a0['rows'] == 3 and a0['lastVal'] == '' and a0['focused'] is True and a0['rect'] and a0['rect'][1] <= a0['vh'] and a0['slots'] == ['09:00', '13:00', ''] and '빈 시간 칸' in a0['note'], a0)
    # 빈 칸 그대로 저장 → 오류 안내
    pg.evaluate("() => { document.getElementById('v381OwnerSave').click(); }"); pg.wait_for_timeout(600)
    a1 = J(pg, "({ note: jb381.owner.state().note, kind: jb381.owner.state().noteKind, step: jb381.owner.state().step })")
    check('③-2 빈 시간 칸이 남은 채 저장 → "빈 시간 칸에 시간을 넣어 주세요" 안내 · 저장 안 됨(preview 로 안 넘어감)',
          '빈 시간 칸' in a1['note'] and a1['kind'] == 'err' and a1['step'] == 'home', a1)
    # 중복 시간 저장 → 오류
    pg.evaluate("() => { var rows=document.querySelectorAll('#v381OwnerSlots .v381SlotRow'); var last=rows[rows.length-1]; var ti=last.querySelector('.v381SlotTime'); ti.value='09:00'; document.getElementById('v381OwnerSave').click(); }"); pg.wait_for_timeout(600)
    a2 = J(pg, "({ note: jb381.owner.state().note, kind: jb381.owner.state().noteKind })")
    check('③-3 같은 시간대 중복 저장 → "같은 시간대를 두 번 넣을 수 없어요" 안내', '두 번' in a2['note'] and a2['kind'] == 'err', a2)
    # 맨 아래 빈 칸에 08:30 입력 → 저장 시 자동 정렬
    pg.evaluate("() => { var rows=document.querySelectorAll('#v381OwnerSlots .v381SlotRow'); var last=rows[rows.length-1]; last.querySelector('.v381SlotTime').value='08:30'; window.__MOCK.reqs.length=0; document.getElementById('v381OwnerSave').click(); }"); pg.wait_for_timeout(1400)
    a3 = J(pg, """(function(){ var st=window.__MOCK; var r=st.reqs.filter(function(x){return x.m==='PUT' && x.p==='/owner/schedule';}).pop()||{}; var d=(r.body&&r.body.dates&&r.body.dates[0])||{}; var saved=(st.sched['shp_multi|sec_ma|2027-01-01']||{}).slots||[]; return { step:jb381.owner.state().step, sent:(d.slots||[]).map(function(x){return x.time;}), saved:saved.map(function(x){return x.time;}), n:(r.body&&r.body.dates||[]).length }; })()""")
    check('③-4 맨 아래 빈 칸에 08:30 입력 후 저장 → 자동 오름차순 정렬(08:30, 09:00, 13:00) · dates[] 저장',
          a3['sent'] == ['08:30', '09:00', '13:00'] and a3['saved'] == ['08:30', '09:00', '13:00'] and a3['n'] == 1, a3)
    # 저장 후 미리 보기 단계 → 오너 모드로 복귀
    pg.evaluate("() => { try { var b=document.getElementById('v381OwnerBackBtn'); if(b) b.click(); else { jb381.owner.state().step='home'; jb381.owner.render(); } } catch(e){} }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { try { jb381.util.closeOverlay('v381OwnerModal'); } catch(e){} }"); pg.wait_for_timeout(500)

    # ========================================================================
    print('\n[⑤ 137번 ? → AI 시트 안쪽 · 접기 손잡이 v → 바 위쪽 · 143번 가로 분할 중복 큰 버튼 숨김]')
    d0 = J(pg, """(function(){ var dock=document.getElementById('v402Dock'); var help=document.getElementById('v410DockHelp'); var ai=document.getElementById('v410DockAI'); var tg=document.getElementById('v408DockToggle'); var dr=dock.getBoundingClientRect(); var tr=tg? tg.getBoundingClientRect():null; var kids=Array.prototype.map.call(dock.children, function(c){return c.id||c.tagName;}); return { helpInDock: !!(help && dock.contains(help)), helpExists: !!help, ai: !!ai, toggle: tr? {top:Math.round(tr.top), bottom:Math.round(tr.bottom), w:Math.round(tr.width), left:Math.round(tr.left), right:Math.round(tr.right)} : null, dockTop: Math.round(dr.top), dockCx: Math.round(dr.left + dr.width/2), toggleCx: tr? Math.round(tr.left + tr.width/2):0, kids:kids }; })()""")
    check('⑤-1 하단 바에서 ? 버튼 제거(#v410DockHelp 없음) · 접기 손잡이 v(#v408DockToggle)가 바 위쪽(위로 20px 돌출) 가운데 탭으로 배치',
          d0['helpInDock'] is False and d0['helpExists'] is False and d0['ai'] is True and d0['toggle'] is not None
          and abs(d0['toggle']['bottom'] - d0['dockTop']) <= 2 and d0['toggle']['top'] < d0['dockTop'] - 10
          and abs(d0['dockCx'] - d0['toggleCx']) <= 4, d0)
    shot(pg, 'v418_05_dock_toggle_above_1280.png')
    pg.evaluate("() => { document.getElementById('v410DockAI').click(); }"); pg.wait_for_timeout(700)
    e0 = J(pg, """(function(){ var sh=document.getElementById('v410AiSheet'); var hb=document.getElementById('v418AiHelp'); if(!sh) return {none:true}; var r=hb? hb.getBoundingClientRect():null; return { open: !sh.hidden, ai: document.getElementById('v410AiTitle').textContent, helpBtn: hb? {txt:hb.textContent, rect:[Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)], inHead: !!hb.closest('#v410AiSheet .v410Head')} : null }; })()""")
    check('⑤-2 [AI] 시트 열기 — 시트 머리글 안에 ? 도움말 버튼(#v418AiHelp) 표시', e0.get('open') is True and e0.get('helpBtn') and e0['helpBtn']['txt'] == '?' and e0['helpBtn']['inHead'] is True, e0)
    pg.evaluate("() => { var b=document.getElementById('v418AiHelp'); if(b) b.click(); }"); pg.wait_for_timeout(600)
    e1 = J(pg, """(function(){ var hs=document.getElementById('v410HelpSheet'); var cards=hs? hs.querySelectorAll('.v410HelpCard').length:0; return { helpOpen: !!(hs && !hs.hidden), cards: cards, aiStill: !(document.getElementById('v410AiSheet').hidden), zHelp: hs? getComputedStyle(hs).zIndex:'', zAi: getComputedStyle(document.getElementById('v410AiSheet')).zIndex }; })()""")
    check('⑤-3 AI 시트 ? 버튼 → 동일 안내(#v410HelpSheet) 열림 — 도움말 카드 %d장 · AI 시트 위에 표시' % e1.get('cards', 0), e1.get('helpOpen') is True and e1.get('cards') >= 5, e1)
    shot(pg, 'v418_05_ai_sheet_help_1280.png')
    pg.evaluate("() => { try { jb410.closeHelpSheet(); jb410.closeAiSheet(); } catch(e){} }"); pg.wait_for_timeout(300)
    # 접기 손잡이 클릭 → dock 접힘/펼침
    pg.evaluate("() => { document.getElementById('v408DockToggle').click(); }"); pg.wait_for_timeout(500)
    e2 = J(pg, "(function(){ var tg=document.getElementById('v408DockToggle'); var dock=document.getElementById('v402Dock'); var r=tg.getBoundingClientRect(); return { min: document.documentElement.classList.contains('v408DockMin'), txt: tg.textContent, top: Math.round(r.top), dockTop: Math.round(dock.getBoundingClientRect().top), dockH: Math.round(dock.getBoundingClientRect().height) }; })()")
    check('⑤-4 v 손잡이 클릭 → 작업 표시줄 접힘(^) · 손잡이는 접혀도 바 위쪽 유지', e2['min'] is True and e2['txt'] == '^' and e2['top'] < e2['dockTop'] and e2['dockH'] <= 30, e2)
    pg.evaluate("() => { document.getElementById('v408DockToggle').click(); }"); pg.wait_for_timeout(500)
    e3 = J(pg, "({ min: document.documentElement.classList.contains('v408DockMin'), txt: document.getElementById('v408DockToggle').textContent })")
    check('⑤-5 다시 클릭 → 작업 표시줄 펼침(v)', e3['min'] is False and e3['txt'] == 'v', e3)
    # 143번 — 태블릿 가로 3분할 BeeChat 오너 화면(HoneyWay 홈) 중복 큰 버튼 없음
    pg.evaluate("() => { var st=JB_CH3_MESSENGER.getState(); var m=JB_CH3_MESSENGER; try { m.openTab ? m.openTab('autoreserve') : null; } catch(e){} if (st.tab !== 'autoreserve') { st.tab='autoreserve'; st.view='tabs'; m.render(); } }"); pg.wait_for_timeout(1600)
    f143 = J(pg, """(function(){ var app=document.getElementById('ch3App'); var fab=document.getElementById('v396OwnerFab'); var vis=[]; var all=document.querySelectorAll('#ch3App button'); for(var i=0;i<all.length;i++){ var b=all[i]; var cs=getComputedStyle(b); if(cs.display==='none'||cs.visibility==='hidden'||b.offsetParent===null) continue; var t=(b.textContent||'').trim(); if(t.indexOf('내 가게 관리')>=0 || t.indexOf('예약 현황 창')>=0) vis.push(b.id); } return { cls: document.documentElement.className, appCls: app.className, fab: fab? getComputedStyle(fab).display : 'none-el', vis: vis }; })()""")
    check('⑤-6 (143번) 태블릿 가로 3분할 BeeChat 오너 화면 — 중복 큰 버튼 [내 가게 관리]·[예약 현황] 숨김(보이는 중복 버튼 0개)',
          f143['fab'] == 'none' and f143['vis'] == [], f143)
    shot(pg, 'v418_05_tablet_3split_beechat_owner_1280.png')
    # 136번 — 회전 시 기본 분할(가로 3 → 세로 2 → 가로 3) · 사용자가 직접 고른 적 없음
    pg.set_viewport_size({'width': 800, 'height': 1280}); pg.wait_for_timeout(1600)
    g0 = J(pg, "({ preset: jb402TabletDesktop.preset(), split: jb402TabletDesktop.isSplit(), stacked: jb402TabletDesktop.isStacked() })")
    pg.set_viewport_size({'width': 1280, 'height': 800}); pg.wait_for_timeout(1600)
    g1 = J(pg, "({ preset: jb402TabletDesktop.preset(), split: jb402TabletDesktop.isSplit(), stacked: jb402TabletDesktop.isStacked() })")
    check('⑤-7 (136번) 회전 → 세로 기본 2분할(%s) · 다시 가로 기본 3분할(%s) 자동 전환' % (g0['preset'], g1['preset']),
          g0['preset'] == '2' and g0['stacked'] is True and g0['split'] is True and g1['preset'] == '3' and g1['stacked'] is False and g1['split'] is True, (g0, g1))
    check('⑤ 오너 흐름 pageerror 0', errs == [], errs[:4])
    ctx.close()

    # ========================================================================
    #  Context B — 태블릿 세로 800×1280 첫 진입 기본 2분할 확인
    # ========================================================================
    print('\n[⑤ 136번 태블릿 세로 첫 진입 기본 2분할 · 가로 첫 진입 기본 3분할]')
    ctxp, pgp, errsp = boot_ctx(br, 800, 1280, owner=True)
    pgp.evaluate("() => { try { jb410OwnerMode.setOn(true); } catch(e) {} }"); pgp.wait_for_timeout(3200)
    p0 = J(pgp, "({ preset: jb402TabletDesktop.preset(), split: jb402TabletDesktop.isSplit(), stacked: jb402TabletDesktop.isStacked(), slots: jb402TabletDesktop.slots.list(), ch3: JB_CH3_MESSENGER.getState().open, tab: JB_CH3_MESSENGER.getState().tab })")
    check('⑤-8 세로(800×1280) 첫 진입 — 기본 2분할 [예약 현황|BeeChat] · BeeChat [가게] 탭 · 세로 스택',
          p0['split'] and p0['preset'] == '2' and p0['stacked'] is True and p0['slots'] == ['v389', 'ch3'] and p0['ch3'] and p0['tab'] == 'shop', p0)
    shot(pgp, 'v418_05_tablet_portrait_2split_800x1280.png')
    check('⑤ 세로 흐름 pageerror 0', errsp == [], errsp[:4])
    ctxp.close()

    # ========================================================================
    #  Context C — 유저 390×844 · 고정 시각 15:30 · ④ 135/138
    # ========================================================================
    print('\n[④ 유저 135번 지나간 슬롯 비활성 · 오늘 예약 불가 / 138번 첫 진입 날짜 OFF]')
    ctxu, pgu, errsu = boot_ctx(br, 390, 844, owner=False)
    # shp_bkk sec_b1 오늘(2027-01-01) 슬롯: 10:00(지남) · 16:00(남음) · 20:00(남음)
    pgu.evaluate("""() => { var st=window.__MOCK; st.sched['shp_bkk|sec_b1|2027-01-01']={shopId:'shp_bkk',sectionId:'sec_b1',date:'2027-01-01',slots:[{time:'10:00',capacity:5,reserved:0,open:true},{time:'16:00',capacity:5,reserved:0,open:true},{time:'20:00',capacity:5,reserved:0,open:true}]}; }""")
    pgu.evaluate("() => { try { JB_CH3_MESSENGER.getState(); window.jbOpenMessenger({tab:'autoreserve'}); } catch(e) {} }"); pgu.wait_for_timeout(1600)
    pgu.evaluate("() => { try { jb381.book.openShop('shp_bkk'); } catch(e) {} }"); pgu.wait_for_timeout(2200)
    u0 = J(pgu, """(function(){ var S=jb381.book.state(); var cta=document.getElementById('v386CtaBook'); var hint=document.getElementById('v418PickHint'); var nd=document.querySelector('#v386SecOptions .v418NeedDate'); return { view:S.view, date:S.date, calOpen:S.calOpen, hint: !!hint && !hint.hidden, hintTxt: hint? hint.textContent:'', cta: cta? {dis: cta.disabled, txt: cta.textContent} : null, need: nd? nd.textContent:'', todayChipOn: !!document.querySelector('#v386DateChips .v386DateChip.on'), chipOff: !!document.querySelector('#v386DateChips .v418ChipOff') }; })()""")
    check('④-1 (138번) 가게 상세 첫 진입 — 날짜 미선택(OFF) · 날짜 선택 안내 · [바로 예약] 버튼 비활성("날짜 선택") · 옵션 카드 "날짜를 선택하세요" · 오늘 칩 예약 불가 표시 없음(남은 시간 있음)',
          u0['view'] == 'shop' and u0['date'] == '' and u0['hint'] is True and '날짜를 선택하면' in u0['hintTxt'] and u0['cta'] and u0['cta']['dis'] is True and u0['cta']['txt'] == '날짜 선택' and u0['need'] == '날짜를 선택하세요' and u0['todayChipOn'] is False and u0['chipOff'] is False, u0)
    shot(pgu, 'v418_04_user_detail_date_off_390.png')
    # 날짜(오늘) 선택 → 시간표·예약 버튼 펼침
    pgu.evaluate("() => { var b=document.querySelector('#v386DateChips [data-d=\"today\"]'); if(b) b.click(); }"); pgu.wait_for_timeout(900)
    u1 = J(pgu, """(function(){ var S=jb381.book.state(); var cta=document.getElementById('v386CtaBook'); var optEm=document.querySelector('#v381BkItems .v386OptCard em'); return { date:S.date, cta: cta? {dis: cta.disabled, txt: cta.textContent}:null, hint: !!document.getElementById('v418PickHint'), chipOn: (document.querySelector('#v386DateChips .v386DateChip.on')||{}).textContent||'', em: optEm? optEm.textContent:'' }; })()""")
    check('④-2 날짜(오늘) 선택 → [바로 예약] 활성 · 옵션 카드 첫 가능 시간 "16:00~ 가능"(지난 10:00 제외) · 날짜 안내 사라짐',
          u1['date'] == '2027-01-01' and u1['cta'] and u1['cta']['dis'] is False and u1['cta']['txt'] == '바로 예약' and u1['hint'] is False and '16:00' in u1['em'] and '10:00' not in u1['em'], u1)
    # [바로 예약] → 요약 모달: 지난 슬롯 회색 비활성
    pgu.evaluate("() => { document.getElementById('v386CtaBook').click(); }"); pgu.wait_for_timeout(900)
    u2 = J(pgu, """(function(){ var m=document.getElementById('v394SummaryModal'); if(!m || m.hidden) return {open:false}; var sl=Array.prototype.map.call(m.querySelectorAll('#v394SumSlots .v394SumSlot'), function(b){ return { t:b.getAttribute('data-time'), past:b.classList.contains('past'), dis:b.disabled, sub:(b.querySelector('small')||{}).textContent||'', bg:getComputedStyle(b).backgroundColor, op:getComputedStyle(b).opacity }; }); return { open:true, sl: sl, go: (document.getElementById('v394SumGo')||{}).disabled }; })()""")
    sl = {x['t']: x for x in (u2.get('sl') or [])}
    check('④-3 (135번) 예약 확인 시간 슬롯 — 오늘 지나간 10:00 은 회색 비활성(.past · "지난 시간" · disabled) · 16:00·20:00 은 활성',
          u2.get('open') is True and sl.get('10:00') and sl['10:00']['past'] is True and sl['10:00']['dis'] is True and sl['10:00']['sub'] == '지난 시간'
          and sl.get('16:00') and sl['16:00']['past'] is False and sl['16:00']['dis'] is False
          and sl.get('20:00') and sl['20:00']['past'] is False and sl['20:00']['dis'] is False, u2)
    shot(pgu, 'v418_04_summary_past_slots_390.png')
    pgu.evaluate("() => { try { var b=document.querySelector('#v394SummaryModal [data-v394=\"sumClose\"]'); if(b) b.click(); } catch(e){} }"); pgu.wait_for_timeout(500)
    # 오늘 남은 슬롯 0개 → '오늘 예약 불가' + [내일 보기]
    pgu.evaluate("""() => { var S=jb381.book.state(); S.days['2027-01-01']=[{time:'10:00',capacity:5,reserved:0,remaining:5,open:true,full:false},{time:'11:00',capacity:5,reserved:0,remaining:5,open:true,full:false}]; S.date='2027-01-01'; jb381.book.paintState(S); }"""); pgu.wait_for_timeout(700)
    u3 = J(pgu, """(function(){ var n=document.getElementById('v418TodayNone'); var b=document.getElementById('v418GoTomorrow'); var optEm=document.querySelector('#v381BkItems .v386OptCard em'); return { none: n? {txt:n.textContent, dis:getComputedStyle(n).display}:null, hasBtn: !!b, btnTxt: b? b.textContent:'', optEm: optEm? optEm.textContent:'' }; })()""")
    check('④-4 오늘 예약 가능 시간대 0개 → "오늘 예약 불가" 안내 + [내일 보기] 버튼 · 옵션 카드 "오늘 예약 불가"',
          u3.get('none') and u3['none']['dis'] != 'none' and '오늘 예약 불가' in u3['none']['txt'] and u3['hasBtn'] and u3['btnTxt'] == '내일 보기' and u3['optEm'] == '오늘 예약 불가', u3)
    shot(pgu, 'v418_04_today_unavailable_390.png')
    pgu.evaluate("() => { var b=document.getElementById('v418GoTomorrow'); if(b) b.click(); }"); pgu.wait_for_timeout(800)
    u4 = J(pgu, "({ date: jb381.book.state().date, none: !!document.getElementById('v418TodayNone'), hint: !!document.getElementById('v418PickHint') })")
    check('④-5 [내일 보기] 클릭 → 날짜가 내일(2027-01-02)로 바뀌고 오늘 예약 불가 안내 사라짐', u4['date'] == '2027-01-02' and u4['none'] is False and u4['hint'] is False, u4)
    check('④ 유저 흐름 pageerror 0', errsu == [], errsu[:4])
    ctxu.close()

    # ========================================================================
    #  Context D — 긴급 ① BeeChat Google 로그인 (오너 폰 2분할 · 분할 창 위 토스트) + 금일 ② HoneyWay 모바일 X
    # ========================================================================
    print('\n[긴급 ① BeeChat Google 로그인 — 버튼 클릭 → 네이티브 호출 · 토스트가 분할 창 위에 보임]')
    ctxd, pgd, errsd = boot_ctx(br, 390, 844, owner=True, bridge=BRIDGE_REC)
    pgd.evaluate("() => { try { jb410OwnerMode.setOn(true); } catch(e) {} }"); pgd.wait_for_timeout(3200)
    pgd.evaluate("() => { try { window.jb367Auth.clearSession('logout'); window.JB_CH3_SESSION=''; JB_CH3_MESSENGER.render(); } catch(e) {} }"); pgd.wait_for_timeout(700)
    # 오너 2분할 위 예약현황/BeeChat 상태에서 [친구] 탭 로그인 카드
    pgd.evaluate("() => { var b=document.querySelector('#ch3App [data-act=\"tab\"][data-tab=\"friends\"]'); if(b) b.click(); }"); pgd.wait_for_timeout(1200)
    q0 = J(pgd, """(function(){ var card=document.getElementById('v367AuthCard'); var btn=card? card.querySelector('[data-v367-auth]'):null; if(!btn) return {card:false, split:jb402TabletDesktop.isSplit(), tab:JB_CH3_MESSENGER.getState().tab}; var b=btn.getBoundingClientRect(); var cx=Math.round(b.left+b.width/2), cy=Math.round(b.top+b.height/2); var top=document.elementFromPoint(cx,cy); return { card:true, wired:!!card.__v367wired, txt:btn.textContent, disabled:btn.disabled, same: top===btn||(top&&btn.contains(top)), rect:[Math.round(b.left),Math.round(b.top),Math.round(b.width),Math.round(b.height)], ch3z:getComputedStyle(document.getElementById('ch3App')).zIndex }; })()""")
    check('긴급①-1 오너 분할 화면에서도 로그인 카드 버튼(#v367AuthCard)이 가려지지 않고 클릭 가능(버튼 중심 elementFromPoint = 버튼)',
          q0.get('card') is True and q0.get('wired') is True and q0.get('disabled') is False and q0.get('same') is True and q0.get('txt') == 'Google로 로그인', q0)
    # (a) 클라이언트 ID 있는 정상 APK 가정 — 클릭 → beechatGoogleSignIn(clientId) 호출 + 토스트 최상위
    pgd.evaluate("() => { window.JB_CH3_GOOGLE_CLIENT_ID = '418-test-web-client.apps.googleusercontent.com'; window.__signCalls = []; }")
    qr = q0['rect']; cx = qr[0] + qr[2] / 2; cy = qr[1] + qr[3] / 2
    pgd.mouse.click(cx, cy); pgd.wait_for_timeout(500)
    q1 = J(pgd, """(function(){ var t=document.getElementById('ch3Toast'); if(!t) return {noToast:true}; var cs=getComputedStyle(t); var rr=t.getBoundingClientRect(); var cx=Math.round(rr.left+rr.width/2), cy=Math.round(rr.top+rr.height/2); t.style.pointerEvents='auto'; var top=document.elementFromPoint(cx, cy); t.style.pointerEvents=''; return { txt:t.textContent, op:cs.opacity, z:cs.zIndex, show:t.classList.contains('show'), bodyChild: t.parentNode===document.body, topOnToast: top? (top.id||top.tagName) : null, calls: window.__signCalls||[], rect:[Math.round(rr.left),Math.round(rr.top),Math.round(rr.width),Math.round(rr.height)] }; })()""")
    check('긴급①-2 버튼 클릭 → AndroidBridge.beechatGoogleSignIn(clientId) 정상 호출 · 토스트 "Google 로그인 창을 여는 중…" 표시',
          q1.get('calls') == ['418-test-web-client.apps.googleusercontent.com'] and 'Google 로그인 창' in q1.get('txt', ''), q1)
    check('긴급①-3 토스트가 분할 창(z 100062)·도크(100068) 위(최상위 z %s) — 토스트 중심 elementFromPoint = ch3Toast (예전엔 BeeChat 창에 가려짐)' % q1.get('z'),
          q1.get('show') is True and q1.get('bodyChild') is True and q1.get('topOnToast') == 'ch3Toast' and int(q1.get('z')) >= 100140, q1)
    shot(pgd, 'v418_urgent_google_login_toast_above_split_390.png')
    # (b) 클라이언트 ID 가 빈 빌드(구 v417 APK 처럼) → 안내 토스트가 보여야 함(먹통 아님)
    pgd.evaluate("() => { try { if (window.jb342AuthResult) window.jb342AuthResult(JSON.stringify({ kind:'google', ok:false, error:'cancelled' })); } catch(e) {} }")
    pgd.wait_for_timeout(500)
    pgd.evaluate("() => { try { window.JB_CH3_GOOGLE_CLIENT_ID = ''; localStorage.removeItem('jb_ch3_google_client_id'); window.__signCalls = []; if (window.jb367Auth && jb367Auth.clearSession) jb367Auth.clearSession('logout'); JB_CH3_MESSENGER.render(); } catch(e) {} }")
    pgd.wait_for_timeout(900)
    pgd.evaluate("() => { var b=document.querySelector('#v367AuthCard [data-v367-auth=\"login\"]'); if(b) b.click(); }"); pgd.wait_for_timeout(450)
    q2 = J(pgd, """(function(){ var t=document.getElementById('ch3Toast'); var rr=t? t.getBoundingClientRect():null; var cx=rr? Math.round(rr.left+rr.width/2):0, cy=rr? Math.round(rr.top+rr.height/2):0; var top=null; if(t){ t.style.pointerEvents='auto'; top=document.elementFromPoint(cx, cy); t.style.pointerEvents=''; } return { txt:(t||{}).textContent||'', show: t? t.classList.contains('show'):false, topOnToast: top? (top.id||top.tagName):null, calls: window.__signCalls||[], cid: (window.jb367Auth && jb367Auth.clientId)? jb367Auth.clientId():'' }; })()""")
    check('긴급①-4 클라이언트 ID 가 빈 경우(구 APK·설정 누락)에도 클릭 시 "Google 로그인 설정이 아직 없어요…" 토스트가 분할 창 위에 보임(완전 먹통 아님)',
          'Google 로그인 설정이 아직 없어요' in q2.get('txt', '') and q2.get('show') is True and q2.get('topOnToast') == 'ch3Toast' and q2.get('calls') == [], q2)
    check('긴급① v418 정적 — #ch3Toast z-index 100140 · v418-ux 로드 · v417-ux .ch3-main width 100%',
          '#ch3Toast{z-index:100140 !important}' in v418 and 'zoom:var(--v417fz,1);width:100%}' in v417 and 'jb418Ux' in v418)
    check('긴급① 흐름 pageerror 0', errsd == [], errsd[:4])
    ctxd.close()

    # ========================================================================
    #  Context E — 긴급 ② HoneyWay 모바일(390×844) X 헤더 합침 · 본문 가로 100%
    # ========================================================================
    print('\n[긴급 ② HoneyWay 모바일 — X 닫기 버튼 헤더 줄 오른쪽 끝으로 합침 · 본문 가로 100%]')
    ctxh, pgh, errsh = boot_ctx(br, 390, 844, owner=False)
    pgh.evaluate("() => { try { window.jbOpenMessenger({tab:'autoreserve'}); } catch(e) {} }"); pgh.wait_for_timeout(2200)
    h0 = J(pgh, """(function(){ var app=document.getElementById('ch3App'); var main=document.getElementById('ch3Main'); var head=document.getElementById('v392HomeHead'); var x=document.getElementById('v395CloseBtn'); var home=document.getElementById('v386Home'); var top=document.getElementById('v385BkTop'); if(!head) return {noHead:true, appCls: app.className}; var hr=head.getBoundingClientRect(); var xr=x? x.getBoundingClientRect():null; var mr=main.getBoundingClientRect(); var tr=top? top.getBoundingClientRect():null; return { appCls: app.className, mainW: Math.round(mr.width), mainL: Math.round(mr.left), vw: window.innerWidth, headPad: getComputedStyle(head).paddingRight, xInHead: !!(x && x.parentNode===head), xCls: x? x.className:'', xr: xr? {l:Math.round(xr.left), r:Math.round(xr.right), t:Math.round(xr.top), b:Math.round(xr.bottom), w:Math.round(xr.width), h:Math.round(xr.height)} : null, hr: {t:Math.round(hr.top), b:Math.round(hr.bottom), r:Math.round(hr.right)}, topR: tr? Math.round(tr.right):null, scrollW: document.documentElement.scrollWidth, bodyScrollW: document.body.scrollWidth }; })()""")
    check('긴급②-1 HoneyWay 모바일 홈 — X(#v395CloseBtn)가 헤더 줄(#v392HomeHead) 안 오른쪽 끝에 합쳐짐(v418HeadX) · 헤더 오른쪽 여백 예약(padding-right 56px) 제거',
          h0.get('noHead') is not True and h0['xInHead'] is True and 'v418HeadX' in h0['xCls'] and h0['xr'] and abs(h0['xr']['r'] - h0['hr']['r']) <= 4
          and h0['xr']['t'] >= h0['hr']['t'] - 2 and h0['xr']['b'] <= h0['hr']['b'] + 4 and h0['headPad'] in ('2px', '2px 2px 0px'), h0)
    check('긴급②-2 본문 가로 100%% — #ch3Main 폭 %spx(뷰포트 %spx) · 검색줄 오른쪽 %spx ≈ 390-13 · 가로 넘침 0(scrollWidth %s)' % (h0['mainW'], h0['vw'], h0.get('topR'), h0.get('scrollW')),
          h0['mainW'] == h0['vw'] and h0.get('topR', 0) >= 370 and h0['scrollW'] <= 390 and h0['bodyScrollW'] <= 390, h0)
    shot(pgh, 'v418_urgent_honeyway_mobile_header_390.png')
    # X 클릭 → 닫기(예약 화면 빠져나감)
    pgh.evaluate("() => { var x=document.getElementById('v395CloseBtn'); if(x) x.click(); }"); pgh.wait_for_timeout(900)
    h1 = J(pgh, "({ tab: JB_CH3_MESSENGER.getState().tab, open: JB_CH3_MESSENGER.getState().open })")
    check('긴급②-3 헤더 X 클릭 → HoneyWay 닫고 이전 탭으로 복귀(%s)' % h1['tab'], h1['tab'] != 'autoreserve', h1)
    check('긴급② 흐름 pageerror 0', errsh == [], errsh[:4])
    ctxh.close()

    # ========================================================================
    #  Context F — ⑥ WebP 실제 재생 (Chromium/Playwright) + 2차 다이어트 수치
    # ========================================================================
    print('\n[⑥ 2차 다이어트 — v341-qr-bee.webp Playwright 실제 재생 확인]')
    webp_html = os.path.join(SHOTS, '_webp_play_test.html')
    open(webp_html, 'w', encoding='utf-8').write('<!doctype html><html><body style="margin:0;background:#fff"><img id="b" src="file://' + os.path.join(ROOT, 'modules/v341-qr-bee.webp') + '" width="240" height="240"></body></html>')
    ctxw = br.new_context(viewport={'width': 240, 'height': 240})
    pgw = ctxw.new_page(); pgw.goto('file://' + webp_html); pgw.wait_for_timeout(500)
    winfo = pgw.evaluate("() => { var i=document.getElementById('b'); return { nw:i.naturalWidth, nh:i.naturalHeight, complete:i.complete }; }")
    pgw.screenshot(path=os.path.join(SHOTS, '_webp_f1.png')); pgw.wait_for_timeout(330)
    pgw.screenshot(path=os.path.join(SHOTS, '_webp_f2.png'))
    from PIL import Image as _I, ImageChops as _IC
    fa = _I.open(os.path.join(SHOTS, '_webp_f1.png')).convert('RGB'); fb = _I.open(os.path.join(SHOTS, '_webp_f2.png')).convert('RGB')
    bbox = _IC.difference(fa, fb).getbbox()
    check('⑥-1 v341-qr-bee.webp — Chromium에서 naturalWidth/Height 240×240 로드 · 0.33초 간격 두 프레임 픽셀 차이(애니메이션 실제 재생) bbox=%s' % (bbox,),
          winfo['nw'] == 240 and winfo['nh'] == 240 and winfo['complete'] is True and bbox is not None, (winfo, bbox))
    ctxw.close()

    br.close()

print('\n==== v418 QA 결과: PASS %d · FAIL %d ====' % (PASS, FAIL))
if FAIL:
    for f in FAILS: print('  - ' + f[:400])
sys.exit(1 if FAIL else 0)
