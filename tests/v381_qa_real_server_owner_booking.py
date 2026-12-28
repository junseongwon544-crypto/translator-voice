#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v381 실서버 연결(오너·예약) 통합 검증 — Playwright
   · 예시/시드 0건: 모듈에 SEED_SHOPS·하드코딩 업체 없음 · GET /shops 빈 목록 → "아직 등록된 업체가 없어요" + 오너 모드 등록 안내
   · 1인 검수 전체 사이클 (같은 계정 = 오너 + 유저, 실서버 v378 API 를 그대로 흉내 내는 인페이지 목):
       ① 오너 모드 → 내 가게 등록 · 테스트 PIN 발급 → 6자리 PIN → claim → 오너 홈
       ② 기본 정보(사진 dataURL 축소 1장 · 글 · 위치 · 평균 답장 · 취소/노쇼) 저장
       ③ 자유 섹션: 추천 섹션 1탭 채우기(마사지·스파·네일) → 섹션 OFF/ON · 품목 편집 → 저장
       ④ 섹션별 달력 → 시간 슬롯 추가/채우기 → 저장
       ⑤ [유저 화면으로 미리 보기]: 사진 → 소개 글 → 위치·안내(지도·주소 복사·택시 그랩/볼트) → [예약하기]
          → 섹션 탭(활성만) → 달력 → 시간 칩(잔여) → 인원 → 품목 → 종료 시간·최종 금액(현지 통화+원화 약+프리미엄 할인가+현장 결제)
          → 요청 메모 → [예약하기] → 예약 전용 1:1 방(명함 카드 + 예약 요청 카드) 자동 열림
       ⑥ 방에서 유저 메시지 → 닫고 [오너 모드로 돌아가기] → 예약 수신함: 유저 디지털 명함 · [답장하기] · [대안 제안] · [거절] · [승낙]
       ⑦ [승낙] → 자동 확정 카드(예약번호·가게명·섹션·날짜·시간·종료·인원·품목·최종금액·현지어 주소·지도·택시) 발송 확인
       ⑧ 유저 화면 내 예약: [예약 취소] → 자리 복구(reserved 0) · 상태 취소됨
   실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v381_qa_real_server_owner_booking.py
"""
import json
import os
import subprocess
import sys
import tempfile

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD = os.path.join(ROOT, 'modules', 'v381-booking.js')
ASSET_MOD = os.path.join(ROOT, 'android/app/src/main/assets/modules/v381-booking.js')
INDEX = os.path.join(ROOT, 'index.html')
SHOTS = '/workspace/work/v381-shots'
os.makedirs(SHOTS, exist_ok=True)
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'

PASS = 0
FAIL = 0
FAILED = []


def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1
        print('  OK   ' + name)
    else:
        FAIL += 1
        FAILED.append(name)
        print('  FAIL ' + name + ('   ' + str(detail)[:700] if detail != '' else ''))


def sha(p):
    import hashlib
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


M = open(MOD, encoding='utf-8').read()

print('\n[⓪ 정적 — 예시 데이터 0건 · 실서버 연결 · 미러]')
check('⓪-1 하드코딩 시드 제거 — SEED_SHOPS 없음 · 모듈에 "Lek Massage" 문자열 없음', 'SEED_SHOPS' not in M and 'Lek Massage' not in M)
check('⓪-2 실서버 API_BASE = https://june-bee-ai.junseongwon544.workers.dev', "API_BASE = 'https://june-bee-ai.junseongwon544.workers.dev'" in M)
for ep in ("'/owner/pin/issue'", "'/owner/claim'", "'/owner/me'", "'/owner/shop'", "'/shops?city='", "'/shops/' + enc(shopId) + '/schedule?sectionId='",
           "'/owner/schedule'", "'/bookings'", "'/bookings/mine?status='", "'/owner/bookings?shopId='", "'/bookings/' + enc(id) + '/action'",
           "'/booking-rooms/' + enc(roomId) + '/messages'", "'/ch3/schedule'", "'/ch3/rooms/' + enc(p.roomId) + '/schedule'"):
    check('⓪-3 실서버 경로 ' + ep, ep in M)
check('⓪-4 빈 상태 문구 "아직 등록된 업체가 없어요" + 오너 모드 등록 안내 버튼', '아직 등록된 업체가 없어요' in M and '오너 모드로 가게 등록하기' in M)
check('⓪-5 오너 기능: 테스트 PIN 발급 · 사진 5장 · 추천 섹션 1탭(마사지·스파·네일) · 자유 섹션/품목 · 달력 · 수신함 · 미리 보기 전환',
      '내 가게 등록 · 테스트 PIN 발급' in M and 'BK_MAX_PHOTOS' not in M and 'photos.length < 5' in M and '추천 섹션 1탭 채우기 (마사지 · 스파 · 네일)' in M
      and 'ownerRecFill' in M and 'ownerCalDay' in M and 'ownerBkAct' in M and 'ownerEnterPreview' in M and 'ownerBackFromPreview' in M)
check('⓪-6 유저 기능: 거리·지역명 · [지도 보기] · [구글 지도 보기 · 길찾기] · [현지어 주소 복사] · [택시 호출 · 그랩] · [택시 호출 · 볼트] · 현장 결제 · 지금 결제 없음',
      'distLabel(' in M and '지도 보기' in M and '구글 지도 보기 · 길찾기' in M and '현지어 주소 복사' in M and '택시 호출 · 그랩' in M and '택시 호출 · 볼트' in M and '현장 결제 · 지금 결제 없음' in M)
check('⓪-7 확정 카드(예약번호 · 현지어 주소 · 구글 지도 길찾기 · 택시 호출 · 그랩/볼트) · 7일 읽기 전용 문구', 'booking_confirm' in M and 'cardCopyAddr' in M and 'cardMap' in M and 'cardGrab' in M and 'cardBolt' in M and '종료 후 7일이 지나 읽기 전용' in M)
check('⓪-8 modules ↔ android assets SHA-256 일치 (%s)' % sha(MOD)[:16], sha(MOD) == sha(ASSET_MOD))

BRIDGE = r"""
(() => {
  window.__vib=[]; try{ navigator.vibrate=function(p){ window.__vib.push(p); return true; }; }catch(e){}
  const base = {
    ping: () => 'ok', isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isIgnoringBatteryOptimizations: () => true,
    loadAllPrefs: () => '{}', savePref: () => true, appToken: () => 'apptok_v381real',
    beechatNotifMode: () => 'sound', beechatNotifSound: () => 'clean', beechatAllNotify: () => true, beechatGoogleClientId: () => '',
    beechatFcmToken: () => '', beechatPushDrain: () => '[]', getAudioDiag: () => '{}',
    hasNotificationPermission: () => true, requestNotificationPermission: () => true, hapticFeedback: () => true,
    openExternal: (u) => { try { (window.__opened = window.__opened || []).push(String(u)); } catch(e){} return true; }
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok: true, tts: true, sr: true, translate: true };
  window.__jb375GateBypass = 1;
})();
"""

INIT = ("try{localStorage.setItem('ui_lang_v1','ko');"
        "localStorage.setItem('jb_ch3_session','sess_v381_real_0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcd');"
        "localStorage.setItem('jb318_tier','premium');"
        "localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');"
        "localStorage.setItem('jb265_first_seen_v1','1');localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');"
        "localStorage.setItem('jb342_qr_hint_v1','1');}catch(e){}")

# 인페이지 상태형 v378 API 모의 서버 (워커 ch3.js 예약 섹션과 같은 응답 규격)
MOCK_JS = r"""
() => {
  var ME = 'ac_me';
  var st = window.__MOCK = { shops: {}, index: [], pins: {}, pinCode: '482913', claimed: false, sched: {}, bookings: {}, order: [], rooms: {}, broom: {}, smsgs: {}, calls: [] };
  function now(){ return Date.now(); }
  function pad2(n){ return (n<10?'0':'')+n; }
  function addMin(t, m){ var x=(Number(t.slice(0,2))*60+Number(t.slice(3,5))+Number(m||0))%1440; return pad2(Math.floor(x/60))+':'+pad2(x%60); }
  function rid(pre){ var s=''; for(var i=0;i<14;i++) s+='0123456789abcdef'[Math.floor(Math.random()*16)]; return pre+s; }
  function J(o, s){ return new Response(JSON.stringify(o), { status: s || 200, headers: { 'Content-Type': 'application/json' } }); }
  function shopObj(id){
    return st.shops[id] || { shopId: id, ownerUid: ME, name: '내 가게', category: 'massage', region: '', city: '', address: '', localAddress: '', landmark: '', lat: null, lng: null, mapUrl: '', description: '', photos: [], avgReplyMinutes: 0, cancelPolicy: '', noShowNotice: '', couponText: '', sections: [], status: 'active', tier: 'general', ratingAvg: 0, ratingCount: 0, createdAt: now(), updatedAt: now() };
  }
  function view(s, mode){
    var out = { shopId: s.shopId, name: s.name, region: s.region, city: s.region, category: s.category, address: s.address, localAddress: s.localAddress, landmark: s.landmark, lat: s.lat, lng: s.lng, mapUrl: s.mapUrl, description: s.description, avgReplyMinutes: s.avgReplyMinutes, cancelPolicy: s.cancelPolicy, noShowNotice: s.noShowNotice, couponText: s.couponText, status: s.status, tier: s.tier, ratingAvg: 0, ratingCount: 0, photoCount: (s.photos||[]).length, createdAt: s.createdAt, updatedAt: s.updatedAt };
    var secs = s.sections || [];
    out.sections = mode === 'owner' ? JSON.parse(JSON.stringify(secs)) : JSON.parse(JSON.stringify(secs.filter(function(x){ return x && x.enabled !== false; })));
    if (mode === 'owner' || mode === 'detail') out.photos = (s.photos || []).slice(); else out.cover = (s.photos || [])[0] || '';
    return out;
  }
  function findSec(s, id){ var ss = s.sections || []; for (var i=0;i<ss.length;i++) if (ss[i].id === id) return ss[i]; return null; }
  function appendMsg(roomId, m){ if (!st.broom[roomId]) st.broom[roomId] = { seq: 0, messages: [] }; var r = st.broom[roomId]; r.seq++; m.id = 'bm_' + rid(''); m.seq = r.seq; m.at = now(); r.messages.push(m); return m; }
  function bview(b){
    var o = JSON.parse(JSON.stringify(b));
    return o;
  }
  function pkey(shopId, secId, date){ return shopId + '|' + secId + '|' + date; }
  function keyFor(shopId, secId, date){
    for (var k in st.sched) { var a = k.split('|'); if (a[0]===shopId && a[1]===secId && a[2]===date) return k; }
    return pkey(shopId, secId, date);
  }
  function nextDaysFrom(from, n){ var p = from.split('-'); var d = new Date(Number(p[0]), Number(p[1])-1, Number(p[2])); var out=[]; for (var i=0;i<=n;i++){ var x=new Date(d.getFullYear(), d.getMonth(), d.getDate()+i); out.push(x.getFullYear()+'-'+pad2(x.getMonth()+1)+'-'+pad2(x.getDate())); } return out; }
  function daysBetween(a, b){ var pa=a.split('-'), pb=b.split('-'); return Math.round((new Date(Number(pb[0]),Number(pb[1])-1,Number(pb[2])) - new Date(Number(pa[0]),Number(pa[1])-1,Number(pa[2])))/86400000); }
  window.fetch = function(url, opt){
    var u = String(url); var method = ((opt && opt.method) || 'GET').toUpperCase();
    var body = {}; try { body = (opt && opt.body) ? JSON.parse(opt.body) : {}; } catch(e){}
    if (u.indexOf('june-bee-ai.junseongwon544.workers.dev') < 0) return Promise.resolve(J({}));
    var raw = u.replace('https://june-bee-ai.junseongwon544.workers.dev', '');
    var qi = raw.indexOf('?'); var p = (qi >= 0 ? raw.slice(0, qi) : raw).replace(/\/+$/, ''); var qs = qi >= 0 ? raw.slice(qi + 1) : '';
    function q(k){ var m = qs.match(new RegExp('(?:^|&)' + k + '=([^&]*)')); return m ? decodeURIComponent(m[1].replace(/\+/g, ' ')) : ''; }
    st.calls.push(method + ' ' + p);
    try {
      if (p === '/owner/pin/issue' && method === 'POST') {
        var sid = st.index[0]; if (!sid) { sid = 'shp_' + rid(''); st.shops[sid] = shopObj(sid); st.index.push(sid); }
        st.pins[st.pinCode] = sid;
        return Promise.resolve(J({ ok: true, code: st.pinCode, shopId: sid, exp: now() + 1800000 }));
      }
      if (p === '/owner/claim' && method === 'POST') {
        if (String(body.code) === st.pinCode && st.pins[st.pinCode]) { st.claimed = true; var s = st.shops[st.pins[st.pinCode]]; return Promise.resolve(J({ ok: true, owner: true, shop: view(s, 'owner') })); }
        return Promise.resolve(J({ ok: false, error: 'pin_invalid' }, 404));
      }
      if (p === '/owner/me' && method === 'GET') {
        if (!st.claimed || !st.index.length) return Promise.resolve(J({ ok: true, owner: false, shops: [] }));
        return Promise.resolve(J({ ok: true, owner: true, shops: st.index.map(function(id){ return view(st.shops[id], 'owner'); }) }));
      }
      if (p === '/owner/shop' && method === 'PUT') {
        var shop = st.shops[body.shopId]; if (!shop) return Promise.resolve(J({ ok: false, error: 'not_found' }, 404));
        if (!String(body.name || '').trim()) return Promise.resolve(J({ ok: false, error: 'bad_fields', field: 'name' }, 400));
        var txt = String(body.description || '') + ' ' + String(body.name || '');
        if (/\d{3}-\d{4}|kakao|카톡/i.test(txt)) return Promise.resolve(J({ ok: false, error: 'contact_not_allowed', message: '외부 연락처를 적으면 제휴 자격이 박탈될 수 있어요. 앱 안 디지털 명함으로 연락해 주세요.' }, 400));
        if ((body.photos || []).length > 5) return Promise.resolve(J({ ok: false, error: 'bad_fields', field: 'photos', detail: 'too_many' }, 400));
        var merged = Object.assign({}, shop, body); merged.city = merged.region || '';
        merged.lat = (body.lat === null || body.lat === '' || body.lat === undefined) ? null : Number(body.lat);
        merged.lng = (body.lng === null || body.lng === '' || body.lng === undefined) ? null : Number(body.lng);
        if (!merged.mapUrl && merged.lat !== null && merged.lng !== null) merged.mapUrl = 'https://www.google.com/maps?q=' + merged.lat + ',' + merged.lng;
        merged.updatedAt = now(); st.shops[shop.shopId] = merged;
        return Promise.resolve(J({ ok: true, shop: view(merged, 'owner') }));
      }
      if (p === '/shops' && method === 'GET') {
        var list = st.index.map(function(id){ return view(st.shops[id], 'list'); });
        return Promise.resolve(J({ ok: true, shops: list, count: list.length }));
      }
      var ms = p.match(/^\/shops\/([^\/]+)\/schedule$/);
      if (ms && method === 'GET') {
        var sid2 = decodeURIComponent(ms[1]); var sec = q('sectionId'); var from = q('from'), to = q('to');
        var n = daysBetween(from, to); var dds = nextDaysFrom(from, n); var out = [];
        for (var i=0;i<dds.length;i++){ var k = keyFor(sid2, sec, dds[i]); var rec = st.sched[k]; var sl = rec ? rec.slots.map(function(x){ return { time: x.time, capacity: x.capacity, reserved: x.reserved || 0, remaining: x.open === false ? 0 : Math.max(0, x.capacity - (x.reserved || 0)), open: x.open !== false }; }) : []; out.push({ date: dds[i], slots: sl }); }
        return Promise.resolve(J({ ok: true, shopId: sid2, sectionId: sec, from: from, to: to, days: out, updatedAt: now() }));
      }
      var mg = p.match(/^\/shops\/([^\/]+)$/);
      if (mg && method === 'GET') { var sh2 = st.shops[decodeURIComponent(mg[1])]; if (!sh2) return Promise.resolve(J({ ok: false, error: 'not_found' }, 404)); return Promise.resolve(J({ ok: true, shop: view(sh2, 'detail') })); }
      if (p === '/owner/schedule' && method === 'PUT') {
        var sh3 = st.shops[body.shopId]; if (!sh3) return Promise.resolve(J({ ok: false, error: 'not_found' }, 404));
        if (!findSec(sh3, body.sectionId)) return Promise.resolve(J({ ok: false, error: 'bad_fields', field: 'sectionId' }, 400));
        for (var di=0; di<(body.dates || []).length; di++) {
          var dd = body.dates[di]; var k3 = pkey(body.shopId, body.sectionId, dd.date); var old = st.sched[k3] ? st.sched[k3].slots : []; var seen = {};
          for (var j=0; j<dd.slots.length; j++) {
            var ns = dd.slots[j]; var os = null; for (var z=0; z<old.length; z++) if (old[z].time === ns.time) os = old[z];
            var res = os ? (os.reserved || 0) : 0; seen[ns.time] = 1;
            if (Number(ns.capacity) < res) return Promise.resolve(J({ ok: false, error: 'bad_fields', field: 'capacity' }, 400));
          }
          for (var z2=0; z2<old.length; z2++) if (!seen[old[z2].time] && (old[z2].reserved || 0) > 0) return Promise.resolve(J({ ok: false, error: 'conflict', detail: 'slot_has_reservations' }, 409));
          var slotsOut = dd.slots.map(function(x){ var o2 = null; for (var z3=0; z3<old.length; z3++) if (old[z3].time === x.time) o2 = old[z3]; return { time: x.time, capacity: Number(x.capacity), reserved: o2 ? (o2.reserved || 0) : 0, open: x.open !== false }; });
          st.sched[k3] = { shopId: body.shopId, sectionId: body.sectionId, date: dd.date, slots: slotsOut, updatedAt: now() };
        }
        return Promise.resolve(J({ ok: true, shopId: body.shopId, sectionId: body.sectionId, savedDays: (body.dates || []).length, days: [] }));
      }
      if (p === '/bookings' && method === 'POST') {
        var sh4 = st.shops[body.shopId]; if (!sh4) return Promise.resolve(J({ ok: false, error: 'not_found' }, 404));
        var sec4 = findSec(sh4, body.sectionId); if (!sec4) return Promise.resolve(J({ ok: false, error: 'bad_fields', field: 'sectionId' }, 400));
        if (sec4.enabled === false) return Promise.resolve(J({ ok: false, error: 'section_closed' }, 409));
        var it = null; for (var z4=0; z4<(sec4.items || []).length; z4++) if (sec4.items[z4].id === body.itemId) it = sec4.items[z4];
        if ((sec4.items || []).length && !it) return Promise.resolve(J({ ok: false, error: 'bad_fields', field: 'itemId' }, 400));
        var k4 = keyFor(body.shopId, body.sectionId, body.date); var rec4 = st.sched[k4]; var sl4 = null; if (rec4) for (var z5=0; z5<rec4.slots.length; z5++) if (rec4.slots[z5].time === body.time) sl4 = rec4.slots[z5];
        if (!sl4 || sl4.open === false) return Promise.resolve(J({ ok: false, error: 'slot_closed' }, 409));
        if ((sl4.capacity - (sl4.reserved || 0)) < body.partySize) return Promise.resolve(J({ ok: false, error: 'slot_full' }, 409));
        for (var bk in st.bookings) { var eb = st.bookings[bk]; if (eb.userUid === ME && eb.shopId === body.shopId && eb.date === body.date && eb.time === body.time && ['requested', 'counter_proposed', 'approved'].indexOf(eb.status) >= 0) return Promise.resolve(J({ ok: false, error: 'conflict', detail: 'duplicate_request' }, 409)); }
        var bid = 'bk_' + rid(''); var roomId = 'br_' + rid(''); var nw = now();
        var quote = it ? !!it.quoteOnly : false; var unit = it ? (quote ? 0 : Number(it.price) || 0) : 0; var dmin = it ? Number(it.durationMin) || 0 : 0;
        var b = { bookingId: bid, bookingNo: 'JB-' + bid.slice(-6).toUpperCase(), shopId: sh4.shopId, shopName: sh4.name, ownerUid: sh4.ownerUid, userUid: ME, shopRegion: sh4.region, shopAddress: sh4.address, localAddress: sh4.localAddress, shopMapUrl: sh4.mapUrl, shopLat: sh4.lat, shopLng: sh4.lng, shopLandmark: sh4.landmark, sectionId: sec4.id, sectionName: sec4.name, itemId: it ? it.id : '', itemName: it ? it.name : '', durationMin: dmin, unitPrice: unit, currency: it ? it.currency : 'THB', totalPrice: quote ? 0 : unit * body.partySize, quoteOnly: quote, date: body.date, time: body.time, endTime: dmin ? addMin(body.time, dmin) : body.time, partySize: body.partySize, memo: body.memo || '', userCard: body.userCard || null, status: 'requested', roomId: roomId, proposedDate: '', proposedTime: '', proposedNote: '', createdAt: nw, updatedAt: nw, decidedAt: 0, closedAt: 0 };
        st.bookings[bid] = b; st.order.unshift(bid);
        st.rooms[roomId] = { roomId: roomId, bookingId: bid, shopId: sh4.shopId, shopName: sh4.name, ownerUid: sh4.ownerUid, userUid: ME, status: 'requested', createdAt: nw, closedAt: 0 };
        appendMsg(roomId, { from: ME, role: 'user', type: 'user_card', card: body.userCard });
        appendMsg(roomId, { from: ME, role: 'user', type: 'booking_request', card: { bookingId: bid, bookingNo: b.bookingNo, shopName: sh4.name, sectionId: sec4.id, sectionName: sec4.name, itemId: b.itemId, itemName: b.itemName, durationMin: dmin, unitPrice: unit, currency: b.currency, totalPrice: b.totalPrice, quoteOnly: quote, date: b.date, time: b.time, endTime: b.endTime, partySize: b.partySize, memo: b.memo, userCard: b.userCard, localAddress: sh4.localAddress, mapUrl: sh4.mapUrl } });
        return Promise.resolve(J({ ok: true, booking: bview(b), roomId: roomId, push: 'none' }));
      }
      if (p === '/bookings/mine' && method === 'GET') {
        var items = st.order.map(function(id){ return st.bookings[id]; }).filter(function(x){ return x.userUid === ME; });
        return Promise.resolve(J({ ok: true, items: items.map(bview), count: items.length }));
      }
      if (p === '/owner/bookings' && method === 'GET') {
        var items2 = st.order.map(function(id){ return st.bookings[id]; });
        return Promise.resolve(J({ ok: true, items: items2.map(bview), count: items2.length }));
      }
      var ma = p.match(/^\/bookings\/([^\/]+)\/action$/);
      if (ma && method === 'POST') {
        var bb = st.bookings[decodeURIComponent(ma[1])]; if (!bb) return Promise.resolve(J({ ok: false, error: 'not_found' }, 404));
        var act = String(body.action || ''); var nw2 = now();
        function baseCard(extra){ return Object.assign({ bookingId: bb.bookingId, bookingNo: bb.bookingNo, shopName: bb.shopName, sectionName: bb.sectionName, itemName: bb.itemName, durationMin: bb.durationMin, date: bb.date, time: bb.time, endTime: bb.endTime, partySize: bb.partySize, unitPrice: bb.unitPrice, currency: bb.currency, totalPrice: bb.totalPrice, quoteOnly: bb.quoteOnly, memo: bb.memo, address: bb.localAddress || bb.shopAddress || '', addressMain: bb.shopAddress || '', localAddress: bb.localAddress || '', mapUrl: bb.shopMapUrl || '', lat: bb.shopLat, lng: bb.shopLng, landmark: bb.shopLandmark || '', taxiAddress: bb.localAddress || bb.shopAddress || '' }, extra || {}); }
        if (act === 'accept') {
          if (bb.status !== 'requested' && bb.status !== 'counter_proposed') return Promise.resolve(J({ ok: false, error: 'conflict', detail: 'bad_transition' }, 409));
          var srec = st.sched[keyFor(bb.shopId, bb.sectionId, bb.date)]; var ssl = null; for (var z6=0; z6<srec.slots.length; z6++) if (srec.slots[z6].time === bb.time) ssl = srec.slots[z6];
          if (!ssl || ssl.open === false) return Promise.resolve(J({ ok: false, error: 'slot_closed' }, 409));
          if ((ssl.capacity - (ssl.reserved || 0)) < bb.partySize) return Promise.resolve(J({ ok: false, error: 'slot_full' }, 409));
          ssl.reserved = (ssl.reserved || 0) + bb.partySize;
          bb.status = 'approved'; bb.decidedAt = nw2; bb.updatedAt = nw2; st.rooms[bb.roomId].status = 'approved';
          appendMsg(bb.roomId, { from: bb.ownerUid, role: 'owner', type: 'booking_confirm', card: baseCard({ message: body.message || '', title: '예약 확정' }) });
          return Promise.resolve(J({ ok: true, booking: bview(bb), roomId: bb.roomId, push: 'none' }));
        }
        if (act === 'suggest') {
          if (bb.status !== 'requested' && bb.status !== 'counter_proposed') return Promise.resolve(J({ ok: false, error: 'conflict', detail: 'bad_transition' }, 409));
          var ps = st.sched[keyFor(bb.shopId, bb.sectionId, body.proposedDate)]; var psl = null; if (ps) for (var z7=0; z7<ps.slots.length; z7++) if (ps.slots[z7].time === body.proposedTime) psl = ps.slots[z7];
          if (!psl || psl.open === false) return Promise.resolve(J({ ok: false, error: 'bad_fields', field: 'proposedTime', detail: 'proposed_slot_closed' }, 400));
          bb.proposedDate = body.proposedDate; bb.proposedTime = body.proposedTime; bb.proposedNote = body.message || ''; bb.status = 'counter_proposed'; bb.updatedAt = nw2; st.rooms[bb.roomId].status = 'counter_proposed';
          appendMsg(bb.roomId, { from: bb.ownerUid, role: 'owner', type: 'booking_suggest', card: baseCard({ proposedDate: body.proposedDate, proposedTime: body.proposedTime, message: body.message || '', title: '다른 시간 제안' }) });
          return Promise.resolve(J({ ok: true, booking: bview(bb), roomId: bb.roomId, push: 'none' }));
        }
        if (act === 'reject') {
          if (bb.status !== 'requested' && bb.status !== 'counter_proposed') return Promise.resolve(J({ ok: false, error: 'conflict', detail: 'bad_transition' }, 409));
          bb.status = 'rejected'; bb.closedAt = nw2; bb.updatedAt = nw2; st.rooms[bb.roomId].status = 'rejected'; st.rooms[bb.roomId].closedAt = nw2;
          appendMsg(bb.roomId, { from: bb.ownerUid, role: 'owner', type: 'booking_reject', text: body.message || '죄송하지만 이번 예약은 어려워요.', card: baseCard({ message: body.message || '', title: '예약 거절' }) });
          return Promise.resolve(J({ ok: true, booking: bview(bb), roomId: bb.roomId, push: 'none' }));
        }
        if (act === 'cancel') {
          if (['requested', 'counter_proposed', 'approved'].indexOf(bb.status) < 0) return Promise.resolve(J({ ok: false, error: 'conflict', detail: 'bad_transition' }, 409));
          if (bb.status === 'approved') { var r2 = st.sched[keyFor(bb.shopId, bb.sectionId, bb.date)]; for (var z8=0; z8<r2.slots.length; z8++) if (r2.slots[z8].time === bb.time) r2.slots[z8].reserved = Math.max(0, (r2.slots[z8].reserved || 0) - bb.partySize); }
          bb.status = 'cancelled'; bb.closedAt = nw2; bb.updatedAt = nw2; st.rooms[bb.roomId].status = 'cancelled'; st.rooms[bb.roomId].closedAt = nw2;
          appendMsg(bb.roomId, { from: ME, role: ME === bb.ownerUid ? 'owner' : 'user', type: 'booking_cancel', text: body.message || '예약을 취소했어요.', card: baseCard({ message: body.message || '', title: '예약 취소' }) });
          return Promise.resolve(J({ ok: true, booking: bview(bb), roomId: bb.roomId, push: 'none' }));
        }
        return Promise.resolve(J({ ok: false, error: 'bad_fields', field: 'action' }, 400));
      }
      var mr = p.match(/^\/booking-rooms\/([^\/]+)\/messages$/);
      if (mr) {
        var rido = decodeURIComponent(mr[1]); var room = st.rooms[rido]; if (!room) return Promise.resolve(J({ ok: false, error: 'not_found' }, 404));
        var bb2 = st.bookings[room.bookingId];
        if (method === 'GET') {
          var rec = st.broom[rido] || { seq: 0, messages: [] };
          var closed = ['rejected', 'cancelled', 'completed'].indexOf(bb2.status) >= 0;
          var readOnly = !!(closed && bb2.closedAt && (now() - bb2.closedAt) > 7 * 86400000);
          return Promise.resolve(J({ ok: true, roomId: rido, bookingId: room.bookingId, shopId: room.shopId, shopName: room.shopName, status: bb2.status, closed: closed, readOnly: readOnly, closedAt: bb2.closedAt || 0, role: ME === room.ownerUid ? 'owner' : 'user', seq: rec.seq, messages: rec.messages, booking: bview(bb2) }));
        }
        if (method === 'POST') {
          var mm = appendMsg(rido, { from: ME, role: ME === room.ownerUid ? 'owner' : 'user', type: 'text', text: body.text });
          return Promise.resolve(J({ ok: true, roomId: rido, message: mm, seq: mm.seq, push: 'none' }));
        }
      }
      if (p === '/ch3/schedule' && method === 'GET') return Promise.resolve(J({ ok: true, roomId: '', items: [], count: 0, serverTime: now() }));
      if (p === '/ch3/schedule' && method === 'POST') { var id2 = 'sm_' + rid(''); st.smsgs[id2] = { id: id2, roomId: 'dm_ac_me_ac_friend', targetUid: body.targetUid, text: body.text, sendAt: body.sendAt, autoTranslate: !!body.autoTranslate, status: 'pending', createdAt: now() }; return Promise.resolve(J({ ok: true, roomId: 'dm_ac_me_ac_friend', scheduled: st.smsgs[id2] })); }
      if (p.indexOf('/ch3/schedule/') === 0 && method === 'DELETE') { var id3 = p.split('/').pop(); if (st.smsgs[id3]) { st.smsgs[id3].status = 'cancelled'; return Promise.resolve(J({ ok: true, id: id3, cancelled: true })); } return Promise.resolve(J({ ok: false, error: 'not_found' }, 404)); }
      return Promise.resolve(J({ ok: false, error: 'not_found' }, 404));
    } catch (e) { return Promise.resolve(J({ ok: false, error: 'mock_error', message: String(e && e.message || e) }, 500)); }
  };
  return 'ok';
}
"""

with sync_playwright() as p:
    env = dict(os.environ)
    env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None,
                                args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--allow-file-access-from-files'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Seoul')
    ctx.add_init_script(BRIDGE)
    ctx.add_init_script(INIT)

    def handler(route):
        u = route.request.url
        if u.startswith('file://'):
            route.continue_()
            return
        route.fulfill(status=200, content_type='application/json', body='{}')

    ctx.route('**/*', handler)
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + INDEX)
    pg.wait_for_timeout(4200)
    pg.evaluate(MOCK_JS)
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.7300, lng: 100.5600 }; }")

    def J(js, arg=None):
        r = pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)
        try:
            return json.loads(r)
        except Exception:
            return r

    # =====================================================================
    print('\n[① 빈 상태 — 시드 0건 · 실서버 GET /shops 빈 목록]')
    # =====================================================================
    pg.evaluate("() => { window.jbOpenMessenger({ tab: 'friends' }); }")
    pg.wait_for_timeout(1300)
    pg.evaluate("() => { var t = document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]'); if (t) t.click(); }")
    pg.wait_for_timeout(1300)
    e1 = J("""() => JSON.stringify({
      root: !!document.getElementById('v381BookRoot'),
      empty: (document.getElementById('v381BkEmpty') || {}).innerText || '',
      goOwner: !!document.getElementById('v381BkGoOwner'),
      cards: document.querySelectorAll('#v381BkShops .v381ShopCard').length,
      mapBtn: (document.getElementById('v381BkMapBtn') || {}).textContent || '',
      calls: (window.__MOCK || {}).calls || []
    })""")
    check('①-1 예약 탭 첫 화면 빈 상태 — "아직 등록된 업체가 없어요" + [오너 모드로 가게 등록하기] · 카드 0개',
          e1['root'] and '아직 등록된 업체가 없어요' in e1['empty'] and e1['goOwner'] and e1['cards'] == 0 and '지도 보기' in e1['mapBtn'], e1)
    check('①-2 실서버 GET /shops 호출됨 (로컬 시드 폴백 없음)', 'GET /shops' in e1['calls'], e1['calls'][:6])
    pg.screenshot(path=os.path.join(SHOTS, 'v381_real_empty.png'))

    # =====================================================================
    print('\n[② 오너 모드 — 내 가게 등록 · 테스트 PIN 발급 → claim → 가게 정보(사진·글·위치·안내) 저장]')
    # =====================================================================
    pg.evaluate("() => { document.getElementById('v381BkGoOwner').click(); }")
    pg.wait_for_timeout(1000)
    o1 = J("""() => JSON.stringify({
      open: (function(){ var m = document.getElementById('v381OwnerModal'); return !!(m && !m.hidden); })(),
      pin: !!document.getElementById('v381OwnerPin'),
      issueBtn: (document.getElementById('v381OwnerPinIssue') || {}).textContent || '',
      text: (document.getElementById('v381OwnerModal') || {}).innerText || ''
    })""")
    check('②-1 오너 모드 PIN 화면 — 6자리 PIN 입력 + [내 가게 등록 · 테스트 PIN 발급] 버튼(실서버 POST /owner/pin/issue)', o1['open'] and o1['pin'] and '테스트 PIN 발급' in o1['issueBtn'] and '오너 모드 시작' in o1['text'], o1)
    pg.evaluate("() => { document.getElementById('v381OwnerPinIssue').click(); }")
    pg.wait_for_timeout(700)
    hint = J("() => (document.getElementById('v381OwnerPinHint') || {}).textContent || ''")
    code = ''.join(ch for ch in hint if ch.isdigit())[:6]
    check('②-2 [내 가게 등록 · 테스트 PIN 발급] → 서버 발급 6자리 PIN 표시(482913)', code == '482913' and '발급된 PIN' in hint, hint)
    pg.evaluate("() => { document.getElementById('v381OwnerPinGo').click(); }")
    pg.wait_for_timeout(1100)
    o2 = J("""() => JSON.stringify({
      head: (document.querySelector('#v381OwnerModal .v381Head b') || {}).textContent || '',
      name: (document.getElementById('v381OBName') || {}).value || '',
      tabs: Array.from(document.querySelectorAll('#v381OwnerModal .v381Tab')).map(function(x){ return x.textContent; }),
      preview: (document.getElementById('v381OwnerPreviewBtn') || {}).textContent || ''
    })""")
    check('②-3 PIN claim → 오너 홈(기본 정보 탭) + 탭 4개(기본 정보·섹션·품목 / 시간표 / 예약) + [유저 화면으로 미리 보기]',
          '오너 모드' in o2['head'] and o2['name'] == '내 가게' and len(o2['tabs']) == 4 and o2['preview'] == '유저 화면으로 미리 보기' and any('섹션' in t for t in o2['tabs']), o2)

    # 사진 1장 (작은 PNG → canvas 축소 → dataURL) + 기본 정보 입력
    png_path = os.path.join(tempfile.gettempdir(), 'v381_test_shop.png')
    try:
        from PIL import Image
        im = Image.new('RGB', (1200, 800), (240, 200, 120))
        im.save(png_path)
    except Exception:
        import base64
        open(png_path, 'wb').write(base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAFgwJ/lV2zXAAAAABJRU5ErkJggg=='))
    pg.set_input_files('#v381PhotoInput', png_path)
    pg.wait_for_timeout(1200)
    ph = J("""() => JSON.stringify({
      imgs: Array.from(document.querySelectorAll('#v381PhotoGrid .v381Photo')).map(function(x){ return String(x.src || '').slice(0, 30); }),
      add: !!document.getElementById('v381PhotoInput')
    })""")
    check('②-4 사진 추가 → 자동 축소(dataURL image/jpeg · 250KB 이하) 미리보기 1장 · 5장 미만이라 추가 버튼 유지',
          len(ph['imgs']) == 1 and str(ph['imgs'][0]).startswith('data:image/jpeg') and ph['add'], ph)

    pg.fill('#v381OBName', 'Lek Massage')
    pg.fill('#v381OBDesc', '타이 전통 마사지와 아로마, 스파를 한곳에서. 예약은 BeeChat 예약으로 받아요.')
    pg.fill('#v381OBRegion', 'Bangkok')
    pg.fill('#v381OBLandmark', '아속역 3번 출구 도보 5분')
    pg.fill('#v381OBAddress', '11/3 Sukhumvit Soi 11, Watthana, Bangkok 10110')
    pg.fill('#v381OBLocalAddress', '11/3 ซอยสุขุมวิท 11 เขตวัฒนา กรุงเทพฯ 10110')
    pg.fill('#v381OBLat', '13.7373')
    pg.fill('#v381OBLng', '100.5600')
    pg.fill('#v381OBAvgReply', '10')
    pg.fill('#v381OBCancelPolicy', '방문 2시간 전 무료 취소')
    pg.fill('#v381OBNoshow', '15분 이상 지각 시 자동 취소')
    pg.fill('#v381OBCoupon', '프리미엄 회원 10% 할인')
    pg.evaluate("() => { document.getElementById('v381OBBasicSave').click(); }")
    pg.wait_for_timeout(900)
    b1 = J("""() => { var s = window.__MOCK.shops[window.__MOCK.index[0]]; return JSON.stringify({
      note: (document.getElementById('v381OwnerNote') || {}).textContent || '',
      name: s.name, region: s.region, desc: s.description, local: s.localAddress, landmark: s.landmark, lat: s.lat, lng: s.lng, mapUrl: s.mapUrl,
      avg: s.avgReplyMinutes, cancel: s.cancelPolicy, noshow: s.noShowNotice, coupon: s.couponText, photos: (s.photos || []).length, photo0: String((s.photos || [])[0] || '').slice(0, 22)
    }); }""")
    check('②-5 [가게 정보 저장] PUT /owner/shop → 저장 완료 문구 · 사진 1장(dataURL) · 글 · 위치 · 현지어 주소 · 랜드마크 · 평균 답장 · 취소/노쇼 · 쿠폰 저장',
          '가게 정보를 저장했어요' in b1['note'] and b1['name'] == 'Lek Massage' and b1['region'] == 'Bangkok' and '타이 전통' in b1['desc'] and 'สุขุมวิท' in b1['local'] and b1['landmark'] == '아속역 3번 출구 도보 5분'
          and b1['lat'] == 13.7373 and b1['lng'] == 100.56 and b1['mapUrl'].startswith('https://www.google.com/maps?q=') and b1['avg'] == 10 and b1['cancel'] == '방문 2시간 전 무료 취소' and b1['noshow'] == '15분 이상 지각 시 자동 취소' and b1['coupon'] == '프리미엄 회원 10% 할인'
          and b1['photos'] == 1 and b1['photo0'].startswith('data:image/jpeg'), b1)
    pg.screenshot(path=os.path.join(SHOTS, 'v381_real_owner_basic.png'))

    # =====================================================================
    print('\n[③ 자유 섹션 · 품목 — 추천 섹션 1탭 채우기 · OFF/ON · 품목 편집]')
    # =====================================================================
    pg.evaluate("() => { document.querySelector('#v381OwnerModal .v381Tab[data-tab=\"sections\"]').click(); }")
    pg.wait_for_timeout(500)
    s0 = J("() => JSON.stringify({ empty: (document.querySelector('#v381OwnerBody .v381Empty') || {}).textContent || '', rec: (document.getElementById('v381RecFillBtn') || {}).textContent || '', add: !!document.getElementById('v381SecAddBtn') })")
    check('③-1 섹션 탭 빈 상태 — 안내 + [추천 섹션 1탭 채우기 (마사지 · 스파 · 네일)] + [＋ 섹션 추가]', '아직 섹션이 없어요' in s0['empty'] and '마사지 · 스파 · 네일' in s0['rec'] and s0['add'], s0)
    pg.evaluate("() => { document.getElementById('v381RecFillBtn').click(); }")
    pg.wait_for_timeout(500)
    s1 = J("""() => JSON.stringify({
      chips: Array.from(document.querySelectorAll('#v381SecChips .v381SecChip')).map(function(x){ return x.textContent; }),
      items: document.querySelectorAll('#v381OwnerModal .v381ItemCard').length,
      note: (document.getElementById('v381OwnerNote') || {}).textContent || ''
    })""")
    check('③-2 추천 섹션 1탭 채우기 → 마사지·스파·네일 3섹션 + 마사지 품목 3개(이름·분·가격·통화 입력칸)', s1['chips'] == ['마사지', '스파', '네일'] and s1['items'] == 3 and '추천 섹션' in s1['note'], s1)
    pg.screenshot(path=os.path.join(SHOTS, 'v381_real_owner_sections.png'))
    # 두 번째 품목 이름/가격 편집 + 세 번째 섹션(네일) OFF
    pg.evaluate("""() => { var cards = document.querySelectorAll('#v381OwnerModal .v381ItemCard'); var c = cards[1];
      var nm = c.querySelector('.v381ItemName'); nm.value = '아로마 마사지 90분'; nm.dispatchEvent(new Event('change', { bubbles: true }));
      var pr = c.querySelector('.v381ItemPrice'); pr.value = '650'; pr.dispatchEvent(new Event('change', { bubbles: true }));
    }""")
    pg.evaluate("() => { var ch = Array.from(document.querySelectorAll('#v381SecChips .v381SecChip')); ch[2].click(); }")
    pg.wait_for_timeout(400)
    pg.evaluate("() => { var e = document.getElementById('v381OSecEnabled'); e.checked = false; e.dispatchEvent(new Event('change', { bubbles: true })); }")
    # 스파 섹션에 품목 추가
    pg.evaluate("() => { var ch = Array.from(document.querySelectorAll('#v381SecChips .v381SecChip')); ch[1].click(); }")
    pg.wait_for_timeout(400)
    pg.evaluate("() => { document.getElementById('v381ItemAddBtn').click(); }")
    pg.wait_for_timeout(400)
    pg.evaluate("""() => { var cards = document.querySelectorAll('#v381OwnerModal .v381ItemCard'); var c = cards[cards.length - 1];
      c.querySelector('.v381ItemName').value = '허브 스팀 스파 90분';
      c.querySelector('.v381ItemDur').value = '90';
      c.querySelector('.v381ItemPrice').value = '800';
    }""")
    pg.evaluate("() => { document.getElementById('v381OSecSave').click(); }")
    pg.wait_for_timeout(900)
    s2 = J("""() => { var s = window.__MOCK.shops[window.__MOCK.index[0]]; return JSON.stringify({
      note: (document.getElementById('v381OwnerNote') || {}).textContent || '',
      secs: s.sections.map(function(x){ return x.name + ':' + (x.enabled !== false ? 'ON' : 'OFF') + ':' + (x.items || []).length; }),
      item1: s.sections[0].items[1].name + '/' + s.sections[0].items[1].price,
      spaLast: s.sections[1].items[s.sections[1].items.length - 1].name + '/' + s.sections[1].items[s.sections[1].items.length - 1].durationMin + '/' + s.sections[1].items[s.sections[1].items.length - 1].price
    }); }""")
    check('③-3 품목 편집(아로마 650) · 네일 OFF · 스파에 품목 추가(90분 800) → 저장 → 서버 반영 (섹션 3 · 마사지 3 · 스파 3 · 네일 OFF 2)',
          '섹션 · 품목을 저장했어요' in s2['note'] and s2['secs'] == ['마사지:ON:3', '스파:ON:3', '네일:OFF:2'] and s2['item1'] == '아로마 마사지 90분/650' and s2['spaLast'] == '허브 스팀 스파 90분/90/800', s2)

    # =====================================================================
    print('\n[④ 섹션별 달력 → 시간표 편집]')
    # =====================================================================
    pg.evaluate("() => { document.querySelector('#v381OwnerModal .v381Tab[data-tab=\"schedule\"]').click(); }")
    pg.wait_for_timeout(1200)
    c1 = J("""() => JSON.stringify({
      secChips: Array.from(document.querySelectorAll('#v381OwnerBody .v381SecChip')).map(function(x){ return x.textContent + (x.classList.contains('on') ? '*' : ''); }),
      calDays: document.querySelectorAll('#v381OwnerCal .v381CalDay').length,
      hasDate: !!document.getElementById('v381OwnerSlots') || !!document.querySelector('#v381OwnerBody .v381Empty')
    })""")
    check('④-1 시간표 탭 — 섹션 칩(마사지 선택) + 달력(월 칸) · 활성 섹션 비활성도 편집 가능', c1['secChips'] == ['마사지*', '스파', '네일'] and c1['calDays'] >= 28, c1)
    # 활성(오늘 이후) 날짜 하나 클릭
    day_pick = J("""() => { var btns = Array.from(document.querySelectorAll('#v381OwnerCal .v381CalDay')).filter(function(b){ return !b.disabled; }); var b = btns[Math.min(2, btns.length - 1)]; b.click(); return b.getAttribute('data-day'); }""")
    pg.wait_for_timeout(500)
    pg.evaluate("() => { var f = document.querySelector('[data-v381-act=\"ownerSlotFill\"]'); if (f) f.click(); }")
    pg.wait_for_timeout(500)
    c2 = J("""() => JSON.stringify({ day: document.querySelector('#v381OwnerBody .v381SecTtl b') ? document.querySelector('#v381OwnerBody .v381SecTtl b').textContent : '', slots: document.querySelectorAll('#v381OwnerSlots .v381SlotRow').length, times: Array.from(document.querySelectorAll('#v381OwnerSlots .v381SlotTime')).map(function(x){ return x.value; }) })""")
    import datetime as _dt
    _d = _dt.date.fromisoformat(day_pick)
    _lab = '%d월 %d일' % (_d.month, _d.day)
    check('④-2 달력에서 날짜 클릭 → [10~19시 1시간 간격 채우기] → 슬롯 10개(10:00~19:00)', _lab in c2['day'] and c2['slots'] == 10 and c2['times'][0] == '10:00' and c2['times'][9] == '19:00', c2)
    # 정원 변경 (10:00 → 2 그대로, 11:00 → 1) 후 저장
    pg.evaluate("""() => { var rows = document.querySelectorAll('#v381OwnerSlots .v381SlotRow'); rows[1].querySelector('.v381SlotCap').value = '1'; rows[0].querySelector('.v381SlotCap').value = '2'; }""")
    pg.evaluate("() => { document.getElementById('v381OwnerSave').click(); }")
    pg.wait_for_timeout(1200)
    c3 = J("""(day) => { var s = window.__MOCK.sched; var k = Object.keys(s).filter(function(x){ return x.indexOf(day) >= 0; })[0]; var r = k ? s[k] : null; return JSON.stringify({ note: (document.getElementById('v381OwnerNote') || {}).textContent || '', key: k, n: r ? r.slots.length : 0, s0: r ? r.slots[0].time + ':' + r.slots[0].capacity : '', s1: r ? r.slots[1].time + ':' + r.slots[1].capacity : '' }); }""", day_pick)
    _kparts = str(c3['key']).split('|')
    check('④-3 [시간표 저장] PUT /owner/schedule (섹션별 sched:{shop}:{section}:{date}) → 10슬롯 · 10:00 정원 2 · 11:00 정원 1 · 저장 문구',
          '시간표를 저장했어요' in c3['note'] and c3['n'] == 10 and c3['s0'] == '10:00:2' and c3['s1'] == '11:00:1' and len(_kparts) == 3 and _kparts[0].startswith('shp_') and _kparts[1].startswith('sec_') and _kparts[2] == day_pick, c3)
    pg.screenshot(path=os.path.join(SHOTS, 'v381_real_owner_schedule.png'))

    # =====================================================================
    print('\n[⑤ 1인 검수 — [유저 화면으로 미리 보기]: 상세 → 예약 선택 → 예약하기 → 예약 전용 1:1 방]')
    # =====================================================================
    pg.evaluate("() => { document.getElementById('v381OwnerPreviewBtn').click(); }")
    pg.wait_for_timeout(900)
    d1 = J("""() => JSON.stringify({
      back: (document.getElementById('v381OwnerBackBtn') || {}).textContent || '',
      photos: document.querySelectorAll('#v381BkPhotos .v381PhotoBig').length,
      desc: (document.getElementById('v381BkDesc') || {}).textContent || '',
      loc: (document.getElementById('v381BkLocation') || {}).innerText || '',
      start: (document.getElementById('v381BkStartBook') || {}).textContent || '',
      html: (document.getElementById('v381OwnerBody') || {}).innerText || ''
    })""")
    check('⑤-1 미리 보기 = 유저 가게 상세 — [← 오너 모드로 돌아가기] · 사진 1장 · 소개 글 · 위치·안내(주소·현지어 주소·랜드마크 · 지도/주소 복사/그랩/볼트) · [예약하기]',
          '오너 모드로 돌아가기' in d1['back'] and d1['photos'] == 1 and '타이 전통 마사지' in d1['desc'] and '아속역 3번 출구 도보 5분' in d1['loc'] and 'สุขุมวิท' in d1['loc']
          and '구글 지도 보기 · 길찾기' in d1['loc'] and '현지어 주소 복사' in d1['loc'] and '택시 호출 · 그랩' in d1['loc'] and '택시 호출 · 볼트' in d1['loc'] and d1['start'] == '예약하기', d1)
    pg.screenshot(path=os.path.join(SHOTS, 'v381_real_preview_detail.png'))

    pg.evaluate("() => { document.getElementById('v381BkStartBook').click(); }")
    pg.wait_for_timeout(1200)
    bk1 = J("""() => JSON.stringify({
      secs: Array.from(document.querySelectorAll('#v381BkSections .v381SecChip')).map(function(x){ return x.textContent; }),
      calDays: document.querySelectorAll('#v381BkCal .v381CalDay').length,
      hasCalDay: document.querySelectorAll('#v381BkCal .v381CalDay.has').length,
      slots: Array.from(document.querySelectorAll('#v381BkSlots .v381SlotBtn')).map(function(x){ return x.textContent + (x.disabled ? '(off)' : ''); }).slice(0, 4),
      items: Array.from(document.querySelectorAll('#v381BkItems .v381ItemPickCard')).length,
      total: (document.getElementById('v381BkTotal') || {}).innerText || ''
    })""")
    check('⑤-2 예약 선택 화면 — 맨 위 섹션 탭(활성 마사지·스파만, OFF 네일 숨김) → 달력(시간 있는 날 표시) → 시간 칩(잔여 N) → 품목 3개',
          bk1['secs'] == ['마사지', '스파'] and bk1['calDays'] >= 28 and bk1['hasCalDay'] >= 1 and bk1['slots'] and '잔여 2' in bk1['slots'][0] and bk1['slots'][1].startswith('11:00잔여 1') and bk1['items'] == 3, bk1)

    # 시간 선택 (10:00) → 품목 선택 (아로마 90분 650)
    pg.evaluate("() => { var b = Array.from(document.querySelectorAll('#v381BkSlots .v381SlotBtn')).filter(function(x){ return !x.disabled; })[0]; b.click(); }")
    pg.wait_for_timeout(400)
    pg.evaluate("() => { var cards = Array.from(document.querySelectorAll('#v381BkItems .v381ItemPickCard')); cards[1].click(); }")
    pg.wait_for_timeout(400)
    t1 = J("""() => JSON.stringify({
      end: (document.getElementById('v381BkEndTime') || {}).textContent || '',
      total: (document.getElementById('v381BkTotal') || {}).innerText || '',
      notice: document.querySelector('#v381OwnerBody') ? (document.querySelector('#v381OwnerBody').innerText.match(/취소 · [^\\n]+/) || [''])[0] : '',
      noshow: document.querySelector('#v381OwnerBody') ? (document.querySelector('#v381OwnerBody').innerText.match(/노쇼 · [^\\n]+/) || [''])[0] : '',
      reply: document.querySelector('#v381OwnerBody') ? (document.querySelector('#v381OwnerBody').innerText.indexOf('평균 답장 시간 · 보통 10분 내') >= 0) : false
    })""")
    check('⑤-3 시간 10:00 + 아로마 90분 → 종료 11:30 자동 · 최종 금액 650×2=1,300 THB · 원화 약 환산 · 프리미엄 할인가(-10%) · 현장 결제 · 지금 결제 없음',
          '10:00 시작' in t1['end'] and '90분' in t1['end'] and '11:30 종료' in t1['end'] and '650 THB × 2명 = 1,300 THB' in t1['total'] and '원화 약 환산' in t1['total'] and '프리미엄 할인가 (-10%)' in t1['total'] and '1,170 THB' in t1['total'] and '현장 결제 · 지금 결제 없음' in t1['total'], t1)
    check('⑤-4 취소 · 노쇼 안내 + 평균 답장 시간(보통 10분 내) 표시', '방문 2시간 전 무료 취소' in t1['notice'] and '15분 이상 지각 시 자동 취소' in t1['noshow'] and t1['reply'], t1)
    pg.screenshot(path=os.path.join(SHOTS, 'v381_real_user_book.png'))

    pg.fill('#v381BkMemo', '아이 동반 · 조용한 자리 부탁해요')
    pg.evaluate("() => { document.getElementById('v381BkSubmit').click(); }")
    pg.wait_for_timeout(1300)
    r1 = J("""() => { var ids = Object.keys(window.__MOCK.bookings); var b = window.__MOCK.bookings[ids[0]]; var rm = window.__MOCK.broom[b.roomId]; return JSON.stringify({
      open: (function(){ var m = document.getElementById('v381RoomModal'); return !!(m && !m.hidden); })(),
      bid: b.bookingId, status: b.status, end: b.endTime, total: b.totalPrice, party: b.partySize, memo: b.memo,
      card: b.userCard, sec: b.sectionName, item: b.itemName,
      msgs: rm.messages.map(function(m){ return m.type; }),
      roomText: (document.getElementById('v381RoomMsgs') || {}).innerText || '',
      summary: (document.querySelector('#v381RoomModal .v381RoomSummary') || {}).innerText || ''
    }); }""")
    check('⑤-5 [예약하기] → POST /bookings: requested · 종료 11:30 · 1,300 THB · 2명 · 메모 · 아로마 마사지 90분 · 유저 디지털 명함 자동 첨부',
          r1['bid'].startswith('bk_') and r1['status'] == 'requested' and r1['end'] == '11:30' and r1['total'] == 1300 and r1['party'] == 2 and '아이 동반' in r1['memo'] and r1['sec'] == '마사지' and r1['item'] == '아로마 마사지 90분' and r1['card'] and r1['card']['name'], r1)
    check('⑤-6 예약 전용 1:1 방 자동 열림 — 초기 메시지 [유저 명함 카드, 예약 요청 카드] · 방 화면에 예약 요약(날짜·시간·인원·최종 금액·현장 결제)',
          r1['open'] and r1['msgs'] == ['user_card', 'booking_request'] and ('디지털 명함' in r1['roomText']) and ('예약 요청' in r1['roomText']) and ('현장 결제 · 지금 결제 없음' in r1['summary']), r1)
    pg.screenshot(path=os.path.join(SHOTS, 'v381_real_room_request.png'))

    # 유저가 방에서 메시지 전송
    pg.fill('#v381RoomText', '안녕하세요, 주차 가능한가요?')
    pg.evaluate("() => { document.getElementById('v381RoomSend').click(); }")
    pg.wait_for_timeout(900)
    rm1 = J("""() => { var ids = Object.keys(window.__MOCK.bookings); var b = window.__MOCK.bookings[ids[0]]; var rm = window.__MOCK.broom[b.roomId]; return JSON.stringify({ types: rm.messages.map(function(m){ return m.type; }), last: rm.messages[rm.messages.length - 1], text: (document.getElementById('v381RoomMsgs') || {}).innerText || '', seq: (window.jb381.room.state().messages || []).length }); }""")
    check('⑤-7 방에서 유저 메시지 전송(POST /booking-rooms/:id/messages) → 3번째 메시지 text · 화면에 주차 질문 표시',
          rm1['types'] == ['user_card', 'booking_request', 'text'] and rm1['last']['text'] == '안녕하세요, 주차 가능한가요?' and '주차 가능한가요' in rm1['text'], rm1)

    # =====================================================================
    print('\n[⑥ 오너 — [오너 모드로 돌아가기] → 예약 수신함: 유저 디지털 명함 · 답장하기 · 대안 제안 · 거절 · 승낙]')
    # =====================================================================
    pg.evaluate("() => { document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]').click(); }")
    pg.wait_for_timeout(400)
    mine0 = J("""() => JSON.stringify({ mineItems: document.querySelectorAll('#v381BkMineList .v381MineItem').length, mineText: (document.getElementById('v381BkMineList') || {}).innerText || '' })""")
    check('⑤-8 방 닫으면 유저 화면 내 예약에 방금 요청 1건(요청됨 · 1:1 예약 대화 · 예약 취소)', mine0['mineItems'] == 1 and '요청됨' in mine0['mineText'] and '1:1 예약 대화' in mine0['mineText'], mine0)

    pg.evaluate("() => { document.getElementById('v381OwnerBackBtn').click(); }")
    pg.wait_for_timeout(500)
    pg.evaluate("() => { document.querySelector('#v381OwnerModal .v381Tab[data-tab=\"inbox\"]').click(); }")
    pg.wait_for_timeout(1200)
    ib1 = J("""() => JSON.stringify({
      n: document.querySelectorAll('#v381OwnerModal .v381OwnerBk').length,
      hasCard: !!document.querySelector('#v381OwnerModal .v381UserCardBox'),
      acts: Array.from(document.querySelectorAll('#v381OwnerModal .v381OwnerBk [data-act2]')).map(function(x){ return x.textContent; }),
      text: (document.querySelector('#v381OwnerModal .v381OwnerBk') || {}).innerText || '',
      tab: Array.from(document.querySelectorAll('#v381OwnerModal .v381Tab')).map(function(x){ return x.textContent; })
    })""")
    check('⑥-1 예약 수신함 — 예약 1건 · 유저 디지털 명함 카드 · 상세(마사지 · 아로마 90분 · 11:00~11:30 · 2명 · 1,300 THB · 메모) · [승낙][대안 제안][거절][답장하기]',
          ib1['n'] == 1 and ib1['hasCard'] and ib1['acts'] == ['승낙', '대안 제안', '거절', '답장하기'] and '아로마 마사지 90분' in ib1['text'] and '10:00 ~ 11:30' in ib1['text'] and '1,300 THB' in ib1['text'] and '아이 동반' in ib1['text'], ib1)
    check('⑥-2 오너 탭 배지 "예약 · 새 1"', any(t == '예약 · 새 1' for t in ib1['tab']), ib1['tab'])
    pg.screenshot(path=os.path.join(SHOTS, 'v381_real_owner_inbox.png'))

    # [답장하기] → 오너 시점 방: 유저 메시지 보이고 답장 전송
    pg.evaluate("() => { var b = document.querySelector('#v381OwnerModal .v381OwnerBk [data-act2=\"chat\"]'); b.click(); }")
    pg.wait_for_timeout(900)
    or1 = J("""() => JSON.stringify({ open: (function(){ var m = document.getElementById('v381RoomModal'); return !!(m && !m.hidden); })(), role: (jb381.room.state().role || ''), text: (document.getElementById('v381RoomMsgs') || {}).innerText || '', ownerBtns: !!document.getElementById('v381RoomAccept') })""")
    check('⑥-3 [답장하기] → 친구 추가 없는 1:1 예약 전용 방(오너 시점) · 유저 명함·요청 카드·주차 질문 보이고 [승낙 (확정 카드 발송)] 버튼', or1['open'] and or1['role'] == 'owner' and '주차 가능한가요' in or1['text'] and '예약 요청' in or1['text'] and or1['ownerBtns'], or1)
    pg.fill('#v381RoomText', '네, 건물 주차장을 이용하실 수 있어요')
    pg.evaluate("() => { document.getElementById('v381RoomSend').click(); }")
    pg.wait_for_timeout(900)
    or2 = J("""() => { var ids = Object.keys(window.__MOCK.bookings); var b = window.__MOCK.bookings[ids[0]]; var rm = window.__MOCK.broom[b.roomId]; var last = rm.messages[rm.messages.length - 1]; return JSON.stringify({ type: last.type, role: last.role, text: last.text, n: rm.messages.length }); }""")
    check('⑥-4 오너 답장 전송 → 방 메시지 4개 · 마지막은 오너 text(건물 주차장 안내)', or2['n'] == 4 and or2['type'] == 'text' and or2['role'] == 'owner' and '주차장' in or2['text'], or2)
    pg.evaluate("() => { document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]').click(); }")
    pg.wait_for_timeout(600)

    # [승낙] → 자동 확정 카드
    pg.evaluate("() => { var b = document.querySelector('#v381OwnerModal .v381OwnerBk [data-act2=\"accept\"]'); b.click(); }")
    pg.wait_for_timeout(1200)
    ac1 = J("""() => { var ids = Object.keys(window.__MOCK.bookings); var b = window.__MOCK.bookings[ids[0]]; var rm = window.__MOCK.broom[b.roomId]; var last = rm.messages[rm.messages.length - 1]; var k = Object.keys(window.__MOCK.sched).filter(function(x){ return x.indexOf(b.date) >= 0; })[0]; var sl = window.__MOCK.sched[k].slots.filter(function(x){ return x.time === b.time; })[0]; return JSON.stringify({
      note: (document.getElementById('v381OwnerNote') || {}).textContent || '', status: b.status, reserved: sl.reserved, cap: sl.capacity, lastType: last.type, card: last.card
    }); }""")
    cd = ac1.get('card') or {}
    check('⑥-5 [승낙] → POST /bookings/:id/action accept · approved · 그 시간 reserved 2(정원 2) · 안내 문구', '승낙' in ac1['note'] and ac1['status'] == 'approved' and ac1['reserved'] == 2 and ac1['cap'] == 2, ac1)
    check('⑥-6 자동 예약 확정 카드 발송 — 예약번호(JB-)·가게명·섹션·품목·날짜·시간·종료·인원·최종금액·현지어 주소·구글 지도 URL·택시 주소·랜드마크',
          ac1['lastType'] == 'booking_confirm' and str(cd.get('bookingNo', '')).startswith('JB-') and cd.get('shopName') == 'Lek Massage' and cd.get('sectionName') == '마사지' and cd.get('itemName') == '아로마 마사지 90분'
          and cd.get('endTime') == '11:30' and cd.get('partySize') == 2 and cd.get('totalPrice') == 1300 and cd.get('currency') == 'THB' and 'สุขุมวิท' in str(cd.get('localAddress', '')) and str(cd.get('mapUrl', '')).startswith('https://www.google.com/maps')
          and 'สุขุมวิท' in str(cd.get('taxiAddress', '')) and cd.get('landmark') == '아속역 3번 출구 도보 5분', cd)

    # 승낙된 예약 화면 (수신함) + 대화에서 확정 카드 확인
    pg.wait_for_timeout(700)
    ib2 = J("""() => JSON.stringify({ acts: Array.from(document.querySelectorAll('#v381OwnerModal .v381OwnerBk [data-act2]')).map(function(x){ return x.textContent; }), status: (document.querySelector('#v381OwnerModal .v381OwnerBk .v381Status') || {}).textContent || '' })""")
    check('⑥-7 승낙 후 수신함 상태 "승인됨" · 버튼 [답장하기][완료][취소]', ib2['status'] == '승인됨' and ib2['acts'] == ['답장하기', '완료', '취소'], ib2)
    pg.evaluate("() => { var b = document.querySelector('#v381OwnerModal .v381OwnerBk [data-act2=\"chat\"]'); b.click(); }")
    pg.wait_for_timeout(900)
    cf1 = J("""() => JSON.stringify({ text: (document.getElementById('v381RoomMsgs') || {}).innerText || '', btns: Array.from(document.querySelectorAll('#v381RoomMsgs .v381CardBox.booking_confirm [data-v381-act]')).map(function(x){ return x.textContent; }), summary: (document.querySelector('#v381RoomModal .v381RoomSummary') || {}).innerText || '' })""")
    check('⑥-8 방에서 확정 카드 확인 — 예약 확정 · 현지어 주소 복사 · 구글 지도 길찾기 · 택시 호출 그랩/볼트 버튼 · 요약에 주소/길찾기/택시 버튼',
          '예약 확정' in cf1['text'] and 'JB-' in cf1['text'] and '현지어 주소 복사' in cf1['btns'] and '구글 지도 길찾기' in cf1['btns'] and '택시 호출 · 그랩' in cf1['btns'] and '택시 호출 · 볼트' in cf1['btns']
          and '현지어 주소 복사' in cf1['summary'] and '택시 · 그랩' in cf1['summary'], cf1)
    pg.screenshot(path=os.path.join(SHOTS, 'v381_real_confirm_card.png'))
    # 카드의 [현지어 주소 복사] · [구글 지도 길찾기] · [택시 호출 · 그랩] 클릭 → 오류 없이 외부 열기/복사
    opened0 = pg.evaluate("() => (window.__opened || []).length")
    pg.evaluate("() => { var b = document.querySelector('#v381RoomMsgs .v381CardBox.booking_confirm [data-v381-act=\"cardGrab\"]'); b.click(); }")
    pg.wait_for_timeout(200)
    pg.evaluate("() => { var b = document.querySelector('#v381RoomMsgs .v381CardBox.booking_confirm [data-v381-act=\"cardCopyAddr\"]'); b.click(); }")
    pg.wait_for_timeout(200)
    tx1 = J("() => JSON.stringify({ opened: (window.__opened || []).slice(-1), grab: jb381.util.taxiUrlGrab({ lat: 13.7373, lng: 100.56, localAddress: '11/3 ซอยสุขุมวิท 11', name: 'Lek Massage' }), bolt: jb381.util.taxiUrlBolt({ lat: 13.7373, lng: 100.56, localAddress: '11/3 ซอยสุขุมวิท 11' }), map: jb381.util.googleMapUrl({ lat: 13.7373, lng: 100.56, name: 'Lek Massage' }) })")
    check('⑥-9 확정 카드 [택시 호출 · 그랩] → grab://open?screenType=BOOKING&dropoffLatitude=13.7373… 외부 열기 호출 · 볼트 URL · 구글 지도 URL 생성',
          tx1['opened'] and str(tx1['opened'][0]).startswith('grab://open?screenType=BOOKING&dropoffLatitude=13.7373') and 'dropoffAddress=' in tx1['opened'][0] and str(tx1['bolt']).startswith('https://bolt.eu/') and 'dropoff' in tx1['bolt'] and str(tx1['map']).startswith('https://www.google.com/maps/search/?api=1&query=13.7373'), tx1)
    pg.evaluate("() => { document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]').click(); }")
    pg.wait_for_timeout(600)

    # =====================================================================
    print('\n[⑦ 대안 제안 · 거절 — 두 번째 예약으로 확인]')
    # =====================================================================
    # 두 번째 예약: 11:00 정원 1 · 1명 (유저가 미리 보기 화면에서 직접 예약)
    pg.evaluate("() => { document.getElementById('v381OwnerPreviewBtn').click(); }")
    pg.wait_for_timeout(700)
    pg.evaluate("() => { document.getElementById('v381BkStartBook').click(); }")
    pg.wait_for_timeout(1200)
    pg.evaluate("() => { var b = Array.from(document.querySelectorAll('#v381BkSlots .v381SlotBtn')).filter(function(x){ return x.textContent.indexOf('11:00') === 0; })[0]; if (b) b.click(); }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => { document.querySelector('#v381BkItems .v381ItemPickCard').click(); }")
    pg.wait_for_timeout(300)
    # 인원 2 → 1명으로 (11:00 잔여 1)
    pg.evaluate("() => { document.querySelector('[data-v381-bk=\"uPartyMinus\"]').click(); }")
    pg.wait_for_timeout(200)
    pg.evaluate("() => { var b = Array.from(document.querySelectorAll('#v381BkSlots .v381SlotBtn')).filter(function(x){ return x.textContent.indexOf('11:00') === 0; })[0]; if (b && !b.disabled) b.click(); }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => { document.querySelector('#v381BkItems .v381ItemPickCard').click(); }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => { document.getElementById('v381BkSubmit').click(); }")
    pg.wait_for_timeout(1200)
    pg.evaluate("() => { document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]').click(); }")
    pg.wait_for_timeout(400)
    pg.evaluate("() => { document.getElementById('v381OwnerBackBtn').click(); }")
    pg.wait_for_timeout(400)
    pg.evaluate("() => { document.querySelector('#v381OwnerModal .v381Tab[data-tab=\"inbox\"]').click(); }")
    pg.wait_for_timeout(1000)
    # 첫 번째 카드(최신 = 11:00 1명) 에서 [대안 제안]
    pg.evaluate("() => { var b = document.querySelector('#v381OwnerModal .v381OwnerBk [data-act2=\"suggest\"]'); b.click(); }")
    pg.wait_for_timeout(400)
    pg.fill('#v381CounterTime', '12:00')
    pg.fill('#v381CounterMsg', '12시로 가능할까요?')
    pg.evaluate("() => { document.querySelector('#v381OwnerModal [data-v381-act=\"ownerCounterGo\"]').click(); }")
    pg.wait_for_timeout(1100)
    sg1 = J("""() => { var all = Object.keys(window.__MOCK.bookings).map(function(k){ return window.__MOCK.bookings[k]; }); var b = all.filter(function(x){ return x.time === '11:00'; })[0]; var rm = window.__MOCK.broom[b.roomId]; var last = rm.messages[rm.messages.length - 1]; return JSON.stringify({ status: b.status, pt: b.proposedTime, pn: b.proposedNote, lastType: last.type, cardPt: last.card && last.card.proposedTime, cardMsg: last.card && last.card.message, note: (document.getElementById('v381OwnerNote') || {}).textContent || '', text: (document.querySelector('#v381OwnerModal .v381OwnerBk') || {}).innerText || '' }); }""")
    check('⑦-1 [대안 제안] 12:00 · "12시로 가능할까요?" → counter_proposed · 방에 booking_suggest 카드 · 수신함에 제안 시간 표시',
          sg1['status'] == 'counter_proposed' and sg1['pt'] == '12:00' and sg1['cardPt'] == '12:00' and sg1['lastType'] == 'booking_suggest' and '제안한 시간: ' in sg1['text'] and '12:00' in sg1['text'], sg1)
    pg.evaluate("() => { var b = document.querySelector('#v381OwnerModal .v381OwnerBk [data-act2=\"reject\"]'); b.click(); }")
    pg.wait_for_timeout(400)
    pg.fill('#v381RejectMsg', '그 시간은 마감이에요')
    pg.evaluate("() => { document.querySelector('#v381OwnerModal [data-v381-act=\"ownerRejectGo\"]').click(); }")
    pg.wait_for_timeout(1100)
    rj1 = J("""() => { var all = Object.keys(window.__MOCK.bookings).map(function(k){ return window.__MOCK.bookings[k]; }); var b = all.filter(function(x){ return x.time === '11:00'; })[0]; var rm = window.__MOCK.broom[b.roomId]; var last = rm.messages[rm.messages.length - 1]; return JSON.stringify({ status: b.status, lastType: last.type, text: last.text, note: (document.getElementById('v381OwnerNote') || {}).textContent || '' }); }""")
    check('⑦-2 [거절] 문구 입력 → rejected · 방에 booking_reject 안내("그 시간은 마감이에요")', rj1['status'] == 'rejected' and rj1['lastType'] == 'booking_reject' and rj1['text'] == '그 시간은 마감이에요' and '거절' in rj1['note'], rj1)

    # =====================================================================
    print('\n[⑧ 유저 — 승인된 예약의 확정 카드 · [예약 취소] → 자리 복구]')
    # =====================================================================
    pg.evaluate("() => { document.getElementById('v381OwnerPreviewBtn').click(); }")
    pg.wait_for_timeout(700)
    pg.evaluate("() => { document.getElementById('v381BkMineBtn').click(); }")
    pg.wait_for_timeout(1100)
    m1 = J("""() => JSON.stringify({
      n: document.querySelectorAll('#v381BkMineList .v381MineItem').length,
      text: (document.getElementById('v381BkMineList') || {}).innerText || '',
      approvedBtns: Array.from(document.querySelectorAll('#v381BkMineList .v381MineItem')).filter(function(x){ return x.innerText.indexOf('승인됨') >= 0; }).map(function(x){ return Array.from(x.querySelectorAll('button')).map(function(b){ return b.textContent; }).join('|'); })
    })""")
    check('⑧-1 유저 내 예약 — 2건(승인됨 1 · 거절됨 1) · 승인된 예약에 [확정 카드 · 1:1 대화][현지어 주소 복사][길찾기][그랩][볼트][예약 취소]',
          m1['n'] == 2 and '승인됨' in m1['text'] and '거절됨' in m1['text'] and m1['approvedBtns'] and '현지어 주소 복사' in m1['approvedBtns'][0] and '예약 취소' in m1['approvedBtns'][0] and '확정 카드 · 1:1 대화' in m1['approvedBtns'][0], m1)
    # 승인된 예약의 [확정 카드 · 1:1 대화] 열기
    pg.evaluate("() => { var it = Array.from(document.querySelectorAll('#v381BkMineList .v381MineItem')).filter(function(x){ return x.innerText.indexOf('승인됨') >= 0; })[0]; it.querySelector('[data-v381-bk=\"openRoom\"]').click(); }")
    pg.wait_for_timeout(900)
    cr1 = J("""() => JSON.stringify({ text: (document.getElementById('v381RoomMsgs') || {}).innerText || '', role: jb381.room.state().role, btns: Array.from(document.querySelectorAll('#v381RoomMsgs .v381CardBox.booking_confirm [data-v381-act]')).map(function(x){ return x.textContent; }) })""")
    check('⑧-2 유저 시점 방에 오너 [승낙] 때 보낸 자동 확정 카드 도착 — 예약번호·날짜/시간/종료·인원·품목·최종금액·현지어 주소 복사·구글 지도 길찾기·택시 그랩/볼트',
          '예약 확정' in cr1['text'] and 'JB-' in cr1['text'] and '10:00 ~ 11:30' in cr1['text'] and '1,300 THB' in cr1['text'] and '현지어 주소 복사' in cr1['btns'] and '구글 지도 길찾기' in cr1['btns'] and '택시 호출 · 그랩' in cr1['btns'] and '택시 호출 · 볼트' in cr1['btns'], cr1)
    pg.screenshot(path=os.path.join(SHOTS, 'v381_real_user_confirm_card.png'))
    pg.evaluate("() => { document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]').click(); }")
    pg.wait_for_timeout(600)

    # [예약 취소] → 자리 복구
    pg.evaluate("() => { var it = Array.from(document.querySelectorAll('#v381BkMineList .v381MineItem')).filter(function(x){ return x.innerText.indexOf('승인됨') >= 0; })[0]; it.querySelector('[data-v381-bk=\"uCancel\"]').click(); }")
    pg.wait_for_timeout(1200)
    cc1 = J("""() => { var all = Object.keys(window.__MOCK.bookings).map(function(k){ return window.__MOCK.bookings[k]; }); var b = all.filter(function(x){ return x.time === '10:00'; })[0]; var k = Object.keys(window.__MOCK.sched).filter(function(x){ return x.indexOf(b.date) >= 0; })[0]; var sl = window.__MOCK.sched[k].slots.filter(function(x){ return x.time === b.time; })[0]; return JSON.stringify({ status: b.status, reserved: sl.reserved, text: (document.getElementById('v381BkMineList') || {}).innerText || '', msg: (document.getElementById('v381BkMsg') || {}).textContent || '' }); }""")
    check('⑧-3 [예약 취소] → POST /bookings/:id/action cancel · 상태 취소됨 · 그 시간 reserved 2→0 복구 · 화면에 취소됨',
          cc1['status'] == 'cancelled' and cc1['reserved'] == 0 and '취소됨' in cc1['text'] and '예약을 취소했어요' in cc1['msg'], cc1)
    pg.screenshot(path=os.path.join(SHOTS, 'v381_real_mine_cancelled.png'))

    # =====================================================================
    print('\n[⑨ 목록 — 이제 실제 업체가 보인다 · 거리·지역명 · 지도 보기]')
    # =====================================================================
    pg.evaluate("() => { var b = document.querySelector('#v381OwnerModal [data-v381-act=\"ownerBack\"]'); /* preview 내 '내 예약' 안에서 뒤로 */ var it = document.querySelector('[data-v381-bk=\"backShops\"]'); if (it) it.click(); }")
    pg.wait_for_timeout(900)
    l1 = J("""() => JSON.stringify({
      empty: !!document.getElementById('v381BkEmpty'),
      cards: Array.from(document.querySelectorAll('#v381BkShops .v381ShopCard')).map(function(x){ return x.innerText; }),
      n: document.querySelectorAll('#v381BkShops .v381ShopCard').length
    })""")
    check('⑨-1 등록된 실제 업체 1곳이 목록에 보임 — 이름 · 지역명 · 내 위치에서 거리(약 800m) · 소개 · 할인권',
          l1['n'] == 1 and 'Lek Massage' in l1['cards'][0] and 'Bangkok' in l1['cards'][0] and '내 위치에서' in l1['cards'][0] and ('m' in l1['cards'][0]) and '타이 전통 마사지' in l1['cards'][0] and '프리미엄 회원 10% 할인' in l1['cards'][0], l1)
    pg.evaluate("() => { var m = document.getElementById('v381BkMapBtn'); if (m) m.click(); }")
    pg.wait_for_timeout(400)
    mp1 = J("""() => JSON.stringify({ panel: (document.getElementById('v381MapPanel') || {}).innerText || '', btn: (document.querySelector('#v381MapRow, .v381MapRow .v381BtnXs') || {}).textContent || '' })""")
    check('⑨-2 [지도 보기] → 무료 지도 패널(업체명 · 거리 · [지도 열기])', '내 주변 업체 지도' in mp1['panel'] and 'Lek Massage' in mp1['panel'] and '지도 열기' in mp1['panel'], mp1)
    dbg = J("""() => { var b = document.querySelector('#v381MapPanel [data-v381-bk=\"mapOpen\"]'); var before = (window.__opened || []).length; if (b) b.click(); return JSON.stringify({ hasBtn: !!b, shop: b && b.getAttribute('data-shop'), before: before, after: (window.__opened || []).length, hasMap: typeof window.jb374Map, last: window.__v374MapLast || null, ownerStep: jb381.owner.state().step, pmap: jb381.book.previewState().showMap, pview: jb381.book.previewState().view, nshops: (jb381.book.previewState().shops || []).length }); }""")
    pg.wait_for_timeout(300)
    mo1 = J("() => JSON.stringify({ opened: (window.__opened || []).slice(-1), mapped: (window.__mapLast || null) })")
    _last = dbg.get('last') or {}
    check('⑨-3 [지도 열기] → 무료 구글 지도 길찾기 URL(destination=13.7373,100.56) 로 지도 열기 호출 (jb374Map 3-way · 해외=구글)',
          dbg.get('hasBtn') and _last.get('kind') == 'google' and 'https://www.google.com/maps/dir/?api=1&destination=13.7373,100.56' in str(_last.get('deep', '')), dbg)

    # =====================================================================
    print('\n[⑩ BeeChat 예약 메시지 — 친구 프로필 메뉴 훅 (실서버 API) ]')
    # =====================================================================
    sm1 = J("""async () => {
      var r = await jb381.api.createScheduleMsg({ targetUid: 'ac_friend', text: '내일 오후 3시에 2명 예약하고 싶어요', sendAt: Date.now() + 3600000, autoTranslate: true });
      var r2 = await jb381.api.ownerMe();
      var r3 = await jb381.api.shopsList({});
      return JSON.stringify({ smOk: r.ok, smId: r.scheduled && r.scheduled.id, me: r2.ok && r2.owner === true, shops: r3.ok ? r3.shops.length : -1, calls: window.__MOCK.calls.slice(-4) });
    }""")
    check('⑩-1 실서버 API 함수 — createScheduleMsg → POST /ch3/schedule · ownerMe → GET /owner/me · shopsList → GET /shops',
          sm1['smOk'] and str(sm1['smId']).startswith('sm_') and sm1['me'] and sm1['shops'] == 1 and 'POST /ch3/schedule' in sm1['calls'], sm1)

    check('⑩ pageerror 0', errs == [], errs[:4])
    ctx.close()
    browser.close()

print('\n============================================================')
print('결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILED:
    print('실패 목록:')
    for f in FAILED:
        print(' - ' + f)
sys.exit(1 if FAIL else 0)
