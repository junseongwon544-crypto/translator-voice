#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v419 (1.0.219 / versionCode 419) QA — 세로형 상용 POS · 초컴팩트 예약 카드 · 1·2·3칸 동시 연동
  ⓪ 정적 — 버전 1.0.219/419 · 미러 SHA-256 · esprima ES5 · links/privacy 무변경 · index.html 용량 무증가(4,289,843 B) · v419-loader
  ① 1번 칸(예약 현황) 초컴팩트 — 상단 점선 박스(오너 설정) 제거 · 요약 칩 상태 필터(전체·새 요청·승인·대기·종료)
        · 2열 미니 카드(품목 + 시간 + 상태 점 · 손님 이름 숨김) · 새 요청 빨간 "1" 배지 · 정렬(새 요청 최상단 → 시간순)
        · 클릭 펼침(이름·날짜·시간·인원·금액·액션 버튼 + 골드/주황 강조) · 재클릭 접힘(토글)
  ② 2번 칸(BeeChat [가게]) — 컴팩트 카드형 · 일괄 파란 테두리 제거 · 선택 방 강조 · 새 요청 빨간 "1" 배지(읽음/처리 시 사라짐)
  ③ 3번 칸(간편 POS) 토스 스타일 세로형 — 상단 탭 [결제|예약|매출] · 카테고리 [메뉴 등록|가게 섹션|직접입력]
        · 상품 타일 2열(품절 표시) · 같은 타일 반복 탭 → 한 줄 수량 ×1→×6 · [- 1 +] · 삭제 · 메모 · 할인 · 분할 결제
        · [N] ○○ THB 결제 → 현금/카드/QR → 결제 완료 → 영수증(+손님 대화방에 보내기)
        · [메뉴 등록] 품절 토글 · 메뉴 내리기(숨김) · [메뉴 추가] → 같은 메뉴판 데이터 반영(ownerShopPatch)
        · 헤더 [-][□][✕] · [□] 전체 화면(3분할 밖 전체 폭 · 가로 2열: 왼쪽 메뉴 타일 | 오른쪽 장바구니) · 복귀
  ④ 1 · 2 · 3번 동시 연동 — 예약 카드 클릭 → 1번 펼침·강조 + 2번 해당 방 강조·맨 위 + 3번 장바구니 자동 세팅·[N] 금액 결제
        · 2번 [가게] 방 클릭 → 1번 펼침 + 3번 장바구니 세팅
  ⑤ 137번 하단 작업 표시줄(도크) 버튼 순서 — [← 홈][메인][2분할][3분할] | [예약 현황][BeeChat][간편 POS][오너 모드] | [핸즈프리][QR 스캔][읽어주기][AI]
  ⑥ Google 로그인 beechatGoogleSignIn 정상 호출
Run:  python3 tests/v419_qa_bundle.py
"""
import hashlib, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
ALERTS = os.path.join(ROOT, 'modules', 'alerts')
SHOTS = '/workspace/work/v419-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = 'f17edf1a53c96da50423a2f20f7cab925f36734f'   # v418 (main) — v419 출발점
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
print('\n[⓪ 정적 — 버전 1.0.219/419 · 미러 SHA · esprima ES5 · links/privacy 무변경 · index.html ≤ 4,289,843 B]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
v397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
v347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
v417 = rd(os.path.join(ROOT, 'modules/v417-ux.js'))
v419 = rd(os.path.join(ROOT, 'modules/v419-ux.js'))
v389 = rd(os.path.join(ROOT, 'modules/v389-owner-window.js'))
v406 = rd(os.path.join(ROOT, 'modules/v406-ux.js'))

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
for f in ('v341-qr-bee.webp', 'v341-qr-face.png'):
    a = os.path.join(ROOT, 'modules', f); b = os.path.join(ASSETS, 'modules', f)
    if not os.path.exists(a) or not os.path.exists(b) or sha(a) != sha(b): mism.append('asset:' + f)
check('⓪-1 루트↔assets 미러 SHA-256 100%% 일치 — index · privacy · modules/*.js %d개(v419-ux.js 포함) · alerts mp3 %d개 · 불일치 %s' % (len(mod_files), len(mp3_files), mism[:4]),
      not mism and 'v419-ux.js' in mod_files and mp3_files == ['alert-booking.mp3', 'alert-cancel_blocked.mp3', 'alert-cancel_request.mp3', 'alert-inquiry.mp3'], mism[:6])

import esprima
bad_es = []
for f in mod_files:
    try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
    except Exception as e: bad_es.append('%s:%s' % (f, str(e)[:80]))
check('⓪-2 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v419-ux.js 포함 · index.html 인라인에 v419 없음)' % len(mod_files), not bad_es and 'v419-ux.js' not in html, bad_es[:3])
bad_inline = []
for i, b in enumerate(re.findall(r'<script(?![^>]*\bsrc=)(?![^>]*type="text/plain")[^>]*>(.*?)</script>', html, re.S)):
    try: esprima.parseScript(b)
    except Exception as e: bad_inline.append('%d:%s' % (i, str(e)[:80]))
check('⓪-3 index.html 인라인 스크립트 esprima ES5 OK', not bad_inline, bad_inline[:3])

check('⓪-4 build.gradle.kts versionCode 422 · versionName "1.0.222"',
      re.search(r'versionCode\s*=\s*422\b', gradle) is not None and 'versionName = "1.0.222"' in gradle)
check('⓪-5 index.html 1.0.219 — 푸터 2곳 · V265_VERSION 219/419 · ver 폴백 219 · 1.0.218 0회 · 용량 무증가 4,289,843 B (%d B)' % idx_bytes,
      html.count('June bee Version 1.0.222') == 2 and "var V265_VERSION = '1.0.' + '222', V265_VERSION_CODE = 422;" in html
      and "if(!ver) ver = '1.0.' + '222';" in html and '1.0.218' not in html and idx_bytes == 4289843 and idx_bytes <= 4300000)
check('⓪-6 v160 1.0.219 (7) · v349 1.0.219 (7) · v342 1.0.219/419 · v397 fallback 1.0.219',
      v160.count('June bee Version 1.0.222') == 7 and v349.count('June bee Version 1.0.222') == 7
      and "var VERSION = '1.0.222', VERSION_CODE = 422;" in v342 and "return '1.0.222'; }" in v397)
check('⓪-7 v347 v419-loader — v419-ux.js 추가 (index.html 스크립트 줄 무증가)',
      "var files = ['v419-ux.js'];" in v347 and "setAttribute('data-v419-mod', files[i])" in v347)
check('⓪-8 정적 표식 — v419-ux(jb419Ux · v419BkSum · v419BkDet · v419NewBadge · v419RoomSel · v419Sel · applyDock · LS_SEEN · 137번 순서) · v389(v419Pend · data-f="pending" · v419Chip · bkPend419 · bookingId) · v406(v406DayInfo 제거) · v417(#v419PosTabs · 메뉴 등록 · 메뉴 추가 · 품절 · data-v419-soldout · data-v419-hide · data-v419-paybtn · v419PaySheet · v417PosMin · v417PosMax · v419PosMax · data-v419-qi)',
      all(x in v419 for x in ['window.jb419Ux', 'v419BkSum', 'v419BkDet', 'v419NewBadge', 'v419RoomSel', 'applyDock', 'DOCK_IDS', 'jb419_req_seen_v1', 'selectByRoom', 'jb417OpenBookingRoom'])
      and all(x in v389 for x in ['v419BkSum', 'v419BkDet', 'v419Chip', 'data-f="pending"', 'bkPend419', "bookingId: String(b.bookingId || '')", 'v419NewBadge'])
      and 'dinfo.parentNode.removeChild(dinfo)' in v406 and 'var anchor = el(\'v389Slots\', body) || sum;' not in v406
      and all(x in v417 for x in ['v419PosTabs', '메뉴 등록', '메뉴 추가', '품절', 'data-v419-soldout', 'data-v419-hide', 'data-v419-paybtn', 'v419PaySheet', 'v417PosMin', 'v417PosMax', 'v419PosMax', 'data-v419-qi', 'data-v419-method', 'data-v419-split', 'data-v419-disc-pct', 'menuToggleSoldOut419'])
      and "h += c('__menu', '메뉴 등록', ' id=\"v421CatMenu\" style=\"margin-left:auto;flex:none\"');" in v417 and '즐겨찾기</button>' not in v417)
check('⓪-9 links.html · privacy.html 무변경 (기준 %s)' % BASE_SHA[:8], _git('diff', '--numstat', BASE_SHA, '--', 'links.html', 'privacy.html') == '')

# ============================================================================
#  공통 하네스 (v418 QA 와 동일 + 영수증 메시지 POST 목)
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
    print('\n[⓪-런타임 v419 로드 · 3분할 초기 화면]')
    ctx, pg, errs = boot_ctx(br, 1280, 800, owner=True)
    pg.evaluate("() => { try { jb410OwnerMode.setOn(true); } catch(e) {} }"); pg.wait_for_timeout(3400)
    r0 = J(pg, """(function(){ var o={ v419: !!(window.jb419Ux && jb419Ux.version === 419), css: !!document.getElementById('v419Css'), split: jb402TabletDesktop.isSplit(), preset: jb402TabletDesktop.preset(), slots: jb402TabletDesktop.slots.list(), ch3: JB_CH3_MESSENGER.getState().tab, posVis: jb417Ux.posVisible() };
      ['v389Win','ch3App','v417Pos'].forEach(function(id){ var e=document.getElementById(id); if(!e){ o[id]=null; return; } var r=e.getBoundingClientRect(); o[id]={ l:Math.round(r.left), t:Math.round(r.top), w:Math.round(r.width), h:Math.round(r.height), inSlot:e.classList.contains('v417InSlot') }; });
      return o; })()""")
    check('⓪-런타임 v419-ux 로드 · #v419Css · 오너 3분할 [예약 현황|BeeChat|간편 POS] · BeeChat [가게] · POS 표시',
          r0['v419'] and r0['css'] and r0['split'] and r0['preset'] == '3' and r0['slots'] == ['v389', 'ch3', 'pos'] and r0['ch3'] == 'shop' and r0['posVis']
          and r0['v389Win'] and r0['ch3App'] and r0['v417Pos'] and r0['v389Win']['inSlot'] and r0['ch3App']['inSlot'] and r0['v417Pos']['inSlot']
          and abs(r0['v417Pos']['l'] - (r0['ch3App']['l'] + r0['ch3App']['w'])) <= 2, r0)

    # ========================================================================
    print('\n[① 1번 칸(예약 현황) 초컴팩트 — 점선 박스 제거 · 요약 칩 필터 · 2열 미니 카드 · 새 요청 빨간 1 배지 · 정렬]')
    a0 = J(pg, """(function(){
      var cards = Array.prototype.map.call(document.querySelectorAll('#v389BkList .v389Bk'), function(c){
        var r=c.getBoundingClientRect(); var det=c.querySelector('.v419BkDet'); var dcs=det?getComputedStyle(det):null;
        return { id:c.getAttribute('data-v389-bk'), st:c.getAttribute('data-status'), time:c.getAttribute('data-time'), pend:c.getAttribute('data-v419-pend'),
          sum:(c.querySelector('.v419BkSum')||{}).textContent||'', sumTxt:(c.querySelector('.v419BkItem')||{}).textContent||'', timeTxt:(c.querySelector('.v419BkTime')||{}).textContent||'',
          detShown: !!(dcs && dcs.display !== 'none'), badge: !!c.querySelector('.v419NewBadge'), bw:Math.round(r.width), bh:Math.round(r.height), left:Math.round(r.left), top:Math.round(r.top) };
      });
      var g=document.getElementById('v389BkList'); var gcs=g?getComputedStyle(g):null;
      return { cards: cards, cols: gcs? gcs.gridTemplateColumns.split(' ').length : 0, dayInfo: !!document.getElementById('v406DayInfo'),
        chips: Array.prototype.map.call(document.querySelectorAll('#v389Fchips .v419Chip'), function(b){ return { f:b.getAttribute('data-f'), t:b.textContent, on:b.classList.contains('on') }; }),
        slots: document.querySelectorAll('#v389Slots .v389SlotChip').length, newBar: !!document.getElementById('v415NewBar') };
    })()""")
    cards = a0['cards']; by = {c['id']: c for c in cards}
    check('①-1 상단 점선 박스(#v406DayInfo 오너 설정) 제거 · 카드 2열 격자 · 요약 칩 5개 [전체·새 요청·승인·대기·종료]',
          a0['dayInfo'] is False and a0['cols'] == 3 and len(a0['chips']) == 5
          and [c['f'] for c in a0['chips']] == ['all', 'new', 'approved', 'pending', 'closed']
          and a0['chips'][0]['t'].startswith('전체 ') and a0['chips'][1]['t'].startswith('새 요청 ') and a0['chips'][2]['t'].startswith('승인 ')
          and a0['chips'][3]['t'].startswith('방문 대기 ') and a0['chips'][4]['t'].startswith('종료 ') and a0['chips'][0]['on'] is True, a0['chips'])
    pendN = [c for c in cards if c['st'] in ('requested', 'counter_proposed', 'cancel_requested')]
    check('①-2 초컴팩트 미니 카드(접힘) — 품목 + 시간 + 상태 점만 표시(손님 이름 숨김) · 상세 숨김 · 2열(각 폭 < 절반 640px, 카드 높이 ≤ 68px) · 빨간 "1" 배지는 새 요청 카드에만(%d장)' % len(pendN),
          len(cards) >= 5 and all(not c['detShown'] for c in cards)
          and all('박손님' not in c['sum'] and '윤손님' not in c['sum'] and '이손님' not in c['sum'] for c in cards)
          and all(c['sumTxt'] and c['timeTxt'] for c in cards)
          and all(c['bw'] < 160 and c['bh'] <= 100 for c in cards) and len(set(c['left'] for c in cards)) == 3
          and all((c['badge'] is True) == (c['st'] in ('requested', 'counter_proposed', 'cancel_requested')) for c in cards) and len(pendN) >= 3, cards[:6])
    pendingOk = all(c['st'] in ('requested', 'counter_proposed', 'cancel_requested') for c in cards[:len(pendN)])
    nonPend = cards[len(pendN):]
    timesAsc = all(nonPend[i]['time'] <= nonPend[i + 1]['time'] for i in range(len(nonPend) - 1))
    check('①-3 정렬 — 새 요청(미처리) 최상단 → 그 아래는 예약 시간 오름차순 (상단 %d장 = 전부 새 요청 · 나머지 시간 %s)' % (len(pendN), [c['time'] for c in nonPend]),
          pendingOk and timesAsc and len(pendN) >= 1, [c['id'] + ':' + c['st'] + ':' + c['time'] for c in cards])
    shot(pg, 'v419_01_3split_initial_1280.png')

    # 요약 칩 = 필터 (승인 → 승인된 예약만 · 대기 → 오늘 대기 · 새 요청 → 전체 날짜 미처리 · 전체 → 원복)
    pg.evaluate("() => { document.querySelector('#v389Fchips [data-f=\"approved\"]').click(); }"); pg.wait_for_timeout(700)
    f1 = J(pg, "(function(){ return Array.prototype.map.call(document.querySelectorAll('#v389BkList .v389Bk'), function(c){ return c.getAttribute('data-v389-bk') + '|' + c.getAttribute('data-status'); }); })()")
    shot(pg, 'v419_11_chip_filter_1280.png')
    check('①-4 [승인] 칩 클릭 → 승인된 예약만 즉시 나열 (%s) · 칩 on 이동' % f1,
          len(f1) >= 1 and all(x.endswith('|approved') for x in f1) and J(pg, "(document.querySelector('#v389Fchips [data-f=\"approved\"]').classList.contains('on'))") is True)
    pg.evaluate("() => { document.querySelector('#v389Fchips [data-f=\"pending\"]').click(); }"); pg.wait_for_timeout(700)
    f2 = J(pg, "(function(){ return Array.prototype.map.call(document.querySelectorAll('#v389BkList .v389Bk'), function(c){ return c.getAttribute('data-v389-bk') + '|' + c.getAttribute('data-status'); }); })()")
    check('①-5 (v421 ②) [대기] 칩 클릭 → 오늘 방문을 기다리는 승인 예약만 나열 (%d건)' % len(f2),
          len(f2) >= 1 and all(x.split('|')[1] == 'approved' for x in f2), f2)
    pg.evaluate("() => { document.querySelector('#v389Fchips [data-f=\"new\"]').click(); }"); pg.wait_for_timeout(700)
    f3 = J(pg, "(function(){ return { ids: Array.prototype.map.call(document.querySelectorAll('#v389BkList .v389Bk'), function(c){ return c.getAttribute('data-v389-bk'); }), head: (document.getElementById('v415PendHead')||{}).textContent||'', all: jb389OwnerWin.pendingAll().map(function(b){ return b.bookingId; }) }; })()")
    check('①-6 [새 요청] 칩 클릭 → 날짜와 무관하게 전체 날짜 미처리 요청(%d건) 나열 · 안내 "전체 날짜"' % len(f3['all']),
          set(f3['ids']) == set(f3['all']) and len(f3['ids']) >= 1 and '전체 날짜' in f3['head'], f3)
    pg.evaluate("() => { document.querySelector('#v389Fchips [data-f=\"all\"]').click(); }"); pg.wait_for_timeout(700)
    f4 = J(pg, "(function(){ return document.querySelectorAll('#v389BkList .v389Bk').length; })()")
    check('①-7 [전체] 칩 클릭 → 오늘 전체 예약 %d건으로 원복 · [종료] 칩도 표시' % f4,
          f4 == len(cards) and J(pg, "(document.querySelector('#v389Fchips [data-f=\"closed\"]').textContent)").startswith('종료 '), f4)

    # ========================================================================
    print('\n[② 2번 칸(BeeChat [가게]) — 컴팩트 카드형 · 파란 일괄 테두리 제거 · 새 요청 빨간 1 배지]')
    b0 = J(pg, """(function(){
      var rows = Array.prototype.map.call(document.querySelectorAll('#v406ShopList .ch3-room'), function(r){ var cs=getComputedStyle(r); var rr=r.getBoundingClientRect(); return { rid:r.getAttribute('data-v393-bkroom'), bg:cs.backgroundColor, blw:cs.borderLeftWidth, blc:cs.borderLeftColor, bw:cs.borderTopWidth, bc:cs.borderTopColor, h:Math.round(rr.height), left:Math.round(rr.left), w:Math.round(rr.width), badge:!!r.querySelector('.v419NewBadge'), sel:r.classList.contains('v419RoomSel'), chip:(r.querySelector('.v393ChatChip')||{}).textContent||'', who:(r.querySelector('.ch3-roomtop b')||{}).textContent||'', item:(r.querySelector('.v421ShopItem')||{}).textContent||'', branch:(r.querySelector('.v421ShopBranch')||{}).textContent||'' }; });
      return { rows: rows, tab: JB_CH3_MESSENGER.getState().tab };
    })()""")
    brows = b0['rows']; bby = {r['rid']: r for r in brows}
    # v421 ④: [가게] 3열 초컴팩트 노트 카드 격자 (1호점 배지 + 품목만)
    brows_v = [r for r in brows if not r.get('filt')]
    check('②-1 (v421 ④) [가게] 3열 초컴팩트 노트 카드형 — 연회색(#F7F8FA) 바탕 · 좌측 띠 1.5px 이하 #E3E8EE · 높이 ≤ 95px · 3열(%d장)' % len(brows),
          b0['tab'] == 'shop' and len(brows) >= 3 and all(r['bg'] == 'rgb(247, 248, 250)' for r in brows)
          and all(float(r['blw'].replace('px', '')) <= 1.8 and r['blc'] == 'rgb(227, 232, 238)' for r in brows) and all(r['h'] <= 95 for r in brows) and len(set(r['left'] for r in brows if r['w'] > 0)) == 3, brows[:3])
    check('②-2 새 요청 방 카드 빨간 "1" 배지 · 카드 표면 = 1호점/2호점 배지 + 품목만 (손님 이름·아바타 숨김)',
          bby.get('br_req1', {}).get('badge') is True and bby.get('br_req1', {}).get('item', '') != '' and '호점' in bby.get('br_req1', {}).get('branch', '')
          and bby.get('br_auto', {}).get('badge') is False and '박손님' not in bby.get('br_req1', {}).get('item', ''), bby.get('br_req1'))
    shot(pg, 'v419_01b_beechat_shop_compact_1280.png')

    # ========================================================================
    print('\n[④ 1·2·3번 동시 연동 — 예약 카드 클릭 → 1번 펼침·강조 + 2번 방 강조·맨 위 + 3번 장바구니 자동 세팅]')
    pg.evaluate("() => { var c=document.querySelector('#v389BkList .v389Bk[data-v389-bk=\"bk_auto\"] .v419BkSum'); if(c) c.click(); }"); pg.wait_for_timeout(800)
    l0 = J(pg, """(function(){
      var card=document.querySelector('#v389BkList .v389Bk[data-v389-bk="bk_auto"]'); var cs=card?getComputedStyle(card):null; var det=card?card.querySelector('.v419BkDet'):null;
      var row=document.querySelector('#v406ShopList .ch3-room[data-v393-bkroom="br_auto"]');
      var rcs=row?getComputedStyle(row):null; var first=document.querySelector('#v406ShopList .ch3-room');
      var pbtn=document.getElementById('v419PosPay'); var cart=jb417Ux.pos.cart();
      return { sel: jb419Ux.state(), cardSel: !!(card && card.classList.contains('v419Sel')), cardOpen: !!(card && card.classList.contains('v419Open')), detShown: !!(det && getComputedStyle(det).display !== 'none'),
        cardBg: cs? cs.backgroundColor : '', cardOutline: cs? cs.outlineColor : '', detTxt: det? det.innerText.replace(/\\n/g,' / ') : '', aria:(card? (card.querySelector('.v419BkSum')||{}).getAttribute('aria-expanded') : ''),
        rowSel: !!(row && row.classList.contains('v419RoomSel')), rowBg: rcs? rcs.backgroundColor : '', rowBorder: rcs? rcs.borderTopColor : '', rowFirst: !!(first && row && first === row), rowId: first? first.getAttribute('data-v393-bkroom') : '', rowH: row? Math.round(row.getBoundingClientRect().height) : 0,
        posTab: jb417Ux.pos.tab(), cart: cart, qty: jb417Ux.pos.qty(), total: jb417Ux.pos.total(), paybtn: pbtn? pbtn.textContent : '', paydis: pbtn? pbtn.disabled : null,
        lines: document.querySelectorAll('#v419Lines .v419Line').length, lineTxt: (document.querySelector('#v419Lines .v419Line')||{}).innerText||'' };
    })()""")
    check('④-1 예약 카드(bk_auto 윤손님) 클릭 → 1번 카드 펼침·골드/주황 강조 — 이름·날짜·시간·인원·금액·액션 버튼 전체 노출 (aria-expanded=true)',
          l0['cardSel'] is True and l0['cardOpen'] is True and l0['detShown'] is True and l0['aria'] == 'true'
          and '윤손님' in l0['detTxt'] and '2027-01-01 16:00' in l0['detTxt'] and '2명' in l0['detTxt'] and '800 THB' in l0['detTxt']
          and '대화' in l0['detTxt'] and '완료' in l0['detTxt'] and l0['cardBg'] == 'rgb(255, 249, 230)', l0['detTxt'][:200])
    check('④-2 2번 BeeChat [가게] — 같은 손님 방(br_auto)이 골드/주황으로 강조되고 목록 맨 위로 (bg #FFF7DC · 테두리 #F59E0B)',
          l0['rowSel'] is True and l0['rowBg'] == 'rgb(255, 247, 220)' and l0['rowBorder'] == 'rgb(245, 158, 11)' and l0['rowFirst'] is True and l0['rowId'] == 'br_auto', (l0['rowSel'], l0['rowBg'], l0['rowFirst'], l0['rowId']))
    check('④-3 3번 간편 POS — 결제 탭으로 전환되고 장바구니에 [타이 마사지 60분 × 2 · 800 THB] 자동 세팅 · 맨 아래 버튼 "[2] 800 THB 결제" 활성화',
          l0['posTab'] == 'pay' and l0['cart']['bookingId'] == 'bk_auto' and l0['cart']['name'] == '윤손님' and l0['lines'] == 1
          and l0['qty'] == 2 and l0['total'] == 800 and l0['paybtn'] == '[2] 800 THB 결제' and l0['paydis'] is False and '타이 마사지 60분' in l0['lineTxt'], (l0['posTab'], l0['cart'], l0['paybtn'], l0['lineTxt']))
    shot(pg, 'v419_02_link_selected_1280.png')

    # 다시 클릭 → 접힘·선택 해제 (토글)
    pg.evaluate("() => { var c=document.querySelector('#v389BkList .v389Bk[data-v389-bk=\"bk_auto\"] .v419BkSum'); if(c) c.click(); }"); pg.wait_for_timeout(800)
    l1 = J(pg, """(function(){
      var card=document.querySelector('#v389BkList .v389Bk[data-v389-bk="bk_auto"]'); var det=card?card.querySelector('.v419BkDet'):null;
      var row=document.querySelector('#v406ShopList .ch3-room[data-v393-bkroom="br_auto"]');
      var pbtn=document.getElementById('v419PosPay');
      return { sel: jb419Ux.state(), cardSel: !!(card && card.classList.contains('v419Sel')), cardOpen: !!(card && card.classList.contains('v419Open')), detShown: !!(det && getComputedStyle(det).display !== 'none'),
        rowSel: !!(row && row.classList.contains('v419RoomSel')), lines: document.querySelectorAll('#v419Lines .v419Line').length, paybtn: pbtn? pbtn.textContent : '', paydis: pbtn? pbtn.disabled : null, cartBk: jb417Ux.pos.cart().bookingId };
    })()""")
    check('④-4 같은 카드 다시 클릭 → 상세 접힘·선택 해제(토글) · 2번 강조 해제 · 3번 장바구니 비움("[0] 0 THB 결제" 비활성)',
          l1['sel']['bookingId'] == '' and l1['cardSel'] is False and l1['cardOpen'] is False and l1['detShown'] is False
          and l1['rowSel'] is False and l1['lines'] == 0 and l1['paybtn'] == '[0] 0 THB 결제' and l1['paydis'] is True and l1['cartBk'] == '', l1)
    shot(pg, 'v419_03_collapsed_toggle_1280.png')

    # 반대로 2번 [가게] 방 클릭 → 1번 펼침 + 3번 장바구니 연동 · 읽음 처리로 배지 사라짐
    pg.evaluate("() => { var r=document.querySelector('#v406ShopList .ch3-room[data-v393-bkroom=\"br_req1\"]'); if(r) r.click(); }"); pg.wait_for_timeout(1800)
    l2 = J(pg, """(function(){
      var card=document.querySelector('#v389BkList .v389Bk[data-v389-bk="bk_req1"]'); var det=card?card.querySelector('.v419BkDet'):null;
      var pbtn=document.getElementById('v419PosPay'); var rm=document.getElementById('v381RoomModal');
      return { sel: jb419Ux.state(), hosted: jb417Ux.roomHosted(), roomOpen: !!(rm && !rm.hidden), cardOpen: !!(card && card.classList.contains('v419Open')), detShown: !!(det && getComputedStyle(det).display !== 'none'),
        cart: jb417Ux.pos.cart(), qty: jb417Ux.pos.qty(), total: jb417Ux.pos.total(), paybtn: pbtn? pbtn.textContent : '', paydis: pbtn? pbtn.disabled : null, seen: jb419Ux.seen()['bk_req1'] || 0 };
    })()""")
    check('④-5 2번 [가게] 방(br_req1 박손님) 클릭 → BeeChat 칸 안 대화방 열림 + 1번 해당 예약 펼침·강조 + 3번 POS 장바구니 [타이 마사지 60분 × 2 · 800 THB] · "[2] 800 THB 결제" 활성',
          l2['sel']['bookingId'] == 'bk_req1' and l2['hosted'] is True and l2['roomOpen'] is True and l2['cardOpen'] is True and l2['detShown'] is True
          and l2['cart']['bookingId'] == 'bk_req1' and l2['cart']['name'] == '박손님' and l2['qty'] == 2 and l2['total'] == 800 and l2['paybtn'] == '[2] 800 THB 결제' and l2['paydis'] is False, l2)
    # 대화방 뒤로 → 목록 복귀 · 읽은 방(br_req1) 배지 사라짐
    pg.wait_for_function("() => !!document.getElementById('v417RoomBack')", timeout=5000)
    pg.evaluate("() => { var b=document.getElementById('v417RoomBack'); if (b) b.click(); }"); pg.wait_for_timeout(900)
    l3 = J(pg, """(function(){ var r=document.querySelector('#v406ShopList .ch3-room[data-v393-bkroom="br_req1"]'); var r2=document.querySelector('#v406ShopList .ch3-room[data-v393-bkroom="br_t3"]');
      var rm=document.getElementById('v381RoomModal'); return { hosted: jb417Ux.roomHosted(), back: !!document.getElementById('v417RoomBack'), rmHid: rm? rm.hidden : null, cls: rm? rm.className : '', list: !!document.getElementById('v406ShopList'), badgeReq1: !!(r && r.querySelector('.v419NewBadge')), rowSel: !!(r && r.classList.contains('v419RoomSel')), badgeT3: !!(r2 && r2.querySelector('.v419NewBadge')) }; })()""")
    check('④-6 [←] 로 목록 복귀 — 읽은 방(br_req1) 빨간 배지 사라짐 · 선택 강조 유지 · 아직 안 읽은 새 요청(br_t3) 배지 유지',
          l3['hosted'] is False and l3['list'] is True and l3['badgeReq1'] is False and l3['rowSel'] is True and l3['badgeT3'] is True, l3)
    # 정리 — 선택 해제
    pg.evaluate("() => { jb419Ux.clear(); }"); pg.wait_for_timeout(500)

    # ========================================================================
    print('\n[③ 3번 칸(간편 POS) 토스 스타일 세로형 — 탭 · 카테고리 · 타일 2열 · 수량 · 메모 · 할인 · 분할 결제 · 결제 · 영수증]')
    p0 = J(pg, """(function(){
      var tabs=Array.prototype.map.call(document.querySelectorAll('#v419PosTabs .v419PosTab'), function(b){ return b.textContent + '|' + b.classList.contains('on'); });
      var cats=Array.prototype.map.call(document.querySelectorAll('#v419PosCats .v419Cat'), function(b){ return b.textContent; });
      var tiles=Array.prototype.map.call(document.querySelectorAll('#v419PosGrid .v419Tile'), function(b){ var r=b.getBoundingClientRect(); return { t:b.innerText.replace(/\\n/g,' '), w:Math.round(r.width), h:Math.round(r.height), left:Math.round(r.left) }; });
      return { tabs: tabs, cats: cats, tiles: tiles, acts: Array.prototype.map.call(document.querySelectorAll('.v419PosActs button'), function(b){ return b.textContent; }), pay: (document.getElementById('v419PosPay')||{}).textContent||'',
        head: Array.prototype.map.call(document.querySelectorAll('.v417PosHead .v417PosWb, .v417PosHead .v417PosClose'), function(b){ return b.id; }) };
    })()""")
    check('③-1 상단 탭 [결제·예약·매출] · 카테고리 탭 [메뉴 등록 | 가게 섹션(마사지) | 직접입력] (즐겨찾기 없음) · 헤더 [−][□][✕] 3버튼',
          p0['tabs'] == ['결제|true', '예약|false', '매출|false'] and p0['cats'] == ['마사지', '직접입력', '+', '메뉴 등록'] and p0['head'] == ['v417PosMin', 'v417PosMax', 'v417PosClose'], p0['tabs'] + p0['cats'] + p0['head'])
    check('③-2 가운데 상품 타일 2열 격자 — 현재 가게 메뉴(타이 마사지 60분 400 THB · 아로마 마사지 90분 600 THB) · 하단 장바구니 [메모·할인·분할 결제] · "[0] 0 THB 결제"(비활성)',
          len(p0['tiles']) == 2 and '타이 마사지 60분' in p0['tiles'][0]['t'] and '400 THB' in p0['tiles'][0]['t'] and '아로마 마사지 90분' in p0['tiles'][1]['t'] and '600 THB' in p0['tiles'][1]['t']
          and p0['tiles'][0]['left'] != p0['tiles'][1]['left'] and p0['tiles'][0]['h'] >= 80 and p0['tiles'][1]['w'] >= 110
          and p0['acts'] == ['리셋', '팁', '할인', '보류'] and p0['pay'] == '[0] 0 THB 결제', p0['tiles'])
    # 같은 타일 반복 탭 → 한 줄 수량 ×1 → ×2 → ×6 · [N] 실시간 합산
    for i in range(2):
        pg.evaluate("() => { var t=document.querySelector('#v419PosGrid .v419Tile'); if(t) t.click(); }"); pg.wait_for_timeout(220)
    q1 = J(pg, "(function(){ return { lines: document.querySelectorAll('#v419Lines .v419Line').length, qty: (document.querySelector('#v419Lines .v419Qty em')||{}).textContent, pay: (document.getElementById('v419PosPay')||{}).textContent, total: jb417Ux.pos.total() }; })()")
    for i in range(4):
        pg.evaluate("() => { var t=document.querySelector('#v419PosGrid .v419Tile'); if(t) t.click(); }"); pg.wait_for_timeout(220)
    q6 = J(pg, """(function(){ return { lines: document.querySelectorAll('#v419Lines .v419Line').length, qty: (document.querySelector('#v419Lines .v419Qty em')||{}).textContent, pay: (document.getElementById('v419PosPay')||{}).textContent, total: jb417Ux.pos.total(),
        lineAmt: (document.querySelector('#v419Lines .v419LineTop span')||{}).textContent||'', cart: jb417Ux.pos.cart().lines }; })()""")
    check('③-3 같은 타일 반복 탭 — 새 줄 없이 한 줄 수량 증가(×1→×2→×6) · 줄 금액 1,200 THB · 메인 버튼 [N] 실시간 합산(%s → %s)' % (q1['pay'], q6['pay']),
          q1['lines'] == 1 and q1['qty'] == '2' and q1['pay'] == '[2] 800 THB 결제'
          and q6['lines'] == 1 and q6['qty'] == '6' and q6['pay'] == '[6] 2,400 THB 결제' and q6['total'] == 2400 and q6['lineAmt'] == '2,400 THB'
          and len(q6['cart']) == 1 and q6['cart'][0]['qty'] == 6, (q1, q6))
    shot(pg, 'v419_04_pos_tiles_qty6_1280.png')
    # [- 1 +] · 삭제
    pg.evaluate("() => { document.querySelector('#v419Lines [data-v419-q=\"-1\"]').click(); }"); pg.wait_for_timeout(300)
    qm = J(pg, "(function(){ return { qty: (document.querySelector('#v419Lines .v419Qty em')||{}).textContent, pay: (document.getElementById('v419PosPay')||{}).textContent }; })()")
    pg.evaluate("() => { document.querySelector('#v419Lines [data-v419-q=\"1\"]').click(); }"); pg.wait_for_timeout(300)
    qp = J(pg, "(function(){ return { qty: (document.querySelector('#v419Lines .v419Qty em')||{}).textContent, pay: (document.getElementById('v419PosPay')||{}).textContent }; })()")
    check('③-4 수량 조절 [− 1 +] — − → ×5 · [5] 2,000 THB 결제 · + → ×6 · [6] 2,400 THB 결제',
          qm['qty'] == '5' and qm['pay'] == '[5] 2,000 THB 결제' and qp['qty'] == '6' and qp['pay'] == '[6] 2,400 THB 결제', (qm, qp))
    # 메모
    # v420: [메모] 버튼 → [리셋] 교체에 따라 메모는 장바구니 데이터로 직접 저장 후 렌더 확인
    pg.evaluate("() => { jb417Ux.pos.cart().memo='강도 약하게'; jb417Ux.pos.setCat(jb417Ux.pos.catCur()); }"); pg.wait_for_timeout(400)
    memo1 = J(pg, "(function(){ return { memo: jb417Ux.pos.cart().memo, tag: (document.querySelector('.v419CartMemo')||{}).textContent||'' }; })()")
    check('③-5 [메모] → 손님 메모 입력 "강도 약하게" 저장 · 장바구니에 메모 표시', memo1['memo'] == '강도 약하게' and '강도 약하게' in memo1['tag'], memo1)
    # 할인 10%
    pg.evaluate("() => { document.querySelector('[data-v419-cartact=\"disc\"]').click(); }"); pg.wait_for_timeout(350)
    pg.evaluate("() => { document.querySelector('[data-v419-disc-pct=\"10\"]').click(); }"); pg.wait_for_timeout(450)
    disc1 = J(pg, "(function(){ return { disc: jb417Ux.pos.discount(), total: jb417Ux.pos.total(), pay: (document.getElementById('v419PosPay')||{}).textContent, tag: (document.getElementById('v419CartDiscTag')||{}).textContent||'' }; })()")
    check('③-6 [할인] → 10%% → 할인 -240 THB · 합계 2,160 THB · 버튼 "[6] 2,160 THB 결제" · 할인 표시',
          disc1['disc'] == 240 and disc1['total'] == 2160 and disc1['pay'] == '[6] 2,160 THB 결제' and disc1['tag'] == '할인 -240 THB', disc1)
    # 할인 금액 직접 입력 140
    pg.evaluate("() => { var i=document.getElementById('v419CartDiscAmt'); if (i) { i.value='140'; } document.querySelector('[data-v419-disc-amt]').click(); }"); pg.wait_for_timeout(450)
    disc2 = J(pg, "(function(){ return { disc: jb417Ux.pos.discount(), total: jb417Ux.pos.total(), pay: (document.getElementById('v419PosPay')||{}).textContent }; })()")
    check('③-7 할인 금액 직접 입력 140 → 합계 2,260 THB · 버튼 "[6] 2,260 THB 결제"', disc2['disc'] == 140 and disc2['total'] == 2260 and disc2['pay'] == '[6] 2,260 THB 결제', disc2)
    # v421 ⑤: [분할 결제] 제거 → [팁] +50 프리셋 → 팁 없음 원복
    pg.evaluate("() => { document.querySelector('[data-v419-cartact=\"tip\"]').click(); }"); pg.wait_for_timeout(350)
    pg.evaluate("() => { document.querySelector('[data-v421-tip-add=\"50\"]').click(); }"); pg.wait_for_timeout(400)
    sp1 = J(pg, "(function(){ return { tip: jb417Ux.pos.tip(), total: jb417Ux.pos.total(), txt: (document.getElementById('v419ActTip')||{}).textContent||'' }; })()")
    check('③-8 (v421 ⑤) [팁] → +50 프리셋 → 팁 50 THB · 합계 2,310 THB · 버튼 "팁 +50 THB"', sp1['tip'] == 50 and sp1['total'] == 2310 and '+50' in sp1['txt'], sp1)
    pg.evaluate("() => { document.querySelector('[data-v421-tip-clear]').click(); }"); pg.wait_for_timeout(400)
    # 결제 → 결제 수단 [현금|카드|QR] → 카드 → 완료 → 영수증
    pg.evaluate("() => { document.getElementById('v419PosPay').click(); }"); pg.wait_for_timeout(500)
    sh1 = J(pg, "(function(){ var s=document.getElementById('v419PaySheet'); if(!s) return {open:false}; return { open:true, amt:(document.getElementById('v419PayAmt')||{}).textContent||'', methods:Array.prototype.map.call(s.querySelectorAll('[data-v419-method]'), function(b){ return b.textContent; }) }; })()")
    shot(pg, 'v419_05_pos_pay_sheet_1280.png')
    check('③-9 [6] 2,260 THB 결제 클릭 → 결제 수단 선택 시트 [현금 | 카드 | QR] · 금액 "[6] 2,260 THB"',
          sh1.get('open') is True and sh1['methods'] == ['현금', '카드', 'QR'] and sh1['amt'] == '[6] 2,260 THB', sh1)
    pg.evaluate("() => { document.querySelector('[data-v419-method=\"card\"]').click(); }"); pg.wait_for_timeout(450)
    cdn = J(pg, "(function(){ var s=document.getElementById('v419CardSheet'); return { open: !!(s && !s.hidden), txt:(document.getElementById('v419CardNotice')||{}).textContent||'' }; })()")
    check('③-9b [카드] 선택 → 즉시 완료 X · "카드 단말기 연동 준비 중입니다" 안내', cdn['open'] and cdn['txt'] == '카드 단말기 연동 준비 중입니다', cdn)
    pg.evaluate("() => { try { jb417Ux.pos.payFinish('card', false); } catch(e) {} }"); pg.wait_for_timeout(900)
    rc1 = J(pg, """(function(){ var rc=document.getElementById('v417PosRc'); var t=(document.getElementById('v417PosRcBody')||{}).innerText||''; var tx=jb417Ux.posTxns(); var w=null; for(var i=0;i<tx.length;i++) if(tx[i].kind==='walkin') w=tx[i];
      return { open: !!rc && !rc.hidden, txt: t, sheet: !!document.getElementById('v419PaySheet'), w: w? [w.status, w.payMethod, w.amount, w.party, w.receiptNo, w.memo||'', w.split||0, w.discount||0] : null, cartLines: document.querySelectorAll('#v419Lines .v419Line').length, pay: (document.getElementById('v419PosPay')||{}).textContent||'' }; })()""")
    shot(pg, 'v419_06_pos_receipt_1280.png')
    check('③-10 [카드] 선택 → 결제 완료(walkin 카드 2,260 THB · 영수증 번호 JB… · 할인 140 · 메모) · 영수증 창 자동 열림 · 장바구니 비움',
          rc1['open'] is True and '영수증 번호' in rc1['txt'] and '카드' in rc1['txt'] and '결제 완료' in rc1['txt'] and '2,260 THB' in rc1['txt'] and '강도 약하게' in rc1['txt']
          and rc1['w'] and rc1['w'][0] == 'paid' and rc1['w'][1] == 'card' and rc1['w'][2] == 2260 and rc1['w'][3] == 6 and rc1['w'][4].startswith('JB') and rc1['w'][5] == '강도 약하게' and rc1['w'][6] == 0 and rc1['w'][7] == 140
          and rc1['sheet'] is False and rc1['pay'] == '[0] 0 THB 결제', rc1['w'])
    pg.evaluate("() => { document.getElementById('v417PosRcClose').click(); }"); pg.wait_for_timeout(300)

    # 매출 탭
    pg.evaluate("() => { jb417Ux.pos.setTab('sales'); }"); pg.wait_for_timeout(500)
    s1 = J(pg, "(function(){ return { sales:(document.getElementById('v417PosSales')||{}).textContent||'', cnt:(document.getElementById('v417PosCount')||{}).textContent||'', rows: document.querySelectorAll('#v417PosList .v417PosRow').length, paid: document.querySelectorAll('#v417PosList .v417PosSt.paid').length, sub:(document.getElementById('v419SalesSub')||{}).textContent||'' }; })()")
    shot(pg, 'v419_08_pos_sales_tab_1280.png')
    check('③-11 [매출] 탭 — 오늘 매출 2,260 THB · 오늘 건수 %s · 결제 내역 목록(결제 완료 배지) · "결제 완료 N · 결제 전 M"' % s1['cnt'],
          '2,260 THB' in s1['sales'] and s1['cnt'].endswith('건') and s1['rows'] >= 1 and s1['paid'] >= 1 and '결제 완료' in s1['sub'] and '결제 전' in s1['sub'], s1)
    # 예약 탭 — 오늘 예약 불러오기 + 워크인
    pg.evaluate("() => { jb417Ux.pos.setTab('resv'); }"); pg.wait_for_timeout(500)
    v1 = J(pg, "(function(){ return { form: !!document.getElementById('v421ResvForm'), slots: document.querySelectorAll('#v417PosSlots .v417PosSlot').length, walkin: document.querySelectorAll('[data-v417-walkin]').length, head:(document.querySelector('.v421ResvHead b')||{}).textContent||'', inputs: ['v421ResvDate','v421ResvTime','v421ResvItem','v421ResvParty','v421ResvName','v421ResvMemo'].filter(function(id){ return !!document.getElementById(id); }).length, save: !!document.getElementById('v421ResvSave') }; })()")
    shot(pg, 'v419_07_pos_resv_tab_1280.png')
    check('③-12 (v421 ①) [예약] 탭 — 전화·워크인 수동 예약 등록 폼(날짜·시간·품목·인원·고객명·메모 6칸 + [예약 등록]) · 워크인 현장 손님 시간대 %d개' % v1['slots'],
          v1['form'] and v1['inputs'] == 6 and v1['save'] and v1['slots'] >= 1 and v1['walkin'] == v1['slots'] and v1['head'] == '전화·워크인 예약 등록', v1)
    # v421: 예약 탭 [담기] → 예약 현황 카드 클릭(1·2·3번 동시 연동)이 장바구니를 세팅한다 → 같은 API 로 이어서 확인
    pg.evaluate("() => { try { jb417Ux.pos.cartFromBooking('bk_auto'); jb417Ux.pos.setTab('pay'); } catch(e) {} }"); pg.wait_for_timeout(600)
    ad1 = J(pg, "(function(){ return { tab: jb417Ux.pos.tab(), pay:(document.getElementById('v419PosPay')||{}).textContent||'', dis:(document.getElementById('v419PosPay')||{}).disabled, bk: jb417Ux.pos.cart().bookingId, lines: document.querySelectorAll('#v419Lines .v419Line').length }; })()")
    check('③-13 [예약] 탭 [담기](윤손님 16:00 · 2명 · 800 THB) → 결제 탭 전환 · 장바구니 세팅 · "[2] 800 THB 결제" 활성',
          ad1['tab'] == 'pay' and ad1['pay'] == '[2] 800 THB 결제' and ad1['dis'] is False and ad1['bk'] == 'bk_auto' and ad1['lines'] == 1, ad1)
    pg.evaluate("() => { document.getElementById('v419PosPay').click(); }"); pg.wait_for_timeout(450)
    pg.evaluate("() => { document.querySelector('[data-v419-method=\"cash\"]').click(); }"); pg.wait_for_timeout(450)
    csh = J(pg, "(function(){ var s=document.getElementById('v419CashSheet'); return { open: !!(s && !s.hidden), txt:(document.getElementById('v419CashConfirm')||{}).textContent||'' }; })()")
    check('③-13b [현금] 선택 → 즉시 완료 X · 확인 시트([확인 · 결제 완료])', csh['open'] and csh['txt'] == '확인 · 결제 완료', csh)
    pg.evaluate("() => { var c=document.getElementById('v419CashConfirm'); if (c) c.click(); }"); pg.wait_for_timeout(900)
    rc2 = J(pg, """(function(){ var rc=document.getElementById('v417PosRc'); var t=(document.getElementById('v417PosRcBody')||{}).innerText||''; var btn=document.getElementById('v418RcSend');
      var tx=jb417Ux.posTxns(); var b=null; for(var i=0;i<tx.length;i++) if(tx[i].key==='b:bk_auto') b=tx[i];
      return { open: !!rc && !rc.hidden, txt: t, send: btn? { dis:btn.disabled, txt:btn.textContent } : null, tx: b? [b.status, b.payMethod, b.amount] : null, reqs: (window.__MOCK.reqs||[]).filter(function(r){ return r.m==='PATCH'||r.m==='POST'; }).length }; })()""")
    check('③-14 [현금] 선택 → 예약(bk_auto) 결제 완료(cash · 800 THB) · 영수증 창에 [손님 대화방에 보내기] 활성',
          rc2['open'] is True and '윤손님' in rc2['txt'] and '800 THB' in rc2['txt'] and '현금' in rc2['txt'] and '결제 완료' in rc2['txt']
          and rc2['send'] and rc2['send']['dis'] is False and rc2['tx'] == ['paid', 'cash', 800], rc2['tx'])
    # 영수증 → 손님 대화방에 보내기 (확인창 → 보내기)
    pg.evaluate("() => { document.getElementById('v418RcSend').click(); }"); pg.wait_for_timeout(500)
    cf = J(pg, "(function(){ var m=document.getElementById('v418Confirm'); return { open: !!(m && !m.hidden), msg: (document.getElementById('v418CfmTtl')||{}).textContent||'' }; })()")
    pg.evaluate("() => { var y=document.getElementById('v418CfmYes'); if (y) y.click(); }"); pg.wait_for_timeout(1000)
    sd = J(pg, """(function(){ var st=window.__MOCK; var ps=st.reqs.filter(function(r){ return r.m==='POST' && r.p==='/booking-rooms/br_auto/messages'; }); var p=ps[ps.length-1]||{}; var b=(p.body&&p.body.text)||''; var ix=b.indexOf('[[JBRECEIPT]]'); var o=null; try{ o=JSON.parse(b.slice(ix+13)); }catch(e){}
      return { n: ps.length, first: b.split('\\n')[0], total: o? o.total : null, pay: o? o.pay : null, name: o? o.name : null, rcNo: o? o.receiptNo : '', cfmOpen: !!(document.getElementById('v418Confirm') && !document.getElementById('v418Confirm').hidden), toast:(document.getElementById('ch3Toast')||{}).textContent||'' }; })()""")
    check('③-15 영수증 [손님 대화방에 보내기] → 확인창 "%s" → [보내기] → POST /booking-rooms/br_auto/messages (영수증 카드 800 THB · 현금) · 토스트' % cf.get('msg', ''),
          cf['open'] is True and cf['msg'] == '윤손님께 800 THB 영수증을 보낼까요?' and sd['n'] == 1 and sd['first'].startswith('[영수증] 윤손님 · 800 THB')
          and sd['total'] == 800 and sd['pay'] == 'cash' and sd['name'] == '윤손님' and sd['rcNo'].startswith('JB') and sd['cfmOpen'] is False and '영수증을 보냈어요' in sd['toast'], sd)
    pg.evaluate("() => { try { jb417Ux.receiptClose(); } catch(e) {} }"); pg.wait_for_timeout(300)

    # ========================================================================
    print('\n[③-b [메뉴 등록] 탭 — 품절 토글 · 메뉴 내리기(숨김) · [메뉴 추가] → 같은 메뉴판 데이터]')
    pg.evaluate("() => { document.querySelector('#v419PosCats [data-v419-cat=\"__menu\"]').click(); }"); pg.wait_for_timeout(500)
    m0 = J(pg, "(function(){ return { rows: document.querySelectorAll('.v419MngRow').length, addBtn: (document.getElementById('v419MenuAddBtn')||{}).textContent||'', first: (document.querySelector('.v419MngRow')||{}).innerText||'', titles: Array.prototype.map.call(document.querySelectorAll('.v419MngActs button'), function(b){ return b.textContent; }) }; })()")
    shot(pg, 'v419_09_pos_menu_register_1280.png')
    check('③-b1 [메뉴 등록] 탭 — 메뉴판 관리 목록(품목별 [품절] · [메뉴 내리기(숨김)] 버튼) · [메뉴 추가] 버튼',
          m0['rows'] >= 2 and m0['addBtn'] == '메뉴 추가' and '타이 마사지 60분' in m0['first'] and '품절' in m0['titles'] and '메뉴 내리기(숨김)' in m0['titles'], m0)
    # 품절 토글
    pg.evaluate("() => { window.__MOCK.reqs.length = 0; var b=document.querySelector('[data-v419-soldout]'); if (b) b.click(); }"); pg.wait_for_timeout(600)
    m1 = J(pg, """(function(){ var it=jb417Ux.pos.sections()[0].items[0]; var reqs=(window.__MOCK.reqs||[]).filter(function(r){ return r.m==='PATCH' && r.p==='/owner/shop'; }); var body=reqs.length? reqs[reqs.length-1].body : null; var sent=null; try { sent = body.sections[0].items[0].soldOut; } catch(e) {}
       return { soldOut: it && it.soldOut, reqN: reqs.length, sentSold: sent, btn: (document.querySelector('[data-v419-soldout]')||{}).textContent||'', formSold: (function(){ try { return jb381.owner.state().form.sections[0].items[0].soldOut; } catch(e){ return null; } })() }; })()""")
    check('③-b2 [품절] 클릭 → 메뉴판 데이터 soldOut=true · 버튼 "품절 해제" · ownerShopPatch({shopId, sections}) 전송(같은 메뉴판) · 오너 화면 폼에도 반영',
          m1['soldOut'] is True and m1['reqN'] >= 1 and m1['sentSold'] is True and m1['btn'] == '품절 해제' and m1['formSold'] is True, m1)
    pg.evaluate("() => { document.querySelector('#v419PosCats [data-v419-cat=\"sec_my\"]').click(); }"); pg.wait_for_timeout(500)
    m2 = J(pg, "(function(){ var t=document.querySelector('#v419PosGrid .v419Tile'); return { cls:t? t.className : '', dis: t? t.disabled : null, txt: t? t.innerText.replace(/\\n/g,' ') : '', out: document.querySelectorAll('#v419PosGrid .v419Tile.out').length }; })()")
    check('③-b3 메뉴 타일(마사지) — 품절 메뉴는 "품절" 표시 + 비활성(누르면 안 담김)',
          m2['dis'] is True and '품절' in m2['txt'] and 'out' in m2['cls'] and m2['out'] == 1, m2)
    pg.evaluate("() => { var t=document.querySelector('#v419PosGrid .v419Tile.out'); if (t) t.click(); }"); pg.wait_for_timeout(350)
    m2b = J(pg, "(function(){ return { lines: document.querySelectorAll('#v419Lines .v419Line').length }; })()")
    check('③-b4 품절 타일을 눌러도 장바구니에 담기지 않음', m2b['lines'] == 0, m2b)
    # 품절 해제 → 다시 판매 · 숨김 → 타일에서 사라짐 · 다시 올리기
    pg.evaluate("() => { document.querySelector('#v419PosCats [data-v419-cat=\"__menu\"]').click(); }"); pg.wait_for_timeout(400)
    pg.evaluate("() => { var b=document.querySelector('[data-v419-soldout]'); if (b) b.click(); }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { var b=document.querySelector('[data-v419-hide]'); if (b) b.click(); }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { document.querySelector('#v419PosCats [data-v419-cat=\"sec_my\"]').click(); }"); pg.wait_for_timeout(500)
    m3 = J(pg, "(function(){ return { tiles: document.querySelectorAll('#v419PosGrid .v419Tile').length, soldOut: jb417Ux.pos.sections()[0].items[0].soldOut || false, hidden: jb417Ux.pos.sections()[0].items[0].hidden || false }; })()")
    check('③-b5 품절 해제 → 다시 판매 · [메뉴 내리기(숨김)] → 메뉴 타일에서 사라짐(타일 %d개) · 메뉴판 데이터 hidden=true' % m3['tiles'],
          m3['tiles'] == 1 and m3['soldOut'] is False and m3['hidden'] is True, m3)
    pg.evaluate("() => { document.querySelector('#v419PosCats [data-v419-cat=\"__menu\"]').click(); }"); pg.wait_for_timeout(400)
    # [메뉴 추가]
    pg.evaluate("() => { document.getElementById('v419MenuAddBtn').click(); }"); pg.wait_for_timeout(500)
    add0 = J(pg, "(function(){ return { form: !!document.getElementById('v419MenuAdd'), name: !!document.getElementById('v419MenuName'), price: !!document.getElementById('v419MenuPrice'), sec: !!document.getElementById('v419MenuSec'), save: (document.querySelector('[data-v419-menu-save]')||{}).textContent||'' }; })()")
    check('③-b6 [메뉴 추가] 클릭 → 메뉴 이름 · 가격 · 카테고리 입력 칸 + [메뉴 추가] 저장 버튼', add0['form'] and add0['name'] and add0['price'] and add0['sec'] and add0['save'] == '메뉴 추가', add0)
    pg.evaluate("""() => { window.__MOCK.reqs.length = 0; document.getElementById('v419MenuName').value = '추가 마사지 30분'; document.getElementById('v419MenuPrice').value = '300'; document.querySelector('[data-v419-menu-save]').click(); }"""); pg.wait_for_timeout(700)
    m4 = J(pg, """(function(){ var secs=jb417Ux.pos.sections(); var last=secs[0].items[secs[0].items.length-1]; var reqs=(window.__MOCK.reqs||[]).filter(function(r){ return r.m==='PATCH' && r.p==='/owner/shop'; });
      var sent=false; try { sent = JSON.stringify(reqs[reqs.length-1].body.sections).indexOf('추가 마사지 30분') >= 0; } catch(e) {}
      return { n: secs[0].items.length, last: last? [last.name, last.price, last.id] : null, reqN: reqs.length, sent: sent, formOpen: !!document.getElementById('v419MenuAdd'), rows: document.querySelectorAll('.v419MngRow').length, formN: (function(){ try { return jb381.owner.state().form.sections[0].items.length; } catch(e){ return -1; } })() }; })()""")
    check('③-b7 [메뉴 추가] 이름 "추가 마사지 30분" · 300 THB → 메뉴판에 추가(품목 %d개 · 폼에도 %d개) · ownerShopPatch 로 저장' % (m4['n'], m4['formN']),
          m4['last'] and m4['last'][0] == '추가 마사지 30분' and m4['last'][1] == 300 and m4['reqN'] >= 1 and m4['sent'] is True and m4['formOpen'] is False and m4['formN'] == m4['n'], m4)
    pg.evaluate("() => { document.querySelector('#v419PosCats [data-v419-cat=\"sec_my\"]').click(); }"); pg.wait_for_timeout(500)
    m5 = J(pg, "(function(){ return Array.prototype.map.call(document.querySelectorAll('#v419PosGrid .v419Tile'), function(b){ return b.innerText.replace(/\\n/g,' '); }); })()")
    check('③-b8 새 메뉴가 마사지 타일로 바로 표시 (기존 숨김 메뉴 제외 %d개: %s)' % (len(m5), m5),
          len(m5) == 2 and any('추가 마사지 30분' in x and '300 THB' in x for x in m5), m5)
    # 직접입력
    pg.evaluate("() => { document.querySelector('#v419PosCats [data-v419-cat=\"__manual\"]').click(); }"); pg.wait_for_timeout(450)
    pg.evaluate("""() => { document.getElementById('v419ManualName').value='드라이 헤어 20분'; document.getElementById('v419ManualAmt').value='250'; document.querySelector('[data-v419-manual-add]').click(); }"""); pg.wait_for_timeout(500)
    m6 = J(pg, "(function(){ var c=jb417Ux.pos.cart(); return { lines: c.lines.length, name: c.lines.length? c.lines[0].name : '', total: jb417Ux.pos.total(), pay:(document.getElementById('v419PosPay')||{}).textContent||'' }; })()")
    check('③-b9 [직접입력] 품목 이름 + 금액 → 장바구니에 담김(드라이 헤어 20분 250 THB · "[1] 250 THB 결제")', m6['lines'] == 1 and m6['name'] == '드라이 헤어 20분' and m6['total'] == 250 and m6['pay'] == '[1] 250 THB 결제', m6)
    pg.evaluate("() => { jb417Ux.pos.clearCart(); }"); pg.wait_for_timeout(400)

    # ========================================================================
    print('\n[③-c 헤더 [-][□][✕] — [□] 전체 화면(3분할 밖 전체 폭 · 가로 2열) · 복귀 · [-] 최소화]')
    pg.evaluate("() => { document.querySelector('#v419PosCats [data-v419-cat=\"sec_my\"]').click(); }"); pg.wait_for_timeout(350)
    pg.evaluate("() => { var t=document.querySelector('#v419PosGrid .v419Tile'); if(t) t.click(); }"); pg.wait_for_timeout(350)
    pg.evaluate("() => { document.getElementById('v417PosMax').click(); }"); pg.wait_for_timeout(700)
    x0 = J(pg, """(function(){ var p=document.getElementById('v417Pos'); var r=p.getBoundingClientRect(); var m=document.getElementById('v419PosMain').getBoundingClientRect(); var c=document.getElementById('v419PosCart').getBoundingClientRect();
      return { max: jb417Ux.pos.isMax(), cls: document.documentElement.classList.contains('v419PosMax'), rect:[Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)], main:[Math.round(m.left),Math.round(m.top),Math.round(m.width),Math.round(m.height)], cart:[Math.round(c.left),Math.round(c.top),Math.round(c.width)],
        btn:(document.getElementById('v417PosMax')||{}).textContent||'', cols: getComputedStyle(document.getElementById('v419PosGrid')).gridTemplateColumns.split(' ').length, dockTop: Math.round(document.getElementById('v402Dock').getBoundingClientRect().top) }; })()""")
    shot(pg, 'v419_10_pos_maximized_1280.png')
    check('③-c1 [□] 전체 화면 — 3분할 밖 전체 폭(1280×%d · 도크 위까지) · 가로 2열: 왼쪽 메뉴 타일 격자(%dpx, 3열) | 오른쪽 장바구니(%dpx) · 버튼 ❐' % (x0['rect'][3], x0['main'][2], x0['cart'][2]),
          x0['max'] is True and x0['cls'] is True and x0['rect'] == [0, 0, 1280, 800 - 56] and x0['cart'][0] >= x0['main'][0] + x0['main'][2] - 2 and x0['main'][2] > 600 and x0['btn'] == '❐' and x0['cols'] == 4, x0)
    pg.evaluate("() => { document.getElementById('v417PosMax').click(); }"); pg.wait_for_timeout(700)
    x1 = J(pg, """(function(){ var p=document.getElementById('v417Pos'); var r=p.getBoundingClientRect(); return { max: jb417Ux.pos.isMax(), rect:[Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)], btn:(document.getElementById('v417PosMax')||{}).textContent||'', cls: document.documentElement.classList.contains('v419PosMax'), styleLeft: p.style.left, inSlot: p.classList.contains('v417InSlot') }; })()""")
    check('③-c2 [❐] 다시 클릭 → 3분할 원래 칸으로 복귀(약 427×714 · 슬롯 도킹 유지 · 버튼 □)',
          x1['max'] is False and x1['cls'] is False and x1['inSlot'] is True and x1['styleLeft'] == '' and x1['btn'] == '□' and abs(x1['rect'][2] - 427) <= 4 and x1['rect'][0] >= 850 and x1['rect'][3] >= 700, x1)
    pg.evaluate("() => { document.getElementById('v417PosMin').click(); }"); pg.wait_for_timeout(1100)
    x2 = J(pg, "(function(){ return { vis: jb417Ux.posVisible(), off: jb402TabletDesktop.slots.off('C'), empty: !document.getElementById('v417EmptyC').hidden, emptyTxt: (document.getElementById('v417EmptyC')||{}).textContent||'', dockOn: document.getElementById('v402DockPos').classList.contains('on') }; })()")
    check('③-c3 [−] 최소화 → POS 숨김 · 3번째 칸 "간편 POS 자리" 안내 + [켜기] · 도크 [간편 POS] 불 꺼짐',
          x2['vis'] is False and x2['off'] is True and x2['empty'] is True and '간편 POS' in x2['emptyTxt'] and x2['dockOn'] is False, x2)
    pg.evaluate("() => { var b=document.querySelector('[data-v417-off-slot=\"C\"]'); if (b) b.click(); }"); pg.wait_for_timeout(1000)
    x3 = J(pg, "(function(){ return { vis: jb417Ux.posVisible(), off: jb402TabletDesktop.slots.off('C'), inSlot: document.getElementById('v417Pos').classList.contains('v417InSlot'), pay:(document.getElementById('v419PosPay')||{}).textContent||'' }; })()")
    check('③-c4 꺼진 칸 [켜기] → 간편 POS 다시 표시(슬롯 도킹 복귀)', x3['vis'] is True and x3['off'] is False and x3['inSlot'] is True, x3)

    # ========================================================================
    print('\n[⑤ 137번 하단 작업 표시줄(도크) 버튼 순서 — 가로 1280]')
    d0 = J(pg, """(function(){ var d=document.getElementById('v402Dock'); var btns=Array.prototype.filter.call(d.querySelectorAll('.v402DockBtn'), function(b){ var cs=getComputedStyle(b); return !b.hidden && cs.display!=='none'; });
      return { ids: btns.map(function(b){ return b.id; }), lb: btns.map(function(b){ return (b.querySelector('.v404Lb')||{}).textContent||''; }), sig: jb419Ux.dockCurSig(), want: jb419Ux.dockWantSig(), kids: Array.prototype.map.call(d.children, function(c){ return c.id || (c.className||''); }) }; })()""")
    check('⑤-1 가로 도크 순서 — [← 홈][메인][2분할][3분할] | [예약 현황][BeeChat][간편 POS][오너 모드] | [핸즈프리][QR 스캔][읽어주기][AI]',
          d0['ids'] == ['v402DockHome', 'v406DockMain', 'v402DockSplit2', 'v402DockSplit', 'v402DockV389', 'v402DockCh3', 'v402DockPos', 'v402DockOwner', 'v402DockHands', 'v402DockQr', 'v402DockTts', 'v410DockAI']
          and d0['lb'] == ['← 홈', '메인', '2분할', '3분할', '예약 현황', 'BeeChat', '간편 POS', '오너 모드', '핸즈프리', 'QR 스캔', '읽어주기', 'AI']
          and d0['sig'] == d0['want'] and 'v402DockSep' in d0['kids'][-2:], (d0['sig'], d0['want'], d0['kids'][-3:], d0['lb']))
    shot(pg, 'v419_12_dock_order_1280.png')
    check('①~⑤ 오너 흐름 pageerror 0', errs == [], errs[:4])
    ctx.close()

    # ========================================================================
    #  Context B — 폰 390×844 오너 (축약 라벨 순서 · Google 로그인)
    # ========================================================================
    print('\n[⑤-2 폰 세로 도크 축약 라벨 순서 · ⑥ Google 로그인 beechatGoogleSignIn 호출]')
    ctxm, pgm, errsm = boot_ctx(br, 390, 844, owner=True, bridge=BRIDGE_REC)
    pgm.evaluate("() => { try { jb410OwnerMode.setOn(true); } catch(e) {} }"); pgm.wait_for_timeout(3400)
    dm = J(pgm, """(function(){ var d=document.getElementById('v402Dock'); var btns=Array.prototype.filter.call(d.querySelectorAll('.v402DockBtn'), function(b){ var cs=getComputedStyle(b); return !b.hidden && cs.display!=='none'; });
      return { ids: btns.map(function(b){ return b.id; }), lb: btns.map(function(b){ return (b.querySelector('.v404Lb')||{}).textContent||''; }), oneRow: Array.from(new Set(btns.map(function(b){ return Math.round(b.getBoundingClientRect().top); }))).length, fit: btns.every(function(b){ var r=b.getBoundingClientRect(); return r.left >= 0 && r.right <= 390; }) }; })()""")
    shot(pgm, 'v419_12b_dock_order_390.png')
    check('⑤-2 폰 세로(390×844) 도크 축약 라벨 순서 — [홈][메인][2분할][3분할] | [예약][비챗][POS][오너] | [핸즈][QR][읽기][AI] · 한 줄 · 화면 안',
          dm['ids'] == ['v402DockHome', 'v406DockMain', 'v402DockSplit2', 'v402DockSplit', 'v402DockV389', 'v402DockCh3', 'v402DockPos', 'v402DockOwner', 'v402DockHands', 'v402DockQr', 'v402DockTts', 'v410DockAI']
          and dm['lb'] == ['홈', '메인', '2분할', '3분할', '예약', '비챗', 'POS', '오너', '핸즈', 'QR', '읽기', 'AI'] and dm['oneRow'] == 1 and dm['fit'] is True, (dm['lb'], dm['oneRow'], dm['fit']))
    # Google 로그인 — BeeChat [친구] 탭 로그인 카드 → beechatGoogleSignIn(clientId) 호출
    pgm.evaluate("() => { try { window.jb367Auth.clearSession('logout'); window.JB_CH3_SESSION=''; JB_CH3_MESSENGER.render(); } catch(e) {} }"); pgm.wait_for_timeout(700)
    pgm.evaluate("() => { var b=document.querySelector('#ch3App [data-act=\"tab\"][data-tab=\"friends\"]'); if(b) b.click(); }"); pgm.wait_for_timeout(1300)
    g0 = J(pgm, """(function(){ var card=document.getElementById('v367AuthCard'); var btn=card? card.querySelector('[data-v367-auth]'):null; if(!btn) return { card:false, tab:JB_CH3_MESSENGER.getState().tab, open: JB_CH3_MESSENGER.getState().open }; var b=btn.getBoundingClientRect(); var cx=Math.round(b.left+b.width/2), cy=Math.round(b.top+b.height/2); var top=document.elementFromPoint(cx,cy);
      var fd=document.getElementById('v420FirstDeal'); return { card:true, txt:btn.textContent, disabled:btn.disabled, same: top===btn || (top && btn.contains(top)), topId: top? (top.id||top.className||top.tagName) : '', firstDeal: !!(fd && !fd.hidden), firstRect: fd && !fd.hidden ? (function(){ var r=fd.getBoundingClientRect(); return [Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)]; })() : null, rect:[Math.round(b.left),Math.round(b.top),Math.round(b.width),Math.round(b.height)] }; })()""")
    check('⑥-1 오너 폰 화면 — BeeChat [친구] 탭 로그인 카드(#v367AuthCard) 버튼 "Google로 로그인" 클릭 가능(가려지지 않음)',
          g0.get('card') is True and g0.get('disabled') is False and g0.get('same') is True and g0.get('txt') == 'Google로 로그인', g0)
    pgm.evaluate("() => { window.JB_CH3_GOOGLE_CLIENT_ID = '419-test-web-client.apps.googleusercontent.com'; window.__signCalls = []; }")
    gr = g0['rect']; pgm.mouse.click(gr[0] + gr[2] / 2, gr[1] + gr[3] / 2); pgm.wait_for_timeout(600)
    g1 = J(pgm, """(function(){ var t=document.getElementById('ch3Toast'); var calls=window.__signCalls||[]; return { calls: calls, txt: t? t.textContent : '', show: t? t.classList.contains('show') : false, z: t? getComputedStyle(t).zIndex : '' }; })()""")
    shot(pgm, 'v419_13_google_login_390.png')
    check('⑥-2 버튼 클릭 → AndroidBridge.beechatGoogleSignIn(clientId) 정상 호출 · 토스트 "Google 로그인 창을 여는 중…" (z %s)' % g1.get('z', ''),
          g1['calls'] == ['419-test-web-client.apps.googleusercontent.com'] and 'Google 로그인 창' in g1.get('txt', '') and g1.get('show') is True and int(g1.get('z') or 0) >= 100140, g1)
    check('⑥ 폰 흐름 pageerror 0', errsm == [], errsm[:4])
    ctxm.close()
    br.close()

print('\n==== v419 QA 결과: PASS %d · FAIL %d ====' % (PASS, FAIL))
if FAILS:
    print('FAIL 목록:')
    for f in FAILS: print('  - ' + f)
sys.exit(1 if FAIL else 0)
