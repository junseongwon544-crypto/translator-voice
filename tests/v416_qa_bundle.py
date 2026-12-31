#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v416 (1.0.217 / versionCode 419) QA — 안정화 전용 패치 6건
  ⓪ 정적 — 버전 1.0.217/416 · 미러 SHA-256 · esprima ES5 · 공지 v416 7개 국어(14장) · 표식 · links/privacy diff 0 · index.html 크기 유지
  ① 다중 날짜 월 넘김 — 12/31 → (자동 월 넘김) 1/1 → 1/2 드래그: 편집칸·시간표 템플릿 유지 → [영업일로 적용] PUT 1건(dates[] 3일) 저장 ·
     31일 청크(40일 = PUT 2건: 31+9) · 429 rate_limited → 실제 오류 배너·실패 날짜 유지 · [저장 · 미리 보기] 429 실제 오류 배너
  ② BeeChat 하단 탭 배지 분리 — [가게] 탭 배지 = 예약방·가게 문의 미읽음 합계(서버 unreadOwner 포함 · 목록 .ch3-unread 합계와 일치) ·
     [채팅] 탭 배지 = 개인 1:1 미읽음만 · renderWinIfChanged 시그니처에 msgUnseen 포함
  ③ [가게] 탭 방 클릭 — 최소화(min) 대화창 즉시 복원 · 항상 최상위(z 100066)
  ④ 오너 모드 OFF — BeeChat·포스 분할 즉시 닫힘 · 하단 5칸 도크(.btools) · HoneyWay 탭 복귀 · 다시 열면 HoneyWay 첫 화면
  ⑤ 취소 승인 · 취소 거절 · 완료 — 1탭 즉시 POST 없이 2단계 확인창
  ⑥ 지점 버튼 숫자 배지 — 버튼 오른쪽 위 모서리에 반쯤 물린 원형 빨간 배지(흰 테두리 1.5px · 다크모드)
Run:  python3 tests/v416_qa_bundle.py
"""
import hashlib, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
ALERTS = os.path.join(ROOT, 'modules', 'alerts')
SHOTS = '/workspace/work/v416-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = '173713ed5b2644a4dbff55d50a67708eb1fdc6eb'   # v415 (main) — v416 출발점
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
print('\n[⓪ 정적 — 버전 1.0.217/416 · 미러 SHA · esprima ES5 · 공지 v416 7개 국어 · 6건 표식 · links/privacy 무변경]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
v397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
v381 = rd(os.path.join(ROOT, 'modules/v381-booking.js'))
v389 = rd(os.path.join(ROOT, 'modules/v389-owner-window.js'))
v400 = rd(os.path.join(ROOT, 'modules/v400-owner-pip.js'))
v402 = rd(os.path.join(ROOT, 'modules/v402-tablet-desktop.js'))
v406 = rd(os.path.join(ROOT, 'modules/v406-ux.js'))
v410 = rd(os.path.join(ROOT, 'modules/v410-ai.js'))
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
check('⓪-2 modules/*.js 전수 esprima ES5 문법 OK (%d개)' % len(mod_files), not bad_es, bad_es[:3])
bad_inline = []
for i, b in enumerate(re.findall(r'<script(?![^>]*\bsrc=)(?![^>]*type="text/plain")[^>]*>(.*?)</script>', html, re.S)):
    try: esprima.parseScript(b)
    except Exception as e: bad_inline.append('%d:%s' % (i, str(e)[:80]))
check('⓪-3 index.html 인라인 스크립트 esprima ES5 OK', not bad_inline, bad_inline[:3])

check('⓪-4 build.gradle.kts versionCode 419 · versionName "1.0.219"',
      re.search(r'versionCode\s*=\s*419\b', gradle) is not None and 'versionName = "1.0.219"' in gradle)
check('⓪-5 index.html 1.0.217 — 푸터 2곳 · V265_VERSION 217/417 · ver 폴백 216 · 1.0.215 0회 · 크기 v415 그대로 4,289,843 B (%d B)' % idx_bytes,
      html.count('June bee Version 1.0.219') == 2 and "var V265_VERSION = '1.0.' + '219', V265_VERSION_CODE = 419;" in html
      and "if(!ver) ver = '1.0.' + '219';" in html and '1.0.215' not in html and idx_bytes == 4289843 and idx_bytes <= 4300000)
check('⓪-6 v160 1.0.217 (7) · v349 1.0.217 (7) · v342 1.0.217/416 · v397 fallback 1.0.217',
      v160.count('June bee Version 1.0.219') == 7 and v349.count('June bee Version 1.0.219') == 7
      and "var VERSION = '1.0.219', VERSION_CODE = 419;" in v342 and "return '1.0.219'; }" in v397)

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
check('⓪-7 notices.js 최상단 v417 공지 7개 국어 · 이모지 0 · 비한국어 한글 0 · 바로 아래 v416 카드 · 코어 %d장 · ≤ 120,000 B (%d B)' % (core_n['ko'], len(notices.encode())),
      ok_n and all(x == 13 for x in core_n.values()) and len(notices.encode()) <= 120000, (det_n[:6], core_n))
check('⓪-8 v417 공지 핵심 항목 (한국어) — BeeChat 하나 · 간편 POS · 켜고 끄거나 · 20분 마감 알림 · 메인 버튼 하나만 · 미리 보기 · 34가지 글씨체 · 7개 국어',
      all(x in nb_ko for x in ['BeeChat 하나', '간편 POS', '켜고 끄거나', '20분 마감 알림', '메인 버튼 하나만', '미리 보기', '34가지 글씨체', '7개 국어']))

check('⓪-9 v381 정적 표식 — putSchedule 일괄(batch · array dates) · _tpl416 · ownerCalShift/ownerLoadCal/ownerCalDayPick 템플릿 유지 · ownerSaveSchedule apiErrText · apiErrText 노출',
      all(x in v381 for x in ["Object.prototype.toString.call(date) === '[object Array]'", 'batch: list.length', 'O._tpl416', 'if (O.date && !O._tpl416) O.slots',
                              'O.date = O.calMonth;', 'if (!m) { var aeS = apiErrText(r, \'\');', 'putSchedule: putSchedule, apiErrText: apiErrText', 'note: ownerSetNote']))
check('⓪-10 v406 정적 표식 — tplSlots416 · errText416 · noteErr416 · 31일 청크(ci += 31) · multiErr · resetMulti _tpl416 · isOwnerPos ownerModeOff416 · 가게 탭 배지 재부착(없을 때만 sync) · 지점 칩 배지 CSS(position:absolute top:-8px right:-8px)',
      all(x in v406 for x in ['function tplSlots416', 'function errText416', 'function noteErr416', 'ci += 31', 'S.multi.err', 'ownerModeOff416()',
                              "if (owner && !el('v415ShopTabBadge')) { try { var w9 = W389(); if (w9 && w9.badges && w9.badges.sync) w9.badges.sync(); } catch (eSB9) { } }",
                              '#v389ShopChips .v396ShopChip{position:relative !important;overflow:visible !important}',
                              'top:-8px !important;right:-8px !important', 'border:1.5px solid #FFFFFF !important', 'html[data-theme="dark"] #v389ShopChips .v396ShopChip .v396ShopChipBadge']))
check('⓪-11 v389 정적 표식 — bookingChatUnread 서버 unreadOwner 합산 · shopRenderedUnread · ch3PersonalUnread(br_ 제외) · syncChatTabBadge v396 정리 · sigNow msgUnseen · paintDualBadge 무한 반복 방지(data-v389-dual) · 확인창 5종(cancel_approve/cancel_reject/complete) · [가게] 탭 방 클릭 p4.openChat',
      all(x in v389 for x in ['var srv = Number(b.unread || b.unreadCount || 0) || 0;', 'function shopRenderedUnread', 'function ch3PersonalUnread', "rid.indexOf('br_') === 0",
                              'v396ChatBkBadge', 'W.msgUnseen, W.msgLast]); } catch (e) { return \'\'; }', 'var known = { accept: 1, reject: 1, complete: 1, cancel_approve: 1, cancel_reject: 1 };',
                              "e.getAttribute('data-v389-dual') !== h", 'confirmAction(caid, \'cancel_approve\'', 'confirmAction(crid, \'cancel_reject\'', 'confirmAction(cid, \'complete\'', '이 예약의 취소를 승인할까요?', '방문 완료로 표시할까요?', "p4.openChat(rid)"])
      and "if (act === 'cancelApprove') { ev.preventDefault(); ev.stopPropagation(); doAction(" not in v389)
check('⓪-12 v400·v402·v410 정적 표식 (v417 회귀 갱신) — 분리 창 폐지(openHoney false · jb417OpenBookingRoom) · 3분할 슬롯 [v389·ch3·pos] · 간편 POS 도크 · closeOwnerUi 가 BeeChat 닫고 autoreserve 탭 복귀',
      all(x in v400 for x in ["openHoney: function () { return false; }", 'jb417OpenBookingRoom', "hw: { state: 'closed'"])
      and all(x in v402 for x in ["slots3: ['v389', 'ch3', 'pos']", 'function layoutSlots417', 'function mainOnly417', 'id="v402DockPos"']) and 'id="v402DockHw"' not in v402
      and all(x in v410 for x in ["stCh.tab = 'autoreserve'", "window.jbCloseMessenger()", 'var ux = window.jb406Ux; if (ux && ux.tick) ux.tick();']))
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
assert _OLD_PUT in MOCK_JS, 'mock PUT patch target missing'
MOCK_JS = MOCK_JS.replace(_OLD_PUT, _NEW_PUT)

def shot(pg, name):
    try: pg.screenshot(path=os.path.join(SHOTS, name))
    except Exception: pass

DATE_FIX_V416_1231 = """(function(){ try {
  var OD = Date; var OFF = 86400000;
  function D(){ if (!(this instanceof D)) return new OD(OD.now() - OFF).toString(); if (arguments.length === 0) return new OD(OD.now() - OFF); return new (Function.prototype.bind.apply(OD, [null].concat(Array.prototype.slice.call(arguments))))(); }
  D.now = function(){ return OD.now() - OFF; }; D.parse = OD.parse; D.UTC = OD.UTC; D.prototype = OD.prototype; window.Date = D;
} catch(e){} })();"""
def new_owner_ctx(br, w=1280, h=800, date_fix=False):
    ctx = br.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul', color_scheme='light')
    if date_fix: ctx.add_init_script(DATE_FIX_V416_1231)
    ctx.add_init_script(H['BRIDGE']); ctx.add_init_script(H['INIT_JS'])
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS); pg.evaluate(H['MOCK2_JS'])
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(H['SEED_FN'], {'owner': True}); pg.evaluate(H['SEED2_JS'], {'owner': True})
    pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pg.wait_for_timeout(3000)
    pg.evaluate("() => { jb410OwnerMode.setOn(true); }"); pg.wait_for_timeout(3000)
    return ctx, pg, errs

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  Context A — 1280×800 오너 3분할: ② 배지 · ③ 방 클릭 복원 · ⑤ 확인창 · ⑥ 지점 배지 · ④ 오너 모드 OFF
    # ========================================================================
    print('\n[② BeeChat 하단 탭 배지 분리 — [가게] = 예약방 미읽음 합계(서버 unreadOwner 포함) · [채팅] = 개인 1:1 미읽음만]')
    ctx, pg, errs = new_owner_ctx(br)
    st0 = J(pg, "({ split: jb402TabletDesktop.isSplit(), preset: jb402TabletDesktop.preset(), chat: (function(){ var e=document.getElementById('v400ChatWin'); return !!(e && !e.hidden); })(), ch3: JB_CH3_MESSENGER.getState().open })")
    check('②-0 오너 모드 ON → 3분할 · BeeChat 열림 · 대화방 창은 아직 닫힘(깨끗한 출발)', st0['split'] and st0['preset'] == '3' and st0['ch3'] and not st0['chat'], st0)

    # 서버 unreadOwner(앱을 다시 열었을 때 남아 있는 미읽음) 시드 — br_t3 · br_hold12 각 1
    # (하네스 기본 개인 DM 미읽음 2 를 먼저 비워 [가게]/[채팅] 을 깨끗한 출발점으로)
    r0 = J(pg, """(async () => { const st = window.__MOCK;
      st.ch3Rooms = [];
      JB_CH3_MESSENGER.open({ tab:'friends' });
      st.bookings['bk_t3'].unread = 1; st.bookings['bk_t3'].unreadCount = 1;
      st.bookings['bk_hold12'].unread = 1; st.bookings['bk_hold12'].unreadCount = 1;
      const W = jb389OwnerWin.state(); W.msgUnseen = {}; W.msgLast = {};
      jb389OwnerWin.pollNow(); return { ok: true }; })()""")
    pg.wait_for_timeout(2600)
    pg.evaluate("() => { var b=document.querySelector('#ch3Tabs5 [data-v406-tab=\"shop\"]'); if (b) b.click(); }"); pg.wait_for_timeout(900)
    b0 = J(pg, """({ shopBadge: (function(){ var t=document.getElementById('v415ShopTabBadge'); return t && !t.hidden ? t.textContent : ''; })(),
      chats: (function(){ var t=document.querySelector('#ch3Tabs5 [data-tab=\"chats\"] .ch3-badge'); return t && !t.hidden ? t.textContent : ''; })(),
      rows: Array.prototype.slice.call(document.querySelectorAll('#v406ShopList .ch3-room')).map(function(r){ var u=r.querySelector('.ch3-unread'); return [r.getAttribute('data-v393-bkroom'), u ? u.textContent : '']; }),
      unseen: jb389OwnerWin.badges.unseen(), shopUnread: jb389OwnerWin.badges.shopUnread(),
      msgUnseenLen: Object.keys(jb389OwnerWin.state().msgUnseen || {}).length })""")
    rendered_sum = sum(int(x[1]) for x in b0['rows'] if x[1].isdigit())
    unread_rows = sorted([x[0] for x in b0['rows'] if x[1]])
    check('②-1 앱을 다시 열어 W.msgUnseen 이 비어 있어도(서버 unreadOwner 2곳×1) [가게] 탭 배지 "%s" = 목록 .ch3-unread 합계 %d · [채팅] 탭 배지 "%s"(개인 미읽음 0)' % (b0['shopBadge'], rendered_sum, b0['chats']),
          b0['msgUnseenLen'] == 0 and b0['shopUnread'] == 2 and b0['shopBadge'] == '2' and rendered_sum == 2 and unread_rows == ['br_hold12', 'br_t3'] and b0['chats'] == '', b0)
    shot(pg, 'v416_02_shop_badge_server_unread_1280.png')

    # 개인 1:1 채팅 미읽음 1 도착 → [채팅] 1 · [가게] 2 (완전 분리)
    pg.evaluate("""() => { const st = window.__MOCK;
      st.ch3Rooms = [{ roomId:'dm_v416_1', type:'dm', state:'accepted', unread:1, name:'친구 손님', lastAt:Date.now(), lastMessage:{ preview:'안녕하세요' }, peer:{ userId:'ac_friend1', nickname:'친구 손님' } }];
      JB_CH3_MESSENGER.open({ tab:'friends' }); }""")
    pg.wait_for_timeout(2200)
    pg.evaluate("() => { var b=document.querySelector('#ch3Tabs5 [data-v406-tab=\"shop\"]'); if (b) b.click(); }"); pg.wait_for_timeout(900)
    b1 = J(pg, """({ shopBadge: (function(){ var t=document.getElementById('v415ShopTabBadge'); return t && !t.hidden ? t.textContent : ''; })(),
      chats: (function(){ var t=document.querySelector('#ch3Tabs5 [data-tab=\"chats\"] .ch3-badge'); return t && !t.hidden ? t.textContent : ''; })(),
      rooms: (JB_CH3_MESSENGER.getState().rooms || []).length })""")
    check('②-2 개인 1:1 미읽음 1 도착 → [채팅] 탭 배지 "%s" · [가게] 탭 배지 "%s"(예약 미읽음은 채팅 탭에 안 섞임)' % (b1['chats'], b1['shopBadge']),
          b1['rooms'] == 1 and b1['chats'] == '1' and b1['shopBadge'] == '2', b1)

    # 예약방 새 메시지 도착(live) → [가게] 배지 갱신(서버 1 + 새 메시지 1 = 2) · [채팅] 그대로
    pg.evaluate("""() => { const st = window.__MOCK;
      var r = st.broom['br_hold12']; r.seq = (r.seq || 0) + 1; r.messages.push({ id:'bm_v416_m1', seq:r.seq, at:Date.now(), role:'user', type:'text', text:'주차 가능한가요?' });
      jb389OwnerWin.pollNow(); }""")
    pg.wait_for_timeout(1800)
    b2 = J(pg, """({ shopBadge: (function(){ var t=document.getElementById('v415ShopTabBadge'); return t && !t.hidden ? t.textContent : ''; })(),
      chats: (function(){ var t=document.querySelector('#ch3Tabs5 [data-tab=\"chats\"] .ch3-badge'); return t && !t.hidden ? t.textContent : ''; })(),
      unseen: jb389OwnerWin.badges.unseen(), shopUnread: jb389OwnerWin.badges.shopUnread(),
      rendered: Array.prototype.slice.call(document.querySelectorAll('#v406ShopList .ch3-room .ch3-unread')).map(function(u){ return u.textContent; }) })""")
    check('②-3 예약방 새 메시지 → [가게] 배지 "%s" = 목록 합계 %s · [채팅] 배지 "%s" 그대로(개인 1)' % (b2['shopBadge'], b2['rendered'], b2['chats']),
          b2['shopBadge'] == '2' and sum(int(x) for x in b2['rendered'] if x.isdigit()) == 2 and b2['unseen'] >= 1 and b2['chats'] == '1', b2)
    shot(pg, 'v416_02_shop_vs_chats_badge_1280.png')

    # 다시 '앱 재시작' 상태: msgUnseen 비움 + 서버 unreadOwner 2곳 → [가게] 2 유지
    pg.evaluate("""() => { const st = window.__MOCK;
      st.bookings['bk_t3'].unread = 1; st.bookings['bk_hold12'].unread = 1;
      const W = jb389OwnerWin.state(); W.msgUnseen = {}; W.msgLast = {};
      jb389OwnerWin.pollNow(); }""")
    pg.wait_for_timeout(1800)
    b3 = J(pg, """({ shopBadge: (function(){ var t=document.getElementById('v415ShopTabBadge'); return t && !t.hidden ? t.textContent : ''; })(),
      chats: (function(){ var t=document.querySelector('#ch3Tabs5 [data-tab=\"chats\"] .ch3-badge'); return t && !t.hidden ? t.textContent : ''; })(),
      unseen: jb389OwnerWin.badges.unseen(), shopUnread: jb389OwnerWin.badges.shopUnread() })""")
    check('②-4 (앱 재시작 시나리오) msgUnseen 0 + 서버 unreadOwner 2 → [가게] 배지 "%s"(이전 v415 는 숨김) · [채팅] "%s"' % (b3['shopBadge'], b3['chats']),
          b3['unseen'] == 0 and b3['shopUnread'] == 2 and b3['shopBadge'] == '2' and b3['chats'] == '1', b3)

    # ========================================================================
    print('\n[③ [가게] 탭 방 클릭 → v417 BeeChat 칸 안에서 바로 예약 대화 (별도 플로팅 창 없음) · [←] 목록 복귀]')
    pg.evaluate("() => { var b=document.querySelector('#v406ShopList .ch3-room[data-v393-bkroom=\"br_t3\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(1600)
    c0 = J(pg, """(function(){ var rm=document.getElementById('v381RoomModal'); var rc=rm?rm.getBoundingClientRect():null; var cc=document.getElementById('ch3App').getBoundingClientRect();
      return { hosted: jb417Ux.roomHosted(), roomId: (jb381.room.state()||{}).roomId||'', hidden: rm?rm.hidden:null, back: !!document.getElementById('v417RoomBack'),
        chatWin: !!document.getElementById('v400ChatWin'), hwWin: !!document.getElementById('v400HwWin'), split: jb402TabletDesktop.isSplit(),
        inPane: !!(rc && Math.abs(rc.left-cc.left)<=2 && Math.abs(rc.top-cc.top)<=2 && Math.abs(rc.width-cc.width)<=4), title: (document.getElementById('v393RoomTitle')||{}).textContent||'' }; })()""")
    check('③-1 [가게] 탭 br_t3 방 클릭 → BeeChat 칸 안에서 예약 대화방 열림(호스팅 · 칸과 같은 자리) · 별도 플로팅 창(#v400ChatWin) 없음 · [←] 뒤로 버튼 · 분할 유지',
          c0['hosted'] and c0['roomId'] == 'br_t3' and c0['hidden'] is False and c0['back'] and c0['chatWin'] is False and c0['hwWin'] is False and c0['split'] and c0['inPane'], c0)
    shot(pg, 'v416_03_room_hosted_in_beechat_1280.png')
    pg.evaluate("() => { var b=document.getElementById('v417RoomBack'); if (b) b.click(); }"); pg.wait_for_timeout(900)
    c1 = J(pg, "({ hosted: jb417Ux.roomHosted(), roomHidden: document.getElementById('v381RoomModal').hidden, shopList: !!document.getElementById('v406ShopList'), split: jb402TabletDesktop.isSplit() })")
    check('③-2 [←] 뒤로 → 대화방 닫힘 · BeeChat [가게] 목록 복귀 · 호스팅 해제 · 분할 유지', c1['hosted'] is False and c1['roomHidden'] is True and c1['shopList'] and c1['split'], c1)
    pg.evaluate("() => { var b=document.querySelector('#v406ShopList .ch3-room[data-v393-bkroom=\"br_hold12\"]'); if (b) b.click(); }"); pg.wait_for_timeout(1600)
    c2 = J(pg, """(function(){ var rm=document.getElementById('v381RoomModal'); var rc=rm?rm.getBoundingClientRect():null; var cc=document.getElementById('ch3App').getBoundingClientRect();
      return { hosted: jb417Ux.roomHosted(), roomId: (jb381.room.state()||{}).roomId||'', hidden: rm?rm.hidden:null, split: jb402TabletDesktop.isSplit(),
        inPane: !!(rc && Math.abs(rc.left-cc.left)<=2 && Math.abs(rc.top-cc.top)<=2 && Math.abs(rc.width-cc.width)<=4), back: !!document.getElementById('v417RoomBack') }; })()""")
    check('③-3 다른 방(br_hold12) 클릭 → 같은 BeeChat 칸 안에서 대화방 전환 · 뒤로 버튼 유지 · 분할 유지',
          c2['hosted'] and c2['roomId'] == 'br_hold12' and c2['hidden'] is False and c2['back'] and c2['split'] and c2['inPane'], c2)
    shot(pg, 'v416_03_room_switch_1280.png')
    pg.evaluate("() => { var b=document.getElementById('v417RoomBack'); if (b) b.click(); }"); pg.wait_for_timeout(800)

    # ========================================================================
    print('\n[⑤ 취소 승인 · 취소 거절 · 완료 — 1탭 즉시 POST 없이 2단계 확인창]')
    pg.evaluate("""() => { const st = window.__MOCK; const now = Date.now();
      function pd(n){ var d=new Date(); d.setDate(d.getDate()+n); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); }
      var base = Object.assign({}, st.bookings['bk_t3']);
      var c1 = Object.assign({}, base, { bookingId:'bk_cr1', bookingNo:'JB-CR1', status:'cancel_requested', date:pd(0), time:'17:00', partySize:2, roomId:'br_cr1', userCard:{name:'취소손님'} });
      var c2 = Object.assign({}, base, { bookingId:'bk_cr2', bookingNo:'JB-CR2', status:'cancel_requested', date:pd(0), time:'18:00', partySize:2, roomId:'br_cr2', userCard:{name:'취소둘'} });
      var c3 = Object.assign({}, base, { bookingId:'bk_done1', bookingNo:'JB-DONE1', status:'approved', date:pd(0), time:'19:00', partySize:2, roomId:'br_done1', userCard:{name:'완료손님'} });
      st.bookings['bk_cr1'] = c1; st.bookings['bk_cr2'] = c2; st.bookings['bk_done1'] = c3;
      st.order.unshift('bk_cr1'); st.order.unshift('bk_cr2'); st.order.unshift('bk_done1');
      st.reqs.length = 0;
      jb389OwnerWin.pollNow(); }""")
    pg.wait_for_timeout(1800)
    pg.evaluate("() => { try { jb389OwnerWin.state().dateSel = (function(){ var d=new Date(); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); })(); } catch(e){} try { jb389OwnerWin.refreshBookings(); } catch(e){} }")
    pg.wait_for_timeout(1200)

    # --- 취소 승인 ---
    pg.evaluate("() => { var b=document.querySelector('#v389BkList .v389Bk[data-v389-bk=\"bk_cr1\"] [data-v389=\"cancelApprove\"]'); if (b) b.click(); }"); pg.wait_for_timeout(500)
    d0 = J(pg, """({ modal: !document.getElementById('v389Confirm').hidden, title: (document.getElementById('v389CfTtl')||{}).textContent||'', ok: (document.getElementById('v389CfOk')||{}).textContent||'',
      note: (document.querySelector('#v389Confirm .v389CfNote')||{}).textContent||'', posts: (window.__MOCK.reqs||[]).filter(function(x){ return x.m==='POST' && /\\/action$/.test(x.p); }).length,
      z: getComputedStyle(document.getElementById('v389Confirm')).zIndex })""")
    check('⑤-1 [취소 승인] 1탭 → 확인창 "이 예약의 취소를 승인할까요?" · [취소] [취소 승인하기] · 아직 POST 0건 · 확인창 최상위(z %s)' % d0['z'],
          d0['modal'] and d0['title'] == '이 예약의 취소를 승인할까요?' and d0['ok'] == '취소 승인하기' and '취소' in d0['note'] and d0['posts'] == 0 and int(d0['z']) >= 100069, d0)
    shot(pg, 'v416_05_confirm_cancel_approve_1280.png')
    pg.evaluate("() => { var b=document.getElementById('v389CfCancel'); if (b) b.click(); }"); pg.wait_for_timeout(400)
    d1 = J(pg, """({ modal: !document.getElementById('v389Confirm').hidden, posts: (window.__MOCK.reqs||[]).filter(function(x){ return x.m==='POST' && /\\/action$/.test(x.p); }).length, status: window.__MOCK.bookings['bk_cr1'].status })""")
    check('⑤-2 확인창 [취소] → 아무 변화 없음(닫힘 · POST 0건 · 상태 cancel_requested 유지)', d1['modal'] is False and d1['posts'] == 0 and d1['status'] == 'cancel_requested', d1)
    pg.evaluate("() => { var b=document.querySelector('#v389BkList .v389Bk[data-v389-bk=\"bk_cr1\"] [data-v389=\"cancelApprove\"]'); if (b) b.click(); }"); pg.wait_for_timeout(400)
    pg.evaluate("() => { var b=document.getElementById('v389CfOk'); if (b) b.click(); }"); pg.wait_for_timeout(1200)
    d2 = J(pg, """({ modal: !document.getElementById('v389Confirm').hidden, posts: (window.__MOCK.reqs||[]).filter(function(x){ return x.m==='POST' && /\\/action$/.test(x.p); }).map(function(x){ return x.body.action; }) })""")
    check('⑤-3 [취소 승인] → 확인창 [취소 승인하기] → 그때만 POST /bookings/bk_cr1/action {action:"cancel_approve"} 1건', d2['modal'] is False and d2['posts'] == ['cancel_approve'], d2)

    # --- 취소 거절 ---
    pg.evaluate("() => { window.__MOCK.reqs.length = 0; var b=document.querySelector('#v389BkList .v389Bk[data-v389-bk=\"bk_cr2\"] [data-v389=\"cancelReject\"]'); if (b) b.click(); }"); pg.wait_for_timeout(500)
    e0 = J(pg, """({ modal: !document.getElementById('v389Confirm').hidden, title: (document.getElementById('v389CfTtl')||{}).textContent||'', ok: (document.getElementById('v389CfOk')||{}).textContent||'',
      posts: (window.__MOCK.reqs||[]).filter(function(x){ return x.m==='POST' && /\\/action$/.test(x.p); }).length, msg: !!document.getElementById('v389CfMsg') })""")
    check('⑤-4 [취소 거절] 1탭 → 확인창 "취소 요청을 거절할까요?" · [거절하기] · 아직 POST 0건 (사유 입력칸 없음)', e0['modal'] and e0['title'] == '취소 요청을 거절할까요?' and e0['ok'] == '거절하기' and e0['posts'] == 0 and e0['msg'] is False, e0)
    pg.evaluate("() => { var b=document.getElementById('v389CfOk'); if (b) b.click(); }"); pg.wait_for_timeout(1200)
    e1 = J(pg, """({ modal: !document.getElementById('v389Confirm').hidden, posts: (window.__MOCK.reqs||[]).filter(function(x){ return x.m==='POST' && /\\/action$/.test(x.p); }).map(function(x){ return x.body.action; }) })""")
    check('⑤-5 [취소 거절] 확인창 [거절하기] → POST action "cancel_reject" 1건', e1['modal'] is False and e1['posts'] == ['cancel_reject'], e1)

    # --- 완료 ---
    pg.evaluate("() => { window.__MOCK.reqs.length = 0; var b=document.querySelector('#v389BkList .v389Bk[data-v389-bk=\"bk_done1\"] [data-v389=\"complete\"]'); if (b) b.click(); }"); pg.wait_for_timeout(500)
    f0 = J(pg, """({ modal: !document.getElementById('v389Confirm').hidden, title: (document.getElementById('v389CfTtl')||{}).textContent||'', ok: (document.getElementById('v389CfOk')||{}).textContent||'',
      posts: (window.__MOCK.reqs||[]).filter(function(x){ return x.m==='POST' && /\\/action$/.test(x.p); }).length })""")
    check('⑤-6 [완료] 1탭 → 확인창 "방문 완료로 표시할까요?" · [완료 처리하기] · 아직 POST 0건', f0['modal'] and f0['title'] == '방문 완료로 표시할까요?' and f0['ok'] == '완료 처리하기' and f0['posts'] == 0, f0)
    pg.evaluate("() => { var b=document.getElementById('v389CfCancel'); if (b) b.click(); }"); pg.wait_for_timeout(300)
    pg.evaluate("() => { var b=document.querySelector('#v389BkList .v389Bk[data-v389-bk=\"bk_done1\"] [data-v389=\"complete\"]'); if (b) b.click(); }"); pg.wait_for_timeout(400)
    pg.evaluate("() => { var b=document.getElementById('v389CfOk'); if (b) b.click(); }"); pg.wait_for_timeout(1200)
    f1 = J(pg, """({ modal: !document.getElementById('v389Confirm').hidden, posts: (window.__MOCK.reqs||[]).filter(function(x){ return x.m==='POST' && /\\/action$/.test(x.p); }).map(function(x){ return x.body.action; }) })""")
    check('⑤-7 [완료] 확인창 [완료 처리하기] → POST action "complete" 1건 (취소 후엔 0건)', f1['modal'] is False and f1['posts'] == ['complete'], f1)

    # ========================================================================
    print('\n[⑥ 지점 버튼(1번 가게 · 2번 가게 …) 숫자 배지 — 오른쪽 위 모서리에 반쯤 물린 원형 빨간 배지]')
    pg.evaluate("() => { var b=document.querySelector('#v389ShopChips [data-id=\"shp_my\"]'); if (b && !b.classList.contains('on')) b.click(); }"); pg.wait_for_timeout(900)
    pg.evaluate("() => { var b=document.querySelector('#v389ShopChips [data-id=\"\"]'); if (b) b.click(); }"); pg.wait_for_timeout(1000)
    g0 = J(pg, """(function(){
      var chips = Array.prototype.slice.call(document.querySelectorAll('#v389ShopChips .v396ShopChip'));
      var out = [];
      for (var i = 0; i < chips.length; i++) {
        var c = chips[i]; var bd = c.querySelector('.v396ShopChipBadge'); if (!bd) continue;
        var cr = c.getBoundingClientRect(), br = bd.getBoundingClientRect(), cs = getComputedStyle(c), bs = getComputedStyle(bd);
        var rng = document.createRange(); var tn = null;
        for (var k = 0; k < c.childNodes.length; k++) if (c.childNodes[k].nodeType === 3 && String(c.childNodes[k].textContent || '').trim()) { tn = c.childNodes[k]; break; }
        var tr = null; if (tn) { rng.selectNodeContents(tn); tr = rng.getBoundingClientRect(); }
        out.push({ id: c.getAttribute('data-id'), txt: bd.textContent, pos: cs.position, ov: cs.overflow,
          bPos: bs.position, top: bs.top, right: bs.right, z: bs.zIndex, radius: bs.borderTopLeftRadius, bw: bs.borderTopWidth, bc: bs.borderTopColor, bg: bs.backgroundColor, fw: bs.fontWeight,
          cr: { l: cr.left, t: cr.top, r: cr.right, b: cr.bottom, w: cr.width, h: cr.height }, br: { l: br.left, t: br.top, r: br.right, b: br.bottom, w: br.width, h: br.height, cx: br.left + br.width / 2, cy: br.top + br.height / 2 },
          tr: tr ? { l: tr.left, r: tr.right, t: tr.top, b: tr.bottom } : null, gap: getComputedStyle(c.parentNode).gap });
      }
      return out; })()""")
    chip1 = [x for x in g0 if x['id'] == 'shp_my']
    chip1 = chip1[0] if chip1 else None
    ok_geo = False
    if chip1:
        cr = chip1['cr']; bdr = chip1['br']; tr = chip1['tr']
        ok_geo = (bdr['t'] < cr['t'] and bdr['b'] > cr['t'] and bdr['t'] < cr['t'] + cr['h'] / 2) and bdr['r'] > cr['r'] and bdr['cx'] > cr['l'] + cr['w'] / 2 \
                 and (tr is None or (tr['r'] - bdr['l']) <= 2.5)
    check('⑥-1 지점 칩 — position relative · overflow visible · 배지 position absolute top -8px right -8px z 2 · 원형(999px) 빨강(rgb(217, 45, 32)) 흰 테두리(CSS 1.5px · DPR1 계산 %s) · 칩 간 gap %s' % (chip1['bw'] if chip1 else '-', g0[0]['gap'] if g0 else ''),
          chip1 and chip1['pos'] == 'relative' and chip1['ov'] == 'visible' and chip1['bPos'] == 'absolute' and chip1['top'] == '-8px' and chip1['right'] == '-8px' and chip1['z'] == '2'
          and chip1['radius'] == '999px' and chip1['bw'] in ('1.5px', '1px') and chip1['bc'] == 'rgb(255, 255, 255)' and chip1['bg'] == 'rgb(217, 45, 32)' and chip1['fw'] in ('900', '700') and chip1['gap'] in ('10px',), chip1)
    check('⑥-2 배지가 버튼 오른쪽 위 모서리에 반쯤 물림 — 배지 윗변 %s < 버튼 윗변 %s < 배지 아랫변 %s · 배지 오른변 %s > 버튼 오른변 %s · 라벨 글자와 겹치지 않음' % (
        chip1['br']['t'] if chip1 else '-', chip1['cr']['t'] if chip1 else '-', chip1['br']['b'] if chip1 else '-', chip1['br']['r'] if chip1 else '-', chip1['cr']['r'] if chip1 else '-'), ok_geo, chip1)
    # 다크모드 테두리
    pg.evaluate("() => { document.documentElement.setAttribute('data-theme', 'dark'); }"); pg.wait_for_timeout(300)
    gd = J(pg, """(function(){ var b=document.querySelector('#v389ShopChips .v396ShopChip .v396ShopChipBadge'); var bs=b?getComputedStyle(b):null; return { bc: bs?bs.borderTopColor:'', bg: bs?bs.backgroundColor:'' }; })()""")
    check('⑥-3 다크모드 — 배지 테두리 #16191F · 빨강 #EF4444 (대비 유지)', gd['bc'] == 'rgb(22, 25, 31)' and gd['bg'] == 'rgb(239, 68, 68)', gd)
    pg.evaluate("() => { document.documentElement.setAttribute('data-theme', 'light'); }"); pg.wait_for_timeout(300)
    shot(pg, 'v416_06_branch_chip_badge_1280.png')
    check('②③⑤⑥ 흐름 pageerror 0', errs == [], errs[:4])

    # ========================================================================
    print('\n[④ 오너 모드 OFF — BeeChat·포스 분할 즉시 닫힘 · 하단 5칸 도크 · HoneyWay 탭 복귀 · 다시 열면 HoneyWay 첫 화면]')
    pg.evaluate("() => { jb410OwnerMode.setOn(false); }"); pg.wait_for_timeout(1600)
    h0 = J(pg, """({ on: jb410OwnerMode.isOn(), ls: localStorage.getItem('jb410_owner_mode_on'), rootOff: document.documentElement.classList.contains('v410OwnerOff'),
      split: jb402TabletDesktop.isSplit(), ch3Hidden: document.getElementById('ch3App').hidden, ch3Open: JB_CH3_MESSENGER.getState().open,
      dockVisible: jb402TabletDesktop.isDockVisible(), dockHidden: document.getElementById('v402Dock').hidden,
      hw: (function(){ var e=document.getElementById('v400HwWin'); return e ? !e.hidden : null; })(), chat: (function(){ var e=document.getElementById('v400ChatWin'); return e ? !e.hidden : null; })(),
      v389: (function(){ var e=document.getElementById('v389Win'); return e ? !e.hidden : null; })(), om: (function(){ var e=document.getElementById('v381OwnerModal'); return e ? !e.hidden : null; })(),
      tab: JB_CH3_MESSENGER.getState().tab, view: JB_CH3_MESSENGER.getState().view,
      btools: (function(){ var b=document.getElementById('bottomToolsBar'); if (!b) return null; var cs=getComputedStyle(b), r=b.getBoundingClientRect(); return { display: cs.display, hidden: b.hidden, h: Math.round(r.height), w: Math.round(r.width), vis: r.height > 0 && cs.display !== 'none' && cs.visibility !== 'hidden' && !b.classList.contains('hide') }; })(),
      ownerPos: (function(){ try { return jb406Ux.state && true; } catch(e) { return null; } })() })""")
    check('④-1 [오너 모드] OFF 즉시 — BeeChat 닫힘(hidden · open false) · 3분할 해제 · 작업 표시줄 숨김 · HoneyWay/대화방/예약현황/오너 모달 모두 닫힘 · html.v410OwnerOff',
          h0['on'] is False and h0['ls'] == '0' and h0['rootOff'] and h0['split'] is False and h0['ch3Hidden'] and h0['ch3Open'] is False
          and h0['dockVisible'] is False and h0['dockHidden'] and h0['hw'] in (False, None) and h0['chat'] in (False, None) and h0['v389'] is False and h0['om'] is False, h0)
    check('④-2 유저 모드 복귀 — 하단 5칸 도크(#bottomToolsBar .btools) 화면에 보임(%s×%s) · BeeChat 기본 탭 = HoneyWay(autoreserve · %s)' % (
        h0['btools']['w'] if h0['btools'] else '-', h0['btools']['h'] if h0['btools'] else '-', h0['tab']),
        h0['btools'] and h0['btools']['vis'] and h0['btools']['w'] > 200 and h0['tab'] == 'autoreserve', h0)
    shot(pg, 'v416_04_owner_off_user_mode_1280.png')
    pg.evaluate("() => { JB_CH3_MESSENGER.open({}); }"); pg.wait_for_timeout(2000)
    h1 = J(pg, """({ tabs: Array.prototype.slice.call(document.querySelectorAll('#ch3Tabs5 .ch3-tab')).map(function(t){ var cs=getComputedStyle(t); return { k: t.getAttribute('data-tab'), lab: (t.querySelector('.ch3-tablab')||{}).textContent||'', vis: cs.display !== 'none' && !!t.getClientRects().length, on: t.classList.contains('on') }; }),
      hasShop: !!document.querySelector('#ch3Tabs5 .v406TabShop'), hasShopBadge: !!document.getElementById('v415ShopTabBadge'),
      tab: JB_CH3_MESSENGER.getState().tab, view: JB_CH3_MESSENGER.getState().view,
      hwTabVisible: (function(){ var a=document.querySelector('#ch3Tabs5 .ch3-tabAuto'); if (!a) return false; var cs=getComputedStyle(a); return cs.display !== 'none' && !!a.getClientRects().length; })(),
      hwHome: !!(document.querySelector('#v381OwnerModal:not([hidden])') == null) && (document.getElementById('ch3Main') ? document.getElementById('ch3Main').innerText.slice(0, 160) : '') })""")
    vis_tabs = [t['k'] for t in h1['tabs'] if t['vis']]
    check('④-3 다시 연 BeeChat — [가게] 탭 없음 · HoneyWay 탭 보임(%s) · 하단 탭 %s · 기본 탭 %s' % (h1['hwTabVisible'], vis_tabs, h1['tab']),
          h1['hasShop'] is False and h1['hasShopBadge'] is False and h1['hwTabVisible'] is True and h1['tab'] == 'autoreserve' and h1['view'] == 'tabs'
          and 'autoreserve' in vis_tabs and 'friends' in vis_tabs and 'chats' in vis_tabs, h1)
    shot(pg, 'v416_04_user_mode_beechat_honeyway_1280.png')
    check('④ 흐름 pageerror 0', errs == [], errs[:4])
    ctx.close()

    # ========================================================================
    #  Context B — ① 다중 날짜 월 넘김 · 31일 청크 · 429 실제 오류
    # ========================================================================
    print('\n[① 다중 날짜 시간표 — 12/31 → 1/1(자동 월 넘김) → 1/2 드래그 · 템플릿 유지 · dates[] 일괄 PUT 1건 · 429 오류 표면화]')
    ctx, pg, errs = new_owner_ctx(br, date_fix=True)
    # 12월 31일만 시간표가 있게 정리 (v410 시드의 1월 1~7일 슬롯 제거) · 템플릿 = 10:00·19:00 두 개
    pg.evaluate("""() => { const st = window.__MOCK;
      for (var k in st.sched) { if (String(k).indexOf('shp_my|sec_my|') === 0) delete st.sched[k]; }
      st.sched['shp_my|sec_my|2026-12-31'] = { shopId:'shp_my', sectionId:'sec_my', date:'2026-12-31', slots:[{ time:'10:00', capacity:5, reserved:0, open:true }, { time:'19:00', capacity:5, reserved:0, open:true }] };
      st.schedPutRate = false; st.reqs.length = 0; }""")
    pg.evaluate("() => { jb381.owner.open('shp_my'); }"); pg.wait_for_timeout(1500)
    pg.evaluate("() => { var b=document.querySelector('[data-v381-act=\"ownerTab\"][data-tab=\"schedule\"]'); if (b) b.click(); }"); pg.wait_for_timeout(1800)
    a0 = J(pg, """({ date: jb381.owner.state().date, calMonth: jb381.owner.state().calMonth, slots: (jb381.owner.state().slots || []).length, rows: document.querySelectorAll('#v381OwnerSlots .v381SlotRow').length,
      hasBtnOpen: !!document.getElementById('v406OpenSelBtn'), hasBtnOff: !!document.getElementById('v406OffSelBtn') })""")
    check('①-0 오너 시간표 탭 — 12월 달력 · 12/31 자동 선택 · 템플릿 2줄(10:00 · 19:00) · [영업일 다중 선택] 버튼', a0['date'] == '2026-12-31' and a0['calMonth'] == '2026-12-01' and a0['slots'] == 2 and a0['rows'] == 2 and a0['hasBtnOpen'] and a0['hasBtnOff'], a0)

    def cell(ds, scroll=True):
        if scroll:
            pg.evaluate("(ds) => { var e=document.querySelector('#v381OwnerCal .v381CalDay[data-day=\"'+ds+'\"]'); if(e && e.scrollIntoView) e.scrollIntoView({block:'center'}); }", ds)
            pg.wait_for_timeout(250)
        r = pg.evaluate("(ds) => { var e=document.querySelector('#v381OwnerCal .v381CalDay[data-day=\"'+ds+'\"]'); if(!e) return null; var r=e.getBoundingClientRect(); return JSON.stringify({ x:r.left+r.width/2, y:r.top+r.height/2, cls:e.className }); }", ds)
        return json.loads(r) if r else None

    pg.evaluate("() => { document.getElementById('v406OpenSelBtn').click(); }"); pg.wait_for_timeout(500)
    c31 = cell('2026-12-31'); c_jan1 = cell('2027-01-01', scroll=False)
    check('①-1 [영업일 다중 선택] → 12월 달력에 다음 달 회색칸 1/1 · 1/2 이어 붙음(v408)', c31 and c_jan1 and 'v408AdjDay' in (c_jan1['cls'] or ''), (c31, c_jan1))
    pg.mouse.move(c31['x'], c31['y']); pg.mouse.down()
    pg.mouse.move(c31['x'] + 10, c31['y'], steps=2)
    pg.mouse.move(c_jan1['x'], c_jan1['y'], steps=6)
    pg.wait_for_timeout(650)   # 280ms 가드 후 자동 월 넘김(ownerCalShift) → 2027년 1월 달력
    a1 = J(pg, """({ calMonth: jb381.owner.state().calMonth, date: jb381.owner.state().date, slots: (jb381.owner.state().slots || []).length, tpl: (jb381.owner.state()._tpl416 || []).length,
      rows: document.querySelectorAll('#v381OwnerSlots .v381SlotRow').length, txt: (document.querySelector('#v381OwnerSlots') || { textContent: '' }).textContent.replace(/\\s+/g,' ').trim().slice(0, 60),
      times: Array.prototype.map.call(document.querySelectorAll('#v381OwnerSlots .v381SlotRow .v381SlotTime'), function(i){ return i.value; }) })""")
    check('①-2 12/31→1/1 드래그로 달이 2027년 1월로 넘어가도 편집칸 유지 — calMonth %s · date %s · 편집칸 %d줄(%s) · 템플릿 보존(_tpl416 %d)' % (
        a1['calMonth'], a1['date'], a1['rows'], ','.join(a1['times']), a1['tpl']),
        a1['calMonth'] == '2027-01-01' and a1['rows'] == 2 and a1['times'] == ['10:00', '19:00'] and a1['tpl'] == 2 and a1['slots'] == 2, a1)
    shot(pg, 'v416_01_after_month_turn_1280.png')
    # 달이 넘어간 뒤에도 손가락을 떼지 않고 한 칸 오른쪽으로 — pivot 좌표 기준으로 1/2 까지 이어서 선택
    cw = (c_jan1['x'] - c31['x'])
    pg.mouse.move(c_jan1['x'] + cw, c_jan1['y'], steps=4); pg.wait_for_timeout(350)
    pg.mouse.move(c_jan1['x'] + cw + 1, c_jan1['y']); pg.wait_for_timeout(350)   # paint 스로틀(55ms) 밖에서 한 번 더 → v408 → v406 선택 동기화
    pg.mouse.up(); pg.wait_for_timeout(800)
    a2 = J(pg, """({ dates: Object.keys(jb406Ux.multi.state().dates).sort(), rows: document.querySelectorAll('#v381OwnerSlots .v381SlotRow').length,
      bar: (document.getElementById('v408MultiBar') || { textContent: '' }).textContent.replace(/\\s+/g,' ').trim().slice(0, 80),
      applyBtn: (document.getElementById('v408ApplyOpen') || { textContent: '' }).textContent })""")
    check('①-3 드래그 끝 — 선택 3일(12/31 · 1/1 · 1/2) · 편집칸 여전히 %d줄 · 다중 선택 바 [영업일로 적용]' % a2['rows'],
          a2['dates'] == ['2026-12-31', '2027-01-01', '2027-01-02'] and a2['rows'] == 2 and a2['applyBtn'] == '영업일로 적용', a2)
    n_req0 = len(J(pg, "(window.__MOCK.reqs || []).filter(function(x){ return x.m === 'PUT'; })"))
    pg.evaluate("() => { var b=document.getElementById('v408ApplyOpen'); if (b) b.click(); }"); pg.wait_for_timeout(1800)
    a3 = J(pg, """(function(){ var puts = (window.__MOCK.reqs || []).filter(function(x){ return x.m === 'PUT' && x.p === '/owner/schedule'; });
      var last = puts[puts.length - 1] || {}; var b = last.body || {};
      return { total: puts.length, dates: (b.dates || []).map(function(d){ return d.date; }), slotsPer: (b.dates || []).map(function(d){ return (d.slots || []).length; }),
        times: ((b.dates || [])[0] && (b.dates[0].slots || [])).map ? (b.dates[0].slots || []).map(function(s){ return s.time; }) : [],
        jan1: (window.__MOCK.sched['shp_my|sec_my|2027-01-01'] || {}).slots || [], jan2: (window.__MOCK.sched['shp_my|sec_my|2027-01-02'] || {}).slots || [],
        multiMode: jb406Ux.multi.state().mode, datesLeft: Object.keys(jb406Ux.multi.state().dates).length, tpl: jb381.owner.state()._tpl416 || null,
        toast: (document.querySelector('#toast') || document.getElementById('ch3Toast') || { textContent: '' }).textContent || '' }; })()""")
    check('①-4 [영업일로 적용] → PUT /owner/schedule 1건 · dates[] = %s(각 %s개 슬롯 %s) · 1/1·1/2 서버 저장(2·2슬롯) · 선택 초기화 · _tpl416 해제' % (
        a3['dates'], a3['slotsPer'], a3['times']),
        a3['dates'] == ['2026-12-31', '2027-01-01', '2027-01-02'] and a3['slotsPer'] == [2, 2, 2] and a3['times'] == ['10:00', '19:00']
        and len(a3['jan1']) == 2 and len(a3['jan2']) == 2 and a3['multiMode'] == '' and a3['datesLeft'] == 0 and a3['tpl'] is None, a3)
    # 손님 화면(공개 GET /shops/:id/schedule)에서도 1/1 슬롯 조회됨
    cust = pg.evaluate("() => jb381.api.getSchedule('shp_my', 'sec_my', '2027-01-01', '2027-01-02').then(function(r){ return JSON.stringify({ ok: r.ok, days: (r.days || []).map(function(d){ return [d.date, (d.slots || []).length]; }) }); })")
    cust = json.loads(cust)
    check('①-5 손님 시간표 GET — 2027-01-01 · 2027-01-02 모두 슬롯 2개씩 보임(손님 "이 날은 시간 없음" 해소)', cust['ok'] and cust['days'] == [['2027-01-01', 2], ['2027-01-02', 2]], cust)
    shot(pg, 'v416_01_multi_applied_1280.png')

    # --- 31일 청크: 40일 선택 → PUT 2건(31 + 9) ---
    pg.evaluate("""() => { const st = window.__MOCK; st.reqs.length = 0;
      var u = jb406Ux.multi; u.open('open'); var m = u.state(); m.dates = {};
      var d = new Date(2027, 0, 1); for (var i = 0; i < 40; i++) { var ds = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); m.dates[ds] = 1; d.setDate(d.getDate() + 1); }
      jb406Ux.tick(); u.applyOpen(); }""")
    pg.wait_for_timeout(2200)
    a4 = J(pg, """(function(){ var puts = (window.__MOCK.reqs || []).filter(function(x){ return x.m === 'PUT' && x.p === '/owner/schedule'; });
      return { total: puts.length, lens: puts.map(function(x){ return (x.body.dates || []).length; }), saved: Object.keys(window.__MOCK.sched).filter(function(k){ return k.indexOf('shp_my|sec_my|2027-') === 0; }).length, multiMode: jb406Ux.multi.state().mode }; })()""")
    check('①-6 40일 선택 → 워커 dates[] 최대 31일 청크 — PUT %d건(%s) · 2027년 저장 %d일 · 선택 초기화' % (a4['total'], a4['lens'], a4['saved']),
          a4['total'] == 2 and a4['lens'] == [31, 9] and a4['saved'] == 40 and a4['multiMode'] == '', a4)

    # --- 429 rate_limited → 실제 오류 배너 · 실패 날짜 선택 유지 ---
    pg.evaluate("""() => { const st = window.__MOCK; st.schedPutRate = true; st.reqs.length = 0;
      var u = jb406Ux.multi; var m = u.state(); m.mode = 'open'; m.dates = { '2027-02-10': 1, '2027-02-11': 1 };
      jb406Ux.tick(); u.applyOpen(); }""")
    pg.wait_for_timeout(1600)
    a5 = J(pg, """({ note: (document.getElementById('v381OwnerNote') || { textContent: '' }).textContent || '', noteErr: (function(){ var n=document.getElementById('v381OwnerNote'); return !!(n && n.classList.contains('err') && !n.hidden); })(),
      multiErr: jb406Ux.multi.state().err || '', datesLeft: Object.keys(jb406Ux.multi.state().dates).sort(), mode: jb406Ux.multi.state().mode,
      toast: (document.getElementById('v397Toast') || { textContent: '' }).textContent || '',
      saved: !!window.__MOCK.sched['shp_my|sec_my|2027-02-10'], puts: (window.__MOCK.reqs || []).filter(function(x){ return x.m === 'PUT'; }).length })""")
    check('①-7 429 rate_limited — 배너 "%s" · 다중 선택 오류 "%s" · 실패한 두 날짜 선택 유지 · 저장 0건 · 토스트에 실제 이유' % (a5['note'], a5['multiErr']),
          '시간표를 저장하지 못했어요' in a5['note'] and '잠시 후 다시 시도해 주세요' in a5['note'] and a5['noteErr']
          and a5['multiErr'] == '잠시 후 다시 시도해 주세요' and a5['datesLeft'] == ['2027-02-10', '2027-02-11'] and a5['mode'] == 'open'
          and a5['saved'] is False and a5['puts'] == 1 and '잠시 후 다시 시도해 주세요' in a5['toast'], a5)
    shot(pg, 'v416_01_rate_limited_banner_1280.png')
    # 다시 시도(성공) → 선택 초기화
    pg.evaluate("() => { window.__MOCK.schedPutRate = false; var u = jb406Ux.multi; u.applyOpen(); }"); pg.wait_for_timeout(1600)
    a6 = J(pg, """({ mode: jb406Ux.multi.state().mode, err: jb406Ux.multi.state().err || '', f10: (window.__MOCK.sched['shp_my|sec_my|2027-02-10'] || {}).slots ? window.__MOCK.sched['shp_my|sec_my|2027-02-10'].slots.length : 0,
      f11: (window.__MOCK.sched['shp_my|sec_my|2027-02-11'] || {}).slots ? window.__MOCK.sched['shp_my|sec_my|2027-02-11'].slots.length : 0 })""")
    check('①-8 선택이 남아 있어 바로 재시도 성공 — 2/10·2/11 저장(각 %d·%d슬롯) · 오류 문구 지움 · 선택 초기화' % (a6['f10'], a6['f11']), a6['f10'] == 2 and a6['f11'] == 2 and a6['mode'] == '' and a6['err'] == '', a6)

    # --- [저장 · 미리 보기] 429 → 실제 오류 배너 ---
    pg.evaluate("() => { window.__MOCK.schedPutRate = true; var b=document.getElementById('v381OwnerSave'); if (b) b.click(); }"); pg.wait_for_timeout(1500)
    a7 = J(pg, """({ note: (document.getElementById('v381OwnerNote') || { textContent: '' }).textContent || '', err: (function(){ var n=document.getElementById('v381OwnerNote'); return !!(n && n.classList.contains('err') && !n.hidden); })(),
      toast: (document.getElementById('v397Toast') || { textContent: '' }).textContent || '' })""")
    check('①-9 [저장 · 미리 보기] 가 429 로 실패하면 "시간표를 저장하지 못했어요 · 잠시 후 다시 시도해 주세요" 배너 (%s)' % a7['note'],
          '시간표를 저장하지 못했어요' in a7['note'] and '잠시 후 다시 시도해 주세요' in a7['note'] and a7['err'], a7)
    shot(pg, 'v416_01_save_rate_limited_banner_1280.png')
    pg.evaluate("() => { window.__MOCK.schedPutRate = false; }")
    check('① 흐름 pageerror 0', errs == [], errs[:4])
    ctx.close()

    br.close()

print('\n============================================')
print('v416 QA RESULT: PASS %d / FAIL %d' % (PASS, FAIL))
if FAILS:
    print('FAILS:')
    for f in FAILS: print(' - ' + f[:700])
print('============================================')
sys.exit(1 if FAIL else 0)
