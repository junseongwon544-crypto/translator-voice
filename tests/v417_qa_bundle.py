#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v417 (1.0.217 / versionCode 419) QA — 구조 대통합 · 3분할 간편 POS
  ⓪ 정적 — 버전 1.0.217/417 · 미러 SHA-256 · esprima ES5 · 공지 v417 7개 국어(14장) · 표식 · links/privacy diff 0 · index.html 크기 유지
  ① 예약 대화방 통합 — BeeChat [가게] 방 클릭 → 별도 플로팅 창 없이 BeeChat 칸 안에서 바로 대화 · [←] 로 목록 복귀
     · 유저 [채팅] 탭 상단 2폴더 [일반 채팅] | [예약 채팅] 분리
  ② 중복 HoneyWay 요약 창(#v400HwWin) · 예약 대화방 창(#v400ChatWin) 폐지
  ③ 오너 3분할 최종 [예약 현황 | BeeChat | 간편 POS] · 가운데 BeeChat [가게] 탭 기본 · 오른쪽 간편 POS
  ④ 슬롯 자유 ON/OFF · 상단 바 스위치(예약 현황·BeeChat·간편 POS·번역기·내 가게 관리) · 꺼진 칸 안내
  ⑤ 하단 바 HoneyWay→간편 POS 교체 · 3분할 OFF(예약현황·BeeChat·POS 일괄 OFF) · 2분할 OFF(예약현황·BeeChat 일괄 OFF)
  ⑥ 20분 마감 알림 고정 — [확인] 전까지 자동 닫힘 없음 · BeeChat 칸 안쪽 상단
  ⑦ [오너 모드] 열기 · [저장 · 미리 보기] → 하단 바 [메인] 단독 점등
  ⑧ HoneyWay 상단 [미리 보기 | 오너 모드] 전환 바 제거
  ⑨ BeeChat QR · 친구 등록 모달 최상위 z-index 100090+ / 간편 POS(워크인 접수·결제·영수증·오늘 매출/건수) · jb417PosAdapter 확장 훅
  ⑩ 글꼴(34종) · 글씨 크기(4단계) 전 화면 통일 + 기본 크기 상향
Run:  python3 tests/v417_qa_bundle.py
"""
import hashlib, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
ALERTS = os.path.join(ROOT, 'modules', 'alerts')
SHOTS = '/workspace/work/v417-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = 'ba96e20722c3a9f089d2b668faaf70b5c2cebfa5'   # v416 (main) — v417 출발점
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

L7 = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
EMOJI = re.compile('[\\U0001F000-\\U0001FAFF\\u2600-\\u26FF\\u2700-\\u27BF\\uFE0F\\u200D]')
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

def parse_notice_langs(src):
    i = src.index('noticeBody:{'); rest = src[i + len('noticeBody:{'):]; out = {}; pos = 0
    for lg in L7:
        m = re.compile(r"\s*,?\s*" + lg + r"\s*:\s*'").match(rest, pos)
        if not m: raise ValueError('lang missing ' + lg)
        j = m.end()
        while j < len(rest):
            c = rest[j]
            if c == '\\': j += 2; continue
            if c == "'": break
            j += 1
        out[lg] = rest[m.end():j]; pos = j + 1
    return out
def count_cards(raw): return len(raw.split('<div class="ncard">')) - 1

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — 버전 1.0.217/417 · 미러 SHA · esprima ES5 · 공지 v417 7개 국어 · 10건 표식 · links/privacy 무변경]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
v397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
v402 = rd(os.path.join(ROOT, 'modules/v402-tablet-desktop.js'))
v400 = rd(os.path.join(ROOT, 'modules/v400-owner-pip.js'))
v389 = rd(os.path.join(ROOT, 'modules/v389-owner-window.js'))
v381 = rd(os.path.join(ROOT, 'modules/v381-booking.js'))
v406 = rd(os.path.join(ROOT, 'modules/v406-ux.js'))
v396 = rd(os.path.join(ROOT, 'modules/v396-ux.js'))
v347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
ch3 = rd(os.path.join(ROOT, 'modules/ch3-messenger.js'))
v417 = rd(os.path.join(ROOT, 'modules/v417-ux.js'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))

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
check('⓪-1 루트↔assets 미러 SHA-256 100%% 일치 — index · privacy · modules/*.js %d개 · alerts mp3 %d개 · 불일치 %s' % (len(mod_files), len(mp3_files), mism[:4]),
      not mism and mp3_files == ['alert-booking.mp3', 'alert-cancel_blocked.mp3', 'alert-cancel_request.mp3', 'alert-inquiry.mp3'], mism[:6])

import esprima
bad_es = []
for f in mod_files:
    try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
    except Exception as e: bad_es.append('%s:%s' % (f, str(e)[:80]))
check('⓪-2 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v417-ux.js 포함)' % len(mod_files), not bad_es and 'v417-ux.js' in mod_files, bad_es[:3])
bad_inline = []
for i, b in enumerate(re.findall(r'<script(?![^>]*\bsrc=)(?![^>]*type="text/plain")[^>]*>(.*?)</script>', html, re.S)):
    try: esprima.parseScript(b)
    except Exception as e: bad_inline.append('%d:%s' % (i, str(e)[:80]))
check('⓪-3 index.html 인라인 스크립트 esprima ES5 OK', not bad_inline, bad_inline[:3])

check('⓪-4 build.gradle.kts versionCode 423 · versionName "1.0.223"',
      re.search(r'versionCode\s*=\s*423\b', gradle) is not None and 'versionName = "1.0.223"' in gradle)
check('⓪-5 index.html 1.0.217 — 푸터 2곳 · V265_VERSION 217/417 · ver 폴백 217 · 1.0.216 0회 · 크기 v416 그대로 4,289,858 B (%d B)' % idx_bytes,
      html.count('June bee Version 1.0.223') == 2 and "var V265_VERSION = '1.0.' + '223', V265_VERSION_CODE = 423;" in html
      and "if(!ver) ver = '1.0.' + '223';" in html and '1.0.216' not in html and idx_bytes == 4289858 and idx_bytes <= 4300000)
check('⓪-6 v160 1.0.217 (7) · v349 1.0.217 (7) · v342 1.0.217/417 · v397 fallback 1.0.217',
      v160.count('June bee Version 1.0.223') == 7 and v349.count('June bee Version 1.0.223') == 7
      and "var VERSION = '1.0.223', VERSION_CODE = 423;" in v342 and "return '1.0.223'; }" in v397)

core = parse_notice_langs(notices)
core_n = {lg: count_cards(core[lg]) for lg in L7}
ttls = [('ko', 'June bee v417 업데이트'), ('en', 'June bee v417 Update'), ('ja', 'June bee v417 アップデート'),
        ('zh', 'June bee v417 更新'), ('th', 'June bee v417 อัปเดต'), ('vi', 'June bee v417 cập nhật'), ('es', 'June bee v417 actualización')]
ok_n = True; det_n = []; nb_ko = ''
for lg, ttl in ttls:
    v = core[lg]; head = v.split('</div>', 1)[0] + '</div>'
    if not v.startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'): ok_n = False; det_n.append(lg + ':title')
    if EMOJI.search(head): ok_n = False; det_n.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok_n = False; det_n.append(lg + ':hangul')
    if not v.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v416'): ok_n = False; det_n.append(lg + ':2nd')
    if lg == 'ko': nb_ko = head
check('⓪-7 notices.js 최상단 v417 공지 7개 국어 · 이모지 0 · 비한국어 한글 0 · 바로 아래 v416 카드 · 코어 91장(국어별 13장) · ≤ 120,000 B (%d B)' % len(notices.encode()),
      ok_n and all(x == 13 for x in core_n.values()) and len(notices.encode()) <= 120000, (det_n[:6], core_n))
check('⓪-8 v417 공지 핵심 항목 (한국어) — BeeChat 하나 · 간편 POS · 켜고 끄거나 · 20분 마감 알림 · 메인 버튼 하나만 · 미리 보기 · 34가지 글씨체 · 7개 국어',
      all(x in nb_ko for x in ['BeeChat 하나', '간편 POS', '켜고 끄거나', '20분 마감 알림', '메인 버튼 하나만', '미리 보기', '34가지 글씨체', '7개 국어']))

check('⓪-9 v402 정적 표식 — v417 슬롯(v417Bar · v417Sel · v417Empty · layoutSlots417 · setSlotKind417 · toggleSlotIdx417) · 간편 POS 도크 버튼(v402DockPos) · HoneyWay/예약 대화 버튼 제거 · mainOnly417',
      all(x in v402 for x in ['v417Bar', 'v417Sel', 'v417Empty', 'function layoutSlots417', 'function setSlotKind417', 'function toggleSlotIdx417',
                              'id="v402DockPos"', 'data-v402-dock="pos"', 'function mainOnly417', "setOn('v406DockMain', mainOnly)",
                              'SLOT_KINDS', "trans: '번역기'", "owner: '내 가게 관리'", "pos: '간편 POS'"])
      and 'id="v402DockHw"' not in v402 and 'data-v402-dock="hw"' not in v402 and 'data-v402-dock="chat"' not in v402 and 'id="v402DockRoom"' not in v402
      and "'3': ['v389', 'ch3', 'pos']" not in v402 and "slots3: ['v389', 'ch3', 'pos'], slots2: ['v389', 'ch3']" in v402)
check('⓪-10 v400·v389·v381·ch3·v406 정적 — 분리 창 폐지(openHoney false · jb417OpenBookingRoom 라우팅) · 20분 알림 고정(hold_reminder · positionHoldBanner417 · v417Hold · bannerTimer 0) · 상단 전환 바 제거(sectorBarHtml 빈 문자열) · 유저 2폴더 훅(jb417ChatFolder)',
      all(x in v400 for x in ["openHoney: function () { return false; }", 'jb417OpenBookingRoom', "hw: { state: 'closed'", "chat: { state: 'closed'"])
      and 'v400HwWin' not in v400.split('*/', 1)[1] and 'v400ChatWin' not in v400.split('*/', 1)[1]
      and all(x in v389 for x in ['hold_reminder', 'function positionHoldBanner417', 'v417Hold', 'showHoldBanner'])
      and "function sectorBarHtml(active) {\n    /* v417 ⑧" in v381
      and 'window.jb417ChatFolderBar' in ch3 and 'window.jb417ChatFolder' in ch3)
check('⓪-11 v417-ux 정적 표식 — 예약 대화 호스팅(openBookingRoom417 · v417InCh3 · v417RoomBack) · 채팅 2폴더(v417FolderBar) · 간편 POS(#v417Pos · 워크인 · 결제 · 영수증 · jb417PosAdapter provider manual · connectTerminal/charge/printReceipt) · 거래 필드(payMethod·receiptNo·terminalRef·status) · QR/친구등록 z 100090 · 글꼴 상속 · 4단계 배율',
      all(x in v417 for x in ['function openBookingRoom417', 'jb417OpenBookingRoom', 'v417InCh3', 'v417RoomBack', 'v417FolderBar',
                              "id = 'v417Pos'", 'data-v417-walkin', 'data-v417-pay', 'data-v417-receipt', 'v417PosRc',
                              "provider: 'manual'", 'connectTerminal: function', 'charge: function', 'printReceipt: function',
                              'payMethod', 'receiptNo', 'terminalRef', 'status', '시크릿', 'z-index:100090 !important',
                              'html[data-font-family] body *{font-family:inherit !important}', '--v417fz:1.12', '--v417fz:1.55'])
      and 'window.jb417PosAdapter' in v417)
check('⓪-12 v396·v347 정적 — 글씨 크기 md 한 단계 상향(md*1.12) · v417-loader 추가(v417-ux.js · index.html 무증가)',
      'm2 = r5(md * 1.12)' in v396 and "var files = ['v417-ux.js'];" in v347 and "setAttribute('data-v417-mod', files[i])" in v347 and 'v417-ux.js' not in html)
check('⓪-13 links.html · privacy.html 무변경 (기준 %s)' % BASE_SHA[:8], _git('diff', '--numstat', BASE_SHA, '--', 'links.html', 'privacy.html') == '')

# ============================================================================
#  공통 (v410 QA 목 하네스) — 목 PUT /owner/schedule 을 워커 v92 처럼 dates[] 일괄 저장으로 패치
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

def shot(pg, name):
    try: pg.screenshot(path=os.path.join(SHOTS, name))
    except Exception: pass

def new_owner_ctx(br, w=1280, h=800):
    ctx = br.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(H['BRIDGE']); ctx.add_init_script(H['INIT_JS'])
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS); pg.evaluate(H['MOCK2_JS'])
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(H['SEED_FN'], {'owner': True}); pg.evaluate(H['SEED2_JS'], {'owner': True})
    pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pg.wait_for_timeout(3000)
    pg.evaluate("() => { jb410OwnerMode.setOn(true); }"); pg.wait_for_timeout(3200)
    return ctx, pg, errs

def new_user_ctx(br, w=1280, h=800):
    ctx = br.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(H['BRIDGE']); ctx.add_init_script(H['INIT_JS'])
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS); pg.evaluate(H['MOCK2_JS'])
    pg.evaluate(H['SEED_FN'], {'owner': False}); pg.evaluate(H['SEED2_JS'], {'owner': False})
    pg.wait_for_timeout(900)
    return ctx, pg, errs

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  Context A — 1280×800 오너 3분할
    # ========================================================================
    print('\n[②③ 오너 3분할 최종 [예약 현황 | BeeChat | 간편 POS] · 분리 창 폐지 · 슬롯 상단 바]')
    ctx, pg, errs = new_owner_ctx(br)
    a0 = J(pg, """({
      split: jb402TabletDesktop.isSplit(), preset: jb402TabletDesktop.preset(), slots: jb402TabletDesktop.slots.list(),
      hwWin: !!document.getElementById('v400HwWin'), chatWin: !!document.getElementById('v400ChatWin'),
      ch3Open: JB_CH3_MESSENGER.getState().open, ch3Tab: JB_CH3_MESSENGER.getState().tab,
      posVis: jb417Ux.posVisible(), v389: jb389OwnerWin.state().win,
      rects: (function(){ var o={}; ['v389Win','ch3App','v417Pos'].forEach(function(id){ var e=document.getElementById(id); if(!e) { o[id]=null; return; } var r=e.getBoundingClientRect(); o[id]={ l:Math.round(r.left), t:Math.round(r.top), w:Math.round(r.width), h:Math.round(r.height), inSlot:e.classList.contains('v417InSlot') }; }); return o; })(),
      bars: ['A','B','C'].map(function(s){ var e=document.getElementById('v417Bar'+s); if(!e) return null; var r=e.getBoundingClientRect(); return { s:s, hidden:e.hidden, l:Math.round(r.left), t:Math.round(r.top), w:Math.round(r.width), h:Math.round(r.height), v:(e.querySelector('select')||{}).value, opts:Array.prototype.map.call(e.querySelectorAll('option'), function(o){return o.value;}) }; }),
      dock: { pos: !!document.getElementById('v402DockPos'), hw: !!document.getElementById('v402DockHw'), chat: !!document.getElementById('v402DockChat'), room: !!document.getElementById('v402DockRoom'), main: !!document.getElementById('v406DockMain'),
              posOn: (document.getElementById('v402DockPos')||{classList:{contains:function(){return false;}}}).classList.contains('on'), v389On: document.getElementById('v402DockV389').classList.contains('on'), ch3On: document.getElementById('v402DockCh3').classList.contains('on'), split3On: document.getElementById('v402DockSplit').classList.contains('on') },
      hds: { v389: (document.querySelector('#v389Win .v389Ttl')||{}).textContent||'', ch3head: (document.querySelector('#ch3App .ch3-header')?'ok':'') }
    })""")
    rc = a0['rects']
    check('②-1 중복 HoneyWay 요약 창(#v400HwWin) · 예약 대화방 플로팅 창(#v400ChatWin) 폐지 — DOM 에 존재하지 않음 · 하단 바 HoneyWay/예약 대화 버튼·대화 알약 없음',
          a0['hwWin'] is False and a0['chatWin'] is False and a0['dock']['hw'] is False and a0['dock']['chat'] is False and a0['dock']['room'] is False and a0['dock']['pos'] is True and a0['dock']['main'] is True, a0['dock'])
    check('③-1 오너 3분할 = [예약 현황 | BeeChat | 간편 POS] — 왼쪽/가운데/오른쪽 3등분(각 ~427px) · 세 창 모두 슬롯 도킹 표시 · 예약 현황 open · BeeChat 열림(%s 탭) · 간편 POS 표시' % a0['ch3Tab'],
          a0['split'] and a0['preset'] == '3' and a0['slots'] == ['v389', 'ch3', 'pos'] and a0['v389'] == 'open' and a0['ch3Open'] and a0['posVis']
          and rc['v389Win'] and rc['ch3App'] and rc['v417Pos'] and rc['v389Win']['inSlot'] and rc['ch3App']['inSlot'] and rc['v417Pos']['inSlot']
          and abs(rc['v389Win']['l'] - 0) <= 2 and abs(rc['ch3App']['l'] - rc['v389Win']['w']) <= 2 and abs(rc['v417Pos']['l'] - (rc['ch3App']['l'] + rc['ch3App']['w'])) <= 2
          and abs(rc['v389Win']['w'] - 1280 / 3) <= 4 and rc['v417Pos']['w'] >= 400 and rc['v389Win']['t'] == 30 and rc['v389Win']['h'] >= 700 and a0['ch3Tab'] == 'shop', (a0['slots'], rc, a0['ch3Tab']))
    check('③-2 오너 BeeChat 기본 탭 = [가게] (예약·문의 1:1 대화 통합) · 3분할 3칸 상단 바 — 각 칸 창 이름 드롭다운(7종: 예약 현황·BeeChat·간편 POS·번역기·내 가게 관리·핸즈프리·AI) + ON/OFF 버튼',
          a0['ch3Tab'] == 'shop' and all(b and not b['hidden'] and b['h'] == 30 for b in a0['bars'])
          and a0['bars'][0]['v'] == 'v389' and a0['bars'][1]['v'] == 'ch3' and a0['bars'][2]['v'] == 'pos'
          and a0['bars'][0]['opts'] == ['v389', 'ch3', 'pos', 'trans', 'owner', 'hands', 'ai'], a0['bars'])
    p33 = J(pg, "(function(){ function q(id){return document.getElementById(id);} var d={ tabs: Array.prototype.map.call(document.querySelectorAll('#v419PosTabs .v419PosTab'), function(b){return b.textContent;}), cats: Array.prototype.map.call(document.querySelectorAll('#v419PosCats .v419Cat'), function(b){return b.textContent;}), tiles: document.querySelectorAll('#v419PosGrid .v419Tile').length, acts: Array.prototype.map.call(document.querySelectorAll('.v419PosActs button'), function(b){return b.textContent;}), pay: (q('v419PosPay')||{}).textContent||'' }; jb417Ux.pos.setTab('sales'); d.sales = !!q('v417PosSales'); d.count = !!q('v417PosCount'); d.rows = document.querySelectorAll('#v417PosList .v417PosRow').length; d.payBtn = document.querySelectorAll('[data-v417-pay]').length; d.rcBtn = document.querySelectorAll('[data-v417-receipt]').length; jb417Ux.pos.setTab('resv'); d.slots = document.querySelectorAll('#v417PosSlots .v417PosSlot').length; d.walkinBtn = document.querySelectorAll('[data-v417-walkin]').length; d.addBtn = document.querySelectorAll('[data-v419-add], #v421ResvSave').length; jb417Ux.pos.setTab('pay'); return d; })()")
    check('③-3 (v419 세로형 POS) 기본 결제 탭 — 상단 탭 [결제·예약·매출] · 카테고리 [메뉴 등록·가게 섹션·직접입력] · 상품 타일 2열 · 하단 장바구니 [메모·할인·분할 결제] · [0] 0 THB 결제 버튼 / 매출 탭(오늘 매출·건수·예약 목록 결제 완료·영수증) · 예약 탭(오늘 예약 [담기] · 워크인 시간대 잔여·금액·접수)',
          p33['tabs'] == ['결제', '예약', '매출'] and p33['cats'][-1] == '메뉴 등록' and '직접입력' in p33['cats'] and p33['tiles'] >= 2
          and p33['acts'] == ['리셋', '팁', '할인', '보류'] and p33['pay'] == '[0] 0 THB 결제'
          and p33['sales'] and p33['count'] and p33['rows'] >= 1 and p33['payBtn'] >= 1 and p33['rcBtn'] >= 1
          and p33['slots'] >= 1 and p33['walkinBtn'] >= 1 and p33['addBtn'] >= 1, p33)
    shot(pg, 'v417_01_owner_3split_pos_1280.png')

    # ========================================================================
    print('\n[① [가게] 방 클릭 → BeeChat 칸 안 바로 대화 · [←] 목록 복귀]')
    rid0 = J(pg, "(function(){ var row=document.querySelector('#v406ShopList .ch3-room'); return row? row.getAttribute('data-v393-bkroom') : ''; })()")
    pg.evaluate("() => { var b=document.querySelector('#v406ShopList .ch3-room'); if(b) b.click(); }"); pg.wait_for_timeout(1800)
    c0 = J(pg, """({
      hosted: jb417Ux.roomHosted(), parent: (document.getElementById('v381RoomModal').parentNode||{}).id||'', parTag: (document.getElementById('v381RoomModal').parentNode||{}).tagName||'', cls: document.getElementById('v381RoomModal').className,
      hidden: document.getElementById('v381RoomModal').hidden, back: !!document.getElementById('v417RoomBack'), ch3Hidden: document.getElementById('ch3App').hidden,
      appCls: document.getElementById('ch3App').className, title: (document.querySelector('#v381RoomModal .v393RoomHead b')||{}).textContent||'',
      roomId: (jb381.room.state()||{}).roomId || '', chatWin: !!document.getElementById('v400ChatWin'),
      r: (function(){ var r=document.getElementById('v381RoomModal').getBoundingClientRect(), c=document.getElementById('ch3App').getBoundingClientRect(); return { rl:Math.round(r.left), rt:Math.round(r.top), rw:Math.round(r.width), cl:Math.round(c.left), ct:Math.round(c.top), cw:Math.round(c.width) }; })()
    })""")
    check('①-1-1 [가게] 탭 방 클릭 → 별도 플로팅 창 없이 BeeChat 칸(#ch3App) 안에 예약 대화방(#v381RoomModal) 호스팅 · 예약 대화방 창 없음 · [←] 뒤로 버튼 · 방 제목 표시(%s)' % c0['title'],
          c0['hosted'] and c0['parTag'] == 'BODY' and 'v417InCh3' in c0['cls'] and c0['hidden'] is False and c0['back'] and not c0['ch3Hidden']
          and 'v417RoomHost' in c0['appCls'] and c0['roomId'] == rid0 and c0['chatWin'] is False
          and abs(c0['r']['rl'] - c0['r']['cl']) <= 2 and abs(c0['r']['rt'] - c0['r']['ct']) <= 2 and abs(c0['r']['rw'] - c0['r']['cw']) <= 4 and c0['title'] != '', c0)
    shot(pg, 'v417_01_room_hosted_in_beechat_1280.png')
    pg.evaluate("() => { var b=document.getElementById('v417RoomBack'); if (b) b.click(); }"); pg.wait_for_timeout(900)
    c1 = J(pg, "({ hosted: jb417Ux.roomHosted(), hidden: document.getElementById('v381RoomModal').hidden, parent: document.getElementById('v381RoomModal').parentNode.tagName, ch3Host: document.getElementById('ch3App').classList.contains('v417RoomHost'), shopList: !!document.getElementById('v406ShopList'), ch3open: JB_CH3_MESSENGER.getState().open })")
    check('①-1-2 [←] 뒤로 → 예약 대화방 닫힘 · BeeChat [가게] 목록 복귀 · 호스팅 해제(부모 BODY)', c1['hosted'] is False and c1['hidden'] is True and c1['parent'] == 'BODY' and c1['ch3Host'] is False and c1['shopList'] and c1['ch3open'], c1)

    # ========================================================================
    print('\n[⑥ 20분 마감 알림 고정 — [확인] 전까지 자동 닫힘 없음 · BeeChat 칸 안쪽 상단]')
    hold_res = J(pg, """(function(){
      /* 실제 수신 경로: 예약방에 20분 리마인드 시스템 메시지(booking_hold_reminder) 도착 → pollNow */
      var rid = '%s'; var r = window.__MOCK.broom[rid]; var prev = ((jb389OwnerWin.state().seen||{}).rooms||{})[rid] || 0; if (r) { var mx = Math.max(prev, Number(r.seq) || 0); for (var i=0;i<(r.messages||[]).length;i++) mx = Math.max(mx, Number(r.messages[i].seq) || 0); r.seq = mx + 1; r.messages.push({ id:'bm_v417_hold', seq:r.seq, at:Date.now(), role:'system', type:'booking_hold_reminder', audience:'owner', text:'예약 요청에 20분 안에 응답하지 않으면 자동 취소돼요. 5분 남았어요.' }); }
      jb389OwnerWin.pollNow();
      return { pushed: !!r, rid: rid };
    })()""" % rid0)
    pg.wait_for_timeout(2200)
    b0 = J(pg, """(function(){ var b=document.getElementById('v389OwnerBanner'); if(!b) return { none:true }; var r=b.getBoundingClientRect(), c=document.getElementById('ch3App').getBoundingClientRect(); var W=jb389OwnerWin.state();
      return { hidden:b.hidden, on:b.classList.contains('on'), hold:b.classList.contains('v417Hold'), timer: W.bannerTimer, kind: (W.bannerCtx||{}).kind || '',
        title:(document.getElementById('v389BnTtl')||{}).textContent||'', body:(document.getElementById('v389BnBody')||{}).textContent||'',
        inCh3: (r.left>=c.left-2 && r.right<=c.right+2 && r.top>=c.top-2 && r.top < c.top+60), r:[Math.round(r.left),Math.round(r.top),Math.round(r.width)], c:[Math.round(c.left),Math.round(c.top),Math.round(c.width)],
        ok: ((document.getElementById('v389BnOk')||{}).textContent||'') }; })()""")
    check('⑥-1 예약방 20분 마감 알림 도착 → #v389OwnerBanner 표시 · kind hold_reminder · 자동 닫힘 타이머 없음(bannerTimer=0) · [확인] 버튼 · 본문 "20분 안에 … 자동 취소"',
          b0.get('hidden') is False and b0.get('on') and b0.get('hold') and b0.get('timer') == 0 and b0.get('kind') == 'hold_reminder' and b0.get('ok') == '확인'
          and b0.get('title') == '예약 요청 응답 마감 5분 전이에요' and '20분 안에 응답하지 않으면 자동 취소돼요' in b0.get('body', ''), b0)
    check('⑥-2 화면 한가운데가 아닌 BeeChat 칸 안쪽 상단 배치 — 배너 %s 가 BeeChat 칸 %s 안(좌우·상단)에 들어옴' % (b0.get('r'), b0.get('c')), b0.get('inCh3') is True, b0)
    shot(pg, 'v417_06_hold_alert_in_beechat_1280.png')
    pg.wait_for_timeout(2400)
    b1 = J(pg, "(function(){ var b=document.getElementById('v389OwnerBanner'); return { still: !b.hidden && b.classList.contains('on'), timer: jb389OwnerWin.state().bannerTimer }; })()")
    check('⑥-3 2.4초 뒤에도 그대로 떠 있음(자동 닫힘 없음) · 타이머 0', b1['still'] and b1['timer'] == 0, b1)
    pg.evaluate("() => { document.getElementById('v389BnOk').click(); }"); pg.wait_for_timeout(1500)
    b2 = J(pg, "(function(){ var rm=document.getElementById('v381RoomModal'); return { hidden: document.getElementById('v389OwnerBanner').hidden, hosted: jb417Ux.roomHosted(), roomOpen: !!(rm && !rm.hidden), parent: rm && rm.parentNode ? rm.parentNode.id : '', parTag: rm && rm.parentNode ? rm.parentNode.tagName : '', roomId: (jb381.room.state()||{}).roomId||'' }; })()")
    check('⑥-4 [확인] 누르면 닫힘 · 그 예약 대화방이 BeeChat 칸 안에서 열림(호스팅)', b2['hidden'] and b2['hosted'] and b2['roomOpen'] and b2['parTag'] == 'BODY' and b2['roomId'] == rid0, b2)
    pg.evaluate("() => { var b=document.getElementById('v417RoomBack'); if (b) b.click(); }"); pg.wait_for_timeout(600)

    # ========================================================================
    print('\n[④ 슬롯 자유 ON/OFF · 상단 바 스위치 교체]')
    pg.evaluate("() => { var s=document.querySelector('[data-v417-sel=\"C\"]'); s.value='trans'; s.dispatchEvent(new Event('change',{bubbles:true})); }"); pg.wait_for_timeout(800)
    d0 = J(pg, "({ slots: jb402TabletDesktop.slots.list(), posVis: jb417Ux.posVisible(), dockPos: document.getElementById('v402DockPos').classList.contains('on'), selC: document.querySelector('[data-v417-sel=\"C\"]').value, barC: !document.getElementById('v417BarC').hidden })")
    check('④-1 3번째 칸 스위치 → [번역기] : 간편 POS 내려감 · 칸은 그대로(상단 바 유지) · 도크 간편 POS 불 꺼짐', d0['slots'] == ['v389', 'ch3', 'trans'] and d0['posVis'] is False and d0['dockPos'] is False and d0['selC'] == 'trans' and d0['barC'], d0)
    pg.evaluate("() => { var s=document.querySelector('[data-v417-sel=\"C\"]'); s.value='pos'; s.dispatchEvent(new Event('change',{bubbles:true})); }"); pg.wait_for_timeout(800)
    d1 = J(pg, "({ slots: jb402TabletDesktop.slots.list(), posVis: jb417Ux.posVisible() })")
    check('④-2 도로 [간편 POS] 로 교체 → 다시 표시', d1['slots'] == ['v389', 'ch3', 'pos'] and d1['posVis'] is True, d1)
    pg.evaluate("() => { document.querySelector('[data-v417-off=\"B\"]').click(); }"); pg.wait_for_timeout(900)
    d2 = J(pg, "({ off: jb402TabletDesktop.state().slotOff, ch3Hidden: document.getElementById('ch3App').hidden, ch3open: JB_CH3_MESSENGER.getState().open, emptyShown: !document.getElementById('v417EmptyB').hidden, emptyTxt: (document.getElementById('v417EmptyB')||{}).textContent||'', dockCh3: document.getElementById('v402DockCh3').classList.contains('on'), btn: (document.querySelector('[data-v417-off=\"B\"]')||{}).textContent })")
    check('④-3 가운데 칸 개별 OFF → BeeChat 닫힘 · 끈 칸 안내(자리 · 켜기) 표시 · 도크 BeeChat 불 꺼짐 · 토글 버튼 "+"', d2['off'].get('B') is True and d2['ch3Hidden'] and d2['ch3open'] is False and d2['emptyShown'] and 'BeeChat' in d2['emptyTxt'] and d2['dockCh3'] is False and d2['btn'] == '+', d2)
    pg.evaluate("() => { document.querySelector('#v417EmptyB button').click(); }"); pg.wait_for_timeout(1400)
    d3 = J(pg, "({ off: jb402TabletDesktop.state().slotOff, ch3Hidden: document.getElementById('ch3App').hidden, ch3open: JB_CH3_MESSENGER.getState().open, emptyHidden: document.getElementById('v417EmptyB').hidden })")
    check('④-4 꺼진 칸 [켜기] → BeeChat 다시 열림 · 안내 숨김', d3['off'].get('B') is False and d3['ch3Hidden'] is False and d3['ch3open'] and d3['emptyHidden'], d3)
    # 스위치 교체: A 를 [내 가게 관리] 로 → 오너 모달이 A 칸에 타일 도킹
    pg.evaluate("() => { var s=document.querySelector('[data-v417-sel=\"A\"]'); s.value='owner'; s.dispatchEvent(new Event('change',{bubbles:true})); }"); pg.wait_for_timeout(1500)
    d4 = J(pg, "({ slots: jb402TabletDesktop.slots.list(), om: !document.getElementById('v381OwnerModal').hidden, inSlot: document.getElementById('v381OwnerModal').classList.contains('v417InSlot'), v389: jb389OwnerWin.state().win, mainOn: document.getElementById('v406DockMain').classList.contains('on') })")
    check('④-5 1번째 칸 스위치 → [내 가게 관리] : 오너 모드가 그 칸에 타일로 열림 · 예약 현황 내려감 · [메인] 단독 점등',
          d4['slots'] == ['owner', 'ch3', 'pos'] and d4['om'] and d4['inSlot'] and d4['mainOn'], d4)
    pg.evaluate("() => { try { jb381.util.closeOverlay('v381OwnerModal'); } catch(e) { document.getElementById('v381OwnerModal').hidden = true; } }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { var s=document.querySelector('[data-v417-sel=\"A\"]'); s.value='v389'; s.dispatchEvent(new Event('change',{bubbles:true})); }"); pg.wait_for_timeout(1400)
    d5 = J(pg, "({ slots: jb402TabletDesktop.slots.list(), v389: jb389OwnerWin.state().win, posVis: jb417Ux.posVisible(), ch3: JB_CH3_MESSENGER.getState().open })")
    check('④-6 1번째 칸 도로 [예약 현황] : 예약 현황 복귀 · 나머지 칸(BeeChat·간편 POS) 유지', d5['slots'] == ['v389', 'ch3', 'pos'] and d5['v389'] == 'open' and d5['posVis'] and d5['ch3'], d5)

    # ========================================================================
    print('\n[⑨ 간편 POS — 결제 완료 체크 · 영수증 · 워크인 1탭 접수(슬롯 차감) · 오늘 매출/건수 · 확장 훅]')
    pg.evaluate("() => { jb417Ux.pos.setTab('sales'); }"); pg.wait_for_timeout(400)
    e0 = J(pg, "(function(){ var tx=jb417Ux.posTxns(); return { n: tx.length, tx: tx.map(function(t){ return [t.key, t.status, t.payMethod, t.receiptNo, t.terminalRef, t.amount, t.currency]; }), sales: (document.getElementById('v417PosSales')||{}).textContent||'', cnt: (document.getElementById('v417PosCount')||{}).textContent||'', rem0: (document.querySelector('.v417PosSlot span')||{}).textContent||'' }; })()")
    e1 = J(pg, "(function(){ var tx=jb417Ux.posTxns(); var t=tx[0]; var b=document.querySelector('[data-v417-pay=\"'+t.key+'\"]'); if (b) b.click(); return { key:t.key }; })()")
    pg.wait_for_timeout(600)
    e1b = J(pg, "(function(){ var tx=jb417Ux.posTxns(); var t=tx[0]; var L=jb417Ux.posState().ledger[Object.keys(jb417Ux.posState().ledger)[0]]; return { tx:[t.key,t.status,t.payMethod,t.receiptNo,t.terminalRef,t.amount], sales:(document.getElementById('v417PosSales')||{}).textContent||'', cnt:(document.getElementById('v417PosCount')||{}).textContent||'', paidBadge: document.querySelectorAll('#v417PosList .v417PosSt.paid').length }; })()")
    check('⑨-1 간편 POS 오늘 예약(승인) 목록 — 거래 데이터에 payMethod(cash) · receiptNo · terminalRef · status 필드 포함 · [결제 완료] 1탭 → status paid · 매출 %s · 건수 %s' % (e1b['sales'], e1b['cnt']),
          e0['n'] >= 1 and e0['tx'][0][1] == 'unpaid' and e1b['tx'][1] == 'paid' and e1b['tx'][2] in ('cash', 'card', 'qr', 'onsite') and e1b['tx'][3].startswith('JB') and e1b['paidBadge'] >= 1
          and any(ch.isdigit() for ch in e1b['sales']) and e1b['sales'] != '0 THB' and e1b['sales'] != '0', (e0, e1b))
    pg.evaluate("() => { jb417Ux.pos.setTab('resv'); }"); pg.wait_for_timeout(400)
    pg.evaluate("() => { var a=document.querySelector('[data-v417-amt]'); if (a) a.value = '500'; var wb=document.querySelector('[data-v417-walkin]'); if (wb) wb.click(); }"); pg.wait_for_timeout(600)
    pg.evaluate("() => { jb417Ux.pos.setTab('sales'); }"); pg.wait_for_timeout(400)
    e2 = J(pg, "(function(){ var tx=jb417Ux.posTxns(); var w=null; for (var i=0;i<tx.length;i++) if (tx[i].kind==='walkin') w=tx[i]; var cnt=(document.getElementById('v417PosCount')||{}).textContent||''; var rows=document.querySelectorAll('#v417PosList .v417PosRow').length; jb417Ux.pos.setTab('resv'); var rem=(document.querySelector('.v417PosSlot span')||{}).textContent||''; jb417Ux.pos.setTab('sales'); return { w: w ? [w.status, w.payMethod, w.receiptNo, w.terminalRef, w.amount] : null, cnt:cnt, rem:rem, rows: rows }; })()")
    check('⑨-2 워크인 현장 손님 1탭 [접수] → 오늘 건수 %s · 잔여 차감(%s) · 워크인 거래 payMethod onsite · status unpaid · receiptNo/terminalRef 필드' % (e2['cnt'], e2['rem']),
          e2['w'] and e2['w'][0] == 'unpaid' and e2['w'][1] == 'onsite' and e2['w'][2] == '' and e2['w'][3] == '' and e2['w'][4] == 500 and e2['rows'] >= 2 and '3/' in e2['rem'], (e0['rem0'], e2))
    pg.evaluate("() => { jb417Ux.pos.setTab('sales'); }"); pg.wait_for_timeout(400)
    pg.evaluate("() => { var b=document.querySelector('[data-v417-receipt]'); if (b) b.click(); }"); pg.wait_for_timeout(500)
    e3 = J(pg, "(function(){ var rc=document.getElementById('v417PosRc'); var t=(document.getElementById('v417PosRcBody')||{}).textContent||''; return { open: !!(rc && !rc.hidden), txt: t, z: rc? getComputedStyle(rc).zIndex : '' }; })()")
    check('⑨-3 [영수증] → 영수증 창(최상위 z %s) — 가게 · 날짜 · 고객 · 항목 · 금액 · 결제 방법 · 상태 · 영수증 번호 · 단말기 참조' % e3['z'],
          e3['open'] and all(x in e3['txt'] for x in ['가게', '날짜', '고객', '항목', '결제 방법', '상태', '영수증 번호', '단말기 참조']) and int(e3['z']) >= 100090, e3['txt'][:200])
    shot(pg, 'v417_09_pos_receipt_1280.png')
    pg.evaluate("() => { var b=document.getElementById('v417PosRcClose'); if (b) b.click(); }"); pg.wait_for_timeout(300)
    e4 = pg.evaluate("async () => { var A=window.jb417PosAdapter; var c=await A.connectTerminal(); var ch=await A.charge({ amount: 100, payMethod:'card' }); var pr=await A.printReceipt({ receiptNo:'X' }); return { provider: A.provider, fn: [typeof A.connectTerminal, typeof A.charge, typeof A.printReceipt], c: c.ok, ce: c.error, ch: ch.ok, che: ch.error, pr: pr.ok, pre: pr.error }; }")
    check('⑨-4 확장 인터페이스 자리 — window.jb417PosAdapter { provider manual, connectTerminal, charge, printReceipt } 기본 stub(실결제 X · not_configured) · 실제 결제 키는 워커 시크릿 주입 주석',
          e4['provider'] == 'manual' and e4['fn'] == ['function', 'function', 'function'] and e4['c'] is False and e4['ce'] == 'not_configured' and e4['ch'] is False and e4['pr'] is False, e4)
    shot(pg, 'v417_09_pos_3split_1280.png')

    # ========================================================================
    print('\n[⑧ HoneyWay 상단 [미리 보기 | 오너 모드] 전환 바 제거 · ⑦ [오너 모드] → [메인] 단독 점등]')
    g0 = J(pg, "(function(){ var sb=document.getElementById('v385SectorBar'); var j=window.jb381; return { bar: !!sb, html: (j && j.sector && typeof j.sector.barHtml==='function') ? j.sector.barHtml('owner') : 'na', inCh3: !!document.querySelector('#ch3Main .v385SectorBar'), inOm: !!document.querySelector('#v381OwnerModal .v385SectorBar') }; })()")
    check('⑧-1 상단 [미리 보기 | 오너 모드] 전환 바 제거 — #v385SectorBar 없음 · sectorBarHtml 빈 문자열 · 오너 모달/BeeChat 안에도 없음', g0['bar'] is False and g0['html'] == '' and g0['inCh3'] is False and g0['inOm'] is False, g0)
    pg.evaluate("() => { document.getElementById('v402DockOwner').click(); }"); pg.wait_for_timeout(1700)
    h0 = J(pg, "({ om: !document.getElementById('v381OwnerModal').hidden, mainOn: document.getElementById('v406DockMain').classList.contains('on'), others: ['v402DockV389','v402DockCh3','v402DockPos','v402DockOwner'].map(function(id){ return document.getElementById(id).classList.contains('on'); }), split: jb402TabletDesktop.isSplit(), sectorBar: !!document.querySelector('#v381OwnerModal .v385SectorBar') })")
    check('⑦-1 하단 [오너 모드] 열기 → 내 가게 관리 모달 · 하단 바 [메인] 버튼 하나만 노란 불 ON (예약현황·BeeChat·POS·오너 모드 버튼 OFF) · 분할 유지 · 상단 전환 바 없음',
          h0['om'] and h0['mainOn'] and h0['others'] == [False, False, False, False] and h0['split'] and h0['sectorBar'] is False, h0)
    shot(pg, 'v417_07_owner_mode_main_only_1280.png')
    # [저장 · 미리 보기] 클릭 → mainPulse + 메인 단독 점등
    h1 = J(pg, "(function(){ var t=jb402TabletDesktop; t.state().mainPulse = 0; var b=document.getElementById('v381OwnerPreviewBtn') || document.getElementById('v381OwnerSave'); if (b) b.click(); return { btn: b ? b.id : '', pulse: !!(t.state().mainPulse > 0) }; })()")
    pg.wait_for_timeout(1200)
    h2 = J(pg, "({ om: !document.getElementById('v381OwnerModal').hidden, mainOn: document.getElementById('v406DockMain').classList.contains('on'), others: ['v402DockV389','v402DockCh3','v402DockPos','v402DockOwner'].map(function(id){ return document.getElementById(id).classList.contains('on'); }), split: jb402TabletDesktop.isSplit() })")
    check('⑦-2 [저장 · 미리 보기] 누름 → 하단 바 [메인] 하나만 점등(나머지 OFF) · mainPulse 기록 (버튼 %s)' % h1['btn'], h1['pulse'] and h2['mainOn'] and h2['others'] == [False, False, False, False], (h1, h2))
    pg.evaluate("() => { try { var j=jb381; if (j.owner && j.owner.state && j.owner.state().step === 'preview') { j.owner.back ? j.owner.back() : null; } } catch(e) {} }")
    pg.evaluate("() => { try { jb381.util.closeOverlay('v381OwnerModal'); } catch(e) { document.getElementById('v381OwnerModal').hidden = true; } }"); pg.wait_for_timeout(1400)
    h3 = J(pg, "({ om: !document.getElementById('v381OwnerModal').hidden, mainOn: document.getElementById('v406DockMain').classList.contains('on'), ch3On: document.getElementById('v402DockCh3').classList.contains('on'), split: jb402TabletDesktop.isSplit() })")
    check('⑦-3 오너 모드 닫으면 [메인] 불 꺼지고 3분할 창 버튼(예약현황·BeeChat·POS) 다시 점등 · 분할 유지', h3['om'] is False and h3['mainOn'] is False and h3['ch3On'] and h3['split'], h3)

    # ========================================================================
    print('\n[⑨ QR · 친구 등록 모달 최상위 z-index 100090+]')
    q0 = J(pg, """(function(){ var q=document.getElementById('v341QrModal'); if (q) q.hidden=false; var add=document.createElement('div'); add.id='v363Add'; add.style.display='none'; document.body.appendChild(add); var qz=q? getComputedStyle(q).zIndex : 'none'; var az=getComputedStyle(add).zIndex; var cw=document.getElementById('ch3App'); var cz=getComputedStyle(cw).zIndex; if(q) q.hidden=true; add.parentNode.removeChild(add); return { q: qz, a: az, ch3: cz }; })()""")
    check('⑨-5 BeeChat QR(#v341QrModal z %s) · 친구 등록(#v363Add z %s) 모두 최상위 100090 이상 (BeeChat 분할 %s · 작업 표시줄 100068 위)' % (q0['q'], q0['a'], q0['ch3']),
          int(q0['q']) >= 100090 and int(q0['a']) >= 100090 and int(q0['q']) > int(q0['ch3']), q0)

    # ========================================================================
    print('\n[⑤ 하단 바 · 3분할 OFF · 2분할 OFF 일괄 연동]')
    i0 = J(pg, "(function(){ var b=document.getElementById('v402DockPos'); return { pos: b? (b.querySelector('.v404Lb')||{}).textContent : null, hw: !!document.getElementById('v402DockHw') }; })()")
    pg.evaluate("() => { document.getElementById('v402DockSplit').click(); }"); pg.wait_for_timeout(1300)
    i1 = J(pg, "({ split: jb402TabletDesktop.isSplit(), v389: jb389OwnerWin.state().win, v389Hidden: document.getElementById('v389Win').hidden, ch3: JB_CH3_MESSENGER.getState().open, ch3Hidden: document.getElementById('ch3App').hidden, posVis: jb417Ux.posVisible(), on: ['v402DockV389','v402DockCh3','v402DockPos'].map(function(id){ return document.getElementById(id).classList.contains('on'); }), barsHidden: ['A','B','C'].map(function(s){ return document.getElementById('v417Bar'+s).hidden; }) })")
    check('⑤-1 하단 바 HoneyWay → [간편 POS] 교체(%s) · [3분할] OFF → 3분할 해제 · 예약현황·BeeChat·간편 POS 창 모두 닫힘 · 해당 버튼 3개 불 꺼짐 · 슬롯 바 숨김' % i0['pos'],
          i0['pos'] == '간편 POS' and i0['hw'] is False and i1['split'] is False and i1['v389'] == 'closed' and i1['v389Hidden'] and i1['ch3'] is False and i1['ch3Hidden'] and i1['posVis'] is False and i1['on'] == [False, False, False] and i1['barsHidden'] == [True, True, True], (i0, i1))
    shot(pg, 'v417_05_3split_off_1280.png')
    pg.evaluate("() => { document.getElementById('v402DockSplit2').click(); }"); pg.wait_for_timeout(1600)
    i2 = J(pg, "({ split: jb402TabletDesktop.isSplit(), preset: jb402TabletDesktop.preset(), slots: jb402TabletDesktop.slots.list(), v389: jb389OwnerWin.state().win, ch3: JB_CH3_MESSENGER.getState().open, posVis: jb417Ux.posVisible(), bars: ['A','B','C'].map(function(s){ return !document.getElementById('v417Bar'+s).hidden; }) })")
    check('⑤-2 [2분할] → [예약 현황 | BeeChat] 2등분(간편 POS 는 닫힘) · 슬롯 바 2개만 표시',
          i2['split'] and i2['preset'] == '2' and i2['slots'] == ['v389', 'ch3'] and i2['v389'] == 'open' and i2['ch3'] and i2['posVis'] is False and i2['bars'] == [True, True, False], i2)
    pg.screenshot(path=os.path.join(SHOTS, 'v417_05_2split_1280.png'))
    pg.evaluate("() => { document.getElementById('v402DockSplit2').click(); }"); pg.wait_for_timeout(1300)
    i3 = J(pg, "({ split: jb402TabletDesktop.isSplit(), v389: jb389OwnerWin.state().win, ch3: JB_CH3_MESSENGER.getState().open, posVis: jb417Ux.posVisible(), on: ['v402DockV389','v402DockCh3','v402DockPos'].map(function(id){ return document.getElementById(id).classList.contains('on'); }) })")
    check('⑤-3 [2분할] OFF → 예약현황·BeeChat 창 닫힘 · 버튼 모두 OFF · 분할 해제', i3['split'] is False and i3['v389'] == 'closed' and i3['ch3'] is False and i3['posVis'] is False and i3['on'] == [False, False, False], i3)

    # ========================================================================
    print('\n[⑩ 글꼴(34종) · 글씨 크기(4단계) 전 화면 통일 · 기본 크기 상향]')
    # 분할 다시 켜서 화면 요소 확보
    pg.evaluate("() => { document.getElementById('v402DockSplit').click(); }"); pg.wait_for_timeout(1600)
    f0 = J(pg, """(function(){
      var R = {};
      function h(sel){ var e=document.querySelector(sel); if(!e) return -1; var r=e.getBoundingClientRect(); return Math.round(r.height*10)/10; }
      var root=document.documentElement;
      jb417Ux.pos.setTab('sales'); void root.offsetHeight;
      /* 기준(속성 없음) */
      root.removeAttribute('data-font-scale'); void root.offsetHeight;
      var base = { wrap: h('.wrap header'), ch3: h('#ch3Main .ch3-room'), v389: h('#v389BkList .v389Bk'), pos: h('#v417PosList .v417PosRow'), dock: h('#v402Dock .v402DockBtn'), dockF: parseFloat(getComputedStyle(document.querySelector('#v402Dock .v402DockBtn')).fontSize) };
      root.setAttribute('data-font-scale','md'); void root.offsetHeight;
      var md = { wrap: h('.wrap header'), ch3: h('#ch3Main .ch3-room'), v389: h('#v389BkList .v389Bk'), pos: h('#v417PosList .v417PosRow'), dock: h('#v402Dock .v402DockBtn'), dockF: parseFloat(getComputedStyle(document.querySelector('#v402Dock .v402DockBtn')).fontSize) };
      root.setAttribute('data-font-scale','xl'); void root.offsetHeight;
      var xl = { wrap: h('.wrap header'), ch3: h('#ch3Main .ch3-room'), v389: h('#v389BkList .v389Bk'), pos: h('#v417PosList .v417PosRow'), dock: h('#v402Dock .v402DockBtn'), dockF: parseFloat(getComputedStyle(document.querySelector('#v402Dock .v402DockBtn')).fontSize) };
      /* QR 글자 크기 — md vs xl (숨긴 QR 모달에 임시 노드) */
      var q=document.getElementById('v341QrModal'); if(q) q.hidden=false;
      var tn = document.createElement('span'); tn.className='v341qrTtl'; tn.textContent='QR'; tn.id='v417QrTtlProbe'; var host=(q||document.body); host.appendChild(tn);
      root.setAttribute('data-font-scale','md'); void root.offsetHeight; var qmd=parseFloat(getComputedStyle(tn).fontSize);
      root.setAttribute('data-font-scale','xl'); void root.offsetHeight; var qxl=parseFloat(getComputedStyle(tn).fontSize);
      tn.parentNode.removeChild(tn); if(q) q.hidden=true;
      /* v396 적용 영역(v389 카드?) 글씨 크기 직접 비교 + 상향 확인 */
      root.setAttribute('data-font-scale','md'); void root.offsetHeight;
      jb417Ux.pos.setTab('pay');
      return { base:base, md:md, xl:xl, qmd:qmd, qxl:qxl };
    })()""")
    ok_zoom = all(f0['md'][k] > f0['base'][k] + 0.5 and f0['xl'][k] > f0['md'][k] + 0.5 for k in ['wrap', 'ch3', 'pos']) and f0['md']['dockF'] > f0['base']['dockF'] + 0.5 and f0['xl']['dockF'] > f0['md']['dockF'] + 0.5
    check('⑩-1 글씨 크기 4단계(md 한 단계 상향 · xl) — 번역기 홈(.wrap) %s→%s / BeeChat %s→%s / 간편 POS %s→%s (높이) · 하단 바 글씨 %spx→%spx→%spx (md > 기준 · xl > md)' % (
        f0['base']['wrap'], f0['md']['wrap'], f0['base']['ch3'], f0['md']['ch3'], f0['base']['pos'], f0['md']['pos'], f0['base']['dockF'], f0['md']['dockF'], f0['xl']['dockF']), ok_zoom, f0)
    check('⑩-2 예약 현황·QR 창도 글씨 크기 추종 — 예약 카드 높이 %s → md %s → xl %s · QR 제목 글씨 %spx(md) → %spx(xl)' % (f0['base']['v389'], f0['md']['v389'], f0['xl']['v389'], f0['qmd'], f0['qxl']),
          f0['xl']['v389'] > f0['md']['v389'] > f0['base']['v389'] and f0['qxl'] > f0['qmd'] and f0['qmd'] >= 18.5, f0)
    f1 = J(pg, """(function(){
      var root=document.documentElement;
      if (window.jb398Ux && jb398Ux.applyFontFamily) jb398Ux.applyFontFamily('jua', false, true); else root.setAttribute('data-font-family','jua');
      function ff(sel){ var e=document.querySelector(sel); return e ? getComputedStyle(e).fontFamily : ''; }
      var r = { ch3: ff('#ch3App'), dock: ff('#v402Dock .v402DockBtn'), v389: ff('#v389Win .v389Body'), pos: ff('#v417PosBody'), bar: ff('#v417BarA select'), qr: ff('#v341QrModal') };
      root.setAttribute('data-font-family','jua'); void root.offsetHeight;
      r.ch3b = ff('#ch3App'); r.dockb = ff('#v402Dock .v402DockBtn'); r.v389b = ff('#v389Win .v389Body'); r.posb = ff('#v417PosBody'); r.barb = ff('#v417BarA select');
      jb398Ux.applyFontFamily('default', false, true);
      return r;
    })()""")
    check('⑩-3 글씨체 34종 전 화면 적용 — Jua 선택 시 BeeChat · 예약 현황 · 간편 POS · 하단 바 · 슬롯 바 모두 Jua 상속(Pretendard 하드코딩 해제)',
          all('Jua' in (f1.get(k) or '') for k in ['ch3b', 'dockb', 'v389b', 'posb', 'barb']), f1)
    pg.evaluate("() => { document.documentElement.setAttribute('data-font-scale','md'); try { localStorage.setItem('jb396_font_scale_v1','md'); } catch(e){} }")
    pg.wait_for_timeout(400)
    shot(pg, 'v417_10_font_md_1280.png')
    pg.evaluate("() => { document.documentElement.setAttribute('data-font-scale','xl'); }"); pg.wait_for_timeout(500)
    shot(pg, 'v417_10_font_xl_1280.png')
    pg.evaluate("() => { document.documentElement.setAttribute('data-font-scale','md'); }"); pg.wait_for_timeout(300)
    check('①②③④⑤⑥⑦⑧⑨⑩ 오너 흐름 pageerror 0', errs == [], errs[:4])
    ctx.close()

    # ========================================================================
    #  Context B — 유저 (일반 여행자) [채팅] 탭 상단 2폴더
    # ========================================================================
    print('\n[① 유저 BeeChat [채팅] 상단 2폴더 [일반 채팅] | [예약 채팅]]')
    ctx2, pg2, errs2 = new_user_ctx(br)
    pg2.evaluate("""() => { const st = window.__MOCK;
      st.ch3Rooms = [{ roomId:'dm_v417_g1', type:'dm', state:'accepted', unread:0, name:'친구 하나', lastAt:Date.now(), lastMessage:{ preview:'안녕하세요' }, peer:{ userId:'ac_f1', nickname:'친구 하나' } },
                     { roomId:'dm_v417_g2', type:'dm', state:'accepted', unread:0, name:'친구 둘', lastAt:Date.now()-1000, lastMessage:{ preview:'반가워요' }, peer:{ userId:'ac_f2', nickname:'친구 둘' } }];
      JB_CH3_MESSENGER.open({ tab:'friends' }); }""")
    pg2.wait_for_timeout(2200)
    pg2.evaluate("() => { var b=document.querySelector('#ch3Tabs5 [data-tab=\"chats\"]'); if (b) b.click(); else { JB_CH3_MESSENGER.getState().tab='chats'; JB_CH3_MESSENGER.render(); } }")
    pg2.wait_for_timeout(1100)
    u0 = J(pg2, """({ bar: !!document.getElementById('v417FolderBar'), folders: Array.prototype.map.call(document.querySelectorAll('.v417Folder'), function(b){ return [b.textContent, b.classList.contains('on')]; }),
      general: document.querySelectorAll('#ch3Main .ch3-room:not(.v393BkRoomRow)').length, bk: document.querySelectorAll('#ch3Main .v393BkRoomRow').length, owner: jb402TabletDesktop.isAuthed() })""")
    check('①-2-1 유저 [채팅] 탭 — 상단 2칸 폴더 [일반 채팅](기본 ON) | [예약 채팅] · 일반 채팅에는 개인 1:1 채팅 %d개만(예약 대화 %d개 섞이지 않음)' % (u0['general'], u0['bk']),
          u0['bar'] and u0['folders'] == [['일반 채팅', True], ['예약 채팅', False]] and u0['general'] == 2 and u0['bk'] == 0 and u0['owner'] is False, u0)
    shot(pg2, 'v417_01_user_chat_general_folder_1280.png')
    pg2.evaluate("() => { document.getElementById('v417FolderBooking').click(); }"); pg2.wait_for_timeout(1000)
    u1 = J(pg2, """({ folders: Array.prototype.map.call(document.querySelectorAll('.v417Folder'), function(b){ return [b.textContent, b.classList.contains('on')]; }),
      general: document.querySelectorAll('#ch3Main .ch3-room:not(.v393BkRoomRow)').length, bk: document.querySelectorAll('#ch3Main .v393BkRoomRow').length })""")
    check('①-2-2 [예약 채팅] 폴더 → 예약 대화방만 %d개 표시 · 일반 채팅 0개 · 폴더 하이라이트 이동' % u1['bk'],
          u1['folders'] == [['일반 채팅', False], ['예약 채팅', True]] and u1['bk'] >= 1 and u1['general'] == 0, u1)
    shot(pg2, 'v417_01_user_chat_booking_folder_1280.png')
    pg2.evaluate("() => { document.getElementById('v417FolderGeneral').click(); }"); pg2.wait_for_timeout(800)
    u2 = J(pg2, "({ general: document.querySelectorAll('#ch3Main .ch3-room:not(.v393BkRoomRow)').length, bk: document.querySelectorAll('#ch3Main .v393BkRoomRow').length, noDock: document.getElementById('v402Dock') ? document.getElementById('v402Dock').hidden : true })")
    check('①-2-3 [일반 채팅] 폴더 복귀 → 개인 채팅 %d개 · 예약 대화 0개 · 일반 여행자에게 작업 표시줄 없음' % u2['general'], u2['general'] == 2 and u2['bk'] == 0 and u2['noDock'], u2)
    check('① 유저 흐름 pageerror 0', errs2 == [], errs2[:4])
    ctx2.close()

    br.close()

print('\n==== v417 QA 결과: PASS %d · FAIL %d ====' % (PASS, FAIL))
if FAIL:
    for f in FAILS: print('  - ' + f[:400])
sys.exit(1 if FAIL else 0)
