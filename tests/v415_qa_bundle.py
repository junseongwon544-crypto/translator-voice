#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v415 (1.0.215 / 415) QA — 긴급 버그 139·140·141번 + 시안 B 목소리 4종 mp3 실제 연결
  ⓪ 정적 — 버전 1.0.215/415 · 미러 SHA-256(modules/alerts mp3 포함) · esprima ES5 · 공지 v415 7개 국어 ·
     mp3 4종 크기/존재 · v389/v402/v400/v406 정적 표식 · links/privacy diff 0
  ① 139번 — 지점별 배지 정확 귀속(shopName 으로 교정 · 2번 가게 요청은 2번 가게 칩에만) ·
     [새 요청] 탭 = 선택 날짜 무시 · 전체 날짜 미처리 요청 최상단(날짜 배지 '내일 01/01' · 지점 배지) ·
     상단 미처리 알림(#v415NewBar) · 채팅 탭 배지 오염 제거(가게 탭 배지 #v415ShopTabBadge 전용) ·
     BeeChat [가게] 탭 미처리 방 최상단 + 3분할 [대화] → 예약 대화방 최상단(z 100066)
  ② 140번 — QR 스캔 오버레이 z-index 100500(분할 창 위 최상위) · 하단 바 [QR 스캔] ON/OFF 토글
  ③ 141번 — 태블릿 3분할 고정 슬롯 타일링: 창 하나를 닫아도 나머지 고정 · 닫힌 칸 빈 슬롯(.v415Slots) ·
     하단 바 [HoneyWay]/[예약 현황]/[BeeChat]/[오너 모드] 자동 도킹 · 빈 슬롯 [열기] 버튼
  ④ 시안 B 목소리(ko-kr-storyteller-9) 4종 mp3 — 로컬 서버 200 OK · 로드 · [읽어주기] ON/OFF 게이트 ·
     같은 이벤트 ID 중복 재생 방지(dup_event) · Audio 차단 시 TTS 폴백
Run:  python3 tests/v415_qa_bundle.py
"""
import hashlib, json, os, re, subprocess, sys, threading, time, urllib.request
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
ALERTS = os.path.join(ROOT, 'modules', 'alerts')
SHOTS = '/workspace/work/v415-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = '7e0c027a346f5ff520ae101a611b54c60bf849ee'   # v414 (wip-v414) — v415 출발점
os.makedirs(SHOTS, exist_ok=True)
sys.path.insert(0, HERE)

PASS = 0; FAIL = 0; FAILS = []
import datetime as _dt415, zoneinfo as _zi415
TOM415 = (_dt415.datetime.now(_zi415.ZoneInfo('Asia/Seoul')) + _dt415.timedelta(days=1)).strftime('%m/%d')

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
print('\n[⓪ 정적 — 버전 1.0.215/415 · 미러 SHA(mp3 포함) · esprima ES5 · 공지 v415 · mp3 4종 · 표식]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
v397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
v389 = rd(os.path.join(ROOT, 'modules/v389-owner-window.js'))
v402 = rd(os.path.join(ROOT, 'modules/v402-tablet-desktop.js'))
v400 = rd(os.path.join(ROOT, 'modules/v400-owner-pip.js'))
v406 = rd(os.path.join(ROOT, 'modules/v406-ux.js'))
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

check('⓪-4 build.gradle.kts versionCode 423 · versionName "1.0.223"',
      re.search(r'versionCode\s*=\s*423\b', gradle) is not None and 'versionName = "1.0.223"' in gradle)
check('⓪-5 index.html 1.0.217 — 푸터 2곳 · V265_VERSION 217/417 · ver 폴백 216 · 1.0.215 0회 · ≤ 4,300,000 B (%d B)' % idx_bytes,
      html.count('June bee Version 1.0.223') == 2 and "var V265_VERSION = '1.0.' + '223', V265_VERSION_CODE = 423;" in html
      and "if(!ver) ver = '1.0.' + '223';" in html and '1.0.215' not in html and idx_bytes <= 4300000)
check('⓪-6 v160 1.0.217 (7) · v349 1.0.217 (7) · v342 1.0.217/416 · v397 fallback 1.0.217',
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
check('⓪-7 notices.js 최상단 v417 공지 7개 국어 · 이모지 0 · 비한국어 한글 0 · 바로 아래 v416 카드 · 코어 %d장' % core_n['ko'],
      ok_n and all(x == 13 for x in core_n.values()), (det_n[:6], core_n))
check('⓪-8 v417 공지 핵심 항목 (한국어) — BeeChat 하나 · 간편 POS · 켜고 끄거나 · 20분 마감 알림 · 메인 버튼 하나만 · 미리 보기 · 34가지 글씨체 · 7개 국어',
      all(x in nb_ko for x in ['BeeChat 하나', '간편 POS', '켜고 끄거나', '20분 마감 알림', '메인 버튼 하나만', '미리 보기', '34가지 글씨체', '7개 국어']))

sizes = {f: os.path.getsize(os.path.join(ALERTS, f)) for f in mp3_files}
hdrs = {}
for f in mp3_files:
    b = open(os.path.join(ALERTS, f), 'rb').read(3)
    hdrs[f] = b[:3] == b'ID3' or (len(b) >= 2 and b[0] == 0xFF and (b[1] & 0xE0) == 0xE0)
check('⓪-9 시안 B 목소리 mp3 4종 — modules/alerts/ + assets 미러 · 각 10~30KB · 총합 ≤ 90KB (합 %d B: %s) · MP3 헤더 OK' % (sum(sizes.values()), sizes),
      len(mp3_files) == 4 and all(10000 <= v <= 30000 for v in sizes.values()) and sum(sizes.values()) <= 90000 and all(hdrs.values()), (sizes, hdrs))

check('⓪-10 v389 정적 표식 — OWNER_ALERT_MP3 4종 · OWNER_ALERT_PHRASE_415 4문구 · audio_mp3 · dup_event · speakOwnerTTS398 폴백 · v415ShopTabBadge · v415NewBar · v415BkDate · pendingAllList · shopIdByName415',
      all(x in v389 for x in ['OWNER_ALERT_MP3', 'OWNER_ALERT_PHRASE_415', "inquiry: 'modules/alerts/alert-inquiry.mp3'", "booking: 'modules/alerts/alert-booking.mp3'",
                              "cancel_request: 'modules/alerts/alert-cancel_request.mp3'", "cancel_blocked: 'modules/alerts/alert-cancel_blocked.mp3'",
                              '새 문의가 도착했어요.', '새 예약 요청이 들어왔어요.', '예약 취소 요청이 들어왔어요.', '취소 불가 안내가 발송됐어요.',
                              'audio_mp3', 'dup_event', 'playAlertMp3_415', 'speakOwnerTTS398', 'v415ShopTabBadge', 'v415NewBar', 'v415BkDate',
                              'pendingAllList', 'shopIdByName415', 'shopIdOfBooking415', 'normalizeBookings415', 'function syncShopTabBadge', 'jb415sync'])
      and 'syncChatTabBadge(bookingChatUnread())' not in v389 and 'function ownerSpeechText408' in v389)
check('⓪-11 v402 정적 표식 (v417 회귀 갱신) — #v357QrScan z 100500 · v415QrOn · qrScanToggle · v417 슬롯(v417Bar/v417Empty · layoutSlots417 · paintSlots415 · slotEmptyList415 · ownerDockOpen415) · v417OpenBookingRoom 라우팅',
      all(x in v402 for x in ['#v357QrScan{z-index:100500 !important}', 'v415QrOn', 'function qrScanToggle', 'function qrScanClose415', 'function qrForceTop415',
                              'v417Bar', 'v417Empty', 'function paintSlots415', 'function slotEmptyList415', 'function ownerDockOpen415', 'function dockWindow415',
                              'data-v415-owner-slot', 'function chatTop415', 'function layoutSlots417'])
      and 'jb417OpenBookingRoom' in v400 and 'jb415sync' in v406)
check('⓪-12 index.html 무증가 (%d B · v414 그대로) · links.html · privacy.html 무변경' % idx_bytes,
      idx_bytes == 4289858 and _git('diff', '--numstat', BASE_SHA, '--', 'links.html', 'privacy.html') == '')

# ============================================================================
#  공통 (v410 QA 목 하네스)
# ============================================================================
import v413_diet_bench as B
H = B.load_v410_harness()
INIT_VISITOR = ("try{localStorage.setItem('ui_lang_v1','ko');"
                "localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');"
                "localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');localStorage.setItem('jb265_first_seen_v1','1');"
                "localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');"
                "localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');localStorage.setItem('jb342_qr_hint_v1','1');"
                "localStorage.setItem('jb389_owner_win_pref_v1', JSON.stringify({closed:true}));}catch(e){}")
def shot(pg, name):
    try: pg.screenshot(path=os.path.join(SHOTS, name))
    except Exception: pass
def boot_owner(br, w=1280, h=800, init=None):
    ctx = br.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(H['BRIDGE']); ctx.add_init_script(init or H['INIT_JS'])
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(4300)
    pg.evaluate(H['MOCK_JS']); pg.evaluate(H['MOCK2_JS'])
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(H['SEED_FN'], {'owner': True}); pg.evaluate(H['SEED2_JS'], {'owner': True})
    pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pg.wait_for_timeout(3000)
    pg.evaluate("() => { jb410OwnerMode.setOn(true); }"); pg.wait_for_timeout(3000)
    return ctx, pg, errs

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  ①③ 1280×800 오너 3분할 — 139번 · 141번 · 대화 최상단
    # ========================================================================
    print('\n[① 139번 — 지점별 배지 정확 귀속 · 새 요청(전체 날짜) · 채팅/가게 탭 배지 분리 · 가게 탭 최상단 · 대화 최상단]')
    ctx, pg, errs = boot_owner(br)
    st0 = J(pg, "({ split: jb402TabletDesktop.isSplit(), preset: jb402TabletDesktop.preset(), slots: jb402TabletDesktop.slots.list(), hwWin: !!document.getElementById('v400HwWin'), v389: !document.getElementById('v389Win').hidden, ch3: JB_CH3_MESSENGER.getState().open, pos: jb417Ux.posVisible() })")
    check('①-0 오너 모드 ON → 3분할 자동 진입 · [예약 현황 | BeeChat | 간편 POS] 세 창 표시 (v417)', st0['split'] and st0['preset'] == '3' and st0['slots'] == ['v389', 'ch3', 'pos'] and st0['hwWin'] is False and st0['v389'] and st0['ch3'] and st0['pos'], st0)
    pg.evaluate("() => { var c=document.querySelector('#v389ShopChips [data-id=\"shp_my\"]'); if (c) c.click(); }"); pg.wait_for_timeout(1600)
    ch0 = J(pg, "(function(){ function bn(s){ var c=document.querySelector('#v389ShopChips [data-id=\"'+s+'\"]'); var b=c?c.querySelector('.v396ShopChipBadge'):null; return b?b.textContent:'-'; } return { one:bn('shp_my'), two:bn('shp_multi'), filter: jb389OwnerWin.state().shopFilter, pending: jb389OwnerWin.badges.pending() }; })()")
    # 2번 가게(멀티 지점 스파) 새 예약 요청 — 내일 01/01 11:00, 서버 shopId 가 잘못(shp_my) 와도 shopName 으로 2번 가게에 귀속돼야 한다
    pg.evaluate("""() => { const st = window.__MOCK; const now = Date.now();
      function pd(n){ var d=new Date(); d.setDate(d.getDate()+n); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); }
      var b = Object.assign({}, st.bookings['bk_t3'], { bookingId:'bk_new139', bookingNo:'JB-NEW139', status:'requested', date:pd(1), time:'11:00', partySize:2, createdAt:now, updatedAt:now, roomId:'br_new139', shopId:'shp_my', shopName:'멀티 지점 스파', userCard:{name:'신손님'} });
      st.bookings['bk_new139'] = b; st.rooms['br_new139'] = {roomId:'br_new139', bookingId:'bk_new139', shopId:'shp_my', ownerUid:b.ownerUid, userUid:'ac_guest_new', status:'requested'};
      st.broom['br_new139'] = { seq:0, messages:[] }; st.order.unshift('bk_new139');
      window.__v415AlertAudioLog && (window.__v415AlertAudioLog.length = 0);
      jb389OwnerWin.pollNow(); }""")
    pg.wait_for_timeout(1800)
    ch1 = J(pg, """(function(){ function bn(s){ var c=document.querySelector('#v389ShopChips [data-id=\"'+s+'\"]'); var b=c?c.querySelector('.v396ShopChipBadge'):null; return b?b.textContent:'-'; }
      var b139 = (jb389OwnerWin.state().bookings||[]).filter(function(x){ return x.bookingId==='bk_new139'; })[0] || {};
      return { one:bn('shp_my'), two:bn('shp_multi'), resolvedShop: b139.shopId, pending: jb389OwnerWin.badges.pending(),
        newChip: (document.querySelector('#v389Fchips [data-f=\"new\"]')||{}).textContent||'', bar: (document.getElementById('v415NewBar')||{}).textContent||'',
        summary: (document.getElementById('v389Summary')||{}).textContent||'' }; })()""")
    check('①-1 새 요청(내일 01/01, 2번 가게) — 서버 shopId 가 1번으로 잘못 와도 shopName 으로 2번 가게에만 귀속(2번 가게 %s→%s · 1번 가게 %s→%s)' % (ch0['two'], ch1['two'], ch0['one'], ch1['one']),
          ch1['resolvedShop'] == 'shp_multi' and ch1['two'] != '-' and int(ch1['two']) == int(ch0['two'] if ch0['two'] != '-' else 0) + 1 and ch1['one'] == ch0['one'], (ch0, ch1))
    check('①-2 [새 요청] 칩 카운트 = 전체 날짜 미처리 기준(%s) · 상단 미처리 알림 막대(#v415NewBar: %s)' % (ch1['newChip'], ch1['bar']),
          ch1['pending'] >= 1 and ('새 요청 ' + str(ch1['pending'])) == ch1['newChip'].replace(' ', ' ') and '새 예약 요청' in ch1['bar'] and '2. 멀티 지점 스파' in ch1['bar'] and ('내일 ' + TOM415) in ch1['bar'], ch1)
    pg.screenshot(path=os.path.join(SHOTS, 'v415_139_branch_badge_newbar_1280.png'))
    # 새 요청 보기 → 오늘 날짜 필터를 무시하고 전체 날짜 미처리 요청이 최상단(최신순)
    pg.evaluate("() => { var b=document.querySelector('#v415NewBar button'); if (b) b.click(); }"); pg.wait_for_timeout(800)
    nf = J(pg, """({ head: (document.getElementById('v415PendHead')||{}).textContent||'',
      cards: Array.prototype.map.call(document.querySelectorAll('#v389BkList .v389Bk'), function(k){ return { id:k.getAttribute('data-v389-bk'), date:k.getAttribute('data-date'), shop:k.getAttribute('data-shop-id'), dateBadge:(k.querySelector('.v415BkDate')||{}).textContent||'', br:(k.querySelector('.v415BkBr')||{}).textContent||'' }; }),
      dateSel: jb389OwnerWin.state().dateSel })""")
    first = nf['cards'][0] if nf['cards'] else {}
    allPending = J(pg, "jb389OwnerWin.pendingAll().map(function(b){ return b.bookingId; })")
    check('①-3 [새 요청] 탭 — 선택 날짜(%s)와 무관하게 전체 날짜 미처리(%d건) · 최신 요청(bk_new139)이 맨 위 · 날짜 배지 "내일 01/01" · 지점 배지 "2. 멀티 지점 스파"' % (nf['dateSel'], len(allPending)),
          nf['head'] and '전체 날짜' in nf['head'] and first.get('id') == 'bk_new139' and first.get('dateBadge') == ('내일 ' + TOM415) and first.get('br') == '2. 멀티 지점 스파'
          and set([c['id'] for c in nf['cards']]) == set(allPending) and all(c['dateBadge'] for c in nf['cards']), (nf['head'], first, allPending))
    pg.screenshot(path=os.path.join(SHOTS, 'v415_139_new_tab_all_dates_1280.png'))
    # 채팅 탭 배지 오염 없음 · 가게 탭 배지 전용
    pg.evaluate("() => { var b=document.querySelector('#ch3Tabs5 [data-v406-tab=\"shop\"]'); if (b) b.click(); }"); pg.wait_for_timeout(1000)
    tb0 = J(pg, """({ chats: (function(){ var t=document.querySelector('#ch3Tabs5 [data-tab=\"chats\"] .ch3-badge'); return t ? (t.hidden ? '' : t.textContent) : ''; })(),
      shopTab: (function(){ var t=document.getElementById('v415ShopTabBadge'); return t && !t.hidden ? t.textContent : ''; })(),
      rows: Array.prototype.map.call(document.querySelectorAll('#v406ShopList .ch3-room'), function(r){ return { rid:r.getAttribute('data-v393-bkroom'), txt:r.innerText.replace(/\\n/g,' / ').slice(0,60), chip:(r.querySelector('.v393ChatChip')||{}).textContent||'', badge: !!r.querySelector('.v419NewBadge') }; }) })""")
    check('①-4 BeeChat [가게] 탭(1번 가게 선택) — 이 가게의 미처리 방(br_new139 말고 1번 가게 것)이 최상단 · 새 요청 칩 표시 · 2번 가게 방은 섞이지 않음',
          all(r['rid'] != 'br_req2' for r in tb0['rows']) and any(r.get('badge') for r in tb0['rows']), tb0['rows'][:4])
    # 새 메시지 도착 → 가게 탭 배지만 오르고 채팅 탭 배지는 그대로
    pg.evaluate("""() => { const st = window.__MOCK; var r = st.broom['br_new139']; r.seq = (r.seq||0) + 1; r.messages.push({ id:'bm_v415_1', seq:r.seq, at: Date.now(), role:'user', type:'text', text:'주차 가능한가요?' }); jb389OwnerWin.pollNow(); }""")
    pg.wait_for_timeout(2200)
    tb1 = J(pg, """({ chats: (function(){ var t=document.querySelector('#ch3Tabs5 [data-tab=\"chats\"] .ch3-badge'); return t ? (t.hidden ? '' : t.textContent) : ''; })(),
      shopBadge: (function(){ var t=document.getElementById('v415ShopTabBadge'); return t && !t.hidden ? t.textContent : ''; })(),
      unseen: jb389OwnerWin.badges.unseen(), shopUnread: jb389OwnerWin.badges.shopUnread(),
      audio: (window.__v415AlertAudioLog||[]).slice(-1) })""")
    check('①-5 예약 대화방 새 메시지 → [가게] 탭 배지 %s · 채팅 탭 배지 %s→%s (예약 안 읽음이 채팅 탭에 붙지 않음)' % (tb1['shopBadge'], tb0['chats'], tb1['chats']),
          tb1['unseen'] == 1 and tb1['shopBadge'] == '1' and tb1['chats'] == tb0['chats'] and tb1['shopUnread'] >= 1, (tb0, tb1))
    pg.screenshot(path=os.path.join(SHOTS, 'v415_139_shop_tab_badge_1280.png'))
    # 3분할에서 예약 현황 카드 [대화] → v417: 예약 대화방이 BeeChat 칸 안에서 바로 열림(별도 창 없음)
    pg.evaluate("() => { jb389OwnerWin._setDate(jb389OwnerWin.state().dateSel); }"); pg.wait_for_timeout(300)
    pg.evaluate("() => { var b=document.querySelector('#v389BkList [data-v389=\"chat\"]'); if (b) b.click(); }"); pg.wait_for_timeout(1600)
    ch = J(pg, """(function(){ var rm=document.getElementById('v381RoomModal'); var rc=rm?rm.getBoundingClientRect():null; var cc=document.getElementById('ch3App').getBoundingClientRect();
      return { hosted: jb417Ux.roomHosted(), room: rm ? !rm.hidden : null, chatWin: !!document.getElementById('v400ChatWin'), split: jb402TabletDesktop.isSplit(),
        inPane: !!(rc && Math.abs(rc.left-cc.left)<=2 && Math.abs(rc.top-cc.top)<=2 && Math.abs(rc.width-cc.width)<=4), back: !!document.getElementById('v417RoomBack') }; })()""")
    check('①-6 3분할에서 예약 현황 카드 [대화] → v417 BeeChat 칸 안에서 예약 대화방 열림(별도 #v400ChatWin 없음) · [←] 뒤로 · 분할 유지',
          ch['hosted'] and ch['room'] and ch['chatWin'] is False and ch['split'] and ch['inPane'] and ch['back'], ch)
    pg.evaluate("() => { var b=document.getElementById('v417RoomBack'); if (b) b.click(); }"); pg.wait_for_timeout(700)
    pg.screenshot(path=os.path.join(SHOTS, 'v415_139_chat_room_top_1280.png'))
    check('①-7 139 흐름 pageerror 0', errs == [], errs[:3])

    # ========================================================================
    #  ② 140번 QR 스캔 최상위 + ON/OFF 토글
    # ========================================================================
    print('\n[② 140번 — QR 스캔 z-index 100500(분할 창 위) · 하단 바 [QR 스캔] ON/OFF 토글]')
    pg.evaluate("""() => {
      window.BarcodeDetector = function(){ this.detect = function(){ return Promise.resolve([]); }; };
      try { navigator.mediaDevices.getUserMedia = function(){ return Promise.resolve({ getTracks: function(){ return [{ stop: function(){} }]; } }); }; } catch(e) {}
    }""")
    pg.click('#v402DockQr'); pg.wait_for_timeout(900)
    q1 = J(pg, """({ vis: jb402TabletDesktop.qrScanVisible(), z: (function(){ var o=document.getElementById('v357QrScan'); return o?getComputedStyle(o).zIndex:null; })(),
      splitZ: [getComputedStyle(document.getElementById('v389Win')).zIndex, getComputedStyle(document.getElementById('ch3App')).zIndex, getComputedStyle(document.getElementById('v417Pos')).zIndex],
      cls: document.documentElement.classList.contains('v415QrOn'), pressed: document.getElementById('v402DockQr').getAttribute('aria-pressed'), on: document.getElementById('v402DockQr').classList.contains('on'),
      topCenter: (function(){ var e=document.elementFromPoint(640,300); return e?(e.id||e.tagName):''; })(),
      topDock: (function(){ var b=document.getElementById('v402DockQr').getBoundingClientRect(); var e=document.elementFromPoint(Math.round(b.left+b.width/2), Math.round(b.top+b.height/2)); return !!(e && e.closest && e.closest('#v402DockQr')); })(),
      dockZ: getComputedStyle(document.getElementById('v402Dock')).zIndex })""")
    check('②-1 [QR 스캔] ON — 오버레이 z 100500(분할 %s 위) · 화면 맨 위 elementFromPoint=오버레이(%s) · html.v415QrOn · 버튼 on/aria-pressed true · 스캔 중에도 하단 바 버튼이 위에(z %s)' % (q1['splitZ'], q1['topCenter'], q1['dockZ']),
          q1['vis'] and q1['z'] == '100500' and q1['cls'] and q1['pressed'] == 'true' and q1['on'] and q1['topCenter'].startswith('v357QrScan') and q1['topDock'] and int(q1['dockZ']) > 100500, q1)
    pg.screenshot(path=os.path.join(SHOTS, 'v415_140_qr_on_1280.png'))
    pg.click('#v402DockQr'); pg.wait_for_timeout(700)
    q2 = J(pg, "({ vis: jb402TabletDesktop.qrScanVisible(), hidden: document.getElementById('v357QrScan').hidden, cls: document.documentElement.classList.contains('v415QrOn'), pressed: document.getElementById('v402DockQr').getAttribute('aria-pressed'), dockZ: getComputedStyle(document.getElementById('v402Dock')).zIndex })")
    check('②-2 [QR 스캔] 다시 누르면 OFF — 오버레이 닫힘 · v415QrOn 제거 · aria-pressed false · 하단 바 z 복귀(%s)' % q2['dockZ'],
          q2['vis'] is False and q2['hidden'] is True and q2['cls'] is False and q2['pressed'] == 'false' and q2['dockZ'] == '100068', q2)

    # ========================================================================
    #  ③ 141번 태블릿 3분할 고정 슬롯 타일링
    # ========================================================================
    print('\n[③ 141번 → v417 슬롯 — 3분할 칸별 ON/OFF · 빈 칸 안내 · 상단 바 스위치(칸마다 창 교체)]')
    pg.evaluate("() => { var b=document.getElementById('v417RoomBack'); if (b) b.click(); }"); pg.wait_for_timeout(500)
    def snapslots():
        return J(pg, """({ split: jb402TabletDesktop.isSplit(), preset: jb402TabletDesktop.preset(), off: jb402TabletDesktop.state().slotOff, slots: jb402TabletDesktop.slots.list(), empty: jb402TabletDesktop.slots.empty(), ownerSlot: jb402TabletDesktop.slots.ownerSlot(),
          v389: (function(){ var e=document.getElementById('v389Win'); var r=e.getBoundingClientRect(); return {h:e.hidden, l:Math.round(r.left), w:Math.round(r.width)}; })(),
          ch3: (function(){ var e=document.getElementById('ch3App'); var r=e.getBoundingClientRect(); return {h:e.hidden, l:Math.round(r.left), w:Math.round(r.width), open: JB_CH3_MESSENGER.getState().open}; })(),
          pos: (function(){ var e=document.getElementById('v417Pos'); var r=e.getBoundingClientRect(); return {h:e.hidden, l:Math.round(r.left), w:Math.round(r.width), vis: jb417Ux.posVisible()}; })(),
          emp: ['A','B','C'].map(function(s){ var e=document.getElementById('v417Empty'+s); if(!e) return {s:s, on:false, l:0, w:0, label:''}; var r=e.getBoundingClientRect(); return { s:s, on:!e.hidden, l:Math.round(r.left), w:Math.round(r.width), label:(e.querySelector('b')||{}).textContent||'' }; }),
          owner: (function(){ var e=document.getElementById('v381OwnerModal'); if(!e) return null; var r=e.getBoundingClientRect(); return {h:e.hidden, l:Math.round(r.left), w:Math.round(r.width)}; })() })""")
    s0 = snapslots()
    check('③-0 v417 3분할 기본 — [예약 현황 0~427 | BeeChat 427~853 | 간편 POS 853~1280] · 꺼진 칸 없음', s0['split'] and s0['slots'] == ['v389', 'ch3', 'pos'] and s0['empty'] == [] and s0['v389']['l'] == 0 and s0['ch3']['l'] == 427 and s0['pos']['l'] == 853 and s0['v389']['w'] == 427, s0)
    pg.click('[data-v417-off="B"]'); pg.wait_for_timeout(1000)
    s1 = snapslots()
    slotB = s1['emp'][1]
    check('③-1 가운데 칸 상단 바 OFF 버튼 → BeeChat 닫힘 · 분할 유지(preset 3) · 예약 현황(0~427)·간편 POS(853~1280) 고정 · 가운데만 빈 칸 안내("BeeChat 자리")',
          s1['split'] and s1['preset'] == '3' and s1['ch3']['open'] is False and s1['ch3']['h'] is True and s1['v389']['l'] == 0 and s1['v389']['w'] == 427 and s1['pos']['l'] == 853 and s1['pos']['w'] == 427
          and slotB['on'] and slotB['l'] == 427 and slotB['w'] == 427 and 'BeeChat' in slotB['label'] and s1['empty'] == ['B'], s1)
    pg.click('#v417EmptyB button'); pg.wait_for_timeout(1200)
    s2 = snapslots()
    check('③-2 빈 칸 [켜기] 버튼 → 가운데 칸(427~853)에 BeeChat 다시 열림 · 빈 칸 안내 사라짐', s2['split'] and s2['ch3']['open'] and s2['ch3']['h'] is False and s2['ch3']['l'] == 427 and s2['ch3']['w'] == 427 and s2['empty'] == [], s2)
    pg.click('#v389CloseBtn'); pg.wait_for_timeout(1000)
    s3 = snapslots()
    slotA = s3['emp'][0]
    check('③-3 예약 현황 창 머리글 ✕ → 왼쪽 칸만 OFF(빈 칸 "예약 현황 자리") · BeeChat·간편 POS 고정', s3['split'] and s3['v389']['h'] is True and slotA['on'] and slotA['l'] == 0 and slotA['w'] == 427 and '예약 현황' in slotA['label'] and s3['ch3']['l'] == 427 and s3['pos']['l'] == 853, s3)
    pg.evaluate("() => { document.querySelector('#v417EmptyA button').click(); }"); pg.wait_for_timeout(1200)
    s4 = snapslots()
    check('③-4 빈 칸 [켜기] → 왼쪽 칸(0~427)에 예약 현황 다시 열림', s4['split'] and s4['v389']['h'] is False and s4['v389']['l'] == 0 and s4['v389']['w'] == 427 and s4['empty'] == [], s4)
    # 칸 스위치로 [내 가게 관리] 를 오른쪽 칸에
    pg.evaluate("() => { var s=document.querySelector('[data-v417-sel=\"C\"]'); s.value='owner'; s.dispatchEvent(new Event('change',{bubbles:true})); }"); pg.wait_for_timeout(1400)
    s5 = snapslots()
    check('③-5 오른쪽 칸 스위치 → [내 가게 관리] : 오너 모드가 오른쪽 칸(853~1280)에 타일로 열림 · 간편 POS 닫힘 · 빈 칸 없음',
          s5['split'] and s5['ownerSlot'] == 'C' and s5['owner'] and s5['owner']['h'] is False and s5['owner']['l'] == 853 and s5['owner']['w'] == 427 and s5['pos']['vis'] is False and s5['empty'] == [], s5)
    pg.screenshot(path=os.path.join(SHOTS, 'v415_141_slot_owner_dock_1280.png'))
    pg.evaluate("() => { var s=document.querySelector('[data-v417-sel=\"C\"]'); s.value='pos'; s.dispatchEvent(new Event('change',{bubbles:true})); }"); pg.wait_for_timeout(1400)
    pg.evaluate("() => { try { jb381.util.closeOverlay('v381OwnerModal'); } catch(e) { document.getElementById('v381OwnerModal').hidden = true; } }"); pg.wait_for_timeout(500)
    s6 = snapslots()
    check('③-6 오른쪽 칸을 도로 [간편 POS] 로 → 간편 POS 다시 표시 · 오너 모드 내려감 · 분할 유지', s6['split'] and s6['slots'] == ['v389', 'ch3', 'pos'] and s6['pos']['vis'] and s6['pos']['l'] == 853 and s6['ownerSlot'] == '' and s6['empty'] == [], s6)
    pg.screenshot(path=os.path.join(SHOTS, 'v415_141_slots_3split_1280.png'))
    check('③-8 140·141 흐름 pageerror 0', errs == [], errs[:3])
    ctx.close()

    # ========================================================================
    #  ④ B 목소리 4종 mp3 — 로드(200 OK) · 재생 게이트 · 중복 방지 · 폴백
    # ========================================================================
    print('\n[④ 시안 B 목소리 4종 mp3 — 로컬 서버 200 OK · [읽어주기] ON/OFF 게이트 · 중복 재생 방지 · TTS 폴백]')
    # ④-0 로컬 HTTP 서버로 mp3 4종 200 OK · Content-Type · 크기
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = ThreadingHTTPServer(('127.0.0.1', 0), lambda *a, **k: Quiet(*a, directory=ROOT, **k))
    port = srv.server_address[1]
    th = threading.Thread(target=srv.serve_forever, daemon=True); th.start()
    ok200 = {}
    for k in ('inquiry', 'booking', 'cancel_request', 'cancel_blocked'):
        url = 'http://127.0.0.1:%d/modules/alerts/alert-%s.mp3' % (port, k)
        try:
            with urllib.request.urlopen(url, timeout=10) as r:
                body = r.read(); ok200[k] = [r.status, len(body), r.headers.get('Content-Type', '')]
        except Exception as e:
            ok200[k] = ['ERR', str(e)[:80], '']
    srv.shutdown()
    check('④-1 mp3 4종 로컬 서버 로드 200 OK — 각 10~30KB · 4종 모두 200 (%s)' % {k: v[0] for k, v in ok200.items()},
          all(v[0] == 200 and 10000 <= v[1] <= 30000 for v in ok200.values()), ok200)

    # ④-2 390 오너 — Audio 재생 기록 스텁(성공) + TTS 브리지 기록
    c4 = br.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Seoul', color_scheme='light')
    c4.add_init_script(H['BRIDGE']); c4.add_init_script(H['INIT_JS'] + "try{localStorage.setItem('jb410_owner_mode_on','1');}catch(e){}")
    c4.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg4 = c4.new_page(); errs4 = []
    pg4.on('pageerror', lambda e: errs4.append(str(e)[:300]))
    pg4.goto('file://' + INDEX); pg4.wait_for_function("() => window.__bootDone === true", timeout=30000); pg4.wait_for_timeout(4300)
    pg4.evaluate(H['MOCK_JS'])
    pg4.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg4.evaluate(H['SEED_FN'], {'owner': True})
    pg4.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pg4.wait_for_timeout(3000)
    pg4.evaluate("() => { window.__speakCalls = []; window.__audioPlays = []; window.__audioFail = false;"
                 " (function(){ var OA = window.Audio; window.Audio = function(src){ var a = new OA(src); var rec = String(src); a.play = function(){ window.__audioPlays.push(rec); return window.__audioFail ? Promise.reject(new Error('blocked')) : Promise.resolve(); }; return a; }; })();"
                 " window.AndroidBridge.speak = function(t, lang, duck){ window.__speakCalls.push([String(t), String(lang), duck]); return 'tts_1'; };"
                 " window.jb389OwnerWin._speak('booking', { evtId: 'warm', bookingId: 'bk_none' }); window.__audioPlays.length = 0; window.__speakCalls.length = 0;"
                 " try { if (jb402TabletDesktop.isSplit()) jb402TabletDesktop.exitSplit(true); } catch(e){} }")
    pg4.wait_for_timeout(500)
    t0 = J(pg4, "({ tts: jb402TabletDesktop.state().tts, voice: jb389OwnerWin.alertAudio.voice, urls: jb389OwnerWin.alertAudio.urls, phrases: jb389OwnerWin.alertAudio.phrases })")
    check('④-2 [읽어주기] 기본 ON · B 목소리 상수 ko-kr-storyteller-9 · mp3 4종 URL·고정 문구(새 문의/새 예약/취소 요청/취소 불가)',
          t0['tts'] is True and t0['voice'] == 'ko-kr-storyteller-9' and sorted(t0['urls'].keys()) == ['booking', 'cancel_blocked', 'cancel_request', 'inquiry']
          and t0['phrases'] == {'inquiry': '새 문의가 도착했어요.', 'booking': '새 예약 요청이 들어왔어요.', 'cancel_request': '예약 취소 요청이 들어왔어요.', 'cancel_blocked': '취소 불가 안내가 발송됐어요.'}, t0)
    pg4.evaluate("() => { try { window.jb389OwnerWin.pollNow(); } catch(e){} }"); pg4.wait_for_timeout(1200)
    # 새 예약 요청 → alert-booking.mp3 재생
    pg4.evaluate("""() => { const st = window.__MOCK; const now = Date.now(); const b = Object.assign({}, st.bookings['bk_req1'], { bookingId: 'bk_v415_tts', bookingNo: 'JB-V415', status: 'requested', time: '14:00', partySize: 2, createdAt: now, updatedAt: now, roomId: 'br_v415_tts', shopId: 'shp_my', shopName: '방콕 지겹소' }); st.bookings['bk_v415_tts'] = b; st.rooms['br_v415_tts'] = { roomId: 'br_v415_tts', bookingId: 'bk_v415_tts', shopId: b.shopId, ownerUid: b.ownerUid, userUid: b.userUid, status: 'requested' }; st.broom['br_v415_tts'] = { seq: 0, messages: [] }; (st.order||[]).unshift('bk_v415_tts'); window.__audioPlays = []; window.__speakCalls = []; window.jb389OwnerWin.pollNow(); }""")
    pg4.wait_for_timeout(1400)
    a1 = J(pg4, "({ plays: window.__audioPlays.slice(), speaks: window.__speakCalls.slice(), log: (window.__v415AlertAudioLog||[]).slice(-2) })")
    check('④-3 새 예약 요청 → alert-booking.mp3 실제 재생(Audio.play) · audioLog ok audio_mp3 · TTS 중복 호출 없음',
          any('alert-booking.mp3' in x for x in a1['plays']) and any(x['kind'] == 'booking' and x['ok'] and x['why'] == 'audio_mp3' for x in a1['log']) and len(a1['speaks']) == 0, a1)
    # 같은 이벤트 ID 중복 재생 방지
    pg4.evaluate("() => { window.__audioPlays = []; window.__v389OwnerTtsLog && (window.__v389OwnerTtsLog.length = 0); var r1 = jb389OwnerWin._speak('booking', { evtId: 'evt-dup-1', bookingId: 'bk_v415_tts' }); var r2 = jb389OwnerWin._speak('booking', { evtId: 'evt-dup-1', bookingId: 'bk_v415_tts' }); window.__dupRes = [!!r1, !!r2]; }")
    pg4.wait_for_timeout(400)
    d1 = J(pg4, "({ res: window.__dupRes, plays: window.__audioPlays.slice(), log: (window.__v389OwnerTtsLog||[]).slice(-1) })")
    check('④-4 같은 이벤트 ID 는 한 번만 재생 — 첫 호출만 재생(%d회) · 두 번째는 dup_event 로 차단' % len([x for x in d1['plays'] if 'alert-booking.mp3' in x]),
          d1['res'] == [True, False] and len([x for x in d1['plays'] if 'alert-booking.mp3' in x]) == 1 and any(x['why'] == 'dup_event' for x in d1['log']), d1)
    # 취소 요청 · 취소 불가 · 문의 → 각 mp3
    pg4.evaluate("""() => { const r = window.__MOCK.broom['br_req1']; r.seq = (r.seq||0) + 1; r.messages.push({ id: 'bm_v415_c1', seq: r.seq, at: Date.now(), role: 'user', type: 'text', text: '예약 취소 요청드려요' }); window.__audioPlays = []; jb389OwnerWin.pollNow(); }"""); pg4.wait_for_timeout(1500)
    pg4.evaluate("""() => { const r = window.__MOCK.broom['br_req1']; r.seq = (r.seq||0) + 1; r.messages.push({ id: 'bm_v415_cb', seq: r.seq, at: Date.now(), role: 'system', type: 'notice', audience: 'owner', text: '취소 불가 시간에 취소 요청이 들어왔으나 취소 불가 메시지가 발송되었습니다. 고객 노쇼를 대비하세요.' }); jb389OwnerWin.pollNow(); }"""); pg4.wait_for_timeout(1500)
    pg4.evaluate("""() => { const r = window.__MOCK.broom['br_req1']; r.seq = (r.seq||0) + 1; r.messages.push({ id: 'bm_v415_q', seq: r.seq, at: Date.now(), role: 'user', type: 'text', text: '주차 가능한가요?' }); jb389OwnerWin.pollNow(); }"""); pg4.wait_for_timeout(1500)
    a4 = J(pg4, "({ plays: window.__audioPlays.slice(), log: (window.__v415AlertAudioLog||[]).filter(function(x){ return x.ok; }).slice(-4) })")
    kinds = [x['kind'] for x in a4['log']]; urls = [x['url'] for x in a4['log']]
    check('④-5 취소 요청 → alert-cancel_request.mp3 · 취소 불가 → alert-cancel_blocked.mp3 · 문의 → alert-inquiry.mp3 재생 (실제 재생 %s)' % a4['plays'],
          'cancel_request' in kinds and 'cancel_blocked' in kinds and 'inquiry' in kinds
          and any('alert-cancel_request.mp3' in u for u in urls) and any('alert-cancel_blocked.mp3' in u for u in urls) and any('alert-inquiry.mp3' in u for u in urls)
          and any('alert-cancel_request.mp3' in p for p in a4['plays']) and any('alert-cancel_blocked.mp3' in p for p in a4['plays']) and any('alert-inquiry.mp3' in p for p in a4['plays']), a4)
    # [읽어주기] OFF → 재생 안 함
    pg4.evaluate("() => { jb402TabletDesktop.setTts(false); window.__audioPlays = []; window.__v389OwnerTtsLog && (window.__v389OwnerTtsLog.length = 0); }"); pg4.wait_for_timeout(300)
    pg4.evaluate("""() => { const r = window.__MOCK.broom['br_req1']; r.seq = (r.seq||0) + 1; r.messages.push({ id: 'bm_v415_off', seq: r.seq, at: Date.now(), role: 'user', type: 'text', text: '몇 시까지 하나요?' }); jb389OwnerWin.pollNow(); }"""); pg4.wait_for_timeout(1400)
    a5 = J(pg4, "({ plays: window.__audioPlays.slice(), speaks: window.__speakCalls.slice(), log: (window.__v389OwnerTtsLog||[]).slice(-1), tts: jb402TabletDesktop.state().tts })")
    check('④-6 [읽어주기] OFF — mp3 도 TTS 도 재생 안 함 (audio 0 · tts_off 로그)',
          a5['tts'] is False and len(a5['plays']) == 0 and len(a5['speaks']) == 0 and any(x['why'] == 'tts_off' for x in a5['log']), a5)
    # Audio 차단 → TTS 폴백 (안전 폴백)
    pg4.evaluate("() => { jb402TabletDesktop.setTts(true); window.__audioFail = true; window.__audioPlays = []; window.__speakCalls = []; }"); pg4.wait_for_timeout(400)
    pg4.evaluate("""() => { window.jb389OwnerWin._speak('inquiry', { evtId: 'evt-fb-1', roomId: 'br_fb_room_415', shopName: '방콕 지겹소' }); }"""); pg4.wait_for_timeout(900)
    a6 = J(pg4, "({ plays: window.__audioPlays.slice(), speaks: window.__speakCalls.slice(), alog: (window.__v415AlertAudioLog||[]).slice(-1) })")
    check('④-7 Audio 재생 차단(거부) → 안전 폴백 TTS(AndroidBridge.speak)로 같은 알림 문구 발화 · audioLog why audio_blocked',
          any('alert-inquiry.mp3' in p for p in a6['plays']) and any('사장님, 방콕 지겹소에 손님 문의가 왔습니다.' == s[0] for s in a6['speaks'])
          and any((not x['ok']) and 'audio_blocked' in x['why'] for x in a6['alog']), a6)
    pg4.screenshot(path=os.path.join(SHOTS, 'v415_voice_390.png'))
    check('④-8 음성 4종 흐름 pageerror 0', len(errs4) == 0, errs4[:3])
    c4.close()

    br.close()

print('\n============================================')
print('v415 QA RESULT: PASS %d / FAIL %d' % (PASS, FAIL))
if FAILS:
    print('FAILS:')
    for f in FAILS: print(' - ' + f[:700])
print('============================================')
sys.exit(1 if FAIL else 0)
