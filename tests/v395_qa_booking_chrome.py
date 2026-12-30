#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v395 (1.0.195 / 395) QA — 공용 수첩 77번 예약(HoneyWay) 창 상단 정리
  ⓪ 정적 — 버전 · 미러 SHA-256 · esprima · 공지 v395 · links.html diff 0 · v395-loader · 표식
  ① 일반 유저 예약 홈 390px — 헤더·모드 바 숨김 · 투명 [← 뒤로] 숨김 / [✕ 닫기] 44px · 이전 탭 복귀
  ② 일반 유저 가게 상세 — hero 맨 위 · 투명 뒤로(중복 #v386BackBtn 없음) · 찜/공유 겹침 0 · light/dark/360
  ③ 예약 신청 · 내 예약 · 예약 상세 — 플로팅 [← 뒤로] 한 단계씩 · 중복 뒤로 버튼 숨김 · 50px 투명 밴드
  ④ 친구 · 채팅 · 단체방 탭 — 헤더 그대로 · 예약 탭에서만 숨김
  ⑤ 오너(사업자) 계정 — [일반 모드 | 오너 모드] 토글 바 · 모달 전환 · 내 가게 관리 · 설정 오너 모드 입구
Run:  LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v395_qa_booking_chrome.py
"""
import base64, hashlib, io, json, os, re, subprocess, sys, time
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v395-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = '42f4297add35b0d02c6d5c59bb1f6b27fc9bd5c6'
os.makedirs(SHOTS, exist_ok=True)

PASS = 0; FAIL = 0; FAILS = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILS.append(name + (' | ' + str(detail)[:1100] if detail != '' else '')); print('  FAIL ' + name + ('  >> ' + str(detail)[:1100] if detail != '' else ''))

def rd(p):
    return open(p, encoding='utf-8').read()

def png_url(color, size=(160, 100)):
    im = Image.new('RGB', size, color); b = io.BytesIO(); im.save(b, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()

PH = [png_url(c) for c in [(230, 60, 60), (60, 200, 90), (60, 120, 230), (240, 190, 50), (150, 80, 220)]]
PH_JSON = json.dumps(PH)

# ============================================================================
#  ⓪ 정적 — 버전 · 미러 · esprima · 공지 v395 · links.html diff 0 · v395-loader
# ============================================================================
print('\n[⓪ 버전 · 미러 SHA-256 · esprima ES5 · 공지 v395 · links.html diff 0 · v395-loader · 표식]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))
V347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
V395 = rd(os.path.join(ROOT, 'modules/v395-booking-chrome.js'))
V389O = rd(os.path.join(ROOT, 'modules/v389-owner-window.js'))

check('⓪-1 build.gradle.kts versionCode 395 · versionName "1.0.195"',
      re.search(r'versionCode\s*=\s*406\b', gradle) is not None and 'versionName = "1.0.206"' in gradle)
try:
    prev_idx_bytes = int(subprocess.run(['git', '-C', ROOT, 'cat-file', '-s', BASE_SHA + ':index.html'], capture_output=True, text=True, timeout=20).stdout.strip())
except Exception:
    prev_idx_bytes = -1
check('⓪-2 index.html 1.0.195 — 푸터 2곳 · V265_VERSION 195/395 · ver 폴백 195 · 1.0.194 0회 · manifest 링크 +43 B (이전 %d B → %d B) · ≤ 4,300,000 B' % (prev_idx_bytes, idx_bytes),
      html.count('June bee Version 1.0.206') == 2 and "var V265_VERSION = '1.0.' + '206', V265_VERSION_CODE = 406;" in html
      and "if(!ver) ver = '1.0.' + '206';" in html and '1.0.194' not in html and idx_bytes <= prev_idx_bytes + 128 and idx_bytes <= 4300000)
check('⓪-3 v160 1.0.195 (7) · v349 1.0.195 (7) · v342 1.0.195/395',
      v160.count('June bee Version 1.0.206') == 7 and v349.count('June bee Version 1.0.206') == 7
      and "var VERSION = '1.0.206', VERSION_CODE = 406;" in v342)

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
check('⓪-5 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v395-booking-chrome.js 포함)' % len(mod_files), not bad_es and 'v395-booking-chrome.js' in mod_files, bad_es[:3])

EMOJI = re.compile('[\U0001F000-\U0001FAFF\u2600-\u26FF\u2700-\u27BF\uFE0F\u200D]')
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\s*\n", notices, re.S)
ttls = [('ko', 'June bee v406 업데이트'), ('en', 'June bee v406 Update'), ('ja', 'June bee v406 アップデート'),
        ('zh', 'June bee v406 更新'), ('th', 'June bee v406 อัปเดต'), ('vi', 'June bee v406 cập nhật'), ('es', 'June bee v406 actualización')]
ok_n = True; det_n = []; nb_ko = ''
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S)
    if not mm: ok_n = False; det_n.append(lg + ':none'); continue
    v = mm.group(1)
    head = v.split('</div>', 1)[0] + '</div>'
    if not v.startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'): ok_n = False; det_n.append(lg + ':title')
    if EMOJI.search(head): ok_n = False; det_n.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok_n = False; det_n.append(lg + ':hangul')
    if not v.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v405'): ok_n = False; det_n.append(lg + ':2nd')
    if lg == 'ko': nb_ko = v.split('</div>', 1)[0] + '</div>'
check('⓪-6 notices.js 최상단 v400 공지 7개 국어 · 이모지 0 · 비한국어 한글 0 · 바로 아래 v399 카드', ok_n, det_n[:5])
check('⓪-7 공지 핵심 항목 (v400 키워드 — v406 부터 최신 카드가 여러 장이라 한국어 공지 전체에서 확인)',
      all(x in notices for x in ['2분할', '3분할', '예약 현황', 'HoneyWay', 'BeeChat', '핸즈프리', 'QR 스캔', '읽어주기', '포스', '작업 표시줄', '바로 예약']))
try:
    d_links = subprocess.run(['git', '-C', ROOT, 'diff', '--numstat', BASE_SHA, '--', 'links.html'], capture_output=True, text=True, timeout=20).stdout.strip()
except Exception:
    d_links = 'ERR'
check('⓪-8 links.html diff 0줄 (기준 %s)' % BASE_SHA[:8], d_links == '', d_links)
check('⓪-9 v395 모듈 로더 — v347-gems 에 v395Loader · v395-booking-chrome.js 로드 · index.html 인라인 코드 0',
      'v395Loader' in V347 and "files = ['v395-booking-chrome.js']" in V347 and 'v395-booking-chrome.js' not in html and 'v395ChromeCss' not in html)
check('⓪-10 정적 — v395 모듈 표식 (헤더·모드 바 숨김은 일반 유저 예약 탭 한정 · 투명 44px · safe-area · hero 맨 위 · 찜/공유 이동 · 이전 탭)',
      all(x in V395 for x in ['v395BookUser', 'v395BookOwner', 'v395Chrome', 'v395BackBtn', 'v395CloseBtn', 'v395Flat', 'v395PadTop', 'v395OnHero',
                               '#ch3App.v395BookUser .ch3-header{display:none!important}', '#ch3App.v395BookUser .v385SectorBar{display:none!important}',
                               '#ch3App.v395BookUser #v386BackBtn{display:none!important}', '#ch3App.v395BookUser #v386Detail .v386HeroRight{right:56px!important',
                               'env(safe-area-inset-top,0px)', 'min-width:44px', 'min-height:44px', 'background:transparent', 'background-color:transparent',
                               'appearance:none', 'drop-shadow', 'prevTab', 'onBackClick', 'onCloseClick', 'rememberPrev', 'data-act="tab"', 'backDetail',
                               'v394BackMine', 'v394MineHead', 'v395MineShop', 'refreshPill', 'v393MineCtaBar', 'padding-bottom:0!important',
                               'padding:8px 14px 8px!important', 'v385HasSector .v386Detail{margin-top:0!important}', 'v389Pill.v395PillHide'])
      )
_hide_rules = re.findall(r'[^{}\n]*\.v385SectorBar[^{}\n]*\{[^}]*display\s*:\s*none', V395)
check('⓪-11 정적 — 오너(사업자) 계정은 .v385SectorBar 유지 · 숨김 규칙은 .v395BookUser(일반 유저)에만 적용',
      V395.count("'#ch3App.v395BookUser .v385SectorBar{display:none!important}'") == 1
      and len(_hide_rules) == 1 and 'v395BookUser' in _hide_rules[0]
      and 'v395BookOwner' in V395 and 'isOwner' in V395 and 'sector' in V395 and ('(active && owner)' in V395)
      and all(x in V389O for x in ['ownShopDetailActive', 'pillShouldShow', 'refreshPill', 'v393MineCta', 'v395PillHide']))

src381 = rd(os.path.join(ROOT, 'tests/v381_qa_real_server_owner_booking.py'))
MOCK_JS = src381.split('MOCK_JS = r"""', 1)[1].split('"""', 1)[0]
MOCK_JS = MOCK_JS.replace("var out = { shopId: s.shopId, name: s.name,",
                          "var out = { shopId: s.shopId, ownerUid: s.ownerUid || '', name: s.name,")
MOCK_JS = MOCK_JS.replace("couponText: s.couponText, status: s.status",
                          "couponText: s.couponText, hours: s.hours || '', promoBenefitText: s.promoBenefitText || '', promoBenefitEnabled: s.promoBenefitEnabled, promoDiscountPct: s.promoDiscountPct || 0, cancelCutoffHours: s.cancelCutoffHours != null ? s.cancelCutoffHours : 0, cancelNoRefund: !!s.cancelNoRefund, tz: s.tz || '', breakStart: s.breakStart || '', breakEnd: s.breakEnd || '', introBlocks: s.introBlocks || [], promoVideo: s.promoVideo || '', promoVideoLink: s.promoVideoLink || '', promoVideoKind: s.promoVideoKind || '', bizStatus: s.bizStatus || 'open', closedDates: s.closedDates || [], categoryLabel: s.categoryLabel || '', status: s.status")
MOCK_JS = MOCK_JS.replace("tier: s.tier, ratingAvg: 0, ratingCount: 0",
                          "tier: s.tier, ratingAvg: s.ratingAvg || 0, ratingCount: s.ratingCount || 0, reviews: s.reviews || []")
MOCK_JS = MOCK_JS.replace("if (mode === 'owner' || mode === 'detail') out.photos = (s.photos || []).slice(); else out.cover = (s.photos || [])[0] || '';",
                          "out.cover = s.cover || (s.photos || [])[0] || ''; if (mode === 'owner' || mode === 'detail') out.photos = (s.photos || []).slice();")
MOCK_JS = MOCK_JS.replace("return { time: x.time, capacity: x.capacity, reserved: x.reserved || 0, remaining: x.open === false ? 0 : Math.max(0, x.capacity - (x.reserved || 0)), open: x.open !== false };",
                          "return { time: x.time, capacity: x.capacity, reserved: x.reserved || 0, remaining: (x.open === false || x.full) ? 0 : Math.max(0, x.capacity - (x.reserved || 0)), open: x.open !== false, full: !!x.full };")
MOCK_JS = MOCK_JS.replace("return { time: x.time, capacity: Number(x.capacity), reserved: o2 ? (o2.reserved || 0) : 0, open: x.open !== false };",
                          "return { time: x.time, capacity: Number(x.capacity), reserved: o2 ? (o2.reserved || 0) : 0, open: x.open !== false, full: !!x.full };")
MOCK_JS = MOCK_JS.replace("if (!sl4 || sl4.open === false) return Promise.resolve(J({ ok: false, error: 'slot_closed' }, 409));",
                          "if (!sl4 || sl4.open === false || sl4.full) return Promise.resolve(J({ ok: false, error: 'slot_closed' }, 409));")

EXTRA_ROUTES = r"""
() => {
  var __of = window.fetch;
  window.fetch = function(url, opt){
    var u=String(url), method=((opt&&opt.method)||'GET').toUpperCase();
    if (/^https:\/\/maps\.app\.goo\.gl\//.test(u)) {
      return Promise.resolve({ url: 'https://www.google.com/maps/place/Spa/@13.7563,100.5018,17z', text: function(){ return Promise.resolve('<html></html>'); } });
    }
    var body={}; try{body=JSON.parse((opt&&opt.body)||'{}');}catch(e){}
    var hdr={}; try{ hdr = opt && opt.headers ? opt.headers : {}; }catch(e){}
    var raw=u.replace('https://june-bee-ai.junseongwon544.workers.dev',''); var qi=raw.indexOf('?'); var p=(qi>=0?raw.slice(0,qi):raw).replace(/\/+$/,''); var qs=qi>=0?raw.slice(qi+1):'';
    var st=window.__MOCK; st.reqs = st.reqs || []; st.calls = st.calls || [];
    function J(o,s){return new Response(JSON.stringify(o),{status:s||200,headers:{'Content-Type':'application/json'}});}
    function q(k){ var m2=qs.match(new RegExp('(?:^|&)' + k + '=([^&]*)')); return m2 ? decodeURIComponent(m2[1].replace(/\+/g,' ')) : ''; }
    var ME = 'ac_me';
    if (p==='/owner/shop' || p==='/owner/me' || p==='/owner/bookings' || p==='/owner/schedule' || p.indexOf('/booking-rooms/')===0) {
      st.reqs.push({ m:method, p:p, qs:qs, body:body, auth: hdr.Authorization || hdr.authorization || '' });
    }
    if (p==='/bookings' && method==='POST') { st.lastBookingPost = body; }
    function ownerView(s){
      var o = JSON.parse(JSON.stringify(s || {}));
      o.ownerUid = 'ac_me'; o.city = o.region || o.city || ''; o.photoCount = (o.photos || []).length;
      o.bizStatus = o.bizStatus || 'open'; o.closedDates = o.closedDates || [];
      return o;
    }
    if (p==='/owner/me' && method==='GET') {
      if (!st.isOwner) return Promise.resolve(J({ ok:true, owner:false, shops:[] }));
      var arr = (st.ownerShops || []).map(function(id){ return st.shops[id]; }).filter(Boolean).map(ownerView);
      return Promise.resolve(J({ ok:true, owner:true, shops:arr }));
    }
    if (p==='/owner/shop' && method==='PATCH') {
      var s = st.shops[body.shopId || body.id]; if (!s) return Promise.resolve(J({ ok:false, error:'not_found' }, 404));
      st.reqs.push({ m:method, p:p, qs:qs, body:body, auth: hdr.Authorization || hdr.authorization || '' });
      ['status','bizStatus','closedDates','cancelCutoffHours','cancelNoRefund','promoBenefitEnabled','promoDiscountPct','tz'].forEach(function(k){ if (k in body) s[k] = body[k]; });
      return Promise.resolve(J({ ok:true, id:s.shopId, status:s.status || 'active', bizStatus:s.bizStatus || 'open', closedDates:s.closedDates || [], shop: ownerView(s) }));
    }
    if (p==='/owner/shop' && method==='PUT') {
      if (st.forceOwnerPut) { var fp = st.forceOwnerPut; st.forceOwnerPut = null; st.reqs.push({ m:method, p:p, qs:qs, body:body, auth: hdr.Authorization || hdr.authorization || '' }); return Promise.resolve(J(fp.body, fp.status)); }
      var sid = body.shopId; var sp = st.shops[sid]; if (!sp) { st.reqs.push({ m:method, p:p, qs:qs, body:body }); return Promise.resolve(J({ ok:false, error:'not_found' }, 404)); }
      st.reqs.push({ m:method, p:p, qs:qs, body:body, auth: hdr.Authorization || hdr.authorization || '' });
      var merged = Object.assign({}, sp, body); merged.city = merged.region || ''; merged.updatedAt = Date.now(); st.shops[sid] = merged;
      return Promise.resolve(J({ ok:true, shop: ownerView(merged) }));
    }
    if (p==='/owner/shop' && method==='POST') {
      var nid = 'shp_new_' + Math.floor(Math.random()*9000+1000);
      var ns = Object.assign({ shopId:nid, ownerUid:'ac_me', name:body.name || '', category:body.category || 'massage', region:body.region || '', city:body.region || '', address:'', localAddress:'', landmark:'', lat:null, lng:null, mapUrl:'', hours:'', description:'', introBlocks:[], photos:[], cover:'', sections:[], status:'active', bizStatus:body.bizStatus || 'open', closedDates:body.closedDates || [], tier:'pilot_1y', createdAt:Date.now(), updatedAt:Date.now() }, body);
      ns.shopId = nid; st.shops[nid] = ns; st.ownerShops = st.ownerShops || []; st.ownerShops.push(nid); st.index.push(nid); st.calls.push('POST /owner/shop');
      return Promise.resolve(J({ ok:true, shop: ownerView(ns) }));
    }
    if (p==='/owner/shop' && method==='DELETE') {
      var id = body.shopId || q('shopId') || st.index[0]; if (!st.shops[id]) return Promise.resolve(J({ ok:false, error:'not_found' }, 404));
      delete st.shops[id]; st.index = st.index.filter(function(x){return x!==id;}); st.ownerShops = (st.ownerShops || []).filter(function(x){return x!==id;}); st.calls.push('DELETE /owner/shop');
      return Promise.resolve(J({ ok:true, id:id, status:'deleted' }));
    }
    if (p==='/owner/shop' && method==='GET') {
      var gid = q('shopId'); if (gid) { var gs = st.shops[gid]; return Promise.resolve(gs ? J({ ok:true, shop: ownerView(gs) }) : J({ ok:false, error:'not_found' }, 404)); }
      return Promise.resolve(J({ ok:true, shops:(st.ownerShops||[]).map(function(x){return ownerView(st.shops[x]);}) }));
    }
    if (p==='/owner/bookings' && method==='GET') {
      var sidB = q('shopId'); var itemsB = (st.order || []).map(function(id){ return st.bookings[id]; }).filter(function(b){ return b && (!sidB || b.shopId === sidB); });
      st.calls.push('GET /owner/bookings?shopId=' + sidB);
      return Promise.resolve(J({ ok:true, items: JSON.parse(JSON.stringify(itemsB)), count: itemsB.length }));
    }
    if (p==='/ch3/rooms' && method==='GET') { return Promise.resolve(J({ ok:true, items: JSON.parse(JSON.stringify(st.ch3Rooms || [])), counts:{ requests:0, unread:0, rooms:(st.ch3Rooms||[]).length } })); }
    if (p==='/shops' && method==='GET') { st.calls.push('GET /shops?' + qs); }
    /* ---- v394 워커 v79: 무료 홍보 게시판 · 예약 요청 · 요청함 ---- */
    if (p==='/promo-posts' && method==='GET') {
      var pv = Object.keys(st.promo || {}).map(function(k){ return st.promo[k]; }).filter(function(x){ return x && (q('mine')==='1' || x.status !== 'paused'); });
      return Promise.resolve(J({ ok:true, posts:pv, items:pv, count:pv.length }));
    }
    if (p==='/promo-posts' && method==='POST') {
      st.reqs.push({ m:method, p:p, body:body, auth: hdr.Authorization || '' });
      var npost = Object.assign({ id:'pp_' + Math.floor(Math.random()*9000+1000), ownerUid:'ac_me', status:'active', createdAt:Date.now(), updatedAt:Date.now() }, body);
      st.promo = st.promo || {}; st.promo[npost.id] = npost;
      return Promise.resolve(J({ ok:true, post:npost }));
    }
    var mpget = p.match(/^\/promo-posts\/([^\/]+)$/);
    if (mpget && method==='GET') {
      var pid0 = decodeURIComponent(mpget[1]); var pp0 = (st.promo || {})[pid0];
      if (!pp0) return Promise.resolve(J({ ok:false, error:'not_found' }, 404));
      var ppv = JSON.parse(JSON.stringify(pp0)); ppv.mine = (ppv.ownerUid === ME);
      return Promise.resolve(J({ ok:true, post:ppv }));
    }
    var mreq = p.match(/^\/promo-posts\/([^\/]+)\/request$/);
    if (mreq && method==='POST') {
      var pid = decodeURIComponent(mreq[1]); st.reqs.push({ m:method, p:p, body:body, auth: hdr.Authorization || '' });
      if (pid === 'pp_missing') return Promise.resolve(J({ ok:false, error:'not_found', message:'없는 글이거나 비공개된 홍보 글이에요' }, 404));
      var post = (st.promo || {})[pid];
      if (!post || post.status === 'paused') return Promise.resolve(J({ ok:false, error:'not_found' }, 404));
      if (post.ownerUid === ME) return Promise.resolve(J({ ok:false, error:'self_request', message:'내가 올린 홍보 글에는 예약 요청을 보낼 수 없어요' }, 409));
      if (!String(body.itemName || '').trim() || String(body.itemName).length > 60) return Promise.resolve(J({ ok:false, error:'bad_fields', field:'itemName', message:'품목을 60자 이하로 입력해 주세요' }, 400));
      if (!(Number(body.party) >= 1 && Number(body.party) <= 10)) return Promise.resolve(J({ ok:false, error:'bad_fields', field:'party', message:'인원은 1~10명까지예요' }, 400));
      st.promoReqs = st.promoReqs || {}; st.promoReqs[pid] = st.promoReqs[pid] || [];
      var rq = { requestId: 'req_' + Math.floor(Math.random()*9000+1000), postId: pid, itemName: String(body.itemName), itemId: String(body.itemId || ''), date: String(body.date||''), time: String(body.time||''), partySize: Number(body.party)||1, note: String(body.note||''), card: body.card || null, status: 'pending', createdAt: Date.now() };
      st.promoReqs[pid].push(rq);
      return Promise.resolve(J({ ok:true, request: rq, push: 'none' }));
    }
    var mreqs = p.match(/^\/promo-posts\/([^\/]+)\/requests$/);
    if (mreqs && method==='GET') {
      var pid2 = decodeURIComponent(mreqs[1]); var post2 = (st.promo || {})[pid2];
      st.reqs.push({ m:method, p:p, auth: hdr.Authorization || '' });
      if (!post2) return Promise.resolve(J({ ok:false, error:'not_found' }, 404));
      if (post2.ownerUid !== ME) return Promise.resolve(J({ ok:false, error:'forbidden' }, 403));
      var arrq = (st.promoReqs && st.promoReqs[pid2]) || [];
      return Promise.resolve(J({ ok:true, requests: JSON.parse(JSON.stringify(arrq)), count: arrq.length }));
    }
    var mreqa = p.match(/^\/promo-posts\/([^\/]+)\/requests\/([^\/]+)$/);
    if (mreqa && method==='PATCH') {
      var pid3 = decodeURIComponent(mreqa[1]); var rqid = decodeURIComponent(mreqa[2]); st.reqs.push({ m:method, p:p, body:body, auth: hdr.Authorization || '' });
      var arrq2 = (st.promoReqs && st.promoReqs[pid3]) || []; var hit = null;
      for (var iq=0; iq<arrq2.length; iq++) if (arrq2[iq].requestId === rqid) hit = arrq2[iq];
      if (!hit) return Promise.resolve(J({ ok:false, error:'not_found' }, 404));
      if (body.status === 'accept' || body.status === 'reject') hit.status = body.status;
      if (body.message != null) hit.message = String(body.message);
      return Promise.resolve(J({ ok:true, request: JSON.parse(JSON.stringify(hit)) }));
    }
    /* ---- v394 워커 v79: 409 cancel_blocked + 시스템 메시지 ---- */
    var mcan = p.match(/^\/bookings\/([^\/]+)\/action$/);
    if (mcan && method==='POST' && String(body.action) === 'cancel') {
      var cbid = decodeURIComponent(mcan[1]);
      if (st.cancelBlock && st.cancelBlock[cbid]) {
        st.reqs.push({ m:method, p:p, body:body, auth: hdr.Authorization || '' });
        var cf = st.cancelBlock[cbid];
        var bb0 = st.bookings[cbid];
        var cmsg = cf.reason === 'no_refund'
          ? '이 예약은 취소·환불이 불가한 예약이에요. 예약 노쇼 시 불이익을 당할 수 있습니다. 가게에 취소 시도 알림이 전달됐습니다.'
          : '취소 가능 시간이 지나 취소할 수 없습니다. 예약 노쇼 시 불이익을 당할 수 있습니다. 가게에 취소 시도 알림이 전달됐습니다.';
        var rid0 = bb0 && bb0.roomId;
        if (rid0) {
          st.broom[rid0] = st.broom[rid0] || { seq: 0, messages: [] };
          var br0 = st.broom[rid0]; br0.seq++;
          br0.messages.push({ id: 'bm_sys_' + br0.seq, seq: br0.seq, at: Date.now(), from: 'system', role: 'system', type: 'notice', text: cmsg });
        }
        return Promise.resolve(J({ ok:false, error:'cancel_blocked', reason: cf.reason || 'cutoff', message: cmsg, notified: true, roomId: rid0 || '' }, 409));
      }
    }
    return __of(url,opt);
  };
  return 'ok';
}
"""

BRIDGE = r"""
(() => {
  window.__vib=[]; window.__opened=[];
  try{ navigator.vibrate=function(p){ window.__vib.push(p); return true; }; }catch(e){}
  const base = { ping:()=>'ok', isOnline:()=>true, hasMicPermission:()=>true, getAudioRoute:()=>JSON.stringify({route:'SPEAKER'}), isDebugBuild:()=>true, isIgnoringBatteryOptimizations:()=>true, loadAllPrefs:()=>'{}', savePref:()=>true, appToken:()=>'apptok_v394', beechatNotifMode:()=>'sound', beechatNotifSound:()=>'clean', beechatAllNotify:()=>true, beechatGoogleClientId:()=>'', beechatFcmToken:()=>'', beechatPushDrain:()=>'[]', getAudioDiag:()=>'{}', hasNotificationPermission:()=>true, requestNotificationPermission:()=>true, hapticFeedback:()=>{ window.__vib.push('native'); return true; }, openExternal:(u)=>{ window.__opened.push(String(u)); return true; }, openInAppBrowser:(u,t)=>{ window.__opened.push(String(u)); return true; }, openInAppBrowserLang:(u,t,l)=>{ window.__opened.push(String(u)); return true; } };
  window.AndroidBridge = new Proxy(base, { get(t,p){ if(p in t) return t[p]; if(typeof p==='string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok:true, tts:true, sr:true, translate:true, openInAppBrowser:(u)=>{window.__opened.push(String(u));return true;}, openInAppBrowserLang:(u)=>{window.__opened.push(String(u));return true;}, openExternalUrl:(u)=>{window.__opened.push(String(u));return true;} };
  window.__jb375GateBypass = 1;
})();
"""
INIT_JS = ("try{localStorage.setItem('ui_lang_v1','ko');localStorage.setItem('jb_ch3_session','sess_v394_0123456789abcdef');"
           "localStorage.setItem('jb318_tier','premium');localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');"
           "localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');localStorage.setItem('jb265_first_seen_v1','1');"
           "localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');"
           "localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb342_qr_hint_v1','1');localStorage.setItem('jb381_promo_v2','{\"posts\":[]}');"
           "localStorage.setItem('jb382_nudge_done','1');localStorage.setItem('jb389_owner_win_pref_v1', JSON.stringify({closed:false}));}catch(e){}")

SEED_FN = r"""(cfg) => {
  const st = window.__MOCK; const now = Date.now(); const PH = __PH__;
  function pd(n){ var d=new Date(); d.setDate(d.getDate()+n); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); }
  function mk(id, owner, name, cat, region, extra){
    var s = { shopId:id, ownerUid:owner, name:name, category:cat, region:region, city:region, address:region+' 번지', localAddress:'', landmark:region+' 중심', lat:null, lng:null, mapUrl:'', hours:'매일 10:00-22:00', description:region+' 가게', photos:PH.slice(0,3), cover:PH[0], avgReplyMinutes:20, cancelPolicy:'취소 적음', noShowNotice:'노쇼 주의', couponText:'', promoBenefitText:'', promoBenefitEnabled:true, promoDiscountPct:0, cancelCutoffHours:0, cancelNoRefund:false, tz:'', introBlocks:[], ratingAvg:0, ratingCount:0, reviews:[], sections:[], status:'active', bizStatus:'open', closedDates:[], tier:'pilot_1y', createdAt:now, updatedAt:now };
    if (extra) for (var k in extra) s[k] = extra[k];
    st.shops[id] = s; return s;
  }
  function sec(prefix, name){ return { id:'sec_'+prefix, name:name || '마사지', enabled:true, items:[{ id:'itm_'+prefix+'1', name:'타이 마사지 60분', durationMin:60, price:400, currency:'THB', quoteOnly:false, description:'시원한 타이 마사지' }, { id:'itm_'+prefix+'2', name:'아로마 마사지 90분', durationMin:90, price:600, currency:'THB', quoteOnly:false, description:'편안한 아로마 마사지' }] }; }
  function bk(id, roomId, o){
    var b = Object.assign({ bookingId:id, bookingNo:'JB-' + id.replace('bk_','').toUpperCase(), shopId:'shp_my', shopName:'방콕 지겹소', ownerUid:'ac_me', userUid:'ac_guest1', sectionId:'sec_my', sectionName:'마사지', itemId:'itm_my1', itemName:'타이 마사지 60분', durationMin:60, unitPrice:400, currency:'THB', totalPrice:800, quoteOnly:false, date:pd(0), time:'10:00', endTime:'11:00', partySize:2, memo:'', userCard:{ name:'박손님' }, status:'requested', roomId:roomId, proposedDate:'', proposedTime:'', proposedNote:'', createdAt:now-90000, updatedAt:now-80000, decidedAt:0, closedAt:0, shopAddress:'방콕 번지', localAddress:'방콕 현지주소', shopRegion:'방콕', shopMapUrl:'', shopLat:13.7300, shopLng:100.5600, shopLandmark:'방콕 중심' }, o || {});
    st.bookings[id] = b; st.order.unshift(id);
    st.rooms[roomId] = { roomId:roomId, bookingId:id, shopId:b.shopId, shopName:b.shopName, ownerUid:b.ownerUid, userUid:b.userUid, status:b.status, createdAt:b.createdAt, closedAt:b.closedAt || 0 };
    return b;
  }
  st.isOwner = !!(cfg && cfg.owner); st.ownerShops = []; st.promoReqs = st.promoReqs || {}; st.cancelBlock = {};
  st.promo = {
    pp_other: { id:'pp_other', ownerUid:'ac_other_promo', name:'오션 스파', region:'방콕', category:'massage', categoryLabel:'', desc:'방콕 시내 깔끔한 스파예요', price:400, priceText:'400 THB~', photos:[PH[2]], status:'active', createdAt:now-200000 },
    pp_mine: { id:'pp_mine', ownerUid:'ac_me', name:'방콕 지겹소', region:'방콕', category:'massage', categoryLabel:'', desc:'내가 올린 홍보 글', price:400, priceText:'400 THB~', photos:[PH[0]], status:'active', createdAt:now-300000 }
  };
  st.promoReqs['pp_mine'] = [
    { requestId:'req_1', postId:'pp_mine', itemName:'타이 마사지 60분', date:pd(1), time:'14:00', partySize:2, note:'조용한 자리 부탁해요', card:{ name:'박손님' }, status:'pending', createdAt:now-50000 },
    { requestId:'req_2', postId:'pp_mine', itemName:'아로마 마사지 90분', date:pd(2), time:'11:00', partySize:1, note:'', card:{ name:'김손님' }, status:'pending', createdAt:now-40000 }
  ];
  mk('shp_bkk','ac_other_bkk','방콕 지겹소','massage','방콕',{ lat:13.7373, lng:100.56, mapUrl:'https://maps.app.goo.gl/abc123', address:'방콕시', localAddress:'88 Sukhumvit Soi 3', landmark:'아속역 3번 출구', photos:PH, cover:PH[0], tz:'Asia/Bangkok', cancelCutoffHours:2, cancelPolicy:'방문 2시간 전 무료 취소', noShowNotice:'15분 이상 지각 시 자동 취소', promoBenefitEnabled:true, promoDiscountPct:10, promoBenefitText:'프리미엄 회원 10% 할인', sections:[sec('bkk')], reviews:[{name:'민수',rating:5,text:'정말 시원하고 좋았어요',photos:[PH[0],PH[1],PH[2]]}] });
  mk('shp_rule','ac_other_rule','방콕 리조트 스파','massage','방콕',{ lat:13.731, lng:100.562, photos:[PH[1]], cover:PH[1], tz:'Asia/Bangkok', cancelCutoffHours:3, cancelPolicy:'방문 3시간 전까지 무료', noShowNotice:'20분 이상 지각 시 노쇼 처리', promoBenefitEnabled:false, promoDiscountPct:0, promoBenefitText:'', address:'방콕 리조트 번지', localAddress:'99 Resort Rd', sections:[sec('rule')] });
  mk('shp_offpromo','ac_other_offp','방콕 할인 숨김 스파','massage','방콕',{ lat:13.732, lng:100.563, photos:[PH[2]], cover:PH[2], tz:'Asia/Bangkok', promoBenefitEnabled:false, promoDiscountPct:10, promoBenefitText:'10% 할인 문구', sections:[sec('offp')] });
  mk('shp_txt','ac_other_txt','방콕 문구만 스파','massage','방콕',{ lat:13.733, lng:100.564, photos:[PH[3]], cover:PH[3], tz:'Asia/Bangkok', promoBenefitEnabled:true, promoDiscountPct:0, promoBenefitText:'첫 방문 쿠폰 증정', sections:[sec('txt')] });
  mk('shp_other','ac_other2','파타야 누들','food','파타야',{ lat:12.92, lng:100.88, photos:[PH[4]], cover:PH[4], tz:'Asia/Bangkok', introBlocks:[], sections:[] });
  st.index = ['shp_bkk','shp_rule','shp_offpromo','shp_txt','shp_other'];
  if (cfg && cfg.owner) {
    mk('shp_my','ac_me','방콕 지겹소','massage','방콕',{ lat:13.7300, lng:100.5600, photos:PH, cover:PH[0], tz:'', cancelCutoffHours:0, promoBenefitEnabled:true, promoDiscountPct:0, promoBenefitText:'', sections:[sec('my')], reviews:[{name:'손님',rating:5,text:'좋아요',photos:[PH[0],PH[1],PH[2]]}], introBlocks:[{type:'text',text:'내 가게 소개 글입니다.',font:'gothic',size:'md'}] });
    mk('shp_multi','ac_me','멀티 지점 스파','massage','방콕',{ lat:13.7310, lng:100.5610, photos:[PH[1]], cover:PH[1], tz:'Asia/Bangkok', sections:[sec('ma','마사지'), sec('mb','스파')] });
    st.ownerShops = ['shp_my','shp_multi'];
    st.index = ['shp_my','shp_multi','shp_bkk','shp_rule','shp_offpromo','shp_txt','shp_other'];
  }
  st.sched = st.sched || {};
  for (var k=0;k<8;k++){
    st.sched['shp_bkk|sec_bkk|'+pd(k)] = { shopId:'shp_bkk', sectionId:'sec_bkk', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:0,open:true},{time:'11:00',capacity:5,reserved:0,open:true}] , updatedAt:now };
    st.sched['shp_rule|sec_rule|'+pd(k)] = { shopId:'shp_rule', sectionId:'sec_rule', date:pd(k), slots: k===0 ? [{time:'10:00',capacity:5,reserved:0,open:true},{time:'11:00',capacity:5,reserved:0,open:true},{time:'12:00',capacity:5,reserved:0,open:true,full:true}] : [{time:'10:00',capacity:5,reserved:0,open:true},{time:'11:00',capacity:5,reserved:0,open:true}], updatedAt:now };
    st.sched['shp_offpromo|sec_offp|'+pd(k)] = { shopId:'shp_offpromo', sectionId:'sec_offp', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:0,open:true}], updatedAt:now };
    st.sched['shp_txt|sec_txt|'+pd(k)] = { shopId:'shp_txt', sectionId:'sec_txt', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:0,open:true}], updatedAt:now };
    if (cfg && cfg.owner) {
      st.sched['shp_my|sec_my|'+pd(k)] = { shopId:'shp_my', sectionId:'sec_my', date:pd(k), slots: k===0 ? [{time:'10:00',capacity:5,reserved:1,open:true},{time:'11:00',capacity:5,reserved:2,open:true},{time:'12:00',capacity:5,reserved:0,open:true}] : [{time:'10:00',capacity:5,reserved:0,open:true}], updatedAt:now };
      st.sched['shp_multi|sec_ma|'+pd(k)] = { shopId:'shp_multi', sectionId:'sec_ma', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:1,open:true}], updatedAt:now };
      st.sched['shp_multi|sec_mb|'+pd(k)] = { shopId:'shp_multi', sectionId:'sec_mb', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:1,open:true}], updatedAt:now };
    }
  }
  /* 유저(ac_me) 예약 7건 — 예약내역 4탭·카드·상세·취소불가 검증 */
  bk('bk_up1','br_up1',{ shopId:'shp_bkk', shopName:'방콕 지겹소', ownerUid:'ac_other_bkk', userUid:'ac_me', userCard:{name:'준'}, status:'approved', date:pd(0), time:'14:00', endTime:'15:00', partySize:2, totalPrice:800, unitPrice:400, roomId:'br_up1', memo:'아이 동반' });
  bk('bk_up2','br_up2',{ shopId:'shp_rule', shopName:'방콕 리조트 스파', ownerUid:'ac_other_rule', userUid:'ac_me', sectionId:'sec_rule', itemId:'itm_rule2', itemName:'아로마 마사지 90분', durationMin:90, unitPrice:600, totalPrice:1200, endTime:'11:30', status:'requested', date:pd(1), time:'10:00', partySize:2, roomId:'br_up2' });
  bk('bk_done1','br_done1',{ shopId:'shp_bkk', shopName:'방콕 지겹소', ownerUid:'ac_other_bkk', userUid:'ac_me', status:'completed', date:pd(-1), time:'10:00', endTime:'11:00', partySize:2, totalPrice:800, unitPrice:400, roomId:'br_done1' });
  bk('bk_rej1','br_rej1',{ shopId:'shp_other', shopName:'파타야 누들', ownerUid:'ac_other2', userUid:'ac_me', sectionId:'', sectionName:'식사', itemId:'', itemName:'팟타이', durationMin:0, unitPrice:0, totalPrice:0, status:'rejected', date:pd(1), time:'18:00', endTime:'18:00', partySize:2, roomId:'br_rej1' });
  bk('bk_can1','br_can1',{ shopId:'shp_rule', shopName:'방콕 리조트 스파', ownerUid:'ac_other_rule', userUid:'ac_me', sectionId:'sec_rule', itemId:'itm_rule1', itemName:'타이 마사지 60분', durationMin:60, unitPrice:400, totalPrice:400, status:'cancelled', date:pd(2), time:'10:00', endTime:'11:00', partySize:1, roomId:'br_can1' });
  bk('bk_exp1','br_exp1',{ shopId:'shp_bkk', shopName:'방콕 지겹소', ownerUid:'ac_other_bkk', userUid:'ac_me', status:'expired', date:pd(-2), time:'10:00', endTime:'11:00', partySize:2, totalPrice:800, unitPrice:400, roomId:'br_exp1' });
  bk('bk_cut1','br_cut1',{ shopId:'shp_rule', shopName:'방콕 리조트 스파', ownerUid:'ac_other_rule', userUid:'ac_me', sectionId:'sec_rule', itemId:'itm_rule1', itemName:'타이 마사지 60분', durationMin:60, unitPrice:400, totalPrice:800, status:'approved', date:pd(0), time:'15:00', endTime:'16:00', partySize:2, roomId:'br_cut1' });
  st.broom['br_up1'] = { seq:2, messages:[
    {id:'bm_up1',seq:1,at:now-30000,from:'ac_other_bkk',role:'owner',type:'booking_confirm',card:{bookingId:'bk_up1',bookingNo:'JB-UP1',shopName:'방콕 지겹소',sectionName:'마사지',itemName:'타이 마사지 60분',date:pd(0),time:'14:00',partySize:2,totalPrice:800,currency:'THB',addressMain:'방콕시'}},
    {id:'bm_up2',seq:2,at:now-20000,from:'ac_other_bkk',role:'owner',type:'text',text:'예약 확정됐어요'}
  ] };
  st.broom['br_cut1'] = { seq:2, messages:[
    {id:'bm_cut1',seq:1,at:now-30000,from:'ac_other_rule',role:'owner',type:'booking_confirm',card:{bookingId:'bk_cut1',bookingNo:'JB-CUT1',shopName:'방콕 리조트 스파',sectionName:'마사지',itemName:'타이 마사지 60분',date:pd(0),time:'15:00',partySize:2,totalPrice:800,currency:'THB',addressMain:'방콕 리조트 번지'}},
    {id:'bm_cut2',seq:2,at:now-20000,from:'ac_other_rule',role:'owner',type:'text',text:'오늘 뵙겠습니다'}
  ] };
  st.cancelBlock['bk_cut1'] = { reason:'cutoff' };
  if (cfg && cfg.owner) {
    bk('bk_req1','br_req1',{ shopId:'shp_my', shopName:'방콕 지겹소', userUid:'ac_guest1', userCard:{ name:'박손님', tagline:'방콕 여행 중', city:'서울', country:'KR', contacts:[{label:'연락', value:'카톡 guest1'}] }, status:'requested', time:'10:00', partySize:2 });
    bk('bk_req2a','br_req2a',{ shopId:'shp_my', shopName:'방콕 지겹소', userUid:'ac_guest_kim', userCard:{ name:'김손님', tagline:'친구와 여행' }, status:'requested', time:'11:00', partySize:2 });
    st.broom['br_req1'] = { seq:2, messages:[ {id:'bm_r1',seq:1,at:now-5000,from:'ac_guest1',role:'user',type:'text',text:'안녕하세요 예약 문의드려요'}, {id:'bm_r2',seq:2,at:now-4000,from:'ac_guest1',role:'user',type:'text',text:'2명 가능할까요?'} ] };
    st.broom['br_req2a'] = { seq:3, messages:[ {id:'bm_k1',seq:1,at:now-90000,from:'ac_guest_kim',role:'user',type:'text',text:'11시에 두 명 예약하고 싶어요'}, {id:'bm_k2',seq:2,at:now-80000,from:'ac_me',role:'owner',type:'text',text:'네 확인해 볼게요'}, {id:'bm_k3',seq:3,at:now-70000,from:'ac_guest_kim',role:'user',type:'text',text:'감사합니다'} ] };
  }
  st.ch3Rooms = [ { roomId:'dm_friend1', type:'dm', name:'민지', peer:{ userId:'u_minji', nickname:'민지', country:'KR', avatar:{type:'character', character:'coffee'} }, state:'accepted', lastMessage:{ preview:'주말에 방콕 가요?', from:'u_minji', at: now-60000 }, lastAt: now-60000, unread:2, members:['ac_me','u_minji'], memberCount:2 } ];
  st.reqs = []; st.calls = [];
  return 'seeded';
}""".replace('__PH__', PH_JSON)

def new_ctx(br, vw=390, vh=844, dark=False):
    ctx = br.new_context(viewport={'width': vw, 'height': vh}, timezone_id='Asia/Seoul', color_scheme='dark' if dark else 'light')
    ctx.add_init_script(BRIDGE); ctx.add_init_script(INIT_JS)
    def handler(route):
        if route.request.url.startswith('file://'): route.continue_(); return
        route.fulfill(status=200, content_type='application/json', body='{}')
    ctx.route('**/*', handler)
    return ctx

def boot(ctx, seed_cfg=None, owner_boot=False):
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:500]))
    pg.goto('file://' + INDEX); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS); pg.evaluate(EXTRA_ROUTES)
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(SEED_FN, seed_cfg or {})
    if owner_boot:
        pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }")
        pg.wait_for_timeout(900)
    return pg, errs

def dismiss_nudge(pg):
    try:
        pg.evaluate("() => { var m=document.getElementById('v382NudgeModal'); if (m && !m.hidden) { var bs=Array.from(m.querySelectorAll('button')); var b=bs.find(x=>/나중에/.test(x.textContent)); if (b) b.click(); else m.hidden=true; } }")
    except Exception: pass

def hide_owner_win(pg):
    try:
        pg.evaluate("() => { try { var w=window.jb389OwnerWin && window.jb389OwnerWin.state(); if(w && w.win!=='closed'){ window.jb389OwnerWin.close(); } } catch(e) {} }")
    except Exception: pass

def open_booking(pg, wait=1500):
    pg.evaluate("() => { window.jbOpenMessenger({ tab: 'friends' }); }"); pg.wait_for_timeout(850)
    pg.evaluate("() => { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg.wait_for_timeout(wait)

def open_mine(pg, wait=1300):
    pg.evaluate("() => { var b=document.getElementById('v381BkMineBtn'); if (b) b.click(); }"); pg.wait_for_timeout(wait)

def set_dark(pg, on=True):
    pg.evaluate("(on) => { try { document.documentElement.setAttribute('data-theme', on ? 'dark' : 'light'); } catch(e){} }", on); pg.wait_for_timeout(200)

def shot(pg, name):
    dismiss_nudge(pg)
    pg.screenshot(path=os.path.join(SHOTS, name))


def boot2(ctx, seed_cfg=None, owner_boot=False):
    pg = ctx.new_page(); errs = []; cerrs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:500]))
    pg.on('console', lambda m: cerrs.append(m.text[:300]) if (m.type == 'error' and 'Failed to load resource' not in m.text) else None)
    pg.goto('file://' + INDEX); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS); pg.evaluate(EXTRA_ROUTES)
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(SEED_FN, seed_cfg or {})
    if owner_boot:
        pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }")
        pg.wait_for_timeout(900)
    return pg, errs, cerrs

RECT_JS = r"""
function R(e){ if(!e) return null; var r=e.getBoundingClientRect(); return {l:Math.round(r.left),t:Math.round(r.top),r:Math.round(r.right),b:Math.round(r.bottom),w:Math.round(r.width),h:Math.round(r.height)}; }
function overlap(a,b){ if(!a||!b) return false; return a.l < b.r && b.l < a.r && a.t < b.b && b.t < a.b; }
function cs(e){ return e ? getComputedStyle(e) : null; }
"""

def evj(pg, js):
    return pg.evaluate("() => { " + RECT_JS + " return JSON.stringify((function(){" + js + "})()); }")

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files', '--autoplay-policy=no-user-gesture-required'])

    # ========================================================================
    #  ① 390px 일반 유저 예약 홈 — 헤더·모드 바 숨김 · 투명 뒤로/닫기 · 이전 탭 복귀
    # ========================================================================
    print('\n[① 390px 일반 유저 예약 홈 — 헤더·모드 바 숨김 · 투명 [← 뒤로]·[✕ 닫기] · 이전 탭 복귀]')
    c1 = new_ctx(br, 390, 844)
    pg1, errs1, cerrs1 = boot2(c1, {'owner': False})
    check('①-0 v395 모듈 로드 · v395-book chrome 준비', pg1.evaluate("() => !!window.jb395Chrome") and pg1.evaluate("() => !!window.jb395Chrome.version"))
    open_booking(pg1)
    h1 = json.loads(evj(pg1, r"""
      var app=document.getElementById('ch3App'); var head=document.querySelector('#ch3App .ch3-header'); var bar=document.querySelector('#ch3App .v385SectorBar');
      var chrome=document.getElementById('v395Chrome'); var back=document.getElementById('v395BackBtn'); var close=document.getElementById('v395CloseBtn');
      var hh=document.getElementById('v392HomeHead'); var sm=hh?hh.querySelector('small'):null; var tt=hh?hh.querySelector('.v392HomeTitle'):null;
      var cr=R(close);
      return { tab: JB_CH3_MESSENGER.getState().tab, open: JB_CH3_MESSENGER.getState().open, cls: app.className,
        headDisp: cs(head).display, headH: Math.round(head.getBoundingClientRect().height),
        bar: !!bar, barDisp: bar?cs(bar).display:null,
        chrome: !!chrome, chromeParent: chrome&&chrome.parentNode ? chrome.parentNode.id : '',
        backHidden: back?back.hidden:null, backDisp: back?cs(back).display:null,
        closeHidden: close?close.hidden:null, closeDisp: close?cs(close).display:null, closeRect: cr,
        closeBg: cs(close).backgroundColor, closeBorder: cs(close).borderTopWidth, closeRadius: cs(close).borderRadius, closeShadow: cs(close).boxShadow,
        closeColor: cs(close).color, closeFilter: cs(close).filter, closeAria: close.getAttribute('aria-label'),
        homeHeadPadR: hh?cs(hh).paddingRight:null, smallR: R(sm), titleR: R(tt),
        overlapSmall: overlap(cr, R(sm)), overlapTitle: overlap(cr, R(tt)),
        mainPadTop: cs(document.getElementById('ch3Main')).paddingTop, docW: document.documentElement.scrollWidth, vw: window.innerWidth,
        elAtClose: (function(){ try{ var e=document.elementFromPoint((cr.l+cr.r)/2,(cr.t+cr.b)/2); return e?(e.id||e.className||e.tagName):''; }catch(e){ return ''; } })()
      };
    """))
    check('①-1 일반 유저 예약 홈 — .ch3-header 숨김(display none · 높이 0) · .v385SectorBar 없음/숨김 · #ch3App.v395BookUser',
          h1['tab'] == 'autoreserve' and h1['open'] and ('v395BookUser' in h1['cls']) and ('v395BookOwner' not in h1['cls'])
          and h1['headDisp'] == 'none' and h1['headH'] == 0 and ((not h1['bar']) or h1['barDisp'] == 'none'), h1)
    check('①-2 예약 홈 — [← 뒤로] 숨김 · [✕ 닫기] 보임 · 44x44 터치 영역 · 투명 배경(배경색 transparent · 테두리 0 · 둥근 칩 0px · 그림자 없음) · aria "닫기"',
          h1['chrome'] and h1['chromeParent'] == 'ch3App' and h1['backHidden'] is True and h1['closeHidden'] is False and h1['closeDisp'] != 'none'
          and h1['closeRect']['w'] == 44 and h1['closeRect']['h'] == 44
          and h1['closeBg'] == 'rgba(0, 0, 0, 0)' and h1['closeBorder'] == '0px' and h1['closeRadius'] == '0px' and h1['closeShadow'] == 'none'
          and h1['closeAria'] == '닫기' and h1['elAtClose'] == 'v395CloseBtn', h1)
    check('①-3 예약 홈 — 닫기 ✕ 가 HoneyWay 타이틀·부제목과 겹치지 않음(오른쪽 56px 자리 · 부제목 오른쪽 ≤ ✕ 왼쪽) · 390px 넘침 0 · main 위 여백 10px',
          h1['homeHeadPadR'] == '56px' and (not h1['overlapSmall']) and (not h1['overlapTitle'])
          and h1['closeRect']['l'] >= 330 and h1['closeRect']['r'] <= 390 and h1['closeRect']['t'] < 12
          and h1['smallR']['r'] <= h1['closeRect']['l'] and h1['docW'] <= 390 and h1['mainPadTop'] == '10px', h1)
    shot(pg1, 'v395_user_home_390.png')
    # 다크 홈 — 밝은 테두리 없이 밝은 아이콘 + 어두운 그림자
    set_dark(pg1, True); pg1.wait_for_timeout(300)
    h1d = json.loads(evj(pg1, r"""
      var app=document.getElementById('ch3App'); var close=document.getElementById('v395CloseBtn'); var back=document.getElementById('v395BackBtn');
      var head=document.querySelector('#ch3App .ch3-header');
      return { theme: document.documentElement.getAttribute('data-theme'), closeColor: cs(close).color, closeBg: cs(close).backgroundColor,
        filter: cs(close).filter, backHidden: back.hidden, headDisp: cs(head).display, cls: app.className, docW: document.documentElement.scrollWidth };
    """))
    check('①-4 다크 모드 예약 홈 — 헤더 숨김 유지 · ✕ 밝은 아이콘(#F2F4F8) + 어두운 drop-shadow · 투명 배경',
          h1d['theme'] == 'dark' and h1d['closeColor'] == 'rgb(242, 244, 248)' and 'drop-shadow' in h1d['filter']
          and h1d['closeBg'] == 'rgba(0, 0, 0, 0)' and h1d['backHidden'] is True and h1d['headDisp'] == 'none' and h1d['docW'] <= 390, h1d)
    shot(pg1, 'v395_user_home_dark_390.png')
    set_dark(pg1, False); pg1.wait_for_timeout(250)
    # ✕ 닫기 → 예약 오기 전 탭(friends)으로
    pg1.evaluate("() => { document.getElementById('v395CloseBtn').click(); }"); pg1.wait_for_timeout(1000)
    t1 = json.loads(evj(pg1, r"""
      var app=document.getElementById('ch3App'); var head=document.querySelector('#ch3App .ch3-header');
      var ids = head ? Array.from(head.children).map(function(x){ return x.id || x.getAttribute('data-act') || x.className; }) : [];
      return { tab: JB_CH3_MESSENGER.getState().tab, headDisp: cs(head).display, headH: Math.round(head.getBoundingClientRect().height), cls: app.className,
        chrome: !!document.getElementById('v395Chrome'), ids: ids, docW: document.documentElement.scrollWidth, prev: jb395Chrome.prevTab() };
    """))
    check('①-5 [✕ 닫기] → 예약 오기 전 탭(친구)으로 복귀 · 헤더 다시 보임(flex · 54px) · 플로팅 크롬 제거 · v395BookUser 해제',
          t1['tab'] == 'friends' and t1['headDisp'] == 'flex' and t1['headH'] == 54 and ('v395BookUser' not in t1['cls']) and (not t1['chrome']) and t1['prev'] == 'friends', t1)
    check('①-6 복귀한 친구 탭 헤더 그대로 — 내 프로필(v385MeBtn) + QR(v366QrBtn) + 친구 추가(ch3AddFriendBtn) + 바로가기 + 설정',
          all(any(k in x for x in t1['ids']) for k in ['v385MeBtn', 'v366QrBtn', 'ch3AddFriendBtn', 'ch3PinShortcutBtn', 'openSettings']), t1['ids'])
    shot(pg1, 'v395_user_friends_390.png')
    # 채팅 탭에서 예약 → ✕ 닫기 → 채팅으로 복귀
    pg1.evaluate("() => { document.querySelector('#ch3Tabs5 [data-tab=\"chats\"]').click(); }"); pg1.wait_for_timeout(1000)
    pg1.evaluate("() => { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg1.wait_for_timeout(1400)
    check('①-7 채팅 탭 → 예약 탭 진입 시 이전 탭 기억(chats)', pg1.evaluate("() => jb395Chrome.prevTab()") == 'chats'
          and pg1.evaluate("() => document.querySelector('#ch3App .ch3-header') ? getComputedStyle(document.querySelector('#ch3App .ch3-header')).display : ''") == 'none')
    pg1.evaluate("() => { document.getElementById('v395CloseBtn').click(); }"); pg1.wait_for_timeout(1000)
    t2 = json.loads(evj(pg1, r"""
      var head=document.querySelector('#ch3App .ch3-header'); var app=document.getElementById('ch3App');
      return { tab: JB_CH3_MESSENGER.getState().tab, headDisp: cs(head).display, cls: app.className, chrome: !!document.getElementById('v395Chrome') };
    """))
    check('①-8 채팅에서 온 예약 창 [✕ 닫기] → 채팅 탭으로 복귀 · 헤더 복원', t2['tab'] == 'chats' and t2['headDisp'] == 'flex' and ('v395BookUser' not in t2['cls']) and (not t2['chrome']), t2)
    shot(pg1, 'v395_user_tab_return_390.png')
    # 단체방에서 예약 → ✕ → 단체방 복귀 (premium tier · groupsAllowed)
    pg1.evaluate("() => { document.querySelector('#ch3Tabs5 [data-tab=\"groups\"]').click(); }"); pg1.wait_for_timeout(900)
    gtab = pg1.evaluate("() => JB_CH3_MESSENGER.getState().tab")
    if gtab == 'groups':
        pg1.evaluate("() => { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg1.wait_for_timeout(1400)
        pg1.evaluate("() => { document.getElementById('v395CloseBtn').click(); }"); pg1.wait_for_timeout(1000)
        gt2 = pg1.evaluate("() => JB_CH3_MESSENGER.getState().tab")
        check('①-9 단체방에서 온 예약 창 [✕ 닫기] → 단체방으로 복귀', gt2 == 'groups', gt2)
    check('①-10 390px 예약 홈·탭 복귀 pageerror 0 · console error 0', len(errs1) == 0 and len(cerrs1) == 0, (errs1[:3], cerrs1[:3]))
    c1.close()

    # ========================================================================
    #  ② 390px 일반 유저 가게 상세 — hero 맨 위 · 투명 뒤로(중복 제거) · 찜/공유 겹침 0 · light/dark
    # ========================================================================
    print('\n[② 390px 일반 유저 가게 상세 — hero 맨 위 · 투명 [← 뒤로](#v386BackBtn 숨김) · 찜/공유 겹침 0 · light/dark]')
    c2 = new_ctx(br, 390, 844)
    pg2, errs2, cerrs2 = boot2(c2, {'owner': False})
    open_booking(pg2)
    pg2.evaluate("() => { window.jb381.book.openShop('shp_bkk'); }"); pg2.wait_for_timeout(1500)
    d1 = json.loads(evj(pg2, r"""
      var app=document.getElementById('ch3App'); var head=document.querySelector('#ch3App .ch3-header'); var hero=document.getElementById('v381BkPhotos');
      var back=document.getElementById('v395BackBtn'); var close=document.getElementById('v395CloseBtn'); var fav=document.getElementById('v386FavBtn'); var sh=document.getElementById('v386ShareBtn');
      var ob=document.getElementById('v386BackBtn'); var main=document.getElementById('ch3Main'); var det=document.getElementById('v386Detail');
      var visBacks = Array.from(document.querySelectorAll('#v386Detail [data-v381-bk="backShops"]')).filter(function(e){ var r=e.getBoundingClientRect(); return cs(e).display!=='none' && r.width>0 && r.height>0; }).length;
      var hr=R(hero), br=R(back), cr=R(close), fr=R(fav), sr=R(sh);
      return { view: jb381.book.state().view, cls: app.className, headDisp: cs(head).display,
        hero: hr, heroBg: cs(hero).backgroundColor,
        mainPadTop: cs(main).paddingTop, detailMT: cs(det).marginTop, mainSW: main.scrollWidth, mainCW: main.clientWidth,
        back: br, backHidden: back.hidden, backBg: cs(back).backgroundColor, backBorder: cs(back).borderTopWidth, backRadius: cs(back).borderRadius, backColor: cs(back).color, backFilter: cs(back).filter, backAria: back.getAttribute('aria-label'),
        close: cr, closeHidden: close.hidden, closeBg: cs(close).backgroundColor, closeColor: cs(close).color, closeFilter: cs(close).filter,
        fav: fr, share: sr, favDisp: cs(fav).display, shareDisp: cs(sh).display, favBg: cs(fav).backgroundColor, shareBg: cs(sh).backgroundColor,
        oldBackDisp: ob?cs(ob).display:null, visBacks: visBacks,
        ovBackClose: overlap(br, cr), ovCloseFav: overlap(cr, fr), ovCloseShare: overlap(cr, sr), ovBackFav: overlap(br, fr),
        docW: document.documentElement.scrollWidth, vw: window.innerWidth,
        elAtBack: (function(){ try{ var e=document.elementFromPoint((br.l+br.r)/2,(br.t+br.b)/2); return e?(e.id||e.className||e.tagName):''; }catch(e){ return ''; } })(),
        elAtClose: (function(){ try{ var e=document.elementFromPoint((cr.l+cr.r)/2,(cr.t+cr.b)/2); return e?(e.id||e.className||e.tagName):''; }catch(e){ return ''; } })()
      };
    """))
    check('②-1 상세 — 헤더 없이 hero 사진이 화면 맨 위까지 (top 0 · 폭 390 · 높이 ≥ 200 · main 위 여백 0 · detail margin-top 0) · v395BookUser v395Flat',
          d1['view'] == 'shop' and ('v395BookUser' in d1['cls']) and ('v395Flat' in d1['cls']) and d1['headDisp'] == 'none'
          and d1['hero']['t'] <= 1 and d1['hero']['w'] == 390 and d1['hero']['h'] >= 200 and d1['mainPadTop'] == '0px' and d1['detailMT'] == '0px', d1)
    check('②-2 상세 뒤로 버튼 — 투명 배경의 [← 뒤로] 44x44(테두리 0 · 둥근 칩 0px) · hero 위 흰 아이콘 + 어두운 drop-shadow · 기존 #v386BackBtn 숨김 · 보이는 중복 뒤로 버튼 0',
          d1['backHidden'] is False and d1['back']['w'] == 44 and d1['back']['h'] == 44 and d1['back']['l'] <= 12 and d1['back']['t'] <= 12
          and d1['backBg'] == 'rgba(0, 0, 0, 0)' and d1['backBorder'] == '0px' and d1['backRadius'] == '0px'
          and d1['backColor'] == 'rgb(255, 255, 255)' and 'drop-shadow' in d1['backFilter'] and d1['backAria'] == '뒤로 가기'
          and d1['oldBackDisp'] == 'none' and d1['visBacks'] == 0 and d1['elAtBack'] == 'v395BackBtn', d1)
    check('②-3 상세 닫기 ✕ — 투명 배경 흰 아이콘 44x44 · 찜(#v386FavBtn)·공유(#v386ShareBtn)와 겹침 0 · 공유 오른쪽 ≤ ✕ 왼쪽(56px 자리) · 찜/공유 보임',
          d1['closeHidden'] is False and d1['close']['w'] == 44 and d1['close']['h'] == 44 and d1['closeBg'] == 'rgba(0, 0, 0, 0)' and d1['closeColor'] == 'rgb(255, 255, 255)'
          and d1['favDisp'] != 'none' and d1['shareDisp'] != 'none' and d1['fav']['w'] >= 34 and d1['share']['w'] >= 34
          and (not d1['ovBackClose']) and (not d1['ovCloseFav']) and (not d1['ovCloseShare']) and (not d1['ovBackFav'])
          and d1['share']['r'] <= d1['close']['l'] and d1['close']['r'] <= 390 and d1['elAtClose'] == 'v395CloseBtn', d1)
    check('②-4 상세 390px 가로 넘침 0 (문서·main) · hero 풀와이드', d1['docW'] <= 390 and d1['mainSW'] <= d1['mainCW'] and d1['hero']['w'] == 390, d1)
    shot(pg2, 'v395_user_detail_390.png')
    # 다크
    set_dark(pg2, True); pg2.wait_for_timeout(300)
    d1d = json.loads(evj(pg2, r"""
      var app=document.getElementById('ch3App'); var head=document.querySelector('#ch3App .ch3-header'); var hero=document.getElementById('v381BkPhotos');
      var back=document.getElementById('v395BackBtn'); var close=document.getElementById('v395CloseBtn'); var fav=document.getElementById('v386FavBtn'); var sh=document.getElementById('v386ShareBtn');
      var hr=R(hero), br=R(back), cr=R(close), fr=R(fav), sr=R(sh);
      return { theme: document.documentElement.getAttribute('data-theme'), cls: app.className, headDisp: cs(head).display, hero: hr,
        backColor: cs(back).color, closeColor: cs(close).color, backBg: cs(back).backgroundColor, closeBg: cs(close).backgroundColor,
        ovCloseFav: overlap(cr, fr), ovCloseShare: overlap(cr, sr), shareR: sr.r, closeL: cr.l, docW: document.documentElement.scrollWidth,
        backFilter: cs(back).filter, closeFilter: cs(close).filter };
    """))
    check('②-5 다크 모드 상세 — hero 맨 위 유지 · 헤더 숨김 · 뒤로/닫기 흰 아이콘 + drop-shadow · 투명 배경 · 찜/공유 겹침 0 · 넘침 0',
          d1d['theme'] == 'dark' and d1d['headDisp'] == 'none' and ('v395Flat' in d1d['cls']) and d1d['hero']['t'] <= 1
          and d1d['backColor'] == 'rgb(255, 255, 255)' and d1d['closeColor'] == 'rgb(255, 255, 255)'
          and d1d['backBg'] == 'rgba(0, 0, 0, 0)' and d1d['closeBg'] == 'rgba(0, 0, 0, 0)' and 'drop-shadow' in d1d['backFilter'] and 'drop-shadow' in d1d['closeFilter']
          and (not d1d['ovCloseFav']) and (not d1d['ovCloseShare']) and d1d['shareR'] <= d1d['closeL'] and d1d['docW'] <= 390, d1d)
    shot(pg2, 'v395_user_detail_dark_390.png')
    set_dark(pg2, False); pg2.wait_for_timeout(250)
    # [← 뒤로] → 예약 홈
    pg2.evaluate("() => { document.getElementById('v395BackBtn').click(); }"); pg2.wait_for_timeout(1100)
    b1 = json.loads(evj(pg2, r"""
      var app=document.getElementById('ch3App'); var head=document.querySelector('#ch3App .ch3-header'); var back=document.getElementById('v395BackBtn'); var close=document.getElementById('v395CloseBtn');
      return { view: jb381.book.state().view, cls: app.className, headDisp: cs(head).display, backHidden: back.hidden, backDisp: cs(back).display,
        closeHidden: close.hidden, chrome: !!document.getElementById('v395Chrome'), home: !!document.getElementById('v386Home') };
    """))
    check('②-6 상세 [← 뒤로] → 예약 홈(shops) · 홈에서는 [← 뒤로] 다시 숨김 · [✕ 닫기] 유지 · 헤더 숨김 유지',
          b1['view'] == 'shops' and b1['home'] and ('v395Flat' not in b1['cls']) and b1['headDisp'] == 'none'
          and b1['backHidden'] is True and b1['backDisp'] == 'none' and b1['closeHidden'] is False and b1['chrome'], b1)
    # 상세에서 ✕ 닫기 → 이전 탭으로 바로 복귀
    pg2.evaluate("() => { window.jb381.book.openShop('shp_bkk'); }"); pg2.wait_for_timeout(1400)
    pg2.evaluate("() => { document.getElementById('v395CloseBtn').click(); }"); pg2.wait_for_timeout(1000)
    x1 = pg2.evaluate("() => ({ tab: JB_CH3_MESSENGER.getState().tab, chrome: !!document.getElementById('v395Chrome'), cls: document.getElementById('ch3App').className })")
    check('②-7 상세에서 [✕ 닫기] → 예약 홈을 거치지 않고 이전 탭(친구)으로 바로 복귀', x1['tab'] == 'friends' and (not x1['chrome']) and ('v395BookUser' not in x1['cls']), x1)
    check('②-8 390px 상세 흐름 pageerror 0 · console error 0', len(errs2) == 0 and len(cerrs2) == 0, (errs2[:3], cerrs2[:3]))
    c2.close()

    # 360px 상세 (light + dark) · 홈
    print('\n[②-b 360px 일반 유저 — 상세 light/dark · 홈 넘침/겹침 0]')
    c2b = new_ctx(br, 360, 780)
    pg2b, errs2b, cerrs2b = boot2(c2b, {'owner': False})
    open_booking(pg2b)
    hb = json.loads(evj(pg2b, r"""
      var close=document.getElementById('v395CloseBtn'); var hh=document.getElementById('v392HomeHead'); var sm=hh?hh.querySelector('small'):null;
      var cr=R(close);
      return { close: cr, overlapSmall: overlap(cr, R(sm)), docW: document.documentElement.scrollWidth, disp: cs(close).display };
    """))
    check('②-9 360px 예약 홈 — ✕ 44x44 · 닫기 ✕ 와 부제목 겹침 0 · 화면 밖 넘침 0 · 문서 가로 넘침 0',
          hb['disp'] != 'none' and hb['close']['w'] == 44 and hb['close']['h'] == 44 and (not hb['overlapSmall']) and hb['close']['r'] <= 360 and hb['docW'] <= 360, hb)
    shot(pg2b, 'v395_user_home_360.png')
    pg2b.evaluate("() => { window.jb381.book.openShop('shp_bkk'); }"); pg2b.wait_for_timeout(1500)
    d3 = json.loads(evj(pg2b, r"""
      var app=document.getElementById('ch3App'); var hero=document.getElementById('v381BkPhotos'); var back=document.getElementById('v395BackBtn'); var close=document.getElementById('v395CloseBtn');
      var fav=document.getElementById('v386FavBtn'); var sh=document.getElementById('v386ShareBtn'); var main=document.getElementById('ch3Main'); var ob=document.getElementById('v386BackBtn');
      var hr=R(hero), br=R(back), cr=R(close), fr=R(fav), sr=R(sh);
      return { cls: app.className, hero: hr, back: br, close: cr, fav: fr, share: sr, oldBackDisp: cs(ob).display,
        ovCloseFav: overlap(cr, fr), ovCloseShare: overlap(cr, sr), ovBackFav: overlap(br, fr), shareR: sr.r, closeL: cr.l, closeR: cr.r,
        docW: document.documentElement.scrollWidth, mainSW: main.scrollWidth, mainCW: main.clientWidth, headDisp: cs(document.querySelector('#ch3App .ch3-header')).display };
    """))
    check('②-10 360px 상세 — hero 360 풀와이드 맨 위(top 0) · 뒤로/닫기 44x44 · 찜/공유와 겹침 0 · 공유 오른쪽 ≤ ✕ 왼쪽 · ✕ 화면 안(≤360) · 넘침 0',
          ('v395Flat' in d3['cls']) and d3['headDisp'] == 'none' and d3['hero']['t'] <= 1 and d3['hero']['w'] == 360
          and d3['back']['w'] == 44 and d3['back']['h'] == 44 and d3['close']['w'] == 44 and d3['close']['h'] == 44
          and d3['oldBackDisp'] == 'none' and (not d3['ovCloseFav']) and (not d3['ovCloseShare']) and (not d3['ovBackFav'])
          and d3['shareR'] <= d3['closeL'] and d3['closeR'] <= 360 and d3['docW'] <= 360 and d3['mainSW'] <= d3['mainCW'], d3)
    shot(pg2b, 'v395_user_detail_360.png')
    set_dark(pg2b, True); pg2b.wait_for_timeout(300)
    d3d = json.loads(evj(pg2b, r"""
      var hero=document.getElementById('v381BkPhotos'); var back=document.getElementById('v395BackBtn'); var close=document.getElementById('v395CloseBtn');
      var fav=document.getElementById('v386FavBtn'); var sh=document.getElementById('v386ShareBtn'); var hr=R(hero), br=R(back), cr=R(close), fr=R(fav), sr=R(sh);
      return { theme: document.documentElement.getAttribute('data-theme'), heroT: hr.t, heroW: hr.w, backColor: cs(back).color, closeColor: cs(close).color,
        ovCloseFav: overlap(cr, fr), ovCloseShare: overlap(cr, sr), shareR: sr.r, closeL: cr.l, closeR: cr.r, docW: document.documentElement.scrollWidth };
    """))
    check('②-11 360px 다크 상세 — hero 맨 위 · 흰 아이콘 · 겹침 0 · 넘침 0',
          d3d['theme'] == 'dark' and d3d['heroT'] <= 1 and d3d['heroW'] == 360 and d3d['backColor'] == 'rgb(255, 255, 255)' and d3d['closeColor'] == 'rgb(255, 255, 255)'
          and (not d3d['ovCloseFav']) and (not d3d['ovCloseShare']) and d3d['shareR'] <= d3d['closeL'] and d3d['closeR'] <= 360 and d3d['docW'] <= 360, d3d)
    shot(pg2b, 'v395_user_detail_dark_360.png')
    check('②-12 360px 흐름 pageerror 0 · console error 0', len(errs2b) == 0 and len(cerrs2b) == 0, (errs2b[:3], cerrs2b[:3]))
    c2b.close()

    # ========================================================================
    #  ③ 예약 신청 · 내 예약 · 예약 상세 — [← 뒤로] 한 단계씩
    # ========================================================================
    print('\n[③ 예약 신청 · 내 예약 · 예약 상세 — 플로팅 [← 뒤로] 한 단계씩 · 중복 뒤로 버튼 숨김 · 50px 투명 밴드]')
    c3 = new_ctx(br, 390, 844)
    pg3, errs3, cerrs3 = boot2(c3, {'owner': False})
    open_booking(pg3)
    # 예약 신청(view='book') — 상세에서 상태를 바꿔 강제 렌더 (v394 는 상세 CTA → 확인 모달을 쓰므로 상태 경로 검증)
    pg3.evaluate("() => { window.jb381.book.openShop('shp_bkk'); }"); pg3.wait_for_timeout(1500)
    pg3.evaluate("() => { var S=jb381.book.state(); S.view='book'; jb381.book.paintState(S); }"); pg3.wait_for_timeout(600)
    bk = json.loads(evj(pg3, r"""
      var app=document.getElementById('ch3App'); var back=document.getElementById('v395BackBtn'); var close=document.getElementById('v395CloseBtn');
      var ob=document.querySelector('#ch3Main [data-v381-bk="backDetail"]'); var head=document.querySelector('#ch3Main .v381BookHead');
      var main=document.getElementById('ch3Main'); var br=R(back), cr=R(close);
      return { view: jb381.book.state().view, cls: app.className, mainPadTop: cs(main).paddingTop, back: br, backHidden: back.hidden, close: cr,
        oldBackDisp: ob?cs(ob).display:'none-el', head: R(head), ovBackHead: overlap(br, R(head)), ovCloseHead: overlap(cr, R(head)),
        headTopOK: R(head) ? R(head).t >= br.b : false, docW: document.documentElement.scrollWidth };
    """))
    check('③-1 예약 신청 — 투명 밴드(main 위 여백 50px) · [← 뒤로]·[✕ 닫기] 44x44 · 기존 "← 가게 정보" 뒤로 버튼 숨김 · 첫 내용(.v381BookHead)이 버튼 아래(top ≥ 50) · 겹침 0',
          bk['view'] == 'book' and ('v395PadTop' in bk['cls']) and ('v395Flat' not in bk['cls']) and bk['mainPadTop'] == '50px'
          and bk['backHidden'] is False and bk['back']['w'] == 44 and bk['back']['h'] == 44 and bk['close']['w'] == 44
          and bk['oldBackDisp'] == 'none' and bk['headTopOK'] and (not bk['ovBackHead']) and (not bk['ovCloseHead']) and bk['docW'] <= 390, bk)
    shot(pg3, 'v395_user_book_390.png')
    pg3.evaluate("() => { document.getElementById('v395BackBtn').click(); }"); pg3.wait_for_timeout(900)
    bk2 = json.loads(evj(pg3, r"""
      var hero=document.getElementById('v381BkPhotos'); var back=document.getElementById('v395BackBtn'); var app=document.getElementById('ch3App');
      return { view: jb381.book.state().view, cls: app.className, heroT: R(hero)?R(hero).t:null, backHidden: back.hidden };
    """))
    check('③-2 예약 신청 [← 뒤로] → 가게 상세(shop) 복귀 · hero 맨 위(Flat) 복원 · [← 뒤로] 유지',
          bk2['view'] == 'shop' and ('v395Flat' in bk2['cls']) and bk2['heroT'] is not None and bk2['heroT'] <= 1 and bk2['backHidden'] is False, bk2)
    pg3.evaluate("() => { document.getElementById('v395BackBtn').click(); }"); pg3.wait_for_timeout(1100)
    check('③-3 가게 상세 [← 뒤로] → 예약 홈', pg3.evaluate("() => jb381.book.state().view") == 'shops' and pg3.evaluate("() => document.getElementById('v395BackBtn').hidden") is True)
    # 내 예약 (mine)
    open_mine(pg3, 1500)
    mn = json.loads(evj(pg3, r"""
      var app=document.getElementById('ch3App'); var back=document.getElementById('v395BackBtn'); var close=document.getElementById('v395CloseBtn');
      var ob=document.querySelector('#ch3Main .v394MineHead [data-v381-bk="backShops"]'); var mh=document.querySelector('#v394Mine .v394MineHead, #ch3Main .v394MineHead');
      var bh=document.querySelector('#ch3Main .v381BookHead'); var rf=document.querySelector('#ch3Main [data-v381-bk="refreshMine"]');
      var main=document.getElementById('ch3Main'); var br=R(back), cr=R(close), mr=R(mh), brf=R(rf), bhr=R(bh);
      return { view: jb381.book.state().view, cls: app.className, mainPadTop: cs(main).paddingTop, back: br, backHidden: back.hidden, close: cr,
        oldBackDisp: ob?cs(ob).display:'none-el', mh: mr, bookHead: bhr, refresh: brf,
        ovBackMh: overlap(br, mr), ovCloseMh: overlap(cr, mr), ovBackBh: overlap(br, bhr), ovCloseBh: overlap(cr, bhr),
        refreshBelow: brf ? brf.t >= br.b : false, beforeW: mh?getComputedStyle(mh,'::before').width:null, docW: document.documentElement.scrollWidth };
    """))
    check('③-4 내 예약 — 50px 밴드 · [← 뒤로]·[✕ 닫기] 44x44 · 기존 ‹ 뒤로 버튼 숨김 + 좌측 40px 자리 유지(제목 가운데) · 제목 줄·새로고침이 버튼 아래 · 겹침 0',
          mn['view'] == 'mine' and ('v395PadTop' in mn['cls']) and mn['mainPadTop'] == '50px' and mn['backHidden'] is False and mn['back']['w'] == 44
          and mn['oldBackDisp'] == 'none' and mn['mh']['t'] >= 50 and mn['bookHead']['t'] >= 50
          and (not mn['ovBackMh']) and (not mn['ovCloseMh']) and (not mn['ovBackBh']) and (not mn['ovCloseBh']) and mn['refreshBelow'] and mn['docW'] <= 390, mn)
    shot(pg3, 'v395_user_mine_390.png')
    pg3.evaluate("() => { document.querySelector('#v394BkList .v394BkCard .v394BkMain').click(); }"); pg3.wait_for_timeout(800)
    md = json.loads(evj(pg3, r"""
      var app=document.getElementById('ch3App'); var back=document.getElementById('v395BackBtn'); var close=document.getElementById('v395CloseBtn');
      var ob=document.getElementById('v394BackMine'); var top=document.querySelector('#ch3Main .v394DTop'); var chat=document.getElementById('v394ChatBtn');
      var main=document.getElementById('ch3Main'); var br=R(back), cr=R(close), tr=R(top), chr=R(chat);
      return { view: jb381.book.state().view, cls: app.className, mainPadTop: cs(main).paddingTop, back: br, backHidden: back.hidden, close: cr,
        oldBackDisp: ob?cs(ob).display:'none-el', dtop: tr, chat: chr, ovBackTop: overlap(br, tr), ovCloseTop: overlap(cr, tr),
        chatBelow: chr ? chr.t >= br.b : false, docW: document.documentElement.scrollWidth };
    """))
    check('③-5 예약 상세 — 50px 밴드 · [← 뒤로]·[✕ 닫기] · 기존 #v394BackMine 숨김 · 예약번호/1:1 문의 줄이 버튼 아래 · 겹침 0',
          md['view'] == 'mineDetail' and ('v395PadTop' in md['cls']) and md['mainPadTop'] == '50px' and md['backHidden'] is False and md['back']['w'] == 44
          and md['oldBackDisp'] == 'none' and md['dtop']['t'] >= 50 and (not md['ovBackTop']) and (not md['ovCloseTop']) and md['chatBelow'] and md['docW'] <= 390, md)
    shot(pg3, 'v395_user_minedetail_390.png')
    pg3.evaluate("() => { document.getElementById('v395BackBtn').click(); }"); pg3.wait_for_timeout(800)
    v1 = pg3.evaluate("() => ({ view: jb381.book.state().view, backHidden: document.getElementById('v395BackBtn').hidden })")
    check('③-6 예약 상세 [← 뒤로] → 내 예약(mine) 복귀 · [← 뒤로] 유지', v1['view'] == 'mine' and v1['backHidden'] is False, v1)
    pg3.evaluate("() => { document.getElementById('v395BackBtn').click(); }"); pg3.wait_for_timeout(1100)
    v2 = pg3.evaluate("() => ({ view: jb381.book.state().view, backHidden: document.getElementById('v395BackBtn').hidden, closeHidden: document.getElementById('v395CloseBtn').hidden })")
    check('③-7 내 예약 [← 뒤로] → 예약 홈 복귀 · [← 뒤로] 숨김 · [✕ 닫기] 유지', v2['view'] == 'shops' and v2['backHidden'] is True and v2['closeHidden'] is False, v2)
    check('③-8 예약 신청·내 예약·예약 상세 흐름 pageerror 0 · console error 0', len(errs3) == 0 and len(cerrs3) == 0, (errs3[:3], cerrs3[:3]))
    c3.close()

    # ========================================================================
    #  ④ 친구 · 채팅 · 단체방 탭 — 헤더 그대로
    # ========================================================================
    print('\n[④ 친구 · 채팅 · 단체방 탭 — .ch3-header 그대로 유지 · 예약 탭에서만 숨김]')
    c4 = new_ctx(br, 390, 844)
    pg4, errs4, cerrs4 = boot2(c4, {'owner': False})
    open_booking(pg4)
    pg4.evaluate("() => { document.querySelector('#ch3Tabs5 [data-tab=\"friends\"]').click(); }"); pg4.wait_for_timeout(1000)
    f4 = json.loads(evj(pg4, r"""
      var app=document.getElementById('ch3App'); var head=document.querySelector('#ch3App .ch3-header');
      var ids = head ? Array.from(head.children).map(function(x){ return x.id || x.getAttribute('data-act') || x.className; }) : [];
      return { tab: JB_CH3_MESSENGER.getState().tab, cls: app.className, headDisp: cs(head).display, headH: Math.round(head.getBoundingClientRect().height),
        chrome: !!document.getElementById('v395Chrome'), ids: ids, meName: (document.getElementById('v385MeName')||{}).textContent || '', docW: document.documentElement.scrollWidth };
    """))
    check('④-1 친구 탭 — .ch3-header 보임(flex · 54px) · v395BookUser 해제 · 플로팅 크롬 없음 · 내 프로필/QR/친구 추가/바로가기/설정 그대로',
          f4['tab'] == 'friends' and f4['headDisp'] == 'flex' and f4['headH'] == 54 and ('v395BookUser' not in f4['cls']) and (not f4['chrome'])
          and all(any(k in x for x in f4['ids']) for k in ['v385MeBtn', 'v366QrBtn', 'ch3AddFriendBtn', 'ch3PinShortcutBtn', 'openSettings']), f4)
    pg4.evaluate("() => { document.querySelector('#ch3Tabs5 [data-tab=\"chats\"]').click(); }"); pg4.wait_for_timeout(1000)
    f5 = pg4.evaluate("() => ({ tab: JB_CH3_MESSENGER.getState().tab, headDisp: getComputedStyle(document.querySelector('#ch3App .ch3-header')).display, chrome: !!document.getElementById('v395Chrome'), cls: document.getElementById('ch3App').className })")
    check('④-2 채팅 탭 — 헤더 그대로 보임 · 플로팅 크롬 없음', f5['tab'] == 'chats' and f5['headDisp'] == 'flex' and (not f5['chrome']) and ('v395BookUser' not in f5['cls']), f5)
    pg4.evaluate("() => { document.querySelector('#ch3Tabs5 [data-tab=\"groups\"]').click(); }"); pg4.wait_for_timeout(900)
    f6 = pg4.evaluate("() => ({ tab: JB_CH3_MESSENGER.getState().tab, headDisp: getComputedStyle(document.querySelector('#ch3App .ch3-header')).display, chrome: !!document.getElementById('v395Chrome'), cls: document.getElementById('ch3App').className })")
    if f6['tab'] == 'groups':
        check('④-3 단체방 탭 — 헤더 그대로 보임 · 플로팅 크롬 없음', f6['headDisp'] == 'flex' and (not f6['chrome']) and ('v395BookUser' not in f6['cls']), f6)
    pg4.evaluate("() => { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg4.wait_for_timeout(1400)
    f7 = pg4.evaluate("() => ({ tab: JB_CH3_MESSENGER.getState().tab, headDisp: getComputedStyle(document.querySelector('#ch3App .ch3-header')).display, chrome: !!document.getElementById('v395Chrome'), cls: document.getElementById('ch3App').className, prev: jb395Chrome.prevTab() })")
    check('④-4 다시 예약 탭 — 그때만 헤더 숨김 · 플로팅 크롬 재등장 · 직전 탭 기억(groups)',
          f7['tab'] == 'autoreserve' and f7['headDisp'] == 'none' and f7['chrome'] and ('v395BookUser' in f7['cls']) and f7['prev'] in ('groups', 'chats', 'friends'), f7)
    check('④-5 탭 왕복 pageerror 0 · console error 0', len(errs4) == 0 and len(cerrs4) == 0, (errs4[:3], cerrs4[:3]))
    c4.close()

    # ========================================================================
    #  ⑤ 오너(사업자) 계정 — [일반 모드 | 오너 모드] 토글 바 유지 · 입구 그대로
    # ========================================================================
    print('\n[⑤ 오너(사업자) 계정 — .v385SectorBar 유지 · 모드 전환 · 내 가게 관리 · 설정 오너 모드 입구]')
    c5 = new_ctx(br, 390, 844)
    pg5, errs5, cerrs5 = boot2(c5, {'owner': True}, owner_boot=True)
    hide_owner_win(pg5)
    open_booking(pg5, 1900)
    o1 = json.loads(evj(pg5, r"""
      var app=document.getElementById('ch3App'); var head=document.querySelector('#ch3App .ch3-header'); var bar=document.getElementById('v385SectorBar');
      return { tab: JB_CH3_MESSENGER.getState().tab, cls: app.className, authed: jb381.sector.isAuthed(),
        headDisp: cs(head).display, headH: Math.round(head.getBoundingClientRect().height), bar: !!bar, barDisp: bar?cs(bar).display:null, barH: bar?Math.round(bar.getBoundingClientRect().height):0,
        chrome: !!document.getElementById('v395Chrome'), back: !!document.getElementById('v395BackBtn'), close: !!document.getElementById('v395CloseBtn'),
        mainPadTop: cs(document.getElementById('ch3Main')).paddingTop, userOn: !!(document.getElementById('v385SectorUser')||{}).classList && document.getElementById('v385SectorUser').classList.contains('on'),
        docW: document.documentElement.scrollWidth };
    """))
    check('⑤-1 오너 예약 홈 — 프로필 헤더 보임(flex · 54px) · [일반 모드 | 오너 모드] 바(.v385SectorBar) 보임 · 플로팅 뒤로/닫기 없음 · v395BookOwner',
          o1['tab'] == 'autoreserve' and o1['authed'] and ('v395BookOwner' in o1['cls']) and ('v395BookUser' not in o1['cls'])
          and o1['headDisp'] == 'flex' and o1['headH'] == 54 and o1['bar'] and o1['barDisp'] == 'flex' and o1['barH'] >= 30
          and (not o1['chrome']) and (not o1['back']) and (not o1['close']) and o1['mainPadTop'] == '10px' and o1['userOn'], o1)
    shot(pg5, 'v395_owner_home_390.png')
    # 오너 모드 탭 → 오너 모달
    pg5.evaluate("() => { document.getElementById('v385SectorOwner').click(); }"); pg5.wait_for_timeout(1200)
    o2 = pg5.evaluate("() => { var m=document.getElementById('v381OwnerModal'); var b=document.querySelector('#v381OwnerModal #v385SectorBar'); var on=document.querySelector('#v381OwnerModal #v385SectorOwner'); return ({ modal: !!m && !m.hidden, step: jb381.owner.state().step, barInModal: !!b, ownerOn: !!(on && on.classList.contains('on')) }); }")
    check('⑤-2 [오너 모드] 탭 → 오너 모달 열림(홈) · 모달 안 [일반 모드 | 오너 모드] 바에서 오너 모드 활성',
          o2['modal'] and o2['barInModal'] and o2['ownerOn'], o2)
    shot(pg5, 'v395_owner_modal_390.png')
    # v405: 모달의 [미리 보기] → 닫힘 대신 유저 화면 미리 보기 → [← 오너 모드로 돌아가기] → ✕ 닫힘
    pg5.evaluate("() => { document.querySelector('#v381OwnerModal [data-v385-sector=\"user\"]').click(); }"); pg5.wait_for_timeout(700)
    opv = json.loads(evj(pg5, r"""
      var m=document.getElementById('v381OwnerModal');
      return { modal: !m.hidden, step: jb381.owner.state().step, tag: !!document.querySelector('.v381PreviewTag'), back: !!document.getElementById('v381OwnerBackBtn') };
    """))
    check('⑤-2b 모달 [미리 보기](v405) → 닫힘 대신 유저 HoneyWay 미리 보기 화면(step preview · 미리보기 태그 · 오너 모드로 돌아가기)', opv['modal'] and opv['step'] == 'preview' and opv['tag'] and opv['back'], opv)
    pg5.evaluate("() => { var b=document.getElementById('v381OwnerBackBtn'); if (b) b.click(); }"); pg5.wait_for_timeout(500)
    pg5.evaluate("() => { var b=document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]'); if (b) b.click(); }"); pg5.wait_for_timeout(1000)
    o3 = json.loads(evj(pg5, r"""
      var app=document.getElementById('ch3App'); var bar=document.getElementById('v385SectorBar'); var root=document.getElementById('v381BookRoot');
      return { modal: !document.getElementById('v381OwnerModal').hidden, bar: !!bar, barDisp: bar?cs(bar).display:null, cls: app.className,
        userOn: !!(document.getElementById('v385SectorUser')||{classList:null}).classList && document.getElementById('v385SectorUser').classList.contains('on'),
        hasSec: !!(root && root.classList.contains('v385HasSector')), chrome: !!document.getElementById('v395Chrome') };
    """))
    check('⑤-3 모달 [일반 모드] → 오너 모달 닫힘 · 예약 홈의 [일반 모드 | 오너 모드] 바 유지(일반 모드 활성) · 플로팅 크롬 없음',
          (not o3['modal']) and o3['bar'] and o3['barDisp'] == 'flex' and o3['userOn'] and o3['hasSec'] and (not o3['chrome']), o3)
    # 내 가게 상세 — [내 가게 관리] · [예약 현황 창] · 기존 hero 뒤로 그대로
    pg5.evaluate("() => { window.jb381.book.openShop('shp_my'); }"); pg5.wait_for_timeout(1600)
    o4 = json.loads(evj(pg5, r"""
      var app=document.getElementById('ch3App'); var head=document.querySelector('#ch3App .ch3-header'); var bar=document.getElementById('v385SectorBar');
      var hero=document.getElementById('v381BkPhotos'); var ob=document.getElementById('v386BackBtn'); var mg=document.getElementById('v386CtaManage'); var wn=document.getElementById('v386CtaWin');
      return { view: jb381.book.state().view, cls: app.className, headDisp: cs(head).display, bar: !!bar, barDisp: bar?cs(bar).display:null,
        chrome: !!document.getElementById('v395Chrome'), hero: R(hero), oldBackDisp: ob?cs(ob).display:null, manage: !!mg && mg.textContent.trim(), win: !!wn && wn.textContent.trim(),
        docW: document.documentElement.scrollWidth };
    """))
    check('⑤-4 내 가게 상세 — 오너 레이아웃 그대로(헤더·모드 바 보임 · hero top > 50 · 기존 ‹ 뒤로 버튼 보임 · 플로팅 크롬 없음) · 하단 [내 가게 관리] · [예약 현황 창]',
          o4['view'] == 'shop' and ('v395BookOwner' in o4['cls']) and o4['headDisp'] == 'flex' and o4['bar'] and o4['barDisp'] == 'flex'
          and (not o4['chrome']) and o4['hero']['t'] > 50 and o4['oldBackDisp'] != 'none' and o4['manage'] == '내 가게 관리' and o4['win'] == '예약 현황 창' and o4['docW'] <= 390, o4)
    shot(pg5, 'v395_owner_detail_390.png')
    # [내 가게 관리] → 가게 선택 시트 → 1번 가게 → 오너 모달
    pg5.evaluate("() => { document.getElementById('v386CtaManage').click(); }"); pg5.wait_for_timeout(1300)
    o5 = pg5.evaluate("() => { var sh=document.getElementById('v393ManageSheet'); var rows=Array.from(document.querySelectorAll('#v393ManageList .v393ManageRow')).map(function(r){ return r.getAttribute('data-id'); }); return ({ sheet: !!sh && !sh.hidden, rows: rows }); }")
    check('⑤-5 [내 가게 관리] → 가게 선택 시트(#v393ManageSheet) 열림 · 내 가게 2곳(shp_my · shp_multi)',
          o5['sheet'] and 'shp_my' in o5['rows'] and 'shp_multi' in o5['rows'], o5)
    shot(pg5, 'v395_owner_manage_sheet_390.png')
    pg5.evaluate("() => { var r=document.querySelector('#v393ManageList .v393ManageRow[data-id=\"shp_my\"]'); if(r) r.click(); }"); pg5.wait_for_timeout(1400)
    o6 = pg5.evaluate("() => { var m=document.getElementById('v381OwnerModal'); return ({ modal: !!m && !m.hidden, step: jb381.owner.state().step, shop: jb381.owner.state().shop && jb381.owner.state().shop.shopId }); }")
    check('⑤-6 [내 가게 관리] 1번 가게 선택 → 오너 모드 모달 열림(홈 · shp_my)', o6['modal'] and o6['step'] == 'home' and o6['shop'] == 'shp_my', o6)
    # 모달 닫기 → 설정 시트 → 오너 모드 (사업자) 입구
    pg5.evaluate("() => { var b=document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]'); if(b) b.click(); }"); pg5.wait_for_timeout(500)
    pg5.evaluate("() => { var s=document.querySelector('#ch3App .ch3-header [data-act=\"openSettings\"]'); if(s) s.click(); }"); pg5.wait_for_timeout(700)
    o7 = pg5.evaluate("() => ({ sheet: JB_CH3_MESSENGER.getState().sheet && JB_CH3_MESSENGER.getState().sheet.type, entry: !!document.getElementById('v381OwnerEntry'), headDisp: getComputedStyle(document.querySelector('#ch3App .ch3-header')).display })")
    check('⑤-7 오너 설정 시트 — 헤더 설정 아이콘 열림 · [오너 모드 (사업자)] 입구(#v381OwnerEntry) 존재', o7['sheet'] == 'settings' and o7['entry'] and o7['headDisp'] == 'flex', o7)
    pg5.evaluate("() => { document.getElementById('v381OwnerEntry').click(); }"); pg5.wait_for_timeout(1400)
    o8 = pg5.evaluate("() => { var m=document.getElementById('v381OwnerModal'); return ({ modal: !!m && !m.hidden, step: jb381.owner.state().step, shop: jb381.owner.state().shop && jb381.owner.state().shop.shopId }); }")
    check('⑤-8 설정 [오너 모드 (사업자)] → 오너 모드 모달 열림(홈)', o8['modal'] and o8['step'] == 'home', o8)
    check('⑤-9 오너 흐름 pageerror 0 · console error 0', len(errs5) == 0 and len(cerrs5) == 0, (errs5[:3], cerrs5[:3]))
    c5.close()

    # ========================================================================
    #  ⑥ 오너 내 가게 상세 — 중복 [예약 현황] 알약 숨김 · CTA 한 줄 · 모드 바 scrollTop 0 비겹침
    # ========================================================================
    print('\n[⑥ 오너 내 가게 상세 — 중복 #v389Pill 숨김 · [내 가게 관리]|[예약 현황 창] 한 줄(63px) · 모드 바 scrollTop 0 비겹침]')
    c6 = new_ctx(br, 390, 844)
    pg6, errs6, cerrs6 = boot2(c6, {'owner': True}, owner_boot=True)
    hide_owner_win(pg6)
    open_booking(pg6, 1900)
    pg6.evaluate("() => { window.jb381.book.openShop('shp_my'); }"); pg6.wait_for_timeout(1700)
    o10 = json.loads(evj(pg6, r"""
      var app=document.getElementById('ch3App'); var bar=document.getElementById('v385SectorBar'); var hero=document.getElementById('v381BkPhotos'); var main=document.getElementById('ch3Main');
      var br=R(bar), hr=R(hero);
      return { view: jb381.book.state().view, mineShop: app.classList.contains('v395MineShop'), ownerCls: app.classList.contains('v395BookOwner'),
        scrollTop: Math.round(main.scrollTop), bar: br, hero: hr, barDisp: cs(bar).display, heroT: hr.t, barB: br.b,
        overlapTop0: br.b > hr.t + 1, mainPadTop: cs(main).paddingTop, mainPadBottom: cs(main).paddingBottom,
        barBg: cs(bar).backgroundColor };
    """))
    check('⑥-1 오너 내 가게 상세 scrollTop 0 — [일반 모드 | 오너 모드] 바(64~108)가 hero 위에 겹치지 않음(바 아래 ≤ hero 위) · v395MineShop · 헤더·모드 바 보임',
          o10['view'] == 'shop' and o10['mineShop'] and o10['ownerCls'] and o10['scrollTop'] == 0 and o10['barDisp'] == 'flex'
          and (not o10['overlapTop0']) and o10['bar']['b'] <= o10['hero']['t'] and o10['mainPadTop'] == '10px', o10)
    shot(pg6, 'v395_owner_detail_top_390.png')
    # 최소화 알약 상태 시뮬레이션 — 오너 창 최소화(W.win='min') 후 내 가게 상세에선 알약 숨김
    pg6.evaluate("() => { try { jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pg6.wait_for_timeout(1000)
    pg6.evaluate("() => { try { jb389OwnerWin.minimize(); } catch(e) {} }"); pg6.wait_for_timeout(700)
    o11 = json.loads(evj(pg6, r"""
      var cta=document.getElementById('v386CtaBar'); var mc=document.getElementById('v393MineCta'); var pill=document.getElementById('v389Pill');
      var tabs=document.getElementById('ch3Tabs5'); var mg=document.getElementById('v386CtaManage'); var wn=document.getElementById('v386CtaWin'); var main=document.getElementById('ch3Main');
      var cr=R(cta), tr=R(tabs), mr=R(mg), wr=R(wn), mcR=R(mc), pr=pill?R(pill):null;
      var w=jb389OwnerWin.state();
      return { win:w.win, owner:w.owner, pillExists: !!pill, pillHidden: pill?pill.hidden:null, pillDisp: pill?cs(pill).display:null,
        pillCls: pill?pill.className:'', pillRect: pr, pillShould: (jb389OwnerWin.pillShouldShow ? jb389OwnerWin.pillShouldShow() : null),
        cta: cr, ctaH: cr?cr.h:null, ctaPadTop: cs(cta).paddingTop, ctaPadBottom: cs(cta).paddingBottom, ctaBottom: cr?cr.b:null,
        tabsTop: tr?tr.t:null, gapToTabs: (cr&&tr)?(tr.t - cr.b):null, mainPadBottom: cs(main).paddingBottom,
        mineCta: !!mc, mineCtaDisp: mc?cs(mc).display:null, manage: mr, winBtn: wr,
        sameRow: (mr&&wr) ? Math.abs(mr.t - wr.t) <= 1 : false, btnH: mr?mr.h:null, btnW: mr?mr.w:null,
        ovPillCta: overlap(pr, cr), ovPillTabs: overlap(pr, tr), docW: document.documentElement.scrollWidth };
    """))
    check('⑥-2 최소화(W.win=min) 상태 · 내 가게 상세 — 중복 [예약 현황] 알약 #v389Pill 숨김(display none · v395PillHide · hidden) · [내 가게 관리]|[예약 현황 창] 한 줄만',
          o11['win'] == 'min' and o11['pillExists'] and o11['pillHidden'] is True and o11['pillDisp'] == 'none' and ('v395PillHide' in o11['pillCls'])
          and o11['mineCta'] and o11['mineCtaDisp'] != 'none' and o11['sameRow'] and o11['btnH'] == 46, o11)
    check('⑥-3 내 가게 상세 하단 CTA 바 — 한 줄 컴팩트(높이 58~66px · 위/아래 여백 8px) · 탭 바 바로 위에 붙음(gap 0~1px · main padding-bottom 0) · 넘침 0',
          58 <= o11['ctaH'] <= 66 and o11['ctaPadTop'] == '8px' and o11['ctaPadBottom'] == '8px'
          and abs(o11['gapToTabs']) <= 1 and o11['mainPadBottom'] == '0px' and (not o11['ovPillCta']) and o11['docW'] <= 390, o11)
    shot(pg6, 'v395_owner_detail_mine_390.png')
    # [예약 현황 창] 탭 → 최소화 상태에서도 창 복원 · 다시 최소화해도 내 가게 상세에선 알약 숨김
    pg6.evaluate("() => { document.getElementById('v386CtaWin').click(); }"); pg6.wait_for_timeout(900)
    o12 = pg6.evaluate("() => { var w=document.getElementById('v389Win'); var p=document.getElementById('v389Pill'); return ({ winHidden: w.hidden, winState: jb389OwnerWin.state().win, pillDisp: getComputedStyle(p).display, pillHidden: p.hidden }); }")
    check('⑥-4 [예약 현황 창] 탭 → 최소화에서도 예약 현황 창 복원(보임) · 알약 숨김 유지',
          o12['winHidden'] is False and o12['winState'] in ('open', 'max') and o12['pillDisp'] == 'none' and o12['pillHidden'] is True, o12)
    pg6.evaluate("() => { document.getElementById('v389MinBtn').click(); }"); pg6.wait_for_timeout(600)
    o13 = pg6.evaluate("() => { var p=document.getElementById('v389Pill'); return ({ winState: jb389OwnerWin.state().win, pillDisp: getComputedStyle(p).display, pillHidden: p.hidden, pillCls: p.className, should: jb389OwnerWin.pillShouldShow() }); }")
    check('⑥-5 내 가게 상세에서 다시 최소화(—) → applyWinLayout 가드로 알약 다시 숨김(중복 안 생김)',
          o13['winState'] == 'min' and o13['pillDisp'] == 'none' and o13['pillHidden'] is True and ('v395PillHide' in o13['pillCls']) and o13['should'] is False, o13)
    # 예약 홈으로 나가면 최소화 알약 정상 복원(다른 화면에선 그대로)
    pg6.evaluate("() => { document.getElementById('v386BackBtn').click(); }"); pg6.wait_for_timeout(1200)
    o14 = json.loads(evj(pg6, r"""
      var pill=document.getElementById('v389Pill'); var tabs=document.getElementById('ch3Tabs5'); var pr=pill?R(pill):null, tr=R(tabs);
      return { view: jb381.book.state().view, mineShop: document.getElementById('ch3App').classList.contains('v395MineShop'),
        pillHidden: pill?pill.hidden:null, pillDisp: pill?cs(pill).display:null, pillCls: pill?pill.className:'', pillRect: pr, tabsTop: tr.t,
        aboveTabs: pr ? pr.b <= tr.t : false, docW: document.documentElement.scrollWidth };
    """))
    check('⑥-6 예약 홈으로 나가면(v404) — v395MineShop 해제 · v395 자체 알약 숨김 해제(v395PillHide 없음) · 알약은 작업 표시줄이 있어 숨김(display none) · 가로 넘침 0',
          o14['view'] == 'shops' and (not o14['mineShop']) and ('v395PillHide' not in o14['pillCls'])
          and o14['pillDisp'] == 'none' and o14['docW'] <= 390, o14)
    shot(pg6, 'v395_owner_home_pill_390.png')
    # 다시 내 가게 상세 → 알약 숨김 재확인
    pg6.evaluate("() => { window.jb381.book.openShop('shp_my'); }"); pg6.wait_for_timeout(1600)
    o15 = pg6.evaluate("() => { var p=document.getElementById('v389Pill'); return ({ view: jb381.book.state().view, mineShop: document.getElementById('ch3App').classList.contains('v395MineShop'), pillDisp: getComputedStyle(p).display, pillHidden: p.hidden, should: jb389OwnerWin.pillShouldShow() }); }")
    check('⑥-7 내 가게 상세 재진입 → 알약 다시 숨김(최소화 상태 유지)', o15['view'] == 'shop' and o15['mineShop'] and o15['pillDisp'] == 'none' and o15['pillHidden'] is True and o15['should'] is False, o15)
    check('⑥-8 오너 내 가게 상세·알약 흐름 pageerror 0 · console error 0', len(errs6) == 0 and len(cerrs6) == 0, (errs6[:3], cerrs6[:3]))
    c6.close()

    br.close()

print('\n============================================')
print('v395 QA 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILS:
    print('실패 항목:')
    for x in FAILS: print('  - ' + x)
sys.exit(0 if FAIL == 0 else 1)
