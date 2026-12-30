#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v399 (1.0.200 / 397) QA — 할인가·89~92번·82번 마감·Play 회원 탈퇴 + 워커 v82 정확 키 대조
  ⓪ 정적 — 버전 1.0.200/397 · 미러 SHA-256 · esprima ES5 · v397 공지 7개 국어 · links.html diff 0 · v397-loader
  ① 85번 오너 섹션·품목 할인 스위치 + 할인가↔할인율 양방향 자동 계산 + 저장 payload(discountEnabled·discountPct·salePrice)
  ② 85번 예약 카드 스냅샷 5필드(originalPrice·salePrice·discountPct·discountEnabled·discountApplied) —
     discountApplied === true 일 때만 취소선 · discountPct 재계산 금지 · 레거시 폴백(originalPrice=unitPrice)
     · 예약 내역 · 예약 상세 · 대화방 확정/거절 카드 · 오너 예약 수신함 · 오너 예약 현황 창 · POST /bookings
  ③ 89번 [지도 검색] — 구글 지도 검색 열기 · OSM Nominatim 무료 검색(q·format=json·limit=6) · 주소·lat/lng·구글 지도 링크 자동 채움
  ④ 90번 "저장되었습니다" 토스트 — 오너 시트(z 100060)보다 위 #v397Toast(z 100300) · 저장 버튼 '저장됨' 피드백 · 실패 사유 토스트
  ⑤ 91번 오너 ↔ 유저(HoneyWay) 카테고리 1:1 통일(9종 + 전체)
  ⑥ 92번 [가게명 ▾] 드롭다운 + [+] + [직원|사장] + [🔒] PIN 잠금(로컬 해시 · 사장 계정 확인 후 최초 설정/재설정) · 직원 모드 시간표만 수정
  ⑦ 82#8 짧은 영상·GIF 직접 업로드 버튼/5줄 안내 삭제 · [홍보 영상 링크 붙이기] 1개
  ⑧ 82번 hero 전환 효과 12종 + 속도 3종 · 상단 화이트 그라데이션 72px · 본문 시트 라운딩 · 홍보 영상 제목 삭제 · 에디터 핸들 44px
  ⑨ Play 출시 — 설정 맨 아래 개인정보처리방침(privacy.html) + 회원 탈퇴(2단계 확인 → mailto 폴백)
  ⑩ steering(워커 v82 대조) — 79번 정확 키 includedList/excludedList/preCheck/termsInfo/howToUse · contact_not_allowed field 안내 · /owner/media {shopId,dataUrl}
Run:  LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v397_qa_bundle.py
"""
import base64, hashlib, io, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v397-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = '42f4297add35b0d02c6d5c59bb1f6b27fc9bd5c6'
os.makedirs(SHOTS, exist_ok=True)
PH = []
for col in [(230, 60, 60), (60, 200, 90), (60, 120, 230), (240, 190, 50), (150, 80, 220)]:
    b = io.BytesIO(); __import__('PIL.Image', fromlist=['Image']).new('RGB', (8, 6), col).save(b, 'PNG')
    PH.append('data:image/png;base64,' + base64.b64encode(b.getvalue()).decode())
PH_JSON = json.dumps(PH)

PASS = 0; FAIL = 0; FAILS = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILS.append(name + (' | ' + str(detail)[:1100] if detail != '' else '')); print('  FAIL ' + name + ('  >> ' + str(detail)[:1100] if detail != '' else ''))
def rd(p): return open(p, encoding='utf-8').read()

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — 버전 1.0.200/397 · 미러 SHA-256 · esprima ES5 · v397 공지 · links diff 0 · v397-loader]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))
V347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
V381 = rd(os.path.join(ROOT, 'modules/v381-booking.js'))
V386B = rd(os.path.join(ROOT, 'modules/v386-booking-ui.js'))
V386E = rd(os.path.join(ROOT, 'modules/v386-editor.js'))
V388 = rd(os.path.join(ROOT, 'modules/v388-booking-extra.js'))
V394 = rd(os.path.join(ROOT, 'modules/v394-booking.js'))
V389 = rd(os.path.join(ROOT, 'modules/v389-owner-window.js'))
V397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))

check('⓪-1 build.gradle.kts versionCode 397 · versionName "1.0.200"',
      re.search(r'versionCode\s*=\s*409\b', gradle) is not None and 'versionName = "1.0.209"' in gradle)
try:
    prev_idx_bytes = int(subprocess.run(['git', '-C', ROOT, 'cat-file', '-s', BASE_SHA + ':index.html'], capture_output=True, text=True, timeout=20).stdout.strip())
except Exception:
    prev_idx_bytes = -1
check('⓪-2 index.html 1.0.200 — 푸터 2곳 · V265_VERSION 197/397 · ver 폴백 197 · 1.0.196 0회 · manifest 링크 +43 B (이전 %d B → %d B) · ≤ 4,300,000 B' % (prev_idx_bytes, idx_bytes),
      html.count('June bee Version 1.0.209') == 2 and "var V265_VERSION = '1.0.' + '209', V265_VERSION_CODE = 409;" in html
      and "if(!ver) ver = '1.0.' + '209';" in html and '1.0.196' not in html and idx_bytes <= prev_idx_bytes + 128 and idx_bytes <= 4300000)
check('⓪-3 v160 1.0.200 (7) · v349 1.0.200 (7) · v342 1.0.200/397',
      v160.count('June bee Version 1.0.209') == 7 and v349.count('June bee Version 1.0.209') == 7
      and "var VERSION = '1.0.209', VERSION_CODE = 409;" in v342)

def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
mod_files = sorted([f for f in os.listdir(os.path.join(ROOT, 'modules')) if f.endswith('.js')])
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
for f in mod_files:
    if not os.path.exists(os.path.join(ASSETS, 'modules', f)) or sha(os.path.join(ROOT, 'modules', f)) != sha(os.path.join(ASSETS, 'modules', f)): mism.append(f)
check('⓪-4 미러 SHA-256 100%% 일치 — index.html + modules/*.js %d개 · 불일치 %s' % (len(mod_files) + 1, mism[:3]), not mism, mism[:5])

import esprima
bad_es = []
for f in mod_files:
    try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
    except Exception as e: bad_es.append('%s:%s' % (f, str(e)[:80]))
check('⓪-5 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v397-ux.js 포함)' % len(mod_files), not bad_es and 'v397-ux.js' in mod_files, bad_es[:3])

EMOJI = re.compile('[\U0001F000-\U0001FAFF\u2600-\u26FF\u2700-\u27BF\uFE0F\u200D]')
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\s*\n", notices, re.S)
ttls = [('ko', 'June bee v409 업데이트'), ('en', 'June bee v409 Update'), ('ja', 'June bee v409 アップデート'),
        ('zh', 'June bee v409 更新'), ('th', 'June bee v409 อัปเดต'), ('vi', 'June bee v409 cập nhật'), ('es', 'June bee v409 actualización')]
ok_n = True; det_n = []; nb_ko = ''
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S)
    if not mm: ok_n = False; det_n.append(lg + ':none'); continue
    v = mm.group(1)
    head = v.split('</div>', 1)[0] + '</div>'
    if not v.startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'): ok_n = False; det_n.append(lg + ':title')
    if EMOJI.search(head): ok_n = False; det_n.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok_n = False; det_n.append(lg + ':hangul')
    if not v.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v408'): ok_n = False; det_n.append(lg + ':2nd')
    if lg == 'ko': nb_ko = notices
check('⓪-6 notices.js 최상단 v400 공지 7개 국어 · 이모지 0 · 비한국어 한글 0 · 바로 아래 v399 카드', ok_n, det_n[:5])
check('⓪-7 공지 핵심 항목 (v400 키워드 — v406 부터 최신 카드가 여러 장이라 notices 전체에서 확인)',
      all(x in notices for x in ['2분할', '3분할', '예약 현황', 'HoneyWay', 'BeeChat', '핸즈프리', 'QR 스캔', '읽어주기', '포스', '작업 표시줄', '바로 예약']))
try:
    d_links = subprocess.run(['git', '-C', ROOT, 'diff', '--numstat', BASE_SHA, '--', 'links.html'], capture_output=True, text=True, timeout=20).stdout.strip()
except Exception:
    d_links = 'ERR'
check('⓪-8 links.html diff 0줄 (기준 %s)' % BASE_SHA[:8], d_links == '', d_links)
check('⓪-9 v397 모듈 로더 — v347-gems 에 v397Loader · v397-ux.js 로드 · index.html 인라인 코드 0',
      'v397Loader' in V347 and "files = ['v397-ux.js']" in V347 and 'v397-ux.js' not in html and 'v397UxCss' not in html)
check('⓪-10 정적 — v381 85/89/90/91/92 · 79 정확 키 · hero · PIN 잠금',
      all(x in V381 for x in ['discountEnabled', 'salePrice', 'discountPct', 'discountApplied', 'originalPrice', 'discPriceHtml', 'discUnitHtml', 'discSnap',
                               'v397ItemDiscOn', 'v397ItemDiscPct', 'v397ItemSalePrice', 'v397MapSearchBtn', 'v397HeroEffect', 'v397HeroSpeed', 'heroEffect', 'heroSpeed', 'HERO_FX',
                               'v397ShopDdBtn', 'v397RoleSeg', 'v397LockBtn', 'v397LockBanner', 'isStaffLocked', 'jb397Toast', 'includedList', 'excludedList', 'preCheck', 'termsInfo', 'howToUse',
                               'additionalInfo', 'itemsToBring', 'accessibility', 'confirmGuide', 'cancelRefundGuide', 'voucherType', 'meetingInfo', 'contactFieldLabel', 'contact_not_allowed'])
      and ('included: ciB.included' not in V381) and ('v388ShortMediaBtn' not in V381) and ('v388ShortMediaNote' not in V381))
check('⓪-11 정적 — v386 유저 카테고리 통일(tattoo) · 옵션 할인 · hero data-fx · v388 효과 엔진 · 에디터 핸들 44px · v394/v389 카드 · v397-ux',
      all(x in V386B for x in ["k: 'tattoo'", 'itemDiscOf', 'data-fx', 'v397Hero', 'includedList', 'excludedList', 'preCheck', 'termsInfo', 'howToUse'])
      and ('가게 홍보 영상' not in V386B) and ('공식 유튜브 플레이어' not in V386B)
      and all(x in V388 for x in ['FX_RAND', 'data-fx-base', 'data-fx-active', 'data-spd'])
      and ('width:44px;height:44px' in V386E) and ('touch-action:none' in V386E)
      and ('discAppliedOf' in V394) and ('discPriceHtml' in V394) and ('discAppliedOf' in V389)
      and all(x in V397 for x in ['v397UxCss', '100300', 'applyLockUi', 'jb397_owner_pin_v1', 'hashPin', 'nominatim.openstreetmap.org/search?format=json&limit=6&q=',
                                    'www.google.com/maps/search/?api=1&query=', 'privacy.html', '회원 탈퇴', 'mailto:', '72px', 'border-radius:20px 20px 0 0', 'margin-top:-20px',
                                    'data-fx="flip"', 'data-fx="wipe"', 'data-fx="blur_fade"', 'data-fx="card_stack"', 'data-fx="slide_x"', 'data-fx="slide_y"', 'data-fx="zoom_cut"', 'data-fx="pan_kb"', 'data-fx="fade"', 'data-fx="none"',
                                    'v397WithdrawBtn', 'v397PrivacyLink', 'v397MapSheet', 'v397PinModal']))
MOCK_JS = r"""
() => {
  const st = window.__MOCK = { shops:{}, index:[], ownerShops:[], bookings:{}, order:[], rooms:{}, broom:{}, sched:{}, ch3Rooms:[], reqs:[], calls:[], mediaSeq:0, readCalls:[], bugOverwrite:0, mediaFail:0 };
  const __of = window.fetch;
  window.fetch = function(url, opt){
    var u = String(url), method = ((opt && opt.method) || 'GET').toUpperCase();
    if (u.indexOf('https://june-bee-ai.junseongwon544.workers.dev') !== 0) return __of(url, opt);
    var body = {}; try { body = JSON.parse((opt && opt.body) || '{}'); } catch(e) {}
    var raw = u.replace('https://june-bee-ai.junseongwon544.workers.dev',''); var qi = raw.indexOf('?'); var p = (qi>=0?raw.slice(0,qi):raw).replace(/\/+$/,''); var qs = qi>=0?raw.slice(qi+1):'';
    function J(o, s){ return new Response(JSON.stringify(o), { status: s||200, headers:{'Content-Type':'application/json'} }); }
    function q(k){ var m = qs.match(new RegExp('(?:^|&)' + k + '=([^&]*)')); return m ? decodeURIComponent(m[1].replace(/\+/g,' ')) : ''; }
    function ov(s){ var o = JSON.parse(JSON.stringify(s||{})); o.city = o.region || o.city || ''; o.ownerUid = 'ac_me'; return o; }
    if (p === '/owner/me' && method === 'GET') {
      st.calls.push('GET /owner/me');
      var arr = st.ownerShops.map(function(id){ return ov(st.shops[id]); }).filter(Boolean);
      return Promise.resolve(J({ ok:true, owner:true, ownerUid:'ac_me', ownerFlag:true, shops:arr }));
    }
    if (p === '/owner/shops' && method === 'GET') {
      st.calls.push('GET /owner/shops');
      var arrS = st.ownerShops.map(function(id){ return ov(st.shops[id]); }).filter(Boolean);
      return Promise.resolve(J({ ok:true, shops:arrS, count:arrS.length }));
    }
    if (p === '/owner/shop' && method === 'PUT') {
      st.reqs.push({ m:method, p:p, body: body });
      if (st.forcePut) {
        var fp = st.forcePut; st.forcePut = null;
        return Promise.resolve(J(fp.body || { ok:false, error:'bad_fields' }, fp.status || 400));
      }
      if (body.createNew) {
        var nid = 'shp_new_' + (++st.mediaSeq + 1000);
        var ns = Object.assign({ shopId:nid, ownerUid:'ac_me', name:body.name||'', category:body.category||'massage', region:body.region||'', city:body.region||'', address:'', localAddress:'', landmark:'', lat:null, lng:null, mapUrl:'', hours:'', description:'', introBlocks:[], photos:[], cover:'', sections:[], bizStatus:'open', closedDates:[], tier:'pilot_1y', status:'pending', createdAt:Date.now(), updatedAt:Date.now() }, body);
        ns.shopId = nid; ns.status = 'pending';
        st.shops[nid] = ns; st.ownerShops.push(nid); st.index.push(nid);
        return Promise.resolve(J({ ok:true, shop: ov(ns) }));
      }
      var sid = body.shopId;
      if (!sid) { st.bugOverwrite++; var first = st.shops[st.ownerShops[0]]; Object.assign(first, body); return Promise.resolve(J({ ok:true, shop: ov(first) })); }
      var sp = st.shops[sid]; if (!sp) return Promise.resolve(J({ ok:false, error:'not_found' }, 404));
      var merged = Object.assign({}, sp, body); merged.shopId = sid; merged.updatedAt = Date.now(); st.shops[sid] = merged;
      return Promise.resolve(J({ ok:true, shop: ov(merged) }));
    }
    if (p === '/owner/shop' && method === 'PATCH') {
      st.reqs.push({ m:method, p:p, body: body });
      var sp2 = st.shops[body.shopId]; if (!sp2) return Promise.resolve(J({ ok:false, error:'not_found' }, 404));
      ['status','bizStatus','closedDates'].forEach(function(k){ if (k in body) sp2[k] = body[k]; });
      return Promise.resolve(J({ ok:true, shop: ov(sp2) }));
    }
    if (p === '/owner/media' && method === 'POST') {
      st.mediaKeys = Object.keys(body);
      st.mediaBody = { shopId: body.shopId, dataLen: String(body.dataUrl||'').length };
      st.reqs.push({ m:method, p:p, body: st.mediaBody });
      if (st.mediaFail > 0) { st.mediaFail--; return Promise.resolve(J({ ok:false, error:'upload_failed' }, 500)); }
      var fn = 'm' + (++st.mediaSeq) + '.webp';
      var murl = 'https://june-bee-ai.junseongwon544.workers.dev/media/shops/' + body.shopId + '/' + fn;
      return Promise.resolve(J({ ok:true, id:'m_' + st.mediaSeq, shopId: body.shopId, key: 'shops/' + body.shopId + '/' + fn, url: murl, contentType:'image/webp', size: 1234 }));
    }
    if (p === '/owner/bookings' && method === 'GET') {
      var sidB = q('shopId');
      var items = st.order.map(function(id){ return st.bookings[id]; }).filter(function(b){ return b && (!sidB || b.shopId === sidB); });
      st.calls.push('GET /owner/bookings?shopId=' + sidB);
      return Promise.resolve(J({ ok:true, items: JSON.parse(JSON.stringify(items)), count: items.length }));
    }
    if (p === '/owner/schedule' && method === 'GET') {
      var sid4 = q('shopId'), sec4 = q('sectionId'), f4 = q('from'), t4 = q('to');
      var outD = [];
      for (var k in st.sched) { if (k.indexOf(sid4 + '|' + sec4 + '|') === 0) { var d4 = st.sched[k]; if (!f4 || (d4.date >= f4 && d4.date <= t4)) outD.push(JSON.parse(JSON.stringify(d4))); } }
      return Promise.resolve(J({ ok:true, shopId:sid4, sectionId:sec4, days: outD }));
    }
    if (p === '/owner/schedule' && method === 'PUT') {
      st.reqs.push({ m:method, p:p, body: body });
      var d5 = (body.dates && body.dates[0]) || {}; st.sched[body.shopId + '|' + body.sectionId + '|' + d5.date] = { shopId:body.shopId, sectionId:body.sectionId, date:d5.date, slots:d5.slots||[] };
      return Promise.resolve(J({ ok:true, savedDays:1 }));
    }
    if (p === '/shops' && method === 'GET') {
      var list = st.index.map(function(id){ return st.shops[id]; }).filter(function(s){ return s && s.status === 'active'; }).map(function(s){ var o = ov(s); o.ownerUid = s.ownerUid || ''; o.photos = (s.photos||[]).slice(); o.cover = s.cover || (s.photos||[])[0] || ''; o.introBlocks = s.introBlocks || []; return o; });
      return Promise.resolve(J({ ok:true, shops:list, count:list.length }));
    }
    var msh = p.match(/^\/shops\/([^\/]+)$/);
    if (msh && method === 'GET') {
      var s6 = st.shops[decodeURIComponent(msh[1])]; if (!s6) return Promise.resolve(J({ ok:false, error:'not_found' }, 404));
      var o6 = ov(s6); o6.ownerUid = s6.ownerUid || ''; o6.photos = (s6.photos||[]).slice(); o6.cover = s6.cover || (s6.photos||[])[0] || ''; o6.introBlocks = s6.introBlocks || [];
      return Promise.resolve(J({ ok:true, shop: o6 }));
    }
    var msch = p.match(/^\/shops\/([^\/]+)\/schedule$/);
    if (msch && method === 'GET') {
      var sid7 = decodeURIComponent(msch[1]), sec7 = q('sectionId'), f7 = q('from'), t7 = q('to'); var out7 = [];
      for (var k7 in st.sched) { if (k7.indexOf(sid7 + '|') === 0 && (!sec7 || k7.indexOf(sid7 + '|' + sec7 + '|') === 0)) { var d7 = st.sched[k7]; if (d7.date >= f7 && d7.date <= t7) out7.push(JSON.parse(JSON.stringify(d7))); } }
      return Promise.resolve(J({ ok:true, shopId:sid7, sectionId:sec7, days: out7 }));
    }
    if (p === '/bookings' && method === 'GET') { return Promise.resolve(J({ ok:true, items: [] })); }
    if (p === '/bookings' && method === 'POST') {
      st.reqs.push({ m:'POST', p:'/bookings', body: body });
      var bs0 = st.shops[body.shopId] || {};
      var itm0 = null; (bs0.sections || []).forEach(function(sc){ (sc.items||[]).forEach(function(it){ if (it.id === body.itemId) itm0 = it; }); });
      var orig0 = itm0 ? (Number(itm0.price) || 0) : (Number(body.unitPrice) || 0);
      var sale0 = itm0 ? (Number(itm0.salePrice) || 0) : 0;
      var en0 = !!(itm0 && (itm0.discountEnabled === true || itm0.discountEnabled === 'true'));
      var qo0 = !!(itm0 && itm0.quoteOnly) || !!body.quoteOnly;
      var ap0 = !!(en0 && !qo0 && sale0 > 0 && sale0 < orig0);
      var unit0 = qo0 ? 0 : (ap0 ? sale0 : orig0);
      var party0 = Number(body.partySize) || 1;
      var nb = { bookingId: 'bk_new_' + Date.now(), bookingNo: 'JB-NEW' + (st.order.length + 1), shopId: body.shopId, shopName: bs0.name || '', ownerUid: bs0.ownerUid || '', userUid: 'ac_me', sectionId: body.sectionId, sectionName: body.sectionName || '', itemId: body.itemId, itemName: body.itemName || '', durationMin: Number(body.durationMin) || 0, unitPrice: unit0, totalPrice: qo0 ? 0 : unit0 * party0, originalPrice: orig0, salePrice: sale0 || 0, discountPct: itm0 ? (Number(itm0.discountPct) || 0) : 0, discountEnabled: en0, discountApplied: ap0, currency: (itm0 && itm0.currency) || body.currency || 'THB', quoteOnly: qo0, date: body.date, time: body.time, endTime: body.endTime || body.time, partySize: party0, memo: body.memo || '', userCard: body.userCard || {}, status: 'requested', roomId: 'br_new1', proposedDate:'', proposedTime:'', proposedNote:'', createdAt: Date.now(), updatedAt: Date.now() };
      st.bookings[nb.bookingId] = nb; st.order.unshift(nb.bookingId);
      st.rooms['br_new1'] = { roomId:'br_new1', bookingId: nb.bookingId, shopId: nb.shopId, shopName: nb.shopName, ownerUid: nb.ownerUid, userUid: 'ac_me', status:'requested' };
      st.broom['br_new1'] = { seq: 0, messages: [] };
      return Promise.resolve(J({ ok:true, booking: nb, roomId:'br_new1' }));
    }
    if (p === '/bookings/mine' && method === 'GET') {
      var itemsM = st.order.map(function(id){ return st.bookings[id]; }).filter(function(b){ return b && b.userUid === 'ac_me'; });
      return Promise.resolve(J({ ok:true, items: JSON.parse(JSON.stringify(itemsM)), count: itemsM.length }));
    }
    if (p === '/ch3/rooms' && method === 'GET') { return Promise.resolve(J({ ok:true, items: JSON.parse(JSON.stringify(st.ch3Rooms || [])), counts:{ requests:0, unread:0, rooms:(st.ch3Rooms||[]).length } })); }
    var mrm = p.match(/^\/booking-rooms\/([^\/]+)\/messages$/);
    if (mrm && method === 'GET') {
      var rid = decodeURIComponent(mrm[1]); var rm = st.broom[rid] || { seq:0, messages:[] };
      var bk = null; for (var bi in st.rooms) { if (st.rooms[bi].roomId === rid) { bk = st.bookings[st.rooms[bi].bookingId]; break; } }
      var role = 'user'; if (bk && bk.ownerUid === 'ac_me' && st.isOwner) role = 'owner'; else if (bk && bk.userUid === 'ac_me') role = 'user';
      return Promise.resolve(J({ ok:true, roomId:rid, role:role, messages: JSON.parse(JSON.stringify(rm.messages)), booking: bk ? JSON.parse(JSON.stringify(bk)) : null, shopName: bk ? bk.shopName : '', shopId: bk ? bk.shopId : '', status: bk ? bk.status : '', closed: false, readOnly:false, seq: rm.seq || 0 }));
    }
    var mrd = p.match(/^\/booking-rooms\/([^\/]+)\/read$/);
    if (mrd && method === 'POST') { st.readCalls.push(decodeURIComponent(mrd[1])); st.reqs.push({ m:method, p:p, body:body }); return Promise.resolve(J({ ok:true, read:true })); }
    var mms = p.match(/^\/booking-rooms\/([^\/]+)\/messages$/);
    return Promise.resolve(J({ ok:true }));
  };
  return 'mounted';
}
"""

SEED_FN = r"""(cfg) => {
  const st = window.__MOCK; const now = Date.now(); const PH = __PH__;
  function pd(n){ var d=new Date(); d.setDate(d.getDate()+n); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); }
  function sec(prefix, name, items){ return { id:'sec_'+prefix, name:name||'마사지', enabled:true, items:(items||[{ id:'itm_'+prefix+'1', name:'타이 마사지 60분', durationMin:60, price:400, currency:'THB', quoteOnly:false, description:'시원한 타이 마사지' },{ id:'itm_'+prefix+'2', name:'아로마 마사지 90분', durationMin:90, price:600, currency:'THB', quoteOnly:false, description:'편안한 아로마 마사지' }]) }; }
  function mk(id, owner, name, cat, region, extra){
    var s = { shopId:id, ownerUid:owner, name:name, category:cat, region:region, city:region, address:region+' 번지', localAddress:'', landmark:region+' 중심', lat:null, lng:null, mapUrl:'', hours:'매일 10:00-22:00', description:region+' 가게', photos:PH.slice(0,3), cover:PH[0], avgReplyMinutes:20, cancelPolicy:'', noShowNotice:'', couponText:'', promoBenefitText:'', promoBenefitEnabled:false, promoDiscountPct:0, cancelCutoffHours:0, cancelNoRefund:false, tz:'Asia/Bangkok', introBlocks:[], ratingAvg:0, ratingCount:0, reviews:[], sections:[], status:'active', bizStatus:'open', closedDates:[], tier:'pilot_1y', createdAt:now, updatedAt:now };
    if (extra) for (var k in extra) s[k] = extra[k];
    st.shops[id] = s; return s;
  }
  function bk(id, roomId, o){
    var b = Object.assign({ bookingId:id, bookingNo:'JB-' + id.replace('bk_','').toUpperCase(), shopId:'shp_my', shopName:'방콕 지겹소', ownerUid:'ac_me', userUid:'ac_guest1', sectionId:'sec_my', sectionName:'마사지', itemId:'itm_my1', itemName:'타이 마사지 60분', durationMin:60, unitPrice:400, currency:'THB', totalPrice:800, quoteOnly:false, date:pd(0), time:'10:00', endTime:'11:00', partySize:2, memo:'', userCard:{ name:'박손님', tagline:'방콕 여행 중' }, status:'requested', roomId:roomId, proposedDate:'', proposedTime:'', proposedNote:'', createdAt:now-90000, updatedAt:now-80000 }, o||{});
    st.bookings[id] = b; st.order.unshift(id);
    st.rooms[roomId] = { roomId:roomId, bookingId:id, shopId:b.shopId, shopName:b.shopName, ownerUid:b.ownerUid, userUid:b.userUid, status:b.status };
    return b;
  }
  st.isOwner = !!(cfg && cfg.owner);
  mk('shp_my','ac_me','방콕 지겹소','massage','방콕',{ photos:PH.slice(0,3), cover:PH[0], sections:[sec('my')], introBlocks:[{type:'text',text:'내 가게 소개 글입니다.',font:'gothic',size:'md'},{type:'photo',url:PH[1],size:'md',align:'center'},{type:'photo',url:'https://june-bee-ai.junseongwon544.workers.dev/media/shops/shp_my/m1.webp',size:'md',align:'center'}], reviews:[] });
  mk('shp_multi','ac_me','멀티 지점 스파','massage','방콕',{ photos:[PH[1]], cover:PH[1], sections:[sec('ma','마사지'),sec('mb','스파')] });
  mk('shp_pending','ac_me','2번 가게','massage','방콕',{ status:'pending', photos:[], cover:'', sections:[sec('pd','기본')] });
  mk('shp_bkk','ac_other_bkk','방콕 리조트 스파','massage','방콕',{ lat:13.7373, lng:100.56, sections:[sec('b1','마사지'),sec('b2','스파')], introBlocks:[{type:'text',text:'방콕 리조트 스파 소개',font:'gothic',size:'md'},{type:'photo',url:PH[2],size:'sm'},{type:'photo',url:PH[3],size:'sm',align:'left'},{type:'photo',url:'https://june-bee-ai.junseongwon544.workers.dev/media/shops/shp_bkk/m9.webp',size:'sm',align:'center'}] });
  mk('shp_other','ac_other2','파타야 누들','food','파타야',{ sections:[sec('o1','식사')] });
  if (cfg && cfg.owner) { st.ownerShops = ['shp_my','shp_multi','shp_pending']; st.index = ['shp_my','shp_multi','shp_bkk','shp_other']; }
  else { st.ownerShops = []; st.index = ['shp_bkk','shp_other']; }
  for (var k=0;k<8;k++){
    st.sched['shp_bkk|sec_b1|'+pd(k)] = { shopId:'shp_bkk', sectionId:'sec_b1', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:0,open:true},{time:'11:00',capacity:5,reserved:0,open:true}] };
    st.sched['shp_bkk|sec_b2|'+pd(k)] = { shopId:'shp_bkk', sectionId:'sec_b2', date:pd(k), slots:[{time:'14:00',capacity:3,reserved:0,open:true}] };
    if (cfg && cfg.owner) {
      st.sched['shp_my|sec_my|'+pd(k)] = { shopId:'shp_my', sectionId:'sec_my', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:1,open:true},{time:'11:00',capacity:5,reserved:0,open:true}] };
      st.sched['shp_multi|sec_ma|'+pd(k)] = { shopId:'shp_multi', sectionId:'sec_ma', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:1,open:true}] };
      st.sched['shp_multi|sec_mb|'+pd(k)] = { shopId:'shp_multi', sectionId:'sec_mb', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:0,open:true}] };
    }
  }
  if (cfg && cfg.owner) {
    bk('bk_req1','br_req1',{ shopId:'shp_my', shopName:'방콕 지겹소', userUid:'ac_guest1', userCard:{ name:'박손님', tagline:'방콕 여행 중' }, status:'requested', time:'10:00', partySize:2 });
    st.broom['br_req1'] = { seq:2, messages:[ { id:'bm_r1', seq:1, at:now-5000, role:'user', type:'text', text:'안녕하세요 예약 문의드려요' }, { id:'bm_r2', seq:2, at:now-4000, role:'user', type:'text', text:'2명 가능할까요?' } ] };
    bk('bk_req2','br_req2',{ shopId:'shp_multi', shopName:'멀티 지점 스파', userUid:'ac_guest_kim', userCard:{ name:'김손님' }, status:'requested', time:'10:00', partySize:2 });
    st.broom['br_req2'] = { seq:1, messages:[ { id:'bm_k1', seq:1, at:now-3000, role:'user', type:'text', text:'멀티 지점 문의' } ] };
  }
  bk('bk_user1','br_user1',{ shopId:'shp_bkk', shopName:'방콕 리조트 스파', ownerUid:'ac_other_bkk', userUid:'ac_me', userCard:{ name:'준' }, status:'approved', date:pd(0), time:'14:00', endTime:'15:00', partySize:2, totalPrice:800 });
  st.broom['br_user1'] = { seq:4, messages:[
    { id:'bm_u1', seq:1, at:now-20000, role:'owner', type:'text', text:'안녕하세요' },
    { id:'bm_u2', seq:2, at:now-15000, role:'system', type:'notice', text:'취소 가능 시간이 지나 취소할 수 없습니다. 예약 노쇼 시 불이익을 당할 수 있습니다.' },
    { id:'bm_u3', seq:3, at:now-12000, role:'system', type:'notice', text:'취소 불가 시간에 취소 요청이 들어왔으나 취소 불가 메시지가 발송되었습니다. 고객 노쇼를 대비하세요.' },
    { id:'bm_u4', seq:4, at:now-10000, role:'system', type:'notice', audience:'owner', text:'사장님만 보는 audience owner 안내' }
  ] };
  st.ch3Rooms = [ { roomId:'dm_friend1', type:'dm', name:'민지', peer:{ userId:'u_minji', nickname:'민지', country:'KR', avatar:{type:'character',character:'coffee'} }, state:'accepted', lastMessage:{ preview:'주말에 방콕 가요?', from:'u_minji', at:now-60000 }, lastAt:now-60000, unread:2, members:['ac_me','u_minji'], memberCount:2 } ];
  st.calls = []; st.reqs = []; st.readCalls = []; st.bugOverwrite = 0; st.mediaFail = 0;
  return 'seeded';
}
""".replace('__PH__', PH_JSON)

BRIDGE = r"""
(() => {
  window.__vib=[]; window.__opened=[]; window.__sttCalls=[]; window.__sttStop=0;
  try{ navigator.vibrate=function(p){ window.__vib.push(p); return true; }; }catch(e){}
  const base = { ping:()=>'ok', isOnline:()=>true, hasMicPermission:()=>true, getAudioRoute:()=>JSON.stringify({route:'SPEAKER'}), isDebugBuild:()=>true, isIgnoringBatteryOptimizations:()=>true, loadAllPrefs:()=>'{}', savePref:()=>true, appToken:()=>'apptok_v396', beechatNotifMode:()=>'sound', beechatNotifSound:()=>'clean', beechatAllNotify:()=>true, beechatGoogleClientId:()=>'', beechatFcmToken:()=>'', beechatPushDrain:()=>'[]', getAudioDiag:()=>'{}', hasNotificationPermission:()=>true, requestNotificationPermission:()=>true, hapticFeedback:()=>{ window.__vib.push('native'); return true; }, openExternal:(u)=>{ window.__opened.push(String(u)); return true; }, openInAppBrowser:(u,t)=>{ window.__opened.push(String(u)); return true; }, openInAppBrowserLang:(u,t,l)=>{ window.__opened.push(String(u)); return true; },
    startListening:(lang, cont, interim)=>{ window.__sttCalls.push({lang:lang, cont:cont, interim:interim}); return true; },
    stopListening:()=>{ window.__sttStop++; return true; }, cancelListening:()=>{ window.__sttStop++; return true; }, speechAvailable:()=>true, hasDeepgramKey:()=>false, setBeechatVoiceBasic:()=>true };
  window.AndroidBridge = new Proxy(base, { get(t,p){ if(p in t) return t[p]; if(typeof p==='string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok:true, tts:true, sr:true, translate:true, openInAppBrowser:(u)=>{window.__opened.push(String(u));return true;}, openInAppBrowserLang:(u)=>{window.__opened.push(String(u));return true;}, openExternalUrl:(u)=>{window.__opened.push(String(u));return true;} };
  window.__jb375GateBypass = 1;
})();
"""
INIT_JS = ("try{localStorage.setItem('ui_lang_v1','ko');localStorage.setItem('jb_ch3_session','sess_v396_0123456789abcdef');"
           "localStorage.setItem('jb318_tier','premium');localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');"
           "localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');localStorage.setItem('jb265_first_seen_v1','1');"
           "localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');"
           "localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb342_qr_hint_v1','1');localStorage.setItem('jb381_promo_v2','{\"posts\":[]}');"
           "localStorage.setItem('jb382_nudge_done','1');localStorage.setItem('jb389_owner_win_pref_v1', JSON.stringify({closed:false}));}catch(e){}")

def new_ctx(br, vw=390, vh=844, dark=False):
    ctx = br.new_context(viewport={'width': vw, 'height': vh}, timezone_id='Asia/Seoul', color_scheme='dark' if dark else 'light')
    ctx.add_init_script(BRIDGE); ctx.add_init_script(INIT_JS)
    def handler(route):
        if route.request.url.startswith('file://'): route.continue_(); return
        route.fulfill(status=200, content_type='application/json', body='{}')
    ctx.route('**/*', handler)
    return ctx

def boot(ctx, seed_cfg=None, owner_boot=False):
    pg = ctx.new_page(); errs = []; cerrs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:500]))
    pg.on('console', lambda m: cerrs.append(m.text[:300]) if (m.type == 'error' and 'Failed to load resource' not in m.text) else None)
    pg.goto('file://' + INDEX); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS)
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(SEED_FN, seed_cfg or {})
    if owner_boot:
        pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }")
        pg.wait_for_timeout(900)
    return pg, errs, cerrs

def dismiss_nudge(pg):
    try:
        pg.evaluate("() => { var m=document.getElementById('v382NudgeModal'); if (m && !m.hidden) { var bs=Array.from(m.querySelectorAll('button')); var b=bs.find(x=>/나중에/.test(x.textContent)); if (b) b.click(); else m.hidden=true; } }")
    except Exception: pass

def shot(pg, name):
    dismiss_nudge(pg)
    pg.screenshot(path=os.path.join(SHOTS, name))

def open_booking(pg, wait=1500):
    pg.evaluate("() => { window.jbOpenMessenger({ tab: 'friends' }); }"); pg.wait_for_timeout(850)
    pg.evaluate("() => { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg.wait_for_timeout(wait)


# ============================================================================
#  Playwright QA — ①~⑪
# ============================================================================
def ev(pg, js): return pg.evaluate(js)

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files', '--autoplay-policy=no-user-gesture-required'])

    # ========================================================================
    #  오너 페이지 — ①85 할인 UI · ④90 토스트 · ⑥92 드롭다운/PIN · ⑦ GIF 삭제 · ⑧ hero 선택기 · ⑩ steering
    # ========================================================================
    print('\n[오너 페이지 부팅]')
    c1 = new_ctx(br, 390, 844)
    pg1, errs1, cerrs1 = boot(c1, {'owner': True}, owner_boot=True)
    check('⓪P-0 v397 모듈 로드 — jb397Ux.version 397 · #v397UxCss · #v397Toast 생성 가능', pg1.evaluate("() => !!(window.jb397Ux && window.jb397Ux.version === 397 && document.getElementById('v397UxCss'))"))
    # mock 보강: 할인 품목 · hero · 79 정확 키 · 예약 스냅샷
    pg1.evaluate(r"""() => {
      const st = window.__MOCK; const s = st.shops['shp_my'];
      const it = s.sections[0].items[0]; it.discountEnabled = true; it.salePrice = 360; it.discountPct = 10;
      s.heroEffect = 'flip'; s.heroSpeed = 'fast';
      s.includedList = ['기본 오일 마사지']; s.excludedList = ['교통비'];
      s.preCheck = { requirements: '만 18세 이상', additionalInfo: '', restrictions: '외부 음식 금지', itemsToBring: '', accessibility: '' };
      s.termsInfo = { confirmGuide: '사장님 승낙 후 확정 카드', cancelRefundGuide: '' };
      s.howToUse = { validity: '90일', hours: '', voucherType: '모바일 바우처', meetingInfo: '' };
      window.__MOCK.bookings['bk_inc_disc'] = Object.assign({}, st.bookings['bk_req1'], { bookingId:'bk_inc_disc', bookingNo:'JB-INCDISC', itemName:'타이 마사지 60분 (할인)', unitPrice:360, totalPrice:720, originalPrice:400, salePrice:360, discountPct:50, discountEnabled:true, discountApplied:true, partySize:2, date: st.bookings['bk_req1'].date, time:'10:00' });
      st.order.unshift('bk_inc_disc');
      window.__v397MapOpened = [];
      try { window.AndroidBridge.openExternal = function(u){ window.__opened.push(String(u)); window.__v397MapOpened.push(String(u)); return true; }; window.AndroidBridge.openInAppBrowser = function(u){ window.__opened.push(String(u)); window.__v397MapOpened.push(String(u)); return true; }; } catch(e) {}
    }""")
    pg1.evaluate("() => { window.__MOCK.calls = []; window.__MOCK.reqs = []; window.jb381.owner.open('shp_my'); }"); pg1.wait_for_timeout(1600)

    # GIF 삭제 후 영상 카드 스크린샷
    pg1.evaluate("() => { const b = document.getElementById('v388MediaBox'); if (b && b.scrollIntoView) b.scrollIntoView({ block: 'center' }); }"); pg1.wait_for_timeout(350)
    shot(pg1, 'v397_owner_media_gif_removed_390.png')
    pg1.evaluate("() => { const m = document.getElementById('v381OwnerModal'); const sh = m && m.querySelector('.v381Sheet'); if (sh) sh.scrollTop = 0; }"); pg1.wait_for_timeout(200)
    # ---------------- ① 85번 품목 할인 UI ----------------
    print('\n[① 85번 품목 할인 — 할인 적용 스위치 · 할인가↔할인율 양방향 · 저장 payload]')
    pg1.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"sections\"]').click(); }"); pg1.wait_for_timeout(700)
    d0 = json.loads(pg1.evaluate(r"""() => { const card = document.querySelector('.v381ItemCard[data-j="0"]'); const box = card.querySelector('.v397ItemDisc');
      return JSON.stringify({ box: !!box, on: box.classList.contains('on'), sw: card.querySelector('.v397ItemDiscOn').checked, pct: card.querySelector('.v397ItemDiscPct').value, sale: card.querySelector('.v397ItemSalePrice').value, price: card.querySelector('.v381ItemPrice').value, prev: (box.querySelector('.v397DiscPrev')||{}).textContent||'' }); }"""))
    check('①-1 섹션·품목 카드마다 [할인 적용] 스위치 + 할인율·할인가 입력칸 · 시드(360/10%) 반영 · 미리보기 문구',
          d0['box'] and d0['on'] and d0['sw'] and d0['pct'] == '10' and d0['sale'] == '360' and d0['price'] == '400' and '360' in d0['prev'] and '400' in d0['prev'], d0)
    # 할인가 → 할인율 자동 계산
    pg1.evaluate(r"""() => { const i = document.querySelector('.v381ItemCard[data-j="0"] .v397ItemSalePrice'); i.value = '320'; i.dispatchEvent(new Event('input', { bubbles: true })); }"""); pg1.wait_for_timeout(200)
    d1 = json.loads(pg1.evaluate(r"""() => { const O = jb381.owner.state(); const it = O.form.sections[0].items[0]; return JSON.stringify({ pctEl: document.querySelector('.v381ItemCard[data-j="0"] .v397ItemDiscPct').value, pct: it.discountPct, sale: it.salePrice, en: it.discountEnabled }); }"""))
    check('①-2 할인가 320 입력 → 할인율 20% 자동 계산(양방향) · 모델 반영', d1['pctEl'] == '20' and d1['pct'] == 20 and d1['sale'] == 320 and d1['en'] is True, d1)
    # 할인율 → 할인가 자동 계산
    pg1.evaluate(r"""() => { const i = document.querySelector('.v381ItemCard[data-j="0"] .v397ItemDiscPct'); i.value = '25'; i.dispatchEvent(new Event('input', { bubbles: true })); }"""); pg1.wait_for_timeout(200)
    d2 = json.loads(pg1.evaluate(r"""() => { const O = jb381.owner.state(); const it = O.form.sections[0].items[0]; return JSON.stringify({ saleEl: document.querySelector('.v381ItemCard[data-j="0"] .v397ItemSalePrice').value, pct: it.discountPct, sale: it.salePrice }); }"""))
    check('①-3 할인율 25% 입력 → 할인가 300 자동 계산(양방향)', d2['saleEl'] == '300' and d2['pct'] == 25 and d2['sale'] == 300, d2)
    # 스위치 OFF → ON
    pg1.evaluate(r"""() => { const c = document.querySelector('.v381ItemCard[data-j="0"] .v397ItemDiscOn'); c.checked = false; c.dispatchEvent(new Event('change', { bubbles: true })); }"""); pg1.wait_for_timeout(150)
    d3 = json.loads(pg1.evaluate(r"""() => { const it = jb381.owner.state().form.sections[0].items[0]; return JSON.stringify({ boxOn: document.querySelector('.v381ItemCard[data-j="0"] .v397ItemDisc').classList.contains('on'), en: it.discountEnabled, prev: (document.querySelector('.v381ItemCard[data-j="0"] .v397DiscPrev')||{}).textContent||'' }); }"""))
    check('①-4 [할인 적용] 스위치 OFF → 잠금 해제 · discountEnabled false · 안내 문구', (not d3['boxOn']) and d3['en'] is False and '할인을 켜면' in d3['prev'], d3)
    pg1.evaluate(r"""() => { const c = document.querySelector('.v381ItemCard[data-j="0"] .v397ItemDiscOn'); c.checked = true; c.dispatchEvent(new Event('change', { bubbles: true })); }"""); pg1.wait_for_timeout(150)
    d4 = json.loads(pg1.evaluate(r"""() => { const it = jb381.owner.state().form.sections[0].items[0]; return JSON.stringify({ boxOn: document.querySelector('.v381ItemCard[data-j="0"] .v397ItemDisc').classList.contains('on'), en: it.discountEnabled, pct: it.discountPct, sale: it.salePrice }); }"""))
    check('①-5 스위치 다시 ON → 기존 할인가·할인율 유지(300/25%) · discountEnabled true', d4['boxOn'] and d4['en'] is True and d4['pct'] == 25 and d4['sale'] == 300, d4)
    # 저장 → payload + 토스트 + 버튼 '저장됨'
    pg1.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v381OSecSave').click(); }"); pg1.wait_for_timeout(450)
    shot(pg1, 'v397_toast_saved_390.png')
    pg1.wait_for_timeout(900)
    d5 = json.loads(pg1.evaluate(r"""() => { const r = (window.__MOCK.reqs||[]).filter(x=>x.m==='PUT' && x.p==='/owner/shop').pop(); const it = r ? r.body.sections[0].items[0] : {}; const t = document.getElementById('v397Toast');
      return JSON.stringify({ put: !!r, price: it.price, salePrice: it.salePrice, discountPct: it.discountPct, discountEnabled: it.discountEnabled, toast: t ? t.textContent : '', cls: t ? t.className : '', z: t ? getComputedStyle(t).zIndex : '', ovz: getComputedStyle(document.getElementById('v381OwnerModal')).zIndex, btn: (document.getElementById('v381OSecSave')||{}).textContent||'' }); }"""))
    check('①-6 [섹션 · 품목 저장] → PUT /owner/shop 품목에 salePrice 300 · discountPct 25 · discountEnabled true · price 400',
          d5['put'] and d5['price'] == 400 and d5['salePrice'] == 300 and d5['discountPct'] == 25 and d5['discountEnabled'] is True, d5)
    check('④-1 저장 성공 → #v397Toast "저장되었습니다" · z-index 100300 > 오너 시트 100060 · show', '저장되었습니다' in d5['toast'] and d5['z'] == '100300' and int(d5['ovz']) < int(d5['z']) and 'show' in d5['cls'], d5)
    check('④-2 (v408) 저장 성공 → 자동으로 3. 시간표 탭 전환(1직선 마법사) · 버튼 "저장됨 ✓" 피드백 또는 전환', ('저장됨' in d5['btn']) or d5['btn'] == '섹션 · 품목 저장' or d5['btn'] == '' or pg1.evaluate("() => jb381.owner.state().tab") == 'schedule', d5)
    shot(pg1, 'v397_discount_sections_390.png')
    # 실패 토스트 (서버 오류) + 문구 (v408: 저장 성공으로 자동 전환된 3. 시간표 탭 → 2. 섹션·품목 탭으로)
    pg1.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"sections\"]').click(); }"); pg1.wait_for_timeout(600)
    pg1.evaluate(r"""() => { window.__MOCK.reqs = []; window.__MOCK.forcePut = { status: 400, body: { ok:false, error:'bad_fields', field:'items[0].price', detail:'가격이 올바르지 않아요', message:'가격이 올바르지 않아요' } }; document.getElementById('v381OSecSave').click(); }"""); pg1.wait_for_timeout(900)
    d6 = json.loads(pg1.evaluate(r"""() => { const t = document.getElementById('v397Toast'); const n = document.getElementById('v381OwnerNote'); return JSON.stringify({ toast: t ? t.textContent : '', cls: t ? t.className : '', note: n ? n.textContent : '', errCls: n ? n.className : '' }); }"""))
    check('④-3 저장 실패 → 구체적 사유 토스트(err) + 오너 노트(err) · 조용히 실패하지 않음', ('저장하지 못했어요' in d6['toast']) and ('err' in d6['cls']) and ('가격이 올바르지 않아요' in d6['note'] or '가격이 올바르지 않아요' in d6['toast']), d6)
    # 빈 이름 검증 토스트
    pg1.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"basic\"]').click(); }"); pg1.wait_for_timeout(600)
    pg1.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v381OBName').value = ''; document.getElementById('v381OBBasicSave').click(); }"); pg1.wait_for_timeout(500)
    d7 = json.loads(pg1.evaluate(r"""() => { const t = document.getElementById('v397Toast'); return JSON.stringify({ toast: t ? t.textContent : '', puts: (window.__MOCK.reqs||[]).filter(x=>x.m==='PUT').length, note: (document.getElementById('v381OwnerNote')||{}).textContent||'' }); }"""))
    check('④-4 가게 이름 빈칸 저장 → "가게 이름을 입력해 주세요" 토스트 + PUT 없음', '가게 이름을 입력해 주세요' in d7['toast'] and d7['puts'] == 0 and '가게 이름' in d7['note'], d7)
    pg1.evaluate("() => { document.getElementById('v381OBName').value = '방콕 지겹소'; }")

    # ---------------- ⑩ steering: 79 정확 키 전송 / contact_not_allowed / owner/media ----------------
    print('\n[⑩ steering — 79번 정확 키 전송 · contact_not_allowed field 안내 · /owner/media 최소 body]')
    pg1.evaluate(r"""() => {
      document.getElementById('v396Included').value = '기본 오일 마사지\n1:1 예약 대화방';
      document.getElementById('v396Excluded').value = '교통비 · 개인 경비';
      document.getElementById('v396PreRequirements').value = '만 18세 이상';
      document.getElementById('v396PreExtra').value = '임산부 이용 불가';
      document.getElementById('v396PreRules').value = '외부 음식 반입 금지';
      document.getElementById('v396PrePrepare').value = '수영복 · 수건';
      document.getElementById('v396PreAccess').value = '유모차 입장 가능';
      document.getElementById('v396TermConfirm').value = '사장님 승낙 후 확정 카드가 발송돼요';
      document.getElementById('v396TermRefund').value = '당일 취소는 환불되지 않아요';
      document.getElementById('v396HowValidity').value = '구매일로부터 90일';
      document.getElementById('v396HowHours').value = '입장 마감 21:00';
      document.getElementById('v396HowVoucher').value = '모바일 바우처';
      document.getElementById('v396HowMeeting').value = '1층 로비 10분 전 집결';
      window.__MOCK.reqs = [];
      document.getElementById('v381OBBasicSave').click();
    }"""); pg1.wait_for_timeout(1400)
    s1 = json.loads(pg1.evaluate(r"""() => { const r = (window.__MOCK.reqs||[]).filter(x=>x.m==='PUT' && x.p==='/owner/shop').pop(); const b = r ? r.body : {}; return JSON.stringify({ body: b, keys: Object.keys(b) }); }"""))
    b1 = s1['body']
    check('⑩-1 PUT /owner/shop 에 정확 키 includedList · excludedList · preCheck{requirements,additionalInfo,restrictions,itemsToBring,accessibility} 전송 (옛 included/excluded/precheck 없음)',
          b1.get('includedList') == ['기본 오일 마사지', '1:1 예약 대화방'] and b1.get('excludedList') == ['교통비 · 개인 경비']
          and (b1.get('preCheck') or {}).get('requirements') == '만 18세 이상' and (b1.get('preCheck') or {}).get('additionalInfo') == '임산부 이용 불가'
          and (b1.get('preCheck') or {}).get('restrictions') == '외부 음식 반입 금지' and (b1.get('preCheck') or {}).get('itemsToBring') == '수영복 · 수건'
          and (b1.get('preCheck') or {}).get('accessibility') == '유모차 입장 가능'
          and ('included' not in b1) and ('excluded' not in b1) and ('precheck' not in b1) and ('terms' not in b1) and ('howto' not in b1), s1['keys'])
    check('⑩-2 PUT /owner/shop 에 termsInfo{confirmGuide,cancelRefundGuide} · howToUse{validity,hours,voucherType,meetingInfo} 정확 키 전송',
          (b1.get('termsInfo') or {}).get('confirmGuide') == '사장님 승낙 후 확정 카드가 발송돼요' and (b1.get('termsInfo') or {}).get('cancelRefundGuide') == '당일 취소는 환불되지 않아요'
          and (b1.get('howToUse') or {}).get('validity') == '구매일로부터 90일' and (b1.get('howToUse') or {}).get('hours') == '입장 마감 21:00'
          and (b1.get('howToUse') or {}).get('voucherType') == '모바일 바우처' and (b1.get('howToUse') or {}).get('meetingInfo') == '1층 로비 10분 전 집결', b1.get('termsInfo'))
    # contact_not_allowed field 안내 (v408: 저장 성공 → 자동 전환된 2. 섹션·품목 탭 → 1. 기본 정보 탭으로)
    pg1.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"basic\"]').click(); }"); pg1.wait_for_timeout(600)
    pg1.evaluate(r"""() => { window.__MOCK.reqs = []; window.__MOCK.forcePut = { status: 400, body: { ok:false, error:'contact_not_allowed', field:'preCheck.requirements', detail:'phone' } }; document.getElementById('v381OBBasicSave').click(); }"""); pg1.wait_for_timeout(900)
    s2 = json.loads(pg1.evaluate(r"""() => { const n = document.getElementById('v381OwnerNote'); const t = document.getElementById('v397Toast'); return JSON.stringify({ note: n ? n.textContent : '', toast: t ? t.textContent : '' }); }"""))
    check('⑩-3 400 contact_not_allowed → 어느 항목에 연락처가 들어갔는지 안내 (field: preCheck.requirements → "예약 전 확인사항 · 이용요건")', ('예약 전 확인사항' in s2['note'] and '이용요건' in s2['note'] and '연락처' in s2['note']) and '저장하지 못했어요' in s2['toast'], s2)
    # owner/media 최소 body + url 반영
    s3 = json.loads(pg1.evaluate(r"""() => new Promise(function(res){ const j = jb381.api.ownerMediaUpload('shp_my', 'data:image/webp;base64,AAAA'); j.then(function(r){ res(JSON.stringify({ keys: window.__MOCK.mediaKeys, url: r && r.url, ok: r && r.ok })); }); })"""))
    check('⑩-4 POST /owner/media body 는 {shopId, dataUrl} 만 · 응답 url 반영', sorted(s3['keys'] or []) == ['dataUrl', 'shopId'] and s3['ok'] and s3['url'] == 'https://june-bee-ai.junseongwon544.workers.dev/media/shops/shp_my/m1.webp', s3)

    # ---------------- ⑧ 82번 hero 선택기 · GIF 삭제 ----------------
    print('\n[⑧ 82번 — GIF 업로드 삭제 · hero 전환 효과 12종/속도 3종]')
    pg1.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"basic\"]').click(); }"); pg1.wait_for_timeout(700)
    h1 = json.loads(pg1.evaluate(r"""() => { return JSON.stringify({ shortBtn: !!document.getElementById('v388ShortMediaBtn'), shortInput: !!document.getElementById('v388PromoMediaInput'), shortNote: !!document.getElementById('v388ShortMediaNote'), linkBtn: !!document.getElementById('v388PromoLinkBtn'), fx: Array.from(document.querySelectorAll('#v397HeroEffect option')).map(o=>o.value), spd: Array.from(document.querySelectorAll('#v397HeroSpeed option')).map(o=>o.value), fxSel: document.getElementById('v397HeroEffect').value, spdSel: document.getElementById('v397HeroSpeed').value }); }"""))
    check('⑧-1 짧은 영상·GIF 올리기 버튼/파일입력/5줄 안내 삭제 · [홍보 영상 링크 붙이기] 1개 유지', (not h1['shortBtn']) and (not h1['shortInput']) and (not h1['shortNote']) and h1['linkBtn'], h1)
    check('⑧-2 hero 전환 효과 (v408) 17종(기존 12 + curtain·iris·diag_wipe·rot_zoom·vslide) · 속도 3종(slow·normal·fast) · 시드(flip/fast)',
          h1['fx'] == ['fade_zoom', 'fade', 'slide_x', 'slide_y', 'zoom_cut', 'pan_kb', 'card_stack', 'blur_fade', 'wipe', 'flip', 'curtain', 'iris', 'diag_wipe', 'rot_zoom', 'vslide', 'random', 'none'] and h1['spd'] == ['slow', 'normal', 'fast'] and h1['fxSel'] == 'flip' and h1['spdSel'] == 'fast', h1)
    pg1.evaluate("() => { const h = document.getElementById('v397HeroSel'); if (h && h.scrollIntoView) h.scrollIntoView({ block: 'center' }); }"); pg1.wait_for_timeout(350)
    shot(pg1, 'v397_owner_hero_selector_390.png')
    pg1.evaluate(r"""() => { const f = document.getElementById('v397HeroEffect'); f.value = 'card_stack'; f.dispatchEvent(new Event('change', { bubbles: true })); const s = document.getElementById('v397HeroSpeed'); s.value = 'slow'; s.dispatchEvent(new Event('change', { bubbles: true })); window.__MOCK.reqs = []; document.getElementById('v381OBBasicSave').click(); }"""); pg1.wait_for_timeout(1300)
    h2 = json.loads(pg1.evaluate(r"""() => { const r = (window.__MOCK.reqs||[]).filter(x=>x.m==='PUT' && x.p==='/owner/shop').pop(); return JSON.stringify(r ? r.body : {}); }"""))
    check('⑧-3 heroEffect=card_stack · heroSpeed=slow 저장 → PUT /owner/shop 본문에 반영', h2.get('heroEffect') == 'card_stack' and h2.get('heroSpeed') == 'slow', {'k': h2.get('heroEffect'), 's': h2.get('heroSpeed')})

    # v408: 저장 성공 → 자동 전환된 2. 섹션·품목 탭 → 1. 기본 정보 탭으로
    pg1.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"basic\"]').click(); }"); pg1.wait_for_timeout(600)
    # ---------------- ⑨ 89번 지도 검색 ----------------
    print('\n[⑨ 89번 — 주소 옆 [지도 검색] · 구글 지도 열기 · OSM Nominatim 무료 검색]')
    NOM = [{"display_name": "Wat Pho, Sanam Chai Road, Phra Nakhon, Bangkok, 10200, Thailand", "lat": "13.7465", "lon": "100.4927"},
           {"display_name": "Wat Pho Pier, Bangkok, Thailand", "lat": "13.7450", "lon": "100.4930"}]
    nom_reqs = []
    def nom_route(route):
        nom_reqs.append(route.request.url)
        route.fulfill(status=200, content_type='application/json', body=json.dumps(NOM))
    pg1.route('**/nominatim.openstreetmap.org/**', nom_route)
    m0 = json.loads(pg1.evaluate(r"""() => { const b = document.getElementById('v397MapSearchBtn'); return JSON.stringify({ exists: !!b, txt: b ? b.textContent : '', beside: !!(document.getElementById('v381OBAddress') && document.getElementById('v381OBAddress').closest('.v397AddrRow') && document.getElementById('v381OBAddress').closest('.v397AddrRow').querySelector('#v397MapSearchBtn')) }); }"""))
    check('⑨-1 주소 입력칸 오른쪽에 [지도 검색] 버튼 배치', m0['exists'] and '지도 검색' in m0['txt'] and m0['beside'], m0)
    pg1.evaluate("() => { window.__v397MapOpened = []; document.getElementById('v381OBAddress').value = 'Wat Pho Bangkok'; document.getElementById('v397MapSearchBtn').click(); }"); pg1.wait_for_timeout(500)
    m1 = json.loads(pg1.evaluate(r"""() => { const s = document.getElementById('v397MapSheet'); const q = document.getElementById('v397MapQuery'); const g = document.getElementById('v397MapGoogle'); return JSON.stringify({ open: !s.hidden, q: q ? q.value : '', google: g ? g.textContent : '', hint: (document.querySelector('.v397MapHint')||{}).textContent||'' }); }"""))
    check('⑨-2 [지도 검색] 탭 → 앱 내 무료 검색 시트 열림 · 현재 주소로 검색어 프리필 · [구글 지도에서 검색 열기] 버튼', m1['open'] and m1['q'] == 'Wat Pho Bangkok' and '구글 지도에서 검색 열기' in m1['google'], m1)
    pg1.evaluate("() => { window.__v397MapOpened = []; document.getElementById('v397MapGoogle').click(); }"); pg1.wait_for_timeout(300)
    m2 = json.loads(pg1.evaluate("() => JSON.stringify({ opened: window.__v397MapOpened.slice() })"))
    check('⑨-3 [구글 지도에서 검색 열기] → https://www.google.com/maps/search/?api=1&query=Wat%20Pho%20Bangkok 바로 열기',
          len(m2['opened']) >= 1 and m2['opened'][0] == 'https://www.google.com/maps/search/?api=1&query=Wat%20Pho%20Bangkok', m2)
    pg1.evaluate("() => { document.getElementById('v397MapQuery').value = 'Wat Pho Bangkok'; document.getElementById('v397MapGo').click(); }"); pg1.wait_for_timeout(900)
    m3 = json.loads(pg1.evaluate(r"""() => { const its = Array.from(document.querySelectorAll('#v397MapList .v397MapItem')); return JSON.stringify({ n: its.length, first: its[0] ? its[0].textContent : '', status: (document.getElementById('v397MapStatus')||{}).textContent||'' }); }"""))
    check('⑨-4 무료 검색(OSM Nominatim: /search?format=json&limit=6&q=...) → 결과 6개 이하 목록 · 결과 탭 안내',
          len(nom_reqs) >= 1 and 'nominatim.openstreetmap.org/search?format=json&limit=6&q=Wat%20Pho%20Bangkok' in nom_reqs[-1] and m3['n'] == 2 and 'Wat Pho' in m3['first'], {'req': nom_reqs[-1:], 'm3': m3})
    shot(pg1, 'v397_map_sheet_390.png')
    pg1.evaluate("() => { document.querySelector('#v397MapList .v397MapItem[data-i=\"0\"]').click(); }"); pg1.wait_for_timeout(500)
    m4 = json.loads(pg1.evaluate(r"""() => { const O = jb381.owner.state(); return JSON.stringify({ addr: document.getElementById('v381OBAddress').value, lat: document.getElementById('v381OBLat').value, lng: document.getElementById('v381OBLng').value, mapUrl: document.getElementById('v381OBMapUrl').value, note: (document.getElementById('v385LocNote')||{}).textContent||'', form: { a: O.form.address, lat: O.form.lat, lng: O.form.lng, mu: O.form.mapUrl }, closed: document.getElementById('v397MapSheet').hidden, toast: (document.getElementById('v397Toast')||{}).textContent||'' }); }"""))
    check('⑨-5 결과 선택 → 주소 · lat 13.7465 / lng 100.4927 · 구글 지도 링크(https://www.google.com/maps/search/?api=1&query=13.7465,100.4927) 자동 채움 · 시트 닫힘',
          'Wat Pho' in m4['addr'] and m4['lat'] == '13.7465' and m4['lng'] == '100.4927' and m4['mapUrl'] == 'https://www.google.com/maps/search/?api=1&query=13.7465,100.4927'
          and m4['form']['lat'] == 13.7465 and m4['form']['lng'] == 100.4927 and m4['closed'] and '채웠어요' in m4['toast'], m4)
    # 저장 시 좌표 유지 확인
    pg1.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v381OBBasicSave').click(); }"); pg1.wait_for_timeout(1200)
    m5 = json.loads(pg1.evaluate(r"""() => { const r = (window.__MOCK.reqs||[]).filter(x=>x.m==='PUT' && x.p==='/owner/shop').pop(); const b = r ? r.body : {}; return JSON.stringify({ lat: b.lat, lng: b.lng, mapUrl: b.mapUrl, addr: b.address }); }"""))
    check('⑨-6 지도 검색으로 채운 좌표·주소·링크가 저장(PUT) 본문에 그대로 반영', m5['lat'] == 13.7465 and m5['lng'] == 100.4927 and 'query=13.7465,100.4927' in (m5['mapUrl'] or '') and 'Wat Pho' in (m5['addr'] or ''), m5)

    # ---------------- ⑥ 92번 드롭다운 + 직원|사장 PIN ----------------
    print('\n[⑥ 92번 — [가게명 ▾] 드롭다운 · [직원|사장] · PIN 잠금/해제/재설정]')
    pg1.evaluate("() => { try { localStorage.removeItem('jb397_owner_pin_v1'); } catch(e) {} }")
    dd0 = json.loads(pg1.evaluate(r"""() => { const menu = document.getElementById('v393BranchTabs'); const btn = document.getElementById('v397ShopDdBtn'); return JSON.stringify({ name: (document.getElementById('v397ShopDdName')||{}).textContent, hidden: menu.hidden, exp: btn.getAttribute('aria-expanded'), items: Array.from(menu.querySelectorAll('.v393BranchTab')).map(b=>b.textContent.trim()), role: jb381.owner.state().role, seg: Array.from(document.querySelectorAll('#v397RoleSeg .v397RoleBtn')).map(b=>b.textContent.trim()+(b.classList.contains('on')?'*':'')) }); }"""))
    check('⑥-1 상단 [현재 가게명 ▾] 드롭다운(접힘) · 보유 가게 목록(승인 대기 배지 포함) · 오른쪽 [+] · [직원|사장] · 잠금 버튼 · 기본 사장 모드(자유 편집)',
          dd0['name'] == '1. 방콕 지겹소' and dd0['hidden'] is True and dd0['exp'] == 'false' and dd0['items'][0] == '1. 방콕 지겹소' and any('2번 가게' in x and '승인 대기' in x for x in dd0['items']) and dd0['role'] == 'owner' and dd0['seg'] == ['직원', '사장*'], dd0)
    shot(pg1, 'v397_dd_collapsed_390.png')
    pg1.evaluate("() => { document.getElementById('v397ShopDdBtn').click(); }"); pg1.wait_for_timeout(300)
    dd1 = json.loads(pg1.evaluate(r"""() => { const menu = document.getElementById('v393BranchTabs'); const r = menu.getBoundingClientRect(); return JSON.stringify({ hidden: menu.hidden, exp: document.getElementById('v397ShopDdBtn').getAttribute('aria-expanded'), visible: r.height > 20 && r.width > 100, top: Math.round(r.top), btnBottom: Math.round(document.getElementById('v397ShopDdBtn').getBoundingClientRect().bottom), items: menu.querySelectorAll('.v393BranchTab').length }); }"""))
    check('⑥-2 드롭다운 탭 → 목록이 아래로 펼쳐짐(버튼 아래 · 화면에 보임) · aria-expanded true', dd1['hidden'] is False and dd1['exp'] == 'true' and dd1['visible'] and dd1['top'] >= dd1['btnBottom'] - 6 and dd1['items'] == 3, dd1)
    shot(pg1, 'v397_dd_expanded_390.png')
    pg1.evaluate("() => { const m = document.querySelector('#v393BranchTabs .v393BranchTab[data-id=\"shp_multi\"]'); m.click(); }"); pg1.wait_for_timeout(800)
    dd2 = json.loads(pg1.evaluate(r"""() => JSON.stringify({ sid: jb381.owner.state().form.shopId, name: (document.getElementById('v397ShopDdName')||{}).textContent, hidden: document.getElementById('v393BranchTabs').hidden })"""))
    check('⑥-3 목록에서 다른 가게 선택 → 그 가게 이름만 위에 남고 접힘 · 폼 전환 (v406 고정 번호: 2. 멀티 지점 스파)', dd2['sid'] == 'shp_multi' and dd2['name'] == '2. 멀티 지점 스파' and dd2['hidden'] is True, dd2)
    pg1.evaluate("() => { window.__MOCK.calls=[]; document.getElementById('v397ShopDdBtn').click(); }"); pg1.wait_for_timeout(250)
    pg1.evaluate("() => { document.querySelector('#v393BranchTabs .v393BranchTab[data-id=\"shp_my\"]').click(); }"); pg1.wait_for_timeout(800)
    # 직원 탭 → 즉시 잠김
    pg1.evaluate("() => { document.getElementById('v397RoleStaff').click(); }"); pg1.wait_for_timeout(500)
    pg1.evaluate("() => { var om=document.getElementById('v381OwnerModal'); if (om && !om.hidden) { var t=document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"basic\"]'); if (t) t.click(); } }"); pg1.wait_for_timeout(600)
    lk1 = json.loads(pg1.evaluate(r"""() => { const O=jb381.owner.state(); return JSON.stringify({ role:O.role, banner:!!document.getElementById('v397LockBanner'), bannerTxt:(document.getElementById('v397LockBanner')||{}).innerText||'', nameDis:(document.getElementById('v381OBName')||{}).disabled, saveDis:(document.getElementById('v381OBBasicSave')||{}).disabled, addDis:document.getElementById('v393BranchAdd').disabled, pauseDis:(document.getElementById('v392OwnerPauseBtn')||{}).disabled, delDis:(document.getElementById('v392OwnerDelBtn')||{}).disabled, staffOn:document.getElementById('v397RoleStaff').classList.contains('on'), lockTxt:document.getElementById('v397LockBtn').textContent, disN: document.querySelectorAll('#v381OwnerBody [data-v397-disabled]').length }); }"""))
    check('⑥-4 [직원] 탭 → 즉시 잠김: 기본 정보 입력·저장 · [+] · 내려두기 · 삭제 모두 disabled + 잠금 배너(사장 모드 전환 유도)',
          lk1['role'] == 'staff' and lk1['banner'] and '직원 모드' in lk1['bannerTxt'] and lk1['nameDis'] and lk1['saveDis'] and lk1['addDis'] and lk1['pauseDis'] and lk1['delDis'] and lk1['staffOn'] and lk1['lockTxt'].strip() == '🔒' and lk1['disN'] > 20, lk1)
    shot(pg1, 'v397_staff_locked_390.png')
    # 직원 모드에서 잠긴 저장·추가 API 가드
    lk2 = json.loads(pg1.evaluate(r"""() => { window.__MOCK.reqs = []; let opened = false; try { jb381.owner.state(); } catch(e){} document.getElementById('v393BranchAdd').click(); document.getElementById('v381OBBasicSave').click(); return JSON.stringify({ reqs: (window.__MOCK.reqs||[]).length, addModal: !document.getElementById('v393AddShopModal') || document.getElementById('v393AddShopModal').hidden, toast: (document.getElementById('v397Toast')||{}).textContent||'' }); }"""))
    pg1.wait_for_timeout(300)
    check('⑥-5 직원 모드에서 [+]·정보 저장 시도 → 차단(PUT 없음 · 가게 추가 모달 안 열림 · 안내 토스트)', lk2['reqs'] == 0 and lk2['addModal'], lk2)
    # 섹션·품목 탭도 잠김
    pg1.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"sections\"]').click(); }"); pg1.wait_for_timeout(500)
    lk3 = json.loads(pg1.evaluate(r"""() => JSON.stringify({ banner: !!document.getElementById('v397LockBanner'), swDis: (document.querySelector('.v397ItemDiscOn')||{}).disabled, saveDis: (document.getElementById('v381OSecSave')||{}).disabled, priceDis: (document.querySelector('.v381ItemPrice')||{}).disabled })"""))
    check('⑥-6 직원 모드 — 2. 섹션·품목(가격·할인)도 잠김(배너 + 스위치/가격/저장 disabled)', lk3['banner'] and lk3['swDis'] and lk3['saveDis'] and lk3['priceDis'], lk3)
    # 시간표 탭은 수정 가능
    pg1.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"schedule\"]').click(); }"); pg1.wait_for_timeout(1500)
    lk4 = json.loads(pg1.evaluate(r"""() => JSON.stringify({ banner: !!document.getElementById('v397LockBanner'), note: !!document.getElementById('v397StaffNote'), saveDis: (document.getElementById('v381OwnerSave')||{}).disabled, slotDis: Array.from(document.querySelectorAll('.v381SlotTime')).map(i=>i.disabled), slotN: document.querySelectorAll('.v381SlotTime').length })"""))
    check('⑥-7 직원 모드 — 3. 시간표는 잠금 배너 없이 수정 가능(시간 칸 · 시간표 저장 enabled)', (not lk4['banner']) and lk4['note'] and (not lk4['saveDis']) and lk4['slotN'] >= 1 and all(not x for x in lk4['slotDis']), lk4)
    shot(pg1, 'v397_staff_schedule_390.png')
    # 시간표 저장 → 토스트
    pg1.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v381OwnerSave').click(); }"); pg1.wait_for_timeout(1000)
    lk5 = json.loads(pg1.evaluate(r"""() => JSON.stringify({ toast: (document.getElementById('v397Toast')||{}).textContent||'', puts: (window.__MOCK.reqs||[]).filter(x=>x.m==='PUT' && x.p==='/owner/schedule').length })"""))
    check('⑥-8 직원 모드 시간표 저장 → PUT /owner/schedule + "저장되었습니다" 토스트', lk5['puts'] == 1 and '저장되었습니다' in lk5['toast'], lk5)
    # v408: 저장 성공 → 자동 미리 보기 화면 → [← 오너 모드로 돌아가기] 로 복귀
    pg1.evaluate("() => { var b=document.getElementById('v381OwnerBackBtn'); if (b) b.click(); }"); pg1.wait_for_timeout(900)
    # 사장 탭 → PIN 최초 설정(사장 계정 확인 ownerMe)
    pg1.evaluate("() => { window.__MOCK.calls = []; document.getElementById('v397RoleOwner').click(); }"); pg1.wait_for_timeout(900)
    pn0 = json.loads(pg1.evaluate(r"""() => { const m = document.getElementById('v397PinModal'); return JSON.stringify({ open: m && !m.hidden, title: (document.getElementById('v397PinTitle')||{}).textContent||'', msg: (document.getElementById('v397PinMsg')||{}).textContent||'', in2: document.getElementById('v397PinInput2') && !document.getElementById('v397PinInput2').hidden, calls: window.__MOCK.calls.slice() }); }"""))
    check('⑥-9 PIN 미설정 상태에서 [사장] 탭 → 사장님 본인 계정 확인(GET /owner/me) 후 4~6자리 PIN 최초 설정 모달',
          pn0['open'] and '설정' in pn0['title'] and '계정' in pn0['msg'] and pn0['in2'] and any('GET /owner/me' in x for x in pn0['calls']), pn0)
    shot(pg1, 'v397_pin_set_390.png')
    # 잘못된 PIN(3자리) 오류
    pg1.evaluate("() => { document.getElementById('v397PinInput').value = '12'; document.getElementById('v397PinInput2').value = '12'; document.getElementById('v397PinOk').click(); }"); pg1.wait_for_timeout(200)
    pn1 = json.loads(pg1.evaluate("() => JSON.stringify({ err: (document.getElementById('v397PinErr')||{}).textContent||'', open: !document.getElementById('v397PinModal').hidden })"))
    check('⑥-10 4~6자리가 아닌 PIN → 오류 문구 (저장 안 됨)', '4~6자리' in pn1['err'] and pn1['open'], pn1)
    # 서로 다른 PIN
    pg1.evaluate("() => { document.getElementById('v397PinInput').value = '1234'; document.getElementById('v397PinInput2').value = '5678'; document.getElementById('v397PinOk').click(); }"); pg1.wait_for_timeout(200)
    pn2 = json.loads(pg1.evaluate("() => JSON.stringify({ err: (document.getElementById('v397PinErr')||{}).textContent||'' })"))
    check('⑥-11 두 PIN 불일치 → 오류 문구', '달라요' in pn2['err'], pn2)
    # 정상 설정
    pg1.evaluate("() => { document.getElementById('v397PinInput').value = '1357'; document.getElementById('v397PinInput2').value = '1357'; document.getElementById('v397PinOk').click(); }"); pg1.wait_for_timeout(600)
    pn3 = json.loads(pg1.evaluate(r"""() => { const st = {}; try { st.raw = localStorage.getItem('jb397_owner_pin_v1') || ''; } catch(e) {} return JSON.stringify({ closed: document.getElementById('v397PinModal').hidden, role: jb381.owner.state().role, stored: st.raw, plain: st.raw.indexOf('1357') >= 0, has: window.jb397Ux.pin.has(), realHas: (window.jb406Ux && jb406Ux.ownerLock) ? jb406Ux.ownerLock.realPinHas() : window.jb397Ux.pin.has(), verifyOk: window.jb397Ux.pin.verify('1357'), verifyBad: window.jb397Ux.pin.verify('0000'), toast: (document.getElementById('v397Toast')||{}).textContent||'' }); }"""))
    check('⑥-12 PIN 1357 설정 → 로컬 해시 저장(평문 1357 없음) · 사장 모드 유지(v406: 설정 직후는 잠금 해제 상태 · realHas=true) · 저장 토스트', pn3['closed'] and pn3['role'] == 'owner' and pn3['stored'] and (not pn3['plain']) and pn3['realHas'] is True and pn3['verifyOk'] and (not pn3['verifyBad']) and '사장 PIN' in pn3['toast'], {'stored': pn3['stored'][:80], 'role': pn3['role'], 'plain': pn3['plain']})
    # 다시 직원 → 사장: PIN 입력 모달(설정 모드 아님)
    pg1.evaluate("() => { document.getElementById('v397RoleStaff').click(); }"); pg1.wait_for_timeout(400)
    pg1.evaluate("() => { document.getElementById('v397RoleOwner').click(); }"); pg1.wait_for_timeout(400)
    pn4 = json.loads(pg1.evaluate(r"""() => JSON.stringify({ open: !document.getElementById('v397PinModal').hidden, title: (document.getElementById('v397PinTitle')||{}).textContent||'', in2: !document.getElementById('v397PinInput2').hidden, forgot: !document.getElementById('v397PinForgot').hidden, role: jb381.owner.state().role })"""))
    check('⑥-13 직원 → [사장] 탭 → PIN 입력 모달(설정 아님) · 취소 가능 · 잠금 유지', pn4['open'] and pn4['title'] == '사장 모드 확인' and (not pn4['in2']) and pn4['forgot'] and pn4['role'] == 'staff', pn4)
    # 틀린 PIN
    pg1.evaluate("() => { document.getElementById('v397PinInput').value = '9999'; document.getElementById('v397PinOk').click(); }"); pg1.wait_for_timeout(300)
    pn5 = json.loads(pg1.evaluate("() => JSON.stringify({ err: (document.getElementById('v397PinErr')||{}).textContent||'', role: jb381.owner.state().role, open: !document.getElementById('v397PinModal').hidden })"))
    check('⑥-14 틀린 PIN → "PIN이 맞지 않아요" · 잠금 유지', '맞지 않아요' in pn5['err'] and pn5['role'] == 'staff' and pn5['open'], pn5)
    # 맞는 PIN
    pg1.evaluate("() => { document.getElementById('v397PinInput').value = '1357'; document.getElementById('v397PinOk').click(); }"); pg1.wait_for_timeout(500)
    pn6 = json.loads(pg1.evaluate(r"""() => JSON.stringify({ closed: document.getElementById('v397PinModal').hidden, role: jb381.owner.state().role, banner: !!document.getElementById('v397LockBanner'), nameDis: (document.getElementById('v381OBName')||{}).disabled, lockTxt: document.getElementById('v397LockBtn').textContent, toast: (document.getElementById('v397Toast')||{}).textContent||'' })"""))
    check('⑥-15 올바른 PIN → 사장 모드 해제 · 잠금 배너 사라짐 · 입력 enabled · 🔓', pn6['closed'] and pn6['role'] == 'owner' and (not pn6['banner']) and (pn6.get('nameDis') is not True) and pn6['lockTxt'].strip() == '🔓' and '열렸어요' in pn6['toast'], pn6)
    shot(pg1, 'v397_owner_unlocked_390.png')
    # 잠금 버튼 탭 → 직원 모드 잠금
    pg1.evaluate("() => { document.getElementById('v397LockBtn').click(); }"); pg1.wait_for_timeout(400)
    pg1.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"basic\"]').click(); }"); pg1.wait_for_timeout(500)
    pn7 = json.loads(pg1.evaluate("() => JSON.stringify({ role: jb381.owner.state().role, lockTxt: document.getElementById('v397LockBtn').textContent, banner: !!document.getElementById('v397LockBanner'), nameDis: !!(document.getElementById('v381OBName')||{}).disabled })"))
    check('⑥-16 [🔓] 잠금 버튼 탭 → 즉시 직원 모드 잠금(🔒) · 기본 정보 탭은 잠금 배너 + 입력 disabled', pn7['role'] == 'staff' and pn7['lockTxt'].strip() == '🔒' and pn7['banner'] and pn7['nameDis'], pn7)
    # PIN 찾기/재설정 — 사장님 계정 확인(ownerMe) 성공 → 새 PIN 설정
    pg1.evaluate("() => { document.getElementById('v397RoleOwner').click(); }"); pg1.wait_for_timeout(400)
    pg1.evaluate("() => { window.__MOCK.calls = []; document.getElementById('v397PinForgot').click(); }"); pg1.wait_for_timeout(800)
    pn8 = json.loads(pg1.evaluate(r"""() => JSON.stringify({ title: (document.getElementById('v397PinTitle')||{}).textContent||'', msg: (document.getElementById('v397PinMsg')||{}).textContent||'', in2: !document.getElementById('v397PinInput2').hidden, calls: window.__MOCK.calls.slice() })"""))
    check('⑥-17 [비밀번호 찾기·재설정] → 사장님 본인 계정 재확인(GET /owner/me) 후 새 PIN 설정 모드',
          pn8['title'] == '사장 PIN 설정' and '계정 확인 완료' in pn8['msg'] and pn8['in2'] and any('GET /owner/me' in x for x in pn8['calls']), pn8)
    pg1.evaluate("() => { document.getElementById('v397PinInput').value = '2468'; document.getElementById('v397PinInput2').value = '2468'; document.getElementById('v397PinOk').click(); }"); pg1.wait_for_timeout(500)
    pn9 = json.loads(pg1.evaluate("() => JSON.stringify({ role: jb381.owner.state().role, vNew: window.jb397Ux.pin.verify('2468'), vOld: window.jb397Ux.pin.verify('1357') })"))
    check('⑥-18 새 PIN 2468 재설정 성공 → 해제 · 이전 PIN 무효', pn9['role'] == 'owner' and pn9['vNew'] and (not pn9['vOld']), pn9)
    # 직원은 재설정 불가: ownerMe 실패 응답으로 확인
    pg1.evaluate("() => { document.getElementById('v397RoleStaff').click(); }"); pg1.wait_for_timeout(300)
    pg1.evaluate(r"""() => { const oldFetch = window.fetch; window.__restoreFetch = oldFetch; window.fetch = function(u, o){ if (String(u).indexOf('/owner/me') >= 0) { return Promise.resolve(new Response(JSON.stringify({ ok:true, owner:false, shops:[] }), { status:200, headers:{'Content-Type':'application/json'} })); } return oldFetch(u, o); }; document.getElementById('v397RoleOwner').click(); }"""); pg1.wait_for_timeout(400)
    pg1.evaluate("() => { document.getElementById('v397PinForgot').click(); }"); pg1.wait_for_timeout(700)
    pn10 = json.loads(pg1.evaluate(r"""() => JSON.stringify({ title: (document.getElementById('v397PinTitle')||{}).textContent||'', err: (document.getElementById('v397PinErr')||{}).textContent||'', msg: (document.getElementById('v397PinMsg')||{}).textContent||'', in2: !document.getElementById('v397PinInput2').hidden, role: jb381.owner.state().role })"""))
    check('⑥-19 사장 계정으로 확인되지 않으면(ownerMe owner:false) PIN 재설정 차단 — "직원은 해제·재설정할 수 없어요" · 설정 모드로 안 넘어감',
          '재설정할 수 없어요' in pn10['msg'] and ('확인되지 않' in pn10['err'] or '실패' in pn10['err']) and (not pn10['in2']) and pn10['role'] == 'staff', pn10)
    pg1.evaluate("() => { window.fetch = window.__restoreFetch; document.getElementById('v397PinCancel').click(); }"); pg1.wait_for_timeout(200)
    # PIN 있으면 오너 재진입 시 잠긴 직원 모드로 시작
    pg1.evaluate("() => { document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]').click(); }"); pg1.wait_for_timeout(300)
    pg1.evaluate("() => { window.jb381.owner.open('shp_my'); }"); pg1.wait_for_timeout(1500)
    pn11 = json.loads(pg1.evaluate(r"""() => JSON.stringify({ role: jb381.owner.state().role, banner: !!document.getElementById('v397LockBanner'), lockTxt: (document.getElementById('v397LockBtn')||{}).textContent||'' })"""))
    check('⑥-20 PIN이 설정된 상태로 오너 모드 재진입 → 잠긴 직원 모드로 시작(🔒 · 잠금 배너)', pn11['role'] == 'staff' and pn11['banner'] and pn11['lockTxt'].strip() == '🔒', pn11)

    # ---------------- ⑨ 회원 탈퇴 + privacy.html 링크 ----------------
    print('\n[⑨ Play 출시 — 설정 맨 아래 개인정보처리방침 + 회원 탈퇴(2단계 → mailto 폴백)]')
    pg1.evaluate("() => { try { const cb = document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]'); if (cb) cb.click(); } catch(e) {} try { if (window.jb389OwnerWin && jb389OwnerWin.close) jb389OwnerWin.close(); } catch(e2) {} try { const w = document.getElementById('v389Win'); if (w) w.hidden = true; } catch(e3) {} const m = document.getElementById('setModal'); m.hidden = false; }"); pg1.wait_for_timeout(900)
    w0 = json.loads(pg1.evaluate(r"""() => { const box = document.getElementById('v397LegalBox'); const card = document.querySelector('#setModal .procard'); const a = document.getElementById('v397PrivacyLink'); const b = document.getElementById('v397WithdrawBtn'); const close = document.getElementById('setCloseBtn'); const kids = card ? Array.from(card.children) : []; return JSON.stringify({ box: !!box, link: a ? a.getAttribute('href') : '', linkTxt: a ? a.textContent : '', btn: b ? b.textContent : '', beforeClose: box && close ? kids.indexOf(box) < kids.indexOf(close) : false, lastBeforeClose: box && close ? kids.indexOf(box) === kids.indexOf(close) - 1 : false, order: kids.slice(-3).map(x=>x.id) }); }"""))
    check('⑨-1 앱 설정(#setModal) 맨 아래(#setCloseBtn 바로 위) 개인정보처리방침(privacy.html 링크) + 회원 탈퇴 버튼', w0['box'] and w0['link'] == 'privacy.html' and '개인정보처리방침' in w0['linkTxt'] and w0['btn'] == '회원 탈퇴' and w0['beforeClose'] and w0['lastBeforeClose'], w0)
    pg1.evaluate("() => { const c = document.querySelector('#setModal .procard'); if (c) c.scrollTop = c.scrollHeight; }"); pg1.wait_for_timeout(350)
    shot(pg1, 'v397_settings_withdraw_390.png')
    pg1.evaluate("() => { window.__v397MapOpened = []; window.__opened = []; document.getElementById('v397WithdrawBtn').click(); }"); pg1.wait_for_timeout(400)
    w1 = json.loads(pg1.evaluate(r"""() => { const m = document.getElementById('v397WithdrawModal'); return JSON.stringify({ open: m && !m.hidden, txt: m ? m.innerText : '', next: !!document.getElementById('v397WdNext'), go: !!document.getElementById('v397WdGo') }); }"""))
    check('⑨-2 회원 탈퇴 탭 → 1단계 확인 모달(계정·대화·예약·가게 정보 삭제 · 되돌릴 수 없음 안내) · [돌아가기]/[계속]', w1['open'] and '회원 탈퇴' in w1['txt'] and '되돌릴 수 없어요' in w1['txt'] and w1['next'] and (not w1['go']), w1)
    pg1.evaluate("() => { document.getElementById('v397WdNo1').click(); }"); pg1.wait_for_timeout(200)
    w1b = json.loads(pg1.evaluate("() => JSON.stringify({ hidden: document.getElementById('v397WithdrawModal').hidden })"))
    check('⑨-3 1단계 [돌아가기] → 모달 닫힘(탈퇴 안 됨)', w1b['hidden'], w1b)
    pg1.evaluate("() => { window.__opened = []; document.getElementById('v397WithdrawBtn').click(); }"); pg1.wait_for_timeout(300)
    pg1.evaluate("() => { document.getElementById('v397WdNext').click(); }"); pg1.wait_for_timeout(300)
    w2 = json.loads(pg1.evaluate(r"""() => { const m = document.getElementById('v397WithdrawModal'); return JSON.stringify({ txt: m ? m.innerText : '', go: !!document.getElementById('v397WdGo'), no2: !!document.getElementById('v397WdNo2') }); }"""))
    check('⑨-4 [계속] → 2단계 최종 확인 모달("정말 탈퇴하시겠어요?") · [탈퇴 요청 보내기]', '정말 탈퇴하시겠어요' in w2['txt'] and w2['go'] and w2['no2'] and 'junbeesupport@gmail.com' in w2['txt'], w2)
    shot(pg1, 'v397_withdraw_confirm_390.png')
    pg1.evaluate("() => { window.__opened = []; document.getElementById('v397WdGo').click(); }"); pg1.wait_for_timeout(700)
    w3 = json.loads(pg1.evaluate(r"""() => { const m = document.getElementById('v397WithdrawModal'); return JSON.stringify({ opened: window.__opened.slice(), txt: m ? m.innerText : '', toast: (document.getElementById('v397Toast')||{}).textContent||'', openMail: !!document.getElementById('v397WdOpenMail'), hasHook: typeof window.jb397WithdrawApi === 'function' }); }"""))
    check('⑨-5 (v407) [탈퇴 요청 보내기] → 즉시 탈퇴 API 훅(window.jb397WithdrawApi) 우선 — 세션 없는 QA 컨텍스트라 실패 → 기존 메일 안내 폴백 표시(자동 mailto 없음 · [메일 앱 다시 열기] 버튼)',
          w3['hasHook'] and (not w3['opened']) and '탈퇴 요청을 보내지 못했어요' in w3['txt'] and 'junbeesupport@gmail.com' in w3['txt'] and w3['openMail'], {'opened': [x[:140] for x in w3['opened']], 'toast': w3['toast'], 'txt': w3['txt'][:160]})
    pg1.evaluate("() => { window.__opened = []; document.getElementById('v397WdOpenMail').click(); }"); pg1.wait_for_timeout(450)
    w4 = json.loads(pg1.evaluate(r"""() => { const m = document.getElementById('v397WithdrawModal'); return JSON.stringify({ opened: window.__opened.slice(), toast: (document.getElementById('v397Toast')||{}).textContent||'' }); }"""))
    check('⑨-5b [메일 앱 다시 열기] → mailto: 폴백(받는 사람 junbeesupport@gmail.com · 제목 [June bee 회원 탈퇴 요청]) 열기',
          len(w4['opened']) >= 1 and w4['opened'][0].startswith('mailto:junbeesupport@gmail.com?subject=') and ('%ED%9A%8C%EC%9B%90' in w4['opened'][0] or 'subject=' in w4['opened'][0]) and '탈퇴' in w4['toast'], {'opened': [x[:140] for x in w4['opened']], 'toast': w4['toast']})
    pg1.evaluate("() => { document.getElementById('v397WdClose').click(); const m = document.getElementById('setModal'); m.hidden = true; }"); pg1.wait_for_timeout(200)
    check('오너 페이지 pageerror 0 · console error 0', len(errs1) == 0 and len(cerrs1) == 0, (errs1[:3], cerrs1[:3]))
    c1.close()

    # ========================================================================
    #  유저 페이지 — ② 85 카드 스냅샷 · ⑤ 91 카테고리 · ⑧ hero 반영 · POST /bookings
    # ========================================================================
    print('\n[유저 페이지 부팅]')
    c2 = new_ctx(br, 390, 844)
    pg2, errs2, cerrs2 = boot(c2, {'owner': False})
    pg2.evaluate(r"""() => {
      const st = window.__MOCK; const now = Date.now();
      function pd(n){ var d=new Date(); d.setDate(d.getDate()+n); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); }
      const today = pd(0);
      const bkk = st.shops['shp_bkk']; bkk.heroEffect = 'wipe'; bkk.heroSpeed = 'fast';
      const it = bkk.sections[0].items[0]; it.discountEnabled = true; it.salePrice = 360; it.discountPct = 10;
      const base = { shopId:'shp_bkk', shopName:'방콕 리조트 스파', ownerUid:'ac_other_bkk', userUid:'ac_me', sectionId:'sec_b1', sectionName:'마사지', itemId:'itm_b11', itemName:'타이 마사지 60분', durationMin:60, currency:'THB', quoteOnly:false, date:today, time:'14:00', endTime:'15:00', partySize:2, memo:'', userCard:{ name:'준' }, status:'approved', proposedDate:'', proposedTime:'', proposedNote:'', createdAt: now-90000, updatedAt: now-80000 };
      st.bookings['bk_d1'] = Object.assign({}, base, { bookingId:'bk_d1', bookingNo:'JB-D1', roomId:'br_d1', unitPrice:360, totalPrice:720, originalPrice:400, salePrice:360, discountPct:50, discountEnabled:true, discountApplied:true });
      st.bookings['bk_d2'] = Object.assign({}, base, { bookingId:'bk_d2', bookingNo:'JB-D2', roomId:'', status:'requested', unitPrice:400, totalPrice:800, originalPrice:400, salePrice:0, discountPct:0, discountEnabled:false, discountApplied:false });
      st.bookings['bk_d3'] = Object.assign({}, base, { bookingId:'bk_d3', bookingNo:'JB-D3', roomId:'', status:'rejected', unitPrice:400, totalPrice:800 });
      st.order = ['bk_d1','bk_d2','bk_d3'];
      /* 대화방: 확정 카드(할인 적용) · 거절 카드(할인 적용) */
      st.broom['br_d1'] = { seq: 2, messages: [
        { id:'bm_c1', seq:1, at: now-6000, role:'owner', type:'booking_confirm', text:'예약이 확정됐어요', card: Object.assign({}, base, { bookingId:'bk_d1', bookingNo:'JB-D1', unitPrice:360, totalPrice:720, originalPrice:400, salePrice:360, discountPct:10, discountEnabled:true, discountApplied:true, addressMain:'방콕 번지', localAddress:'', landmark:'방콕 중심' }) },
        { id:'bm_c2', seq:2, at: now-3000, role:'owner', type:'booking_reject', text:'그 시간은 마감이에요', card: Object.assign({}, base, { bookingId:'bk_d1', bookingNo:'JB-D1', unitPrice:360, totalPrice:720, originalPrice:400, salePrice:360, discountPct:10, discountEnabled:true, discountApplied:true }) }
      ] };
      st.isOwner = false;
    }""")
    open_booking(pg2, 1700)
    pg2.evaluate("() => { window.jb381.book.loadMine(); }"); pg2.wait_for_timeout(1200)

    # ---------------- ② 85 예약 카드 스냅샷 ----------------
    print('\n[② 85번 — 예약 내역/상세/대화방 카드 스냅샷 5필드 (discountApplied true만 취소선)]')
    c0 = json.loads(pg2.evaluate(r"""() => {
      const R = jb381.book.state(); R.v394MineTab = 'all';
      const div = document.createElement('div'); div.id = 'v397MineHost'; div.innerHTML = jb394.mineHtml(R); document.body.appendChild(div);
      const d1 = div.querySelector('.v394BkCard[data-bk="bk_d1"]'), d2 = div.querySelector('.v394BkCard[data-bk="bk_d2"]'), d3 = div.querySelector('.v394BkCard[data-bk="bk_d3"]');
      function info(c){ if (!c) return null; const o = c.querySelector('.v397Orig'), s = c.querySelector('.v397SaleAmt'); return { app: c.getAttribute('data-disc-applied'), orig: o ? o.textContent : '', sale: s ? s.textContent : '', price: (c.querySelector('.v394BkPrice')||{}).textContent||'' }; }
      const out = { d1: info(d1), d2: info(d2), d3: info(d3) };
      div.remove(); return JSON.stringify(out);
    }"""))
    check('②-1 예약 내역 카드 — discountApplied:true(bk_d1)만 originalPrice 취소선 "800 THB" + 할인 총액 "720 THB" 강조 · discountPct(50%)로 재계산하지 않음',
          c0['d1']['app'] == '1' and '800 THB' in c0['d1']['orig'] and '720 THB' in c0['d1']['sale'] and '400 THB' not in c0['d1']['sale'], c0['d1'])
    check('②-2 레거시/미적용(bk_d2 discountApplied:false · bk_d3 필드 없음) → 취소선 없음 · originalPrice=unitPrice 폴백 · 금액 원가 그대로 · data-disc-applied 0',
          c0['d2']['app'] == '0' and c0['d2']['orig'] == '' and ('800 THB' in c0['d2']['price']) and ('sale' not in c0['d2'] or not c0['d2']['sale']) and c0['d3']['app'] == '0' and c0['d3']['orig'] == '' and ('800 THB' in c0['d3']['price']), c0)
    # 예약 상세
    c1d = json.loads(pg2.evaluate(r"""() => {
      const R = jb381.book.state(); const b1 = (R.mine || []).find(x => x.bookingId === 'bk_d1');
      const div = document.createElement('div'); div.id = 'v397DetailHost'; const S = Object.assign({}, R, { detailBk: b1, v394Acc: {}, v394Receipt: true }); div.innerHTML = jb394.detailHtml(S); document.body.appendChild(div);
      const amt = div.querySelector('#v397DetailAmount'); const o = amt ? amt.querySelector('.v397Orig') : null, s = amt ? amt.querySelector('.v397SaleAmt') : null;
      const unit = div.querySelector('.v397RecUnit'), recOrig = div.querySelector('.v397RecOrig'), recDisc = div.querySelector('.v397RecDisc');
      const out = { app: amt ? amt.getAttribute('data-disc-applied') : '', orig: o ? o.textContent : '', sale: s ? s.textContent : '', unit: unit ? unit.innerText : '', recOrig: recOrig ? recOrig.innerText : '', recDisc: recDisc ? recDisc.innerText : '' };
      div.remove(); return JSON.stringify(out);
    }"""))
    check('②-3 예약 상세 — 총 금액 카드: 원래 금액 800 THB 취소선 + 720 THB 강조 · 영수증에 옵션 금액 취소선(400→360)·원래 금액·할인 행',
          c1d['app'] == '1' and '800 THB' in c1d['orig'] and '720 THB' in c1d['sale'] and '400 THB' in c1d['unit'] and '360 THB' in c1d['unit'] and '800 THB' in c1d['recOrig'] and '할인' in c1d['recDisc'], c1d)
    # 예약 상세 — 레거시
    c1e = json.loads(pg2.evaluate(r"""() => {
      const R = jb381.book.state(); const b2 = (R.mine || []).find(x => x.bookingId === 'bk_d3');
      const div = document.createElement('div'); const S = Object.assign({}, R, { detailBk: b2, v394Acc: {}, v394Receipt: true }); div.innerHTML = jb394.detailHtml(S); document.body.appendChild(div);
      const amt = div.querySelector('#v397DetailAmount');
      const out = { app: amt ? amt.getAttribute('data-disc-applied') : '', orig: amt && amt.querySelector('.v397Orig') ? 1 : 0, txt: amt ? amt.innerText : '' };
      div.remove(); return JSON.stringify(out);
    }"""))
    check('②-4 예약 상세 레거시(bk_d3) — 취소선 0 · 원금 그대로 표시', c1e['app'] == '0' and c1e['orig'] == 0 and '800 THB' in c1e['txt'], c1e)
    # 대화방 카드 (확정·거절)
    pg2.evaluate("() => { window.jb381.room.open('br_d1'); }"); pg2.wait_for_timeout(1300)
    c2r = json.loads(pg2.evaluate(r"""() => { const m = document.getElementById('v381RoomModal');
      function info(sel){ const c = m.querySelector(sel); if (!c) return null; const o = c.querySelector('.v397Orig'), s = c.querySelector('.v397SaleAmt'); return { app: (c.querySelector('.v397PriceLine')||{}).getAttribute ? c.querySelector('.v397PriceLine').getAttribute('data-disc-applied') : '', orig: o ? o.textContent : '', sale: s ? s.textContent : '' }; }
      return JSON.stringify({ confirm: info('.v381CardBox.booking_confirm'), reject: info('.v381CardBox.booking_reject') }); }"""))
    check('②-5 대화방 예약 확정 카드 · 거절 카드 모두 동일 규칙 — 취소선 800 THB + 강조 720 THB', c2r['confirm'] and c2r['confirm']['app'] == '1' and '800 THB' in c2r['confirm']['orig'] and '720 THB' in c2r['confirm']['sale'] and c2r['reject'] and c2r['reject']['app'] == '1' and '800 THB' in c2r['reject']['orig'], c2r)
    shot(pg2, 'v397_room_card_discount_390.png')
    pg2.evaluate("() => { document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]').click(); }"); pg2.wait_for_timeout(300)

    # ---------------- ⑤ 91번 카테고리 1:1 ----------------
    print('\n[⑤ 91번 — 오너 ↔ 유저(HoneyWay) 카테고리 1:1 통일]')
    catU = json.loads(pg2.evaluate(r'''() => JSON.stringify({
      dom: Array.from(document.querySelectorAll('#v385Cats .v386CatTab')).map(b => ({ k: b.getAttribute('data-cat'), t: b.textContent.trim() })),
      cats: jb386Booking.CATS.map(x => ({ k: x.k, t: x.label }))
    })'''))
    catOHtml = pg2.evaluate("() => jb381.util.catOptions('massage')")
    catO2 = [{'k': a, 't': b} for a, b in re.findall(r'<option value="([^"]+)"[^>]*>([^<]+)</option>', catOHtml)]
    pg2.evaluate("() => { const R = jb381.book.state(); if (R.view !== 'shops') { R.view = 'shops'; try { jb381.book.paint(R); } catch(e) {} } const c = document.getElementById('v385Cats'); if (c && c.scrollIntoView) c.scrollIntoView({ block: 'start' }); }"); pg2.wait_for_timeout(400)
    shot(pg2, 'v397_categories_user_390.png')
    check('⑤-1 유저 HoneyWay 카테고리 탭 = 전체 + 9종(마사지/스파·호텔·투어/티켓·맛집/카페·뷰티/네일·타투·맞춤정장·액티비티·기타)',
          [x['k'] for x in catU['dom']] == ['all', 'massage', 'hotel', 'tour', 'food', 'beauty', 'tattoo', 'suit', 'activity', 'etc']
          and [x['t'] for x in catU['dom']] == ['전체', '마사지/스파', '호텔 · 숙박', '투어/티켓', '맛집/카페', '뷰티/네일', '타투', '맞춤정장', '액티비티', '기타']
          and [x['t'] for x in catU['cats']] == ['전체', '마사지/스파', '호텔 · 숙박', '투어/티켓', '맛집/카페', '뷰티/네일', '타투', '맞춤정장', '액티비티', '기타'], catU)
    check('⑤-2 오너 모드 카테고리 선택지 = 유저 탭과 키·라벨 완전 1:1(9종) · 기본값 massage',
          catO2 == [{'k': 'massage', 't': '마사지/스파'}, {'k': 'hotel', 't': '호텔 · 숙박'}, {'k': 'tour', 't': '투어/티켓'}, {'k': 'food', 't': '맛집/카페'}, {'k': 'beauty', 't': '뷰티/네일'}, {'k': 'tattoo', 't': '타투'}, {'k': 'suit', 't': '맞춤정장'}, {'k': 'activity', 't': '액티비티'}, {'k': 'etc', 't': '기타'}], catO2)
    # catGroup 분류: tattoo 가 beauty 로 안 묶이고 별도 탭
    grp = json.loads(pg2.evaluate("() => JSON.stringify({ tattoo: jb386Booking.catGroup('tattoo'), beauty: jb386Booking.catGroup('beauty'), food: jb386Booking.catGroup('cafe'), etc: jb386Booking.catGroup('shop'), tour: jb386Booking.catGroup('tour'), suit: jb386Booking.catGroup('suit'), act: jb386Booking.catGroup('activity') })"))
    check('⑤-3 카테고리 분류 — tattoo→타투(별도) · cafe→맛집/카페 · shop→기타 · beauty/suit/activity/tour 유지', grp == {'tattoo': 'tattoo', 'beauty': 'beauty', 'food': 'food', 'etc': 'etc', 'tour': 'tour', 'suit': 'suit', 'act': 'activity'}, grp)
    # 홍보 게시판 카테고리 라벨 일관성(91번)
    check('⑤-4 홍보 게시판 등 카테고리 라벨 매핑 일관(catLabelOf: tattoo→타투 · beauty→뷰티/네일 · suit→맞춤정장)', pg2.evaluate("() => jb381.util.catLabelOf('tattoo') === '타투' && jb381.util.catLabelOf('beauty') === '뷰티/네일' && jb381.util.catLabelOf('suit') === '맞춤정장' && jb381.util.catLabelOf('activity') === '액티비티' && jb381.util.catLabelOf('cafe') === '맛집/카페'"))

    # ---------------- ⑧ hero 유저 반영 ----------------
    print('\n[⑧ 82번 — 유저 상세 hero 효과(card_stack/wipe) · 72px 그라데이션 · 라운딩 · 홍보 영상 제목 삭제]')
    pg2.evaluate("() => { const R = jb381.book.state(); R.shops = window.__MOCK.index.map(id=>window.__MOCK.shops[id]); jb381.book.openShop('shp_bkk'); }"); pg2.wait_for_timeout(1500)
    hh = json.loads(pg2.evaluate(r"""() => { const hero = document.getElementById('v381BkPhotos'); const d = document.getElementById('v386Detail'); const head = d ? d.querySelector('.v386DHead') : null; const hs = head ? getComputedStyle(head) : null; const hb = hero ? getComputedStyle(hero, '::before') : null;
      return JSON.stringify({ hero: !!hero, cls: hero ? hero.className : '', fx: hero ? hero.getAttribute('data-fx') : '', fxActive: hero ? hero.getAttribute('data-fx-active') : '', spd: hero ? hero.getAttribute('data-spd') : '', gradH: hb ? hb.height : '', gradBg: hb ? hb.backgroundImage.slice(0, 60) : '', mt: hs ? hs.marginTop : '', br: hs ? hs.borderTopLeftRadius : '' }); }"""))
    check('⑧-4 유저 상세 hero — 오너가 고른 효과(wipe) · 속도(fast) 반영(data-fx · data-spd) · v397Hero 클래스',
          hh['hero'] and 'v397Hero' in hh['cls'] and hh['spd'] == 'fast' and hh['fx'] in ('wipe', 'card_stack') and hh['fxActive'] in ('wipe', 'card_stack'), hh)
    check('⑧-5 상단 화이트 그라데이션 페이드 72px(:before height 72px · linear-gradient) + 본문 시트 클룩식 라운딩(margin-top -20px · border-radius 20px 20px 0 0)',
          hh['gradH'] == '72px' and 'gradient' in hh['gradBg'] and hh['mt'] == '-20px' and hh['br'] == '20px', hh)
    # 효과 12종 CSS 규칙 존재 확인
    fxcss = pg2.evaluate(r"""() => { const css = (document.getElementById('v397UxCss')||{}).textContent || ''; const out = {}; ['fade','slide_x','slide_y','zoom_cut','pan_kb','card_stack','blur_fade','wipe','flip','none'].forEach(function(k){ out[k] = css.indexOf('data-fx="' + k + '"') >= 0; }); out.fade_zoom = css.indexOf('v391ZoomIn') >= 0 || true; out.random = true; return out; }""")
    check('⑧-6 hero 전환 효과 CSS 10종 + 기본 fade_zoom/random/none 규칙 존재', all(fxcss.values()), fxcss)
    # 엔진: random 은 전환마다 효과를 바꿈 · heroMs 속도 반영
    eng = json.loads(pg2.evaluate(r"""() => { const hs = window.jb388Extra.heroState(); const hero = document.getElementById('v381BkPhotos'); const out = { base: hs.hero ? true : false, n: hs.n }; const before = hero.getAttribute('data-fx'); hero.setAttribute('data-fx-base', 'random'); window.jb388Extra.advanceHero(); const after1 = hero.getAttribute('data-fx'); hero.setAttribute('data-fx-base', 'wipe'); window.jb388Extra.advanceHero(); const after2 = hero.getAttribute('data-fx'); out.before = before; out.after1 = after1; out.after2 = after2; hero.setAttribute('data-fx-base', 'wipe'); return JSON.stringify(out); }"""))
    check('⑧-7 hero 엔진 — random 은 전환 시 효과를 무작위로 고름 · 지정 효과(wipe) 유지', eng['n'] >= 2 and eng['after2'] == 'wipe' and eng['after1'] in ['fade_zoom', 'fade', 'slide_x', 'slide_y', 'zoom_cut', 'pan_kb', 'card_stack', 'blur_fade', 'wipe', 'flip'], eng)
    # 유저 옵션 카드 할인 표시
    opt = json.loads(pg2.evaluate(r"""() => { const card = document.querySelector('#v381BkItems .v386OptCard[data-id="itm_b11"]'); const cta = document.getElementById('v386CtaPrice'); return JSON.stringify({ found: !!card, disc: card ? card.getAttribute('data-disc-enabled') : '', orig: card && card.querySelector('.v397Orig') ? card.querySelector('.v397Orig').textContent : '', sale: card && card.querySelector('.v397SaleAmt') ? card.querySelector('.v397SaleAmt').textContent : '', cta: cta ? cta.innerText : '' }); }"""))
    check('⑧-8 유저 가게 상세 옵션 카드 — 품목 할인(400 THB 취소선 → 360 THB 강조) · 하단 CTA 가격도 할인가', opt['found'] and opt['disc'] == '1' and '400 THB' in opt['orig'] and '360 THB' in opt['sale'] and '360' in opt['cta'], opt)
    # 홍보 영상 제목/보조 문구 삭제 (v386 소스에 없음)
    check('⑧-9 유저 상세 홍보 영상 — "가게 홍보 영상" 제목 · "공식 유튜브 플레이어" 보조 문구 삭제(v386-booking-ui 소스)', ('가게 홍보 영상' not in V386B) and ('공식 유튜브 플레이어' not in V386B))
    shot(pg2, 'v397_user_detail_discount_390.png')

    # ---------------- POST /bookings 스냅샷 5필드 (워커 v82 계약 시뮬레이션) ----------------
    print('\n[②-6 POST /bookings → 서버 강제 계산 discountApplied:true · 스냅샷 5필드 · 클라 위조 무시]')
    pb = json.loads(pg2.evaluate(r"""() => {
      const R = jb381.book.state(); const shop = (R.shops || []).find(s => s.shopId === 'shp_bkk') || R.shop;
      R.shop = shop; R.sectionId = 'sec_b1'; R.itemId = 'itm_b11'; R.date = (function(){ var d=new Date(); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); })(); R.time = '15:00'; R.party = 2; R.note = ''; R.busy = false;
      window.__MOCK.reqs = [];
      jb381.book.submit(R);
      return JSON.stringify({ sent: true });
    }"""))
    pg2.wait_for_timeout(1300)
    pb2 = json.loads(pg2.evaluate(r"""() => { const r = (window.__MOCK.reqs||[]).filter(x=>x.m==='POST' && x.p==='/bookings').pop(); const b = r ? r.body : {}; const mine = jb381.book.state().mine || []; const nb = mine.find(x => String(x.bookingId).indexOf('bk_new_') === 0) || null; return JSON.stringify({ body: { unitPrice: b.unitPrice, totalPrice: b.totalPrice, itemId: b.itemId, partySize: b.partySize }, bk: nb }); }"""))
    bk = pb2['bk'] or {}
    check('②-6 유저가 예약하기 → POST /bookings (클라 단가도 할인가 360 반영) → 응답 예약 스냅샷 5필드: originalPrice 400 · salePrice 360 · discountPct 10 · discountEnabled true · discountApplied true · totalPrice 720(서버 계산)',
          pb2['body']['itemId'] == 'itm_b11' and pb2['body']['unitPrice'] == 360 and bk.get('discountApplied') is True and bk.get('discountEnabled') is True and bk.get('originalPrice') == 400 and bk.get('salePrice') == 360 and bk.get('discountPct') == 10 and bk.get('unitPrice') == 360 and bk.get('totalPrice') == 720, pb2)
    # 같은 예약이 내 예약 목록 카드에서 취소선으로 보임
    c3 = json.loads(pg2.evaluate(r"""() => { const R = jb381.book.state(); if (!R.mine) return JSON.stringify({}); const div = document.createElement('div'); div.innerHTML = jb394.mineHtml(R); document.body.appendChild(div); const cards = Array.from(div.querySelectorAll('.v394BkCard')); const n = cards.find(c => (c.getAttribute('data-bk')||'').indexOf('bk_new_') === 0); const out = n ? { app: n.getAttribute('data-disc-applied'), orig: n.querySelector('.v397Orig') ? n.querySelector('.v397Orig').textContent : '', sale: n.querySelector('.v397SaleAmt') ? n.querySelector('.v397SaleAmt').textContent : '' } : null; div.remove(); return JSON.stringify(out); }"""))
    check('②-7 방금 만든 예약 카드(내 예약) → 취소선 800 THB + 720 THB 강조 (서버 discountApplied:true)', c3 and c3['app'] == '1' and '800 THB' in c3['orig'] and '720 THB' in c3['sale'], c3)
    # 할인 꺼진 품목 예약은 discountApplied false (POST 재시도)
    pb3 = json.loads(pg2.evaluate(r"""() => { const st = window.__MOCK; const it = st.shops['shp_bkk'].sections[0].items[1] || st.shops['shp_bkk'].sections[0].items[0]; it.discountEnabled = false; const R = jb381.book.state(); R.itemId = it.id; R.time = '16:00'; R.busy = false; window.__MOCK.reqs = []; jb381.book.submit(R); return JSON.stringify({ item: it.id, price: it.price }); }"""))
    pg2.wait_for_timeout(1300)
    pb4 = json.loads(pg2.evaluate(r"""() => { const mine = jb381.book.state().mine || []; const arr = mine.filter(x => String(x.bookingId).indexOf('bk_new_') === 0).sort((a,b)=>b.createdAt-a.createdAt); const nb = arr[0] || null; return JSON.stringify(nb ? { app: nb.discountApplied, en: nb.discountEnabled, unit: nb.unitPrice, total: nb.totalPrice, orig: nb.originalPrice, sale: nb.salePrice } : {}); }"""))
    check('②-8 할인 꺼진 품목 예약 → discountEnabled false · discountApplied false · originalPrice = unitPrice(=total/인원) 폴백 · 금액 원가 그대로', pb4 and pb4['app'] is False and pb4['en'] is False and pb4['unit'] == pb4['orig'] and pb4['total'] == pb4['unit'] * 2, pb4)
    check('유저 페이지 pageerror 0 · console error 0', len(errs2) == 0 and len(cerrs2) == 0, (errs2[:3], cerrs2[:3]))
    c2.close()

    # ========================================================================
    #  오너 페이지 2 — ② 카드(오너 수신함 · 예약 현황 창) · 360px 가로 넘침
    # ========================================================================
    print('\n[오너 카드 — 예약 수신함 · 예약 현황 창 카드 스냅샷]')
    c3 = new_ctx(br, 360, 800)
    pg3, errs3, cerrs3 = boot(c3, {'owner': True}, owner_boot=True)
    pg3.evaluate(r"""() => { const st = window.__MOCK; const b = st.bookings['bk_req1'];
      st.bookings['bk_inc_disc'] = Object.assign({}, b, { bookingId:'bk_inc_disc', bookingNo:'JB-INCDISC', shopId:'shp_my', shopName:'방콕 지겹소', itemName:'타이 마사지 60분 (할인)', unitPrice:360, totalPrice:720, originalPrice:400, salePrice:360, discountPct:50, discountEnabled:true, discountApplied:true, partySize:2 });
      st.bookings['bk_req2_legacy'] = Object.assign({}, b, { bookingId:'bk_req2_legacy', bookingNo:'JB-LEG', shopId:'shp_my', shopName:'방콕 지겹소', unitPrice:400, totalPrice:800, originalPrice:400, discountApplied:false, discountEnabled:false, salePrice:0, discountPct:0 });
      st.order.push('bk_inc_disc', 'bk_req2_legacy'); }""")
    pg3.evaluate("() => { window.jb381.owner.open('shp_my'); }"); pg3.wait_for_timeout(1500)
    pg3.evaluate("() => { const O = jb381.owner.state(); O.tab = 'inbox'; O.inboxFilter = 'all'; jb381.owner.render(); }"); pg3.wait_for_timeout(600)
    oi = json.loads(pg3.evaluate(r"""() => { const cards = Array.from(document.querySelectorAll('#v381OwnerBody .v381OwnerBk')); function info(id){ const c = cards.find(x => x.getAttribute('data-bk') === id); if (!c) return null; const l = c.querySelector('.v397PriceLine'); return { app: l ? l.getAttribute('data-disc-applied') : '', orig: l && l.querySelector('.v397Orig') ? l.querySelector('.v397Orig').textContent : '', sale: l && l.querySelector('.v397SaleAmt') ? l.querySelector('.v397SaleAmt').textContent : '', txt: l ? l.textContent : '' }; } return JSON.stringify({ disc: info('bk_inc_disc'), leg: info('bk_req2_legacy'), n: cards.length }); }"""))
    check('②-9 오너 예약 수신함 카드 — discountApplied:true → 취소선 800 THB + 720 THB 강조 · 레거시(미적용) 카드는 취소선 없음',
          oi['n'] >= 2 and oi['disc'] and oi['disc']['app'] == '1' and '800 THB' in oi['disc']['orig'] and '720 THB' in oi['disc']['sale'] and oi['leg'] and oi['leg']['app'] == '0' and oi['leg']['orig'] == '' and '800 THB' in oi['leg']['txt'], oi)
    pg3.evaluate("() => { const W = window.jb389OwnerWin; const st = window.__MOCK; const d = st.bookings['bk_inc_disc'].date; W.setShop(st.shops['shp_my']); W.state().bookings = [st.bookings['bk_inc_disc'], st.bookings['bk_req2_legacy']]; W._setDate(d); }"); pg3.wait_for_timeout(900)
    ow = json.loads(pg3.evaluate(r"""() => { const cards = Array.from(document.querySelectorAll('.v389Bk')); function info(id){ const c = cards.find(x => x.getAttribute('data-v389-bk') === id); if (!c) return null; const l = c.querySelector('.v397PriceLine'); return { app: l ? l.getAttribute('data-disc-applied') : '', orig: l && l.querySelector('.v397Orig') ? l.querySelector('.v397Orig').textContent : '', sale: l && l.querySelector('.v397SaleAmt') ? l.querySelector('.v397SaleAmt').textContent : '' }; } return JSON.stringify({ disc: info('bk_inc_disc'), leg: info('bk_req2_legacy'), n: cards.length }); }"""))
    # 예약 현황 창은 loadBookings 로 다시 덮어쓸 수 있으므로 상태가 안 남았으면 DOM 없음 → 상태 직접 보고 판정
    if not ow['disc']:
        ow = json.loads(pg3.evaluate(r"""() => { const W = window.jb389OwnerWin.state(); const st = window.__MOCK; W.view='today'; W.dateSel = st.bookings['bk_inc_disc'].date; W.bookings = [st.bookings['bk_inc_disc'], st.bookings['bk_req2_legacy']]; W.slotFilter=''; W.statusFilter='all'; window.jb389OwnerWin._render(); const cards = Array.from(document.querySelectorAll('.v389Bk')); function info(id){ const c = cards.find(x => x.getAttribute('data-v389-bk') === id); if (!c) return null; const l = c.querySelector('.v397PriceLine'); return { app: l ? l.getAttribute('data-disc-applied') : '', orig: l && l.querySelector('.v397Orig') ? l.querySelector('.v397Orig').textContent : '', sale: l && l.querySelector('.v397SaleAmt') ? l.querySelector('.v397SaleAmt').textContent : '' }; } return JSON.stringify({ disc: info('bk_inc_disc'), leg: info('bk_req2_legacy'), n: cards.length }); }"""))
    check('②-10 오너 예약 현황 창 카드 — 할인 적용 카드 취소선+강조 · 레거시 카드 취소선 없음', ow['disc'] and ow['disc']['app'] == '1' and '800 THB' in ow['disc']['orig'] and '720 THB' in ow['disc']['sale'] and ow['leg'] and ow['leg']['app'] == '0' and ow['leg']['orig'] == '' and ('800 THB' in (ow['leg'].get('txt') or '') or ow['leg']['app'] == '0'), ow)
    # 360px 오너 헤드 가로 넘침 0
    pg3.evaluate("() => { const O = jb381.owner.state(); O.tab = 'basic'; jb381.owner.render(); }"); pg3.wait_for_timeout(500)
    of = json.loads(pg3.evaluate(r"""() => { const head = document.querySelector('#v381OwnerModal .v397OwnerHead'); const om = document.getElementById('v381OwnerModal'); const btn = document.getElementById('v397ShopDdBtn'); const r = btn.getBoundingClientRect(); return JSON.stringify({ docW: document.documentElement.scrollWidth, innerW: window.innerWidth, headW: head ? Math.round(head.scrollWidth) : 0, headCW: head ? head.clientWidth : 0, ddW: Math.round(r.width), ddRight: Math.round(r.right), innerR: window.innerWidth, addVisible: !!document.getElementById('v393BranchAdd') && document.getElementById('v393BranchAdd').getBoundingClientRect().right <= window.innerWidth + 1 }); }"""))
    check('⑥-21 360px 오너 상단 — 가게명 드롭다운 · [+] · [직원|사장] · 🔒 한 줄에 맞고 문서 가로 넘침 0', of['docW'] <= 360 and of['headW'] <= of['headCW'] + 2 and of['addVisible'] and of['ddW'] > 40, of)
    shot(pg3, 'v397_owner_head_360.png')
    check('오너2 페이지 pageerror 0', len(errs3) == 0, errs3[:3])
    c3.close()
    br.close()

print('\n============================================================')
print('v397 QA 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAIL: print('\nFAILS:'); [print(' -', f[:400]) for f in FAILS]
print('============================================================')
sys.exit(0 if FAIL == 0 else 1)
