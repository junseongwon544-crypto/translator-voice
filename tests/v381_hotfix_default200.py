#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v381 핫픽스 검사 — 워커 기본 헬스 응답 200 {"ok":true,"hasKey":true,"colo":"PDX"} 방어
   · 실서버 미배포 라우트(/owner/me 등)가 가짜 200 을 돌려줘도 오너 모드에서 로컬 시뮬레이터 모드 + 테스트 PIN 발급이 보여야 한다.
   · API 함수 전부: 기대 필드가 없는 200 응답은 실패(live)가 아니라 로컬 폴백 + notDeployedFallback:true.
   · 기대 필드가 있는 정상 200 응답은 그대로 live 성공 (오탐 0) · pin_invalid 같은 실오류는 그대로 반환.
   실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v381_hotfix_default200.py
"""
import json, os, re, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD = os.path.join(ROOT, 'modules', 'v381-booking.js')
ASSET_MOD = os.path.join(ROOT, 'android/app/src/main/assets/modules/v381-booking.js')
INDEX = os.path.join(ROOT, 'index.html')
SHOTS = '/workspace/work/v381-shots'
os.makedirs(SHOTS, exist_ok=True)
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'

PASS = 0; FAIL = 0; FAILED = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILED.append(name); print('  FAIL ' + name + ('   ' + str(detail)[:700] if detail != '' else ''))
def import_hashlib(): import hashlib; return hashlib
def sha(p): return import_hashlib().sha256(open(p, 'rb').read()).hexdigest()

M = open(MOD, encoding='utf-8').read()

print('\n[⓪ 정적 — 핫픽스 코드 · 미러]')
check('⓪-1 isDefaultHealth 헬퍼 — hasKey===true && owner/shops/items/booking/days/savedDays/scheduled 키 없음 → 가짜 200 판별',
      'function isDefaultHealth(r)' in M and "r.data.hasKey === true && !('owner' in r.data) && !('shops' in r.data) && !('items' in r.data)" in M
      and "!('booking' in r.data) && !('days' in r.data) && !('savedDays' in r.data) && !('scheduled' in r.data)" in M)
check('⓪-2 isMissingRoute 가 가짜 200 도 missing 으로 판별 — if (r.ok) return isDefaultHealth(r) · 기존 405/501·404 규칙 유지',
      'if (r.ok) return isDefaultHealth(r);' in M and 'if (r.status === 405 || r.status === 501) return true;' in M
      and "if (!r.data) return true;" in M and "function shouldFallback(r) { return !r || isMissingRoute(r) || r.status === 0 || r.error === 'network' || r.status >= 500; }" in M)
check('⓪-3 ownerMe — typeof owner === boolean && Array.isArray(shops) 일 때만 live 성공 · 아니면 localOwnerMe + notDeployedFallback',
      "if (r.ok && r.data && typeof r.data.owner === 'boolean' && Array.isArray(r.data.shops)) {" in M
      and "if (shouldFallback(r) || r.ok) { var lr = localOwnerMe(); lr.notDeployedFallback = true; return lr; }" in M)
check('⓪-4 ownerClaim — r.data.shop 일 때만 live 성공 · 아니면 localOwnerClaim + notDeployedFallback',
      "if (r.ok && r.data && r.data.shop && typeof r.data.shop === 'object') return { ok: true, owner: true, shop: r.data.shop, live: true };" in M
      and "if (shouldFallback(r) || r.ok) { var lr = localOwnerClaim(code); lr.notDeployedFallback = true; return lr; }" in M)
exp = {
    'getSchedule(days)': "if (r.ok && r.data && Array.isArray(r.data.days)) return",
    'putSchedule(savedDays|days)': "if (r.ok && r.data && (typeof r.data.savedDays === 'number' || Array.isArray(r.data.days))) return",
    'createBooking(booking.bookingId)': "if (r.ok && r.data && r.data.booking && typeof r.data.booking === 'object' && r.data.booking.bookingId) return { ok: true, booking: r.data.booking, push: r.data.push || '', live: true };",
    'mineBookings(items[])': "if (r.ok && r.data && Array.isArray(r.data.items)) { var items = r.data.items; return { ok: true, items: items, count: items.length, live: true }; }",
    'ownerBookings(items[])': "if (r.ok && r.data && Array.isArray(r.data.items)) { var items = r.data.items; return { ok: true, shopId: shopId, items: items, count: items.length, live: true }; }",
    'bookingAction(booking.bookingId)': "if (r.ok && r.data && r.data.booking && typeof r.data.booking === 'object' && r.data.booking.bookingId)",
    'createScheduleMsg(scheduled)': "if (r.ok && r.data && r.data.scheduled && typeof r.data.scheduled === 'object')",
    'createScheduleMsg room(scheduled)': "var sc = (r.ok && r.data) ? (r.data.scheduled || (r.data.data && r.data.data.scheduled)) : null;",
    'cancelScheduleMsg(cancelled|id)': "if (r.ok && r.data && ('cancelled' in r.data || 'id' in r.data)) return",
    'listScheduleMsgs(items[])': "if (r.ok && r.data && Array.isArray(r.data.items)) { var items = r.data.items; return { ok: true, items: items, count: items.length, live: true }; }",
}
miss = [k for k, v in exp.items() if v not in M]
check('⓪-5 기대 필드 체크 10종 — getSchedule·putSchedule·createBooking·mineBookings·ownerBookings·bookingAction·createScheduleMsg(2)·cancelScheduleMsg·listScheduleMsgs', miss == [], miss)
check('⓪-6 로컬 폴백 호출부 전부 notDeployedFallback = true — %d곳' % M.count('.notDeployedFallback = true'), M.count('.notDeployedFallback = true') >= 13,
      M.count('.notDeployedFallback = true'))
check('⓪-7 modules ↔ android assets SHA-256 일치 (%s)' % sha(MOD)[:16], sha(MOD) == sha(ASSET_MOD))

BRIDGE = r"""
(() => {
  window.__vib=[]; try{ navigator.vibrate=function(p){ window.__vib.push(p); return true; }; }catch(e){}
  const base = {
    ping: () => 'ok', isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isIgnoringBatteryOptimizations: () => true,
    loadAllPrefs: () => '{}', savePref: () => true, appToken: () => 'apptok_v381hotfix',
    beechatNotifMode: () => 'sound', beechatNotifSound: () => 'clean', beechatAllNotify: () => true, beechatGoogleClientId: () => '',
    beechatFcmToken: () => '', beechatPushDrain: () => '[]', getAudioDiag: () => '{}',
    hasNotificationPermission: () => true, requestNotificationPermission: () => true, hapticFeedback: () => true
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok: true, tts: true, sr: true, translate: true };
  window.__jb375GateBypass = 1;
})();
"""
INIT = ("try{localStorage.setItem('ui_lang_v1','ko');"
        "localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');"
        "localStorage.setItem('jb265_first_seen_v1','1');localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');"
        "localStorage.setItem('jb342_qr_hint_v1','1');}catch(e){}")

with sync_playwright() as p:
    env = dict(os.environ)
    env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None,
                                args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--allow-file-access-from-files'])

    def fresh(route_body=None, init=INIT):
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Seoul')
        ctx.add_init_script(BRIDGE); ctx.add_init_script(init)
        def handler(route):
            u = route.request.url
            if u.startswith('file://'): route.continue_(); return
            if route_body is None: route.fulfill(status=200, content_type='application/json', body='{}'); return
            route.fulfill(status=200, content_type='application/json', body=route_body)
        ctx.route('**/*', handler)
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:250]))
        pg.goto('file://' + INDEX); pg.wait_for_timeout(4200)
        return ctx, pg, errs

    def J(pg, js, arg=None):
        r = pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)
        try: return json.loads(r)
        except Exception: return r

    # ============================================================
    print('\n[① API — 가짜 200 {"ok":true,"hasKey":true,"colo":"PDX"} → 전부 로컬 폴백 + notDeployedFallback · 정상 200 은 live 유지]')
    # ============================================================
    ctx, pg, errs = fresh(route_body=json.dumps({'ok': True, 'hasKey': True, 'colo': 'PDX'}))
    api = J(pg, r"""async () => {
      var out = {};
      try { localStorage.setItem('jb_ch3_session', 'sess_v381_hotfix'); } catch (e) {}
      var calls = []; window.__calls = calls;
      window.fetch = function (u, o) {
        var url = String(u); var body = null; try { body = o && o.body ? JSON.parse(o.body) : null; } catch (e0) {}
        calls.push({ url: url, method: (o && o.method) || 'GET', body: body });
        if (window.__mode === 'health') return Promise.resolve(new Response(JSON.stringify({ ok: true, hasKey: true, colo: 'PDX' }), { status: 200, headers: { 'Content-Type': 'application/json' } }));
        if (window.__mode === 'empty200') return Promise.resolve(new Response(JSON.stringify({}), { status: 200, headers: { 'Content-Type': 'application/json' } }));
        if (window.__mode === 'ok') return Promise.resolve(new Response(JSON.stringify(window.__body || { ok: true }), { status: 200, headers: { 'Content-Type': 'application/json' } }));
        if (window.__mode === 'json404') return Promise.resolve(new Response(JSON.stringify(window.__body || { ok: false, error: 'pin_invalid' }), { status: 404, headers: { 'Content-Type': 'application/json' } }));
        return Promise.resolve(new Response('', { status: 404 }));
      };
      var sendAt = Date.now() + 3600000;
      window.__mode = 'health';
      // ownerMe
      var me = await jb381.api.ownerMe();
      out.me = { ok: me.ok, owner: me.owner, fb: !!me.notDeployedFallback, live: !!me.live, local: !!me.local, url: calls[calls.length - 1].url };
      // ownerClaim (로컬 테스트 PIN 발급 후)
      var pin = jb381.owner.issueLocalPin('shp_bkk_001');
      var cl = await jb381.api.ownerClaim(pin.code);
      out.claim = { ok: cl.ok, owner: cl.owner, fb: !!cl.notDeployedFallback, live: !!cl.live, local: !!cl.local, shop: cl.shop && cl.shop.name, url: calls[calls.length - 1].url, method: calls[calls.length - 1].method };
      // getSchedule
      var today = jb381.util.todayStr();
      var gs = await jb381.api.getSchedule('shp_bkk_001', today, jb381.util.addDaysStr(today, 6));
      out.sched = { ok: gs.ok, fb: !!gs.notDeployedFallback, live: !!gs.live, local: !!gs.local, days: (gs.days || []).length, slots: ((gs.days || [])[0] || {}).slots ? gs.days[0].slots.length : 0 };
      // putSchedule — 기존 슬롯(예약된 인원 포함)을 유지한 채 20:00 슬롯을 더한다
      var day0 = (gs.days || [])[0] || { slots: [] };
      var keepSlots = day0.slots.map(function (x) { return { time: x.time, capacity: Math.max(Number(x.capacity) || 1, Number(x.reserved) || 0, 1), open: true }; });
      keepSlots.push({ time: '20:00', capacity: 4, open: true });
      var ps = await jb381.api.putSchedule('shp_bkk_001', { dates: [{ date: today, slots: keepSlots }] });
      out.put = { ok: ps.ok, fb: !!ps.notDeployedFallback, live: !!ps.live, local: !!ps.local, savedDays: ps.savedDays };
      // createBooking
      var cb = await jb381.api.createBooking({ shopId: 'shp_bkk_001', date: today, mode: 'slot', time: '10:00', partySize: 2, note: '핫픽스 테스트' });
      out.book = { ok: cb.ok, fb: !!cb.notDeployedFallback, live: !!cb.live, local: !!cb.local, id: cb.booking && cb.booking.bookingId, status: cb.booking && cb.booking.status };
      var newId = cb.booking && cb.booking.bookingId;
      // mineBookings
      var mb = await jb381.api.mineBookings({});
      out.mine = { ok: mb.ok, fb: !!mb.notDeployedFallback, live: !!mb.live, local: !!mb.local, n: (mb.items || []).length, hasNew: (mb.items || []).some(function (x) { return x.bookingId === newId; }) };
      // ownerBookings
      var ob = await jb381.api.ownerBookings('shp_bkk_001', {});
      out.ownerBk = { ok: ob.ok, fb: !!ob.notDeployedFallback, live: !!ob.live, local: !!ob.local, n: (ob.items || []).length };
      // bookingAction (approve new booking)
      var ac = await jb381.api.bookingAction(newId, 'approve', {});
      out.action = { ok: ac.ok, fb: !!ac.notDeployedFallback, live: !!ac.live, local: !!ac.local, status: ac.booking && ac.booking.status };
      // createScheduleMsg (targetUid)
      var sm = await jb381.api.createScheduleMsg({ targetUid: 'u_yuki', targetName: 'Yuki', text: '내일 3시 예약', sendAt: sendAt, autoTranslate: false });
      out.smsg = { ok: sm.ok, fb: !!sm.notDeployedFallback, live: !!sm.live, local: !!sm.local, id: sm.scheduled && sm.scheduled.id };
      var smId = sm.scheduled && sm.scheduled.id;
      // createScheduleMsg (roomId)
      var smr = await jb381.api.createScheduleMsg({ targetUid: 'u_yuki', targetName: 'Yuki', roomId: 'dm_me_u_yuki', text: '방 예약', sendAt: sendAt, autoTranslate: true });
      out.sroom = { ok: smr.ok, fb: !!smr.notDeployedFallback, live: !!smr.live, local: !!smr.local };
      // listScheduleMsgs / listRoomScheduleMsgs
      var ls = await jb381.api.listScheduleMsgs();
      var lr = await jb381.api.listRoomScheduleMsgs('dm_me_u_yuki');
      out.slist = { ok: ls.ok, fb: !!ls.notDeployedFallback, live: !!ls.live, local: !!ls.local, n: (ls.items || []).length, roomOk: lr.ok, roomFb: !!lr.notDeployedFallback, roomLocal: !!lr.local };
      // cancelScheduleMsg
      var cs = await jb381.api.cancelScheduleMsg(smId);
      out.scancel = { ok: cs.ok, fb: !!cs.notDeployedFallback, live: !!cs.live, local: !!cs.local, cancelled: cs.cancelled };
      // shopsList
      var sh = await jb381.api.shopsList({ city: 'Bangkok', category: 'massage' });
      out.shops = { ok: sh.ok, n: (sh.shops || []).length, fallback: !!sh.fallback, notDeployed: !!sh.notDeployed, ndfb: !!sh.notDeployedFallback, live: !!sh.live };

      // 가짜 200 이 아닌 그냥 빈 200 {} 도 기대 필드가 없으면 폴백
      window.__mode = 'empty200';
      var e1 = await jb381.api.ownerMe();
      var e2 = await jb381.api.getSchedule('shp_bkk_001', today, jb381.util.addDaysStr(today, 6));
      var e3 = await jb381.api.createBooking({ shopId: 'shp_bkk_002', date: jb381.util.addDaysStr(today, 1), mode: 'slot', time: '18:00', partySize: 2 });
      out.empty = { meFb: !!e1.notDeployedFallback && !e1.live, schedFb: !!e2.notDeployedFallback, bookFb: !!e3.notDeployedFallback, bookId: e3.booking && e3.booking.bookingId };

      // 정상 200(기대 필드 포함) — 그대로 live 성공 (오탐 0)
      window.__mode = 'ok';
      window.__body = { ok: true, owner: true, shops: [{ shopId: 'shp_bkk_001', name: 'Lek Massage', category: 'massage', city: 'Bangkok', tier: 'pilot_1y' }] };
      var l1 = await jb381.api.ownerMe();
      window.__body = { ok: true, owner: true, shop: { shopId: 'shp_bkk_001', name: 'Lek Massage' } };
      var l2 = await jb381.api.ownerClaim('111111');
      window.__body = { ok: true, shopId: 'shp_bkk_001', days: [{ date: today, slots: [] }] };
      var l3 = await jb381.api.getSchedule('shp_bkk_001', today, today);
      window.__body = { ok: true, shopId: 'shp_bkk_001', savedDays: 1, days: [] };
      var l4 = await jb381.api.putSchedule('shp_bkk_001', { dates: [{ date: today, slots: [{ time: '10:00', capacity: 2, open: true }] }] });
      window.__body = { ok: true, booking: { bookingId: 'bk_live_h1', status: 'requested' }, push: 'sent' };
      var l5 = await jb381.api.createBooking({ shopId: 'shp_bkk_001', date: today, mode: 'slot', time: '10:00', partySize: 1 });
      window.__body = { ok: true, items: [{ bookingId: 'bk_live_h1' }], count: 1 };
      var l6 = await jb381.api.mineBookings({});
      window.__body = { ok: true, shopId: 'shp_bkk_001', items: [], count: 0 };
      var l7 = await jb381.api.ownerBookings('shp_bkk_001', {});
      window.__body = { ok: true, booking: { bookingId: 'bk_live_h1', status: 'approved' }, push: 'sent' };
      var l8 = await jb381.api.bookingAction('bk_live_h1', 'approve', {});
      window.__body = { ok: true, roomId: 'dm_me_u_yuki', scheduled: { id: 'sm_live_h1' } };
      var l9 = await jb381.api.createScheduleMsg({ targetUid: 'u_yuki', text: 'hi', sendAt: sendAt, autoTranslate: false });
      window.__body = { ok: true, items: [{ id: 'sm_live_h1' }], count: 1 };
      var l10 = await jb381.api.listScheduleMsgs();
      window.__body = { ok: true, id: 'sm_live_h1', cancelled: true };
      var l11 = await jb381.api.cancelScheduleMsg('sm_live_h1');
      out.live = {
        me: !!(l1.live && l1.owner && !l1.notDeployedFallback), claim: !!(l2.live && l2.shop && !l2.notDeployedFallback),
        sched: !!(l3.live && l3.days.length === 1 && !l3.notDeployedFallback), put: !!(l4.live && l4.savedDays === 1 && !l4.notDeployedFallback),
        book: !!(l5.live && l5.booking.bookingId === 'bk_live_h1' && !l5.notDeployedFallback), mine: !!(l6.live && l6.items.length === 1 && !l6.notDeployedFallback),
        ownerBk: !!(l7.live && !l7.notDeployedFallback), action: !!(l8.live && l8.booking.status === 'approved' && !l8.notDeployedFallback),
        smsg: !!(l9.live && l9.scheduled.id === 'sm_live_h1' && !l9.notDeployedFallback), slist: !!(l10.live && l10.items.length === 1 && !l10.notDeployedFallback),
        cancel: !!(l11.live && l11.cancelled === true && !l11.notDeployedFallback)
      };
      // 실오류(pin_invalid, 404 본문)는 로컬 폴백 안 함
      window.__mode = 'json404'; window.__body = { ok: false, error: 'pin_invalid' };
      var er = await jb381.api.ownerClaim('999999');
      out.realErr = { ok: er.ok, error: er.error, fb: !!er.notDeployedFallback };
      try { localStorage.removeItem('jb_ch3_session'); } catch (e2) {}
      return JSON.stringify({ out: out, n: calls.length });
    }""")
    o = api['out']
    me = o['me']
    check('①-1 가짜 200 + 로그인 상태: GET /owner/me → live 아님 · localOwnerMe 폴백 · notDeployedFallback true (owner false)',
          me['ok'] and me['fb'] and not me['live'] and me['local'] and me['owner'] is False and me['url'].endswith('/owner/me'), me)
    cl = o['claim']
    check('①-2 가짜 200: POST /owner/claim(로컬 발급 PIN) → 가짜 200 을 성공으로 오판하지 않고 localOwnerClaim 폴백 · Lek Massage · notDeployedFallback true',
          cl['ok'] and cl['owner'] and cl['fb'] and not cl['live'] and cl['local'] and cl['shop'] == 'Lek Massage'
          and cl['url'].endswith('/owner/claim') and cl['method'] == 'POST', cl)
    s = o['sched']
    check('①-3 가짜 200: GET /owner/shops/:id/schedule → days 없음 → localGetSchedule 폴백 (7일·슬롯 존재) · notDeployedFallback true',
          s['ok'] and s['fb'] and not s['live'] and s['local'] and s['days'] == 7 and s['slots'] >= 3, s)
    p1 = o['put']
    check('①-4 가짜 200: PUT /owner/shops/:id/schedule → savedDays 없음 → localPutSchedule 폴백 · savedDays 1 · notDeployedFallback true',
          p1['ok'] and p1['fb'] and not p1['live'] and p1['local'] and p1['savedDays'] == 1, p1)
    b1 = o['book']
    check('①-5 가짜 200: POST /bookings → booking 없음 → localBookingCreate 폴백 · requested · notDeployedFallback true',
          b1['ok'] and b1['fb'] and not b1['live'] and b1['local'] and str(b1.get('id', '')).startswith('bk_') and b1['status'] == 'requested', b1)
    m1 = o['mine']
    check('①-6 가짜 200: GET /bookings/mine → items 없음 → localMine 폴백 · 방금 만든 예약 포함 · notDeployedFallback true',
          m1['ok'] and m1['fb'] and not m1['live'] and m1['local'] and m1['n'] >= 2 and m1['hasNew'], m1)
    ob = o['ownerBk']
    check('①-7 가짜 200: GET /owner/shops/:id/bookings → items 없음 → localOwnerBookings 폴백 · 시드 3건 + 방금 만든 예약 1건 = 4건 · notDeployedFallback true',
          ob['ok'] and ob['fb'] and not ob['live'] and ob['local'] and ob['n'] == 4, ob)
    ac = o['action']
    check('①-8 가짜 200: POST /bookings/:id/action → booking 없음 → localAction 폴백 · approved · notDeployedFallback true',
          ac['ok'] and ac['fb'] and not ac['live'] and ac['local'] and ac['status'] == 'approved', ac)
    sm = o['smsg']
    check('①-9 가짜 200: POST /ch3/schedule → scheduled 없음 → localCreateSchedMsg 폴백 · notDeployedFallback true',
          sm['ok'] and sm['fb'] and not sm['live'] and sm['local'] and str(sm.get('id', '')).startswith('sm_'), sm)
    sr = o['sroom']
    check('①-10 가짜 200: POST /ch3/rooms/:roomId/schedule → scheduled 없음 → localCreateSchedMsg 폴백 · notDeployedFallback true',
          sr['ok'] and sr['fb'] and not sr['live'] and sr['local'], sr)
    sl = o['slist']
    check('①-11 가짜 200: GET /ch3/schedule · GET /ch3/rooms/:roomId/schedule → items 없음 → 로컬 목록 폴백 · notDeployedFallback true',
          sl['ok'] and sl['fb'] and not sl['live'] and sl['local'] and sl['n'] >= 2 and sl['roomOk'] and sl['roomFb'] and sl['roomLocal'], sl)
    sc = o['scancel']
    check('①-12 가짜 200: DELETE /ch3/schedule/:id → cancelled/id 없음 → localCancelSchedMsg 폴백 · cancelled true · notDeployedFallback true',
          sc['ok'] and sc['fb'] and not sc['live'] and sc['local'] and sc['cancelled'] is True, sc)
    sh = o['shops']
    check('①-13 가짜 200: GET /shops → shops/items 없음 → 로컬 시드 폴백 · Lek Massage 1곳 · notDeployed true',
          sh['ok'] and sh['n'] == 1 and sh['fallback'] and sh['notDeployed'] and sh['ndfb'] and not sh['live'], sh)
    em = o['empty']
    check('①-14 기대 필드 없는 빈 200 {} → ownerMe/getSchedule/createBooking 모두 로컬 폴백 · notDeployedFallback true',
          em['meFb'] and em['schedFb'] and em['bookFb'] and str(em.get('bookId', '')).startswith('bk_'), em)
    lv = o['live']
    check('①-15 기대 필드가 있는 정상 200 11종은 그대로 live 성공 (오탐 0)',
          all(lv.values()), lv)
    re1 = o['realErr']
    check('①-16 실오류(pin_invalid 404 본문)는 로컬 폴백하지 않고 그대로 반환', re1['ok'] is False and re1['error'] == 'pin_invalid' and not re1['fb'], re1)
    check('① pageerror 0', errs == [], errs[:3])
    ctx.close()

    # ============================================================
    print('\n[② 실기기 재현 — 로그인 상태 + 워커 가짜 200 응답: 오너 모드 → 로컬 시뮬레이터 모드 + 테스트 PIN 발급 → Lek Massage 진입]')
    # ============================================================
    ctx, pg, errs = fresh(route_body=json.dumps({'ok': True, 'hasKey': True, 'colo': 'PDX'}))
    pg.evaluate("() => { window.jbOpenMessenger({ tab: 'friends' }); }"); pg.wait_for_timeout(1300)
    # 실기기처럼 BeeChat 로그인 세션이 있는 상태로 만든다 (isLive() true)
    pg.evaluate("() => { localStorage.setItem('jb_ch3_session', 'sess_v381_hotfix_ui'); }")
    pg.evaluate("() => { document.querySelector('#ch3App [data-act=\"openSettings\"]').click(); }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { document.getElementById('v381OwnerEntry').click(); }"); pg.wait_for_timeout(1200)
    op = J(pg, """() => { var m = document.getElementById('v381OwnerModal'); return JSON.stringify({
      open: !!(m && !m.hidden), text: (m || {}).innerText || '', pin: !!document.getElementById('v381OwnerPin'),
      issue: (document.getElementById('v381OwnerPinIssue') || {}).textContent || '',
      sim: !!document.querySelector('#v381OwnerModal .v381AutoBox'), home: !!(m && m.querySelector('.v381SlotRow'))
    }); }""")
    check('②-1 로그인 상태에서도 가짜 200 이면 오너 모드 첫 화면에 「로컬 시뮬레이터 모드」 + 「테스트 PIN 발급」 버튼이 보인다 (PIN 화면, 오너 홈 아님)',
          op['open'] and op['pin'] and op['issue'] == '테스트 PIN 발급' and op['sim'] and '로컬 시뮬레이터 모드' in op['text'] and '테스트 PIN' in op['text'] and not op['home'], op)
    pg.screenshot(path=os.path.join(SHOTS, 'v381_hotfix_default200_pin.png'))
    pg.evaluate("() => { document.getElementById('v381OwnerPinIssue').click(); }"); pg.wait_for_timeout(300)
    hint = J(pg, "() => (document.getElementById('v381OwnerPinHint') || {}).textContent || ''")
    code = ''.join(ch for ch in hint if ch.isdigit())[:6]
    check('②-2 [테스트 PIN 발급] → 6자리 PIN 표시', len(code) == 6 and '테스트 PIN' in hint, hint)
    pg.fill('#v381OwnerPin', code); pg.click('#v381OwnerPinGo'); pg.wait_for_timeout(1400)
    oh = J(pg, """() => JSON.stringify({
      head: (document.querySelector('#v381OwnerModal .v381Head b') || {}).textContent || '',
      shop: (document.querySelector('#v381OwnerModal .v381OwnerCard b') || {}).textContent || '',
      tier: (document.querySelector('#v381OwnerModal .v381Tier') || {}).textContent || '',
      date: (document.getElementById('v381OwnerDate') || {}).value || '',
      slots: document.querySelectorAll('#v381OwnerModal .v381SlotRow').length,
      days: document.querySelectorAll('#v381OwnerModal .v381DayBtn').length,
      err: (document.getElementById('v381OwnerErr') || {}).textContent || '',
      bkTab: (document.getElementById('v381OwnerTabBookings') || {}).textContent || ''
    })""")
    check('②-3 6자리 PIN 입력 → [오너 모드 시작] → POST /owner/claim 가짜 200 이어도 로컬 폴백으로 오너 홈 진입 — 오너 모드 · Lek Massage · 1호점 · 7일 스트립 · 슬롯(로컬 시간표)',
          oh['head'] == '오너 모드 · Lek Massage' and oh['shop'] == 'Lek Massage' and '1호점' in oh['tier']
          and oh['date'] != '' and oh['slots'] >= 3 and oh['days'] == 7 and '예약 요청' in oh['bkTab'] and oh['err'] == '', oh)
    pg.screenshot(path=os.path.join(SHOTS, 'v381_hotfix_default200_owner.png'))
    # 시간표 저장 · 예약 요청 목록도 가짜 200 방어로 로컬에서 동작
    pg.evaluate("() => { document.getElementById('v381OwnerAddSlot').click(); }"); pg.wait_for_timeout(350)
    pg.evaluate("() => { var rows = document.querySelectorAll('#v381OwnerModal .v381SlotRow'); var r = rows[rows.length - 1]; r.querySelector('.v381SlotTime').value = '20:00'; r.querySelector('.v381SlotCap').value = '4'; }")
    pg.click('#v381OwnerSave'); pg.wait_for_timeout(1000)
    sv = J(pg, """() => { var sc = JSON.parse(localStorage.getItem('jb381_schedules_v1') || '{}'); var d = document.getElementById('v381OwnerDate').value; var day = (sc.shp_bkk_001 || {})[d] || { slots: [] }; return JSON.stringify({
      note: (document.getElementById('v381OwnerNote') || {}).textContent || '', saved: day.slots.map(function (s) { return s.time + ':' + s.capacity; }) }); }""")
    check('②-4 시간표 저장(PUT /owner/shops/:shopId/schedule 가짜 200) → 로컬 저장 성공 · 「저장했어요」 · 20:00:4 반영',
          '저장했어요' in sv['note'] and '20:00:4' in sv['saved'], sv)
    pg.evaluate("() => { document.getElementById('v381OwnerTabBookings').click(); }"); pg.wait_for_timeout(900)
    bks = J(pg, """() => JSON.stringify({
      items: document.querySelectorAll('#v381OwnerModal .v381OwnerBk').length,
      acts: Array.from(document.querySelectorAll('#v381OwnerModal .v381OwnerBk [data-v381-act=\"ownerBk\"]')).map(function (x) { return x.textContent; })
    })""")
    check('②-5 예약 요청 탭(GET /owner/shops/:shopId/bookings 가짜 200) → 로컬 시드 예약 3건 · [승인] 버튼 표시',
          bks['items'] == 3 and any('승인' in a for a in bks['acts']), bks)
    pg.evaluate("() => { var b = document.querySelector('#v381OwnerModal .v381OwnerBk[data-bk=\"bk_seed_001\"] [data-act2=\"approve\"]'); if (b) b.click(); }"); pg.wait_for_timeout(1000)
    ap = J(pg, "() => { var bk = JSON.parse(localStorage.getItem('jb381_bookings_v1') || '{}').items.filter(function (b) { return b.bookingId === 'bk_seed_001'; })[0]; return JSON.stringify({ status: bk && bk.status, note: (document.getElementById('v381OwnerNote') || {}).textContent || '' }); }")
    check('②-6 [승인](POST /bookings/:id/action 가짜 200) → 로컬 폴백으로 approved · 안내 문구', ap['status'] == 'approved' and '승인' in ap['note'], ap)
    pg.evaluate("() => { document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]').click(); }"); pg.wait_for_timeout(300)
    # 예약 탭도 가짜 200 방어로 로컬 시드 6곳
    pg.evaluate("() => { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg.wait_for_timeout(1400)
    bt = J(pg, """() => JSON.stringify({
      root: !!document.getElementById('v381BookRoot'),
      shops: document.querySelectorAll('#v381BkShops .v381ShopCard').length,
      first: (document.querySelector('#v381BkShops .v381ShopCard b') || {}).textContent || ''
    })""")
    check('②-7 예약 탭(GET /shops 가짜 200) → 로컬 시드 업체 6곳 표시 (가짜 200 을 빈 목록 성공으로 오판하지 않음)', bt['root'] and bt['shops'] == 6 and bt['first'] == 'Lek Massage', bt)
    pg.screenshot(path=os.path.join(SHOTS, 'v381_hotfix_default200_booking.png'))
    check('② pageerror 0', errs == [], errs[:4])
    ctx.close()
    browser.close()

print('\n============================================================')
print('결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILED:
    print('실패 목록:')
    for f in FAILED: print(' - ' + f)
sys.exit(1 if FAIL else 0)
